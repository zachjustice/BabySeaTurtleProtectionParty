// Saves the cartoon beach and the cartoon characters as two pictures, and prints the camera. node toon.mjs <folder> <name> <view> <w> <h>
import http from 'http'; import fs from 'fs'; import path from 'path'; import { chromium } from '../node_modules/playwright/index.mjs';
const ROOT = path.resolve(import.meta.dirname, '../..'), TYPE = { '.js': 'text/javascript', '.html': 'text/html', '.woff2': 'font/woff2' }, [dir, name, view, w, h] = process.argv.slice(2);
const server = http.createServer((q, r) => { const f = path.join(ROOT, path.normalize(new URL(q.url, 'http://x').pathname)); fs.readFile(f, (e, d) => { r.writeHead(e ? 404 : 200, { 'Content-Type': TYPE[path.extname(f)] || 'application/octet-stream' }); r.end(d); }); }).listen(0, '127.0.0.1'); await new Promise(r => server.once('listening', r));
const b = await chromium.launch({ executablePath: fs.existsSync('/opt/pw-browsers/chromium') ? '/opt/pw-browsers/chromium' : undefined, args: ['--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }), p = await b.newPage(); p.setDefaultTimeout(0); p.on('pageerror', e => console.error(e.message));
await p.goto(`http://127.0.0.1:${server.address().port}/art/concepts/page.html`); await p.waitForFunction('window.shoot');
for (const layer of ['bg', 'fg']) fs.writeFileSync(path.join(dir, `${name}_${layer}.png`), Buffer.from(await p.evaluate(([v, w, h, layer]) => shoot('contrast', v, w, h, { layer }), [view, +w, +h, layer]), 'base64'));
console.log(JSON.stringify(await p.evaluate('window.CAM'))); await b.close(); server.close();
