# O que testar no tablet: versão 0.3

Aparelho: Galaxy Tab S9 FE com S Pen.

## Instalar

1. No navegador do tablet, abra https://github.com/c0st4-h3n/BaseGames/releases/latest/download/Animo.apk (sempre baixa a versão mais nova).
2. Toque no arquivo baixado. Na primeira vez, se o Android pedir, permita **instalar apps desconhecidos** para o navegador (Configurações › Aplicativos › Acesso especial › Instalar apps desconhecidos).
3. A 0.3 instala por cima da 0.2, sem apagar seus projetos. O desenho que você já tem vira a camada **Desenho**.

## Lista da 0.3: balde e camadas

- [ ] **Projeto antigo**: abra um projeto da 0.2. Os traços continuam lá, na camada "Desenho", e o desfazer funciona.
- [ ] **Balde**: desenhe um círculo fechado (de um traço só, como você desenha normalmente). Escolha o balde e **encoste e segure** dentro: a área aparece antes de soltar. Arraste para outro lugar sem soltar: a área muda. Solte: pinta.
- [ ] **Linha limpa**: o primeiro balde numa camada cria a camada **Cor** embaixo dela, sozinho (aparece um aviso). Apague a linha com a borracha: a cor fica intacta embaixo.
- [ ] **Falhas**: desenhe um contorno com uma abertura pequena. Toque de novo no balde para abrir os ajustes e teste **Fechar falhas** em 0, 4 e 12. Me diga com qual valor a cor parou de vazar. Se vazar até a borda, aparece um aviso.
- [ ] **Tolerância e expandir**: pinte por cima de um degradê com 0% e com 60%. Com **Expandir** em 0 e em 3, olhe de perto se sobra borda branca entre a cor e a linha.
- [ ] **O balde enxerga**: em "Esta camada" ele só respeita a linha da camada selecionada; em "Todas as camadas", respeita tudo que aparece.
- [ ] **Velocidade do balde**: em quanto tempo a prévia aparece depois de encostar? (Na folha 1920×1080, com fechar falhas ligado.)
- [ ] **Camadas**: botão **Camada** cria uma camada acima da selecionada. Arraste pela alça (os pontinhos) para mudar a ordem. Solte em cima de uma **Pasta** para pôr dentro. O olho esconde; a pasta escondida esconde tudo dentro.
- [ ] **Opções** (três pontinhos): renomear, opacidade, camada de cor, **recortar na camada de baixo** (pinte uma sombra que só aparece onde a camada de baixo tem desenho), travar, duplicar, subir/descer e apagar. Tente riscar numa camada travada: aparece um aviso e nada é riscado.
- [ ] **Desfazer em tudo**: apague uma camada e desfaça: ela volta com o desenho. Arraste a opacidade de 100 até 20 e desfaça: volta de uma vez só.
- [ ] **Personagem original**: botão **Original** e escolha uma imagem da galeria. Ela entra por cima de tudo, a 40% e travada. Nas opções dela, a opacidade vai de 20 a 60% e dá para trocar a imagem.
- [ ] **Salvar**: feche o app de verdade (tire da lista de recentes), abra de novo: camadas, pastas, cores e o original continuam lá.
- [ ] **Arquivo .animo**: em Projetos, três pontinhos do projeto › **Exportar .animo** e mande para o Drive ou para você no WhatsApp. Depois **Abrir arquivo** e escolha esse arquivo: aparece uma cópia do projeto, igual.
- [ ] **Desempenho**: crie umas 10 camadas, algumas com cor e recorte, e risque rápido. Me diga se o traço ficou mais lento que na 0.2.

## O que já vinha da 0.2 (vale conferir de novo)

- [ ] Traço com pressão, palma ignorada, dedo move a folha depois da S Pen, botão lateral apaga.
- [ ] Gestos: dois dedos movem/giram/zoom; toque com dois dedos desfaz, com três refaz.
- [ ] Modo foco: agora a barra flutuante tem o balde também.

## Como me mandar o retorno

Do jeito mais fácil para você: texto, áudio ou vídeo de tela. Junto, um print de **Ajustes › Sobre este aparelho** (diz a versão do app e do navegador interno) e o print do **medidor de atraso**.
