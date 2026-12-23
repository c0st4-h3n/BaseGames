// Componentes de animação e guia: Timeline, FrameControls, ExportDialog,
// OnionSkin, GuideCard, MotionCard, Skeleton, DoubtMarker, Suggestion.
// As camadas estão em layers.tsx; bocas, expressões e gravador, em face.tsx.
import { useCallback, useEffect, useMemo, useRef, useState, type CSSProperties, type PointerEvent as RPointerEvent, type ReactNode } from 'react';
import { Icon } from './icons';
import { Button, ProgressBar, Segmented } from './controls';
import { Dialog } from './navigation';

const cx = (...c: (string | false | null | undefined)[]) => c.filter(Boolean).join(' ');

/* Timeline --------------------------------------------------------------- */
export type CellState = 'key' | 'hold' | 'gen' | 'empty';
export interface TimelineTrack {
  id: number | string;
  label: string;
  cells: CellState[];
  selected?: boolean;
}

/** Um trecho das trilhas Boca e Expressão. */
export interface LaneBlock {
  at: number;
  len: number;
  /** O que aparece no bloco ("A", "Feliz"). */
  text: string;
  /** rest: repouso; mood: expressão; gap: nada ali (toque para escolher). */
  kind?: 'rest' | 'mood' | 'gap';
  /** Falta desenhar: o palco usa a parecida. */
  doubt?: boolean;
}
export interface Lane {
  id: string;
  label: string;
  blocks: LaneBlock[];
  /** Trecho escolhido. `grips`: dá para arrastar as pontas. */
  selected?: { at: number; len: number; grips: boolean } | null;
  onPick?: (f: number) => void;
  /** Arrastou uma ponta até o quadro `f`; `done`: soltou. */
  onEdge?: (side: 'start' | 'end', f: number, done: boolean) => void;
}

const CELL_SAY: Record<CellState, string> = { key: 'quadro-chave', hold: 'segurando o anterior', gen: 'gerado', empty: 'vazio' };
const two = (i: number) => String(i + 1).padStart(2, '0');
/** Largura de uma coluna com o vão (size-frame-cell + 2 px). */
const PITCH = 30;
/** Só as colunas à vista viram botões, com esta folga dos lados. */
const SPARE = 12;

function Cells({ t, from, to, current, grid, onPick }: { t: TimelineTrack; from: number; to: number; current: number; grid: CSSProperties; onPick: (f: number) => void }) {
  const cells: ReactNode[] = [];
  for (let i = from; i < to; i++) {
    const c = t.cells[i] ?? 'empty';
    cells.push(
      <button
        key={i}
        type="button"
        style={{ gridColumn: i + 1 }}
        className={cx('am-cell', c === 'key' && 'is-key', c === 'hold' && 'is-hold', c === 'gen' && 'is-gen', current === i && (c === 'key' || c === 'gen' ? 'is-current' : 'is-col'))}
        aria-label={`Quadro ${i + 1}, ${CELL_SAY[c]}`}
        onClick={() => onPick(i)}
      >
        {c === 'key' || c === 'gen' ? two(i) : ''}
      </button>,
    );
  }
  return (
    <div className="am-cells is-scroll" style={grid} role="group" aria-label={`Quadros de ${t.label}`}>
      {cells}
    </div>
  );
}

