// Weapon bar and ability buttons.
// It writes to the page only when something it shows has changed.
import { ITEM } from './catalog.js';
const CSS = `.hud{position:absolute;bottom:max(16px,2.4vh);display:none;gap:clamp(8px,1vh,12px);align-items:flex-end;pointer-events:none;--s:clamp(54px,7.6vh,88px)}
body[data-mode=play] .hud:not([hidden]),body[data-mode=paused] .hud:not([hidden]){display:flex}
#arms{left:max(16px,1.6vw)}#powers{right:max(16px,1.6vw)}
.hud .slot{position:relative;width:var(--s);height:var(--s);border-radius:calc(var(--s)*.26);background:var(--paper);box-shadow:0 5px 0 var(--edge);color:var(--ink);display:grid;place-items:center;transition:transform .12s,background .12s,color .12s,opacity .12s}
.hud .slot .pic{width:64%;height:64%;display:block;transition:opacity .12s}
.hud .slot kbd{position:absolute;top:calc(var(--s)*-.13);left:calc(var(--s)*-.1);min-width:calc(var(--s)*.36);height:calc(var(--s)*.36);padding:.14em .42em 0;border-radius:calc(var(--s)*.12);background:var(--ink);color:var(--paper);font:800 calc(var(--s)*.23)/calc(var(--s)*.34) 'Grandstander',system-ui,sans-serif;text-align:center}
.hud .slot .dial{position:absolute;inset:7%;width:86%;height:86%;transform:rotate(-90deg)}.hud .dial circle{fill:none;stroke:var(--coral);stroke-width:3.4;stroke-linecap:round;stroke-dasharray:100;stroke-dashoffset:100;opacity:0}
.hud .slot.wait .pic{opacity:.34}.hud .slot.now{background:var(--coral);color:#fff8e8;box-shadow:0 5px 0 #7e2f22;transform:translateY(-6px)}.hud .slot.now .dial circle{stroke:#fff8e8}
.hud .slot.on{background:#ecc05a;box-shadow:0 5px 0 #9a7424}.hud .slot.on .dial circle{stroke:var(--ink)}
#arms.off .slot,.hud .slot.off{opacity:.38}#arms.off .slot.now{background:var(--paper);color:var(--ink);box-shadow:0 5px 0 var(--edge);transform:none}
.hud .slot.ready{animation:ready .4s}@keyframes ready{40%{transform:scale(1.13)}}
#arms p{position:absolute;left:0;bottom:calc(100% + var(--s)*.3);white-space:nowrap;background:var(--paper);box-shadow:0 4px 0 var(--edge);border-radius:12px;padding:.42em .85em .22em;font-size:clamp(16px,2.2vh,24px);opacity:0;transition:opacity .18s}#arms p.up{opacity:1}
@media(max-width:480px),(max-width:740px) and (max-aspect-ratio:1/1){body:has(#powers:not([hidden])) #arms{bottom:calc(max(16px,2.4vh) + var(--s)*1.4)}} /* two rows, or the bars overlap */
@media(prefers-reduced-motion:reduce){.hud .slot,.hud .slot .pic,#arms p{transition:none}.hud .slot.ready{animation:none}}`;
const line = d => `<path d="${d}" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>`, full = d => `<path d="${d}" fill="currentColor"/>`;
const ICON = { // 24 x 24
  broom: line('M20 4 11.500 12.500') + full('M12.800 10.200 14 11.400q.8 3.200-2.400 6.200Q8.500 20.500 3.500 20.500q0-5 2.900-8.100 3-3.200 6.400-2.200z'), shovel: line('M20.500 3.500l-9 9M18.500 2l3.500 3.500') + full('M8.500 11.500l4 4Q12 20 7.500 20.800 3.200 21 3 20.800q-.2-.2 0-4.500.8-4.400 5.500-4.800z'),
  hammer: line('M5 20.500 13 10.500') + full('M9.500 5.200 12.300 2.500 21.500 10.800 18.700 14z'), ninja: line('M3.500 20.500l4-4M5.500 14l4.500 4.500') + full('M8.500 14Q17 8.500 21.500 2 20 11 10.500 16z'), buster: line('M2.800 21.200l3.400-3.400M4.500 14.500l5 5') + full('M6.700 13.500 16.500 3.700 21.500 2.500 20.300 7.500 10.500 17.300z'),
  airhorn: full('M4 9.500h4.500v5H4zM9.500 10 16 6v12l-6.500-4z') + line('M19 9q1.800 3 0 6'), paintgun: full('M3 9.500h13v3.500h-6l-1 6H5l1-6H3zM7 3.500h6v4.500H7z') + line('M17.500 11.200h1') + '<circle cx="21" cy="11.200" r="1.900" fill="currentColor"/>', gun: full('M3 7h18v4.500h-9l-1 2H9L8 19H4l1.200-7.500H3z'), ak47: full('M1.500 9.500 6 8h11v1.200h5.500v1.600H17V13h-4l1.500 5.500-3 .8L10 13H8l-1.200 4H4.500l.8-4-3.800 2z'), rocket: full('M2 9.500h13v5H2zM15.800 8 22 12l-6.200 4zM5.500 15.500h3V20h-3z'),
  ball: '<circle cx="12" cy="12" r="8.800" fill="none" stroke="currentColor" stroke-width="2.400"/>' + line('M12 3.200Q6 12 12 20.800M12 3.200Q18 12 12 20.800'), spear: full('M21.500 2.500 17.500 12 12 6.500z') + line('M14.500 9.500 4 20q-1.800 1.500-.8-1.500'), boomerang: full('M3.500 4.500Q14 3 19 8t2 13.500q-3 .5-4-1.500 0-6.500-2.500-9T5 8.500q-2.200-1.500-1.500-4z'), fireball: full('M12.500 2q1 4 4 6.500T20 15q-.5 6.500-8 6.500T4 15q0-3.500 2.500-6 .3 2.200 2 3Q8 6 12.500 2z'),
  dash: line('M12.500 5l7 7-7 7M6 7.500l4.500 4.500L6 16.500'), slam: line('M12 3v10M7.500 9l4.500 4.500L16.500 9M4 20h16M6.500 16.500l-2-1.500M17.500 16.500l2-1.500'), mecha: full('M6 4h12v7H6zM4 12.500h16V17h-4v4.500h-3V17h-2v4.500H8V17H4z') + '<path d="M8.500 7.500h7" stroke="#ecc05a" stroke-width="2.200"/>', god: full('M3 15q1-9 9-9t9 9zM5 16.500h3.500V20H5zM15.500 16.500H19V20h-3.500z') + line('M7 5 5.500 2.500M12 4V1.500M17 5l1.500-2.500'),
};
const KEYS = [['dash', 'Space'], ['slam', 'F'], ['mecha', 'E'], ['god', 'R']], svg = d => `<svg class="pic" viewBox="0 0 24 24">${d}</svg>`, DIAL = '<svg class="dial" viewBox="0 0 36 36"><circle cx="18" cy="18" r="15.900" pathLength="100"/></svg>';
export function createHud(root = document.body) {
  const css = document.createElement('style'); css.textContent = CSS; document.head.append(css);
  const bar = (id, more = '') => { const e = document.createElement('div'); e.id = id; e.className = 'hud'; e.hidden = true; e.setAttribute('aria-hidden', 'true'); e.innerHTML = more; root.append(e); return e; }, arms = bar('arms', '<p></p>'), powers = bar('powers'), label = arms.firstChild; let A = [], B = [], shapeA = null, shapeB = null, name = '', until = 0, up = false, off = false;
  const cell = (host, key, pic) => { const e = document.createElement('div'); e.className = 'slot'; e.innerHTML = svg(ICON[pic] || ICON.broom) + DIAL + `<kbd>${key}</kbd>`; host.append(e); return { e, ring: e.querySelector('circle'), cls: '', left: 0, busy: false }; };
  // left: 0 is ready, 1 is a full wait. on: 1 to 0 while an ability runs. off: it can't be used in the mecha.
  function set(c, now, left, on = 0, off = false) {
    const busy = left > .001, cls = 'slot' + (now ? ' now' : '') + (on > 0 ? ' on' : busy ? ' wait' : '') + (c.busy && !busy && !on ? ' ready' : c.cls.includes(' ready') && !busy && !on ? ' ready' : '') + (off ? ' off' : ''); c.busy = busy || on > 0;
    if (cls !== c.cls) { c.cls = cls; c.e.className = cls; } const k = Math.round((on > 0 ? on : busy ? 1 - left : 0) * 50) * 2; if (k !== c.left) { c.left = k; c.ring.style.strokeDashoffset = 100 - k; c.ring.style.opacity = k ? 1 : 0; }
  }
  return {
    // call after a new level starts
    reset() { shapeA = shapeB = null; name = ''; until = 0; },
    // t: real seconds, for the name of the weapon
    draw(sim, t) {
      const L = sim.arms?.list || [], D = sim.powers?.dials || {}, own = KEYS.filter(([k]) => D[k]), a = L.length === 1 && L[0].id === 'broom' ? '' : L.map(w => w.id + w.level).join(), b = own.map(k => k[0]).join();
      if (a !== shapeA) { shapeA = a; for (const c of A) c.e.remove(); A = a ? L.map((w, i) => cell(arms, i + 1, w.id === 'gun' && w.level > 1 ? 'ak47' : w.id)) : []; arms.hidden = !a; name = sim.arms?.now?.id; }
      if (b !== shapeB) { shapeB = b; for (const c of B) c.e.remove(); B = own.map(([k, key]) => cell(powers, key, k)); powers.hidden = !b; }
      A.forEach((c, i) => { const w = L[i], long = (w.wait || 0) > .3 && w.cool > 0; set(c, w === sim.arms.now, w.away ? 1 : long ? Math.min(1, w.cool / w.wait) : 0); });
      B.forEach((c, i) => { const [k] = own[i], d = D[k], m = sim.powers[k], out = !!sim.powers.mecha && (k === 'dash' || k === 'slam'); if (d.on > 0) c.full = Math.max(c.full || 0, d.on); else c.full = 0; set(c, false, d.cool > 0 ? Math.min(1, d.cool / (d.wait || d.cool)) : 0, d.on > 0 ? d.on / c.full : m ? 1 : 0, out); }); if (off !== !!sim.powers?.mecha) { off = !off; arms.classList.toggle('off', off); }
      const id = sim.arms?.now?.id; if (A.length && id !== name) { name = id; label.textContent = ITEM[id]?.name || ''; until = t + 1.3; } const show = t < until; if (show !== up) { up = show; label.className = show ? 'up' : ''; }
    },
  };
}
