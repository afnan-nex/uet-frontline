import QRCode from 'qrcode';
import type { WeaponId } from '@uet-frontline/shared';
import type { RemotePlayerSnapshot } from '../network/NetworkClient.js';
import type { GameSettings, GraphicsPreset, TouchMode } from '../settings/SettingsManager.js';

export interface MenuCallbacks {
  onJoinLan: (name: string, serverUrl: string) => void;
  onStartSolo: () => void;
  onStartMatch: () => void;
  onUpdateMatchSettings: (settings: { scoreLimit: number; durationSec: number }) => void;
  onResume: () => void;
  onLeaveMatch: () => void;
  onSaveSettings: (settings: Partial<GameSettings>) => void;
  initialSettings: GameSettings;
}

export class HudManager {
  private readonly hpText: HTMLElement;
  private readonly hpFill: HTMLElement;
  private readonly ammoText: HTMLElement;
  private readonly reserveText: HTMLElement;
  private readonly slot1: HTMLElement;
  private readonly slot2: HTMLElement;
  private readonly slot3: HTMLElement;
  private readonly scopeOverlay: HTMLElement;
  private readonly scopeZoomText: HTMLElement;
  private readonly crosshairEl: HTMLElement;
  private readonly fpsText: HTMLElement;
  private readonly matchTimerText: HTMLElement;
  private readonly killsText: HTMLElement;
  private readonly killFeed: HTMLElement;
  private readonly hitmarker: HTMLElement;
  private readonly reloadBanner: HTMLElement;
  private readonly respawnBanner: HTMLElement;
  private readonly scoreboard: HTMLElement;
  private readonly scoreboardBody: HTMLElement;

  private readonly overlay: HTMLElement;
  private readonly viewMenu: HTMLElement;
  private readonly viewLobby: HTMLElement;
  private readonly viewPause: HTMLElement;
  private readonly viewSettings: HTMLElement;
  private readonly nameInput: HTMLInputElement;
  private readonly urlInput: HTMLInputElement;
  private readonly menuStatus: HTMLElement;
  private readonly lobbyList: HTMLElement;
  private readonly lobbyCount: HTMLElement;
  private readonly lobbyQrImg: HTMLImageElement;
  private readonly lobbyUrlText: HTMLElement;
  private readonly startMatchBtn: HTMLButtonElement;
  private readonly hostConfigRow: HTMLElement;
  private readonly scoreLimitSelect: HTMLSelectElement;
  private readonly durationSelect: HTMLSelectElement;
  private returnViewAfterSettings: 'menu' | 'pause' = 'menu';

  private hitmarkerTimeout: number | null = null;

