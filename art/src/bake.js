// Paints the sand and sea from above, with the shadows of props and grass.
import * as THREE from 'three';
import { grass } from '../../js/view.js';
export function bake(level) {
  const gl = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }), scene = new THREE.Scene(), T = 512; gl.setSize(T, T); gl.shadowMap.enabled = true; gl.shadowMap.type = THREE.PCFShadowMap; scene.background = new THREE.Color('#e8cf9c');
  const n = 128, d = new Uint8Array(n * 4); for (let i = 0; i < n; i++) d.fill(Math.round(THREE.MathUtils.smoothstep((i + .5) / n * 2 - 1, -.06, .36) * 255), i * 4, i * 4 + 4); const ramp = new THREE.DataTexture(d, n, 1); ramp.minFilter = ramp.magFilter = THREE.LinearFilter; ramp.needsUpdate = true;
  const sun = new THREE.DirectionalLight('#fff0d4', .72 * Math.PI); sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096); sun.shadow.normalBias = .03; sun.shadow.radius = 2.2; Object.assign(sun.shadow.camera, { left: -13, right: 13, top: 13, bottom: -13, near: 5, far: 90 });
  scene.add(sun, sun.target, new THREE.HemisphereLight('#e4ecee', '#f0d9b8', .5 * Math.PI), level, grass());
  const toon = new THREE.MeshToonMaterial({ vertexColors: true, gradientMap: ramp }), ghost = new THREE.MeshBasicMaterial({ colorWrite: false, depthWrite: false, shadowSide: THREE.FrontSide }), [ground, sea, props] = ['ground', 'sea', 'props'].map(n => level.getObjectByName(n)); level.getObjectByName('signs').visible = false;
  scene.traverse(o => { if (!o.isMesh) return; const drawn = o === ground || o === sea; o.layers.set(0); o.material = drawn ? toon : ghost; o.receiveShadow = drawn; o.castShadow = !drawn; });
  const shot = (what, x0, z0, w, h, px, lit) => { ground.visible = what === ground; sea.visible = what === sea; sun.intensity = lit ? .72 * Math.PI : 0; const cv = document.createElement('canvas'), c = cv.getContext('2d'), u = T / px; cv.width = w * px; cv.height = h * px;
    for (let j = 0; j * T < cv.height; j++) for (let i = 0; i * T < cv.width; i++) { const x = x0 + (i + .5) * u, z = z0 + (j + .5) * u, cam = new THREE.OrthographicCamera(-u / 2, u / 2, u / 2, -u / 2, 1, 80); cam.position.set(x, 40, z); cam.up.set(0, 0, -1); cam.lookAt(x, 0, z); sun.target.position.set(x, 0, z); sun.position.set(x - 17, 32, z + 15); gl.render(scene, cam); c.drawImage(gl.domElement, i * T, j * T); }
    return cv.toDataURL('image/png').split(',')[1]; };
  return { lit: shot(ground, -36, -26, 41, 41, 75, true), dark: shot(ground, -36, -26, 41, 41, 75, false), sea: shot(sea, -3, -26, 24, 41, 64, true) }; // same areas as in view.js
}
