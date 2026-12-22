// Do som para as bocas (Fase 6). O Rhubarb (public/fala, num worker) diz o
// formato da boca a cada instante, mas foi feito para o inglês. Aqui os
// formatos dele viram as 8 bocas do Animô e, se a pessoa escreveu o que foi
// dito, a ordem das bocas vem do texto (o português se escreve quase como se
// fala) e o som só diz QUANDO cada uma acontece.

export type MouthId = 'A' | 'E' | 'O' | 'U' | 'M' | 'F' | 'L' | 'X';
export const MOUTH_IDS: MouthId[] = ['A', 'E', 'O', 'U', 'M', 'F', 'L', 'X'];

export interface Cue {
  start: number;
  end: number;
  /** Formato do Rhubarb: A–H ou X. */
  value: string;
}

/** Um trecho com a mesma boca, em segundos. */
export interface Span {
  start: number;
  end: number;
  mouth: MouthId;
}

/** Passo das contas de tempo (s). */
export const STEP = 0.02;

/**
 * Volume a cada STEP, de 0 (silêncio) a 1 (as partes altas desta gravação).
 */
export function loudness(pcm: Int16Array, rate: number): Float32Array {
  const hop = Math.round(rate * STEP);
  const n = Math.max(1, Math.ceil(pcm.length / hop));
  const db = new Float32Array(n);
  for (let i = 0; i < n; i++) {
    // Janela de 2 passos: não pula entre um ciclo e outro da voz.
    const a = Math.max(0, Math.round((i - 0.5) * hop));
    const b = Math.min(pcm.length, a + hop * 2);
    let s = 0;
    for (let k = a; k < b; k++) s += pcm[k] * pcm[k];
    db[i] = 10 * Math.log10(s / Math.max(1, b - a) + 1);
  }
  const sorted = Float32Array.from(db).sort();
  const top = sorted[Math.floor((n - 1) * 0.95)];
  // O chiado do microfone é o piso; a fala fica de 35 dB abaixo do topo para cima.
  const floor = Math.min(top - 12, Math.max(sorted[Math.floor((n - 1) * 0.05)] + 3, top - 35));
  return db.map((v) => (top < 20 ? 0 : Math.min(1, Math.max(0, (v - floor) / (top - floor)))));
}

/** Onde a fala começa e termina (s), com uma folga; null se só tem silêncio. */
export function speechRange(loud: Float32Array, pad = 0.12): { start: number; end: number } | null {
  // Um estalo sozinho não conta: precisa de 60 ms seguidos.
  const on = (i: number) => loud[i] > 0.2 && loud[i + 1] > 0.2 && loud[i + 2] > 0.2;
  let a = -1;
  let b = -1;
  for (let i = 0; i + 2 < loud.length; i++) {
    if (!on(i)) continue;
    if (a < 0) a = i;
    b = i + 3;
  }
  return a < 0 ? null : { start: Math.max(0, a * STEP - pad), end: Math.min(loud.length * STEP, b * STEP + pad) };
}

// --- do texto para as bocas ------------------------------------------------------

const DIGITS = ['zero', 'um', 'dois', 'três', 'quatro', 'cinco', 'seis', 'sete', 'oito', 'nove'];
const VOWEL: Record<string, MouthId> = { a: 'A', e: 'E', i: 'E', y: 'E', o: 'O', u: 'U' };

