// Ranger mecha: her own uniform, scaled up. Boots, socks, shorts, shirt, star, and a giant hat for a roof.
import * as THREE from 'three';
import { cone, ell, box, group, put, rbox, cyl, sph, rope, stick, mesh, mat, V } from '../src/sdf.js';
import { ranger, turtle, raccoon } from '../src/characters.js';
import { sc, burst, torus, lathe, flame, glow, stand, LAND, SEA, TURN } from './kit.js';
import { GAME } from './stage.js';
export const C = { shirt: '#b9b7a2', shirtD: '#9a9985', green: '#3f6b4c', greenD: '#325740', boot: '#7a4d33', bootD: '#5d3a28', cream: '#f5ecd6', coral: '#de6b55', gold: '#ecc05a', hat: '#c39a5f', band: '#7a4d33', steel: '#59676b', dark: '#343f44' };
const PI = Math.PI, ss = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
export function star(r, d, color = C.gold) { const s = new THREE.Shape(); for (let i = 0; i < 10; i++) { const q = i % 2 ? r * .5 : r, a = PI / 2 + i * PI / 5; s[i ? 'lineTo' : 'moveTo'](Math.cos(a) * q, Math.sin(a) * q); } return mesh(new THREE.ExtrudeGeometry(s, { depth: d, bevelSize: d * .4, bevelThickness: d * .4, bevelSegments: 2 }), color); }
function hat() { // same four-pinch campaign hat, one and a half metres wide
  const crown = [cone([0, .05, 0], [0, .22, 0], .52, .47), ell([0, .46, 0], [.37, .22, .37])];
  return group(sc(crown, C.hat, { k: .2, res: 90, sub: [{ f: (x, y) => .0 - y + -.02 }].map(() => ({ f: (x, y) => y - .0 })), mod: (d, x, y, z) => { const a = Math.atan2(z, x), q = Math.hypot(x, z); return d + .14 * ((1 - Math.cos(4 * a)) / 2) ** 1.3 * ss(.22, .56, y) * ss(.04, .22, q) - .02 * ss(.165, .15, y); }, paint: [[C.band, (x, y) => y - .16]] }), lathe(C.hat, [[.3, .0], [.6, -.012], [.85, -.05], [.98, -.035], [1.01, .005], [.99, .04], [.85, .02], [.6, .05], [.45, .075]], null, null, 60));
}
function leg(s, o) { // o: hip pitch, knee, foot pitch
  const shin = group(
    sc([cone([0, -.08, 0], [0, -.62, .02], .2, .25)], C.steel, { res: 40 }),
    put(sc([box([0, 0, 0], [.27, .1, .27], .09)], C.cream, { res: 40, mod: (d, x, y) => d + .012 * Math.max(0, Math.cos(y * 70)) }), [0, -.4, .02]),
    sc([box([0, -.72, .02], [.31, .24, .32], .13), ell([0, -.9, .3], [.33, .26, .42]), ell([0, -.92, -.08], [.31, .24, .34])], C.boot, { k: .16, ks: .03, res: 84, sub: [{ f: (x, y) => y + 1.1 }], paint: [[C.bootD, (x, y) => y + 1.0], [C.bootD, (x, y) => -.55 - y]], mod: (d, x, y) => d - .03 * ss(-.97, -1.0, y) - .018 * ss(-.58, -.55, y) }),
    ...[-.66, -.75, -.84].map((y, i) => put(rope(C.gold, [[-.12, 0, 0], [0, .012, .03], [.12, 0, 0]], .022, 6, 6), [0, y, .345 + i * .05 + (i > 1 ? .06 : 0)])),
    sph(C.steel, .2, [0, 0, 0]), put(cyl(C.gold, .1, .1, .46, [0, 0, 0]), null, [0, 0, PI / 2]));
  shin.position.set(0, -.56, .04); shin.rotation.x = o.knee;
  const g = group(sph(C.steel, .2, [0, 0, 0]), sc([cone([0, -.04, 0], [0, -.4, .02], .3, .31)], C.green, { res: 50, ks: .02, sub: [{ f: (x, y) => y + .46 }], mod: (d, x, y) => d - .02 * ss(-.33, -.36, y), paint: [[C.greenD, (x, y) => y + .345]] }), shin); g.position.set(s * .43, 1.62, 0); g.rotation.set(o.hip, 0, s * .07); return g;
}
const burst2 = p => put(group(...[0, 1, 2].map(i => put(glow(box3(.5, .05), '#fff1bd'), null, [0, 0, i * PI / 3]))), p), box3 = (a, b) => rbox('#fff', [a / 2, b / 2, .01], .008);
function gatling(spin = 0, fire = 0) { // points +z
  const b = group(); for (let i = 0; i < 6; i++) { const a = i * PI / 3 + spin; b.add(put(cyl(C.dark, .045, .045, .9, [0, 0, 0], null, 14), [Math.cos(a) * .12, Math.sin(a) * .12, .62], [PI / 2, 0, 0]), put(cyl(C.gold, .056, .056, .07, [0, 0, 0], null, 14), [Math.cos(a) * .12, Math.sin(a) * .12, 1.06], [PI / 2, 0, 0])); }
  if (fire) { b.add(put(flame(.75, .2), [0, 0, 1.1], [-PI / 2, 0, 0]), burst2([0, 0, 1.22])); for (let i = 0; i < 8; i++) b.add(glow(sph(C.gold, [.028, .028, .17], [.05 * Math.sin(i * 2.4), .05 * Math.cos(i * 2.4), 2.1 + i * .62]), '#ffd75e')); }
  for (let i = 0; i < 6; i++) { const a = i * PI / 3 + spin; b.add(put(cyl('#1d2325', .036, .036, .01, [0, 0, 0], null, 12), [Math.cos(a) * .12, Math.sin(a) * .12, 1.1], [PI / 2, 0, 0])); }
  return group(b, put(cyl(C.coral, .2, .2, .1, [0, 0, 0]), [0, 0, .84], [PI / 2, 0, 0]), put(sc([box([0, 0, 0], [.27, .27, .26], .1)], C.green, { res: 40, paint: [[C.cream, (x, y, z) => Math.abs(z - .1) - .04]] }), [0, 0, .06]), put(cyl(C.gold, .19, .19, .3, [0, 0, 0]), [.0, -.3, .02], [0, 0, PI / 2]), put(cyl(C.dark, .06, .06, .34, [0, 0, 0]), [0, -.3, .02], [0, 0, PI / 2]));
}
function bigBroom() { // push broom fist, handle along -y
  return group(put(cyl('#c08f58', .06, .06, 1.0, [0, -.3, 0])), put(sc([box([0, 0, 0], [.62, .11, .17], .06)], C.coral, { res: 60 }), [0, -.82, 0]), put(sc([box([0, 0, 0], [.6, .24, .15], .05)], '#e2bd6d', { res: 90, mod: (d, x, y) => d + .014 * (.5 + .5 * Math.cos(x * 75)) * ss(.2, -.1, y), paint: [['#f5e6bd', (x, y) => .14 - y]] }), [0, -1.13, 0], null, [1, 1, 1]));
}
function arm(s, shoulder, elbow, tool) {
  const fore = group(sph(C.steel, .17), sc([cone([0, -.12, 0], [0, -.55, 0], .17, .235)], C.steel, { res: 40, paint: [[C.cream, (x, y) => Math.abs(y + .42) - .05]] }), tool); fore.position.set(0, -.62, 0); fore.rotation.set(...elbow);
  const g = group(sph(C.steel, .2), sc([ell([0, .02, 0], [.34, .33, .34]), cone([0, -.05, 0], [0, -.34, 0], .32, .31)], C.shirt, { res: 50, ks: .02, sub: [{ f: (x, y) => y + .36 }], mod: (d, x, y) => d - .02 * ss(-.23, -.26, y), paint: [[C.shirtD, (x, y) => y + .245]] }), sc([cone([0, -.3, 0], [0, -.6, 0], .12, .12)], C.steel, { res: 24 }), fore); g.position.set(s * .93, 2.6, 0); g.rotation.set(...shoulder); return g;
}
function pod(s, launched) { // four beach-umbrella rockets
  const g = group(sc([box([0, 0, 0], [.29, .27, .3], .07)], C.green, { res: 56, ks: .01, sub: [[-1, -1], [1, -1], [-1, 1], [1, 1]].map(([x, y]) => cone([x * .13, y * .12, .1], [x * .13, y * .12, .5], .1, .1)), paint: [[C.greenD, (x, y, z) => .2 - z]] }));
  [[-1, -1], [1, -1], [-1, 1], [1, 1]].forEach(([x, y], i) => { if (!launched.includes(i)) g.add(put(rocket(), [x * .13, y * .12, .2])); }); g.position.set(s * .86, 3.2, -.3); g.rotation.set(-.12, 0, 0); return g;
}
export function rocket(k = 1) { // points +z
  const n = 8, g = group(put(cyl(C.cream, .07, .07, .34, [0, 0, 0]), [0, 0, -.06], [PI / 2, 0, 0])); for (let i = 0; i < n; i++) g.add(put(mesh(new THREE.LatheGeometry([[.005, .3], [.045, .22], [.085, .1], [.092, .04], [.072, .03]].map(p => new THREE.Vector2(...p)), 4, i * 2 * PI / n, 2 * PI / n), mat(i % 2 ? C.cream : C.coral, { side: 2 })), [0, 0, .08], [PI / 2, 0, 0])); g.scale.setScalar(k); return g;
}
export function mecha(o = {}) {
  const { fly = 0, spin = 0, launched = [] } = o, g = group();
  // hips
  g.add(sc([ell([0, 1.72, 0], [.62, .3, .42]), box([0, 1.86, 0], [.6, .16, .42], .1)], C.green, { k: .12, res: 70 }), put(sc([box([0, 0, 0], [.66, .085, .48], .07)], C.boot, { res: 60 }), [0, 2.0, 0]), put(rbox(C.gold, [.17, .13, .04], .03), [0, 2.0, .48]), put(rbox(C.boot, [.1, .065, .03], .02), [0, 2.0, .51]));
  // shirt: an open cockpit
  g.add(sc([box([0, 2.45, -.02], [.78, .46, .54], .26), box([0, 2.62, -.42], [.6, .42, .16], .12)], C.shirt, { k: .15, ks: .05, res: 120, sub: [ell([0, 3.02, .2], [.56, .62, .52]), box([0, 2.95, .55], [.42, .34, .4], .12)], pad: .02,
    paint: [[C.shirtD, (x, y, z) => Math.max(ell([0, 3.02, .2], [.585, .645, .545]).f(x, y, z), 0 - 1)], [C.dark, (x, y, z) => ell([0, 3.0, .2], [.545, .6, .5]).f(x, y, z)], [C.shirtD, (x, y, z) => Math.max(Math.abs(Math.abs(x) - .47) - .17, Math.abs(y - 2.36) - .16, .1 - z)], [C.shirt, (x, y, z) => Math.max(Math.abs(Math.abs(x) - .47) - .145, Math.abs(y - 2.3) - .075, .1 - z)]] }));
  g.add(put(star(.13, .025), [.47, 2.46, .52]), sph(C.cream, [.03, .03, .015], [-.47, 2.42, .515]));
  // coral neckerchief as a collar around the cockpit
  g.add(rope(C.coral, [[-.6, 2.86, -.12], [-.52, 2.74, .32], [-.26, 2.62, .52], [0, 2.56, .57], [.26, 2.62, .52], [.52, 2.74, .32], [.6, 2.86, -.12]], .075, 40, 10), sc([cone([0, 2.56, .58], [-.14, 2.3, .6], .08, .1), cone([0, 2.56, .58], [.15, 2.28, .6], .08, .1), ell([0, 2.56, .6], [.09, .08, .07])], C.coral, { k: .03, res: 40 }));
  // roll cage and hat roof
  for (const s of [1, -1]) g.add(rope(C.steel, [[s * .62, 2.8, -.38], [s * .62, 3.3, -.36], [s * .5, 3.93, -.2]], .042, 14, 8), rope(C.steel, [[s * .6, 2.82, .1], [s * .62, 3.3, .14], [s * .52, 4.02, .12]], .035, 14, 8));
  g.add(put(hat(), [0, 3.86, -.34], [-.3, 0, 0], .92));
  { const P = Array.from({ length: 7 }, (_, i) => [0, 1].map(k => ell([.0 + (k ? .055 : -.055), 3.5 - i * .135 - k * .067, -.98 + .02 * Math.sin(i)], [.1 - i * .004, .085, .09], [0, 0, k ? .6 : -.6]))).flat(); g.add(sc([...P, cone([0, 3.72, -.7], [0, 3.52, -.96], .09, .09)], '#3c3230', { k: .02, res: 80 }), put(sph(C.coral, [.09, .06, .09]), [0, 2.53, -.98]), sc([cone([0, 2.5, -.98], [0, 2.3, -.97], .08, .02)], '#3c3230', { res: 20 })); }
  // pilot
  const p = ranger({ mouth: 'open', brow: .22, broom: { a: [-.34, 1.3, .37], d: [1, 0, 0], tR: .08, tL: .6, thumb: 1 }, pose: { headRot: [.02, 0, 0] } }); for (const c of [...p.children]) if (c.name === 'broom') p.remove(c); p.add(stick(C.dark, [-.4, 1.3, .37], [.4, 1.3, .37], .02), sph(C.coral, .036, [-.4, 1.3, .37]), sph(C.coral, .036, [.4, 1.3, .37]), stick(C.dark, [0, 1.3, .37], [0, 1.0, .42], .026)); p.position.set(0, 1.55, .02); p.scale.setScalar(1.08); g.add(p);
  // jet pack
  for (const s of [1, -1]) { g.add(put(sc([cone([0, .3, 0], [0, -.2, 0], .19, .22)], C.coral, { res: 50, paint: [[C.cream, (x, y) => Math.abs(y - .1) - .07]] }), [s * .34, 2.55, -.76]), put(lathe(C.dark, [[.13, 0], [.15, -.08], [.22, -.24]], [0, 0, 0]), [s * .34, 2.2, -.76])); if (fly) g.add(put(flame(1.9, .27), [s * .4, 2.0, -.78], [.25, 0, s * .42])); }
  g.add(pod(1, launched), pod(-1, []));
  g.add(leg(1, fly ? { hip: .3, knee: .5 } : { hip: -.12, knee: .16 }), leg(-1, fly ? { hip: -.45, knee: .85 } : { hip: .06, knee: .02 }));
  g.add(arm(1, [-.15, 0, .28], [-1.35, 0, 0], put(gatling(spin, o.fire), [0, -.62, 0], [PI / 2, 0, 0])), arm(-1, fly ? [-.55, 0, -1.25] : [.25, 0, -.35], fly ? [-.5, 0, -.5] : [-.35, 0, 0], put(bigBroom(), [0, -.6, 0])));
  return g;
}
export function build(view) {
  const root = group(), hero = view === 'hero', game = view === 'game', m = mecha({ fly: hero || game, fire: hero || game, launched: hero || game ? [0, 3] : [] });
  if (hero) { m.position.set(-6, 1.0, 0); m.rotation.set(0, LAND + .5, 0); m.rotateX(.1); root.add(m);
    [[.95, 4.15, 1.3], [.7, 3.6, 2.5]].forEach(([x, y, z]) => { const r = group(rocket(1.3), put(flame(.6, .1), [0, 0, -.25], [PI / 2, 0, 0])); m.add(put(r, [x, y, z], [-.1, .05, 0])); });
    root.add(put(stand(turtle({ happy: 1, phase: 1 }), -8.6, -1.5, LAND + .5), null, null, 1.3), put(stand(turtle({ variant: 1, phase: 3, look: [.3, -.3] }), -8.9, 1.7, LAND - .3), null, null, 1.3)); }
  else if (game) { root.add(put(stand(m, -8.6, -.6, .55, 1.1), null, null, .8)); m.rotation.x = -.06; [[.95, 3.5, 1.7], [.72, 3.0, 2.9]].forEach(([x, y, z]) => m.add(put(group(rocket(1.3), put(flame(.6, .1), [0, 0, -.25], [PI / 2, 0, 0])), [x, y, z], [.3, .05, 0]))); const e = ranger({ broom: { a: [-.42, 1.615, .2], d: [.02, -1, .02], tR: .62 } }); root.add(put(stand(e, -11.6, .9, .5), null, null, 1.08), put(stand(raccoon({ armL: [.36, .55, .1], armR: [-.36, .55, .1], look: [.3, -.2], lean: -.35 }), -6.05, 2.5, -2.4, .25), null, null, 1.4), burst([-6.2, 1.0, 2.2], .36)); [[-3.7, -.6], [-9.8, 2.6], [-11.4, -2.2]].forEach(([x, z], i) => root.add(put(stand(turtle({ variant: i, phase: i * 2 }), x, z, SEA), null, null, 1.3))); }
  else root.add(stand(m, -6, 0, LAND + TURN[view]));
  return { root, cam: game ? GAME(-7) : hero ? { t: [-6, 2.6, -.22], pitch: -.03, dist: 14, fov: 29, st: [-6, 1, 0] } : { t: [-6, 2.3, 0], pitch: .1, dist: 14, fov: 23 } };
}