  constructor(root: HTMLElement, callbacks: MenuCallbacks) {
    const savedName = localStorage.getItem('uet_player_name') || `Cadet_${Math.floor(100 + Math.random() * 899)}`;
    const defaultUrl = window.location.origin;
    const s = callbacks.initialSettings;

    root.innerHTML = `
      <div class="hud-top-left">
        <div><strong>UET FRONTLINE</strong> — <span id="hud-mode">Training Courtyard</span></div>
        <div id="hud-kills">Kills: 0</div>
      </div>
      <div class="hud-top-right">
        <div class="hud-fps-box">
          <div id="hud-timer">05:00</div>
          <div id="hud-fps">FPS: 60</div>
        </div>
        <div class="kill-feed" id="kill-feed"></div>
      </div>
      <div class="crosshair" id="crosshair">
        <div class="crosshair-line crosshair-top"></div>
        <div class="crosshair-line crosshair-bottom"></div>
        <div class="crosshair-line crosshair-left"></div>
        <div class="crosshair-line crosshair-right"></div>
        <div class="crosshair-dot"></div>
      </div>
      <div class="sniper-scope" id="sniper-scope">
        <div class="scope-ring">
          <div class="scope-line scope-h"></div>
          <div class="scope-line scope-v"></div>
          <div class="scope-tick scope-t1"></div>
          <div class="scope-tick scope-t2"></div>
          <div class="scope-tick scope-t3"></div>
          <div class="scope-tick scope-t4"></div>
          <div class="scope-center-dot"></div>
          <div class="scope-zoom-label" id="scope-zoom-label">4× | Scroll: Zoom</div>
        </div>
      </div>
      <div class="hitmarker" id="hitmarker">
        <div class="hm-bar hm-h"></div>
        <div class="hm-bar hm-v"></div>
      </div>
      <div class="reload-banner" id="reload-banner">RELOADING...</div>
      <div class="respawn-banner" id="respawn-banner">ELIMINATED — RESPAWNING...</div>
      <div class="scoreboard" id="scoreboard">
        <h3 style="margin:0 0 10px;color:#56d364">SCOREBOARD (FFA)</h3>
        <table>
          <thead><tr><th>Player</th><th>Kills</th><th>Deaths</th></tr></thead>
          <tbody id="scoreboard-body"></tbody>
        </table>
      </div>
      <div class="hud-bottom-left">
        <div>
          <div style="font-size:11px;color:#8b949e;font-weight:700">HEALTH</div>
          <div class="hp-value" id="hud-hp">100</div>
        </div>
        <div class="hp-bar-wrap"><div class="hp-bar-fill" id="hud-hp-fill"></div></div>
      </div>
      <div class="hud-bottom-right">
        <div>
          <span class="ammo-display" id="hud-ammo">30</span>
          <span class="ammo-reserve" id="hud-reserve">/ 150</span>
        </div>
        <div class="weapon-slots">
          <div class="weapon-slot active" id="slot-1">[1] AK-47 Taxila</div>
          <div class="weapon-slot" id="slot-2">[2] P92 Tactical</div>
          <div class="weapon-slot" id="slot-3">[3] M24 Sniper</div>
        </div>
      </div>

      <div class="overlay-menu" id="menu-overlay">
        <div class="menu-card">
          <h1 class="menu-title">UET FRONTLINE</h1>
          <p class="menu-tagline">One Campus. One Battlefield.</p>

          <div id="view-menu">
            <div class="field-group">
              <label for="input-name">Player Name</label>
              <input id="input-name" type="text" maxlength="18" value="${savedName}" />
            </div>
            <div class="field-group">
              <label for="input-url">LAN Server URL</label>
              <input id="input-url" type="text" value="${defaultUrl}" />
            </div>
            <div class="btn-row">
              <button class="btn-primary" id="btn-join-lan">JOIN LAN MATCH</button>
              <button class="btn-secondary" id="btn-solo">SOLO PRACTICE</button>
            </div>
            <div class="btn-row">
              <button class="btn-secondary" id="btn-open-settings">SETTINGS</button>
            </div>
            <div class="status-msg" id="menu-status"></div>
            <div class="controls-grid">
              <div><strong>WASD</strong> Move</div>
              <div><strong>Mouse</strong> Aim (Lock/Drag)</div>
              <div><strong>Space</strong> Jump</div>
              <div><strong>Left Click</strong> Shoot</div>
              <div><strong>Shift</strong> Sprint</div>
              <div><strong>Right Click</strong> Aim (ADS)</div>
              <div><strong>R</strong> Reload</div>
              <div><strong>1 / 2 / Tab</strong> Weapons / Score</div>
            </div>
          </div>

          <div id="view-lobby" style="display:none">
            <div style="font-size:14px;font-weight:700;margin-bottom:6px">
              LAN LOBBY (<span id="lobby-count">1/8</span>)
            </div>
            <div class="lobby-grid">
              <ul class="player-list" id="lobby-players"></ul>
              <div class="qr-box">
                <img id="lobby-qr" alt="LAN QR" />
                <div id="lobby-url" style="word-break:break-all"></div>
              </div>
            </div>
            <div class="host-config-row" id="host-config-row">
              <label>Score Limit
                <select id="cfg-score-limit">
                  <option value="15">15 Kills</option>
                  <option value="25" selected>25 Kills</option>
                  <option value="50">50 Kills</option>
                </select>
              </label>
              <label>Duration
                <select id="cfg-duration">
                  <option value="180">3 Minutes</option>
                  <option value="300" selected>5 Minutes</option>
                  <option value="600">10 Minutes</option>
                </select>
              </label>
            </div>
            <div class="btn-row">
              <button class="btn-primary" id="btn-start-match">START MATCH</button>
              <button class="btn-secondary" id="btn-leave-lobby">LEAVE</button>
            </div>
          </div>

          <div id="view-pause" style="display:none">
            <p style="color:#8b949e;margin-bottom:16px">Match in progress</p>
            <div class="btn-row">
              <button class="btn-primary" id="btn-resume">RESUME</button>
              <button class="btn-secondary" id="btn-pause-settings">SETTINGS</button>
              <button class="btn-secondary" id="btn-leave-match">MAIN MENU</button>
            </div>
          </div>

          <div id="view-settings" style="display:none">
            <h3 style="margin:0 0 8px;color:#56d364">SETTINGS</h3>
            <div class="settings-grid">
              <label>Mouse Sens (<span id="val-sens">${s.sensitivity.toFixed(4)}</span>)
                <input id="set-sens" type="range" min="0.0008" max="0.006" step="0.0002" value="${s.sensitivity}" />
              </label>
              <label>Touch Sens (<span id="val-tsens">${s.touchSensitivity.toFixed(4)}</span>)
                <input id="set-tsens" type="range" min="0.0015" max="0.01" step="0.0005" value="${s.touchSensitivity}" />
              </label>
              <label>FOV (<span id="val-fov">${s.fovDeg}</span>°)
                <input id="set-fov" type="range" min="58" max="92" step="1" value="${s.fovDeg}" />
              </label>
              <label>Volume (<span id="val-vol">${Math.round(s.audioVolume * 100)}</span>%)
                <input id="set-vol" type="range" min="0" max="1" step="0.05" value="${s.audioVolume}" />
              </label>
              <label>Graphics Quality
                <select id="set-gfx">
                  <option value="low" ${s.graphicsPreset === 'low' ? 'selected' : ''}>Low (Android 60fps)</option>
                  <option value="medium" ${s.graphicsPreset === 'medium' ? 'selected' : ''}>Medium</option>
                  <option value="high" ${s.graphicsPreset === 'high' ? 'selected' : ''}>High</option>
                </select>
              </label>
              <label>Mobile Button Scale (<span id="val-mscale">${s.mobileButtonScale.toFixed(1)}</span>x)
                <input id="set-mscale" type="range" min="0.8" max="1.4" step="0.1" value="${s.mobileButtonScale}" />
              </label>
              <label>Touch Controls
                <select id="set-touchmode">
                  <option value="auto" ${s.touchMode === 'auto' ? 'selected' : ''}>Auto (Mobile/Narrow)</option>
                  <option value="on" ${s.touchMode === 'on' ? 'selected' : ''}>Always On</option>
                  <option value="off" ${s.touchMode === 'off' ? 'selected' : ''}>Off</option>
                </select>
              </label>
              <label style="display:flex;align-items:center;gap:8px;padding-top:14px">
                <input id="set-lefthand" type="checkbox" ${s.leftHandedMobile ? 'checked' : ''} />
                Left-Handed Mobile Layout
              </label>
            </div>
            <div class="btn-row">
              <button class="btn-primary" id="btn-close-settings">SAVE & BACK</button>
            </div>
          </div>
        </div>
      </div>
    `;

    this.hpText = root.querySelector('#hud-hp')!;
    this.hpFill = root.querySelector('#hud-hp-fill')!;
    this.ammoText = root.querySelector('#hud-ammo')!;
    this.reserveText = root.querySelector('#hud-reserve')!;
    this.slot1 = root.querySelector('#slot-1')!;
    this.slot2 = root.querySelector('#slot-2')!;
    this.slot3 = root.querySelector('#slot-3')!;
    this.scopeOverlay = root.querySelector('#sniper-scope')!;
    this.scopeZoomText = root.querySelector('#scope-zoom-label')!;
    this.crosshairEl = root.querySelector('#crosshair')!;
    this.fpsText = root.querySelector('#hud-fps')!;
    this.matchTimerText = root.querySelector('#hud-timer')!;
    this.killsText = root.querySelector('#hud-kills')!;
    this.killFeed = root.querySelector('#kill-feed')!;
    this.hitmarker = root.querySelector('#hitmarker')!;
    this.reloadBanner = root.querySelector('#reload-banner')!;
    this.respawnBanner = root.querySelector('#respawn-banner')!;
    this.scoreboard = root.querySelector('#scoreboard')!;
    this.scoreboardBody = root.querySelector('#scoreboard-body')!;

    this.overlay = root.querySelector('#menu-overlay')!;
    this.viewMenu = root.querySelector('#view-menu')!;
    this.viewLobby = root.querySelector('#view-lobby')!;
    this.viewPause = root.querySelector('#view-pause')!;
    this.viewSettings = root.querySelector('#view-settings')!;
    this.nameInput = root.querySelector('#input-name')!;
    this.urlInput = root.querySelector('#input-url')!;
    this.menuStatus = root.querySelector('#menu-status')!;
    this.lobbyList = root.querySelector('#lobby-players')!;
    this.lobbyCount = root.querySelector('#lobby-count')!;
    this.lobbyQrImg = root.querySelector('#lobby-qr')!;
    this.lobbyUrlText = root.querySelector('#lobby-url')!;
    this.startMatchBtn = root.querySelector('#btn-start-match')!;
    this.hostConfigRow = root.querySelector('#host-config-row')!;
    this.scoreLimitSelect = root.querySelector('#cfg-score-limit')!;
    this.durationSelect = root.querySelector('#cfg-duration')!;

    root.querySelector('#btn-join-lan')!.addEventListener('click', () => {
      const name = this.nameInput.value.trim() || 'Soldier';
      localStorage.setItem('uet_player_name', name);
      callbacks.onJoinLan(name, this.urlInput.value.trim() || window.location.origin);
    });
    root.querySelector('#btn-solo')!.addEventListener('click', callbacks.onStartSolo);
    this.startMatchBtn.addEventListener('click', callbacks.onStartMatch);
    root.querySelector('#btn-leave-lobby')!.addEventListener('click', callbacks.onLeaveMatch);
    root.querySelector('#btn-resume')!.addEventListener('click', callbacks.onResume);
    root.querySelector('#btn-leave-match')!.addEventListener('click', callbacks.onLeaveMatch);

    const emitHostCfg = () => {
      callbacks.onUpdateMatchSettings({
        scoreLimit: Number(this.scoreLimitSelect.value),
        durationSec: Number(this.durationSelect.value),
      });
    };
    this.scoreLimitSelect.addEventListener('change', emitHostCfg);
    this.durationSelect.addEventListener('change', emitHostCfg);

    root.querySelector('#btn-open-settings')!.addEventListener('click', () => {
      this.returnViewAfterSettings = 'menu';
      this.showView('settings');
    });
    root.querySelector('#btn-pause-settings')!.addEventListener('click', () => {
      this.returnViewAfterSettings = 'pause';
      this.showView('settings');
    });

    const sensInput = root.querySelector<HTMLInputElement>('#set-sens')!;
    const tsensInput = root.querySelector<HTMLInputElement>('#set-tsens')!;
    const fovInput = root.querySelector<HTMLInputElement>('#set-fov')!;
    const volInput = root.querySelector<HTMLInputElement>('#set-vol')!;
    const gfxSelect = root.querySelector<HTMLSelectElement>('#set-gfx')!;
    const touchModeSelect = root.querySelector<HTMLSelectElement>('#set-touchmode')!;
    const mscaleInput = root.querySelector<HTMLInputElement>('#set-mscale')!;
    const leftCheck = root.querySelector<HTMLInputElement>('#set-lefthand')!;

    const bindRangeLabel = (input: HTMLInputElement, labelId: string, fmt: (v: number) => string) => {
      input.addEventListener('input', () => {
        const el = root.querySelector(`#${labelId}`);
        if (el) el.textContent = fmt(Number(input.value));
      });
    };
    bindRangeLabel(sensInput, 'val-sens', (v) => v.toFixed(4));
    bindRangeLabel(tsensInput, 'val-tsens', (v) => v.toFixed(4));
    bindRangeLabel(fovInput, 'val-fov', (v) => String(Math.round(v)));
    bindRangeLabel(volInput, 'val-vol', (v) => String(Math.round(v * 100)));
    bindRangeLabel(mscaleInput, 'val-mscale', (v) => v.toFixed(1));

    root.querySelector('#btn-close-settings')!.addEventListener('click', () => {
      callbacks.onSaveSettings({
        sensitivity: Number(sensInput.value),
        touchSensitivity: Number(tsensInput.value),
        fovDeg: Number(fovInput.value),
        audioVolume: Number(volInput.value),
        graphicsPreset: gfxSelect.value as GraphicsPreset,
        touchMode: touchModeSelect.value as TouchMode,
        mobileButtonScale: Number(mscaleInput.value),
        leftHandedMobile: leftCheck.checked,
      });
      this.showView(this.returnViewAfterSettings);
    });
  }

