// Models for weapons, shots, turtle gear, traps, demons, the god and the mecha.
// Every slot in js/slots.js has a stand-in here. A slot with a `file` loads it when the player has the item, then swaps it in.
import * as THREE from '../lib/three.module.min.js';
import { mergeGeometries } from '../lib/BufferGeometryUtils.js';
import { clone } from '../lib/SkeletonUtils.js';
import { TOON, loadModel } from './paint.js';
import { MODEL, heldModel } from './slots.js';
const S = Math.sin, K = Math.cos, PI = Math.PI, clamp = (v, a, b) => Math.min(b, Math.max(a, v)), mix = (a, b, t) => a + (b - a) * t, ease = x => { x = clamp(x, 0, 1); return x * x * (3 - 2 * x); };
const LIVE = 1;

// ---- stand-ins ----
// p: one shape with one colour. glow: no light or shadow on it.
const HEX = new THREE.Color(), EUL = new THREE.Euler();
const p = (geo, color, at = [0, 0, 0], turn = [0, 0, 0], size = 1, glow = false) => {
  const g = geo.index ? geo.toNonIndexed() : geo; g.deleteAttribute('uv'); if (Array.isArray(size)) g.scale(...size); else if (size !== 1) g.scale(size, size, size);
  g.applyMatrix4(new THREE.Matrix4().makeRotationFromEuler(EUL.set(...turn))); g.translate(...at); return paint(g, () => color, glow);
};
const paint = (g, color, glow = false) => { const n = g.attributes.position.count, C = new Uint8Array(n * 4); for (let i = 0; i < n; i++) { const c = HEX.set(color(i / 3 | 0)).getHex(); C[i * 4] = c >> 16; C[i * 4 + 1] = c >> 8 & 255; C[i * 4 + 2] = c & 255; C[i * 4 + 3] = glow ? 0 : 255; } g.setAttribute('color', new THREE.BufferAttribute(C, 4, true)); return g; };
const box = (x, y, z) => new THREE.BoxGeometry(x, y, z), rod = (front, back, len, n = 10) => new THREE.CylinderGeometry(front, back, len, n).rotateX(PI / 2), ball = (r, a = 12, b = 9) => new THREE.SphereGeometry(r, a, b), gem = (r, d = 0) => new THREE.IcosahedronGeometry(r, d), loop = (r, w) => new THREE.TorusGeometry(r, w, 6, 14);
// side view (z, y) pushed out along x
const slab = (pts, w) => { const s = new THREE.Shape(pts.map(([z, y]) => new THREE.Vector2(-z, y))), g = new THREE.ExtrudeGeometry(s, { depth: w, bevelEnabled: false }); g.translate(0, 0, -w / 2); g.rotateY(PI / 2); return g; };
const WOOD = '#a9784a', STEEL = '#a9b8bb', DARK = '#3b4544', INK = '#26352f', CORAL = '#c14d38', GOLD = '#ecc05a', CREAM = '#fff6dc', PINK = '#e0559a', TEAL = '#3f8d92', RED = '#d8432f';
const beachBall = r => { const g = ball(r, 18, 12).toNonIndexed(); g.deleteAttribute('uv'); const P = g.attributes.position, C = [CORAL, CREAM, GOLD, CREAM, TEAL, CREAM]; return paint(g, i => { const x = (P.getX(i * 3) + P.getX(i * 3 + 1) + P.getX(i * 3 + 2)) / 3, z = (P.getZ(i * 3) + P.getZ(i * 3 + 1) + P.getZ(i * 3 + 2)) / 3, y = P.getY(i * 3 + 1); return Math.abs(y) > r * .95 ? CREAM : C[Math.floor((Math.atan2(z, x) / (2 * PI) + 1) * 6 + 1e-3) % 6]; }); };
const umbrella = z => [p(rod(.02, .02, 1.3, 7), WOOD, [0, 0, .65 + z]), p(loop(.06, .018), WOOD, [0, -.05, .03 + z], [0, PI / 2, 0]), ...[0, 1, 2, 3, 4].map(i => p(rod(.115 - i * .018, .135 - i * .018 - (i ? 0 : .06), .13, 9), i % 2 ? CREAM : CORAL, [0, 0, .82 + i * .13 + z])), p(rod(.004, .034, .24, 7), STEEL, [0, 0, 1.52 + z]), p(ball(.045, 8, 6), GOLD, [0, 0, 1.4 + z])];
const boomerang = z => [1, -1].flatMap(s => [p(box(.1, .035, .4), GOLD, [s * .13, 0, .24 + z], [0, s * .62, 0]), p(box(.104, .04, .08), CORAL, [s * .215, 0, .36 + z], [0, s * .62, 0])]).concat(p(ball(.075, 9, 6), GOLD, [0, 0, .08 + z], [0, 0, 0], [1, .3, 1]));
const flame = (r, back) => [p(gem(r, 1), '#fff2b0', [0, 0, 0], [0, 0, 0], .62, true), p(gem(r, 1), '#f7a23b', [0, 0, -r * .25], [0, .4, 0], [.86, .86, .8], true), p(new THREE.ConeGeometry(r * .82, back, 8), '#e4572e', [0, 0, -r * .3 - back / 2], [-PI / 2, 0, 0], 1, true)];
const bowl = food => [p(rod(.16, .25, .02, 14).rotateX(-PI / 2), '#8c3a2c', [0, .02, 0]), p(new THREE.CylinderGeometry(.25, .17, .13, 14), CORAL, [0, .075, 0]), p(new THREE.CylinderGeometry(.215, .215, .02, 14), '#6f2c21', [0, .135, 0]), ...food];
const imp = (o = {}) => { const C = o.color, D = o.dark, H = o.h, k = H / 1.6; return [
  p(ball(.3, 12, 9), C, [0, .72 * k, 0], [0, 0, 0], [k, 1.15 * k, .85 * k]), p(ball(.27, 12, 9), C, [0, 1.2 * k, .05 * k], [0, 0, 0], k), ...(o.legs === false ? [p(new THREE.ConeGeometry(.2, .6, 8), D, [0, .3 * k, -.05], [PI, 0, 0], k)] : [1, -1].flatMap(s => [p(rod(.09, .1, .42, 8), D, [s * .15 * k, .25 * k, 0], [PI / 2, 0, 0], k), p(ball(.12, 8, 6), D, [s * .16 * k, .06 * k, .06 * k], [0, 0, 0], [k, .5 * k, 1.4 * k])])),
  ...[1, -1].flatMap(s => [p(new THREE.ConeGeometry(.07, .34, 7), CREAM, [s * .17 * k, 1.48 * k, 0], [0, 0, s * -.5], k), p(ball(.055, 8, 6), '#ffe66b', [s * .11 * k, 1.24 * k, .27 * k], [0, 0, s * -.4], [k * 1.2, k * .8, k * .6], true), p(rod(.07, .085, .42, 7), C, [s * .36 * k, .8 * k, .12 * k], [.75, s * .3, 0], k), p(ball(o.fist, 9, 7), D, [s * .42 * k, .66 * k, .3 * k], [0, 0, 0], k)]), p(box(.2, .035, .03), '#ffe66b', [0, 1.08 * k, .285 * k], [0, 0, 0], k, true), p(new THREE.ConeGeometry(.05, .5, 6), D, [0, .52 * k, -.38 * k], [-2, 0, 0], k)]; };
