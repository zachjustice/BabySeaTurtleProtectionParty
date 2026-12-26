// What happens between levels: result, store, slots, next level. No DOM. Rules live in player.js.
// js/store.js draws this. A new look replaces js/store.js and css/store.css and keeps this file.
import { ITEMS, ITEM, BRANCHES, ATTACKS, isWeapon, maxLevel, textFor } from './catalog.js';
import * as P from './player.js';

// changed(): the player or the equip question is new
export function createFlow({ load = P.load, save = P.save, player = load(), changed = () => {} } = {}) {
  let result = null, selected = null, last = null, asking = null, saved = true, playing = false;
  // Two tabs share one save, and the save is always right. Every change reads it first, so nothing another tab earned or bought is written over.
  // In a level the player stays as it was at the start. finish() then adds the pay to whatever is saved by that time.
  const onDisk = () => JSON.stringify(load()); let seen = onDisk();
  const commit = p => { if (p !== player) { player = p; saved = save(p); seen = onDisk(); changed(); } };
  // true when another tab changed the save. Undo and the equip question belonged to the old player, so they go.
  const sync = () => { if (playing) return false; const now = onDisk(); if (now === seen) return false; seen = now; player = JSON.parse(now); last = asking = null; changed(); return true; };
  const firstPick = () => (ITEMS.find(i => ['buy', 'option'].includes(item(i.id).state)) || ITEMS.find(i => !i.free)).id;

  // state: 'buy', 'option' (buy with one of options), 'short' (by short), 'locked' (needs lists what is missing), 'closed' (needs lists the attacks that open its board), 'complete'.
  // level is what the player has, 0 for none. text is that level's, nextText is what the next one gives. slot is -1 when not equipped.
  function item(id) {
    const it = ITEM[id], level = P.owned(player, id), max = maxLevel(id), can = P.canBuy(player, id), complete = can.why === 'max';
    return {
      id, name: it.name, branch: it.branch, weapon: isWeapon(id), key: it.key || null, level, max,
      state: can.ok ? 'buy' : complete ? 'complete' : can.why === 'money' ? 'short' : can.why,
      price: complete ? null : can.price, short: can.short || 0, needs: (can.needs || []).map(n => ({ id: n, name: ITEM[n].name })),
      text: level ? textFor(id, level) : null, nextText: complete ? null : textFor(id, level + 1),
      options: it.options || null, picks: (player.picks[id] || []).map(k => it.options.find(o => o.id === k).name), slot: player.slots.indexOf(id),
    };
  }

  // Leaving the question without an answer: the weapon goes on the free hook. With all hooks full the three stay.
  function settle() {
    const id = asking, slot = P.freeSlot(player); asking = null; if (!id || slot < 0) return null;
    commit(P.equip(player, id, slot)); return { id, slot };
  }

  return {
    get player() { return player; },
    set player(p) { player = p; last = asking = null; }, // tests only: nothing is saved
    get result() { return result; },
    get saved() { return saved; }, // false when the browser won't keep the save
    get retry() { return !!result && !result.passed && result.level === player.level; },
    get bare() { return !player.slots.some(Boolean); }, // no weapon equipped: the level starts with the broom
    get selected() { return selected ??= firstPick(); },
    get lastBuy() { return last && { id: last.id, name: ITEM[last.id].name, price: last.price }; },
    get slots() { return player.slots.map((id, slot) => ({ slot, id, name: id && ITEM[id].name, level: id ? P.owned(player, id) : 0, max: id ? maxLevel(id) : 0 })); },
    // "Equip this new weapon?" or null. free is the slot it would go in, -1 when all are full: then ask which one comes out.
    get question() { return asking && { id: asking, name: ITEM[asking].name, free: P.freeSlot(player) }; },
    // The attacks open every other board. have: how many of them are owned.
    get gate() { const have = ATTACKS.map(id => P.owned(player, id) > 0); return { open: !P.missing(player).length, attacks: have, have: have.filter(Boolean).length }; },
    item, sync,
    branches: () => BRANCHES.map(b => ({ ...b, open: P.isOpen(player, b.id), items: ITEMS.filter(i => i.branch === b.id).map(i => item(i.id)) })),
    weapons: () => ITEMS.filter(i => isWeapon(i.id) && P.owned(player, i.id)).map(i => item(i.id)),

    // a level ended. Returns false if this result was already paid.
    finish(r) {
      const unpaid = r.round === player.rounds; playing = false; sync(); result = r; last = asking = null; selected = null;
      if (unpaid) commit(P.finishLevel(player, { ...r, round: player.rounds })); return unpaid;
    },
    select(id) { if (Object.hasOwn(ITEM, id)) selected = id; },
    // same answer as buy() in player.js, without the player
    buy(id, option) {
      sync(); if (P.canBuy(player, id, option).ok) settle(); const before = player, had = P.owned(player, id), { player: after, ...answer } = P.buy(player, id, option); if (!answer.ok) return answer;
      commit(after); selected = id; last = { id, price: answer.price, before, out: null }; if (isWeapon(id) && !had) { asking = id; changed(); } return answer;
    },
    // Takes back the last purchase. Later slot changes stay. A weapon that is no longer owned comes out, and the one it replaced goes back in.
    undo() {
      sync(); if (!last) return false; const { id, before, out } = last, now = player.slots; last = null;
      commit({ ...before, slots: P.owned(before, id) ? now : now.map((w, k) => w !== id ? w : out?.slot === k && !now.includes(out.id) ? out.id : null) }); selected = id; if (asking && !P.owned(player, asking)) asking = null; return true;
    },
    // out: id of the weapon that is no longer equipped, or null. moved: another weapon changed slot.
    equip(id, slot) {
      sync(); const old = player.slots, next = P.equip(player, id, slot); if (next === player) return { ok: false };
      commit(next); if (player.slots.includes(asking)) asking = null;
      const out = old[slot] && !player.slots.includes(old[slot]) ? old[slot] : null; if (out && last?.id === id) last.out = { id: out, slot };
      return { ok: true, id, slot, out, moved: old[slot] && old[slot] !== id && player.slots.includes(old[slot]) ? old[slot] : null };
    },
    skip() { asking = null; }, // "Not now": the weapon stays off
    leave() { sync(); return settle(); }, // going on to something else. Returns { id, slot } when a weapon was hung up, or null.
    // the player to start the next level with. No undo after this.
    start() { sync(); settle(); playing = true; last = asking = null; return player; },
  };
}
