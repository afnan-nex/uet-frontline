#!/usr/bin/env python3
"""
Detailed, photo-accurate Blockbench + Sculta generator for UET Taxila Gate 1 (Main Entrance).

Matches real reference photos in ./pics/:
  - Cool grey parabolic concrete arch spanning both lanes & central island
  - Iconic winged/butterfly crown crest with UET Taxila circular emblem & diamond cutouts
  - Curved arch signboard: "UNIVERSITY OF ENGINEERING & TECHNOLOGY TAXILA"
  - Central 4-column concrete canopy pavilion with central gable peak
  - Enterable red-brick central guardhouse (open West/East doorways, front service window, interior counter & chair)
  - Flanking red-brick piers with arched white jali lattice screens
  - Outer grey concrete pedestrian gate portals with diamond-cutout gable pediments
  - Front portable white/red security booth, raised red-white boom barrier, stone wing walls & "UET TAXILA" wall sign
"""

import json
import math
import struct
import subprocess
import sys
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent
GEN_DIR = HERE.parent.parent.parent / "generator"
sys.path.insert(0, str(GEN_DIR))
import build_campus_buildings as bcb

OUT_DIR = HERE
SLUG = "gate_1_main_entrance"
TITLE = "Gate 1 (Main Entrance)"

# Texture indices
(
    T_CONCRETE,
    T_BRICK,
    T_STONE,
    T_JALI,
    T_ASPHALT,
    T_CURB,
    T_WOOD,
    T_GLASS,
    T_SIGN_ARCH,
    T_SIGN_WALL,
    T_EMBLEM,
    T_BARRIER,
    T_WHITE,
    T_RED_ROOF,
) = range(14)


def jali_tex(size=32) -> bytes:
    px = []
    for y in range(size):
        for x in range(size):
            d = (x + y) % 8 == 0 or (x - y) % 8 == 0
            px.append((236, 238, 240, 255) if d else (64, 68, 74, 255))
    return bcb.make_png(size, size, px)


