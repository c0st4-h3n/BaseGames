# Plano geral: da V0 até a Play Store

> Feito em 28/12/2026, depois de validar a estética (massinha com stop motion) e o motor (Godot 4.8). As decisões marcadas com ✔ são suas. O resto é proposta minha e pode mudar. Vem do [conceito](CONCEITO.md) e do [design thinking](DESIGN_THINKING.md).

## O jogo em uma frase

**Uma fazenda de massinha que vira vila:** você produz, decora e convida bichos para morar perto, e de vez em quando protege todo mundo dos Ressecados.

## O que você decidiu

| Assunto | Decisão ✔ | O que isso muda |
|---|---|---|
| Coração do jogo | **Fazenda com a sua cara + vila viva** | Decorar e conviver ganham mais tempo. Fábrica e defesa continuam, a serviço disso |
| No ataque | Você **ajuda sem lutar** | Conserta, recarrega e espanta. Sem arma e sem barra de vida |
| Objetivo | **Mundo aberto, sem fim** | Quem puxa a pessoa são os moradores, as coleções e as estações, não uma história |
| Vila | **Cresce em volta de você** | Um mapa só: enfeitar a fazenda e enfeitar a vila é a mesma coisa |
| Moradores | **Bichos de massinha** | Cada bicho tem uma silhueta própria |
| Ataques | **De vez em quando, para todos** | Não dá para desligar. Então ele não pode castigar demais |
| Lançamento | **Médio, pago uma vez, na Play Store** | Sem anúncio e sem compra dentro |

## Como o jogo gira

```
   plantar, criar e produzir ──→ moradores pedem e trocam ──→ amizade e dinheiro
            ↑                                                        │
            │                                                        ↓
   a vila ajuda a consertar                       enfeites, roupas, casas, mais moradores
            ↑                                                        │
            │                                                        ↓
   você ajuda na defesa ←── os Ressecados vêm ←── agora tem mais coisa que você ama
```

**A ideia que une tudo:** o ataque existe para deixar a vila mais unida. Na manhã seguinte, os vizinhos aparecem para ajudar a consertar e agradecem pelo que você protegeu.

### Cinco regras que desempatam

1. **Calma de dia, tensão de noite.** Nunca as duas juntas.
2. **Todo ataque avisa**, na véspera e no dia.
3. **Perde produção, nunca perde afeto.** Morador não se machuca nem vai embora. Casa, roupa e enfeite não somem.
4. **Todo dia tem alguém esperando você:** um pedido, uma visita, uma novidade.
5. **O que virou rotina, vira máquina**, para sobrar tempo de enfeitar e conviver.

## O que entra no lançamento

| | Já existe na V0 | No lançamento | Fica para depois |
|---|---|---|---|
| **Moradores** | — | 16 bichos, com casa, rotina, amizade e pedidos | Mais moradores, visitantes raros do folclore |
| **Personagem** | 1 | Criar o seu: tom de pele, cabelo, rosto, corpo e 44 roupas | Tingir a roupa |
| **Enfeites** | 6 | Uns 80, com cores para escolher, mais caminhos e cercas | Temas novos em atualização |
| **Casas** | 1, por fora | A sua por dentro e por fora, e a dos moradores por fora | Entrar na casa dos moradores |
| **Mapa** | 32 por 24 | Umas quatro vezes maior, aberto aos pedaços | Praia, serra |
| **Plantas** | 3 | 12, três por estação | Pomar grande |
| **Famílias** | — | Vaca, galinha e ovelha são vizinhas e têm oficina: leite, ovo e lã | Mais de uma família da mesma espécie |
| **Terreno** | — | Um construtor abre terra nova; árvore e pedra viram recurso | — |
| **Produção** | 3 receitas | Umas 15, com queijo, bolo, geleia e tecido | Energia, trens |
| **Estações** | — | 4, com cor, planta e festa próprias | Clima extremo |
| **Defesa** | Besta, cerca, virote | 4 peças para montar e 3 jeitos de ajudar | Mais torres |
| **Inimigos** | Farelo e Torrão | 4 tipos e um grandão por estação | Outras facções |
| **Idiomas** | Português | Português e inglês | Espanhol |

