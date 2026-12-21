# O que testar no tablet: versão 0.4

Aparelho: Galaxy Tab S9 FE com S Pen.

## Instalar

1. No navegador do tablet, abra https://github.com/c0st4-h3n/BaseGames/releases/latest/download/Animo.apk (sempre baixa a versão mais nova).
2. Toque no arquivo baixado. Na primeira vez, se o Android pedir, permita **instalar apps desconhecidos** para o navegador (Configurações › Aplicativos › Acesso especial › Instalar apps desconhecidos).
3. A 0.4 instala por cima da 0.3, sem apagar seus projetos. Cada camada que você já tem vira o quadro 1 dela.

## Lista da 0.4: animação quadro a quadro

- [ ] **Projeto antigo**: abra um projeto da 0.3. Camadas, cores e o original continuam lá, todos no quadro 1.
- [ ] **Guia "Sua primeira animação"** (6 passos, no painel da direita): siga do começo ao fim com uma bolinha que cai. Me diga em que passo travou ou ficou confuso.
- [ ] **Quadro novo**: cria um desenho vazio logo depois do atual, só na camada selecionada. O quadro anterior aparece **laranja** por baixo (onion skin); voltando um quadro, o seguinte aparece **azul**.
- [ ] **Onion skin**: no canto do palco, **Antes** e **Depois** de 0 a 3. Com 3, os quadros mais longe ficam mais clarinhos. Com os dois em 0, some.
- [ ] **Desenhar num quadro vazio**: toque num número da fila de cima mais à frente (ex.: 8) e risque: o desenho nasce ali. Um desfazer tira o traço e o desenho juntos.
- [ ] **Segura N quadros**: no desenho atual, + e − mudam quantos quadros ele fica na tela (a célula ganha um fio ligando ao anterior). Os desenhos seguintes andam junto.
- [ ] **Duplicar e apagar**: duplicar copia o desenho atual para o quadro seguinte (dá para mexer só na cópia). Apagar tira o quadro e puxa os seguintes; desfazer traz de volta.
- [ ] **Várias camadas**: crie uma segunda camada (ex.: um fundo) e veja que os quadros dela são independentes. Para o fundo aparecer o tempo todo, use **Segura** nele.
- [ ] **Tocar**: o botão vermelho toca em loop. Troque entre **12 fps** e **24 fps** (parado). Ficou fluido? Engasgou em algum ponto?
- [ ] **Arrastar na fila de números**: passe o dedo ou a caneta pela fila de cima: a folha mostra cada quadro na hora.
- [ ] **Modo foco**: a barra flutuante tem ◀ quadro ▶ e o número ("3/8"). Dá para animar em tela cheia com o onion skin?
- [ ] **Exportar** (botão no alto): **Vídeo MP4** e **GIF**, nos dois tamanhos. Depois **Salvar na galeria**: o vídeo vai para Filmes › Animô e o GIF para Imagens › Animô. Abra na Galeria e confira. **Compartilhar** manda direto para o WhatsApp, Drive etc.
- [ ] **O que não entra no arquivo**: com o personagem original ligado e o onion skin ligado, exporte: nenhum dos dois pode aparecer no vídeo.
- [ ] **Memória**: faça uma animação de uns 48 quadros (4 segundos a 12 fps) em 2 ou 3 camadas, toque e exporte em MP4. O app ficou lento ou fechou sozinho? Cada desenho ocupa uns 8 MB de memória na folha 1920×1080.
- [ ] **Salvar**: feche o app de verdade (tire da lista de recentes), abra de novo: os quadros, as exposições e o fps continuam iguais.

## O que já vinha da 0.3 (vale conferir de novo)

- [ ] Balde com prévia e fechar falhas, agora em cada quadro (o balde num quadro vazio cria o desenho ali).
- [ ] Camadas, pastas, cor, recorte, travar, original a 40%.
- [ ] Traço com pressão, gestos de dois e três dedos, botão lateral apaga.

## Como me mandar o retorno

Do jeito mais fácil para você: texto, áudio ou vídeo de tela. Se der, mande também o MP4 ou o GIF exportado, e um print de **Ajustes › Sobre este aparelho** (diz a versão do app e do navegador interno).
