// Intermediários do quadro a quadro: lê os traços de dois desenhos, casa cada
// traço do primeiro com o mesmo traço do segundo e desenha o meio. O resultado
// são traços e áreas comuns, então cada quadro gerado dá para editar.
//
// Casar: forma, tamanho, lugar, cor e a ordem em que foram feitos. Quando dois
// pares são quase igualmente bons, o par fica marcado para a pessoa conferir.
//
// Desenhar o meio: a curva é descrita pelos ângulos e tamanhos dos pedacinhos
// dela, e são eles que mudam aos poucos. Assim um braço que gira faz um arco e
// não encolhe no caminho (como aconteceria ligando ponto com ponto em linha reta).
import type { BrushId } from './brushes';
import type { Op, PutOp } from './ops';

export interface TP {
  x: number;
  y: number;
  p: number;
}
/** Linha do desenho ou a camada de cor embaixo dela. */
export type Sub = 'l' | 'c';

export interface Line {
  id: string;
  sub: Sub;
  brush: BrushId;
  color: string;
  params: number[];
  pts: TP[];
  len: number;
  closed: boolean;
  /** Ordem no desenho, 0..1. */
  z: number;
}
export interface Area {
  id: string;
  sub: Sub;
  color: string;
  /** Contorno de fora do maior pedaço. */
  poly: TP[];
  /** Quantos px ela tem. */
  size: number;
  z: number;
}
/** Pixels colados (uma parte separada com o Laço): andam inteiros. */
export interface Stamp {
  id: string;
  sub: Sub;
  op: PutOp;
  m: number[];
  z: number;
}
export interface Drawing {
  lines: Line[];
  areas: Area[];
  stamps: Stamp[];
}

export interface Pair {
  a: string;
  b: string;
  /** Vale a pena conferir. */
  doubt: boolean;
  /** A dúvida é só esta: trocar com estes (ids do primeiro desenho). Confirmado um, o outro também está certo. */
  rivals?: string[];
  /** A pessoa escolheu ou confirmou. */
  fixed?: boolean;
}
/** O que a pessoa corrigiu: este com este, ou este sem par (null). */
export type Link = [string | null, string | null];

export interface Tween {
  a: Drawing;
  b: Drawing;
  pairs: Pair[];
  /** Traços sem par: os do primeiro somem no meio, os do segundo aparecem. */
  loneA: string[];
  loneB: string[];
  moves: Move[];
  areas: AreaMove[];
}

export interface TweenLine {
  sub: Sub;
  brush: BrushId;
  color: string;
  params: number[];
  pts: TP[];
  z: number;
}
export interface TweenArea {
  sub: Sub;
  color: string;
  poly: TP[];
  z: number;
}
export interface TweenStamp {
  sub: Sub;
  op: PutOp;
  m: number[];
  z: number;
}
export interface TweenFrame {
  lines: TweenLine[];
  areas: TweenArea[];
  stamps: TweenStamp[];
}

export type Ease = 'igual' | 'suave' | 'acelera' | 'freia';
export function ease(kind: Ease, t: number): number {
  if (kind === 'suave') return t * t * (3 - 2 * t);
  if (kind === 'acelera') return t * t;
  if (kind === 'freia') return t * (2 - t);
  return t;
}
/** Onde cada um dos `n` quadros do meio fica entre os dois desenhos (0..1). */
export const steps = (n: number, kind: Ease): number[] => Array.from({ length: n }, (_, i) => ease(kind, (i + 1) / (n + 1)));

// --- contas pequenas ---------------------------------------------------------
const TAU = Math.PI * 2;
const wrap = (a: number) => a - TAU * Math.round(a / TAU);
const mix = (a: number, b: number, t: number) => a + (b - a) * t;
const dist = (a: { x: number; y: number }, b: { x: number; y: number }) => Math.hypot(a.x - b.x, a.y - b.y);
const clamp = (v: number, lo: number, hi: number) => Math.min(hi, Math.max(lo, v));

export function lengthOf(pts: { x: number; y: number }[]): number {
  let n = 0;
  for (let i = 1; i < pts.length; i++) n += dist(pts[i - 1], pts[i]);
  return n;
}

/** `n` pontos igualmente espaçados ao longo da curva. */
export function resample(pts: TP[], n: number): TP[] {
  const total = lengthOf(pts);
  if (pts.length < 2 || total < 1e-6) return Array.from({ length: n }, () => ({ ...pts[0] }));
  const out: TP[] = [{ ...pts[0] }];
  let i = 1;
  let before = 0;
  let seg = dist(pts[0], pts[1]);
  for (let k = 1; k < n - 1; k++) {
    const want = (total * k) / (n - 1);
    while (i < pts.length - 1 && before + seg < want) {
      before += seg;
      i++;
      seg = dist(pts[i - 1], pts[i]);
    }
    const u = seg > 0 ? clamp((want - before) / seg, 0, 1) : 0;
    const a = pts[i - 1];
    const b = pts[i];
    out.push({ x: mix(a.x, b.x, u), y: mix(a.y, b.y, u), p: mix(a.p, b.p, u) });
  }
  out.push({ ...pts[pts.length - 1] });
  return out;
}

const center = (pts: { x: number; y: number }[]) => {
  let x = 0;
  let y = 0;
  for (const p of pts) {
    x += p.x;
    y += p.y;
  }
  return { x: x / pts.length, y: y / pts.length };
};

/** O giro e o tamanho que melhor levam `a` até `b` (mesma quantidade de pontos), e quanto sobra de diferença. */
function fitTurn(a: TP[], b: TP[]) {
  const ca = center(a);
  const cb = center(b);
  let re = 0;
  let im = 0;
  let aa = 0;
  let bb = 0;
  for (let i = 0; i < a.length; i++) {
    const ax = a[i].x - ca.x;
    const ay = a[i].y - ca.y;
    const bx = b[i].x - cb.x;
    const by = b[i].y - cb.y;
    re += ax * bx + ay * by;
    im += ax * by - ay * bx;
    aa += ax * ax + ay * ay;
    bb += bx * bx + by * by;
  }
  if (aa < 1e-6 || bb < 1e-6) return { ca, cb, turn: 0, scale: 1, rms: 0 };
  const m = Math.hypot(re, im);
  return { ca, cb, turn: Math.atan2(im, re), scale: Math.max(0.05, m / aa), rms: Math.sqrt(Math.max(0, bb - (m * m) / aa) / a.length) };
}

/** 0: redondo; 1: uma linha reta. */
function thin(pts: { x: number; y: number }[]): number {
  const c = center(pts);
  let xx = 0;
  let yy = 0;
  let xy = 0;
  for (const p of pts) {
    xx += (p.x - c.x) ** 2;
    yy += (p.y - c.y) ** 2;
    xy += (p.x - c.x) * (p.y - c.y);
  }
  const d = Math.sqrt((xx - yy) ** 2 + 4 * xy * xy);
  const big = (xx + yy + d) / 2;
  return big < 1e-6 ? 0 : 1 - Math.sqrt(Math.max(0, (xx + yy - d) / 2) / big);
}

