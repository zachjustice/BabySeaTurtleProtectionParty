// How people move: feet that plant and step, hips that follow the feet, and arms that lag a little.
// Lengths are in character space (the ranger is about 1.8 tall). Phase 0 is the left foot landing.
const S = Math.sin, K = Math.cos, TAU = Math.PI * 2, clamp = (v, a, b) => Math.min(b, Math.max(a, v)), mix = (a, b, t) => a + (b - a) * t, ease = x => { x = clamp(x, 0, 1); return x * x * (3 - 2 * x); };
const wrap = a => ((a + Math.PI) % TAU + TAU) % TAU - Math.PI, near = (rate, dt) => 1 - Math.exp(-rate * dt);

// a value that chases its target like a weight on a spring; zeta below 1 overshoots a little
export class Spring {
  constructor(v, hz = 3, zeta = .7) { this.v = v.slice(); this.d = v.map(() => 0); this.w = hz * TAU; this.z = zeta; }
  to(target, dt, hz) { const w = hz ? hz * TAU : this.w; for (let r = Math.min(dt, .1); r > 1e-6; r -= 1 / 120) { const h = Math.min(r, 1 / 120); for (let i = 0; i < this.v.length; i++) { this.d[i] += (w * w * (target[i] - this.v[i]) - 2 * this.z * w * this.d[i]) * h; this.v[i] += this.d[i] * h; } } return this.v; }
  kick(d) { for (let i = 0; i < d.length; i++) this.d[i] += d[i]; }
}

// one foot over a full stride: planted and carried back, then swung forward
function footPath(p, stance, travel, lift, run) {
  p = (p % 1 + 1) % 1; const front = travel * .52, back = front - travel;
  if (p < stance) { const u = p / stance; return { z: mix(front, back, u), y: 0, pitch: u < .18 ? mix(mix(-.24, -.08, run), 0, u / .18) : u > .55 ? ease((u - .55) / .45) * mix(.55, .8, run) : 0 }; }
  const u = (p - stance) / (1 - stance), m = -travel / stance * (1 - stance) * .55, a = u * u, b = a * u;
  return { z: (2 * b - 3 * a + 1) * back + (b - 2 * a + u) * m + (3 * a - 2 * b) * front + (b - a) * m, y: Math.pow(S(Math.PI * Math.pow(u, mix(.95, .85, run))), 1.4) * lift, pitch: u < .3 ? mix(mix(.55, .8, run), mix(.6, 1.15, run), S(u / .3 * Math.PI / 2)) : mix(mix(.6, 1.15, run), mix(-.24, -.08, run), ease((u - .3) / .7)) };
}

