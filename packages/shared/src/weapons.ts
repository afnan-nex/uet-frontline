import type { WeaponConfig, WeaponId } from './types.js';

export const WEAPONS: Record<WeaponId, WeaponConfig> = {
  assault_rifle: {
    id: 'assault_rifle',
    name: 'AK-47 Taxila',
    slot: 1,
    automatic: true,
    damage: 25,
    headshotMultiplier: 1.6,
    fireRateRpm: 620,
    magazineSize: 30,
    reserveAmmo: 150,
    reloadTimeSec: 1.65,
    range: 140,
    hipSpreadRad: 0.022,
    adsSpreadRad: 0.004,
    adsFovMultiplier: 0.78,
    recoilPitchRad: 0.016,
    recoilYawRad: 0.006,
    moveSpeedMultiplier: 1.0,
  },
  pistol: {
    id: 'pistol',
    name: 'P92 Tactical',
    slot: 2,
    automatic: false,
    damage: 32,
    headshotMultiplier: 1.75,
    fireRateRpm: 340,
    magazineSize: 12,
    reserveAmmo: 60,
    reloadTimeSec: 1.2,
    range: 90,
    hipSpreadRad: 0.014,
    adsSpreadRad: 0.0025,
    adsFovMultiplier: 0.85,
    recoilPitchRad: 0.022,
    recoilYawRad: 0.004,
    moveSpeedMultiplier: 1.06,
  },
};

export const WEAPON_LIST: WeaponConfig[] = [WEAPONS.assault_rifle, WEAPONS.pistol];
