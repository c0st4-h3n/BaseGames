// Camadas: LayerRow, LayerList, LayerGroup, LayerOptions e BucketOptions,
// como no design system (design/components/*.md).
import { useEffect, useState, type CSSProperties, type PointerEvent as RPointerEvent, type ReactNode } from 'react';
import { Icon } from './icons';
import { Button, Segmented, Slider, TextField, Toggle } from './controls';
import { ColorSwatches, type Swatch } from './drawing';

const cx = (...c: (string | false | null | undefined)[]) => c.filter(Boolean).join(' ');

export function LayerList({ children, className }: { children: ReactNode; className?: string }) {
  return (
    <div className={cx('am-layers', className)} role="list" aria-label="Camadas">
      {children}
    </div>
  );
}

/** Linha de 2 px que mostra onde a camada arrastada vai cair. */
export function DropLine() {
  return <div className="am-drop" role="presentation" />;
}

export interface LayerRowProps {
  name: string;
  sub: string;
  selected?: boolean;
  visible?: boolean;
  locked?: boolean;
  /** Recortada na camada de baixo. */
  clip?: boolean;
  /** Camada de cor (recuada, sem alça). */
  isSub?: boolean;
  dragging?: boolean;
  thumb?: ReactNode;
  /** Alça de arrastar; sem ela, a linha não mostra a alça. */
  onGrip?: (e: RPointerEvent<HTMLSpanElement>) => void;
  onToggle?: () => void;
  onSelect?: () => void;
  onMore?: () => void;
  /** Rótulo do olho e das opções (padrão: o nome). */
  label?: string;
  /** Atributos para o arrastar achar a linha. */
  data?: Record<`data-${string}`, string>;
}

export function LayerRow({ name, sub, selected, visible = true, locked, clip, isSub, dragging, thumb, onGrip, onToggle, onSelect, onMore, label = name, data }: LayerRowProps) {
  const Eye = visible ? Icon.eye : Icon.eyeOff;
  return (
    <div
      className={cx('am-layer', selected && 'is-selected', isSub && 'is-sub', clip && 'is-clip', locked && 'is-locked', dragging && 'is-dragging')}
      role="listitem"
      aria-current={selected ? 'true' : undefined}
      onClick={onSelect}
      {...data}
    >
      {onGrip && !isSub && (
        <span className="grip" aria-hidden="true" onPointerDown={onGrip}>
          <Icon.grip size={16} />
        </span>
      )}
      {clip && (
        <span className="clipmark" aria-label="Recortada na camada de baixo" role="img">
          <Icon.clip size={16} />
        </span>
      )}
      <span className="thumb" aria-hidden="true">
        {thumb}
      </span>
      <div className="grow">
        <div className="name">{name}</div>
        <div className="sub">{sub}</div>
      </div>
      {locked && (
        <span className="flags" aria-label="Travada" role="img">
          <Icon.lock size={14} />
        </span>
      )}
      <button
        type="button"
        className={cx('eye', !visible && 'is-off')}
        aria-label={`${visible ? 'Ocultar' : 'Mostrar'} ${label}`}
        onClick={(e) => {
          e.stopPropagation();
          onToggle?.();
        }}
      >
        <Eye size={18} />
      </button>
      {onMore && (
        <button
          type="button"
          className="more"
          aria-label={`Opções de ${label}`}
          onClick={(e) => {
            e.stopPropagation();
            onMore();
          }}
        >
          <Icon.more size={18} />
        </button>
      )}
    </div>
  );
}