// --- ler um desenho ----------------------------------------------------------
const mul = (m: number[], n: number[]): number[] => [
  m[0] * n[0] + m[2] * n[1],
  m[1] * n[0] + m[3] * n[1],
  m[0] * n[2] + m[2] * n[3],
  m[1] * n[2] + m[3] * n[3],
  m[0] * n[4] + m[2] * n[5] + m[4],
  m[1] * n[4] + m[3] * n[5] + m[5],
];
const at = (m: number[], p: TP): TP => ({ x: m[0] * p.x + m[2] * p.y + m[4], y: m[1] * p.x + m[3] * p.y + m[5], p: p.p });
const ID = [1, 0, 0, 1, 0, 0];

function eachRun(runs: Uint32Array, W: number, H: number, fn: (y: number, x0: number, x1: number) => void) {
  for (let i = 0; i + 2 < runs.length; i += 3) {
    const y = runs[i];
    if (y < H) fn(y, Math.min(W, runs[i + 1]), Math.min(W, runs[i + 2]));
  }
}

/** Tira de cada linha os pontos que `gone` apagou; o que sobra vira um ou mais traços. */
function erase(lines: Line[], gone: (p: TP, l: Line) => boolean): Line[] {
  return lines.flatMap((l) => {
    const step = clamp(l.params[0] ?? 2, 1, 4);
    const fine = resample(l.pts, Math.max(2, Math.ceil(l.len / step) + 1));
    const dead = fine.map((p) => gone(p, l));
    if (!dead.some(Boolean)) return [l];
    const out: Line[] = [];
    let cur: TP[] = [];
    const close = () => {
      const len = lengthOf(cur);
      if (len > Math.max(4, (l.params[0] ?? 2) * 1.5)) out.push({ ...l, id: `${l.id}.${out.length}`, pts: cur, len, closed: false });
      cur = [];
    };
    fine.forEach((p, i) => (dead[i] ? close() : cur.push(p)));
    close();
    return out;
  });
}

/** O que aparece numa camada do motor: traços já girados e cortados pela borracha, áreas do balde e pixels colados. */
function readSub(ops: Op[], sub: Sub, W: number, H: number): Drawing {
  let lines: Line[] = [];
  let stamps: Stamp[] = [];
  const colors: { id: string; color: string; z: number }[] = [];
  let map: Uint16Array | null = null;
  const n = Math.max(1, ops.length);
  ops.forEach((op, i) => {
    const id = `${sub}${i}`;
    const z = i / n;
    if (op.kind === 'stroke') {
      const pts: TP[] = [];
      for (let k = 0; k + 2 < op.points.length; k += 3) pts.push({ x: op.points[k], y: op.points[k + 1], p: op.points[k + 2] });
      if (!pts.length) return;
      const r = op.params[0] ?? 2;
      if (op.erase) {
        const path = resample(pts, Math.max(1, Math.ceil(lengthOf(pts) / Math.max(1, r * 0.4)) + 1));
        const lo = { x: Math.min(...path.map((p) => p.x)) - r, y: Math.min(...path.map((p) => p.y)) - r };
        const hi = { x: Math.max(...path.map((p) => p.x)) + r, y: Math.max(...path.map((p) => p.y)) + r };
        lines = erase(lines, (p) => p.x > lo.x && p.x < hi.x && p.y > lo.y && p.y < hi.y && path.some((q) => dist(p, q) < r * 0.85));
        if (map) {
          for (const q of path) {
            for (let y = Math.max(0, Math.ceil(q.y - r)); y <= Math.min(H - 1, q.y + r); y++) {
              const w = Math.sqrt(Math.max(0, r * r - (y - q.y) ** 2));
              const x0 = Math.max(0, Math.round(q.x - w));
              const x1 = Math.min(W, Math.round(q.x + w));
              if (x1 > x0) map.fill(0, y * W + x0, y * W + x1);
            }
          }
        }
        return;
      }
      const len = lengthOf(pts);
      const ends = dist(pts[0], pts[pts.length - 1]);
      lines.push({ id, sub, brush: op.brush, color: op.color, params: op.params, pts, len, closed: len > 30 && ends < Math.max(12, len * 0.06), z });
    } else if (op.kind === 'fill') {
      map ??= new Uint16Array(W * H);
      colors.push({ id, color: op.color, z });
      const k = colors.length;
      const m = map;
      eachRun(op.runs, W, H, (y, x0, x1) => m.fill(k, y * W + x0, y * W + x1));
    } else if (op.kind === 'xform') {
      const s = Math.sqrt(Math.abs(op.m[0] * op.m[3] - op.m[1] * op.m[2]));
      lines = lines.map((l) => ({ ...l, pts: l.pts.map((p) => at(op.m, p)), len: l.len * s, params: l.params.map((v, j) => (j === 0 || j === 5 || j === 6 ? v * s : v)) }));
      stamps = stamps.map((st) => ({ ...st, m: mul(op.m, st.m) }));
      if (map) map = turnMap(map, op.m, W, H);
    } else if (op.kind === 'cut') {
      const gone = new Uint8Array(W * H);
      const m = map;
      eachRun(op.runs, W, H, (y, x0, x1) => {
        gone.fill(1, y * W + x0, y * W + x1);
        m?.fill(0, y * W + x0, y * W + x1);
      });
      lines = erase(lines, (p) => {
        const x = Math.round(p.x);
        const y = Math.round(p.y);
        return x >= 0 && y >= 0 && x < W && y < H && gone[y * W + x] === 1;
      });
    } else stamps.push({ id, sub, op, m: ID, z });
  });
  return { lines, stamps, areas: map ? areasOf(map, colors, sub, W, H) : [] };
}

function turnMap(map: Uint16Array, m: number[], W: number, H: number): Uint16Array {
  const out = new Uint16Array(W * H);
  const det = m[0] * m[3] - m[1] * m[2];
  if (Math.abs(det) < 1e-9) return out;
  const [a, b, c, d] = [m[3] / det, -m[1] / det, -m[2] / det, m[0] / det];
  for (let y = 0; y < H; y++) {
    for (let x = 0; x < W; x++) {
      const dx = x + 0.5 - m[4];
      const dy = y + 0.5 - m[5];
      const sx = Math.floor(a * dx + c * dy);
      const sy = Math.floor(b * dx + d * dy);
      if (sx >= 0 && sy >= 0 && sx < W && sy < H) out[y * W + x] = map[sy * W + sx];
    }
  }
  return out;
}

