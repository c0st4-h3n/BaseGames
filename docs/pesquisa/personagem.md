# Personagem montável: o que pesquisei e o que escolhi

## Trocar roupa
- **Escolhi**: um esqueleto só e uma malha por vaga (cabeça, tronco, pernas, pés, extra). Trocar de roupa troca a malha da vaga, não cria nó. É o caminho que recomendam no fórum da Godot.
  https://forum.godotengine.org/t/making-npcs-with-interchangeable-clothes-and-heads/145616
  https://forum.godotengine.org/t/3d-rpg-clothing-and-inventory-system-using-godot-4-and-blender/114842
- As malhas de `roupas.glb` são amarradas por **nome de osso**, então servem no esqueleto de `personagem.glb`.
- Desde a 4.6 o `MeshInstance3D.skeleton` nasce vazio: quem cria a malha por código tem que apontar para o esqueleto.
  https://docs.godotengine.org/en/4.8/classes/class_meshinstance3d.html

## Pele que não fura
- **Escolhi**: corpo cortado em pedaços, e cada roupa diz quais esconde (`esconde`, em `jogo/arte/roupas.json`). Quem faz roupa para jogo aconselha o mesmo: pele debaixo do pano não deve existir.
  https://polycount.com/discussion/231774/can-a-model-have-multiple-clothing-without-clipping
  https://ss3d.gitbook.io/art-guide/3d/rigging/rig-formatting/body-clipping
- Onde a pele fica à vista (mão, canela), o pano tem folga, medida em todas as poses por `conferir_personagem.py`.

- Saia não se prende em osso de perna sem virar do avesso. **Escolhi** a troca de peça do stop motion ("replacement"): de pé é uma roda na cintura, agachado o jogo troca pela malha `_sentada`.

## Cor
- **Escolhi**: parâmetro de instância `tom` no `massa.gdshader`, multiplicado só onde UV2.x = 1. Um material para todo mundo, cor diferente por malha.
  https://docs.godotengine.org/en/4.8/tutorials/shaders/shader_reference/shading_language.html
  https://godotengine.org/article/godot-40-gets-global-and-instance-shader-uniforms
- Limites da documentação: até 16 por shader e sem textura. Em `MultiMesh` o valor vale para o nó inteiro.

## Tipos de corpo
- **Escolhi**: escala de osso (sem malha nova), aplicada depois de cada pose. O primeiro fórum lá de cima também indica isso para variar o corpo.

## Cabelo de massa
- Poucas bolotas grandes por cima de uma touca, em vez de fio, e só a casca de fora de cada uma: o triângulo que ia para dentro vai para o contorno. Com chapéu, versão própria, amassada. Foi decisão no olho: a única fonte que achei é vídeo, e só li a página dele.
  https://animateclay.com/how-to-sculpt-hair-for-stop-motion-characters

## O que não deu para confirmar
- Se o renderizador Mobile tem limite próprio (menor) para parâmetro de instância.
- Custo real no celular de várias malhas por personagem: aqui só contei desenhos.
