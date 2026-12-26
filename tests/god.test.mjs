import test from 'node:test'; import assert from 'node:assert/strict';
import { godPose, createBlend, headTurn, part, swell, jetFront, wideView, createFollow, createGod } from '../js/god.js';
import fs from 'fs'; import * as THREE from '../lib/three.module.min.js'; import { startLevel } from '../js/player.js'; import { newPlayer } from '../js/player.js';
const STATES = ['arrive', 'wait', 'tsunami', 'water', 'leave'], DUR = { arrive: 2.6, wait: 2, tsunami: 3.2, water: 3, leave: 2.2 }, dt = 1 / 60;
test('the head turns the way the target lies', () => {
  // straight ahead is .42 toward the camera (+z) from the dunes (-x)
  const at = (x, z) => headTurn(3, 1, x, z), beak = t => [-Math.cos(t + .42), Math.sin(t + .42)];
  for (const [x, z] of [[-9, -9], [-9, 0], [-9, 9], [-3, 6], [-18, -5]]) { const [bx, bz] = beak(at(x, z)), l = Math.hypot(x - 3, z - 1); assert.ok((bx * (x - 3) + bz * (z - 1)) / l > .999, `${x} ${z}`); }
  assert.ok(at(-9, -9) < at(-9, 0) && at(-9, 0) < at(-9, 9));
});
test('any state can follow any other, from any moment, without a jump', () => {
  // the arms come down and the mouth snaps open on purpose in a few frames
  const LIMIT = { armL: .2, armR: .2, view: .12, grip: .2, pull: .3 };
  for (const a of STATES) for (const b of STATES) for (const cut of [.1, .25, .5, .9, 1]) { const m = createBlend(); let old = null, T = 0; const run = (s, end) => { for (let t = 0, first = true; t <= DUR[s] * end; t += dt, T += dt, first = false) { const p = m.step(godPose(s, part({ t, dur: DUR[s] }), T), dt, first); for (const k in p) { assert.ok(Number.isFinite(p[k])); if (old) assert.ok(Math.abs(p[k] - old[k]) < (k === 'jaw' && (a === 'water' || b === 'water') ? .5 : LIMIT[k] || .11), `${a} to ${b} at ${cut}: ${k} ${old[k]} ${p[k]}`); } old = p; } }; run(a, cut); run(b, 1); }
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
// The real skeleton without its skin. File order: a parent lists its children by number.
function rigged() { const j = JSON.parse(fs.readFileSync(new URL('../models/god.gltf.json', import.meta.url))), all = j.nodes.map(n => { const b = n.name.startsWith('skin_') || n.name === 'rig' ? new THREE.Group() : new THREE.Bone(); b.name = n.name; b.position.set(...n.translation || [0, 0, 0]); return b; }); j.nodes.forEach((n, i) => (n.children || []).forEach(c => all[i].add(all[c]))); return all.find(b => b.name === 'rig'); }
// Plays a state and hands every frame to see(u, where the bones are, scene).
async function play(state, see, from = 0) { const scene = new THREE.Scene(), god = createGod(scene), at = (n, z = 0) => god.o.getObjectByName(n).localToWorld(new THREE.Vector3(0, 0, z)); await god.load([rigged(), null, null]); const dur = DUR[state], N = Math.round(dur * 60); for (let i = 0; i <= N; i++) { const t = Math.min(dur, i / 60), u = t / dur; god.update({ state, t, dur, x: 5, z: 0, aim: [-9, 2], aimY: 0, wave: u < .25 ? 4 - 8 * u : Math.max(-19, 2 - 35 * (u - .25)) }, dt, from + t); scene.updateMatrixWorld(true); see(u, at, scene, god); } }
test('the slam has an impact pose: chest and head down, held, then over and back', async () => {
  const lean = u => godPose('tsunami', u, 0).lean; assert.ok(lean(.18) > .2); for (let u = .26; u <= .291; u += .005) assert.ok(lean(u) < -.19, `${u} ${lean(u)}`); assert.ok(lean(.345) > .04 && Math.abs(lean(.42)) < .06); assert.ok(lean(.24) - lean(.25) > lean(.21) - lean(.22)); // faster and faster
  const low = (get, a, b) => { let best = 1e9, at = 0; for (let u = a; u <= b; u += dt / 3.2) if (get(u) < best) { best = get(u); at = u; } return at; }, chest = low(u => (lean(u) < -.19 ? 0 : 1), .2, .3), head = low(u => -godPose('tsunami', u, 0).x, .2, .3), jaw = low(u => -godPose('tsunami', u, 0).jaw, .2, .3); assert.ok(head > chest && jaw > head + 1 / 192, `${chest} ${head} ${jaw}`);
  const y = {}; await play('tsunami', (u, at) => { y[u.toFixed(3)] = at('head', 2).y; }); const v = u => y[Object.keys(y).reduce((a, b) => Math.abs(b - u) < Math.abs(a - u) ? b : a)]; assert.ok(v(.27) < v(.17) - 1.5 && v(.27) < v(.45) - .8, `${v(.17)} ${v(.27)} ${v(.45)}`);
});
test('hands that stand in the water do not slide', async () => {
  for (const from of [0, 4.4, 9.1]) { const spot = {}; await play('tsunami', (u, at) => { if (u < .26 || u > .355) return; for (const n of ['hand_l', 'hand_r']) { const p = at(n); spot[n] ??= p; assert.ok(p.distanceTo(spot[n]) < .06, `${n} ${u} ${p.distanceTo(spot[n])}`); assert.ok(p.y < .2, `${n} at ${p.y}`); } }, from); }
  const last = {}; await play('water', (u, at) => { for (const n of ['hand_l', 'hand_r']) { const p = at(n); if (last[n] && p.y < -.05) assert.ok(p.distanceTo(last[n]) < .05, `${n} ${u}`); last[n] = p; } });
  const near = {}; await play('tsunami', (u, at) => { for (const n of ['hand_l', 'hand_r']) { const p = at(n); if (near[n]) assert.ok(p.distanceTo(near[n]) < 1, `${n} jumps at ${u}`); near[n] = p; } });
});
test('the wave is up soon after the slam and stays where the rules have it', async () => {
  assert.ok(swell(.3) > .2 && swell(.36) > .99); await play('tsunami', (u, at, scene) => { const w = scene.children.find(o => o.material?.uniforms?.curl); assert.equal(w.visible, u > .26); if (w.visible) assert.ok(Math.abs(w.position.x - Math.max(-19, 2 - 35 * (u - .25))) < 1e-6); });
});
test('nothing breaks on a missing god, a length of 0 or a time that is not a number, and clear() leaves nothing', async () => {
  const scene = new THREE.Scene(), god = createGod(scene); await god.load([rigged(), null, null]); for (const state of STATES) for (const g of [{ t: 0, dur: 0 }, { t: NaN, dur: 2 }, { t: 1, dur: NaN }]) { god.update({ state, x: 5, z: 0, aim: [NaN, 0], ...g }, dt, 1); scene.updateMatrixWorld(true); assert.ok(Number.isFinite(god.o.getObjectByName('hand_l').matrixWorld.elements[12]), `${state} ${JSON.stringify(g)}`); } god.update(null, dt, 2); god.update({ state: 'tsunami', t: .84, dur: 3.2, x: 5, z: 0 }, dt, 3); god.clear(); for (const o of scene.children) assert.ok(!o.visible);
});
test('the camera starts toward him gently, and he is in the picture when his head comes up', () => {
  const near = { x: -10.6, z: 0, far: 1 }, god = { x: -5, z: 0, far: 1.55 }, both = { x: -9, z: -1, far: 1.75 }, f = createFollow(), move = (on, suit) => { const { x, far } = f.at; f.step(dt, false, near, god, both, on, suit); return Math.hypot(f.at.x - x, 25 * (f.at.far - far)); }; f.step(dt, true, near, god, both, false, false); assert.deepEqual(f.at, near);
  let was = 0; for (let i = 0; i < 48; i++) { const d = move(true, false); if (!i) assert.ok(d < .02, `starts with ${d} m`); assert.ok(d - was < .06, `frame ${i}: ${was} to ${d}`); was = d; } assert.ok(f.at.far > 1.4 && f.at.x > -7, `at .8 s ${f.at.far} ${f.at.x}`);
  for (let i = 0; i < 200; i++) move(true, false); was = 0; for (let i = 0; i < 60; i++) { const d = move(true, true); assert.ok(d - was < .06, `mecha, frame ${i}: ${d}`); was = d; } for (let i = 0; i < 300; i++) move(false, true); assert.ok(Math.abs(f.at.x - near.x) < .01 && Math.abs(f.at.far - 1) < .01);
});
test('he draws his head in from the mecha, his hands stay', async () => {
  const at = {}; for (const by of [null, { x: 1.3, z: 1 }]) await play('water', (u, get, _, god) => { god.suit = by; if (Math.abs(u - .5) < .003) at[by ? 'by' : 'free'] = ['head', 'hand_l', 'hand_r'].map(n => get(n)); }); const d = i => at.by[i].distanceTo(at.free[i]); assert.ok(at.by[0].x > at.free[0].x + .5, `head ${at.free[0].x} to ${at.by[0].x}`); assert.ok(d(1) < .02 && d(2) < .02, `hands ${d(1)} ${d(2)}`);
});
