import { Client, Room } from 'colyseus';
import {
  GAME_CONSTANTS,
  UET_TAXILA_ARENA,
  WEAPONS,
  clamp,
  raycastAabbs,
  stepPlayerPhysics,
  type PlayerInputState,
  type Vec3,
  type WeaponId,
} from '@uet-frontline/shared';
import { MatchState, PlayerSchema } from './MatchState.js';

interface ServerPlayerRuntime {
  inputQueue: PlayerInputState[];
  lastShootTimeMs: number;
  reloadTimerSec: number;
  respawnTimerSec: number;
  spawnProtectedUntilMs: number;
  ammo: Record<WeaponId, { mag: number; reserve: number }>;
}

interface ShootPayload {
  seq: number;
  weaponId: WeaponId;
  origin: Vec3;
  direction: Vec3;
  ads: boolean;
  timestamp: number;
}

export class MatchRoom extends Room<MatchState> {
  private readonly runtime = new Map<string, ServerPlayerRuntime>();
  private readonly arena = UET_TAXILA_ARENA;
  private spawnIndex = 0;
  private configuredDurationSec = 300;

  override onCreate(options: { maxPlayers?: number; scoreLimit?: number }): void {
    this.setState(new MatchState());
    this.state.maxPlayers = clamp(
      options?.maxPlayers ?? GAME_CONSTANTS.MAX_PLAYERS_DEFAULT,
      GAME_CONSTANTS.MIN_PLAYERS_ROOM,
      GAME_CONSTANTS.MAX_PLAYERS_ROOM
    );
    this.maxClients = this.state.maxPlayers;
    if (options?.scoreLimit) {
      this.state.scoreLimit = Math.max(5, Math.min(100, options.scoreLimit));
    }

    this.registerMessages();

    const tickMs = 1000 / GAME_CONSTANTS.SERVER_TICK_RATE;
    this.setSimulationInterval((dtMs) => this.simulateTick(dtMs / 1000), tickMs);
  }

  override onJoin(client: Client, options: { name?: string }): void {
    const cleanName = (options?.name ?? `Player_${client.sessionId.slice(0, 4)}`)
      .trim()
      .slice(0, 18) || 'Soldier';

    const player = new PlayerSchema();
    player.id = client.sessionId;
    player.name = cleanName;

    const spawn = this.getNextSpawn();
    player.x = spawn.x;
    player.y = spawn.y;
    player.z = spawn.z;
    player.hp = GAME_CONSTANTS.PLAYER_MAX_HEALTH;
    player.alive = true;
    player.weaponId = 'assault_rifle';
    player.magAmmo = WEAPONS.assault_rifle.magazineSize;
    player.reserveAmmo = WEAPONS.assault_rifle.reserveAmmo;

    this.state.players.set(client.sessionId, player);
    this.runtime.set(client.sessionId, {
      inputQueue: [],
      lastShootTimeMs: 0,
      reloadTimerSec: 0,
      respawnTimerSec: 0,
      spawnProtectedUntilMs: Date.now() + GAME_CONSTANTS.SPAWN_PROTECTION_SEC * 1000,
      ammo: {
        assault_rifle: {
          mag: WEAPONS.assault_rifle.magazineSize,
          reserve: WEAPONS.assault_rifle.reserveAmmo,
        },
        pistol: {
          mag: WEAPONS.pistol.magazineSize,
          reserve: WEAPONS.pistol.reserveAmmo,
        },
        sniper: {
          mag: WEAPONS.sniper.magazineSize,
          reserve: WEAPONS.sniper.reserveAmmo,
        },
      },
    });

    if (!this.state.hostId) {
      this.state.hostId = client.sessionId;
    }

    console.log(`[MatchRoom] ${cleanName} (${client.sessionId}) joined. Players: ${this.state.players.size}`);
  }

  override onLeave(client: Client): void {
    const leaving = this.state.players.get(client.sessionId);
    console.log(`[MatchRoom] ${leaving?.name ?? client.sessionId} left.`);
    this.state.players.delete(client.sessionId);
    this.runtime.delete(client.sessionId);

    if (this.state.hostId === client.sessionId) {
      const nextHost = this.state.players.keys().next();
      this.state.hostId = nextHost.done ? '' : nextHost.value;
    }
  }

