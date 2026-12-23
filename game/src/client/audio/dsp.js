// DSP puro (sem DOM, sem Web Audio): roda no worker, na thread principal ou no Node.
// Tudo devolve Float32Array mono. SR é passado explicitamente.

export const TAU = Math.PI * 2;
export const mtof = (m) => 440 * Math.pow(2, (m - 69) / 12);
export const ftom = (f) => 69 + 12 * Math.log2(f / 440);
export const db = (d) => Math.pow(10, d / 20);
export const clamp = (v, a, b) => (v < a ? a : v > b ? b : v);
export const lerp = (a, b, t) => a + (b - a) * t;
export const smooth = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };

/** Gerador determinístico (mulberry32). */
export function makeRng(seed) {
  let a = (seed >>> 0) || 1;
  const r = () => { a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  r.range = (lo, hi) => lo + (hi - lo) * r();
  r.bi = () => r() * 2 - 1;
  r.pick = (arr) => arr[(r() * arr.length) | 0];
  return r;
}
export function hash(str) { let h = 2166136261; for (let i = 0; i < str.length; i++) h = Math.imul(h ^ str.charCodeAt(i), 16777619); return h >>> 0; }

/** FFT radix-2 complexa in-place (sem normalização). */
const twiddles = new Map();
export function fft(re, im) {
  const n = re.length;
  let tw = twiddles.get(n);
  if (!tw) { tw = { c: new Float32Array(n / 2), s: new Float32Array(n / 2) }; for (let i = 0; i < n / 2; i++) { tw.c[i] = Math.cos(TAU * i / n); tw.s[i] = Math.sin(TAU * i / n); } twiddles.set(n, tw); }
  for (let i = 1, j = 0; i < n; i++) {
    let bit = n >> 1; for (; j & bit; bit >>= 1) j ^= bit; j ^= bit;
    if (i < j) { let t = re[i]; re[i] = re[j]; re[j] = t; t = im[i]; im[i] = im[j]; im[j] = t; }
  }
  for (let len = 2; len <= n; len <<= 1) {
    const h = len >> 1, st = n / len;
    for (let i = 0; i < n; i += len) for (let k = 0, t = 0; k < h; k++, t += st) {
      const wr = tw.c[t], wi = tw.s[t], a = i + k, b = a + h;
      const xr = re[b] * wr - im[b] * wi, xi = re[b] * wi + im[b] * wr;
      re[b] = re[a] - xr; im[b] = im[a] - xi; re[a] += xr; im[a] += xi;
    }
  }
}

/** Espectro de potência médio (para testes/medidas). */
export function avgSpectrum(x, n = 4096) {
  const out = new Float32Array(n / 2); const re = new Float32Array(n), im = new Float32Array(n);
  let frames = 0; const hop = Math.max(n / 2, Math.floor((x.length - n) / 200));
  for (let o = 0; o === 0 || o + n <= x.length; o += hop) {
    for (let i = 0; i < n; i++) { re[i] = (x[o + i] || 0) * (0.5 - 0.5 * Math.cos(TAU * i / n)); im[i] = 0; }
    fft(re, im); for (let i = 0; i < n / 2; i++) out[i] += re[i] * re[i] + im[i] * im[i]; frames++;
  }
  for (let i = 0; i < n / 2; i++) out[i] /= frames;
  return out;
}

/**
 * PADsynth: constrói um laço PERFEITO de N amostras a partir de um espectro com parciais "borradas"
 * (fase aleatória). É o som de um conjunto (cordas, coro) sem nenhum clique de emenda.
 * partials: [{f, a, bw}] em Hz/ganho/Hz. noise: [{lo, hi, a}] faixas de ruído (arco, sopro).
 */
export function padLoop(N, sr, partials, rng, noise = null) {
  const re = new Float32Array(N), im = new Float32Array(N); const half = N / 2, res = sr / N;
  const mag = new Float32Array(half);
  for (const p of partials) {
    if (p.f >= sr * 0.47 || p.a < 1e-5) continue;
    const sig = Math.max(p.bw / res, 0.45), c = p.f / res, span = Math.ceil(sig * 3.2);
    const g = p.a / Math.sqrt(sig);
    for (let k = Math.max(1, Math.floor(c - span)); k <= c + span && k < half; k++) { const d = (k - c) / sig; const v = g * Math.exp(-0.5 * d * d); mag[k] += v; }
  }
  if (noise) for (const b of noise) { const k0 = Math.max(1, (b.lo / res) | 0), k1 = Math.min(half - 1, (b.hi / res) | 0), g = b.a / Math.sqrt(k1 - k0); for (let k = k0; k < k1; k++) mag[k] += g * Math.sin(Math.PI * (k - k0) / (k1 - k0)); }
  for (let k = 1; k < half; k++) { if (mag[k] === 0) continue; const ph = rng() * TAU; re[k] = mag[k] * Math.cos(ph); im[k] = mag[k] * Math.sin(ph); re[N - k] = re[k]; im[N - k] = -im[k]; }
  fft(re, im);
  return re;
}

// ---------- filtros ----------
/** Filtro de estado variável (TPT/Zavalishin), estável com modulação rápida. */
export class SVF {
  constructor(sr) { this.sr = sr; this.a = 0; this.b = 0; this.lp = 0; this.bp = 0; this.hp = 0; this.set(1000, 0.7); }
  set(f, q) { const g = Math.tan(Math.PI * clamp(f, 10, this.sr * 0.46) / this.sr); this.k = 1 / q; this.a1 = 1 / (1 + g * (g + this.k)); this.a2 = g * this.a1; this.a3 = g * this.a2; }
  run(x) { const v3 = x - this.b, v1 = this.a1 * this.a + this.a2 * v3, v2 = this.b + this.a2 * this.a + this.a3 * v3; this.a = 2 * v1 - this.a; this.b = 2 * v2 - this.b; this.lp = v2; this.bp = v1 * this.k; this.hp = x - this.k * v1 - v2; return v2; }
}
/** Aplica filtro in-place. f pode ser número ou função(t em s) reavaliada a cada 32 amostras. */
export function filt(x, sr, type, f, q = 0.7) {
  const s = new SVF(sr); const fn = typeof f === 'function' ? f : null, qn = typeof q === 'function' ? q : null; if (!fn) s.set(f, qn ? qn(0) : q);
  for (let i = 0; i < x.length; i++) { if (fn && (i & 31) === 0) s.set(fn(i / sr), qn ? qn(i / sr) : q); s.run(x[i]); x[i] = s[type]; }
  return x;
}

// ---------- blocos de síntese ----------
export const buf = (sec, sr) => new Float32Array(Math.max(8, Math.ceil(sec * sr)));
export function noise(sec, sr, rng) { const b = buf(sec, sr); for (let i = 0; i < b.length; i++) b[i] = rng() * 2 - 1; return b; }
export function pink(sec, sr, rng) { const b = buf(sec, sr); let a = 0, c = 0, d = 0; for (let i = 0; i < b.length; i++) { const w = rng() * 2 - 1; a = 0.99765 * a + w * 0.099; c = 0.963 * c + w * 0.2965; d = 0.57 * d + w * 1.0527; b[i] = (a + c + d + w * 0.1848) * 0.25; } return b; }
/** Multiplica por um envelope função(t). */
export function env(x, sr, fn) { for (let i = 0; i < x.length; i++) x[i] *= fn(i / sr); return x; }
/** Ataque linear + queda exponencial (t60 em s). */
export const ad = (at, t60, t0 = 0) => { const k = 6.908 / t60; return (t) => { t -= t0; return t < 0 ? 0 : t < at ? t / at : Math.exp(-(t - at) * k); }; };
/** Sino/lóbulo: sobe até `peak` e cai, com expoentes. */
export const hump = (t0, peak, t1, p = 1.5, q = 2) => (t) => (t <= t0 || t >= t1 ? 0 : t < peak ? Math.pow((t - t0) / (peak - t0), p) : Math.pow(1 - (t - peak) / (t1 - peak), q));
export function add(dst, src, at = 0, g = 1, sr = 0) { const o = sr ? Math.round(at * sr) : at | 0; const n = Math.min(src.length, dst.length - o); for (let i = Math.max(0, -o); i < n; i++) dst[o + i] += src[i] * g; return dst; }
export function drive(x, g) { const n = 1 / Math.tanh(Math.min(g, 3)); for (let i = 0; i < x.length; i++) x[i] = Math.tanh(x[i] * g) * n; return x; }
/** Seno com frequência função(t). */
export function tone(sec, sr, f, wave = null) { const b = buf(sec, sr); let ph = 0; const fn = typeof f === 'function' ? f : null; for (let i = 0; i < b.length; i++) { ph += (fn ? fn(i / sr) : f) / sr; if (ph > 1) ph -= Math.floor(ph); b[i] = wave ? wave(ph) : Math.sin(ph * TAU); } return b; }

/** Síntese modal: soma de senóides amortecidas. modes: [[f, amp, t60, atraso?], ...] */
export function modal(sec, sr, modes, rng) {
  const b = buf(sec, sr);
  for (const [f, a, t60, dl = 0] of modes) {
    if (f > sr * 0.46) continue;
    const r = Math.exp(-6.908 / (t60 * sr)), w = TAU * f / sr, c = 2 * r * Math.cos(w), r2 = r * r, ph = rng ? rng() * 0.6 : 0;
    let y1 = a * Math.sin(ph - w) / r, y2 = a * Math.sin(ph - 2 * w) / r2; const o = (dl * sr) | 0, end = Math.min(b.length, o + ((t60 * 1.1 * sr) | 0));
    for (let i = o; i < end; i++) { const y = c * y1 - r2 * y2; y2 = y1; y1 = y; b[i] += y; }
  }
  return b;
}

/** Corda dedilhada (Karplus-Strong estendido) com posição de toque e corpo. */
export function pluck(sec, sr, f, rng, { bright = 0.5, t60 = 3, pos = 0.21 } = {}) {
  const out = buf(sec, sr); const damp = 0.5 * (1 - bright) * 0.6; // peso do filtro de laço
  const period = sr / f, delay = period - damp / 1; // atraso de fase do filtro (1-d) + d z^-1 ≈ d
  const N = Math.floor(delay - 0.2), frac = delay - N, ap = (1 - frac) / (1 + frac);
  const line = new Float32Array(N); let lp = 0; const k = 0.18 + bright * 0.6;
  for (let i = 0; i < N; i++) { lp += k * ((rng() * 2 - 1) - lp); line[i] = lp; }
  const p = Math.max(1, Math.round(N * pos)); const ex = line.slice(); let mean = 0;
  for (let i = 0; i < N; i++) { line[i] = ex[i] - ex[(i + p) % N]; mean += line[i]; } mean /= N; for (let i = 0; i < N; i++) line[i] -= mean;
  const g = Math.pow(0.001, period / (t60 * sr)); let prev = 0, ax = 0, ay = 0, j = 0;
  for (let i = 0; i < out.length; i++) {
    const x = line[j]; const y = g * ((1 - damp) * x + damp * prev); prev = x;
    const z = ap * y + ax - ap * ay; ax = y; ay = z; line[j] = z; out[i] = x; if (++j === N) j = 0;
  }
  return out;
}

/**
 * Voz por formantes. f0(t), forms(t) → [[freq, ganho, largura]...] ; rough 0..1 (subarmônicos), breath 0..1.
 */
export function voice(sec, sr, rng, { f0, forms, breath = 0.1, rough = 0, tilt = 0.5, jitter = 0.01, amp = null }) {
  const out = buf(sec, sr); const n = forms(0).length; const fl = Array.from({ length: n }, () => new SVF(sr)), gains = new Float32Array(n);
  let ph = 0, lp = 0, jit = 0, sub = 1, rv = 1;
  for (let i = 0; i < out.length; i++) {
    const t = i / sr;
    if ((i & 31) === 0) { const F = forms(t); for (let k = 0; k < n; k++) { fl[k].set(F[k][0], F[k][0] / F[k][2]); gains[k] = F[k][1]; } }
    const f = f0(t) * (1 + jit); ph += f / sr;
    if (ph >= 1) { ph -= 1; jit = jitter * rng.bi(); sub = -sub; rv = 1 - rough * rng() * 0.9; }
    // pulso glotal: dente de serra suavizado + fechamento abrupto
    let s = ph < 0.6 ? Math.sin(Math.PI * ph / 0.6) : -0.9 * Math.sin(Math.PI * (ph - 0.6) / 0.4) * (1 - ph) * 2.2;
    s *= rv * (1 - rough * 0.45 * (sub > 0 ? 1 : 0)); lp += tilt * (s - lp);
    const src = (s * (1 - tilt * 0) - lp * 0.35) * (1 - breath) + (rng() * 2 - 1) * breath * (0.45 + 0.55 * (ph < 0.6 ? 1 : 0.3));
    let y = 0; for (let k = 0; k < n; k++) { fl[k].run(src); y += fl[k].bp * gains[k]; }
    out[i] = y * (amp ? amp(t) : 1);
  }
  return out;
}

/** Grãos espalhados: chama gen(k) → {t, x, g} e soma. */
export function scatter(dst, sr, count, gen) { for (let k = 0; k < count; k++) { const e = gen(k); if (e) add(dst, e.x, e.t, e.g ?? 1, sr); } return dst; }

/** Remove DC, normaliza pelo volume percebido de curto prazo (RMS máx. em 40 ms) com teto de pico e suaviza as pontas. */
export function finish(x, sr, { rms = 0.22, peak = 0.92, fadeIn = 0.0015, fadeOut = 0.012 } = {}) {
  filt(x, sr, 'hp', 28, 0.7);
  const w = (0.04 * sr) | 0; let s = 0, best = 0, pk = 0;
  for (let i = 0; i < x.length; i++) { if (!Number.isFinite(x[i])) x[i] = 0; const a = Math.abs(x[i]); if (a > pk) pk = a; s += x[i] * x[i]; if (i >= w) s -= x[i - w] * x[i - w]; if (s > best) best = s; }
  const g = Math.min(rms / Math.sqrt(best / w + 1e-12), peak / (pk + 1e-9));
  const fi = Math.max(1, (fadeIn * sr) | 0), fo = Math.max(1, (fadeOut * sr) | 0), n = x.length;
  for (let i = 0; i < n; i++) { let e = g; if (i < fi) e *= i / fi; if (i > n - fo) e *= (n - 1 - i) / fo; x[i] *= e; }
  return x;
}
/** Normaliza um laço por RMS (sem mexer nas pontas). */
export function normLoop(x, rms = 0.14) { let s = 0; for (let i = 0; i < x.length; i++) s += x[i] * x[i]; const g = rms / Math.sqrt(s / x.length + 1e-12); for (let i = 0; i < x.length; i++) x[i] *= g; return x; }
