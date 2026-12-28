"""Gera tudo de jogo/arte. Uso: python gerar_tudo.py [texturas] [inimigos] [cenario] [personagem] [vaca] [fazenda] [maquinas] [mapa]"""
import os, subprocess, sys, time
AQUI = os.path.dirname(os.path.abspath(__file__)); PARTES = ('texturas', 'inimigos', 'cenario', 'personagem', 'vaca', 'fazenda', 'maquinas', 'mapa')
quais = sys.argv[1:] or PARTES
if set(quais) - set(PARTES): sys.exit(f'partes: {", ".join(PARTES)}')
for p in quais:         # um processo por parte: o Blender comeca limpo
    t = time.time(); print('==', p, flush=True); subprocess.run([sys.executable, os.path.join(AQUI, p + '.py')], check=True); print(f'   {time.time() - t:.0f}s', flush=True)
