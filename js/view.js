// Draws the simulation: models, live poses, effects, camera and the 2D overlay.
import * as THREE from '../lib/three.module.min.js';
import { GLTFLoader } from '../lib/GLTFLoader.js';
import { clone } from '../lib/SkeletonUtils.js';
import { T_RIG, H_RIG, R_RIG, RC_RIG, gRig, posePerson, poseTurtle, poseGull, poseRaccoon, stride } from './pose.js';
import { h, shore } from './terrain.js';

const S = Math.sin, K = Math.cos, clamp = (v, a, b) => Math.min(b, Math.max(a, v)), mix = (a, b, t) => a + (b - a) * t, ease = x => { x = clamp(x, 0, 1); return x * x * (3 - 2 * x); }, mixA = (a, b, t) => a.map((v, i) => mix(v, b[i], t));
const ground = (x, z) => Math.max(h(x, z), -.04);
const FILES = ['level', 'ranger', 'turtle', 'raccoon', 'gull_fly', 'teen_cap', 'teen_long'];
const PALETTES = [['#8fbf9a', '#7aad8a', '#437f6e', '#6db095'], ['#9cc5a0', '#86b28d', '#4f8266', '#82b58c'], ['#86b9a4', '#70a591', '#387670', '#62a69a'], ['#a5c79a', '#90b586', '#5c8659', '#8db67f']];
const SCALE = { turtle: 1.3, ranger: 1.08, raccoon: 1.4, gull: 1.75, teen: 1.05 };

