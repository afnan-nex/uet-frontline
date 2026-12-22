import { clamp } from '@uet-frontline/shared';
import type { TouchMode } from '../settings/SettingsManager.js';
import type { InputSnapshot } from './DesktopInput.js';

export class MobileTouchInput {
  private readonly container: HTMLElement;
  private readonly joyBase: HTMLElement;
  private readonly joyKnob: HTMLElement;
  private readonly lookZone: HTMLElement;

  private touchSensitivity = 0.0045;
  private leftHanded = false;
  private touchMode: TouchMode = 'auto';
  private wantsVisible = false;
  private enabled = false;

  private joyPointerId: number | null = null;
  private joyOriginX = 0;
  private joyOriginY = 0;
  private joyVecX = 0;
  private joyVecY = 0;

  private lookPointerId: number | null = null;
  private lastLookX = 0;
  private lastLookY = 0;

  private yaw = 0;
  private pitch = 0;
  private shootHeld = false;
  private shootPressed = false;
  private adsHeld = false;
  private jumpHeld = false;
  private reloadPressed = false;
  private scoreboardHeld = false;
  private switchSlot: 1 | 2 | null = null;
  private onPause?: () => void;

  public static isTouchDevice(): boolean {
    return (
      'ontouchstart' in window ||
      navigator.maxTouchPoints > 0 ||
      window.matchMedia('(pointer: coarse)').matches ||
      /Android|webOS|iPhone|iPad|iPod|BlackBerry|IEMobile|Opera Mini/i.test(navigator.userAgent) ||
      window.innerWidth <= 920
    );
  }

  public shouldUseTouch(): boolean {
    if (this.touchMode === 'on') return true;
    if (this.touchMode === 'off') return false;
    return MobileTouchInput.isTouchDevice();
  }

  constructor(uiRoot: HTMLElement, onPause?: () => void) {
    this.onPause = onPause;
    this.container = document.createElement('div');
    this.container.className = 'mobile-controls hidden';
    this.container.innerHTML = `
      <div class="mobile-look-zone" id="mobile-look-zone"></div>
      <div class="mobile-joy-zone" id="mobile-joy-base">
        <div class="mobile-joy-knob" id="mobile-joy-knob"></div>
      </div>
      <div class="mobile-actions" id="mobile-actions">
        <button class="m-btn m-btn-fire" id="m-fire" type="button">FIRE</button>
        <button class="m-btn m-btn-ads" id="m-ads" type="button">ADS</button>
        <button class="m-btn m-btn-jump" id="m-jump" type="button">JUMP</button>
        <button class="m-btn m-btn-reload" id="m-reload" type="button">R</button>
        <button class="m-btn m-btn-swap" id="m-swap" type="button">1/2</button>
      </div>
      <div class="mobile-top-btns">
        <button class="m-mini-btn" id="m-pause" type="button">||</button>
        <button class="m-mini-btn" id="m-score" type="button">TAB</button>
      </div>
    `;
    uiRoot.appendChild(this.container);

    this.joyBase = this.container.querySelector('#mobile-joy-base')!;
    this.joyKnob = this.container.querySelector('#mobile-joy-knob')!;
    this.lookZone = this.container.querySelector('#mobile-look-zone')!;

    this.bindEvents();
    window.addEventListener('resize', () => this.refreshVisibility());
  }

  public setVisible(visible: boolean): void {
    this.wantsVisible = visible;
    this.refreshVisibility();
  }

  private refreshVisibility(): void {
    this.enabled = this.wantsVisible && this.shouldUseTouch();
    this.container.classList.toggle('hidden', !this.enabled);
    if (!this.enabled) {
      this.resetState();
    }
  }

  public applySettings(
    touchSensitivity: number,
    leftHanded: boolean,
    buttonScale: number,
    touchMode: TouchMode
  ): void {
    this.touchSensitivity = touchSensitivity;
    this.leftHanded = leftHanded;
    this.touchMode = touchMode;
    this.container.classList.toggle('left-handed', this.leftHanded);
    this.container.style.setProperty('--m-scale', String(buttonScale));
    this.refreshVisibility();
  }

  public syncOrientation(yaw: number, pitch: number): void {
    this.yaw = yaw;
    this.pitch = pitch;
  }

  public consumeSnapshot(): Partial<InputSnapshot> & { active: boolean } {
    if (!this.enabled) {
      return { active: false };
    }

    const deadzone = 0.22;
    const forward = this.joyVecY < -deadzone;
    const backward = this.joyVecY > deadzone;
    const left = this.joyVecX < -deadzone;
    const right = this.joyVecX > deadzone;
    const sprint = this.joyVecY < -0.78;

    const snap: Partial<InputSnapshot> & { active: boolean } = {
      active: true,
      forward,
      backward,
      left,
      right,
      jump: this.jumpHeld,
      sprint,
      shootHeld: this.shootHeld,
      shootPressed: this.shootPressed,
      adsHeld: this.adsHeld,
      reloadPressed: this.reloadPressed,
      scoreboardHeld: this.scoreboardHeld,
      switchSlot: this.switchSlot,
      wheelDelta: 0,
      yaw: this.yaw,
      pitch: this.pitch,
    };

    this.shootPressed = false;
    this.reloadPressed = false;
    this.switchSlot = null;
    return snap;
  }

