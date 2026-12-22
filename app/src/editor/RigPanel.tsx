// Painel direito das etapas Esqueleto e Animar.
import type { ReactNode } from 'react';
import { withArticle } from '../lib/parts';
import { boundPart, type DrawLayer, type LayerId, type RigLayer } from '../lib/layers';
import { ROOT, jointDef, jointFacts, limbOf, turnOf, type BoneId, type JointId, type Pose, type RigKind, type View } from '../lib/rig';
import { Button, Toggle } from '../ui/controls';
import { GuideCard } from '../ui/animation';
import { PropertyList, SkeletonPicker, ViewPicker } from '../ui/rig';

const full = { width: '100%' };

/** "Dobra em 3 ossos", "Anda com a cabeça", "Parada". */
export function describeBind(n: DrawLayer, bones: BoneId[] | undefined): string {
  const part = boundPart(n);
  if (!part || !bones) return 'Parada';
  const k = bones.filter((b) => b !== ROOT).length;
  if (k > 1) return `Dobra em ${k} ossos`;
  return n.part === part ? 'Anda inteira' : `Anda com ${withArticle(part)}`;
}

export function SkeletonPanel({
  rig,
  kind,
  onKind,
  view,
  onView,
  onTurn,
  onBuild,
  onOk,
  joint,
  mirror,
  onMirror,
  layers,
  bones,
  onLayer,
  onDelete,
}: {
  rig: RigLayer | null;
  /** Tipo escolhido antes de montar. */
  kind: RigKind;
  onKind: (k: RigKind) => void;
  /** Vista escolhida antes de montar (null: o Animô descobre). */
  view: View | null;
  onView: (v: View) => void;
  /** Virar para o outro lado (de lado). */
  onTurn: () => void;
  /** Reconhecer (de novo) as juntas no desenho. */
  onBuild: () => void;
  onOk: () => void;
  joint: JointId | null;
  mirror: boolean;
  onMirror: (v: boolean) => void;
  /** Camadas com desenho. */
  layers: DrawLayer[];
  bones: Map<LayerId, BoneId[]>;
  /** Escolher com que parte a camada anda. */
  onLayer: (n: DrawLayer) => void;
  onDelete: () => void;
}) {
  const picker = (
    <section className="am-stack">
      <h2 className="t-title-sm">Tipo de esqueleto</h2>
      <SkeletonPicker value={rig?.kind ?? kind} onChange={onKind} />
    </section>
  );
  const seen = (
    <section className="am-stack">
      <h2 className="t-title-sm">Como ele foi desenhado</h2>
      <ViewPicker kind={rig?.kind ?? kind} value={rig?.view ?? view} onChange={onView} />
      {rig?.view === 'lado' && <Button variant="secondary" icon="flip" onClick={onTurn}>Virar para a {rig.face > 0 ? 'esquerda' : 'direita'}</Button>}
      <p className="t-body-sm app-muted">
        {rig?.view === 'lado' && `Ele olha para a ${rig.face > 0 ? 'direita' : 'esquerda'}. `}
        {rig ? 'Os movimentos prontos seguem esta vista. Se não é ela, toque na certa.' : view ? 'As juntas e os movimentos prontos seguem esta vista.' : 'Se não souber, deixe assim: o Animô descobre. Só as costas ele não adivinha.'}
      </p>
    </section>
  );
  if (!rig) {
    return (
      <>
        <GuideCard
          step={1}
          of={2}
          title="Dê ossos ao personagem"
          text="Escolha o tipo e o Animô acha as juntas no desenho. Partes separadas ajudam a acertar, mas um desenho numa camada só também funciona."
          action={<Button variant="primary" icon="bone" onClick={onBuild} style={full}>Montar o esqueleto</Button>}
        />
        {picker}
        {seen}
      </>
    );
  }
  const facts = joint ? jointFacts(rig.kind, rig.rest, joint) : null;
  const k = rig.doubts.length;
  return (
    <>
      <GuideCard
        step={2}
        of={2}
        title="Confira o esqueleto"
        text={
          k
            ? `Arraste cada junta para o meio da dobra. ${k === 1 ? 'A marcada' : `As ${k} marcadas`} com “Confira” ${k === 1 ? 'é a' : 'são as'} de que o Animô não teve certeza.`
            : 'Toque numa pose embaixo para ver se o desenho dobra bem. Se algo quebrar, volte para “Em pé” e ajuste a junta.'
        }
        action={<Button variant="primary" icon="check" onClick={onOk} style={full}>Está certo, continuar</Button>}
        secondary={<Button variant="ghost" icon="rotate" onClick={onBuild} style={full}>Reconhecer de novo</Button>}
      />
      {joint && facts && (
        <section className="am-stack" aria-label="Junta selecionada">
          <h2 className="t-title-sm">{jointDef(rig.kind, joint)?.name}</h2>
          <PropertyList
            items={[
              ...(facts.bend === null ? [] : [{ id: 'dobra', name: 'Dobra no desenho', value: `${facts.bend}°` }]),
              ...(facts.next ? [{ id: 'osso', name: `Osso até ${facts.next.name}`, value: `${facts.next.length} px` }] : []),
            ]}
          />
          {jointDef(rig.kind, joint)?.mirror && <Toggle checked={mirror} onChange={onMirror}>Espelhar no outro lado</Toggle>}
        </section>
      )}
      {picker}
      {seen}
      <section className="am-stack">
        <h2 className="t-title-sm">O que o esqueleto mexe</h2>
        <PropertyList items={layers.map((n) => ({ id: n.id, name: n.name, value: describeBind(n, bones.get(n.id)), onPick: () => onLayer(n) }))} />
      </section>
      <Button variant="ghost" icon="trash" onClick={onDelete}>Apagar o esqueleto</Button>
    </>
  );
}

