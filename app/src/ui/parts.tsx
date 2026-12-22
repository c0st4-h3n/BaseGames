// Componentes da Fase 4 (design system): PartPicker e SelectionBar.
import type { ReactNode } from 'react';
import { GROUPS, PARTS, type PartId } from '../lib/parts';
import { Button } from './controls';
import { Icon } from './icons';

export type PartState = 'done' | 'current' | 'todo';

const SAY: Record<PartState, string> = { done: 'desenhada', current: 'desenhando agora', todo: 'falta desenhar' };

/**
 * As partes do personagem em grupos. `state` diz como cada uma está (no
 * guiado, que só pede as 19 de costume); sem `state`, todas aparecem como
 * escolha simples (separar uma parte), com pescoço, rabo e asas.
 */
export function PartPicker({
  state,
  current,
  onPick,
  disabled,
  label = 'Partes do personagem',
}: {
  state?: (p: PartId) => PartState;
  current?: PartId | null;
  onPick: (p: PartId) => void;
  /** Partes que não dá para escolher (já existem, por exemplo). */
  disabled?: (p: PartId) => boolean;
  label?: string;
}) {
  return (
    <div className="am-parts" role="group" aria-label={label}>
      {(state ? GROUPS.filter((g) => g.id !== 'bichos') : GROUPS).map((g) => (
        <div key={g.id} className="group" role="group" aria-label={g.name}>
          <h4>{g.name}</h4>
          <div className="row">
            {g.parts.map((p) => {
              const st: PartState | null = state ? (p === current ? 'current' : state(p)) : null;
              const name = PARTS[p].short;
              const say = st ? `, ${SAY[st]}` : '';
              return (
                <button
                  key={p}
                  type="button"
                  className={`am-part${st ? ` is-${st}` : ''}`}
                  aria-pressed={st ? st === 'current' : undefined}
                  aria-label={`${PARTS[p].name}${say}`}
                  disabled={disabled?.(p)}
                  onClick={() => onPick(p)}
                >
                  {st === 'done' && <Icon.check size={16} />}
                  {name}
                </button>
              );
            })}
          </div>
        </div>
      ))}
    </div>
  );
}

/** Amostra de dúvida (anel tracejado) do chip "N para conferir". */
function DoubtRing() {
  return (
    <svg width="14" height="14" viewBox="0 0 14 14" aria-hidden="true">
      <circle cx="7" cy="7" r="5.5" className="am-doubt" strokeWidth="1.75" strokeDasharray="3 2" />
    </svg>
  );
}

/** Barra do Laço: a seleção atual, ou a sugestão de completar depois de separar. */
export function SelectionBar(
  props:
    | { kind: 'selecting'; areas: string; doubts: number; onNextDoubt?: () => void; onClear: () => void; onSeparate: () => void; className?: string }
    | { kind: 'suggest'; text: ReactNode; onDismiss: () => void; onComplete: () => void; className?: string },
) {
  if (props.kind === 'suggest') {
    return (
      <div className={`am-selbar ${props.className ?? ''}`} role="toolbar" aria-label="Sugestão do Animô">
        <span className="what is-suggest">
          <i aria-hidden="true" />
          {props.text}
        </span>
        <span className="grow" />
        <Button variant="ghost" onClick={props.onDismiss}>Agora não</Button>
        <Button variant="primary" icon="check" onClick={props.onComplete}>Completar</Button>
      </div>
    );
  }
  return (
    <div className={`am-selbar ${props.className ?? ''}`} role="toolbar" aria-label="Seleção">
      <span className="what">
        <i aria-hidden="true" />
        Seleção <span>{props.areas}</span>
      </span>
      {props.doubts > 0 && (
        <button type="button" className="am-chip am-doubt-chip app-chip-button" onClick={props.onNextDoubt}>
          <DoubtRing />
          {props.doubts} para conferir
        </button>
      )}
      <span className="grow" />
      <Button variant="ghost" onClick={props.onClear}>Limpar</Button>
      <Button variant="primary" icon="scissors" onClick={props.onSeparate}>Separar como parte</Button>
    </div>
  );
}
