# AGENTS.md — UET FRONTLINE Map Building Guide

This file defines the workflow, tools, coordinate conventions, and standards for building the **UET Taxila Open-World 3D Map** incrementally with **Sculta** and **Blockbench**.

## Core Principles
1. **One Building at a Time**: Follow the order requested by the user:
   - **Research & Photos first**: Search the internet, collect reference photos into the building's `pics/` folder, crop its satellite footprint from `UET Taxila Map/Untitled/ground_satellite_guide.png`, and document dimensions, stories, materials, facade style, and **enterable interior layout** in `research.md`.
   - **Build cleanly with Sculta (`npx -y sculta-3d`)**: Parametric `.sculta` script with `units("meters")`, modular walls, real doorway/window cutouts (since players can enter buildings!), stairs/corridors/classrooms where applicable.
   - **Verify & Export**: Run `sculta-3d eval --scene --strict` to verify watertight/contact checks and generate preview PNGs, then integrate/convert into Blockbench (`.bbmodel`) or game `.glb` as appropriate.
   - **Update `PROGRESS.md`**: Immediately update the building's status, photo count, and next step after every milestone.
2. **Never Lose the Ground/Road Reference**:
   - Primary editable project: `UET Taxila Map/UET_Taxila_Ground.bbmodel` (Blockbench Free format, `4.10`).
   - Generator scripts: `UET Taxila Map/generator/build_ground_model.py` and `UET Taxila Map/generator/road_data.py`.
   - Satellite texture: `UET Taxila Map/Untitled/ground_satellite_guide.png` (`1376 × 2428`), aligned `1:1` with `UET Taxila Map/Untitled/Rectangle 90.svg`.
3. **Coordinate System (Ground & Blockbench)**:
   - Model origin `(0, 0, 0)` corresponds to satellite pixel `(688, 1214)` at ground level `y = 0`.
   - Conversion from satellite pixel `(px, py)` to Blockbench `(x, y, z)`:
     - `x = px - 688.0`
     - `z = py - 1214.0`
     - `y = 0.0` (ground top surface; slab extends down to `y = -16.0`)
   - Note on roads: `Canal Link Rd (South)` is intentionally excluded from flat roads because it is an **elevated bridge/overpass** (tracked under `06_gates_and_infrastructure/canal_link_bridge/`).
   - **Approximate Real-World Scale**: ~`1.21` SVG units ≈ `1.0 meter`.
4. **Open-World Enterable Interiors & Name Signage**:
   - Every major academic building, hostel, mosque, library, admin block, cafeteria, and gatehouse must have:
     - Exterior shell with real **doorway openings** (no solid walls blocking doors!).
     - Floor slabs per story, interior partition walls, corridors/verandas, and stairs between floors.
     - Window cutouts for authentic sightlines and daylight.
     - **Visible Building Name Signboard** above the main entrance doorway (textured banner/plaque in `.bbmodel`, signboard bar in `.sculta`) so players can immediately identify every building in-game.
     - Modular naming so individual rooms/furniture can be hand-edited later in Blockbench.
5. **Sculta Workflow**:
   - Invocation: `npx -y sculta-3d eval --scene --strict --out <out.glb> --render <preview.png> <script.sculta>`
   - Place each building's Sculta source inside its folder:
     `UET Taxila Map/buildings/<category>/<slug>/<slug>.sculta`
   - Store reference photos inside:
     `UET Taxila Map/buildings/<category>/<slug>/pics/`
   - Store notes, dimensions, satellite coordinates, and interior plan inside:
     `UET Taxila Map/buildings/<category>/<slug>/research.md`

## Directory Layout
```text
UET Taxila Map/
├── UET_Taxila_Ground.bbmodel      # Master Blockbench file (ground + 30 roads + roundabout)
├── ground_preview.png             # Ground silhouette verification
├── roads_preview.png              # Ground + roads verification
├── generator/
│   ├── build_ground_model.py      # Rebuilds ground + roads .bbmodel
│   └── road_data.py               # Traced road polylines
├── Untitled/
│   ├── Map 1.svg / Map 1.png      # Full Google Earth satellite map (1920 x 2454)
│   ├── Rectangle 90.svg           # Exact university boundary vector (1376 x 2428)
│   └── ground_satellite_guide.png # Cropped & aligned texture (+360, 0)
└── buildings/
    ├── 01_departments/
    ├── 02_academic_and_admin/
    ├── 03_hostels/
    ├── 04_mosques/
    ├── 05_amenities_and_sports/
    └── 06_gates_and_infrastructure/
```
