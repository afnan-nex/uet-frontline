export type GraphicsPreset = 'low' | 'medium' | 'high';
export type TouchMode = 'auto' | 'on' | 'off';

export interface GameSettings {
  sensitivity: number;
  touchSensitivity: number;
  fovDeg: number;
  audioVolume: number;
  graphicsPreset: GraphicsPreset;
  touchMode: TouchMode;
  leftHandedMobile: boolean;
  mobileButtonScale: number;
}

const STORAGE_KEY = 'uet_frontline_settings_v1';

export const DEFAULT_SETTINGS: GameSettings = {
  sensitivity: 0.0022,
  touchSensitivity: 0.0045,
  fovDeg: 66,
  audioVolume: 0.45,
  graphicsPreset: 'medium',
  touchMode: 'auto',
  leftHandedMobile: false,
  mobileButtonScale: 1.0,
};

export class SettingsManager {
  private settings: GameSettings;

  constructor() {
    this.settings = this.load();
  }

  public get(): GameSettings {
    return { ...this.settings };
  }

  public update(partial: Partial<GameSettings>): GameSettings {
    this.settings = { ...this.settings, ...partial };
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(this.settings));
    } catch {
      // Ignore storage quota errors
    }
    return this.get();
  }

  private load(): GameSettings {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      if (!raw) return { ...DEFAULT_SETTINGS };
      const parsed = JSON.parse(raw) as Partial<GameSettings>;
      return {
        ...DEFAULT_SETTINGS,
        ...parsed,
      };
    } catch {
      return { ...DEFAULT_SETTINGS };
    }
  }
}
