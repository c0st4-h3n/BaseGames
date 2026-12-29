"""Conde Beterraba: vampiro de raiz, folhas no lugar do cabelo, gola alta, florete-espeto e taça."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *; from mats import *
H = 'head'
@painter
def beet(c):
    a, b = rgb('#8f2a55'), rgb('#2c0718'); c.col(b, a * 1.2, sm(.3, .66, c.noise((8, 8, 14), 5, 2))); c.mul(.6 + .8 * c.streak(9, 46, 4, 3)); z, x = c.z, c.x; fr = c.y < .0
    for z0 in (1.98, 1.93, 1.70, 1.665, 1.63, 1.60): d = np.abs(z - z0 - .006 * np.sin(c.u * 31 + z0 * 90)); c.H -= .01 * sm(.012, 0, d); c.dark(sm(.010, .002, d), .55)     # anéis da raiz
    c.over(rgb('#b9698a'), sm(.6, .75, c.noise((26, 26, 60), 4, 8)) * .55)
    for s in (-1, 1):
        e = [(s * .035, 1.80), (s * .15, 1.868), (s * .165, 1.835), (s * .135, 1.79), (s * .07, 1.775)]; d = poly_sd(x, z, e); c.dark(sm(.055, 0, d) * fr, .8); c.over(V(.01, 0, .005), sm(.006, -.003, d) * fr); c.mul(1 + 1.1 * sm(.012, 0, np.abs(d - .016)) * fr * (z > 1.81))
        ck = np.hypot((x - s * .15) * .9, z - 1.725); c.H += .03 * sm(.08, .0, ck) * fr; c.dark(sm(.035, 0, np.abs(poly_sd(x, z, [(s * .05, 1.74), (s * .115, 1.70), (s * .13, 1.65), (s * .125, 1.65), (s * .105, 1.695)]))) * fr, .5)
    mouth = [(-.115, 1.692), (-.06, 1.672), (0, 1.668), (.06, 1.672), (.115, 1.692), (.09, 1.645), (.045, 1.622), (0, 1.616), (-.045, 1.622), (-.09, 1.645)]; d = poly_sd(x, z, mouth); c.over(V(.03, .0, .01), sm(.005, -.003, d) * fr); c.mul(1 + .8 * sm(.012, 0, np.abs(d - .012)) * fr)
@painter
def leaf(c):
    x = (c.u - .5) * 2; a = rgb('#3f7a34'); c.col(a * .4, a * 1.35, c.noise(14, 4, 3)); r = np.abs(((c.v * 7 + np.abs(x) * 1.6) % 1) - .5) * 2; c.H += .016 * r; c.mul(.55 + .7 * r); c.over(rgb('#c0386a') * 1.1, sm(.16, .07, np.abs(x)) + sm(.12, .03, np.abs(r - .0)) * .6); blotch(c, 18, .7); c.over(rgb('#5a3a18'), sm(.6, .75, c.noise(9, 3, 5)) * .7)
@painter
def vest(c):
    def pat(c):
        cx, cy, rid, _ = c.cells(.075, .1); d = np.abs(cx) * .8 + np.abs(cy); c.over(rgb('#b08a4a') * (.4 + c.noise(30)[:, None]), sm(.1, 0, np.abs(d - .7)) * .75)
    PAINT['cloth'](c, col='#6a1f38', col2='#20070f', folds=2, amp=.008, fray=False, pattern=pat, seed=4); d = np.abs(c.u - .5) * c.w; c.dark(sm(.008, .002, d), .8)
    for i in range(6): r = np.hypot(d - .022 * (c.u > .5), (c.v - .12 - i * .12) * c.h); m = sm(.015, .011, r) * (c.u > .5); c.over(rgb('#cfae62'), m); c.H += .012 * m
@painter
def coat(c): PAINT['cloth'](c, col='#2f3350', col2='#0b0c18', folds=5, amp=.02, seed=6, trim='#8a6d3c', trimw=.03, fray=False)
@painter
def cape_o(c): PAINT['cloth'](c, col='#3a3458', col2='#0c0a18', folds=11, amp=.05, seed=8)
@painter
def cape_i(c): PAINT['cloth'](c, col='#9a1c30', col2='#2c050c', folds=11, amp=.045, seed=9, fray=False)
@painter
def lace(c): c.col(rgb('#8f8a80'), rgb('#e0dace'), c.noise(24)); c.H += .02 * (np.sin(c.v * 40 + 3 * np.sin(c.u * 20)) * .5 + .5); c.dark(sm(.55, .7, c.noise(13, 3, 2)), .5)
def parts():
    P = []; Z = lambda z, r, y=0, x=0: ((x, y, z), r, r * .92, (0, 0, 1))
    def face(p):
        if p[1] < -.05: k = math.exp(-((p[2] - 1.83) / .05) ** 2) * max(0, -p[1] - .05); p[1] -= .10 * k; k2 = math.exp(-((p[2] - 1.795) / .035) ** 2) * math.exp(-(abs(p[0]) / .13 - 1) ** 2 * 4); p[1] += .025 * k2
        return p
    P.append(loft('cabeca', [((.02, -.125, 1.385), 0, 0), ((.02, -.118, 1.40), .011, .011, (0, 0, 1)), Z(1.47, .024, -.09, .005), Z(1.535, .065, -.06), Z(1.61, .15, -.03), Z(1.69, .212, -.01), Z(1.77, .238), Z(1.85, .235), Z(1.93, .205), Z(1.985, .13), Z(2.0, 0)], n=14, bone=H, paint='beet', deform=face, res=1.5, angle=75))
    P.append(loft('nariz', [((0, -.20, 1.825), .012, .02), ((0, -.245, 1.79), .024, .036), ((0, -.30, 1.735), .02, .024), ((0, -.315, 1.715), 0, 0)], n=6, bone=H, paint='skin', col='#94305a', col2='#3a0a20', res=1.2, angle=60))
    for s in (-1, 1):
        P.append(plate('brilho' + 'RL'[s > 0], [(s * a, b) for a, b in ((.055, 1.797), (.14, 1.846), (.145, 1.822), (.12, 1.797), (.08, 1.786))], 0, bone=H, paint='glowp', a='#7bdc1e', b='#f4ffc0', r=.7, glow=1., res=1.6, bend=lambda p: V(p[0], face(V(p[0], -.219 * math.sqrt(max(1 - (p[0] / .238) ** 2, .05)), p[2]))[1] - .012, p[2])))
        P.append(plate('presa' + 'RL'[s > 0], [(s * .042, 1.674), (s * .07, 1.679), (s * .057, 1.612)], .012, at=(0, -.206, 0), bone=H, paint='bone', col='#e6e2c8', res=1.4)); P.append(plate('dentin' + 'RL'[s > 0], [(s * .004, 1.67), (s * .036, 1.672), (s * .034, 1.651), (s * .006, 1.649)], .01, at=(0, -.211, 0), bone=H, paint='bone', col='#d8d2b0', res=1.2))
        P.append(loft('orelha' + 'RL'[s > 0], [((s * .215, .0, 1.76), .02, .045, (s, .2, .35)), ((s * .27, .02, 1.79), .018, .05, (s, .3, .5)), ((s * .36, .08, 1.89), 0, 0)], n=6, bone=H, paint='skin', col='#94305a', col2='#3a0a20', front=(0, -1, 0), angle=60))
    import random; rnd = random.Random(5)
    for i, (az, lean, L) in enumerate([(200, .25, .56), (155, .5, .5), (250, .55, .5), (100, .75, .44), (300, .8, .42), (20, .45, .38), (340, .2, .52)]):
        a = rad(az); o = V(math.sin(a), -math.cos(a) * 1., 0); b0 = V(0, 0, 1.96) + o * .05; b1 = b0 + V(0, 0, L * .36) + o * L * .16 * lean; b2 = b0 + V(0, 0, L * .62) + o * L * .42 * lean
        P.append(loft(f'talo{i}', [(b0, .022, .022), (b1, .015, .015), (b2, .010, .010)], n=5, bone=['head', {'head': .4, 'folhas': .6}, 'folhas'], paint='skin', col='#c23a6c', col2='#5a1030')); sd = np.cross(o, V(0, 0, 1)); rows = []
        for r, (t, w) in enumerate(((0, .03), (.22, .10), (.5, .125), (.78, .085), (1, .012))):
            c0 = b1 * (1 - t) * .4 + b2 * (1 - t) * .6 + (b2 + o * L * (.30 + .5 * lean) + V(0, 0, L * (.42 - .75 * lean))) * t + V(0, 0, .06 * math.sin(t * 3.14)); rows.append([c0 + sd * w * q + V(0, 0, .05 * abs(q) * w * 8 * .5 + .014 * math.sin(r * 2.4 + q * 3)) for q in (-1, 0, 1)])
        P.append(grid(f'folha{i}', rows, bone='folhas', paint='leaf', two=True, res=1.05))
    P.append(loft('pescoco', [((0, .01, 1.42), .085, .08), ((0, .0, 1.6), .075, .07)], n=8, bone='chest', paint='skin', col='#94305a', col2='#2a0616', lv=.6))
    P.append(loft('tronco', [((0, .01, .90), .175, .135), ((0, .01, 1.02), .165, .125), ((0, -.005, 1.18), .205, .155), ((0, -.01, 1.33), .235, .165), ((0, .0, 1.43), .19, .135), ((0, .01, 1.49), .10, .09)], n=12, bone=['hips', {'hips': .5, 'chest': .5}, 'chest', 'chest', 'chest', 'chest'], paint='vest', res=1.2))
    P.append(loft('gravata', [((0, -.155, 1.24), .055, .02), ((0, -.19, 1.32), .075, .035), ((0, -.165, 1.42), .045, .035), ((0, -.10, 1.47), .06, .04)], n=8, bone='chest', paint='lace', res=1.2))
    P.append(weigh(loft('casaca', [((0, .06, .52), .27, .22), ((0, .04, .75), .235, .19), ((0, .02, .95), .20, .155)], n=10, arc=(.60, 1.40), paint='coat', two=True), skirt(.95, .4, .7)))
    # capa: fora escura, dentro carmesim
    for nm, k, pt, ins in (('capa', 1., 'cape_o', False), ('forro', .965, 'cape_i', True)):
        P.append(weigh(loft(nm, [((0, .22, .10), .56 * k, .40 * k), ((0, .17, .45), .49 * k, .33 * k), ((0, .10, .95), .41 * k, .25 * k), ((0, .05, 1.28), .37 * k, .2 * k), ((0, .03, 1.44), .28 * k, .16 * k), ((0, .03, 1.50), .15 * k, .12 * k)], n=14, arc=(.63, 1.37), paint=pt, inside=ins, res=.9), lambda v: {'chest': 1.} if v[2] > 1.15 else {'chest': 1 - (1.15 - v[2]) * .75, 'capa': (1.15 - v[2]) * .75}))
    for nm, k, pt, ins in (('gola', 1., 'cape_o', False), ('gola_i', .95, 'cape_i', True)):
        P.append(loft(nm, [((0, .05, 1.44), .16 * k, .13 * k), ((0, .09, 1.58), .27 * k, .17 * k), ((0, .14, 1.76), .40 * k, .20 * k), ((0, .16, 1.88), .47 * k, .19 * k)], n=10, arc=(.655, 1.345), bone='chest', paint=pt, inside=ins, res=1.05, shape=lambda u, v: 1 + .0 * u))
    P.append(lathe('rubi', [(.045, 0), (.04, .02), (0, .035)], at=(0, -.175, 1.455), R=zto((0, -1, .3)), n=6, bone='chest', paint='glowp', a='#d0102a', b='#ff8a90', glow=1.))
    eR, eL = V(-.44, .03, 1.17), V(.44, .0, 1.16); pole = V(-.43, -.40, 1.10); pd = V(-.10, -.72, .69); pd /= np.linalg.norm(pd); hR, wR = grip('R', pole, pd, 'hand.R', 'glove', 1.2); P += hR
    cp = V(.40, -.40, 1.30); hL, wL = grip('L', cp, (0, 0, 1), 'hand.L', 'glove', 1.2); P += hL
    for s, e, w, k in (('.R', eR, wR, -1), ('.L', eL, wL, 1)):
        S = V(k * .235, .01, 1.38); d = (w - e) / np.linalg.norm(w - e)
        P.append(loft('manga' + s, [(S + V(-k * .04, 0, .03), .07, .075), (S, .095, .095), (S * .5 + e * .5, .072, .076), (e, .062, .066)], n=8, bone='arm' + s, paint='coat')); P.append(loft('antebraco' + s, [(e, .062, .066), (e * .3 + w * .7, .058, .06), (w - d * .035, .088, .088)], n=8, bone='fore' + s, paint='coat')); P.append(loft('renda' + s, [(w - d * .05, .05, .05), (w + d * .025, .08, .08)], n=9, bone='fore' + s, paint='lace', two=True))
    # florete-espeto com legumes
    tip = pole + pd * 1.02; P.append(loft('florete', [(pole - pd * .12, .022, .022), (pole - pd * .1, .016, .016), (pole + pd * .1, .015, .015), (pole + pd * .6, .010, .010), (tip, 0, 0)], n=5, bone='hand.R', paint='metal', tint='#a2aaa6', rust=.3))
    P.append(lathe('copo', [(.0, .035), (.05, .03), (.085, .0), (.095, -.035)], at=tuple(pole + pd * .1), R=zto(pd), n=9, bone='hand.R', paint='metal', tint='#a88a48', rust=.25, two=True))
    for i, (t, r, cl, c2) in enumerate(((.32, .05, '#b09ab8', '#4a2f50'), (.40, .056, '#a8322a', '#3c0a08'), (.48, .046, '#5c8a3a', '#1c3010'))): P.append(lathe(f'legume{i}', [(0, -r * .7), (r * .8, -r * .45), (r, 0), (r * .8, r * .45), (0, r * .7)], at=tuple(pole + pd * t), R=zto(pd), n=8, bone='hand.R', paint='skin', col=cl, col2=c2))
    P.append(lathe('taca', [(.05, -.10), (.045, -.09), (.012, -.075), (.011, .03), (.045, .06), (.065, .11), (.06, .17)], at=tuple(cp), n=9, bone='hand.L', paint='metal', tint='#a88a48', rust=.3, res=1.1, two=True)); P.append(lathe('vinho', [(.058, .145), (0, .147)], at=tuple(cp), n=9, bone='hand.L', paint='glowp', a='#7a0a2a', b='#c01848', glow=.6))
    for s, k in (('.R', -1), ('.L', 1)):
        x = k * .10; P.append(loft('coxa' + s, [((x * 1.1, 0, .46), .07, .075), ((x * 1.05, 0, .68), .088, .095), ((x, .01, .92), .095, .11)], n=8, bone='thigh' + s, paint='cloth', col='#3c3a5e', folds=2, amp=.012, fray=False)); P.append(loft('bota_c' + s, [((x * 1.15, .03, .07), .06, .07), ((x * 1.15, .02, .24), .068, .075), ((x * 1.12, .0, .42), .085, .09), ((x * 1.1, 0, .5), .095, .1)], n=8, bone='shin' + s, paint='leather', col='#3a2a34', folds=1.5))
        P.append(loft('sapato' + s, [((x * 1.35, -.29, .05), 0, 0), ((x * 1.32, -.25, .04), .03, .024, (0, 1, 0)), ((x * 1.25, -.13, .05), .056, .04, (0, 1, 0)), ((x * 1.15, .02, .065), .06, .062, (0, 1, 0)), ((x * 1.15, .10, .05), .045, .045, (0, 1, 0)), ((x * 1.15, .115, .05), 0, 0)], n=8, bone='foot' + s, paint='leather', col='#3a2a34', front=(0, 0, 1)))
    return P
@painter
def glove(c): PAINT['cloth'](c, col='#cfc6ba', col2='#6a5f66', folds=0, amp=0, fray=False, seed=3)
bones = humanoid(hip=.94, chest=1.1, neck=1.48, head=1.52, sh=(.235, .01, 1.38), el=(.44, .03, 1.17), wr=(.40, -.30, 1.10), elL=(.44, 0, 1.16), wrL=(.42, -.30, 1.30), legx=.10, knee=.5, extra=[('folhas', 'head', (0, 0, 1.98), (0, 0, 2.3)), ('capa', 'chest', (0, .12, 1.3), (0, .3, .4))])
def idle(t): b = S_(t); return {'chest': (1.5 * b, 0, 3 * S_(t, 1, .2)), 'head': (1.5 * S_(t, 1, .3), 4 * S_(t, 1, .1), 6 * S_(t, 1, .6)), 'folhas': (4 * S_(t, 2, .2), 5 * S_(t, 1, .3), 0), 'arm.R': (2 * b, 0, 0), 'hand.R': (4 * b, 0, 3 * b), 'arm.L': (-3 * b, 0, 0), 'capa': (3 * S_(t, 1, .4), 0, 0)}, (0, 0, .006 * b)
def walk(t): a = S_(t); return {'hips': (4, 0, 6 * a), 'chest': (0, 3 * a, -8 * a), 'head': (-3, 0, 4 * a), 'folhas': (-10 + 5 * S_(t, 2), 5 * a, 0), 'thigh.R': (-30 * a, 0, 0), 'thigh.L': (30 * a, 0, 0), 'shin.R': (34 * max(0, S_(t, 1, .2)), 0, 0), 'shin.L': (34 * max(0, S_(t, 1, .7)), 0, 0), 'arm.L': (5 * a, 0, 0), 'capa': (12 + 5 * S_(t, 2, .2), 0, 0)}, (0, 0, .02 * abs(S_(t, 1, .25)) - .01)
w1 = {'chest': (-4, 0, -34), 'hips': (0, 0, -14), 'arm.R': (28, -20, -28), 'fore.R': (-34, 0, 0), 'head': (0, 0, 30), 'arm.L': (-30, 0, 26), 'thigh.L': (-22, 0, 0), 'shin.L': (24, 0, 0), 'thigh.R': (14, 0, 0), 'folhas': (-8, 0, 0)}; w2 = {'chest': (16, 0, 34), 'hips': (6, 0, 16), 'arm.R': (-58, 0, 30), 'fore.R': (36, 0, 0), 'hand.R': (22, 0, 0), 'head': (-12, 0, -28), 'arm.L': (30, 0, 30), 'thigh.L': (-46, 0, 0), 'shin.L': (34, 0, 0), 'thigh.R': (34, 0, 0), 'folhas': (24, 0, 0), 'capa': (28, 0, 0)}
anims = dict(idle=(2.8, 1, idle), walk=(.95, 1, walk), attack=(1., 0, [(0, {}), (.42, w1, (0, .12, -.03)), (.5, w1, (0, .12, -.03)), (.62, w2, (0, -.5, -.12)), (.76, w2, (0, -.5, -.12)), (1, {})]),
    hit=(.38, 0, [(0, {}), (.3, {'chest': (-22, 0, 16), 'head': (-18, 12, 0), 'arm.R': (-20, 0, -20), 'arm.L': (-20, 0, 30), 'folhas': (26, 0, 0)}, (0, .1, 0)), (1, {})]), die=(1.8, 0, [(0, {}), (.3, {'chest': (-30, 0, 0), 'head': (-34, 0, 0), 'arm.R': (-30, 0, -50), 'arm.L': (-30, 0, 50), 'folhas': (-20, 0, 0)}, (0, .1, 0)), (1, {'hips': (-84, 0, 14), 'chest': (-8, 0, 0), 'head': (-10, 24, 0), 'arm.R': (-20, 0, -60), 'arm.L': (-20, 0, 60), 'thigh.R': (-10, 0, -8), 'thigh.L': (-34, 0, 8), 'shin.L': (46, 0, 0), 'folhas': (40, 0, 0)}, (0, .3, -.78))]))
if __name__ == '__main__': build('conde', parts(), bones, 512, anims=anims)
