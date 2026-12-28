# Plano da V0

> Feito em 27/12/2026. A V0 termina num **APK** que você instala no celular e manda para outras pessoas testarem. Vem do [design thinking](DESIGN_THINKING.md) e segue a [arquitetura](ARQUITETURA.md) e o [guia visual](GUIA_VISUAL.md). O [Marco 0](MARCO_0.md) passou em 28/12/2026: 72 quadros por segundo no pior ataque, 67 já quente. O [Marco 1](MARCO_1.md) e as etapas 2 a 5 estão feitos e juntos no APK final: o que tem, como instalar, o roteiro de teste e os resultados estão em **[V0](V0.md)**. O primeiro APK que abre o jogo de verdade é o **0.2.2**: os anteriores abriam no ambiente de teste.

## O que a V0 é

**Dez dias numa fazenda, cerca de 50 minutos, três ataques.** A pessoa começa na enxada, termina com uma pequena produção automática e, no meio, apanha, assiste ao replay e melhora a defesa.

Ela existe para responder uma pergunta: **esse ciclo diverte o bastante para querer mais dez dias?**

## Escala

| | Entra na V0 | Fica para depois |
|---|---|---|
| **Mapa** | 1 fazenda, de 32 por 24 quadrados | Vila, cidade, expansão |
| **Personagem** | 1, com andar, usar a enxada, plantar, regar, colher, carregar, construir, comemorar e dormir | Criar personagem, roupas |
| **Bichos** | A vaca, que também é o alarme | Criação, leite, outros bichos |
| **Cultivos** | Repolho, milho, abóbora | Estações, outros cultivos |
| **Cadeias** | Milho → fubá → broa; abóbora → doce | Cadeias longas, pecuária |
| **Construções** | Caixote, laboratório, moinho, forno, esteira, irrigador | Energia, trens, robôs |
| **Pesquisa** | 4 pesquisas | Árvore grande |
| **Defesa** | Besta, virote de pedra, cerca | Mais torres, armadilhas |
| **Inimigos** | Farelo (pequeno) e Torrão (grande) | Chefes, outras facções |
| **Ataques** | 3, à noite, com sinal e replay | Ataques de dia, eventos |
| **Decoração** | 6 peças, livres na mesma grade | Loja, interior da casa |
| **Aparelho** | Android, na horizontal, sem internet | iPhone, PC, Play Store, nuvem |

**Sem:** energia que acaba, romance, pesca, mina, multijogador, anúncio e compra.

**Se precisar cortar**, sai nesta ordem: 3 das 6 decorações → irrigador → ver o ataque acordado → virote de pedra. Se o virote sair, as raspas passam a pesquisar a segunda besta, porque resto de inimigo servir no laboratório já está decidido. **Nunca saem:** uma cadeia completa, os três ataques, o sinal, o replay, o salvamento e a cara de massinha.

## Regras da V0

*Tudo aqui é proposta. Os números saíram de duas contas que dá para rodar de novo: [economia](ferramentas/economia_v0.py) e [combate](ferramentas/combate_v0.py). São um bom ponto de partida, não a versão final: o ajuste de verdade é no Marco 4, com o jogo na mão.*

### Tempo
- Dez dias. Cada um tem **4 minutos de dia e 1 de noite**. Dá para dormir antes e pular a noite, e as máquinas seguem trabalhando. Quem não deita dorme sozinho quando a noite acaba, sem castigo.
- O jogo pausa ao abrir menu, construir ou sair do app.

### Plantar
- A **enxada** abre o canteiro, uma vez só. Depois é plantar, regar e colher.
- Planta sem água **não cresce naquele dia**, mas não morre.
- Começa com terra para **12 canteiros**: 6 já abertos, com repolho no ponto, e 6 para abrir com a enxada. Mais 6 custam 20 moedas, até 36.
- Canteiro vazio pode ser tapado de graça, para quem errou o lugar.
- O **regador** não ocupa lugar na barra: perto de uma planta com sede, o botão de ação já vira Regar.

