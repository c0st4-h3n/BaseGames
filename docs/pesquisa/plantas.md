# Plantas e itens: o que escolhi e por quê

Arquivos: `arte/exportar/plantas.py`, `itens.py`, `conferir_plantas.py`, teste `jogo/testes/pecas_da_roca.gd`. Das fontes li os trechos que a busca mostrou, não os documentos inteiros.

## Forma das plantas
- **Batata-doce:** ramas compridas que cobrem o chão, folha em coração ou recortada. Ficou folha em coração verde, rama roxa e três raízes furando a terra. [Embrapa, sistema de produção](https://www.infoteca.cnptia.embrapa.br/infoteca/bitstream/doc/1155447/1/Sistema-de-Producao-de-Batata-Doce.pdf), [descritores](https://apct.sede.embrapa.br/pab/article/download/6365/3422/21770).
- **Abacaxi:** roseta densa de folhas em espada (70 a 80 de verdade; aqui 14), fruto de gomos com coroa. A idade do meio mostra a flor roxa e vermelha. [Embrapa](https://www.alice.cnptia.embrapa.br/alice/bitstream/doc/1029522/1/ManejoSoloAguaPlantaAbacaxiReinhardtetal.pdf), [UFRGS](https://www.ufrgs.br/alimentus1/feira/mpfruta/abacaxi/cabot.htm).
- **Melancia:** rama rasteira, folha recortada, flor amarela antes do fruto. [Embrapa, capítulo 6](https://www.alice.cnptia.embrapa.br/alice/bitstream/doc/1147906/1/Cultura-Melancia-Capitulo6-Pag-217-268.pdf).
- **Exagero de propósito:** fruta bem maior que a de verdade e poucas folhas grandes. A 100 pontos por metro, folha pequena vira ruído.

## Leitura de coisa pequena
- Conselho que se repete para ícone: reconhecer pela silhueta preta, cor como segunda pista, fundo quieto, testar em 32 pontos ([Made Good Designs](https://madegooddesigns.com/?p=5494), [Pixune](https://pixune.com/blog/how-to-design-game-icons/), [Game Developer](https://gamedeveloper.com/design/icon-design-rules-you-should-know)). Falam de ícone 2D; o que vale para malha na esteira conferi por imagem.
- Na esteira o item tem 30 a 40 pontos. Regra que segui: uma silhueta, duas ou três cores grandes, um enfeite que diz o que é. Potes e garrafas mudam a **forma**, não só a cor: bojudo, sextavado baixo, gargalo comprido, jarra com alça, rodelas empilhadas com coroa.
- Coisa chata (selo, cupom, mapa, livro, pizza, canção) vem tombada para a câmera.

## Decisões técnicas
- **Girar não pode esconder a fruta.** `roca.gd` gira cada pé até 75 graus para cada lado: há fruta em mais de um lado, e o girassol olha para cima e para a frente.
- **Um quadrado, com qualquer giro.** `caber()` puxa para dentro a ponta de folha que passaria de 0,52 m do centro. A abóbora que já existia tem 0,51.
- **Corte do que não se vê.** A câmera não desce de 43 graus; só sobra triângulo que aparece de cima. Foto tirada de baixo mostra buraco.
- **Nada de contar com LOD.** No MultiMesh a Godot escolhe um nível só para todas as cópias, pelo ponto mais perto da caixa do nó ([doc 4.8](https://docs.godotengine.org/en/4.8/tutorials/3d/mesh_lod.html)). Como a caixa cobre o mapa inteiro, conto com todo triângulo pago sempre.
- **Vermelho mais fundo na malha** (`#C4120F`): o tom de tela do jogo clareia e puxa para laranja.

## O que não deu para confirmar
- Folha e flor da melancia: o trecho da Embrapa que abriu não trazia. Fiz pelo conhecimento comum.
- Tomate, uva, trigo, cenoura, morango e girassol: não busquei fonte.
- Orçamento de vértice por aparelho Android: não achei número confiável. Falta medir no celular.
