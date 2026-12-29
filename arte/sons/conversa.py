"""Imita em Python o `Som.falar` da Godot, lendo a tabela FALAS de som.gd: serve para medir e desenhar o tagarelar inteiro, nao so a silaba."""
import os, re
import numpy as np
from sintese import *
SOM_GD = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'jogo', 'servicos', 'som.gd'))


def tabela():
    t = open(SOM_GD, encoding='utf-8').read(); t = t[t.index('const FALAS'):]; t = t[:t.index('\n}')]
    return {q: {k: float(v) for k, v in re.findall(r'(\w+) = ([\d.-]+)', l)} for q, l in re.findall(r'\n\t(\w+) = \{(.*?)\}', t)}


def acelera(x, v):
    n = int(len(x) / v); return np.interp(np.arange(n) * v, np.arange(len(x)), x)


def tagarela(quem, silabas, letras=90, semente=0):
    """`silabas`: os quatro sons ja no volume do jogo. Devolve o som e os instantes de cada silaba."""
    f = tabela()[quem]; r = np.random.default_rng(semente); dur = letras / f['letras']; m = Mesa(dur + .3); t = 0; no = f['junto']; s = 0; quando = []
    while t < dur:
        ultima = dur - t <= f['passo'] * 1.5; no -= 1; s = (s + r.integers(1, 4)) % 4; v = f['fim'] if ultima else r.uniform(1 - f['solto'], 1 + f['solto']) + .012 * no
        m.por(t, acelera(silabas[s], v), 10 ** ((f['volume'] + r.uniform(-1.5, .5)) / 20)); quando.append(t); t += f['passo'] * r.uniform(.92, 1.08)
        if no <= 0: no = max(2, f['junto'] + r.integers(-1, 2)); t += f['respiro']
    return m.sai(), quando
