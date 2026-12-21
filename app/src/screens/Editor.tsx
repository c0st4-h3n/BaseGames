// Editor, versão 0.4: animação quadro a quadro. Cada camada tem os próprios
// desenhos na linha do tempo; onion skin, tocar em loop e exportar MP4 ou GIF.
// Camadas, cor, recorte, original e balde da 0.3 continuam iguais.
import { useCallback, useEffect, useMemo, useRef, useState, type CSSProperties, type ReactNode } from 'react';
import { getProject, touchProject, type Fps, type Project } from '../lib/projects';
import { go } from '../lib/router';
import { useBackHandler } from '../lib/back';
import { useFullscreen } from '../lib/fullscreen';
import { layerPixels, loadEngine, type Engine, type Scene } from '../lib/engine';
import { History } from '../lib/history';
import { loadOps, purgeLayers, saveOps } from '../lib/ops';
import {
  REF_MAX,
  REF_MIN,
  allIds,
  celAt,
  defaultTree,
  drawLayer,
  duplicate,
  find,
  firstDrawLayer,
  group,
  hasRef,
  insert,
  insertNear,
  ownerOfColor,
  refLayer,
  remove,
  sanitizeTree,
  setColorVisible,
  shift,
  targetOf,
  update,
  walk,
  type DrawLayer,
  type LayerId,
  type Node,
  type Tree,
} from '../lib/layers';
import { addCel, cells, celHere, colorHere, deleteCel, duplicateCel, frameCount, seconds, setHold, tracks, type FrameEdit } from '../lib/timeline';
import { Cancelled, exportGif, gifSize, exportMp4, fileName, mp4Problem, outSize, saveToGallery } from '../lib/exporter';
import {
  BRUSHES,
  PALETTE,
  activeBrush,
  engineParams,
  hexToRgb,
  loadToolState,
  sanitize,
  sanitizeBucket,
  saveToolState,
  type BrushId,
  type BrushSettings as BrushValues,
  type ToolState,
} from '../lib/brushes';
import { fingerDraws, useInputPrefs, writeInput } from '../lib/input';
import { pickFile, shareFile } from '../lib/share';
import type { View } from '../lib/view';
import { colors as tokenColors } from '../design/tokens';
import { Surface, type FillDone, type Onion, type RefImage, type StrokeDone, type SurfaceHandle, type ToolNow } from '../editor/Surface';
import { LayerPanel, type Counts } from '../editor/LayerPanel';
import { Button, ModeTabs, ToolRail, type Step, type Tool } from '../ui/controls';
import { ExportDialog, FrameControls, GuideCard, OnionSkin, Timeline, TimelineLegend, type ExportFormat, type ExportPhase } from '../ui/animation';
import { BucketOptions, LayerOptions } from '../ui/layers';
import { BrushSettings, ColorTool, FocusBar, type BarPos } from '../ui/drawing';

type PaintTool = ToolState['tool'];

const TOOLS: Tool[] = [
  { id: 'lapis', icon: 'pencil', label: 'Lápis' },
  { id: 'pincel', icon: 'brush', label: 'Pincel' },
  { id: 'borracha', icon: 'eraser', label: 'Borracha' },
  { id: 'balde', icon: 'bucket', label: 'Balde' },
  { id: 'laco', icon: 'lasso', label: 'Laço (chega na versão 0.5)', disabled: true },
  { id: 'mover', icon: 'move', label: 'Mover (chega na versão 0.5)', disabled: true },
  { id: 'esqueleto', icon: 'bone', label: 'Esqueleto (chega na versão 0.6)', disabled: true },
  { id: 'rosto', icon: 'face', label: 'Rosto (chega na versão 0.7)', disabled: true },
];
const FOCUS_TOOLS = TOOLS.slice(0, 4);

const GUIDE_F1 = 'animo.guia.f1';
const GUIDE_F2 = 'animo.guia.f2';
const GUIDE_F3 = 'animo.guia.f3';
const BAR_KEY = 'animo.foco.barra';
const ONION_KEY = 'animo.onion';
/** Colunas mínimas da linha do tempo (dá para desenhar num quadro vazio mais à frente). */
const MIN_COLS = 12;
const SAVE_DELAY = 800;

function colorName(hex: string): string {
  return PALETTE.find((c) => c.hex.toLowerCase() === hex.toLowerCase())?.name ?? hex.toUpperCase();
}

function readBar(): BarPos {
  try {
    const p = JSON.parse(localStorage.getItem(BAR_KEY) ?? 'null');
    if (p && Number.isFinite(p.x) && Number.isFinite(p.y)) return { x: p.x, y: p.y };
  } catch {
    // posição corrompida: volta ao padrão
  }
  return { x: 0.5, y: 0.92 };
}

function readOnion(): [number, number] {
  try {
    const v = JSON.parse(localStorage.getItem(ONION_KEY) ?? 'null');
    if (Array.isArray(v) && v.length === 2 && v.every((x) => Number.isInteger(x) && x >= 0 && x <= 3)) return [v[0], v[1]];
  } catch {
    // ajuste estragado: volta ao padrão
  }
  return [1, 1];
}

interface Exporting {
  format: ExportFormat;
  scale: number;
  phase: ExportPhase;
  mp4?: string;
}

function drawLayerCount(tree: Tree): number {
  let n = 0;
  walk(tree, (x) => x.type === 'layer' && n++);
  return n;
}

async function toBitmap(blob: Blob): Promise<RefImage> {
  const img = await createImageBitmap(blob);
  return { img, w: img.width, h: img.height };
}

interface Loaded {
  project: Project;
  engine: Engine;
  scene: Scene;
  history: History;
}

