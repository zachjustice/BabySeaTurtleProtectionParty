// Shared helpers for the draft models.
import * as THREE from 'three';
import { blobGeo, mesh, mat, put, group, cone, flat } from '../src/sdf.js';
import { paint } from '../src/build.js';
import { h } from '../src/world.js';
// sculpted blob with painted colour regions
export function sc(parts, color, o = {}) {
  const p = paint(blobGeo(parts, o), color, o.paint || []), g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(p.pos, 3)); g.setAttribute('normal', new THREE.BufferAttribute(p.nor, 3)); g.setAttribute('color', new THREE.BufferAttribute(p.col, 3)); g.setIndex(new THREE.BufferAttribute(p.idx, 1));
  return mesh(g, mat('#ffffff', { vertexColors: true }));
}
export const glow = (m, c, o) => { m.traverse(q => { if (q.isMesh) { q.material = flat(c, o); q.castShadow = q.receiveShadow = false; } }); return m; };
export const torus = (c, R, r, p, rot, seg = 40) => put(mesh(new THREE.TorusGeometry(R, r, 12, seg), c), p, rot);
export const lathe = (c, pts, p, rot, seg = 40) => put(mesh(new THREE.LatheGeometry(pts.map(q => new THREE.Vector2(...q)), seg), mat(c, { side: 2 })), p, rot);
// flat-coloured flame pointing down -y from the origin. The outer layers show only their far side, so the hot core is always in front.
export function flame(L = 1, R = .2) {
  return group(...[['#e2603f', 1, 1], ['#f3a13f', .72, .74], ['#fff1bd', .42, .46]].map(([c, r, l], i) => glow(mesh(blobGeo([cone([0, -R * .5 * (1 - r), 0], [0, -L * .3 * l, 0], R * .8 * r, R * r), cone([0, -L * .3 * l, 0], [0, -L * l, 0], R * r, .012)], { k: R * .3, res: 34 }), '#fff'), c, { side: i < 2 ? THREE.BackSide : THREE.FrontSide })));
}
export const stand = (o, x, z, yaw = 0, dy = 0) => { o.position.set(x, h(x, z) + dy, z); o.rotation.y = yaw; return o; };
export const SEA = Math.PI / 2, LAND = -Math.PI / 2; // facing the water, facing the camera
export const TURN = { front: 0, side: Math.PI / 2, back: Math.PI, quarter: -.7 };
// hit marks and shots, in world space
const V3 = a => new THREE.Vector3(...a);
export function burst(p, r = .4, c = '#ecc05a') { // the game's hit star, turned to the play camera
  const s = (n, R) => { const q = new THREE.Shape(); for (let i = 0; i < n * 2; i++) { const a = i * Math.PI / n, k = i % 2 ? R * .5 : R * (.85 + .3 * ((i * 7) % 5) / 5); q[i ? 'lineTo' : 'moveTo'](Math.cos(a) * k, Math.sin(a) * k); } return new THREE.ShapeGeometry(q); };
  const g = group(new THREE.Mesh(s(10, r), new THREE.MeshBasicMaterial({ color: '#fff6dc', depthTest: false })), new THREE.Mesh(s(10, r * .65), new THREE.MeshBasicMaterial({ color: c, depthTest: false }))); g.children.forEach((m, i) => { m.renderOrder = 8 + i; }); g.position.set(...p); g.rotation.set(-.78, .14, 0, 'YXZ'); return g;
}
export function shots(a, b, n, make, arc = 0) { // things in flight from a to b, nose along +z
  const A = V3(a), B = V3(b), g = group(), at = t => A.clone().lerp(B, t).add(V3([0, arc * 4 * t * (1 - t), 0])); for (let i = 0; i < n; i++) { const t = (i + .6) / (n + .1), m = make(i, t), p = at(t); m.position.copy(p); m.quaternion.setFromUnitVectors(V3([0, 0, 1]), at(t + .01).sub(p).normalize()); g.add(m); } return g;
}
export const aimYaw = (a, b) => Math.atan2(b[0] - a[0], b[2] - a[2]);
