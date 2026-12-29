#!/bin/bash
. "$(dirname "$0")/ambiente.sh"; vaga tela 2 timeout 170 node "$(dirname "$0")/t_paredes.js" "$@"
