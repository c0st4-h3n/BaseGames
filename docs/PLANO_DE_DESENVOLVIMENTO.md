# Animô — plano de desenvolvimento

App de animação 2D guiada, **tablet primeiro** (iPad + Android com caneta), celular em seguida. Tudo roda no aparelho.
Este plano **segue o design system** em [`design/`](../design/README.md). Nenhuma tela, componente ou cor entra no app sem existir lá primeiro (ver "Regras do design system").

---

## 1. O que vamos entregar

| Pilar | O usuário consegue… | Como roda |
| --- | --- | --- |
| Desenho | Desenhar com pressão, em camadas, com o personagem original a 40% por baixo | Motor de traço vetorial próprio |
| Quadro a quadro | Animar com onion skin, linha do tempo e reprodução | Local |
| Rosto e fala | Montar as 8 bocas e as expressões com um guia, gravar a voz e ter a boca sincronizada sozinha | Rhubarb Lip Sync (MIT), local |
| Esqueleto | Ter o esqueleto reconhecido, corrigir as juntas e posar o boneco | Modelo de pose + malha ARAP, local |
| Movimentos prontos | Aplicar andar, correr, pular, acenar, sentar e dançar em esqueletos bípede, quadrúpede e voador | Biblioteca de clipes + retarget, local |
| Interpolação | Desenhar os quadros-chave e gerar os do meio | Rig (exato), vetorial (traço a traço), RIFE (pintura), local |
| Geração de quadros novos | (futuro) Gerar quadros a partir de texto ou estilo | Nuvem opcional; fora da v1 |

## 2. Decisões técnicas

| Tema | Decisão | Por quê |
| --- | --- | --- |
| UI | **Flutter** (Impeller) | Um código para iPad, Android e celular; tela de desenho custom fácil; tema por tokens via `ThemeExtension` |
| Motor | **C++ (`native/engine`) via `dart:ffi`** | Traço, rasterização, preenchimento, malha/ARAP e lip sync precisam de desempenho e são reaproveitáveis em qualquer UI |
| Entrada de caneta | Apple Pencil (pressão, inclinação, toques previstos) via canal nativo iOS; S Pen via `MotionEvent` + **Jetpack Ink / low-latency** no Android | Latência de traço é o que faz um artista ficar ou desistir |
| Modelo de dados | **Traços vetoriais** (pontos com pressão/tempo), não pixels | Permite interpolação traço a traço, deformação por osso sem perder qualidade e arquivos pequenos |
| IA no aparelho | **LiteRT (TFLite)** no Android, **Core ML** no iOS, atrás de uma interface Dart única (`MlRuntime`) | Aceleração nativa (NPU/Neural Engine) em cada plataforma |
| Lip sync | **Rhubarb Lip Sync** compilado no motor, reconhecedor *phonetic* (funciona em PT-BR) | MIT, offline, devolve exatamente os formatos de boca do `MouthChart` |
| Esqueleto | Pipeline do **Meta AnimatedDrawings** (MIT) como referência: máscara → pose → rig → malha; modelos convertidos para LiteRT/Core ML | É o caso de uso deles; o nosso traço vetorial simplifica a máscara |
| Interpolação raster | **RIFE** (MIT) via ncnn/Core ML; **FILM** (Apache 2.0) como alternativa | Rodam em celular |
| Arquivo do projeto | `.animo` = zip com `project.json` + traços em FlatBuffers + miniaturas PNG | Abrir rápido, salvar incremental, fácil de versionar |
| Exportação | MP4/GIF/sequência PNG pelos codificadores do sistema (AVFoundation / MediaCodec) | Evita a licença e o peso do FFmpeg |
| Telemetria | Nenhuma por padrão; crash report opcional | O app é local-first |

