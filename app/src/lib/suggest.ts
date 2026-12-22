// "Sugestão do Animô" para as bocas e expressões: um desenho simples no lugar e
// no tamanho do que a pessoa já fez. Aparece tracejado na folha; "Usar a
// sugestão" transforma em traço de verdade, com a cor e a grossura dela.
import type { LookKey } from './face';
import type { Box, PartId } from './parts';

export interface P {
  x: number;
  y: number;
}
export interface Sketch {
  lines: P[][];
  /** Áreas pintadas, de baixo para cima (por baixo das linhas). */
  fills: { pts: P[]; color: string }[];
}

const INSIDE = '#7a1f24';
const TONGUE = '#e8748a';
const TEETH = '#ffffff';
const WHITE = '#ffffff';

/** Curva de `a` até `b` puxada por `c`. */
const curve = (a: [number, number], c: [number, number], b: [number, number], n = 16): [number, number][] =>
  Array.from({ length: n + 1 }, (_, i) => {
    const t = i / n;
    const u = 1 - t;
    return [u * u * a[0] + 2 * u * t * c[0] + t * t * b[0], u * u * a[1] + 2 * u * t * c[1] + t * t * b[1]];
  });
const oval = (cx: number, cy: number, rx: number, ry: number, n = 32): [number, number][] =>
  Array.from({ length: n + 1 }, (_, i) => [cx + rx * Math.sin((2 * Math.PI * i) / n), cy - ry * Math.cos((2 * Math.PI * i) / n)]);

type Raw = { lines: [number, number][][]; fills?: { pts: [number, number][]; color: string }[] };

/** Boca aberta: o lábio de cima quase reto e o de baixo caído até `deep`. */
function open(w: number, deep: number, extra: { teeth?: number; tongue?: number } = {}): Raw {
  const top = curve([-w, 0], [0, 0.08], [w, 0]);
  const low = curve([w, 0], [0, deep * 2], [-w, 0]);
  const all = [...top, ...low.slice(1)];
  const fills: NonNullable<Raw['fills']> = [{ pts: all, color: INSIDE }];
  // Dentes e língua: um pedaço de dentro da boca, sem sair dela.
  const at = (x: number) => ({ up: 0.04 * (1 - (x / w) ** 2), down: deep * (1 - (x / w) ** 2) });
  const xs = Array.from({ length: 21 }, (_, i) => -w * 0.94 + (w * 1.88 * i) / 20);
  if (extra.tongue) {
    const t = extra.tongue;
    const cut = xs.filter((x) => at(x).down > deep * (1 - t));
    fills.push({ pts: [...cut.map((x): [number, number] => [x, Math.min(at(x).down, deep * (1 - t) + 0.12 * deep * (x / w) ** 2)]), ...[...cut].reverse().map((x): [number, number] => [x, at(x).down])], color: TONGUE });
  }
  if (extra.teeth) fills.push({ pts: [...xs.map((x): [number, number] => [x, at(x).up]), ...[...xs].reverse().map((x): [number, number] => [x, Math.min(at(x).down, extra.teeth!)])], color: TEETH });
  return { lines: [all], fills };
}

/** Em meia largura da boca, com o meio dela em (0, 0). */
const MOUTH: Partial<Record<LookKey | 'base', () => Raw>> = {
  base: () => ({ lines: [curve([-1, 0], [0, 0.4], [1, 0])] }),
  A: () => open(0.85, 0.85, { teeth: 0.16, tongue: 0.35 }),
  E: () => open(0.98, 0.42, { teeth: 0.2 }),
  L: () => open(0.8, 0.6, { teeth: 0.12, tongue: 0.6 }),
  O: () => ({ lines: [oval(0, 0.1, 0.46, 0.6)], fills: [{ pts: oval(0, 0.1, 0.46, 0.6), color: INSIDE }] }),
  U: () => ({ lines: [oval(0, 0.08, 0.28, 0.32)], fills: [{ pts: oval(0, 0.08, 0.28, 0.32), color: INSIDE }] }),
  M: () => ({ lines: [curve([-0.8, 0.04], [0, -0.06], [0.8, 0.04])] }),
  F: () => ({
    lines: [curve([-0.75, -0.12], [0, -0.04], [0.75, -0.12]), curve([-0.62, 0.12], [0, 0.42], [0.62, 0.12])],
    fills: [{ pts: [...curve([-0.6, -0.1], [0, -0.04], [0.6, -0.1]), ...curve([0.56, 0.12], [0, 0.24], [-0.56, 0.12])], color: TEETH }],
  }),
  feliz: () => ({ lines: [curve([-1.1, -0.18], [0, 0.95], [1.1, -0.18])] }),
  triste: () => ({ lines: [curve([-0.85, 0.25], [0, -0.4], [0.85, 0.25])] }),
  bravo: () => ({ lines: [curve([-0.8, 0.14], [0, -0.16], [0.8, 0.14])] }),
  surpreso: () => ({ lines: [oval(0, 0.1, 0.32, 0.42)], fills: [{ pts: oval(0, 0.1, 0.32, 0.42), color: INSIDE }] }),
};

