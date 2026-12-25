import { chop, READY, STEP } from './lib.js';
const { PI, sin: S, cos: C, max, min, abs, exp } = Math, ease = u => u * u * (3 - 2 * u), clamp = (v, a, b) => min(b, max(a, v));
// Heavy heads sit out to her right, clear of the hat.
const HOLD = { ...READY, a: [.17, .92, .27], d: [-.8, .58, .12], e: [.42, .64, .52] };
const HOME = { ...HOLD, yaw: 0, turn: 0, y: 0, lean: 0, x: 0, z: 0, pelvis: [0, .84, 0], chest: [0, 1.22, .02], headRot: [0, 0, 0], footL: [.13, 0, .06], footR: [-.13, 0, -.06], toeL: .16, toeR: -.16, pitchL: 0, pitchR: 0 }, FLAT = { a: [.25, .99, .28], d: [-.6, -.42, .62], e: [-.36, .88, .1] }; // the anchor hangs low, broad side out
// Keys from a function of u (0..1). The striking face leads along the path of the head.
const path = (t0, t1, n, f) => Array.from({ length: n }, (_, i) => { const u = (i + 1) / n, k = f(u), p = f(u - .02).d, q = f(u + .02).d; return { t: t0 + (t1 - t0) * u, ease: 'lin', e: k.d.map((_, j) => q[j] - p[j]), ...k }; });

// ---- effects. Everything is flat colour; geometry and materials are made once.
let K; const kit = T => K ??= (() => { const m = {}, st = new T.Shape(); for (let i = 0; i < 10; i++) { const r = i % 2 ? .45 : 1, a = i * PI / 5; st[i ? 'lineTo' : 'moveTo'](S(a) * r, C(a) * r); } st.closePath();
  const cone = new T.ConeGeometry(1, 1, 9, 1); cone.translate(0, .5, 0); const flame = new T.LatheGeometry([[.72, 0], [1, .14], [.86, .36], [.5, .66], [.2, .87], [0, 1]].map(p => new T.Vector2(...p)), 12); const drop = new T.IcosahedronGeometry(1, 1), star = new T.ExtrudeGeometry(st, { depth: .35, bevelEnabled: false }); star.translate(0, 0, -.17);
  return { cone, flame, drop, star, mat: (c, side = 2) => m[c + side] ??= new T.MeshBasicMaterial({ color: c, toneMapped: false, side }) }; })();
const put = (X, g, c, p, s, side) => { const k = kit(X.THREE), m = new X.THREE.Mesh(k[g], k.mat(c, side)); m.position.set(...p); Array.isArray(s) ? m.scale.set(...s) : m.scale.setScalar(s); X.group.add(m); return m; };
const point = (X, m, dir) => { m.quaternion.setFromUnitVectors(new X.THREE.Vector3(0, 1, 0), dir); return m; };
const local = (X, p) => { const v = new X.THREE.Vector3(...p).applyQuaternion(X.cur.q); return X.body([v.x + X.cur.a[0], v.y + X.cur.a[1], v.z + X.cur.a[2]]); }; // a point on the weapon, in the world
// Nested flames: the outer ones show only their far side, so the hot core stays in view.
const flames = (X, p, dir, r, l, seed) => [['#ff4f1a', 1, 1], ['#ffa21f', .74, .76], ['#fff4c8', .46, .5]].forEach(([c, a, b], i) => point(X, put(X, 'flame', c, p, [r * a, l * b * (.88 + .24 * rnd(seed + i)), r * a], i < 2 ? 1 : 2), dir));
// Points every `gap` metres between the last place and this one, so trails look the same at any frame rate.
const along = (a, b, gap) => { const n = Math.ceil(a.distanceTo(b) / gap); return Array.from({ length: n }, (_, i) => a.clone().lerp(b, (i + 1) / n)); };
// A ring of water: a wall that leans out, scalloped on top, with foam on the crests.
const wall = (X, x, y, z, Rr, H, col, foam, lean, ph) => { const n = 60, w = 10, T = X.THREE, g = walls[col] ??= new T.BufferGeometry(), p = [], ix = [], top = i => .62 + .38 * abs(C(i / n * PI * w + ph)); for (let i = 0; i <= n; i++) { const a = i / n * 2 * PI, k = top(i); for (const [o, v] of [[0, -.05], [.02, H * k * .55], [lean * .45, H * k * .86], [lean, H * k]]) p.push(x + S(a) * (Rr + o), y + v, z + C(a) * (Rr + o)); if (i) for (let j = 0; j < 3; j++) { const q = i * 4 + j; ix.push(q - 4, q, q - 3, q, q + 1, q - 3); } }
  g.setAttribute('position', new T.Float32BufferAttribute(p, 3)); g.setIndex(ix); const m = new T.Mesh(g, kit(T).mat(col)); m.frustumCulled = false; X.group.add(m); if (foam) for (let i = 0; i < n; i++) { const a = i / n * 2 * PI, k = top(i); put(X, 'drop', '#f6fffc', [x + S(a) * (Rr + lean), y + H * k, z + C(a) * (Rr + lean)], (.035 + .075 * (k - .62) / .38) * min(1, H * 2.2 + .15)); } }, walls = {};
