import test from 'node:test'; import assert from 'node:assert/strict';
import { ITEM, ATTACKS } from '../js/catalog.js';
import { createFlow } from '../js/flow.js';
import { ITEMS } from '../js/catalog.js';
import { newPlayer as brandNew, load, save, buy, equip, startLevel } from '../js/player.js';
const newPlayer = () => ({ ...brandNew(), owned: { broom: 1, ...Object.fromEntries(ATTACKS.map(id => [id, 1])) } }); // owns every attack, so all boards are open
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
  const { f } = open({ money: 5000 }); f.buy('shovel'); f.skip(); assert.equal(f.question, null); f.buy('shovel'); assert.equal(f.player.owned.shovel, 2); assert.equal(f.question, null); f.buy('faster'); assert.equal(f.question, null);
  f.buy('ball'); assert.equal(f.buy('mecha').ok, false); assert.equal(f.question.id, 'ball');
});
test('leaving the question hangs the weapon on the free hook, or keeps the three when all are full', () => {
  const { f, same } = open({ money: 5000 }); f.buy('shovel'); assert.deepEqual(f.leave(), { id: 'shovel', slot: 1 }); assert.equal(f.question, null); assert.deepEqual(f.player.slots, ['broom', 'shovel', null]); same(); assert.equal(f.leave(), null);
  assert.equal(f.undo(), true); assert.deepEqual(f.player.slots, ['broom', null, null]); assert.equal(f.player.money, 5000); same();
  f.buy('shovel'); f.skip(); assert.deepEqual(f.start().slots, ['broom', null, null]); // "Not now"
  f.buy('ball'); f.buy('faster'); assert.deepEqual(f.player.slots, ['broom', 'ball', null]); f.undo(); assert.deepEqual(f.player.slots, ['broom', 'ball', null]); // another purchase
  f.buy('airhorn'); assert.deepEqual(f.start().slots, ['broom', 'ball', 'airhorn']); same();
  f.buy('paintgun'); assert.equal(f.leave(), null); assert.equal(f.question, null); f.buy('spear'); assert.deepEqual(f.start().slots, ['broom', 'ball', 'airhorn']); same();
});
test('undo takes back one purchase with its money, level, pick and slot', () => {
  const { f, same } = open({ ...full(), money: 2000 }), start = f.player; f.buy('fireball'); f.equip('fireball', 0); assert.deepEqual(f.lastBuy, { id: 'fireball', name: 'Fireball', price: ITEM.fireball.price[0] }); assert.equal(f.undo(), true); assert.deepEqual(f.player, start); assert.equal(f.lastBuy, null); assert.equal(f.undo(), false); same();
  f.buy('fireball'); assert.equal(f.undo(), true); assert.equal(f.question, null); f.buy('fireball'); f.buy('demon', 'flying'); assert.deepEqual(f.item('demon').picks, ['Flying']); const money = f.player.money; f.undo(); assert.equal(f.player.money, money + 400); assert.deepEqual(f.item('demon').picks, []); assert.equal(f.player.owned.fireball, 1); same();
});
test('undo ends when the level starts and never takes back pay', () => { const { f } = open({ money: 500 }); f.buy('shovel'); assert.equal(f.start(), f.player); assert.equal(f.undo(), false); assert.equal(f.question, null); f.buy('faster'); f.finish(result()); assert.equal(f.undo(), false); });
test('refused purchases change and save nothing', () => { let n = 0; const f = createFlow({ player: { ...newPlayer(), money: 185 }, save: () => (n++, true) }); assert.equal(f.buy('faster').ok, true); for (const id of ['faster', 'shovel', 'hammer', 'broom', 'nope']) assert.equal(f.buy(id).ok, false); assert.equal(n, 1); assert.equal(f.player.money, 60); assert.equal(f.lastBuy.id, 'faster'); });
test('item states', () => {
  const { f } = open({ money: 260 }), s = id => f.item(id); assert.equal(s('shovel').state, 'buy'); assert.deepEqual([s('hammer').state, s('hammer').needs], ['locked', [{ id: 'shovel', name: 'Shovel' }]]); assert.deepEqual(s('mecha').needs.map(n => n.id), ['buster', 'rocket']); assert.equal(s('broom').state, 'complete'); assert.equal(s('broom').slot, 0);
  f.buy('shovel'); const i = s('shovel'); assert.deepEqual([i.state, i.short, i.level, i.max, i.price, i.text, i.nextText], ['short', 140, 1, 3, 250, 'Hits harder than the broom', 'Hits even harder']);
  const { f: g } = open({ money: 5000 }); g.buy('fireball'); assert.equal(g.item('demon').state, 'option'); assert.equal(g.buy('demon').why, 'option'); assert.equal(g.buy('demon', 'melee').ok, true); assert.equal(g.item('demon').state, 'option');
});
test('items come in tree order: what an item needs is listed before it', () => { const L = open().f.branches().flatMap(b => b.items.map(i => i.id)); assert.equal(L.length, ITEMS.length); for (const i of ITEMS) for (const n of i.needs) assert.ok(L.indexOf(n) < L.indexOf(i.id), i.id); });
test('with no weapon equipped the level starts with the broom', () => { const { f, same } = open(full()); assert.equal(f.bare, false); for (const n of [0, 1, 2]) f.equip(null, n); assert.equal(f.bare, true); same(); assert.deepEqual(startLevel(f.start()).arms.list.map(w => w.id), ['broom']); });
test('a browser that will not save is reported', () => { const f = createFlow({ player: { ...newPlayer(), money: 500 }, save: () => false }); assert.equal(f.saved, true); f.buy('faster'); assert.equal(f.saved, false); assert.equal(f.player.owned.faster, 1); });