  private resetState(): void {
    this.joyPointerId = null;
    this.lookPointerId = null;
    this.joyVecX = 0;
    this.joyVecY = 0;
    this.joyKnob.style.transform = 'translate(-50%, -50%)';
    this.shootHeld = false;
    this.adsHeld = false;
    this.jumpHeld = false;
  }

  private bindEvents(): void {
    const maxRadius = 46;

    this.joyBase.addEventListener('pointerdown', (e) => {
      e.preventDefault();
      if (this.joyPointerId !== null) return;
      this.joyPointerId = e.pointerId;
      this.joyBase.setPointerCapture(e.pointerId);
      const rect = this.joyBase.getBoundingClientRect();
      this.joyOriginX = rect.left + rect.width / 2;
      this.joyOriginY = rect.top + rect.height / 2;
    });

    this.joyBase.addEventListener('pointermove', (e) => {
      if (!this.enabled || e.pointerId !== this.joyPointerId) return;
      e.preventDefault();
      const dx = e.clientX - this.joyOriginX;
      const dy = e.clientY - this.joyOriginY;
      const dist = Math.hypot(dx, dy);
      const clamped = Math.min(maxRadius, dist);
      const angle = Math.atan2(dy, dx);
      const ox = Math.cos(angle) * clamped;
      const oy = Math.sin(angle) * clamped;
      this.joyVecX = ox / maxRadius;
      this.joyVecY = oy / maxRadius;
      this.joyKnob.style.transform = `translate(calc(-50% + ${ox}px), calc(-50% + ${oy}px))`;
    });

    const releaseJoy = (e: PointerEvent) => {
      if (e.pointerId !== this.joyPointerId) return;
      this.joyPointerId = null;
      this.joyVecX = 0;
      this.joyVecY = 0;
      this.joyKnob.style.transform = 'translate(-50%, -50%)';
    };
    this.joyBase.addEventListener('pointerup', releaseJoy);
    this.joyBase.addEventListener('pointercancel', releaseJoy);

    this.lookZone.addEventListener('pointerdown', (e) => {
      e.preventDefault();
      if (this.lookPointerId !== null) return;
      this.lookPointerId = e.pointerId;
      this.lookZone.setPointerCapture(e.pointerId);
      this.lastLookX = e.clientX;
      this.lastLookY = e.clientY;
    });

    this.lookZone.addEventListener('pointermove', (e) => {
      if (!this.enabled || e.pointerId !== this.lookPointerId) return;
      e.preventDefault();
      const dx = e.clientX - this.lastLookX;
      const dy = e.clientY - this.lastLookY;
      this.lastLookX = e.clientX;
      this.lastLookY = e.clientY;
      this.yaw += dx * this.touchSensitivity;
      this.pitch = clamp(
        this.pitch - dy * this.touchSensitivity,
        -Math.PI * 0.48,
        Math.PI * 0.48
      );
    });

    const releaseLook = (e: PointerEvent) => {
      if (e.pointerId !== this.lookPointerId) return;
      this.lookPointerId = null;
    };
    this.lookZone.addEventListener('pointerup', releaseLook);
    this.lookZone.addEventListener('pointercancel', releaseLook);

    const fireBtn = this.container.querySelector('#m-fire')!;
    fireBtn.addEventListener('pointerdown', (e) => {
      e.preventDefault();
      this.shootHeld = true;
      this.shootPressed = true;
    });
    fireBtn.addEventListener('pointerup', () => {
      this.shootHeld = false;
    });
    fireBtn.addEventListener('pointercancel', () => {
      this.shootHeld = false;
    });

    const adsBtn = this.container.querySelector('#m-ads')!;
    adsBtn.addEventListener('pointerdown', (e) => {
      e.preventDefault();
      this.adsHeld = !this.adsHeld;
      adsBtn.classList.toggle('active', this.adsHeld);
    });

    const jumpBtn = this.container.querySelector('#m-jump')!;
    jumpBtn.addEventListener('pointerdown', (e) => {
      e.preventDefault();
      this.jumpHeld = true;
    });
    jumpBtn.addEventListener('pointerup', () => {
      this.jumpHeld = false;
    });
    jumpBtn.addEventListener('pointercancel', () => {
      this.jumpHeld = false;
    });

    this.container.querySelector('#m-reload')!.addEventListener('pointerdown', (e) => {
      e.preventDefault();
      this.reloadPressed = true;
    });

    let currentSlot: 1 | 2 = 1;
    this.container.querySelector('#m-swap')!.addEventListener('pointerdown', (e) => {
      e.preventDefault();
      currentSlot = currentSlot === 1 ? 2 : 1;
      this.switchSlot = currentSlot;
    });

    this.container.querySelector('#m-pause')!.addEventListener('pointerdown', (e) => {
      e.preventDefault();
      this.onPause?.();
    });

    const scoreBtn = this.container.querySelector('#m-score')!;
    scoreBtn.addEventListener('pointerdown', (e) => {
      e.preventDefault();
      this.scoreboardHeld = true;
    });
    scoreBtn.addEventListener('pointerup', () => {
      this.scoreboardHeld = false;
    });
    scoreBtn.addEventListener('pointercancel', () => {
      this.scoreboardHeld = false;
    });
  }
}
