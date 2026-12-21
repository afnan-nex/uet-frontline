# UET Taxila Street System — Blockbench Model

A Blockbench project (`.bbmodel`) that rebuilds the street/ground network from
`Group 1.svg` as a Minecraft-proportioned 3D street system.

| File | Purpose |
| --- | --- |
| `UET_Taxila_Street.bbmodel` | The model — open with Blockbench (File > Open Model) |
| `preview_top.svg` | Top-down preview of the generated streets (no Blockbench needed) |
| `generator/build_street_model.py` | Rebuilds both files above from `Group 1.svg` (`python generator/build_street_model.py`) |

## 1. Reference analysis

`Group 1.svg` is a 963 x 969 line drawing consisting of **18 thin black
rectangles (8 units wide, various lengths, rotated at various angles)**. It
contains no fills, colours, labels, crosswalks, buildings or furniture.

Geometrically the lines form a closed boundary loop with internal roads cutting
it into plots, i.e. a campus/street map. Two of the lines (Street 01/02 at the
bottom-right) run parallel 13 units apart, and several chains connect
end-to-end (e.g. Streets 08 -> 10 -> 03 -> 11 -> 12 -> 13 -> 07 form the outer
loop).

## 2. Scale & proportions (Minecraft-compatible)

- **16 model units = 1 Minecraft block** (standard Minecraft grid).
- **1 SVG unit = 1 model unit**, so the model is about **~64 x 64 blocks**
  (963 x 969 units + margins) and 2 blocks thick at the base.
- Road width **32 units (2 blocks)**, sidewalk strip **10 units**, curb height
  **4 units (1/4 block)**, centre-line dashes **16 x 4 units (1 x 1/4 block)**.

These are conventional Minecraft street proportions: a 2-block road with a
quarter-block curb reads clearly at player scale while keeping the whole map a
manageable diorama.

## 3. Model structure (594 elements, 5 embedded textures)

```
Ground
└─ Ground Plane           25 tiles (2-block-thick grass/dirt slab, 32-unit margin)
Streets
 ├─ Street 01 .. Street 18 (one group per SVG line, Street 09 excluded on request)
 │   ├─ Road Surface      asphalt chunks (<= 32 units long each)
 │   ├─ Sidewalks         raised strips both sides (curb face included)
 │   └─ Road Markings     dashed centre line
```

Element counts: 184 road chunks, 272 sidewalk chunks, 113 dashes, 25 ground
tiles. Every element is a named cube; every group can be toggled/hidden
independently in the outliner.

### Textures (embedded as data URLs)

| # | Texture | Size | Used for |
| --- | --- | --- | --- |
| 0 | `asphalt.png` | 32x32 | road surfaces |
| 1 | `paving.png` | 32x32 | sidewalks (brick paving) |
| 2 | `paint.png` | 16x16 | lane dashes |
| 3 | `grass.png` | 32x32 | ground top |
| 4 | `dirt.png` | 16x16 | ground sides/bottom |

## 4. Design decisions

- **Format**: Blockbench *Free* format (`model_format: free`) in a legacy 4.10
  project layout. The map is ~64 blocks across, far beyond the Java block
  model limits, and the Free format supports arbitrary cube rotation. The
  4.10 layout is explicitly supported by Blockbench 5.2.4's importer (verified
  against its source: format versions <= 5.0 are accepted and inlined group
  objects in the outliner are handled via its legacy-group path).
- **Chunking**: every street is split into pieces of at most 32 units so road
  texture density stays consistent and each piece stays editable.
- **Junction handling**: sidewalk and dash pieces within a crossing road's
  corridor are omitted, so roads stay clear at intersections while sidewalks
  end cleanly like real curb cuts.
- **No z-fighting**: each street's road surface sits 0.002 units above the
  previous one so overlapping road slabs at junctions render cleanly.
- **Modular hierarchy**: one group per SVG line with child groups per element
  type, so a street can be hidden, moved or deleted as a unit.

## 5. Assumptions made

1. **The 8-unit lines are street centre-lines.** The SVG gives no legend;
   center-line interpretation is the only one that yields a complete street
   system from the drawing.
2. **X = SVG x, Z = SVG y** (top view matches the SVG when looking from above);
   the map is centred on the model origin.
3. **Uniform road treatment** for all 18 lines (no hierarchy of main vs
   side street was given in the reference).
4. **Flat terrain**, no buildings, crosswalks or street furniture were added
   because none appear in the reference. (Easy to add later as new groups.)
5. The ground extends 32 units beyond the drawing so roads at the map edge
   stay fully on the base.

## 6. Street index

| Street | Start (x, y) | End (x, y) | Length |
| --- | --- | --- | --- |
| 01 | 789.8, 659.5 | 843.3, 967.8 | 312.9 |
| 02 | 802.9, 659.5 | 856.3, 967.1 | 312.2 |
| 03 | 764.0, 655.3 | 938.8, 655.0 | 174.7 |
| 04 | 554.1, 4.0 | 711.2, 8.1 | 157.2 |
| 05 | 377.0, 114.0 | 551.8, 114.3 | 174.7 |
| 06 | 0.2, 95.0 | 377.3, 113.5 | 377.5 |
| 07 | 8.0, 289.2 | 912.9, 300.1 | 904.9 |
| 08 | 30.1, 654.6 | 710.1, 637.0 | 680.2 |
| 10 | 711.5, 634.7 | 765.9, 657.0 | 58.7 |
| 11 | 936.9, 654.4 | 952.0, 646.2 | 17.1 |
| 12 | 950.6, 647.2 | 957.6, 632.5 | 16.2 |
| 13 | 958.1, 634.7 | 909.8, 302.7 | 335.4 |
| 14 | 709.0, 640.6 | 714.7, 6.4 | 634.2 |
| 15 | 551.0, 637.6 | 556.7, 0.0 | 637.6 |
| 16 | 407.0, 647.6 | 411.9, 109.8 | 537.8 |
| 17 | 272.0, 647.8 | 273.8, 450.7 | 197.1 |
| 18 | 277.4, 289.1 | 278.8, 138.0 | 151.0 |

Total centre-line length: ~5679 units (~355 blocks).

Street 09 (the short 22.9-unit line at the bottom-right edge) is excluded from
the model on request; the remaining streets keep their original SVG indices.
`EXCLUDE_STREETS` in the generator controls this.
