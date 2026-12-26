import test from 'node:test'; import assert from 'node:assert/strict';
import { Sim, CFG } from '../js/sim.js'; import { WEAPONS } from '../js/weapons.js'; import { ITEMS, isWeapon, maxLevel } from '../js/catalog.js';
import { play, BOTS } from '../tools/bots.mjs';
const STEPS = [1 / 60, 1 / 144, 1 / 1000];
// ranger at (-10, 0) aiming along +x. at: [ahead, side, kind, hp] for each enemy. No visitors, and enemies stand still unless hit.
function rig(ids, at = [], hp = 50, powers = {}) {
  const s = new Sim(1, { active: 0 }, { weapons: ids.map(w => Array.isArray(w) ? { id: w[0], level: w[1] } : { id: w, level: 1 }), powers, demons: [] }); Object.assign(s.ranger, { x: -10, z: 0, yaw: Math.PI / 2 });
  s.foes = at.map(([a, b, kind = 'teen', h = hp], i) => ({ id: i, kind, look: 0, slot: i % 3, x: -10 + a, y: 0, z: b, vx: 0, vz: 0, yaw: 0, t: 0, state: 'stand', hp: h, target: null, held: null, flash: 0, dist: 0 }));
  const inp = { mx: 0, mz: 0, ax: -2, az: 0, down: false, press: false }, log = [], all = [...s.foes];
  const g = { s, inp, log, all, hurt: () => all.map(f => +(f.h0 - f.hp).toFixed(6)), ev: k => log.filter(e => e.k === k), run(sec, dt = 1 / 60) { for (let i = Math.round(sec / dt); i > 0; i--) { s.step(dt, inp); log.push(...s.ev.splice(0)); } return g; }, tap(sec = 0, dt) { inp.press = true; return g.run(sec, dt); }, heavy(charge, dt) { inp.down = true; g.run(charge + .05, dt); inp.down = false; return g; } };
  all.forEach(f => { f.h0 = f.hp; }); return g;
}
const charge = (id, l = 1) => (WEAPONS[id][l - 1].heavy || CFG.heavy).charge;
test('every weapon level has numbers', () => { for (const i of ITEMS) if (isWeapon(i.id)) assert.equal(WEAPONS[i.id].length, maxLevel(i.id), i.id); });
test('broom keeps its numbers, shovels get stronger', () => {
  assert.equal(rig(['broom']).s.arms.moves().swat, CFG.swat);
  const swat = w => rig([w], [[1.5, 0]]).tap(.5).hurt()[0], slam = w => rig([w], [[1.5, 0]]).heavy(charge(...[w].flat())).run(.6).hurt()[0];
  for (const f of [swat, slam]) { const L = [f('broom'), f(['shovel', 1]), f(['shovel', 2]), f(['shovel', 3])]; for (let i = 1; i < 4; i++) assert.ok(L[i] > L[i - 1], L.join()); }
  assert.deepEqual([swat('broom'), slam('broom')], [1, 3]);
});
test('hammer knocks one enemy into another, and it ends there', () => {
  for (const dt of STEPS) {
    const g = rig(['hammer'], [[2, 0], [4, 0], [5.6, 0], [7.2, 0]]).tap(2, dt), h = g.hurt(); assert.equal(h[0], 4); assert.equal(h[1], 3, 'dt ' + dt); assert.deepEqual(h.slice(2), [0, 0]); assert.equal(g.ev('crash').length, 1); assert.ok(Number.isFinite(g.ev('crash')[0].x)); assert.ok(g.all.every(f => !f.fling));
  }
  const pack = rig(['hammer'], Array.from({ length: 12 }, (_, i) => [1.2 + (i % 4) * .5, (i / 4 | 0) * .5 - .5])).tap(3); assert.ok(pack.ev('crash').length > 3 && pack.ev('crash').length <= 66); const n = pack.ev('hit').length; assert.equal(pack.run(2).ev('hit').length, n);
});
test('a killed enemy still crashes, and the crash gets the credit', () => { const g = rig(['hammer'], [[2, 0, 'raccoon', 1], [3.8, 0, 'raccoon', 1]]).tap(1); assert.equal(g.s.stats.by.hammer, 2); });
test('ninja sword lunges through a crowd', () => {
  for (const dt of STEPS) {
    const g = rig(['ninja'], [[1.2, .4], [2, -.6], [2.8, .5], [3.6, 0], [8, 0]]).tap(.4, dt); assert.deepEqual(g.hurt(), [3, 3, 3, 3, 0]); assert.ok(Math.abs(g.s.ranger.x + 8.1) < .05, String(g.s.ranger.x));
    const h = rig(['ninja'], [[1.2, .8], [3, -.8], [5, .8], [6, 0], [9, 0]]).heavy(charge('ninja'), dt).run(.6, dt); assert.deepEqual(h.hurt(), [7, 7, 7, 7, 0]); assert.ok(Math.abs(h.s.ranger.x + 4.5) < .1); assert.equal(h.ev('slam').length, 0); assert.equal(h.ev('hit').every(e => e.heavy), true);
  }
});
test('a lunge stops at the edge and goes round solid things', () => {
  const B = CFG.bounds, dirs = 24; for (const [x, z, r] of CFG.solids) for (let i = 0; i < dirs; i++) { const a = i / dirs * Math.PI * 2, g = rig(['ninja']), p = g.s.ranger; p.x = x - Math.sin(a) * 2.5; p.z = z - Math.cos(a) * 2.5; if (p.z < B.z0 || p.z > B.z1) continue; g.inp.ax = x; g.inp.az = z; g.heavy(.4).run(.6); assert.ok(Math.hypot(p.x - x, p.z - z) >= r + .3 - 1e-6); }
  const g = rig(['ninja']); g.s.ranger.x = 0; g.inp.ax = 9; g.heavy(.4).run(.6); assert.ok(g.s.ranger.x <= B.x1);
});
const FIGHT = { combo: 1, dash: 1, jump: 1, dashattack: 1, slam: 1 }, MELEE = [['broom', 1], ['shovel', 1], ['shovel', 2], ['shovel', 3], ['hammer', 1], ['ninja', 1], ['buster', 1]];
test('combo attack: three hits on every melee weapon, the last the biggest', () => {
  for (const w of MELEE) for (const dt of STEPS.slice(0, 2)) {
    const g = rig([w], [[1.4, 0]], 500, FIGHT), f = g.all[0], hits = []; for (let i = 0; i < 6; i++) { f.x = g.s.ranger.x + 1.4; f.z = 0; f.vx = f.vz = 0; g.inp.ax = 5; const h = f.hp, n = g.ev('swing').length; g.inp.press = true; while (g.ev('swing').length === n) g.run(dt, dt); const M = g.s.arms.moves().swat; g.run(Math.max(M.to || 0, M.hit || 0) + .02, dt); hits.push(h - f.hp); }
    const [a, b, c] = hits; assert.ok(a > 0 && b >= a && c > b * 1.5, w + ' ' + hits); assert.deepEqual(hits.slice(3), hits.slice(0, 3), w + ' ' + hits); assert.deepEqual(g.ev('swing').map(e => e.big), [false, false, true, false, false, true]);
    const one = rig([w], [[1.4, 0]], 500); for (let i = 0; i < 3; i++) one.tap(1.2, dt); assert.ok(one.ev('swing').length === 3 && one.s.ranger.act === null); assert.ok(one.ev('hit').every(e => !e.heavy), 'only once unlocked');
  }
});
test('combo: a press swings at once, one early press is kept, and holding still charges', () => {
  const g = rig(['broom'], [], 50, FIGHT); g.inp.down = true; g.tap(1 / 60); assert.ok(g.s.ranger.act); g.run(.1); g.inp.down = false; g.run(1); assert.equal(g.ev('swing').length, 1, 'letting go does not swing again');
  g.tap(.05).tap(.05).tap(1); assert.equal(g.ev('swing').length, 3); const h = rig(['broom'], [], 50, FIGHT); h.inp.press = true; h.heavy(.45).run(.6); assert.equal(h.ev('heavyswing').length, 1); assert.equal(h.ev('swing').length, 1);
});
test('holding through the third hit gives no free heavy hit', () => { const g = rig(['hammer'], [], 50, FIGHT).tap(.5).tap(.5); g.inp.down = true; g.tap(.05); assert.equal(g.s.ranger.act.combo, 2); g.run(.75); g.inp.down = false; g.run(1); assert.equal(g.ev('heavyswing').length, 0); });
test('a dash or a jump gets out of any swing', () => { for (const [w, l] of MELEE) for (const k of ['dash', 'jump']) { const g = rig([[w, l]], [], 50, FIGHT).tap(.06); assert.ok(g.s.ranger.act); g.inp[k] = true; g.run(1 / 60); assert.equal(g.s.ranger.act, null, w); assert.ok(k === 'dash' ? g.s.ranger.dashT > 0 : g.s.ranger.air); } });
test('dash attack: a click in a dash or just after cuts through, and the combo goes on from it', () => {
  for (const [w, l] of MELEE) for (const wait of [.05, .3]) { const g = rig([[w, l]], [], 50, FIGHT); g.inp.dash = true; g.inp.mx = 1; g.run(wait); g.inp.mx = 0; const p = g.s.ranger, f = { ...rig(['broom'], [[0, 0]]).all[0], x: p.x + 1.8, h0: 50 }; g.s.foes.push(f); const x = p.x; g.tap(.03); assert.equal(p.act?.k, 'dash', w + wait); g.run(.6); assert.equal(g.ev('dashattack').length, 1); assert.equal(g.ev('swing').length, 0); assert.ok(p.x > x + 1.5); assert.equal(+(50 - f.hp).toFixed(3), +WEAPONS[w][l - 1].dash.dmg.toFixed(3), w); g.tap(.02); assert.equal(p.act.combo, 1); }
  const late = rig(['broom'], [], 50, FIGHT); late.inp.dash = true; late.run(.5); late.tap(.1); assert.equal(late.ev('dashattack').length, 0); const not = rig(['broom'], [], 50, { dash: 1 }); not.inp.dash = true; not.run(.05).tap(.1); assert.equal(not.ev('dashattack').length, 0);
  const shot = P => { const g = rig(['spear'], [[3, 0]], 50, P); g.inp.dash = true; g.inp.mz = 1; g.run(.02); g.inp.mz = 0; g.inp.ax = -7; return g.tap(.5).hurt()[0]; }; assert.equal(shot(FIGHT), shot({ dash: 1 }) * 1.5);
});
test('a dash keeps the combo: hit, hit, dash, click is still the big one', () => { const g = rig(['broom'], [], 50, FIGHT).tap(.36).tap(.36); g.inp.dash = true; g.run(.08).tap(.1); assert.equal(g.s.ranger.act.combo, 2); assert.equal(g.ev('dashattack').length, 0); const h = rig(['broom'], [], 50, FIGHT).tap(.36); h.inp.dash = true; h.run(.08).tap(.5); assert.equal(h.ev('dashattack').length, 1); h.tap(.05); assert.equal(h.s.ranger.act.combo, 2); });
test('five to ten clicks a second after hit, hit, dash: the third hit lands', () => {
  for (const [w, l] of MELEE) for (const dt of STEPS.slice(0, 2)) for (let cps = 5; cps <= 10; cps++) for (const at of [.03, .08, .15, .25]) {
    const g = rig([[w, l]], [], 500, FIGHT), p = g.s.ranger, C = WEAPONS[w][l - 1].combo; g.tap(C[0].time + .02, dt).tap(C[1].time + .02, dt); g.inp.dash = true; g.run(at, dt); const f = { ...rig(['broom'], [[0, 0]], 500).all[0], x: p.x + 1.6, z: p.z }; g.s.foes.push(f); g.inp.ax = 5;
    for (let i = 0; i < 6 && !(p.act?.combo === 0); i++) g.tap(1 / cps, dt); const m = `${w} ${l} ${cps} a second, ${at} into the dash`; assert.deepEqual(g.ev('swing').slice(0, 3).map(e => e.combo), [0, 1, 2], m); assert.equal(g.ev('dashattack').length, 0, m); assert.ok(g.ev('hit').some(e => e.heavy) && 500 - f.hp >= C[2].dmg, m);
  }
});
test('clicks with the button never seen up do not add up to a heavy hit, a held one still does', () => {
  for (const P of [{}, FIGHT]) { const g = rig(['broom'], [], 50, P); g.inp.down = true; for (let i = 0; i < 8; i++) g.tap(.15); g.inp.down = false; g.run(1); assert.equal(g.ev('heavyswing').length + g.ev('charged').length, 0); g.inp.down = true; g.tap(.6); g.tap(.05); g.inp.down = false; g.run(1); assert.equal(g.ev('heavyswing').length, 1, 'charged, then clicked between two frames'); }
});
test('dash attack of the hammer and the buster: hits as the weapon crosses the front, everyone on the way, once', () => {
  for (const w of ['hammer', 'buster']) for (const dt of STEPS) { const D = WEAPONS[w][0].dash, mid = D.from + D.sweep / 2, W = D.lunge.wide, g = rig([w], [[.6, 0], [.3, -W], [1.2, W], [D.lunge.dist, -W], [D.lunge.dist + W, 0], [D.lunge.dist + W + 1, 0]], 50, FIGHT), p = g.s.ranger; p.since = 0; g.tap(dt, dt); assert.equal(p.act.k, 'dash'); let first = null; while (p.act?.k === 'dash') { g.run(dt, dt); if (first == null && g.ev('hit').length) first = p.act.t; } assert.ok(first >= mid - 1e-6 && first < mid + dt + 1e-6, `${w} ${first} ${mid}`); assert.ok(first < D.lunge.to, 'still moving'); assert.deepEqual(g.hurt(), [D.dmg, D.dmg, D.dmg, D.dmg, D.dmg, 0]); }
  for (const w of ['broom', 'ninja']) { const g = rig([w], [[.6, 0]], 50, FIGHT); g.s.ranger.since = 0; g.tap(.06); assert.ok(g.hurt()[0] > 0, w); }
});
test('thieves show it before they grab, and a hit in that time stops them', () => {
  for (const hit of [false, true]) { const g = rig(['broom'], [[4, 0, 'raccoon']]), t = g.s.turtles[0], f = g.all[0]; for (const q of g.s.turtles) q.wait = 1e9; Object.assign(t, { state: 'crawl', x: -5, z: 0, lane: 0 }); f.state = 'in'; while (!g.ev('warn').length) g.run(1 / 60); const at = g.s.t; if (hit) g.s.hit(f, { dmg: 0, x: f.x - 1, z: f.z, src: 'jump' }); g.run(.55); assert.equal(g.ev('grab').length, hit ? 0 : 1); if (!hit) assert.ok(g.s.t - at > .35); }
});
test('buster: three swings, the third biggest, starts over after a pause', () => {
  const g = rig(['buster'], [[2, 0]], 500, FIGHT), seen = [], swing = () => { g.tap(1 / 60); const a = g.s.ranger.act; seen.push(a.combo); assert.equal(a.id, 'buster'); const M = g.s.arms.moves().swat; assert.equal(M, WEAPONS.buster[0].combo[a.combo]); let t = 0; while (g.s.ranger.act === a) { g.run(1 / 60); t += 1 / 60; } assert.ok(Math.abs(t - M.time) < .03); };
  for (let i = 0; i < 4; i++) swing(); g.run(.8); swing(); swing(); assert.deepEqual(seen, [0, 1, 2, 0, 0, 1]);
  const C = WEAPONS.buster[0].combo; assert.ok(C[2].dmg > C[1].dmg && C[2].reach > C[1].reach && C[2].half > C[1].half);
  assert.ok(rig(['buster'], [[3.6, 0]]).tap(.6).hurt()[0] > 0); assert.equal(rig([['shovel', 3]], [[3.6, 0]]).tap(.6).hurt()[0], 0);
});
test('buster heavy: the blade, then a wave for those around it, each once', () => { const g = rig(['buster'], [[2.2, 0], [2.2, 4.5], [12, 0]]).heavy(charge('buster')).run(1); assert.deepEqual(g.hurt(), [16, 5, 0]); assert.equal(g.ev('boom').length, 1); assert.equal(g.ev('slam').length, 1); });
test('air horn stuns everyone close, drops turtles, then has to wait', () => {
  let r0 = 0, t0 = 0; for (const l of [1, 2, 3]) {
    const g = rig([['airhorn', l]], [[2, 0], [-2, 0], [12, 0]]), t = g.s.turtles[0]; Object.assign(t, { state: 'held', x: -8, z: 0 }); g.all[0].held = t; t.by = g.all[0]; g.tap(1 / 60); assert.equal(g.all[0].held, null); assert.equal(t.state, 'fall'); assert.ok(g.all[0].stunT > t0 && g.all[1].stunT > t0 && !g.all[2].stunT); t0 = g.all[0].stunT; const h = g.ev('horn'); assert.equal(h.length, 1); assert.ok(h[0].r > r0); r0 = h[0].r; assert.equal(g.s.ranger.act, null);
    g.tap(1); assert.equal(g.ev('horn').length, 1); g.run(g.s.arms.now.wait).tap(.1); assert.equal(g.ev('horn').length, 2); assert.deepEqual(g.hurt(), [0, 0, 0]);
  }
});
test('a tap fires even when it is over before the next step', () => { for (const i of ITEMS) if (isWeapon(i.id) && (WEAPONS[i.id][0].shot || WEAPONS[i.id][0].horn)) for (const dt of STEPS) { const g = rig([i.id]).tap(.05, dt); assert.equal(g.ev('fire').length + g.ev('horn').length, 1, i.id); assert.equal(g.inp.press, false); assert.ok(g.s.t - g.s.ranger.shotAt < .06); } });
test('one press, one shot. Paint and the AK keep firing', () => {
  const n = w => { const g = rig([w]); g.inp.down = g.inp.press = true; return g.run(2).ev('fire').length; }; for (const w of ['gun', 'rocket', 'spear', 'ball', 'boomerang', 'fireball']) assert.equal(n(w), 1, w); assert.ok(Math.abs(n(['gun', 2]) - 20) <= 1, String(n(['gun', 2]))); assert.ok(n('paintgun') >= 14);
  const a = rig([['gun', 2]]); a.inp.down = true; assert.ok(Math.abs(a.run(2, 1 / 144).ev('fire').length - 20) <= 2);
});
test('tapping faster than the reload never beats it', () => { for (const w of ['gun', 'rocket', 'fireball', 'spear', 'ball']) { const g = rig([w]); for (let i = 0; i < 120; i++) g.tap(1 / 20); assert.ok(g.ev('fire').length <= Math.ceil(6 / WEAPONS[w][0].wait), w); assert.ok(g.ev('fire').length >= 1); } });
test('paint slows, barely hurts, and does not stop anyone', () => { const g = rig(['paintgun'], [[4, 0]]); g.inp.down = true; g.run(1); assert.ok(g.all[0].slowT > 1 && g.all[0].slow < .6); assert.ok(g.hurt()[0] > 0 && g.hurt()[0] < 1); assert.equal(g.all[0].state, 'stand'); });
test('AK does far more than the handgun but stops enemies less often', () => { const dps = (l, down) => { const g = rig([['gun', l]], [[4, 0, 'teen', 500]]); for (let i = 0; i < 180; i++) { g.inp.down = down; g.inp.press = !down; Object.assign(g.all[0], { x: -6, z: 0 }); g.run(1 / 60); } return [g.hurt()[0], g.ev('hit')]; }, [a, A] = dps(1, false), [b, B] = dps(2, true); assert.ok(b > a * 1.5, a + ' ' + b); assert.ok(A.every(e => !e.light)); const n = B.filter(e => !e.light).length; assert.ok(n > 0 && n <= B.length / 4); const g = rig([['gun', 2]], [[3, 0], [9, 0]]); g.inp.down = true; g.run(.05); g.inp.ax = -10; g.inp.az = 6; g.all[1].x = -10; g.all[1].z = 4; g.run(.3); assert.equal(g.ev('hit').find(e => e.z > 2).light, false); });
test('rocket blows up a crowd and counts as heavy', () => { const g = rig(['rocket'], [[6, 0, 'teen', 10], [7.5, 1.5, 'teen', 10], [6, -2.5, 'teen', 10], [14, 0]]).tap(1); assert.equal(g.s.stats.by.rocket, 3); assert.equal(g.s.gone, 3); assert.equal(g.hurt()[3], 0); assert.equal(g.ev('boom').length, 1); });
test('fireball bursts at the aim point, or on whoever is in the way', () => {
  for (const d of [3, 6, 9]) for (const dt of STEPS) { const g = rig(['fireball'], [[d, 1.6]]); g.inp.ax = -10 + d; g.tap(1, dt); const b = g.ev('boom'); assert.equal(b.length, 1); assert.ok(Math.abs(b[0].x - g.inp.ax) < .3, `${d} ${b[0].x}`); assert.ok(g.hurt()[0] > 0); }
  const g = rig(['fireball'], [[3, 0]]); g.inp.ax = -2; g.tap(1); assert.ok(g.ev('boom')[0].x < -6.5); const near = rig(['fireball']); near.inp.ax = -10; assert.ok(near.tap(1).ev('boom')[0].x > -9.7);
});
test('beach ball goes between two enemies and stops', () => { const g = rig(['ball'], [[3, 0], [4.5, 2]]).tap(4), h = g.hurt(); assert.ok(h[0] >= 2 && h[1] >= 2); assert.equal(h[0] + h[1], 4); assert.equal(g.s.shots.length, 0); assert.equal(rig(['ball'], [[3, 0]]).tap(3).hurt()[0], 1); });
test('spear goes through the whole line', () => { for (const dt of STEPS) assert.deepEqual(rig(['spear'], [[2, 0], [4, .2], [6, 0], [8, -.2], [10, 0], [6, 3]]).tap(1, dt).hurt(), [4, 4, 4, 4, 4, 0]); });
test('boomerang hits both ways and has to be caught', () => {
  for (const dt of STEPS) {
    const g = rig(['boomerang', 'broom'], [[3, 0], [5, 0]]).tap(.2, dt), w = g.s.arms.now; assert.equal(w.away, true); g.inp.mx = -1; g.run(.7, dt); assert.equal(w.away, true); assert.ok(w.cool > 0); g.tap(.02, dt); assert.equal(g.ev('fire').length, 1); g.inp.slot = 1; g.inp.mx = 0; let t = 0; while (w.away && t < 5) { g.run(.05, dt); t += .05; } assert.ok(t < 3); assert.equal(g.ev('caught').length, 1); assert.equal(w.cool, 0); assert.deepEqual(g.hurt(), [8, 8]); g.inp.slot = 0; g.run(.05, dt).tap(.05, dt); assert.equal(g.ev('fire').length, 2);
  }
});
test('thrown weapons are out of the hand until ready, and get ready in the bag', () => { for (const id of ['ball', 'spear']) { const g = rig([id, 'broom']).tap(1 / 60), w = g.s.arms.list[0]; assert.equal(w.away, true); g.inp.slot = 1; g.run(w.wait); assert.equal(w.away, false); assert.equal(w.cool, 0); } const g = rig(['gun']).tap(.02); assert.equal(g.s.arms.now.away, false); });
test('changing weapon mid-swing waits for the swing, then changes', () => {
  const g = rig(['buster', 'gun', 'broom'], [[2, 0]]).tap(.05); g.inp.slot = 1; g.run(.02); assert.equal(g.s.arms.now.id, 'buster'); g.tap(.1); assert.equal(g.ev('fire').length, 0); g.run(.6); assert.equal(g.s.arms.now.id, 'gun'); assert.equal(g.hurt()[0] >= 5, true); assert.equal(g.ev('equip').length, 1); assert.equal(g.ev('fire').length, 1); assert.equal(g.ev('swing').length, 1);
  const h = rig(['buster', 'broom']).tap(.05); h.inp.slot = 1; h.run(.02); h.tap(.5); assert.equal(h.ev('swing').length, 2); assert.equal(h.s.ranger.act?.id ?? 'broom', 'broom'); assert.equal(h.s.arms.now.id, 'broom');
  const k = rig(['buster', 'broom']).tap(.05); k.inp.slot = 1; k.run(.02); k.inp.slot = 0; k.run(1); assert.equal(k.s.arms.now.id, 'buster'); assert.equal(k.ev('equip').length, 0); k.inp.slot = 2; k.run(.1); assert.equal(k.s.arms.now.id, 'buster');
});
test('changing to a single-shot weapon with the button held does not fire it', () => { const g = rig(['broom', 'rocket']); g.inp.down = g.inp.press = true; g.run(.2); g.inp.slot = 1; g.run(1); assert.equal(g.ev('fire').length, 0); g.inp.down = false; g.run(.1).tap(.1); assert.equal(g.ev('fire').length, 1); assert.equal(g.s.ranger.hold, -1); });
test('list entries carry sane reach and area', () => { for (const i of ITEMS) if (isWeapon(i.id)) for (let l = 1; l <= maxLevel(i.id); l++) { const w = rig([[i.id, l]]).s.arms.now; for (const k of ['cool', 'wait', 'range', 'area']) assert.ok(Number.isFinite(w[k]) && w[k] >= 0, i.id + k); assert.ok(w.range > 1); } });
test('whole rounds: no NaN, always end, repeat exactly', () => {
  for (const i of ITEMS) if (isWeapon(i.id)) for (let l = 1; l <= maxLevel(i.id); l++) {
    const go = () => { const s = new Sim(7, { active: 4, clock: 2.5 }, { weapons: [{ id: i.id, level: l }], powers: {}, demons: [] }), step = s.step.bind(s); s.step = (dt, inp) => { step(dt, inp); assert.ok([s.ranger.x, s.ranger.z, s.ranger.yaw, ...s.foes.flatMap(f => [f.x, f.y, f.z, f.vx, f.vz, f.hp]), ...s.shots.flatMap(o => [o.x, o.y, o.z, o.yaw])].every(Number.isFinite), i.id); }; play(7, BOTS.strong, null, s); assert.ok(s.done || i.id === 'airhorn', i.id); return s.result(); }; assert.deepEqual(go(), go());
  }
});
test('gear luck does not change who visits', () => { const who = id => { const s = new Sim(3, { clock: 3, active: 9 }, { weapons: [{ id, level: 1 }], powers: {}, demons: [] }), L = [], inp = { mx: 0, mz: 0, ax: -99, az: 6, down: true }; s.ranger.x = -19.5; s.ranger.z = 6; for (let i = 0; i < 1200; i++) { s.step(1 / 60, inp); L.push(...s.ev.splice(0).filter(e => e.k === 'visit').map(e => e.kind + s.foes.at(-1).x)); } return L; }; assert.deepEqual(who('paintgun'), who('spear')); assert.ok(who('spear').length > 3); });
test('stun holds an enemy still, slow makes a thief late', () => {
  const g = rig(['broom'], [[4, 0, 'raccoon']]), f = g.all[0]; f.state = 'flee'; g.s.hit(f, { dmg: 1, push: 0, stun: 1, x: 0, z: 0, src: 'airhorn' }); f.state = 'flee'; const x = f.x; g.run(.9); assert.equal(f.x, x); g.run(.5); assert.notEqual(f.x, x);
  const away = slow => { const g = rig(['broom'], [[4, 0, 'gull']]), f = g.all[0], t = g.s.turtles[0]; Object.assign(t, { state: 'crawl', x: f.x, z: 0 }); g.s.grab(f, t); if (slow) g.s.hit(f, { light: true, slow: [.5, 99], src: 'turret' }); let n = 0; while (t.state === 'held') { g.run(1 / 60); n++; } return n; }; assert.ok(Math.abs(away(true) / away(false) - 2) < .05);
});
test('a slow teen walks slower but blocks no longer', () => {
  const go = slow => { const s = new Sim(1, { first: 1e9 }); s.turtles.forEach(t => { t.wait = 1e9; }); const t = s.turtles[0], f = { id: 0, kind: 'teen', look: 0, slot: 0, x: -5, y: 0, z: 0, vx: 0, vz: 0, yaw: 0, t: 0, state: 'walk', hp: 9, target: null, held: null, flash: 0, dist: 0 }; Object.assign(t, { state: 'crawl', x: -10, z: 0, lane: 0 }); s.foes.push(f); let b = 0, at = 0; for (let i = 0; i < 1800; i++) { if (slow) { f.slow = .4; f.slowT = 1; } s.step(1 / 60, { mx: 0, mz: 0, ax: 0, az: 0 }); if (t.state === 'block') b += 1 / 60; if (i === 30) at = f.x; } return [b, at]; };
  const [a, x] = go(false), [b, y] = go(true); assert.ok(a > 7.5 && b < a + .5, `${a} ${b}`); assert.ok(y > x + .3);
});
test('a weaker slow does not make a stronger one last, and a full stomach is on its own', () => {
  const g = rig(['broom'], [[4, 0]]), f = g.all[0], h = (p, t) => g.s.hit(f, { light: true, slow: [p, t], src: 'turret' }); h(.4, 1); h(.7, 9); assert.deepEqual([f.slow, f.slowT], [.4, 1]); h(.4, 2); assert.equal(f.slowT, 2); g.run(2.1); h(.7, 1); assert.equal(f.slow, .7); h(.4, .5); assert.deepEqual([f.slow, f.slowT], [.4, .5]);
  const k = rig(['paintgun'], [[4, 0, 'raccoon']]), r = k.all[0]; r.state = 'gone'; Object.assign(r, { state: 'stand', full: .6, fullT: 20 }); k.inp.down = true; k.run(.6); k.inp.down = false; const [pace, sec] = WEAPONS.paintgun[0].shot.slow; assert.equal(r.slow, pace); k.run(sec + .5); assert.ok(!(r.slowT > 0) && r.fullT > 4);
});
test('paint does not flash or count as a hit, other light hits flash little, in real time', () => {
  const g = rig(['paintgun'], [[4, 0]]); g.inp.down = true; let on = 0; for (let i = 0; i < 60; i++) { g.run(1 / 60); on += g.all[0].flash > 0; } assert.equal(on, 0);
  const s = rig(['broom'], [[4, 0]]), f = s.all[0]; s.s.hit(f, { light: true, dmg: 0, slow: [.7, 1], paint: true, src: 'turret' }); assert.equal(s.s.stats.hits, 0); s.s.hit(f, { light: true, dmg: .1, src: 'turret' }); assert.equal(s.s.stats.hits, 1);
  let lit = 0; for (let i = 0; i < 120; i++) { s.s.hit(f, { light: true, dmg: .1, slow: [.1, 9], src: 'turret' }); s.run(1 / 60); lit += f.flash > 0; } assert.ok(lit > 5 && lit <= 24, 'frames lit ' + lit);
});
test('nothing pushes the ranger off the beach or traps them at the edge', () => {
  const B = CFG.bounds, moves = p => Math.max(...Array.from({ length: 16 }, (_, a) => { const g = rig(['broom']); Object.assign(g.s.ranger, { x: p.x, z: p.z }); g.inp.mx = Math.sin(a * Math.PI / 8); g.inp.mz = Math.cos(a * Math.PI / 8); g.run(1); return Math.hypot(g.s.ranger.x - p.x, g.s.ranger.z - p.z); }));
  for (const [x, z, r] of CFG.solids) for (let i = 0; i < 24; i++) for (const heavy of [0, 1]) { const a = i / 12 * Math.PI, g = rig(['ninja']), p = g.s.ranger; p.x = x - Math.sin(a) * 1.6; p.z = z - Math.cos(a) * 1.6; if (Math.abs(p.z) > 6.1) continue; Object.assign(g.inp, { ax: x + Math.sin(a) * 5, az: z + Math.cos(a) * 5, down: !!heavy, press: !heavy, mx: Math.sin(a), mz: Math.cos(a) }); for (let k = 0; k < 80; k++) { if (k > 28) g.inp.down = false; g.run(1 / 60); assert.ok(p.z >= B.z0 && p.z <= B.z1 && p.x >= B.x0 && p.x <= B.x1, `${p.x} ${p.z}`); } assert.ok(moves(p) > 1.5, `stuck at ${p.x} ${p.z}`); }
});
