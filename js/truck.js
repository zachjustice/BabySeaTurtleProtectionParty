// The back of the truck at evening: the pegboard, the hook rack, the ranger and the clipboard. No rules and no text here: js/store.js says what to show.
// createLens() is only maths, so the store can place its buttons even when this scene can't be drawn.
import * as THREE from '../lib/three.module.min.js';
import { mergeGeometries } from '../lib/BufferGeometryUtils.js';
import { EVENING, EVENING_FROM, uni, ownShadows, shadowMap } from './paint.js';
import { R_RIG, posePerson } from './pose.js';
import { RangerMotion } from './people.js';
import { ITEMS, ITEM } from './catalog.js';
const LIVE = 1, STILL = 2, PI = Math.PI, TAN = Math.tan(13 * PI / 180), S = Math.sin, K = Math.cos, clamp = (v, a, b) => Math.min(b, Math.max(a, v)), ease = t => t * t * (3 - 2 * t), near = (r, dt) => 1 - Math.exp(-r * dt), V = (...a) => new THREE.Vector3(...a);

// ---- where things are, in metres. BOARD.k: the board and all on it are drawn a little smaller, so the truck shows around it ----
export const ORDER = ['attacks', 'sorcery', 'weapons', 'turtles', 'beach'];
const BOARD = { y: 2.29, w: 4.9, h: 2.96, face: .075, k: .93 }, IN = { w: 4.66, h: 2.72 }, RACK = [3.32, 0, .3], RANGER = [4.5, 0, .3], HOOK_Y = [2.5, 1.7, .9], PIC_Z = .085, TURN = .78;
const CLIP = { d: 5.2, y: .1, w: 1.94, h: 2.12, paper: [1.74, 1.86, -.075] };
// Pictures: middle x and y on the board, width, height. Order is the order Tab goes in.
const wx = i => -1.85 + i * .925, WY = [1.02, .12, -.78], peg = (i, r) => [wx(i), WY[r], .74, .5];
export const BOARDS = {
  attacks: { color: '#83a06a', items: { combo: [-1.66, .27, 1.04, .7], dash: [-.77, -.6, 1.02, .54], jump: [0, .31, .84, .78], dashattack: [.77, -.6, 1.02, .54], slam: [1.68, .31, .84, .78] } }, // up, down, up, down, up: an arrow fits beside every tag
  sorcery: { color: '#7f719f', items: { fireball: [-1.6, .02, 1, 1.16], demon: [-.1, .02, 1.3, 1.22], god: [1.52, 0, 1.42, 1.2] } },
  weapons: { color: '#5a9d99', items: { shovel: peg(0, 0), hammer: peg(1, 0), ninja: peg(2, 0), buster: peg(3, 0), mecha: [wx(4) - .02, .52, .98, 1.3], paintgun: peg(0, 1), gun: peg(1, 1), rocket: peg(2, 1), ball: peg(0, 2), spear: peg(1, 2), boomerang: peg(2, 2), airhorn: peg(3, 2), broom: peg(4, 2) } },
  turtles: { color: '#5b8bb5', items: { faster: [-1.76, .74, .96, .74], sprint: [-.42, .74, .96, .74], heavier: [-1.76, -.5, .9, .82], bite: [-.55, -.5, .92, .82], turret: [.64, -.5, .9, .82], jets: [1.8, -.5, .92, .82] } },
  beach: { color: '#d39a5c', items: { headstart: [-1.76, .02, .98, 1.1], gopro: [-.6, .02, .98, 1.1], snack: [.58, .02, .98, 1.1], poison: [1.78, .02, .9, 1.1] } },
};
const HOME = Object.fromEntries(ORDER.flatMap(c => Object.keys(BOARDS[c].items).map(id => [id, c]))), at = id => BOARDS[HOME[id]].items[id];
// Lines between an item and what it needs, on one board. a and b are the ends.
export const ARROWS = ITEMS.flatMap(i => i.needs.map(n => {
  const [ax, ay, aw, ah] = at(n), [bx, by, bw, bh] = at(i.id), dx = bx - ax, dy = by - ay, l = Math.hypot(dx, dy), cut = (w, h) => Math.min(w / 2 / Math.max(Math.abs(dx / l), 1e-3), h / 2 / Math.max(Math.abs(dy / l), 1e-3)), flat = Math.abs(dy) < .1 || i.id === 'mecha', big = !['weapons', 'attacks'].includes(HOME[n]);
  if (i.id === 'mecha' && n === 'rocket') return { from: n, to: i.id, a: [ax + aw * .47, ay], b: [bx - bw * .5, ay], big };
  if (i.id === 'mecha') return { from: n, to: i.id, a: [ax + aw * .36, ay - .06], b: [bx - bw * .3, ay - .2], big };
  if (HOME[n] === 'attacks') return dy < 0 ? { from: n, to: i.id, a: [bx - .3, .12], b: [bx - .08, -.24], big } : { from: n, to: i.id, a: [ax + .08, -.24], b: [ax + .3, .12], big }; // above the lower picture
  if (i.id === 'bite' && n === 'faster') return { from: n, to: i.id, a: [-1.3, .2], b: [-.84, -.3], big };
  const p = cut(aw, ah) - (flat ? .03 : -.02), q = cut(bw, bh) - (flat ? .03 : .1), D = l - p - q, mid = (p + l - q) / 2, L = Math.max(D, big ? .3 : .22); return { from: n, to: i.id, a: [ax + dx / l * (mid - L / 2), ay + dy / l * (mid - L / 2)], b: [ax + dx / l * (mid + L / 2), ay + dy / l * (mid + L / 2)], big };
}));

export function createLens() {
  const cam = new THREE.PerspectiveCamera(26, 16 / 9, .5, 260), t = V(); let W = 1280, H = 720; cam.rotation.order = 'YXZ'; cam.position.set(1.115, 2.3, 9.9); cam.rotation.x = Math.atan2(1.85 - 2.3, 9.9); cam.layers.enable(LIVE); cam.layers.enable(STILL);
  const k = BOARD.k, px = v => { t.copy(v).project(cam); return [(t.x * .5 + .5) * W, (.5 - t.y * .5) * H]; }, scale = v => H / (2 * Math.tan(cam.fov * PI / 360) * -t.copy(v).applyMatrix4(cam.matrixWorldInverse).z);
  const rect = (v, w, h) => { const s = scale(v), [x, y] = px(v); return { x: x - w * s / 2, y: y - h * s / 2, w: w * s, h: h * s }; };
  const L = {
    cam, px, get W() { return W; }, get H() { return H; }, drop: 0, turn: 0, // drop: how far the clipboard is lowered. turn: how far the board is from upright.
    resize(w, h) { W = w; H = h; cam.aspect = w / h; cam.fov = 2 * Math.atan(Math.max(TAN, TAN * (16 / 9) / cam.aspect)) * 180 / PI; cam.updateProjectionMatrix(); cam.updateMatrixWorld(true); },
    item(id) { const [x, y, w, h] = at(id), c = K(L.turn), s = S(L.turn), z = BOARD.face + PIC_Z; return rect(V(x * k, BOARD.y + (y * c - z * s) * k, (y * s + z * c) * k), w * k, h * k); },
    point: (x, y) => px(V(x * k, BOARD.y + y * k, BOARD.face * k)), board: () => rect(V(0, BOARD.y, BOARD.face * k), BOARD.w * k, BOARD.h * k),
    hook: i => rect(V(RACK[0], HOOK_Y[i], RACK[2] + .08), .9, .76),
    clip: () => cam.localToWorld(V(0, CLIP.y - L.drop, -CLIP.d)), paper: () => rect(cam.localToWorld(V(0, CLIP.y + CLIP.paper[2] - L.drop, -CLIP.d + .03)), CLIP.paper[0], CLIP.paper[1]), wood: () => rect(L.clip(), CLIP.w, CLIP.h),
  }; L.resize(W, H); return L;
}

