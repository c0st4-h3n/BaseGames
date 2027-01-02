# O que você apontou, e como tratar

> 02/01/2027. Olhei as telas da 0.4.0, contei o que existe nos arquivos e medi o joystick dentro do APK. Depois do seu teste no celular, refiz a parte do joystick e juntei a do relógio de verdade.

## Resumo

| Você disse | O que eu achei | Tamanho |
|---|---|---|
| Joystick acompanha o dedo | Na 0.4.0 a bolinha ainda saía do círculo. Refeito na 0.4.1 | Pequeno |
| Avisar colheita pronta | Só existe uma frase de manhã, que some | Pequeno |
| HUD melhor | Tem botão demais, e os controles não parecem massinha | Médio |
| Mais variedade no protagonista | Fraco mesmo: 4 olhos quase iguais, 2 camisetas | Médio |
| Animações e detalhes | Falta principalmente **rosto**: só 2 bocas | Grande |
| Logo e história de início | Não existem | Médio |
| Vizinhos com história própria | Fala, rotina e gosto existem. **Cena, não** | Grande |
| O tempo passar com o jogo fechado | Hoje o dia dura 5 minutos e para quando você fecha | Médio |

## 1. Joystick

**O seu teste na 0.4.0 mostrou que eu tinha arrumado só metade.** A base já não ia atrás do dedo, mas a bolinha ia: passando da borda, metade dela saía do círculo e ficava girando por fora. E soltar e tocar de novo fazia o círculo nascer em outro lugar. Nos dois casos parece que o controle foi junto.

![Antes e depois](imagens/v041-joystick.jpg)

Na **0.4.1** troquei o joystick da Godot por um feito para o jogo:
- **Parado sempre no mesmo canto,** de dia, de noite e dentro de casa
- **A bolinha nunca sai do círculo,** por mais longe que o dedo vá
- **Círculo maior,** e velocidade toda antes de o dedo chegar na borda
- Em Pausa: "Parado" ou "Onde eu tocar", e dois tamanhos
- A versão aparece na pausa, e o relatório conta como o joystick foi usado no seu celular

## 2. Aviso de colheita

- **Ficha no alto da tela,** com o desenho da planta e a conta: "9 prontas". Fica até você colher. Tocar nela mostra o caminho.
- **Planta pronta chama de longe:** pula e brilha. Hoje só se mexe a 2,3 metros de você.
- **Seta na beirada** quando a roça está fora da tela.
- O mesmo para **máquina que terminou** e **banca cheia**.

**Com o jogo fechado,** o aviso vem na 0.6, junto com o relógio de verdade. Antes disso nada fica pronto com o jogo fechado, e não haveria o que avisar.

## 3. HUD

![A tela de hoje](imagens/v050-hoje-tela.jpg)

