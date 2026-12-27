# Testes de estilo visual

A mesma cena em 5 estilos, modelada no Blender 5.3 por script. Todas têm personagem principal, animal (vaca), plantação (milho, repolho, abóbora) e ambiente. A máquina com esteira e a torre com besta estão ali para mostrar como a automação e a defesa ficam em cada estilo.

| Estilo | O que define | Ponto forte | Cuidado |
|---|---|---|---|
| 1. Low poly | Faces retas, cor por face, sol baixo | Rápido de produzir | Muito usado, precisa de direção de arte para se destacar |
| 2. Cartoon com contorno | Luz em dois tons e linha escura | Leitura ótima com a tela cheia | O contorno dá trabalho extra em cada modelo |
| 3. Voxel | Tudo em cubinhos de 8 cm | Combina com construir e customizar | Lembra Minecraft, e o rosto tem pouca expressão |
| 4. Massinha | Formas gordinhas, luz suave, desfoque de miniatura | O mais fofo, cria apego | Depende de luz bem feita, a mais difícil de repetir em tempo real |
| 5. Pixel 3D | 3D em 480x270 com contorno de 1 pixel e paleta limitada | O mais perto do Stardew Valley | Movimento e giro de câmera precisam de cuidado para o pixel não tremer |

- `imagens/`: `*_jogo.png` é a câmera do jogo e `*_perto.png` é o close.
- `blend/`: um arquivo por estilo. Os modelos originais ficam na coleção `ASSETS` (desligada); marque a caixinha dela para editar.
- No Pixel 3D, o arquivo do Blender mostra o 3D sem o efeito. O pixel, o contorno e a paleta entram depois, em `pixel.py`.

Para gerar de novo: `pip install bpy pillow numpy` e `python gerar.py` (`--rapido` faz um rascunho; `python gerar.py voxel` faz só um estilo).

As imagens saem do Cycles, o renderizador de qualidade do Blender. Na Godot, o resultado vai ser parecido, não idêntico.

## Animação em stop motion

`python animacao.py` anima o estilo massinha: capinar, brotar, colher e comemorar, em 78 poses (6,5 segundos, em loop). `--rapido` faz uma prévia, `--camera jogo` usa a vista de cima e `--blend` salva `blend/animacao_massinha.blend`, com o boneco articulado e as chaves de animação.
