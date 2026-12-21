#!/usr/bin/env python3
"""
Hand-crafted, satellite-faithful builds — Batch 2 (8 distinct landmarks):
  1. Research & TITE Center    (angled butterfly solar wings + T-bar walkway)
  2. Ayesha Girls Hostel       (long skylight atrium hostel + buttressed facades)
  3. Foreign Faculty Hostel    (stepped terrace suite block + garden portico)
  4. Central Library           (square hollow-courtyard library + reading court)
  5. University Auditorium     (octagonal acoustic hall + stepped foyer)
  6. Computer Engineering      (H-shaped solar wing block + recessed court)
  7. Software Engineering      (stepped multi-bar solar complex + courtyard)
  8. Industrial Engineering    (dual-wing heavy lab hall + solar rows)
"""

import math
import sys
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_campus_buildings as bcb

BASE = bcb.BASE


def rot_cube(b, name, cx, y0, cz, sx, sy, sz, rot_y_deg, tex, color=0):
    el = {
        "name": name, "box_uv": False, "rescale": False, "locked": False,
        "light_emission": 0, "render_order": "default", "allow_mirror_modeling": True,
        "from": [bcb.r(cx - sx / 2), bcb.r(y0), bcb.r(cz - sz / 2)],
        "to": [bcb.r(cx + sx / 2), bcb.r(y0 + sy), bcb.r(cz + sz / 2)],
        "autouv": 0, "color": color, "origin": [bcb.r(cx), bcb.r(y0), bcb.r(cz)],
        "rotation": [0, bcb.r(rot_y_deg), 0],
        "faces": {s: {"uv": [0, 0, 32 if tex in (bcb.TEX_SOLAR, bcb.TEX_BRICK) else 16, 32 if tex in (bcb.TEX_SOLAR, bcb.TEX_BRICK) else 16], "texture": tex}
                  for s in ("north", "east", "south", "west", "up", "down")},
        "type": "cube", "uuid": str(uuid.uuid4()),
    }
    b.elements.append(el)
    return el["uuid"]


def build_tite_center():
    """Real angled butterfly / V-wing solar complex + east T-bar wing from fit_south.png!"""
    slug, title = "research_and_tite_center", "Research & TITE Center"
    b = bcb.BuildingBuilder(slug, title, "RESEARCH & TITE CENTER", "#1f3f4a", accent_rgb=(136, 78, 56))
    ids = [
        b.box("Site Pad", 0, -0.3, 0, 48, 0.3, 68, bcb.TEX_SLAB, 0, "site"),
        # East vertical T-bar entrance wing facing Gate 1 Blvd
        b.box("East T-Bar Floor", 11, 0.0, 0, 9.0, 8.2, 46, bcb.TEX_PLASTER, 0, "tbar"),
        b.box("East T-Bar Roof", 11, 8.2, 0, 9.4, 0.35, 46.4, bcb.TEX_ROOF, 7, "tbar"),
        # Central link bridge to west solar wings
        b.box("Central Link", 0, 0.0, 0, 14.0, 8.2, 10.0, bcb.TEX_TRIM, 0, "link"),
        # West main solar rectangular core
        b.box("West Core", -10, 0.0, 0, 13.0, 8.2, 24.0, bcb.TEX_PLASTER, 0, "core"),
        b.box("West Core Roof", -10, 8.2, 0, 13.4, 0.35, 24.4, bcb.TEX_ROOF, 7, "core"),
        b.box("West Core Solar", -10, 8.55, 0, 10.5, 0.16, 20.0, bcb.TEX_SOLAR, 6, "solar"),
        # Angled north-west & south-west butterfly wings (matching satellite!)
        rot_cube(b, "Wing NW", -8.0, 0.0, -21.0, 22.0, 8.2, 11.0, 32.0, bcb.TEX_PLASTER, 0),
        rot_cube(b, "Wing NW Solar", -8.0, 8.25, -21.0, 18.0, 0.16, 8.0, 32.0, bcb.TEX_SOLAR, 6),
        rot_cube(b, "Wing SW", -8.0, 0.0, 21.0, 22.0, 8.2, 11.0, -32.0, bcb.TEX_PLASTER, 0),
        rot_cube(b, "Wing SW Solar", -8.0, 8.25, 21.0, 18.0, 0.16, 8.0, -32.0, bcb.TEX_SOLAR, 6),
        # East entrance canopy & signboard facing Gate 1 Main Blvd
        b.box("East Canopy", 17.5, 3.8, 0, 4.4, 0.5, 11.0, bcb.TEX_BRICK, 1, "portico"),
        b.box("Signboard - TITE Center", 19.8, 4.35, 0, 0.25, 1.5, 10.2, bcb.TEX_SIGN, 4, "signage"),
    ]
    b.groups = [bcb.make_group("TITE Butterfly Solar Complex", ids, 4)]
    svg = """<svg width="640" height="420" viewBox="0 0 640 420" xmlns="http://www.w3.org/2000/svg">
      <rect width="640" height="420" fill="#1e242b"/>
      <text x="320" y="30" fill="#f0eee4" font-size="16" font-family="sans-serif" font-weight="bold" text-anchor="middle">RESEARCH &amp; TITE CENTER — BUTTERFLY SOLAR WINGS</text>
      <g transform="translate(320,220) scale(4.8)">
        <rect x="-16.5" y="-12" width="13" height="24" fill="#dcd4c6"/>
        <rect x="-15" y="-10" width="10" height="20" fill="#1c2c4e"/>
        <rect x="-19" y="-26.5" width="22" height="11" fill="#dcd4c6" transform="rotate(-32 -8 -21)"/>
        <rect x="-17" y="-25" width="18" height="8" fill="#1c2c4e" transform="rotate(-32 -8 -21)"/>
        <rect x="-19" y="15.5" width="22" height="11" fill="#dcd4c6" transform="rotate(32 -8 21)"/>
        <rect x="-17" y="17" width="18" height="8" fill="#1c2c4e" transform="rotate(32 -8 21)"/>
        <rect x="-7" y="-5" width="14" height="10" fill="#d0c8b8"/>
        <rect x="6.5" y="-23" width="9" height="46" fill="#dcd4c6" stroke="#884e38" stroke-width="0.6"/>
        <rect x="15.5" y="-5.5" width="4.4" height="11" fill="#884e38"/>
      </g>
    </svg>"""
    b.save(BASE / "02_academic_and_admin" / slug, svg)


