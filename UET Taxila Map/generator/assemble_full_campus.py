#!/usr/bin/env python3
"""
Assemble UET_Taxila_Full_Campus.bbmodel with EXACT satellite roof alignment!

Every building is scaled independently in X and Z to fit its real measured
Google Earth roof bounding box (px0, py0, px1, py1) from ground_satellite_guide.png
(0..1376 x 0..2428 -> Blockbench x = px - 688, z = py - 1214, y = 0).

Outputs:
  UET Taxila Map/UET_Taxila_Full_Campus.bbmodel
  UET Taxila Map/full_campus_preview.png
"""

import json
import math
import subprocess
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GROUND_BB = ROOT / "UET_Taxila_Ground.bbmodel"
BUILDINGS_DIR = ROOT / "buildings"
OUT_BB = ROOT / "UET_Taxila_Full_Campus.bbmodel"
OUT_PREVIEW = ROOT / "full_campus_preview.png"

CX, CZ = 688.0, 1214.0
BOUNDARY_W, BOUNDARY_H = 1376, 2428

# EXACT measured satellite roof bounding boxes:
#   (category/slug, px0, py0, px1, py1, y_scale, label)
# Read straight from fine-grid crops of ground_satellite_guide.png!
EXACT_BOXES = [
    # Gates & Elevated Bridge
    ("06_gates_and_infrastructure/gate_1_main_entrance", 1126, 2122, 1168, 2142, 1.2, "Gate 1"),
    ("06_gates_and_infrastructure/gate_2_secondary_entrance", 14, 298, 42, 322, 1.1, "Gate 2"),
    ("06_gates_and_infrastructure/canal_link_bridge", 988, 1756, 1276, 1784, 1.2, "Canal Bridge"),

    # Mosques (EXACT)
    ("04_mosques/jamia_masjid_i_bilal", 394, 392, 526, 498, 1.35, "Masjid-i-Bilal"),
    ("04_mosques/jamia_masjid_ghousia", 18, 760, 88, 816, 1.2, "Masjid Ghousia"),

    # North-East Hostels (EXACT huge courtyard rectangles!)
    ("03_hostels/jabir_bin_hayyan_hall", 770, 52, 918, 162, 1.25, "JBH Hall"),
    ("03_hostels/quaid_e_azam_hall", 772, 205, 910, 288, 1.35, "Quaid Hall"),
    ("03_hostels/abu_bakr_hall", 764, 296, 932, 384, 1.35, "Abu Bakr Hall"),
    ("03_hostels/allama_iqbal_hall", 768, 405, 918, 484, 1.35, "Iqbal Hall"),

    # South Corridor Hostels & Landmarks (EXACT)
    ("03_hostels/fatima_girls_hostel", 972, 1488, 1068, 1560, 1.25, "Fatima Hostel"),
    ("03_hostels/ayesha_girls_hostel", 1185, 1872, 1244, 1972, 1.2, "Ayesha Hostel"),
    ("03_hostels/foreign_faculty_hostel", 1192, 2010, 1242, 2092, 1.2, "Foreign Faculty"),
    ("02_academic_and_admin/research_and_tite_center", 962, 1812, 1040, 1932, 1.2, "TITE Center"),
    ("05_amenities_and_sports/tasteez_uet_branch", 1025, 1978, 1056, 2002, 1.1, "TasteeZ"),
    ("05_amenities_and_sports/bus_stand_transport", 774, 1046, 868, 1098, 1.2, "Bus Stand"),

    # Sports Complex & West Core (EXACT)
    ("05_amenities_and_sports/sports_complex_and_gymnasium", 548, 215, 642, 282, 1.35, "Sports Complex"),
    ("05_amenities_and_sports/main_cafeteria", 468, 498, 524, 540, 1.15, "Cafeteria"),
    ("02_academic_and_admin/university_auditorium", 658, 348, 716, 395, 1.25, "Auditorium"),
    ("02_academic_and_admin/central_library", 652, 396, 724, 482, 1.25, "Central Library"),
    ("03_hostels/bilal_hall", 656, 505, 718, 546, 1.2, "Bilal Hall"),
    ("05_amenities_and_sports/medical_center_dispensary", 560, 592, 608, 626, 1.15, "Medical Ctr"),
    ("02_academic_and_admin/administration_block", 610, 690, 666, 750, 1.25, "Admin Block"),
    ("01_departments/basic_sciences_and_humanities", 612, 756, 660, 872, 1.2, "Basic Sciences"),
    ("02_academic_and_admin/central_workshop", 556, 918, 626, 982, 1.2, "Workshop"),
    ("01_departments/mechanical_engineering", 646, 912, 718, 988, 1.25, "Mechanical"),
    ("05_amenities_and_sports/campus_bank", 426, 925, 480, 992, 1.1, "Campus Bank"),

    # East Academic Core (EXACT satellite roofs!)
    ("01_departments/energy_engineering", 972, 482, 1034, 534, 1.2, "Energy Engg"),
    ("02_academic_and_admin/combined_academic_block", 756, 586, 836, 636, 1.3, "Combined Block"),
    ("01_departments/electrical_engineering", 1012, 602, 1180, 740, 1.25, "Electrical"),
    ("01_departments/computer_engineering", 804, 730, 904, 845, 1.25, "Computer Engg"),
    ("01_departments/software_engineering", 1008, 760, 1122, 850, 1.25, "Software"),
    ("01_departments/computer_science", 1134, 782, 1198, 845, 1.2, "CS Dept"),
    ("01_departments/industrial_engineering", 744, 876, 826, 990, 1.25, "Industrial"),
    ("01_departments/mechatronics_engineering", 836, 912, 918, 986, 1.2, "Mechatronics"),
    ("01_departments/civil_engineering", 1008, 892, 1182, 975, 1.25, "Civil Engg"),
]


