// Instrumentos musicais: cada um vira um conjunto de amostras sintetizadas (uma a cada ~4 semitons).
// Laços (loop) são perfeitos por construção; os percussivos/dedilhados são amostras de disparo único.
import { TAU, mtof, ftom, padLoop, normLoop, finish, modal , noise, filt, env, ad, tone, add, buf, makeRng, hash, drive } from './dsp.js';

const range = (a, b, s) => { const r = []; for (let m = a; m <= b; m += s) r.push(m); return r; };
const bump = (f, c, w, g) => { const d = Math.log2(f / c) / w; return g * Math.exp(-d * d); };

// Resposta aproximada do corpo de cordas de arco.
const bodyCurve = (f, s = 1) => 0.28 + bump(f, 290 * s, 0.35, 0.9) + bump(f, 480 * s, 0.3, 0.8) + bump(f, 950 * s, 0.4, 0.6) + bump(f, 2300 * s, 0.55, 0.75);
const formants = (list) => (f) => { let v = 0.004; for (const [c, w, g] of list) { const d = (f - c) / w; v += g / (1 + d * d); } return v; };
const AH = formants([[730, 95, 1], [1180, 110, 0.55], [2750, 190, 0.16], [3400, 220, 0.11], [4600, 400, 0.03]]);
const SOP = formants([[560, 120, 1], [1050, 130, 0.5], [2900, 220, 0.2], [3700, 300, 0.12]]);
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

// cada instrumento: sr [completo, leve] (Hz), n [completo, leve] (amostras do laço), roots (notas amostradas), low (notas no perfil leve)
const every2 = (a) => a.filter((_, i) => i % 2 === 0 || i === a.length - 1);
const I = (o) => ({ n: [1 << 16, 1 << 15], sr: [24000, 16000], low: every2(o.roots), ...o });