def build_ayesha_girls_hostel():
    """Real long atrium hostel with central skylight shaft & sawtooth bays from fit_south.png!"""
    slug, title = "ayesha_girls_hostel", "Ayesha Girls Hostel"
    b = bcb.BuildingBuilder(slug, title, "AYESHA GIRLS HOSTEL", "#5c2552", accent_rgb=(156, 86, 112), plaster_rgb=(240, 236, 230))
    ids = [
        b.box("Site Pad", 0, -0.3, 0, 34, 0.3, 62, bcb.TEX_SLAB, 0, "site"),
        # Long main hall with hollow skylight corridor
        b.box("Wing W", -7.5, 0.0, 2, 7.0, 10.6, 40, bcb.TEX_PLASTER, 0, "main"),
        b.box("Wing E", 7.5, 0.0, 2, 7.0, 10.6, 40, bcb.TEX_PLASTER, 0, "main"),
        b.box("Wing N", 0, 0.0, -14.5, 8.0, 10.6, 7.0, bcb.TEX_PLASTER, 0, "main"),
        b.box("Wing S", 0, 0.0, 18.5, 8.0, 10.6, 7.0, bcb.TEX_PLASTER, 0, "main"),
        # Central skylight glass atrium roof
        b.box("Skylight Atrium", 0, 9.8, 2, 7.8, 0.6, 26, bcb.TEX_SOLAR, 6, "skylight"),
        # Sawtooth bay ribs on west & east sides
        *[b.box(f"Bay W{i}", -12.0, 0.0, -12 + i * 7, 2.4, 10.2, 4.0, bcb.TEX_TRIM, 0, "bays") for i in range(5)],
        *[b.box(f"Bay E{i}", 12.0, 0.0, -12 + i * 7, 2.4, 10.2, 4.0, bcb.TEX_TRIM, 0, "bays") for i in range(5)],
        # North rounded/hex pavilion cap (visible right above main block in fit_south.png!)
        b.box("North Pavilion", 0, 0.0, -24.5, 16.0, 7.2, 10.0, bcb.TEX_TRIM, 0, "pavilion"),
        # West Gate & Signboard facing Gate 1 Blvd
        b.box("West Gate Canopy", -14.5, 3.8, 2, 3.8, 0.5, 10.0, bcb.TEX_BRICK, 1, "portico"),
        b.box("Signboard - Ayesha Girls Hostel", -16.5, 4.35, 2, 0.25, 1.5, 9.6, bcb.TEX_SIGN, 4, "signage"),
    ]
    b.groups = [bcb.make_group("Skylight Atrium Hostel", ids, 6)]
    svg = """<svg width="560" height="400" viewBox="0 0 560 400" xmlns="http://www.w3.org/2000/svg">
      <rect width="560" height="400" fill="#1e242b"/>
      <text x="280" y="30" fill="#f0eee4" font-size="16" font-family="sans-serif" font-weight="bold" text-anchor="middle">AYESHA GIRLS HOSTEL — SKYLIGHT ATRIUM</text>
      <g transform="translate(280,210) scale(5.2)">
        <rect x="-8" y="-29.5" width="16" height="10" fill="#d0c8b8" stroke="#9c5670" stroke-width="0.5"/>
        <rect x="-11" y="-18" width="22" height="40" fill="#f0ece6" stroke="#9c5670" stroke-width="0.5"/>
        <rect x="-3.9" y="-11" width="7.8" height="26" fill="#2c4868"/>
        <rect x="-13.2" y="-14" width="2.4" height="4" fill="#d0c8b8"/>
        <rect x="-13.2" y="-7" width="2.4" height="4" fill="#d0c8b8"/>
        <rect x="-13.2" y="0" width="2.4" height="4" fill="#d0c8b8"/>
        <rect x="-13.2" y="7" width="2.4" height="4" fill="#d0c8b8"/>
        <rect x="-13.2" y="14" width="2.4" height="4" fill="#d0c8b8"/>
        <rect x="10.8" y="-14" width="2.4" height="4" fill="#d0c8b8"/>
        <rect x="10.8" y="-7" width="2.4" height="4" fill="#d0c8b8"/>
        <rect x="10.8" y="0" width="2.4" height="4" fill="#d0c8b8"/>
        <rect x="10.8" y="7" width="2.4" height="4" fill="#d0c8b8"/>
        <rect x="10.8" y="14" width="2.4" height="4" fill="#d0c8b8"/>
      </g>
    </svg>"""
    b.save(BASE / "03_hostels" / slug, svg)


