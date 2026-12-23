# ProjectCard

Um projeto já começado, na tela inicial: a folha em miniatura, o nome e em que passo parou.

- **Em linha** (`am-recent`, em `am-recents`): o normal, embaixo de "Continuar de onde parou". Capa de 88×56, nome e "Passo 3 de 5 · hoje" (ou "Modo avançado · hoje").
- A capa e o nome são um botão só, que abre no passo em que parou. O botão de opções (três pontos, 44 px) fica fora dele e abre o Menu: Renomear, Guardar arquivo, Apagar.
- A capa usa `sheet` com `shadow-sheet`. Sem desenho, fica branca.
- Sem nenhum projeto, a seção inteira some: a tela fica só com os três StartCard.
- **Em cartão** (`am-project`) continua para listas grandes, com colunas de no mínimo 220 px.
