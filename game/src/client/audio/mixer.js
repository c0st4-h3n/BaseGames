// Mesa de som: barramentos (música / efeitos / ambiente), reverbs gerados por código e limitador no master.
// Aceita qualquer BaseAudioContext (AudioContext ao vivo ou OfflineAudioContext nos testes).
import { makeRng, filt, TAU } from './dsp.js';

/** Resposta ao impulso sintetizada: reflexões iniciais + cauda difusa com decaimento por faixa. */
function impulse(ac, { rt = 2.4, bright = 5200, pre = 0.018, early = [], size = 1, damp = 0.5, lowcut = 120, seed = 1 }) {
  const sr = ac.sampleRate, len = Math.ceil((rt * size + pre) * sr), b = ac.createBuffer(2, len, sr);
  for (let c = 0; c < 2; c++) {
    const r = makeRng(seed + c * 977), p = (pre * sr) | 0, hi = new Float32Array(len), lo = new Float32Array(len);
    const kl = 6.908 / (rt * size), kh = 6.908 / (rt * size * damp), build = 0.02 * sr;
    for (let i = p; i < len; i++) { const t = (i - p) / sr, a = Math.min(1, (i - p) / build), n = r() * 2 - 1; lo[i] = n * a * Math.exp(-t * kl); hi[i] = (r() * 2 - 1) * a * Math.exp(-t * kh); }
    filt(lo, sr, 'lp', bright * 0.28, 0.5); filt(hi, sr, 'lp', bright, 0.5); filt(hi, sr, 'hp', bright * 0.25, 0.5);
    const d = b.getChannelData(c); for (let i = 0; i < len; i++) d[i] = lo[i] * 1.6 + hi[i] * 0.55;
    for (const [t, g] of early) { const o = ((t * (c ? 1.07 : 1) + r() * 0.002) * sr) | 0; for (let k = 0; k < 40 && o + k < len; k++) d[o + k] += (r() * 2 - 1) * g * Math.exp(-k / 9); }
    filt(d, sr, 'hp', lowcut, 0.6); const f = (0.05 * sr) | 0; for (let i = 0; i < f; i++) d[len - 1 - i] *= i / f;
  }
  return b;
}
const SPACES = {
  stone: { rt: 2.7, bright: 5200, pre: 0.02, damp: 0.5, lowcut: 140, seed: 11, early: [[0.011, 0.9], [0.019, 0.7], [0.027, 0.6], [0.041, 0.5], [0.058, 0.35]] },
  forest: { rt: 1.9, bright: 3000, pre: 0.045, damp: 0.38, lowcut: 200, seed: 23, early: [[0.06, 0.5], [0.11, 0.42], [0.17, 0.34], [0.26, 0.24], [0.38, 0.14]] },
};

export class Mixer {
  constructor(ac, { low = false } = {}) {
    this.ac = ac; this.low = low;
    const g = (v = 1) => { const n = ac.createGain(); n.gain.value = v; return n; };
    // master: compressor suave → ajuste (compensa o ganho automático do nó) → teto suave
    this.master = g(1); const comp = ac.createDynamicsCompressor(); comp.threshold.value = -14; comp.knee.value = 10; comp.ratio.value = 5; comp.attack.value = 0.004; comp.release.value = 0.22;
    this.post = g(0.78); const clip = ac.createWaveShaper(); const n = 2049, cv = new Float32Array(n); for (let i = 0; i < n; i++) { const x = (i / (n - 1)) * 2 - 1, a = Math.abs(x); cv[i] = Math.sign(x) * (a < 0.7 ? a : 0.7 + 0.25 * Math.tanh((a - 0.7) / 0.25)); } clip.curve = cv;
    this.master.connect(comp); comp.connect(this.post); this.post.connect(clip); clip.connect(ac.destination); this.comp = comp;
    this.music = g(0); this.duck = g(1); this.sfx = g(0); this.amb = g(0);
    this.duck.connect(this.music); this.music.connect(this.master); this.sfx.connect(this.master); this.amb.connect(this.master);
    // reverbs: envio musical e envio de efeitos têm retorno próprio para obedecer aos volumes
    this.revMusicIn = g(1); this.revSfxIn = g(1); this.space = null; this.rev = {};
    for (const [name, o] of Object.entries(SPACES)) {
      const mk = (bus) => { const cv = ac.createConvolver(); cv.buffer = this._ir?.[name] || ((this._ir ||= {})[name] = impulse(ac, { ...o, size: low ? 0.5 : 1 })); const inp = g(0), out = g(1); inp.connect(cv); cv.connect(out); out.connect(bus); return { inp, cv, out }; };
      const m = this.rev[name] = { music: mk(this.duck), sfx: mk(this.sfx) };
      m.on = false;
    }
  }
  /** Troca o espaço acústico com crossfade. */
  setSpace(name, fade = 2) {
    if (this.space === name || !this.rev[name]) return; const t = this.ac.currentTime, first = this.space === null; this.space = name;
    for (const [k, r] of Object.entries(this.rev)) { const v = k === name ? 1 : 0;
      if (v && !r.on) { this.revMusicIn.connect(r.music.inp); this.revSfxIn.connect(r.sfx.inp); r.on = true; clearTimeout(r.to); }
      for (const p of [r.music.inp.gain, r.sfx.inp.gain]) { p.cancelScheduledValues(t); p.setValueAtTime(first ? v : p.value, t); p.linearRampToValueAtTime(v, t + (first ? 0.01 : fade)); }
      if (!v && r.on) { clearTimeout(r.to); r.to = setTimeout(() => { if (this.space !== k && r.on) { try { this.revMusicIn.disconnect(r.music.inp); this.revSfxIn.disconnect(r.sfx.inp); } catch { /* ok */ } r.on = false; } }, fade * 1000 + 300); }
    }
  }
  setVolumes(music, sfx, ramp = 0.15) {
    const t = this.ac.currentTime; const sq = (v) => { v = Math.max(0, Math.min(1, Number.isFinite(+v) ? +v : 0.7)); return v * v; }; // curva perceptual
    for (const [n, v] of [[this.music, sq(music) * 2.2], [this.sfx, sq(sfx) * 2.5], [this.amb, sq(sfx) * 1.7]]) { n.gain.cancelScheduledValues(t); n.gain.setTargetAtTime(v, t, ramp / 3); }
  }
  /** Abaixa a música por `hold` segundos (vinhetas). */
  duckMusic(level, hold, back = 1.2) { const t = this.ac.currentTime, p = this.duck.gain; p.cancelScheduledValues(t); p.setTargetAtTime(level, t, 0.08); p.setTargetAtTime(1, t + hold, back / 3); }
}
