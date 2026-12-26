// The cast. Every character is one skinned mesh on a real skeleton; pose options move bones, never geometry.
import * as THREE from 'three';
import { V, cone, ell, box, flat3, above, blob, blobGeo, mesh, sph, cyl, rbox, rope, group, put, mat, smin } from './sdf.js';
import { Kit, character, union, inter, not } from './build.js';
import { add, sub3, dot, len, nrm, mix, crs, T_RIG, U, F, side, H_RIG, R_RIG, BRAID, GRIP, handFrame, along, posePerson, gripPoint, headPoint, headAt, GW, gRig, RA, TAIL, RC_RIG, poseTurtle, poseGull, poseRaccoon } from '../../js/pose.js';
export { along, posePerson, gripPoint, headPoint };

const PI = Math.PI, ss = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
const onEll = (c, r, yaw, pit, out = 0) => { const d = [Math.sin(yaw) * Math.cos(pit), Math.sin(pit), Math.cos(yaw) * Math.cos(pit)], n = nrm(d.map((v, i) => v / r[i])); return { p: add(c.map((v, i) => v + d[i] * r[i]), n, out), n }; };
// ---- paint shapes (negative inside) ----
const spot = (e, a, b, roll = 0) => { const n = e.n, r0 = nrm(crs([0, 1, 0], n)), u0 = crs(n, r0), c = Math.cos(roll), s = Math.sin(roll), R = r0.map((v, i) => v * c + u0[i] * s), U = u0.map((v, i) => v * c - r0[i] * s); return (x, y, z) => { const d = [x - e.p[0], y - e.p[1], z - e.p[2]]; return Math.max((Math.hypot(dot(d, R) / a, dot(d, U) / b) - 1) * Math.min(a, b), -dot(d, n) - Math.max(a, b)); }; };
const stroke = (pts, w0, w1 = w0) => (x, y, z) => { let m = 1e9; const n = pts.length - 1; for (let i = 0; i < n; i++) { const a = pts[i], ab = sub3(pts[i + 1], a), ap = [x - a[0], y - a[1], z - a[2]], t = Math.min(1, Math.max(0, dot(ap, ab) / dot(ab, ab))), u = (i + t) / n; m = Math.min(m, len(add(ap, ab, -t)) - (w0 + (w1 - w0) * Math.abs(u * 2 - 1))); } return m; };
const arc = (c, r, y0, y1, p0, bend, n = 9) => Array.from({ length: n }, (_, i) => { const t = i / (n - 1) * 2 - 1; return onEll(c, r, y0 + (y1 - y0) * (t + 1) / 2, p0 + bend * (1 - t * t)).p; });
const glint = (kit, e, r, bone, rx = 1) => { const m = put(mesh(new THREE.SphereGeometry(1, 10, 2, 0, 2 * PI, 0, PI / 2).rotateX(PI / 2), '#ffffff'), add(e.p, e.n, .0015), null, [r * rx, r * 1.08, r * .32]); m.quaternion.setFromUnitVectors(V(0, 0, 1), V(...e.n)); kit.prim(m, bone, { glint: 1 }); };
// push a surface point out of a blob so trim sits on it exactly
const surf = (F, o, d) => { let t = 0; for (let i = 0; i < 80; i++) { const p = add(o, d, t), v = F(...p); if (Math.abs(v) < 2e-4) break; t += v * .8; } const p = add(o, d, t), e = .002, n = nrm([F(p[0] + e, p[1], p[2]) - F(p[0] - e, p[1], p[2]), F(p[0], p[1] + e, p[2]) - F(p[0], p[1] - e, p[2]), F(p[0], p[1], p[2] + e) - F(p[0], p[1], p[2] - e)]); return { p, n }; };
const stickOn = (m, e, out = 0) => { m.position.set(...add(e.p, e.n, out)); m.quaternion.setFromUnitVectors(V(0, 0, 1), V(...e.n)); return m; };

// ================= HATCHLING =================
//        skin       spots      groove     scutes
const PALETTES = [['#8fbf9a', '#7aad8a', '#437f6e', '#6db095'], ['#9cc5a0', '#86b28d', '#4f8266', '#82b58c'], ['#86b9a4', '#70a591', '#387670', '#62a69a'], ['#a5c79a', '#90b586', '#5c8659', '#8db67f']];
const HEAD = [0, .188, .318];
function turtleKit(v, face, hat) {
  const [skin, spotC, groove, plate] = PALETTES[v], cream = '#f3e4bb', glow = '#b4d6a0', kit = new Kit(T_RIG); // glow: plate centres, the same in all four palettes because the game only swaps the palette's own colours
  const dome = [ell([0, .1, .045], [.2, .128, .19]), ell([0, .088, -.105], [.138, .094, .155])], D = union(dome, .12);
  const seeds = [[0, .2], [0, .115], [0, .01], [0, -.095], [0, -.19], ...[1, -1].flatMap(s => [[s * .125, .165], [s * .135, .062], [s * .125, -.045], [s * .1, -.142], [s * .07, -.225]])];
  const cell = (x, z) => { let a = 1e9, b = 1e9, i1, i2; seeds.forEach((q, i) => { const d = (x - q[0]) ** 2 + (z - q[1]) ** 2; if (d < a) { b = a; i2 = i1; a = d; i1 = i; } else if (d < b) { b = d; i2 = i; } }); const p = seeds[i1], q = seeds[i2]; return -(b - a) / (2 * Math.hypot(p[0] - q[0], p[1] - q[1])); };
  const plates = (x, y, z) => smin(-(cell(x, z) + .0065), (y - .112) * .9, .02) * -1;
  kit.sculpt([...dome, flat3(ell([0, .082, .035], [.232, .232, .222]), .082, .15), flat3(ell([0, .082, -.115], [.163, .163, .182]), .082, .19), ell([0, .062, -.005], [.178, .062, .228])], cream, 'body',
    { k: .035, ks: .025, sub: [{ f: (x, y) => y - .007 }], res: 120, mod: (d, x, y, z) => y > .09 ? d - .0065 * ss(.0, -.013, plates(x, y, z)) * ss(.02, .008, D(x, y, z)) : d, paint: [[groove, (x, y, z) => Math.max(.0995 - y, D(x, y, z) - .013)], [plate, (x, y, z) => Math.max(plates(x, y, z), D(x, y, z) - .02, .1 - y)], [glow, (x, y, z) => Math.max(plates(x, y, z) + .0215 + .02 * ss(-.19, -.215, z), D(x, y, z) - .02, .1 - y)]], tris: 2300, err: .0011 });
  // head + neck, face painted into the surface
  const hr = [.15, .136, .146], c = HEAD, hp = [ell(c, hr), ell(add(c, [0, -.036, .056]), [.108, .08, .1])], Hf = union(hp, .06), fp = (yaw, pit) => { const d = [Math.sin(yaw) * Math.cos(pit), Math.sin(pit), Math.cos(yaw) * Math.cos(pit)]; return surf(Hf, add(c, d, .35), d.map(v => -v)); }, farc = (y0, y1, p0, b, n = 11) => Array.from({ length: n }, (_, i) => { const t = i / (n - 1) * 2 - 1; return fp(y0 + (y1 - y0) * (t + 1) / 2, p0 + b * (1 - t * t)).p; }), E = s => fp(s * .6, .12);
  const P = [[spotC, union([[0, 1.02, .0215], [1.35, 1.12, .0165], [-1.35, 1.12, .0165], [2.75, 1.08, .02], [-2.75, 1.08, .02]].map(([y, p, r]) => ({ f: spot(onEll(c, hr, y, p), r * 1.1, r) })), .004)]];
  for (const s of [-1, 1]) {
    P.push(['#ea9c8a', spot(fp(s * .74, -.27), .027, .0165)]);
    if (face === 'happy') P.push(['#26252b', stroke(farc(s * .6 - .2, s * .6 + .2, .06, .2), .0085, .006)]);
    else P.push(['#232228', spot(E(s), .0395, .047)], ['#48545e', inter(spot(E(s), .033, .0405), not(spot(fp(s * .6, .185), .038, .041)))]);
  }
  if (face === 'sad') { for (const s of [-1, 1]) { P.push(['#355449', stroke([fp(s * .3, .66).p, fp(s * .56, .53).p, fp(s * .82, .38).p], .0085, .0065)]); P.push(['#cfe9ee', spot(fp(s * .84, -.13), .0125, .0185)]); } P.push(['#5c3436', stroke(farc(-.2, .2, -.4, .13), .0125, .0085)]); }
  else P.push(face === 'wow' ? ['#6d3a3c', spot(fp(0, -.3), .021, .018)] : ['#355449', stroke(farc(-.27, .27, -.17, -.17), .0064, .0046)]);
  kit.sculpt([...hp, cone([0, .088, .13], [0, .13, .27], .078, .066)], skin, ['body', 'head'], { k: .06, res: 112, paint: P, tris: 1700, err: .0005, soft: .05, face: 1 });
  if (face !== 'happy') for (const s of [-1, 1]) { glint(kit, fp(s * .6 - .085, .235), .0145, 'head'); glint(kit, fp(s * .6 + .1, .0), .0072, 'head'); }
  // flippers
  for (const s of [1, -1]) {
    const k = s > 0 ? 'L' : 'R', X = p => [p[0] * s, p[1], p[2]];
    kit.sculpt([ell(X([.15, .078, .1]), [.07, .042, .068]), flat3(cone(X([.15, .07, .1]), X([.27, .07, .115]), .058, .056), .07, .36), flat3(cone(X([.27, .07, .115]), X([.415, .07, .025]), .056, .02), .07, .34)], skin, ['body', 'flip' + k, 'tip' + k], { k: .05, res: 72, mod: (d, x, y) => d, paint: [[spotC, union([[.225, .11, .017], [.275, .118, .02], [.325, .088, .015], [.268, .078, .012]].map(([a, b, r]) => ({ f: (x, y, z) => Math.max(Math.hypot(x * s - a, z - b) - r, .073 - y) })), .003)]], tris: 560, err: .0008, soft: .04 });
    kit.sculpt([ell(X([.105, .052, -.19]), [.05, .03, .045]), flat3(cone(X([.11, .048, -.2]), X([.185, .048, -.27]), .034, .036), .048, .42)], skin, ['body', 'rear' + k], { k: .03, res: 34, tris: 150, soft: .03 });
  }
  kit.sculpt([cone([0, .062, -.25], [0, .046, -.325], .026, .008)], skin, 'body', { res: 18, tris: 50 });
  if (hat) { const h = group(put(mesh(new THREE.CylinderGeometry(.002, .056, .14, 18), '#e0705a'), [0, .07, 0]), put(sph('#f6f0df', .02), [0, .145, 0]), ...[.03, .07].map(y => put(mesh(new THREE.TorusGeometry(.057 * (1 - y / .14), .0055, 6, 18), '#f3c969'), [0, y, 0], [PI / 2, 0, 0]))); kit.prim(put(h, add(c, [.02, .126, -.015]), [-.12, 0, -.16]), 'head'); }
  return kit;
}

