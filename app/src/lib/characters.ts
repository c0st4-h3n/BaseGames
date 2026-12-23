// Personagens prontos do modo guiado. Cada um é uma lista de formas por parte
// (a mesma lista vira a figura do cartão e os traços do projeto), com o
// esqueleto já no lugar.
import { MOUTH_IDS } from './lipsync';
import type { LookKey } from './face';
import type { Op } from './ops';
import type { PartId } from './parts';
import type { Rest } from './rig';
import { polygonRuns, sketch, type P } from './suggest';

export type CharacterId = 'nina' | 'teo' | 'bip' | 'gomo';
export interface Character {
  id: CharacterId;
  name: string;
  skin: string;
  shirt: string;
  pants: string;
  hair: string;
}
export const CHARACTERS: Character[] = [
  { id: 'nina', name: 'Nina', skin: '#c98a62', shirt: '#f2b53a', pants: '#2f5d8a', hair: '#2a1d18' },
  { id: 'teo', name: 'Téo', skin: '#f0c3a0', shirt: '#2f8f6b', pants: '#3b3a45', hair: '#c2522b' },
  { id: 'bip', name: 'Bip', skin: '#b9c4cc', shirt: '#8796a1', pants: '#5d6b76', hair: '#d62d12' },
  { id: 'gomo', name: 'Gomo', skin: '#9a86d8', shirt: '#9a86d8', pants: '#8069c4', hair: '#5b479c' },
];
export const characterOf = (id: string | undefined) => CHARACTERS.find((c) => c.id === id) ?? null;

/** Uma área pintada (`fill`) ou uma linha de espessura `w`. */
export type Shape = { pts: P[]; color: string; w?: number };

const INK = '#1a1a1a';
const LINE = 2.6;

type V = [number, number];
type Joints = Record<'topo' | 'pescoco' | 'boca' | 'quadril' | 'ombroE' | 'cotE' | 'maoE' | 'ombroD' | 'cotD' | 'maoD' | 'pernaE' | 'joeE' | 'peE' | 'pernaD' | 'joeD' | 'peD', V>;
/** E e D são os lados da tela; o esquerdo do personagem é o D. */
const BASE: Joints = {
  topo: [0, -178], pescoco: [0, -92], boca: [0, -114], quadril: [0, -4],
  ombroE: [-32, -76], cotE: [-60, -44], maoE: [-86, -10], ombroD: [32, -76], cotD: [60, -44], maoD: [86, -10],
  pernaE: [-15, 2], joeE: [-20, 54], peE: [-23, 106], pernaD: [15, 2], joeD: [20, 54], peD: [23, 106],
};

/** Braço levantado nos cartões: ângulos do braço e do antebraço (0 é para baixo). */
export type ArmPose = { E?: V; D?: V };

function posed(o: ArmPose): Joints {
  const j = { ...BASE };
  const len = (a: V, b: V) => Math.hypot(b[0] - a[0], b[1] - a[1]);
  for (const s of ['E', 'D'] as const) {
    const a = o[s];
    if (!a) continue;
    const k = s === 'E' ? -1 : 1;
    const go = (p: V, n: number, deg: number): V => [p[0] + k * Math.sin((deg * Math.PI) / 180) * n, p[1] + Math.cos((deg * Math.PI) / 180) * n];
    j[`cot${s}`] = go(BASE[`ombro${s}`], len(BASE[`ombro${s}`], BASE[`cot${s}`]), a[0]);
    j[`mao${s}`] = go(j[`cot${s}`], len(BASE[`cot${s}`], BASE[`mao${s}`]), a[1]);
  }
  return j;
}

const pt = ([x, y]: V): P => ({ x, y });
const oval = (cx: number, cy: number, rx: number, ry: number, n = 36): P[] => Array.from({ length: n + 1 }, (_, i) => ({ x: cx + rx * Math.cos((i / n) * 2 * Math.PI), y: cy + ry * Math.sin((i / n) * 2 * Math.PI) }));
/** Curva por pontos de controle: [início, (controle, fim)…]. */
function bend(first: V, ...rest: [V, V][]): P[] {
  const out: P[] = [pt(first)];
  let a = first;
  for (const [c, b] of rest) {
    for (let i = 1; i <= 14; i++) {
      const t = i / 14;
      const u = 1 - t;
      out.push({ x: u * u * a[0] + 2 * u * t * c[0] + t * t * b[0], y: u * u * a[1] + 2 * u * t * c[1] + t * t * b[1] });
    }
    a = b;
  }
  return out;
}
function round(x: number, y: number, w: number, h: number, r: number): P[] {
  return bend([x + r, y], [[x + w / 2, y], [x + w - r, y]], [[x + w, y], [x + w, y + r]], [[x + w, y + h / 2], [x + w, y + h - r]], [[x + w, y + h], [x + w - r, y + h]], [[x + w / 2, y + h], [x + r, y + h]], [[x, y + h], [x, y + h - r]], [[x, y + h / 2], [x, y + r]], [[x, y], [x + r, y]]);
}
const area = (pts: P[], color: string): Shape[] => [{ pts, color }, { pts: [...pts, pts[0]], color: INK, w: LINE }];
const tube = (pts: V[], color: string, w: number): Shape[] => [{ pts: pts.map(pt), color: INK, w: w + 5 }, { pts: pts.map(pt), color, w }];

