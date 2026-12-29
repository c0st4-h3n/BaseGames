#!/bin/bash
# Forcado no Mac e no Linux: sobe um servidor local e abre o navegador. Precisa do python3, que já vem no sistema.
cd "$(dirname "$0")/web" || exit 1; porta=8123; while lsof -i :$porta >/dev/null 2>&1; do porta=$((porta + 1)); done
echo "Forcado em http://localhost:$porta  (Ctrl+C para parar)"; (sleep 1; (command -v open >/dev/null && open "http://localhost:$porta") || xdg-open "http://localhost:$porta" >/dev/null 2>&1) &
exec python3 -m http.server $porta --bind 127.0.0.1