// ---- small solid shapes, coloured by vertex ----
function rbox(w, h, d, r = .04, seg = 2) {
  r = Math.min(r, w / 2, h / 2, d / 2); const n = seg * 2 + 1, g = new THREE.BoxGeometry(1, 1, 1, n, n, n), p = g.attributes.position, N = g.attributes.normal, half = .5 / n, q = V(), b = [w / 2 - r, h / 2 - r, d / 2 - r];
  for (let i = 0; i < p.count; i++) { const v = [p.getX(i), p.getY(i), p.getZ(i)], s = v.map(Math.sign); q.set(...v.map((e, k) => e - s[k] * half)).normalize(); p.setXYZ(i, b[0] * s[0] + q.x * r, b[1] * s[1] + q.y * r, b[2] * s[2] + q.z * r); N.setXYZ(i, q.x, q.y, q.z); } return g;
}
const cyl = (r1, r2, h, n = 18) => new THREE.CylinderGeometry(r1, r2, h, n), ball = (r, a = 14, b = 10) => new THREE.SphereGeometry(r, a, b), M4 = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler(), FLAT = [PI / 2, 0, 0], SIDE = [0, 0, PI / 2], ONE = [1, 1, 1];
// lit 0 keeps the flat colour
function paint(g, color, lit = 1) { const c = parseInt(color.slice(1), 16), n = g.attributes.position.count, a = g.attributes.color?.array || new Float32Array(n * 4); for (let i = 0; i < n; i++) a.set([(c >> 16) / 255, (c >> 8 & 255) / 255, (c & 255) / 255, lit], i * 4); g.setAttribute('color', new THREE.BufferAttribute(a, 4)); return g; }
function put(list, g, color, pos = [0, 0, 0], rot = [0, 0, 0], scale = ONE, lit = 1) { g.applyMatrix4(M4.compose(V(...pos), Q.setFromEuler(E.set(...rot)), V(...scale))); paint(g, color, lit); g.deleteAttribute('uv'); list.push(g.index ? g.toNonIndexed() : g); }
const solid = (list, layer = STILL) => { const m = new THREE.Mesh(mergeGeometries(list), EVENING); m.layers.set(layer); return m; };
const beam = (list, a, b, r, color) => { const A = V(...a), B = V(...b), d = B.clone().sub(A), g = cyl(r, r, d.length(), 8); g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(V(0, 1, 0), d.normalize())); put(list, g, color, A.add(B).multiplyScalar(.5).toArray()); };
const red = '#c9604a', deep = '#a5452f', cream = '#fbeccb', dark = '#38403f', chrome = '#d6d6c8', wood = '#b98350', plank = '#d3a26a', darkwood = '#8a5a36', gold = '#ecc05a';

// ---- cut-out pictures ----
const pics = {};
export const picture = id => pics[id] ??= (async () => {
  const r = await fetch(`pictures/${id}.webp`); if (!r.ok) throw new Error(id + ' ' + r.status); const src = await createImageBitmap(await r.blob());
  // where the drawing is inside its square, and its highest point: the peg goes there
  const n = 96, c = document.createElement('canvas'), x = c.getContext('2d', { willReadFrequently: true }); c.width = c.height = n; x.drawImage(src, 0, 0, n, n); const d = x.getImageData(0, 0, n, n).data; let a = n, b = 0, t = n, u = 0, top = [];
  for (let i = 0; i < n * n; i++) if (d[i * 4 + 3] > 120) { const X = i % n, Y = i / n | 0; a = Math.min(a, X); b = Math.max(b, X + 1); if (Y < t) t = Y; if (Y < t + 6) top.push(X); u = Math.max(u, Y + 1); }
  const T = new THREE.Texture(src); T.premultiplyAlpha = true; T.generateMipmaps = true; T.minFilter = THREE.LinearMipmapLinearFilter; T.anisotropy = 4; T.needsUpdate = true; return { T, box: [a / n, t / n, b / n, u / n], top: (top[top.length >> 1] + .5) / n };
})();
const CUT_V = 'varying vec2 u, q; void main() { u = uv; q = position.xy; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }';
const CUT_F = `uniform sampler2D map; uniform float lock, mine, glow, fade, shadow, bright; varying vec2 u, q;
float ring(float r) { float m = 0.; for (int i = 0; i < 12; i++) { float a = float(i) * .5236; m = max(m, texture2D(map, u + vec2(cos(a), sin(a)) * r, 0.).a); } return m; }
void main() { if (shadow > .5) { float a = 0.; for (int i = 0; i < 8; i++) { float t = float(i) * .7854; a += texture2D(map, u + vec2(cos(t), sin(t)) * .014, 2.).a; } gl_FragColor = vec4(vec3(.02, .07, .09), 1.) * a * .125 * .36 * fade; return; }
vec4 c = texture2D(map, u); float a0 = c.a, l = dot(c.rgb, vec3(.3, .59, .11)) / max(c.a, .01);
vec3 tarp = mix(vec3(.17, .24, .26), mix(vec3(l), c.rgb / max(c.a, .01), .5), .6) * .84 * c.a; float rope = max(smoothstep(.026, .014, abs(q.x + q.y * .9)), smoothstep(.026, .014, abs(q.x - q.y * .9))), twist = .84 + .16 * sin((q.x - q.y) * 190.);
c.rgb = mix(c.rgb, mix(tarp, vec3(.91, .79, .56) * twist * c.a, rope), lock);
if (mine > .01) c += vec4(1., .97, .88, 1.) * max(ring(.018), ring(.009)) * mine * (1. - a0); if (glow > .01) c += vec4(1., .95, .78, 1.) * ring(.022) * glow * (1. - min(1., c.a));
gl_FragColor = vec4(min(c.rgb * bright, vec3(c.a)), c.a) * fade; }`;
function cutout(shadow = false) {
  const m = new THREE.ShaderMaterial({ uniforms: { map: { value: null }, lock: { value: 0 }, mine: { value: 0 }, glow: { value: 0 }, fade: { value: 1 }, bright: { value: 1 }, shadow: { value: shadow ? 1 : 0 } }, vertexShader: CUT_V, fragmentShader: CUT_F, transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendEquation: THREE.AddEquation });
  const o = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), m); o.u = m.uniforms; o.size = [1, 1]; o.visible = false;
  // the biggest size that fits w by h
  o.show = async (id, w, h) => {
    if (o.pic === id) return; o.pic = id; if (!id) { o.visible = false; return; } const p = await picture(id).catch(() => null); if (o.pic !== id) return; if (!p) { o.visible = false; return; }
    const [a, b, c, d] = p.box, k = Math.min(w / (c - a), h / (d - b)), pad = .035, uv = o.geometry.attributes.uv, U0 = a - pad, U1 = c + pad, V0 = b - pad, V1 = d + pad; uv.setXY(0, U0, V0); uv.setXY(1, U1, V0); uv.setXY(2, U0, V1); uv.setXY(3, U1, V1); uv.needsUpdate = true;
    const W = (U1 - U0) * k, H = (V1 - V0) * k, P = o.geometry.attributes.position; P.setXYZ(0, -W / 2, H / 2, 0); P.setXYZ(1, W / 2, H / 2, 0); P.setXYZ(2, -W / 2, -H / 2, 0); P.setXYZ(3, W / 2, -H / 2, 0); P.needsUpdate = true; o.geometry.computeBoundingSphere();
    m.uniforms.map.value = p.T; o.size = [(c - a) * k, (d - b) * k]; o.top = [(p.top - (a + c) / 2) * k, o.size[1] / 2]; o.visible = true;
  }; return o;
}

