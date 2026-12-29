# Regras da 0.4: construtor, terreno que se limpa e famílias (29/12/2026)

| O que li | O que diz | O que mudou aqui |
|---|---|---|
| [Carpenter's Shop, Stardew Valley Wiki](https://stardewvalleywiki.com/Carpenter's_Shop) | Obra de fazenda leva de 2 a 3 dias, casa maior leva 3; a construtora começa no dia seguinte e não trabalha em dia de festa. Galpão 6.000 + 350 madeira + 150 pedra; primeira ampliação da casa 10.000 + 450 madeira. | O João leva 4, 3 ou 2 dias por terra e 1 por casa. Para em dia de festa, como o resto da vila. Preço em moedas e material juntos, mas com números de dezena: aqui cada golpe conta. |
| [Axes, Stardew Valley Wiki](https://stardewvalleywiki.com/Axes) | Toco grande pede machado de cobre, tronco grande pede o de aço. Árvore cai em 10, 8, 6, 4 ou 2 golpes conforme o machado. | Pequeno é de qualquer um; grande espera o machado de ferro (amizade 2 com o João). Nenhum objeto passa de 6 golpes. |
| [The Farm](https://stardewvalleywiki.com/The_Farm) e [Weeds](https://stardewvalleywiki.com/Weeds) | O mato volta e se espalha, até por cima do que a pessoa fez. | Aqui o que caiu não volta: limpar é progresso, não faxina. Por isso madeira e pedra do chão acabam um dia, e o preço das coisas tem que caber no que existe no mapa (há teste somando). |
| [Better Balance, mod de Stardew](https://www.nexusmods.com/stardewvalley/mods/8141) | A queixa que ele resolve: bicho rende pouco ou demais perto de plantação. Põe bicho como opção equivalente por dia e por quadrado, com a melhor escolha até 2 vezes a pior. | A família cheia e jantada rende perto do que rendia um cercado bem servido na 0.3.3, sem passar da roça. |
| [Animals, Fields of Mistria Wiki](https://fieldsofmistria.wiki.gg/wiki/Animals) | Cada bicho dá uma coisa por dia, ou a cada 3 dias: renda pequena e certa. | A produção é por dia e por pessoa, igual todo dia. Sem jantar cai para `cada[0]`, nunca para zero. |
| [Dictionary, Godot 4.8](https://docs.godotengine.org/en/4.8/classes/class_dictionary.html) | Guarda a ordem em que as chaves entraram; não se apaga enquanto percorre; `==` não olha a ordem. | A fila do João sai de uma ordem calculada (grande, distância, chave), nunca da ordem do dicionário: aos saltos, passo a passo e depois de abrir o arquivo dá a mesma árvore. |

Não achei nada medido sobre família que cresce e produz mais. O tamanho 4 e o "metade sem jantar" vieram do combinado e saíram do teste de equilíbrio.

## O que isto virou em conta

- **Trabalho do João em meio passo.** Ele rende 2 por passo, 3 se jantou (1,5 vez), sempre em número inteiro. Uma terra inteira pede `golpes de tudo que é seco × dias × passos de luz × 2`: a pessoa que limpa os pequenos encurta a obra na mesma medida.
- **Luz até as 88% do dia**, a hora em que a vila volta para casa (`Vila.PERIODOS`). Nenhuma árvore cai com ele já dentro de casa.
- **Produção da família pelo que falta.** O lugar de trabalho guarda `cota` (quanto ainda sai) e `falta` (passos até a próxima), e divide a luz que resta pela cota. Crescer a família, cantar ou consertar no meio do dia aperta o passo em vez de perder o que faltava.
- **Terreno contado.** Cada quadrado guarda quantas peças o fecham. Tirar uma só abre o que mais ninguém fecha.
