import { sweep, chop, STEP } from './lib.js';
const PI = Math.PI, S = Math.sin, C = Math.cos;
// held out to her right so the blade stays clear of her face and hat
const HOLD = { d: [-.6, .74, .28], e: [-.6, -.2, .78], tL: -.04, tR: .16 };
const SIDE = { d: [-.76, .65, -.08], e: [-.35, -.45, .82] }; // for moves shown at an angle
const SHELL = { d: [-.82, .55, .02], e: [.55, .8, .2] }; // the wide face of the shell to the front
const HOME = { yaw: 0, pelvis: [0, .84, 0], chest: [0, 1.22, .02], headRot: [0, 0, 0], footL: [.13, 0, .06], footR: [-.13, 0, -.06], pitchL: 0, pitchR: 0, toeL: .16, toeR: -.16 };
// lets hips and chest follow the swing instead of being there already, which leaves room for the handle
const follow = (K, from) => K.map((k, i) => { const u = Math.min(1, (i + 1) / K.length * 1.5); return { ...k, ...Object.fromEntries(Object.entries(from).map(([n, v]) => [n, v.map((x, j) => x + (k[n][j] - x) * u)])) }; });
// Where her left hand holds the weapon at each key, in order. Worked out so that handle and blade stay outside her body and both hands reach.
const HANDS = {
  shovel_c: [[.058, .918, .268], [-.273, 1.085, .296], [-.342, 1.252, .197], [-.387, 1.17, .393], [-.344, 1.136, .52], [-.345, 1.114, .479], [-.332, 1.04, .502], [-.318, .958, .524], [-.285, .872, .51], [-.237, .821, .479], [-.23, .785, .425], [-.224, .926, .453], [.058, .918, .268]],
  shovel_b: [[.194, 1.05, .246], [-.274, 1.104, .285], [-.381, .963, -.007], [-.331, 1.089, .459], [-.32, 1.13, .47], [-.416, 1.227, .322], [-.423, 1.202, .28], [-.406, 1.289, .315], [-.303, 1.117, .071], [-.322, 1.125, .106], [-.334, 1.109, .191], [-.34, 1.083, .257], [-.34, 1.049, .331], [-.323, 1.004, .376], [-.279, .989, .369], [-.35, .968, .241], [-.305, 1.042, .332], [.194, 1.05, .246]],
  shovel_a: [[.12, .97, .3], [-.221, 1.022, .353], [-.343, .978, .294], [-.272, 1.007, .218], [-.389, 1.06, -.152], [-.351, 1.206, -.225], [-.347, 1.136, -.007], [-.241, .974, .215], [-.158, .928, .359], [-.044, .978, .417], [.058, .999, .441], [.191, 1.015, .435], [.103, .921, .541], [.12, .97, .3]],
};
const hands = (id, keys) => keys.map((k, i) => ({ ...k, a: HANDS[id][i] }));
// ---- effects: flat shapes, shared geometry
const geo = {}, mats = {}, flat = (T, c) => mats[c] ??= new T.MeshBasicMaterial({ color: c, side: 2, toneMapped: false });
const lens = T => geo.lens ??= (() => { const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute([-1, 0, 0, .35, .5, 0, 1, 0, 0, .35, -.5, 0], 3)); g.setIndex([0, 3, 1, 1, 3, 2]); return g; })();
const rnd = i => { const x = S(i * 12.9898) * 43758.5; return x - Math.floor(x); };
// a flat dart lying along dir at p, turned toward the camera
function dart(q, p, dir, l, w, c) { const T = q.THREE, z = new T.Vector3(.1, .6, .79), x = new T.Vector3(...dir).normalize(); z.addScaledVector(x, -x.dot(z)).normalize(); const m = new T.Mesh(lens(T), flat(T, c)); m.quaternion.setFromRotationMatrix(new T.Matrix4().makeBasis(x, z.clone().cross(x), z)); m.position.copy(p); m.scale.set(l, w, 1); m.frustumCulled = false; q.group.add(m); }
// a low wall of sand rolling away from her: back slope, front slope and pale crest
const N = 34, WIDE = .72;
function wave(q, t0, life) {
  const u = (q.t - t0) / life; if (u <= 0 || u >= 1) return; const T = q.THREE, out = 1 - (1 - u) ** 2, R = 1.15 + 1.75 * out, H = .78 * S(PI * Math.min(1, u * 1.05 + .16)) ** .8, B = [], F = [], P = [];
  const pt = (a, r, y) => { const x = q.P.x + S(q.face + a) * r, z = q.P.z + C(q.face + a) * r; return [x, q.h(x, z) + y, z]; };
  for (let i = 0; i <= N; i++) { const s = i / N * 2 - 1, a = s * WIDE * (.75 + .25 * out), k = Math.max(0, 1 - Math.abs(s) ** 2.6), y = H * k * (.72 + .28 * S(i * 1.9) + .4 * (rnd(i) - .5)), r = R - .16 * s * s; B.push(pt(a, r - .42 * k, .01), pt(a, r + .06, y * .8)); F.push(pt(a, r + .06, y * .8), pt(a, r + .2 * k, .01)); P.push(pt(a, r + .05, y * .78), pt(a, r + .13 * k, y * 1.06)); }
  [[B, '#c9a36a'], [F, '#a97f49'], [P, '#e6c88f']].forEach(([L, c], j) => { const g = geo['w' + j] ??= (() => { const g = new T.BufferGeometry(), I = []; g.setAttribute('position', new T.Float32BufferAttribute(new Float32Array((N + 1) * 6), 3)); for (let i = 0; i < N; i++) I.push(i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 1, i * 2 + 3, i * 2 + 2); g.setIndex(I); return g; })(); g.attributes.position.array.set(L.flat()); g.attributes.position.needsUpdate = true; const m = new T.Mesh(g, flat(T, c)); m.frustumCulled = false; q.group.add(m); });
}
// clods of sand thrown ahead of her
function clods(q, t0, n, { r0 = 1.3, v = 3.6, up = 3.4, size = .075, life = .7, wide = .7, g = 9 } = {}) {
  const t = q.t - t0; if (t <= 0 || t > life) return; const T = q.THREE, G = geo.clod ??= new T.IcosahedronGeometry(1, 0);
  for (let i = 0; i < n; i++) { const a = q.face + (rnd(i + 1) - .5) * 2 * wide, s = v * (.45 + .75 * rnd(i + 50)), r = r0 * (.75 + .3 * rnd(i + 90)) + s * t, x = q.P.x + S(a) * r, z = q.P.z + C(a) * r, y = up * (.4 + .8 * rnd(i + 130)) * t - g * t * t / 2; if (y < -.02) continue; const m = new T.Mesh(G, flat(T, ['#c9a36a', '#a97f49', '#e6c88f'][i % 3])); m.position.set(x, q.h(x, z) + y, z); m.scale.setScalar(size * (.5 + .9 * rnd(i + 170)) * (1 - (t / life) ** 3)); m.rotation.set(t * 7 + i, i, t * 5); q.group.add(m); }
}
export default {
  // the plain one, only for the pictures: the game has its own swing
  shovel_d: { len: .8, foes: [], keys: [{ t: 0, a: [.16, .82, .27], d: [-.62, .8, .1], e: [-.8, -.6, .1], tL: .1, tR: .42 }] },
  // big round smack, a flat slap from the right
  shovel_a: { len: 1.15, trail: { base: .7, tip: 1.36, color: '#f0703f', edge: '#d8341f', alpha: 1, on: [[.26, .46]], life: .17 }, foes: [{ a: .1, r: 1.7, hit: .38, toward: .7, push: 7 }],
    keys: hands('shovel_a', [{ t: 0, ...HOLD }, { t: .12, d: [-.7, .68, -.05], e: [-.3, 0, .95], yaw: -.5 }, { t: .24, d: [-.82, .38, -.42], e: [0, 0, 1], yaw: -.95, pelvis: [-.05, .8, -.05], chest: [-.09, 1.18, -.07], ...STEP }, ...follow(sweep(.26, .46, { phi: [-1.9, 1.5], tilt: [.36, -.1], pose: { pelvis: [.03, .78, .06], chest: [.06, 1.14, .14], ...STEP } }), { pelvis: [-.05, .8, -.07], chest: [-.09, 1.18, -.09] }), { t: .56, d: [.85, .2, -.3], yaw: 1.2, ease: 'out' }, { t: .8, d: [0, .5, .85], e: [1, 0, 0], yaw: .4 }, { t: 1.03, ...HOLD, ...HOME }]) },
  // straight jab with the point, then a chop with the saw edge
  shovel_b: { len: 1.4, stage: { face: .75 }, trail: { base: .72, tip: 1.38, color: '#8c9a9e', edge: '#3c4727', alpha: 1, life: .15, on: [[.58, .74]] }, foes: [{ a: -.08, r: 1.95, hit: .275, toward: -.35, push: 5 }, { a: .72, r: 1.75, hit: .695, toward: .9, push: 7, look: 1 }],
    keys: hands('shovel_b', [{ t: 0, ...HOLD, ...SIDE }, { t: .09, d: [-.62, .66, .42], e: [-.3, -.7, .6], yaw: -.6, pelvis: [0, .82, -.1], chest: [0, 1.2, -.07] }, { t: .2, d: [.08, .02, 1], e: [0, -1, 0], yaw: -.75, pelvis: [-.02, .78, -.09], chest: [-.05, 1.15, -.06], footL: [.15, .03, .2], footR: [-.18, 0, -.26], toeR: -.6, pitchR: .2 },
      { t: .265, d: [.14, -.03, 1], e: [0, -1, 0], yaw: .15, pelvis: [0, .74, .12], chest: [0, 1.08, .28], ...STEP, footL: [.15, 0, .42], footR: [-.18, 0, -.36], pitchR: .55, ease: 'in' }, { t: .32 }, { t: .39, d: [-.1, .4, .92], e: [0, -.9, .4], yaw: -.1, turn: .15 },
      { t: .45, d: [-.3, .72, .62], turn: .35, e: [0, -.6, .7], yaw: -.35, pelvis: [0, .8, .02], chest: [-.02, 1.18, .06], pitchR: .3 }, { t: .56, d: [-.42, .86, -.3], turn: .6, e: [.2, .4, .9], yaw: -.6, chest: [-.03, 1.21, -.03], headRot: [0, .15, 0] },
      ...chop(.58, .73, { ang: [1.95, -.32], side: -.35, pose: { turn: .75, yaw: .3, pelvis: [.02, .73, .1], chest: [.02, 1.06, .27], headRot: [.08, 0, 0], footL: [.16, 0, .42], footR: [-.18, 0, -.36], pitchR: .55 } }), { t: .86 }, { t: 1.03, d: [-.62, .5, .6], e: [-.3, -.8, .5], turn: .4, yaw: -.45, pelvis: [0, .8, -.06], chest: [0, 1.17, .0], pitchR: .2 }, { t: 1.24, ...HOLD, ...SIDE, ...HOME, turn: 0 }]),
    extra(q) { const u = (q.t - .215) / .17; if (u > 0 && u < 1) { const f = [S(q.face), 0, C(q.face)], k = S(PI * Math.min(1, u + .15)); [[0, 0, 1.2, .36, '#3c4727'], [0, .012, 1.05, .24, '#e9efec'], [.26, -.18, .7, .11, '#3c4727'], [-.26, .16, .7, .11, '#3c4727']].forEach(([s, y, l, w, c]) => { const p = q.at(.55); p.x += f[2] * s; p.z -= f[0] * s; p.y += y; dart(q, p, f, l * k, w * k * (1 - u * .5), c); }); } clods(q, .725, 12, { r0: 1.35, up: 2.2, size: .05, life: .45, v: 2.4, wide: .5 }); } },
  // overhead slam that throws a wave of sand
  shovel_c: { len: 1.45, heavy: true, stage: { face: .7 }, trail: { base: .65, tip: 1.42, color: '#f3b9a2', edge: '#d9694e', alpha: 1, on: [[.36, .5]], life: .15 }, foes: [{ a: 0, r: 1.75, hit: .49, push: 8, toward: 0 }], events: [{ t: .49, r: 1.55, puff: 14, o: { c: ['#c9a36a', '#a97f49', '#e6c88f'] } }],
    keys: hands('shovel_c', [{ t: 0, ...HOLD, ...SHELL }, { t: .16, d: [-.6, .78, .1], e: [.7, .5, .3], yaw: -.3, chest: [-.02, 1.21, 0] }, { t: .33, d: [-.36, .82, -.46], e: [1, .4, 0], yaw: -.4, chest: [-.02, 1.21, -.08], pelvis: [0, .82, -.05], headRot: [-.12, .1, 0], ...STEP }, ...chop(.36, .5, { ang: [2.05, -.6], side: -.4, pose: { e: [1, 0, 0], yaw: 0, chest: [0, 1.06, .32], pelvis: [0, .72, .06], headRot: [.1, 0, 0], ...STEP } }), { t: .8 }, { t: .98, d: [-.15, .3, .95], e: [1, .1, .1], pelvis: [0, .79, .04], chest: [0, 1.14, .16], pitchR: .2 }, { t: 1.28, ...HOLD, ...SHELL, ...HOME }]),
    extra(q) { wave(q, .485, .55); clods(q, .49, 30); } },
};
