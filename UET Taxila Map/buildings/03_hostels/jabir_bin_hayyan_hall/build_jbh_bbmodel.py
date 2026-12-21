#!/usr/bin/env python3
"""
Build jabir_bin_hayyan_hall.bbmodel (enterable 3-story L-shaped boys hostel)
and preview.png for Jabir Bin Hayyan Hall (JBH Hall), UET Taxila.

Includes textured entrance signboard "JABIR BIN HAYYAN HALL" mounted above the
main south doorway. Units: 1 model unit = 1 meter, ground at y = 0.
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
OUT_BBMODEL = OUT_DIR / "jabir_bin_hayyan_hall.bbmodel"
OUT_PREVIEW = OUT_DIR / "preview.png"

TEX_PLASTER, TEX_BRICK, TEX_TRIM, TEX_SLAB, TEX_ROOF, TEX_LAWN, TEX_STAIR, TEX_SIGN = range(8)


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
    return make_png(size, size, [
        (max(0, min(255, rgb[0] + rng.randint(-spread, spread))),
         max(0, min(255, rgb[1] + rng.randint(-spread, spread))),
         max(0, min(255, rgb[2] + rng.randint(-spread, spread))), 255)
        for _ in range(size * size)
    ])


def brick_tex(size=32):
    rng = random.Random(19)
    px = []
    for y in range(size):
        off = 8 if (y // 8) % 2 else 0
        for x in range(size):
            if y % 8 == 0 or (x + off) % 16 == 0:
                px.append((196, 186, 172, 255))
            else:
                n = rng.randint(-12, 12)
                px.append((max(0, min(255, 158 + n)), max(0, min(255, 78 + n)), max(0, min(255, 58 + n)), 255))
    return make_png(size, size, px)


def sign_tex(text: str, w: int = 512, h: int = 96, bg: str = "#16442b", border: str = "#e0c068", fg: str = "#ffffff") -> bytes:
    """Render a crisp building nameplate signboard PNG via SVG -> rsvg-convert."""
    svg_path = OUT_DIR / ".tmp_sign.svg"
    png_path = OUT_DIR / ".tmp_sign.png"
    svg = (
        f'<svg width="{w}" height="{h}" xmlns="http://www.w3.org/2000/svg">'
        f'<rect width="{w}" height="{h}" fill="{bg}"/>'
        f'<rect x="4" y="4" width="{w-8}" height="{h-8}" fill="none" stroke="{border}" stroke-width="5"/>'
        f'<text x="{w/2}" y="{h/2+10}" fill="{fg}" font-size="30" font-weight="bold" '
        f'font-family="sans-serif" text-anchor="middle">{text}</text></svg>'
    )
    svg_path.write_text(svg, encoding="utf-8")
    subprocess.run(["rsvg-convert", str(svg_path), "-o", str(png_path)], check=True)
    data = png_path.read_bytes()
    svg_path.unlink(missing_ok=True)
    png_path.unlink(missing_ok=True)
    return data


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


def add_box(name, cx, cy_min, cz, sx, sy, sz, tex, color=0):
    uv_sz = 32 if tex in (TEX_BRICK, TEX_LAWN) else 16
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
    site_ids, slab_ids, wall_ids, int_ids, portico_ids, roof_ids = ([] for _ in range(6))

    # Note on Blockbench Z: North is -Z, South is +Z.
    # NS Wing: X in [-9, 9], Z in [-28, 28] (length 56m, width 18m)
    # EW Wing: X in [9, 59], Z in [10, 28] (length 50m, depth 18m)

    # 1. Site & Lawn
    site_ids += [
        add_box("Site Pad", 24, -0.3, 4, 82, 0.3, 68, TEX_SLAB, 0),
        add_box("North-East Lawn", 35, 0, -10, 48, 0.14, 36, TEX_LAWN, 3),
    ]

    # 2. Floor Slabs (GF y=0, F1 y=3.6, F2 y=7.2, Roof y=10.8)
    for label, y0, tex in (("GF", 0.0, TEX_SLAB), ("F1", 3.6, TEX_TRIM), ("F2", 7.2, TEX_TRIM)):
        slab_ids += [
            add_box(f"NS Wing {label}", 0, y0, 0, 18, 0.30, 56, tex, 7),
            add_box(f"EW Wing {label}", 34, y0, 19, 50, 0.30, 18, tex, 7),
        ]

    roof_ids += [
        add_box("NS Wing Roof", 0, 10.8, 0, 18.6, 0.35, 56.6, TEX_ROOF, 7),
        add_box("EW Wing Roof", 34, 10.8, 19, 50.6, 0.35, 18.6, TEX_ROOF, 7),
        add_box("Parapet NS-W", -8.9, 11.15, 0, 0.45, 0.85, 56.6, TEX_BRICK, 1),
        add_box("Parapet NS-N", 0, 11.15, -27.9, 18.6, 0.85, 0.45, TEX_BRICK, 1),
        add_box("Parapet EW-S", 25, 11.15, 27.9, 68.6, 0.85, 0.45, TEX_BRICK, 1),
        add_box("Parapet EW-E", 58.9, 11.15, 19, 0.45, 0.85, 18.6, TEX_BRICK, 1),
        add_box("Stair Bulkhead", 0, 11.15, 14, 6.5, 3.0, 6.5, TEX_BRICK, 1),
        add_box("Overhead Water Tank", 0, 11.15, -18, 5.5, 3.2, 5.5, TEX_STAIR, 7),
    ]

    # 3. Exterior Walls (real open main doorway at X in [-2.2, 2.2], Z = +27.7!)
    wall_ids += [
        add_box("NS Wall West", -8.7, 0.3, 0, 0.6, 10.5, 56, TEX_PLASTER, 0),
        add_box("NS Wall North", 0, 0.3, -27.7, 18, 10.5, 0.6, TEX_PLASTER, 0),
        add_box("NS Wall East", 8.7, 0.3, -9, 0.6, 10.5, 38, TEX_PLASTER, 0),
        add_box("EW Wall North", 34, 0.3, 10.3, 50, 10.5, 0.6, TEX_PLASTER, 0),
        add_box("EW Wall East", 58.7, 0.3, 19, 0.6, 10.5, 18, TEX_PLASTER, 0),
        # South facade split around main entrance doorway (X in [-2.2, +2.2])
        add_box("South Wall W", -5.6, 0.3, 27.7, 6.8, 10.5, 0.6, TEX_PLASTER, 0),
        add_box("South Wall E", 30.6, 0.3, 27.7, 56.8, 10.5, 0.6, TEX_PLASTER, 0),
        add_box("South Door Lintel", 0, 3.3, 27.7, 4.4, 7.5, 0.6, TEX_PLASTER, 0),
        # Balcony/sunshade bands for authentic 3-story hostel facade
        add_box("Balcony Ledge S-F1", 25, 3.55, 28.4, 68, 0.25, 0.9, TEX_TRIM, 0),
        add_box("Balcony Ledge S-F2", 25, 7.15, 28.4, 68, 0.25, 0.9, TEX_TRIM, 0),
        add_box("Balcony Ledge W-F1", -9.4, 3.55, 0, 0.9, 0.25, 56, TEX_TRIM, 0),
        add_box("Balcony Ledge W-F2", -9.4, 7.15, 0, 0.9, 0.25, 56, TEX_TRIM, 0),
    ]

    # 4. Enterable Interior Partitions (Lobby, Warden Office, Mess Hall, Common Room, Student Rooms) & Stairs
    int_ids += [
        # Ground floor room dividers with corridor gaps
        add_box("GF NS Corridor Wall", -1.5, 0.3, -6, 0.35, 3.3, 28, TEX_TRIM, 0),
        add_box("GF EW Mess Divider", 26, 0.3, 19, 0.35, 3.3, 12, TEX_TRIM, 0),
        add_box("GF Common Room Wall", 12, 0.3, 16, 0.35, 3.3, 10, TEX_TRIM, 0),
        # Stepped stair core (ground -> first floor)
        add_box("Stair Step 1", 4.0, 0.3, 13.0, 3.0, 0.9, 2.2, TEX_STAIR, 7),
        add_box("Stair Step 2", 4.0, 0.3, 15.2, 3.0, 1.8, 2.2, TEX_STAIR, 7),
        add_box("Stair Step 3", 4.0, 0.3, 17.4, 3.0, 2.7, 2.2, TEX_STAIR, 7),
        add_box("Stair Step 4", 4.0, 0.3, 19.6, 3.0, 3.3, 2.2, TEX_STAIR, 7),
    ]

    # 5. Main Entrance Porch & Textured Signboard ("JABIR BIN HAYYAN HALL")
    portico_ids += [
        add_box("Entrance Step", 0, 0.0, 30.2, 10.0, 0.32, 4.5, TEX_BRICK, 1),
        add_box("Entrance Canopy", 0, 3.6, 30.3, 10.4, 0.50, 4.8, TEX_BRICK, 1),
        add_box("Porch Col L", -4.2, 0.32, 32.0, 0.65, 3.28, 0.65, TEX_TRIM, 0),
        add_box("Porch Col R", 4.2, 0.32, 32.0, 0.65, 3.28, 0.65, TEX_TRIM, 0),
    ]
    sign_faces = {s: {"uv": [0, 0, 512, 96], "texture": TEX_SIGN} for s in ("north", "east", "south", "west", "up", "down")}
    sign_el = {
        "name": "Signboard - Jabir Bin Hayyan Hall", "box_uv": False, "rescale": False, "locked": False,
        "light_emission": 0, "render_order": "default", "allow_mirror_modeling": True,
        "from": [-4.9, 4.15, 32.45], "to": [4.9, 5.70, 32.70],
        "autouv": 0, "color": 4, "origin": [0, 4.9, 32.55],
        "rotation": [0, 0, 0], "faces": sign_faces, "type": "cube",
        "uuid": str(uuid.uuid4()),
    }
    elements.append(sign_el)
    portico_ids.append(sign_el["uuid"])

    textures = [
        texture_entry("plaster.png", 16, 16, solid_noise((224, 214, 194), 6, 1), TEX_PLASTER, particle=True),
        texture_entry("brick.png", 32, 32, brick_tex(32), TEX_BRICK),
        texture_entry("trim.png", 16, 16, solid_noise((208, 200, 185), 5, 2), TEX_TRIM),
        texture_entry("slab.png", 16, 16, solid_noise((184, 176, 160), 7, 3), TEX_SLAB),
        texture_entry("roof.png", 16, 16, solid_noise((142, 138, 130), 9, 4), TEX_ROOF),
        texture_entry("lawn.png", 32, 32, solid_noise((62, 124, 56), 14, 5, 32), TEX_LAWN),
        texture_entry("stair.png", 16, 16, solid_noise((168, 160, 148), 8, 6), TEX_STAIR),
        texture_entry("sign_jbh.png", 512, 96, sign_tex("JABIR BIN HAYYAN HALL"), TEX_SIGN),
    ]

    outliner = [
        make_group("Site & Lawn", site_ids, 3),
        make_group("Floor Slabs (3 Stories)", slab_ids, 7),
        make_group("Walls (Open Entrance)", wall_ids, 0),
        make_group("Interior & Stairs", int_ids, 2),
        make_group("Entrance & Signboard", portico_ids, 1),
        make_group("Roof, Tank & Parapets", roof_ids, 7),
    ]

    doc = {
        "meta": {"format_version": "4.10", "model_format": "free", "box_uv": False},
        "name": "Jabir Bin Hayyan Hall — UET Taxila",
        "model_identifier": "uet_jabir_bin_hayyan_hall",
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

    svg = """<svg width="1060" height="520" viewBox="0 0 1060 520" xmlns="http://www.w3.org/2000/svg">
      <rect width="1060" height="520" fill="#1e242b"/>
      <text x="260" y="34" fill="#f0eee4" font-size="18" font-family="sans-serif" font-weight="bold" text-anchor="middle">ROOF &amp; MASSING (TOP VIEW)</text>
      <text x="790" y="34" fill="#f0eee4" font-size="18" font-family="sans-serif" font-weight="bold" text-anchor="middle">GROUND FLOOR (ENTERABLE PLAN)</text>
      <g transform="translate(150,255) scale(4.6)">
        <rect x="-17" y="-30" width="82" height="68" fill="#aba394" rx="1"/>
        <rect x="11" y="-28" width="48" height="36" fill="#3e7c38"/>
        <rect x="-9.3" y="-28.3" width="18.6" height="56.6" fill="#8d8982" stroke="#994d3a" stroke-width="0.6"/>
        <rect x="8.7" y="9.7" width="50.6" height="18.6" fill="#8d8982" stroke="#994d3a" stroke-width="0.6"/>
        <rect x="-3.25" y="10.75" width="6.5" height="6.5" fill="#994d3a"/>
        <rect x="-2.75" y="-20.75" width="5.5" height="5.5" fill="#a8a094"/>
        <rect x="-5.2" y="28" width="10.4" height="4.8" fill="#994d3a"/>
        <rect x="-4.9" y="32.45" width="9.8" height="1.5" fill="#16442b" stroke="#e0c068" stroke-width="0.2"/>
        <text x="0" y="33.55" fill="#fff" font-size="0.85" text-anchor="middle" font-family="sans-serif" font-weight="bold">JABIR BIN HAYYAN HALL</text>
      </g>
      <g transform="translate(680,255) scale(4.6)">
        <rect x="-17" y="-30" width="82" height="68" fill="#2c333c" rx="1"/>
        <rect x="-9" y="-28" width="18" height="56" fill="#dcd4c6"/>
        <rect x="9" y="10" width="50" height="18" fill="#dcd4c6"/>
        <g stroke="#4a3728" stroke-width="0.8">
          <line x1="-8.7" y1="-28" x2="-8.7" y2="28"/>
          <line x1="-9" y1="-27.7" x2="9" y2="-27.7"/>
          <line x1="8.7" y1="-28" x2="8.7" y2="10"/>
          <line x1="8.7" y1="10.3" x2="59" y2="10.3"/>
          <line x1="58.7" y1="10" x2="58.7" y2="28"/>
          <line x1="-9" y1="27.7" x2="-2.2" y2="27.7"/>
          <line x1="2.2" y1="27.7" x2="59" y2="27.7"/>
          <line x1="-1.5" y1="-20" x2="-1.5" y2="8"/>
          <line x1="26" y1="13" x2="26" y2="25"/>
          <line x1="12" y1="11" x2="12" y2="21"/>
        </g>
        <rect x="2.5" y="11.9" width="3" height="8.8" fill="#a8a094" stroke="#333" stroke-width="0.25"/>
        <rect x="-2.2" y="26.5" width="4.4" height="2.8" fill="#00e5ff" opacity="0.55"/>
        <text x="-5" y="-6" fill="#333" font-size="2.3" text-anchor="middle" font-family="sans-serif">ROOMS</text>
        <text x="3.5" y="-6" fill="#333" font-size="2.3" text-anchor="middle" font-family="sans-serif">CORR.</text>
        <text x="0" y="22" fill="#333" font-size="2.3" text-anchor="middle" font-family="sans-serif">LOBBY</text>
        <text x="19" y="19" fill="#333" font-size="2.2" text-anchor="middle" font-family="sans-serif">COMMON</text>
        <text x="42" y="19" fill="#333" font-size="2.4" text-anchor="middle" font-family="sans-serif">MESS HALL</text>
        <rect x="-5.5" y="30" width="11" height="2.6" fill="#16442b" stroke="#e0c068" stroke-width="0.2"/>
        <text x="0" y="31.7" fill="#fff" font-size="0.9" text-anchor="middle" font-family="sans-serif" font-weight="bold">JABIR BIN HAYYAN HALL</text>
      </g>
    </svg>"""
    svg_path = Path("/tmp/jbh_preview.svg")
    svg_path.write_text(svg, encoding="utf-8")
    subprocess.run(["rsvg-convert", str(svg_path), "-o", str(OUT_PREVIEW)], check=True)
    print(f"Wrote {OUT_PREVIEW.name} ({OUT_PREVIEW.stat().st_size/1024:.0f} KB)")


if __name__ == "__main__":
    main()
