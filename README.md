# UET FRONTLINE

**One Campus. One Battlefield.**

A fast-paced, browser-based **LAN Multiplayer First-Person Shooter (FPS)** set in a 3D recreation of the **University of Engineering and Technology (UET), Taxila** campus. Inspired by *Deadshot.io*, designed to run offline on local Wi-Fi/LAN with zero accounts or cloud servers.

---

## Features
- **LAN-First Multiplayer**: Host and play from one machine (`npm run host`); friends join via LAN IP or QR code with zero accounts or internet required.
- **Server-Authoritative Combat**: 30 Hz Node.js + Colyseus simulation validating movement, hitscan raycasts, headshots, ammo, reloading, health, respawns, and FFA scoring.
- **UET Taxila Campus Arena**: Condensed iconic core featuring Gate No. 1, Administration Block, Central Library, Jamia Masjid (dome & twin minarets), Academic Block (elevated walkway), and Central Quad — modeled procedurally with **Sculta** and rendered in **three.js**.
- **Cross-Platform**: Supports desktop browsers (Windows, Linux, macOS) with Pointer Lock + drag-look fallback, and **Android browsers** with landscape touch controls (virtual joystick, drag-aim, fire/ADS/jump/reload buttons, left-handed option).
- **Weapons & Audio**: `AK-47 Taxila` (automatic) and `P92 Tactical` (semi-automatic), local Web Audio API sound synthesis, and `Low / Medium / High` graphics presets.

---

## Quick Start (Host & Play on LAN)

### Prerequisites
- **Node.js 20+** and **npm**

### Install & Host
```bash
# Option 1: Fast shallow clone (skips old history)
git clone --depth 1 https://github.com/afnan-nex/uet-frontline.git
cd uet-frontline
npm install
npm run host
```

```bash
# Option 2: Direct ZIP download with curl (fastest, no git required)
curl -L -o uet-frontline.zip https://github.com/afnan-nex/uet-frontline/archive/refs/heads/main.zip
tar -xf uet-frontline.zip
cd uet-frontline-main
npm install
npm run host
```

What `npm run host` does:
1. Builds `@uet-frontline/shared`, `@uet-frontline/client`, and `@uet-frontline/server`.
2. Starts the Node.js + Colyseus server on `0.0.0.0:3000`.
3. Detects your LAN IPv4 address, prints a terminal QR code, and opens `http://localhost:3000` in your browser.
4. Friends on the same Wi-Fi/hotspot scan the QR code (or open `http://<YOUR-LAN-IP>:3000`), enter a nickname, and click **JOIN LAN MATCH**.

---

## Controls

### Desktop
| Key / Input | Action |
|---|---|
| `W A S D` | Move |
| `Shift` | Sprint |
| `Space` | Jump |
| `Mouse` | Aim (Pointer Lock or Click-Drag fallback) |
| `Left Click` | Shoot |
| `Right Click` | Aim Down Sights (ADS) |
| `R` | Reload |
| `1` / `2` | Switch Weapon (AK-47 Taxila / P92 Tactical) |
| `Tab` | Scoreboard |
| `Esc` | Pause / Settings |

### Android / Mobile Browser
- **Left Half**: Virtual movement joystick (push to outer edge to sprint).
- **Right Half**: Touch-drag to aim + **FIRE**, **ADS**, **JUMP**, **R**, **1/2** buttons.
- Customize sensitivity, button scale, and left-handed layout in **Settings**.

---

## Project Structure
```text
uet-frontline/
├── apps/
│   ├── client/             # Vite + three.js + Web Audio + Desktop/Mobile Input + HUD
│   └── server/             # Node.js + Colyseus authoritative MatchRoom & LAN Host CLI
├── packages/
│   └── shared/             # Shared TypeScript types, weapon configs, physics & AABB colliders
├── tools/
│   └── campus-modeling/    # Sculta (.sculta) scripts & GLB export pipeline
├── docs/                   # Map reference plan & LAN troubleshooting guide
└── tests/                  # Unit & multiplayer integration tests
```

---

## Development & Testing
- **Typecheck**: `npm run typecheck`
- **Build all**: `npm run build`
- **Run tests**: `npm test`
- **Regenerate UET Taxila Campus GLB**: `node tools/campus-modeling/build-campus.mjs`
- **LAN Troubleshooting**: See [docs/lan-troubleshooting.md](docs/lan-troubleshooting.md)

---

## Disclaimer & Attribution
- **Disclaimer**: *UET FRONTLINE* is an independent, fan-made open-source project and is **not affiliated with, endorsed by, or officially connected to** the University of Engineering and Technology (UET) Taxila.
- **Map Data**: Campus layout references © OpenStreetMap contributors (ODbL).
- **3D Pipeline**: Built with [Sculta](https://github.com/wrong-nebula/sculta), [three.js](https://threejs.org/), and [Colyseus](https://colyseus.io/).