const rnd = i => { const v = S(i * 127.1 + 311.7) * 43758.5; return v - Math.floor(v); };
// Raccoons that really leave the ground. f.air = {t0, h, T, spin}: height, time in the air, turns. Their figure is found by where it stands.
const fly = (X, i, air) => { const f = X.foes[i]; if (!f) return; if (!f.fig) { let best = .05; X.view.scene.children.forEach(o => { const ch = o.children?.find(c => c.userData?.bones?.tail1), d = abs(o.position.x - f.x) + abs(o.position.z - f.z); if (ch && o.visible && d < best) { best = d; f.fig = ch; } }); } if (!f.fig || !air) return;
  const u = clamp((X.t - air.t0) / air.T, 0, 1), a = air.spin * 2 * PI * u, y = air.h * 4 * u * (1 - u), m = .42; f.fig.rotation.x = u < 1 ? a : air.rest || 0; f.fig.position.y = (y + (u < 1 ? m * (1 - C(a)) : 0)); f.fig.position.z = u < 1 ? -m * S(a) : 0; };
const crash = (X, i, t, keep = .15) => { const f = X.foes[i]; if (f && X.t >= t && !f.done) { f.done = 1; f.vx *= keep; f.vz *= keep; } };

// A raccoon that keeps its distance, then steps in to `r` between t0 and t1.
const stepIn = (X, M, i, r, t0, t1) => { const f = X.foes[i], F = M.foes[i], u = ease(clamp((X.t - t0) / (t1 - t0), 0, 1)); if (!f || f.hit) return; f.home ??= [f.x - S(X.face + F.a) * F.r, f.z - C(X.face + F.a) * F.r]; const q = F.r + (r - F.r) * u; f.x = f.home[0] + S(X.face + F.a) * q; f.z = f.home[1] + C(X.face + F.a) * q; if (u > 0 && u < 1) f.dist += X.dt * 3; };
const SIDE = .7; // the rocket flip is turned this far, so the camera sees it from the side

