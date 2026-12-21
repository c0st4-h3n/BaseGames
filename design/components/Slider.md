# Slider

Valor contínuo: tamanho e opacidade do pincel, suavização, precisão do balde (F2), opacidade da referência (F3).

- Rótulo à esquerda e valor atual à direita, sempre visíveis, com unidade ("6 px", "90%"). Valor em `ink-muted`, `tabular-nums`.
- `input type="range"` nativo (teclado, leitor de tela e S Pen funcionam sem código extra). Área de toque de 44 px; trilho de 4 px em `line-strong`; botão de 24 px em `accent`, com contorno `surface`.
- Quando os extremos não são óbvios, uma linha `ends` abaixo diz o que cada ponta faz ("Solto" · "Firme"), ligada por `aria-describedby`.
- Arrastar não rola a tela (`touch-action: none`). A mudança vale na hora: o próximo traço já usa o valor novo.
