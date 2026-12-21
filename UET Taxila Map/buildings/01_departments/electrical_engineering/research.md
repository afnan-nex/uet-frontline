# Department of Electrical Engineering — UET Taxila

- **Category**: `01_departments`
- **Slug**: `electrical_engineering`
- **Status**: Modeling with Sculta (`electrical_engineering.sculta`)
- **Founded**: 1975 (one of the oldest departments at UET Taxila)
- **Satellite Location** (`ground_satellite_guide.png`):
  - **Main Courtyard Block**: `px 1012..1102`, `py 602..740` (center `px 1057, py 671` → Blockbench `x = +369, z = -543`)
  - **Extension Courtyard Block**: `px 1116..1180`, `py 634..714` (center `px 1148, py 674` → Blockbench `x = +460, z = -540`)
  - **Main Entrance Side**: West facade facing `Electrical Dept Avenue` (`px 964`), paved approach plaza at `py 660..690`.

## Reference Photos (`pics/`)
- `pics/satellite_crop.png` — High-resolution cropped Google Earth satellite footprint (saved locally).
- External real-world photo references (direct download blocked inside sandbox shell — save into `pics/` manually if desired):
  - Front View (Wikimedia Commons): `https://commons.wikimedia.org/wiki/File:Electrical_engineering_department,_UET_Taxila.jpg`
  - Side View (Wikimedia Commons): `https://commons.wikimedia.org/wiki/File:Electrical_Engineering_Depratment,_Side_View,_UET_Taxila.jpg`
  - Official Department Portal & Gallery: `https://web.uettaxila.edu.pk/EED/`

## Dimensions & Architecture
- **Total Covered Area**: ~70,600 sq. ft. across Main Block, Extension Block, and Control/Automation wing.
- **Stories / Floors**: 2 full stories (`Ground Floor: 0.0–4.2m`, `First Floor: 4.2–8.2m`, roof parapet to `9.0m`, rooftop solar mounts to `9.9m`).
- **Sculta Model Footprint** (`units("meters")`, matching exact satellite proportions):
  - **Main Block (West Courtyard)**: `54m (E–W) × 78m (N–S)`, hollow courtyard `26m × 50m`, wing depth `14m`.
  - **Extension Block (East Courtyard)**: `36m (E–W) × 46m (N–S)`, hollow courtyard `14m × 24m`, wing depth `11m`.
  - **Twin Connecting Bridges**: Two covered ground+first-floor walkways linking Main Block → Extension Block (`10m` span).
- **Materials & Facade Style**:
  - Cream/sandstone painted plaster exterior walls
  - Warm Taxila brick / terracotta accent pilasters, entrance frame, and base plinth
  - Horizontal concrete sunshades (brise-soleil) above window bays
  - Deep blue-slate tilted **rooftop solar panel arrays** on all 4 main wings & extension wings (clearly visible in satellite photo)
  - Green courtyard lawn with cross-paved paths and small central courtyard kiosk/shelter

## Enterable Interior Plan (Open-World)
- **West Main Entrance Portico**: Stepped concrete terrace, 4-column shaded porch, wide double-doorway cutout (`4.0m × 2.8m`) into the Main Lobby.
- **Courtyard Access**: Open arched/rectangular doorway passages on all four sides connecting wings to the inner central courtyard.
- **Ground Floor (`y = 0.0m`)**:
  - West Wing: Main Lobby, Department Reception, Basic Electrical Engineering (BEE) Lab
  - North Wing: Electrical Machines Lab & High-Voltage Lab
  - South Wing: Lecture Theatre 1 & Lecture Theatre 2
  - East Wing: Electronics / Analog Circuits Lab + Twin Staircases to First Floor
  - Inner Perimeter: Covered colonnade veranda facing the green courtyard
- **First Floor (`y = 4.2m`)**:
  - Accessible via **East & West interior staircases**
  - Upper corridor balcony overlooking the courtyard with parapet balustrade
  - Faculty Offices, Computer Simulation & CAD Lab, Power Electronics Lab, Control & Robotics Lab, Seminar Room
- **Extension Block (East)**:
  - Enterable from Main Block via the **North & South connecting corridors**
  - Houses Control & Automation Lab, Research Offices, and inner small green courtyard

## Model Files
- Sculta script: `electrical_engineering.sculta`
- Exported GLB: `electrical_engineering.glb`
- Preview render: `preview.png`