/** O contorno de cada área que sobrou à vista (o maior pedaço dela). */
function areasOf(map: Uint16Array, colors: { id: string; color: string; z: number }[], sub: Sub, W: number, H: number): Area[] {
  // Trechos de linha de cada cor, ligados com os da linha de cima.
  type Run = { y: number; x0: number; x1: number; up: number };
  const runs: Run[][] = colors.map(() => []);
  const last = colors.map(() => 0);
  const root = (list: Run[], i: number) => {
    while (list[i].up !== i) i = list[i].up = list[list[i].up].up;
    return i;
  };
  for (let y = 0; y < H; y++) {
    const row = y * W;
    const first = runs.map((r) => r.length);
    for (let x = 0; x < W; ) {
      const k = map[row + x];
      const x0 = x;
      while (x < W && map[row + x] === k) x++;
      if (!k) continue;
      const list = runs[k - 1];
      const me = list.length;
      list.push({ y, x0, x1: x, up: me });
      for (let j = last[k - 1]; j < first[k - 1]; j++) {
        const o = list[j];
        if (o.y === y - 1 && o.x0 < x && o.x1 > x0) list[root(list, me)].up = root(list, j);
      }
    }
    runs.forEach((_, i) => (last[i] = first[i]));
  }
  return colors.flatMap((c, i) => {
    const list = runs[i];
    if (!list.length) return [];
    const size = new Map<number, number>();
    list.forEach((r, j) => size.set(root(list, j), (size.get(root(list, j)) ?? 0) + r.x1 - r.x0));
    let best = 0;
    let most = 0;
    size.forEach((v, k) => v > most && ((most = v), (best = k)));
    if (most < 12) return [];
    const start = list.findIndex((_, j) => root(list, j) === best);
    const inside = (x: number, y: number) => x >= 0 && y >= 0 && x < W && y < H && map[y * W + x] === i + 1;
    return [{ id: c.id, sub, color: c.color, z: c.z, size: most, poly: trace(inside, list[start].x0, list[start].y) }];
  });
}

/** Anda pela borda de fora, pelos cantos dos pixels, com a área sempre à direita. */
function trace(inside: (x: number, y: number) => boolean, x0: number, y0: number): TP[] {
  const raw: TP[] = [];
  let [x, y, dx, dy] = [x0, y0, 1, 0];
  let guard = 400000;
  do {
    raw.push({ x, y, p: 1 });
    x += dx;
    y += dy;
    // Os dois pixels à frente: à esquerda e à direita de quem anda.
    const lx = x + (dx + dy - 1) / 2;
    const ly = y + (dy - dx - 1) / 2;
    const rx = x + (dx - dy - 1) / 2;
    const ry = y + (dy + dx - 1) / 2;
    if (inside(lx, ly)) [dx, dy] = [dy, -dx];
    else if (!inside(rx, ry)) [dx, dy] = [-dy, dx];
  } while ((x !== x0 || y !== y0) && --guard);
  // Alisa a escadinha dos pixels.
  const n = raw.length;
  const k = Math.min(2, Math.floor(n / 8));
  const soft = raw.map((_, i) => {
    let sx = 0;
    let sy = 0;
    for (let j = -k; j <= k; j++) {
      const q = raw[(i + j + n) % n];
      sx += q.x;
      sy += q.y;
    }
    return { x: sx / (2 * k + 1), y: sy / (2 * k + 1), p: 1 };
  });
  return resample([...soft, soft[0]], clamp(Math.round(n / 5), 12, 240));
}

export function readDrawing(line: Op[], color: Op[], W: number, H: number): Drawing {
  const l = readSub(line, 'l', W, H);
  const c = readSub(color, 'c', W, H);
  return { lines: [...c.lines, ...l.lines], areas: [...c.areas, ...l.areas], stamps: [...c.stamps, ...l.stamps] };
}

// --- casar -------------------------------------------------------------------
/** Pontos usados para comparar duas curvas. */
const K = 28;
/** Quanto custa deixar um traço sem par (dois sem par custam o dobro). */
const ALONE = 0.85;
/** Lugar do "afinar as pontas" nos parâmetros do pincel. */
const TAPER = 6;
/** Trocar com outro precisa piorar ao menos isso para não haver dúvida. */
const SURE = 0.16;

/** Sentido e começo da curva `b` que melhor combinam com `a`. `near`: o giro que os vizinhos fizeram. */
function align(a: TP[], b: TP[], closed: boolean, near = 0): { b: TP[]; turn: number; scale: number; rms: number } {
  const n = a.length;
  let best: { b: TP[]; turn: number; scale: number; rms: number } | null = null;
  let low = Infinity;
  const size = Math.max(1, lengthOf(b));
  const test = (q: TP[], extra = 0) => {
    const f = fitTurn(a, q);
    const v = f.rms / size + 0.05 * Math.abs(wrap(f.turn - near)) + extra;
    if (v < low) {
      low = v;
      best = { b: q, turn: f.turn, scale: f.scale, rms: f.rms };
    }
  };
  const back = [...b].reverse();
  if (!closed) {
    test(b);
    // Quem redesenha um braço costuma começar pela mesma ponta.
    test(back, 0.04);
  } else {
    // Curva fechada: o último ponto repete o primeiro.
    const m = n - 1;
    const hop = Math.max(1, Math.round(m / 28));
    for (const q of [b, back]) for (let s = 0; s < m; s += hop) test(Array.from({ length: n }, (_, i) => q[(i + s) % m]));
  }
  return best!;
}

interface Shape {
  id: string;
  pts: TP[];
  k: TP[];
  c: { x: number; y: number };
  len: number;
  closed: boolean;
  color: string;
  sub: Sub;
  brush: string;
  z: number;
}
/** As contas de cada traço ficam guardadas: o casamento é refeito várias vezes. */
const shapes = new WeakMap<Line, Shape>();
const shape = (l: Line): Shape => {
  let s = shapes.get(l);
  if (!s) shapes.set(l, (s = shapeOfLine(l)));
  return s;
};
const shapeOfLine = (l: Line): Shape => ({ id: l.id, pts: l.pts, k: resample(l.pts, K), c: center(resample(l.pts, K)), len: l.len, closed: l.closed, color: l.color, sub: l.sub, brush: l.brush, z: l.z });
const shapeOf = (r: Area): Shape => ({ id: r.id, pts: r.poly, k: resample(r.poly, K), c: center(resample(r.poly, K)), len: lengthOf(r.poly), closed: true, color: r.color, sub: r.sub, brush: 'area', z: r.z });

/** Curva centrada, para comparar sem alocar nada. `m`: quantos pontos contam (a fechada repete o primeiro no fim). */
interface Flat {
  x: Float64Array;
  y: Float64Array;
  sum: number;
}
const flats = new WeakMap<Shape, [Flat?, Flat?]>();
function flat(s: Shape, closed: boolean): Flat {
  let f = flats.get(s);
  if (!f) flats.set(s, (f = []));
  const at = closed ? 1 : 0;
  if (!f[at]) {
    const p = closed ? s.k.slice(0, -1) : s.k;
    const c = center(p);
    const x = Float64Array.from(p, (q) => q.x - c.x);
    const y = Float64Array.from(p, (q) => q.y - c.y);
    let sum = 0;
    for (let i = 0; i < x.length; i++) sum += x[i] * x[i] + y[i] * y[i];
    f[at] = { x, y, sum };
  }
  return f[at]!;
}
/** Todos os encaixes possíveis de `b` em `a`: [giro, sobra em px, multa], um atrás do outro. */
const fitCache = new WeakMap<Shape, WeakMap<Shape, Float32Array>>();
function fits(a: Shape, b: Shape): Float32Array {
  let of = fitCache.get(a);
  if (!of) fitCache.set(a, (of = new WeakMap()));
  const had = of.get(b);
  if (had) return had;
  const closed = a.closed && b.closed;
  const p = flat(a, closed);
  const q = flat(b, closed);
  const m = p.x.length;
  const shifts = closed ? m : 1;
  const out = new Float32Array(6 * shifts);
  const none = p.sum < 1e-6 || q.sum < 1e-6;
  for (let back = 0; back < 2; back++) {
    for (let s = 0; s < shifts; s++) {
      let re = 0;
      let im = 0;
      for (let i = 0; i < m; i++) {
        let j = i + s;
        if (j >= m) j -= m;
        if (back) j = m - 1 - j;
        re += p.x[i] * q.x[j] + p.y[i] * q.y[j];
        im += p.x[i] * q.y[j] - p.y[i] * q.x[j];
      }
      const o = 3 * (back * shifts + s);
      out[o] = none ? 0 : Math.atan2(im, re);
      out[o + 1] = none ? 0 : Math.sqrt(Math.max(0, q.sum - (re * re + im * im) / p.sum) / m);
      out[o + 2] = back && !closed ? 0.04 : 0;
    }
  }
  of.set(b, out);
  return out;
}
/** O melhor encaixe, sabendo quanto os vizinhos giraram. */
function bestFit(a: Shape, b: Shape, near = 0): { turn: number; rms: number } {
  const f = fits(a, b);
  const size = Math.max(1, b.len);
  let low = Infinity;
  let at = 0;
  for (let i = 0; i < f.length; i += 3) {
    const v = f[i + 1] / size + 0.05 * Math.abs(wrap(f[i] - near)) + f[i + 2];
    if (v < low) {
      low = v;
      at = i;
    }
  }
  return { turn: f[at], rms: f[at + 1] };
}
const straight = new WeakMap<Shape, number>();
const thinOf = (s: Shape) => {
  let t = straight.get(s);
  if (t === undefined) straight.set(s, (t = thin(s.k)));
  return t;
};

