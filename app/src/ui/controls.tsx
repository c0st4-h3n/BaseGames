// Ações e controles do design system: Button, ToolButton, ModeTabs, Segmented, Toggle, Slider, TextField.
import { useId, type ButtonHTMLAttributes, type InputHTMLAttributes, type ReactNode, type Ref } from 'react';
import { Icon, type IconName } from './icons';

const cx = (...c: (string | false | null | undefined)[]) => c.filter(Boolean).join(' ');

/* Button ---------------------------------------------------------------- */
export type ButtonVariant = 'primary' | 'secondary' | 'ghost' | 'danger' | 'plain';

export interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: ButtonVariant;
  icon?: IconName;
  /** Botão só-ícone de 44×44: exige `label`. */
  iconOnly?: boolean;
  label?: string;
  large?: boolean;
  ref?: Ref<HTMLButtonElement>;
}

export function Button({ variant = 'secondary', icon, iconOnly, label, large, className, children, type = 'button', ...rest }: ButtonProps) {
  const I = icon ? Icon[icon] : null;
  return (
    <button
      type={type}
      className={cx('am-btn', variant !== 'plain' && `am-btn-${variant}`, iconOnly && 'am-btn-icon', large && 'am-btn-lg', className)}
      aria-label={iconOnly ? label : undefined}
      title={iconOnly ? label : undefined}
      {...rest}
    >
      {I && <I size={iconOnly ? 20 : 18} />}
      {!iconOnly && children}
    </button>
  );
}

/* ToolButton ------------------------------------------------------------ */
export interface Tool {
  id: string;
  icon: IconName;
  label: string;
  disabled?: boolean;
}

export function ToolRail({
  tools,
  active,
  onSelect,
  divideAfter,
  row,
  label = 'Ferramentas',
  footer,
}: {
  tools: Tool[];
  active?: string;
  onSelect?: (id: string) => void;
  /** Índice depois do qual vai o divisor (desenho | animação). */
  divideAfter?: number;
  row?: boolean;
  label?: string;
  /** Fica no fim do trilho (a cor atual, no editor). */
  footer?: ReactNode;
}) {
  return (
    <div className={cx('am-rail', row && 'is-row')} role="toolbar" aria-label={label} aria-orientation={row ? 'horizontal' : 'vertical'}>
      {tools.map((t, i) => {
        const I = Icon[t.icon];
        return (
          <span key={t.id} style={{ display: 'contents' }}>
            <button
              type="button"
              className={cx('am-tool', active === t.id && 'is-active')}
              aria-label={t.label}
              title={t.label}
              aria-pressed={active === t.id}
              disabled={t.disabled}
              onClick={() => onSelect?.(t.id)}
            >
              <I size={22} />
            </button>
            {divideAfter === i && <span className="app-rail-divider" role="separator" />}
          </span>
        );
      })}
      {footer}
    </div>
  );
}

/* ModeTabs: só as quatro etapas do editor -------------------------------- */
export const STEPS = ['Desenhar', 'Esqueleto', 'Rosto', 'Animar'] as const;
export type Step = (typeof STEPS)[number];

export function ModeTabs({ value, onChange, available = STEPS }: { value: Step; onChange: (s: Step) => void; available?: readonly Step[] }) {
  return (
    <div className="am-tabs" role="tablist" aria-label="Etapas">
      {STEPS.map((s) => (
        <button
          key={s}
          type="button"
          role="tab"
          className="am-tab"
          aria-selected={value === s}
          disabled={!available.includes(s)}
          onClick={() => onChange(s)}
        >
          {s}
        </button>
      ))}
    </div>
  );
}

/* Segmented -------------------------------------------------------------- */
export interface Option<T extends string | number> {
  value: T;
  label: string;
  detail?: string;
  disabled?: boolean;
}

