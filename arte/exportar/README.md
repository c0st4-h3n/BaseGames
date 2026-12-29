# Exportar os modelos para o jogo

Gera tudo que está em `jogo/arte/`, e os ícones do app, a partir dos modelos em Python de `testes-visuais/` e `telas-v0/`. Nada é modelado à mão: para mudar uma peça, muda o código e gera de novo.

## Gerar

Precisa do Blender como módulo (`pip install bpy numpy pillow`, testado com bpy 5.3.1).

```bash
cd arte/exportar
python gerar_tudo.py                      # tudo, cerca de 6 minutos (os ícones são os mais demorados)
python gerar_tudo.py fazenda mapa         # só uma parte: texturas, inimigos, cenario, personagem, vaca, fazenda, maquinas, mapa, icone
```

## Conferir

```bash
python conferir.py --godot CAMINHO_DA_GODOT --pasta /tmp/conferir   # limites, cor, alfa, UV, tangente, regras do mapa, contato dos gestos e como a Godot lê
FOLHAS=/tmp/folhas python folha.py farelo                           # imagem com as poses lado a lado
python folha.py personagem --anim parado
python folha.py personagem --anim cavar --giro 60                   # um gesto; escolhe sozinho a ferramenta da mão
python folha.py fazenda --so 'Terra*,Broto*' --incl 43              # peças do Marco 1
python folha.py maquinas --so 'Besta*,Virote*' --incl 43            # máquinas, defesa, enfeites e itens
python folha.py cena --noite                                        # a cena da prova de velocidade (cenario.json)
python folha.py cena --mapa fazenda --alvo 2,1                      # o mapa jogável (fazenda.json), com a câmera olhando para x,z
```

`--pasta` é um projeto de teste descartável. Não aponte para `jogo/`.

## Arquivos

| Arquivo | O que faz |
|---|---|
| `massa.py` | Núcleo: densidade, canto arredondado, UV em cubo, corte do que não se vê, oclusão pintada |
| `glb.py` | Escreve o `.glb` |
| `texturas.py` | Massa com marca de dedo e massa seca rachada |
| `inimigos.py`, `vaca.py` | Poses por troca de malha |
| `personagem.py`, `cabelos.py`, `roupas.py` | O personagem em peças: esqueleto, gestos, o que vai na mão, 8 cabelos e 40 roupas; e `roupas.json` (o que cada uma esconde, e se é larga, passa por baixo ou se vê de costas). `conferir_personagem.py` confere |
| `cenario.py` | Peças do cenário e `cenario.json` (a prova de velocidade usa os dois: não mexer) |
| `fazenda.py` (com `obras.py`) | Peças do Marco 1: terra, brotos, colheita, caixote, mira, seta, caminho, flor leve. Em `obras.py`, o cata-vento, o toco, as fitas e as pilhas; e `obras.json` com o pino do galo |
| `maquinas.py` | Peças do Marco 2: máquinas, esteiras, defesa, itens, marcas do ataque, enfeites; e `maquinas.json` com os pontos de encaixe |
| `criacao.py` | Tacho, queijeira e tear; e `criacao.json` com os pontos de encaixe |
| `trabalho.py` | Os lugares de trabalho das três famílias: granja, leiteria e fiação; e `trabalho.json` com a parte que gira e os 4 lugares de cada uma |
| `defesas.py` | Isca, esguicho e jato; e `defesas.json` |
| `ressecados.py` | Casca, Poeira e Grandão com os 4 chapéus; e `poeira.json`, `grandao.json`. `conferir_criacao.py` confere os três |
| `casas.py` (com `casas_familia.py`), `estacoes.py` | As 16 casas, os puxadinhos das três famílias, a praça, o quarto, as árvores por estação e a terra seca; `conferir_casas.py` confere |
| `enfeites.py`, `moveis.py` | Os 57 enfeites e caminhos e os 18 móveis; e `enfeites.json` com cor de fábrica, luz e o que se mexe. `conferir_enfeites.py` confere |
| `moradores.py` (com `moradores_corpos.py` e `moradores_gestos.py`) | Os 16 vizinhos animados, um `.glb` cada, e `moradores/moradores.json` com passada, altura, pontos e, nas três famílias, `roupa`. Exporte tudo numa chamada só: duas ao mesmo tempo brigam pelo `.json`. `conferir_moradores.py` confere |
| `plantas.py`, `itens.py` | As 9 plantas novas em todas as idades, o que se colhe e os itens da esteira; `conferir_plantas.py` confere os dois |
| `mapa.py` | O mapa jogável de 32 x 24 m, `fazenda.json`. Não precisa do Blender e roda na hora |
| `icone.py` | Os quatro ícones em `jogo/icone*.png`, renderizados no Blender com o modelo cheio, não com a malha do jogo |