  public showView(view: 'menu' | 'lobby' | 'pause' | 'settings' | 'playing'): void {
    this.overlay.classList.toggle('hidden', view === 'playing');
    this.viewMenu.style.display = view === 'menu' ? 'block' : 'none';
    this.viewLobby.style.display = view === 'lobby' ? 'block' : 'none';
    this.viewPause.style.display = view === 'pause' ? 'block' : 'none';
    this.viewSettings.style.display = view === 'settings' ? 'block' : 'none';
  }

  public setStatusMessage(msg: string): void {
    this.menuStatus.textContent = msg;
  }

  public async loadHostQr(serverOrigin: string): Promise<void> {
    let joinUrl = serverOrigin;
    try {
      const res = await fetch(`${serverOrigin}/api/host-info`);
      if (res.ok) {
        const info = (await res.json()) as { primaryUrl?: string };
        if (info.primaryUrl) joinUrl = info.primaryUrl;
      }
    } catch {
      // Fallback to provided origin
    }
    this.lobbyUrlText.textContent = joinUrl;
    try {
      this.lobbyQrImg.src = await QRCode.toDataURL(joinUrl, { margin: 1, width: 140 });
    } catch {
      // Ignore QR fallback
    }
  }

  public updateLobby(
    players: Map<string, RemotePlayerSnapshot>,
    hostId: string,
    localId: string,
    maxPlayers: number
  ): void {
    this.lobbyCount.textContent = `${players.size}/${maxPlayers}`;
    this.lobbyList.innerHTML = '';
    players.forEach((p) => {
      const li = document.createElement('li');
      const badge = p.id === hostId ? ' [HOST]' : '';
      const you = p.id === localId ? ' (You)' : '';
      li.innerHTML = `<span>${p.name}${you}</span><span style="color:#56d364">${badge}</span>`;
      this.lobbyList.appendChild(li);
    });
    const isHost = hostId === localId;
    this.startMatchBtn.disabled = !isHost;
    this.startMatchBtn.textContent = isHost ? 'START MATCH' : 'WAITING FOR HOST...';
    this.hostConfigRow.style.display = isHost ? 'flex' : 'none';
  }

