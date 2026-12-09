# UET Taxila Campus — Stateful Research & Component Log

## Workflow & Rules
- **Source of Truth**: This log tracks all research, coordinates, dimensions, and component verification results.
- **Components**:
  - `component_01_terrain`: Ground plane, elevation, and main grounds.
  - `component_02_academic_blocks`: Main buildings (e.g., Combined Academic Block, Computer Engineering Dept), modeled as modular boxes with cutouts for windows/doors.
  - `component_03_road_network`: Main entrance, internal roads, and parking areas.
  - `component_04_boundaries`: Perimeter walls and main gates.
  - `component_05_vegetation`: Low-poly trees and garden areas (use instancing).
- **Modeling Tool**: Sculta (`wrong-nebula/sculta`) only, `units("meters")`, `--strict` export & lint/inspect verification before integration.

---

## Search Log

### Search 1: `"UET Taxila campus layout building footprints openstreetmap"`
- **Date**: 2026-12-09
- **Summary of Findings**:
  - OpenStreetMap (`https://www.openstreetmap.org`) maps UET Taxila near Mohra Shah Wali Shah, Taxila (`building=yes`, `amenity=university`, internal roads, and campus blocks).
  - Overpass API / Overpass Turbo (`https://overpass-turbo.eu`) can query `way["building"]` and `relation["building"]` within the UET Taxila campus area to export exact GeoJSON/JSON building footprint polygons.
  - Supplemental footprint datasets include Humanitarian Data Exchange (HDX, `https://data.humdata.org`), NextGIS (`https://data.nextgis.com`), OSM Buildings (`https://osmbuildings.org`), and Google/Microsoft Open Buildings via GEE Community Catalog (`https://gee-community-catalog.org`).
- **Extracted Dimensions / Coordinates**:
  - No explicit building dimensions were returned in this general search summary; exact polygon coordinates and dimensions must be extracted from Overpass API / OSM campus data or targeted building searches in subsequent steps.
- **URLs**:
  - `https://www.openstreetmap.org`
  - `https://overpass-turbo.eu`
  - `https://osmbuildings.org`
  - `https://humdata.org`
  - `https://nextgis.com`
  - `https://gee-community-catalog.org`

### Search 2: `"UET Taxila" "Combined Academic Block" OR "Computer Engineering" OR "Administration Block" stories floors campus map`
- **Date**: 2026-12-09
- **Summary of Findings**:
  - **Main Campus Area**: 163 acres near Mohra Shah Wali Shah railway station, Taxila, Punjab, Pakistan.
  - **Combined Academic Block**: Major multi-facility academic building housing smart classrooms, lecture halls, and shared departmental resources.
  - **Department of Computer Engineering**: Dedicated building completed in 2006 (Rs. 40M HEC-funded), containing ~8 classrooms, 12 laboratories, 2 examination halls, and ~25 faculty/administrative offices.
  - **Administration Block**: Central governance building housing the Vice Chancellor's Office, Registrar's Office, Treasurer's Office, and Student Services/Admissions.
  - **Campus Zoning**: Partitioned into Academic Zones (Admin Block, Combined Academic Block, departmental blocks), Central Library, Main Mosque, Dispensary, Cafeteria, Residential Hostels, and Faculty Colony.
- **Extracted Dimensions / Scale**:
  - Total campus extent: 163 acres (~660,000 m²).
  - Multi-story academic blocks (2–3 floors): ~10–15 m building height for Sculta modeling.
- **URLs**:
  - `https://www.uettaxila.edu.pk`
  - `https://en.wikipedia.org/wiki/University_of_Engineering_and_Technology,_Taxila`
  - `https://www.researchgate.net`

### Search 3: `"UET Taxila" "Gate No. 1" OR "Gate No 1" OR "main gate" parking roads lawns boundary wall` + OSM Coordinate Extraction
- **Date**: 2026-12-09
- **Summary of Findings**:
  - Gate No. 1 / Main Gate connects the campus perimeter wall to Khanpur Road, leading into internal paved roads, parking zones, and landscaped green lawns.
  - Extracted exact 1:1 meter local coordinates from OpenStreetMap Overpass data (`tools/campus-modeling/uet_taxila_osm.json`, origin `33.7664° N, 72.8235° E`) for the central academic core (`260m × 260m`, `X: [-130, 130]`, `Z: [-130, 130]`):
