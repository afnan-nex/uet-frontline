#!/usr/bin/env python3
"""
Download reference photos of UET Taxila Gate No. 1 from Wikimedia Commons
into pics/ (run from your own terminal since the agent shell has no internet).

Usage:
  python3 "UET Taxila Map/buildings/06_gates_and_infrastructure/gate_1_main_entrance/download_pics.py"
"""

import json
import urllib.parse
import urllib.request
from pathlib import Path

PICS_DIR = Path(__file__).resolve().parent / "pics"
PICS_DIR.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "UET-Frontline-MapResearch/1.0"}

# Known files + Wikimedia Commons search queries for Gate 1 & UET Taxila entrance
SEED_TITLES = [
    "File:Gate 1 UET Taxila.jpg",
    "File:Main Gate, UET Taxila.jpg",
    "File:UET Taxila Gate000.jpg",
]

SEARCH_QUERIES = [
    "UET Taxila Gate",
    "University of Engineering and Technology Taxila gate",
    "UET Taxila entrance",
]


def api_get(url: str) -> dict:
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.loads(r.read().decode("utf-8"))


def main():
    titles = set(SEED_TITLES)
    for q in SEARCH_QUERIES:
        url = (
            "https://commons.wikimedia.org/w/api.php?action=query&list=search"
            f"&srnamespace=6&srsearch={urllib.parse.quote(q)}&srlimit=25&format=json"
        )
        data = api_get(url)
        for item in data.get("query", {}).get("search", []):
            titles.add(item["title"])

    title_list = sorted(titles)
    print(f"Found {len(title_list)} candidate files on Wikimedia Commons.")
    downloaded = 0
    for i in range(0, len(title_list), 10):
        batch = "|".join(title_list[i:i + 10])
        info_url = (
            "https://commons.wikimedia.org/w/api.php?action=query"
            f"&titles={urllib.parse.quote(batch)}&prop=imageinfo&iiprop=url|size&iiurlwidth=1280&format=json"
        )
        info = api_get(info_url)
        for page in info.get("query", {}).get("pages", {}).values():
            ii = page.get("imageinfo", [{}])[0]
            img_url = ii.get("thumburl") or ii.get("url")
            title = page.get("title", "image.jpg")
            if not img_url:
                continue
            safe = title.replace("File:", "").replace(" ", "_").replace(",", "").replace("/", "_")
            out = PICS_DIR / safe
            try:
                req = urllib.request.Request(img_url, headers=UA)
                out.write_bytes(urllib.request.urlopen(req, timeout=20).read())
                downloaded += 1
                print(f"[{downloaded:02d}] Saved {out.name}")
            except Exception as e:
                print(f"Skip {safe}: {e}")

    print(f"\nDone! Downloaded {downloaded} photos to {PICS_DIR}")


if __name__ == "__main__":
    main()
