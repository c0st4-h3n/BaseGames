// Componentes do modo guiado (design system): GuidedScreen, StepBar,
// StartCard, CharacterCard, Menu, ToolButton com nome e o gravador grande.
import { useEffect, useRef, type ReactNode } from 'react';
import { castLayers, type ArmPose, type Character, type Shape } from '../lib/characters';
import type { LookKey } from '../lib/face';
import { useBackHandler } from '../lib/back';
import { Button } from './controls';
import { LiveWave, Wave, sec, squeeze, type RecorderState } from './face';
import { Icon, type IconName } from './icons';

const cx = (...c: (string | false | null | undefined)[]) => c.filter(Boolean).join(' ');

/* GuidedScreen ------------------------------------------------------------ */
export function GuidedScreen({ children }: { children: ReactNode }) {
  return <div className="am-guided app-safe">{children}</div>;
}

/** Título e, se couber, uma frase. */
export function Ask({ title, text }: { title: string; text?: string }) {
  return (
    <div className="am-ask" aria-live="polite">
      <h1>{title}</h1>
      {text && <p>{text}</p>}
    </div>
  );
}

/* StepBar ----------------------------------------------------------------- */
export function StepBar({ steps, now, reach, onGo }: { steps: readonly string[]; now: number; reach: number; onGo: (i: number) => void }) {
  return (
    <>
      <ol className="am-steps" aria-label="Passos">
        {steps.map((s, i) => (
          <li key={s}>
            <button type="button" className={i === now ? 'is-now' : i <= reach ? 'is-done' : undefined} aria-current={i === now ? 'step' : undefined} onClick={() => onGo(i)}>
              <b>{i !== now && (i < now || i < reach) ? <Icon.check size={14} strokeWidth={2.5} /> : i + 1}</b>
              {s}
            </button>
          </li>
        ))}
      </ol>
      <div className="am-steps-short">
        Passo {now + 1} de {steps.length} · {steps[now]}
        <i aria-hidden="true">
          {steps.map((s, i) => (
            <u key={s} className={i <= now ? 'is-on' : undefined} />
          ))}
        </i>
      </div>
    </>
  );
}

/* StartCard --------------------------------------------------------------- */
export function StartCard({ picture, title, text, onClick, disabled }: { picture: ReactNode; title: string; text: string; onClick: () => void; disabled?: boolean }) {
  return (
    <button type="button" className="am-start" onClick={onClick} disabled={disabled}>
      <span className="pic">{picture}</span>
      <b>{title}</b>
      <span className="t">{text}</span>
    </button>
  );
}

/* CharacterCard ----------------------------------------------------------- */
const path = (s: Shape) => s.pts.map((p, i) => `${i ? 'L' : 'M'}${p.x.toFixed(1)} ${p.y.toFixed(1)}`).join('') + (s.w === undefined ? 'Z' : '');

/** O personagem pronto em desenho (unidades dele: a folha é −125 −212 250 335). */
export function CastFigure({ who, pose, talking }: { who: Character; pose?: ArmPose; talking?: LookKey }) {
  return (
    <g strokeLinecap="round" strokeLinejoin="round">
      {castLayers(who, pose, talking)
        .reverse()
        .flatMap((l) => l.shapes.map((s, i) => <path key={`${l.part}${i}`} d={path(s)} fill={s.w === undefined ? s.color : 'none'} stroke={s.w === undefined ? undefined : s.color} strokeWidth={s.w} />))}
    </g>
  );
}

export function CharacterCards({ list, value, onPick }: { list: Character[]; value: string | undefined; onPick: (id: string) => void }) {
  return (
    <div className="am-cast" role="group" aria-label="Personagens prontos">
      {list.map((c) => (
        <button key={c.id} type="button" className={c.id === value ? 'is-selected' : undefined} aria-pressed={c.id === value} onClick={() => onPick(c.id)}>
          <svg viewBox="-125 -212 250 335" aria-hidden="true">
            <CastFigure who={c} pose={c.id === value ? { D: [128, 175] } : undefined} />
          </svg>
          {c.name}
        </button>
      ))}
    </div>
  );
}

