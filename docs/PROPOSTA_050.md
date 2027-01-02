# O que você apontou, e como tratar

> 02/01/2027. **Proposta, ainda sem o seu sim.** Olhei as telas da 0.4.0, contei o que existe nos arquivos e medi o joystick dentro do APK.

## Resumo

| Você disse | O que eu achei | Tamanho |
|---|---|---|
| Joystick acompanha o dedo | Acontece até a 0.3.2. Na 0.4.0 a base fica parada | Pequeno |
| Avisar colheita pronta | Só existe uma frase de manhã, que some | Pequeno |
| HUD melhor | Tem botão demais, e os controles não parecem massinha | Médio |
| Mais variedade no protagonista | Fraco mesmo: 4 olhos quase iguais, 2 camisetas | Médio |
| Animações e detalhes | Falta principalmente **rosto**: só 2 bocas | Grande |
| Logo e história de início | Não existem | Médio |
| Vizinhos com história própria | Fala, rotina e gosto existem. **Cena, não** | Grande |

## 1. Joystick

Arrastei o dedo para longe, em quatro direções, e voltei para perto de onde encostou. O certo é andar devagar para a direita (0,4).

| Versão | O que o boneco fez |
|---|---|
| 0.3.2 | Foi para a esquerda, para baixo ou quase parou. **É o defeito que você descreveu** |
| 0.4.0 | 0,4 para a direita, nas oito vezes |

Falta fazer:
- Mostrar a **versão na tela de pausa**, para ninguém ficar na dúvida.
- A bolinha não passar mais da borda do círculo. Hoje metade dela sai, e parece que o controle foi junto.
- Opção em Ajustes: **nasce no dedo** ou **sempre no mesmo canto**, e o tamanho.

## 2. Aviso de colheita

- **Ficha no alto da tela,** com o desenho da planta e a conta: "9 prontas". Fica até você colher. Tocar nela mostra o caminho.
- **Planta pronta chama de longe:** pula e brilha. Hoje só se mexe a 2,3 metros de você.
- **Seta na beirada** quando a roça está fora da tela.
- O mesmo para **máquina que terminou** e **banca cheia**.

**No celular, com o jogo fechado, não recomendo.** O tempo da fazenda para quando você fecha, então nada fica pronto lá fora. O aviso seria só um "volte a jogar", e pediria uma permissão que o jogo hoje não pede.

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

## Em que ordem

A 0.4 levou umas cinco horas e meia de trabalho meu. Cada uma destas deve ficar perto disso.

| Entrega | O que vem | Pergunta que responde |
|---|---|---|
| **0.5 · Cara nova** | Joystick, aviso de colheita, HUD, rostos, animações, criação do protagonista | Está bonito e gostoso de controlar? |
| **0.6 · Todo mundo tem história** | Logo, abertura, as 48 cenas, conversa com resposta | Dá vontade de saber o que acontece com eles? |

**Por que nessa ordem:** cena sem rosto não emociona. Primeiro eles aprendem a fazer cara, depois contam a história.

O que eu tinha previsto para a 0.5 e a 0.6 (sacudir árvore, sentar na rede, celular barato, inglês) anda duas casas para a frente.
