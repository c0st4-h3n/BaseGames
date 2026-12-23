// Catálogo do design system dentro do app: cada componente React, no tema
// claro e no escuro. É o que comparamos com o design system a cada entrega.
import { useState } from 'react';
import { Button, ModeTabs, ProgressBar, Segmented, Slider, TextField, Toggle, ToolRail, type Step, type Tool } from '../ui/controls';
import { BrushSettings, FocusBar, type BrushValues } from '../ui/drawing';
import { BUCKET_DEFAULTS, PALETTE, type BucketSettings } from '../lib/brushes';
import { PartPicker, SelectionBar } from '../ui/parts';
import type { PartId } from '../lib/parts';
import { BucketOptions, DropLine, LayerGroup, LayerList, LayerOptions, LayerRow } from '../ui/layers';
import { colors } from '../design/tokens';
import { ProjectCard } from '../ui/navigation';
import { Ask, BigRecorder, CastFigure, CharacterCards, NamedTool, StartCard, StepBar } from '../ui/guided';
import { Icon } from '../ui/icons';
import { CHARACTERS } from '../lib/characters';
import { GUIDE_STEPS } from '../lib/projects';
import { DoubtChip, DoubtMarker, ExportDialog, FrameControls, GuideCard, MotionCard, OnionSkin, PairCard, PairKey, Skeleton, Suggestion, Timeline, TimelineLegend, type CellState, type ExportFormat } from '../ui/animation';
import { AudioRecorder, MoodChart, MouthChart } from '../ui/face';
import { PoseCards, PropertyList, RigFigure, SkeletonPicker, ViewPicker } from '../ui/rig';
import { motionMeta, motionPose, motionsOf } from '../lib/motion';
import { VIEW_TEMPLATE, type RigKind, type View } from '../lib/rig';

const WAVE = Array.from({ length: 28 }, (_, i) => (i > 3 && i < 21 ? 0.35 + 0.6 * Math.abs(Math.sin(i * 0.9)) : 0));

const tools: Tool[] = [
  { id: 'lapis', icon: 'pencil', label: 'Lápis' },
  { id: 'pincel', icon: 'brush', label: 'Pincel' },
  { id: 'borracha', icon: 'eraser', label: 'Borracha' },
  { id: 'esqueleto', icon: 'bone', label: 'Esqueleto' },
  { id: 'rosto', icon: 'face', label: 'Rosto' },
];
const joints = [
  { id: 'cab', x: 120, y: 34, label: 'Cabeça' },
  { id: 'pes', x: 120, y: 58, label: 'Pescoço' },
  { id: 'qua', x: 120, y: 112, label: 'Quadril' },
  { id: 'omb', x: 98, y: 64, label: 'Ombro' },
  { id: 'cot', x: 80, y: 90, label: 'Cotovelo' },
  { id: 'pul', x: 66, y: 66, label: 'Pulso' },
  { id: 'joe', x: 108, y: 140, label: 'Joelho' },
  { id: 'jod', x: 134, y: 140, label: 'Joelho' },
];
const bones: [string, string][] = [['cab', 'pes'], ['pes', 'qua'], ['pes', 'omb'], ['omb', 'cot'], ['cot', 'pul'], ['qua', 'joe'], ['qua', 'jod']];

function Item({ name, children }: { name: string; children: React.ReactNode }) {
  return (
    <div className="item">
      <h3 className="t-label-sm">{name}</h3>
      <div className="scroll">{children}</div>
    </div>
  );
}

const noop = () => undefined;

