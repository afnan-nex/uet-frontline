import type { Vec3 } from '@uet-frontline/shared';

/**
 * The shared game world (server physics, arena colliders, player state) uses a
 * Babylon-style left-handed convention: +Y up and yaw=0 looking along +Z.
 * three.js is right-handed, so we mirror Z when rendering. Gameplay math
 * always stays in game coordinates; only visuals are converted.
 */
export function gameToThree(x: number, y: number, z: number): [number, number, number] {
  return [x, y, -z];
}

export function gameVecToThree(v: Vec3): [number, number, number] {
  return [v.x, v.y, -v.z];
}

/** Mirrored yaw for three.js objects (camera, avatars). */
export function gameYawToThree(yaw: number): number {
  return -yaw;
}
