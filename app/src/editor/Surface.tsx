// A folha no palco: recebe a S Pen e os dedos, manda os pontos para o motor e
// mostra o resultado. Tudo que acontece durante o traço fica em refs (sem
// re-render do React), para o traço sair na hora.
//
// Caneta: desenha. Botão lateral ou ponta de borracha: borracha enquanto aperta.
// Um dedo: desenha (se o ajuste deixar) ou move a folha.
// Dois dedos: move, gira e dá zoom. Toque rápido com dois dedos desfaz, com três refaz.
// Palma: ignorada enquanto a caneta está perto ou acabou de sair, e contatos largos.
// Balde: encosta e segura para ver a área; solta para pintar. Arrastar muda o ponto.
// Laço: tocar escolhe uma área (o motor decide o que entra); arrastar desenha o laço.
// Mover: arrastar gira em volta do ponto de giro (ou move); arrastar o ponto muda ele de lugar.
//
// Esqueleto: arrastar uma junta muda o lugar dela (ajustar) ou mexe o personagem
// (posar). Um dedo fora das juntas move a folha.
//
// Cada camada do motor tem um canvas com os pixels dela. Na tela juntamos tudo
// (compose.ts) no quadro atual. O que fica abaixo e acima da camada em uso vai
// para dois canvases guardados, então durante o traço só a camada em uso é
// refeita. O onion skin (desenhos vizinhos da camada em uso, tingidos) fica
// entre o de baixo e a camada em uso, também guardado.
import { useEffect, useImperativeHandle, useRef, type Ref } from 'react';
import { applyMatrix, rotation, translation, type Box } from '../lib/parts';
import type { Sketch } from '../lib/suggest';
import type { Line, TP, TweenFrame } from '../lib/inbetween';
import { DoubtMarker } from '../ui/animation';
import { SkeletonOverlay, tagWidth } from '../ui/rig';
import { engineParams, hexToRgb, type BucketSettings, type BrushId, type BrushSettings } from '../lib/brushes';
import { layerPixels, pixelsAt, type Engine, type Scene } from '../lib/engine';
import { withNod, type LookKey } from '../lib/face';
import { find, findFace, findRig, stageOf, targetOf, visibleBottomUp, type LayerId, type Node, type RigLayer, type Tree } from '../lib/layers';
import { RIGS, REST_POSE, dragTo, grab, hit, isRest, jointDef, mirrorPoint, poseAt, shortJoint, solve, turnOf, type Grab, type JointId, type Pose, type Rest } from '../lib/rig';
import { neighbors } from '../lib/timeline';
import { colors as tokenColors } from '../design/tokens';
import { fit, pan, pinch, snapRotation, tapEnd, tapMove, tapStart, toScreen, toSheet, zoomAt, type Pt, type TapTracker, type View } from '../lib/view';
import { Poser } from './poser';
import { Scratch, composeList, composeUnit, idsOf, rootUnits, unitOf, type Sources } from './compose';

export interface BrushNow {
  id: BrushId;
  settings: BrushSettings;
  color: string;
  erase: boolean;
}

export type MoveMode = 'girar' | 'arrastar';

export type ToolNow =
  | { kind: 'brush'; brush: BrushNow }
  | { kind: 'bucket'; color: string; settings: BucketSettings }
  | { kind: 'lasso' }
  | { kind: 'move'; mode: MoveMode }
  | { kind: 'rig'; mode: RigMode; pin: boolean; mirror: boolean }
  /** Tocar num traço (Gerar o meio). */
  | { kind: 'pick' }
  /** Só olhar: `say` diz por que não desenha. */
  | { kind: 'view'; say: string };

/** Velocidade do projeto e, na etapa Rosto, o desenho escolhido (ver Stage em layers.ts). */
export interface FaceNowProps {
  fps: number;
  look?: LookKey | null;
  track?: LayerId;
}
const SEE_FRAME: FaceNowProps = { fps: 12 };

/** Ajustar juntas, mover o esqueleto (sem mexer no desenho), posar, mover o corpo. */
export type RigMode = 'juntas' | 'esqueleto' | 'posar' | 'corpo';

/** O esqueleto na folha. */
export interface RigView {
  rig: RigLayer;
  /** Desenhar os ossos por cima. */
  show: boolean;
  /** A pose na tela (null: o desenho como foi feito). */
  pose: Pose | null;
  /** Tocando: guarda as partes dobradas. */
  keep: boolean;
  /** A pose está passando (teste): basta o rascunho. */
  moving: boolean;
  joint: JointId | null;
  /** Mostrar as dúvidas (na etapa Esqueleto). */
  doubts: boolean;
  /** Mostrar o giro na etiqueta. */
  turn: boolean;
  mesh: boolean;
}

/** O que o Laço e o Mover mostram por cima da folha. */
export interface Marks {
  /** Muda a cada mudança da seleção no motor (0: nada selecionado). */
  sel: number;
  /** Linha que a Sugestão do Animô quer completar (trechos [y, x0, x1, …]). */
  seam: Uint32Array | null;
  /** O que ficou em dúvida (px da folha): áreas do laço, pares de traços. Sem `name`: "Esta área"; vazio: só o anel. */
  doubts: (Pt & { name?: string })[];
  /** Ponto de giro da parte selecionada (com a ferramenta Mover). */
  pivot: { x: number; y: number; label: string; auto: boolean } | null;
}

/** "Gerar o meio" na folha: os dois desenhos com as cores do onion skin e o meio por cima. */
export interface TweenView {
  a: Line[];
  b: Line[];
  mid: TweenFrame;
  /** Mostrar os dois desenhos (na prévia, só o meio). */
  ends: boolean;
  /** Traços do par escolhido. */
  pick: { a?: string; b?: string } | null;
  /** Camadas do motor que dão lugar a eles. */
  hide: Set<LayerId>;
}

/** Raio (px da tela) para pegar uma junta e um osso. */
const JOINT_PX = { pen: 24, touch: 30 };
const BONE_PX = { pen: 12, touch: 16 };
/** Até isso (px da tela) é um toque na junta, não um arraste. */
const RIG_TAP_PX = 5;

const NO_MARKS: Marks = { sel: 0, seam: null, doubts: [], pivot: null };

export interface StrokeDone {
  brush: BrushId;
  color: string;
  erase: boolean;
  params: number[];
  points: Float32Array;
}

export interface FillDone {
  color: string;
  runs: Uint32Array;
  /** A área encostou na borda da folha (pode ter vazado). */
  border: boolean;
}

export interface RefImage {
  img: CanvasImageSource;
  w: number;
  h: number;
}

export interface Onion {
  before: number;
  after: number;
}

export interface SurfaceHandle {
  fit(): void;
  zoomBy(factor: number): void;
  /** O motor mudou fora de um traço (desfazer, abrir): redesenha. */
  invalidate(): void;
  thumbnail(maxW: number): Promise<Blob | null>;
  /** Desenha a miniatura de uma camada ou pasta (no quadro atual) num canvas do painel. */
  paintThumb(node: Node, canvas: HTMLCanvasElement, frame?: number, box?: Box): void;
  /**
   * Um quadro inteiro para exportar: fundo `sheet` do tema claro, sem o
   * personagem original e sem onion skin, na escala `k`. `area`: só um
   * pedaço (o vídeo em pé), que pode passar da borda.
   */
  renderFrame(frame: number, ctx: CanvasRenderingContext2D, k: number, area?: Box): void;
  /** Leva o ponto (px da folha) para o meio do palco, sem mudar o zoom. */
  centerOn(p: Pt): void;
  /** Aproxima o palco de um pedaço da folha (a boca, um olho). */
  zoomTo(box: Box): void;
}

const PALM_PX = 45;
const PEN_GRACE_MS = 300;
const FINGER_PRESSURE = 0.6;
/** Segundo dedo antes disso: o traço do primeiro dedo era o começo de um gesto. */
const FINGER_STROKE_GRACE_MS = 300;
/** Até isso (px da tela) o laço conta como toque. */
const LASSO_TAP_PX = 10;
/** Raio (px da tela) para pegar o ponto de giro. */
const PIVOT_GRAB_PX = 30;

interface Live {
  pointerId: number;
  type: string;
  started: number;
  brush: BrushNow;
  layer: LayerId;
  params: number[];
  points: number[];
}

interface Lasso {
  pointerId: number;
  type: string;
  start: Pt;
  far: number;
  pts: number[];
}

interface Moving {
  pointerId: number;
  type: string;
  /** Arrastando o ponto de giro, ou o desenho. */
  what: 'pivot' | 'drawing';
  mode: MoveMode;
  start: Pt;
  pivot: Pt;
  now: Pt;
  m: number[];
  ids: LayerId[];
}

interface Posing {
  pointerId: number;
  type: string;
  mode: RigMode;
  joint: JointId | null;
  grab: Grab;
  at0: Pt;
  start: Pt;
  moved: boolean;
  pin: boolean;
  mirror: boolean;
  rest: Rest;
  pose: Pose | null;
}

interface Fill {
  pointerId: number;
  type: string;
  started: number;
  layer: LayerId;
  color: string;
  settings: BucketSettings;
  sample: Uint32Array;
  /** Tem área calculada para o ponto atual. */
  ok: boolean;
  border: boolean;
}

