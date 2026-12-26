import test from 'node:test'; import assert from 'node:assert/strict';
import { stepShots } from '../js/shots.js';
import { ATTACKS, ITEMS, ITEM, SLOTS, BRANCHES, maxLevel, textFor } from '../js/catalog.js';
import { newPlayer, isOpen, canBuy, buy, equip, loadout, startLevel, finishLevel, clean, load, save, erase } from '../js/player.js';
import { MODEL, heldModel } from '../js/slots.js';
import { play, playLevel, BOTS, SKILL } from '../tools/bots.mjs';
import { Sim, CFG } from '../js/sim.js';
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
test('a save from before Attacks that lacks some starts at level 6 or lower, once', () => {
  const m = new Map(), s = { getItem: k => m.get(k) ?? null, setItem: (k, v) => m.set(k, v) }, put = o => m.set('turtle-party.player', JSON.stringify({ v: 1, money: 10, rounds: 9, slots: ['broom', null, null], picks: {}, ...o })), at = (level, owned, o) => { put({ level, owned: { broom: 1, ...owned }, ...o }); return load(s).level; };
  for (const o of [{ shovel: 3 }, { paintgun: 1, gun: 2 }, { faster: 1 }, { dash: 1 }, { run: 2 }, { combo: 1, buster: 1 }]) { assert.equal(at(15, o), 6, JSON.stringify(o)); assert.equal(at(4, o), 4); } assert.equal(at(15, { shovel: 1, slam: 1 }), 15, 'has every attack');
  // a level won afterwards stays, saved and loaded again and again
  at(15, { shovel: 3 }); let p = load(s); for (const level of [7, 8]) { p = finishLevel(p, { round: p.rounds, level: p.level, passed: true, pay: { total: 5 } }); save(p, s); p = load(s); assert.equal(p.level, level); assert.deepEqual(clean(clean(p)), p); }
  // nobody who only ever played with Attacks is moved, with or without rev
  for (const o of [{}, { combo: 1 }, { combo: 1, dash: 1, jump: 1 }]) assert.equal(at(9, o), 9); assert.equal(at(9, { ...five(), shovel: 1 }), 9); save({ ...newPlayer(), level: 9, owned: { broom: 1, combo: 1 } }, s); assert.equal(load(s).level, 9); assert.equal(newPlayer().v, 1);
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
const STILL = { mx: 0, mz: 0, ax: 0, az: 0 }, onSand = s => s.turtles.filter(t => ['crawl', 'block', 'dizzy'].includes(t.state)), wide = L => Math.max(...L.map(t => t.z)) - Math.min(...L.map(t => t.z));
const tight = L => { let m = 99; for (const a of L) for (const b of L) if (a !== b) m = Math.min(m, Math.hypot(a.x - b.x, a.z - b.z)); return m; };
// level 1's turtles and those of every later level, with nobody around
const LINES = [{}, { clock: 2 }], line = (seed, cfg) => new Sim(seed, { ...cfg, first: 1e9, teen: { ...CFG.teen, bored: 1e9 } }), go = (s, sec, each) => { for (let i = 0; i < sec * 60 && !s.done; i++) { s.step(1 / 60, { ...STILL }); each?.(s.ev.splice(0)); s.ev.length = 0; } };
test('turtles cross as one narrow line, evenly spaced, in order, never on top of each other', () => {
  for (const cfg of LINES) for (const seed of [1, 2, 3, 4, 5, 6]) {
    const s = line(seed, cfg), out = [], sea = []; let widest = 0, close = 99;
    go(s, 200, ev => { for (const e of ev) { if (e.k === 'hatch') out.push(s.t); if (e.k === 'saved') sea.push(s.t); } const L = onSand(s); close = Math.min(close, tight(L)); widest = Math.max(widest, wide([...L.filter(t => t.x > -10), { z: L.find(t => t.x > -10)?.z ?? 0 }])); });
    assert.equal(s.saved, 12); for (let i = 1; i < 12; i++) assert.ok(Math.abs(out[i] - out[i - 1] - s.C.apart) < .05); assert.ok(close > .7, `${close} m apart`); assert.ok(widest < 1.6, `${widest} m wide`);
    // in metres, as level 1 is slower
    sea.forEach((t, i) => { if (i) assert.ok(Math.abs(t - sea[i - 1] - s.C.apart) * s.C.crawl < .42, `${t - sea[i - 1]} s between two at the sea`); });
  }
});
test('turtles queue behind a teen, one after another, and walk on as one line when the teen goes', () => {
  for (const cfg of LINES) for (const seed of [1, 2, 3, 4]) {
    const s = line(seed, cfg); go(s, 20); const front = s.turtles[0], f = { id: 0, kind: 'teen', look: 0, slot: 0, x: front.x + 1.3, y: 0, z: front.z, vx: 0, vz: 0, yaw: 0, t: 0, state: 'walk', hp: 9, target: front, held: null, flash: 0, dist: 0 }; s.foes.push(f); let close = 99;
    go(s, 9, () => { close = Math.min(close, tight(onSand(s))); }); const Q = onSand(s).slice(0, 5), stood = Q.map(t => t.x); assert.equal(front.state, 'block');
    for (let i = 1; i < 5; i++) { const d = Math.hypot(Q[i].x - Q[i - 1].x, Q[i].z - Q[i - 1].z); assert.ok(d > .75 && d < 1.05, `${d} m behind the next`); assert.ok(Q[i - 1].x - Q[i].x > .6, 'behind, not beside'); }
    go(s, 1, () => { close = Math.min(close, tight(onSand(s))); }); Q.forEach((t, i) => assert.ok(Math.abs(t.x - stood[i]) < .05, 'stands still'));
    f.shown = 1e9; go(s, 7, () => { close = Math.min(close, tight(onSand(s))); }); Q.forEach((t, i) => assert.ok(t.x - stood[i] > 1, `turtle ${i} walks on`)); const L = onSand(s).filter(t => t.x > -10); assert.ok(wide(L) < 1.6, `${wide(L)} m wide`); for (let i = 1; i < 5; i++) assert.ok(Q[i - 1].x - Q[i].x < 2, 'no hole in the line');
    assert.ok(close > .7, `${close} m apart`); go(s, 200); assert.equal(s.saved, 12);
  }
});
test('a dropped turtle walks back to the others, and nobody waits for one that was taken', () => {
  for (const cfg of LINES) for (const state of ['held', 'lost']) { const s = line(1, cfg); go(s, 14); const [, t, b] = s.turtles, x = b.x; t.state = state; go(s, 4); assert.ok(b.x > x + 1, `walks past one that is ${state}`); }
  for (const cfg of LINES) for (const seed of [1, 2, 3, 4]) for (const side of [-3, 3]) {
    const s = line(seed, cfg); go(s, 14); const [, t, b] = s.turtles, x = b.x; Object.assign(t, { state: 'held', y: 1.2, z: t.z + side }); go(s, 3); assert.ok(b.x > x + .6, 'the next one walks on');
    Object.assign(t, { state: 'fall', vy: 1.2, t: 0 }); let close = 99, turnMost = 0, yaw = t.yaw; go(s, 1.2); yaw = t.yaw; const from = t.x; go(s, 7.5 / s.C.crawl / CFG.hurry, () => { if (t.state !== 'crawl') return; close = Math.min(close, tight(onSand(s))); turnMost = Math.max(turnMost, Math.abs(t.yaw - yaw)); yaw = t.yaw; });
    const near = Math.min(...onSand(s).filter(o => o !== t).map(o => Math.abs(o.z - t.z))); assert.ok(near < .8, `${near} m beside the line after ${t.x - from} m`); assert.ok(turnMost < .05); assert.ok(close > .6, `${close} m apart`); go(s, 200); assert.equal(s.saved, 12);
  }
});
test('a turtle dropped into a queue makes room for itself, and every level ends', () => {
  const s = line(1, { clock: 2 }); go(s, 20); const [a, , c, d] = s.turtles; s.foes.push({ id: 0, kind: 'teen', look: 0, slot: 0, x: a.x + 1.3, y: 0, z: a.z, vx: 0, vz: 0, yaw: 0, t: 0, state: 'walk', hp: 9, target: a, held: null, flash: 0, dist: 0 }); go(s, 9); Object.assign(d, { x: c.x, z: c.z + .1, y: 0, state: 'dizzy', t: 0 }); go(s, 6); assert.ok(tight(onSand(s)) > .65, `${tight(onSand(s))} m apart`);
  for (const level of [1, 2, 3, 5, 8, 12, 20]) for (const seed of [1, 2, 3]) for (const bot of ['idle', 'average']) { const s = startLevel({ ...newPlayer(), level }, seed), r = play(seed, BOTS[bot], null, s); assert.ok(s.done && r.t < 390, `level ${level} ${bot} ${r.t} s`); }
});
test('level 1 needs a player: doing nothing usually fails, a new player always passes', () => {
  const n = 60, at = bot => Array.from({ length: n }, (_, i) => play(i + 1, bot).saved), none = at(BOTS.idle).filter(v => v >= CFG.pass).length, some = at(SKILL.new); assert.ok(none <= n * .03, `${none} of ${n} passed`);
  assert.ok(Math.min(...some) >= CFG.pass); assert.ok(some.reduce((a, b) => a + b) / n > 10); const s = startLevel(newPlayer(), 1); let most = 0; go(s, 300, () => { most = Math.max(most, s.foes.filter(f => !f.safe).length); }); assert.equal(most, 1, 'one threat at a time');
});
test('level 1 cannot be won by standing at the nest and clicking', () => {
  let won = 0; const n = 100; for (let seed = 1; seed <= n; seed++) { const s = startLevel(newPlayer(), seed), p = s.ranger, inp = { ...STILL }; let click = 0, aim = null, late = 0; // at the nearest visitor, a second after it comes
    while (!s.done) { const L = s.foes.filter(f => !f.safe); if (!L.includes(aim)) { aim = null; if (L.length && (late += 1 / 60) > 1) { aim = L[0]; late = 0; } } const dx = -15 - p.x, dz = -p.z, go = s.t < 6 && Math.hypot(dx, dz) > .3; inp.mx = go ? dx : 0; inp.mz = go ? dz : 0; inp.ax = aim ? aim.x : p.x + 2; inp.az = aim ? aim.z : p.z; if ((click -= 1 / 60) <= 0) { inp.press = true; click = .35; } s.step(1 / 60, inp); s.ev.length = 0; } won += s.saved >= CFG.pass; }
  assert.ok(won < n / 2, `${won} of ${n} passed`); for (const cfg of LINES) { const { C } = line(1, cfg), m = C.apart * C.crawl; assert.ok(m >= C.path.space + .15 - 1e-9 && m < 1.1, `${m} m apart`); } // closer than space + .15 they hold each other up
});
test('level 1 with a broom is easy for a weak player', () => {
  const R = Array.from({ length: 20 }, (_, i) => play(i + 1, BOTS.weak)); const av = k => R.reduce((a, r) => a + r[k], 0) / 20; assert.ok(av('saved') > 11, `saved ${av('saved')}`); assert.ok(av('pay') > 350 && av('pay') < 500, `paid ${av('pay')}`);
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