**Fora do plano:** luta, energia que acaba, anúncio, compra dentro do jogo e multijogador.

### Os doze moradores (proposta)

Cada um cuida de uma parte do jogo. Conhecer o vizinho abre coisa nova para fazer.

| Bicho | O que faz | O que abre |
|---|---|---|
| Capivara | Padeira | Receitas de forno |
| Tatu | Ferreiro | Máquinas e consertos |
| Galinha | Carteira | Encomendas e cartas |
| Tucano | Pintor | Cores para casa e enfeite |
| Arara | Costureira | Roupas |
| Tamanduá | Jardineiro | Flores e caminhos |
| Onça | Vigia | Peças de defesa e aviso melhor |
| Preguiça | Dona da rede | Móveis para dentro de casa |
| Quati | Vendedor | Loja e feira de sábado |
| Jabuti | Contador de casos | Álbum da vila e segredos dos Ressecados |
| Sapo | Músico | Músicas e festas |
| Lobo-guará | Andarilho | Terras novas |

### O ataque, com a sua ajuda

- **Mais ou menos um por semana do jogo**, nunca em dia de festa e nunca dois seguidos.
- **Você pode:** consertar a cerca, recarregar a besta para ela atirar mais rápido e espantar um Farelo com o lampião. Quem preferir continua podendo dormir.
- **Os moradores** entram em casa, e as luzes acendem.
- **O replay continua.** Passa a gravar também o que você fez.

### Por que continuar, sem história

- **Hoje:** pedidos, colheita e uma visita.
- **Nesta semana:** a casa do próximo morador e a feira.
- **Nesta estação:** plantas, enfeites e a festa que só existem agora.
- **Sempre:** completar o álbum (moradores, receitas, roupas, enfeites) e reviver a **terra seca** em volta, que é como o mapa cresce.

## As fases

> **No 0.4 a criação acabou, a seu pedido:** bicho aqui é gente. Onde as fases abaixo dizem vaca, galinha e ovelha de criação, leia três vizinhas com família e oficina.

