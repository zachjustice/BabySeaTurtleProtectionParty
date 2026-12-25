import test from 'node:test'; import assert from 'node:assert/strict';
import { createFlow } from '../js/flow.js';
import { ITEMS } from '../js/catalog.js';
import { newPlayer, load, save, buy, equip } from '../js/player.js';
const disk = () => { const m = new Map(), s = { getItem: k => m.get(k) ?? null, setItem: (k, v) => m.set(k, v), removeItem: k => m.delete(k) }; return { save: p => save(p, s), load: () => load(s) }; };
const open = (o = {}) => { const d = disk(), f = createFlow({ player: { ...newPlayer(), ...o }, save: d.save }); return { d, f, same: () => assert.deepEqual(d.load(), f.player) }; };
const result = (o = {}) => ({ round: 0, level: 1, passed: true, turtles: 12, saved: 9, time: 90, pay: { lines: [], total: 225 }, ...o });
const full = () => { let p = { ...newPlayer(), money: 5000 }; for (const id of ['shovel', 'ball']) { p = buy(p, id).player; p = equip(p, id, p.slots.indexOf(null)); } return p; };

test('a result pays once and is saved, even after a reload', () => {
  const { f, d, same } = open(); assert.equal(f.finish(result()), true); assert.equal(f.player.money, 225); assert.equal(f.player.level, 2); same();
  assert.equal(f.finish(result()), false); assert.equal(f.player.money, 225);
  const g = createFlow({ player: d.load(), save: d.save }); assert.equal(g.finish(result()), false); assert.equal(g.player.money, 225); assert.equal(g.result.saved, 9);
});
test('a failed level pays and is tried again', () => { const { f } = open(); f.finish(result({ passed: false })); assert.equal(f.player.money, 225); assert.equal(f.player.level, 1); assert.equal(f.retry, true); f.finish(result({ round: 1 })); assert.equal(f.retry, false); });
test('a new weapon goes into a free slot in one action', () => {
  const { f, same } = open({ money: 500 }); assert.equal(f.buy('shovel').ok, true); assert.deepEqual(f.question, { id: 'shovel', name: 'Shovel', free: 1 });
  assert.deepEqual(f.equip('shovel', f.question.free), { ok: true, id: 'shovel', slot: 1, out: null, moved: null }); assert.equal(f.question, null); assert.deepEqual(f.player.slots, ['broom', 'shovel', null]); same();
});
test('with full slots the player picks which one comes out', () => {
  const { f, same } = open(full()); f.buy('airhorn'); assert.equal(f.question.free, -1); assert.deepEqual(f.player.slots, ['broom', 'shovel', 'ball']);
  assert.equal(f.equip('airhorn', 1).out, 'shovel'); assert.equal(f.question, null); same(); assert.deepEqual(f.weapons().map(w => w.id), ['broom', 'shovel', 'airhorn', 'ball']);
});
test('moving an equipped weapon takes nothing out', () => { const { f } = open(full()), r = f.equip('ball', 0); assert.equal(r.out, null); assert.equal(r.moved, 'broom'); assert.deepEqual(f.player.slots, ['ball', 'shovel', 'broom']); assert.equal(f.equip('ball', 0).out, null); assert.equal(f.equip('rocket', 0).ok, false); });
test('another level and automatic items ask nothing', () => {
  const { f } = open({ money: 5000 }); f.buy('shovel'); f.skip(); assert.equal(f.question, null); f.buy('shovel'); assert.equal(f.player.owned.shovel, 2); assert.equal(f.question, null); f.buy('run'); assert.equal(f.question, null);
  f.buy('ball'); f.buy('run'); assert.equal(f.question.id, 'ball'); f.undo(); assert.equal(f.question.id, 'ball');
});
test('undo takes back one purchase with its money, level, pick and slot', () => {
  const { f, same } = open({ ...full(), money: 2000 }), start = f.player; f.buy('fireball'); f.equip('fireball', 0); assert.deepEqual(f.lastBuy, { id: 'fireball', name: 'Fireball', price: 250 }); assert.equal(f.undo(), true); assert.deepEqual(f.player, start); assert.equal(f.lastBuy, null); assert.equal(f.undo(), false); same();
  f.buy('fireball'); assert.equal(f.undo(), true); assert.equal(f.question, null); f.buy('fireball'); f.buy('demon', 'flying'); assert.deepEqual(f.item('demon').picks, ['Flying']); const money = f.player.money; f.undo(); assert.equal(f.player.money, money + 400); assert.deepEqual(f.item('demon').picks, []); assert.equal(f.player.owned.fireball, 1); same();
});
test('undo ends when the level starts and never takes back pay', () => { const { f } = open({ money: 500 }); f.buy('shovel'); assert.equal(f.start(), f.player); assert.equal(f.undo(), false); assert.equal(f.question, null); f.buy('run'); f.finish(result()); assert.equal(f.undo(), false); });
test('refused purchases change and save nothing', () => { let n = 0; const f = createFlow({ player: { ...newPlayer(), money: 160 }, save: () => (n++, true) }); assert.equal(f.buy('run').ok, true); for (const id of ['run', 'shovel', 'hammer', 'broom', 'nope']) assert.equal(f.buy(id).ok, false); assert.equal(n, 1); assert.equal(f.player.money, 60); assert.equal(f.lastBuy.id, 'run'); });
test('item states', () => {
  const { f } = open({ money: 260 }), s = id => f.item(id); assert.equal(s('shovel').state, 'buy'); assert.deepEqual([s('hammer').state, s('hammer').needs], ['locked', [{ id: 'shovel', name: 'Shovel' }]]); assert.deepEqual(s('mecha').needs.map(n => n.id), ['buster', 'rocket']); assert.equal(s('broom').state, 'complete'); assert.equal(s('broom').slot, 0);
  f.buy('shovel'); const i = s('shovel'); assert.deepEqual([i.state, i.short, i.level, i.max, i.price, i.text, i.nextText], ['short', 140, 1, 3, 250, 'Hits harder than the broom', 'Hits even harder']);
  const { f: g } = open({ money: 5000 }); g.buy('fireball'); assert.equal(g.item('demon').state, 'option'); assert.equal(g.buy('demon').why, 'option'); assert.equal(g.buy('demon', 'melee').ok, true); assert.equal(g.item('demon').state, 'option');
});
test('items come in tree order: what an item needs is listed before it', () => { const L = open().f.branches().flatMap(b => b.items.map(i => i.id)); assert.equal(L.length, ITEMS.length); for (const i of ITEMS) for (const n of i.needs) assert.ok(L.indexOf(n) < L.indexOf(i.id), i.id); });
test('a level needs a weapon', () => { const { f, same } = open(); assert.equal(f.canStart, true); assert.equal(f.equip(null, 0).out, 'broom'); assert.equal(f.canStart, false); same(); f.equip('broom', 2); assert.equal(f.canStart, true); });
test('a browser that will not save is reported', () => { const f = createFlow({ player: { ...newPlayer(), money: 500 }, save: () => false }); assert.equal(f.saved, true); f.buy('run'); assert.equal(f.saved, false); assert.equal(f.player.owned.run, 1); });
