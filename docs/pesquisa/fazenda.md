# Fazenda: o que a pesquisa disse e o que virou regra

## Processar tem que valer mais do que vender cru
- Stardew Valley: o pote de conserva vende por 2 × o valor + 50; o barril, 3 × a fruta e 2,25 × o legume (stardewvalleywiki.com/Preserves_Jar). Ali a conta de produtividade é (venda − ingrediente) ÷ tempo da máquina (stardewvalleywiki.com/Keg_Productivity).
- Aqui: toda receita vale pelo menos 1,2 × o que entra; as de vários ingredientes, 1,5 a 1,8 ×. `testes/equilibrio.gd` faz a conta por canteiro e por dia e por minuto de máquina, com limite dos dois lados.
- Medido: nas semanas 4 e 5, com máquinas, o jogador automático ganha pelo menos 1,4 × o que ganha vendendo cru.

## A melhor escolha tem que mudar
- O resumo do mod Better Balance (nexusmods.com/stardewvalley/mods/8141) defende que a melhor planta dependa da situação. Li só o trecho da busca: a página recusou acesso.
- Aqui: a planta rápida rende por moeda, a lenta rende por canteiro. No ano simulado nenhum produto passa de 35% do dinheiro, e pelo menos sete passam de 3%.

## Bicho como renda
- Stardew: galinha e vaca produzem todo dia, ovelha a cada três; carinho melhora a qualidade; sem comida, não produzem (stardewvalleywiki.com/Animals).
- Aqui o bicho é uma máquina que come da roça. Fica sem comida e só para: ninguém morre nem fica triste. O carinho dobra a próxima, uma vez por dia.

## Dinheiro: o que entra e o que sai
- Guia da Unity (unity.com/how-to/building-game-economy-guide-part-2): fontes e gastos juntos, e simular antes de ajustar. Sunflower Land (docs.sunflower-land.com, gameplay loops): voltas curtas dentro de voltas longas.
- Aqui: um desejo perto (até 3 dias) e um longe (semanas) ao mesmo tempo. O preço sobe mais do que a renda nas peças grandes, e o que os vizinhos fazem entra no preço delas.
- Medido, três anos, cinco partidas com ataque: o bolso ficou entre 16 e 7.302 moedas nos dias medidos; de cada material sobraram até 52 dos que fazem peça.

## Esteira com vários ingredientes
- Factorio: o braço que abastece para em cerca de duas receitas (forums.factorio.com, mensagem 598592). Não achei fonte boa sobre esteira misturada que entope.
- Aqui: cada máquina aceita duas receitas de cada item, o caixote só manda o que fecha uma receita, e o que sobra passa adiante.

## Arquivo guardado
- uhiyama-lab.com, "save data versioning": número de versão, valor padrão para o que falta, número do JSON volta quebrado, recusar versão mais nova, guardar o original.
- Aqui: versão 4 abre 1, 2 e 3. O teste de caos guarda e abre no meio de 5.000 comandos e exige que a cópia ande igual. Pegou um erro de verdade: a máquina soltava os produtos na ordem em que ficaram prontos, e o arquivo não guarda essa ordem.

## Não consegui confirmar
- Análise de preços do Hay Day: só achei opinião sem número.
