// Painel de camadas: a lista (de cima para baixo, como na folha), arrastar pela
// alça para mudar a ordem ou pôr numa pasta, olho, opções e miniaturas.
import { useEffect, useRef, useState, type PointerEvent as RPointerEvent } from 'react';
import { celShown, countLayers, find, move, stageOf, update, type DrawLayer, type LayerId, type Node, type RefLayer, type Tree } from '../lib/layers';
import { PARTS } from '../lib/parts';
import { RIGS } from '../lib/rig';
import { Icon } from '../ui/icons';
import { sec } from '../ui/face';
import { DropLine, LayerGroup, LayerList, LayerRow } from '../ui/layers';

export interface Counts {
  strokes: number;
  fills: number;
  /** Recortes, colagens e giros (separar e mover partes). */
  other?: number;
}

interface Drop {
  parent: LayerId | null;
  index: number;
}

const plural = (n: number, one: string, many: string) => `${n} ${n === 1 ? one : many}`;
const cap = (s: string) => s.charAt(0).toUpperCase() + s.slice(1);

function contents(c: Counts, empty: string): string {
  const p: string[] = [];
  if (c.strokes) p.push(plural(c.strokes, 'traço', 'traços'));
  if (c.fills) p.push(plural(c.fills, 'balde', 'baldes'));
  return p.length ? p.join(' · ') : empty;
}

/** Subtítulo da camada em português simples. */
export function describeLayer(n: DrawLayer, c: Counts, active: boolean): string {
  const p: string[] = [];
  if (!n.visible) p.push('oculta');
  if (n.locked) p.push('travada');
  if (n.clip) p.push('recorte');
  if (n.opacity < 1) p.push(`${Math.round(n.opacity * 100)}%`);
  if (active) p.push('desenhando agora');
  if (n.part) {
    // Parte do personagem: "Braço esquerdo · gira no ombro · confira".
    const part = PARTS[n.part];
    if (n.name !== part.name) p.push(part.name);
    if (!c.strokes && !c.fills && !c.other) p.push('falta desenhar');
    p.push(part.center ? 'gira no centro' : `gira no ${part.joint.toLowerCase()}`);
    if (!n.pivot) p.push('confira');
    return cap(p.join(' · '));
  }
  const what = contents(c, p.length ? '' : c.other ? 'Desenho separado' : 'Vazia');
  if (what) p.push(what);
  return cap(p.join(' · '));
}

export function describeGroup(visible: boolean, open: boolean, layers: number, opacity: number): string {
  const p: string[] = [];
  if (!visible) p.push('oculta');
  if (!open) p.push('fechada');
  p.push(plural(layers, 'camada', 'camadas'));
  if (opacity < 1) p.push(`${Math.round(opacity * 100)}%`);
  return cap(p.join(' · '));
}

export function describeRef(n: RefLayer): string {
  return `${n.visible ? 'Referência' : 'Oculta'} · ${Math.round(n.opacity * 100)}%`;
}

type PaintThumb = (n: Node, c: HTMLCanvasElement, frame: number) => void;

function Thumb({ node, rev, frame, paint }: { node: Node; rev: number; frame: number; paint: PaintThumb }) {
  const cv = useRef<HTMLCanvasElement>(null);
  // Só refaz quando a camada, o quadro ou o conteúdo (rev) mudam, não a cada render.
  const sig = JSON.stringify(node);
  const latest = useRef(node);
  latest.current = node;
  useEffect(() => {
    if (cv.current) paint(latest.current, cv.current, frame);
  }, [sig, rev, frame, paint]);
  return <canvas ref={cv} width={68} height={52} />;
}