  private registerMessages(): void {
    this.onMessage('START_MATCH', (client) => {
      if (client.sessionId !== this.state.hostId) return;
      if (this.state.phase !== 'lobby' && this.state.phase !== 'ended') return;
      this.resetMatch();
      this.state.phase = 'playing';
      this.broadcast('MATCH_STARTED', { timestamp: Date.now() });
    });

    this.onMessage('UPDATE_SETTINGS', (client, payload: { scoreLimit?: number; durationSec?: number; maxPlayers?: number }) => {
      if (client.sessionId !== this.state.hostId) return;
      if (this.state.phase === 'playing') return;
      if (typeof payload?.scoreLimit === 'number') {
        this.state.scoreLimit = clamp(Math.round(payload.scoreLimit), 5, 100);
      }
      if (typeof payload?.durationSec === 'number') {
        this.configuredDurationSec = clamp(Math.round(payload.durationSec), 60, 900);
        this.state.matchTimeRemainingSec = this.configuredDurationSec;
      }
      if (typeof payload?.maxPlayers === 'number') {
        this.state.maxPlayers = clamp(
          Math.round(payload.maxPlayers),
          GAME_CONSTANTS.MIN_PLAYERS_ROOM,
          GAME_CONSTANTS.MAX_PLAYERS_ROOM
        );
        this.maxClients = this.state.maxPlayers;
      }
    });

    this.onMessage('PLAYER_INPUT', (client, input: PlayerInputState) => {
      const rt = this.runtime.get(client.sessionId);
      const player = this.state.players.get(client.sessionId);
      if (!rt || !player || !player.alive) return;
      if (rt.inputQueue.length < 12) {
        rt.inputQueue.push(input);
      }
    });

    this.onMessage('PLAYER_SWITCH_WEAPON', (client, payload: { weaponId: WeaponId }) => {
      const player = this.state.players.get(client.sessionId);
      const rt = this.runtime.get(client.sessionId);
      if (!player || !rt || !player.alive) return;
      if (payload?.weaponId !== 'assault_rifle' && payload?.weaponId !== 'pistol' && payload?.weaponId !== 'sniper') return;

      player.weaponId = payload.weaponId;
      rt.reloadTimerSec = 0;
      player.reloading = false;
      player.magAmmo = rt.ammo[payload.weaponId].mag;
      player.reserveAmmo = rt.ammo[payload.weaponId].reserve;
    });

    this.onMessage('PLAYER_RELOAD', (client) => {
      const player = this.state.players.get(client.sessionId);
      const rt = this.runtime.get(client.sessionId);
      if (!player || !rt || !player.alive || rt.reloadTimerSec > 0) return;

      const cfg = WEAPONS[player.weaponId];
      const ammo = rt.ammo[player.weaponId];
      if (ammo.mag < cfg.magazineSize && ammo.reserve > 0) {
        rt.reloadTimerSec = cfg.reloadTimeSec;
        player.reloading = true;
      }
    });

    this.onMessage('PLAYER_SHOOT', (client, payload: ShootPayload) => {
      if (this.state.phase !== 'playing') return;
      this.handleShoot(client, payload);
    });
  }

  private resetMatch(): void {
    this.state.matchTimeRemainingSec = this.configuredDurationSec;
    this.state.winnerName = '';
    this.state.players.forEach((player, id) => {
      const spawn = this.getNextSpawn();
      player.x = spawn.x;
      player.y = spawn.y;
      player.z = spawn.z;
      player.vx = 0;
      player.vy = 0;
      player.vz = 0;
      player.hp = GAME_CONSTANTS.PLAYER_MAX_HEALTH;
      player.alive = true;
      player.kills = 0;
      player.deaths = 0;
      player.weaponId = 'assault_rifle';
      player.reloading = false;

      const rt = this.runtime.get(id);
      if (rt) {
        rt.reloadTimerSec = 0;
        rt.respawnTimerSec = 0;
        rt.spawnProtectedUntilMs = Date.now() + GAME_CONSTANTS.SPAWN_PROTECTION_SEC * 1000;
        rt.ammo.assault_rifle = {
          mag: WEAPONS.assault_rifle.magazineSize,
          reserve: WEAPONS.assault_rifle.reserveAmmo,
        };
        rt.ammo.pistol = {
          mag: WEAPONS.pistol.magazineSize,
          reserve: WEAPONS.pistol.reserveAmmo,
        };
        rt.ammo.sniper = {
          mag: WEAPONS.sniper.magazineSize,
          reserve: WEAPONS.sniper.reserveAmmo,
        };
        player.magAmmo = rt.ammo.assault_rifle.mag;
        player.reserveAmmo = rt.ammo.assault_rifle.reserve;
      }
    });
  }

