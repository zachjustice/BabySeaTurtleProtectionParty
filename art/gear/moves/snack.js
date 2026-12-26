// Beach bait: a raccoon smells it, runs over, eats it in three bites and sits back, full. moves/poison.js uses the same scenes with a sick ending.
import * as THREE from '/lib/three.module.min.js';
import { TOON } from '/js/paint.js';
import { poseRaccoon } from '/js/pose.js';
import { kit, G, V, PI, S, C, clamp, mix, ease, out, rnd } from './airhorn.js';
const BITES = [.62, .86, 1.1], DONE = 1.18, seg = (t, a, b) => ease((t - a) / (b - a)), low = seg;
// the game's sick tint (SICK in js/paint.js), with a dial
const sick = new THREE.ShaderMaterial({ uniforms: { ...TOON.uniforms, ill: { value: 0 } }, vertexShader: TOON.vertexShader, defines: TOON.defines, fragmentShader: 'uniform float ill;\n' + TOON.fragmentShader.replace('vC * mix(', 'mix(vC, (dot(vC, vec3(.3, .59, .11)) * 1.02 + .07) * vec3(.62, 1.12, .3), ill) * mix(') });
// two happy closed eyes, worn on the head bone over the drawn ones
const smile = () => { const g = new THREE.Group(), arc = new THREE.TorusGeometry(.027, .0085, 5, 12, PI), lid = new THREE.MeshBasicMaterial({ color: '#3b3c43', toneMapped: false }), line = new THREE.MeshBasicMaterial({ color: '#fffaf0', toneMapped: false }); for (const s of [-1, 1]) { const e = new THREE.Group(), a = new THREE.Mesh(G.drop, lid), b = new THREE.Mesh(arc, line); a.scale.set(.036, .034, .014); b.position.set(0, -.01, .017); e.add(a, b); e.position.set(s * .069, .117, .18); e.rotation.set(-.25, s * .42, 0, 'YXZ'); g.add(e); } return g; };
// Poses the drawn raccoon after the game has posed it. pose: options for poseRaccoon; face: open or grin; tint 0..1
function puppet(f, foes, o) {
  const ch = f.fig; ch.act = { f, foes, o }; if (ch.wired) return; ch.wired = true; const plain = ch.updateMatrixWorld;
  ch.updateMatrixWorld = function (force) { const A = ch.act; if (A && !ch.busy) { ch.busy = true; const on = A.foes().includes(A.f), P = A.o; ch.smile ??= ch.userData.bones.head.add(ch.wink = smile()) && ch.wink; ch.smile.visible = on && !!P.joy; ch.traverse(m => { const n = /^face_([a-z]+)$/.exec(m.name); if (n) m.visible = n[1] === (on ? P.face : 'open'); if (m.isMesh && !m.material.isMeshBasicMaterial) m.material = on && P.tint > 0 ? sick : TOON; }); if (on) { poseRaccoon(ch, P.pose); ch.rotation.set(P.pitch || 0, 0, P.roll || 0, 'YXZ'); ch.position.y = P.y || 0; } else { ch.rotation.set(0, 0, 0); ch.position.y = 0; ch.act = null; } ch.busy = false; } plain.call(this, force); };
}
// a: where it comes from (angle), stop: how close it stands, bite: where the food is [x, y, z], top: how high it reaches, sway: how the trap moves when bitten
export function bait(id, bad, o) {
  const M = { ally: true, len: 2, foes: [{ a: o.a, r: 2.1 }], stage: { get camera() { return innerHeight === 640 ? { yaw: .32, pit: .3, dist: 4.1, fov: 20, up: .43, ...o.hold } : { yaw: .1, pit: .46, dist: 7.5, fov: 20, up: .74, dx: S(o.a) * .72, dz: .1 }; } } };
  let base, food; M.load = async design => { base = await design(id); food = await design(id + '_food'); };
  M.extra = X => {
    const { t, dt, h, s, view, group } = X, K = kit(X), [cx, cz] = X.at, gy = h(cx, cz), at = ([x, y, z]) => V([cx + x, gy + y, cz + z]), F = at(o.bite), f = K.fig(0), hit = BITES.map(b => t - b), eaten = hit.filter(u => u > 0).length;
    // the trap: rocks when something digs into it
    const shake = hit.reduce((v, u) => v + (u > 0 ? Math.exp(-u * 9) * S(u * 34) : 0), 0), run = S(o.a) > 0 ? 1 : -1; base.position.set(cx, gy, cz); base.rotation.set(0, 0, -.05 * run * shake * (o.sway ?? 1)); const live = o.alive ? S(t * 7) : 0; base.scale.set(1 + .012 * live, 1 - .022 * live + .05 * Math.max(0, shake) * (o.alive || 0), 1 + .012 * live); group.add(base);
    // the food: a third goes with each bite
    const left = [1, .8, .56, 0][eaten], was = [1, 1, .8, .56][eaten], u = eaten ? clamp(hit[eaten - 1] / .07) : 1, k = mix(was, left, u), pop = eaten ? 1 + .14 * S(PI * clamp(hit[eaten - 1] / .16)) : 1, p = o.pivot; if (k > .03) { const sy = k * (2 - pop) * (1 - .02 * live), sx = (.45 + .55 * k) * pop; food.scale.set(sx, sy, sx); food.rotation.copy(base.rotation); food.position.set(cx + p[0] * (1 - sx), gy + p[1] * (1 - sy) + p[1] * .05 * Math.max(0, shake) * (o.alive || 0), cz + p[2] * (1 - sx)); group.add(food); }
    // smell, wafting over to the raccoon
    const wide = clamp(t / .1) * (1 - low(t, .42, .62)); if (wide > 0 && t > .02) for (let i = 0; i < 3; i++) { const tri = []; let L; for (let j = 0; j <= 26; j++) { const q = j / 26, d = .08 + q * 1.4 * Math.min(1, .35 + t * 3), y = o.top - .06 + i * .13 * (.4 + .6 * Math.min(1, q * 3)) + .055 * S(q * 11 - t * 16 + i * 1.7) + .1 * q, w = .021 * S(PI * q) ** .7 * wide, x = F.x + S(o.a) * d, z = F.z + C(o.a) * d, a = [x, gy + y - w, z], b = [x, gy + y + w, z]; if (L) tri.push(...L[0], ...L[1], ...b, ...L[0], ...b, ...a); L = [a, b]; } K.tris(tri, o.smell[i % o.smell.length], 1, 4); }
    if (bad) { // it never stops bubbling
      for (let i = 0; i < 7; i++) { const q = (t * .95 + rnd(i * 5 + 1)) % 1, r = (.02 + .022 * rnd(i * 3)) * S(PI * Math.min(1, q * 1.12)) ** .5; if (r > .004 && k > .03) K.put(G.drop, i % 2 ? '#d6ff6e' : '#9cf02c', at([p[0] + .17 * S(i * 2.4) * (1 + .2 * q), o.top - .2 + .32 * q, p[2] + .13 * C(i * 2.4)]), r || .001); } }
    if (!f?.fig) { if (f) park(f, 2.1); return; }
    // the raccoon
    function park(f, r) { f.x = F.x + S(o.a) * r; f.z = F.z + C(o.a) * r; f.yaw = o.a + PI; f.state = 'run'; }
    const near = o.stop, r = mix(2.1, near, clamp(t / .5) ** .9), st = { face: 'open', tint: 0, pose: {}, roll: 0 }; park(f, r); if (t < .5) f.dist = t * 6; const go = f.dist * 5.2, step = S(go);
    const RUN = { step, lean: .42, bob: .03 * Math.abs(C(go)), look: [0, -.3], armL: [.17, .3 + .07 * step, .28 + .1 * step], armR: [-.17, .3 - .07 * step, .28 - .1 * step], wag: step }, blend = (a, b, u) => { const q = {}; for (const n in b) q[n] = Array.isArray(b[n]) ? b[n].map((v, i) => mix(a[n]?.[i] ?? 0, v, u)) : mix(a[n] ?? 0, b[n], u); return q; };
    // eating: rears up, dives in, once for each bite
    const dig = BITES.reduce((v, b) => Math.max(v, t < b ? seg(t, b - .1, b) : 1 - seg(t, b + .04, b + .14)), 0), paw = S(t * 40), EAT = { step: 0, lean: -.05 + .5 * dig, bob: -.02 * dig, look: [.1 * S(t * 30) * (1 - dig), .3 * dig - .1 - .12 * S(t * 45) * (1 - dig)], armL: [.1, .5 + .05 * paw, .3], armR: [-.1, .5 - .05 * paw, .3], wag: .8 * S(t * 16) };
    st.pose = blend(RUN, EAT, seg(t, .42, .54)); const e = t - DONE;
    if (!bad && e > 0) { // full: leans back, grins, pats its tummy
      const w = seg(e, 0, .2), pat = S(e * 24), hops = clamp((e - .1) / .56) * 2, hop = Math.abs(S(PI * hops)), up = w * (1 - seg(e, .5, .68)); st.pose = blend(st.pose, { step: 0, lean: -.2, bob: -.015, look: [.14 * S(e * 5), -.16, .16 * S(e * 11)], armL: [mix(.09, .3, up), mix(.34 + .05 * pat, .62, up), mix(.22, .12, up)], armR: [mix(-.09, -.3, up), mix(.34 - .05 * pat, .62, up), mix(.22, .12, up)], wag: 1.1 * S(e * 13) }, w); st.y = .17 * hop; st.roll = .08 * S(e * 11) * w; if (e > .06) st.face = 'grin'; st.joy = e > .06; f.yaw = o.a + PI + (o.turn || 0) * w;
      for (let i = 0; i < 6; i++) { const q = (e - .1 - i * .12) / .55; if (q > 0 && q < 1) heart(K, V([f.x + .3 * [-1, 0, 1, -.6, .5, 0][i] + .06 * S(q * 6 + i), gy + 1.32 + .42 * q, f.z + .1]), .1 * S(PI * Math.min(1, q * 1.3 + .12)) ** .5, ['#ff5a6e', '#ff8fb8'][i % 2]); } }
    if (bad && e > 0) { // oh no: stiff, green, then off it totters
      const w = seg(e, 0, .1), fr = 1 - seg(e, .2, .32), off = Math.max(0, e - .24), leave = 1.5 * off + .4 * off * off, weave = S(off * 13) * Math.min(1, off * 5), b = o.a + (o.leave || 0); st.tint = .92 * clamp((e - .1) / .24); f.dist += off > 0 ? dt * 2.6 : 0; const g = S(f.dist * 5.2);
      const SHOCK = { step: 0, lean: -.3, bob: .02, look: [.06 * S(e * 90), -.25], armL: [.3, .55, .12], armR: [-.3, .55, .12], wag: .5 * S(e * 70) }, DRUNK = { step: g, lean: .12 + .12 * S(off * 11), bob: .03 * Math.abs(C(f.dist * 5.2)), look: [.45 * S(off * 12), .1, .4 * S(off * 12 + 1)], armL: [.34, .46 + .13 * weave, .1], armR: [-.34, .46 - .13 * weave, .1], wag: weave };
      st.pose = blend(st.pose, blend(DRUNK, SHOCK, fr), w); st.y = .16 * Math.max(0, S(PI * clamp((e - .02) / .18))); st.roll = .24 * weave; f.yaw = o.a + PI + (b - o.a + PI * run) * seg(e, .18, .36) + .35 * weave;
      f.x += S(b) * leave + C(b) * .13 * weave; f.z += C(b) * leave - S(b) * .13 * weave; const y = h(f.x, f.z);
      for (let i = 0; i < 9; i++) { const t0 = .16 + i * .07, q = (e - t0) / .42; if (q > 0 && q < 1) { const d = Math.max(0, t0 - .24), l = 1.5 * d + .4 * d * d, x = F.x + S(o.a) * near + S(b) * l, z = F.z + C(o.a) * near + C(b) * l; K.put(G.drop, ['#8fd14f', '#b6e86a', '#5fa83a'][i % 3], V([x + .3 * (rnd(i) - .5), gy + 1.05 + .5 * q, z + .3 * (rnd(i + 9) - .5)]), .095 * (.6 + .6 * rnd(i * 3)) * S(PI * Math.min(1, q + .15))); } }
      if (e > .16) for (let j = 0; j < 4; j++) { const a = e * 8 + j * PI / 2, z = clamp((e - .16) / .1); K.put(G.star, j % 2 ? '#fff2c4' : '#ffc21f', V([f.x + S(a) * .34, y + 1.32 + .05 * S(a * 2), f.z + C(a) * .34]), .095 * z).rotation.set(-.4, .5 * S(a), a); } }
    if (t < .02) sick.uniforms.ill.value = 0; sick.uniforms.ill.value = st.tint; puppet(f, () => s.foes, st); f.px = f.x; f.pz = f.z;
    // bits fly; some end up in its mouth
    BITES.forEach((b, i) => { const u = t - b; if (u > 0 && u < .42) for (let j = 0; j < 9; j++) { const a = j * 2.4 + i, v = .55 + .75 * rnd(i * 11 + j), y = o.bite[1] + .08 + (1.3 + 1.5 * rnd(j + i * 5)) * u - 6.5 * u * u; if (y > .02) K.put(j % 3 ? G.chunk : G.box, o.bits[(i + j) % o.bits.length], V([F.x + S(a) * v * u + S(o.a) * .1, gy + y, F.z + C(a) * v * u + .08]), (.028 + .026 * rnd(j * 7)) * clamp((.42 - u) / .1), new THREE.Quaternion().setFromAxisAngle(V([S(j), C(j), 0]).normalize(), u * 14)); } });
    const sx = F.x + S(o.a) * (near * .5), sy = gy + 1.5; BITES.forEach((b, i) => K.say('NOM', b, bad && i === 2 ? .18 : .3, V([sx + (i - 1) * .5, sy + (i % 2) * .1, F.z]), .27, bad ? '#d6ff6e' : '#fff6dc', bad ? '#3a1d63' : o.ink, (i - 1) * -.12, .12)); if (bad) K.say('UH-OH', DONE + .2, .58, V([F.x + S(o.a) * near * .8, gy + 1.66, F.z]), .32, '#c9ff4a', '#3a1d63', .06, .2);
  };
  return M;
}
const HEART = new THREE.ShapeGeometry(new THREE.Shape().moveTo(0, -.9).bezierCurveTo(-.5, -.45, -1, -.05, -1, .4).bezierCurveTo(-1, .95, -.25, 1.05, 0, .5).bezierCurveTo(.25, 1.05, 1, .95, 1, .4).bezierCurveTo(1, -.05, .5, -.45, 0, -.9), 6), heart = (K, p, s, c) => K.put(HEART, c, p, s);
// where the raccoon stands and where the food sits, shared by the good and the bad version
export const SPOT = {
  a: { a: -1.35, stop: .7, bite: [-.06, .42, 0], pivot: [0, .24, 0], top: .72, turn: -1.15, leave: -.35, hold: { up: .36, dist: 3.9 } },
  b: { a: 1.3, stop: .66, bite: [.02, .6, 0], pivot: [0, .37, 0], top: .84, turn: 1.15, leave: .35, sway: .8, hold: { up: .44, dist: 4.1 } },
  c: { a: 1.35, stop: .6, bite: [.155, .58, 0], pivot: [.155, .5, 0], top: .78, turn: 1.15, leave: .3, sway: .7, alive: 1, hold: { up: .4, dist: 4.1 } },
};
export default {
  snack_a: bait('snack_a', false, { ...SPOT.a, smell: ['#ff8a3c', '#fffaf0'], bits: ['#ffe3a8', '#5cb531', '#ff4040', '#ffc423', '#ff6fae'], ink: '#b3261c' }),
  snack_b: bait('snack_b', false, { ...SPOT.b, smell: ['#ff6fae', '#fffaf0'], bits: ['#ff6fae', '#fff3e2', '#e8a24a', '#38b6c9', '#ff6fae'], ink: '#a8246a' }),
  snack_c: bait('snack_c', false, { ...SPOT.c, smell: ['#e8743a', '#fffaf0'], bits: ['#e8953a', '#5cb531', '#6b3318', '#ffc423', '#fff0c4'], ink: '#8f2a14' }),
};
