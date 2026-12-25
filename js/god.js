// The turtle god: a realistic monster in a cartoon sea. Reads sim.powers.god, never changes it. See docs/CONTRACT.md.
import * as THREE from '../lib/three.module.min.js';
import { real, loadModel, loadPicture, TOON } from './paint.js';
import { createPuffs, NOISE } from './fx.js';
import { h, shore } from './terrain.js';
const S = Math.sin, clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), mix = (a, b, t) => a + (b - a) * t, ease = x => { x = clamp(x); return x * x * (3 - 2 * x); }, step = (a, b, x) => ease((x - a) / (b - a));
const FACE = -Math.PI / 2 + .42, SIZE = .66, WIDE = 15, HIGH = 3, SLAM = .26; // model scale, half length and height of the wave, when the arms land
// Where it is in each state (u: 0 to 1), before easing. rise: 0 under water, 1 up. x, y, roll: head up (minus), toward the camera (plus), tipped. push: toward the beach. pool, view: foam around it, pull on the camera.
export function godPose(s, u, T) {
  const p = { rise: 1, lean: 0, armL: 0, armR: 0, jaw: 1.02 + .10 * S(T * 1.3), x: -.62 + .05 * S(T * .9), y: .52 + .10 * S(T * .55), roll: .22 + .05 * S(T * .45), push: 0, pool: 1, view: 1 };
  if (s === 'arrive') { const k = step(.55, .85, u); p.rise = ease(u * 1.15); p.lean = .22 * step(.15, .5, u) * (1 - step(.6, .9, u)); p.armL = .8 * (1 - step(.45, .72, u)); p.armR = .8 * (1 - step(.6, .88, u)); p.jaw = mix(.1, p.jaw, k) + .25 * step(.62, .8, u) * (1 - step(.88, 1, u)); p.x *= k; p.y *= k; p.roll *= k; p.pool = step(0, .25, u); p.view = ease(u * 2); }
  if (s === 'tsunami') { const back = step(0, .17, u) * (1 - (clamp((u - .19) / .07)) ** 2), hit = step(.2, .26, u) * (1 - step(.55, .85, u)); p.lean = .26 * back - .08 * hit; p.armL = p.armR = .84 * back; p.jaw += .25 * hit - .3 * back; p.x += .25 * back - .08 * hit; p.push = -1.3 * step(.2, .3, u) * (1 - step(.6, .95, u)); p.view = 1 - .75 * step(.35, .6, u) * (1 - step(.85, 1, u)); }
  if (s === 'water') { const back = step(0, .13, u) * (1 - step(.13, .19, u)), on = step(.13, .19, u) * (1 - step(.88, 1, u)); p.lean = .16 * back; p.x = mix(p.x, -.42, on) - .1 * back; p.y *= 1 - step(0, .16, u); p.roll *= 1 - .85 * on; p.jaw += .2 * on - .45 * back; }
  if (s === 'leave') { const k = 1 - step(0, .5, u); p.rise = 1 - ease(u * 1.05); p.lean = .12 * S(Math.PI * Math.min(1, u * 1.6)); p.push = -1.6 * ease(u); p.jaw = mix(.1, p.jaw, k); p.x *= k; p.y *= k; p.pool = 1 - step(.7, 1, u); p.view = 1 - step(.65, 1, u); }
  return p;
}
// Lets any state follow any other: whatever a value was off by when the state changed fades out in about half a second.
export function createBlend(rate = 9) {
  let last = null, off = {}, t = 0;
  return { reset() { last = null; off = {}; }, step(to, dt, fresh) { if (fresh && last) { t = 0; for (const k in to) off[k] = last[k] - to[k]; } t += dt; const f = (1 + rate * t) * Math.exp(-rate * t); last = {}; for (const k in to) last[k] = to[k] + (off[k] || 0) * f; return last; } };
}
// How far to turn the head from straight ahead so that it looks from (x, z) at (ax, az).
export const headTurn = (x, z, ax, az) => clamp(Math.atan2(az - z, x - ax) - .42, -1.5, 1.2);
// 0 to 1 of a state, also when its length is missing or 0.
export const part = g => g.dur > 0 ? clamp((g.t || 0) / g.dur) : 1;
// How far the wave has grown (u of the tsunami). It comes up after the arms have hit the water.
export const swell = u => step(SLAM + .01, .42, u) * (1 - step(.86, 1, u));
// The water gun: how much of its way the jet has gone, t seconds into a state of length dur. Over 1 before the rules' first hit (`spout` and `each` in powers.js).
const SPRAY = .17, END = .88;
export const jetFront = (t, dur) => Math.max(0, t - SPRAY * dur) * 4;
// True while the camera stands back to show him: until he is under.
export const wideView = g => !!g && !(g.state === 'leave' && part(g) >= .7);
let files = null;
export const loadGod = () => files ??= Promise.all([loadModel('models/god.gltf.json'), loadPicture('models/god_c.webp'), loadPicture('models/god_n.webp')]).catch(e => { files = null; throw e; });
// The wave: a curling sheet that runs along z. Local x is ahead of the crest line (toward the dunes is minus).
function wave() {
  const n = 26, m = 90, P = [], U = [], I = []; for (let i = 0; i <= n; i++) for (let j = 0; j <= m; j++) { P.push(0, 0, (j / m * 2 - 1) * WIDE); U.push(i / n, j / m); if (i < n && j < m) { const a = i * (m + 1) + j; I.push(a, a + 1, a + m + 1, a + 1, a + m + 2, a + m + 1); } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setIndex(I);
  const o = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, side: THREE.DoubleSide, uniforms: { time: { value: 0 }, up: { value: 0 }, curl: { value: 0 } }, vertexShader: NOISE + `uniform float time, up, curl; varying vec2 u; varying vec3 w; varying float y;
void main() { u = uv; float z = position.z, s = uv.x, e = smoothstep(1., .72, abs(z) / ${WIDE}.), k = up * (.72 + .5 * vn(vec2(z * .35, time * .5))) * e, H = ${HIGH.toFixed(1)} * k; vec2 p;
if (s < .5) { float a = s * 2.; p = vec2(3.6 * (1. - a) * (.4 + k * .6), H * pow(a, 1.7)); } else { float a = (s - .5) * 2., t = a * 3.9 * curl; p = vec2(-sin(t) * H * .34 - a * .25, H - (1. - cos(t)) * H * .30 - a * a * H * (1. - curl) * .98); }
p.x += .35 * (vn(vec2(z * .6, time)) - .5) + 1.6 * z * z / ${WIDE * WIDE}.; p.y += .12 * k * (fbm(vec2(z * 1.7, s * 6. - time * 2.)) - .5) + .03; y = p.y; vec4 q = modelMatrix * vec4(p.x, p.y, z, 1.); w = q.xyz; gl_Position = projectionMatrix * viewMatrix * q; }`,
    fragmentShader: NOISE + `uniform float time, up; varying vec2 u; varying vec3 w; varying float y; void main() { vec3 n = normalize(normalize(cross(dFdx(w), dFdy(w))) + .35 * vec3(fbm(w.zy * 1.6 + time) - .5, 0., fbm(w.zx * 1.6 - time) - .5)), V = normalize(cameraPosition - w); if (dot(n, V) < 0.) n = -n; float z = w.z;
float f = fbm(vec2(z * 1.5, u.x * 9. - time * 2.6)), g = fbm(vec2(z * 4.5, u.x * 26. - time * 5.)), crest = smoothstep(.40, .56, u.x) * (1. - .35 * smoothstep(.62, .8, u.x)), foot = smoothstep(.86, 1., u.x) + smoothstep(.12, .0, u.x); float foam = smoothstep(.62, .82, f * .75 + g * .45 + crest * .42 + foot * .5 - .1 + .30 * smoothstep(.75, .1, up));
vec3 deep = vec3(.03, .17, .19), thin = vec3(.13, .52, .48), c = mix(deep, thin, smoothstep(.1, 1., y / 3.) * .85); vec3 L = normalize(vec3(-17., 32., 15.)); c += pow(max(dot(reflect(-L, normalize(n + .5 * (g - .5))), V), 0.), 24.) * .8; c += .30 * pow(1. - max(dot(n, V), 0.), 3.); c = mix(c, vec3(.93, .97, .96) * (.72 + .35 * g + .12 * n.y), foam);
float back = smoothstep(.49, .38, u.x), a = mix(mix(.96, .20, back), mix(1., .45, back), foam) * smoothstep(0., .14, u.x) * smoothstep(0., .1, up); gl_FragColor = vec4(c, a); }` })); o.frustumCulled = false; o.renderOrder = 6; o.visible = false; return o;
}
// Water left on the sand behind the wave, sliding back. It thins out before the shoreline (the sines are shore() in terrain.js).
function wash() {
  const g = new THREE.PlaneGeometry(1, 1, 40, 30).rotateX(-Math.PI / 2), o = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { time: { value: 0 }, front: { value: 0 }, k: { value: 0 } }, vertexShader: 'varying vec3 w; void main() { vec4 q = modelMatrix * vec4(position, 1.); w = q.xyz; gl_Position = projectionMatrix * viewMatrix * q; }',
    fragmentShader: NOISE + `uniform float time, front, k; varying vec3 w; void main() { float b = w.x - front, f = fbm(w.xz * 1.1 + vec2(-time * 1.3, time * .1)), g = fbm(w.xz * 3.4 + vec2(-time * 2., 0.)), edge = smoothstep(-.2, 1.2, b + 1.4 * (f - .5)) * smoothstep(${WIDE}., ${WIDE * .72}, abs(w.z) + 3. * (f - .5)); float foam = smoothstep(.52, .62, f * .6 + g * .5 + .28 * smoothstep(3.5, 0., b) - .06); vec3 c = mix(vec3(.17, .45, .46), vec3(.95, .98, .97), foam); edge *= smoothstep(-.2, -2.6, w.x - sin(w.z * .22) - .4 * sin(w.z * .55 + 1.) + 1.2 * (g - .5)); gl_FragColor = vec4(c, edge * k * mix(.42 + .2 * smoothstep(5., 0., b), .95, foam) * smoothstep(17., 8., b * .8)); }` })); o.frustumCulled = false; o.renderOrder = 5; o.visible = false; return o;
}
// Foam and dark water around the body.
function pool() { const o = new THREE.Mesh(new THREE.PlaneGeometry(15, 15).rotateX(-Math.PI / 2), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { time: { value: 0 }, k: { value: 0 }, c: { value: new THREE.Vector2() } }, vertexShader: 'varying vec3 w; void main() { vec4 q = modelMatrix * vec4(position, 1.); w = q.xyz; gl_Position = projectionMatrix * viewMatrix * q; }', fragmentShader: NOISE + `uniform float time, k; uniform vec2 c; varying vec3 w; void main() { vec2 p = (w.xz - c) / vec2(5.2, 6.); float r = length(p), f = fbm(w.xz * 1.2 + time * .25), g = fbm(w.xz * 3.6 - time * .5), e = smoothstep(1.05, .55, r + .5 * (f - .5)), foam = smoothstep(.55, .72, g * .65 + f * .45 + .16 * sin(r * 16. - time * 4.) * smoothstep(1., .4, r)); gl_FragColor = vec4(mix(vec3(.03, .13, .15), vec3(.88, .95, .94), foam), e * k * mix(.72, .95, foam)); }` })); o.renderOrder = 4; o.visible = false; return o; }
// The water gun: a tube that bows upward, torn at the sides. front, back: how much of its length has left the mouth and how much has run out.
const BOW = .085, bow = t => BOW * 4 * t * (1 - t);
function jet() {
  const g = new THREE.CylinderGeometry(1, 1, 1, 18, 40, true).rotateX(Math.PI / 2).translate(0, 0, .5), o = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { time: { value: 0 }, front: { value: 0 }, back: { value: 0 }, len: { value: 1 } }, vertexShader: NOISE + `uniform float time, len; varying vec3 p, n, w; void main() { p = position; float t = position.z, r = mix(.20, .62, t) * (1. + .7 * (vn(vec2(t * len * 1.3 - time * 15., 3.)) - .5) + .5 * (vn(vec2(atan(position.y, position.x) * 1.5 + 9., t * len * 2.4 - time * 21.)) - .5));
vec4 q = modelMatrix * vec4(position.xy * r, t * len, 1.); q.y += ${BOW} * 4. * t * (1. - t) * len; w = q.xyz; n = normalize(mat3(modelMatrix) * vec3(position.xy, 0.)); gl_Position = projectionMatrix * viewMatrix * q; }`, fragmentShader: NOISE + `uniform float time, front, back, len; varying vec3 p, n, w; void main() { float t = p.z, l = t * len, a = p.x * 2.2 + p.y * 1.3, f = fbm(vec2(a * 1.6 + 4., l * .9 - time * 15.)), g = fbm(vec2(a * 5. + 9., l * 2.6 - time * 26.)), e = abs(dot(normalize(n), normalize(cameraPosition - w)));
float body = smoothstep(.30, .62, e * .85 + (f - .5) * 1.3 + (g - .5) * .7 - .12 * t), ends = smoothstep(front, front - .14, t + .25 * (g - .5)) * smoothstep(back - .02, back + .16, t + .25 * (g - .5) + .02); vec3 c = mix(vec3(.20, .60, .66), vec3(.95, 1., 1.), smoothstep(.40, .66, f * .55 + g * .45 + .10 * t + .22 * (1. - e))); gl_FragColor = vec4(c, body * ends * mix(.94, .72, t)); }` })); o.renderOrder = 7; o.frustumCulled = false; o.visible = false; return o;
}
export function createGod(scene, { gl, cam } = {}) {
  const o = new THREE.Group(), W = wave(), A = wash(), O = pool(), J = jet(), fx = createPuffs(scene, 420); o.visible = false; scene.add(o, W, A, O, J); const water = [W, A, O, J], focus = { x: 0, z: 0, k: 0, shake: 0 }, v = new THREE.Vector3(), q = new THREE.Vector3(), up = new THREE.Vector3(0, 1, 0);
  let bones = null, last = null, was = '', at = 0, since = 0, slam = false, stand = null, acc = 0, turned = 0, front = 0, back = 1, aim = null, high = 0, pics = []; const blend = createBlend(), dir = new THREE.Vector3();
  { const g = new THREE.SphereGeometry(1, 16, 10); g.setAttribute('color', new THREE.Uint8BufferAttribute(new Uint8Array(g.attributes.position.count * 4).fill(0).map((_, i) => [74, 82, 84, 255][i % 4]), 4, true)); stand = new THREE.Group(); for (const [x, y, z, a, b, c] of [[0, 2.2, -2, 5, 3, 5.5], [0, 3, 3, 2, 1.8, 2.4]]) { const m = new THREE.Mesh(g, TOON); m.position.set(x, y, z); m.scale.set(a, b, c); m.layers.set(1); stand.add(m); } o.add(stand); }
  o.rotation.y = FACE; o.scale.setScalar(SIZE);
  const put = ([src, c, n]) => { pics = [c, n]; const skin = real(c, n, { wet: .45, gain: 1.5 }), bone = real(c, n, { wet: .5, gain: 2.3 }), eye = real(c, n, { wet: .7, gain: 2.2 }), m = src; for (const k of [skin, bone, eye]) k.uniforms.waterY.value = 0; bones = {}; m.traverse(b => { if (b.isBone) { bones[b.name] = b;  } if (b.isMesh) { b.material = /teeth/.test(b.name) ? bone : /eyes/.test(b.name) ? eye : skin; b.frustumCulled = false; b.layers.set(1); } }); o.remove(stand); o.add(m); };
  const turn = (n, x, y, z) => { const b = bones[n]; b.rotation.set(x, y, z, 'YXZ'); };
  const hide = () => { if (!last) return; last = null; was = ''; o.visible = false; for (const m of water) m.visible = false; blend.reset(); turned = front = 0; back = 1; aim = null; high = 0; focus.k = focus.shake = 0; };
  const place = (n, x, y, z) => { o.updateMatrixWorld(true); return v.set(x, y, z).applyMatrix4(bones[n].matrixWorld); };
  function update(g, dt = 0, time = 0) {
    if (!g) { hide(); return fx.update(dt); } last = g; const s = g.state, u = part(g), T = time, fresh = s !== was || u < at; at = u; if (fresh) { was = s; slam = false; since = 0; } since += dt;
    const p = blend.step(godPose(s, u, T), dt, fresh), rise = p.rise, gx = g.x - p.push, bed = Math.min(-.35, h(gx, g.z)), breathe = .012 * S(T * 1.6);
    // water gun: the aim glides from one target to the next, the head follows it
    const to = g.aim && Number.isFinite(g.aim[0] + g.aim[1]) ? g.aim : [g.x - 14, g.z], wet = s === 'water'; if (wet) { const k = aim ? 1 - Math.exp(-60 * dt) : 1; aim ??= [...to]; aim[0] += (to[0] - aim[0]) * k; aim[1] += (to[1] - aim[1]) * k; high += ((g.aimY || 0) - high) * k; }
    let off = -turned; if (wet && bones) { q.copy(place('head', 0, 0, 4)); place('head', 0, 0, 0); off = headTurn(v.x, v.z, ...aim) - headTurn(v.x, v.z, q.x, q.z); } turned = clamp(turned + off * (1 - Math.exp(-(wet ? 9 : 5) * ease(since / .35) * dt)), -1.5, 1.1); // measured on the head itself, because tilting it also swings the beak
    o.visible = true; o.position.set(gx, bed + (rise - 1) * 7 * SIZE + .05 * S(T * 1.1), g.z); o.rotation.set(0, FACE, 0);
    if (bones) { turn('body', -p.lean + breathe, .02 * S(T * .7), .025 * S(T * .8)); turn('neck', p.x * .4, (p.y + turned) * .5, p.roll * .3); turn('head', p.x * .6 + p.lean * .6 - .03 * S(T * 2.1), (p.y + turned) * .5, p.roll * .7); turn('jaw', -.62 * (1 - p.jaw) + .03 * S(T * 31) * step(1.1, 1.3, p.jaw), 0, 0);
      for (const [k, a, d] of [['l', p.armL, 1], ['r', p.armR, -1]]) { turn('arm_' + k, -.55 * a, d * .1 * a, d * (.75 * a + .02 * S(T * 1.6))); turn('fore_' + k, -.25 * a, 0, -d * .25 * a); turn('hand_' + k, .55 * a, 0, -d * .15 * a); } }
    // water around it
    for (const m of water) m.material.uniforms.time.value = T; O.visible = true; O.position.set(gx + .3, .05, g.z); O.material.uniforms.c.value.set(gx + .6, g.z); O.material.uniforms.k.value = p.pool;
    acc += dt * 60; const beat = acc >= 1; if (beat) acc %= 1; const drip = s === 'arrive' ? 1 - .7 * u : s === 'leave' ? 1 : .12;
    if (beat && dt > 0) { if (Math.random() < drip) for (const d of [-1, 1]) fx.emit(gx - 1 + 3 * Math.random(), .2, g.z + d * (1.5 + 2.2 * Math.random()), 2, { color: '#e9f6f5', size: .3, grow: 2, life: .8, spread: .5, speed: .8, v: [0, 2.6, 0], g: 6, alpha: .75 }); if (s === 'arrive' || Math.random() < .25) fx.emit(gx + 2.5 * (Math.random() - .3), 2.6 * rise, g.z + (Math.random() - .5) * 5, 1, { color: '#dff1f0', size: .12, grow: 1, life: .7, g: 9, alpha: .7 }); }
    if (s === 'tsunami' && u >= SLAM && !slam) { slam = true; focus.shake = .5; for (const d of [-1, 1]) { if (bones) place(d > 0 ? 'hand_l' : 'hand_r', 0, 0, .5); else v.set(gx - 1.6, 0, g.z + d * 2.8); fx.emit(v.x, .3, v.z, 30, { color: '#eefaf8', size: .42, grow: 2, life: .9, spread: .9, speed: 2.6, v: [-1.5, 4.8, 0], g: 8, alpha: .9 }); } }
    // tsunami
    const on = s === 'tsunami' && u > SLAM; W.visible = A.visible = on; if (on) { const x = g.wave ?? mix(2, -19, clamp((u - .25) / .6)), k = swell(u); W.position.set(x, Math.max(0, h(x, 0)) - .05, 0); W.material.uniforms.up.value = k; W.material.uniforms.curl.value = step(.34, .5, u); A.material.uniforms.front.value = x - .6; A.material.uniforms.k.value = 1 - step(.84, 1, u); const w = Math.max(2, 7 - x); A.position.set((x + 7) / 2, 0, 0); A.scale.set(w + 3, 1, WIDE * 2); const p = A.geometry.attributes.position; for (let i = 0; i < p.count; i++) p.setY(i, Math.max(.02, h(A.position.x + p.getX(i) * A.scale.x, p.getZ(i) * A.scale.z) + .06)); p.needsUpdate = true; if (beat) for (let i = 0; i < 5; i++) { const z = (Math.random() * 2 - 1) * WIDE * .8; fx.emit(x - .9, HIGH * k * .8 + .1, z, 1, { color: '#f2fbfa', size: .34, grow: 2, life: .6, spread: .4, speed: 1.4, v: [-3.2, 1.6, 0], g: 7, alpha: .8 }); fx.emit(x - 1.2, .25, z, 1, { color: '#e6f4f2', size: .32, grow: 1.8, life: .5, spread: .4, v: [-3, 1.2, 0], g: 5, alpha: .8 }); } }
    // the jet: it shoots out, holds, and its tail runs out by itself whatever comes next
    const shoot = wet && u > SPRAY && u < END; if (shoot && back > 0) { front = back = 0; } if (shoot) front = jetFront(g.t, g.dur); else if (front) back += dt * 3.2; if (back > 1.3) { front = 0; back = 1; } J.visible = front > 0 && !!aim;
    if (J.visible) { if (bones) place('head', .1, -.8, 1.7); else v.set(g.x - 2.6, 2, g.z); q.set(aim[0], Math.max(0, h(aim[0], aim[1])) + .3 + high, aim[1]); J.position.copy(v); J.lookAt(q); const L = v.distanceTo(q), U = J.material.uniforms; U.len.value = L; U.front.value = front * 1.15; U.back.value = back > 0 ? back : -1; dir.subVectors(q, v).divideScalar(L);
      if (beat) { for (let i = 0; i < 2; i++) { const t = back + Math.random() * (Math.min(1, front) - back); if (t < 1 && t > .06) fx.emit(v.x + dir.x * L * t, v.y + (dir.y + bow(t)) * L, v.z + dir.z * L * t, 1, { color: '#eefafa', size: .13 + .16 * t, grow: 2.2, life: .4, spread: .16 + .2 * t, speed: .9, v: [dir.x * 7, 1.2 - 2 * t, dir.z * 7], g: 6, alpha: .7 }); }
        if (front > 1 && back < 1) { fx.emit(q.x, q.y, q.z, 3, { color: '#f1fbfa', size: .3, grow: 2.4, life: .5, spread: .35, speed: 3, v: [-1.4, 3, 0], g: 9, alpha: .85 }); fx.emit(q.x, q.y, q.z, 2, { color: '#d5efee', size: .16, grow: 1, life: .6, speed: 4, v: [0, 3.4, 0], g: 11 }); } } }
    fx.update(dt); focus.shake *= Math.exp(-5 * dt); focus.x = .2; focus.z = 0; focus.k = clamp(p.view);
  }
  // Uploads the pictures and builds the shaders, so that its first moment doesn't stutter. Draws nothing.
  async function warm() { for (const t of pics) gl.initTexture(t); await Promise.all([o, ...water, fx.mesh].map(m => gl.compileAsync(m, cam, scene))); }
  return { o, update, focus, load: () => loadGod().then(f => { if (!bones) { put(f); if (gl && cam) return warm(); } }), clear() { hide(); fx.clear(); }, get ready() { return !!bones; } };
}