def remap_group(node, uuid_map):
    if isinstance(node, str):
        return uuid_map[node]
    if isinstance(node, dict):
        return {
            "name": node["name"], "origin": [0, 0, 0], "color": node.get("color", 0),
            "uuid": str(uuid.uuid4()), "export": True, "mirror_uv": False,
            "isOpen": False, "locked": False, "visibility": node.get("visibility", True),
            "autouv": 0, "children": [remap_group(ch, uuid_map) for ch in node.get("children", [])],
        }
    return node


def get_model_xz_bounds(bdoc):
    min_x = min_z = 1e9
    max_x = max_z = -1e9
    for el in bdoc["elements"]:
        # Fit to the building walls/roof, ignoring oversized site pads if present
        nm = el.get("name", "").lower()
        if "site pad" in nm or "approach plaza" in nm or "lawn" in nm:
            continue
        if el["type"] == "cube":
            min_x = min(min_x, el["from"][0], el["to"][0])
            max_x = max(max_x, el["from"][0], el["to"][0])
            min_z = min(min_z, el["from"][2], el["to"][2])
            max_z = max(max_z, el["from"][2], el["to"][2])
    if min_x > max_x:
        for el in bdoc["elements"]:
            if el["type"] == "cube":
                min_x = min(min_x, el["from"][0], el["to"][0])
                max_x = max(max_x, el["from"][0], el["to"][0])
                min_z = min(min_z, el["from"][2], el["to"][2])
                max_z = max(max_z, el["from"][2], el["to"][2])
    return min_x, min_z, max_x, max_z


