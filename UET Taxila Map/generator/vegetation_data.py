"""
Satellite-analyzed vegetation & natural features for UET Taxila
in ground_satellite_guide.png pixel coordinates (0..1376 x 0..2428).

Categories:
  BIG_TREES   : (px, py, label) — tall avenue, grove & ridge trees (10-13m tall)
  SMALL_TREES : (px, py, label) — orchard trees, courtyard trees & shrubs (4-6m tall)
  LAWNS       : (px0, py0, px1, py1, kind, name) — sports fields, parks & canal water
"""

BIG_TREES = [
    # North Sports Ground Perimeter Avenues
    (478, 30, "Sports West"), (478, 70, "Sports West"), (478, 110, "Sports West"),
    (478, 150, "Sports West"), (478, 190, "Sports West"), (478, 230, "Sports West"), (478, 270, "Sports West"),
    (706, 40, "Sports East"), (706, 85, "Sports East"), (706, 130, "Sports East"),
    (706, 175, "Sports East"), (706, 220, "Sports East"), (706, 265, "Sports East"),

    # Gate 2 North Campus Rd Avenue
    (60, 294, "Gate2 Ave"), (115, 296, "Gate2 Ave"), (170, 298, "Gate2 Ave"),
    (230, 300, "Gate2 Ave"), (290, 302, "Gate2 Ave"), (350, 304, "Gate2 Ave"),
    (410, 306, "Gate2 Ave"), (470, 308, "Gate2 Ave"), (520, 310, "Gate2 Ave"),

    # Masjid-i-Bilal Dense Garden Grove (lush forest patch east of mosque)
    (562, 465, "Bilal Grove"), (585, 472, "Bilal Grove"), (608, 480, "Bilal Grove"),
    (565, 495, "Bilal Grove"), (590, 502, "Bilal Grove"), (618, 505, "Bilal Grove"),
    (568, 525, "Bilal Grove"), (595, 528, "Bilal Grove"), (625, 532, "Bilal Grove"),
    (575, 548, "Bilal Grove"), (605, 548, "Bilal Grove"), (632, 548, "Bilal Grove"),

    # Masjid-i-Bilal Avenue (North-South Spine)
    (524, 355, "Bilal Ave"), (524, 415, "Bilal Ave"), (524, 475, "Bilal Ave"),
    (522, 605, "Bilal Ave"), (522, 665, "Bilal Ave"), (522, 725, "Bilal Ave"),
    (520, 785, "Bilal Ave"), (520, 845, "Bilal Ave"), (520, 905, "Bilal Ave"), (520, 965, "Bilal Ave"),

    # Central Admin Avenue
    (708, 355, "Admin Ave"), (708, 420, "Admin Ave"), (708, 485, "Admin Ave"),
    (704, 605, "Admin Ave"), (704, 665, "Admin Ave"), (700, 735, "Admin Ave"),
    (696, 800, "Admin Ave"), (696, 865, "Admin Ave"), (696, 935, "Admin Ave"),

    # Electrical Dept Avenue
    (946, 225, "EE Ave"), (946, 285, "EE Ave"), (946, 350, "EE Ave"),
    (946, 420, "EE Ave"), (946, 490, "EE Ave"), (946, 550, "EE Ave"),
    (946, 615, "EE Ave"), (946, 680, "EE Ave"), (944, 750, "EE Ave"),
    (942, 825, "EE Ave"), (940, 900, "EE Ave"), (940, 975, "EE Ave"),

    # Electrical Engineering West/South Perimeter Trees
    (985, 615, "EE Garden"), (985, 675, "EE Garden"), (985, 730, "EE Garden"),
    (1222, 610, "East Perim"), (1232, 685, "East Perim"), (1242, 760, "East Perim"),
    (1252, 840, "East Perim"), (1262, 920, "East Perim"),

    # Central Lawn / Cricket Ground Border Trees
    (382, 605, "Central Lawn"), (382, 665, "Central Lawn"), (382, 725, "Central Lawn"),
    (384, 785, "Central Lawn"), (386, 845, "Central Lawn"), (388, 900, "Central Lawn"),

    # Dr. Abdul Qadeer Khan Rd & South Slope Ridge
    (110, 1058, "South Ridge"), (180, 1056, "South Ridge"), (250, 1054, "South Ridge"),
    (330, 1052, "South Ridge"), (410, 1050, "South Ridge"), (490, 1048, "South Ridge"),
    (570, 1046, "South Ridge"), (650, 1044, "South Ridge"), (730, 1042, "South Ridge"),
    (810, 1040, "South Ridge"), (910, 1038, "South Ridge"), (980, 1036, "South Ridge"),

    # Gate 1 Main Boulevard (lined both sides!)
    (1042, 1080, "Blvd W"), (1055, 1150, "Blvd W"), (1068, 1220, "Blvd W"),
    (1082, 1290, "Blvd W"), (1096, 1360, "Blvd W"), (1112, 1430, "Blvd W"),
    (1126, 1500, "Blvd W"), (1140, 1580, "Blvd W"), (1142, 1660, "Blvd W"),
    (1136, 1830, "Blvd W"), (1130, 1920, "Blvd W"), (1124, 2010, "Blvd W"),
    (1088, 1080, "Blvd E"), (1102, 1150, "Blvd E"), (1115, 1220, "Blvd E"),
    (1128, 1290, "Blvd E"), (1142, 1360, "Blvd E"), (1158, 1430, "Blvd E"),
    (1174, 1500, "Blvd E"), (1186, 1580, "Blvd E"), (1188, 1660, "Blvd E"),
    (1182, 1830, "Blvd E"), (1176, 1920, "Blvd E"), (1170, 2010, "Blvd E"),
]

