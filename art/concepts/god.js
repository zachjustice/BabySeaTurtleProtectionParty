// The sea turtle god. Drawn as an old woodblock print: ink outlines, carved hatching, five colours.
// He moves in steps, 8 pictures a second, while everything else moves smoothly.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { cone, ell, box, flat3, blobGeo, group, put, rng, V, smin } from '../src/sdf.js';
import { ranger, turtle, raccoon, gull } from '../src/characters.js';
import { stand, burst, LAND, SEA, TURN } from './kit.js';
import { GAME } from './stage.js';
const INK = '#141a2e', INDIGO = '#1f3f66', BLUE = '#5f93a3', PALE = '#b9d3cb', BONE = '#f1e6c9', RED = '#cf4327', GOLD = '#f0b83c';
const seed = { value: 0 };
const NOISE = `float hash(vec3 p) { p = fract(p * .3183099 + .1); p *= 17.; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
vec3 hash3(vec3 p) { return fract(sin(vec3(dot(p, vec3(127.1, 311.7, 74.7)), dot(p, vec3(269.5, 183.3, 246.1)), dot(p, vec3(113.5, 271.9, 124.6)))) * 43758.5453); }
float noise(vec3 x) { vec3 i = floor(x), f = fract(x); f = f * f * (3. - 2. * f); return mix(mix(mix(hash(i), hash(i + vec3(1, 0, 0)), f.x), mix(hash(i + vec3(0, 1, 0)), hash(i + vec3(1, 1, 0)), f.x), f.y), mix(mix(hash(i + vec3(0, 0, 1)), hash(i + vec3(1, 0, 1)), f.x), mix(hash(i + vec3(0, 1, 1)), hash(i + vec3(1, 1, 1)), f.x), f.y), f.z); }
`;
const c3 = c => { const k = new THREE.Color(c).convertLinearToSRGB(); return `vec3(${k.r.toFixed(3)}, ${k.g.toFixed(3)}, ${k.b.toFixed(3)})`; };
// kind: skin (scales), shell (big plates), plain, water (stripes that run up the wave)
const mats = {};
function print(kind, color) {
  return mats[kind + color] ??= new THREE.ShaderMaterial({ side: THREE.DoubleSide, uniforms: { seed }, defines: { [kind.replace('face', 'skin').toUpperCase()]: 1, SCALE: kind === 'face' ? '1.75' : '1.5' }, vertexShader: NOISE + `
varying vec3 vP, vN, vW; varying vec2 vU; uniform float seed;
void main() { vec3 p = position; vP = p; p += (vec3(noise(p * 2.3 + seed), noise(p * 2.3 + seed + 9.), noise(p * 2.3 + seed + 5.)) - .5) * .035; vU = uv; vN = normalize(mat3(modelMatrix) * normal); vec4 w = modelMatrix * vec4(p, 1.); vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }`,
    fragmentShader: NOISE + `varying vec3 vP, vN, vW; varying vec2 vU; uniform float seed;
vec2 cells(vec3 x) { vec3 n = floor(x), f = fract(x), mr, mg; float md = 8.; for (int k = -1; k <= 1; k++) for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) { vec3 g = vec3(i, j, k), r = g + hash3(n + g) - f; float d = dot(r, r); if (d < md) { md = d; mr = r; mg = g; } } float e = 8.; for (int k = -1; k <= 1; k++) for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) { vec3 g = mg + vec3(i, j, k), r = g + hash3(n + g) - f; if (dot(mr - r, mr - r) > .0001) e = min(e, dot(.5 * (mr + r), normalize(r - mr))); } return vec2(e, hash(n + mg)); }
void main() { vec3 n = normalize(vN), v = normalize(cameraPosition - vW); if (dot(n, v) < 0.) n = -n;
  float lit = dot(n, normalize(vec3(-.45, .62, .5))) * .5 + .5, wob = noise(vP * 3. + seed * .7); vec3 col = ${c3(color)}, ink = ${c3(INK)}, bone = ${c3(BONE)};
  float lines = vP.y * 9. + 1.6 * noise(vP * .9) + .35 * wob + vP.z * 2.5;
#ifdef SKIN
  vec2 s = cells(vec3(abs(vP.x), vP.yz) * SCALE + 3.); float gap = smoothstep(.05, .075, s.x + (wob - .5) * .03); col = mix(bone, s.y > .62 ? ${c3(BLUE)} : col, gap);
#endif
#ifdef SHELL
  vec2 s = cells(vec3(abs(vP.x), vP.yz) * .8 + 1.5); col = mix(ink, s.y > .5 ? ${c3(BLUE)} : col, smoothstep(.02, .035, s.x)); lines = s.x * 26. + wob * .5;
  col = mix(col, bone, step(.03, s.x) * (1. - step(.055, s.x)));
#endif
#ifdef WATER
  float w = vU.x * 34. + .5 * sin(vU.y * 9. + vU.x * 20.) + wob * .25, st = abs(fract(w) - .5); col = mix(${c3(INDIGO)}, ${c3(BLUE)}, step(.23, st)); col = mix(col, ${c3(PALE)}, step(.38, st)); col = mix(col, bone, smoothstep(.97, .985, vU.y + (wob - .5) * .02)); lines = vU.x * 102.; lit = lit * .45 + .5; col = mix(col, bone, step(vW.y, .13 + .16 * noise(vec3(vW.xz * 2.2, seed))));
#endif
#ifndef PLAIN
  if (vW.y < .12 + .16 * noise(vec3(vW.xz * 2.2, seed))) col = bone; // foam at the waterline
#endif
  // carved shading: dark lines that get thicker away from the light
  float dark = smoothstep(.62, .12, lit), h = abs(fract(lines) - .5) * 2.; col = mix(col, ink, step(1. - dark * .95, h + .02) * step(.03, dark));
  col = mix(col, ink, 1. - smoothstep(.17, .2, dot(n, v) + (wob - .5) * .12));
  // paper and wood grain
  vec2 g = gl_FragCoord.xy; col += (noise(vec3(g.x * .012, g.y * .55, seed)) - .5) * .07 + (noise(vec3(g * .8, seed)) - .5) * .05;
  gl_FragColor = vec4(col, 1.); }` });
}
const outline = w => mats['o' + w] ??= new THREE.ShaderMaterial({ side: THREE.BackSide, uniforms: { seed }, vertexShader: NOISE + `uniform float seed; void main() { vec3 p = position; float k = .45 + 1.1 * noise(p * 1.7 + seed); p += (vec3(noise(p * 2.3 + seed), noise(p * 2.3 + seed + 9.), noise(p * 2.3 + seed + 5.)) - .5) * .035 + normal * ${w.toFixed(3)} * k; gl_Position = projectionMatrix * viewMatrix * modelMatrix * vec4(p, 1.); }`, fragmentShader: `void main() { gl_FragColor = vec4(${c3(INK)}, 1.); }` });
const cache = {};
const inked = (key, geo, kind, color, w = .05) => { const g = cache[key] ??= geo(); g.keep = true; const m = group(new THREE.Mesh(g, print(kind, color)), ...(w ? [new THREE.Mesh(g, outline(w))] : [])); m.children.forEach(q => { q.castShadow = false; }); return m; };
const chain = (pts, r0, r1, p = 1) => pts.slice(1).map((b, i) => { const n = pts.length - 1, r = t => r0 + (r1 - r0) * t ** p; return cone(pts[i], b, r(i / n), r((i + 1) / n)); });
const curve = (pts, n) => { const c = new THREE.CatmullRomCurve3(pts.map(p => V(...p))); return Array.from({ length: n + 1 }, (_, i) => c.getPoint(i / n).toArray()); };
const HEAD = [0, 4.55, 1.5];