// ================= PEOPLE =================
const HD = [0, 1.65, .05];

// hand: palm + four fingers + thumb. d = along forearm, n = palm normal, t = thumb side
function handParts(W, d, n, t, grip) {
  const g = grip ? .0128 / .0165 : .013 / .0165; // finger thickness: thin enough to leave a gap between fingers
  const crease = (x, y, z) => { const p = sub3([x, y, z], W), a = dot(p, d), c = dot(p, t); return Math.max(Math.min(Math.abs(c), Math.abs(Math.abs(c) - .0212)) - .0024, .064 - a, Math.abs(c) - .03); };
  const at = (a, b, c) => add(add(add(W, d, a), n, b), t, c), L = [cone(at(-.03, 0, 0), at(.02, 0, 0), .037, .036), cone(at(.03, .004, .015), at(.068, .004, .017), .0285, .026), cone(at(.03, .004, -.014), at(.066, .004, -.017), .0285, .026)], G = [];
  [.0325, .0108, -.0108, -.0325].forEach((q, i) => { const l = [.94, 1.06, 1, .82][i]; if (grip) G.push(cone(at(.07, .004, q), at(.098, .034, q * .96), .0165 * g, .0165 * g), cone(at(.098, .034, q * .96), at(.076, .067, q * .92), .0165 * g, .0155 * g), cone(at(.076, .067, q * .92), at(.05, .064, q * .9), .0155 * g, .0145 * g)); else G.push(cone(at(.068, .005, q), at(.07 + .036 * l, .016, q * 1.02), .0165 * g, .0158 * g), cone(at(.07 + .036 * l, .016, q * 1.02), at(.07 + .06 * l, .034, q), .0158 * g, .0142 * g)); });
  G.push(...(grip ? [cone(at(.022, .012, .034), at(.03, .045, .046), .0185, .0165), cone(at(.03, .045, .046), at(.06, .072, .036), .0165, .0145)] : [cone(at(.018, .01, .032), at(.052, .024, .056), .0185, .0165), cone(at(.052, .024, .056), at(.082, .032, .056), .0165, .014)]));
  return { palm: L, fingers: G, crease };
}

