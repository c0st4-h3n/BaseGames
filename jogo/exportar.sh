#!/usr/bin/env bash
# Testa e gera o APK. Uso: jogo/exportar.sh [saida.apk]
# Precisa: GODOT (executavel 4.8 com os modelos de exportacao), Java 17 e SDK do Android configurados no editor, e a chave em
# GODOT_ANDROID_KEYSTORE_RELEASE_PATH, _USER e _PASSWORD. A chave nunca entra no repositorio.
set -euo pipefail
cd "$(dirname "$0")"
: "${GODOT:=godot}" "${GODOT_ANDROID_KEYSTORE_RELEASE_PATH:?falta a chave}"
saida="$(realpath -m "${1:-../massinha-v0.apk}")"
"$GODOT" --headless --path . --import >/dev/null 2>&1 || true
"$GODOT" --headless --path . res://testes/rodar.tscn 2>&1 | grep -vE "^$|Picked up|Godot Engine"
[ "${PIPESTATUS[0]}" = 0 ] || { echo "Testes falharam: APK nao gerado"; exit 1; }
rm -f "$saida"
"$GODOT" --headless --path . --export-release Android "$saida" 2>&1 | grep -E "^ERROR|Cannot|Signed" || true
[ -s "$saida" ] || { echo "Exportacao falhou"; exit 1; }
rm -f "$saida.idsig"
ls -la "$saida"
