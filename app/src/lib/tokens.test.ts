// @vitest-environment node
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
// @ts-expect-error script em JS puro, sem tipos
import { build, resolveColor } from '../../scripts/gen-tokens.mjs';

const json = JSON.parse(readFileSync(new URL('../../../design/tokens.json', import.meta.url), 'utf8'));

describe('gerador de tokens', () => {
  it('resolve referências como {accent}', () => {
    const tokens = json.color.tokens;
    expect(resolveColor(tokens, '{accent}', 'light')).toBe('#d62d12');
    expect(() => resolveColor(tokens, '{nao-existe}', 'light')).toThrow(/não existe/);
  });

  it('gera todas as cores nos dois temas e nenhuma referência sobra', () => {
    const { css, ts } = build(json);
    for (const t of json.color.tokens) {
      expect(css.match(new RegExp(`--${t.name}:`, 'g'))?.length).toBe(3); // claro, escuro do sistema, escuro escolhido
    }
    expect(css).not.toMatch(/\{[\w-]+\}/);
    expect(ts).toContain('"sheet": "#ffffff"');
  });

  it('a folha é branca nos dois temas', () => {
    const { ts } = build(json);
    const colors = JSON.parse(ts.slice(ts.indexOf('{'), ts.indexOf(' as const')));
    expect(colors.light.sheet).toBe('#ffffff');
    expect(colors.dark.sheet).toBe('#ffffff');
  });
});
