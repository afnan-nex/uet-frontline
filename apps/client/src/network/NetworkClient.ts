import { Client, Room } from 'colyseus.js';
import type { PlayerInputState, Vec3, WeaponId } from '@uet-frontline/shared';

export interface RemotePlayerSnapshot {
  id: string;
  name: string;
  x: number;
  y: number;
  z: number;
  vx: number;
  vy: number;
  vz: number;
  yaw: number;
  pitch: number;
  grounded: boolean;
  hp: number;
  alive: boolean;
  kills: number;
  deaths: number;
  weaponId: WeaponId;
  magAmmo: number;
  reserveAmmo: number;
  reloading: boolean;
  lastProcessedSeq: number;
  spawnProtected: boolean;
}

export interface MatchSnapshot {
  phase: 'lobby' | 'playing' | 'ended';
  hostId: string;
  maxPlayers: number;
  matchTimeRemainingSec: number;
  scoreLimit: number;
  winnerName: string;
  players: Map<string, RemotePlayerSnapshot>;
}

export interface NetworkCallbacks {
  onStateChange: (snapshot: MatchSnapshot) => void;
  onPlayerFired: (data: {
    shooterId: string;
    weaponId: WeaponId;
    origin: Vec3;
    endPoint: Vec3;
  }) => void;
  onPlayerHit: (data: {
    attackerId: string;
    targetId: string;
    damage: number;
    headshot: boolean;
    remainingHealth: number;
  }) => void;
  onPlayerKilled: (data: {
    killerId: string;
    killerName: string;
    victimId: string;
    victimName: string;
    weaponId: WeaponId;
    headshot: boolean;
  }) => void;
  onDisconnect: (code: number) => void;
}

export class NetworkClient {
  private client: Client | null = null;
  private room: Room | null = null;

  public get sessionId(): string {
    return this.room?.sessionId ?? '';
  }

  public isConnected(): boolean {
    return this.room !== null;
  }

  public async connect(serverUrl: string, playerName: string, callbacks: NetworkCallbacks): Promise<void> {
    const wsUrl = serverUrl.replace(/^http/, 'ws');
    this.client = new Client(wsUrl);
    this.room = await this.client.joinOrCreate('match', { name: playerName });

    this.room.onStateChange((state: unknown) => {
      const s = state as {
        phase: 'lobby' | 'playing' | 'ended';
        hostId: string;
        maxPlayers: number;
        matchTimeRemainingSec: number;
        scoreLimit: number;
        winnerName: string;
        players: { forEach: (cb: (val: RemotePlayerSnapshot, key: string) => void) => void };
      };
      const players = new Map<string, RemotePlayerSnapshot>();
      s.players?.forEach((p, id) => {
        players.set(id, {
          id: p.id,
          name: p.name,
          x: p.x,
          y: p.y,
          z: p.z,
          vx: p.vx,
          vy: p.vy,
          vz: p.vz,
          yaw: p.yaw,
          pitch: p.pitch,
          grounded: p.grounded,
          hp: p.hp,
          alive: p.alive,
          kills: p.kills,
          deaths: p.deaths,
          weaponId: p.weaponId,
          magAmmo: p.magAmmo,
          reserveAmmo: p.reserveAmmo,
          reloading: p.reloading,
          lastProcessedSeq: p.lastProcessedSeq,
          spawnProtected: p.spawnProtected,
        });
      });

      callbacks.onStateChange({
        phase: s.phase,
        hostId: s.hostId,
        maxPlayers: s.maxPlayers,
        matchTimeRemainingSec: s.matchTimeRemainingSec,
        scoreLimit: s.scoreLimit,
        winnerName: s.winnerName,
        players,
      });
    });

    this.room.onMessage('MATCH_STARTED', () => {
      // Handled via room state phase transition
    });
    this.room.onMessage('PLAYER_FIRED', callbacks.onPlayerFired);
    this.room.onMessage('PLAYER_HIT', callbacks.onPlayerHit);
    this.room.onMessage('PLAYER_KILLED', callbacks.onPlayerKilled);
    this.room.onLeave((code) => {
      this.room = null;
      callbacks.onDisconnect(code);
    });
  }

  public sendStartMatch(): void {
    this.room?.send('START_MATCH');
  }

  public sendUpdateSettings(settings: {
    scoreLimit?: number;
    durationSec?: number;
    maxPlayers?: number;
  }): void {
    this.room?.send('UPDATE_SETTINGS', settings);
  }

  public sendInput(input: PlayerInputState): void {
    this.room?.send('PLAYER_INPUT', input);
  }

  public sendShoot(payload: {
    seq: number;
    weaponId: WeaponId;
    origin: Vec3;
    direction: Vec3;
    ads: boolean;
    timestamp: number;
  }): void {
    this.room?.send('PLAYER_SHOOT', payload);
  }

  public sendReload(): void {
    this.room?.send('PLAYER_RELOAD');
  }

  public sendSwitchWeapon(weaponId: WeaponId): void {
    this.room?.send('PLAYER_SWITCH_WEAPON', { weaponId });
  }

  public disconnect(): void {
    if (this.room) {
      void this.room.leave();
      this.room = null;
    }
  }
}
