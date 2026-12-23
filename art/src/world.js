import * as THREE from 'three';
import { V, cone, ell, box, above, blob, blobGeo, mesh, sph, cyl, rbox, tube, stick, group, put, mat, rng } from './sdf.js';
import { broom } from './characters.js';

export const PAL = { sand: '#ead9b2', sandLo: '#e0cca0', sandHi: '#f1e3c2', wet: '#cdb288', foam: '#f7f3e7', w1: '#a9d2c6', w2: '#82bdb9', w3: '#62a5aa', w4: '#4c8d99', wood: '#a98660', woodD: '#7d5f45', coral: '#de6b55', gold: '#ecc05a' };
import { shore, h } from '../../js/terrain.js';
export { shore, h };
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
  const water = (a, b, c, y) => W.add(strip(typeof a === 'function' ? a : () => a, typeof b === 'function' ? b : () => b, zr[0], zr[1], c, y, b === sea ? (o.coarse ? 14 : 30) : o.coarse ? 5 : 8, o.coarse ? .28 : .12)).children.at(-1).userData.sea = c !== PAL.wet;
  water(z => -2.3 + .35 * Math.sin(z * .8) + .15 * Math.sin(z * 2.1), z => .3, PAL.wet, .006);
  const edge = z => -.75 + .32 * Math.sin(z * .9 + 2) + .2 * Math.abs(Math.sin(z * 1.35)) + .06 * Math.sin(z * 3.7);
  water(edge, z => edge(z) + .34 + .12 * Math.sin(z * 2.3), PAL.foam, .022);
  water(z => edge(z) + .2, sea, PAL.w1, .016);
  water(z => 1.5 + .4 * Math.sin(z * .7), sea, PAL.w2, .022);
  water(z => 4.6 + .7 * Math.sin(z * .5 + 1), sea, PAL.w3, .028);
  water(z => 11 + 1 * Math.sin(z * .35 + 2), sea, PAL.w4, .034);
  if (o.far) { const f = put(mesh(new THREE.PlaneGeometry(900, 1600), PAL.w4), [465, .03, 0], [-Math.PI / 2, 0, 0]); f.castShadow = false; W.add(f); }
  const r = rng(o.seed || 3);
  for (let i = 0; i < (o.waves ?? 26); i++) { const z0 = zr[0] + r() * (zr[1] - zr[0]), L = 1.2 + r() * 3.5, s0 = [.9, 2.2, 3.4, 5.6, 7.6, 10, 13][i % 7] + r() * .6, th = .05 + r() * .06; if (o.avoid && z0 + L > o.avoid[0] && z0 < o.avoid[1] && s0 < o.avoid[2]) continue; W.add(strip(z => s0 + .22 * Math.sin(z * 1.3 + i), z => s0 + .22 * Math.sin(z * 1.3 + i) + th * Math.sqrt(Math.max(0, Math.sin(Math.PI * Math.min(1, Math.max(0, (z - z0) / L))))), z0, z0 + L, PAL.foam, .042, 2)); W.children.at(-1).userData.sea = true; }
  for (let i = 0; i < 26; i++) W.add(patch(-3.5 - r() * 15, zr[0] + r() * (zr[1] - zr[0]), .5 + r() * 1.3, .3 + r() * .7, i % 2 ? PAL.sandLo : PAL.sandHi, i + 9, .005 + i * .0002, .5, r() * 3));
  for (let i = 0; i < 46; i++) { const x = -1.5 - r() * 16, z = zr[0] + r() * (zr[1] - zr[0]), k = i % 4; W.add(at(k == 0 ? shell(['#e9b8a2', '#f3e6d0', '#d9a08c'][i % 3]) : sph(['#b6a58a', '#cbb793', '#a4998a'][k - 1], [.045 + r() * .03, .025, .04]), x, z, r() * 6, .01)); W.children.at(-1).userData.prop = true; }
  return W;
}
export const shell = c => { const g = group(blob([ell([0, .02, 0], [.085, .035, .075]), ell([0, .015, -.06], [.03, .02, .03])], c, { key: 'shell', res: 30, clip: [above(0)] })); for (const a of [-.6, -.2, .2, .6]) g.add(tube('#fbf4e6', [[0, .035, -.05], [Math.sin(a) * .05, .058, Math.cos(a) * .02], [Math.sin(a) * .085, .02, Math.cos(a) * .07]], .005, 8)); return g; };
export const starfish = () => group(blob([0, 1, 2, 3, 4].map(i => cone([0, .02, 0], [Math.sin(i * 1.2566) * .13, .012, Math.cos(i * 1.2566) * .13], .04, .015)), '#e08a63', { k: .03, key: 'star' }));
export function tracks(pts, seed = 2) { // hatchling trail
  const cu = new THREE.CatmullRomCurve3(pts.map(p => V(p[0], 0, p[1]))), L = cu.getLength(), n = Math.floor(L / .17), g = group();
  for (let i = 0; i < n; i++) { const t = i / n, p = cu.getPointAt(t), d = cu.getTangentAt(t), s = i % 2 ? 1 : -1, x = p.x - d.z * s * .17, z = p.z + d.x * s * .17; g.add(patch(x, z, .085, .026, '#cbb489', i, .012, .1, Math.atan2(-d.z, d.x) + s * .75)); }
  return g;
}
export function steps(pts) { const cu = new THREE.CatmullRomCurve3(pts.map(p => V(p[0], 0, p[1]))), n = Math.floor(cu.getLength() / .42), g = group(); for (let i = 0; i < n; i++) { const p = cu.getPointAt(i / n), d = cu.getTangentAt(i / n), s = i % 2 ? 1 : -1; g.add(patch(p.x - d.z * s * .1, p.z + d.x * s * .1, .13, .055, '#cbb489', 3, .013, .15, Math.atan2(-d.z, d.x))); } return g; }
export function fence(pts, seed = 4) {
  const r = rng(seed), cu = new THREE.CatmullRomCurve3(pts.map(p => V(p[0], 0, p[1]))), n = Math.floor(cu.getLength() / .17), g = group(), up = [[], []];
  for (let i = 0; i <= n; i++) { const p = cu.getPointAt(i / n), t = cu.getTangentAt(i / n), y = h(p.x, p.z), big = i % 9 == 0, ln = (r() - .5) * .12; g.add(put(rbox(big ? PAL.woodD : ['#b79a76', '#a98c69', '#c0a581'][i % 3], big ? [.045, .56, .045] : [.032, .46, .012], .01), [p.x, y + (big ? .45 : .42), p.z], [0, Math.atan2(-t.z, t.x), ln])); up[0].push([p.x, y + .3, p.z]); up[1].push([p.x, y + .68, p.z]); }
  for (const u of up) g.add(tube('#6f6a5e', u, .008, n * 2)); return g;
}
const texCache = {};
export function textPlane(w, hh, draw, px = 256) { const c = document.createElement('canvas'); c.width = w * px; c.height = hh * px; const x = c.getContext('2d'); x.scale(px, px); draw(x, w, hh); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; const m = new THREE.Mesh(new THREE.PlaneGeometry(w, hh), new THREE.MeshToonMaterial({ map: t, transparent: true, gradientMap: mat('#fff').gradientMap })); m.receiveShadow = true; return m; }
export function sign(lines, o = {}) { // routed park sign
  const { w = 1.3, hh = .5, y = 1.05, arrow = 0, bg = '#6d4c37', size = .2, post = .75 } = o, g = group();
  for (const s of [-1, 1]) g.add(put(rbox(PAL.woodD, [.05, (y + hh / 2 + .12) / 2 + .1, .05], .015), [s * w * .5 * post, (y + hh / 2 + .12) / 2 - .1, -.07]));
  g.add(put(rbox(bg, [w / 2, hh / 2, .04], .035), [0, y, 0]));
  g.add(put(textPlane(w, hh, (x) => { x.strokeStyle = x.fillStyle = '#f5e6bd'; x.lineWidth = .014; x.beginPath(); x.roundRect(.05, .05, w - .1, hh - .1, .05); x.stroke(); x.textAlign = 'center'; x.textBaseline = 'middle'; lines.forEach((l, i) => { x.font = `700 ${l[1] || size}px Grand`; x.fillText(l[0], w / 2 - (arrow ? .13 : 0), hh / 2 + .015 + (i - (lines.length - 1) / 2) * size * 1.12); }); if (arrow) { x.lineWidth = .045; x.lineCap = x.lineJoin = 'round'; x.beginPath(); x.moveTo(w - .4, hh / 2); x.lineTo(w - .16, hh / 2); x.moveTo(w - .26, hh / 2 - .09); x.lineTo(w - .16, hh / 2); x.lineTo(w - .26, hh / 2 + .09); x.stroke(); } }), [0, y, .043]));
  return g;
}
export function nest() {
  const g = group(), r = rng(11);
  g.add(put(mesh(new THREE.TorusGeometry(.78, .24, 18, 60), PAL.sandHi), [0, .0, 0], [Math.PI / 2, 0, 0], [1, 1, .75]));
  g.add(put(mesh(new THREE.CircleGeometry(.75, 48), '#b89766'), [0, .03, 0], [-Math.PI / 2, 0, 0]), put(mesh(new THREE.CircleGeometry(.5, 48), '#9d7e54'), [0, .036, 0], [-Math.PI / 2, 0, 0]));
  const eg = new THREE.SphereGeometry(.105, 22, 14, 0, 6.2832, 0, 1.75), e = mat('#f8f3e6', { side: 2 });
  for (let i = 0; i < 9; i++) { const a = i * .72 + r() * .3, q = .32 + r() * .32; g.add(put(mesh(eg, e), [Math.cos(a) * q, .1, Math.sin(a) * q], [r() * 2 + 1.6, r() * 6, r()])); }
  for (let i = 0; i < 4; i++) g.add(sph('#f8f3e6', [.1, .1, .115], [Math.cos(i * 2 + .8) * .22, .07, Math.sin(i * 2 + .8) * .22]));
  return g;
}
export function stakes(R = 1.7, gap = [], flags = false) {
  const g = group(), P = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([x, z]) => [x * R, z * R]);
  P.forEach(([x, z], i) => g.add(put(rbox('#c3a57d', [.045, .55, .045], .012), [x, .5, z], [(i % 2 - .5) * .08, 0, (i - 1.5) * .05]), put(rbox(PAL.coral, [.05, .06, .05], .012), [x, 1.0, z], [(i % 2 - .5) * .08, 0, (i - 1.5) * .05])));
  for (let i = 0; i < 4; i++) { if (gap.includes(i)) continue; const a = P[i], b = P[(i + 1) % 4], n = 14, v = []; for (let j = 0; j <= n; j++) { const t = j / n; v.push([a[0] + (b[0] - a[0]) * t, .84 - .3 * t * (1 - t), a[1] + (b[1] - a[1]) * t]); } g.add(tube('#e58a54', v, .022, 40)); }
  return g;
}
export function bunting(a, b, sag = .3, n = 12, cols = [PAL.coral, PAL.gold, '#6aa79c', '#f7efdc', '#8f86ad']) {
  const g = group(), P = []; for (let i = 0; i <= n; i++) { const t = i / n; P.push([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t - sag * 4 * t * (1 - t), a[2] + (b[2] - a[2]) * t]); }
  g.add(tube('#efe6cd', P, .012, 60)); const yaw = Math.atan2(-(b[2] - a[2]), b[0] - a[0]), s = new THREE.Shape(); s.moveTo(-.12, 0); s.lineTo(.12, 0); s.lineTo(0, -.27); const eg = new THREE.ExtrudeGeometry(s, { depth: .012, bevelEnabled: false });
  for (let i = 0; i < n; i++) g.add(put(mesh(eg, cols[i % cols.length]), P[i].map((v, k) => (v + P[i + 1][k]) / 2), [.08 * (i % 3 - 1), yaw, Math.atan2(P[i + 1][1] - P[i][1], Math.hypot(P[i + 1][0] - P[i][0], P[i + 1][2] - P[i][2]))])); return g;
}
export const ball = (R = .3) => { const g = group(), C = ['#f7f1e2', PAL.coral, '#f7f1e2', '#5d97a5', '#f7f1e2', PAL.gold]; C.forEach((c, i) => g.add(mesh(new THREE.SphereGeometry(R, 12, 28, i * Math.PI / 3, Math.PI / 3), c))); g.add(put(sph('#f7f1e2', [R * .2, R * .06, R * .2]), [0, R * .97, 0])); g.children.forEach(m => m.position.y ||= 0); return g; };
export function umbrella(cols = [PAL.coral, '#f7f1e2'], H = 2) { const g = group(cyl('#efe6cd', .025, .025, H, [0, H / 2, 0])), n = 8; for (let i = 0; i < n; i++) g.add(put(mesh(new THREE.SphereGeometry(1.45, 10, 10, i * Math.PI * 2 / n, Math.PI * 2 / n, 0, .86), mat(cols[i % 2], { side: 2 })), [0, H - 1.42, 0])); g.add(sph('#efe6cd', .045, [0, H + .04, 0])); return g; }
export const towel = (w, l, a, b) => { const g = group(put(rbox(a, [w / 2, .015, l / 2], .012), [0, .02, 0])); for (let i = 0; i < 4; i++) g.add(put(rbox(b, [w / 2 + .001, .0155, l / 22], .01), [0, .021, -l / 2 + l * (i + .7) / 4.4])); return g; };
export function boombox() { const g = group(put(rbox('#4b5563', [.34, .17, .1], .04), [0, .18, 0])); for (const s of [-1, 1]) g.add(put(cyl('#2f343d', .115, .115, .03, [s * .2, .17, .095]), null, [Math.PI / 2, 0, 0]), put(cyl(PAL.coral, .06, .06, .03, [s * .2, .17, .105]), null, [Math.PI / 2, 0, 0])); g.add(put(rbox(PAL.gold, [.07, .035, .01], .006), [0, .25, .1]), put(rbox('#d8d2c2', [.07, .05, .01], .006), [0, .14, .1]), tube('#2f343d', [[-.26, .34, 0], [-.24, .44, 0], [.24, .44, 0], [.26, .34, 0]], .018)); return g; }
export const cooler = (open = 0) => group(put(rbox('#5d97a5', [.33, .2, .22], .04), [0, .2, 0]), put(rbox('#f3ecdc', [.35, .045, .235], .03), [0, .43, 0], [open, 0, 0]), tube('#f3ecdc', [[-.35, .36, .0], [-.38, .52, .1], [.38, .52, .1], [.35, .36, 0]], .015));
export function castle() { const c = PAL.sandHi, d = PAL.sandLo, g = group(cyl(c, .3, .4, .28, [0, .14, 0]), cyl(d, .19, .24, .26, [0, .4, 0])); for (const [x, z] of [[.42, .25], [-.42, .25], [.4, -.3], [-.4, -.3]]) { g.add(cyl(c, .13, .17, .36, [x, .18, z])); for (let i = 0; i < 5; i++) g.add(put(rbox(c, [.028, .035, .028], .008), [x + Math.cos(i * 1.257) * .1, .385, z + Math.sin(i * 1.257) * .1])); } for (let i = 0; i < 6; i++) g.add(put(rbox(d, [.035, .04, .035], .01), [Math.cos(i * 1.047) * .15, .56, Math.sin(i * 1.047) * .15])); g.add(cyl(PAL.wood, .01, .01, .4, [0, .7, 0]), put(rbox(PAL.coral, [.09, .055, .006], .005), [.095, .84, 0]), put(rbox('#b89766', [.07, .1, .02], .02), [0, .1, .37])); return g; }
export const bucket = (c = PAL.coral) => group(put(mesh(new THREE.CylinderGeometry(.17, .13, .28, 32, 1, true), mat(c, { side: 2 })), [0, .14, 0]), put(mesh(new THREE.TorusGeometry(.17, .014, 8, 36), c), [0, .28, 0], [Math.PI / 2, 0, 0]), cyl(c, .13, .13, .01, [0, .01, 0]));
export function lighthouse() { const g = group(cyl('#f3ecdc', .75, 1, 1.5, [0, .75, 0]), cyl(PAL.coral, .62, .75, 1.2, [0, 2.1, 0]), cyl('#f3ecdc', .5, .62, 1.2, [0, 3.3, 0]), cyl('#4b5563', .68, .68, .12, [0, 3.95, 0]), cyl('#f6dc93', .36, .36, .6, [0, 4.3, 0]), put(mesh(new THREE.ConeGeometry(.55, .5, 28), PAL.coral), [0, 4.85, 0])); return g; }
export const puff = (list, c = '#fbf5e6') => group(list.map(([x, y, z, r]) => { const m = sph(c, r, [x, y, z]); return m; }));
export function skyDome(stops, center) { const c = document.createElement('canvas'); c.width = 4; c.height = 1024; const x = c.getContext('2d'), g = x.createLinearGradient(0, 0, 0, 1024); stops.forEach(([p, k]) => g.addColorStop(p, k)); x.fillStyle = g; x.fillRect(0, 0, 4, 1024); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; }
export const cloud = (s = 1, c = '#fff6ea') => { const g = group(blob([ell([0, 0, 0], [1.5, .34, .5]), ell([-.5, .25, 0], [.6, .42, .4]), ell([.35, .35, 0], [.75, .55, .45]), ell([1.0, .12, 0], [.6, .3, .4])], c, { k: .2, key: 'cloud' + c, clip: [above(-.12)] })); g.scale.setScalar(s); g.children[0].castShadow = false; g.children[0].material = new THREE.MeshBasicMaterial({ color: c, fog: false }); return g; };
