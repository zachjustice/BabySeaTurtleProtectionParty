// Things that fly. sim.shoot({...}) adds one. Turtles and the ranger are never hit.
// kind: model slot is 'shot_' + kind. src: item id that gets the credit.
// x y z, yaw, speed. r: size. life: seconds. top: highest enemy it reaches.
// dmg, push, heavy, light, slow, stun: passed to sim.hit().
// flinch: seconds before this shot can stop the same enemy again. In between it only hurts.
// spare: leaves enemies at a snack alone.
// pierce: extra enemies it goes through. bounce: extra enemies it jumps to. blast: { r, dmg, push } on the first hit or at the end.
// again: a bounce may return to enemies it already hit, when no new one is near.
// back: true turns round after `out` seconds, comes home to `owner` (default the ranger) and can hit everyone again.
// home: turn rate in radians a second toward the nearest enemy.
const hyp = Math.hypot, wrap = a => ((a + Math.PI) % 6.283185307 + 6.283185307) % 6.283185307 - Math.PI, clamp = (v, a, b) => Math.min(b, Math.max(a, v));
export function makeShot(sim, o) { const s = { id: sim.shotN++, t: 0, y: 1, speed: 14, r: .15, life: 1.4, top: 4.6, dmg: 1, pierce: 0, bounce: 0, hits: new Set(), ...o }; sim.shots.push(s); sim.emit('fire', { kind: s.kind, src: s.src, x: s.x, y: s.y, z: s.z, yaw: s.yaw }); return s; }
const near = (sim, s, R) => { let best = null, b = R; for (const f of sim.foes) if (!f.safe && !f.dead && !s.hits.has(f) && f.y <= s.top && !(s.spare && sim.powers.eats(f))) { const d = hyp(f.x - s.x, f.z - s.z); if (d < b) { b = d; best = f; } } return best; };
export function blast(sim, x, z, o) { sim.emit('boom', { x, z, r: o.r, src: o.src }); for (const f of [...sim.foes]) if (!f.safe && f.y <= (o.top ?? 4.6) && hyp(f.x - x, f.z - z) < o.r + sim.C[f.kind].r) sim.hit(f, { push: 9, heavy: true, ...o, x, z }); }
export function stepShots(sim, dt) {
  for (const s of sim.shots) {
    s.t += dt; let end = s.t >= s.life;
    if (s.home) { const f = near(sim, s, 9); if (f) s.yaw += clamp(wrap(Math.atan2(f.x - s.x, f.z - s.z) - s.yaw), -s.home * dt, s.home * dt); }
    if (s.back) { const o = s.owner || sim.ranger; if (!s.coming && s.t >= s.out) { s.coming = true; s.hits.clear(); } if (s.coming) { s.yaw = Math.atan2(o.x - s.x, o.z - s.z); end = hyp(o.x - s.x, o.z - s.z) < s.speed * dt + .4 || s.t > s.life * 4; if (end) sim.emit('caught', { src: s.src }); } else end = false; }
    // sweep the step, so fast shots can't jump over anyone
    const vx = Math.sin(s.yaw), vz = Math.cos(s.yaw), L = s.speed * dt; let hit = null, at = L + 1;
    if (!s.dud) for (const f of sim.foes) { if (f.safe || f.dead || s.hits.has(f) || f.y > s.top || s.spare && sim.powers.eats(f)) continue; const dx = f.x - s.x, dz = f.z - s.z, u = clamp(dx * vx + dz * vz, 0, L), R = s.r + sim.C[f.kind].r; if (hyp(dx - vx * u, dz - vz * u) >= R) continue; if (s.pierce === Infinity || s.back) { s.hits.add(f); strike(sim, s, f); } else if (u < at) { at = u; hit = f; } }
    const go = hit ? at : L; s.x += vx * go; s.z += vz * go; const want = hit ? hit.y : near(sim, s, 2.5)?.y; if (want != null) s.y += (Math.max(.5, want + .3) - s.y) * Math.min(1, 10 * dt);
    if (hit) { s.hits.add(hit); if (!s.blast) strike(sim, s, hit); if (s.bounce > 0) { s.bounce--; let f = near(sim, s, 8); if (!f && s.again) { s.hits = new Set([hit]); f = near(sim, s, 8); } if (f) { s.yaw = Math.atan2(f.x - s.x, f.z - s.z); s.life = Math.max(s.life, s.t + .8); } else end = true; } else if (s.pierce > 0) s.pierce--; else end = true; }
    if (end) { s.dead = true; if (s.blast && !s.dud) blast(sim, s.x, s.z, { src: s.src, top: s.top, ...s.blast }); sim.emit('shotend', { kind: s.kind, x: s.x, y: s.y, z: s.z, hit: !!hit }); }
  }
  sim.shots = sim.shots.filter(s => !s.dead);
}
const strike = (sim, s, f) => { let light = s.light; if (s.flinch) { light = sim.t < (f.sure || 0); if (!light) f.sure = sim.t + s.flinch; } sim.hit(f, { dmg: s.dmg, x: s.x - Math.sin(s.yaw) * .5, z: s.z - Math.cos(s.yaw) * .5, push: s.push, heavy: s.heavy, light, slow: s.slow, stun: s.stun, paint: s.kind === 'paint', src: s.src }); };
