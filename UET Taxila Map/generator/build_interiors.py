#!/usr/bin/env python3
"""
Populate flagship UET Taxila buildings with enterable interior rooms & furniture props:
  - electrical_engineering   : Lecture Hall (desks, benches, whiteboard, podium) + BEE/Electronics Lab (benches + PCs)
  - computer_engineering     : Computing Lab (dual PC rows + stools) + Classroom (desks, whiteboard, podium)
  - jabir_bin_hayyan_hall    : Student Dorm Rooms (beds, pillows, study desks) + Mess Hall (long tables + benches)
  - central_library          : Bookshelf stacks + Reading Tables & chairs
  - jamia_masjid_i_bilal     : Green prayer carpet rows (saffs) + Mihrab niche & Mimbar pulpit
  - tasteez_uet_branch       : Service counter + Cafe tables & chairs

Adds everything inside a toggleable "Interior Rooms & Furniture" group in each
building's .bbmodel so you can hide/edit/duplicate any room or desk in Blockbench!
"""

import base64
import json
import random
import struct
import uuid
import zlib
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent / "buildings"


def r(v: float) -> float:
    v = round(v, 3)
    return 0.0 if v == 0 else v


def make_png(w, h, pixels):
    raw = bytearray()
    for y in range(h):
        raw.append(0)
        for x in range(w):
            raw.extend(pixels[y * w + x])

    def ch(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)

    return b"\x89PNG\r\n\x1a\n" + ch(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)) + ch(b"IDAT", zlib.compress(bytes(raw), 9)) + ch(b"IEND", b"")


def solid(rgb, spread=8, seed=1, size=16):
    rng = random.Random(seed)
    return make_png(size, size, [
        (max(0, min(255, rgb[0] + rng.randint(-spread, spread))),
         max(0, min(255, rgb[1] + rng.randint(-spread, spread))),
         max(0, min(255, rgb[2] + rng.randint(-spread, spread))), 255)
        for _ in range(size * size)
    ])


def tex_entry(name, png, tid, size=16):
    return {
        "path": "", "name": name, "folder": "", "namespace": "", "id": str(tid),
        "width": size, "height": size, "uv_width": size, "uv_height": size,
        "particle": False, "layers_enabled": False, "sync_to_project": "",
        "render_mode": "default", "render_sides": "auto", "frame_time": 1,
        "frame_order_type": "loop", "frame_order": "", "frame_interpolate": False,
        "visible": True, "internal": True, "saved": False,
        "uuid": str(uuid.uuid4()), "relative_path": "",
        "source": "data:image/png;base64," + base64.b64encode(png).decode("ascii"),
    }


def make_group(name, children, color=2, is_open=False):
    return {
        "name": name, "origin": [0, 0, 0], "color": color,
        "uuid": str(uuid.uuid4()), "export": True, "mirror_uv": False,
        "isOpen": is_open, "locked": False, "visibility": True, "autouv": 0,
        "children": children,
    }