function personKit(sp) {
  const { c, kind, face, gripL, gripR } = sp, R = kind === 'ranger', kit = new Kit(R ? R_RIG : H_RIG), long = !R, B = R ? 1 : 1.1;
  const x0 = .092, shoeTop = R ? .165 : .118;
  // --- legs, socks ---
  for (const s of [1, -1]) {
    const k = s > 0 ? 'L' : 'R', H = [s * x0, .8, 0], K = [s * x0 * 1.06, .46, .016], A = [s * x0 * 1.1, .09, -.004], sockY = R ? .218 : .235;
    if (!c.longLeg) kit.sculpt([cone([s * x0 * 1.04, .56, .006], K, .07, .063), cone(K, A, .06, .043), ell([K[0], .33, -.014], [.053, .115, .058])], c.skin, ['thigh' + k, 'shin' + k, 'foot' + k], { k: .04, res: 62, ks: .01, sub: [{ f: (x, y) => .578 - y }], mod: (d, x, y) => d - .0075 * ss(sockY + .004, sockY - .012, y) - .004 * ss(.02, .0, Math.abs(y - sockY + .018)), paint: [[c.sock, (x, y) => y - sockY], ...(R ? [] : [[c.sockStripe, (x, y) => Math.abs(y - sockY + .038) - .008]])], tris: 520 });
    // footwear, flush sole cut from the same form
    const f = [A[0], 0, 0], b = [ell([f[0], .05, .088], [.063, .053, .085]), ell([f[0], .05, -.022], [.056, .052, .06]), cone([f[0], .07, -.002], [f[0], R ? .2 : .15, -.006], .062, R ? .066 : .062)];
    kit.sculpt(b, c.shoe, ['shin' + k, 'foot' + k], { k: .045, ks: .012, res: 78, sub: [{ f: (x, y) => y - .001 }, { f: (x, y) => shoeTop - y }], mod: (d, x, y, z) => d - .0075 * ss(.037, .024, y) - .005 * ss(shoeTop - .032, shoeTop - .018, y), pad: .01,
      paint: [...(R ? [[c.shoeTop, (x, y) => shoeTop - .024 - y]] : [[c.shoeB, (x, y, z) => Math.max(.115 - z, y - .09)], [c.shoeB, (x, y, z) => Math.max(z + .045, y - .1, .034 - y)]]), [c.sole, (x, y) => y - .03]], tris: 720, soft: .03 });
    const Fb = union(b, .045); for (const q of R ? [.142, .124, .106] : [.1, .084]) { const e = surf(Fb, [f[0], q + .12, .3], nrm([0, -.45, -1])); kit.prim(put(rope(c.lace, [[-.026, -.004, 0], [0, .003, 0], [.026, -.004, 0]], .0052, 5, 5), e.p), 'foot' + k); }
  }
  // --- shorts or trousers: one garment, flat hems ---
  { const hem = c.longLeg ? .135 : .545, L = [ell([0, .855, 0], [(R ? .168 : .165) * (R ? 1.05 : B), .125, .138 * B])];
    for (const s of [1, -1]) c.longLeg ? L.push(cone([s * x0, .8, 0], [s * x0 * 1.06, .46, .014], .108, .086), cone([s * x0 * 1.06, .46, .014], [s * x0 * 1.1, .1, 0], .086, .072)) : L.push(cone([s * x0 * 1.02, .8, 0], [s * x0 * 1.2, .47, .008], .1, R ? .1 : .106));
    if (R) L.push(ell([.062, .845, -.055], [.095, .1, .1]), ell([-.062, .845, -.055], [.095, .1, .1]));
    const hh = c.longLeg ? .05 : .03, fly = stroke([[0, .96, .15], [0, .8, .15]], .003);
    kit.sculpt(L, c.bottom, ['pelvis', 'thighL', 'thighR', ...(c.longLeg ? ['shinL', 'shinR'] : [])], { k: c.longLeg ? .045 : .05, ks: .008, res: 104, sub: [{ f: (x, y) => y - hem }, { f: (x, y) => Math.max(Math.abs(x) - (c.longLeg ? .003 : .009) - Math.max(0, .7 - y) * .03, y - .735) }], mod: (d, x, y) => d - .0065 * ss(hem + hh + .008, hem + hh - .008, y), pad: .01, soft: .045,
      paint: [[c.hem, (x, y) => y - hem - hh], ...[1, -1].map(s => [c.hem, stroke([[s * .1, .945, .13], [s * .148, .875, .1], [s * .175, .835, .03]], .0042)]), ...(c.longLeg ? [] : [1, -1].map(s => [c.hem, (x, y, z) => Math.max(Math.abs(x - s * .078) - .042, Math.abs(y - .815) - .044 - .012 * (1 - Math.abs(x - s * .078) / .042) * (y < .815), z + .03)]))], tris: 1500 }); }
  // --- torso, sleeves, belt ---
  const SL = [], cuts = [], cutT = long ? .9 : .6;
  for (const s of [1, -1]) { const q = side(s); if (long) SL.push(cone(q.S, q.E, .084, .072), cone(q.E, q.W, .072, .058)); else SL.push(cone(q.S, add(q.S, q.d, U * .85), .08, .078)); const o = long ? add(q.E, q.fd, F * cutT) : add(q.S, q.d, U * cutT), dr = long ? q.fd : q.d; cuts.push({ o, dr, s }); }
  const along1 = (x, y, z) => { const q = x > 0 ? cuts[0] : cuts[1]; return (x - q.o[0]) * q.dr[0] + (y - q.o[1]) * q.dr[1] + (z - q.o[2]) * q.dr[2]; };
  const TB = R ? [ell([0, 1.365, -.028], [.088, .052, .075]), cone([0, .9, 0], [0, 1.02, .0], .15, .124), cone([0, 1.02, 0], [0, 1.2, .006], .124, .142), cone([-.1, 1.3, -.005], [.1, 1.3, -.005], .092, .092), ell([.055, 1.215, .05], [.088, .085, .088]), ell([-.055, 1.215, .05], [.088, .085, .088])] : [ell([0, 1.375, -.012], [.092, .06, .082]), cone([0, .95, .004], [0, 1.2, .004], .172, .163), cone([-.105, 1.295, -.004], [.105, 1.295, -.004], .1, .1), ell([0, 1.17, .02], [.165, .14, .15])];
  const Tf = union([...TB, ...SL], .06), bot = R ? .915 : .885, by = R ? .957 : 0, bands = c.stripe;
  const cuffW = long ? .045 : .026, P = [];
  if (R) {
    for (const s of [1, -1]) P.push([c.trim, (x, y, z) => Math.max(Math.abs(x - s * .071) - .04, Math.abs(y - 1.222) - .0135 - .004 * (1 - Math.abs(x - s * .071) / .04) * 1.6, -z, )]);
    P.push([c.trim, (x, y, z) => Math.max(Math.abs(x) - .0032, -z, y - 1.36)], [c.yoke, (x, y, z) => Math.max(z + .012, 1.262 + 1.1 * x * x - y, Math.abs(x) - .162)], [c.trim, (x, y, z) => Math.max(Math.abs(Math.abs(x) - .02) - .0042, z, y - 1.264)], ['#d9b04e', spot(surf(Tf, [.46, 1.6, .02], nrm([-.643, -.766, 0])), .031, .031)], [c.bottom, spot(surf(Tf, [.46, 1.6, .02], nrm([-.643, -.766, 0])), .023, .023)], [c.belt, (x, y) => Math.abs(y - by) - .021]);
  } else {
    if (bands) { P.push([bands, (x, y) => Math.max(Math.abs(y - 1.135) - .024, Math.abs(x) - .24 + (y - 1.135) * 0)], [bands, (x, y, z) => { const q = x > 0 ? cuts[0] : cuts[1], S = side(q.s), t = (x - S.S[0]) * S.d[0] + (y - S.S[1]) * S.d[1]; return Math.max(Math.abs(t - .19) - .021, .2 - Math.abs(x)); }]); }
    if (kind === 'cap') P.push([c.trim, stroke([[-.095, 1.0, .19], [-.075, 1.095, .19], [.075, 1.095, .19], [.095, 1.0, .19]], .0042)].map((v, i) => i ? (f => (x, y, z) => z < .05 ? 1 : f(x, y, .19))(v) : v));
    if (kind === 'cap') for (const y0 of [1.215, 1.172]) P.push(['#f3ead5', (x, y, z) => Math.max(Math.abs(y - y0 - .0085 * Math.sin(x * 70)) - .0085, Math.abs(x) - .09, z)]); // two waves on the back
    P.push([c.trim, (x, y) => y - bot - .036]);
  }
  if (R) P.push([c.bottom, (x, y) => y - by + .021]);
  P.push([c.trim, (x, y, z) => Math.max(-cuffW - along1(x, y, z), .2 - Math.abs(x))]);
  kit.sculpt([...TB, ...SL], c.top, ['pelvis', 'chest', 'upperL', 'upperR', ...(long ? ['foreL', 'foreR'] : [])], { k: .06, ks: .008, res: 150, pad: .012, soft: .055, tris: 2300,
    sub: [{ f: (x, y) => y - bot }, { f: (x, y, z) => Math.max(-along1(x, y, z), .2 - Math.abs(x)) }],
    mod: (d, x, y, z) => { if (R) d -= .0105 * ss(.031, .017, Math.abs(y - by)); else d -= .012 * ss(bot + .12, bot + .036, y) - .0055 * ss(bot + .044, bot + .028, y); d -= .016 * ss(.93, 1.04, y) * ss(1.3, 1.2, y) * ss(.07, .15, Math.abs(x)) * ss(.24, .21, Math.abs(x)); /* fuller sides, so no slit of light shows beside a hanging arm */ if (Math.abs(x) > .2) d -= (long ? -.007 : .005) * ss(-cuffW - .008, -cuffW + .008, along1(x, y, z)); return d; }, paint: P });
  // --- arms and hands ---
  for (const s of [1, -1]) { const k = s > 0 ? 'L' : 'R', q = side(s), h = handFrame(s), H = handParts(h.W, h.d, h.n, h.t, s > 0 ? gripL : gripR);
    if (!long) kit.sculpt([cone(add(q.S, q.d, .14), q.E, .049, .045), cone(q.E, add(q.E, q.fd, .1), .046, .046), cone(add(q.E, q.fd, .1), q.W, .046, .034)], c.skin, ['upper' + k, 'fore' + k, 'hand' + k], { k: .03, res: 64, tris: 700, err: .0012, soft: .055 });
    else kit.sculpt([cone(add(q.E, q.fd, .16), q.W, .04, .034)], c.skin, ['fore' + k, 'hand' + k], { res: 24, tris: 90 });
    kit.sculpt([...H.palm, ...H.fingers], c.skin, ['fore' + k, 'hand' + k], { k: .006, res: 84, tris: 1000, err: .0008, soft: .03, paint: [[c.crease, H.crease]] }); }
  // --- head, face painted in ---
  const hr = [.172, .186, .17], jc = add(HD, [0, -.068, .034]), jr = [.128, .112, .13], nose = [cone(add(HD, [0, -.012, .15]), add(HD, [0, -.03, .176]), .022, .0265)];
  const ears = [1, -1].map(s => ell(add(HD, [s * .17, -.02, -.004]), [.021, .041, .031], [0, s * .35, 0])), Hf = union([ell(HD, hr), ell(jc, jr)], .06), fp = (yaw, pit) => { const d = [Math.sin(yaw) * Math.cos(pit), Math.sin(pit), Math.cos(yaw) * Math.cos(pit)]; return surf(Hf, add(HD, d, .4), d.map(v => -v)); };
  const farc = (y0, y1, p0, b, n = 9) => Array.from({ length: n }, (_, i) => { const t = i / (n - 1) * 2 - 1; return fp(y0 + (y1 - y0) * (t + 1) / 2, p0 + b * (1 - t * t)).p; }), ink = '#2a2226', br = face.brow, FP = [];
  for (const s of [1, -1]) {
    FP.push([c.blush, spot(fp(s * .62, -.2), .033, .0205)]);
    if (face.happy) FP.push([ink, stroke(farc(s * .4 - .16, s * .4 + .16, .03, .13), .0078, .0055)]);
    else { FP.push([ink, spot(fp(s * .4, .06), R ? .0245 : .0225, R ? .033 : .0305)]); if (R) for (const q of [0, 1]) FP.push([ink, stroke([fp(s * (.475 + q * .03), .175 - q * .06).p, fp(s * (.575 + q * .035), .215 - q * .055).p], .0045, .0035)]); }
    FP.push([c.browC || c.hair, stroke(farc(s * .4 - .14, s * .4 + .14, .3 + (face.happy ? .05 : 0), .035).map((p, i) => add(p, [0, s * (i / 8 - .5) * (br || 0) * .13, 0])), .0095, .0065)]);
  }
  const mo = face.mouth;
  if (mo === 'open') { const e = fp(0, -.44); FP.push(['#6d2f33', inter(spot(e, .046, .036), not((x, y) => y - e.p[1] + (0) > .017 ? -1 : 1))], ['#fbf3e4', inter(spot(e, .041, .034), (x, y) => e.p[1] + .006 - y, (x, y) => y - e.p[1] - .013)], ['#d9756a', inter(spot(add2(e, -.026), .027, .016), spot(e, .042, .033))]); }
  else FP.push(['#7b4034', stroke(farc(mo === 'smirk' ? -.12 : -.22, mo === 'flat' ? .17 : .22, -.4, mo === 'flat' ? -.012 : -.075), .0068, .005)]);
  kit.sculpt([ell(HD, hr), ell(jc, jr)], c.face || c.skin, ['chest', 'head'], { k: .06, res: 112, mod: (d, x, y, z) => { let q = smin(d, nose[0].f(x, y, z), .018); q = smin(q, Math.min(ears[0].f(x, y, z), ears[1].f(x, y, z)), .014); return q; }, pad: .04, paint: FP, tris: 2400, err: .0005, face: 1, soft: .05 });
  kit.sculpt([cone([0, 1.36, -.012], [0, 1.54, .01], .064, .058)], c.skin, ['chest', 'head'], { res: 26, tris: 160, soft: .06 });
  if (!face.happy && R) for (const s of [1, -1]) glint(kit, fp(s * .4 - .038, .105), .0078, 'head');
  if (!face.happy && !R) for (const s of [1, -1]) glint(kit, fp(s * .4 - .036, .1), .0064, 'head');
  const hl = p => add(HD, p); // head-local
  if (R) {
    // hair: cap, swept fringe, nape
    // strands at the back, combed from the crown down to where the braid starts
    const comb = (x, y, z) => { const a = Math.atan2(x - .05, 1.86 - y), w = ss(HD[2] - .02, HD[2] - .09, z); return w * (.5 + .5 * Math.cos(a * 13)) ** 3; };
    const under = (x, y, z) => .108 + .2 * (z - HD[2] + .03) - (y - HD[1]), carve = [{ f: (x, y, z) => under(x, y, z) + .008 }, ell(hl([0, -.085, .135]), [.158, .2, .15])];
    kit.sculpt([ell(hl([0, .012, -.022]), [.189, .19, .182]), ell(hl([.02, -.09, -.105]), [.135, .11, .085])], c.hair, 'head', { k: .05, ks: .03, sub: carve, res: 100, tris: 1000, err: .0012, mod: (d, x, y, z) => d + .006 * comb(x, y, z), paint: [[c.hairL, (x, y, z) => Math.max(.5 - comb(x, y, z), z - HD[2] + .02, Math.abs(y - 1.6) - .1) * .02]] });
    for (const s of [1, -1]) kit.sculpt([cone(hl([s * -.012, .112, .124]), hl([s * .088, .1, .136]), .037, .035), cone(hl([s * .088, .1, .136]), hl([s * .168, .005, .08]), .035, .023), cone(hl([s * .166, .01, .085]), hl([s * .176, -.085, .045]), .024, .009)], c.hair, 'head', { k: .03, ks: .01, sub: [{ f: under }], res: 56, tris: 420 });
    // braid: paired strands
    const cu = new THREE.CatmullRomCurve3([hl([.03, -.1, -.16]), ...BRAID.slice(1)].map(p => V(...p))), st = [];
    for (let i = 0; i < 8; i++) { const t = .04 + i / 8 * .84, p = cu.getPointAt(t), d = cu.getTangentAt(t), w = V(0, 0, 1).cross(d).normalize(), r = .046 - i * .0024; for (const s of [1, -1]) { const q = p.clone().addScaledVector(d, s * .018); st.push(cone(q.clone().addScaledVector(w, s * r * .72).addScaledVector(d, -.014).toArray(), q.clone().addScaledVector(w, -s * r * .1).addScaledVector(d, .02).toArray(), r * .78, r * .62)); } }
    const near = q => (x, y, z) => { let m = 1e9; for (let i = q; i < st.length; i += 2) m = Math.min(m, st[i].f(x, y, z)); return m; }, nA = near(0), nB = near(1);
    kit.sculpt(st, c.hair, ['head', 'braid1', 'braid2', 'braid3'], { k: .009, res: 100, tris: 1100, err: .002, soft: .05, paint: [[c.hairL, (x, y, z) => nA(x, y, z) - nB(x, y, z)]] });
    const e = cu.getPointAt(.93).toArray(), e0 = cu.getPointAt(.87).toArray(); kit.sculpt([cone(e0, e, .031, .031)], c.accent, 'braid3', { res: 18, tris: 80 }); kit.sculpt([cone(e, add(e, [-.004, -.045, .002]), .029, .034), cone(add(e, [-.004, -.045, .002]), add(e, [-.01, -.095, .004]), .034, .006)], c.hair, 'braid3', { k: .02, res: 24, tris: 120 });
    // campaign hat, four clean pinches, band raised from the crown
    const hat = new THREE.Group(), crown = [cone([0, .02, 0], [0, .08, 0], .178, .16), ell([0, .165, 0], [.125, .07, .125])];
    const cg = blobGeo(crown, { k: .07, clip: [above(0)], kc: .004, res: 84, pad: .01, mod: (d, x, y, z) => { const a = Math.atan2(z, x), q = Math.hypot(x, z); return d + .05 * ((1 - Math.cos(4 * a)) / 2) ** 1.3 * ss(.075, .19, y) * ss(.012, .075, q) - .0055 * ss(.058, .053, y); } });
    const K2 = new Kit(kit.rig); hat.position.set(...hl([0, .108, -.03])); hat.rotation.x = -.2; hat.scale.setScalar(.97); hat.updateMatrixWorld(true);
    kit.sculptGeo(cg.clone().applyMatrix4(hat.matrixWorld), c.hat, 'head', { paint: [[c.band, (() => { const m = hat.matrixWorld.clone().invert(), v = new THREE.Vector3(); return (x, y, z) => { v.set(x, y, z).applyMatrix4(m); return v.y - .0555; }; })()]], tris: 900 });
    const brim = mesh(new THREE.LatheGeometry([[.1, .004], [.2, -.003], [.29, -.016], [.332, -.01], [.343, .002], [.336, .013], [.29, .006], [.2, .017], [.15, .026]].map(p => new THREE.Vector2(...p)), 44), c.hat); hat.add(brim); kit.prim(hat, 'head');
    // kerchief, collar, badge, buckle, radio
    kit.sculpt([1, -1].map(s => flat3(cone([s * .035, 1.385, .098], [s * .098, 1.352, .108], .026, .012), 1.37, .9)), c.collar, 'chest', { k: .004, res: 48, tris: 220 });
    const ringF = Array.from({ length: 16 }, (_, i) => { const a = i / 16 * 2 * PI, b = (i + 1) / 16 * 2 * PI, q = t => [Math.sin(t) * .083, 1.408 - Math.cos(t) * .02, Math.cos(t) * .083 + .006]; return cone(q(a), q(b), .0255, .0255); });
    kit.sculpt(ringF, c.accent, ['chest', 'head'], { k: .02, res: 60, tris: 420, soft: .08 });
    const kz = surf(Tf, [0, 1.33, .4], [0, 0, -1]).p[2];
    kit.sculpt([ell([0, 1.372, .112], [.028, .023, .022]), cone([-.012, 1.36, .115], [-.036, 1.285, kz + .012], .016, .021), cone([.012, 1.36, .115], [.03, 1.272, kz + .01], .016, .021), cone([-.036, 1.285, kz + .012], [-.044, 1.262, kz + .008], .021, .006), cone([.03, 1.272, kz + .01], [.036, 1.247, kz + .006], .021, .006)], c.accent, 'chest', { k: .008, res: 56, tris: 320 });
    const star = new THREE.Shape(); for (let i = 0; i < 10; i++) { const r = i % 2 ? .0165 : .031, a = PI / 2 + i * PI / 5; star[i ? 'lineTo' : 'moveTo'](Math.cos(a) * r, Math.sin(a) * r); }
    kit.prim(stickOn(mesh(new THREE.ExtrudeGeometry(star, { depth: .005, bevelSize: .0025, bevelThickness: .0025, bevelSegments: 1 }), '#ecc05a'), surf(Tf, [.078, 1.283, .4], [0, 0, -1])), 'chest');
    for (const y of [1.19, 1.12, 1.05]) kit.prim(stickOn(sph('#e9e2cd', [.0075, .0075, .004]), surf(Tf, [0, y, .4], [0, 0, -1]), .001), 'chest'); for (const s of [1, -1]) kit.prim(stickOn(sph('#e9e2cd', [.006, .006, .004]), surf(Tf, [s * .071, 1.213, .4], [0, 0, -1]), .001), 'chest');
    const be = surf(Tf, [0, by, .4], [0, 0, -1]); kit.prim(stickOn(group(rbox('#e3b754', [.034, .026, .007], .006), put(rbox(c.belt, [.019, .012, .004], .003), [0, 0, .005]), put(rbox('#e3b754', [.003, .013, .004], .002), [.004, 0, .008])), be, .011), 'pelvis');
    const ra = surf(Tf, [-.5, by, .05], [1, 0, 0]); kit.prim(stickOn(group(rbox('#3e4a4c', [.03, .05, .019], .008), put(cyl('#2c3537', .0055, .0065, .07, [0, 0, 0], null, 8), [.017, .08, -.004]), put(rbox('#5b6a6c', [.019, .012, .003], .003), [0, .022, .019]), put(rbox('#2c3537', [.019, .015, .003], .003), [0, -.016, .019])), ra, .026), 'pelvis');
  } else {
    const hoodie = kind === 'cap';
    if (hoodie) {
      kit.sculpt([ell([0, 1.4, -.092], [.14, .095, .09], [.35, 0, 0]), cone([-.108, 1.42, -.01], [-.04, 1.385, .098], .042, .034), cone([.108, 1.42, -.01], [.04, 1.385, .098], .042, .034)], c.top, ['chest'], { k: .05, ks: .025, sub: [ell([0, 1.49, -.066], [.1, .095, .09]), ell([0, 1.475, .018], [.085, .1, .088])], res: 72, tris: 700, paint: [[c.trim, union([ell([0, 1.49, -.066], [.105, .1, .095]), ell([0, 1.475, .018], [.09, .105, .093])], .025)], [c.trim, (x, y, z) => Math.max(Math.abs(x) - .005, z + .06)], [c.trim, (x, y, z) => Math.max(y - 1.352, z + .06)]] });
      for (const s of [1, -1]) { const p0 = [s * .04, 1.372, .128], a = surf(Tf, [s * .046, 1.29, .4], [0, 0, -1]).p, b = surf(Tf, [s * .042, 1.225, .4], [0, 0, -1]).p; kit.prim(rope('#f3ead5', [p0, add(a, [0, 0, .006]), add(b, [0, 0, .006])], .0058, 8, 6), 'chest'); kit.prim(put(sph('#f3ead5', [.009, .012, .009]), add(b, [0, -.004, .006])), 'chest'); }
      const lock = (x, y, z) => ss(HD[2] - .03, HD[2] - .09, z) * (.5 + .5 * Math.cos(Math.atan2(x, HD[2] - z) * 11)) ** 3;
      kit.sculpt([ell(hl([0, -.0, -.022]), [.189, .192, .178])], c.hair, 'head', { err: .0007, ks: .012, sub: [ell(hl([0, -.09, .125]), [.176, .2, .165])], res: 84, tris: 700, mod: (d, x, y, z) => d + .005 * lock(x, y, z), paint: [[c.hairL, (x, y, z) => (.72 - lock(x, y, z)) * .02]] });
      const seam = (x, y, z) => { const a = Math.atan2(z - HD[2], x) * 3; return Math.max(Math.abs(Math.sin(a)) * Math.hypot(x, z - HD[2]) / 3 - .0042, HD[1] + .103 - y, y - HD[1] - .208); };
      kit.sculpt([ell(hl([0, .038, -.012]), [.196, .178, .195]), flat3(ell(hl([0, .088, -.215]), [.122, .122, .115]), HD[1] + .088, .1)], c.cap, 'head', { k: .045, kc: .006, clip: [above(HD[1] + .072)], res: 96, pad: .008, mod: (d, x, y, z) => d - .005 * ss(HD[1] + .094, HD[1] + .09, y) * ss(HD[2] - .15, HD[2] - .06, z), paint: [[c.capB, seam], [c.capB, (x, y, z) => Math.max(y - HD[1] - .09, HD[2] - .165 - z)]], tris: 1500 });
      kit.prim(put(sph(c.capB, [.018, .009, .018]), hl([0, .218, -.012])), 'head');
    } else {
      // collar, long hair with a soft parting, headphones
      kit.sculpt(Array.from({ length: 14 }, (_, i) => { const q = t => [Math.sin(t) * .08, 1.418 - Math.cos(t) * .016, Math.cos(t) * .08]; return cone(q(i / 14 * 2 * PI), q((i + 1) / 14 * 2 * PI), .022, .022); }), c.trim, 'chest', { k: .02, res: 50, tris: 300 });
      const part = (x, y, o = 0) => { let g = 0; for (const q of [-.085, 0, .085]) g += Math.exp(-(((x - (q + o) * (1 + (HD[1] - y) * .6)) / .016) ** 2)); return g; };
      kit.sculpt([ell(hl([0, .022, -.018]), [.194, .186, .184]), cone(hl([-.115, -.02, -.07]), hl([-.135, -.29, -.055]), .092, .05), cone(hl([.115, -.02, -.07]), hl([.135, -.29, -.055]), .092, .05), ell(hl([0, -.14, -.115]), [.155, .2, .07])], c.hair, ['head'], { k: .07, ks: .02, sub: [ell(hl([.012, -.075, .15]), [.148, .182, .16])], res: 110, tris: 1500, mod: (d, x, y, z) => { const b = ss(HD[2] - .03, HD[2] - .1, z) * ss(HD[1] + .12, HD[1] - .02, y); return d + .009 * part(x, y) * b; }, paint: [[c.hairL, (x, y, z) => Math.max(.55 - part(x, y, .042), z - HD[2] + .1, Math.abs(y - HD[1] + .1) - .15 - .3 * Math.abs(x)) * .03]] });
      kit.sculpt([cone(hl([.035, .128, .1]), hl([-.1, .09, .13]), .034, .034), cone(hl([-.1, .1, .132]), hl([-.166, -.035, .04]), .036, .018)], c.hair, 'head', { k: .03, res: 42, tris: 220 });
      const band = Array.from({ length: 13 }, (_, i) => { const a = i / 12 * PI; return hl([Math.cos(a) * .212, Math.sin(a) * .222 - .005, -.012]); });
      const g = group(put(mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(band.map(p => V(...p))), 22, .014, 7), c.phones)), ...[1, -1].flatMap(s => [put(mesh(new THREE.CylinderGeometry(.052, .058, .034, 18), c.phones), hl([s * .216, -.018, -.004]), [0, 0, -s * PI / 2]), put(mesh(new THREE.CylinderGeometry(.034, .034, .008, 16), '#f7efdc'), hl([s * .236, -.018, -.004]), [0, 0, -s * PI / 2]), put(mesh(new THREE.TorusGeometry(.043, .016, 8, 18), '#3a3f4a'), hl([s * .196, -.018, -.004]), [0, PI / 2, 0])])); kit.prim(g, 'head');
    }
  }
  return kit;
}
const add2 = (e, dy) => ({ p: [e.p[0], e.p[1] + dy, e.p[2]], n: e.n });