SMALL_TREES = [
    # East Campus Orchard Grid (northeast of Gate 1 Main Blvd, neat grid visible in tile_south!)
    (1155, 1235, "Orchard"), (1185, 1235, "Orchard"), (1215, 1235, "Orchard"),
    (1165, 1275, "Orchard"), (1195, 1275, "Orchard"), (1225, 1275, "Orchard"),
    (1175, 1315, "Orchard"), (1205, 1315, "Orchard"), (1235, 1315, "Orchard"),
    (1185, 1355, "Orchard"), (1215, 1355, "Orchard"), (1245, 1355, "Orchard"),
    (1195, 1395, "Orchard"), (1225, 1395, "Orchard"), (1255, 1395, "Orchard"),

    # Courtyard & Campus Garden Shrubs/Small Trees
    (1056, 650, "EE Court"), (1056, 692, "EE Court"),
    (1095, 932, "Civil Court"), (688, 439, "Lib Court"),
    (460, 480, "Bilal Court"), (840, 246, "Quaid Court"), (845, 340, "AbuBakr Court"),
    (840, 444, "Iqbal Court"), (1020, 1524, "Fatima Lawn"),

    # Colony Park & Residential Trees
    (175, 705, "Colony Park"), (215, 705, "Colony Park"), (260, 705, "Colony Park"), (305, 705, "Colony Park"),
    (175, 750, "Colony Park"), (215, 750, "Colony Park"), (260, 750, "Colony Park"), (305, 750, "Colony Park"),

    # Southern Corridor Hillsides & TITE/TasteeZ Scrub
    (960, 1610, "South Scrub"), (1015, 1660, "South Scrub"), (1060, 1680, "South Scrub"),
    (940, 1960, "South Scrub"), (975, 2020, "South Scrub"), (910, 2080, "South Scrub"),
    (870, 2140, "South Scrub"), (940, 2180, "South Scrub"), (990, 2230, "South Scrub"),
    (890, 2270, "South Scrub"), (950, 2320, "South Scrub"), (900, 2360, "South Scrub"),
]

# Distinct terrain surface zones (NOT uniform green!)
# (px0, py0, px1, py1, kind, name, zone_id)
FEATURE_ZONES = [
    (270, 15, 470, 285, "sports_clay", "NW Sports Ground (Packed Clay)", 1),
    (540, 320, 725, 555, "lawn", "Masjid-Library Green Quad", 1),
    (385, 590, 515, 895, "lawn", "Central Campus Lawn", 4),
    (545, 580, 935, 1015, "paved_plaza", "Central Academic Concrete Apron", 4),
    (965, 585, 1235, 1010, "paved_plaza", "East Engineering Concrete Apron", 5),
    (160, 685, 345, 768, "lawn", "Colony Central Park", 3),
    (140, 1105, 360, 1175, "lawn", "South-West Green Belt", 3),
    (380, 1110, 1040, 1225, "ravine", "Dharma Raja Ravine / Slope", 6),
    (1105, 1045, 1280, 1185, "field", "East Agricultural Field", 6),
    (968, 1734, 1276, 1752, "water", "Taxila Canal Channel", 6),
]