def inject_interior(rel_path: str, build_fn):
    slug = rel_path.split("/")[1]
    bb_path = BASE / rel_path / f"{slug}.bbmodel"
    doc = json.loads(bb_path.read_text(encoding="utf-8"))

    # Remove previous injected interior group if re-running
    prev_uuids = set()

    def collect_uuids(node):
        if isinstance(node, str):
            prev_uuids.add(node)
        elif isinstance(node, dict):
            for c in node.get("children", []):
                collect_uuids(c)

    new_outliner = []
    for g in doc["outliner"]:
        if isinstance(g, dict) and g.get("name") == "Interior Rooms & Furniture":
            collect_uuids(g)
        else:
            new_outliner.append(g)
    if prev_uuids:
        doc["elements"] = [e for e in doc["elements"] if e["uuid"] not in prev_uuids]
    doc["outliner"] = new_outliner

    # Append prop textures cleanly
    prop_specs = {
        "wood": ("prop_wood.png", (142, 94, 54)),
        "whiteboard": ("prop_whiteboard.png", (240, 242, 238)),
        "screen": ("prop_pc_screen.png", (42, 118, 186)),
        "metal": ("prop_metal.png", (76, 82, 90)),
        "mattress": ("prop_mattress.png", (212, 218, 226)),
        "carpet": ("prop_carpet.png", (24, 118, 72)),
        "books": ("prop_books.png", (156, 62, 54)),
    }
    tmap = {}
    existing_names = {t["name"]: i for i, t in enumerate(doc["textures"])}
    for key, (fname, rgb) in prop_specs.items():
        if fname in existing_names:
            tmap[key] = existing_names[fname]
        else:
            tid = len(doc["textures"])
            doc["textures"].append(tex_entry(fname, solid(rgb, 6, tid), tid))
            tmap[key] = tid

    added_els = []

    def add_box(name, cx, y0, cz, sx, sy, sz, tkey, color=2):
        tid = tmap[tkey]
        el = {
            "name": name, "box_uv": False, "rescale": False, "locked": False,
            "light_emission": 0, "render_order": "default", "allow_mirror_modeling": True,
            "from": [r(cx - sx / 2), r(y0), r(cz - sz / 2)],
            "to": [r(cx + sx / 2), r(y0 + sy), r(cz + sz / 2)],
            "autouv": 0, "color": color, "origin": [r(cx), r(y0), r(cz)],
            "rotation": [0, 0, 0],
            "faces": {s: {"uv": [0, 0, 16, 16], "texture": tid} for s in ("north", "east", "south", "west", "up", "down")},
            "type": "cube", "uuid": str(uuid.uuid4()),
        }
        added_els.append(el)
        return el["uuid"]

    subgroups = build_fn(add_box)
    doc["elements"].extend(added_els)
    doc["outliner"].append(make_group("Interior Rooms & Furniture", subgroups, color=2, is_open=False))
    bb_path.write_text(json.dumps(doc, separators=(",", ":")), encoding="utf-8")
    print(f"Populated {slug:28s} | +{len(added_els):3d} interior props | total {len(doc['elements']):3d} elements")


def classroom_props(add_box, ox, oz, y0=0.3, tag="Class"):
    ids = [
        add_box(f"{tag} Whiteboard", ox, y0 + 1.2, oz - 5.2, 4.2, 1.4, 0.14, "whiteboard", 0),
        add_box(f"{tag} Podium", ox - 2.6, y0, oz - 4.0, 0.9, 1.1, 0.7, "wood", 1),
    ]
    for row in range(3):
        rz = oz - 1.6 + row * 2.4
        for side in (-2.0, 2.0):
            ids.append(add_box(f"{tag} Desk R{row+1} {'L' if side<0 else 'R'}", ox + side, y0, rz, 2.6, 0.78, 0.85, "wood", 2))
            ids.append(add_box(f"{tag} Bench R{row+1} {'L' if side<0 else 'R'}", ox + side, y0, rz + 0.65, 2.5, 0.45, 0.42, "metal", 7))
    return make_group(tag, ids, 2)


def pc_lab_props(add_box, ox, oz, y0=0.3, tag="PC Lab"):
    ids = [add_box(f"{tag} Board", ox, y0 + 1.2, oz - 5.0, 3.8, 1.3, 0.14, "whiteboard", 0)]
    for col in (-3.2, 3.2):
        ids.append(add_box(f"{tag} Workbench {col}", ox + col, y0, oz, 1.2, 0.8, 9.0, "wood", 1))
        for k in range(3):
            kz = oz - 3.0 + k * 3.0
            ids.append(add_box(f"{tag} Monitor {col}.{k+1}", ox + col, y0 + 0.8, kz, 0.18, 0.55, 0.85, "screen", 6))
            ids.append(add_box(f"{tag} Stool {col}.{k+1}", ox + col + (1.0 if col < 0 else -1.0), y0, kz, 0.45, 0.48, 0.45, "metal", 7))
    return make_group(tag, ids, 6)


def ee_interior(add_box):
    return [
        classroom_props(add_box, -20.0, 22.0, 0.3, "BEE Classroom"),
        classroom_props(add_box, 0.0, 32.0, 0.3, "Lecture Theatre"),
        pc_lab_props(add_box, 20.0, 22.0, 0.3, "Electronics Lab"),
        pc_lab_props(add_box, 20.0, -22.0, 0.3, "Control Lab"),
    ]


def cped_interior(add_box):
    return [
        pc_lab_props(add_box, -11.0, 2.0, 0.3, "Computing Lab"),
        pc_lab_props(add_box, 11.0, 2.0, 0.3, "DS/DCN Lab"),
        classroom_props(add_box, 0.0, -8.5, 0.3, "Exam Hall"),
    ]