function LaneRow({ lane, from, to, grid }: { lane: Lane; from: number; to: number; grid: CSSProperties }) {
  const row = useRef<HTMLDivElement>(null);
  const frameAt = (x: number, round: (v: number) => number) => Math.max(0, round((x - row.current!.getBoundingClientRect().left) / PITCH));
  const sel = lane.selected;
  const grip = (side: 'start' | 'end') => (
    <span
      key={side}
      className={`am-grip is-${side}`}
      onPointerDown={(e) => {
        e.stopPropagation();
        e.currentTarget.setPointerCapture(e.pointerId);
      }}
      onPointerMove={(e) => e.currentTarget.hasPointerCapture(e.pointerId) && lane.onEdge?.(side, frameAt(e.clientX, Math.round), false)}
      onPointerUp={(e) => lane.onEdge?.(side, frameAt(e.clientX, Math.round), true)}
      onPointerCancel={(e) => lane.onEdge?.(side, frameAt(e.clientX, Math.round), true)}
      onClick={(e) => e.stopPropagation()}
    />
  );
  const seen = lane.blocks.filter((b) => b.at < to && b.at + b.len > from);
  const isSel = (b: LaneBlock) => !!sel && b.at === sel.at && b.len === sel.len;
  return (
    <div className="am-track">
      <span className="am-track-label">{lane.label}</span>
      <div ref={row} className="am-cells is-scroll" style={grid} role="group" aria-label={`Trilha ${lane.label}`}>
        {seen.map((b) => (
          <button
            key={b.at}
            type="button"
            style={{ gridColumn: `${b.at + 1} / span ${b.len}`, gridRow: 1 }}
            className={cx('am-mouth-block', b.kind && `is-${b.kind}`, b.doubt && 'is-doubt', isSel(b) && 'is-selected')}
            aria-pressed={isSel(b)}
            aria-label={`${b.text}${b.doubt ? ', falta desenhar' : ''}, ${b.len === 1 ? `quadro ${b.at + 1}` : `quadros ${b.at + 1} a ${b.at + b.len}`}`}
            onClick={(e) => lane.onPick?.(e.detail === 0 ? b.at : Math.min(b.at + b.len - 1, frameAt(e.clientX, Math.floor)))}
          >
            {b.kind !== 'gap' && <span className="txt">{b.text}{b.doubt ? '?' : ''}</span>}
            {isSel(b) && sel?.grips && [grip('start'), grip('end')]}
          </button>
        ))}
        {sel && !seen.some(isSel) && <span className="am-mouth-block is-gap is-selected app-lane-pick" style={{ gridColumn: `${sel.at + 1} / span ${sel.len}`, gridRow: 1 }} />}
      </div>
    </div>
  );
}

/** A onda da voz: barras centradas, `per` por coluna, de 0 a 1. */
export function wavePath(values: number[], per: number, height: number): string {
  return values
    .map((v, i) => {
      const h = Math.max(height * 0.04, v * height * 0.86);
      return v > 0 ? `M${(i / per).toFixed(3)} ${((height - h) / 2).toFixed(1)}h${(0.7 / per).toFixed(3)}v${h.toFixed(1)}h-${(0.7 / per).toFixed(3)}z` : '';
    })
    .join('');
}

/**
 * Linha do tempo em trilhas. A fila de cima escolhe o quadro (tocar ou
 * arrastar); tocar numa célula escolhe o quadro e a camada; tocar no rótulo
 * escolhe a camada. A trilha Voz (`wave`) fica logo abaixo dos quadros quando há
 * camadas; na etapa Rosto, embaixo de Boca e Expressão (`lanes`).
 */