const turret = (gun, tip, len, r) => [p(new THREE.CylinderGeometry(.055, .075, .035, 10), DARK, [0, .0175, 0]), p(ball(.055, 10, 7), gun, [0, .065, 0], [0, 0, 0], [1, .85, 1]), p(rod(r, r * 1.1, len, 8), gun, [0, .075, .04 + len / 2]), p(rod(r * 1.35, r * 1.35, .03, 8), tip, [0, .075, .04 + len])];
// name: list of parts. A part can be a list of shapes, or { name, at, list } for one that moves or hides by itself.
const STAND = {
  shovel: () => [p(rod(.021, .021, 1.02, 8), WOOD, [0, 0, .56]), p(loop(.055, .017), CORAL, [0, 0, .05], [PI / 2, 0, 0]), p(rod(.028, .032, .12, 8), DARK, [0, 0, 1.04]), p(box(.27, .03, .26), STEEL, [0, 0, 1.2]), p(rod(.004, .135, .16, 10), STEEL, [0, 0, 1.39], [0, 0, 0], [1, .11, 1]), ...[1, -1].map(s => p(box(.03, .055, .26), '#8b9da1', [s * .13, .018, 1.2]))],
  hammer: () => [p(rod(.024, .027, 1.36, 8), WOOD, [0, 0, .68]), p(rod(.032, .032, .3, 8), CORAL, [0, 0, .2]), p(new THREE.CylinderGeometry(.12, .12, .38, 12), '#7f8f93', [0, 0, 1.37]), ...[1, -1].map(s => p(new THREE.CylinderGeometry(.135, .135, .07, 12), DARK, [0, s * .19, 1.37])), p(new THREE.CylinderGeometry(.126, .126, .07, 12), GOLD, [0, 0, 1.37])],
  ninja: () => [p(rod(.021, .023, .27, 8), INK, [0, 0, .135]), ...[.06, .12, .18].map(z => p(rod(.026, .026, .022, 8), CORAL, [0, 0, z])), p(rod(.06, .06, .018, 12), GOLD, [0, 0, .285]), p(slab([[.29, -.026], [.62, -.018], [.92, .006], [1.15, .062], [1.02, .058], [.62, .03], [.29, .022]], .014), '#dfeaea'), p(slab([[.29, -.028], [.62, -.021], [.92, .003], [1.13, .055], [.92, .018], [.62, -.006], [.29, -.012]], .017), '#ffffff', [0, 0, 0], [0, 0, 0], 1, true)],
  buster: () => [p(rod(.024, .026, .44, 8), '#6b3a2a', [0, 0, .22]), p(ball(.045, 8, 6), GOLD, [0, 0, .01]), p(box(.075, .3, .07), GOLD, [0, .02, .47]), p(slab([[.5, -.17], [1.9, -.17], [2.1, .02], [1.98, .17], [.5, .17]], .05), '#8fa3ab'), p(slab([[.5, -.185], [1.9, -.185], [2.115, .02], [2.02, .02], [1.87, -.115], [.5, -.115]], .034), '#f2fbff', [0, 0, 0], [0, 0, 0], 1, true), p(slab([[.62, .06], [1.72, .06], [1.72, .1], [.62, .1]], .062), DARK), ...[.66, .8].map(z => p(new THREE.CylinderGeometry(.035, .035, .062, 10), INK, [0, -.01, z], [0, 0, PI / 2])), p(box(.066, .36, .09), CORAL, [0, 0, 1.02], [.35, 0, 0])],
  airhorn: () => [p(rod(.045, .045, .17, 12), RED, [0, 0, .01]), p(rod(.03, .045, .03, 12), CREAM, [0, 0, .11]), p(rod(.046, .046, .035, 12), CREAM, [0, 0, 0]), p(rod(.02, .02, .07, 8), DARK, [0, .02, .14]), p(rod(.1, .02, .13, 14), CREAM, [0, .02, .2]), p(rod(.105, .105, .015, 14), CORAL, [0, .02, .27])],
  paintgun: () => [p(box(.07, .12, .4), TEAL, [0, .05, .1]), p(box(.05, .15, .07), DARK, [0, -.05, 0], [.25, 0, 0]), p(box(.05, .1, .06), DARK, [0, -.02, .3]), p(rod(.027, .027, .32, 10), CREAM, [0, .06, .43]), p(rod(.04, .04, .05, 10), PINK, [0, .06, .575]), p(ball(.1, 12, 9), PINK, [0, .2, .08], [0, 0, 0], [1, .95, 1.15]), p(box(.045, .1, .16), DARK, [0, .02, -.1])],
  handgun: () => [p(box(.045, .06, .26), DARK, [0, .06, .1]), p(box(.05, .03, .27), '#75868a', [0, .095, .1]), p(box(.042, .14, .065), WOOD, [0, -.02, 0], [.2, 0, 0]), p(rod(.014, .014, .03, 8), INK, [0, .07, .24])],
  ak47: () => [p(box(.055, .09, .34), DARK, [0, .05, .1]), p(box(.045, .13, .06), WOOD, [0, -.03, 0], [.25, 0, 0]), p(box(.06, .07, .22), WOOD, [0, .045, .37]), p(rod(.014, .016, .3, 8), INK, [0, .06, .58]), p(rod(.022, .022, .05, 8), INK, [0, .06, .7]), p(box(.012, .06, .012), INK, [0, .1, .66]), p(slab([[.13, .02], [.2, .02], [.27, -.16], [.2, -.19]], .04), '#c2843a'), p(slab([[-.05, .08], [-.05, .0], [-.24, -.07], [-.24, .06]], .045), WOOD)],
  rocket: () => [p(rod(.085, .085, 1.0, 14), '#5f7d56', [0, .14, .08]), p(rod(.12, .085, .1, 14), '#48613f', [0, .14, -.44]), p(rod(.1, .1, .06, 14), GOLD, [0, .14, .5]), p(rod(.012, .1, .28, 12), CORAL, [0, .14, .72]), p(rod(.1, .06, .08, 12), CREAM, [0, .14, .56]), p(box(.045, .15, .06), DARK, [0, 0, 0]), p(box(.045, .15, .06), DARK, [0, 0, .35]), p(box(.03, .1, .12), INK, [-.1, .2, .16])],
  ball: () => [beachBall(.275)], spear: () => umbrella(0), boomerang: () => boomerang(0), fireball: () => flame(.17, .2).map(g => g.rotateX(PI / 2)),
  shot_paint: () => [p(ball(.08, 10, 8), PINK), p(ball(.035, 6, 5), '#ffd3ea', [.03, .045, .02], [0, 0, 0], 1, true)], shot_bullet: () => [p(rod(.03, .012, .3, 7), '#ffd75e', [0, 0, 0], [0, 0, 0], 1, true), p(ball(.04, 7, 5), '#fffbe6', [0, 0, .12], [0, 0, 0], 1, true)],
  shot_rocket: () => [p(rod(.07, .07, .34, 12), CREAM, [0, 0, -.02]), p(rod(.004, .085, .17, 12), CORAL, [0, 0, .215]), p(rod(.074, .074, .05, 12), CORAL, [0, 0, -.12]), ...[0, 1, 2, 3].map(i => p(box(.015, .15, .12), '#5f7d56', [S(i * PI / 2) * .1, K(i * PI / 2) * .1, -.18], [0, 0, -i * PI / 2])), p(new THREE.ConeGeometry(.05, .12, 7), '#ffb347', [0, 0, -.25], [-PI / 2, 0, 0], 1, true)],
  shot_ball: () => [beachBall(.275)], shot_spear: () => umbrella(-.82), shot_boomerang: () => boomerang(-.24), shot_fireball: () => flame(.17, .26), shot_pellet: () => [p(gem(.06, 1), '#5b6b60')], shot_laser: () => [p(rod(.03, .03, .7, 6), '#ff5a4e', [0, 0, 0], [0, 0, 0], 1, true), p(rod(.014, .014, .72, 5), '#fff3ee', [0, .022, 0], [0, 0, 0], 1, true)],
  shot_demon: () => [p(gem(.12, 1), '#c58cff', [0, 0, .03], [0, 0, 0], 1, true), p(new THREE.ConeGeometry(.1, .2, 7), '#7b3fc4', [0, 0, -.09], [-PI / 2, 0, 0], 1, true)],
  turret_paint: () => [...turret(PINK, CREAM, .1, .02), p(ball(.032, 8, 6), '#ff9acb', [0, .125, -.01])], turret_pellet: () => turret('#6d7f6a', DARK, .12, .017), turret_laser: () => [...turret('#e8eeec', '#ff5a4e', .13, .013), p(rod(.024, .024, .012, 8), '#ff5a4e', [0, .075, .1], [0, 0, 0], 1, true)],
  jets: () => [p(box(.17, .025, .07), DARK, [0, .02, 0]), ...[1, -1].flatMap(s => [p(rod(.032, .036, .17, 10), CORAL, [s * .075, .055, .0]), p(rod(.004, .032, .05, 10), CREAM, [s * .075, .055, .11]), p(rod(.03, .042, .035, 10), DARK, [s * .075, .055, -.1])])],
  gopro: () => [p(box(.085, .06, .045), INK, [0, .045, 0]), p(rod(.022, .022, .02, 10), '#9fd3dc', [.015, .048, .03]), p(box(.014, .014, .01), '#ff5a4e', [-.028, .062, .025], [0, 0, 0], 1, true), p(box(.03, .02, .03), GOLD, [0, .01, 0])],
  snack: () => [bowl([]), { name: 'food', at: [0, 0, 0], list: [[0, .17, 0], [.1, .16, .06], [-.1, .16, .05], [.03, .16, -.11], [-.08, .16, -.09], [.11, .15, -.07], [.0, .2, .04]].map(([x, y, z], i) => p(box(.12, .025, .1), i % 2 ? '#f0a437' : '#ffc95c', [x, y, z], [i * .7, i * 1.3, .4 - i * .2])) }],
  snack_poison: () => [bowl([p(new THREE.CylinderGeometry(.255, .235, .03, 14), '#6b3fa0', [0, .1, 0])]), { name: 'food', at: [0, 0, 0], list: [[0, .17, 0], [.1, .16, .06], [-.1, .16, .05], [.03, .16, -.11], [-.08, .16, -.09], [.11, .15, -.07]].map(([x, y, z], i) => p(gem(.06), i % 2 ? '#8fd14f' : '#b6e86a', [x, y, z], [i, i * 2, 0], 1, true)) }],
  demon_melee: () => imp({ color: '#a83a4c', dark: '#6e2236', h: 1.55, fist: .15 }), demon_ranged: () => [...imp({ color: '#7450a8', dark: '#48306f', h: 1.35, fist: .085 }), p(rod(.022, .022, 1.2, 7), WOOD, [.38, .72, .28], [PI / 2, 0, 0]), p(gem(.1, 1), '#c58cff', [.38, 1.38, .28], [0, 0, 0], 1, true)],
  demon_flying: () => [imp({ color: '#d9702f', dark: '#8f3f1c', h: 1.1, fist: .08, legs: false }), ...[1, -1].map(s => ({ name: s > 0 ? 'wingL' : 'wingR', at: [s * .12, .72, -.14], list: [p(slab([[0, 0], [.75, .35], [.6, .02], [.42, -.06], [.36, -.25], [.14, -.16]], .02).rotateY(s * PI / 2), '#8f3f1c')] }))],
  mecha: () => [p(box(1.1, .8, .8), CREAM, [0, 2.3, 0]), p(box(.7, .3, .3), CORAL, [0, 2.42, .42]), p(box(.44, .36, .44), DARK, [0, 2.88, .04]), p(box(.34, .08, .04), '#6be4ff', [0, 2.92, .27], [0, 0, 0], 1, true), p(box(.7, .3, .55), DARK, [0, 1.78, 0]), ...[1, -1].flatMap(s => [p(box(.45, .5, .6), CORAL, [s * .8, 2.45, 0]), p(box(.26, .6, .28), DARK, [s * .85, 1.98, .1], [-.5, 0, 0]), p(box(.32, .3, .7), CREAM, [s * .85, 1.72, .45]), p(rod(.075, .075, .55, 10), DARK, [s * .85, 1.72, 1.0]), p(box(.34, .75, .4), CREAM, [s * .32, 1.32, .06], [-.2, 0, 0]), p(box(.3, .75, .36), DARK, [s * .32, .66, .04], [.2, 0, 0]), p(box(.42, .22, .75), CORAL, [s * .32, .11, .1]), p(box(.4, .34, .5), '#5f7d56', [s * .5, 2.95, -.2], [-.15, 0, 0]), p(rod(.09, .09, .05, 8), INK, [s * .5, 3, .07]), p(rod(.13, .2, .5, 10), DARK, [s * .32, 2.1, -.55], [-PI / 2 - .35, 0, 0])])],
  god: () => [p(ball(3.6, 22, 12), '#2f5a4d', [0, 3.4, -1.2], [0, 0, 0], [1.15, .95, 1.1]), p(ball(3.4, 20, 10), '#8a7f5a', [0, 2.9, -.7], [0, 0, 0], [1.12, .8, 1.1]), ...Array.from({ length: 13 }, (_, i) => { const a = i * 2.4, r = .35 + (i % 4) * .75; return p(new THREE.ConeGeometry(.42, 1.5, 6), '#c9b98a', [S(a) * r * 1.2, 3.4 + 3.42 * Math.sqrt(1 - (r / 4) ** 2), -1.2 + K(a) * r], [K(a) * r * .28, 0, -S(a) * r * .28]); }), p(rod(1.05, 1.5, 3, 12), '#4b7f68', [0, 5, 2.8], [-.7, 0, 0]), p(ball(1.5, 16, 11), '#5c9378', [0, 6.7, 4.2], [0, 0, 0], [1, .85, 1.25]), p(box(1.7, .16, .4), '#1d2b26', [0, 6.1, 5.7]), ...[1, -1].flatMap(s => [p(ball(.3, 10, 8), '#ffe14d', [s * .8, 7.05, 5.25], [0, 0, 0], 1, true), p(ball(.17, 8, 6), '#ffe14d', [s * 1.2, 7.35, 4.5], [0, 0, 0], 1, true), p(ball(1.7, 12, 8), '#4b7f68', [s * 4.1, 1, 1.8], [0, s * .6, 0], [1.1, .3, .75])]), ...[-2, -1, 0, 1, 2].map(i => p(rod(.26, .06, 2.4, 7), '#376b58', [i * .42, 4.9 - Math.abs(i) * .15, 5.5 + (i % 2 ? .2 : 0)], [-1.4, 0, i * .12]))],
};
function standIn(name) { // list → meshes
  const list = STAND[name](), own = [], out = new THREE.Group(), mesh = (l, n) => { const m = new THREE.Mesh(mergeGeometries(l), TOON); m.name = n; return m; };
  for (const e of list) if (Array.isArray(e)) own.push(...e); else if (e.isBufferGeometry) own.push(e); else { const m = mesh(e.list, e.name); m.position.set(...e.at); out.add(m); }
  out.add(mesh(own, name)); return out;
}

