# Trailer de anúncio

Gera `trailer/veu-de-cinzas-trailer.mp4` a partir do jogo real. Precisa de Playwright (Chromium) e ffmpeg. `game/src` não é alterado: os remendos entram só nas respostas HTTP da captura (`lib.mjs`).

```sh
node tools/serve.mjs 8080 &              # servidor do jogo
node tools/trailer/capture.mjs all       # tomadas em 1080p (~0,9 s por quadro; ~30 min)
node tools/trailer/cards.mjs             # textos com as fontes do jogo
node tools/trailer/audio.mjs             # trilha + efeitos pelo motor de áudio do jogo, offline
node tools/trailer/montage.mjs           # cortes, fades, textos, áudio → MP4
```

- `clock.js` relógio virtual: cada quadro avança exatos 1/30 s (jogo, simulação, CSS, sorteios com semente).
- `director.js` câmera, posicionamento de heróis/monstros/bots, habilidades e registro dos efeitos sonoros.
- `shots.mjs` as tomadas; `timeline.mjs` ordem, durações (em compassos da música) e textos.
- Prévia rápida: `node tools/trailer/capture.mjs morvak --still 0.5,1.8` → `.shots/trailer/still_*.jpg`. Recapturar uma: `capture.mjs morvak`.
- Tamanho: `VBR=4000k node tools/trailer/montage.mjs`; volume: `GAIN=0dB`.

Intermediários ficam em `.shots/trailer/` (ignorado pelo git; pode apagar).
