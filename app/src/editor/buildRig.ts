// "Reconhecer o esqueleto": junta as manchas das partes, acha as juntas e
// decide que camadas soltas andam com o personagem.
import type { Engine, Scene } from '../lib/engine';
import { boundPart, celAt, update, walk, type DrawLayer, type LayerId, type Tree } from '../lib/layers';
import type { Box, PartId } from '../lib/parts';
import type { Facing, RigKind, View } from '../lib/rig';
import { addMask, emptyMask, fillInside, fitRig, maskBox, type Fit, type Mask } from '../lib/rigfit';
import { looseInside, trunkCandidate } from '../lib/rigtree';
import { MASK_STEP, celMask } from './poser';

export interface BuiltRig extends Fit {
  /** A árvore com as camadas soltas já presas nas partes. */
  tree: Tree;
}

export function buildRig(
  engine: Engine,
  scene: Scene,
  tree: Tree,
  kind: RigKind,
  frame: number,
  pivotOf: (n: DrawLayer, f: number) => { x: number; y: number; auto: boolean } | null,
  /** O que a pessoa já disse sobre a vista. */
  said: { view?: View; face?: Facing } = {},
): BuiltRig | null {
  const W = scene.width();
  const H = scene.height();
  // O quadro de agora, se ele tem desenho; senão o primeiro que tiver.
  let f = -1;
  walk(tree, (n) => {
    if (n.type !== 'layer' || !n.cels.length) return;
    if (celAt(n, frame)) f = frame;
    else if (f !== frame) f = f < 0 ? n.cels[0].at : Math.min(f, n.cels[0].at);
  });
  const masks = new Map<LayerId, Mask | null>();
  const maskOf = (n: DrawLayer) => {
    let m = masks.get(n.id);
    if (m === undefined) {
      const c = celAt(n, f) ?? n.cels[0];
      const raw = c && celMask(engine, scene, c);
      masks.set(n.id, (m = raw ? fillInside(raw) : null));
    }
    return m;
  };
  const bounds = (n: DrawLayer): Box | null => {
    const m = maskOf(n);
    return m && maskBox(m);
  };

  const parts = new Map<PartId, Mask>();
  const pivots = new Map<PartId, { x: number; y: number; sure: boolean }>();
  const join = (p: PartId, m: Mask) => {
    const all = parts.get(p) ?? emptyMask(W, H, MASK_STEP);
    addMask(all, m);
    parts.set(p, all);
  };
  walk(tree, (n) => {
    const p = n.type === 'layer' ? boundPart(n) : undefined;
    if (n.type !== 'layer' || !p) return;
    const m = maskOf(n);
    if (!m) return;
    join(p, m);
    const pv = n.part === p && p !== 'tronco' ? pivotOf(n, f) : null;
    if (pv) pivots.set(p, { x: pv.x, y: pv.y, sure: !pv.auto });
  });
  let out = tree;
  if (!parts.has('tronco')) {
    const all = emptyMask(W, H, MASK_STEP);
    parts.forEach((m) => addMask(all, m));
    const body = trunkCandidate(tree, f, bounds, W, H, maskBox(all));
    const m = body && maskOf(body);
    if (body && m) {
      out = update(out, body.id, { bind: 'tronco' });
      join('tronco', m);
    }
  }
  if (!parts.size) return null;
  const marks: { eyes: Box[]; other: Box[] } = { eyes: [], other: [] };
  walk(tree, (n) => {
    if (n.type !== 'layer' || !n.part || !/^(olho-|nariz|boca)/.test(n.part)) return;
    const b = bounds(n);
    if (b) (n.part.startsWith('olho') ? marks.eyes : marks.other).push(b);
  });
  const boxes = new Map([...parts].flatMap(([p, m]): [PartId, Box][] => {
    const b = maskBox(m);
    return b ? [[p, b]] : [];
  }));
  for (const [id, part] of looseInside(out, f, bounds, boxes)) out = update(out, id, { bind: part });
  return { ...fitRig({ kind, parts, pivots, W, H, marks, ...said }), tree: out };
}
