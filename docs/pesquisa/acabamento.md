# Acabamento: silhueta atrás das casas, álbum e enfeite de estação

## A silhueta (Godot 4.8, renderizador Mobile)
- **Stencil no próprio shader `spatial`**: existe desde a 4.5 e ainda é "experimental". Quem só escreve continua na passada opaca, depois das outras peças opacas; quem lê vai para a transparente. A documentação do material pronto diz que quem escreve também vai para a transparente: no código da 4.8 (Mobile), shader próprio que só escreve não vai.
  https://docs.godotengine.org/en/4.8/tutorials/shaders/shader_reference/spatial_shader.html
  https://docs.godotengine.org/en/4.8/tutorials/3d/standard_material_3d.html
  https://raw.githubusercontent.com/godotengine/godot/4.8-stable/servers/rendering/renderer_rd/forward_mobile/render_forward_mobile.cpp
- **`depth_test_inverted`**: só pinta onde já há alguma coisa na frente. Com a marca do stencil diferente de 1, nunca pinta onde o corpo aparece.
- **Quem pinta deixa a marca**: braço na frente do tronco não escurece duas vezes, e a beirada (o corpo engordado pela normal, desenhado depois) só sobra para fora.
- **Quem decide é a conta, não a tela**: oito pontos do corpo, um risco de cada um até a câmera, contra a malha simples das peças grandes em volta. Acende com metade escondida, apaga com menos de um terço. Assim capim, planta, cerca e balão nunca acendem, e fora disso o custo é zero. 0,05 ms por pose com 218 obras.
- **Não usei a textura de profundidade**: no Mobile ela parte a passada em duas e obriga a GPU em blocos a guardar e ler a tela de novo.
- **Memória**: a profundidade do Mobile já vem com 8 bits de stencil (`D24S8` ou `D32S8`). Não ocupa nada a mais.
- **Primeira vez**: programa de vídeo de material posto por cima não é compilado antes da hora. A silhueta é desenhada sem cor nas primeiras 24 poses, ao abrir o jogo.
  https://docs.godotengine.org/en/4.8/tutorials/performance/pipeline_compilations.html
- **O contador engana**: "desenhos" da Godot no Mobile conta objetos, não passadas; os triângulos do que vai por cima aparecem também na conta da sombra, onde não são desenhados. Medi contando os nós: 12 desenhos a mais, só enquanto está escondida.

## Álbum e enfeite de estação
- **Foto de cada roupa** (`interface/fotos/<id>.png`): roupa vazia mostra o avesso, que no jogo não se desenha; a foto usa a mesma massa com `cull_disabled`. A gola da camisa xadrez e da listrada tem triângulos soltos que a cabeça esconde: na foto eles saem.
- **Roupa nova na tabela pede foto nova**: `testes/telas_vila.gd` falha e diz o comando.
- **Página grande chega aos poucos**: 18 figurinhas no primeiro quadro (9 ms) e 4 por quadro depois, como os cartões de construir.

## Tropeços
- Quina dura na malha abre fresta na beirada engordada (a sola do sapato). Engordar menos perto do chão resolve.
- Branco sem luz sai cinza, porque a exposição (AgX) baixa tudo. As cores do dia passam de 1.
- **Peça desenhada pela primeira vez sai escura, sem o sol** (já estava em `casa_dentro.md`). A Godot compila um programa por material, feitio de malha e quantidade de luzes em volta (nenhuma, uma, várias), só na hora de desenhar. O balão tem um feitio só dele: com o material novo, o primeiro de todos sai cinza por 3 quadros (antes, 2), num computador sem placa de vídeo.
- **Aquecer o balão antes não vale o risco.** Desenhar escondido um grão de cada feitio, com cada quantidade de luzes, fez o balão nascer claro, mas o jogo passou a travar ao fechar (4 em 4 vezes, a thread principal esperando para sempre). Sem as luzes não trava, e também não adianta. Foi retirado.
  https://raw.githubusercontent.com/godotengine/godot/4.8-stable/servers/rendering/renderer_rd/forward_mobile/render_forward_mobile.cpp (`pipeline_specialization`)

## Não confirmado
- Se comparar a profundidade ao contrário desliga o descarte rápido do Adreno (LRZ) ou da Mali. Não achei fonte direta. Por isso ela só existe enquanto precisa, e numa área do tamanho da pessoa.
  https://docs.mesa3d.org/drivers/freedreno/hw/lrz.html
- Defeito de stencil no Android com a 4.8: procurei e não achei relato. Aqui só há Vulkan por software; falta ver num celular.
