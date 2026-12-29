"""Cavaleiro Chaleira: elmo de chaleira amassada, tampa de panela como escudo, concha como maça."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *; from mats import *

@painter
def kettle(c):
    PAINT['metal'](c, tint='#8b9a94', rust=.42, seed=3, polish=.5, dents=1.6)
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
    PAINT['metal'](c, tint='#6b7d76', rust=.5, seed=11, lam=[0, .16, .32, .48, 1.0], sm_=[.0, .5], dents=1.2)
    c.rivets([.32, .39, .44, .56, .61, .68, .1, .2, .8, .9], [.06, .22, .38, .53], .01)
    # peito com vinco em V e amassado
    m = c.v > .5; d = np.abs((c.v - .52) * c.h - np.abs(c.u - .5) * c.w * .55); c.H += .014 * sm(.03, 0, d) * m; c.dark(sm(.018, .004, np.abs(d - .02)) * m, .6)
@painter
def pauldron(c): PAINT['metal'](c, tint='#76877f', rust=.55, seed=17, lam=[0, .28, .52, 1.], dents=1.4); c.rivets([i / 10 for i in range(10)], [.14, .4], .011)
@painter
def potlid(c):
    PAINT['metal'](c, tint='#66756f', rust=.5, seed=23, dents=2.2, polish=.6); r = np.hypot(c.lx, c.lz) if hasattr(c, 'lx') else c.v
    for v0 in (.16, .55): c.H += .012 * sm(.03, 0, np.abs(c.v - v0) * c.h); c.dark(sm(.02, 0, np.abs(c.v - v0 - .05) * c.h), .6)
    c.rivets([i / 12 for i in range(12)], [.1], .013, 1.5)
    for a, b, l in ((.42, .3, .16), (.6, .45, .2), (.25, .4, .13)):   # talhos de lâmina
        d = np.hypot(np.maximum(np.abs((c.u - a) * c.w + (c.v - b) * c.h * .7) , 0), np.maximum(np.abs(c.v - b) * c.h - l / 2, 0)); c.H -= .012 * sm(.012, 0, d); c.mul(1 + 1.2 * sm(.008, 0, d))
@painter
def spoonp(c): PAINT['metal'](c, tint='#7f837c', rust=.5, seed=31, dents=1.); d = np.hypot((c.u - .5) * c.w, (c.v - .24) * c.h * .62); c.H -= .02 * sm(.05, .0, d); c.dark(sm(.035, .06, d) * sm(.09, .06, d) * (c.v < .5), .5)

def parts():
    P = []; H = 'head'
    prof = [(.10, 1.575), (.185, 1.59), (.245, 1.64), (.262, 1.71), (.25, 1.79), (.205, 1.865), (.158, 1.9)]
    def dent(p):
        k = math.exp(-((p[0] - .2) ** 2 + (p[1] + .05) ** 2 + (p[2] - 1.82) ** 2) / .008); p[0] -= .045 * k; p[2] -= .02 * k
        k = math.exp(-((p[0] + .22) ** 2 + (p[1] - .02) ** 2 + (p[2] - 1.68) ** 2) / .006); p[0] += .035 * k; return p
    P.append(loft('elmo', [((0, 0, z), r, r * .97, (0, 0, 1)) for r, z in prof], n=14, bone=H, paint='kettle', deform=dent, res=1.55, angle=70))
    P.append(lathe('tampa', [(.172, 0), (.178, .014), (.15, .035), (.09, .062), (.03, .075), (.022, .088), (.042, .104), (.04, .125), (0, .138)], at=(.004, 0, 1.893), R=eul(4, -7, 0), n=12, bone=H, paint='metal', tint='#8b9a94', rust=.4, seed=5, res=1.3))
    P.append(loft('bico', [((0, -.2, 1.655), .078, .088), ((0, -.285, 1.672), .062, .07), ((.004, -.352, 1.735), .046, .05), ((.008, -.385, 1.81), .036, .038), ((.01, -.425, 1.868), .032, .036), ((.012, -.452, 1.885), .044, .034), ((.012, -.446, 1.882), .02, .016), ((.01, -.42, 1.86), 0, 0)],
                  n=8, bone=H, paint='metal', tint='#8b9a94', rust=.45, seed=8, front=(0, 0, -1), res=1.5, angle=60))
    # alça: arco de um lado ao outro, punho de madeira no topo
    arc = lambda a, r=.268: (math.sin(rad(a)) * r, .01, 1.835 + math.cos(rad(a)) * .335)
    for s in (-1, 1): P.append(loft('alca' + 'RL'[s > 0], [(arc(s * a), .013, .02) for a in (100, 78, 56, 34, 20)], n=5, bone=H, paint='metal', tint='#5a5f63', rust=.7, seed=9, res=1.2))
    P.append(loft('punho', [(arc(a), r, r) for a, r in ((-24, .02), (-20, .03), (0, .034), (20, .03), (24, .02))], n=7, bone=H, paint='wood', col='#6b3f22', front=(0, -1, 0), res=1.2))
    for s in (-1, 1): P.append(lathe('pino' + 'RL'[s > 0], [(.03, -.01), (.03, .015), (.016, .028), (0, .03)], at=(s * .252, .005, 1.77), R=eul(0, s * 90, 0), n=7, bone=H, paint='metal', tint='#4a4f55', rust=.6))
    # brasas dentro das órbitas
    for s in (-1, 1): P.append(plate('olho' + 'RL'[s > 0], [(s * a, b) for a, b in ((.075, 1.757), (.17, 1.812), (.182, 1.79), (.145, 1.757), (.09, 1.748))], 0, bone=H, paint='glowp', a='#ff3a08', b='#ffe08a', r=.75, glow=1., res=1.6, bend=lambda p, s=s: V(p[0], -math.sqrt(max(.2585 ** 2 - p[0] ** 2, .001)) * .985, p[2])))
    # gola escura
    P.append(loft('pescoco', [((0, .01, 1.44), .15, .13), ((0, 0, 1.53), .125, .12), ((0, 0, 1.6), .12, .115)], n=10, bone='chest', paint='leather', col='#20242c'))
    P.append(loft('torso', [((0, .01, .9), .215, .155), ((0, .01, 1.02), .195, .145), ((0, .0, 1.15), .275, .205), ((0, -.012, 1.29), .345, .245), ((0, -.005, 1.42), .325, .225), ((0, .01, 1.51), .19, .15)], n=12, bone=['hips', {'hips': .5, 'chest': .5}, 'chest', 'chest', 'chest', 'chest'], paint='torso', res=1.15))
    P.append(loft('cinto', [((0, .01, .925), .232, .172), ((0, .01, .985), .222, .165)], n=12, bone='hips', paint='leather', col='#3a2418', riv=([i / 14 for i in range(14)], [.5], .012)))
    P.append(plate('fivela', [(-.05, -.04), (.05, -.04), (.055, .04), (-.055, .04)], .02, at=(0, -.172, .955), bone='hips', paint='metal', tint='#b08a4a', rust=.3))
    P.append(loft('saia', [((0, .01, .64), .25, .2), ((0, .01, .8), .225, .175), ((0, .01, .93), .2, .15)], n=12, bone=[{'thigh.R': .34, 'thigh.L': .34, 'hips': .32}, 'hips', 'hips'], paint='cloth', col='#3c4a63', folds=7, two=True))
    # escarcela de colheres penduradas
    sp = [(-.013, .0), (.013, .0), (.012, -.13), (.03, -.165), (.05, -.22), (.045, -.285), (0, -.325), (-.045, -.285), (-.05, -.22), (-.03, -.165), (-.012, -.13)]
    for i, a in enumerate((-155, -115, -78, -44, -13, 17, 47, 80, 118, 158)):
        x, y = math.sin(rad(a)), -math.cos(rad(a)); side = '.R' if x < 0 else '.L'; k = 1 + .12 * math.sin(i * 2.3)
        P.append(plate(f'colher{i}', [(p * 1.12, q * k) for p, q in sp], .012, at=(x * .236, y * .182 + .01, .93), R=eul(0, 0, a) @ eul(-9 - 3 * math.sin(i * 1.7), 5 * math.sin(i * 3.1), 0), bone={'hips': .6, 'thigh' + side: .4}, paint='spoonp', bend=lambda p: V(p[0], p[1] - .05 * max(0, -.15 - p[2]) * (1 - (p[0] / .055) ** 2), p[2])))
    for s, k in (('.R', -1), ('.L', 1)):
        A = (k * .285, 0, 1.4)
        P.append(loft('ombreira' + s, [((k * .455, .0, 1.25), .155, .19, (k * .45, 0, 1)), ((k * .435, 0, 1.33), .165, .2, (k * .4, 0, 1)), ((k * .40, 0, 1.44), .15, .18, (k * .4, 0, 1)), ((k * .355, 0, 1.53), .095, .12, (k * .4, 0, 1)), ((k * .33, 0, 1.56), 0, 0)], n=10, bone={'arm' + s: .55, 'chest': .45}, paint='pauldron', res=1.1, two=False))
    eR, wR, eL, wL = (-.5, .02, 1.1), (-.48, -.24, 1.0), (.51, -.02, 1.1), (.44, -.27, .99)
    for s, e, w, k in (('.R', eR, wR, -1), ('.L', eL, wL, 1)):
        S = V(k * .39, 0, 1.4); E = V(*e); W = V(*w)
        P.append(loft('braco' + s, [(S, .09, .095), (S * .5 + E * .5, .092, .096), (E, .072, .076)], n=8, bone='arm' + s, paint='cloth', col='#39465c', folds=3, amp=.02, fray=False))
        P.append(loft('cotovelo' + s, [(E + V(k * .02, .035, .055), .05, .05), (E + V(k * .025, .035, .0), .085, .085), (E + V(k * .02, .03, -.055), .05, .05)], n=8, bone='fore' + s, paint='metal', tint='#76877f', rust=.55, seed=41))
        P.append(loft('antebraco' + s, [(E, .072, .072), (E * .55 + W * .45, .088, .09), (E * .12 + W * .88, .07, .072), (W, .094, .096)], n=8, bone='fore' + s, paint='metal', tint='#6f8279', rust=.5, seed=43, lam=[0, .3, .62, 1.], riv=([.2, .5, .8], [.12, .45], .01)))
    # concha na mão direita
    P += hand('R', (-.485, -.25, .995), (.06, -1, -.12), (.25, .1, -1), 'hand.R', 'leather', 1.35, curl=(78, 95), col='#33302e')
    top = V(-.56, -.60, 1.80); g = V(-.46, -.365, .965); d = (top - g) / np.linalg.norm(top - g); bot = g - d * .5
    P.append(loft('cabo', [(bot, .0, .0), (bot + d * .01, .022, .022), (g - d * .1, .02, .02), (g + d * .35, .019, .019), (top - d * .08, .023, .023), (top, .03, .03)], n=6, bone='hand.R', paint='metal', tint='#5b6468', rust=.6, seed=51))
    f = V(.35, -.93, .1); f -= d * f.dot(d); f /= np.linalg.norm(f)
    c0 = top + d * .1
    P.append(loft('concha', [(c0 - f * .13, 0, 0), (c0 - f * .118, .07, .07, f), (c0 - f * .08, .128, .128, f), (c0 - f * .02, .165, .165, f), (c0 + f * .035, .178, .178, f), (c0 + f * .04, .16, .16, f), (c0 - f * .02, .135, .135, f), (c0 - f * .07, .08, .08, f), (c0 - f * .085, 0, 0)], n=12, bone='hand.R', paint='metal', tint='#75847f', rust=.55, seed=53, dents=2., res=1.1, angle=65, front=tuple(d)))
    # escudo: tampa de panela
    P += hand('L', wL, (-.55, -.75, -.05), (-.6, .5, -.2), 'hand.L', 'leather', 1.3, curl=(80, 95), col='#33302e')
    P.append(lathe('escudo', [(.355, 0), (.362, .018), (.345, .032), (.31, .034), (.25, .07), (.13, .098), (.045, .106), (.035, .125), (.06, .15), (.055, .175), (0, .19)], at=(.50, -.37, .93), R=Matrix(eul(0, 0, 24)) @ Matrix(eul(80, 0, 0)), n=14, bone='hand.L', paint='potlid', res=1.05))
    P.append(lathe('verso', [(.355, 0), (.2, .03), (0, .04)], at=(.50, -.37, .93), R=Matrix(eul(0, 0, 24)) @ Matrix(eul(80, 0, 0)), n=14, bone='hand.L', paint='metal', tint='#4c5a5a', rust=.7, res=.6, inside=True))
    for s, k in (('.R', -1), ('.L', 1)):
        x = k * .125
        P.append(loft('coxa' + s, [((x * 1.12, -.005, .46), .078, .085), ((x * 1.08, 0, .66), .1, .11), ((x, 0, .9), .11, .12)], n=8, bone='thigh' + s, paint='cloth', col='#39465c', folds=3, amp=.02, fray=False))
        P.append(loft('joelho' + s, [((x * 1.15, -.04, .43), .06, .06), ((x * 1.15, -.05, .49), .088, .085), ((x * 1.12, -.03, .56), .06, .07)], n=8, bone='shin' + s, paint='metal', tint='#76877f', rust=.55, seed=61))
        P.append(loft('greva' + s, [((x * 1.2, .03, .07), .078, .085), ((x * 1.2, .025, .2), .078, .085), ((x * 1.18, .01, .34), .098, .105), ((x * 1.14, 0, .47), .084, .09)], n=8, bone='shin' + s, paint='metal', tint='#6c7f77', rust=.6, seed=63, lam=[0, .3, 1.], riv=([.25, .5, .75], [.2, .5], .01)))
        P.append(loft('bota' + s, [((x * 1.3, -.25, .035), 0, 0), ((x * 1.3, -.235, .04), .045, .032, (0, 1, 0)), ((x * 1.28, -.16, .052), .078, .05, (0, 1, 0)), ((x * 1.24, -.04, .07), .08, .07, (0, 1, 0)), ((x * 1.2, .08, .06), .07, .06, (0, 1, 0)), ((x * 1.2, .11, .05), 0, 0)], n=8, bone='foot' + s, paint='metal', tint='#66807c', rust=.65, seed=65, front=(0, 0, 1), lam=[0, .35, .6, 1.]))
    for p in P:
        if set(p.bones[0]) == {'head'}: p.v = (p.v - V(0, 0, 1.58)) * 1.06 + V(0, -.01, 1.53)
    return P

bones = humanoid(hip=.92, chest=1.12, neck=1.52, head=1.58, sh=(.39, 0, 1.4), el=(.5, .02, 1.1), wr=(.48, -.24, 1.0), elL=(.51, -.02, 1.1), wrL=(.44, -.27, .99), legx=.13)
S = lambda t, k=1, p=0: math.sin(2 * math.pi * (t * k + p))
def idle(t): b = S(t); return {'chest': (1.5 * b, 0, 1.5 * S(t, 1, .2)), 'head': (-1.2 * b, 4 * S(t, 1, .3), 5 * S(t, 1, .1)), 'arm.R': (2 * b, 0, 1.5 * b), 'arm.L': (-1.5 * b, 0, 0), 'fore.R': (-2 * b, 0, 0)}, (0, 0, -.006 + .006 * b)
def walk(t):
    a = S(t); kR, kL = max(0, S(t, 1, .2)), max(0, S(t, 1, .7))
    return {'hips': (3, 0, 7 * a), 'chest': (4, 4 * S(t, 1, .02), -11 * a), 'head': (-4, 5 * S(t, 1, .1), 6 * a), 'thigh.R': (-26 * a, 0, 0), 'thigh.L': (26 * a, 0, 0), 'shin.R': (34 * kR, 0, 0), 'shin.L': (34 * kL, 0, 0), 'foot.R': (10 * a, 0, 0), 'foot.L': (-10 * a, 0, 0), 'arm.R': (9 * a, 0, 0), 'arm.L': (-5 * a, 0, 0)}, (0, 0, .022 * abs(S(t, 1, .25)) - .015)
wind = {'chest': (-10, 0, -38), 'hips': (0, 0, -12), 'arm.R': (-70, -35, -25), 'fore.R': (-48, 0, 0), 'hand.R': (-20, 0, 0), 'arm.L': (-14, 0, 18), 'head': (6, 0, 30), 'thigh.L': (-18, 0, 0), 'shin.L': (14, 0, 0)}
hit_ = {'chest': (30, 0, 34), 'hips': (8, 0, 14), 'arm.R': (18, 10, 30), 'fore.R': (24, 0, 0), 'hand.R': (52, 0, 0), 'arm.L': (20, 0, -10), 'head': (-20, 0, -24), 'thigh.L': (-24, 0, 0), 'shin.L': (20, 0, 0), 'thigh.R': (16, 0, 0)}
anims = dict(idle=(2.4, 1, idle), walk=(1.1, 1, walk),
    attack=(1.25, 0, [(0, {}), (.42, wind, (0, .06, 0)), (.55, wind, (0, .07, 0)), (.68, hit_, (0, -.2, -.05)), (.8, hit_, (0, -.2, -.05)), (1, {})]),
    hit=(.4, 0, [(0, {}), (.3, {'chest': (-20, 0, 14), 'head': (-16, 10, 10), 'arm.R': (-14, 0, -12), 'arm.L': (-10, 0, 14)}, (0, .08, 0)), (1, {})]),
    die=(1.5, 0, [(0, {}), (.25, {'chest': (-22, 0, 20), 'head': (-24, 0, 0), 'arm.R': (-30, 0, -30), 'arm.L': (-20, 0, 40)}, (0, .1, 0)), (.6, {'root': (0, 0, 0), 'hips': (-12, 0, 0), 'chest': (20, 0, 0), 'head': (24, 14, 0), 'thigh.R': (-58, 0, 0), 'thigh.L': (-50, 0, 0), 'shin.R': (112, 0, 0), 'shin.L': (108, 0, 0), 'arm.R': (20, 0, -10), 'arm.L': (15, 0, 10)}, (0, .1, -.4)), (1, {'root': (0, 0, 0), 'hips': (62, 8, 0), 'chest': (22, 0, 0), 'head': (12, 30, 20), 'thigh.R': (-104, 0, 0), 'thigh.L': (-100, 0, 0), 'shin.R': (118, 0, 0), 'shin.L': (112, 0, 0), 'arm.R': (-60, 0, -30), 'arm.L': (-55, 0, 30)}, (0, 0, -.52))]))
if __name__ == '__main__': build('chaleira', parts(), bones, 512, anims=anims)
