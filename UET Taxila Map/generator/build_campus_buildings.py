#!/usr/bin/env python3
"""
Batch builder for UET Taxila open-world campus buildings (Sculta + Blockbench + Nameplate Signs + Previews).

Every generated building includes:
  - <slug>.sculta     : Parametric Sculta script (units("meters")) ready for `npx -y sculta-3d`
  - <slug>.bbmodel    : Enterable Blockbench Free-format model (real open doorway, floor slabs, partitions, stairs)
  - preview.png       : Top-down roof + ground floor enterable plan preview
  - research.md       : Architecture, dimensions, satellite notes, interior layout, and photo refs
  - Visible textured signboard mounted above the main entrance doorway!
"""

import base64
import json
import math
import random
import struct
import subprocess
import uuid
import zlib
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent / "buildings"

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
    return make_png(size, size, [
        (max(0, min(255, rgb[0] + rng.randint(-spread, spread))),
         max(0, min(255, rgb[1] + rng.randint(-spread, spread))),
         max(0, min(255, rgb[2] + rng.randint(-spread, spread))), 255)
        for _ in range(size * size)
    ])


def brick_tex(rgb=(156, 76, 56), size=32):
    rng = random.Random(7)
    px = []
    for y in range(size):
        off = 8 if (y // 8) % 2 else 0
        for x in range(size):
            if y % 8 == 0 or (x + off) % 16 == 0:
                px.append((196, 186, 172, 255))
            else:
                n = rng.randint(-12, 12)
                px.append((max(0, min(255, rgb[0] + n)), max(0, min(255, rgb[1] + n)), max(0, min(255, rgb[2] + n)), 255))
    return make_png(size, size, px)


def solar_tex(size=32):
    return make_png(size, size, [
        (170, 182, 200, 255) if (x % 8 == 0 or y % 8 == 0) else (28, 44, 78, 255)
        for y in range(size) for x in range(size)
    ])


def sign_tex(text: str, bg: str, border: str = "#e2c16b", fg: str = "#ffffff", out_dir: Path = BASE) -> bytes:
    w, h = 512, 96
    fsize = 22 if len(text) > 26 else 26 if len(text) > 20 else 30
    svg_p = out_dir / ".tmp_sign.svg"
    png_p = out_dir / ".tmp_sign.png"
    safe = text.replace("&", "&amp;")
    svg = (
        f'<svg width="{w}" height="{h}" xmlns="http://www.w3.org/2000/svg">'
        f'<rect width="{w}" height="{h}" fill="{bg}"/>'
        f'<rect x="4" y="4" width="{w-8}" height="{h-8}" fill="none" stroke="{border}" stroke-width="5"/>'
        f'<text x="{w/2}" y="{h/2 + fsize*0.36:.1f}" fill="{fg}" font-size="{fsize}" font-weight="bold" '
        f'font-family="sans-serif" text-anchor="middle">{safe}</text></svg>'
    )
    svg_p.write_text(svg, encoding="utf-8")
    subprocess.run(["rsvg-convert", str(svg_p), "-o", str(png_p)], check=True)
    data = png_p.read_bytes()
    svg_p.unlink(missing_ok=True)
    png_p.unlink(missing_ok=True)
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


class BuildingBuilder:
    def __init__(self, slug: str, title: str, sign_text: str, sign_bg: str, accent_rgb=(156, 76, 56), plaster_rgb=(226, 216, 196)):
        self.slug = slug
        self.title = title
        self.sign_text = sign_text
        self.sign_bg = sign_bg
        self.accent_rgb = accent_rgb
        self.plaster_rgb = plaster_rgb
        self.elements: list[dict] = []
        self.groups: list[dict] = []
        self.sculta_lines: list[str] = ['units("meters")', f"# {title} — UET Taxila", ""]

    def box(self, name, cx, cy_min, cz, sx, sy, sz, tex=TEX_PLASTER, color=0, group_hint="misc"):
        uv_sz = 32 if tex in (TEX_BRICK, TEX_SOLAR, TEX_LAWN) else 16
        if tex == TEX_SIGN:
            faces = {s: {"uv": [0, 0, 512, 96], "texture": tex} for s in ("north", "east", "south", "west", "up", "down")}
        else:
            faces = {s: {"uv": [0, 0, uv_sz, uv_sz], "texture": tex} for s in ("north", "east", "south", "west", "up", "down")}
        el = {
            "name": name, "box_uv": False, "rescale": False, "locked": False,
            "light_emission": 0, "render_order": "default", "allow_mirror_modeling": True,
            "from": [r(cx - sx / 2), r(cy_min), r(cz - sz / 2)],
            "to": [r(cx + sx / 2), r(cy_min + sy), r(cz + sz / 2)],
            "autouv": 0, "color": color, "origin": [r(cx), r(cy_min), r(cz)],
            "rotation": [0, 0, 0], "faces": faces, "type": "cube",
            "uuid": str(uuid.uuid4()),
        }
        self.elements.append(el)
        safe_id = "".join(c if c.isalnum() else "_" for c in name.lower()).strip("_")
        rgb_map = {
            TEX_PLASTER: tuple(round(v / 255, 2) for v in self.plaster_rgb),
            TEX_BRICK: tuple(round(v / 255, 2) for v in self.accent_rgb),
            TEX_TRIM: (0.84, 0.80, 0.72),
            TEX_SLAB: (0.74, 0.70, 0.62),
            TEX_ROOF: (0.56, 0.54, 0.51),
            TEX_SOLAR: (0.12, 0.17, 0.28),
            TEX_LAWN: (0.24, 0.48, 0.22),
            TEX_STAIR: (0.66, 0.63, 0.58),
            TEX_SIGN: (0.12, 0.25, 0.22),
        }
        self.sculta_lines.append(
            f'{safe_id} = box({r(sx)}, {r(sz)}, {r(sy)}) | align("z", "min", {r(cy_min)}) '
            f'| move({r(cx)}, {r(-cz)}, 0) | mat("m_{tex}", color={rgb_map[tex]}, roughness=0.84) '
            f'| group("{self.slug}/{group_hint}")'
        )
        return el["uuid"]

    def add_dome(self, name, cx, base_y, cz, radius, tex=TEX_PLASTER, segs=12):
        """Approximate a crisp white mosque dome with stacked concentric rings."""
        ids = []
        tiers = [(1.0, 0.22), (0.94, 0.26), (0.82, 0.26), (0.64, 0.22), (0.42, 0.16), (0.18, 0.12)]
        y = base_y
        for idx, (rf, hf) in enumerate(tiers):
            rad = radius * rf * 2.0
            h = radius * hf
            ids.append(self.box(f"{name} Tier {idx+1}", cx, y, cz, rad, h, rad, tex, 0, "dome"))
            y += h
        # Crescent finial spire
        ids.append(self.box(f"{name} Spire", cx, y, cz, 0.35, 2.2, 0.35, TEX_TRIM, 2, "dome"))
        return ids

    def save(self, out_dir: Path, preview_svg: str):
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / f"{self.slug}.sculta").write_text("\n".join(self.sculta_lines) + "\n", encoding="utf-8")

        textures = [
            texture_entry("plaster.png", 16, 16, solid_noise(self.plaster_rgb, 6, 1), TEX_PLASTER, particle=True),
            texture_entry("accent_brick.png", 32, 32, brick_tex(self.accent_rgb, 32), TEX_BRICK),
            texture_entry("trim.png", 16, 16, solid_noise((208, 200, 185), 5, 2), TEX_TRIM),
            texture_entry("slab.png", 16, 16, solid_noise((184, 176, 160), 7, 3), TEX_SLAB),
            texture_entry("roof.png", 16, 16, solid_noise((142, 138, 130), 9, 4), TEX_ROOF),
            texture_entry("solar.png", 32, 32, solar_tex(32), TEX_SOLAR),
            texture_entry("lawn.png", 32, 32, solid_noise((62, 124, 56), 14, 5, 32), TEX_LAWN),
            texture_entry("stair.png", 16, 16, solid_noise((168, 160, 148), 8, 6), TEX_STAIR),
            texture_entry(f"sign_{self.slug}.png", 512, 96, sign_tex(self.sign_text, self.sign_bg, out_dir=out_dir), TEX_SIGN),
        ]
        doc = {
            "meta": {"format_version": "4.10", "model_format": "free", "box_uv": False},
            "name": self.title,
            "model_identifier": f"uet_{self.slug}",
            "variable_placeholders": "",
            "variable_placeholder_buttons": [],
            "timeline_setups": [],
            "unhandled_root_fields": {},
            "resolution": {"width": 32, "height": 32},
            "elements": self.elements,
            "outliner": self.groups,
            "textures": textures,
        }
        bb_path = out_dir / f"{self.slug}.bbmodel"
        bb_path.write_text(json.dumps(doc, separators=(",", ":")), encoding="utf-8")

        svg_p = Path(f"/tmp/{self.slug}_prev.svg")
        svg_p.write_text(preview_svg, encoding="utf-8")
        subprocess.run(["rsvg-convert", str(svg_p), "-o", str(out_dir / "preview.png")], check=True)
        print(f"Built {self.slug:30s} | {len(self.elements):3d} elements | {bb_path.stat().st_size//1024:3d} KB")


