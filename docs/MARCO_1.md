# Marco 1: um dia na fazenda

> Começou em 28/12/2026. Pergunta que este marco responde: **dá para pegar o celular, entender sozinho e viver um dia inteiro na fazenda, sem perder nada ao fechar?**

## O que tem no APK 0.1.0

- **Andar** com o polegar esquerdo e **um botão só** para o resto, com o direito. O botão muda conforme o que está perto: Colher, Regar, Plantar, Abrir, Caixote, Dormir. Segurar continua sozinho na planta seguinte.
- **Barra** com a enxada e as sementes de repolho, milho e abóbora. O regador não precisa ser escolhido.
- **O dia passa**: 4 minutos claros e 1 de noite. Dormir em casa vira o dia, e o que foi regado cresce.
- **Caixote** para vender a colheita, comprar semente e comprar mais terra.
- **Dica do começo**: uma seta e uma frase por vez, até a pessoa ter feito cada coisa uma vez. Ela leva em conta o que está na mão e o que ainda tem na mochila.
- **Salva sozinho** o tempo todo. Não existe botão de salvar.
- **Pausa** com ajustes de gosto, copiar relatório, recomeçar e o teste de velocidade do Marco 0.

**Ainda não tem:** construir, máquinas, inimigos, som e música.

![A roça de dia](imagens/marco1.jpg)

*Imagem tirada da Godot aqui no computador, no mesmo renderizador do celular.*

## Como testar

1. Instalar por cima do APK anterior. Não precisa desinstalar.
2. Jogar uns 10 minutos, sem ler nada antes: colher, plantar, regar, vender, abrir canteiro, dormir. Jogar uns três dias.
3. **Tentar perder a partida:** no meio de qualquer coisa, fechar o jogo pela lista de apps e abrir de novo. Tem que voltar igual, no máximo sem o último meio segundo.
4. **Dedo grudado:** segurar os dois polegares na tela, bloquear o celular, desbloquear. O personagem tem que estar parado e os botões têm que responder.
5. **O teste que vale:** copiar o seu relatório (passo 6), tocar em Pausa, **Recomeçar a fazenda**, para a dica voltar ao começo. Dar o celular para alguém que nunca viu, falar só "joga aí" e contar o tempo até colher e plantar.
6. Pausa, **Copiar relatório**, colar na conversa.

**Passa se** alguém que nunca viu colhe e planta em um minuto, e fechar o app não perde nada.

## O que escolhi, e por quê

Pesquisado antes de escrever o código, na documentação e no código-fonte da Godot 4.8.

| Assunto | Escolha | Referência |
|---|---|---|
| Dois polegares ao mesmo tempo | Botões comuns da Godot. Na 4.8 cada botão acompanha o próprio dedo; os conselhos antigos de usar outro tipo de botão ficaram para trás. Um teste simula os dois dedos | [BaseButton na 4.8](https://github.com/godotengine/godot/blob/4.8-stable/scene/gui/base_button.cpp), [discussão antiga](https://forum.godotengine.org/t/multitouch-with-ui-buttons/133982) |
| Resposta do toque | A ação começa quando o dedo encosta, não quando solta. Um toque dado no meio de uma ação fica guardado e sai em seguida | — |
| Um botão que escolhe sozinho | Pega o canteiro mais perto do que está na frente do personagem. Segurar repete, mas nunca começa a cavar, vender ou dormir por conta própria | [Design thinking](DESIGN_THINKING.md) |
| Salvar sem perder | Escreve num arquivo novo, lê de volta para conferir, e só então troca. O anterior vira reserva, e cada noite deixa também uma cópia do dia. Cada arquivo leva uma soma de conferência | [FileAccess](https://docs.godotengine.org/en/4.8/classes/class_fileaccess.html), [DirAccess](https://docs.godotengine.org/en/4.8/classes/class_diraccess.html), [relato de quem lançou jogo](https://eviltrout.com/blog/2026-08-21-tips-for-saving-game-data-in-godot/) |
| Quando salvar | Meio segundo depois de cada mudança, na virada do dia e quando o Android tira o jogo da frente | [MainLoop](https://docs.godotengine.org/en/4.8/classes/class_mainloop.html) |
| Formato | Texto (JSON). Dá para abrir e entender quando alguém mandar uma partida com problema | [Salvar jogos](https://docs.godotengine.org/en/4.8/tutorials/io/saving_games.html) |
| Roça | Um lote por peça: 36 canteiros custam o mesmo número de desenhos que 6 | [MultiMesh](https://docs.godotengine.org/en/4.8/tutorials/performance/using_multimesh.html) |
| 60 quadros travados | O seu celular passa de 60 com folga, e travar segura calor e bateria | [Engine.max_fps](https://docs.godotengine.org/en/4.8/classes/class_engine.html) |

## O que medi aqui

| Teste | Resultado |
|---|---|
| Dedo de mentira seguindo só a seta | colhe, planta e rega em 1,3 s de jogo |
| Matar o processo à força mais de 100 vezes, em horas variadas (24 minhas, 66 do revisor, 20 na versão final) | sempre voltou uma partida inteira, sem no máximo o último meio segundo |
| Cortar o arquivo em cada tamanho possível e trocar cada byte | sempre caiu na reserva, nunca abriu lixo |
| 30 mil comandos ao acaso | nenhuma moeda ou semente apareceu do nada |
| Toques ao acaso com dois dedos, passando de 16 dias em cada rodada | nenhum erro, nenhum botão preso |
| Ritmo na roça, sem parar | 0,33 s por ação |

**Um ponto para o Marco 2:** a conta da economia supunha 1,5 s por ação, com a caminhada. O dedo de mentira gasta menos de um quarto disso. Gente de verdade é mais lenta, e o relatório agora mede. Se ficar perto de meio segundo, sobra tempo demais no dia e a automação perde graça: aí a gente encurta o dia ou aumenta a roça.

## O que a revisão independente achou

Um revisor que não escreveu o código tentou quebrar o jogo antes da entrega. Tudo abaixo foi corrigido e virou teste automático ou foi repetido na versão final.

- **Toque duplo em "Recomeçar a fazenda" apagava a partida.** Agora abre uma pergunta que ignora toque colado no anterior, e a fazenda antiga sai do caminho em vez de ser apagada.
- **Com a enxada na mão não dava para plantar, e nada explicava.** A dica agora manda trocar e aponta o lugar na barra.
- **Acordar com o dedo no botão pulava o dia.** Agora pergunta se você ainda não fez nada.
- O aviso de "não consegui salvar" ficava escondido atrás do caixote. Agora aparece na frente, e o jogo tenta de novo sozinho.
- Sair do app com os dedos na tela podia deixar o personagem andando sozinho.
- Um arquivo com campos trocados travava a abertura.
- Dicas que pediam o impossível, "Tapar" que quase nunca aparecia e números errados no relatório.

**O que não dá para garantir:** a Godot não tem como obrigar o celular a escrever no disco na hora. Se a bateria acabar bem no meio de uma gravação, a partida pode voltar para a última noite. É para isso que existe a cópia do dia.

## Resultado

**O APK 0.1.0 saiu com defeito e abria no ambiente de teste, não na fazenda** ([o que houve](V0.md#o-defeito-dos-apks-010-a-021)). Não foi testado no celular: tudo que está aqui segue dentro do APK final, e o teste no celular agora é o da **[V0](V0.md)**.
