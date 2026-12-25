// How levels get harder. Level 1 is CFG as it stands: one threat at a time.
import { CFG } from './sim.js';
// most enemies at once, seconds between visitors, payout multiplier, health of gulls, raccoons and teens
export const LEVELS = [null, null,
  { active: 2, clock: 4.5, pay: 1.25, hp: [1, 1, 3] },
  { active: 3, clock: 3.5, pay: 1.5, hp: [1, 2, 4] },
  { active: 4, clock: 2.5, pay: 1.75, hp: [2, 2, 5] },
  { active: 5, clock: 2, pay: 2, hp: [2, 3, 6] },
  { active: 6, clock: 1.6, pay: 2.25, hp: [3, 4, 8] },
  { active: 7, clock: 1.3, pay: 2.5, hp: [3, 5, 10] },
];
// after the last row, health and pay keep growing by this much a level
const MORE = { pay: .25, hp: [1, 1, 2] };
export function levelCfg(n) {
  if (n <= 1) return {}; const last = LEVELS.length - 1, L = LEVELS[Math.min(n, last)], k = Math.max(0, n - last), hp = L.hp.map((v, i) => v + MORE.hp[i] * k);
  return { active: L.active, clock: L.clock, pay: { ...CFG.pay, scale: L.pay + MORE.pay * k }, gull: { ...CFG.gull, hp: hp[0] }, raccoon: { ...CFG.raccoon, hp: hp[1] }, teen: { ...CFG.teen, hp: hp[2] } };
}