export function Timeline({
  tracks,
  count,
  current,
  onFrame,
  onTrack,
  lanes = [],
  wave,
}: {
  tracks: TimelineTrack[];
  /** Quantas colunas mostrar. */
  count: number;
  current: number;
  onFrame?: (f: number) => void;
  onTrack?: (id: TimelineTrack['id']) => void;
  lanes?: Lane[];
  /** Volume da voz: `per` valores (0 a 1) por quadro. */
  wave?: { values: number[]; per: number };
}) {
  const head = useRef<HTMLDivElement>(null);
  const box = useRef<HTMLDivElement>(null);
  const scrub = useRef<number | null>(null);
  const [win, setWin] = useState({ from: 0, to: 48 });
  const see = useCallback(() => {
    const el = box.current;
    if (!el) return;
    const at = Math.floor(el.scrollLeft / PITCH / 8) * 8;
    const from = Math.max(0, at - SPARE);
    const to = at + Math.max(36, Math.ceil(el.clientWidth / PITCH)) + 8 + SPARE;
    setWin((w) => (w.from === from && w.to === to ? w : { from, to }));
  }, []);
  useEffect(() => {
    see();
    if (typeof ResizeObserver === 'undefined' || !box.current) return;
    const ro = new ResizeObserver(see);
    ro.observe(box.current);
    return () => ro.disconnect();
  }, [see]);
  const from = Math.min(win.from, Math.max(0, count - 1));
  const to = Math.min(count, win.to);
  const grid = useMemo<CSSProperties>(() => ({ gridTemplateColumns: `repeat(${count}, var(--size-frame-cell))` }), [count]);
  const path = useMemo(() => (wave ? wavePath(wave.values, wave.per, 28) : ''), [wave]);

  // O quadro atual sempre à vista (tocando, andando com as setas).
  useEffect(() => {
    const el = box.current;
    if (!el || !el.clientWidth) return;
    const label = (el.querySelector<HTMLElement>('.am-track-label')?.offsetWidth ?? 0) + 8;
    const x = label + current * PITCH;
    if (x < el.scrollLeft + label) el.scrollLeft = x - label;
    else if (x + PITCH > el.scrollLeft + el.clientWidth - 8) el.scrollLeft = x + PITCH - el.clientWidth + 8;
  }, [current, count]);

  const frameAt = (x: number) => Math.max(0, Math.min(count - 1, Math.floor((x - head.current!.getBoundingClientRect().left) / PITCH)));
  const down = (e: RPointerEvent<HTMLDivElement>) => {
    e.currentTarget.setPointerCapture(e.pointerId);
    scrub.current = e.pointerId;
    onFrame?.(frameAt(e.clientX));
  };
  const move = (e: RPointerEvent<HTMLDivElement>) => {
    if (scrub.current !== e.pointerId) return;
    const f = frameAt(e.clientX);
    if (f !== current) onFrame?.(f);
  };
  const up = () => (scrub.current = null);
  const cols: number[] = [];
  for (let i = from; i < to; i++) cols.push(i);

  const voiceRow = wave && (
    <div className="am-track">
      <span className="am-track-label">Voz</span>
      <div className="am-cells is-scroll" style={grid}>
        <svg className="am-wave" style={{ gridColumn: `1 / span ${count}` }} viewBox={`0 0 ${count} 28`} preserveAspectRatio="none" role="img" aria-label="Volume da voz">
          <path d={path} />
        </svg>
      </div>
    </div>
  );
  return (
    <div className="am-timeline">
    <div ref={box} className="am-timeline-scroll am-stack app-timeline-tracks" onScroll={see}>
      <div className="am-track is-head">
        <div className="am-track-label">Quadro</div>
        <div
          ref={head}
          className="am-cells is-scroll"
          role="group"
          aria-label="Escolher o quadro"
          onPointerDown={down}
          onPointerMove={move}
          onPointerUp={up}
          onPointerCancel={up}
          style={{ ...grid, touchAction: 'none' }}
        >
          {cols.map((i) => (
            <button
              key={i}
              type="button"
              data-f={i}
              style={{ gridColumn: i + 1 }}
              className={cx('am-cell is-head', current === i && 'is-current')}
              aria-label={`Ir para o quadro ${i + 1}`}
              aria-current={current === i ? 'true' : undefined}
              onClick={(e) => e.detail === 0 && onFrame?.(i)}
            >
              {i + 1}
            </button>
          ))}
        </div>
      </div>
      {tracks.length > 0 && voiceRow}
      {tracks.map((t) => (
        <div className={cx('am-track', t.selected && 'is-selected')} key={t.id}>
          <button type="button" className="am-track-label" aria-pressed={!!t.selected} onClick={() => onTrack?.(t.id)} title={t.label}>
            {t.label}
          </button>
          <Cells
            t={t}
            from={from}
            to={to}
            current={current}
            grid={grid}
            onPick={(i) => {
              onTrack?.(t.id);
              onFrame?.(i);
            }}
          />
        </div>
      ))}
      {lanes.map((l) => (
        <LaneRow key={l.id} lane={l} from={from} to={to} grid={grid} />
      ))}
      {tracks.length === 0 && voiceRow}
    </div>
    </div>
  );
}

