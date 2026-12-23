#!/bin/bash
# uso: sheet.sh <saida> <query da folha> [w] [h] [extra...]
cd "$(dirname "$0")/../../.."; o=.shots/monsters/$1.png; q="$2"; w=${3:-1600}; h=${4:-1000}; shift 4 2>/dev/null || shift $#
node tools/shot.mjs "http://localhost:8080/dev/monsters-sheet.html?$q" "$o" --w $w --h $h --wait 1500 "$@"
