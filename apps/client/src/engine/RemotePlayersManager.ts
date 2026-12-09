import {
  Color3,
  Mesh,
  MeshBuilder,
  Scene,
  StandardMaterial,
  TransformNode,
  Vector3,
} from '@babylonjs/core';
import type { RemotePlayerSnapshot } from '../network/NetworkClient.js';

interface RemoteAvatar {
  root: TransformNode;
  body: Mesh;
  head: Mesh;
  targetPos: Vector3;
  targetYaw: number;
  alive: boolean;
}

export class RemotePlayersManager {
  private readonly scene: Scene;
  private readonly avatars = new Map<string, RemoteAvatar>();
  private readonly bodyMat: StandardMaterial;
  private readonly headMat: StandardMaterial;
  private readonly shieldMat: StandardMaterial;

  constructor(scene: Scene) {
    this.scene = scene;

    this.bodyMat = new StandardMaterial('mat_remote_body', scene);
    this.bodyMat.diffuseColor = new Color3(0.85, 0.32, 0.24);

    this.headMat = new StandardMaterial('mat_remote_head', scene);
    this.headMat.diffuseColor = new Color3(0.95, 0.78, 0.58);

    this.shieldMat = new StandardMaterial('mat_remote_shield', scene);
    this.shieldMat.diffuseColor = new Color3(0.35, 0.75, 1.0);
    this.shieldMat.emissiveColor = new Color3(0.1, 0.3, 0.5);
  }

  public syncPlayers(players: Map<string, RemotePlayerSnapshot>, localSessionId: string): void {
    // Remove disconnected players
    for (const [id, avatar] of this.avatars.entries()) {
      if (!players.has(id) || id === localSessionId) {
        avatar.root.dispose();
        this.avatars.delete(id);
      }
    }

    // Add or update remote players
    for (const [id, p] of players.entries()) {
      if (id === localSessionId) continue;

      let avatar = this.avatars.get(id);
      if (!avatar) {
        const root = new TransformNode(`remote_${id}`, this.scene);
        const body = MeshBuilder.CreateBox(
          `remote_body_${id}`,
          { width: 0.72, height: 1.35, depth: 0.48 },
          this.scene
        );
        body.parent = root;
        body.position.set(0, 0.675, 0);
        body.material = this.bodyMat;

        const head = MeshBuilder.CreateBox(
          `remote_head_${id}`,
          { width: 0.38, height: 0.38, depth: 0.38 },
          this.scene
        );
        head.parent = root;
        head.position.set(0, 1.56, 0);
        head.material = this.headMat;

        const gun = MeshBuilder.CreateBox(
          `remote_gun_${id}`,
          { width: 0.1, height: 0.1, depth: 0.5 },
          this.scene
        );
        gun.parent = root;
        gun.position.set(0.24, 1.15, 0.3);
        gun.material = this.bodyMat;

        root.position.set(p.x, p.y, p.z);
        avatar = {
          root,
          body,
          head,
          targetPos: new Vector3(p.x, p.y, p.z),
          targetYaw: p.yaw,
          alive: p.alive,
        };
        this.avatars.set(id, avatar);
      }

      avatar.targetPos.set(p.x, p.y, p.z);
      avatar.targetYaw = p.yaw;
      avatar.alive = p.alive;
      avatar.root.setEnabled(p.alive);
      avatar.body.material = p.spawnProtected ? this.shieldMat : this.bodyMat;
    }
  }

  public update(dt: number): void {
    const lerpFactor = Math.min(1, dt * 16);
    for (const avatar of this.avatars.values()) {
      if (!avatar.alive) continue;
      Vector3.LerpToRef(avatar.root.position, avatar.targetPos, lerpFactor, avatar.root.position);
      const diff = Math.atan2(
        Math.sin(avatar.targetYaw - avatar.root.rotation.y),
        Math.cos(avatar.targetYaw - avatar.root.rotation.y)
      );
      avatar.root.rotation.y += diff * lerpFactor;
    }
  }

  public clear(): void {
    for (const avatar of this.avatars.values()) {
      avatar.root.dispose();
    }
    this.avatars.clear();
  }
}
