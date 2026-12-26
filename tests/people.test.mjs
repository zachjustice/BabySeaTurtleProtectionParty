import test from 'node:test'; import assert from 'node:assert/strict';
import { Sim } from '../js/sim.js'; import { RangerMotion } from '../js/people.js'; import { MODEL } from '../js/slots.js';
import * as THREE from '../lib/three.module.min.js'; import { R_RIG, V, posePerson, gripPoint, along } from '../js/pose.js';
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
const person = () => { const ch = new THREE.Group(), bones = {}; for (const r of R_RIG) { const b = bones[r.n] = new THREE.Bone(), a = r.p ? joint(r.p) : [0, 0, 0]; b.position.set(...r.a.map((v, i) => v - a[i])); (r.p ? bones[r.p] : ch).add(b); } ch.userData = { rig: R_RIG, bones, world: {} }; return ch; };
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
