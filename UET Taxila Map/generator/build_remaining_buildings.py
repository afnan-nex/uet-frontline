#!/usr/bin/env python3
"""
Builds the remaining 26 UET Taxila campus buildings/structures, reusing
BuildingBuilder and helpers from build_campus_buildings.py so every single
folder (44/44) has a .sculta script, enterable .bbmodel with nameplate sign,
preview.png, and research.md.
"""

import math
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_campus_buildings as bcb

BASE = bcb.BASE
BOUNDARY_SVG = Path(__file__).resolve().parent.parent / "Untitled" / "Rectangle 90.svg"


def build_masjid_ghousia():
    cat, slug, title = "04_mosques", "jamia_masjid_ghousia", "Jamia Masjid Ghousia"
    b = bcb.BuildingBuilder(slug, title, "JAMIA MASJID GHOUSIA", "#14523b", accent_rgb=(42, 118, 82), plaster_rgb=(242, 239, 232))
    site = [b.box("Courtyard Plinth", 0, -0.3, 0, 28, 0.3, 30, bcb.TEX_SLAB, 0, "site")]
    hall = [
        b.box("Prayer Hall Floor", 0, 0.0, -5, 20, 0.3, 14, bcb.TEX_SLAB, 7, "hall"),
        b.box("Prayer Hall Roof", 0, 5.2, -5, 20.6, 0.4, 14.6, bcb.TEX_TRIM, 0, "hall"),
        b.box("Qibla Wall (W)", -9.7, 0.3, -5, 0.55, 4.9, 14, bcb.TEX_PLASTER, 0, "walls"),
        b.box("Wall N", 0, 0.3, -11.7, 20, 4.9, 0.55, bcb.TEX_PLASTER, 0, "walls"),
        b.box("Wall S", 0, 0.3, 1.7, 20, 4.9, 0.55, bcb.TEX_PLASTER, 0, "walls"),
        b.box("Wall E-N", 9.7, 0.3, -9.5, 0.55, 4.9, 5.0, bcb.TEX_PLASTER, 0, "walls"),
        b.box("Wall E-S", 9.7, 0.3, -0.5, 0.55, 4.9, 5.0, bcb.TEX_PLASTER, 0, "walls"),
        b.box("East Arch Lintel", 9.7, 3.4, -5, 0.55, 1.8, 4.0, bcb.TEX_PLASTER, 0, "walls"),
    ]
    dome = b.add_dome("Dome", 0, 5.6, -5, 4.2, bcb.TEX_PLASTER)
    minaret = [
        b.box("Minaret Base", -9.5, 0, -11.5, 2.2, 2.0, 2.2, bcb.TEX_BRICK, 1, "minaret"),
        b.box("Minaret Shaft", -9.5, 2.0, -11.5, 1.6, 11.0, 1.6, bcb.TEX_PLASTER, 0, "minaret"),
        b.box("Minaret Cap", -9.5, 13.0, -11.5, 1.8, 1.8, 1.8, bcb.TEX_BRICK, 1, "minaret"),
        b.box("Minaret Spire", -9.5, 14.8, -11.5, 0.25, 1.5, 0.25, bcb.TEX_TRIM, 2, "minaret"),
    ]
    gate = [
        b.box("Gate Pillar L", -3.2, 0, 13.5, 0.9, 3.8, 0.9, bcb.TEX_BRICK, 1, "gate"),
        b.box("Gate Pillar R", 3.2, 0, 13.5, 0.9, 3.8, 0.9, bcb.TEX_BRICK, 1, "gate"),
        b.box("Gate Beam", 0, 3.5, 13.5, 7.6, 0.7, 1.1, bcb.TEX_BRICK, 1, "gate"),
        b.box("Signboard - Jamia Masjid Ghousia", 0, 4.25, 14.1, 8.8, 1.35, 0.25, bcb.TEX_SIGN, 4, "signage"),
    ]
    b.groups = [
        bcb.make_group("Site", site, 3),
        bcb.make_group("Prayer Hall", hall, 0),
        bcb.make_group("Dome", dome, 0),
        bcb.make_group("Minaret", minaret, 3),
        bcb.make_group("Gate & Signboard", gate, 1),
    ]
    svg = """<svg width="720" height="360" viewBox="0 0 720 360" xmlns="http://www.w3.org/2000/svg">
      <rect width="720" height="360" fill="#1e242b"/>
      <text x="360" y="30" fill="#f0eee4" font-size="17" font-family="sans-serif" font-weight="bold" text-anchor="middle">JAMIA MASJID GHOUSIA — TOP VIEW</text>
      <g transform="translate(360,195) scale(7.5)">
        <rect x="-14" y="-15" width="28" height="30" fill="#aba394"/>
        <rect x="-10" y="-12" width="20" height="14" fill="#e6e2da" stroke="#2a7652" stroke-width="0.6"/>
        <circle cx="0" cy="-5" r="4.2" fill="#f2efe8" stroke="#999" stroke-width="0.3"/>
        <circle cx="-9.5" cy="-11.5" r="1.4" fill="#2a7652"/>
        <rect x="-4.4" y="13.5" width="8.8" height="1.8" fill="#14523b" stroke="#e2c16b" stroke-width="0.2"/>
      </g>
    </svg>"""
    out_dir = BASE / cat / slug
    b.save(out_dir, svg)
    bcb.write_research(
        out_dir, title, cat, slug,
        "Residential colony west edge (`px 15..95, py 760..810`).",
        "- Prayer Hall `20m × 14m` + dome (`r = 4.2m`) + `16.3m` minaret\n- Signboard: **`JAMIA MASJID GHOUSIA`** above entrance gate",
        "- Open gate → Courtyard → Open east archway into Prayer Hall.",
        (out_dir / "pics" / "satellite_crop.png").exists(),
    )


