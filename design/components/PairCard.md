# PairCard

O par de traços escolhido em **Gerar o meio**: qual traço do primeiro desenho vira qual traço do segundo. É onde a pessoa confere e corrige o que o Animô casou.

- Figura sobre `sheet`: o traço do primeiro desenho em `onion-prev` (laranja), o do segundo em `onion-next` (cobalto) e o resto do desenho em `ink` bem claro. São as cores do onion skin: laranja é antes, azul é depois.
- Texto: "Traço 3 de 6" e o que acontece com ele ("O laranja vira o azul."). As cores sempre aparecem também em palavras.
- **Dúvida** (`is-doubt`): borda tracejada e "Confira" em `warning`. **Está certo** (`primary`) tira a dúvida (e a do par gêmeo, quando a pergunta era só "troca estes dois?"); o app leva para a próxima.
- **Trocar o par**: a folha pede um toque no traço certo do outro desenho. **Sem par**: o traço some na metade do caminho (ou aparece nela, se for do segundo desenho), indo junto com os vizinhos.
- Com nenhum traço escolhido, o painel mostra só a contagem ("8 pares, 1 para conferir").

**Na folha**

- O primeiro desenho em `onion-prev`, o segundo em `onion-next`, os dois com `opacity-onion`, e o meio por cima em `ink`, do jeito que vai sair. A legenda (`am-pair-key`) fica no painel.
- Tocar num traço escolhe o par: os dois ficam cheios e um fio tracejado liga um ao outro. A dúvida usa o **DoubtMarker** ("Confira").
- As outras camadas continuam na folha. A camada em uso some enquanto o painel está aberto: no lugar dela aparecem os dois desenhos e o meio.

**No painel, embaixo do cartão**

- **Ver o meio** (Slider, 0 a 100%): anda do primeiro ao segundo desenho. **Prévia** toca com a quantidade e o ritmo escolhidos.
- **Quadros no meio** (`am-chip` + `am-stepper`), com a conta do que acontece: "O segundo desenho continua no quadro 7" ou "vai para o quadro 10".
- **Ritmo** (Segmented): Igual, Suave (sai e chega devagar), Acelera, Freia.
- A ação ("Gerar 4 quadros") é o Button `lg` primário no pé do painel, como nos movimentos prontos. Gerado, cada quadro é traço de verdade: dá para mexer.
