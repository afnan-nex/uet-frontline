#!/usr/bin/env python3
"""
Build UET_Taxila_Street.bbmodel from Group 1.svg.

The SVG is a street-network line drawing: 18 thin black rectangles (8 units
wide) at various positions/rotations on a 963x969 canvas. Each rectangle is
treated as a street centerline and rebuilt as a Minecraft-proportioned street
(16 model units = 1 block).

Outputs
-------
UET_Taxila_Street.bbmodel : Blockbench project (free format)
preview_top.svg           : top-down preview of the generated streets

Run from anywhere:  python generator/build_street_model.py
"""

import base64
import json
import math
import random
import re
import struct
import uuid
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SVG_PATH = ROOT / "Group 1.svg"
OUT_PATH = ROOT / "UET_Taxila_Street.bbmodel"
PREVIEW_PATH = ROOT / "preview_top.svg"

# ---------------------------------------------------------------------------
# Layout constants (model units; 16 units = 1 Minecraft block)
# ---------------------------------------------------------------------------
CANVAS_W, CANVAS_H = 963.0, 969.0
CX, CY = CANVAS_W / 2.0, CANVAS_H / 2.0   # map centre -> model origin

ROAD_W = 32          # asphalt width           (2 blocks)
ROAD_H = 1           # asphalt slab thickness
SIDEWALK_W = 10      # sidewalk strip width    (0.625 block)
CURB_H = 4           # sidewalk/curb height    (0.25 block)
MARK_W = 4           # centre-line dash width
MARK_LEN = 16        # centre-line dash length (1 block)
MARK_GAP = 24        # gap between dashes
MARK_H = 0.5         # dash thickness
CHUNK = 32           # max length of one road/sidewalk segment (2 blocks)

GROUND_MARGIN = 32   # ground extension beyond the map
GROUND_THICK = 32    # ground slab thickness   (2 blocks)
GROUND_TILE = 256    # ground texture tile size

SIDEWALK_OFFSET = ROAD_W / 2 + SIDEWALK_W / 2   # 21
CULL_SIDEWALK = ROAD_W / 2 + SIDEWALK_W / 2 + 4  # clear of crossing roads
CULL_MARK = ROAD_W / 2 - 4

# SVG line indices to leave out of the model (Street 09 removed on request)
EXCLUDE_STREETS = {9}

TEX_ASPHALT, TEX_PAVING, TEX_PAINT, TEX_GRASS, TEX_DIRT = range(5)

random.seed(42)


def r(v):
    """Round for compact, stable output."""
    v = round(v, 3)
    return 0.0 if v == 0 else v


# ---------------------------------------------------------------------------
# 1. Parse the SVG into centerline segments
# ---------------------------------------------------------------------------
def parse_svg(path):
    text = path.read_text(encoding="utf-8")
    segs = []
    for i, tag in enumerate(re.findall(r"<rect\b[^>]*?/>", text), start=1):
        if i in EXCLUDE_STREETS:
            continue
        a = dict(re.findall(r'(\w+)="([^"]*)"', tag))
        x, y = float(a.get("x", 0)), float(a.get("y", 0))
        w, h = float(a["width"]), float(a["height"])
        m = re.match(r"rotate\(([-\d.]+) ([-\d.]+) ([-\d.]+)\)", a["transform"])
        ang = math.radians(float(m.group(1)))
        # centre of the short edge at the rect's local origin, rotated about (x, y)
        sx = x + (w / 2) * math.cos(ang)
        sy = y + (w / 2) * math.sin(ang)
        dx, dy = -math.sin(ang), math.cos(ang)
        ex, ey = sx + h * dx, sy + h * dy
        segs.append({
            "index": i,
            "x1": sx - CX, "z1": sy - CY,
            "x2": ex - CX, "z2": ey - CY,
            "len": h,
        })
    for s in segs:
        s["ux"] = (s["x2"] - s["x1"]) / s["len"]
        s["uz"] = (s["z2"] - s["z1"]) / s["len"]
        s["rot"] = math.degrees(math.atan2(-s["uz"], s["ux"]))
    return segs


def dist_point_seg(px, pz, s):
    vx, vz = s["x2"] - s["x1"], s["z2"] - s["z1"]
    wx, wz = px - s["x1"], pz - s["z1"]
    l2 = vx * vx + vz * vz
    t = 0.0 if l2 == 0 else max(0.0, min(1.0, (wx * vx + wz * vz) / l2))
    return math.hypot(px - (s["x1"] + t * vx), pz - (s["z1"] + t * vz))


# ---------------------------------------------------------------------------
# 2. Textures (small PNGs written with the stdlib only)
# ---------------------------------------------------------------------------
def png_bytes(width, height, rows):
    raw = b"".join(b"\x00" + bytes(c for px in row for c in px) for row in rows)

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    return (b"\x89PNG\r\n\x1a\n" +
            chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)) +
            chunk(b"IDAT", zlib.compress(raw, 9)) +
            chunk(b"IEND", b""))


