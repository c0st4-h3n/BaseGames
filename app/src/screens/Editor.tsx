// Editor, versão 0.7: o personagem fala. A etapa Rosto guia as 8 bocas e as
// expressões, grava a voz e ajusta as bocas sozinha; o vídeo sai com som.
// Da 0.6 vêm os ossos: a etapa Esqueleto acha as
// juntas no desenho e testa as dobras; a etapa Animar grava poses e gera o
// meio. Da 0.5 vêm as partes: "Monte seu personagem"
// cria uma camada para cada parte; o Laço separa as partes de um desenho
// pronto (e sugere completar a linha que ficou aberta); o Mover gira cada
// parte no ponto de giro dela. Quadros, onion skin e exportar vêm da 0.4.
import { useCallback, useEffect, useMemo, useRef, useState, type CSSProperties, type ReactNode } from 'react';
import { getProject, touchProject, type Fps, type Project } from '../lib/projects';
import { go } from '../lib/router';
import { useBackHandler } from '../lib/back';
import { useFullscreen } from '../lib/fullscreen';
import { layerPixels, loadEngine, type Engine, type Scene } from '../lib/engine';
import { History, type Done } from '../lib/history';
import { GUIDE_ORDER, PARTS, autoPivot, applyMatrix, guidedTree, partLayers, withArticle, type Box, type PartId } from '../lib/parts';
import { loadOps, purgeLayers, saveOps, type PutOp } from '../lib/ops';
import {
  REF_MAX,
  REF_MIN,
  allIds,
  addLook,
  celAt,
  celShown,
  colorLook,
  defaultTree,
  drawLayer,
  dropLook,
  duplicate,
  engineIds,
  find,
  findFace,
  findRig,
  firstDrawLayer,
  group,
  hasRef,
  insert,
  insertNear,
  ownerOfColor,
  refLayer,
  rigLayer,
  remove,
  sanitizeTree,
  setColorVisible,
  shift,
  stageOf,
  targetOf,
  update,
  walk,
  type DrawLayer,
  type LayerId,
  type Node,
  type Tree,
} from '../lib/layers';
import { MOOD_PARTS, TICKS, faceLayer, loudAt, mouthAt, moodAt, moodUses, moveEdge, moveVoice, paintBlocks, ratio, runsOf, withNod, type FaceLayer, type Letter, type LookKey, type MoodId } from '../lib/face';
import type { MouthId } from '../lib/lipsync';
import { defaultBox, polygonRuns, sketch, type Sketch } from '../lib/suggest';
import { RATE, loadTake } from '../lib/voice';
import { lineNear, planTween, setLink, steps, tweenAt, unsure, type Ease, type Line, type Link, type Tween, type TweenArea } from '../lib/inbetween';
import { addCel, cells, celHere, colorHere, deleteCel, duplicateCel, frameCount, ownCel, placeTween, roomBetween, seconds, rigCells, setHold, tracks, tweenEnds, type FrameEdit } from '../lib/timeline';
import { Cancelled, exportGif, gifSize, exportMp4, fileName, hasSound, mp4Problem, outSize, saveToGallery } from '../lib/exporter';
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
import { FacePanel, LookThumb, type FaceDraw, type PartState, type Pick } from '../editor/FacePanel';
import { useVoice } from '../editor/useVoice';
import { FACES, MOUTHS, lookName, type Mood } from '../ui/face';
import { Surface, type FaceNowProps, type FillDone, type Marks, type MoveMode, type Onion, type RefImage, type StrokeDone, type RigMode, type RigView, type SurfaceHandle, type ToolNow, type TweenView } from '../editor/Surface';
import { REST_POSE, RIGS, addPose, facingOf, flip, gapAfter, isRest, limbOf, mix, poseAt, poseKeyAt, removeKey, setGap, setKey, type JointId, type Pose, type Rest, type RigKind, type Facing, type View as Seen } from '../lib/rig';
import { bindings } from '../lib/rigtree';
import { buildRig } from '../editor/buildRig';
import { MotionPanel, type MotionOptions } from '../editor/MotionPanel';
import { PosePanel, SkeletonPanel } from '../editor/RigPanel';
import { MAX_BETWEEN, TweenPanel, pairList, resolvePick, type PairPick } from '../editor/TweenPanel';
import { applyMotion, canTravel, motionsOf, previewMotion, testsOf, viewTestPose } from '../lib/motion';
import { PoseCards, PropertyList, VIEW_NAMES } from '../ui/rig';
import type { Pt } from '../lib/view';
import { LayerPanel, type Counts } from '../editor/LayerPanel';
import { Button, ModeTabs, Segmented, Toggle, ToolRail, type Step, type Tool } from '../ui/controls';
import { PartPicker, SelectionBar } from '../ui/parts';
import { Dialog } from '../ui/navigation';
import { DoubtChip, ExportDialog, FrameControls, GuideCard, OnionSkin, Timeline, TimelineLegend, type Lane, type ExportFormat, type ExportPhase } from '../ui/animation';
import { BucketOptions, LayerOptions } from '../ui/layers';
import { BrushSettings, ColorTool, FocusBar, type BarPos } from '../ui/drawing';

type PaintTool = ToolState['tool'];

const TOOLS: Tool[] = [
  { id: 'lapis', icon: 'pencil', label: 'Lápis' },
  { id: 'pincel', icon: 'brush', label: 'Pincel' },
  { id: 'borracha', icon: 'eraser', label: 'Borracha' },
  { id: 'balde', icon: 'bucket', label: 'Balde' },
  { id: 'laco', icon: 'lasso', label: 'Laço' },
  { id: 'mover', icon: 'move', label: 'Mover' },
  { id: 'esqueleto', icon: 'bone', label: 'Esqueleto' },
  { id: 'rosto', icon: 'face', label: 'Rosto' },
];
const FOCUS_TOOLS = TOOLS.slice(0, 4);

const RIG_TOOLS: Record<'Esqueleto' | 'Animar', { id: RigMode; icon: Tool['icon']; label: string }[]> = {
  Esqueleto: [
    { id: 'juntas', icon: 'pointer', label: 'Ajustar juntas' },
    { id: 'esqueleto', icon: 'move', label: 'Mover o esqueleto' },
  ],
  Animar: [
    { id: 'posar', icon: 'pointer', label: 'Posar' },
    { id: 'corpo', icon: 'move', label: 'Mover o corpo' },
  ],
};
/** Quanto leva para ir de uma pose de teste para outra. */
const TEST_MS = 320;

const GUIDE_F1 = 'animo.guia.f1';
const GUIDE_F2 = 'animo.guia.f2';
const GUIDE_F3 = 'animo.guia.f3';
const GUIDE_F4 = 'animo.guia.f4';
const GUIDE_F5 = 'animo.guia.f5';
const GUIDE_F6 = 'animo.guia.f6';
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

/** O que o Editor está fazendo com a folha: pintar (lápis, pincel, borracha, balde), Laço ou Mover. */
type Mode = 'paint' | 'laco' | 'mover';

interface SelState {
  /** Muda a cada mudança (para a folha repintar a seleção). */
  rev: number;
  pieces: number;
  doubts: { x: number; y: number; label: number }[];
}

/** Sugestão do Animô: a linha que foi junto com a parte e fechava a camada de origem. */
interface Suggest {
  layer: LayerId;
  text: string;
  x: number;
  y: number;
  w: number;
  h: number;
  px: Uint8Array;
  runs: Uint32Array;
}

const NO_TWEEN: Tween = { a: { lines: [], areas: [], stamps: [] }, b: { lines: [], areas: [], stamps: [] }, pairs: [], loneA: [], loneB: [], moves: [], areas: [] };

/** Pixels colados já girados e movidos por `m`, cortados na folha. */
function bakeStamp(op: PutOp, m: number[], W: number, H: number): Omit<PutOp, 'kind' | 'seq'> | null {
  const xs = [op.x, op.x + op.w].flatMap((x) => [op.y, op.y + op.h].map((y) => applyMatrix(m, { x, y })));
  const x = Math.max(0, Math.floor(Math.min(...xs.map((p) => p.x))));
  const y = Math.max(0, Math.floor(Math.min(...xs.map((p) => p.y))));
  const w = Math.min(W, Math.ceil(Math.max(...xs.map((p) => p.x)))) - x;
  const h = Math.min(H, Math.ceil(Math.max(...xs.map((p) => p.y)))) - y;
  if (w <= 0 || h <= 0) return null;
  const canvas = (cw: number, ch: number) => Object.assign(document.createElement('canvas'), { width: cw, height: ch }).getContext('2d')!;
  const from = canvas(op.w, op.h);
  from.putImageData(new ImageData(new Uint8ClampedArray(op.px), op.w, op.h), 0, 0);
  const to = canvas(w, h);
  to.imageSmoothingQuality = 'high';
  to.setTransform(m[0], m[1], m[2], m[3], m[4] - x, m[5] - y);
  to.drawImage(from.canvas, op.x, op.y);
  return { x, y, w, h, px: new Uint8Array(to.getImageData(0, 0, w, h).data.buffer) };
}

const cap = (t: string) => t.charAt(0).toUpperCase() + t.slice(1);

/** Retângulo [x, y, w, h] do motor → Box (null se vazio). */
const box = (b: Int32Array): Box | null => (b.length === 4 ? { x: b[0], y: b[1], w: b[2], h: b[3] } : null);
const union = (a: Box | null, b: Box | null): Box | null => {
  if (!a || !b) return a ?? b;
  const x = Math.min(a.x, b.x);
  const y = Math.min(a.y, b.y);
  return { x, y, w: Math.max(a.x + a.w, b.x + b.w) - x, h: Math.max(a.y + a.h, b.y + b.h) - y };
};

/** "Gerar o meio" aberto: entre quais desenhos, os ajustes e o que a folha mostra. */
interface Tweening {
  track: LayerId;
  a: LayerId;
  b: LayerId;
  links: Link[];
  /** Pares em dúvida que a pessoa confirmou ("a|b"). */
  ok: string[];
  n: number;
  ease: Ease;
  pick: PairPick | null;
  /** Esperando o toque no par certo. */
  swap: boolean;
  /** 0..100 */
  at: number;
  playing: boolean;
  done: boolean;
}

interface Exporting {
  format: ExportFormat;
  scale: number;
  phase: ExportPhase;
  mp4?: string;
  voice?: boolean;
}

