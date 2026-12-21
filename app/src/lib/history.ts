// Desfazer e refazer, entre camadas. Duas coisas entram no histórico:
//  - operações numa camada (traço, balde): desfazer devolve os blocos que o
//    motor guardou; se já saíram do orçamento, refaz a camada a partir das
//    operações salvas;
//  - mudanças na organização (criar, apagar, mover, duplicar, renomear…):
//    guardamos a árvore de antes e a de depois. Uma camada apagada continua
//    no motor até o projeto ser reaberto, para o desfazer trazer de volta.
import { hexToRgb } from './brushes';
import { allIds, engineIds, find, walk, type LayerId, type Tree } from './layers';
import type { LayerChange, LayerOps, Op } from './ops';

/** O pedaço do motor (Scene) que o histórico usa. */
export interface SceneLike {
  add_layer(id: number): boolean;
  copy_layer(src: number, dst: number): boolean;
  clear_layer(id: number): void;
  draw_stroke(layer: number, r: number, g: number, b: number, erase: boolean, params: Float32Array, pts: Float32Array): number;
  apply_runs(layer: number, r: number, g: number, b: number, runs: Uint32Array): number;
  undo(record: number): boolean;
  drop_record(record: number): void;
}

type Entry = { kind: 'op'; layer: LayerId } | { kind: 'tree'; before: Tree; after: Tree };
type Redo = { kind: 'op'; layer: LayerId; op: Op } | { kind: 'tree'; before: Tree; after: Tree };

const key = (layer: LayerId, idx: number) => `${layer}:${idx}`;

export class History {
  tree: Tree;
  ops: LayerOps = new Map();
  private undoStack: Entry[] = [];
  private redoStack: Redo[] = [];
  private records = new Map<string, number>();
  private dirty = new Map<LayerId, number>();
  treeDirty = false;
  private seq = 0;
  private next = 1;
  private s: SceneLike;

  constructor(scene: SceneLike, tree: Tree) {
    this.s = scene;
    this.tree = tree;
  }

  get canUndo(): boolean {
    return this.undoStack.length > 0;
  }

  get canRedo(): boolean {
    return this.redoStack.length > 0;
  }

  /** Abre o projeto: cria as camadas no motor e refaz tudo. */
  load(tree: Tree, ops: LayerOps): void {
    this.tree = tree;
    this.ops = new Map();
    this.undoStack = [];
    this.redoStack = [];
    this.records.clear();
    const keep = new Set(allIds(tree));
    walk(tree, (n) => engineIds(n).forEach((id) => this.s.add_layer(id)));
    let maxSeq = 0;
    const order: { layer: LayerId; seq: number }[] = [];
    for (const [layer, list] of ops) {
      if (!keep.has(layer)) continue;
      this.ops.set(layer, list);
      list.forEach((op, i) => {
        this.records.set(key(layer, i), this.apply(layer, op));
        maxSeq = Math.max(maxSeq, op.seq);
        order.push({ layer, seq: op.seq });
      });
    }
    order.sort((a, b) => a.seq - b.seq);
    this.undoStack = order.map((o) => ({ kind: 'op', layer: o.layer }));
    this.seq = maxSeq + 1;
    this.next = Math.max(0, ...allIds(tree)) + 1;
    this.dirty.clear();
    this.treeDirty = false;
  }

  /** Um id que nunca foi usado neste projeto (nem por camada apagada). */
  newId(): LayerId {
    return this.next++;
  }

  /** Reserva ids até `upTo` (usado pelo duplicar). */
  reserve(upTo: LayerId): void {
    this.next = Math.max(this.next, upTo);
  }

  nextSeq(): number {
    return this.seq++;
  }

  opsOf(layer: LayerId): Op[] {
    return this.ops.get(layer) ?? [];
  }

  /** Operação que o motor já fez ao vivo (traço com a caneta, balde). */
  commit(layer: LayerId, op: Op, record: number): void {
    this.dropRedo();
    const list = this.ops.get(layer) ?? [];
    list.push(op);
    this.ops.set(layer, list);
    this.records.set(key(layer, list.length - 1), record);
    this.undoStack.push({ kind: 'op', layer });
    this.mark(layer, list.length - 1);
  }

