// Pieces for building moves. Ranger space: she faces +z, her left is +x, y is up. Angles in radians from straight ahead, positive to her left.
const S = Math.sin, C = Math.cos;
// Flat or tilted swing as keys. phi: [start, end], tilt: [start, end] of the weapon above level, y: height of the hands, R: hands' distance from her middle.
// The cutting edge leads. The body follows the weapon. ease shapes speed over the whole swing. o.pose adds to every key; o.poseTo is blended in over the swing.
export function sweep(t0, t1, { phi, tilt = [0, 0], y = [1.05, 1.05], R = [.28, .28], n = 8, twist = .8, ease = u => u * u * (3 - 2 * u), first = false, pose = {}, turn = [0, 0], lead = 1 }) {
  const mix = (a, u) => a[0] + (a[1] - a[0]) * u, s = Math.sign(phi[1] - phi[0]) * lead, K = []; for (let i = first ? 0 : 1; i <= n; i++) { const u = i / n, w = ease(u), f = mix(phi, w), q = mix(tilt, w), r = mix(R, w); K.push({ t: t0 + (t1 - t0) * u, ease: 'lin', a: [S(f * .85) * r, mix(y, w), C(f * .85) * r], d: [S(f) * C(q), S(q), C(f) * C(q)], e: [C(f) * s, 0, -S(f) * s], yaw: f * twist, turn: mix(turn, w), ...pose }); } return K;
}
// Overhead chop in the plane straight ahead. ang: [start, end]; PI/2 is straight up, more is behind her, 0 is level in front. The edge leads.
export function chop(t0, t1, { ang, a0 = [-.05, 1.42, .1], a1 = [0, .95, .38], n = 7, ease = u => u * u, pose = {}, side = 0 }) {
  const K = []; for (let i = 1; i <= n; i++) { const u = i / n, w = ease(u), g = ang[0] + (ang[1] - ang[0]) * w; K.push({ t: t0 + (t1 - t0) * u, ease: 'lin', a: a0.map((v, j) => v + (a1[j] - v) * w), d: [side * S(g), S(g), C(g)], e: [0, -C(g), S(g)], ...pose }); } return K;
}
export const READY = { a: [.18, .96, .26], d: [-.42, .8, .22], e: [-.6, 0, .8] };
export const STEP = { footL: [.16, 0, .3], footR: [-.18, 0, -.26], toeL: .1, toeR: -.6, pitchR: .35 }; // left foot forward
// The round B of Bagel Fat One reads as an 8, so every B gets a straight, square-cornered back. f: draws a rectangle (x.strokeRect or x.fillRect); call it next to strokeText and fillText.
export function backs(x, s, left, y, f) { [...s].forEach((c, i) => { if (c !== 'B') return; const m = x.measureText('B'), l = left + x.measureText(s.slice(0, i + 1)).width - m.width - m.actualBoundingBoxLeft, h = m.actualBoundingBoxAscent + m.actualBoundingBoxDescent; f.call(x, l, y - m.actualBoundingBoxAscent, h * .3, h); }); }
