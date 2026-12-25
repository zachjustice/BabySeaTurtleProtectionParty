// Effects for weapons and powers: blasts, paint, stun stars, dash lines, flames, the wave and the water jet.
// Everything is made once and reused. puff() and ringAt() come from js/view.js.
import * as THREE from '../lib/three.module.min.js';
import { mergeGeometries } from '../lib/BufferGeometryUtils.js';
import { GRASS } from './paint.js';
const S = Math.sin, K = Math.cos, PI = Math.PI, clamp = (v, a, b) => Math.min(b, Math.max(a, v)), mix = (a, b, t) => a + (b - a) * t, ease = x => { x = clamp(x, 0, 1); return x * x * (3 - 2 * x); };
const SAND = ['#f1e3c2', '#e6d2a4', '#fbf2dc'], FIRE = ['#fff2b0', '#f7a23b', '#e4572e'], SMOKE = ['#6b6258', '#8d8374', '#b3a995'], SPLASH = ['#ffffff', '#cfe9ee', '#a9d2c6'], PAINTS = ['#e0559a', '#c93f86', '#ff8fc4'];
const rgba = (g, f) => { const P = g.attributes.position, C = new Uint8Array(P.count * 4), c = new THREE.Color(); for (let i = 0; i < P.count; i++) { const [hex, a] = f(P.getX(i), P.getY(i), P.getZ(i), i), h = c.set(hex).getHex(); C.set([h >> 16, h >> 8 & 255, h & 255, a], i * 4); } g.setAttribute('color', new THREE.BufferAttribute(C, 4, true)); return g; };
const starShape = (n, R, r) => { const s = new THREE.Shape(); for (let i = 0; i < n * 2; i++) { const a = i * PI / n + PI / 2, q = i % 2 ? r : R; s[i ? 'lineTo' : 'moveTo'](K(a) * q, S(a) * q); } return new THREE.ShapeGeometry(s); };
// how each weapon's swing looks: colour of the arc, inner glow, width
export const SWING = { broom: ['#fffaf0', null, 1], shovel: ['#f2f7f4', null, 1], hammer: ['#fff1c9', '#ecc05a', 1.1], ninja: ['#eafcff', '#7fdcea', .45], buster: ['#fff4d2', '#ff8a4a', 1.5] };