def jbh_interior(add_box):
    dorm = []
    for k in range(4):
        z = -22.0 + k * 9.0
        dorm += [
            add_box(f"Bed {k+1} Frame", -5.2, 0.3, z, 2.2, 0.42, 1.1, "wood", 1),
            add_box(f"Bed {k+1} Mattress", -5.2, 0.72, z, 2.0, 0.18, 0.98, "mattress", 0),
            add_box(f"Desk {k+1}", -5.2, 0.3, z + 2.2, 1.3, 0.78, 0.75, "wood", 2),
        ]
    mess = []
    for row in range(3):
        mx = 32.0 + row * 7.5
        mess += [
            add_box(f"Mess Table {row+1}", mx, 0.3, 19.0, 2.0, 0.78, 6.2, "wood", 2),
            add_box(f"Mess Bench {row+1}L", mx - 1.5, 0.3, 19.0, 0.5, 0.45, 5.8, "metal", 7),
            add_box(f"Mess Bench {row+1}R", mx + 1.5, 0.3, 19.0, 0.5, 0.45, 5.8, "metal", 7),
        ]
    return [make_group("Student Dorm Rooms", dorm, 3), make_group("Mess & Dining Hall", mess, 1)]


def library_interior(add_box):
    shelves = []
    for i in range(4):
        shelves.append(add_box(f"Bookshelf N{i+1}", -10.5 + i * 7.0, 0.3, -13.5, 0.7, 2.4, 4.8, "books", 1))
    reading = []
    for side in (-12.5, 12.5):
        for r_idx in range(2):
            tz = -3.0 + r_idx * 6.0
            reading.append(add_box(f"Reading Table {side}.{r_idx+1}", side, 0.3, tz, 3.0, 0.78, 1.6, "wood", 2))
            reading.append(add_box(f"Chair {side}.{r_idx+1}A", side - 0.8, 0.3, tz + 1.15, 0.5, 0.45, 0.5, "metal", 7))
            reading.append(add_box(f"Chair {side}.{r_idx+1}B", side + 0.8, 0.3, tz + 1.15, 0.5, 0.45, 0.5, "metal", 7))
    return [make_group("Book Stacks", shelves, 1), make_group("Reading Tables", reading, 2)]


def masjid_interior(add_box):
    ids = []
    for row in range(6):
        rx = -13.0 + row * 4.2
        ids.append(add_box(f"Prayer Carpet Saff {row+1}", rx, 0.32, -10.0, 1.4, 0.06, 18.0, "carpet", 3))
    ids += [
        add_box("Mihrab Niche", -16.1, 0.32, -10.0, 0.8, 3.2, 2.8, "whiteboard", 0),
        add_box("Mimbar Step 1", -15.2, 0.32, -6.5, 1.0, 0.8, 1.0, "wood", 1),
        add_box("Mimbar Step 2", -15.2, 0.32, -7.5, 1.0, 1.6, 1.0, "wood", 1),
        add_box("Mimbar Top", -15.2, 0.32, -8.5, 1.0, 2.4, 1.2, "wood", 1),
    ]
    return [make_group("Prayer Hall Saffs & Mimbar", ids, 3)]


def cafe_interior(add_box):
    ids = [add_box("Service Counter", 0.0, 0.3, -4.5, 10.0, 1.05, 1.2, "wood", 1)]
    for cx in (-5.0, 0.0, 5.0):
        ids.append(add_box(f"Cafe Table {cx}", cx, 0.3, 1.5, 1.8, 0.78, 1.8, "wood", 2))
        ids.append(add_box(f"Cafe Chair {cx}L", cx - 1.3, 0.3, 1.5, 0.5, 0.45, 0.5, "metal", 7))
        ids.append(add_box(f"Cafe Chair {cx}R", cx + 1.3, 0.3, 1.5, 0.5, 0.45, 0.5, "metal", 7))
    return [make_group("Counter & Seating", ids, 5)]


def main():
    inject_interior("01_departments/electrical_engineering", ee_interior)
    inject_interior("01_departments/computer_engineering", cped_interior)
    inject_interior("03_hostels/jabir_bin_hayyan_hall", jbh_interior)
    inject_interior("02_academic_and_admin/central_library", library_interior)
    inject_interior("04_mosques/jamia_masjid_i_bilal", masjid_interior)
    inject_interior("05_amenities_and_sports/tasteez_uet_branch", cafe_interior)


if __name__ == "__main__":
    main()
