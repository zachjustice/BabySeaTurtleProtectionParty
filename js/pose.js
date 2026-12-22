// Rigs and live posing. No sculpting code here: the game and the model builder share this file.
import * as THREE from '../lib/three.module.min.js';
export const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
export function ik(a, b, l1, l2, pole) {
  const A = V(...a), B = V(...b), d = B.clone().sub(A); let L = d.length(); const mx = (l1 + l2) * .995;
  if (L > mx) { B.copy(A).addScaledVector(d.normalize(), mx); d.copy(B).sub(A); L = mx; }
  d.normalize(); const x = (l1 * l1 - l2 * l2 + L * L) / (2 * L), y = Math.sqrt(Math.max(0, l1 * l1 - x * x));
  const p = V(...pole); p.addScaledVector(d, -p.dot(d)).normalize();
  return [A.clone().addScaledVector(d, x).addScaledVector(p, y).toArray(), B.toArray()];
}

export const add = (a, b, k = 1) => [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k], sub3 = (a, b) => add(a, b, -1), dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], len = a => Math.hypot(...a), nrm = a => { const l = len(a); return a.map(v => v / l); }, mix = (a, b, t) => a.map((v, i) => v + (b[i] - v) * t), crs = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
// set a bone's orientation in character space; parents must be set first
export function setQ(ch, n, q) { const u = ch.userData, r = u.rig.find(b => b.n === n), pq = r.p == null ? new THREE.Quaternion() : (u.world[r.p] || new THREE.Quaternion()); u.world[n] = q.clone(); u.bones[n].quaternion.copy(pq.clone().invert().multiply(q)); return q; }
export const parentQ = (ch, n) => { const r = ch.userData.rig.find(b => b.n === n); return (r.p && ch.userData.world[r.p] || new THREE.Quaternion()).clone(); };
// aim a bone's rest axis along a direction, carrying the parent's twist
export function aim(ch, n, dir) { const r = ch.userData.rig.find(b => b.n === n), q0 = parentQ(ch, n), d = V(...r.b).sub(V(...r.a)).normalize().applyQuaternion(q0); return setQ(ch, n, new THREE.Quaternion().setFromUnitVectors(d, (dir.isVector3 ? dir.clone() : V(...dir)).normalize()).multiply(q0)); }
export const rel = (ch, n, x, y, z, order = 'YXZ') => setQ(ch, n, parentQ(ch, n).multiply(new THREE.Quaternion().setFromEuler(new THREE.Euler(x, y, z, order))));
export function headAt(ch, n) { ch.updateMatrixWorld(true); const inv = ch.matrixWorld.clone().invert(); return ch.userData.bones[n].getWorldPosition(V()).applyMatrix4(inv); }

// ---- hatchling ----
export const T_RIG = [{ n: 'body', p: null, a: [0, .07, 0], b: [0, .07, -.2], r: .12 }, { n: 'head', p: 'body', a: [0, .11, .19], b: [0, .18, .32], r: .1 },
  ...[1, -1].flatMap(s => { const k = s > 0 ? 'L' : 'R'; return [{ n: 'flip' + k, p: 'body', a: [s * .15, .07, .1], b: [s * .29, .05, .09], r: .02 }, { n: 'tip' + k, p: 'flip' + k, a: [s * .29, .05, .09], b: [s * .41, .03, .02], r: .02 }, { n: 'rear' + k, p: 'body', a: [s * .1, .05, -.19], b: [s * .19, .03, -.27], r: .02 }]; })];
