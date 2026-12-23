// Blocos de síntese dos efeitos e registro central (S/def). DSP puro.
import { TAU, noise, pink, filt, env, ad, hump, add, drive, tone, modal, pluck, voice, scatter, finish, buf, mtof, lerp, clamp, padLoop, normLoop, smooth } from './dsp.js';
// ---------- blocos ----------
/** Lâmina/objeto cortando o ar: ruído em banda que sobe e desce com o pico em `pk`. */
export function whoosh(sr, r, { sec = 0.4, pk = 0.16, lo = 500, hi = 3200, q = 1.6, air = 0.4, p = 2, body = 0 }) {
  const e = hump(0, pk, sec, p, 2.6); const f = (t) => lo + (hi - lo) * Math.pow(e(t), 0.8);
  const x = env(filt(noise(sec, sr, r), sr, 'bp', f, q), sr, e);
  add(x, env(filt(noise(sec, sr, r), sr, 'hp', (t) => 3500 + 3000 * e(t), 0.7), sr, (t) => e(t) * e(t)), 0, air * 0.4);
  if (body) add(x, env(filt(pink(sec, sr, r), sr, 'lp', (t) => 120 + 380 * e(t), 0.9), sr, e), 0, body * 2);
  return x;
}
/** Canto metálico da lâmina. */
export function sing(sr, r, { f = 2600, sec = 0.6, t60 = 0.5, n = 7 }) { const m = []; for (let i = 0; i < n; i++) m.push([f * (1 + i * 0.43 + r.range(-0.03, 0.03)), 1 / (1 + i * 0.6), t60 * r.range(0.6, 1.1) / (1 + i * 0.25)]); return modal(sec, sr, m, r); }
/** Pancada grave com queda de altura. */
export function thump(sr, r, { f = 60, drop = 2, sec = 0.4, t60 = 0.3, k = 30, d = 1.5 }) { return drive(env(tone(sec, sr, (t) => f * (1 + drop * Math.exp(-t * k))), sr, ad(0.0015, t60)), d); }
export function crunch(sr, r, { sec = 0.12, f = 1800, q = 0.7, t60 = 0.09, type = 'bp' }) { return env(filt(noise(sec, sr, r), sr, type, f, q), sr, ad(0.0008, t60)); }
/** Estalo de osso/madeira. */
export function knock(sr, r, f, t60 = 0.07, sec = 0.16) { const x = modal(sec, sr, [[f, 1, t60], [f * 2.31, 0.6, t60 * 0.7], [f * 3.9, 0.35, t60 * 0.5], [f * 5.2, 0.2, t60 * 0.35]], r); return add(x, crunch(sr, r, { sec: 0.02, f: f * 3, t60: 0.012 }), 0, 0.5); }
/** Rangido de madeira: atrito aos solavancos excitando ressonâncias. */
export function creak(sr, r, { sec = 0.8, r0 = 30, r1 = 90, f = 420 }) {
  const x = buf(sec, sr); let t = 0; while (t < sec) { const u = t / sec; x[(t * sr) | 0] = (0.4 + 0.6 * r()) * Math.sin(Math.PI * u); t += (1 + r.bi() * 0.18) / lerp(r0, r1, Math.sin(u * Math.PI * 0.8)); }
  const y = buf(sec, sr); for (const [k, g, q] of [[1, 1, 14], [1.83, 0.8, 18], [2.9, 0.6, 20], [4.7, 0.4, 16]]) add(y, filt(x.slice(), sr, 'bp', (tt) => f * k * (1 + 0.12 * tt / sec), q), 0, g * q); return y;
}
export function rattle(sr, r, { sec = 0.5, n = 12, lo = 900, hi = 2600, t0 = 0, spread = 0.35, pow = 1 }) { const x = buf(sec, sr); return scatter(x, sr, n, () => { const u = Math.pow(r(), pow); return { t: t0 + u * spread, x: knock(sr, r, r.range(lo, hi), r.range(0.03, 0.08), 0.12), g: (1 - u * 0.6) * r.range(0.3, 1) }; }); }
export function debris(sr, r, { sec = 0.9, n = 26, t0 = 0.04, lo = 300, hi = 1800 }) { const x = buf(sec, sr); return scatter(x, sr, n, () => { const u = r() * r(); return { t: t0 + u * (sec - t0 - 0.1), x: crunch(sr, r, { sec: 0.05, f: r.range(lo, hi), q: 2, t60: r.range(0.015, 0.05) }), g: r.range(0.2, 1) * (1 - u) }; }); }
export function shimmer(sr, r, { sec = 1, notes, dt = 0.05, t60 = 0.8, g = 1 }) { const x = buf(sec, sr); notes.forEach((m, i) => { const f = mtof(m); add(x, modal(Math.min(t60 * 1.1, sec - i * dt), sr, [[f, 1, t60], [f * 2.003, 0.3, t60 * 0.6], [f * 3.01, 0.14, t60 * 0.35], [f * 5.4, 0.06, t60 * 0.15]], r), i * dt, g * (0.75 + 0.25 * r()), sr); }); return x; }
export function coins(sr, r, { n = 6, spread = 0.28, sec = 0.7, t0 = 0, base = 1 }) { const x = buf(sec, sr); return scatter(x, sr, n, (k) => { const f = r.range(3100, 5200) * base; return { t: t0 + spread * Math.pow(k / n, 0.9) + r() * 0.02, x: modal(0.32, sr, [[f, 1, 0.26], [f * 1.38, 0.7, 0.2], [f * 1.93, 0.5, 0.14], [f * 2.62, 0.3, 0.08], [f * 0.52, 0.2, 0.07]], r), g: r.range(0.45, 1) }; }); }
export const rumble = (sr, r, sec, f, e) => env(filt(pink(sec, sr, r), sr, 'lp', f, 0.9), sr, e);

