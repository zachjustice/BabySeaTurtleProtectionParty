// Rebuilds ../models. `node build.mjs` for all, or name some: `node build.mjs level turtle`. `level` includes the sand and sea pictures.
import http from 'http'; import fs from 'fs'; import path from 'path'; import { chromium } from 'playwright'; import sharp from 'sharp'; import { pack } from './pack.mjs';
const ROOT = path.resolve(import.meta.dirname, '..'), OUT = ROOT + '/models/', TYPE = { '.js': 'text/javascript', '.html': 'text/html', '.json': 'application/json', '.woff2': 'font/woff2' };
const server = http.createServer((q, r) => { const f = path.join(ROOT, path.normalize(new URL(q.url, 'http://x').pathname)); fs.readFile(f, (e, d) => { r.writeHead(e ? 404 : 200, { 'Content-Type': TYPE[path.extname(f)] || 'application/octet-stream' }); r.end(d); }); }).listen(0, '127.0.0.1'); await new Promise(r => server.once('listening', r));
const browser = await chromium.launch({ executablePath: process.env.CHROME, args: ['--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }), page = await browser.newPage(); page.setDefaultTimeout(0); page.on('pageerror', e => console.error(e.message));
await page.goto(`http://127.0.0.1:${server.address().port}/art/page.html`); await page.waitForFunction('window.bake');
const names = process.argv.slice(2), all = [...await page.evaluate('NAMES'), 'level'];
for (const n of all) if (!names.length || names.includes(n)) { const json = await pack(n, Buffer.from(await page.evaluate(n === 'level' ? 'level()' : `model('${n}')`), 'base64')); fs.writeFileSync(OUT + n + '.gltf.json', json); console.log(n, json.length >> 10, 'KB'); }
if (!names.length || names.includes('level')) {
  const p = await page.evaluate('bake()'), raw = b => sharp(Buffer.from(b, 'base64')).removeAlpha().raw().toBuffer({ resolveWithObject: true }), { data: A, info } = await raw(p.lit), { data: B } = await raw(p.dark), n = info.width * info.height, r = new Float32Array(n), O = Buffer.alloc(n * 4);
  // alpha: 255 in full sun, 128 in shadow
  for (let i = 0, k = 0; i < n; i++, k += 3) r[i] = (B[k] + B[k + 1] + B[k + 2] + 1) / (A[k] + A[k + 1] + A[k + 2] + 1); const lo = r.slice().sort()[n >> 1];
  for (let i = 0; i < n; i++) { A.copy(O, i * 4, i * 3, i * 3 + 3); O[i * 4 + 3] = 128 + Math.round(Math.min(1, Math.max(0, (1 - r[i]) / (1 - lo))) * 15) / 15 * 127; }
  const webp = { lossless: true, effort: 6, exact: true }; await sharp(O, { raw: { width: info.width, height: info.height, channels: 4 } }).webp(webp).toFile(OUT + 'ground.webp'); await sharp(Buffer.from(p.sea, 'base64')).removeAlpha().webp(webp).toFile(OUT + 'sea.webp'); console.log('ground, sea');
}
await browser.close(); server.close();
