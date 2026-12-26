import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs';
import { Sim } from '../js/sim.js'; import { RangerMotion } from '../js/people.js'; import { MODEL } from '../js/slots.js';
import * as THREE from '../lib/three.module.min.js'; import { R_RIG, RC_RIG, V, posePerson, poseRaccoon, gripPoint, along } from '../js/pose.js';
const DT = 1 / 60, SCALE = 1.08; // the ranger's, in js/view.js
const flat = v => typeof v === 'number' ? [v] : v && typeof v === 'object' ? Object.values(v).flatMap(flat) : [];

// Jump, then dash before landing, with or without a click. Poses every frame the way js/view.js does.
for (const id of ['broom', 'shovel', 'hammer', 'ninja', 'buster']) for (const click of [false, true]) test(`a dash in a jump can be drawn: ${id}${click ? ', with a dash attack' : ''}`, () => {
  const s = new Sim(3, { first: 1e9 }, { weapons: [{ id, level: 1 }], powers: { dash: 1, jump: 1, dashattack: 1 }, demons: [] }), p = s.ranger, move = new RangerMotion(SCALE), M = id === 'broom' ? null : MODEL[id];
  const G = M && { name: id, style: 'swing', left: M.grip.left / SCALE, right: M.grip.right / SCALE, age: 9 }, len = M ? M.size / SCALE : 1.6, inp = { mx: 1, mz: 0, ax: 9, az: p.z, down: false, press: false };
  let last = null, drop = 0, cut = 0, far = 0;
  const frame = () => {
    s.step(DT, inp); s.ev.length = 0; const m = move.pose(p, DT, s.t, { ...s.C, now: p.act && s.arms.of(p.act), len, ground: () => 0 }, G); assert.ok(flat([m.bar, m.pose, m.yaw, m.spin, m.lift]).every(Number.isFinite), 'every number is a number');
    if (last) far = Math.max(far, RangerMotion.gap(last, m.bar, len)); if (!p.air && p.y > .05) { drop++; if (p.act) cut++; else if (drop > 5) assert.ok(m.bar.d[1] > .5, 'the weapon is up'); } last = m.bar;
  };
  for (let i = 0; i < 20; i++) frame(); inp.jump = true; for (let i = 0; i < 14; i++) frame(); assert.ok(p.air && p.y > 1); inp.dash = true; far = 0; frame(); assert.equal(p.air, null);
  for (let i = 0; i < 30; i++) { if (click && i === 3) inp.press = true; frame(); }
  // no jump of the tip: the fastest cut on the ground, the Buster Sword's, does .67 of its length in a frame
  assert.ok(drop > 5, 'she was drawn on the way down'); assert.equal(cut > 0, click); assert.equal(p.y, 0); assert.ok(far < .7 * len, `the tip jumps ${far.toFixed(2)} in one frame`);
});