export function LayerPanel({
  tree,
  frame,
  selected,
  active,
  counts,
  rev,
  paintThumb,
  onSelect,
  onTree,
  onTreeQuiet,
  onMore,
  onColorVisible,
  onRig,
  onFace,
}: {
  tree: Tree;
  /** Quadro mostrado nas miniaturas e nas contagens. */
  frame: number;
  selected: LayerId | null;
  /** Camada (ou a cor dela, pelo id da cor) onde a próxima tinta cai. */
  active: LayerId | null;
  /** Traços e baldes do desenho do quadro, pelo id da camada ou da cor. */
  counts: (layer: LayerId) => Counts;
  /** Muda quando as miniaturas precisam ser refeitas. */
  rev: number;
  paintThumb: PaintThumb;
  onSelect: (id: LayerId) => void;
  /** Mudança que entra no desfazer. */
  onTree: (t: Tree) => void;
  /** Mudança que não entra no desfazer (abrir/fechar pasta). */
  onTreeQuiet: (t: Tree) => void;
  onMore: (id: LayerId) => void;
  onColorVisible: (colorId: LayerId, visible: boolean) => void;
  /** Tocou no esqueleto. */
  onRig: () => void;
  /** Tocou no rosto. */
  onFace: () => void;
}) {
  const [drag, setDrag] = useState<LayerId | null>(null);
  const [drop, setDrop] = useState<Drop | null>(null);
  const box = useRef<HTMLDivElement>(null);
  const treeRef = useRef(tree);
  treeRef.current = tree;

  const dropAt = (x: number, y: number): Drop | null => {
    const el = document.elementFromPoint(x, y);
    const row = el?.closest<HTMLElement>('[data-layer]');
    const t = treeRef.current;
    if (!row) {
      const r = box.current?.getBoundingClientRect();
      if (r && y > r.bottom - 4) return { parent: null, index: t.length };
      if (r && y < r.top + 4) return { parent: null, index: 0 };
      return null;
    }
    const id = Number(row.dataset.layer);
    const f = find(t, id);
    if (!f) return null;
    const r = row.getBoundingClientRect();
    const k = (y - r.top) / r.height;
    const parent = f.parent?.id ?? null;
    if (row.dataset.sub) return { parent, index: f.index + 1 };
    if (f.node.type === 'group') {
      if (k < 0.3) return { parent, index: f.index };
      if (f.node.open) return { parent: f.node.id, index: 0 };
      return k < 0.7 ? { parent: f.node.id, index: 0 } : { parent, index: f.index + 1 };
    }
    return k < 0.5 ? { parent, index: f.index } : { parent, index: f.index + 1 };
  };

  const startDrag = (id: LayerId) => (e: RPointerEvent<HTMLSpanElement>) => {
    e.preventDefault();
    e.stopPropagation();
    setDrag(id);
    let last: Drop | null = null;
    let scroll = 0;
    const panel = box.current?.closest<HTMLElement>('.app-panel') ?? null;
    let py = e.clientY;
    const tick = () => {
      if (!panel) return;
      const r = panel.getBoundingClientRect();
      const d = py < r.top + 48 ? -10 : py > r.bottom - 48 ? 10 : 0;
      if (d) panel.scrollTop += d;
      scroll = requestAnimationFrame(tick);
    };
    scroll = requestAnimationFrame(tick);
    const moveFn = (ev: PointerEvent) => {
      py = ev.clientY;
      last = dropAt(ev.clientX, ev.clientY);
      setDrop(last);
    };
    const up = () => {
      cancelAnimationFrame(scroll);
      window.removeEventListener('pointermove', moveFn);
      window.removeEventListener('pointerup', up);
      window.removeEventListener('pointercancel', cancel);
      setDrag(null);
      setDrop(null);
      if (!last) return;
      const t = treeRef.current;
      const next = move(t, id, last.parent, last.index);
      if (next !== t && JSON.stringify(next) !== JSON.stringify(t)) onTree(next);
    };
    const cancel = () => {
      last = null;
      up();
    };
    window.addEventListener('pointermove', moveFn);
    window.addEventListener('pointerup', up);
    window.addEventListener('pointercancel', cancel);
  };

  const isDrop = (parent: LayerId | null, index: number) => drop !== null && drop.parent === parent && drop.index === index;

  const renderList = (list: Node[], parent: LayerId | null) => {
    const out = [];
    list.forEach((n, i) => {
      if (isDrop(parent, i)) out.push(<DropLine key={`drop-${i}`} />);
      out.push(renderNode(n));
    });
    if (isDrop(parent, list.length)) out.push(<DropLine key="drop-end" />);
    return out;
  };

  const renderNode = (n: Node) => {
    const data = { 'data-layer': String(n.id) };
    if (n.type === 'group') {
      const k = countLayers(n);
      return (
        <LayerGroup
          key={n.id}
          name={n.name}
          sub={describeGroup(n.visible, n.open, k, n.opacity)}
          open={n.open}
          selected={selected === n.id}
          visible={n.visible}
          dragging={drag === n.id}
          onOpen={(open) => onTreeQuiet(update(tree, n.id, { open }))}
          onGrip={startDrag(n.id)}
          onToggle={() => onTree(update(tree, n.id, { visible: !n.visible }))}
          onSelect={() => onSelect(n.id)}
          onMore={() => onMore(n.id)}
          data={data}
        >
          {renderList(n.children, n.id)}
        </LayerGroup>
      );
    }
    if (n.type === 'ref') {
      return (
        <LayerRow
          key={n.id}
          name={n.name}
          sub={describeRef(n)}
          selected={selected === n.id}
          visible={n.visible}
          locked
          dragging={drag === n.id}
          thumb={<Thumb node={{ ...n, opacity: 1 }} rev={rev} frame={frame} paint={paintThumb} />}
          onGrip={startDrag(n.id)}
          onToggle={() => onTree(update(tree, n.id, { visible: !n.visible }))}
          onSelect={() => onSelect(n.id)}
          onMore={() => onMore(n.id)}
          data={data}
        />
      );
    }
    if (n.type === 'rig') {
      return (
        <LayerRow
          key={n.id}
          name={n.name}
          sub={`${RIGS[n.kind].name} · ${RIGS[n.kind].bones.length} ossos`}
          visible={n.visible}
          dragging={drag === n.id}
          thumb={<Icon.bone size={20} />}
          onGrip={startDrag(n.id)}
          onToggle={() => onTree(update(tree, n.id, { visible: !n.visible }))}
          onSelect={onRig}
          data={data}
        />
      );
    }
    if (n.type === 'face') {
      const what = [n.voice && `Voz de ${sec(n.voice.dur)}`, n.moods.length > 0 && plural(n.moods.length, 'expressão', 'expressões')].filter(Boolean).join(' · ');
      return (
        <LayerRow
          key={n.id}
          name={n.name}
          sub={`${n.visible ? '' : 'Desligado · '}${what || 'Sem voz'}`}
          visible={n.visible}
          dragging={drag === n.id}
          thumb={<Icon.face size={20} />}
          onGrip={startDrag(n.id)}
          onToggle={() => onTree(update(tree, n.id, { visible: !n.visible }))}
          onSelect={onFace}
          data={data}
        />
      );
    }
    const rows = [
      <LayerRow
        key={n.id}
        name={n.name}
        sub={describeLayer(n, counts(n.id), active === n.id)}
        selected={selected === n.id}
        visible={n.visible}
        locked={n.locked}
        clip={n.clip}
        dragging={drag === n.id}
        thumb={<Thumb node={{ ...n, color: undefined, opacity: 1, visible: true }} rev={rev} frame={frame} paint={paintThumb} />}
        onGrip={startDrag(n.id)}
        onToggle={() => onTree(update(tree, n.id, { visible: !n.visible }))}
        onSelect={() => onSelect(n.id)}
        onMore={() => onMore(n.id)}
        data={data}
      />,
    ];
    if (n.color) {
      const c = n.color;
      const cc = counts(c.id);
      const cel = celShown(n, frame, stageOf(tree, 12, { look: null }));
      const colorNode: DrawLayer = { type: 'layer', id: c.id, name: 'Cor', visible: true, locked: false, opacity: 1, clip: false, color: { id: c.id, visible: true }, cels: cel ? [{ at: frame, len: 1, id: -1, color: cel.color }] : [] };
      rows.push(
        <LayerRow
          key={`${n.id}-cor`}
          name="Cor"
          label={`Cor de ${n.name}`}
          sub={active === c.id ? 'Pintando agora' : cc.strokes || cc.fills ? contents(cc, '') : cc.other ? 'Pintada' : 'O balde pinta aqui'}
          isSub
          selected={selected === c.id}
          visible={c.visible}
          thumb={<Thumb node={colorNode} rev={rev} frame={frame} paint={paintThumb} />}
          onToggle={() => onColorVisible(c.id, !c.visible)}
          onSelect={() => onSelect(c.id)}
          data={{ 'data-layer': String(n.id), 'data-sub': '1' }}
        />,
      );
    }
    return rows;
  };

  return (
    <div ref={box}>
      <LayerList className="app-layers">{renderList(tree, null)}</LayerList>
    </div>
  );
}
