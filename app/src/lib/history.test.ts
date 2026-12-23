import { describe, expect, it } from 'vitest';
import { History, type SceneLike } from './history';
import { drawLayer, duplicate, insertNear, remove, type Tree } from './layers';
import type { Op } from './ops';

/** Motor de mentira: cada camada é a lista dos "vermelhos" das operações aplicadas. */
class FakeScene implements SceneLike {
  layers = new Map<number, number[]>();
  recs = new Map<number, { layer: number; before: number[] }>();
  n = 1;
  applied = 0;
  budget = Infinity;
  add_layer(id: number) {
    if (this.layers.has(id)) return false;
    this.layers.set(id, []);
    return true;
  }
  has_layer(id: number) {
    return this.layers.has(id);
  }
  copy_layer(src: number, dst: number) {
    this.layers.set(dst, [...(this.layers.get(src) ?? [])]);
    return true;
  }
  clear_layer(id: number) {
    this.layers.set(id, []);
    for (const [k, r] of this.recs) if (r.layer === id) this.recs.delete(k);
  }
  private rec(layer: number, v: number) {
    const before = [...this.layers.get(layer)!];
    this.layers.get(layer)!.push(v);
    this.applied++;
    const id = this.n++;
    this.recs.set(id, { layer, before });
    if (this.recs.size > this.budget) this.recs.delete([...this.recs.keys()][0]);
    return id;
  }
  draw_stroke(layer: number, r: number) {
    return this.rec(layer, r);
  }
  apply_runs(layer: number, r: number) {
    return this.rec(layer, r + 1000);
  }
  transform_layer(layer: number) {
    return this.rec(layer, 2000);
  }
  cut_runs(layer: number) {
    return this.rec(layer, 3000);
  }
  put_pixels(layer: number, x: number) {
    return this.rec(layer, 4000 + x);
  }
  undo(id: number) {
    const r = this.recs.get(id);
    if (!r) return false;
    this.layers.set(r.layer, r.before);
    this.recs.delete(id);
    return true;
  }
  drop_record(id: number) {
    this.recs.delete(id);
  }
  /** Pinta "ao vivo" e devolve o número, como o traço com a caneta. */
  live(layer: number, v: number) {
    return this.rec(layer, v);
  }
}

const op = (v: number, seq = v): Op => ({ kind: 'stroke', seq, brush: 'caneta', color: `#${v.toString(16).padStart(2, '0')}0000`, erase: false, params: [1], points: new Float32Array(3) });
const tree2: Tree = [drawLayer(1, 'A'), drawLayer(2, 'B')];

function setup() {
  const s = new FakeScene();
  const h = new History(s, tree2);
  h.load(tree2, new Map());
  const paint = (layer: number, v: number) => {
    h.ensure(layer);
    h.commit(layer, op(v, h.nextSeq()), s.live(layer, v));
  };
  return { s, h, paint };
}

