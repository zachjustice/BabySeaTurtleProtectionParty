// Clicks through result, store, slots, undo, reload, next level and a failed level.
// Usage: node tests/browser/flow.mjs [folder for screenshots]. Needs Playwright on the machine, not in this project.
import { createServer } from 'node:http'; import { readFile, mkdir } from 'node:fs/promises'; import { createRequire } from 'node:module'; import { extname, join, normalize } from 'node:path'; import { fileURLToPath } from 'node:url'; import assert from 'node:assert/strict';
const { chromium } = createRequire('/')('playwright'), root = fileURLToPath(new URL('../../', import.meta.url)), shots = process.argv[2], PORT = 8140;
const TYPE = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.woff2': 'font/woff2', '.jpg': 'image/jpeg', '.webp': 'image/webp', '.png': 'image/png' };
const server = createServer(async (q, r) => { try { const p = decodeURIComponent(new URL(q.url, 'http://x').pathname), body = await readFile(join(root, normalize(p === '/' ? '/index.html' : p))); r.writeHead(200, { 'content-type': TYPE[extname(p)] || 'text/html' }).end(body); } catch { r.writeHead(404).end(); } });
await new Promise((ok, no) => server.on('error', no).listen(PORT, ok)); if (shots) await mkdir(shots, { recursive: true });
const browser = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader'] });
try {
  const context = await browser.newContext({ viewport: { width: 1024, height: 640 } }), page = await context.newPage(), errors = [], outside = [];
  page.on('pageerror', e => errors.push(e.message)); page.on('console', m => { if (m.type() === 'error' && !/favicon/.test(m.location().url)) errors.push(m.text()); }); page.on('request', q => { if (!/^(http:\/\/localhost:8140|data:|blob:)/.test(q.url())) outside.push(q.url()); });
  const K = k => page.locator(`#store [data-k="${k}"]`), text = s => page.locator(s).innerText(), mode = () => page.evaluate(() => document.body.dataset.mode), P = () => page.evaluate(() => game.player), focused = () => page.evaluate(() => document.activeElement.dataset.k || document.activeElement.id), rest = () => page.waitForTimeout(450);
  const load = async () => { await page.goto(`http://localhost:${PORT}/index.html#test`); await page.reload(); await page.waitForFunction(() => window.game, null, { timeout: 90000 }); };
  // every size: nothing cut off, nothing off the screen, the page never scrolls
  const fits = async name => {
    for (const [width, height] of [[1024, 640], [1280, 720], [1440, 900], [1920, 1080]]) {
      await page.setViewportSize({ width, height }); await page.waitForTimeout(60); if (shots) await page.screenshot({ path: join(shots, `${name}-${width}.png`) });
      const bad = await page.evaluate(() => {
        const out = [], W = innerWidth, H = innerHeight; if (scrollY || document.scrollingElement.scrollTop || document.body.scrollTop || document.querySelector('#store').scrollTop) out.push('page scrolled');
        for (const e of document.querySelectorAll('#store *, #end *, #title button')) { const r = e.getBoundingClientRect(); if (!r.width || e.closest('svg')) continue; const inList = e.closest('#items') && e.id !== 'items'; if (e.scrollWidth > e.clientWidth + 1 && getComputedStyle(e).display !== 'inline') out.push('cut off sideways: ' + (e.dataset.k || e.id || e.tagName) + ' ' + e.textContent.slice(0, 40)); if (r.left < -1 || r.right > W + 1 || (!inList && (r.top < -1 || r.bottom > H + 1))) out.push('off screen: ' + (e.dataset.k || e.id || e.className || e.tagName)); }
        const p = document.querySelector('#pick'); if (p?.scrollHeight > p?.clientHeight + 1) out.push('detail panel scrolls'); return out;
      }); assert.deepEqual(bad, [], `${name} at ${width}x${height}`);
    } await page.setViewportSize({ width: 1024, height: 640 });
  };
  const idle = () => page.evaluate(() => { const s = game.sim; while (!s.done) { s.ev.length = 0; s.step(1 / 60, { mx: 0, mz: 0, ax: 0, az: 0 }); } game.tick(1 / 60); });
  const win = () => page.evaluate(async () => { globalThis.process ??= { argv: [] }; const { play, BOTS } = await import('/tools/bots.mjs'); play(1, BOTS.strong, null, game.sim); game.sim.ev.push({ k: 'done' }); game.tick(1 / 60); });

  // first visit: no store on the title
  await load(); assert.equal(await page.locator('#shop').isVisible(), false); await page.click('#start'); assert.equal(await mode(), 'play');
  // failed level
  await idle(); assert.equal(await mode(), 'end'); assert.match(await text('#verdict'), /Level 1 failed. Save 6 to pass/); await fits('failed'); const first = await P(); assert.equal(await text('#have'), '$' + first.money);
  await page.waitForFunction(() => document.activeElement.id === 'toStore'); await page.keyboard.press('Escape'); assert.equal(await mode(), 'end'); await page.keyboard.press('Enter'); assert.equal(await mode(), 'store'); assert.equal(await K('start').innerText(), 'Try level 1 again'); await K('start').click(); assert.equal(await mode(), 'play');
  // passed level
  await win(); assert.match(await text('#verdict'), /Level 1 passed/); assert.equal(await text('#score'), '12 of 12 reached the sea'); assert.equal(await page.locator('#final svg').count(), 12); await fits('passed'); const paid = await P(); assert.equal(paid.level, 2); assert.equal(paid.money - first.money, +(await text('#tot')).slice(1));
  await page.waitForFunction(() => document.activeElement.id === 'toStore'); await page.click('#toStore'); assert.equal(await K('start').innerText(), 'Start level 2'); assert.equal(await page.evaluate(() => document.querySelector('#items').scrollTop), 0); await fits('store');
  // buy with a double-click: one level, one payment. Then equip into the free slot.
  await K('item-shovel').click(); await K('buy').dblclick(); let p = await P(); assert.equal(p.owned.shovel, 1); assert.equal(p.money, paid.money - 150); assert.deepEqual(p.slots, ['broom', null, null]); assert.equal(await focused(), 'equip'); await fits('ask-free'); await rest();
  await page.keyboard.press('Enter'); assert.deepEqual((await P()).slots, ['broom', 'shovel', null]); assert.equal(await text('#said'), 'Shovel is in slot 2.');
  // undo, then buy again
  await K('undo').click(); p = await P(); assert.equal(p.money, paid.money); assert.deepEqual(p.slots, ['broom', null, null]); assert.equal(await K('undo').count(), 0);
  // Enter twice on Undo doesn't buy it again
  await K('buy').click(); await rest(); await K('undo').focus(); await page.keyboard.press('Enter'); await page.keyboard.press('Enter'); assert.deepEqual(await P(), p); await rest();
  // reload in the store: same money, items, slots
  await K('buy').click(); await rest(); await K('equip').click(); p = await P(); await load(); assert.deepEqual(await P(), p); assert.equal(await page.locator('#shop').isVisible(), true); await fits('title'); await page.click('#shop'); assert.equal(await K('undo').count(), 0); assert.equal(await text('#money'), '$' + p.money);
  // keyboard only: full slots, swap, move, take out
  await page.evaluate(() => { game.player = { ...game.player, money: 4000 }; }); await page.click('[data-k=all]'); await K('item-ball').focus(); await K('item-ball').click(); await page.keyboard.press('Enter'); assert.equal(await focused(), 'buy'); await page.keyboard.press('Enter'); await page.keyboard.press('3'); assert.deepEqual((await P()).slots, ['broom', 'shovel', 'ball']);
  await K('item-airhorn').click(); await rest(); await page.keyboard.press('Enter'); await page.keyboard.press('Enter'); assert.match(await text('.equip'), /Pick one to take out/); await fits('ask-full'); await rest(); await page.keyboard.press('Tab'); assert.equal(await focused(), 'equip1'); assert.ok(await page.evaluate(() => getComputedStyle(document.activeElement).outlineStyle === 'solid')); await page.keyboard.press('Enter'); assert.deepEqual((await P()).slots, ['broom', 'airhorn', 'ball']); assert.equal(await text('#said'), 'Air horn is in slot 2. Shovel is out.');
  await page.keyboard.press('1'); assert.deepEqual((await P()).slots, ['airhorn', 'broom', 'ball']); await page.click('[data-k=mine]'); assert.equal(await page.locator('.item').count(), 4); await K('item-shovel').click(); await page.keyboard.press('2'); assert.deepEqual((await P()).slots, ['airhorn', 'shovel', 'ball']); await fits('mine');
  // a held Enter doesn't keep buying
  await page.click('[data-k=all]'); await K('item-run').click(); await page.keyboard.press('Enter'); await page.keyboard.down('Enter'); await rest(); for (let i = 0; i < 3; i++) await page.keyboard.down('Enter'); await page.keyboard.up('Enter'); assert.equal((await P()).owned.run, 1);
  // demon: pick a kind. Arrows reach every item.
  await K('item-fireball').click(); await rest(); await K('buy').click(); await rest(); await K('skip').click(); await K('item-demon').click(); await fits('demon'); await K('buy2').click(); assert.deepEqual((await P()).picks, { demon: ['flying'] }); await rest();
  await K('item-demon').focus(); await page.keyboard.press('Home'); const seen = new Set([await focused()]); for (let i = 0; i < 40; i++) { await page.keyboard.press('ArrowRight'); seen.add(await focused()); assert.ok(await page.evaluate(() => { const r = document.activeElement.getBoundingClientRect(), b = document.querySelector('#items').getBoundingClientRect(); return r.top >= b.top - 1 && r.bottom <= b.bottom + 1; })); } assert.equal(seen.size, await page.locator('.item').count()); await page.keyboard.press('ArrowUp');
  // longest texts
  for (const id of ['mecha', 'god', 'bite']) { await K('item-' + id).click(); await fits(id); }
  await page.evaluate(() => { game.player = { ...game.player, money: 987654, level: 12, owned: { ...game.player.owned, hammer: 1, spear: 1, demon: 2, ball: 1 }, picks: { demon: ['melee', 'ranged'] }, slots: ['hammer', 'spear', 'shovel'] }; }); await K('item-boomerang').click(); await K('buy').click(); await fits('long-names'); await rest(); await K('equip').click(); await fits('long-message'); await K('item-demon').click(); await fits('demon-more');
  // no weapon: the button says you carry the broom, and the level starts with it
  for (const n of [0, 1, 2]) await K('out' + n).click(); assert.match(await K('start').innerText(), /Start level 12\s+You will carry the broom/); await fits('no-weapon'); await K('start').click(); assert.equal(await mode(), 'play'); assert.deepEqual(await page.evaluate(() => game.sim.arms.list.map(w => w.id)), ['broom']);
  await idle(); await page.waitForFunction(() => document.activeElement.id === 'toStore'); await page.keyboard.press('Enter'); await K('item-hammer').click(); await page.keyboard.press('1');
  // store keys stay out of the level
  for (const k of ['Escape', 'KeyP', 'KeyW', 'KeyE', 'KeyR', 'KeyF', 'Digit3']) await page.keyboard.press(k); assert.equal(await mode(), 'store'); await page.keyboard.down('KeyW'); p = await P(); await K('start').focus(); await page.keyboard.press('Enter'); assert.equal(await mode(), 'play');
  const g = await page.evaluate(() => ({ keys: game.keys.size, down: game.inp.down, press: game.inp.press, other: ['slot', 'dash', 'slam', 'mecha', 'god'].filter(k => game.inp[k]), arms: game.sim.arms.list.map(w => w.id), level: game.sim.level, focus: document.activeElement.id })); assert.deepEqual(g, { keys: 0, down: false, press: false, other: [], arms: p.slots.filter(Boolean), level: 12, focus: 'view' }); await page.keyboard.up('KeyW');
  await page.keyboard.press('Escape'); assert.equal(await mode(), 'paused'); await page.keyboard.press('Escape'); assert.equal(await mode(), 'play');
  // small window (1024x640 at 150%): the result scrolls inside its card, the equip choice comes into view
  const seen2 = s => page.evaluate(s => { const e = document.querySelector(s), r = e.getBoundingClientRect(), c = (e.closest('#pick, .card')).getBoundingClientRect(); return r.top >= Math.max(0, c.top) - 1 && r.bottom <= Math.min(innerHeight, c.bottom) + 1; }, s);
  await page.setViewportSize({ width: 683, height: 427 }); await idle(); await page.waitForFunction(() => document.activeElement.id === 'toStore'); if (shots) await page.screenshot({ path: join(shots, 'small-end.png') });
  assert.ok(await page.evaluate(() => { const r = document.querySelector('#end .card').getBoundingClientRect(); return r.top >= 0 && r.bottom <= innerHeight; }), 'card inside the window'); assert.ok(await seen2('#verdict')); assert.ok(await seen2('#toStore')); await page.evaluate(() => { const c = document.querySelector('#end .card'); c.scrollTop = c.scrollHeight; }); assert.ok(await seen2('#facts')); await page.keyboard.press('Enter');
  for (const [id, slots] of [['airhorn', ['broom', 'shovel', 'ball']], ['shovel', ['broom', null, null]]]) {
    await page.evaluate(slots => { game.player = { ...game.player, money: 4000, owned: { broom: 1, ...(slots[1] && { shovel: 1, ball: 1 }) }, picks: {}, slots }; }, slots); await K('item-' + id).click(); if (shots) await page.screenshot({ path: join(shots, `small-${id}.png`) }); await K('buy').click(); if (shots) await page.screenshot({ path: join(shots, `small-ask-${id}.png`) }); assert.ok(await seen2('.equip h4'), id); assert.ok(await seen2('[data-k=skip]'), id); await rest(); await K('skip').click(); await K('item-run').click(); assert.ok(await seen2('#pick h3')); await K('item-' + id).click(); if (shots) await page.screenshot({ path: join(shots, `small-own-${id}.png`) }); assert.ok(await seen2('.equip'), 'equip choice of an owned ' + id);
  } await page.setViewportSize({ width: 1024, height: 640 });
  // two tabs: the open store and the open result follow what the other tab saved
  const save = o => other.evaluate(o => { const k = 'turtle-party.player'; localStorage.setItem(k, JSON.stringify({ ...JSON.parse(localStorage.getItem(k)), ...o })); }, o), other = await context.newPage(); await other.goto(`http://localhost:${PORT}/docs/CONTRACT.md`);
  await K('buy').click(); assert.equal(await K('undo').count(), 1); await save({ money: 4321, rounds: 50 }); await page.waitForFunction(() => document.querySelector('#money').textContent === '$4,321'); assert.equal(await K('undo').count(), 0); assert.equal(await page.locator('.equip.ask').count(), 0); assert.equal(await text('#said'), 'Updated from your other tab.'); await rest();
  await K('start').click(); await save({ money: 5000, rounds: 51, owned: { broom: 1, rocket: 1 } }); await page.waitForTimeout(100); await idle(); p = await P(); assert.equal(p.rounds, 52); assert.equal(p.owned.rocket, 1); assert.equal(p.money, 5000 + +(await text('#tot')).slice(1)); await save({ money: 6000 }); await page.waitForFunction(() => document.querySelector('#have').textContent === '$6,000'); await other.close();
  assert.deepEqual(errors, []); assert.deepEqual(outside, []); console.log('ok');
} finally { await browser.close(); server.close(); }