// ---- people ----
export const ARM = [.766, -.643, 0], SH = [.158, 1.325, 0], U = .265, F = .25;
export const side = s => { const S = [s * SH[0], SH[1], SH[2]], d = [s * ARM[0], ARM[1], 0], E = add(S, d, U), fd = nrm([s * ARM[0], ARM[1], .1]), W = add(E, fd, F); return { S, d, E, fd, W }; };
export const H_RIG = [{ n: 'pelvis', p: null, a: [0, .85, 0], b: [0, .97, 0], r: .13 }, { n: 'chest', p: 'pelvis', a: [0, 1.0, 0], b: [0, 1.3, 0], r: .13 }, { n: 'head', p: 'chest', a: [0, 1.46, .015], b: [0, 1.75, .04], r: .08 },
  ...[1, -1].flatMap(s => { const k = s > 0 ? 'L' : 'R', q = side(s), x = s * .092; return [{ n: 'upper' + k, p: 'chest', a: q.S, b: q.E, r: .05 }, { n: 'fore' + k, p: 'upper' + k, a: q.E, b: q.W, r: .045 }, { n: 'hand' + k, p: 'fore' + k, a: q.W, b: add(q.W, q.fd, .1), r: .03 }, { n: 'thigh' + k, p: 'pelvis', a: [x, .82, 0], b: [x * 1.06, .46, .02], r: .08 }, { n: 'shin' + k, p: 'thigh' + k, a: [x * 1.06, .46, .02], b: [x * 1.1, .1, 0], r: .05 }, { n: 'foot' + k, p: 'shin' + k, a: [x * 1.1, .1, 0], b: [x * 1.1, .04, .12], r: .05 }]; })];
