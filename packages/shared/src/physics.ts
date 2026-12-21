import { GAME_CONSTANTS } from './constants.js';
import type {
  AabbCollider,
  PlayerInputState,
  PlayerPhysicsState,
  RaycastHit,
  Vec3,
} from './types.js';

export function clamp(val: number, min: number, max: number): number {
  return Math.max(min, Math.min(max, val));
}

export function getForwardRightFromYaw(yaw: number): { forward: Vec3; right: Vec3 } {
  // Babylon.js Y-up left-handed convention: yaw=0 looks along +Z
  const sinYaw = Math.sin(yaw);
  const cosYaw = Math.cos(yaw);
  return {
    forward: { x: sinYaw, y: 0, z: cosYaw },
    right: { x: cosYaw, y: 0, z: -sinYaw },
  };
}

export function getLookDirection(yaw: number, pitch: number): Vec3 {
  const cosPitch = Math.cos(pitch);
  return {
    x: Math.sin(yaw) * cosPitch,
    y: Math.sin(pitch),
    z: Math.cos(yaw) * cosPitch,
  };
}

function overlapsAabb(
  px: number,
  py: number,
  pz: number,
  radius: number,
  height: number,
  box: AabbCollider
): boolean {
  return (
    px + radius > box.minX &&
    px - radius < box.maxX &&
    py + height > box.minY &&
    py < box.maxY &&
    pz + radius > box.minZ &&
    pz - radius < box.maxZ
  );
}

/**
 * Deterministic player physics step shared by client prediction and server authority.
 */
export function stepPlayerPhysics(
  state: PlayerPhysicsState,
  input: PlayerInputState,
  colliders: readonly AabbCollider[],
  speedMultiplier = 1.0
): PlayerPhysicsState {
  const dt = clamp(input.dt, 0.001, 0.05);
  const radius = GAME_CONSTANTS.PLAYER_RADIUS;
  const height = GAME_CONSTANTS.PLAYER_HEIGHT;

  const { forward, right } = getForwardRightFromYaw(input.yaw);
  let wishX = 0;
  let wishZ = 0;

  if (input.forward) {
    wishX += forward.x;
    wishZ += forward.z;
  }
  if (input.backward) {
    wishX -= forward.x;
    wishZ -= forward.z;
  }
  if (input.right) {
    wishX += right.x;
    wishZ += right.z;
  }
  if (input.left) {
    wishX -= right.x;
    wishZ -= right.z;
  }

  const wishLen = Math.hypot(wishX, wishZ);
  if (wishLen > 0.0001) {
    wishX /= wishLen;
    wishZ /= wishLen;
  }

  const targetSpeed =
    (input.sprint && wishLen > 0.0001
      ? GAME_CONSTANTS.SPRINT_SPEED
      : GAME_CONSTANTS.WALK_SPEED) * speedMultiplier;

  let vx = state.velocity.x;
  let vy = state.velocity.y;
  let vz = state.velocity.z;

  if (state.grounded) {
    // Ground friction
    const speed = Math.hypot(vx, vz);
    if (speed > 0.0001) {
      const drop = speed * GAME_CONSTANTS.GROUND_FRICTION * dt;
      const newSpeed = Math.max(0, speed - drop) / speed;
      vx *= newSpeed;
      vz *= newSpeed;
    }

    // Ground acceleration
    const accel = GAME_CONSTANTS.GROUND_ACCEL * dt;
    vx += (wishX * targetSpeed - vx) * Math.min(1, accel / Math.max(1, targetSpeed * 0.15));
    vz += (wishZ * targetSpeed - vz) * Math.min(1, accel / Math.max(1, targetSpeed * 0.15));

    if (input.jump) {
      vy = GAME_CONSTANTS.JUMP_VELOCITY;
    }
  } else {
    // Air acceleration
    const accel = GAME_CONSTANTS.AIR_ACCEL * dt;
    const currentProj = vx * wishX + vz * wishZ;
    const addSpeed = clamp(targetSpeed - currentProj, 0, accel);
    vx += wishX * addSpeed;
    vz += wishZ * addSpeed;
  }

  // Gravity
  vy = Math.max(-GAME_CONSTANTS.MAX_FALL_SPEED, vy - GAME_CONSTANTS.GRAVITY * dt);

  let px = state.position.x;
  let py = state.position.y;
  let pz = state.position.z;
  let grounded = false;

  // Axis-separated resolution: X -> Z -> Y (with smooth step-up for stairs/curbs)
  const STEP_HEIGHT = 1.1;

  px += vx * dt;
  for (const box of colliders) {
    if (overlapsAabb(px, py, pz, radius, height, box)) {
      const stepDelta = box.maxY - py;
      if (stepDelta > 0 && stepDelta <= STEP_HEIGHT && !colliders.some((o) => overlapsAabb(px, box.maxY + 0.001, pz, radius, height, o))) {
        py = box.maxY + 0.001;
        grounded = true;
      } else {
        if (vx > 0) {
          px = box.minX - radius - 0.0001;
        } else if (vx < 0) {
          px = box.maxX + radius + 0.0001;
        }
        vx = 0;
      }
    }
  }

  pz += vz * dt;
  for (const box of colliders) {
    if (overlapsAabb(px, py, pz, radius, height, box)) {
      const stepDelta = box.maxY - py;
      if (stepDelta > 0 && stepDelta <= STEP_HEIGHT && !colliders.some((o) => overlapsAabb(px, box.maxY + 0.001, pz, radius, height, o))) {
        py = box.maxY + 0.001;
        grounded = true;
      } else {
        if (vz > 0) {
          pz = box.minZ - radius - 0.0001;
        } else if (vz < 0) {
          pz = box.maxZ + radius + 0.0001;
        }
        vz = 0;
      }
    }
  }

  py += vy * dt;
  for (const box of colliders) {
    if (overlapsAabb(px, py, pz, radius, height, box)) {
      if (vy <= 0) {
        py = box.maxY;
        vy = 0;
        grounded = true;
      } else {
        py = box.minY - height - 0.0001;
        vy = 0;
      }
    }
  }

  // Safety floor fallback
  if (py < -20) {
    py = 2;
    vy = 0;
  }

  return {
    position: { x: px, y: py, z: pz },
    velocity: { x: vx, y: vy, z: vz },
    grounded,
  };
}

