// Painel "Gerar o meio" (Fase 8): conferir os pares de traços, escolher quantos
// quadros e o ritmo, ver antes e gerar.
import { useEffect, useRef } from 'react';
import type { Drawing, Ease, Tween } from '../lib/inbetween';
import { Button, Segmented, Slider } from '../ui/controls';
import { GuideCard, PairCard, PairKey } from '../ui/animation';

const full = { width: '100%' };
export const MAX_BETWEEN = 24;

export interface PairPick {
  /** Id do traço em cada desenho (falta um: sem par). */
  a?: string;
  b?: string;
}

/** Todos os traços, na ordem do desenho: os pares e depois os sem par. */
export function pairList(tw: Tween): PairPick[] {
  const z = new Map(tw.a.lines.map((l) => [l.id, l.z]));
  return [...[...tw.pairs].sort((p, q) => z.get(p.a)! - z.get(q.a)!), ...tw.loneA.map((a) => ({ a })), ...tw.loneB.map((b) => ({ b }))];
}

/** O par em que o traço escolhido está agora (trocar um par pode mudar os outros). */
export function resolvePick(list: PairPick[], pick: PairPick | null): PairPick | null {
  if (!pick) return null;
  const same = (x?: string, y?: string) => x !== undefined && y !== undefined && (x === y || x.split('/')[0] === y);
  return list.find((p) => (pick.a !== undefined ? same(p.a, pick.a) : same(p.b, pick.b))) ?? null;
}

const pts = (d: Drawing, id?: string) => (id === undefined ? undefined : d.lines.find((l) => l.id === id)?.pts);

