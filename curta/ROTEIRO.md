# O OVO PRETO — curta 9:16 (72 s) · estilo Gibi 3D

**Premissa:** nessa cidade, todo menino que faz 16 ganha um pet, e o pet diz o que ele vai ser da vida. Os pets têm raridade.

**Estrutura (a mesma do vídeo de referência):**
1. Gancho com a regra da cidade, nos primeiros 3 segundos.
2. Explicação do sistema, rápida e visual. Aqui entram as raridades.
3. Regra proibida ou mistério (o ovo preto).
4. Perda pessoal (o melhor amigo, Téo).
5. "Hoje fui eu".
6. Virada (o pet quebra a regra).
7. Ameaça e fuga.
8. Cliffhanger ("PARTE 2?").

Narração em 1ª pessoa, com legenda karaokê palavra por palavra. A cada fala corta para um plano novo, de 1 a 3 s.

## Raridades
| Ovo | Raridade | Pet | Profissão |
|---|---|---|---|
| Cinza | COMUM ★ | Hamster | Contador |
| Azul | RARO ★★ | Cachorro | Bombeiro |
| Roxo | ÉPICO ★★★ | Coruja | Cientista |
| Dourado | LENDÁRIO ★★★★ | Dragão | Prefeito (3 vezes em 100 anos) |
| **Preto** | ??? | Breu | "o que você quiser" |

## Narração e planos
| # | Tempo | Fala | Plano |
|---|---|---|---|
| L1 | 0:00 | Na minha cidade, quando um menino faz dezesseis anos, ele ganha um pet. | Close do Zeca (crachá "16"), depois um ovo misterioso racha com raios dourados |
| L2 | 0:04 | E o pet fala uma frase só: ele diz o que você vai ser da vida. | Cachorro com o balão "VOCÊ VAI SER..." |
| L3 | 0:07 | Os pets nascem da Chocadeira, bem no meio da praça. | Drone da praça, depois um contra-plongée da Chocadeira |
| L4 | 0:10 | Ovo cinza é comum. Sai um hamster, e você vai ser contador. | Ovo cai pela rampa, rótulo COMUM ★, balão "CONTADOR." |
| L5 | 0:14 | Ovo azul é raro. Sai um cachorro, e você vai ser bombeiro. | RARO ★★, "BOMBEIRO!" |
| L6 | 0:18 | Ovo roxo é épico. Uma coruja, e você vai ser cientista. | ÉPICO ★★★, "CIENTISTA." |
| L7 | 0:22 | E o dourado é lendário. Um dragão. Em cem anos, ele saiu três vezes, e os três viraram prefeito. | LENDÁRIO ★★★★ com flash, a multidão comemora com confete, depois o prefeito com o dragão no ombro |
| L8 | 0:28 | O pet nunca erra. Ninguém escolhe. Ninguém reclama. | Pan lento pela multidão com os pets |
| L9 | 0:32 | Mas tem um ovo que ninguém comenta. O preto. | Museu escuro com o ovo preto na redoma e um "boom" |
| L10 | 0:35 | Quem tira o ovo preto, some. | Pan pelos cartazes "SUMIU": BETO, CAIO, RUI, TÉO |
| L11 | 0:37 | Ano passado, o Téo, meu melhor amigo, tirou o ovo preto. | Flashback em sépia: Téo assustado diante do ovo preto |
| L12 | 0:40 | No dia seguinte, a casa dele tava vazia. E todo mundo fingiu que ele nunca existiu. | Casa do Téo à noite, depois o Zeca triste enquanto as pessoas passam sem olhar |
| L13 | 0:46 | Hoje eu fiz dezesseis. | Close do Zeca decidido, céu vermelho de tensão, caixa "HOJE." |
| L14 | 0:47 | Eu subi no palco, a Chocadeira tremeu, | Zeca sobe a escada, e a máquina treme ("TREEEM!") |
| L15 | 0:50 | e caiu o ovo preto. | O ovo preto cai: "TUM!" |
| L16 | 0:52 | A praça inteira ficou em silêncio. | Close da Nina em choque, depois uma vista aérea da praça congelada |
| L17 | 0:54 | O ovo rachou, e saiu uma coisinha preta, do tamanho da minha mão. | Fumaça escura, o Breu aparece e fica na palma do Zeca |
| L18 | 0:58 | Ela olhou pra mim e disse uma frase que nenhum pet nunca tinha dito: | POV do Zeca: o Breu olha para cima, depois close do Zeca |
| L19 | 1:01 | *(voz do pet)* Você vai ser o que você quiser. | Balão grande com brilho roxo |
| L20 | 1:03 | O prefeito ficou branco, e os guardas vieram correndo na minha direção. | O prefeito empalidece e suando fica bravo, depois guardas correm pelo corredor ("PEGA ELE!") |
| L21 | 1:08 | *(sussurro)* Corre. O Téo tá esperando a gente. | O Breu no ombro sussurra, com balão tracejado |
| — | 1:10 | — | O Zeca corre para a câmera com linhas de velocidade. Título "O OVO PRETO" e "PARTE 2?" |

## Arquivos
- `film.html`: renderizador determinístico (Three.js). `renderAt(t)` desenha o quadro do tempo `t` em 1080×1920. Abra no navegador e chame `renderAt(30)` no console para ver qualquer momento.
- `render.js`: Playwright renderiza todos os quadros a 30 fps (`node render.js 4` usa 4 abas em paralelo).
- `lines.json`, `synth.py`: falas e síntese de voz (Piper, voz pt_BR-faber-medium). Produz `timeline.json`.
- `audio.py`: trilha procedural, efeitos e mix com ducking sob a narração.
- `captions.py`: legenda karaokê `.ass` (Nunito Black, palavra atual em amarelo).
- Montagem: `ffmpeg -framerate 30 -i frames/%05d.jpg -i mix.wav -vf "subtitles=legenda.ass:fontsdir=fonts" -c:v libx264 -crf 20 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest o-ovo-preto.mp4`

Para trocar a voz, grave as falas por cima seguindo os tempos de `timeline.json`, ou gere outros `wav/L*.wav` e rode de novo `audio.py`.
