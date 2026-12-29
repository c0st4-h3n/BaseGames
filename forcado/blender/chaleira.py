"""Cavaleiro Chaleira: elmo de chaleira amassada, tampa de panela como escudo, concha como maça."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *; from mats import *; from anima import *
from batedor import maos, pisa, treme

@painter
def kettle(c):
    PAINT['metal'](c, tint='#8b9a94', rust=.25, seed=3, polish=.5, dents=1.6)
    fx, z = c.x, c.z; front = c.y < .02
    # rebite em volta do ombro da chaleira, vinco da tampa
    c.rivets([i / 16 for i in range(16)], [.33], .011, 1.4)
    # sombra pintada em volta das órbitas e sobrancelha de chapa
    for s in (-1, 1):
        pts = [(s * .055, 1.765), (s * .185, 1.835), (s * .2, 1.79), (s * .15, 1.742), (s * .075, 1.735)]
        d = poly_sd(fx, z, pts); m = front
        c.dark(sm(.045, .0, d) * m, .72); c.H += .02 * sm(.05, .012, np.abs(d - .03)) * m * (z > 1.77); c.mul(1 + .9 * m * sm(.012, .0, np.abs(d - .012)))
        c.over(V(.01, .01, .012), sm(.006, -.002, d) * m)
    # grelha de respiro abaixo do bico
    for i in range(-5, 6):
        if abs(i) < 1: continue
        d = np.maximum(np.abs(fx - i * .036) - .0085, np.abs(z - (1.655 - abs(i) * .0015)) - .034); m = front
        c.H -= .012 * sm(.008, 0, d) * m; c.mul(1 + .8 * m * sm(.007, .002, np.abs(d - .006))); c.over(V(.008, .008, .01), sm(.004, -.002, d) * m)
    c.dark(sm(.62, .78, c.streak(20, 1., 3, 77)) * (z < 1.8), .6)

@painter
def torso(c):
    PAINT['metal'](c, tint='#6b7d76', rust=.30, seed=11, lam=[0, .16, .32, .48, 1.0], sm_=[.0, .5], dents=1.2)
    c.rivets([.32, .39, .44, .56, .61, .68, .1, .2, .8, .9], [.06, .22, .38, .53], .01)
    # peito com vinco em V e amassado
    m = c.v > .5; d = np.abs((c.v - .52) * c.h - np.abs(c.u - .5) * c.w * .55); c.H += .014 * sm(.03, 0, d) * m; c.dark(sm(.018, .004, np.abs(d - .02)) * m, .6)
@painter
def pauldron(c): PAINT['metal'](c, tint='#76877f', rust=.33, seed=17, lam=[0, .28, .52, 1.], dents=1.4); c.rivets([i / 10 for i in range(10)], [.14, .4], .011)
@painter
def potlid(c):
    PAINT['metal'](c, tint='#66756f', rust=.30, seed=23, dents=2.2, polish=.6); r = np.hypot(c.lx, c.lz) if hasattr(c, 'lx') else c.v
    for v0 in (.16, .55): c.H += .012 * sm(.03, 0, np.abs(c.v - v0) * c.h); c.dark(sm(.02, 0, np.abs(c.v - v0 - .05) * c.h), .6)
    c.rivets([i / 12 for i in range(12)], [.1], .013, 1.5)
    for a, b, l in ((.42, .3, .16), (.6, .45, .2), (.25, .4, .13)):   # talhos de lâmina
        d = np.hypot(np.maximum(np.abs((c.u - a) * c.w + (c.v - b) * c.h * .7) , 0), np.maximum(np.abs(c.v - b) * c.h - l / 2, 0)); c.H -= .012 * sm(.012, 0, d); c.mul(1 + 1.2 * sm(.008, 0, d))
@painter
def spoonp(c): PAINT['metal'](c, tint='#7f837c', rust=.30, seed=31, dents=1.); d = np.hypot((c.u - .5) * c.w, (c.v - .24) * c.h * .62); c.H -= .02 * sm(.05, .0, d); c.dark(sm(.035, .06, d) * sm(.09, .06, d) * (c.v < .5), .5)

@painter
def chapa(c, k=1.): PAINT['metal'](c, tint='#93a39c', rust=.30, seed=71, polish=.6, dents=1.2); c.rivets([.12, .5, .88], [.5], .007, 1.3); c.dark(sm(.16, .0, c.v), .75); c.mul(1 + .5 * sm(.78, 1., c.v))
@painter
def breu(c): c.col(V(.004, .004, .005), V(.010, .009, .010), c.noise(20))
# ------------------------------------------------------------------ rosto de lata: brasas que mudam de forma (Part.m), uma chapa de sobrolho por olho, e o bocal: duas chapas furadas que batem como queixo, com a caldeira acesa atrás
def raio(z): return np.interp(z, (1.525, 1.541, 1.594, 1.668, 1.753, 1.832, 1.869), (.106, .196, .260, .278, .265, .217, .167))
def casco(x, z, fora=0.): r = raio(z) + fora; return V(x, -.01 - math.sqrt(max(r * r - x * x, 1e-4)) * .97, z)
def cara_lata():
    P = []; H = 'head'; T_ = np.linspace(0, 1, 8)
    for s, l in ((-1, '.R'), (1, '.L')):
        X_ = .0795 + .1135 * T_; top = np.interp(X_, (.0795, .180, .193), (1.7177, 1.7759, 1.7526)); bas = np.interp(X_, (.0795, .0954, .1537, .193), (1.7177, 1.7081, 1.7177, 1.7526)); me = (top + bas) / 2; al = np.maximum(top - bas, .001); linhas = [bas, me, top]; f = np.array([0, .5, 1.])
        def malha(q, dx=0.): return np.array([[casco(s * (x + dx * s), z, .004) for x, z in zip(X_, l_)] for l_ in q]).reshape(-1, 3)
        base = malha(linhas); arco = np.sin(math.pi * T_); ab = lambda k, up=0.: [me + up + (i - .5) * al * k + (i - .5) * .012 * (k - 1) * arco for i in f]
        m = dict(fecha=ab(.12), abre=ab(1.75, .012), riso=[bas + .036 * arco, me + .032 * arco, top + .022 * arco], triste=[q + .050 * (1 - T_) - .034 * T_ for q in linhas], raiva=[bas - .004 * (1 - T_), me - .006 * (1 - T_) + .004 * T_, top - .30 * al * (1 - T_) + .006 * T_]); m = {k + l: malha(q) - base for k, q in m.items()}; m['olhaX'] = malha(linhas, .020) - base; m['olhaY'] = malha([q + .016 for q in linhas]) - base
        cres = lambda v, e: np.array([v[i] + V(s * e * (T_[i % 8] * 2 - 1), 0, e * (i // 8 - 1)) for i in range(len(v))])
        g = grid('orbita' + l, cres(base, .008).reshape(3, 8, 3), bone=H, paint='breu', res=.6); g.m = m; P.append(g); g = grid('olho' + l, (base + V(0, -.003, 0)).reshape(3, 8, 3), bone=H, paint='glowp', a='#ff3a08', b='#ffe08a', r=.75, glow=1., res=1.6); g.m = m; P.append(g)
        for p in P[-2:]:
            if s < 0: p.f = [q[::-1] for q in p.f]; p.uv = [q[::-1] for q in p.uv]
        S_ = np.linspace(0, 1, 7); lin = lambda h, fora: [casco(s * (.046 + .150 * t), 1.772 + .070 * t + .016 * math.sin(math.pi * t) + h, fora) for t in S_]; q = [lin(0, .004), lin(-.001, .024), lin(.017, .022), lin(.036, .004)]; g = grid('sobr' + l, [r[::s] for r in q], bone='sobr' + l, paint='chapa', two=False, res=1.5, angle=50); P.append(g)
        an = np.linspace(19, 84, 8); ch = lambda z, fora: [V(s * math.sin(rad(a)) * (raio(z) + fora), -.01 - math.cos(rad(a)) * (raio(z) + fora) * .97, z) for a in an][::s]
        P.append(grid('bocal' + l, [ch(1.572, .004), ch(1.590, .014), ch(1.645, .016), ch(1.690, .016), ch(1.704, .012), ch(1.703, .001)], bone='bocal', paint='kettle', res=1.55, angle=50, two=False)); P.append(grid('caldeira' + l, [ch(z, .003) for z in (1.625, 1.665, 1.700)], bone=H, paint='glowp', a='#c42804', b='#ffb84a', r=1.1, glow=.95, res=.9)); P[-1].ao = .7
    return P

# colheres da cintura penduradas em cinco pencas que balançam (molas no jogo)
PENCA = ['pencaT', 'pencaR', 'pencaR', 'pencaF', 'pencaF', 'pencaF', 'pencaF', 'pencaL', 'pencaL', 'pencaT']
def parts():
    P = []; H = 'head'
    prof = [(.10, 1.575), (.185, 1.59), (.245, 1.64), (.262, 1.71), (.25, 1.79), (.205, 1.865), (.158, 1.9)]
    def dent(p):
        k = math.exp(-((p[0] - .2) ** 2 + (p[1] + .05) ** 2 + (p[2] - 1.82) ** 2) / .008); p[0] -= .045 * k; p[2] -= .02 * k
        k = math.exp(-((p[0] + .22) ** 2 + (p[1] - .02) ** 2 + (p[2] - 1.68) ** 2) / .006); p[0] += .035 * k; return p
    P.append(loft('elmo', [((0, 0, z), r, r * .97, (0, 0, 1)) for r, z in prof], n=14, bone=H, paint='kettle', deform=dent, res=1.55, angle=70))
    P.append(lathe('tampa', [(.172, 0), (.178, .014), (.15, .035), (.09, .062), (.03, .075), (.022, .088), (.042, .104), (.04, .125), (0, .138)], at=(.004, 0, 1.893), R=eul(4, -7, 0), n=12, bone='tampa', paint='metal', tint='#8b9a94', rust=.24, seed=5, res=1.3))
    P.append(lathe('tampav', [(.170, .001), (.09, .016), (0, .02)], at=(.004, 0, 1.893), R=eul(4, -7, 0), n=12, bone='tampa', paint='metal', tint='#4a4038', rust=.48, seed=6, res=.8, inside=True))
    # caldo em brasa: aparece quando a tampa abre
    P.append(lathe('caldo', [(.182, 0), (.11, .004), (0, .006)], at=(0, 0, 1.862), n=12, bone=H, paint='glowp', a='#c42804', b='#ffb84a', r=1., glow=.9, res=.8))
    P.append(loft('bico', [((0, -.2, 1.655), .078, .088), ((0, -.285, 1.672), .062, .07), ((.004, -.352, 1.735), .046, .05), ((.008, -.385, 1.81), .036, .038), ((.01, -.425, 1.868), .032, .036), ((.012, -.452, 1.885), .044, .034), ((.012, -.446, 1.882), .02, .016), ((.01, -.42, 1.86), 0, 0)],
                  n=8, bone=H, paint='metal', tint='#8b9a94', rust=.27, seed=8, front=(0, 0, -1), res=1.5, angle=60))
    # alça: arco de um lado ao outro, punho de madeira no topo
    arc = lambda a, r=.268: (math.sin(rad(a)) * r, .01, 1.835 + math.cos(rad(a)) * .335)
    for s in (-1, 1): P.append(loft('alca' + 'RL'[s > 0], [(arc(s * a), .013, .02) for a in (100, 78, 56, 34, 20)], n=5, bone=H, paint='metal', tint='#5a5f63', rust=.42, seed=9, res=1.2))
    P.append(loft('punho', [(arc(a), r, r) for a, r in ((-24, .02), (-20, .03), (0, .034), (20, .03), (24, .02))], n=7, bone=H, paint='wood', col='#6b3f22', front=(0, -1, 0), res=1.2))
    for s in (-1, 1): P.append(lathe('pino' + 'RL'[s > 0], [(.03, -.01), (.03, .015), (.016, .028), (0, .03)], at=(s * .252, .005, 1.77), R=eul(0, s * 90, 0), n=7, bone=H, paint='metal', tint='#4a4f55', rust=.36))
    # gola escura
    P.append(loft('pescoco', [((0, .01, 1.44), .15, .13), ((0, 0, 1.53), .125, .12), ((0, 0, 1.6), .12, .115)], n=10, bone='chest', paint='leather', col='#20242c'))
    P.append(loft('torso', [((0, .01, .9), .215, .155), ((0, .01, 1.02), .195, .145), ((0, .0, 1.15), .275, .205), ((0, -.012, 1.29), .345, .245), ((0, -.005, 1.42), .325, .225), ((0, .01, 1.51), .19, .15)], n=12, bone=['hips', {'hips': .5, 'chest': .5}, 'chest', 'chest', 'chest', 'chest'], paint='torso', res=1.15))
    P.append(loft('cinto', [((0, .01, .925), .232, .172), ((0, .01, .985), .222, .165)], n=12, bone='hips', paint='leather', col='#3a2418', riv=([i / 14 for i in range(14)], [.5], .012)))
    P.append(plate('fivela', [(-.05, -.04), (.05, -.04), (.055, .04), (-.055, .04)], .02, at=(0, -.172, .955), bone='hips', paint='metal', tint='#b08a4a', rust=.18))
    P.append(loft('saia', [((0, .01, .64), .25, .2), ((0, .01, .8), .225, .175), ((0, .01, .93), .2, .15)], n=12, bone=[{'thigh.R': .34, 'thigh.L': .34, 'hips': .32}, 'hips', 'hips'], paint='cloth', col='#3c4a63', folds=7, two=True))
    # escarcela de colheres penduradas
    sp = [(-.013, .0), (.013, .0), (.012, -.13), (.03, -.165), (.05, -.22), (.045, -.285), (0, -.325), (-.045, -.285), (-.05, -.22), (-.03, -.165), (-.012, -.13)]
    for i, a in enumerate((-155, -115, -78, -44, -13, 17, 47, 80, 118, 158)):
        x, y = math.sin(rad(a)), -math.cos(rad(a)); side = '.R' if x < 0 else '.L'; k = 1 + .12 * math.sin(i * 2.3)
        P.append(plate(f'colher{i}', [(p * 1.12, q * k) for p, q in sp], .012, at=(x * .236, y * .182 + .01, .93), R=eul(0, 0, a) @ eul(-9 - 3 * math.sin(i * 1.7), 5 * math.sin(i * 3.1), 0), bone=PENCA[i], paint='spoonp', bend=lambda p: V(p[0], p[1] - .05 * max(0, -.15 - p[2]) * (1 - (p[0] / .055) ** 2), p[2])))
    for s, k in (('.R', -1), ('.L', 1)):
        A = (k * .285, 0, 1.4)
        P.append(loft('ombreira' + s, [((k * .455, .0, 1.25), .155, .19, (k * .45, 0, 1)), ((k * .435, 0, 1.33), .165, .2, (k * .4, 0, 1)), ((k * .40, 0, 1.44), .15, .18, (k * .4, 0, 1)), ((k * .355, 0, 1.53), .095, .12, (k * .4, 0, 1)), ((k * .33, 0, 1.56), 0, 0)], n=10, bone={'arm' + s: .55, 'chest': .45}, paint='pauldron', res=1.1, two=False))
    eR, wR, eL, wL = (-.5, .02, 1.1), (-.48, -.24, 1.0), (.51, -.02, 1.1), (.44, -.27, .99)
    for s, e, w, k in (('.R', eR, wR, -1), ('.L', eL, wL, 1)):
        S = V(k * .39, 0, 1.4); E = V(*e); W = V(*w)
        P.append(loft('braco' + s, [(S, .09, .095), (S * .5 + E * .5, .092, .096), (E, .072, .076)], n=8, bone='arm' + s, paint='cloth', col='#39465c', folds=3, amp=.02, fray=False))
        P.append(loft('cotovelo' + s, [(E + V(k * .02, .035, .055), .05, .05), (E + V(k * .025, .035, .0), .085, .085), (E + V(k * .02, .03, -.055), .05, .05)], n=8, bone='fore' + s, paint='metal', tint='#76877f', rust=.33, seed=41))
        P.append(loft('antebraco' + s, [(E, .072, .072), (E * .55 + W * .45, .088, .09), (E * .12 + W * .88, .07, .072), (W, .094, .096)], n=8, bone='fore' + s, paint='metal', tint='#6f8279', rust=.30, seed=43, lam=[0, .3, .62, 1.], riv=([.2, .5, .8], [.12, .45], .01)))
    # concha na mão direita
    P += hand('R', (-.485, -.25, .995), (.06, -1, -.12), (.25, .1, -1), 'hand.R', 'leather', 1.35, curl=(78, 95), col='#33302e')
    top = V(-.56, -.60, 1.80); g = V(-.46, -.365, .965); d = (top - g) / np.linalg.norm(top - g); bot = g - d * .5
    P.append(loft('cabo', [(bot, .0, .0), (bot + d * .01, .022, .022), (g - d * .1, .02, .02), (g + d * .35, .019, .019), (top - d * .08, .023, .023), (top, .03, .03)], n=6, bone='hand.R', paint='metal', tint='#5b6468', rust=.30, seed=51))
    f = V(.35, -.93, .1); f -= d * f.dot(d); f /= np.linalg.norm(f)
    c0 = top + d * .1
    P.append(loft('concha', [(c0 - f * .13, 0, 0), (c0 - f * .118, .07, .07, f), (c0 - f * .08, .128, .128, f), (c0 - f * .02, .165, .165, f), (c0 + f * .035, .178, .178, f), (c0 + f * .04, .16, .16, f), (c0 - f * .02, .135, .135, f), (c0 - f * .07, .08, .08, f), (c0 - f * .085, 0, 0)], n=12, bone='hand.R', paint='metal', tint='#75847f', rust=.30, seed=53, dents=2., res=1.1, angle=65, front=tuple(d)))
    # escudo: tampa de panela
    P += hand('L', wL, (-.55, -.75, -.05), (-.6, .5, -.2), 'hand.L', 'leather', 1.3, curl=(80, 95), col='#33302e')
    P.append(lathe('escudo', [(.355, 0), (.362, .018), (.345, .032), (.31, .034), (.25, .07), (.13, .098), (.045, .106), (.035, .125), (.06, .15), (.055, .175), (0, .19)], at=(.50, -.37, .93), R=Matrix(eul(0, 0, 24)) @ Matrix(eul(80, 0, 0)), n=14, bone='hand.L', paint='potlid', res=1.05))
    P.append(lathe('verso', [(.355, 0), (.2, .03), (0, .04)], at=(.50, -.37, .93), R=Matrix(eul(0, 0, 24)) @ Matrix(eul(80, 0, 0)), n=14, bone='hand.L', paint='metal', tint='#4c5a5a', rust=.42, res=.6, inside=True))
    for s, k in (('.R', -1), ('.L', 1)):
        x = k * .125
        P.append(loft('coxa' + s, [((x * 1.12, -.005, .46), .078, .085), ((x * 1.08, 0, .66), .1, .11), ((x, 0, .9), .11, .12)], n=8, bone='thigh' + s, paint='cloth', col='#39465c', folds=3, amp=.02, fray=False))
        P.append(loft('joelho' + s, [((x * 1.15, -.04, .43), .06, .06), ((x * 1.15, -.05, .49), .088, .085), ((x * 1.12, -.03, .56), .06, .07)], n=8, bone='shin' + s, paint='metal', tint='#76877f', rust=.33, seed=61))
        P.append(loft('greva' + s, [((x * 1.2, .03, .07), .078, .085), ((x * 1.2, .025, .2), .078, .085), ((x * 1.18, .01, .34), .098, .105), ((x * 1.14, 0, .47), .084, .09)], n=8, bone='shin' + s, paint='metal', tint='#6c7f77', rust=.36, seed=63, lam=[0, .3, 1.], riv=([.25, .5, .75], [.2, .5], .01)))
        P.append(loft('bota' + s, [((x * 1.3, -.25, .035), 0, 0), ((x * 1.3, -.235, .04), .045, .032, (0, 1, 0)), ((x * 1.28, -.16, .052), .078, .05, (0, 1, 0)), ((x * 1.24, -.04, .07), .08, .07, (0, 1, 0)), ((x * 1.2, .08, .06), .07, .06, (0, 1, 0)), ((x * 1.2, .11, .05), 0, 0)], n=8, bone='foot' + s, paint='metal', tint='#66807c', rust=.39, seed=65, front=(0, 0, 1), lam=[0, .35, .6, 1.]))
    for p in P:
        if set(p.bones[0]) <= {'head', 'tampa'}: p.v = (p.v - V(0, 0, 1.58)) * 1.06 + V(0, -.01, 1.53)
    P += cara_lata()
    return P

bones = humanoid(hip=.92, chest=1.12, neck=1.52, head=1.58, sh=(.39, 0, 1.4), el=(.5, .02, 1.1), wr=(.48, -.24, 1.0), elL=(.51, -.02, 1.1), wrL=(.44, -.27, .99), legx=.13,
    extra=[('bocal', 'head', (0, -.01, 1.70), (0, -.25, 1.66)), ('sobr.R', 'head', (-.125, -.235, 1.80), (-.125, -.33, 1.80)), ('sobr.L', 'head', (.125, -.235, 1.80), (.125, -.33, 1.80)), ('tampa', 'head', (0, .15, 1.866), (0, .15, 2.0)), ('pencaF', 'hips', (0, -.17, .93), (0, -.19, .66)), ('pencaT', 'hips', (0, .19, .93), (0, .21, .66)), ('pencaR', 'hips', (-.22, .01, .93), (-.25, .01, .66)), ('pencaL', 'hips', (.22, .01, .93), (.25, .01, .66))])

# ------------------------------------------------------------------ clipes. Os tempos de hits e avanco são os mesmos de web/inimigos/chaleira.js: mudou aqui, mude lá.
E = Esq(bones); S = lambda t, p=0.: math.sin(2 * math.pi * (t + p))
_n = lambda v: V(*v) / np.linalg.norm(V(*v)); EIXO = {'R': tuple(_n((-.10, -.235, .835))), 'L': (.40, -.90, .174)}; CIMA = {'R': (.35, -.93, .1), 'L': (0, 0, 1)}
R0 = dict(mR=(-.46, -.16, 1.10), dR=(-.20, -.30, .93), uR=(.25, -.95, -.25), cR=(-.55, .75, -.5)); L0 = dict(mL=(.30, -.44, 1.17), dL=(.22, -.96, .10), uL=(0, 0, 1), cL=(.75, .35, -.6))
def P(h=(4, 0, -14), c=(5, 0, -10), cab=(4, 0, 0), t=0., esp=(0, 0, 0), **k):
    """pose completa. h quadril, c peito, cab cabeça no mundo, t tampa aberta em graus, mR/dR/uR = pulso, direção do cabo e boca da concha, mL/dL/uL = pulso, frente e cima do escudo"""
    return {'hips': h, 'chest': c, 'cab': cab, 'tampa': (-t, 0, 0), 'esp': esp, **R0, **L0, **k}
AV = {  # [t0, t1, metros, graus]
    'concha': [(.12, .44, .30, 180), (.74, .94, 1.15)], 'varrida': [(.14, .50, .20, 180), (.70, .92, .95)], 'jato': [(1.02, 1.80, .30, 180)], 'investida': [(.30, .80, .35, 180), (.98, 1.72, 6.2)],
    'bicada': [(.08, .36, .18, 180), (.42, .56, .55)], 'cutucada': [(.08, .32, .18, 180), (.38, .50, .85)], 'trinca': [(.10, .42, .20, 180), (.70, .86, .75), (1.12, 1.32, .65), (1.72, 2.04, 1.05)], 'ferve': []}
GR, GL = (-.05, .13), (.02, -.15)                      # pés da guarda: esquerdo à frente
def soma2(a, d): return (a[0], a[1] - d)
def golpe(nome, dur, ks, R=(), L=(), extra=None, fps=30, cab=.0, **m):
    """R/L = passos [(t, avanço acumulado em metros, x, y, giro, altura, ponta)] relativos à guarda; fecha na guarda somada ao avanço total"""
    av = [(*q, 0)[:4] for q in AV.get(nome, [])]; f = chaves(ks); f = mais(f, extra) if extra else f; f = maos(E, f, EIXO, CIMA)
    pe = lambda base, l: [(0, base, 0)] + [(q[0], (base[0] + (q[2] if len(q) > 2 else 0), base[1] - q[1] + (q[3] if len(q) > 3 else 0)), *q[4:7]) if len(q) > 4 else (q[0], (base[0] + (q[2] if len(q) > 2 else 0), base[1] - q[1] + (q[3] if len(q) > 3 else 0)), 0) for q in l]
    return (dur, 0, pisa(E, f, {'foot.R': pe(GR, R), 'foot.L': pe(GL, L)}, av), {'fps': fps, **m})
def fica(dur, ks, laco=1, extra=None, pr=GR, pl=GL, R=None, L=None, fps=16, **m):
    f = chaves(ks, bool(laco)) if len(ks) > 1 else lambda t: (dict(ks[0][1]), (0, 0, 0)); f = mais(f, extra) if extra else f; return (dur, laco, pisa(E, maos(E, f, EIXO, CIMA), {'foot.R': R or [(0, pr, 0)], 'foot.L': L or [(0, pl, 0)]}), {'fps': fps, **m})
def tampinha(dur, n=2, amp=5., seed=0):
    """tampa: suspiros de vapor de tempos em tempos (fecha em laço)"""
    r = np.random.default_rng(seed); q = [(r.random() * dur, r.uniform(.6, 1.)) for _ in range(n)]
    def h(t): v = 0.; return -amp * sum(a * max(0., 1 - ((t - c) % dur) / .5) * abs(math.sin(((t - c) % dur) * 26)) for c, a in q)
    return h

# ---- parado em guarda: gingado de espadachim antigo, a concha faz oito, a tampa solta suspiros
def _idle():
    d = 2.8; tp = tampinha(d, 2, 7, 1); w = lambda t, p=0.: S(t / d, p)
    def ex(t): b = w(t); return {'hips': (0, 1.5 * w(t, .1), 2 * b), 'chest': (1.6 * S(2 * t / d, .1), 0, 2.4 * w(t, .05)), 'cab': (-1.2 * S(2 * t / d), 3 * w(t, .2), 2 * w(t, .3)), 'tampa': (tp(t), 0, 0), 'mR': (.025 * w(t, .1), -.02 * b, .022 * S(2 * t / d, .2)), 'dR': (.13 * w(t, .15), -.10 * S(2 * t / d, .1), 0), 'mL': (0, -.018 * w(t, .35), .016 * S(2 * t / d, .3)), 'dL': (.04 * w(t, .4), 0, .05 * w(t, .2))}, (.028 * w(t, .1), .012 * S(2 * t / d), -.035 + .012 * S(2 * t / d, .1))
    return fica(d, [(0, P())], 1, ex)
idle = _idle()
# ---- guarda fechada: agachado atrás da tampa de panela, só os olhos de fora; de vez em quando a própria tampa sobe para espiar
GF = P((8, 0, -20), (12, 0, -12), (12, 0, 0), mL=(.12, -.40, 1.46), dL=(.06, -.93, .36), cL=(.9, .1, -.4), mR=(-.44, .06, 1.02), dR=(-.35, .25, .9))
guarda = fica(1.6, [(0, GF, (0, .02, -.13)), (.5, {**GF, 'cab': (6, 8, -10), 'tampa': (-14, 0, 0)}, (0, .02, -.105)), (.95, {**GF, 'cab': (8, -8, 10)}, (.01, .02, -.12)), (1.6, GF, (0, .02, -.13))], 1)

# ---- CONCHA: ergue a concha até o céu na ponta dos pés, despenca e crava no chão; dá dois puxões para soltar
def _concha():
    alto = dict(mR=(-.30, .02, 1.92), dR=(.10, .42, .90), uR=(0, -.9, .42), cR=(-.9, -.2, .2), mL=(.52, -.22, 1.05), dL=(.75, -.62, .2)); top = P((-6, 0, -20), (-14, 0, -24), (-6, 0, 0), 4, **alto)
    top2 = P((-8, 0, -22), (-17, 0, -28), (-4, 0, 0), 0, **{**alto, 'dR': (.12, .62, .74), 'mR': (-.28, .07, 1.90)})
    ch = dict(esp=(1, 1, 0), mR=(-.12, -.66, .80), dR=(.10, -.80, -.62), uR=(.05, -.60, .78), cR=(-.7, .2, .4), mL=(.62, .02, 1.02), dL=(.92, -.05, .35)); bate = P((22, 0, 6), (34, 0, 16), (18, 0, 0), 26, **ch); preso = P((18, 0, 4), (26, 0, 10), (28, 0, -4), 0, **ch)
    pux = P((2, 0, -4), (10, 0, -6), (20, 0, 4), 10, **{**ch, 'mR': (-.12, -.64, .84), 'mL': (.50, -.30, 1.0), 'dL': (.6, -.8, .1)}); solta = P((-10, 0, -18), (-16, 0, -22), (-14, 0, 0), 30, mR=(-.40, -.22, 1.50), dR=(-.10, -.10, 1.), mL=(.58, -.10, 1.25), dL=(.8, -.6, .2))
    return golpe('concha', 2.6, [(0, P(), (0, 0, -.03)), (.20, P((10, 0, -8), (14, 0, 6), (6, 0, 0), mR=(-.40, -.36, .98), dR=(-.05, -.75, .66)), (0, -.02, -.12), 'freia'), (.60, top, (0, .06, .035), 'freia'), (.80, top2, (0, .08, .045), 'linear'), (.93, bate, (0, -.18, -.27), 'acel'), (1.03, bate, (0, -.18, -.28), 'linear'), (1.20, preso, (0, -.10, -.20), 'freia'), (1.36, pux, (0, .16, -.14), 'freia'), (1.50, preso, (0, -.08, -.19), 'suave'), (1.68, pux, (0, .20, -.15), 'freia'), (1.76, pux, (0, .22, -.15), 'linear'), (1.94, solta, (0, .14, .0), 'freia'), (2.24, P((4, 0, -8), (8, 0, -6), (8, 0, 0), 4), (0, .02, -.06)), (2.6, P(), (0, 0, -.03))],
        L=[(.10, 0), (.34, -.30), (.72, -.30), (.92, 1.05, 0, 0, 0), (1.82, 1.05), (2.12, .85)], R=[(.14, 0), (.42, -.30), (.78, -.30), (1.0, .72, 0, 0, 0), (1.74, .72), (1.92, .55), (2.10, .55), (2.34, .85)], ev=[[.93, 'chao'], [1.76, 'solta']])
# ---- VARRIDA: torce o corpo, some com a tampa de panela atrás da cintura e varre de lado a lado, deitada como um disco
def _varrida():
    arma = P((10, 0, 26), (12, 0, 40), (6, 0, 0), 0, mL=(.62, .20, 1.02), dL=(.25, .30, .92), uL=(.9, -.3, 0), cL=(.6, .8, -.1), mR=(-.24, -.50, 1.16), dR=(.12, -.97, .18), uR=(0, .2, .98)); arma2 = {**arma, 'chest': (13, 0, 46), 'mL': (.58, .26, 1.0)}
    meio = P((10, 0, 0), (12, 0, 0), (6, 0, 0), 8, esp=(1, 1, 0), mL=(.12, -.62, 1.36), dL=(.02, -.30, .95), uL=(.3, -.95, 0), cL=(.8, -.2, .2), mR=(-.60, .10, 1.20), dR=(-.8, .4, .5)); fim_ = P((8, 0, -30), (8, 0, -44), (6, 0, 6), 14, mL=(-.10, -.52, 1.42), dL=(-.30, -.16, .94), uL=(-.9, -.4, 0), cL=(.6, -.5, .3), mR=(-.66, .06, 1.14), dR=(-.75, .55, .4))
    return golpe('varrida', 2.0, [(0, P(), (0, 0, -.03)), (.44, arma, (.05, .06, -.16), 'freia'), (.72, arma2, (.07, .09, -.18), 'linear'), (.88, meio, (0, -.10, -.14), 'acel'), (.98, fim_, (-.06, -.06, -.10), 'linear'), (1.22, {**fim_, 'chest': (4, 0, -52), 'cab': (4, 10, -14)}, (-.09, 0, -.06), 'freia'), (1.6, P((6, 0, -8), (9, 0, -4), (10, 0, 0), 0), (0, .01, -.08)), (2.0, P(), (0, 0, -.03))],
        L=[(.12, 0), (.36, -.24, .05), (.70, -.24, .05), (.86, .82, -.06, 0, -12), (1.35, .82, -.06, 0, -12), (1.62, .75)], R=[(.20, 0), (.46, -.18, 0, 0, 12), (.76, -.18, 0, 0, 12), (.98, .80, .04, .04, -16), (1.5, .80, .04, .04, -16), (1.8, .75)])
# ---- JATO: enche o peito de vapor até quase estourar, dobra o corpo e sopra pelo bico, girando a cabeça
def _jato():
    enche = P((-6, 0, 0), (-16, 0, 0), (-30, 0, 0), 0, mR=(-.74, .06, 1.42), dR=(-.55, .10, .83), uR=(0, -1, 0), cR=(-.5, .7, -.4), mL=(.70, -.02, 1.36), dL=(.75, -.62, .1), cL=(.6, .7, -.4)); cheio = {**enche, 'chest': (-20, 0, 0), 'cab': (-36, 0, 0)}
    b = dict(mR=(-.62, .18, 1.12), dR=(-.55, .75, .35), uR=(0, .4, .9), mL=(.60, .10, 1.10), dL=(.95, .05, .2)); sopra = lambda g: P((16, 0, -4), (26, 0, g * .45), (47, 0, g), 9, **b); murcha = P((10, 0, -6), (26, 0, 4), (34, 8, 6), 46, mR=(-.40, -.22, .92), dR=(-.25, -.70, -.62), uR=(0, -.6, .8), mL=(.42, -.24, .92), dL=(.75, -.55, -.3))
    tr = lambda t: sm(.3, .95, t) * (t < 1.0) * 1.6 + (1.03 < t < 1.74) * .9
    ex = lambda t: ({'chest': (tr(t) * S(t * 13), tr(t) * S(t * 11, .3), 0), 'cab': (tr(t) * S(t * 15, .1), tr(t) * 1.3 * S(t * 12, .4), 0), 'tampa': (-5 * abs(S(t * 9)) * tr(t), 0, 0), 'mR': (.006 * tr(t) * S(t * 14), 0, .008 * tr(t) * S(t * 12, .2)), 'mL': (.006 * tr(t) * S(t * 13, .5), 0, .008 * tr(t) * S(t * 11, .7))}, (0, 0, 0))
    return golpe('jato', 3.0, [(0, P(), (0, 0, -.03)), (.22, P((8, 0, -6), (16, 0, 0), (18, 0, 0), 10, mR=(-.40, -.30, 1.0), mL=(.36, -.36, 1.0)), (0, -.02, -.10), 'freia'), (.80, enche, (0, .07, .02), 'freia'), (.96, cheio, (0, .08, .03), 'linear'), (1.07, sopra(-15), (0, -.10, -.14), 'acel'), (1.40, sopra(2), (0, -.06, -.13), 'linear'), (1.74, sopra(17), (0, -.03, -.12), 'linear'), (1.98, murcha, (0, -.02, -.12), 'freia'), (2.25, {**murcha, 'chest': (20, 0, 4), 'cab': (26, -6, -4), 'tampa': (-30, 0, 0)}, (0, -.01, -.09)), (2.48, {**murcha, 'tampa': (-44, 0, 0)}, (0, -.01, -.115)), (3.0, P(), (0, 0, -.03))], extra=ex,
        L=[(1.0, 0), (1.06, .12, 0, 0, -6), (1.5, .12, 0, 0, -6), (1.7, -.18), (2.0, -.18), (2.3, -.30)], R=[(1.1, 0), (1.32, -.20, -.04, 0, 14), (2.2, -.20, -.04, 0, 14), (2.5, -.30)])
# ---- INVESTIDA: cisca o chão como touro, tampa de panela na cara, dispara de lança e derrapa
def _investida():
    t0, t1 = .98, 1.72; tot = 6.2; r = -.35; mira_ = P((18, 0, -22), (24, 0, -14), (12, 0, 0), 0, mL=(.12, -.34, 1.60), dL=(.05, -.76, .65), cL=(.9, -.1, -.2), mR=(-.56, .20, 1.16), dR=(-.12, -.92, .12), uR=(0, .1, .99), cR=(-.6, .7, .2)); corre_ = P((24, 0, -14), (26, 0, -8), (14, 0, 0), 16, mL=(.08, -.34, 1.62), dL=(.02, -.72, .70), cL=(.9, -.1, -.2), mR=(-.50, .02, 1.14), dR=(.02, -.99, .08), uR=(0, .1, .99), cR=(-.6, .7, .2))
    freia_ = P((-16, 0, -10), (-10, 0, 0), (-6, 0, 0), 38, mR=(-.72, .02, 1.40), dR=(-.75, .1, .6), mL=(.66, -.12, 1.40), dL=(.6, -.6, .5)); tonto = P((6, 6, 8), (12, 6, 10), (16, 16, 24), 14, mR=(-.46, -.22, .92), dR=(-.3, -.75, -.55), uR=(0, -.6, .8), mL=(.52, -.20, .96), dL=(.85, -.4, -.1)); tonto2 = {**tonto, 'hips': (4, -6, -8), 'chest': (12, -7, -10), 'cab': (14, -16, -22)}
    n = 5; T = (t1 - t0) / n; Lk, Rk = [(.96, r)], [(.94, r)]; x = lambda t: r + tot * min(1, max(0, (t - t0) / (t1 - t0)))
    for i in range(n):          # passadas largas: cada pé fica parado um tempo e voa no seguinte, sempre à frente do quadril
        a, b = t0 + i * T, t0 + (i + 1) * T; alvo = min(r + tot, x(b) + (.42 if i < n - 1 else .10)); (Rk if i % 2 == 0 else Lk).extend([(a, (Rk if i % 2 == 0 else Lk)[-1][1]), (b, alvo)])
    fim = r + tot; cisca = [(.16, 0), (.30, -.42), (.34, -.42), (.46, -.02, 0, 0, 0, .10), (.58, -.62), (.62, -.62), (.74, -.10, 0, 0, 0, .10), (.88, -.72)]
    ex = lambda t: ({'hips': (0, 0, 5 * S((t - t0) / (2 * T)) * (t0 < t < t1)), 'tampa': (-10 * abs(S(t * 7)) * (t0 < t < t1 + .1), 0, 0)}, (0, 0, .05 * abs(S((t - t0) / (2 * T))) * (t0 < t < t1)))
    return golpe('investida', 2.9, [(0, P(), (0, 0, -.03)), (.30, mira_, (0, .04, -.16), 'freia'), (.44, {**mira_, 'chest': (30, 0, -12)}, (0, .02, -.18)), (.60, mira_, (0, .06, -.16)), (.74, {**mira_, 'chest': (30, 0, -12)}, (0, .03, -.19)), (.94, {**mira_, 'hips': (14, 0, -28), 'chest': (20, 0, -20)}, (0, .13, -.20), 'freia'), (1.06, corre_, (0, -.10, -.13), 'acel'), (1.70, corre_, (0, -.10, -.13), 'linear'), (1.90, freia_, (0, .16, -.10), 'freia'), (2.08, {**freia_, 'hips': (-6, 0, -6)}, (0, .08, -.06)), (2.26, tonto, (.03, 0, -.07)), (2.46, tonto2, (-.04, 0, -.08)), (2.64, {**tonto, 'cab': (12, 8, 12)}, (.02, 0, -.06)), (2.9, P(), (0, 0, -.03))], extra=ex,
        L=Lk + [(t1 + .02, Lk[-1][1]), (t1 + .14, fim + .30, 0, 0, 0, 0, -8), (2.20, fim + .30), (2.40, fim, .04), (2.7, fim)], R=cisca + Rk + [(t1 + .1, Rk[-1][1]), (t1 + .24, fim + .12), (2.5, fim + .12), (2.72, fim)])
# ---- BICADA: empina o corpo para trás e martela com o bico; a pancada dói nele também
def _bicada():
    arma = P((-10, 0, -8), (-18, 0, -8), (-34, 0, 0), 26, mR=(-.70, .16, 1.10), dR=(-.55, .65, .5), mL=(.68, .10, 1.10), dL=(.95, -.1, .2)); bica = P((24, 0, -4), (30, 0, 2), (38, 0, 0), 0, mR=(-.66, .24, 1.22), dR=(-.45, .85, .2), mL=(.62, .22, 1.22), dL=(.9, .4, .1)); ai = P((4, 0, -6), (2, 0, -4), (-10, 14, 12), 40, mR=(-.46, -.18, 1.12), mL=(.20, -.42, 1.40), dL=(.1, -.8, .55))
    return golpe('bicada', 1.6, [(0, P(), (0, 0, -.03)), (.34, arma, (0, .10, -.05), 'freia'), (.44, {**arma, 'cab': (-38, 0, 0)}, (0, .12, -.05), 'linear'), (.55, bica, (0, -.20, -.12), 'acel'), (.64, bica, (0, -.20, -.12), 'linear'), (.86, ai, (0, .06, -.02), 'freia'), (1.04, {**ai, 'cab': (4, -14, -14), 'tampa': (-8, 0, 0)}, (.01, .05, -.03)), (1.22, {**ai, 'cab': (2, 10, 10), 'tampa': (-20, 0, 0)}, (0, .04, -.03)), (1.6, P(), (0, 0, -.03))], L=[(.06, 0), (.28, -.10), (.42, -.10), (.54, .48), (.9, .48), (1.1, .37)], R=[(.12, 0), (.32, -.18), (.52, -.18), (.72, .37)])
# ---- CUTUCADA: concha de florete, uma estocada seca saindo de trás da tampa
def _cutucada():
    arma = P((6, 0, -28), (6, 0, -26), (4, 0, 0), 0, mR=(-.50, .26, 1.16), dR=(.02, -.99, .10), uR=(0, .1, .99), cR=(-.5, .8, .2), mL=(.24, -.46, 1.18), dL=(.1, -.98, .1)); vai = P((14, 0, 10), (16, 0, 24), (6, 0, 0), 10, esp=(1, 1, 0), mR=(-.14, -.70, 1.38), dR=(.08, -.99, .04), uR=(0, .0, 1), cR=(-.8, 0, -.2), mL=(.62, .16, 1.10), dL=(.95, .2, .1))
    return golpe('cutucada', 1.2, [(0, P(), (0, 0, -.03)), (.30, arma, (0, .10, -.11), 'freia'), (.40, arma, (0, .12, -.12), 'linear'), (.49, vai, (0, -.20, -.18), 'acel'), (.58, vai, (0, -.21, -.18), 'linear'), (.82, P((8, 0, -2), (8, 0, 2), (6, 0, 0), 4, mR=(-.36, -.34, 1.16), dR=(-.1, -.8, .55)), (0, -.04, -.08)), (1.2, P(), (0, 0, -.03))], L=[(.05, 0), (.28, -.18), (.36, -.18), (.48, .95), (.70, .95), (.92, .67)], R=[(.12, 0), (.32, -.18), (.56, -.18), (.76, .67)])
# ---- TRINCA (fervendo): concha na horizontal, soco de tampa, salto com a concha nas duas alturas
def _trinca():
    a1 = P((6, 0, -34), (6, 0, -46), (4, 0, 0), 12, mR=(-.72, .16, 1.42), dR=(-.55, .80, .15), uR=(-.4, -.8, .2), cR=(-.5, .3, .8), mL=(.10, -.46, 1.14), dL=(.05, -.98, .1)); v1 = P((8, 0, 6), (8, 0, 10), (6, 0, 0), 20, esp=(1, 1, 0), mR=(-.20, -.64, 1.36), dR=(.05, -.99, .04), uR=(.98, 0, .1), cR=(-.8, -.1, .3), mL=(.60, .02, 1.05), dL=(.9, -.3, .1)); f1 = P((8, 0, 30), (8, 0, 44), (6, 0, 0), 6, mR=(.02, -.50, 1.32), dR=(.92, -.30, .1), uR=(.3, .9, .1), cR=(-.7, -.5, 0), mL=(.62, .22, 1.10), dL=(.6, -.7, .2))
    v2 = P((14, 0, -18), (14, 0, -34), (8, 0, 0), 24, esp=(1, 1, 0), mL=(.10, -.62, 1.42), dL=(0, -.99, .08), mR=(-.60, .20, 1.24), dR=(-.55, .6, .55), cR=(-.7, .5, .3)); a3 = P((-4, 0, -8), (-16, 0, -10), (4, 0, 0), 34, mR=(-.24, .04, 1.92), dR=(.12, .55, .82), uR=(0, -.8, .55), cR=(-.9, -.2, .2), mL=(.52, -.16, 1.62), dL=(.6, -.5, .6)); b3 = P((26, 0, 2), (36, 0, 10), (18, 0, 0), 44, esp=(1, 1, 0), mR=(-.10, -.66, .72), dR=(.08, -.82, -.58), uR=(.05, -.58, .8), cR=(-.7, .2, .4), mL=(.62, .10, .98), dL=(.95, .1, .3))
    ex = lambda t: ({'tampa': (-7 * abs(S(t * 8)), 0, 0), 'chest': (.8 * S(t * 13), .6 * S(t * 11), 0)}, (0, 0, 0))
    return golpe('trinca', 3.2, [(0, P(), (0, 0, -.03)), (.40, a1, (0, .08, -.12), 'freia'), (.70, {**a1, 'chest': (6, 0, -52)}, (0, .10, -.13), 'linear'), (.84, v1, (0, -.10, -.12), 'acel'), (.93, f1, (0, -.10, -.11), 'linear'), (1.12, {**f1, 'chest': (4, 0, 50)}, (0, .02, -.12), 'freia'), (1.30, v2, (0, -.16, -.13), 'acel'), (1.39, v2, (0, -.17, -.13), 'linear'), (1.62, P((16, 0, -10), (18, 0, -8), (4, 0, 0), 0, mR=(-.46, -.10, 1.05), dR=(-.3, -.1, .9)), (0, .06, -.26), 'freia'), (1.86, a3, (0, .0, .42), 'freia'), (1.94, a3, (0, -.02, .40), 'linear'), (2.05, b3, (0, -.18, -.30), 'acel'), (2.16, b3, (0, -.18, -.31), 'linear'), (2.50, P((14, 0, -2), (22, 0, 4), (24, 6, 6), 30, mR=(-.36, -.40, .92), dR=(-.1, -.85, -.35), uR=(0, -.4, .9), mL=(.46, -.26, .96), dL=(.8, -.5, 0)), (0, -.04, -.17)), (2.82, P((8, 0, -8), (12, 0, -4), (12, 0, 0), 10), (0, 0, -.09)), (3.2, P(), (0, 0, -.03))], extra=ex, fps=30,
        L=[(.08, 0), (.34, -.20), (.68, -.20), (.82, .60), (1.14, .60), (1.30, 1.45), (1.66, 1.25), (1.86, 1.75, 0, 0, 0, .52), (2.04, 2.42), (2.6, 2.42), (2.86, 2.25)], R=[(.14, 0), (.40, -.20), (.76, -.20), (.98, .55), (1.22, .55), (1.44, 1.20), (1.66, 1.20), (1.86, 1.62, 0, 0, 0, .55), (2.06, 2.10), (2.7, 2.10), (2.95, 2.25)], ev=[[2.05, 'chao']])
# ---- FERVE: treme inteiro, bate os pés, a tampa pula e o vapor estoura em volta
def _ferve():
    enc = P((14, 0, -4), (28, 0, 0), (24, 0, 0), 6, mR=(-.40, -.30, 1.08), dR=(-.15, -.55, .82), mL=(.36, -.36, 1.10), dL=(.2, -.95, .1)); est = P((-10, 0, 0), (-20, 0, 0), (-26, 0, 0), 78, mR=(-.80, .04, 1.62), dR=(-.55, 0, .83), cR=(-.4, .6, -.6), mL=(.78, -.02, 1.60), dL=(.7, -.6, .35), cL=(.4, .6, -.6)); furia = P((8, 0, -12), (10, 0, -10), (6, 0, 0), 16)
    k = lambda t: 2.6 * sm(.1, 1.4, t) * (t < 1.46) + 1.4 * sm(1.4, 1.5, t) * sm(2.6, 1.9, t); ex = lambda t: ({'hips': (.5 * k(t) * S(t * 12), 0, .6 * k(t) * S(t * 9.5)), 'chest': (k(t) * S(t * 13), .9 * k(t) * S(t * 11, .3), 0), 'cab': (1.4 * k(t) * S(t * 14, .1), 1.8 * k(t) * S(t * 12, .4), 1.2 * k(t) * S(t * 10)), 'tampa': (-7 * k(t) * abs(S(t * 8.5)), 0, 0), 'mR': (0, 0, .010 * k(t) * S(t * 13)), 'mL': (0, 0, .010 * k(t) * S(t * 12, .4))}, (0, 0, .004 * k(t) * S(t * 15)))
    return golpe('ferve', 2.8, [(0, P(), (0, 0, -.03)), (.45, enc, (0, 0, -.14), 'freia'), (1.36, {**enc, 'chest': (34, 0, 0), 'cab': (30, 0, 0)}, (0, 0, -.20), 'linear'), (1.50, est, (0, .02, .04), 'acel'), (2.05, {**est, 'tampa': (-60, 0, 0)}, (0, .02, .02), 'linear'), (2.4, furia, (0, 0, -.08)), (2.8, P(), (0, 0, -.03))], extra=ex,
        L=[(.60, 0), (.72, 0, 0, 0, 0, .14), (.80, 0), (1.10, 0), (1.20, 0, 0, 0, 0, .16), (1.28, 0)], R=[(.84, 0), (.96, 0, 0, 0, 0, .14), (1.04, 0), (1.28, 0), (1.38, 0, 0, 0, 0, .10), (1.46, 0)])

# ---- reações
alerta = golpe('alerta', 2.0, [(0, P((0, 0, 0), (-4, 0, 0), (-4, 0, 0)), (0, 0, 0)), (.45, P((0, 0, -4), (-6, 0, -4), (-8, 0, 0), 4, mR=(-.14, -.44, 1.30), dR=(0, -.06, 1.), uR=(0, -1, 0), cR=(-.9, .1, -.4), mL=(.48, -.20, 1.0), dL=(.7, -.7, .1)), (0, .02, .01), 'freia'), (.90, P((6, 0, -4), (16, 0, -4), (22, 0, 0), 22, mR=(-.14, -.44, 1.30), dR=(0, -.10, .99), uR=(0, -1, 0), cR=(-.9, .1, -.4), mL=(.48, -.20, 1.0), dL=(.7, -.7, .1)), (0, -.01, -.02)), (1.10, P((4, 0, -4), (14, 0, -4), (20, 0, 0), 26, mR=(-.14, -.44, 1.30), dR=(0, -.10, .99), uR=(0, -1, 0), cR=(-.9, .1, -.4), mL=(.48, -.20, 1.0), dL=(.7, -.7, .1)), (0, -.01, -.02)), (1.42, P((4, 0, -16), (2, 0, -20), (0, 0, 0), 0, mR=(-.72, -.20, 1.34), dR=(-.80, -.45, .2), uR=(.4, -.8, 0)), (0, .02, -.04), 'freia'), (2.0, P(), (0, 0, -.03))], fps=24)
dor = golpe('dor', .46, [(0, P(), (0, 0, -.03)), (.09, P((-8, 0, -6), (-18, 0, 8), (-22, 12, 14), 40, mR=(-.60, .02, 1.12), dR=(-.55, .2, .8), mL=(.52, -.24, 1.08), dL=(.7, -.65, .2)), (0, .10, -.04), 'seco'), (.24, P((-3, 0, -10), (-8, 0, 0), (-10, 4, 6), 10, mR=(-.54, -.06, 1.10)), (0, .06, -.05)), (.46, P(), (0, 0, -.03))])
def _aberto():
    b = dict(mR=(-.44, -.16, .88), dR=(-.20, -.40, -.88), uR=(0, -.9, .4), mL=(.48, -.14, .88), dL=(.85, -.45, -.3)); m1 = P((12, 0, -6), (30, 6, 6), (34, 14, 12), 52, **b); m2 = P((12, 0, -12), (32, -7, -10), (36, -14, -12), 38, **b)
    return golpe('aberto', 2.8, [(0, P(), (0, 0, -.03)), (.16, P((-14, 0, -6), (-26, 0, 6), (-30, 0, 10), 80, mR=(-.74, .10, 1.30), dR=(-.75, .4, .5), mL=(.70, .04, 1.32), dL=(.85, -.3, .4)), (0, .18, -.04), 'seco'), (.50, m1, (.02, .06, -.17)), (.95, m2, (-.04, .05, -.20)), (1.42, m1, (.04, .05, -.19)), (1.90, m2, (-.03, .05, -.20)), (2.26, {**m1, 'cab': (22, 4, 4), 'tampa': (-20, 0, 0)}, (.01, .03, -.16)), (2.50, P((2, 0, -10), (2, 0, -8), (-8, 0, 0), 0, mR=(-.52, -.12, 1.2)), (0, .02, -.02)), (2.8, P(), (0, 0, -.03))], L=[(.10, 0), (.30, -.28), (2.3, -.28), (2.55, 0)], fps=24)
def _rende():
    cai = P((-8, 0, 0), (-20, 0, 0), (-20, 0, 8), 70, mR=(-.70, .06, 1.34), dR=(-.7, .3, .6), mL=(.68, 0, 1.30), dL=(.8, -.4, .4)); j = dict(esp=(1, 0, 0), mR=(-.30, -.44, .80), dR=(.05, -.10, .99), uR=(0, -1, 0), cR=(-.9, .1, .2), mL=(.40, -.22, .78), dL=(.55, -.60, .58)); aj = P((6, 0, -6), (12, 0, 4), (14, 0, 0), 20, **j); cur = P((8, 0, -6), (24, 0, 4), (38, 0, 0), 36, **j)
    R = [(0, GR, 0), (.30, GR, 0), (.62, (-.03, .34), 0), (.98, (-.03, .42), 0, .06, 78)]; L = [(0, GL, 0), (.16, GL, 0), (.44, (.03, -.28), 0)]; lk = dict(R=[(0, (-.03, .42), 0, .06, 78)], L=[(0, (.03, -.28), 0)])
    rende = fica(2.6, [(0, P(), (0, 0, -.03)), (.20, cai, (0, .14, -.04), 'seco'), (.55, {**cai, 'cab': (-6, 0, -8), 'tampa': (-30, 0, 0)}, (0, .10, -.12)), (1.00, aj, (0, .02, -.43), 'acel'), (1.14, {**aj, 'chest': (18, 0, 4), 'tampa': (-48, 0, 0)}, (0, .01, -.45)), (1.60, aj, (0, .02, -.43)), (2.2, cur, (0, .0, -.43)), (2.6, cur, (0, .0, -.43))], 0, R=R, L=L, fps=24)
    sol = tampinha(3.6, 2, 9, 4); rendido = fica(3.6, [(0, cur, (0, 0, -.43)), (1.1, {**cur, 'chest': (21, 0, 3), 'cab': (34, 0, 0)}, (0, 0, -.422)), (2.0, {**cur, 'chest': (24, 0, 5), 'cab': (10, 0, 6), 'tampa': (-6, 0, 0)}, (0, 0, -.43)), (2.7, {**cur, 'chest': (22, 0, 4), 'cab': (12, 0, -4), 'tampa': (-10, 0, 0)}, (0, 0, -.425)), (3.6, cur, (0, 0, -.43))], 1, lambda t: ({'tampa': (sol(t), 0, 0)}, (0, 0, 0)), **lk)
    bo = tagarela(3.2, 26, 13); falarende = fica(3.2, [(0, cur, (0, 0, -.43)), (.5, {**cur, 'chest': (14, 0, 6), 'cab': (4, 0, 8)}, (0, 0, -.42), 'freia'), (1.1, {**cur, 'chest': (18, 0, 0), 'cab': (12, 6, -8), 'mL': (.50, -.36, .96), 'dL': (.55, -.75, .3)}, (0, -.01, -.43)), (1.8, {**cur, 'chest': (15, 0, 8), 'cab': (2, -4, 4), 'mL': (.56, -.34, 1.02), 'dL': (.7, -.6, .35)}, (0, 0, -.42)), (2.5, {**cur, 'chest': (22, 0, 4), 'cab': (22, 0, 0)}, (0, 0, -.43)), (3.2, cur, (0, 0, -.43))], 1, lambda t: ({'tampa': (bo(t), 0, 0)}, (0, 0, 0)), **lk)
    ergue = dict(mR=(-.34, -.34, 1.66), dR=(.02, -.10, .99), uR=(0, -1, 0), cR=(-.8, .1, -.3), mL=(.44, -.27, 1.02), dL=(.55, -.8, .1))
    levanta = fica(2.4, [(0, cur, (0, 0, -.43)), (.30, {**cur, 'chest': (30, 0, 4)}, (0, -.03, -.44)), (.85, P((14, 0, 0), (20, 0, 0), (16, 0, 0), 4, **{**j, 'mR': (-.30, -.44, .98)}), (0, -.02, -.12), 'freia'), (1.25, ESPERA, (0, 0, 0)), (1.60, P((0, 0, 0), (-8, 0, -4), (-8, 0, 0), 30, **ergue), (0, 0, .01), 'freia'), (1.95, P((0, 0, 0), (-6, 0, -4), (-4, 0, 0), 8, **ergue), (0, 0, .005)), (2.4, ESPERA, (0, 0, 0))], 0, R=[(0, (-.03, .42), 0, .06, 78), (.40, (-.03, .42), 0, .06, 78), (.80, (0, 0), 0)], L=[(0, (.03, -.28), 0), (.85, (.03, -.28), 0), (1.15, (0, 0), 0)], fps=20)
    return rende, rendido, falarende, levanta

# ---- passadas
def anda_(dur, vel, ks, **kw): d, l, f, m = anda(E, dur, vel, lambda z: chaves(ks, True)(z), **kw); return (d, 1, maos(E, f, EIXO, CIMA), {**m, 'fps': 20})
def cic(h, c, cab, base, z=0., q=.018, giro=7., lat=.02, t=6, mao=.03):
    """tronco da passada: quadril gira com a perna, peito contragira, cabeça estável, concha e escudo atrasados"""
    def f(u):
        a = S(u, .02); b = S(2 * u, .1); return P((h[0] + 1.2 * b, h[1] + 2.5 * S(u, .25), h[2] + giro * a), (c[0] + 1.6 * b, c[1] - 2 * S(u, .25), c[2] - giro * 1.6 * a), (cab[0] - 1.5 * b, cab[1] + 2 * S(u, .3), cab[2] + 2 * a), t * max(0, S(2 * u, .3)), **{**base, **{k: tuple(V(*base.get(k, {**R0, **L0}[k])) + V(*d)) for k, d in (('mR', (0, mao * S(u, -.06), mao * .6 * S(2 * u, .0))), ('mL', (0, -mao * S(u, -.06), mao * .5 * S(2 * u, .1))), ('dR', (.06 * S(u, -.12), .10 * S(2 * u, -.1), 0)))}}), (lat * S(u, .25), 0, z + q * S(2 * u, .1))
    return [(i / 16, *f(i / 16), 'linear') for i in range(17)]
walk = anda_(1.06, 1.25, cic((4, 0, -10), (5, 0, -6), (4, 0, 0), {}, -.03, giro=8.), altura=.12, contato=.60)
corre = anda_(.62, 3.7, cic((16, 0, -8), (16, 0, -4), (6, 0, 0), dict(mR=(-.56, .10, 1.12), dR=(-.35, .55, .75), mL=(.20, -.42, 1.40), dL=(.15, -.86, .50)), -.07, q=.035, giro=12., t=20, mao=.06), altura=.20, contato=.42, ponta=34)
lado = anda_(.86, 1.35, cic((4, 0, -8), (5, 0, -6), (4, 0, 0), {}, -.05, giro=2., lat=.03), desvio=90, altura=.10, contato=.60, ponta=12); ladoE = anda_(.86, 1.35, cic((4, 0, -8), (5, 0, -6), (4, 0, 0), {}, -.05, giro=2., lat=-.03), desvio=-90, altura=.10, contato=.60, ponta=12)
re = anda_(.92, 1.25, cic((0, 0, -10), (2, 0, -8), (4, 0, 0), dict(mL=(.24, -.48, 1.20)), -.05, giro=5.), desvio=180, altura=.09, contato=.60, ponta=14)

# ---- conversa: a tampa é a boca. Orgulhoso, peito para fora, concha no ombro como espada de parada
ESPERA = P((-2, 0, 4), (-6, 0, 2), (-3, 0, 0), 0, mR=(-.50, -.20, 1.06), dR=(-.02, .16, .98), uR=(0, -1, 0), mL=(.50, -.18, 1.00), dL=(.62, -.77, .12))
def tagarela(dur, amp, seed):
    from npcs_comum import boca
    return lambda t: -boca(t, dur, amp, seed, .3)
def conversa(dur, ks, amp=26, seed=1, ex=None, laco=1, **k):
    bo = tagarela(dur, amp, seed) if amp else tampinha(dur, 2, 9, seed)
    def g(t): a, b = ex(t) if ex else ({}, (0, 0, 0)); r = S(t / dur * max(1, round(dur / 2.6))); return soma({'tampa': (bo(t), 0, 0), 'chest': (1.4 * r, 0, 0), 'cab': (-.8 * r + (.05 * bo(t) if amp else 0), 0, 0), 'mR': (0, 0, .008 * r), 'mL': (0, 0, .007 * r)}, a), tuple(V(0, 0, .004 * r) + V(*b))
    return fica(dur, ks, laco, g, pr=(0, 0), pl=(0, 0), fps=20, **k)
E_ = ESPERA; M = lambda b=E_, **k: {**b, **{{'h': 'hips', 'c': 'chest'}.get(a, a): v for a, v in k.items() if a != 't'}, **({'tampa': (-k['t'], 0, 0)} if 't' in k else {})}
toc = dict(mR=(.16, -.52, 1.16), dR=(.62, -.30, .72), uR=(.7, -.6, -.2), cR=(-.9, -.1, -.3), mL=(.40, -.40, 1.08), dL=(-.20, -.96, .1)); toc2 = {**toc, 'mR': (.02, -.50, 1.22), 'dR': (.25, -.45, .86)}
espera = conversa(5.2, [(0, E_), (.9, M(h=(-3, 1, 6), c=(-8, 0, 4), cab=(-6, 0, 10)), (.02, 0, .012)), (1.6, M(h=(-1, -1, 2), c=(-5, 0, -2), cab=(-2, 3, -14)), (-.015, 0, 0)), (2.2, M(c=(-2, 0, 6), cab=(12, 0, -6), **toc2), (0, 0, 0)), (2.42, M(c=(0, 0, 9), cab=(14, 0, -8), t=10, **toc), (0, 0, -.004), 'acel'), (2.62, M(c=(-2, 0, 6), cab=(12, 0, -8), **toc2), (0, 0, 0)), (2.82, M(c=(0, 0, 9), cab=(14, 4, -8), t=12, **toc), (0, 0, -.004), 'acel'), (3.2, M(c=(-3, 0, 5), cab=(8, 8, -4), **toc2), (0, 0, 0)), (4.0, M(c=(-8, 0, 0), cab=(-8, 0, 4), t=6), (0, 0, .008)), (5.2, E_)], 0, 3, ev=[[2.42, 'toque'], [2.82, 'toque']], olha=[[0, .9], [1.8, .9], [2.2, .2], [3.2, .3], [3.9, .9], [5.2, .9]])
_ap = dict(mR=(-.42, -.52, 1.34), dR=(.05, -.55, .83), uR=(.4, -.8, -.4), cR=(-.9, .3, -.2)); _alto = dict(mR=(-.40, -.36, 1.66), dR=(-.12, -.05, .99), uR=(0, -1, 0), cR=(-.9, .2, -.2)); _pe = dict(mL=(.10, -.40, 1.24), dL=(-.05, -.97, .22), cL=(.8, .1, -.5)); _ab = dict(mL=(.72, -.26, 1.20), dL=(.80, -.45, .4))
fala = conversa(3.4, [(0, E_), (.45, M(h=(0, 0, -4), c=(-2, 0, -8), cab=(2, 4, 4), **_ap), (0, -.01, 0), 'freia'), (.85, M(h=(0, 0, -4), c=(4, 0, -4), cab=(8, 0, 2), **{**_ap, 'mR': (-.40, -.56, 1.26), 'dR': (.05, -.75, .65)}), (0, -.02, -.01)), (1.25, M(h=(0, 0, -3), c=(-3, 0, -7), cab=(0, -4, 3), **_ap), (0, -.01, 0)), (1.7, M(h=(0, 0, -2), c=(4, 0, -2), cab=(8, 2, 0), **{**_ap, 'mR': (-.36, -.56, 1.26), 'dR': (.18, -.75, .62)}), (0, -.02, -.01)), (2.4, M(h=(-2, 0, 4), c=(-8, 0, 6), cab=(-7, -5, -4), **_ab), (0, 0, .01)), (3.4, E_)], 30, 2)
fala2 = conversa(3.8, [(0, E_), (.55, M(c=(-10, 0, 0), cab=(-10, 0, 0), **_alto), (0, 0, .014), 'freia'), (1.5, M(c=(-12, 0, -6), cab=(-12, 4, -8), **{**_alto, 'dR': (.10, -.10, .99)}), (.01, 0, .016)), (2.1, M(h=(0, 0, 2), c=(2, 0, 8), cab=(4, 0, 4), **_pe), (0, 0, 0), 'freia'), (2.35, M(h=(0, 0, 2), c=(5, 0, 8), cab=(10, 0, 4), **{**_pe, 'mL': (.10, -.34, 1.22)}), (0, 0, -.006)), (2.6, M(h=(0, 0, 2), c=(1, 0, 8), cab=(4, 0, 4), **_pe), (0, 0, 0)), (3.8, E_)], 26, 7)
fala3 = conversa(3.0, [(0, E_), (.40, M(h=(2, 0, -2), c=(10, 0, 0), cab=(8, 12, 10), **_ab), (0, -.03, -.01), 'freia'), (.95, M(h=(2, 0, -2), c=(12, 0, 4), cab=(10, 14, -6), **{**_ab, 'mL': (.70, -.34, 1.30)}), (.01, -.03, -.012)), (1.45, M(h=(0, 0, 4), c=(-10, 0, 2), cab=(-22, 0, 0)), (0, .03, .01), 'freia'), (1.62, M(h=(0, 0, 4), c=(-7, 0, 2), cab=(-16, 0, 0)), (0, .02, 0)), (1.79, M(h=(0, 0, 4), c=(-10, 0, 2), cab=(-22, 0, 0)), (0, .03, .01)), (1.96, M(h=(0, 0, 4), c=(-7, 0, 2), cab=(-16, 0, 0)), (0, .02, 0)), (3.0, E_)], 40, 5)
# reverência: a tampa cai para a frente e ele a pega com o escudo no susto
_rv = dict(mR=(-.62, .08, 1.06), dR=(-.45, .75, .45), uR=(0, .4, .9), mL=(.12, -.34, 1.18), dL=(-.05, -.92, .38)); reverencia = conversa(3.4, [(0, E_), (.35, M(h=(-3, 0, 0), c=(-10, 0, 0), cab=(-10, 0, 0)), (0, .01, .012)), (1.05, M(h=(26, 0, 0), c=(34, 0, 0), cab=(48, 0, 0), t=10, **_rv), (0, .13, -.03)), (1.45, M(h=(28, 0, 0), c=(36, 0, 0), cab=(54, 0, 0), t=58, **_rv), (0, .14, -.03)), (1.66, M(h=(16, 0, 0), c=(18, 0, 0), cab=(20, 0, 0), t=30, **{**_rv, 'mL': (.06, -.36, 1.66), 'dL': (0, -.75, .65), 'cL': (.9, -.1, 0)}), (0, .06, -.02), 'seco'), (1.95, M(h=(2, 0, 0), c=(0, 0, 0), cab=(-4, 0, 0), t=2, **{**_rv, 'mL': (.08, -.34, 1.78), 'dL': (0, -.35, .93), 'cL': (.9, -.1, 0)}), (0, 0, 0)), (2.35, M(c=(-2, 0, 0), cab=(-4, 0, 14), t=0, **{**_rv, 'mL': (.08, -.34, 1.78), 'dL': (0, -.35, .93), 'cL': (.9, -.1, 0)}), (0, 0, 0)), (3.4, E_)], 0, 9, laco=0, ev=[[1.45, 'tampa'], [1.95, 'tampa']], olha=[[0, .9], [.5, .1], [1.8, .1], [2.2, .3], [3.0, .9]])
# prova o próprio caldo: serve-se do bico na concha, prova, balança a cabeça, aprova
_se = dict(mR=(-.55, -.36, .98), dR=(.55, -.26, .54), uR=(-.5, -.1, .85), cR=(-.7, .5, -.4)); _bebe = dict(mR=(-.56, -.24, 1.24), dR=(.55, .02, .80), uR=(.55, .1, -.5), cR=(-.9, .1, -.1))
prova = conversa(4.2, [(0, E_), (.55, M(c=(-4, 0, 6), cab=(6, 0, 0), **_se), (0, 0, 0)), (.95, M(c=(6, 0, 4), cab=(30, 0, 2), t=12, **_se), (0, .02, -.01)), (1.45, M(c=(8, 0, 4), cab=(34, 0, 2), t=14, **_se), (0, .02, -.012)), (1.95, M(c=(-4, 0, 2), cab=(-8, 0, 0), t=30, **_bebe), (0, 0, .004), 'freia'), (2.35, M(c=(-10, 0, 0), cab=(-26, 0, 0), t=48, **_bebe), (0, .02, .008)), (2.70, M(c=(-2, 0, 0), cab=(4, 0, 12), t=0, **_se), (0, 0, 0)), (2.92, M(c=(-2, 0, 0), cab=(4, 0, -12), t=0, **_se), (0, 0, 0)), (3.14, M(c=(-2, 0, 0), cab=(4, 0, 9), t=0, **_se), (0, 0, 0)), (3.50, M(c=(-8, 0, 0), cab=(8, 0, 0), t=16, **_alto), (0, 0, .012), 'freia'), (4.2, E_)], 0, 11, laco=0, ev=[[1.2, 'serve'], [2.75, 'tampa']], olha=[[0, .9], [.4, .1], [2.8, .2], [3.4, .9]])
_v = anda(E, .84, 1e-5, lambda u: (P((-1, 1.5 * S(u, .25), 3 * S(u)), (-5, 0, -4 * S(u)), (-2, 0, 0), 5 * max(0, S(2 * u, .3)), **{k: ESPERA[k] for k in (*R0, *L0)}), (.022 * S(u, .25), 0, -.004)), altura=.07, ponta=14); vira = (.84, 1, maos(E, _v[2], EIXO, CIMA), {'fps': 20})
rende, rendido, falarende, levanta = _rende()
anims = dict(idle=idle, guarda=guarda, walk=walk, corre=corre, lado=lado, ladoE=ladoE, re=re, alerta=alerta, concha=_concha(), varrida=_varrida(), jato=_jato(), investida=_investida(), bicada=_bicada(), cutucada=_cutucada(), trinca=_trinca(), ferve=_ferve(), dor=dor, aberto=_aberto(), rende=rende, rendido=rendido, falarende=falarende, levanta=levanta, espera=espera, fala=fala, fala2=fala2, fala3=fala3, reverencia=reverencia, prova=prova, vira=vira)
if __name__ == '__main__': build('chaleira', parts(), bones, 512, anims=anims, ao_dist=.18, ao_pow=.85)
