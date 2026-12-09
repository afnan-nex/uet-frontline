import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const collidersPath = path.resolve(__dirname, '../../packages/shared/src/osm_colliders.ts');
const raw = fs.readFileSync(collidersPath, 'utf8');
const match = raw.match(/UET_OSM_COLLIDERS:\s*AabbCollider\[\]\s*=\s*(\[[\s\S]*?\]);/);
if (!match) {
  throw new Error('Could not parse UET_OSM_COLLIDERS');
}

const colliders = JSON.parse(match[1]);

const elements = colliders.map((c, idx) => ({
  name: c.id,
  box_uv: false,
  rescale: false,
  locked: false,
  from: [c.minX, c.minY, c.minZ],
  to: [c.maxX, c.maxY, c.maxZ],
  autouv: 0,
  color: c.tag === 'ground' ? 2 : c.tag === 'cover' ? 5 : idx % 8,
  origin: [
    (c.minX + c.maxX) / 2,
    (c.minY + c.maxY) / 2,
    (c.minZ + c.maxZ) / 2,
  ],
  type: 'cube',
  uuid: crypto.randomUUID(),
}));

const bbmodel = {
  meta: {
    format_version: '4.10',
    model_format: 'free',
    box_uv: false,
  },
  name: 'uet_campus',
  model_identifier: 'uet_campus',
  visible_box: [160, 40, 160],
  variable_placeholders: '',
  resolution: { width: 16, height: 16 },
  elements,
  outliner: elements.map((e) => e.uuid),
  textures: [],
};

const outPath = path.join(__dirname, 'uet_campus_starter.bbmodel');
fs.writeFileSync(outPath, JSON.stringify(bbmodel, null, 2), 'utf8');
console.log(`[export-bbmodel] Wrote ${outPath} (${elements.length} cubes)`);
