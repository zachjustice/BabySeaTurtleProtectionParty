// The showpiece effects of single weapons: glowing copies and slash marks for the ninja sword, fangs for the Buster Sword.
// Everything is made once and reused.
import * as THREE from '../lib/three.module.min.js';
import { TOON } from './paint.js';
import { drape } from './effects.js';
const S = Math.sin, K = Math.cos, PI = Math.PI, clamp = (v, a, b) => Math.min(b, Math.max(a, v)), ease = x => { x = clamp(x, 0, 1); return x * x * (3 - 2 * x); };
const GHOSTS = 4, FADE = .38, FANGS = 28, RISE = .09, HOLD = .34, SINK = .26, SLASHES = 16;
// Where fangs come up on a circle: { i, x, z }. None near a point in `avoid`: { x, z, near }, NEAR metres if it has no `near`.
const NEAR = .6;
const clear = (x, z, avoid) => avoid.every(p => Math.hypot(p.x - x, p.z - z) >= (p.near ?? NEAR));
// A turtle's head and flippers reach .62 from its middle, and a fang leans .31. The rest is how far it walks while a fang sinks. A dash or a blast is about four times as fast.
export const turtleRoom = t => ({ x: t.x, z: t.z, near: t.jetT > 0 || t.sprintT > 0 ? 1.3 : 1.05 });
export function fangSpots(x, z, r, n, avoid = []) { return Array.from({ length: n }, (_, i) => { const a = i / n * PI * 2, q = r * (i % 2 ? 1 : .93); return { i, a, x: x + S(a) * q, z: z + K(a) * q, low: 0 }; }).filter(f => clear(f.x, f.z, avoid)); }
export function createSignature({ scene, cam, ground, ranger, broom }) {
  const O = new THREE.Object3D(), V = new THREE.Vector3();
  // copies: the ranger's shape at one moment, in one colour
  let ghosts = null, next = 0; const parts = () => ranger.meshes.filter(m => { if (!m.visible) return false; for (let q = m; q; q = q.parent) if (q === broom) return false; return true; });
  const make = () => { const n = ranger.meshes.reduce((a, m) => a + m.geometry.attributes.position.count, 0), k = ranger.meshes.reduce((a, m) => a + (m.geometry.index?.count || 0), 0); return Array.from({ length: GHOSTS }, () => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 3), 3)); g.setIndex(new THREE.BufferAttribute(new Uint32Array(k), 1)); const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ color: '#19c8ee', transparent: true })); m.frustumCulled = false; m.visible = false; m.renderOrder = 4; m.t = 0; scene.add(m); return m; }); };
  function ghost(x, z, color = '#19c8ee') {
    ghosts ??= make(); const m = ghosts[next = (next + 1) % GHOSTS], P = m.geometry.attributes.position, I = m.geometry.index; let v = 0, i = 0;
    for (const q of parts()) { const c = q.geometry.attributes.position.count, x = q.geometry.index; if (!x) continue; q.updateWorldMatrix(true, false); for (let k = 0; k < c; k++) { q.getVertexPosition(k, V).applyMatrix4(q.matrixWorld); P.setXYZ(v + k, V.x, V.y, V.z); } for (let k = 0; k < x.count; k++) I.array[i++] = x.array[k] + v; v += c; }
    m.geometry.setDrawRange(0, i); P.needsUpdate = I.needsUpdate = true; m.material.color.set(color); m.t = FADE; m.x = x; m.z = z; m.visible = false; // step() shows it once she has left it
  }
  // slash marks: long thin diamonds that face the camera
  const thin = new THREE.BufferGeometry(); thin.setAttribute('position', new THREE.Float32BufferAttribute([-1, 0, 0, 0, -.05, 0, 1, 0, 0, 0, .05, 0], 3)); thin.setIndex([0, 1, 2, 0, 2, 3]);
  const slashM = new THREE.InstancedMesh(thin, new THREE.MeshBasicMaterial({ depthTest: false, side: THREE.DoubleSide }), SLASHES), slashes = Array.from({ length: SLASHES }, () => ({ t: 0, x: 0, y: 0, z: 0, a: 0, l: 1, c: 0 })); let si = 0, lastCut = 9, second = null; const TINT = [new THREE.Color('#0fb4dc'), new THREE.Color('#e8412c')]; slashM.setColorAt(0, TINT[0]);
  // fangs: a jaw that bites up through the sand. Bone on a dark root
  const cone = new THREE.ConeGeometry(.2, 1, 6, 4).translate(0, .5, 0).toNonIndexed(); { const P = cone.attributes.position, C = new Uint8Array(P.count * 4); for (let i = 0; i < P.count; i++) { const y = P.getY(i), bone = P.getY(i - i % 3) + P.getY(i - i % 3 + 1) + P.getY(i - i % 3 + 2) > .9; C.set(bone ? [240, 228, 200, 255] : [74, 22, 24, 255], i * 4); P.setX(i, P.getX(i) + .28 * y * y); } cone.setAttribute('color', new THREE.BufferAttribute(C, 4, true)); cone.computeVertexNormals(); }
  const fangM = new THREE.InstancedMesh(cone, TOON, FANGS); fangM.layers.set(1); let bite = { t: 9, r: 1, spots: [] };
  // glowing cracks under the fangs: crooked spikes, a hot one inside a dark one
  // Solid, so overlaps don't show. They go by getting thinner. mid: the middle of a crack, off: from there to its edge
  const jag = w => { const mid = [], off = [], n = 11, cut = 3; for (let i = 0; i < n; i++) { const a = i / n * PI * 2 + S(i * 5.1) * .16, L = .7 + .3 * Math.abs(S(i * 2.3)), at = (r, side) => { const b = a + S(r * 9 + i) * .11, q = side * w * (1 - r / L); return [S(b) * r, K(b) * r, K(a) * q, -S(a) * q]; }; let r0 = 0; for (const r1 of [L * .35, L * .7, L]) { const part = (u, side) => { const A = at(r0, side), B = at(r1, side), v = A.map((e, k) => e + (B[k] - e) * u); mid.push(v[0], v[1]); off.push(v[2], v[3]); }; for (let c = 0; c < cut; c++) { const u = c / cut, v = (c + 1) / cut; for (const [e, side] of [[u, 1], [u, -1], [v, 1], [u, -1], [v, -1], [v, 1]]) part(e, side); } r0 = r1; } } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(new Float32Array(mid.length / 2 * 3), 3)); g.userData = { mid, off, flat: mid.slice() }; return g; }; // each straight piece in three, to bend with the sand
  const thick = (g, k) => { const { mid, off, flat } = g.userData; for (let i = 0; i < mid.length; i++) flat[i] = mid[i] + off[i] * k; return flat; };
  const rift = [['#3a1719', .075, 3], ['#f0452a', .034, 4]].map(([color, w, order]) => { const m = new THREE.Mesh(jag(w), new THREE.MeshBasicMaterial({ color, depthWrite: false, side: THREE.DoubleSide })); m.renderOrder = order; m.frustumCulled = false; m.visible = false; scene.add(m); return m; }); let riftT = 0; const RIFT = 1.1;
  for (const m of [slashM, fangM]) { m.frustumCulled = false; m.count = 0; m.visible = false; scene.add(m); } slashM.renderOrder = 9;
  // 0 while a copy covers the ranger on screen, 1 beside her. A copy behind her is hidden by her
  const beside = (x, z) => { const e = cam.matrixWorld.elements, across = x * e[0] + z * e[2], up = x * e[4] + z * e[6]; return up > 0 ? 1 : ease((Math.hypot(across / .6, up / 1.6) - 1) / .3); };
  return {
    ghost,
    // a cross, or one mark for each when several land within .1 s
    slash(x, y, z) { const crowd = lastCut < .1; if (crowd && second) second.t = 0; second = null; lastCut = 0; for (const q of crowd ? [0] : [0, 1]) { const m = slashes[si = (si + 1) % SLASHES]; Object.assign(m, { t: .2, x, y, z, a: (q ? -.5 : .35) + Math.random() * .3, l: .4 + Math.random() * .08, c: q }); if (q) second = m; } },
    // avoid: turtles and people, { x, z, near }
    fangs(x, z, r, avoid) { bite = { t: 0, r, spots: fangSpots(x, z, r, Math.min(FANGS, Math.round(r * 7)), avoid) }; riftT = RIFT; bite.x = x; bite.z = z; },
    reset() { for (const g of ghosts || []) { g.t = 0; g.visible = false; } for (const q of slashes) q.t = 0; bite.t = 9; riftT = 0; for (const m of rift) m.visible = false; },
    // at: the ranger. avoid: a fang sinks when one of them comes near
    step(dt, at, avoid) {
      if (riftT > 0) { riftT -= dt; const k = bite.r * 1.25 * ease(.35 + (RIFT - riftT) * 8); rift.forEach((m, i) => { m.visible = riftT > 0; if (m.visible) drape(m, thick(m.geometry, ease(riftT / (i ? .95 : .75))), ground, bite.x, bite.z, k, .045 + i * .01, bite.x * 7); }); }
      for (const g of ghosts || []) if (g.t > 0) { g.t -= dt; const k = ease((Math.hypot(at.x - g.x, at.z - g.z) - .5) / .5) * beside(g.x - at.x, g.z - at.z) * ease(Math.max(0, g.t) / FADE); g.visible = k > .02; g.material.opacity = .62 * k; }
      lastCut += dt; let n = 0; for (const q of slashes) if (q.t > 0) { q.t -= dt; const u = Math.max(0, q.t) / .2; O.position.set(q.x, q.y, q.z); O.quaternion.copy(cam.quaternion); O.rotateZ(q.a); O.scale.set(q.l * (1.05 - u * .25), 1.5 * u, 1); O.updateMatrix(); slashM.setMatrixAt(n, O.matrix); slashM.setColorAt(n++, TINT[q.c]); } slashM.count = n; slashM.visible = n > 0; if (n) slashM.instanceMatrix.needsUpdate = slashM.instanceColor.needsUpdate = true;
      n = 0; if (bite.t < RISE + HOLD + SINK + .1) { bite.t += dt; for (const f of bite.spots) { const { i, a, x, z } = f, late = (i * 7 % 5) * .02, t = bite.t - late, up = (t < RISE ? 1 - (1 - clamp(t / RISE, 0, 1)) ** 3 : 1 - ease((t - RISE - HOLD) / SINK)) * (1 - f.low); if (!clear(x, z, avoid)) f.low = Math.min(1, f.low + dt / .08); if (up <= .01) continue; const k = (i % 2 ? 1.05 : .72) * (.8 + bite.r * .08); O.position.set(x, ground(x, z) - k * (1 - up) * 1.1 - .04, z); O.rotation.set(0, a + PI / 2, 0); O.scale.setScalar(k); O.updateMatrix(); fangM.setMatrixAt(n++, O.matrix); } } fangM.count = n; fangM.visible = n > 0; if (n) fangM.instanceMatrix.needsUpdate = true;
    },
    warm(on) { for (const m of [slashM, fangM]) { m.count = on ? 1 : 0; m.visible = false; } },
  };
}
