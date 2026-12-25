// Everything that applies by itself: legs, turtles, beach, demons, the god and the mecha.
export class Powers {
  constructor(sim, powers, demons) {
    this.sim = sim; this.own = powers; this.demons = []; this.traps = []; this.picks = demons;
    // ready ones have cool 0. on: seconds left while active. The screen draws one dial for each.
    // { dash: { cool, wait, on } }
    this.dials = {};
    // null, or { state: 'arrive'|'wait'|'tsunami'|'water'|'leave', t, dur, x, z, aim: [x, z], wave: x of the wave front }
    this.god = null;
    // null, or { state: 'start'|'on'|'out', t, dur, x, z, y, yaw, aim, vx, vz, gun, rocketT }. Replaces the ranger on screen.
    this.mecha = null;
  }
  lv(id) { return this.own[id] || 0; }
  begin() {} // the level is set up, nothing has moved
  turtlePace(t) { return 1; } // crawl speed
  foePace(f) { return 1; } // how fast time runs for an enemy
  move(dt, inp) { return false; } // true when it moved the ranger itself
  use(dt, inp) { return false; } // true when it took over the attack buttons
  step(dt, inp) {}
  bonus(saved) { return 0; } // live-stream money
}
