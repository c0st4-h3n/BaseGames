// O que foi feito em cada camada, como dados: traços (pontos + pincel) e
// baldes (a área pintada, em trechos de linha). Refazendo tudo em ordem, o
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

export type Op = StrokeOp | FillOp;
export type LayerOps = Map<LayerId, Op[]>;

interface OpRecord {
  project: string;
  layer: number;
  idx: number;
  seq: number;
  kind: 'stroke' | 'fill';
  color: string;
  brush?: BrushId;
  erase?: boolean;
  params?: number[];
  points?: ArrayBuffer;
  runs?: ArrayBuffer;
}

const buf = (a: Float32Array | Uint32Array) => a.buffer.slice(a.byteOffset, a.byteOffset + a.byteLength) as ArrayBuffer;

function toRecord(project: string, layer: LayerId, idx: number, op: Op): OpRecord {
  if (op.kind === 'fill') return { project, layer, idx, seq: op.seq, kind: 'fill', color: op.color, runs: buf(op.runs) };
  return { project, layer, idx, seq: op.seq, kind: 'stroke', color: op.color, brush: op.brush, erase: op.erase, params: op.params, points: buf(op.points) };
}

function fromRecord(r: OpRecord): Op {
  if (r.kind === 'fill') return { kind: 'fill', seq: r.seq, color: r.color, runs: new Uint32Array(r.runs ?? new ArrayBuffer(0)) };
  return { kind: 'stroke', seq: r.seq, color: r.color, brush: r.brush ?? 'caneta', erase: !!r.erase, params: r.params ?? [], points: new Float32Array(r.points ?? new ArrayBuffer(0)) };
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