def write_research(out_dir: Path, title: str, cat: str, slug: str, sat_notes: str, dims: str, interior: str, has_crop: bool):
    crop_line = "- `pics/satellite_crop.png` — High-resolution cropped satellite footprint." if has_crop else "- *(No isolated satellite crop yet; add real photos/crops in `pics/`.)*"
    (out_dir / "research.md").write_text(f"""# {title}

- **Category**: `{cat}`
- **Slug**: `{slug}`
- **Status**: Built (`.bbmodel` + `.sculta` + entrance signboard)
- **Satellite / Location**: {sat_notes}

## Reference Photos (`pics/`)
{crop_line}

## Dimensions & Architecture
{dims}

## Enterable Interior Plan (Open-World)
{interior}

## Model Files
- Sculta script: `{slug}.sculta`
- Blockbench model: `{slug}.bbmodel`
- Preview render: `preview.png`
""", encoding="utf-8")


def build_standard_academic(cat: str, slug: str, title: str, sign_text: str, sign_bg: str,
                            w: float, d: float, floors: int, solar: bool, rooms_label: str,
                            accent_rgb=(152, 74, 54), sat_notes="UET Taxila Academic Zone"):
    fh = 4.0
    total_h = floors * fh
    b = BuildingBuilder(slug, title, sign_text, sign_bg, accent_rgb=accent_rgb)
    site = [b.box("Site Pad", 0, -0.3, 0, w + 12, 0.3, d + 12, TEX_SLAB, 0, "site")]
    slabs = [b.box(f"Floor {i}", 0, i * fh, 0, w, 0.30, d, TEX_SLAB if i == 0 else TEX_TRIM, 7, "slabs") for i in range(floors)]
    roof = [
        b.box("Roof Slab", 0, total_h, 0, w + 0.6, 0.35, d + 0.6, TEX_ROOF, 7, "roof"),
        b.box("Parapet N", 0, total_h + 0.35, -d / 2 - 0.1, w + 0.6, 0.8, 0.45, TEX_BRICK, 1, "roof"),
        b.box("Parapet S", 0, total_h + 0.35, d / 2 + 0.1, w + 0.6, 0.8, 0.45, TEX_BRICK, 1, "roof"),
        b.box("Parapet W", -w / 2 - 0.1, total_h + 0.35, 0, 0.45, 0.8, d + 0.6, TEX_BRICK, 1, "roof"),
        b.box("Parapet E", w / 2 + 0.1, total_h + 0.35, 0, 0.45, 0.8, d + 0.6, TEX_BRICK, 1, "roof"),
    ]
    dw = 4.4
    walls = [
        b.box("North Wall", 0, 0.3, -d / 2 + 0.3, w, total_h - 0.3, 0.6, TEX_PLASTER, 0, "walls"),
        b.box("West Wall", -w / 2 + 0.3, 0.3, 0, 0.6, total_h - 0.3, d, TEX_PLASTER, 0, "walls"),
        b.box("East Wall", w / 2 - 0.3, 0.3, 0, 0.6, total_h - 0.3, d, TEX_PLASTER, 0, "walls"),
        b.box("South Wall W", -(w / 2 + dw / 2) / 2, 0.3, d / 2 - 0.3, (w - dw) / 2, total_h - 0.3, 0.6, TEX_PLASTER, 0, "walls"),
        b.box("South Wall E", (w / 2 + dw / 2) / 2, 0.3, d / 2 - 0.3, (w - dw) / 2, total_h - 0.3, 0.6, TEX_PLASTER, 0, "walls"),
        b.box("South Door Lintel", 0, 3.2, d / 2 - 0.3, dw, total_h - 3.2, 0.6, TEX_PLASTER, 0, "walls"),
    ]
    inter = [
        b.box("GF Corridor Divider W", -w * 0.28, 0.3, -2.5, w * 0.34, fh - 0.3, 0.35, TEX_TRIM, 0, "interior"),
        b.box("GF Corridor Divider E", w * 0.28, 0.3, -2.5, w * 0.34, fh - 0.3, 0.35, TEX_TRIM, 0, "interior"),
    ]
    if floors >= 2:
        for s in range(4):
            inter.append(b.box(f"Stair Step {s+1}", -w * 0.14, 0.3, -d * 0.30 + s * 2.0, 2.8, (s + 1) * 0.9, 2.0, TEX_STAIR, 7, "interior"))
    portico = [
        b.box("Entrance Step", 0, 0.0, d / 2 + 2.4, 12.0, 0.32, 4.8, TEX_BRICK, 1, "portico"),
        b.box("Entrance Canopy", 0, 3.7, d / 2 + 2.5, 12.4, 0.55, 5.0, TEX_BRICK, 1, "portico"),
        b.box("Porch Col W", -5.0, 0.32, d / 2 + 4.2, 0.65, 3.38, 0.65, TEX_TRIM, 0, "portico"),
        b.box("Porch Col E", 5.0, 0.32, d / 2 + 4.2, 0.65, 3.38, 0.65, TEX_TRIM, 0, "portico"),
        b.box(f"Signboard - {title}", 0, 4.30, d / 2 + 4.95, 11.4, 1.55, 0.25, TEX_SIGN, 4, "signage"),
    ]
    b.groups = [
        make_group("Site", site, 3),
        make_group(f"Floor Slabs ({floors} Stories)", slabs, 7),
        make_group("Walls (Open Entrance)", walls, 0),
        make_group("Interior & Stairs", inter, 2),
        make_group("Entrance & Signboard", portico, 1),
        make_group("Roof & Parapets", roof, 7),
    ]
    if solar:
        sol = [
            b.box("Solar Array W", -w * 0.24, total_h + 0.35, -1, w * 0.32, 0.16, d * 0.42, TEX_SOLAR, 6, "solar"),
            b.box("Solar Array E", w * 0.24, total_h + 0.35, -1, w * 0.32, 0.16, d * 0.42, TEX_SOLAR, 6, "solar"),
        ]
        b.groups.append(make_group("Rooftop Solar Panels", sol, 6))

    sc = min(220 / (w + 14), 220 / (d + 16))
    hex_acc = "#{:02x}{:02x}{:02x}".format(*accent_rgb)
    sol_svg = (
        f'<rect x="{-w*0.40}" y="{-d*0.21-1}" width="{w*0.32}" height="{d*0.42}" fill="#1c2c4e" stroke="#607ea8" stroke-width="0.3"/>'
        f'<rect x="{w*0.08}" y="{-d*0.21-1}" width="{w*0.32}" height="{d*0.42}" fill="#1c2c4e" stroke="#607ea8" stroke-width="0.3"/>'
        if solar else ""
    )
    safe_sign = sign_text.replace("&", "&amp;")
    svg = f"""<svg width="960" height="400" viewBox="0 0 960 400" xmlns="http://www.w3.org/2000/svg">
      <rect width="960" height="400" fill="#1e242b"/>
      <text x="240" y="30" fill="#f0eee4" font-size="16" font-family="sans-serif" font-weight="bold" text-anchor="middle">ROOF (TOP VIEW)</text>
      <text x="720" y="30" fill="#f0eee4" font-size="16" font-family="sans-serif" font-weight="bold" text-anchor="middle">GROUND FLOOR (ENTERABLE)</text>
      <g transform="translate(240,210) scale({sc:.2f})">
        <rect x="{-w/2-6}" y="{-d/2-6}" width="{w+12}" height="{d+12}" fill="#aba394"/>
        <rect x="{-w/2}" y="{-d/2}" width="{w}" height="{d}" fill="#8d8982" stroke="{hex_acc}" stroke-width="0.8"/>
        {sol_svg}
        <rect x="-6.2" y="{d/2}" width="12.4" height="5" fill="{hex_acc}"/>
        <rect x="-5.7" y="{d/2+4.3}" width="11.4" height="1.6" fill="{sign_bg}" stroke="#e2c16b" stroke-width="0.2"/>
        <text x="0" y="{d/2+5.4}" fill="#fff" font-size="0.72" text-anchor="middle" font-family="sans-serif" font-weight="bold">{safe_sign}</text>
      </g>
      <g transform="translate(720,210) scale({sc:.2f})">
        <rect x="{-w/2-6}" y="{-d/2-6}" width="{w+12}" height="{d+12}" fill="#2c333c"/>
        <rect x="{-w/2}" y="{-d/2}" width="{w}" height="{d}" fill="#dcd4c6"/>
        <line x1="{-w/2}" y1="{-d/2}" x2="{w/2}" y2="{-d/2}" stroke="#4a3728" stroke-width="0.8"/>
        <line x1="{-w/2}" y1="{-d/2}" x2="{-w/2}" y2="{d/2}" stroke="#4a3728" stroke-width="0.8"/>
        <line x1="{w/2}" y1="{-d/2}" x2="{w/2}" y2="{d/2}" stroke="#4a3728" stroke-width="0.8"/>
        <line x1="{-w/2}" y1="{d/2}" x2="-2.2" y2="{d/2}" stroke="#4a3728" stroke-width="0.8"/>
        <line x1="2.2" y1="{d/2}" x2="{w/2}" y2="{d/2}" stroke="#4a3728" stroke-width="0.8"/>
        <rect x="-2.2" y="{d/2-1}" width="4.4" height="2.2" fill="#00e5ff" opacity="0.6"/>
        <text x="0" y="-2" fill="#333" font-size="2.2" text-anchor="middle" font-family="sans-serif">{rooms_label}</text>
        <text x="0" y="{d/2-4}" fill="#333" font-size="2.0" text-anchor="middle" font-family="sans-serif">LOBBY</text>
        <rect x="-5.9" y="{d/2+2.4}" width="11.8" height="2.0" fill="{sign_bg}" stroke="#e2c16b" stroke-width="0.2"/>
        <text x="0" y="{d/2+3.7}" fill="#fff" font-size="0.72" text-anchor="middle" font-family="sans-serif" font-weight="bold">{safe_sign}</text>
      </g>
    </svg>"""
    out_dir = BASE / cat / slug
    b.save(out_dir, svg)
    has_crop = (out_dir / "pics" / "satellite_crop.png").exists()
    write_research(
        out_dir, title, cat, slug, sat_notes,
        f"- Footprint: `{w:.0f}m × {d:.0f}m`, `{floors}` stories (`{total_h:.1f}m` tall + parapet)\n- Signboard: **`{sign_text}`** mounted above main south entrance doorway",
        f"- Open south doorway (`4.4m × 2.9m`) → Main Lobby → {rooms_label}\n- Internal staircase to upper floor(s)",
        has_crop,
    )


