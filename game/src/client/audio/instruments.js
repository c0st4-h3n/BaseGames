// Instrumentos musicais: cada um vira um conjunto de amostras sintetizadas (uma a cada ~4 semitons).
// Laços (loop) são perfeitos por construção; os percussivos/dedilhados são amostras de disparo único.
import { TAU, mtof, ftom, padLoop, normLoop, finish, modal, pluck, noise, filt, env, ad, tone, add, buf, makeRng, hash, drive } from './dsp.js';

const range = (a, b, s) => { const r = []; for (let m = a; m <= b; m += s) r.push(m); return r; };
const bump = (f, c, w, g) => { const d = Math.log2(f / c) / w; return g * Math.exp(-d * d); };

// Resposta aproximada do corpo de cordas de arco.
const bodyCurve = (f, s = 1) => 0.28 + bump(f, 290 * s, 0.35, 0.9) + bump(f, 480 * s, 0.3, 0.8) + bump(f, 950 * s, 0.4, 0.6) + bump(f, 2300 * s, 0.55, 0.75);
const formants = (list) => (f) => { let v = 0.004; for (const [c, w, g] of list) { const d = (f - c) / w; v += g / (1 + d * d); } return v; };
const AH = formants([[730, 95, 1], [1180, 110, 0.55], [2750, 190, 0.16], [3400, 220, 0.11], [4600, 400, 0.03]]);
const OO = formants([[360, 80, 1], [790, 100, 0.22], [2500, 200, 0.02], [3300, 260, 0.012]]);

function pad(m, N, sr, rng, { slope, bw, spread = 0.7, shape, max = 9000, noise: nz, even = 1, sub = 0 }) {
  const f0 = mtof(m), parts = [];
  for (let h = 1; h * f0 < Math.min(max, sr * 0.45); h++) { const f = h * f0; parts.push({ f, a: Math.pow(h, -slope) * shape(f) * (h % 2 === 0 ? even : 1), bw: (Math.pow(2, bw / 1200) - 1) * f0 * Math.pow(h, spread) }); }
  if (sub) parts.push({ f: f0 / 2, a: sub, bw: 0.4 });
  return normLoop(padLoop(N, sr, parts, rng, nz));
}

/** Solista com vibrato embutido: as parciais atravessam as ressonâncias do corpo enquanto oscilam (AM natural). */
function solo(m, N, sr, rng, { slope, shape, vib = 5.4, depth = 15, max = 8000, nzLo, nzHi, nz = 0.02, am = 0.06, harm = null }) {
  const L = N / sr, f0 = Math.round(mtof(m) * L) / L, cyc = Math.round(vib * L), fv = cyc / L; const out = new Float32Array(N);
  const beta = f0 * (Math.pow(2, depth / 1200) - 1) / fv; // índice de modulação de fase
  const pm = new Float32Array(N), dv = new Float32Array(N);
  for (let i = 0; i < N; i++) { const a = 1 + 0.25 * Math.sin(TAU * i / N); const p = TAU * cyc * i / N; pm[i] = beta * a * Math.sin(p) / TAU; dv[i] = Math.cos(p); }
  for (let h = 1; h * f0 < Math.min(max, sr * 0.45); h++) {
    const f = f0 * h, dd = depth / 1200; const base = harm ? (harm[h - 1] || 0) : Math.pow(h, -slope); if (!base) continue;
    const a0 = base * shape(f), a1 = base * shape(f * Math.pow(2, dd)), da = (a1 - a0); const ph = rng(); const wob = am * rng(), wp = rng() * TAU, wc = 1 + (rng() * 3 | 0), k = f0 * h / sr;
    for (let i = 0; i < N; i++) { let p = k * i + pm[i] * h + ph; p -= Math.floor(p); out[i] += (a0 + da * dv[i]) * (1 + wob * Math.sin(TAU * wc * i / N + wp)) * Math.sin(TAU * p); }
  }
  normLoop(out, 1);
  if (nz) { const n = normLoop(padLoop(N, sr, [], rng, [{ lo: nzLo, hi: nzHi, a: 1 }]), nz); for (let i = 0; i < N; i++) out[i] += n[i]; }
  normLoop(out);
  return { x: out, root: ftom(f0) };
}

