import test from 'node:test'; import assert from 'node:assert/strict';
import { Sim, CFG } from '../js/sim.js'; import { POWERS } from '../js/powers.js'; import { WEAPONS } from '../js/weapons.js'; import { newPlayer, startLevel } from '../js/player.js';
import { playLevel, BOTS } from '../tools/bots.mjs'; import { playPowers } from '../tools/powers.mjs';
const DT = 1 / 60, H = Math.hypot, near = (a, b, e, m) => assert.ok(Math.abs(a - b) <= e, `${m || ''} ${a} is not ${b}`);
const input = o => ({ mx: 0, mz: 0, ax: -5, az: 0, down: false, ...o });
// a level where nobody visits, so each test places its own enemies
const make = (powers = {}, demons = [], cfg = {}) => new Sim(3, { first: 1e9, crawl: CFG.crawl, ...cfg }, { weapons: [{ id: 'broom', level: 1 }], powers, demons });
const foe = (s, kind, x, z, o = {}) => { const f = { id: s.n++, kind, look: 0, slot: 0, x, y: 0, z, vx: 0, vz: 0, yaw: 0, t: 0, state: 'in', hp: 9, target: null, held: null, flash: 0, dist: 0, ...o }; s.foes.push(f); return f; };
const run = (s, sec, inp = input(), each) => { const ev = []; for (let i = 0; i < Math.round(sec / DT); i++) { s.step(DT, inp); ev.push(...s.ev); s.ev.length = 0; each?.(s); } return ev; };
const kinds = ev => ev.map(e => e.k), still = s => { for (const t of s.turtles) t.wait = 1e9; return s; };
const walker = (s, x = -8, z = 0) => { still(s); const t = s.turtles[0]; Object.assign(t, { state: 'crawl', x, z, lane: z }); return t; };
const thief = (s, kind, t, o) => { const f = foe(s, kind, t.x, t.z, o); s.grab(f, t); return f; };

