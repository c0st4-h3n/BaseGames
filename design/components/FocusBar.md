# FocusBar

Barra flutuante do modo foco: a tela cheia só com a folha, para desenhar e animar sem nada em volta.

- Ferramentas (Lápis, Pincel, Borracha, Balde), a cor atual, quadro anterior / próximo com o número do quadro ("6/14"), Desfazer, Refazer e Sair. Nada mais: o resto volta ao sair do foco.
- O onion skin continua aparecendo no foco, para desenhar quadro a quadro em tela cheia.
- Cartão `surface` com `shadow-popover`; botões são ToolButton de 44 px. Divisórias `line` separam ferramentas, histórico e saída.
- Arrastável pela alça (`grip`) para qualquer canto; a posição fica salva. Perto da borda esquerda ou direita, vira vertical (`is-vertical`).
- Tocar na ferramenta ativa abre o BrushSettings ao lado da barra.
- Gestos continuam valendo no foco: dois dedos movem, giram e dão zoom; toque com dois dedos desfaz, com três refaz. O voltar do Android sai do foco.