describe('histórico entre camadas', () => {
  it('desfaz na ordem em que foi feito, em qualquer camada', () => {
    const { s, h, paint } = setup();
    paint(1, 10);
    paint(2, 20);
    paint(1, 11);
    h.undo();
    expect(s.layers.get(1)).toEqual([10]);
    h.undo();
    expect(s.layers.get(2)).toEqual([]);
    h.redo();
    h.redo();
    expect(s.layers.get(1)).toEqual([10, 11]);
    expect(s.layers.get(2)).toEqual([20]);
  });

  it('focus: o desfazer vale só para o desenho; replace refaz uma camada fora dele', () => {
    const { s, h, paint } = setup();
    paint(1, 10);
    paint(2, 20);
    h.takeChanges();
    h.replace(2, [op(30, h.nextSeq()), op(31, h.nextSeq())]);
    expect(s.layers.get(2)).toEqual([30, 31]);
    expect(h.takeChanges().layers).toMatchObject([{ layer: 2, from: 0 }]);
    h.focus([1]);
    paint(1, 11);
    expect(h.undo() && h.undo()).toBe(true);
    expect(s.layers.get(1)).toEqual([]);
    expect(h.canUndo).toBe(false);
    expect(s.layers.get(2)).toEqual([30, 31]);
  });

  it('sem cópia no motor, refaz a camada a partir das operações', () => {
    const { s, h, paint } = setup();
    s.budget = 1;
    paint(1, 10);
    paint(1, 11);
    paint(1, 12);
    s.applied = 0;
    h.undo();
    h.undo();
    expect(s.layers.get(1)).toEqual([10]);
  });

  it('criar, apagar e duplicar camada entram no desfazer', () => {
    const { s, h, paint } = setup();
    paint(1, 10);
    const id = h.newId();
    h.setTree(insertNear(h.tree, 1, drawLayer(id, 'Nova')));
    expect(s.layers.has(id), 'camada vazia não ocupa o motor').toBe(false);
    paint(id, 30);
    h.setTree(remove(h.tree, id));
    expect(h.tree.map((n) => n.id)).toEqual([1, 2]);
    h.undo();
    expect(h.tree.map((n) => n.id)).toEqual([id, 1, 2]);
    expect(s.layers.get(id), 'os pixels voltam junto').toEqual([30]);
    const d = duplicate(h.tree, 1, h.newId())!;
    h.reserve(d.next);
    h.setTree(d.tree, d.copies);
    expect(s.layers.get(d.copies[0][1])).toEqual([10]);
    expect(h.opsOf(d.copies[0][1]).length).toBe(1);
    expect(h.newId()).toBeGreaterThan(d.copies[0][1]);
  });

  it('duplicar desenho vazio não cria camada no motor', () => {
    const { s, h, paint } = setup();
    paint(1, 10);
    const d = duplicate(h.tree, 2, h.newId())!;
    h.reserve(d.next);
    h.setTree(d.tree, d.copies);
    expect(s.layers.size).toBe(1);
    expect(h.opsOf(d.copies[0][1])).toEqual([]);
  });

  it('desenho novo no quadro vazio sai junto com o traço no desfazer', () => {
    const { s, h, paint } = setup();
    const before = h.tree;
    const after: Tree = [{ ...drawLayer(1, 'A'), cels: [{ at: 0, len: 1, id: 1 }, { at: 1, len: 1, id: 9 }] }, drawLayer(2, 'B')];
    h.prepare(after);
    paint(9, 40);
    expect(h.tree).toBe(after);
    h.undo();
    expect(h.tree, 'um desfazer tira o traço e o desenho').toBe(before);
    expect(s.layers.get(9)).toEqual([]);
    h.redo();
    expect(h.tree).toBe(after);
    expect(s.layers.get(9)).toEqual([40]);
    // Preparou e não desenhou: vira um passo próprio.
    h.prepare(before);
    h.setTree([...h.tree]);
    h.undo();
    h.undo();
    expect(h.tree).toBe(after);
  });

  it('id de camada apagada não volta a ser usado', () => {
    const { h } = setup();
    const a = h.newId();
    h.setTree([drawLayer(a, 'X'), ...h.tree]);
    h.undo();
    expect(h.newId()).not.toBe(a);
  });

  it('o que gravar: só o que mudou', () => {
    const { h, paint } = setup();
    paint(1, 10);
    paint(2, 20);
    let ch = h.takeChanges();
    expect(ch.layers.map((c) => [c.layer, c.from])).toEqual([
      [1, 0],
      [2, 0],
    ]);
    expect(ch.tree).toBeNull();
    h.undo();
    ch = h.takeChanges();
    expect(ch.layers).toEqual([{ layer: 2, ops: [], from: 0 }]);
    h.setTree([...h.tree]);
    expect(h.takeChanges().tree).not.toBeNull();
  });

  it('reabrir: refaz tudo e o desfazer continua na ordem', () => {
    const s = new FakeScene();
    const h = new History(s, tree2);
    h.load(tree2, new Map([
      [1, [op(10, 0), op(12, 2)]],
      [2, [op(21, 1)]],
      [77, [op(99, 3)]],
    ]));
    expect(s.layers.get(1)).toEqual([10, 12]);
    expect(s.layers.has(77)).toBe(false);
    expect(h.count()).toBe(3);
    h.undo();
    expect(s.layers.get(1)).toEqual([10]);
    h.undo();
    expect(s.layers.get(2)).toEqual([]);
  });

  it('arrastar a opacidade vira um passo só do desfazer', () => {
    const { h } = setup();
    const before = h.tree;
    h.setTreeQuiet([{ ...drawLayer(1, 'A'), opacity: 0.8 }, drawLayer(2, 'B')]);
    h.setTreeQuiet([{ ...drawLayer(1, 'A'), opacity: 0.5 }, drawLayer(2, 'B')]);
    h.settleTree(before);
    h.settleTree(h.tree); // nada mudou: não entra
    expect(h.canUndo).toBe(true);
    h.undo();
    expect(h.tree).toBe(before);
    expect(h.canUndo).toBe(false);
    h.redo();
    expect((h.tree[0] as { opacity: number }).opacity).toBe(0.5);
  });

  it('separar uma parte: várias camadas num passo só, também depois de reabrir', () => {
    const { s, h, paint } = setup();
    paint(1, 10);
    const seq = h.nextSeq();
    const cut: Op = { kind: 'cut', seq, runs: new Uint32Array([0, 0, 1]) };
    const put: Op = { kind: 'put', seq, x: 7, y: 0, w: 1, h: 1, px: new Uint8Array(4) };
    h.ensure(1);
    h.ensure(2);
    h.prepare([...h.tree, drawLayer(5, 'Braço')]);
    h.commitMany([
      { layer: 1, op: cut, record: s.live(1, 3000) },
      { layer: 2, op: put, record: s.live(2, 4007) },
    ]);
    expect(s.layers.get(1)).toEqual([10, 3000]);
    expect(s.layers.get(2)).toEqual([4007]);
    expect(h.tree.length).toBe(3);
    h.undo();
    expect(s.layers.get(1)).toEqual([10]);
    expect(s.layers.get(2)).toEqual([]);
    expect(h.tree.length).toBe(2);
    h.redo();
    expect(s.layers.get(1)).toEqual([10, 3000]);
    expect(s.layers.get(2)).toEqual([4007]);
    expect(h.tree.length).toBe(3);
    // Reabrir: as operações com o mesmo número voltam a ser um passo.
    const s2 = new FakeScene();
    const h2 = new History(s2, h.tree);
    h2.load(h.tree, h.ops);
    expect(s2.layers.get(2)).toEqual([4007]);
    h2.undo();
    expect(s2.layers.get(1)).toEqual([10]);
    expect(s2.layers.get(2)).toEqual([]);
    h2.undo();
    expect(s2.layers.get(1)).toEqual([]);
  });

  it('girar refaz pelo motor', () => {
    const { s, h, paint } = setup();
    paint(1, 10);
    h.commit(1, { kind: 'xform', seq: h.nextSeq(), m: [0, 1, -1, 0, 0, 0] }, s.live(1, 2000));
    s.budget = 0;
    s.recs.clear();
    h.undo();
    expect(s.layers.get(1)).toEqual([10]);
    h.redo();
    expect(s.layers.get(1)).toEqual([10, 2000]);
  });
});
