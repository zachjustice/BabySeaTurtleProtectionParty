import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs'; import { fileURLToPath } from 'node:url';
import * as THREE from '../lib/three.module.min.js';
import { createMecha, part, coverAt, sizeOut, startY, target } from '../js/mecha.js';
import { h } from '../js/terrain.js';
// the real model, read from disk
const real = globalThis.fetch; globalThis.self ??= globalThis; globalThis.ProgressEvent ??= class extends Event {}; globalThis.createImageBitmap ??= async () => ({ width: 1, height: 1 });
globalThis.fetch = (u, o) => typeof u === 'string' && u.startsWith('models/') ? Promise.resolve(new Response(fs.readFileSync(fileURLToPath(new URL('../' + u, import.meta.url))))) : real(u, o);
const make = async () => { const scene = new THREE.Scene(), m = createMecha(scene); await m.load(); return { m, tracers: scene.getObjectByName('tracers'), rockets: scene.getObjectByName('rockets'), puffs: scene.children.find(o => o.renderOrder === 12) }; };
const state = o => ({ state: 'on', t: 0, dur: 8, x: -7, z: 0, y: 0, yaw: 0, aim: 0, vx: 0, vz: 0, gun: false, rocketT: 9, ...o });
const sane = o => { o.updateMatrixWorld(true); o.traverse(q => assert.ok(q.matrixWorld.elements.every(Number.isFinite), q.name)); };
const V = (...a) => new THREE.Vector3(...a);
// puffs within r of the mecha that still cover more than `a`
const near = (puffs, r, a) => { const p = puffs.geometry.attributes.ip.array, c = puffs.geometry.attributes.ic.array; let n = 0; for (let i = 0; i < puffs.geometry.instanceCount; i++) if (Math.hypot(p[i * 4] + 7, p[i * 4 + 2]) < r && c[i * 4 + 3] > a) n++; return n; };
test('every tracer crosses the aim line at chest height, and the barrels point there', async () => {
  const { m, tracers } = await make(), M = new THREE.Matrix4(), p = V(), q = new THREE.Quaternion(), k = V();
  for (const y of [0, 1]) for (const range of [undefined, 4, 9]) for (let a = 0; a < 8; a++) {
    const aim = a * Math.PI / 4, s = state({ y, aim, gun: true, yaw: a % 2 ? 0 : aim, range }), c = JSON.stringify(s); m.update(null, 0, 0); for (let i = 0; i < 60; i++) { s.t = i / 60; m.update(s, 1 / 60, i / 60); } s.t = 0; assert.equal(JSON.stringify(s), c);
    const at = V(s.x + Math.sin(aim) * (range ?? 6), 0, s.z + Math.cos(aim) * (range ?? 6)); at.y = Math.max(h(at.x, at.z), 0) + .8; assert.ok(tracers.count > 0);
    for (let i = 0; i < tracers.count; i++) { tracers.getMatrixAt(i, M); M.decompose(p, q, k); const d = V(0, 0, 1).applyQuaternion(q), off = at.clone().sub(p).cross(d).length(); assert.ok(off < .35, `y ${y} aim ${a} range ${range}: ${off.toFixed(2)} m off`); }
    const muzzle = m.muzzle().clone(), want = at.sub(muzzle).normalize(), barrel = muzzle.sub(V().setFromMatrixPosition(m.o.getObjectByName('barrels').matrixWorld)).normalize(); assert.ok(barrel.angleTo(want) < .1, 'barrels ' + barrel.angleTo(want));
  }
});
test('without the model file the stand-in still fires, from its gun', () => {
  const scene = new THREE.Scene(), m = createMecha(scene), tracers = scene.getObjectByName('tracers'), M = new THREE.Matrix4(), p = V(), q = new THREE.Quaternion(), k = V(), s = state({ y: 1, yaw: 1, aim: 1 }); m.update(s, 1 / 60, 0); assert.ok(!m.ready && !tracers.visible); s.gun = true; let flashed = false; const burst = []; m.o.traverse(o => { if (o.material?.uniforms?.seed) burst.push(o); }); assert.equal(burst.length, 1);
  for (let i = 1; i < 30; i++) { m.update(s, 1 / 60, i / 60); flashed ||= burst[0].visible; } assert.ok(flashed && tracers.visible && tracers.count > 0); assert.ok(burst[0].getWorldPosition(V()).distanceTo(m.muzzle()) < 1e-6);
  for (let i = 0; i < tracers.count; i++) { tracers.getMatrixAt(i, M); M.decompose(p, q, k); assert.ok(m.muzzle().clone().sub(p).cross(V(0, 0, 1).applyQuaternion(q)).length() < .35, 'starts at the gun'); }
  s.gun = false; for (let i = 0; i < 30; i++) m.update(s, 1 / 60, 1); assert.ok(!burst[0].visible && !tracers.visible);
});
test('the point the bullets go to keeps to sensible distances', () => {
  for (const [range, d] of [[undefined, 6], [0, 6], [NaN, 6], [.5, 3.5], [8, 8], [99, 20]]) assert.ok(Math.abs(target({ x: 0, z: 0, range }, Math.PI / 2, V()).x - d) < 1e-9);
});
test('states without a length are over, never NaN', async () => {
  assert.equal(part(0, 0), 1); assert.equal(part(1, undefined), 1); assert.equal(part(1, 4), .25); assert.equal(part(9, 4), 1); assert.equal(sizeOut(0, 0), 0);
  for (const st of ['start', 'on', 'out']) for (const dur of [0, undefined]) { const { m } = await make(); for (const t of [0, .5]) { m.update(state({ state: st, dur, t }), 1 / 60, t); sane(m.o); } }
});
test('at the end nothing solid is left, and the smoke outlives the mecha', async () => {
  for (const dur of [.2, 1, 1.8, 3]) { const c = coverAt(dur); assert.ok(c >= 0 && c < dur); assert.equal(sizeOut(c, dur), 1); assert.equal(sizeOut(dur, dur), 0); }
  const { m, puffs } = await make(), smoke = () => near(puffs, 99, 0); for (let i = 0; i <= 108; i++) { m.update(state({ state: 'out', dur: 1.8, y: 1.2, t: i / 60 }), 1 / 60, i / 60); if (Math.abs(i / 60 - coverAt(1.8) - .1) < .009) assert.ok(m.o.visible && near(puffs, 2, .5) > 40, 'the cloud is thick before it shrinks'); }
  assert.ok(!m.o.visible); assert.ok(smoke() > 5, 'the edge of the cloud is still there'); assert.ok(near(puffs, 1, .25) === 0, 'the middle is clear for the ranger'); for (let i = 0; i < 60; i++) m.update(null, 1 / 60, 2 + i / 60); assert.ok(!puffs.visible);
  m.update(state(), 1 / 60, 9); assert.ok(m.o.visible && m.o.scale.x > .8); m.clear(); assert.ok(!m.o.visible && !puffs.visible);
});
test('rockets show only while they are passed in, also after the mecha', async () => {
  const { m, rockets, puffs } = await make(), list = [{ x: 0, y: 2, z: 0, dx: 1, dy: 0, dz: 0 }]; m.update(state(), 1 / 60, 0); m.drawRockets(list); assert.ok(rockets.visible); m.update(null, 1 / 60, 0); assert.ok(!rockets.visible);
  for (let i = 0; i < 5; i++) { m.update(null, 1 / 60, 0); m.drawRockets(list); assert.ok(rockets.visible && rockets.count === 1); } assert.ok(puffs.visible); m.update(null, 1 / 60, 0); assert.ok(!rockets.visible); m.drawRockets(list); m.clear(); assert.ok(!rockets.visible);
});
test('it stands on the sand until the jets light, then rises to where the rules have it without a jump', async () => {
  const { m } = await make(), smooth = u => u * u * (3 - 2 * u), ground = h(-7, 0), flame = m.o.getObjectByName('nozzle_l').children.at(-1), feet = ['foot_l', 'foot_r'].map(n => m.o.getObjectByName(n)); let before = 0, moved = 0;
  for (let i = 1; i <= 110; i++) { const t = i / 60, on = t >= 1.6; m.update(state(on ? { t: t - 1.6, y: 1.2 } : { state: 'start', dur: 1.6, t, y: 1.2 * smooth(t / 1.6) }), 1 / 60, t); const y = m.o.position.y - ground, lit = flame.visible;
    if (t > .43 && t < 1.02) { assert.equal(y, 0, 'floats at ' + t); for (const f of feet) assert.ok(f.getWorldPosition(V()).y - ground < .5, 'a foot in the air at ' + t); } if (t > .43 && t < .98) assert.ok(!lit, 'lit at ' + t); if (y > .001 && t > .5) assert.ok(lit); if (t >= 1.5) assert.ok(Math.abs(y - 1.2) < .03, 'not up at ' + t); if (t > .5) moved = Math.max(moved, Math.abs(y - before)); before = y; }
  assert.ok(moved < .08, 'jumps ' + moved); assert.equal(startY(.2, 0) > 5, true);
});
test('it leans with the keys at once, and back when they are let go', async () => {
  const { m } = await make(), hips = m.o.getObjectByName('hips'), s = state({ y: 1.2 }), lean = () => { const u = V(0, 1, 0).applyQuaternion(hips.getWorldQuaternion(new THREE.Quaternion())); return Math.atan2(u.x, u.y); }, run = (vx, n) => { for (let i = 0; i < n; i++) { s.vx += (vx - s.vx) * (1 - Math.exp(-7 / 60)); s.t += 1 / 60; m.update(s, 1 / 60, s.t); } return lean(); };
  run(0, 30); const early = run(9, 7), full = run(9, 60); assert.ok(early > .8 * full && full > .3, `${early} of ${full}`); assert.ok(run(0, 7) < -.05, 'leans back'); assert.ok(Math.abs(run(0, 12)) < .03, 'settled'); run(9, 60); assert.ok(run(-9, 7) < -.6 * full, 'turned round');
});
test('a rocket leaves from the pod, which points along it, and is back with the rules in .3 s', async () => {
  for (const yaw of [0, 1.7, 3.1, -1.5]) { const { m, rockets } = await make(), s = state({ y: 1.2 }), M = new THREE.Matrix4(), p = V(), r = { x: s.x, y: 2.8, z: s.z, dx: Math.sin(yaw), dy: 0, dz: Math.cos(yaw) }; for (let i = 0; i < 30; i++) m.update(s, 1 / 60, i / 60); s.rocketT = 0; let first = null;
    for (let i = 0; i < 20; i++) { m.update(s, 1 / 60, 1 + i / 60); m.drawRockets([r]); if (rockets.visible) { rockets.getMatrixAt(0, M); p.setFromMatrixPosition(M); if (!first) { first = p.clone(); assert.ok(first.distanceTo(m.pod()) < .6, 'starts ' + first.distanceTo(m.pod())); const d = m.pod().clone().sub(V().setFromMatrixPosition(m.o.getObjectByName('pod').matrixWorld)); assert.ok(Math.abs(Math.atan2(d.x * r.dz - d.z * r.dx, d.x * r.dx + d.z * r.dz)) < .35, 'pod points elsewhere'); } } s.rocketT += 1 / 60; r.x += r.dx * 13 / 60; r.z += r.dz * 13 / 60; }
    assert.ok(first && p.distanceTo(V(r.x - r.dx * 13 / 60, r.y, r.z - r.dz * 13 / 60)) < 1e-3); }
});
