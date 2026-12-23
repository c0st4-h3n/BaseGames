// Componentes da Fase 6 (design system): MouthChart (bocas e expressões) e
// AudioRecorder (gravar ou importar a voz).
import { useEffect, useRef, useState, type ReactNode } from 'react';
import { MOODS, VOICE_MAX, type LookKey, type MoodId } from '../lib/face';
import type { MouthId } from '../lib/lipsync';
import { wavePath } from './animation';
import { Button } from './controls';
import { Icon } from './icons';

const cx = (...c: (string | false | null | undefined)[]) => c.filter(Boolean).join(' ');

/* MouthChart ------------------------------------------------------------- */
export const MOUTHS: { id: MouthId; hint: string; d: string }[] = [
  { id: 'A', hint: 'Ah', d: 'M10 13q10 -2 20 0q-2 13 -10 13t-10 -13z' },
  { id: 'E', hint: 'Eh', d: 'M9 14q11 -2 22 0q-3 7 -11 7t-11 -7z' },
  { id: 'O', hint: 'Oh', d: 'M20 8a6 8 0 1 0 .01 0z' },
  { id: 'U', hint: 'Uu', d: 'M20 11a4 5 0 1 0 .01 0z' },
  { id: 'M', hint: 'M B P', d: 'M10 16h20' },
  { id: 'F', hint: 'F V', d: 'M10 13h20M12 17q8 4 16 0' },
  { id: 'L', hint: 'L D T', d: 'M10 13q10 -2 20 0q-2 10 -10 10t-10 -10zM15 20q5 -4 10 0' },
  { id: 'X', hint: 'repouso', d: 'M12 15q8 4 16 0' },
];

export type Mood = MoodId | 'neutro';
export const FACES: { id: Mood; name: string; d: string }[] = [
  { id: 'neutro', name: 'Neutro', d: 'M11 9h5M24 9h5M12 15h2M26 15h2M15 24h10' },
  { id: 'feliz', name: 'Feliz', d: 'M11 9q2.5 -2 5 0M24 9q2.5 -2 5 0M11 16q2.5 -4 5 0M24 16q2.5 -4 5 0M14 22q6 6 12 0' },
  { id: 'triste', name: 'Triste', d: 'M11 11l5 -3M24 8l5 3M12 16h2M26 16h2M15 26q5 -4 10 0' },
  { id: 'bravo', name: 'Bravo', d: 'M11 8l5 3M24 11l5 -3M12 16h2M26 16h2M15 25q5 -3 10 0' },
  { id: 'surpreso', name: 'Surpreso', d: 'M11 6q2.5 -3 5 0M24 6q2.5 -3 5 0M13.5 11a3 3 0 1 0 .01 0zM26.5 11a3 3 0 1 0 .01 0zM20 21a2.5 3.5 0 1 0 .01 0z' },
  { id: 'piscar', name: 'Piscar', d: 'M11 10h5M24 10h5M11 16h5M24 16h5M15 24h10' },
];

const Pic = ({ d }: { d: string }) => (
  <svg viewBox="0 0 40 32" fill="none" stroke="currentColor" strokeWidth="2.25" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
    <path d={d} />
  </svg>
);

export function MouthChart({
  done,
  current,
  onPick,
  thumb,
  picking,
}: {
  done: readonly string[];
  current?: string;
  onPick?: (id: MouthId) => void;
  /** O desenho da pessoa para um formato pronto. */
  thumb?: (id: MouthId) => ReactNode;
  /** Escolhendo a boca de um trecho (e não o que desenhar). */
  picking?: boolean;
}) {
  return (
    <div className="am-mouths is-fluid" role="group" aria-label={picking ? 'Trocar a boca do trecho' : 'Bocas'}>
      {MOUTHS.map((m) => {
        const has = done.includes(m.id);
        return (
          <button key={m.id} type="button" className={cx('am-mouth', !has && 'is-todo', current === m.id && 'is-current')} aria-pressed={current === m.id} onClick={() => onPick?.(m.id)} aria-label={`Boca ${m.id}, ${m.hint}${has ? '' : ', falta desenhar'}`}>
            {(has && thumb?.(m.id)) || <Pic d={m.d} />}
            <b>{m.id}</b>
            <span>{has || picking ? m.hint : 'desenhar'}</span>
          </button>
        );
      })}
    </div>
  );
}

