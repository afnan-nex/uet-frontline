import {
  BoxGeometry,
  Camera,
  Color,
  Group,
  Line,
  LineBasicMaterial,
  Mesh,
  MeshBasicMaterial,
  MeshStandardMaterial,
  Scene,
  SphereGeometry,
  Vector3,
  BufferGeometry,
} from 'three';
import type { Vec3, WeaponId } from '@uet-frontline/shared';
import { gameVecToThree } from './coords.js';

export class WeaponViewModel {
  private readonly root: Group;
  private readonly arNode: Group;
  private readonly pistolNode: Group;
  private readonly sniperNode: Group;
  private readonly muzzleFlash: Mesh;
  private readonly scene: Scene;

  private activeWeapon: WeaponId = 'assault_rifle';
  private recoilOffset = 0;
  private flashTimer = 0;
  private adsBlend = 0;
  private reloadTilt = 0;

  private readonly hipPos = new Vector3(0.24, -0.22, -0.48);
  private readonly adsPos = new Vector3(0.0, -0.155, -0.36);

  constructor(scene: Scene, camera: Camera) {
    this.scene = scene;
    this.root = new Group();
    this.root.name = 'weapon_root';
    camera.add(this.root);
    this.root.position.copy(this.hipPos);

    this.arNode = this.buildAssaultRifle();
    this.pistolNode = this.buildPistol();
    this.sniperNode = this.buildSniper();
    this.pistolNode.visible = false;
    this.sniperNode.visible = false;

    this.muzzleFlash = new Mesh(
      new SphereGeometry(0.04, 6, 6),
      new MeshBasicMaterial({ color: new Color(1.0, 0.78, 0.25) })
    );
    this.muzzleFlash.name = 'muzzle_flash';
    this.root.add(this.muzzleFlash);
    this.muzzleFlash.position.set(0, 0.03, -0.42);
    this.muzzleFlash.visible = false;
  }

  private box(
    parent: Group,
    material: MeshStandardMaterial,
    w: number,
    h: number,
    d: number,
    x = 0,
    y = 0,
    z = 0
  ): Mesh {
    const mesh = new Mesh(new BoxGeometry(w, h, d), material);
    mesh.position.set(x, y, z);
    parent.add(mesh);
    return mesh;
  }

  private buildAssaultRifle(): Group {
    const node = new Group();
    node.name = 'vm_ar';
    this.root.add(node);

    const metal = new MeshStandardMaterial({ color: new Color(0.16, 0.18, 0.21), roughness: 0.6 });
    const wood = new MeshStandardMaterial({ color: new Color(0.45, 0.25, 0.14), roughness: 0.8 });

    this.box(node, metal, 0.06, 0.08, 0.36);
    this.box(node, metal, 0.025, 0.025, 0.32, 0, 0.02, -0.32);
    this.box(node, wood, 0.05, 0.055, 0.18, 0, 0.005, -0.2);
    const mag = this.box(node, metal, 0.04, 0.14, 0.06, 0, -0.09, -0.06);
    mag.rotation.x = -0.22;

    return node;
  }

  private buildPistol(): Group {
    const node = new Group();
    node.name = 'vm_pistol';
    this.root.add(node);

    const slideMat = new MeshStandardMaterial({ color: new Color(0.22, 0.24, 0.28), roughness: 0.5 });
    const gripMat = new MeshStandardMaterial({ color: new Color(0.1, 0.1, 0.12), roughness: 0.9 });

    this.box(node, slideMat, 0.04, 0.05, 0.22);
    const grip = this.box(node, gripMat, 0.036, 0.11, 0.05, 0, -0.065, 0.06);
    grip.rotation.x = 0.2;

    return node;
  }

