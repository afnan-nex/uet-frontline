# UET Taxila Campus — Terrain Analysis, 7 Zones & Blockbench Guide

## 1. Thorough Terrain Analysis (Not Everything Is Green Grass!)
Looking closely at `ground_satellite_guide.png`, UET Taxila sits on **varied Taxila terrain**—not a single flat green lawn:

1. **Base Terrain (Taxila Sandy/Earthy Loam)**:
   - Most of the open ground (south hillside around TasteeZ/Water Tower, margins east of hostels, outer perimeter strips) is **dry, warm sandy-brown/taupe earth** with scattered scrub.
2. **Paved Concrete & Brick Academic Plazas**:
   - The **Central Academic Core** (`px 530..940, py 580..1020`) and **East Engineering Wing** (`px 960..1240, py 580..1020`) sit on paved concrete/sandstone aprons with shaded courtyard gardens.
3. **Dry Clay / Earth Sports Ground (North-West)**:
   - `px 265..470, py 15..285` is a **packed dusty earth/clay athletic ground** (not lush grass), bordered by tall trees.
4. **Manicured Green Lawns & Parks**:
   - Real green lawns are concentrated in specific quads: *Central Campus Lawn* (`px 385..515, py 590..895`), *Masjid-i-Bilal Garden*, *Colony Central Park* (`px 160..345, py 685..768`), and inner hostel/department courtyards.
5. **Dharma Raja Ravine / Nala & South Ridge Slope**:
   - Just south of Dr. Abdul Qadeer Khan Rd (`py 1120..1360`), the terrain drops into a **natural ravine/creek bed** lined with dense wild trees and scrub.
6. **Agricultural Crop Terraces & Taxila Canal**:
   - East of Gate 1 Main Blvd (`px 1105..1280, py 1045..1185`) are **terraced green crop fields**; further south (`py 1734..1752`), the **Taxila Canal** runs east–west underneath `Canal Link Bridge`.

---

## 2. Campus Divided Into 7 Clean Zones (Mirrored in Blockbench Outliner)

| Zone | Name | Satellite Pixel Bounds (`px`, `py`) | Blockbench `X`, `Z` Bounds | Key Contents |
|---|---|---|---|---|
| **Zone 1** | **North Sports & Masjid Core** | `px 260..735, py 10..560` | `X: [-428, +47], Z: [-1204, -654]` | NW Sports Ground, Sports Complex, Gate 2, Masjid-i-Bilal, Cafeteria, Auditorium, Central Library, Bilal Hall |
| **Zone 2** | **North-East Hostels Quarter** | `px 740..1260, py 40..570` | `X: [+52, +572], Z: [-1174, -644]` | Jabir Bin Hayyan Hall, Quaid-e-Azam Hall, Abu Bakr Hall, Allama Iqbal Hall, Energy Engg |
| **Zone 3** | **West Faculty Residential Colony** | `px 10..380, py 310..1180` | `X: [-678, -308], Z: [-904, -34]` | 13 Colony Streets, Colony Central Park, Jamia Masjid Ghousia, South-West Green Belt |
| **Zone 4** | **Central Academic & Admin Spine** | `px 380..955, py 570..1115` | `X: [-308, +267], Z: [-644, -99]` | Central Lawn, Medical Center, Admin Block, Basic Sciences, Workshop, Mechanical, Combined Block, Computer Engg, Industrial, Mechatronics, Campus Bank, Bus Stand |
| **Zone 5** | **East Engineering Wing** | `px 955..1290, py 570..1030` | `X: [+267, +602], Z: [-644, -184]` | Electrical Engg (main + ext), Software Engg, Computer Science, Civil Engg |
| **Zone 6** | **Ravine, Orchard & Canal Corridor** | `px 880..1300, py 1030..1800` | `X: [+192, +612], Z: [-184, +586]` | Dharma Raja Ravine, East Crop Field, East Orchard, Fatima Girls Hostel, Water Tower, Taxila Canal, Canal Link Bridge |
| **Zone 7** | **Gate 1 Southern Entrance** | `px 720..1280, py 1800..2428` | `X: [+32, +592], Z: [+586, +1214]` | Research & TITE Center, TasteeZ UET Branch, Ayesha Girls Hostel, Foreign Faculty Hostel, Gate 1, Gate 1 Roundabout |

---

## 3. How to Move Around in Blockbench & Point Out Any Spot

### Moving Around in Blockbench
- **Orbit / Rotate Camera**: Hold **Right Mouse Button** and drag
- **Pan (Slide Sideways)**: Hold **Middle Mouse Button** (or **Shift + Right Mouse Button**) and drag
- **Zoom In / Out**: **Mouse Wheel**
- **Focus on Any Building**: Click it in the **Outliner** (right panel) and press **`F`**
- **Hide / Show a Whole Zone**: Click the **eye icon** next to `Zone 1`..`Zone 7` in the Outliner so you only see the area you're working on!
- **Top-Down Map View**: Press **`Numpad 5`** (or click the **Y** axis on the top-right gizmo)

### How to Tell Me What to Edit
1. **By Zone + Name** *(easiest)*: Look at the Outliner on the right, e.g.:
   > *"In **Zone 5 — East Engineering Wing**, move **Software** 10 units south"*
2. **By Exact Coordinate**: Click any block/cube in Blockbench and read the **Position (`X`, `Y`, `Z`)** numbers in the top-left **Transform** panel, e.g.:
   > *"At `X = 370, Z = -543`, add a parking lot next to Electrical"*
   - Ground surface is always `Y = 0`
   - `-Z` is **North** (top of campus), `+Z` is **South** (Gate 1)
   - `-X` is **West** (Colony/Masjid), `+X` is **East** (Electrical/Canal)
