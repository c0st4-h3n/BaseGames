# StepBar

Os cinco passos do modo guiado, na barra de cima: **Personagem → Esqueleto → Mexer → Falar → Vídeo**. Substitui abas e menus: mostra onde a pessoa está e o que falta.

- Número num círculo e nome ao lado. Passo de agora: círculo `accent` e `aria-current="step"`. Feito: círculo `ink` com um visto. Por fazer: `ink-muted`.
- Tocar num passo feito volta para ele. Num que ainda não abriu, o app diz o que falta ("Termine este passo para liberar o próximo.").
- Personagem pronto já vem com esqueleto: o passo 2 conta como feito e o caminho pula do 1 para o 3.
- Até 800 px de largura vira "Passo 2 de 5 · Esqueleto" com cinco tracinhos.
- À esquerda, voltar; à direita, o Menu. Nada além disso na barra.
