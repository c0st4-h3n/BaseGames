/* Som sintetizado: vento, zumbido grave, sino, passos, golpes. Nada é carregado de fora. */
'use strict';
const SOM = (() => {
  let A = null, M, noise; const R = Math.random;
  function on() {
    if (A) { A.resume?.(); return; }
    try { A = new (window.AudioContext || window.webkitAudioContext)(); } catch { return; }
    M = A.createDynamicsCompressor(); const g = A.createGain(); g.gain.value = .8; M.connect(g); g.connect(A.destination);
    noise = A.createBuffer(1, A.sampleRate * 2, A.sampleRate); const d = noise.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = R() * 2 - 1;
    const w = src(true), f = A.createBiquadFilter(), wg = A.createGain(), l = A.createOscillator(), lg = A.createGain(); f.type = 'bandpass'; f.frequency.value = 420; f.Q.value = 1.6; wg.gain.value = .055; l.frequency.value = .07; lg.gain.value = 240; l.connect(lg); lg.connect(f.frequency); l.start(); w.connect(f); f.connect(wg); wg.connect(M);
    [[55, .05], [55.4, .05], [82.4, .03], [110.6, .016], [130.8, .012]].forEach(([q, v], i) => { const o = A.createOscillator(), h = A.createGain(), lp = A.createBiquadFilter(), t = A.createOscillator(), tg = A.createGain(); o.type = i < 2 ? 'sawtooth' : 'triangle'; o.frequency.value = q; lp.type = 'lowpass'; lp.frequency.value = 230; h.gain.value = v; t.frequency.value = .03 + i * .021; tg.gain.value = v * .6; t.connect(tg); tg.connect(h.gain); t.start(); o.connect(lp); lp.connect(h); h.connect(M); o.start(); });
    const bell = () => { if (A.state === 'running' && !document.hidden) sino(.045, [220, 196, 164.8][R() * 3 | 0]); setTimeout(bell, 13000 + R() * 15000); }; setTimeout(bell, 5000);
  }
  const src = loop => { const s = A.createBufferSource(); s.buffer = noise; s.loop = !!loop; s.start(0, R()); return s; };
  const env = (v, a, d) => { const g = A.createGain(), t = A.currentTime; g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(v, t + a); g.gain.exponentialRampToValueAtTime(.0001, t + a + d); g.connect(M); return g; };
  function ruido(v, a, d, f0, f1, tp = 'bandpass', q = 1) { if (!A) return; const s = src(), f = A.createBiquadFilter(), t = A.currentTime; f.type = tp; f.Q.value = q; f.frequency.setValueAtTime(f0, t); f.frequency.exponentialRampToValueAtTime(f1, t + a + d); s.connect(f); f.connect(env(v, a, d)); s.stop(t + a + d + .05); }
  function tom(v, a, d, f0, f1, tp = 'sine', at = 0) { if (!A) return; const o = A.createOscillator(), t = A.currentTime + at; o.type = tp; o.frequency.setValueAtTime(f0, t); o.frequency.exponentialRampToValueAtTime(f1, t + a + d); const g = A.createGain(); g.gain.setValueAtTime(.0001, t); g.gain.linearRampToValueAtTime(v, t + a); g.gain.exponentialRampToValueAtTime(.0001, t + a + d); g.connect(M); o.connect(g); o.start(t); o.stop(t + a + d + .05); }
  function sino(v = .1, b = 220) { [1, 2.01, 2.42, 3.02, 4.5].forEach((k, i) => tom(v / (1 + i * .8), .004, 4.2 / (1 + i * .5), b * k, b * k * .998)); }
  return {
    on, sino, passo: () => ruido(.05 + R() * .03, .004, .09, 700 + R() * 500, 220, 'lowpass'), golpe: () => ruido(.17, .05, .17, 500, 2600, 'bandpass', 1.4),
    acerto: () => { ruido(.34, .002, .14, 1700, 180, 'lowpass'); tom(.3, .002, .16, 190, 55); }, ferro: () => { [1, 1.51, 2.27, 3.4].forEach((k, i) => tom(.10 / (i + 1), .002, .5, 640 * k * (1 + R() * .03), 610 * k, 'triangle')); ruido(.16, .001, .06, 5200, 2600); },
    dor: () => { tom(.26, .005, .28, 170, 62, 'sawtooth'); ruido(.2, .002, .16, 900, 160, 'lowpass'); }, esquiva: () => ruido(.12, .04, .2, 280, 1300), morde: () => { [0, .12, .24].forEach(t => setTimeout(() => ruido(.12, .003, .06, 1900, 800), t * 1000)); tom(.08, .05, .5, 330, 440, 'triangle', .34); },
    pega: () => [392, 523.3, 659.3, 784].forEach((f, i) => tom(.09, .01, .55, f, f, 'triangle', i * .09)), galinha: () => { const f = 520 + R() * 260; tom(.13, .01, .10, f, f * 1.7, 'sawtooth'); tom(.13, .01, .22, f * 1.6, f * .7, 'sawtooth', .11); },
    grito: (b = 90) => { tom(.24, .08, 1.0, b, b * .45, 'sawtooth'); tom(.17, .08, 1.1, b * 1.52, b * .6, 'square'); ruido(.18, .1, .9, 900, 200, 'bandpass', 2); }, magia: () => { tom(.13, .05, .6, 220, 880, 'sine'); tom(.09, .05, .7, 330, 1320, 'triangle'); }, morre: () => { tom(.22, .01, .8, 300, 40, 'sawtooth'); ruido(.2, .02, .6, 1500, 120, 'lowpass'); }, fala: () => tom(.022, .003, .05, 130 + R() * 60, 110, 'square')
  };
})();
