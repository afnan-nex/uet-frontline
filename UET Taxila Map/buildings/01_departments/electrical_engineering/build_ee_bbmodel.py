#!/usr/bin/env python3
"""
Build electrical_engineering.bbmodel (standalone enterable Blockbench Free-format model)
and preview.png (floor-plan + roof verification) for Department of Electrical Engineering,
UET Taxila — matching electrical_engineering.sculta 1:1.

Units: 1 model unit = 1 meter (origin at center of Main Block courtyard, ground at y = 0).
"""

import base64
import json
import random
import struct
import subprocess
import uuid
import zlib
from pathlib import Path

OUT_DIR = Path(__file__).resolve().parent
OUT_BBMODEL = OUT_DIR / "electrical_engineering.bbmodel"
OUT_PREVIEW = OUT_DIR / "preview.png"

TEX_PLASTER, TEX_BRICK, TEX_TRIM, TEX_SLAB, TEX_ROOF, TEX_SOLAR, TEX_LAWN, TEX_STAIR, TEX_SIGN = range(9)


def r(v: float) -> float:
    v = round(v, 3)
    return 0.0 if v == 0 else v


def make_png(w: int, h: int, pixels: list[tuple[int, int, int, int]]) -> bytes:
    raw = bytearray()
    for y in range(h):
        raw.append(0)
        rs = y * w
        for x in range(w):
            raw.extend(pixels[rs + x])

    def chunk(tag: bytes, data: bytes) -> bytes:
        crc = zlib.crc32(tag + data) & 0xFFFFFFFF
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", crc)

    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
        + chunk(b"IEND", b"")
    )


def solid_noise(rgb, spread=8, seed=1, size=16):
    rng = random.Random(seed)
    px = []
    for _ in range(size * size):
        n = rng.randint(-spread, spread)
        px.append((max(0, min(255, rgb[0] + n)), max(0, min(255, rgb[1] + n)), max(0, min(255, rgb[2] + n)), 255))
    return make_png(size, size, px)


def solar_tex(size=32):
    px = []
    for y in range(size):
        for x in range(size):
            if x % 8 == 0 or y % 8 == 0:
                px.append((170, 182, 200, 255))
            else:
                px.append((28, 44, 78, 255))
    return make_png(size, size, px)


def sign_tex(text: str, w: int = 512, h: int = 96, bg: str = "#163354", border: str = "#d9b35f", fg: str = "#ffffff") -> bytes:
    """Render a crisp building nameplate signboard PNG via SVG -> rsvg-convert."""
    svg_path = OUT_DIR / ".tmp_sign.svg"
    png_path = OUT_DIR / ".tmp_sign.png"
    svg = (
        f'<svg width="{w}" height="{h}" xmlns="http://www.w3.org/2000/svg">'
        f'<rect width="{w}" height="{h}" fill="{bg}"/>'
        f'<rect x="4" y="4" width="{w-8}" height="{h-8}" fill="none" stroke="{border}" stroke-width="5"/>'
        f'<text x="{w/2}" y="{h/2+9}" fill="{fg}" font-size="25" font-weight="bold" '
        f'font-family="sans-serif" text-anchor="middle">{text}</text></svg>'
    )
    svg_path.write_text(svg, encoding="utf-8")
    subprocess.run(["rsvg-convert", str(svg_path), "-o", str(png_path)], check=True)
    data = png_path.read_bytes()
    svg_path.unlink(missing_ok=True)
    png_path.unlink(missing_ok=True)
    return data


def brick_tex(size=32):
    rng = random.Random(7)
    px = []
    for y in range(size):
        row = y // 8
        off = 8 if row % 2 else 0
        for x in range(size):
            if y % 8 == 0 or (x + off) % 16 == 0:
                px.append((196, 186, 172, 255))
            else:
                n = rng.randint(-12, 12)
                px.append((max(0, min(255, 158 + n)), max(0, min(255, 78 + n)), max(0, min(255, 58 + n)), 255))
    return make_png(size, size, px)


