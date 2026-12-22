// As partes do personagem (Fase 4): cabeça, rosto, tronco, braços e pernas.
// Cada camada pode dizer que parte ela é e onde ela gira (o ponto de giro).
// Esquerdo e direito são do personagem: de frente, o esquerdo dele fica à
// direita na tela.
import { group, drawLayer, walk, type DrawLayer, type Group, type LayerId, type Node, type Tree } from './layers';

export type PartId =
  | 'cabeca'
  | 'olho-esq'
  | 'olho-dir'
  | 'sobrancelhas'
  | 'nariz'
  | 'boca'
  | 'tronco'
  | 'braco-esq'
  | 'antebraco-esq'
  | 'mao-esq'
  | 'braco-dir'
  | 'antebraco-dir'
  | 'mao-dir'
  | 'coxa-esq'
  | 'canela-esq'
  | 'pe-esq'
  | 'coxa-dir'
  | 'canela-dir'
  | 'pe-dir'
  | 'pescoco'
  | 'rabo'
  | 'asa-esq'
  | 'asa-dir';

export type GroupId = 'cabeca' | 'tronco' | 'braco-esq' | 'braco-dir' | 'perna-esq' | 'perna-dir' | 'bichos';

export interface Part {
  id: PartId;
  /** Nome completo ("Olho esquerdo"). */
  name: string;
  /** Nome dentro do grupo ("Braço", no grupo "Braço esquerdo"). */
  short: string;
  /** Artigo, para as frases ("o braço esquerdo", "a cabeça"). */
  art: 'o' | 'a' | 'as';
  group: GroupId;
  /** A parte em que ela se prende (o ponto de giro fica do lado dela). */
  parent: PartId | null;
  /** Nome do ponto de giro. */
  joint: string;
  /** Gira no centro (rosto, tronco) ou na ponta que encosta na parte de cima. */
  center: boolean;
}

const P = (id: PartId, name: string, short: string, art: Part['art'], g: GroupId, parent: PartId | null, joint: string, center = false): Part => ({ id, name, short, art, group: g, parent, joint, center });

export const PARTS: Record<PartId, Part> = {
  cabeca: P('cabeca', 'Cabeça', 'Cabeça', 'a', 'cabeca', 'tronco', 'Pescoço'),
  'olho-esq': P('olho-esq', 'Olho esquerdo', 'Olho esq.', 'o', 'cabeca', 'cabeca', 'Centro', true),
  'olho-dir': P('olho-dir', 'Olho direito', 'Olho dir.', 'o', 'cabeca', 'cabeca', 'Centro', true),
  sobrancelhas: P('sobrancelhas', 'Sobrancelhas', 'Sobrancelhas', 'as', 'cabeca', 'cabeca', 'Centro', true),
  nariz: P('nariz', 'Nariz', 'Nariz', 'o', 'cabeca', 'cabeca', 'Centro', true),
  boca: P('boca', 'Boca', 'Boca', 'a', 'cabeca', 'cabeca', 'Centro', true),
  tronco: P('tronco', 'Tronco', 'Tronco', 'o', 'tronco', null, 'Centro', true),
  'braco-esq': P('braco-esq', 'Braço esquerdo', 'Braço', 'o', 'braco-esq', 'tronco', 'Ombro'),
  'antebraco-esq': P('antebraco-esq', 'Antebraço esquerdo', 'Antebraço', 'o', 'braco-esq', 'braco-esq', 'Cotovelo'),
  'mao-esq': P('mao-esq', 'Mão esquerda', 'Mão', 'a', 'braco-esq', 'antebraco-esq', 'Pulso'),
  'braco-dir': P('braco-dir', 'Braço direito', 'Braço', 'o', 'braco-dir', 'tronco', 'Ombro'),
  'antebraco-dir': P('antebraco-dir', 'Antebraço direito', 'Antebraço', 'o', 'braco-dir', 'braco-dir', 'Cotovelo'),
  'mao-dir': P('mao-dir', 'Mão direita', 'Mão', 'a', 'braco-dir', 'antebraco-dir', 'Pulso'),
  'coxa-esq': P('coxa-esq', 'Coxa esquerda', 'Coxa', 'a', 'perna-esq', 'tronco', 'Quadril'),
  'canela-esq': P('canela-esq', 'Canela esquerda', 'Canela', 'a', 'perna-esq', 'coxa-esq', 'Joelho'),
  'pe-esq': P('pe-esq', 'Pé esquerdo', 'Pé', 'o', 'perna-esq', 'canela-esq', 'Tornozelo'),
  'coxa-dir': P('coxa-dir', 'Coxa direita', 'Coxa', 'a', 'perna-dir', 'tronco', 'Quadril'),
  'canela-dir': P('canela-dir', 'Canela direita', 'Canela', 'a', 'perna-dir', 'coxa-dir', 'Joelho'),
  'pe-dir': P('pe-dir', 'Pé direito', 'Pé', 'o', 'perna-dir', 'canela-dir', 'Tornozelo'),
  pescoco: P('pescoco', 'Pescoço', 'Pescoço', 'o', 'bichos', 'tronco', 'Base do pescoço'),
  rabo: P('rabo', 'Rabo', 'Rabo', 'o', 'bichos', 'tronco', 'Começo do rabo'),
  'asa-esq': P('asa-esq', 'Asa esquerda', 'Asa esq.', 'a', 'bichos', 'tronco', 'Começo da asa'),
  'asa-dir': P('asa-dir', 'Asa direita', 'Asa dir.', 'a', 'bichos', 'tronco', 'Começo da asa'),
};