/** As bocas de uma palavra em português. Sons feitos lá atrás (k, g, r) não têm boca própria: vale a da vogal. */
export function wordMouths(raw: string): MouthId[] {
  // Tira os acentos, mas guarda o til (nasal) e o ç.
  const nfd = raw.toLowerCase().normalize('NFD');
  const w = nfd.replace(/c\u0327/g, 's').replace(/[\u0300-\u036f]/g, '').replace(/[^a-z]/g, '');
  const accented = /[\u0300-\u0302]/.test(nfd.slice(-2));
  const out: MouthId[] = [];
  const put = (m: MouthId) => out[out.length - 1] !== m && out.push(m);
  const vowel = (c: string | undefined) => c !== undefined && c in VOWEL;
  for (let i = 0; i < w.length; i++) {
    const c = w[i];
    const next = w[i + 1];
    const last = i === w.length - 1 || (i === w.length - 2 && next === 's');
    if (vowel(c)) {
      // que, qui, gue, gui: o u não soa.
      if (c === 'u' && (w[i - 1] === 'q' || w[i - 1] === 'g') && (next === 'e' || next === 'i')) continue;
      // O final sem acento soa u: "bolo", "carros".
      put(c === 'o' && last && !accented && w.length > 1 ? 'U' : VOWEL[c]);
    } else if (c === 'm' || c === 'n') {
      // Fim de sílaba só anasala a vogal; "falam" termina em u.
      if (vowel(next) || next === 'h') put(c === 'm' ? 'M' : 'L');
      else if (c === 'm' && next === undefined && w[i - 1] === 'a') put('U');
    } else if (c === 'b' || c === 'p') {
      if (c === 'p' && next === 'h') {
        put('F');
        i++;
      } else put('M');
    } else if (c === 'f' || c === 'v') put('F');
    else if (c === 'l') put(vowel(next) || next === 'h' ? 'L' : 'U');
    else if (c === 't' || c === 'd') put('L');
    else if (c === 's' || c === 'z') put(next === 'h' ? 'U' : 'E');
    else if (c === 'c') {
      if (next === 'h') put('U');
      else if (next === 'e' || next === 'i') put('E');
    } else if (c === 'g') {
      if (next === 'e' || next === 'i') put('U');
    } else if (c === 'j' || c === 'x') put('U');
    else if (c === 'w') put('U');
  }
  return out;
}

