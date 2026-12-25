// Turtle turrets, three levels: paint gun, pellet gun, laser.
import * as THREE from 'three';
import { cone, ell, box, group, put, rbox, cyl, sph, rope, mesh, mat, V, rng } from '../src/sdf.js';
import { turtle, ranger, raccoon, gull } from '../src/characters.js';
import { sc, burst, shots, aimYaw, torus, lathe, glow, stand, LAND, SEA, TURN } from './kit.js';
import { GAME } from './stage.js';
import { h } from '../src/world.js';
const PI = Math.PI, X = [PI / 2, 0, 0], K = { wood: '#b98a57', cream: '#f5ecd6', coral: '#de6b55', paint: '#8d5fb0', gold: '#ecc05a', brass: '#c99a45', steel: '#6a797d', dark: '#343f44', teal: '#5d97a5', mint: '#7fe3d0' };
// harness and swivel ring that every turret shares
const mount = c => group(torus(c, .1, .02, [0, .215, .02], X), put(cyl(K.dark, .075, .09, .05, [0, .225, .02])), ...[1, -1].map(s => rope(K.coral, [[s * .09, .215, .02], [s * .19, .165, .03], [s * .222, .088, .035]], .016, 10, 6)), rope(K.coral, [[0, .22, -.07], [0, .165, -.2], [0, .1, -.262]], .016, 10, 6));
const jar = () => glow(rbox('#fff', [.088, .098, .095], .035), '#eef6f2', { transparent: true, opacity: .42, depthWrite: false });
function paintGun() {
  const g = group(mount(K.cream), put(cyl(K.dark, .03, .035, .08, [0, .275, .02])));
  g.add(sc([box([0, .335, .0], [.052, .05, .13], .03)], K.teal, { res: 40, paint: [[K.cream, (x, y, z) => Math.abs(z - .06) - .014]] }), put(cyl(K.cream, .03, .03, .2, [0, 0, 0]), [0, .34, .21], X), put(cyl(K.coral, .046, .034, .07, [0, 0, 0]), [0, .34, .3], X), put(cyl(K.paint, .03, .03, .012, [0, 0, 0]), [0, .34, .333], X));
  // paint jar, half full, with a drip
  g.add(sc([box([0, .475, -.03], [.078, .062, .085], .03)], K.paint, { res: 40 }), put(jar(), [0, .5, -.03]), put(cyl(K.coral, .098, .098, .035, [0, 0, 0]), [0, .605, -.03]), put(cyl(K.coral, .03, .03, .03, [0, 0, 0]), [0, .635, -.03]), put(cyl(K.dark, .04, .055, .05, [0, .39, -.03])), sph(K.paint, [.014, .026, .014], [0, .3, .335]));
  return g;
}
function pelletGun() {
  const g = group(mount(K.gold), put(cyl(K.dark, .035, .045, .08, [0, .275, .02])));
  g.add(sc([box([0, .35, -.02], [.07, .066, .12], .03)], K.wood, { res: 44, paint: [[K.brass, (x, y, z) => .05 - z], [K.dark, (x, y, z) => Math.abs(z - .05) - .008]] }));
  for (let i = 0; i < 5; i++) { const a = i * PI * .4 + .3; g.add(put(cyl(K.dark, .0175, .0175, .27, [0, 0, 0], null, 12), [Math.cos(a) * .038, .35 + Math.sin(a) * .038, .22], X)); } g.add(put(cyl(K.brass, .066, .066, .03, [0, 0, 0]), [0, .35, .3], X), put(cyl(K.brass, .066, .066, .03, [0, 0, 0]), [0, .35, .16], X));
  // drum of pellets and crank
  g.add(put(cyl(K.coral, .1, .1, .085, [0, 0, 0]), [0, .475, -.02], [0, 0, PI / 2]), ...[1, -1].map(s => put(cyl(K.cream, .06, .06, .012, [0, 0, 0]), [s * .046, .475, -.02], [0, 0, PI / 2])), rope(K.brass, [[-.07, .35, -.06], [-.125, .35, -.06], [-.125, .29, -.06], [-.17, .29, -.06]], .012, 14, 6), sph(K.coral, .025, [-.175, .29, -.06]));
  return g;
}
function laser(fire) {
  const g = group(mount(K.mint), put(cyl(K.dark, .04, .05, .08, [0, .275, .02])));
  g.add(sc([ell([0, .37, -.03], [.095, .085, .16]), cone([0, .37, .08], [0, .37, .2], .055, .035)], K.cream, { k: .04, res: 60, paint: [[K.coral, (x, y, z) => Math.abs(z + .06) - .02], [K.dark, (x, y, z) => .165 - z]] }));
  for (const [z, r] of [[.21, .075], [.265, .06], [.32, .045]]) g.add(glow(torus(K.mint, r, .012, [0, .37, z]), K.mint)); g.add(put(cyl(K.dark, .014, .014, .2, [0, 0, 0]), [0, .37, .26], X), glow(sph(K.mint, .034, [0, .37, .375]), '#d9fff6'));
  for (const s of [1, -1]) g.add(put(sc([box([0, 0, 0], [.008, .05, .075], .008)], K.coral, { res: 24 }), [s * .1, .43, -.1], [-.5, 0, -s * .7])); g.add(rope(K.dark, [[0, .44, -.08], [0, .53, -.12]], .008, 6, 5), glow(sph(K.mint, .02, [0, .54, -.125]), '#d9fff6'));
  if (fire) g.add(put(glow(cyl(K.mint, .02, .03, fire, [0, 0, 0]), '#eafffa'), [0, .37, .38 + fire / 2], X), put(glow(cyl(K.mint, .05, .07, fire, [0, 0, 0]), K.mint, { transparent: true, opacity: .45, depthWrite: false }), [0, .37, .38 + fire / 2], X));
  return g;
}
const LIFT = .055, BIG = 1.25;
const GUN = [paintGun, pelletGun, laser];
export function gunTurtle(i, o = {}) { // gun aims: yaw, pitch
  const t = turtle({ variant: [0, 1, 2][i], phase: o.phase ?? 1.2, face: o.face || ['open', 'happy', 'open'][i], look: o.look || [0, 0] }), g = GUN[i](o.fire), mt = g.children[0], p = group(g); g.remove(mt); t.add(mt); g.position.set(0, -.22, 0); p.position.y = .22 + LIFT; p.scale.setScalar(BIG); p.rotation.set(o.pitch || 0, 0, 0); t.userData.bones.body.updateMatrixWorld(true); const q = group(p); q.rotation.y = o.yaw || 0; t.add(q); return t;
}
const splat = (x, y, z, s, c) => { const r = rng(s), g = group(); for (let i = 0; i < 7; i++) { const a = r() * 6.28, d = r() * .16; g.add(sph(c, [.05 + r() * .07, .012, .05 + r() * .06], [x + Math.cos(a) * d, y, z + Math.sin(a) * d])); } return g; };
// every level firing at something
function play(root) {
  const hurt = { armL: [.36, .55, .1], armR: [-.36, .55, .1], look: [.3, -.2], lean: -.35 }, T = [[-10.6, -.6], [-7.4, .6], [-5.2, -1.6]], at = [[-10.0, 1.0, 2.0], [-6.0, 2.3, 3.0], [-7.6, .75, -2.9]];
  T.forEach(([x, z], i) => { const p = [x, h(x, z) + .6, z], b = at[i], yaw = aimYaw(p, b), d = Math.hypot(b[0] - x, b[2] - z), m = [x + Math.sin(yaw) * .6, p[1], z + Math.cos(yaw) * .6]; root.add(put(stand(gunTurtle(i, { phase: i * 2, yaw: yaw - SEA, pitch: -Math.atan2(b[1] - p[1], d) }), x, z, SEA), null, null, 1.3));
    if (i === 0) root.add(shots(m, b, 3, k => sph(K.paint, [.1, .1, .16 + k * .02]), .35), splat(-9.5, h(-9.5, 2.5) + .02, 2.5, 3, K.paint), splat(-10.6, h(-10.6, 2.2) + .02, 2.2, 5, K.paint));
    if (i === 1) root.add(shots(m, b, 7, k => { const q = group(sph(K.dark, [.045, .045, .06])); q.children[0].position.set(.09 * Math.sin(k * 2.4), .09 * Math.cos(k * 2.4), 0); return q; }), burst(b, .4));
    if (i === 2) { const L = Math.hypot(b[0] - m[0], b[1] - m[1], b[2] - m[2]); root.add(shots(m, [m[0] + (b[0] - m[0]), b[1], b[2]], 1, () => group(put(glow(cyl(K.mint, .035, .035, L, [0, 0, 0]), '#eafffa'), [0, 0, -L * .05], X), put(glow(cyl(K.mint, .09, .09, L, [0, 0, 0]), K.mint, { transparent: true, opacity: .5, depthWrite: false }), [0, 0, -L * .05], X))), burst(b, .5, K.mint)); } });
  const r = raccoon(hurt); root.add(put(stand(r, -9.9, 2.25, 3.0, .1), null, null, 1.4), put(sph(K.paint, [.19, .17, .1]), [-9.95, 1.05, 1.98]), put(sph(K.paint, [.1, .12, .08]), [-9.72, .75, 2.05]), put(gull({ fly: true, stun: true, open: true, flap: .8, legs: 1 }), [-5.7, 2.1, 3.3], [.5, 2.4, .9], 1.75), put(stand(raccoon(hurt), -7.9, -3.1, 1.4, .1), null, null, 1.4), put(stand(ranger({ broom: { a: [-.42, 1.615, .2], d: [.02, -1, .02], tR: .62 } }), -12.2, -1.8, SEA), null, null, 1.08));
  return { root, cam: GAME(-7.8) };
}
export function build(view) {
  const root = group();
  if (view === 'game') return play(root);
  const yaw = LAND + (TURN[view] ?? 0), dz = view === 'side' ? 1.3 : 1.25;
  [0, 1, 2].forEach(i => { const z = (i - 1) * dz; root.add(put(stand(gunTurtle(i, { yaw: view === 'hero' ? [-.1, .1, .15][i] : 0, pitch: view === 'hero' ? -.12 : 0 }), -6 + (view === 'hero' ? [.1, -.35, .1][i] : 0), z, view === 'hero' ? yaw + [-.3, .0, .35][i] : yaw), null, null, 1.3)); });
  if (view === 'hero') { root.add(splat(-7.0, .24, -1.35, 3, K.paint), splat(-7.05, .24, -.72, 6, K.paint));  }
  return { root, cam: { t: [-6.2, .66, .03], pitch: view === 'hero' ? .16 : .2, dist: 8.6, fov: view === 'hero' ? 17.5 : 11.5, shadow: 4 } };
}