def build_jamia_masjid_i_bilal():
    cat, slug, title = "04_mosques", "jamia_masjid_i_bilal", "Jamia Masjid-i-Bilal (Central Mosque)"
    b = BuildingBuilder(slug, title, "JAMIA MASJID-I-BILAL", "#0f4c3a", accent_rgb=(40, 118, 86), plaster_rgb=(242, 239, 232))
    site = [
        b.box("Mosque Plinth", 0, -0.3, 0, 56, 0.3, 62, TEX_SLAB, 0, "site"),
        b.box("Ablution Courtyard", 0, 0.0, 14, 34, 0.16, 26, TEX_TRIM, 0, "courtyard"),
        b.box("Wuzu Pool", 0, 0.16, 14, 8.0, 0.30, 8.0, TEX_SOLAR, 6, "courtyard"),
    ]
    hall = [
        b.box("Prayer Hall Floor", 0, 0.0, -10, 34, 0.32, 22, TEX_SLAB, 7, "hall"),
        b.box("Prayer Hall Roof", 0, 6.8, -10, 34.8, 0.45, 22.8, TEX_TRIM, 0, "hall"),
        b.box("Qibla Wall (West)", -16.7, 0.32, -10, 0.6, 6.48, 22, TEX_PLASTER, 0, "walls"),
        b.box("North Wall", 0, 0.32, -20.7, 34, 6.48, 0.6, TEX_PLASTER, 0, "walls"),
        b.box("South Wall", 0, 0.32, 0.7, 34, 6.48, 0.6, TEX_PLASTER, 0, "walls"),
        # Open East entrance facade (wide triple-arch entrance from courtyard!)
        b.box("East Wall N", 16.7, 0.32, -17.5, 0.6, 6.48, 7.0, TEX_PLASTER, 0, "walls"),
        b.box("East Wall S", 16.7, 0.32, -2.5, 0.6, 6.48, 7.0, TEX_PLASTER, 0, "walls"),
        b.box("East Arch Lintel", 16.7, 4.2, -10, 0.6, 2.6, 8.0, TEX_PLASTER, 0, "walls"),
    ]
    dome = b.add_dome("Central White Dome", 0, 7.25, -10, 7.2, TEX_PLASTER)
    minarets = []
    for name, mx, mz in (("Minaret NW", -16.5, -20.5), ("Minaret NE", 16.5, -20.5)):
        minarets += [
            b.box(f"{name} Base", mx, 0.0, mz, 3.0, 2.4, 3.0, TEX_BRICK, 1, "minarets"),
            b.box(f"{name} Shaft", mx, 2.4, mz, 2.2, 16.0, 2.2, TEX_PLASTER, 0, "minarets"),
            b.box(f"{name} Balcony", mx, 14.5, mz, 3.2, 0.5, 3.2, TEX_TRIM, 0, "minarets"),
            b.box(f"{name} Cap", mx, 18.4, mz, 2.0, 2.4, 2.0, TEX_BRICK, 1, "minarets"),
            b.box(f"{name} Spire", mx, 20.8, mz, 0.3, 2.0, 0.3, TEX_TRIM, 2, "minarets"),
        ]
    gate = [
        b.box("Courtyard Gate Frame L", -4.5, 0.0, 27.0, 1.2, 4.6, 1.2, TEX_BRICK, 1, "gate"),
        b.box("Courtyard Gate Frame R", 4.5, 0.0, 27.0, 1.2, 4.6, 1.2, TEX_BRICK, 1, "gate"),
        b.box("Courtyard Gate Beam", 0, 4.2, 27.0, 10.6, 0.9, 1.4, TEX_BRICK, 1, "gate"),
        b.box("Signboard - Jamia Masjid-i-Bilal", 0, 5.15, 27.65, 9.8, 1.45, 0.25, TEX_SIGN, 4, "signage"),
    ]
    b.groups = [
        make_group("Site & Courtyard", site, 3),
        make_group("Prayer Hall (Open Entrance)", hall, 0),
        make_group("Central Dome", dome, 0),
        make_group("Twin Minarets", minarets, 3),
        make_group("Entrance Gate & Signboard", gate, 1),
    ]
    svg = """<svg width="960" height="420" viewBox="0 0 960 420" xmlns="http://www.w3.org/2000/svg">
      <rect width="960" height="420" fill="#1e242b"/>
      <text x="240" y="30" fill="#f0eee4" font-size="16" font-family="sans-serif" font-weight="bold" text-anchor="middle">DOME &amp; COURTYARD (TOP VIEW)</text>
      <text x="720" y="30" fill="#f0eee4" font-size="16" font-family="sans-serif" font-weight="bold" text-anchor="middle">ENTERABLE PRAYER HALL</text>
      <g transform="translate(240,220) scale(4.8)">
        <rect x="-28" y="-31" width="56" height="62" fill="#aba394"/>
        <rect x="-17" y="-21" width="34" height="22" fill="#d8d2c8" stroke="#287656" stroke-width="0.8"/>
        <circle cx="0" cy="-10" r="7.2" fill="#f2efe8" stroke="#b5b0a6" stroke-width="0.5"/>
        <circle cx="-16.5" cy="-20.5" r="2.0" fill="#287656"/>
        <circle cx="16.5" cy="-20.5" r="2.0" fill="#287656"/>
        <rect x="-17" y="1" width="34" height="26" fill="#d0c8b8"/>
        <rect x="-4" y="10" width="8" height="8" fill="#1c2c4e"/>
        <rect x="-5" y="27" width="10" height="1.8" fill="#0f4c3a" stroke="#e2c16b" stroke-width="0.2"/>
      </g>
      <g transform="translate(720,220) scale(4.8)">
        <rect x="-28" y="-31" width="56" height="62" fill="#2c333c"/>
        <rect x="-17" y="-21" width="34" height="22" fill="#e6e2da"/>
        <rect x="-17" y="1" width="34" height="26" fill="#cfc9be"/>
        <rect x="-4" y="10" width="8" height="8" fill="#2d6385"/>
        <rect x="-4" y="0" width="8" height="2" fill="#00e5ff" opacity="0.6"/>
        <text x="0" y="-10" fill="#333" font-size="2.6" text-anchor="middle" font-family="sans-serif">PRAYER HALL</text>
        <text x="0" y="22" fill="#333" font-size="2.3" text-anchor="middle" font-family="sans-serif">COURTYARD</text>
      </g>
    </svg>"""
    out_dir = BASE / cat / slug
    b.save(out_dir, svg)
    write_research(
        out_dir, title, cat, slug,
        "Central west campus (`px 400..520, py 370..520`), prominent white dome on satellite map.",
        "- Prayer Hall: `34m × 22m`, height `7.2m` + Central white dome (`r = 7.2m`) + Twin `22.8m` minarets\n- Ablution Courtyard: `34m × 26m` with central wuzu pool\n- Signboard: **`JAMIA MASJID-I-BILAL`** above courtyard entrance gate",
        "- Wide open gate → Ablution Courtyard → Open triple-arch entrance into main Prayer Hall",
        True,
    )