/** Para onde os vizinhos já casados levam um ponto. */
type Field = (p: { x: number; y: number }, self?: string) => { x: number; y: number; turn: number };
const STILL: Field = (p) => ({ ...p, turn: 0 });

/** `f`: para onde os vizinhos levam `a` (sai de `field(a.c, a.id)`). */
function cost(a: Shape, b: Shape, S: number, f: { x: number; y: number; turn: number }, order = 0.25): number {
  if (a.sub !== b.sub) return 9;
  const tiny = Math.max(a.len, b.len) < S * 0.03;
  let v = (1.5 * Math.hypot(b.c.x - f.x, b.c.y - f.y)) / S + order * Math.abs(a.z - b.z);
  v += (tiny ? 0.15 : 0.45) * Math.abs(Math.log((b.len + 6) / (a.len + 6)));
  if (a.color !== b.color) v += 0.8;
  if (a.brush !== b.brush) v += 0.3;
  if (a.closed !== b.closed) v += 0.15;
  if (v > 2 * ALONE || tiny) return v;
  const r = bestFit(a, b, f.turn);
  v += (5 * r.rms) / Math.max(12, b.len);
  if (thinOf(a) > 0.5) v += 0.12 * Math.abs(wrap(r.turn - f.turn));
  return v;
}

/** Quem fica com quem, com o menor custo somado (método húngaro). Devolve a coluna de cada linha. */
export function assign(c: number[][]): number[] {
  const n = c.length;
  const m = c[0]?.length ?? 0;
  const N = Math.max(n, m);
  const val = (i: number, j: number) => (i < n && j < m ? c[i][j] : 0);
  const u = new Float64Array(N + 1);
  const v = new Float64Array(N + 1);
  const p = new Int32Array(N + 1);
  const way = new Int32Array(N + 1);
  for (let i = 1; i <= N; i++) {
    p[0] = i;
    let j0 = 0;
    const min = new Float64Array(N + 1).fill(Infinity);
    const used = new Uint8Array(N + 1);
    do {
      used[j0] = 1;
      const i0 = p[j0];
      let delta = Infinity;
      let j1 = 0;
      for (let j = 1; j <= N; j++) {
        if (used[j]) continue;
        const cur = val(i0 - 1, j - 1) - u[i0] - v[j];
        if (cur < min[j]) {
          min[j] = cur;
          way[j] = j0;
        }
        if (min[j] < delta) {
          delta = min[j];
          j1 = j;
        }
      }
      for (let j = 0; j <= N; j++) {
        if (used[j]) {
          u[p[j]] += delta;
          v[j] -= delta;
        } else min[j] -= delta;
      }
      j0 = j1;
    } while (p[j0] !== 0);
    do {
      const j1 = way[j0];
      p[j0] = p[j1];
      j0 = j1;
    } while (j0);
  }
  const out = Array<number>(n).fill(-1);
  for (let j = 1; j <= N; j++) if (p[j] <= n && j <= m) out[p[j] - 1] = j - 1;
  return out;
}

const same = (a: Shape, b: Shape) => a.pts.length === b.pts.length && a.color === b.color && a.sub === b.sub && a.pts.every((p, i) => Math.abs(p.x - b.pts[i].x) < 0.01 && Math.abs(p.y - b.pts[i].y) < 0.01);

interface Match {
  pairs: Pair[];
  /** Quanto custou cada par. */
  cost: Map<string, number>;
  field: Field;
}

/** O movimento em volta de cada ponto, tirado dos pares em que dá para confiar. */
function fieldOf(list: { a: Shape; b: Shape; cost: number }[], S: number): Field {
  const good = list.filter((x) => x.cost < 1.3);
  if (!good.length) return STILL;
  const t = good.map(({ a, b, cost: c }) => {
    const r = bestFit(a, b);
    const line = thinOf(a) > 0.5 && a.len > S * 0.03;
    return { id: a.id, a: a.c, b: b.c, turn: line ? r.turn : 0, w: Math.sqrt(a.len + 4) / (0.15 + c), line };
  });
  const pull = 0.3 * Math.max(...t.map((q) => q.w)) * 0.3;
  return (p, self) => {
    let w = 0;
    let x = 0;
    let y = 0;
    let wt = 0;
    let turn = 0;
    for (const q of t) {
      // Um traço não se prevê por ele mesmo.
      if (q.id === self) continue;
      const d = dist(p, q.a) / (S * 0.12);
      const k = q.w / (0.2 + d * d * d);
      w += k;
      x += k * (q.b.x - q.a.x);
      y += k * (q.b.y - q.a.y);
      if (q.line) {
        wt += k;
        turn += k * q.turn;
      }
    }
    // Longe de tudo, o palpite volta para "parado".
    w += pull;
    return { x: p.x + x / w, y: p.y + y / w, turn: wt ? turn / wt : 0 };
  };
}

const costsOf = (A: Shape[], B: Shape[], S: number, field: Field, order?: number) =>
  A.map((a) => {
    const f = field(a.c, a.id);
    return B.map((b) => Math.min(2 * ALONE, cost(a, b, S, f, order)));
  });