// ---- finished files ----
// get(name): { node, clips, muzzle, v }. v goes up when the file replaces the stand-in.
const lib = new Map(); let onOwn = () => {}, ready = async () => {};
function dress(node, look) { node.traverse(o => { o.layers.set(LIVE); if (!o.isMesh) return; if (o.isSkinnedMesh) o.frustumCulled = false; if (look === 'own') return; const g = o.geometry; if (!g.attributes.color) g.setAttribute('color', new THREE.BufferAttribute(new Uint8Array(g.attributes.position.count * 4).fill(255), 4, true)); o.material = TOON; }); node.updateMatrixWorld(true); return node; }
const tipOf = (node, name) => { const m = node.getObjectByName('muzzle'); if (m) return m.getWorldPosition(new THREE.Vector3()).toArray(); const s = MODEL[name]; return s.kind === 'held' ? [0, name === 'rocket' ? .14 : .06, s.size * .75] : [0, 0, 0]; };
export function get(name) {
  let e = lib.get(name); if (e) return e; const slot = MODEL[name], node = dress(standIn(name), 'toon'); e = { name, node, clips: [], muzzle: tipOf(node, name), v: 0, wait: null }; lib.set(name, e);
  if (slot.file) e.wait = loadModel(`models/${slot.file}`).then(async n => { dress(n, slot.look); if (slot.look === 'own') onOwn(); await ready(n); e.node = n; e.clips = n.animations || []; e.muzzle = tipOf(n, name); e.v++; }).catch(err => console.warn('Kept the stand-in for ' + name, err.message));
  return e;
}
// One model that stands or moves by itself. Follows a swap, plays clips if there are any.
export class Body {
  constructor(name, scene) { this.name = name; this.o = new THREE.Group(); this.v = -1; this.o.visible = false; scene.add(this.o); }
  sync() { const e = get(this.name); if (e.v === this.v) return; this.v = e.v; this.o.clear(); this.m = clone(e.node); this.o.add(this.m); this.parts = {}; this.m.traverse(o => { if (o.name) this.parts[o.name] = o; }); this.mix = e.clips.length ? new THREE.AnimationMixer(this.m) : null; this.clips = {}; for (const c of e.clips) this.clips[c.name] = this.mix.clipAction(c); this.now = null; }
  play(name, dt) { if (!this.mix) return false; const c = this.clips[name] || this.clips.idle || Object.values(this.clips)[0]; if (c !== this.now) { c.reset().fadeIn(.15).play(); this.now?.fadeOut(.15); this.now = c; } this.mix.update(dt); return true; }
}
// Many copies of one model in one draw call per mesh.
export class Flock {
  constructor(name, cap, scene) { this.name = name; this.cap = cap; this.scene = scene; this.v = -1; this.n = 0; this.sets = []; }
  open() { this.n = 0; for (const s of this.sets) s.k = 0; }
  put(m, full = true) { const e = get(this.name); if (e.v !== this.v) this.build(e); if (this.n >= this.cap) return; this.n++; for (const s of this.sets) if (full || !s.food) s.mesh.setMatrixAt(s.k++, s.fixed ? m : MAT.multiplyMatrices(m, s.at)); }
  close() { for (const s of this.sets) { s.mesh.visible = s.k > 0; s.mesh.count = s.k; if (s.k) s.mesh.instanceMatrix.needsUpdate = true; } }
  build(e) { for (const s of this.sets) { this.scene.remove(s.mesh); s.mesh.dispose(); } this.v = e.v; this.sets = []; e.node.traverse(o => { if (!o.isMesh) return; const mesh = new THREE.InstancedMesh(o.geometry, o.material, this.cap); mesh.layers.set(LIVE); mesh.frustumCulled = false; mesh.visible = false; this.scene.add(mesh); let food = false; for (let q = o; q; q = q.parent) if (/^food/.test(q.name)) food = true; this.sets.push({ mesh, k: 0, food, at: o.matrixWorld.clone(), fixed: o.matrixWorld.equals(ONE) }); }); }
}
const MAT = new THREE.Matrix4(), ONE = new THREE.Matrix4(), M1 = new THREE.Matrix4(), M2 = new THREE.Matrix4(), Q1 = new THREE.Quaternion(), V1 = new THREE.Vector3(), V2 = new THREE.Vector3(), V3 = new THREE.Vector3(), UP = new THREE.Vector3(0, 1, 0), UNIT = new THREE.Vector3(1, 1, 1);

