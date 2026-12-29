#!/bin/bash
. "$(dirname "$0")/ambiente.sh"; vaga tela 2 timeout 280 node "$(dirname "$0")/anda.js" "$@"