**Licenças:** só usamos dependências MIT/BSD/Apache/ISC/OFL. Código GPL (Krita, Pencil2D, Synfig) **não entra**, porque conflita com a App Store. OpenToonz/Tahoma2D (BSD) pode servir de referência. Repositórios de pesquisa (AnimeInterp, AnimeInbet, ToonCrafter) só entram depois de conferida a licença, já que vários proíbem uso comercial. Mantemos um `docs/LICENCAS.md` atualizado a cada dependência nova.

## 3. Estrutura do repositório

```
apps/animo/              App Flutter (telas, navegação, estado)
packages/animo_tokens/   GERADO a partir de design/tokens.json (nunca editar à mão)
packages/animo_ui/       Os 12 componentes do design system + catálogo (widgetbook)
packages/animo_core/     Modelo de domínio em Dart: projeto, cena, camada, quadro, traço, rig, clipe
native/engine/           C++: traço, raster, fill, malha, ARAP, interpolação vetorial, Rhubarb
ml/                      Scripts de conversão/quantização dos modelos (pose, segmentação, RIFE)
motions/                 Biblioteca de movimentos prontos (JSON por esqueleto)
design/                  Design system: tokens.json, README, guias dos componentes
docs/                    Este plano, licenças, decisões (ADRs)
tools/tokens_gen/        Gerador tokens.json → Dart
```

## 4. Regras do design system (valem para todo PR)

1. **Tokens são a única fonte.** `tools/tokens_gen` lê `design/tokens.json` e gera `packages/animo_tokens` (cores por tema, espaços, raios, tamanhos, opacidades, estilos de texto). A CI falha se o gerado estiver desatualizado.
2. **Proibido valor solto.** Um lint (`custom_lint`) recusa `Color(0x…)`, `Colors.*`, `EdgeInsets`/`BorderRadius`/`fontSize` com número literal fora de `animo_tokens`. Exceções só dentro do motor de desenho, onde a cor é a do usuário.
3. **Só componentes do catálogo.** As telas usam `AnimoButton`, `AnimoToolButton`, `AnimoModeTabs`, `AnimoTabBar`, `AnimoToggle`, `AnimoLayerRow`, `AnimoTimeline`, `AnimoOnionSkin`, `AnimoSkeletonOverlay`, `AnimoMotionCard`, `AnimoGuideCard`, `AnimoMouthChart`. Precisa de um componente novo? Ele entra primeiro no design system (README + preview), depois no `animo_ui`, depois na tela.
4. **Testes golden** de cada componente nos temas claro e escuro, e com escala de fonte de 130%.
5. **Checklist de PR (design):** um primário por área; vermelho nunca como erro (`danger` + ícone + palavra); folha sempre `sheet`; alvos ≥ 44 px; textos em PT-BR seguindo a "Voz e tom"; Reduzir movimento respeitado.
6. **Layouts canônicos:** o editor do tablet segue a grade `size-topbar` 56 / `size-rail` 64 / `size-panel` 280 / `size-timeline` 168. Retrato e celular seguem as variações descritas no design system.

## 5. Fases

Estimativas para **1 dev Flutter + 1 dev C++/ML em tempo integral + design em meio período**. Cada fase termina com uma build testável (TestFlight / Play teste interno).

### F0 · Fundação (2 semanas)
- Monorepo, CI (análise, testes, goldens, verificação de tokens), builds iOS/Android assinadas.
- `tools/tokens_gen` + `packages/animo_tokens`; `ThemeData` claro e escuro.
- `packages/animo_ui` com os 12 componentes e o catálogo widgetbook espelhando as previews do design system.
- Casca do app: TabBar no celular / barra lateral no tablet, tela **Projetos** (lista vazia com o estado vazio do DS).
- **Pronto quando:** goldens dos 12 componentes passam nos dois temas; lint bloqueia valor solto.

