// Demons, the turtle god and the mecha. Numbers are POWERS in js/powers.js. P is sim.powers.
import { POWERS, clamp, turn, live } from './powers.js';
const hyp = Math.hypot, away = (x, z, f) => hyp(f.x - x, f.z - z), eating = f => f.state === 'lure' || f.state === 'eat', prey = f => live(f) && !eating(f), smooth = u => u * u * (3 - 2 * u);
// demons
export const makeDemons = P => Array.from({ length: P.lv('demon') }, (_, i) => { const type = POWERS.demon[P.picks?.[i]]?.speed ? P.picks[i] : 'melee', p = P.sim.ranger; return { id: i, type, x: p.x - 1.2, y: type === 'flying' ? POWERS.demon.flying.hover : 0, z: p.z + [1.3, -1.3, 0][i % 3], yaw: Math.PI / 2, vx: 0, vz: 0, state: 'follow', t: 0, wait: 0, foe: null, hit: false }; });
export function stepDemons(P, dt) { for (const d of P.demons) stepDemon(P, d, dt); }
function choose(P, d, D) { // whoever holds a turtle first, then the closest nobody else is on. Never one at a snack: that would end its meal
  let best = null, b = 1e9; for (const f of P.sim.foes) if (prey(f) && (f.y <= D.top || f === d.foe) && Math.abs(f.z) < 9 && (f === d.foe || away(P.sim.ranger.x, P.sim.ranger.z, f) < POWERS.demon.leash)) { const v = away(d.x, d.z, f) - (f.held ? 8 : 0) - (d.type === 'flying' && f.kind === 'gull' ? 6 : 0) + (P.demons.some(o => o !== d && o.foe === f) ? 4 : 0) - (f === d.foe ? 1.5 : 0); if (v < b) { b = v; best = f; } } return best;
}
function stepDemon(P, d, dt) {
  const s = P.sim, D = POWERS.demon[d.type], fly = d.type === 'flying', dmg = D.dmg[P.lv('demon') - 1]; d.t += dt; d.wait = Math.max(0, d.wait - dt); let f = d.foe, gx, gz, sp = D.speed, y = fly ? D.hover : 0, face = null;
  if (d.state === 'attack') {
    gx = d.x; gz = d.z; if (f && prey(f)) { face = f; if (fly) { gx = f.x; gz = f.z; y = f.y + .3; } }
    if (!d.hit && d.t >= D.hit) { d.hit = true; if (f && prey(f)) { if (D.shot) s.shoot({ kind: 'demon', src: 'demon', x: d.x, z: d.z, y: 1, yaw: Math.atan2(f.x - d.x, f.z - d.z), speed: D.shot, r: .2, life: 1.2, home: 2, spare: true, dmg, push: D.push }); else if (away(d.x, d.z, f) < D.near + .7 && f.y <= D.top) s.hit(f, { dmg, push: D.push, x: d.x, z: d.z, src: 'demon' }); } }
    if (d.t >= D.time) { d.state = 'chase'; d.t = 0; d.wait = D.wait; }
  } else {
    f = d.foe = choose(P, d, D); const st = f ? 'chase' : 'follow'; if (d.state !== st) { d.state = st; d.t = 0; }
    if (f) { const r = away(d.x, d.z, f), k = D.back && r < D.back ? -1 : r > D.near * .85 ? 1 : 0; face = f; gx = d.x + (f.x - d.x) * k; gz = d.z + (f.z - d.z) * k; if (fly && r < 2.5 && !d.wait) y = f.y + .3; if (r < D.near && !d.wait && (!fly || Math.abs(d.y - f.y) < 1.3)) { d.state = 'attack'; d.t = 0; d.hit = false; } }
    else { const p = s.ranger, a = 2.2 + d.id * 1.1, r = P.mecha ? 2.9 : 1.7; gx = p.x + Math.cos(a) * r; gz = p.z + Math.sin(a) * r; } // further out from the mecha, clear of its legs
  }
  const dx = gx - d.x, dz = gz - d.z, L = hyp(dx, dz), v = L > .15 ? Math.min(sp, L * 5) : 0, k = 1 - Math.exp(-9 * dt); d.vx += ((L ? dx / L : 0) * v - d.vx) * k; d.vz += ((L ? dz / L : 0) * v - d.vz) * k;
  for (const o of P.demons) if (o !== d) { const ax = d.x - o.x, az = d.z - o.z, r = hyp(ax, az); if (r < .9) { d.vx += (r > .01 ? ax / r : 1) * (.9 - r) * 20 * dt; d.vz += (r > .01 ? az / r : 0) * (.9 - r) * 20 * dt; } }
  const nx = d.x + d.vx * dt, nz = d.z + d.vz * dt; if (fly) { const B = s.C.bounds; d.x = clamp(nx, B.x0, B.x1); d.z = clamp(nz, B.z0 - 1.5, B.z1 + 1.5); } else { const [x, z] = d.way || P.stand(nx, nz), q = hyp(x - d.x, z - d.z), k = q ? Math.min(1, 9 * dt / q) : 1; d.x += (x - d.x) * k; d.z += (z - d.z) * k; d.way = k < 1 ? [x, z] : null; } // way: at the beach edge the free spot can be across a solid thing. Go there at 9 m/s, not at once
  d.y += (y - d.y) * Math.min(1, 8 * dt); if (face) d.yaw = turn(d.yaw, Math.atan2(face.x - d.x, face.z - d.z), 10 * dt); else if (hyp(d.vx, d.vz) > .3) d.yaw = turn(d.yaw, Math.atan2(d.vx, d.vz), 8 * dt);
}
// god. First cast is the tsunami, the next the water gun, and so on.
function godTo(P, state) { const G = POWERS.god, g = P.god; g.state = state; g.t = 0; g.dur = G[state]; P.sim.emit('god', { state }); }
export function castGod(P) { const G = POWERS.god; P.god = { state: 'arrive', t: 0, dur: 0, x: G.x, z: G.z, aim: [-8, 0], aimY: 0, wave: G.wave[0][1], power: P.casts++ % 2 ? 'water' : 'tsunami', done: new Map(), foe: null, next: 0 }; P.spend('god', G.arrive + G.tsunami + G.leave); godTo(P, 'arrive'); }
export function stepGod(P, dt) {
  const s = P.sim, G = POWERS.god, g = P.god, hit = f => { g.done.set(f, (g.done.get(f) || 0) + 1); s.hit(f, { dmg: f.hp, push: G.push, heavy: true, x: g.state === 'water' ? g.x : f.x + 1, z: g.state === 'water' ? g.z : f.z, src: 'god' }); }; g.t += dt;
  if (g.state === 'tsunami') { const was = g.wave; const u = Math.min(1, g.t / g.dur), i = Math.max(1, G.wave.findIndex(w => u <= w[0])), [a, x] = G.wave[i - 1], [b, z] = G.wave[i]; g.wave = x + (z - x) * (u - a) / (b - a); for (const f of [...s.foes]) if (live(f) && !g.done.has(f) && f.x >= g.wave && f.x <= was + .6) hit(f); }
  if (g.state === 'water') { // one enemy after another, danger first
    if (!g.foe || !live(g.foe)) { let b = 1e9; g.foe = null; for (const f of s.foes) if (live(f)) { const v = (Math.abs(f.z) < G.beach ? 0 : 5) - (f.held ? 1 + f.held.danger : 0) + away(...g.aim, f) * .03; if (v < b) { b = v; g.foe = f; } } g.next = G.each; }
    if (g.foe) { const k = Math.min(1, dt / Math.max(dt, g.next)); g.aim[0] += (g.foe.x - g.aim[0]) * k; g.aim[1] += (g.foe.z - g.aim[1]) * k; g.aimY += (g.foe.y - g.aimY) * k; if (g.t < g.dur * G.spout) g.next = Math.max(g.next, G.each); /* no water yet */ else if ((g.next -= dt) <= 1e-6) { hit(g.foe); g.foe = null; } }
  }
  P.dials.god.on = Math.max(0, P.dials.god.on - dt); if (g.t >= g.dur) { if (g.state === 'arrive') godTo(P, g.power); else if (g.state === 'leave') { P.god = null; P.dials.god.on = 0; } else { for (const f of [...s.foes]) if (live(f)) hit(f); s.next = Math.max(s.next, s.t + G.calm); godTo(P, 'leave'); } }
}
// mecha
function mechaTo(P, state) { const m = P.mecha; m.state = state; m.t = 0; m.dur = POWERS.mecha[state]; P.sim.emit('mecha', { state }); }
export function startMecha(P, inp) {
  const s = P.sim, p = s.ranger, d = P.dials.mecha; P.drop(); P.mecha = { state: 'start', t: 0, dur: 0, x: p.x, z: p.z, y: p.y, yaw: p.yaw, aim: [inp.ax, inp.az], vx: 0, vz: 0, gun: -9, rocketT: -9, side: 1, y0: p.y, from: null, to: null };
  p.air = null; p.dashT = 0; p.y = p.vx = p.vz = 0; d.cool = d.wait = POWERS.mecha.wait; d.on = POWERS.mecha.on; mechaTo(P, 'start');
}
export function moveMecha(P, dt, inp) {
  const s = P.sim, M = POWERS.mecha, m = P.mecha, p = s.ranger, B = s.C.bounds; m.t += dt; m.aim[0] = inp.ax; m.aim[1] = inp.az; const u = Math.min(1, m.t / m.dur);
  if (m.state === 'start') { m.y = m.y0 + (M.y - m.y0) * smooth(u); if (u >= 1) mechaTo(P, 'on'); }
  else if (m.state === 'on') {
    const L = hyp(inp.mx, inp.mz), k = 1 - Math.exp(-7 * dt), v = L > .01 ? M.speed / L : 0; m.vx += (inp.mx * v - m.vx) * k; m.vz += (inp.mz * v - m.vz) * k; m.x = clamp(m.x + m.vx * dt, B.x0, B.x1); m.z = clamp(m.z + m.vz * dt, B.z0, B.z1); m.y = M.y; P.dials.mecha.on = Math.max(0, m.dur - m.t);
    if (u >= 1 || s.done) { m.from = [m.x, m.z]; m.to = P.stand(m.x, m.z); m.vx = m.vz = 0; P.dials.mecha.on = 0; mechaTo(P, 'out'); }
  } else { const k = smooth(u); m.x = m.from[0] + (m.to[0] - m.from[0]) * k; m.z = m.from[1] + (m.to[1] - m.from[1]) * k; m.y = M.y * (1 - k); if (u >= 1) P.mecha = null; }
  if (m.state !== 'out' && hyp(inp.ax - m.x, inp.az - m.z) > .3) m.yaw = turn(m.yaw, Math.atan2(inp.ax - m.x, inp.az - m.z), 12 * dt);
  p.x = m.x; p.z = m.z; p.yaw = m.yaw; p.vx = m.vx; p.vz = m.vz;
}
export function fireMecha(P, dt, inp) {
  const s = P.sim, m = P.mecha; if (!m || m.state !== 'on' || !(inp.down || inp.press)) return; const { gun: G, rocket: R } = POWERS.mecha, fx = Math.sin(m.yaw), fz = Math.cos(m.yaw), y = m.y + 1;
  if (s.t - m.gun >= G.every - 1e-6) { m.gun = s.t; m.side = -m.side; const x = m.x + fx * .6 + fz * G.apart * m.side, z = m.z + fz * .6 - fx * G.apart * m.side, d = hyp(m.aim[0] - m.x, m.aim[1] - m.z), aim = d > 1.6 ? Math.atan2(m.aim[0] - x, m.aim[1] - z) : m.yaw; s.shoot({ kind: 'bullet', src: 'mecha', x, z, y, yaw: aim + (s.r2() - .5) * 2 * G.spread, speed: G.speed, life: .6, r: .2, dmg: G.dmg, push: G.push }); }
  if (s.t - m.rocketT >= R.every) { let f = null, b = 13; for (const o of s.foes) if (live(o) && o.y <= 4.6 && !eating(o)) { const d = away(m.x, m.z, o) - (o.held ? 6 : 0); if (d < b) { b = d; f = o; } } if (f) { m.rocketT = s.t; s.shoot({ kind: 'rocket', src: 'mecha', x: m.x, z: m.z, y: y + .6, yaw: Math.atan2(f.x - m.x, f.z - m.z), speed: R.speed, life: 1.3, r: .25, home: 4, blast: { r: R.r, dmg: R.dmg, push: R.push } }); } }
}