export const INSTRUMENTS = {
  // ----- sustentados (laço) -----
  strings: I({ loop: true, roots: range(53, 89, 4), gen: (m, N, sr, r) => pad(m, N, sr, r, { slope: 1.0, bw: 28, shape: (f) => bodyCurve(f) / (1 + (f / 3000) ** 2), noise: [{ lo: 1800, hi: 6000, a: 0.05 }] }) }),
  warm: I({ loop: true, roots: range(47, 67, 5), sr: [16000, 8000], n: [1 << 16, 1 << 14], gen: (m, N, sr, r) => pad(m, N, sr, r, { slope: 1.7, bw: 42, max: 3500, shape: (f) => 1 / (1 + (f / 1100) ** 2) }) }),
  // drone que respira: uníssonos quase afinados batendo devagar, quinta oca e um sopro grave
  drone: I({ loop: true, roots: [26, 38], low: [26, 38], sr: [16000, 8000], n: [1 << 17, 1 << 15], gen: (m, N, sr, r) => {
    const f = mtof(m), P = []; for (const [k, a] of [[1, 1], [2, 0.7], [3, 0.42], [4, 0.2], [5, 0.05], [6, 0.12], [8, 0.07], [9, 0.05]]) { P.push({ f: f * k, a, bw: 0.3 }, { f: f * k * 1.0045, a: a * 0.7, bw: 0.3 }, { f: f * k * 0.9962, a: a * 0.5, bw: 0.3 }); }
    const x = padLoop(N, sr, P, r, [{ lo: 60, hi: 700, a: 0.5 }]); for (let i = 0; i < N; i++) { const p = TAU * i / N; x[i] *= 0.8 + 0.2 * Math.sin(p) ; } return normLoop(x); } }),
  choir: I({ loop: true, roots: range(48, 84, 4), low: range(50, 82, 8), gen: (m, N, sr, r) => pad(m, N, sr, r, { slope: 0.75, bw: 34, spread: 0.85, max: 6000, shape: AH, noise: [{ lo: 700, hi: 4500, a: 0.02 }] }) }),
  oo: I({ loop: true, roots: range(47, 71, 4), sr: [16000, 11025], gen: (m, N, sr, r) => pad(m, N, sr, r, { slope: 0.8, bw: 34, spread: 0.9, max: 4500, shape: OO, noise: [{ lo: 400, hi: 2200, a: 0.03 }] }) }),
  // coro sussurrado: sopro com formantes de vogal, em sílabas que nunca formam uma palavra
  whisper: I({ loop: true, roots: [52, 64, 76], low: [64], n: [1 << 17, 1 << 16], gen: (m, N, sr, r) => {
    const f0 = mtof(m), P = []; for (let h = 1; h * f0 < 5000; h++) P.push({ f: h * f0, a: Math.pow(h, -0.7) * AH(h * f0) * 0.45, bw: 0.09 * f0 * Math.pow(h, 0.9) });
    const lay = (bands, k) => { const x = normLoop(padLoop(N, sr, k === 0 ? P : [], r, bands), 1); const c = [r.pick([5, 6, 7]), r.pick([9, 11]), r.pick([2, 3])], q = [r() * 6, r() * 6, r() * 6]; for (let i = 0; i < N; i++) { const p = TAU * i / N; const e = 0.5 + 0.28 * Math.sin(c[0] * p + q[0]) + 0.17 * Math.sin(c[1] * p + q[1]) + 0.12 * Math.sin(c[2] * p + q[2]); x[i] *= e * e; } return x; };
    const a = lay([{ lo: 550, hi: 1000, a: 1 }, { lo: 1000, hi: 1500, a: 0.7 }, { lo: 2400, hi: 3300, a: 0.45 }], 0), b = lay([{ lo: 300, hi: 600, a: 0.7 }, { lo: 1900, hi: 2800, a: 0.7 }], 1), s = lay([{ lo: 4200, hi: 7600, a: 1 }], 2);
    for (let i = 0; i < N; i++) a[i] += b[i] * 0.7 + s[i] * s[i] * Math.sign(s[i]) * 0.12; return normLoop(a); } }),
  // órgão: principais de 16', 8', 4', 2⅔' e 2' levemente fora do uníssono
  organ: I({ loop: true, roots: range(36, 78, 6), low: [36, 45, 54, 63, 72], gen: (m, N, sr, r) => {
    const f = mtof(m), P = []; for (const [k, a, d] of [[0.5, 0.5, 1.0007], [1, 1, 1], [1, 0.6, 1.0022], [2, 0.62, 0.9988], [3, 0.26, 1.0011], [4, 0.34, 1.0016]]) for (let h = 1; h < 9 && f * k * h < 7500; h++) P.push({ f: f * k * h * d, a: a * Math.pow(h, -1.35) / (1 + (f * k * h / 3600) ** 2), bw: 0.35 });
    return normLoop(padLoop(N, sr, P, r, [{ lo: f * 2, hi: f * 2 + 2600, a: 0.03 }])); } }),
  glass: I({ loop: true, roots: range(52, 88, 6), sr: [22050, 16000], gen: (m, N, sr, r) => { const f = mtof(m); return normLoop(padLoop(N, sr, [[1, 1, 3], [1.006, 0.5, 2], [2.0, 0.12, 4], [2.76, 0.3, 5], [5.4, 0.1, 9], [8.9, 0.03, 14]].map(([k, a, bw]) => ({ f: f * k, a, bw })), r, [{ lo: f * 1.5, hi: Math.min(f * 4, sr * 0.45), a: 0.05 }])); } }),
  bass: I({ loop: true, mono: true, roots: range(32, 48, 4), sr: [11025, 8000], n: [1 << 15, 1 << 14], gen: (m, N, sr, r) => pad(m, N, sr, r, { slope: 1.25, bw: 11, max: 1800, shape: (f) => (0.5 + bump(f, 110, 0.7, 1) + bump(f, 420, 0.5, 0.5)) / (1 + (f / 700) ** 2) }) }),
  horn: I({ loop: true, roots: range(49, 73, 6), sr: [22050, 14000], gen: (m, N, sr, r) => pad(m, N, sr, r, { slope: 0.7, bw: 11, max: 6000, shape: (f) => (0.2 + bump(f, 480, 0.9, 1)) / (1 + (f / 1600) ** 2.6) }) }),
  cello: I({ loop: true, mono: true, roots: range(53, 77, 4), gen: (m, N, sr, r) => solo(m, N, sr, r, { slope: 0.95, shape: (f) => bodyCurve(f, m > 60 ? 1.15 : 0.9) / (1 + (f / 3400) ** 2), nzLo: 1500, nzHi: 6500, nz: 0.026 }) }),
  // voz feminina solitária, vogal entre "a" e "u"
  soprano: I({ loop: true, mono: true, roots: range(64, 88, 4), low: [66, 72, 78, 84], gen: (m, N, sr, r) => solo(m, N, sr, r, { slope: 0.55, shape: SOP, vib: 5.5, depth: 34, max: 6500, nzLo: 900, nzHi: 6000, nz: 0.03, am: 0.12 }) }),
  // ----- disparo único -----
  // piano de feltro numa sala enorme: cordas duplas que já perderam a afinação
  piano: I({ roots: range(33, 87, 6), low: range(33, 87, 9), gen: (m, N, sr, r) => {
    const f = mtof(m), t = Math.min(4.2, 6.5 * Math.pow(2, -(m - 33) / 26)), M = []; const det = Math.pow(2, (r.pick([-1, 1]) * r.range(3, 7)) / 1200);
    for (let n = 1; n < 22; n++) { const fn = f * n * Math.sqrt(1 + 0.00038 * n * n); if (fn > sr * 0.45) break; const a = Math.abs(Math.sin(Math.PI * n * 0.127)) * Math.pow(n, -0.85) * Math.exp(-fn / 1500), d = t * 1.5 / (1 + 0.22 * n); M.push([fn, a * 0.75, d * 0.34], [fn, a * 0.3, d], [fn * det, a * 0.42, d * 0.8]); }
    const x = modal(t, sr, M, r); add(x, env(filt(noise(0.09, sr, r), sr, 'lp', 420, 0.7), sr, ad(0.002, 0.07)), 0, 0.22); for (let i = 0, k = (0.006 * sr) | 0; i < k; i++) x[i] *= i / k; return finish(x, sr, { rms: 0.22, peak: 0.8, fadeOut: 0.5 }); } }),
  // o mesmo piano ao contrário: a nota é sugada para dentro do silêncio
  revpiano: I({ roots: [50, 62, 74], low: [50, 68], gen: (m, N, sr, r) => { const x = INSTRUMENTS.piano.gen(m, N, sr, r).subarray(0, (2.4 * sr) | 0).slice(); filt(x, sr, 'lp', 2600, 0.6); x.reverse(); return finish(x, sr, { rms: 0.2, peak: 0.75, fadeIn: 0.5, fadeOut: 0.02 }); } }),
  // caixinha de música velha: lâminas tortas (cada nota com seu erro), pino arranhando
  box: I({ roots: range(62, 95, 3), low: range(62, 95, 6), sr: [32000, 22050], gen: (m, N, sr, r) => { const f = mtof(m) * Math.pow(2, r.range(-15, 15) / 1200); const x = modal(2.1, sr, [[f, 1, 2.2], [f * 1.0045, 0.5, 1.8], [f * 2.76, 0.16, 0.7], [f * 5.4, 0.17, 0.3], [f * 8.93, 0.06, 0.1]], r); add(x, env(filt(noise(0.03, sr, r), sr, 'bp', 4800, 1.8), sr, ad(0.0005, 0.014)), 0, 0.22); add(x, modal(0.09, sr, [[640, 0.09, 0.05], [1310, 0.07, 0.04]], r)); return finish(x, sr, { rms: 0.2, peak: 0.7, fadeOut: 0.3 }); } }),
  bell: I({ roots: range(72, 90, 9), low: [72, 84], sr: [22050, 16000], gen: (m, N, sr, r) => { const f = mtof(m); return finish(modal(3.2, sr, [[f * 0.5, 0.35, 4.5], [f, 1, 3.6], [f * 1.006, 0.5, 3.3], [f * 1.2, 0.4, 2.4], [f * 1.5, 0.2, 1.8], [f * 2.0, 0.55, 2.0], [f * 2.51, 0.16, 1], [f * 3.01, 0.2, 0.8], [f * 4.1, 0.13, 0.5], [f * 5.4, 0.08, 0.25]], r), sr, { rms: 0.2, peak: 0.7, fadeOut: 0.6 }); } }),
  toll: I({ roots: [38], low: [38], sr: [16000, 11025], gen: (m, N, sr, r) => { const f = mtof(m) * 2; const P = [[0.5, 0.9, 8], [1, 0.8, 6], [1.007, 0.5, 5.6], [1.19, 0.75, 5], [1.5, 0.3, 3], [2, 0.75, 3.4], [2.013, 0.35, 3], [2.52, 0.25, 1.6], [2.66, 0.2, 1.5], [3.01, 0.3, 1.3], [4.17, 0.2, 0.8], [5.43, 0.12, 0.5], [6.8, 0.07, 0.3]]; const x = modal(6, sr, P.map(([k, a, t]) => [f * k, a, t]), r); return finish(x, sr, { rms: 0.24, peak: 0.8, fadeOut: 1.5 }); } }),
  stac: I({ roots: range(36, 76, 4), gen: (m, N, sr, r) => {
    const n = 1 << 14; const f0 = mtof(m), parts = []; for (let h = 1; h * f0 < Math.min(8500, sr * 0.45); h++) parts.push({ f: h * f0, a: Math.pow(h, -0.85) * bodyCurve(h * f0), bw: (Math.pow(2, 13 / 1200) - 1) * f0 * Math.pow(h, 0.8) });
    const src = normLoop(padLoop(n, sr, parts, r), 0.2), x = buf(0.45, sr); for (let i = 0; i < x.length; i++) x[i] = src[i % n];
    filt(x, sr, 'lp', (t) => 700 + 5200 * Math.exp(-t * 14), 0.7); env(x, sr, (t) => Math.min(1, t / 0.007) * (0.25 * Math.exp(-t * 7) + 0.75 * Math.exp(-t * 17)));
    add(x, env(filt(noise(0.05, sr, r), sr, 'bp', 2600, 0.8), sr, ad(0.002, 0.045)), 0, 0.1); return finish(x, sr, { rms: 0.24, peak: 0.85, fadeOut: 0.06 }); } }),
  timp: I({ roots: [36, 41, 46], low: [38, 45], sr: [16000, 11025], gen: (m, N, sr, r) => { const f = mtof(m); const x = modal(2, sr, [[f, 1, 2.1], [f * 1.504, 0.55, 1.5], [f * 1.742, 0.18, 0.7], [f * 2.0, 0.35, 1.1], [f * 2.245, 0.12, 0.5], [f * 2.494, 0.2, 0.8], [f * 2.98, 0.1, 0.5]], r); add(x, env(filt(noise(0.12, sr, r), sr, 'lp', 900, 0.8), sr, ad(0.001, 0.09)), 0, 0.9); return finish(x, sr, { rms: 0.3, peak: 0.9, fadeOut: 0.3 }); } }),
};

