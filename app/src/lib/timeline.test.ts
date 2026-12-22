import { describe, expect, it } from 'vitest';
import { celAt, drawLayer, duplicate, find, sanitizeTree, type DrawLayer, type Tree } from './layers';
import { addCel, cells, celHere, colorHere, deleteCel, duplicateCel, frameCount, neighbors, ownCel, placeTween, seconds, setHold, tweenEnds } from './timeline';

const L = (t: Tree, id = 1) => find(t, id)!.node as DrawLayer;
const at = (t: Tree, id = 1) => L(t, id).cels.map((c) => `${c.id}@${c.at}+${c.len}`).join(' ');

describe('linha do tempo', () => {
  const base: Tree = [drawLayer(1, 'Bola'), drawLayer(2, 'Fundo')];

  it('camada nova tem um desenho no quadro 1', () => {
    expect(at(base)).toBe('1@0+1');
    expect(frameCount(base)).toBe(1);
  });

  it('quadro novo entra depois do atual e empurra os seguintes', () => {
    let t = addCel(base, 1, 0, 10)!.tree;
    t = addCel(t, 1, 1, 11)!.tree;
    expect(at(t)).toBe('1@0+1 10@1+1 11@2+1');
    const e = addCel(t, 1, 0, 12)!;
    expect(e.frame).toBe(1);
    expect(at(e.tree)).toBe('1@0+1 12@1+1 10@2+1 11@3+1');
    expect(frameCount(e.tree)).toBe(4);
    expect(at(e.tree, 2)).toBe('2@0+1');
  });

  it('segurar estica o desenho e empurra; encurtar puxa de volta', () => {
    let t = addCel(base, 1, 0, 10)!.tree;
    t = setHold(t, 1, 0, 3)!.tree;
    expect(at(t)).toBe('1@0+3 10@3+1');
    expect(cells(L(t), 5)).toEqual(['key', 'hold', 'hold', 'key', 'empty']);
    expect(celAt(L(t), 2)!.id).toBe(1);
    const e = setHold(t, 1, 2, 2)!;
    expect(at(e.tree)).toBe('1@0+2 10@2+1');
    expect(e.frame).toBe(1);
    expect(setHold(e.tree, 1, 0, 2)).toBeNull();
  });

  it('apagar tira o desenho inteiro e puxa os seguintes', () => {
    let t = addCel(base, 1, 0, 10)!.tree;
    t = addCel(t, 1, 1, 11)!.tree;
    t = setHold(t, 1, 1, 2)!.tree;
    const e = deleteCel(t, 1, 2)!;
    expect(at(e.tree)).toBe('1@0+1 11@1+1');
    expect(e.frame).toBe(1);
  });

  it('apagar um quadro vazio fecha o buraco', () => {
    const t = celHere(base, 1, 3, 10)!;
    expect(at(t)).toBe('1@0+1 10@3+1');
    expect(cells(L(t), 4)).toEqual(['key', 'empty', 'empty', 'key']);
    expect(at(deleteCel(t, 1, 1)!.tree)).toBe('1@0+1 10@2+1');
    expect(deleteCel(t, 1, 5)).toBeNull();
  });

  it('duplicar copia o desenho (e a cor) com ids novos', () => {
    let t: Tree = [drawLayer(1, 'Bola', { color: { id: 2, visible: true } })];
    expect(L(t).cels[0].color).toBe(2);
    t = setHold(t, 1, 0, 2)!.tree;
    let n = 20;
    const e = duplicateCel(t, 1, 1, () => n++)!;
    expect(at(e.tree)).toBe('1@0+2 20@2+2');
    expect(L(e.tree).cels[1].color).toBe(21);
    expect(e.copies).toEqual([[1, 20], [2, 21]]);
    expect(e.frame).toBe(2);
  });

  it('cor nasce por desenho', () => {
    const t = addCel([drawLayer(1, 'Bola', { color: { id: 2, visible: true } })], 1, 0, 10)!.tree;
    expect(L(t).cels[1].color).toBeUndefined();
    const c = colorHere(t, 1, 1, 30)!;
    expect(L(c).cels[1].color).toBe(30);
    expect(colorHere(c, 1, 1, 31)).toBeNull();
  });

  it('onion skin pula o que é o mesmo desenho segurado', () => {
    let t = addCel(base, 1, 0, 10)!.tree;
    t = addCel(t, 1, 1, 11)!.tree;
    t = addCel(t, 1, 2, 12)!.tree;
    t = setHold(t, 1, 1, 3)!.tree; // 1@0 10@1+3 11@4 12@5
    const r = neighbors(L(t), 2, 2, 3);
    expect(r.prev.map((c) => c.id)).toEqual([1]);
    expect(r.next.map((c) => c.id)).toEqual([11, 12]);
  });

  it('tempo em segundos', () => {
    expect(seconds(6, 12)).toBe('0,5 s');
    expect(seconds(24, 24)).toBe('1 s');
  });
});