function eye(p, n, r, red) { // round, bulging, slit pupil
  const q = new THREE.Quaternion().setFromUnitVectors(V(0, 0, 1), V(...n).normalize()), g = group(inked('eyeball', () => new THREE.SphereGeometry(1, 24, 16), 'plain', red ? RED : GOLD, .13), put(inked('pupil', () => new THREE.SphereGeometry(1, 16, 12), 'flatink', INK, 0), [0, 0, .5], null, [.2, .74, .56]), put(inked('shine', () => new THREE.SphereGeometry(1, 12, 8), 'plain', BONE, 0), [-.34, .42, .8], null, .13)); g.position.set(...p); g.quaternion.copy(q); g.scale.setScalar(r); return g;
}
function head(open) {
  // blunt turtle skull with a heavy brow and a hooked beak
  const g = group(), skull = [ell([0, .05, -.1], [1.12, .95, 1.15]), ell([0, -.02, .7], [.86, .68, .72]), ell([.62, .42, .55], [.42, .26, .5], [0, .5, -.45]), ell([-.62, .42, .55], [.42, .26, .5], [0, -.5, .45]), ell([.8, -.3, -.1], [.36, .42, .6]), ell([-.8, -.3, -.1], [.36, .42, .6])];
  g.add(inked('skull', () => blobGeo(skull, { k: .25, ks: .1, res: 90, sub: [ell([0, -.85, .8], [.72, .46, 1.3])] }), 'face', INDIGO));
  g.add(inked('beak', () => blobGeo([ell([0, -.06, 1.15], [.56, .4, .42]), cone([0, -.1, 1.45], [0, -.72, 1.6], .24, .04)], { k: .25, ks: .06, res: 60, sub: [ell([0, -.72, .95], [.52, .4, .62])] }), 'plain', BONE));
  for (const s of [1, -1]) g.add(put(inked('nostril', () => new THREE.SphereGeometry(1, 10, 8), 'flatink', INK, 0), [s * .15, .12, 1.5], [0, 0, s * .5], [.05, .09, .06]));
  const jaw = group(inked('jaw', () => blobGeo([ell([0, 0, .3], [.8, .26, 1.0]), cone([0, .02, 1.05], [0, .26, 1.38], .26, .06)], { k: .2, ks: .06, res: 64, sub: [ell([0, .28, .38], [.6, .26, .9])] }), 'plain', PALE));
  // real sea turtles have a throat full of spikes
  const sp = () => mergeGeometries(Array.from({ length: 34 }, (_, i) => { const a = i * 2.4, r = Math.sqrt((i + .5) / 34), c = new THREE.ConeGeometry(.06, .3, 7); c.translate(0, .12, 0); c.rotateX(-.45); c.translate(Math.cos(a) * r * .5, .03 + .16 * r * r, .4 + Math.sin(a) * r * .74); return c; }));
  jaw.add(inked('throat', () => blobGeo([ell([0, .02, .38], [.6, .1, .86])], { res: 36 }), 'plain', RED, 0), inked('spikes', sp, 'plain', BONE, .02)); jaw.position.set(0, -.55, -.05); jaw.rotation.x = .3 + open * .3; g.add(jaw);
  g.add(put(inked('mouth', () => blobGeo([ell([0, -.42, .25], [.66, .34, .95])], { res: 40 }), 'plain', '#7d1d1a', 0)));
  for (const s of [1, -1]) { g.add(put(inked('socket', () => new THREE.SphereGeometry(1, 20, 14), 'flatink', INK, 0), [s * .66, .12, .92], [0, s * .62, 0], [.46, .42, .26])); for (const [x, y, z, n, r, red] of [[.7, .12, .98, [.22, -.04, .97], .37, 0], [1.02, .36, .3, [1, .3, .35], .2, 1], [.66, .78, .5, [.5, .8, .6], .19, 1], [1.13, .0, -.1, [1, 0, .1], .16, 1]]) g.add(eye([s * x, y, z], [s * n[0], n[1], n[2]], r, red)); }
  g.add(eye([0, .72, .78], [0, .55, .8], .27, true));
  // heavy angry lids
  for (const s of [1, -1]) g.add(inked('lid' + s, () => blobGeo([ell([s * .7, .37, 1.03], [.46, .17, .4], [.25, s * .35, s * .5])], { res: 36 }), 'plain', INDIGO, .035));
  // coral antlers
  for (const s of [1, -1]) g.add(inked('coral' + s, () => { const b = (p, r0, r1) => chain(curve(p.map(q => [q[0] * s, q[1], q[2]]), 5), r0, r1); return blobGeo([...b([[.5, .7, -.2], [.8, 1.25, -.4], [1.05, 1.8, -.45], [1.05, 2.4, -.35]], .17, .06), ...b([[.85, 1.35, -.42], [1.3, 1.6, -.4], [1.5, 2.0, -.3]], .12, .05), ...b([[1.0, 1.8, -.45], [.75, 2.1, -.4], [.7, 2.35, -.35]], .1, .05), ...b([[1.35, 1.65, -.4], [1.7, 1.7, -.35]], .09, .05), ...b([[.62, .95, -.3], [.45, 1.35, -.3], [.4, 1.6, -.25]], .1, .05)], { k: .1, res: 80 }); }, 'plain', BONE, .035));
  return g;
}
function beard(t) {
  const g = group(), r = rng(8); for (let i = 0; i < 11; i++) { const x = (i / 10 - .5) * 1.5, L = 1.2 + r() * 1.1 - Math.abs(x) * .5, a = r() * 6.28, sw = Math.sin(t * 6.283 + a) * .22, pts = curve([[x, 0, .55 - x * x * .6], [x * 1.25 + sw * .4, -L * .35, .85], [x * 1.5 + sw, -L * .72, .6 + sw], [x * 1.7 + sw * 1.6 + (i % 2 ? .3 : -.3), -L, .95], [x * 1.7 + (i % 2 ? .55 : -.55), -L * .86, 1.2]], 12); g.add(inked('t' + i + '|' + t.toFixed(3), () => blobGeo(chain(pts, .15, .03), { k: .05, res: 46 }), 'plain', i % 3 ? BLUE : PALE, .035)); } return g;
}
function flipper(s, lift) {
  const g = group(), X = p => [p[0] * s, p[1], p[2]], P = [[0, 0, 0], [1.15, .5, .25], [2.1, 1.5, .4], [2.65, 2.75, .25], [2.75, 3.95, -.25]].map(X), c = curve(P, 9), R = [.62, .6, .58, .62, .66, .64, .56, .44, .28, .1];
  // a wide blade: thin front to back
  g.add(inked('flip' + s, () => { const L = c.slice(1).map((b, i) => cone(c[i], b, R[i], R[i + 1])), F = p => ({ f: (x, y, z) => { const u = Math.min(1, Math.max(0, y / 4)), zc = .3 * Math.sin(u * 3.1) - .25 * u * u; return p.f(x, y, (z - zc) / .42 + zc) * .55; }, lo: p.lo, hi: p.hi }); return blobGeo(L.map(F), { k: .2, res: 96, pad: .1 }); }, 'skin', INDIGO));
  for (const [i, o] of [[2, .5], [4, .55], [6, .5]]) { const a = c[i], b = c[i + 1], d = V(b[0] - a[0], b[1] - a[1], 0).normalize(), n = [s * d.y, -d.x * s * s, 0]; g.add(inked('claw' + s + i, () => blobGeo([cone([a[0] + n[0] * o * .8, a[1] + n[1] * o * .8 * s, a[2]], [a[0] + n[0] * (o + .55) + d.x * .1, a[1] + n[1] * (o + .55) * s - .25, a[2] + .1], .13, .015)], { res: 24 }), 'plain', BONE, .03)); }
  g.add(eye([c[5][0], c[5][1], c[5][2] + .32], [0, .1, 1], .23, true)); g.rotation.z = s * lift; return g;
}
function shell() {
  const g = group(), dome = [ell([0, 0, 0], [2.75, 1.95, 2.7]), ell([0, -.55, .1], [3.05, .8, 3.0])];
  g.add(inked('dome', () => blobGeo(dome, { k: .4, res: 96 }), 'shell', INDIGO, .07));
  const r = rng(5), sp = []; for (const [x, n] of [[0, 6], [-1.15, 5], [1.15, 5]]) for (let i = 0; i < n; i++) { const z = 1.7 - i * .78, y = 1.95 * Math.sqrt(Math.max(.05, 1 - (x / 2.75) ** 2 - (z / 2.7) ** 2)), k = x ? .75 : 1.15; sp.push([x, y - .15, z, k * (.8 + r() * .5)]); }
  g.add(inked('crags', () => mergeGeometries(sp.map(([x, y, z, k]) => blobGeo([cone([x, y, z], [x * 1.18, y + .75 * k, z - .5 * k], .36 * k, .03), cone([x + .15, y, z + .1], [x * 1.2 + .3, y + .42 * k, z - .1], .24 * k, .03)], { k: .06, res: 26 }))), 'plain', BLUE, .045)); return g;
}
// one great wave: profile swept along x, crest curls toward +z
const PROF = curve([[0, -1.9, 0], [.9, -1.2, 0], [2.2, -.6, 0], [3.35, .15, 0], [3.75, .95, 0], [3.45, 1.6, 0], [2.95, 1.85, 0], [2.6, 1.7, 0], [2.75, 1.25, 0], [2.6, .75, 0], [1.6, .35, 0], [.6, .75, 0], [0, 1.7, 0]], 44);
const TIP = 23;
function wave(key, L, H, bend) {
  const nx = 64, env = u => Math.sin(Math.PI * Math.min(1, Math.max(0, u))) ** .6 * (bend < 0 ? 1 : .82 + .18 * Math.sin(u * 9 + bend)), at = (u, j) => { const e = env(u), [y, z] = PROF[j]; return [(u - .5) * L, y * H * e - .1, z * (.12 + .88 * e) * H + bend * (u - .5) ** 2 * 6]; };
  const body = () => { const P = [], U = [], I = [], m = PROF.length; for (let i = 0; i <= nx; i++) for (let j = 0; j < m; j++) { P.push(...at(i / nx, j)); U.push(i / nx * L / 7, 1 - Math.abs(j - TIP) / TIP); } for (let i = 0; i < nx; i++) for (let j = 0; j < m - 1; j++) { const a = i * m + j, b = a + m; I.push(a, a + 1, b, b, a + 1, b + 1); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setIndex(I); g.computeVertexNormals(); return g; };
  // foam fingers
  const foam = () => { const r = rng(key.length * 7 + L | 0), G = [], n = Math.round(L * 3.4); for (let i = 0; i < n; i++) { const u = .02 + .96 * (i + r() * .6) / n, e = env(u), p = at(u, TIP - 1), k = (.2 + .16 * r()) * H * (.4 + .6 * e), parts = [ell(p, [k * .75, k * .6, k * .6])]; for (let q = 0; q < 3; q++) { const a = (q - 1) * .7 + (r() - .5) * .4, l = k * (1.5 + r() * .9), d = [Math.sin(a), -.15 - r() * .3, Math.cos(a)], m1 = p.map((v, w) => v + d[w] * l * .7), m2 = [m1[0] + d[0] * l * .25, m1[1] - l * .62, m1[2] + d[2] * l * .12]; parts.push(cone(p, m1, k * .42, k * .27), cone(m1, m2, k * .27, k * .05)); } G.push(blobGeo(parts, { k: k * .3, res: 24 })); const pb = at(u, TIP - 6); G.push(blobGeo([ell(pb, [k * .9, k * .5, k * .7])], { res: 12 })); } return mergeGeometries(G); };
  const spray = () => { const r = rng(3), G = []; for (let i = 0; i < L * 9; i++) { const u = .08 + r() * .84, p = at(u, TIP), s = .03 + r() * .07; G.push(new THREE.SphereGeometry(s * H, 8, 6).translate(p[0] + (r() - .5), p[1] + (r() - .35) * 1.3 * H, p[2] + r() * 1.1 * H)); } return mergeGeometries(G); };
  return group(inked(key, body, 'water', INDIGO, .05), inked(key + 'f', foam, 'plain', BONE, .03), inked(key + 's', spray, 'plain', BONE, .014));
}
const sunOf = g => { g.children.forEach(m => { m.userData.sun = true; }); return g; };
export function god(t = 0, o = {}) {
  const S = Math.sin(t * 6.283), C = Math.cos(t * 6.283), g = group(); seed.value = Math.round(t * 1000) % 97;
  g.add(put(shell(), [0, 1.9 + S * .06, -2.7], [-.75, 0, 0], 1.25));
  g.add(inked('neck', () => blobGeo([...chain(curve([[0, -.6, -1.4], [0, 1.4, -.7], [0, 3.0, .1], [0, 4.4, .8]], 7), 1.35, .95), ell([0, .4, -.4], [1.75, 1.3, 1.1])], { k: .4, res: 84, mod: (d, x, y, z) => d + .05 * Math.max(0, Math.sin((y + z * .35) * 7.5)) ** 3 }), 'skin', INDIGO));
  const hd = group(head(.6 + .4 * S), put(beard(Math.round(t * 8) / 8 % 1), [0, -.72, .35])); hd.position.set(.0, HEAD[1] + .1 * C, HEAD[2]); hd.rotation.set(.2 + .05 * S, .1 * C, .05 * S); hd.scale.setScalar(1.42); g.add(hd);
  for (const s of [1, -1]) { const f = flipper(s, .1 * S - .02); f.position.set(s * 1.55, 1.0, .2); f.rotation.y = -s * .2; f.scale.setScalar(1.45); g.add(f); }
  // red sun behind his head
  if (!o.noSun) { const rays = () => { const G = [new THREE.CircleGeometry(1.75, 64)]; for (let i = 0; i < 24; i++) { const a = i / 24 * 6.2832, w = .055; const s = new THREE.Shape(); s.moveTo(Math.cos(a - w) * 1.98, Math.sin(a - w) * 1.98); s.lineTo(Math.cos(a - w) * (i % 2 ? 2.5 : 2.95), Math.sin(a - w) * (i % 2 ? 2.5 : 2.95)); s.lineTo(Math.cos(a + w) * (i % 2 ? 2.5 : 2.95), Math.sin(a + w) * (i % 2 ? 2.5 : 2.95)); s.lineTo(Math.cos(a + w) * 1.98, Math.sin(a + w) * 1.98); G.push(new THREE.ShapeGeometry(s)); } return mergeGeometries(G); }; g.add(put(sunOf(inked('sun', rays, 'flatred', RED, 0)), [0, 5.6, .9], [0, 0, t * .5236], 1.5)); }
  if (!o.noWave) g.add(put(wave('wL', 6.6, 1.1, .25), [6.4, 0, 1.0 + .15 * S], [0, -.5, 0]), put(wave('wR', 6.6, 1.05, .25), [-6.4, 0, 1.0 - .15 * S], [0, .5, 0]), put(wave('wF', 9.5, .42, -.1), [0, 0, 3.6 + .12 * C]));
  return g;
}
// flat fills
for (const [k, c] of [['flatink' + INK, INK], ['flatred' + RED, RED]]) mats[k] = new THREE.ShaderMaterial({ side: 2, depthTest: !k.startsWith('flatred'), depthWrite: !k.startsWith('flatred'), uniforms: { seed }, vertexShader: k.startsWith('flatred') ? 'void main() { float s = length(modelMatrix[0].xyz), a = atan(modelMatrix[0].y, length(modelMatrix[0].xz)); mat2 r = mat2(cos(a), sin(a), -sin(a), cos(a)); gl_Position = projectionMatrix * (viewMatrix * modelMatrix * vec4(0., 0., 0., 1.) + vec4(r * position.xy * s, 0., 0.)); }' : 'void main() { gl_Position = projectionMatrix * viewMatrix * modelMatrix * vec4(position, 1.); }', fragmentShader: NOISE + `uniform float seed; void main() { vec2 g = gl_FragCoord.xy; vec3 c = ${c3(c)} + (noise(vec3(g.x * .012, g.y * .55, seed)) - .5) * .08; gl_FragColor = vec4(c, 1.); }` });

export function build(view, o) {
  const n = o.frames || 1, f = o.frame || 0, step = Math.floor(f / 3) * 3 / n, root = group(), G = god(step, { noWave: view === 'game' }), smooth = f / n;
  G.scale.setScalar(.7); // one size everywhere
  if (view === 'game') { G.position.set(2.7, -.1, .3); G.rotation.y = LAND + .7; }
  else { G.position.set(7.5, -.1, 0); G.rotation.y = LAND + (TURN[view] ?? 0); }
  root.add(G);
  if (view === 'hero' || view === 'clip' || view === 'game') {
    const X = view === 'game' ? -8.6 : -7, q = Math.sin(smooth * 6.283 * 2), r = ranger({ mouth: 'open', brow: .22, broom: { a: [-.36, 2.0 + .02 * q, .1], d: [.02, -1, .05], tR: .55 }, pose: { handL: [.42, 1.95 + .04 * q, .15], headRot: [-.2, 0, 0], pelvis: [0, .85 - .012 * (1 + q), 0], chest: [0, 1.23 - .012 * (1 + q), .0], footL: [.17, 0, 0], footR: [-.17, 0, 0] } });
    root.add(put(stand(r, X, view === 'game' ? 4.0 : -2.3, SEA - .3), null, null, 1.08));
    if (view === 'game') { // the tsunami: hits everyone except the hatchlings, who ride it
      const w = wave('tsunami', 9, .95, -.12); w.position.set(-5.2, .1, .5); w.rotation.y = LAND + .12; root.add(w);
      root.add(put(raccoon({ armL: [.36, .55, .1], armR: [-.36, .55, .1], look: [.3, -.2], step: .4 }), [-8.3, 1.7, -.7], [.5, 1.2, 1.1], 1.4), put(raccoon({ armL: [.36, .55, .1], armR: [-.36, .55, .1], step: -.4 }), [-8.1, 1.5, 1.9], [-.9, .4, -1.9], 1.4), put(gull({ fly: true, stun: true, open: true, flap: .7, legs: 1 }), [-8.2, 2.5, -3.2], [.4, .6, 2.3], 1.75), burst([-7.5, 1.9, -1.0], .5), burst([-7.3, 1.7, 1.7], .45));
      [[-4.75, 2.45, -1.2], [-4.3, 1.75, .3], [-4.8, 2.35, 1.7]].forEach(([x, y, z], i) => { const k = turtle({ variant: i, happy: 1, phase: i * 2, swim: true, tilt: .2 }); k.rotation.set(1.0, SEA + .25 * (i - 1), 0, 'YXZ'); k.position.set(x, y, z); k.scale.setScalar(1.3); root.add(k); });
    } else {
      const q2 = smooth * 6.283; root.add(put(raccoon({ armL: [.36, .55, .1], armR: [-.36, .55, .1], look: [.3, -.2], step: .4 }), [3.2, 2.7 + .2 * Math.sin(q2), -4.3], [.5, LAND, .7 + .25 * Math.sin(q2)], 1.6), put(gull({ fly: true, stun: true, open: true, flap: .5 + .5 * Math.sin(q2 * 4), legs: 1 }), [3.0, 3.1 + .2 * Math.cos(q2), 3.75], [.3, LAND, -.7 + .3 * Math.cos(q2)], 1.9));
    }
    if (view !== 'game') [[1.2, -.9], [2.4, 1.0], [.5, 2.6], [3.1, -2.2]].forEach(([x, z], i) => { const k = turtle({ variant: i, happy: i % 2 === 0, phase: smooth * 6.283 * 3 + i * 2, look: [.1 * q, 0], tilt: .25 }); root.add(put(stand(k, X + x * .8, z, SEA + (i - 1.5) * .12, .02), null, null, 1.3)); });
  }
  // the red sun is painted over the world and under everything else
  root.traverse(q => { if (q.isMesh && !q.renderOrder) q.renderOrder = q.userData.sun ? 1 : 2; });
  const cam = { hero: { t: [3, 2.55, 0], pitch: .06, dist: 24, fov: 24.5 }, clip: { t: [3, 2.55, 0], pitch: .06, dist: 24, fov: 24.5 }, game: GAME(-1.7, -.5) }[view] || { t: [7.5, 2.6, 0], pitch: view === 'top' ? .8 : .1, dist: 26, fov: 22 };
  return { root, cam: { shadow: 10, st: [-6, 0, 0], ...cam } };
}
