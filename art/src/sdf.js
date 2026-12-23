// Tiny sculpting kit: smooth-blended primitives -> surface-nets mesh.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { V, ik } from '../../js/pose.js';
export { V, ik };

const ramp = (() => {
  const n = 128, d = new Uint8Array(n * 4);
  for (let i = 0; i < n; i++) {
    const c = (i + .5) / n * 2 - 1;                    // N.L
    let t = Math.min(1, Math.max(0, (c + .06) / .42)); // soft two-tone terminator
    t = t * t * (3 - 2 * t);
    const v = Math.round(255 * t);
    d.set([v, v, v, 255], i * 4);
  }
  const t = new THREE.DataTexture(d, n, 1); t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true; return t;
})();
const mats = new Map();
export function mat(color, o = {}) {
  const k = color + JSON.stringify(o);
  if (!mats.has(k)) mats.set(k, new THREE.MeshToonMaterial({ color, gradientMap: ramp, ...o }));
  return mats.get(k);
}
export function flat(color, o = {}) { return new THREE.MeshBasicMaterial({ color, ...o }); }

// ---- primitives ----
export function cone(a, b, r1, r2 = r1) {
  const [ax, ay, az] = a, bx = b[0] - ax, by = b[1] - ay, bz = b[2] - az;
  const l2 = bx * bx + by * by + bz * bz, rr = r1 - r2, a2 = l2 - rr * rr, il2 = 1 / l2;
  const R = Math.max(r1, r2);
  const f = a2 <= 1e-9 ? (() => { const s = r1 > r2 ? a : b, r = R; return (x, y, z) => Math.hypot(x - s[0], y - s[1], z - s[2]) - r; })()
    : (x, y, z) => {
      const px = x - ax, py = y - ay, pz = z - az;
      const yy = px * bx + py * by + pz * bz, zz = yy - l2;
      const qx = px * l2 - bx * yy, qy = py * l2 - by * yy, qz = pz * l2 - bz * yy;
      const x2 = qx * qx + qy * qy + qz * qz, y2 = yy * yy * l2, z2 = zz * zz * l2, k = Math.sign(rr) * rr * rr * x2;
      if (Math.sign(zz) * a2 * z2 > k) return Math.sqrt(x2 + z2) * il2 - r2;
      if (Math.sign(yy) * a2 * y2 < k) return Math.sqrt(x2 + y2) * il2 - r1;
      return (Math.sqrt(x2 * a2 * il2) + yy * rr) * il2 - r1;
    };
  return { f, lo: a.map((v, i) => Math.min(v, b[i]) - R), hi: a.map((v, i) => Math.max(v, b[i]) + R) };
}
function rotated(c, rot, ext, local) {
  if (!rot) return { f: (x, y, z) => local(x - c[0], y - c[1], z - c[2]), lo: c.map((v, i) => v - ext[i]), hi: c.map((v, i) => v + ext[i]) };
  const m = new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(...rot)).invert().elements;
  const R = Math.hypot(...ext);
  return {
    f: (x, y, z) => { x -= c[0]; y -= c[1]; z -= c[2]; return local(m[0] * x + m[4] * y + m[8] * z, m[1] * x + m[5] * y + m[9] * z, m[2] * x + m[6] * y + m[10] * z); },
    lo: c.map(v => v - R), hi: c.map(v => v + R)
  };
}
export const ell = (c, r, rot) => rotated(c, rot, r, (x, y, z) => {
  const k0 = Math.hypot(x / r[0], y / r[1], z / r[2]), k1 = Math.hypot(x / r[0] ** 2, y / r[1] ** 2, z / r[2] ** 2);
  return k1 < 1e-9 ? -Math.min(...r) : k0 * (k0 - 1) / k1;
});
export const box = (c, h, rd = .02, rot) => rotated(c, rot, h, (x, y, z) => {
  const qx = Math.abs(x) - h[0] + rd, qy = Math.abs(y) - h[1] + rd, qz = Math.abs(z) - h[2] + rd;
  return Math.hypot(Math.max(qx, 0), Math.max(qy, 0), Math.max(qz, 0)) + Math.min(Math.max(qx, qy, qz), 0) - rd;
});
// squash a primitive vertically (thin flippers, wings, fans)
export const flat3 = (p, cy, sy) => ({ f: (x, y, z) => p.f(x, (y - cy) / sy + cy, z) * Math.min(1, sy * 1.6), lo: [p.lo[0], (p.lo[1] - cy) * sy + cy, p.lo[2]], hi: [p.hi[0], (p.hi[1] - cy) * sy + cy, p.hi[2]] });
export const hexY = (cx, cz, r, sx = 1, rd = .012) => ({ // vertical rounded hex prism (infinite)
  f: (x, y, z) => { x = Math.abs((x - cx) / sx); z = Math.abs(z - cz); return Math.max(z * .866 + x * .5, x) - r; },
  lo: [cx - r * 1.3 * sx, -9, cz - r * 1.3], hi: [cx + r * 1.3 * sx, 9, cz + r * 1.3]
});
export const above = y0 => ({ f: (x, y) => y0 - y, lo: [-99, y0, -99], hi: [99, 99, 99] });

