import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const elements = [];
const groups = new Map();

function addCube(groupName, name, minX, minY, minZ, maxX, maxY, maxZ, color) {
  const uuid = crypto.randomUUID();
  elements.push({
    name,
    box_uv: false,
    rescale: false,
    locked: false,
    from: [minX, minY, minZ],
    to: [maxX, maxY, maxZ],
    autouv: 0,
    color,
    origin: [(minX + maxX) / 2, (minY + maxY) / 2, (minZ + maxZ) / 2],
    type: 'cube',
    uuid,
  });
  if (!groups.has(groupName)) {
    groups.set(groupName, []);
  }
  groups.get(groupName).push(uuid);
}

// 1. component_01_terrain (Babylon Y-up: X, Y_up, Z_north)
addCube('01_terrain', 'ground_base', -130, -0.5, -130, 130, 0, 130, 2);
addCube('01_terrain', 'lawn_quad_nw', -45, 0, 13, -3, 0.08, 55, 2);
addCube('01_terrain', 'lawn_quad_ne', 3, 0, 13, 45, 0.08, 55, 2);

// 2. component_02_academic_blocks
addCube('02_academic_blocks', 'main_academic_block', -49.8, 0, -59.3, 38.0, 12.0, -12.9, 6);
addCube('02_academic_blocks', 'main_academic_roof', -50.1, 12.0, -59.6, 38.3, 12.6, -12.6, 7);
addCube('02_academic_blocks', 'east_engg_block', 67.4, 0, -56.1, 111.2, 11.0, 13.3, 4);
addCube('02_academic_blocks', 'east_engg_roof', 67.1, 11.0, -56.4, 111.5, 11.6, 13.6, 7);
addCube('02_academic_blocks', 'west_block', -123.1, 0, -58.85, -95.7, 10.0, -15.75, 6);
addCube('02_academic_blocks', 'west_block_roof', -123.4, 10.0, -59.15, -95.4, 10.5, -15.45, 7);
addCube('02_academic_blocks', 'nw_block', -91.55, 0, 79.4, -71.85, 10.0, 112.8, 4);
addCube('02_academic_blocks', 'nw_block_roof', -91.85, 10.0, 79.1, -71.55, 10.5, 113.1, 7);
addCube('02_academic_blocks', 'se_block', 67.45, 0, -122.35, 124.55, 12.0, -85.65, 6);
addCube('02_academic_blocks', 'se_block_roof', 67.15, 12.0, -122.65, 124.85, 12.6, -85.35, 7);

// 3. component_03_road_network
addCube('03_road_network', 'road_south_spine', -128, 0, -79, 128, 0.06, -73, 0);
addCube('03_road_network', 'road_west_spine', -61, 0, -73, -55, 0.06, 125, 0);
addCube('03_road_network', 'road_east_spine', 53, 0, -73, 59, 0.06, 125, 0);
addCube('03_road_network', 'road_gate_entry', -4, 0, -129, 4, 0.06, -79, 0);
addCube('03_road_network', 'parking_main', -34, 0, -97, -6, 0.06, -83, 1);
addCube('03_road_network', 'parking_east', 39, 0, 18, 53, 0.06, 42, 1);

// 4. component_04_boundaries
addCube('04_boundaries', 'wall_north', -130, 0, 129.2, 130, 3.5, 130, 4);
addCube('04_boundaries', 'wall_east', 129.2, 0, -129.2, 130, 3.5, 129.2, 4);
addCube('04_boundaries', 'wall_west', -130, 0, -129.2, -129.2, 3.5, 129.2, 4);
addCube('04_boundaries', 'wall_south_w', -130, 0, -130, -9.2, 3.5, -129.2, 4);
addCube('04_boundaries', 'wall_south_e', 9.2, 0, -130, 130, 3.5, -129.2, 4);
addCube('04_boundaries', 'gate_pillar_w', -9.2, 0, -130.8, -6.8, 6.0, -128.4, 6);
addCube('04_boundaries', 'gate_pillar_e', 6.8, 0, -130.8, 9.2, 6.0, -128.4, 6);
addCube('04_boundaries', 'gate_arch', -9.2, 6.0, -130.9, 9.2, 7.8, -128.3, 6);
addCube('04_boundaries', 'guard_house', -14.75, 0, -127, -10.25, 3.2, -123, 4);

// 5. component_05_vegetation
const treeCoords = [
  [-52, -50], [-52, -20], [-52, 10], [-52, 40], [-52, 70],
  [50, -50], [50, -20], [50, 10], [50, 40], [50, 70],
  [-24, 24], [-24, 44], [24, 24], [24, 44],
];
treeCoords.forEach(([tx, tz], i) => {
  addCube('05_vegetation', `tree_${i + 1}_trunk`, tx - 0.32, 0, tz - 0.32, tx + 0.32, 2.8, tz + 0.32, 5);
  addCube('05_vegetation', `tree_${i + 1}_canopy`, tx - 1.8, 2.5, tz - 1.8, tx + 1.8, 5.8, tz + 1.8, 2);
});

const outliner = Array.from(groups.entries()).map(([name, children]) => ({
  name,
  origin: [0, 0, 0],
  color: 0,
  uuid: crypto.randomUUID(),
  export: true,
  mirror_uv: false,
  isOpen: true,
  locked: false,
  visibility: true,
  autouv: 0,
  children,
}));

const bbmodel = {
  meta: {
    format_version: '4.10',
    model_format: 'free',
    box_uv: false,
  },
  name: 'uet_taxila_campus',
  model_identifier: 'uet_taxila_campus',
  visible_box: [260, 40, 260],
  variable_placeholders: '',
  resolution: { width: 16, height: 16 },
  elements,
  outliner,
  textures: [],
};

const outPath = path.resolve(__dirname, '../uet_taxila_campus.bbmodel');
fs.writeFileSync(outPath, JSON.stringify(bbmodel, null, 2), 'utf8');
console.log(`[export-components-bbmodel] Created ${outPath} (${elements.length} cubes across ${outliner.length} groups)`);
