import test from 'node:test'; import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process'; import { mkdtempSync, rmSync, symlinkSync } from 'node:fs'; import { tmpdir } from 'node:os'; import { join } from 'node:path'; import { fileURLToPath } from 'node:url';
import { arm, career, outfit, path, PLANS, shop } from '../tools/career.mjs'; import { BOTS, play, playLevel, SKILL } from '../tools/bots.mjs'; import { ATTACKS, ITEM, ITEMS } from '../js/catalog.js'; import { newPlayer, startLevel } from '../js/player.js'; import { levelCfg } from '../js/levels.js'; import { CFG, rng, Sim } from '../js/sim.js';
const price = (id, n) => ITEM[id].price.slice(0, n).reduce((x, y) => x + y, 0), spent = p => Object.entries(p.owned).reduce((a, [id, n]) => a + price(id, n), 0);
// A level with made-up weapons or dials, so these tests don't depend on real balance. `log` lists what the bot used.
const FAKE = { rocket: { range: 9, wait: 3, dmg: 9 }, gun: { range: 9, wait: .4, dmg: 1 }, paintgun: { range: 7, wait: .4, slow: [.4, 3], light: true }, airhorn: { range: 4, wait: 6, stun: 2.5 }, broom: { range: 2.15, wait: .3, dmg: 1 }, shovel: { range: 9, wait: .3, dmg: 1 } };
function fake(ids, dials, level, seed) {
  const s = new Sim(seed, levelCfg(level), { weapons: ids.map(id => ({ id, level: 1 })), powers: {}, demons: [] }, level), A = s.arms, P = s.powers, log = [];
  A.list = ids.map(id => ({ id, level: 1, cool: 0, wait: FAKE[id].wait, range: FAKE[id].range, area: 0 })); A.i = 0; A.pick = i => { A.i = i; log.push({ id: 'swap', t: s.t }); };
  A.step = dt => { for (const w of A.list) w.cool = Math.max(0, w.cool - dt); };
  A.use = (dt, inp) => { // hits the nearest in reach
    const w = A.now, p = s.ranger, go = inp.press || inp.down; inp.press = false; if (!go || w.cool > 0) return true; const far = f => Math.hypot(f.x - p.x, f.z - p.z);
    const f = s.foes.filter(f => !f.safe && !f.dead && f.y < 4.6 && far(f) < w.range).sort((a, b) => far(a) - far(b))[0]; w.cool = w.wait; log.push({ id: w.id, t: s.t, f, held: !!(f?.slowT > 0 || f?.stunT > 0) }); if (f) s.hit(f, { ...FAKE[w.id], x: p.x, z: p.z, src: w.id }); return true;
  };
  P.dials = Object.fromEntries(dials.map(k => [k, { cool: 0, wait: 30, on: 0 }])); P.move = P.use = () => false;
  P.step = (dt, inp) => { for (const k of dials) { const d = P.dials[k]; d.cool = Math.max(0, d.cool - dt); if (inp[k]) { inp[k] = false; assert.equal(d.cool, 0, `${k} pressed while reloading`); d.cool = d.wait; log.push({ id: k, t: s.t, n: s.foes.filter(f => !f.safe).length + s.ev.filter(e => e.k === 'defeat').length }); } } };
  return { s, log };
}
const go = (ids, dials, level, skill, seeds = 5) => { let saved = 0; const log = []; for (let i = 1; i <= seeds; i++) { const g = fake(ids, dials, level, i); play(i, SKILL[skill], null, g.s); saved += g.s.saved / seeds; log.push(g.log); } return { saved, log, n: id => log.flat().filter(e => e.id === id).length }; };

