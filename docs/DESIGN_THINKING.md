# Design thinking

> Feito em 27/12/2026. Segue as cinco etapas: **entender, definir, imaginar, prototipar, testar**. O que você já decidiu está em [CONCEITO.md](CONCEITO.md). O que aparece aqui como *proposta* ou *hipótese* ainda precisa do seu "sim" ou de teste com gente jogando.

## Resumo

- **Para quem:** quem gosta de fazenda tranquila, mas cansa quando o jogo vira tarefa repetida.
- **O problema:** ou o jogo é calmo e estagna no trabalho manual, ou tem defesa e fica estressante. Juntar os dois sem um estragar o outro é o desafio.
- **A aposta:** você constrói com calma, algo ameaça aquilo que você ama, e o **replay** transforma a perda em plano.
- **O que a V0 precisa responder:** depois de levar um ataque, a pessoa quer arrumar a defesa e jogar mais um dia?

---

## 1. Entender

Ainda **não conversamos com jogadores**. O que segue é o seu relato mais o que achei na internet. São comentários e análises, não uma pesquisa com amostra. Serve para levantar hipóteses, não para provar nada.

| O que apareceu | De onde | O que a gente faz com isso |
|---|---|---|
| No Stardew, a escala para no manual, os derivados são rasos e o combate é fraco | Você | Automação, cadeias de produção e defesa são o centro do jogo |
| No lançamento do Stardew para celular, tocar em quadradinho pequeno para andar incomodou, e depois veio o controle na tela | [TouchArcade](https://toucharcade.com/2018/11/01/stardew-valley-mobile-controls-update/) | Direcional na tela desde o começo e mira automática no quadrado certo |
| Há relato de atraso no toque no Android | [Fórum do Stardew](https://forums.stardewvalley.net/threads/touch-control-delay-responsiveness-issue-on-android-v1-6-15-3.54450/) | Medir a resposta do toque já na primeira prova técnica |
| No Farm TD, dividir a atenção entre plantar e defender ao mesmo tempo foi criticado como corrido demais | [Niche Gamer](https://nichegamer.com/reviews/farm-td-review) | Fazenda de dia, ataque de noite. **Nunca os dois ao mesmo tempo** |
| "Eu odeio quando um ataque simplesmente aparece na borda do mapa": jogador de RimWorld pedindo aviso de **onde** e **quando** | [Discussão no Steam](https://steamcommunity.com/app/294100/discussions/0/598519066985035072) | A surpresa fica em qual noite e por qual lado, mas sempre com sinal antes |
| Outro jogador aceita perder um ou dois, mas "se você é atropelado sempre, para que continuar jogando?" | [Discussão no Steam](https://steamcommunity.com/app/294100/discussions/0/3552805589785780176) | A perda tem limite: nunca se perde a fazenda inteira |
| Em Cult of the Lamb, a manutenção diária fica cansativa depois de um terço da árvore de melhorias, com as mesmas animações longas | [NME](https://nme.com/reviews/game-reviews/cult-of-the-lamb-review-3287112) | Animação de tarefa repetida é curta, e a automação tira a tarefa das mãos |

As páginas do TouchArcade e do Niche Gamer eu só consegui ler pelo resumo da busca. As outras duas críticas e as discussões do Steam eu abri e conferi.

### Pessoas que imaginamos (hipóteses)

| | Lia, a que decora | Caio, o que otimiza | Bia, a que joga no ônibus |
|---|---|---|---|
| Quer | Uma fazenda com a cara dela | Ver a fábrica rodando sozinha | Progredir em 5 minutos |
| Larga o jogo se | Um ataque destruir o cantinho dela | Tudo for clique repetido | Perder progresso ao fechar |
| O que o jogo dá | Decoração nunca é destruída, só danificada | Cadeias, esteiras e replay para analisar | Dias curtos e salvamento automático |

---

## 2. Definir

> **Quem gosta de fazenda** precisa de **um motivo para melhorar o que construiu**, porque **a rotina sozinha cansa e o castigo sozinho afasta**.

Perguntas que guiaram as ideias:

1. Como podemos fazer o ataque **surpreender sem parecer injusto**?
2. Como podemos fazer a perda **doer e dar vontade de se preparar**, em vez de fechar o jogo?
3. Como podemos trocar o trabalho manual por **decisões**, conforme a fazenda cresce?
4. Como podemos criar **apego** num jogo que quebra as coisas do jogador?
5. Como podemos fazer tudo isso **caber no polegar**, numa tela de celular?

### Regras que saem daqui

Quando houver dúvida numa funcionalidade, estas cinco regras desempatam:

1. **Calma de dia, tensão de noite.** Nunca exigir as duas atenções juntas.
2. **Todo ataque avisa.** Quem prestou atenção não é pego de surpresa.
3. **Perde produção, nunca perde afeto.** Decoração, casa e bichos não somem.
4. **Toda perda ensina.** O replay mostra por onde entrou e o que faltou.
5. **O que virou rotina, vira máquina.** Se a pessoa já fez vinte vezes, o jogo oferece automatizar.

---

## 3. Imaginar

| Pergunta | Caminhos | Proposta para a V0 | Por quê |
|---|---|---|---|
| Quem ataca? | Animais selvagens, folclore, bandidos, **criaturas de massa seca** | **Ressecados** | Nascem do estilo: num mundo de massinha, o inimigo é a massa que secou e quer a massa fresca da sua fazenda. São exclusivos do nosso jogo e deixam restos que servem no laboratório |
| O jogador luta? | Luta junto, só monta a defesa, conserta durante | **Só monta a defesa** | A diversão fica em planejar, e não se cria um segundo jogo de ação. O teste vai dizer se faz falta |
| Como avisar? | Contagem na tela, bichos inquietos, pegadas, rádio | **Pegadas secas na véspera e a vaca inquieta desde a manhã do dia**, com um aviso curto na tela | Dá para ler sem número, e ensina a olhar para a fazenda |
| Como mostrar a perda? | Lista, câmera passeando, replay | **Resumo de manhã + replay** com os momentos importantes marcados | Primeiro o estrago em dez segundos, depois o porquê para quem quiser |
| O que o ataque tira? | Tudo, dinheiro, produção, nada | **Parte da plantação e máquina rachada**, que se conserta | Dói, mas a fazenda continua de pé |
| Como automatizar? | Ajudantes, máquinas soltas, esteiras | **Máquinas ligadas por esteira** | Visível, dá orgulho de olhar e cria um ponto frágil interessante para defender |

**Folclore, feira de sábado e terra degradada** continuam guardados. Nenhum foi descartado, só não cabem na V0. Os Ressecados inclusive combinam com terra degradada: onde eles passam, a terra seca.

### Um dia no jogo

| Momento | O que acontece | O que a pessoa deve sentir |
|---|---|---|
| Manhã | Colhe, planta e abastece as máquinas | Calma e capricho |
| Tarde | Produz, vende, pesquisa e constrói | "Está crescendo" |
| Fim da tarde | A luz muda e a vaca, inquieta desde cedo, não tira o olho do leste | "Eita. É hoje" |
| Noite | Dorme, ou fica acordada e assiste | Tensão, sem precisar correr |
| Manhã seguinte | Vê o estrago e abre o replay | "Ah, foi por ali!" |
| Depois | Muda a defesa de lugar | "Agora quero ver" |

---

## 4. Prototipar

| Protótipo | Pergunta | Resultado |
|---|---|---|
| 5 estilos no Blender | Qual cara o jogo tem? | **Massinha**, escolhido por você |
| Animação de 78 poses | Stop motion combina? | **Sim**, aprovado por você |
| [Telas da V0](GUIA_VISUAL.md#telas) | Cabe numa tela de celular? | Pronto para você olhar |
| [Simulador da economia](ferramentas/economia_v0.py) | Os preços deixam chegar na automação em 10 dias? | Na conta, sim, e dá para reagir depois de cada ataque. O ganho da automação é tempo livre, não moeda. Falta gente jogando |
| [Conta do combate](ferramentas/combate_v0.py) | Reforçar a defesa muda o resultado? | Na conta, sim: com duas bestas, o segundo ataque vai de 4 para 9 derrubados em 10 |
| Exportação de um APK de teste | Dá para gerar o APK por aqui? | **Sim**: 27 MB, assinado. Falta abrir num celular |
| **V0** | O ciclo inteiro diverte? | É o próximo passo: [PLANO_V0.md](PLANO_V0.md) |

---

## 5. Testar

Cada hipótese tem um jeito de estar **errada**. Com 5 a 8 pessoas não dá para tirar porcentagem, mas dá para ver onde o jogo trava.

| # | Hipótese | Está indo bem se | Se falhar |
|---|---|---|---|
| H1 | O replay dá vontade de melhorar a defesa | 4 de cada 5 mudam a defesa no dia seguinte ao ataque | Encurtar o replay e apontar o ponto fraco |
| H2 | O ataque surpreende sem parecer injusto | 4 de cada 5 dizem que dava para perceber que vinha | Reforçar o sinal ou avisar antes |
| H3 | A perda não faz largar o jogo | 4 de cada 5 continuam depois do segundo ataque | Diminuir o estrago e baratear o conserto |
| H4 | Transformar é mais legal que vender cru | 4 de cada 5 fazem broa ou doce sem ninguém mandar | Rever preços e a apresentação da receita |
| H5 | Dá para jogar com o polegar sem explicação | 4 de cada 5 colhem e plantam no primeiro minuto | Rever botões e mira automática |
| H6 | A massinha roda bem num celular comum | 30 quadros por segundo firmes no pior ataque | Cortar efeitos na ordem definida na arquitetura |

**Pergunta principal, ao final:** "Se tivesse mais dez dias, você jogaria agora?"

O roteiro do teste está no [plano da V0](PLANO_V0.md#teste-com-pessoas).