def build_water_tank():
    cat, slug, title = "05_amenities_and_sports", "overhead_water_tank", "Overhead Water Tank"
    b = bcb.BuildingBuilder(slug, title, "UET WATER TOWER", "#2f4356", accent_rgb=(132, 130, 126), plaster_rgb=(210, 206, 198))
    ids = [
        b.box("Base Pad", 0, -0.3, 0, 14, 0.3, 14, bcb.TEX_SLAB, 7, "base"),
        b.box("Col NW", -3.8, 0.0, -3.8, 1.4, 16.0, 1.4, bcb.TEX_PLASTER, 0, "columns"),
        b.box("Col NE", 3.8, 0.0, -3.8, 1.4, 16.0, 1.4, bcb.TEX_PLASTER, 0, "columns"),
        b.box("Col SW", -3.8, 0.0, 3.8, 1.4, 16.0, 1.4, bcb.TEX_PLASTER, 0, "columns"),
        b.box("Col SE", 3.8, 0.0, 3.8, 1.4, 16.0, 1.4, bcb.TEX_PLASTER, 0, "columns"),
        b.box("Brace Mid", 0, 8.0, 0, 9.0, 0.8, 9.0, bcb.TEX_TRIM, 0, "columns"),
        b.box("Tank Body", 0, 16.0, 0, 10.6, 5.2, 10.6, bcb.TEX_BRICK, 7, "tank"),
        b.box("Tank Cap", 0, 21.2, 0, 11.2, 0.6, 11.2, bcb.TEX_ROOF, 7, "tank"),
        b.box("Signboard - UET Water Tower", 0, 17.5, 5.45, 8.8, 1.4, 0.25, bcb.TEX_SIGN, 4, "signage"),
    ]
    b.groups = [bcb.make_group("Overhead Water Tower", ids, 7)]
    svg = """<svg width="560" height="360" viewBox="0 0 560 360" xmlns="http://www.w3.org/2000/svg">
      <rect width="560" height="360" fill="#1e242b"/>
      <text x="280" y="30" fill="#f0eee4" font-size="17" font-family="sans-serif" font-weight="bold" text-anchor="middle">OVERHEAD WATER TANK — ELEVATION</text>
      <rect x="180" y="300" width="200" height="12" fill="#888"/>
      <rect x="220" y="140" width="20" height="160" fill="#c8c4bc"/>
      <rect x="320" y="140" width="20" height="160" fill="#c8c4bc"/>
      <rect x="220" y="210" width="120" height="12" fill="#aaa"/>
      <rect x="200" y="75" width="160" height="65" fill="#8c8a86"/>
      <rect x="215" y="96" width="130" height="22" fill="#2f4356" stroke="#e2c16b" stroke-width="2"/>
      <text x="280" y="112" fill="#fff" font-size="11" font-family="sans-serif" font-weight="bold" text-anchor="middle">UET WATER TOWER</text>
    </svg>"""
    out_dir = BASE / cat / slug
    b.save(out_dir, svg)
    bcb.write_research(out_dir, title, cat, slug, "Southern corridor landmark tower.", "- Elevated concrete tank on 4 columns, total height `21.8m`.", "- Open ground clearance beneath columns.", False)


