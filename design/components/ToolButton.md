# ToolButton

Botão de ferramenta do trilho esquerdo (tablet) ou da barra flutuante (celular); só ícone, 44×44, um ativo por vez.

- Ativo: fundo `accent`, ícone `on-accent`. O ícone não muda de forma ao ativar.
- Ordem fixa no trilho: Lápis, Pincel, Borracha, Balde, Laço, Mover | Esqueleto, Rosto. O divisor separa desenho de animação.
- O trilho muda com a etapa (ModeTabs). **Esqueleto**: Ajustar juntas, Mover o esqueleto. **Animar**: Posar, Mover o corpo. O ícone de osso em Desenhar leva à etapa Esqueleto.
- Toque longo abre as opções da ferramenta (tamanho, dureza, pressão) num popover com `shadow-popover`.
- `aria-label` com o nome da ferramenta e `aria-pressed` no ativo.
- **Com nome** (`has-name`, dentro de `am-tools`): no modo guiado toda ferramenta tem o nome embaixo do ícone (52 px de altura): Lápis, Apagar, Pintar, Cor, Desfazer. São só essas cinco. Quem está começando não adivinha ícone.