const arm = (c: Character, j: Joints, s: 'E' | 'D'): Shape[] => {
  const [o, e, m] = [j[`ombro${s}`], j[`cot${s}`], j[`mao${s}`]];
  return [...tube([o, e, m], c.skin, 14), ...tube([o, [(o[0] + e[0]) / 2, (o[1] + e[1]) / 2]], c.shirt, 16), ...area(oval(m[0], m[1], 9, 9), c.skin)];
};
const leg = (c: Character, j: Joints, s: 'E' | 'D'): Shape[] => {
  const k = s === 'E' ? -1 : 1;
  const [x, y] = j[`pe${s}`];
  const shoe = bend([-9, -4], [[0, -9], [6, -4]], [[14, -3], [15, 5]], [[3, 5.5], [-9, 5]]).map((p) => ({ x: x + p.x * k, y: y + p.y }));
  return [...tube([j[`perna${s}`], j[`joe${s}`], [x, y - 7]], c.pants, 18), ...area(shoe, c.hair)];
};
const torso = (c: Character): Shape[] => area(bend([-26, -84], [[0, -94], [26, -84]], [[32, -44], [27, 2]], [[0, 10], [-27, 2]], [[-32, -44], [-26, -84]]), c.shirt);
const hair = (c: Character): Shape[] => {
  if (c.id === 'nina') return [...area(oval(0, -186, 17, 17), c.hair), ...area(bend([-41, -136], [[-44, -181], [0, -181]], [[44, -181], [41, -136]], [[30, -160], [0, -161]], [[-28, -160], [-41, -136]]), c.hair)];
  if (c.id === 'teo') return area(bend([-41, -150], [[-40, -183], [0, -183]], [[40, -183], [41, -150]], [[60, -150], [65, -143]], [[30, -155], [-41, -150]]), c.hair);
  if (c.id === 'gomo') return [];
  return [{ pts: [{ x: 0, y: -176 }, { x: 0, y: -196 }], color: INK, w: LINE }, ...area(oval(0, -200, 7, 7), c.hair), ...area(round(-50, -146, 10, 24, 4), c.hair), ...area(round(40, -146, 10, 24, 4), c.hair)];
};
const head = (c: Character): Shape[] => {
  const ears = c.id === 'gomo' ? [-1, 1].flatMap((k) => area([{ x: 32 * k, y: -160 }, { x: 40 * k, y: -198 }, { x: 10 * k, y: -174 }], c.hair)) : [];
  return [...area([{ x: -8, y: -102 }, { x: 8, y: -102 }, { x: 8, y: -82 }, { x: -8, y: -82 }], c.skin), ...ears, ...area(c.id === 'bip' ? round(-40, -176, 80, 78, 18) : oval(0, -136, 40, 42), c.skin), ...hair(c)];
};
const eyes = (c: Character, shut: boolean): Shape[] => {
  if (shut) return (c.id === 'gomo' ? [0] : [-14, 14]).map((x) => ({ pts: bend([x - (c.id === 'gomo' ? 12 : 6), -140], [[x, -134], [x + (c.id === 'gomo' ? 12 : 6), -140]]), color: INK, w: 3 }));
  if (c.id === 'gomo') return [...area(oval(0, -144, 13, 13), '#ffffff'), { pts: oval(1, -143, 6, 6), color: INK }];
  return [-14, 14].map((x) => ({ pts: oval(x, -138, 4.6, 4.6), color: INK }));
};
const mouth = (k: LookKey | 'base'): Shape[] => {
  const s = sketch(k, 'boca', { x: BASE.boca[0] - 11, y: BASE.boca[1] - 2, w: 22, h: 4 });
  return s ? [...s.fills.map((f) => ({ pts: f.pts, color: f.color })), ...s.lines.map((pts) => ({ pts, color: INK, w: LINE }))] : [];
};

