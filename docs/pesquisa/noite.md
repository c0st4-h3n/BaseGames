# Pesquisa: a noite na rua

O que cada busca mudou na tela da noite. Sobre defesa e onda, ver `ataque.md`.

## Ajudar sem lutar
- Consertar no meio do ataque já é jogo: em The Castle Game o martelo da pessoa conserta a estrutura enquanto a onda bate. Virou a cerca que se levanta e a besta que se recarrega. <https://www.metacritic.com/game/playstation-4/the-castle-game/details>
- **Escolha:** um botão só, que muda conforme o que está perto. Quem escolhe é a posição da pessoa, não um menu. O apito gasta, então tem botão separado e só aparece se houver apito.
- Não achei jogo de defesa em que a pessoa *só* ajuda e nunca luta. Não dá para dizer que não existe.

## Ler a noite num celular
- Chão mais escuro que os bichos, e conferir a foto sem cor. "Se tudo chama atenção, nada chama." <https://gamedeveloper.com/design/how-to-reduce-visual-confusion-in-your-game>
- Luz que separa a figura do fundo: <https://gamedeveloper.com/art/basic-illumination-for-games-part-1-applying-art-concepts-on-interactive-media>
- **Escolha:** a lanterna é uma luz de verdade em cima da pessoa, e o círculo no chão é o alcance da regra (2,2 m). Quem está na luz se assusta; não precisa de número nem de anel fixo. O olho dos Ressecados continua aceso no escuro.
- **Luz:** o renderizador Mobile aceita 8 OmniLight e mais 8 SpotLight por malha. Os lampiões já usam as 8 Omni; a lanterna é Spot, sem sombra. <https://docs.godotengine.org/en/4.4/tutorials/3d/lights_and_shadows.html> (página da 4.4; não achei a mesma frase na da 4.8)

## O que está fora da tela
- Seta na beirada com o retângulo encolhido por uma margem: <https://forum.godotengine.org/t/putting-an-indicator-on-the-edge-of-the-screen-for-an-off-screen-target/29020>
- Estudo dos avisos visuais em jogos (CHI 2018): <https://ilab.ucalgary.ca/static/publications/chi-2018-dillman.pdf>
- **Escolha:** no máximo três, uma por rumo, com o rosto de quem mais preocupa ali. Coral só para o que é grave. Nunca em cima do direcional nem do botão grande.

## Tremor
- Trauma que soma e cai sozinho, com o deslocamento ao quadrado: pouco baque quase não aparece. <https://gdcvault.com/play/1023146/Math-for-Game-Programmers-Juicing> e <https://kidscancode.org/godot_recipes/3.x/2d/screen_shake/>
- Tremor enjoa parte das pessoas: evitar, ou dar como desligar. <https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/117>
- **Escolha:** no máximo 7,5 cm de mundo (uns 7 pontos em 1600), sem girar, só com o Grandão ou máquina rachando, e menor de longe. `Assistir.tremor` desliga; falta a opção na pausa.

## Não confirmado
- O custo de `MultiMesh.set_instance_transform` por quadro num celular médio: medi só aqui, sem tela (ver o relatório da frente).
- Nada disto foi visto num celular de verdade.
