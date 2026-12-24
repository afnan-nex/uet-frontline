#!/usr/bin/env node
/**
 * Crawl 20+ real reference photos of UET Taxila Gate 1 into ./pics/
 * using Crawlee + Playwright.
 *
 * Setup (once, from your own terminal with internet):
 *   npm install --no-save crawlee playwright
 *   npx playwright install chromium
 *
 * Run:
 *   node "UET Taxila Map/buildings/06_gates_and_infrastructure/gate_1_main_entrance/crawl_pics.mjs"
 */

import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";
import { fileURLToPath } from "node:url";

process.env.CRAWLEE_STORAGE_DIR ||= "/tmp/crawlee_gate1_storage";

const require = createRequire(import.meta.url);
let crawlee;
try {
  crawlee = require("crawlee");
} catch {
  crawlee = require("/home/afnan/Projects/form-filler/node_modules/crawlee");
}
const { PlaywrightCrawler } = crawlee;

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const PICS_DIR = path.join(__dirname, "pics");
fs.mkdirSync(PICS_DIR, { recursive: true });

const TARGET_COUNT = 25;
const collectedUrls = new Set();

const QUERIES = [
  "UET Taxila Gate 1",
  "UET Taxila Main Gate",
  "University of Engineering and Technology Taxila gate",
  "UET Taxila entrance",
];

const START_URLS = [
  // Wikimedia Commons search
  ...QUERIES.map(
    (q) =>
      `https://commons.wikimedia.org/w/index.php?search=${encodeURIComponent(q)}&title=Special:MediaSearch&type=image`
  ),
  // Bing Images
  ...QUERIES.map(
    (q) =>
      `https://www.bing.com/images/search?q=${encodeURIComponent(q)}&form=HDRSC3`
  ),
];

function extFromContentType(ct = "", url = "") {
  if (ct.includes("png") || url.toLowerCase().includes(".png")) return ".png";
  if (ct.includes("webp") || url.toLowerCase().includes(".webp")) return ".webp";
  return ".jpg";
}

const crawler = new PlaywrightCrawler({
  maxRequestsPerCrawl: 12,
  maxConcurrency: 2,
  requestHandlerTimeoutSecs: 45,
  launchContext: {
    launchOptions: { headless: true },
  },
  async requestHandler({ page, request, log }) {
    log.info(`Crawling: ${request.url}`);
    await page.waitForLoadState("domcontentloaded");
    await page.waitForTimeout(2000);

    // Scroll down to load lazy-loaded thumbnails
    for (let i = 0; i < 3; i++) {
      await page.mouse.wheel(0, 1200);
      await page.waitForTimeout(700);
    }

    const urls = await page.evaluate(() => {
      const out = [];
      // Bing high-res metadata
      for (const a of document.querySelectorAll("a.iusc")) {
        try {
          const m = JSON.parse(a.getAttribute("m") || "{}");
          if (m.murl) out.push(m.murl);
        } catch {}
      }
      // Wikimedia & generic img tags
      for (const img of document.querySelectorAll("img")) {
        const src = img.currentSrc || img.src || img.getAttribute("data-src");
        if (!src || !src.startsWith("http")) continue;
        if (src.includes(".svg") || src.includes("wikimedia-button")) continue;
        const w = img.naturalWidth || img.width || 0;
        const h = img.naturalHeight || img.height || 0;
        if (w >= 200 || h >= 200 || src.includes("upload.wikimedia.org")) {
          out.push(src);
        }
      }
      return out;
    });

    for (const u of urls) {
      if (collectedUrls.size >= TARGET_COUNT * 2) break;
      collectedUrls.add(u);
    }
    log.info(`Collected ${collectedUrls.size} candidate image URLs so far.`);
  },
});

await crawler.run(START_URLS);

let saved = 0;
for (const url of collectedUrls) {
  if (saved >= TARGET_COUNT) break;
  try {
    const res = await fetch(url, {
      headers: { "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36" },
      signal: AbortSignal.timeout(15000),
    });
    if (!res.ok) continue;
    const ct = res.headers.get("content-type") || "";
    if (!ct.startsWith("image/") || ct.includes("svg")) continue;
    const buf = Buffer.from(await res.arrayBuffer());
    if (buf.byteLength < 12000) continue; // skip tiny icons/thumbnails

    saved += 1;
    const ext = extFromContentType(ct, url);
    const outPath = path.join(PICS_DIR, `gate1_${String(saved).padStart(2, "0")}${ext}`);
    fs.writeFileSync(outPath, buf);
    console.log(`[${String(saved).padStart(2, "0")}] Saved ${path.basename(outPath)} (${Math.round(buf.byteLength / 1024)} KB)`);
  } catch {
    // skip failed image
  }
}

console.log(`\nDone! Saved ${saved} photos to ${PICS_DIR}`);
