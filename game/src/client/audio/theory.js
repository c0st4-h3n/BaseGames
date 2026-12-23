// Pequena biblioteca de teoria musical: notas, cifras, melodias em texto e condução de vozes.
const PC = { C: 0, D: 2, E: 4, F: 5, G: 7, A: 9, B: 11 };
const QUAL = { '': [0, 4, 7], m: [0, 3, 7], 7: [0, 4, 7, 10], m7: [0, 3, 7, 10], maj7: [0, 4, 7, 11], m7b5: [0, 3, 6, 10], dim: [0, 3, 6], sus4: [0, 5, 7], '7sus4': [0, 5, 7, 10], add9: [0, 2, 4, 7], madd9: [0, 2, 3, 7], m6: [0, 3, 7, 9], 'maj7#11': [0, 4, 6, 11], '7b9': [0, 1, 4, 10], '5': [0, 7] };

export function noteNum(s) { const m = /^([A-G])([#b]?)(-?\d)$/.exec(s); if (!m) throw new Error('nota inválida ' + s); return PC[m[1]] + (m[2] === '#' ? 1 : m[2] === 'b' ? -1 : 0) + 12 * (+m[3] + 1); }

const chordCache = new Map();
/** 'Dm', 'Bb/D', 'Em7b5' → {pcs:[...], root, bass} (classes de altura) */
export function chord(s) {
  let c = chordCache.get(s); if (c) return c;
  const m = /^([A-G][#b]?)([^/]*)(?:\/([A-G][#b]?))?$/.exec(s); const p = (n) => (PC[n[0]] + (n[1] === '#' ? 1 : n[1] === 'b' ? 11 : 0)) % 12;
  const q = QUAL[m[2]]; if (!q) throw new Error('cifra inválida ' + s); const root = p(m[1]);
  c = { name: s, root, bass: m[3] ? p(m[3]) : root, pcs: q.map((i) => (root + i) % 12), minor: q.includes(3) }; chordCache.set(s, c); return c;
}

/** "D4:1 A4:1.5 r:.5 | ..." → [[{m,b,d}...] por compasso] */
export function melody(s, bpb) {
  return s.split('|').map((bar, bi) => { let b = 0; const out = []; for (const tok of bar.trim().split(/\s+/)) { if (!tok) continue; const [n, d] = tok.split(':'); const dur = +d; if (n !== 'r') out.push({ m: noteNum(n), b, d: dur }); b += dur; } if (b > 0 && Math.abs(b - bpb) > 1e-6) throw new Error(`compasso ${bi + 1} tem ${b} tempos: ${bar}`); return out; });
}

/** Conduz `n` vozes pelos acordes minimizando o movimento; evita dobrar a fundamental de forma pesada. */
export function voiceLead(names, lo, hi, n = 3) {
  const out = []; let prev = null; const mid = (lo + hi) / 2;
  for (const nm of names) {
    const c = chord(nm); const cand = []; for (let m = lo; m <= hi; m++) if (c.pcs.includes(m % 12)) cand.push(m);
    let best = null, bs = 1e9; const pick = [];
    const rec = (from) => {
      if (pick.length === n) {
        let s = 0; const seen = new Set(pick.map((x) => x % 12)); s += (Math.min(n, c.pcs.length) - seen.size) * 9; if (!seen.has(c.pcs[1]) && c.pcs.length > 2) s += 8; if (c.pcs.length > 3 && !seen.has(c.pcs[3])) s += 4;
        for (let i = 1; i < n; i++) { const g = pick[i] - pick[i - 1]; if (g < 3) s += 5; if (g > 9) s += g - 9; }
        if (prev) { let par = 0; for (let i = 0; i < n; i++) { const d = pick[i] - prev[i]; s += Math.abs(d) * 1.2 + (Math.abs(d) > 5 ? 3 : 0); for (let j = 0; j < i; j++) { const iv = (pick[i] - pick[j]) % 12, pv = (prev[i] - prev[j]) % 12; if (d !== 0 && iv === pv && (iv === 7 || iv === 0)) par += 4; } } s += par; }
        s += Math.abs(pick.reduce((a, b) => a + b, 0) / n - mid) * 0.5; if (s < bs) { bs = s; best = pick.slice(); } return;
      }
      for (let i = from; i < cand.length; i++) { pick.push(cand[i]); rec(i + 1); pick.pop(); }
    }; rec(0); out.push(best); prev = best;
  }
  return out;
}
/** Baixo mais próximo dentro de [lo, lo+11]. */
export const bassOf = (c, lo) => lo + ((c.bass - lo) % 12 + 12) % 12;
/** Notas do acorde em ordem ascendente a partir de `from`. */
export function ladder(c, from, count) { const r = []; for (let m = from; r.length < count; m++) if (c.pcs.includes(m % 12)) r.push(m); return r; }
