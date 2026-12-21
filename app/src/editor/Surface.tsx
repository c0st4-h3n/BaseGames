// A folha no palco: recebe a S Pen e os dedos, manda os pontos para o motor e
// mostra o resultado. Tudo que acontece durante o traço fica em refs (sem
// re-render do React), para o traço sair na hora.
//
// Caneta: desenha. Botão lateral ou ponta de borracha: borracha enquanto aperta.
// Um dedo: desenha (se o ajuste deixar) ou move a folha.
// Dois dedos: move, gira e dá zoom. Toque rápido com dois dedos desfaz, com três refaz.
// Palma: ignorada enquanto a caneta está perto ou acabou de sair, e contatos largos.
// Balde: encosta e segura para ver a área; solta para pintar. Arrastar muda o ponto.
//
// Cada camada do motor tem um canvas com os pixels dela. Na tela juntamos tudo
// (compose.ts) no quadro atual. O que fica abaixo e acima da camada em uso vai
// para dois canvases guardados, então durante o traço só a camada em uso é
// refeita. O onion skin (desenhos vizinhos da camada em uso, tingidos) fica
// entre o de baixo e a camada em uso, também guardado.
import { useEffect, useImperativeHandle, useRef, type Ref } from 'react';
import { engineParams, hexToRgb, type BucketSettings, type BrushId, type BrushSettings } from '../lib/brushes';
import { layerPixels, pixelsAt, type Engine, type Scene } from '../lib/engine';
import { find, targetOf, visibleBottomUp, type LayerId, type Node, type Tree } from '../lib/layers';
import { neighbors } from '../lib/timeline';
import { colors as tokenColors } from '../design/tokens';
import { fit, pan, pinch, snapRotation, tapEnd, tapMove, tapStart, toSheet, zoomAt, type Pt, type TapTracker, type View } from '../lib/view';
import { Scratch, composeList, composeUnit, idsOf, rootUnits, unitOf, type Sources } from './compose';

export interface BrushNow {
  id: BrushId;
  settings: BrushSettings;
  color: string;
  erase: boolean;
}

export type ToolNow = { kind: 'brush'; brush: BrushNow } | { kind: 'bucket'; color: string; settings: BucketSettings };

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
  paintThumb(node: Node, canvas: HTMLCanvasElement, frame?: number): void;
  /**
   * Um quadro inteiro para exportar: fundo `sheet` do tema claro, sem o
   * personagem original e sem onion skin, na escala `k`.
   */
  renderFrame(frame: number, ctx: CanvasRenderingContext2D, k: number): void;
}

const PALM_PX = 45;
const PEN_GRACE_MS = 300;
const FINGER_PRESSURE = 0.6;
/** Segundo dedo antes disso: o traço do primeiro dedo era o começo de um gesto. */
const FINGER_STROKE_GRACE_MS = 300;

