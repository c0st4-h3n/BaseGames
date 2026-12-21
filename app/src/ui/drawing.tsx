// Desenho: BrushSettings (ajustes do pincel e cores) e FocusBar (barra do modo foco).
import { useEffect, useLayoutEffect, useRef, useState, type CSSProperties, type PointerEvent as RPointerEvent, type ReactNode } from 'react';
import { Icon, type IconName } from './icons';
import { Button, Segmented, Slider, Toggle } from './controls';

const cx = (...c: (string | false | null | undefined)[]) => c.filter(Boolean).join(' ');

/* BrushSettings ---------------------------------------------------------- */
export interface BrushValues {
  size: number;
  opacity: number;
  smoothing: number;
  pressureSize: boolean;
  taper: boolean;
}

export interface Swatch {
  hex: string;
  name: string;
}

export function BrushSettings({
  title,
  values,
  onChange,
  sizeRange,
  erase,
  kind,
  onKind,
  preview,
  colors,
  color,
  onColor,
  onClose,
  style,
  className,
}: {
  title: string;
  values: BrushValues;
  onChange: (v: BrushValues) => void;
  sizeRange: [number, number];
  /** Borracha: sem opacidade, sem pontas e sem cores. */
  erase?: boolean;
  /** Só no botão Pincel: Caneta ou Pincel. */
  kind?: 'caneta' | 'pincel';
  onKind?: (k: 'caneta' | 'pincel') => void;
  preview?: ReactNode;
  colors?: Swatch[];
  color?: string;
  onColor?: (hex: string) => void;
  onClose?: () => void;
  style?: CSSProperties;
  className?: string;
}) {
  const set = <K extends keyof BrushValues>(k: K, v: BrushValues[K]) => onChange({ ...values, [k]: v });
  return (
    <div className={cx('am-popover', className)} role="dialog" aria-label={`Ajustes: ${title}`} style={style}>
      <div className="head">
        <h3>{title}</h3>
        {onClose && <Button variant="plain" icon="close" iconOnly label="Fechar" onClick={onClose} />}
      </div>
      {kind && onKind && (
        <Segmented
          label="Tipo de pincel"
          value={kind}
          onChange={onKind}
          options={[
            { value: 'caneta', label: 'Caneta' },
            { value: 'pincel', label: 'Pincel' },
          ]}
        />
      )}
      {preview && <div className="am-brush-preview">{preview}</div>}
      <Slider label="Tamanho" value={values.size} min={sizeRange[0]} max={sizeRange[1]} onChange={(v) => set('size', v)} format={(v) => `${v} px`} />
      {!erase && (
        <Slider
          label="Opacidade"
          value={Math.round(values.opacity * 100)}
          min={5}
          max={100}
          onChange={(v) => set('opacity', v / 100)}
          format={(v) => `${v}%`}
        />
      )}
      <Slider label="Suavização" value={values.smoothing} min={0} max={100} onChange={(v) => set('smoothing', v)} ends={['Solto', 'Firme']} />
      <Toggle checked={values.pressureSize} onChange={(v) => set('pressureSize', v)}>
        Pressão muda a espessura
      </Toggle>
      {!erase && (
        <Toggle checked={values.taper} onChange={(v) => set('taper', v)}>
          Afinar as pontas
        </Toggle>
      )}
      {!erase && colors && onColor && (
        <>
          <div className="sep" />
          <ColorSwatches colors={colors} color={color} onColor={onColor} />
        </>
      )}
    </div>
  );
}

/** Cores da paleta + "Outra cor" (usado no pincel e no balde). */
export function ColorSwatches({ colors, color, onColor }: { colors: Swatch[]; color?: string; onColor: (hex: string) => void }) {
  const other = useRef<HTMLInputElement>(null);
  const known = colors.some((c) => c.hex.toLowerCase() === color?.toLowerCase());
  return (
    <>
      <div className="am-swatches" role="radiogroup" aria-label="Cor">
        {colors.map((c) => (
          <button
            key={c.hex}
            type="button"
            className="am-swatch"
            role="radio"
            aria-checked={c.hex.toLowerCase() === color?.toLowerCase()}
            aria-label={c.name}
            title={c.name}
            onClick={() => onColor(c.hex)}
          >
            <i style={{ background: c.hex }} />
          </button>
        ))}
      </div>
      <Button variant="secondary" onClick={() => other.current?.click()}>
        {known || !color ? 'Outra cor' : `Outra cor · ${color.toUpperCase()}`}
      </Button>
      <input
        ref={other}
        type="color"
        value={color ?? '#000000'}
        onChange={(e) => onColor(e.target.value)}
        aria-label="Escolher outra cor"
        tabIndex={-1}
        style={{ position: 'absolute', width: 1, height: 1, opacity: 0, pointerEvents: 'none' }}
      />
    </>
  );
}

/** Botão do trilho que mostra a cor atual. */
export function ColorTool({ color, name, onClick }: { color: string; name: string; onClick: () => void }) {
  return (
    <button type="button" className="am-tool" aria-label={`Cor: ${name}`} title={`Cor: ${name}`} onClick={onClick}>
      <i className="am-colordot" style={{ background: color }} />
    </button>
  );
}