def curb_tex(size=32) -> bytes:
    px = []
    for y in range(size):
        for x in range(size):
            band = ((x + y) // 8) % 2 == 0
            px.append((226, 178, 34, 255) if band else (34, 34, 38, 255))
    return bcb.make_png(size, size, px)


def barrier_tex(size=32) -> bytes:
    px = []
    for y in range(size):
        for x in range(size):
            band = (x // 8) % 2 == 0
            px.append((204, 38, 38, 255) if band else (244, 244, 244, 255))
    return bcb.make_png(size, size, px)


def emblem_tex(size=64) -> bytes:
    for candidate in (
        OUT_DIR / "logo.png",
        OUT_DIR / "uet_logo.png",
        OUT_DIR / "pics" / "logo.png",
        OUT_DIR.parent.parent / "uettaxila_logo.png",
    ):
        if candidate.exists():
            return candidate.read_bytes()
    px = []
    cx = cy = size / 2.0 - 0.5
    for y in range(size):
        for x in range(size):
            dist = math.hypot(x - cx, y - cy)
            if dist > size * 0.47:
                px.append((154, 158, 162, 255))
            elif dist > size * 0.36:
                px.append((28, 92, 168, 255))
            elif dist > size * 0.28:
                px.append((244, 246, 250, 255))
            elif dist > size * 0.14:
                px.append((42, 128, 198, 255))
            else:
                px.append((236, 192, 54, 255))
    return bcb.make_png(size, size, px)


def render_svg_png(svg: str, w: int, h: int, tmp_name: str) -> bytes:
    svg_p = OUT_DIR / f".tmp_{tmp_name}.svg"
    png_p = OUT_DIR / f".tmp_{tmp_name}.png"
    svg_p.write_text(svg, encoding="utf-8")
    subprocess.run(["rsvg-convert", "-w", str(w), "-h", str(h), str(svg_p), "-o", str(png_p)], check=True)
    data = png_p.read_bytes()
    svg_p.unlink(missing_ok=True)
    png_p.unlink(missing_ok=True)
    return data


def arch_sign_tex() -> bytes:
    svg = """<svg width="2048" height="128" xmlns="http://www.w3.org/2000/svg">
      <rect width="2048" height="128" fill="#e6eaee"/>
      <rect x="4" y="4" width="2040" height="120" fill="none" stroke="#9aa2aa" stroke-width="4"/>
      <text x="1024" y="80" fill="#1a222d" font-size="44" font-weight="bold" font-family="sans-serif" text-anchor="middle" letter-spacing="3">UNIVERSITY OF ENGINEERING &amp; TECHNOLOGY TAXILA</text>
    </svg>"""
    return render_svg_png(svg, 2048, 128, "arch_sign")


def wall_sign_tex() -> bytes:
    svg = """<svg width="512" height="96" xmlns="http://www.w3.org/2000/svg">
      <rect width="512" height="96" fill="#18324c"/>
      <rect x="4" y="4" width="504" height="88" fill="none" stroke="#d8dce0" stroke-width="4"/>
      <text x="256" y="64" fill="#ffffff" font-size="44" font-weight="bold" font-family="sans-serif" text-anchor="middle" letter-spacing="4">UET TAXILA</text>
    </svg>"""
    return render_svg_png(svg, 512, 96, "wall_sign")


class GateBuilder:
    def __init__(self, emblem_w=64, emblem_h=64):
        self.elements = []
        self.emblem_w = emblem_w
        self.emblem_h = emblem_h
        self.sculta = ['units("meters")', f"# {TITLE} — UET Taxila (Photo-Accurate Rebuild)", ""]

    def box(self, name, cx, cy_min, cz, sx, sy, sz, tex=T_CONCRETE, color=0, rot=(0, 0, 0), group_hint="misc", uv_override=None):
        r = bcb.r
        if uv_override is not None:
            uv = list(uv_override)
        elif tex == T_SIGN_ARCH:
            uv = [0, 0, 2048, 128]
        elif tex == T_SIGN_WALL:
            uv = [0, 0, 512, 96]
        elif tex == T_EMBLEM:
            uv = [0, 0, self.emblem_w, self.emblem_h]
        elif tex in (T_BRICK, T_JALI, T_CURB, T_BARRIER):
            uv = [0, 0, 32, 32]
        else:
            uv = [0, 0, 16, 16]

        faces = {s: {"uv": list(uv), "texture": tex} for s in ("north", "east", "south", "west", "up", "down")}
        el = {
            "name": name,
            "box_uv": False,
            "rescale": False,
            "locked": False,
            "light_emission": 0,
            "render_order": "default",
            "allow_mirror_modeling": True,
            "from": [r(cx - sx / 2), r(cy_min), r(cz - sz / 2)],
            "to": [r(cx + sx / 2), r(cy_min + sy), r(cz + sz / 2)],
            "autouv": 0,
            "color": color,
            "origin": [r(cx), r(cy_min + sy / 2), r(cz)],
            "rotation": [r(rot[0]), r(rot[1]), r(rot[2])],
            "faces": faces,
            "type": "cube",
            "uuid": str(uuid.uuid4()),
        }
        self.elements.append(el)

        safe_id = "".join(c if c.isalnum() else "_" for c in name.lower()).strip("_")
        rgb_map = {
            T_CONCRETE: (0.60, 0.62, 0.64),
            T_BRICK: (0.58, 0.28, 0.20),
            T_STONE: (0.36, 0.35, 0.34),
            T_JALI: (0.90, 0.91, 0.92),
            T_ASPHALT: (0.27, 0.28, 0.31),
            T_CURB: (0.85, 0.68, 0.14),
            T_WOOD: (0.42, 0.27, 0.16),
            T_GLASS: (0.14, 0.19, 0.25),
            T_SIGN_ARCH: (0.84, 0.86, 0.88),
            T_SIGN_WALL: (0.10, 0.20, 0.30),
            T_EMBLEM: (0.12, 0.38, 0.68),
            T_BARRIER: (0.82, 0.20, 0.20),
            T_WHITE: (0.94, 0.94, 0.94),
            T_RED_ROOF: (0.72, 0.18, 0.16),
        }
        self.sculta.append(
            f'{safe_id} = box({r(sx)}, {r(sz)}, {r(sy)}) | align("z", "min", {r(cy_min)}) '
            f'| move({r(cx)}, {r(-cz)}, 0) | mat("m_{tex}", color={rgb_map[tex]}, roughness=0.84) '
            f'| group("{SLUG}/{group_hint}")'
        )
        return el["uuid"]


def build():
    emblem_bytes = emblem_tex(64)
    emblem_w, emblem_h = struct.unpack(">II", emblem_bytes[16:24])
    gb = GateBuilder(emblem_w, emblem_h)

    # =========================================================================
    # 1. GRAND PARABOLIC CONCRETE ARCHWAY & WINGED CREST
    # =========================================================================
    arch_ids = []

    # West Pier (X = -9.2, Z = 0, Y = 0..5.2) with upper rectangular cutout (Y = 3.4..4.4)
    arch_ids += [
        gb.box("Arch Pier West Lower", -9.2, 0.0, 0.0, 2.0, 3.4, 2.5, T_CONCRETE, 1, group_hint="arch"),
        gb.box("Arch Pier West Side L", -9.95, 3.4, 0.0, 0.5, 1.0, 2.5, T_CONCRETE, 1, group_hint="arch"),
        gb.box("Arch Pier West Side R", -8.45, 3.4, 0.0, 0.5, 1.0, 2.5, T_CONCRETE, 1, group_hint="arch"),
        gb.box("Arch Pier West Top", -9.2, 4.4, 0.0, 2.0, 0.8, 2.5, T_CONCRETE, 1, group_hint="arch"),
    ]

    # East Pier (X = +9.2, Z = 0, Y = 0..5.2) with security window (Y = 1.1..2.1) & upper cutout (Y = 3.4..4.4)
    arch_ids += [
        gb.box("Arch Pier East Base", 9.2, 0.0, 0.0, 2.0, 1.1, 2.5, T_CONCRETE, 1, group_hint="arch"),
        gb.box("Arch Pier East Win L", 8.45, 1.1, 0.0, 0.5, 1.0, 2.5, T_CONCRETE, 1, group_hint="arch"),
        gb.box("Arch Pier East Win R", 9.95, 1.1, 0.0, 0.5, 1.0, 2.5, T_CONCRETE, 1, group_hint="arch"),
        gb.box("Arch Pier East Win Glass", 9.2, 1.1, 0.0, 1.0, 1.0, 0.12, T_GLASS, 4, group_hint="arch"),
        gb.box("Arch Pier East Mid", 9.2, 2.1, 0.0, 2.0, 1.3, 2.5, T_CONCRETE, 1, group_hint="arch"),
        gb.box("Arch Pier East Cut L", 8.45, 3.4, 0.0, 0.5, 1.0, 2.5, T_CONCRETE, 1, group_hint="arch"),
        gb.box("Arch Pier East Cut R", 9.95, 3.4, 0.0, 0.5, 1.0, 2.5, T_CONCRETE, 1, group_hint="arch"),
        gb.box("Arch Pier East Top", 9.2, 4.4, 0.0, 2.0, 0.8, 2.5, T_CONCRETE, 1, group_hint="arch"),
    ]

    # Segmented Parabolic Arch (13 segments spanning X = -9.2 to +9.2, Y = 5.2 to 9.3)
    # + Curved Arch Signboard wrapped edge-to-edge along the front (+Z) face of all 13 segments!
    num_segs = 13
    span_x = 9.2
    y_spring = 5.15
    y_rise = 4.15
    for i in range(num_segs):
        t0 = -1.0 + 2.0 * (i / num_segs)
        t1 = -1.0 + 2.0 * ((i + 1) / num_segs)
        x0, x1 = t0 * span_x, t1 * span_x
        y0 = y_spring + y_rise * (1.0 - t0 * t0)
        y1 = y_spring + y_rise * (1.0 - t1 * t1)
        xm, ym = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
        chord_len = math.hypot(x1 - x0, y1 - y0)
        seg_len = chord_len + 0.35
        ang_deg = math.degrees(math.atan2(y1 - y0, x1 - x0))
        arch_ids.append(
            gb.box(
                f"Arch Rib Seg {i+1:02d}",
                xm, ym - 0.75, 0.0,
                seg_len, 1.5, 2.2,
                T_CONCRETE, 1, rot=(0, 0, ang_deg), group_hint="arch"
            )
        )
        u0 = round(i * (2048.0 / num_segs), 2)
        u1 = round((i + 1) * (2048.0 / num_segs), 2)
        arch_ids.append(
            gb.box(
                f"Arch Sign Seg {i+1:02d}",
                xm, ym - 0.48, 1.15,
                chord_len, 0.96, 0.06,
                T_SIGN_ARCH, 4, rot=(0, 0, ang_deg), group_hint="signage",
                uv_override=(u0, 0, u1, 128),
            )
        )

    # Iconic Winged Butterfly Crown Crest (Y = 9.5..12.3)
    arch_ids += [
        gb.box("Crest Center Base", 0.0, 9.6, 0.0, 3.6, 2.3, 0.9, T_CONCRETE, 2, group_hint="crest"),
        gb.box("UET Circular Emblem Front", 0.0, 10.15, 0.52, 1.35, 1.35, 0.14, T_EMBLEM, 4, group_hint="crest"),
        gb.box("UET Circular Emblem Rear", 0.0, 10.15, -0.52, 1.35, 1.35, 0.14, T_EMBLEM, 4, group_hint="crest"),
        # Vertical slit pillars flanking emblem
        gb.box("Crest Slit West 1", -1.15, 10.1, 0.0, 0.22, 1.1, 0.95, T_GLASS, 2, group_hint="crest"),
        gb.box("Crest Slit West 2", -1.60, 10.1, 0.0, 0.22, 1.1, 0.95, T_GLASS, 2, group_hint="crest"),
        gb.box("Crest Slit East 1", 1.15, 10.1, 0.0, 0.22, 1.1, 0.95, T_GLASS, 2, group_hint="crest"),
        gb.box("Crest Slit East 2", 1.60, 10.1, 0.0, 0.22, 1.1, 0.95, T_GLASS, 2, group_hint="crest"),
        # Swept trapezoidal wings (West & East)
        gb.box("Crest Wing West Main", -3.4, 9.75, 0.0, 4.4, 2.1, 0.75, T_CONCRETE, 2, rot=(0, 0, -14), group_hint="crest"),
        gb.box("Crest Wing East Main", 3.4, 9.75, 0.0, 4.4, 2.1, 0.75, T_CONCRETE, 2, rot=(0, 0, 14), group_hint="crest"),
    ]
    # 2x2 Diamond perforation accents on West & East wings
    for side, sx in (("West", -1), ("East", 1)):
        for dx, dy, idx in ((2.9, 11.15, 1), (3.6, 11.25, 2), (2.9, 10.55, 3), (3.6, 10.65, 4)):
            arch_ids.append(
                gb.box(f"Crest Diamond {side} {idx}", sx * dx, dy, 0.0, 0.34, 0.34, 0.85, T_GLASS, 2, rot=(0, 0, 45), group_hint="crest")
            )

    # =========================================================================
    # 2. CENTRAL GUARDHOUSE & 4-COLUMN CANOPY PAVILION (ENTERABLE!)
    # =========================================================================
    guard_ids = []

    # 4 Tall Grey Concrete Canopy Columns
    for cname, cx, cz in (
        ("Canopy Col NW", -2.35, -2.35),
        ("Canopy Col NE", 2.35, -2.35),
        ("Canopy Col SW", -2.35, 2.35),
        ("Canopy Col SE", 2.35, 2.35),
    ):
        guard_ids.append(gb.box(cname, cx, 0.0, cz, 0.55, 5.4, 0.55, T_CONCRETE, 1, group_hint="guardhouse"))

    # Canopy Perimeter & Criss-Cross Beams + Central Gable Peak
    guard_ids += [
        gb.box("Canopy Beam North", 0.0, 4.85, -2.35, 5.25, 0.60, 0.55, T_CONCRETE, 1, group_hint="guardhouse"),
        gb.box("Canopy Beam South", 0.0, 4.85, 2.35, 5.25, 0.60, 0.55, T_CONCRETE, 1, group_hint="guardhouse"),
        gb.box("Canopy Beam West", -2.35, 4.85, 0.0, 0.55, 0.60, 5.25, T_CONCRETE, 1, group_hint="guardhouse"),
        gb.box("Canopy Beam East", 2.35, 4.85, 0.0, 0.55, 0.60, 5.25, T_CONCRETE, 1, group_hint="guardhouse"),
        gb.box("Canopy Cross Rib NS", 0.0, 4.95, 0.0, 0.45, 0.50, 4.9, T_CONCRETE, 1, group_hint="guardhouse"),
        gb.box("Canopy Cross Rib WE", 0.0, 4.95, 0.0, 4.9, 0.50, 0.45, T_CONCRETE, 1, group_hint="guardhouse"),
        gb.box("Canopy Peak Tier 1", 0.0, 5.45, 0.0, 2.4, 0.45, 2.4, T_CONCRETE, 2, group_hint="guardhouse"),
        gb.box("Canopy Peak Tier 2", 0.0, 5.90, 0.0, 1.3, 0.45, 1.3, T_CONCRETE, 2, group_hint="guardhouse"),
        gb.box("Canopy Peak Apex", 0.0, 6.35, 0.0, 0.45, 0.35, 0.45, T_CONCRETE, 2, group_hint="guardhouse"),
    ]

    # Enterable Red-Brick Guard Cabin (3.4m x 3.6m, Y = 0..3.5, open W/E doorways!)
    guard_ids += [
        gb.box("Guard Cabin Floor Slab", 0.0, 0.0, 0.0, 3.6, 0.16, 3.8, T_CONCRETE, 7, group_hint="guardhouse"),
        gb.box("Guard Cabin Roof Slab", 0.0, 3.35, 0.0, 3.7, 0.25, 3.9, T_CONCRETE, 7, group_hint="guardhouse"),
        # Rear Wall (North, Z = -1.75)
        gb.box("Guard Cabin North Wall", 0.0, 0.16, -1.75, 3.4, 3.19, 0.25, T_BRICK, 0, group_hint="guardhouse"),
        # Front Wall (South, Z = +1.75) with open Service Window (X = -0.75..+0.75, Y = 1.15..2.25)
        gb.box("Guard Cabin Front Sill", 0.0, 0.16, 1.75, 3.4, 1.00, 0.25, T_BRICK, 0, group_hint="guardhouse"),
        gb.box("Guard Cabin Front Lintel", 0.0, 2.25, 1.75, 3.4, 1.10, 0.25, T_BRICK, 0, group_hint="guardhouse"),
        gb.box("Guard Cabin Front Pier W", -1.25, 1.16, 1.75, 0.9, 1.09, 0.25, T_BRICK, 0, group_hint="guardhouse"),
        gb.box("Guard Cabin Front Pier E", 1.25, 1.16, 1.75, 0.9, 1.09, 0.25, T_BRICK, 0, group_hint="guardhouse"),
        gb.box("Guard Cabin Service Window Frame", 0.0, 1.16, 1.75, 1.6, 0.08, 0.30, T_GLASS, 4, group_hint="guardhouse"),
        gb.box("Guard Cabin Front Plaque", 0.0, 2.45, 1.90, 1.35, 0.55, 0.08, T_SIGN_WALL, 4, group_hint="guardhouse"),
        gb.box("Guard Cabin Sconce W", -1.05, 2.15, 1.92, 0.18, 0.24, 0.14, T_WHITE, 5, group_hint="guardhouse"),
        gb.box("Guard Cabin Sconce E", 1.05, 2.15, 1.92, 0.18, 0.24, 0.14, T_WHITE, 5, group_hint="guardhouse"),
        # West Wall (X = -1.65) with OPEN Doorway (Z = -0.55..+0.55, Y = 0.16..2.35)
        gb.box("Guard Cabin West Wall N", -1.65, 0.16, -1.15, 0.25, 3.19, 1.2, T_BRICK, 0, group_hint="guardhouse"),
        gb.box("Guard Cabin West Wall S", -1.65, 0.16, 1.15, 0.25, 3.19, 1.2, T_BRICK, 0, group_hint="guardhouse"),
        gb.box("Guard Cabin West Door Lintel", -1.65, 2.35, 0.0, 0.25, 1.00, 1.1, T_BRICK, 0, group_hint="guardhouse"),
        # East Wall (X = +1.65) with OPEN Doorway (Z = -0.55..+0.55, Y = 0.16..2.35)
        gb.box("Guard Cabin East Wall N", 1.65, 0.16, -1.15, 0.25, 3.19, 1.2, T_BRICK, 0, group_hint="guardhouse"),
        gb.box("Guard Cabin East Wall S", 1.65, 0.16, 1.15, 0.25, 3.19, 1.2, T_BRICK, 0, group_hint="guardhouse"),
        gb.box("Guard Cabin East Door Lintel", 1.65, 2.35, 0.0, 0.25, 1.00, 1.1, T_BRICK, 0, group_hint="guardhouse"),
        # Interior Furniture (Counter, Chair, CCTV Monitor)
        gb.box("Guard Interior Counter", 0.0, 0.16, 1.15, 2.4, 0.92, 0.65, T_WOOD, 6, group_hint="interior"),
        gb.box("Guard Interior Chair Seat", 0.0, 0.16, 0.35, 0.55, 0.48, 0.55, T_GLASS, 6, group_hint="interior"),
        gb.box("Guard Interior Chair Back", 0.0, 0.64, 0.12, 0.55, 0.55, 0.10, T_GLASS, 6, group_hint="interior"),
        gb.box("Guard Interior CCTV Monitor", -0.55, 1.08, 1.15, 0.55, 0.38, 0.08, T_GLASS, 6, group_hint="interior"),
    ]

    # =========================================================================
    # 3. FLANKING RED-BRICK JALI PIERS & PEDESTRIAN GATE PORTALS
    # =========================================================================
    ped_ids = []
    for side, sx in (("West", -1), ("East", 1)):
        # Red-Brick Pier with recessed Arched White Jali Screen
        jx = sx * 11.35
        ped_ids += [
            gb.box(f"Jali Brick Pier {side}", jx, 0.0, 0.15, 2.1, 4.2, 1.7, T_BRICK, 0, group_hint="pedestrian"),
            gb.box(f"Jali Screen {side}", jx, 0.85, 1.02, 1.05, 2.3, 0.12, T_JALI, 3, group_hint="pedestrian"),
            gb.box(f"Jali Arch Cap {side}", jx, 3.15, 1.02, 0.85, 0.32, 0.12, T_JALI, 3, group_hint="pedestrian"),
        ]
        # Pedestrian Portal (Open walk-through!) + Gable Pediment with Diamond Cutouts
        px = sx * 13.75
        ped_ids += [
            gb.box(f"Ped Portal Inner Pier {side}", px - sx * 1.1, 0.0, 0.15, 0.45, 4.0, 1.6, T_CONCRETE, 1, group_hint="pedestrian"),
            gb.box(f"Ped Portal Outer Pier {side}", px + sx * 1.1, 0.0, 0.15, 0.45, 4.0, 1.6, T_CONCRETE, 1, group_hint="pedestrian"),
            gb.box(f"Ped Portal Header {side}", px, 3.55, 0.15, 2.65, 0.55, 1.6, T_CONCRETE, 1, group_hint="pedestrian"),
            # Gable Pediment
            gb.box(f"Ped Gable Base {side}", px, 4.10, 0.15, 2.55, 0.45, 1.4, T_CONCRETE, 2, group_hint="pedestrian"),
            gb.box(f"Ped Gable Mid {side}", px, 4.55, 0.15, 1.65, 0.42, 1.4, T_CONCRETE, 2, group_hint="pedestrian"),
            gb.box(f"Ped Gable Peak {side}", px, 4.97, 0.15, 0.75, 0.35, 1.4, T_CONCRETE, 2, group_hint="pedestrian"),
            gb.box(f"Ped Gable Diamond 1 {side}", px - 0.35, 4.42, 0.15, 0.26, 0.26, 1.46, T_GLASS, 2, rot=(0, 0, 45), group_hint="pedestrian"),
            gb.box(f"Ped Gable Diamond 2 {side}", px + 0.35, 4.42, 0.15, 0.26, 0.26, 1.46, T_GLASS, 2, rot=(0, 0, 45), group_hint="pedestrian"),
            gb.box(f"Ped Gable Diamond 3 {side}", px, 4.78, 0.15, 0.26, 0.26, 1.46, T_GLASS, 2, rot=(0, 0, 45), group_hint="pedestrian"),
            # Swung-open Steel Pedestrian Gate Leaf (leaves center path open!)
            gb.box(f"Ped Open Gate Leaf {side}", px + sx * 0.85, 0.05, -0.65, 0.10, 2.6, 1.4, T_GLASS, 5, group_hint="pedestrian"),
        ]

    # =========================================================================
    # 4. APPROACH ISLAND, SECURITY KIOSK, BOOM BARRIER & WING WALLS
    # =========================================================================
    app_ids = [
        # Roadway Asphalt Pad & Median Curbs
        gb.box("Gate 1 Roadway Pad", 0.0, -0.15, 0.8, 32.0, 0.15, 14.0, T_ASPHALT, 7, group_hint="approach"),
        gb.box("Center Median Island", 0.0, 0.0, 2.8, 2.8, 0.18, 6.4, T_CURB, 7, group_hint="approach"),
        # Portable Security Booth (White cabin + Red pitched roof, placed behind Jali Brick Pier West)
        gb.box("Front Kiosk Floor", -11.35, 0.0, -1.75, 1.4, 0.12, 1.4, T_CONCRETE, 7, group_hint="approach"),
        gb.box("Front Kiosk Wall N", -11.35, 0.12, -2.40, 1.3, 2.1, 0.12, T_WHITE, 0, group_hint="approach"),
        gb.box("Front Kiosk Wall W", -11.95, 0.12, -1.75, 0.12, 2.1, 1.3, T_WHITE, 0, group_hint="approach"),
        gb.box("Front Kiosk Wall E", -10.75, 0.12, -1.75, 0.12, 2.1, 1.3, T_WHITE, 0, group_hint="approach"),
        gb.box("Front Kiosk Roof", -11.35, 2.22, -1.75, 1.6, 0.35, 1.6, T_RED_ROOF, 2, group_hint="approach"),
        # Raised Red-White Boom Barrier Arm (Inbound East Lane)
        gb.box("Boom Barrier Post", 3.1, 0.0, 2.6, 0.45, 1.1, 0.45, T_BARRIER, 5, group_hint="approach"),
        gb.box("Boom Barrier Arm", 5.2, 0.95, 2.6, 4.6, 0.18, 0.12, T_BARRIER, 5, rot=(0, 0, 48), group_hint="approach"),
        # Yellow-Black Jersey Barriers
        gb.box("Jersey Barrier West", -5.4, 0.0, 4.9, 2.2, 0.85, 0.55, T_CURB, 5, group_hint="approach"),
        gb.box("Jersey Barrier East", 5.6, 0.0, 4.9, 2.2, 0.85, 0.55, T_CURB, 5, group_hint="approach"),
        # Stone Perimeter Wing Walls & "UET TAXILA" East Wall Sign
        gb.box("Wing Wall West", -16.8, 0.0, 0.8, 3.6, 2.6, 0.65, T_STONE, 0, group_hint="approach"),
        gb.box("Wing Wall East", 17.2, 0.0, 0.8, 4.4, 2.6, 0.65, T_STONE, 0, group_hint="approach"),
        gb.box("Signboard - UET Taxila Wall", 17.2, 1.05, 1.18, 3.4, 0.72, 0.10, T_SIGN_WALL, 4, group_hint="signage"),
    ]

    groups = [
        bcb.make_group("Grand Concrete Archway", arch_ids, 1),
        bcb.make_group("Central Guardhouse & Canopy", guard_ids, 0),
        bcb.make_group("Pedestrian Gates & Jali Piers", ped_ids, 2),
        bcb.make_group("Approach Island & Wing Walls", app_ids, 5),
    ]

    # Save .sculta
    (OUT_DIR / f"{SLUG}.sculta").write_text("\n".join(gb.sculta) + "\n", encoding="utf-8")

    # Save .bbmodel
    textures = [
        bcb.texture_entry("concrete_grey.png", 16, 16, bcb.solid_noise((154, 158, 162), 6, 1), T_CONCRETE, particle=True),
        bcb.texture_entry("brick_red.png", 32, 32, bcb.brick_tex((148, 72, 52), 32), T_BRICK),
        bcb.texture_entry("stone_wall.png", 16, 16, bcb.solid_noise((92, 90, 86), 12, 2), T_STONE),
        bcb.texture_entry("jali_white.png", 32, 32, jali_tex(32), T_JALI),
        bcb.texture_entry("asphalt.png", 16, 16, bcb.solid_noise((68, 72, 78), 7, 3), T_ASPHALT),
        bcb.texture_entry("curb_stripe.png", 32, 32, curb_tex(32), T_CURB),
        bcb.texture_entry("wood_dark.png", 16, 16, bcb.solid_noise((108, 70, 42), 8, 4), T_WOOD),
        bcb.texture_entry("glass_dark.png", 16, 16, bcb.solid_noise((36, 48, 64), 5, 5), T_GLASS),
        bcb.texture_entry("sign_arch.png", 2048, 128, arch_sign_tex(), T_SIGN_ARCH),
        bcb.texture_entry("sign_uet_wall.png", 512, 96, wall_sign_tex(), T_SIGN_WALL),
        bcb.texture_entry("emblem_uet.png", emblem_w, emblem_h, emblem_bytes, T_EMBLEM),
        bcb.texture_entry("barrier_red_white.png", 32, 32, barrier_tex(32), T_BARRIER),
        bcb.texture_entry("kiosk_white.png", 16, 16, bcb.solid_noise((240, 240, 240), 4, 6), T_WHITE),
        bcb.texture_entry("kiosk_red_roof.png", 16, 16, bcb.solid_noise((184, 46, 42), 6, 7), T_RED_ROOF),
    ]

    doc = {
        "meta": {"format_version": "4.10", "model_format": "free", "box_uv": False},
        "name": TITLE,
        "model_identifier": f"uet_{SLUG}",
        "variable_placeholders": "",
        "variable_placeholder_buttons": [],
        "timeline_setups": [],
        "unhandled_root_fields": {},
        "resolution": {"width": 16, "height": 16},
        "elements": gb.elements,
        "outliner": groups,
        "textures": textures,
    }
    (OUT_DIR / f"{SLUG}.bbmodel").write_text(json.dumps(doc, indent=2), encoding="utf-8")

    # Render clean front elevation preview.png
    preview_svg = """<svg width="860" height="420" viewBox="0 0 860 420" xmlns="http://www.w3.org/2000/svg">
      <rect width="860" height="420" fill="#1b222a"/>
      <text x="430" y="34" fill="#f0eee4" font-size="18" font-family="sans-serif" font-weight="bold" text-anchor="middle">GATE NO. 1 (MAIN ENTRANCE) — PHOTO-ACCURATE REBUILD</text>
      <!-- Asphalt Road -->
      <rect x="40" y="340" width="780" height="16" fill="#44484e"/>
      <!-- Wing Walls -->
      <rect x="45" y="280" width="80" height="60" fill="#5c5a56"/>
      <rect x="735" y="280" width="80" height="60" fill="#5c5a56"/>
      <rect x="745" y="294" width="60" height="18" fill="#18324c" stroke="#d8dce0" stroke-width="1.5"/>
      <text x="775" y="307" fill="#fff" font-size="8" font-family="sans-serif" font-weight="bold" text-anchor="middle">UET TAXILA</text>
      <!-- Pedestrian Portals -->
      <rect x="130" y="245" width="48" height="95" fill="#9a9ea2"/>
      <rect x="140" y="265" width="28" height="75" fill="#2a323b"/>
      <polygon points="126,245 154,215 182,245" fill="#9a9ea2"/>
      <rect x="682" y="245" width="48" height="95" fill="#9a9ea2"/>
      <rect x="692" y="265" width="28" height="75" fill="#2a323b"/>
      <polygon points="678,245 706,215 734,245" fill="#9a9ea2"/>
      <!-- Red Brick Jali Piers -->
      <rect x="184" y="240" width="42" height="100" fill="#944834"/>
      <rect x="194" y="260" width="22" height="55" rx="10" fill="#dcdfe2"/>
      <rect x="634" y="240" width="42" height="100" fill="#944834"/>
      <rect x="644" y="260" width="22" height="55" rx="10" fill="#dcdfe2"/>
      <!-- Parabolic Concrete Arch -->
      <path d="M 245 340 L 245 210 Q 430 70 615 210 L 615 340 L 580 340 L 580 220 Q 430 112 280 220 L 280 340 Z" fill="#9a9ea2"/>
      <!-- Winged Butterfly Crest -->
      <polygon points="340,122 300,66 430,86 560,66 520,122" fill="#9a9ea2"/>
      <circle cx="430" cy="96" r="14" fill="#1c5ca8" stroke="#f4f6fa" stroke-width="2.5"/>
      <!-- Arch Lettering Band -->
      <rect x="305" y="132" width="250" height="24" rx="4" fill="#d8dce0" stroke="#7a1c1c" stroke-width="1.5"/>
      <text x="430" y="148" fill="#7a1c1c" font-size="9" font-family="sans-serif" font-weight="bold" text-anchor="middle">UNIVERSITY OF ENGINEERING &amp; TECHNOLOGY TAXILA</text>
      <!-- Central 4-Column Canopy & Brick Guardhouse -->
      <rect x="376" y="218" width="12" height="122" fill="#9a9ea2"/>
      <rect x="472" y="218" width="12" height="122" fill="#9a9ea2"/>
      <rect x="372" y="206" width="116" height="16" fill="#9a9ea2"/>
      <polygon points="400,206 430,180 460,206" fill="#9a9ea2"/>
      <rect x="394" y="254" width="72" height="86" fill="#944834"/>
      <rect x="416" y="280" width="28" height="24" fill="#1c2630"/>
      <!-- Front Kiosk & Barrier -->
      <rect x="315" y="294" width="24" height="46" fill="#f0f0f0"/>
      <polygon points="311,294 327,280 343,294" fill="#b82e2a"/>
      <line x1="495" y1="322" x2="545" y2="255" stroke="#cc2626" stroke-width="5"/>
      <text x="430" y="388" fill="#9eb2c4" font-size="12" font-family="sans-serif" text-anchor="middle">32m Span • Enterable Central Brick Guardhouse • Dual Open Lanes &amp; Pedestrian Portals</text>
    </svg>"""
    (OUT_DIR / "preview.png").write_bytes(render_svg_png(preview_svg, 860, 420, "preview"))
    print(f"Saved {SLUG}: {len(gb.elements)} elements -> {OUT_DIR / (SLUG + '.bbmodel')}")


if __name__ == "__main__":
    build()
