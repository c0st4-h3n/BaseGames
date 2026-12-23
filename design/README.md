> **Fonte visual:** https://claude.ai/artifact/2xqxbfcW2R6rEX48ZKJfXJ (previews ao vivo, temas claro/escuro).
> **Fonte para código:** `design/tokens.json` neste repositório. As duas precisam estar sempre iguais. Mudou um token? Atualize os dois no mesmo PR.
> Mocks das direções avaliadas: https://claude.ai/artifact/WDHX6T2nCNooAbd6dKuc84 (escolhida: C · Papel Neutro, com acento vermelho suíço).

# Animô — design system

O Animô é um app de animação 2D para tablet (principal) e celular, feito para quem nunca animou. Ele junta desenho em camadas, esqueleto automático, guia de expressões e lip sync, movimentos prontos e interpolação de quadros, tudo rodando no aparelho. Este design system é a fonte única de verdade para telas, componentes e código: **se não está aqui, não entra no app sem passar por aqui primeiro.**

Direção visual: **minimal suíço, versão "papel neutro"**. Fundo off-white quente, tipografia forte em Manrope, grid rigoroso, cantos generosos (12–18 px) para ser acolhedor, e um único acento: o **vermelho suíço `accent` (#D62D12)**.

## Princípios

1. **O desenho é o protagonista.** A interface é neutra e recua; a folha é sempre branca (`sheet`) e as únicas cores fortes na tela são as do desenho e da ação principal.
2. **Guiar sem infantilizar.** Todo passo diz o que fazer, com números concretos ("mova o pulso nos quadros 1, 6 e 12"), mas o visual é de ferramenta séria, não de brinquedo. Nada de mascote, emoji ou exclamação.
3. **Uma ação principal por área.** No máximo um botão `accent` por painel ou tela. Se tem dois, um deles não é principal.
4. **Assistido, nunca imposto.** Toda automação (esqueleto, bocas, interpolação, movimentos prontos) propõe e o usuário corrige com um toque. O app nunca apaga trabalho do usuário sem confirmação.
5. **Toque primeiro.** Alvo mínimo `size-touch` (44 px), ações frequentes ao alcance do polegar e da mão que não segura a caneta.

6. **Um passo por tela.** Quem abre o app pela primeira vez responde uma pergunta por vez e chega ao vídeo. O que é difícil não some: fica guardado no modo avançado.

## Dois modos

| | Modo guiado | Modo avançado |
| --- | --- | --- |
| Para quem | Todo mundo, desde a primeira vez | Quem quer mexer em cada quadro |
| Como abre | Direto, pela tela inicial | Pelos três pontos |
| O que tem | Cinco passos: Personagem, Esqueleto, Mexer, Falar, Vídeo | Desenhar, Esqueleto, Rosto e Animar, com camadas e linha do tempo |
| Na tela | Uma pergunta, a folha, um botão | A folha, um trilho de ferramentas e uma linha de quadros |

O projeto é o mesmo nos dois: dá para ir e voltar sem perder nada.

**Limites que toda tela respeita** (conferidos em 1084×678, o Tab S9 FE deitado, e em 384×740, o celular):

- Modo guiado: até 15 controles na tela e a folha com pelo menos metade da altura e da largura úteis.
- Modo avançado: até 30 controles ao abrir, e a folha com pelo menos 55% da tela.
- Nada passa da borda, nem com a letra do sistema em 130%. Se não cabe, sai da tela e vai para o menu; não encolhe.

## Voz e tom

Português do Brasil, "você", frases curtas, verbo na frente. Explica o resultado, não o mecanismo.

| Faça | Não faça |
| --- | --- |
| "Faça o boneco acenar" | "Configurar keyframes de rotação" |
| "O Animô desenha os quadros do meio para você." | "Interpolação via RIFE executada." |
| "Faltam 3 bocas para o lip sync ficar completo." | "Erro: visemas insuficientes!" |
| "Apagar cena?" + "Isso não pode ser desfeito." | "Tem certeza???" |

No modo guiado, ainda mais simples: **bolinhas** (não juntas), **mexer** (não animar), **pintar** (não balde), **apagar** (não borracha), **molde** (o boneco clarinho para desenhar por cima).

Termos fixos no modo avançado: **quadro** (não frame), **quadro-chave**, **gerado** (quadro interpolado), **camada**, **esqueleto**, **junta**, **osso**, **boca** (não visema), **expressão**, **onion skin** (termo de mercado, mantido), **personagem original** (a referência a 40%), **movimento pronto**, **pose** (o personagem num quadro, com o esqueleto).

## Cor

Dois temas, **Claro** (padrão) e **Escuro**, com os mesmos nomes de token. A folha de desenho e tudo que é desenhado sobre ela **não mudam com o tema**.

- **Chrome:** `paper` (fundo), `surface` (painéis/cartões), `surface-sunken` (palco ao redor da folha), `surface-hover` (selecionado), `line` (divisórias), `line-strong` (borda de controle), `scrim` (véu atrás de diálogos).
- **Texto:** `ink` e `ink-muted`, ambos AA nos dois temas sobre `paper`, `surface` e `surface-hover`. `ink-disabled` é só para desabilitado.
- **Acento:** `accent` como fundo (com `on-accent`), `accent-text` quando o vermelho vira texto. Nunca use `accent` como texto pequeno sobre `paper` no tema claro (4.3:1, reprova).
- **Vermelho não é erro.** No Animô o vermelho é convite ("faça isto"). Erro e destruição usam `danger` (mais escuro), **sempre com ícone e palavra**. O foco de teclado é cobalto (`focus`) justamente para não competir com o acento.
- **Cores da animação (fixas e semânticas):** `onion-prev` laranja (quadros anteriores), `onion-next` cobalto (quadros seguintes), `skeleton` e `keyframe` = accent, `frame-generated` (quadro interpolado), `reference-ink` com `opacity-reference` (personagem original a 40%), `doubt` (padrão "Para conferir") `suggestion-ink` com `opacity-suggestion` (padrão "Sugestão do Animô") e `selection` violeta com `opacity-selection` (o que o laço pegou). Laranja × cobalto foi escolhido porque difere em matiz **e** luminosidade (daltonismo).

## Padrões de assistência

Como o app ajuda sem tomar o controle (princípio 4), toda ajuda na folha usa um destes dois padrões:

- **Para conferir** (`DoubtMarker`): anel tracejado `doubt` com etiqueta "… Confira" em volta do que a IA reconheceu com pouca certeza. É um pedido de revisão, não um erro.
- **Sugestão do Animô** (`Suggestion`): traço tracejado `suggestion-ink` a 40% mostrando o que desenhar. O usuário desenha por cima e a sugestão some. Nunca é exportada.

Hierarquia na folha, de baixo para cima: referência → onion skin → sugestão → desenho atual → esqueleto → marcadores "para conferir" → etiquetas.

## Tipografia

Uma família só: **Manrope** (OFL). No app, a fonte vai dentro do APK (`@fontsource-variable/manrope`), para funcionar sem internet. Pesos 500 (texto), 600 (rótulos), 700 (títulos), 800 (display). Escala em `type.groups`: `display` 40, `headline` 30, `title-lg` 22, `title` 18, `title-sm` 15, `body-lg` 16, `body` 14, `body-sm` 13, `label` 14, `label-sm` 12, `caption` 11, `numeric` 12.

- Nunca abaixo de 11 px (`caption`).
- Todo número de tempo (quadro, fps, segundos, zoom) usa `numeric` com `tabular-nums`, para a timeline não "dançar" durante a reprodução.
- Títulos com tracking levemente negativo (-0.01 a -0.03em); texto corrido sem tracking.
- Sentence case em tudo. Caixa alta proibida, inclusive em sobretítulos.

## Espaço, grid e layout

Base de **4 px**: `space-1` 4 · `space-2` 8 · `space-3` 12 · `space-4` 16 · `space-5` 20 · `space-6` 24 · `space-8` 32 · `space-12` 48.

**Início:** barra com "Animô" e o Menu; "Quem vai ser animado?"; os três **StartCard**; "Continuar de onde parou" com os **ProjectCard** em linha. Largura máxima 940 px, no centro.

**Modo guiado** (**GuidedScreen**, tablet e celular iguais):

| Faixa | Medida | Conteúdo |
| --- | --- | --- |
| Barra | `size-topbar` 56 | Voltar, **StepBar**, Menu |
| Pergunta | 1 linha no tablet, 2 no celular | Título e uma frase de ajuda |
| Folha | todo o resto | A folha branca, com no máximo um interruptor em cima |
| Rodapé | 84 a 132 | Controles do passo à esquerda, um botão primário à direita (embaixo no celular) |

**Modo avançado** (referência 1084×678):

| Área | Medida | Conteúdo |
| --- | --- | --- |
| Barra superior | `size-topbar` 56 | Voltar ao modo guiado, desfazer, **ModeTabs**, Camadas, Menu (exportar, tela cheia, zoom) |
| Trilho esquerdo | `size-rail` 64 | **ToolButton** da etapa e a cor atual |
| Palco | o resto | `surface-sunken` com a folha `sheet` no centro |
| Painel direito | `size-panel` 304 | Em Desenhar, **fechado**: abre no botão Camadas. Em Esqueleto, Rosto e Animar, aberto, com o que a etapa pede |
| Linha do tempo | uma linha | Tocar, andar, **quadros**, "Quadro"; o resto (segurar, fps, onion skin, gerar o meio) em **Mais** |

**Tablet em retrato e celular:** o trilho vira uma fila e o painel vira uma gaveta embaixo.

## Forma e elevação

Raios: `radius-xs` 6 (células, miniaturas) · `radius-sm` 8 (chips) · `radius-md` 12 (botões, campos, folha) · `radius-lg` 18 (cartões, painéis) · `radius-full` (toggles, juntas).
**Bordas antes de sombras.** Painéis se separam por `line`. Sombra só para o que flutua sobre o palco (`shadow-popover`). A folha usa `shadow-sheet`, que é um contorno de 1 px, não elevação. Sem gradientes.

## Iconografia

Ícones de traço em grade de 24 px, **stroke 1.75**, pontas e junções arredondadas, sem preenchimento, cor `currentColor`. Base recomendada: **Lucide** (licença ISC), com ícones próprios para os conceitos do Animô (osso/esqueleto, quadros gerados, onion skin, boca). Estado ativo muda o **container** (fundo `accent`), nunca a forma do ícone. Todo botão só-ícone tem `aria-label`.

## Movimento

O movimento do app é a animação do usuário; a interface se mexe pouco.
- Durações: 120 ms (toque/estado), 200 ms (painéis, sheets), 320 ms (troca de etapa). Curva ease-out; nada de bounce.
- A reprodução da animação usa o fps do projeto, nunca curvas da interface.
- Com **Reduzir movimento** ligado: transições viram corte seco, a prévia dos movimentos prontos fica na pose do cartão e nada toca sozinho.

## Acessibilidade

- Texto 4.5:1 em todos os temas (os pares de `ink`, `ink-muted`, `accent-text`, `on-accent` foram conferidos); bordas de controle e ícones 3:1 (`line-strong`).
- Alvo de toque ≥ 44 px, inclusive juntas do esqueleto (área de toque maior que o círculo).
- Estado nunca só por cor: quadro atual tem anel, erro tem ícone e palavra, onion skin difere em luminosidade.
- Dynamic Type/escala de fonte do sistema até 130% sem quebrar o painel (o painel rola).
- Leitor de tela: cada quadro anuncia "Quadro 6, quadro-chave"; cada junta "Pulso, arraste para posar".

## Componentes

| Componente | Grupo | Para quê |
| --- | --- | --- |
| Button | Ações | Primário, secundário, fantasma, perigo, só-ícone, grande |
| ToolButton | Ações | Ferramentas: com nome no modo guiado, só ícone no trilho |
| AudioRecorder | Guia | Gravar ou importar a voz; grande no modo guiado |
| GuidedScreen | Modo guiado | A tela de cada passo: pergunta, folha e um botão |
| StepBar | Modo guiado | Os cinco passos, onde estou e o que falta |
| StartCard | Modo guiado | Os três jeitos de começar |
| CharacterCard | Modo guiado | Os personagens prontos |
| Menu | Controles | O que abre nos três pontos |
| ModeTabs | Navegação | Etapas do modo avançado: Desenhar → Esqueleto → Rosto → Animar |
| ProjectCard | Telas | Continuar de onde parou |
| Segmented | Controles | Escolha única: tema, formato, fps |
| PropertyList | Controles | Nome e valor: a junta selecionada, o que o esqueleto mexe |
| TextField | Controles | Campo de texto com rótulo e erro |
| Dialog | Controles | Decisões e formulários curtos |
| Toggle | Controles | Referência, interpolação automática, esqueleto visível |
| Slider | Controles | Tamanho, opacidade, suavização, precisão do balde |
| BrushSettings | Desenho | Ajustes do pincel e cores |
| FocusBar | Desenho | Barra flutuante do modo foco |
| SelectionBar | Desenho | Seleção do laço, separar como parte, completar o contorno |
| LayerRow | Camadas | Camadas: linha, cor, recorte, travada, arrastar |
| LayerGroup | Camadas | Pastas de camadas (personagem, partes) |
| LayerOptions | Camadas | Nome, opacidade, cor, recorte, travar, duplicar, apagar |
| BucketOptions | Desenho | Os quatro ajustes do balde |
| Timeline | Animação | Quadros por camada: desenho, segurando, gerado, vazio; trilha de bocas |
| FrameControls | Animação | Tocar, andar pelos quadros, quadro novo, duplicar, segurar, fps |
| ExportDialog | Animação | Exportar MP4 ou GIF no tablet |
| ProgressBar | Controles | Progresso do que demora (exportar) |
| OnionSkin | Animação | Quantos quadros vizinhos aparecem |
| Skeleton | Animação | Ossos, juntas e etiquetas na folha |
| SkeletonPicker | Animação | Tipo de esqueleto: bípede, quadrúpede, voador |
| PoseCard | Animação | Teste o esqueleto: 6 poses que não entram na animação |
| ViewPicker | Animação | A vista em que o personagem foi desenhado: frente, lado, costas |
| MotionCard | Animação | Movimentos prontos (bípede, quadrúpede, voador), em cada vista |
| PairCard | Animação | Gerar o meio: qual traço vira qual, conferir e trocar |
| GuideCard | Guia | O passo a passo |
| MouthChart | Guia | Bocas e expressões para lip sync |
| PartPicker | Guia | As partes do personagem: o que já foi desenhado, a vez, que parte é |
| DoubtMarker | Guia | Padrão "Para conferir" |
| Suggestion | Guia | Padrão "Sugestão do Animô" |

As classes `am-*` em `components/bundle.css` são a **referência visual** de cada componente. O app em React usa os mesmos componentes, com os mesmos tokens.

## Implementação no app (React + Capacitor)

- `tokens.json` é a fonte. No build, `app/scripts/gen-tokens.mjs` gera `src/design/tokens.css` (variáveis CSS dos dois temas, que seguem o tema do Android ou a escolha em Ajustes) e `src/design/tokens.ts` (os mesmos valores tipados, para o canvas WebGL).
- Nenhum componente usa cor, espaço ou raio solto: o lint de CSS (stylelint) recusa valores que não venham de `var(--…)`, e o TypeScript só aceita cores do `tokens.ts` no motor de desenho.
- Cada componente desta lista vira um componente React com o mesmo nome (`Button`, `ToolButton`, `Timeline`…) em `app/src/ui`, com uma página de catálogo (Ajustes › Catálogo do design system) que espelha estas previews e é fotografada nos dois temas a cada entrega.
- Mudou um token aqui? Regera os arquivos no mesmo PR.