def build_gate_2():
    cat, slug, title = "06_gates_and_infrastructure", "gate_2_secondary_entrance", "Gate 2 (Secondary Entrance)"
    b = bcb.BuildingBuilder(slug, title, "UET TAXILA — GATE NO. 2", "#163826", accent_rgb=(150, 74, 52), plaster_rgb=(234, 226, 210))
    ids = [
        b.box("Guardhouse N", -8.5, 0.0, 0, 4.2, 3.8, 4.2, bcb.TEX_PLASTER, 0, "guard"),
        b.box("Pillar W", -5.2, 0.0, 0, 1.8, 6.4, 2.0, bcb.TEX_BRICK, 1, "arch"),
        b.box("Pillar E", 5.2, 0.0, 0, 1.8, 6.4, 2.0, bcb.TEX_BRICK, 1, "arch"),
        b.box("Arch Beam", 0, 5.2, 0, 13.0, 1.6, 2.4, bcb.TEX_BRICK, 1, "arch"),
        b.box("Signboard - Gate No 2", 0, 5.4, 1.35, 10.6, 1.4, 0.25, bcb.TEX_SIGN, 4, "signage"),
    ]
    b.groups = [bcb.make_group("Gate 2 Archway & Guardhouse", ids, 1)]
    svg = """<svg width="640" height="300" viewBox="0 0 640 300" xmlns="http://www.w3.org/2000/svg">
      <rect width="640" height="300" fill="#1e242b"/>
      <text x="320" y="34" fill="#f0eee4" font-size="17" font-family="sans-serif" font-weight="bold" text-anchor="middle">GATE NO. 2 — FRONT ELEVATION</text>
      <rect x="80" y="240" width="480" height="10" fill="#555"/>
      <rect x="140" y="165" width="75" height="75" fill="#e6dece"/>
      <rect x="215" y="105" width="32" height="135" fill="#964a34"/>
      <rect x="393" y="105" width="32" height="135" fill="#964a34"/>
      <rect x="195" y="88" width="250" height="38" fill="#964a34"/>
      <rect x="220" y="95" width="200" height="24" fill="#163826" stroke="#e2c16b" stroke-width="2"/>
      <text x="320" y="112" fill="#fff" font-size="12" font-family="sans-serif" font-weight="bold" text-anchor="middle">UET TAXILA — GATE NO. 2</text>
    </svg>"""
    out_dir = BASE / cat / slug
    b.save(out_dir, svg)
    bcb.write_research(out_dir, title, cat, slug, "North-west campus gate (`px 15..60, py 295..325`).", "- Clear roadway opening `8.6m × 5.2m` + guardhouse.", "- Open secondary gatehouse & driveway.", True)