function match(A: Shape[], B: Shape[], S: number, links: Link[], base: Field = STILL): Match {
  const fixed: Pair[] = [];
  const outA = new Set<string>();
  const outB = new Set<string>();
  for (const [a, b] of links) {
    if (a !== null && (outA.has(a) || !A.some((s) => s.id === a))) continue;
    if (b !== null && (outB.has(b) || !B.some((s) => s.id === b))) continue;
    if (a !== null) outA.add(a);
    if (b !== null) outB.add(b);
    if (a !== null && b !== null) fixed.push({ a, b, doubt: false, fixed: true });
  }
  // Traços que não mudaram nada (quadro duplicado): já estão casados.
  const still: Pair[] = [];
  for (const a of A) {
    if (outA.has(a.id)) continue;
    const b = B.find((q) => !outB.has(q.id) && same(a, q));
    if (!b) continue;
    outA.add(a.id);
    outB.add(b.id);
    still.push({ a: a.id, b: b.id, doubt: false });
  }
  const ra = A.filter((s) => !outA.has(s.id));
  const rb = B.filter((s) => !outB.has(s.id));
  const byA = new Map(A.map((s) => [s.id, s]));
  const byB = new Map(B.map((s) => [s.id, s]));
  const known = [...fixed, ...still].map((p) => ({ a: byA.get(p.a)!, b: byB.get(p.b)!, cost: 0.1 }));
  let field = known.length ? fieldOf(known, S) : base;
  let c: number[][] = [];
  let who: number[] = [];
  for (let pass = 0; pass < 3; pass++) {
    c = costsOf(ra, rb, S, field);
    who = ra.length && rb.length ? assign(c) : ra.map(() => -1);
    who = who.map((j, i) => (j >= 0 && c[i][j] < 2 * ALONE - 1e-9 ? j : -1));
    const found = who.flatMap((j, i) => (j < 0 ? [] : [{ a: ra[i], b: rb[j], cost: c[i][j] }]));
    field = known.length + found.length ? fieldOf([...known, ...found], S) : base;
  }
  // Para a dúvida, a ordem em que foram feitos não conta: é um indício fraco.
  c = costsOf(ra, rb, S, field, 0);
  const mate = new Map(who.map((j, i) => [j, i]));
  const costs = new Map<string, number>([...fixed, ...still].map((p) => [p.a, 0]));
  const auto = who.flatMap((j, i): Pair[] => {
    if (j < 0) return [];
    const mine = c[i][j];
    costs.set(ra[i].id, mine);
    // Quanto pioraria trocar com outro: se quase nada, é dúvida.
    let margin = Infinity;
    const rivals: string[] = [];
    let alone = mine > 1;
    for (let q = 0; q < rb.length; q++) {
      if (q === j) continue;
      const o = mate.get(q);
      const now = mine + (o === undefined ? ALONE : c[o][q]);
      const then = c[i][q] + (o === undefined ? ALONE : c[o][j]);
      margin = Math.min(margin, then - now);
      if (then - now >= SURE) continue;
      if (o === undefined) alone = true;
      else rivals.push(ra[o].id);
    }
    for (let q = 0; q < ra.length; q++) if (q !== i && who[q] < 0) {
      margin = Math.min(margin, c[q][j] - mine);
      if (c[q][j] - mine < SURE) alone = true;
    }
    return [{ a: ra[i].id, b: rb[j].id, rivals: alone ? undefined : rivals, doubt: margin < SURE || (mine > 1 && (ra.length > 1 || rb.length > 1)) }];
  });
  return { pairs: [...fixed, ...still, ...auto], cost: costs, field };
}

/** Junta dois traços pelas pontas mais próximas. */
function join(a: TP[], b: TP[]): { pts: TP[]; gap: number; flipA: boolean; flipB: boolean } {
  let best = { gap: Infinity, flipA: false, flipB: false };
  for (const flipA of [false, true]) {
    for (const flipB of [false, true]) {
      const gap = dist(flipA ? a[0] : a[a.length - 1], flipB ? b[b.length - 1] : b[0]);
      if (gap < best.gap) best = { gap, flipA, flipB };
    }
  }
  return { ...best, pts: [...(best.flipA ? [...a].reverse() : a), ...(best.flipB ? [...b].reverse() : b)] };
}

/**
 * O braço feito num traço só em um desenho e em dois no outro: parte o traço
 * inteiro no lugar certo, para cada pedaço ter o seu par.
 */
function splitLines(a: Drawing, b: Drawing, S: number, links: Link[]): { a: Drawing; b: Drawing; m: Match } {
  let m = match(a.lines.map(shape), b.lines.map(shape), S, links);
  const touched = new Set(links.flat());
  for (let round = 0; round < 12; round++) {
    let done = false;
    for (const side of ['b', 'a'] as const) {
      const whole = side === 'b' ? a : b;
      const cut = side === 'b' ? b : a;
      const used = new Set(m.pairs.map((p) => (side === 'b' ? p.b : p.a)));
      const lone = cut.lines.filter((l) => !used.has(l.id) && !touched.has(l.id));
      for (const l of lone) {
        const near = m.pairs.flatMap((p) => {
          const w = whole.lines.find((x) => x.id === (side === 'b' ? p.a : p.b))!;
          const c = cut.lines.find((x) => x.id === (side === 'b' ? p.b : p.a))!;
          if (p.fixed || w.closed || w.sub !== l.sub || c.color !== l.color || w.len < c.len * 1.15) return [];
          const j = join(c.pts, l.pts);
          if (j.gap > Math.max(10, 3 * (l.params[0] ?? 2))) return [];
          const sw = shape(w);
          const sj = shape({ ...c, pts: j.pts, len: lengthOf(j.pts), closed: false });
          const to = side === 'b' ? m.field(sw.c, sw.id) : null;
          const before = to ? cost(sw, shape(c), S, to) : cost(shape(c), sw, S, STILL(shape(c).c));
          const after = to ? cost(sw, sj, S, to) : cost(sj, sw, S, STILL(sj.c));
          // O traço inteiro tem de ter o tamanho dos dois juntos, sem ficar muito menos parecido.
          const off = (n: number) => Math.abs(Math.log(n / w.len));
          return after < Math.min(1.2, before + 0.35) && off(sj.len) < off(c.len) * 0.6 ? [{ w, c, l, after, j }] : [];
        });
        const best = near.sort((x, y) => x.after - y.after)[0];
        if (!best) continue;
        const { w, c, j } = best;
        const N = 64;
        const pw = resample(w.pts, N);
        // Em que sentido o traço inteiro corre em relação aos dois pedaços.
        const back = align(resample(j.pts, N), pw, false).b[0] !== pw[0];
        const run = back ? [...w.pts].reverse() : w.pts;
        const cutAt = (w.len * c.len) / (c.len + l.len);
        const [p1, p2] = cutLine(run, cutAt);
        const first = { ...w, id: `${w.id}/1`, pts: p1, len: lengthOf(p1) };
        const second = { ...w, id: `${w.id}/2`, pts: p2, len: lengthOf(p2) };
        whole.lines = whole.lines.flatMap((x) => (x === w ? [first, second] : [x]));
        m = match(a.lines.map(shape), b.lines.map(shape), S, links);
        done = true;
        break;
      }
      if (done) break;
    }
    if (!done) break;
  }
  return { a, b, m };
}

function cutLine(pts: TP[], want: number): [TP[], TP[]] {
  let n = 0;
  for (let i = 1; i < pts.length; i++) {
    const d = dist(pts[i - 1], pts[i]);
    if (n + d >= want && d > 0) {
      const u = (want - n) / d;
      const mid = { x: mix(pts[i - 1].x, pts[i].x, u), y: mix(pts[i - 1].y, pts[i].y, u), p: mix(pts[i - 1].p, pts[i].p, u) };
      return [[...pts.slice(0, i), mid], [mid, ...pts.slice(i)]];
    }
    n += d;
  }
  return [pts, [pts[pts.length - 1], pts[pts.length - 1]]];
}

