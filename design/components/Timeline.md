# Timeline

Linha do tempo em trilhas, uma por camada de desenho (e, na Fase 6, Boca e Voz). Cada camada tem os próprios quadros.

- Fila de cima (`is-head`): o número de cada quadro. Tocar ou arrastar nela escolhe o quadro (o palco mostra na hora); o atual fica em `ink` com número em `paper`.
- **Desenho** (`is-key`, `keyframe` + `on-accent`): começo de um desenho. O número aparece.
- **Segurando** (`is-hold`): o desenho anterior continua aparecendo nesse quadro (exposição 2, 3…). Borda `keyframe` e um fio de 2 px ligando ao quadro anterior; sem número.
- **Gerado** (`is-gen`, `frame-generated`, borda `frame-generated-line`): criado pela interpolação (Fase 8). Editar promove a desenho.
- **Vazio** (`surface`, borda `line`): nada nessa camada nesse quadro. Desenhar num vazio cria um desenho novo ali.
- **Atual**: anel de 2 px em `ink` na célula de desenho; nas células segurando ou vazias da coluna atual, contorno interno de 1 px (`is-col`). Nunca usa cor, para funcionar sobre todos os estados.
- **Trilha selecionada** (`is-selected`): o rótulo ganha `surface-hover`, a marca de 3 px em `accent` e o nome em `accent-text`, como o LayerRow. Tocar no rótulo seleciona a camada.
- Células de `size-frame-cell` (28 px) com 2 px de gap e raio `radius-xs`; números `tabular-nums`. Com muitos quadros a linha rola na horizontal (`am-timeline-scroll`) e os rótulos ficam presos à esquerda.
- Leitor de tela: cada célula diz "Quadro 6, quadro-chave" / "segurando o anterior" / "vazio".
- Trilha Boca: blocos com a letra do formato (A, E, O, U, M, F, L, X); "repouso" em borda tracejada. Arrastar a borda de um bloco ajusta a duração.
- **Trilha Esqueleto** (Fase 5): a primeira, quando existe um esqueleto. Pose gravada é `is-key`, o meio é `is-gen`, depois da última pose segura. Mexer num quadro do meio grava uma pose ali.
- A legenda aparece até o usuário ter feito 3 animações; depois some.
