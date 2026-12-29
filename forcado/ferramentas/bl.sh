#!/bin/bash
# uso: ferramentas/bl.sh nome [nome...]   roda blender/<nome>.py (modelos, zonas). Usa fila: no máximo 2 Blenders na máquina.
. "$(dirname "$0")/ambiente.sh"; cd $RAIZ/blender
um() { timeout 420 $BLENDER -b -t 2 -P $1.py 2>&1 | grep -E "##|Error|error:|line [0-9]+|Traceback|Warning: inv" | sed "s/^/[$1] /"; }
for n in "$@"; do ( vaga blender 2 um ${n%.py} ) & done; wait
