# Gate 1 (Main Entrance) — UET Taxila

- **Category**: `06_gates_and_infrastructure`
- **Slug**: `gate_1_main_entrance`
- **Campus Zone**: `Zone 7 — Gate 1 Southern Entrance`
- **Status**: Researched from 25 real reference photos + satellite crop; ready for accurate rebuild
- **Satellite / Location**: Southern main entrance directly north of the Gate 1 roundabout (`px 1126..1168, py 2122..2142`).

## Reference Photos (`pics/`)
Collected 25 reference images via Crawlee + Playwright (`crawl_pics.mjs`) alongside `pics/satellite_crop.png`. Key Gate 1 architectural references:
- `pics/gate1_02.jpg` — High-resolution front elevation showing the grey parabolic arch, winged crown crest with UET emblem and diamond cutouts, 4-column central canopy, red-brick central guardhouse, flanking red-brick jali piers, and gabled pedestrian portals.
- `pics/gate1_04.jpg` — Wide front view including the landscaped roundabout flowerbed and perimeter fencing.
- `pics/gate1_05.png` — Elevated panoramic view showing the stone boundary walls, `"UET TAXILA"` wall sign on the east wing, white/red portable security booth, and yellow-black Jersey barriers.
- `pics/gate1_01.jpg` — Close-up showing the raised red-and-white security boom barrier, pier window cutouts, and red-lettered arch fascia.
- `pics/gate1_08.jpg`, `pics/gate1_18.jpg` — Additional dusk/night lighting views confirming sconce and arch illumination.

## Exact Dimensions & Architecture (Real-World Match)
- **Total Span**: `~32m` wide (between outer pedestrian gate edges) × `~14m` deep (including approach booth/barriers), scaled to `42m × 20m` footprint in `UET_Taxila_Full_Campus.bbmodel`.
- **Grand Parabolic Concrete Arch**:
  - Material: Cool grey painted concrete (`#9a9ea2`), springing from `2.0m × 2.6m` side piers at `Y = 5.0m` up to `~9.2m` crown height.
  - Lower-mid pier cutouts/windows on the side arch piers (`~1.2m × 1.2m`).
  - Front arch fascia bearing **`UNIVERSITY OF ENGINEERING & TECHNOLOGY TAXILA`**.
- **Iconic Winged Butterfly Crown Crest**:
  - Swept trapezoidal grey concrete wings (`Y = 9.3m..12.2m`) with a central circular **UET Taxila emblem**, vertical slit cutouts (`|| O ||`), and `2×2` diamond perforations on each wing.
- **Central Guardhouse & 4-Column Canopy Pavilion**:
  - Positioned on the center median between inbound and outbound lanes (`X = 0, Z = 0`).
  - 4 tall grey concrete columns (`5.4m` high) supporting a criss-cross concrete canopy with a central gable/pyramid peak (`Y = 6.5m`).
  - Inner **red-brown brick guard cabin** (`3.4m × 3.6m × 3.4m`) with front service window, twin wall sconces, overhead plaque, and **open West/East doorways**.
- **Flanking Red-Brick Jali Piers & Pedestrian Portals**:
  - Red-brick piers (`2.1m × 1.8m × 4.2m`) with recessed arched white concrete jali lattice panels.
  - Outer grey concrete pedestrian portals (`2.6m × 1.8m × 4.0m`) topped by triangular gable pediments with diamond lattice cutouts and open steel gates.
- **Approach & Wing Walls**:
  - Dual open vehicle lanes (`~6.2m` clear each), yellow-black median curbs, white/red portable front security kiosk, raised red-white boom barrier arm, stone wing walls, and **`UET TAXILA`** east wing wall sign.

## Enterable Interior Plan (Open-World)
- **Central Brick Guardhouse**: Enterable through open West and East doorways (`1.1m × 2.3m`); features tiled floor slab, front service counter/desk under the window, guard chair, and CCTV monitor.
- **Front Security Kiosk**: Open-doorway portable booth on the outbound approach island.
- **Vehicle & Pedestrian Passages**: Both main vehicle lanes and both outer pedestrian gate portals are completely unobstructed for players and vehicles.

## Model Files
- Generator script: `build_gate1_bbmodel.py`
- Sculta script: `gate_1_main_entrance.sculta`
- Blockbench model: `gate_1_main_entrance.bbmodel`
- Preview render: `preview.png`
