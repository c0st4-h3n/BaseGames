// Banco do app no próprio tablet (IndexedDB). Uma versão por mudança de formato.
//   v1: projects
//   v2: strokes (traços de cada projeto, um registro por traço)
//   v3: ops (traços e baldes por camada); strokes da v2 viram ops da camada 1

export const DB_NAME = 'animo';
export const DB_VERSION = 3;
export type StoreName = 'projects' | 'ops';

export function openDb(): Promise<IDBDatabase> {
  return new Promise((resolve, reject) => {
    const req = indexedDB.open(DB_NAME, DB_VERSION);
    req.onupgradeneeded = (ev) => {
      const db = req.result;
      const t = req.transaction!;
      if (!db.objectStoreNames.contains('projects')) {
        db.createObjectStore('projects', { keyPath: 'id' }).createIndex('updatedAt', 'updatedAt');
      }
      if (!db.objectStoreNames.contains('ops')) {
        db.createObjectStore('ops', { keyPath: ['project', 'layer', 'idx'] }).createIndex('project', 'project');
      }
      // v2 → v3: cada traço vira uma operação da camada 1 ("Desenho").
      if (ev.oldVersion >= 2 && db.objectStoreNames.contains('strokes')) {
        const ops = t.objectStore('ops');
        const cur = t.objectStore('strokes').openCursor();
        cur.onsuccess = () => {
          const c = cur.result;
          if (!c) {
            db.deleteObjectStore('strokes');
            return;
          }
          const s = c.value as { project: string; seq: number; brush: string; color: string; erase: boolean; params: number[]; points: ArrayBuffer };
          ops.put({ project: s.project, layer: 1, idx: s.seq, seq: s.seq, kind: 'stroke', brush: s.brush, color: s.color, erase: s.erase, params: s.params, points: s.points });
          c.continue();
        };
      }
    };
    req.onsuccess = () => resolve(req.result);
    req.onerror = () => reject(req.error);
    req.onblocked = () => reject(new Error('Banco ocupado por outra aba'));
  });
}

/** Roda `run` numa transação e espera ela terminar. */
export async function withStores<T>(stores: StoreName[], mode: IDBTransactionMode, run: (t: IDBTransaction) => IDBRequest<T> | void): Promise<T> {
  const db = await openDb();
  try {
    return await new Promise<T>((resolve, reject) => {
      const t = db.transaction(stores, mode);
      const req = run(t);
      t.oncomplete = () => resolve(req ? req.result : (undefined as T));
      t.onerror = () => reject(t.error);
      t.onabort = () => reject(t.error);
    });
  } finally {
    db.close();
  }
}

/** Apaga, pelo índice "project", todos os registros de um projeto. */
export function deleteByProject(store: IDBObjectStore, project: string, keep?: (v: { layer: number }) => boolean): void {
  const cur = store.index('project').openCursor(IDBKeyRange.only(project));
  cur.onsuccess = () => {
    const c = cur.result;
    if (!c) return;
    if (!keep || !keep(c.value)) c.delete();
    c.continue();
  };
}
