# Plano da V0

> Feito em 27/12/2026. A V0 termina num **APK** que você instala no celular e manda para outras pessoas testarem. Vem do [design thinking](DESIGN_THINKING.md) e segue a [arquitetura](ARQUITETURA.md) e o [guia visual](GUIA_VISUAL.md). **Nada aqui começou a ser feito.** O jogo só começa depois do seu "sim".

## O que a V0 é

**Dez dias numa fazenda, cerca de 50 minutos, três ataques.** A pessoa começa na enxada, termina com uma pequena produção automática e, no meio, apanha, assiste ao replay e melhora a defesa.

Ela existe para responder uma pergunta: **esse ciclo diverte o bastante para querer mais dez dias?**

## Escala

| | Entra na V0 | Fica para depois |
|---|---|---|
| **Mapa** | 1 fazenda, de 32 por 24 quadrados | Vila, cidade, expansão |
| **Personagem** | 1, com andar, colher, plantar, regar, construir, comemorar e dormir | Criar personagem, roupas |
| **Bichos** | A vaca, que também é o alarme | Criação, leite, outros bichos |
| **Cultivos** | Repolho, milho, abóbora | Estações, outros cultivos |
| **Cadeias** | Milho → fubá → broa; abóbora → doce | Cadeias longas, pecuária |
| **Máquinas** | Moinho, forno, esteira, irrigador | Energia, trens, robôs |
| **Pesquisa** | 4 pesquisas | Árvore grande |
| **Defesa** | Besta, virote de pedra, cerca | Mais torres, armadilhas |
| **Inimigos** | Farelo (pequeno) e Torrão (grande) | Chefes, outras facções |
| **Ataques** | 3, à noite, com sinal e replay | Ataques de dia, eventos |
| **Decoração** | 6 peças, livres na mesma grade | Loja, interior da casa |
| **Aparelho** | Android, na horizontal, sem internet | iPhone, PC, Play Store, nuvem |

**Sem:** energia que acaba, romance, pesca, mina, multijogador, anúncio e compra.

**Se precisar cortar**, sai nesta ordem: 3 das 6 decorações → irrigador → ver o ataque acordado → virote de pedra. **Nunca saem:** uma cadeia completa, os três ataques, o sinal, o replay, o salvamento e a cara de massinha.

## Regras da V0

*Propostas. Os preços vieram do [simulador](ferramentas/economia_v0.py). Os números de combate são chute inicial e só serão calibrados no Marco 4.*

### Tempo
- Um dia dura **4 minutos**, e a noite dura **1**. Dá para dormir antes e pular a noite, que as máquinas seguem trabalhando.
- O jogo pausa ao abrir menu, construir ou sair do app.

### Produção

| Cultivo | Semente | Fica pronto em | Vende por |
|---|---|---|---|
| Repolho | 2 | 1 dia | 8 |
| Milho | 4 | 2 dias | 16 |
| Abóbora | 8 | 3 dias | 36 |

| Receita | Onde | Tempo | Vende por |
|---|---|---|---|
| 1 milho → 1 fubá | Moinho | 15 s | 30 |
| 2 fubás → 1 broa | Forno | 25 s | 70 |
| 1 abóbora → 1 doce | Forno | 25 s | 64 |

### Pesquisa e construção

O laboratório já vem na fazenda. Pesquisar gasta **derivados**; construir gasta **dinheiro**.

| | Pesquisa custa | Construir custa |
|---|---|---|
| Moinho | já sabe | 60 |
| Besta | já sabe, e a primeira é de graça | 60 |
| Cerca | já sabe | 30 o lote de 6 |
| Decoração | já sabe | 20 cada |
| Forno | 2 fubás | 80 |
| Esteira | 2 fubás (depois do forno) | 30 o lote de 6 |
| Irrigador | 2 doces | 70 |
| Virote de pedra | 6 raspas secas + 1 broa | 60 por besta |

O jogador começa com **100 moedas** e 6 repolhos plantados. No simulador, um jogador mediano chega ao **moinho no dia 1, forno no 6, esteira no 7, irrigador e virote no 9**. Quem joga com dificuldade consegue fazer broa, mas não chega ao irrigador. É o ponto a vigiar no teste.

### Ataques

| | Quando | Quem vem | Para quê |
|---|---|---|---|
| 1º | Noite 3 | 4 Farelos | Ensinar: perde pouco, apresenta o replay |
| 2º | Noite 5 ou 6 | 8 Farelos e 2 Torrões | Mostrar que cada um tem um alvo |
| 3º | Noite 8 ou 9 | 14 Farelos e 4 Torrões, por dois lados | Prova final |

