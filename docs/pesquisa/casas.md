# Casas, praça, estações e mapa grande: o que a pesquisa mudou

Pesquisa feita em dezembro de 2026, antes de modelar.

## Desenho em lote (MultiMesh)
- A Godot 4.8 não recorta instância por instância: um lote aparece ou some inteiro. Por isso o mapa é dividido em pedaços de 8 × 12 m, alinhados às terras. <https://docs.godotengine.org/en/4.8/tutorials/performance/using_multimesh.html>
- `visible_instance_count` corta o fim do lote sem refazer nada. As flores do chão são embaralhadas de um jeito fixo e a estação só muda esse número (100%, 75%, 35%, 12%).
- Muito capim lento costuma ser pixel desenhado em cima de pixel, não contagem de triângulo. Por isso tufo e flor são poucos, opacos e sem sombra. <https://forum.godotengine.org/t/multimesh-has-terrible-performance-with-high-instance-count/143962>
- Nas notas da 4.8 não achei novidade de MultiMesh nem de sombra para o Mobile. <https://godotengine.org/article/dev-snapshot-godot-4-8-beta-1/>

## Estações
- Dorfromantik usa a cor do vértice como máscara e uma paleta por bioma. Aqui a cor do chão guarda só claro e escuro, e a grama é um número do material: trocar de estação não refaz malha. <https://80.lv/articles/how-dorfromantik-expands-its-cozy-world-through-minimalist-design>
- As árvores têm o mesmo tronco nas quatro estações e a copa muda de forma, não só de cor: flor, fruta, folha caindo, galho com pouca folha.
- Ipê floresce na seca, sem folha, e o roxo abre a temporada em maio e junho. Então: inverno rosa e pelado; o amarelo ficou na primavera, como já era no jogo. <https://www.correiobraziliense.com.br/cidades-df/2024/05/amp/6865715-ipes-roxos-abrem-a-temporada-da-arvore-simbolo-da-cidade-enfeitando-as-vias.html> <https://www.ufmg.br/mhnjb/ipe-branco/>
- Laika faz um roteiro de cor por cena. Cada estação aqui tem uma cor dominante só. <https://www.cartoonbrew.com/how-to/how-they-did-it-missing-link-production-designer-nelson-lowry-on-the-complexities-of-hybrid-production-184010.html>

## Mapa que cresce
- Ghost of Tsushima dá um marco por região, visto de longe. Cada terra tem um só: lago com ponte, pasto com fardos, mata, praça, poças, barranco, pedreira, nascente. <https://gamedeveloper.com/design/a-taxonomy-of-weenies-the-landmarks-that-define-i-ghost-of-tsushima-i->
- Kevin Lynch: caminho, borda, bairro, nó e marco. A borda é a peça principal: a grama é um rolinho de massa que avança em gomos por cima do chão rachado.
- O chão seco fica um dedo mais baixo e escurece junto da grama, então a ilha verde parece posta por cima do mundo seco.

## Casas
- Silhueta antes de detalhe: na câmera do jogo a casa tem uns 200 pixels. O ofício está no telhado e na forma (domo de pelo, vitória-régia, casco), não em placa pequena.
- Parede principal quase branca, com máscara em UV2, para a pessoa escolher a cor.

## Não deu para confirmar
- Trocar `mesh` de um MultiMesh já em cena não está descrito na documentação. Funciona aqui, e `Lotes.trocar` já fazia isso.
- Não achei tabela oficial de cores por estação de Animal Crossing nem de estúdio de stop motion: as cores vieram de `calendario.json` e do olho.
- Tempo de quadro no celular: aqui só há placa de vídeo simulada. Contei desenhos e triângulos.
