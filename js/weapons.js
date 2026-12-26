// What each weapon does. sim.arms owns the weapon in hand.
// WEAPONS[id]: one spec per level. A spec is one of these:
//   combo + heavy: a melee weapon. combo: three hits, used in turn once Combo attack is owned. Before that only the first.
//   once: the only hit before Combo attack, when it isn't the first of the three. The broom's is CFG.swat. dash: the dash attack. dive: the jump attack, { r, dmg, push }.
//   shot: passed to sim.shoot(). horn: { r, stun, push }.
// time from to sweep: seconds. half: radians each side. reach ahead radius: metres. push: m/s. wait: seconds between uses.
// A hit is a sweep (half, reach) or a smash (hit, ahead, radius), or only a lunge. link: when the next hit may start. big: counts as a heavy hit.
// style: how the screen shows it, 'cut', 'spin', 'smash' or 'thrust'. step: { dist, from, to } the ranger steps in.
// lunge: { dist, from, to, wide } the same, and cuts everyone within `wide`. In a dash attack with style 'cut' they are hit once the sweep is halfway, in front. fling: { t, dmg, push } crash after a hit.
// wave: { r, dmg, push } ring around a heavy hit. auto: hold to fire. spread: radians.
// land: [min, max] metres, flies to the aim point. away: the hands are empty while it reloads.
import { POWERS } from './powers.js';
const step = (dist, from = .02, to = .14) => ({ dist, from, to });
const strike = (dist, wide, dmg, push, o) => ({ time: .4, link: .24, from: .03, to: .19, sweep: .12, style: 'thrust', dmg, push, lunge: { dist, from: .02, to: .16, wide }, ...o });
const shovel = (dmg, heavy, reach) => { const cut = { time: .34, link: .23, from: .05, to: .19, sweep: .12, half: 1.15, reach, dmg, push: 3.5, style: 'cut', step: step(.4) }; return {
  once: { ...cut, push: 6 },
  combo: [cut, { ...cut, step: step(.55) }, { time: .62, link: .46, hit: .17, ahead: 1.5, radius: 2.1, dmg: dmg * 2.5, push: 13, style: 'smash', big: true, step: step(.7, .04, .17) }],
  dash: strike(2.4, 1, dmg * 1.6, 6), dive: { r: 2.3, dmg: 2 + dmg * 1.4, push: 11 }, heavy: { charge: .45, time: .52, hit: .12, ahead: 1.4, radius: 1.9, dmg: heavy, push: 12 },
}; };
const horn = (r, stun, wait) => ({ wait, horn: { r, stun, push: 2.5 } });
export const WEAPONS = {
  broom: [{ combo: [
    { time: .34, link: .25, from: .05, to: .19, sweep: .12, half: 1.15, reach: 2.15, dmg: 1, push: 3, style: 'cut', step: step(.35) },
    { time: .34, link: .25, from: .05, to: .19, sweep: .12, half: 1.15, reach: 2.15, dmg: 1, push: 3, style: 'cut', step: step(.4) },
    { time: .6, link: .44, from: .12, to: .36, sweep: .22, half: 2.6, reach: 2.7, dmg: 2, push: 12, style: 'spin', big: true, step: step(.6, .05, .25) },
  ], dash: strike(2.4, .95, 2, 6), dive: { r: 2.1, dmg: 3, push: 11 } }],
  shovel: [shovel(1.5, 4.5, 2.2), shovel(2, 6, 2.25), shovel(3, 8, 2.3)],
  hammer: [{ fling: { t: .4, dmg: 3, push: 7 }, once: { time: .66, from: .17, to: .38, sweep: .19, half: 1.25, reach: 2.45, dmg: 4, push: 14, style: 'cut' }, combo: [
    { time: .66, link: .46, from: .17, to: .38, sweep: .19, half: 1.25, reach: 2.45, dmg: 4, push: 5, still: .85, style: 'cut', step: step(.4, .1, .3) },
    { time: .62, link: .44, from: .14, to: .35, sweep: .19, half: 1.25, reach: 2.45, dmg: 4, push: 5, still: .85, style: 'cut', step: step(.5, .08, .28) },
    { time: .84, link: .66, hit: .28, ahead: 1.7, radius: 2.6, dmg: 9, push: 18, style: 'smash', big: true, step: step(.8, .06, .27) },
  ], dash: strike(2.6, 1.25, 6, 8, { time: .5, link: .34, to: .24, sweep: .17, style: 'cut' }), dive: { r: 2.8, dmg: 7, push: 17 }, heavy: { charge: .6, time: .8, hit: .24, ahead: 1.6, radius: 2.3, dmg: 9, push: 18 } }],
  ninja: [{ combo: [
    { time: .3, link: .19, from: .03, to: .17, sweep: .1, half: 1.6, reach: 2.4, dmg: 3, push: 4, style: 'cut', lunge: { dist: 1.9, from: .02, to: .14, wide: .9 } },
    { time: .3, link: .19, from: .03, to: .17, sweep: .1, half: 1.6, reach: 2.4, dmg: 3, push: 4, style: 'cut', lunge: { dist: 1.9, from: .02, to: .14, wide: .9 } },
    { time: .5, link: .36, from: .08, to: .24, sweep: .13, half: 2.6, reach: 2.7, dmg: 6, push: 9, style: 'spin', big: true, lunge: { dist: 3.2, from: .06, to: .2, wide: 1.2 } },
  ], dash: strike(4, 1.2, 5, 4, { time: .36, link: .22 }), dive: { r: 2.4, dmg: 5, push: 9 }, heavy: { charge: .4, time: .46, hit: .08, ahead: 0, radius: 0, dmg: 7, push: 4, lunge: { dist: 5.5, from: .08, to: .26, wide: 1.2 } } }],
  buster: [{ combo: [
    { time: .46, link: .33, from: .09, to: .27, sweep: .16, half: 1.5, reach: 3.5, dmg: 5, push: 5, still: .75, style: 'cut', step: step(.5, .04, .22) },
    { time: .46, link: .33, from: .09, to: .27, sweep: .16, half: 1.5, reach: 3.5, dmg: 5, push: 5, still: .75, style: 'cut', step: step(.6, .04, .22) },
    { time: .64, link: .5, from: .14, to: .38, sweep: .22, half: 2.4, reach: 4, dmg: 9, push: 13, style: 'spin', big: true, step: step(.8, .06, .3) },
  ], dash: strike(3, 1.6, 8, 8, { time: .48, link: .32, to: .24, sweep: .16, style: 'cut' }), dive: { r: 3.4, dmg: 9, push: 14 }, heavy: { charge: .7, time: .9, hit: .24, ahead: 2.2, radius: 2.7, dmg: 16, push: 16, wave: { r: 5.2, dmg: 5, push: 11 } } }],
  airhorn: [horn(3.2, 1.8, 6), horn(4.2, 2.6, 5.5), horn(5.5, 3.5, 5)],
  paintgun: [{ wait: .12, auto: true, spread: .06, shot: { kind: 'paint', speed: 15, life: .6, r: .2, dmg: .1, light: true, slow: [.3, 4] } }],
  gun: [
    { wait: .36, shot: { kind: 'bullet', speed: 32, life: .22, r: .12, dmg: 2, push: 4 } },
    { wait: .1, auto: true, spread: .05, shot: { kind: 'bullet', flinch: 1, speed: 36, life: .195, r: .15, dmg: 1.7, push: 3 } },
  ],
  rocket: [{ wait: 3.5, shot: { kind: 'rocket', speed: 19, life: .85, r: .25, blast: { r: 3.4, dmg: 10, push: 14 } } }],
  ball: [{ wait: 1.7, away: true, shot: { kind: 'ball', speed: 13, life: .8, r: .35, dmg: 1, push: 4, bounce: 3, again: true } }],
  spear: [{ wait: 1.2, away: true, shot: { kind: 'spear', speed: 21, life: .68, r: .3, dmg: 4, push: 4, pierce: Infinity } }],
  // wait is a guess for the dial. It is ready when caught.
  boomerang: [{ wait: 1.2, away: true, shot: { kind: 'boomerang', speed: 13, out: .55, r: .4, dmg: 4, push: 3, back: true } }],
  fireball: [{ wait: 1.8, land: [1, 11], shot: { kind: 'fireball', speed: 14, r: .25, blast: { r: 2.1, dmg: 2.5, push: 8 } } }],
};
const spec = w => WEAPONS[w.id][w.level - 1], hyp = Math.hypot, clamp = (v, a, b) => Math.min(b, Math.max(a, v));
const COMBO = .6, MUZZLE = .4, EARLY = .15; // seconds a combo waits, metres ahead a shot starts, seconds a tap can be early
export class Arms {
  constructor(sim, weapons) {
    this.sim = sim; this.i = 0; this.want = null; this.tap = 0; this.was = false; this.rest = 0; this.n = -1; this.list = []; sim.ranger.shotAt = -9;
    this.list = weapons.map(w => { const e = { ...w, cool: 0, wait: spec(w).wait || 0, range: 0, area: 0, away: false }; this.size(e); return e; });
  }
  get now() { return this.list[this.i]; }
  // list: { id, level, cool, wait, range, area, away }. cool: seconds left, 0 is ready. wait: the full wait. range: how far it reaches. area: blast or swing radius. away: thrown, not in the hand.
  size(w) {
    const S = spec(w), s = S.shot; if (S.horn) { w.range = w.area = S.horn.r; return; } if (s) { w.range = S.land ? S.land[1] : s.speed * (s.out || s.life); w.area = s.blast ? s.blast.r : 0; return; }
    const { swat, heavy } = this.movesOf(w); w.range = (swat.reach || swat.ahead + swat.radius) + (swat.lunge ? swat.lunge.dist : 0); w.area = heavy.wave ? heavy.wave.r : heavy.lunge ? heavy.lunge.wide : heavy.radius;
  }
  // mid-swing it waits for the swing to end
  pick(i) { if (i === this.i) { this.want = null; return false; } if (!this.list[i]) return false; const p = this.sim.ranger; p.hold = -1; p.next = null; this.tap = 0; this.want = i; if (!p.act) this.swap(); return true; }
  swap() { const p = this.sim.ranger; this.i = this.want; this.want = null; this.rest = 0; this.n = -1; if (!this.melee) { p.hold = -1; p.next = null; } else this.tap = 0; this.sim.emit('equip', { id: this.now.id, slot: this.i }); }
  get melee() { const S = spec(this.now); return !S.shot && !S.horn; }
  get third() { return this.combos && this.rest > 0 && this.n === 1; } // the next hit is the big one
  get combos() { return !!this.sim.powers?.lv('combo'); }
  // swat: the hit going on now, or the first. heavy, dash, dive: the rest of the weapon
  moves() { return this.movesOf(this.now); }
  movesOf(w) { const S = spec(w), C = this.sim.C, L = S.combo; if (!L) return { swat: C.swat, heavy: C.heavy }; return { swat: this.combos ? L[(w === this.now && this.sim.ranger.act?.combo) || 0] : S.once || (w.id === 'broom' ? C.swat : L[0]), heavy: S.heavy || C.heavy, dash: S.dash, dive: S.dive }; }
  // the numbers of one swing
  of(a) { return this.movesOf(this.now)[a.k]; }
  // a swing starts
  // A dash attack takes the place of the first or second hit, so the combo goes on from there.
  begin(a) { if (!this.combos) return; if (a.k === 'swat') { a.combo = this.n = this.rest > 0 ? (this.n + 1) % spec(this.now).combo.length : 0; a.side = this.sim.ranger.side = a.combo % 2 ? -1 : 1; } else this.n = a.k === 'dash' ? (this.rest > 0 ? (this.n + 1) % 3 : 0) : -1; this.size(this.now); }
  // true when it handled the input itself, so the ranger doesn't swing
  use(dt, inp) {
    const p = this.sim.ranger, w = this.now, S = spec(w), tap = inp.press || inp.down && !this.was; this.was = inp.down;
    if (this.want != null && tap) this.tap = EARLY; if (this.melee) return false;
    inp.press = false; p.hold = -1; p.next = null; if (tap) this.tap = EARLY;
    if (w.cool > 0 || !(this.tap > 0 || S.auto && inp.down)) return true; this.tap = 0; this.fire(w, S, inp); return true;
  }
  aim(inp) { const p = this.sim.ranger, dx = inp.ax - p.x, dz = inp.az - p.z, d = hyp(dx, dz); return [d > .15 ? Math.atan2(dx, dz) : p.yaw, d]; }
  fire(w, S, inp) {
    const sim = this.sim, p = sim.ranger, [yaw, d] = this.aim(inp); p.yaw = yaw; w.cool = w.wait;
    if (S.horn) { const { r, stun, push } = S.horn; sim.emit('horn', { x: p.x, z: p.z, r }); for (const f of sim.foes) if (!f.safe && f.y <= 4.6 && hyp(f.x - p.x, f.z - p.z) < r + sim.C[f.kind].r) sim.hit(f, { dmg: 0, x: p.x, z: p.z, push, stun, src: w.id }); }
    else {
      const k = sim.powers.dashing ? POWERS.dashattack.shot : 1, o = { ...S.shot, dmg: (S.shot.dmg || 0) * k, ...(S.shot.blast && { blast: { ...S.shot.blast, dmg: S.shot.blast.dmg * k } }), src: w.id, x: p.x + Math.sin(yaw) * MUZZLE, z: p.z + Math.cos(yaw) * MUZZLE, yaw: yaw + (S.spread ? (sim.r2() - .5) * 2 * S.spread : 0) };
      if (S.land) o.life = (clamp(d, ...S.land) - MUZZLE) / o.speed; const s = sim.shoot(o); if (s.back) w.shot = s; w.away = !!S.away;
    }
    p.shotAt = sim.t;
  }
  lunge(dt, inp) {
    const sim = this.sim, p = sim.ranger, a = p.act, M = a && this.of(a), L = M && (M.lunge || this.combos && M.step); if (!L) return;
    if (a.yaw == null) { a.yaw = this.aim(inp)[0]; a.x = p.x; a.z = p.z; if (a.k === 'heavy') a.fired = true; } if (a.t < L.to) p.yaw = a.yaw;
    const k = t => clamp((t - L.from) / (L.to - L.from), 0, 1), go = (k(a.t + dt) - k(a.t)) * L.dist, n = Math.ceil(go / .2), near = a.near ??= new Set(), heavy = a.k === 'heavy' || !!M.big, B = sim.C.bounds;
    for (let i = 0; i < n; i++) {
      if (!L.wide && sim.foes.some(f => !f.safe && f.y < 2.5 && hyp(f.x - p.x, f.z - p.z) < 1.1 && (f.x - p.x) * Math.sin(a.yaw) + (f.z - p.z) * Math.cos(a.yaw) > 0)) break; // a step stops short of whoever is ahead
      p.x = clamp(p.x + Math.sin(a.yaw) * go / n, B.x0, B.x1); p.z = clamp(p.z + Math.cos(a.yaw) * go / n, B.z0, B.z1);
      sim.clear(p);
      if (L.wide) for (const f of sim.foes) if (!a.hit.has(f) && !f.safe && f.y <= 2.5 && hyp(f.x - p.x, f.z - p.z) < L.wide + sim.C[f.kind].r) near.add(f);
    }
    if (a.k === 'dash' && M.style === 'cut' && a.t + dt < M.from + M.sweep / 2) return; // the weapon isn't there yet
    for (const f of near) if (!f.safe) { a.hit.add(f); sim.hit(f, { dmg: M.dmg, x: a.x, z: a.z, push: M.push, heavy, src: this.now.id }); this.struck(f, M); } near.clear();
  }
  // after each swing hit
  struck(f, M) { const F = spec(this.now).fling; if (F && (M.big || !this.combos || M === this.moves().heavy)) f.fling = { ...F, src: this.now.id, x: f.x, z: f.z, hit: new Set([f]) }; }
  // a flung enemy hurts each enemy it runs into once. Those are pushed, not flung, so it ends there.
  crash(f, dt) {
    const F = f.fling, sim = this.sim, vx = f.x - F.x, vz = f.z - F.z, L = vx * vx + vz * vz;
    for (const o of sim.foes) { if (F.hit.has(o) || o.safe || o.dead || Math.abs(o.y - f.y) > 2) continue; const u = L ? clamp(((o.x - F.x) * vx + (o.z - F.z) * vz) / L, 0, 1) : 0, x = F.x + vx * u, z = F.z + vz * u; if (hyp(o.x - x, o.z - z) > sim.C[f.kind].r + sim.C[o.kind].r + .1) continue; F.hit.add(o); if (o.fling) o.fling.hit.add(f); sim.emit('crash', { x: (o.x + x) / 2, z: (o.z + z) / 2 }); sim.hit(o, { dmg: F.dmg, x, z, push: F.push, src: F.src }); }
    F.x = f.x; F.z = f.z; F.t -= dt; if (F.t <= 0 || f.dead) f.fling = null;
  }
  // the ring around a heavy hit, for those the blade missed
  wave(a, S) { const sim = this.sim, p = sim.ranger, W = S.wave, x = p.x + Math.sin(p.yaw) * S.ahead, z = p.z + Math.cos(p.yaw) * S.ahead; a.waved = true; sim.emit('boom', { x, z, r: W.r, src: this.now.id }); for (const f of sim.foes) if (!a.hit.has(f) && !f.safe && f.y <= 2.5 && hyp(f.x - x, f.z - z) < W.r + sim.C[f.kind].r) { a.hit.add(f); sim.hit(f, { dmg: W.dmg, x, z, push: W.push, heavy: true, src: this.now.id }); } }
  step(dt) {
    const sim = this.sim, a = sim.ranger.act; if (a) { this.rest = COMBO; const H = this.moves().heavy; if (a.k === 'heavy' && a.fired && !a.waved && H.wave) this.wave(a, H); } else { this.rest -= dt; if (this.want != null) this.swap(); }
    if (this.want == null && this.tap > 0) this.tap -= dt; for (const f of sim.foes) if (f.fling) this.crash(f, dt);
    for (const w of this.list) { if (w.cool > 0) w.cool = w.cool - dt > 1e-6 ? w.cool - dt : 0; if (w.shot) { if (sim.shots.includes(w.shot)) w.cool = Math.max(w.cool, .05); else { w.shot = null; w.cool = 0; } } if (w.away) w.away = w.cool > 0; }
  }
}