export const PART_IDS = Object.keys(PARTS) as PartId[];

export function isPart(v: unknown): v is PartId {
  return typeof v === 'string' && v in PARTS;
}

/** Grupos na ordem do PartPicker, com as partes na ordem de desenhar. */
export const GROUPS: { id: GroupId; name: string; parts: PartId[] }[] = [
  { id: 'cabeca', name: 'Cabeça', parts: ['cabeca', 'olho-esq', 'olho-dir', 'sobrancelhas', 'nariz', 'boca'] },
  { id: 'tronco', name: 'Tronco', parts: ['tronco'] },
  { id: 'braco-esq', name: 'Braço esquerdo', parts: ['braco-esq', 'antebraco-esq', 'mao-esq'] },
  { id: 'braco-dir', name: 'Braço direito', parts: ['braco-dir', 'antebraco-dir', 'mao-dir'] },
  { id: 'perna-esq', name: 'Perna esquerda', parts: ['coxa-esq', 'canela-esq', 'pe-esq'] },
  { id: 'perna-dir', name: 'Perna direita', parts: ['coxa-dir', 'canela-dir', 'pe-dir'] },
  // Só aparecem ao separar uma parte; o guiado não pede (o personagem mais comum não tem).
  { id: 'bichos', name: 'Bichos e asas', parts: ['pescoco', 'rabo', 'asa-esq', 'asa-dir'] },
];

/** A ordem em que o guiado pede as partes: o tronco antes (o ponto de giro das outras acha onde encosta). */
export const GUIDE_ORDER: PartId[] = ['tronco', ...GROUPS.filter((g) => g.id !== 'tronco' && g.id !== 'bichos').flatMap((g) => g.parts)];

/** "o braço esquerdo" */
export function withArticle(p: PartId): string {
  const x = PARTS[p];
  return `${x.art} ${x.name.toLowerCase()}`;
}

/**
 * A pasta "Personagem" do guiado, com uma pasta para cada grupo e uma camada
 * para cada parte. A ordem segue o que fica na frente: rosto sobre a cabeça,
 * braço direito (do personagem: à esquerda na tela) na frente do tronco.
 */
export function guidedTree(newId: () => LayerId, frame = 0): { node: Group; first: LayerId; ids: Map<PartId, LayerId> } {
  const ids = new Map<PartId, LayerId>();
  const layer = (p: PartId): DrawLayer => {
    const id = newId();
    ids.set(p, id);
    return drawLayer(id, PARTS[p].name, { part: p, cels: [{ at: frame, len: 1, id }] });
  };
  const folder = (name: string, parts: PartId[]) => group(newId(), name, parts.map(layer));
  const root = group(newId(), 'Personagem', [
    folder('Cabeça', ['sobrancelhas', 'olho-esq', 'olho-dir', 'nariz', 'boca', 'cabeca']),
    folder('Braço direito', ['mao-dir', 'antebraco-dir', 'braco-dir']),
    layer('tronco'),
    folder('Braço esquerdo', ['mao-esq', 'antebraco-esq', 'braco-esq']),
    folder('Perna direita', ['pe-dir', 'canela-dir', 'coxa-dir']),
    folder('Perna esquerda', ['pe-esq', 'canela-esq', 'coxa-esq']),
  ]);
  return { node: root, first: ids.get(GUIDE_ORDER[0])!, ids };
}

