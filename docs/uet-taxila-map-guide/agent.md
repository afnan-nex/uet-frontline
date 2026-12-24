# Agent Guide (`agent.md`)

Rules and operating standards for AI agents working on the **UET FRONTLINE** UET Taxila 3D map.

---

## Core Rules
1. **One Target at a Time**:
   - Never rush or dump multiple buildings at once. Complete one building/landmark end-to-end:
     1. Collect 20+ real photos into `pics/`, inspect them, and write `research.md`.
     2. Build `<slug>.bbmodel`, `<slug>.sculta`, and `preview.png` accurately.
     3. Verify visuals and integrate into `UET_Taxila_Full_Campus.bbmodel` via `assemble_full_campus.py`.
2. **Ground & Reference Integrity**:
   - Keep `UET Taxila Map/Untitled/ground_satellite_guide.png` (`1376 × 2428`) and `Map 1.png` as local reference only — never bake satellite imagery onto the `.bbmodel` ground.
   - `Canal Link Rd (South)` stays excluded from flat roads because it is an elevated bridge (`06_gates_and_infrastructure/canal_link_bridge/`).
3. **7 Campus Zones (Mirrored in Outliner)**:
   Always organize and reference work by `UET Taxila Map/CAMPUS_ZONES.md`:
   - `Zone 1` — North Sports & Masjid Core
   - `Zone 2` — North-East Hostels Quarter
   - `Zone 3` — West Faculty Residential Colony
   - `Zone 4` — Central Academic & Admin Spine
   - `Zone 5` — East Engineering Wing
   - `Zone 6` — Ravine, Orchard & Canal Corridor
   - `Zone 7` — Gate 1 Southern Entrance
4. **Enterable & Identifiable Standard**:
   - Every major building must have real doorway/window cutouts, enterable interiors, stairs (for multi-story buildings), and a visible building name signboard above the main entrance.
5. **Visual & Output Verification**:
   - After generating textures (especially signboards/logos) or `preview.png`, inspect the rendered PNGs directly before reporting completion.
   - Keep `research.md` and `PROGRESS.md` accurate and up to date.
