// Cartoon beach and characters that the realistic prototypes are placed into (see ../realistic/kit.py).
import { group, put } from '../src/sdf.js';
import { ranger, turtle, raccoon } from '../src/characters.js';
import { stand, LAND, SEA } from './kit.js';
export function build(view) {
  const root = group(), T = (x, z, yaw, o) => root.add(put(stand(turtle(o), x, z, yaw, .02), null, null, 1.3));
  if (view === 'god') {
    root.add(put(stand(ranger({ mouth: 'open', brow: .22, broom: { a: [-.36, 2.0, .1], d: [.02, -1, .05], tR: .55 }, pose: { handL: [.42, 1.95, .15], headRot: [-.3, 0, 0], footL: [.17, 0, 0], footR: [-.17, 0, 0] } }), -7, -2.6, SEA - .3), null, null, 1.08));
    T(-5.9, -.9, SEA, { happy: 1, phase: 1 }); T(-5, 1.1, SEA + .1, { variant: 1, phase: 3 }); T(-6.6, 2.7, SEA - .1, { variant: 2, phase: 5 });
    return { root, cam: { t: [3, 3.6, 0], pitch: .05, dist: 24, fov: 27, shadow: 10, st: [-6, 0, 0] } };
  }
  T(-9.3, -1.9, LAND + .5, { happy: 1, phase: 1 }); T(-9.0, 1.5, LAND - .3, { variant: 1, phase: 3, look: [.3, -.3] }); T(-8.0, 2.9, LAND - .5, { variant: 2, phase: 5, face: 'wow' });
  root.add(put(stand(raccoon({ look: [.2, -.35], armL: [.3, .62, .12], armR: [-.3, .62, .12] }), -7.6, -3.1, 1.0), null, null, 1.4));
  return { root, cam: { t: [-6, 2.55, 0], pitch: .02, dist: 15, fov: 26, st: [-6, 1, 0] } };
}
