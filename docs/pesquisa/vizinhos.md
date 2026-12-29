# Vizinhos vivos: o que foi pesquisado e o que ficou

## Escolhas
- **Poses assadas, sem `AnimationPlayer` tocando.** Cada clipe vira uma tabela de poses a 12 por segundo na primeira vez que o bicho aparece, e a batida só copia a pose para o esqueleto. Medido aqui: 2 µs por bicho contra 6,4 µs do `seek`. O modo manual do `AnimationMixer` só anda por `advance()`, então a passagem entre gestos (uma ou duas poses do meio) é nossa.
- **Uma malha por bicho, 12 esqueletos no máximo.** O Godot não deixa de calcular esqueleto que está fora da tela, e o agrupamento automático de desenhos só existe no Forward+. Por isso corpo, roupa e ferramenta são uma malha só, e fora da vista ninguém troca de pose: só a posição anda.
- **Pé cravado.** O corpo é posto a partir do pé que está no chão, não o contrário: a cada pose o pé de apoio volta ao mesmo ponto e o corpo é que avança. A velocidade sai do clipe. Pior caso nos testes de sete dias: abaixo de 0,5 cm por pose.
- **Caminho em grade, com A* próprio.** O chão do jogo já é uma grade de 1 m que muda quando a pessoa constrói; refazer malha de navegação no meio do jogo é o que a documentação manda evitar no celular. O `AStarGrid2D` com pulo ignora os pesos, e o peso é o que faz o vizinho preferir a calçada. A rota é pensada uma por batida.
- **Rotina por hora, com sorteio dentro da hora.** A hora diz o lugar, como em Stardew Valley, onde a agenda é uma lista de hora, quadrado, para onde olha e animação. Dentro da hora o vizinho escolhe entre sentar, conversar, cheirar flor e olhar a água, para dois dias não saírem iguais.
- **Tudo em degraus de 1/12 s, cada um no seu ritmo.** "On twos" vale para o corpo; balão, janela e copa que se abre seguem a mesma batida. Câmera, dedo e painel continuam lisos.
- **Dança pela posição da música**, não por relógio próprio: a pose sai do ponto em que a música está, então pausar ou travar não tira ninguém do compasso.

## De onde
- [AnimationMixer, Godot 4.8](https://docs.godotengine.org/en/4.8/classes/class_animationmixer.html): modo manual e `advance()`.
- [Fórum do Godot: muitos personagens com esqueleto](https://forum.godotengine.org/t/performance-of-crowds-of-animated-rigged-characters-in-3d/130409): esqueleto fora da tela continua custando; parar a animação de longe foi o maior ganho; `AnimationTree` é caro.
- [Desempenho em 3D](https://docs.godotengine.org/en/4.8/tutorials/performance/optimizing_3d_performance.html): agrupamento automático só no Forward+.
- [Desempenho da navegação](https://docs.godotengine.org/en/4.8/tutorials/navigation/navigation_optimizing_performance.html) e [AStarGrid2D](https://docs.godotengine.org/en/latest/classes/class_astargrid2d.html): custo de refazer a malha; o pulo ignora os pesos.
- [Agenda dos moradores de Stardew Valley](https://stardewvalleywiki.com/Modding:Schedule_data): o formato da rotina.
- [Animação em degraus no Aranhaverso](https://www.cgspectrum.com/blog/spider-man-into-the-spider-verse-how-they-got-that-mind-blowing-look): "on twos".

## Não confirmado
- Como New Horizons escolhe o que cada vizinho faz: [a matéria sobre a palestra da CEDEC 2020](https://www.siliconera.com/nintendo-on-how-animal-crossing-new-horizons-lovable-villagers-were-created/) apareceu na busca, mas a página recusou a leitura.
- Quanto custa em celular de verdade. Os números são deste computador, sem placa de vídeo.
- Como Animal Crossing e Stardew tratam quem está fora da tela (não achei fonte dos autores).
- Custo publicado de `set_bone_pose` e técnica publicada de pé cravado em animação por degraus: a nossa foi feita e medida aqui.
