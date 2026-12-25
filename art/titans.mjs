// Packs the models made by art/realistic/game_*.py into ../models: `node titans.mjs god mecha`.
import fs from 'fs'; import path from 'path'; import sharp from 'sharp'; import { NodeIO } from '@gltf-transform/core'; import { ALL_EXTENSIONS } from '@gltf-transform/extensions'; import { quantize, prune, weld, join, flatten } from '@gltf-transform/functions';
const IN = process.env.GAME_IN || '/work/game', OUT = path.resolve(import.meta.dirname, '../models'), SIZE = +process.env.SIZE || 2048;
for (const n of process.argv.slice(2)) {
  const io = new NodeIO().registerExtensions(ALL_EXTENSIONS), doc = await io.read(`${IN}/${n}.glb`), root = doc.getRoot(), buf = root.listBuffers()[0];
  for (const m of root.listMeshes()) for (const p of m.listPrimitives()) p.setMaterial(null); for (const q of root.listNodes()) if (q.getMesh()) q.setName('skin_' + q.getName()); // a mesh may not share a bone's name
  await doc.transform(weld(), prune({ keepAttributes: true, keepLeaves: true }), quantize({ quantizePosition: 14, quantizeNormal: 8, quantizeTexcoord: 12, quantizeWeight: 8 }));
  for (const m of root.listMeshes()) for (const p of m.listPrimitives()) { const J = p.getAttribute('JOINTS_0'); if (J) J.setArray(new Uint8Array(J.getArray())); }
  const { json, resources } = await io.writeJSON(doc, {}), key = Object.keys(resources).find(k => k.endsWith('.bin')); json.buffers[0].uri = 'data:application/octet-stream;base64,' + Buffer.from(resources[key]).toString('base64');
  const s = JSON.stringify(json); fs.writeFileSync(`${OUT}/${n}.gltf.json`, s); const say = [`${n}.gltf.json ${s.length >> 10} KB`];
  for (const [k, q] of [['c', 82], ['n', 84]]) { const f = `${OUT}/${n}_${k}.webp`; const src = `${IN}/${n}_${k}.png`, rgb = await sharp(src).removeAlpha().resize(SIZE, SIZE).raw().toBuffer(), al = await sharp(src).extractChannel(3).resize(SIZE, SIZE).raw().toBuffer(), all = Buffer.alloc(SIZE * SIZE * 4); for (let i = 0; i < SIZE * SIZE; i++) { rgb.copy(all, i * 4, i * 3, i * 3 + 3); all[i * 4 + 3] = al[i]; } /* apart: resizing would blank colours where alpha is 0 */ await sharp(all, { raw: { width: SIZE, height: SIZE, channels: 4 } }).webp({ quality: q, alphaQuality: 80, exact: true, effort: 6, smartSubsample: true }).toFile(f); say.push(`${n}_${k}.webp ${fs.statSync(f).size >> 10} KB`); }
  console.log(say.join(', '));
}