def build_foreign_faculty():
    slug, title = "foreign_faculty_hostel", "Foreign Faculty Hostel"
    b = bcb.BuildingBuilder(slug, title, "FOREIGN FACULTY HOSTEL", "#223b5e", accent_rgb=(122, 92, 68))
    ids = [
        b.box("Garden Lawn", -6, 0.0, 0, 12, 0.14, 42, bcb.TEX_LAWN, 3, "site"),
        b.box("Main Suite Block", 4, 0.0, 0, 14, 10.6, 40, bcb.TEX_PLASTER, 0, "main"),
        b.box("Stepped Terrace N", 2, 0.0, -21, 16, 7.2, 8, bcb.TEX_TRIM, 0, "terrace"),
        b.box("Stepped Terrace S", 2, 0.0, 21, 16, 7.2, 8, bcb.TEX_TRIM, 0, "terrace"),
        b.box("Balcony F1", -3.4, 3.6, 0, 1.2, 0.28, 38, bcb.TEX_BRICK, 1, "main"),
        b.box("Balcony F2", -3.4, 7.2, 0, 1.2, 0.28, 38, bcb.TEX_BRICK, 1, "main"),
        b.box("Roof Parapet", 4, 10.6, 0, 14.6, 0.8, 40.6, bcb.TEX_BRICK, 1, "roof"),
        b.box("West Porch Canopy", -5.2, 3.6, 0, 4.4, 0.5, 11.0, bcb.TEX_BRICK, 1, "portico"),
        b.box("Signboard - Foreign Faculty", -7.5, 4.15, 0, 0.25, 1.5, 10.0, bcb.TEX_SIGN, 4, "signage"),
    ]
    b.groups = [bcb.make_group("Terraced Faculty Suites", ids, 3)]
    svg = """<svg width="560" height="400" viewBox="0 0 560 400" xmlns="http://www.w3.org/2000/svg">
      <rect width="560" height="400" fill="#1e242b"/>
      <text x="280" y="30" fill="#f0eee4" font-size="16" font-family="sans-serif" font-weight="bold" text-anchor="middle">FOREIGN FACULTY HOSTEL — TERRACED SUITES</text>
      <g transform="translate(280,210) scale(5.4)">
        <rect x="-12" y="-21" width="12" height="42" fill="#3e7c38"/>
        <rect x="-3" y="-20" width="14" height="40" fill="#e2d8c4" stroke="#7a5c44" stroke-width="0.6"/>
        <rect x="-6" y="-25" width="16" height="8" fill="#d0c8b8"/>
        <rect x="-6" y="17" width="16" height="8" fill="#d0c8b8"/>
        <rect x="-7.4" y="-5.5" width="4.4" height="11" fill="#7a5c44"/>
      </g>
    </svg>"""
    b.save(BASE / "03_hostels" / slug, svg)


