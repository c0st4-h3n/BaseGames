# ProjectCard

Cartão de projeto na tela Projetos: capa (a folha em miniatura), nome, formato e quando foi editado.

- A capa e o nome são um botão só, que abre o editor. O botão de opções (três pontos, 44 px) fica fora dele, à direita do nome, e abre Renomear e Apagar.
- A capa usa `sheet` com `shadow-sheet`, na proporção do projeto. Sem desenho, fica branca.
- Metadado em `ink-muted`, números `tabular-nums`: "1920×1080 · 12 fps · hoje".
- O último item da grade é sempre "Novo projeto", com borda tracejada `line-strong`.
- Grade: colunas de no mínimo 220 px, gap `space-4`.
