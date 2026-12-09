import {
  BoxGeometry,
  Color,
  Group,
  Mesh,
  MeshStandardMaterial,
  Scene,
  Vector3,
} from 'three';
import type { RemotePlayerSnapshot } from '../network/NetworkClient.js';
import { gameToThree, gameYawToThree } from './coords.js';

interface RemoteAvatar {
  root: Group;
  body: Mesh;
  head: Mesh;
  targetPos: Vector3;
  targetYaw: number;
  alive: boolean;
}

export class RemotePlayersManager {
  private readonly scene: Scene;
  private readonly avatars = new Map<string, RemoteAvatar>();
  private readonly bodyMat: MeshStandardMaterial;
  private readonly headMat: MeshStandardMaterial;
  private readonly shieldMat: MeshStandardMaterial;

  constructor(scene: Scene) {
    this.scene = scene;

    this.bodyMat = new MeshStandardMaterial({ color: new Color(0.85, 0.32, 0.24), roughness: 0.8 });
    this.headMat = new MeshStandardMaterial({ color: new Color(0.95, 0.78, 0.58), roughness: 0.7 });
    this.shieldMat = new MeshStandardMaterial({
      color: new Color(0.35, 0.75, 1.0),
      emissive: new Color(0.1, 0.3, 0.5),
    });
  }

  public syncPlayers(players: Map<string, RemotePlayerSnapshot>, localSessionId: string): void {
    // Remove disconnected players
    for (const [id, avatar] of this.avatars.entries()) {
      if (!players.has(id) || id === localSessionId) {
        this.disposeAvatar(avatar);
        this.avatars.delete(id);
      }
    }

    // Add or update remote players
    for (const [id, p] of players.entries()) {
      if (id === localSessionId) continue;

      let avatar = this.avatars.get(id);
      if (!avatar) {
        const root = new Group();
        root.name = `remote_${id}`;

        const body = new Mesh(new BoxGeometry(0.72, 1.35, 0.48), this.bodyMat);
        body.name = `remote_body_${id}`;
        body.position.set(0, 0.675, 0);
        root.add(body);

        const head = new Mesh(new BoxGeometry(0.38, 0.38, 0.38), this.headMat);
        head.name = `remote_head_${id}`;
        head.position.set(0, 1.56, 0);
        root.add(head);

        const gun = new Mesh(new BoxGeometry(0.1, 0.1, 0.5), this.bodyMat);
        gun.name = `remote_gun_${id}`;
        gun.position.set(0.24, 1.15, -0.3);
        root.add(gun);

        const [x, y, z] = gameToThree(p.x, p.y, p.z);
        root.position.set(x, y, z);
        this.scene.add(root);

        avatar = {
          root,
          body,
          head,
          targetPos: new Vector3(x, y, z),
          targetYaw: gameYawToThree(p.yaw),
          alive: p.alive,
        };
        this.avatars.set(id, avatar);
      }

      const [tx, ty, tz] = gameToThree(p.x, p.y, p.z);
      avatar.targetPos.set(tx, ty, tz);
      avatar.targetYaw = gameYawToThree(p.yaw);
      avatar.alive = p.alive;
      avatar.root.visible = p.alive;
      avatar.body.material = p.spawnProtected ? this.shieldMat : this.bodyMat;
    }
  }

  public update(dt: number): void {
    const lerpFactor = Math.min(1, dt * 16);
    for (const avatar of this.avatars.values()) {
      if (!avatar.alive) continue;
      avatar.root.position.lerp(avatar.targetPos, lerpFactor);
      const diff = Math.atan2(
        Math.sin(avatar.targetYaw - avatar.root.rotation.y),
        Math.cos(avatar.targetYaw - avatar.root.rotation.y)
      );
      avatar.root.rotation.y += diff * lerpFactor;
    }
  }

  public clear(): void {
    for (const avatar of this.avatars.values()) {
      this.disposeAvatar(avatar);
    }
    this.avatars.clear();
  }

  private disposeAvatar(avatar: RemoteAvatar): void {
    avatar.root.removeFromParent();
    avatar.root.traverse((obj) => {
      if (obj instanceof Mesh) obj.geometry.dispose();
    });
  }
}