def build_perimeter_walls():
    cat, slug, title = "06_gates_and_infrastructure", "perimeter_boundary_walls", "Perimeter Boundary Walls"
    text = BOUNDARY_SVG.read_text(encoding="utf-8")
    m = re.search(r'd="([^"]+)"', text)
    tokens = re.findall(r"[MLZ]|-?\d*\.?\d+(?:e-?\d+)?", m.group(1))
    pts = []
    i = 0
    while i < len(tokens):
        if tokens[i] in ("M", "L"):
            pts.append((float(tokens[i + 1]), float(tokens[i + 2])))
            i += 3
        else:
            i += 1
    poly = pts[:73] + [pts[153]]
    b = bcb.BuildingBuilder(slug, title, "UET TAXILA PERIMETER", "#2c353d", accent_rgb=(176, 158, 134), plaster_rgb=(210, 198, 176))
    cx, cz = 688.0, 1214.0
    wall_ids = []
    for k in range(len(poly)):
        x0, z0 = poly[k][0] - cx, poly[k][1] - cz
        x1, z1 = poly[(k + 1) % len(poly)][0] - cx, poly[(k + 1) % len(poly)][1] - cz
        length = math.hypot(x1 - x0, z1 - z0)
        if length < 3.0:
            continue
        rot_y = -math.degrees(math.atan2(z1 - z0, x1 - x0))
        el = {
            "name": f"Wall {k+1:02d}", "box_uv": False, "rescale": False, "locked": False,
            "light_emission": 0, "render_order": "default", "allow_mirror_modeling": True,
            "from": [bcb.r(x0), 0.0, bcb.r(z0 - 0.8)],
            "to": [bcb.r(x0 + length), 4.0, bcb.r(z0 + 0.8)],
            "autouv": 0, "color": 0, "origin": [bcb.r(x0), 0.0, bcb.r(z0)],
            "rotation": [0, bcb.r(rot_y), 0],
            "faces": {s: {"uv": [0, 0, 16, 16], "texture": bcb.TEX_PLASTER} for s in ("north", "east", "south", "west", "up", "down")},
            "type": "cube", "uuid": __import__("uuid").uuid4().__str__(),
        }
        b.elements.append(el)
        wall_ids.append(el["uuid"])
    b.sculta_lines.append("# 74 perimeter wall segments following Rectangle 90.svg boundary")
    b.groups = [bcb.make_group("Perimeter Boundary Wall Segments", wall_ids, 0)]
    path_d = "M " + " L ".join(f"{x:.1f},{y:.1f}" for x, y in poly) + " Z"
    svg = f"""<svg width="500" height="720" viewBox="0 0 1376 2428" xmlns="http://www.w3.org/2000/svg">
      <rect width="1376" height="2428" fill="#1e242b"/>
      <path d="{path_d}" fill="#2b333d" stroke="#d9c6a6" stroke-width="14"/>
      <text x="688" y="140" fill="#fff" font-size="68" text-anchor="middle" font-family="sans-serif" font-weight="bold">PERIMETER BOUNDARY WALLS</text>
    </svg>"""
    out_dir = BASE / cat / slug
    b.save(out_dir, svg)
    bcb.write_research(out_dir, title, cat, slug, "Follows exact `Rectangle 90.svg` university outline.", f"- `{len(wall_ids)}` continuous wall segments, `4.0m` tall, `1.6m` thick.", "- Exact perimeter match with `UET_Taxila_Ground.bbmodel`.", False)


