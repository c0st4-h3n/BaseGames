// Desfazer e refazer, entre camadas. Duas coisas entram no histórico:
//  - operações em camadas (traço, balde, girar; separar uma parte mexe em
//    várias camadas num passo só): desfazer devolve os blocos que o
//    motor guardou; se já saíram do orçamento, refaz a camada a partir das
//    operações salvas;
//  - mudanças na organização (criar, apagar, mover, duplicar, renomear…):
//    guardamos a árvore de antes e a de depois. Uma camada apagada continua
//    no motor até o projeto ser reaberto, para o desfazer trazer de volta.
// As camadas do motor nascem só quando recebem o primeiro traço: um desenho
// vazio na linha do tempo não gasta memória (cada uma tem ~8 MB em 1080p).
import { hexToRgb } from './brushes';
import { allIds, engineIds, find, walk, type LayerId, type Tree } from './layers';
import type { LayerChange, LayerOps, Op } from './ops';

/** O pedaço do motor (Scene) que o histórico usa. */
export interface SceneLike {
  add_layer(id: number): boolean;
  has_layer(id: number): boolean;
  copy_layer(src: number, dst: number): boolean;
  clear_layer(id: number): void;
  draw_stroke(layer: number, r: number, g: number, b: number, erase: boolean, params: Float32Array, pts: Float32Array): number;
  apply_runs(layer: number, r: number, g: number, b: number, runs: Uint32Array): number;
  transform_layer(layer: number, m: Float32Array): number;
  cut_runs(layer: number, runs: Uint32Array): number;
  put_pixels(layer: number, x: number, y: number, w: number, h: number, px: Uint8Array): number;
  undo(record: number): boolean;
  drop_record(record: number): void;
}

/** `prep`: a árvore mudou para preparar a operação (desenho novo num quadro vazio). */
type Prep = { before: Tree; after: Tree };
/** Uma operação em cada camada de `layers` (na ordem em que foram feitas). */
type Entry = { kind: 'op'; layers: LayerId[]; prep?: Prep } | { kind: 'tree'; before: Tree; after: Tree };
type Redo = { kind: 'op'; items: { layer: LayerId; op: Op }[]; prep?: Prep } | { kind: 'tree'; before: Tree; after: Tree };

