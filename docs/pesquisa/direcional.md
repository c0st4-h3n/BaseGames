# O direcional parado (0.3.3)

O pedido: "se eu puxo muito ele acaba acompanhando meu dedo, ele deveria ficar fixo onde eu cliquei".

- **`VirtualJoystick` tem três modos.** `FIXED` nunca sai do lugar. `DYNAMIC` nasce onde o dedo encosta e volta para o canto ao soltar. `FOLLOWING` faz isso e ainda vai atrás do dedo que passa do raio. https://docs.godotengine.org/en/4.8/classes/class_virtualjoystick.html
- **Estava em `FOLLOWING`.** A pessoa puxa demais, a base anda junto, e o mesmo dedo no mesmo lugar passa a querer dizer outra coisa.
- **Fica em `DYNAMIC`,** com o mesmo raio (105 pontos), a mesma zona de toque e a mesma folga no meio (12%).
- **Uma função só** (`Estilo.direcional`) serve o dia, a noite, a casa por dentro e o teste de velocidade.