// undo and slot changes
test('undo keeps slot changes made after the purchase', () => {
  const { f, same } = open({ ...full(), money: 2000 }); f.buy('faster'); f.equip('ball', 0); f.undo(); assert.deepEqual(f.player.slots, ['ball', 'shovel', 'broom']); assert.equal(f.player.money, 2000); same();
  f.buy('shovel'); f.equip(null, 1); f.undo(); assert.deepEqual(f.player.slots, ['ball', null, 'broom']); assert.equal(f.player.owned.shovel, 1); // second level: the weapon stays
});
test('undo takes out only the returned weapon and puts back the one it replaced', () => {
  const { f, same } = open({ ...full(), money: 2000 }); f.buy('fireball'); f.equip('fireball', 0); f.equip('ball', 1); f.equip('fireball', 0); f.undo(); assert.deepEqual(f.player.slots, ['broom', 'ball', 'shovel']); same();
  f.buy('fireball'); f.equip('fireball', 0); f.equip('broom', 2); f.undo(); assert.deepEqual(f.player.slots, [null, 'ball', 'broom']); // broom is already back in another slot
  f.buy('fireball'); f.equip('fireball', 1); f.equip('fireball', 2); f.undo(); assert.deepEqual(f.player.slots, [null, 'broom', null]); // moved on: its old slot is taken
});
// two tabs on one save
const tabs = (o = {}) => { const d = disk(); d.save({ ...newPlayer(), ...o }); return { d, a: createFlow(d), b: createFlow(d) }; };
test('a tab takes over what another tab saved, and drops undo and the equip question', () => {
  const { d, a, b } = tabs({ money: 1000 }); assert.equal(a.sync(), false); a.buy('shovel'); assert.equal(a.sync(), false); assert.ok(a.question); b.sync(); b.buy('faster');
  assert.equal(a.sync(), true); assert.equal(a.player.owned.faster, 1); assert.equal(a.player.owned.shovel, 1); assert.equal(a.lastBuy, null); assert.equal(a.question, null); assert.equal(a.undo(), false); assert.deepEqual(a.player, d.load());
});
test('a purchase or slot change never writes over another tab, even before it hears of it', () => {
  const { d, a, b } = tabs({ money: 1000 }); a.buy('shovel'); b.buy('faster'); a.equip('shovel', 1); const p = d.load(); assert.equal(p.money, 725); assert.deepEqual([p.owned.shovel, p.owned.faster, p.slots[1]], [1, 1, 'shovel']);
  b.buy('ball'); assert.equal(a.undo(), false); assert.equal(d.load().owned.ball, 1);
});
test('a level finished in a stale tab adds its pay to the newer save', () => {
  const { d, a, b } = tabs({ money: 1000 }); a.start(); b.start(); b.finish(result()); b.buy('shovel'); b.start(); b.finish(result({ round: 1, level: 2 })); const p = d.load(); assert.equal(p.rounds, 2);
  assert.equal(a.sync(), false); assert.equal(a.player.rounds, 0); // not in the middle of a level
  assert.equal(a.finish(result()), true); const q = d.load(); assert.equal(q.money, p.money + 225); assert.equal(q.rounds, 3); assert.equal(q.level, 3); assert.equal(q.owned.shovel, 1); assert.deepEqual(a.player, q); assert.equal(a.finish(result()), false); assert.equal(d.load().money, q.money);
});
// the attacks open the other boards
test('the attacks are bought in order, open every other board, and undo closes them again', () => {
  const d = disk(), f = createFlow({ player: { ...brandNew(), money: 5000 }, save: d.save }), boards = () => f.branches().filter(b => b.open).map(b => b.id); assert.deepEqual(boards(), ['attacks']); assert.deepEqual([f.gate.open, f.gate.have], [false, 0]);
  assert.deepEqual([f.item('shovel').state, f.item('shovel').needs.map(n => n.id), f.item('hammer').state], ['closed', ATTACKS, 'closed']); assert.equal(f.buy('shovel').why, 'closed'); assert.equal(f.player.money, 5000);
  for (const [i, id] of ATTACKS.entries()) { for (const later of ATTACKS.slice(i + 1)) assert.equal(f.buy(later).why, 'locked'); assert.equal(f.gate.open, false); assert.equal(f.buy(id).ok, true); assert.equal(f.question, null); assert.equal(f.gate.have, i + 1); }
  assert.equal(f.gate.open, true); assert.equal(boards().length, 5); assert.equal(f.item('shovel').state, 'buy'); f.undo(); assert.equal(f.gate.open, false); assert.equal(f.item('shovel').state, 'closed'); assert.deepEqual(d.load(), f.player);
});
test('what is already owned on a closed board can still be hung up', () => {
  const f = createFlow({ player: { ...brandNew(), money: 5000, owned: { broom: 1, shovel: 1 } }, save: () => true }); assert.equal(f.item('shovel').state, 'closed'); assert.equal(f.buy('shovel').why, 'closed'); assert.equal(f.equip('shovel', 1).ok, true); assert.deepEqual(f.player.slots, ['broom', 'shovel', null]);
});
test('buying, equipping and undoing say so, so models can load ahead', () => {
  const d = disk(), n = []; d.save({ ...newPlayer(), money: 500 }); const f = createFlow({ ...d, changed: () => n.push([f.question?.id, ...f.player.slots]) });
  f.buy('shovel'); assert.deepEqual(n.at(-1), ['shovel', 'broom', null, null]); f.equip('shovel', 1); assert.deepEqual(n.at(-1).slice(1), ['broom', 'shovel', null]); f.undo(); assert.deepEqual(n.at(-1).slice(1), ['broom', null, null]); const k = n.length; f.select('gun'); f.buy('rocket'); assert.equal(n.length, k);
});
