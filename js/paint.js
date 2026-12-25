// Materials, shadows, loading.
import * as THREE from '../lib/three.module.min.js';
import { GLTFLoader } from '../lib/GLTFLoader.js';
// Shading is done in sRGB: colour * (dark..lit).
const lin = (c, k) => new THREE.Color(c).multiplyScalar(k), SUN = lin('#fff0d4', .72), LOW = lin('#f0d9b8', .5), HIGH = lin('#e4ecee', .5);
const oetf = v => v <= .0031308 ? v * 12.92 : 1.055 * v ** (1 / 2.4) - .055, gain = c => 'vec3(' + c.toArray().map(v => (oetf(v * .4) / oetf(.4)).toFixed(4)).join() + ')', plus = c => c.clone().add(SUN);
export const SUN_FROM = new THREE.Vector3(-17, 32, 15);
const DIR = SUN_FROM.clone().normalize().toArray().map(v => v.toFixed(5)).join();
const uni = { live: { value: null }, fixed: { value: null }, liveM: { value: new THREE.Matrix4() }, fixedM: { value: new THREE.Matrix4() } };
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
const SHADE = `uniform highp sampler2DShadow live, fixed_; varying vec3 vC, vN, vL, vF; varying float vK;
#ifdef PAINT
varying vec3 vP;
#endif
#ifdef TINT
uniform vec4 tint;
#endif
void main() { vec3 n = normalize(vN), C = vC;
#ifdef PAINT
float blot = sin(vP.x * 21. + 1.) * sin(vP.z * 17. + 2.) * sin(vP.y * 9. + 1.) + n.y * .55 + .3 * sin(vP.x * 47. + vP.z * 39.) * step(n.y, .55); C = mix(mix(C, vec3(1., .62, .8), .42), vec3(.878, .27, .58), smoothstep(.09, .15, blot));
#endif
#ifdef TINT
C = mix(C, tint.rgb * (.45 + .75 * dot(C, vec3(.3, .59, .11))), tint.a);
#endif
float s = smoothstep(-.06, .36, dot(n, vec3(${DIR})));
#ifdef SHADOWED
s *= texture(live, vL) * texture(fixed_, vF);
#endif
float up = n.y * .5 + .5; vec3 k = mix(mix(${gain(LOW)}, ${gain(HIGH)}, up), mix(${gain(plus(LOW))}, ${gain(plus(HIGH))}, up), s); gl_FragColor = vec4(C * mix(vec3(1.), k, vK), 1.); }`.replaceAll('fixed_', 'still');
const mat = (o, defines = {}, more = {}) => new THREE.ShaderMaterial({ uniforms: { live: uni.live, still: uni.fixed, liveM: uni.liveM, fixedM: uni.fixedM, ...more }, vertexShader: VERT, fragmentShader: SHADE, defines, ...o }), tinted = (r, g, b, a) => mat({}, { SHADOWED: 1, TINT: 1 }, { tint: { value: new THREE.Vector4(r, g, b, a) } });
export const TOON = mat({}, { SHADOWED: 1 }), PAINTED = mat({}, { SHADOWED: 1, PAINT: 1 }), SLOWED = tinted(.62, .8, 1.05, .5), SICK = tinted(.6, 1.05, .32, .72), GRASS = mat({ side: THREE.DoubleSide }), FLASH = mat({ fragmentShader: 'void main() { gl_FragColor = vec4(1., .973, .91, 1.); }' });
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
export function shadowMap(gl, size, half, layer, name) {
  const t = new THREE.WebGLRenderTarget(size, size, { format: THREE.RedFormat, depthTexture: new THREE.DepthTexture(size, size) }), d = t.depthTexture; d.compareFunction = THREE.LessEqualCompare; d.minFilter = d.magFilter = THREE.LinearFilter;
  const cam = new THREE.OrthographicCamera(-half, half, half, -half, 5, 75); cam.layers.set(layer); uni[name].value = d;
  return (scene, x, z) => { cam.position.set(x, 0, z).add(SUN_FROM); cam.lookAt(x, 0, z); cam.updateMatrixWorld(); uni[name + 'M'].value.multiplyMatrices(BIAS, cam.projectionMatrix).multiply(cam.matrixWorldInverse);
    const bg = scene.background; scene.background = null; scene.overrideMaterial = depth; gl.setRenderTarget(t); gl.clear(); gl.render(scene, cam); gl.setRenderTarget(null); scene.overrideMaterial = null; scene.background = bg; };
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