## Como a malha chega no jogo

- Uma superfície por peça, material `massa`, sem textura dentro do arquivo.
- Cor de vértice: cor da peça em espaço linear, já com a sombra dos cantos. O alfa diz a superfície: **1** massa fosca, **0,5** polida (olho, nariz, metal, água), **0** brilha (olho aceso, vidro). Algumas peças ficam no meio de propósito: `Terra_molhada` em **0,69** (úmida) e `Mira`, `Seta`, `Quadrado` e `Alcance` em **0,22** (fosca com um fio de luz própria, para não sumir à noite).
- UV: 1 unidade = 1 metro.
- A densidade de cada peça desce sozinha até caber no limite de triângulos.

- **Cor trocável:** modele a parte com a cor `tinge` (branco puro). Ela sai com UV2.x = 1 e o jogo multiplica pela cor escolhida.
- **Roupa das famílias:** o vestido da galinha e da vaca e o suéter da ovelha são cor trocável e saem **brancos**. A cor de fábrica é o campo `roupa` da ficha; quem mostra a malha põe `tom` com ela, ou com a cor do parente. Parente a 0,65 da altura pede o osso `cabeca` a 1,25, senão parece adulto em miniatura.

## Peças da fazenda

- **`Terra` e `Terra_molhada`:** uma por quadrado, sempre com os sulcos deitados (giro 0 ou 180 graus, nunca 90). A peça passa uns 4 cm para dentro da vizinha, e é isso que faz virar roça em vez de azulejo.
- **Altura de plantar: 0,10 m.** `Semente`, brotos e plantas nascem ali, no camalhão do meio. `conferir.py` cobra.
- **Escala das plantas do `cenario.glb` em 1 quadrado:** Milho 0,8; Milho_medio 0,9; Repolho 0,95; Abobora 0,85; Abobora_media 0,9.
- **Origem:** `Seta` na ponta de baixo; `Colhido_*`, `Moeda`, `Gota`, `Bolinha` e `Coracao` no meio; o resto no chão. `Mira` já vai de 3 a 11 cm de altura: serve na grama e em cima da terra.

## Máquinas, defesa e enfeites

- **Origem no centro do quadrado (ou do 2 x 2), no chão, frente para +Z.** O que gira vem em peça separada, com a origem no eixo: `Moinho_pas` e `Catavento_pas` giram em Z; `Irrigador_cabeca` e `Besta_topo_*` giram em Y.
- **`maquinas.json`** diz onde encaixar, em metros da Godot, a partir da origem da máquina: `Moinho.pas`, `Moinho.fumaca`, `Forno.fumaca`, `Forno.fogo`, `Irrigador.cabeca`, `Besta.topo`, `Catavento.pas`, `Lampiao_novo.luz` e `esteira.altura`.
- **Esteira:** `Esteira_reta`, `_esq` e `_dir`, três poses cada (`_0` a `_2`). As pontas são iguais em todas, na forma e no tom, e os riscos andam um terço de passo por pose. `conferir.py` compara os cantos.
- **Cerca:** um `Cerca_poste` no centro e um `Cerca_braco` para cada vizinha, girado de 90 em 90 graus. Cada braço vai do poste até a beirada (+X); a ponta é simétrica, por isso liga em L, T e cruz.
- **Besta:** `_0` armada, `_1` disparada. `Besta_topo_pedra_*` tem os reforços claros e a ponta de pedra. Os virotes têm a origem no meio e apontam para +Z.
- **`Planta_comida`** nasce na altura de plantar (0,10 m), como as outras plantas.
- **`Alcance`** tem raio 1 e a largura já conta com escala perto de 5.

