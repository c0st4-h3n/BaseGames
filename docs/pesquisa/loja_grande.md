# Loja grande no celular (0.3.2)

O pedido: "a ui de comprar coisas mt pequena pro celular", mostrar o que cada peça faz e as miniaturas em 3D.

## O que li antes de fazer
- **Alvo do dedo: 48 × 48 dp, com 8 dp entre um e outro.** https://support.google.com/accessibility/android/answer/7101858
- **Letra:** corpo entre 14 e 16, botão e preço de 16 para cima, nada abaixo de 12. É um curso, não uma norma: https://cursa.app/en/page/ui-scaling-for-mobile-games-layout-systems-and-readability
- **Prévia em 3D dentro da tela:** `SubViewport` com `own_world_3d`, atualizado só quando muda; `disable_3d` na tela principal quando nada dela aparece. https://docs.godotengine.org/en/stable/tutorials/rendering/viewports.html e https://forum.godotengine.org/t/how-performant-are-subviewports-viewporttextures/78671
- Não achei nada útil sobre como Hay Day ou Pocket Camp fazem a prévia em 3D.

## A conta deste jogo
A tela tem 720 pontos de altura. No celular do teste (2756 × 1268), 1 ponto dá perto de 0,6 dp.

| | Antes | Agora |
|---|---|---|
| Foto da peça no cartão | 98 pontos | 128, e até 192 na aba de poucas peças |
| Peça em 3D, girando | não tinha | perto de um terço da altura da tela |
| Nome no cartão | 20 a 23 | 24 a 27 |
| Menor letra da loja | 20 (perto de 12 dp) | 24 (perto de 14 dp) |
| Botão principal | 104 de altura | 100, com 456 de largura |
| Aba | 100 × 98, letra 20 | 135 × 84, letra 24, em duas filas |
| O que a peça faz | só depois de pegar | sempre, com as figuras do que entra e do que sai |

## O que ficou decidido
- **Tocar mostra, o botão leva.** Antes, um toque já punha a peça na mão. Agora dá para passear pela loja sem compromisso.
- **A roda é a mesma do criador de personagem** (`CriarPalco.por_mesa`): mesma mesa, mesma luz, 12 poses por segundo.
- **O mundo não desenha com a loja aberta** (`disable_3d`). A loja só desenha a faixa da esquerda, e o shader repete a beirada até o fim (`peca_palco.gdshader`). Sobra folga para suavizar mais (MSAA 4x).
- **Foto de 256** para as 110 construções. Com 192 ela borrava no cartão maior.
- **`disable_3d` precisa voltar sempre:** pelo X, pelo voltar do Android e quando a cena sai. Os três têm código próprio, e os dois primeiros têm teste.
