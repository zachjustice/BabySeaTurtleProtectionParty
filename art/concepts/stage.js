// Draft renders of upgrade ideas. Not part of the game.
import * as THREE from 'three';
import * as W from '../src/world.js';
import { group, put } from '../src/sdf.js';
const NAMES = ['god', 'mecha', 'turrets', 'demons', 'weapons'];
export { NAMES };
const gl = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true }); gl.shadowMap.enabled = true; gl.shadowMap.type = THREE.PCFSoftShadowMap;
const base = new THREE.Scene(); base.background = W.skyDome([[0, '#9ccbd2'], [.3, '#bcd9d2'], [.44, '#ecd9bd'], [.5, '#f3d9b0'], [1, '#f3d9b0']]);
const sun = new THREE.DirectionalLight('#fff0d4', .72 * Math.PI); sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096); sun.shadow.normalBias = .035; sun.shadow.bias = -.0004; sun.shadow.radius = 2.2;
base.add(sun, sun.target, new THREE.HemisphereLight('#e4ecee', '#f0d9b8', .5 * Math.PI));
W.world(base, { zr: [-34, 34], far: 1, waves: 34, seed: 3 });
base.add(W.grass(Array.from({ length: 40 }, (_, i) => [-20 - (i * 7 % 8), -30 + i * 1.5, .9, 16])));
// far shore, as on the title picture
const hill = (x, z, sx, sy, sz, c) => put(new THREE.Mesh(new THREE.SphereGeometry(1, 40, 20), new THREE.MeshBasicMaterial({ color: c })), [x, 0, z], null, [sx, sy, sz]);
const far = group(hill(150, 62, 20, 9, 46, '#b3b98f'), hill(160, 20, 20, 5, 60, '#cdc79d')); base.add(far, put(W.lighthouse(), [138, 7, 56], null, 3));
for (const [y, z, s] of [[42, -46, 5], [50, 6, 3.6], [37, 52, 4.6]]) base.add(put(W.cloud(s), [150, y, z], [0, -Math.PI / 2, 0]));

// cam: t target, yaw round the target (0 looks out to sea), pitch, dist, fov
export async function shoot(name, view, w, h, o = {}) {
  const m = await import(`./${name}.js`), S = m.build(view, o), c = S.cam;
  gl.setPixelRatio(1); gl.setSize(w, h, false);
  const cam = new THREE.PerspectiveCamera(c.fov || 24, w / h, .1, 600), K = Math.cos, N = Math.sin, d = c.dist;
  cam.position.set(c.t[0] - K(c.yaw || 0) * K(c.pitch) * d, c.t[1] + N(c.pitch) * d, c.t[2] + N(c.yaw || 0) * K(c.pitch) * d); cam.lookAt(...c.t);
  const r = c.shadow || 6; Object.assign(sun.shadow.camera, { left: -r, right: r, top: r, bottom: -r, near: 5, far: 110 }); sun.shadow.camera.updateProjectionMatrix();
  const st = c.st || c.t; sun.target.position.set(...st); sun.position.set(st[0] - 27, st[1] + 40, st[2] + 24);
  far.visible = view !== 'game'; base.add(S.root); base.updateMatrixWorld(true);
  // o.layer: 'bg' draws only the beach, 'fg' only the characters, on nothing
  if (o.layer) { const bg = base.background; if (o.layer === 'bg') S.root.visible = false; else { base.background = null; base.children.forEach(c => { if (!c.isLight && c !== S.root && c !== sun.target) { c.userData.was = c.visible; c.visible = false; } }); }
    gl.setClearColor(0, 0); gl.render(base, cam); base.background = bg; base.children.forEach(c => { if ('was' in c.userData) { c.visible = c.userData.was; delete c.userData.was; } }); window.CAM = { pos: cam.position.toArray(), at: c.t, fov: c.fov || 24, ground: W.h(-6, 0) }; }
  else gl.render(base, cam);
  base.remove(S.root);
  S.root.traverse(q => { if (q.isMesh && !q.geometry.keep) q.geometry.dispose(); });
  return gl.domElement.toDataURL(o.jpg ? 'image/jpeg' : 'image/png', .92).split(',')[1];
}
// the camera used in play
export const GAME = (x = -7, z = 0) => ({ t: [x, .2, z], yaw: Math.PI / 2 - .14, pitch: .78, dist: 25, fov: 24, shadow: 14 });
