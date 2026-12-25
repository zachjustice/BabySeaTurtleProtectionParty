// Summoned demons: brawler, fire thrower, flyer. Hell's lifeguards, on loan for the day.
import * as THREE from 'three';
import { cone, ell, box, flat3, group, put, rbox, cyl, sph, rope, mesh, mat, V, rng, smin } from '../src/sdf.js';
import { turtle, ranger, raccoon, gull } from '../src/characters.js';
import { sc, burst, torus, lathe, glow, flame, stand, LAND, SEA, TURN } from './kit.js';
import { GAME } from './stage.js';
import { h } from '../src/world.js';
const PI = Math.PI, K = { red: '#b8402f', redD: '#8c2c2b', plum: '#6d3b5e', plumD: '#4d2948', ember: '#d9693a', emberD: '#a94529', horn: '#f0dfb8', dark: '#2f2329', eye: '#ffd75e', cream: '#f5ecd6', coral: '#de6b55', gold: '#ecc05a', teal: '#5d97a5' };
const chain = (P, r0, r1) => { const c = new THREE.CatmullRomCurve3(P.map(p => V(...p))), n = 8, q = Array.from({ length: n + 1 }, (_, i) => c.getPoint(i / n).toArray()); return q.slice(1).map((b, i) => cone(q[i], b, r0 + (r1 - r0) * i / n, r0 + (r1 - r0) * (i + 1) / n)); };
const both = f => [1, -1].flatMap(f), flip = (P, s) => P.map(([x, y, z]) => [x * s, y, z]);
const horn = (P, r, c = K.horn) => sc(chain(P, r, .008), c, { k: .02, res: 46 });
// angry glowing eye: ball with a slanted lid
const eye = (x, y, z, r, s, lid) => group(glow(sph(K.eye, r, [x, y, z]), K.eye), glow(sph(K.dark, [r * .3, r * .62, r * .3], [x - s * r * .12, y - r * .08, z + r * .8]), K.dark), put(sc([box([0, 0, 0], [r * 1.25, r * .42, r * 1.05], r * .3)], lid, { res: 24 }), [x, y + r * .72, z + r * .16], [.15, 0, s * .42]));
const teeth = (n, w, y, z, h, up, bend = .1) => group(Array.from({ length: n }, (_, i) => { const t = i / (n - 1) * 2 - 1; return put(mesh(new THREE.ConeGeometry(h * .36, h, 7), K.cream), [t * w, y + (up ? 1 : -1) * h * .3, z - bend * t * t], [up ? 0 : PI, 0, 0]); }));
const claws = (P, d, r, c = K.horn) => group([-1, 0, 1].map(i => sc([cone(P, [P[0] + i * r * .9 + d[0], P[1] + d[1], P[2] + d[2]], r * .34, .005)].map(p => ({ ...p, f: (x, y, z) => p.f(x - i * r * .55, y, z), lo: [p.lo[0] - r, p.lo[1], p.lo[2]], hi: [p.hi[0] + r, p.hi[1], p.hi[2]] })), c, { res: 24 })));
const tail = (P, r, c, tip) => group(sc(chain(P, r, r * .4), c, { k: .02, res: 60 }), put(mesh(new THREE.ConeGeometry(r * 1.8, r * 4, 4), tip), P.at(-1), [0, 0, -.5], [1, 1, .4]));

