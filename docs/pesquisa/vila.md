# Vila: o que foi pesquisado e o que virou regra

**Pedidos.** O quadro de pedidos do Stardew Valley só pede item da estação ou que a pessoa já alcança, dá 2 dias e paga 3× a venda
(https://stardewvalleywiki.com/Quest). Aqui: 2 a 4 dias, 1,5× a venda, e a regra faz a conta de canteiro, dia e segundo de máquina antes de
pedir (`Pedidos.esforco`). O que não dá para fazer a tempo não é pedido.

**Amizade.** No Stardew, conversar vale 20 por dia, presente de −40 a +80, um por dia e dois por semana, e a amizade cai sem conversa
(https://stardewvalleywiki.com/Friendship). Ficou a ideia de um presente por dia. A queda ficou de fora: ninguém some nem cobra ausência, e o
pior presente ainda vale 1.

**Rotina.** As agendas do Stardew têm chaves em ordem, e a primeira que serve ganha: festa, data, chuva, dia da semana, estação, padrão
(https://stardewvalleywiki.com/Modding:Schedule_data). `Rotina.do_momento` faz igual: ataque, festa, manhã depois do ataque, visita, feira,
dia de folga, hora do dia (e a estação escolhe o passeio). O lugar é simbólico; o metro é da tela.

**Qual fala dizer.** O Response System da Valve dá pontos a cada condição e a regra com mais pontos ganha; condição obrigatória que falha zera
(https://developer.valvesoftware.com/wiki/Response_System). `Falas.combina` é isso, com festa valendo mais que terra, e terra mais que estação.

**Repetição.** A queixa mais comum em Animal Crossing: New Horizons é ouvir a mesma fala no mesmo dia
(https://www.sportskeeda.com/esports/how-get-new-dialogs-animal-crossing-new-horizons, e relatos no fórum Bell Tree). Por isso: primeiro o que
a pessoa nunca ouviu, depois o que ouviu há mais tempo, nunca uma das últimas 5 se houver outra, e 3 falas novas por dia com cada vizinho.
Da quarta em diante ele repete a última, em vez de gastar o estoque.

**Sorteio.** A documentação do Godot avisa que o algoritmo do `RandomNumberGenerator` pode mudar e que sementes parecidas dão começos parecidos;
manda passar a semente por `hash` (https://docs.godotengine.org/en/latest/classes/class_randomnumbergenerator.html). Então a semente é
`hash([semente, dia, assunto])`, e o resultado do sorteio é guardado, não refeito.

## O que não deu para confirmar
- A palestra da GDC 2012 de Elan Ruskin sobre o sistema da Valve (o PDF é grande demais para abrir aqui): só a wiki foi lida.
- Como o Hades escolhe fala por prioridade: só achei fonte de segunda mão (https://filmstories.co.uk/?p=83138).
- Se o Godot 4.8 mudou alguma coisa no sorteio: a página lida é a "latest", marcada 4.7.
- As queixas de repetição são relatos de jogadores, não medida.
