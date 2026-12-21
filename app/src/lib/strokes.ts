// Traços de um projeto. Cada traço é guardado como dados (pontos + pincel),
// não como pixels: dá para refazer, desfazer e, nas próximas fases, deformar
// pelos ossos e interpolar.
import { withStores } from './db';
import type { BrushId } from './brushes';

export interface Stroke {
  brush: BrushId;
  color: string;
  erase: boolean;
  /** Parâmetros do motor no momento do traço (ver engineParams). */
  params: number[];
  /** [x, y, pressão] em px da folha. */
  points: Float32Array;
}

interface StrokeRecord {
  project: string;
  seq: number;
  brush: BrushId;
  color: string;
  erase: boolean;
  params: number[];
  points: ArrayBuffer;
}

export async function loadStrokes(project: string): Promise<Stroke[]> {
  const rows = await withStores<StrokeRecord[]>(['strokes'], 'readonly', (t) =>
    t.objectStore('strokes').getAll(IDBKeyRange.bound([project, 0], [project, Number.MAX_SAFE_INTEGER])),
  );
  return rows
    .sort((a, b) => a.seq - b.seq)
    .map((r) => ({ brush: r.brush, color: r.color, erase: r.erase, params: r.params, points: new Float32Array(r.points) }));
}

/**
 * Deixa o banco igual à lista: grava os traços de `from` em diante e apaga
 * os que sobraram depois de `strokes.length` (o que foi desfeito).
 */
export async function syncStrokes(project: string, strokes: Stroke[], from: number): Promise<void> {
  await withStores(['strokes'], 'readwrite', (t) => {
    const store = t.objectStore('strokes');
    store.delete(IDBKeyRange.bound([project, strokes.length], [project, Number.MAX_SAFE_INTEGER]));
    for (let seq = Math.max(0, from); seq < strokes.length; seq++) {
      const s = strokes[seq];
      const rec: StrokeRecord = {
        project,
        seq,
        brush: s.brush,
        color: s.color,
        erase: s.erase,
        params: s.params,
        points: s.points.buffer.slice(s.points.byteOffset, s.points.byteOffset + s.points.byteLength) as ArrayBuffer,
      };
      store.put(rec);
    }
  });
}