  private simulateTick(dtSec: number): void {
    const nowMs = Date.now();

    if (this.state.phase === 'playing') {
      this.state.matchTimeRemainingSec = Math.max(0, this.state.matchTimeRemainingSec - dtSec);
      if (this.state.matchTimeRemainingSec <= 0) {
        this.endMatchByTopScore();
      }
    }

    this.state.players.forEach((player, id) => {
      const rt = this.runtime.get(id);
      if (!rt) return;

      player.spawnProtected = nowMs < rt.spawnProtectedUntilMs;

      if (!player.alive) {
        rt.respawnTimerSec -= dtSec;
        if (rt.respawnTimerSec <= 0) {
          this.respawnPlayer(player, rt);
        }
        return;
      }

      // Reload timer
      if (rt.reloadTimerSec > 0) {
        rt.reloadTimerSec -= dtSec;
        if (rt.reloadTimerSec <= 0) {
          rt.reloadTimerSec = 0;
          player.reloading = false;
          const cfg = WEAPONS[player.weaponId];
          const ammo = rt.ammo[player.weaponId];
          const needed = cfg.magazineSize - ammo.mag;
          const load = Math.min(needed, ammo.reserve);
          ammo.mag += load;
          ammo.reserve -= load;
          player.magAmmo = ammo.mag;
          player.reserveAmmo = ammo.reserve;
        }
      }

      // Process queued inputs
      if (rt.inputQueue.length > 0) {
        let physState = {
          position: { x: player.x, y: player.y, z: player.z },
          velocity: { x: player.vx, y: player.vy, z: player.vz },
          grounded: player.grounded,
        };

        const speedMult = WEAPONS[player.weaponId].moveSpeedMultiplier;
        while (rt.inputQueue.length > 0) {
          const inp = rt.inputQueue.shift()!;
          physState = stepPlayerPhysics(physState, inp, this.arena.colliders, speedMult);
          player.yaw = inp.yaw;
          player.pitch = inp.pitch;
          player.lastProcessedSeq = inp.seq;
        }

        player.x = physState.position.x;
        player.y = physState.position.y;
        player.z = physState.position.z;
        player.vx = physState.velocity.x;
        player.vy = physState.velocity.y;
        player.vz = physState.velocity.z;
        player.grounded = physState.grounded;
      }
    });
  }

