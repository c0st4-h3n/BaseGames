#!/bin/bash
# monta o zip para levar o projeto a outro computador: jogo pronto com three.js junto, scripts do Blender, ferramentas e documentos. uso: pacote.sh saida.zip
. "$(dirname "$0")/ambiente.sh"; saida=$(realpath -m "${1:?diga o arquivo de saída}"); [ -e "$saida" ] && { echo "já existe: $saida"; exit 1; }; t=$(mktemp -d); d=$t/forcado; mkdir -p "$d"
cd "$RAIZ" && cp -r web ferramentas trailer jogar.bat jogar.ps1 jogar.sh *.md "$d/" && mkdir -p "$d/blender" && cp blender/*.py "$d/blender/" && cp "$THREE_JS" "$d/web/three.min.js"
sed -i 's#https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.min.js#three.min.js#' "$d/web/index.html"; grep -q 'src="three.min.js"' "$d/web/index.html" || { echo "não achei a linha do three.js em index.html"; exit 1; }
python3 "$RAIZ/ferramentas/letras.py" "$d/web" || echo "sem as letras locais: o jogo vai buscá-las no Google"
# só cor e relevo das fotos usadas pelos pintores (ambientCG, domínio público)
for f in "$ACG_DIR"/*/; do n=$(basename "$f"); grep -rqs "$n" blender/*.py || continue; mkdir -p "$d/blender/photos/$n"; for m in "$f"*_Color.jpg "$f"*_Displacement.jpg; do cp "$m" "$d/blender/photos/$n/"; done; done
cd "$t" && zip -qr9 "$saida" forcado && ls -la "$saida" && unzip -l "$saida" | tail -1
