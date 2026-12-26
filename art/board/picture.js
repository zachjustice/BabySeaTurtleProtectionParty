// Draws one item for the store, in the game's light. picture.mjs runs this in the page.
import * as THREE from 'three';
import { ITEMS, look } from './items.js';
THREE.ColorManagement.enabled = true; // as in the game while paint.js works out its light. page.html turns it off for the items' colours
const { TOON, GRASS, shadowMap } = await import('/js/paint.js'); THREE.ColorManagement.enabled = false;
// the store's name for an item, where items.js calls it something else
const NAME = { airhorn: 'horn', sprint: 'turtledash', paintgun: 'paint', ak47: 'ak', spear: 'umbrella', turret: 'turrets' }, own = Object.fromEntries(Object.entries(NAME).map(e => e.reverse()));
export const NAMES = Object.keys(ITEMS).map(n => own[n] || n);
const N = 1400, OUT = 512, FILL = .87, gl = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true });
gl.setSize(N, N, false); gl.setClearColor(0, 0); TOON.side = THREE.DoubleSide;
const live = shadowMap(gl, 2048, 5, 0, 'live'), still = shadowMap(gl, 64, 5, 5, 'fixed');
// o: anything to draw. rot: pitch, yaw, roll. el: how far up the camera is, in radians
export function draw(o, { rot: [p = 0, y = 0, r = 0] = [], el = .25, plain } = {}) {
  const scene = new THREE.Scene(), turned = new THREE.Group(), sized = new THREE.Group(), material = plain ? GRASS : TOON; o.updateMatrixWorld(true); turned.add(o); turned.rotation.set(p, y, r, 'ZXY');
  o.traverse(q => {
    if (!q.isMesh) return; q.frustumCulled = false;
    if (!q.geometry.attributes.color) { const c = q.material.color, k = q.material.isMeshBasicMaterial ? q.material.userData.k ?? 0 : 1, n = q.geometry.attributes.position.count, C = new Float32Array(n * 4); for (let i = 0; i < n; i++) C.set([c.r, c.g, c.b, k], i * 4); q.geometry = q.geometry.clone(); q.geometry.setAttribute('color', new THREE.BufferAttribute(C, 4)); }
    q.material = material;
  });
  const b = new THREE.Box3().setFromObject(turned, true), s = b.getSize(new THREE.Vector3()), k = 6 / Math.max(s.x, s.y, s.z * .8); sized.add(turned); sized.scale.setScalar(k); sized.position.copy(b.getCenter(new THREE.Vector3())).multiplyScalar(-k); scene.add(sized); scene.updateMatrixWorld(true);
  const cam = new THREE.PerspectiveCamera(24, 1, 1, 100); cam.position.set(0, Math.sin(el) * 21, Math.cos(el) * 21); cam.lookAt(0, 0, 0); o.traverse(q => { if (q.isSkinnedMesh) q.skeleton.update(); });
  still(scene, 0, 0); live(scene, 0, 0); gl.setRenderTarget(null); gl.clear(); gl.render(scene, cam); return gl.domElement;
}
// cut to the item, centred, as webp
export function picture(name, room = 58000) {
  look.round = false; const item = ITEMS[NAME[name] || name](), from = draw(item.o, item), c = document.createElement('canvas'), g = c.getContext('2d', { willReadFrequently: true }); c.width = c.height = N; g.drawImage(from, 0, 0);
  const D = g.getImageData(0, 0, N, N).data; let x0 = N, x1 = 0, y0 = N, y1 = 0; for (let i = 0; i < N * N; i++) if (D[i * 4 + 3] > 8) { const x = i % N, y = i / N | 0; x0 = Math.min(x0, x); x1 = Math.max(x1, x + 1); y0 = Math.min(y0, y); y1 = Math.max(y1, y + 1); }
  if (!x0 || !y0 || x1 === N || y1 === N) throw Error(name + ' does not fit');
  const w = x1 - x0, h = y1 - y0, k = OUT * FILL / Math.max(w, h), W = Math.round(w * k), H = Math.round(h * k), out = document.createElement('canvas'), q = out.getContext('2d'); out.width = out.height = OUT; q.imageSmoothingQuality = 'high'; q.drawImage(from, x0, y0, w, h, (OUT - W) >> 1, (OUT - H) >> 1, W, H);
  for (let quality = .92; ; quality -= .06) { const url = out.toDataURL('image/webp', quality); if (url.length * .75 < room || quality < .5) return url; }
}
