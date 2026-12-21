# ProgressBar

Barra de progresso para o que demora alguns segundos (exportar vídeo, abrir arquivo grande).

- Trilho `surface-sunken` de 8 px, preenchimento `accent`, raio cheio.
- Rótulo do que está acontecendo, em verbo ("Montando o vídeo"), e a contagem em `ink-muted` à direita ("quadro 5 de 14"), `tabular-nums`.
- `role="progressbar"` com `aria-valuenow`; nunca indeterminada por mais de 2 s sem texto.