def main():
    base_doc = json.loads(GROUND_BB.read_text(encoding="utf-8"))
    elements = list(base_doc["elements"])
    textures = list(base_doc["textures"])
    outliner = list(base_doc["outliner"])

    buildings_children = []
    preview_rects = []

    # 1. Exact Perimeter Boundary Walls (1:1 world coords)
    perim_path = BUILDINGS_DIR / "06_gates_and_infrastructure/perimeter_boundary_walls/perimeter_boundary_walls.bbmodel"
    pdoc = json.loads(perim_path.read_text(encoding="utf-8"))
    tex_map = {}
    for idx, t in enumerate(pdoc["textures"]):
        nid = len(textures)
        nt = dict(t); nt["id"] = str(nid); nt["uuid"] = str(uuid.uuid4()); nt["name"] = f"perim_{t['name']}"
        textures.append(nt); tex_map[idx] = nid
    umap = {}
    for el in pdoc["elements"]:
        ne = json.loads(json.dumps(el)); nu = str(uuid.uuid4()); umap[el["uuid"]] = nu; ne["uuid"] = nu
        for f in ne["faces"].values():
            if f.get("texture") in tex_map: f["texture"] = tex_map[f["texture"]]
        elements.append(ne)
    buildings_children.append({
        "name": "Boundary Walls (perimeter_boundary_walls)", "origin": [0, 0, 0], "color": 0,
        "uuid": str(uuid.uuid4()), "export": True, "mirror_uv": False, "isOpen": False,
        "locked": False, "visibility": True, "autouv": 0,
        "children": [remap_group(ch, umap) for ch in pdoc["outliner"]],
    })

    # 2. Place every building scaled EXACTLY to its measured satellite roof box!
    for rel, px0, py0, px1, py1, y_scale, label in EXACT_BOXES:
        slug = rel.split("/")[1]
        bb_path = BUILDINGS_DIR / rel / f"{slug}.bbmodel"
        bdoc = json.loads(bb_path.read_text(encoding="utf-8"))

        bx0, bz0, bx1, bz1 = get_model_xz_bounds(bdoc)
        bw, bd = max(1.0, bx1 - bx0), max(1.0, bz1 - bz0)
        bcx, bcz = (bx0 + bx1) / 2.0, (bz0 + bz1) / 2.0

        tw, td = float(px1 - px0), float(py1 - py0)
        tcx, tcz = (px0 + px1) / 2.0 - CX, (py0 + py1) / 2.0 - CZ
        sx = tw / bw
        sz = td / bd

        tex_map = {}
        for idx, t in enumerate(bdoc["textures"]):
            nid = len(textures)
            nt = dict(t); nt["id"] = str(nid); nt["uuid"] = str(uuid.uuid4()); nt["name"] = f"{slug}_{t['name']}"
            textures.append(nt); tex_map[idx] = nid

        umap = {}
        for el in bdoc["elements"]:
            ne = json.loads(json.dumps(el)); nu = str(uuid.uuid4()); umap[el["uuid"]] = nu; ne["uuid"] = nu
            if ne["type"] == "cube":
                x0 = (ne["from"][0] - bcx) * sx + tcx
                x1 = (ne["to"][0] - bcx) * sx + tcx
                z0 = (ne["from"][2] - bcz) * sz + tcz
                z1 = (ne["to"][2] - bcz) * sz + tcz
                ne["from"] = [round(min(x0, x1), 3), round(ne["from"][1] * y_scale, 3), round(min(z0, z1), 3)]
                ne["to"] = [round(max(x0, x1), 3), round(ne["to"][1] * y_scale, 3), round(max(z0, z1), 3)]
                ox, oy, oz = ne.get("origin", [0, 0, 0])
                ne["origin"] = [round((ox - bcx) * sx + tcx, 3), round(oy * y_scale, 3), round((oz - bcz) * sz + tcz, 3)]
                for f in ne["faces"].values():
                    if f.get("texture") in tex_map: f["texture"] = tex_map[f["texture"]]
            elif ne["type"] == "mesh":
                for vk, (vx, vy, vz) in ne["vertices"].items():
                    ne["vertices"][vk] = [round((vx - bcx) * sx + tcx, 3), round(vy * y_scale, 3), round((vz - bcz) * sz + tcz, 3)]
                for f in ne["faces"].values():
                    if f.get("texture") in tex_map: f["texture"] = tex_map[f["texture"]]
            elements.append(ne)

        preview_rects.append((px0, py0, tw, td, label, rel.split("/")[0]))
        buildings_children.append({
            "name": f"{label} ({slug})", "origin": [round(tcx, 3), 0, round(tcz, 3)], "color": 4,
            "uuid": str(uuid.uuid4()), "export": True, "mirror_uv": False, "isOpen": False,
            "locked": False, "visibility": True, "autouv": 0,
            "children": [remap_group(ch, umap) for ch in bdoc["outliner"]],
        })

    for g in outliner:
        if isinstance(g, dict) and g.get("name") == "Buildings":
            g["children"] = buildings_children
            break

    master_doc = {
        "meta": {"format_version": "4.10", "model_format": "free", "box_uv": False},
        "name": "UET Taxila Full Open-World Campus (Satellite-Aligned)",
        "model_identifier": "uet_taxila_full_campus",
        "variable_placeholders": "",
        "variable_placeholder_buttons": [],
        "timeline_setups": [],
        "unhandled_root_fields": {},
        "resolution": base_doc["resolution"],
        "elements": elements,
        "outliner": outliner,
        "textures": textures,
    }
    OUT_BB.write_text(json.dumps(master_doc, separators=(",", ":")), encoding="utf-8")
    print(f"Wrote {OUT_BB.name}: {len(elements)} elements, {len(textures)} textures, {len(buildings_children)} groups ({OUT_BB.stat().st_size/(1024*1024):.2f} MB)")

    # Transparent boxes overlaid directly on roads_preview.png so you can SEE the exact satellite roof alignment!
    cat_colors = {
        "01_departments": "#2b6cb0",
        "02_academic_and_admin": "#b83227",
        "03_hostels": "#2f855a",
        "04_mosques": "#0f766e",
        "05_amenities_and_sports": "#b7791f",
        "06_gates_and_infrastructure": "#4a5568",
    }
    svg_parts = []
    for x, y, w, h, label, cat in preview_rects:
        col = cat_colors.get(cat, "#888")
        svg_parts.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{col}" fill-opacity="0.38" stroke="#ffeb3b" stroke-width="3"/>')
        svg_parts.append(f'<text x="{x+w/2:.1f}" y="{y+h/2+4:.1f}" fill="#ffffff" font-size="12" font-weight="bold" font-family="sans-serif" text-anchor="middle" stroke="#000" stroke-width="2.5" paint-order="stroke">{label}</text>')
    svg = f'<svg width="{BOUNDARY_W}" height="{BOUNDARY_H}" viewBox="0 0 {BOUNDARY_W} {BOUNDARY_H}" xmlns="http://www.w3.org/2000/svg">{"".join(svg_parts)}</svg>'
    Path("/tmp/full_campus_ov2.svg").write_text(svg, encoding="utf-8")
    subprocess.run(["rsvg-convert", "/tmp/full_campus_ov2.svg", "-o", "/tmp/full_campus_ov2.png"], check=True)
    subprocess.run([
        "magick",
        str(ROOT / "roads_preview.png"),
        "-resize", f"{BOUNDARY_W}x{BOUNDARY_H}!",
        "/tmp/full_campus_ov2.png", "-composite",
        "-resize", "800x1412",
        str(OUT_PREVIEW),
    ], check=True)
    print(f"Wrote {OUT_PREVIEW.name} ({OUT_PREVIEW.stat().st_size//1024} KB)")


if __name__ == "__main__":
    main()