/** Em metades do olho (largura e altura), com `i` = lado do nariz (+1 ou −1). */
function eye(k: LookKey | 'base', i: number): Raw {
  const ball = (r: number): Raw => ({ lines: [oval(0, 0, 0.95 * r, 0.95 * r)], fills: [{ pts: oval(0, 0, 0.95 * r, 0.95 * r), color: WHITE }] });
  const pupil = (cy: number, r: number) => oval(0, cy, r, r, 14);
  switch (k) {
    case 'feliz':
      return { lines: [curve([-0.95, 0.35], [0, -1.1], [0.95, 0.35])] };
    case 'piscar':
      return { lines: [curve([-0.95, 0], [0, 0.75], [0.95, 0])] };
    case 'triste':
    case 'bravo': {
      // A pálpebra corta o olho: caída para fora (triste) ou para o nariz (bravo).
      const s = k === 'triste' ? 1 : -1;
      const lid = (x: number) => -0.25 - s * i * x * 0.45;
      const low = oval(0, 0, 0.95, 0.95, 48).filter(([x, y]) => y > lid(x));
      const a = low.reduce((m, p) => (p[0] < m[0] ? p : m));
      const b = low.reduce((m, p) => (p[0] > m[0] ? p : m));
      const arc = Array.from({ length: 21 }, (_, n): [number, number] => {
        const t = Math.atan2(b[1], b[0]) + ((Math.atan2(a[1], a[0]) + (a[1] < 0 ? 2 * Math.PI : 0) - Math.atan2(b[1], b[0])) * n) / 20;
        return [0.95 * Math.cos(t), 0.95 * Math.sin(t)];
      });
      const all: [number, number][] = [a, ...arc];
      return { lines: [all, pupil(0.25, 0.22)], fills: [{ pts: all, color: WHITE }] };
    }
    case 'surpreso':
      return { ...ball(1.2), lines: [...ball(1.2).lines, pupil(0, 0.18)] };
    default:
      return { ...ball(1), lines: [...ball(1).lines, pupil(0.1, 0.28)] };
  }
}

/** As duas sobrancelhas; largura do conjunto de −1 a 1, altura na mesma medida. */
function brows(k: LookKey | 'base'): Raw {
  const both = (inner: number, outer: number, up: number): [number, number][][] => [
    curve([-1, outer], [-0.68, Math.min(inner, outer) - up], [-0.36, inner]),
    curve([0.36, inner], [0.68, Math.min(inner, outer) - up], [1, outer]),
  ];
  const at: Partial<Record<LookKey | 'base', [number, number, number]>> = { feliz: [-0.1, -0.02, 0.22], triste: [-0.2, 0.08, 0.02], bravo: [0.16, -0.12, 0], surpreso: [-0.24, -0.16, 0.26] };
  return { lines: both(...(at[k] ?? [0, 0.04, 0.12])) };
}

/** Onde a parte costuma ficar na cabeça (frações dela), quando ainda não tem desenho. */
export function defaultBox(part: PartId, head: Box | null, W: number, H: number): Box {
  const h = head ?? { x: W / 2 - H * 0.2, y: H * 0.15, w: H * 0.4, h: H * 0.4 };
  const at = (x: number, y: number, w: number, k: number): Box => ({ x: h.x + h.w * (x - w / 2), y: h.y + h.h * y - h.w * w * k * 0.5, w: h.w * w, h: h.w * w * k });
  // O olho direito do personagem fica à esquerda na tela.
  if (part === 'olho-dir') return at(0.32, 0.45, 0.17, 1);
  if (part === 'olho-esq') return at(0.68, 0.45, 0.17, 1);
  if (part === 'sobrancelhas') return at(0.5, 0.28, 0.58, 0.12);
  return at(0.5, 0.74, 0.34, 0.2);
}

/** A sugestão para `key` ('base': a boca em repouso, o olho neutro) do tamanho de `box`. */
export function sketch(key: LookKey | 'base', part: PartId, box: Box): Sketch | null {
  const cx = box.x + box.w / 2;
  const cy = box.y + box.h / 2;
  let raw: Raw | undefined;
  let kx = box.w / 2;
  let ky = kx;
  if (part === 'boca') raw = MOUTH[key]?.();
  else if (part.startsWith('olho')) {
    // Um risco ou um ponto no lugar do olho: usa um olho redondo da largura dele.
    kx = Math.max(box.w, box.h * 0.6) / 2;
    ky = Math.min(Math.max(box.h / 2, kx * 0.7), kx * 1.8);
    raw = eye(key, part === 'olho-dir' ? 1 : -1);
  } else if (part === 'sobrancelhas') raw = brows(key);
  if (!raw) return null;
  const to = ([x, y]: [number, number]): P => ({ x: cx + x * kx, y: cy + y * ky });
  return { lines: raw.lines.map((l) => l.map(to)), fills: (raw.fills ?? []).map((f) => ({ color: f.color, pts: f.pts.map(to) })) };
}

/** A área de um polígono em trechos de linha [y, x0, x1, …], como o balde guarda. */
export function polygonRuns(pts: P[], W: number, H: number): Uint32Array {
  const out: number[] = [];
  let lo = Infinity;
  let hi = -Infinity;
  for (const p of pts) {
    lo = Math.min(lo, p.y);
    hi = Math.max(hi, p.y);
  }
  for (let y = Math.max(0, Math.floor(lo)); y <= Math.min(H - 1, Math.ceil(hi)); y++) {
    const c = y + 0.5;
    const xs: number[] = [];
    for (let i = 0; i < pts.length; i++) {
      const a = pts[i];
      const b = pts[(i + 1) % pts.length];
      if (a.y <= c !== b.y <= c) xs.push(a.x + ((c - a.y) / (b.y - a.y)) * (b.x - a.x));
    }
    xs.sort((a, b) => a - b);
    for (let i = 0; i + 1 < xs.length; i += 2) {
      const x0 = Math.max(0, Math.round(xs[i]));
      const x1 = Math.min(W, Math.round(xs[i + 1]));
      if (x1 > x0) out.push(y, x0, x1);
    }
  }
  return Uint32Array.from(out);
}
