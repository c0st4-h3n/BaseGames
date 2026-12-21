// O que foi feito em cada camada, como dados: traços (pontos + pincel),
// baldes (a área pintada, em trechos de linha) e, desde a 0.5, girar/mover a
// camada, recortar um pedaço e colar pixels (separar uma parte). Refazendo tudo em ordem, o
// motor chega exatamente nos mesmos pixels. É isso que fica salvo no tablet.
import { deleteByProject, withStores } from './db';
import type { BrushId } from './brushes';
import type { LayerId } from './layers';

export interface StrokeOp {
  kind: 'stroke';
  /** Ordem global (entre camadas), para o desfazer depois de reabrir. */
  seq: number;
  brush: BrushId;
  color: string;
  erase: boolean;
  /** Parâmetros do motor no momento do traço (ver engineParams). */
  params: number[];
  /** [x, y, pressão] em px da folha. */
  points: Float32Array;
}

export interface FillOp {
  kind: 'fill';
  seq: number;
  color: string;
  /** [y, x0, x1, …] */
  runs: Uint32Array;
}

/** Girar ou mover o desenho inteiro: matriz do canvas [a, b, c, d, e, f]. */
export interface XformOp {
  kind: 'xform';
  seq: number;
  m: number[];
}

/** Apagar um pedaço (o que foi separado como parte). */
export interface CutOp {
  kind: 'cut';
  seq: number;
  runs: Uint32Array;
}

/** Colar pixels RGBA (a parte separada, a linha completada). */
export interface PutOp {
  kind: 'put';
  seq: number;
  x: number;
  y: number;
  w: number;
  h: number;
  px: Uint8Array;
}

export type Op = StrokeOp | FillOp | XformOp | CutOp | PutOp;
export type LayerOps = Map<LayerId, Op[]>;

interface OpRecord {
  project: string;
  layer: number;
  idx: number;
  seq: number;
  kind: Op['kind'];
  color?: string;
  brush?: BrushId;
  erase?: boolean;
  params?: number[];
  points?: ArrayBuffer;
  runs?: ArrayBuffer;
  m?: number[];
  x?: number;
  y?: number;
  w?: number;
  h?: number;
  px?: ArrayBuffer;
}

const buf = (a: Float32Array | Uint32Array | Uint8Array) => a.buffer.slice(a.byteOffset, a.byteOffset + a.byteLength) as ArrayBuffer;
const empty = () => new ArrayBuffer(0);

function toRecord(project: string, layer: LayerId, idx: number, op: Op): OpRecord {
  const base = { project, layer, idx, seq: op.seq };
  switch (op.kind) {
    case 'fill':
      return { ...base, kind: 'fill', color: op.color, runs: buf(op.runs) };
    case 'xform':
      return { ...base, kind: 'xform', m: op.m };
    case 'cut':
      return { ...base, kind: 'cut', runs: buf(op.runs) };
    case 'put':
      return { ...base, kind: 'put', x: op.x, y: op.y, w: op.w, h: op.h, px: buf(op.px) };
    default:
      return { ...base, kind: 'stroke', color: op.color, brush: op.brush, erase: op.erase, params: op.params, points: buf(op.points) };
  }
}

function fromRecord(r: OpRecord): Op {
  switch (r.kind) {
    case 'fill':
      return { kind: 'fill', seq: r.seq, color: r.color ?? '#000000', runs: new Uint32Array(r.runs ?? empty()) };
    case 'xform':
      return { kind: 'xform', seq: r.seq, m: r.m ?? [1, 0, 0, 1, 0, 0] };
    case 'cut':
      return { kind: 'cut', seq: r.seq, runs: new Uint32Array(r.runs ?? empty()) };
    case 'put':
      return { kind: 'put', seq: r.seq, x: r.x ?? 0, y: r.y ?? 0, w: r.w ?? 0, h: r.h ?? 0, px: new Uint8Array(r.px ?? empty()) };
    default:
      return { kind: 'stroke', seq: r.seq, color: r.color ?? '#000000', brush: r.brush ?? 'caneta', erase: !!r.erase, params: r.params ?? [], points: new Float32Array(r.points ?? empty()) };
  }
}

export async function loadOps(project: string): Promise<LayerOps> {
  const rows = await withStores<OpRecord[]>(['ops'], 'readonly', (t) => t.objectStore('ops').index('project').getAll(IDBKeyRange.only(project)));
  const out: LayerOps = new Map();
  rows.sort((a, b) => a.layer - b.layer || a.idx - b.idx);
  for (const r of rows) {
    const list = out.get(r.layer) ?? [];
    list.push(fromRecord(r));
    out.set(r.layer, list);
  }
  return out;
}

export interface LayerChange {
  layer: LayerId;
  ops: Op[];
  /** Primeiro índice que mudou. */
  from: number;
}

/** Deixa o banco igual às listas: grava de `from` em diante e apaga o que sobrou (o desfeito). */
export async function saveOps(project: string, changes: LayerChange[]): Promise<void> {
  if (!changes.length) return;
  await withStores(['ops'], 'readwrite', (t) => {
    const store = t.objectStore('ops');
    for (const ch of changes) {
      store.delete(IDBKeyRange.bound([project, ch.layer, ch.ops.length], [project, ch.layer, Number.MAX_SAFE_INTEGER]));
      for (let i = Math.max(0, ch.from); i < ch.ops.length; i++) store.put(toRecord(project, ch.layer, i, ch.ops[i]));
    }
  });
}

/** Tira do banco as camadas que não existem mais na árvore. */
export async function purgeLayers(project: string, keep: Set<LayerId>): Promise<void> {
  await withStores(['ops'], 'readwrite', (t) => deleteByProject(t.objectStore('ops'), project, (v) => keep.has(v.layer)));
}

export function countOps(ops: LayerOps): number {
  let n = 0;
  ops.forEach((l) => (n += l.length));
  return n;
}