def build_faculty_colony():
    cat, slug, title = "05_amenities_and_sports", "faculty_residential_colony", "Faculty Residential Colony"
    b = bcb.BuildingBuilder(slug, title, "FACULTY RESIDENTIAL COLONY", "#2c4636", accent_rgb=(146, 86, 62), plaster_rgb=(228, 220, 206))
    ids = []
    # Modular template row of 6 enterable single-story faculty bungalows
    for row in range(2):
        for col in range(3):
            ox, oz = (col - 1) * 18.0, (row - 0.5) * 20.0
            tag = f"House R{row+1}C{col+1}"
            ids += [
                b.box(f"{tag} Floor", ox, 0, oz, 12, 0.3, 14, bcb.TEX_SLAB, 7, "houses"),
                b.box(f"{tag} Roof", ox, 3.6, oz, 12.6, 0.35, 14.6, bcb.TEX_ROOF, 7, "houses"),
                b.box(f"{tag} Wall N", ox, 0.3, oz - 6.7, 12, 3.3, 0.45, bcb.TEX_PLASTER, 0, "houses"),
                b.box(f"{tag} Wall W", ox - 5.7, 0.3, oz, 0.45, 3.3, 14, bcb.TEX_PLASTER, 0, "houses"),
                b.box(f"{tag} Wall E", ox + 5.7, 0.3, oz, 0.45, 3.3, 14, bcb.TEX_PLASTER, 0, "houses"),
                b.box(f"{tag} Wall S-W", ox - 3.6, 0.3, oz + 6.7, 4.8, 3.3, 0.45, bcb.TEX_PLASTER, 0, "houses"),
                b.box(f"{tag} Wall S-E", ox + 3.6, 0.3, oz + 6.7, 4.8, 3.3, 0.45, bcb.TEX_PLASTER, 0, "houses"),
            ]
    ids.append(b.box("Colony Gate Signboard", 0, 4.0, 20.0, 12.0, 1.5, 0.25, bcb.TEX_SIGN, 4, "signage"))
    b.groups = [bcb.make_group("Modular Colony Houses (6x Template)", ids, 3)]
    svg = """<svg width="720" height="420" viewBox="0 0 720 420" xmlns="http://www.w3.org/2000/svg">
      <rect width="720" height="420" fill="#1e242b"/>
      <text x="360" y="34" fill="#f0eee4" font-size="17" font-family="sans-serif" font-weight="bold" text-anchor="middle">FACULTY COLONY — MODULAR 6-HOUSE TEMPLATE</text>
      <g transform="translate(360,220) scale(7.2)">
        <rect x="-24" y="-17" width="12" height="14" fill="#dcd4c6" stroke="#92563e" stroke-width="0.5"/>
        <rect x="-6" y="-17" width="12" height="14" fill="#dcd4c6" stroke="#92563e" stroke-width="0.5"/>
        <rect x="12" y="-17" width="12" height="14" fill="#dcd4c6" stroke="#92563e" stroke-width="0.5"/>
        <rect x="-24" y="3" width="12" height="14" fill="#dcd4c6" stroke="#92563e" stroke-width="0.5"/>
        <rect x="-6" y="3" width="12" height="14" fill="#dcd4c6" stroke="#92563e" stroke-width="0.5"/>
        <rect x="12" y="3" width="12" height="14" fill="#dcd4c6" stroke="#92563e" stroke-width="0.5"/>
        <rect x="-6" y="19" width="12" height="1.8" fill="#2c4636" stroke="#e2c16b" stroke-width="0.2"/>
      </g>
    </svg>"""
    out_dir = BASE / cat / slug
    b.save(out_dir, svg)
    bcb.write_research(out_dir, title, cat, slug, "West-side grid of faculty/staff houses (`px 20..365, py 340..1030`).", "- Reusable 6-house enterable bungalow template (`12m × 14m` each) ready to duplicate across the 13 colony streets.", "- Every bungalow has an open south doorway into its interior.", False)


