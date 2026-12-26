// The result and the store: buttons, tags, keys. All state is in js/flow.js, the scene is js/truck.js, CSS is css/store.css.
import { ATTACKS, ITEM, BRANCHES, isWeapon } from './catalog.js';
import { createLens, createTruck, picture, ORDER, BOARDS, ARROWS } from './truck.js';
import { sound } from './sound.js';
const $ = id => document.getElementById(id), money = n => '$' + n.toLocaleString('en-US'), clock = s => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`, list = a => a.length < 2 ? a.join('') : a.slice(0, -1).join(', ') + ' and ' + a.at(-1), img = id => `<img src="pictures/${id}.webp" alt="" draggable="false">`, play = k => sound.play({ k });
const LOCK = '<svg viewBox="0 0 14 16" aria-hidden="true"><path d="M2 7V5a5 5 0 0 1 10 0v2h1v9H1V7zm2.2 0h5.6V5a2.800 2.800 0 0 0-5.600 0z"/></svg>', TICK = '<svg viewBox="0 0 16 13" aria-hidden="true"><path d="M2 7l4 4 8-9"/></svg>', X = '<svg viewBox="0 0 14 14" aria-hidden="true"><path d="M2 2l10 10M12 2L2 12"/></svg>';
const TURTLE = '<svg viewBox="0 0 40 40"><path fill="#6f9f7d" d="M5 27q-6 6-2 7 5 0 9-6zM35 27q6 6 2 7-5 0-9-6zM9 11Q3 5 1 9q0 5 6 7zM31 11q6-6 8-2 0 5-6 7z"/><circle cx="20" cy="20" r="15" fill="#86b993"/><circle cx="13.600" cy="18.500" r="3" fill="#26352f"/><circle cx="26.400" cy="18.500" r="3" fill="#26352f"/><circle cx="14.700" cy="17.400" r="1" fill="#fff"/><circle cx="27.500" cy="17.400" r="1" fill="#fff"/><path d="M15.600 24.600q4.400 4 8.800 0" fill="none" stroke="#26352f" stroke-width="1.900" stroke-linecap="round"/><circle cx="9.800" cy="23.600" r="1.900" fill="#e89b84"/><circle cx="30.200" cy="23.600" r="1.900" fill="#e89b84"/></svg>', GONE = '<svg viewBox="0 0 40 40"><circle cx="20" cy="20" r="14" fill="none" stroke="#b5a98c" stroke-width="2.400" stroke-dasharray="4.400 4.400"/></svg>';
const NAME = Object.fromEntries(BRANCHES.map(b => [b.id, b.name])), HOME = Object.fromEntries(ORDER.flatMap(c => Object.keys(BOARDS[c].items).map(id => [id, c])));

export function createStore(flow, { mode, begin }) {
  const end = $('end'), shop = $('store'), lens = createLens(), calm = () => matchMedia('(prefers-reduced-motion:reduce)').matches, now = () => document.body.dataset.mode;
  let truck = null, dead = false, view = null, spot = 'weapons', open = null, kit = null, kind = null, hover = null, sold = false, keys = false, leaving = false, timers = [], readyT, soldT, saidT, gateT, news = false;
  end.innerHTML = '<div id="wood" aria-hidden="true"></div><section id="paper"></section><button id="toStore" class="big" disabled>Go to the store</button>';
  shop.innerHTML = '<div id="flat" aria-hidden="true"></div><nav id="signs" aria-label="Boards"></nav><p id="gate" hidden></p><div id="goods" role="group"></div><div id="hooks" role="group" aria-label="Your three weapons"></div><section id="card" role="dialog" aria-labelledby="ct" hidden></section><section id="kit" role="dialog" aria-label="Pick a weapon" hidden></section><div id="foot"><button id="undo" class="wood" hidden></button><button id="next" class="big"></button><p id="said" role="status"></p></div><div id="purse"><span>Money</span><b id="money"></b></div>';
  const card = $('card'), hooks = $('hooks'), goodsBox = $('goods'), focus = e => e?.focus({ preventScroll: true, focusVisible: keys }), short = id => ITEM[id].name;
  const say = t => { $('said').textContent = t; $('said').classList.add('on'); clearTimeout(saidT); saidT = setTimeout(() => $('said').classList.remove('on'), 3200); };
  const pictureOf = id => { const p = id === 'demon' && flow.player.picks.demon; return p?.length ? 'demon-' + p.at(-1) : id === 'gun' && flow.player.owned.gun > 1 ? 'ak47' : id === 'turret' ? ['turret-paint', 'turret-paint', 'turret', 'turret-laser'][flow.player.owned.turret || 0] : id; }, afford = i => i.state === 'buy' || i.state === 'option', barred = i => i.state === 'locked' || i.state === 'closed', home = () => flow.gate.open ? 'weapons' : 'attacks';

  // ---- result ----
  const count = (e, from, to, wait, ms = 520) => { const t0 = performance.now() + wait, f = () => { const t = Math.min(1, Math.max(0, (performance.now() - t0) / ms)); e.textContent = money(Math.round(from + (to - from) * (1 - (1 - t) ** 2))); if (t >= 1) clearInterval(k); }, k = setInterval(f, 30); timers.push(k); f(); };
  function finishPaper() { timers.splice(0).forEach(t => { clearInterval(t); clearTimeout(t); }); $('paper').classList.add('done'); const R = flow.result; if (!$('tot')) return; $('tot').textContent = money(R.pay.total); $('have').textContent = money(flow.player.money); }
  function results({ pass } = {}) {
    const R = flow.result, have = flow.player.money, gap = Math.min(110, 1300 / R.turtles), after = 300 + R.saved * gap + 250;
    leaving = false; $('paper').className = R.pay.lines.length > 4 ? 'long' : ''; $('paper').innerHTML = `<header><h2>Level ${R.level}</h2><p id="verdict" class="${R.passed ? 'good' : 'bad'}">${R.passed ? 'Passed' : 'Failed'}</p></header>
      <p id="score"><b>${R.saved} of ${R.turtles}</b> turtles reached the sea${R.passed || !pass ? '' : `. <span>Save ${pass} to pass</span>`}</p><ul id="final" role="img" aria-label="${R.saved} saved, ${R.turtles - R.saved} lost">${Array.from({ length: R.turtles }, (_, i) => `<li>${GONE}${i < R.saved ? `<i style="--d:${300 + i * gap}ms;--t:${(i * 37 % 15) - 7}deg">${TURTLE}</i>` : ''}</li>`).join('')}</ul>
      <dl id="facts"><div><dt>Time</dt><dd>${clock(R.time)}</dd></div><div><dt>Hits</dt><dd>${R.hits}</dd></div><div><dt>Thieves beaten</dt><dd>${R.defeated}</dd></div></dl>
      <table>${R.pay.lines.map(l => `<tr><td>${l.label}<small>${l.note}</small></td><td>${money(l.amount)}</td></tr>`).join('')}<tr class="sum"><td>Earned</td><td id="tot">${money(R.pay.total)}</td></tr></table><p id="hand"><span>Money in hand</span><b id="have">${money(have)}</b></p>`;
    timers.splice(0).forEach(t => { clearInterval(t); clearTimeout(t); });
    if (calm()) finishPaper(); else { for (let i = 0; i < R.saved; i++) timers.push(setTimeout(play, 300 + i * gap, 'stamp')); count($('tot'), 0, R.pay.total, after); count($('have'), have - R.pay.total, have, after + 350); }
    const b = $('toStore'); b.hidden = false; b.disabled = true; mode('end'); shut(true); spot = home(); end.classList.remove('cover'); void end.offsetWidth; end.classList.add('cover');
    if (truck) { truck.put(spot); truck.snap(); look(); truck.snap(); truck.clip(true); truck.cheer(R.passed && !calm() ? 1.6 : 0, R.passed); truck.wake(); frame(0); } layout();
    clearTimeout(readyT); readyT = setTimeout(ready, 600); // so a last swat doesn't press it
  }
  const ready = () => { const b = $('toStore'); b.disabled = false; if (now() === 'end') focus(b); };
  function toStore() { if (leaving || now() !== 'end') return; leaving = true; finishPaper(); $('toStore').hidden = true; play('swish'); if (truck) truck.clip(false, openStore); else openStore(); }

  // ---- the store opens ----
  function openStore() { leaving = false; calmUntil = performance.now() + 350; calmSpot(); const back = now() === 'title'; mode('store'); shut(true); gateOff(); spot = home(); if (truck) { truck.unclip(); if (back || truck.cat !== spot || truck.flipping) truck.put(spot); } sound.start(); draw(true); if (truck && back) truck.snap(); truck?.wake(); frame(0); pop(); layout(); $('said').classList.remove('on'); if (!flow.saved) say("This browser won't keep your progress."); focus(activeSign()); }

  // ---- the board: a button lies over every picture, its tag hangs below ----
  const goods = {}; let dragged = false;
  for (const c of ORDER) for (const id in BOARDS[c].items) {
    const b = goods[id] = document.createElement('button'); b.dataset.id = id; b.dataset.k = 'item-' + id; b.style.setProperty('--r', (id.length * 7 % 5 - 2) * .6 + 'deg'); goodsBox.append(b);
    b.onclick = () => { if (!dragged) show(id); }; b.onpointerenter = () => point(id); b.onpointerleave = () => { if (hover === id) point(null); }; b.onfocus = () => { if (b.matches(':focus-visible')) point(id); }; b.onblur = () => { if (hover === id) point(null); }; b.onpointerdown = e => { if (isWeapon(id) && flow.item(id).level) grab(e, id); };
  }
  function point(id) { hover = id; truck?.hover(truck.flipping ? null : id); }
  const where = i => i.weapon ? i.slot >= 0 ? `On hook ${i.slot + 1}` : 'Yours' : 'Yours', use = i => i.key === 'Click' ? `${i.text}.` : i.key ? `Press ${i.key} in a level.` : !i.weapon ? 'Always on.' : '';
  function drawGoods() {
    for (const id in goods) {
      const i = flow.item(id), b = goods[id], done = i.state === 'complete' || i.state === 'closed' && i.level > 0, locked = barred(i) && !done, poor = i.state === 'short', big = HOME[id] !== 'weapons', closed = i.state === 'closed', more = done && !!i.nextText, text = done ? i.text || i.nextText : i.nextText || i.text;
      const dots = i.max > 1 ? `<span class="dots">${Array.from({ length: i.max }, (_, k) => `<i${k < i.level ? ' class="on"' : ''}></i>`).join('')}</span>` : '';
      const line = done ? `<span class="ln yours">${TICK}${where(i)}${more && !(i.slot >= 0) ? dots : ''}</span>` : `<span class="ln">${locked ? LOCK : ''}${i.level ? `<span class="lvl">${id === 'gun' ? i.nextText : `Level ${i.level + 1}`}</span>` : ''}<span class="cost">${money(i.price)}</span>${i.level ? '' : dots}</span>`, why = more ? 'Next level: buy all five attacks first.' : done ? '' : closed ? 'Buy all five attacks first.' : locked ? `Needs ${list(i.needs.map(n => n.name))}.` : poor ? `${money(i.short)} short.` : i.level && !done ? `${where(i)}.` : '';
      b.className = `item s-${done ? 'done' : locked ? 'lock' : i.level ? 'up' : poor ? 'poor' : 'buy'}${poor ? ' poor' : ''} b-${HOME[id]}${big ? ' wide' : ''}`; b.hidden = HOME[id] !== spot;
      b.innerHTML = `<span class="tag"><b>${i.name}</b>${big ? `<span class="txt">${text}</span>` : ''}${line}<span class="more">${big ? '' : text}${!big && why ? '<br>' : ''}${why ? `<em>${why}</em>` : ''}</span></span>`;
      b.setAttribute('aria-label', `${i.name}. ${text}. ${i.max > 1 ? `Level ${i.level} of ${i.max}. ` : ''}${done ? `${where(i)}.${why && ' ' + why}` : `${i.level ? 'Next level ' : ''}${money(i.price)}. ${locked ? 'Locked. ' : ''}${why}`}`);
    }
    goodsBox.setAttribute('aria-label', NAME[spot]);
  }
  function drawSigns() {
    $('signs').innerHTML = flow.branches().sort((a, b) => ORDER.indexOf(a.id) - ORDER.indexOf(b.id)).map(b => { const n = b.items.filter(afford).length; return `<button data-k="sign-${b.id}" data-spot="${b.id}" aria-pressed="${b.id === spot}" aria-label="${b.name}, ${b.open ? `${n} you can buy now` : 'locked until you own all five attacks'}">${b.name}<i class="${!b.open ? 'shut' : n ? '' : 'none'}">${b.open ? n : LOCK}</i></button>`; }).join('');
    for (const b of $('signs').children) b.onclick = () => flipTo(b.dataset.spot);
  }
  // The plank under the board: how many attacks are left before the other boards open.
  function drawGate() {
    const g = $('gate'), G = flow.gate, away = spot !== 'attacks'; if (G.open) { if (!gateT && !news) g.hidden = true; return; } gateOff(); g.hidden = false; g.className = '';
    g.innerHTML = `${LOCK}<span>${away ? 'Locked until you own all five attacks' : 'Buy all five attacks to open the other boards'}</span><span class="pips" role="img" aria-label="${G.have} of ${G.attacks.length}">${G.attacks.map(on => `<i${on ? ' class="on"' : ''}></i>`).join('')}</span>${away ? '<button data-k="attacks">See attacks</button>' : ''}`;
    const b = g.querySelector('button'); if (b) b.onclick = () => { flipTo('attacks'); focus(activeSign()); };
  }
  const gateOff = () => { clearTimeout(gateT); gateT = 0; news = false; $('gate').hidden = true; document.body.classList.remove('opened'); };
  // The fifth attack: the locks drop off the signs one after another. The bought card says it too, so the plank stays until that card closes and 5 seconds more.
  function openAll() {
    const g = $('gate'); g.hidden = false; g.className = 'done'; g.innerHTML = `${TICK}<span>All the boards are open</span>`; document.body.classList.add('opened'); play('unlock'); truck?.cheer(2.2, true); clearTimeout(gateT); gateT = 0; news = true;
    [...$('signs').children].forEach((b, i) => { b.style.setProperty('--i', i); if (b.dataset.spot !== 'attacks') b.insertAdjacentHTML('beforeend', `<b class="fall" aria-hidden="true">${LOCK}</b>`); });
  }
  const newsRead = () => { if (!news) return; news = false; $('gate').classList.add('bye'); gateT = setTimeout(() => { gateOff(); layout(); }, 5000); };
  function drawHooks() {
    const ask = open && flow.question?.id === open; hooks.classList.toggle('hot', !!ask || !!drag?.on);
    hooks.innerHTML = flow.slots.map(s => `<button data-k="hook${s.slot}" data-slot="${s.slot}" aria-label="${ask ? `Hang ${short(open)} on hook ${s.slot + 1}, ${s.id ? 'takes out ' + s.name : 'empty'}` : `Hook ${s.slot + 1}: ${s.name || 'empty'}. Change it`}">${dead && s.id ? img(pictureOf(s.id)) : ''}<span class="n">${s.slot + 1}</span><span class="w${s.id ? '' : ' none'}">${ask && s.id ? '<em>Takes out</em>' : ''}${s.name || 'Empty'}</span></button>`).join('');
    for (const b of hooks.children) { const s = +b.dataset.slot, id = flow.slots[s].id; b.onclick = () => { if (dragged) return; if (ask) hang(open, s); else pick(s); }; b.onpointerdown = e => { if (id && !ask) grab(e, id); }; } truck?.glow(!!ask || !!drag?.on); layout();
  }
  let shownMoney = 0, cashT; function drawCash(jump) { const b = $('money'), from = jump || calm() ? flow.player.money : shownMoney, to = flow.player.money, t0 = performance.now(), box = $('purse'); clearInterval(cashT); box.setAttribute('aria-label', 'Money ' + money(to)); b.dataset.now = to; const f = () => { const t = Math.min(1, (performance.now() - t0) / 420); shownMoney = Math.round(from + (to - from) * t); b.textContent = money(shownMoney); if (t >= 1) clearInterval(cashT); }; f(); if (from !== to) { box.classList.remove('bump'); void box.offsetWidth; box.classList.add('bump'); cashT = setInterval(f, 30); } }
  function drawFoot() { const L = flow.lastBuy, u = $('undo'), N = flow.player.level; u.hidden = !L; if (L) { u.innerHTML = `Undo ${L.name}<kbd>Z</kbd>`; u.setAttribute('aria-label', `Undo ${L.name}, get ${money(L.price)} back`); } $('next').innerHTML = (flow.retry ? `Try level ${N} again` : `Start level ${N}`) + (flow.bare ? '<small>You will carry the broom</small>' : ''); }
  function look() { truck?.show(id => { const i = flow.item(id); return { lock: barred(i) && !i.level ? 1 : 0, mine: i.level ? 1 : 0 }; }, pictureOf, id => flow.item(id).level > 0, flow.player.slots); if (dead) drawFlat(); }
  function draw(jump) { const had = document.activeElement?.closest?.('#store [data-k]')?.dataset.k; drawGoods(); drawSigns(); drawGate(); drawHooks(); drawCash(jump); drawFoot(); look(); drawCard(); drawKit(); layout(); if (had && !shop.contains(document.activeElement)) focus(shop.querySelector(`[data-k="${had}"]:not([hidden])`)); }

  // ---- the big tag ----
  const link = id => `<button class="link" data-go="${id}">${img(pictureOf(id))}${short(id)}</button>`;
  function drawCard() {
    card.hidden = !open; goodsBox.classList.toggle('away', !!open); goodsBox.inert = !!open || kit !== null; if (!open) return;
    const i = flow.item(open), it = ITEM[open], Q = flow.question?.id === open ? flow.question : null, opens = flow.branches().flatMap(b => b.items).filter(o => ITEM[o.id].needs.includes(open)); let h = `<button class="x" data-k="close" aria-label="Close">${X}</button><h2 id="ct">${i.name}</h2>`;
    if (Q) h += `<p class="blurb">It is yours. ${Q.free >= 0 ? 'Hang it up?' : 'Your hooks are full. Which one comes out?'}</p><div class="slots">${flow.slots.map(s => `<button data-k="hang${s.slot}" data-hang="${s.slot}" class="${s.slot === Q.free ? 'best' : ''}"><span class="n">${s.slot + 1}</span>${s.id ? img(pictureOf(s.id)) : '<span class="hole"></span>'}<span>${s.id ? `<em>Take out</em> ${s.name}` : s.slot === Q.free ? 'Hang it here' : 'Empty'}</span></button>`).join('')}</div><button class="plain" data-k="later">Not now</button>`;
    else {
      h += `<p class="blurb">${i.max > 1 && it.text.length > 1 ? i.text || i.nextText : it.text[0]}</p>`;
      if (i.max > 1) h += `<ol class="lv" aria-label="Level ${i.level} of ${i.max}">${it.price.map((p, k) => `<li class="${k < i.level ? 'got' : k === i.level ? 'nxt' : ''}">Level ${k + 1}<small>${k < i.level ? 'Yours' : money(p)}</small></li>`).join('')}</ol>`;
      if (i.level && i.nextText && i.nextText !== i.text) h += `<p class="kind"><b>Level ${i.level + 1}:</b> ${i.nextText}</p>`; if (i.picks.length) h += `<p class="kind ok">You have: ${list(i.picks)}</p>`;
      if (i.options && i.state !== 'complete' && !barred(i)) h += `<div class="demons" role="group" aria-label="Pick a kind">${i.options.map(o => `<button data-k="kind-${o.id}" data-kind="${o.id}" aria-pressed="${kind === o.id}">${img('demon-' + o.id)}${o.name}</button>`).join('')}</div>`;
      if (i.weapon && i.level) h += `<div class="row3"><span>${i.slot >= 0 ? `On hook ${i.slot + 1}. Move to` : 'Hang on hook'}</span>${flow.slots.filter(s => s.slot !== i.slot).map(s => `<button data-k="hang${s.slot}" data-hang="${s.slot}" aria-label="Hook ${s.slot + 1}, ${s.name || 'empty'}" title="${s.name || 'Empty'}">${s.slot + 1}</button>`).join('')}</div>`;
      else h += `<p class="kind${i.level ? ' ok' : ''}">${i.weapon ? 'Takes one of your three hooks.' : i.key === 'Click' ? i.level ? 'Ready in every level.' : 'Ready as soon as you buy it.' : i.key ? `Press <kbd>${i.key}</kbd> in a level.` : i.level ? 'Always on. Nothing to hang up.' : 'Always on once you buy it.'}</p>`;
      if (opens.length && !barred(i)) h += `<div class="next"><span>Leads to</span><div>${opens.map(o => link(o.id)).join('')}</div></div>`;
      if (open === ATTACKS.at(-1) && !flow.gate.open) h += `<p class="kind"><b>Opens:</b> ${list(flow.branches().filter(b => !b.open).map(b => b.name))}</p>`;
      if (barred(i)) h += `<div class="need"><span>${i.state === 'closed' ? 'Buy all five attacks first. Still to buy:' : `Buy ${i.needs.length > 1 ? 'these' : 'this'} first`}</span><div>${i.needs.map(n => link(n.id)).join('')}</div></div><button class="big" data-k="buy" aria-disabled="true">Costs ${money(i.price)}</button>`;
      else if (news) h += '<p class="kind ok">All the boards are open.</p><div class="act"><button class="big" data-k="weapons">See weapons</button></div><button class="plain" data-k="later">Back to the board</button>';
      else if (i.state === 'complete') h += '<button class="plain" data-k="later">Back to the board</button>';
      else h += `<div class="act"><button class="big" data-k="buy" aria-disabled="${i.state === 'short' || i.state === 'option' && !kind}">${i.state === 'short' ? `Costs ${money(i.price)}` : i.state === 'option' && !kind ? `Pick a kind, ${money(i.price)}` : `${i.level && !i.options ? `Buy level ${i.level + 1}` : 'Buy'} for ${money(i.price)}`}</button>${i.state === 'short' ? `<p>${money(i.short)} short</p>` : ''}</div>`;
    }
    const had = card.contains(document.activeElement) && (document.activeElement.dataset.k || document.activeElement.dataset.go); card.innerHTML = `${dead ? img(kind ? 'demon-' + kind : pictureOf(open)) : ''}<div class="p">${h}</div>${sold ? '<div class="sold" aria-hidden="true">Sold</div>' : ''}`; if (had) focus(card.querySelector(`[data-k="${had}"]`) || card.querySelector('.x'));
    const on = (s, f) => card.querySelectorAll(s).forEach(b => { b.onclick = () => f(b); }); on('.x,[data-k=later]', () => shutKey()); on('[data-go]', b => jump(b.dataset.go)); on('[data-hang]', b => hang(open, +b.dataset.hang)); on('[data-k=buy]', purchase); on('[data-k=weapons]', () => { flipTo('weapons'); focus(activeSign()); });
    on('[data-kind]', b => { kind = b.dataset.kind; look(); truck?.show(id => { const i = flow.item(id); return { lock: barred(i) && !i.level ? 1 : 0, mine: i.level ? 1 : 0 }; }, id => id === 'demon' ? 'demon-' + kind : pictureOf(id), id => flow.item(id).level > 0, flow.player.slots); drawCard(); });
  }
  const focusCard = () => focus(['.best', '[data-hang]', '[data-k=weapons]', '[data-k=buy]:not([aria-disabled=true])', '[data-kind]', '[data-go]', '[data-k=later]', '.x'].map(s => s === '[data-hang]' && flow.question?.id !== open ? null : card.querySelector(s)).find(Boolean));
  function show(id) { if (truck?.flipping) return; if (flow.question?.id !== id && settle()) draw(); newsRead(); kit = null; sold = false; kind = null; open = id; flow.select(id); truck?.open(id); play('open'); drawHooks(); drawCard(); drawKit(); layout(); focusCard(); }
  // Going on to something else while "Hang it up?" is showing: js/flow.js hangs the weapon if a hook is free.
  function settle() {
    const Q = flow.question; if (!Q) return false; const from = truck?.spot(Q.id), size = truck?.size(Q.id), r = flow.leave(); if (!r) return false;
    play('hang'); truck?.fly(pictureOf(r.id), from, size, r.slot); say(`${short(r.id)} is on hook ${r.slot + 1}.`); return true;
  }
  function shut(quietly) { if (open && !quietly) play('close'); const hung = settle(), redo = !!kind || hung; open = kit = kind = null; sold = false; newsRead(); point(null); truck?.open(null); if (!quietly) { if (redo) look(); drawHooks(); if (hung) drawFoot(), drawGoods(); } drawCard(); drawKit(); }
  function shutKey(leave) { const id = open; if (!leave) flow.skip(); shut(); if (id) focus(goods[id]); }
  function jump(id) { if (HOME[id] === spot) show(id); else flipTo(HOME[id], () => show(id)); }

  // ---- buying ----
  // A double click or a held key must not spend twice, swap a weapon out or skip a screen.
  // rest() blocks every press for 600 ms. calmSpot() blocks only more presses of the same spot or of Enter. Each one that is blocked starts the 600 ms again, so mashing does nothing until it stops.
  let quiet = 0, mash = 0, pressed = null, calmUntil = 0; const on = () => now() === 'store' || now() === 'end';
  const blocked = at => { const T = performance.now(), same = at === pressed || !!at.map && !!pressed?.map && Math.hypot(at[0] - pressed[0], at[1] - pressed[1]) < 40; pressed = at; if (T >= (same ? mash : quiet)) { mash = 0; return false; } if (same) mash = T + 600; return true; };
  for (const t of ['click', 'mousedown']) addEventListener(t, e => { if (!on() || e.target.closest?.('#mute')) return; const stop = blocked(t === 'click' && !e.detail ? 'key' : [e.clientX, e.clientY]) && e.target.closest?.('#store'); if (!stop && performance.now() >= calmUntil) return; e.preventDefault(); e.stopImmediatePropagation(); }, true);
  const calmSpot = () => { mash = performance.now() + 600; }, rest = () => { calmSpot(); quiet = mash; };
  function refuse(t) { play('no'); say(t); const c = $('purse'); c.classList.remove('no'); void c.offsetWidth; c.classList.add('no'); }
  function purchase() {
    const id = open, i = flow.item(id); if (i.state === 'option' && !kind) return refuse('Pick a kind first.'); if (i.state === 'short') return refuse(`${money(i.short)} short.`); if (i.state === 'closed') return refuse('Buy all five attacks first.'); if (i.state === 'locked') return refuse(`Buy ${list(i.needs.map(n => n.name))} first.`);
    const was = flow.gate.open, r = flow.buy(id, kind || undefined); if (!r.ok) { draw(); return; } kind = null; sold = true; play('buy'); if (truck) { truck.cheer(.9); truck.burst(truck.spot(id)); } draw(); if (!was && flow.gate.open) { openAll(); drawCard(); } focusCard(); clearTimeout(soldT); soldT = setTimeout(() => { sold = false; card.querySelector('.sold')?.remove(); }, 1300); rest();
    say(`Bought ${i.name}${r.level > 1 ? `, level ${r.level}` : ''}. ${use(flow.item(id))}`.trim());
  }
  function undo() { const L = flow.lastBuy; if (!L || !flow.undo()) return; shut(true); draw(); play('undo'); say(`${L.name} went back. ${money(L.price)} returned.`); rest(); focus(HOME[L.id] === spot ? goods[L.id] : $('next')); }

  // ---- hooks ----
  function hang(id, slot, from, size) {
    const was = flow.slots[slot].id, src = flow.item(id).slot; if (was === id) return say(`${short(id)} is already on hook ${slot + 1}.`); const asked = flow.question?.id === id && open === id, seen = truck && truck.home(id) === spot, start = truck && (from || (src >= 0 ? truck.hookAt(src) : seen ? truck.spot(id) : truck.hookAt(slot).add({ x: -1.2, y: .3, z: 0 }))), big = size || (src >= 0 ? .74 : truck && seen ? truck.size(id) : .6), back = truck?.hookAt(slot);
    const r = flow.equip(id, slot); if (!r.ok) return; calmSpot(); play('hang'); kit = null; if (asked) shut(true); draw(); if (truck) { truck.fly(pictureOf(id), start, big, slot); if (r.moved) truck.fly(pictureOf(r.moved), back, .74, src); }
    say(`${short(id)} is on hook ${slot + 1}.${r.out ? ` ${short(r.out)} is out.` : r.moved ? ` ${short(r.moved)} moved to hook ${src + 1}.` : ''}`); if (open) focusCard(); else focus(asked ? goods[id] : hooks.children[slot]);
  }
  function pick(slot) { if (open) shut(true); kit = kit === slot ? null : slot; if (kit !== null) play('open'); drawKit(); drawCard(); drawHooks(); layout(); if (kit !== null) focus($('kit').querySelector('.cur') || $('kit').querySelector('.g button')); }
  function drawKit() {
    const k = $('kit'); k.hidden = kit === null; goodsBox.inert = !!open || kit !== null; if (kit === null) return; const cur = flow.slots[kit].id;
    k.innerHTML = `<button class="x" aria-label="Close">${X}</button><h2>What goes on hook ${kit + 1}?</h2><div class="g">${flow.weapons().map(i => `<button data-id="${i.id}" class="${i.slot === kit ? 'cur' : ''}">${img(pictureOf(i.id))}${i.name}${i.slot >= 0 ? `<small>${i.slot === kit ? 'Here now' : `On hook ${i.slot + 1}`}</small>` : ''}</button>`).join('')}</div>${cur ? '<button class="plain" data-none>Leave this hook empty</button>' : ''}`;
    k.querySelector('.x').onclick = closeKit; k.querySelectorAll('[data-id]').forEach(b => { b.onclick = () => { if (flow.slots[kit].id === b.dataset.id) closeKit(); else hang(b.dataset.id, kit); }; }); const e = k.querySelector('[data-none]'); if (e) e.onclick = () => { const s = kit; flow.equip(null, s); kit = null; play('close'); draw(); say(`${short(cur)} is out.`); focus(hooks.children[s]); };
  }
  function closeKit() { const s = kit; kit = null; drawKit(); focus(hooks.children[s]); }

  // ---- drag a weapon to a hook ----
  let drag = null; const slotAt = e => document.elementFromPoint(e.clientX, e.clientY)?.closest('#hooks [data-slot]');
  function grab(e, id) { if (e.button || now() !== 'store') return; dragged = false; drag = { id, x: e.clientX, y: e.clientY, on: false }; }
  addEventListener('pointermove', e => {
    if (!on()) return; truck?.wake(); if (!drag) return; if (!drag.on) { if (Math.hypot(e.clientX - drag.x, e.clientY - drag.y) < 7) return; drag.on = dragged = true; drag.el = document.createElement('img'); drag.el.src = `pictures/${pictureOf(drag.id)}.webp`; drag.el.className = 'drag'; drag.el.alt = ''; shop.append(drag.el); point(null); hooks.classList.add('hot'); truck?.glow(true); }
    drag.el.style.transform = `translate(${e.clientX}px,${e.clientY}px) translate(-50%,-50%) rotate(-6deg)`; const s = slotAt(e); for (const b of hooks.children) b.classList.toggle('over', b === s);
  });
  function drop(e) { if (!drag) return; const d = drag; drag = null; if (!d.on) return; d.el.remove(); const b = e.type === 'pointerup' && slotAt(e); if (b) hang(d.id, +b.dataset.slot); else drawHooks(), layout(); setTimeout(() => { dragged = false; }, 0); }
  addEventListener('pointerup', drop); addEventListener('pointercancel', drop); shop.addEventListener('dragstart', e => e.preventDefault());

  // ---- turning the board ----
  let then = null; const snapshot = document.createElement('canvas'); snapshot.id = 'was'; snapshot.setAttribute('aria-hidden', 'true');
  const pop = () => { goodsBox.classList.remove('turn', 'landed'); void goodsBox.offsetWidth; goodsBox.classList.add('landed'); };
  const land = { go: () => play('swish'), hit: () => play('board'), done: () => { drawGoods(); pop(); layout(); const f = then; then = null; f?.(); } };
  function flipTo(c, after = null) {
    if (c === spot) { then = after; if (!truck?.flipping) { if (open) shut(); then = null; after?.(); } return; } const dir = ORDER.indexOf(c) > ORDER.indexOf(spot) ? 1 : -1; if (open || kit !== null) shut(); then = after; spot = c; hover = null; for (const b of $('signs').children) b.setAttribute('aria-pressed', b.dataset.spot === c); drawGate();
    if (truck && !calm()) { goodsBox.classList.add('turn'); truck.turn(c, dir, land); truck.wake(); return; }
    if (truck) { const g = view.gl.domElement; truck.redraw(); truck.frame(0); snapshot.width = g.width; snapshot.height = g.height; snapshot.getContext('2d').drawImage(g, 0, 0); shop.prepend(snapshot); snapshot.style.animation = 'none'; void snapshot.offsetWidth; snapshot.style.animation = ''; truck.put(c); look(); truck.snap(); frame(0); } else look();
    play('board'); land.done();
  }
  const activeSign = () => $('signs').querySelector('[aria-pressed=true]'), nudge = d => { const i = ORDER.indexOf(spot) + d; if (!ORDER[i] || open || kit !== null) return; flipTo(ORDER[i]); if ($('signs').contains(document.activeElement)) focus(activeSign()); };

  // ---- layout: buttons follow the picture ----
  const put = (b, r, squash = 1) => { b.style.width = r.w.toFixed(1) + 'px'; b.style.height = r.h.toFixed(1) + 'px'; b.style.transform = `translate(${r.x.toFixed(1)}px,${r.y.toFixed(1)}px)${squash < 1 ? ` scaleY(${squash.toFixed(3)})` : ''}`; };
  function layout() {
    if (now() === 'end') { put($('paper'), lens.paper()); if (dead) put($('wood'), lens.wood()); return; } if (now() !== 'store') return; const c = Math.cos(lens.turn), turning = truck?.flipping;
    for (const id in goods) { const b = goods[id]; if (turning) { b.style.visibility = HOME[id] === truck.cat && c > .2 ? '' : 'hidden'; if (b.hidden || c <= .2) continue; } else b.style.visibility = ''; if (!b.hidden) put(b, lens.item(id), turning ? c : 1); }
    [...hooks.children].forEach((b, i) => put(b, lens.hook(i))); const B = lens.board(), g = $('gate').style; g.left = `${(B.x + B.w / 2).toFixed(1)}px`; g.top = `${(B.y + B.h).toFixed(1)}px`;
  }
  function resize() { const W = innerWidth, H = innerHeight, s = Math.min(W / 1280, H / 720), R = document.documentElement.style; R.setProperty('--s', s + 'px'); R.setProperty('--rem', Math.max(16 * s, Math.min(12.6, 16.8 * s)) + 'px'); lens.resize(W, H); if (dead) drawFlat(); if (truck) { truck.resize(); if (on()) frame(0); } layout(); }
  // The scene couldn't be drawn: the same boards in plain CSS.
  function drawFlat() {
    const r = lens.board(), f = $('flat'), d = i => lens.px ? lens.point(...i).map((v, k) => (v - (k ? r.y : r.x)).toFixed(1)).join() : ''; put(f, r); f.style.backgroundColor = BOARDS[spot].color; f.innerHTML = `<svg width="100%" height="100%"><defs><marker id="tip" viewBox="0 0 6 6" refX="3" refY="3" markerWidth="4" markerHeight="4" orient="auto"><path d="M0 0l6 3-6 3z" fill="#ffd98a"/></marker></defs>${ARROWS.filter(a => HOME[a.from] === spot).map(a => `<path d="M${d(a.a)}L${d(a.b)}" stroke="#ffd98a" stroke-width="5" marker-end="url(#tip)" opacity="${flow.item(a.from).level ? 1 : .45}"/>`).join('')}</svg>`;
    for (const id in goods) goods[id].style.backgroundImage = `url(pictures/${pictureOf(id)}.webp)`;
  }
  function flat(e) { if (dead) return; if (e) console.error(e); dead = true; truck = null; lens.turn = lens.drop = 0; document.body.classList.add('flat'); document.body.classList.remove('waiting'); if (then || goodsBox.classList.contains('turn')) land.done(); if (now() === 'store') draw(true); if (leaving) openStore(); layout(); }
  function frame(dt) { if (truck?.frame(dt)) layout(); }

  // ---- keys ----
  $('toStore').onclick = toStore; $('undo').onclick = undo; $('next').onclick = () => { shut(true); begin(); };
  end.addEventListener('click', e => { if (!e.target.closest('button')) finishPaper(); }); shop.addEventListener('click', e => { if (e.target !== shop && e.target !== goodsBox && e.target !== $('flat')) return; if (kit !== null) closeKit(); else if (open) shutKey(true); });
  addEventListener('pointerdown', () => { keys = false; }, true);
  // Space is also the dash key: someone still tapping it when the level ends must not skip the clipboard.
  let spaceT = -9999, mashing = false;
  addEventListener('keyup', e => { if (e.code === 'Space' && mashing && now() === 'end') e.preventDefault(); }, true);
  // Runs before the game's own keys and keeps them out, except M for mute.
  addEventListener('keydown', e => {
    keys = true; if (e.code === 'Space') { mashing = e.repeat || performance.now() - spaceT < 1200; spaceT = performance.now(); } if (!on()) return; truck?.wake(); if (e.code === 'Space' && mashing && now() === 'end') { e.preventDefault(); return e.stopPropagation(); } if (e.code !== 'KeyM') e.stopPropagation(); const enter = /^(Enter|NumpadEnter|Space)$/.test(e.code); if (enter && (e.repeat || blocked('key') && document.activeElement?.closest?.('#store'))) return e.preventDefault(); if (!enter) pressed = null;
    if (e.ctrlKey || e.altKey || e.metaKey) return; if (now() === 'end') { if (!enter || $('toStore').disabled) { if (e.code !== 'Tab' && !e.repeat && $('toStore').disabled) e.preventDefault(); } return; }
    const digit = /^(?:Digit|Numpad)([123])$/.exec(e.code);
    if (e.code === 'Escape') { if (kit !== null) closeKit(); else if (open) shutKey(); } else if (e.repeat) return; else if (e.code === 'KeyZ') { if (performance.now() >= quiet) undo(); } else if (e.code === 'KeyA' || e.code === 'ArrowLeft') nudge(-1); else if (e.code === 'KeyD' || e.code === 'ArrowRight') nudge(1);
    else if (digit) { const s = digit[1] - 1, id = open || (kit === null ? hover || (document.activeElement?.closest?.('#goods') && document.activeElement.dataset.id) : document.activeElement?.dataset.id), i = id && flow.item(id); if (i && i.weapon && i.level) hang(id, s); else if (i) refuse(i.weapon ? `Buy ${i.name} first.` : `${i.name} doesn't need a hook.`); else if (kit === s) closeKit(); else pick(s); }
  }, true);
  // another tab saved: show it on whichever screen is open
  addEventListener('storage', () => { if (!flow.sync()) return; const m = now(); $('shop').hidden = !flow.player.rounds; if (m === 'store') { kind = null; sold = false; draw(); say('Updated from your other tab.'); } else if (m === 'end') finishPaper(); });
  addEventListener('resize', resize); resize();
  return {
    results, open: openStore, frame, get ready() { return !!truck || dead; }, get truck() { return truck; }, flat,
    // Builds the scene in small steps once the title screen is up. Until then the screens wait behind a plain cover.
    prepare(v) { view = v; document.body.classList.add('waiting'); v.gl.domElement.addEventListener('webglcontextlost', () => flat()); new ResizeObserver(() => { if (truck && on()) { truck.resize(); frame(0); layout(); } }).observe(v.gl.domElement); const late = setTimeout(() => flat(new Error('store scene took too long')), 45000);
      createTruck(v, lens, NAME).then(t => { clearTimeout(late); if (dead) return; truck = t; t.resize(); document.body.classList.remove('waiting'); look(); t.snap(); if (now() === 'store') { t.put(spot); draw(true); pop(); } if (now() === 'end') { t.clip(true); } if (on()) frame(0); layout(); }, e => { clearTimeout(late); flat(e); }); },
  };
}
