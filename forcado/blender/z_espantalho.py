"""Espantalho de treino do canil: uma quintana de palha. Gira no poste, tem um saco de areia num braço, um mangual nas costas e os escudos das quatro casas pendurados."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *; from mats import *; from anima import *
ATLAS = np.asarray(Image.open(os.path.join(OUT, 't_zon_brasoes.png')).convert('RGBA').resize((2048, 1024), Image.BICUBIC), float) / 255
@painter
def brasao(c, cel=0):
    u, v = (cel % 4 + .06 + c.u * .88) / 4, (cel // 4 + 1 - (.015 + c.v * .945)) / 2; a = ATLAS[np.clip((v * 1024).astype(int), 0, 1023), np.clip((u * 2048).astype(int), 0, 2047)]; c.C = a[:, :3] * 1.5; c.mul(.7 + .6 * c.noise(26)); blotch(c, 14, .45, 3); d = np.minimum(np.minimum(c.u, 1 - c.u), np.minimum(c.v, 1 - c.v)); c.dark(sm(.03, 0, d), .5)
@painter
def palha(c, seed=0):
    f = c.streak(90, 5, 3, seed); c.col(rgb('#5a4420') * .55, rgb('#c9a552') * 1.25, sm(.3, .7, f)); c.H += .012 * f; c.dark(sm(.55, .7, c.noise(12, 4, seed)), .55)
@painter
def estopa(c, col='#8f7a4e', cara=False, seed=0):
    a = rgb(col); c.col(a * .45, a * 1.2, sm(.3, .7, c.noise(9, 4, seed))); t = np.sin(c.s * 320) * np.sin(c.t * 320); c.mul(1 + .20 * t); c.H += .003 * t; blotch(c, 16, .7, seed); c.dark(sm(.10, 0, c.v * c.h) + sm(.92, 1., c.v), .5)
    if cara:                                        # olhos em cruz e boca costurada
        x, z = c.x, c.z; k = c.y < 0; lin = lambda ax, az, bx_, bz, w: sm(w, w * .45, np.hypot(x - ax - (bx_ - ax) * np.clip(((x - ax) * (bx_ - ax) + (z - az) * (bz - az)) / ((bx_ - ax) ** 2 + (bz - az) ** 2), 0, 1), z - az - (bz - az) * np.clip(((x - ax) * (bx_ - ax) + (z - az) * (bz - az)) / ((bx_ - ax) ** 2 + (bz - az) ** 2), 0, 1))) * k
        for s_ in (-1, 1): c.dark(lin(s_ * .115, 1.90, s_ * .045, 1.83, .014), .97); c.dark(lin(s_ * .045, 1.90, s_ * .115, 1.83, .014), .97)
        c.dark(lin(-.10, 1.735, .11, 1.755, .012), .97); [c.dark(lin(q, 1.715, q + .008, 1.775, .008), .95) for q in np.linspace(-.09, .10, 7)]
bones = [('root', None, (0, 0, 0), (0, 0, .2)), ('hips', 'root', (0, 0, .30), (0, 0, .7)), ('chest', 'hips', (0, 0, 1.05), (0, 0, 1.5)), ('head', 'chest', (0, 0, 1.62), (0, 0, 1.95)), ('mang', 'chest', (0, .16, 1.46), (0, .16, 2.4)), ('ponta', 'mang', (0, .16, 2.95), (0, .16, 3.4)),
         ('bola', 'chest', (-1.18, 0, 1.44), (-1.18, 0, 1.0)), ('esc.F', 'chest', (-.80, -.07, 1.40), (-.80, -.07, 1.0)), ('esc.T', 'chest', (-.38, -.09, 1.40), (-.38, -.09, 1.1)), ('esc.R', 'chest', (.38, -.09, 1.40), (.38, -.09, 1.1)), ('esc.L', 'chest', (.82, -.07, 1.40), (.82, -.07, 1.0))]
ESC = [(.06, .96), (.94, .96), (.94, .50), (.86, .28), (.70, .12), (.5, .015), (.30, .12), (.14, .28), (.06, .50)]
def viga(nm, a, b, w, bone, paint='wood', n=4, **k): return loft(nm, [(a, 0, 0), (a, w, w), (b, w * .92, w * .92), (b, 0, 0)], n=n, bone=bone, paint=paint, **k)
def parts():
    P = [viga('cruz1', (-.75, 0, .07), (.75, 0, .07), .085, 'root', phase=.5), viga('cruz2', (0, -.75, .06), (0, .75, .06), .08, 'root', phase=.5), loft('soco', [((0, 0, .08), .17, .17), ((0, 0, .34), .13, .13), ((0, 0, .36), .06, .06)], n=8, bone='root', paint='wood')]
    P += [viga('esc%d' % i, (math.cos(a) * .55, math.sin(a) * .55, .10), (math.cos(a) * .09, math.sin(a) * .09, .36), .045, 'root') for i, a in enumerate((0, 1.57, 3.14, 4.71))]
    P += [loft('poste', [((0, 0, .30), .075, .075), ((0, .01, .9), .07, .07), ((0, .02, 1.62), .065, .065)], n=7, bone='hips', paint='wood'), loft('eixo', [((0, 0, .36), .13, .13), ((0, 0, .44), .13, .13), ((0, 0, .45), 0, 0)], n=9, bone='hips', paint='metal', rust=.8)]
    sh = lambda u, v: 1 + .07 * math.sin(u * 12.6 + v * 5) + .05 * math.sin(u * 25 + 2)
    P += [loft('saia', [((0, 0, .60), .36, .30), ((0, 0, .72), .31, .26), ((0, 0, .92), .21, .18), ((0, 0, .98), .19, .16)], n=11, bone='hips', paint='palha', shape=lambda u, v: 1 + .16 * math.sin(u * 37) * (1 - v), two=True, seed=3)]
    P += [loft('corpo', [((0, 0, .90), .17, .15), ((0, -.01, 1.0), .25, .21), ((0, -.02, 1.18), .29, .24), ((0, 0, 1.36), .27, .21), ((0, 0, 1.50), .19, .15), ((0, 0, 1.58), .08, .08)], n=11, bone=['hips', {'hips': .6, 'chest': .4}, 'chest', 'chest', 'chest', 'chest'], paint='estopa', shape=sh, res=1.2, seed=1), loft('corda', [((0, 0, .97), .235, .20), ((0, 0, 1.0), .265, .225), ((0, 0, 1.03), .245, .21)], n=11, bone='hips', paint='leather', col='#6a4a26')]
    P += [viga('trave', (-1.24, 0, 1.46), (1.0, 0, 1.43), .062, 'chest', n=6)] + [loft('manga%d' % k, [((k * .22, 0, 1.45), .13, .14), ((k * .42, 0, 1.45), .115, .12), ((k * .60, 0, 1.44), .13, .13)], n=8, bone='chest', paint='estopa', col='#6d3a30', two=True, seed=5 + k, shape=lambda u, v: 1 + .12 * math.sin(u * 31) * v) for k in (-1, 1)]
    P += [loft('punho%d' % k, [((k * .56, 0, 1.44), .07, .07), ((k * .66, 0, 1.44), .12, .12), ((k * .78, 0, 1.43), .15, .15)], n=8, bone='chest', paint='palha', two=True, seed=k, shape=lambda u, v: 1 + .25 * math.sin(u * 44) * v) for k in (-1, 1)]
    P += [loft('gola', [((0, 0, 1.50), .27, .22), ((0, 0, 1.60), .14, .13), ((0, 0, 1.68), .16, .15)], n=11, bone='chest', paint='palha', two=True, seed=8, shape=lambda u, v: 1 + .2 * math.sin(u * 31) * (1 - v))]
    P += [loft('cabeca', [((0, 0, 1.60), .07, .07), ((0, -.01, 1.66), .15, .14), ((0, -.02, 1.80), .20, .185), ((0, -.01, 1.93), .185, .17), ((.02, .01, 2.04), .10, .10), ((.03, .01, 2.07), .055, .055), ((.05, .02, 2.15), .10, .09), ((.06, .02, 2.19), 0, 0)], n=11, bone='head', paint='estopa', cara=True, res=1.7, col='#a08a5c', shape=lambda u, v: 1 + .04 * math.sin(u * 25))]
    # coroa de lata torta, sobra de algum nobre
    P += [loft('coroa', [((.015, .0, 1.93), .20, .185, (.1, .05, 1)), ((.02, .0, 2.0), .205, .19, (.1, .05, 1))], n=10, bone='head', paint='metal', tint='#b08a3a', rust=.55, two=True)] + [loft('dente%d' % i, [((.02 + math.sin(a) * .20, -math.cos(a) * .185, 1.99), .035, .012), ((.02 + math.sin(a) * .225, -math.cos(a) * .21, 2.11), 0, 0)], n=4, bone='head', paint='metal', tint='#b08a3a', rust=.5, front=(math.sin(a), -math.cos(a), 0)) for i, a in enumerate((0, 1.05, 2.1, 3.14, 4.2))]
    # saco de areia na ponta do braço direito
    P += [loft('cordinha', [((-1.18, 0, 1.44), .018, .018), ((-1.18, 0, 1.20), .018, .018)], n=4, bone='bola', paint='leather'), loft('saco', [((-1.18, 0, 1.24), .04, .04), ((-1.18, 0, 1.18), .10, .10), ((-1.18, 0, 1.02), .20, .19), ((-1.18, 0, .86), .19, .19), ((-1.18, 0, .77), .09, .09), ((-1.18, 0, .75), 0, 0)], n=9, bone='bola', paint='estopa', col='#7a6748', seed=9, shape=sh)]
    # mangual: vara comprida com um porrete ferrado preso por elo
    P += [loft('vara', [((0, .16, 1.36), .05, .05), ((0, .16, 2.2), .042, .042), ((0, .16, 2.95), .04, .04)], n=6, bone='mang', paint='wood'), loft('elo', [((0, .16, 2.92), .055, .055), ((0, .16, 3.0), .055, .055)], n=6, bone='ponta', paint='metal'), loft('porrete', [((0, .16, 2.98), .045, .045), ((0, .16, 3.06), .085, .085), ((0, .16, 3.42), .105, .105), ((0, .16, 3.5), .08, .08), ((0, .16, 3.51), 0, 0)], n=7, bone='ponta', paint='wood', col='#5a3a24')] + [loft('cinta%d' % i, [((0, .16, z), r, r), ((0, .16, z + .05), r, r)], n=7, bone='ponta', paint='metal', rust=.8) for i, (z, r) in enumerate(((3.1, .10), (3.34, .113)))]
    P += [loft('ferro_mang', [((-.10, .16, 1.46), .05, .05, (1, 0, 0)), ((.10, .16, 1.46), .05, .05, (1, 0, 0))], n=7, bone='chest', paint='metal')]
    for i, (b, x, y, z, k, g) in enumerate((('esc.F', -.80, -.10, 1.05, .46, 5), ('esc.T', -.38, -.24, 1.00, .42, -6), ('esc.R', .38, -.24, 1.02, .42, 4), ('esc.L', .82, -.10, 1.03, .46, -5))):
        P += [plate('escudo%d' % i, [((a - .5) * k, (c - .5) * k) for a, c in ESC], .035, at=(x, y - .03, z), R=eul(0, g, 0), bone=b, paint='brasao', cel=i, res=2.1, angle=30)] + [loft('tira%d%d' % (i, q), [((x + q * k * .36, y - .01, z + k * .42), .012, .008), ((x + q * .05, -.06, 1.47), .012, .008)], n=4, bone=b, paint='leather') for q in (-1, 1)]
    return P
# ------------------------------------------------------------------ clipes
sua = lambda x: 0. if x <= 0 else 1. if x >= 1 else x * x * (3 - 2 * x)
def idle(t): return {'hips': (1.2 * S(t / 4.), 1.6 * S(t / 4., .2), 5 * S(t / 4., .1)), 'chest': (1.5 * S(t / 4., .3), 1.2 * S(t / 4., .45), 3 * S(t / 4., .15)), 'head': (6 + 3 * S(t / 4., .5), 5 * S(t / 4., .35), 8 * S(t / 4., .3)), 'mang': (-24 + 1.5 * S(t / 4., .4), 0, 0), 'ponta': (-150 + 4 * S(t / 4., .6), 0, 0)}, (0, 0, 0)
def varre(t):
    """torce para trás devagar, segura, solta: o saco cruza a frente em 1,09 s e o boneco termina a volta"""
    a = -118 * sua(t / .78) - 10 * sua((t - .78) / .16) if t < .94 else (-128 + 218 * ((t - .94) / .15) ** 1.3 if t < 1.09 else 90 + 270 * (1 - (1 - min(1, (t - 1.09) / .86)) ** 2.3)); k = sua(t / .8) * (t < .94) + (1 - sua((t - 1.2) / .6)) * (t >= .94); r = .5 * k * (.05 if t < .94 else 0)
    tr = math.sin(t * 70) * .9 * sua((t - .55) / .2) * (t < .94); return {'hips': (0, -9 * k * (1 if t < .94 else -1), a + tr), 'chest': (0, 0, 14 * k * (-1 if t < .94 else 1)), 'head': (6, 0, -20 * k * (-1 if t < .94 else 1)), 'mang': (-24 + 6 * k, 0, 0), 'ponta': (-150, 0, 0), 'bola': (0, (34 if t > .94 else -12) * k, 0)}, (0, 0, 0)
desce = arrasta(chaves([(0, {'mang': (-24, 0, 0), 'ponta': (-150, 0, 0), 'head': (6, 0, 0)}), (.55, {'mang': (-62, 0, 0), 'ponta': (-96, 0, 0), 'hips': (-9, 0, 0), 'chest': (-12, 0, 0), 'head': (-8, 0, 0)}), (.88, {'mang': (-76, 0, 0), 'ponta': (-70, 0, 0), 'hips': (-12, 0, 0), 'chest': (-16, 0, 0), 'head': (-14, 0, 0)}), (1.0, {'mang': (-80, 0, 0), 'ponta': (-62, 0, 0), 'hips': (-12.5, 0, 0), 'chest': (-17, 0, 0), 'head': (-14, 0, 0)}),
    (1.16, {'mang': (92, 0, 0), 'ponta': (20, 0, 0), 'hips': (9, 0, 0), 'chest': (16, 0, 0), 'head': (22, 0, 0)}, None, 'acel'), (1.27, {'mang': (84, 0, 0), 'ponta': (12, 0, 0), 'hips': (10, 0, 0), 'chest': (15, 0, 0), 'head': (12, 0, 0)}, None, 'freia'), (1.5, {'mang': (90, 0, 0), 'ponta': (22, 0, 0), 'hips': (8, 0, 0), 'chest': (13, 0, 0), 'head': (14, 0, 0)}), (2.1, {'mang': (-24, 0, 0), 'ponta': (-150, 0, 0), 'head': (6, 0, 0)})]), {'head': .04})
def dor(t): k = math.exp(-t * 5.) * (1 - sua((t - .4) / .15)); a = t * 24; return {'hips': (-16 * k * math.cos(a), 5 * k * math.sin(a * .8), 10 * k * math.sin(a * .7)), 'chest': (-12 * k * math.cos(a - .5), 0, 14 * k * math.sin(a * .6)), 'head': (6 + 26 * k * math.cos(a - 1.1), 0, 12 * k * math.sin(a)), 'mang': (-24 + 9 * k * math.cos(a - .8), 0, 0), 'ponta': (-150 + 26 * k * math.sin(a), 0, 0)}, (0, 0, 0)
anims = {'idle': (4., 1, idle), 'varre': (2., 0, varre), 'desce': (2.1, 0, desce), 'dor': (.55, 0, dor)}
if __name__ == '__main__': build('z_espantalho', parts(), bones, 512, anims=anims, expo=.22)
