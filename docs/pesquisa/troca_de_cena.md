# Troca de cena: o jogo fechava ao visitar a vila pronta (0.3.0)

- **O que a Godot faz**: `change_scene_to_file` e `reload_current_scene` tiram a cena velha da árvore na hora e só apagam e põem a nova no fim do quadro. Entre os dois, os nós velhos existem, mas `get_viewport()` devolve nulo.
- **O que batia ali**: o `Compasso` é autoload, então continua vivo na troca e avisa quem ainda está ligado a ele, inclusive quem já saiu da árvore.
- **Motor de desenvolvimento e motor final são diferentes**: chamar função em nulo é "SCRIPT ERROR" no primeiro e falha de segmentação no segundo. Medido aqui, com `linux_release.x86_64` da 4.8 e o conteúdo do APK 0.3.0: forçando a batida, fecha em 4 de 4 estações.
- **A regra**: trocar de cena só por `Compasso.trocar_cena`, que cala o compasso até a cena nova chegar.
- **Relatos parecidos que li antes de achar**: https://github.com/godotengine/godot/issues/85692 (aberto: a cena é apagada enquanto uma função dela ainda roda) e https://forum.godotengine.org/t/game-crashes-when-unloading-scene/117696. Não eram a nossa causa. As sub-telas do criador de personagem ficaram como estavam.