export function TweenPanel({
  tween,
  from,
  to,
  room,
  pick,
  doubts,
  swapping,
  onOk,
  onSwap,
  onAlone,
  onCancelSwap,
  at,
  onAt,
  playing,
  onPreview,
  n,
  onN,
  ease,
  onEase,
  onGenerate,
  again,
  done,
  onPlay,
  onFix,
  onClose,
}: {
  tween: Tween;
  /** Quadros dos dois desenhos (a partir de 0). */
  from: number;
  to: number;
  /** Quadros livres entre eles. */
  room: number;
  pick: PairPick | null;
  /** Quantos pares ainda estão em dúvida; `now`: o escolhido é um deles. */
  doubts: { count: number; now: boolean };
  swapping: boolean;
  onOk: () => void;
  onSwap: () => void;
  onAlone: () => void;
  onCancelSwap: () => void;
  /** Quanto do caminho a folha mostra, 0 a 100. */
  at: number;
  onAt: (v: number) => void;
  playing: boolean;
  onPreview: () => void;
  n: number;
  onN: (n: number) => void;
  ease: Ease;
  onEase: (e: Ease) => void;
  onGenerate: () => void;
  /** Já tem quadros gerados ali: eles são trocados. */
  again: boolean;
  /** Acabou de gerar. */
  done: boolean;
  onPlay: () => void;
  onFix: () => void;
  onClose: () => void;
}) {
  // No celular o painel é baixo: tocar num traço traz o cartão dele para a vista.
  const card = useRef<HTMLElement>(null);
  const at0 = pick && (pick.a ?? pick.b);
  useEffect(() => {
    if (at0 || swapping) card.current?.scrollIntoView({ block: 'nearest' });
  }, [at0, swapping]);
  if (done) {
    return (
      <>
        <GuideCard
          step={3}
          of={3}
          title="Agora é seu"
          text={`${n === 1 ? 'O quadro gerado é' : `Os ${n} quadros gerados são`} traço de verdade. Vá até um deles e apague, risque ou pinte: ele vira um desenho seu.`}
          action={<Button variant="primary" icon="play" onClick={onPlay} style={full}>Tocar</Button>}
          secondary={<Button variant="ghost" icon="frames" onClick={onFix} style={full}>Ajustar e gerar de novo</Button>}
        />
        <Button variant="secondary" icon="check" onClick={onClose}>Pronto</Button>
      </>
    );
  }
  const list = pairList(tween);
  const now = resolvePick(list, pick);
  const i = now ? list.indexOf(now) : -1;
  const a = pts(tween.a, now?.a);
  const b = pts(tween.b, now?.b);
  const lone = tween.loneA.length + tween.loneB.length;
  const pairs = tween.pairs.length;
  const goes = n > room ? from + n + 1 : to;
  return (
    <>
      <GuideCard
        step={doubts.count ? 1 : 2}
        of={3}
        title={doubts.count ? 'Confira os pares' : 'Veja o meio'}
        text={
          doubts.count
            ? `O Animô achou qual traço vira qual. ${doubts.count === 1 ? 'Um par ficou em dúvida' : `${doubts.count} pares ficaram em dúvida`}: veja se o laranja vira mesmo o azul.`
            : 'Arraste “Ver o meio” para passar de um desenho ao outro. Se um traço for para o lugar errado, toque nele na folha.'
        }
      />
      <section ref={card} className="am-stack app-pair-section" aria-label="Pares de traços">
        <h2 className="t-title-sm">Qual traço vira qual</h2>
        <PairKey />
        {swapping && now ? (
          <>
            <p className="t-body">{now.a !== undefined && now.b === undefined ? 'Toque na folha no traço azul que é o par deste.' : now.a !== undefined ? 'Toque na folha no traço azul certo para este laranja.' : 'Toque na folha no traço laranja que é o par deste.'}</p>
            <Button variant="secondary" onClick={onCancelSwap}>Cancelar</Button>
          </>
        ) : now ? (
          <PairCard
            name={a && b ? `Traço ${i + 1} de ${list.length}` : 'Traço sem par'}
            note={a && b ? (doubts.now ? 'Outro traço também serve aqui.' : 'O laranja vira o azul.') : a ? 'Só existe no primeiro desenho: some na metade do caminho.' : 'Só existe no segundo desenho: aparece na metade do caminho.'}
            doubt={doubts.now}
            a={a}
            b={b}
            rest={tween.a.lines.filter((l) => l.id !== now.a).map((l) => l.pts)}
            onOk={onOk}
            onSwap={onSwap}
            onAlone={onAlone}
          />
        ) : (
          <p className="t-body-sm app-muted">
            {pairs === 1 ? '1 par' : `${pairs} pares`}
            {lone > 0 && `, ${lone === 1 ? '1 traço sem par' : `${lone} traços sem par`}`}. Toque num traço na folha para ver o par dele.
          </p>
        )}
      </section>
      <section className="am-stack" aria-label="O meio">
        <Slider label="Ver o meio" value={at} min={0} max={100} onChange={onAt} format={(v) => `${v}%`} ends={['Primeiro', 'Segundo']} />
        <Button variant="secondary" icon={playing ? 'pause' : 'play'} onClick={onPreview}>{playing ? 'Parar a prévia' : 'Prévia'}</Button>
      </section>
      <section className="am-stack" aria-label="Quadros e ritmo">
        <div className="am-field">
          <span className="label">Quadros no meio</span>
          <span className="am-chip">
            <span className="am-stepper">
              <button type="button" aria-label="Menos quadros no meio" disabled={n <= 1} onClick={() => onN(n - 1)}>−</button>
              <span className="am-num" aria-live="polite">{n}</span>
              <button type="button" aria-label="Mais quadros no meio" disabled={n >= MAX_BETWEEN} onClick={() => onN(n + 1)}>+</button>
            </span>
            {n === 1 ? 'quadro' : 'quadros'}
          </span>
        </div>
        <p className="t-body-sm app-muted">{goes === to ? `O segundo desenho continua no quadro ${to + 1}.` : goes > to ? `O segundo desenho vai do quadro ${to + 1} para o ${goes + 1}, e os seguintes andam junto.` : ''}</p>
        <div className="am-field">
          <span className="label">Ritmo</span>
          <Segmented
            label="Ritmo"
            value={ease}
            onChange={onEase}
            options={[
              { value: 'igual', label: 'Igual' },
              { value: 'suave', label: 'Suave' },
              { value: 'acelera', label: 'Acelera' },
              { value: 'freia', label: 'Freia' },
            ]}
          />
        </div>
      </section>
      <div className="app-panel-foot app-tween-foot">
        <Button variant="primary" large icon="frames" onClick={onGenerate} style={full}>{n === 1 ? 'Gerar 1 quadro' : `Gerar ${n} quadros`}</Button>
        <Button variant="ghost" onClick={onClose}>Cancelar</Button>
        {again && <p className="t-body-sm app-muted">Troca os quadros já gerados aqui. Os que você retocou contam como desenhos seus.</p>}
      </div>
    </>
  );
}