/**
 * Ray-AABB intersection (slab method) for deterministic hitscan against world geometry.
 */
export function raycastAabbs(
  origin: Vec3,
  dir: Vec3,
  maxDistance: number,
  colliders: readonly AabbCollider[]
): RaycastHit {
  let closestT = maxDistance;
  let hitBox: AabbCollider | null = null;
  let hitNormal: Vec3 = { x: 0, y: 1, z: 0 };

  for (const box of colliders) {
    let tmin = 0;
    let tmax = closestT;
    let nx = 0;
    let ny = 0;
    let nz = 0;

    // X slab
    if (Math.abs(dir.x) < 1e-8) {
      if (origin.x < box.minX || origin.x > box.maxX) continue;
    } else {
      const invD = 1 / dir.x;
      let t1 = (box.minX - origin.x) * invD;
      let t2 = (box.maxX - origin.x) * invD;
      let sign = -1;
      if (t1 > t2) {
        const tmp = t1;
        t1 = t2;
        t2 = tmp;
        sign = 1;
      }
      if (t1 > tmin) {
        tmin = t1;
        nx = sign;
        ny = 0;
        nz = 0;
      }
      tmax = Math.min(tmax, t2);
      if (tmin > tmax) continue;
    }

    // Y slab
    if (Math.abs(dir.y) < 1e-8) {
      if (origin.y < box.minY || origin.y > box.maxY) continue;
    } else {
      const invD = 1 / dir.y;
      let t1 = (box.minY - origin.y) * invD;
      let t2 = (box.maxY - origin.y) * invD;
      let sign = -1;
      if (t1 > t2) {
        const tmp = t1;
        t1 = t2;
        t2 = tmp;
        sign = 1;
      }
      if (t1 > tmin) {
        tmin = t1;
        nx = 0;
        ny = sign;
        nz = 0;
      }
      tmax = Math.min(tmax, t2);
      if (tmin > tmax) continue;
    }

    // Z slab
    if (Math.abs(dir.z) < 1e-8) {
      if (origin.z < box.minZ || origin.z > box.maxZ) continue;
    } else {
      const invD = 1 / dir.z;
      let t1 = (box.minZ - origin.z) * invD;
      let t2 = (box.maxZ - origin.z) * invD;
      let sign = -1;
      if (t1 > t2) {
        const tmp = t1;
        t1 = t2;
        t2 = tmp;
        sign = 1;
      }
      if (t1 > tmin) {
        tmin = t1;
        nx = 0;
        ny = 0;
        nz = sign;
      }
      tmax = Math.min(tmax, t2);
      if (tmin > tmax) continue;
    }

    if (tmin >= 0 && tmin < closestT) {
      closestT = tmin;
      hitBox = box;
      hitNormal = { x: nx, y: ny, z: nz };
    }
  }

  if (!hitBox) {
    return {
      hit: false,
      distance: maxDistance,
      point: {
        x: origin.x + dir.x * maxDistance,
        y: origin.y + dir.y * maxDistance,
        z: origin.z + dir.z * maxDistance,
      },
      normal: { x: 0, y: 1, z: 0 },
      colliderId: null,
    };
  }

  return {
    hit: true,
    distance: closestT,
    point: {
      x: origin.x + dir.x * closestT,
      y: origin.y + dir.y * closestT,
      z: origin.z + dir.z * closestT,
    },
    normal: hitNormal,
    colliderId: hitBox.id,
  };
}
