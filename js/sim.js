// Game rules. No graphics or DOM, so tools/ can simulate rounds.
// Metres. x: dunes to sea. z: along the shore. yaw 0 faces +z.
import { shore } from './terrain.js';
import { Arms } from './weapons.js';
import { Powers } from './powers.js';
import { makeShot, stepShots } from './shots.js';
export const CFG = {
  // one line of turtles. apart: seconds from one to the next. path: how far up or down the beach it heads, how much it winds, how loose it is, metres between two that wait
  turtles: 12, apart: 2, path: { off: 1.8, wind: .5, loose: .35, space: .85 }, crawl: .5, hurry: 1.35, nest: [-16.3, -.4],
  // while clock is 0, level 1: slower turtles, just as close together. One visitor at a time needs that long to take enough of them from a player who does nothing
  early: { apart: 3.5, crawl: .3 },
  run: 5.6, runCharging: 3.1, runSwinging: 4.2, accel: 16,
  swat: { time: .34, from: .05, to: .19, sweep: .12, half: 1.15, reach: 2.15, dmg: 1 },
  heavy: { charge: .45, time: .52, hit: .12, ahead: 1.35, radius: 1.85, rest: 2.5, dmg: 3 },
  gull: { fly: 6.5, dive: 1.75, from: 4.2, reach: .8, hold: 2, r: .55, hp: 1 },
  raccoon: { warn: .4, run: 3.6, circle: 3.3, ring: 1.55, hold: 2.6, away: 2.9, r: .45, hp: 1 },
  teen: { walk: 2.1, hp: 3, r: .4, bored: 8, spots: [[-4.4, -5.1], [-5.9, -5.1], [-5.2, -3.8]] },
  // gap: seconds between visitors
  active: 1, first: 4, gap: () => .3,
  order: ['gull', 'raccoon', 'teen', 'gull', 'raccoon', 'gull', 'teen', 'raccoon', 'gull', 'gull', 'teen', 'raccoon'],
  // clock: seconds from one visitor to the next, however fast you beat them. 0 waits for the last one to go, then `gap`.
  clock: 0, pass: 6, pay: { turtle: 25, bonus: 120, bonusAt: 11, heavy: 5, scale: 1 },
  bounds: { x0: -19.5, x1: 1.3, z0: -6.1, z1: 6.1 },
  solids: [[-6, -6.1, .2], [-7, -5.35, .5], [-3.75, -5.75, .5], [-12.6, 5.3, .8], [-7.4, 6.3, .4], [-6.2, 6.5, .4], [-10.2, -5.9, .6], [-17.1, -3.1, .55]],
};
const TAU = Math.PI * 2, clamp = (v, a, b) => Math.min(b, Math.max(a, v)), wrap = a => ((a + Math.PI) % TAU + TAU) % TAU - Math.PI, turn = (a, b, k) => a + clamp(wrap(b - a), -k, k), hyp = Math.hypot;
export const rng = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
export class Sim {
  // gear comes from loadout() in player.js
  constructor(seed = 1, cfg = {}, gear = { weapons: [{ id: 'broom', level: 1 }], powers: {}, demons: [] }, level = 1, round = 0) {
    const C = this.C = { ...CFG, ...(cfg.clock ? {} : CFG.early), ...cfg }; this.r = rng(seed); this.t = 0; this.ev = []; this.done = false; this.over = 0; this.gone = 0;
    this.ranger = { x: -13.2, z: 2.2, vx: 0, vz: 0, yaw: Math.PI / 2, act: null, side: 1, hold: -1, next: null, moved: 0 };
    const W = C.path, lane = (this.r() * 2 - 1) * W.off; this.bend = this.r() * TAU;
    this.turtles = Array.from({ length: C.turtles }, (_, i) => ({ id: i, x: C.nest[0] + (this.r() - .5) * .2, z: C.nest[1] + ([-.4, 0, .4][i % 3]), y: 0, vy: 0, yaw: Math.PI / 2, lane: lane + (this.r() * 2 - 1) * W.loose, state: 'nest', wait: 1 + i * C.apart, t: 0, dist: 0, danger: 0, boost: 0, by: null }));
    this.foes = []; this.next = C.first; this.n = 0; this.teens = 0;
    // r2: luck for gear, so gear doesn't change who visits
    this.level = level; this.round = round; this.r2 = rng(seed + 7919); this.shots = []; this.shotN = 0; this.stats = { hits: 0, defeated: 0, by: {} };
    this.arms = new Arms(this, gear.weapons); this.powers = new Powers(this, gear.powers, gear.demons); this.powers.begin();
  }
  emit(k, o = {}) { this.ev.push({ k, ...o }); }
  get saved() { return this.turtles.filter(t => t.state === 'sea').length; }
  get lost() { return this.turtles.filter(t => t.state === 'lost').length; }
  pay() { // lines: what the stats screen lists
    const s = this.saved, P = this.C.pay, k = v => Math.round(v * P.scale), federal = s * k(P.turtle), state = k(s >= P.bonusAt ? P.bonus : 0), priv = this.gone * k(P.heavy), live = k(this.powers.bonus(1)), stream = s * live, L = [{ id: 'federal', label: 'Federal grant', note: `$${k(P.turtle)} per turtle`, amount: federal }, { id: 'state', label: 'State grant', note: `$${k(P.bonus)} for ${P.bonusAt} or more`, amount: state }, { id: 'private', label: 'Private donors', note: `$${k(P.heavy)} per heavy hit`, amount: priv }];
    if (this.powers.lv('gopro')) L.push({ id: 'stream', label: 'Live-stream', note: `$${live} per turtle`, amount: stream }); return { federal, state, private: priv, stream, lines: L, total: federal + state + priv + stream };
  }
  // what a level hands back. finishLevel() in player.js takes it.
  result() { const s = this.saved; return { round: this.round, level: this.level, passed: s >= this.C.pass, turtles: this.turtles.length, saved: s, lost: this.lost, time: this.t, hits: this.stats.hits, defeated: this.stats.defeated, by: { ...this.stats.by }, pay: this.pay() }; }
  free(t) { return (t.state === 'crawl' || t.state === 'block') && t.x < shore(t.z) - 1.4 && !this.foes.some(f => f.target === t && f.kind !== 'teen'); }
  step(dt, inp) {
    this.t += dt; if (inp.slot != null) { this.arms.pick(inp.slot); inp.slot = null; }
    if (!this.powers.move(dt, inp)) this.move(dt, inp); if (!this.powers.use(dt, inp) && !this.arms.use(dt, inp)) this.swing(dt, inp); this.arms.step(dt); this.powers.step(dt, inp); stepShots(this, dt); this.spawn();
    for (const t of this.turtles) this.crawl(t, dt);
    for (const f of this.foes) this.think(f, dt);
    this.foes = this.foes.filter(f => !f.dead);
    if (!this.done && this.turtles.every(t => t.state === 'sea' || t.state === 'lost')) { this.over += dt; if (this.over > 1.4) { this.done = true; this.emit('done'); } }
  }
  think(f, dt) {
    if (f.flash > 0) f.flash -= dt; if (f.stunT > 0) { f.stunT -= dt; this.slide(f, dt); return; }
    let slow = 1; if (f.slowT > 0) { f.slowT -= dt; slow = f.slow; } if (f.fullT > 0) { f.fullT -= dt; slow = Math.min(slow, f.full); } const k = f.safe ? 1 : this.powers.foePace(f) * slow;
    if (f.kind === 'teen') this.do_teen(f, dt, k); else if (this.powers.eats(f)) this.powers.eat(f, dt * k); else this['do_' + f.kind](f, dt * k); // a slow thief is late in everything, a slow teen only walks slower
  }
  // ranger
  move(dt, inp) {
    const p = this.ranger, C = this.C, L = hyp(inp.mx, inp.mz) || 1, heavy = p.act?.k === 'heavy', top = heavy ? 1.2 : p.act && this.arms.combos && p.act.t < (this.arms.of(p.act).link || 9) ? C.runSwinging : p.hold > .16 ? C.runCharging : C.run, m = hyp(inp.mx, inp.mz) > .01 ? 1 : 0;
    const wx = inp.mx / L * top * m, wz = inp.mz / L * top * m, k = 1 - Math.exp(-C.accel * dt); p.vx += (wx - p.vx) * k; p.vz += (wz - p.vz) * k;
    p.x = clamp(p.x + p.vx * dt, C.bounds.x0, C.bounds.x1); p.z = clamp(p.z + p.vz * dt, C.bounds.z0, C.bounds.z1); p.moved += hyp(p.vx, p.vz) * dt;
    this.clear(p, dt);
    const ax = inp.ax - p.x, az = inp.az - p.z; if (hyp(ax, az) > .15) p.yaw = p.act ? turn(p.yaw, Math.atan2(ax, az), 7 * dt) : turn(p.yaw, Math.atan2(ax, az), 22 * dt);
  }
  clear(p, dt) { // out of solid things. After a dash in the air (p.over), only once down, and at 9 m/s. Where that would leave the beach, stop beside them on the edge
    if (p.over) { if (p.y > 0 || !dt) return; const [x, z] = p.way ||= this.powers.stand(p.x, p.z), d = hyp(x - p.x, z - p.z), k = d ? Math.min(1, 9 * dt / d) : 1; p.x += (x - p.x) * k; p.z += (z - p.z) * k; if (k === 1) { p.over = false; p.way = null; } return; }
    const { solids, bounds: B } = this.C; for (const [x, z, r] of solids) { const dx = p.x - x, dz = p.z - z, d = hyp(dx, dz), q = r + .3; if (d < q && d > 0) { p.x = x + dx / d * q; p.z = z + dz / d * q; } }
    if (p.z >= B.z0 && p.z <= B.z1) return; p.z = clamp(p.z, B.z0, B.z1); for (const [x, z, r] of solids) { const dx = p.x - x, dz = p.z - z, q = r + .3; if (hyp(dx, dz) < q) p.x = x + (dx < 0 ? -1 : 1) * Math.sqrt(q * q - dz * dz); }
  }
  // A press swings at once. A press during a hit is kept, and with Combo attack the next hit starts at that hit's `link`. Holding on charges the heavy hit. A click in a dash is a dash attack, unless the third hit is due.
  swing(dt, inp) {
    const p = this.ranger, A = this.arms, H = A.moves().heavy, fast = A.combos;
    if (inp.press) { const cut = this.powers.strikes(); inp.press = false; p.next = p.hold >= H.charge ? 'heavy' : cut && !A.third ? 'dash' : 'swat'; p.used = true; p.hold = -1; if (cut && A.third) { p.dashT = 0; p.since = 9; } } // used: this press has had its swing. The button may go up and down between two steps, so each press starts a new hold
    if (inp.down) { if (p.hold < 0) p.hold = 0; else { const was = p.hold; p.hold += dt; if (was < H.charge && p.hold >= H.charge) this.emit('charged'); } }
    else if (p.hold >= 0) { if (p.hold >= H.charge) p.next = 'heavy'; else if (!p.used) p.next = 'swat'; p.hold = -1; p.used = false; } else p.used = false;
    if (p.next === 'dash' && p.act?.k !== 'dash') p.act = null; if (p.act && A.of(p.act).big) p.hold = Math.min(p.hold, 0); // a hold charges from the end of a big hit, or every combo would end in a free heavy one
    A.lunge(dt, inp); const a = p.act, S = a && A.of(a);
    if (a) { a.t += dt; if (S.reach ? a.t >= S.from && a.t <= S.to : S.radius && a.t >= S.hit && !a.fired) { if (!S.reach) { a.fired = true; this.emit('slam', { x: p.x + Math.sin(p.yaw) * S.ahead, z: p.z + Math.cos(p.yaw) * S.ahead, r: S.radius }); } this.strike(a, S); } if (a.t >= (fast && p.next && S.link || S.time)) p.act = null; }
    if (!p.act && p.next && A.want == null && (p.next === 'dash' || !(p.dashT > 0))) { // without Dash attack a press in a dash waits for its end
      const k = p.next; p.next = null; p.side = -p.side; p.act = { k, t: 0, hit: new Set(), side: p.side, id: A.now.id }; A.begin(p.act); if (fast || k === 'dash') p.yaw = A.aim(inp)[0];
      if (k === 'dash') { p.dashT = 0; this.emit('dashattack', { x: p.x, z: p.z, id: A.now.id }); } else { const big = !!A.of(p.act).big; this.emit(k === 'heavy' ? 'heavyswing' : 'swing', fast ? { combo: p.act.combo, big } : {}); }
    }
  }
  sweep(t, S = this.arms.moves().swat) { const u = clamp((t - S.from) / S.sweep, 0, 1); return S.half * (2 * u * u * (3 - 2 * u) - 1); } // broom angle from facing
  strike(a, S) {
    const p = this.ranger, fx = Math.sin(p.yaw), fz = Math.cos(p.yaw), heavy = a.k === 'heavy' || !!S.big;
    for (const f of this.foes) {
      if (a.hit.has(f) || f.safe || f.y > 2.5) continue; const r = this.C[f.kind].r; let hit;
      if (!S.reach) hit = hyp(f.x - p.x - fx * S.ahead, f.z - p.z - fz * S.ahead) < S.radius + r;
      else { const dx = f.x - p.x, dz = f.z - p.z, d = hyp(dx, dz); const rel = d < .7 ? 0 : wrap(Math.atan2(dx, dz) - p.yaw), slack = Math.atan2(r, Math.max(d, .5)); hit = d < S.reach + r && Math.abs(rel) < S.half + slack && rel * a.side - slack <= this.sweep(a.t, S); }
      if (hit) { a.hit.add(f); this.hit(f, { dmg: S.dmg, x: p.x, z: p.z, push: S.push, heavy, still: S.still, src: this.arms.now.id }); this.arms.struck(f, S); }
    }
  }
  // Every way to hurt an enemy ends here. dmg, x and z (where it came from), src (item id).
  // push: m/s. heavy: counts as a heavy hit. light: no flinch, keeps its turtle. slow: [pace, seconds], a weaker one is ignored. stun: seconds. paint: no flash. still: seconds of flinch, if longer than usual.
  hit(f, o) {
    if (f.safe || f.dead) return false; const heavy = !!o.heavy; if (o.slow) { const [k, t] = o.slow, on = f.slowT > 0; if (!on || k < f.slow) { f.slow = k; f.slowT = t; } else if (k === f.slow) f.slowT = Math.max(f.slowT, t); }
    f.hp -= o.dmg || 0; if (o.dmg > 0) this.stats.hits++; if (!o.light) f.flash = .09; else if (!o.paint && !(this.t < f.lit)) { f.flash = .04; f.lit = this.t + .25; } const out = f.hp <= 1e-6;
    if (out || !o.light) { const dx = f.x - o.x, dz = f.z - o.z, d = hyp(dx, dz) || 1, push = o.push ?? (heavy ? 11 : 5.5), t = f.held; f.vx = dx / d * push; f.vz = dz / d * push; this.release(f); if (t) this.powers.freed(t, o.src); f.most = 0; f.t = 0; f.still = o.still || 0; f.state = out ? 'stun' : 'flinch'; }
    if (out) { f.safe = true; f.stunT = 0; this.rest(heavy); if (heavy) this.gone++; this.stats.defeated++; this.stats.by[o.src] = (this.stats.by[o.src] || 0) + 1; this.emit('defeat', { x: f.x, y: f.y, z: f.z, kind: f.kind, src: o.src }); } else if (o.stun) f.stunT = Math.max(f.stunT || 0, o.stun);
    this.emit('hit', { x: f.x, y: f.y, z: f.z, heavy, light: !!o.light, kind: f.kind, src: o.src, out }); return true;
  }
  shoot(o) { return makeShot(this, o); }
  rest(heavy) { if (this.C.clock) return; this.next = Math.max(this.next, this.t + this.C.gap(this.t) + (heavy ? this.C.heavy.rest * (this.t < 60 ? 1 : .6) : 0)); }
  release(f) { const t = f.held; f.held = null; if (f.kind !== 'teen') f.target = null; if (t) { t.state = 'fall'; t.by = null; t.vy = 1.2; t.t = 0; this.emit('drop', { x: t.x, z: t.z }); } }
  // hatchlings
  walks(t) { return t.state === 'crawl' || t.state === 'block' || t.state === 'dizzy'; }
  // 0 to 1: how far t may go at its pace. It waits for whoever is nearer the sea, so two never wait for each other. Too close, it backs off.
  // A dash or a blast goes past walkers, but not past a queue.
  room(t, dt) {
    const S = this.C.path.space, rush = t.jetT > 0 || t.sprintT > 0; let k = 1, back = 0;
    for (const o of this.turtles) { if (o === t || !this.walks(o) || o.x < t.x || o.x === t.x && o.id > t.id) continue; const d = hyp(o.x - t.x, o.z - t.z); if (d > S + .15 || rush && o.state === 'crawl' && !o.queue) continue; k = Math.min(k, clamp((d - S) / .15, 0, 1)); back = Math.max(back, S - .1 - d); }
    if (t.queue && k > .2) t.boost = Math.max(t.boost, 2); t.queue = k < .2; if (back > 0) t.x -= Math.min(back * 2, .5) * dt; return k;
  }
  crawl(t, dt) {
    const C = this.C; t.t += dt; if (t.boost > 0) t.boost -= dt;
    if (t.state === 'nest') { if (this.t >= t.wait && !this.turtles.some(o => this.walks(o) && hyp(o.x - t.x, o.z - t.z) < .7)) { t.state = 'crawl'; t.t = 0; this.emit('hatch', { x: t.x, z: t.z }); } }
    else if (t.state === 'crawl' || t.state === 'block') {
      const inWay = this.foes.some(f => f.kind === 'teen' && (f.state === 'block' || f.state === 'walk') && Math.abs(f.z - t.z) < .95 && f.x - t.x > .1 && f.x - t.x < 1.5);
      if (inWay && t.state === 'crawl') { t.state = 'block'; t.t = 0; this.emit('block', { x: t.x, z: t.z }); } else if (!inWay && t.state === 'block') { t.state = 'crawl'; t.t = 0; t.boost = 2; }
      t.danger = 0; if (t.state === 'crawl') {
        const go = clamp((t.x - C.nest[0]) / 6, 0, 1), tz = C.nest[1] + (t.lane + Math.sin(t.x * .45 + this.bend) * C.path.wind - C.nest[1]) * go; let vz = clamp((tz - t.z) * .8, -.6, .6);
        const sp = C.crawl * (t.boost > 0 || Math.abs(tz - t.z) > .8 ? C.hurry : 1) * this.powers.turtlePace(t) * this.room(t, dt), a = Math.atan2(1, vz * .9); t.yaw = turn(t.yaw, a, 2 * dt); t.x += Math.sin(t.yaw) * sp * dt; t.z += Math.cos(t.yaw) * sp * dt; t.dist += sp * dt;
        if (t.x > shore(t.z) - .25) { t.state = 'sea'; t.t = 0; this.emit('saved', { x: t.x, z: t.z }); }
      }
    } else if (t.state === 'fall') { t.vy -= 14 * dt; t.y += t.vy * dt; if (t.y <= 0) { t.y = 0; if (t.vy < -2.4) { t.vy *= -.35; this.emit('bump', { x: t.x, z: t.z }); } else { t.state = 'dizzy'; t.t = 0; } } t.x = Math.min(t.x, shore(t.z) - .3); }
    else if (t.state === 'dizzy') { t.danger = 0; if (t.t > .7) { t.state = 'crawl'; t.boost = 3; } }
    else if (t.state === 'sea') { t.x += 1.1 * dt; t.dist += .8 * dt; t.yaw = turn(t.yaw, Math.PI / 2, dt); t.y = 0; }
  }
  // visitors
  spawn() {
    const onSand = this.turtles.some(t => t.state === 'crawl' || t.state === 'block' || t.state === 'nest'); if (!onSand || this.powers.awe) return;
    const active = this.foes.filter(f => !f.safe || f.calm && f.z > -6).length; if (active >= this.C.active || this.t < this.next) return;
    const kind = this.C.order[this.n % this.C.order.length]; if (!this.turtles.some(t => this.free(t) && t.x > this.C.nest[0] + 1.2)) return;
    const f = { id: this.n++, kind, look: 0, slot: 0, x: 0, y: 0, z: 0, vx: 0, vz: 0, yaw: 0, t: 0, state: 'in', hp: this.C[kind].hp, target: null, held: null, flash: 0, dist: 0 };
    if (kind === 'gull') { const s = this.r() < .5 ? -1 : 1; f.x = -4 - this.r() * 9; f.z = s * 13; f.y = 5; }
    if (kind === 'raccoon') { const s = this.r(); if (s < .4) { f.x = -21.5; f.z = (this.r() - .5) * 8; } else { f.x = -16 + this.r() * 8; f.z = s < .7 ? -8.5 : 8.5; } }
    if (kind === 'teen') { f.slot = this.teens++; f.look = f.slot % 2; f.x = -4.6 - f.look * .8; f.z = -7.4; f.state = 'walk'; }
    this.foes.push(f); if (this.C.clock) this.next = Math.max(this.t, this.next + this.C.clock); this.emit('visit', { kind: f.kind });
  }
  pick(f, w) { let best = null, b = -1e9; for (const t of this.turtles) if (this.free(t)) { const v = w(t) + this.r() * 2; if (v > b) { b = v; best = t; } } return best; }
  go(f, x, z, sp, dt, lim = 9) { const dx = x - f.x, dz = z - f.z, d = hyp(dx, dz); if (d > .02) { f.yaw = turn(f.yaw, Math.atan2(dx, dz), lim * dt); const s = Math.min(sp * dt, d); f.x += dx / d * s; f.z += dz / d * s; f.dist += s; } return d; }
  slide(f, dt) { f.x += f.vx * dt; f.z += f.vz * dt; const k = Math.exp(-6 * dt); f.vx *= k; f.vz *= k; }
  leave(f) { f.dead = true; if (f.held) f.held.by = null; f.held = null; }
  // 0..1, turtle is lost at 1
  fuse(f, left) { const t = f.held; f.most = Math.max(f.most || 0, left); t.danger = Math.max(t.danger, clamp(1 - left / f.most, 0, 1)); }
  wayOut(f) { return Math.min(f.x + 21, 7.9 - Math.abs(f.z)) / this.C.raccoon.away; }
  carry(f, y, ahead = 0) { const t = f.held; t.x = f.x + Math.sin(f.yaw) * ahead; t.z = f.z + Math.cos(f.yaw) * ahead; t.y = y; t.yaw = turn(t.yaw, f.yaw, .16); }
  lose(f) { const t = f.held; t.state = 'lost'; t.t = 0; f.state = 'gone'; f.t = 0; f.safe = true; this.rest(false); this.emit('lost', { x: t.x, z: t.z, y: t.y }); }
  do_gull(f, dt) {
    const G = this.C.gull, T = f.target; f.t += dt; this.slide(f, dt); if (f.state === 'hold') this.apart(f, dt, 2.6, 2.5);
    if (f.state === 'in') { if (!T || !this.ok(T)) f.target = this.pick(f, t => (t.state === 'block' ? 4 : 0) - (this.foes.some(o => o !== f && o.kind === 'gull' && hyp((o.target || o).x - t.x, (o.target || o).z - t.z) < 2.2) ? 3 : 0) + Math.min(5, hyp(t.x - this.ranger.x, t.z - this.ranger.z)) * .5); if (!f.target) { this.go(f, -8, f.z > 0 ? 9 : -9, G.fly * .5, dt); f.y += (4.5 - f.y) * dt; return; } const d = this.go(f, f.target.x, f.target.z, G.fly, dt, 5); f.y += (3.8 - f.y) * 2 * dt; if (d < G.from) { f.state = 'dive'; f.t = 0; f.warned = false; f.x0 = f.x; f.z0 = f.z; f.from = f.y; this.emit('dive', { x: f.x, z: f.z }); } }
    else if (f.state === 'dive') { if (!T || !this.ok(T)) { f.state = 'in'; f.target = null; return; } if (!f.warned && f.t > G.dive - .4) { f.warned = true; this.emit('warn', { x: f.x, z: f.z, y: f.y, kind: f.kind }); } const u = clamp(f.t / G.dive, 0, 1), a = Math.atan2(T.x - f.x0, T.z - f.z0), w = 1 - (1 - u) ** 2, X = T.x - Math.sin(a) * G.reach, Z = T.z - Math.cos(a) * G.reach; f.yaw = turn(f.yaw, a, 6 * dt); f.x = f.x0 + (X - f.x0) * w; f.z = f.z0 + (Z - f.z0) * w; f.y = f.from + (.55 - f.from) * u * u * (3 - 2 * u); if (u >= 1) this.grab(f, T); }
    else if (f.state === 'hold') { f.y += (1.55 - f.y) * 4 * Math.min(1, f.t * 3.5) * dt; f.yaw = turn(f.yaw, .14 + clamp(wrap(f.yaw - .14), -1, 1), 5 * dt); this.carry(f, Math.max(0, f.y - .5), G.reach); this.fuse(f, G.hold - f.t + 1.07); if (f.t > G.hold) { f.state = 'away'; f.t = 0; this.emit('away', { x: f.x, z: f.z }); } }
    else if (f.state === 'away') { f.y += (f.t < .9 ? .5 : 3) * dt; f.yaw = turn(f.yaw, f.z > 0 ? 0 : Math.PI, 4 * dt); f.x += Math.sin(f.yaw) * 2.6 * dt; f.z += Math.cos(f.yaw) * 2.6 * dt; this.carry(f, f.y - .5, G.reach); this.fuse(f, 1.07 - f.t); if (f.y > 2.5) this.lose(f); }
    else if (f.state === 'gone') { f.y += 3.4 * dt; f.yaw = turn(f.yaw, f.z > 0 ? 0 : Math.PI, 4 * dt); f.x += Math.sin(f.yaw) * 4 * dt; f.z += Math.cos(f.yaw) * 4 * dt; this.carry(f, f.y - .5, G.reach); if (f.y > 9) this.leave(f); }
    else if (f.state === 'flinch') { if (f.t > Math.max(.6, f.still)) { f.state = 'in'; f.t = 0; } }
    else if (f.state === 'stun') { f.y = Math.max(.5, f.y - 1.5 * dt); if (f.t > .45) { f.state = 'flee'; f.t = 0; } }
    else if (f.state === 'flee') { f.y += 3.2 * dt; const s = f.z > 0 ? 1 : -1; this.go(f, f.x - 2, s * 20, 6.5, dt); if (f.y > 8) this.leave(f); }
  }
  do_raccoon(f, dt) {
    const R = this.C.raccoon, T = f.target; f.t += dt; this.slide(f, dt);
    if (f.state === 'in') { if (!T || !this.ok(T)) f.target = this.pick(f, t => -hyp(t.x - f.x, t.z - f.z) * .6 + (t.state === 'block' ? 2 : 0)); if (!f.target) { this.go(f, f.x < -15 ? -20 : f.x, f.z > 0 ? 7.6 : -7.6, 1.5, dt); return; } if (this.go(f, f.target.x, f.target.z, R.run, dt) < .8) { f.state = 'warn'; f.t = 0; this.emit('warn', { x: f.x, z: f.z, y: 1, kind: f.kind }); } }
    else if (f.state === 'warn') { if (!T || !this.ok(T) || hyp(T.x - f.x, T.z - f.z) > 1.6) { f.state = 'in'; f.t = 0; return; } this.go(f, T.x, T.z, 0, dt); if (f.t >= R.warn && this.go(f, T.x, T.z, R.run * 1.6, dt) < .55) this.grab(f, T); } // crouches before it grabs, so there is time to stop it
    else if (f.state === 'hold') { const w = R.circle / R.ring; f.a += w * f.dir * dt; const x = f.cx + Math.cos(f.a) * R.ring, z = f.cz + Math.sin(f.a) * R.ring; const k = Math.min(1, f.t * 3); this.go(f, x, z, R.circle * (1 + .5 * (1 - k)) * 1.15, dt, 14); this.carry(f, 1.17); this.fuse(f, R.hold - f.t + this.wayOut(f)); if (f.t > R.hold) { f.state = 'away'; f.t = 0; this.emit('away', { x: f.x, z: f.z }); } }
    else if (f.state === 'away') { const up = Math.abs(f.z) > 3 || f.x > -12, gx = up ? f.x - 1 : -23, gz = up ? (f.z > 0 ? 9.5 : -9.5) : f.z; this.go(f, gx, gz, R.away, dt); this.carry(f, 1.17); this.fuse(f, this.wayOut(f)); if (f.x < -21 || Math.abs(f.z) > 7.9) this.lose(f); }
    else if (f.state === 'gone') { this.go(f, f.x < -17 ? -26 : f.x - 1, f.x < -17 ? f.z : (f.z > 0 ? 14 : -14), R.away, dt); this.carry(f, 1.17); if (f.t > 2) this.leave(f); }
    else if (f.state === 'flinch') { if (f.t > Math.max(.6, f.still)) { f.state = 'in'; f.t = 0; } }
    else if (f.state === 'stun') { if (f.t > .4) { f.state = 'flee'; f.t = 0; } }
    else if (f.state === 'flee') { this.go(f, f.x < -13 ? -23 : f.x - 1, f.x < -13 ? f.z : (f.z > 0 ? 10 : -10), 5, dt); if (f.x < -21.5 || Math.abs(f.z) > 8.6) this.leave(f); }
  }
  do_teen(f, dt, k = 1) { // k: walking pace
    const K = this.C.teen, wait = this.powers.awe ? 0 : dt; f.t += dt; if (f.state === 'block' && (f.shown = (f.shown || 0) + wait) > K.bored) { f.state = 'flee'; f.calm = true; f.safe = true; f.t = 0; this.rest(false); } this.slide(f, dt); const near = t => t.state === 'crawl' || t.state === 'block';
    if (f.state === 'walk' || f.state === 'block') {
      let T = f.target; if (!T || !near(T) || T.x > shore(T.z) - 2.2) { T = null; let b = 1e9; for (const t of this.turtles) if (near(t) && t.x < shore(t.z) - 3 && !this.foes.some(o => o !== f && o.kind === 'teen' && o.target === t)) { const d = hyp(t.x + 1 - f.x, t.z - f.z) + (this.foes.some(o => o !== f && o.kind === 'teen' && o.target && hyp(o.target.x - t.x, o.target.z - t.z) < 1.3) ? 6 : 0); if (d < b) { b = d; T = t; } } f.target = T; if (f.state === 'block') { f.state = 'walk'; f.t = 0; } }
      if (!T) { const [x, z] = K.spots[f.slot % 3]; this.go(f, x, z, K.walk * k, dt); this.apart(f, dt); if ((f.idle = (f.idle || 0) + wait) > 2.5) { f.state = 'flee'; f.calm = true; f.safe = true; f.t = 0; this.rest(false); } return; }
      const d = this.go(f, T.x + 1.05, T.z, (f.state === 'block' ? 1 : K.walk) * k, dt); this.apart(f, dt); if (d < .25 || (d < .95 && this.foes.some(o => o !== f && o.kind === 'teen' && o.state === 'block' && hyp(o.x - f.x, o.z - f.z) < 1.05))) { if (f.state === 'walk') { f.state = 'block'; f.t = 0; } f.yaw = turn(f.yaw, Math.atan2(T.x - f.x, T.z - f.z), 10 * dt); }
    } else if (f.state === 'flinch') { if (f.t > Math.max(.8, f.still)) { f.state = 'walk'; f.t = 0; } }
    else if (f.state === 'stun') { if (f.t > .5) { f.state = 'flee'; f.t = 0; } }
    else if (f.state === 'flee') { this.go(f, -4.6, -9, f.calm ? 3.4 : 4.4, dt); if (f.z < -8.3) this.leave(f); }
  }
  apart(f, dt, r = 1.05, k = 9) { for (const o of this.foes) if (o !== f && o.kind === f.kind && !o.safe && (f.kind === 'teen' || o.held)) { const dx = f.x - o.x, dz = f.z - o.z, d = hyp(dx, dz); if (d < r) { const s = Math.min((r - d) * k, f.kind === 'gull' ? 1.5 : 9) * dt; f.x += (d > .01 ? dx / d : 1) * s; f.z += (d > .01 ? dz / d : 0) * s; } } }
  ok(t) { return (t.state === 'crawl' || t.state === 'block') && t.x < shore(t.z) - .9; }
  grab(f, t) { f.held = t; f.state = 'hold'; f.t = 0; t.state = 'held'; t.t = 0; t.by = f; if (f.kind === 'raccoon') { f.dir = this.r() < .5 ? -1 : 1; f.a = this.r() * TAU; const R = this.C.raccoon.ring; f.cx = clamp(f.x - Math.cos(f.a) * R, -17.5, -1.8); f.cz = clamp(f.z - Math.sin(f.a) * R, -4.2, 4.2); } this.emit('grab', { x: f.x, z: f.z, kind: f.kind }); }
}
