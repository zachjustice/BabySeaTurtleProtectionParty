// Stand-in look for the result and the store. Only draws js/flow.js and passes clicks and keys to it. CSS: css/store.css.
const $ = id => document.getElementById(id), money = n => '$' + n.toLocaleString('en-US'), clock = s => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`;
const REST = 400; // ms after a purchase or undo when a second click in the same place, or a second key press, does nothing

export function createStore(flow, { mode, begin }) {
  const end = $('end'), shop = $('store'); let mine = false, said = '', acted = { t: -1e9 };
  shop.innerHTML = '<header><h2>Store</h2><p id="said" role="status"></p><div id="purse"></div></header><div id="shelf"><div id="tabs"></div><div id="items" role="listbox" aria-label="Items"></div></div><aside id="pick"></aside><footer id="kit"></footer>';
  const now = () => document.body.dataset.mode, items = $('items');

  // result
  function results({ pips = '', pass } = {}) {
    const R = flow.result, note = R.passed ? `Level ${R.level} passed` : `Level ${R.level} failed${pass ? `. Save ${pass} to pass` : ''}`;
    end.innerHTML = `<div class="card"><p id="verdict" class="${R.passed ? 'good' : 'bad'}">${note}</p><h2 id="score">${R.saved} of ${R.turtles} reached the sea</h2><div id="final" aria-hidden="true">${pips}</div>
      <table>${R.pay.lines.map(l => `<tr><td>${l.label}<small>${l.note}</small></td><td>${money(l.amount)}</td></tr>`).join('')}<tr class="sum"><td>Total</td><td id="tot">${money(R.pay.total)}</td></tr></table>
      <p id="facts"><span>Time <b>${clock(R.time)}</b></span><span>You have <b id="have">${money(flow.player.money)}</b></span></p><button id="toStore" disabled>Store</button></div>`;
    const b = $('toStore'); b.onclick = open; mode('end'); setTimeout(() => { b.disabled = false; if (now() === 'end') b.focus({ preventScroll: true }); }, 600); // so a last swat doesn't press it
  }

  // store
  const tag = i => i.slot >= 0 ? `In slot ${i.slot + 1}` : i.level && i.max === 1 ? 'Owned' : '';
  const level = i => i.max > 1 && i.level ? `Level ${i.level} of ${i.max}` : '';
  const card = i => `<button class="item ${i.state}${i.level ? ' has' : ''}" role="option" data-k="item-${i.id}" data-do="select" data-id="${i.id}" tabindex="${i.id === flow.selected ? 0 : -1}" aria-selected="${i.id === flow.selected}">
    <span class="top"><b>${i.name}</b>${i.price === null ? '' : `<span class="price">${money(i.price)}</span>`}</span><span>${i.nextText || i.text}</span>
    <small>${[level(i), tag(i), i.state === 'locked' ? 'Needs ' + i.needs.map(n => n.name).join(' and ') : i.state === 'short' ? money(i.short) + ' short' : ''].filter(Boolean).map(t => `<span>${t}</span>`).join('')}</small></button>`;
  const btn = (k, act, text, o = {}) => `<button data-k="${k}" data-do="${act}"${o.id ? ` data-id="${o.id}"` : ''}${o.n !== undefined ? ` data-n="${o.n}"` : ''}${o.off ? ' aria-disabled="true"' : ''}${o.label ? ` aria-label="${o.label}"` : ''} class="${o.c || ''}">${text}</button>`;
  function equipBox(i) {
    const Q = flow.question, id = i.weapon && i.level ? i.id : Q?.id; if (!id) return ''; const ask = Q?.id === id, w = flow.item(id), full = flow.slots.every(s => s.id);
    if (ask && Q.free >= 0) return `<div class="equip ask"><h4>Equip ${w.name}?</h4>${btn('equip', 'equip', `Equip in slot ${Q.free + 1}`, { id, n: Q.free })}${btn('skip', 'skip', 'Not now', { c: 'quiet' })}</div>`;
    return `<div class="equip${ask ? ' ask' : ''}"><h4>${ask ? `Equip ${w.name}? Pick one to take out` : w.slot >= 0 ? 'Move to' : full ? 'Equip: pick one to take out' : 'Equip in'}</h4><div class="three">${flow.slots.map(s => btn(s.slot ? 'equip' + s.slot : 'equip', 'equip', `<b>${s.slot + 1}</b>${s.id === id ? 'Here now' : s.name || 'Empty'}`, { id, n: s.slot, c: 'quiet', off: s.id === id })).join('')}</div>${ask ? btn('skip', 'skip', 'Not now', { c: 'quiet' }) : ''}</div>`;
  }
  function detail(i) {
    const what = i.level ? `<p>${i.text}</p>${i.nextText && i.nextText !== i.text ? `<p><b>Level ${i.level + 1}:</b> ${i.nextText}</p>` : ''}` : `<p>${i.nextText}</p>`, name = i.level ? `Buy level ${i.level + 1}` : 'Buy';
    return `<h3>${i.name}</h3><p class="dim">${level(i) || (i.level ? 'Owned' : i.max > 1 ? `${i.max} levels` : 'Not owned')}${i.key ? ` · Press ${i.key} in a level` : !i.weapon ? ' · Always on' : ''}</p>${what}${i.picks.length ? `<p class="dim">You have: ${i.picks.join(', ')}</p>` : ''}
      ${i.state === 'locked' ? `<p>${money(i.price)}. Buy first:</p><div class="needs">${i.needs.map((n, k) => btn('need' + k, 'jump', n.name, { id: n.id, c: 'quiet' })).join('')}</div>`
      : i.state === 'short' ? btn('buy', 'none', `${money(i.price)} · ${money(i.short)} short`, { off: true })
      : i.state === 'buy' ? btn('buy', 'buy', `${name} · ${money(i.price)}`, { id: i.id })
      : i.state === 'option' ? `<p>${name} for ${money(i.price)}. Pick one:</p><div class="three">${i.options.map((o, k) => btn(k ? 'buy' + k : 'buy', 'buy', o.name, { id: i.id, n: o.id, label: `Buy ${o.name} demon for ${money(i.price)}` })).join('')}</div>` : ''}${equipBox(i)}`;
  }
  function draw(focus) {
    const was = document.activeElement?.closest?.('#store [data-k]')?.dataset.k, top = items.scrollTop, W = flow.weapons(), L = flow.lastBuy, N = flow.player.level; if (mine && !W.some(w => w.id === flow.selected)) mine = false;
    $('said').textContent = said || (flow.saved ? '' : "This browser won't keep your progress");
    $('purse').innerHTML = `${L ? btn('undo', 'undo', `Undo ${L.name}`, { c: 'quiet' }) : ''}<b id="money" aria-label="You have ${money(flow.player.money)}">${money(flow.player.money)}</b>`;
    $('tabs').innerHTML = `<button data-k="all" data-do="all" aria-pressed="${!mine}">All items</button><button data-k="mine" data-do="mine" aria-pressed="${mine}">My weapons (${W.length})</button>`;
    items.innerHTML = (mine ? [{ id: 'mine', name: 'My weapons', items: W }] : flow.branches()).map(b => `<div class="branch" role="group" aria-label="${b.name}"><h3>${b.name}</h3><div class="cards">${b.items.map(card).join('')}</div></div>`).join('');
    items.scrollTop = top; $('pick').innerHTML = detail(flow.item(flow.selected));
    $('kit').innerHTML = `<div id="slots" role="group" aria-label="Equipped weapons">${flow.slots.map(s => `<div class="slot">${btn('slot' + s.slot, s.id ? 'jump' : 'none', `<b>${s.slot + 1}</b><span>${s.name || 'Empty'}${s.max > 1 ? `<small>Level ${s.level}</small>` : ''}</span>`, { id: s.id, c: s.id ? 'quiet' : 'quiet empty', off: !s.id })}${s.id ? btn('out' + s.slot, 'out', '×', { n: s.slot, c: 'x', label: `Take out ${s.name}` }) : ''}</div>`).join('')}</div>${btn('start', 'start', (flow.retry ? `Try level ${N} again` : `Start level ${N}`) + (flow.bare ? '<small>You will carry the broom</small>' : ''))}`;
    const at = k => k && shop.querySelector(`[data-k="${k}"]`), here = 'item-' + flow.selected, to = at(focus) || at(was) || at(here);
    at(here).scrollIntoView({ block: 'nearest' }); to.focus({ preventScroll: true });
    // a small window can't show the whole detail panel: go to the equip choice, or back to the top
    const pick = $('pick'), box = pick.querySelector('.equip'); pick.scrollTop = 0; box?.scrollIntoView({ block: 'nearest' }); if (pick.contains(to)) to.scrollIntoView({ block: 'nearest' });
  }
  function open() { said = ''; mine = false; mode('store'); items.scrollTop = 0; draw('item-' + flow.selected); }
  function equip(id, slot) {
    const r = flow.equip(id, slot), n = k => flow.item(k).name; if (!r.ok) return;
    said = id ? `${n(id)} is in slot ${slot + 1}.${r.out ? ` ${n(r.out)} is out.` : r.moved ? ` ${n(r.moved)} moved to slot ${flow.item(r.moved).slot + 1}.` : ''}` : `${n(r.out)} is out.`;
  }
  const DO = {
    select: d => { flow.select(d.id); return 'item-' + d.id; },
    jump: d => { flow.select(d.id); return 'item-' + d.id; },
    all: () => { mine = false; }, mine: () => { const W = flow.weapons(); mine = true; if (!W.some(w => w.id === flow.selected)) flow.select(W[0].id); },
    buy: d => { const r = flow.buy(d.id, d.n); if (!r.ok) return; done(); said = `Bought ${flow.item(d.id).name}${r.level > 1 ? `, level ${r.level}` : ''}.`; return flow.question ? 'equip' : 'buy'; },
    undo: () => { const L = flow.lastBuy; if (flow.undo()) { done(); said = `${L.name} returned. ${money(L.price)} back.`; } return 'buy'; },
    equip: d => { equip(d.id, +d.n); return 'item-' + flow.selected; }, out: d => { equip(null, +d.n); return 'slot' + d.n; },
    skip: () => { flow.skip(); return 'item-' + flow.selected; },
    start: begin,
  };
  let at = null; const done = () => { acted = { t: performance.now(), x: at.clientX, y: at.clientY }; }, again = e => performance.now() - acted.t < REST && (!e.detail || Math.hypot(e.clientX - acted.x, e.clientY - acted.y) < 12); // detail 0 is a key press
  shop.addEventListener('click', e => {
    const b = e.target.closest('[data-do]'); if (!b || b.getAttribute('aria-disabled') || again(e)) return; at = e;
    const focus = DO[b.dataset.do]?.(b.dataset); if (now() === 'store') draw(focus);
  });
  // a click on empty space, or the second half of a double-click, leaves the focus where it is
  shop.addEventListener('mousedown', e => { if (!e.target.closest('button') || again(e)) e.preventDefault(); });
  // arrows move through the items as they sit on screen
  function step(from, code) {
    const all = [...items.querySelectorAll('.item')], i = all.indexOf(from), box = e => e.getBoundingClientRect(), a = box(from); if (code === 'ArrowLeft') return all[i - 1]; if (code === 'ArrowRight') return all[i + 1]; if (code === 'Home') return all[0]; if (code === 'End') return all.at(-1);
    const down = code === 'ArrowDown', far = e => Math.abs(box(e).top - a.top) * 10 + Math.abs(box(e).left - a.left); return all.filter(e => down ? box(e).top > a.top + 4 : box(e).top < a.top - 4).sort((p, q) => far(p) - far(q))[0];
  }
  // Runs before the game's own keys and keeps them out, except M for mute.
  addEventListener('keydown', e => {
    const m = now(); if (m !== 'store' && m !== 'end') return; if (e.code !== 'KeyM') e.stopPropagation();
    if (e.repeat && (e.code === 'Enter' || e.code === 'NumpadEnter' || e.code === 'Space')) return e.preventDefault(); // held keys never press twice
    if (m !== 'store' || e.ctrlKey || e.altKey || e.metaKey) return; const on = document.activeElement?.closest?.('.item'), digit = /^(?:Digit|Numpad)([123])$/.exec(e.code);
    if (digit) { const i = flow.item(flow.selected), id = i.weapon && i.level ? i.id : flow.question?.id; if (e.repeat) return; if (id) equip(id, digit[1] - 1); else said = i.weapon ? `Buy ${i.name} first.` : `${i.name} doesn't go in a slot.`; draw(); }
    else if (e.code === 'Escape') { if (flow.question) { flow.skip(); draw('item-' + flow.selected); } }
    else if (on && /^(Arrow|Home|End)/.test(e.code)) { e.preventDefault(); const to = step(on, e.code); if (to) { flow.select(to.dataset.id); draw(to.dataset.k); } }
    else if (on && e.code === 'Enter') { e.preventDefault(); const to = shop.querySelector('#pick button:not([aria-disabled])'); to?.focus(); }
  }, true);
  // another tab saved: show it on whichever screen is open
  addEventListener('storage', () => {
    if (!flow.sync()) return; const m = now(); $('shop').hidden = !flow.player.rounds;
    if (m === 'store') { said = 'Updated from your other tab.'; draw(); } else if (m === 'end') $('have').textContent = money(flow.player.money);
  });
  return { results, open };
}
