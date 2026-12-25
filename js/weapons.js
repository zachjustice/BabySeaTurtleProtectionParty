// What each weapon does. sim.arms owns the weapon in hand.
// moves(): the swat and heavy numbers the rules and the animation both read.
export class Arms {
  constructor(sim, weapons) { this.sim = sim; this.list = weapons.map(w => ({ ...w, cool: 0, wait: 0, range: 2.15, area: 0 })); this.i = 0; }
  get now() { return this.list[this.i]; }
  // list: { id, level, cool, wait, range, area }. cool: seconds left, 0 is ready. wait: the full wait. range: how far it reaches. area: blast or swing radius.
  pick(i) { if (i === this.i || !this.list[i] || this.sim.ranger.act) return false; this.i = i; this.sim.ranger.hold = -1; this.sim.ranger.next = null; this.sim.emit('equip', { id: this.now.id, slot: i }); return true; }
  moves() { return this.sim.C; }
  // true when it handled the input itself, so the ranger doesn't swing
  use(dt, inp) { return false; }
  // after each swing hit
  struck(f, heavy) {}
  step(dt) { for (const w of this.list) if (w.cool > 0) w.cool = Math.max(0, w.cool - dt); }
}
