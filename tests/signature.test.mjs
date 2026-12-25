import test from 'node:test'; import assert from 'node:assert/strict';
import { fangSpots } from '../js/signature.js';
import { RangerMotion } from '../js/people.js';
test('fangs skip turtles and the ranger', () => {
  const all = fangSpots(-8, 1, 2.4, 17), at = all[3], turtle = { x: at.x + .3, z: at.z }, some = fangSpots(-8, 1, 2.4, 17, [turtle, { x: -8, z: 1 }]);
  assert.equal(all.length, 17); assert.ok(some.length < 17 && some.length >= 14); assert.ok(some.every(f => Math.hypot(f.x - turtle.x, f.z - turtle.z) >= .6));
  assert.deepEqual(some, all.filter(f => some.some(g => g.i === f.i))); assert.deepEqual(fangSpots(0, 0, .3, 5, [{ x: 0, z: 0 }]), []);
});
test('weapons stay clear of the hat', () => { // The hat is about .3 wide, from 1.6 up, over x = z = 0.
  const out = b => { const L = Math.hypot(...b.d); let m = 9; for (let t = 0; t < 1.4; t += .02) { const [x, y, z] = b.a.map((v, i) => v + b.d[i] / L * t); if (y > 1.55 && y < 1.85) m = Math.min(m, Math.hypot(x, z)); } return m; };
  assert.ok(out(RangerMotion.lift(2.15, true)) > .3, String(out(RangerMotion.lift(2.15, true)))); for (const n of ['hammer', 'shovel', 'ninja', 'buster']) assert.ok(out(RangerMotion.CARRY[n]) > .3, n);
});