/* Menu -------------------------------------------------------------------- */
export interface MenuItem {
  icon: IconName;
  label: string;
  hint?: string;
  danger?: boolean;
  disabled?: boolean;
  onPick: () => void;
}

/** Aberto pelos três pontos. Fecha ao tocar fora, com Esc e com o voltar. `null` é um traço entre grupos. */
export function Menu({ label, items, onClose }: { label: string; items: (MenuItem | null)[]; onClose: () => void }) {
  const ref = useRef<HTMLDivElement>(null);
  const close = useRef(onClose);
  close.current = onClose;
  useBackHandler(true, onClose);
  useEffect(() => {
    const prev = document.activeElement as HTMLElement | null;
    ref.current?.querySelector('button')?.focus({ preventScroll: true });
    const key = (e: KeyboardEvent) => {
      if (e.key === 'Escape') close.current();
      if (e.key !== 'ArrowDown' && e.key !== 'ArrowUp') return;
      e.preventDefault();
      const all = [...(ref.current?.querySelectorAll<HTMLElement>('button:not(:disabled)') ?? [])];
      all[(all.indexOf(document.activeElement as HTMLElement) + (e.key === 'ArrowDown' ? 1 : -1) + all.length) % all.length]?.focus();
    };
    document.addEventListener('keydown', key);
    return () => {
      document.removeEventListener('keydown', key);
      prev?.focus?.({ preventScroll: true });
    };
  }, []);
  return (
    <>
      <div className="app-menu-veil" onPointerDown={onClose} />
      <div className="am-menu app-menu" role="menu" aria-label={label} ref={ref}>
        {items.map((it, i) => {
          if (!it) return <hr key={i} />;
          const I = Icon[it.icon];
          return (
            <button
              key={it.label}
              type="button"
              role="menuitem"
              className={it.danger ? 'is-danger' : undefined}
              disabled={it.disabled}
              onClick={() => {
                onClose();
                it.onPick();
              }}
            >
              <I size={20} />
              <span>
                {it.label}
                {it.hint && <small>{it.hint}</small>}
              </span>
            </button>
          );
        })}
      </div>
    </>
  );
}

/* ToolButton com nome ----------------------------------------------------- */
export function NamedTool({ icon, color, name, active, disabled, onClick }: { icon?: IconName; color?: string; name: string; active?: boolean; disabled?: boolean; onClick: () => void }) {
  const I = icon && Icon[icon];
  return (
    <button type="button" className={cx('am-tool has-name', active && 'is-active')} aria-pressed={active} disabled={disabled} onClick={onClick}>
      {I ? <I size={22} /> : <span className="am-colordot" style={{ background: color }} />}
      {name}
    </button>
  );
}

/* AudioRecorder grande ---------------------------------------------------- */
export function BigRecorder({ state, problem, onRecord, onStop, onImport }: { state: RecorderState; problem?: string | null; onRecord: () => void; onStop: () => void; onImport: () => void }) {
  return (
    <div className={cx('am-voice', state.kind === 'recording' && 'is-recording')}>
      {state.kind === 'empty' && (
        <>
          <button type="button" className="am-mic" aria-label="Gravar" onClick={onRecord}>
            <Icon.mic size={30} />
          </button>
          <Button icon="wave" onClick={onImport}>Usar um áudio</Button>
          {problem && <p className="problem" role="alert">{problem}</p>}
        </>
      )}
      {state.kind === 'recording' && (
        <>
          <button type="button" className="am-mic" aria-label="Parar" onClick={onStop}>
            <Icon.stop size={28} fill="currentColor" />
          </button>
          <LiveWave level={state.level} time={state.time} onLimit={onStop} big />
        </>
      )}
      {state.kind === 'syncing' && <span role="status">Ajustando a boca…</span>}
      {state.kind === 'ready' && (
        <>
          <Button icon="mic" onClick={onRecord}>Gravar de novo</Button>
          <Wave values={squeeze(state.loud, 72).map((v) => v / 9)} />
          <span className="time">{sec(state.dur)}</span>
        </>
      )}
    </div>
  );
}
