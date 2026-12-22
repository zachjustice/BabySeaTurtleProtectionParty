// share of time that two teens or two gulls overlap after 58 s
import { Sim } from '../js/sim.js'; import { play, BOTS } from './bots.mjs';
const st = Sim.prototype.step; let n = 0, T = 0, G = 0; Sim.prototype.step = function (dt, i) { st.call(this, dt, i); if (this.t > 58) { n++; const c = (k, r) => this.foes.some((a, i) => a.kind === k && this.foes.some((b, j) => j > i && b.kind === k && Math.hypot(a.x - b.x, a.z - b.z) < r && Math.abs(a.y - b.y) < 1)); T += c('teen', .7); G += c('gull', 1.3); } };
for (const b of ['weak', 'average']) { n = T = G = 0; for (let i = 1; i <= 60; i++) play(i, BOTS[b]); console.log(b, 'teens', (T / n * 100).toFixed(1) + '%', 'gulls', (G / n * 100).toFixed(1) + '%'); }