export function brawler(o = {}) { // huge arms, small legs, armbands. level 1 to 3
  const g = group(), lvl = o.level || 2, a = o.punch || 0, arms = [[[.42, 1.38, 0], [.86, 1.2, .08], [.92, .72, .3], [.86, .4, .42]], a ? [[-.42, 1.4, 0], [-.78, 1.6, .2], [-.8, 1.75, .6], [-.62, 1.7, .98]] : [[-.42, 1.38, 0], [-.86, 1.2, .08], [-.92, .72, .3], [-.86, .4, .42]]];
  const body = [ell([0, 1.16, 0], [.58, .52, .42]), ell([0, .74, .03], [.4, .36, .34]), ell([.4, 1.42, -.03], [.34, .3, .3]), ell([-.4, 1.42, -.03], [.34, .3, .3]), ...both(s => [cone([s * .22, .6, 0], [s * .28, .24, .03], .2, .15), ell([s * .29, .1, .09], [.18, .11, .24])]), ...arms.flatMap(P => [cone(P[0], P[1], .24, .22), cone(P[1], P[2], .2, .25), ell(P[3], [.27, .25, .27])])];
  g.add(sc(body, K.red, { k: .13, ks: .03, res: 130, sub: [{ f: (x, y) => y - .004 }], paint: [[K.ember, ell([0, .98, .42], [.38, .46, .2]).f], [K.dark, (x, y) => y - .07]] }));
  // belly folds
  for (const y of [.72, .86]) g.add(rope(K.emberD, [[-.2, y + .03, .355], [0, y, .4], [.2, y + .03, .355]], .012, 10, 6));
  const hd = group(sc([ell([0, 0, 0], [.36, .29, .3]), ell([0, -.12, .12], [.33, .19, .24])], K.red, { k: .1, ks: .02, res: 80, sub: [ell([0, -.15, .33], [.24, .075, .16])], paint: [[K.dark, ell([0, -.15, .33], [.255, .09, .17]).f]] }), teeth(6, .19, -.08, .375, .08, false, .06), teeth(2, .15, -.2, .325, .2, true, 0), eye(.13, .06, .265, .072, 1, K.redD), eye(-.13, .06, .265, .072, -1, K.redD), ...both(s => [horn(flip(lvl > 1 ? [[.24, .16, 0], [.5, .22, .02], [.66, .42, .06], [.62, .68, .12]] : [[.2, .18, 0], [.27, .28, .01], [.3, .38, .03], [.28, .46, .05]], s), lvl > 1 ? .115 : .085), ...(lvl > 1 ? [torus(K.gold, .108, .02, [s * .36, .19, .01], [0, PI / 2, 0])] : []), sc([flat3(cone([s * .32, .0, -.02], [s * .56, -.02, -.1], .07, .01), 0, .8)], K.red, { res: 24 })]));
  hd.position.set(0, 1.66, .2); hd.rotation.x = .08; if (lvl === 1) hd.scale.setScalar(1.25); g.add(hd);
  // inflatable armbands and whistle
  if (lvl > 1) for (let i = 0; i < 5; i++) g.add(sc([cone([0, 1.6 - i * .2, -.3 - .1 * Math.sin(i * .8)], [0, 1.72 - i * .2, -.52 - .1 * Math.sin(i * .8)], .075, .01)], K.horn, { res: 20 }));
  if (lvl > 2) for (const s of [1, -1]) g.add(put(flame(.75, .19), [s * .62, 1.62, 0], [PI, 0, -s * .3]), put(flame(.5, .12), [s * .84, 1.46, .02], [PI, 0, -s * .7]));
  arms.forEach((P, i) => { const s = i ? -1 : 1, d = V(...P[1]).sub(V(...P[0])).normalize(), q = new THREE.Quaternion().setFromUnitVectors(V(0, 0, 1), d), m = group(torus(K.gold, .235, .085, [0, 0, -.045]), torus(K.cream, .235, .085, [0, 0, .065])); m.quaternion.copy(q); m.position.copy(V(...P[0]).lerp(V(...P[1]), .72)); if (lvl > 1) g.add(m); g.add(claws(add3(P[3], [0, i && a ? -.02 : -.14, .16]), [0, i && a ? -.06 : -.12, .16], .2)); });
  g.add(rope(K.cream, [[-.34, 1.62, .1], [-.2, 1.36, .4], [0, 1.24, .46], [.2, 1.36, .4], [.34, 1.62, .1]], .016, 20, 6), put(group(cyl(K.teal, .055, .055, .06, [0, 0, 0], [0, 0, PI / 2]), rbox(K.teal, [.022, .022, .06], .01, [0, .03, .06])), [0, 1.18, .47]));
  g.add(tail([[0, .7, -.3], [.1, .4, -.7], [.3, .5, -1.0], [.35, .85, -1.05]], .08, K.red, K.redD)); return g;
}
const add3 = (a, b) => a.map((v, i) => v + b[i]);
export function thrower(o = {}) { // tall and thin, sunglasses, zinc on the nose
  const g = group(), hR = [-.62, 1.72, .36], P = [[.2, 1.4, 0], [.54, 1.16, -.08], [.24, .97, .12]];
  g.add(sc([ell([0, 1.24, 0], [.26, .3, .19]), ell([0, .92, .01], [.17, .2, .14]), ell([0, .8, 0], [.2, .13, .17]), cone(P[0], P[1], .085, .065), cone(P[1], P[2], .065, .06), cone([-.2, 1.4, 0], [-.5, 1.3, .1], .085, .065), cone([-.5, 1.3, .1], hR, .065, .055), ell(add3(hR, [0, .03, .01]), [.1, .055, .09]), ell(P[2], [.08, .065, .07]), cone([0, 1.4, 0], [0, 1.62, .04], .1, .09), ...both(s => [cone([s * .12, .76, 0], [s * .2, .44, .1], .12, .08), cone([s * .2, .44, .1], [s * .2, .2, -.08], .075, .055), cone([s * .2, .2, -.08], [s * .22, .06, .04], .055, .07)])], K.ember, { k: .07, ks: .02, res: 130, sub: [{ f: (x, y) => y - .004 }], paint: [[K.dark, (x, y, z) => y - .1], [K.cream, (x, y, z) => Math.max(ell([0, 1.12, .2], [.15, .34, .13]).f(x, y, z))]] }));
  // swim shorts
  g.add(sc([ell([0, .82, 0], [.225, .13, .19]), ell([0, .7, .02], [.19, .12, .165]), ...both(s => cone([s * .12, .78, 0], [s * .18, .55, .07], .15, .14))], K.teal, { k: .05, ks: .01, res: 70, sub: [{ f: (x, y, z) => .56 - y }, { f: (x, y) => y - .9 }].map((q, i) => i ? { f: (x, y) => .92 - y } : { f: (x, y) => y - .55 }), paint: [[K.cream, (x, y) => y - .6]] }));
  const hd = group(sc([ell([0, 0, 0], [.23, .25, .23]), cone([0, -.1, .08], [0, -.23, .17], .14, .06), cone([0, -.02, .2], [0, -.06, .3], .05, .035)], K.ember, { k: .06, res: 80, paint: [[K.cream, ell([0, -.035, .29], [.06, .05, .09]).f], [K.dark, (x, y, z) => Math.max(Math.abs(y + .155 - x * .25 - x * x * 1.5) - .012, Math.abs(x - .01) - .1, .1 - z)]] }), ...both(s => [put(sc([box([0, 0, 0], [.095, .062, .02], .03)], K.dark, { res: 30 }), [s * .1, .055, .225], [0, s * .3, s * -.08]), put(glow(rbox('#fff', [.035, .009, .003], .002), '#8fc3cc'), [s * .1 - .02, .08, .249], [0, s * .3, .5]), horn(flip([[.12, .19, 0], [.2, .4, -.04], [.16, .62, -.14], [.06, .74, -.28]], s), .07), sc([flat3(cone([s * .2, .02, -.02], [s * .44, .1, -.1], .055, .01), .05, .8)], K.ember, { res: 24 })]), rbox(K.dark, [.03, .012, .012], .006, [0, .07, .24]));
  hd.position.set(0, 1.76, .08); hd.rotation.set(.04, -.12, .08); g.add(hd);
  // fireball
  const fb = add3(hR, [0, .24, .03]); g.add(put(flame(.62, .2), add3(fb, [0, .02, 0]), [PI, 0, .12]), glow(sph('#e2603f', .2, fb), '#e2603f'), glow(sph('#f3a13f', .15, add3(fb, [.0, -.015, .07])), '#f3a13f'), glow(sph('#fff1bd', .09, add3(fb, [.0, -.025, .15])), '#fff1bd'), claws(add3(hR, [0, .02, .0]), [0, .13, .05], .11));
  g.add(tail([[0, .82, -.15], [-.1, .6, -.5], [-.3, .85, -.72], [-.28, 1.15, -.62]], .045, K.ember, K.emberD)); return g;
}
export function flyer(o = {}) { // round, bat wings, one eye, swim ring
  const g = group(), w = o.flap ?? .3;
  g.add(sc([ell([0, 0, 0], [.4, .38, .36]), ...both(s => [cone([s * .16, -.3, .02], [s * .19, -.48, .06], .075, .06), ell([s * .19, -.52, .1], [.07, .045, .1])])], K.plum, { k: .08, ks: .02, res: 90, sub: [ell([0, -.15, .33], [.2, .07, .14])], paint: [[K.dark, ell([0, -.15, .33], [.215, .085, .15]).f], [K.plumD, (x, y, z) => Math.max(z + .12, -y - .1)]] }));
  g.add(teeth(5, .15, -.1, .33, .07, false, .04), teeth(4, .11, -.2, .33, .06, true, .03), glow(sph(K.eye, .15, [0, .1, .26]), K.eye), glow(sph(K.dark, [.035, .09, .04], [0, .09, .39]), K.dark), put(sc([ell([0, 0, 0], [.19, .1, .16])], K.plumD, { res: 30, sub: [] }), [0, .21, .27], [.5, 0, 0]));
  for (const s of [1, -1]) { g.add(horn(flip([[.17, .3, 0], [.3, .46, 0], [.32, .64, .04]], s), .07));
    const sh = new THREE.Shape(); sh.moveTo(0, 0); sh.quadraticCurveTo(.25, .42, .62, .5); sh.quadraticCurveTo(1.0, .42, 1.18, .1); sh.quadraticCurveTo(.98, .12, .86, -.12); sh.quadraticCurveTo(.68, .02, .52, -.2); sh.quadraticCurveTo(.34, -.02, .16, -.24); sh.quadraticCurveTo(.06, -.16, 0, -.18);
    const wm = mesh(new THREE.ExtrudeGeometry(sh, { depth: .02, bevelSize: .012, bevelThickness: .012, bevelSegments: 1, curveSegments: 10 }), mat('#a35f80', { side: 2 })), W = group(wm, rope(K.plumD, [[0, 0, .01], [.28, .32, .01], [.62, .5, .01], [.95, .4, .01], [1.18, .1, .01]], .034, 24, 7), ...[[.86, -.12], [.52, -.2]].map(q => rope(K.plumD, [[.62, .48, .02], [(.62 + q[0]) / 2 + .04, .2, .02], [q[0], q[1], .02]], .016, 10, 6)), horn([[.62, .5, .01], [.66, .62, .02], [.74, .68, .03]], .035));
    if (s < 0) W.scale.x = -1; const p = group(W); p.position.set(s * .33, .08, -.12); p.rotation.set(-.1, s * .3, s * w); g.add(p); }
  g.add(put(group(Array.from({ length: 8 }, (_, i) => mesh(new THREE.TorusGeometry(.4, .1, 12, 8, PI / 4), i % 2 ? K.cream : K.coral)).map((m, i) => { m.rotation.z = i * PI / 4; return m; })), [0, -.24, 0], [PI / 2, 0, 0], [1, .95, .85]));
  g.add(tail([[0, -.22, -.3], [.05, -.42, -.6], [.2, -.3, -.8]], .04, K.plum, K.plumD)); return g;
}
export function circle(R = 1.5) { // summoning ring drawn in the sand
  const g = group(), m = new THREE.MeshBasicMaterial({ color: K.coral }), hot = new THREE.MeshBasicMaterial({ color: '#f3a13f' }), add = q => { q.rotation.x = -PI / 2; q.position.y = .02 + g.children.length * .0015; g.add(q); return q; };
  add(new THREE.Mesh(new THREE.RingGeometry(R * .95, R, 80), m)); add(new THREE.Mesh(new THREE.RingGeometry(R * .74, R * .77, 80), hot)); const n = 5, p = Array.from({ length: n }, (_, i) => [Math.cos(i * 2 * PI / n) * R * .75, Math.sin(i * 2 * PI / n) * R * .75]);
  for (let i = 0; i < n; i++) { const a = p[i], b = p[(i + 2) % n], d = Math.hypot(b[0] - a[0], b[1] - a[1]), q = new THREE.Mesh(new THREE.PlaneGeometry(d, R * .03), hot), h = group(q); q.rotation.x = -PI / 2; h.position.set((a[0] + b[0]) / 2, .03, -(a[1] + b[1]) / 2); h.rotation.y = Math.atan2(b[1] - a[1], b[0] - a[0]); g.add(h); }
  for (let i = 0; i < 5; i++) { const a = i * 2 * PI / 5, c = group(cyl(K.cream, .045, .05, .16, [0, .08, 0]), put(flame(.14, .035), [0, .17, 0], [PI, 0, 0])); c.position.set(Math.cos(a) * R * .98, 0, Math.sin(a) * R * .98); g.add(c); } return g;
}
// lay flat drawings on the slope of the beach
const drape = (g, x, z) => { g.position.set(x, h(x, z) + .02, z); g.rotation.z = Math.atan2(h(x + 1, z) - h(x - 1, z), 2); return g; };
export function build(view) {
  const root = group();
  if (view === 'game') { root.add(drape(circle(1.1), -9.8, -2.2), put(stand(brawler({ punch: 1 }), -8.7, 1.5, -.1), null, null, .95), put(stand(thrower(), -4.4, -2.6, -.8), null, null, .95), put(flyer({ flap: .7 }), [-5.0, 1.7, 1.7], [.1, .15, 0], 1), put(gull({ fly: true, stun: true, open: true, flap: .7, legs: 1 }), [-3.9, 1.0, 3.7], [.4, 2.6, -.7], 1.75), burst([-4.35, 1.35, 3.0], .4), put(flame(1.0, .2), [-6.35, 1.35, -1.45], [0, 0, 0]), put(stand(raccoon({ look: [.3, -.2], armL: [.36, .55, .1], armR: [-.36, .55, .1], lean: -.35 }), -7.3, -.9, 1.6, .1), null, null, 1.4), put(stand(ranger({ broom: { a: [-.42, 1.615, .2], d: [.02, -1, .02], tR: .62 } }), -9.8, -2.2, .3), null, null, 1.08), put(stand(raccoon({ look: [0, -.3], armL: [.36, .55, .1], armR: [-.36, .55, .1], lean: -.35 }), -9.3, 3.0, 3.0, .25), null, null, 1.4), burst([-9.3, 1.75, 2.6], .42)); [[-2.9, -.9], [-11.2, .9], [-6.0, -3.4]].forEach(([x, z], i) => root.add(put(stand(turtle({ variant: i, phase: i * 2 }), x, z, SEA), null, null, 1.3))); return { root, cam: GAME(-7) }; }
  if (view === 'levels') { [[1, .55, -3.25], [2, .95, -1.35], [3, 1.4, 1.55]].forEach(([l, k, z]) => root.add(put(stand(brawler({ level: l }), -6, z, LAND), null, null, k))); return { root, cam: { t: [-6, 1.75, -.35], pitch: .1, dist: 14, fov: 17.5 } }; }
  const hero = view === 'hero', yaw = LAND + (TURN[view] ?? 0), y = i => hero ? LAND + [.35, 0, -.35][i] : yaw;
  root.add(stand(flyer({ flap: .3 }), -6.2, hero ? 1.95 : 2.3, y(2), hero ? 1.55 : 1.0), stand(brawler({ punch: 0 }), hero ? -6.4 : -6, 0, y(1)), stand(thrower(), -6, -1.75, y(0)));
  if (hero) root.add(drape(circle(2.5), -6.1, 0), put(stand(turtle({ happy: 1, phase: 1 }), -8.6, .28, LAND - .2), null, null, 1.3), put(stand(turtle({ variant: 1, phase: 2, look: [-.4, -.35] }), -8.0, -1.95, LAND + .7), null, null, 1.3));
  return { root, cam: { t: [-6.2, hero ? 1.45 : 1.3, 0], pitch: hero ? .1 : .1, dist: 14, fov: hero ? 20 : 13 } };
}
