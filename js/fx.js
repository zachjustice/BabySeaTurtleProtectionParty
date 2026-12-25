// Soft puffs of spray, smoke, dust, fire and sparks for the big models. One draw call.
import * as THREE from '../lib/three.module.min.js';
import { h } from './terrain.js';
export const NOISE = `float hash(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float vn(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y); }
float fbm(vec2 p) { float s = 0., a = .5; for (int i = 0; i < 4; i++) { s += a * vn(p); p = p * 2.03 + 17.1; a *= .5; } return s; }`;
// kind: soft (spray, smoke, dust), fire (bright, shrinks), spark (thin streak along its flight)
const KIND = { soft: 0, fire: 1, spark: 2 };
export function createPuffs(scene, max = 420) {
  const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0]), 3)); g.setIndex([0, 1, 2, 0, 2, 3]);
  const at = (n, k) => { const a = new THREE.InstancedBufferAttribute(new Float32Array(max * k), k); a.setUsage(THREE.DynamicDrawUsage); g.setAttribute(n, a); return a; }, A = at('ip', 4), B = at('ic', 4), C = at('iv', 4); g.instanceCount = 0;
  const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor,
    vertexShader: `attribute vec4 ip, ic, iv; varying vec2 q; varying vec4 c; varying vec2 k; void main() { q = position.xy; c = ic; k = vec2(iv.w, ip.x * 3.1 + ip.z * 1.7); vec4 v = viewMatrix * vec4(ip.xyz, 1.); vec2 o = position.xy * ip.w;
if (iv.w > 1.5) { vec2 d = (viewMatrix * vec4(iv.xyz, 0.)).xy; float l = length(d); d = l > .001 ? d / l : vec2(0., 1.); o = d * position.y * ip.w * (1. + l * .35) + vec2(-d.y, d.x) * position.x * ip.w * .16; } v.xy += o; gl_Position = projectionMatrix * v; }`,
    fragmentShader: NOISE + `varying vec2 q; varying vec4 c; varying vec2 k; void main() { float r = length(q); if (r > 1.) discard; float a = smoothstep(1., k.x > .5 ? .1 : .25, r); if (k.x < .5) a *= smoothstep(.25, .75, fbm(q * 1.6 + k.y) + (1. - r) * .45); a *= c.a; vec3 o = c.rgb; if (k.x > .5) o += .5 * smoothstep(.6, .0, r); gl_FragColor = vec4(o * a, a * (k.x > .5 ? .35 : 1.)); }` }));
  m.frustumCulled = false; m.renderOrder = 12; m.visible = false; scene.add(m); const P = Array.from({ length: max }, () => ({ life: 0 })), R = Math.random, c = new THREE.Color(); let i = 0, busy = 0;
  return { mesh: m,
    // o: kind, color, size, grow, life, alpha, drag, g (gravity), spread (position), speed (random velocity), v: [x, y, z]
    emit(x, y, z, n, o) { const [cr, cg, cb] = c.setStyle(o.color || '#ffffff', THREE.LinearSRGBColorSpace).toArray(), s = o.spread || 0, u = o.speed || 0, v = o.v || [0, 0, 0]; for (let j = 0; j < n; j++) { const p = P[i = (i + 1) % max]; Object.assign(p, { x: x + (R() - .5) * 2 * s, y: y + (R() - .5) * (o.flat ? .2 : 2) * s, z: z + (R() - .5) * 2 * s, vx: v[0] + (R() - .5) * 2 * u, vy: v[1] + (R() - .5) * 2 * u, vz: v[2] + (R() - .5) * 2 * u, r: (o.size || .3) * (.6 + R() * .8), grow: o.grow ?? 1, max: (o.life || .6) * (.7 + R() * .6), g: o.g || 0, drag: o.drag || 0, a: o.alpha ?? 1, k: KIND[o.kind || 'soft'], cr, cg, cb }); p.life = p.max; } busy = 1; m.visible = true; },
    update(dt) { if (!busy) return; let n = 0; for (const p of P) { if (p.life <= 0) continue; p.life -= dt; if (p.life <= 0) continue; const d = Math.exp(-p.drag * dt); p.vx *= d; p.vy = p.vy * d - p.g * dt; p.vz *= d; p.x += p.vx * dt; p.y += p.vy * dt; p.z += p.vz * dt; const gy = Math.max(h(p.x, p.z), 0) + .03; if (p.y < gy) { p.y = gy; p.vy = 0; } const u = 1 - p.life / p.max; A.setXYZW(n, p.x, p.y, p.z, p.r * (1 + (p.grow - 1) * u)); B.setXYZW(n, p.cr, p.cg, p.cb, p.a * Math.min(1, u * 8) * (1 - u * u)); C.setXYZW(n, p.vx, p.vy, p.vz, p.k); n++; } g.instanceCount = n; A.needsUpdate = B.needsUpdate = C.needsUpdate = true; if (!n) { busy = 0; m.visible = false; } },
    clear() { for (const p of P) p.life = 0; g.instanceCount = 0; busy = 0; m.visible = false; } };
}