O guia da Epic para celular fala em [no máximo 5 ou 6 controles por vez](https://dev.epicgames.com/documentation/fortnite/designing-for-mobile-in-fortnite). A nossa tela tem **10**.

- **Barra que muda com o lugar:** sementes só perto da roça, machado perto de árvore. Longe de tudo, ela se recolhe.
- **Controles de massinha:** joystick e botão grande com volume, marca de dedo e amassado ao apertar. Hoje são círculos lisos.
- **Botão grande nunca vazio.** Sem nada perto, ele encolhe.
- **Um balão por vez.** Hoje dica e aviso podem aparecer juntos e tapar o meio da tela.
- **Moeda e item voam** até o contador, que dá um pulinho.

## 4. Animações e detalhes

O que existe: 20 gestos no protagonista e 11 em cada vizinho, mais alguns feitos por código. A lista de gestos é **a mesma para os 16 vizinhos**: muda o tempo e a ferramenta de trabalho. Todos têm **2 bocas** (sorriso e aberta) e olho aberto ou fechado. Quem está triste sorri.

- **Rostos trocáveis,** como em stop motion de verdade: 8 bocas e 5 olhares, com sobrancelha solta. Alegria, susto, tristeza, bravo, vergonha, sono.
- **Movimento que continua:** cabelo, saia, orelha e rabo chegam depois do corpo, e todo gesto tem preparo. É o que o [guia de animação para jogos](https://www.gamedeveloper.com/production/the-12-principles-of-animation-in-video-games) chama de antecipação e sobreposição. Hoje o cabelo do protagonista nem tem osso para isso.
- **Protagonista:** correr, virar, cansaço, e três jeitos de ficar parado em vez de um.
- **Vizinhos:** dois gestos só de cada um. Ideias: a Capitu sova a massa, o Zeca vira bola no susto, a Mel boceja por dez segundos.
- **Detalhe de perto:** emenda, digital e cor misturada na massa.

## 5. Criar o protagonista

![A criação de hoje](imagens/v050-hoje-criar.jpg)

| | Hoje | Proposta |
|---|---|---|
| Cabelos | 8 | 20 |
| Olhos | 4 | 10, com cor |
| Boca, nariz, sobrancelha | não dá para mudar | 6 de cada |
| Marcas | 4, uma por vez | 10, dá para somar |
| Corpos | 4 parecidos | 6 bem diferentes |
| Roupas no começo | 8 | 20 |

Como referência, uma única atualização de Palia trouxe [16 rostos e 11 cabelos](https://palia.com/news/patch-172). Troco também as miniaturas: nas de hoje mal se vê a diferença entre os olhos.

## 6. Logo e história de início

**Logo:** letras modeladas em 3D, com digital, que se montam quadro a quadro na abertura. Vira também o ícone e a capa da loja. Depende do nome.

**História:** uns 40 segundos, sem texto comprido, dá para pular. Um crítico da PC Gamer diz que [os primeiros 30 minutos decidem](https://www.pcgamer.com/fae-farm-has-magically-solved-all-my-little-gripes-with-cozy-farm-sims) um jogo de fazenda, e reclama de introdução falada demais.

O jogo já tem um mistério escondido nos casos do Jabuti: os Ressecados eram vizinhos que endureceram sozinhos. Duas ideias em cima disso:

- **A. O pires.** Noite, vila seca. Um jabuti velho deixa um pires com água na janela. Um torrão seco encosta o dedo, amolece, rola e vira uma bolinha. A bolinha vira você, na tela de criar. **Você já foi um deles,** e só descobre muito depois.
- **B. A carta.** Uma mesa comprida com uma cadeira vazia. Chega uma carta do Jabuti: "guardei o seu lugar". Você pega a enxada e vai.

Recomendo a **A**: é uma história que só faz sentido num mundo de massinha, e já liga com a tela de criar.

## 7. Vizinhos com história

**Já existe,** e talvez ainda não tenha aparecido para você, porque vem com os dias:
- Mais de 100 entradas de conversa por vizinho, que mudam com amizade, hora, estação e festa
- Rotina com manhã, trabalho, praça, passeio, folga e noite
- O que cada um ama, gosta e não curte
- Uma carta por coração

**O que falta:** tudo isso é **contado**, nada **acontece**. O Zeca diz que desfez a mala, e você nunca vê a mala.

- **Três cenas para cada um,** nos corações 1, 3 e 5: 48 no total. Câmera, gestos, e uma escolha sua que eles lembram.
- **O fim de cada história muda a vila.** A mala do Zeca vira prateleira, o aprendiz dele vem visitar.
- **Histórias que se cruzam:** amizade, briga e saudade entre eles.
- **Página de cada vizinho** no caderno: o que você já sabe, o que ele ama, onde costuma estar, e quanto falta para a próxima cena.
- **Conversa com resposta:** hoje você só ouve. Passa a escolher o que dizer.

## 8. O relógio de verdade

Você pediu que o tempo passe conforme o dia, mesmo com o jogo fechado. Hoje um dia da fazenda dura **5 minutos** (4 de dia e 1 de noite), e para quando você fecha.

**Como eu faria:** o relógio da vila é o do celular. De manhã é manhã, de noite é noite, e o dia vira às 5h. É assim em [Animal Crossing](https://www.cheatcc.com/articles/the-wall-clock-is-the-game-how-animal-crossing-tells-time/): quem some não perde o jogo, mas o mundo não ficou parado esperando.

| | Hoje | Com o relógio de verdade |
|---|---|---|
| Repolho, trigo, girassol | 1 dia de jogo | 1 a 2 horas |
| Milho, tomate, cenoura, batata-doce | 2 dias | 4 a 6 horas |
| Abóbora, abacaxi, uva, morango | 3 dias | 10 a 12 horas |
| Melancia | 4 dias | 1 dia inteiro |
| Estação | 14 dias de jogo | 14 dias de verdade |
| Vizinhos novos | até o dia 50 | os 16 em umas 4 semanas |
| Dormir | pula para amanhã | fecha o dia e mostra o resumo |

**O que precisa de cuidado:**
- **O jogo muda de ritmo.** Em meia hora hoje passam 6 dias. Com o relógio de verdade, passa meia hora. Por isso **os primeiros dias continuam rápidos,** como um prólogo, e no fim dele a vila acerta o relógio com o seu.
- **Ficar fora não castiga.** Planta pronta espera por você. Se houver ataque com o jogo fechado, os vizinhos cuidam, e uma carta conta como foi.
- **Quem só joga de noite** nunca veria o sol. Um ajuste diz a que horas a sua vila acorda.
- **A fazenda que você já tem** continua do dia em que está.
- **Mexer no relógio do celular** não tem castigo. O tempo só não anda para trás.

**Aí o aviso no celular faz sentido:** "as abóboras estão no ponto", "hoje tem festa". No máximo dois por dia, e a permissão só é pedida quando você plantar algo demorado, como o [Android recomenda](https://developer.android.com/develop/ui/views/notifications/notification-permission).

## Em que ordem

A 0.4 levou umas cinco horas e meia de trabalho meu. A 0.5 deve ficar perto disso. A 0.6 ficou maior com o relógio, porque ele mexe em planta, máquina, vizinho, ataque e festa.

| Entrega | O que vem | Pergunta que responde |
|---|---|---|
| **0.4.1** | Joystick refeito | Parou de incomodar? |
| **0.5 · Cara nova** | Aviso de colheita, HUD, rostos, animações, criação do protagonista | Está bonito e gostoso de controlar? |
| **0.6 · Todo mundo tem história** | Logo, abertura, as 48 cenas, conversa com resposta, relógio de verdade e aviso no celular | Dá vontade de saber o que acontece com eles? |

**Por que nessa ordem:** cena sem rosto não emociona. Primeiro eles aprendem a fazer cara, depois contam a história.

O que eu tinha previsto para a 0.5 e a 0.6 (sacudir árvore, sentar na rede, celular barato, inglês) vai para a 0.7 e a 0.8.
