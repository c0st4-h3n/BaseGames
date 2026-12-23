# Timeline

Linha do tempo em trilhas, uma por camada de desenho, mais Esqueleto, Boca, Expressão e Voz. Cada camada tem os próprios quadros.

- Fila de cima (`is-head`): o número de cada quadro. Tocar ou arrastar nela escolhe o quadro (o palco mostra na hora); o atual fica em `ink` com número em `paper`.
- **Desenho** (`is-key`, `keyframe` + `on-accent`): começo de um desenho. O número aparece.
- **Segurando** (`is-hold`): o desenho anterior continua aparecendo nesse quadro (exposição 2, 3…). Borda `keyframe` e um fio de 2 px ligando ao quadro anterior; sem número.
- **Gerado** (`is-gen`, `frame-generated`, borda `frame-generated-line`): criado por **Gerar o meio** (entre dois desenhos) ou entre duas poses. Riscar, pintar ou mover um gerado promove a desenho (`is-key`); gerar de novo troca só os que continuam gerados.
- **Vazio** (`surface`, borda `line`): nada nessa camada nesse quadro. Desenhar num vazio cria um desenho novo ali.
- **Atual**: anel de 2 px em `ink` na célula de desenho; nas células segurando ou vazias da coluna atual, contorno interno de 1 px (`is-col`). Nunca usa cor, para funcionar sobre todos os estados.
- **Trilha selecionada** (`is-selected`): o rótulo ganha `surface-hover`, a marca de 3 px em `accent` e o nome em `accent-text`, como o LayerRow. Tocar no rótulo seleciona a camada.
- Células de `size-frame-cell` (28 px) com 2 px de gap e raio `radius-xs`; números `tabular-nums`. Com muitos quadros a linha rola na horizontal (`am-timeline-scroll`) e os rótulos ficam presos à esquerda.
- Leitor de tela: cada célula diz "Quadro 6, quadro-chave" / "segurando o anterior" / "vazio".
- **Trilha Boca** (Fase 6): blocos com a letra do formato (A, E, O, U, M, F, L); o repouso (X) tem borda tracejada e, se couber, o nome escrito.
- **Trilha Expressão**: blocos com o nome (Feliz, Triste…). O rosto neutro é um vão tracejado sem nome (`is-gap`); tocar ali abre um trecho para escolher.
- **Trilha Voz** (`am-wave`): o volume da gravação em `ink-muted`, na altura da célula. Fica logo abaixo dos números quando há camadas (para posar e desenhar no tempo da fala) e embaixo de Boca e Expressão na etapa Rosto.
- **Bloco escolhido** (`is-selected`): anel de 2 px em `ink` e uma alça (`am-grip`) em cada ponta. Arrastar a alça muda onde o som começa ou termina, e o vizinho cede o espaço. O painel tem os mesmos ajustes em botões, para quem não consegue arrastar.
- **Boca que falta desenhar** (`is-doubt`): `warning` e "?" depois da letra. O palco usa a mais parecida até alguém desenhar.
- **Trilha Esqueleto** (Fase 5): acima das camadas, quando existe um esqueleto. Pose gravada é `is-key`, o meio é `is-gen`, depois da última pose segura. Mexer num quadro do meio grava uma pose ali.
- A legenda das cores é documentação: no app ela não aparece, para a linha do tempo não tomar o lugar do palco.
