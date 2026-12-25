// Simulated players.
import { Sim } from '../js/sim.js'; import { startLevel } from '../js/player.js';
const threat = f => f.state === 'hold' || f.state === 'away' || (f.kind === 'teen' && f.state === 'block');
// a saved player, one level. Same result a real level gives.
export const playLevel = (player, seed, B, cfg) => { const s = startLevel(player, seed, cfg); play(seed, B, null, s); return s.result(); };
export function play(seed, B, cfg, s = new Sim(seed, cfg || {})) {
  const inp = { mx: 0, mz: 0, ax: 0, az: 0, down: false }; let focus = null, wait = 0, press = 0, cool = 0; const log = { grabs: 0, idle: 0, busy: 0 };
  while (!s.done && s.t < 400) {
    const p = s.ranger, dt = 1 / 60; inp.mx = inp.mz = 0;
    if (B.act) {
      if (!focus || !threat(focus) || focus.dead) { focus = null; const L = s.foes.filter(threat); if (L.length) { wait += dt; if (wait > B.react) { L.sort((a, b) => (b.held ? b.held.danger : .2) * 4 - (a.held ? a.held.danger : .2) * 4 + Math.hypot(a.x - p.x, a.z - p.z) * .4 - Math.hypot(b.x - p.x, b.z - p.z) * .4); focus = L[0]; wait = 0; } } else wait = 0; }
      if (focus) { const dx = focus.x - p.x, dz = focus.z - p.z, d = Math.hypot(dx, dz); inp.ax = focus.x + Math.sin(s.t * 3) * B.wobble; inp.az = focus.z + Math.cos(s.t * 2.3) * B.wobble; if (d > 1.5) { inp.mx = dx / d; inp.mz = dz / d; } cool -= dt; if (d < 2.1 || (press > 0)) { if (press <= 0 && cool <= 0) { press = B.heavy > ((seed * 7 + Math.floor(s.t)) % 10) / 10 ? .5 : .08; } } if (press > 0) { press -= dt; inp.down = true; if (press <= 0) { inp.down = false; cool = B.cool; } } else inp.down = false; }
      else { press = 0; inp.down = false; const L = s.turtles.filter(t => t.state === 'crawl' || t.state === 'block'); if (L.length) { const cx = L.reduce((a, t) => a + t.x, 0) / L.length, d = Math.hypot(cx - p.x, p.z); inp.ax = cx + 2; inp.az = 0; if (d > 1.5) { inp.mx = (cx - p.x) / d; inp.mz = -p.z / d; } } }
    }
    const n = s.foes.filter(threat).length; n ? log.busy += dt : log.idle += dt; s.step(dt, inp); for (const e of s.ev) if (e.k === 'grab') log.grabs++; s.ev.length = 0;
  }
  return { saved: s.saved, t: s.t, pay: s.pay().total, ...log };
}
export const BOTS = { idle: { act: false }, weak: { act: true, react: 1.6, wobble: 1.3, heavy: 0, cool: .7 }, average: { act: true, react: .7, wobble: .6, heavy: .35, cool: .35 }, strong: { act: true, react: .25, wobble: .15, heavy: .8, cool: .15 } };
if (process.argv[1]?.endsWith('bots.mjs')) for (const [n, b] of Object.entries(BOTS)) { const R = Array.from({ length: 200 }, (_, i) => play(i + 1, b)), av = k => (R.reduce((a, r) => a + r[k], 0) / R.length).toFixed(1), h = Array(13).fill(0); R.forEach(r => h[r.saved]++); console.log(n.padEnd(8), 'saved', av('saved'), 'time', av('t'), 'grabs', av('grabs'), 'busy', av('busy'), 'idle', av('idle'), 'pay', av('pay'), h.join(' ')); }
