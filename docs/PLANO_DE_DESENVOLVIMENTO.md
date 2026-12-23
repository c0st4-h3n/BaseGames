# Animô: plano de desenvolvimento (APK Android)

App de animação 2D guiada. O primeiro alvo é o **Galaxy Tab S9 FE com S Pen** (Exynos 1380, tela de 10,9″, 2304×1440, 90 Hz). Tudo roda no aparelho.

A versão visual deste plano está em [`docs/plano/index.html`](plano/index.html). Este plano **segue o design system** em [`design/`](../design/README.md): nenhuma tela, componente ou cor entra no app sem existir lá primeiro.

> Este plano substitui a versão anterior, que previa Flutter. Agora a interface é feita em React.

## 1. Como trabalhamos

Claude escreve o código → o GitHub Actions monta o APK → você instala no tablet e testa → você comenta → Claude corrige.

Cada fase termina com um APK instalado por cima do anterior, sem perder projetos. Entre as fases, a mesma build também abre no Chrome do tablet, para ajustes rápidos.

## 2. Tecnologia

| Camada | Escolha | Por quê |
| --- | --- | --- |
| Interface | **React + TypeScript + Vite** | Pedido do projeto; os componentes do design system já são HTML/CSS |
| Desenho | **Canvas 2D**; **WebGL2** (com PixiJS v8, MIT) só se o tablet pedir | O traço e a malha dos ossos são pintados pelo motor em Rust e só mostrados na tela. A malha pinta só as bordas pixel a pixel e usa meia resolução enquanto a mão se mexe; se ainda assim travar no tablet, ela passa para a placa de vídeo |
| Motor | **Rust → WebAssembly** | Balde, suavização, malha/ARAP, correspondência de traços e Rhubarb rodam perto da velocidade nativa |
| APK | **Capacitor** | Transforma o app web num APK Android com microfone, arquivos e tela cheia imersiva |
| Plano B | **Tauri 2** | No celular ele também usa a WebView, então o traço não fica mais rápido. O ganho seria Rust nativo fora da WebView; como o motor já é Rust, a troca reaproveita tudo |
| Caneta | Pointer Events (`pressure`, inclinação), `getCoalescedEvents`, `getPredictedEvents`, canvas `desynchronized` | Traço com pouco atraso dentro da WebView; se a medição da F1 falhar a meta, o traço ao vivo vai para um plugin nativo |
| IA local | onnxruntime-web (WASM/WebGPU) ou MediaPipe Tasks Web | Recorte assistido e, em fase experimental, interpolação RIFE |
| Exportação | WebCodecs + mp4-muxer; GIF no motor | Sem FFmpeg |
| Arquivo | `.animo` = zip com `project.json` + traços binários + miniaturas | Abre rápido e salva aos poucos |

**Licenças:** só MIT, BSD, Apache, ISC e OFL. Código GPL (Krita, Pencil2D, Synfig) não entra. Repositórios de pesquisa só entram depois de conferida a licença. A lista fica em `docs/LICENCAS.md`.

### Metas no Tab S9 FE

| Meta | Valor |
| --- | --- |
| Atraso do traço | ≤ 30 ms |
| Canvas | 60 fps com 12 camadas em 1920×1080 |
| Balde | < 150 ms numa área da tela inteira |
| Lip sync | < 3 s para 5 s de áudio |
| Memória | < 1,2 GB num projeto de 12 camadas × 120 quadros |

## 3. Fases

