// Botão voltar do Android. Quem estiver por cima (um diálogo, a tela cheia)
// registra um tratador; sem nenhum, volta no histórico ou fecha o app.
import { useEffect, useRef } from 'react';

type Handler = () => void;
const stack: Handler[] = [];

/** Chama o tratador mais recente. Devolve false se não havia nenhum. */
export function handleBack(): boolean {
  const top = stack[stack.length - 1];
  if (!top) return false;
  top();
  return true;
}

export function useBackHandler(active: boolean, handler: Handler): void {
  const ref = useRef(handler);
  ref.current = handler;
  useEffect(() => {
    if (!active) return;
    const h: Handler = () => ref.current();
    stack.push(h);
    return () => {
      const i = stack.lastIndexOf(h);
      if (i >= 0) stack.splice(i, 1);
    };
  }, [active]);
}