export class Legs {
  constructor(scale, wide = .105) { this.k = scale; this.wide = wide; this.moving = false; this.ph = 0; this.go = 0; this.run = 0; this.hip = 0; this.back = false; this.foot = null; this.blend = 1; this.dir = [0, 1]; this.v = 0; this.turn = 0; this.oe = {}; }
  // x, z, yaw: where the person is and faces. vx, vz: ground speed in metres per second
  step(dt, x, z, yaw, vx, vz) {
    const k = this.k, s = S(yaw), c = K(yaw), v = Math.hypot(vx, vz), u = v / k, W = this.wide;
    const out = (lx, lz) => [x + (lx * c + lz * s) * k, z + (-lx * s + lz * c) * k], into = f => { const dx = (f.x - x) / k, dz = (f.z - z) / k; return [dx * c - dz * s, dx * s + dz * c]; };
    if (!this.foot || Math.hypot(this.foot[0].x - x, this.foot[0].z - z) > 2.5) { this.foot = [1, -1].map(q => { const [fx, fz] = out(q * W, 0); return { x: fx, z: fz, y: 0, yaw: yaw + q * .14, pitch: 0, t: 1 }; }); this.hip = 0; }
    const was = this.moving; this.moving = v > (was ? .3 : .55);
    this.go += ((this.moving ? 1 : 0) - this.go) * near(9, dt); this.run += (clamp((u - 2.2) / 1.6, 0, 1) - this.run) * near(8, dt); this.v += (u - this.v) * near(14, dt);
    if (v > .15) { const dx = (vx * c - vz * s) / v, dz = (vx * s + vz * c) / v, q = near(16, dt); if (this.moving && dx * this.dir[0] + dz * this.dir[1] < -.2) this.flip = [dx, dz]; this.dir = this.flip ? this.flip.slice() : [mix(this.dir[0], dx, q), mix(this.dir[1], dz, q)]; const l = Math.hypot(...this.dir) || 1; this.dir = l < .05 ? [dx, dz] : this.dir.map(e => e / l); }
    const R = this.run, L = clamp(.52 + .27 * u, .6, this.back ? 1.3 : 1.75), stance = mix(.6, .36, R), travel = L * stance;
    // hips turn toward travel; past sideways the person walks backwards instead
    const a = Math.atan2(this.dir[0], this.dir[1]); this.back = Math.abs(a) > (this.back ? 1.5 : 1.95); let hip = this.moving ? clamp(this.back ? wrap(a - Math.PI) : a, -.95, .95) : 0;
    const F = this.foot, fresh = this.moving && !was;
    if (fresh) { this.blend = 0; const lead = into(F[0])[1] * this.dir[1] + into(F[0])[0] * this.dir[0] > into(F[1])[1] * this.dir[1] + into(F[1])[0] * this.dir[0]; this.ph = lead ? stance * .6 : stance * .6 + .5; this.start = F.map(f => ({ ...f })); }
    const reflip = !!this.flip; if (this.flip) { const fr = e => (e % 1 + 1) % 1, i = fr(this.ph) < stance ? 0 : fr(this.ph + .5) < stance ? 1 : -1; if (i >= 0) this.ph = stance * clamp(1.04 - fr(this.ph + i * .5) / stance, 0, .98) + i * .5; F.forEach(f => { f.re = true; }); this.flip = null; }
    if (this.moving) {
      this.ph += u * dt / L; this.blend = Math.min(1, this.blend + dt / .16); const w = ease(this.blend), sgn = this.back ? -1 : 1;
      F.forEach((f, i) => { const q = i ? -1 : 1, p = footPath(this.ph + i * .5, stance, travel, mix(.1, .25, R), R), hc = K(this.hip), hs = S(this.hip), track = W * mix(.95, .62, R), lx = q * track * hc + this.dir[0] * p.z, lz = -q * track * hs + this.dir[1] * p.z, [gx, gz] = out(lx, lz), b = this.start?.[i];
        const land = f.y > .02 && p.y <= .02, P = ((this.ph + i * .5) % 1 + 1) % 1, down = P < stance, U = down ? 0 : (P - stance) / (1 - stance); f.land = land; f.y = fresh || f.y < p.y ? Math.min(p.y, (f.y || 0) + .09) : p.y; f.pitch = this.back ? p.pitch * -.35 : p.pitch;
        if (down) { if (!f.down) { f.px = f.x; f.pz = f.z; } const ex = gx - f.px, ez = gz - f.pz, e = Math.hypot(ex, ez), m = .26 * k; if (e > m) { f.px += ex * (1 - m / e); f.pz += ez * (1 - m / e); } f.x = f.px; f.z = f.pz; }
        else { if (f.down !== false || f.re) { f.ex = f.x - gx; f.ez = f.z - gz; f.u0 = U; } const w = 1 - ease((U - f.u0) / Math.max(.15, (1 - f.u0) * .9)); f.x = gx + f.ex * w; f.z = gz + f.ez * w; }
        f.down = down; f.re = false; const fy = yaw + this.hip + q * mix(.12, .04, R); f.yaw += wrap(fy - f.yaw) * (down ? near(10, dt) : near(22, dt)); f.t = 1; });
    } else {
      F.forEach(f => { f.down = undefined; });
      // standing: feet stay where they are until the body has turned or drifted too far, then one steps at a time
      if (was) F.forEach(f => { if (f.y > .015) this.lift(f, .2); });
      F.forEach((f, i) => { const q = i ? -1 : 1, o = F[1 - i], [hx, hz] = out(q * W, i ? -.035 : .035), hy = yaw + q * .16, off = Math.hypot(hx - f.x, hz - f.z) / k, tw = Math.abs(wrap(hy - f.yaw));
        if (f.t >= 1) { f.pitch *= Math.exp(-14 * dt); f.y *= Math.exp(-20 * dt); if ((off > .12 || tw > .55) && (o.t >= 1 || o.t > .6 || off > .34 || tw > 1.3)) this.lift(f, tw > 1 || off > .3 ? .15 : .21); }
        if (f.t < 1) { f.t = Math.min(1, f.t + dt / f.len); const w = ease(f.t); f.x = mix(f.fx, hx, w); f.z = mix(f.fz, hz, w); f.yaw = f.fa + wrap(hy - f.fa) * w; f.y = Math.max(0, f.fy * (1 - w)) + S(Math.PI * f.t) * .075; f.pitch = mix(f.fp, 0, w) + S(Math.PI * f.t) * .3; f.land = f.t === 1; } else f.land = false; });
      hip = clamp((wrap(F[0].yaw - yaw) + wrap(F[1].yaw - yaw)) / 2, -.8, .8);
    }
    this.hip += wrap(hip - this.hip) * near(this.moving ? 13 : 16, dt); if (v < .2 && Math.abs(this.hip) < .001) this.hip = 0;
    // weight: down on landing, over the standing foot, hips swinging with the leading leg
    const g = this.go, m = TAU * (this.ph - stance / 2), osc = { bob: g * mix(.016, -.034, R) * K(2 * m), side: g * mix(.03, .012, R) * K(m), hipYaw: -g * mix(.13, .2, R) * K(TAU * this.ph) * (this.back ? -.6 : 1), roll: g * mix(.055, .03, R) * K(m), arm: K(TAU * this.ph) * g * (this.back ? -.5 : 1) };
    if (reflip && this.o) for (const n in osc) this.oe[n] = this.o[n] - osc[n]; for (const n in osc) { this.oe[n] = (this.oe[n] || 0) * Math.exp(-12 * dt); osc[n] += this.oe[n]; } this.o = osc;
    const stepping = !this.moving ? F.reduce((q, f, i) => q + (f.t < 1 ? (i ? 1 : -1) * S(Math.PI * f.t) : 0), 0) : 0;
    const [lf, rf] = F.map(into), toe = F.map(f => wrap(f.yaw - yaw)), knee = (t, q) => [S(t) + q * .12 * K(t), 0, K(t) - q * .12 * S(t)];
    // the hips sink when the feet are far apart, so the legs always reach
    const reach = Math.max(...F.map((f, i) => { const q = i ? rf : lf; return Math.hypot(q[0], q[1]) - (f.pitch > 0 ? f.pitch * .08 : 0) - f.y * .6; })), sink = clamp((reach - .1) * .2, 0, .09);
    this.sink = mix(this.sink ?? sink, sink, near(18, dt));
    return { footL: [lf[0], F[0].y, lf[1]], footR: [rf[0], F[1].y, rf[1]], pitchL: F[0].pitch, pitchR: F[1].pitch, toeL: toe[0], toeR: toe[1], kneeL: knee(toe[0], 1), kneeR: knee(toe[1], -1), h: .842 - (this.low = mix(this.low || 0, this.moving && this.back ? .03 : 0, near(10, dt))) - this.sink - g * mix(.004, .03, R) + osc.bob, side: osc.side * K(this.hip) + stepping * .02, hip: this.hip, osc, stance, landed: F.some(f => f.land) };
  }
  lift(f, len) { f.t = 0; f.len = len; f.fx = f.x; f.fz = f.z; f.fy = f.y; f.fa = f.yaw; f.fp = f.pitch; }
}