const taiko = (f, t60, click, sec) => (sr, r) => {
  const k = r.range(0.97, 1.03); const x = env(tone(sec, sr, (t) => f * k * (1 + 0.75 * Math.exp(-t * 38))), sr, ad(0.0012, t60));
  add(x, modal(sec, sr, [[f * 1.59, 0.35, t60 * 0.55], [f * 2.14, 0.22, t60 * 0.4], [f * 2.65, 0.12, t60 * 0.3], [f * 3.6, 0.08, t60 * 0.2]], r));
  add(x, env(filt(noise(0.09, sr, r), sr, 'bp', click, 0.7), sr, ad(0.0008, 0.06)), 0, 1.1); drive(x, 1.4); return finish(x, sr, { rms: 0.32, peak: 0.92, fadeOut: 0.08 });
};
const cymbalModes = (r, n, lo, hi, tl, th) => { const m = []; for (let i = 0; i < n; i++) { const u = r(), f = lo * Math.pow(hi / lo, u); m.push([f, (0.3 + r() * 0.7) / Math.sqrt(n), tl + (th - tl) * u * r.range(0.8, 1.2)]); } return m; };

/** Percussão sem altura definida: nome → {n variações, gen(sr, rng)} */
export const DRUMS = {
  odaiko: { n: 2, dark: 1, gen: taiko(52, 1.3, 420, 1.4) },
  taiko: { n: 2, dark: 1, gen: taiko(84, 0.6, 900, 0.75) },
  tom: { n: 2, gen: taiko(132, 0.42, 1500, 0.5) },
  rim: { n: 2, gen: (sr, r) => finish(modal(0.14, sr, [[r.range(1150, 1250), 1, 0.05], [1890, 0.6, 0.04], [2900, 0.4, 0.03], [420, 0.5, 0.06]], r), sr, { rms: 0.2, peak: 0.8 }) },
  // coração: duas pancadas moles, ouvidas de dentro do peito
  heart: { n: 1, dark: 1, gen: (sr, r) => { const x = buf(0.75, sr); for (const [t, g, f] of [[0, 1, 48], [0.26, 0.66, 42]]) add(x, env(tone(0.4, sr, (tt) => f * (1 + 0.9 * Math.exp(-tt * 34)), (p) => Math.sin(p * TAU) + 0.3 * Math.sin(2 * p * TAU)), sr, ad(0.012, 0.3)), t, g, sr); add(x, env(filt(noise(0.7, sr, r), sr, 'lp', 160, 0.8), sr, (t) => Math.exp(-t * 14)), 0, 0.6); return finish(x, sr, { rms: 0.3, peak: 0.85, fadeOut: 0.08 }); } },
  // corrente arrastada que bate: percussão metálica ritual
  chain: { n: 2, gen: (sr, r) => { const x = buf(0.55, sr); for (let k = 0; k < 11; k++) { const f = r.range(900, 2600); add(x, modal(0.2, sr, [[f, 1, 0.14], [f * 1.52, 0.7, 0.1], [f * 2.61, 0.5, 0.07]], r), Math.pow(r(), 1.8) * 0.3, r.range(0.25, 1), sr); } add(x, env(filt(noise(0.2, sr, r), sr, 'bp', 3000, 0.7), sr, ad(0.001, 0.14)), 0, 0.6); add(x, modal(0.4, sr, [[311, 0.6, 0.3], [523, 0.5, 0.22]], r)); return finish(x, sr, { rms: 0.2, peak: 0.8, fadeOut: 0.08 }); } },
  crash: { n: 1, gen: (sr, r) => { const x = modal(2.4, sr, cymbalModes(r, 70, 240, 11000, 3, 1.3), r); add(x, env(filt(noise(2.4, sr, r), sr, 'hp', 3200, 0.6), sr, ad(0.002, 1.8)), 0, 0.35); return finish(x, sr, { rms: 0.2, peak: 0.85, fadeOut: 0.6 }); } },
  swell: { n: 1, gen: (sr, r) => { const x = add(filt(noise(2.4, sr, r), sr, 'bp', (t) => 1500 + 2600 * t, 0.5), modal(2.4, sr, cymbalModes(r, 40, 400, 11000, 30, 30), r), 0, 0.7); env(x, sr, (t) => Math.pow(Math.min(1, t / 2.1), 3) * (t > 2.1 ? Math.exp(-(t - 2.1) * 14) : 1)); return finish(x, sr, { rms: 0.2, peak: 0.8, fadeOut: 0.05 }); } },
  anvil: { n: 2, gen: (sr, r) => finish(modal(0.9, sr, [[1480, 0.6, 0.7], [2210, 0.8, 0.55], [3340, 0.7, 0.45], [4720, 0.5, 0.3], [6100, 0.35, 0.2], [860, 0.3, 0.2]].map(([f, a, t]) => [f * r.range(0.99, 1.01), a, t]), r), sr, { rms: 0.16, peak: 0.7, fadeOut: 0.1 }) },
};

export function instrumentJob(name, root, low) {
  const d = INSTRUMENTS[name], k = low ? 1 : 0, sr = d.sr[k], rng = makeRng(hash(name + root)); const o = d.gen(root, d.n[k], sr, rng);
  return o.x ? { x: o.x, root: o.root, sr } : { x: o, root, sr };
}
export function drumJob(name, v, low) { const d = DRUMS[name], sr = low ? (d.dark ? 11025 : 22050) : d.dark ? 24000 : 32000; return { x: d.gen(sr, makeRng(hash(name) + v * 7919)), root: 60, sr }; }
