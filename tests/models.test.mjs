// The model files against docs/CONTRACT.md.
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs'; import { MODEL } from '../js/slots.js';
const read = f => JSON.parse(fs.readFileSync(new URL('../models/' + f, import.meta.url))), tris = g => g.meshes.flatMap(m => m.primitives).reduce((n, p) => n + g.accessors[p.indices].count / 3, 0);
const slots = Object.entries(MODEL).filter(([, s]) => s.file && s.look === 'toon'), spot = (g, n) => g.nodes.find(e => e.name === n)?.translation;
test('every model file fits its slot', () => {
  for (const [n, s] of slots) { const g = read(s.file), most = s.kind === 'body' ? 8000 : 3000; assert.ok(tris(g) <= most, `${n}: ${tris(g)} triangles`); assert.equal(g.buffers.length, 1, n); assert.ok(!g.images?.length, n + ' has a picture'); for (const p of g.meshes.flatMap(m => m.primitives)) { const c = g.accessors[p.attributes.COLOR_0]; assert.ok(c && c.type === 'VEC4' && c.componentType === 5121 && c.normalized, n + ' colours'); } }
});
test('held models reach as far as their slot says, and guns have a muzzle', () => {
  for (const [n, s] of slots) if (s.kind === 'held') { const g = read(s.file), far = Math.max(...g.nodes.filter(e => e.mesh != null).flatMap(e => g.meshes[e.mesh].primitives.map(p => g.accessors[p.attributes.POSITION].max[2] * (e.scale?.[2] ?? 1) + (e.translation?.[2] || 0)))); if (['airhorn', 'paintgun', 'handgun', 'rocket'].includes(n)) { assert.ok(Math.abs(far - s.size) < .05, `${n}: ${far} is not ${s.size}`); assert.ok(spot(g, 'muzzle')?.[2] > .1, n + ' muzzle'); } }
});
test('demons can stand, move and attack', () => {
  for (const t of ['melee', 'ranged', 'flying']) { const g = read(MODEL['demon_' + t].file); assert.deepEqual(g.animations.map(a => a.name).sort(), ['attack', 'idle', 'move'], t); assert.equal(g.skins.length, 1, t); }
});
test('snacks can be empty, and turtle gear has loose straps', () => {
  const names = f => read(MODEL[f].file).meshes.map(m => m.name);
  for (const n of ['snack', 'snack_poison']) { assert.ok(names(n).includes('food'), n); assert.ok(names(n).length > 1, n + ' leaves nothing behind'); }
  for (const n of ['turret_paint', 'turret_pellet', 'turret_laser', 'gopro', 'jets']) assert.ok(names(n).includes('straps'), n); assert.ok(names('jets').includes('head'));
});
