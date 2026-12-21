# PROGRESS.md — UET Taxila Open-World 3D Map

**Status: 44 / 44 Buildings Complete** (all have `.sculta`, enterable `.bbmodel` with textured nameplate signboard above the main doorway, `preview.png`, and `research.md`).

**Legend**: `[x]` Done | `[~]` In Progress | `[ ]` Not Started

---

## Phase 0 — Base Terrain, Tools & Roads
- [x] Inspect repository & extract `UET Taxila Map/Untitled.zip` (`Map 1.svg` + `Rectangle 90.svg`)
- [x] Verify exact alignment of `Rectangle 90.svg` on `Map 1.png` (`dx=+360, dy=0`)
- [x] Build exact-silhouette ground slab with satellite guide texture in `UET_Taxila_Ground.bbmodel`
- [x] Verify closed mesh normals (`72/72` top `+Y`, `72/72` bottom `-Y`, `74/74` sides outward)
- [x] Install **Blockbench 5.2.4** (`blockbench-bin 5.2.4-1`) on Linux
- [x] Trace & build road network in `UET_Taxila_Ground.bbmodel` (**30 roads + 1 roundabout**, 384 road elements)
- [x] Remove `Main Blvd West Split` and flat `Canal Link Rd (South)` (bridge modeled separately)
- [x] Catalog all campus buildings & create 44 building folders (`pics/` + `research.md`)
- [x] Create `AGENTS.md` (with building name signage rule) and `PROGRESS.md`

---

## Phase 1 — Departments (`01_departments/`) — 14 / 14 Complete
| # | Department | Folder | Pics | Research | Sculta | `.bbmodel` + Sign | Enterable |
|---|---|---|---|---|---|---|---|
| 1 | Electrical Engineering | `01_departments/electrical_engineering` | 1 (+URLs) | [x] | [x] | [x] | [x] |
| 2 | Computer Engineering | `01_departments/computer_engineering` | 0 (+URL) | [x] | [x] | [x] | [x] |
| 3 | Software Engineering | `01_departments/software_engineering` | 0 | [x] | [x] | [x] | [x] |
| 4 | Computer Science | `01_departments/computer_science` | 0 | [x] | [x] | [x] | [x] |
| 5 | Telecommunication Engineering | `01_departments/telecommunication_engineering` | 0 | [x] | [x] | [x] | [x] |
| 6 | Civil Engineering | `01_departments/civil_engineering` | 0 | [x] | [x] | [x] | [x] |
| 7 | Environmental Engineering | `01_departments/environmental_engineering` | 0 | [x] | [x] | [x] | [x] |
| 8 | Mechanical Engineering | `01_departments/mechanical_engineering` | 0 | [x] | [x] | [x] | [x] |
| 9 | Industrial Engineering | `01_departments/industrial_engineering` | 0 | [x] | [x] | [x] | [x] |
| 10 | Electronics Engineering | `01_departments/electronics_engineering` | 0 | [x] | [x] | [x] | [x] |
| 11 | Metallurgy & Materials | `01_departments/metallurgy_and_materials` | 0 | [x] | [x] | [x] | [x] |
| 12 | Mechatronics Engineering | `01_departments/mechatronics_engineering` | 0 | [x] | [x] | [x] | [x] |
| 13 | Energy Engineering | `01_departments/energy_engineering` | 0 | [x] | [x] | [x] | [x] |
| 14 | Basic Sciences & Humanities | `01_departments/basic_sciences_and_humanities` | 0 | [x] | [x] | [x] | [x] |

---

## Phase 2 — Hostels (`03_hostels/`) — 10 / 10 Complete
| # | Hostel | Type | Folder | Pics | Research | Sculta | `.bbmodel` + Sign | Enterable |
|---|---|---|---|---|---|---|---|---|
| 1 | Jabir Bin Hayyan Hall | Boys | `03_hostels/jabir_bin_hayyan_hall` | 1 | [x] | [x] | [x] | [x] |
| 2 | Fatima Girls Hostel | Girls | `03_hostels/fatima_girls_hostel` | 1 | [x] | [x] | [x] | [x] |
| 3 | Foreign Faculty Hostel | Faculty | `03_hostels/foreign_faculty_hostel` | 1 | [x] | [x] | [x] | [x] |
| 4 | Quaid-e-Azam Hall | Boys | `03_hostels/quaid_e_azam_hall` | 0 | [x] | [x] | [x] | [x] |
| 5 | Abu Bakr Hall | Boys | `03_hostels/abu_bakr_hall` | 0 | [x] | [x] | [x] | [x] |
| 6 | Allama Iqbal Hall | Boys | `03_hostels/allama_iqbal_hall` | 0 | [x] | [x] | [x] | [x] |
| 7 | Ali Hall | Boys | `03_hostels/ali_hall` | 0 | [x] | [x] | [x] | [x] |
| 8 | Usman Hall | Boys | `03_hostels/usman_hall` | 0 | [x] | [x] | [x] | [x] |
| 9 | Bilal Hall | Boys | `03_hostels/bilal_hall` | 0 | [x] | [x] | [x] | [x] |
| 10 | Ayesha Girls Hostel | Girls | `03_hostels/ayesha_girls_hostel` | 0 | [x] | [x] | [x] | [x] |