// ---- what is painted on a board: holes, a line around the edge, a title and a quiet pattern ----
function sign(cat, name) {
  const c = document.createElement('canvas'), W = c.width = 1398, H = c.height = 816, x = c.getContext('2d'), u = 300; x.translate(W / 2, H / 2); x.lineCap = x.lineJoin = 'round';
  for (let i = -17; i <= 17; i++) for (let j = -9; j <= 9; j++) { const X = i * .1335 * u, Y = j * .1335 * u; x.fillStyle = 'rgba(255,250,235,.16)'; x.beginPath(); x.arc(X, Y + 1.6, 5.4, 0, 7); x.fill(); x.fillStyle = 'rgba(20,45,50,.5)'; x.beginPath(); x.arc(X, Y, 4.9, 0, 7); x.fill(); }
  const P = a => { x.strokeStyle = x.fillStyle = `rgba(255,246,222,${a})`; }, dot = (X, Y, a, b = a, r = 0) => { x.beginPath(); x.ellipse(X, Y, a, b, r, 0, 7); x.fill(); }, wave = (X, Y, n, w, a) => { x.beginPath(); x.moveTo(X, Y); for (let i = 0; i < n; i++) x.bezierCurveTo(X + (i + .3) * w, Y - a, X + (i + .7) * w, Y - a, X + (i + 1) * w, Y); x.stroke(); };
  P(.42); x.lineWidth = 5; x.beginPath(); x.roundRect(-W / 2 + 22, -H / 2 + 22, W - 44, H - 44, 26); x.stroke(); if (cat === 'weapons') return c;
  const tx = cat === 'turtles' ? 372 : 0, ty = cat === 'turtles' ? -238 : -282; x.font = '400 104px "Bagel Fat One"'; x.textAlign = 'center'; x.textBaseline = 'middle'; P(.94); x.fillText(name, tx, ty + 6); const half = x.measureText(name).width / 2 + 46;
  if (cat === 'attacks') { // three swings on both sides, the last one the biggest
    for (const s of [-1, 1]) for (let i = 0; i < 3; i++) { const X = tx + s * (half + 4 + i * 50), r = 24 + i * 11, w = 11 + i * 6; P(.36 + i * .1); x.beginPath(); x.moveTo(X, ty - r); x.quadraticCurveTo(X + s * w * 2.6, ty, X, ty + r); x.quadraticCurveTo(X + s * w * .7, ty, X, ty - r); x.fill(); }
  } else if (cat === 'sorcery') {
    P(.55); const star = (X, Y, r) => { x.beginPath(); for (let i = 0; i < 8; i++) { const a = i * PI / 4, q = i % 2 ? r * .32 : r; x.lineTo(X + S(a) * q, Y - K(a) * q); } x.fill(); }; for (const s of [-1, 1]) { star(tx + s * (half + 14), ty, 24); star(tx + s * (half + 70), ty - 22, 13); star(tx + s * (half + 78), ty + 24, 9); }
    x.lineWidth = 6; P(.55); for (const s of [-1, 1]) { x.beginPath(); x.arc(tx + s * (half + 138), ty, 27, 0, 7); x.stroke(); dot(tx + s * (half + 138), ty, 8); }
  } else if (cat === 'turtles') {
    P(.55); x.lineWidth = 8; wave(tx - 190, ty + 82, 7, 54, 24); P(.32); wave(tx - 163, ty + 114, 6, 54, 24);
  } else { // sun and waves
    P(.55); x.lineWidth = 8; for (const s of [-1, 1]) { wave(s > 0 ? tx + half : tx - half - 216, ty + 16, 4, 54, 24); P(.34); wave(s > 0 ? tx + half + 27 : tx - half - 189, ty + 44, 3, 54, 24); P(.55); }
  } return c;
}
const DECAL = 'uniform sampler2D map; uniform float bright; varying vec2 u; void main() { vec4 c = texture2D(map, u); gl_FragColor = vec4(c.rgb * bright, c.a); }';