export const BRAID = [[.075, 1.555, -.135], [.185, 1.46, -.05], [.2, 1.335, .085], [.175, 1.2, .135], [.16, 1.1, .14]];
export const R_RIG = [...H_RIG, ...[1, 2, 3].map(i => ({ n: 'braid' + i, p: i === 1 ? 'head' : 'braid' + (i - 1), a: BRAID[i], b: BRAID[i + 1] || BRAID[i], r: .04 }))];
R_RIG[R_RIG.length - 1].b = BRAID[4];
export const GRIP = [.055, .037, 0]; // handle centre in hand space (along, palm, thumb)
export const handFrame = s => { const q = side(s), t = [0, 0, 1], n0 = [-s * .643, -.766, 0], n = nrm(add(n0, q.fd, -dot(n0, q.fd))); return { W: q.W, d: q.fd, n, t: nrm(crs(n, q.fd)).map(v => v * Math.sign(crs(n, q.fd)[2] || 1)) }; };
const DEFP = { pelvis: [0, .85, 0], chest: [0, 1.23, .02], headRot: [0, 0, 0], yaw: 0, handL: [.3, .86, .06], handR: [-.3, .86, .06], poleL: [.6, 0, -1], poleR: [-.6, 0, -1], footL: [.105, 0, 0], footR: [-.105, 0, 0], toeL: .12, toeR: -.12, pitchL: 0, pitchR: 0, kneeL: [.1, 0, 1], kneeR: [-.1, 0, 1], sway: .0 };
export const along = (a, d, t) => add(a, nrm(d), t);
export function posePerson(ch, pose = {}, bar = null) {
  const P = { ...DEFP, ...pose }, up = V(0, 1, 0), dir = V(...P.chest).sub(V(...P.pelvis)).normalize(), lean = new THREE.Quaternion().setFromUnitVectors(up, dir), qy = new THREE.Quaternion().setFromAxisAngle(up, P.yaw), I = new THREE.Quaternion();
  ch.userData.bones.pelvis.position.set(...P.pelvis);
  setQ(ch, 'pelvis', P.hips ? new THREE.Quaternion().setFromEuler(new THREE.Euler(...P.hips, 'YXZ')) : I.clone().slerp(lean, .45).multiply(I.clone().slerp(qy, .3))); setQ(ch, 'chest', lean.clone().multiply(qy)); setQ(ch, 'head', new THREE.Quaternion().setFromEuler(new THREE.Euler(...P.headRot, 'YXZ')));
  const at = n => headAt(ch, n).toArray();
  for (const [s, k] of [[1, 'L'], [-1, 'R']]) {
    const S = at('upper' + k), grip = bar && bar['t' + k] != null, fr = handFrame(s), T = grip ? along(bar.a, bar.d, bar['t' + k]) : P['hand' + k]; const mem = ch.userData.grip ??= {}; let W = grip && mem[k] ? add(T, mem[k]) : T.slice(), q;
    for (let it = 0; it < (grip ? 5 : 1); it++) {
      const [el, ha] = ik(S, W, U, F, P['pole' + k]); aim(ch, 'upper' + k, sub3(el, S)); aim(ch, 'fore' + k, sub3(ha, el));
      if (!grip) { q = parentQ(ch, 'hand' + k); setQ(ch, 'hand' + k, q.clone().multiply(new THREE.Quaternion().setFromEuler(new THREE.Euler(...(P['wrist' + k] || [0, 0, 0]))))); break; }
      q = parentQ(ch, 'hand' + k); const t = V(...fr.t).applyQuaternion(q), D = V(...bar.d).normalize(); if (bar.thumb ? bar.thumb < 0 : t.dot(D) < 0) D.negate(); q = new THREE.Quaternion().setFromUnitVectors(t, D).multiply(q); setQ(ch, 'hand' + k, q);
      const g = V(...fr.d).multiplyScalar(GRIP[0]).add(V(...fr.n).multiplyScalar(GRIP[1])).applyQuaternion(q); W = sub3(T, g.toArray()); mem[k] = sub3(W, T);
    }
    const H = at('thigh' + k), f = P['foot' + k], pi = P['pitch' + k], rp = Math.max(0, pi), dz = .1 * Math.sin(rp) + .1 * (1 - Math.cos(rp)), ty = P['toe' + k], an = [f[0] + Math.sin(ty) * dz, f[1] + .1 * Math.cos(rp) + .1 * Math.sin(rp), f[2] + Math.cos(ty) * dz], [kn, a2] = ik(H, an, .3607, .361, P['knee' + k]);
    aim(ch, 'thigh' + k, sub3(kn, H)); aim(ch, 'shin' + k, sub3(a2, kn)); setQ(ch, 'foot' + k, new THREE.Quaternion().setFromEuler(new THREE.Euler(pi, P['toe' + k], 0, 'YXZ')));
  }
  if (ch.userData.bones.braid1) { const b = P.braid || [0, 0, 0]; rel(ch, 'braid1', ...b); rel(ch, 'braid2', b[0] * .8, b[1] * .5, b[2] * .8); rel(ch, 'braid3', b[0] * .7, b[1] * .5, b[2] * .7); }
  return ch;
}
export function gripPoint(ch, k) { const s = k === 'L' ? 1 : -1, f = handFrame(s); return headAt(ch, 'hand' + k).add(V(...f.d).multiplyScalar(GRIP[0]).add(V(...f.n).multiplyScalar(GRIP[1])).applyQuaternion(ch.userData.world['hand' + k])); }
export const headPoint = ch => headAt(ch, 'head').add(V(0, .18, 0));
// ---- gull ----
export const GW = [[.075, .375, .06], [.31, .375, .115], [.6, .375, -.02], [.82, .375, -.17]];
export const gRig = fly => [{ n: 'body', p: null, a: [0, .3, 0], b: [0, .3, -.25], r: .1 }, { n: 'head', p: 'body', a: [0, .4, .13], b: [0, .53, .19], r: .07 }, { n: 'jaw', p: 'head', a: [0, .5, .27], b: [0, .49, .39] },
  ...[1, -1].flatMap(s => { const k = s > 0 ? 'L' : 'R', X = p => [p[0] * s, p[1], p[2]]; return [{ n: 'leg' + k, p: 'body', a: [s * .055, .2, 0], b: [s * .055, .02, 0], r: .01 }, { n: 'foot' + k, p: 'leg' + k, a: [s * .055, .018, 0], b: [s * .055, .008, .08], r: .012 }, ...(fly ? [{ n: 'wing' + k, p: 'body', a: X(GW[0]), b: X(GW[1]), r: .04 }, { n: 'wing2' + k, p: 'wing' + k, a: X(GW[1]), b: X(GW[2]), r: .04 }, { n: 'wing3' + k, p: 'wing2' + k, a: X(GW[2]), b: X(GW[3]), r: .02 }] : [{ n: 'fold' + k, p: 'body', a: [s * .1, .36, .1], b: [s * .08, .33, -.2], r: .04 }])]; })];
