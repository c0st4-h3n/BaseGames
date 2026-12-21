// Editor, versão 0.2: desenhar com a S Pen. Lápis, caneta/pincel e borracha,
// suavização por pincel, gestos, desfazer/refazer e o modo foco.
import { useCallback, useEffect, useRef, useState, type CSSProperties } from 'react';
import { getProject, touchProject, type Project } from '../lib/projects';
import { go } from '../lib/router';
import { useBackHandler } from '../lib/back';
import { useFullscreen } from '../lib/fullscreen';
import { loadEngine, previewPixels, type Drawing, type Engine } from '../lib/engine';
import { History } from '../lib/history';
import { loadStrokes, syncStrokes, type Stroke } from '../lib/strokes';
import {
  BRUSHES,
  PALETTE,
  activeBrush,
  engineParams,
  hexToRgb,
  loadToolState,
  sanitize,
  saveToolState,
  type BrushId,
  type BrushSettings as BrushValues,
  type ToolState,
} from '../lib/brushes';
import { fingerDraws, useInputPrefs, writeInput } from '../lib/input';
import type { View } from '../lib/view';
import { colors as tokenColors } from '../design/tokens';
import { Surface, type BrushNow, type SurfaceHandle } from '../editor/Surface';
import { Button, ModeTabs, ToolRail, type Step, type Tool } from '../ui/controls';
import { GuideCard, LayerList, LayerRow } from '../ui/animation';
import { BrushSettings, ColorTool, FocusBar, type BarPos } from '../ui/drawing';

type PaintTool = ToolState['tool'];

const TOOLS: Tool[] = [
  { id: 'lapis', icon: 'pencil', label: 'Lápis' },
  { id: 'pincel', icon: 'brush', label: 'Pincel' },
  { id: 'borracha', icon: 'eraser', label: 'Borracha' },
  { id: 'balde', icon: 'bucket', label: 'Balde (chega na versão 0.3)', disabled: true },
  { id: 'laco', icon: 'lasso', label: 'Laço (chega na versão 0.5)', disabled: true },
  { id: 'mover', icon: 'move', label: 'Mover (chega na versão 0.3)', disabled: true },
  { id: 'esqueleto', icon: 'bone', label: 'Esqueleto (chega na versão 0.6)', disabled: true },
  { id: 'rosto', icon: 'face', label: 'Rosto (chega na versão 0.7)', disabled: true },
];
const FOCUS_TOOLS = TOOLS.slice(0, 3);

const GUIDE_KEY = 'animo.guia.f1';
const BAR_KEY = 'animo.foco.barra';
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

interface Loaded {
  project: Project;
  engine: Engine;
  drawing: Drawing;
  history: History;
}

