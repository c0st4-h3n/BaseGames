"""Braços do jogador (primeira pessoa), lanterna pendurada e forcado inicial.
Convenção DESTE arquivo (diferente dos personagens): a câmera olha para +Y, x para a direita, z para cima. .R = x positivo.
Repouso: braços esticados para +Y, punho fechado em torno de um cabo vertical (z). No jogo o cabo das armas é o eixo Y e a origem é onde a mão direita segura."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *; from mats import *
OMB, COT, PUL = V(.20, 0, -.28), V(.20, .30, -.28), V(.20, .575, -.28)
def braco(s, manga=True):
    """s = 'R' ou 'L'. Devolve peças e ossos. Ossos: braco, ante, mao, dedos, pontas, polegar + .R/.L"""
    k = 1 if s == 'R' else -1; m = V(k, 1, 1); o, c, p = OMB * m, COT * m, PUL * m; n = lambda b: f'{b}.{s}'; mix = {n('braco'): .5, n('ante'): .5}; Y = V(0, 1, 0); P = []
    H, ob = mao_viva(s, p, (0, 1, 0), (-k, 0, 0), 'skin', 1.08, (80, 96), col='#b48a70', col2='#7a4a4a', res=1.5); P += H
    # antebraço de pele, com tendões perto do pulso
    P.append(loft(f'ante{s}', [(c - Y * .04, .05, .055), (c + Y * .06, .056, .058), (c + Y * .15, .047, .048), (p - Y * .04, .034, .038), (p + Y * .012, .035, .041)], n=9, bone=[mix, n('ante'), n('ante'), n('ante'), {n('ante'): .4, n('mao'): .6}], paint='skin', col='#b48a70', col2='#7a4a4a', front=(0, 0, 1), res=1.2))
    # ataduras: do meio do antebraço à palma, em voltas tortas
    vol = []; q = 7
    for i in range(q): y = p - Y * (.155 - .155 * i / (q - 1)); r = .050 - .012 * i / (q - 1); vol += [(y + V(0, .0, .002 * (i % 2)), r + .003, r + .006, Y * 1. + V(.12 * k, 0, .10 * (-1) ** i)), (y + Y * .021, r + .0045, r + .0075, Y + V(.12 * k, 0, .10 * (-1) ** i))]
    P.append(loft(f'atadura{s}', vol, n=9, bone=[n('ante')] * (len(vol) - 2) + [{n('ante'): .5, n('mao'): .5}] * 2, paint='atadura', front=(0, 0, 1), res=1.5, seed=3 * k))
    P.append(loft(f'atadura_mao{s}', [(p + Y * .028, .058, .040, Y + V(0, 0, .16)), (p + Y * .05, .063, .041, Y + V(0, 0, .16)), (p + Y * .078, .064, .039, Y + V(0, 0, .10))], n=8, bone=n('mao'), paint='atadura', front=(k, 0, 0), res=1.5, seed=5 * k))
    if manga:
        P.append(loft(f'manga{s}', [(o - Y * .08, .10, .10), (o + Y * .12, .085, .088), (c - Y * .02, .078, .084), (c + Y * .06, .082, .088), (c + Y * .115, .076, .086)], n=10, bone=[n('braco'), n('braco'), mix, n('ante'), n('ante')], paint='trapo', front=(0, 0, 1), two=True, shape=lambda u, v: 1 + .09 * math.sin(u * 19 + v * 7), deform=lambda q: q + V(0, (.022 * math.sin(q[0] * 90) + .02 * math.sin(q[2] * 70 + 1)) if q[1] > c[1] + .10 else 0, 0), res=1.1))
    bones = [(n('braco'), None, tuple(o), tuple(c)), (n('ante'), n('braco'), tuple(c), tuple(p))] + [(b, n('ante') if par is None else par, h, t) for b, par, h, t in ob]
    return P, bones
@painter
def atadura(c, seed=0):
    c.col(rgb('#8d8064'), rgb('#c2b48f'), c.noise(9, 4, seed)); f = (c.v * c.h / .024 + .15 * np.sin(c.u * 6.3)) % 1; c.H += .003 * np.sin(f * math.pi); c.dark(sm(.16, .0, np.minimum(f, 1 - f)), .75); c.mul(.72 + .5 * c.streak(60, 3, 2, seed)); s = c.noise(6, 3, seed + 9); c.over(rgb('#5a1c22') * .8, sm(.60, .74, s) * .75); c.over(rgb('#3a3626'), sm(.55, .3, c.noise(4, 3, seed + 2)) * .5)
@painter
def trapo(c, col='#5c4a3a'):
    cloth(c, col, '#3c3040', 6, .02, k=.9); r = c.noise((22, 22, 22), 3, 4); c.dark(sm(.60, .70, r) * sm(.55, .95, c.v), .9); w = c.p[:, 0] * 14 + c.p[:, 1] * 9; c.over(rgb('#6a5a3a'), sm(.06, .02, np.abs(c.u - .3)) * sm(.35, .4, c.v) * sm(.62, .58, c.v) * .0)
    c.mul(1 + .35 * sm(.4, .6, c.noise(40, 2, 8)) - .12)
def lanterna():
    """origem = argola de cima (onde a mão ou a tira do pulso segura)"""
    P = []; z = -.02
    P.append(loft('argola', [(V(math.sin(rad(a)) * .032, 0, -.03 + math.cos(rad(a)) * .034), .0055, .0055) for a in (-170, -120, -60, 0, 60, 120, 170)], n=4, paint='metal', tint='#6a716c', rust=.6, bone='r', front=(0, 1, 0)))
    P.append(loft('alca', [(V(math.sin(rad(a)) * .085, 0, -.155 + math.cos(rad(a)) * .10), .006, .006) for a in (-120, -80, -40, 0, 40, 80, 120)], n=4, paint='metal', tint='#6a716c', rust=.6, bone='r', front=(0, 1, 0)))
    d = -.06; P.append(lathe('teto', [(.125, -.235 + d), (.118, -.225 + d), (.07, -.165 + d), (.035, -.13 + d), (.028, -.105 + d), (0, -.10 + d)], n=6, paint='metal', tint='#6f7a74', rust=.6, bone='r', res=1.3, angle=40)); P.append(lathe('vidro', [(.072, -.425 + d), (.092, -.235 + d)], n=5, paint='glass', glow=1., bone='r', res=1.5, angle=30)); P.append(lathe('base', [(0, -.47 + d), (.10, -.47 + d), (.105, -.445 + d), (.078, -.42 + d), (0, -.415 + d)], n=6, paint='metal', tint='#6f7a74', rust=.6, bone='r', angle=40))
    for i in range(5): a = 2 * math.pi * (i / 5 - .5); P.append(loft(f'haste{i}', [(V(math.sin(a) * .076, -math.cos(a) * .076, -.43 + d), .007, .007), (V(math.sin(a) * .097, -math.cos(a) * .097, -.23 + d), .007, .007)], n=4, paint='metal', tint='#5a625e', rust=.6, bone='r'))
    return P
@painter
def glass(c): d = np.abs(c.u * 5 % 1 - .5) * 2; c.col(rgb('#0a8a72'), rgb('#c4fff0'), sm(.75, .1, np.abs(c.v - .42) * 1.7) * (.5 + .5 * c.noise(16, 3, 2)) * 1.1); c.dark(sm(.72, .95, d), .85); x = np.minimum(np.abs((c.u * 5 % 1) - c.v), np.abs((c.u * 5 % 1) - 1 + c.v)); c.dark(sm(.075, .04, x), .8)
def forcado():
    """forcado de estábulo: dois dentes, cabo de freixo torto, amarração de couro. Cabo em z, dentes espalhados em x, curva para +y (costas voltadas ao jogador)."""
    P = [loft('cabo', [((0, 0, -.62), 0, 0), ((.004, 0, -.61), .019, .019), ((.010, 0, -.35), .0205, .0205), ((.002, 0, -.05), .019, .019), ((-.006, .002, .25), .0195, .0195), ((0, 0, .50), .021, .021), ((0, 0, .56), .023, .023), ((0, 0, .565), 0, 0)], n=8, bone='r', paint='wood', col='#7a5232', res=1.3)]
    P.append(loft('couro', [((0, 0, -.09), .0225, .0225), ((0, 0, -.07), .025, .025), ((0, 0, .06), .0245, .0245), ((0, 0, .08), .0225, .0225)], n=8, bone='r', paint='leather', col='#3c281e', folds=6, res=1.5)); P.append(loft('luva', [((0, 0, .47), .0245, .0245), ((0, 0, .48), .029, .029), ((0, 0, .585), .026, .026), ((0, 0, .60), .020, .018)], n=8, bone='r', paint='metal', tint='#6f7672', rust=.7, res=1.4))
    for i in range(3): P.append(loft(f'corda{i}', [((0, 0, .455 + i * .012), .0265, .0265, (.1, 0, 1)), ((0, 0, .465 + i * .012), .0265, .0265, (.1, 0, 1))], n=8, bone='r', paint='wood', col='#a08a5a', res=1.5))
    for s in (-1, 1): P.append(loft('dente' + 'RL'[s > 0], [((-.006 * s, 0, .575), .016, .015), ((.045 * s, .004, .612), .0165, .0145), ((.078 * s, .002, .665), .0155, .0135), ((.080 * s, -.008, .78), .0138, .0122), ((.070 * s, -.004, .92), .0115, .0105), ((.062 * s, .018, 1.02), .007, .007), ((.060 * s, .030, 1.06), 0, 0)], n=6, bone='r', paint='metal', tint='#98a29c', rust=.5, seed=4 + s, front=(0, -1, 0), res=1.6, angle=70))
    return P
if __name__ == '__main__':
    PR, bR = braco('R'); PL, bL = braco('L'); build('bracos', PR + PL, [('raiz', None, (0, 0, -.28), (0, .1, -.28))] + [(b, p or 'raiz', h, t) for b, p, h, t in bR + bL], 512, ground=False, ao_dist=.12, anims={'idle': (1., 1, lambda t: ({}, (0, 0, 0)))})
    build('lanterna', lanterna(), None, 256, ground=False, ao_dist=.2); build('g_estabulo', forcado(), None, 256, ground=False, ao_dist=.15)
