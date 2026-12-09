import { MapSchema, Schema, type } from '@colyseus/schema';
import type { WeaponId } from '@uet-frontline/shared';

export class PlayerSchema extends Schema {
  @type('string') id = '';
  @type('string') name = 'Soldier';
  @type('number') x = 0;
  @type('number') y = 0;
  @type('number') z = 0;
  @type('number') vx = 0;
  @type('number') vy = 0;
  @type('number') vz = 0;
  @type('number') yaw = 0;
  @type('number') pitch = 0;
  @type('boolean') grounded = true;
  @type('number') hp = 100;
  @type('boolean') alive = true;
  @type('number') kills = 0;
  @type('number') deaths = 0;
  @type('string') weaponId: WeaponId = 'assault_rifle';
  @type('number') magAmmo = 30;
  @type('number') reserveAmmo = 150;
  @type('boolean') reloading = false;
  @type('number') lastProcessedSeq = 0;
  @type('boolean') spawnProtected = false;
}

export class MatchState extends Schema {
  @type('string') phase: 'lobby' | 'playing' | 'ended' = 'lobby';
  @type('string') hostId = '';
  @type('number') maxPlayers = 8;
  @type('number') matchTimeRemainingSec = 300;
  @type('number') scoreLimit = 25;
  @type('string') winnerName = '';
  @type({ map: PlayerSchema }) players = new MapSchema<PlayerSchema>();
}
