// Rotas por hash: cada tela vira uma entrada no histórico, então o botão
// voltar do Android funciona sem código extra.
import { useEffect, useState } from 'react';

export type Route =
  | { name: 'projetos' }
  | { name: 'personagens' }
  | { name: 'movimentos' }
  | { name: 'ajustes' }
  | { name: 'catalogo' }
  | { name: 'caneta' }
  | { name: 'editor'; id: string };

export function parse(hash: string): Route {
  const parts = hash.replace(/^#\/?/, '').split('/').filter(Boolean);
  switch (parts[0]) {
    case 'personagens':
    case 'movimentos':
      return { name: parts[0] };
    case 'ajustes':
      if (parts[1] === 'catalogo') return { name: 'catalogo' };
      if (parts[1] === 'caneta') return { name: 'caneta' };
      return { name: 'ajustes' };
    case 'editor':
      if (parts[1]) return { name: 'editor', id: decodeURIComponent(parts[1]) };
      return { name: 'projetos' };
    default:
      return { name: 'projetos' };
  }
}

export function href(route: Route): string {
  switch (route.name) {
    case 'editor':
      return `#/editor/${encodeURIComponent(route.id)}`;
    case 'catalogo':
      return '#/ajustes/catalogo';
    case 'caneta':
      return '#/ajustes/caneta';
    default:
      return `#/${route.name}`;
  }
}

export function go(route: Route, replace = false): void {
  const target = href(route);
  if (replace) location.replace(target);
  else location.hash = target;
}

export function isHome(route: Route): boolean {
  return route.name === 'projetos';
}

export function useRoute(): Route {
  const [route, setRoute] = useState(() => parse(location.hash));
  useEffect(() => {
    const on = () => setRoute(parse(location.hash));
    addEventListener('hashchange', on);
    return () => removeEventListener('hashchange', on);
  }, []);
  return route;
}
