#!/bin/sh
# junta as partes do renderizador em film2.html
cd "$(dirname "$0")" && cat src/01_engine.html src/02_world.js src/03_overlay.js src/04_main.js > film2.html && echo ok
