import test from 'node:test'; import assert from 'node:assert/strict';
import { stepShots } from '../js/shots.js';
import { ATTACKS, ITEMS, ITEM, SLOTS, BRANCHES, maxLevel, textFor } from '../js/catalog.js';
import { newPlayer, isOpen, canBuy, buy, equip, loadout, startLevel, finishLevel, clean, load, save, erase } from '../js/player.js';
import { MODEL, heldModel } from '../js/slots.js';
import { play, playLevel, BOTS } from '../tools/bots.mjs';
import { Sim } from '../js/sim.js';
const five = () => ({ broom: 1, ...Object.fromEntries(ATTACKS.map(id => [id, 1])) }), rich = () => ({ ...newPlayer(), money: 1e6, owned: five() });
const get = (p, id, o) => { const r = buy(p, id, o); assert.ok(r.ok, id + ' ' + r.why); return r.player; };
export const everything = () => { let p = rich(); for (let left = true; left;) { left = false; for (const i of ITEMS) while (canBuy(p, i.id, i.options?.[0].id).ok) { p = get(p, i.id, i.options?.[0].id); left = true; } } return p; };
test('catalog is sound', () => {
  assert.equal(new Set(ITEMS.map(i => i.id)).size, ITEMS.length);
  for (const i of ITEMS) { assert.ok(BRANCHES.some(b => b.id === i.branch)); for (const n of i.needs) assert.ok(ITEM[n], n); for (const m of [i.model, ...(i.models || []), ...(i.options || []).map(o => o.model)]) if (m && !['broom', 'gun'].includes(m)) assert.ok(MODEL[m], m); if (i.slot === 'weapon') for (let l = 1; l <= maxLevel(i.id); l++) { const h = heldModel(i.id, l); assert.ok(h === null || MODEL[h], h); } assert.ok(textFor(i.id, 1) && textFor(i.id, maxLevel(i.id))); }
});
test('every item can be reached and bought to its top level', () => { const p = everything(); for (const i of ITEMS) assert.equal(p.owned[i.id], maxLevel(i.id), i.id); });
test('buying checks money, order, limit and option, and changes nothing when refused', () => {
  const p = { ...rich(), money: 100 }; assert.equal(buy(p, 'shovel').why, 'money'); assert.equal(buy(p, 'shovel').player, p); assert.deepEqual(canBuy(rich(), 'bite').needs, ['faster', 'heavier']);
  assert.equal(canBuy(rich(), 'broom').why, 'max'); assert.equal(canBuy(rich(), 'constructor').why, 'unknown'); assert.equal(canBuy(get(rich(), 'fireball'), 'demon').why, 'option');
  const q = rich(), r = buy(q, 'shovel').player; assert.equal(q.owned.shovel, undefined); assert.equal(r.money, 1e6 - 150);
  assert.deepEqual(canBuy(get(get(rich(), 'faster'), 'heavier'), 'bite').ok, true);
});
test('attacks open one after another, and then everything else', () => {
  assert.deepEqual(ATTACKS, ['combo', 'dash', 'jump', 'dashattack', 'slam']); let p = { ...newPlayer(), money: 1e6 };
  for (const [i, id] of ATTACKS.entries()) {
    assert.ok(isOpen(p, 'attacks')); for (const b of BRANCHES) if (b.id !== 'attacks') assert.equal(isOpen(p, b.id), false);
    assert.deepEqual({ ...canBuy(p, 'shovel'), price: 0 }, { ok: false, why: 'closed', needs: ATTACKS.slice(i), price: 0 }); if (i < 4) assert.equal(canBuy(p, ATTACKS[i + 1]).why, 'locked'); p = get(p, id);
  }
  assert.ok(BRANCHES.every(b => isOpen(p, b.id))); assert.ok(canBuy(p, 'shovel').ok); assert.equal(canBuy({ ...p, money: 0 }, 'shovel').why, 'money');
});
test('saves from before Attacks keep what they had', () => {
  const old = o => clean({ v: 1, money: 10, level: 5, rounds: 9, owned: { broom: 1, ...o }, slots: ['broom', null, null] });
  assert.deepEqual(old({ run: 3, dash: 1, slam: 1 }).owned, five()); assert.equal(old({ run: 3 }).money, 560); assert.equal(old({ run: 1 }).money, 110); assert.deepEqual(old({ dash: 1 }).owned, { broom: 1, combo: 1, dash: 1 });
  const p = old({ run: 2, shovel: 2, buster: 1 }); assert.deepEqual(p.owned, { broom: 1, shovel: 2, buster: 1, combo: 1 }); assert.equal(canBuy(p, 'shovel').why, 'closed'); assert.deepEqual(equip(p, 'buster', 1).slots, ['broom', 'buster', null]); assert.deepEqual(clean(p), p);
});
test('three weapons of any kind, no doubles, only owned ones', () => {
  let p = get(get(rich(), 'shovel'), 'ball'); p = equip(p, 'shovel', 0); assert.deepEqual(p.slots, ['shovel', null, null]); p = equip(equip(p, 'broom', 1), 'ball', 2); assert.deepEqual(p.slots, ['shovel', 'broom', 'ball']);
  p = equip(p, 'ball', 0); assert.deepEqual(p.slots, ['ball', 'broom', 'shovel']); assert.equal(equip(p, 'rocket', 0), p); assert.equal(equip(p, 'ball', SLOTS), p); assert.deepEqual(loadout({ ...p, slots: [null, null, null] }).weapons, [{ id: 'broom', level: 1 }]);
});
test('saves survive a round trip and bad data', () => {
  const m = new Map(), s = { getItem: k => m.get(k) ?? null, setItem: (k, v) => m.set(k, v), removeItem: k => m.delete(k) }, p = everything(); save(p, s); assert.deepEqual(load(s), p); erase(s); assert.deepEqual(load(s), newPlayer());
  for (const bad of [null, 7, [], { v: 9 }, { v: 1, money: 'x', slots: ['rocket', 'broom', 'broom'], owned: { broom: -3, shovel: 99 }, picks: 4 }]) { const c = clean(bad); assert.ok(Number.isInteger(c.money)); assert.equal(c.owned.broom >= 1, true); assert.equal(c.slots.length, SLOTS); assert.ok(!c.slots.includes('rocket')); }
  const broken = { getItem() { throw 1; }, setItem() { throw 1; }, removeItem() { throw 1; } }; save(p, broken); assert.deepEqual(load(broken), p); erase(broken);
});
test('a level starts from the player, repeats exactly, and pays once', () => {
  const p = newPlayer(), a = playLevel(p, 5, BOTS.average), b = playLevel(p, 5, BOTS.average); assert.deepEqual(a, b); assert.equal(a.pay.lines.reduce((t, l) => t + l.amount, 0), a.pay.total);
  const q = finishLevel(p, a); assert.equal(q.money, a.pay.total); assert.equal(q.level, 2); assert.equal(finishLevel(q, a), q); const f = finishLevel(p, { ...a, passed: false }); assert.equal(f.level, 1);
});
test('level 1 with a broom plays the same as the last time it was tuned', () => {
  const R = Array.from({ length: 20 }, (_, i) => play(i + 1, BOTS.weak)); assert.equal(R.reduce((a, r) => a + r.saved, 0), 237); assert.equal(R.reduce((a, r) => a + r.pay, 0), 8325);
});
test('later levels bring more at once', () => { let p = { ...newPlayer(), level: 3 }, s = startLevel(p, 1), m = 0; while (!s.done && s.t < 300) { s.step(1 / 60, { mx: 0, mz: 0, ax: 0, az: 0 }); s.ev.length = 0; m = Math.max(m, s.foes.filter(f => !f.safe).length); } assert.equal(m, 3); assert.ok(s.done); });
test('a full kit at a high level finishes with sane numbers', () => {
  for (let seed = 1; seed < 6; seed++) { const s = startLevel({ ...everything(), level: 6 }, seed); play(seed, BOTS.strong, null, s); assert.ok(s.done); assert.ok([s.ranger.x, s.ranger.z, ...s.turtles.flatMap(t => [t.x, t.z])].every(Number.isFinite)); assert.equal(s.saved + s.lost, 12); }
});
test('shots pierce, bounce, blast and come home', () => {
  const mk = () => { const s = new Sim(1); s.foes = [3, 5, 7].map((x, i) => ({ id: i, kind: 'teen', x: x - 12, y: 0, z: 0, vx: 0, vz: 0, yaw: 0, t: 0, state: 'walk', hp: 3, flash: 0 })); s.ranger.x = -12; s.ranger.z = 0; return s; }, run = (s, o, n = 90) => { s.shoot({ kind: 'x', src: 'spear', x: -12, z: 0, yaw: Math.PI / 2, ...o }); for (let i = 0; i < n; i++) { s.foes.forEach(f => { f.vx = f.vz = 0; }); s.t += 1 / 60; stepShots(s, 1 / 60); } return s.foes.map(f => f.hp); };
  assert.deepEqual(run(mk(), { dmg: 1 }), [2, 3, 3]); assert.deepEqual(run(mk(), { dmg: 1, pierce: Infinity }), [2, 2, 2]); assert.deepEqual(run(mk(), { dmg: 1, speed: 400, life: .05 }), [2, 3, 3]); assert.deepEqual(run(mk(), { dmg: 1, bounce: 2 }), [2, 2, 2]); assert.deepEqual(run(mk(), { blast: { r: 2.2, dmg: 1 } }), [2, 2, 3]);
  const s = mk(); assert.deepEqual(run(s, { dmg: 1, back: true, out: .6 }, 200), [1, 1, 1]); assert.equal(s.shots.length, 0);
});
test('the stats screen rates match the amounts', () => { const s = startLevel({ ...everything(), level: 2 }, 1); s.turtles.forEach(t => { t.state = 'sea'; }); s.gone = 7; for (const l of s.pay().lines) { const [, rate, n] = /\$(\d+) (?:per (turtle|heavy))?/.exec(l.note); if (n) assert.equal(l.amount, rate * (n === 'turtle' ? 12 : 7), l.id); } });
test('blocked browser storage: the game still loads and keeps the player in memory', () => {
  const was = Object.getOwnPropertyDescriptor(globalThis, 'localStorage'), p = { ...newPlayer(), money: 40 }; Object.defineProperty(globalThis, 'localStorage', { configurable: true, get() { throw new Error('blocked'); } });
  try { erase(); assert.deepEqual(load(), newPlayer()); assert.equal(save(p), false); assert.deepEqual(load(), p); assert.deepEqual(erase(), newPlayer()); } finally { if (was) Object.defineProperty(globalThis, 'localStorage', was); else delete globalThis.localStorage; }
});
test('the mecha needs both the Buster Sword and the rocket launcher', () => { const no = o => canBuy({ ...rich(), owned: { ...five(), ...o } }, 'mecha'); assert.deepEqual(no({ buster: 1 }).needs, ['rocket']); assert.deepEqual(no({ rocket: 1 }).needs, ['buster']); assert.ok(no({ buster: 1, rocket: 1 }).ok); });
