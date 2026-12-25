import test from 'node:test'; import assert from 'node:assert/strict';
import { career, outfit, path, PLANS, shop } from '../tools/career.mjs'; import { playLevel, SKILL } from '../tools/bots.mjs'; import { ITEM } from '../js/catalog.js'; import { newPlayer } from '../js/player.js';
const spent = p => Object.entries(p.owned).reduce((a, [id, n]) => a + ITEM[id].price.slice(0, n).reduce((x, y) => x + y, 0), 0);
test('a simulated career is repeatable and its money adds up', () => {
  const a = career(3, 'average', 'cheapest', 3), b = career(3, 'average', 'cheapest', 3); assert.deepEqual(a, b);
  assert.equal(a.log.reduce((q, r) => q + r.pay, 0), spent(a.player) + a.player.money); assert.ok(a.player.money >= 0);
});
test('every shopping plan can be bought to the end, with three weapons in hand', () => {
  for (const [k, plan] of Object.entries(PLANS)) { if (!plan) continue; const p = shop({ ...newPlayer(), money: 1e6 }, k); for (const id of plan) assert.ok(p.owned[id], `${k} buys ${id}`); assert.equal(new Set(p.slots.filter(Boolean)).size, 3); }
  for (const id of path('mecha')) assert.ok(ITEM[id]);
});
test('an average player with three weapons finishes level 1 easily', () => {
  const r = playLevel(outfit(['shovel', 'gun', 'airhorn'], 1), 2, SKILL.average); assert.equal(r.turtles, 12); assert.ok(r.saved >= 11);
});
