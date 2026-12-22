// Painel direito da etapa Rosto: o guia "Fazer o personagem falar", as bocas,
// as expressões, a voz e o ajuste de um trecho da linha do tempo.
import { useEffect, useRef, useState, type ReactNode } from 'react';
import type { FaceLayer, LookKey } from '../lib/face';
import type { DrawLayer, LayerId, Node } from '../lib/layers';
import type { MouthId } from '../lib/lipsync';
import { PARTS, type Box, type PartId } from '../lib/parts';
import { GuideCard } from '../ui/animation';
import { Button, TextField, Toggle } from '../ui/controls';
import { AudioRecorder, MOUTHS, MoodChart, MouthChart, lookName, type Mood, type RecorderState } from '../ui/face';
import { PropertyList } from '../ui/rig';

const full = { width: '100%' };

/** O desenho escolhido na etapa: uma boca (X é a da camada) ou uma expressão numa parte. */
export interface FaceDraw {
  key: LookKey | 'X' | 'neutro';
  part: PartId;
}

export interface Pick {
  lane: 'boca' | 'expressao';
  /** Em quadros. */
  at: number;
  len: number;
}

/** Miniatura de uma boca, enquadrada nela. */
export function LookThumb({ id, color, box, rev, paint }: { id: LayerId; color?: LayerId; box: Box; rev: string; paint: (n: Node, c: HTMLCanvasElement, f: number, b: Box) => void }) {
  const cv = useRef<HTMLCanvasElement>(null);
  const { x, y, w, h } = box;
  useEffect(() => {
    const n: DrawLayer = { type: 'layer', id: -1, name: '', visible: true, locked: false, opacity: 1, clip: false, cels: [{ at: 0, len: 1, id, color }], ...(color === undefined ? {} : { color: { id: color, visible: true } }) };
    if (cv.current) paint(n, cv.current, 0, { x, y, w, h });
  }, [id, color, x, y, w, h, rev, paint]);
  return <canvas ref={cv} width={96} height={72} />;
}

function Stepper({ label, value, onChange, min = 1, max }: { label: string; value: number; onChange: (v: number) => void; min?: number; max?: number }) {
  return (
    <span className="am-chip app-chip-wide">
      {label}
      <span className="am-stepper">
        <button type="button" aria-label={`${label}: um quadro antes`} disabled={value <= min} onClick={() => onChange(value - 1)}>−</button>
        <span className="am-num" aria-live="polite">{value}</span>
        <button type="button" aria-label={`${label}: um quadro depois`} disabled={max !== undefined && value >= max} onClick={() => onChange(value + 1)}>+</button>
      </span>
    </span>
  );
}

export interface PartState {
  part: PartId;
  /** Não tem camada; falta desenhar; pronto. */
  state: 'sem' | 'falta' | 'pronto';
}