### F1 · Desenho (6 semanas)
- Motor de traço vetorial: pressão, inclinação, toques previstos, estabilização (port do *perfect-freehand*), simplificação.
- Ferramentas do trilho: Lápis, Pincel, Borracha, Balde (preenchimento com fechamento de falhas), Laço, Mover.
- Camadas (`AnimoLayerRow`): criar, ordenar, ocultar, opacidade; camada especial **Personagem original** com `opacity-reference` (0.2–0.6).
- Zoom/pan/rotação com dois dedos, desfazer/refazer ilimitado (comandos), salvamento automático `.animo`.
- **Pronto quando:** latência do traço ≤ 20 ms no iPad e ≤ 30 ms no Android de referência; 60 fps com 10 camadas numa folha de 2048 px.

### F2 · Quadro a quadro (4 semanas) → **Marco M1: beta "desenhar e animar"**
- `AnimoTimeline` com trilha Corpo: adicionar, duplicar, apagar e reordenar quadros; quadro-chave × vazio.
- `AnimoOnionSkin` (1–3 antes/depois, `onion-prev` / `onion-next`).
- Reprodução no fps do projeto (12/24), loop, scrub.
- Etapas **Desenhar** e **Animar** no `AnimoModeTabs`; primeiro `AnimoGuideCard` (tutorial "sua primeira animação" em 6 passos).
- Exportar MP4, GIF e sequência PNG.

### F3 · Rosto e fala (5 semanas) → **Marco M2: "meu personagem fala"**
- Etapa **Rosto**: o usuário marca a região do rosto; `AnimoMouthChart` guia as 8 bocas e 5 expressões (feliz, triste, bravo, surpreso, piscando).
- Sugestão automática: a partir da boca base, o app propõe cada formato por deformação de malha; o usuário só corrige.
- Gravar ou importar áudio → Rhubarb (fonético) → trilha **Boca** preenchida; blocos ajustáveis à mão.
- Trilha **Voz** com forma de onda.
- (Opcional, se der tempo) Atuar pela câmera: MediaPipe Face Landmarker (52 blendshapes) → expressão desenhada mais próxima.
- **Pronto quando:** uma frase de 5 s gera lip sync em < 2 s no aparelho e o usuário consegue corrigir qualquer bloco.

### F4 · Esqueleto (6 semanas)
- Modelos de esqueleto: **Bípede (15 ossos)**, **Quadrúpede (19)**, **Voador (bípede + 2 asas)**.
- Reconhecimento automático: máscara do personagem (direto dos traços vetoriais; MobileSAM como reserva para imagem importada) → pontos de pose (modelo do AnimatedDrawings convertido) → encaixe no modelo escolhido.
- `AnimoSkeletonOverlay`: juntas tocáveis de 44 px, etiqueta com o nome da junta, correção por arrastar.
- Ligação traço↔osso (pesos automáticos por distância), malha triangulada e deformação ARAP no motor.
- Posar e gravar pose como quadro-chave; interpolação **por rig** (ângulos, com easing) entre poses.
- **Pronto quando:** em 20 personagens de teste desenhados por pessoas de fora, ≥ 80% têm o esqueleto aceito com ≤ 3 correções.

### F5 · Movimentos prontos (3 semanas) → **Marco M3: "anima sem saber animar"**
- Formato de clipe: rotações locais por osso por quadro, normalizadas (independem do tamanho dos ossos).
- Retarget para o rig do usuário + correção de pé no chão.
- Biblioteca inicial: Bípede (andar, correr, pular, acenar, sentar, dançar), Quadrúpede (andar, trotar, correr, sentar), Voador (bater asas, planar, pousar). Bípede pode partir de mocap livre (BVH, como o AnimatedDrawings faz); quadrúpede e voador são feitos em casa.
- Tela **Movimentos** (`AnimoMotionCard`, segmentado Bípede/Quadrúpede/Voador, prévia, "Aplicar …").
- Clipe aplicado vira quadros-chave editáveis na timeline.

