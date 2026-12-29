# Lugar vivo: o que pesquisei e o que escolhi

**Cor por cópia num lote.** O MultiMesh não aceita `instance uniform` por cópia, só por nó. Usa-se `use_custom_data`, ligado antes de
`instance_count`, e o shader lê `INSTANCE_CUSTOM`. Guardo a cor em rgb e, no alfa, 0 = sem cor, 1 = pintada, 2 = pintada com a janela
apagada. A malha solta (prévia, tela) usa o mesmo shader com o uniform `tom`.
https://docs.godotengine.org/en/4.8/classes/class_multimesh.html

**Por que não um nó por obra com `instance uniform`.** Cada nó reserva 16 posições num buffer global; com o tamanho comum (65536) cabem
4096 nós, e cada nó é um desenho. Com 200 obras isso estoura a meta de desenhos antes de estourar o buffer.
https://raw.githubusercontent.com/godotengine/godot/4.8-stable/servers/rendering/renderer_rd/storage_rd/material_storage.cpp
https://forum.godotengine.org/t/how-to-properly-utilize-unique-shader-data-across-10k-ish-sprites/131081

**Luzes no Mobile.** 8 OmniLight por malha e 256 na vista. O brilho da janela é da malha (não custa luz); as 8 luzes de verdade vão para
os lugares mais perto da câmera; a que troca de dono apaga em 0,2 s, muda de lugar e acende de novo.
https://docs.godotengine.org/en/4.8/tutorials/3d/lights_and_shadows.html
https://forum.godotengine.org/t/glitching-lights-with-godot-3d/149006

**Virada em poses.** A animação por troca de peças (replacement) muda a peça inteira a cada foto, em vez de derreter uma na outra. Daí
a grama em 8 cores seguidas e as copas pulando por turmas, com esticar e amassar. Nada de esmaecer.
https://vimeo.com/24076139

**Onda da terra que revive.** A pose é um uniform global: a onda anda no shader e nenhum lote é refeito por quadro. A montagem é feita
antes, em fatias, com a terra ainda seca na tela.

**Achado próprio: o contador da Godot conta menos.** Numa malha com LOD, o contador de primitivas não multiplica pelas cópias do
MultiMesh. Prova: a mesma imagem, pixel a pixel, deu 14,8 mil a menos só por anexar os LODs. Por isso `testes/foto_lugar.gd` mede dos
dois jeitos: `triangulos` (o contador) e `de verdade` (malha vezes cópias na vista).

**LOD.** Entra quando `erro * lod_bias / largura da vista <= mesh_lod_threshold / largura da janela`. `Ambiente` acerta o limite pela
janela, para 1600 e 2400 de largura simplificarem igual. Casas e enfeites ficam inteiros: olhando de perto, perdiam a pinta e a pétala.

**Não deu para confirmar.** Como o limite de 8 luzes conta num MultiMesh grande (na dúvida, os pedaços são pequenos). Uma fonte
específica sobre virada de estação em stop motion. O custo num celular de verdade: tudo aqui foi medido sem placa de vídeo.