/** As camadas de cada parte na árvore (a primeira que achar de cada uma). */
export function partLayers(tree: Tree): Map<PartId, DrawLayer> {
  const out = new Map<PartId, DrawLayer>();
  walk(tree, (n: Node) => {
    if (n.type === 'layer' && n.part && !out.has(n.part)) out.set(n.part, n);
  });
  return out;
}

export interface Box {
  x: number;
  y: number;
  w: number;
  h: number;
}

export interface Pivot {
  x: number;
  y: number;
}

/**
 * Palpite do ponto de giro, pelo retângulo do desenho da parte. Rosto e tronco
 * giram no centro; o resto, na ponta do eixo maior que encosta na parte de
 * cima (o ombro é a ponta do braço perto do alto do tronco; o cotovelo, a
 * ponta do antebraço que encosta no braço), um pouco para dentro. Sem a parte de cima, usa a posição de costume (cabeça embaixo,
 * braço e perna em cima).
 */
export function autoPivot(part: PartId | undefined, box: Box, parent: Box | null): Pivot {
  const cx = box.x + box.w / 2;
  const cy = box.y + box.h / 2;
  if (!part || PARTS[part].center) return { x: cx, y: cy };
  const tall = box.h >= box.w;
  const inset = Math.min(Math.min(box.w, box.h) / 2, Math.max(box.w, box.h) / 4);
  const ends: [Pivot, Pivot] = tall
    ? [{ x: cx, y: box.y + inset }, { x: cx, y: box.y + box.h - inset }]
    : [{ x: box.x + inset, y: cy }, { x: box.x + box.w - inset, y: cy }];
  if (parent) {
    let score: (p: Pivot) => number;
    if (PARTS[part].parent === 'tronco') {
      // Presas no tronco: a cabeça no meio de cima, os braços no alto do lado, as pernas embaixo.
      const g = PARTS[part].group;
      const ax = g === 'cabeca' ? parent.x + parent.w / 2 : Math.min(parent.x + parent.w, Math.max(parent.x, cx));
      // Pescoço, rabo e asas: a ponta mais perto do tronco, na altura em que estiverem.
      const ay = g === 'cabeca' ? parent.y : g === 'bichos' ? Math.min(parent.y + parent.h, Math.max(parent.y, cy)) : g.startsWith('braco') ? parent.y + parent.h * 0.15 : parent.y + parent.h;
      score = (p) => (p.x - ax) ** 2 + (p.y - ay) ** 2;
    } else {
      // Presas noutra parte do membro: a ponta que encosta nela (a de dentro do retângulo dela ganha).
      const px = parent.x + parent.w / 2;
      const py = parent.y + parent.h / 2;
      score = (p) => {
        const dx = Math.max(parent.x - p.x, 0, p.x - parent.x - parent.w);
        const dy = Math.max(parent.y - p.y, 0, p.y - parent.y - parent.h);
        return (dx * dx + dy * dy) * 1e3 + (p.x - px) ** 2 + (p.y - py) ** 2;
      };
    }
    return score(ends[0]) <= score(ends[1]) ? ends[0] : ends[1];
  }
  // Sem a parte de cima: a cabeça gira embaixo; o resto, em cima.
  if (part === 'cabeca') return { x: cx, y: box.y + box.h - inset };
  return tall ? ends[0] : { x: cx, y: box.y + inset };
}

/** Gira `deg` graus em volta de (cx, cy): matriz do canvas [a, b, c, d, e, f]. */
export function rotation(rad: number, cx: number, cy: number): number[] {
  const c = Math.cos(rad);
  const s = Math.sin(rad);
  return [c, s, -s, c, cx - c * cx + s * cy, cy - s * cx - c * cy];
}

export function translation(dx: number, dy: number): number[] {
  return [1, 0, 0, 1, Math.round(dx), Math.round(dy)];
}

export function applyMatrix(m: number[], p: Pivot): Pivot {
  return { x: m[0] * p.x + m[2] * p.y + m[4], y: m[1] * p.x + m[3] * p.y + m[5] };
}
