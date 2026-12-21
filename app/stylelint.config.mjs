// Regra do design system: nenhuma cor solta no CSS do app.
// Cores vêm só de var(--…), geradas de design/tokens.json.
export default {
  ignoreFiles: ['src/design/tokens.css'],
  rules: {
    'color-no-hex': true,
    'color-named': 'never',
    'function-disallowed-list': ['rgb', 'rgba', 'hsl', 'hsla', 'oklch', 'lab', 'lch', 'color-mix'],
    'declaration-property-value-disallowed-list': {
      '/^border-radius$/': ['/\\d+px/'],
      '/^(box-shadow|font-family)$/': ['/^(?!var\\(|none$|inherit$).+/'],
    },
  },
};