export function Surface({
  engine,
  scene,
  tree,
  frame,
  onion,
  selected,
  refImage,
  getTool,
  prepare,
  fingerDraws,
  onPen,
  onStroke,
  onFill,
  onBlocked,
  onUndo,
  onRedo,
  onView,
  onInteract,
  latency,
  marks = NO_MARKS,
  onLasso,
  onMove,
  onPivot,
  rigView = null,
  faceNow = SEE_FRAME,
  sketch = null,
  tween = null,
  home = null,
  backdrop = null,
  onPick,
  onJoint,
  onRest,
  onPose,
  onRigTap,
  ref,
}: {
  engine: Engine;
  scene: Scene;
  tree: Tree;
  /** Quadro da animação na folha. */
  frame: number;
  /** Desenhos vizinhos à mostra (null: desligado, ou tocando). */
  onion: Onion | null;
  /** Camada selecionada no painel. */
  selected: LayerId | null;
  refImage: RefImage | null;
  /** `eraser`: a caneta pediu a borracha (botão lateral). */
  getTool: (eraser: boolean) => ToolNow;
  /**
   * Antes do traço ou do balde: pode criar o desenho no quadro vazio e a
   * camada de cor, e devolver a árvore nova.
   */
  prepare?: (kind: 'stroke' | 'fill') => Tree | void;
  fingerDraws: boolean;
  onPen: () => void;
  onStroke: (layer: LayerId, s: StrokeDone, record: number) => void;
  onFill: (layer: LayerId, f: FillDone, record: number) => void;
  /** Não deu para pintar (camada travada, escondida, pasta selecionada…). */
  onBlocked: (message: string) => void;
  onUndo: () => void;
  onRedo: () => void;
  /** `moved`: a pessoa mexeu na vista (não é mais a de partida). */
  onView?: (v: View, moved: boolean) => void;
  onInteract?: () => void;
  latency: boolean;
  marks?: Marks;
  /** Laço: um toque (pts = [x, y]) ou o contorno desenhado, em px da folha. */
  onLasso?: (kind: 'tap' | 'lasso', pts: number[]) => void;
  /** Mover: soltou depois de girar/mover. `m`: matriz do canvas. */
  onMove?: (m: number[], mode: MoveMode) => void;
  /** Mover: o ponto de giro foi arrastado para `p`. */
  onPivot?: (p: Pt) => void;
  rigView?: RigView | null;
  /** A boca ou a expressão na tela: a do quadro, ou a que está sendo desenhada. */
  faceNow?: FaceNowProps;
  /** Sugestão tracejada da boca ou da expressão. */
  sketch?: Sketch | null;
  tween?: TweenView | null;
  /** A área que enche o palco (modo guiado), no lugar da folha inteira com margem. */
  home?: Box | null;
  /** Desenho de apoio por baixo de tudo (o molde): só na tela. */
  backdrop?: ((ctx: CanvasRenderingContext2D) => void) | null;
  /** Tocou na folha com a ferramenta `pick`: o ponto e o alcance, em px da folha. */
  onPick?: (p: Pt, reach: number) => void;
  /** Tocou (ou começou a arrastar) uma junta. */
  onJoint?: (id: JointId | null) => void;
  /** Ajustou o lugar das juntas (`moved`: as que saíram do lugar). */
  onRest?: (rest: Rest, moved: JointId[]) => void;
  /** Soltou o personagem numa pose nova. */
  onPose?: (pose: Pose) => void;
  /** Tentou ajustar com uma pose de teste na tela: volta para o desenho. */
  onRigTap?: () => void;
  ref?: Ref<SurfaceHandle>;
}) {
  const box = useRef<HTMLDivElement>(null);
  const cv = useRef<HTMLCanvasElement>(null);
  const meter = useRef<HTMLDivElement>(null);
  const marksSvg = useRef<SVGSVGElement>(null);
  const rigSvg = useRef<SVGSVGElement>(null);
  // Props que mudam sem recriar os ouvintes.
  const props = useRef({ tree, frame, onion, selected, refImage, getTool, prepare, fingerDraws, onPen, onStroke, onFill, onBlocked, onUndo, onRedo, onView, onInteract, latency, marks, onLasso, onMove, onPivot, rigView, faceNow, sketch, tween, home, backdrop, onPick, onJoint, onRest, onPose, onRigTap });
  props.current = { tree, frame, onion, selected, refImage, getTool, prepare, fingerDraws, onPen, onStroke, onFill, onBlocked, onUndo, onRedo, onView, onInteract, latency, marks, onLasso, onMove, onPivot, rigView, faceNow, sketch, tween, home, backdrop, onPick, onJoint, onRest, onPose, onRigTap };
  const api = useRef<SurfaceHandle | null>(null);

  useImperativeHandle(ref, () => ({
    fit: () => api.current?.fit(),
    zoomBy: (f) => api.current?.zoomBy(f),
    invalidate: () => api.current?.invalidate(),
    thumbnail: (w) => api.current?.thumbnail(w) ?? Promise.resolve(null),
    paintThumb: (n, c, f, b) => api.current?.paintThumb(n, c, f, b),
    zoomTo: (b) => api.current?.zoomTo(b),
    renderFrame: (f, c, k, area) => api.current?.renderFrame(f, c, k, area),
    centerOn: (p) => api.current?.centerOn(p),
  }));

  useEffect(() => {
    const el = cv.current!;
    const host = box.current!;
    const W = scene.width();
    const H = scene.height();
    const ctx = el.getContext('2d', { desynchronized: true })!;
    const canvas = () => {
      const c = document.createElement('canvas');
      c.width = W;
      c.height = H;
      return c;
    };
    // Pixels de cada camada do motor.
    const layers = new Map<LayerId, { cv: HTMLCanvasElement; ctx: CanvasRenderingContext2D; img: ImageData | null; ptr: number }>();
    const scratch = new Scratch(W, H);
    // O que fica abaixo e acima da camada em uso, já juntos.
    const below = canvas();
    const above = canvas();
    const cache = { tree: null as Tree | null, now: null as FaceNowProps | null, frame: -1, active: -2, ref: null as RefImage | null, units: [] as Node[][], belowIds: new Set<LayerId>(), aboveIds: new Set<LayerId>(), belowOk: false, aboveOk: false, pose: undefined as Pose | null | undefined };
    const poser = new Poser(engine, scene);
    /** Mudou no motor e ainda não foi para a tela. */
    const stale = new Set<LayerId>();
    let posing: Posing | null = null;
    // Onion skin já tingido.
    const onionCv = canvas();
    const onionCache = { key: '', tree: null as Tree | null, ids: new Set<LayerId>(), on: false };
    // Prévia do balde.
    const overlay = canvas();
    const octx = overlay.getContext('2d')!;
    let overlayOn = false;
    // Seleção do laço e a linha sugerida, já pintadas.
    const selCv = canvas();
    const marksCache = { sel: -1, seam: null as Uint32Array | null, seamPts: [] as number[], selRect: null as number[] | null, color: '' };
    // Prévia do Mover: as camadas do desenho já giradas.
    const movedCv = new Map<LayerId, HTMLCanvasElement>();
    let dpr = window.devicePixelRatio || 1;
    let size = { w: 0, h: 0 };
    let view: View = { tx: 0, ty: 0, scale: 1, rot: 0 };
    let fitted = false;
    let raf = 0;
    let colors: { sheet: string; line: string; muted: string; accent: string; prev: string; next: string; skeleton: string; onion: number; selection: string; selOpacity: number; suggest: string; suggestOpacity: number } = {
      sheet: tokenColors.light.sheet,
      line: tokenColors.light['sheet-line'],
      muted: tokenColors.light['ink-muted'],
      accent: tokenColors.light.accent,
      prev: tokenColors.light['onion-prev'],
      next: tokenColors.light['onion-next'],
      skeleton: tokenColors.light.skeleton,
      onion: 0.45,
      selection: tokenColors.light.selection,
      selOpacity: 0.3,
      suggest: tokenColors.light['suggestion-ink'],
      suggestOpacity: 0.85,
    };
    let needColors = true;

    let live: Live | null = null;
    let fill: Fill | null = null;
    let lasso: Lasso | null = null;
    let moving: Moving | null = null;
    const busy = () => !!(live || fill || lasso || moving || posing);
    let predicted: Pt[] = [];
    let hover: Pt | null = null;
    let rect = el.getBoundingClientRect();
    let lastPen = -1e9;
    const touches = new Map<number, Pt>();
    const ignored = new Set<number>();
    let gesture: { v0: View; a0: Pt; b0: Pt; ids: [number, number] } | null = null;
    let panning: { id: number; last: Pt } | null = null;
    let tap: TapTracker | null = null;
    let tapView: View | null = null;
    let tapMoved = false;

    // Medidor de atraso.
    const lat = { pending: 0, samples: [] as number[], engine: [] as number[], events: 0, since: performance.now(), shown: 0 };

    let moved = false;
    const emitView = () => props.current.onView?.(view, moved);
    /** A vista de partida: a folha inteira com margem, ou `home` enchendo o palco. */
    const homeView = (w: number, h: number): View => {
      const b = props.current.home;
      if (!b) return fit(W, H, w, h);
      const k = Math.min(w / b.w, h / b.h);
      return { scale: k, rot: 0, tx: w / 2 - (b.x + b.w / 2) * k, ty: h / 2 - (b.y + b.h / 2) * k };
    };
    const local = (e: { clientX: number; clientY: number }): Pt => ({ x: e.clientX - rect.left, y: e.clientY - rect.top });

    const readColors = () => {
      const cs = getComputedStyle(host);
      const v = (n: string, d: string) => cs.getPropertyValue(n).trim() || d;
      colors = {
        sheet: v('--sheet', colors.sheet),
        line: v('--sheet-line', colors.line),
        muted: v('--ink-muted', colors.muted),
        accent: v('--accent', colors.accent),
        prev: v('--onion-prev', colors.prev),
        next: v('--onion-next', colors.next),
        skeleton: v('--skeleton', colors.skeleton),
        onion: Number(v('--opacity-onion', String(colors.onion))) || 0.45,
        selection: v('--selection', colors.selection),
        selOpacity: Number(v('--opacity-selection', String(colors.selOpacity))) || 0.3,
        suggest: v('--suggestion-ink', colors.suggest),
        suggestOpacity: Number(v('--opacity-suggestion', String(colors.suggestOpacity))) || 0.85,
      };
      needColors = false;
    };

    const layerCanvas = (id: LayerId) => {
      let l = layers.get(id);
      if (!l) {
        if (!scene.has_layer(id)) return null;
        const cv = canvas();
        l = { cv, ctx: cv.getContext('2d')!, img: null, ptr: 0 };
        layers.set(id, l);
        upload(id, 0, 0, W, H);
      }
      return l;
    };

    const upload = (id: LayerId, x: number, y: number, w: number, h: number) => {
      const l = layers.get(id);
      if (!l) return;
      const ptr = scene.layer_ptr(id);
      if (!ptr) return;
      // A memória do WebAssembly pode crescer (e trocar de buffer): refaz a janela.
      if (!l.img || l.ptr !== ptr || l.img.data.buffer !== engine.memory.buffer) {
        const px = layerPixels(engine, scene, id);
        if (!px) return;
        l.img = new ImageData(px, W, H);
        l.ptr = ptr;
      }
      l.ctx.putImageData(l.img, 0, 0, x, y, w, h);
    };

    /** Passa para os canvases o que mudou no motor. Devolve os ids mexidos. */
    const flush = () => {
      const d = scene.take_dirty();
      const changed = new Set<LayerId>();
      for (let i = 0; i + 4 < d.length; i += 5) {
        const id = d[i];
        changed.add(id);
        if (layers.has(id)) upload(id, d[i + 1], d[i + 2], d[i + 3], d[i + 4]);
      }
      if (changed.size) poser.forget(changed);
      changed.forEach((id) => stale.add(id));
      return changed;
    };

    /** O que decide o desenho de cada camada, com a árvore de agora. */
    const stageNow = () => stageOf(props.current.tree, props.current.faceNow.fps, props.current.faceNow);

    /** A pose na tela agora (a do arraste, se tiver). */
    const poseNow = (): Pose | null => (posing?.mode === 'posar' || posing?.mode === 'corpo' ? posing.pose : null) ?? props.current.rigView?.pose ?? null;

    const sources = (skipRef = false, frame = props.current.frame, moved?: Map<LayerId, HTMLCanvasElement>, pose: Pose | null = null, keep = false, draft = false, stage = stageNow()): Sources => {
      const tree = props.current.tree;
      const rig = findRig(tree);
      const r = props.current.refImage;
      const layer = moved?.size ? (id: LayerId) => moved.get(id) ?? layerCanvas(id)?.cv ?? null : (id: LayerId) => layerCanvas(id)?.cv ?? null;
      return { layer, ref: r?.img ?? null, refSize: r ? { w: r.w, h: r.h } : null, W, H, frame, skipRef, stage, posed: rig && pose ? poser.posing(tree, rig, stage, frame, pose, keep, draft) : undefined };
    };

    /** A camada (ou o desenho) em uso agora (para separar o que muda). */
    const activeLayer = (): LayerId | null => {
      if (live) return live.layer;
      if (fill) return fill.layer;
      if (moving?.ids.length) return moving.ids[0];
      return targetOf(props.current.tree, props.current.selected, false, props.current.frame, stageNow())?.track ?? null;
    };

    /** Refaz o onion skin se mudou o quadro, a camada, os ajustes ou os desenhos vizinhos. */
    const refreshOnion = (changed: Set<LayerId>) => {
      const { tree, selected, frame: f, onion, rigView: rv } = props.current;
      if (onion && rv?.pose) return refreshPoseOnion(changed, rv.rig, onion);
      const t = onion && targetOf(tree, selected, false, f, stageNow());
      const found = t ? find(tree, t.track) : null;
      const n = found && found.node.type === 'layer' && found.node.visible ? found.node : null;
      const nb = n && onion ? neighbors(n, f, onion.before, onion.after) : { prev: [], next: [] };
      const key = [f, n?.id, nb.prev.map((c) => c.id).join(','), nb.next.map((c) => c.id).join(','), colors.prev, colors.next, colors.onion].join('|');
      let stale = key !== onionCache.key;
      for (const id of changed) if (onionCache.ids.has(id)) stale = true;
      if (!stale) return;
      onionCache.key = key;
      onionCache.ids = new Set([...nb.prev, ...nb.next].map((c) => c.id));
      const x = onionCv.getContext('2d')!;
      x.setTransform(1, 0, 0, 1, 0, 0);
      x.clearRect(0, 0, W, H);
      onionCache.on = false;
      // Do mais longe ao mais perto: o vizinho mais perto fica por cima e mais forte.
      const draw = (list: typeof nb.prev, color: string) => {
        for (let i = list.length - 1; i >= 0; i--) {
          const src = layerCanvas(list[i].id)?.cv;
          if (!src) continue;
          const y = scratch.take();
          y.drawImage(src, 0, 0);
          y.globalCompositeOperation = 'source-in';
          y.fillStyle = color;
          y.fillRect(0, 0, W, H);
          x.globalAlpha = Math.max(0.05, colors.onion - 0.15 * i);
          x.drawImage(y.canvas, 0, 0);
          scratch.give();
          onionCache.on = true;
        }
      };
      draw(nb.next, colors.next);
      draw(nb.prev, colors.prev);
      x.globalAlpha = 1;
    };

    /** Onion skin das poses: o personagem nas poses gravadas vizinhas. */
    const refreshPoseOnion = (changed: Set<LayerId>, rig: RigLayer, o: Onion) => {
      const { tree, frame: f } = props.current;
      const prev = rig.poses.filter((k) => k.at < f).reverse().slice(0, o.before);
      const next = rig.poses.filter((k) => k.at > f).slice(0, o.after);
      const key = ['pose', ...[...prev, ...next].map((k) => k.at), prev.length, colors.prev, colors.next, colors.onion].join('|');
      if (key === onionCache.key && onionCache.tree === tree && !changed.size) return;
      onionCache.key = key;
      onionCache.tree = tree;
      onionCache.ids = new Set();
      onionCache.on = prev.length + next.length > 0;
      const x = onionCv.getContext('2d')!;
      x.setTransform(1, 0, 0, 1, 0, 0);
      x.clearRect(0, 0, W, H);
      const bones = poser.bones(tree, rig);
      const only = (list: Node[]): Node[] => list.flatMap((n): Node[] => (n.type === 'group' ? [{ ...n, children: only(n.children) }] : bones.get(n.id)?.length ? [n] : []));
      const body = only(tree);
      const draw = (list: typeof prev, color: string) => {
        for (let i = list.length - 1; i >= 0; i--) {
          const y = scratch.take();
          composeList(y, body, sources(true, list[i].at, undefined, list[i].pose, true, false, filmStage()), scratch);
          y.setTransform(1, 0, 0, 1, 0, 0);
          y.globalAlpha = 1;
          y.globalCompositeOperation = 'source-in';
          y.fillStyle = color;
          y.fillRect(0, 0, W, H);
          x.globalAlpha = Math.max(0.05, colors.onion - 0.15 * i);
          x.drawImage(y.canvas, 0, 0);
          scratch.give();
        }
      };
      draw(next, colors.next);
      draw(prev, colors.prev);
      x.globalAlpha = 1;
    };

    const refreshCache = (changed: Set<LayerId>) => {
      const { tree, refImage: ref, frame: f, rigView: rv, faceNow: now } = props.current;
      const us = cache.tree === tree ? cache.units : rootUnits(tree);
      const pose = poseNow();
      // Na pose, o personagem se mexe inteiro: `above` começa na primeira camada
      // presa no esqueleto, e o fundo embaixo dela fica guardado.
      let k = pose ? -2 : unitOf(us, activeLayer());
      let cut = k < 0 ? us.length : k;
      if (pose && rv) {
        const bones = poser.bones(tree, rv.rig);
        const at = us.findIndex((u) => [...idsOf([u])].some((id) => bones.get(id)?.length));
        cut = at < 0 ? us.length : at;
        k = -2 - cut;
      }
      if (cache.pose !== pose) {
        cache.pose = pose;
        cache.aboveOk = false;
      }
      if (cache.tree !== tree || cache.now !== now || cache.active !== k || cache.ref !== ref || cache.frame !== f) {
        cache.tree = tree;
        cache.now = now;
        cache.units = us;
        cache.active = k;
        cache.ref = ref;
        cache.frame = f;
        cache.belowIds = idsOf(us.slice(0, cut));
        cache.aboveIds = idsOf(us.slice(k < 0 ? cut : k + 1));
        cache.belowOk = cache.aboveOk = false;
      }
      for (const id of changed) {
        if (cache.belowIds.has(id)) cache.belowOk = false;
        if (cache.aboveIds.has(id)) cache.aboveOk = false;
      }
      const src = sources(false, f, undefined, pose, rv?.keep && !posing, !!posing?.pose || !!rv?.moving);
      const hide = props.current.tween?.hide;
      if (hide) {
        const all = src.layer;
        src.layer = (id) => (hide.has(id) ? null : all(id));
      }
      const build = (cv: HTMLCanvasElement, list: Node[][]) => {
        const x = cv.getContext('2d')!;
        x.setTransform(1, 0, 0, 1, 0, 0);
        x.clearRect(0, 0, W, H);
        for (const u of list) composeUnit(x, u, src, scratch);
      };
      if (!cache.belowOk) {
        build(below, us.slice(0, cut));
        cache.belowOk = true;
      }
      if (!cache.aboveOk) {
        build(above, us.slice(k < 0 ? cut : k + 1));
        cache.aboveOk = true;
      }
      return src;
    };

    const render = () => {
      raf = 0;
      if (needColors) readColors();
      flush();
      const changed = new Set(stale);
      stale.clear();
      // No modo guiado a cena toca direto na tela: um pulo passa do alto da folha
      // e os canvas guardados (do tamanho dela) o cortariam.
      const film = !!props.current.home && !!props.current.rigView?.keep && !posing;
      if (film) cache.belowOk = cache.aboveOk = false;
      const src = film ? sources(true, props.current.frame, undefined, poseNow(), true) : refreshCache(changed);
      refreshOnion(changed);
      ctx.setTransform(1, 0, 0, 1, 0, 0);
      ctx.clearRect(0, 0, el.width, el.height);
      const a = view.scale * Math.cos(view.rot);
      const b = view.scale * Math.sin(view.rot);
      ctx.setTransform(dpr * a, dpr * b, -dpr * b, dpr * a, dpr * view.tx, dpr * view.ty);
      ctx.fillStyle = colors.sheet;
      ctx.fillRect(0, 0, W, H);
      ctx.lineWidth = 1 / view.scale;
      ctx.strokeStyle = colors.line;
      if (!props.current.home) ctx.strokeRect(0, 0, W, H);
      props.current.backdrop?.(ctx);
      ctx.imageSmoothingEnabled = view.scale < 2;
      if (film) composeList(ctx, props.current.tree, src, scratch);
      else ctx.drawImage(below, 0, 0);
      if (onionCache.on && props.current.onion) ctx.drawImage(onionCv, 0, 0);
      if (!film && cache.active >= 0) composeUnit(ctx, cache.units[cache.active], movedCv.size ? sources(false, props.current.frame, movedCv) : src, scratch);
      if (!film) ctx.drawImage(above, 0, 0);
      drawTween();
      drawMesh();
      if (overlayOn) {
        ctx.globalAlpha = 0.6;
        ctx.drawImage(overlay, 0, 0);
        ctx.globalAlpha = 1;
      }
      refreshMarks();
      if (marksCache.sel > 0 && !moving) ctx.drawImage(selCv, 0, 0);
      if (marksCache.seamPts.length) {
        // Tracejado com 3 px de tela, qualquer que seja o zoom.
        const d = Math.max(1, 3 / view.scale);
        ctx.globalAlpha = colors.suggestOpacity;
        ctx.fillStyle = colors.suggest;
        const pts = marksCache.seamPts;
        for (let i = 0; i < pts.length; i += 2) {
          const x = pts[i];
          const y = pts[i + 1];
          if (Math.floor((x + y) * view.scale / 6) % 2 === 0) ctx.fillRect(x + 0.5 - d / 2, y + 0.5 - d / 2, d, d);
        }
        ctx.globalAlpha = 1;
      }
      const guide = props.current.sketch;
      if (guide && !live) {
        ctx.beginPath();
        for (const l of guide.lines) l.forEach((p, i) => (i ? ctx.lineTo(p.x, p.y) : ctx.moveTo(p.x, p.y)));
        ctx.lineWidth = 3 / view.scale;
        ctx.setLineDash([7 / view.scale, 6 / view.scale]);
        ctx.strokeStyle = colors.suggest;
        ctx.globalAlpha = colors.suggestOpacity;
        ctx.stroke();
        ctx.setLineDash([]);
        ctx.globalAlpha = 1;
      }
      if (lasso && lasso.pts.length >= 4) {
        ctx.beginPath();
        ctx.moveTo(lasso.pts[0], lasso.pts[1]);
        for (let i = 2; i < lasso.pts.length; i += 2) ctx.lineTo(lasso.pts[i], lasso.pts[i + 1]);
        ctx.closePath();
        ctx.lineWidth = 2 / view.scale;
        ctx.setLineDash([6 / view.scale, 4 / view.scale]);
        ctx.strokeStyle = colors.selection;
        ctx.stroke();
        ctx.setLineDash([]);
      }
      // Pontos previstos pelo sistema: só um rascunho até o próximo quadro.
      if (live && predicted.length && !live.brush.erase) {
        const n = live.points.length;
        ctx.beginPath();
        ctx.moveTo(live.points[n - 3], live.points[n - 2]);
        for (const p of predicted) ctx.lineTo(p.x, p.y);
        ctx.lineCap = 'round';
        ctx.lineWidth = Math.max(1, live.brush.settings.size * 0.8);
        ctx.strokeStyle = live.brush.color;
        ctx.globalAlpha = live.brush.settings.opacity * 0.6;
        ctx.stroke();
        ctx.globalAlpha = 1;
      }
      // Anel da caneta pairando: mostra onde e de que tamanho vai cair o traço.
      if (hover && !busy()) {
        const t = props.current.getTool(false);
        ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
        if (t.kind === 'lasso' || t.kind === 'move' || t.kind === 'rig' || t.kind === 'view' || t.kind === 'pick') {
          // Laço, Mover e esqueleto: sem mira.
        } else if (t.kind === 'brush') {
          const r = Math.max(2, (t.brush.settings.size / 2) * view.scale);
          ctx.beginPath();
          ctx.arc(hover.x, hover.y, r, 0, Math.PI * 2);
          ctx.lineWidth = 1;
          ctx.strokeStyle = colors.sheet;
          ctx.stroke();
          ctx.beginPath();
          ctx.arc(hover.x, hover.y, r + 1, 0, Math.PI * 2);
          ctx.strokeStyle = colors.muted;
          ctx.stroke();
        } else {
          // Mira do balde: o ponto exato que vai ser olhado.
          ctx.lineWidth = 1;
          ctx.strokeStyle = colors.muted;
          ctx.beginPath();
          ctx.moveTo(hover.x - 7, hover.y);
          ctx.lineTo(hover.x + 7, hover.y);
          ctx.moveTo(hover.x, hover.y - 7);
          ctx.lineTo(hover.x, hover.y + 7);
          ctx.stroke();
        }
      }
      placeMarks();
      placeRig();
      if (lat.pending) {
        lat.samples.push(performance.now() - lat.pending);
        if (lat.samples.length > 240) lat.samples.shift();
        lat.pending = 0;
      }
      if (props.current.latency) showMeter();
    };

    /** Pinta a seleção (miolo claro e borda) e a linha sugerida (tracejada) quando mudam. */
    const refreshMarks = () => {
      const m = props.current.marks;
      const recolor = marksCache.color !== colors.selection;
      if (m.sel !== marksCache.sel || recolor) {
        const x = selCv.getContext('2d')!;
        if (marksCache.selRect) x.clearRect(marksCache.selRect[0], marksCache.selRect[1], marksCache.selRect[2], marksCache.selRect[3]);
        marksCache.selRect = null;
        const info = m.sel > 0 ? scene.sel_info() : new Int32Array(0);
        if (info.length >= 4) {
          const [r, g, b] = hexToRgb(colors.selection);
          const px = pixelsAt(engine, scene, scene.sel_overlay(r, g, b, 255)).slice();
          const inner = Math.round(colors.selOpacity * 255);
          // Borda de 2 px: pixel selecionado com um vizinho de fora a até 2 px.
          const [x0, y0, w, h] = [info[0], info[1], info[2], info[3]];
          const on = (xx: number, yy: number) => xx >= 0 && yy >= 0 && xx < W && yy < H && px[(yy * W + xx) * 4 + 3] === 255;
          const out = new Uint8ClampedArray(w * h * 4);
          for (let yy = y0; yy < y0 + h; yy++) {
            for (let xx = x0; xx < x0 + w; xx++) {
              if (!on(xx, yy)) continue;
              const edge = !on(xx - 1, yy) || !on(xx + 1, yy) || !on(xx, yy - 1) || !on(xx, yy + 1) || !on(xx - 2, yy) || !on(xx + 2, yy) || !on(xx, yy - 2) || !on(xx, yy + 2);
              const o = ((yy - y0) * w + xx - x0) * 4;
              out[o] = r;
              out[o + 1] = g;
              out[o + 2] = b;
              out[o + 3] = edge ? 255 : inner;
            }
          }
          x.putImageData(new ImageData(out, w, h), x0, y0);
          marksCache.selRect = [x0, y0, w, h];
        }
        marksCache.sel = m.sel;
      }
      if (m.seam !== marksCache.seam) {
        // A linha sugerida como pontos (no máximo ~4000, pulando se for muito comprida).
        const pts: number[] = [];
        let n = 0;
        if (m.seam) for (let i = 0; i + 2 < m.seam.length; i += 3) n += m.seam[i + 2] - m.seam[i + 1];
        const step = Math.max(1, Math.ceil(n / 4000));
        let k = 0;
        if (m.seam) {
          for (let i = 0; i + 2 < m.seam.length; i += 3) {
            for (let xx = m.seam[i + 1]; xx < m.seam[i + 2]; xx++) if (k++ % step === 0) pts.push(xx, m.seam[i]);
          }
        }
        marksCache.seamPts = pts;
        marksCache.seam = m.seam;
      }
      marksCache.color = colors.selection;
    };

    /** Põe as marcas do SVG (dúvidas, ponto de giro) no lugar certo da tela. */
    const placeMarks = () => {
      const svg = marksSvg.current;
      if (!svg) return;
      for (const g of svg.querySelectorAll<SVGGElement>('[data-x]')) {
        let p: Pt = { x: Number(g.dataset.x), y: Number(g.dataset.y) };
        if (g.dataset.pivot && moving) p = moving.what === 'pivot' ? moving.now : moving.mode === 'arrastar' ? applyMatrix(moving.m, moving.pivot) : moving.pivot;
        const q = toScreen(view, p);
        g.setAttribute('transform', `translate(${q.x.toFixed(1)} ${q.y.toFixed(1)})`);
      }
    };

    /** Pixels colados que entram no meio, prontos para girar. */
    const stamps = new WeakMap<object, HTMLCanvasElement>();
    const stampCanvas = (op: { w: number; h: number; px: Uint8Array }) => {
      let c = stamps.get(op);
      if (!c) {
        c = document.createElement('canvas');
        c.width = op.w;
        c.height = op.h;
        c.getContext('2d')!.putImageData(new ImageData(new Uint8ClampedArray(op.px), op.w, op.h), 0, 0);
        stamps.set(op, c);
      }
      return c;
    };
    /** Gerar o meio: laranja (primeiro), azul (segundo) e o meio na cor dele. */
    const drawTween = () => {
      const tw = props.current.tween;
      if (!tw) return;
      ctx.lineCap = 'round';
      ctx.lineJoin = 'round';
      const line = (pts: TP[], params: number[], color: string, alpha: number) => {
        let sum = 0;
        for (const p of pts) sum += p.p;
        const min = params[3] ?? 1;
        ctx.beginPath();
        pts.forEach((p, i) => (i ? ctx.lineTo(p.x, p.y) : ctx.moveTo(p.x, p.y)));
        if (pts.length === 1) ctx.lineTo(pts[0].x + 0.01, pts[0].y);
        ctx.lineWidth = Math.max(1, 2 * (params[0] ?? 2) * (min + (1 - min) * (sum / Math.max(1, pts.length))));
        ctx.strokeStyle = color;
        ctx.globalAlpha = alpha;
        ctx.stroke();
      };
      const shape = (poly: TP[], color: string) => {
        ctx.beginPath();
        poly.forEach((p, i) => (i ? ctx.lineTo(p.x, p.y) : ctx.moveTo(p.x, p.y)));
        ctx.fillStyle = color;
        ctx.globalAlpha = 1;
        ctx.fill();
      };
      const pick = tw.pick;
      const ends = () => {
        for (const l of tw.b) if (l.id !== pick?.b) line(l.pts, l.params, colors.next, colors.onion);
        for (const l of tw.a) if (l.id !== pick?.a) line(l.pts, l.params, colors.prev, colors.onion);
      };
      for (const sub of ['c', 'l'] as const) {
        // Os dois desenhos ficam entre a pintura e a linha do meio.
        if (sub === 'l' && tw.ends) ends();
        const list = [...tw.mid.areas.map((r) => ({ z: r.z, sub: r.sub, go: () => shape(r.poly, r.color) })), ...tw.mid.lines.map((l) => ({ z: l.z, sub: l.sub, go: () => line(l.pts, l.params, l.color, l.params[2] ?? 1) })), ...tw.mid.stamps.map((s) => ({ z: s.z, sub: s.sub, go: () => {
          ctx.save();
          ctx.globalAlpha = 1;
          ctx.transform(s.m[0], s.m[1], s.m[2], s.m[3], s.m[4], s.m[5]);
          ctx.drawImage(stampCanvas(s.op), s.op.x, s.op.y);
          ctx.restore();
        } }))];
        list.filter((x) => x.sub === sub).sort((x, y) => x.z - y.z).forEach((x) => x.go());
      }
      if (tw.ends && pick) {
        const a = tw.a.find((l) => l.id === pick.a);
        const b = tw.b.find((l) => l.id === pick.b);
        if (b) line(b.pts, b.params, colors.next, 1);
        if (a) line(a.pts, a.params, colors.prev, 1);
        if (a && b) {
          const p = a.pts[a.pts.length >> 1];
          const q = b.pts[b.pts.length >> 1];
          ctx.beginPath();
          ctx.moveTo(p.x, p.y);
          ctx.lineTo(q.x, q.y);
          ctx.lineWidth = 2 / view.scale;
          ctx.setLineDash([6 / view.scale, 4 / view.scale]);
          ctx.strokeStyle = colors.muted;
          ctx.globalAlpha = 1;
          ctx.stroke();
          ctx.setLineDash([]);
        }
      }
      ctx.globalAlpha = 1;
      ctx.lineCap = 'butt';
      ctx.lineJoin = 'miter';
    };

    /** "Mostrar malha": os triângulos das partes que dobram. */
    const drawMesh = () => {
      const rv = props.current.rigView;
      if (!rv?.show || !rv.mesh || (posing && !posing.pose)) return;
      ctx.beginPath();
      for (const m of poser.meshes(props.current.tree, rv.rig, stageNow(), props.current.frame, poseNow() ?? REST_POSE)) {
        for (let i = 0; i < m.tris.length; i += 3) {
          for (let k = 0; k < 3; k++) {
            const j = m.tris[i + k] * 2;
            if (k) ctx.lineTo(m.xy[j], m.xy[j + 1]);
            else ctx.moveTo(m.xy[j], m.xy[j + 1]);
          }
          ctx.closePath();
        }
      }
      ctx.lineWidth = 0.75 / view.scale;
      ctx.strokeStyle = colors.skeleton;
      ctx.globalAlpha = colors.selOpacity;
      ctx.stroke();
      ctx.globalAlpha = 1;
    };

    /** Põe os ossos, as juntas e as etiquetas do SVG no lugar (sem passar pelo React). */
    const placeRig = () => {
      const svg = rigSvg.current;
      const rv = props.current.rigView;
      if (!svg || !rv?.show) return;
      const pose = poseNow() ?? REST_POSE;
      const at = solve(rv.rig.kind, posing?.rest ?? rv.rig.rest, pose).at;
      const q: Rest = {};
      for (const id in at) q[id] = toScreen(view, at[id]);
      for (const l of svg.querySelectorAll<SVGLineElement>('[data-a]')) {
        const a = q[l.dataset.a!];
        const b = q[l.dataset.b!];
        if (!a || !b) continue;
        l.setAttribute('x1', a.x.toFixed(1));
        l.setAttribute('y1', a.y.toFixed(1));
        l.setAttribute('x2', b.x.toFixed(1));
        l.setAttribute('y2', b.y.toFixed(1));
      }
      for (const g of svg.querySelectorAll<SVGGElement>('[data-j]')) {
        const p = q[g.dataset.j!];
        if (p) g.setAttribute('transform', `translate(${p.x.toFixed(1)} ${p.y.toFixed(1)})`);
      }
      const text = svg.querySelector<SVGTextElement>('[data-tag] text');
      if (text && rv.joint) {
        const turn = rv.turn ? turnOf(rv.rig.kind, pose, rv.joint) : null;
        const say = shortJoint(rv.rig.kind, rv.joint) + (turn ? ` · ${turn}°` : '');
        if (text.textContent !== say) {
          text.textContent = say;
          svg.querySelector('[data-tag] rect')?.setAttribute('width', String(tagWidth(say)));
        }
      }
    };

    const showMeter = () => {
      const now = performance.now();
      if (!meter.current || now - lat.shown < 250) return;
      lat.shown = now;
      const s = [...lat.samples].sort((x, y) => x - y);
      const avg = s.length ? s.reduce((x, y) => x + y, 0) / s.length : 0;
      const p95 = s.length ? s[Math.min(s.length - 1, Math.floor(s.length * 0.95))] : 0;
      const eng = lat.engine.length ? lat.engine.reduce((x, y) => x + y, 0) / lat.engine.length : 0;
      const hz = (lat.events * 1000) / Math.max(1, now - lat.since);
      lat.events = 0;
      lat.since = now;
      const f = (v: number) => v.toFixed(1).replace('.', ',');
      meter.current.textContent = s.length
        ? `Atraso até a tela: ${f(avg)} ms (média) · ${f(p95)} ms (pior 5%) · motor ${f(eng)} ms${hz > 1 ? ` · ${Math.round(hz)} pontos/s` : ''}`
        : 'Atraso até a tela: risque para medir';
    };

    const request = () => {
      if (!raf) raf = requestAnimationFrame(render);
    };

    const resize = () => {
      rect = el.getBoundingClientRect();
      dpr = window.devicePixelRatio || 1;
      const w = Math.max(1, Math.round(rect.width * dpr));
      const h = Math.max(1, Math.round(rect.height * dpr));
      if (w !== el.width || h !== el.height) {
        el.width = w;
        el.height = h;
      }
      const old = size;
      size = { w: rect.width, h: rect.height };
      if (!fitted && rect.width > 0) {
        view = homeView(rect.width, rect.height);
        fitted = true;
      } else if (!moved && rect.width > 0) {
        view = homeView(rect.width, rect.height);
      } else if (old.w > 0) {
        // Girou a tela: mantém o centro da folha no centro.
        view = { ...view, tx: view.tx + (size.w - old.w) / 2, ty: view.ty + (size.h - old.h) / 2 };
      }
      emitView();
      request();
    };

    // --- traço --------------------------------------------------------------
    /** Onde a tinta cai; avisa e devolve null se não dá. */
    const target = (bucket: boolean) => {
      const t = targetOf(props.current.tree, props.current.selected, bucket, props.current.frame, stageNow());
      if (!t) {
        props.current.onBlocked('Escolha uma camada de desenho no painel de camadas.');
        return null;
      }
      if (t.locked) {
        props.current.onBlocked(`“${t.name}” está travada. Destrave no painel de camadas para mexer nela.`);
        return null;
      }
      if (!t.visible) {
        props.current.onBlocked(`“${t.name}” está escondida. Mostre ela no painel para desenhar.`);
        return null;
      }
      if (t.layer === null || t.line === null) {
        props.current.onBlocked('Não deu para criar o desenho neste quadro. Tente de novo.');
        return null;
      }
      // A camada do motor nasce no primeiro traço do desenho.
      scene.add_layer(t.layer);
      return { ...t, layer: t.layer, line: t.line };
    };

    /** Deixa o Editor criar o desenho do quadro (e a cor) antes de pintar. */
    const prepareFor = (kind: 'stroke' | 'fill') => {
      const fresh = props.current.prepare?.(kind);
      if (fresh) props.current.tree = fresh;
    };

    const begin = (e: PointerEvent, eraser: boolean) => {
      const tool = props.current.getTool(eraser);
      if (tool.kind === 'bucket') return beginFill(e, tool);
      if (tool.kind === 'lasso') return beginLasso(e);
      if (tool.kind === 'move') return beginMove(e, tool.mode);
      if (tool.kind === 'rig') return void beginRig(e, tool);
      if (tool.kind === 'view') return props.current.onBlocked(tool.say);
      if (tool.kind === 'pick') return pickAt(local(e), e.pointerType);
      prepareFor('stroke');
      const t = target(false);
      if (!t) return;
      const brush = tool.brush;
      const params = engineParams(brush.id, brush.settings, view.scale);
      const [r, g, b] = hexToRgb(brush.color);
      if (!scene.begin_stroke(t.layer, r, g, b, brush.erase, Float32Array.from(params))) return;
      live = { pointerId: e.pointerId, type: e.pointerType, started: performance.now(), brush, layer: t.layer, params, points: [] };
      hover = null;
      add(e, [e]);
    };

    // --- laço ---------------------------------------------------------------
    const pickAt = (p: Pt, type: string) => props.current.onPick?.(toSheet(view, p), (type === 'touch' ? JOINT_PX.touch : JOINT_PX.pen) / view.scale);
    /** Dedo na folha com a ferramenta `pick`: só conta se soltar no lugar, sem virar gesto. */
    let pickTap: { id: number; at: Pt; when: number } | null = null;

    const beginLasso = (e: PointerEvent) => {
      const p = toSheet(view, local(e));
      lasso = { pointerId: e.pointerId, type: e.pointerType, start: local(e), far: 0, pts: [p.x, p.y] };
      hover = null;
    };

    const moveLasso = (e: PointerEvent) => {
      if (!lasso) return;
      const evs = e.getCoalescedEvents?.() ?? [];
      for (const ev of evs.length ? evs : [e]) {
        const q = local(ev);
        lasso.far = Math.max(lasso.far, Math.hypot(q.x - lasso.start.x, q.y - lasso.start.y));
        const p = toSheet(view, q);
        const n = lasso.pts.length;
        if (Math.hypot(p.x - lasso.pts[n - 2], p.y - lasso.pts[n - 1]) * view.scale >= 3) lasso.pts.push(p.x, p.y);
      }
      request();
    };

    const finishLasso = (keep: boolean) => {
      if (!lasso) return;
      const l = lasso;
      lasso = null;
      request();
      if (!keep) return;
      if (l.far < LASSO_TAP_PX) props.current.onLasso?.('tap', l.pts.slice(0, 2));
      else if (l.pts.length >= 6) props.current.onLasso?.('lasso', l.pts);
    };

    // --- mover --------------------------------------------------------------
    const beginMove = (e: PointerEvent, mode: MoveMode) => {
      const q = local(e);
      const p = toSheet(view, q);
      const pv = props.current.marks.pivot;
      hover = null;
      if (pv) {
        const ps = toScreen(view, pv);
        if (Math.hypot(ps.x - q.x, ps.y - q.y) <= PIVOT_GRAB_PX) {
          moving = { pointerId: e.pointerId, type: e.pointerType, what: 'pivot', mode, start: p, pivot: pv, now: pv, m: [1, 0, 0, 1, 0, 0], ids: [] };
          request();
          return;
        }
      }
      const t = target(false);
      if (!t) return;
      if (!t.cel) {
        props.current.onBlocked('Não tem desenho neste quadro para mexer.');
        return;
      }
      const ids = [t.cel.id, t.cel.color].filter((id): id is LayerId => id !== undefined && scene.has_layer(id));
      moving = { pointerId: e.pointerId, type: e.pointerType, what: 'drawing', mode, start: p, pivot: pv ?? p, now: p, m: [1, 0, 0, 1, 0, 0], ids };
    };

    const updateMove = (e: PointerEvent) => {
      if (!moving) return;
      const p = toSheet(view, local(e));
      moving.now = p;
      if (moving.what === 'drawing') {
        const { pivot: c, start } = moving;
        if (moving.mode === 'girar') {
          const a0 = Math.atan2(start.y - c.y, start.x - c.x);
          const a1 = Math.atan2(p.y - c.y, p.x - c.x);
          moving.m = Math.hypot(start.x - c.x, start.y - c.y) < 2 ? [1, 0, 0, 1, 0, 0] : rotation(a1 - a0, c.x, c.y);
        } else moving.m = translation(p.x - start.x, p.y - start.y);
        const m = moving.m;
        for (const id of moving.ids) {
          const src = layerCanvas(id)?.cv;
          if (!src) continue;
          let c = movedCv.get(id);
          if (!c) movedCv.set(id, (c = canvas()));
          const x = c.getContext('2d')!;
          x.setTransform(1, 0, 0, 1, 0, 0);
          x.clearRect(0, 0, W, H);
          x.imageSmoothingQuality = 'high';
          x.setTransform(m[0], m[1], m[2], m[3], m[4], m[5]);
          x.drawImage(src, 0, 0);
        }
      }
      request();
    };

    const finishMove = (keep: boolean) => {
      if (!moving) return;
      const mv = moving;
      moving = null;
      movedCv.clear();
      request();
      if (!keep) return;
      if (mv.what === 'pivot') {
        if (Math.hypot(mv.now.x - mv.pivot.x, mv.now.y - mv.pivot.y) > 0.5) props.current.onPivot?.(mv.now);
        return;
      }
      const m = mv.m;
      const still = Math.abs(m[0] - 1) < 1e-4 && Math.abs(m[1]) < 1e-4 && Math.abs(m[4]) < 0.5 && Math.abs(m[5]) < 0.5;
      if (!still) props.current.onMove?.(m, mv.mode);
    };

    // --- esqueleto ----------------------------------------------------------
    /** Pega a junta (ou o osso) debaixo do dedo. Devolve false se não tinha nada ali. */
    const beginRig = (e: PointerEvent, tool: Extract<ToolNow, { kind: 'rig' }>): boolean => {
      const rv = props.current.rigView;
      if (!rv?.show) return false;
      const { rig } = rv;
      const pose = rv.pose ?? REST_POSE;
      const q = local(e);
      const p = toSheet(view, q);
      const how = e.pointerType === 'touch' ? 'touch' : 'pen';
      const at = solve(rig.kind, rig.rest, pose).at;
      const adjust = tool.mode === 'juntas' || tool.mode === 'esqueleto';
      const whole = tool.mode === 'corpo' || tool.mode === 'esqueleto';
      const h = whole ? null : hit(rig.kind, at, p, JOINT_PX[how] / view.scale, adjust ? 0 : BONE_PX[how] / view.scale);
      hover = null;
      if (!h && !whole) {
        if (how === 'pen') props.current.onJoint?.(null);
        return false;
      }
      if (adjust && !isRest(pose)) {
        // Com uma pose de teste na tela, o primeiro toque volta para o desenho.
        props.current.onRigTap?.();
        if (h?.joint) props.current.onJoint?.(h.joint);
        return true;
      }
      const joint = h?.joint ?? (h?.bone ? (RIGS[rig.kind].bones.find((b) => b.id === h.bone)?.a ?? null) : null);
      if (joint) props.current.onJoint?.(joint);
      posing = { pointerId: e.pointerId, type: e.pointerType, mode: tool.mode, joint, grab: grab(rig.kind, rig.rest, pose, h ?? {}, p), at0: q, start: p, moved: false, pin: tool.pin, mirror: tool.mirror, rest: rig.rest, pose: null };
      request();
      return true;
    };

    const updateRig = (e: PointerEvent) => {
      const rv = props.current.rigView;
      if (!posing || !rv) return;
      const q = local(e);
      if (!posing.moved && Math.hypot(q.x - posing.at0.x, q.y - posing.at0.y) < RIG_TAP_PX) return;
      posing.moved = true;
      const { rig } = rv;
      const p = toSheet(view, q);
      const dx = p.x - posing.start.x;
      const dy = p.y - posing.start.y;
      if (posing.mode === 'esqueleto') posing.rest = Object.fromEntries(Object.entries(rig.rest).map(([k, v]) => [k, { x: v.x + dx, y: v.y + dy }]));
      else if (posing.mode === 'juntas' && posing.joint) {
        const was = rig.rest[posing.joint];
        const to = { x: Math.min(W, Math.max(0, was.x + dx)), y: Math.min(H, Math.max(0, was.y + dy)) };
        const twin = posing.mirror ? jointDef(rig.kind, posing.joint)?.mirror : undefined;
        posing.rest = { ...rig.rest, [posing.joint]: to, ...(twin ? { [twin]: mirrorPoint(rig.rest, to) } : {}) };
      } else posing.pose = dragTo(rig.kind, rig.rest, posing.grab, p, { pin: posing.pin, body: posing.mode === 'corpo' });
      request();
    };

    const finishRig = (keep: boolean) => {
      if (!posing) return;
      const s = posing;
      posing = null;
      request();
      const rig = props.current.rigView?.rig;
      if (!keep || !s.moved || !rig) return;
      if (s.pose) props.current.onPose?.(s.pose);
      else if (s.rest !== rig.rest) props.current.onRest?.(s.rest, RIGS[rig.kind].joints.map((j) => j.id).filter((id) => s.rest[id].x !== rig.rest[id].x || s.rest[id].y !== rig.rest[id].y));
    };

    // --- balde --------------------------------------------------------------
    const beginFill = (e: PointerEvent, tool: Extract<ToolNow, { kind: 'bucket' }>) => {
      prepareFor('fill');
      const t = target(true);
      if (!t) return;
      const sample = tool.settings.sample === 'esta' ? [t.line] : visibleBottomUp(props.current.tree, props.current.frame, stageNow());
      fill = { pointerId: e.pointerId, type: e.pointerType, started: performance.now(), layer: t.layer, color: tool.color, settings: tool.settings, sample: Uint32Array.from(sample), ok: false, border: false };
      hover = null;
      previewFill(toSheet(view, local(e)));
    };

    const previewFill = (p: Pt) => {
      if (!fill) return;
      const s = fill.settings;
      const res = scene.fill_preview(fill.sample, p.x, p.y, s.tolerance / 100, s.gap, s.expand);
      octx.clearRect(0, 0, W, H);
      fill.ok = res.length === 6;
      overlayOn = fill.ok;
      if (fill.ok) {
        fill.border = res[5] === 1;
        const [r, g, b] = hexToRgb(fill.color);
        const ptr = scene.fill_overlay(r, g, b, 255);
        octx.putImageData(new ImageData(pixelsAt(engine, scene, ptr), W, H), 0, 0, res[0], res[1], res[2], res[3]);
      }
      request();
    };

    const moveFill = (e: PointerEvent) => {
      if (!fill) return;
      const p = toSheet(view, local(e));
      if (fill.ok && scene.fill_contains(p.x, p.y)) return;
      previewFill(p);
    };

    const finishFill = (keep: boolean) => {
      if (!fill) return;
      const f = fill;
      fill = null;
      overlayOn = false;
      octx.clearRect(0, 0, W, H);
      if (keep && f.ok) {
        const [r, g, b] = hexToRgb(f.color);
        const record = scene.fill_commit(f.layer, r, g, b);
        const runs = Uint32Array.from(scene.fill_runs());
        if (record && runs.length) props.current.onFill(f.layer, { color: f.color, runs, border: f.border }, record);
      }
      request();
    };

    const add = (e: PointerEvent, evs: PointerEvent[]) => {
      if (!live) return;
      const batch: number[] = [];
      for (const ev of evs) {
        const p = toSheet(view, local(ev));
        const pressure = ev.pointerType === 'pen' ? ev.pressure : FINGER_PRESSURE;
        batch.push(p.x, p.y, pressure);
      }
      const t0 = performance.now();
      scene.add_points(Float32Array.from(batch));
      lat.engine.push(performance.now() - t0);
      if (lat.engine.length > 120) lat.engine.shift();
      lat.events += evs.length;
      if (!lat.pending) lat.pending = evs[0]?.timeStamp || e.timeStamp;
      for (const v of batch) live.points.push(v);
      predicted = (e.getPredictedEvents?.() ?? []).map((ev) => toSheet(view, local(ev)));
      request();
    };

    const finish = (keep: boolean) => {
      if (!live) return;
      const s = live;
      live = null;
      predicted = [];
      if (!keep || s.points.length < 3) {
        scene.cancel_stroke();
        request();
        return;
      }
      const record = scene.end_stroke();
      request();
      if (record) props.current.onStroke(s.layer, { brush: s.brush.id, color: s.brush.color, erase: s.brush.erase, params: s.params, points: new Float32Array(s.points) }, record);
    };

    // --- gestos -------------------------------------------------------------
    const startGesture = () => {
      const ids = [...touches.keys()].slice(0, 2) as [number, number];
      gesture = { v0: view, a0: touches.get(ids[0])!, b0: touches.get(ids[1])!, ids };
      panning = null;
    };

    const onDown = (e: PointerEvent) => {
      rect = el.getBoundingClientRect();
      const now = performance.now();
      props.current.onInteract?.();
      try {
        el.setPointerCapture(e.pointerId);
      } catch {
        // ponteiro que já saiu (ou evento sintético): segue sem captura
      }

      if (e.pointerType === 'pen') {
        lastPen = now;
        props.current.onPen();
        if (live && live.type === 'touch') finish(false);
        if (fill && fill.type === 'touch') finishFill(false);
        if (lasso && lasso.type === 'touch') finishLasso(false);
        if (moving && moving.type === 'touch') finishMove(false);
        if (posing && posing.type === 'touch') finishRig(false);
        gesture = null;
        panning = null;
        if (!busy()) begin(e, (e.buttons & 32) !== 0 || (e.buttons & 2) !== 0);
        return;
      }

      if (e.pointerType === 'mouse') {
        if (e.button === 0 && !busy()) begin(e, false);
        else if (e.button === 1 || e.button === 2) panning = { id: e.pointerId, last: local(e) };
        return;
      }

      // Dedo.
      const penNear = (live && live.type === 'pen') || (fill && fill.type === 'pen') || (lasso && lasso.type === 'pen') || (moving && moving.type === 'pen') || (posing && posing.type === 'pen') || now - lastPen < PEN_GRACE_MS;
      if (penNear || e.width > PALM_PX || e.height > PALM_PX) {
        ignored.add(e.pointerId);
        return;
      }
      const p = local(e);
      touches.set(e.pointerId, p);
      if (!tap) {
        tapView = view;
        tapMoved = moved;
      }
      tap = tapStart(tap, e.pointerId, p, now);

      if (touches.size === 1) {
        // Laço e Mover respondem ao dedo mesmo quando o dedo não desenha.
        const k = props.current.getTool(false).kind;
        if (k === 'pick') {
          pickTap = { id: e.pointerId, at: p, when: now };
          panning = { id: e.pointerId, last: p };
        } else if (k === 'rig') {
          // Fora das juntas, o dedo move a folha.
          const tool = props.current.getTool(false);
          if (busy() || tool.kind !== 'rig' || !beginRig(e, tool)) panning = { id: e.pointerId, last: p };
        } else if ((props.current.fingerDraws || k === 'lasso' || k === 'move') && !busy()) begin(e, false);
        else panning = { id: e.pointerId, last: p };
      } else if (touches.size === 2) {
        pickTap = null;
        if (live && live.type === 'touch') finish(now - live.started > FINGER_STROKE_GRACE_MS);
        // O balde só pinta ao soltar: o segundo dedo vira gesto e não pinta nada.
        if (fill && fill.type === 'touch') finishFill(false);
        if (lasso && lasso.type === 'touch') finishLasso(false);
        if (moving && moving.type === 'touch') finishMove(false);
        if (posing && posing.type === 'touch') finishRig(false);
        startGesture();
      }
    };

    const onMove = (e: PointerEvent) => {
      if (live && e.pointerId === live.pointerId) {
        const evs = e.getCoalescedEvents?.() ?? [];
        add(e, evs.length ? evs : [e]);
        return;
      }
      if (fill && e.pointerId === fill.pointerId) {
        moveFill(e);
        if (e.pointerType !== 'touch') return;
      }
      if (lasso && e.pointerId === lasso.pointerId) {
        moveLasso(e);
        if (e.pointerType !== 'touch') return;
      }
      if (moving && e.pointerId === moving.pointerId) {
        updateMove(e);
        if (e.pointerType !== 'touch') return;
      }
      if (posing && e.pointerId === posing.pointerId) {
        updateRig(e);
        if (e.pointerType !== 'touch') return;
      }
      if ((e.pointerType === 'pen' || e.pointerType === 'mouse') && e.buttons === 0) {
        rect = el.getBoundingClientRect();
        hover = local(e);
        request();
      }
      if (ignored.has(e.pointerId)) return;
      const p = local(e);
      if (touches.has(e.pointerId)) {
        touches.set(e.pointerId, p);
        tapMove(tap, e.pointerId, p);
      }
      if (gesture && gesture.ids.includes(e.pointerId)) {
        const a1 = touches.get(gesture.ids[0]);
        const b1 = touches.get(gesture.ids[1]);
        if (a1 && b1) {
          moved = true;
          view = pinch(gesture.v0, gesture.a0, gesture.b0, a1, b1);
          emitView();
          request();
        }
      } else if (panning && panning.id === e.pointerId) {
        moved = true;
        view = pan(view, p.x - panning.last.x, p.y - panning.last.y);
        panning.last = p;
        emitView();
        request();
      }
    };

    const onUp = (e: PointerEvent) => {
      const now = performance.now();
      if (pickTap && pickTap.id === e.pointerId) {
        const p = local(e);
        if (e.type === 'pointerup' && now - pickTap.when < 500 && Math.hypot(p.x - pickTap.at.x, p.y - pickTap.at.y) < LASSO_TAP_PX) pickAt(p, 'touch');
        pickTap = null;
      }
      if (live && e.pointerId === live.pointerId) {
        if (e.pointerType === 'pen') lastPen = now;
        finish(e.type !== 'pointercancel' || e.pointerType !== 'touch');
      }
      if (fill && e.pointerId === fill.pointerId) {
        if (e.pointerType === 'pen') lastPen = now;
        finishFill(e.type !== 'pointercancel');
      }
      if (lasso && e.pointerId === lasso.pointerId) {
        if (e.pointerType === 'pen') lastPen = now;
        finishLasso(e.type !== 'pointercancel');
      }
      if (moving && e.pointerId === moving.pointerId) {
        if (e.pointerType === 'pen') lastPen = now;
        finishMove(e.type !== 'pointercancel');
      }
      if (posing && e.pointerId === posing.pointerId) {
        if (e.pointerType === 'pen') lastPen = now;
        finishRig(e.type !== 'pointercancel');
      }
      if (ignored.delete(e.pointerId)) return;
      if (panning && panning.id === e.pointerId) panning = null;
      if (!touches.has(e.pointerId)) return;
      touches.delete(e.pointerId);

      if (gesture && touches.size < 2) {
        const mid = gesture.ids.map((id) => touches.get(id)).find(Boolean) ?? local(e);
        view = snapRotation(view, mid);
        gesture = null;
        // O dedo que ficou só move a folha (não começa um traço sem querer).
        const rest = [...touches.entries()][0];
        if (rest) panning = { id: rest[0], last: rest[1] };
        emitView();
        request();
      }
      if (tap) {
        const r = tapEnd(tap, e.pointerId, now, touches.size);
        if (r.done) {
          tap = null;
          if (r.fingers && tapView) {
            view = tapView;
            moved = tapMoved;
            emitView();
            request();
          }
          if (r.fingers === 2) props.current.onUndo();
          if (r.fingers === 3) props.current.onRedo();
        }
      }
    };

    const onLeave = (e: PointerEvent) => {
      if (e.pointerType !== 'touch' && hover) {
        hover = null;
        request();
      }
    };

    const onWheel = (e: WheelEvent) => {
      e.preventDefault();
      rect = el.getBoundingClientRect();
      moved = true;
      view = zoomAt(view, local(e), Math.exp(-e.deltaY * (e.ctrlKey ? 0.01 : 0.0015)));
      emitView();
      request();
    };
    const noMenu = (e: Event) => e.preventDefault();

    el.addEventListener('pointerdown', onDown);
    el.addEventListener('pointermove', onMove);
    el.addEventListener('pointerup', onUp);
    el.addEventListener('pointercancel', onUp);
    el.addEventListener('pointerleave', onLeave);
    el.addEventListener('wheel', onWheel, { passive: false });
    el.addEventListener('contextmenu', noMenu);
    const ro = new ResizeObserver(resize);
    ro.observe(host);
    const media = matchMedia('(prefers-color-scheme: dark)');
    const theme = () => {
      needColors = true;
      request();
    };
    media.addEventListener('change', theme);
    const mo = new MutationObserver(theme);
    mo.observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });

    /** A pose gravada para o quadro (capa, exportar). */
    const posedAt = (f: number): Pose | null => {
      const rig = findRig(props.current.tree);
      if (!rig) return null;
      return withNod(rig.poses.length ? poseAt(rig.poses, f) : null, rig.kind, findFace(props.current.tree), f, props.current.faceNow.fps);
    };
    /** O que a voz e as expressões pedem em cada quadro (capa, exportar). */
    const filmStage = () => stageOf(props.current.tree, props.current.faceNow.fps);

    api.current = {
      fit: () => {
        moved = false;
        view = homeView(size.w, size.h);
        emitView();
        request();
      },
      zoomBy: (f) => {
        view = zoomAt(view, { x: size.w / 2, y: size.h / 2 }, f);
        emitView();
        request();
      },
      invalidate: request,
      centerOn: (p) => {
        const q = toScreen(view, p);
        // Já dá para ver: não tira a folha do lugar.
        if (q.x > 72 && q.y > 72 && q.x < size.w - 72 && q.y < size.h - 72) return;
        view = pan(view, size.w / 2 - q.x, size.h / 2 - q.y);
        emitView();
        request();
      },
      thumbnail: (maxW) => {
        flush();
        const k = Math.min(1, maxW / W);
        const t = document.createElement('canvas');
        t.width = Math.max(1, Math.round(W * k));
        t.height = Math.max(1, Math.round(H * k));
        const tc = t.getContext('2d')!;
        tc.imageSmoothingQuality = 'high';
        tc.fillStyle = colors.sheet;
        tc.fillRect(0, 0, t.width, t.height);
        tc.setTransform(k, 0, 0, k, 0, 0);
        composeList(tc, props.current.tree, sources(true, 0, undefined, posedAt(0), true, false, filmStage()), scratch);
        return new Promise((res) => t.toBlob(res, 'image/png'));
      },
      renderFrame: (f, rc, k, area) => {
        flush();
        rc.setTransform(1, 0, 0, 1, 0, 0);
        rc.globalAlpha = 1;
        rc.globalCompositeOperation = 'source-over';
        rc.fillStyle = tokenColors.light.sheet;
        rc.fillRect(0, 0, rc.canvas.width, rc.canvas.height);
        rc.imageSmoothingQuality = 'high';
        rc.setTransform(k, 0, 0, k, -(area?.x ?? 0) * k, -(area?.y ?? 0) * k);
        composeList(rc, props.current.tree, sources(true, f, undefined, posedAt(f), true, false, filmStage()), scratch);
        rc.setTransform(1, 0, 0, 1, 0, 0);
      },
      zoomTo: (b) => {
        const v = fit(W, H, size.w, size.h);
        // Com folga em volta; nunca menor que a folha inteira.
        const k = Math.min(4, Math.max(v.scale, Math.min(size.w / (b.w * 1.3), size.h / (b.h * 1.3))));
        view = { scale: k, rot: 0, tx: size.w / 2 - (b.x + b.w / 2) * k, ty: size.h / 2 - (b.y + b.h / 2) * k };
        emitView();
        request();
      },
      paintThumb: (node, c, f, b) => {
        if (needColors) readColors();
        flush();
        const tc = c.getContext('2d');
        if (!tc) return;
        const k = b ? Math.min(c.width / b.w, c.height / b.h) : Math.min(c.width / W, c.height / H);
        tc.setTransform(1, 0, 0, 1, 0, 0);
        tc.clearRect(0, 0, c.width, c.height);
        tc.fillStyle = colors.sheet;
        const ox = b ? c.width / 2 - (b.x + b.w / 2) * k : (c.width - W * k) / 2;
        const oy = b ? c.height / 2 - (b.y + b.h / 2) * k : (c.height - H * k) / 2;
        tc.fillRect(ox, oy, W * k, H * k);
        tc.imageSmoothingQuality = 'high';
        tc.setTransform(k, 0, 0, k, ox, oy);
        composeList(tc, [{ ...node, visible: true } as Node], sources(false, f ?? props.current.frame, undefined, null, false, false, stageOf(props.current.tree, props.current.faceNow.fps, { look: null })), scratch);
      },
    };
    resize();

    return () => {
      if (live) scene.cancel_stroke();
      cancelAnimationFrame(raf);
      el.removeEventListener('pointerdown', onDown);
      el.removeEventListener('pointermove', onMove);
      el.removeEventListener('pointerup', onUp);
      el.removeEventListener('pointercancel', onUp);
      el.removeEventListener('pointerleave', onLeave);
      el.removeEventListener('wheel', onWheel);
      el.removeEventListener('contextmenu', noMenu);
      ro.disconnect();
      media.removeEventListener('change', theme);
      mo.disconnect();
      api.current = null;
    };
  }, [engine, scene]);

  // Árvore, quadro, seleção, referência ou marcas mudaram: redesenha (o cache percebe sozinho).
  useEffect(() => {
    api.current?.invalidate();
  }, [tree, frame, onion, selected, refImage, marks, rigView, faceNow, sketch, tween, backdrop]);

  // Outra área de partida (o vídeo em pé): vai para ela.
  useEffect(() => {
    if (home) api.current?.fit();
  }, [home]);

  // Liga o medidor: zera as amostras na próxima pintura.
  useEffect(() => {
    if (meter.current) meter.current.textContent = latency ? 'Atraso até a tela: risque para medir' : '';
  }, [latency]);

  return (
    <div ref={box} className="app-surface">
      <canvas ref={cv} className="app-surface-canvas" aria-label="Folha de desenho" role="img" />
      <svg ref={marksSvg} className="app-surface-marks" aria-hidden={!marks.doubts.length && !marks.pivot}>
        {marks.doubts.map((d, i) => (
          <g key={`d${i}`} data-x={d.x} data-y={d.y}>
            <DoubtMarker x={0} y={0} r={16} label={d.name ?? 'Esta área'} />
          </g>
        ))}
        {marks.pivot && (
          <g data-x={marks.pivot.x} data-y={marks.pivot.y} data-pivot="1" aria-label={`Ponto de giro: ${marks.pivot.label}`}>
            <circle className="am-pivot" r="9" />
            <path className="am-pivot-cross" d="M-4.5 0H4.5M0 -4.5V4.5" />
            {marks.pivot.auto ? (
              <DoubtMarker x={0} y={0} r={15} label={marks.pivot.label} />
            ) : (
              <g>
                <rect className="am-tag" x="16" y="-11" width={marks.pivot.label.length * 7 + 16} height="22" rx="6" />
                <text className="app-tag-text" x="24" y="4">{marks.pivot.label}</text>
              </g>
            )}
          </g>
        )}
      </svg>
      {rigView?.show && (
        <svg ref={rigSvg} className="app-surface-marks" aria-label="Esqueleto" role="img">
          <SkeletonOverlay kind={rigView.rig.kind} rest={rigView.rig.rest} doubts={rigView.doubts ? rigView.rig.doubts : []} joint={rigView.joint} />
        </svg>
      )}
      {latency && <div ref={meter} className="app-latency t-label-sm" aria-live="off" />}
    </div>
  );
}

