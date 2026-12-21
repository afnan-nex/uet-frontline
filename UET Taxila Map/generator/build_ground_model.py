#!/usr/bin/env python3
"""
Build UET_Taxila_Ground.bbmodel from Untitled/Map 1.svg + Untitled/Rectangle 90.svg.

Creates a flat, exact-silhouette university ground slab (Blockbench Free format)
with the Google Earth satellite image baked onto the top surface as a guide
texture, so buildings, roads, walls, and interior details (like classrooms) can
be modeled directly on top of it at y = 0 in Blockbench and exported to .glb.

Outputs:
  UET Taxila Map/UET_Taxila_Ground.bbmodel  : Blockbench Free-format project
  UET Taxila Map/ground_preview.png         : Top-down alignment verification image

Run from anywhere:  python3 "UET Taxila Map/generator/build_ground_model.py"
"""

import base64
import json
import math
import random
import re
import struct
import subprocess
import uuid
import zlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
import road_data

UNTITLED_DIR = ROOT / "Untitled"
MAP_SVG = UNTITLED_DIR / "Map 1.svg"
MAP_PNG = UNTITLED_DIR / "Map 1.png"
BOUNDARY_SVG = UNTITLED_DIR / "Rectangle 90.svg"

OUT_BBMODEL = ROOT / "UET_Taxila_Ground.bbmodel"
OUT_TEX_PNG = UNTITLED_DIR / "ground_satellite_guide.png"
OUT_PREVIEW = ROOT / "ground_preview.png"
OUT_ROADS_PREVIEW = ROOT / "roads_preview.png"

# Alignment offset of Rectangle 90.svg inside Map 1.png (1920 x 2454).
# Verified against campus boundary roads, Canal Link Rd, and Silk Rd.
OFFSET_X = 360
OFFSET_Y = 0
BOUNDARY_W = 1376
BOUNDARY_H = 2428

# Model dimensions (1 SVG unit = 1 model unit, centered at origin, top at y = 0).
SLAB_THICKNESS = 16.0   # 1 Minecraft block thick slab below y = 0
CURB_HEIGHT = 2.0       # Optional raised boundary curb height (toggleable in outliner)
CURB_HALF_W = 1.5       # Optional boundary curb half-width

# Texture indices
TEX_SATELLITE = 0
TEX_EARTH = 1
TEX_CURB = 2
TEX_ASPHALT = 3
TEX_CONCRETE = 4
TEX_PAINT = 5
TEX_ISLAND_GRASS = 6


def r(v: float) -> float:
    v = round(v, 3)
    return 0.0 if v == 0 else v


# ---------------------------------------------------------------------------
# 1. Extract Map 1.png from Map 1.svg if needed, then crop to boundary bounds
# ---------------------------------------------------------------------------
def ensure_map_png() -> None:
    if MAP_PNG.exists() and MAP_PNG.stat().st_size > 1_000_000:
        return
    svg_text = MAP_SVG.read_text(encoding="utf-8")
    m = re.search(r"data:image/png;base64,([^\"]+)", svg_text)
    if not m:
        raise RuntimeError(f"Could not find embedded PNG in {MAP_SVG}")
    MAP_PNG.write_bytes(base64.b64decode(m.group(1)))
    print(f"Extracted {MAP_PNG.name} ({MAP_PNG.stat().st_size / 1024:.0f} KB)")


def build_cropped_satellite_texture() -> tuple[bytes, int, int]:
    """Crop Map 1.png to the Rectangle 90.svg bounding box and optimize for Blockbench."""
    # Crop exact 1376x2428 region matching Rectangle 90.svg coordinates (0..1376, 0..2428).
    # Keep crisp 1376x2428 PNG resolution (or slightly quantized for fast Blockbench loading).
    crop_geom = f"{BOUNDARY_W}x{BOUNDARY_H}+{OFFSET_X}+{OFFSET_Y}"
    subprocess.run(
        [
            "magick",
            str(MAP_PNG),
            "-crop", crop_geom,
            "+repage",
            "-strip",
            "-define", "png:compression-level=9",
            str(OUT_TEX_PNG),
        ],
        check=True,
    )
    data = OUT_TEX_PNG.read_bytes()
    print(f"Cropped satellite guide texture: {BOUNDARY_W}x{BOUNDARY_H} ({len(data) / 1024:.0f} KB)")
    return data, BOUNDARY_W, BOUNDARY_H