const RANGER_C = { skin: '#c68b64', face: '#d49a72', crease: '#93593f', blush: '#dd7760', hair: '#402b27', hairL: '#5d4036', top: '#b3b9ab', trim: '#8d9686', yoke: '#98a290', collar: '#c3c8bb', bottom: '#4d6b4e', hem: '#3f5a41', belt: '#5b3d2c', sock: '#efe6cd', shoe: '#7a5239', shoeTop: '#8d6246', sole: '#432e22', lace: '#e6cf9c', accent: '#de6b55', hat: '#c39a62', band: '#6b4632' };
const face = o => ({ happy: !!o.happy, mouth: o.mouth || 'smile', brow: o.brow || 0 });
export function ranger(o = {}) {
  const b = o.broom, sp = { kind: 'ranger', c: { ...RANGER_C, ...o.colors }, face: face(o), gripL: b?.tL != null, gripR: b?.tR != null }, ch = character('ranger|' + JSON.stringify(sp), () => personKit(sp));
  posePerson(ch, { ...o.pose, braid: Array.isArray(o.braid?.[0]) ? undefined : o.braid || o.pose?.braid }, b); if (b) ch.add(broom(b.a, b.d)); if (b) ch.userData.miss = Math.max(...['L', 'R'].filter(k => b['t' + k] != null).map(k => gripPoint(ch, k).distanceTo(V(...along(b.a, b.d, b['t' + k]))))); return ch;
}
const TEEN_C = { cap: { top: '#c9705c', bottom: '#5d6a86', cap: '#3f5f6e', skin: '#e3b08f', crease: '#b97f62', hairL: '#9a6741', blush: '#dc8d77', hair: '#8a5a38', sock: '#f4eddb', sockStripe: '#c9705c', shoe: '#eae3d3', shoeB: '#3f5f6e', sole: '#fbf6ea', lace: '#3f5f6e', trim: '#b05c4a', hem: '#4d5972', capB: '#33505d' }, long: { top: '#8f86ad', bottom: '#46506b', stripe: '#efe6cd', skin: '#a06a4e', crease: '#6d4331', blush: '#c06f58', hair: '#33262b', hairL: '#4d3a42', sock: '#f4eddb', sockStripe: '#8f86ad', shoe: '#de8a6a', shoeB: '#f4eddb', sole: '#fbf6ea', lace: '#fbf6ea', trim: '#776f97', hem: '#5a6583', longLeg: true, phones: '#ecc05a' } };
export function teen(o = {}) {
  const kind = o.style === 'cap' ? 'cap' : 'long', c = { ...TEEN_C[kind], ...o.colors }; if (o.phones) c.phones = o.phones; if (o.phone) o.phone = true;
  const sp = { kind, c, face: { ...face(o), mouth: o.mouth || (o.happy ? 'smile' : 'flat') }, gripL: false, gripR: !!o.gripR }, ch = character('teen_' + kind + '|' + JSON.stringify(sp), () => personKit(sp));
  posePerson(ch, o.pose); if (kind === 'long') ch.scale.multiplyScalar(.95); return ch;
}
export const phone = () => group(rbox('#3c4048', [.036, .072, .007], .006), put(rbox('#5d97a5', [.031, .066, .002], .002), [0, 0, .0065]), put(rbox('#26282e', [.011, .011, .003], .002), [.018, .052, -.0075]), put(sph('#8fa3a8', [.005, .005, .003]), [.018, .052, -.0105]));

