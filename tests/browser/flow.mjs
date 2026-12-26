// Clicks through the result clipboard, the pegboard store, hooks, undo, reload, next level, a failed level, two tabs, and the store without 3D.
// Usage: node tests/browser/flow.mjs [folder for screenshots] [1 to 5 to run only that part]. Needs Playwright on the machine, not in this project.
import { createServer } from 'node:http'; import { readFile, mkdir } from 'node:fs/promises'; import { createRequire } from 'node:module'; import { extname, join, normalize } from 'node:path'; import { fileURLToPath } from 'node:url'; import assert from 'node:assert/strict';
const { chromium } = createRequire('/')('playwright'), root = fileURLToPath(new URL('../../', import.meta.url)), shots = process.argv[2], PORT = 8140;
const TYPE = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.woff2': 'font/woff2', '.jpg': 'image/jpeg', '.webp': 'image/webp', '.png': 'image/png' };
const server = createServer(async (q, r) => { try { const p = decodeURIComponent(new URL(q.url, 'http://x').pathname), body = await readFile(join(root, normalize(p === '/' ? '/index.html' : p))); r.writeHead(200, { 'content-type': TYPE[extname(p)] || 'text/html' }).end(body); } catch { r.writeHead(404).end(); } });
await new Promise((ok, no) => server.on('error', no).listen(PORT, ok)); if (shots) await mkdir(shots, { recursive: true });
// Four parts side by side, each in its own browser with its own save.
const A5 = { combo: 1, dash: 1, jump: 1, dashattack: 1, slam: 1 }; // every attack: all boards are open
let nth = 0; const only = +process.argv[3] || 0;
const part = async test => {
  if (++nth !== only && only) return;
  const browser = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader'] }); try {
  const context = await browser.newContext({ viewport: { width: 1024, height: 640 } }), page = await context.newPage(), errors = [], outside = [];
  page.on('pageerror', e => errors.push(e.message)); page.on('console', m => { if (m.type() === 'error' && !/favicon/.test(m.location().url)) errors.push(m.text()); }); page.on('request', q => { if (!/^(http:\/\/localhost:8140|data:|blob:)/.test(q.url())) outside.push(q.url()); });
  const K = k => page.locator(`#store [data-k="${k}"]`), text = s => page.locator(s).innerText(), mode = () => page.evaluate(() => document.body.dataset.mode), P = () => page.evaluate(() => game.player), rest = () => page.waitForTimeout(650), set = o => page.evaluate(o => { game.player = { ...game.player, ...o }; }, o);
  const redraw = async () => { await page.evaluate(() => game.store.open()); await rest(); await run(.5); };
  const run = s => page.evaluate(s => { for (let i = 0; i < s * 30; i++) game.store.frame(1 / 30); }, s), said = async t => assert.equal(await text('#said'), t), focusOn = s => page.waitForFunction(s => document.activeElement?.matches(s), s, { timeout: 5000 });
  const load = async () => { await page.goto(`http://localhost:${PORT}/index.html#test`); await page.reload(); await page.waitForFunction(() => window.game?.store.ready, null, { timeout: 90000 }); };
  const shot = async name => { if (shots) await page.screenshot({ path: join(shots, name + '.png') }); };
  const flip = async c => { await K('sign-' + c).click(); await run(1.2); assert.equal(await K('sign-' + c).getAttribute('aria-pressed'), 'true'); };
  // every size: nothing cut off, nothing off the screen, no two tags on top of each other, the page never scrolls
  const fits = async (name, sizes = [[1024, 640], [1280, 720], [1920, 1080]]) => {
    await page.waitForTimeout(500);
    for (const [width, height] of sizes) {
      await page.setViewportSize({ width, height }); await page.waitForTimeout(80); await run(.1); await shot(`${name}-${width}`);
      const bad = await page.evaluate(() => {
        const out = [], W = innerWidth, H = innerHeight, box = e => e.getBoundingClientRect(), hit = (a, b) => Math.min(a.right, b.right) - Math.max(a.left, b.left) > 2 && Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top) > 2; if (scrollY || document.scrollingElement.scrollTop || document.body.scrollTop) out.push('page scrolled');
        for (const e of document.querySelectorAll('#store *, #end *, #title button')) { const r = box(e), s = getComputedStyle(e); if (!r.width || e.closest('svg, #flat, .more, #final') || e.matches('#paper header') /* stamps are tilted */ || s.visibility === 'hidden') continue; if (e.scrollWidth > e.clientWidth + 1 && s.display !== 'inline' && !e.matches('.item, #goods, #store, #foot, #signs') /* a sign tilts under the mouse */) out.push('cut off sideways: ' + (e.dataset.k || e.id || e.className || e.tagName) + ' ' + e.textContent.slice(0, 40)); if (r.left < -1 || r.right > W + 1 || r.top < -1 || r.bottom > H + 1) out.push('off screen: ' + (e.dataset.k || e.id || e.className || e.tagName)); }
        if (document.body.dataset.mode === 'store') { const T = [...document.querySelectorAll('.item:not([hidden]):not(:hover):not(:focus-visible) .tag')]; for (const a of T) for (const b of T) if (a !== b && hit(box(a), box(b))) out.push('tags overlap: ' + a.textContent.slice(0, 20) + ' / ' + b.textContent.slice(0, 20)); }
        const p = document.querySelector('#paper'); if (document.body.dataset.mode === 'end' && p.scrollHeight > p.clientHeight + 1) out.push('paper is too long'); return out;
      }); assert.deepEqual(bad, [], `${name} at ${width}x${height}`);
    } await page.setViewportSize({ width: 1280, height: 720 }); await run(.1);
  };
  const idle = () => page.evaluate(() => { const s = game.sim; while (!s.done) { s.ev.length = 0; s.step(1 / 60, { mx: 0, mz: 0, ax: 0, az: 0 }); } game.tick(1 / 60); });
  const win = () => page.evaluate(async () => { globalThis.process ??= { argv: [] }; const { play, BOTS } = await import('/tools/bots.mjs'); play(1, BOTS.strong, null, game.sim); game.sim.ev.push({ k: 'done' }); game.tick(1 / 60); });
  const toStore = async () => { await focusOn('#toStore'); await page.keyboard.press('Enter'); await run(1.5); assert.equal(await mode(), 'store'); await page.waitForTimeout(400); };
  const buy = async id => { await K('item-' + id).click(); await K('buy').click(); await run(.2); await rest(); };

  // a saved game after one passed level, in the store
  const fresh = async (money = 600, owned = A5) => { await page.goto(`http://localhost:${PORT}/docs/CONTRACT.md`); await page.evaluate(([m, own]) => localStorage.setItem('turtle-party.player', JSON.stringify({ v: 1, money: m, level: 2, rounds: 1, owned: { ...own, broom: 1 }, picks: {}, slots: ['broom', null, null] })), [money, owned]); await load(); await page.click('#shop'); await run(.5); assert.equal(await mode(), 'store'); };
  await test({ errors, context, page, K, text, mode, P, rest, set, redraw, run, said, focusOn, load, shot, flip, fits, idle, win, toStore, buy, fresh });
  assert.deepEqual(errors, []); assert.deepEqual(outside, []);
  } finally { await browser.close(); }
};
const results = await Promise.allSettled([
  // results, big saves, starting levels, two tabs, no 3D
  part(async ({ context, page, K, text, mode, P, rest, set, redraw, run, said, focusOn, load, shot, flip, fits, idle, win, toStore, buy, fresh }) => {
    // first visit: no store on the title. Level 1 is lost.
    await page.setViewportSize({ width: 1280, height: 720 }); await load(); assert.equal(await page.locator('#shop').isVisible(), false); await page.click('#start'); assert.equal(await mode(), 'play');
    await idle(); assert.equal(await mode(), 'end'); assert.equal(await text('#verdict'), 'Failed'); assert.match(await text('#score'), /Save 6 to pass/); await run(.5); await page.waitForTimeout(2600); await fits('failed'); const first = await P(); assert.equal(await text('#have'), '$' + first.money);
    await page.keyboard.press('Escape'); assert.equal(await mode(), 'end'); await focusOn('#toStore'); await page.waitForTimeout(1300);
    // still tapping dash as the level ends must not skip the clipboard; a fresh Space does press the button
    await page.evaluate(() => { dispatchEvent(new KeyboardEvent('keydown', { code: 'Space', key: ' ' })); }); for (let i = 0; i < 3; i++) { await page.waitForTimeout(150); await page.keyboard.press('Space'); assert.equal(await mode(), 'end'); }
    await page.waitForTimeout(1300); await page.keyboard.press('Space'); await run(1.5); assert.equal(await mode(), 'store'); await page.waitForTimeout(400); assert.equal(await text('#next'), 'Try level 1 again'); await page.click('#next'); assert.equal(await mode(), 'play');
    // passed level
    await win(); assert.equal(await text('#verdict'), 'Passed'); assert.equal(await page.locator('#final i').count(), 12); await page.waitForTimeout(3000); await fits('passed'); const paid = await P(); assert.equal(paid.level, 2); assert.equal(paid.money - first.money, +(await text('#tot')).slice(1));
    await toStore(); await focusOn('[data-k=sign-attacks]'); await shot('opened-by-key'); assert.equal(await text('#next'), 'Start level 2'); await fits('attacks-early');
    // nearly everything, long names, big money
    const all = await page.evaluate(async () => { const c = await import('/js/catalog.js'); return Object.fromEntries(c.ITEMS.map(i => [i.id, c.maxLevel(i.id)])); });
    await set({ money: 987654, level: 12, owned: { ...all, mecha: 0, god: 0, jets: 0, demon: 2, faster: 2 }, picks: { demon: ['melee', 'ranged'] }, slots: ['buster', 'spear', 'rocket'] }); await redraw(); await flip('sorcery'); await fits('sorcery-late'); await flip('weapons'); await fits('weapons-late'); await K('hook0').click(); await fits('hook-list-late'); await page.keyboard.press('Escape');
    await buy('mecha'); assert.equal((await P()).owned.mecha, 1); await fits('mecha'); await page.keyboard.press('Escape');
    // empty hooks: you carry the broom
    for (const n of [0, 1, 2]) { await K('hook' + n).click(); await page.click('#kit [data-none]'); } assert.match(await text('#next'), /Start level 12\s+You will carry the broom/); await fits('no-weapon'); await page.click('#next'); assert.equal(await mode(), 'play'); assert.deepEqual(await page.evaluate(() => game.sim.arms.list.map(w => w.id)), ['broom']); await page.evaluate(() => { for (let i = 0; i < 20; i++) game.tick(1 / 30); }); await shot('level');
    await idle(); await toStore(); await K('hook0').click(); await page.click('#kit [data-id=hammer]');
    // store keys stay out of the level
    for (const k of ['Escape', 'KeyP', 'KeyW', 'KeyE', 'KeyR', 'KeyF']) await page.keyboard.press(k); assert.equal(await mode(), 'store'); await page.keyboard.down('KeyW'); await page.focus('#next'); await rest(); await page.keyboard.press('Enter'); assert.equal(await mode(), 'play');
    const g = await page.evaluate(() => ({ keys: game.keys.size, down: game.inp.down, press: game.inp.press, other: ['slot', 'dash', 'jump', 'mecha', 'god'].filter(k => game.inp[k]), arms: game.sim.arms.list.map(w => w.id), focus: document.activeElement.id })); assert.deepEqual(g, { keys: 0, down: false, press: false, other: [], arms: ['hammer'], focus: 'view' }); await page.keyboard.up('KeyW');
    // two tabs: the open store follows what the other tab saved
    await idle(); await toStore(); const other = await context.newPage(), save = o => other.evaluate(o => { const k = 'turtle-party.player'; localStorage.setItem(k, JSON.stringify({ ...JSON.parse(localStorage.getItem(k)), ...o })); }, o); await other.goto(`http://localhost:${PORT}/docs/CONTRACT.md`);
    await save({ money: 4321, rounds: 50 }); await page.waitForFunction(() => document.querySelector('#money').dataset.now === '4321'); await said('Updated from your other tab.'); await other.close();
    // less motion: the board changes without turning
    await page.emulateMedia({ reducedMotion: 'reduce' }); await K('sign-turtles').click(); assert.equal(await K('item-bite').isVisible(), true); await page.emulateMedia({ reducedMotion: 'no-preference' });
    // no 3D: the same boards still sell
    await page.evaluate(() => game.store.flat()); await K('sign-beach').click(); await fits('flat', [[1280, 720]]); await save2(); async function save2() { await set({ money: 5000, owned: { ...A5, broom: 1 }, picks: {}, slots: ['broom', null, null] }); await redraw(); await K('sign-beach').click(); await K('item-snack').click(); assert.ok(await page.locator('#card > img').evaluate(async e => { await e.decode(); return e.naturalWidth > 0; })); await page.waitForTimeout(400); await shot('flat-card'); await K('buy').click(); assert.equal((await P()).owned.snack, 1); }
    await page.evaluate(() => { game.store.results({ pass: 6 }); }); await page.waitForTimeout(600); await shot('flat-result');
  }),
  // buying, hooks, the question
  part(async ({ page, K, mode, P, rest, set, redraw, run, said, focusOn, load, shot, flip, fits, buy, fresh }) => {
    await fresh(); await fits('weapons-early'); const paid = await P();
    // double-click on Buy: one level, one payment, still asks where to hang it
    await K('item-shovel').click(); await K('buy').dblclick(); let p = await P(); assert.equal(p.owned.shovel, 1); assert.equal(p.money, paid.money - 150); assert.deepEqual(p.slots, ['broom', null, null]); await rest(); await run(.5); await page.waitForTimeout(900); await fits('ask-free'); await focusOn('.best');
    await page.keyboard.press('Enter'); await run(1); assert.deepEqual((await P()).slots, ['broom', 'shovel', null]); await said('Shovel is on hook 2.');
    await page.click('#undo'); p = await P(); assert.equal(p.money, paid.money); assert.deepEqual(p.slots, ['broom', null, null]); assert.equal(await page.locator('#undo').isVisible(), false); await rest();
    // reload in the store keeps it all
    await buy('shovel'); await K('hang1').click(); p = await P(); await load(); assert.deepEqual(await P(), p); await page.click('#shop'); await run(.5); assert.equal(await page.locator('#undo').isVisible(), false); assert.equal(await page.locator('#money').getAttribute('data-now'), String(p.money));
    // full hooks: nothing swaps by itself, the player picks what comes out. Keys 1 to 3 too.
    await set({ money: 4000 }); await redraw(); await buy('ball'); await page.keyboard.press('3'); assert.deepEqual((await P()).slots, ['broom', 'shovel', 'ball']); await K('item-airhorn').click(); await K('buy').dblclick(); await rest(); assert.deepEqual((await P()).slots, ['broom', 'shovel', 'ball']); await run(.5); await page.waitForTimeout(900); await fits('ask-full');
    await K('hang1').click(); await run(1); assert.deepEqual((await P()).slots, ['broom', 'airhorn', 'ball']); await said('Air horn is on hook 2. Shovel is out.');
    // change a hook from the list, by drag, and swap two hooks
    await K('hook0').click(); await fits('hook-list'); await page.click('#kit [data-id=shovel]'); await run(1); assert.deepEqual((await P()).slots, ['shovel', 'airhorn', 'ball']); const mid = async l => { const b = await l.boundingBox(); return [b.x + b.width / 2, b.y + b.height / 2]; };
    await page.mouse.move(...await mid(K('hook0'))); await page.mouse.down(); await page.mouse.move(700, 300); await page.mouse.move(...await mid(K('hook2')), { steps: 4 }); await page.mouse.up(); await run(1); assert.deepEqual((await P()).slots, ['ball', 'airhorn', 'shovel']);
    // leaving "Hang it up?" by the board, a sign, another purchase or Start hangs the weapon on a free hook. "Not now", the X and Escape don't.
    const ask = async (slots = ['broom', null, null]) => { await set({ money: 5000, owned: { ...A5, broom: 1, ball: 1, airhorn: 1 }, slots }); await redraw(); await buy('shovel'); assert.equal(await page.locator('.slots').isVisible(), true); }, on2 = ['broom', 'shovel', null], full = ['broom', 'ball', 'airhorn'], now = async want => assert.deepEqual((await P()).slots, want);
    await ask(); await page.mouse.click(700, 640); await now(on2); await said('Shovel is on hook 2.'); await run(1); await shot('left-question'); await rest(); await page.click('#undo'); await now(['broom', null, null]); assert.equal((await P()).money, 5000);
    await ask(); await K('sign-attacks').click(); await now(on2); await said('Shovel is on hook 2.'); await run(1.2); await page.keyboard.press('KeyZ'); await now(['broom', null, null]); await rest();
    await flip('weapons'); await ask(full); await K('sign-turtles').click(); await now(full); await run(1.2); await flip('weapons');
    for (const leave of [() => K('later').click(), () => K('close').click(), () => page.keyboard.press('Escape')]) { await ask(); await leave(); await now(['broom', null, null]); }
    await ask(); await page.click('#next'); assert.equal(await mode(), 'play'); await now(on2); assert.deepEqual(await page.evaluate(() => game.sim.arms.list.map(w => w.id)), ['broom', 'shovel']);
  }),
  // the other boards
  part(async ({ errors, page, K, P, rest, run, focusOn, shot, flip, fits, buy, fresh }) => {
    await fresh(4000);
    // the board turns, both ways, also when another sign is clicked half-way
    await K('sign-attacks').click(); await run(.4); await shot('flip-half'); assert.equal(await page.evaluate(() => game.store.truck.flipping), true); await K('sign-beach').click(); await run(2); assert.equal(await page.evaluate(() => game.store.truck.flipping), false); assert.equal(await K('item-gopro').isVisible(), true); assert.equal(await K('item-dash').isVisible(), false); await fits('beach');
    // the tags pop in after a flip, but the box around them stays put (stepped by hand: drawing is slow here)
    const still = await page.evaluate(() => {
      const g = document.querySelector('#goods'), box = () => { const r = g.getBoundingClientRect(); return [r.x, r.y, r.width, r.height]; }, before = box(), seen = [];
      document.querySelector('[data-k=sign-attacks]').click(); for (let i = 0; i < 90 && game.store.truck.flipping; i++) game.store.frame(1 / 30);
      const moves = g.getAnimations({ subtree: true }); for (const t of [0, 90, 180, 270, 360, 440]) { for (const m of moves) { m.pause(); m.currentTime = t; } seen.push(box()); } for (const m of moves) m.finish();
      return { before, seen, flipping: game.store.truck.flipping, name: getComputedStyle(g).animationName, tag: getComputedStyle(g.querySelector('.item:not([hidden]) .tag')).animationName };
    }); assert.equal(still.flipping, false); for (const b of still.seen) assert.deepEqual(b, still.before); assert.notEqual(still.name, 'pop'); assert.equal(still.tag, 'pop-in'); await flip('beach');
    await page.keyboard.press('ArrowLeft'); await run(1.2); assert.equal(await K('item-bite').isVisible(), true); await fits('turtles'); await flip('sorcery'); await fits('sorcery'); await flip('attacks'); await fits('attacks'); await flip('turtles');
    // auto items never ask. A held Enter buys once.
    await K('item-faster').focus(); await page.keyboard.press('Enter'); await focusOn('[data-k=buy]'); await page.keyboard.down('Enter'); for (let i = 0; i < 3; i++) { await page.waitForTimeout(250); await page.keyboard.down('Enter'); } await page.keyboard.up('Enter'); assert.equal((await P()).owned.faster, 1); assert.equal(await page.locator('[data-hang]').count(), 0); await page.keyboard.press('Escape');
    // locked: names what is missing and goes there, over to another board too. Demon: pick a kind.
    await flip('sorcery'); await K('item-god').click(); await fits('locked'); await page.click('#card [data-go=demon]'); await run(.3); await page.click('#card [data-go=fireball]'); await K('buy').click(); await rest(); await K('later').click(); await K('item-demon').click(); await fits('demon'); assert.equal(await K('buy').getAttribute('aria-disabled'), 'true'); await K('kind-flying').click(); await K('buy').click(); await rest(); assert.deepEqual((await P()).picks, { demon: ['flying'] }); await page.keyboard.press('Escape');
    // the graphics are lost while the board turns: the flat store still has its goods at full size
    await K('sign-weapons').click(); await run(.4); await shot('lost-before'); assert.equal(await page.evaluate(() => game.store.truck.flipping), true); await page.evaluate(() => document.querySelector('#view').getContext('webgl2').getExtension('WEBGL_lose_context').loseContext()); await page.waitForFunction(() => document.body.classList.contains('flat')); await page.waitForTimeout(500); await shot('lost-in-turn');
    const tall = await page.evaluate(() => [...document.querySelectorAll('.item:not([hidden])')].map(b => { const r = b.getBoundingClientRect(); return getComputedStyle(b).visibility === 'visible' && Math.abs(r.height - b.offsetHeight) < 1 && r.top > 60 && r.bottom < 500; })); assert.equal(tall.length, 13); assert.ok(tall.every(Boolean)); errors.splice(0, errors.length, ...errors.filter(e => !/context lost/i.test(e)));
  }),
  // mashing, the AK-47's picture, and where the message shows
  part(async ({ page, K, mode, P, rest, set, redraw, run, said, shot, flip, fresh }) => {
    // Presses are sent from inside the page, so the gaps are what they say even when the machine is slow.
    const tap = (n, gap) => page.evaluate(async ([n, gap]) => { for (let i = 0; i < n; i++) { const e = document.activeElement; if (e.dispatchEvent(new KeyboardEvent('keydown', { code: 'Enter', key: 'Enter', bubbles: true, cancelable: true }))) e.click(); await new Promise(ok => setTimeout(ok, gap)); } }, [n, gap]);
    const at = async l => { const b = await l.boundingBox(); return [b.x + b.width / 2, b.y + b.height / 2]; };
    const mash = ([x, y], n, gap) => page.evaluate(async ([x, y, n, gap]) => { for (let i = 0; i < n; i++) { const e = document.elementFromPoint(x + i % 3, y), o = { clientX: x + i % 3, clientY: y, bubbles: true, cancelable: true, detail: 1 }; e.dispatchEvent(new MouseEvent('mousedown', o)); e.dispatchEvent(new MouseEvent('click', o)); await new Promise(ok => setTimeout(ok, gap)); } }, [x, y, n, gap]);
    await fresh(5000); const start = { money: 5000, owned: { ...A5, broom: 1 }, slots: ['broom', null, null] };
    for (const gap of [100, 200, 400]) { // Enter for 5 seconds
      await set(start); await redraw(); await rest(); await K('item-shovel').focus(); await tap(5000 / gap, gap); const p = await P(); assert.equal(await mode(), 'store'); assert.equal(p.owned.shovel, 1, `Enter every ${gap} ms`); assert.equal(p.money, 4850); await page.keyboard.press('Escape'); await rest();
    }
    await set(start); await redraw(); await rest(); await K('item-shovel').focus(); await tap(3, 700); assert.deepEqual((await P()).slots, ['broom', 'shovel', null]); await tap(2, 700); assert.equal((await P()).owned.shovel, 2); await page.keyboard.press('Escape'); await rest(); // open, buy, hang, open, buy
    await page.focus('#undo'); await tap(15, 200); assert.equal((await P()).owned.shovel, 1); assert.equal(await mode(), 'store'); await page.keyboard.press('Escape'); await rest();
    const full = ['broom', 'ball', 'airhorn'];
    for (const gap of [100, 200, 400]) { // clicks on Buy for 5 seconds, all hooks full
      await set({ money: 5000, owned: { ...A5, broom: 1, ball: 1, airhorn: 1 }, slots: full }); await redraw(); await rest(); await K('item-shovel').click(); await rest(); await mash(await at(K('buy')), 5000 / gap, gap); const p = await P(); assert.deepEqual(p.slots, full, `a click every ${gap} ms`); assert.equal(p.money, 4850); assert.equal(await page.locator('.slots').isVisible(), true); if (gap < 400) { await K('later').click(); await rest(); }
    }
    await K('hang0').click(); assert.deepEqual((await P()).slots, ['shovel', 'ball', 'airhorn']); await page.click('#undo'); assert.deepEqual((await P()).slots, full); await rest(); // another button works at once

    // the real gun at level 2 is drawn as the AK-47: board, hook, list, card, flat store. Undo brings the handgun back.
    const drawn = () => page.evaluate(() => { const p = game.store.truck.pictures; return { board: p.gun, hook: p.hooks[0] }; });
    await flip('weapons'); await set({ money: 5000, owned: { ...A5, broom: 1, paintgun: 1, gun: 1 }, slots: ['gun', null, null] }); await redraw(); assert.deepEqual(await drawn(), { board: 'gun', hook: 'gun' }); assert.match(await K('item-gun').innerText(), /AK-47/);
    await K('item-gun').click(); await K('buy').click(); await run(1); assert.deepEqual(await drawn(), { board: 'ak47', hook: 'ak47' }); await shot('ak47-card'); await rest(); await page.keyboard.press('Escape'); await run(1); await shot('ak47-board'); await K('hook0').click(); assert.match(await page.locator('#kit [data-id=gun] img').evaluate(async e => { await e.decode(); return e.src; }), /ak47\.webp$/); await shot('ak47-list'); await page.keyboard.press('Escape');
    await page.click('#undo'); await run(1); assert.deepEqual(await drawn(), { board: 'gun', hook: 'gun' }); await rest();

    // the message covers no button at any size, card open or closed
    const clear = async name => { for (const [width, height] of [[1024, 640], [1280, 720], [1440, 810], [1920, 1080]]) {
      await page.setViewportSize({ width, height }); await page.waitForTimeout(80); await run(.1); await shot(`${name}-${width}`);
      assert.deepEqual(await page.evaluate(() => { const box = e => e.getBoundingClientRect(), a = box(document.querySelector('#said')), out = []; if (!a.width || a.left < 0 || a.right > innerWidth || a.top < 0 || a.bottom > innerHeight) out.push('off screen'); for (const e of document.querySelectorAll('#store button, #mute')) { const b = box(e); if (b.width && getComputedStyle(e).visibility !== 'hidden' && a.left < b.right && b.left < a.right && a.top < b.bottom && b.top < a.bottom) out.push(e.dataset.k || e.id); } return out; }), [], `${name} at ${width}x${height}`);
    } await page.setViewportSize({ width: 1280, height: 720 }); await run(.1); };
    await set({ money: 5000, owned: { ...A5, broom: 1, fireball: 1, hammer: 1, airhorn: 1 }, picks: {}, slots: ['hammer', 'broom', 'airhorn'] }); await redraw(); await flip('sorcery'); await K('item-demon').click(); await K('kind-flying').click(); await K('buy').click(); await run(1); await said('Bought Demon. Always on.'); await clear('message-card');
    await page.keyboard.press('Escape'); await page.focus('[data-k=hook2]'); await page.evaluate(() => { document.querySelector('#hooks').children[0].click(); document.querySelector('#kit [data-id=airhorn]').click(); }); await run(1); await said('Air horn is on hook 1. Two-handed hammer moved to hook 3.'); await clear('message-board');
    await set({ slots: [null, null, null] }); await redraw(); await flip('sorcery'); await K('item-god').click(); await K('buy').click(); await clear('message-broom');
    // no 3D: the same picture of the AK-47
    await set({ money: 5000, owned: { ...A5, broom: 1, paintgun: 1, gun: 2 }, slots: ['gun', null, null] }); await page.keyboard.press('Escape'); await flip('weapons'); await page.evaluate(() => game.store.flat()); await redraw(); assert.match(await K('item-gun').evaluate(e => e.style.backgroundImage), /ak47\.webp/); assert.match(await K('hook0').locator('img').getAttribute('src'), /ak47/);
    for (const [n, name] of ['turret-paint', 'turret-paint', 'turret', 'turret-laser'].entries()) { await set({ owned: { ...A5, broom: 1, paintgun: 1, gun: 2, faster: 1, heavier: 1, bite: 1, turret: n } }); await redraw(); assert.ok((await K('item-turret').evaluate(e => e.style.backgroundImage)).includes(`/${name}.webp`), `turret level ${n}`); }
    await K('item-gun').click(); assert.match(await page.locator('#card > img').getAttribute('src'), /ak47/); await page.waitForTimeout(400); await shot('ak47-flat');
  }),
  // the attacks open the other boards
  part(async ({ page, K, text, P, rest, set, redraw, run, said, shot, flip, fits, buy, fresh }) => {
    const pressed = () => page.locator('#signs [aria-pressed=true]').getAttribute('data-spot'), shut = () => page.locator('#signs .shut').count(), pips = () => page.locator('#gate .on').count();
    await fresh(5000, {}); assert.equal(await pressed(), 'attacks'); assert.equal(await shut(), 4); assert.equal(await pips(), 0); await fits('gate-new');
    // a closed board can be looked at. Nothing on it can be bought, and it leads back.
    await flip('weapons'); assert.match(await text('#gate'), /Locked until you own all five attacks/); await fits('gate-weapons'); await K('item-hammer').click(); await rest(); await K('buy').evaluate(b => b.click()); await said('Buy all five attacks first.'); assert.equal((await P()).money, 5000); assert.equal(await page.locator('#card [data-go]').count(), 5); await run(.5); await rest(); await fits('gate-card'); await page.click('#card [data-go=combo]'); await run(1.3); assert.equal(await pressed(), 'attacks'); assert.equal(await text('#ct'), 'Combo attack'); await page.keyboard.press('Escape'); await rest();
    await flip('beach'); await K('attacks').click(); await run(1.3); assert.equal(await pressed(), 'attacks'); await rest();
    // in order, then everything opens. Undo closes it, buying again opens it.
    for (const [n, id] of ['combo', 'dash', 'jump', 'dashattack'].entries()) { assert.equal((await K('item-slam').getAttribute('class')).includes('s-lock'), true); await buy(id); assert.equal(await pips(), n + 1); await page.keyboard.press('Escape'); await rest(); }
    await K('item-slam').click(); await run(.5); await rest(); assert.match(await text('#card'), /Opens: .*Weapons/); await K('buy').click(); assert.equal(await shut(), 0); assert.equal(await text('#gate'), 'All the boards are open'); assert.match(await text('#card'), /All the boards are open/); assert.equal(await K('weapons').innerText(), 'See weapons'); await shot('gate-opening');
    // mashing Buy never presses See weapons. The plank waits for the card, then stays 5 seconds.
    const still = async how => { assert.equal(await text('#ct'), 'Jump attack', how); assert.equal(await pressed(), 'attacks', how); assert.equal(await page.locator('#gate').isVisible(), true, how); };
    await page.keyboard.press('Escape'); await rest(); await page.click('#undo'); await rest();
    for (const gap of [100, 200, 400]) { await K('item-slam').click(); await rest(); await K('buy').focus(); for (let i = 0; i < 2400 / gap; i++) { await page.keyboard.press('Enter'); await page.waitForTimeout(gap); } await still(`Enter every ${gap} ms`); await rest(); await page.keyboard.press('Escape'); await rest(); await page.click('#undo'); await rest(); }
    await K('item-slam').click(); await run(.5); await rest(); const B = await K('buy').boundingBox(); for (let i = 0; i < 20; i++) { await page.mouse.click(B.x + B.width / 2 + i % 3, B.y + B.height / 2); await page.waitForTimeout(250); } await still('clicks'); await page.waitForTimeout(1500); await still('left open'); await run(.5); await fits('gate-bought');
    await K('weapons').click(); await run(1.3); assert.equal(await pressed(), 'weapons'); assert.equal(await page.locator('#card').isVisible(), false); assert.equal(await page.locator('#gate').isVisible(), true); await shot('gate-seen'); await page.waitForTimeout(5100); assert.equal(await page.locator('#gate').isVisible(), false); await flip('attacks');
    await K('item-slam').click(); assert.equal(await K('weapons').count(), 0); await page.keyboard.press('Escape'); await rest();
    await page.click('#undo'); assert.equal(await shut(), 4); assert.equal(await pips(), 4); await rest(); await buy('slam'); assert.equal(await shut(), 0); await page.keyboard.press('Escape'); await page.waitForTimeout(5200); assert.equal(await page.locator('#gate').isVisible(), false); await flip('weapons'); await buy('shovel'); assert.equal((await P()).owned.shovel, 1); await page.keyboard.press('Escape');
    // an old save: owned weapons on a closed board stay in colour and can be hung up, but not levelled
    await set({ money: 5000, owned: { broom: 1, shovel: 1, dash: 1, combo: 1 }, slots: ['broom', null, null] }); await redraw(); assert.equal(await pressed(), 'attacks'); await flip('weapons'); assert.match(await K('item-shovel').getAttribute('class'), /s-done/); await fits('gate-old'); await K('item-shovel').click(); await rest(); await K('buy').evaluate(b => b.click()); assert.equal((await P()).owned.shovel, 1); await rest(); await K('hang1').click(); assert.deepEqual((await P()).slots, ['broom', 'shovel', null]); await page.keyboard.press('Escape'); await rest();
    // on a hook there is no room for the level dots: every tag fits beside its neighbours
    await set({ owned: { broom: 1, shovel: 2, airhorn: 2, gun: 1 }, slots: ['shovel', 'airhorn', 'gun'] }); await redraw(); await flip('weapons');
    for (const [n, id] of ['shovel', 'airhorn', 'gun'].entries()) { assert.equal(await K('item-' + id).locator('.ln').innerText(), `On hook ${n + 1}`); assert.equal(await K('item-' + id).locator('.dots').count(), 0); } await page.mouse.move(2, 2); await fits('gate-old-hooks'); await set({ slots: ['broom', null, null] });
    // its tags describe the level you own, show the levels, and say what the next one waits for in a colour you can read. Nothing is said at the top level.
    await set({ owned: { broom: 1, gun: 1, airhorn: 3, sprint: 1, dash: 1 } }); await redraw(); const { textFor } = await import('../../js/catalog.js');
    for (const [id, level, dots, why] of [['gun', 1, 2, 'Next level: buy all five attacks first.'], ['airhorn', 3, 0, ''], ['sprint', 1, null, null]]) {
      const c = id === 'sprint' ? 'turtles' : 'weapons'; if (await pressed() !== c) await flip(c); const b = K('item-' + id), tag = await b.locator('.tag').textContent(), says = await b.getAttribute('aria-label'); assert.ok(tag.includes(textFor(id, level)), tag); assert.ok(says.includes(textFor(id, level)), says); if (level < 3) for (const s of [tag, says]) assert.ok(textFor(id, level + 1) === textFor(id, level) || !s.includes(textFor(id, level + 1)), s);
      if (dots !== null) { assert.equal(await b.locator('.dots i').count(), dots); assert.equal((await b.locator('em').allTextContents()).join(''), why); assert.equal(says.includes('attacks first'), !!why); }
      if (why) { const ratio = await b.locator('em').evaluate(e => { const L = s => { const v = s.match(/[\d.]+/g).slice(0, 3).map(n => (n /= 255) <= .03928 ? n / 12.92 : ((n + .055) / 1.055) ** 2.4); return .2126 * v[0] + .7152 * v[1] + .0722 * v[2] + .05; }, a = L(getComputedStyle(e).color), z = L(getComputedStyle(e.closest('.tag')).backgroundColor); return Math.max(a, z) / Math.min(a, z); }); assert.ok(ratio > 4.5, 'contrast ' + ratio); }
      await b.hover(); await run(.4); await shot('gate-hover-' + id);
    }
    // another tab takes the purchase back while "Sold" is still showing
    await fresh(5000, {}); await K('item-combo').click(); await run(.3); await page.evaluate(() => { const old = localStorage.getItem('turtle-party.player'); document.querySelector('#card [data-k=buy]').click(); window.wasSold = !!document.querySelector('.sold'); localStorage.setItem('turtle-party.player', old); dispatchEvent(new StorageEvent('storage')); });
    assert.equal(await page.evaluate(() => window.wasSold), true); assert.match(await K('buy').innerText(), /^Buy for/); assert.equal(await page.locator('.sold').count(), 0);
    // Store clicked before the scene is ready: the plank waits with the rest of the board
    let go; const held = new Promise(ok => { go = ok; }); await page.route('**/pictures/*.webp', async r => { await held; await r.continue(); }); await page.reload(); await page.click('#shop'); await page.waitForFunction(() => document.body.dataset.mode === 'store' && !document.querySelector('#gate').hidden);
    assert.equal(await page.evaluate(() => document.body.classList.contains('waiting')), true); assert.equal(await page.locator('#gate').isVisible(), false); await shot('gate-waiting'); go(); await page.waitForFunction(() => window.game?.store.ready, null, { timeout: 90000 }); assert.equal(await page.locator('#gate').isVisible(), true);
  }),
]); server.close(); const bad = results.filter(r => r.status === 'rejected'); for (const r of bad) console.error(r.reason); if (bad.length) process.exitCode = 1; else console.log('ok');
