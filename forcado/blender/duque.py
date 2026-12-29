"""Duque Alarico: alto, magro, sorriso calmo. Quem olhar bem acha o cão: mechas como orelhas caídas, caninos, ponta do nariz escura, uma coleira no punho e marcas de garra sob o brasão raspado."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from npcs_comum import *
PELE = dict(pele='#c2a48a', pele2='#7c5a48')
def nariz_cao(c, X, Y, Z): c.over(rgb('#3a2626'), sm(.075, .02, np.hypot(X, (Z - .335) * 1.1)) * (Y < -.42) * .62); c.dark(sm(.10, .0, np.abs(X)) * sm(.05, .02, np.abs(Z - .272)) * (Y < -.38), .15)
CB = Cabeca((0, -.045, 1.80), .30, larg=.86, boca=.145, sorriso=.026, cor_olho=dict(iris='#d89a32', fundo='#cbbfa4', ri=.60, rp=.24), brilho=.55, palp=dict(tilt=-9., cut=.42), olho=dict(r=.064, ex=.158, sai=.42, fora=.06),
    linhas=dict(queixo0=dict(f=.37, w=.21), queixo=dict(f=.45, w=.235), sulco=dict(w=.27), labio_i=dict(w=.29), narina=dict(nariz=.10, f=.41), ponta=dict(nariz=.185, zf=.335), maca=dict(nariz=.125, w=.375), palp_i=dict(nariz=.085), olho=dict(nariz=.06), palp_s=dict(nariz=.045), sobr=dict(nariz=.03), testa=dict(f=.40), alto=dict(f=.33)),
    tinta=dict(**PELE, labio='#62302a', cabelo='#4c433c', sobr=(.612, .017, -.10, .012), rugas=.42, olheira=.55, naso=.75, extra=nariz_cao, seed=3), dente=dict(can=.035, z1=.184, f=.400, col='#e0d4ac', n=9))

@painter
def brasao(c):
    u, v = (c.u - .5) * 2, c.v; q = (u * (v - .52) > 0); c.col(rgb('#2c3a58') * .7, rgb('#4a5f86'), c.noise(9)); c.over(rgb('#b9a988') * (.5 + .7 * c.noise(12)[:, None]), q * 1.); c.mul(c.detail('Fabric030', 2., .5)); c.mul(c.detail('Metal064', 1.2, .5))
    n = c.noise((9, 9, 9), 4, 4); r = np.hypot(u * .92, (v - .56) * 1.5) + (n - .5) * .55; m = sm(.62, .50, r); w = c.streak(60, 3, 3, 2); c.over(np.stack([.42 + .30 * w, .30 + .2 * w, .19 + .12 * w], -1), m); c.H -= .016 * m; c.dark(sm(.06, .0, np.abs(r - .56)), .7)          # brasão raspado até a madeira
    X, Z = c.s - c.w / 2, c.t - c.h * .55
    for i in range(22): a = 1.1 + .5 * math.sin(i * 2.7); o = -.2 + .4 * ((i * .618) % 1); p = -.16 + .34 * ((i * .381) % 1); d = seg(X, Z, (o - .06 * math.cos(a), p - .06 * math.sin(a)), (o + .06 * math.cos(a), p + .06 * math.sin(a))); c.mul(1 + .45 * sm(.005, 0, d) * m)
    for i, k in enumerate((-.105, -.035, .035, .105)):                                                                                       # quatro garras, por baixo da raspagem
        a, b = (k * 1.0 + .075, .19 - abs(k) * .4), (k * 1.15 - .075, -.20 + abs(k) * .5); d = seg(X, Z, a, b) / (.6 + .6 * sm(-.22, .1, Z)); c.dark(sm(.013, .003, d), .92); c.H -= .02 * sm(.012, 0, d); c.mul(1 + .8 * sm(.022, .014, d) * (d > .012))
    e = np.minimum(np.minimum(c.u, 1 - c.u) * c.w, np.minimum(v * c.h * 2, (1 - v) * c.h)); f = sm(.036, .028, e); g = PAINT['metal']; b0, h0 = c.C.copy(), c.H.copy(); g(c, tint='#8b8674', rust=.55, seed=9, dents=1.5); c.C = mix(b0, c.C, f); c.H = h0 * (1 - f) + (.02 + c.H) * f; c.dark(sm(.008, 0, np.abs(e - .036)), .8); blotch(c, 12, .5, 3)
@painter
def gibao(c):
    PAINT['cloth'](c, col='#4a2530', col2='#170a10', folds=5, amp=.016, seed=5, fray=False, k=.4); d = np.abs(np.sin(c.s * 46) * .5 + np.sin(c.t * 46 + np.floor(c.s * 14.6) * 0) * .5); c.mul(.82 + .34 * d); fr = c.y < 0
    c.dark(sm(.012, .0, np.abs(c.x)) * fr, .8); b = np.hypot(c.x - .018, ((c.z * 15) % 1 - .5) / 15) * fr + 9 * (~fr); c.over(rgb('#b08d45') * (.7 + .6 * c.noise(40)[:, None]), sm(.0135, .010, b)); c.H += .02 * sm(.014, .0, b); c.dark(sm(.022, .013, b) * (b > .012), .6)
    for x in (.075, .11): c.over(rgb('#94773c'), sm(.006, .003, np.abs(np.abs(c.x) - x - .02 * (c.z - 1.3))) * fr * .75)
@painter
def luva(c, seed=0): PAINT['leather'](c, col='#4a2a1f', seed=seed + 2); c.mul(.7 + .5 * c.streak(20, 14, 2, seed)); c.dark(sm(.62, .78, c.noise(15, 3, seed + 5)), .4)
@painter
def coleira(c):
    PAINT['leather'](c, col='#7a2420', seed=9); c.dark(sm(.16, .08, np.minimum(c.v, 1 - c.v)), .6)
    x = ((c.u * 8) % 1 - .5) * c.w / 8; d = np.hypot(x, (c.v - .5) * c.h); c.over(rgb('#c0a052') * (.6 + .7 * c.noise(50)[:, None]), sm(.013, .010, d)); c.H += .014 * sm(.013, 0, d)

def parts():
    P = list(CB.pecas); cb = CB; HH = '#51473f'
    # cabelo penteado para trás; a linha faz bico de viúva
    lin = lambda a: float(np.interp(abs(a), [0, 14, 32, 52, 75, 100, 135, 180], [.765, .80, .835, .72, .56, .30, .12, .08]))
    P.append(cb.casca('cabelo', lin, fora=.055, borda=.008, n=16, m=5, col=HH, onda=.006, res=1.15, angle=60))
    P.append(loft('rabo', [(cb.sup(180, .30, .02), .055, .03), (cb.sup(180, .22, .10), .05, .035), (tuple(V(0, .165, 1.80)), .04, .03), (tuple(V(0, .19, 1.70)), .045, .03), (tuple(V(.01, .19, 1.58)), 0, 0)], n=7, bone=['head', 'head', {'head': .5, 'chest': .5}, 'chest', 'chest'], paint='cabelo', col=HH, seed=4)); P.append(loft('laco', [((0, .155, 1.835), .05, .04), ((0, .162, 1.81), .05, .042)], n=7, bone='head', paint='cloth', col='#6a2430', folds=2, fray=False))
    for s, k in (('.R', -1), ('.L', 1)):                                     # mechas em forma de orelha de cão, caídas
        a, b = cb.sup(k * 58, .84, .0), cb.sup(k * 80, .80, .075); c_, d = cb.sup(k * 90, .60, .10), cb.sup(k * 86, .38, .105); e, f = cb.sup(k * 80, .18, .09), cb.sup(k * 74, .06, .06); n = (k, -.35, 0)
        P.append(loft('mecha' + s, [(tuple(f), 0, 0), (tuple(e), .031, .012), (tuple(d), .046, .016), (tuple(c_), .040, .018), (tuple(b), .032, .018), (tuple(a), .022, .010)], n=7, bone='orelha' + s, paint='cabelo', col='#443a33', seed=8 + k, front=n, res=1.3, angle=70))
    # pescoço e gola alta
    P.append(loft('pescoco', [((0, .012, 1.68), .062, .062), ((0, .005, 1.76), .054, .056), ((0, -.012, 1.86), .052, .058)], n=9, bone=['chest', {'chest': .5, 'head': .5}, 'head'], paint='pele', col=PELE['pele'], col2=PELE['pele2'], lv=.8))
    P.append(loft('gola', [((0, .005, 1.655), .085, .08), ((0, .0, 1.74), .078, .078), ((0, -.004, 1.785), .092, .094), ((0, -.002, 1.775), .078, .08)], n=12, bone='chest', paint='gibao'))
    P.append(loft('gibao', [((0, .01, 1.0), .165, .125), ((0, .01, 1.12), .135, .10), ((0, .006, 1.25), .145, .108), ((0, -.004, 1.42), .185, .13), ((0, .0, 1.56), .195, .122), ((0, .006, 1.65), .13, .10), ((0, .006, 1.70), .078, .075)], n=14, bone=['hips', {'hips': .7, 'chest': .3}, {'hips': .3, 'chest': .7}, 'chest', 'chest', 'chest', 'chest'], paint='gibao', res=1.15, lv=.62))
    P.append(loft('cinto', [((0, .01, 1.085), .150, .113), ((0, .01, 1.125), .146, .109)], n=14, bone='hips', paint='leather', col='#2a1a14')); P.append(plate('fivela', [(-.026, -.03), (.026, -.03), (.03, .03), (-.03, .03)], .014, at=(0, -.108, 1.105), bone='hips', paint='metal', tint='#b08d45', rust=.3))
    P.append(weigh(loft('saia', [((0, .005, .16), .285, .26), ((0, .0, .45), .25, .235), ((0, .0, .8), .20, .185), ((0, .01, 1.03), .158, .12)], n=18, paint='cloth', col='#45222c', col2='#1c0c11', folds=9, amp=.05, two=True, seed=6, k=.4, lv=.55, shape=lambda u, v: 1 + (.06 if round(u * 18) % 2 else -.03) * max(0, 1 - v * 1.2)), skirt(1.05, .30, .92)))
    for s, k in (('.R', -1), ('.L', 1)):
        x = k * .115; P.append(loft('perna' + s, [((x, .02, .08), .048, .052), ((x, .02, .25), .05, .052), ((x, .02, .42), .045, .045)], n=7, bone='shin' + s, paint='leather', col='#241813')); P.append(loft('bota' + s, [((x * 1.15, -.27, .03), 0, 0), ((x * 1.15, -.24, .035), .022, .02, (0, 1, 0)), ((x * 1.12, -.12, .045), .046, .042, (0, 1, 0)), ((x, .0, .06), .05, .06, (0, 1, 0)), ((x, .085, .05), .036, .045, (0, 1, 0)), ((x, .10, .045), 0, 0)], n=8, bone='foot' + s, paint='leather', col='#2a1a14', front=(0, 0, 1)))
    # manto de lã cinza, aberto na frente, com gola de pelo
    jag = lambda u, v: 1 + .035 * math.sin(u * 44) + .03 * math.sin(u * 23 + v * 9)
    def pm(v):
        z = v[2]; l = '.L' if v[0] > 0 else '.R'; q = float(sm(1.30, 1.50, z)) * float(sm(.13, .21, abs(v[0]))) * .55; d = float(sm(1.30, .85, z)); w = {'chest': (1 - q) * (1 - d), 'arm' + l: q * (1 - d), 'manto': d}; return {a: b for a, b in w.items() if b > .001}
    P.append(weigh(loft('manto', [((0, .07, .10), .40, .33), ((0, .065, .4), .345, .285), ((0, .05, .8), .285, .235), ((0, .035, 1.15), .268, .205), ((0, .022, 1.42), .272, .188), ((0, .015, 1.565), .235, .158), ((0, .01, 1.655), .150, .115), ((0, .008, 1.70), .10, .095)], n=22, arc=(.625, 1.375), paint='cloth', col='#6c6a6e', col2='#26252b', folds=11, amp=.07, seed=12, two=True, res=1., k=.42, shape=lambda u, v: 1 + (.055 if round((u - .625) / .75 * 22) % 2 else -.03) * min(1, max(0, (.86 - v) * 1.8))), pm))
    P.append(loft('pelo', [((0, .012, 1.60), .185, .135), ((0, .01, 1.625), .215, .16), ((0, .012, 1.68), .175, .145), ((0, .012, 1.735), .118, .112), ((0, .010, 1.725), .09, .09)], n=20, bone='chest', paint='pelo', col='#6e645a', shape=jag, res=1.15, angle=80))
    P.append(lathe('broche', [(.034, 0), (.036, .01), (.024, .018), (0, .02)], at=(-.075, -.150, 1.605), R=zto((-.25, -1, .15)), n=8, bone='chest', paint='metal', tint='#b99548', rust=.35))
    # braços: manga justa, luva comprida com punho aberto
    for s, k, w, d, n in (('.R', -1, WR, DR, NR), ('.L', 1, WL, DL, NL)):
        SH, EL = V(k * .20, .0, 1.60), V(k * .305, .07, 1.31); W = V(*w); l = s[1]; P.append(loft('braco' + s, [(SH, .062, .064), (SH * .5 + EL * .5, .052, .054), (EL, .046, .046)], n=8, bone='arm' + s, paint='cloth', col='#4a2530', folds=3, amp=.02, fray=False))
        P.append(loft('luva' + s, [(EL * .93 + W * .07, .074, .074), (EL * .74 + W * .26, .056, .056), (EL * .4 + W * .6, .046, .044), (EL * .08 + W * .92, .036, .034), (W, .036, .034)], n=9, bone='fore' + s, paint='luva', seed=k + 3, res=1.2))
        P.extend(MAO[l][0])
    e, w = V(-.305, .07, 1.31), V(*WR); u = (w - e) / np.linalg.norm(w - e); c0 = w - u * .045
    P.append(loft('coleira', [(c0 - u * .019, .050, .048), (c0 + u * .019, .049, .047)], n=12, bone='fore.R', paint='coleira', res=1.9)); t0 = c0 + V(-.012, -.052, -.012)
    P.append(lathe('argola', [(.013, 0), (.017, .004), (.013, .008)], at=tuple(t0), R=zto((1, 0, 0)), n=7, bone='placa', paint='metal', tint='#c0a052', rust=.2)); P.append(plate('placa', [(.018 * math.sin(i * math.pi / 4), .021 * math.cos(i * math.pi / 4)) for i in range(8)], .005, at=tuple(t0 + V(0, -.004, -.034)), bone='placa', paint='metal', tint='#c8a656', rust=.25, res=1.6)); BPLACA[:] = [tuple(t0), tuple(t0 + V(0, 0, -.05))]
    # escudo plantado no chão, encostado no quadril esquerdo
    m, nn = 10, 8; rows = []; half = lambda t: .30 * (min(1., (t / .62)) ** .62 if t < .62 else 1.) * (1. if t < .93 else 1 - .02)
    for i in range(m + 1):
        t = i / m; w_ = half(t) if i else .004; rows.append([(w_ * (j / nn * 2 - 1), .10 * (w_ * (j / nn * 2 - 1)) ** 2 / .09, t * 1.04 + (.035 * (1 - (j / nn * 2 - 1) ** 2) if i == m else 0)) for j in range(nn + 1)])
    g = grid('escudo', rows, bone='escudo', paint='brasao', size=(.60, 1.04), two=True, res=1.25, angle=60); g.v = g.v @ ESC_R.T + ESC_O; P.append(g)
    return P
ESC_O = V(.43, -.10, .01); ESC_R = eul(0, 0, 16) @ eul(-3, -7, 0)
WR, DR, NR = V(-.285, -.085, 1.045), V(.06, -.42, -.9), V(1, .1, 0); WL, DL, NL = V(.285, -.085, 1.045), V(-.06, -.42, -.9), V(-1, .1, 0)
MAO = {l: mao(l, w, d, n, 'luva', 1.22, curl=(16, 20), long=1.32) for l, w, d, n in (('R', WR, DR, NR), ('L', WL, DL, NL))}; BPLACA = []
_p = parts()
bones = humanoid(hip=1.06, chest=1.24, neck=1.72, head=1.80, sh=(.20, 0, 1.60), el=(.305, .07, 1.31), wr=tuple(WL), legx=.115, knee=.57, extra=CB.ossos + MAO['R'][1] + MAO['L'][1] + [('orelha.R', 'head', tuple(CB.sup(-62, .80, .015)), tuple(CB.sup(-84, .30, .15))), ('orelha.L', 'head', tuple(CB.sup(62, .80, .015)), tuple(CB.sup(84, .30, .15))), ('manto', 'chest', (0, .12, 1.25), (0, .2, .4)), ('placa', 'fore.R', *BPLACA), ('escudo', None, tuple(ESC_O), (.33, -.1, 1.1))])
E = Esq(bones); M = Maos(E, R=(WR, DR, NR), L=(WL, DL, NL)); TOPO = tuple(ESC_O + ESC_R @ V(-.06, .012, 1.075))

# ------------------------------------------------------------------ animação
PES = {'foot.R': [(0, (-.035, .05), -14)], 'foot.L': [(0, (.015, -.10), 9)]}
APOIO = K(tuple(V(*TOPO) + V(.012, .085, .05)), (-.12, -.96, -.22), (0, .12, -1), (34, 26, 10), (.75, .6, -.25))                     # mão esquerda pousada na borda do escudo
CINTO = K((-.115, -.235, 1.20), (.80, -.42, -.22), (.05, .8, -.55), (20, 24, 6), (-.75, .55, -.35))                                  # direita à frente da cintura, coleira à mostra
def dedilha(ap, t0s):
    """tamborila os dedos na borda"""
    def h(t): d = sum(math.exp(-((t - q) / .055) ** 2) for q in t0s); return {**ap, 'f': (ap['f'][0] - 24 * d, ap['f'][1] - 14 * d, ap['f'][2])}
    return h
A = Ator(E, M, PES, {'R': CINTO, 'L': APOIO}, {'R': 'chest', 'L': 'escudo'}); clipe = A.clipe
B0 = {'hips': (0, 1.5, -5), 'chest': (1, -1, 4), 'head': (3, 0, 2)}                                                                  # contraposto: peso na perna direita
idle = clipe(4.8, [(0, B0, (-.030, 0, -.012)), (1.5, {'hips': (0, 2, -6), 'chest': (0, -1.5, 5), 'head': (2, -2, 3)}, (-.036, 0, -.014)), (2.7, {'hips': (0, 1, -4), 'chest': (2, 0, 2), 'head': (4, 11, -4)}, (-.026, 0, -.012)), (3.6, {'hips': (0, 1, -4), 'chest': (2, 0, 3), 'head': (4, 12, -3)}, (-.024, 0, -.012)), (4.8, B0, (-.030, 0, -.012))],
    R=[(0, CINTO), (1.6, {**CINTO, 'p': (-.118, -.238, 1.206), 'f': (15, 18, 4)}), (3.2, {**CINTO, 'p': (-.112, -.232, 1.196), 'f': (26, 30, 8)}), (4.8, CINTO)], L=dedilha(APOIO, (2.55, 2.78, 3.01, 3.9)))
# fala 1: explica, palma aberta que oferece
A1, A2, A3 = K((-.33, -.36, 1.27), (-.30, -.92, .22), (.12, -.05, 1), (6, 8, -10), (-.6, .6, -.6)), K((-.36, -.40, 1.22), (-.36, -.92, .02), (.10, .05, 1), (2, 4, -14), (-.6, .6, -.6)), K((-.19, -.33, 1.30), (.30, -.72, .55), (.45, .75, .35), (24, 30, 6), (-.7, .5, -.5))
fala = clipe(3.6, [(0, {**B0, 'head': (3, 3, 2)}, (-.028, 0, -.012)), (.7, {'hips': (0, 1, -8), 'chest': (4, -1, -5), 'head': (5, -4, 6)}, (-.018, -.02, -.016)), (1.5, {'hips': (0, 1, -5), 'chest': (1, 0, 4), 'head': (0, 5, 0)}, (-.030, .005, -.012)), (2.4, {'hips': (0, 1, -7), 'chest': (5, -1, -4), 'head': (7, 6, 4)}, (-.016, -.025, -.018)), (3.6, {**B0, 'head': (3, 3, 2)}, (-.028, 0, -.012))],
    R=[(0, A3), (.55, A1), (.85, A2), (1.05, {**A1, 'p': (-.345, -.375, 1.245)}), (1.75, A3), (2.35, {**A1, 'p': (-.28, -.43, 1.31), 'd': (-.12, -.97, .2)}), (2.62, {**A2, 'p': (-.29, -.46, 1.25), 'd': (-.14, -.98, .0)}), (2.95, {**A1, 'p': (-.27, -.42, 1.28)}), (3.6, A3)], L=dedilha(APOIO, (2.5,)), fala=11, seed=1)
# fala 2: elogia curvando-se, com tapinhas no ar na altura da cabeça de um cachorro
T1, T2 = K((-.20, -.50, 1.24), (.10, -.96, .22), (0, -.25, -1), (4, 6, -6), (-.8, .4, -.35)), K((-.20, -.505, 1.165), (.10, -.98, -.10), (0, .10, -1), (16, 12, 4), (-.8, .4, -.35))
CURVA = {'hips': (9, 1, -9), 'chest': (13, -1, -5), 'head': (-9, 9, 6)}
fala2 = clipe(4.0, [(0, CURVA, (-.01, .02, -.018)), (1.0, {'hips': (11, 1, -10), 'chest': (15, -1, -6), 'head': (-12, 12, 7)}, (-.006, .024, -.022)), (2.2, {'hips': (9, 1, -8), 'chest': (12, -1, -2), 'head': (-6, 4, 2)}, (-.012, .02, -.017)), (3.1, {'hips': (10, 1, -9), 'chest': (14, -1, -5), 'head': (-11, -7, 5)}, (-.008, .024, -.021)), (4.0, CURVA, (-.01, .02, -.018))],
    R=[(0, T1), (.28, T2, 'freia'), (.55, T1), (.84, T2, 'freia'), (1.15, T1), (1.45, {**T2, 'p': (-.19, -.50, 1.17)}, 'freia'), (2.3, {**T2, 'p': (-.23, -.47, 1.19), 'd': (-.05, -.98, -.1)}), (2.75, T1), (3.05, T2, 'freia'), (3.35, T1), (3.62, T2, 'freia'), (4.0, T1)], fala=9, seed=2, olha=.85)
# fala 3: pontas dos dedos juntas, pensa em voz alta
def dedos_juntos(s, a=0.): return K((s * (.115 + .02 * a), -.27, 1.335 - .01 * a), (-s * .40, -.55, .74), (-s * .92, .12, -.35), (12 + 10 * a, 10 + 8 * a, -4), (s * .85, .35, -.4))
fala3 = clipe(3.6, [(0, {'hips': (0, 1, -3), 'chest': (0, 0, 2), 'head': (6, -8, 0)}, (-.02, 0, -.01)), (1.2, {'hips': (0, 0, -2), 'chest': (-2, 0, 0), 'head': (-2, -3, -5)}, (-.012, .01, -.008)), (2.3, {'hips': (0, 1, -5), 'chest': (4, 0, 3), 'head': (9, 6, 4)}, (-.024, -.015, -.014)), (3.6, {'hips': (0, 1, -3), 'chest': (0, 0, 2), 'head': (6, -8, 0)}, (-.02, 0, -.01))],
    R=[(0, dedos_juntos(-1)), (.5, dedos_juntos(-1, 1)), (.75, dedos_juntos(-1)), (1.0, dedos_juntos(-1, 1)), (1.9, {**dedos_juntos(-1), 'p': (-.20, -.30, 1.31), 'd': (-.05, -.8, .6)}), (2.6, dedos_juntos(-1, .5)), (3.6, dedos_juntos(-1))], L=[(0, dedos_juntos(1)), (.5, dedos_juntos(1, 1)), (.75, dedos_juntos(1)), (1.0, dedos_juntos(1, 1)), (1.9, {**dedos_juntos(1), 'p': (.20, -.30, 1.31), 'd': (.05, -.8, .6)}), (2.6, dedos_juntos(1, .5)), (3.6, dedos_juntos(1))], em={'L': 'chest'}, fala=10, seed=5)
# gesto: ajeita a luva direita, mexe os dedos e gira a coleira no punho
G1 = K((-.165, -.31, 1.36), (.28, -.30, .92), (.55, .80, .1), (10, 12, 0), (-.85, .3, -.4)); PG = lambda dz=0., dx=0.: K((.012 + dx, -.285, 1.235 + dz), (-.90, -.22, .10), (-.10, .72, .66), (38, 44, 16), (.85, .35, -.4)); FORA = K((.18, -.26, 1.18), (-.35, -.75, .1), (-.4, .4, -.8), (20, 20, 0), (.8, .5, -.3))
luva = clipe(4.4, [(0, B0, (-.030, 0, -.012)), (.7, {'hips': (0, 1, -4), 'chest': (5, 1, -6), 'head': (17, -3, -9)}, (-.022, .01, -.016)), (1.35, {'hips': (0, 1, -4), 'chest': (3, 2, -9), 'head': (19, -5, -10)}, (-.022, .012, -.016)), (1.9, {'hips': (0, 1, -4), 'chest': (5, 1, -5), 'head': (18, -4, -9)}, (-.02, .01, -.018)), (2.6, {'hips': (0, 1, -5), 'chest': (1, 0, -4), 'head': (13, 6, -7)}, (-.026, .01, -.012)), (3.5, {'hips': (0, 1, -5), 'chest': (2, 0, 0), 'head': (8, 4, -3)}, (-.028, 0, -.012)), (4.4, B0, (-.030, 0, -.012))],
    R=[(0, CINTO), (.65, G1), (.95, {**G1, 'p': (-.170, -.325, 1.385)}), (1.15, {**G1, 'p': (-.160, -.300, 1.350)}), (1.45, {**G1, 'p': (-.172, -.33, 1.39)}), (1.65, {**G1, 'p': (-.160, -.30, 1.350)}), (2.1, {**G1, 'f': (-12, -14, -10)}), (2.35, {**G1, 'f': (46, 50, 14)}), (2.6, {**G1, 'f': (-10, -12, -8)}), (2.95, {**G1, 'd': (.40, -.40, .82), 'f': (20, 24, 2)}), (3.35, {**G1, 'd': (.10, -.35, .93), 'n': (.75, .6, .1), 'f': (14, 16, 0)}), (4.4, CINTO)],
    L=[(0, {**APOIO}), (.65, PG()), (.95, PG(.0)), (1.15, PG(-.055, .012), 'acel'), (1.45, PG(.0)), (1.65, PG(-.06, .015), 'acel'), (2.05, FORA), (2.55, FORA), (2.95, {**PG(.085, -.02), 'f': (50, 40, 22)}), (3.35, {**PG(.085, .02), 'd': (-.85, -.05, .3), 'f': (50, 40, 22)}), (3.7, FORA), (4.4, {**APOIO})], laco=0, olha=[[0, .9], [.5, .15], [2.4, .15], [2.9, .5], [3.8, .9]])
# gesto: bate na coxa duas vezes, como quem chama um cachorro
C1, C2 = K((-.30, -.20, 1.10), (.08, -.55, -.83), (.92, .30, -.15), (4, 6, -8), (-.7, .7, -.2)), K((-.232, -.115, 1.03), (.05, -.45, -.89), (.96, .25, -.1), (10, 10, 0), (-.7, .7, -.2))
chama = clipe(2.8, [(0, B0, (-.030, 0, -.012)), (.45, {'hips': (3, 1, -7), 'chest': (6, -2, -2), 'head': (-4, 9, 2)}, (-.034, .01, -.016)), (1.2, {'hips': (7, 1, -9), 'chest': (9, -2, -4), 'head': (-10, 14, 4)}, (-.034, .02, -.022)), (1.9, {'hips': (4, 1, -7), 'chest': (6, -1, -5), 'head': (-6, 8, 5)}, (-.026, .01, -.022)), (2.8, B0, (-.030, 0, -.012))],
    R=[(0, CINTO), (.38, C1), (.52, C2, 'acel'), (.74, C1), (.88, C2, 'acel'), (1.1, C1), (1.65, {**A2, 'p': (-.30, -.42, 1.18)}), (2.05, {**A1, 'p': (-.29, -.40, 1.22), 'f': (26, 30, 0)}), (2.8, CINTO)], laco=0)
# gesto: aponta o caminho com a mão aberta
AP = K((-.52, -.38, 1.42), (-.66, -.74, .05), (.45, -.40, .55), (2, 2, -8), (-.4, .7, -.6))
aponta = clipe(2.8, [(0, B0, (-.030, 0, -.012)), (.4, {'hips': (0, 1, 2), 'chest': (0, 0, 10), 'head': (4, 0, -8)}, (-.022, .012, -.016)), (.95, {'hips': (0, 2, -14), 'chest': (3, -2, -16), 'head': (0, 3, -18)}, (-.042, -.015, -.018)), (1.7, {'hips': (0, 2, -13), 'chest': (3, -2, -14), 'head': (4, 9, 20)}, (-.040, -.012, -.018)), (2.8, B0, (-.030, 0, -.012))],
    R=[(0, CINTO), (.35, {**A3, 'p': (-.10, -.27, 1.30)}), (.85, AP), (1.0, {**AP, 'p': (-.545, -.40, 1.43)}), (1.75, {**AP, 'p': (-.53, -.39, 1.41)}), (2.8, CINTO)], laco=0, olha=[[0, .9], [.4, .1], [1.2, .1], [1.7, .9]])
# vira no lugar: ergue o escudo e dá passinhos
def passo(fz): return {'hips': (0, 2.5 * S(fz), 4 * S(fz, .1)), 'chest': (2, -2 * S(fz), -3 * S(fz)), 'head': (2, 0, 0)}, (.022 * S(fz, .0), 0, -.008 + .008 * abs(S(fz)))
_v = anda(E, .84, 1e-5, passo, altura=.055, ponta=16, centro={'foot.R': (-.035, .05), 'foot.L': (.015, -.10)})
def vira_(t): p, r = _v[2](t); p = dict(p); p['escudo'] = (2.5 * S(t / .84), 3 * S(t / .84, .2), 0); return p, r
vira = (.84, 1, A.maos(vira_), {})
# gesto: alisa a madeira raspada do escudo
ES = lambda z, x=.30: K((x, -.185, z), (-.06, -.22, -.97), (0, .98, -.2), (4, 6, 0), (.8, .4, .1)); INC = {'hips': (5, 2, 6), 'chest': (12, 6, 16), 'head': (12, 4, 14)}
def _esc(t): k = float(sm(.2, .9, t) - sm(2.9, 3.6, t)); return {'escudo': (3 * k, 0, -13 * k)}, (0, 0, 0)
escudo = clipe(3.8, [(0, B0, (-.030, 0, -.012)), (.8, INC, (.0, -.01, -.022)), (1.6, {'hips': (6, 2, 7), 'chest': (15, 7, 18), 'head': (14, 6, 16)}, (.006, -.012, -.028)), (2.4, {'hips': (5, 2, 6), 'chest': (12, 6, 16), 'head': (8, 10, 4)}, (.0, -.01, -.022)), (3.0, {'hips': (3, 2, 0), 'chest': (6, 2, 10), 'head': (4, 9, 0)}, (-.02, 0, -.015)), (3.8, B0, (-.030, 0, -.012))],
    R=[(0, CINTO), (1.2, {**CINTO, 'p': (-.10, -.20, 1.17)}), (3.8, CINTO)], L=[(0, APOIO), (.45, K((.27, -.20, 1.21), (-.1, -.5, -.8), (0, .8, -.6), (6, 6, 0), (.8, .5, 0))), (.8, ES(1.10)), (1.45, ES(.965)), (1.75, ES(1.09, .34)), (2.45, ES(.955, .345)), (2.85, K((.29, -.21, 1.20), (-.1, -.6, -.7), (0, .7, -.7), (10, 8, 0), (.8, .5, 0))), (3.4, APOIO), (3.8, APOIO)], laco=0, extra=_esc, olha=[[0, .9], [.6, .1], [2.0, .1], [2.5, .9]])
# golpe do treino: recolhe a mão por cima do ombro esquerdo e solta as costas da luva. O ombro desce antes. Impacto em .86 s
P0, P1, P2, P3 = K((.10, -.30, 1.60), (.72, .28, .60), (.25, .9, -.2), (18, 20, 6), (-.5, -.75, .1)), K((.13, -.24, 1.66), (.70, .46, .55), (.35, .9, -.2), (16, 18, 6), (-.45, -.85, .1)), K((-.33, -.60, 1.36), (-.30, -.95, -.06), (.92, -.30, .1), (6, 6, 0), (-.7, .3, -.5)), K((-.60, -.22, 1.22), (-.88, -.38, -.25), (.35, -.85, -.1), (14, 14, 0), (-.5, .7, -.4))
RC = {'hips': (-2, -1, 16), 'chest': (-6, 3, 26), 'head': (4, 3, -26)}; IMP = {'hips': (8, 1, -16), 'chest': (12, -4, -22), 'head': (-8, 2, 26)}
tapa = clipe(1.8, [(0, B0, (-.030, 0, -.012)), (.42, RC, (-.055, .07, -.035)), (.74, {**RC, 'chest': (-7, 7, 30), 'head': (5, 4, -30)}, (-.06, .085, -.045)), (.88, IMP, (-.01, -.20, -.055), 'acel'), (1.0, {**IMP, 'chest': (14, -6, -32), 'head': (-8, 0, 34)}, (0, -.215, -.058), 'freia'), (1.4, {'hips': (3, 1, -10), 'chest': (4, -1, -8), 'head': (2, 4, 8)}, (-.02, -.08, -.025)), (1.8, B0, (-.030, 0, -.012))],
    R=[(0, CINTO), (.40, P0), (.74, P1), (.87, P2, 'acel'), (1.0, P3, 'freia'), (1.4, {**CINTO, 'p': (-.24, -.26, 1.18), 'd': (.4, -.8, -.4)}), (1.8, CINTO)], pes={'foot.L': [(0, (.015, -.10), 9), (.72, (.015, -.10), 9), (.88, (.0, -.36), 4), (1.28, (.0, -.36), 4), (1.62, (.015, -.10), 9), (1.8, (.015, -.10), 9)]}, laco=0, resp=0, fps=24, ev=[[.72, 'solta'], [.86, 'tapa']], olha=.5)
anims = dict(idle=idle, fala=fala, fala2=fala2, fala3=fala3, luva=luva, chama=chama, aponta=aponta, escudo=escudo, tapa=tapa, vira=vira)
if __name__ == '__main__': build('duque', _p, bones, 512, anims=anims, expo=.18)
