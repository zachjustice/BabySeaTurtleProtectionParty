// Materials, shadows, loading.
import * as THREE from '../lib/three.module.min.js';
import { GLTFLoader } from '../lib/GLTFLoader.js';
// Shading is done in sRGB: colour * (dark..lit).
const lin = (c, k) => new THREE.Color(c).multiplyScalar(k), SUN = lin('#fff0d4', .72), LOW = lin('#f0d9b8', .5), HIGH = lin('#e4ecee', .5);
const oetf = v => v <= .0031308 ? v * 12.92 : 1.055 * v ** (1 / 2.4) - .055, gain = c => 'vec3(' + c.toArray().map(v => (oetf(v * .4) / oetf(.4)).toFixed(4)).join() + ')';
export const SUN_FROM = new THREE.Vector3(-17, 32, 15);
const dirOf = v => v.clone().normalize().toArray().map(v => v.toFixed(5)).join(), DIR = dirOf(SUN_FROM);
export const uni = { live: { value: null }, fixed: { value: null }, liveM: { value: new THREE.Matrix4() }, fixedM: { value: new THREE.Matrix4() } };
const VERT = `attribute vec4 color;
#ifdef PAINT
varying vec3 vP;
#endif
varying vec3 vC, vN, vL, vF; varying float vK; uniform mat4 liveM, fixedM;
#include <skinning_pars_vertex>
void main() { vec3 transformed = position, objectNormal = normal;
#include <skinbase_vertex>
#include <skinnormal_vertex>
#include <skinning_vertex>
vec4 w = vec4(transformed, 1.); vec3 n = objectNormal;
#ifdef USE_INSTANCING
w = instanceMatrix * w; n = mat3(instanceMatrix) * n;
#endif
w = modelMatrix * w; vN = normalize(mat3(modelMatrix) * n); vec4 s = vec4(w.xyz + vN * .04, 1.); vL = (liveM * s).xyz; vF = (fixedM * s).xyz; vC = color.rgb; vK = color.a;
#ifdef PAINT
vP = position;
#endif
#ifdef USE_INSTANCING_COLOR
vC = instanceColor;
#endif
gl_Position = projectionMatrix * viewMatrix * w; }`;
const shade = (SUN, LOW, HIGH, from, plus = c => c.clone().add(SUN)) => `uniform highp sampler2DShadow live, fixed_; varying vec3 vC, vN, vL, vF; varying float vK;
#ifdef PAINT
varying vec3 vP;
#endif
#ifdef TINT
uniform vec4 tint;
#endif
void main() { vec3 n = normalize(vN), C = vC;
#ifdef PAINT
float blot = sin(vP.x * 21. + 1.) * sin(vP.z * 17. + 2.) * sin(vP.y * 9. + 1.) + n.y * .55 + .3 * sin(vP.x * 47. + vP.z * 39.) * step(n.y, .55); C = mix(mix(C, vec3(.8, .68, .95), .42), vec3(.541, .388, .659), smoothstep(.09, .15, blot));
#endif
#ifdef TINT
C = mix(C, tint.rgb * (.45 + .75 * dot(C, vec3(.3, .59, .11))), tint.a);
#endif
float s = smoothstep(-.06, .36, dot(n, vec3(${dirOf(from)})));
#ifdef SHADOWED
s *= texture(live, vL) * texture(fixed_, vF);
#endif
float up = n.y * .5 + .5; vec3 k = mix(mix(${gain(LOW)}, ${gain(HIGH)}, up), mix(${gain(plus(LOW))}, ${gain(plus(HIGH))}, up), s); gl_FragColor = vec4(C * mix(vec3(1.), k, vK), 1.); }`.replaceAll('fixed_', 'still'), SHADE = shade(SUN, LOW, HIGH, SUN_FROM);
const mat = (o, defines = {}, more = {}) => new THREE.ShaderMaterial({ uniforms: { live: uni.live, still: uni.fixed, liveM: uni.liveM, fixedM: uni.fixedM, ...more }, vertexShader: VERT, fragmentShader: SHADE, defines, ...o }), tinted = (r, g, b, a) => mat({}, { SHADOWED: 1, TINT: 1 }, { tint: { value: new THREE.Vector4(r, g, b, a) } });
export const TOON = mat({}, { SHADOWED: 1 }), PAINTED = mat({}, { SHADOWED: 1, PAINT: 1 }), SLOWED = tinted(.62, .8, 1.05, .5), SICK = tinted(.6, 1.05, .32, .72), GRASS = mat({ side: THREE.DoubleSide }), FLASH = mat({ fragmentShader: 'void main() { gl_FragColor = vec4(1., .973, .91, 1.); }' });
// The store is lit by a low evening sun.
export const EVENING_FROM = new THREE.Vector3(-13, 19, 17), EVENING = mat({ fragmentShader: shade(lin('#ffe2ae', .74), lin('#e6b79a', .42), lin('#d3cfe0', .46), EVENING_FROM) }, { SHADOWED: 1 });
// Realistic look for the turtle god and the mecha. c: colour, alpha glows. n: red and green normal, blue roughness, alpha metal.
// opt: wet 0..1, gain (brightness), glow (strength of the glowing parts), rim (warm light along the outline, on what faces up)
export function real(c, n, opt = {}) {
  return new THREE.ShaderMaterial({ uniforms: { live: uni.live, still: uni.fixed, liveM: uni.liveM, fixedM: uni.fixedM, tc: { value: c }, tn: { value: n }, wet: { value: opt.wet ?? 0 }, gain: { value: opt.gain ?? 1 }, glow: { value: opt.glow ?? 1 }, flash: { value: 0 }, waterY: { value: opt.waterY ?? -99 } },
    vertexShader: `varying vec2 vU; varying vec3 vN, vW, vL, vF; uniform mat4 liveM, fixedM;
#include <skinning_pars_vertex>
void main() { vec3 transformed = position, objectNormal = normal;
#include <skinbase_vertex>
#include <skinnormal_vertex>
#include <skinning_vertex>
vec4 w = modelMatrix * vec4(transformed, 1.); vN = normalize(mat3(modelMatrix) * objectNormal); vW = w.xyz; vU = uv; vec4 s = vec4(w.xyz + vN * .06, 1.); vL = (liveM * s).xyz; vF = (fixedM * s).xyz; gl_Position = projectionMatrix * viewMatrix * w; }`,
    fragmentShader: `uniform sampler2D tc, tn; uniform highp sampler2DShadow live, still; uniform float wet, gain, glow, flash, waterY; varying vec2 vU; varying vec3 vN, vW, vL, vF;
vec3 env(vec3 r, float a) { float h = r.y; vec3 sky = mix(vec3(.85, .80, .68), vec3(.30, .52, .72), smoothstep(-.05, .75, h)), land = vec3(.34, .27, .17); return mix(land, sky, smoothstep(-.12 - a * .6, .12 + a * .6, h)); }
void main() { vec4 C = texture2D(tc, vU), M = texture2D(tn, vU); vec3 col = pow(C.rgb, vec3(2.2)) * gain, g = normalize(vN), V = normalize(cameraPosition - vW);
vec3 px = dFdx(vW), py = dFdy(vW); vec2 ux = dFdx(vU), uy = dFdy(vU); vec3 a = cross(py, g), b = cross(g, px), T = a * ux.x + b * uy.x, B = a * ux.y + b * uy.y; float k = inversesqrt(max(max(dot(T, T), dot(B, B)), 1e-12));
vec2 q = M.xy * 2. - 1.; vec3 n = normalize(T * k * q.x + B * k * q.y * float(FLIP) + g * sqrt(max(.04, 1. - dot(q, q))));
float under = smoothstep(.5, -.1, vW.y - waterY), W = clamp(wet + under, 0., 1.), rough = clamp(M.z * mix(1., .55, W), .12, 1.), metal = M.w; col *= mix(1., .72, W * (1. - metal));
col *= mix(1., .12, C.a * (1. - min(glow, 1.))); vec3 L = vec3(${DIR}), H = normalize(L + V); float s = texture(live, vL) * texture(still, vF), nl = max(dot(n, L), 0.) * s, nv = max(dot(n, V), .03), nh = max(dot(n, H), 0.), al = rough * rough, a2 = al * al, D = a2 / (3.1416 * pow(nh * nh * (a2 - 1.) + 1., 2.)), kk = al * .5, G = .25 / ((nv * (1. - kk) + kk) * (max(dot(n, L), .03) * (1. - kk) + kk));
vec3 F0 = mix(vec3(.04 + .03 * W), col, metal), F = F0 + (1. - F0) * pow(1. - max(dot(V, H), 0.), 5.), Fe = F0 + (max(vec3(1. - rough), F0) - F0) * pow(1. - nv, 5.);
vec3 amb = mix(vec3(.36, .29, .20), vec3(.62, .70, .74), n.y * .5 + .5), sun = vec3(3.3, 2.95, 2.4);
vec3 o = col * (1. - metal) * (amb * .8 + sun * nl * .42) + min(D * G, 9.) * F * sun * nl * .8 + env(reflect(-V, n), rough) * Fe * mix(.9, .55, rough);${opt.rim ? ` o += vec3(1., .74, .42) * ${opt.rim.toFixed(3)} * pow(1. - max(dot(g, V), 0.), 2.5) * smoothstep(-.35, .5, g.y);` : ''}
o = o * (2.51 * o + .03) / (o * (2.43 * o + .59) + .14); o = pow(clamp(o, 0., 1.), vec3(1. / 2.2)); o = mix(o, min(C.rgb * (1. + .8 * glow), 1.), C.a * min(glow, 1.)); gl_FragColor = vec4(mix(o, vec3(1., .97, .91), flash), 1.); }`.replace('float(FLIP)', opt.flip ? '-1.' : '1.') });
}
// Sand and sea have light and fixed shadows baked in. Alpha: how much sun is left to block.
export function baked(map, x, z, w, d, dark) {
  return new THREE.ShaderMaterial({ uniforms: { map: { value: map }, live: uni.live, liveM: uni.liveM }, vertexShader: `varying vec2 u; varying vec3 vL; uniform mat4 liveM;
void main() { vec4 w = modelMatrix * vec4(position, 1.); u = (position.xz - vec2(${x.toFixed(1)}, ${z.toFixed(1)})) / vec2(${w.toFixed(1)}, ${d.toFixed(1)}); vL = (liveM * w).xyz; gl_Position = projectionMatrix * viewMatrix * w; }`,
    fragmentShader: `uniform sampler2D map; uniform highp sampler2DShadow live; varying vec2 u; varying vec3 vL;
void main() { vec4 c = texture2D(map, u); gl_FragColor = vec4(c.rgb * mix(vec3(1.), vec3(${dark}), (1. - texture(live, vL)) * clamp(c.a * 2. - 1., 0., 1.)), 1.); }` });
}
// shadows
// fixed: props and grass, drawn once. live: characters, every frame.
const depth = new THREE.ShaderMaterial({ colorWrite: false, vertexShader: `#include <skinning_pars_vertex>
void main() { vec3 transformed = position;
#include <skinbase_vertex>
#include <skinning_vertex>
vec4 w = vec4(transformed, 1.);
#ifdef USE_INSTANCING
w = instanceMatrix * w;
#endif
gl_Position = projectionMatrix * viewMatrix * modelMatrix * w; }`, fragmentShader: 'void main() {}' });
const BIAS = new THREE.Matrix4().set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5 - .0008, 0, 0, 0, 1);
export function shadowMap(gl, size, half, layer, name, from = SUN_FROM) {
  const t = new THREE.WebGLRenderTarget(size, size, { format: THREE.RedFormat, depthTexture: new THREE.DepthTexture(size, size) }), d = t.depthTexture; d.compareFunction = THREE.LessEqualCompare; d.minFilter = d.magFilter = THREE.LinearFilter;
  const cam = new THREE.OrthographicCamera(-half, half, half, -half, 5, 75); cam.layers.set(layer); uni[name].value = d;
  return (scene, x, z) => { cam.position.set(x, 0, z).add(from); cam.lookAt(x, 0, z); cam.updateMatrixWorld(); uni[name + 'M'].value.multiplyMatrices(BIAS, cam.projectionMatrix).multiply(cam.matrixWorldInverse);
    const bg = scene.background; scene.background = null; scene.overrideMaterial = depth; gl.setRenderTarget(t); gl.clear(); gl.render(scene, cam); gl.setRenderTarget(null); scene.overrideMaterial = null; scene.background = bg; };
}
// The level and the store share these materials but not their shadows. Call the result once to put a scene's own shadows in, and again to put the others back.
export function ownShadows() {
  const mine = { live: null, fixed: null, liveM: new THREE.Matrix4(), fixedM: new THREE.Matrix4() };
  return () => { for (const k in mine) [uni[k].value, mine[k]] = [mine[k], uni[k].value]; };
}
// files
const loader = new GLTFLoader();
// JSON because the artifact viewer refuses .glb files and data: requests
export async function loadModel(url) {
  const r = await fetch(url); if (!r.ok) throw new Error(url + ' ' + r.status); const j = await r.json(), at = j.buffers[0].uri = URL.createObjectURL(new Blob([Uint8Array.from(atob(j.buffers[0].uri.split(',')[1]), c => c.charCodeAt(0))]));
  try { const g = await loader.parseAsync(j, ''); g.scene.animations = g.animations; return g.scene; } finally { URL.revokeObjectURL(at); }
}
export async function loadPicture(url) {
  const r = await fetch(url); if (!r.ok) throw new Error(url + ' ' + r.status); const t = new THREE.Texture(await createImageBitmap(await r.blob(), { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }));
  t.flipY = false; t.minFilter = THREE.LinearMipmapNearestFilter; t.needsUpdate = true; return t;
}
