// How people move.
// Lengths are in character space. Phase 0: left foot lands.
const S = Math.sin, K = Math.cos, PI = Math.PI, TAU = PI * 2, clamp = (v, a, b) => Math.min(b, Math.max(a, v)), mix = (a, b, t) => a + (b - a) * t, ease = x => { x = clamp(x, 0, 1); return x * x * (3 - 2 * x); };
const wrap = a => ((a + Math.PI) % TAU + TAU) % TAU - Math.PI, near = (rate, dt) => 1 - Math.exp(-rate * dt);
// smooth line through [time, value, speed] points
const curve = (L, t) => { if (t <= L[0][0]) return L[0][1]; for (let i = 1; i < L.length; i++) if (t < L[i][0]) { const [a, p, m] = L[i - 1], [b, q, n] = L[i], h = b - a, u = (t - a) / h, v = 1 - u; return (1 + 2 * u) * v * v * p + u * v * v * h * m + u * u * (3 - 2 * u) * q - u * u * v * h * n; } return L[L.length - 1][1]; };
const EYE = .14; // which way the camera is, in radians
// where the Buster Sword points in its third cut. 0 is straight ahead.
const SPIN = [[.04, -TAU - 1.2, 0], [.14, -3.6, 36], [.25, 0, 28], [.36, 2.3, 10], [.46, 2.75, 0]];
// zeta below 1 overshoots
export class Spring {
  constructor(v, hz = 3, zeta = .7) { this.v = v.slice(); this.d = v.map(() => 0); this.w = hz * TAU; this.z = zeta; }
  to(target, dt, hz) { const w = hz ? hz * TAU : this.w; for (let r = Math.min(dt, .1); r > 1e-6; r -= 1 / 120) { const h = Math.min(r, 1 / 120); for (let i = 0; i < this.v.length; i++) { this.d[i] += (w * w * (target[i] - this.v[i]) - 2 * this.z * w * this.d[i]) * h; this.v[i] += this.d[i] * h; } } return this.v; }
  kick(d) { for (let i = 0; i < d.length; i++) this.d[i] += d[i]; }
}
// one foot over a full stride
function footPath(p, stance, travel, lift, run) {
  p = (p % 1 + 1) % 1; const front = travel * .52, back = front - travel;
  if (p < stance) { const u = p / stance; return { z: mix(front, back, u), y: 0, pitch: u < .18 ? mix(mix(-.24, -.08, run), 0, u / .18) : u > .55 ? ease((u - .55) / .45) * mix(.55, .8, run) : 0 }; }
  const u = (p - stance) / (1 - stance), m = -travel / stance * (1 - stance) * .55, a = u * u, b = a * u;
  return { z: (2 * b - 3 * a + 1) * back + (b - 2 * a + u) * m + (3 * a - 2 * b) * front + (b - a) * m, y: Math.pow(S(Math.PI * Math.pow(u, mix(.95, .85, run))), 1.4) * lift, pitch: u < .3 ? mix(mix(.55, .8, run), mix(.6, 1.15, run), S(u / .3 * Math.PI / 2)) : mix(mix(.6, 1.15, run), mix(-.24, -.08, run), ease((u - .3) / .7)) };
}
export class Legs {
  constructor(scale, wide = .105) { this.k = scale; this.wide = wide; this.moving = false; this.ph = 0; this.go = 0; this.run = 0; this.hip = 0; this.back = false; this.foot = null; this.blend = 1; this.dir = [0, 1]; this.v = 0; this.turn = 0; this.oe = {}; }
  // vx, vz in m/s
  step(dt, x, z, yaw, vx, vz) {
    const k = this.k, s = S(yaw), c = K(yaw), v = Math.hypot(vx, vz), u = v / k, W = this.wide;
    const out = (lx, lz) => [x + (lx * c + lz * s) * k, z + (-lx * s + lz * c) * k], into = f => { const dx = (f.x - x) / k, dz = (f.z - z) / k; return [dx * c - dz * s, dx * s + dz * c]; };
    if (!this.foot || Math.hypot(this.foot[0].x - x, this.foot[0].z - z) > 2.5) { this.foot = [1, -1].map(q => { const [fx, fz] = out(q * W, 0); return { x: fx, z: fz, y: 0, yaw: yaw + q * .14, pitch: 0, t: 1 }; }); this.hip = 0; }
    const was = this.moving; this.moving = v > (was ? .3 : .55);
    this.go += ((this.moving ? 1 : 0) - this.go) * near(9, dt); this.run += (clamp((u - 2.2) / 1.6, 0, 1) - this.run) * near(8, dt); this.v += (u - this.v) * near(14, dt);
    if (v > .15) { const dx = (vx * c - vz * s) / v, dz = (vx * s + vz * c) / v, q = near(16, dt); if (this.moving && dx * this.dir[0] + dz * this.dir[1] < -.2) this.flip = [dx, dz]; this.dir = this.flip ? this.flip.slice() : [mix(this.dir[0], dx, q), mix(this.dir[1], dz, q)]; const l = Math.hypot(...this.dir) || 1; this.dir = l < .05 ? [dx, dz] : this.dir.map(e => e / l); }
    const R = this.run, L = clamp(.52 + .27 * u, .6, this.back ? 1.3 : 1.75), stance = mix(.6, .36, R), travel = L * stance;
    // hips turn toward travel, or walk backwards past sideways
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
      // standing: a foot steps only when the body has turned or drifted too far
      if (was) F.forEach(f => { if (f.y > .015) this.lift(f, .2); });
      F.forEach((f, i) => { const q = i ? -1 : 1, o = F[1 - i], [hx, hz] = out(q * W, i ? -.035 : .035), hy = yaw + q * .16, off = Math.hypot(hx - f.x, hz - f.z) / k, tw = Math.abs(wrap(hy - f.yaw));
        if (f.t >= 1) { f.pitch *= Math.exp(-14 * dt); f.y *= Math.exp(-20 * dt); if ((off > .12 || tw > .55) && (o.t >= 1 || o.t > .6 || off > .34 || tw > 1.3)) this.lift(f, tw > 1 || off > .3 ? .15 : .21); }
        if (f.t < 1) { f.t = Math.min(1, f.t + dt / f.len); const w = ease(f.t); f.x = mix(f.fx, hx, w); f.z = mix(f.fz, hz, w); f.yaw = f.fa + wrap(hy - f.fa) * w; f.y = Math.max(0, f.fy * (1 - w)) + S(Math.PI * f.t) * .075; f.pitch = mix(f.fp, 0, w) + S(Math.PI * f.t) * .3; f.land = f.t === 1; } else f.land = false; });
      hip = clamp((wrap(F[0].yaw - yaw) + wrap(F[1].yaw - yaw)) / 2, -.8, .8);
    }
    this.hip += wrap(hip - this.hip) * near(this.moving ? 13 : 16, dt); if (v < .2 && Math.abs(this.hip) < .001) this.hip = 0;
    const g = this.go, m = TAU * (this.ph - stance / 2), osc = { bob: g * mix(.016, -.034, R) * K(2 * m), side: g * mix(.03, .012, R) * K(m), hipYaw: -g * mix(.13, .2, R) * K(TAU * this.ph) * (this.back ? -.6 : 1), roll: g * mix(.055, .03, R) * K(m), arm: K(TAU * this.ph) * g * (this.back ? -.5 : 1) };
    if (reflip && this.o) for (const n in osc) this.oe[n] = this.o[n] - osc[n]; for (const n in osc) { this.oe[n] = (this.oe[n] || 0) * Math.exp(-12 * dt); osc[n] += this.oe[n]; } this.o = osc;
    const stepping = !this.moving ? F.reduce((q, f, i) => q + (f.t < 1 ? (i ? 1 : -1) * S(Math.PI * f.t) : 0), 0) : 0;
    const [lf, rf] = F.map(into), toe = F.map(f => wrap(f.yaw - yaw)), knee = (t, q) => [S(t) + q * .12 * K(t), 0, K(t) - q * .12 * S(t)];
    // sink so the legs reach
    const reach = Math.max(...F.map((f, i) => { const q = i ? rf : lf; return Math.hypot(q[0], q[1]) - (f.pitch > 0 ? f.pitch * .08 : 0) - f.y * .6; })), sink = clamp((reach - .1) * .2, 0, .09);
    this.sink = mix(this.sink ?? sink, sink, near(18, dt));
    return { footL: [lf[0], F[0].y, lf[1]], footR: [rf[0], F[1].y, rf[1]], pitchL: F[0].pitch, pitchR: F[1].pitch, toeL: toe[0], toeR: toe[1], kneeL: knee(toe[0], 1), kneeR: knee(toe[1], -1), h: .842 - (this.low = mix(this.low || 0, this.moving && this.back ? .03 : 0, near(10, dt))) - this.sink - g * mix(.004, .03, R) + osc.bob, side: osc.side * K(this.hip) + stepping * .02, hip: this.hip, osc, stance, landed: F.some(f => f.land) };
  }
  lift(f, len) { f.t = 0; f.len = len; f.fx = f.x; f.fz = f.z; f.fy = f.y; f.fa = f.yaw; f.fp = f.pitch; }
}
// ranger
// legs follow movement, the rest follows the cursor
const REACH = .44, BODY = .17, SHOULDER = .33, HEAD = .46; // from a shoulder to a hand, from the middle of her body to a handle beside it, and from where her chest bends up to her shoulders and her head
export class RangerMotion {
  constructor(scale) { this.legs = new Legs(scale); this.lean = new Spring([0, 0], 2.6, .62); this.tw = new Spring([0], 3.4, .72); this.hand = new Spring([0, 0, 0], 3.2, .5); this.sway = new Spring([0, 0], 2.6, .62); this.rush = this.late = 0; this.braid = new Spring([.15, 0], 1.9, .32); this.pel = new Spring([0, .84, 0], 5, .75); this.last = null; this.act = null; this.off = this.offT = 0; this.v = [0, 0]; this.yaw = null; this.rest = 9; this.arms = 0; }
  // up: which way the back of a blade faces. The broom ignores it.
  static READY = { a: [.18, .96, .26], d: [-.42, .8, .22], tL: .05, tR: .24, up: [0, .2, -1] };
  // how each held item is carried. twist: shoulders. A null grip leaves that hand free: L and R say where it goes.
  // back and rise: recoil. dash: how much further it goes as she leans. right: the same, only when she leans to her right. away: the same for each unit she leans back, less and less from .15 on, as her belly stays where it is.
  static CARRY = {
    shovel: { a: [.18, .94, .25], d: [-.42, .8, .16], up: [0, .2, -1], dash: [.04, -.04, .04] }, hammer: { a: [.06, .88, .28], d: [-.78, .45, .42], up: [0, .2, -1], butt: .32 }, // The camera looks down at 45 degrees. A blade that points at it disappears, so these two stay low or lie flat.
    ninja: { a: [-.06, .96, .27], d: [-.85, -.2, -.75], up: [1, .15, -.4], turn: -.3 }, buster: { a: [-.09, 1.3, .44], d: [-.3, .1, -1], up: [1, .1, -.3], turn: -.42, butt: .19, over: { a: [-.1, 1.15, .46], d: [-.9, .7, .7] }, dash: [-.2, -.06, -.06] },
    paintgun: { a: [-.14, 1.02, .24], d: [.05, 0, 1], twist: -.62, back: .05, rise: .1, dash: [.02, -.08, -.05] }, handgun: { a: [-.02, 1.22, .4], d: [.02, 0, 1], twist: -.08, back: .07, rise: .35 }, ak47: { a: [-.1, 1.15, .17], d: [.05, 0, 1], twist: -.72, back: .05, rise: .07 }, rocket: { a: [-.31, 1.2, .19], d: [.05, .02, 1], twist: -.6, back: .16, rise: .22, right: [-.04, 0, -.04] },
    airhorn: { a: [-.25, 1.06, .3], d: [.12, .35, 1], one: true }, ball: { a: [0, 1.02, .4], d: [0, 0, 1], two: .25, away: [0, 1.2, 1.1], right: [0, 0, .02] }, spear: { a: [-.2, 1.02, -.36], d: [.12, .06, 1], twist: .35 }, boomerang: { a: [-.27, 1, .32], d: [0, 1, .25], one: true }, fireball: { a: [-.24, 1.38, .4], d: [0, 0, 1], palm: true },
  };
  static swat(phi) { const y = phi * .85; return { a: [.02 * K(y) + .28 * S(y), 1.05, .28 * K(y)], d: [S(phi) * .96, -.02, K(phi)], tL: .05, tR: .2, up: [-K(phi), 0, S(phi)] }; }
  // overhead it goes beside the hat
  static lift(ang) { const s = S(clamp(ang, 0, 1.6)); return { a: [-.22 * s, 1 + .24 * s, .3 - .02 * s], d: [-.4 * s * s, S(ang), K(ang)], tL: .05, tR: .24, up: [0, K(ang), -S(ang)] }; }
  static blend(A, B, w) { const m = (a, b) => a.map((v, i) => mix(v, b[i], w)); const g = (a, b) => b == null ? null : a == null ? b : mix(a, b, w); return { a: m(A.a, B.a), d: m(A.d, B.d), tL: g(A.tL, B.tL), tR: g(A.tR, B.tR), up: m(A.up || [0, 1, 0], B.up || [0, 1, 0]) }; }
  // the same, but the item turns at an even speed, round the body: by way of `over`, or up and over when the two point apart
  static swing(A, B, w, over) {
    const r = RangerMotion.blend(A, B, w), unit = v => { const l = Math.hypot(...v) || 1; return v.map(q => q / l); }, a = unit(A.d), b = unit(B.d), dot = (u, v) => clamp(u[0] * v[0] + u[1] * v[1] + u[2] * v[2], -1, 1), arc = (u, v, t) => { const g = Math.acos(dot(u, v)), q = S(g); return q < .01 ? u.map((e, i) => mix(e, v[i], t)) : u.map((e, i) => (e * S(g * (1 - t)) + v[i] * S(g * t)) / q); }, near = dot(a, b), apart = Math.max(0, -near), u = over ? ease((.6 - near) / .8) : 0; // no detour between two places close together
    if (u) r.a = r.a.map((v, i) => v + 2 * w * (1 - w) * u * (over.a[i] - (A.a[i] + B.a[i]) / 2));
    if (!u && !apart) r.d = arc(a, b, w); else { const m = unit([a[0] + b[0], a[1] + b[1] + apart, a[2] + b[2] + apart * .6]), o = u ? unit(m.map((v, i) => mix(v, over.d[i], u))) : m; r.d = arc(arc(a, o, w), arc(o, b, w), w); } return r;
  }
  // how far the tip of an item `len` long is from one place to the other
  static gap(A, B, len) { const a = Math.hypot(...A.d) || 1, b = Math.hypot(...B.d) || 1; return Math.hypot(...A.a.map((v, i) => v - B.a[i] + (A.d[i] / a - B.d[i] / b) * len)); }
  // The three cuts of the Buster Sword. sd: 1 goes right to left. q: seconds. e: 0 to 1 through the cut.
  // 0 falls from the shoulder, 1 rises back, 2 is a full turn in the air. spin turns the whole body. lift: metres off the sand.
  // yaw: seen with its plane in line with the camera a cut looks flat, so there it stays higher and the blade rolls toward the camera.
  static cut(n, q, sd, W, G, yaw, roll = 0) {
    if (n === 2) q = q < W.from ? q * .14 / W.from : .14 + (q - W.from) * .22 / W.sweep; // the turn is timed for the Buster Sword
    const u = clamp((q - W.from) / W.sweep, 0, 1), e = u * u * (3 - 2 * u), on = ease((q - W.from - W.sweep + .02) / .1), flat = n < 2 ? Math.max(0, K(yaw + (n ? 1 : -1) * sd * PI / 2 - EYE)) : 0; let az, el, y, spin = 0, lift = 0, dEl, phi;
    if (n < 2) { const h = n ? 1 - e : e; az = sd * (mix(-1.55, n ? 1.3 : 1.5, e) + (n ? .1 : .35) * on); el = mix((n ? 1.1 : 1.15) + .1 * flat, -.42 + .28 * flat, h) + (n ? 0 : -.08) * on; y = mix(n ? 1.2 : 1.34, .92, h); dEl = n ? 1.7 : -1.7; phi = az; }
    else { // meets the rule's sweep straight ahead, a full turn after it starts
      const turn = curve(SPIN, q); phi = sd * mix(-1.2, 1.35, ease((q - .08) / .28)); spin = sd * turn - phi; az = phi; el = mix(-.3, .12, ease(q / .14)) - .42 * ease((q - .23) / .13); y = 1.12 - .24 * ease((q - .24) / .12); lift = .34 * S(PI * clamp((q - .05) / .25, 0, 1)); dEl = 0;
    }
    const r = phi * .85, ce = K(el), se = S(el), da = sd * 3 * ce, d = [S(az) * ce, se, K(az) * ce]; // the edge leads, so the back faces where it came from
    const up = [-K(az) * da + S(az) * se * dEl, -ce * dEl, S(az) * da + K(az) * se * dEl], c = [S(EYE - yaw - spin) * .71, .7, K(EYE - yaw - spin) * .71], f = [d[1] * c[2] - d[2] * c[1], d[2] * c[0] - d[0] * c[2], d[0] * c[1] - d[1] * c[0]], l = Math.hypot(...up), way = roll || (f[0] * up[0] + f[1] * up[1] + f[2] * up[2] < 0 ? -1 : 1), k = way * l * (n < 2 ? .6 + .9 * flat : 0);
    return { bar: { a: [.02 * K(r) + .28 * S(r), y, .28 * K(r) + (n === 1 ? .15 * e : 0)], d, up: up.map((v, i) => v + f[i] * k), tL: G.left, tR: G.right }, phi, e, spin, lift, way };
  }
  // stab: the whole length goes forward with the dash. e: 0 pulled back, 1 all the way out
  static stab(e, G) { return { a: [mix(-.26, -.12, e), mix(1.04, .96, e), mix(-.02, .5, e)], d: [mix(.12, .02, e), mix(.08, -.06, e), 1], up: [0, 1, 0], tL: G.left, tR: G.right }; }
  // The end of the handle passes beside her, not through her, and both hands stay in reach. It goes on her right, or in front of her on the left when the item points right. butt: how far it goes on behind bar.a. The body is a round post from the hips to the chest.
  static beside(bar, butt, hips, chest, yaw) {
    const unit = v => { const l = Math.hypot(...v) || 1; return v.map(q => q / l); }, dot = (u, v) => u[0] * v[0] + u[1] * v[1] + u[2] * v[2], d = unit(bar.d), u = unit(chest.map((v, i) => v - hips[i])), k = dot(d, u), f = d.map((v, i) => v - u[i] * k), flat = Math.hypot(...f); if (flat < .05) return bar;
    const n = f.map(v => v / flat), c = [u[2] * n[1] - u[1] * n[2], u[0] * n[2] - u[2] * n[0], u[1] * n[0] - u[0] * n[1]], a = bar.a.map((v, i) => v - hips[i]), z = dot(a, n) - butt * flat, x = dot(a, c), tall = dot(a, u) - k * dot(a, n) / flat, R = BODY + .08 * ease((tall - .22) / .15), w = ease((n[0] * S(yaw) + n[2] * K(yaw) + .3) / .4) * ease((R - z) / .06) * ease((flat - .05) / .3), need = Math.sqrt(R * R - clamp(z, 0, R) ** 2), t = ease((-n[0] - .35) / .3), out = (Math.max(0, need - x) * (1 - t) + Math.min(0, -need - x) * t) * w; if (!out) return bar;
    const b = bar.a.map((v, i) => v + c[i] * out), r = [K(yaw), 0, -S(yaw)], m = dot(r, u), far = [[1, bar.tL], [-1, bar.tR]].map(([e, t]) => { const q = b.map((v, i) => v + d[i] * t - hips[i] - u[i] * .475 - (r[i] - u[i] * m) * .158 * e), g = dot(q, d); return Math.sqrt(Math.max(0, REACH * REACH - dot(q, q) + g * g)) - g; }), on = Math.min(...far) * Math.min(1, Math.abs(out) / .06);
    return { ...bar, a: b.map((v, i) => v + d[i] * on) };
  }
  // How far her shoulders go when her chest leans by v and her hips drop. The head (tall) goes further down than they do, so what she aims does too.
  static follow(v, drop, tall) { const l = Math.hypot(v[0], .38, v[1]); return [v[0] / l * SHOULDER, (.38 / l - 1) * tall - drop, v[1] / l * SHOULDER]; }
  // G: the item in hand, from js/gear.js. null is the broom. C.now: the numbers of the swing going on. C.len: from the hands to the tip. C.ground: height of the sand.
  pose(p, dt, t, C = {}, G = null) {
    const R = RangerMotion, hold = G && R.CARRY[G.name], k = this.legs.k, dts = Math.max(dt, .004), len = C.len || 1.4, a = p.act, mode = a || (p.air ? p.air.dive ? 'dive' : 'air' : p.y > .05 ? 'drop' : p.hold > .1 ? 'hold' : 'free'), fresh = mode !== this.mode || G?.name !== this.item;
    // What she was doing may stop at any moment, and her aim can turn at once. The rest of the turn, or of a spin, goes on for a moment, the short way round.
    if (fresh || Math.abs(wrap(p.yaw - (this.aim ?? p.yaw))) > .1 + 25 * dts) { this.off = wrap((this.drawn ?? p.yaw) - p.yaw); this.offT = 0; const q = this.spun || 0, qs = S(q), qc = K(q); if (q) for (const f of this.legs.foot || []) { const x = f.x - p.x, z = f.z - p.z; f.x = p.x + x * qc + z * qs; f.z = p.z - x * qs + z * qc; f.yaw += q; } this.spun = 0; } this.aim = p.yaw; this.offT += dt;
    const yaw = p.yaw + this.off * (1 - ease(this.offT / clamp(Math.abs(this.off) * .07, .05, .15))), s = S(yaw), c = K(yaw), L = this.legs.step(dt, p.x, p.z, yaw, p.vx, p.vz), o = L.osc, run = this.legs.run, go = this.legs.go;
    const ax = (p.vx - this.v[0]) / dts, az = (p.vz - this.v[1]) / dts; if (dt > 0) this.v = [p.vx, p.vz]; const acc = [clamp((ax * c - az * s) * .009, -.2, .2), clamp((ax * s + az * c) * .009, -.2, .2)], vel = [clamp((p.vx * c - p.vz * s) / k, -8, 8), clamp((p.vx * s + p.vz * c) / k, -8, 8)];
    const rate = clamp(wrap(yaw - (this.yaw ?? yaw)) / dts, -14, 14); this.yaw = yaw;
    let lean = [vel[0] * .022 + acc[0], .02 + vel[1] * (vel[1] > 0 ? .032 : .018) + acc[1]], twist = -o.hipYaw * .75, drop = 0, shift = [0, 0], shout = false, arms = 0, hipTo = null, stiff = 0;
    const breathe = S(t * 1.9) * (1 - go), idle = (ease(S(t * .75) * 1.1 + .5) * 2 - 1) * (1 - go);
    if (hold?.turn && G.style === 'swing') twist += hold.turn; const over = hold?.over; let free = (() => { const b = hold && G.style === 'swing' ? hold : R.READY, y = (twist - (hold?.turn || 0)) * .9 + (this.tw.v[0] - (hold?.turn || 0)) * .25, q = [b.a[0] * K(y) + b.a[2] * S(y), 0, -b.a[0] * S(y) + b.a[2] * K(y)], h = this.hand.to([o.arm * .035, o.bob * .8 + breathe * .006, -Math.abs(o.arm) * .02], dt); return { ...b, a: [q[0] + h[0] + L.side * .6, b.a[1] + (L.h - .842) + h[1] - run * .02, q[2] + h[2] + this.lean.v[1] * .5], d: [b.d[0] + o.arm * .13, b.d[1], b.d[2] + run * .18 + breathe * .01], ...(hold && { tL: G.left, tR: G.right }) }; })();
    const aimed = hold && G.style !== 'swing', tilt = lean.slice(); let hands = null; if (aimed) { // aimed and thrown
      const u = G.age, kick = u < 1 ? Math.exp(-u * (G.name === 'rocket' ? 6 : 13)) : 0, h = this.hand.v, sway = [h[0] * .5, (L.h - .842) + h[1] * .6, 0], A = hold.a.map((v, i) => v + sway[i]), D = hold.d.slice(); arms = 1; twist = hold.twist ?? twist * .5; lean = [lean[0], lean[1] + .03]; free = { a: A, d: D, tL: G.left, tR: G.right, up: [0, 1, 0] };
      if (G.style === 'aim' && !hold.one) { A[2] -= hold.back * kick; D[1] += hold.rise * kick; lean[1] -= hold.back * kick * 1.4; twist += hold.back * kick; }
      else if (hold.one && G.style === 'aim') { const w = u < .75 ? ease(u / .07) * (1 - ease((u - .5) / .25)) : 0; free.tL = null; A[0] = mix(A[0], -.16, w); A[1] = mix(A[1], 1.56, w) + w * S(t * 70) * .006; A[2] = mix(A[2], .34, w); hands = { L: [mix(.27, .2, w), mix(.9, 1.66, w), mix(.08, .02, w)] }; lean[1] -= .09 * w; shout = w > .5; }
      else { // thrown: the arm goes over the top, then comes back
        const w = u < .5 ? 1 - ease((u - .16) / .34) : 0, f = ease(u / .1), y0 = L.h - .842, over = [-.24, mix(1.72, 1.2, f) + y0, mix(.02, .52, f)], rest = [-.27, .95 + y0, .2 + o.arm * -.12];
        if (hold.two) { free.tL = free.tR = null; const q = hold.two, c0 = G.gone ? [0, 1.02 + y0, .34] : A, y = mix(c0[1], mix(1.75, 1.25, f), w), z = mix(c0[2], mix(.1, .5, f), w); hands = { L: [q, y, z - .02], R: [-q, y, z - .02] }; if (G.gone) hands = { L: [mix(.28, .2, w), mix(.9 + y0, y, w), mix(.12 + o.arm * .12, z, w)], R: [mix(-.28, -.2, w), mix(.9 + y0, y, w), mix(.12 - o.arm * .12, z, w)] }; }
        else if (G.gone || hold.palm) { free.tL = free.tR = null; const q = hold.palm && !G.gone ? [-.24, 1.13 + y0, .37] : rest; hands = { L: [mix(.28, .34, w), .92 + y0 + .1 * w, .1 + o.arm * .12], R: q.map((v, i) => mix(v, over[i], w)) }; }
        else if (hold.one) { free.tL = null; hands = { L: [.28, .92 + y0, .1 + o.arm * .12] }; }
        twist = mix(twist, mix(.5, -.55, f), w); lean[1] += mix(-.06, .16, f) * w; shout = w > .4;
      }
    }
    let bar = free, spin = 0, lift = 0, step = null, from = 0; const N = a && C.now, grip = G || { left: .05, right: .2 }, kind = !a ? '' : a.k === 'heavy' ? 'heavy' : G?.name === 'buster' && a.k === 'swat' || N.style === 'spin' ? 'turn' : N.style || 'cut';
    if (a !== this.act) { this.act = a; if (a) { this.way = 0; this.fromTw = this.tw.v[0]; } else if (!this.keep) this.end = null; this.keep = null; }
    if (kind === 'turn') { // hips lead, then the chest, then the blade
      const W = N, q = a.t, sd = a.side, n = N.style === 'spin' ? 2 : a.combo || 0, c = R.cut(n, q, sd, W, grip, yaw, this.way), e = c.e, w = ease(q / (from = n === 2 ? .06 : W.from)), low = n === 1 ? 1 - e : e, B = S(clamp(q / W.time, 0, 1) * PI); this.way = c.way; bar = c.bar; stiff = 1; arms = w; shout = true; lift = c.lift;
      twist = mix(this.fromTw, c.phi * .8, w); hipTo = sd * mix(-.5, .6, ease((q - W.from + .05) / (W.sweep * .9)));
      if (n < 2) { lean = [sd * mix(-.13, .13, e) * w, mix(lean[1], mix(-.12, .3, low), w)]; drop = mix(0, mix(.01, .13, low), w); shift = [sd * mix(-.06, .06, e) * w, mix(-.07, .12, e) * w]; step = { w: (1 - go) * ease((q - .04) / .13), u: clamp((q - .04) / .13, 0, 1), s: sd, far: .3 }; }
      else { const at = W.from + W.sweep; const land = ease((q - at + .09) / .09); spin = c.spin; if (q > at + .02) spin *= 1 - ease((q - at - .02) / .25); lean = [sd * .1 * B, mix(.1, .28, land)]; drop = mix(.1 * w * (1 - ease((q - .05) / .08)), .19, land); shift = [0, .08 * land]; step = { w: (1 - go) * land, u: 1, s: -sd, far: .26 }; }
    } else if (kind === 'cut') { // starts from wherever the last swat ended
      const W = N, q = a.t, sd = a.side, wind = clamp(q / W.from, 0, 1), u = clamp((q - W.from) / W.sweep, 0, 1), e = u * u * (3 - 2 * u), over = .16 * ease((q - W.from - W.sweep + .01) / .06), half = Math.min(W.half || 1.4, 1.5), phi = sd * (mix(-half, half, e) + over);
      from = W.from; bar = R.swat(q < from ? -sd * half : phi); if (hold) { bar.tL = G.left; bar.tR = G.right; if (sd < 0) bar.up = bar.up.map(v => -v); } twist = q < W.from ? mix(this.fromTw, -sd * .98, ease(wind)) : phi * (hold?.butt && phi < 0 ? .4 : .85); stiff = 1; arms = q < W.from ? ease(wind) : 1;
      hipTo = sd * mix(-.3, .42, ease((q - .01) / .12)); lean = [lean[0] + sd * mix(-.03, .05, e), lean[1] + .1]; drop = .045 * S(clamp(q / .3, 0, 1) * Math.PI); shift = [sd * mix(-.035, .045, e), .03]; shout = true;
      if (N.step || N.lunge) { const f = ease(q / W.from) * (1 - ease((q - W.to) / .12)); step = { w: (1 - go) * f, u: clamp(q / (W.from + .05), 0, 1), s: sd, far: .24 }; lean[1] += (a.k === 'dash' ? .24 : .07) * f; if (a.k === 'dash') drop += .1 * f; }
    } else if (kind === 'thrust') {
      const q = a.t, L = N.lunge, w = ease(q / (from = .035)), e = ease((q - .015) / (L.to - .05)); bar = R.stab(e, grip); arms = w; stiff = 1; shout = true; twist = mix(this.fromTw, mix(-.5, .42, e), w); hipTo = mix(-.2, .3, e); lean = [0, mix(.1, .42, e) * w]; drop = .15 * e; shift = [0, .1 * e]; step = { w: e, u: 1, s: 1, far: .42 };
    } else if (kind === 'heavy' || kind === 'smash') {
      const smash = kind === 'smash', q = a.t, hit = N.hit, u = clamp(q / hit, 0, 1), e = smash ? ease((u - .5) / .5) : u * u, after = clamp((q - hit) / .3, 0, 1), rec = S(after * Math.PI) * (1 - after) * .22; bar = R.lift(mix(2.15, -.5, e) + rec); from = smash ? hit * .35 : 0; if (hold) { bar.tL = G.left; bar.tR = G.right; } arms = 1; stiff = 1; twist = mix(this.fromTw, mix(.12, 0, e), ease(q / .07)); lean = [0, mix(-.16, .34, e) - after * .06]; drop = mix(-.01, .15, e); shift = [0, mix(-.05, .07, e)]; shout = true; if (smash) { lift = .42 * S(PI * clamp((u - .08) / .92, 0, 1)); step = { w: ease((u - .8) / .2) * (1 - go), u: 1, s: 1, far: .3 }; }
    } else if (p.hold > .1) {
      const q = ease((p.hold - .1) / .3), full = p.hold > C.heavy.charge ? 1 : 0; bar = R.blend(free, { ...R.lift(2.15), ...(hold && { tL: G.left, tR: G.right }) }, q); bar.a = [bar.a[0] + full * S(t * 48) * .008, bar.a[1], bar.a[2]]; arms = q; stiff = .5; twist = mix(twist, .16, q); lean = [lean[0], mix(lean[1], -.15, q)]; drop = .05 * q; shift = [0, -.045 * q]; shout = true; this.rest = 0; this.end = null;
    } else {
      if (this.plant > 0 && !p.air) { // the weapon stays in the sand for a moment after a dive
        const w = ease(this.plant / .3); this.plant -= dt; const l = R.lift(-.42); l.tL = grip.left; l.tR = grip.right; bar = R.swing(l, free, 1 - w, over); arms = w; stiff = 1; lean = [0, mix(lean[1], .42, w)]; drop = .24 * w; shift = [0, .05 * w]; step = { w: w * (1 - go), u: 1, s: 1, far: .3 }; shout = true; this.rest = 9; this.end = null;
      }
      this.rest += dt; if (this.rest < .36 && this.end) { const w = ease(this.rest / .36); bar = R.swing(this.end, free, w, over); arms = 1 - w; stiff = 0; }
    }
    if (p.air?.dive) this.plant = !G || G.style === 'swing' ? .44 : 0; else if (a) this.plant = 0; const cut = a ? (N.reach ? N.to + .015 : N.radius ? N.hit + .18 : N.lunge.to + .02) : 0; // when recovery starts
    if (a && a.t > cut) { const w = ease((a.t - cut) / .36); this.keep ??= { bar, twist, lean, drop, shift }; const e = this.keep; bar = R.swing(e.bar, free, w, over); if (step) step.w *= 1 - w; arms = 1 - w; twist = mix(e.twist, -o.hipYaw * .75 + (hold?.turn || 0), w); lean = e.lean.map((v, i) => mix(v, [vel[0] * .022, .02 + vel[1] * .03][i], w)); drop = e.drop * (1 - w); shift = e.shift.map(v => v * (1 - w)); this.rest = a.t - cut; if (w > .35) hipTo = null; } else if (a) this.keep = null;
    if (a) this.end = this.keep?.bar || bar; else if (p.hold > .1) this.end = null;
    const dash = v => p.dashT > 0 ? [v[0] * 1.8, v[1] * 1.6 + .16] : v; if (p.dashT > 0) { lean = dash(lean); drop = .14; }
    // a dash in the air ends the jump: she drops with the weapon up, and a dash attack shows at once
    const fly = p.air ? clamp((p.air.t || 0) / (p.air.dur || 1), 0, 1) : p.y > .05 ? .5 : 0, up = fly > 0 ? ease(fly * 6) : 0; if (up) { drop = 0; lean = [0, mix(-.1, .34, ease((fly - .45) / .5))]; if (!a && (!G || G.style === 'swing')) { const l = R.lift(mix(2.2, -.2, ease((fly - .5) / .45))); if (hold) { l.tL = G.left; l.tR = G.right; } bar = !p.air || p.air.dive ? l : R.swing(bar, l, up * .55, over); arms = 1; } shout = true; }
    drop = this.dropS = mix(this.dropS ?? drop, drop, near(24, dt));
    { // What she holds goes with her shoulders: always if it is aimed or thrown, only in a dash and just after if it is swung. Recoil, throws and swings have their own moves.
      const go = p.dashT > 0 && !up && !a; this.rush = a ? 0 : mix(this.rush, go ? 1 : 0, near(24, dt)); this.late = go ? 1 : a || up ? 0 : this.late * Math.exp(-3 * dt); if (!aimed && a) this.sway.v = [0, 0], this.sway.d = [0, 0];
      const v = this.sway.to(aimed ? up ? lean : dash(tilt).map((e, i) => e - i * .02) : lean.map(e => e * this.late), dt), F = R.follow(v, aimed ? drop : .14 * this.rush, aimed ? HEAD : SHOULDER); if (!aimed) F.forEach((e, i) => { F[i] = e * .9 - (i === 2 ? v[1] * .5 : 0); }); // a swung item goes .5 of the way forward already
      if (hold?.dash) { const w = ease(Math.hypot(...v) / .3); hold.dash.forEach((e, i) => { F[i] += e * w; }); } [[!G?.gone && hold?.away, Math.tanh(Math.max(0, -v[1]) / .15) * .15], [hold?.right, ease(-v[0] / .25)]].forEach(([q, w]) => q && q.forEach((e, i) => { F[i] += e * w; })); const to = q => q.map((e, i) => e + F[i]); bar = { ...bar, a: to(bar.a) }; for (const n in hands) hands[n] = to(hands[n]);
    }
    // from the last pose to this one. The further the tip has to go, the longer it takes.
    if (fresh) { this.mode = mode; const far = this.last ? R.gap(this.last, bar, len) : 0; if (G?.name !== this.item) { this.item = G?.name; from = Math.max(from, .16); } this.was = far > .2 || from ? this.last : null; this.wasT = 0; this.wasFor = Math.max(from, clamp(far * .07, 0, a ? .12 : p.air?.dive ? .08 : .28)); }
    if (this.was) { const w = ease((this.wasT += dt) / this.wasFor); if (w < 1) bar = R.swing(this.was, bar, w, a ? null : over); else this.was = null; }
    lift = this.up = Math.max(lift, (this.up || 0) - 4 * dts); if (lift < .001) lift = 0;
    if (C.ground && (!G || G.style === 'swing')) { // the tip stays out of the sand
      const l = Math.hypot(...bar.d) || 1, d = bar.d.map(v => v / l), q = yaw + spin, X = bar.a[0] + d[0] * len, Z = bar.a[2] + d[2] * len, low = ((C.ground(p.x + (X * K(q) + Z * S(q)) * k, p.z + (Z * K(q) - X * S(q)) * k) - C.ground(p.x, p.z) - (p.y || 0) - lift) / k - .05 - bar.a[1]) / len;
      if (d[1] < low) { const y = clamp(low, -.95, .95), h = Math.sqrt((1 - y * y) / Math.max(1e-6, 1 - d[1] * d[1])); bar = { ...bar, d: [d[0] * h, y, d[2] * h] }; }
    }
    this.arms = arms; const le = this.lean.to(lean, dt, stiff ? 6 : 0), tw = stiff === 1 ? (this.tw.d[0] = 0, this.tw.v[0] = twist, twist) : this.tw.to([twist], dt)[0];
    let hip = L.hip + o.hipYaw; if (hipTo != null) this.push = mix(this.push || 0, hipTo, near(30, dt)); else this.push = (this.push || 0) * Math.exp(-9 * dt); hip = clamp(hip + this.push, tw - 1.15, tw + 1.15);
    const pel = this.pel.to([L.side + shift[0] + idle * .028, L.h - drop, shift[1] - le[1] * .1], dt, stiff ? 9 : 7).slice(); pel[1] = L.h - drop + (pel[1] - L.h + drop) * .5;
    this.braid.kick([o.bob * dts * 260 - acc[1] * dts * 60, rate * dts * -1.1]); const br = this.braid.to([.14 + clamp(vel[1] * .1, -.12, .5), clamp(-vel[0] * .06, -.3, .3)], dt);
    if (up) { const q = up * (1 - ease((fly - .85) / .15)); L.footL = [.13, mix(L.footL[1], .34, q), mix(L.footL[2], .16, q)]; L.footR = [-.13, mix(L.footR[1], .2, q), mix(L.footR[2], -.2, q)]; L.pitchL = .3 * q; L.pitchR = .9 * q; L.kneeL = [.15, 0, 1]; L.kneeR = [-.15, 0, 1]; }
    if (step?.w > 0) { const k = step.w, z = step.far, s = step.s; L.footR = [L.footR[0] - .05 * k, L.footR[1] + (s > 0 ? .1 * S(PI * step.u) : 0), L.footR[2] + (s > 0 ? z : -z * .6) * k]; L.footL = [L.footL[0] + .05 * k, L.footL[1] + (s < 0 ? .1 * S(PI * step.u) : 0), L.footL[2] + (s < 0 ? z : -z * .6) * k]; if (s > 0) L.pitchL += .35 * k; else L.pitchR += .35 * k; }
    if (lift > 0) { const k = Math.min(1, lift / .2); L.footL = [.14, mix(L.footL[1], .16, k), mix(L.footL[2], .12, k)]; L.footR = [-.14, mix(L.footR[1], .24, k), mix(L.footR[2], -.16, k)]; L.pitchL = .3 * k; L.pitchR = .8 * k; }
    this.last = bar; const chest = [pel[0] * .55 + le[0] + idle * .006, pel[1] + .38 + breathe * .006, pel[2] + le[1]]; if (hold?.butt) bar = R.beside(bar, hold.butt, pel, chest, tw); bar.thumb = 1; this.spun = spin; this.drawn = yaw + spin;
    const aL = [.6, 0, -1], aR = [-.6, 0, -1], m = (A, B) => A.map((v, i) => mix(v, B[i], arms));
    return { bar, shout, yaw, spin, lift, pose: { ...(hands?.L && { handL: hands.L }), ...(hands?.R && { handR: hands.R }), pelvis: pel, hips: [le[1] * .45, hip, o.roll - le[0] * .4], chest, yaw: tw, headRot: [clamp(le[1] * .3 - o.bob * .8, -.2, .25) + breathe * .012, tw * .12, -le[0] * .35 + idle * .015], footL: L.footL, footR: L.footR, pitchL: L.pitchL, pitchR: L.pitchR, toeL: L.toeL, toeR: L.toeR, kneeL: L.kneeL, kneeR: L.kneeR, poleL: m(aL, [.4, -1, 0]), poleR: m(aR, [-.4, -1, 0]), braid: [clamp(br[0], -.35, .95), 0, clamp(br[1], -.8, .8)] }, landed: L.landed && run > .5 };
  }
}
// teenagers
export class TeenMotion {
  constructor(scale, cap) { this.legs = new Legs(scale, .1); this.cap = cap; this.L = new Spring([.3, .86, 0], 3, .62); this.R = new Spring([-.3, .86, 0], 3, .62); this.body = new Spring([0, .84, 0, 0, 1.22, .04], 2.6, .72); this.head = new Spring([.05, 0, 0], 3, .6); this.x = this.z = this.yaw = null; this.vx = this.vz = 0; this.was = ''; this.b = 0; this.face = 'flat'; }
  pose(f, dt, t) {
    const cap = this.cap, dts = Math.max(dt, .004); if (this.x == null || Math.hypot(f.x - this.x, f.z - this.z) > 2) { this.x = f.x; this.z = f.z; this.yaw = f.yaw; }
    const q = near(16, dt); if (dt > 0) { this.vx += ((f.x - this.x) / dts - this.vx) * q; this.vz += ((f.z - this.z) / dts - this.vz) * q; } this.x = f.x; this.z = f.z; this.yaw += wrap(f.yaw - this.yaw) * near(11, dt);
    const s = S(this.yaw), c = K(this.yaw), l = this.legs.step(dt, f.x, f.z, this.yaw, this.vx, this.vz), o = l.osc, run = this.legs.run, k = this.legs.k, fv = (this.vx * s + this.vz * c) / k, lv = (this.vx * c - this.vz * s) / k, T = t + f.id * 1.7;
    const block = f.state === 'block', hurt = f.state === 'flinch' && f.t < .62 || f.state === 'stun', flee = f.state === 'flee' && !f.calm; this.b += ((block ? 1 : 0) - this.b) * near(6, dt);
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
