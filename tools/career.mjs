// Simulated players buy, equip three weapons and play level after level.
//   node tools/career.mjs [players] [rounds] [plan]     whole careers
//   node tools/career.mjs levels [seeds]                each level with no upgrades, health on and off
//   node tools/career.mjs worth [level] [seeds]         what each attack adds to those before it, and each item at its top rank to all five
import { realpathSync } from 'node:fs';
import { availableParallelism } from 'node:os';
import { Worker, isMainThread, workerData, parentPort } from 'node:worker_threads';
import { fileURLToPath } from 'node:url';
import { playLevel, SKILL, worth } from './bots.mjs';
import { ATTACKS, ITEM, ITEMS, isWeapon, maxLevel } from '../js/catalog.js';
import { newPlayer, buy, canBuy, equip, finishLevel } from '../js/player.js';
import { rng, CFG } from '../js/sim.js';
const cost = id => ITEM[id].price.reduce((a, b) => a + b, 0);
// an item and everything it needs, cheapest order the tree allows
export const path = id => [...new Set([...ITEM[id].needs.flatMap(path), id])];
// what each kind of shopper saves up for, in order, once the attacks are bought. After that they buy whatever is cheapest. The attacks plan stops there.
export const PLANS = {
  cheapest: [], none: null,
  mecha: path('mecha'), god: path('god'), blades: [...path('buster'), 'shovel', 'shovel'], guns: path('rocket'), thrown: path('boomerang'),
  turtles: ['faster', 'heavier', 'bite', 'turret', 'faster', 'heavier', 'turret', 'turret', 'jets', 'sprint'], attacks: [], beach: ['gopro', 'snack', 'poison', 'gopro', 'headstart', 'snack', 'poison', 'gopro'],
};
const pickFor = (id, n) => ITEM[id].options?.[n % ITEM[id].options.length].id;
// fill the three slots with the best weapons
export function arm(p) { const own = Object.keys(p.owned).filter(isWeapon).sort((a, b) => worth({ id: b, level: p.owned[b] }) - worth({ id: a, level: p.owned[a] })).slice(0, 3); for (let i = 0; i < 3; i++) p = equip(p, null, i); own.forEach((id, i) => { p = equip(p, id, i); }); return p; }
export function shop(p, plan, random) {
  if (plan === 'none') return p; const count = {}, done = () => plan === 'attacks' && ATTACKS.every(id => p.owned[id]);
  const next = () => { if (done()) return null; if (plan !== 'random') for (const id of PLANS[plan]) { count[id] = (count[id] || 0) + 1; if ((p.owned[id] || 0) < count[id]) { const c = canBuy(p, id, pickFor(id, 0)); return c.why === 'closed' ? c.needs[0] : id; } } const L = ITEMS.filter(i => canBuy(p, i.id, pickFor(i.id, 0)).ok).map(i => i.id); return plan === 'random' ? L[Math.floor(random() * L.length)] : L.sort((a, b) => canBuy(p, a, pickFor(a, 0)).price - canBuy(p, b, pickFor(b, 0)).price)[0]; };
  for (;;) { for (const k in count) delete count[k]; const id = next(); if (!id) return arm(p); const r = buy(p, id, pickFor(id, p.owned[id] || 0)); if (!r.ok) return arm(p); p = r.player; }
}
export function career(seed, skill, plan, rounds) {
  let p = newPlayer(), weapon = null, attacks = null; const random = rng(seed + 31), log = []; // weapon, attacks: rounds played when the first weapon, and the last of the five, was bought
  for (let k = 0; k < rounds; k++) { const r = playLevel(p, seed * 1000 + k, SKILL[skill]); p = finishLevel(p, r); log.push({ level: r.level, saved: r.saved, passed: r.passed, time: r.time, pay: r.pay.total, heavy: r.pay.private, by: r.by }); p = shop(p, plan, random); log.at(-1).owned = Object.values(p.owned).reduce((a, b) => a + b) - 1; log.at(-1).left = p.money; if (Object.keys(p.owned).some(id => isWeapon(id) && !ITEM[id].free)) weapon ??= k + 1; if (ATTACKS.every(id => p.owned[id])) attacks ??= k + 1; }
  return { log, player: p, weapon, attacks };
}
// a player who owns the broom and ids at top rank, without what ids need
export function outfit(ids, level, rank = Infinity) { let p = { ...newPlayer(), level, owned: { broom: 1 } }; for (const id of ids) { p.owned[id] = Math.min(maxLevel(id), rank); if (ITEM[id].options) p.picks = { ...p.picks, [id]: Array.from({ length: p.owned[id] }, (_, i) => pickFor(id, i)) }; } return arm(p); }
const JOBS = {
  career: ([seed, skill, plan, rounds]) => career(seed, skill, plan, rounds),
  level: ([seed, skill, ids, level, plain]) => { const r = playLevel(outfit(ids, level), seed, SKILL[skill], plain ? { gull: CFG.gull, raccoon: CFG.raccoon, teen: CFG.teen } : {}); return { saved: r.saved, passed: r.passed, pay: r.pay.total, by: r.by }; },
};
const me = fileURLToPath(import.meta.url);
export async function run(kind, jobs) {
  const n = Math.min(availableParallelism(), jobs.length), out = Array(jobs.length);
  await Promise.all(Array.from({ length: n }, (_, k) => new Promise((ok, no) => new Worker(me, { workerData: { kind, jobs: jobs.map((j, i) => [i, j]).filter(([i]) => i % n === k) } }).on('message', L => L.forEach(([i, v]) => { out[i] = v; })).on('error', no).on('exit', ok))));
  return out;
}
const mean = L => L.reduce((a, b) => a + b, 0) / (L.length || 1), f1 = v => v.toFixed(1).padStart(5), when = (S, k) => { const L = S.map(x => x[k]).filter(Boolean); return L.length ? `${mean(L).toFixed(1)} (${L.length}/${S.length})` : '-'; };
async function main([a, b, c]) {
  if (a === 'levels') {
    const N = +b || 30; console.log('saved of 12 and % passed, no upgrades. first: enemy health as set. second: health of level 1');
    const K = []; for (let l = 1; l <= 9; l++) for (const s in SKILL) for (const plain of [false, true]) for (let i = 1; i <= N; i++) K.push([i, s, [], l, plain]); const R = await run('level', K); let i = 0;
    for (let l = 1; l <= 9; l++) { let o = `level ${l} `; for (const s in SKILL) { o += `  ${s}`; for (let k = 0; k < 2; k++) { const S = R.slice(i, i += N); o += f1(mean(S.map(r => r.saved))) + ' ' + String(Math.round(mean(S.map(r => +r.passed)) * 100)).padStart(3) + '%'; } } console.log(o); }
  } else if (a === 'worth') {
    const l = +b || 5, N = +c || 30, ids = [null, ...ATTACKS, ...ITEMS.filter(i => !i.free && !ATTACKS.includes(i.id)).map(i => i.id)], kit = id => id === null ? [] : ATTACKS.includes(id) ? ATTACKS.slice(0, ATTACKS.indexOf(id) + 1) : [...ATTACKS, ...(id === 'poison' ? ['snack'] : []), id], K = ids.flatMap(id => ['new', 'average'].flatMap(s => Array.from({ length: N }, (_, i) => [i + 1, s, kit(id), l, false]))), R = await run('level', K); let i = 0, base;
    console.log(`level ${l}: turtles saved and pay added by each attack to those before it, then by each item at top rank to all five (poison includes snack)`); for (const id of ids) { const S = [0, 1].map(() => { const X = R.slice(i, i += N); return [mean(X.map(r => r.saved)), mean(X.map(r => r.pay)), mean(X.map(r => (r.by[id] || 0)))]; }); base ??= S; console.log((id || 'broom only').padEnd(11), id ? S.map((v, k) => `${['new', 'average'][k]} ${(v[0] - base[k][0]).toFixed(1).padStart(5)} $${(v[1] - base[k][1]).toFixed(0).padStart(5)} beats ${v[2].toFixed(1).padStart(4)}`).join('   ') + `   costs $${cost(id)}` : S.map(v => `saved ${v[0].toFixed(1)} $${v[1].toFixed(0)}`).join('   ')); if (ATTACKS.includes(id)) base = S; }
  } else {
    const N = +a || 10, rounds = +b || 10, plans = c ? [c] : ['none', 'cheapest', 'random', 'mecha', 'god', 'turtles'], sets = Object.keys(SKILL).flatMap(s => plans.map(p => [s, p])), R = await run('career', sets.flatMap(([s, p]) => Array.from({ length: N }, (_, i) => [i + 1, s, p, rounds]))); console.log(`${N} players each, ${rounds} rounds. turtles saved by round | level reached, ranks bought, earned, unspent | round after which all attacks were owned, and the first weapon (how many got there)\n then income by round | share of it from heavy hits`);
    sets.forEach(([s, p], k) => { const S = R.slice(k * N, k * N + N); console.log(s.padEnd(8), p.padEnd(9), Array.from({ length: rounds }, (_, r) => f1(mean(S.map(x => x.log[r].saved)))).join(''), ' | level', mean(S.map(x => x.player.level)).toFixed(1), 'bought', mean(S.map(x => x.log.at(-1).owned)).toFixed(0), '$' + mean(S.map(x => x.log.reduce((q, e) => q + e.pay, 0))).toFixed(0), '$' + mean(S.map(x => x.player.money)).toFixed(0), ' | attacks', when(S, 'attacks'), 'weapon', when(S, 'weapon'));
      console.log(''.padEnd(18), Array.from({ length: rounds }, (_, r) => mean(S.map(x => x.log[r].pay)).toFixed(0).padStart(5)).join(''), ' | heavy', Math.round(100 * mean(S.map(x => x.log.reduce((q, e) => q + e.heavy, 0))) / mean(S.map(x => x.log.reduce((q, e) => q + e.pay, 0)))) + '%'); });
  }
}
// run by name, also through a link
const direct = () => { try { return realpathSync(process.argv[1]) === realpathSync(me); } catch { return false; } };
if (isMainThread) { if (direct()) await main(process.argv.slice(2)); } else if (workerData?.kind) parentPort.postMessage(workerData.jobs.map(([i, j]) => [i, JOBS[workerData.kind](j)]));