export async function createView(canvas, over, onProgress) {
  const gl = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
  gl.shadowMap.enabled = true; gl.shadowMap.type = THREE.PCFShadowMap;
  const scene = new THREE.Scene(); scene.background = new THREE.Color('#f1ddb0');
  const cam = new THREE.PerspectiveCamera(24, 1, 1, 140), ctx = over.getContext('2d');
  const ramp = (() => { const n = 128, d = new Uint8Array(n * 4); for (let i = 0; i < n; i++) { let t = clamp(((i + .5) / n * 2 - .94) / .42, 0, 1); t = t * t * (3 - 2 * t); d.fill(Math.round(t * 255), i * 4, i * 4 + 3); d[i * 4 + 3] = 255; } const x = new THREE.DataTexture(d, n, 1); x.minFilter = x.magFilter = THREE.LinearFilter; x.needsUpdate = true; return x; })();
  const TOON = new THREE.MeshToonMaterial({ vertexColors: true, gradientMap: ramp, shadowSide: THREE.FrontSide }), GLINT = new THREE.MeshBasicMaterial({ color: '#fffdf6' }), FLASH = new THREE.MeshBasicMaterial({ color: '#fff8e8' });
  const sun = new THREE.DirectionalLight('#fff0d4', .72 * Math.PI); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); sun.shadow.normalBias = .03; sun.shadow.radius = 2; Object.assign(sun.shadow.camera, { left: -15, right: 15, top: 12, bottom: -12, near: 5, far: 70 }); scene.add(sun, sun.target);
  scene.add(new THREE.HemisphereLight('#e4ecee', '#f0d9b8', .5 * Math.PI));

  // ---- files ----
  const loader = new GLTFLoader(), src = {}; let got = 0;
  // models are glTF JSON with the binary part inline; hand that part over as a blob so no outside or data: request is needed
  const loadModel = async url => { const r = await fetch(url); if (!r.ok) throw new Error(url + ' ' + r.status); const j = await r.json(), b = atob(j.buffers[0].uri.split(',')[1]), u = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); const at = j.buffers[0].uri = URL.createObjectURL(new Blob([u])); try { return await loader.parseAsync(JSON.stringify(j), ''); } finally { URL.revokeObjectURL(at); } };
  await Promise.all(FILES.map(async n => { src[n] = (await loadModel(`models/${n}.gltf.json`)).scene; onProgress(++got / FILES.length); }));
  const level = src.level, bits = {}; level.traverse(o => { if (!o.isMesh) return; bits[o.name] = o; if (o.material.map) { o.material = new THREE.MeshToonMaterial({ map: o.material.map, transparent: true, gradientMap: ramp }); } else o.material = o.name === 'sea' ? new THREE.MeshToonMaterial({ vertexColors: true, gradientMap: ramp }) : TOON; o.receiveShadow = true; o.castShadow = o.name === 'props'; }); scene.add(level); const sea = level.getObjectByName('sea');
  scene.add(grass());

  function actor(name, rig, s) { // one posable character
    const o = clone(src[name]), bones = {}, faces = {}; let body = null; const meshes = [];
    o.traverse(q => { if (q.isBone) bones[q.name] = q; if (q.isMesh) { q.frustumCulled = false; q.castShadow = q.receiveShadow = true; q.userData.m = q.material.name === 'eye_glint' ? GLINT : q.material.vertexColors ? TOON : (() => { const m = new THREE.MeshToonMaterial({ color: q.material.color, gradientMap: ramp }); return m; })(); q.material = q.userData.m; meshes.push(q); } });
    o.traverse(q => { const m = /^face_([a-z]+)$/.exec(q.name); if (m) faces[m[1]] = q; if (q.name === 'body' && !q.isBone) body = q; });
    const a = { o: new THREE.Group(), ch: o, faces, meshes, body, look: null }; o.position.set(0, 0, 0); a.o.add(o); a.o.scale.setScalar(s); o.userData = { rig, bones, world: {} };
    a.face = f => { if (a.look === f) return; a.look = f; for (const k in faces) faces[k].visible = k === f; }; a.flash = on => { if (a.lit === on) return; a.lit = on; for (const m of meshes) m.material = on ? FLASH : m.userData.m; };
    a.face(Object.keys(faces)[0]); scene.add(a.o); return a;
  }
  const shade = {}; function recolor(a, v) { // four skins from one file
    if (!v) return; const hex = PALETTES.map(p => p.map(c => new THREE.Color(c))); for (const m of a.meshes) { if (m.userData.m !== TOON) continue; const key = m.geometry.uuid + v; if (!shade[key]) { const g = m.geometry.clone(), c = g.attributes.color, C = new Float32Array(c.count * 3); for (let i = 0; i < c.count; i++) { const r = c.getX(i), q = c.getY(i), b = c.getZ(i); let t = -1; for (let j = 0; j < 4; j++) { const e = hex[0][j]; if (Math.abs(e.r - r) + Math.abs(e.g - q) + Math.abs(e.b - b) < .012) t = j; } if (t < 0) C.set([r, q, b], i * 3); else hex[v][t].toArray(C, i * 3); } g.setAttribute('color', new THREE.BufferAttribute(C, 3)); shade[key] = g; } m.geometry = shade[key]; }
  }
  const ranger = actor('ranger', R_RIG, SCALE.ranger), broom = ranger.ch.getObjectByName('broom'); let turtles = [], foes = new Map(), spare = { gull: [], raccoon: [], teen0: [], teen1: [] };

  // ---- effects ----
  const dotG = new THREE.SphereGeometry(1, 7, 5), N = 160, bitsM = new THREE.InstancedMesh(dotG, new THREE.MeshBasicMaterial(), N), P = Array.from({ length: N }, () => ({ life: 0 })), D = new THREE.Object3D(), Z = new THREE.Matrix4().makeScale(0, 0, 0); let pi = 0; for (let i = 0; i < N; i++) { bitsM.setMatrixAt(i, Z); bitsM.setColorAt(i, new THREE.Color('#fff')); } bitsM.frustumCulled = false; scene.add(bitsM);
  const puff = (x, y, z, n, o) => { for (let i = 0; i < n; i++) { const p = P[pi = (pi + 1) % N], a = Math.random() * 6.28, s = o.sp * (.4 + Math.random() * .6); Object.assign(p, { x, y, z, vx: K(a) * s, vz: S(a) * s, vy: (o.up ?? 1.5) * (.5 + Math.random()), g: o.g ?? 5, life: o.life ?? .5, max: o.life ?? .5, r: o.r * (.6 + Math.random() * .7), flat: o.flat ?? 1 }); bitsM.setColorAt(pi, new THREE.Color(o.c[Math.floor(Math.random() * o.c.length)])); } bitsM.instanceColor.needsUpdate = true; };
  const star = (n, R, c) => { const s = new THREE.Shape(); for (let i = 0; i < n * 2; i++) { const a = i * Math.PI / n, r = i % 2 ? R * .5 : R * (.85 + .3 * ((i * 7) % 5) / 5); s[i ? 'lineTo' : 'moveTo'](K(a) * r, S(a) * r); } return new THREE.Mesh(new THREE.ShapeGeometry(s), new THREE.MeshBasicMaterial({ color: c, depthTest: false })); };
  const bursts = Array.from({ length: 5 }, () => { const g = new THREE.Group(), a = star(10, .62, '#fff6dc'), b = star(10, .4, '#ecc05a'); a.renderOrder = 8; b.renderOrder = 9; g.add(a, b); g.visible = false; g.life = 0; scene.add(g); return g; });
  const rings = Array.from({ length: 10 }, () => { const m = new THREE.Mesh(new THREE.RingGeometry(.86, 1, 40), new THREE.MeshBasicMaterial({ color: '#fffaf0', transparent: true, depthWrite: false })); m.rotation.x = -Math.PI / 2; m.visible = false; m.life = 0; scene.add(m); return m; });
  const ringAt = (x, y, z, R, life, c = '#fffaf0') => { const m = rings.find(q => q.life <= 0) || rings[0]; m.position.set(x, y, z); m.R = R; m.life = m.max = life; m.material.color.set(c); m.visible = true; };
  const arcG = (() => { const p = [], u = [], ix = [], n = 24; for (let i = 0; i <= n; i++) { const t = i / n; p.push(0, 0, 0, 0, 0, 0); u.push(t, 0, t, 1); if (i < n) { const a = i * 2; ix.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); } } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setIndex(ix); return g; })(), arc = new THREE.Mesh(arcG, new THREE.MeshBasicMaterial({ color: '#fffaf0', transparent: true, opacity: .8, side: THREE.DoubleSide, depthWrite: false })); arc.frustumCulled = false; arc.visible = false; scene.add(arc);
  const MARK = 1400, marks = new THREE.InstancedMesh(new THREE.CircleGeometry(1, 10).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: '#d3b98a', transparent: true, opacity: .75, depthWrite: false }), MARK); marks.frustumCulled = false; marks.renderOrder = 1; let mi = 0; for (let i = 0; i < MARK; i++) marks.setMatrixAt(i, Z); scene.add(marks);
  const mark = (x, z, a, l, w) => { D.position.set(x, h(x, z) + .02, z); D.rotation.set(0, a, 0); D.scale.set(l, 1, w); D.updateMatrix(); marks.setMatrixAt(mi, D.matrix); mi = (mi + 1) % MARK; marks.instanceMatrix.needsUpdate = true; };
  const drops = [0, 1, 2].map(() => { const m = new THREE.Mesh(new THREE.CircleGeometry(1, 32), new THREE.MeshBasicMaterial({ color: '#4a4538', transparent: true, opacity: .3, depthWrite: false })); m.rotation.x = -Math.PI / 2; m.visible = false; m.renderOrder = 2; scene.add(m); return m; });

  function grass() {
    const g = new THREE.ConeGeometry(.022, 1, 5, 4, true); g.translate(0, .5, 0); const p = g.attributes.position; for (let i = 0; i < p.count; i++) { const y = p.getY(i); p.setX(i, p.getX(i) + .38 * y * y); p.setY(i, y - .12 * y * y); } g.computeVertexNormals();
    let s = 21; const r = () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }, L = [];
    for (let i = 0; i < 70; i++) { const z = -26 + r() * 40; L.push([shore(z) - 20.5 - r() * 9, z, .8 + r() * .6, 14 + r() * 10 | 0]); } for (let i = 0; i < 34; i++) { const x = -21 + r() * 19; L.push([x, i % 2 ? -7.6 - r() * 3 : 7.3 + r() * 3.4, .7 + r() * .5, 13 + r() * 9 | 0]); }
    const m = new THREE.InstancedMesh(g, new THREE.MeshToonMaterial({ gradientMap: ramp, side: THREE.DoubleSide }), L.reduce((a, l) => a + l[3], 0)), O = new THREE.Object3D(), C = ['#93a56f', '#a3ad72', '#7f9764', '#b9b27a', '#c9ba80'].map(c => new THREE.Color(c)); let k = 0;
    for (const [x, z, H, n] of L) for (let i = 0; i < n; i++) { const a = r() * 6.28, q = r() * .16 * H; O.position.set(x + K(a) * q, h(x, z) - .04, z + S(a) * q); O.rotation.set(0, -a + r() - .5, 0); O.scale.set(H * (.5 + r() * .9), H * (.6 + r() * .55), 1.2); O.updateMatrix(); m.setMatrixAt(k, O.matrix); m.setColorAt(k++, C[r() * 5 | 0]); } m.castShadow = true; return m;
  }

  // ---- ranger pose: legs follow movement, torso and broom follow the cursor ----
  const READY = { a: [.18, .96, .26], d: [-.42, .8, .22], tL: .05, tR: .24 };
  let gaitT = 0, calm = 0, sway = 0, faceHold = 0, prevYaw = 0;
  function poseRanger(p, dt, t, won) {
    const v = Math.hypot(p.vx, p.vz), go = clamp(v / 4.5, 0, 1), fx = S(p.yaw), fz = K(p.yaw), fwd = v > .05 ? (p.vx * fx + p.vz * fz) / v : 1, left = v > .05 ? (p.vx * fz - p.vz * fx) / v : 0; gaitT += v * dt / 1.75; calm += ((v < .3 && !p.act ? 1 : 0) - calm) * Math.min(1, dt * 6);
    const foot = (off, x) => { const s = stride(gaitT + off, .4 * go, .26 * go, x); return { f: [x + left * s.f[2] * .8, s.f[1], fwd * s.f[2]], pit: s.pit * go * (fwd > 0 ? 1 : -.4) }; }, L = foot(0, .11), R = foot(.5, -.11), bob = S(gaitT * 12.566 + .6) * .025 * go;
    let bar = { ...READY, a: [READY.a[0], READY.a[1] + bob * .6 + .008 * S(t * 2.4) * calm, READY.a[2]] }, yaw = -.12 * go * K(gaitT * 6.283), lean = .1 * go * fwd, roll = left * .05 * go, brow = 'smile', drop = 0, arms = 0;
    const swat = phi => { const y = phi * .85; return { a: [.02 * K(y) + .28 * S(y), 1.05, .28 * K(y)], d: [S(phi) * .96, -.02, K(phi)], tL: .05, tR: .2, y }; };
    const lift = ang => { const s = S(clamp(ang, 0, 1.6)); return { a: [0, 1 + .15 * s, .3 - .1 * s], d: [.15, S(ang), K(ang)], tL: .05, tR: .24 }; }, blend = (A, B, w) => ({ a: mixA(A.a, B.a, w), d: mixA(A.d, B.d, w), tL: mix(A.tL, B.tL, w), tR: mix(A.tR, B.tR, w) });
    if (p.act?.k === 'swat') { const q = p.act.t, sd = p.act.side, u = ease((q - .05) / .12), w = ease((q - .2) / .14), from = blend(bar, swat(-sd * 1.15), ease(q / .05)), sw = q < .05 ? from : swat(sd * mix(-1.15, 1.15, u)); arms = q < .05 ? ease(q / .05) : 1 - w; bar = blend(sw, bar, w); yaw = q < .05 ? mix(yaw, -sd * .98, ease(q / .05)) : mix(sw.y, yaw, w); brow = 'shout'; lean += .08 * (1 - w); }
    else if (p.act?.k === 'heavy') { const q = p.act.t, u = ease(q / .12), w = ease((q - .3) / .22), hv = lift(mix(2.15, -.5, u)); arms = 1 - w; bar = blend(hv, bar, w); lean = mix(mix(-.08, .3, u), lean, w); drop = .12 * u * (1 - w); brow = 'shout'; }
    else if (p.hold > .1) { const c = ease((p.hold - .1) / .3), sh = p.hold > .45 ? S(t * 55) * .012 : 0; bar = blend(bar, lift(2.15), c); arms = c; bar.a[0] += sh; lean = mix(lean, -.08, c); brow = 'shout'; }
    if (won) brow = 'happy'; sway += (((p.yaw - prevYaw + 9.42) % 6.283 - 3.14) / Math.max(dt, .004) * -.05 - sway) * Math.min(1, dt * 9); prevYaw = p.yaw;
    if (brow === 'shout') faceHold = .25; else faceHold -= dt; ranger.face(faceHold > 0 ? 'shout' : brow);
    const pel = [0, .845 - .02 * go + bob - drop, 0]; bar.thumb = 1;
    posePerson(ranger.ch, { pelvis: pel, chest: [roll, pel[1] + .38, lean], yaw, headRot: [lean * .25, 0, roll], footL: L.f, pitchL: L.pit, footR: R.f, pitchR: R.pit, toeL: .12, toeR: -.12, kneeL: [.12 + left * .3, 0, 1], kneeR: [-.12 + left * .3, 0, 1], poleL: mixA([.6, 0, -1], [.4, -1, 0], arms), poleR: mixA([-.6, 0, -1], [-.4, -1, 0], arms), braid: [.15 + .5 * go * Math.max(0, fwd) + .1 * S(gaitT * 12.5) * go, 0, clamp(sway, -.7, .7)] }, bar);
    const len = Math.hypot(...bar.d); broom.position.set(...bar.a); broom.quaternion.setFromUnitVectors(new THREE.Vector3(0, -1, 0), new THREE.Vector3(...bar.d).divideScalar(len));
    ranger.o.position.set(p.x, ground(p.x, p.z), p.z); ranger.o.rotation.y = p.yaw; return bar;
  }
  // ---- everyone else ----
  function drawTurtle(t, a, dt, time) {
    const o = a.o; o.visible = t.state !== 'nest' && (t.state !== 'lost' || !!t.by) && !(t.state === 'sea' && t.t > 7); if (!o.visible) return; const born = t.state === 'crawl' && t.t < .5 && t.dist < .3 ? ease(t.t / .5) : 1; let sc = SCALE.turtle * born, y = ground(t.x, t.z) + t.y, rx = 0, rz = 0, ph = t.dist * 13, look = [0, 0], swim = false, tilt = .25, face = 'open', lift = .14;
    const w = time * 26 + t.id;
    if (t.state === 'block') { face = 'sad'; ph = time * 9 + t.id; look = [.32 * S(time * 5 + t.id), -.12]; rz = .05 * S(w); tilt = .7; }
    else if (t.state === 'held' || t.state === 'lost') { face = 'sad'; ph = time * 20; tilt = 1.2; swim = true; lift = .4; if (t.by?.kind === 'gull') { rz = .55 * S(time * 21); rx = .28 * S(time * 17); look = [.4 * S(time * 21 + 1), 0]; } else { rz = .12 * S(time * 14); look = [.3 * S(time * 8), 0]; } }
    else if (t.state === 'fall') { face = 'sad'; ph = time * 18; swim = true; rz = .3 * S(time * 12); } else if (t.state === 'dizzy') { face = 'sad'; ph = 0; look = [.45 * S(time * 11), 0, .2 * K(time * 11)]; }
    else if (t.state === 'sea') { face = 'happy'; swim = true; tilt = 1; y = .0 + .03 * S(time * 3 + t.id) - ease((t.t - 5) / 2) * .4; ph = time * 5 + t.id; }
    else { look = [.12 * S(t.dist * 4 + t.id), 0]; if (t.boost > 0) { face = 'happy'; } }
    a.face(face); poseTurtle(a.ch, { phase: ph, look, tilt, swim, lift }); o.scale.setScalar(sc); o.position.set(t.x, y, t.z); o.rotation.set(rx, t.yaw, rz, 'YXZ');
    if (t.state === 'crawl') { a.step = (a.step ?? 0); if (t.dist - a.step > .19) { a.step = t.dist; a.odd = !a.odd; const s = a.odd ? 1 : -1, c = K(t.yaw), q = S(t.yaw); mark(t.x + c * s * .25 - q * .1, t.z - q * s * .25 - c * .1, t.yaw + Math.PI / 2 + s * .7, .11, .032); } }
  }
  function drawFoe(f, a, dt, time) {
    const o = a.o; a.flash(f.flash > 0); const gy = ground(f.x, f.z);
    if (f.kind === 'gull') {
      const hold = !!f.held, stun = f.state === 'stun' || (f.state === 'flee' && f.t < .5), sp = hold ? 15 : f.state === 'dive' ? 5 : 11, u = time * sp + f.id; a.face(stun ? 'stun' : 'open');
      poseGull(a.ch, { fly: true, open: hold || stun, flap: f.state === 'dive' ? .75 : .2 + .6 * S(u), flap2: f.state === 'dive' ? -.2 : -.1 - .4 * K(u), flap3: -.08 - .3 * K(u - .5), look: hold ? [.35 * S(time * 21), .35] : [0, .25] });
      o.position.set(f.x + (hold ? .1 * S(time * 21) : 0), gy + f.y - .3 * SCALE.gull, f.z); o.rotation.set(f.state === 'dive' ? .5 : stun ? S(f.t * 20) * .5 : -.12, f.yaw, stun ? f.t * 9 : hold ? .22 * S(time * 21) : 0, 'YXZ');
    } else if (f.kind === 'raccoon') {
      const hold = !!f.held, stun = f.state === 'stun', step = S(f.dist * 5.2), run = f.state !== 'stun'; a.face(hold ? 'grin' : 'open');
      poseRaccoon(a.ch, stun ? { armL: [.36, .55, .1], armR: [-.36, .55, .1], look: [.4 * S(f.t * 30), -.2], step: .4, lean: -.35 } : hold ? { step, bob: .02 * Math.abs(K(f.dist * 5.2)), look: [0, 0, .06 * step], armL: [.225, .79, .1], armR: [-.225, .79, .1], pole: [1, -.3, .2], wag: step } : { step, lean: .42, bob: .03 * Math.abs(K(f.dist * 5.2)), look: [0, -.3], armL: [.17, .3 + .07 * step, .28 + .1 * step], armR: [-.17, .3 - .07 * step, .28 - .1 * step], wag: step });
      o.position.set(f.x, gy + (stun ? .35 * S(Math.min(1, f.t / .4) * Math.PI) : 0), f.z); o.rotation.set(0, f.yaw, hold ? -.12 * f.dir : 0, 'YXZ');
    } else {
      const cap = f.look === 0, sp = dt > 0 ? Math.hypot(f.x - (a.px ?? f.x), f.z - (a.pz ?? f.z)) / dt : 0, mv = a.mv = mix(a.mv ?? 0, (f.state === 'walk' || f.state === 'flee') && sp > .5 ? 1 : 0, Math.min(1, dt * 8)), g = f.dist / (f.state === 'flee' ? 1.5 : 1), L = stride(g, mv * .3, mv * .16, .1), R = stride(g + .5, mv * .3, mv * .16, -.1), sw = S(g * 6.283) * mv, b = clamp(a.b = mix(a.b ?? 0, f.state === 'block' ? 1 : 0, Math.min(1, dt * 7)), 0, 1), ow = f.state === 'flinch' || f.state === 'stun', bounce = S(time * 4.5) * b;
      const walk = { pelvis: [0, .84, 0], chest: [0, 1.22, f.state === 'flee' ? .14 : .04], headRot: [.05, 0, 0], handL: [.32, .9, .22 * sw], handR: cap ? [-.2, 1.15, .34] : [-.32, .9, -.22 * sw], footL: L.f, footR: R.f }, crouch = cap ? { pelvis: [0, .5, -.06], chest: [0, .87, .08], headRot: [.22, .05 + .06 * bounce, .08], handL: [.3, .62, .4], handR: [-.24, 1.05, .52], footL: [.18, 0, .1], footR: [-.17, .04, -.12] } : { pelvis: [.03 * bounce, .6, -.08], chest: [.02 * bounce, .95, .16], headRot: [.3, 0, .1 * bounce], handL: [.2, .7, .42], handR: [-.24, .72 + .1 * Math.max(0, bounce), .44], footL: [.17, 0, .06], footR: [-.17, 0, .02] };
      const p = {}; for (const k in walk) p[k] = mixA(walk[k], crouch[k], ease(b)); if (ow) { const q = f.state === 'stun' ? 1 : 1 - clamp((f.t - .6) / .5, 0, 1); p.handL = mixA(p.handL, [.42, 1.5, .12], q); p.handR = mixA(p.handR, [-.42, 1.45, .15], q); p.chest = mixA(p.chest, [0, 1.22, -.12], q); p.pelvis = mixA(p.pelvis, [0, .83, 0], q); p.headRot = [-.2 * q, .3 * S(f.t * 18) * q, 0]; }
      p.pitchL = L.pit * (1 - b); p.pitchR = mix(R.pit, cap ? .4 : 0, b); p.kneeL = [.1 + .25 * b, .1 * b, 1]; p.kneeR = [-.1 - .3 * b, .1 * b, 1]; p.poleL = [.8, -.4, -.8]; p.poleR = [-.8, -.6, -.4]; a.face(ow || (cap && b > .5) ? 'open' : 'flat'); posePerson(a.ch, p);
      a.px = f.x; a.pz = f.z;
      o.position.set(f.x, gy + (ow ? .28 * S(clamp(f.t / .35, 0, 1) * Math.PI) : 0), f.z); o.rotation.set(0, f.yaw, 0);
    }
  }
  const kindKey = f => f.kind === 'teen' ? 'teen' + f.look : f.kind, make = f => f.kind === 'gull' ? actor('gull_fly', gRig(true), SCALE.gull) : f.kind === 'raccoon' ? actor('raccoon', RC_RIG, SCALE.raccoon) : actor(f.look ? 'teen_long' : 'teen_cap', H_RIG, SCALE.teen);

  // ---- events from the rules ----
  const SANDC = ['#f1e3c2', '#e6d2a4', '#fbf2dc'];
  function event(e) {
    if (e.k === 'hit') { const b = bursts.find(q => q.life <= 0) || bursts[0]; b.position.set(e.x, ground(e.x, e.z) + (e.kind === 'gull' ? e.y : e.kind === 'raccoon' ? .8 : 1.1), e.z); b.life = .13; b.k = e.heavy ? .95 : .62; b.rotation.z = Math.random() * 6; puff(b.position.x, b.position.y, b.position.z, e.heavy ? 14 : 7, e.kind === 'gull' ? { sp: 3, up: 1.6, g: 2.2, life: .9, r: .075, flat: .35, c: ['#f6f3ea', '#dfe3e2', '#a7b1b6'] } : { sp: 3.4, up: 2, r: .07, c: SANDC }); shake = Math.max(shake, e.heavy ? .34 : .1); }
    if (e.k === 'slam') { const y = ground(e.x, e.z) + .05; ringAt(e.x, y, e.z, 1.95, .34); puff(e.x, y, e.z, 18, { sp: 4.6, up: 1.5, r: .11, life: .5, c: SANDC }); shake = Math.max(shake, .16); }
    if (e.k === 'saved') { for (const [d, R] of [[0, .9], [.0, 1.5]]) ringAt(e.x + .4, .05, e.z, R, .7 + R * .2); puff(e.x + .3, .1, e.z, 12, { sp: 1.8, up: 2.6, r: .06, life: .6, c: ['#ffffff', '#cfe9ee', '#a9d2c6'] }); }
    if (e.k === 'lost') notes.push({ x: e.x, z: e.z, y: e.y || 0, t: 1.3 });
    if (e.k === 'grab' || e.k === 'bump' || e.k === 'hatch') puff(e.x, ground(e.x, e.z) + .08, e.z, 7, { sp: 1.6, up: 1.1, r: .07, c: SANDC });
  }
  // ---- camera ----
  const eye = new THREE.Vector3(-9, 0, 0), dir = new THREE.Vector3(), tmp = new THREE.Vector3(); let shake = 0, W = 1, H = 1, dpr = 1, size = 0;
  function resize() { W = canvas.clientWidth; H = canvas.clientHeight; if (!W || !H) return; gl.setPixelRatio(dpr); gl.setSize(W, H, false); const q = Math.min(2, devicePixelRatio || 1); over.width = W * q; over.height = H * q; over.q = q; cam.aspect = W / H; cam.setViewOffset(W, H, 0, -H * .05, W, H); }
  const project = (x, y, z) => { tmp.set(x, y, z).project(cam); return [(tmp.x + 1) * W / 2, (1 - tmp.y) * H / 2]; };
  const ray = new THREE.Raycaster(), plane = new THREE.Plane(new THREE.Vector3(0, 1, 0), 0), hit = new THREE.Vector3(), ndc = new THREE.Vector2();
  function aim(mx, my) { ndc.set(mx / W * 2 - 1, 1 - my / H * 2); ray.setFromCamera(ndc, cam); plane.constant = -.75; return ray.ray.intersectPlane(plane, hit) ? [hit.x, hit.z] : [0, 0]; }
  function camera(s, dt, snap) {
    const p = s.ranger, tx = clamp(p.x * .6 - 3.4, -12.8, -4.2), tz = clamp(p.z * .42 - .2, -2.4, 2.4), k = snap ? 1 : 1 - Math.exp(-3.2 * dt); eye.x += (tx - eye.x) * k; eye.z += (tz - eye.z) * k;
    const dist = 25 * Math.max(1, 1.5 / cam.aspect), yaw = .14, pit = .78; shake *= Math.exp(-9 * dt); const sx = (Math.random() - .5) * shake, sy = (Math.random() - .5) * shake;
    cam.position.set(eye.x + S(yaw) * K(pit) * dist + sx, S(pit) * dist + sy, eye.z + K(yaw) * K(pit) * dist); cam.lookAt(eye.x + sx, .2 + sy, eye.z); cam.updateMatrixWorld();
    sun.target.position.set(eye.x, 0, eye.z - 1); sun.position.set(eye.x - 17, 32, eye.z + 14);
  }

  const notes = [];
  // ---- 2D overlay: timers, warnings, edge arrows, cursor ----
  function overlay(s, m, ui) {
    const q = over.q; ctx.setTransform(q, 0, 0, q, 0, 0); ctx.clearRect(0, 0, W, H); const u = Math.max(.75, H / 900); ctx.lineCap = 'round';
    const pad = 44 * u, top = Math.max(72, 92 * u), edge = (x, y, r, c) => { const off = x < pad || x > W - pad || y < top || y > H - pad; if (!off) return [x, y, r]; const ox = x, oy = y; x = clamp(x, pad, W - pad); y = clamp(y, top, H - pad); const a = Math.atan2(oy - y, ox - x); ctx.save(); ctx.translate(x, y); ctx.rotate(a); ctx.fillStyle = c; ctx.beginPath(); ctx.moveTo(r * 1.95, 0); ctx.lineTo(r * 1.15, -r * .6); ctx.lineTo(r * 1.15, r * .6); ctx.fill(); ctx.restore(); return [x, y, r]; };
    const disc = (x, y, r, c) => { ctx.fillStyle = c; ctx.beginPath(); ctx.arc(x, y, r, 0, 7); ctx.fill(); }, bang = (x, y, k, c) => { ctx.fillStyle = c; ctx.fillRect(x - 2.2 * k, y - 7.5 * k, 4.4 * k, 9 * k); ctx.beginPath(); ctx.arc(x, y + 5.6 * k, 2.5 * k, 0, 7); ctx.fill(); };
    for (const f of s.foes) if (f.kind === 'teen' && f.state === 'block') { const [x, y, r] = edge(...project(f.x, ground(f.x, f.z) + 1.95, f.z), 15 * u, '#26352f'); disc(x, y, r, '#26352f'); bang(x, y, u * .9, '#fffaf0'); }
    for (const t of s.turtles) {
      if (t.state !== 'held') continue; const last = t.by.state === 'away', r0 = last ? (19 + 2.5 * S(s.t * 19)) * u : 17 * u, [x, y, r] = edge(...project(t.x, ground(t.x, t.z) + t.y + (t.by.kind === 'gull' ? 1.35 : 1.05), t.z), r0, '#c14d38');
      if (last) { disc(x, y, r, '#c14d38'); ctx.strokeStyle = '#fffaf0'; ctx.lineWidth = 3 * u; ctx.beginPath(); ctx.arc(x, y, r - 3.5 * u, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * Math.max(0, 1 - t.danger)); ctx.stroke(); bang(x, y, u, '#fffaf0'); continue; }
      disc(x, y, r, '#fffaf0'); ctx.strokeStyle = '#c14d38'; ctx.lineWidth = 5 * u; ctx.beginPath(); ctx.arc(x, y, r - 3 * u, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * Math.max(.02, 1 - t.danger)); ctx.stroke(); bang(x, y, u, '#c14d38');
    }
    for (const n of notes) { n.t -= n.dt || 0; const [px, py] = project(n.x, n.y, n.z), x = clamp(px, pad, W - pad), y = clamp(py, top, H - pad), a = clamp(n.t / .3, 0, 1); ctx.globalAlpha = a; disc(x, y, 21 * u, '#fffaf0'); ctx.strokeStyle = '#26352f'; ctx.lineWidth = 3.5 * u; ctx.setLineDash([6 * u, 5.4 * u]); ctx.beginPath(); ctx.arc(x, y, 13 * u, 0, 7); ctx.stroke(); ctx.setLineDash([]); ctx.globalAlpha = 1; }
    if (m && ui.play) { const p = s.ranger, c = clamp((p.hold - .12) / (s.C.heavy.charge - .12), 0, 1), full = p.hold >= s.C.heavy.charge, R = 15 * u, circ = (r, w, col, k = 1) => { ctx.strokeStyle = col; ctx.lineWidth = w; ctx.beginPath(); ctx.arc(m[0], m[1], r, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * k); ctx.stroke(); }; circ(R, 7 * u, '#26352f'); circ(R, 3 * u, '#fffaf0'); disc(m[0], m[1], 4.5 * u, '#26352f'); disc(m[0], m[1], 2.2 * u, '#fffaf0'); if (c > 0) circ(R, (full ? 9 : 5) * u, full ? '#c14d38' : '#e08a63', c); }
  }

  // ---- frame ----
  let clock = 0, fresh = true, avg = 16, slow = 0;
  function reset(s) { for (const a of turtles) scene.remove(a.o); turtles = s.turtles.map(t => { const a = actor('turtle', T_RIG, SCALE.turtle); recolor(a, t.id % 4); return a; }); for (const [, a] of foes) scene.remove(a.o); foes = new Map(); for (let i = 0; i < MARK; i++) marks.setMatrixAt(i, Z); marks.instanceMatrix.needsUpdate = true; fresh = true; for (const b of bursts) { b.life = 0; b.visible = false; } }
  function frame(s, dt, m, ui) {
    clock += dt; const time = clock; for (const n of notes) n.dt = dt; while (notes.length && notes[0].t <= 0) notes.shift(); camera(s, dt, fresh); fresh = false; const bar = poseRanger(s.ranger, dt, time, ui.won); s.turtles.forEach((t, i) => drawTurtle(t, turtles[i], dt, time));
    for (const f of s.foes) { let a = foes.get(f); if (!a) { a = spare[kindKey(f)].pop() || make(f); a.o.visible = true; a.b = 0; foes.set(f, a); } drawFoe(f, a, dt, time); } for (const [f, a] of foes) if (!s.foes.includes(f)) { a.o.visible = false; a.flash(false); spare[kindKey(f)].push(a); foes.delete(f); }
    let di = 0; for (const f of s.foes) if (f.kind === 'gull' && f.state === 'dive' && f.target && di < 3) { const m2 = drops[di++], u = f.state === 'dive' ? clamp(f.t / 1.1, 0, 1) : 0, x = f.state === 'dive' ? f.target.x : f.x, z = f.state === 'dive' ? f.target.z : f.z; m2.visible = true; m2.position.set(x, ground(x, z) + .035, z); m2.scale.setScalar(mix(1.15, .5, u)); m2.material.opacity = mix(.16, .42, u); } for (; di < 3; di++) drops[di].visible = false;
    // swoosh follows the broom head
    const act = s.ranger.act, p = s.ranger; if (act && act.k === 'swat' && act.t > .05 && act.t < .26) { const u = ease((act.t - .05) / .12), sd = act.side, pos = arcG.attributes.position, fade = 1 - ease((act.t - .16) / .1); for (let i = 0; i <= 24; i++) { const v = i / 24, phi = sd * mix(-1.15, 1.15, u * v), a = p.yaw + phi, y = ground(p.x, p.z) + .95, r1 = 2.15, r0 = mix(2.1, 1.35, v); pos.setXYZ(i * 2, p.x + S(a) * r0, y, p.z + K(a) * r0); pos.setXYZ(i * 2 + 1, p.x + S(a) * r1, y, p.z + K(a) * r1); } pos.needsUpdate = true; arc.visible = true; arc.material.opacity = .75 * fade; } else arc.visible = false;
    for (let i = 0; i < N; i++) { const q = P[i]; if (q.life > 0) { q.life -= dt; q.vy -= q.g * dt; q.x += q.vx * dt; q.y += q.vy * dt; q.z += q.vz * dt; const gy = ground(q.x, q.z) + .02; if (q.y < gy) { q.y = gy; q.vy = 0; q.vx *= .8; q.vz *= .8; } const k = q.r * Math.min(1, q.life / q.max * 1.8); D.position.set(q.x, q.y, q.z); D.rotation.set(q.life * 6, q.life * 4, 0); D.scale.set(k, k * q.flat, k * (q.flat < 1 ? 2.2 : 1)); D.updateMatrix(); bitsM.setMatrixAt(i, q.life > 0 ? D.matrix : Z); q.was = true; } else if (q.was) { q.was = false; bitsM.setMatrixAt(i, Z); } } bitsM.instanceMatrix.needsUpdate = true;
    for (const b of bursts) if (b.life > 0) { b.life -= dt; b.visible = b.life > 0; b.quaternion.copy(cam.quaternion); b.rotateZ(b.life * 3); b.scale.setScalar(b.k * (1.3 - b.life * 3.5)); } for (const r of rings) if (r.life > 0) { r.life -= dt; const u = 1 - r.life / r.max; r.visible = r.life > 0; r.scale.setScalar(r.R * (.25 + .75 * ease(u))); r.material.opacity = .85 * (1 - u); }
    sea.position.x = .22 * S(time * .7); sea.position.y = .015 + .006 * S(time * .7 + 1); gl.render(scene, cam); overlay(s, m, ui); return bar;
  }
  // drop resolution before dropping frames
  function pace(ms) { avg += (ms - avg) * .04; if (avg > 24 && ++slow > 50) { slow = 0; if (dpr > .7) { dpr = Math.max(.7, dpr * .8); avg = 16; resize(); } else if (sun.shadow.mapSize.x > 1024) { sun.shadow.mapSize.set(1024, 1024); sun.shadow.map?.dispose(); sun.shadow.map = null; } } else if (avg < 22) slow = 0; }
  dpr = Math.min(devicePixelRatio || 1, 1.75); new ResizeObserver(resize).observe(canvas); resize();
  return { frame, reset, event, aim, project, resize, pace, gl, scene, cam, ranger, get W() { return W; }, get H() { return H; } };
}
