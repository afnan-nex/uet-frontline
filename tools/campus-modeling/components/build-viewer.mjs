import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const files = [
  'component_01_terrain.glb',
  'component_02_academic_blocks.glb',
  'component_03_road_network.glb',
  'component_04_boundaries.glb',
  'component_05_vegetation.glb',
];

const embedded = {};
for (const file of files) {
  const buf = fs.readFileSync(path.join(__dirname, file));
  embedded[file] = buf.toString('base64');
}

const html = `<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>UET Taxila 3D Campus — Component Viewer</title>
    <style>
      html, body { margin: 0; padding: 0; width: 100%; height: 100%; overflow: hidden; background: #0d1117; font-family: system-ui, sans-serif; }
      #renderCanvas { width: 100%; height: 100%; display: block; }
      #status { position: fixed; top: 12px; left: 12px; background: rgba(13,17,23,0.82); color: #f0f6fc; padding: 10px 14px; border-radius: 8px; font-size: 13px; border-left: 3px solid #2ea043; }
    </style>
    <script src="https://cdn.babylonjs.com/babylon.js"></script>
    <script src="https://cdn.babylonjs.com/loaders/babylonjs.loaders.min.js"></script>
  </head>
  <body>
    <canvas id="renderCanvas"></canvas>
    <div id="status">Loading UET Taxila GLB components...</div>
    <script>
      const EMBEDDED_GLB = ${JSON.stringify(embedded)};
      const canvas = document.getElementById('renderCanvas');
      const statusEl = document.getElementById('status');
      const engine = new BABYLON.Engine(canvas, true);

      function base64ToBlobUrl(b64) {
        const bin = atob(b64);
        const bytes = new Uint8Array(bin.length);
        for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
        return URL.createObjectURL(new Blob([bytes], { type: 'model/gltf-binary' }));
      }

      async function loadComponent(file, scene) {
        if (window.location.protocol === 'file:') {
          const url = base64ToBlobUrl(EMBEDDED_GLB[file]);
          try {
            return await BABYLON.SceneLoader.ImportMeshAsync('', '', url, scene, null, '.glb');
          } finally {
            URL.revokeObjectURL(url);
          }
        }
        return await BABYLON.SceneLoader.ImportMeshAsync('', './', file, scene);
      }

      async function createScene() {
        const scene = new BABYLON.Scene(engine);
        scene.clearColor = new BABYLON.Color4(0.55, 0.72, 0.88, 1);

        const camera = new BABYLON.ArcRotateCamera('cam', -Math.PI / 2, Math.PI / 3.2, 220, new BABYLON.Vector3(0, 4, -20), scene);
        camera.attachControl(canvas, true);
        camera.maxZ = 1200;

        const hemi = new HemisphericLightIfNeeded(scene);
        const sun = new BABYLON.DirectionalLight('sun', new BABYLON.Vector3(-0.5, -1, -0.4), scene);
        sun.position = new BABYLON.Vector3(80, 140, 80);
        sun.intensity = 0.85;

        const components = ${JSON.stringify(files)};
        const loadedCounts = [];
        for (const file of components) {
          const res = await loadComponent(file, scene);
          loadedCounts.push(file + ' (' + res.meshes.length + ' meshes)');
        }

        const mainBlock = scene.getMeshByName('main_academic_block');
        const heightInfo = mainBlock
          ? 'Main Academic Block height: ' + (mainBlock.getBoundingInfo().boundingBox.extendSizeWorld.y * 2).toFixed(2) + 'm'
          : 'Loaded';

        statusEl.innerHTML = '<strong>UET Taxila Campus (5/5 Components Loaded)</strong><br>' + heightInfo + '<br>' + loadedCounts.join('<br>');
        return scene;
      }

      function HemisphericLightIfNeeded(scene) {
        const h = new BABYLON.HemisphericLight('hemi', new BABYLON.Vector3(0.2, 1, 0.1), scene);
        h.intensity = 0.85;
        return h;
      }

      createScene()
        .then((scene) => {
          engine.runRenderLoop(() => scene.render());
        })
        .catch((err) => {
          statusEl.textContent = 'Error loading components: ' + err.message;
          console.error(err);
        });

      window.addEventListener('resize', () => engine.resize());
    </script>
  </body>
</html>
`;

fs.writeFileSync(path.join(__dirname, 'index.html'), html, 'utf8');
console.log('[build-viewer] Updated index.html with file:// fallback for all 5 GLB components.');