export function TimelineLegend() {
  return (
    <span className="am-row">
      <span className="am-legend"><i className="app-swatch-key" />Desenho</span>
      <span className="am-legend"><i className="app-swatch-hold" />Segurando</span>
      <span className="am-legend"><i className="app-swatch-gen" />Gerado</span>
      <span className="am-legend"><i className="app-swatch-empty" />Vazio</span>
    </span>
  );
}

/** "Quadro 06 de 14 · 0,5 s" */
export function FrameCount({ frame, total, time }: { frame: number; total: number; time: string }) {
  return (
    <span className="count am-num" aria-live="polite">
      <b>Quadro</b> {two(frame)} <span>de {total}</span><span className="time"> · {time}</span>
    </span>
  );
}

/* FrameControls ---------------------------------------------------------- */
export function FrameControls({
  frame,
  total,
  time,
  playing,
  onPrev,
  onPlay,
  onNext,
  onNew,
  onDuplicate,
  onDelete,
  onBetween,
  hold,
  onHold,
  fps,
  onFps,
  disabled,
  poses,
  view,
  more,
}: {
  frame: number;
  total: number;
  time: string;
  playing: boolean;
  onPrev: () => void;
  onPlay: () => void;
  onNext: () => void;
  onNew?: () => void;
  /** Sem desenho no quadro: sem duplicar. */
  onDuplicate?: () => void;
  /** Sem pose no quadro: sem apagar. */
  onDelete?: () => void;
  /** Desenhar os quadros entre este desenho e o seguinte (Fase 8). */
  onBetween?: () => void;
  /** Exposição do desenho atual (sem desenho: sem o controle). */
  hold?: number;
  onHold?: (n: number) => void;
  fps: 12 | 24;
  onFps: (f: 12 | 24) => void;
  /** Camada travada ou nenhuma camada: só andar e tocar. */
  disabled?: boolean;
  /** Etapa Animar: os botões tratam das poses do esqueleto (`hold` vira o tempo até a próxima). */
  poses?: boolean;
  /** Etapa Rosto: só andar, tocar e a velocidade. */
  view?: boolean;
  /** O que mais entra em "Mais" (ver os quadros vizinhos). */
  more?: ReactNode;
}) {
  const [open, setOpen] = useState(false);
  const off = disabled || playing;
  const max = poses ? 120 : 48;
  return (
    <div className="am-frames" role="toolbar" aria-label="Quadros">
      <span className="group">
        <Button variant="plain" icon="prev" iconOnly label="Quadro anterior" onClick={onPrev} />
        <Button variant="primary" icon={playing ? 'pause' : 'play'} iconOnly label={playing ? 'Pausar' : 'Tocar'} onClick={onPlay} />
        <Button variant="plain" icon="next" iconOnly label="Próximo quadro" onClick={onNext} />
      </span>
      <FrameCount frame={frame} total={total} time={time} />
      <span className="end">
        {!view && <Button variant="secondary" icon="plus" onClick={onNew} disabled={off}>{poses ? 'Pose' : 'Quadro'}</Button>}
        <Button variant="plain" className="more" icon="sliders" aria-label="Mais" aria-expanded={open} onClick={() => setOpen((o) => !o)}><span className="name">Mais</span></Button>
      </span>
      {open && (
        <div className="extra">
          {!view && <span className="group">
            {!poses && <Button variant="plain" icon="copy" onClick={onDuplicate} disabled={off || !onDuplicate}>Duplicar</Button>}
            <Button variant="plain" icon="trash" aria-label={poses ? 'Apagar a pose' : 'Apagar o quadro'} onClick={onDelete} disabled={off || !onDelete}>Apagar</Button>
            {onBetween && <Button variant="plain" icon="frames" onClick={onBetween} disabled={off}>Gerar o meio</Button>}
          </span>}
          {hold !== undefined && (
            <span className="am-chip">
              {poses ? 'Próxima pose em' : 'Segura'}
              <span className="am-stepper">
                <button type="button" aria-label={poses ? 'Próxima pose mais cedo' : 'Segurar por menos quadros'} disabled={off || hold <= 1} onClick={() => onHold?.(hold - 1)}>−</button>
                <span className="am-num" aria-live="polite">{hold}</span>
                <button type="button" aria-label={poses ? 'Próxima pose mais tarde' : 'Segurar por mais quadros'} disabled={off || hold >= max} onClick={() => onHold?.(hold + 1)}>+</button>
              </span>
              {hold === 1 ? 'quadro' : 'quadros'}
            </span>
          )}
          <Segmented
            label="Velocidade"
            value={fps}
            onChange={onFps}
            options={[
              { value: 12, label: '12 fps', disabled: playing },
              { value: 24, label: '24 fps', disabled: playing },
            ]}
          />
          {more}
        </div>
      )}
    </div>
  );
}

