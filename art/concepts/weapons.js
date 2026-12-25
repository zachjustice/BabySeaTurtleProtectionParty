// Hand weapons, from beach junk to a rocket launcher.
import * as THREE from 'three';
import { cone, ell, box, group, put, rbox, cyl, sph, rope, mesh, mat, V } from '../src/sdf.js';
import { ranger, turtle, raccoon, gull } from '../src/characters.js';
import { sc, burst, shots, aimYaw, torus, lathe, flame, glow, stand, LAND, SEA, TURN } from './kit.js';
import { rocket, C } from './mecha.js';
import { GAME } from './stage.js';
const PI = Math.PI, along = (o, a, d) => { o.position.set(...a); o.quaternion.setFromUnitVectors(V(0, 0, 1), V(...d).normalize()); return o; };
// half-closed beach umbrella; +z is the sharp end
function spear() {
  const n = 8, g = group(put(cyl('#efe6cd', .024, .024, 2.3, [0, 0, 0], null, 14), [0, 0, .1], [PI / 2, 0, 0]), put(mesh(new THREE.ConeGeometry(.05, .3, 14), C.steel), [0, 0, 1.38], [PI / 2, 0, 0]), torus(C.coral, .035, .014, [0, 0, 1.2]));
  for (let i = 0; i < n; i++) g.add(put(mesh(new THREE.LatheGeometry([[.026, 0], [.1, .14], [.17, .34], [.21, .56], [.24, .72]].map(p => new THREE.Vector2(...p)), 5, i * 2 * PI / n, 2 * PI / n), mat(i % 2 ? C.cream : C.coral, { side: 2 })), [0, 0, -1.02], [PI / 2, 0, 0]));
  g.add(sph('#efe6cd', .045, [0, 0, -1.06])); return g;
}
function katana() { // handle from the origin back along -z, blade along +z
  const s = new THREE.Shape(); s.moveTo(0, -.055); s.quadraticCurveTo(.6, -.1, 1.22, .1); s.lineTo(1.12, .135); s.quadraticCurveTo(.55, .02, 0, .045);
  const bl = mesh(new THREE.ExtrudeGeometry(s, { depth: .008, bevelSize: .004, bevelThickness: .006, bevelSegments: 1, curveSegments: 16 }), '#eef1ea'); const g = group(put(bl, [.004, 0, .05], [0, -PI / 2, 0]), put(cyl(C.gold, .062, .062, .018, [0, 0, 0]), [0, 0, .03], [PI / 2, 0, 0]), put(cyl('#2f2a33', .021, .021, .36, [0, 0, 0], null, 12), [0, 0, -.16], [PI / 2, 0, 0]), sph(C.gold, .025, [0, 0, -.345]));
  for (let i = 0; i < 6; i++) g.add(torus(C.coral, .021, .006, [0, 0, -.03 - i * .055], [0, .5 * (i % 2 ? 1 : -1), 0], 14)); g.add(rope(C.coral, [[0, -.01, -.35], [.02, -.12, -.37], [-.01, -.24, -.35]], .01, 10, 5)); return g;
}
function launcher() { // tube along +z, hand rail below
  const R = '#5f7350', g = group(sc([cone([0, 0, -.5], [0, 0, .62], .088, .088)], R, { res: 90, sub: [{ f: (x, y, z) => z + .5 }, { f: (x, y, z) => .62 - z }], ks: .01, paint: [[C.cream, (x, y, z) => Math.abs(z - .38) - .025], [C.cream, (x, y, z) => Math.abs(z + .3) - .025]] }), put(lathe('#465a3c', [[.088, 0], [.09, .05], [.15, .2]], [0, 0, 0]), [0, 0, -.45], [-PI / 2, 0, 0]), torus('#465a3c', .088, .02, [0, 0, .62]), put(rocket(1.25), [0, 0, .66]), put(cyl(C.dark, .027, .027, .56, [0, 0, 0], null, 10), [0, -.14, .2], [PI / 2, 0, 0]), rbox(C.dark, [.014, .04, .02], .008, [0, -.1, -.03]), rbox(C.dark, [.014, .04, .02], .008, [0, -.1, .43]), put(rbox(C.dark, [.02, .045, .05], .01), [.1, .1, .34]), torus(C.dark, .022, .007, [.1, .16, .36]));
  return g;
}
export function armed(i, o = {}) {
  if (i === 0) { const a = [-.36, 1.68, -.12], d = [.12, .4, 1], r = ranger({ mouth: 'open', brow: .22, broom: null, pose: { pelvis: [0, .82, -.05], chest: [-.02, 1.2, -.1], yaw: -.5, handL: [.32, 1.5, .42], footL: [.14, 0, .3], footR: [-.14, 0, -.28], toeR: -.6, headRot: [0, .05, 0] } }); return hold(r, { a, d, tR: 0, thumb: 1 }, spear(), a, d, { mouth: 'open', brow: .22, empty: o.empty }); }
  if (i === 1) { const a = [-.04, 1.12, .36], d = [.75, .72, .15]; return hold(null, { a, d: d.map(v => -v), tR: .07, tL: .22, thumb: -1 }, katana(), a, d, { brow: .22, pose: { pelvis: [0, .76, 0], chest: [0, 1.13, .04], yaw: -.25, footL: [.2, 0, .24], footR: [-.2, 0, -.2], toeL: .2, toeR: -.7, headRot: [.04, 0, 0] } }); }
  const a = [-.28, 1.37, .1], d = [.03, .06, 1]; return hold(null, { a: [a[0], a[1] - .14, a[2]], d, tR: .02, tL: .32, thumb: 1 }, launcher(), a, d, { mouth: 'open', brow: .22, pose: { pelvis: [0, .8, -.03], chest: [.02, 1.17, -.05], yaw: -.15, footL: [.16, 0, .22], footR: [-.17, 0, -.24], toeR: -.5, headRot: [0, .05, .06] } });
}
const POSE0 = { mouth: 'open', brow: .22, pose: { pelvis: [0, .82, -.05], chest: [-.02, 1.2, -.1], yaw: -.5, handL: [.32, 1.5, .42], footL: [.14, 0, .3], footR: [-.14, 0, -.28], toeR: -.6, headRot: [0, .05, 0] } };
function hold(_, bar, thing, a, d, o) { const r = ranger({ ...(bar.tL == null ? POSE0 : {}), ...o, broom: bar }); for (const c of [...r.children]) if (c.name === 'broom') r.remove(c); r.add(along(thing, a, d)); if (o.empty) thing.visible = false; return r; }
export function build(view) {
  const root = group(), game = view === 'game', hero = view === 'hero';
  if (game) {
    const hurt = { armL: [.36, .55, .1], armR: [-.36, .55, .1], look: [.3, -.2], lean: -.35 }, A = [-11.8, 1.9, -1.2], B = [-9.0, 1.3, 1.9], ya = aimYaw(A, B), R = [-5.6, 1.9, -2.2], S = [-2.9, 1.9, .8];
    root.add(put(stand(armed(0, { empty: 1 }), A[0], A[2], ya), null, null, 1.08), shots(A, B, 1, () => spear()), put(stand(raccoon(hurt), -8.75, 2.3, ya + PI, .15), null, null, 1.4), burst([-8.9, 1.2, 2.0], .5));
    root.add(put(stand(armed(1), -7.6, .4, .5), null, null, 1.08), put(stand(raccoon(hurt), -6.6, 2.0, -2.6, .2), null, null, 1.4)); { const m = new THREE.Mesh(new THREE.RingGeometry(1.25, 2.0, 40, 1, -2.3, 2.3), new THREE.MeshBasicMaterial({ color: '#fffaf0', transparent: true, opacity: .8, side: 2, depthWrite: false })); m.rotation.x = -PI / 2; m.position.set(-7.6, 1.3, .4); root.add(m); }
    const f = group(rocket(1.25), put(flame(.6, .1), [0, 0, -.25], [PI / 2, 0, 0])); root.add(put(stand(armed(2), R[0], R[2], aimYaw(R, S)), null, null, 1.08), shots(R, S, 1, () => f), shots(R, S, 22, (i, t) => { const q = sph('#f7efdc', .03 + .22 * (.4 - t)); q.visible = t < .36 && t > .24; return q; }), put(gull({ fly: true, open: true, flap: .5 }), [S[0] + .25, 1.8, S[2] + .5], [0, -2.4, .2], 1.75));
    [[-9.0, -2.4], [-4.0, 1.8]].forEach(([x, z], i) => root.add(put(stand(turtle({ variant: i, phase: i * 2 }), x, z, SEA), null, null, 1.3))); return { root, cam: GAME(-7) };
  }
  [0, 1, 2].forEach(i => root.add(put(stand(armed(i), -6 - (hero && i === 1 ? .3 : 0), (i - 1) * (hero ? 1.75 : 2), (hero ? [LAND - 1.0, LAND + .1, LAND + .85][i] : LAND + TURN[view])), null, null, 1.08)));
  return { root, cam: { t: [-6, 1.35, hero ? -.05 : 0], pitch: hero ? .05 : .08, dist: 14, fov: hero ? 17 : 12.5 } };
}
