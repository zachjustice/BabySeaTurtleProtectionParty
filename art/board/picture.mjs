// Writes ../../pictures/<name>.webp from the board's items: `node picture.mjs ak47 rocket`. Add `to=folder` to write somewhere else.
import http from 'http'; import fs from 'fs'; import path from 'path'; import { chromium } from 'playwright';
const ROOT = path.resolve(import.meta.dirname, '../..'), TYPE = { '.js': 'text/javascript', '.html': 'text/html' }, args = process.argv.slice(2), to = args.find(a => a.startsWith('to='))?.slice(3) || `${ROOT}/pictures`, names = args.filter(a => !a.startsWith('to='));
const server = http.createServer((q, r) => { const f = path.join(ROOT, path.normalize(new URL(q.url, 'http://x').pathname)); fs.readFile(f, (e, d) => { r.writeHead(e ? 404 : 200, { 'Content-Type': TYPE[path.extname(f)] || 'application/octet-stream' }); r.end(d); }); }).listen(0, '127.0.0.1'); await new Promise(r => server.once('listening', r));
const browser = await chromium.launch({ executablePath: process.env.CHROME, args: ['--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }), page = await browser.newPage(); page.setDefaultTimeout(0); page.on('pageerror', e => console.error(e.message));
try {
  await page.goto(`http://127.0.0.1:${server.address().port}/art/board/page.html`); await page.waitForFunction('window.make', null, { timeout: 60000 }); const all = await page.evaluate(async () => (window.P = await import('./picture.js')).NAMES), odd = names.filter(n => !all.includes(n));
  if (!names.length || odd.length) throw Error(`${odd.length ? 'No item called ' + odd : 'Name the items to draw'}. There are: ${all.join(' ')}`);
  fs.mkdirSync(to, { recursive: true }); for (const n of names) { const b = Buffer.from((await page.evaluate(n => P.picture(n), n)).split(',')[1], 'base64'); fs.writeFileSync(`${to}/${n}.webp`, b); console.log(n, b.length >> 10, 'KB'); }
} finally { await browser.close(); server.close(); }
