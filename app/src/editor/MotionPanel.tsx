// Aba "Movimentos" da etapa Animar: escolher um movimento pronto, ver no
// personagem e gravar como poses.
import { useMemo } from 'react';
import type { RigLayer } from '../lib/layers';
import { canTravel, legSize, motionMeta, motionPose, motionsOf, type Motion } from '../lib/motion';
import { VIEW_TEMPLATE } from '../lib/rig';
import { Button, Segmented, Toggle } from '../ui/controls';
import { GuideCard, MotionCard } from '../ui/animation';
import { PropertyList, RigFigure, VIEW_NAMES } from '../ui/rig';

const full = { width: '100%' };
export const REPEATS = [1, 2, 4, 8];

export interface MotionOptions {
  times: number;
  travel: boolean;
  /** Onde começa. */
  from: 'aqui' | 'fim';
}

export const viewText = (rig: RigLayer) => VIEW_NAMES[rig.view] + (rig.view === 'lado' ? `, para a ${rig.face > 0 ? 'direita' : 'esquerda'}` : '');

export function MotionPanel({
  rig,
  motion,
  onPick,
  options,
  onOptions,
  frame,
  span,
  lost,
  onApply,
  onView,
  onPoses,
  onPlay,
}: {
  rig: RigLayer;
  /** O escolhido (com a prévia no palco). */
  motion: Motion | null;
  onPick: (m: Motion) => void;
  options: MotionOptions;
  onOptions: (o: Partial<MotionOptions>) => void;
  frame: number;
  /** Em que quadros ele entra. */
  span: { from: number; to: number } | null;
  /** Quantas poses da pessoa saem do caminho. */
  lost: number;
  onApply: () => void;
  onView: () => void;
  onPoses: () => void;
  onPlay: () => void;
}) {
  const { kind, view } = rig;
  const cards = useMemo(() => {
    const template = { kind, view, face: 1 as const, rest: VIEW_TEMPLATE[kind][view] };
    return motionsOf(kind).map((m) => ({ m, figure: <RigFigure kind={kind} view={view} pose={motionPose(template, m)} /> }));
  }, [kind, view]);
  const has = rig.poses.some((k) => k.move);
  const guide = motion
    ? { step: 2, title: `Veja “${motion.name}” nele`, text: 'A prévia usa o tamanho das pernas do seu personagem. Se gostou, aplique: vira pose na linha do tempo.' }
    : has
      ? { step: 3, title: 'Agora é seu', text: 'Cada pose do movimento dá para mexer. Vá até um quadro e arraste uma junta: o resto continua igual.' }
      : { step: 1, title: 'Escolha um movimento', text: 'Toque num cartão para ver a prévia no personagem. Nada muda até você aplicar.' };
  const goes = motion && canTravel(motion, rig.view);
  const last = rig.poses[rig.poses.length - 1];
  return (
    <>
      <GuideCard
        step={guide.step}
        of={3}
        title={guide.title}
        text={guide.text}
        action={guide.step === 3 ? <Button variant="primary" icon="play" onClick={onPlay} style={full}>Tocar</Button> : undefined}
        secondary={guide.step === 3 ? <Button variant="ghost" icon="bone" onClick={onPoses} style={full}>Ajustar as poses</Button> : undefined}
      />
      <section className="am-stack">
        <h2 className="t-title-sm">Movimentos prontos</h2>
        <div className="am-motions is-fluid">
          {cards.map(({ m, figure }) => (
            <MotionCard key={m.id} name={m.name} meta={motionMeta(m)} selected={m.id === motion?.id} onSelect={() => onPick(m)} figure={figure} />
          ))}
        </div>
        <PropertyList items={[{ id: 'vista', name: 'Personagem', value: viewText(rig), onPick: onView }]} />
      </section>
      {motion && (
        <section className="am-stack" aria-label={`Ajustes de ${motion.name}`}>
          {motion.loop && (
            <div className="am-field">
              <span className="label">Repetir</span>
              <Segmented label="Repetir" value={options.times} onChange={(times) => onOptions({ times })} options={REPEATS.map((n) => ({ value: n, label: `${n}×` }))} />
            </div>
          )}
          {goes && <Toggle checked={options.travel} onChange={(travel) => onOptions({ travel })}>Sair do lugar</Toggle>}
          {goes && <p className="t-body-sm app-muted">{options.travel ? `Avança ${Math.round(motion.travel! * legSize(rig.rest) * options.times)} px na folha, com o pé preso no chão.` : 'Anda sem sair do lugar, bom para mexer só o fundo.'}</p>}
          {motion.travel && rig.view !== 'lado' && <p className="t-body-sm app-muted">{VIEW_NAMES[rig.view]}, ele se mexe no lugar. Para atravessar a folha, use um desenho de lado.</p>}
          {last && last.at + 1 !== frame && (
            <div className="am-field">
              <span className="label">Começar</span>
              <Segmented label="Começar" value={options.from} onChange={(from) => onOptions({ from })} options={[{ value: 'aqui', label: `No quadro ${frame + 1}` }, { value: 'fim', label: 'Depois do fim' }]} />
            </div>
          )}
        </section>
      )}
      {motion && span && (
        <div className="app-panel-foot">
          <Button variant="primary" large icon="check" onClick={onApply} style={full}>{`Aplicar “${motion.name}”`}</Button>
          <p className="t-body-sm app-muted">
            Quadros {span.from + 1} a {span.to + 1}.{lost > 0 && ` ${lost === 1 ? 'A pose que está aí sai' : `As ${lost} poses que estão aí saem`} (dá para desfazer).`}
          </p>
        </div>
      )}
    </>
  );
}
