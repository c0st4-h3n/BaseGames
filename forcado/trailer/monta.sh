#!/bin/bash
# Junta os planos, o som e as tarjas num filme só. uso: monta.sh PASTA_DOS_PLANOS PASTA_DO_SOM SAIDA.mp4   (SO_SOM=1 faz só o som, em wav)
set -e; aqui=$(cd "$(dirname "$0")" && pwd); de=$(realpath "$1"); som=$(realpath "$2")
# a música cede um pouco quando um golpe estala
mix="[1:a]volume=2.1,asplit=2[ef][ch];[0:a][ch]sidechaincompress=threshold=0.09:ratio=2.2:attack=6:release=180[mu];[mu][ef]amix=inputs=2:normalize=0,afade=t=out:st=94.2:d=1.8"
# ganho fixo até ALVO LUFS e um limitador no teto: um normalizador comum mata a diferença entre o silêncio e a pancada
I=$(ffmpeg -hide_banner -nostats -i "$som/musica.wav" -i "$som/efeitos.wav" -filter_complex "$mix,ebur128" -f null - 2>&1 | grep -A3 "Integrated" | sed -n 's/.*I: *\(-[0-9.]*\) LUFS.*/\1/p' | tail -1)
ganho=$(awk "BEGIN{print ${ALVO:--14.5} - ($I)}"); echo "mistura em $I LUFS, ganho $ganho dB"
ffmpeg -y -hide_banner -loglevel error -i "$som/musica.wav" -i "$som/efeitos.wav" -filter_complex "$mix,volume=${ganho}dB,alimiter=limit=0.85:attack=4:release=90:level=false" -ar 48000 "$som/mistura.wav"
[ -n "$SO_SOM" ] && exit 0
node -e "for (const p of require('$aqui/planos.js').planos) console.log(\"file '$de/\" + p.id + \".mp4'\")" > "$som/lista.txt"
ffmpeg -y -hide_banner -loglevel error -f concat -safe 0 -i "$som/lista.txt" -i "$som/mistura.wav" -vf "eq=gamma=${GAMA:-1.07},pad=1920:1080:0:132:black,format=yuv420p" -map 0:v -map 1:a \
  -c:v libx264 -preset ${PRESET:-medium} -crf ${CRF:-19} -maxrate 14M -bufsize 28M -profile:v high -c:a aac -b:a 224k -movflags +faststart -shortest "$3"