def build_canal_link_bridge():
    cat, slug, title = "06_gates_and_infrastructure", "canal_link_bridge", "Canal Link Bridge (Overpass)"
    b = BuildingBuilder(slug, title, "CANAL LINK BRIDGE", "#2b3948", accent_rgb=(120, 124, 130), plaster_rgb=(176, 174, 168))
    deck = [
        b.box("Bridge Deck Main", 0, 5.5, 0, 120, 1.0, 14.0, TEX_ROOF, 7, "deck"),
        b.box("Approach Ramp West", -72, 2.75, 0, 26, 5.5, 14.0, TEX_SLAB, 7, "ramps"),
        b.box("Approach Ramp East", 72, 2.75, 0, 26, 5.5, 14.0, TEX_SLAB, 7, "ramps"),
        b.box("Guardrail North", 0, 6.5, -6.7, 120, 1.1, 0.55, TEX_TRIM, 0, "railings"),
        b.box("Guardrail South", 0, 6.5, 6.7, 120, 1.1, 0.55, TEX_TRIM, 0, "railings"),
        b.box("Median Divider", 0, 6.5, 0, 120, 0.55, 0.6, TEX_TRIM, 2, "deck"),
    ]
    piers = []
    for px in (-48, -24, 24, 48):
        piers += [
            b.box(f"Pier {px} N", px, 0.0, -4.5, 2.8, 5.5, 2.8, TEX_PLASTER, 0, "piers"),
            b.box(f"Pier {px} S", px, 0.0, 4.5, 2.8, 5.5, 2.8, TEX_PLASTER, 0, "piers"),
        ]
    sign = [b.box("Signboard - Canal Link Bridge", 0, 8.2, 6.95, 10.5, 1.5, 0.25, TEX_SIGN, 4, "signage")]
    b.groups = [
        make_group("Elevated Deck & Railings", deck, 7),
        make_group("Support Piers (Clear Over Gate 1 Blvd)", piers, 0),
        make_group("Bridge Signboard", sign, 4),
    ]
    svg = """<svg width="960" height="320" viewBox="0 0 960 320" xmlns="http://www.w3.org/2000/svg">
      <rect width="960" height="320" fill="#1e242b"/>
      <text x="480" y="34" fill="#f0eee4" font-size="18" font-family="sans-serif" font-weight="bold" text-anchor="middle">CANAL LINK BRIDGE — ELEVATED OVERPASS (SIDE &amp; CLEARANCE VIEW)</text>
      <rect x="60" y="235" width="840" height="12" fill="#4e4b45"/>
      <rect x="405" y="220" width="150" height="15" fill="#3c3f44"/>
      <text x="480" y="275" fill="#9bd" font-size="14" font-family="sans-serif" text-anchor="middle">Gate 1 Main Boulevard passes UNDERNEATH (5.5m clearance)</text>
      <rect x="110" y="128" width="740" height="22" fill="#8e8c86"/>
      <rect x="110" y="112" width="740" height="16" fill="#c7c2b6"/>
      <rect x="200" y="150" width="22" height="85" fill="#b4b0a8"/>
      <rect x="330" y="150" width="22" height="85" fill="#b4b0a8"/>
      <rect x="608" y="150" width="22" height="85" fill="#b4b0a8"/>
      <rect x="738" y="150" width="22" height="85" fill="#b4b0a8"/>
      <rect x="405" y="88" width="150" height="24" fill="#2b3948" stroke="#e2c16b" stroke-width="2"/>
      <text x="480" y="105" fill="#fff" font-size="12" font-family="sans-serif" font-weight="bold" text-anchor="middle">CANAL LINK BRIDGE</text>
    </svg>"""
    out_dir = BASE / cat / slug
    b.save(out_dir, svg)
    write_research(
        out_dir, title, cat, slug,
        "Southern corridor elevated overpass crossing Gate 1 Main Boulevard (`px 990..1276, py 1755..1790`).",
        "- Clear span: `120m` deck + `26m` approach ramps, `14m` wide, **`5.5m` vertical clearance** underneath\n- Intentionally removed from flat road layer so Gate 1 Main Blvd passes cleanly beneath it!",
        "- Open overpass deck with median divider & side guardrails; open underpass for vehicles/players below.",
        True,
    )


