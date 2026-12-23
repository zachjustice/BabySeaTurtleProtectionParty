// Level 1 beach, baked into one file for the game.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import * as W from './world.js';
import { PAL, at, h } from './world.js';
import { rng, sph, blob, cone, tube, group, put } from './sdf.js';
import { simplify } from './build.js';
const slim = g => { const w = weld(g), a = w.attributes, m = simplify({ pos: a.position.array, nor: a.normal.array, col: a.color.array, idx: new Uint32Array(w.index.array) }, 24, .006); const o = new THREE.BufferGeometry(); o.setAttribute('position', new THREE.BufferAttribute(m.pos, 3)); o.setAttribute('normal', new THREE.BufferAttribute(m.nor, 3)); o.setAttribute('color', new THREE.BufferAttribute(m.col, 3)); o.setIndex(new THREE.BufferAttribute(m.idx, 1)); return o; };
const flat = (root, name, thin) => { const L = []; root.updateMatrixWorld(true); root.traverse(o => { if (!o.isMesh || o.isInstancedMesh || o.material.map) return; const ms = [].concat(o.material), src = o.geometry.index ? o.geometry.toNonIndexed() : o.geometry.clone(); const g = new THREE.BufferGeometry(); g.setAttribute('position', src.attributes.position.clone()); g.setAttribute('normal', src.attributes.normal.clone()); const n = g.attributes.position.count, c = ms[0].color, C = new Float32Array(n * 3); for (let i = 0; i < n; i++) c.toArray(C, i * 3); g.setAttribute('color', new THREE.BufferAttribute(C, 3)); g.applyMatrix4(o.matrixWorld); L.push(thin ? slim(g).toNonIndexed() : g); }); let g = mergeGeometries(L); g = weld(g); const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ vertexColors: true, name })); m.name = name; return m; };
const weld = g => { const a = g.attributes, map = new Map(), idx = [], keep = []; const q = v => Math.round(v * 2000); for (let i = 0; i < a.position.count; i++) { const k = [q(a.position.getX(i)), q(a.position.getY(i)), q(a.position.getZ(i)), Math.round(a.normal.getX(i) * 60), Math.round(a.normal.getY(i) * 60), Math.round(a.normal.getZ(i) * 60), Math.round(a.color.getX(i) * 255), Math.round(a.color.getY(i) * 255), Math.round(a.color.getZ(i) * 255)].join(); let j = map.get(k); if (j === undefined) { j = keep.length; map.set(k, j); keep.push(i); } idx.push(j); } const o = new THREE.BufferGeometry(); for (const n of ['position', 'normal', 'color']) { const s = a[n], A = new Float32Array(keep.length * 3); keep.forEach((i, j) => { A[j * 3] = s.getX(i); A[j * 3 + 1] = s.getY(i); A[j * 3 + 2] = s.getZ(i); }); o.setAttribute(n, new THREE.BufferAttribute(A, 3)); } o.setIndex(idx); return o; };
export function level() {
  const tmp = new THREE.Scene(), w = W.world(tmp, { zr: [-34, 20], coarse: true, waves: 20, split: true });
  const ground = group(), sea = group(), props = group(), signs = group();
  for (const o of [...w.children]) (o.userData.sea ? sea : o.userData.prop ? props : ground).add(o);
  props.add(at(W.nest(), -16.4, -.4), at(W.stakes(1.6, [1]), -16.4, -.4));
  const s1 = at(W.sign([['TURTLE NEST']], { w: 1.5, hh: .42, y: .95, size: .19 }), -17.1, -3.1, .2), s2 = at(W.sign([['OCEAN']], { w: 1.35, hh: .4, y: 1, arrow: 1 }), -10.2, -5.9, .1); props.add(s1, s2);
  props.add(W.fence([[-21, -6.9], [-16, -7.2], [-11, -6.9], [-6, -7.3], [-2.6, -7.9]]));
  props.add(at(W.umbrella(), -6.0, -6.1, .2, -.1), at(W.towel(1.25, 2.2, '#5d97a5', '#f3ecdc'), -4.9, -5.3, .35), at(W.cooler(), -7.0, -5.35, .3), at(W.boombox(), -3.75, -5.75, -.2, 0, 1.1));
  props.add(at(W.castle(), -12.6, 5.3, .4, -.02, 1.05), at(W.bucket('#5d97a5'), -11.6, 5.7), at(W.bucket(), -2.9, 5.6, 0));
  props.add(at(put(blob([cone([-.9, .1, 0], [.7, .14, .1], .14, .09), cone([.2, .14, .05], [.65, .42, -.1], .07, .04)], '#b7a084', { k: .06 })), -6.6, 6.5, .25, 0, 1.2));
  for (const [x, z, k] of [[-8.2, 5.9, 0], [-14.5, 6.4, 1], [-3.4, -3.2, 0], [-9.4, -6.2, 1], [-1.9, 3.6, 0]]) props.add(at(k ? W.shell('#e9b8a2') : W.starfish(), x, z, x, .01, 1.2));
  signs.name = 'signs'; props.updateMatrixWorld(true); const tx = []; props.traverse(o => { if (o.isMesh && o.material.map) tx.push(o); }); for (const o of tx) { const m = new THREE.Mesh(o.geometry, new THREE.MeshStandardMaterial({ map: o.material.map, transparent: true, name: 'sign' })); m.applyMatrix4(o.matrixWorld); signs.add(m); }
  const out = group(flat(ground, 'ground'), flat(sea, 'sea'), flat(props, 'props', 1), signs); out.name = 'level';
  console.log('LEVEL ' + out.children.slice(0, 3).map(m => m.name + ' ' + m.geometry.index.count / 3 + ' tris ' + m.geometry.attributes.position.count + ' v').join(', ')); return out;
}
