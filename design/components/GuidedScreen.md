# GuidedScreen

A tela do **modo guiado**: uma pergunta, a folha e um botão. É por aqui que todo mundo começa.

- Quatro faixas, sempre nesta ordem: **StepBar** (56 px), **pergunta** (`am-ask`: título em 24/800 e uma linha de ajuda), **folha** (`am-board`) e **rodapé** (`am-foot`).
- A folha fica com **pelo menos metade da tela** em qualquer aparelho. Nada de painel ao lado: se não cabe no rodapé, não é deste passo.
- Rodapé: os controles do passo à esquerda e **um** botão primário à direita, com o verbo da resposta ("Está certo", "Continuar", "Salvar na galeria"). No celular o botão ocupa a largura toda, embaixo.
- O título pergunta ou manda fazer uma coisa só; a ajuda tem uma frase, sem termo técnico. Com pouca altura (até 560 px) a ajuda some.
- Voltar nunca perde nada. O que foi feito fica salvo sozinho.
- Camadas, linha do tempo, onion skin e gerar o meio **não aparecem aqui**: moram no modo avançado, no menu de três pontos.
