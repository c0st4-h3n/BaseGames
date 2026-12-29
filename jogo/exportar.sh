#!/usr/bin/env bash
# Testa e gera o APK. Uso: jogo/exportar.sh [saida.apk]
# Precisa: GODOT (executavel 4.8 com os modelos de exportacao), Java 17 e SDK do Android configurados no editor, apksigner, e a
# chave em GODOT_ANDROID_KEYSTORE_RELEASE_PATH, _USER e _PASSWORD. A chave nunca entra no repositorio.
# Antes de mandar um APK novo: subir config/version em project.godot e version/code e version/name em export_presets.cfg.
set -uo pipefail
cd "$(dirname "$0")"
: "${GODOT:=godot}" "${GODOT_ANDROID_KEYSTORE_RELEASE_PATH:?falta a chave}"
saida="$(realpath -m "${1:-../massinha-v0.apk}")"
diario="$(mktemp)"; dentro="$(mktemp -d)"; trap 'rm -rf "$diario" "$dentro"' EXIT
parar() { grep -E "ERROR|falhou|FALHA" "$diario" | head -20; echo "PAROU: $1. APK nao gerado."; exit 1; }

timeout 300 "$GODOT" --headless --path . --import >"$diario" 2>&1 || parar "a importacao falhou"
# as partes dos testes rodam uma por nucleo, cada uma no seu diario e com o seu lugar de salvar. Num ensaio, PARTES="jogo telas" escolhe quais
read -ra partes <<<"${PARTES:-$(sed -n 's/^const ARQUIVOS := \[\(.*\)\]/\1/p' testes/rodar.gd | tr -d '",')}"
[ "${#partes[@]}" -gt 0 ] || parar "nao achei a lista de testes"
testar() {  # testar <pasta do jogo> <partes...>
  local onde="$1" p; shift
  for p in "$@"; do
    while [ "$(jobs -rp | wc -l)" -ge "$(nproc)" ]; do wait -n; done
    mkdir -p "$dentro/dados/$p"
    XDG_DATA_HOME="$dentro/dados/$p" timeout 240 "$GODOT" --headless --fixed-fps 60 --path "$onde" res://testes/rodar.tscn -- so="$p" tamanho="${TAMANHO:-1600x720}" >"$diario.$p" 2>&1 &
  done
  wait
  for p in "$@"; do cat "$diario.$p"; rm -f "$diario.$p"; done >"$diario"
  rm -rf "$dentro/dados"
  grep -qE "SCRIPT ERROR|Parse Error|Compile Error" "$diario" && parar "os testes deram erro de script em $onde"
  [ "$(grep -cE "conferencias, 0 falhas$" "$diario")" = "$#" ] || parar "os testes falharam, travaram ou nao chegaram ao fim em $onde"
  grep -E "^ok|conferencias" "$diario"
}
testar . "${partes[@]}"
[ -n "${PARTES:-}" ] || { echo "Em tela de tablet:"; TAMANHO=1600x1200 testar . telas telas_vila telas_fazenda criar por_dentro noite; }

# a Godot guarda copia das cenas ja exportadas e nao percebe quando um script muda de pasta: comecar sempre do zero
rm -rf .godot/exported
rm -f "$saida"
timeout 300 "$GODOT" --headless --path . --export-release Android "$saida" >"$diario" 2>&1
grep -qE "SCRIPT ERROR|Parse Error|Compile Error" "$diario" && { rm -f "$saida"; parar "a exportacao deu erro de script"; }
[ -s "$saida" ] || parar "a exportacao falhou"
apksigner verify "$saida" >/dev/null 2>&1 || { rm -f "$saida"; parar "a assinatura nao confere"; }
rm -f "$saida.idsig"

# o que vale e o que esta dentro do APK: abrir como o celular abre e jogar os testes de tela ali mesmo
unzip -q "$saida" 'assets/*' -d "$dentro/apk" || parar "nao abriu o APK"
{ [ -e "$dentro/apk/assets/testes" ] || [ -e "$dentro/apk/assets/ferramentas" ]; } && { rm -f "$saida"; parar "os testes ou as ferramentas foram junto no APK"; }
cp -r testes "$dentro/apk/assets/"
XDG_DATA_HOME="$dentro/abre" timeout 60 "$GODOT" --headless --fixed-fps 60 --path "$dentro/apk/assets" --script res://testes/abre.gd >"$diario" 2>&1
grep "^ABRIU" "$diario"
grep -q "^ABRIU CERTO" "$diario" || { mv "$saida" "$saida.ruim"; parar "o APK nao abre na fazenda (guardado em $saida.ruim)"; }
echo "Dentro do APK:"
testar "$dentro/apk/assets" jogo vizinhos silhueta telas telas_fazenda telas_vila noite criar por_dentro lugar jornada textos sons dez_dias revisao folego amostra partida_antiga
ls -la "$saida"
