# Forcado: documento de design

*Forcado* é o garfo de estábulo com que se revira o feno. É a arma do jogador do começo ao fim.

**Em uma frase:** um duque tira um plebeu da miséria e o treina para matar quatro nobres que estão virando os bichos dos próprios brasões. O plebeu só descobre tarde que também é o bicho de alguém.

## 1. Pilares

1. **O garfo é o personagem.** Começa como ferramenta e muda de forma conforme o jogador escolhe um caminho.
2. **Todo golpe avisa.** Quem morre sabe o que deveria ter feito.
3. **O poder tem dono.** Cada força nova foi tirada de um nobre ou de um guardião.
4. **Escuro, com um riso torto.** O mundo é sério. Uma ou outra figura de comida anda por ele como se fosse normal.
5. **A aparência das fotos é lei.** Texturas pequenas e borradas, luz verde da esquerda, luar violeta da direita, névoa, malha facetada.

## 2. Mundo

Há trinta anos, na Grande Fome, as casas nobres fizeram **a Jura**: juraram sobre os brasões que os animais pintados ali comeriam antes do povo. Os animais aceitaram. Saíram dos escudos e estão com fome desde então. Cada família vai virando o bicho que carrega, e cada uma tem um **guardião**, o primeiro animal que saiu do escudo.

| Casa | Terra | O que tirou do povo | Guardião | Nobre |
|---|---|---|---|---|
| **Javali** | A Coutada, floresta de caça proibida | a carne | **Montaria**, javali gigante com uma sela vazia | **Barão Teobaldo Varrasco** |
| Sapo | Brejo com casarão afundado | a água | Sapo-touro de armadura | Viscondessa Papada |
| Coruja | Torre de vitrais | a noite e o sono | Coruja sem cabeça | Conde Estrige |
| Lampreia | Castelo alagado | os filhos (o recrutamento) | Enguia de cota de malha | Marquesa de Ventosa |
| **?** | O Solar do Escudo Raspado | — | — | **Duque Alarico** |

Coutada e montaria são palavras medievais reais: a primeira era a mata onde o povo não podia caçar, e a segunda, a caça ao javali. Varrasco é o porco macho.

### O mapa

O mundo é um terreno só, sem tela de carregamento e sem borda. A Vila de Poeira fica no meio porque ali se cruzam as **estradas da talha**: cada casa abriu uma para levar embora o que tirava do povo. Seguir uma estrada é seguir uma dívida. As coordenadas e os traçados estão em `web/mapa.js`.

| Direção | Terra | Estrada | O que se vê no caminho | No fim |
|---|---|---|---|---|
| Leste | **O Domínio do Duque** | Subida do Canil; Estrada Branca | álamos mortos em fila, cascalho varrido, estátuas de cão sem rosto | o **Canil** (início) e o portão do **Solar do Escudo Raspado** (final) |
| Centro | **Os Campos da Talha** | todas | trigo podre, espantalhos, cruzeiros, o moinho sem vento, o morro da forca | a **Vila de Poeira** |
| Noroeste | **A Mata do Javali** | Estrada da Caça; Alameda das Presas | cerca de toras da Coutada, armadilhas, caçadores à solta | a **Coutada** e o **Pavilhão de Caça** (Barão) |
| Nordeste | **A Serra da Vigília** | Subida da Vigília | pedra nua, menires, totens de coruja, sinos sem corda | a **Torre da Vigília** (Coruja) |
| Sudoeste | **O Brejo da Sede** | Estrada da Sede; O Dique | poços lacrados, barcos presos na lama, luz verde | o **Casarão da Sede** (Sapo) |
| Sul | **A Enchente** | Caminho dos Filhos | telhados fora d'água, jaulas de recruta | o **Castelo da Enchente** (Lampreia) |
| Sudeste | **Terra Raspada** | Estrada Raspada | cinza, chaminés em pé, nenhuma placa | **Cardal**, a vila queimada |
| Além | **Os Ermos** | nenhuma | paisagem sorteada, sempre a mesma no mesmo lugar | não acaba |

**Como a história usa o mapa**