const MOVES = {
  // "Ding!": a golf swing from over her right shoulder. The first raccoon sails off to her left and knocks down the second.
  hammer_a: { len: 1.5, heavy: true, trail: { base: .75, tip: 1.32, color: '#fff3d0', edge: '#f04f3d', on: [[.4, .64]], life: .15, alpha: .85 },
    foes: [{ a: -.33, r: 1.42, hit: .505, toward: 1.05, push: 9 }, { a: .78, r: 2.75, hit: .82, toward: .85, push: 4.5 }],
    keys: [{ t: 0, ...HOME }, ...golf()],
    extra: X => { const { t, foes: [f, g], h, face } = X; fly(X, 0, t >= .505 && { t0: .505, h: .8, T: .36, spin: -1 }); fly(X, 1, t >= .82 && { t0: .82, h: .45, T: .4, spin: -1 }); crash(X, 0, .82);
      const stars = (t0, x, y, z, n, R, big) => { const u = (t - t0) / .55; if (u < 0 || u > 1) return; for (let i = 0; i < n; i++) { const a = i / n * 2 * PI + .3, r = R * (1 - (1 - u) ** 3), m = put(X, 'star', ['#ffc83d', '#fff6dc', '#e2483a'][i % 3], [x + C(a) * r, y + S(a) * r * .75 + .5 * u - .9 * u * u, z + .25 * S(i * 2.4)], big * (1 - u * u) * (.8 + .4 * rnd(i))); m.rotation.set(-.35, 0, a + u * 5); } };
      if (f) { if (t < .54) f.sx = [f.x, f.z]; stars(.505, f.sx[0], h(...f.sx) + .85, f.sx[1], 9, 1.25, .2); } if (g) { if (t < .83) g.sx = [g.x, g.z]; stars(.82, g.sx[0], h(...g.sx) + .95, g.sx[1], 7, 1, .17); }
      if (f?.sx) for (let i = 0; i < 4; i++) { const s = .58 + i * .05, u = (t - s) / .3; if (u > 0 && u < 1) { const w = clamp((s - .52) / .36, 0, 1), d = 3.6 * (1 - exp(-2.5 * (s - .52))), a = face + 1.05; put(X, 'star', '#ffd766', [f.sx[0] + S(a) * d, h(...f.sx) + 0.5 + .9 * 4 * w * (1 - w), f.sx[1] + C(a) * d], .11 * (1 - u)).rotation.z = u * 4 + i; } } } },

  // Two full turns with the anchor out wide, then over the top and down. The spin bowls one raccoon into another; the slam raises a wave.
  hammer_b: { len: 1.8, heavy: true, trail: { base: .8, tip: 1.42, color: '#bfeee9', edge: '#2f9fb0', on: [[.3, 1.15]], life: .17, alpha: .8 },
    foes: [{ a: -1.3, r: 2.55, hit: .62, toward: .15, push: 7.5 }, { a: -.62, r: 2.75, hit: .85, toward: -.35, push: 5.5 }, { a: .1, r: 2.1, hit: 1.13, toward: .25, push: 7 }],
    events: [{ t: 1.13, r: 1.45, ring: 2.5, color: '#e9fbf7', life: .45 }, { t: 1.13, r: 1.45, puff: 24 }],
    keys: [{ t: 0, ...HOME, ...FLAT }, ...whirl()],
    extra: X => { const { t, at, h, P, face } = X; stepIn(X, MOVES.hammer_b, 0, 1.62, .42, .61); stepIn(X, MOVES.hammer_b, 2, 1.72, .92, 1.11); fly(X, 0, t >= .62 && { t0: .62, h: .5, T: .45, spin: 1 }); fly(X, 1, t >= .85 && { t0: .85, h: .55, T: .45, spin: -1 }); fly(X, 2, t >= 1.13 && { t0: 1.13, h: 1, T: .5, spin: -1 }); crash(X, 0, .85);
      B.drops = t < .02 ? [] : B.drops; // sea water flung off the iron
      if (t > .34 && t < 1.12) { const p = at(1.3), q = B.last || p, v = p.clone().sub(q).divideScalar(max(X.dt, .001)); for (const c of along(q, p, .13)) { const i = B.drops.length; B.drops.push({ t, p: c, v: v.clone().multiplyScalar(.1 + .16 * rnd(i * 3)).setY(.6 + 2.2 * rnd(i * 7)), r: .04 + .06 * rnd(i * 5) }); } B.last = p; } else B.last = null;
      for (const d of B.drops) { const a = t - d.t; if (a < .5) put(X, 'drop', d.r > .07 ? '#f2fffb' : '#6cc7c9', [d.p.x + d.v.x * a, d.p.y + d.v.y * a - 6 * a * a, d.p.z + d.v.z * a], d.r * (1 - a / .5)); }
      const u = (t - 1.13) / .5; if (u > 0 && u < .86) { const x = P.x + S(face) * 1.45, z = P.z + C(face) * 1.45, y = h(x, z), q = 1 - (1 - u) ** 2.5, H = S(PI * min(1, u * 1.05 + .1)) ** .8; wall(X, x, y, z, .35 + 1.3 * q, .82 * H, '#2f9fb0', true, .3, 0); wall(X, x, y, z, .3 + 1.12 * q, .5 * H, '#86d8d6', true, .2, .8); } } },

  // Light the burner: the hammer drags her off the ground, through a front flip, and lands with a bang.
  hammer_c: { len: 1.78, heavy: true, trail: { base: .8, tip: 1.2, color: '#ffe08a', edge: '#ff6a1f', on: [[.42, .98]], life: .16, alpha: .75 },
    foes: [{ a: SIDE + .0, r: 3.0, hit: .98, toward: SIDE - .45, push: 8 }, { a: SIDE - .3, r: 3.75, hit: 1.15, toward: SIDE - .2, push: 6 }],
    events: [{ t: .42, r: -.3, a: SIDE, puff: 16 }, { t: .98, r: 1.45, a: SIDE, ring: 2.3, color: '#ffd27a', life: .4 }, { t: .98, r: 1.45, a: SIDE, puff: 22 }],
    keys: [{ t: 0, ...HOME }, ...flip().map((q, i, K) => i === K.length - 1 ? { ...q, turn: 0, x: q.z * S(SIDE), z: q.z * C(SIDE) } : { ...q, turn: i === K.length - 2 ? SIDE * .4 : SIDE, x: (q.z || 0) * S(SIDE), z: (q.z || 0) * C(SIDE) })],
    extra: X => { const { t, h, P } = X, face = X.face + SIDE; stepIn(X, MOVES.hammer_c, 0, 2.6, .78, .96); fly(X, 0, t >= .98 && { t0: .98, h: 1, T: .5, spin: -1 }); fly(X, 1, t >= 1.15 && { t0: 1.15, h: .6, T: .45, spin: -1 }); crash(X, 0, 1.15);
      R.smoke = t < .02 ? [] : R.smoke; const back = local(X, [-.55, 1, 0]), dir = back.clone().sub(local(X, [-.3, 1, 0])).normalize(), pop = t > .14 && t < .4, on = t >= .4 && t < 1.0, fl = on ? 1.15 : pop ? .2 + .22 * abs(S(t * 60)) : t < 1.33 && t > 1.0 ? .22 * (1.33 - t) / .33 : 0;
      if (fl) { const j = .9 + .2 * rnd(Math.floor(t * 60)); for (const w of [on ? 1 : .6]) flames(X, back.clone().addScaledVector(dir, -.06).toArray(), dir, .2 * w, fl * j, Math.floor(t * 60)); }
      if (on || pop) { const p = back.clone().addScaledVector(dir, on ? .95 : .4), q = R.last || p; for (const c of along(q, p, on ? .17 : .3)) { const i = R.smoke.length; R.smoke.push({ t, p: c, v: dir.clone().multiplyScalar(.5).add(new X.THREE.Vector3(rnd(i) * 1.6 - .8, rnd(i + 9) * 1.4 - .3, rnd(i + 5) * 1.6 - .8)), r: .04 + .1 * rnd(i * 3) }); } R.last = p; } else R.last = null;
      for (const s of R.smoke) { const a = (t - s.t) / .27; if (a > .02 && a < 1) put(X, 'drop', a < .22 ? '#ffc04d' : a < .4 ? '#f07f35' : a < .6 ? '#a08a7c' : '#c9bba6', [s.p.x + s.v.x * a * .5, s.p.y + s.v.y * a * .5, s.p.z + s.v.z * a * .5], s.r * (.55 + 1.2 * a) * (1 - a * a * a)); }
      const u = (t - .98) / .42; if (u > 0 && u < 1) { const x = P.x + S(face) * 1.4, z = P.z + C(face) * 1.4, y = h(x, z), q = 1 - (1 - u) ** 3; for (let i = 0; i < 15; i++) { const a = i / 15 * 2 * PI + .3 * rnd(i), v = new X.THREE.Vector3(S(a), .3 + 1.1 * rnd(i + 13), C(a)).normalize(); flames(X, [x + S(a) * q * .75, y + .08, z + C(a) * q * .75], v, .27 * (1 - u * u), 1.25 * (1 - u * u) * (.65 + .6 * rnd(i * 3)), i); } } } },
};
export default MOVES;
var B = { drops: [] }, R = { smoke: [] };
function golf() { // the club's circle leans toward the raccoon; th = 0 is the lowest point
  const at = th => { const U = [0, -.62, .785], L = [1, 0, 0]; return { d: U.map((v, j) => v * C(th) + L[j] * S(th)), a: [.32 * S(th * .62), 1.0 + .3 * (1 - C(th * .72)) , .36 - .16 * (1 - C(th * .6))], yaw: .62 * S(clamp(th * .7, -1.5, 1.5)), tL: .04, tR: .22, turn: -.45 }; };
  const wide = { footL: [.27, 0, .08], footR: [-.27, 0, .02], toeL: .45, toeR: -.25 };
  return [{ t: .16, ease: 'io', ...at(-.9), e: [1, .3, 0], ...wide, pelvis: [-.03, .81, -.02], chest: [-.04, 1.17, .05], headRot: [.2, 0, 0] }, { t: .34, ease: 'out', ...at(-2.45), e: [.7, -.7, 0], ...wide, pelvis: [-.09, .79, -.03], chest: [-.11, 1.17, .02], headRot: [.22, .5, 0], pitchL: .3 }, { t: .4, ease: 'lin', ...at(-2.5), e: [.7, -.7, 0], ...wide, pelvis: [-.07, .77, -.02], chest: [-.1, 1.15, .03], headRot: [.22, .5, 0] },
    ...path(.4, .64, 12, u => ({ ...at(-2.5 + 4.85 * (u < .5 ? 2 * u * u : 1 - 2 * (1 - u) * (1 - u))), ...wide, pelvis: [-.07 + .16 * u, .77 + .07 * u * u, .02], chest: [-.1 + .18 * u, 1.13 + .1 * u * u, .06], headRot: [.22 - .25 * u, .5 - .2 * u, 0], pitchR: .55 * u, toeR: -.25 + .7 * u })),
    { t: .8, ease: 'out', ...at(2.62), e: [-.7, .7, 0], pelvis: [.1, .85, .02], chest: [.09, 1.24, .02], headRot: [-.1, .35, 0], pitchR: .8 }, { t: 1.08, ease: 'io', ...at(2.55), e: [-.7, .7, 0] }, { t: 1.45, ...HOME }];
}
function whirl() {
  const low = { footL: [.24, 0, .12], footR: [-.24, 0, -.08] }, spin = u => (u < .35 ? u * u / .7 : u - .175) / .825; // speeds up, then steady
  return [{ t: .28, ease: 'io', a: [-.24, 1.0, .2], d: [-.93, .1, -.36], e: [0, 0, 1], yaw: -.75, turn: -.35, ...low, pelvis: [.03, .76, .02], chest: [.05, 1.12, .06], headRot: [0, .5, 0] },
    ...path(.28, .92, 22, u => { const w = -.95 + .55 * min(1, u * 2), q = .02 + .1 * S(u * 9); return { a: [S(w * .8) * .3, 1.02 + .06 * u, C(w * .8) * .32], d: [S(w) * C(q), S(q), C(w) * C(q)], e: [C(w), 0, -S(w)], yaw: w * .6, turn: -.35 + (4 * PI + .35) * spin(u), pelvis: [.0, .8, -.05], chest: [.03, 1.17, -.1], headRot: [0, .25, 0], footL: [.2, .1 * max(0, S(u * 20)), .12], footR: [-.2, .1 * max(0, -S(u * 20)), -.08], pitchR: .2 }; }),
    { t: 1.0, ease: 'lin', turn: 4 * PI, a: [-.08, 1.5, .12], d: [-.35, .92, -.1], e: [.98, 0, .2], yaw: -.15, y: .22, pelvis: [0, .86, 0], chest: [0, 1.24, -.05], headRot: [-.1, 0, 0], footL: [.15, .16, .15], footR: [-.16, .2, -.1], pitchR: .5 },
    ...chop(1.02, 1.13, { ang: [1.75, -.36], a0: [-.04, 1.5, .1], a1: [0, .86, .4], n: 6, pose: { e: [1, 0, .05], y: 0, turn: 4 * PI, yaw: 0, chest: [0, 1.0, .32], pelvis: [0, .68, .04], headRot: [.05, 0, 0], ...STEP, footL: [.2, 0, .34] } }),
    { t: 1.34 }, { t: 1.78, ...HOME, ...FLAT, turn: 4 * PI }];
}
function flip() {
  const back = { a: [-.2, .92, .02], d: [-.5, .12, -.86], e: [-.1, .98, .1], yaw: -.7 }, set = { footL: [.17, 0, .3], footR: [-.2, 0, -.2], toeL: .1, toeR: -.5 };
  const G = .84, ang = 2 * PI; return [{ t: .24, ease: 'io', ...back, ...set, pelvis: [-.03, .74, 0], chest: [-.05, 1.08, .06], headRot: [.05, .4, 0] }, { t: .4, ease: 'lin', ...back, d: [-.5, .04, -.87], a: [-.2, .88, 0], ...set, pelvis: [-.03, .7, .03], chest: [-.05, 1.03, .12], headRot: [.05, .4, 0] },
    ...path(.4, .8, 20, u => { const w = u * u * .45 + u * .55, l = ang * ease(clamp((u - .12) / .88, 0, 1)), g = PI + .1 - (PI + .1 - 1.35) * min(1, u * 1.7), jump = .95 * 4 * u * (1 - u), tuck = S(PI * u), s = 1 - min(1, u * 3); return { a: [-.2 * s, .92 + .5 * min(1, u * 2.2), .02 + .22 * u], d: [-.5 * s, S(g), C(g)], yaw: -.7 * s, lean: l, y: (G + .2) * (1 - C(l)) + jump * .75, z: .95 * w - G * S(l), pelvis: [0, .74 + .1 * u, .03], chest: [0, 1.1 + .06 * u, .12], headRot: [.25 * tuck, 0, 0], footL: [.14, .42 * tuck, .3 - .05 * u], footR: [-.14, .36 * tuck, -.2 + .4 * tuck], pitchL: .5 * tuck, pitchR: .6 * tuck }; }).map((q, i) => { const u = (i + 1) / 20; return { ...q, t: q.t + .08 * ease(clamp((u - .38) / .36, 0, 1)) }; }), // slower while she is upside down
    ...chop(.88, .98, { ang: [1.35, -.42], a0: [0, 1.42, .24], a1: [0, .88, .42], n: 5, pose: { lean: ang, y: 0, z: .98, yaw: 0, chest: [0, 1.0, .32], pelvis: [0, .67, .06], headRot: [.05, 0, 0], ...set, footL: [.18, 0, .36] } }),
    { t: 1.28, z: .98 }, { t: 1.5, z: .98, ease: 'io', a: [0, .93, .34], d: [-.72, .0, .6], e: [.6, .3, .7], pelvis: [0, .8, .02], chest: [0, 1.16, .1] }, { t: 1.76, ...HOME, lean: ang, z: .98 }];
}
