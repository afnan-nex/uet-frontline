"""
Traced UET Taxila road network in ground_satellite_guide.png pixel coordinates
(0..1376 x 0..2428), aligned 1:1 with Rectangle 90.svg and UET_Taxila_Ground.bbmodel.

Each road entry:
  name   : human-readable label (used for Blockbench group/element naming)
  kind   : "avenue" | "primary" | "secondary" | "colony"
  width  : road width in model units (1 SVG px = 1 model unit)
  points : polyline vertices [(x, y), ...]
"""

ROAD_WIDTHS = {
    "avenue": 24.0,
    "primary": 13.0,
    "secondary": 9.0,
    "colony": 8.0,
}

ROADS = [
    # ------------------------------------------------------------------
    # Main divided boulevard (Gate 1 approach from Silk Rd roundabout)
    # ------------------------------------------------------------------
    {
        "name": "Gate 1 Main Boulevard",
        "kind": "avenue",
        "width": 24.0,
        "points": [
            (1142, 2158), (1146, 2090), (1152, 1980), (1160, 1850),
            (1164, 1772), (1168, 1660), (1166, 1580), (1150, 1500),
            (1128, 1410), (1106, 1300), (1084, 1185), (1068, 1080),
            (1062, 1022),
        ],
    },

    # ------------------------------------------------------------------
    # Primary East-West campus roads
    # ------------------------------------------------------------------
    {
        "name": "Gate 2 North Campus Rd",
        "kind": "primary",
        "width": 13.0,
        "points": [(20, 309), (160, 316), (358, 323), (546, 326), (736, 330)],
    },
    {
        "name": "Central Academic Rd",
        "kind": "primary",
        "width": 13.0,
        "points": [(12, 578), (150, 576), (358, 572), (538, 570), (736, 573), (964, 577), (1200, 581)],
    },
    {
        "name": "Dr Abdul Qadeer Khan Rd",
        "kind": "primary",
        "width": 15.0,
        "points": [(46, 1041), (252, 1034), (530, 1028), (718, 1027), (956, 1026), (1062, 1022), (1252, 1020)],
    },

    # ------------------------------------------------------------------
    # Primary North-South campus spines
    # ------------------------------------------------------------------
    {
        "name": "Masjid-i-Bilal Avenue",
        "kind": "primary",
        "width": 13.0,
        "points": [(546, 326), (538, 570), (534, 785), (530, 1028)],
    },
    {
        "name": "Central Admin Avenue",
        "kind": "primary",
        "width": 13.0,
        "points": [(736, 120), (736, 330), (736, 573), (728, 730), (720, 860), (718, 1027)],
    },
    {
        "name": "Electrical Dept Avenue",
        "kind": "primary",
        "width": 13.0,
        "points": [(964, 185), (964, 340), (964, 577), (960, 788), (956, 1026)],
    },
    {
        "name": "East Academic Perimeter Rd",
        "kind": "primary",
        "width": 12.0,
        "points": [(1200, 581), (1222, 740), (1242, 900), (1252, 1020)],
    },
    {
        "name": "West Campus Perimeter Rd",
        "kind": "primary",
        "width": 11.0,
        "points": [(20, 309), (12, 578), (12, 782), (46, 1041)],
    },

    # ------------------------------------------------------------------
    # Secondary campus, hostel & parking connector roads
    # ------------------------------------------------------------------
    {
        "name": "Jabir Hall North Rd",
        "kind": "secondary",
        "width": 10.0,
        "points": [(736, 205), (964, 205), (1010, 218)],
    },
    {
        "name": "North Academic Cross Rd",
        "kind": "secondary",
        "width": 10.0,
        "points": [(736, 405), (964, 405)],
    },
    {
        "name": "Colony Jamia Masjid Cross Rd",
        "kind": "secondary",
        "width": 9.0,
        "points": [(12, 782), (252, 795), (372, 795)],
    },
    {
        "name": "East Academic Cross Rd",
        "kind": "secondary",
        "width": 9.0,
        "points": [(960, 788), (1228, 792)],
    },
    {
        "name": "Bus Stand Connector",
        "kind": "secondary",
        "width": 10.0,
        "points": [(896, 1026), (888, 1106)],
    },
    {
        "name": "Fatima Hostel Access Rd",
        "kind": "secondary",
        "width": 9.0,
        "points": [(1038, 1524), (1150, 1524)],
    },
    {
        "name": "TasteeZ Annex Drive",
        "kind": "secondary",
        "width": 9.0,
        "points": [(1056, 1882), (1158, 1882)],
    },
    {
        "name": "Foreign Faculty Hostel Rd",
        "kind": "secondary",
        "width": 9.0,
        "points": [(1152, 1995), (1216, 1998), (1214, 2110)],
    },

    # ------------------------------------------------------------------
    # Residential colony grid (west side)
    # ------------------------------------------------------------------
    {
        "name": "Colony North St",
        "kind": "colony",
        "width": 8.0,
        "points": [(38, 362), (160, 362), (358, 366)],
    },
    {
        "name": "Colony Mid-North St",
        "kind": "colony",
        "width": 8.0,
        "points": [(38, 468), (160, 468), (358, 470)],
    },
    {
        "name": "Colony Mid-South St",
        "kind": "colony",
        "width": 8.0,
        "points": [(12, 668), (145, 670), (364, 672)],
    },
    {
        "name": "Colony Lower St",
        "kind": "colony",
        "width": 8.0,
        "points": [(104, 912), (252, 912), (372, 912)],
    },
    {
        "name": "Colony West Edge St",
        "kind": "colony",
        "width": 8.0,
        "points": [(38, 362), (38, 578)],
    },
    {
        "name": "Colony Inner West North St",
        "kind": "colony",
        "width": 8.0,
        "points": [(160, 316), (160, 576)],
    },
    {
        "name": "Colony Inner West South St",
        "kind": "colony",
        "width": 8.0,
        "points": [(145, 576), (145, 790)],
    },
    {
        "name": "Colony Far-West South St",
        "kind": "colony",
        "width": 8.0,
        "points": [(104, 788), (104, 1039)],
    },
    {
        "name": "Colony Center North St",
        "kind": "colony",
        "width": 8.0,
        "points": [(252, 320), (252, 574)],
    },
    {
        "name": "Colony Center South St",
        "kind": "colony",
        "width": 8.0,
        "points": [(252, 672), (252, 1034)],
    },
    {
        "name": "Colony East Edge St",
        "kind": "colony",
        "width": 8.0,
        "points": [(358, 323), (358, 572), (364, 672), (372, 795), (372, 912), (372, 1031)],
    },
    {
        "name": "Colony South Link St",
        "kind": "colony",
        "width": 8.0,
        "points": [(252, 1034), (252, 1084)],
    },
    {
        "name": "Colony South Loop St",
        "kind": "colony",
        "width": 8.0,
        "points": [(204, 1084), (372, 1084)],
    },
]

# Gate 1 entrance roundabout (bottom of Main Boulevard near Silk Rd)
ROUNDABOUTS = [
    {
        "name": "Gate 1 Roundabout",
        "cx": 1142.0,
        "cy": 2178.0,
        "outer_r": 22.0,
        "inner_r": 9.0,
        "segments": 16,
    }
]
