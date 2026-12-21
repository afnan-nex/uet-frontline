#!/usr/bin/env python3
"""
Build computer_engineering.bbmodel (enterable 2-story CPED block) and preview.png
for Department of Computer Engineering, UET Taxila.

Includes crisp textured signboard "DEPT. OF COMPUTER ENGINEERING" mounted above
the main south entrance doorway. Units: 1 model unit = 1 meter, ground at y = 0.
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
OUT_BBMODEL = OUT_DIR / "computer_engineering.bbmodel"
OUT_PREVIEW = OUT_DIR / "preview.png"

TEX_PLASTER, TEX_BRICK, TEX_TRIM, TEX_SLAB, TEX_ROOF, TEX_SOLAR, TEX_STAIR, TEX_SIGN = range(8)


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
    rng = random.Random(31)
    px = []
    for y in range(size):
        off = 8 if (y // 8) % 2 else 0
        for x in range(size):
            if y % 8 == 0 or (x + off) % 16 == 0:
                px.append((196, 186, 172, 255))
            else:
                n = rng.randint(-12, 12)
                px.append((max(0, min(255, 146 + n)), max(0, min(255, 66 + n)), max(0, min(255, 52 + n)), 255))
    return make_png(size, size, px)


def solar_tex(size=32):
    return make_png(size, size, [
        (170, 182, 200, 255) if (x % 8 == 0 or y % 8 == 0) else (28, 44, 78, 255)
        for y in range(size) for x in range(size)
    ])


def sign_tex(text: str, w: int = 512, h: int = 96, bg: str = "#5b1c22", border: str = "#e2c16b", fg: str = "#ffffff") -> bytes:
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
    uv_sz = 32 if tex in (TEX_BRICK, TEX_SOLAR) else 16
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
    site_ids, slab_ids, wall_ids, int_ids, portico_ids, roof_ids, solar_ids = ([] for _ in range(7))

    # 1. Site & Approach Plaza
    site_ids += [
        add_box("Site Pad", 0, -0.3, 0, 64, 0.3, 46, TEX_SLAB, 0),
        add_box("Approach Plaza", 0, -0.3, 20, 16, 0.36, 8, TEX_TRIM, 0),
    ]

    # 2. Floor Slabs (GF y=0, F1 y=4.0, Roof y=8.0)
    slab_ids += [
        add_box("GF Slab", 0, 0.0, 0, 52, 0.30, 34, TEX_SLAB, 7),
        add_box("F1 Slab", 0, 4.0, 0, 52, 0.30, 34, TEX_TRIM, 7),
    ]

    roof_ids += [
        add_box("Roof Slab", 0, 8.0, 0, 52.6, 0.35, 34.6, TEX_ROOF, 7),
        add_box("Parapet N", 0, 8.35, -17.1, 52.6, 0.8, 0.45, TEX_BRICK, 1),
        add_box("Parapet S", 0, 8.35, 17.1, 52.6, 0.8, 0.45, TEX_BRICK, 1),
        add_box("Parapet W", -26.1, 8.35, 0, 0.45, 0.8, 34.6, TEX_BRICK, 1),
        add_box("Parapet E", 26.1, 8.35, 0, 0.45, 0.8, 34.6, TEX_BRICK, 1),
    ]

    # 3. Outer Walls (real open south entrance doorway X in [-2.2, 2.2])
    wall_ids += [
        add_box("North Wall", 0, 0.3, -16.7, 52, 7.7, 0.6, TEX_PLASTER, 0),
        add_box("West Wall", -25.7, 0.3, 0, 0.6, 7.7, 34, TEX_PLASTER, 0),
        add_box("East Wall", 25.7, 0.3, 0, 0.6, 7.7, 34, TEX_PLASTER, 0),
        add_box("South Wall W", -14.1, 0.3, 16.7, 23.8, 7.7, 0.6, TEX_PLASTER, 0),
        add_box("South Wall E", 14.1, 0.3, 16.7, 23.8, 7.7, 0.6, TEX_PLASTER, 0),
        add_box("South Door Lintel", 0, 3.2, 16.7, 4.4, 4.8, 0.6, TEX_PLASTER, 0),
        add_box("Sunshade S-GF", 0, 3.55, 17.25, 52.2, 0.25, 0.7, TEX_TRIM, 0),
        add_box("Sunshade S-F1", 0, 7.55, 17.25, 52.2, 0.25, 0.7, TEX_TRIM, 0),
    ]

    # 4. Enterable Interior Partitions (Lobby, Computing Labs, DCN/ES Labs, Exam Hall, Stairs)
    int_ids += [
        add_box("GF Corridor Wall N-W", -15.5, 0.3, -3.5, 20.0, 3.7, 0.35, TEX_TRIM, 0),
        add_box("GF Corridor Wall N-E", 15.5, 0.3, -3.5, 20.0, 3.7, 0.35, TEX_TRIM, 0),
        add_box("GF West Lab Divider", -12.0, 0.3, 8.5, 0.35, 3.7, 13.0, TEX_TRIM, 0),
        add_box("GF East Lab Divider", 12.0, 0.3, 8.5, 0.35, 3.7, 13.0, TEX_TRIM, 0),
        # Central staircase (ground -> first floor)
        add_box("Stair Step 1", -6.0, 0.3, -11.5, 3.2, 1.0, 2.2, TEX_STAIR, 7),
        add_box("Stair Step 2", -6.0, 0.3, -9.3, 3.2, 2.0, 2.2, TEX_STAIR, 7),
        add_box("Stair Step 3", -6.0, 0.3, -7.1, 3.2, 3.0, 2.2, TEX_STAIR, 7),
        add_box("Stair Step 4", -6.0, 0.3, -4.9, 3.2, 3.7, 2.2, TEX_STAIR, 7),
    ]

    # 5. South Main Entrance Portico & Textured Signboard
    portico_ids += [
        add_box("Entrance Step", 0, 0.0, 19.7, 13.0, 0.32, 5.5, TEX_BRICK, 1),
        add_box("Entrance Canopy", 0, 3.85, 19.8, 13.4, 0.55, 5.8, TEX_BRICK, 1),
        add_box("Porch Col W", -5.4, 0.32, 21.8, 0.65, 3.53, 0.65, TEX_TRIM, 0),
        add_box("Porch Col E", 5.4, 0.32, 21.8, 0.65, 3.53, 0.65, TEX_TRIM, 0),
    ]
    sign_faces = {s: {"uv": [0, 0, 512, 96], "texture": TEX_SIGN} for s in ("north", "east", "south", "west", "up", "down")}
    sign_el = {
        "name": "Signboard - Dept of Computer Engineering", "box_uv": False, "rescale": False, "locked": False,
        "light_emission": 0, "render_order": "default", "allow_mirror_modeling": True,
        "from": [-5.8, 4.45, 22.45], "to": [5.8, 6.10, 22.70],
        "autouv": 0, "color": 4, "origin": [0, 5.25, 22.55],
        "rotation": [0, 0, 0], "faces": sign_faces, "type": "cube",
        "uuid": str(uuid.uuid4()),
    }
    elements.append(sign_el)
    portico_ids.append(sign_el["uuid"])

    # 6. Rooftop Solar Arrays
    solar_ids += [
        add_box("Solar Array W", -13, 8.35, -2, 18, 0.16, 12, TEX_SOLAR, 6),
        add_box("Solar Array E", 13, 8.35, -2, 18, 0.16, 12, TEX_SOLAR, 6),
    ]

    textures = [
        texture_entry("plaster.png", 16, 16, solid_noise((224, 214, 194), 6, 1), TEX_PLASTER, particle=True),
        texture_entry("brick.png", 32, 32, brick_tex(32), TEX_BRICK),
        texture_entry("trim.png", 16, 16, solid_noise((208, 200, 185), 5, 2), TEX_TRIM),
        texture_entry("slab.png", 16, 16, solid_noise((184, 176, 160), 7, 3), TEX_SLAB),
        texture_entry("roof.png", 16, 16, solid_noise((142, 138, 130), 9, 4), TEX_ROOF),
        texture_entry("solar.png", 32, 32, solar_tex(32), TEX_SOLAR),
        texture_entry("stair.png", 16, 16, solid_noise((168, 160, 148), 8, 6), TEX_STAIR),
        texture_entry("sign_cped.png", 512, 96, sign_tex("DEPT. OF COMPUTER ENGINEERING"), TEX_SIGN),
    ]

    outliner = [
        make_group("Site & Plaza", site_ids, 3),
        make_group("Floor Slabs (2 Stories)", slab_ids, 7),
        make_group("Walls (Open Entrance)", wall_ids, 0),
        make_group("Interior & Stairs", int_ids, 2),
        make_group("Entrance & Signboard", portico_ids, 1),
        make_group("Roof & Parapets", roof_ids, 7),
        make_group("Rooftop Solar Panels", solar_ids, 6),
    ]

    doc = {
        "meta": {"format_version": "4.10", "model_format": "free", "box_uv": False},
        "name": "Department of Computer Engineering — UET Taxila",
        "model_identifier": "uet_computer_engineering",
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

    svg = """<svg width="1060" height="460" viewBox="0 0 1060 460" xmlns="http://www.w3.org/2000/svg">
      <rect width="1060" height="460" fill="#1e242b"/>
      <text x="265" y="34" fill="#f0eee4" font-size="18" font-family="sans-serif" font-weight="bold" text-anchor="middle">ROOF &amp; SOLAR PANELS (TOP VIEW)</text>
      <text x="795" y="34" fill="#f0eee4" font-size="18" font-family="sans-serif" font-weight="bold" text-anchor="middle">GROUND FLOOR (ENTERABLE PLAN)</text>
      <g transform="translate(265,245) scale(6.4)">
        <rect x="-32" y="-23" width="64" height="46" fill="#aba394" rx="1"/>
        <rect x="-26.3" y="-17.3" width="52.6" height="34.6" fill="#8d8982" stroke="#924234" stroke-width="0.6"/>
        <rect x="-22" y="-8" width="18" height="12" fill="#1c2c4e" stroke="#607ea8" stroke-width="0.35"/>
        <rect x="4" y="-8" width="18" height="12" fill="#1c2c4e" stroke="#607ea8" stroke-width="0.35"/>
        <rect x="-6.7" y="17.1" width="13.4" height="5.8" fill="#924234"/>
        <rect x="-5.8" y="22.1" width="11.6" height="1.6" fill="#5b1c22" stroke="#e2c16b" stroke-width="0.2"/>
        <text x="0" y="23.2" fill="#fff" font-size="0.68" text-anchor="middle" font-family="sans-serif" font-weight="bold">DEPT. OF COMPUTER ENGINEERING</text>
      </g>
      <g transform="translate(795,245) scale(6.4)">
        <rect x="-32" y="-23" width="64" height="46" fill="#2c333c" rx="1"/>
        <rect x="-26" y="-17" width="52" height="34" fill="#dcd4c6"/>
        <g stroke="#4a3728" stroke-width="0.7">
          <line x1="-26" y1="-16.7" x2="26" y2="-16.7"/>
          <line x1="-25.7" y1="-17" x2="-25.7" y2="17"/>
          <line x1="25.7" y1="-17" x2="25.7" y2="17"/>
          <line x1="-26" y1="16.7" x2="-2.2" y2="16.7"/>
          <line x1="2.2" y1="16.7" x2="26" y2="16.7"/>
          <line x1="-25.5" y1="-3.5" x2="-5.5" y2="-3.5"/>
          <line x1="5.5" y1="-3.5" x2="25.5" y2="-3.5"/>
          <line x1="-12" y1="2" x2="-12" y2="15"/>
          <line x1="12" y1="2" x2="12" y2="15"/>
        </g>
        <rect x="-7.6" y="-12.6" width="3.2" height="8.8" fill="#a8a094" stroke="#333" stroke-width="0.2"/>
        <rect x="-2.2" y="15.6" width="4.4" height="2.4" fill="#00e5ff" opacity="0.55"/>
        <text x="0" y="-10" fill="#333" font-size="2.2" text-anchor="middle" font-family="sans-serif">EXAM HALL / CLASSROOMS</text>
        <text x="-19" y="8" fill="#333" font-size="2.0" text-anchor="middle" font-family="sans-serif">CL / DS LABS</text>
        <text x="0" y="9" fill="#333" font-size="2.2" text-anchor="middle" font-family="sans-serif">LOBBY</text>
        <text x="19" y="8" fill="#333" font-size="2.0" text-anchor="middle" font-family="sans-serif">ES / DCN LABS</text>
        <rect x="-6.2" y="19.5" width="12.4" height="2.3" fill="#5b1c22" stroke="#e2c16b" stroke-width="0.2"/>
        <text x="0" y="21.0" fill="#fff" font-size="0.7" text-anchor="middle" font-family="sans-serif" font-weight="bold">DEPT. OF COMPUTER ENGINEERING</text>
      </g>
    </svg>"""
    svg_path = Path("/tmp/cped_preview.svg")
    svg_path.write_text(svg, encoding="utf-8")
    subprocess.run(["rsvg-convert", str(svg_path), "-o", str(OUT_PREVIEW)], check=True)
    print(f"Wrote {OUT_PREVIEW.name} ({OUT_PREVIEW.stat().st_size/1024:.0f} KB)")


if __name__ == "__main__":
    main()
