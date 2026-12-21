# FrameControls

Barra em cima da Timeline: andar pelos quadros, tocar a animação e mexer no quadro atual da camada selecionada.

- **Anterior · Tocar · Próximo**: Tocar é o único botão `primary` da barra; tocando, vira Pausar. Tocar repete em loop.
- **Contador**: "Quadro 06 de 14 · 0,5 s" (`tabular-nums`; o tempo usa o fps do projeto).
- **Quadro novo**: cria um desenho vazio logo depois do atual, nessa camada, e vai para ele (o onion skin mostra o anterior). **Duplicar** copia o desenho atual para o quadro seguinte. **Apagar** tira o quadro e puxa os seguintes; dá para desfazer.
- **Segura N quadros** (am-chip + am-stepper, como o OnionSkin): quantos quadros o desenho atual fica na tela (exposição). 1 = só um quadro; 2 = "animação em dois", o ritmo clássico a 24 fps.
- **12 / 24 fps** (Segmented): velocidade do projeto.
- Quebra em duas linhas quando falta espaço; no celular fica em cima da Timeline, rolando junto.
