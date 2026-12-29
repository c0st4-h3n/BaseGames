# Sons da V1: pesquisa

> 28/12/2026. O que pesou nas decisões de som, com o que não deu para confirmar.

## Fala em sílabas
- **O que fazem:** recriações do tagarelar de *Animal Crossing* usam um pedaço de som por letra, por volta de 0,075 s cada um (13 por segundo), com tom sorteado de leve em cada pedaço e pausa na pontuação. Variação baixa demais soa robótica; cortar um som em cima do outro estala. [animalese.js](https://github.com/Acedio/animalese.js), [animalese (Rust)](https://docs.rs/crate/animalese/0.2.0), [animalese-tts](https://www.jsdelivr.com/package/npm/animalese-tts).
- **O que escolhi:** quatro sílabas por bicho, não uma por letra. Uma por letra cansa e deixa todos iguais. O que separa os vizinhos é o **ritmo** (de 2,5 a 12 sílabas por segundo, com respiro) tanto quanto o tom. O texto anda na velocidade de quem fala: `Som.falar` devolve o tempo.
- **Três tocadores só da fala**, em rodízio: a sílaba nova não corta a anterior e nunca toma o lugar de um efeito.
- *Não confirmado:* os números da Nintendo. São de fãs.

## Laço de Ogg na Godot 4.8
- `loop=true` no `.import` com `loop_offset=0` repete o arquivo inteiro; `finished` não é emitido em laço. [AudioStreamOggVorbis](https://docs.godotengine.org/en/stable/classes/class_audiostreamoggvorbis.html).
- A documentação não diz se a volta tem falha. **Medi** com `conferir.py --godot`: nenhum laço tem buraco nem estalo na volta. Os de 32 kHz andam 0,001% mais devagar (28 amostras em 65 s), porque a Godot arredonda o passo ao converter a taxa.
- Os laços novos de máquina vão em Ogg mono, não em WAV: 17 s de laço caem de 1,4 MB para 0,14 MB. O preço é decodificar um som a mais enquanto se está perto da máquina. *Não medi o gasto num celular.*
- As notas da 4.8 falam de tocar começar pausado quando o nó não processa ([beta 4](https://godotengine.org/article/dev-snapshot-godot-4-8-beta-4/)); `Som` processa sempre, então não muda nada aqui.

## Volume em celular
- Alvos publicados: portátil da PlayStation -18 LUFS com pico em -1 dBTP; Quest -16 LUFS ([Meta](https://developers.meta.com/horizon/documentation/unity/audio-loudness-meter-overview/)). Alto-falante de celular distorce com som muito cheio ([Audiokinetic](https://www.audiokinetic.com/en/blog/loudness-and-frequency-response-on-popular-smart-phones/)).
- Mantive a escala da V0, que já foi aprovada: efeito em -18, música de -27 a -21. Entrou um **limitador no canal principal** (`AudioEffectHardLimiter`, teto -1 dB): a [documentação dos canais](https://docs.godotengine.org/en/stable/tutorials/audio/audio_buses.html) avisa que passar de 0 dB distorce, e agora podem somar 12 efeitos, 7 máquinas, fala e música.
- `conferir.py` mede também o que sobra num alto-falante pequeno (sem nada abaixo de 400 Hz). Por isso o Grandão tem corpo em 190–400 Hz, não só o grave.
- *Não confirmado:* não achei norma do Android para jogo, nem para fala contra música.

## Não cansar
- A música do dia toca cerca de dois minutos, some em 6 s, deixa 40 s só de passarinho e volta. Saiu e voltou para casa em menos de 90 s: continua de onde estava, em vez de repetir sempre o mesmo começo. É escolha minha, não achei medida publicada.

## Sabor das coisas
- Baião: zabumba com o acento 3+3+2 e triângulo marcando sem parar; a sétima abaixada dá a cara da melodia. [Baião](https://en.wikipedia.org/wiki/Bai%C3%A3o_(music)). As melodias são originais; a junina não cita música conhecida.
- Cigarra: a *Quesada gigas* canta em assobio perto de 2.240 Hz ([Sueur 2002, via Plazi](https://tb.plazi.org/GgServer/html/039E7921FFEDFFBDFC215182FDC5FA07)). A do verão usa 2,2–2,3 kHz e fica baixinho. A gravação do estudo é do México.