// The handle goes beside her, not through her. BUTT: metres the model goes on behind its origin (the hammer's chain, the Buster Sword's pommel).
const BUTT = { broom: 0, hammer: .342, buster: .203 }, joint = n => R_RIG.find(b => b.n === n).a;
// her body as [bone, from, to, radius], in the rest pose
const BODY = [['chest', [0, 1.02, 0], [0, 1.2, .006], .128], ['chest', [-.1, 1.3, 0], [.1, 1.3, 0], .092], ['chest', [-.055, 1.215, .05], [.055, 1.215, .05], .087], ['pelvis', [-.035, .86, -.01], [.035, .86, -.01], .13], ['pelvis', [0, .9, 0], [0, 1, 0], .13], ['head', [0, 1.65, .05], [0, 1.651, .05], .172], ['head', [0, 1.582, .084], [0, 1.583, .084], .12]];
const person = (rig = R_RIG) => { const ch = new THREE.Group(), bones = {}, joint = n => rig.find(b => b.n === n).a; for (const r of rig) { const b = bones[r.n] = new THREE.Bone(), a = r.p ? joint(r.p) : [0, 0, 0]; b.position.set(...r.a.map((v, i) => v - a[i])); (r.p ? bones[r.p] : ch).add(b); } ch.userData = { rig, bones, world: {} }; return ch; };
// how deep a point is in her body, in metres. Below 0 it is outside
const inside = (ch, p, parts = BODY) => Math.max(...parts.map(([n, a, b, r]) => { const M = ch.userData.bones[n].matrixWorld, o = V(...joint(n)), A = V(...a).sub(o).applyMatrix4(M), d = V(...b).sub(o).applyMatrix4(M).sub(A), t = Math.min(1, Math.max(0, p.clone().sub(A).dot(d) / d.lengthSq())); return (r - p.distanceTo(A.addScaledVector(d, t))) * SCALE; }));
function play(id, move, flip) {
  const s = new Sim(3, { first: 1e9 }, { weapons: [{ id, level: 1 }], powers: { combo: 1, dash: 1, jump: 1, dashattack: 1, slam: 1 }, demons: [] }), p = s.ranger, motion = new RangerMotion(SCALE), M = id === 'broom' ? null : MODEL[id], ch = person(), out = [], inp = { mx: 0, mz: 0, ax: p.x + 9, az: p.z, down: false, press: false }; let on = false;
  const G = M && { name: id, style: 'swing', left: M.grip.left / SCALE, right: M.grip.right / SCALE, age: 9 }, len = M ? M.size / SCALE : 1.6, step = (n = 1) => { for (; n > 0; n--) {
    s.step(DT, inp); s.ev.length = 0; const { bar, pose } = motion.pose(p, DT, s.t, { ...s.C, now: p.act && s.arms.of(p.act), len, ground: () => 0 }, G); posePerson(ch, pose, bar); ch.updateMatrixWorld(true); if (!on) continue;
    const at = Array.from({ length: 13 }, (_, i) => V(...along(bar.a, bar.d, -BUTT[id] / SCALE + (bar.tR + BUTT[id] / SCALE) * i / 12))), deep = Math.max(...at.map(q => inside(ch, q)));
    out.push({ act: !!p.act, deep, through: deep > .01 && inside(ch, at[0]) < -.005, head: Math.max(...at.map(q => inside(ch, q, BODY.slice(-2)))), off: SCALE * Math.max(...['L', 'R'].map(k => gripPoint(ch, k).distanceTo(V(...along(bar.a, bar.d, bar['t' + k]))))) });
  } };
  step(50); if (flip) p.side = -p.side;
  if (move === 'dash') { inp.mx = 1; inp.dash = true; step(5); on = inp.press = true; step(); inp.mx = 0; step(75); }
  else if (move === 'dive') { inp.jump = true; step(14); on = inp.press = true; step(80); }
  else if (move === 'heavy') { inp.down = on = true; step(50); inp.down = false; step(90); }
  else { for (let i = 1; i <= move; i++) { on = i === move; inp.press = true; step(); while (!on && p.act.t < s.arms.of(p.act).link + .01) step(); } step(80); }
  return out;
}
for (const id of ['hammer', 'buster']) for (const move of [1, 2, 3, 'dash', 'dive', 'heavy']) for (const flip of move === 'dash' ? [false, true] : [false]) test(`the end of the handle stays out of her: ${id}, ${typeof move === 'number' ? 'hit ' + move : move}${flip ? ', the other way' : ''}`, () => {
  const o = play(id, move, flip), n = f => o.filter(f).length;
  // it may change sides in a fast swing, which takes a frame or two
  assert.ok(n(q => q.through) <= 2, `it comes out of the other side in ${n(q => q.through)} frames`); assert.ok(n(q => q.deep > .02) <= 2, `it is in her in ${n(q => q.deep > .02)} frames`);
});
test('the broom stays off her face in a dash attack, and both hands stay on it', () => { const o = play('broom', 'dash').filter(q => q.act); assert.ok(Math.max(...o.map(q => q.head)) < -.03); assert.ok(Math.max(...o.map(q => q.deep)) < .01); assert.ok(Math.max(...o.map(q => q.off)) < .03); });