// The trail of a blade. add() stores where the blade is this frame, draw() joins the last ones.
// Each row runs from the handle to the tip, then on to the real reach. Steps: [part, colour, strength]. Part 1 is the tip, 2 the reach.
const ROWS = [[0, '#fff4d2', 0], [.5, '#fff4d2', .4], [1, '#ffffff', .95], [1, '#ffd48a', .8], [1.5, '#ff9a4e', .55], [1.93, '#ff7a35', .42], [1.93, '#fffaf0', .85], [2, '#fffaf0', .85]];
function createRibbon(scene) {
  const CAP = 40, SUB = 6, M = ROWS.length, N = CAP * SUB + 1, pos = new Float32Array(N * M * 3), col = new Float32Array(N * M * 4), ix = [], c = new THREE.Color(), tone = ROWS.map(r => c.set(r[1]).toArray()), g = new THREE.BufferGeometry();
  for (let i = 0; i < N - 1; i++) for (let j = 0; j < M - 1; j++) { const a = i * M + j, b = a + M; ix.push(a, a + 1, b, a + 1, b + 1, b); } g.setIndex(ix); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.BufferAttribute(col, 4));
  const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, depthWrite: false, side: THREE.DoubleSide })); m.frustumCulled = false; m.visible = false; m.renderOrder = 4; scene.add(m);
  // v: angle, distance and height of the handle and the tip, seen from the ranger at x, z. Arcs stay round between frames that way.
  const L = Array.from({ length: CAP }, () => ({ v: new Float32Array(6), t: -9, life: 1, act: null, reach: 0, x: 0, z: 0 })), P = new Float32Array(6); let head = 0, n = 0; const at = i => L[(head - n + i + CAP * 2) % CAP], turn = d => d - 2 * PI * Math.round(d / (2 * PI));
  const near = (a, b, k) => k % 3 ? b.v[k] - a.v[k] : turn(b.v[k] - a.v[k]);
  const row = (r, o, v, age, cx, cz, ground) => { // one row across the trail
    const x0 = cx + S(v[0]) * v[1], z0 = cz + K(v[0]) * v[1], x1 = cx + S(v[3]) * v[4], z1 = cz + K(v[3]) * v[4], dx = x1 - x0, dy = v[5] - v[2], dz = z1 - z0, f = 1 - age ** 1.6, more = clamp((o.reach - v[4]) / (Math.hypot(dx, dz) || 1), 0, .85) * mix(1, .35, age), in0 = mix(.3, .97, age ** .8), floor = ground(x1, z1) + .07;
    for (let j = 0; j < M; j++) { const k = ROWS[j][0], q = k <= 1 ? mix(in0, 1, k) : 1 + more * (k - 1), i = (r * M + j) * 3, c = (r * M + j) * 4; pos[i] = x0 + dx * q; pos[i + 1] = Math.max(v[2] + dy * q, floor); pos[i + 2] = z0 + dz * q; col[c] = tone[j][0]; col[c + 1] = tone[j][1]; col[c + 2] = tone[j][2]; col[c + 3] = ROWS[j][2] * f; }
  };
  const hide = r => { for (let j = 0; j < M; j++) col[(r * M + j) * 4 + 3] = 0; };
  return {
    add(a, b, t, life, act, reach, x, z) { const o = L[head]; head = (head + 1) % CAP; n = Math.min(CAP, n + 1); o.v[0] = Math.atan2(a.x - x, a.z - z); o.v[1] = Math.hypot(a.x - x, a.z - z); o.v[2] = a.y; o.v[3] = Math.atan2(b.x - x, b.z - z); o.v[4] = Math.hypot(b.x - x, b.z - z); o.v[5] = b.y; o.t = t; o.life = life; o.act = act; o.reach = reach; o.x = x; o.z = z; },
    draw(t, ground) {
      while (n && t - at(0).t > at(0).life) n--; let r = 0; for (let i = 0; i < n - 1; i++) {
        const a = at(i), b = at(i + 1); if (a.act !== b.act) { if (r) hide(r - 1); continue; } const p = i && at(i - 1).act === a.act ? at(i - 1) : null, q = i + 2 < n && at(i + 2).act === a.act ? at(i + 2) : null;
        for (let s = p ? 1 : 0; s <= SUB && r < N; s++) {
          const u = s / SUB, u2 = u * u, u3 = u2 * u; for (let k = 0; k < 6; k++) { const d = near(a, b, k), m0 = p ? (d + near(p, a, k)) / 2 : d, m1 = q ? (d + near(b, q, k)) / 2 : d; P[k] = a.v[k] + (u3 - 2 * u2 + u) * m0 + (3 * u2 - 2 * u3) * d + (u3 - u2) * m1; }
          row(r, a, P, clamp((t - mix(a.t, b.t, u)) / a.life, 0, 1), mix(a.x, b.x, u), mix(a.z, b.z, u), ground); if (!p && !s && r) hide(r); r++;
        }
      }
      m.visible = r > 1; if (r > 1) { g.setDrawRange(0, (r - 1) * (M - 1) * 6); g.attributes.position.needsUpdate = g.attributes.color.needsUpdate = true; }
    },
    clear() { n = 0; m.visible = false; },
  };
}

