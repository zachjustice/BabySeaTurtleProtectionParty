// What happens between levels: result, store, slots, next level. No DOM. Rules live in player.js.
// js/store.js draws this. A new look replaces js/store.js and css/store.css and keeps this file.
import { ITEMS, ITEM, BRANCHES, isWeapon, maxLevel, textFor } from './catalog.js';
import * as P from './player.js';

export function createFlow({ player = P.load(), save = P.save } = {}) {
  let result = null, selected = null, last = null, asking = null, saved = true;
  const commit = p => { if (p !== player) { player = p; saved = save(p); } };
  const firstPick = () => (ITEMS.find(i => ['buy', 'option'].includes(item(i.id).state)) || ITEMS.find(i => !i.free)).id;

  // state: 'buy', 'option' (buy with one of options), 'short' (by short), 'locked' (needs lists what is missing), 'complete'.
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

  return {
    get player() { return player; },
    set player(p) { player = p; last = asking = null; }, // tests only: nothing is saved
    get result() { return result; },
    get saved() { return saved; }, // false when the browser won't keep the save
    get retry() { return !!result && !result.passed && result.level === player.level; },
    get canStart() { return player.slots.some(Boolean); },
    get selected() { return selected ??= firstPick(); },
    get lastBuy() { return last && { id: last.id, name: ITEM[last.id].name, price: last.price }; },
    get slots() { return player.slots.map((id, slot) => ({ slot, id, name: id && ITEM[id].name, level: id ? P.owned(player, id) : 0, max: id ? maxLevel(id) : 0 })); },
    // "Equip this new weapon?" or null. free is the slot it would go in, -1 when all are full: then ask which one comes out.
    get question() { return asking && { id: asking, name: ITEM[asking].name, free: P.freeSlot(player) }; },
    item,
    branches: () => BRANCHES.map(b => ({ ...b, items: ITEMS.filter(i => i.branch === b.id).map(i => item(i.id)) })),
    weapons: () => ITEMS.filter(i => isWeapon(i.id) && P.owned(player, i.id)).map(i => item(i.id)),

    // a level ended. Returns false if this result was already paid.
    finish(r) { const before = player; result = r; last = asking = null; selected = null; commit(P.finishLevel(player, r)); return player !== before; },
    select(id) { if (Object.hasOwn(ITEM, id)) selected = id; },
    // same answer as buy() in player.js, without the player
    buy(id, option) {
      const before = player, had = P.owned(player, id), { player: after, ...answer } = P.buy(player, id, option); if (!answer.ok) return answer;
      commit(after); selected = id; last = { id, price: answer.price, before }; if (isWeapon(id) && !had) asking = id; return answer;
    },
    // takes back the last purchase, and any slot changes since
    undo() { if (!last) return false; const { id, before } = last; last = null; commit(before); selected = id; if (asking && !P.owned(player, asking)) asking = null; return true; },
    // out: id of the weapon that is no longer equipped, or null. moved: another weapon changed slot.
    equip(id, slot) {
      const old = player.slots, next = P.equip(player, id, slot); if (next === player) return { ok: false };
      commit(next); if (player.slots.includes(asking)) asking = null;
      return { ok: true, id, slot, out: old[slot] && !player.slots.includes(old[slot]) ? old[slot] : null, moved: old[slot] && old[slot] !== id && player.slots.includes(old[slot]) ? old[slot] : null };
    },
    skip() { asking = null; }, // "Not now"
    // the player to start the next level with. No undo after this.
    start() { last = asking = null; return player; },
  };
}
