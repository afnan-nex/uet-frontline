# UET Taxila Campus — Map Reference Plan

## 1. Real-World Reference Summary
- **Location**: University of Engineering and Technology (UET) Taxila, Punjab, Pakistan (`~33.767° N, 72.824° E`), off Khanpur Road near Mohra Shah Wali Shah.
- **Architectural Character**: Mid-to-late 20th-century Pakistani public engineering university architecture — reinforced concrete frames, warm brick/terracotta accents, cream/sandstone plaster walls, shaded verandas/porticos, and green central lawns.
- **Key Landmarks Represented**:
  1. **Gate No. 1 (South Perimeter)**: Main campus entry gatehouse and archway.
  2. **Administration Block (South)**: Prominent central portico with tall columns, stepped entrance, and symmetrical wings.
  3. **Central Library (North)**: Wide academic block with recessed window bays, horizontal sunshades, and elevated terrace.
  4. **Jamia Masjid / Main Mosque (West)**: Central dome, twin minarets, arched veranda, and ablution courtyard.
  5. **Academic Block / Engineering Wing (East)**: Multi-bay colonnade veranda with accessible elevated walkway (`+2.6m`) for vertical combat.
  6. **Central Quad**: Paved cross-walkways, central campus monument, brick planters, and tactical cover.

## 2. Gameplay Adaptation (Condensed Iconic Core)
- **Playable Bounds**: `120m × 120m` (`X: [-60, 60]`, `Z: [-60, 60]`) — scaled for fast-paced 2–8 player FFA combat.
- **Combat Lanes**:
  - **North–South Long Lane**: Central Library terrace to Admin Block portico (`~76m` sightline broken by the central monument and planters).
  - **East–West Mid Lane**: Academic Block elevated walkway to Jamia Masjid courtyard (`~78m`).
  - **Flanking Routes**: Side alleys behind the mosque colonnade, academic veranda, and Gate No. 1.
  - **Elevated Positions**: Academic Block upper walkway (`Y = 2.6m`) and Library/Admin entrance terraces (`Y = 1.0m`).

## 3. Asset & Collision Pipeline
- **Modeling**: Modular `Sculta-Pipe` scripts in `tools/campus-modeling/` compiled via `npx sculta-3d eval --scene --strict --out ...glb`.
- **Rendering**: Exported `.glb` loaded into Babylon.js (`apps/client/public/models/uet_campus.glb`), with frozen world matrices for static performance.
- **Collision**: Exact matching AABB colliders in `packages/shared/src/arena.ts` (`UET_TAXILA_ARENA`) so Node.js server raycasts/physics and Babylon.js client prediction stay 100% synchronized.