| Cultivo | Semente | Fica pronto em | Vende por |
|---|---|---|---|
| Repolho | 2 | 1 dia regado | 8 |
| Milho | 4 | 2 dias regados | 16 |
| Abóbora | 8 | 3 dias regados | 36 |

### Produzir e vender
- A colheita vai para a **mochila**, que não enche. A barra da tela mostra só ferramentas e sementes.
- O **caixote** fica ao lado da casa. Ele guarda, vende na hora e vende semente.
- **Sem esteira**, a pessoa leva o milho até o moinho, pega o fubá e leva ao forno.
- **Com esteira**, o que está no caixote anda sozinho: caixote → moinho → forno → caixote. É a primeira grande virada do jogo.

| Receita | Onde | Tempo | Vende por |
|---|---|---|---|
| 1 milho → 1 fubá | Moinho | 15 s | 26 |
| 2 fubás → 1 broa | Forno | 25 s | 70 |
| 1 abóbora → 1 doce | Forno | 25 s | 64 |

### Pesquisa e construção

O laboratório já vem na fazenda. Pesquisar gasta **derivados e raspas**; construir gasta **dinheiro**. O jogador começa com 90 moedas e 6 sementes de repolho.

| | Pesquisa custa | Construir custa |
|---|---|---|
| Moinho | já sabe | 60 |
| Besta | já sabe, e a primeira é de graça | 50 |
| Cerca | já sabe | 15 o lote de 6 |
| Decoração | já sabe | 20 cada |
| Forno | 2 fubás | 60 |
| Esteira | 2 fubás (depois do forno) | 30 o lote de 6 |
| Irrigador, para 24 canteiros | 1 doce | 60 |
| Virote de pedra, para todas as bestas | 5 raspas secas | 40 |

O que a conta mostra:

- **Jogador mediano:** moinho no dia 1, forno no 4 ou 5, esteira entre o 4 e o 7, irrigador até o 7 e virote até o 8, antes do último ataque.
- **Dá para reagir:** na manhã depois de cada ataque, ele consegue comprar ao menos uma cerca, e quase sempre uma besta.
- **A automação devolve tempo, não moedas.** Do dia 6 em diante, sobram uns 54 segundos livres por dia, contra 2 sem máquinas, com quase o mesmo dinheiro no fim. O teste precisa dizer se isso *parece* recompensa.
- **Pontos a vigiar:** quem joga com dificuldade às vezes fica sem moeda depois do segundo ataque, e quem é experiente termina com dinheiro sobrando.

### Ataques

| | Quando | Quem vem | Para quê |
|---|---|---|---|
| 1º | Noite 3 | 4 Farelos | Ensinar: perde pouco, apresenta o replay |
| 2º | Noite 5 ou 6 | 8 Farelos e 2 Torrões | Mostrar que cada um tem um alvo |
| 3º | Noite 8 ou 9 | 14 Farelos e 4 Torrões, por dois lados | Prova final |

- **Sinal em duas etapas.** Na **véspera**, pegadas secas na borda da fazenda, do lado de onde vêm. No **dia**, a vaca fica inquieta desde a manhã, olha para aquele lado, e aparece o aviso na tela.
- **Começa ao anoitecer** e cabe no minuto da noite. Durante o ataque não dá para colher nem construir: acordado, a pessoa assiste.
- **Farelo** estraga uma planta e vai embora. Com menos de duas plantas na roça, rouba até 5 itens do caixote. **Torrão** racha uma máquina e vai embora. Se não houver máquina, derruba uma cerca.
- **Limite do estrago:** no máximo metade da plantação. Casa, vaca, bestas e dinheiro não são tocados. Decoração no caminho cai e volta sozinha de manhã. *(Mudou ao fazer: se não caísse, um anel de vasos pararia qualquer ataque.)*
- **Máquina rachada** não produz naquela noite e para até ser consertada. Custa **2 raspas secas**, ou 15 moedas para quem não tem.
- **Raspa seca:** cada inimigo derrotado deixa 1.
- **Reforçar sempre é possível:** mudar bestas e cercas de lugar é **de graça**, e cerca quebrada volta sozinha de manhã.
- **De manhã:** resumo do estrago e botão de replay. Dentro do replay, "Reforçar aqui" leva direto ao ponto escolhido.

