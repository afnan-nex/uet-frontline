import type { AabbCollider, Vec3 } from './types.js';
import { UET_OSM_COLLIDERS, UET_OSM_SPAWN_POINTS } from './osm_colliders.js';

export interface ArenaDefinition {
  id: string;
  name: string;
  colliders: AabbCollider[];
  spawnPoints: Vec3[];
}

function makeBox(
  id: string,
  cx: number,
  cy: number,
  cz: number,
  sx: number,
  sy: number,
  sz: number,
  tag: AabbCollider['tag']
): AabbCollider {
  return {
    id,
    minX: cx - sx / 2,
    maxX: cx + sx / 2,
    minY: cy - sy / 2,
    maxY: cy + sy / 2,
    minZ: cz - sz / 2,
    maxZ: cz + sz / 2,
    tag,
  };
}

/**
 * Phase 1 Training & Validation Arena (replaced/supplemented by UET Taxila Campus in Phase 3).
 * Features close-range cover, mid-range lanes, elevated platforms, and boundary walls.
 */
export const TRAINING_ARENA: ArenaDefinition = {
  id: 'training_courtyard',
  name: 'UET Training Courtyard',
  colliders: [
    // Ground floor (80m x 80m)
    makeBox('ground', 0, -0.5, 0, 80, 1, 80, 'ground'),

    // Perimeter walls
    makeBox('wall_north', 0, 3, 40.5, 82, 6, 1, 'wall'),
    makeBox('wall_south', 0, 3, -40.5, 82, 6, 1, 'wall'),
    makeBox('wall_east', 40.5, 3, 0, 1, 6, 80, 'wall'),
    makeBox('wall_west', -40.5, 3, 0, 1, 6, 80, 'wall'),

    // Central pavilion / monument cover
    makeBox('center_block', 0, 1.5, 0, 6, 3, 6, 'cover'),
    makeBox('center_pillar_nw', -5, 2, 5, 1.4, 4, 1.4, 'cover'),
    makeBox('center_pillar_ne', 5, 2, 5, 1.4, 4, 1.4, 'cover'),
    makeBox('center_pillar_sw', -5, 2, -5, 1.4, 4, 1.4, 'cover'),
    makeBox('center_pillar_se', 5, 2, -5, 1.4, 4, 1.4, 'cover'),

    // Elevated sniper/vantage platforms (East & West)
    makeBox('plat_east', 24, 1.25, 0, 8, 2.5, 14, 'platform'),
    makeBox('plat_east_step1', 18.8, 0.4, 4, 2.4, 0.8, 3, 'platform'),
    makeBox('plat_east_step2', 19.8, 0.9, 4, 2.4, 1.8, 3, 'platform'),

    makeBox('plat_west', -24, 1.25, 0, 8, 2.5, 14, 'platform'),
    makeBox('plat_west_step1', -18.8, 0.4, -4, 2.4, 0.8, 3, 'platform'),
    makeBox('plat_west_step2', -19.8, 0.9, -4, 2.4, 1.8, 3, 'platform'),

    // Tactical lane cover crates & low walls
    makeBox('cover_n1', -10, 0.8, 16, 4.5, 1.6, 1.2, 'cover'),
    makeBox('cover_n2', 10, 0.8, 16, 4.5, 1.6, 1.2, 'cover'),
    makeBox('cover_s1', -10, 0.8, -16, 4.5, 1.6, 1.2, 'cover'),
    makeBox('cover_s2', 10, 0.8, -16, 4.5, 1.6, 1.2, 'cover'),
    makeBox('crate_nw', -16, 1.0, 24, 2.4, 2.0, 2.4, 'cover'),
    makeBox('crate_ne', 16, 1.0, 24, 2.4, 2.0, 2.4, 'cover'),
    makeBox('crate_sw', -16, 1.0, -24, 2.4, 2.0, 2.4, 'cover'),
    makeBox('crate_se', 16, 1.0, -24, 2.4, 2.0, 2.4, 'cover'),
  ],
  spawnPoints: [
    { x: 0, y: 0.2, z: -32 },
    { x: 0, y: 0.2, z: 32 },
    { x: -32, y: 0.2, z: 0 },
    { x: 32, y: 0.2, z: 0 },
    { x: -26, y: 0.2, z: -26 },
    { x: 26, y: 0.2, z: 26 },
    { x: -26, y: 0.2, z: 26 },
    { x: 26, y: 0.2, z: -26 },
  ],
};

/**
 * UET Taxila Campus — Traced from OpenStreetMap streets, paths, and building footprints.
 * Exact collider parity with tools/campus-modeling/uet_campus.sculta.
 */
export const UET_TAXILA_ARENA: ArenaDefinition = {
  id: 'uet_taxila_campus',
  name: 'UET Taxila Campus (OSM)',
  colliders: UET_OSM_COLLIDERS,
  spawnPoints: UET_OSM_SPAWN_POINTS,
};
