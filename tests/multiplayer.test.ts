import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import test from 'node:test';
import { Client } from 'colyseus.js';

function wait(ms: number): Promise<void> {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

test('Multiplayer: two clients join LAN server, start match, and sync movement', async () => {
  const port = 3567;
  const serverProc = spawn('node', ['apps/server/dist/index.js'], {
    env: { ...process.env, PORT: String(port), NO_OPEN: '1' },
    stdio: ['ignore', 'pipe', 'pipe'],
  });

  try {
    // Wait for server to listen
    await new Promise<void>((resolve, reject) => {
      const timeout = setTimeout(() => reject(new Error('Server startup timeout')), 8000);
      serverProc.stdout.on('data', (chunk: Buffer) => {
        if (chunk.toString().includes('LAN HOST SERVER READY')) {
          clearTimeout(timeout);
          resolve();
        }
      });
      serverProc.stderr.on('data', (chunk: Buffer) => {
        const msg = chunk.toString();
        if (msg.includes('Error')) {
          clearTimeout(timeout);
          reject(new Error(msg));
        }
      });
    });

    const clientA = new Client(`ws://127.0.0.1:${port}`);
    const clientB = new Client(`ws://127.0.0.1:${port}`);

    const roomA = await clientA.joinOrCreate('match', { name: 'Alpha' });
    const roomB = await clientB.joinOrCreate('match', { name: 'Bravo' });

    await wait(150);

    // Host (Alpha) starts match
    roomA.send('START_MATCH');
    await wait(150);

    const stateA = roomA.state as unknown as {
      phase: string;
      players: { get: (id: string) => { x: number; z: number; lastProcessedSeq: number } | undefined };
    };
    assert.equal(stateA.phase, 'playing');

    const startZ = stateA.players.get(roomA.sessionId)?.z ?? 0;

    // Alpha sends forward movement inputs
    for (let seq = 1; seq <= 5; seq++) {
      roomA.send('PLAYER_INPUT', {
        seq,
        forward: true,
        backward: false,
        left: false,
        right: false,
        jump: false,
        sprint: true,
        yaw: 0,
        pitch: 0,
        dt: 1 / 30,
      });
    }

    await wait(250);

    const updatedPlayerA = stateA.players.get(roomA.sessionId);
    assert.ok(updatedPlayerA);
    assert.ok(updatedPlayerA.lastProcessedSeq >= 5);
    assert.ok(updatedPlayerA.z > startZ);

    await roomA.leave();
    await roomB.leave();
  } finally {
    serverProc.kill('SIGTERM');
  }
});