  public updateStats(
    hp: number,
    ammo: number,
    reserve: number,
    weaponId: WeaponId,
    reloading: boolean,
    alive: boolean,
    kills: number,
    fps: number,
    timeRemainingSec: number,
    modeLabel: string
  ): void {
    this.hpText.textContent = String(hp);
    this.hpFill.style.width = `${Math.max(0, Math.min(100, hp))}%`;
    this.ammoText.textContent = String(ammo);
    this.reserveText.textContent = `/ ${reserve}`;
    this.slot1.classList.toggle('active', weaponId === 'assault_rifle');
    this.slot2.classList.toggle('active', weaponId === 'pistol');
    this.slot3.classList.toggle('active', weaponId === 'sniper');
    this.reloadBanner.classList.toggle('visible', reloading && alive);
    this.respawnBanner.classList.toggle('visible', !alive);
    this.killsText.textContent = `Kills: ${kills}`;
    this.fpsText.textContent = `FPS: ${Math.round(fps)}`;
    const mins = Math.floor(timeRemainingSec / 60);
    const secs = Math.floor(timeRemainingSec % 60);
    this.matchTimerText.textContent = `${String(mins).padStart(2, '0')}:${String(secs).padStart(2, '0')}`;
    const modeEl = document.getElementById('hud-mode');
    if (modeEl) modeEl.textContent = modeLabel;
  }