// vozes
export const F_A = [[720, 1, 110], [1150, 0.7, 130], [2600, 0.32, 200], [3500, 0.2, 260]];
export const scaleF = (F, s) => F.map(([f, g, b]) => [f * s, g, b * s]);
export const mixF = (A, B, u) => A.map((a, i) => [lerp(a[0], B[i][0], u), lerp(a[1], B[i][1], u), lerp(a[2], B[i][2], u)]);
export const F_O = [[420, 1, 90], [780, 0.6, 100], [2400, 0.12, 200], [3200, 0.07, 260]];
export const F_GR = [[260, 1, 90], [620, 0.7, 120], [1500, 0.3, 260], [2700, 0.16, 400]];

export function beast(sr, r, { sec, f0, f1, open = 0.6, rough = 0.6, pk = 0.12 }) {
  const s = r.range(0.95, 1.08); const e = hump(0, pk, sec, 0.8, 1.4);
  const x = voice(sec, sr, r, { f0: (t) => lerp(f0, f1, t / sec) * s * (1 + 0.1 * e(t)), forms: (t) => mixF(F_GR, scaleF(F_A, 1.12), open * e(t)), breath: 0.28, rough, jitter: 0.07, tilt: 0.35, amp: e });
  env(x, sr, (t) => 0.75 + 0.25 * Math.sin(TAU * 27 * t)); return drive(finish(x, sr, { rms: 0.4, peak: 2 }), 1.8);
}
export function roar(sr, r, { sec, f0 = 52, f1 = 38, pk = 0.35, open = 1 }) {
  const e = hump(0, pk, sec, 0.7, 1.2); const x = buf(sec, sr);
  for (const [k, g, sc] of [[1, 1, 0.55], [1.51, 0.6, 0.62], [0.752, 0.7, 0.5]]) add(x, voice(sec, sr, r, { f0: (t) => (lerp(f0, f1, t / sec) + 14 * e(t)) * k, forms: (t) => mixF(scaleF(F_GR, sc * 1.1), scaleF(F_A, sc), open * e(t)), breath: 0.35, rough: 0.75, jitter: 0.06, tilt: 0.3, amp: e }), 0, g);
  finish(x, sr, { rms: 0.45, peak: 3 }); drive(x, 2.2); add(x, rumble(sr, r, sec, 140, e), 0, 1.6); return x;
}
export function ghost(sr, r, { sec, m = 74, glide = -5, breath = 0.4, pk = 0.3 }) {
  const e = hump(0, pk * sec, sec, 1, 1.4); const x = buf(sec, sr);
  for (const d of [0, 0.13, 6.02, -11.9]) { const vr = r.range(4.5, 6.5), p = r() * TAU; add(x, voice(sec, sr, r, { f0: (t) => mtof(m + d + glide * (t / sec) + 0.35 * Math.sin(TAU * vr * t + p)), forms: (t) => mixF(F_O, F_A, 0.5 + 0.5 * Math.sin(t * 5 + p)), breath, tilt: 0.4, amp: e }), 0, d === 0 ? 1 : 0.55); }
  return add(x, env(filt(noise(sec, sr, r), sr, 'bp', (t) => mtof(m + glide * t / sec) * 2.5, 3), sr, e), 0, 0.5);
}
export function chitter(sr, r, { sec = 0.4, rate = 38, f = 2900, fall = 0 }) { const x = buf(sec, sr); let t = 0; while (t < sec - 0.03) { const u = t / sec; const ff = f * (1 - fall * u) * r.range(0.9, 1.1); add(x, modal(0.03, sr, [[ff, 1, 0.018], [ff * 1.63, 0.7, 0.012], [ff * 0.55, 0.5, 0.02]], r), t, Math.sin(Math.PI * Math.min(1, u * 1.1 + 0.08)) * r.range(0.5, 1), sr); t += r.range(0.7, 1.3) / rate; } return x; }
export function screech(sr, r, { sec = 0.45, f0 = 900, f1 = 1500 }) { const e = hump(0, sec * 0.25, sec, 0.8, 1.6); const x = tone(sec, sr, (t) => lerp(f0, f1, Math.sin(Math.PI * t / sec)) * (1 + 0.05 * Math.sin(TAU * 63 * t)), (p) => (p < 0.5 ? 1 : -1) * 0.5 + Math.sin(p * TAU * 2) * 0.5); const c = tone(sec, sr, (t) => 173 + 90 * t); for (let i = 0; i < x.length; i++) x[i] *= 0.4 + 0.6 * c[i]; filt(x, sr, 'bp', (t) => 2300 + 1200 * e(t), 1.2); return env(x, sr, e); }

