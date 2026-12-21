import { describe, expect, it } from 'vitest';
import {
  allIds,
  defaultTree,
  drawLayer,
  duplicate,
  find,
  group,
  insertNear,
  move,
  nextId,
  refLayer,
  remove,
  sanitizeTree,
  shift,
  shown,
  targetOf,
  update,
  visibleBottomUp,
  type Tree,
} from './layers';

const sample = (): Tree => [
  refLayer(9),
  group(2, 'Personagem', [drawLayer(3, 'Cabeça', { color: { id: 4, visible: true } }), drawLayer(5, 'Tronco')]),
  drawLayer(1, 'Fundo'),
];

const ids = (t: Tree) => t.map((n) => n.id);

describe('camadas', () => {
  it('ids novos não repetem, contando as camadas de cor', () => {
    expect(allIds(sample()).sort((a, b) => a - b)).toEqual([1, 2, 3, 4, 5, 9]);
    expect(nextId(sample())).toBe(10);
    expect(nextId(defaultTree())).toBe(2);
  });

  it('camada nova entra acima da selecionada, ou no topo da pasta', () => {
    let t = insertNear(sample(), 5, drawLayer(10, 'Braço'));
    expect((find(t, 2)!.node as { children: Tree }).children.map((n) => n.id)).toEqual([3, 10, 5]);
    t = insertNear(t, 2, drawLayer(11, 'Olho'));
    expect((find(t, 2)!.node as { children: Tree }).children.map((n) => n.id)).toEqual([11, 3, 10, 5]);
    t = insertNear(t, null, drawLayer(12, 'Nova'));
    expect(ids(t)[0]).toBe(12);
  });

  it('arrastar para dentro e para fora de pastas', () => {
    let t = move(sample(), 1, 2, 0);
    expect(ids(t)).toEqual([9, 2]);
    expect((find(t, 2)!.node as { children: Tree }).children.map((n) => n.id)).toEqual([1, 3, 5]);
    t = move(t, 3, null, 0);
    expect(ids(t)).toEqual([3, 9, 2]);
    // Na mesma lista, o índice é o de antes de tirar.
    t = move(t, 3, null, 3);
    expect(ids(t)).toEqual([9, 2, 3]);
  });

  it('pasta não entra nela mesma', () => {
    const t = [group(2, 'A', [group(3, 'B')])];
    expect(move(t, 2, 3, 0)).toBe(t);
    expect(move(t, 2, 2, 0)).toBe(t);
  });

  it('subir e descer', () => {
    let t = shift(sample(), 1, -1);
    expect(ids(t)).toEqual([9, 1, 2]);
    t = shift(t, 9, -1);
    expect(ids(t)).toEqual([9, 1, 2]);
    t = shift(t, 9, 1);
    expect(ids(t)).toEqual([1, 9, 2]);
  });

  it('duplicar pasta copia tudo, com ids novos', () => {
    const d = duplicate(sample(), 2)!;
    expect(ids(d.tree)).toEqual([9, d.id, 2, 1]);
    expect(d.copies).toEqual([
      [3, 11],
      [4, 12],
      [5, 13],
    ]);
    expect(find(d.tree, d.id)!.node.name).toBe('Personagem (cópia)');
    expect(new Set(allIds(d.tree)).size).toBe(allIds(d.tree).length);
  });

  it('visíveis de baixo para cima, com a cor embaixo da linha', () => {
    expect(visibleBottomUp(sample())).toEqual([1, 5, 4, 3]);
    const t = update(sample(), 2, { visible: false });
    expect(visibleBottomUp(t)).toEqual([1]);
    expect(shown(t, 3)).toBe(false);
  });

  it('balde numa camada com cor pinta a cor e olha a linha', () => {
    const t = sample();
    expect(targetOf(t, 3, true)).toMatchObject({ layer: 4, line: 3, isColor: true });
    expect(targetOf(t, 3, false)).toMatchObject({ layer: 3, line: 3, isColor: false });
    expect(targetOf(t, 4, false)).toMatchObject({ layer: 4, line: 3, isColor: true, name: 'Cor de Cabeça' });
    expect(targetOf(t, 2, false)).toBeNull();
    expect(targetOf(t, 9, false)).toBeNull();
    expect(targetOf(update(t, 3, { locked: true }), 4, true)!.locked).toBe(true);
  });

  it('apagar tira a camada de onde estiver', () => {
    expect(find(remove(sample(), 5), 5)).toBeNull();
  });

  it('só aceita árvore bem formada', () => {
    expect(sanitizeTree(sample())).toEqual(sample());
    expect(sanitizeTree([{ type: 'layer', id: 1 }, { type: 'layer', id: 1 }])).toBeNull();
    expect(sanitizeTree([{ type: 'x', id: 1 }])).toBeNull();
    expect(sanitizeTree('nada')).toBeNull();
    const fixed = sanitizeTree([{ type: 'ref', id: 2, opacity: 5 }])!;
    expect(fixed[0]).toMatchObject({ opacity: 0.6, name: 'Personagem original' });
  });

  it('desenhos na linha do tempo: lidos, validados e copiados ao duplicar', () => {
    const t = sanitizeTree([{ type: 'layer', id: 1, name: 'Bola', color: { id: 2 }, cels: [{ at: 0, len: 2, id: 1, color: 2 }, { at: 3, len: 1, id: 5 }] }])!;
    expect((t[0] as { cels: unknown[] }).cels).toEqual([{ at: 0, len: 2, id: 1, color: 2 }, { at: 3, len: 1, id: 5 }]);
    expect(sanitizeTree([{ type: 'layer', id: 1, cels: [{ at: 0, len: 2, id: 1 }, { at: 1, len: 1, id: 5 }] }])).toBeNull();
    expect(sanitizeTree([{ type: 'layer', id: 1, cels: [{ at: 0, len: 1, id: 1 }, { at: 1, len: 1, id: 1 }] }])).toBeNull();
    expect(sanitizeTree([{ type: 'layer', id: 1 }])![0]).toMatchObject({ cels: [{ at: 0, len: 1, id: 1 }] });
    expect(allIds(t).sort()).toEqual([1, 2, 5]);
    const d = duplicate(t, 1, 10)!;
    const copy = d.tree[0] as { id: number; color: { id: number }; cels: { id: number; color?: number }[] };
    expect(copy.id).toBe(10);
    expect(copy.cels.map((c) => [c.id, c.color])).toEqual([[10, 11], [12, undefined]]);
    expect(copy.color.id).toBe(11);
    expect(d.copies).toEqual([[1, 10], [2, 11], [5, 12]]);
    expect(targetOf(t, 1, true, 3)).toMatchObject({ layer: null, line: 5, isColor: true });
    expect(targetOf(t, 1, false, 2)).toMatchObject({ layer: null, cel: null });
  });
});