// ---- the place around the board ----
const SEE = 'varying vec3 d; void main() { d = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }';
function place(scene, time) {
  const sky = new THREE.Mesh(new THREE.SphereGeometry(180, 24, 16), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, vertexShader: SEE, fragmentShader: `varying vec3 d;
void main() { vec3 n = normalize(d); float y = n.y; vec3 c = mix(vec3(1., .74, .5), vec3(.99, .84, .63), smoothstep(-.01, .07, y)); c = mix(c, vec3(.86, .85, .72), smoothstep(.05, .15, y)); c = mix(c, vec3(.55, .75, .75), smoothstep(.12, .36, y)); c += vec3(.12, .07, .0) * exp(-pow((n.x - .3) * 2.6, 2.)) * exp(-y * 9.); gl_FragColor = vec4(c, 1.); }` })); sky.renderOrder = -2; scene.add(sky);
  const land = new THREE.Mesh(new THREE.PlaneGeometry(400, 190).rotateX(-PI / 2).translate(0, 0, -76), new THREE.ShaderMaterial({ uniforms: { live: uni.live, still: uni.fixed, liveM: uni.liveM, fixedM: uni.fixedM, time },
    vertexShader: 'varying vec3 w, vL, vF; uniform mat4 liveM, fixedM; void main() { vec4 p = modelMatrix * vec4(position, 1.); w = p.xyz; vL = (liveM * p).xyz; vF = (fixedM * p).xyz; gl_Position = projectionMatrix * viewMatrix * p; }',
    fragmentShader: `uniform highp sampler2DShadow live, still; uniform float time; varying vec3 w, vL, vF;
float h(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float n(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(h(i), h(i + vec2(1, 0)), f.x), mix(h(i + vec2(0, 1)), h(i + vec2(1, 1)), f.x), f.y); }
void main() { vec2 p = w.xz; float shore = -9.2 + .7 * sin(p.x * .21) + .3 * sin(p.x * .57 + 1.) + .22 * sin(time * .7 + p.x * .1), s = p.y - shore; vec3 c;
if (s > 0.) { float a = n(p * vec2(.35, .9)), b = n(p * vec2(1.6, 6.) + a * 3.); c = mix(vec3(.945, .82, .6), vec3(.975, .88, .68), a); c -= .028 * smoothstep(.45, .75, b); c = mix(c, vec3(.79, .65, .46), smoothstep(2.4, .5, s) * .85);
float g = h(floor(p * 34.)); c *= 1. - .1 * step(.985, g) * smoothstep(16., 6., length(p - vec2(cameraPosition.x, 9.)));
float sh = 1.; if (vF.x > 0. && vF.x < 1. && vF.y > 0. && vF.y < 1.) sh = texture(still, vF); if (vL.x > 0. && vL.x < 1. && vL.y > 0. && vL.y < 1.) sh *= texture(live, vL); c *= mix(vec3(.66, .62, .7), vec3(1.), sh); }
else { float f = -s; c = mix(vec3(.62, .82, .76), vec3(.3, .62, .64), smoothstep(.3, 7., f)); c = mix(c, vec3(.17, .45, .52), smoothstep(8., 34., f)); c = mix(c, vec3(.55, .6, .56), smoothstep(40., 170., f));
float r = n(vec2(p.x * .16, p.y * 1.1 + time * .25)); c += .07 * smoothstep(.58, .8, r); float gl = n(vec2(p.x * .5, p.y * 2.2 - time * .4)); c += vec3(.55, .36, .16) * smoothstep(.8, .95, gl) * smoothstep(3., 30., f) * .6; c = mix(c, vec3(1., .96, .87), smoothstep(.4, .28, abs(f - .3 - .12 * n(p * 3.)))); }
gl_FragColor = vec4(c, 1.); }` })); land.renderOrder = -1; scene.add(land);

  const far = []; // headland, lighthouse, clouds
  put(far, ball(1, 32, 16), '#a9b48c', [34, -1, -74], [0, 0, 0], [30, 6.4, 8], .35); put(far, ball(1, 32, 16), '#bdbb95', [-46, -1, -88], [0, 0, 0], [44, 5.2, 8], .3); put(far, ball(1, 24, 12), '#94a67f', [52, -1, -70], [0, 0, 0], [22, 5, 7], .4);
  const LX = 25.5; ['#fff3dc', '#dc6b50', '#fff3dc', '#dc6b50'].forEach((c, i) => put(far, cyl(1.15 - i * .13, 1.28 - i * .13, 1.75, 20), c, [LX, 5.1 + i * 1.75, -70], [0, 0, 0], ONE, .7));
  put(far, cyl(1.15, 1.15, .25), '#4a5a55', [LX, 11.35, -70]); put(far, cyl(.6, .6, 1.2), '#ffe28a', [LX, 12, -70], [0, 0, 0], ONE, 0); put(far, new THREE.ConeGeometry(1, 1, 20), '#dc6b50', [LX, 13.1, -70]);
  for (const [x, y, z, k] of [[-30, 25, -110, 1], [31, 23.5, -115, .9]]) for (const [a, b, r] of [[-4, 0, 2.2], [-1.2, 1.2, 3], [2.2, .6, 2.6], [5, 0, 1.8]]) put(far, ball(r, 16, 10), '#ffeed6', [x + a * k, y + b * k, z], [0, 0, 0], [k * 1.25, k * .72, k * .5], .25);
  const farM = solid(far, 0); farM.frustumCulled = false; scene.add(farM);

  const T = []; // the truck, tail toward the camera. It is wider than the board, so its sides, lights and wheels show around it.
  for (const s of [-1, 1]) {
    put(T, rbox(.4, 1.9, 4.1, .12, 3), red, [s * 2.86, 1.95, -2.05]); put(T, rbox(.5, .16, 4.16, .07, 3), deep, [s * 2.86, 2.94, -2.05]); put(T, rbox(.4, .12, 4.12, .05), cream, [s * 2.9, 1.72, -2.05]);
    put(T, rbox(.56, 2.05, .3, .12, 3), red, [s * 2.86, 1.9, -.02]); put(T, rbox(.4, 1.02, .06, .03), chrome, [s * 2.9, 2.18, .13]); put(T, rbox(.32, .56, .06, .03), '#ff5b3d', [s * 2.9, 2.36, .16], [0, 0, 0], ONE, .1); put(T, rbox(.32, .28, .06, .03), '#ffd98a', [s * 2.9, 1.89, .16], [0, 0, 0], ONE, 0);
    put(T, rbox(.56, .62, 2, .12, 3), red, [s * 2.5, 1.35, -1.5]);
    for (const z of [-1.5, -6.1]) { put(T, rbox(.62, .5, 2.2, .24, 3), red, [s * 2.98, 1.5, z]); put(T, cyl(.78, .78, .66, 30), dark, [s * 2.72, .77, z], SIDE); put(T, cyl(.42, .42, .7, 22), chrome, [s * 2.72, .77, z], SIDE); put(T, cyl(.18, .22, .76, 14), red, [s * 2.72, .77, z], SIDE); }
  }
  put(T, rbox(5.6, .2, 4.1, .05), deep, [0, 1.08, -2.05]); put(T, rbox(5.3, .62, .3, .1, 3), '#d96f56', [0, .92, 0], [0, 0, 0], ONE, .6); put(T, rbox(3.6, .13, .04, .02), cream, [0, .96, .15], [0, 0, 0], ONE, .6);
  put(T, rbox(4.5, .26, .3, .12, 3), '#e6e4d6', [0, .5, .16], [0, 0, 0], ONE, .6); put(T, rbox(.78, .3, .04, .03), '#f7dc8c', [0, .5, .33], [0, 0, 0], ONE, .4); put(T, rbox(.54, .07, .05, .02), '#6b7a63', [0, .5, .335]);
  { const st = new THREE.Shape(); for (let i = 0; i < 10; i++) { const a = PI / 2 + i * PI / 5, q = i % 2 ? .1 : .22; st[i ? 'lineTo' : 'moveTo'](K(a) * q, S(a) * q); } put(T, new THREE.ExtrudeGeometry(st, { depth: .03, bevelEnabled: false }), gold, [0, .95, .17], [0, 0, 0], ONE, .3); }
  put(T, rbox(5.7, 1.9, 2, .2, 3), red, [0, 2, -5.1]); put(T, rbox(5.1, 1.75, 1.9, .34, 3), red, [0, 3.75, -5.1]); put(T, rbox(5.16, .2, 1.96, .1, 3), cream, [0, 4.62, -5.1]); put(T, rbox(4.1, .95, .05, .1), '#9fc9c4', [0, 3.68, -4.13]); put(T, rbox(5.5, 1.5, 2.6, .3, 3), red, [0, 1.8, -6.9]);
  for (const x of [-1.2, 0, 1.2, 2.1, -2.1]) put(T, rbox(.34, .16, .2, .06), '#ffc35a', [x, 4.8, -4.4], [0, 0, 0], ONE, .1);
  const truck = solid(T); truck.position.set(-.19, 0, -1.75); scene.add(truck); // far enough back for the board to swing over

  // poles, lights and flags
  const L = [], cords = [], flags = [], bulbs = [], tint = ['#dc5f4c', '#ecb84f', '#5fa283', '#fff0d2', '#8d7ba4'], poles = [[-12, 3.9, -.9], [-3.9, 4.1, -.9], [6.1, 4.1, -.9], [14, 3.9, -.9]]; let k0 = 0;
  poles.forEach(([x, y, z]) => { beam(L, [x, 0, z], [x, y + .1, z], .05, plank); put(L, ball(.085), red, [x, y + .16, z]); });
  for (let i = 0; i < poles.length - 1; i++) {
    const a = V(...poles[i]), b = V(...poles[i + 1]), len = a.distanceTo(b), sag = Math.min(.62, len * .1), arc = (up, back) => new THREE.QuadraticBezierCurve3(a.clone().add(V(0, up, back)), a.clone().add(b).multiplyScalar(.5).add(V(0, up - sag * 2, back)), b.clone().add(V(0, up, back))), c = arc(-.28, .03), c2 = arc(0, -.03);
    put(cords, new THREE.TubeGeometry(c, 20, .011, 5), '#5a4a3c'); const n = Math.max(3, Math.round(len / .5)); for (let k = 1; k < n; k++) bulbs.push(c.getPointAt(k / n).add(V(0, -.06, 0)));
    put(cords, new THREE.TubeGeometry(c2, 20, .01, 5), cream); const m = Math.round(len / .34); for (let k = 0; k < m; k++) { const p = c2.getPointAt((k + .5) / m), f = new THREE.BufferGeometry(), w = .12, h = .27; f.setAttribute('position', new THREE.Float32BufferAttribute([-w, 0, 0, w, 0, 0, 0, -h, 0, w, 0, 0, -w, 0, 0, 0, -h, 0], 3)); f.setAttribute('normal', new THREE.Float32BufferAttribute(Array(6).fill([0, .2, 1]).flat(), 3)); put(flags, f, tint[k0++ % 5], p.toArray(), [.1, S(k * 2.1) * .2, 0]); }
  }
  scene.add(solid(L), solid(flags, 0), solid(cords, 0)); // cords and flags are too thin for the shadow map: their shadows would be broken dark lines on the truck
  const lamp = new THREE.InstancedMesh(ball(.05, 10, 8), new THREE.MeshBasicMaterial({ color: new THREE.Color().setStyle('#fff0b4') }), bulbs.length); bulbs.forEach((p, i) => lamp.setMatrixAt(i, M4.makeTranslation(p))); lamp.frustumCulled = false; scene.add(lamp);
  const halo = new THREE.Points(new THREE.BufferGeometry().setFromPoints(bulbs), new THREE.ShaderMaterial({ uniforms: { px: { value: 1 } }, vertexShader: 'uniform float px; void main() { vec4 v = modelViewMatrix * vec4(position, 1.); gl_Position = projectionMatrix * v; gl_PointSize = px * .55 / -v.z; }', fragmentShader: 'void main() { float d = max(0., 1. - 2. * length(gl_PointCoord - .5)); gl_FragColor = vec4(1., .72, .34, d * d * .55); }', transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })); halo.frustumCulled = false; halo.renderOrder = 3; scene.add(halo);

  const G = [], c = ['#93a56f', '#a3ad72', '#7f9764', '#b9b27a']; let s = 5; const r = () => (s = s * 16807 % 2147483647) / 2147483647; // grass and shells
  for (const [x, z] of [[-3.9, -.9], [-4.3, -2.6], [6.2, -3.4], [5.3, -5.4], [7.2, -1.6], [4.1, -5.2], [-5.6, -3.6]]) for (let i = 0; i < 20; i++) { const a = r() * 6.28, q = r() * .26, h = .5 + r() * .55, t = (r() - .5) * .8; put(G, new THREE.ConeGeometry(.022, h, 3).translate(0, h / 2, 0), c[i % 4], [x + K(a) * q, -.02, z + S(a) * q], [t * .7, 0, t]); }
  for (let i = 0; i < 14; i++) put(G, ball(.05 + r() * .04, 8, 6), ['#fbe9cf', '#e7a893', '#d9c39a'][i % 3], [(r() - .5) * 14 + 1, .01, r() * 2.5 + 1.5], [0, r() * 3, 0], [1.3, .45, 1]); scene.add(solid(G));
  return halo;
}