Números iniciais do combate:

| | Vida | Velocidade | O que faz |
|---|---|---|---|
| Farelo | 2 | 1,1 m/s | Estraga uma planta em 4 s |
| Torrão | 9 | 0,55 m/s | Racha uma máquina em 8 s |
| Besta | não quebra | 1 tiro a cada 2,2 s | 1 de dano, alcance de 5 m. Com virote, 2 de dano |
| Cerca | 40 | — | Perde 1 por segundo com Farelo e 3 com Torrão |

| Ataque | Defesa | Derruba | Perde |
|---|---|---|---|
| 1º | 1 besta | 3 de 4 | 1 planta |
| 2º | 1 besta | 4 de 10 | 4 plantas e 2 máquinas |
| 2º | 2 bestas | 9 de 10 | 1 máquina |
| 3º, em cada lado | 1 besta e cerca | 5 de 9 | 2 plantas e 2 máquinas |
| 3º, em cada lado | 1 besta, cerca e virote | 9 de 9 | nada |

Essa conta supõe os inimigos em linha reta e a besta bem colocada. No jogo, o lugar da besta vai pesar mais.

### Fim
Ao dormir no dia 10, aparece a fazenda em câmera lenta, os números da partida e a pergunta: "Se tivesse mais dez dias, você jogaria agora?". Depois dá para seguir jogando livre. *(Mudou ao fazer: os Ressecados voltam a cada três noites, senão a defesa montada perderia a função.)*

---

## Etapas

Cada marco termina com um **APK que você abre no celular**. Só passa para o próximo quando o critério é atendido. Tamanho: **P**, **M** ou **G**, comparando uma etapa com a outra.

### Marco 0 · Prova no celular (G)
**Pergunta:** a massinha em stop motion roda bem num celular de verdade?

