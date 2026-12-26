// Demons on vacation. The bodies are rigid parts (demonc.py) on the same joint tree as there; angles are Blender's, so poses can be copied between the two files.
import * as THREE from '/lib/three.module.min.js';
import { PI, S, C, V, clamp, mix, ease, out, rnd, kit, G } from './airhorn.js';

// ------------------------------------------------------------------ joints: part, parent, place in the parent's space (Blender axes), pair
const RIG = {
  demonc_melee: { mid: .75, parts: [['body', null, [0, 0, .5]], ['ring', 'body', [0, -.01, .06]], ['head', 'body', [0, -.10, .60]], ['upper', 'body', [.45, .02, .54], 1], ['fore', 'upper', [0, 0, -.35], 1], ['leg', null, [.19, 0, .42], 1], ['tail', 'body', [0, .28, -.1]]] },
  demonc_ranged: { mid: .6, parts: [['body', null, [0, 0, .57]], ['head', 'body', [0, -.02, .40]], ['upper', 'body', [.165, .015, .315], 1], ['fore', 'upper', [0, 0, -.25], 1], ['thigh', 'body', [.082, 0, -.01], 1], ['shin', 'thigh', [0, 0, -.25], 1], ['tail', 'body', [0, .09, -.02]]] },
  demonc_flying: { mid: .55, parts: [['body', null, [0, 0, .36]], ['head', 'body', [0, -.02, .12]], ['arm', 'body', [.105, 0, .085], 1], ['leg', 'body', [.06, 0, -.09], 1], ['wing', 'body', [.05, .10, .06], 1], ['tail', 'body', [0, .1, -.08]]] } };
const rigs = {}, load = async (id, design) => { if (rigs[id]) return; const { mid, parts } = RIG[id], root = new THREE.Group(), tilt = new THREE.Group(), feet = new THREE.Group(), J = {}; root.add(tilt); tilt.add(feet); tilt.position.y = mid; feet.position.y = -mid; root.rotation.order = 'YXZ'; tilt.rotation.order = 'YXZ';
  for (const [n, par, at, pair] of parts) for (const [s, k] of pair ? [[1, 'L'], [-1, 'R']] : [[1, '']]) { const g = new THREE.Group(), m = await design(`${id}_${n}`); g.rotation.order = 'YZX'; g.rest = V([at[0] * s, at[2], -at[1]]); g.side = s; m.scale.x = s; g.add(m); g.mesh = m; (J[par + k] || J[par] || feet).add(g); J[n + k] = g; }
  J.yell = await design(`${id}_head_yell`); J.head.add(J.yell); rigs[id] = { root, tilt, J, mid }; };
// q: {root: [x, up, z], yaw, tilt, roll, squash, yell, <joint>: [rx, ry, rz], <joint>@: moved by}
const show = (X, id, q) => { const R = rigs[id], { J } = R; R.root.position.set(q.root[0], X.h(q.root[0], q.root[2]) + q.root[1], q.root[2]); R.root.rotation.set(0, q.yaw, 0); R.tilt.rotation.set(q.tilt || 0, 0, q.roll || 0); const s = q.squash || 0; R.root.scale.set(1 + s * .5, 1 - s, 1 + s * .5);
  for (const n in J) { const g = J[n]; if (n === 'yell') continue; const a = q[n] || [0, 0, 0], o = q[n + '@'] || [0, 0, 0]; g.position.set(g.rest.x + o[0] * g.side, g.rest.y + o[2], g.rest.z - o[1]); g.rotation.set(a[0], a[2] * g.side, -a[1] * g.side); } J.yell.visible = q.yell > .5; J.head.mesh.visible = q.yell <= .5; X.group.add(R.root); R.root.updateMatrixWorld(true); return R; };
const at = (R, n, p) => R.J[n].localToWorld(V([p[0], p[2], -p[1]])); // a point on a part, in the world
const EASE = { io: ease, out, in: u => u ** 3, lin: u => u, back: u => 1 + 2.7 * (u - 1) ** 3 + 1.7 * (u - 1) ** 2 };
// keys hold only what changes
const track = keys => { let last = {}; const F = keys.map(k => last = { ...last, ease: 'io', ...k }); const zero = v => Array.isArray(v) ? v.map(() => 0) : 0;
  return t => { let i = F.findIndex(k => k.t > t); if (i < 0) return { ...F.at(-1) }; if (i === 0) return { ...F[0] }; const A = F[i - 1], B = F[i], u = EASE[B.ease]((t - A.t) / (B.t - A.t)), o = {}; for (const n in B) { if (n === 'ease' || n === 't') continue; const b = B[n], a = A[n] ?? zero(b); o[n] = n === 'yell' ? (u < .5 ? a : b) : Array.isArray(b) ? b.map((v, j) => mix(a[j], v, u)) : mix(a, b, u); } return o; }; };