// ================= BROOM ================= (origin at the top of the handle)
const BR = {};
export function broom(a, dir, L = 1.25) {
  if (!BR[L]) {
    const kit = new Kit([{ n: 'broom', p: null, a: [0, 0, 0], b: [0, -L, 0] }]), y = v => -L - v, tips = [-.142, -.072, 0, .072, .142];
    kit.prim(put(mesh(new THREE.CylinderGeometry(.0185, .0195, L, 12), '#c08f58'), [0, -L / 2, 0]), 'broom'); kit.prim(put(sph('#de6b55', [.0205, .03, .0205]), [0, -.012, 0]), 'broom'); kit.prim(put(mesh(new THREE.TorusGeometry(.0188, .004, 6, 14), '#f5e6bd'), [0, -.045, 0], [PI / 2, 0, 0]), 'broom');
    const F0 = tips.map(x => cone([x * .16, y(.0), 0], [x, y(.345), 0], .034, .043)), z = .74, sq = p => ({ f: (x, yy, zz) => p.f(x, yy, zz / z) * .8, lo: [p.lo[0], p.lo[1], p.lo[2] * z], hi: [p.hi[0], p.hi[1], p.hi[2] * z] });
    kit.sculpt([...F0.map(sq), cone([0, -L + .05, 0], [0, y(.02), 0], .024, .042)], '#e2bd6d', 'broom', { k: .05, ks: .006, res: 92, pad: .008, sub: [{ f: (x, yy) => yy - y(.36) }],
      mod: (d, x, yy) => { const v = -yy - L; let q = d - .0065 * ss(.09, .07, v) - .0055 * ss(.021, .007, Math.abs(v - .125)); if (v > .15) { const u = x / (.16 + .84 * Math.min(1, v / .345)); q += .0052 * (.5 + .5 * Math.cos(u * 88)) * ss(.15, .24, v); } return q; },
      paint: [['#d3a955', (x, yy) => { const v = -yy - L, u = x / (.16 + .84 * Math.min(1, v / .345)); return Math.max(.0 - (Math.cos(u * 88) - .55) * .01, .19 - v); }], ['#de6b55', (x, yy) => -yy - L - .08], ['#de6b55', (x, yy) => Math.abs(-yy - L - .125) - .0135], ['#f5e6bd', (x, yy) => Math.abs(-yy - L - .125) - .0032]], tris: 900, err: .001 });
    BR[L] = kit.geometry();
  }
  const m = new THREE.Mesh(BR[L], [mat('#ffffff', { vertexColors: true, side: 0 }), mat('#ffffff')]); m.castShadow = m.receiveShadow = true; m.name = 'broom'; const g = group(m); g.name = 'broom'; g.position.set(...a); g.quaternion.setFromUnitVectors(V(0, -1, 0), V(...dir).normalize()); return g;
}
export const BROOM_LEN = 1.25 + .36;

