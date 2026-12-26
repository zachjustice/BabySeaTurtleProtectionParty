// Draws the simulation.
import * as THREE from '../lib/three.module.min.js';
import { clone } from '../lib/SkeletonUtils.js';
import { T_RIG, H_RIG, R_RIG, RC_RIG, gRig, posePerson, poseTurtle, poseGull, poseRaccoon } from './pose.js';
import { RangerMotion, TeenMotion } from './people.js';
import { TOON, GRASS, FLASH, PAINTED, SLOWED, SICK, baked, shadowMap, loadModel, loadPicture } from './paint.js';
import { h, shore } from './terrain.js';
import { createSignature, turtleRoom } from './signature.js';
import { createGear, styleOf } from './gear.js';
import { createFx, SWING } from './effects.js';
import { createGod, wideView } from './god.js';
import { createMecha } from './mecha.js';
const S = Math.sin, K = Math.cos, clamp = (v, a, b) => Math.min(b, Math.max(a, v)), mix = (a, b, t) => a + (b - a) * t, ease = x => { x = clamp(x, 0, 1); return x * x * (3 - 2 * x); }, mixA = (a, b, t) => a.map((v, i) => mix(v, b[i], t));
const ground = (x, z) => Math.max(h(x, z), -.04);
const FILES = ['level', 'ranger', 'turtle', 'raccoon', 'gull_fly', 'teen_cap', 'teen_long'];
const PALETTES = [['#8fbf9a', '#7aad8a', '#437f6e', '#6db095'], ['#9cc5a0', '#86b28d', '#4f8266', '#82b58c'], ['#86b9a4', '#70a591', '#387670', '#62a69a'], ['#a5c79a', '#90b586', '#5c8659', '#8db67f']];
const SANDC = ['#f1e3c2', '#e6d2a4', '#fbf2dc'];
const CALM = matchMedia('(prefers-reduced-motion:reduce)').matches; // no camera shake
const SCALE = { turtle: 1.3, ranger: 1.08, raccoon: 1.4, gull: 1.75, teen: 1.05 };
// true when the browser draws without a graphics chip
function noGpu() { const c = document.createElement('canvas').getContext('webgl2'), e = c?.getExtension('WEBGL_debug_renderer_info'), n = c ? c.getParameter(e ? e.UNMASKED_RENDERER_WEBGL : c.RENDERER) : ''; c?.getExtension('WEBGL_lose_context')?.loseContext(); return /swiftshader|llvmpipe|softpipe|basic render|software/i.test(n); }
const LIVE = 1, STILL = 2; // layers: moving and fixed shadow casters
export function grass() {
  const g = new THREE.ConeGeometry(.024, 1, 3, 2, true); g.translate(0, .5, 0); const p = g.attributes.position; for (let i = 0; i < p.count; i++) { const y = p.getY(i); p.setX(i, p.getX(i) + .38 * y * y); p.setY(i, y - .12 * y * y); } g.computeVertexNormals();
  let s = 21; const r = () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }, L = [];
  for (let i = 0; i < 70; i++) { const z = -26 + r() * 40; L.push([shore(z) - 20.5 - r() * 9, z, .8 + r() * .6, 14 + r() * 10 | 0]); } for (let i = 0; i < 34; i++) { const x = -21 + r() * 19; L.push([x, i % 2 ? -7.6 - r() * 3 : 7.3 + r() * 3.4, .7 + r() * .5, 13 + r() * 9 | 0]); }
  const m = new THREE.InstancedMesh(g, GRASS, L.reduce((a, l) => a + l[3], 0)), O = new THREE.Object3D(), C = ['#93a56f', '#a3ad72', '#7f9764', '#b9b27a', '#c9ba80'].map(c => new THREE.Color().setStyle(c, THREE.LinearSRGBColorSpace)); let k = 0;
  for (const [x, z, H, n] of L) for (let i = 0; i < n; i++) { const a = r() * 6.28, q = r() * .16 * H; O.position.set(x + K(a) * q, h(x, z) - .04, z + S(a) * q); O.rotation.set(0, -a + r() - .5, 0); O.scale.set(H * (.5 + r() * .9), H * (.6 + r() * .55), 1.2); O.updateMatrix(); m.setMatrixAt(k, O.matrix); m.setColorAt(k++, C[r() * 5 | 0]); } g.setAttribute('color', new THREE.Uint8BufferAttribute(new Uint8Array(p.count * 4).fill(255), 4, true)); m.layers.set(STILL); return m;
}