/* FocusBar --------------------------------------------------------------- */
export interface FocusTool {
  id: string;
  icon: IconName;
  label: string;
}

export interface BarPos {
  /** Centro da barra, em fração da área (0..1). */
  x: number;
  y: number;
}

const EDGE = 0.12;

export function FocusBar({
  tools,
  active,
  onTool,
  color,
  colorName,
  onColor,
  onUndo,
  onRedo,
  canUndo,
  canRedo,
  onExit,
  frames,
  pos,
  onMove,
  inline,
}: {
  tools: FocusTool[];
  active: string;
  onTool: (id: string) => void;
  color: string;
  colorName: string;
  onColor: () => void;
  onUndo: () => void;
  onRedo: () => void;
  canUndo: boolean;
  canRedo: boolean;
  onExit: () => void;
  /** Quadro anterior / próximo e o número ("6/14"). */
  frames?: { label: string; onPrev: () => void; onNext: () => void };
  /** Sem `pos`, a barra fica no fluxo (catálogo). */
  pos?: BarPos;
  onMove?: (p: BarPos) => void;
  inline?: boolean;
}) {
  const ref = useRef<HTMLDivElement>(null);
  const [drag, setDrag] = useState<BarPos | null>(null);
  const start = useRef<{ px: number; py: number; pos: BarPos } | null>(null);
  const shown = drag ?? pos;
  const vertical = !!shown && (shown.x < EDGE || shown.x > 1 - EDGE);

  // Mantém a barra dentro da área quando a tela gira.
  const [, bump] = useState(0);
  useLayoutEffect(() => bump((n) => n + 1), []);
  useEffect(() => {
    const on = () => bump((n) => n + 1);
    window.addEventListener('resize', on);
    return () => window.removeEventListener('resize', on);
  }, []);

  const down = (e: RPointerEvent) => {
    if (!shown) return;
    e.currentTarget.setPointerCapture(e.pointerId);
    start.current = { px: e.clientX, py: e.clientY, pos: shown };
    e.stopPropagation();
  };
  const move = (e: RPointerEvent) => {
    const s = start.current;
    const area = ref.current?.parentElement?.getBoundingClientRect();
    if (!s || !area) return;
    setDrag({ x: clamp01(s.pos.x + (e.clientX - s.px) / area.width), y: clamp01(s.pos.y + (e.clientY - s.py) / area.height) });
  };
  const up = () => {
    if (drag) onMove?.(drag);
    start.current = null;
    setDrag(null);
  };

  let style: CSSProperties | undefined;
  if (shown && !inline) {
    const area = ref.current?.parentElement?.getBoundingClientRect();
    const bar = ref.current?.getBoundingClientRect();
    const W = area?.width ?? 0;
    const H = area?.height ?? 0;
    const bw = bar?.width ?? 0;
    const bh = bar?.height ?? 0;
    const m = 8;
    const left = Math.min(Math.max(m, shown.x * W - bw / 2), Math.max(m, W - bw - m));
    const top = Math.min(Math.max(m, shown.y * H - bh / 2), Math.max(m, H - bh - m));
    style = { position: 'absolute', left, top, zIndex: 20 };
  }

  const tool = (key: string, icon: IconName, label: string, onClick: () => void, pressed?: boolean, disabled?: boolean) => {
    const I = Icon[icon];
    return (
      <button
        key={key}
        type="button"
        className={cx('am-tool', pressed && 'is-active')}
        aria-label={label}
        title={label}
        aria-pressed={pressed}
        disabled={disabled}
        onClick={onClick}
      >
        <I size={22} />
      </button>
    );
  };

  return (
    <div
      ref={ref}
      className={cx('am-focusbar', vertical && 'is-vertical')}
      role="toolbar"
      aria-label="Ferramentas do modo foco"
      aria-orientation={vertical ? 'vertical' : 'horizontal'}
      style={style}
      onPointerDown={(e) => e.stopPropagation()}
    >
      <span className="grip" aria-hidden="true" onPointerDown={down} onPointerMove={move} onPointerUp={up} onPointerCancel={up}>
        <Icon.grip size={18} />
      </span>
      {tools.map((t) => (
        tool(t.id, t.icon, t.label, () => onTool(t.id), active === t.id)
      ))}
      <button type="button" className="am-tool" aria-label={`Cor: ${colorName}`} title={`Cor: ${colorName}`} onClick={onColor}>
        <i className="am-colordot" style={{ background: color }} />
      </button>
      {frames && (
        <>
          <span className="div" />
          {tool('prev', 'prev', 'Quadro anterior', frames.onPrev)}
          <span className="frame am-num" aria-live="polite" aria-label={`Quadro ${frames.label.replace('/', ' de ')}`}>{frames.label}</span>
          {tool('next', 'next', 'Próximo quadro', frames.onNext)}
        </>
      )}
      <span className="div" />
      {tool('undo', 'undo', 'Desfazer', onUndo, undefined, !canUndo)}
      {tool('redo', 'redo', 'Refazer', onRedo, undefined, !canRedo)}
      <span className="div" />
      {tool('exit', 'fullscreenExit', 'Sair do modo foco', onExit)}
    </div>
  );
}

function clamp01(v: number) {
  return Math.min(1, Math.max(0, v));
}
