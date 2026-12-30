# Terreno 0.4: bater, derrubar, abrir a terra

O que li antes de fazer (dezembro de 2026) e o que mudou na decisão.

**O golpe**
- [Checklist de game feel para Godot 4](https://forum.godotengine.org/t/game-feel-checklist-for-godot-4-hit-stop-trauma-shake-coyote-time-and-more/145340.md) e [impacto e hit stop em 2026](https://gamineai.com/blog/pixel-art-combat-fx-hitstop-smear-frames-impact-timing-2026): parar de 40 a 100 ms no contato dá peso; parar sempre e tremer a câmera cansa. → A pessoa crava **uma pose a mais** no contato (83 ms). Nada congela, a câmera não treme: quem treme é a árvore.
- [Designing Game Feel, revisão de 200 fontes](https://arxiv.org/abs/2011.09201v1): o retorno tem que chegar em mais de um sentido ao mesmo tempo. → Som, lasca, tremor e marca saem todos na pose 2, a do contato, e não no toque do dedo.
- [Conversa sobre cortar árvore no itch.io](https://itch.io/post/7874818) e [no fórum da Klei](https://forums.kleientertainment.com/forums/topic/33937-choping-down-dead-trees-feels-odd/): árvore que some no último golpe parece erro; o que satisfaz é o tombo. → Ela inclina, para, cai para longe de quem bateu, quica e só então vira pedaços.

**Massinha**
- [Claymation, Adobe](https://www.adobe.com/creativecloud/animation/discover/claymation), [Videomaker](https://www.videomaker.com/article/18027-stop-motion-a-step-by-step-guide) e [School of Motion](https://www.schoolofmotion.com/tutorials/claymation-cinema-4d): poses em dois, amassar só no impacto e guardar o volume. → Achata em Y e alarga em X e Z na mesma conta, só na pose do contato, a 12 por segundo.
- Massa cortada mostra o miolo liso. → Os cacos da pedra saem de cortes por plano na própria malha, com tampa da cor mais clara; o tronco tombado e o toco têm a mesma tampa.

**O que fica no chão**
- [Animal Crossing: o toco fica](https://game8.co/games/Animal-Crossing-New-Horizons/archives/284600) e [volta a ser árvore?](https://gamerant.com/do-trees-grow-back-in-animal-crossing-new-horizons-cut-down-stumps/): o toco diz que ali havia árvore, mas tirar um por um é a tarefa que mais irrita. → O toco fica até de manhã, dá para passar por cima e some na hora se atrapalhar uma construção.

**Desenhar sem engasgar**
- [MultiMesh, Godot 4.8](https://docs.godotengine.org/en/4.8/classes/class_multimesh.html): mudar uma cópia não refaz as outras. → O tremor é na própria cópia do lote; ao cair, a cópia encolhe a zero e só o que se mexe vira peça solta.
- [ArrayMesh, Godot 4.8](https://docs.godotengine.org/en/4.8/classes/class_arraymesh.html): dá para trocar só um trecho dos atributos. → A sombra da árvore sai do chão reescrevendo só as linhas de pontos em volta dela.
- Medido aqui: peça solta de `MeshInstance3D` sai escura nas primeiras poses, até o desenho dela ficar pronto. → Ela é um lote de uma cópia, com o mesmo formato de malha, e já nasce certa.
