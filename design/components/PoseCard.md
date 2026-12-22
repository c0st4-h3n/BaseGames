# PoseCard

Cartão de pose do rodapé **Teste o esqueleto** (etapa Esqueleto): o personagem entra na pose para o usuário ver se alguma parte quebra.

- Em telas de até 1240 px a figura fica em cima do nome, para as 6 poses caberem na faixa.
- Seis por tipo de esqueleto **e por vista** (ViewPicker): as de lado dobram para a frente, as de frente encurtam. Bípede de frente: Em pé, Braços abertos, Acenar, Agachar, Pular, Chutar.
- Figura de palitos em `ink` com as dobras em `accent` e o nome ao lado; o cartão inteiro é o botão (`aria-pressed`). Selecionado: borda de 2 px `accent`.
- O personagem vai até a pose em 320 ms (ease-out); com **Reduzir movimento**, vai direto.
- É só teste: não grava pose, não entra no desfazer e não aparece na exportação. Arrastar uma junta volta para "Em pé", que é o desenho como foi feito.
- Em telas estreitas a fila rola na horizontal, sem encolher os cartões.
