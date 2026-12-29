#!/bin/bash
. "$(dirname "$0")/../ferramentas/ambiente.sh"; vaga tela ${VAGAS:-3} timeout ${LIMITE:-1500} node "$(dirname "$0")/filma.js" "$@"
