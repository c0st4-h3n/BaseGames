// Navegação: SideNav (tablet), TabBar (celular), ProjectCard, Dialog.
import { useEffect, useId, useRef, type ReactNode } from 'react';
import { Icon, type IconName } from './icons';
import { Button } from './controls';

export interface Destination {
  id: string;
  label: string;
  icon: IconName;
  href: string;
}

export function SideNav({ items, current, brand = 'Animô', footer }: { items: Destination[]; current: string; brand?: string; footer?: ReactNode }) {
  return (
    <nav className="am-sidenav" aria-label="Navegação principal">
      <div className="brand">{brand}</div>
      {items.map((d) => {
        const I = Icon[d.icon];
        return (
          <a key={d.id} href={d.href} aria-current={current === d.id ? 'page' : undefined}>
            <I size={20} />
            {d.label}
          </a>
        );
      })}
      {footer}
    </nav>
  );
}

export function TabBar({ items, current, onGo }: { items: Destination[]; current: string; onGo: (d: Destination) => void }) {
  return (
    <nav className="am-tabbar" aria-label="Navegação principal">
      {items.map((d) => {
        const I = Icon[d.icon];
        return (
          <button key={d.id} type="button" aria-current={current === d.id ? 'page' : undefined} onClick={() => onGo(d)}>
            <I size={22} />
            {d.label}
          </button>
        );
      })}
    </nav>
  );
}

export function ProjectCard({
  name,
  meta,
  aspect,
  onOpen,
  onMore,
  cover,
  image,
}: {
  name: string;
  meta: string;
  /** largura / altura do projeto */
  aspect: number;
  onOpen: () => void;
  onMore: () => void;
  cover?: ReactNode;
  /** Miniatura do desenho (URL de um Blob). */
  image?: string;
}) {
  // Capa sempre na mesma altura da grade: projetos verticais ficam centrados numa faixa 16:9.
  const w = aspect >= 16 / 9 ? 160 : 90 * aspect;
  const h = aspect >= 16 / 9 ? 160 / aspect : 90;
  const x = (160 - w) / 2;
  const y = (90 - h) / 2;
  const clip = `capa${useId().replace(/[^a-zA-Z0-9_-]/g, '')}`;
  return (
    <div className="am-project">
      <button type="button" className="open" onClick={onOpen} aria-label={`Abrir ${name}`}>
        <svg className="cover" viewBox="0 0 160 90" role="img" aria-label={`Folha de ${name}`} style={{ boxShadow: 'none', background: 'none' }}>
          <clipPath id={clip}>
            <rect x={x} y={y} width={w} height={h} rx="6" />
          </clipPath>
          <rect className="app-cover-sheet" x={x} y={y} width={w} height={h} rx="6" />
          {image && <image href={image} x={x} y={y} width={w} height={h} clipPath={`url(#${clip})`} preserveAspectRatio="xMidYMid meet" />}
          {cover}
        </svg>
      </button>
      <div className="foot">
        <div className="grow">
          <div className="name">{name}</div>
          <div className="meta">{meta}</div>
        </div>
        <Button variant="plain" icon="more" iconOnly label={`Opções de ${name}`} onClick={onMore} />
      </div>
    </div>
  );
}

export function NewProjectCard({ onClick }: { onClick: () => void }) {
  return (
    <button type="button" className="am-project-new" onClick={onClick}>
      <Icon.plus size={22} />
      Novo projeto
    </button>
  );
}

/**
 * Diálogo modal. Fecha com Esc, com o voltar do Android (o App trata) e,
 * se `dismissable`, tocando no véu. O foco vai para o primeiro campo ou botão.
 */
export function Dialog({
  title,
  children,
  actions,
  onClose,
  dismissable = true,
}: {
  title: string;
  children?: ReactNode;
  actions: ReactNode;
  onClose: () => void;
  dismissable?: boolean;
}) {
  const ref = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const prev = document.activeElement as HTMLElement | null;
    const first = ref.current?.querySelector<HTMLElement>('input, button');
    first?.focus();
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') onClose();
      if (e.key === 'Tab' && ref.current) {
        const f = [...ref.current.querySelectorAll<HTMLElement>('input, button:not([disabled])')];
        if (!f.length) return;
        const [a, z] = [f[0], f[f.length - 1]];
        if (e.shiftKey && document.activeElement === a) { e.preventDefault(); z.focus(); }
        else if (!e.shiftKey && document.activeElement === z) { e.preventDefault(); a.focus(); }
      }
    };
    document.addEventListener('keydown', onKey);
    return () => {
      document.removeEventListener('keydown', onKey);
      prev?.focus?.();
    };
  }, [onClose]);
  return (
    <div className="am-scrim" onPointerDown={(e) => dismissable && e.target === e.currentTarget && onClose()}>
      <div className="am-dialog" role="dialog" aria-modal="true" aria-label={title} ref={ref}>
        <h2>{title}</h2>
        {children}
        <div className="actions">{actions}</div>
      </div>
    </div>
  );
}
