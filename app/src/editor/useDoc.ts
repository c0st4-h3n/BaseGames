// O projeto aberto: motor, camadas e tudo o que foi feito nelas, e a gravação
// automática. Usado pelo modo guiado e pelo avançado.
import { useCallback, useEffect, useRef, useState, type RefObject } from 'react';
import { loadEngine, type Engine, type Scene } from '../lib/engine';
import { History } from '../lib/history';
import { allIds, defaultTree, findFace, sanitizeTree, type Tree } from '../lib/layers';
import { loadOps, purgeLayers, saveOps } from '../lib/ops';
import { getProject, touchProject, type Project } from '../lib/projects';
import type { RefImage, SurfaceHandle } from './Surface';

export const SAVE_DELAY = 800;

export async function toBitmap(blob: Blob): Promise<RefImage> {
  const img = await createImageBitmap(blob);
  return { img, w: img.width, h: img.height };
}

export interface Loaded {
  project: Project;
  engine: Engine;
  scene: Scene;
  history: History;
}

export function useDoc(
  id: string,
  toast: (msg: string) => void,
  surface: RefObject<SurfaceHandle | null>,
  on: { onLoad?: (project: Project, tree: Tree) => void; onSave?: () => void } = {},
) {
  /** undefined: abrindo; null: não existe. */
  const [doc, setDoc] = useState<Loaded | null | undefined>(undefined);
  const [refImg, setRefImg] = useState<RefImage | null>(null);
  const saving = useRef<Promise<void>>(Promise.resolve());
  const timer = useRef(0);
  const cb = useRef(on);
  cb.current = on;

  useEffect(() => {
    let scene: Scene | null = null;
    let alive = true;
    Promise.all([getProject(id), loadEngine(), loadOps(id)]).then(
      async ([project, engine, ops]) => {
        if (!alive) return;
        if (!project) return setDoc(null);
        const tree = sanitizeTree(project.layers) ?? defaultTree();
        // Gravações que só o desfazer da última vez usava: saem.
        const used = findFace(tree)?.voice?.key;
        const kept = Object.fromEntries(Object.entries(project.voices ?? {}).filter(([k]) => k === used));
        if (Object.keys(project.voices ?? {}).length > Object.keys(kept).length) {
          project.voices = kept;
          void touchProject(project.id, { voices: kept }).catch(() => undefined);
        }
        // Camadas apagadas antes de fechar: os traços delas saem do banco.
        void purgeLayers(project.id, new Set(allIds(tree))).catch(() => undefined);
        scene = new engine.Scene(project.width, project.height);
        const history = new History(scene, tree);
        history.load(tree, ops);
        cb.current.onLoad?.(project, tree);
        if (project.refImage) {
          try {
            const r = await toBitmap(project.refImage);
            if (alive) setRefImg(r);
          } catch {
            // imagem estragada: segue sem a referência
          }
        }
        if (alive) setDoc({ project, engine, scene, history });
      },
      () => alive && setDoc(null),
    );
    return () => {
      alive = false;
      // Libera a memória da folha depois que a gravação pendente terminar.
      const s = scene;
      void saving.current.finally(() => s?.free());
    };
  }, [id]);

  const save = useCallback(
    (withThumb = true) => {
      if (!doc) return saving.current;
      const { history, project } = doc;
      if (!history.unsaved) return saving.current;
      const changes = history.takeChanges();
      const count = history.count();
      const thumb = withThumb ? surface.current?.thumbnail(480) : undefined;
      cb.current.onSave?.();
      saving.current = saving.current
        .then(async () => {
          await saveOps(project.id, changes.layers);
          await touchProject(project.id, { thumb: (await thumb) ?? undefined, strokes: count, layers: changes.tree ?? undefined });
        })
        .catch(() => toast('Não deu para salvar o desenho. Tente de novo.'));
      return saving.current;
    },
    [doc, toast, surface],
  );
  const scheduleSave = useCallback(() => {
    clearTimeout(timer.current);
    timer.current = window.setTimeout(() => void save(), SAVE_DELAY);
  }, [save]);
  useEffect(() => {
    const hide = () => {
      if (document.visibilityState === 'hidden') {
        clearTimeout(timer.current);
        void save();
      }
    };
    document.addEventListener('visibilitychange', hide);
    return () => {
      document.removeEventListener('visibilitychange', hide);
      clearTimeout(timer.current);
      void save();
    };
  }, [save]);

  /** Grava tudo e volta para a tela de antes. */
  const leave = useCallback(async () => {
    clearTimeout(timer.current);
    await save();
    history.back();
  }, [save]);

  return { doc, refImg, setRefImg, saving, save, scheduleSave, leave };
}
