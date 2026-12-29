"""Gera tudo de jogo/arte e os icones do app. Uso: python gerar_tudo.py [texturas] [inimigos] [cenario] [personagem] [roupas] [vaca] [fazenda] [maquinas] [criacao] [trabalho] [casas] [mapa] [icone]"""
import os, subprocess, sys, time
AQUI = os.path.dirname(os.path.abspath(__file__)); PARTES = ('texturas', 'inimigos', 'cenario', 'personagem', 'roupas', 'moradores', 'vaca', 'fazenda', 'maquinas', 'plantas', 'itens', 'criacao', 'trabalho', 'defesas', 'ressecados', 'casas', 'enfeites', 'moveis', 'estacoes', 'mapa', 'icone')
quais = sys.argv[1:] or PARTES
if set(quais) - set(PARTES): sys.exit(f'partes: {", ".join(PARTES)}')
for p in quais:         # um processo por parte: o Blender comeca limpo
    t = time.time(); print('==', p, flush=True); subprocess.run([sys.executable, os.path.join(AQUI, p + '.py')], check=True); print(f'   {time.time() - t:.0f}s', flush=True)
