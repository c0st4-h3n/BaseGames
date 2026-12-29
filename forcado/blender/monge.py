"""Monge de Cera: cabeça de vela derretida, hábito de juta, livro de receitas proibidas."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from npcs_comum import *
H = 'head'
@painter
def wax(c):
    a, b = rgb('#d8c79a'), rgb('#7a5a34'); c.col(b, a, sm(.28, .6, c.noise((7, 7, 4), 4, 2))); dr = c.streak(13, .9, 3, 4); c.H += .035 * dr; c.mul(.62 + .75 * dr); c.over(rgb('#ffd890'), sm(1.86, 2.08, c.z) * .75)   # cera translúcida perto do pavio
    x, z = c.x, c.z; fr = c.y < .0
    for s in (-1, 1):
        d = np.minimum(np.hypot((x - s * .078) / .8, (z - 1.80) / 1.15) - .047, poly_sd(x, z, [(s * .05, 1.80), (s * .106, 1.80), (s * .092, 1.64), (s * .078, 1.60), (s * .068, 1.66)])); c.dark(sm(.04, 0, d) * fr, .7); c.over(V(.02, .008, .004), sm(.006, -.004, d) * fr); c.mul(1 + .7 * fr * sm(.012, 0, np.abs(d - .013)))
        b = np.abs(z - 1.872 - .25 * (np.abs(x) - .08)) ; c.H += .03 * sm(.03, 0, b) * fr * (np.abs(np.abs(x) - .08) < .065)
    d = np.minimum(np.hypot(x / .95, (z - 1.655) / 1.5) - .036, np.maximum(np.abs(x - .012) - .012 - (z - 1.56) * .08, np.abs(z - 1.60) - .055)); c.dark(sm(.035, 0, d) * fr, .7); c.over(V(.02, .008, .004), sm(.006, -.004, d) * fr); c.mul(1 + .6 * fr * sm(.012, 0, np.abs(d - .012)))
@painter
def habit(c): PAINT['cloth'](c, col='#6a4c34', col2='#1c120c', folds=9, amp=.05, seed=12); c.mul(.75 + .5 * (np.sin(c.s * 330) * np.sin(c.t * 330) * .5 + .5)); m = sm(.62, .74, c.noise(6, 4, 14)); c.over(rgb('#d8c79a') * .8, m * sm(.8, 1, c.v) * .8)
@painter
def rope(c): c.col(rgb('#5a4a2c'), rgb('#c0a870'), (np.sin(c.s * 190 + c.t * 150) * .5 + .5)); c.mul(.6 + .7 * c.noise(30))
@painter
def page(c):
    c.col(rgb('#b8a478'), rgb('#e6d8ac'), c.noise(9)); ln = (c.v * 13) % 1; m = (ln > .35) * (ln < .62) * (c.noise((60, 60, 60), 2, 3) > .4) * (c.u > .1) * (c.u < .9) * (c.v > .08) * (c.v < .9); ph = (c.v > .5) * (c.u > .5); c.over(rgb('#2a1408'), m * (1 - ph) * .8)
    r = np.hypot((c.u - .72) * c.w, (c.v - .72) * c.h); c.over(rgb('#7a1a1a'), ph * sm(.012, .004, np.abs(r - .035)) * .9); c.over(rgb('#3a1208'), sm(.6, .78, c.noise(12, 4, 6)) * .7); c.dark(sm(.12, 0, np.minimum(c.u, 1 - c.u)), .4)
WR, WL = V(-.20, -.40, 1.075), V(.20, -.40, 1.075); ELB = V(.40, -.02, 1.09); DR, NR, DL, NL = V(.35, -1, .05), V(.1, .1, 1), V(-.35, -1, .05), V(-.1, .1, 1)
MR, BR = mao('R', WR, DR, NR, 'waxhand', 1.3, (6, 12), long=1.25); ML, BL = mao('L', WL, DL, NL, 'waxhand', 1.3, (6, 12), long=1.25); LC = V(0, -.55, 1.2); LT = np.array(eul(34, 0, 0)); LUP = LT @ V(0, 1, 0)          # centro do livro e direção da lombada
# ------------------------------------------------------------------ rosto: a vela tem malha fina só na frente. Olhos e boca são buracos de verdade; as caretas (Part.m, web/rosto.js) esticam a cera em volta deles.
BZ, OX, OZ = 1.655, .078, 1.80
def rosto_vela(melt):
    AV = [0, 6, 12, 18, 24, 30, 36, 43, 52, 66, 88, 115, 147, 180]; AV = [-a for a in AV[:0:-1]] + AV; ZV = [1.50, 1.555, 1.585, 1.610, 1.633, 1.655, 1.677, 1.702, 1.730, 1.757, 1.783, 1.808, 1.836, 1.862, 1.886, 1.915, 1.96, 2.02, 2.08]
    pz = (1.5, 1.6, 1.72, 1.84, 1.96, 2.08); rx = lambda z: np.interp(z, pz, (.135, .15, .16, .158, .15, .142)); ry = lambda z: np.interp(z, pz, (.13, .145, .155, .15, .145, .138)); oy = lambda z: np.interp(z, pz, (0, 0, -.005, 0, 0, 0)); frente = lambda x, z: oy(z) - ry(z) * np.sqrt(np.maximum(0, 1 - (x / rx(z)) ** 2))
    re_ = lambda x, z: np.hypot((np.abs(x) - OX) / .8, (z - OZ) / 1.15) / .047; rb = lambda x, z: np.hypot(x / .95, (z - BZ) / 1.5) / .036
    cava = lambda x, z: .042 * sm(1.2, .55, re_(x, z)) + .045 * sm(1.2, .5, rb(x, z)) - .013 * sm(.03, .0, np.abs(z - 1.872 - .25 * (np.abs(x) - .08))) * sm(.075, .05, np.abs(np.abs(x) - .08))
    R = [[melt(V(rx(z) * math.sin(rad(a)), oy(z) - ry(z) * math.cos(rad(a)) + (float(cava(rx(z) * math.sin(rad(a)), z)) if abs(a) < 80 else 0), z)) for a in AV] for z in ZV]; topo = [((2.095, .11, .105)), (2.03, .05, .05), (2.02, 0, 0)]
    R += [[melt(V(x * math.sin(rad(a)), -y * math.cos(rad(a)), z)) for a in AV] for z, x, y in topo]; g = grid('vela', R, bone=H, paint='wax', res=1.6, angle=70); X, Y, Z = g.v.T; fr = (Y < -.02) * (Z < 1.99)
    def leva(x1, z1, dy=0.):
        """o vértice escorrega pela superfície da vela até (x1, z1); dy > 0 afunda"""
        x1, z1 = np.where(fr, x1, X), np.where(fr, z1, Z); return np.stack([x1 - X, (frente(x1, z1) - frente(X, Z) + dy) * fr, z1 - Z], 1)
    r, e = rb(X, Z), re_(X, Z); w = sm(2.9, 1., r); wb = sm(3.6, 1.2, r); boca = lambda sx, sz, dz=0., dy=0.: leva(X * (1 + (sx - 1) * w), Z + ((Z - BZ) * (sz - 1) + dz) * w, dy * w); g.m = m = {}
    m['abre'] = boca(1.08, 1.5, -.008, .012); m['fecha'] = boca(1.12, .12, .004, -.022); m['largo'] = boca(1.6, .58); m['bico'] = boca(.60, .70, 0, -.024); m['bochecha'] = leva(X, Z, -.016 * sm(3.4, 1.8, r) * sm(.6, 1.4, r))
    m['cai'] = leva(X * (1 - .10 * wb), Z - wb * (.022 + .030 * sm(BZ + .03, BZ - .05, Z)), -.006 * wb)
    for s, lado in ((-1, '.R'), (1, '.L')):
        l = sm(-.012, .02, X * s); canto = w * l * np.clip(np.abs(X) / .034, 0, 1.3); m['sorri' + lado] = leva(X + s * .012 * canto, Z + .034 * canto); m['triste' + lado] = leva(X + s * .004 * canto, Z - .030 * canto); wo = sm(1.75, 1.02, e) * (X * s > .02)
        m['pisca' + lado] = leva(X, Z + (1.782 + (Z - OZ) * .10 - Z) * wo, -(cava(X, Z) * .95 + .004) * wo); gs = lambda x0, q=.034: np.exp(-((X * s - x0) / q) ** 2 - ((Z - 1.875) / .034) ** 2)
        m['sob_d' + lado] = leva(X, Z + .034 * gs(.042)); m['sob_f' + lado] = leva(X, Z + .032 * gs(.112)); m.setdefault('franze', np.zeros_like(g.v)); m['franze'] = m['franze'] + leva(X - s * .012 * gs(.045), Z - .020 * gs(.045), -.010 * gs(.045))
    P = [g]
    for s in (-1, 1): P.append(plate('brasa' + 'RL'[s > 0], [(s * OX + .018 * math.sin(k * 1.257), OZ + .022 * math.cos(k * 1.257)) for k in range(5)], 0, at=(0, -.119, 0), bone='brasa.' + 'RL'[s > 0], paint='glowp', a='#ff7a18', b='#ffe9a0', glow=1.))
    P.append(loft('gota', [((0, -.158, 1.578), 0, 0), ((0, -.159, 1.586), .011, .010), ((0, -.157, 1.600), .009, .008), ((0, -.153, 1.622), 0, 0)], n=5, bone='gota', paint='skin', col='#dccb9c', col2='#8a6a40', angle=80)); return P
def parts():
    P = []
    def melt(p): a = math.atan2(p[0], -p[1]); t = max(0, (p[2] - 1.9) / .2); p[2] += t * (.03 * math.sin(a * 2 + .7) + .028 * math.sin(a * 3 + 2)); k = 1 + .045 * math.sin(a * 5 + p[2] * 3); p[0] *= k; p[1] *= k; return p
    P += rosto_vela(melt)
    for i, (a, z0, z1, r) in enumerate(((28, 2.06, 1.80, .03), (62, 2.05, 1.66, .034), (108, 2.07, 1.86, .03), (150, 2.06, 1.62, .036), (205, 2.07, 1.75, .032), (250, 2.05, 1.70, .034), (292, 2.06, 1.60, .036), (330, 2.07, 1.90, .026))):
        o = V(math.sin(rad(a)), -math.cos(rad(a)), 0) * .148; P.append(loft(f'pingo{i}', [(o + V(0, 0, z1 - .02), 0, 0), (o * 1.09 + V(0, 0, z1), r * .95, r * .8), (o * 1.06 + V(0, 0, z1 + .06), r * .85, r * .7), (o * .99 + V(0, 0, (z0 + z1) / 2 + .03), r * .6, r * .5), (o * .93 + V(0, 0, z0), r * .5, r * .5)], n=6, bone=H, paint='skin', col='#dccb9c', col2='#8a6a40', front=tuple(o), wr=.3, angle=70))
    P.append(loft('pavio', [((0, 0, 2.02), .012, .012), ((.008, 0, 2.15), .009, .009)], n=4, bone=H, paint='black'))
    for i in range(2): P.append(plate(f'chama{i}', [(0, 2.11), (.045, 2.15), (.062, 2.21), (.05, 2.28), (.022, 2.36), (.004, 2.47), (-.02, 2.37), (-.052, 2.28), (-.06, 2.21), (-.042, 2.15)], 0, R=eul(0, 0, i * 90), bone='chama', paint='flame', glow=1., two=True, res=1.1))
    P.append(loft('capuz', [((0, .03, 1.36), .27, .21), ((0, .02, 1.46), .265, .225), ((0, .03, 1.545), .225, .20), ((0, .03, 1.58), .19, .17), ((0, .03, 1.53), .155, .14)], n=12, bone='chest', paint='habit', res=1.05)); P.append(loft('capuz_t', [((0, .19, 1.50), .15, .06), ((0, .28, 1.38), .14, .08), ((0, .31, 1.22), .09, .05), ((0, .32, 1.08), 0, 0)], n=8, bone='chest', paint='habit'))
    P.append(weigh(loft('habito', [((0, .04, 0), .42, .38), ((0, .03, .25), .355, .32), ((0, .02, .6), .295, .255), ((0, .01, .95), .245, .20), ((0, 0, 1.18), .275, .215), ((0, .01, 1.35), .285, .2), ((0, .02, 1.46), .2, .16)], n=14, paint='habit'), lambda v: skirt(1., .1)(v) if v[2] < 1. else {'chest': min(1, (v[2] - .95) / .2), 'hips': 1 - min(1, (v[2] - .95) / .2)}))
    P.append(loft('corda', [((0, .01, .945), .262, .215), ((0, .01, .995), .262, .215)], n=14, bone='hips', paint='rope', res=1.1)); P.append(loft('corda_p', [((-.08, -.255, .36), .02, .02), ((-.08, -.262, .40), .03, .03), ((-.085, -.24, .66), .016, .016), ((-.08, -.215, .96), .018, .018)], n=5, bone='hips', paint='rope'))
    wR, wL = V(-.20, -.40, 1.075), V(.20, -.40, 1.075); eR, eL = V(-.40, -.02, 1.09), V(.40, -.02, 1.09)
    P += MR + ML
    for s, e, w, k in (('.R', eR, wR, -1), ('.L', eL, wL, 1)): S = V(k * .27, .01, 1.36); d = (w - e) / np.linalg.norm(w - e); P.append(loft('manga' + s, [(S + V(-k * .06, 0, .02), .1, .11), (S * .5 + e * .5, .105, .115), (e, .11, .115), (e * .4 + w * .6, .135, .15), (w - d * .02, .155, .175)], n=9, bone=['arm' + s, 'arm' + s, {'arm' + s: .5, 'fore' + s: .5}, 'fore' + s, 'fore' + s], paint='habit', two=True)); P.append(loft('pulso' + s, [(e, .04, .04), (w, .038, .036)], n=6, bone='fore' + s, paint='waxhand'))
    c = V(0, -.55, 1.2); T = eul(34, 0, 0)
    for s in (-1, 1): P.append(plate('capa_l' + 'RL'[s > 0], [(0, -.165), (s * .255, -.165), (s * .255, .165), (0, .165)], .022, at=tuple(c), R=T @ eul(-90, 0, 0) @ eul(0, s * 14, 0) @ eul(0, 0, 0), bone='livro', paint='leather', col='#6a2230')); P.append(plate('folhas' + 'RL'[s > 0], [(0, -.15), (s * .235, -.15), (s * .235, .15), (0, .15)], .036, at=tuple(c + V(0, -.012, .024)), R=T @ eul(-90, 0, 0) @ eul(0, s * 12, 0), bone='livro', paint='page', res=1.5))
    pg = LT @ np.array(eul(-90, 0, 0)) @ np.array(eul(0, -5, 0)); P.append(grid('folha', [[tuple(LC + LT @ V(0, 0, .046) + pg @ V(-x, -.004 - .016 * math.sin(math.pi * x / .235), z)) for x in (.0, .06, .12, .18, .235)] for z in (.148, -.148)], bone='folha', paint='page', two=True, res=1.3))
    return P
@painter
def waxhand(c): PAINT['skin'](c, col='#dccb9c', col2='#7a5c38', seed=6, wr=.6)
@painter
def flame(c): d = np.abs(c.u - .5) * 2; c.col(rgb('#ff5a10'), rgb('#ffe27a'), sm(.95, .2, d + c.v * .55)); c.over(V(1, 1, .92), sm(.62, .1, d + np.abs(c.v - .22) * 1.4)); c.over(rgb('#2a50ff'), sm(.16, .0, c.v) * .6)
bones = humanoid(hip=.96, chest=1.12, neck=1.48, head=1.5, sh=(.27, .01, 1.36), el=tuple(ELB), wr=tuple(WL), legx=.13, knee=.5, extra=BR + BL + [('brasa.R', 'head', (-OX, .04, OZ), (-OX, -.12, OZ)), ('brasa.L', 'head', (OX, .04, OZ), (OX, -.12, OZ)), ('gota', 'head', (0, -.153, 1.622), (0, -.158, 1.578)), ('chama', 'head', (0, 0, 2.1), (0, 0, 2.4)), ('chamap', 'chama', (0, 0, 2.42), (0, 0, 2.5)), ('livro', 'chest', (0, -.5, 1.15), (0, -.7, 1.2)), ('folha', 'livro', tuple(LC + LT @ V(0, 0, .046)), tuple(LC + LT @ V(0, .2, .046)))])
E = Esq(bones); M = Maos(E, R=(WR, DR, NR), L=(WL, DL, NL))
# ------------------------------------------------------------------ animação: lento, devoto e meio surdo. As mãos moram no livro; a chama tem vida própria.
PES = {'foot.R': [(0, (0, 0), -8)], 'foot.L': [(0, (0, 0), 8)]}; RR, RL = M.base('R'), M.base('L'); RR['f'] = RL['f'] = (4, 6, 0); LV_ = {'R': 'livro', 'L': 'livro'}
def fogo(dur, k=1., vento=None):
    """chama: harmônicos que fecham no laço, mais um vento opcional (graus para o lado, para a frente)"""
    a, b, c = round(2.3 * dur), round(3.7 * dur), round(6.1 * dur)
    def g(t): x, y = vento(t) if vento else (0, 0); return {'chama': (k * (5 * S(t * a / dur) + 4 * S(t * b / dur, .3) + 2.5 * S(t * c / dur)) + y, k * (6 * S(t * a / dur, .2) + 4 * S(t * b / dur, .7) + 3 * S(t * c / dur, .4)) + x, 0)}, (0, 0, 0)
    return g
A = Ator(E, M, PES, {'R': RR, 'L': RL}, LV_, resp=1.1, ritmo=4.6, atrasos={'livro': .06}); clipe = lambda dur, ks, R=None, L=None, vento=None, k=1., **kw: A.clipe(dur, ks, R, L, extra=fogo(dur, k, vento), **kw)
B0 = {'hips': (1, 0, 0), 'chest': (4, 0, 0), 'head': (16, 0, 9), 'livro': (0, 0, 0)}
# lê: a cabeça percorre a linha devagar e volta de um tranco; na terceira linha acha graça e balança
idle = clipe(4.8, [(0, {**B0, 'head': (15, 0, 10)}), (1.15, {**B0, 'head': (16, 1, -10)}), (1.42, {**B0, 'head': (17, 0, 10)}, None, 'suave'), (2.5, {**B0, 'head': (18, -1, -10), 'chest': (5, 0, -2)}, (.006, 0, -.004)), (2.78, {**B0, 'head': (19, 0, 9)}, None, 'suave'), (3.3, {**B0, 'head': (14, 8, 2), 'chest': (3, 1, 2)}, (-.008, 0, 0)), (3.7, {**B0, 'head': (18, -7, 3), 'chest': (4, -1, 1)}, (-.004, 0, -.002)), (4.1, {**B0, 'head': (14, 5, 6)}), (4.8, {**B0, 'head': (15, 0, 10)})],
    R=[(0, RR), (3.25, RR), (3.42, {**RR, 'f': (26, 20, 6)}), (3.62, {**RR, 'f': (2, 4, 0)}), (3.82, {**RR, 'f': (24, 18, 6)}), (4.1, RR), (4.8, RR)], olha=.35)
DEDO = lambda x=0., z=0., i=0.: K((-.30 + x, -.36, 1.50 + z), (.10 + i, -.42, .90), (.95, .15, 0), (14, 18, 4), (-.75, .35, -.6))
fala = clipe(4.0, [(0, {'hips': (0, 0, 0), 'chest': (1, 0, 5), 'head': (2, 5, -4), 'livro': (-4, 0, 0)}), (1.0, {'hips': (1, 0, 1), 'chest': (5, 0, 7), 'head': (9, -4, -6), 'livro': (-2, 0, 0)}, (0, -.015, -.006)), (2.0, {'hips': (0, 0, -1), 'chest': (-2, 0, 3), 'head': (-5, 8, 0), 'livro': (-5, 0, 0)}, (0, .012, 0)), (3.0, {'hips': (1, 0, 1), 'chest': (5, 0, 7), 'head': (8, 2, -8), 'livro': (-2, 0, 0)}, (0, -.015, -.006)), (4.0, {'hips': (0, 0, 0), 'chest': (1, 0, 5), 'head': (2, 5, -4), 'livro': (-4, 0, 0)})],
    R=[(0, DEDO()), (.85, DEDO(.02, .07)), (1.05, DEDO(.0, -.02), 'acel'), (1.9, DEDO(-.05, .06, -.2)), (2.85, DEDO(.02, .08)), (3.05, DEDO(.0, -.02), 'acel'), (4.0, DEDO())], em={'R': 'chest'}, k=1.5)
# sermão: a palma sobe devagar com a frase e desce no ponto final
PAL = lambda x=0., z=0., f=(4, 8, 0): K((-.36 + x, -.40, 1.28 + z), (-.35, -.75, .45), (.15, .25, 1), f, (-.7, .5, -.6))
fala2 = clipe(4.4, [(0, {'chest': (3, 0, 4), 'head': (8, -3, -4), 'livro': (-2, 0, 0)}), (1.7, {'hips': (-1, 0, 2), 'chest': (-6, 0, 8), 'head': (-12, 4, -8), 'livro': (-7, 0, 0)}, (0, .02, .006)), (2.3, {'hips': (-1, 0, 2), 'chest': (-7, 0, 8), 'head': (-13, 7, -8), 'livro': (-7, 0, 0)}, (0, .02, .006)), (2.85, {'hips': (2, 0, 1), 'chest': (9, 0, 4), 'head': (12, -2, -4), 'livro': (-1, 0, 0)}, (0, -.02, -.012), 'seco'), (3.4, {'hips': (1, 0, 0), 'chest': (6, 0, 3), 'head': (4, -6, -2), 'livro': (-2, 0, 0)}, (0, -.01, -.006)), (4.4, {'chest': (3, 0, 4), 'head': (8, -3, -4), 'livro': (-2, 0, 0)})],
    R=[(0, PAL()), (1.7, PAL(-.10, .30, (0, 2, 0))), (2.3, PAL(-.11, .32, (0, 2, 0))), (2.85, PAL(.03, -.02, (30, 34, 10)), 'seco'), (3.4, PAL(.02, .0, (22, 24, 8))), (4.4, PAL())], em={'R': 'chest'}, k=1.7)
# aponta a linha da receita e olha para você por cima do livro
LIN = lambda u, h=0.: K((-.115 + u, -.44, 1.445 + h), (.35, -.72, -.62), (.45, .1, -.9), (6, 12, 6), (-.8, .3, -.4))
fala3 = clipe(3.8, [(0, {'hips': (1, 0, 1), 'chest': (5, 0, 2), 'head': (17, 3, 3), 'livro': (-3, 0, 0)}), (.9, {'hips': (1, 0, 1), 'chest': (6, 0, 2), 'head': (18, 3, -5), 'livro': (-3, 0, 0)}), (1.3, {'hips': (2, 0, 1), 'chest': (8, 0, 2), 'head': (-10, 6, -4), 'livro': (-5, 0, 0)}, (0, -.02, -.01)), (2.3, {'hips': (2, 0, 1), 'chest': (8, 0, 1), 'head': (-9, -7, 2), 'livro': (-5, 0, 0)}, (0, -.02, -.01)), (2.8, {'hips': (1, 0, 1), 'chest': (5, 0, 2), 'head': (17, 0, 5), 'livro': (-3, 0, 0)}), (3.8, {'hips': (1, 0, 1), 'chest': (5, 0, 2), 'head': (17, 3, 3), 'livro': (-3, 0, 0)})],
    R=[(0, LIN(0)), (.9, LIN(.10)), (1.1, LIN(.10, .05)), (1.25, LIN(.10, .0), 'acel'), (1.45, LIN(.10, .05)), (1.6, LIN(.10, .0), 'acel'), (2.5, LIN(.10, .02)), (2.9, LIN(-.01, .03)), (3.8, LIN(0))], k=1.3, olha=[[0, .1], [.9, .1], [1.3, .9], [2.3, .9], [2.8, .1], [3.8, .1]])
# vira a página
PG = lambda x, y, z, f=(30, 34, 20): K((x, y, z), (.30, -.62, -.72), (.45, .3, -.8), f, (-.8, .3, -.4))
def _folha(t): a = 158 * float(sm(1.0, 1.9, t)) + 202 * float(sm(2.96, 3.0, t)); return {'folha': giro(LUP, a)}, (0, 0, 0)
_pag = clipe(3.2, [(0, {**B0, 'head': (15, 0, 10)}), (.6, {**B0, 'head': (20, 3, 6)}), (1.0, {**B0, 'head': (20, 3, 6), 'livro': (-3, 0, 0)}), (1.8, {**B0, 'head': (18, -3, -8), 'livro': (2, 0, 0)}), (2.3, {**B0, 'head': (22, 0, -10)}, (0, -.01, -.006)), (3.2, {**B0, 'head': (15, 0, 10)})],
    R=[(0, RR), (.35, PG(-.30, -.46, 1.36, (10, 12, 0))), (.75, PG(-.255, -.50, 1.335, (8, 10, 0))), (1.0, PG(-.24, -.50, 1.36)), (1.4, PG(-.10, -.47, 1.56)), (1.85, PG(.06, -.46, 1.44, (16, 18, 6))), (2.05, PG(.07, -.46, 1.42, (2, 4, 0))), (2.5, PG(-.22, -.50, 1.40, (4, 6, 0))), (3.0, RR), (3.2, RR)], laco=0, fps=24, olha=[[0, .3], [.4, 0], [2.6, 0], [3.2, .3]])
def _p2(t): p, r = _pag[2](t); p['folha'] = _folha(t)[0]['folha']; return p, r
pagina = (_pag[0], 0, _p2, {**_pag[3], 'ev': [[1.2, 'pagina']]})
# protege a chama: bate o vento, ela deita; ele se encolhe e faz concha com a mão até ela subir
def _vento(t): k = float(sm(.25, .5, t) * sm(2.5, 1.5, t)); return (-52 * k * (1 + .16 * S(t * 5)), 12 * k)
CON = lambda s=0.: K((-.355 + s, -.20, 1.93), (.22, -.12, .96), (.95, -.25, .1), (26, 30, 0), (-.9, .2, -.4))
protege = clipe(3.8, [(0, {**B0, 'head': (15, 0, 10)}), (.45, {'hips': (0, 0, 0), 'chest': (-2, 3, -4), 'head': (-4, 6, -4)}, (.01, .02, 0)), (.95, {'hips': (3, 2, 5), 'chest': (13, 6, 10), 'head': (20, -7, 12)}, (.02, -.01, -.03)), (2.1, {'hips': (3, 2, 5), 'chest': (14, 6, 10), 'head': (21, -8, 13)}, (.02, -.01, -.034)), (2.7, {'hips': (1, 0, 1), 'chest': (4, 1, 3), 'head': (-8, 3, -6)}, (0, .01, -.004)), (3.1, {'hips': (1, 0, 0), 'chest': (3, 0, 0), 'head': (-4, 4, 5)}), (3.8, {**B0, 'head': (15, 0, 10)})],
    R=[(0, RR), (.30, K((-.33, -.38, 1.30), (.1, -.6, .8), (.8, .3, .3), (4, 6, 0), (-.8, .4, -.5))), (.85, CON()), (1.2, CON(.01)), (2.2, CON(.006)), (2.6, CON(-.09)), (3.1, PAL(.08, -.10)), (3.7, RR), (3.8, RR)], em={'R': 'chest'}, laco=0, vento=_vento, ev=[[.22, 'vento']], olha=[[0, .3], [.3, 0], [2.3, 0], [2.7, .8], [3.8, .35]])
def vira_(t): u = t / .9; return {'hips': (1, 3 * S(u), 2 * S(u, .2)), 'chest': (4, -2 * S(u), 0), 'head': (8, 0, 0), 'livro': (0, 0, 0)}, (.018 * S(u), 0, .010 * abs(S(u)) - .008)
_v = lambda t: mais(vira_, fogo(.9, 1.6))(t); vira = (.9, 1, A.maos(_v), {})
anims = dict(idle=idle, fala=fala, fala2=fala2, fala3=fala3, pagina=pagina, protege=protege, vira=vira)
if __name__ == '__main__': build('monge', parts(), bones, 512, anims=anims)