export function MoodChart({ done, current, onPick, picking }: { done: readonly string[]; current?: string; onPick?: (id: Mood) => void; picking?: boolean }) {
  return (
    <div className="am-mouths is-moods" role="group" aria-label={picking ? 'Trocar a expressão do trecho' : 'Expressões'}>
      {FACES.map((m) => {
        const has = done.includes(m.id);
        return (
          <button key={m.id} type="button" className={cx('am-mouth', !has && 'is-todo', current === m.id && 'is-current')} aria-pressed={current === m.id} onClick={() => onPick?.(m.id)} aria-label={`Expressão ${m.name}${has ? '' : ', falta desenhar'}`}>
            <Pic d={m.d} />
            <span>{m.name}</span>
          </button>
        );
      })}
    </div>
  );
}

export const lookName = (k: LookKey | 'X' | 'neutro') => (k === 'neutro' ? 'Neutro' : (MOODS.find((m) => m.id === k)?.name ?? `Boca ${k}`));

/* AudioRecorder ---------------------------------------------------------- */
export type RecorderState =
  | { kind: 'empty' }
  | { kind: 'recording'; level: () => number; time: () => number }
  | { kind: 'syncing' }
  | { kind: 'ready'; name: string; dur: number; loud: number[]; playing: boolean };

const clock = (s: number) => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`;
export const sec = (s: number) => `${(Math.round(s * 10) / 10).toString().replace('.', ',')} s`;
const BARS = 48;

export function Wave({ values }: { values: number[] }) {
  return (
    <svg className="am-wave" viewBox={`0 0 ${Math.max(1, values.length)} 48`} preserveAspectRatio="none" aria-hidden="true">
      <path d={wavePath(values, 1, 48)} />
    </svg>
  );
}

/** Junta os valores em no máximo `n` barras (a mais alta de cada grupo). */
export function squeeze(v: number[], n: number): number[] {
  if (v.length <= n) return v;
  return Array.from({ length: n }, (_, i) => Math.max(...v.slice(Math.floor((i * v.length) / n), Math.floor(((i + 1) * v.length) / n))));
}

export function LiveWave({ level, time, onLimit, big }: { level: () => number; time: () => number; onLimit: () => void; big?: boolean }) {
  const [bars, setBars] = useState<number[]>(() => Array(BARS).fill(0));
  const [t, setT] = useState(0);
  const limit = useRef(onLimit);
  limit.current = onLimit;
  useEffect(() => {
    const id = setInterval(() => {
      setBars((b) => [...b.slice(1), level()]);
      setT(time());
      if (time() >= VOICE_MAX) {
        clearInterval(id);
        limit.current();
      }
    }, 80);
    return () => clearInterval(id);
  }, [level, time]);
  if (big)
    return (
      <>
        <Wave values={bars} />
        <span className="time">{clock(t)}</span>
      </>
    );
  return (
    <>
      <div className="row">
        <span className="state" role="status"><i className="rec" />Gravando</span>
        <span className="time">{clock(t)} <span>de {clock(VOICE_MAX)}</span></span>
      </div>
      <Wave values={bars} />
    </>
  );
}

export function AudioRecorder({
  state,
  problem,
  onRecord,
  onStop,
  onImport,
  onListen,
  onDelete,
}: {
  state: RecorderState;
  problem?: string | null;
  onRecord: () => void;
  onStop: () => void;
  onImport: () => void;
  onListen: () => void;
  onDelete: () => void;
}) {
  return (
    <div className={cx('am-recorder', state.kind === 'recording' && 'is-recording')}>
      {state.kind === 'empty' && (
        <div className="row">
          <Button variant="primary" icon="mic" onClick={onRecord}>Gravar a voz</Button>
          <Button variant="secondary" onClick={onImport}>Importar</Button>
        </div>
      )}
      {state.kind === 'recording' && (
        <>
          <LiveWave level={state.level} time={state.time} onLimit={onStop} />
          <Button variant="primary" icon="check" onClick={onStop}>Parar</Button>
        </>
      )}
      {state.kind === 'syncing' && <span className="state" role="status"><Icon.face size={18} />Ajustando as bocas…</span>}
      {state.kind === 'ready' && (
        <>
          <div className="row">
            <span className="state"><span className="name">{state.name}</span></span>
            <span className="time">{sec(state.dur)}</span>
          </div>
          <Wave values={squeeze(state.loud, 72).map((v) => v / 9)} />
          <div className="row">
            <Button variant="secondary" icon={state.playing ? 'pause' : 'play'} onClick={onListen}>{state.playing ? 'Pausar' : 'Ouvir'}</Button>
            <Button variant="plain" icon="mic" iconOnly label="Gravar de novo" onClick={onRecord} />
            <Button variant="plain" icon="folder" iconOnly label="Importar outro áudio" onClick={onImport} />
            <Button variant="plain" icon="trash" iconOnly label="Apagar a voz" onClick={onDelete} />
          </div>
        </>
      )}
      {problem && <p className="problem" role="alert">{problem}</p>}
    </div>
  );
}