export function LayerGroup({
  name,
  sub,
  open,
  selected,
  visible = true,
  dragging,
  onOpen,
  onGrip,
  onToggle,
  onSelect,
  onMore,
  data,
  children,
}: {
  name: string;
  sub: string;
  open: boolean;
  selected?: boolean;
  visible?: boolean;
  dragging?: boolean;
  onOpen: (open: boolean) => void;
  onGrip?: (e: RPointerEvent<HTMLSpanElement>) => void;
  onToggle?: () => void;
  onSelect?: () => void;
  onMore?: () => void;
  data?: Record<`data-${string}`, string>;
  children?: ReactNode;
}) {
  const Eye = visible ? Icon.eye : Icon.eyeOff;
  const Chev = open ? Icon.chevd : Icon.chevr;
  return (
    <div className="am-group" role="listitem">
      <div className={cx('am-layer', selected && 'is-selected', dragging && 'is-dragging')} aria-current={selected ? 'true' : undefined} onClick={onSelect} {...data}>
        {onGrip && (
          <span className="grip" aria-hidden="true" onPointerDown={onGrip}>
            <Icon.grip size={16} />
          </span>
        )}
        <button
          type="button"
          className="chev"
          aria-expanded={open}
          aria-label={`${open ? 'Fechar' : 'Abrir'} a pasta ${name}`}
          onClick={(e) => {
            e.stopPropagation();
            onOpen(!open);
          }}
        >
          <Chev size={18} />
        </button>
        <span className="folder" aria-hidden="true">
          <Icon.folder size={20} />
        </span>
        <div className="grow">
          <div className="name">{name}</div>
          <div className="sub">{sub}</div>
        </div>
        <button
          type="button"
          className={cx('eye', !visible && 'is-off')}
          aria-label={`${visible ? 'Ocultar' : 'Mostrar'} ${name}`}
          onClick={(e) => {
            e.stopPropagation();
            onToggle?.();
          }}
        >
          <Eye size={18} />
        </button>
        {onMore && (
          <button
            type="button"
            className="more"
            aria-label={`Opções de ${name}`}
            onClick={(e) => {
              e.stopPropagation();
              onMore();
            }}
          >
            <Icon.more size={18} />
          </button>
        )}
      </div>
      {open && (
        <div className="am-group-children" role="list">
          {children}
        </div>
      )}
    </div>
  );
}

/* LayerOptions ----------------------------------------------------------- */
export type LayerKind = 'layer' | 'group' | 'ref';

export function LayerOptions({
  kind,
  name,
  opacity,
  hasColor,
  clip,
  locked,
  canUp,
  canDown,
  onName,
  onOpacity,
  onColor,
  onClip,
  onLock,
  onDuplicate,
  onUp,
  onDown,
  onDelete,
  onImage,
  onClose,
  style,
  className,
}: {
  kind: LayerKind;
  name: string;
  /** 0..1 */
  opacity: number;
  hasColor?: boolean;
  clip?: boolean;
  locked?: boolean;
  canUp: boolean;
  canDown: boolean;
  onName: (name: string) => void;
  onOpacity: (v: number) => void;
  onColor?: (on: boolean) => void;
  onClip?: (on: boolean) => void;
  onLock?: (on: boolean) => void;
  onDuplicate?: () => void;
  onUp: () => void;
  onDown: () => void;
  onDelete: () => void;
  onImage?: () => void;
  onClose: () => void;
  style?: CSSProperties;
  className?: string;
}) {
  const [draft, setDraft] = useState(name);
  useEffect(() => setDraft(name), [name]);
  const commit = () => {
    const v = draft.trim().slice(0, 60);
    if (v && v !== name) onName(v);
    else setDraft(name);
  };
  const title = kind === 'group' ? 'Pasta' : kind === 'ref' ? 'Personagem original' : 'Camada';
  const pct = Math.round(opacity * 100);
  return (
    <div className={cx('am-popover', className)} role="dialog" aria-label={`Opções: ${name}`} style={style}>
      <div className="head">
        <h3>{title}</h3>
        <Button variant="plain" icon="close" iconOnly label="Fechar" onClick={onClose} />
      </div>
      {kind !== 'ref' && (
        <TextField
          label="Nome"
          value={draft}
          maxLength={60}
          onChange={(e) => setDraft(e.target.value)}
          onBlur={commit}
          onKeyDown={(e) => {
            if (e.key === 'Enter') (e.target as HTMLInputElement).blur();
          }}
        />
      )}
      {kind === 'ref' ? (
        <Slider label="Opacidade" value={pct} min={20} max={60} onChange={(v) => onOpacity(v / 100)} format={(v) => `${v}%`} ends={['Mais clara', 'Mais forte']} />
      ) : (
        <Slider label="Opacidade" value={pct} min={0} max={100} onChange={(v) => onOpacity(v / 100)} format={(v) => `${v}%`} />
      )}
      {kind === 'layer' && (
        <>
          <Toggle checked={!!hasColor} onChange={(v) => onColor?.(v)}>
            Camada de cor por baixo
          </Toggle>
          <Toggle checked={!!clip} onChange={(v) => onClip?.(v)}>
            Recortar na camada de baixo
          </Toggle>
          <Toggle checked={!!locked} onChange={(v) => onLock?.(v)}>
            Travar
          </Toggle>
        </>
      )}
      {kind === 'ref' && (
        <>
          <p className="hint">Fica sempre travado: ninguém risca a referência sem querer.</p>
          <Button variant="secondary" icon="image" onClick={onImage}>
            Trocar imagem
          </Button>
        </>
      )}
      <div className="actions">
        {onDuplicate && (
          <Button variant="secondary" icon="copy" onClick={onDuplicate}>
            Duplicar
          </Button>
        )}
        <Button variant="secondary" icon="up" iconOnly label="Subir" disabled={!canUp} onClick={onUp} />
        <Button variant="secondary" icon="down" iconOnly label="Descer" disabled={!canDown} onClick={onDown} />
      </div>
      <Button variant="danger" icon="trash" onClick={onDelete}>
        {kind === 'group' ? 'Apagar pasta' : kind === 'ref' ? 'Tirar o original' : 'Apagar camada'}
      </Button>
    </div>
  );
}

