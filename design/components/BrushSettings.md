# BrushSettings

Ajustes do pincel ativo, num popover que abre ao tocar de novo na ferramenta ativa do trilho (ou segurar). Cada pincel guarda os próprios ajustes.

- Cartão `am-popover`: `surface`, borda `line`, `shadow-popover` (flutua sobre o palco), 320 px.
- De cima para baixo: título com o nome do pincel e fechar; Segmented **Caneta · Pincel** (só no botão Pincel); prévia do traço na folha (`sheet`); Sliders **Tamanho**, **Opacidade** e **Suavização** (0 = solto, 100 = firme); Toggles **Pressão muda a espessura** e **Afinar as pontas**; cores.
- Cores do desenho são conteúdo do usuário, não tokens: 12 da paleta + as recentes. Escolhida tem anel `ink` de 2 px com folga `surface`. "Outra cor" abre o seletor do sistema.
- A borracha mostra só Tamanho, Suavização e Pressão. O lápis não tem o Segmented.
- Fecha tocando fora, com o voltar do Android ou começando um traço. Mudanças valem na hora, sem botão de salvar.