// ---- ranger ----
// legs follow movement; chest, head and broom follow the cursor
export class RangerMotion {
  constructor(scale) { this.legs = new Legs(scale); this.lean = new Spring([0, 0], 2.6, .62); this.tw = new Spring([0], 3.4, .72); this.hand = new Spring([0, 0, 0], 3.2, .5); this.braid = new Spring([.15, 0], 1.9, .32); this.pel = new Spring([0, .84, 0], 5, .75); this.last = null; this.act = null; this.from = null; this.v = [0, 0]; this.yaw = null; this.rest = 9; this.arms = 0; }
  static READY = { a: [.18, .96, .26], d: [-.42, .8, .22], tL: .05, tR: .24 };
  static swat(phi) { const y = phi * .85; return { a: [.02 * K(y) + .28 * S(y), 1.05, .28 * K(y)], d: [S(phi) * .96, -.02, K(phi)], tL: .05, tR: .2 }; }
  static lift(ang) { const s = S(clamp(ang, 0, 1.6)); return { a: [-.2 * s, 1 + .34 * s, .3 - .12 * s], d: [.15, S(ang), K(ang)], tL: .05, tR: .24 }; }
  static blend(A, B, w) { const m = (a, b) => a.map((v, i) => mix(v, b[i], w)); return { a: m(A.a, B.a), d: m(A.d, B.d), tL: mix(A.tL, B.tL, w), tR: mix(A.tR, B.tR, w) }; }
  pose(p, dt, t, C) {
    const R = RangerMotion, k = this.legs.k, s = S(p.yaw), c = K(p.yaw), dts = Math.max(dt, .004), L = this.legs.step(dt, p.x, p.z, p.yaw, p.vx, p.vz), o = L.osc, run = this.legs.run, go = this.legs.go;
    const ax = (p.vx - this.v[0]) / dts, az = (p.vz - this.v[1]) / dts; if (dt > 0) this.v = [p.vx, p.vz]; const acc = [clamp((ax * c - az * s) * .009, -.2, .2), clamp((ax * s + az * c) * .009, -.2, .2)], vel = [(p.vx * c - p.vz * s) / k, (p.vx * s + p.vz * c) / k];
    const rate = clamp(wrap(p.yaw - (this.yaw ?? p.yaw)) / dts, -14, 14); this.yaw = p.yaw;
    // chest: leans into the run and into starts and stops, and turns against the hips
    let lean = [vel[0] * .022 + acc[0], .02 + vel[1] * (vel[1] > 0 ? .032 : .018) + acc[1]], twist = -o.hipYaw * .75, drop = 0, shift = [0, 0], shout = false, arms = 0, hipTo = null, stiff = 0;
    const breathe = S(t * 1.9) * (1 - go), idle = (ease(S(t * .75) * 1.1 + .5) * 2 - 1) * (1 - go);
    const free = (() => { const b = R.READY, y = twist * .9 + this.tw.v[0] * .25, q = [b.a[0] * K(y) + b.a[2] * S(y), 0, -b.a[0] * S(y) + b.a[2] * K(y)], h = this.hand.to([o.arm * .035, o.bob * .8 + breathe * .006, -Math.abs(o.arm) * .02], dt); return { ...b, a: [q[0] + h[0] + L.side * .6, b.a[1] + (L.h - .842) + h[1] - run * .02, q[2] + h[2] + this.lean.v[1] * .5], d: [b.d[0] + o.arm * .13, b.d[1], b.d[2] + run * .18 + breathe * .01] }; })();
    let bar = free; const a = p.act;
    if (a !== this.act) { this.act = a; if (a) { this.from = this.last || free; this.fromTw = this.tw.v[0]; this.keep = null; } }
    if (a?.k === 'swat') { // hips lead, then chest, then broom; the end of one swat is the start of the next
      const W = C.swat, q = a.t, sd = a.side, wind = clamp(q / W.from, 0, 1), u = clamp((q - W.from) / W.sweep, 0, 1), e = u * u * (3 - 2 * u), over = .16 * ease((q - W.from - W.sweep + .01) / .06), phi = sd * (mix(-W.half, W.half, e) + over);
      bar = q < W.from ? R.blend(this.from, R.swat(-sd * W.half), ease(wind)) : R.swat(phi); twist = q < W.from ? mix(this.fromTw, -sd * .98, ease(wind)) : phi * .85; stiff = 1; arms = q < W.from ? ease(wind) : 1;
      hipTo = sd * mix(-.3, .42, ease((q - .01) / .12)); lean = [lean[0] + sd * mix(-.03, .05, e), lean[1] + .1]; drop = .045 * S(clamp(q / .3, 0, 1) * Math.PI); shift = [sd * mix(-.035, .045, e), .03]; shout = true;
    } else if (a?.k === 'heavy') { // drop the weight into it, hold, recoil
      const q = a.t, u = clamp(q / C.heavy.hit, 0, 1), e = u * u, after = clamp((q - C.heavy.hit) / .3, 0, 1), rec = S(after * Math.PI) * (1 - after) * .22; bar = R.lift(mix(2.15, -.5, e) + rec); arms = 1; stiff = 1; twist = mix(.12, 0, e); lean = [0, mix(-.16, .34, e) - after * .06]; drop = mix(-.01, .15, e); shift = [0, mix(-.05, .07, e)]; shout = true;
    } else if (p.hold > .1) { // wind up: weight onto the back foot
      const q = ease((p.hold - .1) / .3), full = p.hold > C.heavy.charge ? 1 : 0; bar = R.blend(free, R.lift(2.15), q); bar.a = [bar.a[0] + full * S(t * 48) * .008, bar.a[1], bar.a[2]]; arms = q; stiff = .5; twist = mix(twist, .16, q); lean = [lean[0], mix(lean[1], -.15, q)]; drop = .05 * q; shift = [0, -.045 * q]; shout = true; this.rest = 0; this.end = null;
    } else { // settle back to the carry
      this.rest += dt; if (this.rest < .36 && this.end) { const w = ease(this.rest / .36); bar = R.blend(this.end, free, w); arms = 1 - w; stiff = 0; }
    }
    const cut = a ? (a.k === 'swat' ? .205 : .3) : 0; // from here the pose drains back into the carry, even before the action is over
    if (a && a.t > cut) { const w = ease((a.t - cut) / .36); this.keep ??= { bar, twist, lean, drop, shift }; const e = this.keep; bar = R.blend(e.bar, free, w); arms = 1 - w; twist = mix(e.twist, -o.hipYaw * .75, w); lean = e.lean.map((v, i) => mix(v, [vel[0] * .022, .02 + vel[1] * .03][i], w)); drop = e.drop * (1 - w); shift = e.shift.map(v => v * (1 - w)); this.rest = a.t - cut; if (w > .35) hipTo = null; } else if (a) this.keep = null;
    if (a) this.end = this.keep?.bar || bar; else if (p.hold > .1) this.end = null;
    this.arms = arms; const le = this.lean.to(lean, dt, stiff ? 6 : 0), tw = stiff === 1 ? (this.tw.d[0] = 0, this.tw.v[0] = twist, twist) : this.tw.to([twist], dt)[0];
    let hip = L.hip + o.hipYaw; if (hipTo != null) this.push = mix(this.push || 0, hipTo, near(30, dt)); else this.push = (this.push || 0) * Math.exp(-9 * dt); hip = clamp(hip + this.push, tw - 1.15, tw + 1.15);
    drop = this.dropS = mix(this.dropS ?? drop, drop, near(24, dt)); const pel = this.pel.to([L.side + shift[0] + idle * .028, L.h - drop, shift[1] - le[1] * .1], dt, stiff ? 9 : 7).slice(); pel[1] = L.h - drop + (pel[1] - L.h + drop) * .5;
    // braid: thrown by turning and by speeding up, bounced by each footfall
    this.braid.kick([o.bob * dts * 260 - acc[1] * dts * 60, rate * dts * -1.1]); const br = this.braid.to([.14 + clamp(vel[1] * .1, -.12, .5), clamp(-vel[0] * .06, -.3, .3)], dt);
    this.last = bar; bar.thumb = 1;
    const aL = [.6, 0, -1], aR = [-.6, 0, -1], m = (A, B) => A.map((v, i) => mix(v, B[i], arms));
    return { bar, shout, pose: { pelvis: pel, hips: [le[1] * .45, hip, o.roll - le[0] * .4], chest: [pel[0] * .55 + le[0] + idle * .006, pel[1] + .38 + breathe * .006, pel[2] + le[1]], yaw: tw, headRot: [clamp(le[1] * .3 - o.bob * .8, -.2, .25) + breathe * .012, tw * .12, -le[0] * .35 + idle * .015], footL: L.footL, footR: L.footR, pitchL: L.pitchL, pitchR: L.pitchR, toeL: L.toeL, toeR: L.toeR, kneeL: L.kneeL, kneeR: L.kneeR, poleL: m(aL, [.4, -1, 0]), poleR: m(aR, [-.4, -1, 0]), braid: [clamp(br[0], -.35, .95), 0, clamp(br[1], -.8, .8)] }, landed: L.landed && run > .5 };
  }
}