  private buildSniper(): Group {
    const node = new Group();
    node.name = 'vm_sniper';
    this.root.add(node);

    const gunMetal = new MeshStandardMaterial({ color: new Color(0.11, 0.13, 0.15), roughness: 0.45 });
    const stockMat = new MeshStandardMaterial({ color: new Color(0.24, 0.27, 0.22), roughness: 0.8 });
    const lensMat = new MeshBasicMaterial({ color: new Color(0.18, 0.55, 0.85) });

    // Stock & receiver
    this.box(node, stockMat, 0.055, 0.075, 0.48, 0, -0.01, 0.04);
    this.box(node, gunMetal, 0.045, 0.055, 0.28, 0, 0.02, -0.08);
    // Long precision barrel + muzzle brake
    this.box(node, gunMetal, 0.024, 0.024, 0.58, 0, 0.025, -0.46);
    this.box(node, gunMetal, 0.036, 0.036, 0.06, 0, 0.025, -0.76);
    // Elevated optical scope tube + mounts + front lens
    this.box(node, gunMetal, 0.02, 0.03, 0.02, 0, 0.06, -0.03);
    this.box(node, gunMetal, 0.02, 0.03, 0.02, 0, 0.06, -0.17);
    this.box(node, gunMetal, 0.038, 0.038, 0.26, 0, 0.085, -0.10);
    this.box(node, gunMetal, 0.052, 0.052, 0.06, 0, 0.085, -0.24);
    const lens = new Mesh(new BoxGeometry(0.042, 0.042, 0.008), lensMat);
    lens.position.set(0, 0.085, -0.272);
    node.add(lens);
    // Magazine
    this.box(node, gunMetal, 0.034, 0.07, 0.055, 0, -0.055, -0.06);
    return node;
  }

  public setWeapon(weaponId: WeaponId): void {
    this.activeWeapon = weaponId;
    this.arNode.visible = weaponId === 'assault_rifle';
    this.pistolNode.visible = weaponId === 'pistol';
    this.sniperNode.visible = weaponId === 'sniper';
    this.muzzleFlash.position.z = weaponId === 'sniper' ? -0.78 : weaponId === 'assault_rifle' ? -0.5 : -0.16;
  }

  public setScopedHidden(hidden: boolean): void {
    this.root.visible = !hidden;
  }

  public triggerShoot(targetPoint: Vec3): void {
    this.recoilOffset = this.activeWeapon === 'sniper' ? 0.095 : this.activeWeapon === 'assault_rifle' ? 0.045 : 0.06;
    this.flashTimer = 0.045;
    this.muzzleFlash.visible = true;

    const start = new Vector3();
    this.muzzleFlash.getWorldPosition(start);
    const [tx, ty, tz] = gameVecToThree(targetPoint);
    this.spawnTracerThree(start, new Vector3(tx, ty, tz));
  }

  public spawnTracerFromTo(start: Vec3, targetPoint: Vec3): void {
    const [sx, sy, sz] = gameVecToThree(start);
    const [tx, ty, tz] = gameVecToThree(targetPoint);
    this.spawnTracerThree(new Vector3(sx, sy, sz), new Vector3(tx, ty, tz));
  }

  private spawnTracerThree(start: Vector3, targetPoint: Vector3): void {
    if (start.distanceTo(targetPoint) < 0.5) return;

    const geometry = new BufferGeometry().setFromPoints([start, targetPoint]);
    const material = new LineBasicMaterial({
      color: new Color(1.0, 0.9, 0.45),
      transparent: true,
      opacity: 0.75,
    });
    const tracer = new Line(geometry, material);
    tracer.name = 'tracer';
    this.scene.add(tracer);
    setTimeout(() => {
      tracer.removeFromParent();
      geometry.dispose();
      material.dispose();
    }, 55);
  }

  public update(dt: number, isAds: boolean, isReloading: boolean, speed: number): void {
    const targetAds = isAds && !isReloading ? 1 : 0;
    this.adsBlend += (targetAds - this.adsBlend) * Math.min(1, dt * 14);
    this.recoilOffset = Math.max(0, this.recoilOffset - dt * 0.35);

    const targetTilt = isReloading ? 0.55 : 0;
    this.reloadTilt += (targetTilt - this.reloadTilt) * Math.min(1, dt * 10);

    if (this.flashTimer > 0) {
      this.flashTimer -= dt;
      if (this.flashTimer <= 0) {
        this.muzzleFlash.visible = false;
      }
    }

    const pos = this.hipPos.clone().lerp(this.adsPos, this.adsBlend);
    const bob = speed > 0.5 ? Math.sin(performance.now() * 0.012) * 0.008 * (1 - this.adsBlend * 0.7) : 0;
    pos.y += bob - this.reloadTilt * 0.15;
    pos.z += this.recoilOffset;

    this.root.position.copy(pos);
    this.root.rotation.x = this.recoilOffset * 1.4 - this.reloadTilt;
  }
}
