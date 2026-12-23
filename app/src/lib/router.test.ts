import { describe, expect, it } from 'vitest';
import { href, parse, type Route } from './router';

describe('rotas', () => {
  it('ida e volta entre hash e rota', () => {
    const routes: Route[] = [
      { name: 'projetos' },
      { name: 'ajustes' },
      { name: 'catalogo' },
      { name: 'caneta' },
      { name: 'editor', id: 'a b/c' },
      { name: 'guiado', id: 'a b/c' },
    ];
    for (const r of routes) expect(parse(href(r))).toEqual(r);
  });

  it('hash desconhecido ou vazio vai para Projetos', () => {
    expect(parse('')).toEqual({ name: 'projetos' });
    expect(parse('#/nada')).toEqual({ name: 'projetos' });
    expect(parse('#/guiado')).toEqual({ name: 'projetos' });
    expect(parse('#/editor')).toEqual({ name: 'projetos' });
  });
});
