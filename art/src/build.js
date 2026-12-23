// Turns sculpted blobs into game meshes: painted colour regions cut into the surface,
// simplified to a triangle budget, merged into one skinned mesh per character.
import * as THREE from 'three';
import { MeshoptSimplifier as MS } from 'meshoptimizer';
import { V, blobGeo, mat, smin } from './sdf.js';
await MS.ready;

const col = c => { const k = new THREE.Color(c); return [k.r, k.g, k.b]; };
export const union = (parts, k = .02) => (x, y, z) => { let d = parts[0].f(x, y, z); for (let i = 1; i < parts.length; i++) d = smin(d, parts[i].f(x, y, z), k); return d; };
export const inter = (...f) => (x, y, z) => { let d = -1e9; for (const g of f) d = Math.max(d, g(x, y, z)); return d; };
export const not = f => (x, y, z) => -f(x, y, z);

// paint: [[colour, fn]] fn < 0 is inside. Triangles are cut exactly along fn = 0.
export function paint(geo, base, layers = []) {
  const P = Array.from(geo.attributes.position.array), N = Array.from(geo.attributes.normal.array);
  let T = []; const ix = geo.index ? geo.index.array : [...Array(P.length / 3).keys()];
  for (let i = 0; i < ix.length; i += 3) T.push([ix[i], ix[i + 1], ix[i + 2], 0]);
  const cols = [base];
  for (const [c, f, only] of layers) {
    let ci = cols.indexOf(c); if (ci < 0) { ci = cols.length; cols.push(c); }
    const oi = only == null ? -1 : cols.indexOf(only), g = [], edge = new Map(), val = i => g[i] ??= (v => Math.abs(v) < 2e-4 ? (v < 0 ? -2e-4 : 2e-4) : v)(f(P[i * 3], P[i * 3 + 1], P[i * 3 + 2]));
    const cut = (a, b) => { const k = a < b ? a * 4194304 + b : b * 4194304 + a; if (edge.has(k)) return edge.get(k); const t = val(a) / (val(a) - val(b)), n = P.length / 3; let nn = [0, 0, 0]; for (let q = 0; q < 3; q++) { P.push(P[a * 3 + q] + (P[b * 3 + q] - P[a * 3 + q]) * t); nn[q] = N[a * 3 + q] + (N[b * 3 + q] - N[a * 3 + q]) * t; } const L = Math.hypot(...nn) || 1; N.push(nn[0] / L, nn[1] / L, nn[2] / L); edge.set(k, n); return n; };
    const out = [];
    for (const t of T) {
      if (oi >= 0 && t[3] !== oi) { out.push(t); continue; }
      const s = [val(t[0]) < 0, val(t[1]) < 0, val(t[2]) < 0], n = s[0] + s[1] + s[2];
      if (n === 0) { out.push(t); continue; } if (n === 3) { out.push([t[0], t[1], t[2], ci]); continue; }
      const lone = n === 1 ? s.indexOf(true) : s.indexOf(false), a = t[lone], b = t[(lone + 1) % 3], c2 = t[(lone + 2) % 3], ab = cut(a, b), ac = cut(a, c2), inA = n === 1 ? ci : t[3], inB = n === 1 ? t[3] : ci;
      out.push([a, ab, ac, inA], [ab, b, c2, inB], [ab, c2, ac, inB]);
    }
    T = out;
  }
  const m = new Map(), pos = [], nor = [], co = [], idx = [], C = cols.map(col);
  for (const t of T) for (let q = 0; q < 3; q++) { const k = t[q] * 16 + t[3]; let i = m.get(k); if (i === undefined) { i = pos.length / 3; m.set(k, i); for (let r = 0; r < 3; r++) { pos.push(P[t[q] * 3 + r]); nor.push(N[t[q] * 3 + r]); co.push(C[t[3]][r]); } } idx.push(i); }
  return { pos: new Float32Array(pos), nor: new Float32Array(nor), col: new Float32Array(co), idx: new Uint32Array(idx) };
}
export function simplify(m, tris, err = .0019) {
  if (m.idx.length / 3 <= tris) return m;
  const n = m.pos.length / 3, A = new Float32Array(n * 6);
  for (let i = 0; i < n; i++) for (let q = 0; q < 3; q++) { A[i * 6 + q] = m.nor[i * 3 + q]; A[i * 6 + 3 + q] = m.col[i * 3 + q]; }
  const [ix] = MS.simplifyWithAttributes(m.idx, m.pos, 3, A, 6, [.012, .012, .012, .02, .02, .02], null, tris * 3, err, ['ErrorAbsolute']);
  const [remap, u] = MS.compactMesh(ix), o = { pos: new Float32Array(u * 3), nor: new Float32Array(u * 3), col: new Float32Array(u * 3), idx: ix };
  for (let i = 0; i < n; i++) if (remap[i] !== 0xffffffff) for (let q = 0; q < 3; q++) for (const k of ['pos', 'nor', 'col']) o[k][remap[i] * 3 + q] = m[k][i * 3 + q];
  return o;
}

