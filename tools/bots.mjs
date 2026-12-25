// Simulated players.
import { Sim } from '../js/sim.js'; import { startLevel } from '../js/player.js';
const threat = f => f.state === 'hold' || f.state === 'away' || (f.kind === 'teen' && f.state === 'block');
// a saved player, one level. Same result a real level gives.
export const playLevel = (player, seed, B, cfg) => { const s = startLevel(player, seed, cfg); play(seed, B, null, s); return s.result(); };
// finish: people keep after what they just hit, if it is still in reach of a broom. BOTS don't, so old measurements still compare.
const chase = (f, B) => threat(f) && !f.dead || (B.finish && !f.dead && !f.safe && f.hurt && f.y < 2.5);
// how good each rank of a weapon turned out for an average player who also runs faster: turtles saved on levels 6, 7 and 8 together.
// Not the price paid: three shovel ranks cost more than the Buster Sword. Only the order matters.
const GOOD = { broom: [6.5], shovel: [8.7, 11.9, 15.6], hammer: [17.4], ninja: [23.6], buster: [29.7], airhorn: [6.6, 7.5, 14.7], paintgun: [5], gun: [9.3, 22.3], rocket: [16.8], ball: [13], spear: [15.2], boomerang: [19.8], fireball: [8.4] };
export const worth = w => GOOD[w.id][w.level - 1];
// these don't hurt anyone: one use on each enemy, then something that does
const CONTROL = new Set(['paintgun', 'airhorn']);
const near = w => w.range * 1.5 / 2.15, far = w => w.range * 2.1 / 2.15; // where to stand, where to attack from. Broom: 1.5 and 2.1
// paint is for a thief nothing else reaches: a short burst on the way there, never instead of a hit
const spray = (w, all, f, d) => w.id !== 'paintgun' || !!f.held && d > 3.5 && !all.some(o => !CONTROL.has(o.id) && !(o.cool > .5) && d < far(o));
// weapon to use on f, d metres away: a control weapon first if it helps, then the best one. If none reaches, the longest. -1: all reloading
const best = (s, f, d, tried) => {
  const all = s.arms.list, only = all.every(w => CONTROL.has(w.id)), fresh = !(f.slowT > 0) && !(f.stunT > 0) && !tried.has(f);
  const L = all.filter(w => !(w.cool > .5) && (only || !CONTROL.has(w.id) || fresh && spray(w, all, f, d))), R = L.filter(w => d < far(w)), v = w => worth(w) + (CONTROL.has(w.id) && !only ? 1e6 : 0);
  return all.indexOf(R.length ? R.reduce((a, b) => v(b) > v(a) ? b : a) : L.reduce((a, b) => !a || b.range > a.range ? b : a, null));
};
const ready = (s, id) => s.powers.dials[id] && !(s.powers.dials[id].cool > 0) && !(s.powers.dials[id].on > 0);
export function play(seed, B, cfg, s = new Sim(seed, cfg || {})) {
  const inp = { mx: 0, mz: 0, ax: 0, az: 0, down: false }; let focus = null, wait = 0, press = 0, cool = 0, swap = 0, big = 0; const tried = new Set(), log = { grabs: 0, idle: 0, busy: 0 };
  while (!s.done && s.t < 400) {
    const p = s.ranger, dt = 1 / 60, L = s.foes.filter(threat); inp.mx = inp.mz = 0; swap -= dt; big -= dt;
    if (B.act) {
      if (!focus || !chase(focus, B)) { focus = null; if (L.length) { wait += dt; if (wait > B.react) { L.sort((a, b) => (b.held ? b.held.danger : .2) * 4 - (a.held ? a.held.danger : .2) * 4 + Math.hypot(a.x - p.x, a.z - p.z) * .4 - Math.hypot(b.x - p.x, b.z - p.z) * .4); focus = L[0]; wait = 0; } } else wait = 0; }
      if (focus) {
        const dx = focus.x - p.x, dz = focus.z - p.z, d = Math.hypot(dx, dz); inp.ax = focus.x + Math.sin(s.t * 3) * B.wobble; inp.az = focus.z + Math.cos(s.t * 2.3) * B.wobble;
        const i = best(s, focus, d, tried); if (press <= 0 && swap <= 0 && i >= 0 && i !== s.arms.i) { inp.slot = i; swap = .2 + B.react * .2; }
        const w = s.arms.now, soft = CONTROL.has(w.id), go = w.id === 'paintgun' && s.arms.list.find(o => !CONTROL.has(o.id)) || w; if (d > near(go)) { inp.mx = dx / d; inp.mz = dz / d; } cool -= dt;
        if (press <= 0 && cool <= 0 && swap <= 0 && d < far(w) && i === s.arms.i && !(w.cool > 0)) { press = w.wait > 0 && w.wait < .2 ? (go === w ? .6 : .25) : !soft && B.heavy > ((seed * 7 + Math.floor(s.t)) % 10) / 10 ? s.arms.moves().heavy.charge + .05 : .08; inp.press = true; if (soft) tried.add(focus); }
        if (press > 0) { press -= dt; inp.down = true; if (press <= 0) { inp.down = false; cool = B.cool; } } else inp.down = false;
        if (s.powers.mecha) { inp.down = d < 9; press = 0; } // guns and rockets fire while held
        if (d > 4 && ready(s, 'dash')) inp.dash = true; else if (d > 2 && d < 6 && ready(s, 'slam')) inp.slam = true;
        // the big two hit everyone, so count everyone on the beach: three, or all a lower level allows if this one is out of reach. Never both together.
        const n = s.foes.filter(f => !f.safe && !f.dead).length; if (big <= 0 && (n > 2 || (n >= s.C.active && d > far(w)))) { const k = ['god', 'mecha'].find(k => ready(s, k)); if (k) { inp[k] = true; big = 8; } }
      }
      else { press = 0; inp.down = false; const T = s.turtles.filter(t => t.state === 'crawl' || t.state === 'block'); if (T.length) { const cx = T.reduce((a, t) => a + t.x, 0) / T.length, d = Math.hypot(cx - p.x, p.z); inp.ax = cx + 2; inp.az = 0; if (d > 1.5) { inp.mx = (cx - p.x) / d; inp.mz = -p.z / d; } } }
    }
    L.length ? log.busy += dt : log.idle += dt; s.step(dt, inp); for (const e of s.ev) if (e.k === 'grab') log.grabs++; for (const f of s.foes) if (f.flash > 0 || f.slowT > 0) f.hurt = true; s.ev.length = 0;
  }
  return { saved: s.saved, t: s.t, pay: s.pay().total, ...log };
}
export const SKILL = { new: { act: true, finish: true, react: 1.6, wobble: 1.3, heavy: .2, cool: .7 }, average: { act: true, finish: true, react: .6, wobble: .5, heavy: .4, cool: .3 }, expert: { act: true, finish: true, react: .25, wobble: .15, heavy: .6, cool: .15 } };
export const BOTS = { idle: { act: false }, weak: { act: true, react: 1.6, wobble: 1.3, heavy: 0, cool: .7 }, average: { act: true, react: .7, wobble: .6, heavy: .35, cool: .35 }, strong: { act: true, react: .25, wobble: .15, heavy: .8, cool: .15 } };
if (process.argv[1]?.endsWith('bots.mjs')) for (const [n, b] of Object.entries(BOTS)) { const R = Array.from({ length: 200 }, (_, i) => play(i + 1, b)), av = k => (R.reduce((a, r) => a + r[k], 0) / R.length).toFixed(1), h = Array(13).fill(0); R.forEach(r => h[r.saved]++); console.log(n.padEnd(8), 'saved', av('saved'), 'time', av('t'), 'grabs', av('grabs'), 'busy', av('busy'), 'idle', av('idle'), 'pay', av('pay'), h.join(' ')); }