export function FacePanel({
  guide,
  onGuide,
  mouthReady,
  hasMouthLayer,
  draw,
  drawDone,
  mouths,
  moods,
  parts,
  thumb,
  onMouth,
  onMood,
  onPart,
  onCreateMouth,
  onChooseMouth,
  onLasso,
  onSuggest,
  onAll,
  onErase,
  face,
  pick,
  pickKey,
  onPickKey,
  onPickEdge,
  onPickClose,
  voice,
  problem,
  onRecord,
  onStop,
  onImport,
  onListen,
  onDelete,
  onSync,
  onStart,
  onBlink,
  onNod,
  hasRig,
  hasBlink,
  onPlay,
  onExport,
}: {
  /** Até onde a pessoa já foi no guia (0 a 6). */
  guide: number;
  onGuide: (n: number) => void;
  /** A boca tem camada própria e desenho. */
  mouthReady: boolean;
  hasMouthLayer: boolean;
  draw: FaceDraw | null;
  /** O desenho escolhido já existe. */
  drawDone: boolean;
  mouths: MouthId[];
  moods: Mood[];
  /** As partes que a expressão escolhida muda. */
  parts: PartState[];
  thumb: (id: MouthId) => ReactNode;
  onMouth: (id: MouthId) => void;
  onMood: (id: Mood) => void;
  onPart: (p: PartId) => void;
  onCreateMouth: () => void;
  onChooseMouth: () => void;
  onLasso: () => void;
  onSuggest: () => void;
  onAll: () => void;
  onErase: () => void;
  face: FaceLayer | null;
  pick: Pick | null;
  pickKey: LookKey | null;
  onPickKey: (k: LookKey | null) => void;
  onPickEdge: (side: 'start' | 'end', f: number) => void;
  onPickClose: () => void;
  voice: RecorderState;
  problem: string | null;
  onRecord: () => void;
  onStop: () => void;
  onImport: () => void;
  onListen: () => void;
  onDelete: () => void;
  onSync: (text: string) => void;
  /** Quadro (a partir de 1) em que a voz começa. */
  onStart: { value: number; set: (v: number) => void };
  onBlink: (v: boolean) => void;
  onNod: (v: boolean) => void;
  hasRig: boolean;
  /** Algum olho já tem o desenho de piscar. */
  hasBlink: boolean;
  onPlay: () => void;
  onExport: () => void;
}) {
  const saved = face?.voice?.text ?? '';
  const [text, setText] = useState(saved);
  const voiceKey = face?.voice?.key;
  useEffect(() => setText(saved), [saved, voiceKey]);

  if (pick) {
    const mouth = pick.lane === 'boca';
    const end = pick.at + pick.len;
    return (
      <section className="am-stack" aria-label="Trecho escolhido">
        <h2 className="t-title-sm">{mouth ? 'Boca' : 'Expressão'} · {pick.len === 1 ? `quadro ${pick.at + 1}` : `quadros ${pick.at + 1} a ${end}`}</h2>
        {mouth ? (
          <MouthChart picking done={mouths} current={pickKey ?? 'X'} thumb={thumb} onPick={(k) => onPickKey(k === 'X' ? null : k)} />
        ) : (
          <MoodChart picking done={moods} current={pickKey ?? 'neutro'} onPick={(k) => onPickKey(k === 'neutro' ? null : k)} />
        )}
        <Stepper label="Começa no quadro" value={pick.at + 1} max={end} onChange={(v) => onPickEdge('start', v - 1)} />
        <Stepper label="Termina no quadro" value={end} min={pick.at + 1} onChange={(v) => onPickEdge('end', v)} />
        <p className="t-body-sm app-muted">Dá para arrastar as pontas do trecho na linha do tempo também.</p>
        <Button variant="secondary" icon="check" onClick={onPickClose}>Pronto</Button>
      </section>
    );
  }

  const missing = MOUTHS.length - mouths.length;
  const hasVoice = !!face?.voice;
  const at = !mouthReady ? 0 : missing > 0 && guide < 2 ? 1 : guide < 3 ? 2 : !hasVoice ? 3 : guide < 5 ? 4 : 5;
  const steps: { title: string; text: string; action?: ReactNode; secondary?: ReactNode }[] = [
    hasMouthLayer
      ? {
          title: 'Desenhe a boca em repouso',
          text: 'É a boca de quando ele não está falando. Desenhe por cima do tracejado, do seu jeito.',
          action: draw?.key === 'X' ? (
            <Button variant="primary" icon="check" onClick={onSuggest} style={full}>Usar a sugestão</Button>
          ) : (
            <Button variant="primary" icon="pencil" onClick={() => onMouth('X')} style={full}>Desenhar a boca</Button>
          ),
        }
      : {
          title: 'A boca numa camada só dela',
          text: 'Para trocar de boca quando ele fala, ela não pode estar grudada no rosto. Desenhe uma nova ou separe a que já existe.',
          action: <Button variant="primary" icon="plus" onClick={onCreateMouth} style={full}>Desenhar a boca</Button>,
          secondary: (
            <>
              <Button variant="ghost" icon="lasso" onClick={onLasso} style={full}>Separar com o Laço</Button>
              <Button variant="ghost" icon="check" onClick={onChooseMouth} style={full}>Ela já tem uma camada</Button>
            </>
          ),
        },
    {
      title: 'Desenhe as bocas da fala',
      text: `São 8 formatos, um para cada som (${missing === 1 ? 'falta 1' : `faltam ${missing}`}). Toque num e desenhe por cima do tracejado, ou deixe o Animô completar.`,
      action: <Button variant="primary" icon="face" onClick={onAll} style={full}>Completar as que faltam</Button>,
      secondary: <Button variant="ghost" onClick={() => onGuide(2)} style={full}>Seguir assim mesmo</Button>,
    },
    {
      title: 'Dê expressões ao rosto',
      text: 'Escolha Feliz ou Bravo e desenhe os olhos e as sobrancelhas de novo. Com Piscar desenhado, ele pisca sozinho.',
      action: <Button variant="primary" icon="next" onClick={() => onGuide(3)} style={full}>Continuar para a voz</Button>,
    },
    {
      title: 'Grave a voz',
      text: 'Toque em “Gravar a voz” e fale perto do tablet, ou importe um áudio do WhatsApp. O silêncio do começo e do fim sai sozinho.',
    },
    {
      title: 'Veja ele falar',
      text: 'As bocas já estão na linha do tempo, uma para cada som. Se alguma saiu trocada, escreva o que foi dito em “O que ele fala”: o ajuste melhora muito.',
      action: <Button variant="primary" icon="play" onClick={onPlay} style={full}>Tocar</Button>,
    },
    {
      title: 'Acerte os detalhes',
      text: 'Toque num bloco da trilha Boca para trocar o som ou arrastar as pontas. Em Expressão, toque onde ele deve sorrir. Depois exporte com a voz.',
      action: <Button variant="primary" icon="film" onClick={onExport} style={full}>Exportar</Button>,
    },
  ];
  const st = steps[at];

  const drawing = draw && (
    <div className="am-stack" aria-label="Desenho escolhido">
      <p className="t-body-sm app-muted">
        {drawDone ? `${lookName(draw.key)}${draw.part === 'boca' ? '' : `, ${PARTS[draw.part].name.toLowerCase()}`}: pronto. Pode retocar na folha.` : `Desenhe na folha, por cima do tracejado.`}
      </p>
      <div className="app-layer-add">
        {!drawDone && <Button variant="secondary" icon="check" onClick={onSuggest}>Usar a sugestão</Button>}
        {drawDone && draw.key !== 'X' && draw.key !== 'neutro' && <Button variant="secondary" icon="undo" onClick={onErase}>Desenhar de novo</Button>}
      </div>
    </div>
  );
  const isMouth = draw?.part === 'boca' && MOUTHS.some((m) => m.id === draw.key);

  const mouthBox = hasMouthLayer && (
    <section className="am-stack" key="bocas">
      <h2 className="t-title-sm">Bocas</h2>
      <MouthChart done={mouths} current={isMouth ? draw!.key : undefined} thumb={thumb} onPick={onMouth} />
      {isMouth && drawing}
      {mouthReady && missing > 0 && at !== 1 && <Button variant="ghost" icon="face" onClick={onAll}>Completar as que faltam</Button>}
    </section>
  );
  const moodBox = (
    <section className="am-stack" key="expressoes">
      <h2 className="t-title-sm">Expressões</h2>
      <MoodChart done={moods} current={draw && !isMouth ? draw.key : undefined} onPick={onMood} />
      {draw && !isMouth && (
        <>
          <PropertyList
            label="Partes que mudam"
            items={parts.map((p) => ({
              id: p.part,
              name: PARTS[p.part].name,
              value: p.state === 'sem' ? 'Criar camada' : draw.part === p.part ? 'Desenhando' : p.state === 'pronto' ? 'Pronto' : 'Falta desenhar',
              onPick: () => onPart(p.part),
            }))}
          />
          {parts.some((p) => p.part === draw.part && p.state !== 'sem') && drawing}
        </>
      )}
    </section>
  );
  const voiceBox = (
    <section className="am-stack" key="voz">
      <h2 className="t-title-sm">Voz</h2>
      <AudioRecorder state={voice} problem={problem} onRecord={onRecord} onStop={onStop} onImport={onImport} onListen={onListen} onDelete={onDelete} />
      {hasVoice && voice.kind === 'ready' && (
        <>
          <TextField label="O que ele fala" hint="Opcional. Com o texto, as bocas acertam mais." value={text} maxLength={2000} placeholder="Oi, tudo bem?" onChange={(e) => setText(e.target.value)} onKeyDown={(e) => e.key === 'Enter' && onSync(text)} />
          <Button variant="secondary" icon="face" onClick={() => onSync(text)}>Ajustar as bocas de novo</Button>
          <Stepper label="Começa no quadro" value={onStart.value} onChange={onStart.set} />
        </>
      )}
      <Toggle checked={!!face?.blink && hasBlink} disabled={!hasBlink} onChange={onBlink}>Piscar sozinho</Toggle>
      {!hasBlink && <p className="t-body-sm app-muted">Desenhe a expressão Piscar para ligar.</p>}
      <Toggle checked={!!face?.nod && hasRig && hasVoice} disabled={!hasRig || !hasVoice} onChange={onNod}>Balançar a cabeça com a voz</Toggle>
      {!hasRig && <p className="t-body-sm app-muted">Precisa do esqueleto (etapa Esqueleto).</p>}
    </section>
  );
  return (
    <>
      <GuideCard step={at + 1} of={steps.length} title={st.title} text={st.text} action={st.action} secondary={st.secondary} />
      {at >= 3 ? [voiceBox, mouthBox, moodBox] : [mouthBox, moodBox, voiceBox]}
    </>
  );
}
