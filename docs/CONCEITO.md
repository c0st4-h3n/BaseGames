# Conceito do jogo (documento vivo)

> Ainda em debate. **Decidido** é o que já foi definido. **Proposta** é ideia que apareceu na conversa e ainda precisa de um "sim". Última atualização: 28/12/2026.
>
> **Para onde vai agora:** **[Plano geral](PLANO_GERAL.md)**, da V0 até a Play Store.
>
> **Continua em:** [Design thinking](DESIGN_THINKING.md) · [Guia visual](GUIA_VISUAL.md) · [Arquitetura](ARQUITETURA.md) · [Plano da V0](PLANO_V0.md) · [Marco 0](MARCO_0.md) · [Marco 1](MARCO_1.md) · **[V0](V0.md)**

## Em uma frase

Jogo de fazenda em 3D visto de cima, que começa manual e evolui para automação e cadeias de derivados, com uma vila de bichos de massinha que cresce em volta de você e precisa ser defendida de vez em quando.

## Ponto de partida

**Referência: Stardew Valley.** O que fica: a estética bonita e a lógica de ciclos.

O que a gente quer resolver:

| No Stardew | No nosso jogo |
|---|---|
| A escala para no trabalho manual | A fazenda cresce até a automação |
| Derivados pouco explorados | Cadeias de produção de verdade |
| Combate fraco | Vila + tower defense |

## Decidido