  public setScoreboardVisible(visible: boolean, players?: Map<string, RemotePlayerSnapshot>): void {
    this.scoreboard.classList.toggle('visible', visible);
    if (visible && players) {
      const sorted = Array.from(players.values()).sort((a, b) => b.kills - a.kills);
      this.scoreboardBody.innerHTML = sorted
        .map((p) => `<tr><td>${p.name}</td><td>${p.kills}</td><td>${p.deaths}</td></tr>`)
        .join('');
    }
  }

  public addKillFeed(killer: string, victim: string, headshot: boolean): void {
    const item = document.createElement('div');
    item.className = 'kill-feed-item';
    item.textContent = `${killer} ${headshot ? '[HS] ' : '→ '}${victim}`;
    this.killFeed.prepend(item);
    while (this.killFeed.children.length > 5) {
      this.killFeed.lastElementChild?.remove();
    }
    setTimeout(() => item.remove(), 5000);
  }

  public setScopeOverlay(visible: boolean, zoomLevel: number): void {
    this.scopeOverlay.classList.toggle('visible', visible);
    this.crosshairEl.style.visibility = visible ? 'hidden' : 'visible';
    if (visible) {
      this.scopeZoomText.textContent = `${zoomLevel}×  |  Scroll to Zoom`;
    }
  }

  public showHitmarker(headshot: boolean): void {
    this.hitmarker.classList.toggle('headshot', headshot);
    this.hitmarker.classList.add('visible');
    if (this.hitmarkerTimeout !== null) {
      window.clearTimeout(this.hitmarkerTimeout);
    }
    this.hitmarkerTimeout = window.setTimeout(() => {
      this.hitmarker.classList.remove('visible');
    }, 120);
  }
}