# ---------------------------------------------------------------------------
# 2. Procedural PNG textures for earth slab sides/bottom and boundary curb
# ---------------------------------------------------------------------------
def make_png(width: int, height: int, pixels: list[tuple[int, int, int, int]]) -> bytes:
    raw = bytearray()
    for y in range(height):
        raw.append(0)  # filter type 0
        row_start = y * width
        for x in range(width):
            raw.extend(pixels[row_start + x])

    def chunk(tag: bytes, payload: bytes) -> bytes:
        crc = zlib.crc32(tag + payload) & 0xFFFFFFFF
        return struct.pack(">I", len(payload)) + tag + payload + struct.pack(">I", crc)

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    idat = zlib.compress(bytes(raw), 9)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", idat) + chunk(b"IEND", b"")


def earth_tex(size: int = 32) -> bytes:
    rng = random.Random(42)
    px = []
    for y in range(size):
        for x in range(size):
            # Subtle soil/sandstone strata matching Taxila region earth
            strata = 8 if (y // 4) % 2 == 0 else -6
            n = rng.randint(-12, 12) + strata
            if y < 3:
                # Slight grassy/dusty top lip
                c = (max(0, min(255, 118 + n)), max(0, min(255, 126 + n)), max(0, min(255, 86 + n)), 255)
            else:
                c = (max(0, min(255, 126 + n)), max(0, min(255, 102 + n)), max(0, min(255, 78 + n)), 255)
            px.append(c)
    return make_png(size, size, px)


def curb_tex(size: int = 16) -> bytes:
    rng = random.Random(7)
    px = []
    for y in range(size):
        for x in range(size):
            n = rng.randint(-8, 8)
            # Subtle high-visibility sandstone/red border marker
            px.append((max(0, min(255, 210 + n)), max(0, min(255, 70 + n)), max(0, min(255, 55 + n)), 255))
    return make_png(size, size, px)


def asphalt_tex(size: int = 32) -> bytes:
    rng = random.Random(101)
    px = []
    for y in range(size):
        for x in range(size):
            n = rng.randint(-11, 11)
            v = max(0, min(255, 62 + n))
            px.append((v, v + 1, v + 4, 255))
    return make_png(size, size, px)


def concrete_tex(size: int = 16) -> bytes:
    rng = random.Random(202)
    px = []
    for y in range(size):
        for x in range(size):
            joint = -14 if (x == 0 or y == 0) else 0
            n = rng.randint(-7, 7) + joint
            v = max(0, min(255, 178 + n))
            px.append((v, v - 2, v - 6, 255))
    return make_png(size, size, px)


def paint_tex(size: int = 16) -> bytes:
    rng = random.Random(303)
    px = []
    for _ in range(size * size):
        n = rng.randint(-5, 5)
        px.append((max(0, min(255, 240 + n)), max(0, min(255, 238 + n)), max(0, min(255, 228 + n)), 255))
    return make_png(size, size, px)


def grass_tex(size: int = 32) -> bytes:
    rng = random.Random(404)
    px = []
    for _ in range(size * size):
        n = rng.randint(-14, 14)
        px.append((max(0, min(255, 78 + n)), max(0, min(255, 128 + n)), max(0, min(255, 64 + n)), 255))
    return make_png(size, size, px)


# ---------------------------------------------------------------------------
# 3. Parse Rectangle 90.svg and extract clean outer polygon
# ---------------------------------------------------------------------------
def parse_boundary_polygon(svg_path: Path) -> list[tuple[float, float]]:
    text = svg_path.read_text(encoding="utf-8")
    m = re.search(r'd="([^"]+)"', text)
    if not m:
        raise RuntimeError(f"No <path d=...> found in {svg_path}")
    tokens = re.findall(r"[MLZ]|-?\d*\.?\d+(?:e-?\d+)?", m.group(1))
    pts: list[tuple[float, float]] = []
    i = 0
    while i < len(tokens):
        if tokens[i] in ("M", "L"):
            pts.append((float(tokens[i + 1]), float(tokens[i + 2])))
            i += 3
        else:
            i += 1

    # Rectangle 90.svg is a thin stroke converted to a filled double-traced path.
    # Indices 0..72 trace the perimeter around to (854.829, 2310.0), and index 153
    # closes the small notch back to the start (863.992, 2425.48).
    poly = pts[:73] + [pts[153]]

    # Remove consecutive duplicate / near-zero-length points
    cleaned: list[tuple[float, float]] = []
    for p in poly:
        if not cleaned or math.hypot(p[0] - cleaned[-1][0], p[1] - cleaned[-1][1]) > 0.5:
            cleaned.append(p)
    if len(cleaned) > 2 and math.hypot(cleaned[0][0] - cleaned[-1][0], cleaned[0][1] - cleaned[-1][1]) < 0.5:
        cleaned.pop()

    # Ensure counter-clockwise winding in (x, y) screen coords? Compute signed area.
    area2 = sum(
        cleaned[k][0] * cleaned[(k + 1) % len(cleaned)][1]
        - cleaned[(k + 1) % len(cleaned)][0] * cleaned[k][1]
        for k in range(len(cleaned))
    )
    # In screen coords (x right, y down), negative area2 => CCW visually (CW mathematically).
    # For 3D (x right, z down/south, y up), we want top face normal = (0, +1, 0),
    # which means winding in (x, z) should give cross((b-a), (c-a)).y > 0 => area2 < 0!
    if area2 > 0:
        cleaned.reverse()

    return cleaned


# ---------------------------------------------------------------------------
# 4. Ear-clipping triangulation (handles arbitrary simple concave polygons)
# ---------------------------------------------------------------------------
def cross2(a, b, c) -> float:
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def point_in_tri(p, a, b, c) -> bool:
    # Works for clockwise orientation in (x, z) where cross2(a, b, c) <= 0
    c1 = cross2(a, b, p)
    c2 = cross2(b, c, p)
    c3 = cross2(c, a, p)
    return c1 <= 1e-9 and c2 <= 1e-9 and c3 <= 1e-9


def ear_clip(poly: list[tuple[float, float]]) -> list[tuple[int, int, int]]:
    """Triangulate simple polygon whose signed area2 < 0 (top-up winding in X,Z)."""
    indices = list(range(len(poly)))
    tris: list[tuple[int, int, int]] = []
    guard = 0
    max_iters = len(poly) * len(poly) + 100
    while len(indices) > 3 and guard < max_iters:
        guard += 1
        ear_found = False
        m = len(indices)
        for i in range(m):
            i_prev = indices[(i - 1) % m]
            i_curr = indices[i]
            i_next = indices[(i + 1) % m]
            a, b, c = poly[i_prev], poly[i_curr], poly[i_next]
            # Must be convex corner (for area2 < 0, convex has cross2(a, b, c) < 0)
            if cross2(a, b, c) >= -1e-6:
                continue
            # No other vertex strictly inside triangle
            if any(
                idx not in (i_prev, i_curr, i_next) and point_in_tri(poly[idx], a, b, c)
                for idx in indices
            ):
                continue
            tris.append((i_prev, i_curr, i_next))
            indices.pop(i)
            ear_found = True
            break
        if not ear_found:
            raise RuntimeError(f"Ear clipping stalled with {len(indices)} vertices remaining")
    if len(indices) == 3:
        tris.append((indices[0], indices[1], indices[2]))
    return tris


# ---------------------------------------------------------------------------
# 5. Build Blockbench Free-format .bbmodel
# ---------------------------------------------------------------------------
def texture_entry(name: str, w: int, h: int, png: bytes, tex_id: int, particle: bool = False) -> dict:
    return {
        "path": "",
        "name": name,
        "folder": "",
        "namespace": "",
        "id": str(tex_id),
        "width": w,
        "height": h,
        "uv_width": w,
        "uv_height": h,
        "particle": particle,
        "layers_enabled": False,
        "sync_to_project": "",
        "render_mode": "default",
        "render_sides": "auto",
        "frame_time": 1,
        "frame_order_type": "loop",
        "frame_order": "",
        "frame_interpolate": False,
        "visible": True,
        "internal": True,
        "saved": False,
        "uuid": str(uuid.uuid4()),
        "relative_path": "",
        "source": "data:image/png;base64," + base64.b64encode(png).decode("ascii"),
    }


def make_group(name: str, children: list, color: int = 0, visibility: bool = True, is_open: bool = True) -> dict:
    return {
        "name": name,
        "origin": [0, 0, 0],
        "color": color,
        "uuid": str(uuid.uuid4()),
        "export": True,
        "mirror_uv": False,
        "isOpen": is_open,
        "locked": False,
        "visibility": visibility,
        "autouv": 0,
        "children": children,
    }


def build_ground_mesh(poly: list[tuple[float, float]], tris: list[tuple[int, int, int]]) -> dict:
    """Create a single Blockbench mesh element for the exact-outline ground slab."""
    cx = BOUNDARY_W / 2.0
    cz = BOUNDARY_H / 2.0
    n = len(poly)

    vertices: dict[str, list[float]] = {}
    top_keys: list[str] = []
    bot_keys: list[str] = []

    for i, (sx, sy) in enumerate(poly):
        tk = f"t{i}"
        bk = f"b{i}"
        top_keys.append(tk)
        bot_keys.append(bk)
        vertices[tk] = [r(sx - cx), 0.0, r(sy - cz)]
        vertices[bk] = [r(sx - cx), r(-SLAB_THICKNESS), r(sy - cz)]

    faces: dict[str, dict] = {}

    # Top faces (normal +Y) with exact 1:1 satellite guide UV mapping.
    # Blockbench mesh UV coordinates are in texture pixels (0..uv_width, 0..uv_height).
    for idx, (a, b, c) in enumerate(tris):
        va, vb, vc = top_keys[a], top_keys[b], top_keys[c]
        faces[f"top_{idx}"] = {
            "uv": {
                va: [r(poly[a][0]), r(poly[a][1])],
                vb: [r(poly[b][0]), r(poly[b][1])],
                vc: [r(poly[c][0]), r(poly[c][1])],
            },
            "vertices": [va, vb, vc],
            "texture": TEX_SATELLITE,
        }

    # Bottom faces (normal -Y) textured with earth slab texture.
    for idx, (a, b, c) in enumerate(tris):
        va, vb, vc = bot_keys[a], bot_keys[c], bot_keys[b]
        faces[f"bot_{idx}"] = {
            "uv": {
                va: [0.0, 0.0],
                vb: [32.0, 0.0],
                vc: [16.0, 32.0],
            },
            "vertices": [va, vb, vc],
            "texture": TEX_EARTH,
        }

    # Perimeter vertical side walls (from y = 0 down to y = -SLAB_THICKNESS)
    for i in range(n):
        j = (i + 1) % n
        t0, t1 = top_keys[i], top_keys[j]
        b0, b1 = bot_keys[i], bot_keys[j]
        edge_len = math.hypot(poly[j][0] - poly[i][0], poly[j][1] - poly[i][1])
        u_span = r(min(32.0, max(4.0, edge_len / 2.0)))
        faces[f"side_{i}"] = {
            "uv": {
                t0: [0.0, 0.0],
                b0: [0.0, 32.0],
                b1: [u_span, 32.0],
                t1: [u_span, 0.0],
            },
            "vertices": [t0, b0, b1, t1],
            "texture": TEX_EARTH,
        }

    return {
        "name": "UET University Ground Slab",
        "color": 3,
        "origin": [0, 0, 0],
        "rotation": [0, 0, 0],
        "visibility": True,
        "locked": False,
        "render_order": "default",
        "allow_mirror_modeling": True,
        "export": True,
        "vertices": vertices,
        "faces": faces,
        "type": "mesh",
        "uuid": str(uuid.uuid4()),
    }


def build_boundary_curb_cubes(poly: list[tuple[float, float]]) -> list[dict]:
    """Optional toggleable perimeter curb outline cubes for easy editing reference."""
    cx = BOUNDARY_W / 2.0
    cz = BOUNDARY_H / 2.0
    curb_faces = {
        side: {"uv": [0, 0, 16, 16], "texture": TEX_CURB}
        for side in ("north", "east", "south", "west", "up", "down")
    }
    cubes = []
    n = len(poly)
    for i in range(n):
        x0, z0 = poly[i][0] - cx, poly[i][1] - cz
        x1, z1 = poly[(i + 1) % n][0] - cx, poly[(i + 1) % n][1] - cz
        dx, dz = x1 - x0, z1 - z0
        length = math.hypot(dx, dz)
        if length < 1.0:
            continue
        rot_y = -math.degrees(math.atan2(dz, dx))
        cubes.append({
            "name": f"Boundary {i + 1:02d}",
            "box_uv": False,
            "rescale": False,
            "locked": False,
            "light_emission": 0,
            "render_order": "default",
            "allow_mirror_modeling": True,
            "from": [r(x0), 0.0, r(z0 - CURB_HALF_W)],
            "to": [r(x0 + length), r(CURB_HEIGHT), r(z0 + CURB_HALF_W)],
            "autouv": 0,
            "color": 1,
            "origin": [r(x0), 0.0, r(z0)],
            "rotation": [0, r(rot_y), 0],
            "faces": curb_faces,
            "type": "cube",
            "uuid": str(uuid.uuid4()),
        })
    return cubes


def build_road_elements() -> tuple[list[dict], list[dict]]:
    """Build road asphalt slabs, curbs, center dashes, and Gate 1 roundabout."""
    cx = BOUNDARY_W / 2.0
    cz = BOUNDARY_H / 2.0

    def faces_all(tex_id: int, uw: float = 16.0, uh: float = 16.0) -> dict:
        return {
            side: {"uv": [0, 0, uw, uh], "texture": tex_id}
            for side in ("north", "east", "south", "west", "up", "down")
        }

    asphalt_faces = faces_all(TEX_ASPHALT, 32, 32)
    curb_faces = faces_all(TEX_CONCRETE, 16, 16)
    dash_faces = faces_all(TEX_PAINT, 16, 16)
    island_faces = faces_all(TEX_ISLAND_GRASS, 32, 32)

    height_by_kind = {
        "avenue": 0.50,
        "primary": 0.42,
        "secondary": 0.36,
        "colony": 0.30,
    }
    color_by_kind = {
        "avenue": 1,
        "primary": 7,
        "secondary": 2,
        "colony": 6,
    }

    all_elements: list[dict] = []
    buckets: dict[str, list[dict]] = {
        "avenue": [],
        "primary": [],
        "secondary": [],
        "colony": [],
    }

    def add_oriented_cube(name: str, x0: float, z0: float, x1: float, z1: float,
                          y0: float, y1: float, half_w: float, faces: dict, color: int,
                          extra_len: float = 0.0) -> dict:
        dx, dz = x1 - x0, z1 - z0
        length = math.hypot(dx, dz)
        rot_y = -math.degrees(math.atan2(dz, dx))
        cube = {
            "name": name,
            "box_uv": False,
            "rescale": False,
            "locked": False,
            "light_emission": 0,
            "render_order": "default",
            "allow_mirror_modeling": True,
            "from": [r(x0 - extra_len), r(y0), r(z0 - half_w)],
            "to": [r(x0 + length + extra_len), r(y1), r(z0 + half_w)],
            "autouv": 0,
            "color": color,
            "origin": [r(x0), r(y0), r(z0)],
            "rotation": [0, r(rot_y), 0],
            "faces": faces,
            "type": "cube",
            "uuid": str(uuid.uuid4()),
        }
        all_elements.append(cube)
        return cube

    for r_idx, rd in enumerate(road_data.ROADS):
        kind = rd["kind"]
        width = float(rd["width"])
        half_w = width / 2.0
        top_y = height_by_kind[kind] + (r_idx % 8) * 0.002  # prevent coplanar z-fighting
        pts = rd["points"]
        seg_uuids: list[str] = []

        for i in range(len(pts) - 1):
            x0, z0 = pts[i][0] - cx, pts[i][1] - cz
            x1, z1 = pts[i + 1][0] - cx, pts[i + 1][1] - cz
            dx, dz = x1 - x0, z1 - z0
            seg_len = math.hypot(dx, dz)
            if seg_len < 1.0:
                continue

            # Small overlap at bends keeps corners seamlessly filled
            overlap = min(half_w * 0.45, 4.0)
            slab = add_oriented_cube(
                f"{rd['name']} {i + 1:02d}",
                x0, z0, x1, z1, 0.0, top_y, half_w,
                asphalt_faces, color_by_kind[kind], extra_len=overlap,
            )
            seg_uuids.append(slab["uuid"])

            # Add raised concrete curbs + center median/dashes on main boulevard & primary roads
            if kind in ("avenue", "primary"):
                nx, nz = -dz / seg_len, dx / seg_len
                curb_w = 1.6 if kind == "avenue" else 1.2
                curb_h = top_y + (0.45 if kind == "avenue" else 0.30)
                for side_name, sign in (("L", 1.0), ("R", -1.0)):
                    off = (half_w + curb_w / 2.0) * sign
                    c_cube = add_oriented_cube(
                        f"{rd['name']} Curb {side_name} {i + 1:02d}",
                        x0 + nx * off, z0 + nz * off, x1 + nx * off, z1 + nz * off,
                        0.0, curb_h, curb_w / 2.0, curb_faces, 5, extra_len=0.0,
                    )
                    seg_uuids.append(c_cube["uuid"])

                # Dashed center lane markings (or solid median divider for Gate 1 boulevard)
                if kind == "avenue":
                    med = add_oriented_cube(
                        f"{rd['name']} Median {i + 1:02d}",
                        x0, z0, x1, z1, top_y, top_y + 0.25, 0.85,
                        dash_faces, 2, extra_len=0.0,
                    )
                    seg_uuids.append(med["uuid"])
                elif seg_len >= 40.0:
                    dash_len, dash_gap = 12.0, 18.0
                    t = 12.0
                    di = 0
                    while t + dash_len <= seg_len - 12.0:
                        di += 1
                        f0, f1 = t / seg_len, (t + dash_len) / seg_len
                        d_cube = add_oriented_cube(
                            f"{rd['name']} Dash {i + 1:02d}.{di:02d}",
                            x0 + dx * f0, z0 + dz * f0, x0 + dx * f1, z0 + dz * f1,
                            top_y, top_y + 0.08, 0.6, dash_faces, 2, extra_len=0.0,
                        )
                        seg_uuids.append(d_cube["uuid"])
                        t += dash_len + dash_gap

        buckets[kind].append(make_group(rd["name"], seg_uuids, color=color_by_kind[kind], is_open=False))

    # Gate 1 Roundabout (ring mesh + grassy central island mesh)
    for rb in road_data.ROUNDABOUTS:
        rcx, rcz = rb["cx"] - cx, rb["cy"] - cz
        ro, ri = rb["outer_r"], rb["inner_r"]
        segs = rb["segments"]
        verts: dict[str, list[float]] = {}
        faces: dict[str, dict] = {}
        y_ring = 0.52

        for i in range(segs):
            ang = 2.0 * math.pi * i / segs
            ca, sa = math.cos(ang), math.sin(ang)
            verts[f"ot{i}"] = [r(rcx + ca * ro), y_ring, r(rcz + sa * ro)]
            verts[f"ob{i}"] = [r(rcx + ca * ro), 0.0, r(rcz + sa * ro)]
            verts[f"it{i}"] = [r(rcx + ca * ri), y_ring, r(rcz + sa * ri)]
            verts[f"ib{i}"] = [r(rcx + ca * ri), 0.0, r(rcz + sa * ri)]

        for i in range(segs):
            j = (i + 1) % segs
            # Top ring quad (outward +Y)
            faces[f"rt_{i}"] = {
                "vertices": [f"it{i}", f"ot{i}", f"ot{j}", f"it{j}"],
                "uv": {f"it{i}": [0, 0], f"ot{i}": [16, 0], f"ot{j}": [16, 16], f"it{j}": [0, 16]},
                "texture": TEX_ASPHALT,
            }
            # Outer side wall
            faces[f"ro_{i}"] = {
                "vertices": [f"ot{i}", f"ob{i}", f"ob{j}", f"ot{j}"],
                "uv": {f"ot{i}": [0, 0], f"ob{i}": [0, 8], f"ob{j}": [16, 8], f"ot{j}": [16, 0]},
                "texture": TEX_CONCRETE,
            }

        ring_mesh = {
            "name": f"{rb['name']} Asphalt",
            "color": 1,
            "origin": [0, 0, 0],
            "rotation": [0, 0, 0],
            "visibility": True,
            "locked": False,
            "render_order": "default",
            "allow_mirror_modeling": True,
            "export": True,
            "vertices": verts,
            "faces": faces,
            "type": "mesh",
            "uuid": str(uuid.uuid4()),
        }
        all_elements.append(ring_mesh)

        # Central green island cylinder
        iv: dict[str, list[float]] = {"tc": [r(rcx), 1.1, r(rcz)]}
        ifa: dict[str, dict] = {}
        for i in range(segs):
            ang = 2.0 * math.pi * i / segs
            ca, sa = math.cos(ang), math.sin(ang)
            iv[f"t{i}"] = [r(rcx + ca * ri), 1.1, r(rcz + sa * ri)]
            iv[f"b{i}"] = [r(rcx + ca * ri), 0.0, r(rcz + sa * ri)]
        for i in range(segs):
            j = (i + 1) % segs
            ifa[f"top_{i}"] = {
                "vertices": ["tc", f"t{j}", f"t{i}"],
                "uv": {"tc": [16, 16], f"t{j}": [32, 16], f"t{i}": [16, 32]},
                "texture": TEX_ISLAND_GRASS,
            }
            ifa[f"side_{i}"] = {
                "vertices": [f"t{i}", f"b{i}", f"b{j}", f"t{j}"],
                "uv": {f"t{i}": [0, 0], f"b{i}": [0, 8], f"b{j}": [16, 8], f"t{j}": [16, 0]},
                "texture": TEX_CONCRETE,
            }

        island_mesh = {
            "name": f"{rb['name']} Island",
            "color": 3,
            "origin": [0, 0, 0],
            "rotation": [0, 0, 0],
            "visibility": True,
            "locked": False,
            "render_order": "default",
            "allow_mirror_modeling": True,
            "export": True,
            "vertices": iv,
            "faces": ifa,
            "type": "mesh",
            "uuid": str(uuid.uuid4()),
        }
        all_elements.append(island_mesh)
        buckets["avenue"].append(
            make_group(rb["name"], [ring_mesh["uuid"], island_mesh["uuid"]], color=1, is_open=False)
        )

    road_groups = [
        make_group("Main Boulevard & Roundabout", buckets["avenue"], color=1, is_open=True),
        make_group("Primary Campus Roads", buckets["primary"], color=7, is_open=False),
        make_group("Secondary & Hostel Roads", buckets["secondary"], color=2, is_open=False),
        make_group("Residential Colony Streets", buckets["colony"], color=6, is_open=False),
    ]
    return all_elements, road_groups


def render_roads_preview(poly: list[tuple[float, float]]) -> None:
    """Render top-down preview showing the ground slab + mapped 3D roads."""
    path_d = "M " + " L ".join(f"{x:.1f},{y:.1f}" for x, y in poly) + " Z"
    mask_svg = f"""<svg width="{BOUNDARY_W}" height="{BOUNDARY_H}" viewBox="0 0 {BOUNDARY_W} {BOUNDARY_H}" xmlns="http://www.w3.org/2000/svg">
  <rect width="{BOUNDARY_W}" height="{BOUNDARY_H}" fill="black"/>
  <path d="{path_d}" fill="white"/>
</svg>"""
    ov_parts = [f'<path d="{path_d}" fill="none" stroke="#e04b3a" stroke-width="6"/>']
    for rd in road_data.ROADS:
        pts_s = " ".join(f"{x:.1f},{y:.1f}" for x, y in rd["points"])
        w = rd["width"]
        ov_parts.append(
            f'<polyline points="{pts_s}" fill="none" stroke="#b9b6ad" stroke-width="{w + 2.8:.1f}" '
            f'stroke-linecap="round" stroke-linejoin="round" opacity="0.95"/>'
        )
        ov_parts.append(
            f'<polyline points="{pts_s}" fill="none" stroke="#3c3f44" stroke-width="{w:.1f}" '
            f'stroke-linecap="round" stroke-linejoin="round"/>'
        )
        if rd["kind"] == "avenue":
            ov_parts.append(
                f'<polyline points="{pts_s}" fill="none" stroke="#f0eee4" stroke-width="2.0" '
                f'stroke-linecap="round" stroke-linejoin="round"/>'
            )
        elif rd["kind"] == "primary":
            ov_parts.append(
                f'<polyline points="{pts_s}" fill="none" stroke="#f0eee4" stroke-width="1.4" '
                f'stroke-dasharray="12 18" stroke-linecap="butt" stroke-linejoin="round"/>'
            )
    for rb in road_data.ROUNDABOUTS:
        ov_parts.append(f'<circle cx="{rb["cx"]}" cy="{rb["cy"]}" r="{rb["outer_r"] + 1.5}" fill="#b9b6ad"/>')
        ov_parts.append(f'<circle cx="{rb["cx"]}" cy="{rb["cy"]}" r="{rb["outer_r"]}" fill="#3c3f44"/>')
        ov_parts.append(f'<circle cx="{rb["cx"]}" cy="{rb["cy"]}" r="{rb["inner_r"]}" fill="#4e8040"/>')

    ov_svg = f"""<svg width="{BOUNDARY_W}" height="{BOUNDARY_H}" viewBox="0 0 {BOUNDARY_W} {BOUNDARY_H}" xmlns="http://www.w3.org/2000/svg">
  {"".join(ov_parts)}
</svg>"""
    Path("/tmp/uet_rmask.svg").write_text(mask_svg, encoding="utf-8")
    Path("/tmp/uet_rov.svg").write_text(ov_svg, encoding="utf-8")
    subprocess.run(["rsvg-convert", "/tmp/uet_rmask.svg", "-o", "/tmp/uet_rmask.png"], check=True)
    subprocess.run(["rsvg-convert", "/tmp/uet_rov.svg", "-o", "/tmp/uet_rov.png"], check=True)
    subprocess.run(
        [
            "magick",
            "(", str(OUT_TEX_PNG), "/tmp/uet_rmask.png", "-alpha", "off", "-compose", "CopyOpacity", "-composite", ")",
            "/tmp/uet_rov.png", "-compose", "Over", "-composite",
            "-background", "#1e242b", "-alpha", "remove", "-alpha", "off",
            "-resize", "800x1412",
            str(OUT_ROADS_PREVIEW),
        ],
        check=True,
    )
    print(f"Roads preview written: {OUT_ROADS_PREVIEW.name} ({OUT_ROADS_PREVIEW.stat().st_size / 1024:.0f} KB)")


def render_preview(poly: list[tuple[float, float]]) -> None:
    """Render a top-down PNG preview showing the exact cut-out ground texture + boundary."""
    path_d = "M " + " L ".join(f"{x:.1f},{y:.1f}" for x, y in poly) + " Z"
    mask_svg = f"""<svg width="{BOUNDARY_W}" height="{BOUNDARY_H}" viewBox="0 0 {BOUNDARY_W} {BOUNDARY_H}" xmlns="http://www.w3.org/2000/svg">
  <rect width="{BOUNDARY_W}" height="{BOUNDARY_H}" fill="black"/>
  <path d="{path_d}" fill="white"/>
</svg>"""
    border_svg = f"""<svg width="{BOUNDARY_W}" height="{BOUNDARY_H}" viewBox="0 0 {BOUNDARY_W} {BOUNDARY_H}" xmlns="http://www.w3.org/2000/svg">
  <path d="{path_d}" fill="none" stroke="#e04b3a" stroke-width="6"/>
</svg>"""
    mask_svg_path = Path("/tmp/uet_ground_mask.svg")
    mask_png_path = Path("/tmp/uet_ground_mask.png")
    border_svg_path = Path("/tmp/uet_ground_border.svg")
    border_png_path = Path("/tmp/uet_ground_border.png")

    mask_svg_path.write_text(mask_svg, encoding="utf-8")
    border_svg_path.write_text(border_svg, encoding="utf-8")

    subprocess.run(["rsvg-convert", str(mask_svg_path), "-o", str(mask_png_path)], check=True)
    subprocess.run(["rsvg-convert", str(border_svg_path), "-o", str(border_png_path)], check=True)

    # Composite satellite texture masked to boundary onto dark neutral background + red border
    subprocess.run(
        [
            "magick",
            "(", str(OUT_TEX_PNG), str(mask_png_path), "-alpha", "off", "-compose", "CopyOpacity", "-composite", ")",
            str(border_png_path), "-compose", "Over", "-composite",
            "-background", "#1e242b", "-alpha", "remove", "-alpha", "off",
            "-resize", "800x1412",
            str(OUT_PREVIEW),
        ],
        check=True,
    )
    print(f"Preview written: {OUT_PREVIEW.name} ({OUT_PREVIEW.stat().st_size / 1024:.0f} KB)")


def main() -> None:
    ensure_map_png()
    sat_png, sat_w, sat_h = build_cropped_satellite_texture()
    poly = parse_boundary_polygon(BOUNDARY_SVG)
    tris = ear_clip(poly)
    print(f"Boundary polygon: {len(poly)} vertices, {len(tris)} triangles")

    ground_mesh = build_ground_mesh(poly, tris)
    curb_cubes = build_boundary_curb_cubes(poly)
    road_elements, road_groups = build_road_elements()

    elements = [ground_mesh] + curb_cubes + road_elements

    outliner = [
        make_group(
            "Ground",
            [
                make_group("University Ground Slab", [ground_mesh["uuid"]], color=3, visibility=True, is_open=True),
                make_group("Boundary Curb (Guide)", [c["uuid"] for c in curb_cubes], color=1, visibility=True, is_open=False),
            ],
            color=3,
            visibility=True,
            is_open=True,
        ),
        make_group("Roads & Walkways", road_groups, color=7, visibility=True, is_open=True),
        make_group("Buildings", [], color=4, visibility=True, is_open=True),
        make_group("Props & Interiors", [], color=6, visibility=True, is_open=True),
    ]

    textures = [
        texture_entry("uet_satellite_guide.png", sat_w, sat_h, sat_png, TEX_SATELLITE, particle=True),
        texture_entry("taxila_earth.png", 32, 32, earth_tex(32), TEX_EARTH),
        texture_entry("boundary_curb.png", 16, 16, curb_tex(16), TEX_CURB),
        texture_entry("road_asphalt.png", 32, 32, asphalt_tex(32), TEX_ASPHALT),
        texture_entry("road_concrete_curb.png", 16, 16, concrete_tex(16), TEX_CONCRETE),
        texture_entry("road_marking.png", 16, 16, paint_tex(16), TEX_PAINT),
        texture_entry("roundabout_grass.png", 32, 32, grass_tex(32), TEX_ISLAND_GRASS),
    ]

    doc = {
        "meta": {
            "format_version": "4.10",
            "model_format": "free",
            "box_uv": False,
        },
        "name": "UET Taxila Campus Map",
        "model_identifier": "uet_taxila_campus_map",
        "variable_placeholders": "",
        "variable_placeholder_buttons": [],
        "timeline_setups": [],
        "unhandled_root_fields": {},
        "resolution": {"width": sat_w, "height": sat_h},
        "elements": elements,
        "outliner": outliner,
        "textures": textures,
    }

    # Verify every element is referenced in outliner exactly once
    def collect_ids(node, acc):
        if isinstance(node, str):
            acc.append(node)
        elif isinstance(node, list):
            for ch in node:
                collect_ids(ch, acc)
        elif isinstance(node, dict):
            for ch in node.get("children", []):
                collect_ids(ch, acc)
        return acc

    refs = collect_ids(outliner, [])
    elem_ids = [e["uuid"] for e in elements]
    assert sorted(refs) == sorted(elem_ids), "Outliner mismatch!"

    print(f"Road elements: {len(road_elements)} ({len(road_data.ROADS)} roads + {len(road_data.ROUNDABOUTS)} roundabout)")
    OUT_BBMODEL.write_text(json.dumps(doc, separators=(",", ":")), encoding="utf-8")
    print(f"Model written: {OUT_BBMODEL.name} ({OUT_BBMODEL.stat().st_size / (1024 * 1024):.2f} MB)")

    render_preview(poly)
    render_roads_preview(poly)


if __name__ == "__main__":
    main()
