import test from 'node:test'; import assert from 'node:assert/strict';
import { Sim } from '../js/sim.js'; import { RangerMotion } from '../js/people.js'; import { MODEL } from '../js/slots.js';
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