def build_gate_1():
    cat, slug, title = "06_gates_and_infrastructure", "gate_1_main_entrance", "Gate 1 (Main Entrance)"
    b = BuildingBuilder(slug, title, "UET TAXILA — GATE NO. 1", "#163826", accent_rgb=(150, 74, 52), plaster_rgb=(234, 226, 210))
    ids = [
        b.box("Guardhouse West", -11.5, 0.0, 0, 5.0, 4.2, 5.0, TEX_PLASTER, 0, "guard"),
        b.box("Guardhouse East", 11.5, 0.0, 0, 5.0, 4.2, 5.0, TEX_PLASTER, 0, "guard"),
        b.box("Pillar West", -7.8, 0.0, 0, 2.2, 7.6, 2.4, TEX_BRICK, 1, "arch"),
        b.box("Pillar East", 7.8, 0.0, 0, 2.2, 7.6, 2.4, TEX_BRICK, 1, "arch"),
        b.box("Main Arch Beam", 0, 6.2, 0, 19.0, 2.0, 2.8, TEX_BRICK, 1, "arch"),
        b.box("Top Fascia", 0, 8.2, 0, 20.0, 0.65, 3.1, TEX_TRIM, 0, "arch"),
        b.box("Signboard - UET Taxila Gate No 1", 0, 6.45, 1.55, 13.6, 1.65, 0.25, TEX_SIGN, 4, "signage"),
    ]
    b.groups = [make_group("Gate 1 Archway & Guardhouses", ids, 1)]
    svg = """<svg width="720" height="320" viewBox="0 0 720 320" xmlns="http://www.w3.org/2000/svg">
      <rect width="720" height="320" fill="#1e242b"/>
      <text x="360" y="34" fill="#f0eee4" font-size="18" font-family="sans-serif" font-weight="bold" text-anchor="middle">GATE NO. 1 — FRONT ELEVATION</text>
      <rect x="80" y="255" width="560" height="10" fill="#555"/>
      <rect x="130" y="170" width="90" height="85" fill="#e6dece"/>
      <rect x="500" y="170" width="90" height="85" fill="#e6dece"/>
      <rect x="220" y="100" width="40" height="155" fill="#964a34"/>
      <rect x="460" y="100" width="40" height="155" fill="#964a34"/>
      <rect x="200" y="80" width="320" height="45" fill="#964a34"/>
      <rect x="245" y="88" width="230" height="28" fill="#163826" stroke="#e2c16b" stroke-width="2"/>
      <text x="360" y="107" fill="#fff" font-size="14" font-family="sans-serif" font-weight="bold" text-anchor="middle">UET TAXILA — GATE NO. 1</text>
    </svg>"""
    out_dir = BASE / cat / slug
    b.save(out_dir, svg)
    write_research(
        out_dir, title, cat, slug,
        "Southern main entrance just north of the Silk Rd roundabout (`px 1110..1180, py 2110..2190`).",
        "- Clear vehicle roadway opening: `13.4m` wide, `6.2m` high\n- Flanking brick pillars & security guardhouses",
        "- Dual open guardhouses + grand open main driveway arch leading onto Gate 1 Main Boulevard.",
        True,
    )


