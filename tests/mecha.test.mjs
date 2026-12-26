import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs'; import { fileURLToPath } from 'node:url';
import * as THREE from '../lib/three.module.min.js';
import { createMecha, part, coverAt, sizeOut, startY, target, framing, withGod, fallY, LAND, isGone } from '../js/mecha.js';
import { createFollow } from '../js/god.js'; import { h } from '../js/terrain.js';
// the real model, read from disk
const real = globalThis.fetch; globalThis.self ??= globalThis; globalThis.ProgressEvent ??= class extends Event {}; globalThis.createImageBitmap ??= async () => ({ width: 1, height: 1 });
globalThis.fetch = (u, o) => typeof u === 'string' && u.startsWith('models/') ? Promise.resolve(new Response(fs.readFileSync(fileURLToPath(new URL('../' + u, import.meta.url))))) : real(u, o);
// all of them share one loaded model, so it goes back to its rest pose first
let rest = null; const make = async () => { if (rest) { rest.src.removeFromParent(); for (const [b, p, q] of rest.bones) { b.position.copy(p); b.quaternion.copy(q); } } const scene = new THREE.Scene(), m = createMecha(scene); await m.load(); if (!rest) { rest = { src: m.o.children.at(-1), bones: [] }; rest.src.traverse(b => { if (b.isBone) rest.bones.push([b, b.position.clone(), b.quaternion.clone()]); }); } return { m, tracers: scene.getObjectByName('tracers'), rockets: scene.getObjectByName('rockets'), puffs: scene.children.find(o => o.renderOrder === 12) }; };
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
// points on the model's surface, in the world
const surface = (o, every) => { const p = [], v = V(); o.updateMatrixWorld(true); o.traverse(q => { if (q.isSkinnedMesh) for (let i = 0; i < q.geometry.attributes.position.count; i += every) p.push(q.getVertexPosition(i, v).applyMatrix4(q.matrixWorld).clone()); }); return p; };
test('a rocket never flies through the suit, wherever the target is', async () => {
  for (let a = 0; a < 16; a++) { const yaw = a * Math.PI / 8, { m, rockets } = await make(), s = state({ y: 1.2, gun: true }), M = new THREE.Matrix4(), p = V(), r = { x: s.x, y: 2.8, z: s.z, dx: Math.sin(yaw), dy: 0, dz: Math.cos(yaw) }; for (let i = 0; i < 40; i++) m.update(s, 1 / 60, i / 60); s.rocketT = 0;
    for (let i = 0; i < 20; i++) { m.update(s, 1 / 60, 1 + i / 60); m.drawRockets([r]); if (i > 4) { rockets.getMatrixAt(0, M); p.setFromMatrixPosition(M); const d = Math.min(...surface(m.o, 9).map(q => q.distanceTo(p))); assert.ok(d > .2, `target at ${a * 22.5}, frame ${i}: ${d.toFixed(2)} m from the suit`); } s.rocketT += 1 / 60; r.x += r.dx * 13 / 60; r.z += r.dz * 13 / 60; } }
});
test('the camera keeps the whole suit in the picture and under the turtle bar, at every edge and on the way there', async () => {
  const cloud = []; for (let a = 0; a < 8; a++) { const { m } = await make(), s = state({ y: 1.2, yaw: a * Math.PI / 4, aim: a * Math.PI / 4, gun: true }); for (let i = 0; i < 60; i++) m.update(s, 1 / 60, i / 60); for (const p of surface(m.o, 199)) cloud.push(p.sub(V(-7, h(-7, 0), 0))); }
  const cam = new THREE.PerspectiveCamera(24, 1, 1, 140), v = V(), yaw = .14, pit = .78; // as in view.js
  for (const [W, H, bar, x0, x1] of [[1280, 720, 62, 438, 842], [390, 844, 103, 75, 315], [1024, 768, 62, 310, 714], [960, 960, 62, 278, 682]]) { cam.aspect = W / H; cam.setViewOffset(W, H, 0, -H * .05, W, H);
    const check = (p, e, still) => { const D = 25 * e.far * Math.max(1, 1.5 / cam.aspect), g = Math.max(h(p.x, p.z), 0); cam.position.set(e.x + Math.sin(yaw) * Math.cos(pit) * D, Math.sin(pit) * D, e.z + Math.cos(yaw) * Math.cos(pit) * D); cam.lookAt(e.x, .2, e.z); cam.updateMatrixWorld(); for (const c of cloud) { v.set(p.x + c.x, g + c.y, p.z + c.z).project(cam); const x = (v.x + 1) * W / 2, y = (1 - v.y) * H / 2; assert.ok(y > (still || x > x0 && x < x1 ? bar : 40) && y < H && x > 0 && x < W, `${W}x${H} at ${p.x.toFixed(1)} ${p.z.toFixed(1)}: ${x.toFixed()} ${y.toFixed()}`); } };
    for (const x of [-19.5, -13, -7, -3, 1.3]) for (const z of [-6.1, -3, 0, 3, 6.1]) { const p = { x, z, vx: 0, vz: 0 }; check(p, framing(p, W / H), true); }
    for (const [xa, z0, xb, z1] of [[-19.5, 6.1, -19.5, -6.1], [-19.5, 0, -19.5, -6.1], [1.3, 6.1, -19.5, -6.1], [-19.5, 6.1, 1.3, -6.1], [-9, 6.1, -9, -6.1], [1.3, -6.1, -19.5, 6.1], [-19.5, -6.1, 1.3, 6.1]]) { const p = { x: xa, z: z0, vx: 0, vz: 0 }, e = framing(p, W / H), k = r => 1 - Math.exp(-r / 60);
      for (let i = 0; i < 200; i++) { const dx = Math.sign(Math.round(xb - p.x)), dz = Math.sign(Math.round((z1 - p.z) * 5)), l = Math.hypot(dx, dz) || 1; p.vx += (dx * 9 / l - p.vx) * k(7); p.vz += (dz * 9 / l - p.vz) * k(7); p.x = Math.min(1.3, Math.max(-19.5, p.x + p.vx / 60)); p.z = Math.min(6.1, Math.max(-6.1, p.z + p.vz / 60)); const f = framing(p, W / H), was = e.z; e.x += (f.x - e.x) * k(3.2); e.z += (f.z - e.z) * k(3.2); e.far += (f.far - e.far) * k(2); assert.ok(Math.abs(e.z - was) < .15, 'the camera jumps'); if (i % 4 === 0) check(p, e, false); } } }
});
test('with the god out as well the whole suit stays in the picture, at every edge and on the way there, and so does his face', async () => {
  const cloud = []; for (let a = 0; a < 8; a++) { const { m } = await make(), s = state({ y: 1.2, yaw: a * Math.PI / 4, aim: a * Math.PI / 4, gun: true }); for (let i = 0; i < 60; i++) m.update(s, 1 / 60, i / 60); for (const p of surface(m.o, 199)) cloud.push(p.sub(V(-7, h(-7, 0), 0))); }
  const cam = new THREE.PerspectiveCamera(24, 1, 1, 200), v = V(), yaw = .14, pit = .78, still = (x, z) => ({ x, z, vx: 0, vz: 0 }); // as in view.js
  for (const [W, H] of [[1280, 720], [390, 844], [1024, 768], [960, 960], [844, 390]]) { cam.aspect = W / H; cam.setViewOffset(W, H, 0, -H * .05, W, H); const px = (x, y, z) => { v.set(x, y, z).project(cam); return [(v.x + 1) * W / 2, (1 - v.y) * H / 2]; };
    const check = (p, e, rest) => { const D = 25 * e.far * Math.max(1, 1.5 / cam.aspect), g = Math.max(h(p.x, p.z), 0); cam.position.set(e.x + Math.sin(yaw) * Math.cos(pit) * D, Math.sin(pit) * D, e.z + Math.cos(yaw) * Math.cos(pit) * D); cam.lookAt(e.x, .2, e.z); cam.updateMatrixWorld(); for (const c of cloud) { const [x, y] = px(p.x + c.x, g + c.y, p.z + c.z); assert.ok(x > 0 && x < W && y > 40 && y < H, `${W}x${H} at ${p.x.toFixed(1)} ${p.z.toFixed(1)}: ${x.toFixed()} ${y.toFixed()}`); } if (rest) { const [x, y] = px(2.2, 3.5, 1.6); assert.ok(x < W * .96 && y > 0 && y < H, `${W}x${H}: his face at ${x.toFixed()} ${y.toFixed()}`); } };
    for (const x of [-19.5, -16, -13, -7, 1.3]) for (const z of [-6.1, -3, 0, 3, 6.1]) check(still(x, z), withGod(still(x, z), W / H), true);
    for (const [xa, z0, xb, z1] of [[-19.5, 6.1, -19.5, -6.1], [1.3, 6.1, -19.5, -6.1], [-19.5, 6.1, 1.3, -6.1], [1.3, 0, -19.5, 0], [-19.5, 0, 1.3, 0], [1.3, -6.1, -19.5, 6.1], [-19.5, -6.1, 1.3, 6.1]]) { const p = still(xa, z0), f = createFollow(), go = snap => { const e = withGod(p, W / H); return f.step(1 / 60, snap, e, e, e, true, true); }; go(true);
      for (let i = 0; i < 200; i++) { const dx = Math.sign(Math.round(xb - p.x)), dz = Math.sign(Math.round((z1 - p.z) * 5)), l = Math.hypot(dx, dz) || 1, k = 1 - Math.exp(-7 / 60); p.vx += (dx * 9 / l - p.vx) * k; p.vz += (dz * 9 / l - p.vz) * k; p.x = Math.min(1.3, Math.max(-19.5, p.x + p.vx / 60)); p.z = Math.min(6.1, Math.max(-6.1, p.z + p.vz / 60)); const { x, z } = f.at, e = go(); assert.ok(Math.hypot(e.x - x, e.z - z) < .25, 'the camera jumps'); if (i % 4 === 0) check(p, e); } } }
});
test('the ranger falls from where she was when the key was pressed, and stands before the suit lands', () => {
  for (const y0 of [.3, 1.66, 2.4]) { let was = y0; for (let i = 0; i < 30; i++) { const y = fallY(i / 60, y0); assert.ok(y <= was && was - y < .35, `${was} to ${y}`); was = y; } assert.equal(fallY(LAND - .1, y0), 0); } assert.equal(fallY(1 / 60, 0), 0); assert.equal(fallY(1, undefined), 0); assert.ok(1.66 - fallY(1 / 60, 1.66) < .05 && fallY(.2, 1.66) === 0);
});
test('at the end the ranger is back as soon as the model is gone, not before', () => {
  const s = state({ state: 'out', dur: 1.8 }); let back = null; for (let i = 0; i <= 108; i++) { s.t = i / 60; if (isGone(s)) back ??= s.t; assert.equal(isGone(s), sizeOut(s.t, 1.8) === 0); } assert.ok(back > 1.55 && back < 1.62, 'back at ' + back); assert.ok(!isGone(state()) && !isGone(state({ state: 'start', dur: 1.6 })));
});
test('over water it kicks up spray, over sand sand', async () => {
  for (const x of [1.3, -9]) for (const st of ['start', 'out']) { const { m, puffs } = await make(), dur = st === 'out' ? 1.8 : 1.6; let brown = 0, white = 0; for (let i = 0; i <= dur * 60; i++) { m.update(state({ state: st, dur, t: i / 60, x, z: -3 }), 1 / 60, i / 60); if (i !== (st === 'out' ? 84 : 28)) continue; const c = puffs.geometry.attributes.ic.array; for (let j = 0; j < puffs.geometry.instanceCount; j++) if (c[j * 4] > c[j * 4 + 2] + .1) brown++; else white++; }
    assert.ok(x > 0 ? white > 5 * brown : brown > 5 * white, `${st} at x ${x}: ${brown} brown, ${white} white`); }
});
