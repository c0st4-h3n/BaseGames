// Componentes de animação e guia: Timeline, FrameControls, ExportDialog,
// OnionSkin, GuideCard, MotionCard, MouthChart, Skeleton, DoubtMarker, Suggestion.
// Na Fase 0 eles existem para o catálogo e para o esqueleto do editor;
// cada fase seguinte liga os dados de verdade. As camadas estão em layers.tsx.
import { useEffect, useRef, type PointerEvent as RPointerEvent, type ReactNode } from 'react';
import { Icon } from './icons';
import { Button, ProgressBar, Segmented } from './controls';
import { Dialog } from './navigation';

const cx = (...c: (string | false | null | undefined)[]) => c.filter(Boolean).join(' ');

/* Timeline --------------------------------------------------------------- */
export type CellState = 'key' | 'hold' | 'gen' | 'empty';
export interface MouthBlock { letter: string; span: number; rest?: boolean }
export interface TimelineTrack {
  id: number | string;
  label: string;
  cells: CellState[];
  selected?: boolean;
}

const CELL_SAY: Record<CellState, string> = { key: 'quadro-chave', hold: 'segurando o anterior', gen: 'gerado', empty: 'vazio' };
const two = (i: number) => String(i + 1).padStart(2, '0');

/**
 * Linha do tempo em trilhas. A fila de cima escolhe o quadro (tocar ou
 * arrastar); tocar numa célula escolhe o quadro e a camada; tocar no rótulo
 * escolhe a camada.
 */