test('dash: goes far the way you move, or face, then rests', () => {
  const s = make({ dash: 1 }), p = s.ranger, x = p.x, inp = input({ dash: true, mx: 0, mz: -1 }), z = p.z; const ev = run(s, .25, inp); assert.ok(z - p.z > 3.5); near(p.x, x, .01); assert.deepEqual(kinds(ev), ['dash']); assert.equal(inp.dash, false); assert.equal(p.dashT, 0); assert.ok(s.powers.dials.dash.cool > .3);
  inp.mz = 0; inp.dash = true; assert.ok(!kinds(run(s, .2, inp)).includes('dash')); assert.equal(inp.dash, false); run(s, 2, inp); inp.dash = true; const x2 = p.x; run(s, .3, inp); assert.ok(p.x > x2 + 3, 'faces the sea');
});
test('jump: flies, lands within reach on a legal spot, a light hit, no swinging in the air', () => {
  const s = make({ jump: 1 }), p = s.ranger, f = foe(s, 'teen', p.x + 4.2, p.z, { state: 'walk', hp: 9 }), inp = input({ jump: true, ax: 9, az: p.z, down: true, press: true }), x = p.x; let top = 0, swung = false;
  const ev = run(s, .55, inp, () => { top = Math.max(top, p.y); if (p.air) swung ||= !!p.act || p.hold >= 0; }); near(p.x - x, 4.5, .4); assert.ok(top > 1.5); assert.equal(p.y, 0); assert.equal(p.air, null); assert.equal(swung, false); assert.equal(f.hp, 9 - POWERS.jump.dmg); assert.equal(f.state, 'flinch'); assert.deepEqual(kinds(ev).filter(k => k === 'jump' || k === 'land'), ['jump', 'land']); assert.equal(ev.find(e => e.k === 'hit').src, 'jump');
  const t = walker(s), g = thief(s, 'raccoon', t); s.powers.dials.jump.cool = 0; run(s, .55, input({ jump: true, ax: g.x, az: g.z })); assert.equal(g.held, null, 'a thief lets go');
  for (const [sx, sz, r] of s.C.solids) for (const d of [0, .1, -.4]) { const [a, b] = s.powers.stand(sx + d, sz + d); assert.ok(H(a - sx, b - sz) >= r + .29, `${sx} ${sz}`); assert.ok(a >= s.C.bounds.x0 && a <= s.C.bounds.x1 && Math.abs(b) <= 6.1); }
});
test('jump: the landing beats a weak enemy, pays nothing as a heavy hit, and hurts less than any jump attack', () => {
  const land = press => { const s = make({ jump: 1, ...(press && { slam: 1 }) }), p = s.ranger, L = [0, 1].map(i => foe(s, 'raccoon', p.x + 3, p.z + i * .4, { state: 'none', hp: 2 })), inp = input({ jump: true, ax: p.x + 3, az: p.z }), ev = run(s, .2, inp); inp.press = press; ev.push(...run(s, .5, inp)); return { s, L, hits: ev.filter(e => e.k === 'hit') }; };
  const a = land(false), b = land(true); assert.ok(a.L.every(f => f.safe)); assert.deepEqual(a.s.stats.by, { jump: 2 }); assert.ok(a.hits.length === 2 && a.hits.every(e => !e.heavy)); assert.equal(a.s.gone, 0); assert.equal(a.s.pay().private, 0); assert.equal(b.s.gone, 2); assert.ok(b.s.pay().private > 0);
  assert.ok(POWERS.jump.dmg > 0 && POWERS.jump.dmg < POWERS.slam.dmg); for (const L of Object.values(WEAPONS)) for (const w of L) if (w.dive) assert.ok(w.dive.dmg > POWERS.jump.dmg);
});
test('jump attack: a click in the air dives at the cursor, once, and does not swing after', () => {
  const s = make({ jump: 1, slam: 1 }), p = s.ranger, x = p.x, f = foe(s, 'teen', x + 3.5, p.z, { state: 'none', hp: 9 }), inp = input({ jump: true, ax: x + 4, az: p.z }); let ev = run(s, .2, inp); inp.press = inp.down = true; ev = ev.concat(run(s, .1, inp)); assert.ok(p.air.dive); inp.down = false; inp.press = true; ev = ev.concat(run(s, .7, inp));
  assert.equal(ev.filter(e => e.k === 'jumpattack').length, 1); assert.equal(f.hp, 9 - POWERS.slam.dmg); const hit = ev.find(e => e.k === 'hit'); assert.deepEqual([hit.src, hit.heavy], ['slam', true]); assert.equal(p.y, 0);
  const lone = make({ jump: 1, slam: 1 }), i2 = input({ jump: true }); ev = run(lone, .2, i2); i2.press = i2.down = true; ev = ev.concat(run(lone, .05, i2)); i2.down = false; ev = ev.concat(run(lone, 1, i2)); assert.ok(!kinds(ev).includes('swing'), 'one click is one attack');
  const big = new Sim(3, { first: 1e9 }, { weapons: [{ id: 'buster', level: 1 }], powers: { jump: 1, slam: 1 }, demons: [] }), g = foe(big, 'teen', big.ranger.x + 3, big.ranger.z, { state: 'none', hp: 50 }), i3 = input({ jump: true, ax: g.x, az: g.z }); run(big, .2, i3); i3.press = true; run(big, .4, i3); assert.equal(g.hp, 50 - 9, 'the weapon in hand sets the damage');
});
test('jump attack: knocks down a gull that flies too high for a swing', () => {
  const go = (P, press) => { const s = make(P), p = s.ranger, g = foe(s, 'gull', p.x + 1.5, p.z, { state: 'none', y: 3.8, hp: 9 }), inp = input({ jump: true, ax: p.x + 1.5, az: p.z }); run(s, .25, inp); inp.press = press; run(s, .1, inp); return g.hp; }; assert.equal(go({ jump: 1, slam: 1 }, true), 6); assert.equal(go({ jump: 1, slam: 1 }, false), 9); assert.equal(go({ jump: 1 }, true), 9);
});
test('a dash in a jump ends it: smooth in place and height, on any spot', () => {
  for (const dt of [1 / 60, 1 / 144]) for (const click of [0, 1]) for (const wait of [.05, .25, .45]) for (const [sx, sz] of [[-9, 0], ...make().C.solids]) {
    const s = make({ dash: 1, jump: 1, dashattack: 1, slam: 1, combo: 1 }), p = s.ranger, inp = input({ jump: true }), go = (sec, max) => { for (let i = Math.round(sec / dt); i > 0; i--) { const { x, z, y } = p; s.step(dt, inp); assert.ok(H(p.x - x, p.z - z) < max * dt + .02, `moved ${H(p.x - x, p.z - z)} at ${sx} ${sz}`); assert.ok(Math.abs(p.y - y) < 14 * dt); } };
    p.x = sx - 9 * wait > -19 ? sx - 9 * wait : -19; p.z = Math.max(-6, Math.min(6, sz)); inp.ax = p.x + 4.5; inp.az = p.z; go(wait, 60); assert.ok(p.air && p.y > .3); inp.dash = true; inp.mx = 1; inp.ax = 9; const x = p.x, y = p.y; go(dt, 31); assert.equal(p.air, null); assert.ok(p.dashT > 0 && p.y < y && p.y > 0); if (click) inp.press = true; go(.3, 31); assert.equal(p.y, 0); assert.ok(p.x > Math.min(x + 1.5, .9)); if (click) assert.equal(p.act?.k, 'dash'); inp.mx = 0; go(.6, 28); const [a, b] = s.powers.stand(p.x, p.z); near(H(a - p.x, b - p.z), 0, .01);
  }
});
test('a dash on the ground slides along solid things or stops: never across one, or further than its step', () => {
  const D = POWERS.dash, at = t => { const u = 1 - Math.max(0, t) / D.time; return D.dist * (1.5 * u - .5 * u * u); }, B = CFG.bounds, clearOf = (x, z) => Math.min(...CFG.solids.map(([a, b, r]) => H(x - a, z - b) - r - .3)), s = still(make({ dash: 1 })), p = s.ranger;
  for (const dt of [1 / 60, 1 / 30]) for (const [sx, sz, r] of CFG.solids) for (let i = 0; i < 16; i++) for (const gap of [.31, .8, 1.5]) for (let j = 0; j < 24; j++) {
    const a = i * Math.PI / 8, b = j * Math.PI / 12, x = sx + Math.sin(a) * (r + gap), z = Math.max(B.z0, Math.min(B.z1, sz + Math.cos(a) * (r + gap))), at0 = `from ${x} ${z} at ${j * 15}`; if (clearOf(x, z) < 0) continue;
    Object.assign(p, { x, z, dashT: 0 }); s.powers.dials.dash.cool = 0; const inp = input({ dash: true, mx: Math.sin(b), mz: Math.cos(b) });
    for (let t = D.time; t > 1e-9; t -= dt) { const o = [p.x, p.z]; s.step(dt, inp); assert.ok(H(p.x - o[0], p.z - o[1]) <= at(t - dt) - at(t) + 1e-6, `moved ${H(p.x - o[0], p.z - o[1])} ${at0}`); assert.ok(clearOf(p.x, p.z) > -.01, `inside ${at0}`); assert.ok(p.x >= B.x0 && p.x <= B.x1 && p.z >= B.z0 && p.z <= B.z1); }
  }
  Object.assign(p, { x: -7.6, z: -1, dashT: 0 }); s.powers.dials.dash.cool = 0; run(s, D.time, input({ dash: true, mx: 1 })); near(p.x, -3.6, 1e-9); near(p.z, -1, 1e-9);
});
test('a demon at the beach edge goes round a solid thing in steps, and still gets there', () => {
  const s = still(make({ demon: 1 }, ['melee'])), d = s.powers.demons[0], p = s.ranger; Object.assign(d, { x: -7.58, z: 5.62 }); p.x = -10.96; p.z = 4.72;
  for (let i = 0; i < 240; i++) { const o = [d.x, d.z]; s.powers.step(DT, input()); assert.ok(H(d.x - o[0], d.z - o[1]) < 9 * DT + 1e-6, `moved ${H(d.x - o[0], d.z - o[1])}`); } assert.ok(H(d.x - p.x, d.z - p.z) < 2, `stuck at ${d.x} ${d.z}`);
});
test('a dash or a jump pressed a little early is kept, but not past the end, the mecha or a pause', () => {
  const P = { dash: 1, jump: 1, slam: 1, mecha: 1 };
  for (const k of ['dash', 'jump']) for (const [left, stop, n] of [[.14, null, 1], [.2, null, 0], [.1, s => { s.done = true; }, 0], [.1, s => s.powers.forget(), 0], [.1, (s, inp) => { inp.mecha = true; }, 0]]) { const s = still(make(P)), inp = input({ [k]: true }); s.powers.dials.mecha.cool = 0; s.powers.dials[k].cool = left; let ev = run(s, .05, inp); stop?.(s, inp); ev = ev.concat(run(s, stop ? 20 : .4, inp)); assert.equal(ev.filter(e => e.k === k).length, n, `${k} ${left} ${stop}`); }
  const s = make(P), inp = input({ jump: true }), log = run(s, .2, inp); inp.press = true; log.push(...run(s, .1, inp)); assert.ok(s.ranger.air.dive); inp.dash = true; log.push(...run(s, DT, inp)); assert.ok(s.ranger.air.dive, 'the dive goes on'); log.push(...run(s, .3, inp)); assert.deepEqual(kinds(log).filter(k => ['jump', 'jumpattack', 'land', 'dash'].includes(k)), ['jump', 'jumpattack', 'land', 'dash']);
});
test('jump attack: each enemy once, also a gull at the start of the dive', () => {
  for (const y of [2.2, 2.6, 3, 3.8]) for (const wait of [.05, .25, .45]) { const s = make({ jump: 1, slam: 1 }), p = s.ranger, g = foe(s, 'gull', p.x + 1.5, p.z, { state: 'none', y, hp: 50 }), inp = input({ jump: true, ax: p.x + 1.5, az: p.z }), ev = run(s, wait, inp); inp.press = true; ev.push(...run(s, .4, inp, () => { g.y = Math.min(g.y, s.ranger.air ? y : 2.5); })); const n = ev.filter(e => e.k === 'hit').length; assert.ok(n < 2 && (n || y > 3), `${y} ${wait} ${n}`); }
});
test('the buttons for dash and jump show ready, in use, then waiting', async () => {
  const made = [], el = () => { const e = { style: {}, className: '', children: [], append(...c) { e.children.push(...c); }, remove() {}, setAttribute() {}, classList: { toggle() {} }, querySelector: () => e.ring ??= el(), get firstChild() { return e.p ??= el(); } }; made.push(e); return e; }; globalThis.document = { createElement: el, head: el(), body: el() };
  try { const hud = (await import('../js/hud.js')).createHud(document.body), s = make({ dash: 1, jump: 1, god: 1, mecha: 1 }); hud.draw(s, 0); const [a, b] = made.filter(e => e.className.startsWith('slot')), look = () => { hud.draw(s, 0); return [a, b].map(e => e.className.replace(/slot ?| ?ready/g, '')); }; for (const k of ['dash', 'jump', 'god', 'mecha']) assert.ok(!s.powers[k], k + ' is not active');
    assert.deepEqual(look(), ['', '']); run(s, .1, input({ jump: true })); assert.deepEqual(look(), ['', 'on']); run(s, .1, input({ dash: true })); assert.deepEqual(look(), ['on', 'wait']); run(s, .2); assert.deepEqual(look(), ['wait', 'wait']); run(s, 1.5); assert.deepEqual(look(), ['', '']); } finally { delete globalThis.document; }
});
test('faster, sprint and jets', () => {
  const go = (P, x) => { const s = make(P), t = walker(s); if (x != null) foe(s, 'teen', x, 5, { state: 'none' }); let on = 0; run(s, 3, input(), () => { if (t.sprintT > 0 || t.jetT > 0) on += DT; }); return [t.x + 8, on]; };
  assert.ok(go({ faster: 1 })[0] > go({})[0] * 1.15); assert.ok(go({ faster: 3 })[0] > go({ faster: 1 })[0] * 1.2);
  const s = make({ sprint: 1 }), t = walker(s); foe(s, 'teen', -8, 2, { state: 'none' }); run(s, 1); assert.ok(t.sprintT > 0); run(s, 1); assert.equal(t.sprintT, 0); assert.ok(t.restT > 0); assert.equal(go({ sprint: 1 })[1], 0, 'nobody close');
  const j = make({ sprint: 1, jets: 1 }), u = walker(j); foe(j, 'teen', -8, 4, { state: 'none' }); run(j, 1); assert.ok(u.jetT > 0); assert.equal(u.sprintT, 0); assert.ok(u.x > -8 + 1.8);
});
test('heavier: thieves take longer and the danger timer still runs smoothly to 1', () => {
  for (const kind of ['gull', 'raccoon']) { let was = 0; for (const n of [0, 1, 2, 3]) { const s = make(n ? { heavier: n } : {}), t = walker(s), f = thief(s, kind, t, { y: kind === 'gull' ? .55 : 0 }); let d = 0, time = 0; run(s, 25, input({ ax: -13, az: 5 }), () => { if (t.state !== 'held') return; time += DT; assert.ok(t.danger >= d - .02 && t.danger <= 1); d = Math.max(d, t.danger); }); assert.equal(t.state, 'lost'); assert.ok(d > .9, 'danger ' + d); assert.ok(time > was * 1.08, `${kind} ${n} ${time}`); was = time; } }
});
test('bite: once per turtle, soon after the grab', () => {
  const s = make({ bite: 1 }), t = walker(s), f = thief(s, 'raccoon', t), ev = run(s, 1.2); assert.ok(kinds(ev).includes('bite')); assert.ok(t.bitten && t.state !== 'held'); assert.equal(f.hp, 8); assert.equal(f.held, null); run(s, 1); t.state = 'crawl'; s.grab(f, t); f.stunT = 0; f.t = 0; assert.ok(!kinds(run(s, 1.5)).includes('bite')); assert.equal(t.state, 'held');
});
test('turrets: slow, then hurt, then hurt more, and never knock a turtle loose', () => {
  const lost = [1, 2, 3].map(n => { const s = make({ turret: n }), t = walker(s), u = s.turtles[1], f = foe(s, 'teen', -6, 2, { state: 'none' }); Object.assign(u, { state: 'crawl', x: -7, z: 1.5, lane: 1.5 }); const ev = run(s, 5, input({ ax: -13, az: 5 }), () => assert.ok(Number.isFinite(t.gunYaw))); assert.equal(f.state, 'none'); assert.ok(f.slow < 1); assert.ok(t.gunT > 0); assert.equal(ev.find(e => e.k === 'fire').kind, POWERS.turret.shot[n - 1]); return 9 - f.hp; }); assert.equal(lost[0], 0); assert.ok(lost[1] > 0 && lost[2] > lost[1]);
});
test('head start and GoPro', () => {
  const a = make(), b = make({ headstart: 1 }); a.turtles.forEach((t, i) => near(b.turtles[i].x - t.x, 2.5, 1e-9)); const s = make({ gopro: 2 }, [], { pay: { turtle: 25, bonus: 0, bonusAt: 11, heavy: 5, scale: 2 } }); s.turtles.slice(0, 3).forEach(t => { t.state = 'sea'; }); assert.equal(s.pay().stream, 60); assert.equal(s.pay().total, 210);
});
test('snacks hold raccoons, then gulls, never a thief, and refill', () => {
  const go = (P, kind) => { const s = still(make(P)), T = s.powers.traps[1], f = foe(s, kind, T.x, T.z - 2.5, { y: kind === 'gull' ? 3.8 : 0 }); let ate = 0; const ev = run(s, 9.5, input(), () => { if (f.state === 'eat') ate += DT; }); return { s, T, f, ate, ev }; };
  const r = go({ snack: 1 }, 'raccoon'); near(r.ate, POWERS.snack.eat, .1); assert.equal(r.f.fed, true); assert.equal(r.T.full, false); assert.equal(r.T.eater, null); run(r.s, POWERS.snack.refill); assert.equal(r.T.full, true); assert.equal(go({ snack: 1 }, 'gull').ate, 0); assert.ok(go({ snack: 2 }, 'gull').ate > 5);
  const p = go({ snack: 1, poison: 1 }, 'raccoon'); assert.equal(p.s.stats.by.poison, 1); assert.equal(p.s.foes.length, 0); assert.equal(go({ snack: 2, poison: 1 }, 'gull').s.stats.by.poison, undefined); assert.equal(go({ snack: 1, poison: 2 }, 'gull').s.stats.by.poison, 1);
  const s = make({ snack: 2 }), T = s.powers.traps[1], t = walker(s, T.x, T.z), f = thief(s, 'raccoon', t); run(s, 1); assert.equal(f.state, 'hold'); assert.ok(T.full);
  const h = still(make({ snack: 1 })), S = h.powers.traps[1], e = foe(h, 'raccoon', S.x, S.z); run(h, 1); assert.equal(e.state, 'eat'); assert.ok(h.hit(e, { dmg: 1, x: e.x + 1, z: e.z, src: 'broom' })); run(h, .1); assert.equal(S.eater, null); assert.equal(e.hp, 8);
});
test('a ground demon that has stood still follows again', () => {
  for (const type of ['melee', 'ranged']) { const s = still(make({ demon: 1 }, [type])), d = s.powers.demons[0], p = s.ranger; p.x = -16; run(s, 5); p.x = -4; run(s, 5); assert.ok(H(d.x - p.x, d.z - p.z) < 3, type); }
});
test('demons step back from the mecha before it lands on them, and return after', () => {
  for (const type of ['melee', 'ranged', 'flying']) { const s = still(make({ demon: 3, mecha: 1 }, [type, type, type])), p = s.ranger, far = () => Math.min(...s.powers.demons.map(d => H(d.x - p.x, d.z - p.z))); run(s, 3); s.powers.dials.mecha.cool = 0; run(s, .42, input({ mecha: true })); assert.ok(far() > 2.4, `${type} ${far()}`); run(s, 25); assert.equal(s.powers.mecha, null); assert.ok(far() < 2, type); }
});
test('after a dash in the air the ranger is back on the ground for good', () => {
  const s = make({ dash: 1, jump: 1 }), p = s.ranger; run(s, .2, input({ jump: true, ax: p.x + 4, az: p.z })); assert.ok(p.air); run(s, .4, input({ dash: true, mx: 1 })); run(s, .5); assert.equal(p.y, 0); assert.equal(p.over, false);
  const g = make({ dash: 1, jump: 1 }), q = g.ranger, at = (deg, o) => input({ mx: Math.sin(deg * Math.PI / 180), mz: Math.cos(deg * Math.PI / 180), ...o }); q.x = -16.206; q.z = 3.565; run(g, .15, at(45, { jump: true, ax: q.x + 2.121, az: q.z + 2.121 })); run(g, .3, at(45, { dash: true })); run(g, 1, at(315)); assert.equal(q.over, false, 'walking against a rock does not hold her in it');
});
test('demons: one per level, every type frees a turtle', () => {
  for (const type of ['melee', 'ranged', 'flying']) for (const kind of ['raccoon', 'gull']) { const s = make({ demon: 1 }, [type]), t = walker(s), f = thief(s, kind, t, { y: kind === 'gull' ? .55 : 0, hp: 1 }); Object.assign(s.powers.demons[0], { x: -9.5, z: 1 }); s.ranger.x = -10; run(s, 6, input({ ax: -13, az: 5 })); assert.equal(s.stats.by.demon, 1, type + kind); assert.notEqual(t.state, 'lost'); }
  const far = make({ demon: 1 }, ['flying']), g = foe(far, 'teen', far.ranger.x + 8, 0, { state: 'none' }); run(far, 5); assert.equal(g.hp, 9, 'only near the ranger'); far.ranger.x += 5; run(far, 5); assert.ok(g.hp < 9);
  const s = make({ demon: 3 }, ['melee', 'flying']); assert.deepEqual(s.powers.demons.map(d => d.type), ['melee', 'flying', 'melee']);
});
test('god: tsunami then water, both reach everyone, turtles are safe', () => {
  const s = make({ god: 1 }), crowd = () => { s.foes = []; const L = [['gull', -4, 5], ['gull', -12, -5], ['raccoon', -19, 0], ['raccoon', -2, 4], ['teen', -5, -5], ['teen', -9, 1], ['raccoon', -14, 5]].map(([k, x, z]) => foe(s, k, x, z, { state: 'none', y: k === 'gull' ? 5 : 0 })); return L; }, inp = input({ god: true, ax: -13, az: 2 }); still(s);
  run(s, 1, inp); assert.equal(inp.god, false); assert.equal(s.powers.god, null, 'not ready at the start'); run(s, 9.1, inp);
  crowd(); const t = s.turtles[0]; Object.assign(t, { state: 'crawl', x: -11, z: 3 }); thief(s, 'gull', t, { y: 1.5 }); const n = s.foes.length; inp.god = true; let ev = run(s, 3, inp); assert.equal(s.powers.god.state, 'tsunami'); ev = ev.concat(run(s, 5.2, inp)); assert.equal(s.stats.by.god, n); assert.notEqual(t.state, 'lost'); assert.equal(t.y, 0); assert.deepEqual(ev.filter(e => e.k === 'god').map(e => e.state), ['arrive', 'tsunami', 'leave']); assert.equal(s.powers.god, null);
  inp.god = true; run(s, .1, inp); assert.equal(s.powers.god, null, 'rests'); run(s, POWERS.god.wait - 7, inp); const m = crowd().length; inp.god = true; ev = run(s, 8, inp); assert.deepEqual(ev.filter(e => e.k === 'god').map(e => e.state), ['arrive', 'water', 'leave']); assert.equal(s.stats.by.god, n + m);
});
test('mecha: flies fast, fires guns and rockets, puts the ranger down on a legal spot', () => {
  const s = still(make({ mecha: 1 })), M = POWERS.mecha, p = s.ranger, inp = input({ ax: -6, az: 2 }), d = s.powers.dials.mecha; run(s, M.first + .1, inp); inp.mecha = true; let ev = run(s, M.start + .1, inp); assert.equal(s.powers.mecha.state, 'on'); near(s.powers.mecha.y, M.y, .01); assert.equal(d.cool, M.wait);
  const f = foe(s, 'teen', -6, 2, { state: 'none', hp: 9 }); inp.down = true; ev = ev.concat(run(s, 2, inp)); inp.down = false; assert.ok(ev.some(e => e.k === 'fire' && e.kind === 'bullet') && ev.some(e => e.k === 'fire' && e.kind === 'rocket')); assert.equal(s.stats.by.mecha, 1); assert.equal(p.act, null); assert.equal(p.hold, -1);
  const x = p.x; inp.mx = 1; run(s, 1, inp); assert.ok(p.x - x > 7); inp.mx = 0; Object.assign(s.powers.mecha, { x: -12.6, z: 5.3, vx: 0, vz: 0 }); ev = ev.concat(run(s, M.on + M.out - 2.8, inp)); assert.equal(s.powers.mecha, null); assert.ok(H(p.x + 12.6, p.z - 5.3) > 1.09); near(d.cool, M.wait, 3); assert.deepEqual(ev.filter(e => e.k === 'mecha').map(e => e.state), ['start', 'on', 'out']); const z = p.z; run(s, .5, input({ mz: -1 })); assert.ok(p.z < z - 1);
});
test('buttons are used up every step, owned or not', () => { for (const P of [{}, { dash: 1, jump: 1, god: 1, mecha: 1 }]) { const s = make(P), inp = input({ dash: true, jump: true, god: true, mecha: true }); s.step(DT, inp); assert.deepEqual([inp.dash, inp.jump, inp.god, inp.mecha], [false, false, false, false]); if (!P.dash) assert.deepEqual(s.powers.dials, {}); } });
test('abilities on top of each other', () => {
  const all = { dash: 1, jump: 1, god: 1, mecha: 1 }, up = () => { const s = still(make(all)); for (const d of Object.values(s.powers.dials)) d.cool = 0; return s; };
  let s = up(); run(s, .1, input({ dash: true, mx: 1 })); run(s, .05, input({ jump: true, ax: -8, az: 2 })); assert.ok(s.ranger.air); assert.equal(s.ranger.dashT, 0); // slam cuts a dash short
  run(s, .1, input({ mecha: true })); assert.equal(s.ranger.air, null); assert.equal(s.ranger.y, 0); assert.ok(s.powers.mecha.y > 0); run(s, .1, input({ god: true, jump: true, dash: true })); assert.ok(s.powers.god && s.powers.mecha && !s.ranger.air && !s.ranger.dashT); // mecha during a jump, god during the mecha
  s = up(); run(s, DT, input({ dash: true, jump: true, god: true, mecha: true })); assert.ok(s.powers.mecha && s.powers.god); assert.equal(s.powers.dials.dash.cool, 0); assert.equal(s.powers.dials.jump.cool, 0); // the mecha wins, the rest is not spent
  s = up(); const inp = input({ down: true, ax: -8, az: 2 }); run(s, .6, inp); assert.ok(s.ranger.hold > .5); inp.jump = true; const ev = run(s, .55, inp); assert.ok(!kinds(ev).includes('heavyswing')); assert.ok(s.ranger.hold < .1); run(s, .6, inp); inp.down = false; assert.ok(kinds(run(s, .1, inp)).includes('heavyswing')); // a held charge starts again after the jump
  s = up(); for (const t of s.turtles) t.state = 'sea'; run(s, 3, input({ mecha: true, god: true, down: true })); assert.ok(s.done); run(s, 8); assert.equal(s.powers.mecha, null); assert.equal(s.powers.god, null); const e = input({ mecha: true }); run(s, .1, e); assert.equal(s.powers.mecha, null); // level over in the middle
});
const auto = { run: 3, dash: 1, slam: 1, faster: 3, sprint: 1, jets: 1, heavier: 3, bite: 1, turret: 3, headstart: 1, gopro: 3, snack: 2, poison: 2, demon: 3, god: 1, mecha: 1 };
test('everything at once with wild input: finite, in bounds, and the same every time', () => {
  const go = seed => { const s = startLevel({ ...newPlayer(), level: 6, owned: { broom: 1, ...auto }, picks: { demon: ['melee', 'ranged', 'flying'] } }, seed), inp = input(); let r = seed * 7919, n = 0; const R = () => (r = (r * 16807 + 11) % 2147483647) / 2147483647, log = [];
    while (!s.done && s.t < 300) { if (n++ % 20 === 0) Object.assign(inp, { mx: R() * 2 - 1, mz: R() * 2 - 1, ax: -20 + R() * 22, az: R() * 14 - 7, down: R() < .6, press: R() < .3 }); for (const k of ['dash', 'jump', 'god', 'mecha']) if (R() < .03) inp[k] = true; s.step(DT, inp); s.ev.length = 0; const p = s.ranger, P = s.powers, L = [p, ...s.foes, ...s.shots, ...s.turtles, ...P.demons, P.god, P.mecha].filter(Boolean); assert.ok(L.every(o => [o.x, o.y ?? 0, o.z, o.yaw ?? 0, o.vx ?? 0, o.hp ?? 0, o.danger ?? 0].every(Number.isFinite))); assert.ok(p.x >= -19.6 && p.x <= 1.4 && Math.abs(p.z) < 6.6); if (n % 60 === 0) log.push(p.x, p.z, s.foes.length, s.shots.length, s.saved); }
    assert.ok(s.done); assert.equal(s.saved + s.lost, 12); return [log, s.result()]; };
  for (let i = 1; i < 6; i++) assert.deepEqual(go(i), go(i));
});
test('powers do not change who visits, and help without winning a hard level alone', () => {
  const who = P => { const s = startLevel({ ...newPlayer(), level: 4, owned: { broom: 1, ...P } }, 2), L = []; run(s, 20, input(), () => {}).forEach(e => e.k === 'visit' && L.push(e.kind)); return L; }; const a = who({}), b = who({ turret: 3 }), n = Math.min(a.length, b.length); assert.ok(n > 3); assert.deepEqual(a.slice(0, n), b.slice(0, n));
  const av = (P, bot, f = playPowers) => { let n = 0; for (let i = 1; i <= 8; i++) n += f({ ...newPlayer(), level: 5, owned: { broom: 1, ...P }, picks: { demon: ['melee', 'ranged', 'flying'].slice(0, P.demon) } }, i, BOTS[bot]).saved / 8; return n; }, base = av({}, 'average', playLevel); for (const P of [{ demon: 3 }, { turret: 3 }, { jump: 1, slam: 1 }, { heavier: 3 }, { god: 1 }, { mecha: 1 }, { snack: 2, poison: 2 }]) assert.ok(av(P, 'average') > base, JSON.stringify(P)); for (const P of [{ demon: 3 }, { turret: 3 }]) assert.ok(av(P, 'idle') < 6, JSON.stringify(P));
});
test('jets: one blast, one more when the ranger frees the turtle, then the dash', () => {
  const s = make({ jets: 1, sprint: 1, faster: 3 }), t = walker(s, -14); foe(s, 'teen', -9, 2, { state: 'none' }); let blasts = 0, was = 0; const go = sec => run(s, sec, input(), () => { if (t.jetT > was) blasts++; was = t.jetT; if (t.x > -9) t.x = -9; }); go(9); assert.equal(blasts, 1); assert.ok(t.sprintT > 0 || t.restT > 0);
  for (const [src, n] of [['broom', 2], ['bite', 2], ['demon', 2], ['slam', 3]]) { t.state = 'crawl'; t.y = 0; const f = foe(s, 'raccoon', t.x, t.z, { hp: 1 }); s.grab(f, t); s.hit(f, { dmg: 1, x: f.x + 1, z: f.z, src }); go(4); assert.equal(blasts, n, src); }
  const pace = P => { const s = make(P), t = walker(s); t.jetT = 1; return s.powers.turtlePace(t); }; assert.equal(pace({ jets: 1, faster: 3 }), pace({ jets: 1 }));
});
test('nobody can stand still and win later levels', () => {
  const passes = (owned, level, seeds = 12) => { let n = 0; for (let i = 0; i < seeds; i++) n += playLevel({ ...newPlayer(), level, owned: { broom: 1, ...owned }, picks: { demon: ['melee', 'ranged', 'flying'] } }, i, BOTS.idle).passed; return n; }, kit = { faster: 3, heavier: 1, bite: 1, turret: 1, jets: 1 };
  assert.ok(passes(kit, 5) <= 2); for (const l of [6, 12]) assert.equal(passes(kit, l), 0); for (const l of [8, 12]) assert.ok(passes(auto, l) <= 5, 'everything, level ' + l);
});
test('god: nobody new comes, nobody gets away, everybody goes at any level', () => {
  for (const level of [3, 7, 30]) for (const casts of [0, 1]) for (let seed = 1; seed < 9; seed++) {
    const s = startLevel({ ...newPlayer(), level, owned: { broom: 1, god: 1 } }, seed), inp = input(); s.powers.casts = casts; while (s.t < 11 || !s.foes.some(f => f.held && !f.safe)) run(s, DT, inp); const L = s.foes.filter(f => !f.safe), lost = s.lost, n = s.n; inp.god = true; run(s, DT, inp); while (s.powers.awe) run(s, DT, inp);
    assert.equal(s.n, n); assert.equal(s.lost, lost); assert.ok(L.every(f => f.safe)); assert.ok(s.foes.every(f => f.safe)); assert.ok(L.filter(f => f.hp > 0).every(f => f.calm)); }
});
test('demons leave an enemy at a snack alone', () => {
  for (const type of ['melee', 'ranged', 'flying']) { const s = still(make({ snack: 1, demon: 3 }, [type, type, type])), T = s.powers.traps[1], f = foe(s, 'raccoon', T.x, T.z, { state: 'in' }); Object.assign(s.ranger, { x: T.x - 2, z: T.z - 2 }); let ate = 0; run(s, 6.2, input(), () => { if (f.state === 'eat') ate += DT; }); near(ate, POWERS.snack.eat, .1, type); assert.equal(f.hp, 9); }
  const s = still(make({ snack: 1 })), T = s.powers.traps[1], f = foe(s, 'raccoon', T.x, T.z); run(s, .5); s.shoot({ kind: 'demon', src: 'demon', x: T.x - 3, z: T.z, yaw: Math.PI / 2, spare: true }); run(s, 1); assert.equal(f.hp, 9);
});
test('a tap in the air or stepping out of the mecha is kept for the landing', () => {
  const M = POWERS.mecha, end = M.start + M.on + M.out;
  const count = (id, P, before, s = new Sim(3, { first: 1e9 }, { weapons: [{ id, level: 1 }], powers: P, demons: [] })) => { let n = 0; const inp = input(), go = sec => { n += run(s, sec, inp).filter(e => ['fire', 'swing'].includes(e.k) && e.src !== 'mecha').length; }; for (const d of Object.values(s.powers.dials)) d.cool = 0; before(inp, go); go(1); return n; };
  for (const id of ['broom', 'gun']) {
    for (const lead of [.45, .2, .03]) assert.equal(count(id, { jump: 1 }, (inp, go) => { inp.jump = true; go(.5 - lead); inp.press = true; }), 1, `${id} ${lead}`);
    assert.equal(count(id, { jump: 1 }, (inp, go) => { inp.jump = true; go(.6); }), 0); assert.equal(count(id, { mecha: 1 }, (inp, go) => { inp.mecha = true; go(end - .2); inp.press = true; }), 1); assert.equal(count(id, { mecha: 1 }, (inp, go) => { inp.mecha = true; go(end / 2); inp.press = true; go(end / 2 + .1); }), 0, 'a shot of the mecha is not kept');
  }
  assert.equal(count('gun', { jump: 1 }, (inp, go) => { inp.down = inp.press = true; go(.1); inp.jump = true; go(.1); inp.down = false; go(.1); inp.down = true; }), 2, 'pressed again in the air and held'); assert.equal(count('gun', { mecha: 1 }, (inp, go) => { inp.mecha = true; inp.down = true; go(end + .1); }), 1, 'held through the mecha');
});
test('god: a teen about to give up waits for the hit', () => { for (const cast of [0, 1]) { const s = make({ god: 1 }), t = walker(s, -8, 0); s.powers.casts = cast; s.powers.dials.god.cool = 0; const f = foe(s, 'teen', -7, 0, { state: 'walk', target: t, shown: 7 }); run(s, 9, input({ god: true })); assert.equal(s.stats.by.god, 1, 'cast ' + cast); assert.ok(!f.calm); } });
