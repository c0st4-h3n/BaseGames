# Forcado: a Casa do Javali

Jogo de ação em primeira pessoa, em português, com visual de PlayStation 2 sombrio. Um plebeu é treinado por um duque para derrubar os nobres que viraram os bichos dos próprios brasões. O garfo de estábulo evolui em três ramos: guerreiro, assassino e mago.

Esta versão é a primeira casa completa: treino no canil, Vila de Poeira, floresta da Coutada, a guardiã Montaria e o Barão Teobaldo. O mundo é aberto: o terreno é criado à frente conforme você anda e some atrás, sem tela de carregamento entre os lugares. Os portões das outras quatro casas já estão no mapa, fechados.

## Jogar

- **Windows**: dois cliques em `jogar.bat`. Não precisa instalar nada.
- **Mac e Linux**: `./jogar.sh` (usa o `python3`).

Os dois sobem um servidor local e abrem o navegador. Abrir o `index.html` direto, sem servidor, não funciona: o navegador bloqueia a leitura dos modelos.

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
| Mapa | M |
| Garfo e diário, pausa | Tab, Esc |

No celular aparecem botões na tela. O progresso fica salvo no navegador.

Versão jogável: https://claude.ai/artifact/M99TuYMP3nXfRNWPtycdei (só quem é dono abre, até compartilhar).

## Pastas

- `DESIGN.md`: história, poder, inimigos, números e fontes da pesquisa.
- `ARQUITETURA.md`: como o código se divide, formato dos inimigos e das zonas.
- `web/`: o jogo. Sem etapa de compilação. `mapa.js` diz o que existe e onde (terras, estradas, lugares, altura do chão); `mundo.js` cria e descarta o terreno em volta do jogador.
- `blender/`: os scripts que modelam, pintam e animam tudo no Blender 4.5. `ferramentas/bl.sh NOME` refaz um modelo ou zona (os `.blend` saem em `blender/blend/`, fora do repositório).
- `ferramentas/`: fotos, folhas de animação e jogadores simulados.
- `trailer/`: o trailer de 96 segundos, filmado dentro do próprio jogo. O vídeo pronto fica fora do repositório.

## Trocar a música

Toda a trilha está em `web/sons.js`, no objeto `P` de `TRILHA`: são notas tocadas por instrumentos sintetizados, sem arquivo de áudio. Para ouvir as peças antigas fora do jogo, `ferramentas/musica.sh PASTA` grava cada uma em WAV.

| Nome | Quando toca | Andamento |
|---|---|---|
| `canil`, `vila`, `coutada`, `pavilhao` | andando em cada área e nas estradas em volta | 66, 74, 58, 54 |
| `combate` | inimigo comum a menos de 16 m | 104 |
| `chaleira` | a dona da ponte | 126 |
| `montaria`, `montaria2` | a guardiã, primeira e segunda fase | 118, 138 |
| `barao`, `barao2` | o Barão, primeira e segunda fase | 108, 132 |
| `final` | cartão do fim | 60 |

Quem escolhe a peça é a função `quer`, no fim do mesmo arquivo, e quem faz a passagem de uma para outra é `TRILHA.muda(nome, segundos)`. Para usar músicas gravadas, basta que `muda` toque o arquivo com esse nome no lugar das notas: o resto do jogo não precisa mudar. As peças ficam em Ré menor e tocam em volta contínua.

## Testar

As ferramentas pedem Node com Playwright e, para refazer modelos, Blender 4.5 e Python com numpy e Pillow. Diga onde está cada coisa em `ferramentas/ambiente.sh`.

- `ferramentas/jornada.sh guerreiro medio fim`: joga a história inteira com um jogador simulado e mede tempo, mortes e dano. Use `LIMITE=600`.
- `ferramentas/robo.sh TIPO`: mede a dificuldade de um inimigo.
- `ferramentas/anda.sh "canil,coutada"`: percorre as estradas à procura de buraco no chão, tranco e travada.
- `ferramentas/t_mundo.sh`: morte longe de casa, cobres perdidos, altares do caminho, continuar do ponto exato, andar sem rumo.
- `ferramentas/t_paredes.sh`: empurra o jogador contra toda parede e conta travessias (tem de dar zero com a trava).
- `ferramentas/mundo.sh 960x540 PASTA "nome:x,z,giro"`: fotos de qualquer ponto do mundo.
- `ferramentas/t_zonas.sh ZONA MARCA`: anda por uma zona inteira à procura de fugas e cantos sem volta.

## Refazer o trailer

Os planos foram filmados antes do mundo aberto. As posições de câmera das áreas continuam valendo, mas nenhum plano foi refilmado depois da mudança.

1. `trailer/filma.sh previa PASTA plano1,plano2`: 8 quadros pequenos de cada plano, para acertar câmera e tempo. Os planos ficam em `trailer/planos.js`, medidos em batidas de meio segundo.
2. `QPS=60 LIMITE=6600 trailer/filma.sh final PASTA`: filma tudo em 1920x816. Sem placa de vídeo leva perto de uma hora; divida a lista de planos em três partes ao mesmo tempo para cair a 20 minutos.
3. `trailer/som.sh PASTA SOM`: grava a música e os efeitos. Todo corte e todo golpe caem na batida, então mudar a duração de um plano pede mexer também em `trailer/som.js`.
4. `trailer/monta.sh PASTA SOM trailer.mp4`: junta tudo, com as tarjas.

As ferramentas usam os caminhos de `ferramentas/ambiente.sh`.
