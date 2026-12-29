# Pesquisa: jogar o jogo inteiro com um dedo de mentira (jornadas)

Três buscas em dezembro de 2026, mais o que se mediu aqui na Godot 4.8 e no fonte dela.

| O que se leu ou mediu | O que virou no robô (`testes/robo_dedo.gd`) |
|---|---|
| `Input.parse_input_event` passa pelo mesmo caminho do toque: estado do dedo, ações e tela. `push_input` só entrega à janela | Tudo entra por `parse_input_event`. Nenhum `pressed.emit()` |
| Testado aqui: a lista só rola se o arrasto traz `relative` preenchido | O dedo sempre diz de onde veio. Sem isso o robô jurava que nenhuma lista rolava |
| No fonte: quando a lista começa a rolar, o botão embaixo do dedo solta sem `button_up`, e o próximo toque nele se perde | O robô rola e toca de novo no mesmo botão. Achou três toques engolidos |
| Eventos do mesmo quadro são juntados | Cada toque leva quadros de verdade para descer e subir |
| Há telas que contam milissegundo do relógio (a pergunta espera 0,4 s) | Toque nervoso e espera do robô usam o relógio de verdade, e não o quadro |

## Decisões que não vieram de fora

- **O robô lê a tela e aperta o que está escrito.** Se o botão não está à vista, ele rola a lista ou falha com foto. O estado do mundo serve para conferir, nunca para mudar.
- **O conferidor roda a cada passo, em todas as jornadas:** texto cortado, botão tapado, erro de script, moeda ou item negativo, nó sobrando, câmera dentro de obra, fazenda guardada diferente da viva.
- **A caderneta:** as moedas são somadas pelos preços lidos na tela. No fim têm de bater com o jogo.
- **Duas velocidades:** `jornada.gd` tem os casos reduzidos, cerca de 11 s, e entra na lista. `jornada_longa.gd` tem partes de até 1 minuto: `so=jornada_longa:cadeia`.
- **Defeito vira caso pequeno primeiro.** A jornada longa acha; o caso reduzido segura.
- **Frente que ainda não chegou:** a jornada percebe, avisa numa linha e se cala. Verde ali não quer dizer conferido.

## O que não deu para confirmar

- Documentação oficial sobre toque simulado sem tela: não achei. O que está aqui veio de testar e de ler o fonte.
- Num celular de verdade o sistema também some com toques e muda o tempo entre eles. O robô não imita isso.
- O robô lê 3,3 palavras por segundo e nunca hesita. Os tempos dele são o piso de uma pessoa, e não a média.

## Fontes

- https://docs.godotengine.org/en/4.4/classes/class_input.html
- https://docs.godotengine.org/en/latest/classes/class_virtualjoystick.html
- https://forum.godotengine.org/t/how-do-you-handle-both-touchscreen-and-mouse-inputs/81358
- https://forum.godotengine.org/t/input-parse-input-event-turns-into-an-infinite-loop/143602
- Só no resumo da busca: https://www.gamedeveloper.com/programming/testing-games-with-ai-bots e https://arxiv.org/pdf/2509.22170v1