const add = (q, n, a) => { q[n] = (q[n] || [0, 0, 0]).map((v, i) => v + a[i]); };

// ------------------------------------------------------------------ the scene: he starts up and left, the raccoons are down and right, so the camera sees both
const DIR = .95, FROM = [-1.3, -.75], spot = (d, side = 0) => [FROM[0] + S(DIR) * d + C(DIR) * side, FROM[1] + C(DIR) * d - S(DIR) * side], foe = (d, side, o = {}) => { const [x, z] = spot(d, side); return { a: Math.atan2(x, z), r: Math.hypot(x, z), ...o }; };
const place = (X, q, yaw0) => { const film = X.s.foes.length > 0, [x, z] = film ? spot(q.root[2], q.root[0]) : [0, 0]; q.root = [X.at[0] + x, q.root[1], X.at[1] + z]; if (!film) q.yaw = yaw0; else q.yaw += DIR; return q; };
const world = (X, d, side, y) => { const [x, z] = spot(d, side), a = X.at[0] + x, b = X.at[1] + z; return V([a, X.h(a, b) + y, b]); };
const K0 = [{ t: 0 }];
const throwFoe = (X, K, i, t0, push, vy, spin, dir) => { const f = K.fig(i); if (!f || X.t < t0) return; K.daze(i, t0, push, dir); const u = K.toss(i, t0, vy, spin); if (u > 0) { f.fig.rotation.set(0, 0, 0); f.fig.position.set(0, 0, 0); K.sway(i, u, .8); K.stars(i, u); } };
const pops = (K, t0, c, n, R, cols, r = .13, seed = 0) => { const u = (K.t - t0) / .5; if (u <= 0 || u >= 1) return; for (let i = 0; i < n; i++) { const a = i * 2.399 + seed, v = R * (.5 + .7 * rnd(i + seed)); K.put(G.star, cols[i % cols.length], c.clone().add(V([S(a) * v * out(u), (1.5 + 1.5 * rnd(i * 3)) * u - 3.2 * u * u + C(a) * .3 * u, C(a) * v * out(u)])), r * (1 - u * u) * (.7 + .5 * rnd(i * 7)), new THREE.Quaternion().setFromEuler(new THREE.Euler(-.4, 0, a + u * 5))); } };
const TOCAM = V([.1, .45, .88]).normalize(), fire = (K, p, h, r, seed, up = V([0, 1, 0]), cols = ['#ff4d12', '#ffa61f', '#fff2ac']) => cols.forEach((c, i) => { const j = .85 + .3 * rnd(Math.floor(K.t * 25) + seed + i * 9), k = [1, .68, .4][i], q = K.toward(up, [0, 1, 0]), b = p.clone().addScaledVector(TOCAM, r * .42 * i); const m = K.put(G.cone, c, b, [r * k, h * k * j, r * k], q, 1, 5 + i); if (i < 2) { K.put(G.drop, c, b, r * k * .98, null, 1, 5 + i); } return m; });

const MOVES = {};

