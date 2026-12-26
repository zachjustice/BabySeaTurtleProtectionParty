// Merges each model's parts, cuts triangles, stores compact numbers.
import { NodeIO } from '@gltf-transform/core'; import { ALL_EXTENSIONS, KHRMeshQuantization } from '@gltf-transform/extensions'; import { prune } from '@gltf-transform/functions'; import { MeshoptSimplifier as MS } from 'meshoptimizer';
await MS.ready; const enc = c => { c = Math.min(1, Math.max(0, c)); return Math.round(255 * (c <= .0031308 ? c * 12.92 : 1.055 * c ** (1 / 2.4) - .055)); };
// largest shape error allowed, in metres: body, face, then the same for the edges between two colours, which show more than the shape does
export const ERR = { ranger: [.0028, .0014], teen_cap: [.0027, .00135], teen_long: [.0027, .00135], turtle: [.0045, .0022, .0026, .0009], raccoon: [.0036, .0026, .002, .0009], gull_fly: [.003, .0024, .0016, .0009], level: [.005] };
export async function pack(name, glb) {
  const io = new NodeIO().registerExtensions(ALL_EXTENSIONS), doc = await io.readBinary(glb);
  doc.createExtension(KHRMeshQuantization).setRequired(true); const buf = doc.getRoot().listBuffers()[0], mat = doc.createMaterial('m'); doc.getRoot().listNodes().find(n => n.getName() === 'ground')?.dispose(); for (const m of doc.getRoot().listMeshes()) if (!doc.getRoot().listNodes().some(n => n.getMesh() === m)) m.dispose();
  for (const mesh of doc.getRoot().listMeshes()) {
    const prims = mesh.listPrimitives(); if (prims.some(p => p.getMaterial()?.getBaseColorTexture())) continue; const node = doc.getRoot().listNodes().find(n => n.getMesh() === mesh), nn = node.getName(), flat = nn === 'ground' || nn === 'sea';
    // merge parts; colours become sRGB bytes, alpha 0 marks the unlit eye glints
    const V = [], map = new Map(), idx = [];
    for (const p of prims) { const A = s => p.getAttribute(s), P = A('POSITION'), N = A('NORMAL'), C = A('COLOR_0'), J = A('JOINTS_0'), W = A('WEIGHTS_0'), I = p.getIndices(), m = p.getMaterial(), glint = m.getName() === 'eye_glint', b = m.getBaseColorFactor(), n = I ? I.getCount() : P.getCount();
      for (let i = 0; i < n; i++) { const k = I ? I.getScalar(i) : i, pos = P.getElement(k, []), nor = N.getElement(k, []), c = C ? C.getElement(k, []).map((q, z) => q * b[z]) : b.slice(0, 3), col = glint ? [255, 253, 246, 0] : [enc(c[0]), enc(c[1]), enc(c[2]), 255]; let jo = null, we = null; if (J) { jo = J.getElement(k, []); we = W.getElement(k, []); }
        const key = flat ? pos.map(q => Math.round(q * 2000)).join() : [...pos.map(q => Math.round(q * 20000)), ...nor.map(q => Math.round(q * 50)), ...col].join(); let v = map.get(key); if (v === undefined) { v = V.length; map.set(key, v); V.push({ pos, nor, col, jo, we }); } idx.push(v); } }
    const n = V.length, P = new Float32Array(n * 3), At = new Float32Array(n * 6), I = new Uint32Array(idx); V.forEach((v, i) => { P.set(v.pos, i * 3); At.set([...v.nor, ...v.col.slice(0, 3).map(q => q / 255)], i * 6); });
    const fc = nn.startsWith('face') ? 1 : 0, err = flat ? .004 : ERR[name][fc], edge = ERR[name][2 + fc]; const w = flat ? [0, 0, 0, 0, 0, 0] : name === 'level' ? [.004, .004, .004, .5, .5, .5] : [.006, .006, .006, .02, .02, .02];
    const cut = (ix, lock, e) => MS.simplifyWithAttributes(ix, P, 3, At, 6, w, lock, 3, e, ['ErrorAbsolute'])[0];
    // first everything as finely as the colour edges need, then the rest more coarsely with those edges and the eye glints held still
    const seams = () => { const at = new Map(), lock = new Uint8Array(n), key = i => V[i].pos.join(), c = i => V[i].col.join(); for (const i of I) { const k = key(i), o = at.get(k); if (o === undefined) at.set(k, c(i)); else if (o !== c(i)) at.set(k, ''); } for (let i = 0; i < n; i++) lock[i] = at.get(key(i)) === '' || !V[i].col[3] ? 1 : 0; return lock; };
    let ix = nn === 'props' ? I : edge ? cut(cut(I, null, edge), seams(), err) : cut(I, null, err); const [re, cnt] = MS.compactMesh(ix); // compactMesh rewrites ix in place
    const K = new Array(cnt); re.forEach((to, from) => { if (to !== 0xffffffff) K[to] = V[from]; }); 
    for (const p of prims) { mesh.removePrimitive(p); p.dispose(); } const acc = (type, arr, norm) => doc.createAccessor().setType(type).setArray(arr).setNormalized(!!norm).setBuffer(buf), q = doc.createPrimitive().setMaterial(mat).setIndices(acc('SCALAR', cnt < 65536 ? new Uint16Array(ix) : new Uint32Array(ix))).setAttribute('POSITION', acc('VEC3', new Float32Array(K.flatMap(v => v.pos))));
    if (!flat) { q.setAttribute('NORMAL', acc('VEC3', new Int8Array(K.flatMap(v => v.nor.map(e => Math.round(e * 127)))), 1)); q.setAttribute('COLOR_0', acc('VEC4', new Uint8Array(K.flatMap(v => v.col)), 1)); }
    if (K[0].jo) { q.setAttribute('JOINTS_0', acc('VEC4', new Uint8Array(K.flatMap(v => v.jo)))); q.setAttribute('WEIGHTS_0', acc('VEC4', new Uint8Array(K.flatMap(v => { const s = v.we.reduce((a, b) => a + b, 0) || 1, r = v.we.map(e => Math.round(e / s * 255)); r[r.indexOf(Math.max(...r))] += 255 - r.reduce((a, b) => a + b, 0); return r; })), 1)); } mesh.addPrimitive(q);
  }
  await doc.transform(prune({ keepAttributes: true, keepLeaves: true })); const { json, resources } = await io.writeJSON(doc, {}); const key = Object.keys(resources).find(k => k.endsWith('.bin')); for (const im of json.images || []) if (im.uri) { im.uri = 'data:image/png;base64,' + Buffer.from(resources[im.uri]).toString('base64'); } json.buffers[0].uri = 'data:application/octet-stream;base64,' + Buffer.from(resources[key]).toString('base64');
  return JSON.stringify(json);
}
