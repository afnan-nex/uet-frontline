import { exec } from 'node:child_process';
import fs from 'node:fs';
import http from 'node:http';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { WebSocketTransport } from '@colyseus/ws-transport';
import { Server } from 'colyseus';
import express from 'express';
import QRCode from 'qrcode';
import { MatchRoom } from './rooms/MatchRoom.js';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const PORT = Number(process.env.PORT || 3000);
const NO_OPEN = process.env.NO_OPEN === '1' || process.argv.includes('--no-open');

function getLanIpv4Addresses(): string[] {
  const nets = os.networkInterfaces();
  const addresses: string[] = [];
  for (const ifaceList of Object.values(nets)) {
    if (!ifaceList) continue;
    for (const net of ifaceList) {
      if (net.family === 'IPv4' && !net.internal) {
        addresses.push(net.address);
      }
    }
  }
  return addresses;
}

function openBrowser(url: string): void {
  const platform = process.platform;
  const cmd =
    platform === 'win32'
      ? `start "" "${url}"`
      : platform === 'darwin'
        ? `open "${url}"`
        : `xdg-open "${url}"`;

  exec(cmd, (err) => {
    if (err) {
      console.log(`[Host] Could not auto-open browser. Open manually: ${url}`);
    }
  });
}

async function main(): Promise<void> {
  const app = express();
  const clientDistDir = path.resolve(__dirname, '../../client/dist');

  app.get('/api/host-info', (_req, res) => {
    const ips = getLanIpv4Addresses();
    const primaryIp = ips[0] ?? '127.0.0.1';
    res.json({
      port: PORT,
      ips,
      primaryUrl: `http://${primaryIp}:${PORT}`,
    });
  });

  if (fs.existsSync(clientDistDir)) {
    app.use(express.static(clientDistDir));
    app.get('*', (_req, res) => {
      res.sendFile(path.join(clientDistDir, 'index.html'));
    });
  } else {
    app.get('/', (_req, res) => {
      res
        .status(503)
        .send('Client build not found. Run "npm run build" before starting the host server.');
    });
  }

  const httpServer = http.createServer(app);
  const gameServer = new Server({
    transport: new WebSocketTransport({
      server: httpServer,
    }),
  });

  gameServer.define('match', MatchRoom);

  httpServer.listen(PORT, '0.0.0.0', async () => {
    const ips = getLanIpv4Addresses();
    const primaryIp = ips[0] ?? '127.0.0.1';
    const lanUrl = `http://${primaryIp}:${PORT}`;
    const localUrl = `http://localhost:${PORT}`;

    console.log('\n================================================');
    console.log('   UET FRONTLINE — LAN HOST SERVER READY');
    console.log('================================================');
    console.log(`Host URL : ${localUrl}`);
    if (ips.length > 0) {
      for (const ip of ips) {
        console.log(`LAN URL  : http://${ip}:${PORT}`);
      }
    } else {
      console.log('LAN URL  : No external IPv4 detected (localhost only)');
    }
    console.log('------------------------------------------------');
    console.log('Scan QR code on Android / other devices on same Wi-Fi:\n');

    try {
      const qrAscii = await QRCode.toString(lanUrl, { type: 'terminal', small: true });
      console.log(qrAscii);
    } catch {
      console.log(`(QR generation skipped — share URL: ${lanUrl})`);
    }
    console.log('================================================\n');

    if (!NO_OPEN) {
      openBrowser(localUrl);
    }
  });
}

main().catch((err) => {
  console.error('Failed to start UET FRONTLINE server:', err);
  process.exit(1);
});