// ================================================================== a running start, a belly flop, and the duck bounces him back up
{
  const H = 1.0, UP = { upperL: [-.3, -.62, 0], foreL: [-.75, .55, 0], upperR: [-.3, -.62, 0], foreR: [-.75, .55, 0] }, home = { legL: [0, -.12, .25], legR: [0, -.12, .25], tail: [0, 0, 0] }, flex = { upperL: [-.15, -1.5, 0], foreL: [-.1, -1.9, 0], upperR: [-.15, -1.5, 0], foreR: [-.1, -1.9, 0] };
  const pose = track([{ t: 0, root: [0, 0, 0], yaw: -.55, tilt: 0, roll: 0, squash: 0, yell: 0, body: [0, 0, 0], head: [-.05, .06, .1], ring: [0, 0, 0], ...UP, ...home },
    { t: .22, yaw: -.4, head: [-.12, -.12, .3], upperL: [-.2, -.7, 0], foreL: [-1.5, .9, 0], body: [-.06, 0, 0] },
    { t: .5, ease: 'io', yaw: 0, squash: .17, body: [.38, 0, 0], head: [-.38, 0, 0], upperL: [.95, -.55, 0], foreL: [-.35, .1, 0], upperR: [.95, -.55, 0], foreR: [-.35, .1, 0], root: [0, 0, -.12], tail: [.5, 0, 0] },
    { t: .57, squash: .2 },
    { t: .64, ease: 'lin', yell: 1, squash: -.14, root: [0, .35, .18], tilt: -.12, body: [-.12, 0, 0], head: [-.1, 0, 0], upperL: [-1.2, -1.5, 0], foreL: [-.2, -.2, 0], upperR: [-1.2, -1.5, 0], foreR: [-.2, -.2, 0], legL: [.2, -.25, .3], legR: [.2, -.25, .3] },
    { t: .84, ease: 'out', squash: 0, root: [0, 1.15, 1.0], tilt: .65, upperL: [-.5, -1.75, 0], upperR: [-.5, -1.75, 0], legL: [.5, -.55, .3], legR: [.5, -.55, .3], body: [-.25, 0, 0], head: [-.45, 0, 0], tail: [-.7, 0, 0] },
    { t: H, ease: 'in', root: [0, -.13, 1.75], tilt: 1.5, body: [-.2, 0, 0], head: [-.7, 0, 0], legL: [.45, -.6, .3], legR: [.45, -.6, .3] },
    { t: H + .07, ease: 'out', root: [0, -.24, 1.8], squash: .28, head: [-.55, 0, 0], upperL: [-.2, -1.6, 0], upperR: [-.2, -1.6, 0], legL: [.1, -.7, .3], legR: [.1, -.7, .3] },
    { t: H + .16, ease: 'io', root: [0, -.1, 1.76], squash: -.05 },
    { t: H + .32, ease: 'out', root: [0, .72, 1.55], tilt: .55, squash: -.1, legL: [-.4, -.4, .3], legR: [-.4, -.4, .3], upperL: [-.6, -1.8, 0], upperR: [-.6, -1.8, 0], head: [-.3, 0, 0] },
    { t: H + .5, ease: 'in', root: [0, 0, 1.4], tilt: 0, squash: .02, body: [0, 0, 0], legL: [0, -.14, .25], legR: [0, -.14, .25], head: [0, 0, 0], tail: [.2, 0, 0], yaw: -.35 },
    { t: H + .58, ease: 'out', squash: .15, body: [.1, 0, 0], yell: 0, ...flex, upperL: [-.2, -1.1, 0], upperR: [-.2, -1.1, 0], foreL: [-.3, -1.2, 0], foreR: [-.3, -1.2, 0], yaw: -.5 },
    { t: H + .74, ease: 'back', squash: 0, body: [-.1, 0, 0], ...flex, head: [-.08, .1, .15], tail: [0, 0, 0] }, { t: 2, head: [-.04, -.1, .05] }]);
  MOVES.demonc_melee = { ally: true, len: 2, heavy: true, keys: K0, load: d => load('demonc_melee', d), foes: [foe(2.95, .1), foe(2.35, 1.15), foe(2.75, -.95)], events: [],
    extra: X => { const M = MOVES.demonc_melee, K = kit(X, K0), { t } = X, q = pose(t), film = X.s.foes.length > 0; const w = S(t * 5); add(q, 'body', [.02 * w, 0, 0]); add(q, 'tail', [0, 0, .35 * S(t * 7)]); add(q, 'head', [0, .02 * w, 0]);
      const s = t - H, wob = s > 0 ? Math.exp(-4 * s) * S(s * 26) : 0; q['ring@'] = [0, 0, .05 * wob + (t > .57 && t < H ? .07 * S(PI * (t - .57) / .43) : 0)]; q.ring = [.14 * wob, 0, 0]; if (t > 1.74) { const p = S((t - 1.74) * 24) * .1; add(q, 'foreL', [0, -p, 0]); add(q, 'foreR', [0, p, 0]); }
      place(X, q, .1); const R = show(X, 'demonc_melee', q), rg = R.J.ring; rg.scale.set(1, 1 + .25 * wob, 1); if (s > -.02 && s < .2) rg.scale.z = .62; else rg.scale.z = 1; if (!film) return;
      M.foes.forEach((_, i) => K.walk(i, M, H + [.0, .03, .03][i], .9)); [[7, 6.2, -1, DIR], [6, 5.2, 1, DIR + .75], [6.5, 5.4, -1, DIR - .4]].forEach(([p, v, sp, d], i) => throwFoe(X, K, i, H + [0, .03, .03][i], p, v, sp, d));
      const c = world(X, 2.15, 0, 0); if (t >= H && t - X.dt < H) { X.view.puff(c.x, c.y + .1, c.z, 26, { sp: 6, up: 3, r: .11, life: .55, c: ['#f1e3c2', '#d9b97f', '#fbf2dc'] }); X.view.ringAt(c.x, c.y + .06, c.z, 3.1, .45, '#ffffff'); }
      if (s > 0 && s < .5) { const u = s / .5; K.band(c, .9 + 1.6 * out(u), 1.15 + 1.85 * out(u), '#ffc60a', clamp((1 - u) * 3)); K.band(c, .7 + 1.3 * out(u), .8 + 1.5 * out(u), '#ff5c8a', clamp((1 - u) * 3)); }
      if (s > 0 && s < .55) for (let i = 0; i < 30; i++) { const a = i / 30 * 2 * PI + .1 * rnd(i), u = s / (.4 + .15 * rnd(i * 3)); if (u >= 1) continue; const r = .75 + 1.35 * out(u), y = (1.5 + 1.1 * rnd(i * 5)) * 2.2 * u * (1 - u), p = c.clone().add(V([S(a) * r, y * .5, C(a) * r])), v = V([S(a) * .8, 1.6 * (1 - 2 * u), C(a) * .8]).normalize(); K.put(G.cone, i % 3 ? '#e2bd7c' : '#c99a55', p, [.11 * (1 - u), .55 * (1 - u * u) + .05, .11 * (1 - u)], K.toward(v, [0, 1, 0])); }
      K.say('SQUEAK!', H + .02, .5, world(X, 1.5, 0, 2.35).add(V([-1.85, 0, -.2])), .52, '#ffe14a', '#a3216b', .1, .35);
      const p = clamp((t - 1.76) / .24); if (p > 0 && p < 1) for (const k of ['foreL', 'foreR']) K.put(G.star, '#fff6c8', at(R, k, [0, -.1, -.62]), .16 * S(PI * p), new THREE.Quaternion().setFromAxisAngle(V([0, 0, 1]), p * 3)); } };
}

