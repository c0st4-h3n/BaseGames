# Skeleton

Sobreposição de esqueleto na folha: ossos em linha de 2 px e juntas tocáveis, junto com referência e onion skin.

- Ossos `skeleton` 2 px; juntas com anel `skeleton` e miolo `sheet`; a selecionada é preenchida e maior, com etiqueta `overlay-label` dizendo o nome da junta em português (Pulso, Cotovelo, Joelho…).
- Área de toque de cada junta: 44 px, mesmo que o círculo desenhado seja menor.
- Camadas na folha, de baixo para cima: referência (`reference-ink` a 40%) → onion antes → onion depois → desenho atual (preto, cor final) → esqueleto → etiquetas.
- Como a folha é sempre branca, nada disso muda entre os temas claro e escuro.
- Esqueletos padrão: Bípede (15 ossos: 3 na coluna e cabeça, 3 em cada braço, 3 em cada perna), Quadrúpede (19: 4 na coluna, pescoço e cabeça, 3 no rabo, 3 em cada pata), Voador (bípede + 2 asas de 2 ossos). O reconhecimento automático propõe; o usuário arrasta para corrigir.
- As ligações do ombro e do quadril com a coluna (`is-link`) são tracejadas e finas: existem só para ler o corpo, não são ossos e não giram.
- **Ajustar** (etapa Esqueleto): arrastar uma junta muda o lugar dela no desenho, sem deformar nada. **Posar** (etapa Animar): arrastar uma junta mexe o personagem; a mão puxa o cotovelo, o pé puxa o joelho, e o quadril leva o corpo todo.
- **Mostrar malha** (Toggle no palco): a malha das partes que dobram, em `skeleton` fino a `opacity-selection`. Desligada de costume.
- Nenhuma parte do esqueleto entra na exportação.
- **Ponto de giro** de uma parte (Fase 4, ferramenta Mover): o mesmo desenho da junta (`am-pivot`, anel `skeleton`, miolo `sheet`, com uma cruz de 2 px) e a etiqueta com o nome ("Ombro"). Enquanto for o palpite do app, ganha o anel do DoubtMarker.
