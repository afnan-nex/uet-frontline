export interface Vec3 {
  x: number;
  y: number;
  z: number;
}

export type WeaponId = 'assault_rifle' | 'pistol' | 'sniper';

export interface WeaponConfig {
  id: WeaponId;
  name: string;
  slot: 1 | 2 | 3;
  automatic: boolean;
  damage: number;
  headshotMultiplier: number;
  fireRateRpm: number;
  magazineSize: number;
  reserveAmmo: number;
  reloadTimeSec: number;
  range: number;
  hipSpreadRad: number;
  adsSpreadRad: number;
  adsFovMultiplier: number;
  recoilPitchRad: number;
  recoilYawRad: number;
  moveSpeedMultiplier: number;
}

export interface PlayerInputState {
  seq: number;
  forward: boolean;
  backward: boolean;
  left: boolean;
  right: boolean;
  jump: boolean;
  sprint: boolean;
  yaw: number;
  pitch: number;
  dt: number;
}

export interface PlayerPhysicsState {
  position: Vec3;
  velocity: Vec3;
  grounded: boolean;
}

export interface AabbCollider {
  id: string;
  minX: number;
  minY: number;
  minZ: number;
  maxX: number;
  maxY: number;
  maxZ: number;
  tag?: 'ground' | 'wall' | 'cover' | 'platform';
}

export interface RaycastHit {
  hit: boolean;
  distance: number;
  point: Vec3;
  normal: Vec3;
  colliderId: string | null;
}

export interface NetworkMessageMap {
  PLAYER_INPUT: PlayerInputState;
  PLAYER_SHOOT: {
    seq: number;
    weaponId: WeaponId;
    origin: Vec3;
    direction: Vec3;
    ads: boolean;
    timestamp: number;
  };
  PLAYER_RELOAD: {
    weaponId: WeaponId;
  };
  PLAYER_SWITCH_WEAPON: {
    weaponId: WeaponId;
  };
  PLAYER_HIT: {
    attackerId: string;
    targetId: string;
    damage: number;
    headshot: boolean;
    remainingHealth: number;
  };
}