def main():
    # Remaining 6 Departments
    bcb.build_standard_academic("01_departments", "environmental_engineering", "Department of Environmental Engineering", "ENVIRONMENTAL ENGG DEPT", "#234a36", 38, 24, 2, True, "ENV. LABS / CLASSROOMS", (128, 86, 58))
    bcb.build_standard_academic("01_departments", "electronics_engineering", "Department of Electronics Engineering", "ELECTRONICS ENGG DEPT", "#1a355b", 40, 24, 2, True, "ELECTRONICS / VLSI LABS", (152, 74, 54))
    bcb.build_standard_academic("01_departments", "metallurgy_and_materials", "Department of Metallurgy & Materials", "METALLURGY & MATERIALS", "#4a3228", 40, 26, 2, False, "FOUNDRY / MATERIALS LAB", (160, 78, 52))
    bcb.build_standard_academic("01_departments", "mechatronics_engineering", "Department of Mechatronics Engineering", "MECHATRONICS ENGG DEPT", "#233c4f", 42, 26, 2, True, "ROBOTICS / CONTROL LABS", (142, 76, 56))
    bcb.build_standard_academic("01_departments", "energy_engineering", "Department of Energy Engineering", "ENERGY ENGINEERING DEPT", "#2a472e", 38, 24, 2, True, "SOLAR / THERMAL LABS", (134, 88, 56))
    bcb.build_standard_academic("01_departments", "basic_sciences_and_humanities", "Faculty of Basic Sciences & Humanities", "BASIC SCIENCES & HUMANITIES", "#3a344f", 46, 26, 2, False, "MATH / PHYSICS / LECTURES", (144, 80, 62))

    # Remaining 7 Hostels
    for slug, title, sign, bg in [
        ("quaid_e_azam_hall", "Quaid-e-Azam Hall (Boys Hostel)", "QUAID-E-AZAM HALL", "#1a3d2d"),
        ("abu_bakr_hall", "Abu Bakr Hall (Boys Hostel)", "ABU BAKR HALL", "#1a3d2d"),
        ("allama_iqbal_hall", "Allama Iqbal Hall (Boys Hostel)", "ALLAMA IQBAL HALL", "#1a3d2d"),
        ("ali_hall", "Ali Hall (Boys Hostel)", "ALI HALL", "#1a3d2d"),
        ("usman_hall", "Usman Hall (Boys Hostel)", "USMAN HALL", "#1a3d2d"),
        ("bilal_hall", "Bilal Hall (Boys Hostel)", "BILAL HALL", "#1a3d2d"),
        ("ayesha_girls_hostel", "Ayesha Girls Hostel", "AYESHA GIRLS HOSTEL", "#5c2552"),
    ]:
        bcb.build_standard_academic("03_hostels", slug, title, sign, bg, 44, 22, 3, False, "ROOMS / MESS / COMMON", (152, 82, 60))

    # Remaining 4 Academic & Admin
    bcb.build_standard_academic("02_academic_and_admin", "combined_academic_block", "Combined Academic Block", "COMBINED ACADEMIC BLOCK", "#1c3354", 60, 32, 3, True, "SMART CLASSROOMS / HALLS", (156, 74, 54))
    bcb.build_standard_academic("02_academic_and_admin", "university_auditorium", "University Auditorium", "UNIVERSITY AUDITORIUM", "#4c2222", 42, 34, 2, False, "MAIN STAGE / SEATING HALL", (146, 62, 48))
    bcb.build_standard_academic("02_academic_and_admin", "central_workshop", "Central Workshop", "CENTRAL WORKSHOP", "#3d3a34", 54, 28, 1, False, "MACHINE / WELDING / WOOD", (128, 84, 58))
    bcb.build_standard_academic("02_academic_and_admin", "research_and_tite_center", "Research & TITE Center", "RESEARCH & TITE CENTER", "#1f3f4a", 38, 24, 2, True, "TITE / RESEARCH LABS", (136, 78, 56))

    # Remaining 1 Mosque
    build_masjid_ghousia()

    # Remaining 6 Amenities & Colony
    bcb.build_standard_academic("05_amenities_and_sports", "main_cafeteria", "Main Cafeteria", "MAIN CAFETERIA", "#6b2e1d", 34, 22, 1, False, "DINING / KITCHEN / SEATING", (176, 86, 52))
    bcb.build_standard_academic("05_amenities_and_sports", "medical_center_dispensary", "Medical Center / Dispensary", "MEDICAL CENTER", "#1c524a", 24, 16, 1, False, "CLINIC / PHARMACY / WARD", (126, 108, 92))
    bcb.build_standard_academic("05_amenities_and_sports", "campus_bank", "Campus Bank", "CAMPUS BANK", "#1b365d", 20, 14, 1, False, "COUNTERS / ATM LOBBY", (122, 92, 68))
    bcb.build_standard_academic("05_amenities_and_sports", "bus_stand_transport", "Bus Stand / Transport Section", "TRANSPORT & BUS STAND", "#333942", 46, 16, 1, False, "WAITING SHED / OFFICE", (126, 100, 74))
    build_water_tank()
    build_faculty_colony()

    # Remaining 2 Gates & Infrastructure
    build_gate_2()
    build_perimeter_walls()


if __name__ == "__main__":
    main()
