#!/bin/bash
# gera um ou mais monstros: gen.sh wolf spider ...  (sem argumentos: todos)
cd "$(dirname "$0")"; for n in ${@:-dummy wolf spider skeleton wisp treant morvak}; do python3 $n.py 2>&1 | grep -v -E "INFO|WARNING|^$|raco|eshopt"; done