/** Uma operação que o motor já fez, com o número dela para desfazer. */
export interface Done {
  layer: LayerId;
  op: Op;
  record: number;
}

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
  /** Árvore de antes de `prepare`, até a operação chegar. */
  private prepBefore: Tree | null = null;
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

  /** Abre o projeto e refaz tudo (as camadas do motor nascem ao refazer). */
  load(tree: Tree, ops: LayerOps): void {
    this.tree = tree;
    this.ops = new Map();
    this.undoStack = [];
    this.redoStack = [];
    this.records.clear();
    this.prepBefore = null;
    const keep = new Set(allIds(tree));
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
    this.stackFrom(order);
    this.seq = maxSeq + 1;
    this.next = Math.max(0, ...allIds(tree)) + 1;
    this.dirty.clear();
    this.treeDirty = false;
  }

  /** O desfazer em ordem de tempo. Operações com o mesmo número foram um passo só (separar uma parte). */
  private stackFrom(order: { layer: LayerId; seq: number }[]): void {
    order.sort((a, b) => a.seq - b.seq);
    this.undoStack = [];
    let last = -1;
    for (const o of order) {
      const top = this.undoStack[this.undoStack.length - 1];
      if (o.seq === last && top?.kind === 'op') top.layers.push(o.layer);
      else this.undoStack.push({ kind: 'op', layers: [o.layer] });
      last = o.seq;
    }
  }

  /** O desfazer passa a valer só para estas camadas (no modo guiado: o desenho, sem as bocas). */
  focus(layers: LayerId[]): void {
    this.settlePrep();
    this.dropRedo();
    this.stackFrom(layers.flatMap((layer) => this.opsOf(layer).map((op) => ({ layer, seq: op.seq }))));
  }

  /** Refaz uma camada do zero com estas operações, fora do desfazer (chame `focus` depois). */
  replace(layer: LayerId, ops: Op[]): void {
    this.settlePrep();
    this.opsOf(layer).forEach((_, i) => {
      const rec = this.records.get(key(layer, i));
      if (rec) this.s.drop_record(rec);
      this.records.delete(key(layer, i));
    });
    if (this.s.has_layer(layer)) this.s.clear_layer(layer);
    this.ops.set(layer, ops);
    ops.forEach((op, i) => this.records.set(key(layer, i), this.apply(layer, op)));
    this.mark(layer, 0);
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
    this.commitMany([{ layer, op, record }]);
  }

  /** Várias operações que o motor já fez, num passo só do desfazer (use o mesmo `seq`). */
  commitMany(items: Done[]): void {
    if (!items.length) return this.settlePrep();
    this.dropRedo();
    for (const { layer, op, record } of items) {
      const list = this.ops.get(layer) ?? [];
      list.push(op);
      this.ops.set(layer, list);
      this.records.set(key(layer, list.length - 1), record);
      this.mark(layer, list.length - 1);
    }
    const prep = this.prepBefore ? { before: this.prepBefore, after: this.tree } : undefined;
    this.prepBefore = null;
    this.undoStack.push({ kind: 'op', layers: items.map((i) => i.layer), prep });
  }

  /**
   * Muda a árvore para a próxima operação (criar o desenho no quadro vazio, a
   * camada de cor do balde). Entra no desfazer junto com a operação: um
   * desfazer tira o traço e o desenho novo. Se a operação não vier, vira um
   * passo próprio na próxima mudança.
   */
  prepare(after: Tree): void {
    this.dropRedo();
    if (!this.prepBefore) this.prepBefore = this.tree;
    this.tree = after;
    this.treeDirty = true;
  }

  private settlePrep(): void {
    if (!this.prepBefore) return;
    this.undoStack.push({ kind: 'tree', before: this.prepBefore, after: this.tree });
    this.prepBefore = null;
  }

  /** Mudança na organização. `copies`: pixels e operações a copiar (duplicar). */
  setTree(after: Tree, copies: [LayerId, LayerId][] = []): void {
    this.settlePrep();
    this.dropRedo();
    const before = this.tree;
    for (const [src, dst] of copies) {
      if (!this.s.has_layer(src)) continue;
      this.s.add_layer(dst);
      this.s.copy_layer(src, dst);
      this.ops.set(dst, this.opsOf(src).map((o) => ({ ...o })));
      this.mark(dst, 0);
    }
    this.tree = after;
    this.undoStack.push({ kind: 'tree', before, after });
    this.treeDirty = true;
  }

  /**
   * Fecha uma série de mudanças feitas com setTreeQuiet (arrastar a opacidade,
   * digitar o nome) num passo só do desfazer, voltando para `before`.
   */
  settleTree(before: Tree): void {
    this.settlePrep();
    if (before === this.tree) return;
    this.dropRedo();
    this.undoStack.push({ kind: 'tree', before, after: this.tree });
    this.treeDirty = true;
  }

  /** Muda a árvore sem entrar no histórico (abrir/fechar pasta). */
  setTreeQuiet(after: Tree): void {
    this.settlePrep();
    this.tree = after;
    this.treeDirty = true;
  }

  undo(): boolean {
    this.settlePrep();
    const e = this.undoStack.pop();
    if (!e) return false;
    if (e.kind === 'tree') {
      this.tree = e.before;
      this.redoStack.push(e);
      this.treeDirty = true;
      return true;
    }
    const items: { layer: LayerId; op: Op }[] = [];
    for (let i = e.layers.length - 1; i >= 0; i--) {
      const layer = e.layers[i];
      const list = this.ops.get(layer) ?? [];
      const op = list.pop();
      if (!op) continue;
      const idx = list.length;
      const rec = this.records.get(key(layer, idx));
      this.records.delete(key(layer, idx));
      if (!rec || !this.s.undo(rec)) this.rebuild(layer);
      items.unshift({ layer, op });
      this.mark(layer, idx);
    }
    if (!items.length && !e.prep) return this.undo();
    this.redoStack.push({ kind: 'op', items, prep: e.prep });
    if (e.prep) {
      this.tree = e.prep.before;
      this.treeDirty = true;
    }
    return true;
  }

  redo(): boolean {
    this.settlePrep();
    const r = this.redoStack.pop();
    if (!r) return false;
    if (r.kind === 'tree') {
      this.tree = r.after;
      this.undoStack.push(r);
      this.treeDirty = true;
      return true;
    }
    if (r.prep) {
      this.tree = r.prep.after;
      this.treeDirty = true;
    }
    for (const { layer, op } of r.items) {
      const list = this.ops.get(layer) ?? [];
      list.push(op);
      this.ops.set(layer, list);
      this.records.set(key(layer, list.length - 1), this.apply(layer, op));
      this.mark(layer, list.length - 1);
    }
    this.undoStack.push({ kind: 'op', layers: r.items.map((i) => i.layer), prep: r.prep });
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

  /** Cria a camada no motor antes do primeiro traço ao vivo (sem efeito se já existe). */
  ensure(layer: LayerId): void {
    this.s.add_layer(layer);
  }

  private apply(layer: LayerId, op: Op): number {
    this.s.add_layer(layer);
    switch (op.kind) {
      case 'xform':
        return this.s.transform_layer(layer, Float32Array.from(op.m));
      case 'cut':
        return this.s.cut_runs(layer, op.runs);
      case 'put':
        return this.s.put_pixels(layer, op.x, op.y, op.w, op.h, op.px);
      case 'fill': {
        const [r, g, b] = hexToRgb(op.color);
        return this.s.apply_runs(layer, r, g, b, op.runs);
      }
      default: {
        const [r, g, b] = hexToRgb(op.color);
        return this.s.draw_stroke(layer, r, g, b, op.erase, Float32Array.from(op.params), op.points);
      }
    }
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
