# Pesquisa: telas da fazenda (barra, caixote, máquina, construir, laboratório)

Cinco buscas e duas páginas lidas em dezembro de 2026 (uma terceira não abriu), mais contas feitas aqui na Godot 4.8.

| O que se leu ou mediu | O que virou no jogo |
|---|---|
| Fórum da Godot, 4.7.2: sem "Emulate Mouse From Touch" a lista não rola no Android, e o defeito #124519 foi fechado sem conserto | A opção fica ligada no projeto. Desligar quebra todas as listas |
| `ScrollContainer`: a folga do toque (`scroll_deadzone`) nasce em 0 | 14 a 18 pontos: dedo que treme vende, dedo que anda rola |
| Testado aqui: quando a lista começa a rolar, o botão embaixo do dedo solta sem avisar (nem `button_up`, nem `pressed`) | "Segurar para vários" pergunta a cada quadro se o botão continua apertado. Rolar nunca vende |
| Testado aqui: o `Label` que quebra linha sozinho só sabe a própria altura depois de desenhado | O balão abria com a tela toda. Agora o jogo quebra a frase, em linhas do mesmo tamanho |
| Documentação de importar imagem: compressão de placa de vídeo não é para figura de tela | Fotos em WebP com perda, qualidade 0,9, com mipmap |

## Fotos das peças: quanto pesa cada jeito (média de 10 fotos de 192 pontos, com mipmap)

| Sem perda | WebP 0,85 | WebP 0,92 | ASTC 4x4 | Basis |
|---|---|---|---|---|
| 44 KB | 13 KB | 15 KB | 49 KB | 206 KB |

As 195 fotos somam 2,9 MB no jogo e, todas na memória, uns 38 MB. São lidas de fundo, uma por vez, 5 s depois de abrir.

## Decisões que não vieram de fora

- **Vender sem arrependimento**: o que alguém pediu ou ama só sai no segundo toque, e o dedo parado para antes de gastar o que está guardado. "A sobra" é a conta da regra (`mundo.sobra`), não da tela.
- **A peça na mão troca a faixa por uma barra fina**: 110 peças precisam de espaço para escolher, e o chão precisa de espaço para pôr.
- **Pôr em série**: enfeite e besta trazem a próxima do lado, na mesma direção; "Em fila" põe arrastando; caminho e cerca compram o próximo lote sozinhos.
- **Presa mostra a chave**: frasco (pesquisar), rosto e coração (amizade), bandeirinha (prêmio de festa). Nunca só cinza.
- **Laboratório é caminho**: três trilhas que se veem inteiras, sem rolar. Tocar numa presa diz qual vem antes.

## O que não deu para confirmar

- Como o Hay Day e o Stardew marcam pedido na hora de vender: a busca só achou loja de aplicativo e crítica de economia.
- Estudo de Animal Crossing (medium/patternfly) não abriu (403). Nada aqui se apoia nele.
- Peso real no celular: as contas de tempo são do computador. Falta medir no aparelho.

## Fontes

- https://forum.godotengine.org/t/scrollcontainer-fails-to-scroll-on-android-when/145698
- https://docs.godotengine.org/en/4.8/classes/class_scrollcontainer.html
- Só no resumo da busca: https://docs.godotengine.org/en/4.8/tutorials/assets_pipeline/importing_images.html
