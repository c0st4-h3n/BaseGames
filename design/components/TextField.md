# TextField

Campo de texto com rótulo sempre visível, dica opcional e erro em texto.

- Rótulo acima (`label-sm` 13 px, peso 600), nunca só placeholder.
- Campo de 44 px, texto de 16 px (evita o zoom automático do teclado no Android), borda `line-strong`, raio `radius-md`.
- Erro: borda e mensagem em `danger`, `aria-invalid` e `aria-describedby` apontando para a mensagem. A mensagem diz como resolver.
- Dica em `ink-muted`, 12 px.