export interface CastLayer {
  part: PartId;
  name: string;
  shapes: Shape[];
  looks?: { key: LookKey; shapes: Shape[] }[];
}

/** As camadas, de cima para baixo. */
export function castLayers(c: Character, pose: ArmPose = {}, talking?: LookKey): CastLayer[] {
  const j = posed(pose);
  return [
    { part: 'braco-esq', name: 'Braço esquerdo', shapes: arm(c, j, 'D') },
    { part: 'boca', name: 'Boca', shapes: mouth(talking ?? 'base'), looks: MOUTH_IDS.filter((k) => k !== 'X').map((k) => ({ key: k as LookKey, shapes: mouth(k as LookKey) })) },
    { part: 'olho-esq', name: 'Olhos', shapes: eyes(c, false), looks: [{ key: 'piscar', shapes: eyes(c, true) }] },
    { part: 'cabeca', name: 'Cabeça', shapes: head(c) },
    { part: 'tronco', name: 'Tronco', shapes: torso(c) },
    { part: 'braco-dir', name: 'Braço direito', shapes: arm(c, j, 'E') },
    { part: 'coxa-esq', name: 'Perna esquerda', shapes: leg(c, j, 'D') },
    { part: 'coxa-dir', name: 'Perna direita', shapes: leg(c, j, 'E') },
  ];
}

/** O tamanho dele na folha de 1080 de altura, com os pés perto do chão. */
const K = 2.75;
const spot = (W: number, H: number) => (p: P): P => ({ x: W / 2 + p.x * K, y: H - 90 + (p.y - 111) * K });

export function castRest(W: number, H: number): Rest {
  const to = spot(W, H);
  const at = (x: number, y: number) => to({ x, y });
  const r: Rest = { quadril: at(0, -4), peito: at(0, -46), pescoco: at(0, -90), topo: at(0, -178) };
  for (const [lado, s, k] of [['esq', 'D', 1], ['dir', 'E', -1]] as const) {
    const j = (n: 'ombro' | 'cot' | 'mao' | 'perna' | 'joe' | 'pe') => to(pt(BASE[`${n}${s}`]));
    r[`ombro-${lado}`] = j('ombro');
    r[`cotovelo-${lado}`] = j('cot');
    r[`pulso-${lado}`] = j('mao');
    r[`dedos-${lado}`] = at(BASE[`mao${s}`][0] + 6 * k, BASE[`mao${s}`][1] + 8);
    r[`perna-${lado}`] = j('perna');
    r[`joelho-${lado}`] = j('joe');
    r[`tornozelo-${lado}`] = at(BASE[`pe${s}`][0], BASE[`pe${s}`][1] - 3);
    r[`ponta-${lado}`] = at(BASE[`pe${s}`][0] + 13 * k, BASE[`pe${s}`][1] + 3);
  }
  return r;
}

/** Linha lisa de espessura fixa, no formato do motor. */
export const lineParams = (w: number) => [w / 2, 0.95, 1, 1, 1, 0, 0, 0.12];

/** As formas como operações do projeto (px da folha). */
export function shapeOps(shapes: Shape[], seq: number, W: number, H: number): Op[] {
  return shapes.flatMap((s): Op[] => {
    if (s.w !== undefined) return [{ kind: 'stroke', seq, brush: 'caneta', color: s.color, erase: false, params: lineParams(s.w), points: Float32Array.from(dense(s.pts, Math.max(2, s.w)).flatMap((p) => [p.x, p.y, 1])) }];
    const runs = polygonRuns(s.pts, W, H);
    return runs.length ? [{ kind: 'fill', seq, color: s.color, runs }] : [];
  });
}
/** Pontos a cada `step`: as pontas e os cantos ficam onde estão. */
function dense(pts: P[], step: number): P[] {
  const out: P[] = pts.slice(0, 1);
  for (let i = 1; i < pts.length; i++) {
    const a = pts[i - 1];
    const b = pts[i];
    const n = Math.max(1, Math.ceil(Math.hypot(b.x - a.x, b.y - a.y) / step));
    for (let k = 1; k <= n; k++) out.push({ x: a.x + ((b.x - a.x) * k) / n, y: a.y + ((b.y - a.y) * k) / n });
  }
  return out;
}

export function castOps(shapes: Shape[], seq: number, W: number, H: number): Op[] {
  const to = spot(W, H);
  return shapeOps(shapes.map((s) => ({ ...s, pts: s.pts.map(to), ...(s.w === undefined ? {} : { w: s.w * K }) })), seq, W, H);
}