- Projeto criado, testes automáticos e APK saindo por comando, já com o nome do pacote e a chave definitivos.
- Arte mínima: personagem com esqueleto e um ciclo de andar, e de 4 a 6 poses do Farelo e do Torrão. Pode ser provisória.
- Uma cena: personagem andando, plantação, 18 Ressecados com troca de pose, luz de dia e de noite, desfoque.
- Medidor de quadros por segundo e botões para ligar e desligar cada efeito.
- Conferir de novo a regra do Google para instalar APK direto.
- **Passa se:** você instala, a cara é de massinha e mantém 30 quadros por segundo.
- **Se não passar:** corta efeitos na [ordem combinada](ARQUITETURA.md#desempenho-no-celular). Se ainda assim não der, a gente repensa a escala **antes** de construir o jogo.

### Marco 1 · Um dia na fazenda (M)
- Direcional, botão de ação com mira automática, câmera, grade, enxada, plantar, regar, colher, caixote, dormir e salvar.
- **Passa se:** alguém que nunca viu colhe e planta em um minuto, e fechar o app não perde nada.

### Marco 2 · A fazenda que trabalha sozinha (G)
- Construir na grade, moinho, forno, esteira, irrigador, laboratório e 3 das 4 pesquisas. O virote depende das raspas e vem no Marco 3.
- **Passa se:** uma abóbora sai do caixote e volta como doce sem ninguém carregar, e o jogador automático atinge as metas da economia, ainda sem ataque.

### Marco 3 · A noite (G)
- Sinais, Farelo e Torrão, caminhos, besta, cerca, virote, raspas, estrago, resumo da manhã e replay.
- **Passa se:** o mesmo ataque repete igual cem vezes, dá para explicar por onde entraram só assistindo ao replay, e o jogador automático atinge as metas **com** ataque.

### Marco 4 · Equilíbrio e carinho (M)
- Calibrar o combate com partidas automáticas, decoração, sons, música, começo guiado e tela final.
- **Passa se:** a partida de dez dias se joga do início ao fim, sem travar.

### Marco 5 · APK da V0 (P)
- Revisão independente, correções, teste com pessoas e ajuste final.
- **Entrega:** `massinha-v0.apk`, instruções de instalação e um resumo do que os testes mostraram.

### Quem faz o quê

Segue os [papéis combinados](CONCEITO.md#como-vamos-desenvolver-papéis-e-subagentes). O especialista em Godot **pesquisa antes** de cada marco.

| Marco | Godot | Arte | Design | Revisor |
|---|---|---|---|---|
| 0 | Materiais, poses, APK | Esqueleto e andar do personagem, poses provisórias dos Ressecados, cenário que já existe | — | Mede o desempenho |
| 1 | Controles, grade, salvamento | Ações do personagem, estágios das plantas, caixote | Textos e ritmo do dia | Tenta perder progresso |
| 2 | Produção e pesquisa | Forno, irrigador, laboratório, itens | Tabelas de dados | Tenta travar a esteira |
| 3 | Ataque e replay | Poses finais dos Ressecados, máquina rachada | Ondas e sinais | Procura replay diferente do original |
| 4 | Ajustes | Decoração, efeitos | Equilíbrio | Joga a partida inteira |
| 5 | Correções | Ícone do app | Roteiro do teste | Relatório final |

Nos marcos 1 a 4, arte e código andam **ao mesmo tempo**: o código usa um modelo provisório até a arte chegar.

---

## Teste com pessoas

De 5 a 8 pessoas, com pelo menos duas que joguem fazenda e duas que não.

1. Entregar o celular e dizer só: "Joga aí, vai falando o que está pensando."
2. **Não ajudar.** Anotar onde travou.
3. Depois do primeiro ataque: "O que aconteceu? O que você vai fazer agora?"
4. No final: "Se tivesse mais dez dias, você jogaria agora?" e "O que você mudaria primeiro?"

O jogo anota no próprio aparelho os fatos importantes, como quando fez a primeira broa, se viu o replay e se mudou a defesa. No fim, um botão **Copiar relatório** deixa a pessoa mandar para você. Nada sai do celular sozinho. As metas estão em [Testar](DESIGN_THINKING.md#5-testar).

## Riscos

| Risco | Tamanho | O que fazer |
|---|---|---|
| Massinha pesada demais no celular | Alto | É o Marco 0, antes de tudo |
| O ataque irritar em vez de motivar | Alto | Limite de estrago, sinal claro, e a H3 no teste |
| Escopo crescer no meio | Alto | Ideia nova vai para o conceito, não para a V0 |
| Replay sair diferente do que aconteceu | Médio | Teste automático desde o primeiro dia do Marco 3 |
| A regra do Android mudar no meio | Médio | Conferir no Marco 0 e ter a conta gratuita como saída |
| Construir em quadrados pequenos com o dedo | Médio | Zoom ao construir, prévia do alcance e botão de confirmar |
| Muito modelo para produzir | Médio | As peças já nascem de código no Blender; reaproveitar |
| Perder a chave que assina o APK | Baixo | Guardar uma cópia fora do repositório desde o Marco 0 |

## Instalar o APK

1. Abrir o arquivo no celular e permitir "instalar apps desconhecidos" para o app que abriu o arquivo.
2. Tocar em instalar.

Hoje o APK instala normal. O Google vai ampliando ao longo de **2027** a exigência de desenvolvedor verificado, e o que fazer quando isso chegar está no [Marco 0](MARCO_0.md#instalar-o-apk-em-2027).

## O que falta você decidir

- **A V0 precisa rodar também em celular barato?** O seu passou com folga, mas um aparelho de entrada tem perto de dez vezes menos força gráfica. Detalhes no [resultado do Marco 0](MARCO_0.md#resultado).

Decidido em 28/12/2026: os inimigos são os **Ressecados** e, na V0, o jogador **só monta a defesa**.