---

## Phase 3 — Core Academic, Admin & Mosques — 8 / 8 Complete
| # | Building | Folder | Pics | Research | Sculta | `.bbmodel` + Sign | Enterable |
|---|---|---|---|---|---|---|---|
| 1 | Administration Block | `02_academic_and_admin/administration_block` | 0 | [x] | [x] | [x] | [x] |
| 2 | Central Library | `02_academic_and_admin/central_library` | 0 | [x] | [x] | [x] | [x] |
| 3 | Combined Academic Block | `02_academic_and_admin/combined_academic_block` | 0 | [x] | [x] | [x] | [x] |
| 4 | University Auditorium | `02_academic_and_admin/university_auditorium` | 0 | [x] | [x] | [x] | [x] |
| 5 | Central Workshop | `02_academic_and_admin/central_workshop` | 0 | [x] | [x] | [x] | [x] |
| 6 | Research & TITE Center | `02_academic_and_admin/research_and_tite_center` | 0 | [x] | [x] | [x] | [x] |
| 7 | Jamia Masjid-i-Bilal | `04_mosques/jamia_masjid_i_bilal` | 1 | [x] | [x] | [x] | [x] |
| 8 | Jamia Masjid Ghousia | `04_mosques/jamia_masjid_ghousia` | 1 | [x] | [x] | [x] | [x] |

---

## Phase 4 — Amenities, Sports & Residential Colony — 8 / 8 Complete
| # | Facility | Folder | Pics | Research | Sculta | `.bbmodel` + Sign | Enterable |
|---|---|---|---|---|---|---|---|
| 1 | Sports Complex & Gymnasium | `05_amenities_and_sports/sports_complex_and_gymnasium` | 1 | [x] | [x] | [x] | [x] |
| 2 | Main Cafeteria | `05_amenities_and_sports/main_cafeteria` | 0 | [x] | [x] | [x] | [x] |
| 3 | TasteeZ UET Branch | `05_amenities_and_sports/tasteez_uet_branch` | 1 | [x] | [x] | [x] | [x] |
| 4 | Medical Center / Dispensary | `05_amenities_and_sports/medical_center_dispensary` | 0 | [x] | [x] | [x] | [x] |
| 5 | Campus Bank | `05_amenities_and_sports/campus_bank` | 0 | [x] | [x] | [x] | [x] |
| 6 | Bus Stand / Transport | `05_amenities_and_sports/bus_stand_transport` | 0 | [x] | [x] | [x] | [x] |
| 7 | Overhead Water Tank | `05_amenities_and_sports/overhead_water_tank` | 0 | [x] | [x] | [x] | [x] |
| 8 | Faculty Residential Colony | `05_amenities_and_sports/faculty_residential_colony` | 0 | [x] | [x] | [x] | [x] |

---

## Phase 5 — Gates, Bridge & Perimeter Infrastructure — 4 / 4 Complete
| # | Structure | Folder | Pics | Research | Sculta | `.bbmodel` + Sign |
|---|---|---|---|---|---|---|
| 1 | Gate 1 (Main Entrance) | `06_gates_and_infrastructure/gate_1_main_entrance` | 1 | [x] | [x] | [x] |
| 2 | Gate 2 (Secondary Entrance) | `06_gates_and_infrastructure/gate_2_secondary_entrance` | 1 | [x] | [x] | [x] |
| 3 | Canal Link Bridge (Overpass) | `06_gates_and_infrastructure/canal_link_bridge` | 1 | [x] | [x] | [x] |
| 4 | Perimeter Boundary Walls | `06_gates_and_infrastructure/perimeter_boundary_walls` | 0 | [x] | [x] | [x] |

---

## Master Campus Assembly
- [x] Assembled **`UET Taxila Map/UET_Taxila_Full_Campus.bbmodel`** (**11.07 MB**, **1,620 elements**, **392 textures**, **43 placed buildings** + ground slab + 30 roads + Gate 1 roundabout + 68 perimeter wall segments)
- [x] Verified `1,620 / 1,620` outliner references and `0` invalid texture references
- [x] Rendered `UET Taxila Map/full_campus_preview.png`

## Next Optional Milestones
- Duplicate the modular `faculty_residential_colony` 6-house template across the 13 west-side colony streets in Blockbench
- Add classroom/lab furniture props (desks, chairs, whiteboards, computers, mosque carpets) inside Blockbench
- Install `npm` (`sudo pacman -S npm`) and run `npx -y sculta-3d` to compile `.sculta` scripts → `.glb` for the Three.js game
- Export `UET_Taxila_Full_Campus.bbmodel` to `.glb` (`File > Export > Export glTF`) when ready to load into `apps/client/public/models/`
