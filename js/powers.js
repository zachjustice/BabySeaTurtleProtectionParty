// Everything that applies by itself: attack moves, turtles, beach, demons, the god and the mecha.
// Demons, god and mecha move in js/allies.js. Their numbers are here too.
import { makeDemons, stepDemons, castGod, stepGod, startMecha, moveMecha, fireMecha } from './allies.js';
// Lists hold one value per level. Metres, seconds, health.
export const POWERS = {
  dash: { dist: 4, time: .2, wait: .9 },
  jump: { reach: 4.5, time: .5, height: 1.7, r: 1.5, top: 3, dmg: 2, push: 5, wait: 1.2 }, // the landing hurts and makes thieves let go. Not a heavy hit
  dashattack: { late: .14, shot: 1.5 }, // late: seconds after a dash a click still counts. shot: damage of weapons that shoot, fired in a dash. Melee ones have their own strike
  slam: { reach: 3, time: .2, wait: 2.5, high: 2.6, r: 2.1, dmg: 3, push: 11 }, // the jump attack. reach: how far the dive can turn aside. wait: until the next jump. high: hits gulls in the air this close as it starts. Melee weapons have their own r, dmg and push
  faster: { pace: [1.25, 1.45, 1.65] },
  sprint: { near: 3, pace: 3.3, time: 1.4, rest: 6 },
  jets: { near: 5, pace: 4.5, time: 2, rest: 4, fuel: 1 }, // fuel: blasts a turtle. The ranger freeing it fills it up. Empty, it dashes if it can
  heavier: { pace: [.87, .75, .65] }, // how fast a thief moves and counts down
  bite: { after: .9, dmg: 1, push: 5, stun: 1.2 },
  // slow: [pace, seconds]
  turret: { shot: ['paint', 'pellet', 'laser'], range: [3, 3.2, 3.5], every: [1.6, 1.4, 1.3], dmg: [0, .08, .15], speed: [11, 14, 24], slow: [[.8, 1], [.8, 1], [.8, 1]], turn: 7 },
  headstart: { ahead: 2.5 },
  gopro: { each: [5, 10, 15] }, // money a turtle, before the level's multiplier
  snack: { spots: [[-14.6, -4.6], [-9.2, 4.9], [-17.2, 4.4], [-9.6, -4.3]], smell: 4.2, eat: 6, refill: 10, full: [.6, 10] }, // full: [pace, seconds] after a meal
  poison: { eat: 1.4 },
  demon: {
    leash: 4.5, // how close to the ranger they pick a fight. They finish one they started
    // near: gets this close before it attacks. hit: seconds into the attack
    melee: { speed: 3.6, near: 1.15, top: 2.4, time: .5, hit: .2, wait: 3.4, dmg: [.6, .7, .8], push: 5 },
    ranged: { speed: 3.4, near: 6, back: 3, top: 4.6, time: .5, hit: .25, wait: 3.2, dmg: [.6, .7, .8], push: 4, shot: 11 },
    flying: { speed: 4.8, near: .8, top: 9, time: .45, hit: .15, wait: 4, dmg: [.6, .7, .8], push: 5, hover: 2.4 },
  },
  god: { first: 10, wait: 55, x: 5, z: 0, arrive: 2.6, tsunami: 3.2, water: 3, leave: 2.2, wave: [[0, 4], [.25, 2], [.85, -19], [1, -23.5]], spout: .2, push: 12, each: .2, beach: 8.8, awe: .35, calm: 4 }, // awe: how fast enemies move until it has attacked. Nobody new comes until then, and `calm` seconds after. beach: hit those closer than this first
  mecha: { first: 6, wait: 45, start: 1.6, on: 15, out: 1.8, y: 1.2, speed: 9, gun: { every: .12, dmg: 1.5, push: 2, speed: 28, apart: .8, spread: .05 }, rocket: { every: .8, dmg: 9, r: 3, push: 9, speed: 13 } },
};
const TAU = Math.PI * 2, hyp = Math.hypot; export const clamp = (v, a, b) => Math.min(b, Math.max(a, v)), wrap = a => ((a + Math.PI) % TAU + TAU) % TAU - Math.PI, turn = (a, b, k) => a + clamp(wrap(b - a), -k, k), live = f => !f.safe && !f.dead;
const KEYS = ['dash', 'jump', 'god', 'mecha'], EARLY = .15; // seconds a dash or a jump can be pressed early
export class Powers {
  constructor(sim, powers, demons) {
    this.sim = sim; this.own = powers; this.demons = []; this.picks = demons;
    // [{ x, z, poison, full, cool: seconds to refill, eater: enemy or null }]
    this.traps = [];
    // ready ones have cool 0. on: seconds left while active. The screen draws one dial for each.
    // { dash: { cool, wait, on } }
    this.dials = {};
    // null, or { state: 'arrive'|'wait'|'tsunami'|'water'|'leave', t, dur, x, z, aim: [x, z], aimY: height it aims at, wave: x of the wave front }
    this.god = null; this.casts = 0;
    // null, or { state: 'start'|'on'|'out', t, dur, x, z, y, yaw, aim, vx, vz, gun, rocketT }. Replaces the ranger on screen.
    // gun and rocketT: sim.t of the last shot
    this.mecha = null; this.early = 0; // seconds a tap in the air still counts
    this.kept = {}; // sim.t until which an early dash or jump press counts
  }
  lv(id) { return this.own[id] || 0; }
  at(id, k) { return POWERS[id][k][this.lv(id) - 1]; }
  begin() { // the level is set up, nothing has moved
    const s = this.sim, C = s.C, p = s.ranger; p.y = 0; p.air = null; p.dashT = p.fall = 0; p.since = 9; p.over = false; for (const t of s.turtles) { t.sprintT = t.jetT = t.restT = 0; t.fuel = POWERS.jets.fuel; t.bitten = false; t.gunYaw = t.yaw; t.gunT = -9; t.gunWait = .3 + t.id % 3 * .4; }
    if (this.lv('headstart')) { const d = POWERS.headstart.ahead; C.nest = [C.nest[0] + d, C.nest[1]]; for (const t of s.turtles) t.x += d; }
    for (const id of KEYS) if (this.lv(id)) { const cool = POWERS[id].first || 0; this.dials[id] = { cool, wait: cool || POWERS[id].wait, on: 0 }; }
    if (this.lv('snack')) this.traps = POWERS.snack.spots.map(([x, z]) => ({ x, z, poison: !!this.lv('poison'), full: true, cool: 0, eater: null }));
    if (this.lv('demon')) this.demons = makeDemons(this);
  }
  turtlePace(t) { return t.jetT > 0 ? POWERS.jets.pace : t.sprintT > 0 ? POWERS.sprint.pace : this.lv('faster') ? this.at('faster', 'pace') : 1; } // a dash or a blast is as fast on any turtle
  foePace(f) { return (this.lv('heavier') && (f.state === 'hold' || f.state === 'away') ? this.at('heavier', 'pace') : 1) * (!this.awe ? 1 : f.held && f.held.danger > .8 ? 0 : POWERS.god.awe); } // nobody gets away with a turtle before the god has hit them
  get awe() { return !!this.god && this.god.state !== 'leave'; }
  // attack moves
  get dashing() { const p = this.sim.ranger; return !!this.lv('dashattack') && (p.dashT > 0 || p.since < POWERS.dashattack.late); }
  strikes() { return this.dashing && this.sim.ranger.act?.k !== 'dash'; } // a click now is a dash attack
  move(dt, inp) { // true when it moved the ranger itself
    const s = this.sim, p = s.ranger, on = {}; for (const id of KEYS) { on[id] = !!inp[id] && !s.done; inp[id] = false; }
    if (on.god && this.ready('god') && !this.god) castGod(this);
    if (on.mecha && this.ready('mecha') && !this.mecha) startMecha(this, inp); if (this.mecha || s.done) this.kept = {}; if (this.mecha) { moveMecha(this, dt, inp); return true; }
    for (const id of ['dash', 'jump']) { if (on[id] && this.dials[id]) this.kept[id] = s.t + EARLY; on[id] = this.kept[id] >= s.t - 1e-6 && this.ready(id); }
    if (on.jump && !p.air && !p.y) this.leave(inp); else if (on.dash && !p.air?.dive) this.rush(inp); if (p.air) { this.fly(dt, inp); return true; }
    if (p.y > 0) p.y = Math.max(0, p.y - p.fall * dt); p.since += dt; if (!(p.dashT > 0)) return false; p.since = 0;
    const D = POWERS.dash, at = t => { const u = 1 - Math.max(0, t) / D.time; return D.dist * (1.5 * u - .5 * u * u); }, go = at(p.dashT - dt) - at(p.dashT), x = p.x + this.dir[0] * go, z = p.z + this.dir[1] * go, B = s.C.bounds; if (p.over) { p.x = clamp(x, B.x0, B.x1); p.z = clamp(z, B.z0, B.z1); s.clear(p, dt); } else this.glide(go); p.moved += go; // fastest at the start
    p.dashT = Math.max(0, p.dashT - dt);
    p.vx = this.dir[0] * s.C.run; p.vz = this.dir[1] * s.C.run; const ax = inp.ax - p.x, az = inp.az - p.z; if (hyp(ax, az) > .15) p.yaw = turn(p.yaw, Math.atan2(ax, az), 22 * dt); return true;
  }
  ready(id) { return this.dials[id]?.cool === 0; }
  spend(id, on) { const d = this.dials[id]; d.cool = d.wait = POWERS[id].wait; d.on = on; }
  drop() { const p = this.sim.ranger; p.act = p.next = null; p.hold = -1; } // forget a swing or a charge
  forget() { this.kept = {}; this.early = this.sim.arms.tap = 0; } // no kept press goes on after a pause
  glide(go) { // a dash on the ground, in small steps: slides along solid things as walking does, never further than the step, and stops where it would end deeper in one
    const s = this.sim, p = s.ranger, { bounds: B, solids } = s.C, n = Math.ceil(go / .05), step = go / n, deep = () => Math.max(0, ...solids.map(([x, z, r]) => r + .3 - hyp(p.x - x, p.z - z)));
    for (let i = 0; i < n; i++) { const { x, z } = p, was = deep(); p.x = clamp(x + this.dir[0] * step, B.x0, B.x1); p.z = clamp(z + this.dir[1] * step, B.z0, B.z1); s.clear(p); const d = hyp(p.x - x, p.z - z), k = step / d; if (k < 1) { p.x = x + (p.x - x) * k; p.z = z + (p.z - z) * k; } if (deep() > was + .002) { p.x = x; p.z = z; return; } }
  }
  stand(x, z) { // nearest spot the ranger can stand on
    const { bounds: B, solids } = this.sim.C; for (let i = 0; i < 6; i++) { x = clamp(x, B.x0, B.x1); z = clamp(z, B.z0, B.z1); let ok = true; for (const [sx, sz, r] of solids) { const dx = x - sx, dz = z - sz, d = hyp(dx, dz), q = r + .301; if (d >= q - .001) continue; ok = false; if (d > .001 && i < 3) { x = sx + dx / d * q; z = sz + dz / d * q; } else z = sz - Math.sign(sz) * Math.sqrt(q * q - dx * dx); } if (ok) break; } return [x, z];
  }
  rush(inp) { // in a jump it ends the jump, and the ranger comes down over the dash
    const p = this.sim.ranger, m = hyp(inp.mx, inp.mz) > .01, a = m ? Math.atan2(inp.mx, inp.mz) : p.yaw; this.dir = [Math.sin(a), Math.cos(a)]; this.drop(); this.kept = {}; if (p.air) { p.air = p.way = null; p.over = true; p.fall = p.y / POWERS.dash.time; if (this.sim.arms.melee) this.early = 0; }
    p.dashT = POWERS.dash.time; this.spend('dash', p.dashT); this.sim.emit('dash', { x: p.x, z: p.z });
  }
  leave(inp) { // a jump. No method has the name of a button: sim.powers.god and .mecha say what is active
    const J = POWERS.jump, p = this.sim.ranger; this.drop(); this.kept = {}; p.over = false; p.way = null; p.dashT = 0; p.since = 9; this.leap(inp, J.reach, J.time); this.spend('jump', J.time); this.sim.emit('jump', { x: p.x, z: p.z });
  }
  leap(inp, reach, time) { const p = this.sim.ranger, dx = inp.ax - p.x, dz = inp.az - p.z, d = hyp(dx, dz) || 1, k = Math.min(1, reach / d), [x1, z1] = this.stand(p.x + dx * k, p.z + dz * k); p.air = { t: 0, dur: time, x0: p.x, z0: p.z, x1, z1 }; p.vx = (x1 - p.x) / time; p.vz = (z1 - p.z) / time; if (d > .15) p.yaw = Math.atan2(dx, dz); }
  // air: { t, dur, x0, z0, x1, z1, and in a jump attack: dive: true, y0, hit: those it has hit }
  fly(dt, inp) {
    const J = POWERS.jump, D = POWERS.slam, p = this.sim.ranger, C = this.sim.C; if (inp.press && this.lv('slam') && !p.air.dive) { inp.press = false; p.used = true; const y0 = p.y; this.leap(inp, D.reach, D.time); p.air.dive = true; p.air.y0 = y0; p.air.hit = new Set(); this.sim.arms.was = inp.down; this.dials.jump.cool = this.dials.jump.wait = D.wait; this.sim.emit('jumpattack', { x: p.x, z: p.z });
      for (const f of [...this.sim.foes]) if (f.y > 2 && f.y < p.y + 3 && hyp(f.x - p.x, f.z - p.z) < D.high) { p.air.hit.add(f); this.sim.hit(f, { dmg: this.sim.arms.moves().dive?.dmg || D.dmg, push: D.push, x: p.x, z: p.z, heavy: true, src: 'slam' }); } }
    const a = p.air, u = Math.min(1, (a.t += dt) / a.dur), v = a.dive ? u * u : u; p.x = a.x0 + (a.x1 - a.x0) * v; p.z = a.z0 + (a.z1 - a.z0) * v; p.y = a.dive ? a.y0 * (1 - v) + .5 * Math.sin(Math.min(1, u * 1.6) * Math.PI) * (1 - u) : Math.sin(u * Math.PI) * J.height; p.moved += hyp(p.vx, p.vz) * dt; if (u < 1) return;
    const S = a.dive ? { ...D, ...this.sim.arms.moves().dive } : J; p.air = null; p.y = p.vx = p.vz = 0; this.sim.emit('land', { x: p.x, z: p.z, r: S.r, attack: !!a.dive, id: this.sim.arms.now.id });
    for (const f of [...this.sim.foes]) if (!a.hit?.has(f) && f.y <= J.top && hyp(f.x - p.x, f.z - p.z) < S.r + C[f.kind].r) this.sim.hit(f, { dmg: S.dmg, push: S.push, x: p.x, z: p.z, heavy: !!a.dive, src: a.dive ? 'slam' : 'jump' });
  }
  use(dt, inp) { // true when it took over the attack buttons
    const m = this.mecha, A = this.sim.arms; if (!m && !this.sim.ranger.air) { if (this.early > 0) { this.early = 0; inp.press = true; } return false; }
    const tap = inp.press || !m && inp.down && !A.was; if (m) fireMecha(this, dt, inp); // in the air or stepping out, a tap is kept for the landing. A button held in the mecha counts as a tap after it
    this.early = m && m.state !== 'out' ? 0 : tap ? .5 : this.early - dt; A.was = !m && inp.down; inp.press = false; return true;
  }
  step(dt, inp) {
    const s = this.sim, p = s.ranger; for (const id in this.dials) { const d = this.dials[id]; if (id === 'mecha' && this.mecha) continue; d.cool = Math.max(0, d.cool - dt); d.on = id === 'dash' ? p.dashT : id === 'jump' ? (p.air ? p.air.dur - p.air.t : 0) : d.on; }
    if (this.god) stepGod(this, dt); if (this.demons.length) stepDemons(this, dt); if (this.traps.length) this.bait(dt); for (const t of s.turtles) this.turtle(t, dt);
  }
  // turtles
  turtle(t, dt) {
    const s = this.sim, walks = t.state === 'crawl' || t.state === 'block';
    if (this.lv('bite') && t.state === 'held' && !t.bitten && t.t >= POWERS.bite.after) { const B = POWERS.bite, f = t.by; t.bitten = true; s.emit('bite', { x: t.x, z: t.z }); s.hit(f, { dmg: B.dmg, push: B.push, stun: B.stun, x: t.x, z: t.z, src: 'bite' }); return; }
    const run = this.lv('jets') && (t.jetT > 0 || t.fuel > 0) ? 'jets' : this.lv('sprint') ? 'sprint' : null, k = run === 'jets' ? 'jetT' : 'sprintT';
    if (run) { const S = POWERS[run]; if (t[k] > 0) t[k] = t.state === 'crawl' ? Math.max(0, t[k] - dt) : 0; else if (t.restT > 0) t.restT = Math.max(0, t.restT - dt); else if (t.state === 'crawl' && s.foes.some(f => live(f) && hyp(f.x - t.x, f.z - t.z) < S.near)) { t[k] = S.time; t.restT = S.rest; if (run === 'jets') t.fuel--; } }
    if (this.lv('turret')) this.gun(t, dt, walks);
  }
  freed(t, src) { const own = src !== 'bite' && src !== 'demon'; t.fuel = own ? POWERS.jets.fuel : 0; t.restT = own ? 0 : POWERS.sprint.rest; }
  gun(t, dt, walks) {
    const s = this.sim, G = POWERS.turret; let best = null, b = this.at('turret', 'range'); t.gunWait -= dt; if (walks) for (const f of s.foes) if (live(f) && f.y <= 4.6) { const d = hyp(f.x - t.x, f.z - t.z); if (d < b) { b = d; best = f; } }
    const want = best ? Math.atan2(best.x - t.x, best.z - t.z) : t.yaw; t.gunYaw = turn(t.gunYaw, want, G.turn * dt); if (!best || t.gunWait > 0 || Math.abs(wrap(want - t.gunYaw)) > .15) return;
    t.gunWait = this.at('turret', 'every') * (.85 + s.r2() * .3); t.gunT = s.t; const speed = this.at('turret', 'speed'); s.shoot({ kind: this.at('turret', 'shot'), src: 'turret', x: t.x, z: t.z, y: .5, yaw: want, r: .1, speed, life: (this.at('turret', 'range') + 1) / speed, dmg: this.at('turret', 'dmg'), slow: this.at('turret', 'slow'), light: true });
  }
  // snacks. An enemy goes 'in' to 'lure' (walks to the bait) to 'eat', then hunts again or, poisoned, leaves.
  bait(dt) {
    const s = this.sim, S = POWERS.snack, gulls = Math.max(this.lv('snack'), this.lv('poison')) > 1; for (const T of this.traps) {
      if (T.eater && !(live(T.eater) && T.eater.bait === T && (T.eater.state === 'lure' || T.eater.state === 'eat'))) T.eater = null;
      if (!T.full && !T.eater && (T.cool = Math.max(0, T.cool - dt)) === 0) T.full = true; if (!T.full || T.eater) continue;
      let b = S.smell; for (const f of s.foes) if (live(f) && f.state === 'in' && !f.fed && (f.kind === 'raccoon' || f.kind === 'gull' && gulls)) { const d = hyp(f.x - T.x, f.z - T.z); if (d < b) { b = d; T.eater = f; } }
      if (T.eater) { const f = T.eater; f.state = 'lure'; f.t = 0; f.target = null; f.bait = T; }
    }
  }
  eats(f) { return f.state === 'lure' || f.state === 'eat'; }
  eat(f, dt) { // stands in for do_gull and do_raccoon
    const s = this.sim, S = POWERS.snack, T = f.bait, gull = f.kind === 'gull', bad = T.poison && this.lv('poison') >= (gull ? 2 : 1); f.t += dt; s.slide(f, dt); if (gull) f.y += (.35 - f.y) * Math.min(1, 3.5 * dt);
    if (f.state === 'lure') { const d = hyp(T.x - f.x, T.z - f.z); if (d > .6) s.go(f, T.x, T.z, gull ? 4 : s.C.raccoon.run, dt); else if (!gull || f.y < .6) { f.state = 'eat'; f.t = 0; T.full = false; T.cool = S.refill; s.emit('eat', { x: T.x, z: T.z, kind: f.kind, poison: bad }); } return; }
    if (f.t < (bad ? POWERS.poison.eat : S.eat)) return; f.fed = true; f.t = 0; f.state = 'in'; [f.full, f.fullT] = S.full; if (bad) s.hit(f, { dmg: f.hp, push: 1.5, x: T.x, z: T.z, src: 'poison' });
  }
  bonus(saved) { return this.lv('gopro') ? this.at('gopro', 'each') * saved : 0; } // live-stream money
}