describe('tamanho do arquivo exportado', () => {
  it('par, e o GIF no máximo com 960 px', async () => {
    const { outSize, gifSize } = await import('./exporter');
    expect(outSize(1920, 1080, 1)).toMatchObject({ w: 1920, h: 1080 });
    expect(outSize(1080, 1920, 0.5)).toMatchObject({ w: 540, h: 960 });
    expect(outSize(1001, 999, 1)).toMatchObject({ w: 1002, h: 1000 });
    expect(gifSize(1920, 1080, 1)).toMatchObject({ w: 960, h: 540 });
    expect(gifSize(1920, 1080, 0.5)).toMatchObject({ w: 480, h: 270 });
    expect(gifSize(720, 720, 1)).toMatchObject({ w: 720, h: 720 });
  });
  it('nome do arquivo sem acento nem espaço', async () => {
    const { fileName } = await import('./exporter');
    expect(fileName('Bolinha que cai!', 'mp4')).toBe('Bolinha-que-cai.mp4');
    expect(fileName('Ação', 'gif')).toBe('Acao.gif');
    expect(fileName('???', 'gif')).toBe('animacao.gif');
  });
});

describe('intermediários na linha do tempo', () => {
  const base: Tree = [drawLayer(1, 'Bola', { cels: [{ at: 0, len: 1, id: 1 }, { at: 1, len: 1, id: 2 }, { at: 2, len: 2, id: 3 }] }), drawLayer(9, 'Fundo')];
  const ids = (from = 20) => () => from++;

  it('sem espaço, o segundo desenho e os seguintes andam', () => {
    const e = placeTween(base, 1, 1, 2, 4, ids())!;
    expect(at(e.tree)).toBe('1@0+1 20@1+1 21@2+1 22@3+1 23@4+1 2@5+1 3@6+2');
    expect(e.made.map((c) => c.id)).toEqual([20, 21, 22, 23]);
    expect(at(e.tree, 9)).toBe('9@0+1');
    expect(cells(L(e.tree), 8).slice(0, 7)).toEqual(['key', 'gen', 'gen', 'gen', 'gen', 'key', 'key']);
  });

  it('com espaço, o segundo desenho fica onde está', () => {
    const held = setHold(base, 1, 0, 6)!.tree;
    expect(at(held)).toBe('1@0+6 2@6+1 3@7+2');
    expect(at(placeTween(held, 1, 1, 2, 5, ids())!.tree)).toBe('1@0+1 20@1+1 21@2+1 22@3+1 23@4+1 24@5+1 2@6+1 3@7+2');
    expect(at(placeTween(held, 1, 1, 2, 2, ids())!.tree)).toBe('1@0+2 20@2+2 21@4+2 2@6+1 3@7+2');
    expect(at(placeTween(held, 1, 1, 2, 7, ids())!.tree)).toBe('1@0+1 20@1+1 21@2+1 22@3+1 23@4+1 24@5+1 25@6+1 26@7+1 2@8+1 3@9+2');
  });

  it('refazer troca os gerados; os desenhos da pessoa ficam', () => {
    const one = placeTween(base, 1, 1, 2, 4, ids())!.tree;
    expect(at(placeTween(one, 1, 1, 2, 2, ids(40))!.tree)).toBe('1@0+2 40@2+1 41@3+2 2@5+1 3@6+2');
    // De qualquer quadro do meio, as pontas são os desenhos dela.
    expect(tweenEnds(L(one), 3)).toMatchObject({ a: { id: 1 }, b: { id: 2 } });
    expect(tweenEnds(L(one), 5)).toMatchObject({ a: { id: 2 }, b: { id: 3 } });
    expect(tweenEnds(L(one), 40)).toMatchObject({ a: { id: 2 }, b: { id: 3 } });
    expect(tweenEnds(L(base, 9), 0)).toBeNull();
  });

  it('mexer num gerado vira desenho; o salvo volta igual', () => {
    const e = placeTween(base, 1, 1, 2, 2, ids(), { to: 2, n: 2, ease: 'suave', links: [['l0', 'l1'], ['l2', null]] })!.tree;
    const own = ownCel(e, 20);
    expect(L(own).cels.map((c) => !!c.gen)).toEqual([false, false, true, false, false]);
    expect(ownCel(own, 1)).toBe(own);
    const back = sanitizeTree(JSON.parse(JSON.stringify(own)))!;
    expect(L(back).cels[2].gen).toBe(true);
    expect(L(back).cels[0].tween).toEqual({ to: 2, n: 2, ease: 'suave', links: [['l0', 'l1'], ['l2', null]] });
    const bad = JSON.parse(JSON.stringify(own));
    bad[0].cels[0].tween = { to: 2, n: 900, ease: 'x', links: [[1, 2], 'a'] };
    expect(L(sanitizeTree(bad)!).cels[0].tween).toEqual({ to: 2, n: 24, ease: 'igual', links: [] });
    // Camada duplicada: os ajustes apontam para a cópia.
    const d = duplicate(e, 1, 50)!;
    const c = L(d.tree, d.id).cels;
    expect(c[0].tween!.to).toBe(c[3].id);
  });
});