export async function createView(canvas, over, onProgress) {
  const soft = noGpu(), gl = new THREE.WebGLRenderer({ canvas, antialias: !soft, powerPreference: 'high-performance' }); gl.info.autoReset = false;
  const scene = new THREE.Scene(); scene.background = new THREE.Color('#f1ddb0'); scene.matrixWorldAutoUpdate = false;
  const cam = new THREE.PerspectiveCamera(24, 1, 1, 140); cam.layers.enable(LIVE); cam.layers.enable(STILL);
  // files
  const src = {}, pic = {}; let got = 0; const step = () => onProgress(++got / (FILES.length + 2));
  await Promise.all([...FILES.map(async n => { src[n] = await loadModel(`models/${n}.gltf.json`); step(); }), ...['ground', 'sea'].map(async n => { pic[n] = await loadPicture(`models/${n}.webp`); step(); })]);
  const sand = new THREE.PlaneGeometry(41, 41, 82, 41).rotateX(-Math.PI / 2).translate(-15.5, 0, -5.5), sp = sand.attributes.position; for (let i = 0; i < sp.count; i++) sp.setY(i, h(sp.getX(i), sp.getZ(i))); const beach = new THREE.Mesh(sand, baked(pic.ground, -36, -26, 41, 41, '.625, .664, .709')); beach.renderOrder = 2; scene.add(beach); // last, so covered pixels are skipped
  const level = src.level, sea = level.getObjectByName('sea'); sea.renderOrder = 1; sea.material = baked(pic.sea, -3, -26, 24, 41, '.64, .694, .74');
  level.traverse(o => { if (o.isMesh && o !== sea) { if (o.material.map) o.material = new THREE.MeshBasicMaterial({ map: o.material.map, transparent: true }); else { o.material = TOON; o.layers.set(STILL); } } }); scene.add(level, grass());
  const live = shadowMap(gl, soft ? 1024 : 2048, 14, LIVE, 'live'); scene.updateMatrixWorld(true); shadowMap(gl, Math.min(4096, gl.capabilities.maxTextureSize), 20, STILL, 'fixed')(scene, -13, -3);
  function actor(name, rig, s, home = scene) {
    const o = clone(src[name]), bones = {}, faces = {}; let body = null; const meshes = [];
    let skin = null; o.traverse(q => { if (q.isBone) bones[q.name] = q; if (q.isMesh) { q.frustumCulled = false; q.layers.set(LIVE); q.material = TOON; meshes.push(q); if (q.isSkinnedMesh) { if (skin && skin.bones.length === q.skeleton.bones.length) q.skeleton = skin; else skin = q.skeleton; } } });
    o.traverse(q => { const m = /^face_([a-z]+)$/.exec(q.name); if (m) faces[m[1]] = q; if (q.name === 'body' && !q.isBone) body = q; });
    const a = { o: new THREE.Group(), ch: o, faces, meshes, body, look: null }; o.position.set(0, 0, 0); a.o.add(o); a.o.scale.setScalar(s); o.userData = { rig, bones, world: {} };
    a.face = f => { if (a.look === f) return; a.look = f; for (const k in faces) faces[k].visible = k === f; }; a.flash = (on, look = TOON) => { const M = on ? FLASH : look; if (a.lit === M) return; a.lit = M; for (const m of meshes) m.material = M; };
    a.face(Object.keys(faces)[0]); home.add(a.o); return a;
  }
  const shade = {}, RGB = PALETTES.map(p => p.map(c => new THREE.Color(c).getHex())); function recolor(a, v) {
    if (!v) return; for (const m of a.meshes) { const key = m.geometry.uuid + v; if (!shade[key]) { const g = m.geometry.clone(), C = g.attributes.color.array; for (let i = 0; i < C.length; i += 4) { const t = RGB[0].findIndex(e => Math.abs((e >> 16) - C[i]) + Math.abs((e >> 8 & 255) - C[i + 1]) + Math.abs((e & 255) - C[i + 2]) < 5); if (t >= 0) { const e = RGB[v][t]; C[i] = e >> 16; C[i + 1] = e >> 8 & 255; C[i + 2] = e & 255; } } shade[key] = g; } m.geometry = shade[key]; }
  }
  const ranger = actor('ranger', R_RIG, SCALE.ranger), broom = ranger.ch.getObjectByName('broom'); let turtles = [], foes = new Map(), spare = { gull: [], raccoon: [], teen0: [], teen1: [] };
  // effects
  const dotG = new THREE.SphereGeometry(1, 7, 5), N = 360, bitsM = new THREE.InstancedMesh(dotG, new THREE.MeshBasicMaterial(), N), P = Array.from({ length: N }, () => ({ life: 0 })), D = new THREE.Object3D(); let pi = 0; const tints = {}, tint = c => tints[c] ??= new THREE.Color(c); bitsM.setColorAt(0, tint('#fff')); bitsM.count = 0; bitsM.frustumCulled = false; scene.add(bitsM);
  const puff = (x, y, z, n, o) => { for (let i = 0; i < n; i++) { const p = P[pi = (pi + 1) % N], a = Math.random() * 6.28, s = o.sp * (.4 + Math.random() * .6); Object.assign(p, { x, y, z, vx: K(a) * s, vz: S(a) * s, vy: (o.up ?? 1.5) * (.5 + Math.random()), g: o.g ?? 5, life: o.life ?? .5, max: o.life ?? .5, r: o.r * (.6 + Math.random() * .7), flat: o.flat ?? 1, c: tint(o.c[Math.floor(Math.random() * o.c.length)]) }); } };
  const star = (n, R, c) => { const s = new THREE.Shape(); for (let i = 0; i < n * 2; i++) { const a = i * Math.PI / n, r = i % 2 ? R * .5 : R * (.85 + .3 * ((i * 7) % 5) / 5); s[i ? 'lineTo' : 'moveTo'](K(a) * r, S(a) * r); } return new THREE.Mesh(new THREE.ShapeGeometry(s), new THREE.MeshBasicMaterial({ color: c, depthTest: false })); };
  const bursts = Array.from({ length: 5 }, () => { const g = new THREE.Group(), a = star(10, .62, '#fff6dc'), b = star(10, .4, '#ecc05a'); a.renderOrder = 8; b.renderOrder = 9; g.add(a, b); g.visible = false; g.life = 0; scene.add(g); return g; });
  const rings = Array.from({ length: 10 }, () => { const m = new THREE.Mesh(new THREE.RingGeometry(.86, 1, 40), new THREE.MeshBasicMaterial({ color: '#fffaf0', transparent: true, depthWrite: false })); m.rotation.x = -Math.PI / 2; m.visible = false; m.life = 0; scene.add(m); return m; });
  const ringAt = (x, y, z, R, life, c = '#fffaf0') => { const m = rings.find(q => q.life <= 0) || rings[0]; m.position.set(x, y, z); m.R = R; m.life = m.max = life; m.material.color.set(c); m.visible = true; };
  const arcG = (() => { const p = [], u = [], ix = [], n = 24; for (let i = 0; i <= n; i++) { const t = i / n; p.push(0, 0, 0, 0, 0, 0); u.push(t, 0, t, 1); if (i < n) { const a = i * 2; ix.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); } } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setIndex(ix); return g; })(), arcs = [arcG, arcG.clone()].map((g, i) => { const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ color: '#fffaf0', transparent: true, opacity: .8, side: THREE.DoubleSide, depthWrite: false })); m.frustumCulled = false; m.visible = false; m.renderOrder = -i; scene.add(m); return m; });
  const MARK = 1400, marks = new THREE.InstancedMesh(new THREE.CircleGeometry(1, 6).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: '#d3b98a', transparent: true, opacity: .75, depthWrite: false }), MARK); marks.frustumCulled = false; marks.renderOrder = 1; let mi = 0; marks.count = 0; scene.add(marks);
  const mark = (x, z, a, l, w) => { D.position.set(x, h(x, z) + .02, z); D.rotation.set(0, a, 0); D.scale.set(l, 1, w); D.updateMatrix(); marks.setMatrixAt(mi, D.matrix); marks.instanceMatrix.addUpdateRange(mi * 16, 16); marks.count = Math.max(marks.count, mi + 1); mi = (mi + 1) % MARK; marks.instanceMatrix.needsUpdate = true; };
  const drops = [0, 1, 2].map(() => { const m = new THREE.Mesh(new THREE.CircleGeometry(1, 32), new THREE.MeshBasicMaterial({ color: '#4a4538', transparent: true, opacity: .3, depthWrite: false })); m.rotation.x = -Math.PI / 2; m.visible = false; m.renderOrder = 2; scene.add(m); return m; });
  const fx = createFx({ scene, cam, ground, puff, ringAt }), gear = createGear({ scene, gl, cam, ground, puff, ringAt, fx, ranger, broom, scale: SCALE.ranger }), sig = createSignature({ scene, cam, ground, ranger, broom }); let game = null, ghostT = 0, far = 1; const dazed = new Float32Array(48);
  // the Buster Sword's cuts leave a trail behind the real blade. True while one is going on.
  const bA = new THREE.Vector3(), bB = new THREE.Vector3(), SPARK = ['#2b2326', '#ff5a2a', '#ffb03a']; let landed = null;
  // everyone the Buster Sword's fangs must not bite
  const AWAY = new Set(['nest', 'held', 'lost']), onSand = s => [s.ranger, ...s.turtles.filter(t => !AWAY.has(t.state)).map(turtleRoom)];
  function blade(s, dt, time) {
    const p = s.ranger, a = p.act, G = a?.k === 'swat' && a.id === 'buster' && !under ? gear.grip(s) : null; if (!G) { fx.ribbon.draw(time, ground); return false; }
    const W = s.arms.moves().swat, end = W.style === 'spin', q = a.t; if (dt > 0 && q > (end ? .05 : W.from - .02) && q < W.to + (end ? .06 : .05)) {
      gear.blade(G, bA, bB); fx.ribbon.add(bA, bB, time, end ? .24 : .17, a, W.reach, p.x, p.z); const k = Math.min(1, dt * 60), dx = bB.x - bA.x, dz = bB.z - bA.z, x = bB.x + dx * .3, z = bB.z + dz * .3, y = ground(x, z) + .06;
      if (end) { puff(x, y, z, Math.round(5 * k), { sp: 2.6, up: 2.4, r: .1, life: .5, c: SANDC }); puff(bB.x, bB.y, bB.z, Math.round(2 * k), { sp: 3.2, up: 1.6, r: .055, life: .32, c: SPARK }); } else if (bB.y - ground(bB.x, bB.z) < .7) puff(x, y, z, Math.round(4 * k), { sp: 2.2, up: 2, r: .085, life: .42, c: SANDC });
    }
    if (end && q > .29 && landed !== a) { landed = a; const y = ground(p.x, p.z) + .14; ringAt(p.x, y, p.z, W.reach * .8, .34); sig.fangs(p.x, p.z, W.reach * .68, onSand(s)); puff(p.x, y, p.z, 16, { sp: 4.6, up: 1.5, r: .11, life: .5, c: SANDC }); shake = Math.max(shake, .2); }
    fx.ribbon.draw(time, ground); return true;
  }
  // the trail of a swing: the real reach and angle of the weapon in hand
  function trail(s, dt, time) {
    if (blade(s, dt, time)) { arcs[0].visible = arcs[1].visible = false; return; }
    const p = s.ranger, act = under ? null : p.act, Q = act && s.arms.of(act), W = Q, id = s.arms.now?.id || 'broom', [color, glow, wide] = SWING[id] || SWING.broom, flat = !!W && (!!W.reach || W.style === 'cut'), reach = W?.reach || 2.7, half = W?.half || 1.4, end = !act ? 0 : flat ? W.to + .07 : Q.hit + .14, on = act && (flat || Q.radius) && (flat ? act.t > W.from && act.t < end : (id !== 'broom' || Q.big) && act.t > Q.hit * .35 && act.t < end);
    arcs[0].visible = !!on; arcs[1].visible = !!on && (!!glow || !!Q.big); if (!on) return; const u = flat ? ease((act.t - W.from) / W.sweep) : clamp((act.t - Q.hit * .35) / (Q.hit * .65), 0, 1) ** 2, sd = act.side, y = ground(p.x, p.z) + .95 + (p.y || 0), r1 = flat ? reach : Q.ahead + .75;
    for (const [m, k, r, lift] of [[arcs[0], wide, r1, 0], [arcs[1], wide * 1.7, r1 * 1.02, -.03]]) { if (!m.visible) continue; const pos = m.geometry.attributes.position; m.material.color.set(m === arcs[0] ? color : glow || '#ecc05a'); m.material.opacity = (m === arcs[0] ? .75 : .5) * (1 - ease((act.t - end + .1) / .1));
      for (let i = 0; i <= 24; i++) { const v = i / 24, r0 = r - mix(.05, .8 * Math.min(k, r / 1.2), v); for (const [j, q] of [[i * 2, r0], [i * 2 + 1, r]]) { if (flat) { const a = p.yaw + sd * mix(-half, half, u * v); pos.setXYZ(j, p.x + S(a) * q, y + lift, p.z + K(a) * q); } else { const a = mix(2.3, -.28, u * v), f = K(a) * q; pos.setXYZ(j, p.x + S(p.yaw) * f, y + .1 + S(a) * q * .82, p.z + K(p.yaw) * f + lift); } } } pos.needsUpdate = true; }
  }
  const lunge = a => game.arms.of(a)?.lunge; // a cut that carries the ranger forward
  // ranger
  let move = new RangerMotion(SCALE.ranger), faceHold = 0;
  let under = false; // in the mecha
  // js/god.js and js/mecha.js, loaded once the player owns one. Until then they draw a stand-in.
  const god = createGod(scene, { gl, cam }), suit = createMecha(scene, { gl, cam }), suitAt = {}, fetched = {};
  const fetchFor = (id, m) => { if (fetched[id] || !game.powers?.lv(id)) return; fetched[id] = true; m.load().then(() => { m.o.traverse(o => { for (const u of Object.values(o.material?.uniforms || {})) if (u.value?.isTexture && u.value.image) gl.initTexture(u.value); }); return gl.compileAsync(m.o, cam, scene); }).catch(() => { fetched[id] = false; }); };
  function drawSuit(m, dt, time) { under = !!m; if (m) { Object.assign(suitAt, m); suitAt.aim = Math.atan2(m.aim[0] - m.x, m.aim[1] - m.z); suitAt.range = Math.hypot(m.aim[0] - m.x, m.aim[1] - m.z); suitAt.gun = game.t - m.gun < .15; suitAt.rocketT = game.t - m.rocketT; } suit.update(m ? suitAt : null, dt, time); }
  function poseRanger(p, dt, t, C, won) {
    const G = gear.grip(game), m = move.pose(p, dt, t, { ...C, now: p.act && game.arms.of(p.act) }, G), bar = m.bar; if (m.shout) faceHold = .25; else faceHold -= dt; ranger.face(faceHold > 0 ? 'shout' : won ? 'happy' : 'smile');
    posePerson(ranger.ch, m.pose, bar); const len = Math.hypot(...bar.d); broom.position.set(...bar.a); broom.quaternion.setFromUnitVectors(new THREE.Vector3(0, -1, 0), new THREE.Vector3(...bar.d).divideScalar(len));
    gear.hold(G, bar, dt); ranger.o.position.set(p.x, ground(p.x, p.z) + (p.y || 0) + (m.lift || 0), p.z); ranger.o.rotation.y = p.yaw + m.spin; ranger.o.visible = !under; const cut = p.act && lunge(p.act), rush = cut && p.act.t >= cut.from && p.act.t <= cut.to; if ((rush || p.dashT > 0 || p.air?.dive) && !under) { if ((ghostT -= dt) <= 0) { ghostT = .045; ranger.o.updateMatrixWorld(true); sig.ghost(p.x, p.z, G?.name === 'ninja' ? '#19c8ee' : p.dashT > 0 ? '#fff3d0' : '#f7a23b'); } } else ghostT = 0; if ((p.dashT > 0 || rush) && dt > 0) { const v = Math.hypot(p.vx, p.vz) || 1, x = rush ? S(p.yaw) : p.vx / v, z = rush ? K(p.yaw) : p.vz / v; for (let i = 0; i < 2; i++) { const q = (Math.random() - .5) * .8; fx.streak(p.x - x * .7 + z * q, ground(p.x, p.z) + .25 + Math.random() * 1.4, p.z - z * .7 - x * q, Math.atan2(x, z), 1.6 + Math.random()); } if (Math.random() < dt * 30) fx.dust(p.x, p.z, 1, 1.3); } if (m.landed) puff(p.x, ground(p.x, p.z) + .04, p.z, 3, { sp: 1.1, up: .7, r: .05, life: .35, c: SANDC }); return bar;
  }
  // everyone else
  function drawTurtle(t, a, dt, time) {
    const o = a.o; o.visible = t.state !== 'nest' && (t.state !== 'lost' || !!t.by) && !(t.state === 'sea' && t.t > 7) && seen(t.x, t.z); if (!o.visible) { if (a.step != null) a.step = t.dist; return; } const born = t.state === 'crawl' && t.t < .5 && t.dist < .3 ? ease(t.t / .5) : 1; let sc = SCALE.turtle * born, y = ground(t.x, t.z) + t.y, rx = 0, rz = 0, ph = t.dist * 13, look = [0, 0], swim = false, tilt = .25, face = 'open', lift = .14;
    const w = time * 26 + t.id;
    if (t.state === 'block') { face = 'sad'; ph = time * 9 + t.id; look = [.32 * S(time * 5 + t.id), -.12]; rz = .05 * S(w); tilt = .7; }
    else if (t.state === 'held' || t.state === 'lost') { face = 'sad'; ph = time * 20; tilt = 1.2; swim = true; lift = .4; if (t.by?.kind === 'gull') { rz = .55 * S(time * 21); rx = .28 * S(time * 17); look = [.4 * S(time * 21 + 1), 0]; } else { rz = .12 * S(time * 14); look = [.3 * S(time * 8), 0]; } }
    else if (t.state === 'fall') { face = 'sad'; ph = time * 18; swim = true; rz = .3 * S(time * 12); } else if (t.state === 'dizzy') { face = 'sad'; ph = 0; look = [.45 * S(time * 11), 0, .2 * K(time * 11)]; }
    else if (t.state === 'sea') { face = 'happy'; swim = true; tilt = 1; y = .0 + .03 * S(time * 3 + t.id) - ease((t.t - 5) / 2) * .4; ph = time * 5 + t.id; }
    else { look = [.12 * S(t.dist * 4 + t.id), 0]; if (t.boost > 0) { face = 'happy'; } }
    if (t.state === 'crawl' && t.jetT > 0) { face = 'happy'; swim = true; tilt = 1; lift = .05; ph = time * 5; rx = -.2; y += .2 + .02 * S(w); if (Math.random() < dt * 25) puff(t.x - S(t.yaw) * .6, y + .1, t.z - K(t.yaw) * .6, 1, { sp: .5, up: .6, g: -.5, life: .5, r: .08, c: ['#fff6dc', '#dcd3c0'] }); } else if (t.state === 'crawl' && t.sprintT > 0) { tilt = 1; rx = -.05 * Math.abs(S(ph)); if (Math.random() < dt * 22) fx.dust(t.x - S(t.yaw) * .4, t.z - K(t.yaw) * .4, 1, 1.1); }
    a.face(face); poseTurtle(a.ch, { phase: ph, look, tilt, swim, lift }); o.scale.setScalar(sc); const off = a.off ??= [0, 0, 0], gull = t.by?.kind === 'gull' && foes.get(t.by); if (gull) { const jaw = gull.ch.userData.bones.jaw; gull.o.updateMatrixWorld(true); tmp.set(0, -.05, .13); jaw.localToWorld(tmp); const q = t.by.yaw, to = [tmp.x + S(q) * .3 - t.x, Math.max(tmp.y - .2, ground(t.x, t.z)) - y, tmp.z + K(q) * .3 - t.z]; if (a.by !== t.by) { a.by = t.by; const l = a.lp || [t.x, y, t.z], n = [t.x, y, t.z]; a.er = to.map((v, i) => l[i] - n[i] - v); } a.er = a.er.map(v => v * Math.exp(-10 * dt)); to.forEach((v, i) => { off[i] = v + a.er[i]; }); } else { a.by = null; for (let i = 0; i < 3; i++) off[i] *= Math.exp(-12 * dt); } o.position.set(t.x + off[0], y + off[1], t.z + off[2]); a.lp = o.position.toArray(); o.rotation.set(rx, t.yaw, rz, 'YXZ');
    if (t.state === 'crawl') { a.step = (a.step ?? 0); if (t.dist - a.step > .19) { a.step = t.dist; a.odd = !a.odd; const s = a.odd ? 1 : -1, c = K(t.yaw), q = S(t.yaw); mark(t.x + c * s * .25 - q * .1, t.z - q * s * .25 - c * .1, t.yaw + Math.PI / 2 + s * .7, .11, .032); } }
  }
  function drawFoe(f, a, dt, time, C) {
    const o = a.o; const slow = f.slowT > 0 || f.fullT > 0, wet = f.slowT > 0 && (f.slow < .5 || game.powers?.lv?.('turret') === 1); /* full snacks and other turrets slow too, without paint */ const ill = sick.has(f), struck = (f.state === 'stun' || f.state === 'flinch') && f.t < .1; /* small hits never hide a tint */ const look = ill ? SICK : wet ? PAINTED : slow && !f.safe ? SLOWED : TOON; a.flash(f.flash > 0 && (struck || look === TOON), look); const gy = ground(f.x, f.z), daze = f.stunT > 0, eat = f.state === 'eat'; if (wet && Math.random() < dt * 7) puff(f.x, gy + (f.kind === 'teen' ? .9 : f.kind === 'gull' ? f.y : .5), f.z, 1, { sp: .35, up: .2, r: .055, life: .5, c: ['#8a63a8', '#b08acb'] });
    else if (slow && !wet && !f.safe && Math.random() < dt * 5) puff(f.x, gy + (f.kind === 'gull' ? f.y : .12), f.z, 1, { sp: .7, up: .3, g: -.3, r: .08, life: .55, c: ['#b9cbe6', '#e6eefc'] });
    if (ill && Math.random() < dt * 11) puff(f.x + (Math.random() - .5) * .5, gy + (f.kind === 'gull' ? f.y + .3 : .9), f.z + (Math.random() - .5) * .5, 1, { sp: .25, up: 1.1, g: -.9, r: .085, life: .75, c: ['#8fd14f', '#b6e86a', '#5fa83a'] });
    if (f.kind === 'gull') {
      // wing spread on the downstroke, folded on the upstroke
      const hold = !!f.held, stun = f.state === 'stun' || f.state === 'flinch' || (f.state === 'flee' && f.t < .5) || daze, dive = f.state === 'dive', u = dive ? clamp(f.t / C.dive, 0, 1) : 0, peck = dive ? ease((u - .78) / .22) : f.state === 'hold' ? 1 - ease(f.t / .35) : 0, brake = dive ? ease(u / .3) * (1 - peck) : 0;
      const k = 1 - Math.exp(-9 * dt), g = a.g ??= { rate: 10, amp: .6, pitch: -.05, legs: 0, sweep: 0, ph: f.id * 2 }, want = eat ? [9, .1, .3 + .3 * Math.max(0, S(time * 9 + f.id)), 1, 0] : stun ? [24, .5, 0, .6, 0] : dive ? [mix(11, 19, ease(u / .35)), .82, mix(-.1, -.62, brake) + peck * .72, ease((u - .15) / .4), .42 * brake] : f.state === 'hold' ? [17, .66, mix(-.02, .7, peck), .55, .12] : f.held || f.state === 'flee' ? [15, .85, -.22, .15, .1] : [10, .62, -.02, 0, 0];
      ['rate', 'amp', 'pitch', 'legs', 'sweep'].forEach((n, i) => { g[n] += (want[i] - g[n]) * (n === 'pitch' && peck > 0 ? 1 - Math.exp(-20 * dt) : k); }); g.ph += g.rate * dt;
      const glide = f.state === 'in' ? ease(S(g.ph * .16 + f.id) * 2 - .6) : 0, amp = g.amp * (1 - glide * .92), q = g.ph + .4 * S(g.ph), T = f.state === 'stun' ? f.t : f.state === 'flee' ? .45 + f.t : 0, spin = stun && !daze && f.state !== 'flinch' ? 6.283 * ease(T / .95) : 0, dn = Math.max(0, S(q)), up = Math.max(0, -S(q)); a.face(stun ? 'stun' : 'open');
      poseGull(a.ch, { fly: true, open: hold || stun || (dive && u > .7), flap: .16 + amp * K(q), flap2: -.06 + (.12 * dn - .85 * up) * amp, flap3: -.05 + (.3 * dn - .75 * up) * amp, sweep: g.sweep * (.4 + K(q) * -.6), legs: g.legs, ...(eat && { flap: -.42, flap2: -.35, flap3: .1, sweep: 1.15, open: S(time * 9 + f.id) > .3 }), look: (() => { const e = hold && f.state !== 'gone' ? 1 : 0, w = g.shake = mix(g.shake ?? 0, e, 1 - Math.exp(-7 * dt)); return [.35 * S(time * 21) * (1 - peck) * w, mix(clamp(.2 - g.pitch * .9, -.2, .7), .3, w)]; })() });
      const bob = -.075 * amp * K(q) * (1 - peck); o.position.set(f.x + (hold ? .08 * S(time * 21) * (1 - peck) : 0), gy + (eat ? Math.max(f.y, .525) : f.y) - .3 * SCALE.gull + (eat ? 0 : bob), f.z); o.rotation.set(stun ? S(T * 20) * .5 * (1 - ease((T - .6) / .35)) + g.pitch * ease((T - .6) / .35) : g.pitch + (dn - up) * .05 * amp, f.yaw, stun ? spin : hold ? .2 * S(time * 21) * (1 - peck) : 0, 'YXZ');
      if (dive && u > .55 && dn > .9 && !g.gust) { g.gust = true; puff(f.x, gy + .05, f.z, 5, { sp: 2.6, up: .5, r: .06, life: .4, c: SANDC }); } if (dn < .3) g.gust = false;
    } else if (f.kind === 'raccoon') {
      const hold = !!f.held, warn = f.state === 'warn', stun = f.state === 'stun' || f.state === 'flinch' || daze, step = S(f.dist * 5.2); a.face(hold || eat ? 'grin' : 'open');
      poseRaccoon(a.ch, eat ? { step: 0, lean: .5, bob: -.03, look: [0, .1 + .12 * S(time * 13)], armL: [.09, .42 + .08 * S(time * 13), .33], armR: [-.09, .42 + .08 * S(time * 13), .33], wag: S(time * 4) } : stun ? { armL: [.36, .55, .1], armR: [-.36, .55, .1], look: [.4 * S(daze ? time * 7 : f.t * 30), -.2], step: .4, lean: -.35 } : hold ? { step, bob: .02 * Math.abs(K(f.dist * 5.2)), look: [0, 0, .06 * step], armL: [.225, .79, .1], armR: [-.225, .79, .1], pole: [1, -.3, .2], wag: step } : warn ? { step: 0, lean: .75, bob: -.09, look: [0, -.35], armL: [.24, .5, .2], armR: [-.24, .5, .2], wag: 2.5 * S(time * 22) } : { step, lean: .42, bob: .03 * Math.abs(K(f.dist * 5.2)), look: [0, -.3], armL: [.17, .3 + .07 * step, .28 + .1 * step], armR: [-.17, .3 - .07 * step, .28 - .1 * step], wag: step });
      o.position.set(f.x, gy + (stun && !daze ? .35 * S(Math.min(1, f.t / .4) * Math.PI) : 0), f.z); o.rotation.set(0, f.yaw, hold ? -.12 * f.dir : 0, 'YXZ');
    } else {
      const m = (a.m ??= new TeenMotion(SCALE.teen, f.look === 0)).pose(f, dt, time); a.face(m.face); posePerson(a.ch, m.pose);
      o.position.set(f.x, gy - (f.look ? .038 : 0) + (f.state === 'stun' ? .26 : f.state === 'flinch' ? .1 : 0) * S(clamp(f.t / .32, 0, 1) * Math.PI), f.z); o.rotation.set(0, m.yaw, 0);
    }
  }
  const kindKey = f => f.kind === 'teen' ? 'teen' + f.look : f.kind, make = f => f.kind === 'gull' ? actor('gull_fly', gRig(true), SCALE.gull) : f.kind === 'raccoon' ? actor('raccoon', RC_RIG, SCALE.raccoon) : actor(f.look ? 'teen_long' : 'teen_cap', H_RIG, SCALE.teen);
  // events from the rules
  // sick: enemies that ate poison. paints: hits from the paint gun or a paint turret.
  const sick = new WeakSet(), paints = e => e.src === 'paintgun' || e.src === 'turret' && game?.powers?.lv?.('turret') === 1, splash = (e, y, n) => { fx.paint(e.x, y, e.z, n); if (y - ground(e.x, e.z) < 1.4) fx.splat(e.x, e.z, .3); };
  function event(e) {
    if (e.k === 'fire' && e.src === 'mecha') return; // it draws its own
    if (e.k === 'hit' && e.light) { const y = ground(e.x, e.z) + (e.kind === 'gull' ? e.y : e.kind === 'raccoon' ? .8 : 1.1); if (paints(e)) splash(e, y, 6); else fx.flash(e.x, y, e.z, .7); }
    else if (e.k === 'hit') { const b = bursts.find(q => q.life <= 0) || bursts[0]; b.position.set(e.x, ground(e.x, e.z) + (e.kind === 'gull' ? e.y : e.kind === 'raccoon' ? .8 : 1.1), e.z); b.life = .13; b.k = e.heavy ? .95 : .62; b.rotation.z = Math.random() * 6; puff(b.position.x, b.position.y, b.position.z, e.heavy ? 14 : 7, e.kind === 'gull' ? { sp: 3, up: 1.6, g: 2.2, life: .9, r: .075, flat: .35, c: ['#f6f3ea', '#dfe3e2', '#a7b1b6'] } : { sp: 3.4, up: 2, r: .07, c: SANDC }); shake = Math.max(shake, e.heavy ? .34 : .1); if (paints(e)) splash(e, b.position.y, 8); }
    if (e.k === 'eat' && e.poison) { let best = null, d = 2; for (const f of game?.foes || []) { const q = Math.hypot(f.x - e.x, f.z - e.z); if (f.kind === e.kind && f.state === 'eat' && q < d) { d = q; best = f; } } if (best) sick.add(best); }
    if (e.k === 'slam') { const y = ground(e.x, e.z) + .05, id = game?.arms.now?.id || 'broom', R = (e.r ?? 1.85) + .1, big = id === 'buster' ? 2 : id === 'hammer' ? 1 : 0; ringAt(e.x, y, e.z, R, .34); puff(e.x, y, e.z, 18 + big * 8, { sp: 4.6 + big, up: 1.5 + big * .7, r: .11 + big * .02, life: .5, c: SANDC }); shake = Math.max(shake, .16 + big * .12); if (big === 1) { fx.water(e.x, y + .1, e.z, 26, 1.5); ringAt(e.x, y + .12, e.z, R * 1.15, .55, '#3fb5c4'); } if (big) { if (big === 1) fx.crack(e.x, e.z, R); ringAt(e.x, y + .02, e.z, R * 1.35, .5, big > 1 ? '#e8322a' : '#ffffff'); if (big > 1) { ringAt(e.x, y + .35, e.z, R, .26, '#fff4d2'); fx.flash(e.x, y + .3, e.z, 3); } } }
    if (e.k === 'fire') { const mine = e.src === game?.arms.now?.id && !game.powers?.mecha, st = styleOf(e.src || ''); if (mine && st === 'aim') { gear.tip(tmp); fx.flash(tmp.x, tmp.y, tmp.z, e.src === 'rocket' ? 1.35 : e.src === 'paintgun' ? .4 : .6); if (e.src === 'paintgun') fx.paint(tmp.x, tmp.y, tmp.z, 2); if (e.src === 'rocket') { puff(p0.x, ground(p0.x, p0.z) + 1.4, p0.z, 8, { sp: 1.8, up: .8, g: -.6, r: .16, life: .7, c: ['#fff6dc', '#dcd3c0', '#b3a995'] }); shake = Math.max(shake, .14); } } else if (!mine && st !== 'throw') { if (!gear.origin(e.src, e.x, e.z, tmp)) tmp.set(e.x, ground(e.x, e.z) + (e.y ?? 1), e.z); fx.flash(tmp.x, tmp.y, tmp.z, .5); } }
    if (e.k === 'shotend' && e.kind === 'paint' && !e.hit) splash(e, ground(e.x, e.z) + (e.y ?? .5), 4); // a hit makes its own
    if (e.k === 'boom' && styleOf(e.src || '') === 'swing') { const y = ground(e.x, e.z) + .06; ringAt(e.x, y, e.z, e.r, .5, '#e8322a'); ringAt(e.x, y + .15, e.z, e.r * .82, .42, '#ffb03a'); if (e.src === 'buster') sig.fangs(e.x, e.z, e.r * .6, onSand(game)); puff(e.x, y, e.z, 20, { sp: e.r * 2.2, up: 1.6, r: .12, life: .55, c: SANDC }); shake = Math.max(shake, .4); }
    else if (e.k === 'boom') { fx.boom(e.x, e.z, e.r || 2, e.src); shake = Math.max(shake, e.src === 'fireball' ? .16 : .42); }
    if (e.k === 'horn') { gear.horn(game?.t ?? 0); fx.horn(e.x, e.z, e.r || 3); shake = Math.max(shake, .08); }
    if (e.k === 'hit' && e.src === 'ninja') sig.slash(e.x, ground(e.x, e.z) + (e.kind === 'gull' ? e.y : .9), e.z);
    if (e.k === 'crash') { fx.dust(e.x, e.z, 8, 1.6); fx.water(e.x, ground(e.x, e.z) + .6, e.z, 6, .8); ringAt(e.x, ground(e.x, e.z) + .5, e.z, .9, .25, '#ecc05a'); }
    if (e.k === 'warn') { const y = ground(e.x, e.z) + (e.kind === 'gull' ? e.y + .5 : 1.25); fx.flash(e.x, y, e.z, 1.1); ringAt(e.x, ground(e.x, e.z) + .05, e.z, .8, .35); }
    if (e.k === 'swing' && e.big) { fx.dust(p0.x, p0.z, 8, 1.5); }
    if (e.k === 'dashattack') { const y = ground(p0.x, p0.z), a = game.ranger.yaw; ringAt(p0.x, y + .05, p0.z, 1.1, .22, '#ecc05a'); for (let i = 0; i < 6; i++) fx.streak(p0.x + (Math.random() - .5), y + .4 + Math.random() * 1.1, p0.z + (Math.random() - .5), a, 2 + Math.random() * 1.4); fx.dust(p0.x, p0.z, 12, 1.9); }
    if (e.k === 'jumpattack') fx.flash(p0.x, ground(p0.x, p0.z) + 2.6, p0.z, 1.4);
    if (e.k === 'dash') { fx.dust(p0.x, p0.z, 10, 1.7); ringAt(p0.x, ground(p0.x, p0.z) + .05, p0.z, .9, .25); }
    if (e.k === 'jump') { fx.dust(p0.x, p0.z, 10, 1.6); }
    if (e.k === 'land' && !e.attack) { const y = ground(e.x, e.z) + .05; ringAt(e.x, y, e.z, e.r, .26); fx.dust(e.x, e.z, 14, 2); shake = Math.max(shake, .08); }
    if (e.k === 'land' && e.attack) { const y = ground(e.x, e.z) + .05, R = e.r || 2; fx.crack(e.x, e.z, R); ringAt(e.x, y, e.z, R, .36); ringAt(e.x, y + .2, e.z, R * .8, .26, '#ecc05a'); puff(e.x, y, e.z, 26, { sp: 5.5, up: 2.2, r: .13, life: .55, c: SANDC }); shake = Math.max(shake, .36); }
    if (e.k === 'bite') { const y = ground(e.x, e.z) + .9; fx.flash(e.x, y, e.z, 2); puff(e.x, y, e.z, 8, { sp: 2.6, up: 1.6, r: .06, life: .4, c: ['#ffffff', '#c14d38', '#ecc05a'] }); }
    if (e.k === 'god' && e.state === 'tsunami') shake = Math.max(shake, .5);

    if (e.k === 'saved') { for (const [d, R] of [[0, .9], [.0, 1.5]]) ringAt(e.x + .4, .05, e.z, R, .7 + R * .2); puff(e.x + .3, .1, e.z, 12, { sp: 1.8, up: 2.6, r: .06, life: .6, c: ['#ffffff', '#cfe9ee', '#a9d2c6'] }); }
    if (e.k === 'lost') notes.push({ x: e.x, z: e.z, y: e.y || 0, t: 1.3 });
    if (e.k === 'grab' || e.k === 'bump' || e.k === 'hatch') puff(e.x, ground(e.x, e.z) + .08, e.z, 7, { sp: 1.6, up: 1.1, r: .07, c: SANDC });
  }
  // camera
  const p0 = { x: 0, z: 0 }, eye = new THREE.Vector3(-9, 0, 0), dir = new THREE.Vector3(), tmp = new THREE.Vector3(); let shake = 0, W = 1, H = 1, scale = 1, q = 1;
  // pixel cap; pace() lowers scale further
  function resize() { W = canvas.clientWidth; H = canvas.clientHeight; if (!W || !H) return; const full = Math.min(2, devicePixelRatio || 1); gl.setPixelRatio(Math.min(full, Math.sqrt((soft ? 5e5 : 4e6) / (W * H))) * scale); gl.setSize(W, H, false); q = full; for (const c of tags) c.at = ''; cam.aspect = W / H; cam.setViewOffset(W, H, 0, -H * .05, W, H); }
  const seen = (x, z) => { tmp.set(x, .5, z).project(cam); return Math.abs(tmp.x) < 1.25 && Math.abs(tmp.y) < 1.3; }; // margin for shadows
  const project = (x, y, z) => { tmp.set(x, y, z).project(cam); return [(tmp.x + 1) * W / 2, (1 - tmp.y) * H / 2]; };
  const ray = new THREE.Raycaster(), plane = new THREE.Plane(new THREE.Vector3(0, 1, 0), 0), hit = new THREE.Vector3(), ndc = new THREE.Vector2();
  function aim(mx, my) { ndc.set(mx / W * 2 - 1, 1 - my / H * 2); ray.setFromCamera(ndc, cam); plane.constant = -.75; return ray.ray.intersectPlane(plane, hit) ? [hit.x, hit.z] : [0, 0]; }
  function camera(s, dt, snap, real) {
    const p = s.ranger, tx = clamp(p.x * .6 - 3.4, -12.8, -4.2), tz = clamp(p.z * .42 - .2, -2.4, 2.4), k = snap ? 1 : 1 - Math.exp(-3.2 * dt), G = s.powers?.god, wide = wideView(G) ? 1.55 : s.powers?.mecha ? 1.12 : 1; far = snap ? 1 : far + (wide - far) * (1 - Math.exp(-2 * dt)); eye.x += ((wide > 1.3 ? clamp(p.x * .15 - 3.4, -6, -3.4) - .4 * Math.max(0, p.z) * clamp((-p.x - 12) / 7, 0, 1) : tx) - eye.x) * k; /* room for the god and the ranger, also in the near corner, where less fits */ eye.z += (tz - eye.z) * k;
    const dist = 25 * far * Math.max(1, 1.5 / cam.aspect), yaw = .14, pit = .78; shake *= CALM ? 0 : Math.exp(-9 * real); const jolt = shake + (god.o.visible ? god.focus.shake : 0) + (under ? suit.focus.shake : 0) * .6; const sx = (Math.random() - .5) * jolt, sy = (Math.random() - .5) * jolt;
    cam.position.set(eye.x + S(yaw) * K(pit) * dist + sx, S(pit) * dist + sy, eye.z + K(yaw) * K(pit) * dist); cam.lookAt(eye.x + sx, .2 + sy, eye.z); cam.updateMatrixWorld();
  }
  const notes = [];
  // 2D overlay
  const tags = []; let used = 0, ctx = null;
  // true when the god or its wave stands between the camera and the ranger. The god counts as four eggs: shell, neck, head and flippers.
  const inEgg = (o, d, x, y, z, rx, ry, rz) => { const ox = (o.x - x) / rx, oy = (o.y - y) / ry, oz = (o.z - z) / rz, dx = d.x / rx, dy = d.y / ry, dz = d.z / rz, a = dx * dx + dy * dy + dz * dz, t = clamp(-(ox * dx + oy * dy + oz * dz) / a, 0, 1); return (ox + dx * t) ** 2 + (oy + dy * t) ** 2 + (oz + dz * t) ** 2 < 1; };
  function hidden(s) { const g = s.powers?.god, p = s.ranger; if (!g || under) return false; const u = clamp(g.t / (g.dur || 1), 0, 1), dip = g.state === 'arrive' ? 1 - ease(u) : g.state === 'leave' ? ease(u) : 0, x = g.x ?? 5, y = -10 * dip, z = g.z ?? 0; tmp.set(p.x, ground(p.x, p.z) + .9 + (p.y || 0), p.z); dir.copy(cam.position).sub(tmp); if (g.state === 'tsunami' && Math.abs(p.x - g.wave + .3) < 1.8) return true; return inEgg(tmp, dir, x + 1.2, y + 2.8, z, 4.4, 3.7, 4.4) || inEgg(tmp, dir, x - 2.4, y + 4.4, z, 2.2, 2.4, 1.6) || inEgg(tmp, dir, x - 4, y + 6.2, z, 2.5, 1.7, 1.9) || inEgg(tmp, dir, x - 1.6, y + .6, z, 1.9, .8, 6); }
  function overlay(s, m, ui) {
    const u = Math.max(.75, H / 900), R0 = Math.ceil(44 * u); used = 0;
    const tag = (x, y) => { let c = tags[used++]; if (!c) { c = document.createElement('canvas'); c.g = c.getContext('2d'); over.append(c); tags.push(c); } const px = Math.ceil(2 * R0 * q), at = px + '/' + R0; if (c.at !== at) { c.at = at; c.width = c.height = px; c.style.width = c.style.height = 2 * R0 + 'px'; } ctx = c.g; ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.clearRect(0, 0, px, px); ctx.setTransform(q, 0, 0, q, (R0 - x) * q, (R0 - y) * q); ctx.lineCap = 'round'; c.style.transform = `translate(${x - R0}px,${y - R0}px)`; c.style.display = ''; };
    const pad = 44 * u, top = Math.max(72, 92 * u), edge = (x, y, r, c) => { const off = x < pad || x > W - pad || y < top || y > H - pad; if (!off) { tag(x, y); return [x, y, r]; } const ox = x, oy = y; x = clamp(x, pad, W - pad); y = clamp(y, top, H - pad); tag(x, y); const a = Math.atan2(oy - y, ox - x); ctx.save(); ctx.translate(x, y); ctx.rotate(a); ctx.fillStyle = c; ctx.beginPath(); ctx.moveTo(r * 1.95, 0); ctx.lineTo(r * 1.15, -r * .6); ctx.lineTo(r * 1.15, r * .6); ctx.fill(); ctx.restore(); return [x, y, r]; };
    const disc = (x, y, r, c) => { ctx.fillStyle = c; ctx.beginPath(); ctx.arc(x, y, r, 0, 7); ctx.fill(); }, bang = (x, y, k, c) => { ctx.fillStyle = c; ctx.fillRect(x - 2.2 * k, y - 7.5 * k, 4.4 * k, 9 * k); ctx.beginPath(); ctx.arc(x, y + 5.6 * k, 2.5 * k, 0, 7); ctx.fill(); };
    for (const f of s.foes) if (f.kind === 'teen' && f.state === 'block') { const [x, y, r] = edge(...project(f.x, ground(f.x, f.z) + 1.95, f.z), 15 * u, '#26352f'); disc(x, y, r, '#26352f'); bang(x, y, u * .9, '#fffaf0'); }
    for (const t of s.turtles) {
      if (t.state !== 'held') continue; const last = t.by.state === 'away', r0 = last ? (19 + 2.5 * S(s.t * 19)) * u : 17 * u, [x, y, r] = edge(...project(t.x, ground(t.x, t.z) + t.y + (t.by.kind === 'gull' ? 1.35 : 1.05), t.z), r0, '#c14d38');
      if (last) { disc(x, y, r, '#c14d38'); ctx.strokeStyle = '#fffaf0'; ctx.lineWidth = 3 * u; ctx.beginPath(); ctx.arc(x, y, r - 3.5 * u, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * Math.max(0, 1 - t.danger)); ctx.stroke(); bang(x, y, u, '#fffaf0'); continue; }
      disc(x, y, r, '#fffaf0'); ctx.strokeStyle = '#c14d38'; ctx.lineWidth = 5 * u; ctx.beginPath(); ctx.arc(x, y, r - 3 * u, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * Math.max(.02, 1 - t.danger)); ctx.stroke(); bang(x, y, u, '#c14d38');
    }
    for (const n of notes) { n.t -= n.dt || 0; const [px, py] = project(n.x, n.y, n.z), x = clamp(px, pad, W - pad), y = clamp(py, top, H - pad), a = clamp(n.t / .3, 0, 1); tag(x, y); ctx.globalAlpha = a; disc(x, y, 21 * u, '#fffaf0'); ctx.strokeStyle = '#26352f'; ctx.lineWidth = 3.5 * u; ctx.setLineDash([6 * u, 5.4 * u]); ctx.beginPath(); ctx.arc(x, y, 13 * u, 0, 7); ctx.stroke(); ctx.setLineDash([]); ctx.globalAlpha = 1; }
    if (ui.play && hidden(s)) { const p = s.ranger, [x, y] = project(p.x, ground(p.x, p.z) + 1.1 + (p.y || 0), p.z), b = 3 * u * S(s.t * 6); tag(x, y); const arrow = (g, c) => { ctx.fillStyle = ctx.strokeStyle = c; ctx.lineWidth = g; ctx.lineJoin = 'round'; ctx.beginPath(); ctx.moveTo(x, y - 9 * u + b); ctx.lineTo(x - 12 * u, y - 27 * u + b); ctx.lineTo(x + 12 * u, y - 27 * u + b); ctx.closePath(); ctx.stroke(); ctx.fill(); }; ctx.strokeStyle = '#26352f'; ctx.lineWidth = 8 * u; ctx.beginPath(); ctx.ellipse(x, y + 12 * u, 20 * u, 12 * u, 0, 0, 7); ctx.stroke(); ctx.strokeStyle = '#fffaf0'; ctx.lineWidth = 4 * u; ctx.stroke(); arrow(9 * u, '#26352f'); arrow(3 * u, '#fffaf0'); arrow(.1, '#c14d38'); }
    if (m && ui.play) { tag(...m); const MV = s.arms.moves(), p = s.ranger, c = clamp((p.hold - .12) / (MV.heavy.charge - .12), 0, 1), full = p.hold >= MV.heavy.charge, R = 15 * u, circ = (r, w, col, k = 1) => { ctx.strokeStyle = col; ctx.lineWidth = w; ctx.beginPath(); ctx.arc(m[0], m[1], r, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * k); ctx.stroke(); }; circ(R, 7 * u, '#26352f'); circ(R, 3 * u, '#fffaf0'); disc(m[0], m[1], 4.5 * u, '#26352f'); disc(m[0], m[1], 2.2 * u, '#fffaf0'); if (c > 0) circ(R, (full ? 9 : 5) * u, full ? '#c14d38' : '#e08a63', c); else { const w = s.arms.now; if (w?.cool > 0 && w.wait > .4) circ(R, 5 * u, '#e08a63', 1 - w.cool / w.wait); } }
    for (let i = used; i < tags.length; i++) tags[i].style.display = 'none';
  }
  // frame
  let clock = 0, fresh = true;
  const rest = (f, a) => { a.o.visible = false; a.flash(false); spare[kindKey(f)].push(a); }; // keeps the model for the next one of its kind
  function reset(s) { game = s; fetchFor('god', god); fetchFor('mecha', suit); god.clear(); suit.clear(); suit.drawRockets(null); fx.reset(); sig.reset(); gear.reset(s); move = new RangerMotion(SCALE.ranger); for (const a of turtles) { scene.remove(a.o); a.meshes.forEach(m => m.skeleton?.dispose()); } turtles = s.turtles.map(t => { const a = actor('turtle', T_RIG, SCALE.turtle); recolor(a, t.id % 4); return a; }); for (const [f, a] of foes) rest(f, a); foes = new Map(); notes.length = 0; under = false; mi = marks.count = 0; fresh = true; for (const b of bursts) { b.life = 0; b.visible = false; } for (const m of rings) { m.life = 0; m.visible = false; } for (const q of P) q.life = 0; }
  function frame(s, dt, m, ui) {
    clock += dt; const time = clock; game = s; p0.x = s.ranger.x; p0.z = s.ranger.z; for (const n of notes) n.dt = dt; while (notes.length && notes[0].t <= 0) notes.shift(); camera(s, dt, fresh, ui.real ?? dt); fresh = false; drawSuit(s.powers?.mecha || null, dt, time); const bar = poseRanger(s.ranger, dt, time, s.arms.moves(), ui.won); for (const f of s.foes) { let a = foes.get(f); if (!a) { a = spare[kindKey(f)].pop() || make(f); a.o.visible = true; a.g = a.m = null; foes.set(f, a); } drawFoe(f, a, dt, time, s.C[f.kind]); } for (const [f, a] of foes) if (!s.foes.includes(f)) { rest(f, a); foes.delete(f); }
    s.turtles.forEach((t, i) => drawTurtle(t, turtles[i], dt, time));
    let di = 0; for (const f of s.foes) if (f.kind === 'gull' && f.state === 'dive' && f.target && di < 3) { const m2 = drops[di++], u = f.state === 'dive' ? clamp(f.t / s.C.gull.dive, 0, 1) : 0, x = f.state === 'dive' ? f.target.x : f.x, z = f.state === 'dive' ? f.target.z : f.z; m2.visible = true; m2.position.set(x, ground(x, z) + .035, z); m2.scale.setScalar(mix(1.15, .5, u)); m2.material.opacity = mix(.16, .42, u); } for (; di < 3; di++) drops[di].visible = false;
    trail(s, dt, time); let stars = 0; for (const f of s.foes) if (f.stunT > 0 && !f.safe && stars < 16) { dazed[stars * 3] = f.x; dazed[stars * 3 + 1] = ground(f.x, f.z) + (f.kind === 'gull' ? f.y + .62 : f.kind === 'raccoon' ? 1.45 : 2.12); dazed[stars++ * 3 + 2] = f.z; }
    gear.draw(s, dt, time, under && suit.pod()); suit.drawRockets(gear.rockets); god.update(s.powers?.god || null, dt, time);
    let n = 0; for (const q of P) if (q.life > 0) { q.life -= dt; if (q.life <= 0) continue; q.vy -= q.g * dt; q.x += q.vx * dt; q.y += q.vy * dt; q.z += q.vz * dt; const gy = ground(q.x, q.z) + .02; if (q.y < gy) { q.y = gy; q.vy = 0; q.vx *= .8; q.vz *= .8; } const k = q.r * Math.min(1, q.life / q.max * 1.8); D.position.set(q.x, q.y, q.z); D.rotation.set(q.life * 6, q.life * 4, 0); D.scale.set(k, k * q.flat, k * (q.flat < 1 ? 2.2 : 1)); D.updateMatrix(); bitsM.setMatrixAt(n, D.matrix); bitsM.setColorAt(n++, q.c); } bitsM.count = n; if (n) bitsM.instanceMatrix.needsUpdate = bitsM.instanceColor.needsUpdate = true;
    for (const b of bursts) if (b.life > 0) { b.life -= dt; b.visible = b.life > 0; b.quaternion.copy(cam.quaternion); b.rotateZ(b.life * 3); b.scale.setScalar(b.k * (1.3 - b.life * 3.5)); } for (const r of rings) if (r.life > 0) { r.life -= dt; const u = 1 - r.life / r.max; r.visible = r.life > 0; r.scale.setScalar(r.R * (.25 + .75 * ease(u))); r.material.opacity = .85 * (1 - u); }
    sea.position.x = .22 * S(time * .7); sea.position.y = .015 + .006 * S(time * .7 + 1); scene.updateMatrixWorld(); gear.late(s, turtles); fx.step(s, dt, time, dazed, stars); sig.step(dt, s.ranger, onSand(s)); gl.info.reset(); live(scene, eye.x, eye.z - 1); gl.render(scene, cam); overlay(s, m, ui); return bar;
  }
  // Below 55 fps, draw fewer pixels. Undo if that doesn't help.
  const pace = (() => { let a = [], before = 0, stuck = false; return ms => { a.push(ms); if (stuck || a.length < 40) return; const now = a.sort((x, y) => x - y)[24]; a = []; if (before && now > before * .93) { scale /= .8; stuck = true; resize(); return; } before = 0; if (now > 18.2 && scale > .55) { before = now; scale *= .8; resize(); } }; })();
  new ResizeObserver(resize).observe(canvas); resize();
  // draw everything once, so nothing compiles mid-round
  { const kinds = [['gull', 0], ['raccoon', 0], ['teen', 0], ['teen', 1]].map(([kind, look]) => { const a = make({ kind, look }); spare[kindKey({ kind, look })].push(a); return a; }), t = actor('turtle', T_RIG, 1), was = new Map(); for (let v = 0; v < 4; v++) { t.meshes.forEach(m => { m.geometry = src.turtle.getObjectByName(m.name)?.geometry || m.geometry; }); recolor(t, v); } bitsM.count = marks.count = 1; gear.warm(true); fx.warm(true); sig.warm(true);
    for (const look of [TOON, FLASH, PAINTED, SLOWED, SICK]) { for (const a of [...kinds, ranger]) a.flash(false, look); scene.traverse(o => { if (!was.has(o)) was.set(o, o.visible); o.visible = true; }); scene.updateMatrixWorld(); live(scene, -9, 0); gl.render(scene, cam); }
    for (const [o, v] of was) o.visible = v; for (const a of [...kinds, ranger]) a.flash(false); for (const a of kinds) a.o.visible = false; scene.remove(t.o); bitsM.count = marks.count = 0; gear.warm(false); fx.warm(false); sig.warm(false); }
  return { actor, frame, reset, event, aim, project, resize, pace, load: gear.load, gl, scene, cam, ranger, soft, get scale() { return scale; }, get W() { return W; }, get H() { return H; } };
}
