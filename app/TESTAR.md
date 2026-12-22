# O que testar no tablet: versão 0.9

Aparelho: Galaxy Tab S9 FE com S Pen.

## Instalar

1. No navegador do tablet, abra https://github.com/c0st4-h3n/BaseGames/releases/latest/download/Animo.apk (sempre baixa a versão mais nova).
2. Toque no arquivo baixado. Na primeira vez, se o Android pedir, permita **instalar apps desconhecidos** para o navegador (Configurações › Aplicativos › Acesso especial › Instalar apps desconhecidos).
3. A 0.9 instala por cima da 0.8, sem apagar seus projetos.

## Lista da 0.9: gerar o meio

Você desenha o começo e o fim de um movimento, e o Animô desenha os quadros entre eles.

### O teste do braço

- [ ] Num projeto novo, desenhe um boneco simples, com **cada parte num traço** (cabeça, tronco, cada braço, cada perna).
- [ ] **Quadro novo** e desenhe o mesmo boneco com um braço levantado. Pode ser em outra ordem e um pouco torto.
- [ ] Toque em **Gerar o meio**. Laranja é o primeiro desenho, azul é o segundo, preto é o meio.
- [ ] Arraste **Ver o meio** e toque em **Prévia**. **O braço sobe em arco, sem encolher?**
- [ ] **Gerar 4 quadros** e **Tocar**. Os gerados aparecem em vermelho claro na linha do tempo.

### Corrigir um par

- [ ] Toque num traço da folha: o cartão mostra qual laranja vira qual azul.
- [ ] **Trocar o par** e toque num traço azul errado de propósito. Veja o estrago na prévia e troque de volta.
- [ ] Se aparecer **"1 para conferir"**, toque nele. **A dúvida fazia sentido?** Teve par errado que ele **não** avisou?
- [ ] **Sem par**: o traço some na metade do caminho.

### Pintura e retoque

- [ ] Repita com o boneco pintado com o balde. **A tinta acompanha a linha no meio, ou vaza?**
- [ ] Vá até um quadro gerado e risque, apague ou pinte: ele vira vermelho cheio (agora é desenho seu).
- [ ] **Gerar o meio** de novo com outra quantidade ou outro **Ritmo** (Suave, Acelera, Freia). O quadro que você retocou fica.
- [ ] **Desfazer** tira todos os gerados de uma vez.
- [ ] Teste com um desenho seu de verdade, com muitos traços. **Demorou para abrir? Onde ele errou mais?**

## Onde funciona melhor

Traços separados por parte e desenhos parecidos: braço que sobe, cabeça que vira um pouco, bola que cai. Quando o personagem muda de vista (de frente para de lado) ou quando uma parte aparece do nada, desenhe um quadro a mais no caminho.

## Ainda não tem na 0.9

- Gerar em várias camadas de uma vez: por enquanto é a camada escolhida, uma por vez.
- Interpolação por inteligência artificial para quadros pintados: só entra se rodar bem no seu tablet, e isso ainda não foi medido.

## O que já vinha da 0.8 (ainda sem retorno seu)

- [ ] **Movimentos**: Andar num personagem de lado, com **Sair do lugar** ligado. O pé fica preso no chão? De frente e de costas, o andar convence?
- [ ] **Vista**: o Animô acertou se o personagem está de frente ou de lado?
- [ ] **Voz**: gravar, tocar, trocar uma boca e exportar com som. A boca combina com a sua voz? Só medi com vozes de computador.
- [ ] Puxar a mão e o pé, **Pose nova**, laço, partes, Mover, onion skin, balde, camadas, gestos.

## Como me mandar o retorno

Do jeito mais fácil para você: texto, áudio ou vídeo de tela. Se der, mande também o MP4 ou o GIF exportado, e um print de **Ajustes › Sobre este aparelho** (diz a versão do app e do navegador interno).