// Each corner of a model: [place, bones, weights]
const model = file => { const g = JSON.parse(fs.readFileSync(new URL('../models/' + file, import.meta.url))), B = Buffer.from(g.buffers[0].uri.split(',')[1], 'base64'); return { g, read: i => { const a = g.accessors[i], v = g.bufferViews[a.bufferView], [size, get] = { 5121: [1, 'readUInt8'], 5123: [2, 'readUInt16LE'], 5125: [4, 'readUInt32LE'], 5126: [4, 'readFloatLE'] }[a.componentType], n = { SCALAR: 1, VEC3: 3, VEC4: 4 }[a.type], w = v.byteStride || n * size, o = (v.byteOffset || 0) + (a.byteOffset || 0); return Array.from({ length: a.count }, (_, k) => Array.from({ length: n }, (_, j) => B[get](o + k * w + j * size))); } }; };
const corners = file => { const { g, read } = model(file); return g.nodes.filter(n => n.mesh != null).flatMap(n => g.meshes[n.mesh].primitives.flatMap(p => { const names = n.skin != null && g.skins[n.skin].joints.map(j => g.nodes[j].name), at = read(p.attributes.POSITION), J = names && read(p.attributes.JOINTS_0), W = names && read(p.attributes.WEIGHTS_0); return at.map((q, i) => [q.map((v, j) => v * (n.scale?.[j] ?? 1) + (n.translation?.[j] || 0)), names && J[i].map(j => names[j]), names && W[i]]); })); };
// how deep a point is in her head or hat, in metres: the face and hair as one egg, the brim, then the crown
const inHead = (ch, p) => { const q = p.clone().applyMatrix4(ch.userData.bones.head.matrixWorld.clone().invert()).add(V(...joint('head'))), r = Math.hypot(q.x, q.z); return Math.max((1 - Math.hypot(q.x / .19, (q.y - 1.62) / .19, (q.z - .05) / .2)) * .19, ...[[.29, 1.71, 1.79], [.14, 1.75, 1.97]].map(([R, a, b]) => Math.min(R - r, q.y - a, b - q.y))) * SCALE; };
// Every weapon in a run, or a dash with no attack. start: from standing to a run. rush: a dash that goes on as a run. way: where she goes, from where she faces. Gives how deep the weapon is in her head or hat, how far a hand is from its grip, and the longest move of the weapon in a frame.
// each: gets her, the place of the weapon and its corners each frame, for a closer look.
function carry(name, move, way = 0, fired = false, each = null) {
  const id = name === 'handgun' || name === 'ak47' ? 'gun' : name, s = new Sim(3, { first: 1e9 }, { weapons: [{ id, level: name === 'ak47' ? 2 : 1 }], powers: { dash: 1, jump: 1 }, demons: [] }), p = s.ranger, motion = new RangerMotion(SCALE), M = MODEL[name], ch = person(), inp = { mx: 0, mz: 0, down: false, press: false }, style = ['shovel', 'hammer', 'ninja', 'buster'].includes(name) ? 'swing' : ['ball', 'spear', 'boomerang', 'fireball'].includes(name) ? 'throw' : 'aim';
  const G = M && { name, style, left: M.grip.left / SCALE, right: M.grip.right / SCALE, age: 9 }, len = M ? M.size / SCALE : 1.6, pts = M ? corners(M.file).map(c => V(...c[0]).divideScalar(SCALE)) : Array.from({ length: 40 }, (_, i) => V(0, 0, len * i / 39)), out = { head: -9, off: 0, jump: 0, lean: 0, low: 9 }; let last = null;
  const step = (n, on) => { for (; n > 0; n--) {
    inp.ax = p.x + 9; inp.az = p.z; s.step(DT, inp); s.ev.length = 0; if (G) G.age += DT; const { bar, pose } = motion.pose(p, DT, s.t, { ...s.C, now: null, len, ground: () => 0 }, G); posePerson(ch, pose, bar); ch.updateMatrixWorld(true);
    if (on) {
      const d = V(...bar.d).normalize(), up = V(...(bar.up || [0, 1, 0])); up.addScaledVector(d, -up.dot(d)).normalize(); const at = new THREE.Matrix4().makeBasis(V().crossVectors(up, d), up, d).setPosition(...bar.a);
      for (const q of pts) { const w = q.clone().applyMatrix4(at); out.head = Math.max(out.head, inHead(ch, w)); } each?.(ch, at, pts);
      for (const k of ['L', 'R']) if (bar['t' + k] != null) out.off = Math.max(out.off, SCALE * gripPoint(ch, k).distanceTo(V(...along(bar.a, bar.d, bar['t' + k])))); out.jump = Math.max(out.jump, Math.hypot(...bar.a.map((v, i) => v - last[i]))); out.lean = Math.max(out.lean, Math.hypot(pose.chest[0] - pose.pelvis[0], pose.chest[2] - pose.pelvis[2])); out.low = Math.min(out.low, pose.pelvis[1]);
    } last = bar.a;
  } };
  const go = () => { inp.mx = Math.cos(way); inp.mz = -Math.sin(way); }; step(40); if (move === 'start' || move === 'rush') { go(); inp.dash = move === 'rush'; step(40, true); return out; } if (move === 'run') { go(); step(20); step(40, true); return out; }
  if (move === 'air') { inp.jump = true; step(14); } go(); inp.dash = true; if (fired) G.age = 0; step(12, true); inp.mx = inp.mz = 0; step(8, true); return out;
}
const HELD = ['broom', ...Object.keys(MODEL).filter(n => MODEL[n].kind === 'held')], AIMED = ['paintgun', 'handgun', 'ak47', 'rocket'];
for (const name of HELD) test(`in a dash with no attack the weapon stays off her head and in her hands: ${name}`, () => {
  for (const way of [0, 1.57, -1.57, 3.14]) { const o = carry(name, 'dash', way); assert.ok(o.head < 0, `way ${way}: ${(o.head * 100).toFixed(1)} cm in her head`); assert.ok(o.off < .045, `way ${way}: a hand is ${(o.off * 100).toFixed(1)} cm off`); assert.ok(o.jump < .12, `way ${way}: it jumps ${o.jump.toFixed(2)} in a frame`); }
  const o = carry(name, 'dash'); assert.ok(o.lean > .4 && o.low < .72, 'the dash is still a low lunge');
});
for (const name of AIMED) test(`a dash right after a shot, and a dash in a jump: ${name}`, () => { for (const o of [carry(name, 'dash', 0, true), carry(name, 'air')]) { assert.ok(o.head < 0, `${(o.head * 100).toFixed(1)} cm in her head`); assert.ok(o.off < .035, `a hand is ${(o.off * 100).toFixed(1)} cm off`); } });
for (const name of AIMED) test(`in a run the gun stays off her head and in her hands: ${name}`, () => { for (const way of [0, 1.57, -1.57, 3.14]) { const o = carry(name, 'run', way); assert.ok(o.head < -.005, `way ${way}: ${(o.head * 100).toFixed(1)} cm in her head`); assert.ok(o.off < .035, `way ${way}: a hand is ${(o.off * 100).toFixed(1)} cm off`); } });

