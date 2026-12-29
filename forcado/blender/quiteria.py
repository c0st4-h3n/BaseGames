"""Ama Quitéria: velha pequena, corcunda, xale na cabeça, terço de contas de osso. Um olho leitoso, o outro claro demais."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from npcs_comum import *
PELE = dict(pele='#a88a70', pele2='#4c3428')
def vincos(c, X, Y, Z):
    A = np.abs(X); w = c.noise((5, 5, 12), 3, 4); fr = sm(.05, -.10, Y); r = lambda a, b, l=.011, k=.7: c.dark(sm(l, 0, seg(A + (w - .5) * .03, Z + (w - .5) * .03, a, b)) * fr, k)
    for a, b in (((.24, .47), (.33, .40)), ((.25, .44), (.31, .33)), ((.20, .40), (.24, .27)), ((.26, .36), (.27, .20)), ((.17, .455), (.23, .43)), ((.10, .44), (.19, .41)), ((.05, .12), (.10, .05)), ((.20, .19), (.16, .08)), ((.12, .66), (.24, .63)), ((.02, .69), (.22, .69)), ((.02, .74), (.20, .75)), ((.02, .79), (.16, .81))): r(a, b)
    c.dark(sm(.5, .95, np.sin(X * 190 + w * 4)) * sm(.05, .02, np.abs(Z - .262)) * (A < .12) * fr, .7); c.dark(sm(.5, .95, np.sin(X * 170 + w * 4)) * sm(.045, .02, np.abs(Z - .165)) * (A < .11) * fr, .55)
    c.over(rgb('#5a3420'), sm(.60, .70, c.noise(22, 3, 15)) * .5); d = np.hypot(X - .20, Z - .245); c.over(rgb('#4a2a1c'), sm(.028, .018, d) * fr); c.H += .02 * sm(.03, 0, d) * fr
H0 = V(0, -.215, 1.03)
CB = Cabeca(H0, .235, larg=.98, boca=.105, sorriso=.012, cor_olho=dict(iris='#b8c4a8', fundo='#d8ccb0', ri=.50, rp=.16, veia=.8), brilho=.55, palp=dict(tilt=-12, cut=.30), olho=dict(r=.068, ex=.158, sai=.46, fora=.06),
    linhas=dict(queixo0=dict(f=.40, w=.17), queixo=dict(f=.50, w=.20), sulco=dict(f=.415, w=.24), labio_i=dict(f=.395, w=.265), boca_i=dict(f=.375, w=.28), oco=dict(f=.375, w=.28), boca_s=dict(f=.375, w=.28), labio_s=dict(f=.392, w=.285), filtro=dict(f=.392, w=.30), narina=dict(f=.40, w=.32, nariz=.150, asa=.42), ponta=dict(nariz=.205, asa=.24), maca=dict(f=.415, w=.372, nariz=.155, asa=.10), palp_i=dict(nariz=.115), olho=dict(nariz=.075, orb=.055), sobr=dict(f=.448, nariz=.022)),
    tinta=dict(**PELE, labio='#5e3630', cabelo='#9a948a', sobr=(.592, .016, -.1, .0), rugas=1., olheira=.55, naso=.95, suave=.25, extra=vincos, seed=11), dente=dict(n=5, col='#9a8450', f=.36))
@painter
def olho_leite(c): d = 1 - c.v; n = c.noise(60, 3); c.col(rgb('#8a94a0'), rgb('#d4dce0'), sm(.9, .1, d) * .7 + .3 * n); c.dark(sm(.82, 1., d), .8); c.over(rgb('#7a2c26'), sm(.6, 1., d) * n * .5)
for p in CB.pecas:
    if p.name == 'olho.L': p.paint = 'olho_leite'; p.kw = {}
@painter
def xale(c, seed=0):
    PAINT['cloth'](c, col='#4a3c52', col2='#140e1a', folds=9, amp=.02, seed=seed, fray=False, k=.6); g = np.minimum(np.abs((c.s * 14) % 1 - .5), np.abs((c.t * 14) % 1 - .5)); c.over(rgb('#7a6a58') * .8, sm(.07, .03, g) * .45 * c.noise(18, 2, 3)); b = sm(.12, .04, c.v) * (np.sin(c.s * 380) > -.1); c.over(rgb('#9a8a68'), sm(.14, .10, c.v) * .5 * (.5 + .5 * b)); n = c.noise(9, 3, 8); c.over(rgb('#6a5a48') * .5, sm(.62, .72, n) * .5)
@painter
def remendo(c): PAINT['cloth'](c, col='#5a4c40', col2='#1a130e', folds=10, amp=.03, seed=7, fray=True, k=.6); m = (np.abs(c.x + .10) < .055) * (np.abs(c.z - .36) < .065) * (c.y < 0); c.over(rgb('#7a5a34') * (.6 + .6 * c.noise(40, 2)[:, None]), m * .9); e = np.maximum(np.abs(c.x + .10) / .055, np.abs(c.z - .36) / .065); c.dark(sm(.10, .0, np.abs(e - 1)) * (np.sin((c.x + c.z) * 420) > 0) * (c.y < 0), .8); c.over(rgb('#2a1c10'), sm(.30, .04, c.z) * .6)
@painter
def conta(c): PAINT['bone'](c); c.mul(1.15)
SHR, ELR, WR = V(-.15, -.06, .985), V(-.225, .015, .80), V(-.115, -.20, .765); SHL, ELL, WL = V(.15, -.06, .985), V(.225, .015, .80), V(.115, -.20, .765)
DR, NR, DL, NL = V(.55, -.82, .05), V(.25, .1, 1.), V(-.55, -.82, .05), V(-.25, .1, 1.); s_ = .82
MR, BR = mao('R', WR, DR, NR, 'pele', s_, (30, 34), long=1.12, col=PELE['pele'], col2=PELE['pele2'], seed=2); ML, BL = mao('L', WL, DL, NL, 'pele', s_, (30, 34), long=1.12, col=PELE['pele'], col2=PELE['pele2'], seed=3)
TB = V(-.055, -.30, .765)                                  # onde o terço sai da mão direita
def parts():
    P = list(CB.pecas); cb = CB
    P.append(cb.casca('cabelo', lambda a: float(np.interp(abs(a), [0, 30, 55, 80, 110, 180], [.80, .74, .56, .34, .2, .1])), topo=.9, fora=.022, borda=.004, n=12, m=2, col='#a8a094', col2='#4a4640'))
    # xale: capuz pontudo que abraça o rosto e desce pelos ombros
    lin = lambda a: float(np.interp(abs(a), [0, 28, 50, 66, 90, 180], [.86, .74, .42, .06, .02, .04])); P.append(cb.casca('capuz', lin, fora=.115, borda=.085, n=16, m=5, paint='xale', two=True, res=1.2, seed=3))
    ang = np.linspace(-180, 180, 17); linhas = [(1.045, .125, .125, -.16, .0), (1.02, .175, .175, -.11, .0), (.965, .262, .225, -.045, .008), (.86, .300, .262, -.012, .018), (.745, .312, .280, .0, .035)]; rows = []
    for i, (z, rx, ry, cy, on) in enumerate(linhas[::-1]): rows.append([(rx * math.sin(rad(a)) * (1 + (on * 3 if j % 2 else -on * 2)), cy - ry * math.cos(rad(a)) * (1 + (on * 2 if j % 2 else -on)), z + .10 * (abs(a) / 180) ** 2 * (i < 2) * -1 + (.035 * (j % 2) if i == 0 else 0) + (.05 if i > 2 else 0) * (abs(a) / 180) + (.10, .045, 0, 0, 0)[i] * max(0, math.cos(rad(a * .8))) ** 2) for j, a in enumerate(ang)])
    x = grid('manta', rows, paint='xale', two=True, res=1.2, seed=5); P.append(weigh(x, lambda v: (lambda k: {'chest': 1 - k, ('arm.R' if v[0] < 0 else 'arm.L'): k} if k > .02 else {'chest': 1.})(float(.62 * sm(.05, .20, abs(v[0])) * sm(1.0, .86, v[2]) * sm(.20, .02, v[1])))))
    P.append(lathe('broche', [(0, 0), (.022, .004), (.024, .010), (.012, .016), (0, .017)], at=(0, -.305, .985), R=zto((0, -1, .45)), n=8, bone='chest', paint='conta'))
    P.append(loft('pescoco', [((0, -.09, .97), .06, .06), ((0, -.16, 1.04), .048, .05), ((0, -.20, 1.10), .05, .05)], n=8, bone=['chest', {'chest': .5, 'head': .5}, 'head'], paint='pele', **{'col': PELE['pele'], 'col2': PELE['pele2']}, lv=.7))
    P.append(loft('corpo', [((0, .02, .56), .165, .15), ((0, .035, .70), .165, .155), ((0, .02, .84), .180, .155), ((0, -.02, .95), .150, .135), ((0, -.09, 1.03), .08, .075), ((0, -.10, 1.05), 0, 0)], n=12, bone=['hips', {'hips': .6, 'chest': .4}, 'chest', 'chest', 'chest', 'chest'], paint='cloth', col='#5a4c40', col2='#1a130e', folds=6, amp=.02, fray=False, seed=2))
    P.append(weigh(loft('saia', [((0, .01, .015), .265, .25), ((0, .01, .10), .258, .245), ((0, .015, .34), .225, .21), ((0, .02, .56), .180, .165), ((0, .02, .64), .165, .15)], n=18, paint='remendo', two=True, res=1.2, shape=lambda u, v: 1 + (.055 if round(u * 18) % 2 else -.04) * max(0, 1 - v * 1.15)), skirt(.64, .05, .9)))
    P.append(grid('avental', [[(w * u, -f * math.sqrt(1 - (u * .62) ** 2) + .012, z) for u in np.linspace(-1, 1, 5)] for z, w, f in ((.16, .125, .258), (.34, .12, .228), (.52, .105, .186), (.66, .09, .152))], paint='cloth', col='#8a7c62', col2='#3a2f20', two=True, folds=5, amp=.02, seed=9, fray=True)); weigh(P[-1], skirt(.64, .05, .9))
    for s, k, SH, EL, W in (('.R', -1, SHR, ELR, WR), ('.L', 1, SHL, ELL, WL)):
        P.append(loft('manga' + s, [(SH + V(-k * .03, 0, .03), .05, .055), (SH * .5 + EL * .5, .062, .066), (EL + V(k * .008, .012, -.01), .062, .066), (EL * .5 + W * .5, .055, .066), (EL * .16 + W * .84, .058, .076)], n=8, bone=['arm' + s, 'arm' + s, {'arm' + s: .5, 'fore' + s: .5}, 'fore' + s, 'fore' + s], paint='cloth', col='#5a4c40', col2='#1a130e', folds=4, amp=.03, two=True, seed=4))
        P.append(loft('punho' + s, [(EL * .3 + W * .7, .026, .026), (W, .021, .024)], n=6, bone='fore' + s, paint='pele', col=PELE['pele'], col2=PELE['pele2'], lv=.8))
        P.append(loft('sapato' + s, [((k * .085, -.27, .03), 0, 0), ((k * .085, -.255, .035), .036, .03, (0, 1, 0)), ((k * .085, -.17, .04), .046, .042, (0, 1, 0)), ((k * .08, -.05, .045), .042, .045, (0, 1, 0)), ((k * .08, -.03, .04), 0, 0)], n=7, bone='foot' + s, paint='leather', col='#2a1c14', front=(0, 0, 1)))
    P += MR + ML
    # terço: laço de contas presas à mão direita e a ponta que balança (terco1 -> terco2)
    pts = [TB + V(.0 + .045 * math.sin(t), -.018 * math.cos(t) * 0 - .012, -.02 - .115 * (1 - math.cos(t)) / 2 * 1.2) for t in np.linspace(0, 2 * math.pi, 15)[:-1]]
    for i, p in enumerate(pts): P.append(lathe(f'conta{i}', [(0, -.0095), (.009, -.004), (.009, .004), (0, .0095)], at=tuple(p), R=zto((math.cos(i), 0, math.sin(i))), n=5, bone='terco1', paint='conta', res=1.4))
    b = TB + V(0, -.012, -.158)
    for i in range(3): P.append(lathe(f'pend{i}', [(0, -.010), (.0095, -.004), (.0095, .004), (0, .010)], at=tuple(b + V(0, 0, -.012 - .021 * i)), n=5, bone='terco2', paint='conta', res=1.4))
    q = b + V(0, 0, -.108); P.append(loft('caveirinha', [(q + V(0, -.004, -.026), .010, .010), (q + V(0, -.002, -.012), .016, .018), (q, .026, .027), (q + V(0, .002, .018), .025, .028), (q + V(0, .003, .034), .010, .012), (q + V(0, .003, .037), 0, 0)], n=8, bone='terco2', paint='cavei', res=2.))
    P[-1].kw = dict(q=tuple(q)); return P
@painter
def cavei(c, q=(0, 0, 0)): PAINT['bone'](c); X, Z = c.x - q[0], c.z - q[2]; f = c.y < q[1]; c.dark(sm(.0095, .006, np.hypot(np.abs(X) - .0105, Z - .004)) * f, .95); c.dark(sm(.005, .002, np.hypot(X, Z + .008)) * f, .9); c.dark((np.sin(X * 1100) > .3) * (Z < -.013) * f, .8)
_p = parts()
bones = humanoid(hip=.58, chest=.72, neck=.98, head=1.04, sh=tuple(SHL), el=tuple(ELL), wr=tuple(WL), legx=.08, knee=.31, extra=CB.ossos + BR + BL + [('terco1', 'hand.R', tuple(TB), tuple(TB + V(0, 0, -.15))), ('terco2', 'terco1', tuple(TB + V(0, -.012, -.158)), tuple(TB + V(0, -.012, -.28)))])
bones = muda_ossos(bones, chest=((0, .03, .72), (0, -.04, 1.0)), head=((0, -.15, 1.04), (0, -.20, 1.30))); E = Esq(bones); M = Maos(E, R=(WR, DR, NR), L=(WL, DL, NL))
# ------------------------------------------------------------------ animação: tudo pequeno, trêmulo e atento
PES = {'foot.R': [(0, (-.01, .02), -10)], 'foot.L': [(0, (.01, -.02), 10)]}
RR = K((-.085, -.265, .80), (.62, -.74, .15), (.2, .15, 1), (34, 40, 14), (-.8, .6, -.3)); LL = K((.095, -.26, .755), (-.70, -.68, .20), (-.15, .1, 1), (24, 30, 6), (.8, .6, -.3))
def tremor(dur, k=1.):
    n1, n2 = round(5.3 * dur), round(7.1 * dur); return lambda t: ({'head': (0, .55 * k * S(t * n2 / dur), .8 * k * S(t * n1 / dur))}, (0, 0, 0))
A = Ator(E, M, PES, {'R': RR, 'L': LL}, {'R': 'chest', 'L': 'chest'}, resp=.9, ritmo=2.6); clipe = lambda dur, ks, R=None, L=None, treme=1., **k: A.clipe(dur, ks, R, L, extra=tremor(dur, treme), **k)
def dedilha(base, dur, n, amp=(16, 20, 10)):
    """passa as contas: os dedos fecham e abrem n vezes, uma puxada seca e uma volta mole"""
    def g(t): x = (t * n / dur) % 1; k = float(sm(0, .22, x) - sm(.35, 1., x)); f = base['f']; p = base['p']; return {**base, 'p': (p[0], p[1], p[2] - .010 * k), 'f': (f[0] + amp[0] * k, f[1] + amp[1] * k, f[2] + amp[2] * k)}
    return g
B0 = {'hips': (4, 0, 0), 'chest': (6, 0, 0), 'head': (4, 0, 0)}; R0 = (0, 0, -.012)
def reza_baixo(t): a, r = tremor(4.0)(t); return soma(a, {'queixo': (2. + 2. * math.sin(2 * math.pi * 11 * t / 4.) * (.6 + .4 * S(t / 4.)), 0, 0)}), r
idle = A.clipe(4.0, [(0, B0, (-.008, 0, -.012)), (1.0, {'hips': (4, 1, 1), 'chest': (7, 2, 2), 'head': (12, 5, 3)}, (.006, 0, -.014)), (1.9, {'hips': (4, 1, 2), 'chest': (6, 2, 3), 'head': (4, 9, -6)}, (.012, 0, -.012)), (2.5, {'hips': (4, 0, 1), 'chest': (5, 1, 1), 'head': (0, 12, -8)}, (.008, 0, -.010)), (3.1, {'hips': (4, 0, 0), 'chest': (7, -1, -1), 'head': (11, -3, 2)}, (-.004, 0, -.014)), (4.0, B0, (-.008, 0, -.012))], R=dedilha(RR, 4., 5), extra=reza_baixo)
# falas: dedo torto que cutuca o ar; aperta o xale; mostra a caveirinha
DEDO = lambda dz=0., dy=0., a=0.: K((.150, -.36 + dy, .93 + dz), (-.22, -.80, .55 + a), (-.95, .2, -.1), (22, 26, -20), (.75, .4, -.6))
fala = clipe(3.4, [(0, {'hips': (5, 0, -3), 'chest': (9, 0, -6), 'head': (-2, 6, 4)}, (0, -.02, -.016)), (.7, {'hips': (7, 0, -4), 'chest': (13, 1, -8), 'head': (-8, 10, 5)}, (.004, -.035, -.022)), (1.5, {'hips': (4, 0, -2), 'chest': (5, 0, -3), 'head': (4, -6, 0)}, (-.004, -.005, -.012)), (2.4, {'hips': (7, 0, -4), 'chest': (13, 0, -8), 'head': (-8, 2, 6)}, (.002, -.035, -.022)), (3.4, {'hips': (5, 0, -3), 'chest': (9, 0, -6), 'head': (-2, 6, 4)}, (0, -.02, -.016))],
    L=[(0, DEDO()), (.40, DEDO(.04, .03, .4)), (.55, DEDO(-.02, -.04, -.2), 'acel'), (.75, DEDO(.03, .02, .3)), (.90, DEDO(-.02, -.04, -.2), 'acel'), (1.6, DEDO(.05, .06, .8)), (2.25, DEDO(.04, .03, .4)), (2.4, DEDO(-.02, -.05, -.2), 'acel'), (3.4, DEDO())], fala=9, seed=5)
GOLA = K((.075, -.315, .945), (-.80, -.05, .35), (.1, 1., .1), (52, 56, 20), (.75, .3, -.6)); GOLB = K((-.050, -.32, .925), (.80, -.05, .35), (-.1, 1., .1), (52, 56, 20), (-.75, .3, -.6))
E2 = {'hips': (3, 2, 3), 'chest': (4, 4, 6), 'head': (6, 10, -10)}
fala2 = clipe(3.2, [(0, E2, (.004, .012, -.018)), (.8, {'hips': (3, 2, 3), 'chest': (2, 5, 7), 'head': (2, 14, -14)}, (.006, .018, -.020)), (1.6, {'hips': (4, 1, 1), 'chest': (6, 2, 1), 'head': (8, 2, 6)}, (0, .008, -.016)), (2.3, {'hips': (3, 1, 2), 'chest': (3, 3, 3), 'head': (0, 6, 12)}, (.002, .012, -.018)), (3.2, E2, (.004, .012, -.018))],
    R=lambda t: GOLB, L=lambda t: GOLA, fala=8, seed=9)
MOSTRA = lambda dz=0., dx=0.: K((-.10 + dx, -.40, .985 + dz), (.25, -.62, .75), (.55, .75, .30), (52, 58, 22), (-.75, .35, -.6))
fala3 = clipe(3.6, [(0, {'hips': (5, 0, 4), 'chest': (8, 0, 8), 'head': (4, -8, -6)}, (0, -.02, -.016)), (.9, {'hips': (5, 0, 4), 'chest': (9, 0, 9), 'head': (9, -4, -10)}, (0, -.024, -.018)), (1.7, {'hips': (5, 0, 3), 'chest': (8, 0, 6), 'head': (-5, 8, 2)}, (.002, -.02, -.016)), (2.7, {'hips': (6, 0, 4), 'chest': (10, 0, 8), 'head': (-6, -6, 0)}, (0, -.03, -.018)), (3.6, {'hips': (5, 0, 4), 'chest': (8, 0, 8), 'head': (4, -8, -6)}, (0, -.02, -.016))],
    R=[(0, MOSTRA()), (.5, MOSTRA(.03)), (.62, MOSTRA(-.012), 'acel'), (.8, MOSTRA(.012)), (1.8, MOSTRA(.0, .02)), (2.3, MOSTRA(.035, .0)), (2.44, MOSTRA(-.012), 'acel'), (2.65, MOSTRA(.01)), (3.6, MOSTRA())], fala=9, seed=14)
# gesto: beija a caveirinha, persigna-se (testa, peito, ombro, ombro) e volta às contas
c_ = H0 + V(0, -.12, .06); BEIJO = K((-.075, -.375, 1.03), (.45, .10, .9), (.5, .75, -.2), (54, 60, 24), (-.8, .2, -.6)); PT = lambda x, y, z, d=(.45, .45, .75): K((x, y, z), d, (.3, 1., -.1), (30, 34, 18), (-.8, .15, -.6))
TESTA, PEITO, OE, OD = PT(-.085, -.385, 1.155), PT(-.08, -.345, .845, (.75, .5, .25)), PT(.03, -.315, .95, (.8, .55, .2)), PT(-.165, -.29, .945, (.1, .75, .6))
reza = clipe(4.6, [(0, B0, (-.008, 0, -.012)), (.55, {'hips': (4, 0, 1), 'chest': (6, 0, 2), 'head': (22, 0, 3)}, (0, 0, -.018)), (1.15, {'hips': (4, 0, 1), 'chest': (6, 0, 2), 'head': (24, 0, 4)}, (0, 0, -.018)), (1.6, {'hips': (3, 0, 0), 'chest': (2, 0, 0), 'head': (4, 0, 2)}, (0, 0, -.010)), (2.1, {'hips': (5, 0, 0), 'chest': (8, 0, 1), 'head': (16, 0, 0)}, (0, 0, -.018)), (2.6, {'hips': (4, 0, 2), 'chest': (6, 1, 6), 'head': (10, 3, 2)}, (.004, 0, -.014)), (3.1, {'hips': (4, 0, -2), 'chest': (6, -1, -5), 'head': (10, -3, -2)}, (-.004, 0, -.014)), (3.8, {'hips': (5, 0, 0), 'chest': (9, 0, 0), 'head': (18, 0, 0)}, (0, 0, -.018)), (4.6, B0, (-.008, 0, -.012))],
    R=[(0, RR), (.55, BEIJO), (1.10, BEIJO), (1.5, TESTA), (1.62, TESTA), (2.0, PEITO), (2.12, PEITO), (2.5, OE), (2.62, OE), (3.0, OD), (3.12, OD), (3.6, {**RR, 'p': (-.07, -.29, .83)}), (4.6, RR)], L=[(0, LL), (.7, K((.07, -.30, .84), (-.75, -.25, .6), (-.4, .9, 0), (18, 22, 6), (.8, .4, -.5))), (3.3, K((.07, -.30, .84), (-.75, -.25, .6), (-.4, .9, 0), (18, 22, 6), (.8, .4, -.5))), (4.2, LL), (4.6, LL)], laco=0, olha=[[0, .8], [.5, 0], [3.6, 0], [4.2, .8]])
# gesto: espia por cima de um ombro, do outro, e chama você para perto com a mão na boca
SEG = K((.055, -.43, 1.075), (-.35, .12, .93), (-.35, .9, -.1), (4, 8, 4), (.75, .3, -.6))
espia = clipe(3.8, [(0, B0, (-.008, 0, -.012)), (.35, {'hips': (3, 0, -8), 'chest': (4, 0, -18), 'head': (0, 0, -34)}, (-.01, .0, -.018)), (.85, {'hips': (3, 0, -9), 'chest': (4, 0, -20), 'head': (-2, 3, -38)}, (-.012, .0, -.018)), (1.15, {'hips': (3, 0, 9), 'chest': (4, 0, 18), 'head': (0, 0, 34)}, (.012, .0, -.018)), (1.7, {'hips': (3, 0, 9), 'chest': (4, 0, 20), 'head': (-2, -3, 38)}, (.012, .0, -.018)), (2.1, {'hips': (9, 0, 0), 'chest': (17, 0, -3), 'head': (-14, 6, 3)}, (0, -.05, -.035)), (3.1, {'hips': (9, 0, 0), 'chest': (18, 0, -3), 'head': (-13, 9, 4)}, (0, -.052, -.036)), (3.8, B0, (-.008, 0, -.012))],
    L=[(0, LL), (1.6, LL), (2.1, SEG), (2.35, {**SEG, 'p': (.06, -.44, 1.085)}), (3.1, SEG), (3.7, LL), (3.8, LL)], laco=0, olha=[[0, .8], [.25, 0], [1.75, 0], [2.1, 1.]])
def vira_(t):
    u = t / .8; b = soma(B0, {'hips': (3, 2.5 * S(u, .25), 0), 'chest': (3, -2 * S(u, .25), 3 * S(u)), 'head': (-2, 1.5 * S(u), 0)}); r = (.012 * S(u, .25), 0, -.018 + .006 * abs(S(u))); p = lambda f, q: (0, (0, 0), 0)
    pose = dict(b)
    for s, k, x in (('.R', 0, -1), ('.L', .5, 1)): E.ik(pose, r, 'thigh' + s, 'shin' + s, 'foot' + s, E.b['foot' + s][1] + V(x * .01, x * -.02, .035 * max(0, S(u, k))), (0, -1, 0), eul(12 * max(0, S(u, k)), 0, x * 10))
    return pose, r
vira = (.8, 1, A.maos(vira_), {})
anims = dict(idle=idle, fala=fala, fala2=fala2, fala3=fala3, reza=reza, espia=espia, vira=vira)
if __name__ == '__main__': build('quiteria', _p, bones, 512, anims=anims, expo=.2, ao_dist=.13, ao_pow=.65)