- **Extracted Dimensions & Positions (1:1 meters)**:
  - **Terrain (`component_01_terrain`)**: `260m × 260m` ground plane (`Y = 0` surface), plus central quad grass lawns.
  - **Academic Blocks (`component_02_academic_blocks`)**:
    - `OSM 1115021775` (Main Combined/Central Academic Block): center `(-5.9, -36.1)`, footprint `87.8m × 46.4m`, height `12.0m` (3 stories) with window/door cutouts.
    - `OSM 1115021777` (East Engineering / Computer Engg Block): center `(89.3, -21.4)`, footprint `43.8m × 69.4m`, height `11.0m` with window/door cutouts.
    - `OSM 1115021776` (West Block): center `(-109.4, -37.3)`, footprint `27.4m × 43.1m`, height `10.0m`.
    - `OSM 1115021774` (North-West Block): center `(-81.7, 96.1)`, footprint `19.7m × 33.4m`, height `10.0m`.
    - `OSM 1115021778` (South-East Block): center `(108.0, -120.5)`, footprint `57.1m × 36.7m`, height `12.0m`.
  - **Road Network (`component_03_road_network`)**: Internal 2-lane campus roads (`6.0m` wide) running East–West at `Y ≈ -80m` (South spine) and North–South at `X ≈ -58m` (West spine) and `X ≈ +56m` (East spine), plus parking bays (`24m × 14m`) near the main academic blocks.
  - **Boundaries (`component_04_boundaries`)**: `260m × 260m` perimeter boundary walls (`3.5m` tall, `0.6m` thick) with Gate No. 1 main entrance archway (`16m` wide opening, `6.5m` arch height) on the South wall.
  - **Vegetation (`component_05_vegetation`)**: Instanced low-poly trees (`cyl` trunk + `sphere`/`cone` canopy) along the main campus roads and central lawn quadrants.
- **URLs**:
  - `https://www.uettaxila.edu.pk`
  - `https://www.unirank.org`

---

## Component Verification Log

### `component_01_terrain`
- **Script**: `tools/campus-modeling/components/component_01_terrain.sculta`
- **GLB**: `tools/campus-modeling/components/component_01_terrain.glb`
- **Status**: PASSED (`--strict` `WT=ok NM=0 B=0`, 3 parts, `260m x 260m` ground + 2 lawn quads, contacts clean).

### `component_02_academic_blocks`
- **Script**: `tools/campus-modeling/components/component_02_academic_blocks.sculta`
- **GLB**: `tools/campus-modeling/components/component_02_academic_blocks.glb`
- **Status**: PASSED (`--strict` `WT=ok NM=0 B=0`, 10 parts, `OK lint: 0 findings`, all building-roof contacts clean).

### `component_03_road_network`
- **Script**: `tools/campus-modeling/components/component_03_road_network.sculta`
- **GLB**: `tools/campus-modeling/components/component_03_road_network.glb`
- **Status**: PASSED (`--strict` `WT=ok NM=0 B=0`, 6 parts, road spines & parking bays in `CONTACT`).

### `component_04_boundaries`
- **Script**: `tools/campus-modeling/components/component_04_boundaries.sculta`
- **GLB**: `tools/campus-modeling/components/component_04_boundaries.glb`
- **Status**: PASSED (`--strict` `WT=ok NM=0 B=0`, 9 parts, fixed pillar-wall overlap -> all contacts `CONTACT`).

### `component_05_vegetation`
- **Script**: `tools/campus-modeling/components/component_05_vegetation.sculta`
- **GLB**: `tools/campus-modeling/components/component_05_vegetation.glb`
- **Status**: PASSED (`--strict` `WT=ok`, 14 instanced trees across 3 prototypes, `OK lint: 0 findings`).
