# LayerRow

Linha da lista de camadas: alça para arrastar, miniatura, nome, estado em linguagem simples, olho para mostrar/ocultar e botão de opções.

- A lista fica de cima para baixo como na folha: a de cima cobre as de baixo.
- A camada selecionada recebe `surface-hover` e uma marca de 3 px em `accent` na borda esquerda, a única exceção ao "sem bordas laterais", porque indica onde o traço vai cair.
- O subtítulo descreve o estado em português ("Desenhando agora · 14 traços", "Referência · 40%", "Oculta · travada"), nunca jargão.
- **Camada de cor** (`is-sub`): fica recuada logo abaixo da camada de linha dela, sem alça (anda junto com a linha). O balde pinta nela sem sujar a linha.
- **Recorte** (`is-clip`): recuada, com a seta em `accent-text`. Só aparece onde a camada de baixo tem desenho; serve para sombra e brilho.
- **Travada** (`is-locked`): cadeado e nome em `ink-muted`. Não aceita traço nem balde; tentar avisa com um toast.
- **Arrastar**: segurar a alça e mover. Uma linha de 2 px em `accent` (`am-drop`) mostra onde ela vai cair; soltar sobre uma pasta põe a camada dentro.
- O botão de opções (três pontos) abre o LayerOptions.
- **Parte do personagem** (Fase 4): o subtítulo diz a parte e onde ela gira ("Braço esquerdo · gira no ombro"); enquanto o ponto de giro for palpite do app, termina com "confira".
- **Esqueleto** (Fase 5): uma linha com o ícone de osso no lugar da miniatura e "Bípede · 15 ossos"; o olho mostra ou esconde os ossos na etapa Desenhar (em Esqueleto e Animar eles sempre aparecem). Tocar nela abre a etapa Esqueleto. No máximo uma por projeto.
