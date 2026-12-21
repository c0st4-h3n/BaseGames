# O que testar no tablet: versão 0.5

Aparelho: Galaxy Tab S9 FE com S Pen.

## Instalar

1. No navegador do tablet, abra https://github.com/c0st4-h3n/BaseGames/releases/latest/download/Animo.apk (sempre baixa a versão mais nova).
2. Toque no arquivo baixado. Na primeira vez, se o Android pedir, permita **instalar apps desconhecidos** para o navegador (Configurações › Aplicativos › Acesso especial › Instalar apps desconhecidos).
3. A 0.5 instala por cima da 0.4, sem apagar seus projetos.

## Lista da 0.5: separar o personagem em partes

Para os testes abaixo, desenhe um boneco simples **tudo junto numa camada só**: cabeça, tronco e um braço colado no tronco, com contorno fechado. Pinte com o balde se quiser.

### Montar do zero (guiado)

- [ ] **Guia "Separe o personagem em partes"** (painel da direita, depois do guia de animação): toque em **Montar do zero**. Aparece a pasta **Personagem** com as subpastas (Cabeça, Tronco, Braços, Pernas) e uma camada para cada parte.
- [ ] **Monte seu personagem**: no painel, a fila de partes marca a atual (**Tronco** primeiro). Desenhe, toque em **Próxima parte**: o tronco fica marcado como desenhado e vem a **Cabeça**. Tocar numa parte da fila pula direto para ela.
- [ ] **Painel de camadas**: cada parte mostra "falta desenhar" até ter traço, e depois "Gira no pescoço", "Gira no ombro" etc.

### Separar um desenho pronto (assistido)

- [ ] **Tocar para selecionar**: no **Laço** (barra da esquerda), toque dentro do braço. Ele fica **roxo** com o contorno junto, e a barra de cima diz "Seleção · 1 área". Tocar de novo tira; tocar em outra área soma.
- [ ] **Laço**: arraste uma volta em torno da cabeça. Pega só o que está dentro, ajustado ao traço. Se a volta cortar uma área pela metade, ela aparece marcada com **Para conferir**, e a barra mostra "1 para conferir": toque ali para ir até ela. Tocar na área decide se entra ou não.
- [ ] **Separar como parte**: escolha **Braço esquerdo** no "Que parte é essa?". O braço vai para uma camada nova "Braço esquerdo" (com a cor junto) logo acima do desenho, e some do original.
- [ ] **Completar o escondido**: depois de separar o braço, aparece a **Sugestão do Animô** em tracejado onde o braço encostava ("o desenho ficou aberto onde estava o braço"). **Completar** fecha o contorno no desenho original; o X dispensa.
- [ ] **Desfazer**: um desfazer junta o braço de volta no desenho original de uma vez (as duas camadas), refazer separa de novo.
- [ ] Separe também a **cabeça**. A cabeça e o braço precisam sair inteiros, sem pedaço de traço esquecido no tronco. Me mande um print se sobrar algum risquinho.

### Girar pelo ponto de giro

- [ ] **Mover** (barra da esquerda), com o braço selecionado: aparece o **ponto de giro** no ombro com **Para conferir** (foi colocado sozinho). Arraste o braço: ele gira em volta do ombro.
- [ ] **Ajustar o ponto**: arraste o próprio ponto para outro lugar e gire de novo. Ou toque em **Está certo**: a marca de dúvida some.
- [ ] **Arrastar**: troque **Girar** por **Arrastar** no alto e mova o braço inteiro. O ponto de giro vai junto.
- [ ] **Qualidade**: depois de girar algumas vezes, o traço ficou borrado ou serrilhado demais?
- [ ] **Salvar**: feche o app de verdade e abra de novo: as partes, os pontos de giro e os giros continuam iguais.

## O que já vinha da 0.4 (vale conferir de novo)

- [ ] Projeto da 0.4: abre igual, com os quadros e a animação.
- [ ] Animação quadro a quadro, onion skin, tocar em 12/24 fps, exportar MP4/GIF e salvar na galeria.
- [ ] Balde com prévia e fechar falhas, camadas, pastas, original a 40%, traço com pressão, gestos.

## Como me mandar o retorno

Do jeito mais fácil para você: texto, áudio ou vídeo de tela. Se der, mande também o MP4 ou o GIF exportado, e um print de **Ajustes › Sobre este aparelho** (diz a versão do app e do navegador interno).
