# LAN & Firewall Troubleshooting Guide

UET FRONTLINE runs a unified HTTP + WebSocket server on port `3000` (configurable via `PORT=xxxx`).

## 1. Windows Defender Firewall
When running `npm run host` for the first time, Windows may prompt you to allow Node.js on **Private** networks.
If friends on the same Wi-Fi cannot connect:
1. Ensure your Wi-Fi profile is set to **Private** (not Public).
2. Allow TCP port `3000` inbound in Windows Defender Firewall, or run in PowerShell (Admin):
   ```powershell
   New-NetFirewallRule -DisplayName "UET Frontline LAN" -Direction Inbound -Protocol TCP -LocalPort 3000 -Action Allow
   ```

## 2. Linux (`ufw`) / macOS
- **Ubuntu/Debian (`ufw`)**: `sudo ufw allow 3000/tcp`
- **macOS**: System Settings -> Network -> Firewall -> allow Node.js incoming connections.

## 3. Wi-Fi Router / Hotspot Client Isolation
- Some campus or public Wi-Fi networks enable **AP/Client Isolation**, which blocks device-to-device traffic on the same SSID.
- **Fix**: Use a mobile phone's **Wi-Fi Hotspot** (with no internet needed) and connect all players' laptops/phones to that hotspot.

## 4. Pointer Lock on LAN HTTP (`http://192.168.x.x:3000`)
- Desktop browsers may restrict Pointer Lock on non-`localhost` HTTP origins. UET FRONTLINE automatically falls back to **left-click drag look** when Pointer Lock is unavailable.
