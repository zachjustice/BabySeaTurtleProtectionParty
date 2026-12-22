import { Sim } from './sim.js';
import { createView } from './view.js';
import { sound } from './sound.js';
const $ = id => document.getElementById(id), root = document.body, test = location.hash === '#test', inp = { mx: 0, mz: 0, ax: 0, az: 0, down: false }, keys = new Set(); let sim = new Sim(1), view, mouse = null, play = false, paused = false, slowT = 0, last = 0, seed = 1, ended = false;
const MOVE = { KeyW: [0, -1], ArrowUp: [0, -1], KeyS: [0, 1], ArrowDown: [0, 1], KeyA: [-1, 0], ArrowLeft: [-1, 0], KeyD: [1, 0], ArrowRight: [1, 0] };
const mode = m => { root.dataset.mode = m; };

// ---- hatchling row ----
const ICON = { sand: '<circle cx="18" cy="18" r="16" fill="#86b993"/><circle cx="12" cy="17" r="3.6" fill="#26252b"/><circle cx="24" cy="17" r="3.6" fill="#26252b"/><path d="M14.5 23.5q3.5 3 7 0" fill="none" stroke="#26352f" stroke-width="1.8" stroke-linecap="round"/>', trouble: '<circle cx="18" cy="18" r="16" fill="#c14d38"/><circle cx="12" cy="16" r="3.6" fill="#fff8e8"/><circle cx="24" cy="16" r="3.6" fill="#fff8e8"/><path d="M13.5 26q4.5-4.500 9 0" fill="none" stroke="#fff8e8" stroke-width="2.2" stroke-linecap="round"/>', stuck: '<circle cx="18" cy="18" r="16" fill="#ecc05a"/><circle cx="12" cy="16" r="3.6" fill="#26252b"/><circle cx="24" cy="16" r="3.6" fill="#26252b"/><path d="M13.5 25h9" fill="none" stroke="#26352f" stroke-width="2.2" stroke-linecap="round"/>', sea: '<circle cx="18" cy="18" r="16" fill="#2f7682"/><path d="M8.5 16q2.800-4.500 6 0M21.500 16q2.800-4.500 6 0" fill="none" stroke="#fffaf0" stroke-width="2.400" stroke-linecap="round"/><path d="M6.500 25q3.800-4 7.600 0t7.600 0t7.600 0" fill="none" stroke="#fffaf0" stroke-width="2.400" stroke-linecap="round"/>', lost: '<circle cx="18" cy="18" r="14.500" fill="none" stroke="#8a7f6b" stroke-width="3" stroke-dasharray="5.500 5"/>' };
let shown = '', pulse = false; function pips() { const S = sim.turtles.map(t => t.state === 'sea' ? 'sea' : t.state === 'lost' ? 'lost' : t.state === 'held' ? 'trouble' : t.state === 'block' ? 'stuck' : 'sand'), O = { sea: 0, trouble: 1, stuck: 2, sand: 3, lost: 4 }, L = S.sort((a, b) => O[a] - O[b]), k = L.join(); if (k === shown) return; shown = k; $('pips').innerHTML = L.map(s => `<svg viewBox="0 0 36 36" aria-hidden="true">${ICON[s]}</svg>`).join(''); if (pulse) { pulse = false; const n = [...$('pips').children].filter((_, i) => L[i] === 'lost')[0]; n?.classList.add('pop'); } $('pips').setAttribute('aria-label', `${sim.saved} in the sea, ${sim.lost} lost, ${12 - sim.saved - sim.lost} on the sand`); }

// ---- short prompts, each shown until it has been done once ----
const did = { move: false, swat: false, heavy: false }; let grabbed = 0, hint = ''; function prompts() { const h = !did.swat && grabbed ? 'Click to swat' : !did.move ? 'WASD to move' : did.swat && !did.heavy && sim.t > 24 && grabbed > 1 && sim.t - (sim.tip ??= sim.t) < 10 ? 'Hold click for a heavy hit' : ''; if (h !== hint) { hint = h; $('hint').textContent = h; $('hint').hidden = !h; } }

