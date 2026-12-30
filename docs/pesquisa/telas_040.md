# Pesquisa: telas da 0.4 (terras com o João, famílias, dezesseis vizinhos, machado na barra)

O que li antes de desenhar, e o que mudou na decisão.

## Muita gente e muita coisa numa tela larga
- NN/g, rolagem horizontal: https://www.nngroup.com/articles/horizontal-scrolling/ ("not everyone will discover it") e carrossel no celular:
  https://www.nngroup.com/articles/mobile-carousels/
  Decisão: nada essencial escondido de lado. Os dezesseis aparecem de uma vez, em 8 × 2 no caderno e no álbum, e em volta da mesa, dos
  dois lados. A barra da mão tem cinco casas (enxada, machado e três sementes) e não rola. A fila do João mostra três obras e um "+4".

## Custo da obra
- Pedido de jogadores para ver o estoque ao lado do custo, no menu de melhoria:
  https://forums.crateentertainment.com/t/show-current-stock-for-items-in-upgrade-menu-and-update-visuals/161070
  Decisão: a ficha mostra "12/40" em vermelho quando falta, só o número quando tem, e a frase embaixo diz o que falta em palavras.

## Mostrar o depois antes de pagar
- "3 → 6" em jogo de melhoria: https://appquantum.helpshift.com/hc/faq/44-mineshaft-numbers-explained/
  Decisão: na família, "Se Filó jantar 4 > 6" e "Com mais um 4 > 6", com a figura do que sai; e a casa cresce sozinha na roda, em 3D.

## Quem constrói por você
- Robin, no Stardew Valley: https://stardewvalleywiki.com/Carpenter%27s_Shop (dias contados, para em festa, uma obra por vez)
- Reclamação de fila sem ordem nem prazo à vista: https://itch.io/post/8631613
  Decisão: o prazo é sempre em palavras ("Acaba hoje", "Acaba amanhã", "Faltam 4 dias"), com o que ele faz neste momento e por que parou
  (festa, anoiteceu). A obra que espera diz depois de quem começa. A fila fica na cabeça da folha, com número, e o toque abre a obra.
  Sem o João, a tela mostra o rosto dele e quando ele chega, em vez de um botão apagado sem explicação.

## O motor
- Godot 4.8, `Label` com letra que se ajusta sozinha (GH-116791): https://godotengine.org/article/dev-snapshot-godot-4-8-beta-1/
  Decisão: não usar. Ela encolheria abaixo de 24. Aqui o texto quebra em duas linhas ou fica mais curto, e o teste mede a letra.
- Arrasto com toque emulado na lista que rola (GH-126179): https://godotengine.org/article/release-candidate-godot-4-8-rc-3
  Decisão: manter as listas do próprio motor, sem código de arrasto nosso.
- Achado nosso: contar colunas pela largura de quem estica com os próprios cartões nunca volta atrás. Com o recorte da câmera chegando
  depois, o caixote saía da folha. A conta agora é pela largura da página.
