# Forcado: a Casa do Javali

Jogo de ação em primeira pessoa, em português, com visual de PlayStation 2 sombrio. Um plebeu é treinado por um duque para derrubar os nobres que viraram os bichos dos próprios brasões. O garfo de estábulo evolui em três ramos: guerreiro, assassino e mago.

Esta versão é a primeira casa completa: treino no canil, Vila de Poeira, floresta da Coutada, a guardiã Montaria e o Barão Teobaldo.

## Jogar

Sirva a pasta `web/` por HTTP e abra `index.html`:

```
cd web && python3 -m http.server 8000
```

| Ação | Teclado e mouse |
|---|---|
| Andar, correr | WASD, Shift |
| Golpe leve | botão esquerdo |
| Golpe pesado (segure para carregar) | Q ou botão do meio |
| Bloquear, ou o poder do ramo | botão direito |
| Esquivar, agachar | Espaço, C |
| Comer pão, usar | R, E |
| Trocar a forma do garfo | 1 a 4 |
| Poder do selo tomado | F |
| Garfo e diário, pausa | Tab, Esc |

No celular aparecem botões na tela. O progresso fica salvo no navegador.

Versão jogável: https://claude.ai/artifact/M99TuYMP3nXfRNWPtycdei (só quem é dono abre, até compartilhar).

## Pastas

- `DESIGN.md`: história, poder, inimigos, números e fontes da pesquisa.
- `ARQUITETURA.md`: como o código se divide, formato dos inimigos e das zonas.
- `web/`: o jogo. Sem etapa de compilação.
- `blender/`: os scripts que modelam, pintam e animam tudo no Blender 4.5. `ferramentas/bl.sh NOME` refaz um modelo ou zona (os `.blend` saem em `blender/blend/`, fora do repositório).
- `ferramentas/`: fotos, folhas de animação e jogadores simulados.
- `trailer/`: o trailer de 96 segundos, filmado dentro do próprio jogo. O vídeo pronto fica fora do repositório.

## Testar

- `ferramentas/jornada.sh guerreiro medio fim`: joga a história inteira com um jogador simulado e mede tempo, mortes e dano. Use `LIMITE=600`.
- `ferramentas/robo.sh TIPO`: mede a dificuldade de um inimigo.
- `ferramentas/t_zonas.sh ZONA MARCA`: anda por uma zona inteira à procura de fugas e cantos sem volta.

## Refazer o trailer

1. `trailer/filma.sh previa PASTA plano1,plano2`: 8 quadros pequenos de cada plano, para acertar câmera e tempo. Os planos ficam em `trailer/planos.js`, medidos em batidas de meio segundo.
2. `QPS=60 LIMITE=6600 trailer/filma.sh final PASTA`: filma tudo em 1920x816. Sem placa de vídeo leva perto de uma hora; divida a lista de planos em três partes ao mesmo tempo para cair a 20 minutos.
3. `trailer/som.sh PASTA SOM`: grava a música e os efeitos. Todo corte e todo golpe caem na batida, então mudar a duração de um plano pede mexer também em `trailer/som.js`.
4. `trailer/monta.sh PASTA SOM trailer.mp4`: junta tudo, com as tarjas.

As ferramentas usam os caminhos de `ferramentas/ambiente.sh`.
