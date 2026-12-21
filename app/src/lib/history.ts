// Desfazer e refazer. O app guarda a lista de traços; o motor guarda os pixels
// e algumas cópias da folha. Desfazer = voltar à cópia mais próxima e
// redesenhar os poucos traços depois dela.
import { hexToRgb } from './brushes';
import type { Stroke } from './strokes';

/** O pedaço do motor (Drawing) que o histórico usa. */
export interface Canvas {
  draw_stroke(r: number, g: number, b: number, erase: boolean, params: Float32Array, pts: Float32Array): void;
  save_snapshot(id: number): void;
  restore_snapshot(id: number): number;
  drop_snapshots_after(id: number): void;
  clear(): void;
}

/** Uma cópia da folha a cada SNAPSHOT_EVERY traços. */
export const SNAPSHOT_EVERY = 8;

export class History {
  strokes: Stroke[] = [];
  redoStack: Stroke[] = [];
  /** Primeiro traço que mudou desde a última gravação no banco. */
  unsavedFrom = Infinity;
  private c: Canvas;

  constructor(canvas: Canvas) {
    this.c = canvas;
  }

  get canUndo(): boolean {
    return this.strokes.length > 0;
  }

  get canRedo(): boolean {
    return this.redoStack.length > 0;
  }

  /** Abre um projeto: desenha todos os traços guardados. */
  load(strokes: Stroke[]): void {
    this.c.clear();
    this.strokes = [];
    this.redoStack = [];
    for (const s of strokes) this.append(s);
    this.unsavedFrom = Infinity;
  }

  /** Traço novo, que o motor já pintou (end_stroke). */
  commit(s: Stroke): void {
    if (this.redoStack.length) {
      this.redoStack = [];
      this.c.drop_snapshots_after(this.strokes.length);
    }
    this.strokes.push(s);
    this.mark(this.strokes.length - 1);
    this.snapshotIfDue();
  }

  undo(): boolean {
    const s = this.strokes.pop();
    if (!s) return false;
    this.redoStack.push(s);
    this.rebuild();
    this.mark(this.strokes.length);
    return true;
  }

  redo(): boolean {
    const s = this.redoStack.pop();
    if (!s) return false;
    this.append(s);
    this.mark(this.strokes.length - 1);
    return true;
  }

  /** O banco já tem tudo até aqui. */
  saved(): void {
    this.unsavedFrom = Infinity;
  }

  private append(s: Stroke): void {
    draw(this.c, s);
    this.strokes.push(s);
    this.snapshotIfDue();
  }

  private snapshotIfDue(): void {
    const n = this.strokes.length;
    if (n % SNAPSHOT_EVERY === 0) this.c.save_snapshot(n);
  }

  private rebuild(): void {
    const n = this.strokes.length;
    const from = Math.max(0, this.c.restore_snapshot(n));
    for (let i = from; i < n; i++) draw(this.c, this.strokes[i]);
  }

  private mark(i: number): void {
    this.unsavedFrom = Math.min(this.unsavedFrom, i);
  }
}

export function draw(c: Canvas, s: Stroke): void {
  const [r, g, b] = hexToRgb(s.color);
  c.draw_stroke(r, g, b, s.erase, Float32Array.from(s.params), s.points);
}
