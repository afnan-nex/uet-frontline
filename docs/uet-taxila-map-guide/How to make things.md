# How to Make Things (UET Taxila 3D Map Pipeline)

This guide documents the exact workflow for building accurate, enterable 3D buildings and landmarks for **UET FRONTLINE**.

---

## 1. Building Folder Layout
Every building or landmark lives in:
```text
UET Taxila Map/buildings/<category>/<slug>/
├── pics/                 # 20+ real reference photos + satellite_crop.png
├── research.md           # Exact dimensions, stories, materials, facade & interior plan
├── build_<slug>_bbmodel.py  # Optional custom Python generator for complex landmarks
├── <slug>.sculta         # Parametric Sculta script (units("meters"))
├── <slug>.bbmodel        # Blockbench Free-format model (modular Outliner + embedded PNGs)
└── preview.png           # Rendered front/top preview
```

---

## 2. Coordinate System & Scale
- **Origin `(0, 0, 0)`**: Maps to satellite pixel `(688, 1214)` at ground level `Y = 0`.
- **Pixel-to-Blockbench Conversion**:
  - `x = px - 688.0`
  - `z = py - 1214.0`
  - `y = 0.0` (ground top surface; earth slab extends down to `Y = -16.0`)
- **In-Game Scale**: Blockbench Free-format exports `.glb` divided by `16`; `ArenaBuilder.ts` scales `gltf.scene` by `16×` so **`1 Blockbench unit = 1 meter`** in-game.
- **Ground Rule**: Never bake `ground_satellite_guide.png` onto the `.bbmodel` ground. The campus ground uses tiled `campus_ground_grass.png` with `taxila_earth.png` slab sides (`UET Taxila Map/generator/build_ground_model.py`).

---

## 3. Step-by-Step Build Process

### Step 1: Collect & Inspect Reference Photos
1. Gather **20+ real photos** into `<slug>/pics/` (see `how to search for things and pics online.md`).
2. Inspect the photos and satellite footprint (`satellite_crop.png`).
3. Document exact dimensions, stories, materials, colors, signage, and the **enterable interior layout** in `research.md`.

### Step 2: Model Accurately (Python + Blockbench / Sculta)
- **Open-World Enterable Interiors**:
  - Leave **real doorway & window openings** (never block doors with solid walls).
  - Include floor slabs per story, interior partition walls, corridors/verandas, stairs, and room props/furniture (desks, chairs, counters, monitors, beds, etc.).
- **Visible Name Signage**:
  - Render crisp PNG signs using `rsvg-convert` from SVG (use generous canvas width like `2048×128` for long names so letters never collide or clip).
  - For curved/arched signs (like Gate 1), split the sign into edge-to-edge `chord_len` segments along the arch and slice UVs (`u0..u1`) across the banner.
  - Embed official logos (e.g. `UET Taxila Map/buildings/uettaxila_logo.png`) by reading their exact PNG `IHDR` dimensions (`width × height`) for `1:1` UV mapping.
- **Modular Outliner**:
  - Group elements cleanly (e.g., `Archway`, `Guardhouse & Canopy`, `Pedestrian Gates`, `Approach & Wing Walls`) so any part can be inspected or hand-edited in Blockbench.

### Step 3: Preview & Integrate into Full Campus
1. Generate `<slug>.bbmodel`, `<slug>.sculta`, and `preview.png`.
2. Ensure the building's satellite bounding box is registered in `EXACT_BOXES` inside `UET Taxila Map/generator/assemble_full_campus.py` (assigned to one of the 7 Campus Zones in `CAMPUS_ZONES.md`).
3. Run the campus assembler:
   ```bash
   python3 "UET Taxila Map/generator/assemble_full_campus.py"
   ```
   This rebuilds `UET Taxila Map/UET_Taxila_Full_Campus.bbmodel` and `UET Taxila Map/full_campus_preview.png`.
4. Visually inspect `preview.png`, any generated sign PNGs, and `UET_Taxila_Full_Campus.bbmodel` in Blockbench.
