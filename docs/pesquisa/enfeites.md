# Pesquisa: enfeites, caminhos e móveis

## O que escolhi e por quê
- **Caminho, cerca, luz e flor primeiro.** Nos guias de decorar fazenda, eles separam as áreas e fazem o resto parecer pensado. Por isso os caminhos se encostam sem degrau e a cerca viva e a cerquinha ligam sozinhas.
- **O resto é quintal brasileiro**: planta em vaso, horta, pomar e canto de sentar. A espada-de-são-jorge virou a planta da sala; a samambaia, a jabuticabeira, a bananeira e o ipê ficam lá fora.
- **Cada peça tem uma graça pequena** (gato no banco, pinguim na geladeira, passarinho no ninho da estátua). É isso que aparece no segundo olhar, sem custar outra malha.
- **A cor vem do jogo**: a malha marca em UV2.x = 1 só a parte que troca. Assim um lote inteiro serve para todas as cores.

## Cor por instância no MultiMesh
- `use_colors` multiplica a cor de vértice da peça toda (e o alfa, que aqui diz o que brilha). Para pintar só uma parte, serve o dado próprio: `use_custom_data` + `INSTANCE_CUSTOM` no shader.
- Os dois só podem mudar com `instance_count` em 0. No Forward+ e no Mobile cada componente usa 32 bits: são 16 bytes a mais por instância, em cima dos 48 da posição (conta minha).
- O lote tem uma caixa só (AABB): é desenhado inteiro ou nada, e divide o limite de luzes por objeto. Vale separar por região.
- `instance uniform` vale para o nó, não para cada instância do MultiMesh.
- Fonte: https://docs.godotengine.org/en/stable/classes/class_multimesh.html
- Instanciamento automático: a documentação da 4.6 dizia que era só no Forward+; a da 4.8 não repete a ressalva. O MultiMesh continua sendo o caminho seguro.
  https://docs.godotengine.org/en/4.8/tutorials/performance/optimizing_3d_performance.html
  https://forum.godotengine.org/t/multimesh-vs-renderingserver-meshinstances-for-an-extremely-high-number-of-instances/143319

## Decorar fazenda
- https://gamerant.com/stardew-valley-farm-layout-tips-guide/
- https://forums.stardewvalley.net/threads/needed-decorations-for-a-farm.37916/latest
- https://buzzaria.pages.dev/posts/stardew-valley-best-tips-for-your-farm-decoration
- Móveis mais queridos em Animal Crossing no Japão (só móveis, não fala de quintal):
  https://animalcrossingworld.com/2021/05/these-are-japans-favorite-animal-crossing-villagers-furniture-and-events-famitsu-poll/

## Quintal brasileiro
- Quintal = horta, pomar e convívio: https://doaj.org/article/ff2f691de13b4ca4a898f8ecdd4fe891 e
  https://www.alice.cnptia.embrapa.br/alice/bitstream/doc/969200/1/RBAQuintais2013.pdf
- Espada-de-são-jorge em vaso de barro na entrada:
  https://catracalivre.com.br/noticias/a-planta-que-antes-era-esquecida-no-quintal-hoje-protege-a-entrada-em-um-vaso-de-barro/
- Samambaia e companhia: https://www.quintoandar.com.br/guias/?p=448757

## Não confirmei
- Não achei contagem dos enfeites externos mais usados em jogo nenhum: a ordem acima vem de guias, não de números.
- Não achei medição de MultiMesh com cor por instância em Mali ou Adreno. Precisa medir no aparelho.
- Rede, fogão a lenha, cadeira de balanço e jabuticabeira como marcas de quintal: conhecimento comum, sem fonte.
