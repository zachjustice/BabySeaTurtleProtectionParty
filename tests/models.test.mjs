// The model files against docs/CONTRACT.md.
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs'; import { MODEL, needed } from '../js/slots.js'; import { ITEMS, maxLevel, isWeapon } from '../js/catalog.js'; import { loadout, newPlayer } from '../js/player.js';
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
test('everything a player has is loaded ahead, with what it shoots', () => {
  const has = (id, level = 1, picks) => { const p = newPlayer(); p.owned[id] = level; if (picks) p.picks[id] = picks; if (isWeapon(id)) p.slots = [id, null, null]; return needed(loadout(p)).sort(); }, seen = new Set(), own = new Set(['mecha', 'god']);
  for (const i of ITEMS) for (let n = 1; n <= maxLevel(i.id); n++) for (const o of i.options || [null]) { const L = has(i.id, n, o && Array(n).fill(o.id)); for (const m of L) { assert.ok(MODEL[m], m); seen.add(m); } if (MODEL[i.id] && !own.has(i.id) && i.id !== 'gun') assert.ok(L.includes(i.id), i.id); }
  for (const [n, s] of Object.entries(MODEL)) if (s.file) assert.ok(seen.has(n), n + ' is never loaded ahead');
  assert.deepEqual(has('demon', 1, ['ranged']), ['demon_ranged', 'shot_demon']); assert.deepEqual(has('demon', 2, ['melee', 'flying']), ['demon_flying', 'demon_melee']); assert.deepEqual(has('turret', 3), ['shot_laser', 'turret_laser']); assert.deepEqual(has('rocket'), ['rocket', 'shot_rocket']); assert.deepEqual(has('gun', 2), ['ak47', 'shot_bullet']); assert.deepEqual(has('poison'), ['snack_poison']); assert.deepEqual(has('broom'), []);
});
