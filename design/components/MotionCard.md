# MotionCard

Cartão de movimento pronto, na aba **Movimentos** da etapa Animar. Bípede: Andar, Correr, Pular, Acenar, Sentar, Dançar. Quadrúpede: Andar, Trotar, Correr, Sentar. Voador: Bater asas, Planar, Pousar, e também os do bípede.

- Figura de palitos em `ink` com as dobras em `accent`, na pose que mais parece com o movimento e **na vista do personagem** (ViewPicker): de lado a perna gira para a frente; de frente e de costas ela encurta. O cartão inteiro é o botão (`aria-pressed`).
- Nome (verbo no infinitivo) + quanto dura e se repete ("1 s · repete").
- Selecionado: borda de 2 px `accent`. **Tocar mostra a prévia no próprio personagem, no palco**, em loop; nada é gravado ainda. Tocar de novo, ou na folha, para a prévia.
- A ação ("Aplicar “Acenar”") é o Button `lg` primário, fixo no pé do painel, não no cartão.
- Só aparecem movimentos do tipo de esqueleto. Todos funcionam nas três vistas; **Sair do lugar** só existe de lado (de frente ele andaria para fora da folha, na direção de quem vê).
- Aplicado, vira pose comum na linha do tempo: dá para mexer em qualquer quadro. É uma ação só no desfazer.
- `is-strip`: **modo guiado**. Uma fila que rola de lado, cartões de 100 px só com figura e nome. Tocar já aplica o movimento e ele toca na folha; não tem botão "Aplicar".
- `is-fluid`: 2 por linha na largura do painel. Com **Reduzir movimento**, a prévia fica parada na pose do cartão.