// ---- raccoon ----
export const RA = s => { const S = [s * .115, .47, .035], d = nrm([s * .72, -.62, .2]), E = add(S, d, .165), W = add(E, nrm([s * .66, -.62, .35]), .155); return { S, d, E, W, fd: nrm(sub3(W, E)) }; };
export const TAIL = [[0, .15, -.13], [.0, .115, -.27], [.03, .16, -.42], [.07, .3, -.52], [.09, .46, -.53]];
export const RC_RIG = [{ n: 'body', p: null, a: [0, .22, 0], b: [0, .34, 0], r: .15 }, { n: 'chest', p: 'body', a: [0, .36, .01], b: [0, .52, .03], r: .1 }, { n: 'head', p: 'chest', a: [0, .56, .04], b: [0, .7, .085], r: .1 },
  ...[1, -1].flatMap(s => { const k = s > 0 ? 'L' : 'R', q = RA(s); return [{ n: 'clav' + k, p: 'chest', a: [s * .035, .46, .03], b: q.S, r: .045 }, { n: 'upper' + k, p: 'clav' + k, a: q.S, b: q.E, r: .035 }, { n: 'fore' + k, p: 'upper' + k, a: q.E, b: q.W, r: .035 }, { n: 'hand' + k, p: 'fore' + k, a: q.W, b: add(q.W, q.fd, .08), r: .03 }, { n: 'leg' + k, p: 'body', a: [s * .1, .19, .01], b: [s * .115, .06, .02], r: .06 }, { n: 'foot' + k, p: 'leg' + k, a: [s * .115, .06, .02], b: [s * .125, .03, .12], r: .03 }]; }),
  ...[0, 1, 2, 3].map(i => ({ n: 'tail' + (i + 1), p: i ? 'tail' + i : 'body', a: TAIL[i], b: TAIL[i + 1], r: .06 }))];