export function Editor({ id, toast }: { id: string; toast: (msg: string) => void }) {
  const [doc, setDoc] = useState<Loaded | null | undefined>(undefined);
  const [step, setStep] = useState<Step>('Desenhar');
  const [tools, setTools] = useState<ToolState>(loadToolState);
  const [open, setOpen] = useState(false);
  const [options, setOptions] = useState<LayerId | null>(null);
  const [selected, setSelected] = useState<LayerId | null>(null);
  const [refImg, setRefImg] = useState<RefImage | null>(null);
  const [leak, setLeak] = useState(false);
  const [thumbRev, setThumbRev] = useState(0);
  const [focus, setFocus] = useState(false);
  const [full, setFull] = useFullscreen();
  const [bar, setBar] = useState<BarPos>(readBar);
  const [scale, setScale] = useState(1);
  const [, setRev] = useState(0);
  const [guide1, setGuide1] = useState(() => Number(localStorage.getItem(GUIDE_F1)) || 0);
  const [guide2, setGuide2] = useState(() => Number(localStorage.getItem(GUIDE_F2)) || 0);
  const [guide3, setGuide3] = useState(() => Number(localStorage.getItem(GUIDE_F3)) || 0);
  const [frame, setFrame] = useState(0);
  const [playing, setPlaying] = useState(false);
  const [fps, setFps] = useState<Fps>(12);
  const [onion, setOnion] = useState<[number, number]>(readOnion);
  const [exp, setExp] = useState<Exporting | null>(null);
  const exportAbort = useRef<AbortController | null>(null);
  const exported = useRef<{ name: string; bytes: Uint8Array; mime: string } | null>(null);
  const frameRef = useRef(frame);
  frameRef.current = frame;
  /** Quadro das miniaturas: parado enquanto toca (não refaz o painel a cada quadro). */
  const panelFrame = useRef(0);
  if (!playing) panelFrame.current = frame;
  const input = useInputPrefs();
  const surface = useRef<SurfaceHandle>(null);
  const lastPaint = useRef<PaintTool>(tools.tool === 'borracha' ? 'lapis' : tools.tool);
  const saveTimer = useRef(0);
  const saving = useRef<Promise<void>>(Promise.resolve());
  /** Árvore de antes de uma série de mudanças sem histórico (arrastar a opacidade). */
  const pending = useRef<Tree | null>(null);
  const lastBlocked = useRef({ msg: '', at: 0 });

  // Abre o projeto: motor, camadas e tudo o que foi feito nelas.
  useEffect(() => {
    let scene: Scene | null = null;
    let alive = true;
    Promise.all([getProject(id), loadEngine(), loadOps(id)]).then(
      async ([project, engine, ops]) => {
        if (!alive) return;
        if (!project) return setDoc(null);
        const tree = sanitizeTree(project.layers) ?? defaultTree();
        // Camadas apagadas antes de fechar: os traços delas saem do banco.
        void purgeLayers(project.id, new Set(allIds(tree))).catch(() => undefined);
        scene = new engine.Scene(project.width, project.height);
        const history = new History(scene, tree);
        history.load(tree, ops);
        setSelected(firstDrawLayer(tree));
        setFps(project.fps === 24 ? 24 : 12);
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

  const bump = () => setRev((n) => n + 1);
  const advance1 = useCallback((to: number) => {
    setGuide1((g) => {
      if (g >= to) return g;
      localStorage.setItem(GUIDE_F1, String(to));
      return to;
    });
  }, []);
  const advance2 = useCallback((to: number) => {
    setGuide2((g) => {
      if (g >= to) return g;
      localStorage.setItem(GUIDE_F2, String(to));
      return to;
    });
  }, []);
  // O guia da animação só anda depois dos dois primeiros (um passo de cada vez).
  const guide2Ref = useRef(guide2);
  guide2Ref.current = guide2;
  const advance3 = useCallback((to: number) => {
    if (guide2Ref.current < 3) return;
    setGuide3((g) => {
      if (g >= to || g < to - 1) return g;
      localStorage.setItem(GUIDE_F3, String(to));
      return to;
    });
  }, []);

  // --- gravar ----------------------------------------------------------------
  const save = useCallback(
    (withThumb = true) => {
      if (!doc) return saving.current;
      const { history, project } = doc;
      if (!history.unsaved) return saving.current;
      const changes = history.takeChanges();
      const count = history.count();
      const thumb = withThumb ? surface.current?.thumbnail(480) : undefined;
      setThumbRev((r) => r + 1);
      saving.current = saving.current
        .then(async () => {
          await saveOps(project.id, changes.layers);
          await touchProject(project.id, { thumb: (await thumb) ?? undefined, strokes: count, layers: changes.tree ?? undefined });
        })
        .catch(() => toast('Não deu para salvar o desenho. Tente de novo.'));
      return saving.current;
    },
    [doc, toast],
  );
  const scheduleSave = useCallback(() => {
    clearTimeout(saveTimer.current);
    saveTimer.current = window.setTimeout(() => void save(), SAVE_DELAY);
  }, [save]);
  useEffect(() => {
    const hide = () => {
      if (document.visibilityState === 'hidden') {
        clearTimeout(saveTimer.current);
        void save();
      }
    };
    document.addEventListener('visibilitychange', hide);
    return () => {
      document.removeEventListener('visibilitychange', hide);
      clearTimeout(saveTimer.current);
      void save();
    };
  }, [save]);

  const leave = useCallback(async () => {
    clearTimeout(saveTimer.current);
    await save();
    history.back();
  }, [save]);

  // --- camadas ----------------------------------------------------------------
  const hist = doc?.history;

  /** Escolhe outra camada se a selecionada sumiu (apagou, desfez). */
  const fixSelection = useCallback((tree: Tree) => {
    setSelected((sel) => (sel !== null && (find(tree, sel) || ownerOfColor(tree, sel)) ? sel : firstDrawLayer(tree)));
  }, []);

  const settle = useCallback(() => {
    if (hist && pending.current) hist.settleTree(pending.current);
    pending.current = null;
  }, [hist]);

  const changeTree = useCallback(
    (t: Tree, copies: [LayerId, LayerId][] = []) => {
      if (!hist) return;
      settle();
      hist.setTree(t, copies);
      fixSelection(hist.tree);
      bump();
      scheduleSave();
    },
    [hist, settle, fixSelection, scheduleSave],
  );

  const quietTree = useCallback(
    (t: Tree, undoable = true) => {
      if (!hist) return;
      if (undoable && !pending.current) pending.current = hist.tree;
      hist.setTreeQuiet(t);
      bump();
      scheduleSave();
    },
    [hist, scheduleSave],
  );

  const addLayer = () => {
    if (!hist) return;
    const lid = hist.newId();
    const n = drawLayerCount(hist.tree) + 1;
    // O primeiro desenho da camada nova fica no quadro atual.
    changeTree(insertNear(hist.tree, selected, drawLayer(lid, `Camada ${n}`, { cels: [{ at: frameRef.current, len: 1, id: lid }] })));
    setSelected(lid);
    if (n >= 2) advance2(2);
  };

  const addGroup = () => {
    if (!hist) return;
    let n = 1;
    walk(hist.tree, (x) => x.type === 'group' && n++);
    changeTree(insertNear(hist.tree, selected, group(hist.newId(), `Pasta ${n}`)));
  };

  const chooseRef = async () => {
    if (!hist || !doc) return;
    const file = await pickFile('image/*');
    if (!file) return;
    let r: RefImage;
    try {
      r = await toBitmap(file);
    } catch {
      toast('Não deu para abrir essa imagem. Tente um PNG ou JPG.');
      return;
    }
    setRefImg(r);
    saving.current = saving.current.then(() => touchProject(doc.project.id, { refImage: file })).catch(() => toast('Não deu para guardar a imagem.'));
    if (!hasRef(hist.tree)) {
      const rid = hist.newId();
      changeTree(insert(hist.tree, refLayer(rid), null, 0));
      toast('Personagem original por cima de tudo, a 40% e travado. Desenhe nas camadas de baixo e compare.');
    } else surface.current?.invalidate();
    advance2(3);
  };

  // Antes de pintar: desenhar num quadro vazio cria o desenho ali; o balde numa
  // camada sem cor cria a camada de cor por baixo (a linha fica limpa). Entra
  // no desfazer junto com o traço.
  const prepare = useCallback(
    (kind: 'stroke' | 'fill'): Tree | void => {
      if (!hist) return;
      const f = frameRef.current;
      const t = targetOf(hist.tree, selected, kind === 'fill', f);
      if (!t || t.locked || !t.visible) return;
      let tree = hist.tree;
      if (!t.cel) tree = celHere(tree, t.track, f, hist.newId()) ?? tree;
      const found = find(tree, t.track);
      if (!found || found.node.type !== 'layer') return;
      const node: DrawLayer = found.node;
      let made = false;
      if (kind === 'fill' && !node.color) {
        const cid = hist.newId();
        tree = update(tree, t.track, { color: { id: cid, visible: true } });
        tree = colorHere(tree, t.track, f, cid) ?? tree;
        made = true;
      } else if (t.isColor && !celAt(node, f)?.color) {
        tree = colorHere(tree, t.track, f, hist.newId()) ?? tree;
      }
      if (tree === hist.tree) return;
      settle();
      hist.prepare(tree);
      bump();
      if (made) toast(`O balde pinta numa camada de cor embaixo de “${t.name}”, sem sujar a linha.`);
      return hist.tree;
    },
    [hist, selected, settle, toast],
  );

  // --- histórico -------------------------------------------------------------
  const onStroke = useCallback(
    (layer: LayerId, s: StrokeDone, record: number) => {
      if (!hist) return;
      settle();
      hist.commit(layer, { kind: 'stroke', seq: hist.nextSeq(), ...s }, record);
      advance1(1);
      if (frameRef.current > 0) advance3(2);
      bump();
      scheduleSave();
    },
    [hist, settle, advance1, advance3, scheduleSave],
  );
  const onFill = useCallback(
    (layer: LayerId, f: FillDone, record: number) => {
      if (!hist) return;
      settle();
      hist.commit(layer, { kind: 'fill', seq: hist.nextSeq(), color: f.color, runs: f.runs }, record);
      setLeak(f.border);
      if (f.border && !open) toast('A cor foi até a borda da folha. Se vazou, desfaça e aumente “Fechar falhas” no balde.');
      advance2(1);
      bump();
      scheduleSave();
    },
    [hist, settle, open, toast, advance2, scheduleSave],
  );
  const onBlocked = useCallback(
    (msg: string) => {
      const now = Date.now();
      if (lastBlocked.current.msg === msg && now - lastBlocked.current.at < 2500) return;
      lastBlocked.current = { msg, at: now };
      toast(msg);
    },
    [toast],
  );
  const undo = useCallback(() => {
    if (!hist) return;
    settle();
    if (hist.undo()) {
      fixSelection(hist.tree);
      surface.current?.invalidate();
      bump();
      scheduleSave();
    }
  }, [hist, settle, fixSelection, scheduleSave]);
  const redo = useCallback(() => {
    if (!hist) return;
    settle();
    if (hist.redo()) {
      fixSelection(hist.tree);
      surface.current?.invalidate();
      bump();
      scheduleSave();
    }
  }, [hist, settle, fixSelection, scheduleSave]);

  // --- ferramentas -----------------------------------------------------------
  const updateTools = useCallback((f: (t: ToolState) => ToolState) => {
    setTools((t) => {
      const n = f(t);
      saveToolState(n);
      return n;
    });
  }, []);
  const toolsRef = useRef(tools);
  toolsRef.current = tools;

  const getTool = useCallback((eraser: boolean): ToolNow => {
    const t = toolsRef.current;
    if (t.tool === 'balde' && !eraser) return { kind: 'bucket', color: t.color, settings: t.bucket };
    const bid: BrushId = eraser ? 'borracha' : activeBrush(t);
    return { kind: 'brush', brush: { id: bid, settings: t.settings[bid], color: t.color, erase: BRUSHES[bid].erase } };
  }, []);

  const closeOptions = useCallback(() => {
    settle();
    setOptions(null);
  }, [settle]);

  const selectTool = (tid: string) => {
    if (tid !== 'lapis' && tid !== 'pincel' && tid !== 'borracha' && tid !== 'balde') return;
    closeOptions();
    if (tid === tools.tool) {
      setOpen((o) => !o);
      if (!open && tid !== 'balde') advance1(2);
      return;
    }
    if (tid !== 'borracha') lastPaint.current = tid;
    updateTools((t) => ({ ...t, tool: tid }));
    setOpen(false);
  };
  const openColors = () => {
    closeOptions();
    if (tools.tool === 'borracha') updateTools((t) => ({ ...t, tool: lastPaint.current }));
    setOpen(true);
    if (tools.tool !== 'balde') advance1(2);
  };
  const setColor = (hex: string) =>
    updateTools((t) => ({
      ...t,
      color: hex,
      recentColors: PALETTE.some((c) => c.hex === hex) ? t.recentColors : [hex, ...t.recentColors.filter((c) => c !== hex)].slice(0, 6),
    }));
  const brushId = activeBrush(tools);
  const setValues = (v: BrushValues) => updateTools((t) => ({ ...t, settings: { ...t.settings, [brushId]: sanitize(brushId, v) } }));

  // --- caneta e dedo ---------------------------------------------------------
  const onPen = useCallback(() => {
    const p = input;
    if (p.penSeen) return;
    writeInput({ penSeen: true });
    if (p.finger === 'auto') toast('S Pen encontrada. Agora o dedo só move a folha (dá para mudar em Ajustes).');
  }, [input, toast]);

  // --- modo foco -------------------------------------------------------------
  const enterFocus = () => {
    setOpen(false);
    closeOptions();
    setFocus(true);
    void setFull(true);
    advance1(3);
  };
  const exitFocus = useCallback(() => {
    setOpen(false);
    setFocus(false);
    void setFull(false);
  }, [setFull]);
  // A tela cheia saiu por fora (Esc no navegador): sai do foco também.
  const wasFull = useRef(false);
  useEffect(() => {
    if (wasFull.current && !full) setFocus(false);
    wasFull.current = full;
  }, [full]);
  useEffect(() => () => void setFull(false), [setFull]);
  useBackHandler(focus, exitFocus);
  useBackHandler(open, () => setOpen(false));
  useBackHandler(options !== null, closeOptions);
  useEffect(() => {
    if (!open && options === null) return;
    const esc = (e: KeyboardEvent) => {
      if (e.key !== 'Escape') return;
      setOpen(false);
      closeOptions();
    };
    window.addEventListener('keydown', esc);
    return () => window.removeEventListener('keydown', esc);
  }, [open, options, closeOptions]);


  const onView = useCallback((v: View) => setScale(v.scale), []);
  const onInteract = useCallback(() => {
    setOpen(false);
    setPlaying(false);
    closeOptions();
  }, [closeOptions]);
  const paintThumb = useCallback((n: Node, c: HTMLCanvasElement, f: number) => surface.current?.paintThumb(n, c, f), []);
  const pf = panelFrame.current;
  const counts = useCallback(
    (layer: LayerId): Counts => {
      const c = { strokes: 0, fills: 0 };
      if (!hist) return c;
      // Pelo id da camada: o desenho do quadro; pelo id da cor: a cor desse desenho.
      const owner = ownerOfColor(hist.tree, layer);
      const f = find(hist.tree, layer);
      const node = owner ?? (f?.node.type === 'layer' ? f.node : null);
      const cel = node && celAt(node, pf);
      const id = owner ? cel?.color : cel?.id;
      for (const op of id === undefined ? [] : hist.opsOf(id)) {
        if (op.kind === 'fill') c.fills++;
        else c.strokes++;
      }
      return c;
    },
    [hist, pf],
  );

  // --- quadros ----------------------------------------------------------------
  const total = hist ? frameCount(hist.tree) : 1;
  const totalRef = useRef(total);
  totalRef.current = total;
  const goFrame = useCallback((f: number) => {
    setFrame(Math.max(0, f));
  }, []);
  // Próximo: até um quadro depois do fim (vazio, para desenhar o seguinte); depois volta ao 1.
  const nextFrame = useCallback(() => {
    setPlaying(false);
    setFrame((f) => (f >= totalRef.current ? 0 : f + 1));
  }, []);
  const prevFrame = useCallback(() => {
    setPlaying(false);
    setFrame((f) => (f <= 0 ? Math.max(0, totalRef.current - 1) : f - 1));
  }, []);
  const togglePlay = useCallback(() => {
    setPlaying((p) => {
      if (!p) {
        setOpen(false);
        advance3(5);
      }
      return !p;
    });
  }, [advance3]);

  // Tocar: anda pelos quadros no ritmo do projeto, em loop.
  useEffect(() => {
    if (!playing) return;
    let raf = 0;
    let last = performance.now();
    let acc = 0;
    setFrame((f) => (f < totalRef.current ? f : 0));
    const step = 1000 / fps;
    const loop = (now: number) => {
      acc += now - last;
      last = now;
      if (acc >= step) {
        const n = Math.floor(acc / step);
        acc -= n * step;
        setFrame((f) => (f + n) % Math.max(1, totalRef.current));
      }
      raf = requestAnimationFrame(loop);
    };
    raf = requestAnimationFrame(loop);
    return () => cancelAnimationFrame(raf);
  }, [playing, fps]);

  // Guia: com 4 quadros a bolinha já cai.
  useEffect(() => {
    if (total >= 4) advance3(3);
  }, [total, guide3, advance3]);

  const changeFps = (v: Fps) => {
    setFps(v);
    if (doc) saving.current = saving.current.then(() => touchProject(doc.project.id, { fps: v })).catch(() => undefined);
  };
  const changeOnion = (b: number, a: number) => {
    setOnion([b, a]);
    localStorage.setItem(ONION_KEY, JSON.stringify([b, a]));
  };
  const onionNow = useMemo<Onion | null>(() => (playing || (onion[0] === 0 && onion[1] === 0) ? null : { before: onion[0], after: onion[1] }), [playing, onion]);

  // Atalhos de teclado (teclado do tablet ou computador).
  useEffect(() => {
    const key = (e: KeyboardEvent) => {
      const el = e.target as HTMLElement | null;
      if (!e.ctrlKey && !e.metaKey && !el?.closest('input, textarea, button, [role="dialog"]')) {
        if (e.key === ',') return prevFrame();
        if (e.key === '.') return nextFrame();
        if (e.key === ' ') {
          e.preventDefault();
          return togglePlay();
        }
      }
      if (!(e.ctrlKey || e.metaKey) || e.key.toLowerCase() !== 'z') return;
      if (el?.closest('input, textarea')) return;
      e.preventDefault();
      if (e.shiftKey) redo();
      else undo();
    };
    window.addEventListener('keydown', key);
    return () => window.removeEventListener('keydown', key);
  }, [undo, redo, prevFrame, nextFrame, togglePlay]);
  // As miniaturas da primeira vez (depois que a folha montou).
  useEffect(() => {
    if (doc) requestAnimationFrame(() => setThumbRev((r) => r + 1));
  }, [doc]);
  const tree = hist?.tree;
  const swatches = useMemo(() => [...PALETTE, ...tools.recentColors.map((hex) => ({ hex, name: hex.toUpperCase() }))], [tools.recentColors]);

  if (doc === undefined || !tree || !hist) {
    if (doc === null) {
      return (
        <div className="app-main app-safe">
          <div className="app-empty">
            <h1 className="t-headline">Projeto não encontrado</h1>
            <p className="t-body-lg">Ele pode ter sido apagado.</p>
            <Button variant="primary" icon="back" onClick={() => go({ name: 'projetos' }, true)}>Voltar para Projetos</Button>
          </div>
        </div>
      );
    }
    return (
      <div className="app-main app-safe">
        <p className="t-body app-muted">Abrindo o projeto…</p>
      </div>
    );
  }

  const { project } = doc;
  const n = hist.count();
  const kind = BRUSHES[brushId];
  const target = targetOf(tree, selected, tools.tool === 'balde', frame);
  // A trilha da camada selecionada e o desenho do quadro atual nela.
  const trackNode = target ? find(tree, target.track)?.node : undefined;
  const track = trackNode?.type === 'layer' ? trackNode : null;
  const celNow = track ? celAt(track, frame) : null;
  const canEdit = !!track && !track.locked;
  const shownTotal = Math.max(total, frame + 1);
  const cols = Math.max(MIN_COLS, total + 1, frame + 1);

  const frameEdit = (e: FrameEdit | null, guide?: number) => {
    if (!e) return;
    changeTree(e.tree, e.copies);
    setFrame(e.frame);
    if (guide) advance3(guide);
  };
  const needTrack = () => {
    if (!track) toast('Escolha uma camada de desenho no painel de camadas.');
    else if (track.locked) toast(`“${track.name}” está travada. Destrave no painel de camadas para mexer nos quadros dela.`);
    return canEdit && track ? track : null;
  };
  const newFrame = () => {
    const t = needTrack();
    if (t) frameEdit(addCel(tree, t.id, frame, hist.newId()), 1);
  };
  const duplicateFrame = () => {
    const t = needTrack();
    if (t) frameEdit(duplicateCel(tree, t.id, frame, () => hist.newId()), 1);
  };
  const deleteFrame = () => {
    const t = needTrack();
    if (!t) return;
    const e = deleteCel(tree, t.id, frame);
    if (!e) return;
    frameEdit(e);
    toast('Quadro apagado. Toque em desfazer para trazer de volta.');
  };
  const holdFrame = (len: number) => {
    const t = needTrack();
    if (!t) return;
    frameEdit(setHold(tree, t.id, frame, len));
    if (len >= 2) advance3(4);
  };
  const timelineTracks = tracks(tree).map((t) => ({ id: t.id, label: t.name, cells: cells(t, cols), selected: t.id === target?.track }));

  // --- exportar ---------------------------------------------------------------
  const W = project.width;
  const H = project.height;
  const exportSizes = (format: ExportFormat) =>
    [1, 0.5].map((k) => {
      const o = format === 'gif' ? gifSize(W, H, k) : outSize(W, H, k);
      return { value: k, label: `${o.w}×${o.h}` };
    });
  const openExport = () => {
    settle();
    setPlaying(false);
    setOpen(false);
    closeOptions();
    exported.current = null;
    setExp({ format: 'mp4', scale: 1, phase: { kind: 'idle' } });
    void mp4Problem(W, H, fps).then((why) => setExp((x) => (x ? { ...x, mp4: why, format: why ? 'gif' : x.format } : x)));
  };
  const runExport = async () => {
    if (!exp) return;
    const ac = new AbortController();
    exportAbort.current = ac;
    const format = exp.format;
    const frames = total;
    const label = format === 'mp4' ? 'Montando o vídeo' : 'Montando o GIF';
    setExp((x) => x && { ...x, phase: { kind: 'running', done: 0, total: frames, label } });
    await save(false);
    try {
      const job = {
        frames,
        fps,
        width: W,
        height: H,
        scale: exp.scale,
        signal: ac.signal,
        render: (f: number, ctx: CanvasRenderingContext2D, k: number) => surface.current?.renderFrame(f, ctx, k),
        onProgress: (done: number) => setExp((x) => x && { ...x, phase: { kind: 'running', done, total: frames, label } }),
      };
      const bytes = format === 'mp4' ? await exportMp4(job) : await exportGif(job);
      const name = fileName(project.name, format);
      exported.current = { name, bytes, mime: format === 'mp4' ? 'video/mp4' : 'image/gif' };
      setExp((x) => x && { ...x, phase: { kind: 'done', name } });
    } catch (e) {
      setExp((x) => x && { ...x, phase: { kind: 'idle' } });
      if (!(e instanceof Cancelled)) toast(e instanceof Error && e.message ? e.message : 'Não deu para exportar. Tente o GIF ou a metade do tamanho.');
    } finally {
      exportAbort.current = null;
    }
  };
  const saveExport = async () => {
    const f = exported.current;
    if (!f) return;
    try {
      if (await saveToGallery(f.name, f.bytes, f.mime)) {
        toast(`Salvo na galeria, na pasta Animô (${f.mime === 'video/mp4' ? 'Filmes' : 'Imagens'}).`);
        advance3(6);
        setExp(null);
      } else toast('Não deu para salvar na galeria. Use Compartilhar e escolha onde guardar.');
    } catch {
      toast('Não deu para salvar na galeria. Use Compartilhar e escolha onde guardar.');
    }
  };
  const shareExport = async () => {
    const f = exported.current;
    if (!f) return;
    try {
      await shareFile(f.name, f.bytes, f.mime, 'Animação do Animô');
      advance3(6);
    } catch {
      // fechou o Compartilhar sem escolher: nada a fazer
    }
  };
  const popover =
    open &&
    (tools.tool === 'balde' ? (
      <BucketOptions
        className="app-brush-pop"
        style={focus ? popoverNearBar(bar) : undefined}
        values={tools.bucket}
        onChange={(v) => updateTools((t) => ({ ...t, bucket: sanitizeBucket(v) }))}
        leak={leak}
        colors={swatches}
        color={tools.color}
        onColor={setColor}
        onClose={() => setOpen(false)}
      />
    ) : (
      <BrushSettings
        className="app-brush-pop"
        style={focus ? popoverNearBar(bar) : undefined}
        title={tools.tool === 'pincel' ? 'Pincel' : kind.label}
        values={tools.settings[brushId]}
        onChange={setValues}
        sizeRange={kind.sizeRange}
        erase={kind.erase}
        kind={tools.tool === 'pincel' ? tools.paintBrush : undefined}
        onKind={(k) => updateTools((t) => ({ ...t, paintBrush: k }))}
        preview={<BrushPreview engine={doc.engine} id={brushId} values={tools.settings[brushId]} color={tools.color} />}
        colors={swatches}
        color={tools.color}
        onColor={setColor}
        onClose={() => setOpen(false)}
      />
    ));

  const optNode = options === null ? null : find(tree, options);
  const optionsPop = optNode && (
    <LayerOptions
      className="app-layer-pop"
      kind={optNode.node.type}
      name={optNode.node.name}
      opacity={optNode.node.opacity}
      hasColor={optNode.node.type === 'layer' && !!optNode.node.color}
      clip={optNode.node.type === 'layer' && optNode.node.clip}
      locked={optNode.node.type === 'layer' && optNode.node.locked}
      canUp={optNode.index > 0}
      canDown={optNode.index < optNode.list.length - 1}
      onName={(name) => changeTree(update(tree, optNode.node.id, { name }))}
      onOpacity={(v) => quietTree(update(tree, optNode.node.id, { opacity: optNode.node.type === 'ref' ? Math.min(REF_MAX, Math.max(REF_MIN, v)) : v }))}
      onColor={(on) => {
        const nd = optNode.node;
        if (nd.type !== 'layer') return;
        if (on) changeTree(update(tree, nd.id, { color: { id: hist.newId(), visible: true } }));
        else {
          if (selected === nd.color?.id) setSelected(nd.id);
          changeTree(update(tree, nd.id, { color: undefined }));
        }
      }}
      onClip={(clip) => changeTree(update(tree, optNode.node.id, { clip }))}
      onLock={(locked) => changeTree(update(tree, optNode.node.id, { locked }))}
      onDuplicate={
        optNode.node.type === 'ref'
          ? undefined
          : () => {
              const d = duplicate(tree, optNode.node.id, hist.newId());
              if (!d) return;
              hist.reserve(d.next);
              changeTree(d.tree, d.copies);
              setOptions(d.id);
              if (optNode.node.type === 'layer') setSelected(d.id);
            }
      }
      onUp={() => changeTree(shift(tree, optNode.node.id, -1))}
      onDown={() => changeTree(shift(tree, optNode.node.id, 1))}
      onDelete={() => {
        const what = optNode.node.type === 'group' ? 'Pasta apagada' : optNode.node.type === 'ref' ? 'Personagem original tirado' : 'Camada apagada';
        setOptions(null);
        changeTree(remove(tree, optNode.node.id));
        toast(`${what}. Toque em desfazer para trazer de volta.`);
      }}
      onImage={() => void chooseRef()}
      onClose={closeOptions}
    />
  );

  return (
    <div className={`app-editor ${focus ? 'is-full' : 'app-safe'}`}>
      <header className="app-topbar">
        <div className="left">
          <Button variant="plain" icon="back" iconOnly label="Voltar para Projetos" onClick={() => void leave()} />
          <span className="t-title-sm title">{project.name}</span>
        </div>
        <ModeTabs value={step} onChange={setStep} available={['Desenhar']} />
        <div className="right">
          <Button variant="plain" icon="undo" iconOnly label="Desfazer" disabled={!hist.canUndo} onClick={undo} />
          <Button variant="plain" icon="redo" iconOnly label="Refazer" disabled={!hist.canRedo} onClick={redo} />
          <Button variant="secondary" icon="film" onClick={openExport}>Exportar</Button>
          <Button variant="plain" className="app-zoom am-num" label="Ajustar a folha à tela" title="Ajustar a folha à tela" onClick={() => surface.current?.fit()}>
            {Math.round(scale * 100)}%
          </Button>
          <Button variant="secondary" icon="fullscreen" iconOnly label="Modo foco" onClick={enterFocus} />
        </div>
      </header>
      <div className="app-body">
        <ToolRail
          tools={TOOLS}
          active={tools.tool}
          onSelect={selectTool}
          divideAfter={5}
          footer={
            <>
              <span className="app-rail-divider" role="separator" />
              <ColorTool color={tools.color} name={colorName(tools.color)} onClick={openColors} />
            </>
          }
        />
        <div className="app-center">
        <main className="app-stage" aria-label="Palco">
          <Surface
            ref={surface}
            engine={doc.engine}
            scene={doc.scene}
            tree={tree}
            frame={frame}
            onion={onionNow}
            selected={selected}
            refImage={refImg}
            getTool={getTool}
            prepare={prepare}
            fingerDraws={fingerDraws(input)}
            onPen={onPen}
            onStroke={onStroke}
            onFill={onFill}
            onBlocked={onBlocked}
            onUndo={undo}
            onRedo={redo}
            onView={onView}
            onInteract={onInteract}
            latency={input.latency}
          />
          {!focus && (
            <div className="app-stage-chips">
              <OnionSkin before={onion[0]} after={onion[1]} onChange={changeOnion} />
            </div>
          )}
          {popover}
          {optionsPop}
          {focus && (
            <FocusBar
              tools={FOCUS_TOOLS}
              active={tools.tool}
              onTool={selectTool}
              color={tools.color}
              colorName={colorName(tools.color)}
              onColor={openColors}
              onUndo={undo}
              onRedo={redo}
              canUndo={hist.canUndo}
              canRedo={hist.canRedo}
              onExit={exitFocus}
              frames={{ label: `${frame + 1}/${shownTotal}`, onPrev: prevFrame, onNext: nextFrame }}
              pos={bar}
              onMove={(p) => {
                setBar(p);
                localStorage.setItem(BAR_KEY, JSON.stringify(p));
              }}
            />
          )}
        </main>
        {!focus && (
          <section className="app-timeline" aria-label="Linha do tempo">
            <FrameControls
              frame={frame}
              total={shownTotal}
              time={seconds(frame, fps)}
              playing={playing}
              onPrev={prevFrame}
              onPlay={togglePlay}
              onNext={nextFrame}
              onNew={newFrame}
              onDuplicate={celNow ? duplicateFrame : undefined}
              onDelete={deleteFrame}
              hold={celNow?.len}
              onHold={holdFrame}
              fps={fps}
              onFps={changeFps}
              disabled={!canEdit}
            />
            <Timeline
              tracks={timelineTracks}
              count={cols}
              current={frame}
              onFrame={(f) => {
                setPlaying(false);
                goFrame(f);
              }}
              onTrack={(tid) => {
                closeOptions();
                setSelected(Number(tid));
              }}
            />
            {guide3 < 6 && <TimelineLegend />}
          </section>
        )}
        </div>
        <aside className="app-panel" aria-label="Painel">
          <Guide
            f1={guide1}
            f2={guide2}
            f3={guide3}
            frames={total}
            onNewFrame={newFrame}
            onPlay={togglePlay}
            onExport={openExport}
            strokes={n}
            onSettings={() => {
              setOpen(true);
              advance1(2);
            }}
            onFocus={enterFocus}
            onBucket={() => selectTool('balde')}
            onLayer={addLayer}
            onRef={() => void chooseRef()}
          />
          <section className="am-stack">
            <h2 className="t-title-sm">Camadas</h2>
            <LayerPanel
              tree={tree}
              frame={pf}
              selected={selected}
              active={target ? (target.isColor ? (track?.color?.id ?? null) : target.track) : null}
              counts={counts}
              rev={thumbRev}
              paintThumb={paintThumb}
              onSelect={(lid) => {
                closeOptions();
                setSelected(lid);
              }}
              onTree={(t) => changeTree(t)}
              onTreeQuiet={(t) => quietTree(t, false)}
              onMore={(lid) => {
                setOpen(false);
                settle();
                setOptions((o) => (o === lid ? null : lid));
              }}
              onColorVisible={(cid, v) => changeTree(setColorVisible(tree, cid, v))}
            />
            <div className="app-layer-add">
              <Button variant="secondary" icon="plus" onClick={addLayer}>Camada</Button>
              <Button variant="secondary" icon="folder" onClick={addGroup}>Pasta</Button>
              {!hasRef(tree) && (
                <Button variant="secondary" icon="image" onClick={() => void chooseRef()}>Original</Button>
              )}
            </div>
          </section>
          <section className="am-stack">
            <h2 className="t-title-sm">Gestos</h2>
            <dl className="app-gestures t-body-sm">
              <dt>Dois dedos</dt>
              <dd>movem, giram e dão zoom</dd>
              <dt>Toque com dois dedos</dt>
              <dd>desfaz</dd>
              <dt>Toque com três dedos</dt>
              <dd>refaz</dd>
              <dt>Botão da S Pen</dt>
              <dd>apaga enquanto aperta</dd>
              <dt>Balde</dt>
              <dd>segure para ver a área, solte para pintar</dd>
            </dl>
          </section>
        </aside>
      </div>
      {exp && (
        <ExportDialog
          format={exp.format}
          onFormat={(format) => setExp({ ...exp, format })}
          mp4Reason={exp.mp4}
          sizes={exportSizes(exp.format)}
          size={exp.scale}
          onSize={(scale) => setExp({ ...exp, scale })}
          phase={exp.phase}
          onExport={() => void runExport()}
          onCancel={() => exportAbort.current?.abort()}
          onSave={() => void saveExport()}
          onShare={() => void shareExport()}
          onClose={() => setExp(null)}
        />
      )}
    </div>
  );
}

function Guide({
  f1,
  f2,
  f3,
  frames,
  onNewFrame,
  onPlay,
  onExport,
  strokes,
  onSettings,
  onFocus,
  onBucket,
  onLayer,
  onRef,
}: {
  f1: number;
  f2: number;
  f3: number;
  frames: number;
  onNewFrame: () => void;
  onPlay: () => void;
  onExport: () => void;
  strokes: number;
  onSettings: () => void;
  onFocus: () => void;
  onBucket: () => void;
  onLayer: () => void;
  onRef: () => void;
}) {
  const full = { width: '100%' };
  if (f1 < 1 && strokes === 0) {
    return (
      <GuideCard
        step={1}
        of={3}
        title="Faça o primeiro traço"
        text="Risque com a S Pen. Aperte mais para o traço engrossar e menos para afinar. Dois dedos movem a folha; um toque com dois dedos desfaz."
      />
    );
  }
  if (f1 < 2) {
    return (
      <GuideCard
        step={2}
        of={3}
        title="Deixe o traço do seu jeito"
        text="Toque de novo no lápis para abrir os ajustes. A suavização segura o traço: mais firme fica mais liso, mais solta responde mais rápido."
        action={<Button variant="primary" icon="pencil" onClick={onSettings} style={full}>Abrir os ajustes</Button>}
      />
    );
  }
  if (f1 < 3) {
    return (
      <GuideCard
        step={3}
        of={3}
        title="Desenhe no modo foco"
        text="A tela inteira vira folha. A barra flutuante tem só o essencial e dá para arrastar para qualquer canto."
        action={<Button variant="primary" icon="fullscreen" onClick={onFocus} style={full}>Entrar no modo foco</Button>}
      />
    );
  }
  if (f2 < 1) {
    return (
      <GuideCard
        step={1}
        of={3}
        title="Pinte com o balde"
        text="Escolha o balde e encoste dentro de um contorno: a área aparece antes de soltar. Se a cor vazar por uma falha na linha, toque de novo no balde e aumente “Fechar falhas”."
        action={<Button variant="primary" icon="bucket" onClick={onBucket} style={full}>Usar o balde</Button>}
      />
    );
  }
  if (f2 < 2) {
    return (
      <GuideCard
        step={2}
        of={3}
        title="Uma parte em cada camada"
        text="Cabeça, corpo e braços em camadas separadas ficam fáceis de mexer depois. A camada nova entra acima da selecionada; arraste pela alça para mudar a ordem ou pôr numa pasta."
        action={<Button variant="primary" icon="plus" onClick={onLayer} style={full}>Nova camada</Button>}
      />
    );
  }
  if (f2 < 3) {
    return (
      <GuideCard
        step={3}
        of={3}
        title="Traga o personagem original"
        text="Escolha a imagem do personagem: ela fica por cima de tudo, clarinha (40%) e travada. Você desenha nas camadas de baixo e confere com o original sem riscar nele."
        action={<Button variant="primary" icon="image" onClick={onRef} style={full}>Escolher a imagem</Button>}
      />
    );
  }
  // Fase 3: a primeira animação, uma bolinha que cai.
  const steps: { title: string; text: string; action?: ReactNode }[] = [
    {
      title: 'Sua primeira animação',
      text: 'Agora a folha anima. Desenhe uma bolinha no alto da folha: esse é o quadro 1. Depois toque em “Quadro novo”, embaixo do palco.',
      action: <Button variant="primary" icon="plus" onClick={onNewFrame} style={full}>Quadro novo</Button>,
    },
    {
      title: 'Desenhe o quadro 2',
      text: 'O quadro anterior aparece em laranja por baixo (é o onion skin). Desenhe a bolinha um pouco mais para baixo, seguindo o laranja.',
    },
    {
      title: 'Faça mais quadros',
      text: `Repita até a bolinha chegar no chão: “Quadro novo” e desenhe. Com 4 quadros ela já cai (agora: ${Math.min(frames, 4)} de 4).`,
      action: <Button variant="primary" icon="plus" onClick={onNewFrame} style={full}>Quadro novo</Button>,
    },
    {
      title: 'Segure um quadro',
      text: 'Na hora em que a bolinha bate no chão, ela pode ficar mais tempo. Em “Segura”, toque no + para o desenho ficar 2 quadros na tela.',
    },
    {
      title: 'Veja a animação',
      text: 'Toque em Tocar: ela repete sozinha. 12 fps fica mais solto, 24 fps mais macio. Arrastar na fila de números passa os quadros na mão.',
      action: <Button variant="primary" icon="play" onClick={onPlay} style={full}>Tocar</Button>,
    },
    {
      title: 'Leve para a galeria',
      text: 'Exportar transforma a animação em vídeo MP4 ou GIF, aqui no tablet, sem internet. O personagem original e o onion skin não entram.',
      action: <Button variant="primary" icon="film" onClick={onExport} style={full}>Exportar</Button>,
    },
  ];
  if (f3 < steps.length) {
    const st = steps[f3];
    return <GuideCard step={f3 + 1} of={steps.length} title={st.title} text={st.text} action={st.action} />;
  }
  return (
    <GuideCard
      step={6}
      of={6}
      title="Tudo pronto"
      text="O projeto se salva sozinho no tablet. Para guardar uma cópia ou levar para outro aparelho, use “Exportar .animo” nas opções do projeto."
    />
  );
}

/** Popover do pincel no modo foco: do lado da barra que tem mais espaço. */
function popoverNearBar(bar: BarPos): CSSProperties {
  const s: CSSProperties = { position: 'absolute', zIndex: 30, maxHeight: 'calc(100% - 32px)', overflowY: 'auto' };
  if (bar.x < 0.12) return { ...s, left: 80, top: `clamp(16px, calc(${bar.y * 100}% - 200px), calc(100% - 480px))` };
  if (bar.x > 0.88) return { ...s, right: 80, top: `clamp(16px, calc(${bar.y * 100}% - 200px), calc(100% - 480px))` };
  const left = `clamp(16px, calc(${bar.x * 100}% - 160px), calc(100% - 336px))`;
  return bar.y > 0.5 ? { ...s, left, bottom: `calc(${(1 - bar.y) * 100}% + 40px)` } : { ...s, left, top: `calc(${bar.y * 100}% + 40px)` };
}

/** Prévia de verdade: o próprio motor desenha uma curva com o pincel. */
function BrushPreview({ engine, id, values, color }: { engine: Engine; id: BrushId; values: BrushValues; color: string }) {
  const cv = useRef<HTMLCanvasElement>(null);
  const W = 264;
  const H = 52;
  const [sc, setSc] = useState<Scene | null>(null);
  useEffect(() => {
    const x = new engine.Scene(W, H);
    x.add_layer(1);
    setSc(x);
    return () => x.free();
  }, [engine]);
  useEffect(() => {
    if (!sc) return;
    const flat = (bid: BrushId, v: BrushValues) => {
      const p = engineParams(bid, v, 1);
      p[5] = 0; // sem corda: a prévia é desenhada de uma vez
      return Float32Array.from(p);
    };
    const shown = { ...values, size: Math.min(values.size, 30) };
    const pts: number[] = [];
    for (let i = 0; i <= 80; i++) {
      const t = i / 80;
      const pressure = t < 0.5 ? 0.15 + t * 1.7 : 1 - (t - 0.5) * 1.2;
      pts.push(16 + t * (W - 32), H / 2 + Math.sin(t * Math.PI * 2) * (H / 2 - 8 - shown.size / 4), pressure);
    }
    sc.clear_layer(1);
    const draw = (...a: Parameters<Scene['draw_stroke']>) => sc.drop_record(sc.draw_stroke(...a));
    const [r, g, b] = hexToRgb(color);
    if (BRUSHES[id].erase) {
      // Borracha: pinta uma faixa e apaga por cima, para ver o tamanho.
      const band = Float32Array.from([10, H / 2, 1, W - 10, H / 2, 1]);
      const [gr, gg, gb] = hexToRgb(tokenColors.light['line-strong']);
      draw(1, gr, gg, gb, false, flat('caneta', { ...shown, size: 30, opacity: 0.35, taper: false }), band);
      draw(1, 0, 0, 0, true, flat(id, shown), Float32Array.from(pts));
    } else {
      draw(1, r, g, b, false, flat(id, shown), Float32Array.from(pts));
    }
    sc.take_dirty();
    const px = layerPixels(engine, sc, 1);
    const ctx = cv.current?.getContext('2d');
    if (px) ctx?.putImageData(new ImageData(px.slice(), W, H), 0, 0);
  }, [sc, engine, id, values, color]);
  return <canvas ref={cv} width={W} height={H} style={{ width: W, height: H, maxWidth: '100%' }} aria-label="Prévia do traço" role="img" />;
}
