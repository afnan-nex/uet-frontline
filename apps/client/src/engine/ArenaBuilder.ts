import {
  BoxGeometry,
  Color,
  DirectionalLight,
  DoubleSide,
  HemisphereLight,
  Mesh,
  MeshStandardMaterial,
  Scene,
} from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import type { ArenaDefinition } from '@uet-frontline/shared';
import { gameToThree } from './coords.js';

export async function buildArenaVisuals(scene: Scene, arena: ArenaDefinition): Promise<void> {
  scene.background = new Color(0.55, 0.72, 0.88);

  const hemi = new HemisphereLight(0xe8f2ff, 0x3d4247, 1.4);
  scene.add(hemi);

  const sun = new DirectionalLight(0xfff4e0, 2.0);
  sun.position.set(40, 70, -40);
  scene.add(sun);

  if (arena.id === 'uet_taxila_campus') {
    try {
      const gltf = await new GLTFLoader().loadAsync('/models/uet_campus.glb');
      // Blockbench divides Free-format coordinates by 16 on glTF export;
      // scale back up by 16 so 1 Blockbench unit = 1 meter (matches osm_colliders.ts & spawns).
      gltf.scene.scale.setScalar(16);
      gltf.scene.updateMatrix();
      gltf.scene.traverse((obj) => {
        if ((obj as Mesh).isMesh) {
          const mesh = obj as Mesh;
          const mats = Array.isArray(mesh.material) ? mesh.material : [mesh.material];
          for (const m of mats) {
            if (m) {
              m.side = DoubleSide;
              m.needsUpdate = true;
            }
          }
        }
        if (obj !== gltf.scene) {
          obj.matrixAutoUpdate = false;
          obj.updateMatrix();
        }
      });
      scene.add(gltf.scene);
      return;
    } catch (err) {
      console.warn('[ArenaBuilder] Failed to load uet_campus.glb, falling back to collider boxes:', err);
    }
  }

  const mats: Record<string, MeshStandardMaterial> = {
    ground: new MeshStandardMaterial({ color: new Color(0.32, 0.35, 0.38), roughness: 1 }),
    wall: new MeshStandardMaterial({ color: new Color(0.72, 0.68, 0.62), roughness: 0.9 }),
    cover: new MeshStandardMaterial({ color: new Color(0.58, 0.34, 0.24), roughness: 0.9 }),
    platform: new MeshStandardMaterial({ color: new Color(0.48, 0.52, 0.56), roughness: 0.8 }),
  };

  for (const box of arena.colliders) {
    const sx = box.maxX - box.minX;
    const sy = box.maxY - box.minY;
    const sz = box.maxZ - box.minZ;
    const cx = (box.minX + box.maxX) / 2;
    const cy = (box.minY + box.maxY) / 2;
    const cz = (box.minZ + box.maxZ) / 2;

    const mesh = new Mesh(
      new BoxGeometry(sx, sy, sz),
      mats[box.tag ?? 'cover'] ?? mats.cover
    );
    mesh.name = box.id;
    const [x, y, z] = gameToThree(cx, cy, cz);
    mesh.position.set(x, y, z);
    mesh.matrixAutoUpdate = false;
    mesh.updateMatrix();
    scene.add(mesh);
  }
}