export function createFx({ scene, cam, ground, puff, ringAt }) {
  const O = new THREE.Object3D(), Z = new THREE.Vector3(0, 0, 1), V = new THREE.Vector3(), basic = o => new THREE.MeshBasicMaterial(o), all = [], alone = [];
  const many = (geo, mat, n, order = 0) => { const m = new THREE.InstancedMesh(geo, mat, n); m.frustumCulled = false; m.count = 0; m.visible = false; m.renderOrder = order; scene.add(m); all.push(m); return m; };
  const show = (m, n) => { m.count = n; m.visible = n > 0; if (n) m.instanceMatrix.needsUpdate = true; }, one = (geo, mat, order = 0) => { const m = new THREE.Mesh(geo, mat); m.visible = false; m.renderOrder = order; m.frustumCulled = false; scene.add(m); alone.push(m); return m; };
  // blasts
  const blob = new THREE.IcosahedronGeometry(1, 2), booms = [0, 1, 2, 3].map(() => ({ life: 0, max: 1, r: 1, x: 0, y: 0, z: 0, big: false, a: one(blob, basic({ color: '#e4572e', transparent: true, depthWrite: false }), 4), b: one(blob, basic({ color: '#f7a23b', transparent: true, depthWrite: false }), 5), c: one(blob, basic({ color: '#fff6dc', transparent: true, depthWrite: false }), 6) }));
  // paint on the sand
  const SPLATS = 40, splatG = mergeGeometries([[0, 0, 1], [.95, .3, .42], [-.8, .62, .36], [-.35, -.98, .4], [.6, -.86, .28], [1.5, .1, .16], [-1.35, -.3, .18]].map(([x, z, r], i) => new THREE.CircleGeometry(r, 14).rotateX(-PI / 2).translate(x, i * .0004, z))), splatM = many(splatG, basic({ color: '#e0559a' }), SPLATS, 3), splats = Array.from({ length: SPLATS }, () => ({ t: 0, x: 0, z: 0, r: 0, a: 0 })); let si = 0;
  // stars over stunned enemies
  const starM = many(starShape(5, .17, .075), basic({ color: '#ffd23f', side: THREE.DoubleSide }), 48, 7), backM = many(starShape(5, .235, .11), basic({ color: '#7a4a12', side: THREE.DoubleSide }), 48, 6);
  // muzzle flashes, dash lines, flames
  const popM = many(starShape(7, .3, .12), basic({ color: '#fff2b0', depthTest: false }), 12, 9), pops = Array.from({ length: 12 }, () => ({ t: 0, x: 0, y: 0, z: 0, k: 1 })); let pi = 0;
  const lineM = many(new THREE.BoxGeometry(.045, .045, 1), basic({ color: '#fffaf0', transparent: true, opacity: .8, depthWrite: false }), 36, 5), lines = Array.from({ length: 36 }, () => ({ t: 0, x: 0, y: 0, z: 0, yaw: 0, l: 1 })); let li = 0;
  const flameG = rgba(mergeGeometries([new THREE.ConeGeometry(1, 1, 8).rotateX(PI / 2).translate(0, 0, .5).toNonIndexed(), new THREE.ConeGeometry(.55, .62, 7).rotateX(PI / 2).translate(0, .12, .3).toNonIndexed()]), (x, y, z, i) => [i < 48 ? '#f7923b' : '#fff2b0', 0]), flameM = many(flameG, basic({ vertexColors: true }), 32, 4); let flames = 0;
  // cracks where a slam lands
  const cracks = [0, 1].map(() => { const m = one(starShape(13, 1, .5).rotateX(-PI / 2), basic({ color: '#c6a368', transparent: true, depthWrite: false }), 3); m.t = 0; return m; });
  // wave: a wall across the beach, curling toward -x
  const WZ = 15, prof = [[1.9, 0], [1.25, .9], [.7, 1.9], [.3, 2.8], [-.15, 3.35], [-.75, 3.6], [-1.3, 3.35], [-1.55, 2.85], [-1.2, 3.02], [-.7, 2.95], [-.3, 2.4], [-.12, 1.6], [-.2, .8], [-.55, 0]], NZ = 26, wg = new THREE.BufferGeometry(); { const p = [], ix = [], m = prof.length; for (let j = 0; j <= NZ; j++) { const z = mix(-WZ, WZ, j / NZ), b = (j / NZ - .5) ** 2 * 5, q = 1 + .09 * S(j * 1.7) - (j / NZ - .5) ** 2 * .7; prof.forEach(([x, y]) => p.push(x * q + b + .1 * S(j * 2.3), y * q, z)); if (j < NZ) for (let i = 0; i < m - 1; i++) { const a = j * m + i, c = a + m; ix.push(a, a + 1, c, a + 1, c + 1, c); } } wg.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); wg.setIndex(ix); wg.computeVertexNormals(); rgba(wg, (x, y, z, i) => { const k = i % prof.length, j = i / prof.length | 0; return k >= 5 && k <= 8 ? ['#ffffff', 90] : k === 4 || k === 9 ? ['#bfe4e4', 130] : k === 13 || k === 0 ? ['#e9f6f3', 120] : (j % 3 ? ['#3f9aa3', 150] : ['#5fb6b8', 150]); }); }
  const wave = one(wg, GRASS), foamM = many(new THREE.IcosahedronGeometry(1, 1), basic({ color: '#ffffff' }), 90); let waveX = null, wayX = -1;
  // water jet
  const tube = new THREE.CylinderGeometry(1, .7, 1, 12, 1, true).rotateX(PI / 2).translate(0, 0, .5), jetA = one(tube, basic({ color: '#7cc8d4', transparent: true, opacity: .75, depthWrite: false, side: THREE.DoubleSide }), 4), jetB = one(tube, basic({ color: '#f2fdff', transparent: true, opacity: .9, depthWrite: false }), 5);
  const ribbon = createRibbon(scene); let sprayT = 0, jetY = 0;
  const fx = {
    ribbon,
    // at: position. dir: which way it blows. Call once a frame while it burns.
    flame(at, dir, r, l) { if (flames >= 32) return; const j = .8 + Math.random() * .4; O.position.copy(at); O.quaternion.setFromUnitVectors(Z, dir); O.scale.set(r, r, l * j); O.updateMatrix(); flameM.setMatrixAt(flames++, O.matrix); },
    flash(x, y, z, k = 1) { const p = pops[pi = (pi + 1) % pops.length]; p.t = .06; p.x = x; p.y = y; p.z = z; p.k = k; },
    streak(x, y, z, yaw, l) { const s = lines[li = (li + 1) % lines.length]; s.t = .22; s.x = x; s.y = y; s.z = z; s.yaw = yaw; s.l = l; },
    splat(x, z, r) { const s = splats[si = (si + 1) % SPLATS]; s.t = 5; s.x = x; s.z = z; s.r = r * (.8 + Math.random() * .4); s.a = Math.random() * 6; },
    boom(x, z, r, src) {
      const b = booms.find(q => q.life <= 0) || booms[0], big = src !== 'fireball', y = ground(x, z); Object.assign(b, { life: big ? .42 : .34, max: big ? .42 : .34, r, x, y: y + .35, z, big }); b.a.material.color.set(big ? '#5b4a40' : '#e4572e'); ringAt(x, y + .06, z, r, big ? .45 : .35, big ? '#fff6dc' : '#ffb35c');
      puff(x, y + .3, z, big ? 20 : 12, { sp: big ? r * 2.4 : r * 1.8, up: big ? 4 : 2.6, g: 6, r: .12, life: .6, c: FIRE }); if (big) puff(x, y + .5, z, 16, { sp: r * 1.1, up: 2, g: -.8, r: .28, life: 1, c: SMOKE });
    },
    horn(x, z, r) { const y = ground(x, z); for (const [q, l] of [[1, .32], [.92, .44], [.8, .56]]) ringAt(x, y + .5 + q * .3, z, r * q, l, q < .9 ? '#ecc05a' : '#fffaf0'); ringAt(x, y + .05, z, r, .5, '#c14d38'); },
    crack(x, z, r) { const c = cracks[0].t <= cracks[1].t ? cracks[0] : cracks[1]; c.t = 1.4; c.position.set(x, ground(x, z) + .03, z); c.rotation.y = Math.random() * 6; c.scale.set(r * .62, 1, r * .62); },
    dust: (x, z, n, k = 1) => puff(x, ground(x, z) + .06, z, n, { sp: 1.5 * k, up: 1 * k, r: .07 * k, life: .4, c: SAND }),
    paint: (x, y, z, n) => puff(x, y, z, n, { sp: 2.2, up: 1.8, r: .06, life: .45, c: PAINTS }), water: (x, y, z, n, k = 1) => puff(x, y, z, n, { sp: 3 * k, up: 3 * k, r: .13 * k, life: .6, c: SPLASH }),
    reset() { ribbon.clear(); for (const b of booms) { b.life = 0; b.a.visible = b.b.visible = b.c.visible = false; } for (const L of [splats, pops, lines]) for (const q of L) q.t = 0; for (const c of cracks) { c.t = 0; c.visible = false; } waveX = null; },
    // foes: [x, y of the head, z] for every stunned one, three numbers each
    step(s, dt, time, stunned, count, mouth) {
      for (const b of booms) if (b.life > 0) { b.life -= dt; const u = 1 - Math.max(0, b.life) / b.max, on = b.life > 0, k = b.r * ease(Math.min(1, u * 2.6 + .25)); b.a.visible = b.b.visible = b.c.visible = on; for (const [m, q, end] of [[b.a, .95, .72], [b.b, .8, .66], [b.c, .55, .45]]) { m.position.set(b.x, b.y + k * .22, b.z); m.scale.set(k * q, k * q * .72, k * q); m.rotation.y = u * 2; m.material.opacity = (m === b.a ? .75 : 1) * (1 - ease((u - end * .35) / (end * .65))); } }
      let n = 0; for (const q of splats) if (q.t > 0) { q.t -= dt; const k = q.r * Math.min(1, (5 - q.t) * 9 + .3) * ease(Math.max(0, q.t) / .8); O.position.set(q.x, ground(q.x, q.z) + .025, q.z); O.rotation.set(0, q.a, 0); O.scale.set(k, 1, k); O.updateMatrix(); splatM.setMatrixAt(n++, O.matrix); } show(splatM, n);
      n = 0; for (let i = 0; i < count && n < 48; i++) for (let j = 0; j < 3; j++) { const a = time * 4.2 + j * PI * 2 / 3; O.position.set(stunned[i * 3] + K(a) * .42, stunned[i * 3 + 1] + .05 * S(time * 6 + j), stunned[i * 3 + 2] + S(a) * .42); O.quaternion.copy(cam.quaternion); O.rotateZ(time * 3 + j); O.scale.setScalar(1); O.updateMatrix(); starM.setMatrixAt(n, O.matrix); O.translateZ(-.012); O.updateMatrix(); backM.setMatrixAt(n++, O.matrix); } show(starM, n); show(backM, n);
      n = 0; for (const q of pops) if (q.t > 0) { q.t -= dt; O.position.set(q.x, q.y, q.z); O.quaternion.copy(cam.quaternion); O.rotateZ(q.x * 9 + time * 40); O.scale.setScalar(q.k * (.6 + q.t * 9)); O.updateMatrix(); popM.setMatrixAt(n++, O.matrix); } show(popM, n);
      n = 0; for (const q of lines) if (q.t > 0) { q.t -= dt; const u = Math.max(0, q.t) / .22; O.position.set(q.x, q.y, q.z); O.rotation.set(0, q.yaw, 0); O.scale.set(u, u, q.l * u); O.updateMatrix(); lineM.setMatrixAt(n++, O.matrix); } show(lineM, n);
      show(flameM, flames); flames = 0;
      for (const c of cracks) if (c.t > 0) { c.t -= dt; c.visible = c.t > 0; c.material.opacity = .8 * ease(Math.max(0, c.t) / .7); }
      const g = s.powers?.god, wx = g?.state === 'tsunami' && Number.isFinite(g.wave) ? g.wave : null; if (wx != null) {
        if (waveX != null && Math.abs(wx - waveX) > 1e-4) wayX = Math.sign(wx - waveX); waveX = wx; const grow = clamp((g.t ?? 1) / .5, .15, 1) * (1 + .03 * S(time * 6)); wave.visible = true; wave.position.set(wx, ground(wx, 0) - .15, 0); wave.scale.set(-wayX, grow, 1); n = 0;
        for (let i = 0; i < 90; i++) { const top = i % 2, f = i / 89, z = mix(-WZ, WZ, f), b = (f - .5) ** 2 * 5, q = 1 - (f - .5) ** 2 * .7, w = S(time * 7 + i * 2.1), k = (top ? .2 : .26) * (1 + .3 * w); O.position.set(wx - wayX * ((top ? -1.45 * q : -.7) + b + .1 * w), ground(wx, z) + (top ? 3.05 * q * grow : .12), z); O.rotation.set(i, time * 2 + i, 0); O.scale.setScalar(k); O.updateMatrix(); foamM.setMatrixAt(n++, O.matrix); } show(foamM, n);
        if (Math.random() < dt * 50) fx.water(wx + wayX * 1, .3, (Math.random() - .5) * 20, 3, .9);
      } else { waveX = null; wave.visible = false; show(foamM, 0); }
      const jet = g?.state === 'water' && g.aim && mouth; jetA.visible = jetB.visible = !!jet; if (jet) {
        const [ax, az] = g.aim, gy = ground(ax, az); if (g.foe) jetY += ((g.foe.y || 0) + (g.foe.kind === 'gull' ? 0 : .7) - jetY) * (1 - Math.exp(-16 * dt)); const ay = gy + jetY; V.set(ax - mouth[0], ay - mouth[1], az - mouth[2]); const L = V.length(); V.divideScalar(L || 1); for (const [m, r] of [[jetA, .46], [jetB, .24]]) { m.position.set(mouth[0], mouth[1], mouth[2]); m.quaternion.setFromUnitVectors(Z, V); const w = r * (1 + .12 * S(time * 31 + r * 20)); m.scale.set(w, w, L); }
        if (Math.random() < dt * 60) fx.water(ax, ay + .2, az, 5, 1.1); sprayT -= dt; if (sprayT <= 0) { sprayT = .14; ringAt(ax, (jetY < 1.2 ? gy : ay) + .06, az, 1.7, .4, '#e9f6f3'); }
      } else jetY = 0;
      for (const m of alone) if (m.visible) m.updateMatrixWorld(true);
    },
    warm(on) { for (const m of all) { m.count = on ? 1 : 0; m.visible = false; } },
  };
  return fx;
}