// Her real head and body, not the simple shapes above: the brim is wider than those and turns up. part: the corners that mostly follow these bones, and the triangles between them
const triangles = file => { const { g, read } = model(file); let from = 0; return g.nodes.filter(n => n.mesh != null).flatMap(n => g.meshes[n.mesh].primitives.flatMap(p => { const I = read(p.indices).map(q => q[0] + from), out = []; for (let i = 0; i < I.length; i += 3) out.push(I.slice(i, i + 3)); from += g.accessors[p.attributes.POSITION].count; return n.name.startsWith('face_') && n.name !== 'face_smile' ? [] : out; })); };
const RANGER = corners('ranger.gltf.json'), TRIS = triangles('ranger.gltf.json');
const part = bones => { const mine = RANGER.map(([, names, w]) => names && w.reduce((s, e, i) => s + (bones.includes(names[i]) ? e : 0), 0) > w.reduce((a, b) => a + b, 0) / 2), tris = TRIS.filter(t => t.every(i => mine[i])); return { tris, used: [...new Set(tris.flat())] }; }, HEADPART = part(['head']), TORSO = part(['chest', 'pelvis']);
const skinned = (ch, { used }) => { const M = Object.fromEntries(R_RIG.map(b => [b.n, ch.userData.bones[b.n].matrixWorld.clone().multiply(new THREE.Matrix4().makeTranslation(...b.a.map(v => -v)))])), out = []; for (const i of used) { const [p, names, w] = RANGER[i], sum = w.reduce((a, b) => a + b), v = V(); names.forEach((n, j) => { if (w[j]) v.addScaledVector(V(...p).applyMatrix4(M[n]), w[j] / sum); }); out[i] = v; } return out; };
// is a point inside a closed shape? All its triangles together then fill the whole view from there
const within = (p, P, tris) => { let sum = 0; for (const t of tris) { const [a, b, c] = t.map(i => P[i].clone().sub(p)), A = a.length(), B = b.length(), C = c.length(); sum += 2 * Math.atan2(a.dot(b.clone().cross(c)), A * B * C + a.dot(b) * C + a.dot(c) * B + b.dot(c) * A); } return Math.abs(sum) > 2 * Math.PI; };
// how many of these points are in a shape
const crowd = (L, P, tris) => { const box = new THREE.Box3().setFromPoints(tris.flat().map(i => P[i])); return L.filter(q => box.containsPoint(q) && within(q, P, tris)).length; };
for (const move of ['start', 'rush']) test(`the sight of the rocket launcher stays out of her hat and hair when she goes to her right: ${move}`, () => {
  const tube = triangles(MODEL.rocket.file);
  for (const way of [-.8, -1.2, -1.57, -2]) { let frame = 0; const o = carry('rocket', move, way, false, (ch, at, pts) => { if (frame++ % 2 || frame > 24) return; const P = skinned(ch, HEADPART), W = pts.map(q => q.clone().applyMatrix4(at)), n = crowd(W, P, HEADPART.tris) + crowd(HEADPART.used.map(i => P[i]), W, tube); assert.equal(n, 0, `way ${way}, frame ${frame - 1}: ${n} corners of one are in the other`); }); assert.ok(o.off < .035, `way ${way}: a hand is ${(o.off * 100).toFixed(1)} cm off`); }
});
for (const move of ['start', 'rush']) test(`the beach ball stays in front of her belly when she goes backwards: ${move}`, () => {
  for (const way of [3.14, 2.36, 2, -2, -2.36]) { let deep = -9, far = 0; const o = carry('ball', move, way, false, (ch, at) => { const c = V().setFromMatrixPosition(at), P = skinned(ch, TORSO); for (const i of TORSO.used) deep = Math.max(deep, MODEL.ball.size / 2 - P[i].distanceTo(c) * SCALE); for (const k of ['L', 'R']) far = Math.max(far, SCALE * V().setFromMatrixPosition(ch.userData.bones['hand' + k].matrixWorld).distanceTo(c)); }); assert.ok(deep < .045, `way ${way}: ${(deep * 100).toFixed(1)} cm in her belly`); assert.ok(far < MODEL.ball.size / 2 + .05, `way ${way}: a hand is ${(far * 100).toFixed(1)} cm from its middle`); assert.ok(o.jump < .08, `way ${way}: it jumps ${o.jump.toFixed(2)} in a frame`); }
});

test('the feet of a raccoon stay on the sand when it crouches to grab or eats', () => {
  const ch = person(RC_RIG), feet = corners('raccoon.gltf.json').filter(([p, names]) => p[1] < .05 && names[0].match(/^(leg|foot)/));
  const low = o => { poseRaccoon(ch, o); ch.updateMatrixWorld(true); return Math.min(...feet.map(([p, names, w]) => { const sum = w.reduce((a, b) => a + b), v = V(); names.forEach((n, i) => { if (w[i]) v.addScaledVector(V(...p).sub(V(...RC_RIG.find(b => b.n === n).a)).applyMatrix4(ch.userData.bones[n].matrixWorld), w[i] / sum); }); return v.y; })) * 1.4; };
  const stand = low({}); for (const [what, o] of [['grab', { lean: .62, bob: -.07 }], ['eat', { lean: .5, bob: -.03 }]]) assert.ok(Math.abs(low(o) - stand) < .015, `${what}: ${((low(o) - stand) * 100).toFixed(1)} cm`); assert.equal(low({}), stand, 'its legs are long again');
});