| Fase | APK | Entrega | Tam. | Componentes do DS |
| --- | --- | --- | --- | --- |
| F0 Fundação | 0.1 | React + Rust/WASM + Capacitor, tokens gerados do `tokens.json`, catálogo dos componentes, build do APK no GitHub Actions, tela Projetos, tela cheia básica | P | Button, ModeTabs, Toggle, TabBar · novos: SideNav, ProjectCard, Segmented, TextField, Dialog |
| F1 Traço | 0.2 | Traço vetorial com pressão, rejeição da palma, **suavização 0–100** por pincel (estabilizador de corda + curva), lápis/caneta/pincel/borracha, gestos de dois e três dedos, **modo foco em tela cheia** com barra flutuante, medidor de atraso | G | ToolButton · novos: Slider, BrushSettings, FocusBar |
| F2 Balde e camadas (**M1**) | 0.3 | **Balde** com tolerância 0–100%, fechar falhas 0–12 px, expandir 0–4 px, "esta camada / todas", prévia; **camadas** com pastas, linha + cor, recorte na de baixo, travar, opacidade; camada do personagem original a 40%; salvamento automático | G | LayerRow · novos: BucketOptions, LayerGroup, LayerOptions |
| F3 Animação | 0.4 | Timeline por camada, exposição, onion skin 1–3 (laranja antes, azul depois), reprodução 12/24 fps, exportar MP4/GIF e salvar na galeria, guia "Sua primeira animação" | M | Timeline, OnionSkin, GuideCard, FocusBar · novos: FrameControls, ProgressBar, ExportDialog |
| F4 Partes | 0.5 | **Guiado**: uma camada por parte (cabeça, olhos, sobrancelhas, nariz, boca, tronco, braço, antebraço, mão, coxa, canela, pé). **Assistido**: tocar numa região e usar o laço inteligente em desenhos já juntos; completar o que ficou escondido com a Sugestão; ponto de giro automático e ajustável (Mover: girar e arrastar) | G | DoubtMarker, Suggestion, LayerRow · novos: PartPicker, SelectionBar |
| F5 Rig (**M2**) | 0.6 | Esqueletos bípede (15), quadrúpede (19) e voador; juntas a partir das partes, com "Para conferir"; partes rígidas e malhas que dobram; IK; poses viram quadros-chave; "Teste o esqueleto" | G | Skeleton, DoubtMarker, ModeTabs · novos: SkeletonPicker, PoseCard, PropertyList |
| F6 Fala (**M3**) | 0.7 | 8 bocas e 6 expressões guiadas, gravação no microfone ou importação, Rhubarb em WASM, piscar automático, balanço da cabeça, guia "Fazer o personagem falar" | M | MouthChart, Suggestion, Timeline · novo: AudioRecorder |
| F7 Movimentos | 0.8 | Andar, correr, pular, acenar, sentar, dançar (bípede); andar, trotar, correr, sentar (quadrúpede); asas (voador); adaptação ao tamanho dos ossos | M | MotionCard, Button |
| F8 Interpolação | 0.9 | Intermediários por correspondência de traços, com pares a confirmar; quadros gerados destacados na timeline; RIFE experimental | G | Timeline, GuideCard, DoubtMarker |
| F9 Modo guiado | 1.0 | Cinco passos, um por tela; começar desenhando com molde, com uma foto ou com um personagem pronto; esqueleto e bocas sozinhos; modo avançado enxuto | G | novos: GuidedScreen, StepBar, StartCard, CharacterCard, Menu |
| Depois da 1.0 | | Ajustes do retorno, desempenho no tablet, bichos e asas no guiado, APK assinado | M | todos |

Os testes de cada fase no tablet estão na versão HTML do plano.

## 4. Como o personagem fala

| Parte | O que muda | Quem faz |
| --- | --- | --- |
| Boca | Troca de desenho por som: A, E, O, U, M/B/P, F/V, L, repouso | Você desenha as 8; o app escolhe por quadro |
| Olhos | Piscam a cada 3–5 s | Automático |
| Sobrancelhas | Emoção da frase | Você escolhe por trecho |
| Cabeça | Inclinação nas sílabas fortes | Rig, automático |
| Corpo | Opcional | Você |

Passos: boca em camada própria → desenhar as 8 bocas sobre a sugestão → expressões → gravar a voz → o Rhubarb sincroniza → ajustar e exportar.

## 5. Regras do design system

- `design/tokens.json` gera `tokens.css` no build; o lint de CSS recusa cor, espaço ou raio escritos à mão.
- As telas usam só os componentes do catálogo, com os mesmos nomes. Componente novo entra primeiro no design system, com preview.
- A página de catálogo é fotografada nos temas claro e escuro a cada entrega e comparada com a anterior.
- O que é automático e pode estar errado usa o padrão **Para conferir**; o que o app propõe por baixo do desenho usa a **Sugestão do Animô**.

## 6. Riscos

| Risco | O que fazemos |
| --- | --- |
| Traço com atraso na WebView | Medido na F1; se passar da meta, plugin nativo só para o traço ao vivo |
| IA lenta no Exynos 1380 | O rig vem das partes da F4, não de IA de pose; IA fica como extra; Tauri 2 é o plano B |
| Recorte automático errar | Caminho guiado é o padrão; automático sempre "Para conferir" |
| Lip sync em português | Rhubarb fonético; blocos editáveis |
| Escopo crescer | Quatro marcos com APK usável |
