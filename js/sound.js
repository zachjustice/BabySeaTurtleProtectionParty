// Synthesised sounds.
let ac, out, muted = false, waves;
const env = (g, t, a, d, v) => { g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(v, t + a); g.gain.exponentialRampToValueAtTime(.0006, t + a + d); };
let noiseBuf; const noise = () => { const s = ac.createBufferSource(); if (!noiseBuf) { noiseBuf = ac.createBuffer(1, ac.sampleRate * 2, ac.sampleRate); const d = noiseBuf.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1; } s.buffer = noiseBuf; return s; };
const tone = (type, f0, f1, dur, v, delay = 0) => { const t = ac.currentTime + delay, o = ac.createOscillator(), g = ac.createGain(); o.type = type; o.frequency.setValueAtTime(f0, t); o.frequency.exponentialRampToValueAtTime(f1, t + dur); env(g, t, .008, dur, v); o.connect(g).connect(out); o.start(t); o.stop(t + dur + .05); };
const hiss = (f0, f1, dur, v, q = 1, delay = 0) => { const t = ac.currentTime + delay, s = noise(), b = ac.createBiquadFilter(), g = ac.createGain(); b.type = 'bandpass'; b.Q.value = q; b.frequency.setValueAtTime(f0, t); b.frequency.exponentialRampToValueAtTime(f1, t + dur); env(g, t, .012, dur, v); s.connect(b).connect(g).connect(out); s.start(t, Math.random()); s.stop(t + dur + .05); };
const chirp = (up, v = .12) => [0, .09, .18].forEach((d, i) => tone('sine', up ? 1100 + i * 260 : 1500 - i * 230, up ? 1500 + i * 260 : 1150 - i * 200, .08, v, d));
export const sound = {
  start() { if (ac) { ac.resume?.(); return; } const A = window.AudioContext || window.webkitAudioContext; if (!A) return; ac = new A(); out = ac.createGain(); out.gain.value = muted ? 0 : .7; out.connect(ac.destination); waves = noise(); waves.loop = true; const f = ac.createBiquadFilter(), g = ac.createGain(), l = ac.createOscillator(), lg = ac.createGain(); f.type = 'lowpass'; f.frequency.value = 520; g.gain.value = .05; l.frequency.value = .11; lg.gain.value = .028; l.connect(lg).connect(g.gain); waves.connect(f).connect(g).connect(out); waves.start(); l.start(); },
  mute(m) { muted = m; if (out) out.gain.value = m ? 0 : .7; }, get muted() { return muted; },
  play(e) {
    if (!ac || muted) return; switch (e.k) {
      case 'swing': hiss(900, 2600, .13, .3, 1.2); break; case 'heavyswing': hiss(400, 1500, .2, .45, 1); break; case 'charged': tone('triangle', 520, 780, .09, .14); break; case 'slam': tone('sine', 130, 45, .22, .55); hiss(500, 160, .2, .35, .7); break;
      case 'hit': tone('square', e.heavy ? 210 : 320, e.heavy ? 70 : 140, .1, .16); hiss(1800, 500, .07, .4, .8); if (e.kind === 'gull') tone('sawtooth', 1250, 620, .2, .08, .05); if (e.kind === 'raccoon') tone('sawtooth', 620, 300, .16, .08, .04); if (e.kind === 'teen') tone('triangle', 420, 250, .18, .2, .04); break;
      case 'dive': [0, .16].forEach(d => tone('sawtooth', 980, 700, .13, .07, d)); break; case 'grab': case 'block': chirp(false); break; case 'saved': chirp(true, .14); hiss(1600, 500, .3, .22, .6); break; case 'lost': [392, 330, 262].forEach((f, i) => tone('triangle', f, f * .97, .22, .2, i * .17)); break; case 'done': (e.good ? [523, 659, 784, 1047] : [392, 330]).forEach((f, i) => tone('triangle', f, f, e.good ? .2 : .3, .17, i * (e.good ? .11 : .24))); break;
      // store
      case 'board': tone('sine', 150, 62, .16, .5); tone('square', 310, 150, .05, .07); hiss(700, 260, .09, .3, .8); break; case 'swish': hiss(300, 1100, .3, .16, .9); break; case 'stamp': tone('sine', 190, 90, .07, .3); break;
      case 'buy': tone('triangle', 988, 988, .09, .2); tone('triangle', 1319, 1319, .32, .2, .08); tone('sine', 160, 70, .16, .4); break; case 'hang': tone('square', 240, 130, .06, .1); tone('triangle', 620, 610, .22, .16, .05); break;
      case 'open': tone('sine', 420, 560, .08, .12); break; case 'close': tone('sine', 500, 360, .08, .1); break; case 'no': tone('triangle', 210, 160, .16, .22); break; case 'undo': tone('triangle', 660, 420, .16, .16); break;
    }
  },
};