## Famílias, trabalho e obra

- **Puxadinhos:** `Casa_<id>_mais_1`, `_2` e `_3` têm a mesma origem e o mesmo giro de `Casa_<id>` e se somam: com três parentes desenham-se os quatro. Usam a mesma cor trocável da parede.
- **`trabalho.json`:** por lugar, onde encaixa a parte solta (`prato`, `batedeira`, `roda`), em que eixo ela gira (`gira`: x, y ou z), `pronto`, `fumaca`, `luz` e `lugares`: quatro pares `onde` e `giro` (radianos, 0 olha para +Z), a dona primeiro. Os parentes foram conferidos com 0,86 do tamanho.
- **Cata-vento:** `Catavento_galo` vai no ponto `galo` de `obras.json`. No giro 0 a seta aponta para +Z (para baixo no mapa); para apontar para a direção `d`, `rotation.y = atan2(d.x, d.z)`. O poste fica no giro 0, senão o N deixa de ser o norte do mapa.
- **Fitas:** `Fita` serve em `Arvore`, `Ipe` e `Mangueira`, em qualquer estação; `Fita_Tronco_caido` e `Fita_Rochedo` são só deles. Sempre no mesmo lugar, giro e escala da peça marcada.

## Ressecados

Os dois têm `andar` e `cair`; o Torrão tem `bater`; o Farelo tem `comer` e `cheio_0` a `cheio_5`, indo embora de barriga cheia, para tocar mais devagar que `andar`.

No Torrão, as sobrancelhas são achatadas contra a cabeça (`encostar`), porque soltas apareciam por trás como lascas pretas, e a rachadura é casada entre os lados do UV em cubo (`casar_fendas`), porque a emenda cortava a fenda em triângulos escuros.

## Gestos

Tocam uma vez. O contato é sempre na **pose 2**, contando de 0, e o essencial cabe nas poses 0 a 3, porque quem anda corta o gesto a partir da 4.

| Gesto | Poses | Na mão | Pose 2 |
|---|---|---|---|
| `cavar` | 6 | `Enxada` | a lâmina bate no chão, 0,7 m na frente |
| `plantar` | 5 | `Saquinho` | a mão livre aperta a terra, 0,7 a 0,8 m na frente |
| `regar` | 6 | `Regador` | começa a sair água (até a 4), do bico a 0,54 m na frente, 0,14 m para a esquerda e 0,95 m de altura |
| `colher` | 6 | nada | arranca; nas poses 4 e 5 as mãos seguram algo a uns 2 m de altura |
| `comemorar` | 10 | nada | no alto do primeiro pulinho |
| `cortar` | 7 | `Machado` ou `Picareta` | a lâmina bate de 0,65 (picareta) a 0,73 m (machado) na frente e de 0,3 a 0,4 m do chão; armado na 0 e na 1, presa na 3 e na 4 |

**O chapéu não pode subir mais de 3 cm:** o cabelo embaixo dele é cortado, e o buraco aparece.

## Cuidado ao importar o personagem

A Godot reamostra animação a 30 por segundo, e 12 poses não cabem certinho nisso: a pose `n` pode trocar até 1/60 s fora da hora. Duas saídas: ler sempre no **meio** da pose, `(n + 0,5) / 12`, ou importar com `animation/fps=12`, que dá uma chave por pose. O laço também não vem no `.glb`: ligue na importação ou no código.
