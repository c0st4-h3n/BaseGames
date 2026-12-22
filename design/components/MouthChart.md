# MouthChart

Grade das 8 bocas do personagem (A, E, O, U, M/B/P, F/V, L/D/T e X, repouso) e das 6 expressões. Guia o desenho e alimenta a fala.

- Cada formato desenhado mostra o **desenho da pessoa** sobre `sheet`. O que falta fica tracejado, com o ícone do formato e "desenhar".
- O atual tem borda de 2 px em `accent` (tracejada se ainda falta desenhar). Tocar escolhe: a folha mostra só ele, com a **Suggestion** por baixo.
- X (repouso) é a boca desenhada na camada. As outras letras e as expressões são desenhos a mais da mesma camada, fora da linha do tempo.
- As letras são as do Animô, pensadas para o português. O som do Rhubarb e o texto do que foi dito viram estas 8. Não renomear.
- **Expressões** (`is-moods`, 3 por linha): Neutro, Feliz, Triste, Bravo, Surpreso e Piscar. Mudam olhos e sobrancelhas; a boca também pode ter uma, que aparece quando ele não está falando.
- `is-fluid`: 4 por linha na largura do painel.
- A mesma grade troca a boca de um bloco escolhido na Timeline.
