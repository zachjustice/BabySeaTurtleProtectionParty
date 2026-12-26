// The browser takes the 3D picture away in a level and gives it back: the level must wait, say so, and carry on.
// Usage: node tests/browser/lost.mjs. Needs Playwright on the machine, not in this project.
import { createServer } from 'node:http'; import { readFile } from 'node:fs/promises'; import { createRequire } from 'node:module'; import { extname, join, normalize } from 'node:path'; import { fileURLToPath } from 'node:url'; import assert from 'node:assert/strict';
const { chromium } = createRequire('/')('playwright'), root = fileURLToPath(new URL('../../', import.meta.url)), TYPE = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.woff2': 'font/woff2', '.jpg': 'image/jpeg', '.webp': 'image/webp' };
const server = createServer(async (q, r) => { try { const u = decodeURIComponent(new URL(q.url, 'http://x').pathname), f = u === '/' ? '/index.html' : u, body = await readFile(join(root, normalize(f))); r.writeHead(200, { 'content-type': TYPE[extname(f)] || 'application/octet-stream' }); r.end(body); } catch { r.writeHead(404); r.end(); } }).listen(0);
const browser = await chromium.launch(), p = await browser.newPage(), errors = []; p.on('pageerror', e => errors.push(e.message));
const picture = f => p.evaluate(f => { window.X ??= document.getElementById('view').getContext('webgl2').getExtension('WEBGL_lose_context'); X[f](); }, f), mode = m => p.waitForFunction(m => document.body.dataset.mode === m, m, { timeout: 90000 });
try {
  await p.goto(`http://localhost:${server.address().port}/#test`); await p.waitForFunction('window.game', null, { timeout: 90000 });
  const step = () => p.evaluate(() => { const a = game.sim.t; for (let i = 0; i < 20; i++) game.tick(1 / 60); return game.sim.t - a; });
  await p.click('#start'); assert.ok(await step() > .3, 'the level runs');
  await picture('loseContext'); await mode('paused'); assert.ok(await p.isVisible('#gone')); assert.ok(!await p.isVisible('#resume')); await p.keyboard.press('Escape'); assert.equal(await step(), 0, 'the level waits');
  await picture('restoreContext'); await p.waitForSelector('#resume', { state: 'visible' }); assert.ok(!await p.isVisible('#gone')); assert.equal(await step(), 0, 'it waits for Continue');
  await p.click('#resume'); assert.ok(await step() > .3, 'the level carries on'); assert.deepEqual(errors, []); console.log('ok');
} finally { await browser.close(); server.close(); }