interface Live {
  pointerId: number;
  type: string;
  started: number;
  brush: BrushNow;
  layer: LayerId;
  params: number[];
  points: number[];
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
  onView?: (v: View) => void;
  onInteract?: () => void;
  latency: boolean;
  ref?: Ref<SurfaceHandle>;
}) {
  const box = useRef<HTMLDivElement>(null);
  const cv = useRef<HTMLCanvasElement>(null);
  const meter = useRef<HTMLDivElement>(null);
  // Props que mudam sem recriar os ouvintes.
  const props = useRef({ tree, frame, onion, selected, refImage, getTool, prepare, fingerDraws, onPen, onStroke, onFill, onBlocked, onUndo, onRedo, onView, onInteract, latency });
  props.current = { tree, frame, onion, selected, refImage, getTool, prepare, fingerDraws, onPen, onStroke, onFill, onBlocked, onUndo, onRedo, onView, onInteract, latency };
  const api = useRef<SurfaceHandle | null>(null);

  useImperativeHandle(ref, () => ({
    fit: () => api.current?.fit(),
    zoomBy: (f) => api.current?.zoomBy(f),
    invalidate: () => api.current?.invalidate(),
    thumbnail: (w) => api.current?.thumbnail(w) ?? Promise.resolve(null),
    paintThumb: (n, c, f) => api.current?.paintThumb(n, c, f),
    renderFrame: (f, c, k) => api.current?.renderFrame(f, c, k),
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
    const cache = { tree: null as Tree | null, frame: -1, active: -2, ref: null as RefImage | null, units: [] as Node[][], belowIds: new Set<LayerId>(), aboveIds: new Set<LayerId>(), belowOk: false, aboveOk: false };
    // Onion skin já tingido.
    const onionCv = canvas();
    const onionCache = { key: '', tree: null as Tree | null, ids: new Set<LayerId>(), on: false };
    // Prévia do balde.
    const overlay = canvas();
    const octx = overlay.getContext('2d')!;
    let overlayOn = false;
    let dpr = window.devicePixelRatio || 1;
    let size = { w: 0, h: 0 };
    let view: View = { tx: 0, ty: 0, scale: 1, rot: 0 };
    let fitted = false;
    let raf = 0;
    let colors: { sheet: string; line: string; muted: string; accent: string; prev: string; next: string; onion: number } = {
      sheet: tokenColors.light.sheet,
      line: tokenColors.light['sheet-line'],
      muted: tokenColors.light['ink-muted'],
      accent: tokenColors.light.accent,
      prev: tokenColors.light['onion-prev'],
      next: tokenColors.light['onion-next'],
      onion: 0.45,
    };
    let needColors = true;

    let live: Live | null = null;
    let fill: Fill | null = null;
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

    // Medidor de atraso.
    const lat = { pending: 0, samples: [] as number[], engine: [] as number[], events: 0, since: performance.now(), shown: 0 };

    const emitView = () => props.current.onView?.(view);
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
        onion: Number(v('--opacity-onion', String(colors.onion))) || 0.45,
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
      return changed;
    };

    const sources = (skipRef = false, frame = props.current.frame): Sources => {
      const r = props.current.refImage;
      return { layer: (id) => layerCanvas(id)?.cv ?? null, ref: r?.img ?? null, refSize: r ? { w: r.w, h: r.h } : null, W, H, frame, skipRef };
    };

    /** A camada (ou o desenho) em uso agora (para separar o que muda). */
    const activeLayer = (): LayerId | null => {
      if (live) return live.layer;
      if (fill) return fill.layer;
      return targetOf(props.current.tree, props.current.selected, false, props.current.frame)?.track ?? null;
    };

    /** Refaz o onion skin se mudou o quadro, a camada, os ajustes ou os desenhos vizinhos. */
    const refreshOnion = (changed: Set<LayerId>) => {
      const { tree, selected, frame: f, onion } = props.current;
      const t = onion && targetOf(tree, selected, false, f);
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

    const refreshCache = (changed: Set<LayerId>) => {
      const { tree, refImage: ref, frame: f } = props.current;
      const us = cache.tree === tree ? cache.units : rootUnits(tree);
      const k = unitOf(us, activeLayer());
      if (cache.tree !== tree || cache.active !== k || cache.ref !== ref || cache.frame !== f) {
        cache.tree = tree;
        cache.units = us;
        cache.active = k;
        cache.ref = ref;
        cache.frame = f;
        cache.belowIds = idsOf(k < 0 ? us : us.slice(0, k));
        cache.aboveIds = idsOf(k < 0 ? [] : us.slice(k + 1));
        cache.belowOk = cache.aboveOk = false;
      }
      for (const id of changed) {
        if (cache.belowIds.has(id)) cache.belowOk = false;
        if (cache.aboveIds.has(id)) cache.aboveOk = false;
      }
      const src = sources();
      const build = (cv: HTMLCanvasElement, list: Node[][]) => {
        const x = cv.getContext('2d')!;
        x.setTransform(1, 0, 0, 1, 0, 0);
        x.clearRect(0, 0, W, H);
        for (const u of list) composeUnit(x, u, src, scratch);
      };
      if (!cache.belowOk) {
        build(below, k < 0 ? us : us.slice(0, k));
        cache.belowOk = true;
      }
      if (!cache.aboveOk) {
        build(above, k < 0 ? [] : us.slice(k + 1));
        cache.aboveOk = true;
      }
      return src;
    };

    const render = () => {
      raf = 0;
      if (needColors) readColors();
      const changed = flush();
      const src = refreshCache(changed);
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
      ctx.strokeRect(0, 0, W, H);
      ctx.imageSmoothingEnabled = view.scale < 2;
      ctx.drawImage(below, 0, 0);
      if (onionCache.on && props.current.onion) ctx.drawImage(onionCv, 0, 0);
      if (cache.active >= 0) composeUnit(ctx, cache.units[cache.active], src, scratch);
      ctx.drawImage(above, 0, 0);
      if (overlayOn) {
        ctx.globalAlpha = 0.6;
        ctx.drawImage(overlay, 0, 0);
        ctx.globalAlpha = 1;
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
      if (hover && !live && !fill) {
        const t = props.current.getTool(false);
        ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
        if (t.kind === 'brush') {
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
      if (lat.pending) {
        lat.samples.push(performance.now() - lat.pending);
        if (lat.samples.length > 240) lat.samples.shift();
        lat.pending = 0;
      }
      if (props.current.latency) showMeter();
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
        view = fit(W, H, rect.width, rect.height);
        fitted = true;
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
      const t = targetOf(props.current.tree, props.current.selected, bucket, props.current.frame);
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

    // --- balde --------------------------------------------------------------
    const beginFill = (e: PointerEvent, tool: Extract<ToolNow, { kind: 'bucket' }>) => {
      prepareFor('fill');
      const t = target(true);
      if (!t) return;
      const sample = tool.settings.sample === 'esta' ? [t.line] : visibleBottomUp(props.current.tree, props.current.frame);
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
        gesture = null;
        panning = null;
        if (!live && !fill) begin(e, (e.buttons & 32) !== 0 || (e.buttons & 2) !== 0);
        return;
      }

      if (e.pointerType === 'mouse') {
        if (e.button === 0 && !live && !fill) begin(e, false);
        else if (e.button === 1 || e.button === 2) panning = { id: e.pointerId, last: local(e) };
        return;
      }

      // Dedo.
      const penNear = (live && live.type === 'pen') || (fill && fill.type === 'pen') || now - lastPen < PEN_GRACE_MS;
      if (penNear || e.width > PALM_PX || e.height > PALM_PX) {
        ignored.add(e.pointerId);
        return;
      }
      const p = local(e);
      touches.set(e.pointerId, p);
      if (!tap) tapView = view;
      tap = tapStart(tap, e.pointerId, p, now);

      if (touches.size === 1) {
        if (props.current.fingerDraws && !live && !fill) begin(e, false);
        else panning = { id: e.pointerId, last: p };
      } else if (touches.size === 2) {
        if (live && live.type === 'touch') finish(now - live.started > FINGER_STROKE_GRACE_MS);
        // O balde só pinta ao soltar: o segundo dedo vira gesto e não pinta nada.
        if (fill && fill.type === 'touch') finishFill(false);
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
          view = pinch(gesture.v0, gesture.a0, gesture.b0, a1, b1);
          emitView();
          request();
        }
      } else if (panning && panning.id === e.pointerId) {
        view = pan(view, p.x - panning.last.x, p.y - panning.last.y);
        panning.last = p;
        emitView();
        request();
      }
    };

    const onUp = (e: PointerEvent) => {
      const now = performance.now();
      if (live && e.pointerId === live.pointerId) {
        if (e.pointerType === 'pen') lastPen = now;
        finish(e.type !== 'pointercancel' || e.pointerType !== 'touch');
      }
      if (fill && e.pointerId === fill.pointerId) {
        if (e.pointerType === 'pen') lastPen = now;
        finishFill(e.type !== 'pointercancel');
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

    api.current = {
      fit: () => {
        view = fit(W, H, size.w, size.h);
        emitView();
        request();
      },
      zoomBy: (f) => {
        view = zoomAt(view, { x: size.w / 2, y: size.h / 2 }, f);
        emitView();
        request();
      },
      invalidate: request,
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
        composeList(tc, props.current.tree, sources(true, 0), scratch);
        return new Promise((res) => t.toBlob(res, 'image/png'));
      },
      renderFrame: (f, rc, k) => {
        flush();
        rc.setTransform(1, 0, 0, 1, 0, 0);
        rc.globalAlpha = 1;
        rc.globalCompositeOperation = 'source-over';
        rc.fillStyle = tokenColors.light.sheet;
        rc.fillRect(0, 0, rc.canvas.width, rc.canvas.height);
        rc.imageSmoothingQuality = 'high';
        rc.setTransform(k, 0, 0, k, 0, 0);
        composeList(rc, props.current.tree, sources(true, f), scratch);
        rc.setTransform(1, 0, 0, 1, 0, 0);
      },
      paintThumb: (node, c, f) => {
        if (needColors) readColors();
        flush();
        const tc = c.getContext('2d');
        if (!tc) return;
        const k = Math.min(c.width / W, c.height / H);
        tc.setTransform(1, 0, 0, 1, 0, 0);
        tc.clearRect(0, 0, c.width, c.height);
        tc.fillStyle = colors.sheet;
        const ox = (c.width - W * k) / 2;
        const oy = (c.height - H * k) / 2;
        tc.fillRect(ox, oy, W * k, H * k);
        tc.imageSmoothingQuality = 'high';
        tc.setTransform(k, 0, 0, k, ox, oy);
        composeList(tc, [{ ...node, visible: true } as Node], sources(false, f ?? props.current.frame), scratch);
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

  // Árvore, quadro, seleção ou referência mudaram: redesenha (o cache percebe sozinho).
  useEffect(() => {
    api.current?.invalidate();
  }, [tree, frame, onion, selected, refImage]);

  // Liga o medidor: zera as amostras na próxima pintura.
  useEffect(() => {
    if (meter.current) meter.current.textContent = latency ? 'Atraso até a tela: risque para medir' : '';
  }, [latency]);

  return (
    <div ref={box} className="app-surface">
      <canvas ref={cv} className="app-surface-canvas" aria-label="Folha de desenho" role="img" />
      {latency && <div ref={meter} className="app-latency t-label-sm" aria-live="off" />}
    </div>
  );
}

