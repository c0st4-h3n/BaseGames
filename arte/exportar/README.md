# Exportar os modelos para o jogo

Gera tudo que está em `jogo/arte/` a partir dos modelos em Python de `testes-visuais/` e `telas-v0/`. Nada é modelado à mão: para mudar uma peça, muda o código e gera de novo.

## Gerar

Precisa do Blender como módulo (`pip install bpy numpy pillow`, testado com bpy 5.3.1).

```bash
cd arte/exportar
python gerar_tudo.py                      # tudo, cerca de 2 minutos
python gerar_tudo.py fazenda mapa         # só uma parte: texturas, inimigos, cenario, personagem, vaca, fazenda, mapa
```

## Conferir

```bash
python conferir.py --godot CAMINHO_DA_GODOT --pasta /tmp/conferir   # limites, cor, alfa, UV, tangente, regras do mapa, contato dos gestos e como a Godot lê
FOLHAS=/tmp/folhas python folha.py farelo                           # imagem com as poses lado a lado
python folha.py personagem --anim parado
python folha.py personagem --anim cavar --giro 60                   # um gesto; escolhe sozinho a ferramenta da mão
python folha.py fazenda --so 'Terra*,Broto*' --incl 43              # peças do Marco 1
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
| `personagem.py` | Esqueleto, `parado`, `andar`, os gestos e o que vai na mão |
| `cenario.py` | Peças do cenário e `cenario.json` (a prova de velocidade usa os dois: não mexer) |
| `fazenda.py` | Peças do Marco 1: terra, brotos, colheita, caixote, mira, seta, caminho, flor leve |
| `mapa.py` | O mapa jogável de 32 x 24 m, `fazenda.json`. Não precisa do Blender e roda na hora |

## Como a malha chega no jogo

- Uma superfície por peça, material `massa`, sem textura dentro do arquivo.
- Cor de vértice: cor da peça em espaço linear, já com a sombra dos cantos. O alfa diz a superfície: **1** massa fosca, **0,5** polida (olho, nariz, metal, água), **0** brilha (olho aceso, vidro). Três peças ficam no meio de propósito: `Terra_molhada` em **0,69** (úmida) e `Mira` e `Seta` em **0,22** (fosca com um fio de luz própria, para não sumir à noite).
- UV: 1 unidade = 1 metro.
- A densidade de cada peça desce sozinha até caber no limite de triângulos.

## Peças da fazenda

- **`Terra` e `Terra_molhada`:** uma por quadrado, sempre com os sulcos deitados (giro 0 ou 180 graus, nunca 90). A peça passa uns 4 cm para dentro da vizinha, e é isso que faz virar roça em vez de azulejo.
- **Altura de plantar: 0,10 m.** `Semente`, brotos e plantas nascem ali, no camalhão do meio. `conferir.py` cobra.
- **Escala das plantas do `cenario.glb` em 1 quadrado:** Milho 0,8; Milho_medio 0,9; Repolho 0,95; Abobora 0,85; Abobora_media 0,9.
- **Origem:** `Seta` na ponta de baixo; `Colhido_*`, `Moeda`, `Gota`, `Bolinha` e `Coracao` no meio; o resto no chão. `Mira` já vai de 3 a 11 cm de altura: serve na grama e em cima da terra.

## Gestos

Tocam uma vez. O contato é sempre na **pose 2**, contando de 0, e o essencial cabe nas poses 0 a 3, porque quem anda corta o gesto a partir da 4.

| Gesto | Poses | Na mão | Pose 2 |
|---|---|---|---|
| `cavar` | 6 | `Enxada` | a lâmina bate no chão, 0,7 m na frente |
| `plantar` | 5 | `Saquinho` | a mão livre aperta a terra, 0,7 a 0,8 m na frente |
| `regar` | 6 | `Regador` | começa a sair água (até a 4), do bico a 0,54 m na frente, 0,14 m para a esquerda e 0,95 m de altura |
| `colher` | 6 | nada | arranca; nas poses 4 e 5 as mãos seguram algo a uns 2 m de altura |
| `comemorar` | 10 | nada | no alto do primeiro pulinho |

**O chapéu não pode subir mais de 3 cm:** o cabelo embaixo dele é cortado, e o buraco aparece.

## Cuidado ao importar o personagem

A Godot reamostra animação a 30 por segundo, e 12 poses não cabem certinho nisso: a pose `n` pode trocar até 1/60 s fora da hora. Duas saídas: ler sempre no **meio** da pose, `(n + 0,5) / 12`, ou importar com `animation/fps=12`, que dá uma chave por pose. O laço também não vem no `.glb`: ligue na importação ou no código.
