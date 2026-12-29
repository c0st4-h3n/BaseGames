# Pesquisa: criação, máquinas, defesas e Ressecados novos

## Troca de malha
- **Um modelo inteiro por pose**, como os bonecos trocados à mão dos Puppetoons (um boneco esculpido por posição, em vez de um boneco articulado). É o que Farelo, Torrão e a vaca já fazem, e combina com 12 poses por segundo. Não achei número oficial de peças por passo; os ciclos daqui têm 4, 6 ou 8.
  <https://en.wikipedia.org/wiki/Puppetoons>, <https://cartoonresearch.com/?p=7341>
- **Poses fortes no lugar de poses no meio.** Todo golpe tem antecipação, topo parado, impacto amassado e volta. No impacto o Grandão tem menos de 70 % da altura de quando ergue os braços, e o teste cobra isso.
- **Mesma densidade nas poses vivas de um ciclo**, para a superfície não piscar. Só as poses de quebrar e cair têm densidade própria.

## Silhueta de inimigo fofo
- *Tempest Tower*: contraste de valor com o chão, um traço marcante exagerado mesmo no bicho pequeno, e cuidado com furos repetidos, que em bando incomodam. Por isso as rachaduras são finas e poucas, e os olhos são a única coisa acesa.
  <https://unity.com/blog/half-past-yellow-creating-enemy-visuals-tempest-tower>
- **Um papel por formato**, lido num olhar: Casca é bola (rola), Poeira é asa (voa), Grandão é montanha de punhos (quebra).
  <https://gamedeveloper.com/design/optimizing-tower-defense-for-focus-and-thinking---defender-s-quest>, <https://bugnet.io/blog/how-to-design-a-readable-enemy-design>
- **Estado fraco muda a silhueta e a superfície**: sem a casca, o Casca vira um magrelo de cueca, quase sem rachadura.
- **Rabugento, não assustador**: sobrancelha grossa, bigode de avô, olho apagado em X com cara de tonto, e o tombo termina em piada (a cueca de bandeira, o chapéu no monte).

## Custo por pose
- **Desenhar custa pouco, guardar custa mais.** Um `MultiMesh` por pose desenha o bando inteiro com uma chamada por pose usada; o peso fica no arquivo e na memória de vídeo.
  <https://docs.godotengine.org/en/4.7/tutorials/performance/optimizing_3d_performance.html>
- Vértice enxuto e índice bem ordenado contam em celular; o núcleo `glb.py` já junta vértices iguais.
  <https://developer.android.com/games/optimize/vertex-data-management>
- Olhos, bochechas, pregas e fios viraram gomos só de frente (6 a 9 triângulos, em vez de 30 de uma bola fechada). Foi o que coube a lã da ovelha em 1.200.
- Medido: de 61 a 77 bytes por triângulo no `.glb` (e pouco mais da metade disso depois de importado). Bicho de 16 poses com 1.200 triângulos dá uns 1,4 MB.

## O que não deu para confirmar
- Quanto a compressão de atributos da Godot economiza de verdade. Só achei relato de fórum ("pode reduzir à metade", sem valer para a cor).
  <https://forum.godotengine.org/t/is-array-color-stored-as-floats-or-bytes-in-godot-4-x/142528>
- O custo num celular de verdade. Aqui só há renderizador por software, então a conta é por triângulo e por KB.