export const S = {};
export const def = (name, o, gen) => { S[name] = { n: 1, vol: 0.5, prio: 1, wet: 0.12, ...o, gen }; };


// ---------- blocos do pesadelo ----------
/** Toca ao contrário. */
export const rev = (x) => x.reverse();
/** Metal oco (elmo, placa): parciais de chapa com ressonância de cavidade. */
export function clank(sr, r, { f = 420, t60 = 0.35, sec = 0.5, dull = 0 }) { const k = r.range(0.97, 1.03), M = [[1, 0.9, 1], [1.47, 0.8, 0.8], [2.09, 0.8, 0.65], [2.56, 0.55, 0.5], [3.42, 0.5, 0.36], [4.9, 0.4, 0.24], [6.7, 0.28, 0.15]].map(([q, a, t]) => [f * k * q * r.range(0.99, 1.01), a * (1 - dull * 0.1 * q), t60 * t]).filter((m) => m[1] > 0); return add(modal(sec, sr, M, r), crunch(sr, r, { sec: 0.04, f: f * 6, t60: 0.025 }), 0, 0.5); }
/** Junta que estala: clique seco com um osso por dentro. */
export function crack(sr, r, f = r.range(700, 1900)) { const x = modal(0.06, sr, [[f, 1, 0.014], [f * 1.7, 0.6, 0.009], [f * 0.42, 0.6, 0.022]], r); return add(x, crunch(sr, r, { sec: 0.012, f: f * 2.2, t60: 0.006 }), 0, 1.4); }
/** Porcelana. */
export function china(sr, r, f = r.range(1500, 2300), t60 = 0.12, sec = 0.2) { return add(modal(sec, sr, [[f, 1, t60], [f * 2.32, 0.7, t60 * 0.7], [f * 3.86, 0.45, t60 * 0.45], [f * 5.1, 0.25, t60 * 0.3]], r), crunch(sr, r, { sec: 0.01, f: f * 2.5, t60: 0.006 }), 0, 0.6); }
/** Vidro/porcelana partindo em cacos. */
export function shatter(sr, r, { sec = 0.7, n = 22, lo = 1700, hi = 5200 }) { const x = buf(sec, sr); add(x, crunch(sr, r, { sec: 0.08, f: 3600, t60: 0.05 }), 0, 1); return scatter(x, sr, n, () => { const u = Math.pow(r(), 2.2); return { t: u * (sec - 0.2), x: china(sr, r, r.range(lo, hi), r.range(0.05, 0.16), 0.18), g: (1 - u * 0.8) * r.range(0.2, 0.9) }; }); }
/** Carne/sangue: bolhas e estalos úmidos. */
export function wet(sr, r, { sec = 0.35, n = 7, lo = 180, hi = 620, noiseG = 0.8 }) { const x = buf(sec, sr); for (let k = 0; k < n; k++) { const f = r.range(lo, hi), d = r.range(0.04, 0.1), s = r.range(4, 14); add(x, env(tone(d, sr, (t) => f * (1 + s * t)), sr, hump(0, d * 0.2, d)), Math.pow(r(), 1.4) * (sec - d), r.range(0.3, 1), sr); } const w1 = r() * 6, w2 = r.range(50, 90); return add(x, env(filt(noise(sec, sr, r), sr, 'bp', (t) => 700 + 420 * Math.sin(w2 * t + w1) + 300 * Math.sin(w2 * 2.3 * t), 2.2), sr, hump(0, sec * 0.08, sec, 0.8, 1.6)), 0, noiseG); }
/** Sopro humano sem voz: dir = 1 expira, -1 inspira. */
export function breathe(sr, r, { sec = 0.8, dir = 1, size = 1, open = 0.6, voiced = 0 }) { const e = dir > 0 ? hump(0, sec * 0.2, sec, 1, 1.5) : hump(0, sec * 0.72, sec, 1.4, 1); const x = voice(sec, sr, r, { f0: (t) => 92 / size * (1 + 0.3 * e(t)), forms: (t) => scaleF(mixF(F_O, F_A, open * (dir > 0 ? 1 - t / sec : t / sec)), 1 / size), breath: 1 - voiced, rough: voiced ? 0.6 : 0, jitter: 0.05, tilt: 0.2, amp: e }); return finish(x, sr, { rms: 0.22, peak: 1 }); }
/** Coro humano: notas midi, vogal u (0 = "ô", 1 = "á"), envelope. */
export function chant(sr, r, { sec, notes, vowel = () => 0.6, e, breath = 0.12, vib = 0.006, size = 1, rough = 0, glide = () => 0 }) { const x = buf(sec, sr); for (const m of notes) for (const d of [-0.09, 0.08]) { const p = r() * TAU, v = r.range(4.6, 5.8); add(x, voice(sec, sr, r, { f0: (t) => mtof(m + d + glide(t)) * (1 + vib * Math.sin(TAU * v * t + p)), forms: (t) => scaleF(mixF(F_O, F_A, vowel(t)), 1 / size), breath, rough, jitter: 0.012, tilt: 0.4, amp: e }), 0, 1); } return finish(x, sr, { rms: 0.22, peak: 1 }); }
/** Murmúrio de prece: várias vozes baixas em sílabas, quase palavras. */
export function prayer(sr, r, { sec = 1, voices = 5, voiced = 0.35, m = 45 }) { const x = buf(sec, sr); for (let v = 0; v < voices; v++) { const f = mtof(m + r.pick([0, 0, 0.3, 7, -5])), s = r.range(0.88, 1.1); let t = r() * 0.15; while (t < sec - 0.26) { const d = r.range(0.09, 0.19), A = r.pick([F_A, F_O, F_GR]), B = r.pick([F_A, F_O]); add(x, voice(d, sr, r, { f0: () => f, forms: (q) => scaleF(mixF(A, B, q / d), s), breath: 1 - voiced, tilt: 0.3, amp: hump(0, d * 0.35, d, 0.8, 1.1) }), t, r.range(0.4, 1), sr); if (r() < 0.35) add(x, env(filt(noise(0.09, sr, r), sr, 'bp', r.range(3300, 6000), 2), sr, hump(0, 0.04, 0.09)), t + d * 0.8, 0.1, sr); t += d * r.range(0.8, 1.15); } } return finish(x, sr, { rms: 0.2, peak: 1 }); }
/** Vidro soprado/ouro: senoides de taça com batimento e brilho. */
export function goldGlass(sr, r, { sec, notes, e, beat = 3 }) { const x = buf(sec, sr); for (const m of notes) { const f = mtof(m), p = r() * TAU; for (const [k, a] of [[1, 1], [1 + beat / f, 0.8], [2.76, 0.18], [5.4, 0.06]]) add(x, tone(sec, sr, f * k).map((v, i) => v * e(i / sr) * (0.8 + 0.2 * Math.sin(TAU * 4.1 * i / sr + p))), 0, a); } return x; }
/** Corte seco de adaga. */
export function slice(sr, r, { sec = 0.16, hi = 6000, body = 0.4 }) { const x = whoosh(sr, r, { sec, pk: sec * 0.28, lo: 1200, hi, q: 1.8, air: 0.8, p: 1.2 }); add(x, env(filt(noise(0.05, sr, r), sr, 'bp', hi * 0.8, 3), sr, ad(0.0006, 0.03)), sec * 0.24, 0.7, sr); if (body) add(x, crunch(sr, r, { sec: 0.05, f: 900, t60: 0.04 }), sec * 0.26, body, sr); return x; }