const segD = (p, a, b) => { const ab = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], ap = [p[0] - a[0], p[1] - a[1], p[2] - a[2]], l = ab[0] ** 2 + ab[1] ** 2 + ab[2] ** 2; const t = l ? Math.min(1, Math.max(0, (ap[0] * ab[0] + ap[1] * ab[1] + ap[2] * ab[2]) / l)) : 0; return Math.hypot(ap[0] - ab[0] * t, ap[1] - ab[1] * t, ap[2] - ab[2] * t); };

// rig: [{ n: name, p: parentName|null, a: head, b: tail }]
const lite = (g, o = {}) => simplify(g, Math.max(24, Math.round(g.idx.length / 3 * (o.face ? .34 : .16))), o.face ? .0013 : .0055);
export class Kit {
  constructor(rig) { this.rig = rig; this.ix = Object.fromEntries(rig.map((b, i) => [b.n, i])); this.parts = []; this.glint = []; }
  weigh(p, bones, s) {
    if (bones.length === 1) return [[this.ix[bones[0]], 1]];
    const d = bones.filter(n => { const e = n.slice(-1), sd = e === 'L' ? 1 : e === 'R' ? -1 : 0; return !sd || p[0] * sd > -.001 || (/^(thigh|shin|leg)/.test(n) && p[1] > .74); }).map(n => { const b = this.rig[this.ix[n]]; return [this.ix[n], segD(p, b.a, b.b) - (b.r || 0)]; }), m = Math.min(...d.map(x => x[1]));
    const w = d.map(([i, v]) => [i, Math.exp(-(((v - m) / s) ** 2))]).filter(x => x[1] > .02).sort((a, b) => b[1] - a[1]).slice(0, 4), t = w.reduce((a, x) => a + x[1], 0);
    return w.map(([i, v]) => [i, v / t]);
  }
  // sculpted blob. o: blobGeo options + { paint, tris, err, soft }
  sculpt(parts, color, bones, o = {}) { const g = simplify(paint(blobGeo(parts, o), color, o.paint), o.tris || 1200, o.err); g.limit = o.limit; g.lo = lite(g, o); if (window.TRIS) console.log(bones + ' ' + color + ' ' + g.idx.length / 3 + '/' + (o.tris || 1200)); this.parts.push({ ...g, bones: [].concat(bones), soft: o.soft || .035, face: !!o.face }); return this; }
  sculptGeo(geo, color, bones, o = {}) { const g = simplify(paint(geo, color, o.paint), o.tris || 1200, o.err); g.lo = lite(g, o); this.parts.push({ ...g, bones: [].concat(bones), soft: o.soft || .035, face: !!o.face }); return this; }
  // ready-made three mesh (already placed), rigid to one bone or weighted to several
  prim(mesh, bones, o = {}) {
    mesh.updateMatrixWorld(true);
    mesh.traverse(q => { if (!q.isMesh) return; const g = q.geometry.clone().applyMatrix4(q.matrixWorld), c = o.color ? col(o.color) : q.material.color.toArray(), n = g.attributes.position.count, C = new Float32Array(n * 3); for (let i = 0; i < n; i++) C.set(c, i * 3);
      let idx = g.index ? new Uint32Array(g.index.array) : new Uint32Array([...Array(n).keys()]); if (q.matrixWorld.determinant() < 0) for (let i = 0; i < idx.length; i += 3) { const t = idx[i]; idx[i] = idx[i + 1]; idx[i + 1] = t; }
      let m = { pos: new Float32Array(g.attributes.position.array), nor: new Float32Array(g.attributes.normal.array), col: C, idx }; if (o.tris) m = simplify(m, o.tris, o.err);
      m.lo = o.glint ? m : simplify(m, Math.max(12, Math.round(m.idx.length / 3 * .3)), .004); (o.glint ? this.glint : this.parts).push({ ...m, bones: [].concat(bones), soft: o.soft || .035, face: !!(o.face || o.glint) }); });
    return this;
  }
  geometry(low, only) {
    if (window.TRIS) console.log('TOTAL prims ' + this.parts.reduce((a, p) => a + p.idx.length / 3, 0));
    const pos = [], nor = [], co = [], si = [], sw = [], idx = [], geo = new THREE.BufferGeometry(); let base = 0, start = 0;
    [this.parts, this.glint].forEach((L, gi) => {
      for (const p0 of L) { if (only && (only === 'face') !== p0.face) continue; const p = low ? { ...p0, ...p0.lo } : p0, n = p.pos.length / 3; for (let i = 0; i < n; i++) { const v = [p.pos[i * 3], p.pos[i * 3 + 1], p.pos[i * 3 + 2]]; let w = this.weigh(v, p.bones, p.soft); if (p.limit) { const [bn, f] = p.limit, k = f(...v); w = w.map(([b, q]) => [b, b === this.ix[bn] ? q * k : q]); if (k < 1 && !w.some(x => x[0] !== this.ix[bn])) w.push([this.ix[p.bones[0]], 1 - k]); w = w.filter(x => x[1] > .004); const t = w.reduce((a, x) => a + x[1], 0); w = w.map(([b, q]) => [b, q / t]); } pos.push(...v); nor.push(p.nor[i * 3], p.nor[i * 3 + 1], p.nor[i * 3 + 2]); co.push(p.col[i * 3], p.col[i * 3 + 1], p.col[i * 3 + 2]); for (let q = 0; q < 4; q++) { si.push(w[q]?.[0] || 0); sw.push(w[q]?.[1] || 0); } } for (const i of p.idx) idx.push(i + base); base += n; }
      if (idx.length > start) geo.addGroup(start, idx.length - start, gi); start = idx.length;
    });
    geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); geo.setAttribute('color', new THREE.Float32BufferAttribute(co, 3));
    geo.setAttribute('skinIndex', new THREE.Uint16BufferAttribute(si, 4)); geo.setAttribute('skinWeight', new THREE.Float32BufferAttribute(sw, 4)); geo.setIndex(idx); return geo;
  }
}
const SKIN = mat('#ffffff', { vertexColors: true, side: 0, shadowSide: 0 }), GLINT = new THREE.MeshBasicMaterial({ color: '#fffdf6' });
SKIN.name = 'character'; GLINT.name = 'eye_glint';
const store = new Map();
// build once per key, then hand out cheap posed instances that share geometry
export function character(key, make) {
  if (!store.has(key)) { const kit = make(); store.set(key, { geo: kit.geometry(), rig: kit.rig, kit }); }
  const { geo, rig } = store.get(key), bones = rig.map(b => { const q = new THREE.Bone(); q.name = b.n; return q; }), by = Object.fromEntries(rig.map((b, i) => [b.n, i])), root = new THREE.Group(); root.name = key.split('|')[0];
  rig.forEach((b, i) => { const pa = b.p == null ? null : rig[by[b.p]]; bones[i].position.set(...b.a.map((v, q) => v - (pa ? pa.a[q] : 0))); (pa ? bones[by[b.p]] : root).add(bones[i]); });
  const mesh = new THREE.SkinnedMesh(geo, [SKIN, GLINT]); mesh.name = root.name + '_mesh'; mesh.castShadow = mesh.receiveShadow = true; mesh.frustumCulled = false; root.add(mesh); root.updateMatrixWorld(true);
  const sk = new THREE.Skeleton(bones); mesh.bind(sk, new THREE.Matrix4());
  root.userData = { rig, part: w => store.get(key).kit.geometry(false, w), low: () => store.get(key).lo ??= store.get(key).kit.geometry(true), bones: Object.fromEntries(rig.map((b, i) => [b.n, bones[i]])), mesh, world: {} };
  return root;
}
export { setQ, aim, rel, parentQ, headAt } from '../../js/pose.js';