def build_central_library():
    """Square hollow-courtyard library with reading court from fit_west.png!"""
    slug, title = "central_library", "Central Library"
    b = bcb.BuildingBuilder(slug, title, "CENTRAL LIBRARY", "#2b3f2e", accent_rgb=(132, 82, 54))
    ids = [
        b.box("Courtyard Lawn", 0, 0.0, 0, 16, 0.14, 18, bcb.TEX_LAWN, 3, "courtyard"),
        b.box("Wing N", 0, 0.0, -13.5, 36, 8.6, 9.0, bcb.TEX_PLASTER, 0, "wings"),
        b.box("Wing S", 0, 0.0, 13.5, 36, 8.6, 9.0, bcb.TEX_PLASTER, 0, "wings"),
        b.box("Wing W", -13.5, 0.0, 0, 9.0, 8.6, 18, bcb.TEX_PLASTER, 0, "wings"),
        b.box("Wing E", 13.5, 0.0, 0, 9.0, 8.6, 18, bcb.TEX_PLASTER, 0, "wings"),
        b.box("Solar North", 0, 8.65, -13.5, 28, 0.16, 6.2, bcb.TEX_SOLAR, 6, "solar"),
        b.box("South Portico", 0, 4.0, 20.5, 13.0, 0.6, 5.2, bcb.TEX_BRICK, 1, "portico"),
        b.box("Signboard - Central Library", 0, 4.65, 23.2, 11.4, 1.5, 0.25, bcb.TEX_SIGN, 4, "signage"),
    ]
    b.groups = [bcb.make_group("Courtyard Central Library", ids, 2)]
    svg = """<svg width="640" height="360" viewBox="0 0 640 360" xmlns="http://www.w3.org/2000/svg">
      <rect width="640" height="360" fill="#1e242b"/>
      <text x="320" y="30" fill="#f0eee4" font-size="16" font-family="sans-serif" font-weight="bold" text-anchor="middle">CENTRAL LIBRARY — HOLLOW READING COURTYARD</text>
      <g transform="translate(320,190) scale(6.0)">
        <rect x="-18" y="-18" width="36" height="36" fill="#e2d8c4" stroke="#845236" stroke-width="0.6"/>
        <rect x="-8" y="-9" width="16" height="18" fill="#3e7c38"/>
        <rect x="-14" y="-16.6" width="28" height="6.2" fill="#1c2c4e"/>
        <rect x="-6.5" y="18" width="13" height="5" fill="#845236"/>
      </g>
    </svg>"""
    b.save(BASE / "02_academic_and_admin" / slug, svg)


def build_university_auditorium():
    """Real octagonal acoustic auditorium hall from fit_west.png!"""
    slug, title = "university_auditorium", "University Auditorium"
    b = bcb.BuildingBuilder(slug, title, "UNIVERSITY AUDITORIUM", "#4c2222", accent_rgb=(146, 62, 48))
    ids = []
    for i in range(8):
        ang = i * 45.0
        ids.append(rot_cube(b, f"Oct Hall Seg {i+1}", 0, 0.0, -2, 26.0, 9.5, 11.0, ang, bcb.TEX_PLASTER, 0))
    ids += [
        rot_cube(b, "Oct Roof Cap", 0, 9.5, -2, 22.0, 1.4, 22.0, 22.5, bcb.TEX_ROOF, 7),
        b.box("Acoustic Dome", 0, 10.9, -2, 12.0, 2.2, 12.0, bcb.TEX_TRIM, 0, "dome"),
        b.box("South Foyer", 0, 0.0, 14, 18.0, 5.2, 8.0, bcb.TEX_BRICK, 1, "foyer"),
        b.box("Signboard - University Auditorium", 0, 5.25, 18.1, 12.6, 1.5, 0.25, bcb.TEX_SIGN, 4, "signage"),
    ]
    b.groups = [bcb.make_group("Octagonal Auditorium Hall", ids, 1)]
    svg = """<svg width="640" height="360" viewBox="0 0 640 360" xmlns="http://www.w3.org/2000/svg">
      <rect width="640" height="360" fill="#1e242b"/>
      <text x="320" y="30" fill="#f0eee4" font-size="16" font-family="sans-serif" font-weight="bold" text-anchor="middle">UNIVERSITY AUDITORIUM — OCTAGONAL HALL</text>
      <g transform="translate(320,190) scale(6.8)">
        <polygon points="-14,-8 -8,-14 8,-14 14,-8 14,4 8,10 -8,10 -14,4" fill="#dcd4c6" stroke="#923e30" stroke-width="0.6"/>
        <circle cx="0" cy="-2" r="6" fill="#a8a298"/>
        <rect x="-9" y="10" width="18" height="8" fill="#923e30"/>
      </g>
    </svg>"""
    b.save(BASE / "02_academic_and_admin" / slug, svg)