  private handleShoot(client: Client, payload: ShootPayload): void {
    const shooter = this.state.players.get(client.sessionId);
    const rt = this.runtime.get(client.sessionId);
    if (!shooter || !rt || !shooter.alive || rt.reloadTimerSec > 0) return;

    const cfg = WEAPONS[shooter.weaponId];
    const ammo = rt.ammo[shooter.weaponId];
    const nowMs = Date.now();
    const minIntervalMs = (60 / cfg.fireRateRpm) * 1000 * 0.85;
    if (nowMs - rt.lastShootTimeMs < minIntervalMs) return;
    if (ammo.mag <= 0) return;

    rt.lastShootTimeMs = nowMs;
    ammo.mag -= 1;
    shooter.magAmmo = ammo.mag;

    // Normalize direction safely
    const len = Math.hypot(payload.direction.x, payload.direction.y, payload.direction.z);
    if (len < 0.0001) return;
    const dir: Vec3 = {
      x: payload.direction.x / len,
      y: payload.direction.y / len,
      z: payload.direction.z / len,
    };

    // Server-authoritative origin anchored to shooter's eye position
    const origin: Vec3 = {
      x: shooter.x,
      y: shooter.y + GAME_CONSTANTS.PLAYER_EYE_HEIGHT,
      z: shooter.z,
    };

    const worldHit = raycastAabbs(origin, dir, cfg.range, this.arena.colliders);
    let closestDist = worldHit.distance;
    let hitTarget: PlayerSchema | null = null;
    let isHeadshot = false;

    this.state.players.forEach((target, targetId) => {
      if (targetId === client.sessionId || !target.alive) return;
      if (nowMs < (this.runtime.get(targetId)?.spawnProtectedUntilMs ?? 0)) return;

      // Cylinder/AABB approximation for body & head
      const bodyT = this.intersectPlayerAabb(
        origin,
        dir,
        target.x,
        target.y,
        target.z,
        GAME_CONSTANTS.PLAYER_RADIUS * 1.15,
        GAME_CONSTANTS.PLAYER_HEIGHT,
        closestDist
      );
      if (bodyT !== null && bodyT < closestDist) {
        closestDist = bodyT;
        hitTarget = target;
        const hitY = origin.y + dir.y * bodyT;
        isHeadshot = hitY >= target.y + GAME_CONSTANTS.PLAYER_HEIGHT * 0.78;
      }
    });

    const hitPoint: Vec3 = {
      x: origin.x + dir.x * closestDist,
      y: origin.y + dir.y * closestDist,
      z: origin.z + dir.z * closestDist,
    };

    this.broadcast(
      'PLAYER_FIRED',
      {
        shooterId: client.sessionId,
        weaponId: shooter.weaponId,
        origin,
        endPoint: hitPoint,
      },
      { except: client }
    );

    if (hitTarget) {
      const target = hitTarget as PlayerSchema;
      const damage = Math.round(cfg.damage * (isHeadshot ? cfg.headshotMultiplier : 1));
      target.hp = Math.max(0, target.hp - damage);

      this.broadcast('PLAYER_HIT', {
        attackerId: client.sessionId,
        targetId: target.id,
        damage,
        headshot: isHeadshot,
        remainingHealth: target.hp,
      });

      if (target.hp <= 0) {
        target.alive = false;
        target.deaths += 1;
        shooter.kills += 1;

        const targetRt = this.runtime.get(target.id);
        if (targetRt) {
          targetRt.respawnTimerSec = GAME_CONSTANTS.RESPAWN_DELAY_SEC;
        }

        this.broadcast('PLAYER_KILLED', {
          killerId: client.sessionId,
          killerName: shooter.name,
          victimId: target.id,
          victimName: target.name,
          weaponId: shooter.weaponId,
          headshot: isHeadshot,
        });

        if (shooter.kills >= this.state.scoreLimit) {
          this.state.winnerName = shooter.name;
          this.state.phase = 'ended';
        }
      }
    }
  }

  private respawnPlayer(player: PlayerSchema, rt: ServerPlayerRuntime): void {
    const spawn = this.getNextSpawn();
    player.x = spawn.x;
    player.y = spawn.y;
    player.z = spawn.z;
    player.vx = 0;
    player.vy = 0;
    player.vz = 0;
    player.hp = GAME_CONSTANTS.PLAYER_MAX_HEALTH;
    player.alive = true;
    player.reloading = false;
    rt.reloadTimerSec = 0;
    rt.spawnProtectedUntilMs = Date.now() + GAME_CONSTANTS.SPAWN_PROTECTION_SEC * 1000;
    rt.ammo.assault_rifle = {
      mag: WEAPONS.assault_rifle.magazineSize,
      reserve: WEAPONS.assault_rifle.reserveAmmo,
    };
    rt.ammo.pistol = {
      mag: WEAPONS.pistol.magazineSize,
      reserve: WEAPONS.pistol.reserveAmmo,
    };
    rt.ammo.sniper = {
      mag: WEAPONS.sniper.magazineSize,
      reserve: WEAPONS.sniper.reserveAmmo,
    };
    player.magAmmo = rt.ammo[player.weaponId].mag;
    player.reserveAmmo = rt.ammo[player.weaponId].reserve;
  }

  private endMatchByTopScore(): void {
    let topName = 'Draw';
    let topKills = -1;
    this.state.players.forEach((p) => {
      if (p.kills > topKills) {
        topKills = p.kills;
        topName = p.name;
      }
    });
    this.state.winnerName = topName;
    this.state.phase = 'ended';
  }

  private getNextSpawn(): Vec3 {
    const pt = this.arena.spawnPoints[this.spawnIndex % this.arena.spawnPoints.length];
    this.spawnIndex += 1;
    return pt;
  }

  private intersectPlayerAabb(
    o: Vec3,
    d: Vec3,
    px: number,
    py: number,
    pz: number,
    radius: number,
    height: number,
    maxDist: number
  ): number | null {
    const hit = raycastAabbs(o, d, maxDist, [
      {
        id: 'player',
        minX: px - radius,
        maxX: px + radius,
        minY: py,
        maxY: py + height,
        minZ: pz - radius,
        maxZ: pz + radius,
      },
    ]);
    return hit.hit ? hit.distance : null;
  }
}
