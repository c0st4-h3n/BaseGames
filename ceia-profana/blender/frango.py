"""Frango Assado: corpo sem cabeça, olhos acesos dentro do pescoço, anda sobre os ossos das coxas."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *; from mats import *
@painter
def roast(c, burn=.5, twine=False):
    a, b = rgb('#c8702a'), rgb('#54200c'); n = c.noise((9, 9, 9), 5, 3); c.col(b, a * 1.15, sm(.36, .62, n)); c.over(rgb('#e0b060'), sm(.6, .74, c.noise(15, 4, 9)) * .6)
    c.H += .016 * c.noise(38, 2, 5) + .02 * c.streak(9, 14, 3, 2); w = c.noise(55, 2, 7); c.H += .01 * sm(.6, .75, w); c.mul(1 + .5 * sm(.66, .78, w))    # poros
    c.over(rgb('#140604'), sm(.62 - .16 * burn, .8 - .12 * burn, c.noise(6, 4, 21) + .1 * c.n[:, 2]) * .92); blotch(c, 24, .7); c.mul(1 + .9 * sm(.62, .74, c.noise(8, 3, 31)) * (c.n[:, 2] > -.1))
    if twine:
        for k in (.22, .5, .74): d = np.abs(c.v - k - .03 * np.sin(c.u * 12.6 + k * 9)) * c.h; c.H -= .016 * sm(.04, .0, d); c.dark(sm(.032, .01, d), .6); m = sm(.0115, .008, d); c.over(rgb('#c9b98c') * (.45 + .9 * (np.sin(c.s * 190 + c.t * 190) * .5 + .5))[:, None], m); c.H += .012 * m
@painter
def frill(c): c.col(rgb('#8d8a80'), rgb('#e4dfd0'), c.noise(20)); x = (c.u * 12) % 1; c.mul(.45 + .8 * np.abs(x - .5) * 2); c.dark(sm(.62, .4, c.noise(11, 3, 4)) * sm(.6, 0, c.v), .7)
@painter
def hole(c): c.col(rgb('#2a0705'), rgb('#5a140c'), c.noise(20)); c.mul(sm(0, 1, c.v) * .6)
def parts():
    P = []; B = 'hips'
    def breast(p):
        k = math.exp(-((p[2] - .66) / .15) ** 2) * max(0, -p[1]) / .3; p[1] -= .05 * k * (1 - min(1, abs(p[0]) / .05) * .25); return p
    P.append(loft('corpo', [((0, .20, .36), .05, .04), ((0, .15, .40), .15, .12), ((0, .06, .50), .245, .23), ((0, -.0, .63), .285, .27), ((0, -.03, .75), .25, .235), ((0, -.05, .85), .17, .15, (0, -.35, 1)), ((0, -.095, .915), .128, .112, (0, -.6, .8)), ((0, -.14, .955), .142, .125, (0, -.75, .7))], n=14, bone=B, paint='roast', twine=True, res=1.25, deform=breast, angle=70))
    P.append(loft('buraco', [((0, -.14, .955), .142, .125, (0, -.75, .7)), ((0, -.10, .92), .1, .09, (0, -.75, .7)), ((0, -.05, .87), .09, .08, (0, -.75, .7)), ((0, -.02, .84), 0, 0)], n=10, bone=B, paint='hole', lv=.3, inside=True, res=.8, angle=80))
    for s in (-1, 1): P.append(eye('olho' + 'RL'[s > 0], (s * .05, -.115, .925), (s * .08, -.96, .16), .043, 'olhos', ('#ffd23c', '#e0220a'), slit=.0, n=8)); P.append(lid('palpebra' + 'RL'[s > 0], (s * .05, -.115, .925), (s * .08, -.96, .16), .043, 'olhos', 'roast', tilt=s * 30, cut=.10, n=6))
    P.append(loft('rabo', [((0, .17, .37), .05, .035), ((0, .26, .43), .055, .035), ((0, .31, .49), 0, 0)], n=6, bone=B, paint='roast', burn=1.4))
    for s, k in (('.R', -1), ('.L', 1)):
        x = k * .15
        P.append(loft('coxa' + s, [((x * 1.05, -.03, .17), .032, .032), ((x * 1.08, -.03, .23), .05, .055), ((x * 1.1, -.02, .34), .098, .11), ((x * .98, .0, .47), .125, .145), ((x * .75, .02, .58), .09, .1)], n=9, bone=['shin' + s, 'shin' + s, {'thigh' + s: .7, 'shin' + s: .3}, 'thigh' + s, 'thigh' + s], paint='roast', burn=.9, res=1.15, angle=70))
        P.append(loft('ossinho' + s, [((x * 1.04, -.045, .0), 0, 0), ((x * 1.04, -.045, .012), .036, .042), ((x * 1.04, -.04, .045), .04, .046), ((x * 1.04, -.035, .075), .02, .022), ((x * 1.05, -.03, .19), .017, .018)], n=7, bone='shin' + s, paint='bone', col='#d9cba6', res=1.2))
        P.append(loft('babado' + s, [((x * 1.05, -.03, .10), .058, .058), ((x * 1.05, -.03, .16), .036, .036), ((x * 1.05, -.03, .2), .034, .036)], n=10, bone='shin' + s, paint='frill', two=True, res=1.2))
        S = V(k * .235, -.03, .76); E = V(k * .37, .03, .63); W = V(k * .345, -.17, .60)
        P.append(loft('asa' + s, [(S + V(-k * .05, 0, .02), .075, .08), (S * .5 + E * .5, .068, .075), (E, .05, .055)], n=8, bone='arm' + s, paint='roast', burn=.8, res=1.1)); P.append(loft('asinha' + s, [(E, .05, .05), (E * .5 + W * .5, .046, .052), (W, .03, .032)], n=7, bone='fore' + s, paint='roast', burn=1.1, res=1.1))
        P.append(loft('ponta' + s, [(E + V(k * .0, .02, .0), .035, .035), (E + V(k * .05, .09, -.03), .028, .02), (E + V(k * .06, .15, -.03), 0, 0)], n=5, bone='fore' + s, paint='roast', burn=1.6))
        for j in range(3): P.append(loft(f'garra{j}' + s, [(W + V(k * .012 * (j - 1), .0, .02 - .02 * j), .017, .017), (W + V(-k * .006, -.055, .022 - .022 * j), .014, .014), (W + V(-k * .05, -.05, .018 - .022 * j), 0, 0)], n=5, bone='hand' + s, paint='roast', burn=1.3))
    # faca na direita, garfo na esquerda
    w = V(-.365, -.21, .60); P.append(loft('cabo_f', [(w + V(0, .02, -.11), 0, 0), (w + V(0, .018, -.1), .02, .015), (w, .019, .014), (w + V(0, -.02, .07), .021, .016)], n=6, bone='hand.R', paint='wood', col='#4a2a1a'))
    P.append(plate('lamina', [(-.02, 0), (.032, 0), (.055, .12), (.052, .32), (.012, .43), (-.02, .33)], .012, at=tuple(w + V(0, -.02, .065)), R=eul(12, 0, 0) @ eul(0, 0, 62), bone='hand.R', paint='metal', tint='#93a09c', rust=.45, seed=3, res=1.2))
    w = V(.365, -.21, .60); P.append(loft('cabo_g', [(w + V(0, .02, -.12), 0, 0), (w + V(0, .018, -.11), .018, .018), (w + V(0, -.03, .16), .012, .012), (w + V(0, -.045, .24), .03, .014)], n=6, bone='hand.L', paint='metal', tint='#8a9490', rust=.5))
    for j in range(3): x = (j - 1) * .036; P.append(loft(f'dente{j}', [(w + V(x * .7, -.045, .235), .011, .011), (w + V(x * 1.1, -.052, .29), .012, .011), (w + V(x, -.04, .42), 0, 0)], n=4, bone='hand.L', paint='metal', tint='#a0aaa6', rust=.35, angle=80))
    # espeto atravessado, com cebola e pimentão
    a, b = V(-.33, .22, 1.06), V(.24, .0, .52); d = (b - a) / np.linalg.norm(b - a); P.append(loft('espeto', [(a - d * .10, 0, 0), (a - d * .09, .011, .011), (b, .011, .011), (b + d * .14, 0, 0)], n=5, bone=B, paint='wood', col='#7a5a34'))
    P.append(lathe('cebola', [(0, -.04), (.055, -.025), (.07, 0), (.05, .03), (0, .045)], at=tuple(a + d * .02), R=zto(d), n=8, bone=B, paint='skin', col='#b28ab0', col2='#4a2850')); P.append(lathe('tomate', [(0, -.035), (.05, -.025), (.062, .0), (.05, .025), (0, .035)], at=tuple(a + d * .1), R=zto(d), n=8, bone=B, paint='skin', col='#a83020', col2='#3a0a08')); return P
bones = humanoid(hip=.55, chest=.68, neck=.9, head=.93, sh=(.235, -.03, .76), el=(.37, .03, .63), wr=(.345, -.17, .60), legx=.15, knee=.3, extra=[('olhos', 'hips', (0, -.1, .92), (0, -.3, .95))])
def idle(t): b = S_(t, 2); return {'hips': (2 * b, 4 * S_(t), 0), 'arm.R': (6 * b, 0, 0), 'arm.L': (6 * S_(t, 2, .3), 0, 0), 'olhos': (0, 0, 12 * S_(t))}, (0, 0, .008 * b)
def walk(t): a = S_(t); return {'hips': (10, 15 * a, 6 * a), 'thigh.R': (-42 * a, -10 * a, 0), 'thigh.L': (42 * a, -10 * a, 0), 'shin.R': (38 * max(0, S_(t, 1, .22)), 0, 0), 'shin.L': (38 * max(0, S_(t, 1, .72)), 0, 0), 'arm.R': (-20 + 18 * a, 0, 0), 'arm.L': (-20 - 18 * a, 0, 0)}, (0, 0, .05 * abs(S_(t, 1, .25)))
anims = dict(idle=(1.6, 1, idle), walk=(.62, 1, walk), attack=(.8, 0, [(0, {}), (.38, {'hips': (-22, 0, -22), 'arm.R': (-110, 0, -20), 'fore.R': (-30, 0, 0), 'arm.L': (20, 0, 0)}, (0, .08, .06)), (.58, {'hips': (30, 0, 26), 'arm.R': (20, 0, 26), 'fore.R': (20, 0, 0), 'arm.L': (-40, 0, 0)}, (0, -.18, .02)), (.7, {'hips': (30, 0, 26), 'arm.R': (20, 0, 26)}, (0, -.18, 0)), (1, {})]),
    hit=(.35, 0, [(0, {}), (.35, {'hips': (-30, 0, 20), 'arm.R': (-30, 0, -30), 'arm.L': (-30, 0, 30)}, (0, .1, .06)), (1, {})]), die=(1., 0, [(0, {}), (.3, {'hips': (-50, 0, 30), 'arm.R': (-80, 0, -40), 'arm.L': (-80, 0, 40), 'thigh.R': (-40, 0, 0), 'thigh.L': (-20, 0, 0)}, (0, .14, .16)), (.75, {'hips': (-92, 0, 24), 'arm.R': (-30, 0, -50), 'arm.L': (-30, 0, 50), 'thigh.R': (-30, 0, -20), 'thigh.L': (-34, 0, 20)}, (0, .2, -.3)), (.86, {'hips': (-92, 0, 24), 'arm.R': (-30, 0, -50), 'arm.L': (-30, 0, 50), 'thigh.R': (-50, 0, -20), 'thigh.L': (-54, 0, 20)}, (0, .2, -.24)), (1, {'hips': (-92, 0, 24), 'arm.R': (-30, 0, -60), 'arm.L': (-30, 0, 60), 'thigh.R': (-24, 0, -20), 'thigh.L': (-28, 0, 20)}, (0, .2, -.3))]))
if __name__ == '__main__': build('frango', parts(), bones, 512, anims=anims, ao_dist=.22)