### F6 · Interpolação de quadros (6 semanas)
- Botão **Gerar intermediários** (`AnimoGuideCard` + timeline com células `frame-generated`).
- **Vetorial** (padrão para quadro a quadro): correspondência de traços entre chaves (ordem, forma, posição), reamostragem, alinhamento e interpolação dos pontos; quando a correspondência for incerta, o app mostra os pares para o usuário confirmar.
- **Raster** (para quadros pintados): RIFE no aparelho; FILM como alternativa para movimentos grandes.
- Quadro gerado editado vira quadro-chave.
- **Pronto quando:** 1 intermediário vetorial < 100 ms; RIFE ≤ 1,5 s por quadro em 1080p num iPad M1.

### F7 · Polimento e lançamento (4 semanas) → **Marco M4: 1.0**
- Onboarding guiado completo, revisão de toda a cópia (Voz e tom), tema escuro revisado tela a tela.
- Acessibilidade: leitor de tela na timeline e nas juntas, escala de fonte, Reduzir movimento.
- Desempenho e memória (< 1,5 GB num projeto de 10 camadas × 120 quadros), testes em aparelhos de referência.
- Celular: editor em tela cheia com barra flutuante e timeline de uma trilha.
- Páginas das lojas, política de privacidade (local-first).

### Depois da 1.0
- Geração de quadros novos com IA (nuvem opcional, com aviso claro de que sai do aparelho).
- Captura de corpo pela câmera para posar o esqueleto.
- Mais esqueletos (serpente, peixe), compartilhamento de personagens e movimentos.

**Total até a 1.0: cerca de 36 semanas.** M1 sai na semana 12, M2 na 17, M3 na 26 e a 1.0 na 36. A F3 (rosto e fala) vem antes do esqueleto de propósito: é o diferencial mais barato de entregar e valida o produto cedo.

## 6. Aparelhos de referência e metas

| Meta | iPad (A14 / M1 ou superior) | Android tablet (Snapdragon 8 Gen 1 ou superior) |
| --- | --- | --- |
| Latência do traço | ≤ 20 ms | ≤ 30 ms |
| Canvas | 60 fps, 10 camadas, 2048 px | 60 fps, 8 camadas |
| Reprodução | 24 fps estáveis | 24 fps estáveis |
| Lip sync (5 s de áudio) | < 2 s | < 3 s |
| Intermediário RIFE 1080p | ≤ 1,5 s | ≤ 2,5 s |

## 7. Riscos

| Risco | Mitigação |
| --- | --- |
| Pose em desenho falha mais do que em foto | Sempre editável; modelos padrão já encaixados; medir com o teste de 20 personagens da F4 |
| Interpolação vetorial erra a correspondência de traços | Mostrar os pares e deixar corrigir; usar RIFE como alternativa; o rig cobre a maioria dos casos de iniciante |
| Latência de caneta no Android varia entre fabricantes | Lista de aparelhos suportados; Jetpack low-latency; testes em 3 marcas |
| Escopo grande para time pequeno | Marcos com build utilizável; tudo depois de M3 pode escorregar sem matar o produto |
| Licença de modelo de pesquisa | Checklist de licenças antes de qualquer modelo entrar no `ml/` |
| O design sair do padrão com o tempo | Tokens gerados, lint, goldens e checklist de PR (seção 4) |

## 8. Primeira sprint (2 semanas, dentro da F0)

1. Criar monorepo Flutter (`apps/animo`, `packages/*`) e CI.
2. `tools/tokens_gen`: ler `design/tokens.json` → `animo_tokens` (cores claro/escuro, espaços, raios, tamanhos, opacidades, 12 estilos de texto em Manrope).
3. `AnimoButton`, `AnimoToolButton`, `AnimoModeTabs`, `AnimoToggle` + goldens nos dois temas.
4. Widgetbook com essas quatro entradas, comparado lado a lado com as previews do design system.
5. Lint de "valor solto" ligado na CI.
6. Protótipo do traço com Apple Pencil num `CustomPainter` (só para medir latência e decidir cedo se o motor C++ entra na F1 ou já na F0).