export function PosePanel({
  rig,
  guide,
  pose,
  joint,
  hasKey,
  pin,
  onPin,
  onFlip,
  onReset,
  onNew,
  onPlay,
}: {
  rig: RigLayer;
  /** Passo do guia (0 a 4). */
  guide: number;
  /** A pose do quadro. */
  pose: Pose;
  joint: JointId | null;
  hasKey: boolean;
  pin: boolean;
  onPin: (v: boolean) => void;
  onFlip: () => void;
  onReset: () => void;
  onNew: () => void;
  onPlay: () => void;
}) {
  const n = rig.poses.length;
  const steps: { title: string; text: string; action?: ReactNode }[] = [
    { title: 'Ponha o personagem numa pose', text: 'Arraste a mão pelo pulso: o cotovelo acompanha. Assim que você solta, a pose fica gravada neste quadro.' },
    {
      title: 'Grave a segunda pose',
      text: '“Pose nova” vai 6 quadros à frente com uma cópia da pose. Levante a mão ali.',
      action: <Button variant="primary" icon="plus" onClick={onNew} style={full}>Pose nova</Button>,
    },
    {
      title: 'Complete o aceno',
      text: `Mais uma “Pose nova”, com a mão para o outro lado. Com 3 poses o aceno já vai e volta (agora: ${Math.min(n, 3)} de 3).`,
      action: <Button variant="primary" icon="plus" onClick={onNew} style={full}>Pose nova</Button>,
    },
    {
      title: 'Veja o meio pronto',
      text: 'O Animô desenha os quadros entre as poses. Se ficou rápido, aumente “Próxima pose em”.',
      action: <Button variant="primary" icon="play" onClick={onPlay} style={full}>Tocar</Button>,
    },
  ];
  const st = steps[guide];
  const turn = joint ? turnOf(rig.kind, pose, joint) : null;
  return (
    <>
      {st ? (
        <GuideCard step={guide + 1} of={steps.length} title={st.title} text={st.text} action={st.action} />
      ) : (
        <GuideCard step={steps.length} of={steps.length} title="Animação com poses" text="Arrastar num quadro do meio grava uma pose ali. As seguintes andam junto quando você muda o tempo. Para levar o vídeo, toque em Exportar." />
      )}
      <section className="am-stack" aria-label="Junta selecionada">
        <h2 className="t-title-sm">{joint ? jointDef(rig.kind, joint)?.name : 'Nenhuma junta escolhida'}</h2>
        {turn !== null && <PropertyList items={[{ id: 'giro', name: 'Giro a partir do desenho', value: `${turn}°` }]} />}
        {!joint && (
          <p className="t-body-sm app-muted">Toque numa junta, ou arraste o meio de um osso para girar só ele.</p>
        )}
        {joint && limbOf(rig.kind, joint) && <Button variant="secondary" icon="flip" onClick={onFlip}>Dobrar para o outro lado</Button>}
        <Toggle checked={pin} onChange={onPin}>Pés no chão</Toggle>
        <p className="t-body-sm app-muted">Ligado, arrastar o quadril dobra os joelhos. Desligado, o personagem vai inteiro.</p>
        <Button variant="ghost" icon="undo" onClick={onReset} disabled={!hasKey}>Voltar esta pose ao desenho</Button>
      </section>
    </>
  );
}

