// How levels get harder. Level 1 is CFG as it stands: one threat at a time.
import { CFG } from './sim.js';
// most enemies at once, seconds between visitors, payout multiplier, health of gulls, raccoons and teens
export const LEVELS = [null, null,
  { active: 2, clock: 4.5, pay: 1.25, hp: [1, 1, 3] },
  { active: 3, clock: 3.5, pay: 1.5, hp: [1, 1, 4] },
  { active: 4, clock: 2.5, pay: 1.75, hp: [1, 2, 4] },
  { active: 5, clock: 2, pay: 2, hp: [1, 2, 5] },
  { active: 6, clock: 1.2, pay: 2.1, hp: [3, 4, 8] },
  { active: 8, clock: 0.86, pay: 2.2, hp: [5, 7, 14] },
  { active: 8, clock: 0.79, pay: 2.3, hp: [9, 12, 24] },
  { active: 9, clock: 0.75, pay: 2.4, hp: [13, 17, 34] },
];
// after the last row, each level adds this much, up to MOST. quick: how much faster gulls, raccoons and teens act, from level QUICK on
const MORE = { active: .5, clock: -.03, quick: .3, pay: .1, hp: [3, 4, 9] }, MOST = { active: 14, clock: .35, quick: 3.2 }, QUICK = 11;
export function levelCfg(n) {
  if (n <= 1) return {}; const last = LEVELS.length - 1, L = LEVELS[Math.min(n, last)], k = Math.max(0, n - last), hp = L.hp.map((v, i) => v + MORE.hp[i] * k), q = Math.min(MOST.quick, 1 + MORE.quick * Math.max(0, n - QUICK + 1)), { gull: G, raccoon: R, teen: T } = CFG;
  return {
    active: Math.min(MOST.active, Math.floor(L.active + MORE.active * k)), clock: Math.max(MOST.clock, L.clock + MORE.clock * k), pay: { ...CFG.pay, scale: L.pay + MORE.pay * k },
    gull: { ...G, hp: hp[0], fly: G.fly * q, dive: G.dive / q, hold: G.hold / q }, raccoon: { ...R, hp: hp[1], run: R.run * q, hold: R.hold / q, away: R.away * q }, teen: { ...T, hp: hp[2], walk: T.walk * q },
  };
}
