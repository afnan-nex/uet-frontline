import {
  Color3,
  Color4,
  DirectionalLight,
  HemisphericLight,
  MeshBuilder,
  Scene,
  SceneLoader,
  StandardMaterial,
  Vector3,
} from '@babylonjs/core';
import '@babylonjs/loaders/glTF';
import type { ArenaDefinition } from '@uet-frontline/shared';

export async function buildArenaVisuals(scene: Scene, arena: ArenaDefinition): Promise<void> {
  scene.clearColor = new Color4(0.55, 0.72, 0.88, 1.0);

  const hemi = new HemisphericLight('hemi_light', new Vector3(0.2, 1, 0.1), scene);
  hemi.intensity = 0.82;
  hemi.groundColor = new Color3(0.24, 0.26, 0.28);

  const sun = new DirectionalLight('sun_light', new Vector3(-0.5, -1, -0.4), scene);
  sun.position = new Vector3(40, 70, 40);
  sun.intensity = 0.9;

  if (arena.id === 'uet_taxila_campus') {
    try {
      const result = await SceneLoader.ImportMeshAsync('', '/models/', 'uet_campus.glb', scene);
      for (const mesh of result.meshes) {
        mesh.isPickable = false;
        mesh.freezeWorldMatrix();
      }
      return;
    } catch (err) {
      console.warn('[ArenaBuilder] Failed to load uet_campus.glb, falling back to collider boxes:', err);
    }
  }

  const mats: Record<string, StandardMaterial> = {
    ground: new StandardMaterial('mat_ground', scene),
    wall: new StandardMaterial('mat_wall', scene),
    cover: new StandardMaterial('mat_cover', scene),
    platform: new StandardMaterial('mat_platform', scene),
  };

  mats.ground.diffuseColor = new Color3(0.32, 0.35, 0.38);
  mats.wall.diffuseColor = new Color3(0.72, 0.68, 0.62);
  mats.cover.diffuseColor = new Color3(0.58, 0.34, 0.24);
  mats.platform.diffuseColor = new Color3(0.48, 0.52, 0.56);

  for (const box of arena.colliders) {
    const sx = box.maxX - box.minX;
    const sy = box.maxY - box.minY;
    const sz = box.maxZ - box.minZ;
    const cx = (box.minX + box.maxX) / 2;
    const cy = (box.minY + box.maxY) / 2;
    const cz = (box.minZ + box.maxZ) / 2;

    const mesh = MeshBuilder.CreateBox(box.id, { width: sx, height: sy, depth: sz }, scene);
    mesh.position.set(cx, cy, cz);
    mesh.material = mats[box.tag ?? 'cover'] ?? mats.cover;
    mesh.isPickable = false;
    mesh.freezeWorldMatrix();
  }
}
