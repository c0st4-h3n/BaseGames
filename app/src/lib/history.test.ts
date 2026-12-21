import { describe, expect, it } from 'vitest';
import { History, SNAPSHOT_EVERY, type Canvas } from './history';
import type { Stroke } from './strokes';

/** Motor de mentira: a "folha" é a lista de traços pintados, e as cópias guardam essa lista. */
class FakeCanvas implements Canvas {
  layer: number[] = [];
  snaps = new Map<number, number[]>();
  draws = 0;
  draw_stroke(r: number): void {
    this.layer.push(r);
    this.draws++;
  }
  save_snapshot(id: number): void {
    this.snaps.set(id, [...this.layer]);
  }
  restore_snapshot(id: number): number {
    const best = [...this.snaps.keys()].filter((k) => k <= id).sort((a, b) => b - a)[0];
    this.layer = best === undefined ? [] : [...this.snaps.get(best)!];
    return best ?? -1;
  }
  drop_snapshots_after(id: number): void {
    for (const k of [...this.snaps.keys()]) if (k > id) this.snaps.delete(k);
  }
  clear(): void {
    this.layer = [];
  }
}

const stroke = (n: number): Stroke => ({
  brush: 'caneta',
  color: `#${n.toString(16).padStart(2, '0')}0000`,
  erase: false,
  params: [3, 1, 1, 1, 1, 0, 0, 0.12],
  points: new Float32Array([0, 0, 1]),
});

/** Traço n pinta o valor n (o vermelho da cor). */
function paint(c: FakeCanvas, h: History, n: number) {
  c.draw_stroke(n);
  h.commit(stroke(n));
}

describe('histórico', () => {
  it('desfaz e refaz deixando a folha igual', () => {
    const c = new FakeCanvas();
    const h = new History(c);
    for (let i = 1; i <= 20; i++) paint(c, h, i);
    h.undo();
    h.undo();
    h.undo();
    expect(c.layer).toEqual(Array.from({ length: 17 }, (_, i) => i + 1));
    h.redo();
    expect(c.layer).toEqual(Array.from({ length: 18 }, (_, i) => i + 1));
    expect(h.canRedo).toBe(true);
  });

  it('desfazer redesenha poucos traços graças às cópias', () => {
    const c = new FakeCanvas();
    const h = new History(c);
    for (let i = 1; i <= 40; i++) paint(c, h, i);
    c.draws = 0;
    h.undo();
    expect(c.draws).toBeLessThan(SNAPSHOT_EVERY);
  });

  it('traço novo depois de desfazer apaga o refazer e as cópias velhas', () => {
    const c = new FakeCanvas();
    const h = new History(c);
    for (let i = 1; i <= 10; i++) paint(c, h, i);
    for (let i = 0; i < 4; i++) h.undo();
    paint(c, h, 99);
    expect(h.canRedo).toBe(false);
    expect([...c.snaps.keys()].every((k) => k <= 7)).toBe(true);
    h.undo();
    expect(c.layer).toEqual([1, 2, 3, 4, 5, 6]);
  });

  it('marca o que falta gravar', () => {
    const c = new FakeCanvas();
    const h = new History(c);
    h.load([stroke(1), stroke(2), stroke(3)]);
    expect(c.layer).toEqual([1, 2, 3]);
    expect(h.unsavedFrom).toBe(Infinity);
    h.undo();
    expect(h.unsavedFrom).toBe(2);
    paint(c, h, 4);
    expect(h.unsavedFrom).toBe(2);
    h.saved();
    expect(h.unsavedFrom).toBe(Infinity);
  });
});
