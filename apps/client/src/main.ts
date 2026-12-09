import { GameController } from './game/GameController.js';

const canvas = document.getElementById('game-canvas') as HTMLCanvasElement | null;
const uiRoot = document.getElementById('ui-root');

if (!canvas || !uiRoot) {
  throw new Error('Missing #game-canvas or #ui-root element.');
}

new GameController(canvas, uiRoot);
