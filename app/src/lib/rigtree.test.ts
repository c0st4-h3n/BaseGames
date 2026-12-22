import { describe, expect, it } from 'vitest';
import { celShown, drawLayer, duplicate, findRig, group, rigLayer, sanitizeTree, stageOf, targetOf, visibleBottomUp, type DrawLayer, type Tree } from './layers';
import type { Box } from './parts';
import { REST_POSE, TEMPLATE } from './rig';
import { bindings, looseInside, trunkCandidate } from './rigtree';
import { cells, frameCount, rigCells } from './timeline';

const B = (x: number, y: number, w: number, h: number): Box => ({ x, y, w, h });
const rig = (poses: number[] = []) => rigLayer(9, 'bipede', TEMPLATE.bipede, ['joelho-esq'], poses.map((at) => ({ at, pose: REST_POSE })));

describe('camadas e esqueleto', () => {
  const braco = drawLayer(1, 'Braço', { part: 'braco-esq' });
  const corpo = drawLayer(2, 'Corpo', { bind: 'tronco' });
  const olhos = drawLayer(3, 'Olhos');
  const fundo = drawLayer(4, 'Fundo');
  const tree: Tree = [rig(), olhos, braco, corpo, fundo];
  const boxes: Record<number, Box> = { 1: B(500, 300, 100, 300), 2: B(300, 100, 220, 700), 3: B(350, 140, 60, 30), 4: B(0, 0, 1920, 1080) };
  const bounds = (n: DrawLayer) => boxes[n.id] ?? null;

  it('cada camada presa ganha os ossos dela; as soltas, nada', () => {
    const m = bindings(tree, rig(), () => true);
    expect(m.get(1)).toEqual(['braco-esq', 'antebraco-esq', 'mao-esq']);
    expect(m.get(2)).toContain('cabeca');
    expect(m.get(2)).not.toContain('braco-esq');
    expect(m.has(3)).toBe(false);
  });
  it('o tronco é o maior desenho sem parte, nunca o fundo', () => {
    const solto = drawLayer(2, 'Corpo');
    expect(trunkCandidate([olhos, solto, fundo], 0, bounds, 1920, 1080, null)?.id).toBe(2);
    expect(trunkCandidate([fundo], 0, bounds, 1920, 1080, null)).toBeNull();
  });
  it('os olhos andam com a parte em que estão dentro; o fundo fica', () => {
    const m = looseInside(tree, 0, bounds, new Map([['tronco', boxes[2]], ['braco-esq', boxes[1]]]));
    expect([...m]).toEqual([[3, 'tronco']]);
  });
});

describe('poses seguram o desenho', () => {
  const corpo = drawLayer(1, 'Corpo', { part: 'tronco' });
  const fundo = drawLayer(2, 'Fundo');
  const solta = drawLayer(3, 'Bola', { cels: [{ at: 0, len: 1, id: 3 }, { at: 2, len: 1, id: 7 }] });
  it('presas e fundo ficam na tela até a última pose; animação solta segue os quadros dela', () => {
    const r = rig([0, 6]);
    const tree: Tree = [r, corpo, solta, fundo];
    expect(frameCount(tree)).toBe(7);
    expect(celShown(corpo, 5, stageOf(tree))?.id).toBe(1);
    expect(celShown(corpo, 5, stageOf([rig()]))).toBeNull();
    expect(celShown(fundo, 5, stageOf(tree))?.id).toBe(2);
    expect(celShown(solta, 5, stageOf(tree))).toBeNull();
    expect(visibleBottomUp(tree, 5)).toEqual([2, 1]);
    expect(targetOf(tree, 1, false, 5)?.cel?.id).toBe(1);
    expect(targetOf(tree, 9, false, 0)).toBeNull();
    expect(cells(corpo, 9, stageOf(tree), 7).join()).toBe('key,hold,hold,hold,hold,hold,hold,empty,empty');
    expect(rigCells(r, 9, 7).join()).toBe('key,gen,gen,gen,gen,gen,key,empty,empty');
  });
});

describe('abrir e copiar', () => {
  it('guarda o esqueleto, só um, e abre o resto se ele estiver estragado', () => {
    const ok = sanitizeTree(JSON.parse(JSON.stringify([rig([0, 6]), drawLayer(1, 'Corpo', { bind: 'solto' })])))!;
    expect(findRig(ok)).toEqual(rig([0, 6]));
    expect((ok[1] as DrawLayer).bind).toBe('solto');
    const two = sanitizeTree([rig(), { ...rig(), id: 10 }, drawLayer(1, 'Corpo')])!;
    expect(two.map((n) => n.id)).toEqual([9, 1]);
    const bad = sanitizeTree([{ ...rig(), rest: {} }, drawLayer(1, 'Corpo')])!;
    expect(bad.map((n) => n.id)).toEqual([1]);
  });
  it('não duplica o esqueleto, nem dentro de uma pasta', () => {
    const tree: Tree = [group(5, 'Personagem', [rig(), drawLayer(1, 'Corpo')])];
    expect(duplicate(tree, 9, 20)).toBeNull();
    let n = 0;
    const d = duplicate(tree, 5, 20)!;
    const count = (t: Tree) => t.forEach((x) => (x.type === 'rig' ? n++ : x.type === 'group' && count(x.children)));
    count(d.tree);
    expect(n).toBe(1);
  });
});
