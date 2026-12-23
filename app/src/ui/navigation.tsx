// ProjectCard, a barra das telas simples e Dialog.
import { useEffect, useRef, type ReactNode } from 'react';
import { Button } from './controls';

/** Projeto numa linha: a folha pequena, o nome e onde a pessoa parou. */
export function ProjectCard({ name, meta, image, onOpen, onMore }: { name: string; meta: string; /** Miniatura (URL de um Blob). */ image?: string; onOpen: () => void; onMore: () => void }) {
  return (
    <div className="am-recent">
      <button type="button" className="open" onClick={onOpen} aria-label={`Abrir ${name}`}>
        {image ? <img className="cover" src={image} alt="" /> : <span className="cover" />}
        <span className="text">
          <span className="name">{name}</span>
          <span className="meta">{meta}</span>
        </span>
      </button>
      <Button variant="plain" icon="more" iconOnly label={`Opções de ${name}`} onClick={onMore} />
    </div>
  );
}

/** Barra de uma tela simples: voltar e o título. */
export function TitleBar({ title, onBack }: { title: string; onBack: () => void }) {
  return (
    <header className="am-bar">
      <Button variant="plain" icon="back" iconOnly label="Voltar" onClick={onBack} />
      <h1 className="title">{title}</h1>
    </header>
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
