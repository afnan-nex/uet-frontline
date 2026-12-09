import {
  Camera,
  Color3,
  Mesh,
  MeshBuilder,
  Scene,
  StandardMaterial,
  TransformNode,
  Vector3,
} from '@babylonjs/core';
import type { WeaponId } from '@uet-frontline/shared';

export class WeaponViewModel {
  private readonly root: TransformNode;
  private readonly arNode: TransformNode;
  private readonly pistolNode: TransformNode;
  private readonly muzzleFlash: Mesh;
  private readonly scene: Scene;

  private activeWeapon: WeaponId = 'assault_rifle';
  private recoilOffset = 0;
  private flashTimer = 0;
  private adsBlend = 0;
  private reloadTilt = 0;

  private readonly hipPos = new Vector3(0.24, -0.22, 0.48);
  private readonly adsPos = new Vector3(0.0, -0.155, 0.36);

  constructor(scene: Scene, camera: Camera) {
    this.scene = scene;
    this.root = new TransformNode('weapon_root', scene);
    this.root.parent = camera;
    this.root.position.copyFrom(this.hipPos);

    this.arNode = this.buildAssaultRifle(scene);
    this.pistolNode = this.buildPistol(scene);
    this.pistolNode.setEnabled(false);

    const flashMat = new StandardMaterial('mat_muzzle_flash', scene);
    flashMat.emissiveColor = new Color3(1.0, 0.78, 0.25);
    flashMat.disableLighting = true;
    this.muzzleFlash = MeshBuilder.CreateSphere('muzzle_flash', { diameter: 0.08, segments: 6 }, scene);
    this.muzzleFlash.parent = this.root;
    this.muzzleFlash.position.set(0, 0.03, 0.42);
    this.muzzleFlash.material = flashMat;
    this.muzzleFlash.isVisible = false;
  }

  private buildAssaultRifle(scene: Scene): TransformNode {
    const node = new TransformNode('vm_ar', scene);
    node.parent = this.root;

    const metal = new StandardMaterial('mat_vm_metal', scene);
    metal.diffuseColor = new Color3(0.16, 0.18, 0.21);
    const wood = new StandardMaterial('mat_vm_wood', scene);
    wood.diffuseColor = new Color3(0.45, 0.25, 0.14);

    const receiver = MeshBuilder.CreateBox('ar_rec', { width: 0.06, height: 0.08, depth: 0.36 }, scene);
    receiver.parent = node;
    receiver.material = metal;

    const barrel = MeshBuilder.CreateBox('ar_barrel', { width: 0.025, height: 0.025, depth: 0.32 }, scene);
    barrel.parent = node;
    barrel.position.set(0, 0.02, 0.32);
    barrel.material = metal;

    const handguard = MeshBuilder.CreateBox('ar_guard', { width: 0.05, height: 0.055, depth: 0.18 }, scene);
    handguard.parent = node;
    handguard.position.set(0, 0.005, 0.2);
    handguard.material = wood;

    const mag = MeshBuilder.CreateBox('ar_mag', { width: 0.04, height: 0.14, depth: 0.06 }, scene);
    mag.parent = node;
    mag.position.set(0, -0.09, 0.06);
    mag.rotation.x = 0.22;
    mag.material = metal;

    return node;
  }

  private buildPistol(scene: Scene): TransformNode {
    const node = new TransformNode('vm_pistol', scene);
    node.parent = this.root;

    const slideMat = new StandardMaterial('mat_pistol_slide', scene);
    slideMat.diffuseColor = new Color3(0.22, 0.24, 0.28);
    const gripMat = new StandardMaterial('mat_pistol_grip', scene);
    gripMat.diffuseColor = new Color3(0.1, 0.1, 0.12);

    const slide = MeshBuilder.CreateBox('pistol_slide', { width: 0.04, height: 0.05, depth: 0.22 }, scene);
    slide.parent = node;
    slide.material = slideMat;

    const grip = MeshBuilder.CreateBox('pistol_grip', { width: 0.036, height: 0.11, depth: 0.05 }, scene);
    grip.parent = node;
    grip.position.set(0, -0.065, -0.06);
    grip.rotation.x = -0.2;
    grip.material = gripMat;

    return node;
  }

  public setWeapon(weaponId: WeaponId): void {
    this.activeWeapon = weaponId;
    this.arNode.setEnabled(weaponId === 'assault_rifle');
    this.pistolNode.setEnabled(weaponId === 'pistol');
    this.muzzleFlash.position.z = weaponId === 'assault_rifle' ? 0.5 : 0.16;
  }

  public triggerShoot(targetPoint: Vector3): void {
    this.recoilOffset = this.activeWeapon === 'assault_rifle' ? 0.045 : 0.06;
    this.flashTimer = 0.045;
    this.muzzleFlash.isVisible = true;
    this.spawnTracer(targetPoint);
  }

  private spawnTracer(targetPoint: Vector3): void {
    const start = this.muzzleFlash.getAbsolutePosition().clone();
    this.spawnTracerFromTo(start, targetPoint);
  }

  public spawnTracerFromTo(start: Vector3, targetPoint: Vector3): void {
    const dist = Vector3.Distance(start, targetPoint);
    if (dist < 0.5) return;

    const tracer = MeshBuilder.CreateLines(
      'tracer',
      { points: [start, targetPoint] },
      this.scene
    );
    tracer.color = new Color3(1.0, 0.9, 0.45);
    tracer.alpha = 0.75;
    setTimeout(() => {
      tracer.dispose();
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
        this.muzzleFlash.isVisible = false;
      }
    }

    const pos = Vector3.Lerp(this.hipPos, this.adsPos, this.adsBlend);
    const bob = speed > 0.5 ? Math.sin(performance.now() * 0.012) * 0.008 * (1 - this.adsBlend * 0.7) : 0;
    pos.y += bob - this.reloadTilt * 0.15;
    pos.z -= this.recoilOffset;

    this.root.position.copyFrom(pos);
    this.root.rotation.x = -this.recoilOffset * 1.4 + this.reloadTilt;
  }
}