// ---- the god and the mecha ----
// js/god.js and js/mecha.js can take over: call setGod(draw) or setMecha(draw) with draw(state, dt, time).
// state is sim.powers.god or .mecha, null when away. It is called every frame, so hide the model on null.
// drawGod may return [x, y, z] of the mouth, where the water jet starts. The wave, the jet, the camera and the sounds stay here.
let godBy = null, mechaBy = null;
export const setGod = f => { godBy = f; }, setMecha = f => { mechaBy = f; };
// drawMecha may return { gun: [x, y, z], pods: [[x, y, z], ...], covers } in world space. gun: the muzzle that fires now (state.side). covers: true while it hides the ranger.
export const drawGod = (state, dt, time) => godBy?.(state, dt, time), drawMecha = (state, dt, time) => mechaBy?.(state, dt, time);
function standGod({ scene, puff }) {
  const b = new Body('god', scene), mouth = [0, 0, 0]; let yaw = -PI / 2;
  return (g, dt, time) => {
    b.o.visible = !!g; if (!g) return null; b.sync(); const u = clamp(g.t / (g.dur || 1), 0, 1), up = g.state === 'arrive' ? ease(u) : g.state === 'leave' ? 1 - ease(u) : 1, x = g.x ?? 5, z = g.z ?? 0, tx = g.aim ? g.aim[0] : -8, tz = g.aim ? g.aim[1] : 0, want = Math.atan2(tx - x, tz - z);
    yaw += Math.atan2(S(want - yaw), K(want - yaw)) * (1 - Math.exp(-3 * dt)); const clip = b.play({ arrive: 'move', leave: 'move', tsunami: 'attack', water: 'attack' }[g.state] || 'idle', dt), roar = !clip && g.state === 'tsunami' ? S(clamp(u * 2, 0, 1) * PI) : 0;
    b.o.position.set(x, mix(-9.5, -.7, up) + (clip ? 0 : .12 * S(time * 1.6)) + roar * .8, z); b.o.rotation.set(-roar * .22 + (g.state === 'water' && !clip ? .16 : 0), yaw, clip ? 0 : .03 * S(time * 1.1), 'YXZ');
    if (up < 1 && Math.random() < dt * 40) puff(x + (Math.random() - .5) * 7, .1, z + (Math.random() - .5) * 7, 2, { sp: 2.5, up: 3.5, r: .22, life: .7, c: ['#ffffff', '#cfe9ee'] });
    b.o.updateMatrixWorld(true); V1.set(0, 6.1, 5.9).applyMatrix4(b.o.matrixWorld).toArray(mouth); return mouth;
  };
}
function standMecha({ scene, puff, ringAt, ground, fire }) {
  const b = new Body('mecha', scene); const out = { gun: [0, 0, 0], pods: [[0, 0, 0], [0, 0, 0]], covers: false }; let was = null, lx = 0, lz = 0, shot = -9, busy = 0;
  return (m, dt, time) => {
    b.o.visible = !!m; if (!m) { was = null; return null; } b.sync(); const u = clamp(m.t / (m.dur || 1), 0, 1), gy = ground(m.x, m.z), hover = m.y || 0, y = m.state === 'start' ? mix(13, hover, ease(u * 1.15) ** 2) : m.state === 'out' ? hover + 15 * u * u : hover, yaw = m.aim != null && !Array.isArray(m.aim) ? m.aim : m.yaw || 0, k = 1 - Math.exp(-8 * dt);
    if (was === 'start' && m.state === 'on') { ringAt(m.x, gy + .06, m.z, 2.6, .4); puff(m.x, gy + .1, m.z, 16, { sp: 4, up: 1.4, r: .12, life: .5, c: ['#f1e3c2', '#e6d2a4'] }); } was = m.state;
    const vx = m.vx || 0, vz = m.vz || 0; lx += ((vx * K(yaw) - vz * S(yaw)) * .035 - lx) * k; lz += ((vx * S(yaw) + vz * K(yaw)) * .035 - lz) * k; if (m.gun !== shot) { shot = m.gun; busy = m.t > .1 ? .3 : 0; } busy -= dt; const clip = b.play(busy > 0 ? 'attack' : Math.hypot(vx, vz) > .5 ? 'move' : 'idle', dt);
    b.o.position.set(m.x, gy + y + (clip ? 0 : .05 * S(time * 5)), m.z); b.o.rotation.set(clip ? 0 : clamp(lz, -.3, .3), m.state === 'on' ? yaw : m.yaw || 0, clip ? 0 : -clamp(lx, -.3, .3), 'YXZ'); b.o.updateMatrixWorld(true);
    if (y > .15 || m.state !== 'on') for (const s of [1, -1]) { V1.set(s * .32, 1.78, -.62).applyMatrix4(b.o.matrixWorld); fire(V1, V2.set(0, -1, -.36).transformDirection(b.o.matrixWorld), .15, .75); }
    V1.set(.85 * (m.side || 1), 1.72, 1.3).applyMatrix4(b.o.matrixWorld).toArray(out.gun); [1, -1].forEach((s, i) => V1.set(s * .5, 3, .12).applyMatrix4(b.o.matrixWorld).toArray(out.pods[i])); out.covers = m.state === 'on' || y < (m.state === 'start' ? 2.6 : 3.3); return out;
  };
}