// ================================================================== sips, winds up like a pitcher, and throws the whole flaming drink
{
  const TH = .86, FL = .32, HIT = TH + FL, AGAIN = 1.52;
  const legs = { thighL: [-.1, -.14, .1], shinL: [.08, .12, .2], thighR: [-.02, -.14, .1], shinR: [.0, .12, .2] }, hip = { upperL: [.45, -.95, 0], foreL: [-.75, 1.75, 0] }, sip = { upperR: [-.8, -.35, 0], foreR: [-1.95, .1, -.45] }, rest = { upperR: [-.35, -.85, 0], foreR: [-1.4, .35, -.2] };
  const step = (f, k) => ({ thighL: [-f, -.12, .1], shinL: [f * .75, .1, .15], thighR: [k, -.12, .1], shinR: [k * .5, .1, .2] });
  const pose = track([{ t: 0, root: [0, 0, 0], yaw: -.6, tilt: 0, squash: 0, yell: 0, body: [-.05, .08, 0], head: [.0, -.1, .08], ...legs, ...hip, ...rest, tail: [0, 0, 0] },
    { t: .2, head: [.2, -.06, -.12], body: [.02, .06, 0], ...sip },
    { t: .36, head: [-.1, .1, .25], body: [-.06, .04, .1], upperR: [-.9, -.6, 0], foreR: [-1.4, .1, 0], yaw: -.35 },
    { t: .64, ease: 'out', yaw: -.2, root: [0, 0, -.18], tilt: -.14, body: [-.16, 0, -.85], head: [.06, 0, .75], upperR: [.6, -1.65, 0], foreR: [-1.5, 0, 0], upperL: [-1.55, -.25, 0], foreL: [-.15, 0, 0], thighL: [-1.25, -.1, 0], shinL: [1.3, 0, 0], thighR: [.05, -.1, .1], shinR: [.12, .08, .2], tail: [.3, 0, .5] },
    { t: .72, upperR: [.75, -1.75, 0], body: [-.2, 0, -.95] },
    { t: TH, ease: 'in', yell: 1, yaw: 0, root: [0, -.06, .32], tilt: .12, body: [.25, 0, .55], head: [-.25, 0, -.5], upperR: [-1.75, -.55, 0], foreR: [-.35, 0, 0], upperL: [.5, -.7, 0], foreL: [-.9, .3, 0], ...step(.55, .5), tail: [-.4, 0, -.5] },
    { t: TH + .13, ease: 'out', root: [0, -.1, .42], tilt: .2, body: [.45, 0, .85], head: [-.5, 0, -.75], upperR: [-.75, .35, 0], foreR: [-.3, .3, 0], ...step(.7, .72), thighR: [.95, -.12, .1], shinR: [.45, .1, .2] },
    { t: HIT + .08, root: [0, -.08, .42] },
    { t: 1.46, yell: 0, yaw: -.4, root: [0, 0, .36], tilt: 0, body: [-.02, .05, 0], head: [-.02, -.05, .1], ...legs, ...hip, upperR: [-.5, -.7, 0], foreR: [-1.6, .3, -.2] },
    { t: 1.6, ease: 'out', body: [-.12, .08, 0], upperR: [-.95, -.75, 0], foreR: [-1.35, .3, 0], head: [-.12, .1, .1], yaw: -.55 }, { t: 1.84, ...rest, head: [.0, -.16, .05], body: [-.05, .08, 0] }, { t: 2, head: [-.03, -.18, .1] }]);
  let cup, from = null; const UPV = V([0, 1, 0]);
  const held = (X, R, lit, K, s = 1.12) => { const g = new THREE.Group(); const p = at(R, 'foreR', [0, -.055, -.335]); g.position.copy(p); const spin = pose(X.t).body[2]; g.rotation.set(0, R.root.rotation.y + spin, 0); g.scale.setScalar(s); cup.position.set(0, .05, 0); cup.rotation.set(0, 0, 0); cup.scale.setScalar(1); g.add(cup); X.group.add(g); if (lit) fire(K, p.clone().add(V([0, .10 * s, 0])), .30 * lit, .072 * lit, 1); return p; };
  MOVES.demonc_ranged = { ally: true, len: 2, keys: K0, load: async d => { await load('demonc_ranged', d); cup ??= await d('demonc_ranged_drink'); }, foes: [foe(3.05, .0), foe(3.4, 1.0), foe(3.35, -.95)],
    extra: X => { const M = MOVES.demonc_ranged, K = kit(X, K0), { t } = X, q = pose(t), film = X.s.foes.length > 0; add(q, 'tail', [0, 0, .4 * S(t * 6)]); add(q, 'body', [0, .025 * S(t * 7), 0]); place(X, q, .1); const R = show(X, 'demonc_ranged', q);
      if (t < TH) held(X, R, (1 + .7 * clamp((t - .4) / .2)) * (1 - .68 * clamp((t - .69) / .08)), K); else if (t > AGAIN) held(X, R, clamp((t - AGAIN - .05) / .15), K, 1.12 * EASE.back(clamp((t - AGAIN) / .16)));
      if (!film) return; M.foes.forEach((_, i) => K.walk(i, M, HIT, .9)); const c = world(X, 3.05, 0, 0);
      if (t < TH) from = at(R, 'foreR', [0, -.055, -.34]).toArray(); const u = (t - TH) / FL, A = V(from), path = v => A.clone().lerp(c.clone().add(V([0, .45, 0])), v).add(V([0, .55 * 4 * v * (1 - v), 0]));
      if (u >= 0 && u < 1) { const p = path(u), d = path(u + .03).sub(path(u - .03)).normalize(); fire(K, p.clone().addScaledVector(d, -.08), .8 * (.2 + .8 * ease((u - .1) / .4)), .155 * (.5 + .5 * ease(u / .4)), 3, d.clone().negate()); const g = new THREE.Group(); g.position.copy(p); g.rotation.set(-u * 9, DIR, 0, 'YXZ'); g.scale.setScalar(1.7); cup.position.set(0, .03, 0); g.add(cup); X.group.add(g); }
      for (let i = 3; i < 18; i++) { const v = i / 18, w = (t - TH - v * FL - .03) / .4; if (w > 0 && w < 1) K.put(G.drop, w < .25 ? '#ffd23f' : w < .5 ? '#ff7a1a' : '#e23a6e', path(v).add(V([.12 * S(i * 3) * w, .25 * w, .12 * C(i * 5) * w])), .12 * (1 - w) * (.7 + .5 * rnd(i))); }
      const s = t - HIT; if (s > 0) { K.splat(c, 1.5, '#8a4a2a', 4, s / .12, { spiky: .5, a: .8 * clamp((1.1 - s) * 3) }); if (s - X.dt <= 0) X.view.ringAt(c.x, c.y + .06, c.z, 2.6, .4, '#ff8a1c');
        const b = s / .5; if (b < 1) { K.band(c, .6 + 1.4 * out(b), .8 + 1.55 * out(b), '#ff2f9a', clamp((1 - b) * 3)); K.band(c, .4 + 1.2 * out(b), .5 + 1.3 * out(b), '#ffe14a', clamp((1 - b) * 3)); }
        // a crown of fire, then a few little flames on the sand
        for (let i = 0; i < 14; i++) { const a = i / 14 * 2 * PI + .2 * rnd(i), w = s / (.42 + .2 * rnd(i * 3)); if (w >= 1) continue; const r = .25 + .95 * out(w * 1.3) * (i % 2 ? 1 : .55), k = S(PI * Math.min(1, .25 + w * .75)); fire(K, c.clone().add(V([S(a) * r, .05, C(a) * r])), (i % 2 ? .75 : 1.25) * k, .24 * k, i * 5, V([S(a) * .55, 1, C(a) * .55]).normalize()); }
        for (let i = 0; i < 5; i++) { const a = i * 1.9, k = clamp(s * 6) * clamp((.8 - s) * 4); if (k > 0) fire(K, c.clone().add(V([S(a) * .8, 0, C(a) * .6])), .34 * k, .1 * k, i * 3); }
        // shell, fruit and the paper umbrella come down again
        if (s < .75) for (let i = 0; i < 12; i++) { const a = i * 2.399, v = 1.1 + 1.4 * rnd(i), y = .5 + (4 + 2 * rnd(i * 3)) * s - 8 * s * s; if (y > .03) K.put(i % 3 ? G.chunk : G.star, ['#7a3f1d', '#ffb81c', '#fff6e2', '#5fd12c'][i % 4], c.clone().add(V([S(a) * v * s * 1.6, y, C(a) * v * s * 1.6])), .09, new THREE.Quaternion().setFromAxisAngle(V([S(i), C(i), 0]).normalize(), s * 12)); }
        const y = Math.max(.02, .6 + 3.6 * Math.min(s, .36) - 5 * Math.min(s, .36) ** 2 - .95 * Math.max(0, s - .36)), um = c.clone().add(V([.15 * S(s * 9) - .1, y + .55, .3])); if (s < 1.2) { K.put(G.cone, '#ff2f7d', um, [.24, .13, .24], new THREE.Quaternion().setFromEuler(new THREE.Euler(.2, s * 5, .35 * S(s * 9)))); K.put(G.cone, '#ffe14a', um.clone().add(V([0, .035, 0])), [.15, .1, .15], new THREE.Quaternion().setFromEuler(new THREE.Euler(.2, s * 5, .35 * S(s * 9))), 1, 6); K.put(G.box, '#7a3f1d', um.clone().add(V([0, -.1, 0])), [.015, .3, .015]); }
        K.say('CHEERS!', HIT + .02, .75, world(X, 2.9, -.3, 2.55), .62, '#fff6dc', '#c2188a', .1, .35); [[5.5, 5.8, -1, DIR], [5, 5, 1, DIR + .7], [5.5, 5.2, -1, DIR - .4]].forEach(([p, v, sp, d], i) => throwFoe(X, K, i, HIT + [0, .04, .04][i], p, v, sp, d)); }
      const g = (t - AGAIN) / .3; if (g > 0 && g < 1) pops(K, AGAIN, at(R, 'foreR', [0, -.05, -.33]).add(V([0, .1, 0])), 6, .4, ['#ffe14a', '#ff2f9a', '#fff6dc'], .08); } };
}

