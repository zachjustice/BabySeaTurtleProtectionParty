import test from 'node:test'; import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs'; import * as THREE from '../lib/three.module.min.js';
import { createSignature, fangSpots, turtleRoom } from '../js/signature.js';
import { RangerMotion } from '../js/people.js';
test('fangs skip turtles and the ranger', () => {
  const all = fangSpots(-8, 1, 2.4, 17), at = all[3], turtle = { x: at.x + .3, z: at.z }, some = fangSpots(-8, 1, 2.4, 17, [turtle, { x: -8, z: 1 }]);
  assert.equal(all.length, 17); assert.ok(some.length < 17 && some.length >= 14); assert.ok(some.every(f => Math.hypot(f.x - turtle.x, f.z - turtle.z) >= .6));
  assert.deepEqual(some, all.filter(f => some.some(g => g.i === f.i))); assert.deepEqual(fangSpots(0, 0, .3, 5, [{ x: 0, z: 0 }]), []);
});
const stage = (at = [0, 10, 8]) => {
  const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(), body = new THREE.Mesh(new THREE.BoxGeometry(.5, 1.7, .5)); cam.position.set(...at); cam.lookAt(0, 0, 0); cam.updateMatrixWorld();
  const sig = createSignature({ scene, cam, ground: () => 0, ranger: { meshes: [body] }, broom: null }); return { sig, fangs: scene.children.find(m => m.isInstancedMesh && m.instanceMatrix.count === 28), copies: () => scene.children.filter(m => m.t != null && m.visible) };
};
test('a fang never touches a walking turtle', () => { // The head and flippers reach .62 from its middle.
  const { sig, fangs } = stage(), M = new THREE.Matrix4(), V = new THREE.Vector3(), P = fangs.geometry.attributes.position; let seen = 0;
  for (const r of [2.72, 3.12]) for (const [speed, state] of [[.68, {}], [1.12, {}], [2.3, { sprintT: 1 }], [3.1, { jetT: 1 }]]) for (const from of [-4.6, -4, -3.6, -3, -2.4]) for (const z of [0, .4]) {
    const t = { x: from, z, ...state }; sig.reset(); sig.fangs(0, 0, r, [turtleRoom(t)]);
    for (let i = 0; i < 50; i++) { t.x += speed / 60; sig.step(1 / 60, { x: 0, z: 0 }, [turtleRoom(t)]); for (let k = 0; k < fangs.count; k++) { fangs.getMatrixAt(k, M); seen++; for (let j = 0; j < P.count; j++) { V.fromBufferAttribute(P, j).applyMatrix4(M); if (V.y > 0) assert.ok(Math.hypot(V.x - t.x, V.z - t.z) > .62, `r ${r} speed ${speed} from ${from}`); } } }
  } assert.ok(seen > 1000);
});
test('every bite is told who to avoid', () => { const calls = readFileSync(new URL('../js/view.js', import.meta.url), 'utf8').match(/sig\.fangs\(.*?;/g); assert.equal(calls.length, 2); assert.match(calls[0], /onSand\(s\)\);$/); assert.match(calls[1], /onSand\(game\)\);$/); /* event() has no s */ });
test('a copy never covers the ranger, and stays beside her', () => {
  const shown = (x, z) => { const { sig, copies } = stage(); sig.ghost(x, z); sig.step(.05, { x: 0, z: 0 }, []); return copies().length; };
  assert.equal(shown(0, .8), 0); assert.equal(shown(.3, .8), 0); for (const [x, z] of [[.8, 0], [-.8, .2], [0, 2.4], [0, -1.5]]) assert.equal(shown(x, z), 1, `${x} ${z}`);
});
test('weapons stay clear of the hat', () => { // The hat is about .3 wide, from 1.6 up, over x = z = 0.
  const out = b => { const L = Math.hypot(...b.d); let m = 9; for (let t = 0; t < 1.4; t += .02) { const [x, y, z] = b.a.map((v, i) => v + b.d[i] / L * t); if (y > 1.55 && y < 1.85) m = Math.min(m, Math.hypot(x, z)); } return m; };
  assert.ok(out(RangerMotion.lift(2.15, true)) > .3, String(out(RangerMotion.lift(2.15, true)))); for (const n of ['hammer', 'shovel', 'ninja', 'buster']) assert.ok(out(RangerMotion.CARRY[n]) > .3, n);
});