/* ExportDialog ----------------------------------------------------------- */
export type ExportFormat = 'mp4' | 'gif';
export type ExportPhase = { kind: 'idle' } | { kind: 'running'; done: number; total: number; label: string } | { kind: 'done'; name: string };

export function ExportDialog({
  format,
  onFormat,
  mp4Reason,
  voice,
  sizes,
  size,
  onSize,
  phase,
  onExport,
  onCancel,
  onSave,
  onShare,
  onClose,
}: {
  format: ExportFormat;
  onFormat: (f: ExportFormat) => void;
  /** Por que o MP4 não dá neste aparelho (undefined: dá). */
  mp4Reason?: string;
  /** O projeto tem voz: o vídeo sai com ela? (undefined: não tem voz) */
  voice?: boolean;
  sizes: { value: number; label: string }[];
  size: number;
  onSize: (v: number) => void;
  phase: ExportPhase;
  onExport: () => void;
  onCancel: () => void;
  onSave: () => void;
  onShare: () => void;
  onClose: () => void;
}) {
  const running = phase.kind === 'running';
  const done = phase.kind === 'done';
  return (
    <Dialog
      title="Exportar a animação"
      onClose={running ? onCancel : onClose}
      dismissable={!running}
      actions={
        running ? (
          <Button variant="secondary" onClick={onCancel}>Cancelar</Button>
        ) : done ? (
          <>
            <Button variant="secondary" icon="share" onClick={onShare}>Compartilhar</Button>
            <Button variant="primary" icon="image" onClick={onSave}>Salvar na galeria</Button>
          </>
        ) : (
          <>
            <Button variant="secondary" onClick={onClose}>Fechar</Button>
            <Button variant="primary" icon="film" onClick={onExport}>Exportar</Button>
          </>
        )
      }
    >
      {running ? (
        <ProgressBar label={phase.label} done={phase.done} total={phase.total} />
      ) : done ? (
        <p className="t-body">Pronto: <b>{phase.name}</b>. Salve na galeria do tablet ou mande para alguém.</p>
      ) : (
        <>
          <div className="am-field">
            <span className="label">Formato</span>
            <Segmented
              tall
              label="Formato"
              value={format}
              onChange={onFormat}
              options={[
                { value: 'mp4', label: 'Vídeo MP4', detail: mp4Reason ?? (voice ? 'com a voz' : voice === false ? 'sem som' : 'para a galeria e redes'), disabled: !!mp4Reason },
                { value: 'gif', label: 'GIF', detail: 'repete sozinho, sem som' },
              ]}
            />
          </div>
          {voice === false && !mp4Reason && <p className="t-body-sm app-muted">Este aparelho não grava som no vídeo. A animação sai completa, sem a voz.</p>}
          <div className="am-field">
            <span className="label">Tamanho</span>
            <Segmented label="Tamanho" value={size} onChange={onSize} options={sizes} />
          </div>
        </>
      )}
    </Dialog>
  );
}

