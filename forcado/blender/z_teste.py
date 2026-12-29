"""Zona de exemplo, pequena. Serve de modelo para as zonas de verdade."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cena import *
define(livre=[((0, -14), (0, 10), 5.5), ((0, 4), (12, 6), 4)], caminho=[((0, -16), (0, 8), 1.6), ((0, 4), (12, 6), 1.3)], lim=(-24, 24, -26, 24), relevo=1.1)
terrain()
wall((-5, 8), (5, 9), 4.2, .7, .5, holes=[(5, 2.6, 3., 0)], seed=3); arch((0, 8.5, Hh(0, 8.5)), 5, 2.6, 3.6, .9)
for i in range(8): a = i * .8; tree(math.cos(a) * 9 * (1.1 + .1 * i), -4 + math.sin(a) * 12, 5.5 + i % 3, i, .32)
for i in range(120): x, y = R.uniform(-9, 14), R.uniform(-18, 12); (tuft(x, y, R.uniform(.4, 1.1)) if pathd(x, y) > .4 and dist(x, y) < 2 else None)
brazier(-2.6, 5.5); brazier(2.6, 5.5); candles(1.4, -6, None, 4)
with peca('barricada', 0, 8.5, 5):
    for i in range(6): box('madeira', (-1.1 + i * .44, 8.5, Hh(0, 8.5) - .1), (.2, .16, 2.1 + .3 * (i % 2)), 5, (R.uniform(-6, 6), R.uniform(-6, 6)))
    for z in (.7, 1.5): box('madeira', (0, 8.35, Hh(0, 8.5) + z), (2.7, .12, .2), 5)
marca('inicio', 0, -12, 180); marca('porta', 0, 8.5, 0); marca('inimigo1', 2, 2, 0)
exporta('z_teste', amostras=16)
