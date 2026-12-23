import * as THREE from 'three';
import { GLTFExporter } from 'three/addons/exporters/GLTFExporter.js';
import * as C from './characters.js';

const REST = { a: [-.42, 1.615, .2], d: [.02, -1, .02], tR: .62 };
const EXP = [new THREE.MeshStandardMaterial({ name: 'character', vertexColors: true, roughness: 1, metalness: 0 }), new THREE.MeshStandardMaterial({ name: 'eye_glint', color: '#ffffff', emissive: '#fffdf6', roughness: 1 })];
// ---- runtime export for the browser game: body once, faces as swappable meshes ----
const GAME = {
  ranger: { mk: f => C.ranger({ broom: REST, ...f }), both: true, faces: { smile: {}, shout: { mouth: 'open', brow: .22 }, happy: { happy: true, mouth: 'open' } } },
  turtle: { mk: f => C.turtle(f), faces: { open: {}, happy: { face: 'happy' }, sad: { face: 'sad' } } },
  raccoon: { mk: f => C.raccoon(f), faces: { open: {}, grin: { grin: true } } },
  gull_fly: { mk: f => C.gull({ fly: true, ...f }), faces: { open: {}, stun: { stun: true } } },
  teen_cap: { mk: f => C.teen({ style: 'cap', gripR: true, ...f }), phone: true, faces: { flat: {}, open: { mouth: 'open' } } },
  teen_long: { mk: f => C.teen({ style: 'long', ...f }), faces: { flat: { happy: true, mouth: 'smile' }, open: { mouth: 'open' } } },
};
export const GAMEN = Object.keys(GAME);
export async function gameGlb(name) {
  const d = GAME[name], extra = d.both ? { broom: { ...REST, tL: .3 } } : {}; let o = null; const F = {};
  for (const [f, opt] of Object.entries(d.faces)) { const q = d.mk({ ...extra, ...opt }); F[f] = q.userData.part('face'); if (!o) o = q; }
  o.name = name; const m = o.userData.mesh; m.geometry = o.userData.part('body'); m.name = 'body'; m.material = EXP;
  for (const [f, g] of Object.entries(F)) { const s = new THREE.SkinnedMesh(g, EXP); s.name = 'face_' + f; o.add(s); s.bind(m.skeleton, new THREE.Matrix4()); }
  if (d.phone) { const g = C.gripPoint(o, 'R'), b = o.userData.bones.handR, p = C.phone(); o.updateMatrixWorld(true); p.name = 'phone'; p.position.copy(g).add(new THREE.Vector3(0, .035, 0)); p.quaternion.setFromRotationMatrix(new THREE.Matrix4().lookAt(C.headPoint(o), p.position, new THREE.Vector3(0, 1, 0))); o.add(p); o.updateMatrixWorld(true); b.attach(p); p.traverse(q => { if (q.isMesh) q.material = new THREE.MeshStandardMaterial({ color: q.material.color }); }); }
  const br = o.children.find(c => c.name === 'broom'); if (br) { const g = br.children[0].geometry.clone(); g.clearGroups(); g.deleteAttribute('skinIndex'); g.deleteAttribute('skinWeight'); br.children[0].geometry = g; br.children[0].material = EXP[0]; }
  return pack(o);
}
export async function pack(o) { o.traverse(q => { q.userData = {}; }); const buf = await new GLTFExporter().parseAsync(o, { binary: true, onlyVisible: false }); let s = ''; const u = new Uint8Array(buf); for (let i = 0; i < u.length; i += 32768) s += String.fromCharCode(...u.subarray(i, i + 32768)); return btoa(s); }
