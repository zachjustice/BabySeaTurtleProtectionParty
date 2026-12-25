// Draws the drafts: `node shoot.mjs <out folder> [name:view:width:height ...]`.
import http from 'http'; import fs from 'fs'; import path from 'path'; import { chromium } from 'playwright';
const ROOT = path.resolve(import.meta.dirname, '../..'), TYPE = { '.js': 'text/javascript', '.html': 'text/html', '.woff2': 'font/woff2' };
const server = http.createServer((q, r) => { const f = path.join(ROOT, path.normalize(new URL(q.url, 'http://x').pathname)); fs.readFile(f, (e, d) => { r.writeHead(e ? 404 : 200, { 'Content-Type': TYPE[path.extname(f)] || 'application/octet-stream' }); r.end(d); }); }).listen(0, '127.0.0.1'); await new Promise(r => server.once('listening', r));
const [out, ...jobs] = process.argv.slice(2); fs.mkdirSync(out, { recursive: true });
const browser = await chromium.launch({ executablePath: process.env.CHROME, args: ['--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }), page = await browser.newPage(); page.setDefaultTimeout(0); page.on('pageerror', e => console.error(e.message)); page.on('console', m => { if (m.type() === 'error' || m.type() === 'warning') console.error(m.text().slice(0, 1500)); });
await page.goto(`http://127.0.0.1:${server.address().port}/art/concepts/page.html`); await page.waitForFunction('window.shoot');
const save = async (n, v, w, h, o, f) => fs.writeFileSync(path.join(out, f), Buffer.from(await page.evaluate(([n, v, w, h, o]) => shoot(n, v, w, h, o), [n, v, w, h, o]), 'base64'));
for (const j of jobs) { const [n, v, w = 900, h = 700, frames] = j.split(':'), t = Date.now();
  if (frames) for (let i = 0; i < +frames; i++) await save(n, v, +w, +h, { frame: i, frames: +frames, jpg: 1 }, `${n}_${v}_${String(i).padStart(3, '0')}.jpg`); else await save(n, v, +w, +h, {}, `${n}_${v}.png`);
  console.log(j, ((Date.now() - t) / 1000).toFixed(1) + 's'); }
await browser.close(); server.close();
