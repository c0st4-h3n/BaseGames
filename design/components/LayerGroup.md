# LayerGroup

Pasta de camadas. Um personagem é uma pasta; cada parte do corpo, uma subpasta (é assim que a Fase 4 monta o boneco).

- Mesma linha do LayerRow, com a seta de abrir/fechar (`aria-expanded`) e o ícone de pasta no lugar da miniatura. Subtítulo: quantas camadas tem ("3 camadas", "Fechada · 3 camadas").
- Os filhos ficam recuados `space-3` com um fio `line` à esquerda, para ver onde a pasta termina. Pasta vazia mostra "Arraste camadas para cá".
- Ocultar a pasta oculta tudo dentro; a opacidade da pasta vale para o conjunto.
- Tocar na pasta seleciona a pasta (camada nova vai para dentro dela). O traço e o balde só caem em camadas.
- Arrastar a pasta leva tudo junto. Soltar uma camada sobre a linha da pasta põe a camada dentro, no topo.
