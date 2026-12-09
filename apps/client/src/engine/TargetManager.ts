import {
  Color3,
  Mesh,
  MeshBuilder,
  Scene,
  StandardMaterial,
  Vector3,
} from '@babylonjs/core';
import type { Vec3 } from '@uet-frontline/shared';

export interface TargetDummy {
  id: string;
  body: Mesh;
  head: Mesh;
  basePos: Vector3;
  strafeAmplitude: number;
  strafeSpeed: number;
  phase: number;
  hp: number;
  maxHp: number;
  respawnTimer: number;
}

export class TargetManager {
  private readonly targets: TargetDummy[] = [];
  private readonly bodyMat: StandardMaterial;
  private readonly headMat: StandardMaterial;
  private readonly hitMat: StandardMaterial;

  constructor(scene: Scene) {
    this.bodyMat = new StandardMaterial('mat_target_body', scene);
    this.bodyMat.diffuseColor = new Color3(0.2, 0.55, 0.85);

    this.headMat = new StandardMaterial('mat_target_head', scene);
    this.headMat.diffuseColor = new Color3(0.95, 0.72, 0.25);

    this.hitMat = new StandardMaterial('mat_target_hit', scene);
    this.hitMat.diffuseColor = new Color3(0.95, 0.25, 0.25);
    this.hitMat.emissiveColor = new Color3(0.4, 0.05, 0.05);

    this.spawnInitialTargets(scene);
  }

  private spawnInitialTargets(scene: Scene): void {
    const configs = [
      { id: 'target_1', x: -6, y: 0, z: 12, amp: 0, speed: 0 },
      { id: 'target_2', x: 6, y: 0, z: 12, amp: 3.5, speed: 1.6 },
      { id: 'target_3', x: 0, y: 0, z: 22, amp: 5.0, speed: 2.1 },
      { id: 'target_4', x: 24, y: 2.5, z: 2, amp: 3.0, speed: 1.3 },
      { id: 'target_5', x: -24, y: 2.5, z: -2, amp: 3.0, speed: 1.4 },
    ];

    for (let i = 0; i < configs.length; i++) {
      const cfg = configs[i];
      const body = MeshBuilder.CreateBox(
        `${cfg.id}_body`,
        { width: 0.7, height: 1.35, depth: 0.45 },
        scene
      );
      body.position.set(cfg.x, cfg.y + 0.675, cfg.z);
      body.material = this.bodyMat;

      const head = MeshBuilder.CreateBox(
        `${cfg.id}_head`,
        { width: 0.38, height: 0.38, depth: 0.38 },
        scene
      );
      head.parent = body;
      head.position.set(0, 0.88, 0);
      head.material = this.headMat;

      this.targets.push({
        id: cfg.id,
        body,
        head,
        basePos: new Vector3(cfg.x, cfg.y + 0.675, cfg.z),
        strafeAmplitude: cfg.amp,
        strafeSpeed: cfg.speed,
        phase: i * 1.1,
        hp: 100,
        maxHp: 100,
        respawnTimer: 0,
      });
    }
  }

  public update(dt: number): void {
    const t = performance.now() * 0.001;
    for (const target of this.targets) {
      if (target.respawnTimer > 0) {
        target.respawnTimer -= dt;
        if (target.respawnTimer <= 0) {
          target.hp = target.maxHp;
          target.body.setEnabled(true);
          target.body.material = this.bodyMat;
        }
        continue;
      }
      if (target.strafeAmplitude > 0) {
        target.body.position.x =
          target.basePos.x + Math.sin(t * target.strafeSpeed + target.phase) * target.strafeAmplitude;
      }
    }
  }

  public testRayHit(
    origin: Vec3,
    dir: Vec3,
    maxDist: number,
    baseDamage: number,
    headshotMult: number
  ): { hit: boolean; distance: number; point: Vector3; headshot: boolean; killed: boolean } {
    let bestDist = maxDist;
    let bestTarget: TargetDummy | null = null;
    let isHeadshot = false;

    for (const target of this.targets) {
      if (target.hp <= 0) continue;

      // Head box check
      const headCenter = target.head.getAbsolutePosition();
      const headT = this.intersectBox(origin, dir, headCenter, 0.22, 0.22, 0.22, bestDist);
      if (headT !== null && headT < bestDist) {
        bestDist = headT;
        bestTarget = target;
        isHeadshot = true;
      }

      // Body box check
      const bodyCenter = target.body.position;
      const bodyT = this.intersectBox(origin, dir, bodyCenter, 0.36, 0.68, 0.24, bestDist);
      if (bodyT !== null && bodyT < bestDist) {
        bestDist = bodyT;
        bestTarget = target;
        isHeadshot = false;
      }
    }

    if (!bestTarget) {
      return {
        hit: false,
        distance: maxDist,
        point: new Vector3(
          origin.x + dir.x * maxDist,
          origin.y + dir.y * maxDist,
          origin.z + dir.z * maxDist
        ),
        headshot: false,
        killed: false,
      };
    }

    const dmg = Math.round(baseDamage * (isHeadshot ? headshotMult : 1));
    bestTarget.hp = Math.max(0, bestTarget.hp - dmg);
    bestTarget.body.material = this.hitMat;
    setTimeout(() => {
      if (bestTarget && bestTarget.hp > 0) {
        bestTarget.body.material = this.bodyMat;
      }
    }, 80);

    let killed = false;
    if (bestTarget.hp <= 0) {
      killed = true;
      bestTarget.body.setEnabled(false);
      bestTarget.respawnTimer = 2.5;
    }

    return {
      hit: true,
      distance: bestDist,
      point: new Vector3(
        origin.x + dir.x * bestDist,
        origin.y + dir.y * bestDist,
        origin.z + dir.z * bestDist
      ),
      headshot: isHeadshot,
      killed,
    };
  }

  private intersectBox(
    o: Vec3,
    d: Vec3,
    c: Vector3,
    hx: number,
    hy: number,
    hz: number,
    maxDist: number
  ): number | null {
    const minX = c.x - hx;
    const maxX = c.x + hx;
    const minY = c.y - hy;
    const maxY = c.y + hy;
    const minZ = c.z - hz;
    const maxZ = c.z + hz;

    let tmin = 0;
    let tmax = maxDist;

    const axes: [number, number, number, number][] = [
      [o.x, d.x, minX, maxX],
      [o.y, d.y, minY, maxY],
      [o.z, d.z, minZ, maxZ],
    ];

    for (const [orig, dir, minB, maxB] of axes) {
      if (Math.abs(dir) < 1e-8) {
        if (orig < minB || orig > maxB) return null;
      } else {
        let t1 = (minB - orig) / dir;
        let t2 = (maxB - orig) / dir;
        if (t1 > t2) {
          const tmp = t1;
          t1 = t2;
          t2 = tmp;
        }
        tmin = Math.max(tmin, t1);
        tmax = Math.min(tmax, t2);
        if (tmin > tmax) return null;
      }
    }

    return tmin >= 0 ? tmin : null;
  }
}
