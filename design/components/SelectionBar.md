# SelectionBar

Barra flutuante no alto do palco enquanto o **Laço** tem uma seleção, e logo depois de separar uma parte, para oferecer a Sugestão do Animô.

- **Selecionando**: amostra da cor `selection`, "Seleção · 3 áreas", o chip "N para conferir" (DoubtMarker) quando o laço deixou áreas em dúvida, **Limpar** (ghost) e **Separar como parte** (`primary`, abre o PartPicker para dizer que parte é).
- **Sugestão**: depois de separar, se a parte de baixo ficou com o contorno aberto (o braço levou a linha do ombro), a barra diz onde ("O tronco ficou aberto onde estava o braço"), mostra a linha que falta tracejada na folha (Suggestion) e oferece **Completar** (`primary`) ou **Agora não**.
- Como a seleção aparece na folha: miolo `selection` com `opacity-selection` (0,3) e borda de 2 px em `selection`. As áreas em dúvida ganham o anel tracejado `doubt` com etiqueta "Confira".
- Tocar numa área fechada do desenho seleciona a área e o contorno dela (e o que está dentro, como os olhos dentro da cabeça); tocar de novo tira. Arrastar desenha o laço: o laço inteligente pega as áreas que ficaram mais da metade dentro e segue o traço, sem cortar a linha no meio.
- Cartão `surface` com `shadow-popover`, raio `radius-lg`; no celular ocupa a largura do palco.
