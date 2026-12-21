import { describe, expect, it } from 'vitest';
import { celAt, drawLayer, find, type DrawLayer, type Tree } from './layers';
import { addCel, cells, celHere, colorHere, deleteCel, duplicateCel, frameCount, neighbors, seconds, setHold } from './timeline';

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