// ---- animal poses ----
export function poseTurtle(ch, o = {}) {
  const { phase = 0, look = [0, 0], tilt = 0, swim = false, lift = .14 } = o;
  setQ(ch, 'body', new THREE.Quaternion().setFromEuler(new THREE.Euler(-tilt * .05, 0, Math.sin(phase) * .035)));
  rel(ch, 'head', -tilt * .3 + look[1], look[0], look[2] || 0);
  for (const s of [1, -1]) { const k = s > 0 ? 'L' : 'R', q = phase + (s > 0 ? 0 : Math.PI), a = Math.sin(q), up = Math.max(0, Math.cos(q)), dn = Math.max(0, -Math.cos(q)); rel(ch, 'flip' + k, -.15 * a, s * (.0 - a * .55), s * ((swim ? .1 : -.1) + up * lift), 'ZYX'); rel(ch, 'tip' + k, 0, s * (.12 - a * .25), s * (up * .05 - dn * .1 + (swim ? .1 : .02))); rel(ch, 'rear' + k, 0, s * (a * .35), 0); }
  return ch;
}
export function poseGull(ch, o = {}) {
  const { fly = false, flap = .3, look = [0, 0], open = false } = o;
  setQ(ch, 'body', new THREE.Quaternion().setFromEuler(new THREE.Euler(o.lean || 0, 0, 0))); if (!fly) ch.userData.bones.body.position.y = .3 - .2 * (1 - Math.cos((o.step || 0) * .5)); rel(ch, 'head', look[1], look[0], look[2] || 0); rel(ch, 'jaw', open ? .42 : .02, 0, 0);
  for (const s of [1, -1]) { const k = s > 0 ? 'L' : 'R'; if (fly) { const lg = o.legs || 0; rel(ch, 'leg' + k, 1.45 - 1.75 * lg, 0, 0); rel(ch, 'foot' + k, 1.15 - .75 * lg, 0, 0); ch.userData.bones['leg' + k].position.set(s * .05, -.03 - .05 * lg, -.14 + .1 * lg); rel(ch, 'wing' + k, 0, -s * (o.sweep || 0), s * flap); rel(ch, 'wing2' + k, 0, 0, s * (o.flap2 ?? -flap * .45)); rel(ch, 'wing3' + k, 0, 0, s * (o.flap3 ?? -flap * .25)); } else { rel(ch, 'leg' + k, (o.step || 0) * s * .5 - (o.lean || 0), 0, 0); { const st = (o.step || 0) * s * .5; rel(ch, 'foot' + k, -st * .8, 0, 0); } rel(ch, 'fold' + k, 0, 0, 0); } }
  return ch;
}
export function poseRaccoon(ch, o = {}) {
  const { armL = [.25, .37, .24], armR = [-.25, .37, .24], look = [0, 0], step = 0 } = o;
  ch.userData.bones.body.position.y = .22 + (o.bob || 0); setQ(ch, 'body', new THREE.Quaternion().setFromEuler(new THREE.Euler(o.lean || 0, 0, step * .05))); setQ(ch, 'chest', new THREE.Quaternion().setFromEuler(new THREE.Euler((o.lean || 0) * 1.4, 0, -step * .03))); setQ(ch, 'head', new THREE.Quaternion().setFromEuler(new THREE.Euler(look[1], look[0], look[2] || 0, 'YXZ')));
  for (const [s, k, A] of [[1, 'L', armL], [-1, 'R', armR]]) { rel(ch, 'clav' + k, 0, 0, 0); const lift = Math.min(1, Math.max(0, (A[1] - .5) / .3)); if (lift) rel(ch, 'clav' + k, 0, 0, s * lift * .55); const S = headAt(ch, 'upper' + k).toArray(), [el, ha] = ik(S, A, .165, .155, o.pole ? [s * o.pole[0], o.pole[1], o.pole[2]] : [s, -.6, -.4]); aim(ch, 'upper' + k, sub3(el, S)); aim(ch, 'fore' + k, sub3(ha, el)); rel(ch, 'hand' + k, ...(o.wrist || [0, 0, 0])); const u = Math.max(0, step * s); setQ(ch, 'leg' + k, new THREE.Quaternion().setFromEuler(new THREE.Euler(-step * s * .5 - u * .25, 0, 0))); setQ(ch, 'foot' + k, new THREE.Quaternion().setFromEuler(new THREE.Euler(-u * .25, 0, 0))); }
  const w = o.wag || 0; [1, 2, 3, 4].forEach(i => rel(ch, 'tail' + i, 0, w * (.12 + i * .05), 0)); return ch;
}
// ---- walk cycles ----
const ease = x => x * x * (3 - 2 * x), lerp = (a, b, t) => a + (b - a) * t;
export const stride = (p, len, lift, x) => { p = ((p % 1) + 1) % 1; if (p < .5) { const u = p * 2; return { f: [x, 0, lerp(len, -len, u)], pit: u < .25 ? lerp(-.35, 0, u * 4) : u > .6 ? (u - .6) * 2.25 : 0 }; } const u = (p - .5) * 2; return { f: [x, Math.sin(u * Math.PI) * lift, lerp(-len, len, ease(u))], pit: lerp(.9, -.35, ease(u)) }; };
export const gait = (t, len, lift, x) => { const a = stride(t, len, lift, x), b = stride(t + .5, len, lift, -x); return { footL: a.f, pitchL: a.pit, footR: b.f, pitchR: b.pit }; };
