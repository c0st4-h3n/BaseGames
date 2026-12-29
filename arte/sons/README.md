# Sons do jogo

Gera tudo que está em `jogo/som/` por código: bolha, massa apertada, madeira, kalimba, marimba, ukulele, assobio e voz de bicho. Nas festas entram viola, sanfona, pife, triângulo e zabumba de brinquedo. Nada é gravado nem baixado, então não há licença de terceiros. Para mudar um som, muda o código e gera de novo; o resultado sai igual a cada vez.

## Gerar e conferir

Precisa de Python com `numpy` e `pillow`, e do `ffmpeg` com `libvorbis`.

```bash
cd arte/sons
python gerar.py                    # tudo, uns 3 minutos
python gerar.py farelo musica_dia  # só o que começa com esses nomes
python gerar.py --falta            # só o que ainda não existe
python conferir.py --imagens /tmp/sons --godot CAMINHO_DA_GODOT
```

`conferir.py` mede pico, volume (LUFS), o que sobra num alto-falante de celular, agudo, silêncio nas pontas, duração, emenda do laço, a conversa inteira de cada vizinho e a harmonia das partituras, e desenha os espectrogramas. Com `--godot`, toca cada laço por dentro da Godot, num projeto descartável, e mede a emenda como ela sai no jogo.

| Arquivo | O que tem |
|---|---|
| `sintese.py` | Filtros, instrumentos, mesa de mistura e medida de volume |
| `efeitos.py` | Efeitos da V0, e o volume de cada um em `ALVO` |
| `efeitos_vila.py` | Amizade, vila, máquinas novas, Ressecados novos |
| `efeitos_obra.py` | A 0.4: machado, picareta, moita, árvore, pedra, o Mestre João, a casa que cresce, o cata-vento e o trabalho da granja, da leiteria e da fiação |
| `vozes.py` | A voz dos 16 vizinhos: uma linha por bicho em `BICHOS` |
| `conversa.py` | Imita o `Som.falar` da Godot, lendo a tabela `FALAS` de `som.gd`, para medir a conversa inteira |
| `musicas.py` | Partituras (nota e tempos, compasso por compasso) e os dois ambientes da V0 |
| `estacoes_e_festas.py` | O tema do dia nas quatro estações, feira, casa, festas, Grandão e o ar de cada estação |

## A voz dos vizinhos

Cada um tem quatro sílabas (`voz_<id>_1..4`), uma risada (`_ri`) e um susto (`_susto`). Tom, garganta, rouquidão, coaxado e tremor estão em `vozes.py`; **ritmo, respiro, velocidade do texto e volume** estão em `FALAS`, no `som.gd`. Mudou a tabela, rode `conferir.py`: ele mede a conversa de cada um e avisa se dois ficaram parecidos demais.

A Mimosa, a Filó e a Dalva falam como os outros: nenhuma muge, cacareja ou bale. O Mestre João assobia numa das quatro sílabas (`assobia`, em `vozes.py`).

## Formato

| O quê | Formato | Por quê |
|---|---|---|
| Efeito curto e sílaba | WAV 16 bits, mono, importado em QOA (o padrão da Godot) | Leve para tocar vários ao mesmo tempo |
| Taxa dos novos | 22,05 kHz quando acima de 10 kHz sobra menos de 0,01% da energia; senão 44,1 | Metade do tamanho. `gerar.py` decide sozinho |
| `moinho_laco`, `forno_laco` | WAV importado **sem compressão** (`compress/mode=0`) | Em QOA, a 4.8 erra as primeiras amostras depois da volta, um estalo leve. Medido, não achado na documentação |
| Efeito de um segundo ou mais, risada, susto e laço novo | Ogg mono, 32 kHz | Dez vezes menor que o WAV, e tocam poucos por vez |
| Música e ambiente | Ogg Vorbis, estéreo, `loop=true`. Os novos em 32 kHz | O WAV ficaria quase vinte vezes maior. Em 32 kHz o arquivo é 11% menor e o erro também (medido em `musica_dia`) |

Fontes, na documentação da Godot 4.8: [importar áudio](https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/importing_audio_samples.html), [WAV](https://docs.godotengine.org/en/stable/classes/class_resourceimporterwav.html) e [Ogg Vorbis](https://docs.godotengine.org/en/stable/classes/class_resourceimporteroggvorbis.html). O que mais pesou na V1 está em [docs/pesquisa/sons.md](../../docs/pesquisa/sons.md).

**Os `.import` dos Ogg e dos laços fazem parte da entrega.** Sem eles, a Godot importa a música sem repetir. Se sumirem, `gerar.py` cria de novo.

## Volume

- Efeitos ficam em -18 LUFS no trecho mais alto. O que se repete muito fica de 2 a 5 abaixo: passo, toque, escolher, girar, pegada, machado, martelo. O cata-vento é o mais baixo (-26), porque range a manhã inteira. A pancada do Grandão e a terra que revive ficam em -16.
- Pico no máximo em -3 dBFS. Som comprido e cantado, como o assobio do Mestre João, tem pico menor para não soar mais alto que os outros.
- Música fica embaixo dos efeitos: casa -27, dia -24, feira -23, festas -22, Grandão e ataque -21, fim -19. Ambientes de -36 a -38. Tudo em `ALVO`.
- A conversa fica por volta de -23,5, e a música encolhe para 60% enquanto alguém fala.
- Os sons musicais e a música do dia estão em dó maior, e a do ataque em lá menor, para combinarem quando tocam juntos. O luau está em fá e a colheita em sol, os dois vizinhos de dó.