// --- o caminho de cada curva -------------------------------------------------
interface C {
  x: number;
  y: number;
}
/** Giro + tamanho + arco que levam o centro de `ca` a `cb`. `arc`: 0 em linha reta, 1 em volta do ponto de giro. */
interface Path {
  ca: C;
  cb: C;
  turn: number;
  scale: number;
  arc: number;
}

function centerAt(p: Path, t: number): C {
  const line = { x: mix(p.ca.x, p.cb.x, t), y: mix(p.ca.y, p.cb.y, t) };
  if (p.arc <= 0 || t <= 0 || t >= 1) return line;
  // Ponto de giro: o que fica parado quando a curva gira e cresce.
  const wr = p.scale * Math.cos(p.turn);
  const wi = p.scale * Math.sin(p.turn);
  const d = (1 - wr) ** 2 + wi ** 2;
  if (d < 1e-4) return line;
  const nx = p.cb.x - (wr * p.ca.x - wi * p.ca.y);
  const ny = p.cb.y - (wr * p.ca.y + wi * p.ca.x);
  const zx = (nx * (1 - wr) - ny * wi) / d;
  const zy = (ny * (1 - wr) + nx * wi) / d;
  const s = p.scale ** t;
  const co = Math.cos(p.turn * t) * s;
  const si = Math.sin(p.turn * t) * s;
  const rx = p.ca.x - zx;
  const ry = p.ca.y - zy;
  const q = { x: zx + co * rx - si * ry, y: zy + si * rx + co * ry };
  return { x: mix(line.x, q.x, p.arc), y: mix(line.y, q.y, p.arc) };
}

/** Leva um ponto junto com o caminho, saindo de `a` (from 0) ou chegando em `b` (from 1). */
function carry(p: Path, q: C, from: 0 | 1, t: number): C {
  const c = centerAt(p, t);
  const s = p.scale ** (t - from);
  const g = p.turn * (t - from);
  const o = from ? p.cb : p.ca;
  const dx = q.x - o.x;
  const dy = q.y - o.y;
  return { x: c.x + s * (Math.cos(g) * dx - Math.sin(g) * dy), y: c.y + s * (Math.sin(g) * dx + Math.cos(g) * dy) };
}

export interface Morph {
  a: TP[];
  b: TP[];
  path: Path;
  /** Quanto cada pedacinho gira do primeiro ao segundo (null: liga ponto com ponto). */
  turns: number[] | null;
  closed: boolean;
}

/** Quem fecha um círculo à mão passa um pouco do começo (ou para um pouco antes): corta a sobra e junta as pontas. */
function seal(pts: TP[]): TP[] {
  const n = 121;
  const q = resample(pts, n);
  const unit = lengthOf(q) / (n - 1);
  const most = 14;
  let best = { i: 0, j: n - 1, v: Infinity };
  for (let i = 0; i <= most; i++) {
    for (let j = n - 1; j >= n - 1 - most; j--) {
      const v = dist(q[i], q[j]) + 0.12 * unit * (i + n - 1 - j);
      if (v < best.v) best = { i, j, v };
    }
  }
  const total = lengthOf(pts);
  // Volta aos pontos de verdade, para não perder detalhe.
  const cut: TP[] = [q[best.i]];
  let run = 0;
  pts.forEach((p, k) => {
    if (k) run += dist(pts[k - 1], p);
    const u = (run / total) * (n - 1);
    if (u > best.i && u < best.j) cut.push(p);
  });
  cut.push(q[best.j]);
  const [f, l] = [cut[0], cut[cut.length - 1]];
  const gap = { x: f.x - l.x, y: f.y - l.y };
  return cut.map((p, k) => {
    const u = k / (cut.length - 1) - 0.5;
    return { x: p.x + gap.x * u, y: p.y + gap.y * u, p: p.p };
  });
}

function morph(pa: TP[], pb: TP[], closed: boolean, near: number, still = false): Morph {
  if (closed) {
    pa = seal(pa);
    pb = seal(pb);
  }
  const n = clamp(Math.round(Math.max(lengthOf(pa), lengthOf(pb)) / 5), 12, 220) + 1;
  const a = resample(pa, n);
  const r = align(a, resample(pb, n), closed, near);
  const b = r.b;
  const line = clamp((thin(a) - 0.35) / 0.3, 0, 1);
  const path: Path = { ca: center(a), cb: center(b), turn: line > 0 ? r.turn : 0, scale: r.scale, arc: line };
  if (still) return { a, b, path: { ...path, turn: 0, scale: 1, arc: 0 }, turns: null, closed };
  const ang = (q: TP[], i: number) => Math.atan2(q[i + 1].y - q[i].y, q[i + 1].x - q[i].x);
  const raw = Array.from({ length: n - 1 }, (_, i) => wrap(ang(b, i) - ang(a, i) - r.turn));
  // Começa no pedaço que gira como a curva toda e vai para os lados sem pular voltas.
  let s = 0;
  raw.forEach((v, i) => Math.abs(v) < Math.abs(raw[s]) && (s = i));
  for (let i = s + 1; i < raw.length; i++) raw[i] = raw[i - 1] + wrap(raw[i] - raw[i - 1]);
  for (let i = s - 1; i >= 0; i--) raw[i] = raw[i + 1] + wrap(raw[i] - raw[i + 1]);
  // Rabisco com voltas diferentes: girar pedaço por pedaço daria um nó.
  const wild = raw.some((v) => Math.abs(v) > Math.PI * 1.1);
  const m: Morph = { a, b, path, turns: wild ? null : raw.map((v) => v + r.turn), closed };
  // Um anel que não fecha no meio do caminho: melhor ponto com ponto.
  if (closed && m.turns) {
    let [x, y] = [0, 0];
    for (let i = 0; i < n - 1; i++) {
      const g = ang(a, i) + m.turns[i] / 2;
      const len = (dist(a[i], a[i + 1]) + dist(b[i], b[i + 1])) / 2;
      x += Math.cos(g) * len;
      y += Math.sin(g) * len;
    }
    if (Math.hypot(x, y) > 0.08 * lengthOf(a)) m.turns = null;
  }
  return m;
}

function morphAt(m: Morph, t: number): TP[] {
  const { a, b } = m;
  if (t <= 0) return a;
  if (t >= 1) return b;
  const n = a.length;
  const c = centerAt(m.path, t);
  let out: TP[];
  if (m.turns) {
    out = [{ x: 0, y: 0, p: mix(a[0].p, b[0].p, t) }];
    for (let i = 0; i < n - 1; i++) {
      const la = dist(a[i], a[i + 1]);
      const g = Math.atan2(a[i + 1].y - a[i].y, a[i + 1].x - a[i].x) + m.turns[i] * t;
      const len = mix(la, dist(b[i], b[i + 1]), t);
      out.push({ x: out[i].x + Math.cos(g) * len, y: out[i].y + Math.sin(g) * len, p: mix(a[i + 1].p, b[i + 1].p, t) });
    }
    if (m.closed) {
      // As pontas têm de se encontrar: espalha a sobra pela curva.
      const ex = out[n - 1].x - mix(a[n - 1].x - a[0].x, b[n - 1].x - b[0].x, t);
      const ey = out[n - 1].y - mix(a[n - 1].y - a[0].y, b[n - 1].y - b[0].y, t);
      out = out.map((p, i) => ({ x: p.x - (ex * i) / (n - 1), y: p.y - (ey * i) / (n - 1), p: p.p }));
    }
  } else {
    // Desgira, mistura ponto com ponto e gira de volta.
    out = a.map((p, i) => {
      const qa = carry(m.path, p, 0, t);
      const qb = carry(m.path, b[i], 1, t);
      return { x: mix(qa.x, qb.x, t), y: mix(qa.y, qb.y, t), p: mix(p.p, b[i].p, t) };
    });
  }
  const o = center(out);
  return out.map((p) => ({ x: p.x + c.x - o.x, y: p.y + c.y - o.y, p: p.p }));
}

