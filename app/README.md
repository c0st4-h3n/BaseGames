# Animô: app

React + TypeScript + Vite, motor em Rust (WebAssembly) e Capacitor para o APK Android.
O visual vem só do design system em [`../design`](../design/README.md).

## Pastas

| Pasta | O que tem |
| --- | --- |
| `src/ui` | Os componentes do design system em React, com os mesmos nomes |
| `src/screens` | Telas: Início (`Home`), modo guiado (`Guided`, os cinco passos), modo avançado (`Editor`), Ajustes, Teste da S Pen, Catálogo |
| `src/editor` | A folha de desenho (`Surface`): caneta, dedos, gestos, balde, onion skin, laço, mover com ponto de giro e o esqueleto; `poser.ts` põe os desenhos na pose; `buildRig.ts` monta o esqueleto das camadas; `RigPanel` são os painéis de Esqueleto e das poses; `MotionPanel` é a aba Movimentos; `TweenPanel` é o painel de Gerar o meio; `FacePanel` é o da etapa Rosto e `useVoice` cuida da gravação; `compose.ts` junta as camadas no quadro atual; `LayerPanel` é o painel de camadas; `autopilot.ts` é o que o modo guiado faz sozinho; `photo.ts` traz a foto; `useDoc.ts` abre e guarda o projeto para os dois modos |
| `src/lib` | Projetos, personagens prontos (`characters.ts`), tirar o fundo da foto e achar a boca (`pixels.ts`), camadas (`layers.ts`), linha do tempo (`timeline.ts`: desenhos por camada, exposição), partes do personagem e ponto de giro automático (`parts.ts`), esqueletos, IK e poses (`rig.ts`), movimentos prontos nas três vistas (`motion.ts`), casar os traços de dois desenhos e desenhar o meio (`inbetween.ts`), juntas automáticas e palpite da vista (`rigfit.ts`), camadas presas aos ossos (`rigtree.ts`), malha que dobra (`skin.ts`), traços, baldes, recortes e giros por desenho (`ops.ts`, IndexedDB), rosto e voz em tiques de 1/24 s (`face.ts`), bocas a partir do som e do texto (`lipsync.ts`), sugestões de boca e expressão (`suggest.ts`), gravar, abrir e tocar a voz (`voice.ts`), exportar MP4 com som e GIF (`exporter.ts`), arquivo `.animo`, pincéis, desfazer entre camadas, câmera da folha, rotas, tema, tela cheia, motor |
| `src/design` | **Gerado** de `design/tokens.json` por `scripts/gen-tokens.mjs`. Não edite |
| `../engine` | Motor em Rust (camadas, traço, estabilizador, balde com fechar falhas, seleção por área e laço inteligente em `select.rs`, recortar/colar/girar camadas, malha dos ossos em `warp.rs`, desfazer por blocos), compilado com `wasm-pack` para `src/engine/pkg`. `cargo run --release --example bench` mede o traço |
| `android` | Projeto Android do Capacitor (plugins nativos de tela cheia e de salvar na galeria em `app/src/main/java/app/animo/studio`) |

## Rodar

Precisa de Node 24, Rust com o alvo `wasm32-unknown-unknown` e `wasm-pack`.

```sh
npm ci
npm run engine   # compila o motor em Rust
npm run dev      # abre em http://localhost:5173 (também no Chrome do tablet, na mesma rede)
npm test         # testes
npm run lint:css # recusa cor solta no CSS
```

## Modo guiado

`Guided.tsx` mostra um passo por vez; o projeto é o mesmo do modo avançado, com `Project.guide` guardando o passo, o jeito de começar, o
movimento e a boca. O que o app decide está em `autopilot.ts`:

- `findJoints` põe o esqueleto no desenho (uma camada só; a malha dobra). `keyOf` diz se o desenho mudou desde então.
- `buildFace` cria a camada Boca por cima. O desenho da pessoa não muda: cada boca da fala leva um remendo da cor da pele (`findMouth`)
  que cobre a dela, e calado aparece a original.
- `setMotion` grava o movimento com voltas que cubram a fala inteira, ou 3 segundos.
- `framing` escolhe o pedaço filmado: em pé (9:16), ou a folha inteira, abrindo quando um pulo passa do alto.

Nada disso entra no desfazer (`setTreeQuiet`, `History.replace`): no passo 1, desfazer mexe só no desenho (`History.focus`).

## Movimentos prontos

Cada movimento em `motion.ts` é descrito uma vez, em três dimensões e em tamanhos de perna (`Spec`): onde está cada pé, a altura do
quadril, o tronco, os braços. `toPose` passa isso para a folha conforme `RigLayer.view`: de lado os ossos giram; de frente e de costas
eles encurtam (`Pose.len`) e o que está perto da câmera desce um pouco. O pé é o alvo e a perna se ajusta, então ele não escorrega.
`applyMotion` grava poses comuns com `move`: a interpolação passa por elas sem parar (`glide`), e a pessoa pode mexer em qualquer uma.
Para um movimento novo, basta mais um item em `MOTIONS`; os testes rodam ele em todos os tipos, vistas e tamanhos.

## Sincronia da fala

O Rhubarb Lip Sync (WebAssembly, pacote `lip-sync-engine`) roda num worker, no aparelho. `scripts/gen-lipsync.mjs` copia os
arquivos dele para `public/fala` (gerado, fora do git) antes de `npm run dev` e `npm run build`.
Ele foi feito para o inglês: sozinho acerta pouco em português. Por isso o painel tem o campo opcional "O que ele fala";
com o texto, `lipsync.ts` tira os sons das palavras e usa o áudio só para achar onde cada um cai.

## APK

O GitHub Actions (`.github/workflows/apk.yml`) monta o APK a cada envio e cria uma Release com o arquivo `Animo.apk`.
Para montar na sua máquina (precisa do Android SDK 37 e do Java 21):

```sh
npm run apk   # gera android/app/build/outputs/apk/debug/app-debug.apk
```

Todos os APKs de teste são assinados com a mesma chave de teste (`android/app/animo-teste.jks`, pública de propósito),
então um instala por cima do outro. A versão para a loja vai usar outra chave, guardada nos segredos do GitHub.

O que testar em cada versão: [`TESTAR.md`](TESTAR.md).

## Gerar o meio

`inbetween.ts` não mistura pixels: lê os traços e os baldes dos dois desenhos e devolve traços e baldes novos.

1. **Casar** (`planTween`): cada par de traços tem um custo (forma, tamanho, lugar, cor, pincel, ordem). O método húngaro acha a
   combinação mais barata, e os pares já casados dizem para onde os vizinhos foram. Quando trocar dois pares custa quase o mesmo, o par fica
   em dúvida e o app pergunta (`unsure`). Um traço que no outro desenho foi feito em dois é cortado no lugar certo.
2. **Desenhar** (`tweenAt`): cada pedacinho do traço gira e muda de tamanho aos poucos, então um braço passa em arco e não encolhe. Contorno
   fechado é fechado de verdade antes (`seal`). Pontas que se encostam continuam encostadas.
3. **Pintura**: o contorno da área vai junto; ao gerar, o app joga o balde de novo dentro da linha nova e usa o resultado se ele combinar.

Cada quadro gerado é um desenho comum com `gen` ligado. Mexer nele (`ownCel`) desliga o `gen`; gerar de novo só troca os que ainda têm.