def texture_entry(name, w, h, png, tid, particle=False):
    return {
        "path": "", "name": name, "folder": "", "namespace": "", "id": str(tid),
        "width": w, "height": h, "uv_width": w, "uv_height": h, "particle": particle,
        "layers_enabled": False, "sync_to_project": "", "render_mode": "default",
        "render_sides": "auto", "frame_time": 1, "frame_order_type": "loop",
        "frame_order": "", "frame_interpolate": False, "visible": True,
        "internal": True, "saved": False, "uuid": str(uuid.uuid4()),
        "relative_path": "",
        "source": "data:image/png;base64," + base64.b64encode(png).decode("ascii"),
    }


def make_group(name, children, color=0, is_open=True):
    return {
        "name": name, "origin": [0, 0, 0], "color": color,
        "uuid": str(uuid.uuid4()), "export": True, "mirror_uv": False,
        "isOpen": is_open, "locked": False, "visibility": True, "autouv": 0,
        "children": children,
    }


elements: list[dict] = []


def add_box(name: str, cx: float, cy_min: float, cz: float, sx: float, sy: float, sz: float, tex: int, color: int = 0) -> str:
    uv_sz = 32 if tex in (TEX_BRICK, TEX_SOLAR, TEX_LAWN) else 16
    faces = {s: {"uv": [0, 0, uv_sz, uv_sz], "texture": tex} for s in ("north", "east", "south", "west", "up", "down")}
    e = {
        "name": name, "box_uv": False, "rescale": False, "locked": False,
        "light_emission": 0, "render_order": "default", "allow_mirror_modeling": True,
        "from": [r(cx - sx / 2), r(cy_min), r(cz - sz / 2)],
        "to": [r(cx + sx / 2), r(cy_min + sy), r(cz + sz / 2)],
        "autouv": 0, "color": color, "origin": [r(cx), r(cy_min), r(cz)],
        "rotation": [0, 0, 0], "faces": faces, "type": "cube",
        "uuid": str(uuid.uuid4()),
    }
    elements.append(e)
    return e["uuid"]


