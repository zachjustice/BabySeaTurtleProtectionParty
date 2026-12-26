// Turns the board's items into the game's models: only the pieces the game needs, facing +z, in metres, with few triangles.
import * as THREE from 'three';
import { MeshoptSimplifier as MS } from 'meshoptimizer';
import { sph, cyl, group, put, V } from '/art/src/sdf.js';
import { ITEMS, look, gatling, jetPair, goggles, camera } from './items.js';
import { turtle } from '/art/src/characters.js';
import { RIGS } from './moves.js';
await MS.ready;
const PI = Math.PI, HAND = 2900, GEAR = 2200, BODY = 7000;
const without = (o, ...names) => { const out = []; o.traverse(q => { if (names.includes(q.userData.j)) out.push(q); }); for (const q of out) q.removeFromParent(); return o; };
const only = (o, name) => { let m; o.updateMatrixWorld(true); o.traverse(q => { if (q.userData.j === name) m ??= q; }); const g = group(); g.applyMatrix4(m.parent.matrixWorld); m.removeFromParent(); g.add(m); return group(g); };
const item = (id, round = false, held = false) => { look.round = round; return without(ITEMS[id](held).o, 'picture'); };
// o: where the origin goes in the picture's own space. turn: rotation that brings the front to +z. s: size
const set = (m, s, turn = [0, 0, 0], o = [0, 0, 0]) => { const g = group(put(m, m.position.toArray().map((v, i) => v - o[i]))), r = group(g); r.rotation.set(...turn); r.scale.setScalar(s); return group(r); };
const LEFT = [0, PI / 2, 0], RIGHT = [0, -PI / 2, 0], UP = [PI / 2, 0, 0], BACK = [-PI / 2, 0, 0], TURTLE = 1.3; // the game draws turtles this much bigger
const fire = s => set(item('fireball'), s, BACK, [.02, .1, 0]);
const MOUNT = [0, .228, .02], worn = m => set(m, TURTLE, [0, 0, 0], MOUNT);
// tris: the most it may have. muzzle: where a shot starts. Joints named straps, head and food become separate meshes, and any in own.
export const MODELS = {
  airhorn: () => ({ o: set(item('horn'), .44, RIGHT, [0, .3, 0]), muzzle: [0, .22, .23] }),
  paintgun: () => ({ o: set(item('paint'), .62, LEFT, [.12, .03, 0]), muzzle: [0, .1, .58] }),
  handgun: () => ({ o: set(item('gun'), .46, LEFT, [.235, -.06, 0]), muzzle: [0, .14, .43] }),
  ak47: () => ({ o: set(item('ak', false, true), .5, LEFT), muzzle: [0, .045, .72] }),
  rocket: () => ({ o: set(item('rocket'), .7, RIGHT, [0, -.24, 0]), muzzle: [0, .17, .6], own: ['warhead'] }),
  shot_rocket: () => ({ o: set(only(item('rocket'), 'warhead'), .7, RIGHT, [.72, 0, 0]), tris: 900 }),
  ball: () => ({ o: set(item('ball'), .55), tris: 1400 }),
  spear: () => ({ o: set(item('umbrella'), .92, UP, [0, -.1, 0]) }),
  shot_spear: () => ({ o: set(item('umbrella'), .92, UP, [0, .84, 0]) }),
  boomerang: () => ({ o: set(set(item('boomerang'), 1, [0, 0, .67], [-.53, -.21, 0]), .52, UP), tris: 1800 }),
  shot_boomerang: () => ({ o: set(item('boomerang'), .52, [PI / 2, 0, 0], [0, 0, 0]), tris: 1800 }),
  fireball: () => ({ o: set(item('fireball', true), .42, [0, 0, 0], [0, .25, 0]), tris: 1400 }),
  shot_fireball: () => ({ o: fire(.55), tris: 1400 }), shot_demon: () => ({ o: fire(.4), tris: 900 }),
  turret_paint: () => ({ o: worn(gatling('paint')), tris: GEAR }), turret_pellet: () => ({ o: worn(gatling('pellet')), tris: GEAR }), turret_laser: () => ({ o: worn(gatling('laser')), tris: GEAR }),
  jets: () => ({ o: worn(group(without(jetPair(), 'picture'), wear('head', goggles()))), tris: GEAR }),
  gopro: () => ({ o: worn(camera()), tris: GEAR }),
  snack: () => ({ o: set(item('snack'), .78) }),
  snack_poison: () => ({ o: poison() }),
  demon_melee: () => ({ o: item('demon-melee'), rig: RIGS.melee, tris: BODY }), demon_ranged: () => ({ o: item('demon-ranged', true), rig: RIGS.ranged, tris: BODY }), demon_flying: () => ({ o: item('demon-flying'), rig: RIGS.flying, tris: BODY }),
};
const wear = (j, m) => { m.userData.j = j; return m; };
function poison() { // leans back so it can be seen from above. The puddle stays when the doughnut is eaten
  const d = set(item('poison'), .74, [-.5, 0, 0], [0, -.42, 0]); d.userData.j = 'food'; d.position.y = .03;
  return group(d, put(sph('#8a63a8', [.34, .022, .24]), [0, .008, .04]), put(sph('#8a63a8', [.13, .02, .1]), [.27, .008, .16]), ...[[.2, .2, .05], [-.26, .12, .04], [.05, .25, .03]].map(([x, z, r]) => put(sph('#a7cf6e', r), [x, .02, z])));
}
// ---- one list of triangles, with the joint each corner belongs to ----
function bake(root) {
  root.updateMatrixWorld(true); const P = [], N = [], C = [], J = [], I = [], seen = new Map(), names = [], v = V(0, 0, 0), n = V(0, 0, 0), nm = new THREE.Matrix3();
  root.traverse(q => { if (!q.isMesh) return; let j = 'body'; for (let u = q; u; u = u.parent) if (u.userData.j) { j = u.userData.j; break; } if (!names.includes(j)) names.push(j); const ji = names.indexOf(j), g = q.geometry, A = g.attributes, c = A.color, k = c ? null : q.material.color, w = q.material.isMeshBasicMaterial ? q.material.userData.k ?? 0 : 1, ix = g.index, count = ix ? ix.count : A.position.count; nm.getNormalMatrix(q.matrixWorld);
    for (let i = 0; i < count; i++) { const a = ix ? ix.getX(i) : i; v.fromBufferAttribute(A.position, a).applyMatrix4(q.matrixWorld); n.fromBufferAttribute(A.normal, a).applyMatrix3(nm).normalize(); const col = (c ? [c.getX(a), c.getY(a), c.getZ(a), c.itemSize > 3 ? c.getW(a) : 1] : [k.r, k.g, k.b, w]).map(e => Math.round(Math.min(1, Math.max(0, e)) * 255));
      const key = [v.x, v.y, v.z].map(e => Math.round(e * 20000)).join() + '|' + n.toArray().map(e => Math.round(e * 40)).join() + '|' + col.join() + '|' + ji; let id = seen.get(key); if (id === undefined) { id = J.length; seen.set(key, id); P.push(v.x, v.y, v.z); N.push(n.x, n.y, n.z); C.push(...col); J.push(ji); } I.push(id); } });
  return { P: new Float32Array(P), N, C, J, I: Uint32Array.from(I), names };
}
function thin(m, tris) {
  const n = m.J.length, A = new Float32Array(n * 7); for (let i = 0; i < n; i++) { for (let q = 0; q < 3; q++) { A[i * 7 + q] = m.N[i * 3 + q]; A[i * 7 + 3 + q] = m.C[i * 4 + q] / 255; } A[i * 7 + 6] = m.J[i]; }
  const size = Math.max(...[0, 1, 2].map(q => { let a = 1e9, b = -1e9; for (let i = q; i < m.P.length; i += 3) { a = Math.min(a, m.P[i]); b = Math.max(b, m.P[i]); } return b - a; })), w = size * .012;
  const [ix, err] = MS.simplifyWithAttributes(m.I, m.P, 3, A, 7, [w, w, w, w * 2.5, w * 2.5, w * 2.5, w * 9], null, Math.min(tris * 3, m.I.length), size * .02, ['ErrorAbsolute']); return { ix, err };
}
const pick = (m, ix) => { const map = new Map(), o = { P: [], N: [], C: [], J: [], I: [] }; for (const i of ix) { let k = map.get(i); if (k === undefined) { k = map.size; map.set(i, k); o.P.push(...m.P.subarray(i * 3, i * 3 + 3)); o.N.push(...m.N.slice(i * 3, i * 3 + 3)); o.C.push(...m.C.slice(i * 4, i * 4 + 4)); o.J.push(m.J[i]); } o.I.push(k); } return o; };
export function make(name) {
  const { o, tris = HAND, muzzle, rig, own: more = [] } = MODELS[name](); let root = o; if (rig) root = set(o, rig.size, [0, 0, 0], rig.feet || [0, 0, 0]);
  const m = bake(root), { ix, err } = thin(m, tris), out = { name, muzzle, meshes: [], err, tris: ix.length / 3 };
  if (rig) { const b = pick(m, ix), f = rig.feet || [0, 0, 0], at = p => p.map((v, i) => (v - f[i]) * rig.size), J = Object.keys(rig.joints); b.W = b.J.map((j, i) => { const q = m.names[j], p = b.P.slice(i * 3, i * 3 + 3).map((v, k) => v / rig.size + f[k]); return (rig.weigh?.(q, p) || [[q, 1]]).map(([a, w]) => [J.indexOf(a), w]); }); if (b.W.some(w => w.some(([a]) => a < 0))) throw Error(name + ': a piece has no joint'); out.meshes.push({ name, ...b });
    out.joints = J.map(n => ({ name: n, parent: rig.joints[n][0], at: at(rig.joints[n][1]) })); out.clips = Object.entries(rig.clips).map(([n, c]) => ({ name: n, time: c.time, keys: Array.from({ length: c.n + 1 }, (_, i) => { const pose = c.pose(i / c.n); return Object.fromEntries(J.map(j => { const { r = [0, 0, 0], t = [0, 0, 0], s = 1 } = pose[j] || {}; return [j, { r: new THREE.Quaternion().setFromEuler(new THREE.Euler(...r)).toArray(), t: t.map(v => v * rig.size), s }]; })); }) }));
  } else { // pieces that move or hide by themselves
    const own = ['straps', 'head', 'food', ...more], kind = j => own.includes(m.names[j]) ? m.names[j] : name, sets = {}; for (let i = 0; i < ix.length; i += 3) (sets[kind(m.J[ix[i]])] ??= []).push(ix[i], ix[i + 1], ix[i + 2]); for (const k in sets) out.meshes.push({ name: k, ...pick(m, sets[k]) });
  }
  return out;
}
// where worn models sit, from the turtle's own bones: for js/gear.js
export function places() { const r = turtle({ variant: 0 }).userData.rig, a = n => r.find(b => b.n === n).a, d = (p, q) => p.map((v, i) => +(v - q[i]).toFixed(4)); return { body: d(MOUNT, a('body')), head: d(MOUNT, a('head')) }; }
