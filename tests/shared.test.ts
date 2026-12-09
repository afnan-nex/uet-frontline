import assert from 'node:assert/strict';
import test from 'node:test';
import {
  GAME_CONSTANTS,
  TRAINING_ARENA,
  UET_TAXILA_ARENA,
  WEAPONS,
  getLookDirection,
  raycastAabbs,
  stepPlayerPhysics,
} from '../packages/shared/dist/index.js';

test('stepPlayerPhysics: player lands on ground and stops falling', () => {
  let state = {
    position: { x: 0, y: 2, z: -10 },
    velocity: { x: 0, y: 0, z: 0 },
    grounded: false,
  };

  for (let i = 0; i < 60; i++) {
    state = stepPlayerPhysics(
      state,
      {
        seq: i,
        forward: false,
        backward: false,
        left: false,
        right: false,
        jump: false,
        sprint: false,
        yaw: 0,
        pitch: 0,
        dt: 1 / 30,
      },
      TRAINING_ARENA.colliders
    );
  }

  assert.equal(state.grounded, true);
  assert.ok(Math.abs(state.position.y - 0) < 0.01);
});

test('stepPlayerPhysics: player moves forward and collides with wall', () => {
  let state = {
    position: { x: 0, y: 0, z: 38 },
    velocity: { x: 0, y: 0, z: 0 },
    grounded: true,
  };

  for (let i = 0; i < 30; i++) {
    state = stepPlayerPhysics(
      state,
      {
        seq: i,
        forward: true,
        backward: false,
        left: false,
        right: false,
        jump: false,
        sprint: true,
        yaw: 0,
        pitch: 0,
        dt: 1 / 30,
      },
      TRAINING_ARENA.colliders
    );
  }

  // North wall minZ is 40.0; player radius is 0.4
  assert.ok(state.position.z <= 40 - GAME_CONSTANTS.PLAYER_RADIUS + 0.01);
});

test('raycastAabbs: detects center block hit', () => {
  const origin = { x: 0, y: 1.5, z: -15 };
  const dir = getLookDirection(0, 0);
  const hit = raycastAabbs(origin, dir, 100, TRAINING_ARENA.colliders);

  assert.equal(hit.hit, true);
  assert.equal(hit.colliderId, 'center_block');
  assert.ok(Math.abs(hit.distance - 12) < 0.01);
});

test('WEAPONS: assault rifle and pistol configs are valid', () => {
  assert.equal(WEAPONS.assault_rifle.automatic, true);
  assert.equal(WEAPONS.pistol.automatic, false);
  assert.ok(WEAPONS.assault_rifle.damage > 0);
  assert.ok(WEAPONS.pistol.damage > 0);
});

test('UET_TAXILA_ARENA: all spawn points settle cleanly onto ground', () => {
  for (const sp of UET_TAXILA_ARENA.spawnPoints) {
    let state = {
      position: { ...sp },
      velocity: { x: 0, y: 0, z: 0 },
      grounded: false,
    };
    for (let i = 0; i < 20; i++) {
      state = stepPlayerPhysics(
        state,
        {
          seq: i,
          forward: false,
          backward: false,
          left: false,
          right: false,
          jump: false,
          sprint: false,
          yaw: 0,
          pitch: 0,
          dt: 1 / 30,
        },
        UET_TAXILA_ARENA.colliders
      );
    }
    assert.equal(state.grounded, true);
    assert.ok(Math.abs(state.position.y) < 0.05);
  }
});