// ---- everything in a level ----
const THROWN = new Set(['ball', 'spear', 'boomerang', 'fireball']), SWUNG = new Set(['shovel', 'hammer', 'ninja', 'buster']);
export const styleOf = id => id === 'broom' ? 'broom' : SWUNG.has(id) ? 'swing' : THROWN.has(id) ? 'throw' : 'aim';
const SHOTS = Object.keys(MODEL).filter(n => MODEL[n].kind === 'shot'), TURRET = ['turret_paint', 'turret_pellet', 'turret_laser'];
// where turtle gear sits, from the shell bone and the head bone
const SHELL = [0, .15, -.06], REAR = [0, .1, -.2], HEAD = [0, .185, .07];
export function createGear({ scene, gl, cam, ground, puff, ringAt, fx, ranger, broom, scale }) {
  let lights = false; onOwn = () => { if (lights) return; lights = true; const sun = new THREE.DirectionalLight('#fff0d4', 2.4); sun.position.set(-17, 32, 15); scene.add(new THREE.HemisphereLight('#e4ecee', '#d8b98a', .9), sun); scene.updateMatrixWorld(true);
    // sky and sand to reflect, or metal comes out black
    const room = new THREE.Scene(), sky = new THREE.SphereGeometry(10, 16, 12), P = sky.attributes.position, C = new Float32Array(P.count * 3), c = new THREE.Color(); for (let i = 0; i < P.count; i++) { const y = P.getY(i) / 10; c.set(y > .55 ? '#ffffff' : y > 0 ? '#cfe3e8' : '#e0c58e').toArray(C, i * 3); } sky.setAttribute('color', new THREE.BufferAttribute(C, 3)); room.add(new THREE.Mesh(sky, new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.BackSide }))); const made = new THREE.PMREMGenerator(gl); scene.environment = made.fromScene(room, .04).texture; scene.environmentIntensity = .6; made.dispose(); };
  ready = async n => { try { await gl.compileAsync(n, cam, scene); } catch { /* it compiles on first use instead */ } };
  const flocks = {}, flock = (n, cap) => flocks[n] ??= new Flock(n, cap, scene), hand = new THREE.Group(); hand.visible = false; ranger.ch.add(hand); let holding = '', roll = null, pop = 1, item = null, muzzle = [0, 0, 0], hornAt = -9, was = -9;
  if (!godBy) setGod(standGod({ scene, puff })); if (!mechaBy) setMecha(standMecha({ scene, puff, ringAt, ground, fire: fx.flame }));
  const demons = new Map(), idle = { demon_melee: [], demon_ranged: [], demon_flying: [] }, off = new Map();
  // what RangerMotion needs to know about the item in hand. null is the broom.
  const G = { id: '', name: '', style: '', left: 0, right: 0, age: 9, gone: false, combo: 0 };
  function grip(s) {
    const w = s.arms?.now; if (!w || w.id === 'broom') return null; const name = heldModel(w.id, w.level), slot = MODEL[name], g = slot.grip; G.id = w.id; G.name = name; G.style = styleOf(w.id); G.left = g.left / scale; G.right = g.right / scale; G.combo = s.ranger.act?.combo || 0;
    if (s.t < was) hornAt = -9; was = s.t; const shot = s.ranger.shotAt ?? -9; G.age = s.t - Math.max(shot, w.id === 'airhorn' ? hornAt : -9); if (G.age < 0) G.age = 9; G.gone = G.style === 'throw' && (!!w.away || (w.cool > 0 && G.age < Math.max(.3, (w.wait || 0) * .6))); return G;
  }
  // puts the item on the bar that the hands hold
  function hold(g, bar, dt) {
    broom.visible = !g; hand.visible = !!g && !g.gone; if (!g) { holding = ''; return; } const e = get(g.name), key = g.name + e.v; if (key !== holding) { holding = key; hand.clear(); item = clone(e.node); hand.add(item); muzzle = e.muzzle; pop = Math.min(pop, .55); }
    if (g.gone) { pop = 0; return; } pop = Math.min(1, pop + dt * 6); const d = V1.set(...bar.d).normalize(), up = V2.set(...(bar.up || [0, 1, 0])); up.addScaledVector(d, -up.dot(d)); if (up.lengthSq() < 1e-4) up.set(0, 0, 1).addScaledVector(d, -d.z); up.normalize();
    if (roll && g.style === 'swing') { roll.addScaledVector(d, -roll.dot(d)); if (roll.lengthSq() > 1e-3) { roll.normalize(); const a = Math.atan2(V3.crossVectors(roll, up).dot(d), roll.dot(up)); roll.applyAxisAngle(d, a * (1 - Math.exp(-26 * dt))); up.copy(roll); } else roll.copy(up); } else roll = (roll || new THREE.Vector3()).copy(up);
    const x = V3.crossVectors(up, d); M1.makeBasis(x, up, d); hand.quaternion.setFromRotationMatrix(M1); hand.position.set(...bar.a); hand.scale.setScalar(ease(pop) * (g.id === 'fireball' ? 1 + .08 * S(performance.now() * .02) : 1) / scale);
  }
  const tip = v => { hand.updateWorldMatrix(true, false); return v.set(...muzzle).applyMatrix4(hand.matrixWorld); };
  // rockets take turns between the pods. Returns null when the mecha gave no such point.
  let podN = 0; const muzzleOf = (m, kind) => kind === 'rocket' && m.pods?.length ? m.pods[podN++ % m.pods.length] : m.gun || null;
  function shots(s, dt, time, guns) {
    for (const n of SHOTS) flocks[n]?.open();
    for (const b of s.shots || []) {
      const n = 'shot_' + b.kind; if (!MODEL[n]) continue; const own = b.src && b.src === s.arms?.now?.id && !s.powers?.mecha; let o = off.get(b.id); const y = ground(b.x, b.z) + (b.y ?? 1);
      if (!o) { o = [0, 0, 0, 0]; off.set(b.id, o); const from = b.src === 'mecha' && guns ? muzzleOf(guns, b.kind) : null; if ((own || from) && b.t < .1) { if (from) V1.set(...from); else tip(V1); const L = Math.hypot(V1.x - b.x, V1.z - b.z); if (L < (from ? 4 : 2.5)) { o[0] = V1.x - b.x; o[1] = V1.y - y; o[2] = V1.z - b.z; } } } else { const k = Math.exp((b.src === 'mecha' ? -8 : -14) * dt); o[0] *= k; o[1] *= k; o[2] *= k; } o[3] = time;
      V1.set(b.x + o[0], y + o[1], b.z + o[2]); const yaw = b.yaw || 0; if (b.kind === 'ball') EUL.set(b.t * 11, yaw, 0, 'YXZ'); else if (b.kind === 'boomerang') EUL.set(.18, time * 22, .12, 'YXZ'); else EUL.set(0, yaw, 0, 'YXZ'); flock(n, 64).put(M1.compose(V1, Q1.setFromEuler(EUL), UNIT));
      if (b.kind === 'rocket' && Math.random() < dt * 60) puff(V1.x - S(yaw) * .35, V1.y, V1.z - K(yaw) * .35, 1, { sp: .5, up: .4, g: -.6, life: .55, r: .12, c: ['#fff6dc', '#dcd3c0', '#f7a23b'] }); else if ((b.kind === 'fireball' || b.kind === 'demon') && Math.random() < dt * 45) puff(V1.x, V1.y, V1.z, 1, { sp: .6, up: .7, g: -1, life: .35, r: .09, c: b.kind === 'demon' ? ['#c58cff', '#7b3fc4'] : ['#f7a23b', '#e4572e', '#fff2b0'] });
    }
    for (const n of SHOTS) flocks[n]?.close(); if (off.size) for (const [id, o] of off) if (o[3] !== time) off.delete(id);
  }
  function drawDemons(s, dt, time) {
    const L = s.powers?.demons || []; if (!L.length && !demons.size) return; for (const d of L) {
      const name = 'demon_' + d.type; if (!idle[name]) continue; let a = demons.get(d.id); if (!a) { a = idle[name].pop() || new Body(name, scene); a.ph = d.id * 1.7; a.dist = 0; a.x = d.x; a.z = d.z; demons.set(d.id, a); puff(d.x, ground(d.x, d.z) + .5, d.z, 8, { sp: 1.6, up: 2, r: .1, life: .5, c: ['#7b3fc4', '#c58cff', '#3b2352'] }); } a.sync(); a.seen = time; a.o.visible = true;
      a.dist += Math.hypot(d.x - a.x, d.z - a.z); a.x = d.x; a.z = d.z; const v = Math.hypot(d.vx || 0, d.vz || 0), go = clamp(v / 3, 0, 1), hit = d.state === 'attack' ? S(clamp((d.t || 0) / .35, 0, 1) * PI) : 0, clip = a.play(d.state === 'attack' ? 'attack' : v > .4 ? 'move' : 'idle', dt), fly = d.type === 'flying', gy = ground(d.x, d.z) + (d.y || 0);
      if (clip) { a.o.position.set(d.x, gy, d.z); a.o.rotation.set(0, d.yaw || 0, 0); } else { const st = a.dist * 5; a.o.position.set(d.x + S(d.yaw || 0) * hit * .3, gy + (fly ? .12 * S(time * 3 + a.ph) : .09 * go * Math.abs(S(st)) + .02 * S(time * 3 + a.ph)), d.z + K(d.yaw || 0) * hit * .3); a.o.rotation.set(go * .16 + hit * .5, d.yaw || 0, .09 * go * S(st), 'YXZ'); const w = .35 + .6 * S(time * 17 + a.ph); if (a.parts.wingL && fly) { a.parts.wingL.rotation.z = w; a.parts.wingR.rotation.z = -w; } }
    }
    for (const [id, a] of demons) if (a.seen !== time) { a.o.visible = false; idle[a.name].push(a); demons.delete(id); }
  }
  // after every bone has its place
  const sit = (bone, at, yaw, size) => { V1.set(...at).applyMatrix4(bone.matrixWorld); if (yaw == null) Q1.setFromRotationMatrix(M2.extractRotation(bone.matrixWorld)); else Q1.setFromAxisAngle(UP, yaw); return M1.compose(V1, Q1, V2.setScalar(size)); };
  function late(s, turtles) {
    const lv = id => s.powers?.lv?.(id) || 0, gun = lv('turret'), jets = lv('jets'), cams = lv('gopro'), A = gun && flock(TURRET[gun - 1], 24), B = jets && flock('jets', 24), D = cams && flock('gopro', 24); for (const n of TURRET) flocks[n]?.open(); flocks.jets?.open(); flocks.gopro?.open();
    if (gun || jets || cams) s.turtles.forEach((t, i) => { const a = turtles[i]; if (!a?.o.visible) return; const b = a.ch.userData.bones, k = a.o.scale.x / 1.3; if (A) A.put(sit(b.body, SHELL, t.gunYaw ?? t.yaw, k)); if (D) D.put(sit(b.head, HEAD, null, k)); if (B) { B.put(sit(b.body, REAR, null, k)); if (t.jetT > 0) for (const q of [1, -1]) { V1.set(q * .075, .055, -.12).applyMatrix4(M1); fx.flame(V1, V2.set(0, 0, -1).transformDirection(M1), .055, .42); } } });
    for (const n of TURRET) flocks[n]?.close(); flocks.jets?.close(); flocks.gopro?.close();
  }
  function traps(s) { const L = s.powers?.traps; if (!L?.length) { flocks.snack?.open(); flocks.snack?.close(); flocks.snack_poison?.open(); flocks.snack_poison?.close(); return; } flocks.snack?.open(); flocks.snack_poison?.open(); for (const t of L) flock(t.poison ? 'snack_poison' : 'snack', 8).put(M1.makeRotationY(t.x * 3).setPosition(t.x, ground(t.x, t.z), t.z), t.full !== false); flocks.snack?.close(); flocks.snack_poison?.close(); }
  return {
    grip, hold, late, tip,
    // where the blade starts and ends now, from js/slots.js
    blade(g, a, b) { const s = MODEL[g.name]; hand.updateWorldMatrix(true, false); a.set(0, 0, s.grip.right + .16).applyMatrix4(hand.matrixWorld); b.set(0, 0, s.size).applyMatrix4(hand.matrixWorld); },
    get muzzle() { return hand.visible; }, horn(t) { hornAt = t; },
    muzzleOf: (m, kind) => kind === 'rocket' && m?.pods?.length ? m.pods[podN % m.pods.length] : m?.gun || null,
    // guns: what drawMecha returned
    draw(s, dt, time, guns) { shots(s, dt, time, guns); drawDemons(s, dt, time); traps(s); },
    // starts loading what this player has
    reset(s) { off.clear(); hornAt = was = -9; for (const [, a] of demons) { a.o.visible = false; idle[a.name].push(a); } demons.clear(); for (const w of s.arms?.list || []) if (w.id !== 'broom') get(heldModel(w.id, w.level)); const own = s.powers?.own || {}; for (const [id, n] of [['turret', TURRET[(own.turret || 1) - 1]], ['jets', 'jets'], ['gopro', 'gopro'], ['snack', 'snack'], ['poison', 'snack_poison'], ['mecha', 'mecha'], ['god', 'god']]) if (own[id]) get(n); if (own.demon) for (const t of s.powers.picks || []) if (MODEL['demon_' + t]) get('demon_' + t); for (const w of s.arms?.list || []) { const n = 'shot_' + ({ paintgun: 'paint', gun: 'bullet' }[w.id] || w.id); if (MODEL[n]) get(n); } if (own.turret) get('shot_' + ['paint', 'pellet', 'laser'][own.turret - 1]); },
    // one of each kind of draw call, for the first draw
    warm(on) { const f = flock('shot_paint', 64); f.open(); if (on) f.put(ONE); f.close(); },
  };
}