test('a simulated career is repeatable, its money adds up and passed levels move on', () => {
  for (const plan of ['cheapest', 'random']) {
    const a = career(3, 'average', plan, 4), b = career(3, 'average', plan, 4); assert.deepEqual(a, b);
    assert.equal(a.log.reduce((q, r) => q + r.pay, 0), spent(a.player) + a.player.money); assert.ok(a.player.money >= 0);
    let level = 1; for (const r of a.log) { assert.equal(r.level, level); if (r.passed) level++; } assert.equal(a.player.level, level); assert.ok(level > 1);
  }
});
test('a random shopper buys by its seed', () => {
  const bag = n => JSON.stringify(shop({ ...newPlayer(), money: 3000 }, 'random', rng(n)).owned); assert.equal(bag(1), bag(1)); assert.ok(new Set([1, 2, 3, 4, 5, 6].map(bag)).size > 3);
});
test('every shopping plan buys each rank it lists and nothing else, with its exact price in hand', () => {
  for (const [k, plan] of Object.entries(PLANS)) {
    if (!plan) continue; const want = { broom: 1 }; for (const id of [...ATTACKS, ...plan]) want[id] = (want[id] || 0) + 1;
    const p = shop({ ...newPlayer(), money: spent({ owned: want }) }, k); assert.deepEqual(p.owned, want, k); assert.equal(p.money, 0, k);
    const rich = shop({ ...newPlayer(), money: 1e6 }, k); if (k === 'attacks') assert.deepEqual(rich.owned, want); else assert.equal(new Set(rich.slots.filter(Boolean)).size, 3);
  }
  for (const id of path('mecha')) assert.ok(ITEM[id]);
});
test('every shopper buys the five attacks before anything else, and the career says when', () => {
  const five = ATTACKS.reduce((a, id) => a + price(id, 1), 0);
  for (const k of [...Object.keys(PLANS), 'random'].filter(k => k !== 'none')) {
    for (let n = 1; n <= ATTACKS.length; n++) { const L = ATTACKS.slice(0, n), p = shop({ ...newPlayer(), money: L.reduce((a, id) => a + price(id, 1), 0) }, k, rng(1)); assert.deepEqual(Object.keys(p.owned), ['broom', ...L], k); assert.equal(p.money, 0); }
    assert.deepEqual(Object.keys(shop({ ...newPlayer(), money: five - 1 }, k, rng(1)).owned), ['broom', ...ATTACKS.slice(0, -1)], k);
  }
  const c = career(2, 'average', 'mecha', 5), at = c.log.findIndex(e => e.owned >= ATTACKS.length) + 1; assert.ok(at > 0); assert.equal(c.attacks, at); assert.ok(c.weapon >= c.attacks); const before = career(2, 'average', 'mecha', c.weapon - 1); assert.equal(before.weapon, null); assert.ok(career(2, 'average', 'mecha', c.weapon).player.owned.shovel);
  assert.ok(c.log.every(e => e.heavy >= 0 && e.heavy <= e.pay)); assert.ok(c.log.some(e => e.heavy > 0)); const none = career(2, 'average', 'none', 3); assert.deepEqual([none.attacks, none.weapon], [null, null]);
});
// What a bot did with the first n attacks: how often each move started and how many hits it landed. asked: buttons for moves it doesn't own.
function moves(B, n, level = 5, seeds = 6) {
  const c = { first: 0, third: 0, dash: 0, jump: 0, dashattack: 0, jumpattack: 0, cancel: 0, thirdHits: 0, dashHits: 0, jumpHits: 0, asked: 0, saved: 0 };
  for (let i = 1; i <= seeds; i++) {
    const s = startLevel(outfit(ATTACKS.slice(0, n), level), i), step = s.step.bind(s); s.step = (dt, inp) => {
      const was = s.ranger.act; for (const k of ['dash', 'jump']) if (inp[k] && !s.powers.dials[k]) c.asked++; step(dt, inp); const a = s.ranger.act;
      for (const e of s.ev) { if (e.k in c && e.k !== 'saved') c[e.k]++; if (e.k === 'swing' && !e.combo) c.first++; if (e.k === 'swing' && e.combo === 2) c.third++; if (e.k === 'dash' && was) c.cancel++; if (e.k === 'hit') { if (e.src === 'slam') c.jumpHits++; else if (e.heavy && a?.combo === 2) c.thirdHits++; else if (a?.k === 'dash') c.dashHits++; } }
    }; play(i, B, null, s); c.saved += s.saved / seeds;
  } return c;
}
const five = ATTACKS.length, but = (B, o) => ({ ...B, moves: { ...B.moves, ...o } });
test('bots land third hits, dash attacks and jump attacks once owned, each as well as its skill', () => {
  const { new: N, average: A, expert: E } = Object.fromEntries(Object.entries(SKILL).map(([k, B]) => [k, moves(B, five)])), all = JSON.stringify({ N, A, E });
  for (const c of [A, E]) for (const k of ['thirdHits', 'dashHits', 'jumpHits']) assert.ok(c[k] >= 20, `${k} ${all}`); // of 6 rounds
  for (const k of ['thirdHits', 'dashHits', 'jumpHits']) assert.ok(N[k] >= 2 && N[k] < A[k] * (k === 'thirdHits' ? 1 : .7), `new ${k} ${all}`);
  assert.ok(N.third / N.first < A.third / A.first * .7, 'a new player loses the combo more ' + all); assert.ok(A.saved > moves(SKILL.average, 0).saved + 1);
  for (const [k, B] of Object.entries(SKILL)) { const { cancel } = moves(B, five, 7, 3); assert.ok(k === 'expert' ? cancel > 10 : cancel === 0, `${k} dashed out of ${cancel} swings`); } // enemies that take more than one hit
});
test('the count of attack moves drops to nothing for a bot that forgets them', () => {
  const B = SKILL.average, still = moves(but(B, { follow: 0 }), five), slow = moves(but(B, { drop: 1 }), 1), none = moves({ ...B, moves: { ...B.moves, dash: 0, jump: 0 } }, five);
  assert.ok(still.dash > 20 && still.jump > 20); assert.deepEqual([still.dashHits, still.jumpHits], [0, 0]); assert.deepEqual([none.dash, none.jump, none.dashHits, none.jumpHits], [0, 0, 0, 0]); const right = moves(B, 1); assert.ok(slow.thirdHits < right.thirdHits * .2, `${slow.thirdHits} ${right.thirdHits}`);
});
test('someone alone just past a dash is reached by jump, nearer by dash', () => {
  const first = d => { const s = new Sim(1, { first: 1e9 }, { weapons: [{ id: 'broom', level: 1 }], powers: { combo: 1, dash: 1, jump: 1, dashattack: 1, slam: 1 }, demons: [] }), p = s.ranger; for (const t of s.turtles) t.wait = 5; p.z = 0; s.foes.push({ id: 0, kind: 'teen', look: 0, slot: 0, x: p.x + d, y: 0, z: 0, vx: 0, vz: 0, yaw: 0, t: 0, state: 'block', hp: 9, target: null, held: null, flash: 0, dist: 0 }); s.do_teen = () => {}; let k = null; const step = s.step.bind(s); s.step = (dt, inp) => { if (inp.dash || inp.jump) { k = inp.dash ? 'dash' : 'jump'; s.done = true; } step(dt, inp); }; play(1, { ...SKILL.expert, react: 0, wobble: 0 }, null, s); return k; };
  assert.equal(first(6.2), 'jump'); assert.equal(first(4.8), 'dash');
});
test('a new player leaves the handgun on its hook while there is anything else', () => {
  const r = go(['broom', 'gun'], [], 3, 'new'); assert.equal(r.n('gun'), 0); assert.ok(r.n('broom') > 20); assert.ok(go(['gun'], [], 3, 'new').n('gun') > 20); assert.ok(go(['broom', 'gun'], [], 3, 'average').n('gun') > 20);
});
test('bots never use an attack they do not own', () => {
  const at = { combo: ['third', 'thirdHits'], dash: ['dash'], jump: ['jump'], dashattack: ['dashattack', 'dashHits'], slam: ['jumpattack', 'jumpHits'] }; assert.deepEqual(Object.keys(at), ATTACKS);
  for (const [k, B] of Object.entries(SKILL)) for (let n = 0; n <= five; n++) { const c = moves(B, n, 5, 3); assert.equal(c.asked, 0); ATTACKS.forEach((id, i) => { for (const m of at[id]) if (i >= n) assert.equal(c[m], 0, `${k} ${m} with ${n}`); else if (k !== 'new') assert.ok(c[m] > 0, `${k} ${m} with ${n}`); }); }
});
test('the best weapons go in the slots, by rank owned and not by price paid', () => {
  const owned = { broom: 1, shovel: 1, hammer: 1, ninja: 1, buster: 1, paintgun: 1, gun: 1, airhorn: 1 }, slots = o => arm({ ...newPlayer(), owned: { ...owned, ...o } }).slots;
  assert.deepEqual(slots({}), ['buster', 'ninja', 'hammer']); assert.deepEqual(slots({ gun: 2, shovel: 3, airhorn: 3 }), ['buster', 'ninja', 'hammer']);
  assert.deepEqual(slots({ hammer: 0, gun: 2 }), ['buster', 'ninja', 'gun']); assert.deepEqual(slots({ hammer: 0, shovel: 3 }), ['buster', 'ninja', 'shovel']);
});
test('while the rocket reloads, the bot closes in and uses the broom', () => {
  const both = go(['rocket', 'broom'], [], 5, 'average'), one = go(['broom'], [], 5, 'average');
  assert.ok(both.n('rocket') > 30 && both.n('broom') > 30, `rocket ${both.n('rocket')} broom ${both.n('broom')}`); assert.ok(both.saved >= one.saved, `${both.saved} against ${one.saved} with the broom alone`);
});
test('the bot keeps the better weapon in hand between quick shots', () => {
  const r = go(['broom', 'gun'], [], 3, 'average'); assert.ok(r.n('gun') > 50); assert.equal(r.n('broom'), 0); assert.equal(r.n('swap'), 5); // once a round
  assert.equal(go(['gun', 'shovel'], [], 3, 'average').n('shovel'), 0);
});
test('a paint gun or air horn is used once on each enemy, then something that hurts', () => {
  for (const id of ['paintgun', 'airhorn']) {
    const r = go([id, 'broom'], [], 3, 'average'), soft = r.log.map(L => L.filter(e => e.id === id && e.f)); assert.ok(r.n(id) > 10 && r.n('broom') > r.n(id), `${id} ${r.n(id)} broom ${r.n('broom')}`); assert.ok(r.saved > 9, `${id} saved ${r.saved}`);
    assert.ok(soft.flat().filter(e => e.held).length <= soft.flat().length * .1, `${id} on enemies already held`);
    for (const L of soft) assert.ok(L.length <= new Set(L.map(e => e.f)).size * 1.2 + 1, `${id} again and again: ${L.length} on ${new Set(L.map(e => e.f)).size}`);
    // everyone looks slowed, or stunned, to the bot: never used
    for (const k of ['slowT', 'stunT']) { const { s, log } = fake([id, 'broom'], [], 3, 1), step = s.step.bind(s), mark = v => s.foes.forEach(f => { f[k] = v; }); s.step = (dt, inp) => { mark(0); step(dt, inp); mark(1); }; play(1, SKILL.average, null, s); assert.ok(log.some(e => e.id === 'broom')); assert.ok(!log.some(e => e.id === id), `${id} with ${k}`); }
  }
});
test('paint is only for a thief out of reach, never instead of a hit', () => {
  assert.equal(go(['gun', 'paintgun'], [], 5, 'average').n('paintgun'), 0); // the fake gun reaches further
  const { s, log } = fake(['paintgun', 'broom'], [], 5, 1), use = s.arms.use; let bad = 0; s.arms.use = (dt, inp) => { const n = log.length; use(dt, inp); const e = log[n]; if (e?.id === 'paintgun' && e.f && Math.hypot(e.f.x - s.ranger.x, e.f.z - s.ranger.z) < 2) bad++; return true; };
  play(1, SKILL.average, null, s); const n = log.filter(e => e.id === 'paintgun').length; assert.ok(n > 1, `${n} bursts`); assert.ok(bad <= n * .4, `${bad} of ${n} next to someone`);
});
test('with nothing else in hand, the bot goes on using a paint gun or an air horn', () => {
  for (const id of ['paintgun', 'airhorn']) { const g = fake([id], [], 1, 1); play(1, SKILL.average, null, g.s); assert.ok(g.log.length > new Set(g.log.map(e => e.f)).size * 1.3, `${id} ${g.log.length}`); }
});
test('abilities are used on every kind of level, the big two on a crowd and never together', () => {
  const all = ['dash', 'jump', 'god', 'mecha'];
  for (const [level, crowd] of [[1, 1], [2, 2], [5, 3]]) {
    const r = go(['broom'], all, level, 'average', 4); for (const k of all) assert.ok(r.n(k) >= 3, `${k} on level ${level}: ${r.n(k)}`);
    for (const L of r.log) { const big = L.filter(e => e.id === 'god' || e.id === 'mecha'); big.forEach((e, i) => { assert.ok(e.n >= crowd, `${e.id} on ${e.n} at level ${level}`); if (i) assert.ok(e.t - big[i - 1].t > 5, 'one right after the other'); }); }
  }
});
test('an average player with three weapons finishes level 1 easily', () => {
  const r = playLevel(outfit(['shovel', 'gun', 'airhorn'], 1), 2, SKILL.average); assert.equal(r.turtles, 12); assert.ok(r.saved >= 11);
});
// Balance, with wide margins. Measured: paint +.4 on levels 4 and 5, on level 7 an AK standing 2 (in the middle 12: a good spot is allowed to work, until level 8 or so) against 11.6 walking, everything owned 7 and idle 6 on level 20.
const saved = (p, bot, n) => { let a = 0; for (let i = 1; i <= n; i++) a += bot(p, i) / n; return a; }, average = (p, i) => playLevel(p, i, SKILL.average).saved;
test('carrying a paint gun does not hurt an average player', () => {
  const none = saved(outfit([], 5), average, 12), paint = saved(outfit(['paintgun'], 5), average, 12); assert.ok(paint > none - 1, `${paint} against ${none}`);
});
// aims like an average player, at the closest thief or else whoever is closest, and never walks
const still = (p, seed) => {
  const s = startLevel(p, seed), r = s.ranger, inp = { mx: 0, mz: 0, ax: 0, az: 0, down: false }, far = f => Math.hypot(f.x - r.x, f.z - r.z) - (f.held ? 99 : 0); const B = SKILL.average; let f = null, wait = 0;
  while (!s.done && s.t < 400) { if (!f || f.safe || f.dead) { f = null; const L = s.foes.filter(f => !f.safe).sort((a, b) => far(a) - far(b)); if (L[0] && (wait += 1 / 60) > B.react) { f = L[0]; wait = 0; } } inp.down = !!f; if (f) { inp.ax = f.x + Math.sin(s.t * 3) * B.wobble; inp.az = f.z + Math.cos(s.t * 2.3) * B.wobble; } s.step(1 / 60, inp); s.ev.length = 0; } return s.saved;
};
test('an AK does not win from where the level starts, walking with it does, and it beats the handgun', () => {
  const ak = outfit(['gun'], 7), hand = outfit(['gun'], 7, 1), start = saved(ak, still, 5), walk = saved(ak, average, 5), one = saved(hand, average, 5);
  assert.ok(start < 4, `from the start ${start}`); assert.ok(walk > 10, `walking ${walk}`); assert.ok(walk > one + 2, `handgun ${one}`);
});
test('levels keep getting harder after the last row, up to a limit', () => {
  for (let n = 9; n < 60; n++) { const a = levelCfg(n), b = levelCfg(n + 1); assert.ok(b.active >= a.active && b.active <= 14 && b.clock <= a.clock && b.clock >= .35 && b.gull.hold <= a.gull.hold && b.raccoon.run >= a.raccoon.run && b.teen.hp > a.teen.hp, `level ${n + 1}`); }
  assert.ok(levelCfg(20).active > 12 && levelCfg(20).clock < .6); assert.equal(levelCfg(10).raccoon.run, CFG.raccoon.run);
});
test('no level is easier than the one before', () => {
  for (let n = 2; n < 30; n++) { const a = levelCfg(n), b = levelCfg(n + 1), up = (x, y) => assert.ok(y >= x, `level ${n + 1}: ${x} to ${y}`); up(a.active, b.active); up(-a.clock, -b.clock); up(a.pay.scale, b.pay.scale); for (const k of ['gull', 'raccoon', 'teen']) up(a[k].hp, b[k].hp); }
});
test('level 20 tests a player who owns everything', () => {
  const all = ITEMS.filter(i => i.slot === 'auto').map(i => i.id), best = outfit([...all, 'buster', 'rocket', 'gun'], 20), at = (l, n) => saved({ ...best, level: l }, average, n), late = at(20, 10), early = at(10, 2);
  assert.ok(early > 10.5, `level 10: ${early}`); assert.ok(late > 4.5 && late < 9.8, `level 20: ${late}`);
});
test('career.mjs runs through a link', () => {
  const dir = mkdtempSync(join(tmpdir(), 'party-')), at = join(dir, 'go.mjs');
  try { symlinkSync(fileURLToPath(new URL('../tools/career.mjs', import.meta.url)), at); assert.match(execFileSync(process.execPath, [at, '1', '1', 'none'], { encoding: 'utf8' }), /^1 players each, 1 rounds[^]*expert/); } finally { rmSync(dir, { recursive: true }); }
});
// the bots as they were before weapons and upgrades, so level 1 can still be measured against old numbers
const OLD = { idle: { act: false }, weak: { act: true, react: 1.6, wobble: 1.3, heavy: 0, cool: .7 }, average: { act: true, react: .7, wobble: .6, heavy: .35, cool: .35 }, strong: { act: true, react: .25, wobble: .15, heavy: .8, cool: .15 } };
function first(seed, B) {
  const threat = f => f.state === 'hold' || f.state === 'away' || (f.kind === 'teen' && f.state === 'block'), s = new Sim(seed), inp = { mx: 0, mz: 0, ax: 0, az: 0, down: false }; let focus = null, wait = 0, press = 0, cool = 0; const log = { grabs: 0, idle: 0, busy: 0 };
  while (!s.done && s.t < 400) {
    const p = s.ranger, dt = 1 / 60; inp.mx = inp.mz = 0;
    if (B.act) {
      if (!focus || !threat(focus) || focus.dead) { focus = null; const L = s.foes.filter(threat); if (L.length) { wait += dt; if (wait > B.react) { L.sort((a, b) => (b.held ? b.held.danger : .2) * 4 - (a.held ? a.held.danger : .2) * 4 + Math.hypot(a.x - p.x, a.z - p.z) * .4 - Math.hypot(b.x - p.x, b.z - p.z) * .4); focus = L[0]; wait = 0; } } else wait = 0; }
      if (focus) { const dx = focus.x - p.x, dz = focus.z - p.z, d = Math.hypot(dx, dz); inp.ax = focus.x + Math.sin(s.t * 3) * B.wobble; inp.az = focus.z + Math.cos(s.t * 2.3) * B.wobble; if (d > 1.5) { inp.mx = dx / d; inp.mz = dz / d; } cool -= dt; if (d < 2.1 && press <= 0 && cool <= 0) press = B.heavy > ((seed * 7 + Math.floor(s.t)) % 10) / 10 ? .5 : .08; if (press > 0) { press -= dt; inp.down = true; if (press <= 0) { inp.down = false; cool = B.cool; } } else inp.down = false; }
      else { press = 0; inp.down = false; const L = s.turtles.filter(t => t.state === 'crawl' || t.state === 'block'); if (L.length) { const cx = L.reduce((a, t) => a + t.x, 0) / L.length, d = Math.hypot(cx - p.x, p.z); inp.ax = cx + 2; inp.az = 0; if (d > 1.5) { inp.mx = (cx - p.x) / d; inp.mz = -p.z / d; } } }
    }
    s.foes.some(threat) ? log.busy += dt : log.idle += dt; s.step(dt, inp); for (const e of s.ev) if (e.k === 'grab') log.grabs++; s.ev.length = 0;
  }
  return { saved: s.saved, t: s.t, pay: s.pay().total, ...log };
}
for (const [name, B] of Object.entries(OLD)) test(`the old ${name} bot plays level 1 exactly as it always has`, () => { for (let i = 1; i <= 25; i++) assert.deepEqual(play(i, BOTS[name]), first(i, B), `seed ${i}`); });