- **Sinal:** no dia do ataque, a vaca fica inquieta e olha para o lado de onde vem. Aparecem farelos secos no chão, daquele lado.
- **Farelo:** rápido e fraco, vai na plantação. **Torrão:** lento e resistente, vai nas máquinas.
- **Limite do estrago:** no máximo metade da plantação por ataque. Máquina racha e para até consertar (15 moedas), mas nunca some. Casa, vaca e dinheiro não são tocados. Decoração lasca e o conserto é de graça.
- **Raspa seca:** cada inimigo derrotado deixa 1.
- **De manhã:** resumo do estrago, botão de replay e o botão "Reforçar aqui", que leva direto ao lugar por onde entraram.

### Fim
Na manhã do dia 10 aparece a fazenda em câmera lenta, os números da partida e a pergunta: "Se tivesse mais dez dias, você jogaria agora?". Depois dá para seguir jogando livre, sem novos ataques programados.

---

## Etapas

Cada marco termina com um **APK que você abre no celular**. Só passa para o próximo quando o critério é atendido. Tamanho: **P**, **M** ou **G**, comparando uma etapa com a outra.

### Marco 0 · Prova no celular (M)
**Pergunta:** a massinha em stop motion roda bem num celular de verdade?

- Projeto criado, testes automáticos e APK saindo por comando.
- Uma cena: personagem andando, plantação, 18 Ressecados com troca de pose, luz de dia e de noite, desfoque.
- Medidor de quadros por segundo e botões para ligar e desligar cada efeito.
- **Passa se:** você instala, a cara é de massinha e mantém 30 quadros por segundo.
- **Se não passar:** corta efeitos na [ordem combinada](ARQUITETURA.md#desempenho-no-celular). Se ainda assim não der, a gente repensa a escala **antes** de construir o jogo.

### Marco 1 · Um dia na fazenda (M)
- Direcional, botão de ação com mira automática, câmera, grade, plantar, regar, colher, vender, dormir e salvar.
- **Passa se:** alguém que nunca viu colhe e planta em um minuto, e fechar o app não perde nada.

### Marco 2 · A fazenda que trabalha sozinha (G)
- Construir na grade, moinho, forno, esteira, irrigador, laboratório e as 4 pesquisas.
- **Passa se:** uma abóbora vira doce sem ninguém carregar e o jogador automático atinge as metas de preço.

### Marco 3 · A noite (G)
- Sinais, Farelo e Torrão, caminhos, besta, cerca, estrago, resumo da manhã e replay.
- **Passa se:** o mesmo ataque repete igual cem vezes, e dá para explicar por onde entraram só assistindo ao replay.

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
| 0 | Materiais, poses, APK | Exportar o que já existe para a Godot | — | Mede o desempenho |
| 1 | Controles, grade, salvamento | Personagem com esqueleto, estágios das plantas | Textos e ritmo do dia | Tenta perder progresso |
| 2 | Produção e pesquisa | Forno, irrigador, laboratório, itens | Tabelas de dados | Tenta travar a esteira |
| 3 | Ataque e replay | Poses dos Ressecados, máquina rachada | Ondas e sinais | Procura replay diferente do original |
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
| Construir em quadrados pequenos com o dedo | Médio | Zoom ao construir, prévia do alcance e botão de confirmar |
| Muito modelo para produzir | Médio | As peças já nascem de código no Blender; reaproveitar |
| Perder a chave que assina o APK | Baixo | Guardar uma cópia fora do repositório desde o Marco 0 |

## Instalar o APK

1. Abrir o arquivo no celular e permitir "instalar apps desconhecidos" para o app que abriu o arquivo.
2. Tocar em instalar.

No Brasil, desde 30/09/2026, o Android exige desenvolvedor verificado **nas lojas participantes**. Instalar o APK direto [ainda não foi afetado](https://developer.android.com/developer-verification/guides/faq). Em **2027** isso deve valer para todos os apps. Para mandar para mais gente até lá, existe uma conta gratuita de distribuição limitada, para poucos aparelhos. Vale conferir a regra de novo no Marco 5.

## O que falta você decidir

1. **Os inimigos são os Ressecados?** Recomendo que sim.
2. **Na V0, o jogador só monta a defesa, sem lutar?** Recomendo que sim.
3. **Em qual celular você vai testar?** Marca e modelo. Ele vira nossa referência de desempenho.
