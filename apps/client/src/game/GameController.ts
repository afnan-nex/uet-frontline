import { Clock, PerspectiveCamera, Scene, WebGLRenderer } from 'three';
import {
  GAME_CONSTANTS,
  UET_TAXILA_ARENA,
  WEAPONS,
  getLookDirection,
  raycastAabbs,
  stepPlayerPhysics,
  type PlayerInputState,
  type PlayerPhysicsState,
  type WeaponId,
} from '@uet-frontline/shared';
import { SoundManager } from '../audio/SoundManager.js';
import { buildArenaVisuals } from '../engine/ArenaBuilder.js';
import { gameToThree } from '../engine/coords.js';
import { RemotePlayersManager } from '../engine/RemotePlayersManager.js';
import { TargetManager } from '../engine/TargetManager.js';
import { WeaponViewModel } from '../engine/WeaponViewModel.js';
import { DesktopInput } from '../input/DesktopInput.js';
import { MobileTouchInput } from '../input/MobileTouchInput.js';
import { NetworkClient, type MatchSnapshot } from '../network/NetworkClient.js';
import { SettingsManager, type GameSettings } from '../settings/SettingsManager.js';
import { HudManager } from '../ui/HudManager.js';

type GameMode = 'menu' | 'solo' | 'multiplayer_lobby' | 'multiplayer_playing';

export class GameController {
  private readonly renderer: WebGLRenderer;
  private readonly scene: Scene;
  private readonly camera: PerspectiveCamera;
  private readonly clock = new Clock();
  private readonly input: DesktopInput;
  private readonly touchInput: MobileTouchInput;
  private readonly settingsMgr: SettingsManager;
  private readonly sound: SoundManager;
  private readonly viewModel: WeaponViewModel;
  private readonly targets: TargetManager;
  private readonly remotePlayers: RemotePlayersManager;
  private readonly network: NetworkClient;
  private readonly hud: HudManager;

  private baseFov = 66;
  private fps = 60;
  private footstepTimer = 0;
  private readonly arena = UET_TAXILA_ARENA;
  private mode: GameMode = 'menu';
  private paused = true;
  private inputSeq = 0;
  private inputSendAccumulator = 0;
  private pendingInputs: PlayerInputState[] = [];
  private latestSnapshot: MatchSnapshot | null = null;

  private soloKills = 0;
  private playerState: PlayerPhysicsState = {
    position: { ...UET_TAXILA_ARENA.spawnPoints[0] },
    velocity: { x: 0, y: 0, z: 0 },
    grounded: false,
  };

  private activeWeapon: WeaponId = 'assault_rifle';
  private readonly sniperZoomLevels = [4, 6, 8, 12, 16, 20, 24] as const;
  private sniperZoomIdx = 0;
  private soloAmmo: Record<WeaponId, { mag: number; reserve: number }> = {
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
  };
  private fireCooldown = 0;
  private soloReloadTimer = 0;

  constructor(canvas: HTMLCanvasElement, uiRoot: HTMLElement) {
    this.renderer = new WebGLRenderer({ canvas, antialias: true });
    this.renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    this.renderer.setSize(window.innerWidth, window.innerHeight);
    this.scene = new Scene();

    this.camera = new PerspectiveCamera(this.baseFov, window.innerWidth / window.innerHeight, 0.08, 3000);
    this.camera.rotation.order = 'YXZ';
    this.scene.add(this.camera);

    void buildArenaVisuals(this.scene, this.arena);
    this.viewModel = new WeaponViewModel(this.scene, this.camera);
    this.targets = new TargetManager(this.scene);
    this.remotePlayers = new RemotePlayersManager(this.scene);
    this.network = new NetworkClient();
    this.sound = new SoundManager();

    this.settingsMgr = new SettingsManager();
    this.input = new DesktopInput(canvas, () => {
      if ((this.mode === 'solo' || this.mode === 'multiplayer_playing') && !this.paused && !this.input.isPointerLocked()) {
        this.paused = true;
        this.touchInput.setVisible(false);
        this.hud.showView('pause');
      }
    });

    this.touchInput = new MobileTouchInput(uiRoot, () => {
      if ((this.mode === 'solo' || this.mode === 'multiplayer_playing') && !this.paused) {
        this.paused = true;
        this.touchInput.setVisible(false);
        this.hud.showView('pause');
      }
    });

    this.hud = new HudManager(uiRoot, {
      initialSettings: this.settingsMgr.get(),
      onJoinLan: (name, url) => void this.joinLan(name, url),
      onStartSolo: () => this.startSolo(),
      onStartMatch: () => this.network.sendStartMatch(),
      onUpdateMatchSettings: (cfg) => this.network.sendUpdateSettings(cfg),
      onResume: () => {
        this.sound.unlock();
        this.paused = false;
        this.hud.showView('playing');
        this.touchInput.setVisible(true);
        if (!this.touchInput.shouldUseTouch()) {
          this.input.requestPointerLock();
        }
      },
      onLeaveMatch: () => this.leaveToMenu(),
      onSaveSettings: (partial) => this.applySettings(this.settingsMgr.update(partial)),
    });

    this.applySettings(this.settingsMgr.get());
    this.hud.showView('menu');
    window.addEventListener('resize', () => {
      this.renderer.setSize(window.innerWidth, window.innerHeight);
      this.camera.aspect = window.innerWidth / window.innerHeight;
      this.camera.updateProjectionMatrix();
    });
    this.renderer.setAnimationLoop(() => this.tick());
  }

