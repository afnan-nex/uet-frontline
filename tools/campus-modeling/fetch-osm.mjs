import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

// UET Taxila central coordinates (Academic/Admin/Library/Mosque core)
const CENTER_LAT = 33.7668;
const CENTER_LON = 72.8235;
const RADIUS_M = 500;

const query = `
[out:json][timeout:30];
(
  way["building"](around:${RADIUS_M},${CENTER_LAT},${CENTER_LON});
  way["highway"](around:${RADIUS_M},${CENTER_LAT},${CENTER_LON});
  way["leisure"="park"](around:${RADIUS_M},${CENTER_LAT},${CENTER_LON});
  way["leisure"="pitch"](around:${RADIUS_M},${CENTER_LAT},${CENTER_LON});
);
out body;
>;
out skel qt;
`;

const outPath = path.join(__dirname, 'uet_taxila_osm.json');

console.log('[fetch-osm] Querying OpenStreetMap Overpass API for UET Taxila...');
const res = await fetch('https://overpass-api.de/api/interpreter', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/x-www-form-urlencoded',
    'User-Agent': 'UET-Frontline-Campus-Mapper/1.0',
    Accept: 'application/json',
  },
  body: 'data=' + encodeURIComponent(query),
});

if (!res.ok) {
  throw new Error(`Overpass API error: ${res.status} ${res.statusText}`);
}

const data = await res.json();
fs.writeFileSync(outPath, JSON.stringify(data, null, 2), 'utf8');

const ways = data.elements.filter((e) => e.type === 'way');
const buildings = ways.filter((w) => w.tags?.building);
const highways = ways.filter((w) => w.tags?.highway);
const named = ways.filter((w) => w.tags?.name);

console.log(`[fetch-osm] Saved ${outPath}`);
console.log(`[fetch-osm] Total elements: ${data.elements.length}, Buildings: ${buildings.length}, Streets/Paths: ${highways.length}`);
console.log('[fetch-osm] Named features:');
for (const w of named) {
  console.log(`  - ${w.tags.name} (${w.tags.building ? 'building' : w.tags.highway ? `highway:${w.tags.highway}` : 'other'})`);
}