export function smin(a, b, k) { const h = Math.max(k - Math.abs(a - b), 0) / k; return Math.min(a, b) - h * h * k * .25; }

// parts: union with smooth k. sub: carved away. clip: arrays unioned then intersected. inflate: grow surface.
const cache = new Map();
export function blobGeo(parts, o = {}) {
  if (o.key && cache.has(o.key)) return cache.get(o.key);
  const { k = .05, sub = [], clip = null, inflate = 0, res = 44, ks = .02, mod = null } = o;
  const F = (x, y, z) => {
    let d = parts[0].f(x, y, z);
    for (let i = 1; i < parts.length; i++) d = smin(d, parts[i].f(x, y, z), k);
    d -= inflate; if (mod) d = mod(d, x, y, z);
    for (const s of sub) d = -smin(-d, s.f(x, y, z), ks);
    if (clip) { let c = 1e9; for (const s of clip) c = Math.min(c, s.f(x, y, z)); d = -smin(-d, -c, o.kc ?? .008); }
    return d;
  };
  let lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9];
  for (const p of parts) for (let i = 0; i < 3; i++) { lo[i] = Math.min(lo[i], p.lo[i]); hi[i] = Math.max(hi[i], p.hi[i]); }
  if (clip) {
    const cl = [1e9, 1e9, 1e9], ch = [-1e9, -1e9, -1e9];
    for (const p of clip) for (let i = 0; i < 3; i++) { cl[i] = Math.min(cl[i], p.lo[i]); ch[i] = Math.max(ch[i], p.hi[i]); }
    lo = lo.map((v, i) => Math.max(v - inflate, cl[i])); hi = hi.map((v, i) => Math.min(v + inflate, ch[i]));
  }
  const pad = k * .3 + inflate + (o.pad || 0);
  const ext = Math.max(...hi.map((v, i) => v - lo[i])) + pad * 2, h = ext / res;
  lo = lo.map(v => v - pad - h * 1.5); hi = hi.map(v => v + pad + h * 1.5);
  const nx = Math.ceil((hi[0] - lo[0]) / h) + 1, ny = Math.ceil((hi[1] - lo[1]) / h) + 1, nz = Math.ceil((hi[2] - lo[2]) / h) + 1;
  const g = new Float32Array(nx * ny * nz), id = new Int32Array(nx * ny * nz).fill(-1), I = (i, j, l) => i + nx * (j + ny * l);
  for (let l = 0; l < nz; l++) for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) g[I(i, j, l)] = F(lo[0] + i * h, lo[1] + j * h, lo[2] + l * h);
  const pos = [], nor = [], idx = [], e = h * .35;
  const E = [[0, 1], [2, 3], [4, 5], [6, 7], [0, 2], [1, 3], [4, 6], [5, 7], [0, 4], [1, 5], [2, 6], [3, 7]];
  for (let l = 0; l < nz - 1; l++) for (let j = 0; j < ny - 1; j++) for (let i = 0; i < nx - 1; i++) {
    const c = []; let m = 0;
    for (let q = 0; q < 8; q++) { const v = g[I(i + (q & 1), j + (q >> 1 & 1), l + (q >> 2))]; c.push(v); if (v < 0) m |= 1 << q; }
    if (m === 0 || m === 255) continue;
    let sx = 0, sy = 0, sz = 0, n = 0;
    for (const [a, b] of E) if ((c[a] < 0) !== (c[b] < 0)) {
      const t = c[a] / (c[a] - c[b]);
      sx += (a & 1) + t * ((b & 1) - (a & 1)); sy += (a >> 1 & 1) + t * ((b >> 1 & 1) - (a >> 1 & 1)); sz += (a >> 2) + t * ((b >> 2) - (a >> 2)); n++;
    }
    let x = lo[0] + (i + sx / n) * h, y = lo[1] + (j + sy / n) * h, z = lo[2] + (l + sz / n) * h, gx, gy, gz;
    for (let it = 0; it < 2; it++) {
      gx = F(x + e, y, z) - F(x - e, y, z); gy = F(x, y + e, z) - F(x, y - e, z); gz = F(x, y, z + e) - F(x, y, z - e);
      const L = Math.hypot(gx, gy, gz) || 1; gx /= L; gy /= L; gz /= L;
      const d = Math.max(-h * .5, Math.min(h * .5, F(x, y, z))); x -= gx * d; y -= gy * d; z -= gz * d;
    }
    id[I(i, j, l)] = pos.length / 3; pos.push(x, y, z); nor.push(gx, gy, gz);
  }
  const quad = (a, b, c, d, f) => { if (a < 0 || b < 0 || c < 0 || d < 0) return; f ? idx.push(a, b, c, a, c, d) : idx.push(a, c, b, a, d, c); };
  for (let l = 1; l < nz - 1; l++) for (let j = 1; j < ny - 1; j++) for (let i = 1; i < nx - 1; i++) {
    const s = g[I(i, j, l)] < 0;
    if (s !== (g[I(i + 1, j, l)] < 0)) quad(id[I(i, j - 1, l - 1)], id[I(i, j, l - 1)], id[I(i, j, l)], id[I(i, j - 1, l)], s);
    if (s !== (g[I(i, j + 1, l)] < 0)) quad(id[I(i - 1, j, l - 1)], id[I(i - 1, j, l)], id[I(i, j, l)], id[I(i, j, l - 1)], s);
    if (s !== (g[I(i, j, l + 1)] < 0)) quad(id[I(i - 1, j - 1, l)], id[I(i, j - 1, l)], id[I(i, j, l)], id[I(i - 1, j, l)], s);
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  geo.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
  geo.setIndex(idx);
  if (o.key) cache.set(o.key, geo);
  return geo;
}
export function mesh(geo, color, o) {
  const m = new THREE.Mesh(geo, typeof color === 'string' ? mat(color, o) : color);
  m.castShadow = m.receiveShadow = true; return m;
}
export const blob = (parts, color, o) => mesh(blobGeo(parts, o), color);
export function put(m, p, r, s) { if (p) m.position.set(...p); if (r) m.rotation.set(...r); if (s) typeof s === 'number' ? m.scale.setScalar(s) : m.scale.set(...s); return m; }
const G = {};
export const sph = (color, r, p, rot) => put(mesh(G.s ??= new THREE.SphereGeometry(1, 20, 14), color), p, rot, typeof r === 'number' ? r : r);
export const cyl = (color, r1, r2, h, p, rot, seg = 28) => put(mesh(new THREE.CylinderGeometry(r1, r2, h, seg), color), p, rot);
export const rbox = (color, h, rd, p, rot) => put(mesh(new RoundedBoxGeometry(h[0] * 2, h[1] * 2, h[2] * 2, 2, Math.min(rd, ...h) * .98), color), p, rot);
export const tube = (color, pts, r, seg = 24, rad = 8) => mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map(p => V(...p))), seg, r, rad), color);
export function stick(color, a, b, r1, r2 = r1) { // cylinder between two points
  const A = V(...a), B = V(...b), d = B.clone().sub(A), m = mesh(new THREE.CylinderGeometry(r2, r1, d.length(), 20), color);
  m.position.copy(A).addScaledVector(d, .5); m.quaternion.setFromUnitVectors(V(0, 1, 0), d.normalize()); return m;
}
export const group = (...c) => { const g = new THREE.Group(), k = c.flat().filter(Boolean); if (k.length) g.add(...k); return g; };
export function rng(s) { return () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }

// tube with rounded ends
export function rope(color, pts, r, seg = 12, rad = 7) { const c = new THREE.CatmullRomCurve3(pts.map(p => V(...p))), cap = p => new THREE.SphereGeometry(r, rad, 5).translate(p.x, p.y, p.z); return mesh(mergeGeometries([new THREE.TubeGeometry(c, seg, r, rad), cap(c.getPoint(0)), cap(c.getPoint(1))]), color); }