  private applySettings(s: GameSettings): void {
    this.baseFov = s.fovDeg;
    this.camera.fov = this.baseFov;
    this.camera.updateProjectionMatrix();
    this.input.setSensitivity(s.sensitivity);
    this.sound.setVolume(s.audioVolume);
    this.touchInput.applySettings(
      s.touchSensitivity,
      s.leftHandedMobile,
      s.mobileButtonScale,
      s.touchMode
    );

    const scale =
      s.graphicsPreset === 'low' ? 1.6 : s.graphicsPreset === 'medium' ? 1.2 : 1.0;
    this.renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2) / scale);
  }

  private startSolo(): void {
    this.sound.unlock();
    this.mode = 'solo';
    this.paused = false;
    this.soloKills = 0;
    this.playerState = {
      position: { ...this.arena.spawnPoints[0] },
      velocity: { x: 0, y: 0, z: 0 },
      grounded: false,
    };
    this.hud.showView('playing');
    this.touchInput.setVisible(true);
    if (!MobileTouchInput.isTouchDevice()) {
      this.input.requestPointerLock();
    }
  }

  private async joinLan(name: string, serverUrl: string): Promise<void> {
    this.sound.unlock();
    this.hud.setStatusMessage('Connecting to LAN server...');
    try {
      await this.network.connect(serverUrl, name, {
        onStateChange: (snap) => this.handleServerState(snap),
        onPlayerFired: (data) => {
          this.viewModel.spawnTracerFromTo(data.origin, data.endPoint);
        },
        onPlayerHit: (data) => {
          if (data.attackerId === this.network.sessionId) {
            this.hud.showHitmarker(data.headshot);
            this.sound.playHitmarker(data.headshot);
          }
        },
        onPlayerKilled: (data) => {
          this.hud.addKillFeed(data.killerName, data.victimName, data.headshot);
          if (data.victimId === this.network.sessionId) {
            this.sound.playEliminated();
          }
        },
        onDisconnect: () => {
          this.leaveToMenu('Disconnected from host.');
        },
      });

      this.mode = 'multiplayer_lobby';
      this.paused = true;
      this.hud.setStatusMessage('');
      this.hud.showView('lobby');
      void this.hud.loadHostQr(serverUrl);
    } catch (err) {
      const msg = err instanceof Error ? err.message : 'Connection failed';
      this.hud.setStatusMessage(`Could not connect: ${msg}`);
    }
  }

  private leaveToMenu(status = ''): void {
    this.network.disconnect();
    this.remotePlayers.clear();
    this.pendingInputs = [];
    this.latestSnapshot = null;
    this.mode = 'menu';
    this.paused = true;
    this.touchInput.setVisible(false);
    this.hud.setStatusMessage(status);
    this.hud.showView('menu');
  }

  private handleServerState(snap: MatchSnapshot): void {
    this.latestSnapshot = snap;
    this.remotePlayers.syncPlayers(snap.players, this.network.sessionId);

    if (snap.phase === 'lobby') {
      this.mode = 'multiplayer_lobby';
      this.paused = true;
      this.touchInput.setVisible(false);
      this.hud.showView('lobby');
      this.hud.updateLobby(snap.players, snap.hostId, this.network.sessionId, snap.maxPlayers);
      return;
    }

    if (snap.phase === 'playing' && this.mode === 'multiplayer_lobby') {
      this.mode = 'multiplayer_playing';
      this.paused = false;
      this.pendingInputs = [];
      this.hud.showView('playing');
      this.touchInput.setVisible(true);
      if (!MobileTouchInput.isTouchDevice()) {
        this.input.requestPointerLock();
      }
    }

    if (snap.phase === 'ended') {
      this.mode = 'multiplayer_lobby';
      this.paused = true;
      this.touchInput.setVisible(false);
      this.hud.setStatusMessage(`Match Ended! Winner: ${snap.winnerName}`);
      this.hud.showView('lobby');
      this.hud.updateLobby(snap.players, snap.hostId, this.network.sessionId, snap.maxPlayers);
      return;
    }

    // Server reconciliation for local player
    const localPlayer = snap.players.get(this.network.sessionId);
    if (!localPlayer) return;

    this.pendingInputs = this.pendingInputs.filter((inp) => inp.seq > localPlayer.lastProcessedSeq);

    let reconciledState: PlayerPhysicsState = {
      position: { x: localPlayer.x, y: localPlayer.y, z: localPlayer.z },
      velocity: { x: localPlayer.vx, y: localPlayer.vy, z: localPlayer.vz },
      grounded: localPlayer.grounded,
    };

    const speedMult = WEAPONS[localPlayer.weaponId].moveSpeedMultiplier;
    for (const inp of this.pendingInputs) {
      reconciledState = stepPlayerPhysics(reconciledState, inp, this.arena.colliders, speedMult);
    }

    this.playerState = reconciledState;
  }

  private tick(): void {
    const dt = Math.min(0.05, this.clock.getDelta());
    if (dt > 0) this.fps = this.fps * 0.9 + (1 / dt) * 0.1;
    const desktopSnap = this.input.consumeSnapshot();
    const touchSnap = this.touchInput.consumeSnapshot();
    const snap = touchSnap.active
      ? {
          ...desktopSnap,
          ...touchSnap,
          yaw: touchSnap.yaw ?? desktopSnap.yaw,
          pitch: touchSnap.pitch ?? desktopSnap.pitch,
        }
      : desktopSnap;

    if (this.mode === 'solo' && !this.paused) {
      this.tickSolo(dt, snap);
    } else if (this.mode === 'multiplayer_playing') {
      this.tickMultiplayer(dt, snap);
    }

    const horizSpeed = Math.hypot(this.playerState.velocity.x, this.playerState.velocity.z);
    if (!this.paused && this.playerState.grounded && horizSpeed > 2.2) {
      this.footstepTimer -= dt;
      if (this.footstepTimer <= 0) {
        this.sound.playFootstep();
        this.footstepTimer = horizSpeed > 8.5 ? 0.32 : 0.44;
      }
    }

    const [camX, camY, camZ] = gameToThree(
      this.playerState.position.x,
      this.playerState.position.y + GAME_CONSTANTS.PLAYER_EYE_HEIGHT,
      this.playerState.position.z
    );
    this.camera.position.set(camX, camY, camZ);
    this.camera.rotation.set(snap.pitch, -snap.yaw, 0);

    const localNetPlayer = this.latestSnapshot?.players.get(this.network.sessionId);
    const isReloading = this.mode === 'solo' ? this.soloReloadTimer > 0 : Boolean(localNetPlayer?.reloading);

    this.viewModel.update(dt, snap.adsHeld && !this.paused, isReloading, horizSpeed);
    if (this.mode === 'solo') {
      this.targets.update(dt);
    }
    this.remotePlayers.update(dt);

    if (this.mode === 'multiplayer_playing' && localNetPlayer) {
      this.hud.setScoreboardVisible(snap.scoreboardHeld, this.latestSnapshot?.players);
      this.hud.updateStats(
        localNetPlayer.hp,
        localNetPlayer.magAmmo,
        localNetPlayer.reserveAmmo,
        localNetPlayer.weaponId,
        localNetPlayer.reloading,
        localNetPlayer.alive,
        localNetPlayer.kills,
        this.fps,
        this.latestSnapshot?.matchTimeRemainingSec ?? 0,
        'LAN FFA'
      );
    } else if (this.mode === 'solo') {
      this.hud.setScoreboardVisible(false);
      const ammo = this.soloAmmo[this.activeWeapon];
      this.hud.updateStats(
        GAME_CONSTANTS.PLAYER_MAX_HEALTH,
        ammo.mag,
        ammo.reserve,
        this.activeWeapon,
        this.soloReloadTimer > 0,
        true,
        this.soloKills,
        this.fps,
        300,
        'Solo Practice'
      );
    }

    this.renderer.render(this.scene, this.camera);
  }

  private tickMultiplayer(dt: number, snap: ReturnType<DesktopInput['consumeSnapshot']>): void {
    const localPlayer = this.latestSnapshot?.players.get(this.network.sessionId);
    const alive = localPlayer?.alive ?? true;

    if (!this.paused && alive) {
      if (snap.switchSlot !== null) {
        const nextWeapon: WeaponId =
          snap.switchSlot === 1 ? 'assault_rifle' : snap.switchSlot === 2 ? 'pistol' : 'sniper';
        if (nextWeapon !== this.activeWeapon) {
          this.activeWeapon = nextWeapon;
          this.fireCooldown = 0.15;
          this.viewModel.setWeapon(nextWeapon);
          this.network.sendSwitchWeapon(nextWeapon);
        }
      }

      if (snap.reloadPressed) {
        this.sound.playReload();
        this.network.sendReload();
      }

      if (this.fireCooldown > 0) {
        this.fireCooldown = Math.max(0, this.fireCooldown - dt);
      }

      const cfg = WEAPONS[this.activeWeapon];
      const magAmmo = localPlayer?.magAmmo ?? 0;
      const reloading = localPlayer?.reloading ?? false;
      const wantsShoot = cfg.automatic ? snap.shootHeld : snap.shootPressed;

      if (wantsShoot && this.fireCooldown <= 0 && magAmmo > 0 && !reloading) {
        this.fireCooldown = 60 / cfg.fireRateRpm;
        const spread = snap.adsHeld ? cfg.adsSpreadRad : cfg.hipSpreadRad;
        const spreadYaw = snap.yaw + (Math.random() - 0.5) * 2 * spread;
        const spreadPitch = snap.pitch + (Math.random() - 0.5) * 2 * spread;
        const dir = getLookDirection(spreadYaw, spreadPitch);
        const origin = {
          x: this.playerState.position.x,
          y: this.playerState.position.y + GAME_CONSTANTS.PLAYER_EYE_HEIGHT,
          z: this.playerState.position.z,
        };
        const worldHit = raycastAabbs(origin, dir, cfg.range, this.arena.colliders);
        this.viewModel.triggerShoot(worldHit.point);
        this.sound.playShoot(this.activeWeapon);
        this.input.addRecoil(
          cfg.recoilPitchRad * (snap.adsHeld ? 0.65 : 1.0),
          (Math.random() - 0.5) * 2 * cfg.recoilYawRad
        );
        this.network.sendShoot({
          seq: this.inputSeq,
          weaponId: this.activeWeapon,
          origin,
          direction: dir,
          ads: snap.adsHeld,
          timestamp: Date.now(),
        });
      }

      const scoped = this.activeWeapon === 'sniper' && snap.adsHeld && !reloading;
      if (scoped && snap.wheelDelta !== 0) {
        this.sniperZoomIdx = Math.max(0, Math.min(this.sniperZoomLevels.length - 1, this.sniperZoomIdx + Math.sign(snap.wheelDelta)));
      }
      const zoomLevel = this.sniperZoomLevels[this.sniperZoomIdx];
      this.viewModel.setScopedHidden(scoped);
      this.hud.setScopeOverlay(scoped, zoomLevel);
      this.input.setSensitivityScale(scoped ? 1 / Math.sqrt(zoomLevel * 1.4) : 1.0);
      const targetFov = scoped
        ? this.baseFov / zoomLevel
        : snap.adsHeld && !reloading
          ? this.baseFov * cfg.adsFovMultiplier
          : this.baseFov;
      this.camera.fov += (targetFov - this.camera.fov) * Math.min(1, dt * 14);
      this.camera.updateProjectionMatrix();

      // Client-side prediction + 30 Hz input transmission
      const inputCmd: PlayerInputState = {
        seq: ++this.inputSeq,
        forward: snap.forward,
        backward: snap.backward,
        left: snap.left,
        right: snap.right,
        jump: snap.jump,
        sprint: snap.sprint,
        yaw: snap.yaw,
        pitch: snap.pitch,
        dt,
      };
      this.playerState = stepPlayerPhysics(
        this.playerState,
        inputCmd,
        this.arena.colliders,
        cfg.moveSpeedMultiplier
      );
      this.pendingInputs.push(inputCmd);

      this.inputSendAccumulator += dt;
      if (this.inputSendAccumulator >= 1 / GAME_CONSTANTS.CLIENT_INPUT_RATE) {
        this.inputSendAccumulator = 0;
        this.network.sendInput(inputCmd);
      } else {
        // Send immediately on movement/jump for crisp responsiveness
        this.network.sendInput(inputCmd);
      }
    }
  }

  private tickSolo(dt: number, snap: ReturnType<DesktopInput['consumeSnapshot']>): void {
    if (snap.switchSlot !== null) {
      const nextWeapon: WeaponId =
        snap.switchSlot === 1 ? 'assault_rifle' : snap.switchSlot === 2 ? 'pistol' : 'sniper';
      if (nextWeapon !== this.activeWeapon) {
        this.activeWeapon = nextWeapon;
        this.soloReloadTimer = 0;
        this.fireCooldown = 0.15;
        this.viewModel.setWeapon(nextWeapon);
      }
    }

    if (this.fireCooldown > 0) this.fireCooldown = Math.max(0, this.fireCooldown - dt);

    const cfg = WEAPONS[this.activeWeapon];
    const ammo = this.soloAmmo[this.activeWeapon];

    if (this.soloReloadTimer > 0) {
      this.soloReloadTimer -= dt;
      if (this.soloReloadTimer <= 0) {
        this.soloReloadTimer = 0;
        const load = Math.min(cfg.magazineSize - ammo.mag, ammo.reserve);
        ammo.mag += load;
        ammo.reserve -= load;
      }
    } else if ((snap.reloadPressed || ammo.mag === 0) && ammo.mag < cfg.magazineSize && ammo.reserve > 0) {
      this.soloReloadTimer = cfg.reloadTimeSec;
      this.sound.playReload();
    } else {
      const wantsShoot = cfg.automatic ? snap.shootHeld : snap.shootPressed;
      if (wantsShoot && this.fireCooldown <= 0 && ammo.mag > 0) {
        ammo.mag -= 1;
        this.fireCooldown = 60 / cfg.fireRateRpm;
        const spread = snap.adsHeld ? cfg.adsSpreadRad : cfg.hipSpreadRad;
        const dir = getLookDirection(
          snap.yaw + (Math.random() - 0.5) * 2 * spread,
          snap.pitch + (Math.random() - 0.5) * 2 * spread
        );
        const origin = {
          x: this.playerState.position.x,
          y: this.playerState.position.y + GAME_CONSTANTS.PLAYER_EYE_HEIGHT,
          z: this.playerState.position.z,
        };
        const worldHit = raycastAabbs(origin, dir, cfg.range, this.arena.colliders);
        const targetHit = this.targets.testRayHit(origin, dir, worldHit.distance, cfg.damage, cfg.headshotMultiplier);
        const endPoint = targetHit.hit ? targetHit.point : worldHit.point;
        this.viewModel.triggerShoot(endPoint);
        this.sound.playShoot(this.activeWeapon);
        if (targetHit.hit) {
          this.hud.showHitmarker(targetHit.headshot);
          this.sound.playHitmarker(targetHit.headshot);
          if (targetHit.killed) this.soloKills += 1;
        }
        this.input.addRecoil(
          cfg.recoilPitchRad * (snap.adsHeld ? 0.65 : 1.0),
          (Math.random() - 0.5) * 2 * cfg.recoilYawRad
        );
      }
    }

    this.playerState = stepPlayerPhysics(
      this.playerState,
      {
        seq: ++this.inputSeq,
        forward: snap.forward,
        backward: snap.backward,
        left: snap.left,
        right: snap.right,
        jump: snap.jump,
        sprint: snap.sprint,
        yaw: snap.yaw,
        pitch: snap.pitch,
        dt,
      },
      this.arena.colliders,
      cfg.moveSpeedMultiplier
    );

    const scoped = this.activeWeapon === 'sniper' && snap.adsHeld && this.soloReloadTimer <= 0;
    if (scoped && snap.wheelDelta !== 0) {
      this.sniperZoomIdx = Math.max(0, Math.min(this.sniperZoomLevels.length - 1, this.sniperZoomIdx + Math.sign(snap.wheelDelta)));
    }
    const zoomLevel = this.sniperZoomLevels[this.sniperZoomIdx];
    this.viewModel.setScopedHidden(scoped);
    this.hud.setScopeOverlay(scoped, zoomLevel);
    this.input.setSensitivityScale(scoped ? 1 / Math.sqrt(zoomLevel * 1.4) : 1.0);
    const targetFov = scoped
      ? this.baseFov / zoomLevel
      : snap.adsHeld && this.soloReloadTimer <= 0
        ? this.baseFov * cfg.adsFovMultiplier
        : this.baseFov;
    this.camera.fov += (targetFov - this.camera.fov) * Math.min(1, dt * 14);
    this.camera.updateProjectionMatrix();
  }
}