/* OnionSkin -------------------------------------------------------------- */
export function OnionSkin({ before, after, onChange }: { before: number; after: number; onChange: (b: number, a: number) => void }) {
  const clamp = (v: number) => Math.max(0, Math.min(3, v));
  return (
    <div className="am-row">
      <span className="am-chip">
        <span className="am-dot app-dot-prev" aria-hidden="true" />Antes
        <span className="am-stepper">
          <button type="button" aria-label="Menos quadros antes" onClick={() => onChange(clamp(before - 1), after)}>−</button>
          <span className="am-num" aria-live="polite">{before}</span>
          <button type="button" aria-label="Mais quadros antes" onClick={() => onChange(clamp(before + 1), after)}>+</button>
        </span>
      </span>
      <span className="am-chip">
        <span className="am-dot app-dot-next" aria-hidden="true" />Depois
        <span className="am-stepper">
          <button type="button" aria-label="Menos quadros depois" onClick={() => onChange(before, clamp(after - 1))}>−</button>
          <span className="am-num" aria-live="polite">{after}</span>
          <button type="button" aria-label="Mais quadros depois" onClick={() => onChange(before, clamp(after + 1))}>+</button>
        </span>
      </span>
    </div>
  );
}

/* GuideCard -------------------------------------------------------------- */
export function GuideCard({ step, of, title, text, action, secondary }: { step: number; of: number; title: string; text: ReactNode; action?: ReactNode; secondary?: ReactNode }) {
  return (
    <section className="am-guide" aria-label="Guia">
      <div className="kicker">Guia · passo {step} de {of}</div>
      <div className="steps" style={{ gridTemplateColumns: `repeat(${of}, minmax(0, 1fr))` }} aria-hidden="true">
        {Array.from({ length: of }, (_, i) => <i key={i} className={i < step ? 'done' : undefined} />)}
      </div>
      <h3>{title}</h3>
      <p>{text}</p>
      {action}
      {secondary}
    </section>
  );
}

/* MotionCard ------------------------------------------------------------- */
export function MotionCard({ name, meta, selected, onSelect, figure }: { name: string; /** Duração; na fila do modo guiado não aparece. */ meta?: string; selected?: boolean; onSelect?: () => void; figure: ReactNode }) {
  return (
    <button type="button" className={cx('am-motion', selected && 'is-selected')} aria-pressed={selected} onClick={onSelect}>
      {figure}
      <span className="name">{name}</span>
      {meta && <span className="meta">{meta}</span>}
    </button>
  );
}

/* MouthChart: em face.tsx ------------------------------------------------ */

/* Skeleton --------------------------------------------------------------- */
export interface Joint { id: string; x: number; y: number; label: string }

export function Skeleton({ joints, bones, selected }: { joints: Joint[]; bones: [string, string][]; selected?: string }) {
  const at = Object.fromEntries(joints.map((j) => [j.id, j]));
  const sel = selected ? at[selected] : undefined;
  return (
    <g>
      {bones.map(([a, b]) => (
        <line key={`${a}-${b}`} className="am-bone" x1={at[a].x} y1={at[a].y} x2={at[b].x} y2={at[b].y} />
      ))}
      {joints.map((j) => (
        <circle key={j.id} className={cx('am-joint', j.id === selected && 'is-selected')} cx={j.x} cy={j.y} r={j.id === selected ? 7 : 5} />
      ))}
      {sel && (
        <g transform={`translate(${sel.x + 12} ${sel.y - 26})`}>
          <rect className="am-tag" width={sel.label.length * 7 + 16} height="22" rx="6" />
          <text x="8" y="15" className="app-tag-text">{sel.label}</text>
        </g>
      )}
    </g>
  );
}

