// Componentes de animação e guia: LayerRow, Timeline, OnionSkin, GuideCard,
// MotionCard, MouthChart, Skeleton, DoubtMarker, Suggestion.
// Na Fase 0 eles existem para o catálogo e para o esqueleto do editor;
// cada fase seguinte liga os dados de verdade.
import type { ReactNode } from 'react';
import { Icon } from './icons';
import { Button } from './controls';

const cx = (...c: (string | false | null | undefined)[]) => c.filter(Boolean).join(' ');

/* LayerRow --------------------------------------------------------------- */
export function LayerRow({ name, sub, selected, visible = true, onToggle, onSelect }: { name: string; sub: string; selected?: boolean; visible?: boolean; onToggle?: () => void; onSelect?: () => void }) {
  const Eye = visible ? Icon.eye : Icon.eyeOff;
  return (
    <div className={cx('am-layer', selected && 'is-selected')} onClick={onSelect} aria-current={selected ? 'true' : undefined}>
      <span className="thumb" aria-hidden="true" />
      <div className="grow">
        <div className="name">{name}</div>
        <div className="sub">{sub}</div>
      </div>
      <button type="button" className={cx('eye', !visible && 'is-off')} aria-label={`${visible ? 'Ocultar' : 'Mostrar'} ${name}`} onClick={(e) => { e.stopPropagation(); onToggle?.(); }}>
        <Eye size={18} />
      </button>
    </div>
  );
}

export function LayerList({ children }: { children: ReactNode }) {
  return <div className="am-layers" role="list" aria-label="Camadas">{children}</div>;
}

/* Timeline --------------------------------------------------------------- */
export type CellState = 'key' | 'gen' | 'empty';
export interface MouthBlock { letter: string; span: number; rest?: boolean }

export function Timeline({ tracks, current, mouths }: { tracks: { label: string; cells: CellState[] }[]; current?: number; mouths?: MouthBlock[] }) {
  const n = Math.max(12, ...tracks.map((t) => t.cells.length));
  const grid = { gridTemplateColumns: `repeat(${n}, minmax(0, 1fr))` };
  return (
    <div className="am-timeline">
      {tracks.map((t) => (
        <div className="am-track" key={t.label}>
          <span className="am-track-label">{t.label}</span>
          <div className="am-cells" style={grid}>
            {t.cells.map((c, i) => (
              <span
                key={i}
                className={cx('am-cell', c === 'key' && 'is-key', c === 'gen' && 'is-gen', current === i && 'is-current')}
                aria-label={`Quadro ${i + 1}${c === 'key' ? ', quadro-chave' : c === 'gen' ? ', gerado' : ''}`}
              >
                {i + 1}
              </span>
            ))}
          </div>
        </div>
      ))}
      {mouths && (
        <div className="am-track">
          <span className="am-track-label">Boca</span>
          <div className="am-cells" style={grid}>
            {mouths.map((m, i) => (
              <span key={i} className={cx('am-mouth-block', m.rest && 'is-rest')} style={{ gridColumn: `span ${m.span}` }}>
                {m.rest ? 'repouso' : m.letter}
              </span>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

export function TimelineLegend() {
  return (
    <div className="am-row">
      <span className="am-legend"><i className="app-swatch-key" />Quadro-chave</span>
      <span className="am-legend"><i className="app-swatch-gen" />Gerado</span>
      <span className="am-legend"><i className="app-swatch-empty" />Vazio</span>
    </div>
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
export function DoubtMarker({ x, y, r = 14, label }: { x: number; y: number; r?: number; label: string }) {
  const text = `${label} · Confira`;
  const w = text.length * 6.6 + 16;
  return (
    <g>
      <circle className="am-doubt" cx={x} cy={y} r={r} />
      <rect className="am-doubt-tag" x={x + r + 6} y={y - 11} width={w} height="22" rx="6" />
      <text className="am-doubt-text" x={x + r + 14} y={y + 4} fontSize="12">{text}</text>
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
