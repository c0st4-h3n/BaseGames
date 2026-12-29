#!/bin/bash
. "$(dirname "$0")/ambiente.sh"; vaga tela 2 timeout ${LIMITE:-100} node "$(dirname "$0")/jornada.js" "$@"