def main():
    site_ids, main_slabs, main_walls, main_int, main_portico, main_roof, bridge_ids, ext_ids, solar_ids = (
        [] for _ in range(9)
    )

    # 1. Site & Courtyards
    site_ids += [
        add_box("Site Pad", 18, -0.3, 0, 106, 0.3, 86, TEX_SLAB, 0),
        add_box("Approach Plaza", -34, -0.3, 0, 14, 0.36, 18, TEX_TRIM, 0),
        add_box("Main Courtyard Lawn", 0, 0, 0, 26, 0.14, 48, TEX_LAWN, 3),
        add_box("Courtyard Path NS", 0, 0, 0, 3.0, 0.18, 48, TEX_TRIM, 0),
        add_box("Courtyard Path EW", 0, 0, 0, 26, 0.18, 3.0, TEX_TRIM, 0),
        add_box("Courtyard Kiosk Base", -5, 0, -3, 5.5, 0.35, 5.5, TEX_ROOF, 0),
        add_box("Courtyard Kiosk Roof", -5, 2.95, -3, 6.0, 0.30, 6.0, TEX_BRICK, 1),
        add_box("Kiosk Pillar NW", -7.3, 0.35, -5.3, 0.35, 2.6, 0.35, TEX_TRIM, 0),
        add_box("Kiosk Pillar NE", -2.7, 0.35, -5.3, 0.35, 2.6, 0.35, TEX_TRIM, 0),
        add_box("Kiosk Pillar SW", -7.3, 0.35, -0.7, 0.35, 2.6, 0.35, TEX_TRIM, 0),
        add_box("Kiosk Pillar SE", -2.7, 0.35, -0.7, 0.35, 2.6, 0.35, TEX_TRIM, 0),
        add_box("Ext Courtyard Lawn", 55, 0, 0, 14, 0.14, 24, TEX_LAWN, 3),
    ]

    # 2. Main Block Floor Slabs (Ground y=0..0.3, First y=4.2..4.5, Roof y=8.4..8.75)
    for label, y0, tex, lst in (
        ("GF", 0.0, TEX_SLAB, main_slabs),
        ("F1", 4.2, TEX_TRIM, main_slabs),
        ("Roof", 8.4, TEX_ROOF, main_roof),
    ):
        lst += [
            add_box(f"Main {label} West", -20, y0, 0, 14, 0.32, 78, tex, 7),
            add_box(f"Main {label} East", 20, y0, 0, 14, 0.32, 78, tex, 7),
            add_box(f"Main {label} North", 0, y0, -32, 26, 0.32, 14, tex, 7),
            add_box(f"Main {label} South", 0, y0, 32, 26, 0.32, 14, tex, 7),
        ]

    # Roof parapets
    main_roof += [
        add_box("Parapet West", -26.8, 8.72, 0, 0.45, 0.85, 78.4, TEX_BRICK, 1),
        add_box("Parapet East", 26.8, 8.72, 0, 0.45, 0.85, 78.4, TEX_BRICK, 1),
        add_box("Parapet North", 0, 8.72, -38.8, 54.4, 0.85, 0.45, TEX_BRICK, 1),
        add_box("Parapet South", 0, 8.72, 38.8, 54.4, 0.85, 0.45, TEX_BRICK, 1),
    ]

    # 3. Main Block Outer & Inner Walls WITH REAL OPEN DOORWAYS (segmented walls!)
    # West outer wall (X = -26.7, main doorway open Z in [-2.3, +2.3], y in [0.3, 3.3])
    main_walls += [
        add_box("Main West Wall N", -26.7, 0.3, -20.65, 0.6, 8.1, 36.7, TEX_PLASTER, 0),
        add_box("Main West Wall S", -26.7, 0.3, 20.65, 0.6, 8.1, 36.7, TEX_PLASTER, 0),
        add_box("Main West Lintel", -26.7, 3.3, 0, 0.6, 5.1, 4.6, TEX_PLASTER, 0),
        # West inner courtyard wall (X = -13.3, archway open Z in [-2.2, +2.2])
        add_box("Main West Inner N", -13.3, 0.3, -13.6, 0.6, 8.1, 22.8, TEX_PLASTER, 0),
        add_box("Main West Inner S", -13.3, 0.3, 13.6, 0.6, 8.1, 22.8, TEX_PLASTER, 0),
        add_box("Main West Inner Lintel", -13.3, 3.3, 0, 0.6, 5.1, 4.4, TEX_PLASTER, 0),
        # East outer wall (X = +26.7, twin bridge openings at Z = -15 and Z = +15!)
        add_box("Main East Wall N", 26.7, 0.3, -28.0, 0.6, 8.1, 22.0, TEX_PLASTER, 0),
        add_box("Main East Wall Mid", 26.7, 0.3, 0.0, 0.6, 8.1, 26.0, TEX_PLASTER, 0),
        add_box("Main East Wall S", 26.7, 0.3, 28.0, 0.6, 8.1, 22.0, TEX_PLASTER, 0),
        # East inner courtyard wall (X = +13.3, central door open Z in [-2, +2])
        add_box("Main East Inner N", 13.3, 0.3, -13.5, 0.6, 8.1, 23.0, TEX_PLASTER, 0),
        add_box("Main East Inner S", 13.3, 0.3, 13.5, 0.6, 8.1, 23.0, TEX_PLASTER, 0),
        add_box("Main East Inner Lintel", 13.3, 3.2, 0, 0.6, 5.2, 4.0, TEX_PLASTER, 0),
        # North outer & inner walls
        add_box("Main North Outer", 0, 0.3, -38.7, 54, 8.1, 0.6, TEX_PLASTER, 0),
        add_box("Main North Inner W", -7.4, 0.3, -25.3, 11.2, 8.1, 0.6, TEX_PLASTER, 0),
        add_box("Main North Inner E", 7.4, 0.3, -25.3, 11.2, 8.1, 0.6, TEX_PLASTER, 0),
        add_box("Main North Inner Lintel", 0, 3.2, -25.3, 3.6, 5.2, 0.6, TEX_PLASTER, 0),
        # South outer & inner walls
        add_box("Main South Outer", 0, 0.3, 38.7, 54, 8.1, 0.6, TEX_PLASTER, 0),
        add_box("Main South Inner W", -7.4, 0.3, 25.3, 11.2, 8.1, 0.6, TEX_PLASTER, 0),
        add_box("Main South Inner E", 7.4, 0.3, 25.3, 11.2, 8.1, 0.6, TEX_PLASTER, 0),
        add_box("Main South Inner Lintel", 0, 3.2, 25.3, 3.6, 5.2, 0.6, TEX_PLASTER, 0),
        # Horizontal sunshade bands
        add_box("Sunshade West GF", -27.25, 3.55, 0, 0.75, 0.3, 78.2, TEX_TRIM, 0),
        add_box("Sunshade West F1", -27.25, 7.60, 0, 0.75, 0.3, 78.2, TEX_TRIM, 0),
    ]

    # 4. Enterable Interior Partitions (with doorway gaps!) & Staircase
    main_int += [
        add_box("GF Partition WN", -22.2, 0.3, -10, 8.6, 3.9, 0.35, TEX_TRIM, 0),
        add_box("GF Partition WS", -22.2, 0.3, 10, 8.6, 3.9, 0.35, TEX_TRIM, 0),
        add_box("GF Partition EN", 22.2, 0.3, -10, 8.6, 3.9, 0.35, TEX_TRIM, 0),
        add_box("GF Partition ES", 22.2, 0.3, 10, 8.6, 3.9, 0.35, TEX_TRIM, 0),
        add_box("Stair Step 1", -16.5, 0.3, -22, 3.0, 1.0, 2.5, TEX_STAIR, 7),
        add_box("Stair Step 2", -16.5, 0.3, -19.5, 3.0, 2.0, 2.5, TEX_STAIR, 7),
        add_box("Stair Step 3", -16.5, 0.3, -17, 3.0, 3.0, 2.5, TEX_STAIR, 7),
        add_box("Stair Step 4", -16.5, 0.3, -14.5, 3.0, 3.9, 2.5, TEX_STAIR, 7),
    ]

    # 5. West Main Entrance Portico
    main_portico += [
        add_box("Portico Step", -30.7, 0.0, 0, 7.5, 0.32, 14.0, TEX_BRICK, 1),
        add_box("Portico Canopy", -30.5, 4.1, 0, 7.0, 0.60, 12.6, TEX_BRICK, 1),
        add_box("Portico Fascia", -30.5, 4.7, 0, 7.2, 0.45, 13.0, TEX_TRIM, 0),
        add_box("Portico Col 1", -33.4, 0.32, -5.4, 0.75, 3.78, 0.75, TEX_TRIM, 0),
        add_box("Portico Col 2", -33.4, 0.32, -2.0, 0.75, 3.78, 0.75, TEX_TRIM, 0),
        add_box("Portico Col 3", -33.4, 0.32, 2.0, 0.75, 3.78, 0.75, TEX_TRIM, 0),
        add_box("Portico Col 4", -33.4, 0.32, 5.4, 0.75, 3.78, 0.75, TEX_TRIM, 0),
    ]
    # Building Name Signboard mounted above the main West Portico entrance
    sign_faces = {s: {"uv": [0, 0, 512, 96], "texture": TEX_SIGN} for s in ("north", "east", "south", "west", "up", "down")}
    sign_el = {
        "name": "Signboard - Electrical Engineering Dept", "box_uv": False, "rescale": False, "locked": False,
        "light_emission": 0, "render_order": "default", "allow_mirror_modeling": True,
        "from": [-34.25, 4.95, -5.8], "to": [-34.0, 6.75, 5.8],
        "autouv": 0, "color": 4, "origin": [-34.1, 5.85, 0],
        "rotation": [0, 0, 0], "faces": sign_faces, "type": "cube",
        "uuid": str(uuid.uuid4()),
    }
    elements.append(sign_el)
    main_portico.append(sign_el["uuid"])

    # 6. Twin Connecting Bridges (Main Block <-> Extension Block)
    for label, z in (("North", -15.0), ("South", 15.0)):
        bridge_ids += [
            add_box(f"Bridge {label} GF", 32, 0.0, z, 10.0, 0.32, 5.2, TEX_SLAB, 7),
            add_box(f"Bridge {label} F1", 32, 4.2, z, 10.0, 0.32, 5.2, TEX_TRIM, 7),
            add_box(f"Bridge {label} Roof", 32, 8.4, z, 10.0, 0.35, 5.6, TEX_ROOF, 7),
        ]

    # 7. Extension Block (East Courtyard, X in [37, 73], Z in [-23, 23])
    ext_ids += [
        add_box("Ext Slab W", 42.5, 0.0, 0, 11, 0.3, 46, TEX_SLAB, 7),
        add_box("Ext Slab E", 67.5, 0.0, 0, 11, 0.3, 46, TEX_SLAB, 7),
        add_box("Ext Slab N", 55, 0.0, -17.5, 14, 0.3, 11, TEX_SLAB, 7),
        add_box("Ext Slab S", 55, 0.0, 17.5, 14, 0.3, 11, TEX_SLAB, 7),
        add_box("Ext Wall W-Mid", 37.3, 0.3, 0, 0.6, 8.1, 26, TEX_PLASTER, 0),
        add_box("Ext Wall W-N", 37.3, 0.3, -20, 0.6, 8.1, 6, TEX_PLASTER, 0),
        add_box("Ext Wall W-S", 37.3, 0.3, 20, 0.6, 8.1, 6, TEX_PLASTER, 0),
        add_box("Ext Wall E", 72.7, 0.3, 0, 0.6, 8.1, 46, TEX_PLASTER, 0),
        add_box("Ext Wall N", 55, 0.3, -22.7, 36, 8.1, 0.6, TEX_PLASTER, 0),
        add_box("Ext Wall S", 55, 0.3, 22.7, 36, 8.1, 0.6, TEX_PLASTER, 0),
        add_box("Ext Roof W", 42.5, 8.4, 0, 11.4, 0.35, 46.4, TEX_ROOF, 7),
        add_box("Ext Roof E", 67.5, 8.4, 0, 11.4, 0.35, 46.4, TEX_ROOF, 7),
        add_box("Ext Roof N", 55, 8.4, -17.5, 14, 0.35, 11.4, TEX_ROOF, 7),
        add_box("Ext Roof S", 55, 8.4, 17.5, 14, 0.35, 11.4, TEX_ROOF, 7),
    ]

    # 8. Rooftop Solar Panel Arrays
    solar_specs = [
        ("Solar MW-N", -20, -20, 8.5, 18), ("Solar MW-C", -20, 0, 8.5, 18), ("Solar MW-S", -20, 20, 8.5, 18),
        ("Solar ME-N", 20, -20, 8.5, 18), ("Solar ME-C", 20, 0, 8.5, 18), ("Solar ME-S", 20, 20, 8.5, 18),
        ("Solar MN", 0, -32, 22, 8.0), ("Solar MS", 0, 32, 22, 8.0),
        ("Solar Ext E", 67.5, 0, 7.0, 36), ("Solar Ext WN", 42.5, -12, 7.0, 14), ("Solar Ext WS", 42.5, 12, 7.0, 14),
    ]
    for name, sx, sz, sw, sd in solar_specs:
        solar_ids.append(add_box(name, sx, 8.75, sz, sw, 0.16, sd, TEX_SOLAR, 6))

    textures = [
        texture_entry("plaster.png", 16, 16, solid_noise((224, 214, 194), 6, 1), TEX_PLASTER, particle=True),
        texture_entry("brick.png", 32, 32, brick_tex(32), TEX_BRICK),
        texture_entry("trim.png", 16, 16, solid_noise((208, 200, 185), 5, 2), TEX_TRIM),
        texture_entry("slab.png", 16, 16, solid_noise((184, 176, 160), 7, 3), TEX_SLAB),
        texture_entry("roof.png", 16, 16, solid_noise((142, 138, 130), 9, 4), TEX_ROOF),
        texture_entry("solar.png", 32, 32, solar_tex(32), TEX_SOLAR),
        texture_entry("lawn.png", 32, 32, solid_noise((62, 124, 56), 14, 5, 32), TEX_LAWN),
        texture_entry("stair.png", 16, 16, solid_noise((168, 160, 148), 8, 6), TEX_STAIR),
        texture_entry("sign_ee.png", 512, 96, sign_tex("DEPT. OF ELECTRICAL ENGINEERING"), TEX_SIGN),
    ]

    outliner = [
        make_group("Site & Courtyards", site_ids, 3),
        make_group("Main Block", [
            make_group("Slabs", main_slabs, 7),
            make_group("Walls (Open Doorways)", main_walls, 0),
            make_group("Interior & Stairs", main_int, 2),
            make_group("Entrance Portico", main_portico, 1),
            make_group("Roof & Parapets", main_roof, 7),
        ], 4),
        make_group("Connecting Bridges", bridge_ids, 5),
        make_group("Extension Block", ext_ids, 4),
        make_group("Rooftop Solar Panels", solar_ids, 6),
    ]

    doc = {
        "meta": {"format_version": "4.10", "model_format": "free", "box_uv": False},
        "name": "Department of Electrical Engineering — UET Taxila",
        "model_identifier": "uet_electrical_engineering",
        "variable_placeholders": "",
        "variable_placeholder_buttons": [],
        "timeline_setups": [],
        "unhandled_root_fields": {},
        "resolution": {"width": 32, "height": 32},
        "elements": elements,
        "outliner": outliner,
        "textures": textures,
    }
    OUT_BBMODEL.write_text(json.dumps(doc, separators=(",", ":")), encoding="utf-8")
    print(f"Wrote {OUT_BBMODEL.name}: {len(elements)} elements, {len(textures)} textures ({OUT_BBMODEL.stat().st_size/1024:.0f} KB)")

    # Side-by-side preview: Left = Roof + Solar Plan, Right = Ground Floor Enterable Plan
    svg = """<svg width="1100" height="520" viewBox="0 0 1100 520" xmlns="http://www.w3.org/2000/svg">
      <rect width="1100" height="520" fill="#1e242b"/>
      <text x="270" y="34" fill="#f0eee4" font-size="18" font-family="sans-serif" font-weight="bold" text-anchor="middle">ROOF &amp; SOLAR PANELS (TOP VIEW)</text>
      <text x="820" y="34" fill="#f0eee4" font-size="18" font-family="sans-serif" font-weight="bold" text-anchor="middle">GROUND FLOOR (ENTERABLE PLAN)</text>
      <!-- LEFT: ROOF VIEW (origin mapped to 210, 270; scale 4.2 px/m) -->
      <g transform="translate(210,270) scale(4.2)">
        <rect x="-35" y="-43" width="106" height="86" fill="#aba394" rx="1"/>
        <rect x="-41" y="-9" width="14" height="18" fill="#bdb5a6"/>
        <!-- Main block roof -->
        <rect x="-27" y="-39" width="14" height="78" fill="#8d8982" stroke="#994d3a" stroke-width="0.6"/>
        <rect x="13" y="-39" width="14" height="78" fill="#8d8982" stroke="#994d3a" stroke-width="0.6"/>
        <rect x="-13" y="-39" width="26" height="14" fill="#8d8982" stroke="#994d3a" stroke-width="0.6"/>
        <rect x="-13" y="25" width="26" height="14" fill="#8d8982" stroke="#994d3a" stroke-width="0.6"/>
        <!-- Courtyard -->
        <rect x="-13" y="-24" width="26" height="48" fill="#3e7c38"/>
        <rect x="-1.5" y="-24" width="3" height="48" fill="#d0c8b8"/>
        <rect x="-13" y="-1.5" width="26" height="3" fill="#d0c8b8"/>
        <rect x="-8" y="-6" width="6" height="6" fill="#904835"/>
        <!-- Portico -->
        <rect x="-34" y="-6.3" width="7" height="12.6" fill="#994d3a"/>
        <!-- Bridges -->
        <rect x="27" y="-17.8" width="10" height="5.6" fill="#8d8982"/>
        <rect x="27" y="12.2" width="10" height="5.6" fill="#8d8982"/>
        <!-- Extension block roof -->
        <rect x="37" y="-23" width="11" height="46" fill="#8d8982"/>
        <rect x="62" y="-23" width="11" height="46" fill="#8d8982"/>
        <rect x="48" y="-23" width="14" height="11" fill="#8d8982"/>
        <rect x="48" y="12" width="14" height="11" fill="#8d8982"/>
        <rect x="48" y="-12" width="14" height="24" fill="#3e7c38"/>
        <!-- Solar arrays -->
        <rect x="-24.25" y="-29" width="8.5" height="18" fill="#1c2c4e" stroke="#607ea8" stroke-width="0.35"/>
        <rect x="-24.25" y="-9" width="8.5" height="18" fill="#1c2c4e" stroke="#607ea8" stroke-width="0.35"/>
        <rect x="-24.25" y="11" width="8.5" height="18" fill="#1c2c4e" stroke="#607ea8" stroke-width="0.35"/>
        <rect x="15.75" y="-29" width="8.5" height="18" fill="#1c2c4e" stroke="#607ea8" stroke-width="0.35"/>
        <rect x="15.75" y="-9" width="8.5" height="18" fill="#1c2c4e" stroke="#607ea8" stroke-width="0.35"/>
        <rect x="15.75" y="11" width="8.5" height="18" fill="#1c2c4e" stroke="#607ea8" stroke-width="0.35"/>
        <rect x="-11" y="-36" width="22" height="8" fill="#1c2c4e" stroke="#607ea8" stroke-width="0.35"/>
        <rect x="-11" y="28" width="22" height="8" fill="#1c2c4e" stroke="#607ea8" stroke-width="0.35"/>
        <rect x="64" y="-18" width="7" height="36" fill="#1c2c4e" stroke="#607ea8" stroke-width="0.35"/>
        <rect x="39" y="-19" width="7" height="14" fill="#1c2c4e" stroke="#607ea8" stroke-width="0.35"/>
        <rect x="39" y="5" width="7" height="14" fill="#1c2c4e" stroke="#607ea8" stroke-width="0.35"/>
      </g>
      <!-- RIGHT: ENTERABLE GROUND FLOOR PLAN -->
      <g transform="translate(760,270) scale(4.2)">
        <rect x="-35" y="-43" width="106" height="86" fill="#2c333c" rx="1"/>
        <rect x="-27" y="-39" width="14" height="78" fill="#dcd4c6"/>
        <rect x="13" y="-39" width="14" height="78" fill="#dcd4c6"/>
        <rect x="-13" y="-39" width="26" height="14" fill="#dcd4c6"/>
        <rect x="-13" y="25" width="26" height="14" fill="#dcd4c6"/>
        <rect x="-13" y="-24" width="26" height="48" fill="#3e7c38"/>
        <rect x="27" y="-17.6" width="10" height="5.2" fill="#c7bfb0"/>
        <rect x="27" y="12.4" width="10" height="5.2" fill="#c7bfb0"/>
        <rect x="37" y="-23" width="11" height="46" fill="#dcd4c6"/>
        <rect x="62" y="-23" width="11" height="46" fill="#dcd4c6"/>
        <rect x="48" y="-23" width="14" height="11" fill="#dcd4c6"/>
        <rect x="48" y="12" width="14" height="11" fill="#dcd4c6"/>
        <rect x="48" y="-12" width="14" height="24" fill="#3e7c38"/>
        <!-- Walls (dark brown) showing doorway gaps! -->
        <g stroke="#4a3728" stroke-width="0.8">
          <line x1="-26.7" y1="-39" x2="-26.7" y2="-2.3"/>
          <line x1="-26.7" y1="2.3" x2="-26.7" y2="39"/>
          <line x1="-13.3" y1="-25" x2="-13.3" y2="-2.2"/>
          <line x1="-13.3" y1="2.2" x2="-13.3" y2="25"/>
          <line x1="26.7" y1="-39" x2="26.7" y2="-17"/>
          <line x1="26.7" y1="-13" x2="26.7" y2="13"/>
          <line x1="26.7" y1="17" x2="26.7" y2="39"/>
          <line x1="13.3" y1="-25" x2="13.3" y2="-2"/>
          <line x1="13.3" y1="2" x2="13.3" y2="25"/>
          <line x1="-27" y1="-38.7" x2="27" y2="-38.7"/>
          <line x1="-27" y1="38.7" x2="27" y2="38.7"/>
          <line x1="-13" y1="-25.3" x2="-1.8" y2="-25.3"/>
          <line x1="1.8" y1="-25.3" x2="13" y2="-25.3"/>
          <line x1="-13" y1="25.3" x2="-1.8" y2="25.3"/>
          <line x1="1.8" y1="25.3" x2="13" y2="25.3"/>
          <!-- Partitions -->
          <line x1="-26.5" y1="-10" x2="-17.9" y2="-10"/>
          <line x1="-26.5" y1="10" x2="-17.9" y2="10"/>
          <line x1="17.9" y1="-10" x2="26.5" y2="-10"/>
          <line x1="17.9" y1="10" x2="26.5" y2="10"/>
        </g>
        <!-- Stairs -->
        <rect x="-18" y="-23.2" width="3" height="10" fill="#a8a094" stroke="#333" stroke-width="0.25"/>
        <!-- Open doorway indicators (cyan arrows) -->
        <rect x="-28.2" y="-2.3" width="3" height="4.6" fill="#00e5ff" opacity="0.55"/>
        <rect x="-14.5" y="-2.2" width="2.5" height="4.4" fill="#00e5ff" opacity="0.55"/>
        <rect x="26" y="-17" width="11" height="4" fill="#00e5ff" opacity="0.35"/>
        <rect x="26" y="13" width="11" height="4" fill="#00e5ff" opacity="0.35"/>
        <text x="-20" y="-27" fill="#333" font-size="2.3" text-anchor="middle" font-family="sans-serif">LABS</text>
        <text x="-20" y="2" fill="#333" font-size="2.3" text-anchor="middle" font-family="sans-serif">LOBBY</text>
        <text x="-20" y="27" fill="#333" font-size="2.3" text-anchor="middle" font-family="sans-serif">BEE LAB</text>
        <text x="0" y="-32" fill="#333" font-size="2.3" text-anchor="middle" font-family="sans-serif">MACHINES / HV</text>
        <text x="0" y="33" fill="#333" font-size="2.3" text-anchor="middle" font-family="sans-serif">LECTURE HALLS</text>
        <text x="0" y="0" fill="#fff" font-size="2.4" text-anchor="middle" font-family="sans-serif">COURTYARD</text>
        <text x="20" y="0" fill="#333" font-size="2.3" text-anchor="middle" font-family="sans-serif">ELEC.</text>
        <text x="55" y="0" fill="#fff" font-size="2.1" text-anchor="middle" font-family="sans-serif">EXT.</text>
      </g>
    </svg>"""
    svg_path = Path("/tmp/ee_preview.svg")
    svg_path.write_text(svg, encoding="utf-8")
    subprocess.run(["rsvg-convert", str(svg_path), "-o", str(OUT_PREVIEW)], check=True)
    print(f"Wrote {OUT_PREVIEW.name} ({OUT_PREVIEW.stat().st_size/1024:.0f} KB)")


if __name__ == "__main__":
    main()