/** As bocas de um texto, palavra por palavra (`pause`: depois dela tem vírgula ou ponto). */
export function textMouths(text: string): { mouths: MouthId[]; pause: boolean }[] {
  const out: { mouths: MouthId[]; pause: boolean }[] = [];
  const spaced = text.replace(/\d/g, (d) => ` ${DIGITS[Number(d)]} `);
  for (const m of spaced.matchAll(/([\p{L}\p{M}'’-]+)|([.,;:!?…\n]+)/gu)) {
    if (m[2]) {
      if (out.length) out[out.length - 1].pause = true;
      continue;
    }
    const mouths = m[1].split('-').flatMap(wordMouths);
    if (mouths.length) out.push({ mouths, pause: false });
  }
  return out;
}

// --- só pelo som -------------------------------------------------------------------

const FROM_RHUBARB: Record<string, MouthId> = { A: 'M', B: 'E', C: 'E', D: 'A', E: 'O', F: 'U', G: 'F', H: 'L', X: 'X' };

const cueAt = (cues: Cue[]) => {
  let i = 0;
  return (t: number): string => {
    while (i < cues.length - 1 && t >= cues[i].end) i++;
    return cues[i] && t >= cues[i].start - 1e-6 && t < cues[i].end ? cues[i].value : 'X';
  };
};

function toSpans(list: MouthId[]): Span[] {
  const out: Span[] = [];
  list.forEach((mouth, i) => {
    const last = out[out.length - 1];
    if (last?.mouth === mouth) last.end = (i + 1) * STEP;
    else out.push({ start: i * STEP, end: (i + 1) * STEP, mouth });
  });
  return out;
}

/** Bocas só pelo som. Dentes juntos (B) falando baixo é consoante; falando alto, é "é" ou "i". */
export function soundSpans(cues: Cue[], loud: Float32Array): Span[] {
  const at = cueAt(cues);
  return toSpans(
    Array.from(loud, (v, i): MouthId => {
      const c = at((i + 0.5) * STEP);
      if (v < 0.08) return 'X';
      if (c === 'B' && v < 0.55) return 'L';
      if (c === 'C' && v > 0.8) return 'A';
      return FROM_RHUBARB[c] ?? 'E';
    }),
  );
}

// --- texto + som ---------------------------------------------------------------------

const CUES = 'ABCDEFGHX';
/** Com que frequência (%) o Rhubarb diz cada formato (A–H, X) quando a boca é esta, em português. */
const HEARD: Record<MouthId, number[]> = {
  A: [5, 27, 18, 28, 14, 5, 1, 1, 1],
  E: [3, 58, 12, 6, 7, 12, 0, 1, 1],
  O: [2, 28, 3, 4, 56, 6, 0, 1, 0],
  U: [3, 27, 8, 2, 20, 36, 0, 3, 1],
  M: [34, 36, 11, 6, 5, 6, 1, 0, 1],
  F: [10, 20, 6, 6, 24, 20, 12, 0, 2],
  L: [3, 60, 9, 4, 13, 6, 1, 3, 1],
  X: [10, 26, 1, 0, 2, 2, 0, 0, 59],
};
/** Volume de costume e duração (s) de cada boca. */
const LEVEL: Record<MouthId, number> = { A: 0.92, E: 0.85, O: 0.88, U: 0.78, M: 0.6, F: 0.55, L: 0.7, X: 0 };
const LENGTH: Record<MouthId, number> = { A: 0.13, E: 0.12, O: 0.13, U: 0.11, M: 0.08, F: 0.09, L: 0.07, X: 0 };
const MAX_D = 30;

/**
 * Encaixa as bocas do texto no som: a divisão do tempo que melhor combina com
 * o que o Rhubarb ouviu, com o volume e com a duração de costume de cada som.
 * Entre as palavras pode ter silêncio.
 */
export function alignSpans(text: string, cues: Cue[], loud: Float32Array): Span[] | null {
  const words = textMouths(text);
  const T = loud.length;
  const seq: { mouth: MouthId; pause?: boolean }[] = [{ mouth: 'X' }];
  for (const w of words) {
    for (const mouth of w.mouths) seq.push({ mouth });
    seq.push({ mouth: 'X', pause: w.pause });
  }
  const sounds = seq.filter((s) => s.mouth !== 'X');
  let speech = 0;
  for (const v of loud) if (v > 0.15) speech++;
  // Texto grande demais (ou pequeno demais) para esse som não é o que foi dito.
  if (!sounds.length || sounds.length > speech / 1.5 || speech > sounds.length * 40) return null;
  const pace = (speech * STEP) / sounds.reduce((s, x) => s + LENGTH[x.mouth], 0);

  // Somas acumuladas do quanto cada boca combina com cada instante.
  const at = cueAt(cues);
  const heard = Array.from(loud, (_, i) => CUES.indexOf(at((i + 0.5) * STEP)));
  const fit = new Map<MouthId, Float64Array>();
  for (const m of MOUTH_IDS) {
    const acc = new Float64Array(T + 1);
    for (let t = 0; t < T; t++) {
      const level = m === 'X' ? (loud[t] / 0.14) ** 2 / 2 : Math.min(3, ((loud[t] - LEVEL[m]) / 0.28) ** 2 / 2) + (loud[t] < 0.08 ? 1.5 : 0);
      acc[t + 1] = acc[t] + Math.log((HEARD[m][heard[t]] + 2) / 118) * 0.5 - Math.min(6, level);
    }
    fit.set(m, acc);
  }

  let prev = new Float64Array(T + 1).fill(-Infinity);
  prev[0] = 0;
  const from: Int32Array[] = [];
  for (const { mouth, pause } of seq) {
    const F = fit.get(mouth)!;
    const cur = new Float64Array(T + 1).fill(-Infinity);
    const back = new Int32Array(T + 1).fill(-1);
    if (mouth === 'X') {
      // Silêncio: qualquer tamanho, ou nenhum.
      let best = -Infinity;
      let bs = -1;
      for (let t = 0; t <= T; t++) {
        const stay = prev[t] - (pause ? 1.5 : 0);
        cur[t] = stay;
        back[t] = t;
        if (best + F[t] - 1 > cur[t]) {
          cur[t] = best + F[t] - 1;
          back[t] = bs;
        }
        if (prev[t] - F[t] > best) {
          best = prev[t] - F[t];
          bs = t;
        }
      }
    } else {
      const want = LENGTH[mouth] * pace;
      const cost = Array.from({ length: MAX_D + 1 }, (_, d) => (d ? Math.log((d * STEP) / want) ** 2 / (2 * 0.45 ** 2) : 0));
      for (let t = 1; t <= T; t++) {
        for (let d = 1; d <= MAX_D && d <= t; d++) {
          const p = prev[t - d];
          if (p === -Infinity) continue;
          const v = p + F[t] - F[t - d] - cost[d];
          if (v > cur[t]) {
            cur[t] = v;
            back[t] = t - d;
          }
        }
      }
    }
    from.push(back);
    prev = cur;
  }
  if (prev[T] === -Infinity) return null;
  const list: MouthId[] = Array(T);
  for (let i = seq.length - 1, t = T; i >= 0; i--) {
    const s = from[i][t];
    list.fill(seq[i].mouth, s, t);
    t = s;
  }
  return toSpans(list);
}

/** As bocas da fala: pelo texto quando ele combina com o som, senão só pelo som. */
export function mouthSpans(cues: Cue[], loud: Float32Array, text = ''): { spans: Span[]; byText: boolean } {
  const t = text.trim() ? alignSpans(text, cues, loud) : null;
  return t ? { spans: t, byText: true } : { spans: soundSpans(cues, loud), byText: false };
}