export async function createTruck(view, lens, names) {
  const { gl } = view, cam = lens.cam, scene = new THREE.Scene(), time = { value: 0 }, pause = () => new Promise(ok => setTimeout(ok, 30)); await Promise.all([document.fonts.load('104px "Bagel Fat One"'), pause()]);
  const calm = () => matchMedia('(prefers-reduced-motion:reduce)').matches, halo = place(scene, time); await pause();

  // ---- the board: two faces on one axle, in a stand on wheels ----
  const stand = [], P = BOARD.w * BOARD.k / 2 + .19; for (const s of [-1, 1]) { put(stand, rbox(.16, BOARD.y + .02, .18, .05), wood, [s * P, BOARD.y / 2 + .24, 0]); put(stand, cyl(.17, .17, .2, 22), darkwood, [s * P, BOARD.y, 0], FLAT); put(stand, cyl(.085, .1, .26, 18), gold, [s * P, BOARD.y, 0], FLAT); put(stand, cyl(.05, .05, .3, 12), '#8d8f84', [s * (P - .14), BOARD.y, 0], SIDE); put(stand, rbox(.17, .13, 1.3, .05), darkwood, [s * P, .25, 0]); for (const z of [-.54, .54]) { put(stand, cyl(.11, .11, .09, 18), dark, [s * P, .11, z], SIDE); put(stand, cyl(.045, .045, .11, 12), gold, [s * P, .11, z], SIDE); } }
  put(stand, rbox(P * 2, .1, .12, .04), wood, [0, .24, 0]); scene.add(solid(stand, LIVE));
  const board = new THREE.Group(), body = [], faces = [new THREE.Group(), new THREE.Group()]; board.position.y = BOARD.y; board.scale.setScalar(BOARD.k); faces[1].rotation.x = PI; put(body, rbox(IN.w + .06, IN.h + .06, BOARD.face * 2 - .02, .01), '#8f6a45');
  for (const s of [-1, 1]) { put(body, rbox(BOARD.w, .13, .2, .045), wood, [0, s * (BOARD.h / 2 - .06), 0]); put(body, rbox(.13, BOARD.h - .1, .2, .045), wood, [s * (BOARD.w / 2 - .06), 0, 0]); for (const t of [-1, 1]) for (const f of [-1, 1]) put(body, cyl(.028, .028, .02, 12), gold, [s * (BOARD.w / 2 - .065), t * (BOARD.h / 2 - .065), f * .1], FLAT); }
  board.add(solid(body, LIVE), ...faces); scene.add(board);
  const items = {}, arrows = [], sides = {}, brightOf = [];
  for (const cat of ORDER) {
    const B = BOARDS[cat], g = sides[cat] = new THREE.Group(), T = new THREE.CanvasTexture(sign(cat, names[cat])); T.anisotropy = 8; g.visible = false; faces[0].add(g);
    const base = new THREE.Mesh(paint(new THREE.PlaneGeometry(IN.w, IN.h), B.color), EVENING), art = new THREE.Mesh(base.geometry, new THREE.ShaderMaterial({ uniforms: { map: { value: T }, bright: { value: 1 } }, vertexShader: 'varying vec2 u; void main() { u = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }', fragmentShader: DECAL, transparent: true, depthWrite: false })); base.position.z = BOARD.face; base.layers.set(LIVE); art.position.z = BOARD.face + .003; art.renderOrder = 1; brightOf.push(art.material.uniforms.bright); g.add(base, art); g.userData = { T };
    for (const id in B.items) {
      const [x, y, w, h] = B.items[id], m = cutout(), sh = cutout(true), pin = new THREE.Mesh(mergeGeometries([paint(cyl(.022, .022, .1, 12).rotateX(PI / 2).translate(0, 0, .05), '#7d6a4a'), paint(ball(.034), gold).translate(0, 0, .11)].map(q => q.toNonIndexed())), EVENING), it = items[id] = { id, cat, x, y, w, h, m, sh, pin, k: 0, open: 0, hover: 0, lift: 0, lock: 0, mine: 0, want: { lock: 0, mine: 0 }, seed: Object.keys(items).length * 1.7 };
      m.renderOrder = 5; sh.renderOrder = 2; g.add(m, sh, pin); brightOf.push(m.u.bright);
    } await pause();
  }
  for (const a of ARROWS) { // flat wooden arrows
    const dx = a.b[0] - a.a[0], dy = a.b[1] - a.a[1], L = Math.hypot(dx, dy), k = a.big ? 1.3 : 1, w = .026 * k, hw = .078 * k, hl = .125 * k, s = new THREE.Shape(); [[0, -w], [L - hl, -w], [L - hl, -hw], [L, 0], [L - hl, hw], [L - hl, w], [0, w]].forEach(([x, y], i) => s[i ? 'lineTo' : 'moveTo'](x, y));
    const g = new THREE.ExtrudeGeometry(s, { depth: .022, bevelEnabled: true, bevelSize: .012, bevelThickness: .01, bevelSegments: 1 }), m = new THREE.Mesh(g, EVENING); m.position.set(a.a[0], a.a[1], BOARD.face + .012); m.rotation.z = Math.atan2(dy, dx); m.layers.set(LIVE); m.userData = a; sides[HOME[a.from]].add(m); arrows.push(m);
  }
  // front: the face that is up. show(cat) puts a category there.
  let front = 0, cat = null, flip = null; const set = c => { for (const k of ORDER) if (k !== cat || c !== cat) sides[k].visible = k === c; faces[front].add(sides[c]); cat = c; };

  // ---- ranger, rack, clipboard ----
  const ranger = view.actor('ranger', R_RIG, 1.12, scene); ranger.meshes.forEach(q => { q.material = EVENING; }); ranger.ch.traverse(q => { if (q.name === 'broom') q.visible = false; }); const motion = new RangerMotion(1.12), me = { x: RANGER[0], z: RANGER[2], yaw: -.2, vx: 0, vz: 0, act: null, hold: 0, cheer: 0, reach: 0, happy: false, a: 0, r: 0 };
  const R = []; put(R, rbox(.96, 2.62, .09, .04), '#e6bf84', [0, 1.72, 0]); put(R, rbox(1.08, .12, .16, .04), darkwood, [0, 3.04, 0]); for (const s of [-1, 1]) put(R, rbox(.09, 2.8, .14, .03), wood, [s * .5, 1.66, 0]); for (const y of [2.1, 1.3]) put(R, rbox(.92, .035, .11, .015), wood, [0, y, 0]);
  put(R, rbox(1.1, .12, .62, .04), darkwood, [0, .33, .02]); for (const s of [-1, 1]) for (const z of [-.2, .26]) { put(R, cyl(.17, .17, .09, 18), dark, [s * .5, .17, z], SIDE); put(R, cyl(.07, .07, .11, 12), gold, [s * .5, .17, z], SIDE); }
  const rack = new THREE.Group(); rack.add(solid(R, LIVE)); rack.position.set(...RACK); scene.add(rack);
  const pegs = []; put(pegs, new THREE.CircleGeometry(.042, 16), '#b98d55', [.014, -.02, .052], [0, 0, 0], ONE, .3); beam(pegs, [0, 0, .04], [0, 0, .15], .022, dark); put(pegs, ball(.035), gold, [0, 0, .16]); // draws its own small shadow
  const hooks = HOOK_Y.map(y => { const m = cutout(), s = cutout(true), peg = new THREE.Mesh(mergeGeometries(pegs), EVENING); m.renderOrder = 9; s.renderOrder = 6; rack.add(m, s, peg); return { m, s, peg, y: y + .07, id: null, hold: 0, hot: 0, want: 0, swing: 0 }; });
  const C = [], top = CLIP.h / 2; put(C, rbox(CLIP.w, CLIP.h, .07, .07, 3), '#b27a45', [0, 0, -.045], [0, 0, 0], ONE, .8); put(C, rbox(CLIP.w - .1, CLIP.h - .1, .02, .05), '#c08a52', [0, 0, -.018], [0, 0, 0], ONE, .7); put(C, rbox(CLIP.paper[0], CLIP.paper[1], .02, .008), '#f1e6cb', [.012, CLIP.paper[2] - .014, -.006], [0, 0, 0], ONE, .3); put(C, rbox(CLIP.paper[0], CLIP.paper[1], .02, .008), '#fffaf0', [0, CLIP.paper[2], .008], [0, 0, 0], ONE, .2);
  put(C, rbox(.8, .13, .09, .04, 3), '#c9cbc0', [0, top - .13, .05]); put(C, rbox(.62, .035, .03, .015), '#eceade', [0, top - .115, .096], [0, 0, 0], ONE, .5); put(C, rbox(.36, .15, .06, .05, 3), '#b4b8ae', [0, top - .03, .035]); put(C, cyl(.045, .045, .08, 18), '#b27a45', [0, top - .01, .035], FLAT); for (const s of [-1, 1]) put(C, cyl(.024, .024, .02, 12), '#8d8f84', [s * .31, top - .14, .098], FLAT);
  const clip = solid(C, 0); clip.visible = false; clip.rotation.copy(cam.rotation); scene.add(clip);
  // dims everything but the rack and the ranger
  const dim = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ uniforms: { a: { value: 0 }, k: { value: 640 } }, vertexShader: 'uniform float k; varying float x; void main() { x = position.x * k; gl_Position = vec4(position.xy, 0., 1.); }', fragmentShader: 'uniform float a; varying float x; void main() { gl_FragColor = vec4(.07, .13, .15, a * (1. - smoothstep(120., 275., x))); }', transparent: true, depthTest: false, depthWrite: false })); dim.frustumCulled = false; dim.renderOrder = 50; scene.add(dim);
  const N = 32, coinM = new THREE.InstancedMesh(new THREE.CylinderGeometry(.034, .034, .012, 14).rotateX(PI / 2), new THREE.ShaderMaterial({ vertexShader: 'varying vec3 n; void main() { n = mat3(instanceMatrix) * normal; gl_Position = projectionMatrix * modelViewMatrix * instanceMatrix * vec4(position, 1.); }', fragmentShader: 'varying vec3 n; void main() { gl_FragColor = vec4(mix(vec3(.78, .5, .16), vec3(1., .85, .42), abs(normalize(n).z)), 1.); }', depthTest: false, transparent: true }), N), coins = Array.from({ length: N }, () => ({ l: 0 })), D = new THREE.Object3D(); coinM.frustumCulled = false; coinM.renderOrder = 70; coinM.visible = false; scene.add(coinM);

  // ---- light ----
  const shadows = ownShadows(); shadows(); let live; try { live = shadowMap(gl, view.soft ? 1024 : 2048, 4.6, LIVE, 'live', EVENING_FROM); scene.updateMatrixWorld(true); shadowMap(gl, 2048, 12, STILL, 'fixed', EVENING_FROM)(scene, 0, -2); } finally { shadows(); }
  function draw() { shadows(); try { live(scene, 1.4, 0); gl.render(scene, cam); } finally { shadows(); } }

  // ---- movement ----
  const tweens = [], tween = (dur, fn, done) => { const t = { t: 0, dur: calm() ? .001 : dur, fn, done }; tweens.push(t); return t; }, closeAt = V(), tmp = V(), flyers = []; let still = 0, dirty = true;
  // pull back, swing over, a little too far, settle
  const KEYS = [[0, 0], [.17, -.11], [.62, PI + .1], [.82, PI - .035], [1, PI]], swing = t => { let i = 1; while (KEYS[i][0] < t && i < KEYS.length - 1) i++; const [a, u] = KEYS[i - 1], [b, v] = KEYS[i]; return u + (v - u) * ease(clamp((t - a) / (b - a), 0, 1)); };
  function begin(next, dir, fast, land) { flip = { t: 0, dir, next, fast, land, from: cat }; faces[1 - front].add(sides[next]); sides[next].visible = true; for (const id in items) items[id].hover = 0; land.go?.(); }
  function turn(next, dir, land) {
    if (!flip) { if (next !== cat) begin(next, dir, 1, land); return; } flip.after = null; if (next === flip.next) return;
    if (flip.t < .2 && next !== flip.from) { sides[flip.next].visible = false; flip.next = next; faces[1 - front].add(sides[next]); sides[next].visible = true; return; } // the other face is still out of sight
    flip.fast = 2.4; flip.after = [next, dir, 1.5, land];
  }
  function step(dt) {
    let busy = dirty || !!flip; dirty = false; const now = still < 20 ? dt * clamp((20 - still) * .5, 0, 1) : 0; still += dt; time.value += calm() ? 0 : now; const t = time.value; // the sea and the ranger come to rest when nobody touches anything
    if (now && !calm()) busy = true;
    for (let i = tweens.length - 1; i >= 0; i--) { const w = tweens[i]; busy = true; w.t += dt; const q = Math.min(1, w.t / w.dur); w.fn(q); if (q >= 1) { tweens.splice(i, 1); w.done?.(); } }
    if (flip) {
      const f = flip; f.t = Math.min(1, f.t + dt * f.fast / TURN); const a = swing(f.t); if (f.t > .6 && !f.hit) { f.hit = true; f.land.hit?.(); }
      board.rotation.x = front * PI + f.dir * a; lens.turn = f.dir * a; if (f.t >= 1) { sides[f.from].visible = false; front = 1 - front; cat = f.next; board.rotation.x = front * PI; lens.turn = 0; flip = null; if (f.after) begin(...f.after); else { for (const id in items) if (items[id].cat === cat) items[id].sway = 1; f.land.done(); } }
    }
    { const up = lens.turn, face = Math.abs(K(up)), lit = .62 + .38 * face; for (const b of brightOf) b.value = lit; }
    const slow = calm() ? 1e3 : 1; if (clip.visible) clip.position.copy(lens.clip());
    // ranger
    me.cheer = Math.max(0, me.cheer - dt); me.reach = Math.max(0, me.reach - dt); if (me.cheer || me.reach) busy = true; const m = motion.pose(me, Math.max(now, .0001), t), a = me.a += ((me.cheer > 0 ? 1 : 0) - me.a) * near(12, dt), r = me.r += ((me.reach > 0 ? 1 : 0) - me.r) * near(12, dt), wv = S(t * 11), lerp = (A, B, q) => A.map((v, i) => v + (B[i] - v) * q);
    posePerson(ranger.ch, { ...m.pose, handL: lerp([.235, .93, .06], [.36, 1.72 + .05 * wv, .1], a), handR: lerp(lerp([-.29, .84, .07], [-.5, 1.42, .16], r), [-.36, 1.72 - .05 * wv, .1], a), poleL: lerp([1, 0, -.5], [1, -.2, -.4], a), poleR: lerp([-.6, 0, -1], [-1, -.2, -.4], a) }); ranger.face(me.cheer > 0 || me.happy ? 'happy' : 'smile'); ranger.o.position.set(me.x, Math.abs(S(t * 11)) * .06 * a, me.z); ranger.o.rotation.y = me.yaw;
    // goods
    cam.localToWorld(closeAt.set((215 - 640) * TAN * 8 / 720, (360 - 352) * TAN * 8 / 720, -4)); board.updateMatrixWorld(true); let open = 0;
    for (const id in items) {
      const it = items[id], M = it.m; if (it.cat !== cat && it.cat !== flip?.next) continue; const go = (k, to, rate) => { const d = to - it[k]; if (Math.abs(d) < .002) it[k] = to; else { it[k] += d * near(rate * slow, dt); busy = true; } };
      go('k', it.open, 11); go('lift', it.hover && !it.open ? 1 : 0, 15); go('lock', it.open ? 0 : it.want.lock, 8); go('mine', it.open ? 0 : it.want.mine, 8); if (it.sway > .01) { it.sway *= Math.exp(-5 * dt); busy = true; } else it.sway = 0;
      M.position.set(it.x, it.y + it.lift * .04, BOARD.face + PIC_Z + it.lift * .14); if (it.k) { M.position.lerp(sides[it.cat].worldToLocal(tmp.copy(closeAt)), it.k); if (!calm()) M.position.y += it.k * S(t * 2.2 + it.seed) * .018; }
      const big = 335 * TAN * 8 / 720 / Math.max(...M.size) / BOARD.k; M.scale.setScalar((1 + it.lift * .08) * (1 - it.k) + big * it.k); M.rotation.set(cam.rotation.x * it.k, calm() ? 0 : S(t * 2.2 + it.seed) * .16 * it.k, (calm() ? 0 : it.sway * S(it.sway * 14 + it.seed) * .07) * (1 - it.k));
      const over = it.k > .01; if (over !== it.over) { it.over = over; M.material.depthTest = !over; M.renderOrder = over ? 60 : 5; } M.u.lock.value = it.lock; M.u.mine.value = it.mine; M.u.glow.value = it.lift; if (it.k) M.u.bright.value = 1;
      it.sh.visible = it.pin.visible = M.visible; it.sh.u.fade.value = 1 - it.k; it.sh.position.set(it.x + .045 + it.lift * .03, it.y - .055 - it.lift * .03, BOARD.face + .008); it.pin.position.set(it.x + (M.top?.[0] || 0), it.y + (M.top?.[1] || 0) - .035, BOARD.face); open = Math.max(open, it.k);
    }
    dim.material.uniforms.a.value = open * .62; dim.visible = open > .01;
    for (const h of hooks) { if (Math.abs(h.want - h.hot) > .002) busy = true; h.hot += (h.want - h.hot) * near(10 * slow, dt); if (h.want) busy = true; h.m.u.glow.value = h.hot; h.m.scale.setScalar(1 + h.hot * .05 * (calm() ? 0 : S(t * 6))); if (h.swing > 0) busy = true; h.swing = Math.max(0, h.swing - dt * 1.6); h.m.rotation.z = calm() ? 0 : S(h.swing * 20) * .14 * h.swing; h.m.u.fade.value = h.s.u.fade.value = h.hold ? 0 : 1;
      // the peg is at the picture's highest point, and the picture swings from it
      const [x, y] = h.id && h.m.top || [0, .26], c = K(h.m.rotation.z), s = S(h.m.rotation.z), Y = y - .035; h.peg.position.set(x, h.y + Y, 0); h.m.position.set(x - x * c + Y * s, h.y + Y - x * s - Y * c, .155); h.s.rotation.z = h.m.rotation.z; h.s.position.set(h.m.position.x + .035, h.m.position.y - .045, .06); }
    if (coinM.visible) { busy = true; let n = 0; coins.forEach((q, i) => { q.l -= dt; if (q.l > 0) { n++; q.v.y -= 3.2 * dt; q.p.addScaledVector(q.v, dt); D.position.copy(q.p); D.rotation.set(0, q.s * q.l * 9, q.s); D.scale.setScalar(Math.min(1, q.l * 4)); } else D.scale.setScalar(0); D.updateMatrix(); coinM.setMatrixAt(i, D.matrix); }); coinM.instanceMatrix.needsUpdate = true; coinM.visible = n > 0; } return busy;
  }
  const spot = id => items[id].m.getWorldPosition(V()), hookAt = i => hooks[i].m.getWorldPosition(V());
  // Load every picture now and draw one frame, so the first real one is quick.
  await Promise.all([...ITEMS.map(i => i.id), 'ak47', 'turret-paint', 'turret-laser', ...ITEM.demon.options.map(o => 'demon-' + o.id)].map(id => picture(id).catch(() => null))); for (const id in items) { const it = items[id]; await it.m.show(id, it.w, it.h); it.sh.show(id, it.w, it.h); if (it.m.u.map.value) gl.initTexture(it.m.u.map.value); await pause(); } for (const c of ORDER) { gl.initTexture(sides[c].userData.T); await pause(); }
  set('weapons'); step(0);
  return {
    // Moves everything and draws if something changed. Returns true when it drew.
    frame(dt) { const b = step(dt); if (b) draw(); return b; }, wake() { still = 0; }, redraw() { dirty = true; }, resize() { const h = lens.H; dim.material.uniforms.k.value = lens.W / 2 / Math.min(lens.W / 1280, h / 720); halo.material.uniforms.px.value = h * gl.getPixelRatio() / (2 * Math.tan(cam.fov * PI / 360)); dirty = true; },
    get cat() { return cat; }, get flipping() { return !!flip; }, get pictures() { return { gun: items.gun.m.pic, hooks: hooks.map(h => h.m.pic) }; }, // for tests
    turn, put(c) { if (flip) { sides[flip.next].visible = false; flip = null; } board.rotation.x = front * PI; lens.turn = 0; set(c); dirty = true; },
    // view: id -> { lock, mine }. pic: id -> picture. slots: weapon ids on the hooks, drawn with pic.
    show(look, pic, open, slots) { for (const id in items) { const it = items[id], p = pic(id); it.want = look(id); it.m.show(p, it.w, it.h).then(() => { dirty = true; }); it.sh.show(p, it.w, it.h); } for (const m of arrows) { const on = open(m.userData.from); if (m.userData.on !== on) { m.userData.on = on; paint(m.geometry, on ? '#ffd98a' : '#4b5a58', on ? .7 : .9); } } slots.forEach((w, i) => { const h = hooks[i], id = w && pic(w); if (h.id !== id) { h.id = id; h.m.show(id, .74, .52).then(() => { dirty = true; }); h.s.show(id, .74, .52); } }); dirty = true; },
    snap() { tweens.length = 0; flyers.splice(0).forEach(f => scene.remove(f)); for (const h of hooks) { h.hold = h.want = h.hot = 0; } for (const id in items) Object.assign(items[id], { k: 0, open: 0, hover: 0, lift: 0, lock: items[id].want.lock, mine: items[id].want.mine }); dirty = true; },
    open(id) { for (const k in items) { if (items[k].cat !== cat) items[k].k = 0; items[k].open = k === id ? 1 : 0; } dirty = true; }, hover(id) { for (const k in items) items[k].hover = k === id ? 1 : 0; }, glow(on) { hooks.forEach(h => { h.want = on ? 1 : 0; }); },
    spot, hookAt, size: id => BOARD.k * Math.max(...items[id].m.size) * items[id].m.scale.x, home: id => items[id].cat,
    // a weapon's picture travels from a point to a hook
    fly(id, from, size, i) { const h = hooks[i], f = cutout(); f.renderOrder = 65; f.material.depthTest = false; scene.add(f); flyers.push(f); h.hold = 1; me.reach = .8; f.show(id, .74, .52).then(() => { const s0 = size / Math.max(...f.size); tween(.5, q => { const e = ease(q), to = hookAt(i); f.position.lerpVectors(from, to, e); f.position.y += S(PI * e) * .35; f.scale.setScalar(s0 + (1 - s0) * e); f.rotation.set(0, 0, -6.283 * e * (from.distanceTo(to) > 1.2 ? 1 : 0)); }, () => { scene.remove(f); f.geometry.dispose(); f.material.dispose(); h.hold = 0; h.swing = 1; }); }); },
    clip(on, done) { me.happy = false; if (on) { clip.visible = true; lens.drop = calm() ? 0 : .5; tween(.45, q => { lens.drop = .5 * (1 - q) ** 3; }); } else if (clip.visible) tween(.62, q => { lens.drop = -.05 * S(clamp(q / .3, 0, 1) * PI) + 2.7 * clamp((q - .22) / .78, 0, 1) ** 2; }, () => { clip.visible = false; lens.drop = 0; done(); }); else done(); },
    unclip() { clip.visible = false; lens.drop = 0; dirty = true; }, cheer(s, happy = false) { me.cheer = s; me.happy = happy; },
    burst(p) { if (calm()) return; coins.forEach(q => { const a = Math.random() * 6.28, s = .5 + Math.random() * 1.1; Object.assign(q, { l: .7 + Math.random() * .5, p: p.clone(), v: V(K(a) * s, .7 + Math.random() * 1.3, S(a) * .2), s: Math.random() * 6 }); }); coinM.visible = true; },
  };
}
