# Guia visual

> Feito em 27/12/2026 a partir do estilo **massinha + stop motion** que você escolheu. Tudo que entra no jogo passa por aqui antes.

![Prancha visual](imagens/prancha.jpg)

## A ideia

**A fazenda é uma maquete de massinha em cima de uma mesa, e alguém está animando ela à mão.**

Isso também conta a história: tudo que está vivo é **massa fresca**. O inimigo é a **massa que secou** e quer a sua. *(Os Ressecados ainda são proposta.)*

## Regras de forma

1. **Nada tem quina viva.** Toda borda é arredondada, como se um dedo tivesse passado.
2. **Nada é perfeito.** Leve torto, leve irregular, marca de dedo. Dois repolhos nunca parecem copiados.
3. **Gordinho e baixinho.** Cabeça grande, mão redonda, perna curta. No personagem, a cabeça é quase metade da altura.
4. **Lê de longe.** A peça tem que ser reconhecida só pela silhueta, do tamanho de uma unha na tela.
5. **Detalhe é pedaço de massa grudado**, não desenho na superfície: botão, mancha da vaca e placa são peças.

## Cores

| Para quê | Cor | Regra |
|---|---|---|
| Chão e mato | `#8CC465` `#5BAA62` | Fundo. Nunca mais chamativo que o que se colhe |
| Terra e caminho | `#8F5E42` `#EBC596` | Mostram onde dá para plantar e andar |
| Personagem e ação | `#F0694F` | Vermelho-coral é "aqui, aperta". Não usar em cenário |
| Casa e máquinas | `#4A8CC9` | Azul é construção e produção |
| Painéis | `#FFF4E2` | Fundo de toda interface |
| Ameaça | `#D9C6AC` `#B59C82` | Só inimigo usa massa seca e rachada |
| Olho aceso | `#FFB347` | Brilho só em inimigo, janela e lampião |

Estado nunca depende só da cor: planta seca murcha, máquina quebrada racha e solta fumaça. Assim quem não distingue cores também joga.

## Movimento

- **12 poses por segundo** para personagem, bicho, inimigo e planta. **Câmera, controle e interface são lisos.**
- Poses fortes e poucas. Uma enxadada tem antecipação, batida e volta.
- **Só ferve quem se mexe.** A massa muda um pouquinho a cada pose em quem está agindo. Quem está parado fica parado.
- Rosto troca de peça: piscar, sorrir, assustar.
- Planta cresce **trocando de modelo**, com um pulinho.
- Ação repetida é curta: **até meio segundo**. A comemoração longa fica para conquista rara.

## Luz e câmera

- Câmera de cima, inclinada, sempre no mesmo ângulo. Aproxima ao construir.
- Fundo levemente desfocado, para parecer miniatura.
- **Dia:** luz quente e sombra macia. **Fim de tarde de ataque:** sombra comprida, cor mais laranja. **Noite:** azul em volta e amarelo nos lampiões, sem nunca esconder inimigo.

## Inimigos (proposta)

![Farelo e Torrão](imagens/inimigos.jpg)

| | Farelo | Torrão |
|---|---|---|
| Tamanho | Bate na cintura do personagem | Da altura do personagem, e bem mais largo |
| Jeito | Rápido, aos pulinhos, em bando | Lento, pesado, balança |
| Quer | A plantação | As máquinas |
| Ao cair | Esfarela | Racha e desmonta |

Eles são rabugentos, não assustadores. **Sem sangue e sem susto:** massinha amassa, racha e esfarela.

## Telas

São imagens de conceito, para acertar a cara e a posição das coisas. Ainda não é o jogo rodando, e o tamanho final dos botões se confere no aparelho.

**De dia.** Direcional na esquerda, ação na direita. O botão grande **muda sozinho** conforme o que está na frente: Colher, Plantar, Regar, Abastecer. A barra mostra ferramentas e sementes. O aviso mostra de que lado vem.

![Tela de dia](imagens/dia.jpg)

**De manhã, depois do ataque.** Estrago e o que sobrou, em dez segundos.

![Tela da manhã](imagens/manha.jpg)

**No replay.** A linha do tempo marca onde se perdeu cada coisa, e "Reforçar aqui" leva direto para construir naquele ponto.

![Tela do replay](imagens/replay.jpg)

### Regras de interface

- Botão de toque com no mínimo **9 mm** de lado no aparelho. O de ação tem por volta do dobro.
- Nada importante embaixo dos polegares nem no recorte da câmera do celular.
- Letra **Baloo 2**, arredondada e gratuita. Frases curtas, no máximo duas linhas.
- Painel de massinha creme, com borda grossa embaixo, que afunda ao apertar.
- Construir mostra a **prévia do alcance antes** de confirmar.

## Da imagem do Blender para o celular

O celular não calcula tudo que o Blender calcula. O que muda:

| No Blender | No jogo |
|---|---|
| Sombra nos cantos calculada | Pintada no modelo |
| Marca de dedo calculada | Textura repetida |
| Luz rebatida em tudo | Uma luz principal e uma cor de ambiente |
| Várias luzes com sombra | Só o sol e a lua fazem sombra |
| Desfoque caprichado | Desfoque leve, que pode ser desligado |

Então o jogo vai ficar **parecido, não idêntico** a estas imagens. O quanto, a gente descobre no [Marco 0](PLANO_V0.md#marco-0--prova-no-celular-g).
