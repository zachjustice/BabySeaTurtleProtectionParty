// Each power alone against none. node tools/powers.mjs [rounds] [bot] [only]
import { play, BOTS } from './bots.mjs'; import { newPlayer, startLevel } from '../js/player.js';
const live = f => !f.safe && !f.dead, bad = f => live(f) && f.state !== 'lure' && f.state !== 'eat';
// presses every ability it has when it makes sense
export function playPowers(player, seed, B) {
  const s = startLevel(player, seed), st = s.step.bind(s); s.step = (dt, inp) => {
    const p = s.ranger, L = s.foes.filter(f => bad(f) && Math.abs(f.z) < 8).sort((a, b) => !!b.held - !!a.held || Math.hypot(a.x - p.x, a.z - p.z) - Math.hypot(b.x - p.x, b.z - p.z)), f = L[0], d = f ? Math.hypot(f.x - p.x, f.z - p.z) : 99, was = inp.down;
    if (B.act) { inp.god = L.length > 1; inp.mecha = L.length > 0; inp.dash = s.foes.some(o => { const x = o.x - p.x, z = o.z - p.z, r = Math.hypot(x, z); return live(o) && r > 3 && (x * inp.mx + z * inp.mz) / r > .98; }); // where it is already going
      if (s.ranger.air && s.powers.lv('slam')) inp.press = true; inp.jump = s.powers.ready('jump') && !!f?.held && f.y < 2.5 && d < 4.5 && d > 1; if (inp.jump) { inp.ax = f.x; inp.az = f.z; } if (s.powers.mecha && f) { inp.ax = f.x; inp.az = f.z; inp.down = d < 9; } }
    st(dt, inp); inp.down = was;
  }; play(seed, B, null, s); return s.result();
}
export const SETS = [['none', {}], ['combo', { combo: 1 }], ['dash', { dash: 1 }], ['jump', { jump: 1 }], ['jump attack', { jump: 1, slam: 1 }], ...[1, 2, 3].map(n => ['faster ' + n, { faster: n }]), ['sprint', { sprint: 1 }], ['jets', { jets: 1 }], ...[1, 2, 3].map(n => ['heavier ' + n, { heavier: n }]), ['bite', { bite: 1 }], ...[1, 2, 3].map(n => ['turret ' + n, { turret: n }]), ['headstart', { headstart: 1 }], ['gopro 3', { gopro: 3 }], ['snack 1', { snack: 1 }], ['snack 2', { snack: 2 }], ['poison 1', { snack: 1, poison: 1 }], ['poison 2', { snack: 2, poison: 2 }], ...['melee', 'ranged', 'flying'].map(t => ['demon ' + t, { demon: 1 }, [t]]), ['demon 3 mix', { demon: 3 }, ['melee', 'ranged', 'flying']], ['god', { god: 1 }], ['mecha', { mecha: 1 }]];
if (process.argv[1]?.endsWith('powers.mjs')) { const [,, n = 20, bot = 'average', only = ''] = process.argv; console.log('turtles saved of 12, by level'.padEnd(30), '3     4     5     6    pay at 4'); for (const [name, own, demon] of SETS) if (name.startsWith(only)) { let pay = 0; const row = [3, 4, 5, 6].map(level => { let t = 0; for (let i = 1; i <= n; i++) { const r = playPowers({ ...newPlayer(), level, owned: { broom: 1, ...own }, picks: demon ? { demon } : {} }, i, BOTS[bot]); t += r.saved; if (level === 4) pay += r.pay.total / n; } return (t / n).toFixed(1).padStart(4); }); console.log(name.padEnd(30), row.join('  '), Math.round(pay)); } }