// ================= GULL =================
function gullKit(fly, stun) {
  const kit = new Kit(gRig(fly)), Wh = '#f6f3ea', G = '#a7b1b6', Gd = '#8e999f', K = '#45474f', hc = [0, .535, .185], hr = [.09, .087, .095], E = s => onEll(hc, hr, s * .82, .16), P = [];
  for (const s of [1, -1]) { if (stun) for (const q of [.75, -.75]) { const e = E(s), r0 = nrm(crs([0, 1, 0], e.n)), v = add(r0.map(t => t * Math.cos(q) * .024), [0, Math.sin(q) * .024, 0]); P.push(['#2b2a30', stroke([sub3(e.p, v), add(e.p, v)], .0052)]); } else P.push(['#f0c65c', spot(E(s), .0255, .0255)], ['#26252b', spot(onEll(hc, hr, s * .79, .16), .0145, .0155)], [K, stroke([onEll(hc, hr, s * .44, .31).p, onEll(hc, hr, s * .78, .5).p, onEll(hc, hr, s * 1.12, .62).p], .0085, .0062)]); }
  const body = [ell([0, .3, -.01], [.13, .125, .21], [-.12, 0, 0]), cone([0, .34, .09], [0, .5, .165], .096, .078), ell(hc, hr), cone([0, .3, -.14], [0, .325, -.3], .085, .04), flat3(ell([0, .332, -.365], [.085, .085, .115]), .332, .17)];
  if (fly) { P.push([G, (x, y, z) => Math.max(ell([0, .43, -.045], [.112, .1, .2]).f(x, y, z), .36 - y)]); for (const x0 of [-.028, .028]) P.push([Gd, (x, y, z) => Math.max(Math.abs(x - x0 * (1 + (-.33 - z) * 5)) - .0052, z + .37)]); }
  if (!fly) for (const s of [1, -1]) body.push(cone([s * .055, .2, .0], [s * .055, .14, .002], .036, .016));
  kit.sculpt(body, Wh, ['body', 'head'], { k: .05, res: 128, paint: P, tris: 2200, err: .0005, face: 1, soft: .06, limit: ['head', (x, y) => ss(.38, .47, y)] });
  if (!stun) for (const s of [1, -1]) glint(kit, onEll(hc, hr, s * .79 - .05, .215), .0048, 'head');
  const O = '#e99d3b', bk = p => add(hc, p);
  kit.sculpt([cone(bk([0, .002, .075]), bk([0, -.002, .19]), .029, .0175), cone(bk([0, -.002, .19]), bk([0, -.032, .212]), .0175, .0075)], O, 'head', { k: .02, res: 46, tris: 240, err: .0006 });
  kit.sculpt([cone(bk([0, -.017, .07]), bk([0, -.022, .178]), .0205, .0105)], O, 'jaw', { res: 30, tris: 120, paint: [['#cf5f4c', (x, y, z) => Math.hypot(z - hc[2] - .152, y - hc[1] + .03) - .0135]] });
  for (const s of [1, -1]) {
    const k = s > 0 ? 'L' : 'R', X = p => [p[0] * s, p[1], p[2]], Pk = '#e2a08c';
    const lg = [cone([s * .055, .17, .002], [s * .055, .1, -.006], .0125, .0135), cone([s * .055, .1, -.006], [s * .055, .02, .002], .0135, .0105)];
    kit.sculpt([...lg, ...[-.5, 0, .5].map(a => flat3(cone([s * .055, .012, 0], [s * .055 + Math.sin(a) * .088, .012, Math.cos(a) * .088], .0125, .01), .012, .72)), flat3(ell([s * .055, .008, .04], [.032, .032, .04]), .008, .16), cone([s * .055, .014, 0], [s * .055, .008, -.028], .009, .006)], Pk, ['leg' + k, 'foot' + k], { soft: .02, k: .008, res: 58, sub: [{ f: (x, y) => y - .0005 }], ks: .003, tris: 260 });
    if (fly) {
      const W = GW.map(X), H = .375, T = [.095, .088, .066, .02];
      const arm = union([flat3(cone(W[0], W[1], T[0], T[1]), H, .27), flat3(cone(W[1], W[2], T[1], T[2]), H, .24), ell(X([.075, .36, .045]), [.075, .048, .1])], .04);
      const tips = [[.6, -.02, .82, -.17, .056, .018], [.585, -.05, .765, -.215, .044, .019], [.56, -.065, .7, -.24, .042, .02], [.53, -.07, .625, -.24, .04, .02]].map(([x, z, x2, z2, a, b]) => flat3(cone(X([x, H, z]), X([x2, H, z2]), a, b), H, .25)), hand = union(tips, .022);
      const slots = [[.64, -.085, .79, -.194], [.615, -.1, .728, -.235], [.585, -.105, .66, -.246]].map(([a, b, p, q]) => stroke([[a * s, 0, b], [p * s, 0, q]], .0052, .0058));
      const lead = x => { x = Math.abs(x); return x < GW[1][0] ? GW[0][2] + (GW[1][2] - GW[0][2]) * (x - GW[0][0]) / (GW[1][0] - GW[0][0]) : x < GW[2][0] ? GW[1][2] + (GW[2][2] - GW[1][2]) * (x - GW[1][0]) / (GW[2][0] - GW[1][0]) : GW[2][2] + (GW[3][2] - GW[2][2]) * (x - GW[2][0]) / (GW[3][0] - GW[2][0]); };
      // feather rows: each feather is a rounded tile along the wing. fe: 0 mid-feather, 1 at its sides
      const N = .062, fe = (x, z, o = 0) => Math.abs(((Math.abs(x) + (z - lead(x)) * .3) / N + o + 9) % 1 - .5) * 2, row = (o, e, r) => (x, y, z) => z - lead(x) + e - r * fe(x, z, o) ** 2;
      const top = (x, y) => H - .002 - y, dark = (x, y, z) => .585 - Math.abs(x) - (z + .05) * .3;
      kit.sculpt([{ f: (x, y, z) => smin(arm(x, y, z) + .016 * fe(x, z) ** 3 * ss(-.05, -.085, z - lead(x)) * ss(.12, .2, Math.abs(x)) * .8, hand(x, y, z), .02), lo: s > 0 ? [-.01, .3, -.27] : [-.85, .3, -.27], hi: s > 0 ? [.85, .42, .22] : [.01, .42, .22] }], Wh, ['body', 'wing' + k, 'wing2' + k, 'wing3' + k], { k: .02, res: 150, soft: .06, tris: 1500, err: .0009,
        paint: [[Gd, inter(top, not(row(0, .076, .024)))], [G, inter(top, not(row(.5, .024, .03)))], [K, dark], [Gd, (x, y, z) => Math.max(dark(x, y, z) + .02, H - y, Math.min(...slots.map(f => f(x, 0, z))))]] });
    } else {
      kit.sculpt([ell([s * .104, .325, -.005], [.037, .094, .168], [-.16, -s * .09, s * .14]), cone([s * .1, .325, -.1], [s * .06, .345, -.32], .054, .021), flat3(cone([s * .06, .345, -.3], [s * .012, .352, -.465], .026, .006), .347, .45)], G, ['body', 'fold' + k], { k: .05, res: 78, tris: 480, soft: .05, paint: [[Wh, (x, y, z) => Math.max(y - .279 + z * .19, -.27 - z)], [K, (x, y, z) => z + .3]] });
    }
  }
  return kit;
}

