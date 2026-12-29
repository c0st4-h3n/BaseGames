"""Bispo Abissal: peixe-tamboril de mitra e báculo de espinha."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *; from mats import *
H = 'head'; HC = V(0, -.04, 1.80)

@painter
def fishskin(c):
    PAINT['skin'](c, col='#4f7a62', col2='#14261f', seed=5, wr=1.6); f = -(c.y - HC[1]); z = c.z - HC[2]
    c.over(rgb('#8f9a6e') * (.6 + .8 * c.noise(14)[:, None]), sm(.02, -.22, z) * .75)                       # barriga pálida
    w = c.noise((16, 16, 16), 4, 3); c.H += .03 * sm(.58, .72, w); c.mul(1 + .8 * sm(.62, .75, w)); c.dark(sm(.5, .58, w) * sm(.64, .58, w), .5)   # verrugas
    c.over(rgb('#7a2430') * (.5 + c.noise(30)[:, None]), sm(.25, .33, f) * .8)                                # gengiva
    for s in (-1, 1): d = np.linalg.norm(c.p - (HC + V(s * .235, -.2, .17)), axis=1); c.dark(sm(.15, .08, d), .85); c.H += .03 * sm(.035, 0, np.abs(d - .115))
    for i in range(4):                                                                                       # guelras
        d = np.abs((c.y - HC[1]) - .02 - i * .045 - .03 * np.cos(z * 9)) + (np.abs(z + .04) > .15) * 9 + (np.abs(c.x) < .2) * 9; c.H -= .016 * sm(.016, 0, d); c.dark(sm(.016, .004, d), .85)
@painter
def mouthin(c): c.col(rgb('#3a0d18'), rgb('#7a2230'), c.noise(16)); c.mul(sm(-.02, .3, -(c.y - HC[1])) * .9 + .06); blotch(c, 20, .6)
@painter
def mitre(c):
    PAINT['cloth'](c, col='#7a2a3c', col2='#2c0c18', folds=2, amp=.01, fray=False, seed=4); g = rgb('#c2a04e'); x = ((c.u + .25) % .5 - .25) * c.w; t = c.t
    m = np.maximum(sm(.05, .044, t), sm(.024, .018, np.abs(x)) * (t < .52)); top = np.maximum(sm(.03, .022, np.abs(c.v - 1) * c.h), 0); m = np.maximum(m, top)
    cz = .27; fish = np.minimum(np.maximum(np.abs(t - cz) - .011, np.abs(x) - .12), 9)                            # espinha de peixe bordada
    for i in range(-3, 4):
        q = np.abs(x - i * .032 - .0) + 0; fish = np.minimum(fish, np.maximum(np.abs(q) - .006, np.abs(t - cz) - (.05 - abs(i) * .008)))
    m = np.maximum(m, sm(.006, -.002, fish)); c.over(g[None] * (.45 + 1.1 * c.noise(34, 3, 5))[:, None], m); c.H += .012 * m; c.dark(sm(.02, 0, np.abs(t - .062)), .6); grime(c, .5, 9)
@painter
def robe(c):
    def pat(c):
        cx, cy, rid, _ = c.cells(.15, .19); d = np.abs(cx) * .75 + np.abs(cy) * .85; c.over(rgb('#8a5a86') * (.5 + c.noise(26)[:, None]), sm(.05, 0, np.abs(d - .62)) * .55 + sm(.2, .12, np.hypot(cx, cy)) * .5)
    PAINT['cloth'](c, col='#5c2c5e', col2='#1c0a20', folds=11, amp=.045, trim='#b08f45', trimw=.10, seed=8, pattern=pat)
    x = (c.u * 26) % 1 * 2 - 1; d = np.hypot(x * .045, (c.t - .05)); m = sm(.03, .024, d) * (c.t < .1); c.dark(m, .75)
@painter
def cope(c):
    PAINT['cloth'](c, col='#356a62', col2='#0d2321', folds=8, amp=.04, trim='#b89a50', trimw=.06, seed=14)
    e = np.minimum(c.u, 1 - c.u) * c.w; m = sm(.062, .055, e); c.over(rgb('#b89a50') * (.45 + 1.1 * c.noise(34)[:, None]), m); c.H += .01 * m; c.dark(sm(.014, 0, np.abs(e - .064)), .7)
    cx, cy, rid, _ = c.cells(.1, .085); d = np.hypot(cx, cy + .9) ; c.H += .015 * sm(1.7, .6, d) * (1 - m); c.dark(sm(.16, 0, np.abs(d - 1.55)) * (1 - m), .5)      # escamas no manto
@painter
def cope_in(c): PAINT['cloth'](c, col='#5a1c34', col2='#1a0710', folds=8, amp=.03, seed=15)
@painter
def stole(c):
    PAINT['cloth'](c, col='#b59a58', col2='#54401c', folds=1, amp=.004, seed=17); d = np.minimum(c.u, 1 - c.u) * c.w; c.over(rgb('#5a1626'), sm(.022, .014, d) * .9)
    yy = (c.t % .26) - .13; x = (c.u - .5) * c.w; f = np.maximum(np.abs(x) - .007, np.abs(yy) - .085)
    for i in range(-3, 4): f = np.minimum(f, np.maximum(np.abs(yy - i * .022) - .004, np.abs(x) - (.042 - abs(i) * .008)))
    c.over(rgb('#3a1018'), sm(.004, -.001, f) * .95)

def parts():
    P = []; X = lambda f, r: (tuple(HC + V(0, -f, 0)), *r)
    def jaw(p):
        f = -(p[1] - HC[1]); z = p[2] - HC[2]
        if f > .1 and z < 0: p[1] -= .09 * min(1, (f - .1) / .2); p[2] -= .03 * min(1, (f - .1) / .2)
        if f > .1 and z > .1: p[1] += .05
        return p
    rings = [((0, HC[1] + .26, HC[2] - .1), .14, .15), ((0, HC[1] + .14, HC[2] - .03), .27, .27), ((0, HC[1] - .02, HC[2]), .345, .315), ((0, HC[1] - .17, HC[2] - .01), .35, .30), ((0, HC[1] - .285, HC[2] - .035), .31, .235), ((0, HC[1] - .325, HC[2] - .045), .285, .20)]
    P.append(loft('cabeca', rings, n=14, bone=H, paint='fishskin', lv=1.7, front=(0, 0, 1), deform=jaw, res=1.45, angle=75))
    P.append(loft('boca', [((0, HC[1] - .325, HC[2] - .045), .285, .20), ((0, HC[1] - .26, HC[2] - .045), .235, .155), ((0, HC[1] - .1, HC[2] - .04), .15, .1), ((0, HC[1] - .02, HC[2] - .03), 0, 0)], n=14, bone=H, paint='mouthin', lv=.55, front=(0, 0, 1), deform=jaw, inside=True, angle=80))
    # dentes
    for up, N, L in ((1, 9, .125), (0, 11, .165)):
        for i in range(N):
            a = rad(-72 + 144 * i / (N - 1)) + (0 if up else math.pi); r = V(math.sin(a) * .272 * (1 if up else -1) * (1 if up else 1), 0, math.cos(a) * .185); b = jaw(HC + V(0, -.315, -.045) + r)
            k = L * (.62 + .38 * abs(math.sin(i * 2.7 + 1))) * (1.15 if i in (2, N - 3) else 1); d = V(-r[0] * .35, -.16 - .1 * (i % 2), -1 if up else 1); d /= np.linalg.norm(d)
            P.append(loft(f'dente{up}{i}', [(b - d * .03, .017, .014), (b + d * k * .5, .0115, .01), (b + d * k, 0, 0)], n=4, bone=H, paint='bone', col='#d6d3a2', seed=i, res=1.2, angle=80))
    for s in (-1, 1): P.append(eye('olho' + 'RL'[s > 0], tuple(HC + V(s * .215, -.185, .16)), (s * .34, -.95, -.02), .083, H, ('#f2ff52', '#4f8a14'), slit=.75))
    for s in (-1, 1): P.append(lid('palpebra' + 'RL'[s > 0], tuple(HC + V(s * .215, -.185, .16)), (s * .34, -.95, -.02), .083, H, 'fishskin', tilt=s * 34, cut=.04))
    # isca luminosa
    pts = [HC + V(0, -.12, .28), HC + V(.015, -.24, .43), HC + V(.02, -.44, .50), HC + V(.0, -.62, .42), HC + V(-.005, -.68, .30)]
    P.append(loft('haste', [(tuple(p), r, r) for p, r in zip(pts, (.032, .02, .014, .012, .014))], n=5, bone=[H, H, {H: .5, 'lure': .5}, 'lure', 'lure'], paint='skin', col='#4f7a62', front=(1, 0, 0)))
    P.append(lathe('isca', [(0, -.075), (.04, -.055), (.062, 0), (.045, .045), (.014, .07), (0, .072)], at=tuple(pts[-1] + V(0, 0, -.05)), n=8, bone='lure', paint='glowp', a='#0a9a78', b='#8dffd8', r=.9, glow=1., res=1.5))
    # barbatanas laterais = gola
    for s in (-1, 1):
        rows = [[HC + V(s * (.27 + .02 * k), .07 + .04 * k, -.2 + .11 * j) + V(s, .55, .12 * (j - 2)) * (k * (.115 + .03 * math.sin(j * 1.5 + 1) + (.055 if j % 2 else 0))) for k in range(3)] for j in range(5)]
        P.append(grid('barbatana' + 'RL'[s > 0], rows, bone=H, paint='finp', two=True, res=1.1))
    # mitra
    zb = HC[2] + .235; rows = []
    for r in range(4):
        row = []
        for j in range(13):
            a = 2 * math.pi * (j / 12 - .5); pk = abs(math.cos(a)) ** 1.3; hh = [0, .16, .16 + .16 * pk, .14 + .42 * pk][r]; w = [.215, .235, .225 - .0 * pk, .05 + .13 * (1 - pk)][r]; dd = [.19, .2, .165, .095][r]
            row.append((math.sin(a) * w, HC[1] + .05 - math.cos(a) * dd - .0, zb + hh))
        rows.append(row)
    P.append(grid('mitra', rows, bone=H, paint='mitre', lv=1.8, two=True, res=1.3, size=(1.3, .58)))
    for s in (-1, 1): P.append(plate('infula' + 'RL'[s > 0], [(-.045, 0), (.045, 0), (.055, -.5), (-.055, -.5)], .01, at=(s * .09, HC[1] + .27, zb + .03), R=eul(14, 0, 0), bone={H: .6, 'chest': .4}, paint='stole'))
    # vestes
    P.append(weigh(loft('batina', [((0, .05, .0), .50, .46), ((0, .04, .22), .43, .39), ((0, .02, .6), .335, .295), ((0, .01, .95), .27, .225), ((0, 0, 1.2), .30, .235), ((0, .01, 1.4), .31, .22), ((0, .02, 1.52), .2, .17)], n=16, paint='robe', res=.9), lambda v: skirt(1.0, .1)(v) if v[2] < 1.0 else {'chest': min(1, (v[2] - .95) / .2), 'hips': 1 - min(1, (v[2] - .95) / .2)}))
    P.append(weigh(loft('manto', [((0, .10, .16), .56, .50), ((0, .08, .55), .49, .42), ((0, .05, 1.0), .44, .35), ((0, .03, 1.32), .435, .31), ((0, .02, 1.48), .34, .25), ((0, .03, 1.58), .19, .18)], n=14, arc=(.60, 1.40), paint='cope', res=.95), lambda v: {'chest': 1.} if v[2] > 1.1 else {'chest': .5, 'hips': .5} if v[2] > .8 else skirt(1.0, .1, .5)(v)))
    q = loft('manto_in', [((0, .10, .16), .545, .485), ((0, .08, .55), .475, .405), ((0, .05, 1.0), .425, .335), ((0, .03, 1.32), .42, .295), ((0, .02, 1.48), .325, .235)], n=14, arc=(.60, 1.40), paint='cope_in', lv=.6, inside=True, res=.5); P.append(weigh(q, lambda v: {'chest': 1.} if v[2] > 1.1 else {'chest': .5, 'hips': .5} if v[2] > .8 else skirt(1.0, .1, .5)(v)))
    for s in (-1, 1):
        pr = [(1.5, .19), (1.38, .245), (1.2, .262), (.95, .25), (.6, .31), (.34, .385)]
        P.append(weigh(grid('estola' + 'RL'[s > 0], [[(s * .115 + dx + s * (1.5 - z) * .03, - y - .02, z) for dx in (-.062, .062)] for z, y in pr[::-1]], paint='stole', two=True), lambda v: {'chest': 1.} if v[2] > 1.1 else {'hips': 1.} if v[2] > .8 else {'hips': .75, 'thigh.' + ('L' if v[0] > 0 else 'R'): .25}))
    P.append(lathe('broche', [(.06, 0), (.055, .018), (.03, .03), (0, .034)], at=(0, -.235, 1.43), R=zto((0, -1, .15)), n=8, bone='chest', paint='metal', tint='#c2a04e', rust=.1))
    # braços e mangas
    eR, eL = V(-.58, .0, 1.16), V(.60, -.03, 1.17); pole = V(-.60, -.46, 1.17); hR, wR = grip('R', pole, (0, 0, 1), 'hand.R', 'fishhand', 1.35, long=1.15); P += hR
    wL = V(.60, -.36, 1.38); P += hand('L', wL, (.05, -.18, 1), (0, -1, -.15), 'hand.L', 'fishhand', 1.4, curl=(10, 16), spread=.32, long=1.5)
    for s, e, w, k in (('.R', eR, wR, -1), ('.L', eL, wL, 1)):
        S = V(k * .34, .01, 1.42); d = (w - e) / np.linalg.norm(w - e)
        P.append(loft('manga' + s, [(S, .12, .13), (S * .5 + e * .5, .125, .13), (e, .13, .13), (e * .4 + w * .6, .165, .175), (w - d * .015, .20, .22)], n=10, bone=['arm' + s, 'arm' + s, {'arm' + s: .5, 'fore' + s: .5}, 'fore' + s, 'fore' + s], paint='robe2', two=True))
        P.append(loft('punho' + s, [(e, .05, .05), (w, .046, .044)], n=6, bone='fore' + s, paint='fishhand'))
    # báculo: haste de osso com espinha enrolada
    P.append(loft('haste_b', [((pole[0], pole[1], .02), 0, 0), ((pole[0], pole[1], .05), .02, .02), ((pole[0], pole[1], .9), .022, .022), ((pole[0], pole[1], 1.75), .024, .024), ((pole[0], pole[1], 1.86), .034, .034)], n=6, bone='hand.R', paint='wood', col='#5a4632'))
    c0 = V(pole[0] + .02, pole[1], 2.13); cur = []
    for i in range(15): a = rad(-150 + i * 34); r = .245 * (1 - i / 17.5); cur.append(c0 + V(-math.cos(a) * r * -1, 0, math.sin(a) * r))
    cur = [V(pole[0], pole[1], 1.84)] + cur
    P.append(loft('voluta', [(tuple(p), .032 * (1 - i / 22), .03 * (1 - i / 22)) for i, p in enumerate(cur)], n=5, bone='hand.R', paint='bone', front=(0, -1, 0)))
    for i in range(2, 13):
        a = rad(-150 + (i - 1) * 34); d = V(math.cos(a), 0, math.sin(a)); L = .13 * (1 - i / 17); P.append(loft(f'espinha{i}', [(cur[i], .012, .012), (cur[i] + d * L, 0, 0)], n=3, bone='hand.R', paint='bone', angle=80))
    P.append(lathe('cranio_b', [(0, -.05), (.05, -.03), (.06, .02), (.03, .06), (0, .07)], at=tuple(cur[-1]), n=7, bone='hand.R', paint='bone')); return P
@painter
def finp(c): PAINT['skin'](c, col='#5a8a74', col2='#12241f', seed=21); r = np.abs((c.v * 4) % 1 - .5) * 2; c.H += .02 * r; c.mul(.45 + .8 * r); c.over(rgb('#8a3a4a'), sm(.55, 1, c.u) * .5)
@painter
def fishhand(c): PAINT['skin'](c, col='#5a8a68', col2='#16291f', seed=23, wr=1.5)
@painter
def robe2(c): PAINT['cloth'](c, col='#5c2c5e', col2='#1c0a20', folds=6, amp=.04, trim='#b08f45', trimw=.05, seed=9)

bones = humanoid(hip=1.0, chest=1.2, neck=1.55, head=1.62, sh=(.34, .01, 1.42), el=(.58, 0, 1.16), wr=(.6, -.32, 1.17), elL=(.60, -.03, 1.17), wrL=(.60, -.36, 1.38), legx=.15, knee=.5, extra=[('lure', 'head', tuple(HC + V(.015, -.24, .43)), tuple(HC + V(0, -.6, .4)))])
def idle(t): b = S_(t); return {'chest': (1.5 * b, 0, 2 * S_(t, 1, .2)), 'head': (2 * S_(t, 1, .3), 3 * S_(t, 1, .1), 6 * S_(t, 1, .55)), 'lure': (7 * S_(t, 2, .1), 0, 9 * S_(t, 1, .3)), 'arm.L': (2.5 * b, 0, 0), 'hand.L': (5 * S_(t, 1, .4), 0, 6 * b), 'arm.R': (1 * b, 0, 0)}, (0, 0, .008 * b)
def walk(t): a = S_(t); return {'hips': (3, 3 * a, 4 * a), 'chest': (2, -5 * a, -5 * a), 'head': (0, 4 * a, 3 * a), 'lure': (10 * S_(t, 2, .2), 0, 10 * a), 'thigh.R': (-20 * a, 0, 0), 'thigh.L': (20 * a, 0, 0), 'arm.R': (5 * a, 0, 0)}, (0, 0, .02 * abs(S_(t, 1, .25)))
up = {'chest': (-14, 0, -20), 'arm.R': (-52, 0, -16), 'fore.R': (-28, 0, 0), 'head': (-10, 0, 14), 'arm.L': (-10, 0, 20), 'lure': (-20, 0, 0)}; dn = {'chest': (26, 0, 24), 'arm.R': (22, 0, 12), 'fore.R': (18, 0, 0), 'hand.R': (30, 0, 0), 'head': (-14, 0, -14), 'arm.L': (16, 0, 0), 'lure': (24, 0, 0), 'thigh.L': (-14, 0, 0)}
ca = {'chest': (-12, 0, 6), 'arm.L': (-58, 0, 6), 'fore.L': (-20, 0, 0), 'head': (-16, 0, 0), 'arm.R': (-18, 0, -14), 'lure': (-24, 0, 0)}; cb = {'chest': (16, 0, -16), 'arm.L': (-6, 0, -8), 'fore.L': (34, 0, 0), 'head': (4, 0, 8), 'lure': (30, 0, 0), 'arm.R': (6, 0, 0)}
anims = dict(idle=(3.2, 1, idle), walk=(1.4, 1, walk), attack=(1.4, 0, [(0, {}), (.42, up, (0, .05, .03)), (.54, up, (0, .05, .03)), (.66, dn, (0, -.16, -.05)), (.8, dn, (0, -.16, -.05)), (1, {})]),
    cast=(1.6, 0, [(0, {}), (.5, ca, (0, 0, .06)), (.66, ca, (0, 0, .07)), (.75, cb, (0, -.05, 0)), (1, {})]), hit=(.45, 0, [(0, {}), (.3, {'chest': (-16, 0, 10), 'head': (-20, 8, 12), 'lure': (30, 0, 20)}, (0, .06, 0)), (1, {})]),
    die=(2.6, 0, [(0, {}), (.2, {'chest': (-24, 0, 14), 'head': (-30, 0, 0), 'arm.R': (-40, 0, -30), 'arm.L': (-50, 0, 30), 'lure': (-30, 0, 0)}, (0, .1, 0)), (.55, {'chest': (24, 0, -8), 'head': (20, 12, 0), 'arm.R': (10, 0, -14), 'arm.L': (20, 0, 10), 'lure': (30, 0, 0)}, (0, 0, -.45)), (1, {'hips': (28, 6, 0), 'chest': (44, 0, 0), 'head': (26, 30, 10), 'arm.R': (-30, 0, -50), 'arm.L': (-20, 0, 40), 'lure': (50, 0, 0)}, (0, -.1, -.92))]))
if __name__ == '__main__': build('bispo', parts(), bones, 512, anims=anims)
