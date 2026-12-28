# Sons do jogo

Gera tudo que está em `jogo/som/` por código: bolha, massa apertada, madeira, kalimba, marimba, ukulele, assobio e voz de bicho. Nada é gravado nem baixado, então não há licença de terceiros. Para mudar um som, muda o código e gera de novo; o resultado sai igual a cada vez.

## Gerar e conferir

Precisa de Python com `numpy` e `pillow`, e do `ffmpeg` com `libvorbis`.

```bash
cd arte/sons
python gerar.py                    # tudo, cerca de 30 segundos
python gerar.py farelo musica_dia  # só o que começa com esses nomes
python conferir.py --imagens /tmp/sons --godot CAMINHO_DA_GODOT
```

`conferir.py` mede pico, volume (LUFS), agudo, pontas, duração, emenda do laço e a harmonia das partituras, e desenha os espectrogramas. Com `--godot`, toca cada laço por dentro da Godot, num projeto descartável, e mede a emenda como ela sai no jogo.

| Arquivo | O que tem |
|---|---|
| `sintese.py` | Filtros, instrumentos, mesa de mistura e medida de volume |
| `efeitos.py` | Um efeito por função, e o volume de cada um em `ALVO` |
| `musicas.py` | Partituras (nota e tempos, compasso por compasso) e os dois ambientes |

## Formato

| O quê | Formato | Por quê |
|---|---|---|
| Efeito curto | WAV 16 bits, 44,1 kHz, mono, importado em QOA (o padrão da Godot) | Leve para tocar vários ao mesmo tempo |
| `moinho_laco`, `forno_laco` | WAV importado **sem compressão** (`compress/mode=0`) | Em QOA, a 4.8 erra as primeiras amostras depois da volta, um estalo leve. Medido, não achado na documentação |
| Música e ambiente | Ogg Vorbis, estéreo, `loop=true` | O WAV ficaria quase vinte vezes maior, e só tocam um ou dois por vez |

Fontes, na documentação da Godot 4.8: [importar áudio](https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/importing_audio_samples.html), [WAV](https://docs.godotengine.org/en/stable/classes/class_resourceimporterwav.html) e [Ogg Vorbis](https://docs.godotengine.org/en/stable/classes/class_resourceimporteroggvorbis.html).

**Os `.import` dos laços fazem parte da entrega.** Sem eles, a Godot importa a música sem repetir. Se sumirem, `gerar.py` cria de novo.

## Volume

- Efeitos ficam em -18 LUFS no trecho mais alto. O que se repete muito fica de 2 a 5 abaixo: passo, toque, escolher, girar, pegada.
- Pico no máximo em -3 dBFS. Som comprido e cantado, como a vaca, tem pico menor para não soar mais alto que os outros.
- Música fica embaixo dos efeitos: dia -24, noite -28, ataque -21, fim -19. Ambientes em -36 e -38. Tudo em `ALVO`.
- Os sons musicais e a música do dia estão em dó maior, e a do ataque em lá menor, para combinarem quando tocam juntos.
