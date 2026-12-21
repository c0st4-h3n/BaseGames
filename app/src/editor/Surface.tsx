// A folha no palco: recebe a S Pen e os dedos, manda os pontos para o motor e
// mostra o resultado. Tudo que acontece durante o traço fica em refs (sem
// re-render do React), para o traço sair na hora.
//
// Caneta: desenha. Botão lateral ou ponta de borracha: borracha enquanto aperta.
// Um dedo: desenha (se o ajuste deixar) ou move a folha.
// Dois dedos: move, gira e dá zoom. Toque rápido com dois dedos desfaz, com três refaz.
// Palma: ignorada enquanto a caneta está perto ou acabou de sair, e contatos largos.
import { useEffect, useImperativeHandle, useRef, type Ref } from 'react';
import { engineParams, hexToRgb, type BrushId, type BrushSettings } from '../lib/brushes';
import { previewPixels, type Drawing, type Engine } from '../lib/engine';
import type { Stroke } from '../lib/strokes';
import { colors as tokenColors } from '../design/tokens';
import { fit, pan, pinch, snapRotation, tapEnd, tapMove, tapStart, toSheet, zoomAt, type Pt, type TapTracker, type View } from '../lib/view';

export interface BrushNow {
  id: BrushId;
  settings: BrushSettings;
  color: string;
  erase: boolean;
}

export interface SurfaceHandle {
  fit(): void;
  zoomBy(factor: number): void;
  /** O motor mudou fora de um traço (desfazer, abrir): redesenha. */
  invalidate(): void;
  thumbnail(maxW: number): Promise<Blob | null>;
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
  params: number[];
  points: number[];
}

export function Surface({
  engine,
  drawing,
  getBrush,
  fingerDraws,
  onPen,
  onStroke,
  onUndo,
  onRedo,
  onView,
  onInteract,
  latency,
  ref,
}: {
  engine: Engine;
  drawing: Drawing;
  /** `eraser`: a caneta pediu a borracha (botão lateral). */
  getBrush: (eraser: boolean) => BrushNow;
  fingerDraws: boolean;
  onPen: () => void;
  onStroke: (s: Stroke) => void;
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
  const props = useRef({ getBrush, fingerDraws, onPen, onStroke, onUndo, onRedo, onView, onInteract, latency });
  props.current = { getBrush, fingerDraws, onPen, onStroke, onUndo, onRedo, onView, onInteract, latency };
  const api = useRef<SurfaceHandle | null>(null);

  useImperativeHandle(ref, () => ({
    fit: () => api.current?.fit(),
    zoomBy: (f) => api.current?.zoomBy(f),
    invalidate: () => api.current?.invalidate(),
    thumbnail: (w) => api.current?.thumbnail(w) ?? Promise.resolve(null),
  }));

  useEffect(() => {
    const el = cv.current!;
    const host = box.current!;
    const W = drawing.width();
    const H = drawing.height();
    const ctx = el.getContext('2d', { desynchronized: true })!;
    const sheet = document.createElement('canvas');
    sheet.width = W;
    sheet.height = H;
    const sctx = sheet.getContext('2d')!;
    let img: ImageData | null = null;
    let dpr = window.devicePixelRatio || 1;
    let size = { w: 0, h: 0 };
    let view: View = { tx: 0, ty: 0, scale: 1, rot: 0 };
    let fitted = false;
    let frame = 0;
    let colors: { sheet: string; line: string; muted: string } = { sheet: tokenColors.light.sheet, line: tokenColors.light['sheet-line'], muted: tokenColors.light['ink-muted'] };
    let needColors = true;

    let live: Live | null = null;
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
      colors = { sheet: v('--sheet', colors.sheet), line: v('--sheet-line', colors.line), muted: v('--ink-muted', colors.muted) };
      needColors = false;
    };

    const flush = () => {
      const d = drawing.take_dirty();
      if (d.length !== 4) return;
      if (!img || img.data.buffer !== engine.memory.buffer) img = new ImageData(previewPixels(engine, drawing), W, H);
      sctx.putImageData(img, 0, 0, d[0], d[1], d[2], d[3]);
    };

    const render = () => {
      frame = 0;
      if (needColors) readColors();
      flush();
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
      ctx.drawImage(sheet, 0, 0);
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
      if (hover && !live) {
        const r = Math.max(2, (props.current.getBrush(false).settings.size / 2) * view.scale);
        ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
        ctx.beginPath();
        ctx.arc(hover.x, hover.y, r, 0, Math.PI * 2);
        ctx.lineWidth = 1;
        ctx.strokeStyle = colors.sheet;
        ctx.stroke();
        ctx.beginPath();
        ctx.arc(hover.x, hover.y, r + 1, 0, Math.PI * 2);
        ctx.strokeStyle = colors.muted;
        ctx.stroke();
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
      if (!frame) frame = requestAnimationFrame(render);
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
    const begin = (e: PointerEvent, eraser: boolean) => {
      const brush = props.current.getBrush(eraser);
      const params = engineParams(brush.id, brush.settings, view.scale);
      const [r, g, b] = hexToRgb(brush.color);
      drawing.begin_stroke(r, g, b, brush.erase, Float32Array.from(params));
      live = { pointerId: e.pointerId, type: e.pointerType, started: performance.now(), brush, params, points: [] };
      hover = null;
      add(e, [e]);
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
      drawing.add_points(Float32Array.from(batch));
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
        drawing.cancel_stroke();
        request();
        return;
      }
      drawing.end_stroke();
      request();
      props.current.onStroke({ brush: s.brush.id, color: s.brush.color, erase: s.brush.erase, params: s.params, points: new Float32Array(s.points) });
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
        gesture = null;
        panning = null;
        if (!live) begin(e, (e.buttons & 32) !== 0 || (e.buttons & 2) !== 0);
        return;
      }

      if (e.pointerType === 'mouse') {
        if (e.button === 0 && !live) begin(e, false);
        else if (e.button === 1 || e.button === 2) panning = { id: e.pointerId, last: local(e) };
        return;
      }

      // Dedo.
      const penNear = (live && live.type === 'pen') || now - lastPen < PEN_GRACE_MS;
      if (penNear || e.width > PALM_PX || e.height > PALM_PX) {
        ignored.add(e.pointerId);
        return;
      }
      const p = local(e);
      touches.set(e.pointerId, p);
      if (!tap) tapView = view;
      tap = tapStart(tap, e.pointerId, p, now);

      if (touches.size === 1) {
        if (props.current.fingerDraws && !live) begin(e, false);
        else panning = { id: e.pointerId, last: p };
      } else if (touches.size === 2) {
        if (live && live.type === 'touch') finish(now - live.started > FINGER_STROKE_GRACE_MS);
        startGesture();
      }
    };

    const onMove = (e: PointerEvent) => {
      if (live && e.pointerId === live.pointerId) {
        const evs = e.getCoalescedEvents?.() ?? [];
        add(e, evs.length ? evs : [e]);
        return;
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
        finish(true);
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
        tc.drawImage(sheet, 0, 0, t.width, t.height);
        return new Promise((res) => t.toBlob(res, 'image/png'));
      },
    };
    resize();

    return () => {
      if (live) drawing.cancel_stroke();
      cancelAnimationFrame(frame);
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
  }, [engine, drawing]);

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