def main():
    # Hostels (satellite-mapped!)
    build_standard_academic("03_hostels", "fatima_girls_hostel", "Fatima Girls Hostel", "FATIMA GIRLS HOSTEL", "#5c2552", 34, 24, 3, False, "ROOMS / MESS / COMMON", accent_rgb=(156, 86, 112), sat_notes="South corridor west of Gate 1 Main Blvd (`px 1010..1085, py 1490..1570`).")
    build_standard_academic("03_hostels", "foreign_faculty_hostel", "Foreign Faculty Hostel", "FOREIGN FACULTY HOSTEL", "#223b5e", 22, 48, 3, False, "SUITES / LOUNGE / DINING", accent_rgb=(122, 92, 68), sat_notes="South corridor east of Gate 1 Main Blvd (`px 1170..1235, py 1860..2090`).")

    # Iconic Central Mosque
    build_jamia_masjid_i_bilal()

    # Core Academic & Admin
    build_standard_academic("02_academic_and_admin", "administration_block", "Administration Block", "ADMINISTRATION BLOCK", "#1c3354", 54, 28, 2, True, "VC / REGISTRAR / ADMISSIONS", accent_rgb=(154, 72, 54), sat_notes="Central academic core, prominent portico hub.")
    build_standard_academic("02_academic_and_admin", "central_library", "Central Library", "CENTRAL LIBRARY", "#2b3f2e", 46, 26, 2, True, "READING HALLS / DIGITAL LIB", accent_rgb=(132, 82, 54), sat_notes="Central academic core near Masjid-i-Bilal & Admin Block.")

    # Amenities & Sports (satellite-mapped!)
    build_standard_academic("05_amenities_and_sports", "sports_complex_and_gymnasium", "Sports Complex & Gymnasium", "SPORTS COMPLEX & GYM", "#1f475c", 48, 34, 2, False, "INDOOR COURT / GYM", accent_rgb=(82, 108, 134), sat_notes="North campus (`px 535..670, py 205..285`), large covered sports hall.")
    build_standard_academic("05_amenities_and_sports", "tasteez_uet_branch", "TasteeZ UET Branch", "TASTEEZ UET BRANCH", "#6b2b1d", 20, 14, 1, False, "CAFE / SEATING", accent_rgb=(184, 84, 46), sat_notes="South corridor west of Gate 1 Main Blvd (`px 1040..1090, py 1935..1980`).")

    # Gates & Elevated Bridge
    build_gate_1()
    build_canal_link_bridge()

    # Next 6 Major Departments
    build_standard_academic("01_departments", "software_engineering", "Department of Software Engineering", "DEPT. OF SOFTWARE ENGINEERING", "#1a355b", 44, 26, 2, True, "SE LABS / CLASSROOMS", accent_rgb=(140, 74, 58))
    build_standard_academic("01_departments", "computer_science", "Department of Computer Science", "DEPT. OF COMPUTER SCIENCE", "#243b55", 42, 24, 2, True, "CS LABS / CLASSROOMS", accent_rgb=(138, 78, 62))
    build_standard_academic("01_departments", "telecommunication_engineering", "Department of Telecommunication Engineering", "DEPT. OF TELECOM ENGG", "#1b3a4b", 44, 26, 2, True, "RF / COMM LABS", accent_rgb=(148, 74, 52))
    build_standard_academic("01_departments", "civil_engineering", "Department of Civil Engineering", "DEPT. OF CIVIL ENGINEERING", "#3b352a", 56, 32, 2, True, "STRUCTURES / HYDRAULICS LABS", accent_rgb=(162, 86, 52))
    build_standard_academic("01_departments", "mechanical_engineering", "Department of Mechanical Engineering", "DEPT. OF MECHANICAL ENGG", "#3d2b24", 58, 34, 2, True, "THERMO / CAD / WORKSHOP", accent_rgb=(156, 70, 48))
    build_standard_academic("01_departments", "industrial_engineering", "Department of Industrial Engineering", "DEPT. OF INDUSTRIAL ENGG", "#2e3d2f", 42, 26, 2, True, "IE LABS / CLASSROOMS", accent_rgb=(148, 82, 54))


if __name__ == "__main__":
    main()