function begin() { seed = test ? 1 : (Math.random() * 1e9) | 0; sim = new Sim(seed); view.reset(sim); shown = ''; ended = false; paused = false; play = true; grabbed = 0; inp.down = inp.press = false; keys.clear(); slowT = 0; sound.start(); mode('play'); $('view').focus({ preventScroll: true }); }
function pause(v) { if (!play || ended) return; paused = v; inp.down = inp.press = false; keys.clear(); mode(v ? 'paused' : 'play'); $(v ? 'resume' : 'view').focus({ preventScroll: true }); if (!v) sound.start(); }
function finish() { ended = true; const p = sim.pay(), s = sim.saved; $('score').textContent = `${s} of 12 reached the sea`; $('fed').textContent = '$' + p.federal; $('sta').textContent = '$' + p.state; $('pri').textContent = '$' + p.private; $('tot').textContent = '$' + p.total; $('final').innerHTML = $('pips').innerHTML; mode('end'); $('again').disabled = true; setTimeout(() => { $('again').disabled = false; $('again').focus({ preventScroll: true }); }, 600); }

function tick(dt) { // dt in seconds of real time
  const k = [0, 0]; for (const c of keys) { k[0] += MOVE[c][0]; k[1] += MOVE[c][1]; } const Y = .14; inp.mx = k[0] * Math.cos(Y) + k[1] * Math.sin(Y); inp.mz = k[1] * Math.cos(Y) - k[0] * Math.sin(Y);
  if (mouse) [inp.ax, inp.az] = view.aim(...mouse); let g = dt; if (slowT > 0) { slowT -= dt; g = dt * .06; }
  if (play && !paused) { for (let r = g; r > 1e-6; r -= 1 / 60) sim.step(Math.min(r, 1 / 60), inp); }
  for (const e of sim.ev) { if (e.k === 'done') e.good = sim.saved >= 6; view.event(e); sound.play(e); if (e.k === 'grab' || e.k === 'block') grabbed++; if (e.k === 'hit') { did.swat = true; if (e.heavy) did.heavy = true; } if (e.k === 'lost') pulse = true; if (e.k === 'hit') slowT = e.heavy ? .1 : .045; if (e.k === 'done' && !ended) finish(); } sim.ev.length = 0;
  if (sim.ranger.moved > 1) did.move = true; if (play) { pips(); prompts(); }
  return view.frame(sim, paused ? 0 : g, play && !ended && !paused ? mouse : null, { play: play && !ended, won: ended && sim.saved >= 6 });
}
function loop(now) { requestAnimationFrame(loop); const ms = now - (last || now); last = now; if (root.dataset.mode === 'title' || root.dataset.mode === 'load') return; if (ms > 0 && ms < 200) view.pace(ms); tick(Math.min(ms, 50) / 1000); }

addEventListener('keydown', e => { if (MOVE[e.code]) { if (play && !ended) { e.preventDefault(); if (!paused) keys.add(e.code); } } else if (e.code === 'Escape' || e.code === 'KeyP') { if (!e.repeat) pause(!paused); } else if (e.code === 'KeyM' && !e.repeat) $('mute').click(); });
addEventListener('keyup', e => keys.delete(e.code)); addEventListener('blur', () => { if (!test) pause(true); }); document.addEventListener('visibilitychange', () => { if (document.hidden) pause(true); });
const at = e => { const r = $('view').getBoundingClientRect(); mouse = [e.clientX - r.left, e.clientY - r.top]; };
addEventListener('pointermove', at); $('view').addEventListener('pointerdown', e => { if (e.button !== 0 || !play || paused || ended) return; e.preventDefault(); at(e); $('view').focus({ preventScroll: true }); inp.down = true; inp.press = true; try { $('view').setPointerCapture(e.pointerId); } catch {} }); addEventListener('pointerup', () => inp.down = false); addEventListener('pointercancel', () => inp.down = false); addEventListener('contextmenu', e => { if (play) e.preventDefault(); });
$('start').onclick = begin; $('again').onclick = begin; $('resume').onclick = () => pause(false); $('mute').onclick = () => { const m = !sound.muted; sound.mute(m); $('mute').setAttribute('aria-pressed', m); };

if (matchMedia('(pointer: coarse)').matches && !matchMedia('(any-pointer: fine)').matches) $('need').hidden = false;
try { view = await createView($('view'), $('over'), p => { $('bar').style.width = p * 100 + '%'; }); mode('title'); $('start').focus({ preventScroll: true }); if (!test) requestAnimationFrame(loop); if (test) window.game = { begin, tick, inp, keys, view, setMouse: (x, y) => { mouse = [x, y]; }, get sim() { return sim; }, did, pause }; }
catch (e) { console.error(e); $('fail').hidden = false; }
