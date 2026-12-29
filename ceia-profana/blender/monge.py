"""Monge de Cera: cabeça de vela derretida, hábito de juta, livro de receitas proibidas."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *; from mats import *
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
def parts():
    P = []
    def melt(p): a = math.atan2(p[0], -p[1]); t = max(0, (p[2] - 1.9) / .2); p[2] += t * (.03 * math.sin(a * 2 + .7) + .028 * math.sin(a * 3 + 2)); k = 1 + .045 * math.sin(a * 5 + p[2] * 3); p[0] *= k; p[1] *= k; return p
    P.append(loft('vela', [((0, 0, 1.50), .135, .13), ((0, 0, 1.6), .15, .145), ((0, -.005, 1.72), .16, .155), ((0, 0, 1.84), .158, .15), ((0, 0, 1.96), .15, .145), ((0, 0, 2.08), .142, .138), ((0, 0, 2.095), .11, .105), ((0, 0, 2.03), .05, .05), ((0, 0, 2.02), 0, 0)], n=14, bone=H, paint='wax', deform=melt, res=1.6, angle=70))
    for i, (a, z0, z1, r) in enumerate(((28, 2.06, 1.80, .03), (62, 2.05, 1.66, .034), (108, 2.07, 1.86, .03), (150, 2.06, 1.62, .036), (205, 2.07, 1.75, .032), (250, 2.05, 1.70, .034), (292, 2.06, 1.60, .036), (330, 2.07, 1.90, .026))):
        o = V(math.sin(rad(a)), -math.cos(rad(a)), 0) * .148; P.append(loft(f'pingo{i}', [(o + V(0, 0, z1 - .02), 0, 0), (o * 1.09 + V(0, 0, z1), r * .95, r * .8), (o * 1.06 + V(0, 0, z1 + .06), r * .85, r * .7), (o * .99 + V(0, 0, (z0 + z1) / 2 + .03), r * .6, r * .5), (o * .93 + V(0, 0, z0), r * .5, r * .5)], n=6, bone=H, paint='skin', col='#dccb9c', col2='#8a6a40', front=tuple(o), wr=.3, angle=70))
    P.append(loft('pavio', [((0, 0, 2.02), .012, .012), ((.008, 0, 2.15), .009, .009)], n=4, bone=H, paint='black'))
    for i in range(2): P.append(plate(f'chama{i}', [(0, 2.11), (.045, 2.15), (.062, 2.21), (.05, 2.28), (.022, 2.36), (.004, 2.47), (-.02, 2.37), (-.052, 2.28), (-.06, 2.21), (-.042, 2.15)], 0, R=eul(0, 0, i * 90), bone='chama', paint='flame', glow=1., two=True, res=1.1))
    for s in (-1, 1): P.append(plate('brasa' + 'RL'[s > 0], [(s * .078 + .017 * math.sin(k * 1.257), 1.80 + .021 * math.cos(k * 1.257)) for k in range(5)], 0, at=(0, -.1405, 0), bone=H, paint='glowp', a='#ff7a18', b='#ffe9a0', glow=1.))
    P.append(loft('capuz', [((0, .03, 1.36), .27, .21), ((0, .02, 1.46), .265, .225), ((0, .03, 1.545), .225, .20), ((0, .03, 1.58), .19, .17), ((0, .03, 1.53), .155, .14)], n=12, bone='chest', paint='habit', res=1.05)); P.append(loft('capuz_t', [((0, .19, 1.50), .15, .06), ((0, .28, 1.38), .14, .08), ((0, .31, 1.22), .09, .05), ((0, .32, 1.08), 0, 0)], n=8, bone='chest', paint='habit'))
    P.append(weigh(loft('habito', [((0, .04, 0), .42, .38), ((0, .03, .25), .355, .32), ((0, .02, .6), .295, .255), ((0, .01, .95), .245, .20), ((0, 0, 1.18), .275, .215), ((0, .01, 1.35), .285, .2), ((0, .02, 1.46), .2, .16)], n=14, paint='habit'), lambda v: skirt(1., .1)(v) if v[2] < 1. else {'chest': min(1, (v[2] - .95) / .2), 'hips': 1 - min(1, (v[2] - .95) / .2)}))
    P.append(loft('corda', [((0, .01, .945), .262, .215), ((0, .01, .995), .262, .215)], n=14, bone='hips', paint='rope', res=1.1)); P.append(loft('corda_p', [((-.08, -.255, .36), .02, .02), ((-.08, -.262, .40), .03, .03), ((-.085, -.24, .66), .016, .016), ((-.08, -.215, .96), .018, .018)], n=5, bone='hips', paint='rope'))
    wR, wL = V(-.20, -.40, 1.075), V(.20, -.40, 1.075); eR, eL = V(-.40, -.02, 1.09), V(.40, -.02, 1.09)
    P += hand('R', wR, (.35, -1, .05), (.1, .1, 1), 'hand.R', 'waxhand', 1.3, curl=(6, 12), long=1.25); P += hand('L', wL, (-.35, -1, .05), (-.1, .1, 1), 'hand.L', 'waxhand', 1.3, curl=(6, 12), long=1.25)
    for s, e, w, k in (('.R', eR, wR, -1), ('.L', eL, wL, 1)): S = V(k * .27, .01, 1.36); d = (w - e) / np.linalg.norm(w - e); P.append(loft('manga' + s, [(S + V(-k * .06, 0, .02), .1, .11), (S * .5 + e * .5, .105, .115), (e, .11, .115), (e * .4 + w * .6, .135, .15), (w - d * .02, .155, .175)], n=9, bone=['arm' + s, 'arm' + s, {'arm' + s: .5, 'fore' + s: .5}, 'fore' + s, 'fore' + s], paint='habit', two=True)); P.append(loft('pulso' + s, [(e, .04, .04), (w, .038, .036)], n=6, bone='fore' + s, paint='waxhand'))
    c = V(0, -.55, 1.2); T = eul(34, 0, 0)
    for s in (-1, 1): P.append(plate('capa_l' + 'RL'[s > 0], [(0, -.165), (s * .255, -.165), (s * .255, .165), (0, .165)], .022, at=tuple(c), R=T @ eul(-90, 0, 0) @ eul(0, s * 14, 0) @ eul(0, 0, 0), bone='livro', paint='leather', col='#6a2230')); P.append(plate('folhas' + 'RL'[s > 0], [(0, -.15), (s * .235, -.15), (s * .235, .15), (0, .15)], .036, at=tuple(c + V(0, -.012, .024)), R=T @ eul(-90, 0, 0) @ eul(0, s * 12, 0), bone='livro', paint='page', res=1.5))
    return P
@painter
def waxhand(c): PAINT['skin'](c, col='#dccb9c', col2='#7a5c38', seed=6, wr=.6)
@painter
def flame(c): d = np.abs(c.u - .5) * 2; c.col(rgb('#ff5a10'), rgb('#ffe27a'), sm(.95, .2, d + c.v * .55)); c.over(V(1, 1, .92), sm(.62, .1, d + np.abs(c.v - .22) * 1.4)); c.over(rgb('#2a50ff'), sm(.16, .0, c.v) * .6)
bones = humanoid(hip=.96, chest=1.12, neck=1.48, head=1.5, sh=(.27, .01, 1.36), el=(.40, -.02, 1.09), wr=(.19, -.42, 1.12), legx=.13, knee=.5, extra=[('chama', 'head', (0, 0, 2.1), (0, 0, 2.4)), ('livro', 'chest', (0, -.5, 1.15), (0, -.7, 1.2))])
def idle(t): b = S_(t); return {'chest': (1.2 * b, 0, 1.5 * S_(t, 1, .2)), 'head': (7 + 2.5 * S_(t, 1, .3), 3 * S_(t, 1, .1), 5 * S_(t, 1, .6)), 'chama': (9 * S_(t, 3, .1), 11 * S_(t, 4), 0), 'livro': (1.5 * b, 0, 0)}, (0, 0, .005 * b)
def talk(t): b = S_(t); return {'chest': (2 * b, 0, 4 * S_(t, 1, .2)), 'head': (3 + 5 * S_(t, 3, .3), 6 * S_(t, 2, .1), 9 * S_(t, 1, .6)), 'chama': (14 * S_(t, 5, .1), 16 * S_(t, 6), 0), 'arm.R': (-10 - 8 * S_(t, 2), 0, -12), 'fore.R': (-24 - 12 * S_(t, 2, .2), 0, 0), 'livro': (2 * b, 0, 0)}, (0, 0, .006 * b)
anims = dict(idle=(3., 1, idle), talk=(2.4, 1, talk))
if __name__ == '__main__': build('monge', parts(), bones, 512, anims=anims)