function Sheet({ theme }: { theme: 'light' | 'dark' }) {
  const [step, setStep] = useState<Step>('Esqueleto');
  const [tool, setTool] = useState('esqueleto');
  const [fps, setFps] = useState<12 | 24>(12);
  const [gap, setGap] = useState(6);
  const [rigKind, setRigKind] = useState<RigKind>('bipede');
  const [rigSeen, setRigSeen] = useState<View>('frente');
  const [poseId, setPoseId] = useState('em-pe');
  const [ref, setRef] = useState(true);
  const [onion, setOnion] = useState([1, 1]);
  const [motion, setMotion] = useState('acenar');
  const [size, setSize] = useState(6);
  const [smooth, setSmooth] = useState(35);
  const [brush, setBrush] = useState<BrushValues>({ size: 6, opacity: 1, smoothing: 35, pressureSize: true, taper: true });
  const [kind, setKind] = useState<'caneta' | 'pincel'>('caneta');
  const [color, setColor] = useState<string>(PALETTE[0].hex);
  const [groupOpen, setGroupOpen] = useState(true);
  const [layerOpacity, setLayerOpacity] = useState(1);
  const [bucket, setBucket] = useState<BucketSettings>(BUCKET_DEFAULTS);
  const [cur, setCur] = useState(5);
  const [hold, setHold] = useState(2);
  const [playing, setPlaying] = useState(false);
  const [who, setWho] = useState('nina');
  const [exportOpen, setExportOpen] = useState(false);
  const [exportFormat, setExportFormat] = useState<ExportFormat>('mp4');
  const [exportSize, setExportSize] = useState(1);
  return (
    <section data-theme={theme} aria-label={theme === 'light' ? 'Tema claro' : 'Tema escuro'}>
      <h2 className="t-title">{theme === 'light' ? 'Claro' : 'Escuro'}</h2>
      <Item name="Button">
        <div className="am-row">
          <Button variant="primary">Gerar intermediários</Button>
          <Button>Exportar</Button>
          <Button variant="ghost">Ver exemplo</Button>
          <Button icon="plus" iconOnly label="Nova camada" />
          <Button variant="danger" icon="trash">Apagar cena</Button>
          <Button variant="primary" disabled>Aplicar movimento</Button>
        </div>
      </Item>
      <Item name="ToolButton">
        <ToolRail tools={tools} active={tool} onSelect={setTool} divideAfter={2} row />
      </Item>
      <Item name="ModeTabs">
        <ModeTabs value={step} onChange={setStep} />
      </Item>
      <Item name="Segmented">
        <Segmented label="Quadros por segundo" value={fps} onChange={setFps} options={[{ value: 12, label: '12 fps' }, { value: 24, label: '24 fps' }]} />
      </Item>
      <Item name="Toggle">
        <Toggle checked={ref} onChange={setRef}>Personagem original · 40%</Toggle>
      </Item>
      <Item name="Slider">
        <div className="am-stack" style={{ maxWidth: 320 }}>
          <Slider label="Tamanho" value={size} min={1} max={60} onChange={setSize} format={(v) => `${v} px`} />
          <Slider label="Suavização" value={smooth} min={0} max={100} onChange={setSmooth} ends={['Solto', 'Firme']} />
        </div>
      </Item>
      <Item name="TextField">
        <div style={{ maxWidth: 320 }}><TextField label="Nome do projeto" defaultValue="Meu primeiro boneco" hint="Dá para trocar depois." /></div>
      </Item>
      <Item name="GuidedScreen e StepBar">
        <div style={{ height: 420, minWidth: 340 }}>
          <div className="am-guided">
            <header className="am-bar">
              <Button variant="plain" icon="back" iconOnly label="Voltar" />
              <StepBar steps={GUIDE_STEPS} now={2} reach={2} onGo={noop} />
              <Button variant="plain" icon="more" iconOnly label="Mais opções" />
            </header>
            <Ask title="Como ele se mexe?" text="Toque em um movimento para ver." />
            <div className="am-board"><Toggle floating checked onChange={noop}>Molde</Toggle></div>
            <footer className="am-foot"><div className="left" /><Button variant="primary" large>Continuar</Button></footer>
          </div>
        </div>
      </Item>
      <Item name="StartCard">
        <div className="am-starts" style={{ gridTemplateColumns: '220px' }}>
          <StartCard picture={<svg viewBox="-150 -205 300 330" aria-hidden="true"><CastFigure who={CHARACTERS[0]} talking="A" /></svg>} title="Usar um pronto" text="Não precisa saber desenhar" onClick={noop} />
        </div>
      </Item>
      <Item name="CharacterCard">
        <div style={{ position: 'relative', height: 220, minWidth: 420, background: 'var(--sheet)' }}><CharacterCards list={CHARACTERS} value={who} onPick={setWho} /></div>
      </Item>
      <Item name="ToolButton com nome">
        <div className="am-tools">
          <NamedTool icon="pencil" name="Lápis" active onClick={noop} />
          <NamedTool icon="eraser" name="Apagar" onClick={noop} />
          <NamedTool icon="bucket" name="Pintar" onClick={noop} />
          <NamedTool color={color} name="Cor" onClick={noop} />
          <NamedTool icon="undo" name="Desfazer" disabled onClick={noop} />
        </div>
      </Item>
      <Item name="Menu">
        <div className="am-menu">
          <button type="button"><Icon.sliders size={20} /><span>Modo avançado<small>Camadas, quadro a quadro e linha do tempo</small></span></button>
          <hr />
          <button type="button" className="is-danger"><Icon.trash size={20} /><span>Apagar</span></button>
        </div>
      </Item>
      <Item name="AudioRecorder grande"><BigRecorder state={{ kind: 'empty' }} onRecord={noop} onStop={noop} onImport={noop} /></Item>
      <Item name="ProjectCard"><ProjectCard name="Nina" meta="Passo 3 de 5 · hoje" onOpen={noop} onMore={noop} /></Item>
      <Item name="Dialog">
        <div className="am-scrim is-inline">
          <div className="am-dialog" role="group" aria-label="Exemplo de diálogo">
            <h2>Apagar “Meu primeiro boneco”?</h2>
            <p>O projeto e todos os quadros somem deste tablet. Não dá para desfazer.</p>
            <div className="actions"><Button>Cancelar</Button><Button variant="danger" icon="trash">Apagar projeto</Button></div>
          </div>
        </div>
      </Item>
      <Item name="BrushSettings">
        <BrushSettings
          title="Pincel"
          values={brush}
          onChange={setBrush}
          sizeRange={[1, 60]}
          kind={kind}
          onKind={setKind}
          preview={<svg width="240" height="40" viewBox="0 0 240 40" aria-hidden="true"><path d="M10 28C60 4 110 36 150 18S220 10 230 14" fill="none" stroke={colors.light.ink} strokeWidth={Math.min(brush.size, 30)} strokeLinecap="round" opacity={brush.opacity} /></svg>}
          colors={PALETTE.slice(0, 6).map((c) => ({ hex: c.hex, name: c.name }))}
          color={color}
          onColor={setColor}
          onClose={() => undefined}
        />
      </Item>
      <Item name="FocusBar">
        <FocusBar
          inline
          tools={tools.slice(0, 3).map((t) => ({ id: t.id, icon: t.icon, label: t.label }))}
          active={tool === 'esqueleto' ? 'lapis' : tool}
          onTool={setTool}
          color={color}
          colorName="Preto"
          onColor={() => undefined}
          onUndo={() => undefined}
          onRedo={() => undefined}
          canUndo
          canRedo={false}
          onExit={() => undefined}
          frames={{ label: `${cur + 1}/14`, onPrev: () => setCur((c) => Math.max(0, c - 1)), onNext: () => setCur((c) => Math.min(13, c + 1)) }}
        />
      </Item>
      <Item name="LayerRow">
        <LayerList>
          <LayerRow name="Personagem original" sub="Referência · 40%" locked onGrip={noop} onMore={noop} />
          <LayerRow name="Sombra" sub="Recorte · 60%" clip onGrip={noop} onMore={noop} />
          <LayerRow name="Cabeça" sub="Desenhando agora · 14 traços" selected onGrip={noop} onMore={noop} />
          <LayerRow name="Cor" label="Cor de Cabeça" sub="O balde pinta aqui" isSub />
          <LayerRow name="Fundo" sub="Oculta · travada" visible={false} locked onGrip={noop} onMore={noop} />
          <LayerRow name="Braço esquerdo" sub="Gira no ombro · confira" onGrip={noop} onMore={noop} />
          <DropLine />
        </LayerList>
      </Item>
      <Item name="LayerGroup">
        <LayerList>
          <LayerGroup name="Personagem" sub="3 camadas" open={groupOpen} onOpen={setGroupOpen} onGrip={noop} onMore={noop}>
            <LayerRow name="Cabeça" sub="Desenhando agora" selected onGrip={noop} onMore={noop} />
            <LayerRow name="Tronco" sub="8 traços" onGrip={noop} onMore={noop} />
            <LayerGroup name="Braço esquerdo" sub="Fechada · 3 camadas" open={false} onOpen={noop} onGrip={noop} onMore={noop} />
          </LayerGroup>
          <LayerRow name="Fundo" sub="Vazia" onGrip={noop} onMore={noop} />
        </LayerList>
      </Item>
      <Item name="LayerOptions">
        <LayerOptions
          kind="layer"
          name="Cabeça"
          opacity={layerOpacity}
          hasColor
          clip={false}
          locked={false}
          canUp
          canDown
          onName={noop}
          onOpacity={setLayerOpacity}
          onColor={noop}
          onClip={noop}
          onLock={noop}
          onDuplicate={noop}
          onUp={noop}
          onDown={noop}
          onDelete={noop}
          onClose={noop}
        />
      </Item>
      <Item name="BucketOptions">
        <BucketOptions values={bucket} onChange={setBucket} leak onClose={noop} />
      </Item>
      <Item name="Timeline">
        <div className="am-stack">
          <Timeline
            count={14}
            current={cur}
            onFrame={setCur}
            tracks={[
              { id: 'b', label: 'Bolinha', selected: true, cells: 'khkkhhkkekkkhk'.split('').map(cellOf) },
              { id: 's', label: 'Sombra', cells: 'khhhhhkhhhhhhe'.split('').map(cellOf) },
              { id: 'c', label: 'Corpo', cells: 'kggggkgggggk  '.split('').map(cellOf) },
            ]}
            lanes={[
              { id: 'boca', label: 'Boca', selected: { at: 5, len: 3, grips: true }, onEdge: noop, blocks: [{ at: 0, len: 2, text: 'X', kind: 'rest' }, { at: 2, len: 3, text: 'O' }, { at: 5, len: 3, text: 'A' }, { at: 8, len: 2, text: 'F', doubt: true }, { at: 10, len: 4, text: 'repouso', kind: 'rest' }] },
              { id: 'exp', label: 'Expressão', blocks: [{ at: 0, len: 2, text: 'Neutro', kind: 'gap' }, { at: 2, len: 7, text: 'Feliz', kind: 'mood' }] },
            ]}
            wave={{ per: 2, values: WAVE }}
          />
          <TimelineLegend />
        </div>
      </Item>
      <Item name="FrameControls">
        <FrameControls
          frame={cur}
          total={14}
          time={`${String(Math.round((cur / 12) * 10) / 10).replace('.', ',')} s`}
          playing={playing}
          onPrev={() => setCur((c) => Math.max(0, c - 1))}
          onPlay={() => setPlaying((p) => !p)}
          onNext={() => setCur((c) => Math.min(13, c + 1))}
          onNew={noop}
          onDuplicate={noop}
          onDelete={noop}
          onBetween={noop}
          hold={hold}
          onHold={setHold}
          fps={fps}
          onFps={setFps}
        />
      </Item>
      <Item name="ProgressBar">
        <ProgressBar label="Montando o vídeo" done={5} total={14} />
      </Item>
      <Item name="ExportDialog">
        <Button variant="secondary" icon="film" onClick={() => setExportOpen(true)}>Abrir o diálogo de exportar</Button>
        {exportOpen && (
          <ExportDialog
            format={exportFormat}
            onFormat={setExportFormat}
            sizes={[{ value: 1, label: '1920×1080' }, { value: 0.5, label: '960×540' }]}
            size={exportSize}
            onSize={setExportSize}
            phase={{ kind: 'idle' }}
            onExport={() => setExportOpen(false)}
            onCancel={() => setExportOpen(false)}
            onSave={noop}
            onShare={noop}
            onClose={() => setExportOpen(false)}
          />
        )}
      </Item>
      <Item name="OnionSkin">
        <OnionSkin before={onion[0]} after={onion[1]} onChange={(b, a) => setOnion([b, a])} />
      </Item>
      <Item name="PairCard">
        <PairKey />
        <PairCard name="Traço 3 de 6" note="O laranja vira o azul." a={PAIR.arm} b={PAIR.up} rest={PAIR.body} onSwap={noop} onAlone={noop} />
        <PairCard name="Traço 5 de 6" note="Outro traço também serve aqui." doubt a={PAIR.leg} b={PAIR.step} rest={PAIR.body} onOk={noop} onSwap={noop} onAlone={noop} />
        <PairCard name="Traço sem par" note="Só existe no primeiro desenho: some na metade do caminho." a={PAIR.arm} rest={PAIR.body} onSwap={noop} />
      </Item>
      <Item name="GuideCard">
        <GuideCard step={3} of={6} title="Faça o boneco acenar" text="Mova o pulso nos quadros 1, 6 e 12. O Animô desenha os quadros do meio para você." action={<Button variant="primary" style={{ width: '100%' }}>Gerar intermediários</Button>} />
      </Item>
      <Item name="MotionCard">
        <div className="am-motions">
          {motionsOf(rigKind).map((m) => (
            <MotionCard
              key={m.id}
              name={m.name}
              meta={motionMeta(m)}
              figure={<RigFigure kind={rigKind} view={rigSeen} pose={motionPose({ kind: rigKind, view: rigSeen, face: 1, rest: VIEW_TEMPLATE[rigKind][rigSeen] }, m)} />}
              selected={motion === m.id}
              onSelect={() => setMotion(m.id)}
            />
          ))}
        </div>
      </Item>
      <Item name="MouthChart">
        <MouthChart done={['A', 'E', 'X']} current="O" />
        <MoodChart done={['neutro', 'feliz']} current="feliz" />
      </Item>
      <Item name="AudioRecorder">
        <AudioRecorder state={{ kind: 'empty' }} problem="O microfone está bloqueado. Libere em Ajustes do Android › Apps › Animô › Permissões." onRecord={noop} onStop={noop} onImport={noop} onListen={noop} onDelete={noop} />
        <AudioRecorder state={{ kind: 'recording', level: () => 0.5 + 0.4 * Math.sin(Date.now() / 300), time: () => 3 }} onRecord={noop} onStop={noop} onImport={noop} onListen={noop} onDelete={noop} />
        <AudioRecorder state={{ kind: 'syncing' }} onRecord={noop} onStop={noop} onImport={noop} onListen={noop} onDelete={noop} />
        <AudioRecorder state={{ kind: 'ready', name: 'Gravação', dur: 1.6, loud: WAVE.map((v) => v * 9), playing: false }} onRecord={noop} onStop={noop} onImport={noop} onListen={noop} onDelete={noop} />
      </Item>
      <Item name="FrameControls · poses">
        <FrameControls poses frame={6} total={13} time="0,5 s" playing={false} onPrev={noop} onPlay={noop} onNext={noop} onNew={noop} onDelete={noop} hold={gap} onHold={setGap} fps={fps} onFps={setFps} />
      </Item>
      <Item name="SkeletonPicker">
        <SkeletonPicker value={rigKind} onChange={(k) => { setRigKind(k); setPoseId('em-pe'); }} />
      </Item>
      <Item name="ViewPicker">
        <ViewPicker kind={rigKind} value={rigSeen} onChange={setRigSeen} />
      </Item>
      <Item name="PoseCard">
        <PoseCards kind={rigKind} view={rigSeen} value={poseId} onPick={setPoseId} />
      </Item>
      <Item name="PropertyList">
        <PropertyList items={[{ id: 1, name: 'Dobra no desenho', value: '13°' }, { id: 2, name: 'Osso até o pulso', value: '88 px' }]} />
        <PropertyList items={[{ id: 1, name: 'Braço esquerdo', value: 'Dobra em 3 ossos', onPick: noop }, { id: 2, name: 'Chapéu', value: 'Anda com a cabeça', onPick: noop }]} />
      </Item>
      <Item name="PartPicker">
        <PartPicker state={(p: PartId) => (['cabeca', 'olho-esq', 'tronco'].includes(p) ? 'done' : 'todo')} current="olho-dir" onPick={noop} />
      </Item>
      <Item name="SelectionBar">
        <div className="am-stack">
          <SelectionBar kind="selecting" areas="3 áreas" doubts={2} onClear={noop} onSeparate={noop} />
          <SelectionBar kind="suggest" text="O tronco ficou aberto onde estava o braço" onDismiss={noop} onComplete={noop} />
        </div>
      </Item>
      <Item name="Skeleton · DoubtMarker · Suggestion">
        <div className="am-stack">
          <DoubtChip count={1} />
          <div className="am-stage">
            <svg className="am-sheet" viewBox="0 0 240 170" width="240" height="170" role="img" aria-label="Esqueleto com uma junta para conferir e uma sugestão de braço">
              <Suggestion d="M98 64 L120 92 L146 80" />
              <Skeleton joints={joints} bones={bones} selected="pul" />
              <DoubtMarker x={134} y={140} r={10} label="Joelho" />
              <circle className="am-pivot" cx={60} cy={40} r={7} />
              <path className="am-pivot-cross" d="M56.5 40H63.5M60 36.5V43.5" />
            </svg>
          </div>
        </div>
      </Item>
    </section>
  );
}

const xy = (...p: [number, number][]) => p.map(([x, y]) => ({ x, y }));
/** Um boneco simples para o PairCard. */
const PAIR = {
  body: [xy(...Array.from({ length: 17 }, (_, i): [number, number] => [30 + 7 * Math.cos(i / 2.55), 21 + 7 * Math.sin(i / 2.55)])), xy([30, 28], [30, 48]), xy([30, 48], [37, 60])],
  arm: xy([30, 32], [52, 46]),
  up: xy([30, 32], [54, 18]),
  leg: xy([30, 48], [23, 60]),
  step: xy([34, 48], [42, 59]),
};

export function Catalog() {
  return (
    <>
      <p className="t-body-lg app-muted">Os mesmos componentes do design system. Se algum estiver diferente das previews de lá, é defeito.</p>
      <div className="app-catalog">
        <Sheet theme="light" />
        <Sheet theme="dark" />
      </div>
    </>
  );
}

function cellOf(c: string): CellState {
  return c === 'k' ? 'key' : c === 'h' ? 'hold' : c === 'g' ? 'gen' : 'empty';
}
