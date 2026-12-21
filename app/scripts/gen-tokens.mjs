// Gera src/design/tokens.css e src/design/tokens.ts a partir de design/tokens.json.
// design/tokens.json é a única fonte: nunca edite os arquivos gerados.
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const SRC = resolve(here, '../../design/tokens.json');
const OUT = resolve(here, '../src/design');

/** Resolve "{nome}" para o valor do token de cor no tema dado. */
export function resolveColor(tokens, value, theme, seen = new Set()) {
  const m = /^\{([\w-]+)\}$/.exec(value);
  if (!m) return value;
  const name = m[1];
  if (seen.has(name)) throw new Error(`Referência circular em tokens: ${[...seen, name].join(' → ')}`);
  const ref = tokens.find((t) => t.name === name);
  if (!ref) throw new Error(`Token "${name}" não existe (usado como {${name}})`);
  seen.add(name);
  return resolveColor(tokens, ref.value[theme], theme, seen);
}

export function build(json) {
  const colors = json.color.tokens;
  const themes = json.color.themes.map((t) => t.id);
  const perTheme = Object.fromEntries(themes.map((th) => [th, {}]));
  for (const t of colors) {
    for (const th of themes) perTheme[th][t.name] = resolveColor(colors, t.value[th], th);
  }
  for (const s of json.shadow.tokens) {
    for (const th of themes) perTheme[th][s.name] = typeof s.value === 'string' ? s.value : s.value[th];
  }
  const fixed = {};
  for (const group of ['spacing', 'radius', 'size', 'opacity']) {
    for (const t of json[group].tokens) fixed[t.name] = t.value;
  }
  for (const [k, v] of Object.entries(json.type.families)) fixed[`font-${k}`] = v;

  const type = {};
  for (const g of json.type.groups) {
    for (const s of g.styles) type[s.name] = s;
  }

  const decl = (obj) => Object.entries(obj).map(([k, v]) => `  --${k}: ${v};`).join('\n');
  const typeCss = Object.entries(type)
    .map(([name, s]) => {
      const lines = [
        `  font-family: var(--font-${s.family ?? 'sans'});`,
        `  font-size: ${s.fontSize};`,
        `  line-height: ${s.lineHeight};`,
        `  font-weight: ${s.fontWeight};`,
      ];
      if (s.letterSpacing) lines.push(`  letter-spacing: ${s.letterSpacing};`);
      if (name === 'numeric') lines.push('  font-variant-numeric: tabular-nums;');
      return `.t-${name} {\n${lines.join('\n')}\n}`;
    })
    .join('\n');

  const css = `/* GERADO por scripts/gen-tokens.mjs a partir de design/tokens.json. Não edite. */
:root {
${decl(fixed)}
}
:root,
[data-theme="light"] {
  color-scheme: light;
${decl(perTheme.light)}
}
@media (prefers-color-scheme: dark) {
  :root:not([data-theme="light"]) {
    color-scheme: dark;
${decl(perTheme.dark).replace(/^/gm, '  ')}
  }
}
[data-theme="dark"] {
  color-scheme: dark;
${decl(perTheme.dark)}
}
${typeCss}
`;

  const ts = `// GERADO por scripts/gen-tokens.mjs a partir de design/tokens.json. Não edite.
// Use no canvas e no motor, onde var(--…) não chega.
export const colors = ${JSON.stringify(perTheme, null, 2)} as const;
export const fixed = ${JSON.stringify(fixed, null, 2)} as const;
export type ThemeId = keyof typeof colors;
export type ColorToken = keyof (typeof colors)['light'];
`;
  // Cores que o Android usa antes do app abrir (abertura e ícone).
  const NATIVE = ['paper', 'ink', 'accent', 'sheet'];
  const xml = (th) => `<?xml version="1.0" encoding="utf-8"?>
<!-- GERADO por app/scripts/gen-tokens.mjs a partir de design/tokens.json. Não edite. -->
<resources>
${NATIVE.map((n) => `    <color name="animo_${n.replace(/-/g, '_')}">${perTheme[th][n]}</color>`).join('\n')}
</resources>
`;
  return { css, ts, count: colors.length, androidLight: xml('light'), androidDark: xml('dark') };
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const { css, ts, count, androidLight, androidDark } = build(JSON.parse(readFileSync(SRC, 'utf8')));
  mkdirSync(OUT, { recursive: true });
  writeFileSync(resolve(OUT, 'tokens.css'), css);
  writeFileSync(resolve(OUT, 'tokens.ts'), ts);
  const res = resolve(here, '../android/app/src/main/res');
  for (const [dir, text] of [['values', androidLight], ['values-night', androidDark]]) {
    mkdirSync(resolve(res, dir), { recursive: true });
    writeFileSync(resolve(res, dir, 'animo_colors.xml'), text);
  }
  console.log(`tokens: ${count} cores × 2 temas → src/design/tokens.css, tokens.ts`);
}
