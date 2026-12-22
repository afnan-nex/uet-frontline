import { clamp } from '@uet-frontline/shared';

export interface InputSnapshot {
  forward: boolean;
  backward: boolean;
  left: boolean;
  right: boolean;
  jump: boolean;
  sprint: boolean;
  shootHeld: boolean;
  shootPressed: boolean;
  adsHeld: boolean;
  reloadPressed: boolean;
  scoreboardHeld: boolean;
  switchSlot: 1 | 2 | 3 | null;
  wheelDelta: number;
  yaw: number;
  pitch: number;
}

export class DesktopInput {
  private readonly canvas: HTMLCanvasElement;
  private readonly keys = new Set<string>();
  private yaw = 0;
  private pitch = 0;
  private sensitivity = 0.0022;
  private pointerLocked = false;
  private draggingLook = false;
  private lastDragX = 0;
  private lastDragY = 0;

  private shootHeld = false;
  private shootPressed = false;
  private adsHeld = false;
  private reloadPressed = false;
  private switchSlot: 1 | 2 | 3 | null = null;
  private wheelDelta = 0;
  private sensitivityScale = 1.0;
  private onPauseToggle?: () => void;

  constructor(canvas: HTMLCanvasElement, onPauseToggle?: () => void) {
    this.canvas = canvas;
    this.onPauseToggle = onPauseToggle;
    this.bindEvents();
  }

  public isPointerLocked(): boolean {
    return this.pointerLocked;
  }

  public requestPointerLock(): void {
    try {
      if (this.canvas.requestPointerLock) {
        const result = this.canvas.requestPointerLock() as unknown as Promise<void> | undefined;
        if (result && typeof result.catch === 'function') {
          result.catch(() => {
            // Pointer lock may fail on insecure LAN HTTP origins; drag fallback remains active.
          });
        }
      }
    } catch {
      // Fallback to mouse drag look
    }
  }

  public setSensitivity(sens: number): void {
    this.sensitivity = sens;
  }

  public setSensitivityScale(scale: number): void {
    this.sensitivityScale = scale;
  }

  public addRecoil(pitchDelta: number, yawDelta: number): void {
    this.pitch = clamp(this.pitch + pitchDelta, -Math.PI * 0.48, Math.PI * 0.48);
    this.yaw += yawDelta;
  }

  public consumeSnapshot(): InputSnapshot {
    const snap: InputSnapshot = {
      forward: this.keys.has('KeyW') || this.keys.has('ArrowUp'),
      backward: this.keys.has('KeyS') || this.keys.has('ArrowDown'),
      left: this.keys.has('KeyA') || this.keys.has('ArrowLeft'),
      right: this.keys.has('KeyD') || this.keys.has('ArrowRight'),
      jump: this.keys.has('Space'),
      sprint: this.keys.has('ShiftLeft') || this.keys.has('ShiftRight'),
      shootHeld: this.shootHeld,
      shootPressed: this.shootPressed,
      adsHeld: this.adsHeld,
      reloadPressed: this.reloadPressed,
      scoreboardHeld: this.keys.has('Tab'),
      switchSlot: this.switchSlot,
      wheelDelta: this.wheelDelta,
      yaw: this.yaw,
      pitch: this.pitch,
    };

    this.shootPressed = false;
    this.reloadPressed = false;
    this.switchSlot = null;
    this.wheelDelta = 0;
    return snap;
  }

  private bindEvents(): void {
    window.addEventListener('keydown', (e) => {
      if (e.code === 'Tab') e.preventDefault();
      this.keys.add(e.code);
      if (e.code === 'KeyR') this.reloadPressed = true;
      if (e.code === 'Digit1') this.switchSlot = 1;
      if (e.code === 'Digit2') this.switchSlot = 2;
      if (e.code === 'Digit3') this.switchSlot = 3;
      if (e.code === 'Escape' && !this.pointerLocked) {
        this.onPauseToggle?.();
      }
    });

    window.addEventListener('keyup', (e) => {
      this.keys.delete(e.code);
    });

    document.addEventListener('pointerlockchange', () => {
      this.pointerLocked = document.pointerLockElement === this.canvas;
      if (!this.pointerLocked) {
        this.shootHeld = false;
        this.adsHeld = false;
        this.onPauseToggle?.();
      }
    });

    this.canvas.addEventListener('mousedown', (e) => {
      if (!this.pointerLocked) {
        this.requestPointerLock();
      }
      if (e.button === 0) {
        this.shootHeld = true;
        this.shootPressed = true;
        if (!this.pointerLocked) {
          this.draggingLook = true;
          this.lastDragX = e.clientX;
          this.lastDragY = e.clientY;
        }
      } else if (e.button === 2) {
        this.adsHeld = true;
      }
    });

    window.addEventListener('mouseup', (e) => {
      if (e.button === 0) {
        this.shootHeld = false;
        this.draggingLook = false;
      } else if (e.button === 2) {
        this.adsHeld = false;
      }
    });

    this.canvas.addEventListener('contextmenu', (e) => e.preventDefault());

    window.addEventListener('wheel', (e) => {
      if (e.deltaY < 0) this.wheelDelta += 1;
      else if (e.deltaY > 0) this.wheelDelta -= 1;
    }, { passive: true });

    window.addEventListener('mousemove', (e) => {
      const effSens = this.sensitivity * this.sensitivityScale;
      if (this.pointerLocked) {
        this.yaw += e.movementX * effSens;
        this.pitch = clamp(
          this.pitch - e.movementY * effSens,
          -Math.PI * 0.48,
          Math.PI * 0.48
        );
      } else if (this.draggingLook) {
        const dx = e.clientX - this.lastDragX;
        const dy = e.clientY - this.lastDragY;
        this.lastDragX = e.clientX;
        this.lastDragY = e.clientY;
        this.yaw += dx * effSens;
        this.pitch = clamp(
          this.pitch - dy * effSens,
          -Math.PI * 0.48,
          Math.PI * 0.48
        );
      }
    });
  }
}