// ================= RACCOON =================
function raccoonKit(grin) {
  const kit = new Kit(RC_RIG), Fu = '#989994', Dk = '#66686a', M = '#3f4047', L = '#ece6d7';
  const T = [ell([0, .275, -.005], [.182, .205, .172]), ell([0, .45, .022], [.128, .16, .12]), cone([0, .5, .03], [0, .63, .055], .1, .085)], Tf = union(T, .1), Tf0 = union(T, .05);
  const A = [], ends = [];
  for (const s of [1, -1]) { const q = RA(s); A.push(cone(q.S, q.E, .052, .046), cone(q.E, q.W, .046, .036), cone([s * .098, .19, .01], [s * .115, .07, .018], .088, .056)); ends.push([q.W, q.fd]); }
  kit.sculpt([{ f: (x, y, z) => { let d = smin(Tf0(x, y, z), Math.min(A[2].f(x, y, z), A[5].f(x, y, z)), .05); for (const s of [0, 3]) d = smin(d, smin(A[s].f(x, y, z), A[s + 1].f(x, y, z), .03), .032); return d; }, lo: [-.42, .02, -.2], hi: [.42, .66, .25] }], Fu, ['body', 'chest', 'clavL', 'clavR', 'upperL', 'foreL', 'upperR', 'foreR', 'legL', 'legR'], { k: .05, res: 150, soft: .06, tris: 3000, err: .0008, paint: [[Dk, (x, y, z) => Math.max(z + .02, Math.abs(x) - (.03 + .085 * ss(.14, .34, y) - .055 * ss(.38, .54, y)))], [L, ell([0, .335, .165], [.118, .2, .13]).f], ...[0, 1].map(i => [M, (x, y, z) => -(dot(sub3([x, y, z], ends[i][0]), ends[i][1]) + .045 - (Math.sign(x) === (i ? -1 : 1) ? 0 : 9))]), [M, (x, y) => y - .072]] });
  for (const s of [1, -1]) { // paws: little hands
    const k = s > 0 ? 'L' : 'R', q = RA(s), d = q.fd, n = nrm(add([-s * .4, -.75, -.2], d, -dot([-s * .4, -.75, -.2], d))), t = crs(n, d), p = (a, b, c) => add(add(add(q.W, d, a), n, b), t, c);
    kit.sculpt([cone(p(-.02, 0, 0), p(.012, 0, 0), .034, .032), cone(p(.024, .002, -.014), p(.024, .002, .014), .027, .027), ...[-1.5, -.5, .5, 1.5].map(i => cone(p(.036, .004, i * .0135), p(.088 - Math.abs(i) * .005, .02, i * .0225), .0125, .0082)), cone(p(.012, .006, s * -.026), p(.038, .02, s * -.05), .0115, .008)], M, ['fore' + k, 'hand' + k], { k: .009, res: 60, tris: 460, err: .0009 });
    kit.sculpt([ell([s * .118, .036, .035], [.05, .036, .068]), ...[-1.5, -.5, .5, 1.5].map(i => cone([s * .12 + i * .019, .024, .08], [s * .12 + i * .0245, .017, .122], .0175, .0125))], M, ['leg' + k, 'foot' + k], { k: .016, ks: .004, sub: [{ f: (x, y) => y - .001 }], res: 54, tris: 320 });
  }
  // tail: one form, bands painted along its length
  { const cu = new THREE.CatmullRomCurve3(TAIL.map(p => V(...p))), N = 26, pts = Array.from({ length: N + 1 }, (_, i) => cu.getPointAt(i / N).toArray()), rad = t => .042 + .058 * Math.sin(Math.min(1, t * 1.55) * PI / 2) - .062 * ss(.62, 1.05, t), prm = (x, y, z) => { let b = 1e9, u = 0; for (let i = 0; i < N; i++) { const a = pts[i], ab = sub3(pts[i + 1], a), ap = [x - a[0], y - a[1], z - a[2]], t = Math.min(1, Math.max(0, dot(ap, ab) / dot(ab, ab))), D = len(add(ap, ab, -t)); if (D < b) { b = D; u = (i + t) / N; } } return u; };
    kit.sculpt(Array.from({ length: N / 2 }, (_, i) => cone(pts[i * 2], pts[i * 2 + 2], rad(i * 2 / N), rad((i * 2 + 2) / N))), Fu, ['body', 'tail1', 'tail2', 'tail3', 'tail4'], { k: .03, res: 84, soft: .06, tris: 900, err: .0014, paint: [[M, (x, y, z) => { const u = prm(x, y, z); return Math.min(...[.27, .45, .63, .81].map(c => Math.abs(u - c) - .044), .955 - u) * .6; }]] }); }
  // head
  const c = [0, .672, .082], h = p => add(c, p), hp = [ell(c, [.166, .14, .14]), ell(h([-.11, -.045, .012]), [.09, .07, .075]), ell(h([.11, -.045, .012]), [.09, .07, .075]), cone(h([0, -.045, .07]), h([0, -.058, .178]), .076, .037), ...[1, -1].flatMap(s => [cone(h([s * .165, -.055, -.005]), h([s * .225, -.075, -.02]), .045, .012), ])], ears = [1, -1].map(s => cone(h([s * .08, .095, -.012]), h([s * .1, .158, -.018]), .05, .034)), earM = (d, x, y, z) => smin(d, Math.min(ears[0].f(x, y, z), ears[1].f(x, y, z)), .018);
  const Hf = union(hp, .045), on = (x, y) => surf(Hf, h([x, y, .4]), [0, 0, -1]), el2 = (p, r, a) => ell(h(p), r, [0, 0, a || 0]);
  const P = [[Dk, (x, y, z) => Math.max(z - c[2] + .01, Math.abs(x) - .058 - .02 * ss(.62, .74, y))], [L, el2([0, -.085, .19], [.078, .055, .13]).f]];
  for (const s of [1, -1]) P.push([L, el2([s * .093, .062, .12], [.076, .03, .11], -s * .32).f], [L, el2([s * .185, -.075, .04], [.068, .052, .1], s * .2).f], ['#d8c3b4', (x, y, z) => Math.max(ell(h([s * .093, .138, .028]), [.029, .036, .05], [0, 0, -s * .3]).f(x, y, z), h([0, 0, -.018])[2] - z)], [M, (x, y, z) => Math.max(h([0, .157, 0])[1] - y + (z - h([0, 0, -.02])[2]) * .5, .045 - Math.abs(x))]);
  P.push([M, union([el2([.083, -.002, .13], [.082, .046, .12], -.36), el2([-.083, -.002, .13], [.082, .046, .12], .36), el2([0, .045, .13], [.017, .085, .12])], .035)]);
  for (const s of [1, -1]) { const lid = (x, y) => y - h([0, .021, 0])[1] - (Math.abs(x) - .068) * .42; P.push(['#fbf7ec', inter(spot(on(s * .068, .008), .029, .029), lid)], ['#1f1e24', inter(spot(on(s * .064, .005), .0165, .0185), lid)]); }
  P.push([M, stroke([-.068, -.08, -.09, -.1].map(y => on(0, y).p), .0046)], grin ? ['#5c2f34', (x, y, z) => { const v = h([0, -.1, 0])[1] - .012 * (1 - (x / .05) ** 2) + .012; return Math.max(Math.abs(y - v) - .011 * Math.sqrt(Math.max(0, 1 - (x / .05) ** 2)) - .0015, Math.abs(x) - .05, h([0, 0, .06])[2] - z); }] : [M, stroke(Array.from({ length: 11 }, (_, i) => { const x = (i / 5 - 1) * .042; return on(x, -.103 + 9 * x * x + (x > 0 ? .1 * x : 0)).p; }), .0056, .0042)]);
  kit.sculpt(hp, Fu, 'head', { k: .045, res: 128, mod: earM, pad: .05, paint: P, tris: 3000, err: .0004, face: 1 });
  if (grin) { const e = on(.022, -.101); kit.prim(put(mesh(new THREE.ConeGeometry(.0065, .016, 6), '#fbf7ec'), add(e.p, [0, -.004, .002]), [PI, 0, 0]), 'head', { face: 1 }); }
  kit.prim(put(sph('#26252b', [.027, .02, .019]), h([0, -.04, .21])), 'head'); glint(kit, { p: h([.007, -.028, .225]), n: [0, .5, .86] }, .0055, 'head', 1.4);
  for (const s of [1, -1]) glint(kit, onS(on(s * .064 + .006, .0105)), .0052, 'head');
  return kit;
}
const onS = e => e;
export const human = teen;

// where a held object sits, in character space
export function holdPhone(ch, k = 'R', turn = 1.25) { const g = gripPoint(ch, k), p = phone(); p.name = 'phone'; p.position.copy(g).add(V(0, .035, 0)); ch.add(p); const h = headAt(ch, 'head').add(V(0, .18, 0)), q = new THREE.Matrix4().lookAt(h, p.position, V(0, 1, 0)); p.quaternion.setFromRotationMatrix(q); p.rotateY(turn); return ch; }

export function turtle(o = {}) { const v = (o.variant || 0) % 4, face = o.face || (o.happy ? 'happy' : 'open'), ch = character(`turtle|${v}|${face}|${!!o.hat}`, () => turtleKit(v, face, !!o.hat)); ch.position.y = o.y || 0; return poseTurtle(ch, o); }
export function gull(o = {}) { const ch = character(`gull${o.fly ? '_fly' : ''}|${!!o.stun}`, () => gullKit(!!o.fly, !!o.stun)); return poseGull(ch, o); }
export function raccoon(o = {}) { const ch = character('raccoon|' + !!o.grin, () => raccoonKit(!!o.grin)); return poseRaccoon(ch, o); }
export { PALETTES };
