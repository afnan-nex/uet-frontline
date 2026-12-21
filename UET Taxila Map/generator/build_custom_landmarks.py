#!/usr/bin/env python3
"""
Hand-crafted, satellite-faithful architectural builds for 6 major UET Taxila
buildings so NONE of them look like generic rectangular boxes:

  1. Abu Bakr Hall          (03_hostels/abu_bakr_hall)
     — Massive wide hollow courtyard hostel + protruding east bay
  2. Quaid-e-Azam Hall      (03_hostels/quaid_e_azam_hall)
     — Twin-courtyard (figure-8) hostel with central bridge wing
  3. Allama Iqbal Hall      (03_hostels/allama_iqbal_hall)
     — Wide courtyard hostel with inner dividing hall + south veranda
  4. Civil Engineering      (01_departments/civil_engineering)
     — Iconic Octagon Courtyard Pavilion + Central Solar Hall + East Courtyard
  5. Sports Complex & Gym   (05_amenities_and_sports/sports_complex_and_gymnasium)
     — Stepped silver-roofed indoor arena + side wings + front entrance canopy
  6. Fatima Girls Hostel    (03_hostels/fatima_girls_hostel)
     — Twin parallel white wings separated by a green inner courtyard & walkway
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_campus_buildings as bcb

BASE = bcb.BASE


def build_courtyard_hostel(slug, title, sign_text, sign_bg, w, d, wing_t, h_floors=3,
                           twin=False, east_protrusion=False, accent=(148, 78, 56)):
    """Real hollow courtyard hostel (single OR twin figure-8 courtyard!) with open doorway."""
    b = bcb.BuildingBuilder(slug, title, sign_text, sign_bg, accent_rgb=accent)
    fh = 3.6
    th = h_floors * fh

    site = [b.box("Site Pad", 0, -0.3, 0, w + 8, 0.3, d + 8, bcb.TEX_SLAB, 0, "site")]
    slabs, walls, roof, inter = [], [], [], []

    # Outer 4 wings (hollow center!)
    for f in range(h_floors):
        y = f * fh
        tex = bcb.TEX_SLAB if f == 0 else bcb.TEX_TRIM
        slabs += [
            b.box(f"Wing N F{f}", 0, y, -d / 2 + wing_t / 2, w, 0.3, wing_t, tex, 7, "slabs"),
            b.box(f"Wing S F{f}", 0, y, d / 2 - wing_t / 2, w, 0.3, wing_t, tex, 7, "slabs"),
            b.box(f"Wing W F{f}", -w / 2 + wing_t / 2, y, 0, wing_t, 0.3, d - 2 * wing_t, tex, 7, "slabs"),
            b.box(f"Wing E F{f}", w / 2 - wing_t / 2, y, 0, wing_t, 0.3, d - 2 * wing_t, tex, 7, "slabs"),
        ]
        if twin:
            slabs.append(b.box(f"Mid Bridge F{f}", 0, y, 0, wing_t, 0.3, d - 2 * wing_t, tex, 7, "slabs"))

    # Outer walls with REAL open doorway on West (facing road!)
    dw = 4.0
    walls += [
        b.box("Outer North", 0, 0.3, -d / 2 + 0.3, w, th - 0.3, 0.6, bcb.TEX_PLASTER, 0, "walls"),
        b.box("Outer South", 0, 0.3, d / 2 - 0.3, w, th - 0.3, 0.6, bcb.TEX_PLASTER, 0, "walls"),
        b.box("Outer East", w / 2 - 0.3, 0.3, 0, 0.6, th - 0.3, d, bcb.TEX_PLASTER, 0, "walls"),
        b.box("Outer West N", -w / 2 + 0.3, 0.3, -(d / 2 + dw / 2) / 2, 0.6, th - 0.3, (d - dw) / 2, bcb.TEX_PLASTER, 0, "walls"),
        b.box("Outer West S", -w / 2 + 0.3, 0.3, (d / 2 + dw / 2) / 2, 0.6, th - 0.3, (d - dw) / 2, bcb.TEX_PLASTER, 0, "walls"),
        b.box("West Door Lintel", -w / 2 + 0.3, 3.2, 0, 0.6, th - 3.2, dw, bcb.TEX_PLASTER, 0, "walls"),
        # Balcony ledges
        b.box("Balcony N-F1", 0, fh, -d / 2 - 0.4, w, 0.25, 0.8, bcb.TEX_TRIM, 0, "walls"),
        b.box("Balcony S-F1", 0, fh, d / 2 + 0.4, w, 0.25, 0.8, bcb.TEX_TRIM, 0, "walls"),
        b.box("Balcony N-F2", 0, 2 * fh, -d / 2 - 0.4, w, 0.25, 0.8, bcb.TEX_TRIM, 0, "walls"),
        b.box("Balcony S-F2", 0, 2 * fh, d / 2 + 0.4, w, 0.25, 0.8, bcb.TEX_TRIM, 0, "walls"),
    ]

    # Roof slabs (leaving hollow courtyard open to sky!)
    roof += [
        b.box("Roof N", 0, th, -d / 2 + wing_t / 2, w + 0.6, 0.35, wing_t + 0.4, bcb.TEX_ROOF, 7, "roof"),
        b.box("Roof S", 0, th, d / 2 - wing_t / 2, w + 0.6, 0.35, wing_t + 0.4, bcb.TEX_ROOF, 7, "roof"),
        b.box("Roof W", -w / 2 + wing_t / 2, th, 0, wing_t + 0.4, 0.35, d - 2 * wing_t + 0.4, bcb.TEX_ROOF, 7, "roof"),
        b.box("Roof E", w / 2 - wing_t / 2, th, 0, wing_t + 0.4, 0.35, d - 2 * wing_t + 0.4, bcb.TEX_ROOF, 7, "roof"),
        b.box("Parapet N", 0, th + 0.35, -d / 2 - 0.1, w + 0.6, 0.75, 0.4, bcb.TEX_BRICK, 1, "roof"),
        b.box("Parapet S", 0, th + 0.35, d / 2 + 0.1, w + 0.6, 0.75, 0.4, bcb.TEX_BRICK, 1, "roof"),
        b.box("Water Tank", -w * 0.28, th + 0.35, -d / 2 + wing_t / 2, 4.5, 2.6, 4.5, bcb.TEX_STAIR, 7, "roof"),
    ]
    if twin:
        roof.append(b.box("Roof Mid", 0, th, 0, wing_t + 0.4, 0.35, d - 2 * wing_t + 0.4, bcb.TEX_ROOF, 7, "roof"))
        # Two green courtyards!
        cw = (w - 3 * wing_t) / 2
        cd = d - 2 * wing_t
        site += [
            b.box("Courtyard Lawn W", -(wing_t / 2 + cw / 2), 0.0, 0, cw - 1.0, 0.14, cd - 1.0, bcb.TEX_LAWN, 3, "courtyard"),
            b.box("Courtyard Lawn E", (wing_t / 2 + cw / 2), 0.0, 0, cw - 1.0, 0.14, cd - 1.0, bcb.TEX_LAWN, 3, "courtyard"),
            b.box("Courtyard Path W", -(wing_t / 2 + cw / 2), 0.0, 0, cw - 1.0, 0.18, 2.2, bcb.TEX_TRIM, 0, "courtyard"),
            b.box("Courtyard Path E", (wing_t / 2 + cw / 2), 0.0, 0, cw - 1.0, 0.18, 2.2, bcb.TEX_TRIM, 0, "courtyard"),
        ]
    else:
        cw = w - 2 * wing_t
        cd = d - 2 * wing_t
        site += [
            b.box("Courtyard Lawn", 0, 0.0, 0, cw - 1.0, 0.14, cd - 1.0, bcb.TEX_LAWN, 3, "courtyard"),
            b.box("Courtyard Cross NS", 0, 0.0, 0, 2.4, 0.18, cd - 1.0, bcb.TEX_TRIM, 0, "courtyard"),
            b.box("Courtyard Cross EW", 0, 0.0, 0, cw - 1.0, 0.18, 2.4, bcb.TEX_TRIM, 0, "courtyard"),
        ]

    if east_protrusion:
        walls.append(b.box("East Annex Wing", w / 2 + 4.5, 0.0, 0, 9.0, th, d * 0.48, bcb.TEX_PLASTER, 0, "annex"))
        roof.append(b.box("East Annex Roof", w / 2 + 4.5, th, 0, 9.4, 0.35, d * 0.50, bcb.TEX_ROOF, 7, "roof"))

    # West entrance porch & signboard
    portico = [
        b.box("Entrance Step", -w / 2 - 2.2, 0.0, 0, 4.4, 0.32, 9.0, bcb.TEX_BRICK, 1, "portico"),
        b.box("Entrance Canopy", -w / 2 - 2.2, 3.6, 0, 4.6, 0.5, 9.4, bcb.TEX_BRICK, 1, "portico"),
        b.box(f"Signboard - {title}", -w / 2 - 4.55, 4.15, 0, 0.25, 1.5, 8.8, bcb.TEX_SIGN, 4, "signage"),
    ]
    b.groups = [
        bcb.make_group("Site & Courtyard", site, 3),
        bcb.make_group(f"Slabs ({h_floors} Stories)", slabs, 7),
        bcb.make_group("Hollow Courtyard Walls", walls, 0),
        bcb.make_group("Entrance & Signboard", portico, 1),
        bcb.make_group("Roof, Parapets & Tank", roof, 7),
    ]
    svg = f"""<svg width="860" height="360" viewBox="0 0 860 360" xmlns="http://www.w3.org/2000/svg">
      <rect width="860" height="360" fill="#1e242b"/>
      <text x="430" y="30" fill="#f0eee4" font-size="16" font-family="sans-serif" font-weight="bold" text-anchor="middle">{sign_text} — CUSTOM COURTYARD TOP VIEW</text>
      <g transform="translate(430,195) scale(4.2)">
        <rect x="{-w/2}" y="{-d/2}" width="{w}" height="{d}" fill="#8d8982" stroke="#994d3a" stroke-width="0.8"/>
        {"".join([
            f'<rect x="{-(wing_t/2+cw)}" y="{-cd/2}" width="{cw}" height="{cd}" fill="#3e7c38"/>'
            f'<rect x="{wing_t/2}" y="{-cd/2}" width="{cw}" height="{cd}" fill="#3e7c38"/>'
        ]) if twin else f'<rect x="{-cw/2}" y="{-cd/2}" width="{cw}" height="{cd}" fill="#3e7c38"/>'}
        {f'<rect x="{w/2}" y="{-d*0.24}" width="9" height="{d*0.48}" fill="#a8a298" stroke="#994d3a" stroke-width="0.6"/>' if east_protrusion else ''}
      </g>
    </svg>"""
    out_dir = BASE / "03_hostels" / slug
    b.save(out_dir, svg)


def build_civil_engineering():
    """Iconic real Civil Engineering complex from fit_east.png:
       West Octagon Courtyard Pavilion + Central Solar Hall + East Courtyard Block!"""
    slug, title = "civil_engineering", "Department of Civil Engineering"
    b = bcb.BuildingBuilder(slug, title, "DEPT. OF CIVIL ENGINEERING", "#3b352a", accent_rgb=(162, 86, 52))
    site = [b.box("Site Pad", 0, -0.3, 0, 108, 0.3, 52, bcb.TEX_SLAB, 0, "site")]
    oct_ids, mid_ids, east_ids, solar_ids, portico_ids = [], [], [], [], []

    # 1. West Octagonal Courtyard Pavilion (center X=-34, outer ring approximated cleanly by 8 sides!)
    ocx, ocz, r_mid = -34.0, 2.0, 13.5
    oct_ids.append(b.box("Octagon Courtyard Lawn", ocx, 0.0, ocz, 16, 0.14, 16, bcb.TEX_LAWN, 3, "octagon"))
    for i in range(8):
        ang = i * 45.0
        rad = __import__("math").radians(ang)
        px = ocx + __import__("math").cos(rad) * r_mid
        pz = ocz + __import__("math").sin(rad) * r_mid
        el = {
            "name": f"Octagon Wing {i+1}", "box_uv": False, "rescale": False, "locked": False,
            "light_emission": 0, "render_order": "default", "allow_mirror_modeling": True,
            "from": [bcb.r(px - 6.2), 0.0, bcb.r(pz - 3.6)],
            "to": [bcb.r(px + 6.2), 8.2, bcb.r(pz + 3.6)],
            "autouv": 0, "color": 0, "origin": [bcb.r(px), 0.0, bcb.r(pz)],
            "rotation": [0, bcb.r(-ang + 90), 0],
            "faces": {s: {"uv": [0, 0, 16, 16], "texture": bcb.TEX_PLASTER} for s in ("north", "east", "south", "west", "up", "down")},
            "type": "cube", "uuid": __import__("uuid").uuid4().__str__(),
        }
        b.elements.append(el)
        oct_ids.append(el["uuid"])

    # 2. Central Connecting Solar Hall (X in [-16, 12], Z in [-18, 12])
    mid_ids += [
        b.box("Central Hall Floor", -2, 0.0, -3, 28, 0.3, 30, bcb.TEX_SLAB, 7, "central"),
        b.box("Central Hall Body N", -2, 0.3, -17.5, 28, 7.9, 0.6, bcb.TEX_PLASTER, 0, "central"),
        b.box("Central Hall Body S-W", -10, 0.3, 11.5, 12, 7.9, 0.6, bcb.TEX_PLASTER, 0, "central"),
        b.box("Central Hall Body S-E", 6, 0.3, 11.5, 12, 7.9, 0.6, bcb.TEX_PLASTER, 0, "central"),
        b.box("Central Hall Roof", -2, 8.2, -3, 28.6, 0.35, 30.6, bcb.TEX_ROOF, 7, "central"),
    ]
    solar_ids.append(b.box("Solar Array Central", -2, 8.55, -8, 22, 0.16, 14, bcb.TEX_SOLAR, 6, "solar"))

    # 3. East Courtyard Square Block (X in [14, 48], Z in [-18, 18], hollow courtyard!)
    ecx, ecz = 31.0, 0.0
    site.append(b.box("East Courtyard Lawn", ecx, 0.0, ecz, 16, 0.14, 16, bcb.TEX_LAWN, 3, "courtyard"))
    east_ids += [
        b.box("East Wing N", ecx, 0.0, -13.5, 34, 8.2, 9.0, bcb.TEX_PLASTER, 0, "east"),
        b.box("East Wing S", ecx, 0.0, 13.5, 34, 8.2, 9.0, bcb.TEX_PLASTER, 0, "east"),
        b.box("East Wing W", ecx - 12.5, 0.0, 0, 9.0, 8.2, 18, bcb.TEX_PLASTER, 0, "east"),
        b.box("East Wing E", ecx + 12.5, 0.0, 0, 9.0, 8.2, 18, bcb.TEX_PLASTER, 0, "east"),
    ]
    solar_ids += [
        b.box("Solar East N", ecx, 8.25, -13.5, 28, 0.16, 6.2, bcb.TEX_SOLAR, 6, "solar"),
        b.box("Solar East S", ecx, 8.25, 13.5, 28, 0.16, 6.2, bcb.TEX_SOLAR, 6, "solar"),
        b.box("Solar East E", ecx + 12.5, 8.25, 0, 6.0, 0.16, 16, bcb.TEX_SOLAR, 6, "solar"),
    ]

    portico_ids += [
        b.box("Main Entrance Canopy", -2, 3.8, 14.5, 12.0, 0.5, 5.4, bcb.TEX_BRICK, 1, "portico"),
        b.box("Signboard - Civil Engineering", -2, 4.35, 17.3, 11.4, 1.5, 0.25, bcb.TEX_SIGN, 4, "signage"),
    ]
    b.groups = [
        bcb.make_group("Site & Lawns", site, 3),
        bcb.make_group("West Octagon Courtyard Pavilion", oct_ids, 4),
        bcb.make_group("Central Connecting Hall", mid_ids, 7),
        bcb.make_group("East Courtyard Block", east_ids, 0),
        bcb.make_group("Rooftop Solar Panels", solar_ids, 6),
        bcb.make_group("Entrance & Signboard", portico_ids, 1),
    ]
    svg = """<svg width="960" height="360" viewBox="0 0 960 360" xmlns="http://www.w3.org/2000/svg">
      <rect width="960" height="360" fill="#1e242b"/>
      <text x="480" y="30" fill="#f0eee4" font-size="16" font-family="sans-serif" font-weight="bold" text-anchor="middle">CIVIL ENGINEERING — OCTAGON + SOLAR HALL + EAST COURTYARD</text>
      <g transform="translate(480,195) scale(6.8)">
        <polygon points="-48,-4 -40,-12 -28,-12 -20,-4 -20,8 -28,16 -40,16 -48,8" fill="#dcd4c6" stroke="#a25634" stroke-width="0.6"/>
        <circle cx="-34" cy="2" r="7.5" fill="#3e7c38"/>
        <rect x="-16" y="-18" width="28" height="30" fill="#8d8982"/>
        <rect x="-13" y="-15" width="22" height="14" fill="#1c2c4e"/>
        <rect x="14" y="-18" width="34" height="36" fill="#dcd4c6"/>
        <rect x="23" y="-9" width="16" height="18" fill="#3e7c38"/>
        <rect x="17" y="-16" width="28" height="6" fill="#1c2c4e"/>
        <rect x="17" y="10" width="28" height="6" fill="#1c2c4e"/>
        <rect x="41" y="-8" width="5.5" height="16" fill="#1c2c4e"/>
      </g>
    </svg>"""
    b.save(BASE / "01_departments" / slug, svg)


def build_sports_complex():
    """Large stepped silver-roofed indoor gymnasium arena with flanking west annex!"""
    slug, title = "sports_complex_and_gymnasium", "Sports Complex & Gymnasium"
    b = bcb.BuildingBuilder(slug, title, "SPORTS COMPLEX & GYM", "#1f475c", accent_rgb=(82, 108, 134), plaster_rgb=(218, 222, 226))
    ids = [
        b.box("Arena Floor", 0, 0.0, 0, 44, 0.35, 36, bcb.TEX_SLAB, 7, "hall"),
        # Open South entrance walls
        b.box("Wall N", 0, 0.35, -17.6, 44, 10.5, 0.7, bcb.TEX_PLASTER, 0, "walls"),
        b.box("Wall W", -21.6, 0.35, 0, 0.7, 10.5, 36, bcb.TEX_PLASTER, 0, "walls"),
        b.box("Wall E", 21.6, 0.35, 0, 0.7, 10.5, 36, bcb.TEX_PLASTER, 0, "walls"),
        b.box("Wall S-W", -14.0, 0.35, 17.6, 16, 10.5, 0.7, bcb.TEX_PLASTER, 0, "walls"),
        b.box("Wall S-E", 14.0, 0.35, 17.6, 16, 10.5, 0.7, bcb.TEX_PLASTER, 0, "walls"),
        b.box("Door Lintel", 0, 4.8, 17.6, 12, 6.05, 0.7, bcb.TEX_PLASTER, 0, "walls"),
        # Stepped vaulted silver gymnasium roof!
        b.box("Vault Tier 1", 0, 10.85, 0, 45.2, 1.2, 37.2, bcb.TEX_ROOF, 7, "roof"),
        b.box("Vault Tier 2", 0, 12.05, 0, 32.0, 1.1, 37.2, bcb.TEX_TRIM, 0, "roof"),
        b.box("Vault Crown", 0, 13.15, 0, 16.0, 0.9, 37.2, bcb.TEX_TRIM, 0, "roof"),
        # Flanking side corridors (west & east lower wings)
        b.box("West Side Wing", -25.5, 0.0, 0, 7.0, 5.2, 26, bcb.TEX_BRICK, 1, "wings"),
        b.box("East Side Wing", 25.5, 0.0, 0, 7.0, 5.2, 26, bcb.TEX_BRICK, 1, "wings"),
        # Front entrance canopy + signboard
        b.box("Front Canopy", 0, 4.6, 20.5, 14.0, 0.55, 5.6, bcb.TEX_BRICK, 1, "portico"),
        b.box("Signboard - Sports Complex", 0, 5.2, 23.4, 12.2, 1.6, 0.25, bcb.TEX_SIGN, 4, "signage"),
    ]
    b.groups = [bcb.make_group("Vaulted Sports Arena", ids, 5)]
    svg = """<svg width="720" height="360" viewBox="0 0 720 360" xmlns="http://www.w3.org/2000/svg">
      <rect width="720" height="360" fill="#1e242b"/>
      <text x="360" y="30" fill="#f0eee4" font-size="16" font-family="sans-serif" font-weight="bold" text-anchor="middle">SPORTS COMPLEX — STEPPED VAULTED ARENA</text>
      <g transform="translate(360,190) scale(5.6)">
        <rect x="-29" y="-13" width="7" height="26" fill="#526c86"/>
        <rect x="22" y="-13" width="7" height="26" fill="#526c86"/>
        <rect x="-22.6" y="-18.6" width="45.2" height="37.2" fill="#8f949a"/>
        <rect x="-16" y="-18.6" width="32" height="37.2" fill="#b4b9bf"/>
        <rect x="-8" y="-18.6" width="16" height="37.2" fill="#d4d9df"/>
        <rect x="-6.1" y="18.6" width="12.2" height="2.4" fill="#1f475c" stroke="#e2c16b" stroke-width="0.25"/>
      </g>
    </svg>"""
    b.save(BASE / "05_amenities_and_sports" / slug, svg)


def build_fatima_girls_hostel():
    """Twin parallel white residential blocks separated by a green inner courtyard!"""
    slug, title = "fatima_girls_hostel", "Fatima Girls Hostel"
    b = bcb.BuildingBuilder(slug, title, "FATIMA GIRLS HOSTEL", "#5c2552", accent_rgb=(156, 86, 112), plaster_rgb=(242, 238, 232))
    ids = [
        b.box("Site Pad", 0, -0.3, 0, 48, 0.3, 42, bcb.TEX_SLAB, 0, "site"),
        b.box("Inner Garden Lawn", 0, 0.0, 0, 40, 0.14, 14, bcb.TEX_LAWN, 3, "courtyard"),
        b.box("Central Walkway", 0, 0.0, 0, 4.4, 0.2, 14, bcb.TEX_TRIM, 0, "courtyard"),
        # North residential block
        b.box("North Block Body", 0, 0.0, -13, 38, 10.6, 11, bcb.TEX_PLASTER, 0, "north"),
        b.box("North Block Roof", 0, 10.6, -13, 38.6, 0.35, 11.6, bcb.TEX_ROOF, 7, "north"),
        b.box("North Balcony F1", 0, 3.6, -7.2, 38, 0.25, 0.8, bcb.TEX_TRIM, 0, "north"),
        b.box("North Balcony F2", 0, 7.2, -7.2, 38, 0.25, 0.8, bcb.TEX_TRIM, 0, "north"),
        # South residential block
        b.box("South Block Body", 0, 0.0, 13, 38, 10.6, 11, bcb.TEX_PLASTER, 0, "south"),
        b.box("South Block Roof", 0, 10.6, 13, 38.6, 0.35, 11.6, bcb.TEX_ROOF, 7, "south"),
        b.box("South Balcony F1", 0, 3.6, 7.2, 38, 0.25, 0.8, bcb.TEX_TRIM, 0, "south"),
        b.box("South Balcony F2", 0, 7.2, 7.2, 38, 0.25, 0.8, bcb.TEX_TRIM, 0, "south"),
        # East Entrance Gate facing Gate 1 Blvd + Signboard
        b.box("East Gate Arch", 20.5, 3.8, 0, 2.2, 0.8, 12.0, bcb.TEX_BRICK, 1, "gate"),
        b.box("Gate Pillar N", 20.5, 0.0, -5.5, 2.0, 4.6, 1.4, bcb.TEX_BRICK, 1, "gate"),
        b.box("Gate Pillar S", 20.5, 0.0, 5.5, 2.0, 4.6, 1.4, bcb.TEX_BRICK, 1, "gate"),
        b.box("Signboard - Fatima Girls Hostel", 21.75, 4.6, 0, 0.25, 1.5, 10.4, bcb.TEX_SIGN, 4, "signage"),
    ]
    b.groups = [bcb.make_group("Twin Parallel Hostel Blocks", ids, 6)]
    svg = """<svg width="720" height="360" viewBox="0 0 720 360" xmlns="http://www.w3.org/2000/svg">
      <rect width="720" height="360" fill="#1e242b"/>
      <text x="360" y="30" fill="#f0eee4" font-size="16" font-family="sans-serif" font-weight="bold" text-anchor="middle">FATIMA GIRLS HOSTEL — TWIN PARALLEL WINGS</text>
      <g transform="translate(360,190) scale(6.2)">
        <rect x="-24" y="-21" width="48" height="42" fill="#aba394"/>
        <rect x="-20" y="-7" width="40" height="14" fill="#3e7c38"/>
        <rect x="-2.2" y="-7" width="4.4" height="14" fill="#d0c8b8"/>
        <rect x="-19" y="-18.5" width="38" height="11" fill="#f2eee8" stroke="#9c5670" stroke-width="0.6"/>
        <rect x="-19" y="7.5" width="38" height="11" fill="#f2eee8" stroke="#9c5670" stroke-width="0.6"/>
        <rect x="19.5" y="-6" width="2.2" height="12" fill="#9c5670"/>
      </g>
    </svg>"""
    b.save(BASE / "03_hostels" / slug, svg)


def main():
    build_courtyard_hostel("abu_bakr_hall", "Abu Bakr Hall (Boys Hostel)", "ABU BAKR HALL", "#1a3d2d", 68, 36, 9.0, 3, twin=False, east_protrusion=True)
    build_courtyard_hostel("quaid_e_azam_hall", "Quaid-e-Azam Hall (Boys Hostel)", "QUAID-E-AZAM HALL", "#1a3d2d", 66, 34, 8.5, 3, twin=True, east_protrusion=False)
    build_courtyard_hostel("allama_iqbal_hall", "Allama Iqbal Hall (Boys Hostel)", "ALLAMA IQBAL HALL", "#1a3d2d", 64, 34, 8.5, 3, twin=True, east_protrusion=False)
    build_civil_engineering()
    build_sports_complex()
    build_fatima_girls_hostel()


if __name__ == "__main__":
    main()
