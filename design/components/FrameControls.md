# FrameControls

Barra em cima da Timeline: andar pelos quadros, tocar a animação e mexer no quadro atual da camada selecionada. **Uma linha só**; o que não é de todo quadro fica em **Mais**.

- **Anterior · Tocar · Próximo**: Tocar é o único botão `primary` da barra; tocando, vira Pausar. Tocar repete em loop.
- **Contador**: "Quadro 06 de 14 · 0,5 s" (`tabular-nums`; o tempo usa o fps do projeto).
- **Quadro** (`secondary`, à direita): cria um desenho vazio logo depois do atual, nessa camada, e vai para ele (o onion skin mostra o anterior).
- **Mais** (`aria-expanded`): abre uma segunda linha (`extra`) embaixo, sem tapar o palco. Fechada ao abrir o app. Todos os botões dela têm nome escrito.
  - **Duplicar** copia o desenho atual para o quadro seguinte. **Apagar** tira o quadro e puxa os seguintes; dá para desfazer.
  - **Gerar o meio** (Fase 8): o Animô desenha os quadros entre este desenho e o seguinte da mesma camada. Abre o painel com o **PairCard**. Sem um segundo desenho, o botão explica o que falta em vez de ficar apagado.
  - **Segura N quadros** (am-chip + am-stepper): quantos quadros o desenho atual fica na tela (exposição). 1 = só um quadro; 2 = "animação em dois", o ritmo clássico a 24 fps.
  - **12 / 24 fps** (Segmented): velocidade do projeto.
  - **OnionSkin**: quantos quadros vizinhos aparecem por baixo.
- **Na etapa Animar** os mesmos botões tratam de poses: **Pose** (vai 6 quadros à frente e grava a pose de lá), Apagar a pose, e o stepper vira **Próxima pose em** N quadros (muda o tempo do meio; as seguintes andam junto).
- **Na etapa Rosto** ficam só andar, tocar e o contador, com a velocidade em Mais: os quadros vêm da voz.
- **No celular** continua numa linha: o contador vira "06 de 14" e Mais fica só com o ícone (`aria-label` "Mais").