def build_multiwing_solar_dept(slug, title, sign_text, sign_bg, accent):
    """Distinct H/L-shaped solar courtyard engineering complex."""
    b = bcb.BuildingBuilder(slug, title, sign_text, sign_bg, accent_rgb=accent)
    ids = [
        b.box("Site Pad", 0, -0.3, 0, 56, 0.3, 46, bcb.TEX_SLAB, 0, "site"),
        b.box("Inner Court Lawn", 0, 0.0, 0, 14, 0.14, 16, bcb.TEX_LAWN, 3, "courtyard"),
        b.box("West Wing", -14.5, 0.0, 0, 14, 8.2, 38, bcb.TEX_PLASTER, 0, "wings"),
        b.box("East Wing", 14.5, 0.0, -2, 14, 8.2, 34, bcb.TEX_PLASTER, 0, "wings"),
        b.box("North Link", 0, 0.0, -13, 15, 8.2, 11, bcb.TEX_PLASTER, 0, "wings"),
        b.box("Solar West", -14.5, 8.25, 0, 10.5, 0.16, 30, bcb.TEX_SOLAR, 6, "solar"),
        b.box("Solar East", 14.5, 8.25, -2, 10.5, 0.16, 26, bcb.TEX_SOLAR, 6, "solar"),
        b.box("Solar North", 0, 8.25, -13, 12, 0.16, 8, bcb.TEX_SOLAR, 6, "solar"),
        b.box("Entrance Canopy", 0, 3.8, 12, 13, 0.5, 5, bcb.TEX_BRICK, 1, "portico"),
        b.box(f"Signboard - {title}", 0, 4.35, 14.6, 11.8, 1.5, 0.25, bcb.TEX_SIGN, 4, "signage"),
    ]
    b.groups = [bcb.make_group(f"{title} U-Wing Solar", ids, 4)]
    svg = f"""<svg width="640" height="360" viewBox="0 0 640 360" xmlns="http://www.w3.org/2000/svg">
      <rect width="640" height="360" fill="#1e242b"/>
      <text x="320" y="30" fill="#f0eee4" font-size="16" font-family="sans-serif" font-weight="bold" text-anchor="middle">{sign_text} — U-WING SOLAR</text>
      <g transform="translate(320,195) scale(6.0)">
        <rect x="-21.5" y="-19" width="14" height="38" fill="#dcd4c6"/>
        <rect x="7.5" y="-19" width="14" height="34" fill="#dcd4c6"/>
        <rect x="-7.5" y="-18.5" width="15" height="11" fill="#dcd4c6"/>
        <rect x="-7" y="-7.5" width="14" height="16" fill="#3e7c38"/>
        <rect x="-19.7" y="-15" width="10.5" height="30" fill="#1c2c4e"/>
        <rect x="9.3" y="-15" width="10.5" height="26" fill="#1c2c4e"/>
        <rect x="-6" y="-17" width="12" height="8" fill="#1c2c4e"/>
      </g>
    </svg>"""
    b.save(BASE / "01_departments" / slug, svg)


def main():
    build_tite_center()
    build_ayesha_girls_hostel()
    build_foreign_faculty()
    build_central_library()
    build_university_auditorium()
    build_multiwing_solar_dept("computer_engineering", "Department of Computer Engineering", "DEPT. OF COMPUTER ENGINEERING", "#5b1c22", (146, 66, 52))
    build_multiwing_solar_dept("software_engineering", "Department of Software Engineering", "DEPT. OF SOFTWARE ENGINEERING", "#1a355b", (140, 74, 58))
    build_multiwing_solar_dept("industrial_engineering", "Department of Industrial Engineering", "DEPT. OF INDUSTRIAL ENGG", "#2e3d2f", (148, 82, 54))


if __name__ == "__main__":
    main()