export function Timeline({
  tracks,
  count,
  current,
  onFrame,
  onTrack,
  mouths,
}: {
  tracks: TimelineTrack[];
  /** Quantas colunas mostrar. */
  count: number;
  current: number;
  onFrame?: (f: number) => void;
  onTrack?: (id: TimelineTrack['id']) => void;
  mouths?: MouthBlock[];
}) {
  const head = useRef<HTMLDivElement>(null);
  const scrub = useRef<number | null>(null);
  const cols = Array.from({ length: count }, (_, i) => i);

  // O quadro atual sempre à vista (tocando, andando com as setas).
  useEffect(() => {
    const el = head.current?.querySelector<HTMLElement>(`[data-f="${current}"]`);
    const box = el?.closest<HTMLElement>('.am-timeline-scroll');
    if (!el || !box) return;
    const label = box.querySelector<HTMLElement>('.am-track-label')?.offsetWidth ?? 0;
    const er = el.getBoundingClientRect();
    const br = box.getBoundingClientRect();
    const left = br.left + label + 8;
    if (er.left < left) box.scrollLeft -= left - er.left;
    else if (er.right > br.right - 8) box.scrollLeft += er.right - br.right + 8;
  }, [current]);

  const frameAt = (x: number, y: number) => {
    const el = document.elementFromPoint(x, y)?.closest<HTMLElement>('[data-f]');
    return el ? Number(el.dataset.f) : null;
  };
  const down = (e: RPointerEvent<HTMLDivElement>) => {
    const f = frameAt(e.clientX, e.clientY);
    if (f === null) return;
    e.currentTarget.setPointerCapture(e.pointerId);
    scrub.current = e.pointerId;
    onFrame?.(f);
  };
  const move = (e: RPointerEvent<HTMLDivElement>) => {
    if (scrub.current !== e.pointerId) return;
    const r = e.currentTarget.getBoundingClientRect();
    const f = frameAt(e.clientX, r.top + r.height / 2);
    if (f !== null && f !== current) onFrame?.(f);
  };
  const up = () => (scrub.current = null);

  return (
    <div className="am-timeline">
    <div className="am-timeline-scroll am-stack app-timeline-tracks">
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
          style={{ touchAction: 'none' }}
        >
          {cols.map((i) => (
            <button
              key={i}
              type="button"
              data-f={i}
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
      {tracks.map((t) => (
        <div className={cx('am-track', t.selected && 'is-selected')} key={t.id}>
          <button type="button" className="am-track-label" aria-pressed={!!t.selected} onClick={() => onTrack?.(t.id)} title={t.label}>
            {t.label}
          </button>
          <div className="am-cells is-scroll" role="group" aria-label={`Quadros de ${t.label}`}>
            {cols.map((i) => {
              const c = t.cells[i] ?? 'empty';
              return (
                <button
                  key={i}
                  type="button"
                  className={cx('am-cell', c === 'key' && 'is-key', c === 'hold' && 'is-hold', c === 'gen' && 'is-gen', current === i && (c === 'key' || c === 'gen' ? 'is-current' : 'is-col'))}
                  aria-label={`Quadro ${i + 1}, ${CELL_SAY[c]}`}
                  onClick={() => {
                    onTrack?.(t.id);
                    onFrame?.(i);
                  }}
                >
                  {c === 'key' || c === 'gen' ? two(i) : ''}
                </button>
              );
            })}
          </div>
        </div>
      ))}
      {mouths && (
        <div className="am-track">
          <span className="am-track-label">Boca</span>
          <div className="am-cells is-scroll">
            {mouths.map((m, i) => (
              <span key={i} className={cx('am-mouth-block', m.rest && 'is-rest')} style={{ gridColumn: `span ${m.span}` }}>
                {m.rest ? 'repouso' : m.letter}
              </span>
            ))}
          </div>
        </div>
      )}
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
      Quadro {two(frame)} <span>de {total} · {time}</span>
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
  hold,
  onHold,
  fps,
  onFps,
  disabled,
  poses,
}: {
  frame: number;
  total: number;
  time: string;
  playing: boolean;
  onPrev: () => void;
  onPlay: () => void;
  onNext: () => void;
  onNew: () => void;
  /** Sem desenho no quadro: sem duplicar. */
  onDuplicate?: () => void;
  /** Sem pose no quadro: sem apagar. */
  onDelete?: () => void;
  /** Exposição do desenho atual (sem desenho: sem o controle). */
  hold?: number;
  onHold: (n: number) => void;
  fps: 12 | 24;
  onFps: (f: 12 | 24) => void;
  /** Camada travada ou nenhuma camada: só andar e tocar. */
  disabled?: boolean;
  /** Etapa Animar: os botões tratam das poses do esqueleto (`hold` vira o tempo até a próxima). */
  poses?: boolean;
}) {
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
      <span className="group">
        <Button variant="secondary" icon="plus" onClick={onNew} disabled={off}>{poses ? 'Pose nova' : 'Quadro novo'}</Button>
        {!poses && <Button variant="plain" icon="copy" iconOnly label="Duplicar o quadro" onClick={onDuplicate} disabled={off || !onDuplicate} />}
        <Button variant="plain" icon="trash" iconOnly label={poses ? 'Apagar a pose' : 'Apagar o quadro'} onClick={onDelete} disabled={off || !onDelete} />
      </span>
      {hold !== undefined && (
        <span className="am-chip">
          {poses ? 'Próxima pose em' : 'Segura'}
          <span className="am-stepper">
            <button type="button" aria-label={poses ? 'Próxima pose mais cedo' : 'Segurar por menos quadros'} disabled={off || hold <= 1} onClick={() => onHold(hold - 1)}>−</button>
            <span className="am-num" aria-live="polite">{hold}</span>
            <button type="button" aria-label={poses ? 'Próxima pose mais tarde' : 'Segurar por mais quadros'} disabled={off || hold >= max} onClick={() => onHold(hold + 1)}>+</button>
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
                { value: 'mp4', label: 'Vídeo MP4', detail: mp4Reason ?? 'para a galeria e redes', disabled: !!mp4Reason },
                { value: 'gif', label: 'GIF', detail: 'repete sozinho, sem som' },
              ]}
            />
          </div>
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
export function MotionCard({ name, meta, selected, onSelect, pose }: { name: string; meta: string; selected?: boolean; onSelect?: () => void; pose: string }) {
  return (
    <button type="button" className={cx('am-motion', selected && 'is-selected')} aria-pressed={selected} onClick={onSelect}>
      <svg width="64" height="64" viewBox="0 0 64 64" aria-hidden="true">
        <path className="fig" d={pose} fill="none" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round" />
      </svg>
      <span className="name">{name}</span>
      <span className="meta">{meta}</span>
    </button>
  );
}

/* MouthChart ------------------------------------------------------------- */
export const MOUTHS = [
  { id: 'A', hint: 'pá' },
  { id: 'E', hint: 'é' },
  { id: 'O', hint: 'ó' },
  { id: 'U', hint: 'u' },
  { id: 'M', hint: 'm, b, p' },
  { id: 'F', hint: 'f, v' },
  { id: 'L', hint: 'l, d, t' },
  { id: 'X', hint: 'repouso' },
] as const;

export function MouthChart({ done, current, onPick }: { done: string[]; current?: string; onPick?: (id: string) => void }) {
  return (
    <div className="am-mouths" role="list" aria-label="Bocas">
      {MOUTHS.map((m) => {
        const has = done.includes(m.id);
        return (
          <button key={m.id} type="button" className={cx('am-mouth', !has && 'is-todo', current === m.id && 'is-current')} onClick={() => onPick?.(m.id)} aria-label={`Boca ${m.id}, ${m.hint}${has ? '' : ', falta desenhar'}`}>
            <b>{m.id}</b>
            <span>{has ? m.hint : 'desenhar'}</span>
          </button>
        );
      })}
    </div>
  );
}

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