export const INSTRUMENTS = {
  // ----- sustentados (laço) -----
  strings: { loop: true, roots: range(36, 84, 4), gen: (m, N, sr, r) => pad(m, N, sr, r, { slope: 0.95, bw: 26, shape: (f) => bodyCurve(f) / (1 + (f / 3600) ** 2), noise: [{ lo: 1800, hi: 6000, a: 0.05 }] }) },
  warm: { loop: true, roots: range(36, 76, 5), gen: (m, N, sr, r) => pad(m, N, sr, r, { slope: 1.7, bw: 38, max: 3500, shape: (f) => 1 / (1 + (f / 1100) ** 2) }) },
  choir: { loop: true, roots: range(45, 81, 4), gen: (m, N, sr, r) => pad(m, N, sr, r, { slope: 0.75, bw: 34, spread: 0.85, max: 6000, shape: AH, noise: [{ lo: 700, hi: 4500, a: 0.02 }] }) },
  oo: { loop: true, roots: range(45, 81, 4), gen: (m, N, sr, r) => pad(m, N, sr, r, { slope: 0.8, bw: 30, spread: 0.85, max: 4500, shape: OO, noise: [{ lo: 400, hi: 2200, a: 0.02 }] }) },
  glass: { loop: true, roots: range(52, 88, 6), gen: (m, N, sr, r) => { const f = mtof(m); return normLoop(padLoop(N, sr, [[1, 1, 3], [1.006, 0.5, 2], [2.0, 0.12, 4], [2.76, 0.3, 5], [5.4, 0.1, 9], [8.9, 0.03, 14]].map(([k, a, bw]) => ({ f: f * k, a, bw })), r, [{ lo: f * 1.5, hi: f * 4, a: 0.05 }])); } },
  bass: { loop: true, mono: true, roots: range(24, 48, 4), gen: (m, N, sr, r) => pad(m, N, sr, r, { slope: 1.25, bw: 11, max: 1800, shape: (f) => (0.5 + bump(f, 110, 0.7, 1) + bump(f, 420, 0.5, 0.5)) / (1 + (f / 700) ** 2) }) },
  horn: { loop: true, roots: range(36, 76, 4), gen: (m, N, sr, r) => pad(m, N, sr, r, { slope: 0.7, bw: 11, max: 6500, shape: (f) => (0.2 + bump(f, 480, 0.9, 1)) / (1 + (f / 1700) ** 2.6) }) },
  cello: { loop: true, mono: true, roots: range(45, 81, 4), gen: (m, N, sr, r) => solo(m, N, sr, r, { slope: 0.95, shape: (f) => bodyCurve(f, m > 60 ? 1.15 : 0.9) / (1 + (f / 3800) ** 2), nzLo: 1500, nzHi: 6500, nz: 0.022 }) },
  flute: { loop: true, mono: true, roots: range(60, 90, 5), gen: (m, N, sr, r) => solo(m, N, sr, r, { harm: [1, 0.42, 0.2, 0.09, 0.05, 0.02], shape: () => 1, vib: 4.9, depth: 11, nzLo: mtof(m) * 0.9, nzHi: mtof(m) * 4 + 1500, nz: 0.055, am: 0.12 }) },
  // ----- disparo único -----
  harp: { roots: range(38, 86, 4), gen: (m, N, sr, r) => {
    const f = mtof(m), t60 = 6.5 * Math.pow(2, -(m - 38) / 22), d = Math.min(3.6, t60 * 0.75); const x = pluck(d, sr, f, r, { bright: 0.52 + (86 - m) * 0.005, t60, pos: 0.29 });
    add(x, modal(0.12, sr, [[190, 0.05, 0.1], [310, 0.03, 0.08]], r)); filt(x, sr, 'lp', Math.min(10000, 4200 + f * 4), 0.6); return finish(x, sr, { rms: 0.24, peak: 0.8, fadeOut: 0.25 }); } },
  box: { roots: range(64, 94, 5), gen: (m, N, sr, r) => { const f = mtof(m); const x = modal(2.4, sr, [[f, 1, 2.6], [f * 1.002, 0.35, 2.2], [f * 3.02, 0.22, 0.9], [f * 5.9, 0.12, 0.35], [f * 9.1, 0.05, 0.12]], r); add(x, filt(env(noise(0.02, sr, r), sr, ad(0.0005, 0.012)), sr, 'bp', 5200, 1.5), 0, 0.12); return finish(x, sr, { rms: 0.2, peak: 0.7, fadeOut: 0.3 }); } },
  bell: { roots: range(50, 86, 6), gen: (m, N, sr, r) => { const f = mtof(m); return finish(modal(3.6, sr, [[f * 0.5, 0.35, 4.5], [f, 1, 3.6], [f * 1.003, 0.4, 3.3], [f * 1.2, 0.35, 2.4], [f * 1.5, 0.2, 1.8], [f * 2.0, 0.55, 2.0], [f * 2.51, 0.16, 1], [f * 3.01, 0.2, 0.8], [f * 4.1, 0.13, 0.5], [f * 5.4, 0.08, 0.25]], r), sr, { rms: 0.2, peak: 0.7, fadeOut: 0.6 }); } },
  toll: { roots: [38], gen: (m, N, sr, r) => { const f = mtof(m) * 2; const P = [[0.5, 0.9, 7], [1, 0.8, 5], [1.004, 0.4, 4.8], [1.19, 0.7, 4.2], [1.5, 0.3, 2.6], [2, 0.75, 3], [2.006, 0.3, 2.8], [2.52, 0.25, 1.6], [2.66, 0.2, 1.5], [3.01, 0.3, 1.3], [4.17, 0.2, 0.8], [5.43, 0.12, 0.5], [6.8, 0.07, 0.3]]; const x = modal(5.5, sr, P.map(([k, a, t]) => [f * k, a, t]), r); return finish(x, sr, { rms: 0.24, peak: 0.8, fadeOut: 1.2 }); } },
  stac: { roots: range(36, 76, 4), gen: (m, N, sr, r) => {
    const n = 1 << 14; const f0 = mtof(m), parts = []; for (let h = 1; h * f0 < 8500; h++) parts.push({ f: h * f0, a: Math.pow(h, -0.85) * bodyCurve(h * f0), bw: (Math.pow(2, 13 / 1200) - 1) * f0 * Math.pow(h, 0.8) });
    const src = normLoop(padLoop(n, sr, parts, r), 0.2), x = buf(0.5, sr); for (let i = 0; i < x.length; i++) x[i] = src[i % n];
    filt(x, sr, 'lp', (t) => 700 + 5200 * Math.exp(-t * 14), 0.7); env(x, sr, (t) => Math.min(1, t / 0.007) * (0.25 * Math.exp(-t * 7) + 0.75 * Math.exp(-t * 17)));
    add(x, env(filt(noise(0.05, sr, r), sr, 'bp', 2600, 0.8), sr, ad(0.002, 0.045)), 0, 0.1); return finish(x, sr, { rms: 0.24, peak: 0.85, fadeOut: 0.06 }); } },
  timp: { roots: [36, 41, 46], gen: (m, N, sr, r) => { const f = mtof(m); const x = modal(2.2, sr, [[f, 1, 2.1], [f * 1.504, 0.55, 1.5], [f * 1.742, 0.18, 0.7], [f * 2.0, 0.35, 1.1], [f * 2.245, 0.12, 0.5], [f * 2.494, 0.2, 0.8], [f * 2.98, 0.1, 0.5]], r); add(x, env(filt(noise(0.12, sr, r), sr, 'lp', 900, 0.8), sr, ad(0.001, 0.09)), 0, 0.9); return finish(x, sr, { rms: 0.3, peak: 0.9, fadeOut: 0.3 }); } },
};

