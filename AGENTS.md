# AGENTS.md — UET FRONTLINE Map Building Guide

This file defines the workflow, tools, coordinate conventions, campus zones, and standards for building the **UET Taxila Open-World 3D Map** step-by-step with **Sculta** and **Blockbench**.

## Core Rules
1. **Work in Clear Steps (One Target at a Time)**:
   - Never rush or dump everything at once. Follow the user's step-by-step order:
     1. **Collect Real Reference Photos first**: Gather 20+ real photos from the internet (e.g. via Playwright/Crawlee or Wikimedia Commons) into the building's `pics/` folder, inspect them, and document exact dimensions, stories, materials, facade details, and **enterable interior layout** in `research.md`.
     2. **Build accurately to match the real building**: Use **Sculta** (`npx -y sculta-3d`) with `units("meters")` and/or **Blockbench** (`.bbmodel`), with real doorway/window cutouts, interior rooms/classrooms, stairs, and **visible building name signboard** above the main entrance doorway.
     3. **Verify & Integrate**: Preview/inspect, update `UET_Taxila_Full_Campus.bbmodel`, and update `PROGRESS.md`.
2. **Ground & Reference Rules**:
   - **Do NOT bake the satellite image onto the `.bbmodel` ground**: Keep `UET Taxila Map/Untitled/ground_satellite_guide.png` (`1376 × 2428`) and `Map 1.png` saved locally for reference only.
   - The `.bbmodel` ground (`UET_Taxila_Ground.bbmodel` & `UET_Taxila_Full_Campus.bbmodel`) uses clean tiled green grass (`campus_ground_grass.png`) with earth slab sides (`taxila_earth.png`).
   - Primary generators: `UET Taxila Map/generator/build_ground_model.py`, `road_data.py`, `vegetation_data.py`, and `assemble_full_campus.py`.
3. **7 Campus Zones (Mirrored in Blockbench Outliner)**:
   Always organize and reference work by the 7 zones defined in `UET Taxila Map/CAMPUS_ZONES.md`:
   - `Zone 1` — North Sports & Masjid Core
   - `Zone 2` — North-East Hostels Quarter
   - `Zone 3` — West Faculty Residential Colony
   - `Zone 4` — Central Academic & Admin Spine
   - `Zone 5` — East Engineering Wing
   - `Zone 6` — Ravine, Orchard & Canal Corridor
   - `Zone 7` — Gate 1 Southern Entrance
4. **Coordinate System (Ground & Blockbench)**:
   - Model origin `(0, 0, 0)` corresponds to satellite pixel `(688, 1214)` at ground level `y = 0`.
   - Conversion from satellite pixel `(px, py)` to Blockbench `(x, y, z)`:
     - `x = px - 688.0`
     - `z = py - 1214.0`
     - `y = 0.0` (ground top surface; slab extends down to `y = -16.0`)
   - Note on roads: `Canal Link Rd (South)` is intentionally excluded from flat roads because it is an **elevated bridge/overpass** (`06_gates_and_infrastructure/canal_link_bridge/`).
   - **Scale**: Blockbench Free-format exports `.glb` divided by `16`; `ArenaBuilder.ts` scales `gltf.scene` by `16×` so `1 Blockbench unit = 1 meter` in-game.
5. **Open-World Enterable Interiors & Name Signage**:
   - Every major academic building, hostel, mosque, library, admin block, cafeteria, and gatehouse must have:
     - Real **doorway & window openings** (no solid walls blocking doors!).
     - Floor slabs per story, interior partition walls, corridors/verandas, stairs, and room furniture/props.
     - **Visible Building Name Signboard** above the main entrance doorway.
     - Modular Outliner naming so individual rooms/props can be hand-edited in Blockbench.
6. **Sculta Workflow**:
   - Invocation: `npx -y sculta-3d eval --scene --strict --out <out.glb> --render <preview.png> <script.sculta>`
   - Building folder layout: `UET Taxila Map/buildings/<category>/<slug>/` (`pics/`, `research.md`, `<slug>.sculta`, `<slug>.bbmodel`, `preview.png`).