def noise_tex(size, base, spread, alpha=255, speck_chance=0.0, speck=None):
    rows = []
    for _ in range(size):
        row = []
        for _ in range(size):
            n = random.randint(-spread, spread)
            px = [max(0, min(255, c + n)) for c in base]
            if speck and random.random() < speck_chance:
                px = list(speck)
            row.append((px[0], px[1], px[2], alpha))
        rows.append(row)
    return rows


def asphalt_tex():
    rows = noise_tex(32, (58, 58, 60), 9, speck_chance=0.02, speck=(78, 78, 80))
    return png_bytes(32, 32, rows)


def paving_tex():
    rows = noise_tex(32, (150, 148, 142), 7)
    out = []
    for yy, row in enumerate(rows):
        band = (yy // 8) % 2
        new = []
        for xx, px in enumerate(row):
            joint = (yy % 8 == 0) or ((xx + band * 8) % 16 == 0)
            if joint:
                new.append((122, 120, 114, 255))
            else:
                new.append(px)
        out.append(new)
    return png_bytes(32, 32, out)


def paint_tex():
    return png_bytes(16, 16, noise_tex(16, (232, 232, 226), 6))


def dirt_tex():
    return png_bytes(16, 16, noise_tex(16, (108, 80, 54), 12, speck_chance=0.03,
                                      speck=(88, 64, 42)))


def grass_tex():
    palette = [(92, 138, 62), (84, 128, 55), (99, 146, 68), (76, 118, 50)]
    rows = []
    for y in range(32):
        if y % 2 == 1:
            rows.append(rows[-1])
            continue
        row = []
        last = None
        for x in range(32):
            if x % 2 == 0:
                c = random.choices(palette, weights=(5, 3, 2, 1))[0]
                n = random.randint(-6, 6)
                last = (max(0, min(255, c[0] + n)),
                        max(0, min(255, c[1] + n)),
                        max(0, min(255, c[2] + n)), 255)
            row.append(last)
        rows.append(row)
    return png_bytes(32, 32, rows)


def texture_entry(name, w, h, png, idx, particle=False):
    return {
        "path": "", "name": name, "folder": "block", "namespace": "",
        "id": str(idx), "group": "", "width": w, "height": h,
        "uv_width": w, "uv_height": h, "particle": particle,
        "use_as_default": idx == 0, "layers_enabled": False,
        "sync_to_project": "", "render_mode": "default", "render_sides": "auto",
        "frame_time": 1, "frame_order_type": "loop", "frame_order": "",
        "frame_interpolate": False, "visible": True, "internal": True,
        "saved": False, "uuid": str(uuid.uuid4()), "relative_path": "",
        "source": "data:image/png;base64," + base64.b64encode(png).decode(),
    }


# ---------------------------------------------------------------------------
# 3. Model building
# ---------------------------------------------------------------------------
elements = []


def F(uv, tex):
    return {"uv": list(uv), "texture": tex}


def box_faces(tex, up, down, north, south, east, west):
    return {
        "north": F(north, tex), "east": F(east, tex), "south": F(south, tex),
        "west": F(west, tex), "up": F(up, tex), "down": F(down, tex),
    }


ROAD_FACES = box_faces(TEX_ASPHALT, (0, 0, 32, 32), (0, 0, 32, 32),
                       (0, 0, 32, 1), (0, 0, 32, 1), (0, 0, 1, 1), (0, 0, 1, 1))
WALK_FACES = box_faces(TEX_PAVING, (0, 0, 32, 10), (0, 0, 32, 10),
                       (0, 0, 32, 4), (0, 0, 32, 4), (0, 0, 10, 4), (0, 0, 10, 4))
DASH_FACES = box_faces(TEX_PAINT, (0, 0, 16, 4), (0, 0, 16, 4),
                       (0, 0, 16, 1), (0, 0, 16, 1), (0, 0, 4, 1), (0, 0, 4, 1))
GROUND_FACES = {
    "north": F((0, 0, 16, 16), TEX_DIRT), "east": F((0, 0, 16, 16), TEX_DIRT),
    "south": F((0, 0, 16, 16), TEX_DIRT), "west": F((0, 0, 16, 16), TEX_DIRT),
    "up": F((0, 0, 32, 32), TEX_GRASS), "down": F((0, 0, 16, 16), TEX_DIRT),
}


def add_cube(name, frm, to, origin, rot_y, faces, color):
    e = {
        "name": name, "box_uv": False, "rescale": False, "locked": False,
        "light_emission": 0, "render_order": "default",
        "allow_mirror_modeling": True,
        "from": [r(v) for v in frm], "to": [r(v) for v in to],
        "autouv": 0, "color": color,
        "origin": [r(v) for v in origin],
        "rotation": [0, r(rot_y) if abs(rot_y) > 1e-9 else 0, 0],
        "faces": faces, "type": "cube", "uuid": str(uuid.uuid4()),
    }
    elements.append(e)
    return e["uuid"]


def make_group(name, children, color=0):
    return {
        "name": name, "origin": [0, 0, 0], "color": color,
        "uuid": str(uuid.uuid4()), "export": True, "mirror_uv": False,
        "isOpen": True, "locked": False, "visibility": True, "autouv": 0,
        "children": children,
    }


# --- ground -----------------------------------------------------------------
ground_tiles = []
gx0, gx1 = -CX - GROUND_MARGIN, CX + GROUND_MARGIN
gz0, gz1 = -CY - GROUND_MARGIN, CY + GROUND_MARGIN
nx = math.ceil((gx1 - gx0) / GROUND_TILE)
nz = math.ceil((gz1 - gz0) / GROUND_TILE)
tw, td = (gx1 - gx0) / nx, (gz1 - gz0) / nz
for iz in range(nz):
    for ix in range(nx):
        x0, z0 = gx0 + ix * tw, gz0 + iz * td
        ground_tiles.append(add_cube(
            f"Ground {ix + 1}-{iz + 1}",
            (x0, -GROUND_THICK, z0), (x0 + tw, 0, z0 + td),
            (0, 0, 0), 0, GROUND_FACES, 3))

# --- streets ----------------------------------------------------------------
segs = parse_svg(SVG_PATH)
street_groups = []
for k, seg in enumerate(segs):
    road_ids, walk_ids, dash_ids = [], [], []
    n = max(1, math.ceil(seg["len"] / CHUNK))
    clen = seg["len"] / n
    top = ROAD_H + k * 0.002          # tiny per-street offset kills z-fighting

    for i in range(n):
        s0 = i * clen
        px, pz = seg["x1"] + seg["ux"] * s0, seg["z1"] + seg["uz"] * s0
        tag = f"{seg['index']:02d}.{i + 1:02d}"

        road_ids.append(add_cube(
            f"Road {tag}", (px, 0, pz - ROAD_W / 2), (px + clen, top, pz + ROAD_W / 2),
            (px, 0, pz), seg["rot"], ROAD_FACES, 7))

        for side, sign in (("L", 1), ("R", -1)):
            off = SIDEWALK_OFFSET * sign
            mx = px + seg["ux"] * clen / 2 - seg["uz"] * off
            mz = pz + seg["uz"] * clen / 2 + seg["ux"] * off
            if min(dist_point_seg(mx, mz, o) for j, o in enumerate(segs) if j != k) < CULL_SIDEWALK:
                continue
            z_lo = min(off - SIDEWALK_W / 2, off + SIDEWALK_W / 2)
            z_hi = max(off - SIDEWALK_W / 2, off + SIDEWALK_W / 2)
            walk_ids.append(add_cube(
                f"Sidewalk {side} {tag}",
                (px, 0, pz + z_lo), (px + clen, CURB_H, pz + z_hi),
                (px, 0, pz), seg["rot"], WALK_FACES, 1))

    t = 24.0
    di = 0
    while t + MARK_LEN <= seg["len"] - 24:
        mid = t + MARK_LEN / 2
        mx, mz = seg["x1"] + seg["ux"] * mid, seg["z1"] + seg["uz"] * mid
        if min(dist_point_seg(mx, mz, o) for j, o in enumerate(segs) if j != k) >= CULL_MARK:
            di += 1
            sx, sz = seg["x1"] + seg["ux"] * t, seg["z1"] + seg["uz"] * t
            dash_ids.append(add_cube(
                f"Dash {seg['index']:02d}.{di:02d}",
                (sx - MARK_LEN / 2, top + 0.05, sz - MARK_W / 2),
                (sx + MARK_LEN / 2, top + 0.05 + MARK_H, sz + MARK_W / 2),
                (sx, 0, sz), seg["rot"], DASH_FACES, 2))
        t += MARK_LEN + MARK_GAP

    children = []
    if road_ids:
        children.append(make_group("Road Surface", road_ids, color=7))
    if walk_ids:
        children.append(make_group("Sidewalks", walk_ids, color=1))
    if dash_ids:
        children.append(make_group("Road Markings", dash_ids, color=2))
    street_groups.append(make_group(f"Street {seg['index']:02d}", children, color=7))

ground_group = make_group("Ground Plane", ground_tiles, color=3)
outliner = [
    make_group("Ground", [ground_group], color=3),
    make_group("Streets", street_groups, color=7),
]

# ---------------------------------------------------------------------------
# 4. Assemble and write the .bbmodel
# ---------------------------------------------------------------------------
textures = [
    texture_entry("asphalt.png", 32, 32, asphalt_tex(), TEX_ASPHALT, particle=True),
    texture_entry("paving.png", 32, 32, paving_tex(), TEX_PAVING),
    texture_entry("paint.png", 16, 16, paint_tex(), TEX_PAINT),
    texture_entry("grass.png", 32, 32, grass_tex(), TEX_GRASS),
    texture_entry("dirt.png", 16, 16, dirt_tex(), TEX_DIRT),
]

doc = {
    "meta": {
        "format_version": "4.10",
        "model_format": "free",
        "box_uv": False,
    },
    "name": "UET Taxila Street System",
    "model_identifier": "uet_taxila_street",
    "variable_placeholders": "",
    "variable_placeholder_buttons": [],
    "timeline_setups": [],
    "unhandled_root_fields": {},
    "resolution": {"width": 16, "height": 16},
    "elements": elements,
    "outliner": outliner,
    "textures": textures,
}


def collect_ids(node, acc):
    if isinstance(node, str):
        acc.append(node)
    elif isinstance(node, list):
        for child in node:
            collect_ids(child, acc)
    elif isinstance(node, dict):
        for child in node.get("children", []):
            collect_ids(child, acc)
    return acc


refs = collect_ids(outliner, [])
element_ids = [e["uuid"] for e in elements]
assert sorted(refs) == sorted(element_ids), "outliner must reference every element exactly once"

OUT_PATH.write_text(json.dumps(doc, separators=(",", ":")), encoding="utf-8")

# ---------------------------------------------------------------------------
# 5. Top-down preview SVG (sanity check against the reference)
# ---------------------------------------------------------------------------
def poly(seg, s0, s1, off, half, fill):
    ax, az = seg["x1"] + seg["ux"] * s0, seg["z1"] + seg["uz"] * s0
    bx, bz = seg["x1"] + seg["ux"] * s1, seg["z1"] + seg["uz"] * s1
    nx_, nz_ = -seg["uz"], seg["ux"]
    pts = [
        (ax + nx_ * (off - half), az + nz_ * (off - half)),
        (bx + nx_ * (off - half), bz + nz_ * (off - half)),
        (bx + nx_ * (off + half), bz + nz_ * (off + half)),
        (ax + nx_ * (off + half), az + nz_ * (off + half)),
    ]
    p = " ".join(f"{x + CX:.1f},{z + CY:.1f}" for x, z in pts)
    return f'<polygon points="{p}" fill="{fill}"/>'


preview = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{CANVAS_W}" height="{CANVAS_H}" '
           f'viewBox="0 0 {CANVAS_W} {CANVAS_H}">',
           f'<rect width="{CANVAS_W}" height="{CANVAS_H}" fill="#e8efe0"/>']
