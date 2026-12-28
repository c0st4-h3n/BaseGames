# Exportar os modelos para o jogo

Gera tudo que está em `jogo/arte/` a partir dos modelos em Python de `testes-visuais/` e `telas-v0/`. Nada é modelado à mão: para mudar uma peça, muda o código e gera de novo.

## Gerar

Precisa do Blender como módulo (`pip install bpy numpy pillow`, testado com bpy 5.3.1).

```bash
cd arte/exportar
python gerar_tudo.py                      # tudo, cerca de 1 minuto e meio
python gerar_tudo.py texturas cenario     # só uma parte: texturas, inimigos, cenario, personagem, vaca
```

## Conferir

```bash
python conferir.py --godot CAMINHO_DA_GODOT --pasta /tmp/conferir   # limites, cor, alfa, UV, tangente e como a Godot lê
FOLHAS=/tmp/folhas python folha.py farelo                           # imagem com as poses lado a lado
python folha.py personagem --anim parado
python folha.py cena --noite                                        # a cena inteira, a partir do cenario.json
```

`--pasta` é um projeto de teste descartável. Não aponte para `jogo/`.

## Arquivos

| Arquivo | O que faz |
|---|---|
| `massa.py` | Núcleo: densidade, canto arredondado, UV em cubo, corte do que não se vê, oclusão pintada |
| `glb.py` | Escreve o `.glb` |
| `texturas.py` | Massa com marca de dedo e massa seca rachada |
| `inimigos.py`, `vaca.py` | Poses por troca de malha |
| `personagem.py` | Esqueleto, `parado` e `andar` |
| `cenario.py` | Peças do cenário e `cenario.json` |

## Como a malha chega no jogo

- Uma superfície por peça, material `massa`, sem textura dentro do arquivo.
- Cor de vértice: cor da peça em espaço linear, já com a sombra dos cantos. O alfa diz a superfície: **1** massa fosca, **0,5** polida (olho, nariz, metal, água), **0** brilha (olho aceso, vidro).
- UV: 1 unidade = 1 metro.
- A densidade de cada peça desce sozinha até caber no limite de triângulos.

## Cuidado ao importar o personagem

A Godot reamostra animação a 30 por segundo, e 12 poses não cabem certinho nisso: a pose `n` pode trocar até 1/60 s fora da hora. Duas saídas: ler sempre no **meio** da pose, `(n + 0,5) / 12`, ou importar com `animation/fps=12`, que dá uma chave por pose. O laço também não vem no `.glb`: ligue na importação ou no código.
