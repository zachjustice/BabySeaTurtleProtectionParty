import test from 'node:test'; import assert from 'node:assert/strict';
import { godPose, createBlend, headTurn, part, swell, jetFront, wideView, createGod } from '../js/god.js';
import * as THREE from '../lib/three.module.min.js'; import { startLevel } from '../js/player.js'; import { newPlayer } from '../js/player.js';
const STATES = ['arrive', 'wait', 'tsunami', 'water', 'leave'], DUR = { arrive: 2.6, wait: 2, tsunami: 3.2, water: 3, leave: 2.2 }, dt = 1 / 60;
test('the head turns the way the target lies', () => {
  // straight ahead is .42 toward the camera (+z) from the dunes (-x)
  const at = (x, z) => headTurn(3, 1, x, z), beak = t => [-Math.cos(t + .42), Math.sin(t + .42)];
  for (const [x, z] of [[-9, -9], [-9, 0], [-9, 9], [-3, 6], [-18, -5]]) { const [bx, bz] = beak(at(x, z)), l = Math.hypot(x - 3, z - 1); assert.ok((bx * (x - 3) + bz * (z - 1)) / l > .999, `${x} ${z}`); }
  assert.ok(at(-9, -9) < at(-9, 0) && at(-9, 0) < at(-9, 9));
});
test('any state can follow any other, from any moment, without a jump', () => {
  // the arms come down on purpose in a few frames
  const LIMIT = { armL: .2, armR: .2, view: .12 };
  for (const a of STATES) for (const b of STATES) for (const cut of [.1, .25, .5, .9, 1]) { const m = createBlend(); let old = null, T = 0; const run = (s, end) => { for (let t = 0, first = true; t <= DUR[s] * end; t += dt, T += dt, first = false) { const p = m.step(godPose(s, part({ t, dur: DUR[s] }), T), dt, first); for (const k in p) { assert.ok(Number.isFinite(p[k])); if (old) assert.ok(Math.abs(p[k] - old[k]) < (LIMIT[k] || .11), `${a} to ${b} at ${cut}: ${k} ${old[k]} ${p[k]}`); } old = p; } }; run(a, cut); run(b, 1); }
});
test('a state without a length is over, not broken', () => { for (const g of [{ t: 0, dur: 0 }, { t: 1 }, {}]) assert.equal(part(g), 1); assert.equal(part({ dur: 2 }), 0); assert.equal(part({ t: 1, dur: 2 }), .5); });
test('the wave rises only after the arms are down', () => { for (let u = 0; u <= .27; u += .01) assert.equal(swell(u), 0); assert.ok(godPose('tsunami', .18, 0).armL > .7); assert.ok(godPose('tsunami', .26, 0).armL < .02); assert.ok(swell(.45) > .99); assert.equal(swell(1), 0); });
test('the camera stays with the god until the shell is under', () => { assert.equal(godPose('leave', .64, 0).view, 1); assert.equal(godPose('leave', 1, 0).view, 0); });
test('the water has reached the first enemy when the rules hit it', () => {
  for (const seed of [1, 2, 3]) { const s = startLevel({ ...newPlayer(), level: 8, owned: { broom: 1, god: 1 } }, seed), inp = { mx: 0, mz: 0, ax: -8, az: 0 }, scene = new THREE.Scene(), god = createGod(scene), jet = scene.children.find(o => o.material?.uniforms?.front && o.material.uniforms.len), hits = [], hit = s.hit.bind(s); s.powers.casts = 1; s.hit = (f, o) => { if (o.src === 'god') hits.push([f.x, f.z]); return hit(f, o); };
    while (!s.foes.some(f => !f.safe) || s.t < 12) s.step(dt, inp); inp.god = true; while (!hits.length) { s.step(dt, inp); god.update(s.powers.god, dt, s.t); } const g = s.powers.god; assert.equal(g.state, 'water'); assert.ok(jetFront(g.t, g.dur) >= 1, `${jetFront(g.t, g.dur)} of the way at ${g.t}`);
    assert.ok(jet.visible && jet.material.uniforms.front.value >= 1.14); const end = new THREE.Vector3(0, 0, jet.material.uniforms.len.value).applyQuaternion(jet.quaternion).add(jet.position); assert.ok(Math.hypot(end.x - hits[0][0], end.z - hits[0][1]) < .8, `ends at ${end.x} ${end.z}, hit ${hits[0]}`); }
});
test('the view stays wide while he sinks', () => { assert.ok(!wideView(null)); for (const state of STATES.slice(0, 4)) assert.ok(wideView({ state, t: 3, dur: 3 })); assert.ok(wideView({ state: 'leave', t: 0, dur: 2.2 }) && wideView({ state: 'leave', t: 1.5, dur: 2.2 })); assert.ok(!wideView({ state: 'leave', t: 1.6, dur: 2.2 })); assert.ok(godPose('leave', .7, 0).rise < .25); });