export interface Move {
  a: Line;
  b: Line;
  m: Morph;
  /** Pontas que encostam em outro traço nos dois desenhos. */
  joints: Joint[];
}
interface Joint {
  end: 0 | 1;
  /** Índice do outro traço e onde nele (0..1), em cada desenho. */
  on: number;
  ua: number;
  ub: number;
  da: C;
  db: C;
  /** Ponta com ponta: cada um cede metade. */
  half: boolean;
}
export interface AreaMove {
  a: Area | null;
  b: Area | null;
  m: Morph | null;
}

const pointAt = (pts: TP[], u: number): C => {
  const v = clamp(u, 0, 1) * (pts.length - 1);
  const i = Math.min(pts.length - 2, Math.floor(v));
  return { x: mix(pts[i].x, pts[i + 1].x, v - i), y: mix(pts[i].y, pts[i + 1].y, v - i) };
};
const nearest = (pts: TP[], p: C): { u: number; d: number } => {
  let best = { u: 0, d: Infinity };
  pts.forEach((q, i) => {
    const d = dist(p, q);
    if (d < best.d) best = { u: i / (pts.length - 1), d };
  });
  return best;
};

function findJoints(moves: Move[]) {
  moves.forEach((mv, i) => {
    if (mv.m.closed) return;
    for (const end of [0, 1] as const) {
      const pa = mv.m.a[end ? mv.m.a.length - 1 : 0];
      const pb = mv.m.b[end ? mv.m.b.length - 1 : 0];
      let best: (Joint & { d: number }) | null = null;
      moves.forEach((o, j) => {
        if (i === j || o.a.sub !== mv.a.sub) return;
        const reach = 8 + 1.5 * ((mv.a.params[0] ?? 2) + (o.a.params[0] ?? 2));
        const na = nearest(o.m.a, pa);
        if (na.d > reach) return;
        const nb = nearest(o.m.b, pb);
        if (nb.d > reach) return;
        const qa = pointAt(o.m.a, na.u);
        const qb = pointAt(o.m.b, nb.u);
        const tip = (u: number) => u < 0.04 || u > 0.96;
        const d = na.d + nb.d;
        if (!best || d < best.d) best = { end, on: j, ua: na.u, ub: nb.u, da: { x: pa.x - qa.x, y: pa.y - qa.y }, db: { x: pb.x - qb.x, y: pb.y - qb.y }, half: !o.m.closed && tip(na.u) && tip(nb.u), d };
      });
      if (best) mv.joints.push(best);
    }
  });
}

/** Lê os dois desenhos, casa os traços e prepara o caminho de cada um. */
export function planTween(A: { line: Op[]; color: Op[] }, B: { line: Op[]; color: Op[] }, W: number, H: number, links: Link[] = []): Tween {
  const da = readDrawing(A.line, A.color, W, H);
  const db = readDrawing(B.line, B.color, W, H);
  const all = [...da.lines, ...db.lines].flatMap((l) => l.pts).concat([...da.areas, ...db.areas].flatMap((r) => r.poly));
  let [x0, y0, x1, y1] = [Infinity, Infinity, -Infinity, -Infinity];
  for (const p of all) {
    x0 = Math.min(x0, p.x);
    y0 = Math.min(y0, p.y);
    x1 = Math.max(x1, p.x);
    y1 = Math.max(y1, p.y);
  }
  const S = Math.max(80, Math.hypot(x1 - x0, y1 - y0) || 0);
  const { a, b, m } = splitLines(da, db, S, links);
  const la = new Map(a.lines.map((l) => [l.id, l]));
  const lb = new Map(b.lines.map((l) => [l.id, l]));
  const moves: Move[] = m.pairs.map((p) => {
    const x = la.get(p.a)!;
    const y = lb.get(p.b)!;
    return { a: x, b: y, m: morph(x.pts, y.pts, x.closed && y.closed, m.field(center(x.pts)).turn), joints: [] };
  });
  borrowArcs(moves, S);
  findJoints(moves);
  const am = match(a.areas.map(shapeOf), b.areas.map(shapeOf), S, [], m.field);
  const ra = new Map(a.areas.map((r) => [r.id, r]));
  const rb = new Map(b.areas.map((r) => [r.id, r]));
  const areas: AreaMove[] = am.pairs.map((p) => {
    const x = ra.get(p.a)!;
    const y = rb.get(p.b)!;
    ra.delete(p.a);
    rb.delete(p.b);
    return { a: x, b: y, m: morph(x.poly, y.poly, true, m.field(center(x.poly)).turn) };
  });
  ra.forEach((r) => areas.push({ a: r, b: null, m: null }));
  rb.forEach((r) => areas.push({ a: null, b: r, m: null }));
  const ua = new Set(m.pairs.map((p) => p.a));
  const ub = new Set(m.pairs.map((p) => p.b));
  return { a, b, pairs: m.pairs, moves, areas, loneA: a.lines.filter((l) => !ua.has(l.id)).map((l) => l.id), loneB: b.lines.filter((l) => !ub.has(l.id)).map((l) => l.id) };
}

/** Uma mão redonda ou um ponto não dizem quanto giraram: se combinam com o giro de um traço comprido, vão no mesmo arco. */
function borrowArcs(moves: Move[], S: number) {
  const long = moves.filter((x) => x.m.path.arc > 0.8 && Math.abs(x.m.path.turn) > 0.12 && x.a.len > S * 0.06);
  for (const mv of moves) {
    const p = mv.m.path;
    const gone = dist(p.ca, p.cb);
    if (p.arc > 0.8 || gone < 2) continue;
    let best: Path | null = null;
    let low = Math.max(3, gone * 0.25);
    for (const l of long) {
      const e = dist(carry(l.m.path, p.ca, 0, 1), p.cb) + 0.02 * dist(p.ca, l.m.path.ca);
      if (e < low) {
        low = e;
        best = l.m.path;
      }
    }
    if (best) mv.m = { ...mv.m, path: { ...p, turn: best.turn, scale: best.scale, arc: 1 } };
  }
}

const hex = (c: string) => [1, 3, 5].map((i) => parseInt(c.slice(i, i + 2), 16));
function mixColor(a: string, b: string, t: number): string {
  if (a === b) return a;
  const [x, y] = [hex(a), hex(b)];
  return `#${x.map((v, i) => Math.round(mix(v, y[i], t)).toString(16).padStart(2, '0')).join('')}`;
}