1. Alarico dá a **Carta das Terras** ao fim do treino. Ela mostra as quatro casas e tem um pedaço **raspado a faca**, a sudeste. Ele diz que foi rato.
2. O jogador desce a pé do Canil à Vila e vê as torres das outras casas no horizonte, sempre na direção certa. O caminho está aberto para qualquer lado desde o primeiro minuto.
3. A ordem das casas é imposta pelas **portas**, não por paredes invisíveis. A porta de cada nobre só abre quando o guardião dele cai. As casas do Sapo, da Coruja e da Lampreia têm a porta à vista, com a cera do Javali já pedida no batente: é o gancho das próximas versões.
4. **Cardal** pode ser achada desde o começo por quem sair da estrada. Lá está o garfo fincado com uma coleira da tela de título. A coleira tem o brasão raspado do duque. Ninguém comenta; só o Monge, se perguntado, baixa a chama.
5. A estrada mais larga que sai de Cardal vai dar no Solar. Quem seguir a pé entende antes da virada.
6. Os caçadores do Barão andam pela mata e pelos campos até ele cair. Quanto mais longe da vila, pior a companhia.

### A virada (só depois da segunda casa)

O duque raspou o próprio escudo e diz que recusou a Jura. É mentira. O animal dele é o **cão**, e todo nobre tem um guardião. O dele é o jogador. Alarico queimou a vila do plebeu, levou a criança para o canil e a criou. Por isso chama o jogador de **Cria**.

**Pistas nesta versão, nunca explicadas:** o treino acontece num canil; o escudo tem marcas de garra sob a raspagem; o Cavaleiro Chaleira já foi "Cria" antes; Montaria fareja o jogador e hesita antes de lutar; o Barão, ao morrer, pergunta quem está segurando a coleira.

## 3. Personagens

| Quem | Papel | Voz |
|---|---|---|
| **Cria** (jogador) | Plebeu criado no canil. Não fala; só escolhe respostas curtas. | seca |
| **Duque Alarico** | Mestre e último chefe. Alto, magro, luvas de couro, manto cinza, sorriso gentil. | calmo, elogia como quem elogia um cachorro |
| **Dita**, a ferreira | Perdeu o irmão para a caçada. Reforça o dano do garfo por cobres. | direta, sem paciência |
| **Ama Quitéria** | Mãe de Jonas, levado como presa. Missão secundária. | cansada, orgulhosa |
| **Jonas** | Menino preso numa gaiola da Coutada. | fala demais quando tem medo |
| **Monge de Cera** | Dono dos altares de vela: descanso, nível e árvore do garfo. | breve, porque está acabando |
| **Caranguejo-Torre** | Mercador. | reclama da umidade e do aluguel |
| **Cavaleiro Chaleira** | Rival opcional, na ponte. Foi a Cria anterior do duque. | cortês, triste, ferve quando se irrita |

Os três últimos são as figuras estranhas de comida e cera. Não entram outras.

## 4. Progressão

**Três fontes de força, três moedas:**

1. **Nível**, pago com **cobres** (caem dos inimigos). Sobe um atributo por vez: Vida (+12), Fôlego (+8), Força (+6% de dano) ou Óleo (+10). Custo: `60 + 25 × nível`. Ao morrer, os cobres ficam no chão, no lugar da morte, e podem ser buscados uma vez.
2. **Árvore do garfo**, paga com **lascas de brasão** (guardião, duelo, segredos, missão, e uma a cada 3 níveis).
3. **Selo da casa**, tirado do nobre. Vale para qualquer caminho e abre o mapa. Javali: **Investida** (F), que atravessa inimigos e quebra barricadas.

### Árvore

O garfo começa como **Forcado de Estábulo**: dois dentes, cabo de madeira, estocada simples, golpe pesado e bloqueio. O primeiro nó de cada ramo dá uma forma nova. Quem tem mais de uma forma troca com 1, 2, 3 e 4. O modelo do garfo muda a cada nó comprado do ramo.