// ---- teenagers ----
export class TeenMotion {
  constructor(scale, cap) { this.legs = new Legs(scale, .1); this.cap = cap; this.L = new Spring([.3, .86, 0], 3, .62); this.R = new Spring([-.3, .86, 0], 3, .62); this.body = new Spring([0, .84, 0, 0, 1.22, .04], 2.6, .72); this.head = new Spring([.05, 0, 0], 3, .6); this.x = this.z = this.yaw = null; this.vx = this.vz = 0; this.was = ''; this.b = 0; this.face = 'flat'; }
  pose(f, dt, t) {
    const cap = this.cap, dts = Math.max(dt, .004); if (this.x == null || Math.hypot(f.x - this.x, f.z - this.z) > 2) { this.x = f.x; this.z = f.z; this.yaw = f.yaw; }
    const q = near(16, dt); if (dt > 0) { this.vx += ((f.x - this.x) / dts - this.vx) * q; this.vz += ((f.z - this.z) / dts - this.vz) * q; } this.x = f.x; this.z = f.z; this.yaw += wrap(f.yaw - this.yaw) * near(11, dt);
    const s = S(this.yaw), c = K(this.yaw), l = this.legs.step(dt, f.x, f.z, this.yaw, this.vx, this.vz), o = l.osc, run = this.legs.run, k = this.legs.k, fv = (this.vx * s + this.vz * c) / k, lv = (this.vx * c - this.vz * s) / k, T = t + f.id * 1.7;
    const block = f.state === 'block', hurt = f.state === 'flinch' && f.t < .62 || f.state === 'stun', flee = f.state === 'flee' && !f.calm; this.b += ((block ? 1 : 0) - this.b) * near(6, dt);
    // a hit throws the arms and head; the springs bring them back
    if (hurt && this.was !== f.state + f.hp) { const h = f.state === 'stun' ? 1.5 : 1; this.L.kick([3 * h, 7 * h, -2]); this.R.kick([-3 * h, 6 * h, -2]); this.head.kick([-5 * h, 3 * (f.hp % 2 ? 1 : -1) * h, 2]); this.body.kick([0, -.8, 0, -lv * .3, -.5, -clamp(fv, -4, 4) * .35 - .4]); } this.was = hurt ? f.state + f.hp : '';
    const dance = cap ? 0 : S(T * 5.2) * .5 + .5, A = o.arm; let L, R, B, H;
    if (hurt) { const w = S(f.t * 17) * .06; L = [.44, 1.42 + w, .1]; R = [-.44, 1.38 - w, .12]; B = [l.side, l.h - .03, 0, lv * .02, l.h + .37, -.1]; H = [-.22, .25 * S(f.t * 13), .1]; }
    else if (block) {
      if (cap) { const pan = S(T * .9) * .5 + S(T * 1.7) * .3; L = [.27 + .02 * pan, .63, .38]; R = [-.2 + pan * .07, 1.02 + .02 * S(T * 2.3), .5]; B = [pan * .03, .5 + .008 * S(T * 2.1), -.07, pan * .06, .87 + .008 * S(T * 2.1), .09]; H = [.24, .06 + pan * .12, .1 * pan]; }
      else { const wave = S(T * 7.5) * ease(S(T * .8) * 1.6 + .5), sway = S(T * 2.6); L = [.2, .69 + .015 * sway, .4]; R = [-.3 + .09 * wave, .9 + .07 * ease(S(T * .8) * 1.6 + .5), .42]; B = [.035 * sway, .62 + .015 * S(T * 5.2), -.09, .055 * sway, .97 + .015 * S(T * 5.2), .16]; H = [.3, .06 * sway, .13 * sway]; }
    } else if (flee) { const y = cap ? 1.02 : 1.46; L = cap ? [.27, y + A * .06, .1 - A * .27] : [.4, y + .1 * S(T * 15), .05 - A * .1]; R = cap ? [-.27, y - A * .06, .1 + A * .27] : [-.4, y - .1 * S(T * 15), .05 + A * .1]; B = [l.side, l.h, 0, l.side * .5, l.h + .375, .13]; H = [-.02, .3 * S(T * 3), 0]; }
    else { const g = this.legs.go, sw = mix(.19, .27, run), look = (1 - g) * S(T * .7) * .25; L = [.295 - .02 * Math.abs(A), mix(.865, 1, run) + .02 * Math.abs(A), .03 - A * sw]; R = cap ? [-.17 + .01 * A, 1.13 + o.bob * 1.4, .33] : [-.295 + .02 * Math.abs(A), mix(.865, 1, run) + .02 * Math.abs(A), .03 + A * sw]; B = [l.side + (1 - g) * .02 * S(T * .8), l.h - (1 - g) * .004 * dance, 0, l.side * .4 + lv * .02 + (1 - g) * .01 * S(T * .8), l.h + .378, (cap ? .035 : .015) + fv * .018]; H = cap ? [.2 - o.bob, look, 0] : [.03 + .05 * dance, look, .05 * S(T * 2.6)]; }
    const hz = hurt ? 4.5 : block ? 1.9 : this.legs.go > .5 ? 4.6 : 2.4, b = this.body.to(B, dt, hurt ? 3.5 : block || this.b > .1 ? 2 : 4.5), h = this.head.to(H, dt), low = Math.max(0, .78 - b[1]);
    const lh = this.L.to(L, dt, hz), rh = this.R.to(R, dt, hz), twist = -o.hipYaw * .85 + (block ? .08 * S(T * 1.3) : 0), wide = low * .22, bt = this.b;
    const e = this.el = mix(this.el || 0, block || hurt || flee ? 1 : 0, near(9, dt)); this.look = hurt || flee || (cap && this.b > .5) ? 'open' : 'flat';
    return { yaw: this.yaw, face: this.look, pose: { pelvis: b.slice(0, 3), chest: b.slice(3), hips: [(b[5] - b[2]) * .5 + low * .3, l.hip + o.hipYaw, o.roll], yaw: twist, headRot: h.slice(), handL: lh.slice(), handR: rh.slice(), footL: [l.footL[0] + wide, l.footL[1], l.footL[2] + low * .2], footR: [l.footR[0] - wide, l.footR[1], l.footR[2] - low * .3], pitchL: l.pitchL, pitchR: l.pitchR + (cap ? low * 1.4 : low * .3), toeL: l.toeL + low * .5, toeR: l.toeR - low * .5, kneeL: [l.kneeL[0] + low * .9, 0, l.kneeL[2]], kneeR: [l.kneeR[0] - low * .9, 0, l.kneeR[2]], poleL: [mix(.25, .8, e), mix(-.2, -.4, e), mix(-1, -.8, e)], poleR: cap ? [-.8, -.6, -.4] : [mix(-.25, -.8, e), mix(-.2, -.6, e), mix(-1, -.4, e)] } };
  }
}