/* BucketOptions ---------------------------------------------------------- */
export interface BucketValues {
  tolerance: number;
  gap: number;
  expand: number;
  sample: 'esta' | 'todas';
}

export function BucketOptions({
  values,
  onChange,
  leak,
  colors,
  color,
  onColor,
  onClose,
  style,
  className,
}: {
  values: BucketValues;
  onChange: (v: BucketValues) => void;
  /** A última área encostou na borda da folha. */
  leak?: boolean;
  colors?: Swatch[];
  color?: string;
  onColor?: (hex: string) => void;
  onClose?: () => void;
  style?: CSSProperties;
  className?: string;
}) {
  const set = <K extends keyof BucketValues>(k: K, v: BucketValues[K]) => onChange({ ...values, [k]: v });
  return (
    <div className={cx('am-popover', className)} role="dialog" aria-label="Ajustes do balde" style={style}>
      <div className="head">
        <h3>Balde</h3>
        {onClose && <Button variant="plain" icon="close" iconOnly label="Fechar" onClick={onClose} />}
      </div>
      <Slider label="Tolerância de cor" value={values.tolerance} min={0} max={100} onChange={(v) => set('tolerance', v)} format={(v) => `${v}%`} ends={['Só a cor exata', 'Atravessa degradês']} />
      <Slider label="Fechar falhas" value={values.gap} min={0} max={12} onChange={(v) => set('gap', v)} format={(v) => `${v} px`} />
      <p className="hint">Aberturas no contorno até esse tamanho não deixam a cor vazar.</p>
      <Slider label="Expandir por baixo da linha" value={values.expand} min={0} max={4} onChange={(v) => set('expand', v)} format={(v) => `${v} px`} />
      <p className="hint">Acaba com a borda branca entre a cor e o traço.</p>
      <div className="am-field">
        <span className="label">O balde enxerga</span>
        <Segmented
          label="O balde enxerga"
          value={values.sample}
          onChange={(v) => set('sample', v)}
          options={[
            { value: 'esta', label: 'Esta camada' },
            { value: 'todas', label: 'Todas as camadas' },
          ]}
        />
      </div>
      {leak && (
        <div className="am-note" role="status">
          <Icon.warn size={16} />
          <span>A cor vazou até a borda da folha. Aumente “Fechar falhas” ou feche o contorno.</span>
        </div>
      )}
      {colors && onColor && (
        <>
          <div className="sep" />
          <ColorSwatches colors={colors} color={color} onColor={onColor} />
        </>
      )}
    </div>
  );
}
