// Espaços acústicos impossíveis: respostas ao impulso geradas por código (DSP puro, roda no worker).
import { makeRng, filt, buf } from './dsp.js';

export const SPACES = {
  // catedral vazia: cauda enorme, pedra, brilho que morre antes dos graves
  cathedral: { rt: 5.6, rtLow: 3.1, bright: 4600, pre: 0.032, damp: 0.42, lowcut: 130, build: 0.05, seed: 11, early: [[0.017, 0.7], [0.031, 0.6], [0.047, 0.5], [0.071, 0.42], [0.103, 0.34], [0.149, 0.25]] },
  // o vazio: não há paredes, só um eco que chega tarde e escuro
  void: { rt: 4.6, rtLow: 2.7, bright: 2500, pre: 0.09, damp: 0.34, lowcut: 170, build: 0.22, seed: 23, early: [[0.13, 0.4], [0.24, 0.34], [0.39, 0.28], [0.61, 0.2], [0.88, 0.12]] },
};
/** @returns {Float32Array[]} dois canais */
export function impulse(name, sr, low) {
  const o = SPACES[name], rt = low ? o.rtLow : o.rt, len = Math.ceil((rt * 0.92 + o.pre) * sr), out = [];
  for (let c = 0; c < 2; c++) {
    const r = makeRng(o.seed + c * 977), p = (o.pre * sr) | 0, hi = buf(len / sr, sr), lo = buf(len / sr, sr), kl = Math.exp(-6.908 / (rt * sr)), kh = Math.exp(-6.908 / (rt * o.damp * sr)), bl = o.build * sr; let al = 1, ah = 1;
    for (let i = p; i < len; i++) { const a = Math.min(1, (i - p) / bl); lo[i] = (r() * 2 - 1) * a * al; hi[i] = (r() * 2 - 1) * a * ah; al *= kl; ah *= kh; }
    filt(lo, sr, 'lp', o.bright * 0.28, 0.5); filt(hi, sr, 'lp', o.bright, 0.5); filt(hi, sr, 'hp', o.bright * 0.25, 0.5); for (let i = 0; i < len; i++) lo[i] = lo[i] * 1.6 + hi[i] * 0.55;
    for (const [t, g] of o.early) { const q = ((t * (c ? 1.07 : 1) + r() * 0.002) * sr) | 0; for (let k = 0; k < 60 && q + k < len; k++) lo[q + k] += (r() * 2 - 1) * g * Math.exp(-k / 14); }
    filt(lo, sr, 'hp', o.lowcut, 0.6); const f = Math.min(len, (0.35 * sr) | 0); for (let i = 0; i < f; i++) lo[len - 1 - i] *= i / f; out.push(lo.subarray(0, len).slice());
  }
  return out;
}