const taiko = (f, t60, click, sec) => (sr, r) => {
  const k = r.range(0.97, 1.03); const x = env(tone(sec, sr, (t) => f * k * (1 + 0.75 * Math.exp(-t * 38))), sr, ad(0.0012, t60));
  add(x, modal(sec, sr, [[f * 1.59, 0.35, t60 * 0.55], [f * 2.14, 0.22, t60 * 0.4], [f * 2.65, 0.12, t60 * 0.3], [f * 3.6, 0.08, t60 * 0.2]], r));
  add(x, env(filt(noise(0.09, sr, r), sr, 'bp', click, 0.7), sr, ad(0.0008, 0.06)), 0, 1.1); drive(x, 1.4); return finish(x, sr, { rms: 0.32, peak: 0.92, fadeOut: 0.08 });
};
const cymbalModes = (r, n, lo, hi, tl, th) => { const m = []; for (let i = 0; i < n; i++) { const u = r(), f = lo * Math.pow(hi / lo, u); m.push([f, (0.3 + r() * 0.7) / Math.sqrt(n), tl + (th - tl) * u * r.range(0.8, 1.2)]); } return m; };

/** Percussão sem altura definida: nome → {n variações, gen(sr, rng)} */
export const DRUMS = {
  odaiko: { n: 2, gen: taiko(52, 1.3, 420, 1.4) },
  taiko: { n: 3, gen: taiko(84, 0.6, 900, 0.75) },
  tom: { n: 2, gen: taiko(132, 0.42, 1500, 0.5) },
  rim: { n: 2, gen: (sr, r) => finish(modal(0.14, sr, [[r.range(1150, 1250), 1, 0.05], [1890, 0.6, 0.04], [2900, 0.4, 0.03], [420, 0.5, 0.06]], r), sr, { rms: 0.2, peak: 0.8 }) },
  frame: { n: 3, gen: (sr, r) => { const x = env(tone(0.7, sr, (t) => 88 * (1 + 0.18 * Math.exp(-t * 30))), sr, ad(0.004, 0.5)); add(x, env(filt(noise(0.2, sr, r), sr, 'bp', 520, 0.6), sr, ad(0.003, 0.12)), 0, 0.5); return finish(x, sr, { rms: 0.24, peak: 0.8, fadeOut: 0.1 }); } },
  tap: { n: 3, gen: (sr, r) => { const x = env(filt(noise(0.16, sr, r), sr, 'bp', r.range(1200, 1700), 0.9), sr, ad(0.0015, 0.09)); add(x, modal(0.16, sr, [[330, 0.25, 0.09]], r)); return finish(x, sr, { rms: 0.16, peak: 0.6 }); } },
  shaker: { n: 3, gen: (sr, r) => finish(env(filt(noise(0.13, sr, r), sr, 'hp', 5200, 0.8), sr, (t) => Math.pow(Math.sin(Math.PI * Math.min(1, t / 0.13)), 2)), sr, { rms: 0.12, peak: 0.5 }) },
  crash: { n: 1, gen: (sr, r) => { const x = modal(3, sr, cymbalModes(r, 70, 280, 13000, 3, 1.3), r); add(x, env(filt(noise(3, sr, r), sr, 'hp', 3200, 0.6), sr, ad(0.002, 1.8)), 0, 0.35); return finish(x, sr, { rms: 0.2, peak: 0.85, fadeOut: 0.6 }); } },
  swell: { n: 1, gen: (sr, r) => { const x = add(filt(noise(2.4, sr, r), sr, 'bp', (t) => 1500 + 2600 * t, 0.5), modal(2.4, sr, cymbalModes(r, 40, 400, 11000, 30, 30), r), 0, 0.7); env(x, sr, (t) => Math.pow(Math.min(1, t / 2.1), 3) * (t > 2.1 ? Math.exp(-(t - 2.1) * 14) : 1)); return finish(x, sr, { rms: 0.2, peak: 0.8, fadeOut: 0.05 }); } },
  anvil: { n: 2, gen: (sr, r) => finish(modal(0.9, sr, [[1480, 0.6, 0.7], [2210, 0.8, 0.55], [3340, 0.7, 0.45], [4720, 0.5, 0.3], [6100, 0.35, 0.2], [860, 0.3, 0.2]].map(([f, a, t]) => [f * r.range(0.99, 1.01), a, t]), r), sr, { rms: 0.16, peak: 0.7, fadeOut: 0.1 }) },
};

/** Lista de trabalhos de síntese: {key, make(sr, N) → {x, root}}. Ordem = prioridade. */
export function instrumentJob(name, root, sr, loopN) {
  const d = INSTRUMENTS[name], rng = makeRng(hash(name + root));
  const o = d.gen(root, loopN, sr, rng);
  return o.x ? o : { x: o, root };
}
export function drumJob(name, v, sr) { return DRUMS[name].gen(sr, makeRng(hash(name) + v * 7919)); }
