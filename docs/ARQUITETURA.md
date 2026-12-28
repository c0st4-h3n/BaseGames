# Arquitetura de sistemas

> Feita em 27/12/2026 para a V0, pesquisada na documentação oficial da **Godot 4.8** (lançada em 10/12/2026). Os números de desempenho são **alvos**: só valem depois de medidos num celular, no Marco 0 do [plano](PLANO_V0.md).

## Decisões principais

| Decisão | Escolha | Por quê |
|---|---|---|
| Motor | Godot **4.8**, travada até o fim da V0 | Versão estável atual. Trocar no meio custa caro |
| Linguagem | **GDScript** com tipos | A exportação de C# para Android ainda é [experimental](https://docs.godotengine.org/en/4.8/tutorials/export/exporting_for_android.html) |
| Renderizador | **Mobile** | É o padrão em celular e tem o [desfoque de fundo](https://docs.godotengine.org/en/4.8/tutorials/rendering/renderers.html) que dá a cara de miniatura. O Compatibility não tem |
| Regras do jogo | **Separadas do visual** | O jogo roda liso com a massinha a 12 poses por segundo, e o replay sai quase de graça |
| Replay | **Rodar o ataque de novo** com a mesma semente | Guarda poucos dados e usa a mesma tela do ataque ao vivo |
| Conteúdo | Arquivos de dados | Mudar preço ou criar receita sem mexer em código |
| Internet | **Nenhuma** | Nada de conta, servidor ou coleta de dados na V0 |

## Visão geral

```
   DADOS                 REGRAS                      VISUAL                TELA
   cultivos.tres         (sem nada visual)           (massinha)            (toque)
   receitas.tres   ──→   Mundo ── Relógio      ──→   Fazenda em 3D   ←──   Direcional
   pesquisas.tres        ├ Grade                     Poses a 12/s          Botão de ação
   ataques.tres          ├ Cultivos                  Câmera lisa           Construir
   inimigos.tres         ├ Máquinas e esteiras       Som                   Resumo e replay
                         ├ Economia e pesquisa          │                     │
                         └ Ataque                       │                     │
                              ↑                         │                     │
                              └────── comandos ─────────┴─────────────────────┘
                              │
                         SALVAMENTO (automático)
```

**A regra de ouro:** o visual **lê** o estado e **escuta** avisos. Só muda alguma coisa mandando um *comando* (`plantar`, `construir`, `pesquisar`). Assim as regras rodam em teste automático, sem abrir o jogo.

**O toque não espera o relógio.** O personagem anda a cada quadro, e o comando do jogador vale na hora. Só produção e ataque usam o passo fixo, e a tela suaviza a posição entre um passo e outro.

## Os sistemas

| Sistema | Cuida de | Não cuida de |
|---|---|---|
| **Relógio** | Passos fixos (10 por segundo) para produção e ataque, dia, noite, pausa | Toque e personagem |
| **Grade** | O que ocupa cada quadrado de 1 metro | Desenhar |
| **Cultivos** | Regar, crescer na virada do dia, colher | Preço |
| **Produção** | Moinho, forno, fila, esteira empurrando item | Receita (vem dos dados) |
| **Economia** | Caixote, mochila, dinheiro, vender, comprar | Onde construir |
| **Pesquisa** | Consumir derivados e raspas, liberar coisas | Preço de construir |
| **Agenda de ataques** | Sortear noite e lado, disparar os sinais | O combate |
| **Ataque** | Ondas, caminho, alvo, tiro, dano, resultado | Mostrar |
| **Salvamento** | Gravar, carregar, migrar versão, cópia reserva | Regras |
| **Relatório de teste** | Anotar fatos importantes no próprio aparelho | Enviar sozinho |

## Ataque e replay

É a peça mais original do jogo, então vem com regras próprias:

1. Quando o ataque começa, o jogo tira uma **foto** do que importa: grade, defesas, vida das coisas e a **semente** do sorteio.
2. O ataque roda **em passos fixos**, sem física do motor e com um sorteador só dele. Mesma foto e mesma semente dão sempre o mesmo resultado.
3. **Dormindo:** calcula tudo em sequência e só mostra o resultado de manhã. O cálculo é dividido em pedaços para o jogo não travar.
4. **Acordado:** a mesma conta roda em tempo real na tela. Na V0 a pessoa assiste, sem interferir.
5. **Replay:** roda de novo a partir da foto, com velocidade 1x, 2x e 4x. Os avisos importantes (perdeu plantação, rachou máquina) viram marcas na linha do tempo.
6. **Voltar no tempo:** uma foto a cada 5 segundos de ataque, para não recalcular do zero.

A produção da noite fica fora da foto: máquina que rachar simplesmente não produz naquela noite. Assim o ataque não depende da fila das máquinas.

**Como saber que não quebrou:** um teste roda o mesmo ataque cem vezes e compara o resultado final. Se uma atualização do jogo mudar as regras, replays antigos são descartados em vez de mostrar algo errado.

**Caminho dos inimigos:** um mapa de distância por tipo de alvo (plantação, máquina), calculado uma vez e refeito só quando a grade muda. Todos os inimigos consultam o mesmo mapa. Cerca não bloqueia: ela *custa* passar, então eles contornam ou derrubam, e ninguém fica preso.

## Massinha a 12 poses com jogo liso

- **Liso:** toque, câmera, interface e a posição de quem anda.
- **A 12 poses:** braços, pernas, rosto e a textura da massa mexida.

Como fazer:

- O `AnimationMixer` da Godot tem um [modo manual](https://docs.godotengine.org/en/4.8/classes/class_animationmixer.html): a gente avança 1/12 de segundo por vez, com um controlador único para todo mundo.
- **Personagem e vaca:** esqueleto normal, com a troca de peças do rosto que já existe no teste do Blender.
- **Inimigos pequenos:** cada pose é um **modelo pronto**, e o jogo troca o modelo, igual ao stop motion de verdade. Fica mais leve, porque esqueleto [pesa no celular](https://docs.godotengine.org/en/4.8/tutorials/performance/optimizing_3d_performance.html).
- **Massa mexida:** o material recebe o número da pose e desloca a textura só de quem está se movendo.

Tudo isso está na documentação, mas **ainda não foi testado junto num celular**. É o principal assunto do Marco 0.

## Desempenho no celular

| Cuidado | Motivo |
|---|---|
| Plantas, cercas e grama desenhadas em lote (`MultiMesh`) | Um lote é [desenhado inteiro ou não é desenhado](https://docs.godotengine.org/en/4.8/tutorials/performance/using_multimesh.html), então cada um cobre um pedaço do mapa. A Godot só agrupa sozinha no Forward+, [não no Mobile](https://docs.godotengine.org/en/4.8/tutorials/performance/optimizing_3d_performance.html) |
| Uma luz principal com sombra; lampiões sem sombra | O Mobile aceita [8 luzes por objeto](https://docs.godotengine.org/en/4.8/tutorials/3d/lights_and_shadows.html). O chão e os lotes usam os mesmos pedaços por isso |
| Sombrinha de contato pintada no modelo | O Mobile não tem a sombra de contato automática (SSAO) |
| Marca de dedo em textura repetida | Mais barato que calcular na hora |
| Texturas compactadas para celular (ASTC) | Menos memória |

**Alvos:** 30 quadros por segundo firmes no pior ataque da V0 (18 inimigos), 60 com a fazenda calma (os dois [medidos e aprovados no Marco 0](MARCO_0.md#resultado)), jogo travado em 60, toque respondendo em até 100 ms, APK abaixo de 150 MB.

**Se ficar pesado, corta nesta ordem:** desfoque de fundo → resolução do 3D → sombras → quantidade de grama. A massinha e as 12 poses são as últimas a sair.

## Salvamento

- Automático: na virada do dia, depois de construir e [quando o app vai para segundo plano](https://docs.godotengine.org/en/4.8/classes/class_mainloop.html).
- Grava num arquivo temporário, confere e só então troca. O anterior fica como cópia reserva.
- Todo arquivo leva o número da versão, para a próxima atualização saber converter.
- Sair no meio de um ataque não anula nada: ele recomeça da foto e dá o mesmo resultado.

## Pastas do projeto

```
jogo/
├── dados/          cultivos, receitas, máquinas, pesquisas, inimigos, ataques
├── regras/         mundo, relógio, grade, cultivos, produção, economia, pesquisa, ataque
├── visual/         fazenda, personagem, inimigos, câmera, poses, materiais
├── interface/      controles, construir, laboratório, resumo, replay
├── servicos/       salvamento, som, relatório
├── arte/           modelos exportados do Blender (.glb) e texturas
└── testes/         regras, replay, salvamento, economia
```

Os originais do Blender ficam em `arte/`, na raiz do repositório, e entram no jogo como `.glb`.

## Testes automáticos

Rodam sem abrir a tela, a cada entrega:

- **Regras:** plantar, crescer, produzir, vender, pesquisar.
- **Replay:** o mesmo ataque cem vezes, sempre com o mesmo final.
- **Salvamento:** salvar, carregar e comparar; abrir arquivo corrompido e cair na cópia reserva.
- **Partida inteira:** um jogador automático vive os 10 dias e confere se as metas da [economia](ferramentas/economia_v0.py) se confirmam nas regras reais.

## Como sai o APK

```
testes passam → exportar pela linha de comando → assinar → conferir → APK no celular
```

**Já testei esta parte.** Baixei a Godot 4.8, montei um projeto mínimo e gerei um APK assinado de 27 MB, para celulares de 64 bits, sem abrir o editor. O comando:

```
godot --headless --path jogo --export-debug "Android" massinha-v0.apk
```

O que foi preciso: modelos de exportação da 4.8, Java 17, as pastas do SDK do Android com o assinador (`build-tools/36.1.0`) e uma chave de teste. **A chave não entra no repositório.** Mas ela precisa ficar guardada: se mudar, o celular não atualiza por cima e a pessoa perde o progresso ao reinstalar.

Aqui não dá para rodar emulador de Android, então **abrir o APK num aparelho real depende de você**.
