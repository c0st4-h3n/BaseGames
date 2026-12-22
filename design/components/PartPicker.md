# PartPicker

Lista das partes do personagem, em grupos (Cabeça, Tronco, Braço e Perna de cada lado). Usada no **Monte seu personagem** (mostra o que já foi desenhado e qual é a vez) e ao **separar uma parte** de um desenho pronto (escolher o que ela é).

- Partes: cabeça, olho esquerdo, olho direito, sobrancelhas, nariz, boca; tronco; braço, antebraço e mão; coxa, canela e pé, de cada lado. Esquerdo e direito são **do personagem** (o esquerdo dele fica à direita na tela, de frente).
- Estados: **desenhada** (`surface-hover`, ícone de visto em `success`), **a vez** (anel de 2 px em `accent`, texto `accent-text`), **falta** (borda tracejada, `ink-muted`). Nunca só cor: o visto e o tracejado contam o estado.
- **Bichos e asas** (pescoço, rabo, asa de cada lado): só ao separar uma parte ou ao dizer com que parte uma camada anda. O guiado não pede.
- Tocar numa parte escolhe a camada dela (no guiado) ou dá o nome à parte recortada. Botões de 36 px de altura, com área de toque de 44 px pelo espaçamento.
- Leitor de tela: "Olho direito, desenhando agora".
- Cada parte ganha um **ponto de giro** automático (Pescoço, Ombro, Cotovelo, Pulso, Quadril, Joelho, Tornozelo; olhos, nariz e boca giram no centro), mostrado no palco como DoubtMarker até o usuário conferir.
