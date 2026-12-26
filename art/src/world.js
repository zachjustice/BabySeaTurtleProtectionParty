import * as THREE from 'three';
import { V, cone, ell, box, above, blob, blobGeo, mesh, sph, cyl, rbox, tube, stick, group, put, mat, rng } from './sdf.js';
import { broom } from './characters.js';

export const PAL = { sand: '#ead9b2', sandLo: '#e0cca0', sandHi: '#f1e3c2', wet: '#cdb288', damp: '#dcc79d', soak: '#bfa179', foam: '#f7f3e7', w1: '#a9d2c6', w2: '#82bdb9', w3: '#62a5aa', w4: '#4c8d99', wood: '#a98660', woodD: '#7d5f45', coral: '#de6b55', gold: '#ecc05a' };
import { shore, h } from '../../js/terrain.js';
export { shore, h };
// ---- hand-made low shapes. They already have few triangles, so level.js does not cut them ----
// hard or soft normals come from the shape, so flat faces stay one clean colour
const made = (P, N, I, color) => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setIndex(I); const m = mesh(g, color); m.userData.made = true; return m; };
// f(u, v) -> [x, y, z], u around, v along. Faces dP/dv x dP/du
export function surf(color, f, nu, nv) {
  const P = [], N = [], I = [], e = 1e-3, d = (a, b) => V(b[0] - a[0], b[1] - a[1], b[2] - a[2]);
  for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) { const u = i / nu, v = j / nv, u0 = Math.max(0, u - e), u1 = Math.min(1, u + e), q = Math.min(1 - 2 * e, Math.max(2 * e, v)); P.push(...f(u, v)); const n = d(f(u, q - e), f(u, q + e)).cross(d(f(u0, q), f(u1, q))).normalize(); N.push(n.x, n.y, n.z); }
  for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const a = j * (nu + 1) + i, b = a + nu + 1; I.push(a, b, a + 1, a + 1, b, b + 1); }
  return made(P, N, I, color);
}
// spun shape. path: [r, y] up the outside, in over the top, down the inside. Smooth along one path
export function spin(color, path, seg = 18) {
  const P = [], N = [], I = [], n = path.map((p, i) => { let x = 0, y = 0; for (const [a, b] of [[path[i - 1], p], [p, path[i + 1]]]) if (a && b) { const l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; x += (b[1] - a[1]) / l; y -= (b[0] - a[0]) / l; } const l = Math.hypot(x, y) || 1; return [x / l, y / l]; });
  path.forEach(([r, y], j) => { for (let i = 0; i <= seg; i++) { const a = i / seg * 2 * Math.PI, c = Math.cos(a), s = Math.sin(a); P.push(r * c, y, r * s); N.push(n[j][0] * c, n[j][1], n[j][0] * s); } });
  for (let j = 0; j < path.length - 1; j++) for (let i = 0; i < seg; i++) { const a = j * (seg + 1) + i, b = a + seg + 1; if (path[j][0] > 0) I.push(a, b, a + 1); if (path[j + 1][0] > 0) I.push(a + 1, b, b + 1); if (path[j][0] <= 0) I.pop(), I.pop(), I.pop(), I.push(a, b, b + 1); }
  return made(P, N, I, color);
}
// box with bevelled edges, 44 triangles. h: half sizes. top: how much narrower the top is
export function cbox(color, h, b = .01, p, rot, top = 1) {
  const P = [], N = [], I = [], id = {}, S = [-1, 1]; b = Math.min(b, ...h.map(v => v * .95));
  for (let k = 0; k < 3; k++) for (const s of S) for (const t of S) for (const w of S) { const q = [0, 0, 0], n = [0, 0, 0], K = (k + 1) % 3, L = (k + 2) % 3; q[k] = s * h[k]; q[K] = t * (h[K] - b); q[L] = w * (h[L] - b); n[k] = s; const y = q[1] > 0 ? top : 1; id[[k, ...[0, 1, 2].map(i => i === k ? s : i === K ? t : w)]] = P.length / 3; P.push(q[0] * y, q[1], q[2] * y); N.push(...n); }
  const tri = (a, c, d) => { const v = i => V(P[i * 3], P[i * 3 + 1], P[i * 3 + 2]), m = v(a).add(v(c)).add(v(d)), n = v(c).sub(v(a)).cross(v(d).sub(v(a))); n.dot(m) > 0 ? I.push(a, c, d) : I.push(a, d, c); }, quad = (a, c, d, e) => { tri(a, c, d); tri(a, d, e); };
  for (let k = 0; k < 3; k++) for (const s of S) { const i = (t, w) => { const g = [0, 0, 0]; g[k] = s; g[(k + 1) % 3] = t; g[(k + 2) % 3] = w; return id[[k, ...g]]; }; quad(i(-1, -1), i(1, -1), i(1, 1), i(-1, 1)); }
  for (let k = 0; k < 3; k++) for (const t of S) for (const w of S) { const K = (k + 1) % 3, L = (k + 2) % 3, g = s => { const a = [0, 0, 0]; a[k] = s; a[K] = t; a[L] = w; return a; }; quad(id[[K, ...g(-1)]], id[[K, ...g(1)]], id[[L, ...g(1)]], id[[L, ...g(-1)]]); }
  for (const x of S) for (const y of S) for (const z of S) tri(id[[0, x, y, z]], id[[1, x, y, z]], id[[2, x, y, z]]);
  return put(made(P, N, I, color), p, rot);
}
// plain box without a bottom, 10 triangles. s: half sizes
const slat = (() => { const P = [], N = [], I = []; for (const [n, q] of [[[0, 0, 1], [[-1, -1, 1], [1, -1, 1], [1, 1, 1], [-1, 1, 1]]], [[0, 0, -1], [[1, -1, -1], [-1, -1, -1], [-1, 1, -1], [1, 1, -1]]], [[1, 0, 0], [[1, -1, 1], [1, -1, -1], [1, 1, -1], [1, 1, 1]]], [[-1, 0, 0], [[-1, -1, -1], [-1, -1, 1], [-1, 1, 1], [-1, 1, -1]]], [[0, 1, 0], [[-1, 1, 1], [1, 1, 1], [1, 1, -1], [-1, 1, -1]]]]) { const k = P.length / 3; q.forEach(v => { P.push(...v); N.push(...n); }); I.push(k, k + 1, k + 2, k, k + 2, k + 3); } return (c, s, p, r, front) => { const m = put(made(P, N, I, c), p, r, s); if (front) m.geometry.setIndex(I.filter((_, i) => i < 6 || i > 11)); return m; }; })();
const cord = (color, pts, r, seg = 12, rad = 6) => { const m = tube(color, pts, r, seg, rad); m.userData.made = true; return m; };
const orb = (color, r, p, rot, a = 12, b = 8) => { const m = put(mesh(new THREE.SphereGeometry(1, a, b), color), p, rot, r); m.userData.made = true; return m; };
export const at = (o, x, z, ry = 0, dy = 0, s = 1) => { o.position.set(x, h(x, z) + dy, z); o.rotation.y = ry; o.scale.multiplyScalar(s); return o; };
export function strip(s0, s1, z0, z1, color, off, n = 8, dz = .12) {
  const nz = Math.ceil((z1 - z0) / dz), P = [], I = [];
  for (let j = 0; j <= nz; j++) { const z = z0 + (z1 - z0) * j / nz, a = shore(z) + s0(z), b = shore(z) + s1(z); for (let i = 0; i <= n; i++) { const t = i / n, x = a + (b - a) * (b - a > 6 ? t * t * t : t); P.push(x, Math.max(h(x, z), 0) + off, z); } }
  for (let j = 0; j < nz; j++) for (let i = 0; i < n; i++) { const a = j * (n + 1) + i, b = a + n + 1; I.push(a, b, a + 1, a + 1, b, b + 1); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals();
  const m = mesh(g, color); m.castShadow = false; return m;
}
export function patch(cx, cz, rx, rz, color, seed = 1, off = .008, wob = .25, rot = 0) {
  const r = rng(seed), ph = [r() * 6, r() * 6, r() * 6], N = 48, M = 6, P = [cx, Math.max(0, h(cx, cz)) + off, cz], I = [];
  for (let j = 1; j <= M; j++) for (let i = 0; i < N; i++) { const a = i / N * 6.2832, k = (1 + wob * (.5 * Math.sin(2 * a + ph[0]) + .35 * Math.sin(3 * a + ph[1]) + .2 * Math.sin(5 * a + ph[2]))) * j / M, u = Math.cos(a) * rx * k, w = Math.sin(a) * rz * k, x = cx + u * Math.cos(rot) + w * Math.sin(rot), z = cz - u * Math.sin(rot) + w * Math.cos(rot); P.push(x, Math.max(0, h(x, z)) + off, z); }
  for (let i = 0; i < N; i++) { const n = (i + 1) % N; I.push(0, 1 + n, 1 + i); for (let j = 0; j < M - 1; j++) { const a = 1 + j * N + i, b = 1 + j * N + n, c = a + N, d = b + N; I.push(a, b, c, b, d, c); } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals();
  const m = mesh(g, color, { side: 2 }); m.castShadow = false; return m;
}
export function ring(cx, cz, r, w, y = .03) { const m = put(mesh(new THREE.RingGeometry(r - w, r, 48), PAL.foam), [cx, y, cz], [-Math.PI / 2, 0, 0], [1, .85, 1]); m.castShadow = false; return m; }
const bladeG = (() => { const g = new THREE.ConeGeometry(.022, 1, 6, 8); g.translate(0, .5, 0); const p = g.attributes.position; for (let i = 0; i < p.count; i++) { const y = p.getY(i); p.setX(i, p.getX(i) + .38 * y * y); p.setY(i, y - .12 * y * y); } g.computeVertexNormals(); return g; })();
export function grass(list, seed = 5) { // [x,z,height,n]
  const r = rng(seed), tot = list.reduce((a, l) => a + l[3], 0), m = new THREE.InstancedMesh(bladeG, mat('#ffffff'), tot), D = new THREE.Object3D(), C = ['#93a56f', '#a3ad72', '#7f9764', '#b9b27a', '#c9ba80'].map(c => new THREE.Color(c)); let k = 0;
  for (const [x, z, H, n] of list) for (let i = 0; i < n; i++) { const a = r() * 6.28, q = r() * .16 * H; D.position.set(x + Math.cos(a) * q, h(x, z) - .04, z + Math.sin(a) * q); D.rotation.set(0, -a + (r() - .5), 0); D.scale.set(H * (.5 + r() * .9), H * (.6 + r() * .55), 1.2 * Math.max(.7, H)); D.updateMatrix(); m.setMatrixAt(k, D.matrix); m.setColorAt(k++, C[Math.floor(r() * 5)]); }
  m.castShadow = m.receiveShadow = true; return m;
}
export function world(scene, o = {}) {
  const { zr = [-26, 14], sea = 70 } = o, W = new THREE.Group(); scene.add(W);
  const x0 = -36, x1 = 5, nx = o.coarse ? 120 : 230, nz = Math.round((zr[1] - zr[0]) * (o.coarse ? 2.6 : 5.5)), g = new THREE.PlaneGeometry(x1 - x0, zr[1] - zr[0], nx, nz); g.rotateX(-Math.PI / 2); g.translate((x0 + x1) / 2, 0, (zr[0] + zr[1]) / 2);
  const p = g.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i), d = x - shore(z); p.setY(i, h(x, z) - (o.coarse && d > .3 ? Math.min(.5, (d - .3) * .5) : 0)); } g.computeVertexNormals(); W.add(mesh(g, PAL.sand));
  const water = (a, b, c, y) => W.add(strip(typeof a === 'function' ? a : () => a, typeof b === 'function' ? b : () => b, zr[0], zr[1], c, y, b === sea ? (o.coarse ? 14 : 30) : o.coarse ? 3 : 8, o.coarse ? b === sea ? .45 : .11 : .12)).children.at(-1).userData.sea = ![PAL.wet, PAL.damp, PAL.soak].includes(c);
  const damp = z => -2.3 + .35 * Math.sin(z * .8) + .15 * Math.sin(z * 2.1);
  water(z => damp(z) - .2 - .07 * Math.sin(z * 1.7 + 1), z => .3, PAL.damp, .011); water(damp, z => .3, PAL.wet, .013);
  // each wave leaves a round lobe on the sand
  const lobe = z => { const a = z * .95 + .5 * Math.sin(z * .4); return Math.sqrt(Math.sin(a) ** 2 + .05); }, edge = z => -.42 + .28 * Math.sin(z * .9 + 2) - .34 * lobe(z);
  water(z => edge(z) - .2, z => .3, PAL.soak, .03);
  water(edge, z => edge(z) + .3 + .1 * Math.sin(z * 2.3) + .05 * Math.sin(z * 5.1), PAL.foam, .022);
  water(z => edge(z) + .06, sea, PAL.w1, .016);
  for (let z = zr[0] + .6, i = 0; z < zr[1] - 3; i++) { const z0 = z, L = 1.7 + (i * 7 % 5) * .35; z += L + .35 + (i * 3 % 4) * .2; const c = q => edge(q) + .62 + .1 * Math.sin(q * 2.9 + i), w = q => .045 * Math.sqrt(Math.max(0, Math.sin(Math.PI * Math.min(1, Math.max(0, (q - z0) / L))))); W.add(strip(q => c(q) - w(q), q => c(q) + w(q), z0, z0 + L, PAL.foam, .03, 1, .22)); W.children.at(-1).userData.sea = true; }
  water(z => 1.5 + .4 * Math.sin(z * .7), sea, PAL.w2, .022);
  water(z => 4.6 + .7 * Math.sin(z * .5 + 1), sea, PAL.w3, .028);
  water(z => 11 + 1 * Math.sin(z * .35 + 2), sea, PAL.w4, .034);
  if (o.far) { const f = put(mesh(new THREE.PlaneGeometry(900, 1600), PAL.w4), [465, .03, 0], [-Math.PI / 2, 0, 0]); f.castShadow = false; W.add(f); }
  const r = rng(o.seed || 3);
  for (let i = 0; i < (o.waves ?? 26); i++) { const z0 = zr[0] + r() * (zr[1] - zr[0]), L = 1.2 + r() * 3.5, s0 = [.9, 2.2, 3.4, 5.6, 7.6, 10, 13][i % 7] + r() * .6, th = .05 + r() * .06; if (o.avoid && z0 + L > o.avoid[0] && z0 < o.avoid[1] && s0 < o.avoid[2]) continue; W.add(strip(z => s0 + .22 * Math.sin(z * 1.3 + i), z => s0 + .22 * Math.sin(z * 1.3 + i) + th * Math.sqrt(Math.max(0, Math.sin(Math.PI * Math.min(1, Math.max(0, (z - z0) / L))))), z0, z0 + L, PAL.foam, .042, 1, .2)); W.children.at(-1).userData.sea = true; }
  for (let i = 0; i < 26; i++) W.add(patch(-3.5 - r() * 15, zr[0] + r() * (zr[1] - zr[0]), .5 + r() * 1.3, .3 + r() * .7, i % 2 ? '#e4d1a6' : '#efe0bb', i + 9, .005 + i * .0002, .5, r() * 3));
  for (let i = 0; i < 46; i++) { const x = -1.5 - r() * 16, z = zr[0] + r() * (zr[1] - zr[0]), k = i % 4; W.add(at(k == 0 ? shell(['#e9b8a2', '#f3e6d0', '#d9a08c'][i % 3]) : put(spin(['#b6a58a', '#cbb793', '#a4998a'][k - 1], [[1, -.2], [.86, .6], [0, 1]], 8), null, null, [.045 + r() * .03, .034, .042]), x, z, r() * 6, .01)); W.children.at(-1).userData.prop = true; }
  return W;
}
export const shell = c => { // scallop: ribs fan out from the hinge
  const g = group(), n = 5, w = 2.5, L = new THREE.Color(c).lerp(new THREE.Color('#fff8ea'), .55).getStyle();
  for (let k = 0; k < n; k++) g.add(surf(k % 2 ? L : c, (u, v) => { const a = -w + (k + u) / n * 2 * w, b = 1 + .07 * Math.sin(Math.PI * u), x = Math.sin(a) * .105 * b * v, z = -.08 + (Math.cos(a) * .1 * b + .08) * v; return [x, .004 + .056 * Math.sqrt(Math.max(.01, 1 - (x / .118) ** 2 - (z / .112) ** 2)) * (.15 + .85 * Math.sqrt(v)), z]; }, 2, 3));
  g.add(slat(c, [.032, .012, .012], [0, .012, -.082])); return g;
};
export const starfish = () => { const g = group(blob([ell([0, .02, 0], [.055, .034, .055]), ...[0, 1, 2, 3, 4].map(i => cone([0, .02, 0], [Math.sin(i * 1.2566) * .128, .012, Math.cos(i * 1.2566) * .128], .042, .017))], '#e08a63', { k: .022, key: 'star', res: 40 })); g.children[0].userData.err = .003;
  for (let i = 0; i < 5; i++) for (const [q, y, r] of [[.055, .05, .0105], [.097, .037, .0085]]) g.add(put(spin('#fbe3c4', [[r, -.004], [0, r * .6]], 6), [Math.sin(i * 1.2566) * q, y, Math.cos(i * 1.2566) * q])); g.add(put(spin('#fbe3c4', [[.012, -.004], [0, .007]], 6), [0, .054, 0])); return g; };