export function Segmented<T extends string | number>({
  options,
  value,
  onChange,
  label,
  tall,
}: {
  options: Option<T>[];
  value: T;
  onChange: (v: T) => void;
  label: string;
  tall?: boolean;
}) {
  const move = (dir: number) => {
    const ok = options.filter((o) => !o.disabled);
    const i = ok.findIndex((o) => o.value === value);
    if (ok.length) onChange(ok[(i + dir + ok.length) % ok.length].value);
  };
  return (
    <div
      className={cx('am-seg', tall && 'is-tall')}
      role="radiogroup"
      aria-label={label}
      onKeyDown={(e) => {
        if (e.key === 'ArrowRight' || e.key === 'ArrowDown') { e.preventDefault(); move(1); }
        if (e.key === 'ArrowLeft' || e.key === 'ArrowUp') { e.preventDefault(); move(-1); }
      }}
    >
      {options.map((o) => (
        <button
          key={String(o.value)}
          type="button"
          role="radio"
          aria-checked={o.value === value}
          tabIndex={o.value === value ? 0 : -1}
          disabled={o.disabled}
          onClick={() => onChange(o.value)}
        >
          {o.label}
          {o.detail && <small>{o.detail}</small>}
        </button>
      ))}
    </div>
  );
}

/* Toggle ----------------------------------------------------------------- */
export function Toggle({ checked, onChange, children, disabled, floating }: { checked: boolean; onChange: (v: boolean) => void; children: ReactNode; disabled?: boolean; /** Por cima da folha. */ floating?: boolean }) {
  return (
    <button type="button" className={cx('am-switch', floating && 'is-floating')} role="switch" aria-checked={checked} disabled={disabled} onClick={() => onChange(!checked)}>
      <span className="knob" aria-hidden="true" />
      {children}
    </button>
  );
}

/* Slider ----------------------------------------------------------------- */
export function Slider({
  label,
  value,
  min,
  max,
  step = 1,
  onChange,
  format = (v) => String(v),
  ends,
}: {
  label: string;
  value: number;
  min: number;
  max: number;
  step?: number;
  onChange: (v: number) => void;
  format?: (v: number) => string;
  /** O que cada ponta faz, quando não é óbvio: ['Solto', 'Firme']. */
  ends?: [string, string];
}) {
  const id = useId();
  return (
    <div className="am-slider">
      <div className="top">
        <label htmlFor={id}>{label}</label>
        <output htmlFor={id}>{format(value)}</output>
      </div>
      <input
        id={id}
        className="am-range"
        type="range"
        min={min}
        max={max}
        step={step}
        value={value}
        aria-valuetext={format(value)}
        aria-describedby={ends ? `${id}-ends` : undefined}
        onChange={(e) => onChange(Number(e.target.value))}
      />
      {ends && (
        <div className="ends" id={`${id}-ends`}>
          <span>{ends[0]}</span>
          <span>{ends[1]}</span>
        </div>
      )}
    </div>
  );
}

/* TextField -------------------------------------------------------------- */
export interface TextFieldProps extends Omit<InputHTMLAttributes<HTMLInputElement>, 'id'> {
  label: string;
  hint?: string;
  error?: string | null;
  ref?: Ref<HTMLInputElement>;
}

export function TextField({ label, hint, error, ...rest }: TextFieldProps) {
  const id = useId();
  const msg = `${id}-msg`;
  return (
    <div className="am-field">
      <label htmlFor={id}>{label}</label>
      <input id={id} className="am-input" aria-invalid={error ? true : undefined} aria-describedby={error || hint ? msg : undefined} {...rest} />
      {error ? (
        <span className="error" id={msg} role="alert">{error}</span>
      ) : (
        hint && <span className="hint" id={msg}>{hint}</span>
      )}
    </div>
  );
}

/* ProgressBar ------------------------------------------------------------ */
export function ProgressBar({ label, done, total, unit = 'quadro' }: { label: string; done: number; total: number; unit?: string }) {
  const pct = total > 0 ? Math.min(100, Math.max(0, (done / total) * 100)) : 0;
  return (
    <div className="am-progress" role="progressbar" aria-valuemin={0} aria-valuemax={total} aria-valuenow={done} aria-label={label}>
      <div className="label">
        {label}
        <span>{unit} {Math.min(done, total)} de {total}</span>
      </div>
      <div className="bar">
        <i style={{ width: `${pct}%` }} />
      </div>
    </div>
  );
}