| Custo | **Guerreiro**: Forcado de Guerra | **Assassino**: Ferrão | **Mago**: Candelabro |
|---|---|---|---|
| 1 | **Dentes de Ferro** (forma). Três dentes largos. Combo de 3, o último esmaga. O pesado quebra guarda. | **Dente Fino** (forma). Duas lâminas curvas. Combo de 4 rápido. Pelas costas, dano ×2,5. | **Dentes Acesos** (forma). Chamas verdes nas pontas. Combo de 3 com alcance de fogo. Botão direito lança Brasa (óleo). |
| 1 | **Aparo**. Bloquear no instante certo prende a arma do inimigo e abre um contragolpe ×2,5. | **Passo de Raposa**. Esquiva dupla e mais barata. Esquiva perfeita deixa o tempo lento, e o golpe seguinte é crítico. | **Laço de Luz**. Segurar o botão direito põe um círculo no chão que prende por 2 s. |
| 2 | **Couro Grosso**. Bloqueio não deixa passar dano, e o golpe pesado não é interrompido. | **Arremesso**. Botão direito lança um dente. Três cargas, recuperadas dos corpos. Interrompe golpes. | **Fogo-fátuo**. Duas chamas giram ao redor e atacam sozinhas. |
| 2 | **Colheita**. Segurar mais tempo o pesado dá um giro completo que derruba os pequenos. Matar devolve fôlego. | **Sombra**. Agachado, é visto a um terço da distância. Golpe pelas costas em quem não viu mata inimigo comum. | **Clarão**. O pesado vira uma explosão em cone que cega o grupo. |
| 3 | *trancado: selo do Sapo* | *trancado: selo da Coruja* | *trancado: selo da Lampreia* |

Há cerca de 12 lascas nesta versão. Os quatro nós de um ramo custam 1, 2, 2 e 3 (8 no total). Dá para completar um ramo e provar outro.

### O corpo

Os braços na tela contam a história: trapos e mãos enfaixadas no começo; **ombreira e braçal de couro de javali com presa de ouro** no braço direito depois do Barão.

## 5. Combate

**Referência de tempo** (artigos em Fontes): percepção e reação levam cerca de 240 ms; um aviso bom de chefe dura de 1 a 1,5 s; a janela para punir precisa caber pelo menos um combo.

| Regra | Valor |
|---|---|
| Aviso mínimo (início até o impacto), inimigo comum | 0,50 s |
| Aviso de golpe forte ou de chefe | 0,8 a 1,4 s |
| Golpe rápido depois de outro (sequência) | no mínimo 0,34 s |
| Janela ativa do golpe | 0,06 a 0,14 s |
| Recuperação que o jogador pode punir | 0,7 a 1,6 s |
| Dois golpes do mesmo inimigo | silhueta de preparação bem diferente |
| Atacando ao mesmo tempo | no máximo 2 inimigos comuns |
| Giro do inimigo durante o golpe | para antes do impacto, para a esquiva funcionar |

- **Fôlego:** leve 13, pesado 26, esquiva 22, corrida 14/s. Volta 34/s depois de 0,5 s.
- **Postura:** todo inimigo tem uma barra escondida. Quando quebra, ele fica **aberto** por 1,6 s (chefe: 2,8 s) e leva dano ×1,5.
- **Cura:** 4 pães, 45 de vida cada, 1,1 s comendo. Os altares recarregam.
- **Esquiva:** 0,30 s de invulnerabilidade.

**Meta de dificuldade (média):** guardião em 2 ou 3 tentativas, Barão em 2 a 4, para quem nunca viu o jogo. Inimigo comum tira de 12 a 26 de vida por erro.

### O que faz o golpe do jogador pesar

Antecipação curta (60 a 100 ms), aceleração forte, impacto que **para** (40 a 90 ms), rastro na ponta, câmera que acompanha o lado do golpe, garfo que "prende" no alvo por um instante, retorno com sobra. Os dois braços e o corpo participam. O peso do garfo atrasa em relação ao mouse.

## 6. Casa do Javali: a primeira entrega

Meta: 30 a 45 minutos.

1. **Canil do Duque** (tutorial): Alarico ensina andar, golpe leve, pesado, bloqueio e esquiva num espantalho. Depois solta um sabujo. Dá a primeira lasca.
2. **Vila de Poeira** (centro): Dita, Ama Quitéria, Caranguejo-Torre, o altar do Monge.
3. **A Coutada** (floresta): estrada com batedores; clareira dos laços, com armadilhas e um besteiro no jirau; canil de caça com sabujos e a gaiola de Jonas; encruzilhada com altar, antes da ponte; ponte do Cavaleiro Chaleira (duelo opcional); acampamento do monteiro, com altar e atalho; círculo de pedra de **Montaria**.
4. **O Pavilhão de Caça**: pátio, salão de troféus, altar e a sala do **Barão**.
5. **Volta ao Canil**: o duque pendura o selo na parede. Faltam três.