export function tracks(pts, seed = 2) { // hatchling trail
  const cu = new THREE.CatmullRomCurve3(pts.map(p => V(p[0], 0, p[1]))), L = cu.getLength(), n = Math.floor(L / .17), g = group();
  for (let i = 0; i < n; i++) { const t = i / n, p = cu.getPointAt(t), d = cu.getTangentAt(t), s = i % 2 ? 1 : -1, x = p.x - d.z * s * .17, z = p.z + d.x * s * .17; g.add(patch(x, z, .085, .026, '#cbb489', i, .012, .1, Math.atan2(-d.z, d.x) + s * .75)); }
  return g;
}
export function steps(pts) { const cu = new THREE.CatmullRomCurve3(pts.map(p => V(p[0], 0, p[1]))), n = Math.floor(cu.getLength() / .42), g = group(); for (let i = 0; i < n; i++) { const p = cu.getPointAt(i / n), d = cu.getTangentAt(i / n), s = i % 2 ? 1 : -1; g.add(patch(p.x - d.z * s * .1, p.z + d.x * s * .1, .13, .055, '#cbb489', 3, .013, .15, Math.atan2(-d.z, d.x))); } return g; }
export function fence(pts, seed = 4) {
  const r = rng(seed), cu = new THREE.CatmullRomCurve3(pts.map(p => V(p[0], 0, p[1]))), n = Math.floor(cu.getLength() / .17), g = group(), up = [[], []];
  for (let i = 0; i <= n; i++) {
    const p = cu.getPointAt(i / n), t = cu.getTangentAt(i / n), y = h(p.x, p.z), big = i % 9 == 0, ln = (r() - .5) * .12, ry = Math.atan2(-t.z, t.x), k = i * 7 % 5;
    if (big) { g.add(slat(PAL.woodD, [.05, .57, .05], [p.x, y + .45, p.z], [0, ry, ln * .6]), put(cbox('#a5835f', [.056, .03, .056], .02), [p.x - Math.sin(ln * .6) * .57, y + 1.03, p.z], [0, ry, ln * .6])); }
    else g.add(slat(['#bb9d77', '#a58763', '#cbb088'][i % 3], [.036, .455 + (k - 2) * .014, .013], [p.x, y + .42 + (k - 2) * .014, p.z], [0, ry, ln], true));
    if (i % 3 == 0 || i === n) { up[0].push([p.x, y + .3, p.z]); up[1].push([p.x, y + .68, p.z]); }
  }
  for (const u of up) g.add(cord('#5f5a50', u.map(q => [q[0], q[1], q[2] + .018]), .0095, u.length - 1, 3)); return g;
}
const texCache = {};
export function textPlane(w, hh, draw, px = 256) { const c = document.createElement('canvas'); c.width = w * px; c.height = hh * px; const x = c.getContext('2d'); x.scale(px, px); draw(x, w, hh); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; const m = new THREE.Mesh(new THREE.PlaneGeometry(w, hh), new THREE.MeshToonMaterial({ map: t, transparent: true, gradientMap: mat('#fff').gradientMap })); m.receiveShadow = true; return m; }
export function sign(lines, o = {}) { // routed park sign
  const { w = 1.3, hh = .5, y = 1.05, arrow = 0, bg = '#6d4c37', size = .2, post = .75 } = o, g = group();
  for (const s of [-1, 1]) { const x = s * w * .5 * post, t = y + hh / 2 + .12; g.add(cbox(PAL.woodD, [.055, t / 2 + .1, .05], .014, [x, t / 2 - .1, -.075]), cbox('#a5835f', [.062, .03, .057], .022, [x, t, -.075])); }
  g.add(cbox('#94694c', [w / 2 + .022, hh / 2 + .022, .032], .014, [0, y, -.006]), cbox(bg, [w / 2 - .004, hh / 2 - .004, .034], .012, [0, y, .004])); // light rim so the board stands off the fence

  g.add(put(textPlane(w, hh, (x) => { x.strokeStyle = x.fillStyle = '#f5e6bd'; x.lineWidth = .014; x.beginPath(); x.roundRect(.05, .05, w - .1, hh - .1, .05); x.stroke(); x.textAlign = 'center'; x.textBaseline = 'middle'; lines.forEach((l, i) => { x.font = `700 ${l[1] || size}px Grand`; x.fillText(l[0], w / 2 - (arrow ? .13 : 0), hh / 2 + .015 + (i - (lines.length - 1) / 2) * size * 1.12); }); if (arrow) { x.lineWidth = .045; x.lineCap = x.lineJoin = 'round'; x.beginPath(); x.moveTo(w - .4, hh / 2); x.lineTo(w - .16, hh / 2); x.moveTo(w - .26, hh / 2 - .09); x.lineTo(w - .16, hh / 2); x.lineTo(w - .26, hh / 2 + .09); x.stroke(); } }), [0, y, .043]));
  return g;
}
export function nest() {
  const g = group(), r = rng(11), T = 2 * Math.PI, low = a => 1 - .45 * Math.max(0, Math.cos(a)) ** 3; // lower on the sea side, where they climb out
  const bank = (c, a, b, n) => g.add(surf(c, (u, v) => { const t = u * T, w = 1 + .025 * Math.sin(3 * t + 1) + .02 * Math.sin(5 * t), q = a + (b - a) * v, y = q > .78 ? Math.cos((q - .78) / .26 * Math.PI / 2) : Math.cos((.78 - q) / .3 * Math.PI / 2) ** .8; return [Math.cos(t) * q * w, .19 * low(t) * Math.max(0, y) - .008 * (q > 1), Math.sin(t) * q * w]; }, 36, n));
  bank(PAL.sandHi, 1.04, .7, 4); bank('#dcc191', .7, .48, 2); g.add(spin('#b89766', [[.56, .03], [.36, .034]], 32), spin('#97774e', [[.38, .034], [.2, .036], [0, .036]], 28));
  for (const [x, z, y, s] of [[-.05, -.12, .085, 1], [.16, .05, .085, .97], [-.13, .1, .085, 1.02], [.02, -.02, .2, .95], [.09, -.27, .08, .94]]) g.add(orb('#fbf6ea', [.108 * s, .104 * s, .108 * s], [x, y, z], null, 12, 8));
  // hatched: cups with a broken edge
  for (const [a, q, x, z, s] of [[.75, .41, .5, -.5, 1], [2.0, .4, .3, .55, 1.05], [2.95, .42, -.35, .5, .95], [4.0, .4, -.6, -.2, 1], [5.75, .44, .4, -.6, .95]]) {
    const R = .11 * s, e = u => { const k = u * 6 % 1; return 1.62 + .3 * (k < .01 || k > .99 ? 1 : 0) + .2 * Math.sin(u * T + a); }, cup = (c, rr, dir) => surf(c, (u, v) => { const t = u * T, f = e(u) * (dir ? 1 - v : v); return [Math.cos(t) * Math.sin(f) * rr, -Math.cos(f) * rr, Math.sin(t) * Math.sin(f) * rr]; }, 12, 3);
    g.add(put(group(cup('#fbf6ea', R, 0), cup('#eadfc6', R * .88, 1), surf('#fffaf0', (u, v) => { const t = u * T, f = e(u), rr = R * (1 - .12 * v); return [Math.cos(t) * Math.sin(f) * rr, -Math.cos(f) * rr, Math.sin(t) * Math.sin(f) * rr]; }, 12, 1)), [Math.cos(a) * q, .1, Math.sin(a) * q], [x, r() * 6, z]));
  }
  for (const [a, q] of [[1.35, .33], [5.1, .36], [3.5, .5]]) g.add(put(cbox('#fbf6ea', [.035, .008, .024], .006), [Math.cos(a) * q, .05, Math.sin(a) * q], [.2, a * 3, .25])); // bits of shell
  return g;
}
export function stakes(R = 1.7, gap = [], flags = false) {
  const g = group(), P = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([x, z]) => [x * R, z * R]);
  P.forEach(([x, z], i) => { const k = put(group(cbox('#c3a57d', [.05, .55, .05], .012, [0, 0, 0]), cbox(PAL.coral, [.056, .065, .056], .014, [0, .47, 0]), cbox('#d9bd93', [.05, .03, .05], .024, [0, .555, 0])), [x, .5, z], [(i % 2 - .5) * .08, 0, (i - 1.5) * .05]); for (const y of [.315, .355]) k.add(put(spin('#e58a54', [[.06, -.022], [.079, 0], [.06, .022]], 10), [0, y, 0])); g.add(k); });
  for (let i = 0; i < 4; i++) { if (gap.includes(i)) continue; const a = P[i], b = P[(i + 1) % 4], n = 14, v = []; for (let j = 0; j <= n; j++) { const t = j / n; v.push([a[0] + (b[0] - a[0]) * t, .84 - .42 * t * (1 - t), a[1] + (b[1] - a[1]) * t]); } g.add(cord('#e58a54', v, .024, 12, 5)); }
  return g;
}
export function bunting(a, b, sag = .3, n = 12, cols = [PAL.coral, PAL.gold, '#6aa79c', '#f7efdc', '#8f86ad']) {
  const g = group(), P = []; for (let i = 0; i <= n; i++) { const t = i / n; P.push([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t - sag * 4 * t * (1 - t), a[2] + (b[2] - a[2]) * t]); }
  g.add(tube('#efe6cd', P, .012, 60)); const yaw = Math.atan2(-(b[2] - a[2]), b[0] - a[0]), s = new THREE.Shape(); s.moveTo(-.12, 0); s.lineTo(.12, 0); s.lineTo(0, -.27); const eg = new THREE.ExtrudeGeometry(s, { depth: .012, bevelEnabled: false });
  for (let i = 0; i < n; i++) g.add(put(mesh(eg, cols[i % cols.length]), P[i].map((v, k) => (v + P[i + 1][k]) / 2), [.08 * (i % 3 - 1), yaw, Math.atan2(P[i + 1][1] - P[i][1], Math.hypot(P[i + 1][0] - P[i][0], P[i + 1][2] - P[i][2]))])); return g;
}
export const ball = (R = .3) => { const g = group(), C = ['#f7f1e2', PAL.coral, '#f7f1e2', '#5d97a5', '#f7f1e2', PAL.gold]; C.forEach((c, i) => g.add(mesh(new THREE.SphereGeometry(R, 12, 28, i * Math.PI / 3, Math.PI / 3), c))); g.add(put(sph('#f7f1e2', [R * .2, R * .06, R * .2]), [0, R * .97, 0])); g.children.forEach(m => m.position.y ||= 0); return g; };
export function umbrella(cols = [PAL.coral, '#f7f1e2'], H = 2) {
  const n = 8, R = 1.45, A = .86, g = group(spin('#efe6cd', [[.032, 0], [.032, H - .1], [.02, H]], 10), cyl(PAL.woodD, .037, .037, .5, [0, .25, 0]));
  // cloth pulled over ribs: each panel dips between them, and a scalloped edge hangs down
  const top = (k, d) => (u, v) => { const t = (k + u) / n * 2 * Math.PI, s = Math.sin(Math.PI * u), f = A * (1 - v), q = Math.sin(f) * (R - d) * (1 - .045 * s * (1 - v)); return [Math.cos(t) * q, H - 1.42 + Math.cos(f) * (R - d) - .035 * s * (1 - v), Math.sin(t) * q]; };
  const hem = (k, d) => (u, v) => { const [x, y, z] = top(k, 0)(u, 0), s = Math.sin(Math.PI * u), w = 1 - d; return [x * w, y - (1 - v) * (.05 + .085 * Math.sqrt(s)), z * w]; };
  for (let k = 0; k < n; k++) { const c = cols[k % 2], lo = new THREE.Color(c).multiplyScalar(.72).getStyle(), f = hem(k, .014), t = top(k, .02); g.add(surf(c, top(k, 0), 4, 5), surf(k % 2 ? '#e9dfc8' : '#c9553f', hem(k, 0), 4, 1), surf(lo, (u, v) => f(u, 1 - v), 4, 1), surf(lo, (u, v) => t(u, 1 - v), 4, 1)); }
  for (let k = 0; k < n; k++) { const a = k / n * 2 * Math.PI, p = f => [Math.cos(a) * Math.sin(f) * (R + .004), H - 1.42 + Math.cos(f) * (R + .004), Math.sin(a) * Math.sin(f) * (R + .004)]; g.add(put(spin('#efe6cd', [[.022, 0], [0, .024]], 5), p(A).map((q, i) => i === 1 ? q - .008 : q))); }
  g.add(spin('#efe6cd', [[.075, H + .01], [.06, H + .045], [.025, H + .05]], 12), orb(cols[0], .042, [0, H + .08, 0], null, 10, 6)); return g;
}
// towel that lies on the sand at x, z. Made in place, so it follows the ground
export function laid(x, z, ry, w, l, a, b) {
  const g = group(), c = Math.cos(ry), k = Math.sin(ry), at = (u, v, d = 0) => { const p = (u - .5) * w + .012 * Math.sin(v * 9), q = (v - .5) * l, X = x + p * c + q * k, Z = z - p * k + q * c, y = .035 + .012 * Math.sin(v * 13 + u * 2) + .016 * Math.sin(u * 7 + v * 3); return [X, h(X, Z) + y - d, Z]; };
  const B = [[0, .04, b], [.04, .17, a], [.17, .25, b], [.25, .39, a], [.39, .47, b], [.47, .61, a], [.61, .69, b], [.69, .83, a], [.83, .91, b], [.91, 1, a]];
  for (const [p, q, col] of B) g.add(surf(col, (u, v) => at(u, p + (q - p) * v), 6, q - p > .1 ? 2 : 1), surf(col, (u, v) => at(1, p + (q - p) * u, .05 * (1 - v)), 2, 1), surf(col, (u, v) => at(0, q + (p - q) * u, .05 * (1 - v)), 2, 1));
  g.add(surf(a, (u, v) => at(1 - u, 1, .05 * (1 - v)), 6, 1));
  for (let i = 0; i < 13; i++) for (const e of [0, 1]) { const u = (i + .5) / 13, p = at(u, e ? 1.018 : -.018, .018); g.add(put(surf('#f3ecdc', (a, b) => [(a - .5) * .034, 0, (.5 - b) * -.09], 1, 1), p, [0, ry + (i * 5 % 3 - 1) * .16, 0])); } // fringe
  return g;
}
export const towel = (w, l, a, b) => { const g = group(put(rbox(a, [w / 2, .015, l / 2], .012), [0, .02, 0])); for (let i = 0; i < 4; i++) g.add(put(rbox(b, [w / 2 + .001, .0155, l / 22], .01), [0, .021, -l / 2 + l * (i + .7) / 4.4])); return g; };
export function boombox() {
  const Q = [Math.PI / 2, 0, 0], g = group(cbox('#4b5563', [.34, .17, .1], .03, [0, .18, 0]), cbox('#667384', [.315, .042, .012], .008, [0, .296, .096]), cbox('#d8d2c2', [.085, .062, .014], .01, [0, .135, .098]), cbox('#2f343d', [.066, .036, .012], .006, [0, .14, .106]), cbox(PAL.gold, [.085, .024, .012], .006, [0, .222, .098]));
  for (const s of [-1, 1]) { g.add(put(spin('#2f343d', [[.122, 0], [.122, .018], [.108, .03], [.09, .024]], 20), [s * .205, .155, .095], Q), put(spin(PAL.coral, [[.092, .02], [.05, .008]], 20), [s * .205, .155, .097], Q), put(spin('#f3ecdc', [[.05, .008], [.04, .024], [0, .03]], 14), [s * .205, .155, .097], Q), put(spin('#f3ecdc', [[.02, 0], [.018, .008], [0, .008]], 8), [s * .032, .14, .117], Q), cbox('#2f343d', [.022, .06, .026], .008, [s * .26, .385, 0]), put(spin('#d8d2c2', [[.028, 0], [.025, .022], [0, .024]], 12), [s * .265, .296, .106], Q)); }
  for (let i = 0; i < 5; i++) g.add(cbox(i ? '#d8d2c2' : PAL.coral, [.026, .014, .024], .006, [-.13 + i * .065, .36, .045])); // keys
  g.add(cbox('#2f343d', [.285, .022, .024], .012, [0, .45, 0]), cord('#c9c4b6', [[.3, .34, -.07], [.4, .62, -.09]], .009, 1, 5), orb('#c9c4b6', .017, [.4, .625, -.09], null, 6, 4)); return g;
}
export const cooler = (open = 0) => {
  const g = group(cbox('#5d97a5', [.32, .19, .21], .035, [0, .2, 0]), cbox('#4a7f8e', [.327, .03, .217], .015, [0, .05, 0]), cbox('#f3ecdc', [.326, .022, .216], .01, [0, .345, 0]), put(group(cbox('#f3ecdc', [.35, .04, .235], .024, [0, .415, 0]), cbox('#e2d8c2', [.27, .012, .155], .01, [0, .457, 0])), null, [open, 0, 0]), cbox(PAL.coral, [.045, .045, .014], .01, [0, .365, .238]), put(spin('#f3ecdc', [[.03, 0], [.026, .02], [0, .022]], 10), [.24, .075, .212], [Math.PI / 2, 0, 0]));
  for (const s of [-1, 1]) g.add(put(spin('#4a7f8e', [[.04, 0], [.034, .03], [0, .03]], 10), [s * .32, .31, 0], [0, 0, -s * Math.PI / 2]));
  g.add(cord('#4a7f8e', [[-.365, .31, 0], [-.375, .33, -.12], [-.375, .315, -.25], [-.3, .3, -.275], [0, .3, -.28], [.3, .3, -.275], [.375, .315, -.25], [.375, .33, -.12], [.365, .31, 0]], .018, 24, 6)); return g; // handle hangs behind
};
export function castle() {
  const c = PAL.sandHi, d = PAL.sandLo, k = '#b08c5a', g = group(spin(d, [[.68, -.03], [.6, .035], [.5, .05], [.3, .05]], 28));
  const tower = (x, z, y, r0, r1, H, n, col, seg) => { const w = r1 * .72; g.add(put(group(spin(col, [[r0, 0], [r1, H - .05]], seg), spin(col === c ? d : c, [[r1, H - .055], [r1 + .018, H - .045], [r1 + .018, H - .005], [r1 + .004, H]], seg), spin(col, [[r1 + .006, H], [w, H]], seg), spin(k, [[w, H + .001], [w, H - .022], [0, H - .022]], seg)), [x, y, z]));
    for (let i = 0; i < n; i++) { const a = (i + .5) / n * 2 * Math.PI, q = (r1 + w) / 2 + .004; g.add(slat(col, [Math.PI * q / n * .58, .034, (r1 - w) / 2 + .01], [x + Math.sin(a) * q, y + H + .03, z + Math.cos(a) * q], [0, a, 0])); } };
  for (const [x, z] of [[.42, .25], [-.42, .25], [.4, -.3], [-.4, -.3]]) { tower(x, z, 0, .178, .132, .37, 5, c, 12); g.add(cbox(k, [.018, .04, .01], .008, [x, .22, z + .152], [-.12, 0, 0])); }
  tower(0, 0, 0, .41, .315, .3, 12, c, 24); tower(0, 0, .28, .235, .185, .3, 7, d, 18);
  for (const a of [-.55, 0, .55]) g.add(cbox(k, [.02, .045, .012], .01, [Math.sin(a) * .207, .42, Math.cos(a) * .207], [-.16, a, 0]));
  g.add(cbox(d, [.1, .1, .03], .02, [0, .09, .375], [-.27, 0, 0]), put(spin(d, [[.1, -.03], [.1, .03], [0, .03]], 16), [0, .185, .349], [Math.PI / 2 - .27, 0, 0]), cbox('#8f6d44', [.062, .09, .03], .01, [0, .085, .386], [-.27, 0, 0]), put(spin('#8f6d44', [[.062, -.03], [.062, .03], [0, .03]], 14), [0, .17, .363], [Math.PI / 2 - .27, 0, 0]));
  const flag = (u, v) => [.01 + (1 - u) * .2, .79 + v * (.125 - .02 * (1 - u)), .022 * Math.sin((1 - u) * 5)]; g.add(cord(PAL.wood, [[0, .54, 0], [0, .94, 0]], .012, 1, 6), orb(PAL.gold, .02, [0, .945, 0], null, 6, 4), surf(PAL.coral, (u, v) => flag(1 - u, v), 5, 1), surf(PAL.coral, flag, 5, 1)); return g;
}
export const bucket = (c = PAL.coral) => {
  const hi = new THREE.Color(c).lerp(new THREE.Color('#ffffff'), .14).getStyle(), lo = new THREE.Color(c).multiplyScalar(.7).getStyle();
  const g = group(spin(c, [[.126, 0], [.132, .012], [.163, .235]], 18), spin(hi, [[.163, .235], [.187, .245], [.19, .275], [.176, .287], [.158, .28]], 18), spin(lo, [[.158, .282], [.147, .19]], 18), spin(PAL.sandLo, [[.15, .195], [.09, .222], [0, .235]], 16));
  for (const s of [-1, 1]) g.add(cbox(hi, [.012, .024, .024], .008, [s * .19, .25, 0]));
  g.add(cord('#f3ecdc', [[-.205, .25, 0], [-.2, .215, .08], [-.135, .155, .16], [0, .13, .19], [.135, .155, .16], [.2, .215, .08], [.205, .25, 0]], .012, 14, 5)); return g; // handle folded down
};
export function driftwood() {
  const g = group(blob([cone([-.92, .11, .03], [-.2, .13, -.03], .125, .12), cone([-.2, .13, -.03], [.72, .13, .1], .12, .075), cone([.18, .14, .02], [.66, .43, -.12], .062, .034), cone([.42, .28, -.05], [.44, .42, .05], .03, .018)], '#b7a084', { k: .05, res: 64, key: 'drift', mod: (d, x, y, z) => d + .005 * Math.sin(Math.atan2(y - .12, z) * 7 + x * 3) })); g.children[0].userData.err = .006;
  const e = Math.PI / 2; g.add(put(spin('#e0cba4', [[.092, 0], [.09, .012], [0, .014]], 12), [-1.036, .11, .033], [0, 0, e]), put(spin('#a98f6d', [[.05, 0], [.034, .004]], 12), [-1.049, .11, .033], [0, 0, e]), put(spin('#e0cba4', [[.028, 0], [.025, .01], [0, .011]], 8), [.68, .455, -.128], [.35, 0, -.98]), put(spin('#8b7459', [[.034, 0], [.026, .008], [.012, .002], [0, .002]], 10), [-.05, .245, .02], [.2, 0, 0]));
  for (const [a, b, z, w] of [[-.8, -.42, .06, 0], [-.28, .12, .07, 0], [.2, .6, .08, .02]]) { const m = (a + b) / 2, y = x => .247 - (x > .1 ? (x - .1) * .05 : 0) - z * z * 3.6 + (x < -.3 ? -.012 : 0); g.add(cord('#927b5f', [[a, y(a) - .012, z + w * .5], [m, y(m) - .002, z + w], [b, y(b) - .012, z + w * 1.3]], .0085, 5, 4)); }
  return g;
}
export function lighthouse() { const g = group(cyl('#f3ecdc', .75, 1, 1.5, [0, .75, 0]), cyl(PAL.coral, .62, .75, 1.2, [0, 2.1, 0]), cyl('#f3ecdc', .5, .62, 1.2, [0, 3.3, 0]), cyl('#4b5563', .68, .68, .12, [0, 3.95, 0]), cyl('#f6dc93', .36, .36, .6, [0, 4.3, 0]), put(mesh(new THREE.ConeGeometry(.55, .5, 28), PAL.coral), [0, 4.85, 0])); return g; }
export const puff = (list, c = '#fbf5e6') => group(list.map(([x, y, z, r]) => { const m = sph(c, r, [x, y, z]); return m; }));
export function skyDome(stops, center) { const c = document.createElement('canvas'); c.width = 4; c.height = 1024; const x = c.getContext('2d'), g = x.createLinearGradient(0, 0, 0, 1024); stops.forEach(([p, k]) => g.addColorStop(p, k)); x.fillStyle = g; x.fillRect(0, 0, 4, 1024); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; }
export const cloud = (s = 1, c = '#fff6ea') => { const g = group(blob([ell([0, 0, 0], [1.5, .34, .5]), ell([-.5, .25, 0], [.6, .42, .4]), ell([.35, .35, 0], [.75, .55, .45]), ell([1.0, .12, 0], [.6, .3, .4])], c, { k: .2, key: 'cloud' + c, clip: [above(-.12)] })); g.scale.setScalar(s); g.children[0].castShadow = false; g.children[0].material = new THREE.MeshBasicMaterial({ color: c, fog: false }); return g; };
