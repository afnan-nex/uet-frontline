# How to Search for Things and Pics Online

How to gather 20+ real reference photos for any UET Taxila building using **Crawlee + Playwright**.

---

## 1. Prerequisites on This Machine
`crawlee` and `playwright` (with Chromium in `~/.cache/ms-playwright`) are already installed at:
```text
/home/afnan/Projects/form-filler/node_modules
```
You can load `crawlee` directly in an ESM `.mjs` script via `createRequire` without reinstalling anything:
```js
import { createRequire } from "node:module";
process.env.CRAWLEE_STORAGE_DIR ||= "/tmp/crawlee_storage";

const require = createRequire(import.meta.url);
let crawlee;
try {
  crawlee = require("crawlee");
} catch {
  crawlee = require("/home/afnan/Projects/form-filler/node_modules/crawlee");
}
const { PlaywrightCrawler } = crawlee;
```
*(Setting `CRAWLEE_STORAGE_DIR` to `/tmp/...` keeps Crawlee's temporary request queue out of the git repository.)*

---

## 2. Search Strategy
1. **Target Multiple Queries**: Search with 3–5 specific queries for the building, for example:
   - `"UET Taxila <Building Name>"`
   - `"University of Engineering and Technology Taxila <Building Name>"`
   - `"UET Taxila <Short Name> exterior"`
2. **Reliable Image Sources**:
   - **Bing Images** (`https://www.bing.com/images/search?q=...&form=HDRSC3`): Extract full-resolution image URLs from `a.iusc` (`JSON.parse(a.getAttribute("m")).murl`) as well as `<img>` tags.
   - **Wikimedia Commons** (`https://commons.wikimedia.org/w/index.php?search=...&title=Special:MediaSearch&type=image` or `w/api.php` when accessible).
3. **Scroll & Filter**:
   - Scroll the page 2–3 times (`page.mouse.wheel(0, 1200)`) so lazy-loaded thumbnails appear.
   - Filter out `.svg`, tiny icons/thumbnails (`byteLength < 12000`), and non-image responses (`!contentType.startsWith("image/")`).
   - Save at least **20–25 photos** into `<building>/pics/`.

---

## 3. Inspecting Photos Before Modeling
1. Run a **low-resolution triage** (`read_file` with `MediaResolution: "low"`) across the downloaded images in `pics/` to separate true photos of the target building from unrelated admissions flyers or other departments.
2. Re-read the best 3–5 architectural photos (front, side, panoramic, dusk/detail) at **high resolution** (`MediaResolution: "high"`).
3. Record every observed structural detail (arches, columns, brick vs. plaster colors, window grids, signage text/placement, roof/canopy shape, and entryways) in `research.md` before writing any 3D geometry.