export function Editor({ id, toast }: { id: string; toast: (msg: string) => void }) {
  const [doc, setDoc] = useState<Loaded | null | undefined>(undefined);
  const [step, setStep] = useState<Step>('Desenhar');
  const [tools, setTools] = useState<ToolState>(loadToolState);
  const [open, setOpen] = useState(false);
  const [focus, setFocus] = useState(false);
  const [full, setFull] = useFullscreen();
  const [bar, setBar] = useState<BarPos>(readBar);
  const [scale, setScale] = useState(1);
  const [, setRev] = useState(0);
  const [guide, setGuide] = useState(() => Number(localStorage.getItem(GUIDE_KEY)) || 0);
  const input = useInputPrefs();
  const surface = useRef<SurfaceHandle>(null);
  const lastPaint = useRef<PaintTool>(tools.tool === 'borracha' ? 'lapis' : tools.tool);
  const saveTimer = useRef(0);
  const saving = useRef<Promise<void>>(Promise.resolve());

  // Abre o projeto: motor + traços guardados.
  useEffect(() => {
    let drawing: Drawing | null = null;
    let alive = true;
    Promise.all([getProject(id), loadEngine(), loadStrokes(id)]).then(
      ([project, engine, strokes]) => {
        if (!alive) return;
        if (!project) return setDoc(null);
        drawing = new engine.Drawing(project.width, project.height);
        const history = new History(drawing);
        history.load(strokes);
        setDoc({ project, engine, drawing, history });
      },
      () => alive && setDoc(null),
    );
    return () => {
      alive = false;
      // Libera a memória da folha depois que a gravação pendente terminar.
      const d = drawing;
      void saving.current.finally(() => d?.free());
    };
  }, [id]);

  const bump = () => setRev((n) => n + 1);
  const advance = useCallback((to: number) => {
    setGuide((g) => {
      if (g >= to) return g;
      localStorage.setItem(GUIDE_KEY, String(to));
      return to;
    });
  }, []);

  // --- gravar ----------------------------------------------------------------
  const save = useCallback(
    (withThumb = true) => {
      if (!doc) return saving.current;
      const { history, project } = doc;
      if (history.unsavedFrom === Infinity) return saving.current;
      const from = history.unsavedFrom;
      const strokes = history.strokes.slice();
      history.saved();
      const thumb = withThumb ? surface.current?.thumbnail(480) : undefined;
      saving.current = saving.current
        .then(async () => {
          await syncStrokes(project.id, strokes, from);
          await touchProject(project.id, { thumb: (await thumb) ?? undefined, strokes: strokes.length });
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

  // --- histórico -------------------------------------------------------------
  const onStroke = useCallback(
    (s: Stroke) => {
      if (!doc) return;
      doc.history.commit(s);
      advance(1);
      bump();
      scheduleSave();
    },
    [doc, advance, scheduleSave],
  );
  const undo = useCallback(() => {
    if (doc?.history.undo()) {
      surface.current?.invalidate();
      bump();
      scheduleSave();
    }
  }, [doc, scheduleSave]);
  const redo = useCallback(() => {
    if (doc?.history.redo()) {
      surface.current?.invalidate();
      bump();
      scheduleSave();
    }
  }, [doc, scheduleSave]);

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

  const getBrush = useCallback((eraser: boolean): BrushNow => {
    const t = toolsRef.current;
    const id: BrushId = eraser ? 'borracha' : activeBrush(t);
    return { id, settings: t.settings[id], color: t.color, erase: BRUSHES[id].erase };
  }, []);

  const selectTool = (tid: string) => {
    if (tid !== 'lapis' && tid !== 'pincel' && tid !== 'borracha') return;
    if (tid === tools.tool) {
      setOpen((o) => !o);
      if (!open) advance(2);
      return;
    }
    if (tid !== 'borracha') lastPaint.current = tid;
    updateTools((t) => ({ ...t, tool: tid }));
    setOpen(false);
  };
  const openColors = () => {
    if (tools.tool === 'borracha') updateTools((t) => ({ ...t, tool: lastPaint.current }));
    setOpen(true);
    advance(2);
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
    setFocus(true);
    void setFull(true);
    advance(3);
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
  useEffect(() => {
    if (!open) return;
    const esc = (e: KeyboardEvent) => e.key === 'Escape' && setOpen(false);
    window.addEventListener('keydown', esc);
    return () => window.removeEventListener('keydown', esc);
  }, [open]);

  // Atalhos de teclado (teclado do tablet ou computador).
  useEffect(() => {
    const key = (e: KeyboardEvent) => {
      if (!(e.ctrlKey || e.metaKey) || e.key.toLowerCase() !== 'z') return;
      e.preventDefault();
      if (e.shiftKey) redo();
      else undo();
    };
    window.addEventListener('keydown', key);
    return () => window.removeEventListener('keydown', key);
  }, [undo, redo]);

  const onView = useCallback((v: View) => setScale(v.scale), []);
  const onInteract = useCallback(() => setOpen(false), []);

  if (doc === undefined) {
    return (
      <div className="app-main app-safe">
        <p className="t-body app-muted">Abrindo o projeto…</p>
      </div>
    );
  }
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

  const { project, history: hist } = doc;
  const n = hist.strokes.length;
  const kind = BRUSHES[brushId];
  const popover = open && (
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
      colors={[...PALETTE, ...tools.recentColors.map((hex) => ({ hex, name: hex.toUpperCase() }))]}
      color={tools.color}
      onColor={setColor}
      onClose={() => setOpen(false)}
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
        <main className="app-stage" aria-label="Palco">
          <Surface
            ref={surface}
            engine={doc.engine}
            drawing={doc.drawing}
            getBrush={getBrush}
            fingerDraws={fingerDraws(input)}
            onPen={onPen}
            onStroke={onStroke}
            onUndo={undo}
            onRedo={redo}
            onView={onView}
            onInteract={onInteract}
            latency={input.latency}
          />
          {popover}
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
              pos={bar}
              onMove={(p) => {
                setBar(p);
                localStorage.setItem(BAR_KEY, JSON.stringify(p));
              }}
            />
          )}
        </main>
        <aside className="app-panel" aria-label="Painel">
          <Guide step={guide} strokes={n} onSettings={() => { setOpen(true); advance(2); }} onFocus={enterFocus} />
          <section className="am-stack">
            <h2 className="t-title-sm">Camadas</h2>
            <LayerList>
              <LayerRow name="Desenho" sub={n === 0 ? 'Vazia · o traço cai aqui' : `${n} ${n === 1 ? 'traço' : 'traços'}`} selected />
            </LayerList>
            <p className="t-body-sm app-muted">Camadas novas, pastas e o personagem original a 40% chegam na versão 0.3.</p>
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
            </dl>
          </section>
        </aside>
      </div>
    </div>
  );
}

function Guide({ step, strokes, onSettings, onFocus }: { step: number; strokes: number; onSettings: () => void; onFocus: () => void }) {
  if (step < 1 && strokes === 0) {
    return (
      <GuideCard
        step={1}
        of={3}
        title="Faça o primeiro traço"
        text="Risque com a S Pen. Aperte mais para o traço engrossar e menos para afinar. Dois dedos movem a folha; um toque com dois dedos desfaz."
      />
    );
  }
  if (step < 2) {
    return (
      <GuideCard
        step={2}
        of={3}
        title="Deixe o traço do seu jeito"
        text="Toque de novo no lápis para abrir os ajustes. A suavização segura o traço: mais firme fica mais liso, mais solta responde mais rápido."
        action={
          <Button variant="primary" icon="pencil" onClick={onSettings} style={{ width: '100%' }}>
            Abrir os ajustes
          </Button>
        }
      />
    );
  }
  if (step < 3) {
    return (
      <GuideCard
        step={3}
        of={3}
        title="Desenhe no modo foco"
        text="A tela inteira vira folha. A barra flutuante tem só o essencial e dá para arrastar para qualquer canto."
        action={
          <Button variant="primary" icon="fullscreen" onClick={onFocus} style={{ width: '100%' }}>
            Entrar no modo foco
          </Button>
        }
      />
    );
  }
  return (
    <GuideCard
      step={3}
      of={3}
      title="Traço pronto"
      text="Na versão 0.3 chegam o balde com precisão regulável e as camadas. Até lá, desenhe à vontade: tudo fica salvo no tablet."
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
  const [d, setD] = useState<Drawing | null>(null);
  useEffect(() => {
    const x = new engine.Drawing(W, H);
    setD(x);
    return () => x.free();
  }, [engine]);
  useEffect(() => {
    if (!d) return;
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
    d.clear();
    const [r, g, b] = hexToRgb(color);
    if (BRUSHES[id].erase) {
      // Borracha: pinta uma faixa e apaga por cima, para ver o tamanho.
      const band = Float32Array.from([10, H / 2, 1, W - 10, H / 2, 1]);
      const [gr, gg, gb] = hexToRgb(tokenColors.light['line-strong']);
      d.draw_stroke(gr, gg, gb, false, flat('caneta', { ...shown, size: 30, opacity: 0.35, taper: false }), band);
      d.draw_stroke(0, 0, 0, true, flat(id, shown), Float32Array.from(pts));
    } else {
      d.draw_stroke(r, g, b, false, flat(id, shown), Float32Array.from(pts));
    }
    d.take_dirty();
    const ctx = cv.current?.getContext('2d');
    ctx?.putImageData(new ImageData(previewPixels(engine, d).slice(), W, H), 0, 0);
  }, [d, engine, id, values, color]);
  return <canvas ref={cv} width={W} height={H} style={{ width: W, height: H, maxWidth: '100%' }} aria-label="Prévia do traço" role="img" />;
}
