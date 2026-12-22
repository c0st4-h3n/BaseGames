// Componentes da Fase 5 (design system): Skeleton na folha, SkeletonPicker,
// PoseCard e PropertyList.
import { type KeyboardEvent, type ReactNode } from 'react';
import { testsOf, viewTestPose } from '../lib/motion';
import { RIGS, RIG_KINDS, VIEWS, VIEW_TEMPLATE, figure, shortJoint, usualView, type JointId, type Pose, type Rest, type RigKind, type View } from '../lib/rig';
import { DoubtMarker } from './animation';

export const tagWidth = (text: string) => text.length * 7 + 16;

/** Com mais dúvidas que isso, só a junta escolhida mostra a etiqueta (senão uma tapa a outra). */
const MAX_TAGS = 6;

/**
 * O esqueleto por cima da folha. A posição de cada coisa quem põe é o palco
 * (data-a/data-b nos ossos, data-j nas juntas), a cada quadro de tela.
 */
export function SkeletonOverlay({ kind, rest, doubts, joint }: { kind: RigKind; rest: Rest; doubts: JointId[]; joint: JointId | null }) {
  const def = RIGS[kind];
  const off = 'translate(-999 -999)';
  const tags = doubts.length <= MAX_TAGS && matchMedia('(min-width: 600px)').matches;
  const label = joint && !doubts.includes(joint) ? shortJoint(kind, joint) : null;
  return (
    <g>
      {def.links.map((l) => (
        <line key={`${l.a}-${l.b}`} className="am-bone is-link" data-a={l.a} data-b={l.b} />
      ))}
      {def.bones.map((b) => (
        <line key={b.id} className={`am-bone${joint === b.a ? ' is-selected' : ''}`} data-a={b.a} data-b={b.b} />
      ))}
      {def.joints.map((j) => (
        <g key={j.id} data-j={j.id} transform={off}>
          <circle className={`am-joint${j.id === joint ? ' is-selected' : ''}`} r={j.id === joint ? 7 : 5} />
        </g>
      ))}
      {doubts.map((id) => (
        <g key={`d-${id}`} data-j={id} transform={off}>
          <DoubtMarker x={0} y={0} label={tags || id === joint ? shortJoint(kind, id) : ''} side={rest[id].x < (rest.pescoco.x + rest.quadril.x) / 2 ? 'left' : 'right'} />
        </g>
      ))}
      {label && (
        <g data-j={joint} data-tag="1" transform={off}>
          <g transform="translate(12 -30)">
            <rect className="am-tag" width={tagWidth(label)} height="22" rx="6" />
            <text x="8" y="15" className="app-tag-text">{label}</text>
          </g>
        </g>
      )}
    </g>
  );
}

/** Figura de palitos dos cartões. */
export function RigFigure({ kind, pose, size = 64, view }: { kind: RigKind; pose?: Pose; size?: number; view?: View }) {
  const f = figure(kind, pose, 80, view);
  return (
    <svg viewBox="0 0 80 80" width={size} height={size} aria-hidden="true">
      <g className="fig">
        <circle className={f.back ? 'hair' : undefined} cx={f.head.x} cy={f.head.y} r={f.head.r} />
        {f.lines.map(([a, b], i) => (
          <line key={i} x1={a.x} y1={a.y} x2={b.x} y2={b.y} />
        ))}
        {f.nose && <line x1={f.nose[0].x} y1={f.nose[0].y} x2={f.nose[1].x} y2={f.nose[1].y} />}
      </g>
      {f.eyes.map((p, i) => (
        <circle key={`o${i}`} className="eye" cx={p.x} cy={p.y} r="1.4" />
      ))}
      {f.joints.map((p, i) => (
        <circle key={i} className="joint" cx={p.x} cy={p.y} r="2.6" />
      ))}
    </svg>
  );
}

/** As setas andam entre os cartões (Enter ou espaço escolhe: trocar monta o esqueleto de novo). */
function arrows(e: KeyboardEvent<HTMLDivElement>) {
  const by = e.key === 'ArrowRight' || e.key === 'ArrowDown' ? 1 : e.key === 'ArrowLeft' || e.key === 'ArrowUp' ? -1 : 0;
  if (!by) return;
  e.preventDefault();
  const all = e.currentTarget.children;
  const at = Array.from(all).indexOf(document.activeElement as Element);
  (all[(at + by + all.length) % all.length] as HTMLElement | undefined)?.focus();
}

export const VIEW_NAMES: Record<View, string> = { frente: 'De frente', lado: 'De lado', costas: 'De costas' };

/** Em que vista o personagem foi desenhado (`value` null: o Animô descobre). */
export function ViewPicker({ kind, value, onChange }: { kind: RigKind; value: View | null; onChange: (v: View) => void }) {
  return (
    <div className="am-rigs is-views" role="radiogroup" aria-label="Como ele foi desenhado" onKeyDown={arrows}>
      {VIEWS.map((v, i) => (
        <button key={v} type="button" role="radio" aria-checked={v === value} tabIndex={v === value || (!value && !i) ? 0 : -1} className={`am-rig${v === value ? ' is-selected' : ''}`} onClick={() => onChange(v)}>
          <RigFigure kind={kind} view={v} />
          <span className="name">{VIEW_NAMES[v]}</span>
        </button>
      ))}
    </div>
  );
}

export function SkeletonPicker({ value, onChange }: { value: RigKind; onChange: (k: RigKind) => void }) {
  return (
    <div className="am-rigs" role="radiogroup" aria-label="Tipo de esqueleto" onKeyDown={arrows}>
      {RIG_KINDS.map((k) => (
        <button key={k} type="button" role="radio" aria-checked={k === value} tabIndex={k === value ? 0 : -1} className={`am-rig${k === value ? ' is-selected' : ''}`} onClick={() => onChange(k)}>
          <RigFigure kind={k} />
          <span className="name">{RIGS[k].name}</span>
          <span className="meta">{RIGS[k].bones.length} ossos</span>
        </button>
      ))}
    </div>
  );
}

/** Rodapé "Teste o esqueleto": 6 poses que não entram na animação. */
export function PoseCards({ kind, view = usualView(kind), value, onPick }: { kind: RigKind; view?: View; value: string; onPick: (id: string) => void }) {
  return (
    <div className="am-poses" role="group" aria-label="Poses de teste">
      {testsOf(kind, view).map((t) => (
        <button key={t.id} type="button" className={`am-pose${t.id === value ? ' is-selected' : ''}`} aria-pressed={t.id === value} onClick={() => onPick(t.id)}>
          <RigFigure kind={kind} view={view} pose={viewTestPose({ kind, view, face: 1, rest: VIEW_TEMPLATE[kind][view] }, t)} size={52} />
          {t.name}
        </button>
      ))}
    </div>
  );
}

export interface Property {
  id: string | number;
  name: string;
  value: ReactNode;
  onPick?: () => void;
}

/** Nome e valor. Com `onPick`, a linha é um botão. */
export function PropertyList({ items, label }: { items: Property[]; label?: string }) {
  if (items.every((i) => !i.onPick)) {
    return (
      <dl className="am-props" aria-label={label}>
        {items.map((i) => (
          <div key={i.id} className="prop">
            <dt>{i.name}</dt>
            <dd>{i.value}</dd>
          </div>
        ))}
      </dl>
    );
  }
  return (
    <div className="am-props" role="group" aria-label={label}>
      {items.map((i) => (
        <button key={i.id} type="button" className="prop" onClick={i.onPick}>
          <span className="k">{i.name}</span>
          <span className="v">{i.value}</span>
        </button>
      ))}
    </div>
  );
}