/** Os pares que ainda pedem uma olhada, sabendo os que a pessoa confirmou ("a|b"). */
export function unsure(pairs: Pair[], ok: string[]): Pair[] {
  const sure = new Set(pairs.filter((p) => p.fixed || ok.includes(`${p.a}|${p.b}`)).map((p) => p.a));
  return pairs.filter((p) => p.doubt && !sure.has(p.a) && !(p.rivals?.length && p.rivals.every((r) => sure.has(r))));
}

/** O desenho em `t` (0: o primeiro; 1: o segundo). */
export function tweenAt(tw: Tween, t: number): TweenFrame {
  const curves = tw.moves.map((x) => morphAt(x.m, t));
  if (t > 0 && t < 1) {
    // Encosta de novo as pontas que estavam ligadas (o antebraço no braço).
    for (let round = 0; round < 3; round++) {
      const was = curves.map((c) => c);
      tw.moves.forEach((mv, i) => {
        if (!mv.joints.length) return;
        const c = was[i];
        const n = c.length;
        const pull: [C, C] = [{ x: 0, y: 0 }, { x: 0, y: 0 }];
        for (const j of mv.joints) {
          const q = pointAt(was[j.on], mix(j.ua, j.ub, t));
          const e = c[j.end ? n - 1 : 0];
          const k = j.half ? 0.5 : 1;
          pull[j.end] = { x: k * (q.x + mix(j.da.x, j.db.x, t) - e.x), y: k * (q.y + mix(j.da.y, j.db.y, t) - e.y) };
        }
        curves[i] = c.map((p, k) => {
          const u = k / (n - 1);
          return { x: p.x + pull[0].x * (1 - u) + pull[1].x * u, y: p.y + pull[0].y * (1 - u) + pull[1].y * u, p: p.p };
        });
      });
    }
  }
  const near = (p: C, side: 'ca' | 'cb'): Path | null => {
    let best: Path | null = null;
    let low = Infinity;
    for (const x of tw.moves) {
      const d = dist(p, x.m.path[side]);
      if (d < low) {
        low = d;
        best = x.m.path;
      }
    }
    return best;
  };
  const follow = (pts: TP[], from: 0 | 1): TP[] => {
    const path = near(center(pts), from ? 'cb' : 'ca');
    return path ? pts.map((p) => ({ ...carry(path, p, from, t), p: p.p })) : pts;
  };
  const lines: TweenLine[] = tw.moves.map((mv, i) => {
    const side = t < 0.5 ? mv.a : mv.b;
    let params = mv.a.brush === mv.b.brush ? mv.a.params.map((v, k) => mix(v, mv.b.params[k] ?? v, t)) : side.params;
    // O anel fechado não tem pontas: afinar ali deixaria uma fresta (e o balde vazaria).
    if (mv.m.closed) params = params.map((v, k) => (k === TAPER ? 0 : v));
    return { sub: mv.a.sub, brush: side.brush, color: mixColor(mv.a.color, mv.b.color, t), params, pts: curves[i], z: mv.a.z };
  });
  const lone = (ids: string[], d: Drawing, from: 0 | 1) => {
    for (const id of ids) {
      const l = d.lines.find((x) => x.id === id);
      if (l) lines.push({ sub: l.sub, brush: l.brush, color: l.color, params: l.params, pts: follow(l.pts, from), z: l.z });
    }
  };
  lone(t < 0.5 ? tw.loneA : tw.loneB, t < 0.5 ? tw.a : tw.b, t < 0.5 ? 0 : 1);
  const areas = tw.areas.flatMap((r): TweenArea[] => {
    if (r.a && r.b && r.m) return [{ sub: r.a.sub, color: mixColor(r.a.color, r.b.color, t), poly: morphAt(r.m, t), z: r.a.z }];
    const one = t < 0.5 ? r.a : r.b;
    return one ? [{ sub: one.sub, color: one.color, poly: follow(one.poly, t < 0.5 ? 0 : 1), z: one.z }] : [];
  });
  return { lines: lines.sort((x, y) => x.z - y.z), areas: areas.sort((x, y) => x.z - y.z), stamps: stampsAt(tw, t) };
}

/** Pixels colados: o mesmo pedaço nos dois desenhos gira e anda; um diferente troca no meio. */
function stampsAt(tw: Tween, t: number): TweenStamp[] {
  const left = [...tw.b.stamps];
  const out: TweenStamp[] = [];
  for (const s of tw.a.stamps) {
    const i = left.findIndex((q) => q.sub === s.sub && q.op.w === s.op.w && q.op.h === s.op.h && q.op.x === s.op.x && q.op.y === s.op.y);
    if (i < 0) {
      if (t < 0.5) out.push({ sub: s.sub, op: s.op, m: s.m, z: s.z });
      continue;
    }
    const e = left.splice(i, 1)[0];
    const mid: TP = { x: s.op.x + s.op.w / 2, y: s.op.y + s.op.h / 2, p: 1 };
    const g = (m: number[]) => ({ turn: Math.atan2(m[1], m[0]), scale: Math.hypot(m[0], m[1]) });
    const [ga, gb] = [g(s.m), g(e.m)];
    const path: Path = { ca: at(s.m, mid), cb: at(e.m, mid), turn: wrap(gb.turn - ga.turn), scale: gb.scale / ga.scale, arc: 1 };
    const c = centerAt(path, t);
    const k = ga.scale * path.scale ** t;
    const a = ga.turn + path.turn * t;
    const [co, si] = [Math.cos(a) * k, Math.sin(a) * k];
    out.push({ sub: s.sub, op: s.op, m: [co, si, -si, co, c.x - (co * mid.x - si * mid.y), c.y - (si * mid.x + co * mid.y)], z: s.z });
  }
  if (t >= 0.5) for (const s of left) out.push({ sub: s.sub, op: s.op, m: s.m, z: s.z });
  return out;
}

// --- a pessoa mexe nos pares -------------------------------------------------
const base = (id: string) => id.split('/')[0];

/** Liga `a` com `b` (null: deixa sem par), tirando o que foi escolhido antes para os dois. */
export function setLink(links: Link[], a: string | null, b: string | null): Link[] {
  const x = a && base(a);
  const y = b && base(b);
  return [...links.filter(([p, q]) => !(x && p === x) && !(y && q === y)), [x, y]];
}

/** O traço mais perto de `p` (até `reach` px). */
export function lineNear(lines: Line[], p: C, reach: number): { id: string; d: number } | null {
  let best: { id: string; d: number } | null = null;
  for (const l of lines) {
    for (let i = 0; i < l.pts.length; i++) {
      const a = l.pts[Math.max(0, i - 1)];
      const b = l.pts[i];
      const dd = (b.x - a.x) ** 2 + (b.y - a.y) ** 2;
      const u = dd ? clamp(((p.x - a.x) * (b.x - a.x) + (p.y - a.y) * (b.y - a.y)) / dd, 0, 1) : 0;
      const d = Math.hypot(p.x - mix(a.x, b.x, u), p.y - mix(a.y, b.y, u)) - (l.params[0] ?? 2);
      if (d < reach && (!best || d < best.d)) best = { id: l.id, d };
    }
  }
  return best;
}
