// The saved player. Every function returns a new player and leaves the old one alone.
// rounds counts finished levels, so one result can't pay twice.
// rev: which rules clean() last fitted the save to. Missing in saves from before it.
// { v, rev, money, level, rounds, owned: { id: level }, picks: { demon: ['melee', ...] }, slots: [id|null, id|null, id|null] }
import { ATTACKS, FIRST, ITEM, ITEMS, SLOTS, isWeapon, maxLevel } from './catalog.js';
import { levelCfg } from './levels.js';
import { Sim } from './sim.js';
const KEY = 'turtle-party.player';
const copy = p => ({ ...p, owned: { ...p.owned }, picks: Object.fromEntries(Object.entries(p.picks).map(([k, v]) => [k, [...v]])), slots: [...p.slots] });
const whole = (v, lo, hi) => Number.isFinite(v) ? Math.min(hi, Math.max(lo, Math.floor(v))) : lo;
const RUN = [100, 175, 275]; // what Run faster cost
const REV = 2, EASED = 6; // a save from before Attacks starts at this level or lower, or it could fail for good with nothing it can afford
export const newPlayer = () => ({ v: 1, rev: REV, money: 0, level: 1, rounds: 0, owned: { broom: 1 }, picks: {}, slots: ['broom', null, null] });
export const owned = (p, id) => p.owned[id] || 0;
// store
// A closed category only stops buying. What is owned already keeps working.
export const missing = p => ATTACKS.filter(id => !owned(p, id)); // attacks still to buy
export const isOpen = (p, branch) => branch === FIRST || !missing(p).length;
// why not: 'unknown', 'max', 'closed' (needs lists the attacks to buy first), 'locked' (needs lists what is missing), 'money', 'option'
export function canBuy(p, id, option) {
  const it = Object.hasOwn(ITEM, id) ? ITEM[id] : null; if (!it) return { ok: false, why: 'unknown' };
  const n = owned(p, id); if (n >= maxLevel(id)) return { ok: false, why: 'max' };
  const price = it.price[n]; if (!isOpen(p, it.branch)) return { ok: false, why: 'closed', needs: missing(p), price };
  const needs = it.needs.filter(k => !owned(p, k)); if (needs.length) return { ok: false, why: 'locked', needs, price };
  if (p.money < price) return { ok: false, why: 'money', short: price - p.money, price };
  if (it.options && !it.options.some(o => o.id === option)) return { ok: false, why: 'option', price };
  return { ok: true, price, level: n + 1 };
}
export function buy(p, id, option) {
  const c = canBuy(p, id, option); if (!c.ok) return { ...c, player: p };
  const q = copy(p); q.money -= c.price; q.owned[id] = c.level; if (ITEM[id].options) q.picks[id] = [...(q.picks[id] || []), option]; return { ...c, player: q };
}
// weapon slots. Equipping a weapon that is already in another slot swaps the two.
export function equip(p, id, slot) {
  if (!Number.isInteger(slot) || slot < 0 || slot >= SLOTS || (id !== null && (!isWeapon(id) || !owned(p, id)))) return p;
  const q = copy(p), at = id === null ? -1 : q.slots.indexOf(id); if (at >= 0) q.slots[at] = q.slots[slot]; q.slots[slot] = id; return q;
}
export const freeSlot = p => p.slots.indexOf(null);
// levels
export function loadout(p) { // what the rules need
  const w = p.slots.filter(id => id && isWeapon(id) && owned(p, id)), powers = {}; for (const i of ITEMS) if (i.slot === 'auto' && owned(p, i.id)) powers[i.id] = owned(p, i.id);
  return { weapons: (w.length ? w : ['broom']).map(id => ({ id, level: owned(p, id) || 1 })), powers, demons: [...(p.picks.demon || [])] };
}
export const startLevel = (p, seed = 1, cfg = {}) => new Sim(seed, { ...levelCfg(p.level), ...cfg }, loadout(p), p.level, p.rounds);
// result comes from sim.result(). A failed level pays too, and is played again.
export function finishLevel(p, result) { if (result.round !== p.rounds) return p; const q = copy(p); q.rounds++; q.money += result.pay.total; if (result.passed) q.level = Math.max(q.level, result.level + 1); return q; }
// storage. Falls back to memory where the browser blocks it.
export function clean(raw) { // repairs anything a saved file can hold
  const p = newPlayer(); if (!raw || typeof raw !== 'object' || raw.v !== 1) return p;
  p.money = whole(raw.money, 0, 1e9); p.level = whole(raw.level, 1, 999); p.rounds = whole(raw.rounds, 0, 1e9);
  for (const i of ITEMS) { const n = whole(raw.owned?.[i.id], 0, maxLevel(i.id)); if (n) p.owned[i.id] = n; }
  // Saves from before Attacks: the old jump slam was a jump and its attack in one, the Buster Sword came with a combo, and Run faster is paid back.
  const early = !(raw.rev >= REV) && (p.owned.dash && !p.owned.combo || whole(raw.owned?.run, 0, RUN.length) || ITEMS.some(i => i.branch !== FIRST && !i.free && p.owned[i.id])); // nobody gets these without every attack now
  if (p.owned.slam) for (const id of ATTACKS) p.owned[id] = 1; if (p.owned.dash || p.owned.buster) p.owned.combo = 1;
  if (early && missing(p).length) p.level = Math.min(p.level, EASED); // once: the new player has rev, so a level won later stays
  for (let i = whole(raw.owned?.run, 0, RUN.length); i > 0; i--) p.money += RUN[i - 1];
  for (const i of ITEMS) if (i.options && p.owned[i.id]) { const ok = i.options.map(o => o.id), had = Array.isArray(raw.picks?.[i.id]) ? raw.picks[i.id] : []; p.picks[i.id] = Array.from({ length: p.owned[i.id] }, (_, k) => ok.includes(had[k]) ? had[k] : ok[0]); }
  if (Array.isArray(raw.slots)) p.slots = Array.from({ length: SLOTS }, (_, k) => { const id = raw.slots[k]; return typeof id === 'string' && isWeapon(id) && p.owned[id] && raw.slots.indexOf(id) === k ? id : null; });
  return p;
}
let memory = null;
// localStorage itself throws when the browser blocks it, so it is read inside the try
export function load(store) { try { store ??= globalThis.localStorage; return clean(JSON.parse(store.getItem(KEY)) ?? memory); } catch { return clean(memory); } }
export function save(p, store) { memory = p; try { store ??= globalThis.localStorage; store.setItem(KEY, JSON.stringify(p)); return true; } catch { return false; } }
export function erase(store) { memory = null; try { store ??= globalThis.localStorage; store.removeItem(KEY); } catch {} return newPlayer(); }
