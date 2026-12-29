#!/bin/bash
. "$(dirname "$0")/ambiente.sh"; vaga robo 3 timeout 170 node "$(dirname "$0")/t_mundo.js" "$@"