// ================================================================== horns first into the gull, then a dive on the raccoon, and back to hovering
{
  const G1 = .84, G2 = 1.2, folded = { armL: [2.6, -.25, 0], armR: [2.6, -.25, 0] }, fists = { armL: [-2.7, -.15, 0], armR: [-2.7, -.15, 0] };
  const pose = track([{ t: 0, root: [0, .62, .1], yaw: -.55, tilt: 0, roll: 0, squash: 0, yell: 0, body: [.12, 0, 0], head: [-.12, .08, .1], armL: [-.35, -.95, 0], armR: [-.35, -.95, 0], legL: [.1, -.2, 0], legR: [.3, -.2, 0], tail: [0, 0, 0], fold: 0, rate: 1 },
    { t: .24, yaw: -.35, head: [-.1, -.1, .2], armR: [-2.3, -.35, .5] },
    { t: .5, ease: 'io', yaw: 0, root: [0, 1.0, -.38], tilt: -.38, squash: -.04, head: [.2, 0, 0], armL: [.7, -.8, 0], armR: [.7, -.8, 0], legL: [-.7, -.2, 0], legR: [-.7, -.2, 0], fold: -.2 },
    { t: .58, root: [0, .98, -.45], squash: .1 },
    { t: G1, ease: 'in', yell: 1, root: [0, 1.2, 1.55], tilt: 1.15, squash: -.12, head: [-.05, 0, 0], ...folded, legL: [.25, -.08, 0], legR: [.35, -.08, 0], body: [0, 0, 0], fold: .9 },
    { t: G1 + .05, ease: 'out', root: [0, 1.28, 1.62], squash: .16 },
    { t: G1 + .16, ease: 'out', root: [0, 1.62, 1.95], tilt: 1.5, squash: 0, fold: -.1, ...fists, head: [-.35, 0, 0] },
    { t: G2, ease: 'in', root: [0, .52, 2.55], tilt: 2.15, squash: -.14, fold: 1, legL: [.2, -.06, 0], legR: [.3, -.06, 0], head: [-.1, 0, 0] },
    { t: G2 + .05, ease: 'out', root: [0, .44, 2.6], squash: .2 },
    { t: G2 + .3, ease: 'out', root: [0, 1.15, 1.9], tilt: .1, squash: 0, fold: -.3, armL: [-.6, -1.6, 0], armR: [-.6, -1.6, 0], legL: [-.6, -.3, 0], legR: [-.3, -.3, 0], head: [0, 0, 0], yaw: -.3 },
    { t: 1.72, yell: 0, yaw: -.6, root: [0, .68, 1.75], tilt: 0, fold: 0, body: [.12, 0, 0], armL: [-.5, -1.1, 0], armR: [-1.1, .55, 0], legL: [.1, -.2, 0], legR: [.3, -.2, 0], head: [-.12, .12, .12] }, { t: 2, root: [0, .64, 1.75], head: [-.1, -.08, .1] }]);
  MOVES.demonc_flying = { ally: true, len: 2, keys: K0, load: d => load('demonc_flying', d), foes: [foe(2.45, 0, { kind: 'gull', y: 1.6 }), foe(3.25, .1)],
    extra: X => { const M = MOVES.demonc_flying, K = kit(X, K0), { t } = X, q = pose(t), film = X.s.foes.length > 0; const still = 1 - clamp(q.fold), ph = t * 2 * PI * 6.2, fl = S(ph) * (.75 * still); q.root[1] += .045 * still * C(ph) + .03 * S(t * 5); if (!film) q.root[1] = .35;
      const f = clamp(q.fold); for (const k of ['wingL', 'wingR']) q[k] = [.0, -fl - .1 + .35 * f, .95 * f - .15]; add(q, 'tail', [.2 * S(t * 9), 0, .4 * S(t * 7)]); add(q, 'legL', [.14 * S(t * 11), 0, 0]); add(q, 'legR', [-.14 * S(t * 11), 0, 0]); place(X, q, .1); const R = show(X, 'demonc_flying', q); if (!film) return;
      const B = R.tilt.getWorldPosition(V([0, 0, 0])), [gull] = X.foes; K.walk(1, M, G2, .9);
      // bubbles from the snorkel
      for (let i = 0; i < 12; i++) { const b = .1 + i * .16, u = (t - b) / .5; if (u > 0 && u < 1) { const e = pose(b); if (e.fold > .5) continue; const k = place(X, { ...e, root: [...e.root] }, 0), p = V([k.root[0] + .3 * C(k.yaw), X.h(k.root[0], k.root[2]) + k.root[1] + 1.22 + .5 * u, k.root[2] - .3 * S(k.yaw)]); K.put(G.drop, i % 2 ? '#e9fbff' : '#8fe3ff', p.add(V([.06 * S(u * 9 + i), 0, 0])), (.03 + .03 * rnd(i)) * (u < .85 ? .6 + u : 0)); } }
      // speed streaks behind him in both dashes
      for (const [a, b, col] of [[.62, G1, ['#ff8a1c', '#ffe14a', '#d6ff1f']], [G1 + .16, G2, ['#ff2f9a', '#ffb21a', '#fff0b0']]]) for (let i = 0; i < 3; i++) { const o = [], n = 10; let L; for (let j = 0; j <= n; j++) { const tt = Math.min(t, b) - j * .011; if (t < a || t > b + .12 || tt < a) break; const e = pose(tt), k = place(X, { ...e, root: [...e.root] }, 0), y = X.h(k.root[0], k.root[2]) + k.root[1] + .55, sd = (i - 1) * .2, w = .055 * (1 - j / n) * clamp((b + .12 - t) / .12), p = [k.root[0] + C(DIR) * sd - S(DIR) * .25, y + .12 * (i === 1 ? 1.4 : -.4), k.root[2] - S(DIR) * sd - C(DIR) * .25], r = [[p[0], p[1] + w, p[2]], [p[0], p[1] - w, p[2]]]; if (L) o.push(...L[0], ...L[1], ...r[1], ...L[0], ...r[1], ...r[0]); L = r; } K.tris(o, col[i], .9, 4); }
      const s = t - G1; if (s > 0) { K.daze(0, G1, 6.5, DIR + 1.0); const y = 1.6 + 4.2 * s - 7.5 * s * s; gull.y = Math.max(.42, y); if (y <= .42) { gull.vx *= .8; gull.vz *= .8; gull.t = Math.max(gull.t, .6); K.stars(0, s); } const c = world(X, 2.4, 0, 1.6); if (s < .13) { K.put(G.burst, '#ffe14a', c, .5 + 2.6 * s, X.view.cam?.quaternion); K.put(G.burst, '#fffbe8', c.clone().add(V([0, 0, .06])), .3 + 1.8 * s); } pops(K, G1, c, 9, 1.0, ['#ffffff', '#ffe14a', '#ff8a1c'], .12); for (let i = 0; i < 8; i++) { const u = s / 1.0, a = i * 2.4; if (u < 1) K.put(G.drop, i % 3 ? '#ffffff' : '#c9d3da', c.clone().add(V([S(a) * .7 * out(u * 2), .35 * out(u * 3) - .9 * u, C(a) * .7 * out(u * 2) + .1 * S(u * 12 + i)])), [.09 * (1 - u * u), .02, .035], new THREE.Quaternion().setFromEuler(new THREE.Euler(S(u * 8 + i), a, C(u * 9 + i)))); } }
      const z = t - G2, c2 = world(X, 3.3, .05, 0); if (z > 0) { if (z - X.dt <= 0) { X.view.puff(c2.x, c2.y + .1, c2.z, 16, { sp: 4.5, up: 2.6, r: .1, life: .5, c: ['#f1e3c2', '#d9b97f', '#fbf2dc'] }); X.view.ringAt(c2.x, c2.y + .06, c2.z, 2.0, .38, '#ff8a1c'); } if (z < .4) { const u = z / .4; K.band(c2, .4 + 1.1 * out(u), .52 + 1.25 * out(u), '#12b8e8', clamp((1 - u) * 3)); } pops(K, G2, c2.clone().add(V([0, .8, 0])), 9, 1.1, ['#ffe14a', '#ff2f9a', '#ffffff'], .13, 2); throwFoe(X, K, 1, G2, 6, 5.6, 1, DIR + .1); }
      K.say('BONK!', G1 + .01, .42, world(X, 1.9, -.2, 3.0), .5, '#ffe14a', '#6a1a9a', .12, .3); K.say('SPLAT!', G2 + .02, .65, world(X, 3.3, .1, 3.0), .62, '#fff6dc', '#c2188a', -.08, .3); } };
}
export default MOVES;
