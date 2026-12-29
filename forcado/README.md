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

## Testar

- `ferramentas/jornada.sh guerreiro medio fim`: joga a história inteira com um jogador simulado e mede tempo, mortes e dano. Use `LIMITE=600`.
- `ferramentas/robo.sh TIPO`: mede a dificuldade de um inimigo.
- `ferramentas/t_zonas.sh ZONA MARCA`: anda por uma zona inteira à procura de fugas e cantos sem volta.

As ferramentas usam os caminhos de `ferramentas/ambiente.sh`.
