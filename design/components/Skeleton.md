# Skeleton

Sobreposição de esqueleto na folha: ossos em linha de 2 px e juntas tocáveis, junto com referência e onion skin.

- Ossos `skeleton` 2 px; juntas com anel `skeleton` e miolo `sheet`; a selecionada é preenchida e maior, com etiqueta `overlay-label` dizendo o nome da junta em português (Pulso, Cotovelo, Joelho…).
- Área de toque de cada junta: 44 px, mesmo que o círculo desenhado seja menor.
- Camadas na folha, de baixo para cima: referência (`reference-ink` a 40%) → onion antes → onion depois → desenho atual (preto, cor final) → esqueleto → etiquetas.
- Como a folha é sempre branca, nada disso muda entre os temas claro e escuro.
- Esqueletos padrão: Bípede (15 ossos), Quadrúpede (19 ossos), Voador (bípede + 2 asas). O reconhecimento automático propõe; o usuário arrasta para corrigir.
- **Ponto de giro** de uma parte (Fase 4, ferramenta Mover): o mesmo desenho da junta (`am-pivot`, anel `skeleton`, miolo `sheet`, com uma cruz de 2 px) e a etiqueta com o nome ("Ombro"). Enquanto for o palpite do app, ganha o anel do DoubtMarker.
