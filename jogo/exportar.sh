#!/usr/bin/env bash
# Testa e gera o APK. Uso: jogo/exportar.sh [saida.apk]
# Precisa: GODOT (executavel 4.8 com os modelos de exportacao), Java 17 e SDK do Android configurados no editor, apksigner, e a
# chave em GODOT_ANDROID_KEYSTORE_RELEASE_PATH, _USER e _PASSWORD. A chave nunca entra no repositorio.
# Antes de mandar um APK novo: subir config/version em project.godot e version/code e version/name em export_presets.cfg.
set -uo pipefail
cd "$(dirname "$0")"
: "${GODOT:=godot}" "${GODOT_ANDROID_KEYSTORE_RELEASE_PATH:?falta a chave}"
saida="$(realpath -m "${1:-../massinha-v0.apk}")"
diario="$(mktemp)"; trap 'rm -f "$diario"' EXIT
parar() { grep -E "ERROR|falhou|FALHA" "$diario" | head -20; echo "PAROU: $1. APK nao gerado."; exit 1; }

timeout 300 "$GODOT" --headless --path . --import >"$diario" 2>&1 || parar "a importacao falhou"
# as partes dos testes rodam juntas, cada uma no seu diario
partes=(regras fabrica partida ataque combate salvar jogo telas dez_dias revisao folego da_prova)
for p in "${partes[@]}"; do
  timeout 120 "$GODOT" --headless --fixed-fps 60 --path . res://testes/rodar.tscn -- so="$p" >"$diario.$p" 2>&1 &
done
wait
for p in "${partes[@]}"; do cat "$diario.$p"; rm -f "$diario.$p"; done >"$diario"
grep -qE "SCRIPT ERROR|Parse Error|Compile Error" "$diario" && parar "os testes deram erro de script"
[ "$(grep -cE "conferencias, 0 falhas$" "$diario")" = "${#partes[@]}" ] || parar "os testes falharam, travaram ou nao chegaram ao fim"
grep -E "^ok|conferencias" "$diario"

rm -f "$saida"
timeout 300 "$GODOT" --headless --path . --export-release Android "$saida" >"$diario" 2>&1
grep -qE "SCRIPT ERROR|Parse Error|Compile Error" "$diario" && { rm -f "$saida"; parar "a exportacao deu erro de script"; }
[ -s "$saida" ] || parar "a exportacao falhou"
apksigner verify "$saida" >/dev/null 2>&1 || { rm -f "$saida"; parar "a assinatura nao confere"; }
rm -f "$saida.idsig"
ls -la "$saida"