### Inimigos

| Inimigo | Vida | Golpes | O que ensina |
|---|---|---|---|
| **Batedor**: camponês forçado a espantar a caça, com matraca, tocha e saco na cabeça | 38 | pancada, estocada dupla, trompa que chama outros | tempo e prioridade |
| **Sabujo**: cão de caça de couros costurados | 30 | bote, mordida dupla, finta com recuo; ronda em círculos | esquivar para o lado |
| **Besteiro**: capuz de falcão, besta de osso | 32 | tiro mirado, tiro rápido em movimento, coice de perto | cobertura e aproximação |
| **Monteiro**: caçador grande, com pele de javali e lança de cruzeta | 120 | estocada longa, varrida, golpe de cima, investida; tem guarda | quebrar guarda, punir |
| **Cavaleiro Chaleira** (duelo) | 260 | concha de cima, varrida de escudo, jato de vapor, investida, fervura (segunda metade) | revisão de tudo |

### Montaria, o guardião (620 de vida)

Javali do tamanho de uma carroça, brasão marcado no flanco, lanças antigas cravadas no lombo e uma sela vazia com arreios de ouro.

- **Fase 1:** investida (bate numa pedra e fica tonto: a grande chance), presada para cima, giro de flanco, coice, pisão com onda no chão.
- **Fase 2 (55%):** a sela se mexe e correntes a puxam como rédeas. Investida dupla em curva, chuva de lanças do lombo, urro que apaga as tochas.
- **Pedras:** cinco, e cada uma quebra depois de uma batida.

### Barão Teobaldo Varrasco (780 de vida)

Enorme, casaca de caça bordada, rosto a meio caminho do focinho, presas de ouro fundidas nas próprias presas, lança partida e trompa.

- **Fase 1, o caçador:** estocada com passo, varrida ampla, sequência de três, arremesso de laço que puxa, trompa que chama dois sabujos (uma vez).
- **Fase 2 (50%), a caça:** quebra a lança no joelho e luta curvado, com presas e punhos. Investida com cabeçada, sequência de punhos no chão, agarrão (forte e bem avisado), salto que derruba os lustres.
- **Fala final:** "Boa caçada, bicho. Quem... quem está segurando a sua coleira?"

## 7. Depois desta versão

Cada casa segue o mesmo molde: uma terra, quatro inimigos, um guardião, um nobre, um selo e um nó final num ramo. A ordem Sapo, Coruja e Lampreia fica livre depois do Javali. A virada acontece ao entregar o terceiro selo, e o Solar do Escudo Raspado é o final.

## Fontes

- [Anatomy of an Enemy Attack in Dark Souls 3](https://www.gamedeveloper.com/game-platforms/anatomy-of-an-enemy-attack-in-dark-souls-3): fases do golpe, tempo de reação, janela ativa curta.
- [Boss Design: tips from a combat designer](https://gamedeveloper.com/design/opinion-boss-design---tips-from-a-combat-designer): avisos de 1 a 1,5 s, avisos que não se confundem, janela do tamanho de um combo.
- [5 tips for first-person face punching](https://gamedeveloper.com/design/5-tips-for-first-person-face-punching): profundidade vem da resposta a cada ação do inimigo.
- [Juicing up your game attacks](https://gdquest.com/library/juicy_attack) e [The 12 principles of animation in video games](https://www.gamedeveloper.com/production/the-12-principles-of-animation-in-video-games): antecipação, rastro e parada no impacto.
- [Making Sense of Metroidvania Game Design](https://www.gamedeveloper.com/design/making-sense-of-metroidvania-game-design): poder novo que também abre caminho.
- [Banal rights](https://en.wikipedia.com/wiki/Banal_rights) e [Jacquerie](https://en.wikipedia.com/wiki/Jacquerie): monopólios senhoriais e revoltas camponesas.
