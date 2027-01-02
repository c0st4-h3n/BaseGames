# O joystick (0.3.3, refeito na 0.4.1)

O pedido, três vezes: "acompanha meu dedo", "deveria ficar fixo onde eu cliquei", e na 0.4.0 "só acontece quando eu ultrapasso a extremidade do botão da UI".

## O que a Godot faz
- **`VirtualJoystick` tem três modos.** `FIXED`, `DYNAMIC` (nasce no dedo) e `FOLLOWING` (vai atrás do dedo). https://docs.godotengine.org/en/4.8/classes/class_virtualjoystick.html
- **Até a 0.3.2 era `FOLLOWING`.** A base andava, e o mesmo dedo no mesmo lugar passava a querer dizer outra coisa.
- **Na 0.4.0 virou `DYNAMIC`.** A base parou, mas o **centro** da bolinha vai até a borda: com bola de 98 e círculo de 210, metade dela fica fora e gira atrás do dedo. E cada toque nasce em outro lugar.
- **O raio era de 105 pontos,** uns 10 mm no celular da pessoa. O polegar passa disso o tempo todo.

## Por que o teste não pegou
Ele media o rumo do boneco, que estava certo. O defeito é o que se **vê e sente**. Agora o teste olha o lugar do círculo e se a bolinha cabe nele.

## O que dizem de fora
- Controle **parado** dá um lugar certo, com que a mão se acostuma. https://www.gamedeveloper.com/game-platforms/designing-better-controls-for-the-touchscreen-experience
- Controle que **nasce no dedo** é mais confortável e ocupa menos a tela. https://cursa.app/en/page/touch-controls-for-mobile-games-input-patterns-and-feedback
- Não há consenso, então os dois ficam nos ajustes. De fábrica, parado, que é o que a pessoa pediu.

## Como ficou (`interface/direcional.gd`)
- Círculo de raio 130 (ou 162), a 50 pontos da esquerda e 40 de baixo. Velocidade toda a 72% do raio.
- Bolinha: `meio + rumo × (raio − bola − 9)`. Nunca encosta na borda.
- O dedo que encostou manda até levantar, mesmo longe. Parado, aceita o toque até 1,75 raio do meio.
- "Onde eu tocar": o círculo nasce inteiro na tela, com espaço para puxar para todo lado.
- O relatório conta toques, quantos passaram da borda, e quantas vezes o dedo escapou e voltou. Se ainda incomodar, isso diz se é o jogo ou o toque do celular.
