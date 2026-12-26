// Simulated players.
import { Sim, rng } from '../js/sim.js'; import { startLevel } from '../js/player.js'; import { POWERS } from '../js/powers.js';
const threat = f => f.state === 'hold' || f.state === 'away' || (f.kind === 'teen' && f.state === 'block');
// a saved player, one level. Same result a real level gives.
export const playLevel = (player, seed, B, cfg) => { const s = startLevel(player, seed, cfg); play(seed, B, null, s); return s.result(); };
// finish: people keep after what they just hit, if it is still in reach of a broom. BOTS don't, so old measurements still compare.
const chase = (f, B) => threat(f) && !f.dead || (B.finish && !f.dead && !f.safe && f.hurt && f.y < 2.5);
// how good each rank of a weapon turned out for an average player who owns the five attacks and holds nothing else: turtles saved on levels 6, 7 and 8 together, 40 seeds.
// Not the price paid: three shovel ranks cost more than the Buster Sword. Only the order matters.
const GOOD = { broom: [10.3], shovel: [14.3, 17.9, 22.6], hammer: [25], ninja: [27.4], buster: [31.8], airhorn: [.6, 3, 14.9], paintgun: [1], gun: [14.4, 24], rocket: [12.8], ball: [12.3], spear: [15.8], boomerang: [22], fireball: [7.7] };
export const worth = w => GOOD[w.id][w.level - 1];
// these don't hurt anyone: one use on each enemy, then something that does
const CONTROL = new Set(['paintgun', 'airhorn']);
const near = w => w.range * 1.5 / 2.15, far = w => w.range * 2.1 / 2.15; // where to stand, where to attack from. Broom: 1.5 and 2.1
// paint is for a thief nothing else reaches: a short burst on the way there, never instead of a hit
const spray = (w, all, f, d) => w.id !== 'paintgun' || !!f.held && d > 3.5 && !all.some(o => !CONTROL.has(o.id) && !(o.cool > .5) && d < far(o));
// weapon to use on f, d metres away: a control weapon first if it helps, then the best one. If none reaches, the longest. -1: all reloading
const best = (s, f, d, tried, B) => {
  const can = s.arms.list.filter(w => !(w.level <= B.shuns?.[w.id])), all = can.length ? can : s.arms.list, only = all.every(w => CONTROL.has(w.id)), fresh = !(f.slowT > 0) && !(f.stunT > 0) && !tried.has(f);
  const L = all.filter(w => !(w.cool > .5) && (only || !CONTROL.has(w.id) || fresh && spray(w, all, f, d))), R = L.filter(w => d < far(w)), v = w => worth(w) + (CONTROL.has(w.id) && !only ? 1e6 : 0);
  return s.arms.list.indexOf(R.length ? R.reduce((a, b) => v(b) > v(a) ? b : a) : L.reduce((a, b) => !a || b.range > a.range ? b : a, null));
};
const ready = (s, id) => s.powers.dials[id] && !(s.powers.dials[id].cool > 0) && !(s.powers.dials[id].on > 0);
// The attack moves, for bots with `moves`: chances to think of one, for each target. follow: also of the click in it. drop: chance to click again too late for the combo.
// lag: seconds from the start of a dash or a jump to the click. cancel: dashes out of the end of a swing. They use what is owned and nothing else.
const DASH = POWERS.dash.dist, LEAP = POWERS.jump.reach + POWERS.slam.reach, live = f => !f.safe && !f.dead;
// what to do about f, d metres away: 'dash', 'jump' or null
function move(s, B, f, d, will) {
  const p = s.ranger, a = p.act, M = a && s.arms.of(a), S = s.arms.moves(), dash = will.dash && ready(s, 'dash'), jump = will.jump && ready(s, 'jump'), strike = s.powers.lv('dashattack') && S.dash;
  if (p.air || p.dashT > 0 || a && !(B.cancel && a.t > (M.to || M.hit || 0) + .02 && d > far(s.arms.now))) return null; // others wait for the swing to end
  if (jump && s.powers.lv('slam')) { const group = s.foes.filter(o => live(o) && o.y < POWERS.jump.top && Math.hypot(o.x - f.x, o.z - f.z) < 2.2).length > 1; if (d < LEAP && (group ? d > 1.2 : d > DASH + 1.4 || d > 3 && !dash)) return 'jump'; }
  if (dash && d > (strike ? a ? 0 : 3 : 4)) return 'dash'; // out of a swing, anyone out of reach will do
  return jump && !s.powers.lv('slam') && d > 2 && d < 6 ? 'jump' : null;
}
export function play(seed, B, cfg, s = new Sim(seed, cfg || {})) {
  const inp = { mx: 0, mz: 0, ax: 0, az: 0, down: false }; let focus = null, wait = 0, press = 0, cool = 0, swap = 0, big = 0, at = 0, will = {}; const luck = rng(seed + 4099), roll = () => { will = { dash: luck() < B.moves.dash, jump: luck() < B.moves.jump, follow: luck() < B.moves.follow }; }, tried = new Set(), log = { grabs: 0, idle: 0, busy: 0 };
  while (!s.done && s.t < 400) {
    const p = s.ranger, dt = 1 / 60, L = s.foes.filter(threat); inp.mx = inp.mz = 0; swap -= dt; big -= dt;
    if (B.act) {
      if (!focus || !chase(focus, B)) { focus = null; if (L.length) { wait += dt; if (wait > B.react) { L.sort((a, b) => (b.held ? b.held.danger : .2) * 4 - (a.held ? a.held.danger : .2) * 4 + Math.hypot(a.x - p.x, a.z - p.z) * .4 - Math.hypot(b.x - p.x, b.z - p.z) * .4); focus = L[0]; wait = 0; if (B.moves) roll(); } } else wait = 0; }
      if (focus) {
        const dx = focus.x - p.x, dz = focus.z - p.z, d = Math.hypot(dx, dz); inp.ax = focus.x + Math.sin(s.t * 3) * B.wobble; inp.az = focus.z + Math.cos(s.t * 2.3) * B.wobble;
        const i = best(s, focus, d, tried, B); if (press <= 0 && swap <= 0 && i >= 0 && i !== s.arms.i) { inp.slot = i; swap = .2 + B.react * .2; }
        const w = s.arms.now, soft = CONTROL.has(w.id), go = w.id === 'paintgun' && s.arms.list.find(o => !CONTROL.has(o.id)) || w; if (d > near(go)) { inp.mx = dx / d; inp.mz = dz / d; } cool -= dt;
        // in the air, or in a dash and just after, one click at the right moment is the attack
        const V = B.moves, combos = s.arms.combos, strike = V && s.powers.lv('dashattack') && s.arms.moves().dash, dive = V && s.powers.lv('slam') && p.air, inDash = strike && s.powers.dashing && p.act?.k !== 'dash';
        if (dive ? !p.air.dive && will.follow && s.t - at > V.lag && (d < POWERS.slam.reach || p.air.t > p.air.dur - .1) : inDash && will.follow && s.t - at > V.lag && d < strike.lunge.dist + strike.lunge.wide) { inp.press = true; press = .08; will.follow = false; }
        else if (!dive && !inDash && press <= 0 && cool <= 0 && swap <= 0 && d < far(w) && i === s.arms.i && !(w.cool > 0)) { press = w.wait > 0 && w.wait < .2 ? (go === w ? .6 : .25) : !soft && (combos && V ? s.arms.rest > 0 ? 0 : B.heavy * .4 : B.heavy) > ((seed * 7 + Math.floor(s.t)) % 10) / 10 ? s.arms.moves().heavy.charge + .05 : .08; if (V || !s.arms.melee) inp.press = true; if (soft) tried.add(focus); }
        if (press > 0) { press -= dt; inp.down = true; if (press <= 0) { inp.down = false; cool = V && combos && s.arms.melee && luck() < V.drop ? Math.max(B.cool, s.arms.moves().swat.time + .57) : B.cool; } } else inp.down = false;
        if (s.powers.mecha) { inp.down = d < 9; press = 0; } // guns and rockets fire while held
        if (V) { const m = s.powers.mecha ? null : move(s, B, focus, d, will); if (m) { roll(); at = s.t; press = 0; inp.down = inp.press = false; inp[m] = true; inp.mx = dx / d; inp.mz = dz / d; } }
        else if (d > 4 && ready(s, 'dash')) inp.dash = true; else if (d > 2 && d < 6 && ready(s, 'jump')) inp.jump = true;
        // the big two hit everyone, so count everyone on the beach: three, or all a lower level allows if this one is out of reach. Never both together.
        const n = s.foes.filter(f => !f.safe && !f.dead).length; if (big <= 0 && (n > 2 || (n >= s.C.active && d > far(w)))) { const k = ['god', 'mecha'].find(k => ready(s, k)); if (k) { inp[k] = true; big = 8; } }
      }
      else { press = 0; inp.down = false; const T = s.turtles.filter(t => t.state === 'crawl' || t.state === 'block'); if (T.length) { const cx = T.reduce((a, t) => a + t.x, 0) / T.length, d = Math.hypot(cx - p.x, p.z); inp.ax = cx + 2; inp.az = 0; if (d > 1.5) { inp.mx = (cx - p.x) / d; inp.mz = -p.z / d; } } }
    }
    L.length ? log.busy += dt : log.idle += dt; s.step(dt, inp); for (const e of s.ev) if (e.k === 'grab') log.grabs++; for (const f of s.foes) if (f.flash > 0 || f.slowT > 0) f.hurt = true; s.ev.length = 0;
  }
  return { saved: s.saved, t: s.t, pay: s.pay().total, ...log };
}
// shuns: { weapon: rank } they can't aim up to that rank, so it stays on its hook if there is anything else. A new player with a handgun saves fewer turtles than with the broom.
export const SKILL = {
  new: { act: true, finish: true, shuns: { gun: 1 }, react: 1.6, wobble: 1.3, heavy: .2, cool: .7, moves: { dash: .35, jump: .25, follow: .4, drop: .5, lag: .2 } },
  average: { act: true, finish: true, react: .6, wobble: .5, heavy: .4, cool: .3, moves: { dash: .8, jump: .7, follow: .9, drop: .1, lag: .1 } },
  expert: { act: true, finish: true, react: .25, wobble: .15, heavy: .6, cool: .15, cancel: true, moves: { dash: 1, jump: 1, follow: 1, drop: 0, lag: .05 } },
};
// The bots from before the attacks. They hold the button without a tap, which no player can: a hit still comes when they let go, so level 1 measures the same as ever.
export const BOTS = { idle: { act: false }, weak: { act: true, react: 1.6, wobble: 1.3, heavy: 0, cool: .7 }, average: { act: true, react: .7, wobble: .6, heavy: .35, cool: .35 }, strong: { act: true, react: .25, wobble: .15, heavy: .8, cool: .15 } };
if (process.argv[1]?.endsWith('bots.mjs')) for (const [n, b] of Object.entries(BOTS)) { const R = Array.from({ length: 200 }, (_, i) => play(i + 1, b)), av = k => (R.reduce((a, r) => a + r[k], 0) / R.length).toFixed(1), h = Array(13).fill(0); R.forEach(r => h[r.saved]++); console.log(n.padEnd(8), 'saved', av('saved'), 'time', av('t'), 'grabs', av('grabs'), 'busy', av('busy'), 'idle', av('idle'), 'pay', av('pay'), h.join(' ')); }
