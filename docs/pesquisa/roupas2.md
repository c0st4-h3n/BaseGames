# Pesquisa: as outras 20 roupas

## Acessório por cima do casaco, calça por baixo
- **Problema:** cada roupa é modelada sozinha. Avental, capa e mochila entravam no casaco e na capa de chuva; a alça da jardineira e o martelo do cinto furavam a camisa florida.
- **Escolha:** não fazer uma malha para cada par. A roupa diz na ficha (`arte/roupas.json`) quanto é larga (`folga`), quanto encolhe debaixo de peça larga (`por_baixo`) e se passa por cima do cinto (`cintura`). O `Boneco` duplica a amarração (`Skin`) e aumenta ou diminui só o osso do tronco, para os lados e para a frente. A malha é a mesma; a amarração nova nasce uma vez e fica guardada.
- **Por quê:** a pose de amarração é uma matriz por osso ("offset matrix"). Multiplicar por uma escala antes dela estica no espaço do osso e acompanha todo gesto.
- Link: [Skin, Godot 4.8](https://docs.godotengine.org/en/stable/classes/class_skin.html) (`get_bind_count`, `get_bind_name`, `get_bind_pose`, `set_bind_pose`).
- **Não confirmado:** não achei nada escrito sobre duplicar `Skin` para isso. Vale o que foi visto nas fotos e o que o teste `extra_por_cima_do_casaco` mede.

## Lista que rola com o dedo
- **Problema:** chapéu passou de 7 para 10, e a grade não cabe mais no painel.
- **Escolha:** `ScrollContainer` com zona morta, cartões que deixam o toque passar (`MOUSE_FILTER_PASS`), a pontinha da terceira fila à mostra, e "Sem nada" em primeiro, porque tirar o chapéu é coisa de todo dia.
- **Cuidado:** `ensure_control_visible` não funciona com um nó criado no mesmo quadro; a documentação manda esperar `SceneTree.process_frame`. O painel refaz a lista a cada aba, então espera.
- Links: [ScrollContainer, Godot 4.8](https://docs.godotengine.org/en/stable/classes/class_scrollcontainer.html), [botão dentro de lista com toque](https://forum.godotengine.org/t/clicking-button-inside-scrollcontainer-using-touch/19513), [lista que não rola no Android](https://forum.godotengine.org/t/scrollcontainer-fails-to-scroll-on-android-when/145698) (relato na 4.7.2; lá resolveu com "Emulate Mouse From Touch").
- **Não confirmado:** rolar com o dedo num celular de verdade. Aqui só há o toque simulado dos testes.

## Miniaturas
- **Escolha:** nada de foto em `interface/fotos/`: as roupas de hoje usam a miniatura ao vivo, com a cara e a cor da própria pessoa. Mochila, asa e capa são fotografadas de costas, e avental e colar de mais longe (`foto` na ficha). A festa do nível usa a mesma miniatura: quem ganhou aparece vestido com o que ganhou.
- **Medido:** 40 roupas somam 20.425 triângulos e 2,2 MB no `roupas.glb` (eram 10.775 e 1,1 MB). A pessoa vestida mais pesada tem 4.999 de 5.000.

## Preço e amizade
- **Escolha:** nível 5 custa de 680 a 960 moedas e sempre um pouco do que só aquele vizinho faz. Do nível 2 ao 4, de 90 a 590.
- **Medido** com o jogador automático: no primeiro ano ninguém chega ao nível 5; em três anos ele chega com os doze e compra 6 das 12 roupas de nível 5. A conta "tem a maior parte das coisas em um ano" deixou de incluir essas doze.
- **Não confirmado:** se o ritmo é gostoso para uma pessoa.