for seg in segs:
    n = max(1, math.ceil(seg["len"] / CHUNK))
    clen = seg["len"] / n
    for i in range(n):
        preview.append(poly(seg, i * clen, (i + 1) * clen, SIDEWALK_OFFSET, SIDEWALK_W / 2, "#b9b6ad"))
        preview.append(poly(seg, i * clen, (i + 1) * clen, -SIDEWALK_OFFSET, SIDEWALK_W / 2, "#b9b6ad"))
        preview.append(poly(seg, i * clen, (i + 1) * clen, 0, ROAD_W / 2, "#4b4b4e"))
    t = 24.0
    while t + MARK_LEN <= seg["len"] - 24:
        preview.append(poly(seg, t, t + MARK_LEN, 0, MARK_W / 2, "#f2f2ea"))
        t += MARK_LEN + MARK_GAP
preview.append("</svg>")
PREVIEW_PATH.write_text("\n".join(preview), encoding="utf-8")

# ---------------------------------------------------------------------------
# 6. Report
# ---------------------------------------------------------------------------
print(f"segments: {len(segs)}  elements: {len(elements)}  textures: {len(textures)}")
print(f"ground tiles: {len(ground_tiles)}  roads: {sum(1 for e in elements if e['name'].startswith('Road'))}"
      f"  sidewalks: {sum(1 for e in elements if e['name'].startswith('Sidewalk'))}"
      f"  dashes: {sum(1 for e in elements if e['name'].startswith('Dash'))}")
print(f"model written : {OUT_PATH.name} ({OUT_PATH.stat().st_size / 1024:.0f} KB)")
print(f"preview written: {PREVIEW_PATH.name}")
print()
for s in segs:
    print(f"Street {s['index']:02d}: ({s['x1'] + CX:7.1f},{s['z1'] + CY:7.1f}) -> "
          f"({s['x2'] + CX:7.1f},{s['z2'] + CY:7.1f})  len {s['len']:6.1f}  rot {s['rot']:8.2f} deg")