/* PairCard --------------------------------------------------------------- */
type XY = { x: number; y: number };
/** Os dois traços do par (e o resto do desenho, clarinho) no tamanho do cartão. */
function PairFigure({ a, b, rest }: { a?: XY[]; b?: XY[]; rest: XY[][] }) {
  const all = [...rest, a ?? [], b ?? []].flat();
  let [x0, y0, x1, y1] = [Infinity, Infinity, -Infinity, -Infinity];
  for (const p of all) {
    x0 = Math.min(x0, p.x);
    y0 = Math.min(y0, p.y);
    x1 = Math.max(x1, p.x);
    y1 = Math.max(y1, p.y);
  }
  const k = Math.min(76 / Math.max(1, x1 - x0), 54 / Math.max(1, y1 - y0));
  const ox = 44 - ((x0 + x1) / 2) * k;
  const oy = 33 - ((y0 + y1) / 2) * k;
  const d = (l: XY[]) => {
    const step = Math.max(1, Math.floor(l.length / 24));
    const q = l.filter((_, i) => i % step === 0 || i === l.length - 1);
    return `M${q.map((p) => `${(p.x * k + ox).toFixed(1)} ${(p.y * k + oy).toFixed(1)}`).join('L')}${q.length === 1 ? 'h0' : ''}`;
  };
  return (
    <svg className="fig" viewBox="0 0 88 66" aria-hidden="true">
      {rest.length > 0 && <path className="rest" d={rest.map(d).join('')} />}
      {a && <path className="a" d={d(a)} />}
      {b && <path className="b" d={d(b)} />}
    </svg>
  );
}

export function PairCard({
  name,
  note,
  doubt,
  a,
  b,
  rest = [],
  onOk,
  onSwap,
  onAlone,
}: {
  /** "Traço 3 de 6" */
  name: string;
  /** O que acontece com ele no meio. */
  note: string;
  doubt?: boolean;
  /** O traço no primeiro e no segundo desenho (falta um: sem par). */
  a?: XY[];
  b?: XY[];
  /** O resto do primeiro desenho. */
  rest?: XY[][];
  onOk?: () => void;
  onSwap: () => void;
  onAlone?: () => void;
}) {
  return (
    <div className={cx('am-pair', doubt && 'is-doubt')}>
      <div className="head">
        <PairFigure a={a} b={b} rest={rest} />
        <div className="text" aria-live="polite">
          <span className="name">{name}</span>
          {doubt && <span className="state">Confira</span>}
          <span className="note">{note}</span>
        </div>
      </div>
      <div className="actions">
        {doubt && <Button variant="primary" icon="check" onClick={onOk}>Está certo</Button>}
        <Button variant="secondary" onClick={onSwap}>{a && b ? 'Trocar o par' : 'Escolher o par'}</Button>
        {a && b && <Button variant="ghost" onClick={onAlone}>Sem par</Button>}
      </div>
    </div>
  );
}

/** O que é cada cor da folha em "Gerar o meio". */
export function PairKey() {
  return (
    <div className="am-pair-key">
      <span><i />primeiro desenho</span>
      <span><i className="is-next" />segundo desenho</span>
      <span><i className="is-mid" />o meio, na cor do desenho</span>
    </div>
  );
}

/* DoubtMarker ------------------------------------------------------------ */
/** Sem `label`: só o anel. `side`: de que lado do anel fica a etiqueta (para não cobrir o desenho). */
export function DoubtMarker({ x, y, r = 14, label, side = 'right' }: { x: number; y: number; r?: number; label: string; side?: 'left' | 'right' }) {
  const text = `${label} · Confira`;
  const w = text.length * 6.6 + 16;
  const left = side === 'right' ? x + r + 6 : x - r - 6 - w;
  return (
    <g>
      <circle className="am-doubt" cx={x} cy={y} r={r} />
      {label && (
        <>
          <rect className="am-doubt-tag" x={left} y={y - 11} width={w} height="22" rx="6" />
          <text className="am-doubt-text" x={left + 8} y={y + 4} fontSize="12">{text}</text>
        </>
      )}
    </g>
  );
}

export function DoubtChip({ count, onNext }: { count: number; onNext?: () => void }) {
  if (count === 0) return null;
  return (
    <button type="button" className="am-chip am-doubt-chip app-chip-button" onClick={onNext}>
      <Icon.info size={16} />
      {count} para conferir
    </button>
  );
}

/* Suggestion ------------------------------------------------------------- */
export function Suggestion({ d }: { d: string }) {
  return <path className="am-suggest" d={d} />;
}

/* Botão de ajuda do guia (volta a mostrar o GuideCard) --------------------- */
export function HelpButton({ onClick }: { onClick: () => void }) {
  return <Button variant="plain" icon="info" iconOnly label="Mostrar o guia" onClick={onClick} />;
}
