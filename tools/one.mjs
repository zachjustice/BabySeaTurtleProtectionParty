import { Sim } from '../js/sim.js'; import { play, BOTS } from './bots.mjs'; const st = Sim.prototype.step; let mx = 0, first = [], seen = {};
Sim.prototype.step = function (d, i) { st.call(this, d, i); mx = Math.max(mx, this.foes.filter(f => !f.safe).length); for (const e of this.ev) if (e.k === 'visit') seen[e.kind] = (seen[e.kind] || 0) + 1; };
for (const b in BOTS) { seen = {}; mx = 0; for (let i = 1; i <= 100; i++) play(i, BOTS[b]); console.log(b, 'most threats at once', mx, 'visits per round', Object.entries(seen).map(([k, v]) => k + ' ' + v / 100).join(', ')); }
