# Casa por dentro e criar o personagem

## Criar o personagem
- **Sem macho nem fêmea, em lugar nenhum**: corpo, cabelo e roupa são listas soltas, e tudo serve em tudo. É o que jogos recentes fizeram ao trocar "sexo" por "corpo". https://www.axios.com/2022/11/21/character-creation-lgbtq-hogwarts-legacy-world-of-warcraft
- **Sortear sempre dá alguém crível**: o sorteio usa só o que a pessoa tem e só combina peça pronta, sem número solto. https://www.gamedeveloper.com/art/building-an-inclusive-character-creator-for-the-fantasy-world-of-baldur-s-gate-3
- **Criar é parte do jogo, não formulário**: primeira tela inteira, boneco no meio, reação a cada escolha. https://www.gamedeveloper.com/design/why-character-creators-are-more-important-than-ever-an-interview-with-the-team-of-witchy-life-story
- **Corpos com silhueta própria**, e não o mesmo corpo esticado: já vem da arte do boneco. https://www.gamedeveloper.com/game-platforms/better-ways-to-design-fat-characters-in-games
- **Bolota de massa como amostra de cor**, com o nome fora da tela: ninguém escolhe "matiz 0,08". Decisão do projeto, sem fonte.

## Teclado do Android
- O campo do nome fica no alto e a folha dele sobe pela altura do teclado, lida a cada quadro: na 4.8 `DisplayServer.virtual_keyboard_get_height()` acompanha a animação do Android (WindowInsetsAnimation, visto no código da Godot 4.8). O valor vem em pixels da tela e passa para pontos do jogo.
- Em versões antigas a janela inteira encolhia com o teclado (corrigido depois da 4.5.1), então nada aqui conta com isso: o empurrão vale se a janela encolher ou não.
- https://forum.godotengine.org/t/virtual-keyboard-covering-line-edit/66623
- https://forum.godotengine.org/t/viewport-elements-resize-when-virtual-keyboard-appears/126655
- https://docs.godotengine.org/en/4.8/classes/class_displayserver.html
- https://developer.android.com/develop/ui/views/layout/sw-keyboard

## Dois mundos 3D
- **Criar**: `SubViewport` com `own_world_3d` e o 3D da tela principal desligado (`disable_3d`) enquanto a tela cobre tudo. Nunca dois mundos desenhando juntos.
- **Miniaturas de cabelo e de roupa**: oito `SubViewport` pequenos num mundo só, cada um desenhado uma vez a cada mudança (`UPDATE_ONCE`). Os bonecos deles nascem com a tela aberta e somem quando ela fecha. Nada volta da GPU para a CPU.
- **Casa por dentro**: mesmo mundo, sem `SubViewport`. O que é de fora fica escondido e com o processo desligado; a câmera do quarto tem o próprio `Environment`. Sai mais barato que um segundo alvo do tamanho da tela.
- https://docs.godotengine.org/en/4.8/tutorials/rendering/viewports.html
- https://docs.godotengine.org/en/4.5/classes/class_viewport.html

## Tropeços da Godot 4.8 vistos aqui
- **Mobile perde o sol de uma malha conforme a ordem de desenho**: o quarto ficou sem luz do sol e sem sombra só porque outro shader mudou. Desenhar o quarto antes de tudo (`render_priority = -1`) resolve. Visto no Vulkan por software; no celular, não sei.
- **Botão escondido com o dedo em cima perde o próximo toque** (`button_down` não sai). Desligar e ligar o `disabled` ao esconder resolve.

## Não confirmado
- Quanto custa o `SubViewport` num Android de verdade: aqui só há Vulkan por software. Medi número de desenhos e de triângulos, não milissegundos de celular.
- Mesa giratória e bolotas: não achei texto que compare com outros jeitos.
- O teclado abrindo num aparelho: a altura foi testada com um valor de mentira no lugar do que o Android manda.

## Acrescentado na integração
- **A primeira vez que uma peça é desenhada sai sem o sol.** Medido num teste à parte com oito fotos iguais: a primeira saiu com a pele 23% mais escura (0,435 contra 0,566); refeita alguns quadros depois, igual às outras; e com 60 quadros de espera antes, nenhuma saiu errada. É o tempo em que a Godot 4.8 (Mobile) ainda compila o programa de vídeo da peça. Quem desenha uma vez só (as fotinhas de `criar_vitrine.gd`) refaz a foto 0,4 s e 1,5 s depois. Não achei relato igual no GitHub da Godot (busca em 29/12/2026). Visto no Vulkan por software; no celular, não sei.