  /** Mudança na organização. `copies`: pixels e operações a copiar (duplicar). */
  setTree(after: Tree, copies: [LayerId, LayerId][] = []): void {
    this.dropRedo();
    const before = this.tree;
    for (const [src, dst] of copies) {
      this.s.add_layer(dst);
      this.s.copy_layer(src, dst);
      this.ops.set(dst, this.opsOf(src).map((o) => ({ ...o })));
      this.mark(dst, 0);
    }
    this.ensureLayers(after);
    this.tree = after;
    this.undoStack.push({ kind: 'tree', before, after });
    this.treeDirty = true;
  }

  /**
   * Fecha uma série de mudanças feitas com setTreeQuiet (arrastar a opacidade,
   * digitar o nome) num passo só do desfazer, voltando para `before`.
   */
  settleTree(before: Tree): void {
    if (before === this.tree) return;
    this.dropRedo();
    this.undoStack.push({ kind: 'tree', before, after: this.tree });
    this.treeDirty = true;
  }

  /** Muda a árvore sem entrar no histórico (abrir/fechar pasta). */
  setTreeQuiet(after: Tree): void {
    this.tree = after;
    this.treeDirty = true;
  }

  undo(): boolean {
    const e = this.undoStack.pop();
    if (!e) return false;
    if (e.kind === 'tree') {
      this.tree = e.before;
      this.ensureLayers(this.tree);
      this.redoStack.push(e);
      this.treeDirty = true;
      return true;
    }
    const list = this.ops.get(e.layer) ?? [];
    const op = list.pop();
    if (!op) return this.undo();
    const idx = list.length;
    const rec = this.records.get(key(e.layer, idx));
    this.records.delete(key(e.layer, idx));
    if (!rec || !this.s.undo(rec)) this.rebuild(e.layer);
    this.redoStack.push({ kind: 'op', layer: e.layer, op });
    this.mark(e.layer, idx);
    return true;
  }

  redo(): boolean {
    const r = this.redoStack.pop();
    if (!r) return false;
    if (r.kind === 'tree') {
      this.tree = r.after;
      this.ensureLayers(this.tree);
      this.undoStack.push(r);
      this.treeDirty = true;
      return true;
    }
    const list = this.ops.get(r.layer) ?? [];
    list.push(r.op);
    this.ops.set(r.layer, list);
    this.records.set(key(r.layer, list.length - 1), this.apply(r.layer, r.op));
    this.undoStack.push({ kind: 'op', layer: r.layer });
    this.mark(r.layer, list.length - 1);
    return true;
  }

  /** O que mudou desde a última gravação (e zera a conta). */
  takeChanges(): { layers: LayerChange[]; tree: Tree | null } {
    const layers: LayerChange[] = [];
    this.dirty.forEach((from, layer) => layers.push({ layer, ops: [...this.opsOf(layer)], from }));
    this.dirty.clear();
    const tree = this.treeDirty ? this.tree : null;
    this.treeDirty = false;
    return { layers, tree };
  }

  get unsaved(): boolean {
    return this.dirty.size > 0 || this.treeDirty;
  }

  count(): number {
    let n = 0;
    walk(this.tree, (node) => engineIds(node).forEach((id) => (n += this.opsOf(id).length)));
    return n;
  }

  /** Quantas operações tem uma camada da árvore (para o subtítulo do painel). */
  countOf(layer: LayerId): number {
    const f = find(this.tree, layer);
    return f ? engineIds(f.node).reduce((s, id) => s + this.opsOf(id).length, 0) : 0;
  }

  private ensureLayers(tree: Tree): void {
    walk(tree, (n) => engineIds(n).forEach((id) => this.s.add_layer(id)));
  }

  private apply(layer: LayerId, op: Op): number {
    const [r, g, b] = hexToRgb(op.color);
    if (op.kind === 'fill') return this.s.apply_runs(layer, r, g, b, op.runs);
    return this.s.draw_stroke(layer, r, g, b, op.erase, Float32Array.from(op.params), op.points);
  }

  private rebuild(layer: LayerId): void {
    this.s.clear_layer(layer);
    this.opsOf(layer).forEach((op, i) => this.records.set(key(layer, i), this.apply(layer, op)));
  }

  private dropRedo(): void {
    this.redoStack = [];
  }

  private mark(layer: LayerId, idx: number): void {
    this.dirty.set(layer, Math.min(this.dirty.get(layer) ?? Infinity, idx));
  }
}