### Ataques
- Acontecem **de vez em quando**, em ondas, com tempo para o jogador respirar.
- Têm que **surpreender**, sem ficar repetitivos nem chatos.
- Podem acontecer **enquanto o personagem dorme**.
- O jogador pode **se preparar**, sabendo que vem um ataque.
- Depois do ataque, o jogador **vê o estrago** e pode **assistir ao replay** para achar as fragilidades e melhorar a defesa.
- Quem ataca são os **Ressecados**, criaturas de massa que secou e quer a massa fresca da fazenda. Detalhes no [guia visual](GUIA_VISUAL.md#inimigos).
- Na V0, o jogador **só monta a defesa**, sem lutar.
- Depois da V0, ele **ajuda sem lutar**: conserta, recarrega e espanta.
- São para todos, sem opção de desligar.

### Rumo do jogo *(decidido em 28/12/2026)*
- O coração é a **fazenda com a sua cara** junto com a **vila viva**.
- A vila **cresce em volta de você**, no mesmo mapa. Os moradores são **bichos de massinha**.
- **Mundo aberto, sem fim.**
- Primeiro lançamento de tamanho **médio**, na **Play Store**, **pago uma vez**, sem anúncio e sem compra dentro.

### Progressão
- **Pesquisa** desenvolve os novos aprimoramentos.
- **Dinheiro** compra e produz esses aprimoramentos.
- A pesquisa vem de um **laboratório que consome derivados**. Os **restos dos inimigos derrotados** também contam como derivados.

Ciclo principal:

```
plantar e criar → derivados ──→ vender ──→ dinheiro ──┐
                      │                               ├──→ máquinas e defesas ──→ produzir mais
                      └──→ laboratório ──→ pesquisa ──┘
                               ↑                                 │
                      restos de inimigos ←── ataque à vila ←─────┘
```

### Tecnologia e câmera
- Motor: **Godot**.
- **3D com vista de cima.**
- Testes de arte feitos no **Blender**.
- A primeira versão testável (**V0**) termina num **APK de Android**.

### Estética
- Estilo visual: **massinha**, escolhido entre os 5 testes de `arte/testes-visuais/`.
- Animação que remeta a **stop motion** (primeiro teste em `arte/testes-visuais/animacao.py`).

## Propostas (falta confirmar)

- **Sinais antes do ataque:** pegadas secas na véspera e a vaca inquieta no dia.
- **Inimigos com alvos diferentes:** uns vão na plantação, outros nas máquinas. Sem plantação, sobra para o estoque.
- **Degraus da automação:** enxada → ferramentas melhores → máquinas simples → esteiras ligando tudo.
- **Replay por simulação determinística:** guardar a semente e o estado inicial, e rodar o ataque de novo com o mesmo resultado. Para isso, o ataque deve rodar em passos fixos, com regras próprias, sem depender da física do motor.
- **Receita do stop motion** (usada no teste do Blender, falta provar na Godot):
  - 12 poses por segundo, sem suavizar entre elas. O jogo em si roda liso: câmera, controle e interface não travam em 12.
  - A superfície de quem se mexe muda um pouco a cada pose, e quem está parado fica parado.
  - Marcas de dedo na massa, troca de peças de rosto (olhos e boca) e corpo que estica e achata.
- **Plantas, máquinas e receitas em arquivos de dados**, com as regras separadas do visual e salvamento desde o começo.
- **Android primeiro, na horizontal e sem internet.** PC pode vir depois, com o mesmo projeto.
- **Primeiras cadeias:** milho → fubá → broa, e abóbora → doce.
- **Ritmo na V0:** três ataques em dez dias, sempre de noite. Perde no máximo metade da plantação, e máquina racha mas não some.
- **Clima e apego** *(da conversa por voz)*: fazenda muito customizável, inspirada em Animal Crossing, para o jogador criar afeto pelo que construiu e voltar sempre. Perder uma defesa tem que doer e dar vontade de se preparar para a próxima.
- **Dano sem destruir o afeto:** o ataque estraga plantação, estoque e máquinas. A decoração só fica danificada e dá para consertar.

## Como vamos desenvolver: papéis e subagentes

Vale para o planejamento e para a execução. A ideia é acelerar e acertar mais, com cada papel usando um contexto limpo e dedicado à sua área, e com menos viés na revisão.

**Sessão principal.** Conversa com o dono do projeto, guarda este documento, toma as decisões, divide o trabalho e junta os resultados.

| Papel | Cuida de | Entrega |
|---|---|---|
| Design e economia | Regras, progressão, preços, receitas, ritmo dos ataques | Regras e tabelas de dados prontas para implementar |
| Especialista em Godot | Código, cenas, desempenho, salvamento | Funcionalidade rodando, com testes e as referências usadas |
| Arte | Modelos no Blender, materiais, luz, exportação para a Godot | Arquivos no estilo escolhido, com imagem de conferência |
| Revisor | Testar e procurar falhas, sem ter participado da criação | Lista de problemas com o passo a passo para reproduzir |

### Regra do especialista em Godot: pesquisar antes de executar

Antes de **qualquer** execução:

1. Pesquisar na internet referências **atualizadas** sobre aquela função, começando pela documentação oficial da versão da Godot usada no projeto.
2. Conferir se a abordagem é **otimizada para aquela função** e se vale para a nossa versão.
3. Anotar na entrega o que escolheu, por quê e os links.
4. Só então implementar.

### Quando chamar um subagente

- **Chamar** quando a tarefa é fechada (entrada e saída claras) e encheria o contexto principal, quando dá para tocar partes independentes ao mesmo tempo ou quando precisa de um olhar independente.
- **Não chamar** para ajuste pequeno, consulta rápida ou decisão que depende da conversa. Isso a sessão principal faz direto.
- Todo pedido leva: objetivo, trecho deste documento que importa, arquivos que pode mexer e como saber que terminou.
- Dois subagentes não mexem nos mesmos arquivos ao mesmo tempo.

### Fluxo de cada funcionalidade

```
design define a regra → Godot pesquisa e implementa ─┐
                        arte produz os modelos ──────┴→ revisor testa → sessão principal integra
```

## Em aberto

- [x] A massinha com stop motion funciona em tempo real na Godot, num celular, com muita coisa na tela? *(funciona: [Marco 0](MARCO_0.md#resultado))*
- [x] Depois da V0, o jogador luta junto? *(não: ajuda sem lutar)*
- [x] Em qual celular vamos testar? *(num intermediário-alto com Mali-G720; falta decidir se também em um barato)*
- [x] O que é a vila? *(12 bichos com função, crescendo em volta de você: [plano geral](PLANO_GERAL.md#os-doze-moradores-proposta))*
- [ ] Feira de sábado e terra degradada entraram como proposta no plano geral. Folclore fica para depois do lançamento
- [ ] Nome do jogo
