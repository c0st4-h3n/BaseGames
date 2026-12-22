// O esqueleto e as camadas: quais ossos mexem cada camada, e que camada faz as
// vezes do tronco quando ninguém separou ele.
import { boundPart, celAt, walk, type DrawLayer, type LayerId, type RigLayer, type Tree } from './layers';
import type { Box, PartId } from './parts';
import { coverage, type BoneId } from './rig';

/** Camadas presas e os ossos de cada uma. `drawn`: a camada tem algum desenho? */
export function bindings(tree: Tree, rig: RigLayer, drawn: (n: DrawLayer) => boolean): Map<LayerId, BoneId[]> {
  const list: { id: LayerId; part: PartId }[] = [];
  const present = new Set<PartId>();
  walk(tree, (n) => {
    if (n.type !== 'layer') return;
    const part = boundPart(n);
    if (!part || !drawn(n)) return;
    list.push({ id: n.id, part });
    present.add(part);
  });
  const cover = coverage(rig.kind, present);
  return new Map(list.map((l) => [l.id, cover.get(l.part) ?? []]));
}

/** Escolhe a camada que faz de tronco: a maior sem parte, que não seja um fundo do tamanho da folha. */
export function trunkCandidate(tree: Tree, f: number, bounds: (n: DrawLayer) => Box | null, W: number, H: number, parts: Box | null): DrawLayer | null {
  let best: { n: DrawLayer; score: number } | null = null;
  walk(tree, (n) => {
    if (n.type !== 'layer' || n.part || n.bind || !n.visible || !celAt(n, f)) return;
    const b = bounds(n);
    if (!b || (b.w > W * 0.9 && b.h > H * 0.75)) return;
    // Perto das partes já separadas vale mais que ser grande.
    const touch = !parts || (b.x < parts.x + parts.w + 40 && parts.x < b.x + b.w + 40 && b.y < parts.y + parts.h + 40 && parts.y < b.y + b.h + 40);
    const score = b.w * b.h * (touch ? 1 : 0.1);
    if (!best || score > best.score) best = { n, score };
  });
  return (best as { n: DrawLayer } | null)?.n ?? null;
}

/**
 * Camadas soltas desenhadas por cima do personagem (os olhos, uma roupa): andam
 * com a menor parte que tem quase toda ela dentro (na cabeça basta um
 * pedaço: chapéu e cabelo sobram para fora). O resto (o fundo) fica parado.
 */
export function looseInside(tree: Tree, f: number, bounds: (n: DrawLayer) => Box | null, parts: Map<PartId, Box>): Map<LayerId, PartId> {
  const out = new Map<LayerId, PartId>();
  walk(tree, (n) => {
    if (n.type !== 'layer' || n.part || n.bind || !celAt(n, f)) return;
    const b = bounds(n);
    if (!b) return;
    let best = Infinity;
    for (const [p, q] of parts) {
      const w = Math.min(b.x + b.w, q.x + q.w) - Math.max(b.x, q.x);
      const h = Math.min(b.y + b.h, q.y + q.h) - Math.max(b.y, q.y);
      if (w <= 0 || h <= 0 || w * h < b.w * b.h * (p === 'cabeca' ? 0.3 : 0.8) || q.w * q.h >= best) continue;
      best = q.w * q.h;
      out.set(n.id, p);
    }
  });
  return out;
}