/** A camada do motor é de uma parte do personagem (linha ou cor de algum desenho dela)? */
function isPartLayer(tree: Tree, engineId: LayerId): boolean {
  let yes = false;
  walk(tree, (x) => {
    if (x.type === 'layer' && x.part && engineIds(x).includes(engineId)) yes = true;
  });
  return yes;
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
  const [guide4, setGuide4] = useState(() => Number(localStorage.getItem(GUIDE_F4)) || 0);
  const [guide5, setGuide5] = useState(() => Number(localStorage.getItem(GUIDE_F5)) || 0);
  const [guide6, setGuide6] = useState(() => Number(localStorage.getItem(GUIDE_F6)) || 0);
  /** Etapa Rosto: a boca ou a expressão que está sendo desenhada (null: vendo a animação). */
  const [faceDraw, setFaceDraw] = useState<FaceDraw | null>(null);
  /** Trecho escolhido nas trilhas Boca e Expressão. */
  const [picked, setPick] = useState<Pick | null>(null);
  /** O rosto de antes de arrastar a ponta de um trecho. */
  const edgeFrom = useRef<{ face: FaceLayer; pick: Pick } | null>(null);
  /** Dizendo qual camada é a boca. */
  const [asking, setAsking] = useState(false);
  const kept = useRef(new Map<string, { deps: unknown[]; value: unknown }>());
  const sketchCache = useRef<{ key: string; sketch: Sketch | null }>({ key: '', sketch: null });
  const [rigMode, setRigMode] = useState<RigMode>('juntas');
  const [rigKind, setRigKind] = useState<RigKind>('bipede');
  /** Vista escolhida antes de montar o esqueleto (null: o Animô descobre). */
  const [saidView, setSaidView] = useState<Seen | null>(null);
  const [animTab, setAnimTab] = useState<'movimentos' | 'poses'>('movimentos');
  /** Movimento pronto escolhido; `on`: a prévia está rodando no palco. */
  const [moving, setMoving] = useState<{ id: string; on: boolean } | null>(null);
  const [motionOpts, setMotionOpts] = useState<MotionOptions>({ times: 2, travel: false, from: 'aqui' });
  const [previewAt, setPreviewAt] = useState(0);
  const previewOn = useRef(false);
  const [joint, setJoint] = useState<JointId | null>(null);
  const [mirror, setMirror] = useState(false);
  const [pin, setPin] = useState(true);
  const [mesh, setMesh] = useState(false);
  /** Pose do "Teste o esqueleto" (não entra na animação). */
  const [test, setTest] = useState<{ id: string; pose: Pose; moving?: boolean } | null>(null);
  const testRaf = useRef(0);
  /** Trocar o tipo com poses gravadas: pergunta antes. */
  const [askKind, setAskKind] = useState<RigKind | null>(null);
  /** Escolhendo com que parte a camada anda. */
  const [binding, setBinding] = useState<LayerId | null>(null);
  const [tweening, setTweening] = useState<Tweening | null>(null);
  /** Quadro da prévia do meio (0: o primeiro desenho). */
  const [tweenStep, setTweenStep] = useState(0);
  const tweenPick = useRef(false);
  tweenPick.current = !!tweening && !tweening.done;
  const [mode, setMode] = useState<Mode>('paint');
  const [moveMode, setMoveMode] = useState<MoveMode>('girar');
  const [sel, setSel] = useState<SelState | null>(null);
  const [suggest, setSuggest] = useState<Suggest | null>(null);
  const [picking, setPicking] = useState(false);
  const [guided, setGuided] = useState(false);
  const selKey = useRef('');
  /** Retângulo do desenho de cada camada do motor, até a próxima operação nela. */
  const boundsCache = useRef(new Map<LayerId, { len: number; last: unknown; b: Box | null }>());
  const selRev = useRef(0);
  const doubtAt = useRef(0);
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

  // O guia das partes: fazer um passo mais à frente (separar sem ter tocado no
  // botão do guia) conta os anteriores. Só anda depois do guia da animação.
  const guide3Ref = useRef(guide3);
  guide3Ref.current = guide3;
  const advance4 = useCallback((to: number) => {
    if (guide3Ref.current < 6) return;
    setGuide4((g) => {
      if (g >= to) return g;
      localStorage.setItem(GUIDE_F4, String(to));
      return to;
    });
  }, []);

  const advance5 = useCallback((to: number) => {
    setGuide5((g) => {
      if (g >= to) return g;
      localStorage.setItem(GUIDE_F5, String(to));
      return to;
    });
  }, []);

  const advance6 = useCallback((to: number) => {
    setGuide6((g) => {
      if (g >= to) return g;
      localStorage.setItem(GUIDE_F6, String(to));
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

  // --- rosto (Fase 6): o que a folha mostra ------------------------------------
  // Desenhando uma boca ou expressão, a camada mostra só ela. Em Desenhar o
  // personagem fica como foi desenhado; tocando e em Animar, vale o quadro.
  const drawTrack = step === 'Rosto' && faceDraw && hist ? (partLayers(hist.tree).get(faceDraw.part)?.id ?? null) : null;
  const drawKey = drawTrack === null || !faceDraw ? null : faceDraw.key;
  const faceNow = useMemo<FaceNowProps>(() => {
    if (playing) return { fps };
    if (step === 'Rosto') return drawTrack === null ? { fps } : { fps, track: drawTrack, look: drawKey === 'X' || drawKey === 'neutro' ? null : drawKey };
    return step === 'Animar' ? { fps } : { fps, look: null };
  }, [playing, fps, step, drawTrack, drawKey]);
  const faceNowRef = useRef(faceNow);
  faceNowRef.current = faceNow;

  const voice = useVoice({
    project: doc?.project ?? null,
    face: hist ? findFace(hist.tree) : null,
    playing,
    persist: (patch) => {
      if (doc) saving.current = saving.current.then(() => touchProject(doc.project.id, patch)).catch(() => toast('Não deu para guardar a voz. Veja se o tablet tem espaço.'));
    },
    onVoice: (v, mouths) => {
      editFace((f) => ({ ...f, visible: true, voice: v, mouths }));
      setPick(null);
      setFaceDraw(null);
      setFrame(Math.floor((hist ? (findFace(hist.tree)?.start ?? 0) : 0) / ratio(fps)));
      advance6(4);
      toast(`Voz de ${(Math.round(v.dur * 10) / 10).toString().replace('.', ',')} s pronta. Toque em Tocar para ver ele falar.`);
    },
    onMouths: (text, mouths) => {
      setPick(null);
      editFace((f) => (f.voice ? { ...f, voice: { ...f.voice, text: text || undefined }, mouths } : f));
    },
    onNote: toast,
  });

  /** Muda o nó Rosto (cria, se ainda não tem). */
  const editFace = (fn: (f: FaceLayer) => FaceLayer, quiet = false) => {
    if (!hist) return;
    const cur = findFace(hist.tree);
    const t = cur ? update<FaceLayer>(hist.tree, cur.id, fn(cur)) : insert(hist.tree, fn(faceLayer(hist.newId())), null, hist.tree[0]?.type === 'ref' ? 1 : 0);
    if (quiet) quietTree(t);
    else changeTree(t);
  };

  // Antes de pintar: desenhar num quadro vazio cria o desenho ali; o balde numa
  // camada sem cor cria a camada de cor por baixo (a linha fica limpa). Entra
  // no desfazer junto com o traço.
  const prepare = useCallback(
    (kind: 'stroke' | 'fill'): Tree | void => {
      if (!hist) return;
      const f = frameRef.current;
      const now = faceNowRef.current;
      const t = targetOf(hist.tree, selected, kind === 'fill', f, stageOf(hist.tree, now.fps, now));
      if (!t || t.locked || !t.visible) return;
      let tree = hist.tree;
      const look = t.cel?.look ?? (now.track === t.track ? now.look : undefined);
      // Mexer num quadro gerado: ele vira um desenho da pessoa.
      if (t.cel) tree = ownCel(tree, t.cel.id);
      if (!t.cel) tree = look ? addLook(tree, t.track, look, hist.newId()) : (celHere(tree, t.track, f, hist.newId()) ?? tree);
      const found = find(tree, t.track);
      if (!found || found.node.type !== 'layer') return;
      const node: DrawLayer = found.node;
      let made = false;
      // O desenho pode estar na tela por causa das poses: a cor vai no quadro dele.
      const at = t.cel?.at ?? f;
      const paint = (cid: LayerId) => {
        tree = look ? colorLook(tree, t.track, look, cid) : (colorHere(tree, t.track, at, cid) ?? tree);
      };
      if (kind === 'fill' && !node.color) {
        const cid = hist.newId();
        tree = update(tree, t.track, { color: { id: cid, visible: true } });
        paint(cid);
        made = true;
      } else if (t.isColor && !t.cel?.color) {
        paint(hist.newId());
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
      if (isPartLayer(hist.tree, layer)) advance4(2);
      if (frameRef.current > 0) advance3(2);
      bump();
      scheduleSave();
    },
    [hist, settle, advance1, advance3, advance4, scheduleSave],
  );
  const onFill = useCallback(
    (layer: LayerId, f: FillDone, record: number) => {
      if (!hist) return;
      settle();
      hist.commit(layer, { kind: 'fill', seq: hist.nextSeq(), color: f.color, runs: f.runs }, record);
      if (isPartLayer(hist.tree, layer)) advance4(2);
      setLeak(f.border);
      if (f.border && !open) toast('A cor foi até a borda da folha. Se vazou, desfaça e aumente “Fechar falhas” no balde.');
      advance2(1);
      bump();
      scheduleSave();
    },
    [hist, settle, open, toast, advance2, advance4, scheduleSave],
  );
  const onBlocked = useCallback(
    (msg: string) => {
      if (previewOn.current) setMoving((m) => m && { ...m, on: false });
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

  const modeRef = useRef(mode);
  modeRef.current = mode;
  const moveModeRef = useRef(moveMode);
  moveModeRef.current = moveMode;

  const rigTool = useRef<{ mode: RigMode; pin: boolean; mirror: boolean } | null>(null);
  rigTool.current = step === 'Desenhar' || step === 'Rosto' ? null : { mode: rigMode, pin, mirror };

  const getTool = useCallback((eraser: boolean): ToolNow => {
    if (tweenPick.current) return { kind: 'pick' };
    if (previewOn.current) return { kind: 'view', say: 'Prévia parada. Toque em “Aplicar” para gravar o movimento, ou arraste uma junta para fazer a sua pose.' };
    if (rigTool.current) return { kind: 'rig', ...rigTool.current };
    if (stepRef.current === 'Rosto' && faceNowRef.current.track === undefined) return { kind: 'view', say: 'Escolha no painel a boca ou a expressão que você quer desenhar.' };
    if (modeRef.current === 'laco') return { kind: 'lasso' };
    if (modeRef.current === 'mover') return { kind: 'move', mode: moveModeRef.current };
    const t = toolsRef.current;
    if (t.tool === 'balde' && !eraser) return { kind: 'bucket', color: t.color, settings: t.bucket };
    const bid: BrushId = eraser ? 'borracha' : activeBrush(t);
    return { kind: 'brush', brush: { id: bid, settings: t.settings[bid], color: t.color, erase: BRUSHES[bid].erase } };
  }, []);

  const closeOptions = useCallback(() => {
    settle();
    setOptions(null);
  }, [settle]);

  // --- etapas ------------------------------------------------------------------
  const clearTest = useCallback(() => {
    cancelAnimationFrame(testRaf.current);
    setTest(null);
  }, []);
  useEffect(() => () => cancelAnimationFrame(testRaf.current), []);
  const goStep = (s: Step) => {
    if (s === step || !hist) return;
    closeOptions();
    setOpen(false);
    setPlaying(false);
    clearTest();
    setFaceDraw(null);
    setPick(null);
    voice.cancel();
    if (s === 'Rosto') {
      setMode('paint');
      if (tools.tool === 'borracha') updateTools((t) => ({ ...t, tool: lastPaint.current }));
    }
    if (s === 'Esqueleto') {
      setMode('paint');
      setRigMode('juntas');
      // Num quadro vazio não tem o que ajustar: vai para o primeiro desenho.
      const stage = stageOf(hist.tree, fps, { look: null });
      let here = false;
      let first = Infinity;
      walk(hist.tree, (x) => {
        if (x.type !== 'layer') return;
        if (celShown(x, frameRef.current, stage)) here = true;
        if (x.cels[0]) first = Math.min(first, x.cels[0].at);
      });
      if (!here && first < Infinity) setFrame(first);
    }
    setMoving(null);
    setTweening(null);
    if (s === 'Animar') {
      setMode('paint');
      setAnimTab(findRig(hist.tree)?.poses.some((k) => !k.move) ? 'poses' : 'movimentos');
      setRigMode('posar');
    }
    setStep(s);
  };
  // O esqueleto sumiu (desfazer): Animar não tem o que mostrar.
  const hasRig = !!hist && !!findRig(hist.tree);
  useEffect(() => {
    if (!hasRig) setStep((s) => (s === 'Animar' ? 'Esqueleto' : s));
  }, [hasRig]);

  const selectTool = (tid: string) => {
    setTweening((t) => (t && !t.done ? null : t));
    if (tid === 'esqueleto') return goStep('Esqueleto');
    if (tid === 'rosto') return goStep('Rosto');
    if (tid === 'laco' || tid === 'mover') {
      closeOptions();
      setOpen(false);
      setMode(tid);
      advance4(tid === 'mover' ? 2 : 1);
      return;
    }
    if (tid !== 'lapis' && tid !== 'pincel' && tid !== 'borracha' && tid !== 'balde') return;
    closeOptions();
    if (mode !== 'paint') {
      setMode('paint');
      if (tid !== 'borracha') lastPaint.current = tid;
      updateTools((t) => ({ ...t, tool: tid }));
      setOpen(false);
      return;
    }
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
    setMode('paint');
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
    setTweening(null);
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
  const paintThumb = useCallback((n: Node, c: HTMLCanvasElement, f: number, b?: Box) => surface.current?.paintThumb(n, c, f, b), []);
  const pf = panelFrame.current;
  const counts = useCallback(
    (layer: LayerId): Counts => {
      const c = { strokes: 0, fills: 0 };
      if (!hist) return c;
      // Pelo id da camada: o desenho do quadro; pelo id da cor: a cor desse desenho.
      const owner = ownerOfColor(hist.tree, layer);
      const f = find(hist.tree, layer);
      const node = owner ?? (f?.node.type === 'layer' ? f.node : null);
      const cel = node && celShown(node, pf, stageOf(hist.tree, 12, { look: null }));
      const id = owner ? cel?.color : cel?.id;
      const c2: Counts = { ...c, other: 0 };
      for (const op of id === undefined ? [] : hist.opsOf(id)) {
        if (op.kind === 'fill') c2.fills++;
        else if (op.kind === 'stroke') c2.strokes++;
        else c2.other = (c2.other ?? 0) + 1;
      }
      return c2;
    },
    [hist, pf],
  );

  // --- quadros ----------------------------------------------------------------
  const total = hist ? frameCount(hist.tree, fps) : 1;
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
  const stepRef = useRef(step);
  stepRef.current = step;
  const guide6Ref = useRef(guide6);
  guide6Ref.current = guide6;
  const togglePlay = useCallback(() => {
    // Em Esqueleto não tem linha do tempo: só o teste das poses.
    if (stepRef.current === 'Esqueleto') return;
    setPlaying((p) => {
      if (!p) {
        setOpen(false);
        advance3(5);
        if (stepRef.current === 'Rosto') {
          setFaceDraw(null);
          if (guide6Ref.current === 4) advance6(5);
        }
        if (stepRef.current === 'Animar') setGuide5((g) => (g === 3 ? (localStorage.setItem(GUIDE_F5, '4'), 4) : g));
      }
      return !p;
    });
  }, [advance3, advance6]);

  // Tocar: anda pelos quadros no ritmo do projeto, em loop. Com voz, o relógio é o do som.
  const voiceFace = hist ? findFace(hist.tree) : null;
  const voiceOn = voiceFace?.visible ? voice.player : null;
  const voiceStart = voiceFace?.start ?? 0;
  useEffect(() => {
    if (!playing || !voiceOn) return;
    voiceOn.start({ frame: frameRef.current < totalRef.current ? frameRef.current : 0, total: Math.max(1, totalRef.current), fps, start: voiceStart });
    let raf = requestAnimationFrame(function loop() {
      setFrame(voiceOn.frame());
      raf = requestAnimationFrame(loop);
    });
    return () => {
      cancelAnimationFrame(raf);
      voiceOn.stop();
    };
  }, [playing, voiceOn, voiceStart, fps]);
  useEffect(() => {
    if (!playing || voiceOn) return;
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
  }, [playing, voiceOn, fps]);

  // Guia: com 4 quadros a bolinha já cai.
  useEffect(() => {
    if (total >= 4) advance3(3);
  }, [total, guide3, advance3]);

  const changeFps = (v: Fps) => {
    setFps(v);
    setPick(null);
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
  // A seleção do laço vale para um desenho do jeito que ele está: trocar de
  // ferramenta, de camada, de quadro ou mexer no desenho (desfazer) esquece ela.
  const opsTotal = hist?.count() ?? 0;
  useEffect(() => {
    if (!doc) return;
    doc.scene.sel_end();
    selKey.current = '';
    setSel(null);
  }, [doc, mode, selected, frame, opsTotal]);
  useEffect(() => {
    if (mode !== 'laco') setSuggest(null);
  }, [mode]);
  useBackHandler(tweening !== null, () => setTweening(null));
  // Prévia do meio: passa os quadros no ritmo do projeto e segura um pouco no fim.
  const tweenPlays = !!tweening?.playing;
  const tweenN = tweening?.n ?? 0;
  useEffect(() => {
    if (!tweenPlays) return;
    setTweenStep(0);
    const timer = window.setInterval(() => setTweenStep((s) => (s + 1) % (tweenN + 2 + Math.round(fps / 3))), 1000 / fps);
    return () => clearInterval(timer);
  }, [tweenPlays, tweenN, fps]);
  // Um dos dois desenhos sumiu (desfazer, apagar): não tem mais meio.
  const tweenLost = !!tweening && !!hist && (() => {
    const f = find(hist.tree, tweening.track)?.node;
    return f?.type !== 'layer' || !f.cels.some((c) => c.id === tweening.a) || !f.cels.some((c) => c.id === tweening.b);
  })();
  const tweenAway = !!tweening && (selected !== tweening.track || (playing && !tweening.done));
  useEffect(() => {
    if (tweenLost || tweenAway) setTweening(null);
  }, [tweenLost, tweenAway]);
  useBackHandler(picking, () => setPicking(false));
  useBackHandler(askKind !== null, () => setAskKind(null));
  useBackHandler(binding !== null, () => setBinding(null));
  useBackHandler(asking, () => setAsking(false));
  useBackHandler(picked !== null, () => setPick(null));
  useBackHandler(faceDraw !== null, () => setFaceDraw(null));
  // Acabou de desenhar a boca ou o olho: o palco volta a mostrar o personagem inteiro.
  const wasDrawing = useRef(false);
  useEffect(() => {
    if (wasDrawing.current && !faceDraw) surface.current?.fit();
    wasDrawing.current = !!faceDraw;
  }, [faceDraw]);

  // As miniaturas da primeira vez (depois que a folha montou).
  useEffect(() => {
    if (doc) requestAnimationFrame(() => setThumbRev((r) => r + 1));
  }, [doc]);
  const tree = hist?.tree;
  const rig = tree ? findRig(tree) : null;
  const poses = rig?.poses;
  const face = tree ? findFace(tree) : null;
  const rigKindNow = rig?.kind;
  // A pose na tela. Em Desenhar o personagem fica como foi desenhado (o traço
  // cai no lugar certo); ao tocar, as poses aparecem.
  const motion = (step === 'Animar' && animTab === 'movimentos' && rig && moving && motionsOf(rig.kind).find((m) => m.id === moving.id)) || null;
  const travels = !!motion && !!rig && motionOpts.travel && canTravel(motion, rig.view);
  const preview = useMemo(
    () => (motion && moving?.on && rig && !playing ? previewMotion(rig, motion, { fps, times: motionOpts.times, travel: travels }) : null),
    [motion, moving?.on, rig, playing, fps, motionOpts.times, travels],
  );
  previewOn.current = !!preview;
  useEffect(() => {
    if (!preview) return;
    setPreviewAt(0);
    // Sem movimento: fica na pose do meio, parada.
    if (matchMedia('(prefers-reduced-motion: reduce)').matches) return setPreviewAt(Math.floor(preview.frames / 2));
    const t0 = performance.now();
    let raf = requestAnimationFrame(function tick(now) {
      setPreviewAt(Math.floor((Math.max(0, now - t0) / 1000) * fps) % preview.frames);
      raf = requestAnimationFrame(tick);
    });
    return () => cancelAnimationFrame(raf);
  }, [preview, fps]);
  const previewPose = preview && poseAt(preview.keys, previewAt);
  const pose = useMemo<Pose | null>(() => {
    if (!poses || !rigKindNow) return null;
    if (step === 'Esqueleto') return test?.pose ?? null;
    if (previewPose) return previewPose;
    if (step === 'Animar' && !playing) return poseAt(poses, frame);
    // A cabeça balança com a voz ao tocar e em Rosto; nunca enquanto posa (o balanço entraria na pose).
    if (!playing && (step !== 'Rosto' || drawTrack !== null)) return null;
    return withNod(poses.length || step === 'Animar' ? poseAt(poses, frame) : null, rigKindNow, face, frame, fps);
  }, [poses, rigKindNow, step, test, frame, playing, face, fps, drawTrack, previewPose]);
  const rigView = useMemo<RigView | null>(
    () =>
      rig && {
        rig,
        pose,
        keep: playing || !!preview,
        moving: !!test?.moving,
        show: !playing && !preview && (step === 'Desenhar' ? rig.visible : step !== 'Rosto'),
        joint: step === 'Desenhar' || step === 'Rosto' ? null : joint,
        doubts: step === 'Esqueleto' && !test,
        turn: step === 'Animar',
        mesh: mesh && step === 'Esqueleto',
      },
    [rig, pose, playing, step, joint, test, mesh, preview],
  );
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
  const stage = stageOf(tree, fps, faceNow);
  const target = targetOf(tree, selected, tools.tool === 'balde', frame, stage);
  // A trilha da camada selecionada e o desenho do quadro atual nela.
  const trackNode = target ? find(tree, target.track)?.node : undefined;
  const track = trackNode?.type === 'layer' ? trackNode : null;
  const celNow = track ? celAt(track, frame) : null;
  /** O desenho na tela (as poses podem segurar ele além da duração). */
  const celSeen = track ? celShown(track, frame, stage) : null;
  const canEdit = !!track && !track.locked;
  const shownTotal = Math.max(total, frame + 1);
  const cols = Math.max(MIN_COLS, total + 1, frame + 1);
  /** Conta pesada (uma por quadro da linha do tempo) que só refaz quando `deps` muda: tocando, nada disso muda. */
  const keep = <T,>(name: string, deps: unknown[], make: () => T): T => {
    const old = kept.current.get(name);
    if (old && old.deps.length === deps.length && old.deps.every((d, i) => d === deps[i])) return old.value as T;
    const value = make();
    kept.current.set(name, { deps, value });
    return value;
  };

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
  // --- gerar o meio (Fase 8) --------------------------------------------------
  const ends = (tw: Tweening) => {
    const f = find(hist.tree, tw.track)?.node;
    if (f?.type !== 'layer') return null;
    const a = f.cels.find((c) => c.id === tw.a);
    const b = f.cels.find((c) => c.id === tw.b);
    return a && b ? { node: f, a, b } : null;
  };
  const opsFor = (c: { id: LayerId; color?: LayerId }) => ({ line: hist.opsOf(c.id), color: c.color === undefined ? [] : hist.opsOf(c.color) });
  /** Entre o desenho que está na tela e o próximo da mesma camada. */
  const openTween = () => {
    const t = needTrack();
    if (!t) return;
    const e = tweenEnds(t, frame);
    if (!e) return toast('Desenhe o começo e o fim do movimento, em dois quadros desta camada. O Animô faz os do meio.');
    const blank = [e.a, e.b].find((c) => !opsFor(c).line.length && !opsFor(c).color.length);
    if (blank) return toast(`O quadro ${blank.at + 1} está vazio nesta camada. Desenhe nele primeiro.`);
    const note = e.a.tween?.to === e.b.id ? e.a.tween : null;
    const room = roomBetween(e.a, e.b);
    closeOptions();
    setOpen(false);
    setMode('paint');
    setPlaying(false);
    setSelected(t.id);
    setFrame(e.a.at);
    setTweening({ track: t.id, a: e.a.id, b: e.b.id, links: note?.links ?? [], ok: [], n: note?.n ?? (room > 0 ? Math.min(room, MAX_BETWEEN) : 4), ease: note?.ease ?? 'igual', pick: null, swap: false, at: 50, playing: false, done: false });
  };
  const tw = step === 'Desenhar' && tweening ? tweening : null;
  const twEnds = tw && ends(tw);
  const plan = tw && twEnds && !tw.done ? keep('meio', [tw.links, ...[twEnds.a, twEnds.b].flatMap((c) => [c.id, ...Object.values(opsFor(c)).flatMap((l) => [l.length, l[l.length - 1]])])], () => planTween(opsFor(twEnds.a), opsFor(twEnds.b), project.width, project.height, tw.links)) : null;
  const doubtful = plan && tw ? unsure(plan.pairs, tw.ok) : [];
  const pickNow = plan && tw ? resolvePick(pairList(plan), tw.pick) : null;
  const editTween = (patch: Partial<Tweening>) => setTweening((t) => t && { ...t, ...patch });
  const midT = !tw ? 0 : tw.playing ? [0, ...steps(tw.n, tw.ease), 1][Math.min(tweenStep, tw.n + 1)] : tw.at / 100;
  const tweenView: TweenView | null = plan && tw && twEnds
    ? keep('meio-folha', [plan, midT, tw.playing, tw.pick, twEnds.node], () => ({
        a: plan.a.lines,
        b: plan.b.lines,
        mid: tweenAt(plan, midT),
        ends: !tw.playing,
        pick: pickNow,
        hide: new Set(twEnds.node.cels.flatMap((c) => (c.color === undefined ? [c.id] : [c.id, c.color]))),
      }))
    : null;
  const midOf = (p: PairPick): Pt => {
    const q = (list: Line[], id?: string) => {
      const l = list.find((x) => x.id === id);
      return l && l.pts[l.pts.length >> 1];
    };
    const a = q(plan!.a.lines, p.a);
    const b = q(plan!.b.lines, p.b);
    return a && b ? { x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 } : (a ?? b ?? { x: 0, y: 0 });
  };
  const pairMarks = plan && tw && !tw.playing
    ? keep('meio-duvidas', [plan, tw.ok, tw.pick], () => {
        const list = pairList(plan);
        return doubtful.map((p) => ({ ...midOf(p), name: doubtful.length > 6 && p.a !== pickNow?.a ? '' : `Traço ${list.findIndex((x) => x.a === p.a) + 1}` }));
      })
    : null;
  const onPickLine = (p: Pt, reach: number) => {
    if (!plan || !tw) return;
    if (tw.playing) return editTween({ playing: false });
    const a = lineNear(plan.a.lines, p, reach);
    const b = lineNear(plan.b.lines, p, reach);
    if (tw.swap && pickNow) {
      const wantB = pickNow.a !== undefined;
      const hitLine = wantB ? b : a;
      if (!hitLine) return toast(wantB ? 'Toque num traço azul.' : 'Toque num traço laranja.');
      const pick = wantB ? { a: pickNow.a!, b: hitLine.id } : { a: hitLine.id, b: pickNow.b! };
      return editTween({ links: setLink(tw.links, pick.a, pick.b), pick: { a: pick.a }, swap: false });
    }
    const near = a && (!b || a.d <= b.d) ? { a: a.id } : b ? { b: b.id } : null;
    const pair = near && plan.pairs.find((x) => ('a' in near ? x.a === near.a : x.b === near.b));
    editTween({ pick: pair ? { a: pair.a, b: pair.b } : near });
  };
  const nextPair = () => {
    const p = doubtful[(doubtful.findIndex((x) => x.a === pickNow?.a) + 1) % Math.max(1, doubtful.length)];
    return p ? { a: p.a, b: p.b } : null;
  };
  const pairOk = () => {
    const p = doubtful.find((x) => x.a === pickNow?.a);
    if (!p || !tw) return;
    const ok = [...tw.ok, `${p.a}|${p.b}`];
    const next = unsure(plan!.pairs, ok)[0];
    editTween({ ok, pick: next ? { a: next.a, b: next.b } : null });
  };
  const pairAlone = () => {
    if (!tw || !pickNow?.a) return;
    editTween({ links: setLink(tw.links, pickNow.a, null), pick: { a: pickNow.a }, swap: false });
  };

  /** A área pintada do meio: o balde de novo dentro da linha gerada; se vazar, o contorno que veio junto. */
  const paintedRuns = (r: TweenArea, line: LayerId): Uint32Array => {
    const [W, H] = [project.width, project.height];
    const poly = polygonRuns(r.poly, W, H);
    const rows: [number, number, number][] = [];
    let want = 0;
    for (let i = 0; i + 2 < poly.length; i += 3) {
      rows.push([poly[i], poly[i + 1], poly[i + 2]]);
      want += poly[i + 2] - poly[i + 1];
    }
    if (!rows.length) return poly;
    for (const at of [0.5, 0.3, 0.7]) {
      const y = rows[Math.floor(rows.length * at)][0];
      const [, x0, x1] = rows.filter((q) => q[0] === y).reduce((m, q) => (q[2] - q[1] > m[2] - m[1] ? q : m));
      if (scene.fill_preview(Uint32Array.of(line), (x0 + x1) / 2, y, tools.bucket.tolerance / 100, Math.max(4, tools.bucket.gap), tools.bucket.expand).length !== 6) continue;
      const runs = Uint32Array.from(scene.fill_runs());
      let got = 0;
      let both = 0;
      const byRow = new Map<number, [number, number][]>();
      rows.forEach(([yy, a, b]) => byRow.set(yy, [...(byRow.get(yy) ?? []), [a, b]]));
      for (let i = 0; i + 2 < runs.length; i += 3) {
        got += runs[i + 2] - runs[i + 1];
        for (const [a, b] of byRow.get(runs[i]) ?? []) both += Math.max(0, Math.min(b, runs[i + 2]) - Math.max(a, runs[i + 1]));
      }
      if (both / Math.max(1, got + want - both) > 0.75) return runs;
    }
    return poly;
  };
  const generate = () => {
    if (!plan || !tw || !twEnds) return;
    settle();
    const e = placeTween(hist.tree, tw.track, tw.a, tw.b, tw.n, () => hist.newId(), { to: tw.b, n: tw.n, ease: tw.ease, links: tw.links });
    if (!e) return;
    const seq = hist.nextSeq();
    const items: Done[] = [];
    const ts = steps(tw.n, tw.ease);
    const work = e.made.map((cel, i) => {
      const f = tweenAt(plan, ts[i]);
      // Camada de cor no desenho só quando tem o que pintar nela.
      if ([...f.lines, ...f.areas, ...f.stamps].some((x) => x.sub === 'c')) cel.color = hist.newId();
      return { cel, f };
    });
    // O registro do passo antes dos traços: desfazer tira tudo de uma vez.
    hist.prepare(e.tree);
    for (const { cel, f } of work) {
      const lineOps = items.length;
      for (const sub of ['l', 'c'] as const) {
        const layer = sub === 'l' ? cel.id : cel.color;
        if (layer === undefined) continue;
        hist.ensure(layer);
        const parts: { z: number; go: () => void }[] = [];
        for (const l of f.lines) {
          if (l.sub !== sub) continue;
          parts.push({ z: l.z, go: () => {
            const points = Float32Array.from(l.pts.flatMap((p) => [p.x, p.y, p.p]));
            const [r, g, b] = hexToRgb(l.color);
            items.push({ layer, op: { kind: 'stroke', seq, brush: l.brush, color: l.color, erase: false, params: l.params, points }, record: scene.draw_stroke(layer, r, g, b, false, Float32Array.from(l.params), points) });
          } });
        }
        for (const s of f.stamps) {
          if (s.sub !== sub) continue;
          parts.push({ z: s.z, go: () => {
            const q = bakeStamp(s.op, s.m, project.width, project.height);
            if (q) items.push({ layer, op: { kind: 'put', seq, ...q }, record: scene.put_pixels(layer, q.x, q.y, q.w, q.h, q.px) });
          } });
        }
        for (const r of f.areas) {
          if (r.sub !== sub) continue;
          parts.push({ z: r.z, go: () => {
            const runs = sub === 'c' && items.length > lineOps ? paintedRuns(r, cel.id) : polygonRuns(r.poly, project.width, project.height);
            const [cr, cg, cb] = hexToRgb(r.color);
            if (runs.length) items.push({ layer, op: { kind: 'fill', seq, color: r.color, runs }, record: scene.apply_runs(layer, cr, cg, cb, runs) });
          } });
        }
        parts.sort((x, y) => x.z - y.z).forEach((x) => x.go());
      }
    }
    hist.commitMany(items);
    surface.current?.invalidate();
    setThumbRev((r) => r + 1);
    setFrame(twEnds.a.at);
    editTween({ done: true, playing: false, swap: false, pick: null });
    bump();
    scheduleSave();
    toast(`${tw.n === 1 ? '1 quadro gerado' : `${tw.n} quadros gerados`} na camada “${twEnds.node.name}”. Toque em Tocar para ver.`);
  };

  const timelineTracks = step === 'Rosto' ? [] : [
    ...(rig ? [{ id: rig.id, label: 'Esqueleto', cells: keep('rig', [rig, cols, total], () => rigCells(rig, cols, total)), selected: step === 'Animar' }] : []),
    ...tracks(tree).map((t) => ({ id: t.id, label: t.name, cells: keep(`t${t.id}`, [tree, cols, total, fps], () => cells(t, cols, { ...stage, look: null, track: undefined }, total)), selected: step !== 'Animar' && t.id === target?.track })),
  ];

  // --- partes (Fase 4) ------------------------------------------------------
  const scene = doc.scene;
  const parts = partLayers(tree);
  /** O desenho do quadro na camada selecionada, pronto para o Laço/Mover (ou avisa por quê não). */
  const partTarget = (what: string) => {
    const t = targetOf(hist.tree, selected, false, frameRef.current, stage);
    if (!t) {
      toast('Escolha uma camada de desenho no painel de camadas.');
      return null;
    }
    if (t.locked) {
      toast(`“${t.name}” está travada. Destrave no painel de camadas para ${what}.`);
      return null;
    }
    if (!t.cel || !scene.has_layer(t.cel.id)) {
      toast(`Não tem desenho neste quadro para ${what}.`);
      return null;
    }
    return { ...t, cel: t.cel };
  };
  const ensureSel = () => {
    const t = partTarget('separar');
    if (!t) return null;
    const key = `${t.cel.id}:${hist.opsOf(t.cel.id).length}`;
    if (key !== selKey.current || !scene.sel_active()) {
      scene.sel_begin(Uint32Array.of(t.cel.id), tools.bucket.gap);
      selKey.current = key;
    }
    return t;
  };
  const showSel = (doubts: SelState['doubts']) => {
    const info = scene.sel_info();
    selRev.current++;
    setSel(info.length >= 6 ? { rev: selRev.current, pieces: info[5], doubts } : doubts.length ? { rev: 0, pieces: 0, doubts } : null);
  };
  const onLasso = (kind: 'tap' | 'lasso', pts: number[]) => {
    const t = ensureSel();
    if (!t) return;
    setSuggest(null);
    let doubts = sel?.doubts ?? [];
    if (kind === 'tap') {
      const label = scene.sel_label(pts[0], pts[1]);
      const r = scene.sel_tap(pts[0], pts[1]);
      if (r === 0 && !sel?.pieces) toast('Toque dentro de uma parte fechada do desenho, ou arraste em volta dela para desenhar o laço.');
      if (label > 0) doubts = doubts.filter((d) => d.label !== label);
    } else {
      const d = scene.sel_lasso(Float32Array.from(pts));
      for (let i = 0; i + 1 < d.length; i += 2) {
        const label = scene.sel_label(d[i], d[i + 1]);
        if (!doubts.some((x) => x.label === label)) doubts = [...doubts, { x: d[i], y: d[i + 1], label }];
      }
    }
    showSel(doubts);
  };
  const clearSel = () => {
    scene.sel_clear();
    showSel([]);
  };
  const nextDoubt = () => {
    const d = sel?.doubts;
    if (!d?.length) return;
    const p = d[doubtAt.current++ % d.length];
    surface.current?.centerOn(p);
    toast('Esta área ficou metade dentro do laço. Toque nela para pôr ou tirar da seleção.');
  };
  /** Separa a seleção como a parte `part`: camada nova acima, com a linha e a cor do pedaço. */
  const separate = (part: PartId) => {
    setPicking(false);
    const t = ensureSel();
    if (!t) return;
    const runs = scene.sel_runs();
    const b = scene.runs_bounds(runs);
    if (!runs.length || b.length < 4) return toast('Nada selecionado. Toque numa parte do desenho primeiro.');
    const f = find(hist.tree, t.track);
    if (!f || f.node.type !== 'layer') return;
    const src: DrawLayer = f.node;
    const line = t.cel.id;
    const color = t.cel.color !== undefined && scene.has_layer(t.cel.color) ? t.cel.color : undefined;
    const seamRuns = scene.seam_runs();
    const sb = scene.runs_bounds(seamRuns);
    const seamPx = sb.length === 4 ? scene.read_runs(line, seamRuns) : null;
    const linePx = scene.read_runs(line, runs);
    const colorPx = color !== undefined ? scene.read_runs(color, runs) : null;
    const hasColor = !!colorPx && colorPx.some((v, i) => i % 4 === 3 && v > 0);
    const nid = hist.newId();
    const cid = hasColor ? hist.newId() : undefined;
    const node = drawLayer(nid, PARTS[part].name, {
      part,
      cels: [{ at: t.cel.at, len: t.cel.len, id: nid, ...(cid !== undefined ? { color: cid } : {}) }],
      ...(cid !== undefined ? { color: { id: cid, visible: true } } : {}),
    });
    settle();
    hist.prepare(insert(ownCel(hist.tree, t.cel.id), node, f.parent?.id ?? null, f.index));
    const seq = hist.nextSeq();
    const [x, y, w, h] = [b[0], b[1], b[2], b[3]];
    const items: Done[] = [{ layer: line, op: { kind: 'cut', seq, runs }, record: scene.cut_runs(line, runs) }];
    if (color !== undefined && hasColor) items.push({ layer: color, op: { kind: 'cut', seq, runs }, record: scene.cut_runs(color, runs) });
    hist.ensure(nid);
    items.push({ layer: nid, op: { kind: 'put', seq, x, y, w, h, px: linePx }, record: scene.put_pixels(nid, x, y, w, h, linePx) });
    if (cid !== undefined && colorPx) {
      hist.ensure(cid);
      items.push({ layer: cid, op: { kind: 'put', seq, x, y, w, h, px: colorPx }, record: scene.put_pixels(cid, x, y, w, h, colorPx) });
    }
    hist.commitMany(items);
    scene.sel_end();
    selKey.current = '';
    setSel(null);
    setSelected(nid);
    if (seamPx) {
      const who = src.part ? cap(withArticle(src.part)) : `“${src.name}”`;
      const open = src.part ? ({ o: 'aberto', a: 'aberta', as: 'abertas' } as const)[PARTS[src.part].art] : 'aberto';
      setSuggest({ layer: line, text: `${who} ficou ${open} onde estava ${withArticle(part)}`, x: sb[0], y: sb[1], w: sb[2], h: sb[3], px: seamPx, runs: seamRuns });
    } else toast(`${PARTS[part].name} ${({ o: 'separado', a: 'separada', as: 'separadas' } as const)[PARTS[part].art]} numa camada própria, acima de “${src.name}”.`);
    advance4(2);
    surface.current?.invalidate();
    bump();
    scheduleSave();
  };
  const completeSeam = () => {
    const sg = suggest;
    if (!sg) return;
    setSuggest(null);
    hist.ensure(sg.layer);
    const record = scene.put_pixels(sg.layer, sg.x, sg.y, sg.w, sg.h, sg.px);
    hist.commit(sg.layer, { kind: 'put', seq: hist.nextSeq(), x: sg.x, y: sg.y, w: sg.w, h: sg.h, px: sg.px }, record);
    toast('Linha completada. Se não ficou bom, desfaça e redesenhe com o lápis.');
    surface.current?.invalidate();
    bump();
    scheduleSave();
  };

  // Ponto de giro da camada selecionada: o conferido, ou o palpite pelo desenho.
  const engineBounds = (id: LayerId | undefined): Box | null => {
    if (id === undefined || !scene.has_layer(id)) return null;
    const ops = hist.opsOf(id);
    const last = ops[ops.length - 1];
    const c = boundsCache.current.get(id);
    if (c && c.len === ops.length && c.last === last) return c.b;
    const b = box(scene.layer_bounds(id));
    boundsCache.current.set(id, { len: ops.length, last, b });
    return b;
  };
  const pivotOf = (n: DrawLayer | null, f: number): { x: number; y: number; label: string; auto: boolean } | null => {
    if (!n) return null;
    const label = n.part ? PARTS[n.part].joint : 'Ponto de giro';
    if (n.pivot) return { ...n.pivot, label, auto: false };
    const bounds = (l: DrawLayer | undefined) => {
      const c = l && celShown(l, f, { ...stage, look: null, track: undefined });
      return c ? union(engineBounds(c.id), engineBounds(c.color)) : null;
    };
    const own = bounds(n);
    if (!own) return null;
    const parentPart = n.part ? PARTS[n.part].parent : null;
    let parent = parentPart ? bounds(parts.get(parentPart)) : null;
    if (parentPart && !parent) {
      // A parte de cima ainda não existe (separou o braço de um desenho inteiro): o resto do desenho faz as vezes dela.
      walk(tree, (x) => {
        if (x.type === 'layer' && x.id !== n.id && x.visible) parent = union(parent, bounds(x));
      });
    }
    const p = autoPivot(n.part, own, parent);
    return { x: Math.round(p.x), y: Math.round(p.y), label, auto: true };
  };
  const pivotNow = mode === 'mover' && track && celSeen ? pivotOf(track, frame) : null;
  const onMove = (m: number[], how: MoveMode) => {
    const t = partTarget('mexer');
    if (!t || !track) return;
    // As bocas e expressões da camada vão junto: moram no mesmo lugar.
    const ids = [t.cel, ...(track.looks ?? [])].flatMap((c) => [c.id, c.color]).filter((id): id is LayerId => id !== undefined && scene.has_layer(id));
    if (!ids.length) return;
    settle();
    const own = ownCel(hist.tree, t.cel.id);
    // Mexer na parte confirma o ponto de giro (e ele vai junto quando arrasta).
    if (pivotNow) {
      const pv = how === 'arrastar' ? applyMatrix(m, pivotNow) : pivotNow;
      hist.prepare(update(own, track.id, { pivot: { x: Math.round(pv.x), y: Math.round(pv.y) } }));
    } else if (own !== hist.tree) hist.prepare(own);
    const seq = hist.nextSeq();
    hist.commitMany(ids.map((id) => ({ layer: id, op: { kind: 'xform', seq, m }, record: scene.transform_layer(id, Float32Array.from(m)) })));
    advance4(3);
    surface.current?.invalidate();
    bump();
    scheduleSave();
  };
  const setPivot = (p: Pt) => {
    if (!track) return;
    changeTree(update(tree, track.id, { pivot: { x: Math.round(p.x), y: Math.round(p.y) } }));
  };
  const marks: Marks | undefined = step !== 'Desenhar' ? undefined : pairMarks ? keep('meio-marcas', [pairMarks], () => ({ sel: 0, seam: null, doubts: pairMarks, pivot: null })) : {
    sel: mode === 'laco' && sel ? sel.rev : 0,
    seam: mode === 'laco' ? (suggest?.runs ?? null) : null,
    doubts: mode === 'laco' && sel ? sel.doubts : [],
    pivot: pivotNow,
  };

  // Monte seu personagem: uma pasta com uma camada para cada parte.
  const startGuided = () => {
    setGuided(true);
    setMode('paint');
    if (parts.size) {
      const first = GUIDE_ORDER.find((p) => parts.has(p) && hist.countOf(parts.get(p)!.id) === 0) ?? GUIDE_ORDER[0];
      const l = parts.get(first);
      if (l) setSelected(l.id);
      return;
    }
    const g = guidedTree(() => hist.newId(), frameRef.current);
    const at = tree[0]?.type === 'ref' ? 1 : 0;
    changeTree(insert(tree, g.node, null, at));
    setSelected(g.first);
    toast('A pasta “Personagem” tem uma camada para cada parte. Comece pelo tronco.');
  };
  const pickPart = (p: PartId) => {
    const l = parts.get(p);
    setMode('paint');
    if (l) return setSelected(l.id);
    const id = hist.newId();
    changeTree(insertNear(tree, selected, drawLayer(id, PARTS[p].name, { part: p, cels: [{ at: frameRef.current, len: 1, id }] })));
    setSelected(id);
  };
  const partDone = (p: PartId) => {
    const l = parts.get(p);
    return !!l && hist.countOf(l.id) > 0;
  };
  const currentPart = track?.part ?? null;
  const nextPart = () => {
    const i = currentPart ? GUIDE_ORDER.indexOf(currentPart) : -1;
    const rest = [...GUIDE_ORDER.slice(i + 1), ...GUIDE_ORDER.slice(0, i + 1)];
    const p = rest.find((q) => !partDone(q));
    if (!p) return toast('Todas as partes estão desenhadas. Agora use o Mover para girar cada uma no ponto dela.');
    pickPart(p);
  };


  // --- esqueleto (Fase 5) -----------------------------------------------------
  const drawn = (x: DrawLayer) => engineIds(x).some((id) => hist.opsOf(id).length > 0);
  const drawnLayers: DrawLayer[] = [];
  if (rig && step === 'Esqueleto') walk(tree, (x) => x.type === 'layer' && drawn(x) && drawnLayers.push(x));
  const rigBones = rig ? bindings(tree, rig, drawn) : new Map<LayerId, string[]>();
  /** Acha as juntas no desenho. Com esqueleto, só muda ele de lugar (e guarda as poses, se o tipo é o mesmo). */
  const makeRig = (kind: RigKind) => {
    settle();
    clearTest();
    const had = findRig(hist.tree);
    // A vista que a pessoa já escolheu (ou confirmou) vale; com outro tipo de esqueleto, o palpite recomeça.
    const said = had ? (had.kind === kind ? { view: had.view, face: had.face } : {}) : { view: saidView ?? undefined };
    const built = buildRig(doc.engine, scene, hist.tree, kind, frame, pivotOf, said);
    if (!built) return toast('Ainda não tem desenho. Desenhe o personagem na etapa Desenhar e volte aqui.');
    const old = findRig(built.tree);
    const next = rigLayer(old?.id ?? hist.newId(), kind, built.rest, built.doubts, old && old.kind === kind ? old.poses : [], built.view, built.face);
    const at = built.tree[0]?.type === 'ref' ? 1 : 0;
    changeTree(old ? update(built.tree, old.id, { ...next, visible: old.visible }) : insert(built.tree, next, null, at));
    setRigKind(kind);
    setRigMode('juntas');
    setJoint(null);
    const k = built.doubts.length;
    const seen = had ? '' : ` Desenho ${VIEW_NAMES[built.view].toLowerCase()}.`;
    toast(k ? `Esqueleto pronto.${seen} ${k === 1 ? '1 junta para conferir' : `${k} juntas para conferir`}: arraste para o lugar certo.` : `Esqueleto pronto.${seen} Teste as poses embaixo.`);
  };
  /** Outra vista (ou outro sentido). As juntas são achadas de novo, a não ser que a pessoa já tenha mexido nelas. */
  const changeView = (view: Seen, turn = false) => {
    if (!rig) return setSaidView(view === saidView ? null : view);
    if (view === rig.view && !turn) return;
    settle();
    clearTest();
    const find = (said: { view: Seen; face?: Facing }) => buildRig(doc.engine, scene, hist.tree, rig.kind, frame, pivotOf, said);
    const face = turn ? ((-rig.face) as Facing) : undefined;
    const was = find({ view: rig.view, face: rig.face });
    const now = was && RIGS[rig.kind].joints.every((j) => was.rest[j.id].x === rig.rest[j.id].x && was.rest[j.id].y === rig.rest[j.id].y) ? find({ view, face }) : null;
    changeTree(update(tree, rig.id, now ? { view: now.view, face: now.face, rest: now.rest, doubts: now.doubts } : { view, face: face ?? facingOf(rig.kind, rig.rest) }));
    setJoint(null);
    if (!now) toast('Vista trocada. As juntas que você ajustou ficaram no lugar.');
  };
  const pickKind = (kind: RigKind) => {
    if (!rig) return setRigKind(kind);
    if (kind === rig.kind) return;
    if (rig.poses.length) setAskKind(kind);
    else makeRig(kind);
  };
  const onRest = (rest: Rest, moved: JointId[]) => {
    if (!rig) return;
    changeTree(update(tree, rig.id, { rest, doubts: rig.doubts.filter((d) => !moved.includes(d)) }));
  };
  const sureJoint = (id: JointId) => rig && changeTree(update(tree, rig.id, { doubts: rig.doubts.filter((d) => d !== id) }));
  const nextRigDoubt = () => {
    if (!rig?.doubts.length) return;
    clearTest();
    const id = rig.doubts[(joint ? rig.doubts.indexOf(joint) + 1 : 0) % rig.doubts.length];
    setJoint(id);
    surface.current?.centerOn(rig.rest[id]);
  };
  const rigOk = () => {
    if (rig?.doubts.length) changeTree(update(tree, rig.id, { doubts: [] }));
    goStep('Animar');
  };
  const runTest = (tid: string) => {
    const t = rig && testsOf(rig.kind, rig.view).find((x) => x.id === tid);
    if (!rig || !t) return;
    cancelAnimationFrame(testRaf.current);
    const to = viewTestPose(rig, t);
    const from = test?.pose ?? REST_POSE;
    const end = () => setTest(isRest(to) ? null : { id: tid, pose: to });
    if (matchMedia('(prefers-reduced-motion: reduce)').matches) return end();
    const t0 = performance.now();
    const tick = (now: number) => {
      const k = Math.min(1, Math.max(0, (now - t0) / TEST_MS));
      if (k >= 1) return end();
      setTest({ id: tid, pose: mix(from, to, 1 - (1 - k) ** 3), moving: true });
      testRaf.current = requestAnimationFrame(tick);
    };
    tick(t0);
  };
  const bindTo = (part: PartId | 'solto') => {
    const n = binding === null ? null : find(tree, binding)?.node;
    setBinding(null);
    if (n?.type !== 'layer') return;
    changeTree(update(tree, n.id, { bind: part === n.part ? undefined : part }));
  };
  const deleteRig = () => {
    if (!rig) return;
    clearTest();
    setJoint(null);
    changeTree(remove(tree, rig.id));
    toast('Esqueleto apagado. Toque em desfazer para trazer de volta.');
  };

  // --- poses ------------------------------------------------------------------
  const setPoses = (keys: typeof poses) => rig && keys && changeTree(update(tree, rig.id, { poses: keys }));
  const guidePoses = (n: number) => guide5 < 3 && n > guide5 && advance5(Math.min(n, 3));
  const onPose = (p: Pose) => {
    if (!rig) return;
    const keys = setKey(rig.poses, frame, p);
    if (!rig.poses.length) toast(`Pose gravada no quadro ${frame + 1}. Toque em “Pose nova” para gravar a próxima.`);
    setPoses(keys);
    if (guide5 < 1) advance5(1);
    else guidePoses(keys.length);
  };
  const newPose = () => {
    if (!rig) return;
    const r = addPose(rig.poses, frame);
    setPoses(r.keys);
    setFrame(r.at);
    if (guide5 >= 1) guidePoses(r.keys.length);
  };
  const deletePose = () => {
    if (!rig) return;
    setPoses(removeKey(rig.poses, frame));
    toast('Pose apagada. Toque em desfazer para trazer de volta.');
  };
  // --- movimentos prontos (Fase 7) ----------------------------------------------
  const motionAt = rig && motionOpts.from === 'fim' && rig.poses.length ? rig.poses[rig.poses.length - 1].at + 1 : frame;
  const motionNext = keep('movimento', [rig, motion, motionAt, fps, motionOpts.times, travels], () => (rig && motion ? applyMotion(rig.poses, motionAt, rig, motion, { fps, times: motionOpts.times, travel: travels }) : null));
  /** Poses feitas pela pessoa que o movimento tira do caminho. */
  const motionLost = rig && motionNext ? rig.poses.filter((k) => !k.move && k.at >= motionAt && k.at <= motionNext.to).length : 0;
  const applyNow = () => {
    if (!motion || !motionNext) return;
    setPoses(motionNext.keys);
    setMoving(null);
    setFrame(motionNext.from);
    setMotionOpts((o) => ({ ...o, from: 'aqui' }));
    toast(`“${motion.name}” gravado nos quadros ${motionNext.from + 1} a ${motionNext.to + 1}. Toque em tocar para ver.`);
  };
  const flipJoint = () => {
    const l = rig && joint ? limbOf(rig.kind, joint) : null;
    if (rig && l) onPose(flip(rig.kind, rig.rest, pose ?? REST_POSE, l.upper, l.lower, l.end));
  };
  const poseHere = !!poses && !!poseKeyAt(poses, frame);

  // --- rosto e voz (Fase 6) ------------------------------------------------------
  const lookOf = (n: DrawLayer | undefined, k: FaceDraw['key']): { id: LayerId; color?: LayerId } | null => {
    if (!n) return null;
    if (k === 'X' || k === 'neutro') return celAt(n, frame) ?? n.cels[0] ?? null;
    return n.looks?.find((l) => l.key === k) ?? null;
  };
  const has = (l: { id: LayerId; color?: LayerId } | null) => !!l && (hist.opsOf(l.id).length > 0 || (l.color !== undefined && hist.opsOf(l.color).length > 0));
  const mouthLayer = parts.get('boca');
  const mouthsDone = MOUTHS.map((m) => m.id).filter((k) => has(lookOf(mouthLayer, k)));
  const moodParts = (k: Mood): PartId[] => (k === 'neutro' ? MOOD_PARTS.filter((p) => p !== 'boca') : MOOD_PARTS.filter((p) => moodUses(k, p)));
  const moodsDone = FACES.map((m) => m.id).filter((k) => moodParts(k).some((p) => has(lookOf(parts.get(p), k))));
  const hasBlink = (['olho-esq', 'olho-dir'] as PartId[]).some((p) => has(lookOf(parts.get(p), 'piscar')));
  const partBounds = (p: PartId): Box | null => {
    const l = lookOf(parts.get(p), 'X');
    return l ? union(engineBounds(l.id), engineBounds(l.color)) : null;
  };
  /** Onde deve estar a cabeça: a parte, ou o alto do desenho (num rosto sozinho, ele todo). */
  const headBox = (): Box | null => {
    const h = partBounds('cabeca');
    if (h) return h;
    let all: Box | null = null;
    walk(tree, (x) => {
      if (x.type !== 'layer' || x.part?.startsWith('olho') || x.part === 'boca' || x.part === 'sobrancelhas') return;
      for (const c of [celAt(x, frame) ?? x.cels[0]]) if (c) all = union(all, union(engineBounds(c.id), engineBounds(c.color)));
    });
    const a = all as Box | null;
    if (!a || a.h < a.w * 1.5) return a;
    const w = Math.min(a.w, a.h * 0.28);
    return { x: a.x + a.w / 2 - w / 2, y: a.y, w, h: a.h * 0.28 };
  };
  const partBox = (p: PartId): Box => partBounds(p) ?? defaultBox(p, headBox(), project.width, project.height);
  const sketchFor = (d: FaceDraw) => sketch(d.key === 'X' || d.key === 'neutro' ? 'base' : d.key, d.part, partBox(d.part));

  let sketchNow: Sketch | null = null;
  if (step === 'Rosto' && faceDraw && drawTrack !== null && !playing && !has(lookOf(parts.get(faceDraw.part), faceDraw.key))) {
    const key = JSON.stringify([faceDraw, partBox(faceDraw.part)]);
    if (sketchCache.current.key !== key) sketchCache.current = { key, sketch: sketchFor(faceDraw) };
    sketchNow = sketchCache.current.sketch;
  }

  /** Cria a camada de uma parte do rosto, logo acima da cabeça. */
  const makePart = (p: PartId): LayerId => {
    const lid = hist.newId();
    const head = parts.get('cabeca')?.id ?? drawnTop();
    changeTree(insertNear(hist.tree, head, drawLayer(lid, PARTS[p].name, { part: p, cels: [{ at: frameRef.current, len: 1, id: lid }] })));
    return lid;
  };
  /** A camada de desenho mais de cima. */
  const drawnTop = (): LayerId | null => {
    let top: LayerId | null = null;
    walk(hist.tree, (x) => {
      if (top === null && x.type === 'layer') top = x.id;
    });
    return top;
  };
  const drawLook = (d: FaceDraw, layer?: LayerId) => {
    const lid = layer ?? parts.get(d.part)?.id;
    if (lid === undefined) return;
    setPlaying(false);
    setPick(null);
    // Chegando numa parte nova, o palco aproxima do rosto.
    if (faceDraw?.part !== d.part || layer !== undefined) surface.current?.zoomTo(union(headBox(), partBox(d.part))!);
    setSelected(lid);
    setFaceDraw(d);
  };
  const pickMouth = (k: MouthId) => drawLook({ key: k, part: 'boca' });
  const pickMood = (k: Mood) => {
    setPlaying(false);
    setPick(null);
    const p = moodParts(k);
    const keep = faceDraw && p.includes(faceDraw.part) && parts.has(faceDraw.part) ? faceDraw.part : undefined;
    const part = keep ?? p.find((q) => q !== 'boca' && parts.has(q)) ?? p[0];
    if (parts.has(part)) drawLook({ key: k, part });
    else setFaceDraw({ key: k, part });
  };
  const pickFacePart = (p: PartId) => {
    if (!faceDraw) return;
    const old = parts.get(p)?.id;
    if (old !== undefined) return drawLook({ key: faceDraw.key, part: p });
    // Parte nova: primeiro como ela é no rosto neutro, senão ela some fora da expressão.
    drawLook({ key: 'neutro', part: p }, makePart(p));
    if (faceDraw.key !== 'neutro') toast(`Comece pelo rosto neutro: ${PARTS[p].name.toLowerCase()}. Depois volte em ${lookName(faceDraw.key)}.`);
  };
  const createMouth = () => drawLook({ key: 'X', part: 'boca' }, makePart('boca'));
  const faceChoices: DrawLayer[] = [];
  if (asking) walk(tree, (x) => x.type === 'layer' && !x.part && drawn(x) && faceChoices.push(x));
  const chooseMouth = (n: DrawLayer) => {
    setAsking(false);
    changeTree(update(hist.tree, n.id, { part: 'boca' }));
    setSelected(n.id);
    toast(`“${n.name}” agora é a boca. Desenhe os outros formatos no painel.`);
  };

  /** Transforma sugestões em traço, com a cor e a grossura do que a pessoa já desenhou. Um passo só no desfazer. */
  const stamp = (jobs: FaceDraw[]) => {
    settle();
    let t = hist.tree;
    const seq = hist.nextSeq();
    const items: Done[] = [];
    for (const d of jobs) {
      const n = parts.get(d.part);
      const sk = n && sketchFor(d);
      if (!n || !sk) continue;
      let lid = lookOf(n, d.key)?.id;
      if (lid === undefined) {
        lid = hist.newId();
        t = d.key === 'X' || d.key === 'neutro' ? (celHere(t, n.id, frame, lid) ?? t) : addLook(t, n.id, d.key, lid);
      }
      hist.ensure(lid);
      const style = lineStyle(d.part);
      for (const f of sk.fills) {
        const runs = polygonRuns(f.pts, W, H);
        const [r, g, b] = hexToRgb(f.color);
        if (runs.length) items.push({ layer: lid, op: { kind: 'fill', seq, color: f.color, runs }, record: scene.apply_runs(lid, r, g, b, runs) });
      }
      for (const l of sk.lines) {
        const points = Float32Array.from(l.flatMap((p) => [p.x, p.y, style.pressure]));
        const [r, g, b] = hexToRgb(style.color);
        items.push({ layer: lid, op: { kind: 'stroke', seq, brush: style.brush, color: style.color, erase: false, params: style.params, points }, record: scene.draw_stroke(lid, r, g, b, false, Float32Array.from(style.params), points) });
      }
    }
    if (!items.length) return;
    hist.prepare(t);
    hist.commitMany(items);
    surface.current?.invalidate();
    setThumbRev((r) => r + 1);
    bump();
    scheduleSave();
  };
  /** O traço que a pessoa usou nessa parte (ou na boca, ou na cabeça). */
  const lineStyle = (p: PartId) => {
    for (const q of [p, 'boca', 'olho-dir', 'olho-esq', 'cabeca'] as PartId[]) {
      const l = lookOf(parts.get(q), 'X');
      const op = l && [...hist.opsOf(l.id)].reverse().find((o) => o.kind === 'stroke' && !o.erase);
      if (!op || op.kind !== 'stroke') continue;
      let sum = 0;
      for (let i = 2; i < op.points.length; i += 3) sum += op.points[i];
      const params = [...op.params];
      // Sem suavizar nem afinar as pontas: a sugestão já é lisa.
      params[5] = 0;
      params[6] = 0;
      return { brush: op.brush, color: op.color, params, pressure: Math.min(1, Math.max(0.4, sum / Math.max(1, op.points.length / 3))) };
    }
    const params = engineParams('lapis', { ...tools.settings.lapis, smoothing: 0, taper: false }, 1);
    return { brush: 'lapis' as BrushId, color: PALETTE[0].hex as string, params, pressure: 0.6 };
  };
  const applySuggestion = () => {
    const d = faceDraw ?? { key: 'X' as const, part: 'boca' as const };
    if (d.part === 'boca' || d.key === 'neutro') return stamp([d]);
    // Numa expressão, os dois olhos e as sobrancelhas saem juntos.
    stamp(moodParts(d.key as MoodId).filter((p) => p !== 'boca' && parts.has(p) && !has(lookOf(parts.get(p), d.key))).map((part) => ({ key: d.key, part })));
  };
  const completeMouths = () => {
    const left = MOUTHS.filter((m) => !mouthsDone.includes(m.id)).map((m): FaceDraw => ({ key: m.id, part: 'boca' }));
    stamp(left);
    setFaceDraw(null);
    toast(`${left.length === 1 ? 'Boca completada' : `${left.length} bocas completadas`} no estilo da sua. Toque em cada uma para retocar.`);
  };
  const eraseLook = () => {
    if (!faceDraw || drawTrack === null || faceDraw.key === 'X' || faceDraw.key === 'neutro') return;
    changeTree(dropLook(hist.tree, drawTrack, faceDraw.key));
  };
  const lookBox = (l: { id: LayerId; color?: LayerId }): Box => {
    const b = union(engineBounds(l.id), engineBounds(l.color)) ?? { x: 0, y: 0, w: W, h: H };
    const pad = Math.max(b.w, b.h) * 0.12;
    // Todas na escala da boca em repouso: a pequena aparece pequena.
    const w = Math.max(b.w + pad * 2, partBox('boca').w * 1.15);
    return { x: b.x + b.w / 2 - w / 2, y: b.y - pad, w, h: b.h + pad * 2 };
  };
  const mouthThumb = (k: MouthId) => {
    const l = lookOf(mouthLayer, k);
    return l && has(l) ? <LookThumb id={l.id} color={l.color} box={lookBox(l)} rev={`${thumbRev}:${hist.opsOf(l.id).length}`} paint={paintThumb} /> : null;
  };

  // As trilhas Boca, Expressão e Voz, em quadros.
  const R = ratio(fps);
  const voiceFrom = face?.voice ? Math.floor(face.start / R) : 0;
  const voiceTo = face?.voice ? Math.ceil((face.start + face.voice.dur * TICKS) / R) : 0;
  const faceShown = step === 'Rosto' ? face : null;
  const { mouthRuns, moodRuns } = keep('runs', [faceShown, cols, fps], () => ({
    mouthRuns: runsOf(cols, (f): Letter | null => {
      const m = faceShown ? mouthAt(faceShown, f, fps) : 'X';
      return m === 'X' ? null : m;
    }),
    moodRuns: runsOf(cols, (f) => (faceShown ? moodAt(faceShown, f, fps) : null)),
  }));
  const runAt = (lane: Pick['lane'], f: number) => (lane === 'boca' ? mouthRuns : moodRuns).find((r) => f >= r.at && f < r.at + r.len);
  const pickRun = picked && runAt(picked.lane, picked.at);
  const pickKey = pickRun?.k ?? null;
  // Desfez, ou o trecho juntou com o vizinho igual: a escolha acompanha o bloco.
  const pick: Pick | null = picked && pickRun?.k ? { lane: picked.lane, at: pickRun.at, len: pickRun.len } : picked;
  const pickAt = (lane: Pick['lane']) => (f: number) => {
    const r = runAt(lane, f);
    if (!r) return;
    setPlaying(false);
    setFaceDraw(null);
    settle();
    setFrame(f);
    // Num vazio, o trecho começa onde a pessoa tocou.
    setPick(r.k ? { lane, at: r.at, len: r.len } : { lane, at: f, len: Math.min(r.at + r.len - f, lane === 'boca' ? 2 : fps) });
    advance6(5);
  };
  const setPickKey = (k: LookKey | null) => {
    if (!pick) return;
    const [from, to] = [pick.at * R, (pick.at + pick.len) * R];
    editFace((f) => (pick.lane === 'boca' ? { ...f, mouths: paintBlocks(f.mouths, from, to, k as Letter | null) } : { ...f, moods: paintBlocks(f.moods, from, to, k as MoodId | null) }));
  };
  const dragEdge = (side: 'start' | 'end', f: number, done: boolean) => {
    if (!pick) return;
    if (!pickKey) {
      // Trecho ainda vazio: só muda o que está escolhido.
      const end = pick.at + pick.len;
      setPick(side === 'start' ? { ...pick, at: Math.max(0, Math.min(f, end - 1)), len: end - Math.max(0, Math.min(f, end - 1)) } : { ...pick, len: Math.max(1, f - pick.at) });
      return;
    }
    const base = (edgeFrom.current ??= face && { face, pick });
    if (!base) return;
    const { at, len, lane } = base.pick;
    const go = <K extends string>(list: { at: number; len: number; k: K }[]) => moveEdge(list, at * R, (at + len) * R, side, f * R, R);
    const m = lane === 'boca' ? go(base.face.mouths) : null;
    const d = m ? null : go(base.face.moods);
    const at2 = (m ?? d)!;
    editFace((x) => ({ ...x, ...(m ? { mouths: m.list } : { moods: d!.list }) }), true);
    setPick({ lane, at: at2.from / R, len: (at2.to - at2.from) / R });
    if (done) {
      edgeFrom.current = null;
      settle();
    }
  };
  const laneSel = (lane: Pick['lane']) => (pick?.lane === lane ? { at: pick.at, len: pick.len, grips: pickKey !== null } : null);
  const lanes: Lane[] = step !== 'Rosto' ? [] : [
    {
      id: 'boca',
      label: 'Boca',
      blocks: mouthRuns.map((r) => {
        const rest = r.at < voiceTo && r.at + r.len > voiceFrom;
        return r.k ? { at: r.at, len: r.len, text: r.k, doubt: !mouthsDone.includes(r.k) } : { at: r.at, len: r.len, text: r.len > 2 ? 'repouso' : 'X', kind: rest ? 'rest' : 'gap' };
      }),
      selected: laneSel('boca'),
      onPick: pickAt('boca'),
      onEdge: dragEdge,
    },
    {
      id: 'expressao',
      label: 'Expressão',
      blocks: moodRuns.map((r) => (r.k ? { at: r.at, len: r.len, text: lookName(r.k), kind: 'mood', doubt: !moodsDone.includes(r.k) } : { at: r.at, len: r.len, text: 'Neutro', kind: 'gap' })),
      selected: laneSel('expressao'),
      onPick: pickAt('expressao'),
      onEdge: dragEdge,
    },
  ];
  const wavePer = fps === 24 ? 1 : 2;
  const wave = keep('wave', [face, cols, fps], () => (face?.voice ? { per: wavePer, values: Array.from({ length: cols * wavePer }, (_, i) => loudAt(face, i)) } : undefined));
  const deleteVoice = () => {
    setPlaying(false);
    setPick(null);
    editFace((f) => ({ ...f, voice: undefined, mouths: [] }));
    toast('Voz apagada. Toque em desfazer para trazer de volta.');
  };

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
    if (face?.visible && face.voice) void hasSound(RATE).then((ok) => setExp((x) => x && { ...x, voice: ok }));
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
      const blob = face?.visible && face.voice && !voice.sound ? project.voices?.[face.voice.key] : undefined;
      const take = face?.visible && face.voice ? (voice.sound ?? (blob && (await loadTake(blob)))) : null;
      const job = {
        ...(take && face ? { sound: { pcm: take.pcm, rate: RATE, at: face.start / TICKS } } : {}),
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

  const optFound = options === null ? null : find(tree, options);
  const optNode = optFound && optFound.node.type !== 'rig' && optFound.node.type !== 'face' ? { ...optFound, node: optFound.node } : null;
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
    <div className={`app-editor ${focus ? 'is-full' : 'app-safe'}${tw && !tw.done ? ' is-between' : ''}`}>
      <header className="app-topbar">
        <div className="left">
          <Button variant="plain" icon="back" iconOnly label="Voltar para Projetos" onClick={() => void leave()} />
          <span className="t-title-sm title">{project.name}</span>
        </div>
        <ModeTabs value={step} onChange={goStep} available={rig ? ['Desenhar', 'Esqueleto', 'Rosto', 'Animar'] : ['Desenhar', 'Esqueleto', 'Rosto']} />
        <div className="right">
          <Button variant="plain" icon="undo" iconOnly label="Desfazer" disabled={!hist.canUndo} onClick={undo} />
          <Button variant="plain" icon="redo" iconOnly label="Refazer" disabled={!hist.canRedo} onClick={redo} />
          <Button variant="secondary" icon="film" onClick={openExport}>Exportar</Button>
          <Button variant="plain" className="app-zoom am-num" label="Ajustar a folha à tela" title="Ajustar a folha à tela" onClick={() => surface.current?.fit()}>
            {Math.round(scale * 100)}%
          </Button>
          <Button variant="secondary" icon="fullscreen" iconOnly label="Modo foco" onClick={enterFocus} disabled={step !== 'Desenhar'} />
        </div>
      </header>
      <div className="app-body">
        {step === 'Esqueleto' || step === 'Animar' ? (
          <ToolRail tools={RIG_TOOLS[step === 'Animar' ? 'Animar' : 'Esqueleto'].map((t) => ({ ...t, disabled: !rig }))} active={rigMode} onSelect={(m) => setRigMode(m as RigMode)} />
        ) : (
        <ToolRail
          tools={step === 'Rosto' ? FOCUS_TOOLS : TOOLS}
          active={mode === 'paint' ? tools.tool : mode}
          onSelect={selectTool}
          divideAfter={step === 'Rosto' ? undefined : 5}
          footer={
            <>
              <span className="app-rail-divider" role="separator" />
              <ColorTool color={tools.color} name={colorName(tools.color)} onClick={openColors} />
            </>
          }
        />
        )}
        <div className="app-center">
        <main className="app-stage" aria-label="Palco">
          <Surface
            ref={surface}
            engine={doc.engine}
            scene={doc.scene}
            tree={tree}
            frame={frame}
            onion={step === 'Esqueleto' || step === 'Rosto' || tweenView ? null : onionNow}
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
            marks={marks}
            onLasso={onLasso}
            onMove={onMove}
            onPivot={setPivot}
            rigView={rigView}
            faceNow={faceNow}
            sketch={sketchNow}
            tween={tweenView}
            onPick={onPickLine}
            onJoint={setJoint}
            onRest={onRest}
            onPose={onPose}
            onRigTap={clearTest}
          />
          {step === 'Esqueleto' && rig && (
            <div className="app-stage-chips">
              {joint && rig.doubts.includes(joint) ? (
                <span className="am-chip am-doubt-chip">
                  {rig.doubts.length} para conferir
                  <Button variant="ghost" icon="check" onClick={() => sureJoint(joint)}>Está certa</Button>
                </span>
              ) : (
                <DoubtChip count={rig.doubts.length} onNext={nextRigDoubt} />
              )}
              <Toggle checked={mesh} onChange={setMesh}>Mostrar malha</Toggle>
            </div>
          )}
          {step === 'Rosto' && (faceDraw || playing || !face?.voice) && (
            <div className="app-stage-chips">
              {faceDraw && drawTrack !== null ? (
                <span className="am-chip">
                  Desenhando: {lookName(faceDraw.key)}{faceDraw.part === 'boca' ? '' : ` · ${PARTS[faceDraw.part].name}`}
                  <Button variant="ghost" icon="check" onClick={() => setFaceDraw(null)}>Pronto</Button>
                </span>
              ) : (
                <span className="am-chip">{playing ? 'Tocando' : 'Escolha no painel o que desenhar'}</span>
              )}
            </div>
          )}
          {tweenView && tw && (
            <div className="app-stage-chips">
              {tw.swap ? <span className="am-chip">{pickNow?.a !== undefined ? 'Toque no traço azul certo' : 'Toque no traço laranja certo'}</span> : tw.playing ? <span className="am-chip">Prévia</span> : <DoubtChip count={doubtful.length} onNext={() => {
                const p = nextPair();
                if (!p) return;
                editTween({ pick: p });
                surface.current?.centerOn(midOf(p));
              }} />}
            </div>
          )}
          {!focus && mode === 'paint' && step !== 'Esqueleto' && step !== 'Rosto' && !tweenView && (
            <div className="app-stage-chips">
              <OnionSkin before={onion[0]} after={onion[1]} onChange={changeOnion} />
            </div>
          )}
          {step === 'Desenhar' && mode === 'laco' && (
            <div className="app-stage-chips app-stage-bar">
              {suggest ? (
                <SelectionBar kind="suggest" text={suggest.text} onDismiss={() => setSuggest(null)} onComplete={completeSeam} />
              ) : sel && sel.pieces > 0 ? (
                <SelectionBar
                  kind="selecting"
                  areas={sel.pieces === 1 ? '1 área' : `${sel.pieces} áreas`}
                  doubts={sel.doubts.length}
                  onNextDoubt={nextDoubt}
                  onClear={clearSel}
                  onSeparate={() => setPicking(true)}
                />
              ) : (
                <span className="am-chip">Toque numa parte do desenho ou arraste em volta dela</span>
              )}
            </div>
          )}
          {step === 'Desenhar' && mode === 'mover' && (
            <div className="app-stage-chips">
              <Segmented
                label="Como o Mover mexe"
                options={[
                  { value: 'girar', label: 'Girar' },
                  { value: 'arrastar', label: 'Arrastar' },
                ]}
                value={moveMode}
                onChange={(v) => setMoveMode(v as MoveMode)}
              />
              {pivotNow?.auto && (
                <span className="am-chip am-doubt-chip">
                  {pivotNow.label} · Confira
                  <Button variant="ghost" icon="check" onClick={() => setPivot(pivotNow)}>Está certo</Button>
                </span>
              )}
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
        {step === 'Esqueleto' && rig && (
          <section className="app-timeline" aria-label="Teste o esqueleto">
            <div className="am-row">
              <h2 className="t-title-sm">Teste o esqueleto</h2>
              <span className="t-body-sm app-muted">Toque numa pose para ver se o desenho dobra bem. Nada disso entra na animação.</span>
            </div>
            <div className="app-poses-scroll">
              <PoseCards kind={rig.kind} view={rig.view} value={test?.id ?? 'em-pe'} onPick={runTest} />
            </div>
          </section>
        )}
        {!focus && step !== 'Esqueleto' && (
          <section className="app-timeline" aria-label="Linha do tempo">
            {step === 'Rosto' ? (
              <FrameControls view frame={frame} total={shownTotal} time={seconds(frame, fps)} playing={playing} onPrev={prevFrame} onPlay={togglePlay} onNext={nextFrame} fps={fps} onFps={changeFps} />
            ) : step === 'Animar' && rig ? (
              <FrameControls
                poses
                frame={frame}
                total={shownTotal}
                time={seconds(frame, fps)}
                playing={playing}
                onPrev={prevFrame}
                onPlay={togglePlay}
                onNext={nextFrame}
                onNew={newPose}
                onDelete={poseHere ? deletePose : undefined}
                hold={gapAfter(rig.poses, frame) ?? undefined}
                onHold={(n) => setPoses(setGap(rig.poses, frame, n))}
                fps={fps}
                onFps={changeFps}
              />
            ) : (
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
              onBetween={openTween}
              hold={celNow?.len}
              onHold={holdFrame}
              fps={fps}
              onFps={changeFps}
              disabled={!canEdit}
            />
            )}
            <Timeline
              tracks={timelineTracks}
              lanes={lanes}
              wave={wave}
              count={cols}
              current={frame}
              onFrame={(f) => {
                setPlaying(false);
                if (step === 'Rosto') setFaceDraw(null);
                goFrame(f);
              }}
              onTrack={(tid) => {
                closeOptions();
                if (Number(tid) === rig?.id) return goStep('Animar');
                setSelected(Number(tid));
              }}
            />
            {guide3 < 6 && step !== 'Rosto' && <TimelineLegend />}
          </section>
        )}
        </div>
        <aside className="app-panel" aria-label="Painel">
          {step === 'Esqueleto' && (
            <SkeletonPanel
              rig={rig}
              kind={rigKind}
              onKind={pickKind}
              view={saidView}
              onView={changeView}
              onTurn={() => rig && changeView(rig.view, true)}
              onBuild={() => makeRig(rig?.kind ?? rigKind)}
              onOk={rigOk}
              joint={joint}
              mirror={mirror}
              onMirror={setMirror}
              layers={drawnLayers}
              bones={rigBones}
              onLayer={(l) => setBinding(l.id)}
              onDelete={deleteRig}
            />
          )}
          {step === 'Rosto' && (
            <FacePanel
              guide={guide6}
              onGuide={advance6}
              mouthReady={mouthsDone.includes('X')}
              hasMouthLayer={!!mouthLayer}
              draw={faceDraw}
              drawDone={!!faceDraw && has(lookOf(parts.get(faceDraw.part), faceDraw.key))}
              mouths={mouthsDone}
              moods={moodsDone}
              parts={faceDraw && !MOUTHS.some((m) => m.id === faceDraw.key) ? moodParts(faceDraw.key as Mood).map((part): PartState => ({ part, state: !parts.has(part) ? 'sem' : has(lookOf(parts.get(part), faceDraw.key)) ? 'pronto' : 'falta' })) : []}
              thumb={mouthThumb}
              onMouth={pickMouth}
              onMood={pickMood}
              onPart={pickFacePart}
              onCreateMouth={createMouth}
              onChooseMouth={() => setAsking(true)}
              onLasso={() => {
                goStep('Desenhar');
                setMode('laco');
              }}
              onSuggest={applySuggestion}
              onAll={completeMouths}
              onErase={eraseLook}
              face={face}
              pick={pick}
              pickKey={pickKey}
              onPickKey={setPickKey}
              onPickEdge={(side, f) => dragEdge(side, f, true)}
              onPickClose={() => setPick(null)}
              voice={voice.state}
              problem={voice.problem}
              onRecord={() => {
                setPlaying(false);
                void voice.record();
              }}
              onStop={() => void voice.stop()}
              onImport={() => {
                setPlaying(false);
                void voice.importFile();
              }}
              onListen={() => {
                if (!playing) setFrame(voiceFrom);
                togglePlay();
              }}
              onDelete={deleteVoice}
              onSync={(text) => void voice.resync(text)}
              onStart={{ value: voiceFrom + 1, set: (v) => editFace((f) => moveVoice(f, (v - 1) * R)) }}
              onBlink={(blink) => editFace((f) => ({ ...f, blink }))}
              onNod={(nod) => editFace((f) => ({ ...f, nod }))}
              hasRig={!!rig}
              hasBlink={hasBlink}
              onPlay={togglePlay}
              onExport={openExport}
            />
          )}
          {step === 'Animar' && rig && (
            <Segmented
              label="Como animar"
              value={animTab}
              onChange={(v) => {
                setAnimTab(v);
                setMoving(null);
              }}
              options={[{ value: 'movimentos', label: 'Movimentos' }, { value: 'poses', label: 'Poses' }]}
            />
          )}
          {step === 'Animar' && rig && animTab === 'movimentos' && (
            <MotionPanel
              rig={rig}
              motion={motion}
              onPick={(m) => {
                setPlaying(false);
                setMoving((was) => (was?.id === m.id && was.on ? { id: m.id, on: false } : { id: m.id, on: true }));
              }}
              options={motionOpts}
              onOptions={(o) => {
                setMotionOpts((was) => ({ ...was, ...o }));
                setMoving((m) => m && { ...m, on: true });
              }}
              frame={frame}
              span={motionNext}
              lost={motionLost}
              onApply={applyNow}
              onView={() => goStep('Esqueleto')}
              onPoses={() => setAnimTab('poses')}
              onPlay={togglePlay}
            />
          )}
          {step === 'Animar' && rig && animTab === 'poses' && (
            <PosePanel
              rig={rig}
              guide={guide5}
              pose={pose ?? REST_POSE}
              joint={joint}
              hasKey={poseHere}
              pin={pin}
              onPin={setPin}
              onFlip={flipJoint}
              onReset={() => onPose(REST_POSE)}
              onNew={newPose}
              onPlay={togglePlay}
            />
          )}
          {tw && twEnds && (plan || tw.done) && (
            <TweenPanel
              tween={plan ?? NO_TWEEN}
              from={twEnds.a.at}
              to={twEnds.b.at}
              room={roomBetween(twEnds.a, twEnds.b)}
              pick={tw.pick}
              doubts={{ count: doubtful.length, now: doubtful.some((p) => p.a === pickNow?.a) }}
              swapping={tw.swap}
              onOk={pairOk}
              onSwap={() => editTween({ swap: true, playing: false })}
              onAlone={pairAlone}
              onCancelSwap={() => editTween({ swap: false })}
              at={tw.at}
              onAt={(at) => editTween({ at, playing: false })}
              playing={tw.playing}
              onPreview={() => editTween({ playing: !tw.playing, swap: false })}
              n={tw.n}
              onN={(k) => editTween({ n: k })}
              ease={tw.ease}
              onEase={(k) => editTween({ ease: k })}
              onGenerate={generate}
              again={twEnds.node.cels.some((c) => c.gen && c.at > twEnds.a.at && c.at < twEnds.b.at)}
              done={tw.done}
              onPlay={togglePlay}
              onFix={() => {
                setPlaying(false);
                // Um gerado que virou desenho da pessoa é o novo vizinho: abre de novo a partir do quadro atual.
                openTween();
              }}
              onClose={() => setTweening(null)}
            />
          )}
          {step === 'Desenhar' && !tw && (
          <>
          <Guide
            f1={guide1}
            f2={guide2}
            f3={guide3}
            f4={guide4}
            onGuided={() => {
              startGuided();
              advance4(1);
            }}
            onLasso={() => {
              selectTool('laco');
              advance4(1);
            }}
            onMover={() => selectTool('mover')}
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
            hasRig={!!rig}
            onRig={() => goStep(rig ? 'Animar' : 'Esqueleto')}
            onFace={() => goStep('Rosto')}
          />
          {(guided || parts.size > 0) && (
            <section className="am-stack" aria-label="Monte seu personagem">
              <h2 className="t-title-sm">Monte seu personagem</h2>
              <PartPicker state={(p) => (partDone(p) ? 'done' : 'todo')} current={currentPart} onPick={pickPart} />
              <Button variant="secondary" icon="next" onClick={nextPart}>Próxima parte</Button>
            </section>
          )}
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
              onRig={() => goStep('Esqueleto')}
              onFace={() => goStep('Rosto')}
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
          </>
          )}
        </aside>
      </div>
      {picking && (
        <Dialog title="Que parte é essa?" onClose={() => setPicking(false)} actions={<Button variant="secondary" onClick={() => setPicking(false)}>Cancelar</Button>}>
          <p className="t-body app-muted">A parte vai para uma camada própria, acima desta, com o ponto de giro no lugar certo.</p>
          <PartPicker onPick={separate} label="Escolha a parte" />
        </Dialog>
      )}
      {askKind && rig && (
        <Dialog
          title={`Trocar para ${RIGS[askKind].name}?`}
          onClose={() => setAskKind(null)}
          actions={
            <>
              <Button variant="secondary" onClick={() => setAskKind(null)}>Cancelar</Button>
              <Button
                variant="primary"
                onClick={() => {
                  setAskKind(null);
                  makeRig(askKind);
                }}
              >
                Trocar o esqueleto
              </Button>
            </>
          }
        >
          <p className="t-body">Os ossos mudam, então {rig.poses.length === 1 ? 'a pose gravada sai' : `as ${rig.poses.length} poses gravadas saem`} da animação. Dá para desfazer.</p>
        </Dialog>
      )}
      {asking && (
        <Dialog title="Qual camada é a boca?" onClose={() => setAsking(false)} actions={<Button variant="secondary" onClick={() => setAsking(false)}>Cancelar</Button>}>
          <p className="t-body app-muted">Escolha a camada que tem só a boca. Se ela está no mesmo desenho do rosto, separe antes com o Laço.</p>
          <PropertyList items={faceChoices.map((n) => ({ id: n.id, name: n.name, value: 'É esta', onPick: () => chooseMouth(n) }))} />
          {!faceChoices.length && <p className="t-body">Nenhuma camada com desenho está livre para ser a boca.</p>}
        </Dialog>
      )}
      {binding !== null && (
        <Dialog
          title="Com que parte ela anda?"
          onClose={() => setBinding(null)}
          actions={
            <>
              <Button variant="ghost" onClick={() => bindTo('solto')}>Deixar parada</Button>
              <Button variant="secondary" onClick={() => setBinding(null)}>Cancelar</Button>
            </>
          }
        >
          <p className="t-body app-muted">“{find(tree, binding)?.node.name}” vai junto quando essa parte se mexe: um chapéu com a cabeça, uma espada com a mão.</p>
          <PartPicker onPick={bindTo} label="Escolha a parte" />
        </Dialog>
      )}
      {exp && (
        <ExportDialog
          format={exp.format}
          onFormat={(format) => setExp({ ...exp, format })}
          mp4Reason={exp.mp4}
          voice={exp.voice}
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
  f4,
  onGuided,
  onLasso,
  onMover,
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
  hasRig,
  onRig,
  onFace,
}: {
  f1: number;
  f2: number;
  f3: number;
  f4: number;
  onGuided: () => void;
  onLasso: () => void;
  onMover: () => void;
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
  hasRig: boolean;
  onRig: () => void;
  onFace: () => void;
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
      text: `Repita até a bolinha chegar no chão: “Quadro novo” e desenhe. Com 4 quadros ela já cai (agora: ${Math.min(frames, 4)} de 4). Atalho: com só dois desenhos, “Gerar o meio” faz os outros.`,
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
  // Fase 4: separar o personagem em partes.
  const parts: { title: string; text: string; action?: ReactNode; secondary?: ReactNode }[] = [
    {
      title: 'Separe o personagem em partes',
      text: 'Cada parte numa camada, com o ponto onde ela gira. Monte do zero, parte por parte, ou separe um desenho que já está pronto.',
      action: <Button variant="primary" icon="user" onClick={onGuided} style={full}>Montar do zero</Button>,
      secondary: <Button variant="ghost" icon="lasso" onClick={onLasso} style={full}>Separar um desenho</Button>,
    },
    {
      title: 'Uma parte de cada vez',
      text: 'Montando do zero: desenhe a parte marcada em “Monte seu personagem” e toque em “Próxima parte”. Separando: com o Laço, toque dentro do braço (ele fica roxo com o contorno) e depois em “Separar como parte”.',
    },
    {
      title: 'Gire no ponto certo',
      text: 'No Mover, arraste o desenho: ele gira em volta do ponto marcado (ombro, cotovelo…). Se o ponto estiver fora do lugar, arraste ele, ou toque em “Está certo”.',
      action: <Button variant="primary" icon="move" onClick={onMover} style={full}>Usar o Mover</Button>,
    },
  ];
  if (f4 < parts.length) {
    const st = parts[f4];
    return <GuideCard step={f4 + 1} of={parts.length + 1} title={st.title} text={st.text} action={st.action} secondary={st.secondary} />;
  }
  return (
    <GuideCard
      step={4}
      of={4}
      title={hasRig ? 'O personagem já tem ossos' : 'Partes prontas'}
      text={hasRig ? 'Em Animar, arraste a mão ou o pé e grave as poses: o Animô desenha o meio.' : 'Agora o esqueleto liga tudo: o Animô acha as juntas no desenho e o personagem se mexe inteiro.'}
      action={<Button variant="primary" icon="bone" onClick={onRig} style={full}>{hasRig ? 'Ir para Animar' : 'Montar o esqueleto'}</Button>}
      secondary={<Button variant="ghost" icon="face" onClick={onFace} style={full}>Fazer ele falar</Button>}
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