> Depois do 0.3.2, a ordem das próximas versões (0.4, 0.5, 0.9 e 1.0) está na [lista completa](LISTA_COMPLETA.md#a-lógica-daqui-para-a-frente). A Fase 5 virou a 0.5 e a 0.9.

Cada fase termina num **APK que você joga**. Só passa para a próxima quando a pergunta dela é respondida. **O mais arriscado vem primeiro.**

| Fase | O que você recebe | Pergunta que responde | Tempo meu |
|---|---|---|---|
| **0. V0 na mão** | O 0.2.2, já entregue | O básico está gostoso? | feito |
| **1. O primeiro vizinho** | 2 moradores, casa, pedidos, e você ajudando no ataque | Dá vontade de voltar para ver os moradores? | 4 a 6 h |
| **2. Com a minha cara** | Criar personagem, roupas, enfeites, casa por dentro, mapa maior | A pessoa enfeita sem ninguém mandar? | 6 a 9 h |
| **3. A vila viva** | Os 12 moradores, amizade, loja, feira, criação | A vila parece viva depois de cinco horas? | 8 a 12 h |
| **4. O ano inteiro** | Estações, festas, plantas, receitas e inimigos que faltam | Dá para jogar um ano do jogo sem enjoar? | 8 a 12 h |
| **5. Pronto para vender** | Celular barato, inglês, página da loja e teste fechado | Quem não conhece a gente paga e gosta? | 4 a 6 h, mais 14 dias do Google |

**As fases 1 a 4 saem juntas no [0.3.0](V030.md), a seu pedido.** O jogo delas está pronto e testado por robô. As perguntas da terceira coluna continuam abertas: só quem joga responde.

*Tempo meu é trabalho direto. Estimei pela V0, que levou umas 8 horas, e ainda não inclui o tempo de você jogar e responder. É isso que manda no calendário.*

### Fase 0 · V0 na mão
- Você joga o 0.2.2 e cola o relatório. Os APKs anteriores [abriam no lugar errado](V0.md#o-defeito-dos-apks-010-a-021), então **o jogo ainda não foi jogado num celular**.
- **Sai daqui:** se o controle está bom, se esquenta e se o ataque irrita ou anima.

### Fase 1 · O primeiro vizinho
- Capivara e Tatu, com casa que você escolhe onde pôr, rotina do dia, conversa, pedido e presente.
- Ajudar no ataque, e os vizinhos consertando de manhã.
- Todo texto separado do código, para o inglês não virar retrabalho.
- **Passa se:** 4 de cada 5 pessoas falam de um morador sem ninguém perguntar, e 4 de cada 5 dizem que o ataque deu vontade de cuidar, não de desistir.
- **Se não passar:** o ataque fica mais leve e mais raro antes de qualquer coisa nova.

### Fase 2 · Com a minha cara
- Criar o personagem, as primeiras 20 roupas, enfeites com cor, caminhos e a sua casa por dentro.
- O mapa cresce, e a terra seca volta a viver.
- **Passa se:** a pessoa gasta com enfeite sem precisar, e ninguém se perde no menu de construir.

### Fase 3 · A vila viva
- Os outros 10 moradores, níveis de amizade, cartas, loja, feira de sábado, vaca, galinha e ovelha.
- As outras 20 roupas e metade dos enfeites que faltam, trazidos pelos moradores. O resto vem com as estações, na Fase 4.
- **Passa se:** em cinco horas de jogo, conversa repetida não incomoda, e 12 moradores rodam liso no seu celular.
- **Saída de emergência:** se aqui já estiver gostoso, dá para lançar menor e entregar as estações como atualização de graça.

### Fase 4 · O ano inteiro
- Quatro estações de 14 dias. Um ano do jogo dá perto de cinco horas.
- Festas, 12 plantas, 15 receitas, 4 inimigos e o grandão de cada estação.
- O jogador automático vive três anos seguidos, para achar buraco na economia.
- **Passa se:** ninguém fica sem o que fazer no segundo ano.

### Fase 5 · Pronto para vender
- Celular barato, inglês, letra maior e cores que daltônicos distinguem.
- Conta da loja, página, vídeo, política de privacidade e preço.
- **Teste fechado do Google:** 12 pessoas por 14 dias seguidos.
- **Passa se:** nenhuma perda de progresso e nenhum travamento no teste fechado.

## O que reaproveita e o que é novo

| Aproveita da V0 | Precisa nascer |
|---|---|
| Regras separadas do visual, grade e salvamento | **Moradores:** agenda, caminho, humor e amizade |
| Produção, esteira e pesquisa | **Conversas:** falas em arquivo de dados, com memória do que aconteceu |
| Ataque, sinais e replay | **Aparência:** um esqueleto só, com peças trocáveis |
| Materiais de massinha e as 12 poses | **Mapa em pedaços**, para desenhar só o que aparece |
| Jogador automático e o teste dentro do APK | **Estações:** a mesma peça com outra cor e textura |

**Dois cuidados técnicos, já na Fase 1:**
- **Replay com a sua ajuda.** Hoje ele repete a noite só pela sorte. Vai precisar gravar também cada ação sua, no instante certo.
- **Peso na tela.** Medir com moradores andando antes de fazer os doze. Se não couber, todos continuam existindo, mas aparecem menos ao mesmo tempo.

## Quem faz o quê

Seguem os [papéis combinados](CONCEITO.md#como-vamos-desenvolver-papéis-e-subagentes). O especialista em Godot **pesquisa antes** de cada fase, e o revisor não participa da criação.

| Fase | Design | Arte | Godot | Revisor |
|---|---|---|---|---|
| 1 | Jeito e falas dos 2 | Capivara, Tatu e casas | Agenda, conversa, ajuda no ataque | Tenta quebrar replay e pedidos |
| 2 | Lista e preço dos enfeites | Personagem em peças, roupas, móveis | Criador, casa, mapa em pedaços | Tenta perder o que decorou |
| 3 | 10 moradores e amizade | 10 bichos, loja, criação | Muitos moradores ao mesmo tempo | Joga cinco horas |
| 4 | Ano, festas, equilíbrio | Estações, plantas, inimigos | Troca de estação | Joga um ano |
| 5 | Página e textos | Ícone, imagens e vídeo | Celular barato, pacote da loja | Relatório final |

**A sua parte:** jogar cada APK, dizer o que sentiu, dar a palavra final na cara de cada morador e chamar quem vai testar.

## Play Store

Conferido em 28/12/2026, nas páginas do Google:

- **Tem que nascer pago.** App que já foi grátis [não pode virar pago](https://support.google.com/googleplay/android-developer/answer/6334373). O contrário pode. Se fizermos uma demonstração, ela vai com outro nome de pacote.
- **Teste obrigatório.** Conta pessoal nova precisa de [12 pessoas testando por 14 dias seguidos](https://support.google.com/googleplay/android-developer/answer/14151465) antes de publicar. Vale juntar esses nomes desde já.
- **O Google fica com** [15% do primeiro milhão de dólares por ano](https://support.google.com/googleplay/android-developer/answer/112622). Um [modelo novo](https://support.google.com/googleplay/android-developer/answer/16954621) chega ao "resto do mundo" em 30/09/2027. O Brasil não é citado pelo nome.
- **Preço:** o Stardew aparece por [US$ 4,99 no Android](https://androidauthority.com/best-paid-android-games-2026-3685950). A minha proposta é ficar abaixo dele. O valor em reais a gente decide na Fase 5.
- **A conta da loja é sua.** Você cria e paga o cadastro. Eu preparo todo o resto.

## Riscos

| Risco | Tamanho | O que fazer |
|---|---|---|
| Calma e ataque se atrapalharem | **Alto** | É a pergunta da Fase 1. Um estúdio que [juntou fazenda e defesa de torre](https://wishguardiangame.itch.io/wish-guardian/devlog/512827/what-is-cozy) desistiu, dizendo que ficou com o pior dos dois mundos |
| Ataque obrigatório afastar quem só quer decorar | **Alto** | Regra 3, um por semana e a opção de dormir. Se o teste mostrar rejeição, volto com a ideia do modo tranquilo |
| Conversa repetida matar a vila | **Alto** | Umas 1.000 falas no total, ligadas ao que aconteceu no dia. A Fase 1 mede com só dois moradores |
| Tamanho médio demorar demais | **Alto** | Saída de emergência na Fase 3 |
| Doze moradores pesarem no celular | Médio | Medir na Fase 1, com dois |
| Celular barato não aguentar | Médio | Conseguir um emprestado até a Fase 2 |
| O APK sair diferente do projeto | Médio | Já aconteceu. Agora todo APK é aberto e testado por dentro antes de sair |

**Se precisar cortar**, sai nesta ordem: grandão de cada estação → ovelha e tecido → casa por dentro → de 12 para 8 moradores. **Nunca saem:** criar o personagem, enfeitar, os moradores com rotina, o salvamento e a cara de massinha.

## O que falta decidir

- **O nome do jogo.** "Fazenda de Massinha" é provisório. Preciso dele até a Fase 5.
- **O que o seu teste do 0.3.0 disser.** Pode mudar números, ritmo e falas antes da Fase 5.

## De onde veio

- **Morador que marca:** a Nintendo diz que os do Animal Crossing têm [silhueta reconhecível de longe e atitudes que não parecem robóticas](https://www.siliconera.com/nintendo-on-how-animal-crossing-new-horizons-lovable-villagers-were-created/).
- **Roupas na Godot:** o caminho mais usado é [um esqueleto só, trocando as peças](https://forum.godotengine.org/t/making-npcs-with-interchangeable-clothes-and-heads/145616).
- **Rotina de moradores:** há [exemplos de agenda diária na Godot](https://forum.godotengine.org/t/townlife-routines-npc-daily-schedules-opening-hours-and-needs-4-7/148618). A escolha final sai da pesquisa da Fase 1.

*Do Wish Guardian, da Nintendo e do preço do Stardew, li só o trecho que aparece na busca. As páginas do Google foram lidas inteiras ou na parte que interessa.*
