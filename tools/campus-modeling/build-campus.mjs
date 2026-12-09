import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const scriptPath = path.join(__dirname, 'uet_campus.sculta');
const outGlb = path.resolve(__dirname, '../../apps/client/public/models/uet_campus.glb');
const outPng = path.join(__dirname, 'preview_uet_campus.png');

fs.mkdirSync(path.dirname(outGlb), { recursive: true });

// Ensure UTF-8 without BOM
const raw = fs.readFileSync(scriptPath, 'utf8').replace(/^\uFEFF/, '');
fs.writeFileSync(scriptPath, raw, { encoding: 'utf8' });

console.log('[campus-modeling] Running Sculta export...');
execFileSync(
  'npx',
  [
    '-y',
    'sculta-3d',
    'eval',
    '--scene',
    '--strict',
    '--out',
    '../../apps/client/public/models/uet_campus.glb',
    '--render',
    './preview_uet_campus.png',
    './uet_campus.sculta',
  ],
  { cwd: __dirname, stdio: 'inherit', shell: true }
);

const stat = fs.statSync(outGlb);
console.log(`[campus-modeling] Exported ${outGlb} (${(stat.size / 1024).toFixed(1)} KB)`);
