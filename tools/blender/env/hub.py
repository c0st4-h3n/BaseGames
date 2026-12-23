"""kit_hub.glb — santuário-catedral em ruínas sob o sol negro. uso: python3 tools/blender/env/hub.py [props...]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sculpt import *

SEL = sys.argv[1:]


def side(p, k, W, D, z=0., out=0.):
    d = (D if k % 2 == 0 else W) / 2 + out
    return p.at(((0, -d, z), (d, 0, z), (0, d, z), (-d, 0, z))[k], yaw=k * pi / 2)


def steep_roof(p, hw, y0, y1, ze, zr, over=.25, rows=5, cols=4, col=SLATE, crest=True, sag=.0, flare=.25):
    """telhado agudo de ardósia negra com cumeeira de pontas douradas"""
    H = zr - ze
    def fn(sg):
        def f(u, t): y = lerp(y0, y1, u if sg > 0 else 1 - u); return V((sg * (hw + over) * (1 - t), y, ze - over * H / hw * .5 + (H + over * H / hw * .5) * (t - flare * t * (1 - t)) - sag * sin(pi * u) * t))
        return f
    for sg in (1, -1): p.tiles(fn(sg), rows, cols, col, lift=.06, var=.13, ucol=OBS)
    p.beam((0, y0 - .1, zr), (0, y1 + .1, zr), .16, .2, mul(STONE_L, 1.1), ref=(0, 0, 1))
    if crest:
        m = max(3, int(abs(y1 - y0) / .55))
        for i in range(m): y = lerp(y0, y1, (i + .5) / m); h = .34 if i % 2 else .55; p.face([(0, y - .14, zr + .08), (0, y + .14, zr + .08), (0, y, zr + .08 + h)], [GOLD_D, GOLD_D, GOLD], two=True, moss=0)


def gable_face(p, w, z0, z1, col=STONE, y=0., lip=True):
    m = lerp(z0, z1, .5); q = w * .25
    p.face([(-w / 2, y, z0), (0, y, z0), (0, y, m), (-q, y, m)], mul(col, p.rnd(.9, 1.05)), [.8, .8, 1.1, 1.1]); p.face([(0, y, z0), (w / 2, y, z0), (q, y, m), (0, y, m)], mul(col, p.rnd(.9, 1.05)), [.8, .8, 1.1, 1.1]); p.face([(-q, y, m), (q, y, m), (0, y, z1)], col, [1, 1, 1.35])
    if lip:
        for s in (1, -1): p.beam((s * (w / 2 + .12), y - .08, z0 - .1), (0, y - .08, z1 + .16), .16, .26, STONE_L, ref=(0, 1, 0), bottom=False, top=False)


def crockets(p, a, b, n, s=.16, col=GOLD, out=(0, 0, 1)):
    a, b = V(a), V(b); d = (b - a).normalized(); o = V(out)
    for i in range(n): q = a.lerp(b, (i + .5) / n); p.face([q - d * s * .6, q + o * s * 1.5 + d * s * .7, q + d * s * .6], [GOLD_D, col, GOLD_D], two=True, moss=0)


def portal(p, w, h, at=(0, 0), leaf=True, orders=2, y=0., tym=True):
    """portada ogival com arquivoltas douradas"""
    with p.at((at[0], y, at[1])):
        for o in range(orders): e = o * .22; arch_band(p, w + e * 2, h + e * 1.3, .18 + .16 * o, .2, y=-.12 - .05 * o + .1 * (orders - 1 - o) * 0, n=6, col=GOLD if o == 0 else STONE_L, seg_var=.05, inner=o == 0)
        top, zs = ogive(w, h); n = 6; X_ = [lerp(-w / 2, w / 2, i / n) for i in range(n + 1)]
        for a, b in zip(X_, X_[1:]):
            gl = leaf and abs(a + b) < .1 * w
            zt = zs if tym else 0
            p.face([(a, -.03, 0), (b, -.03, 0), (b, -.03, zs), (a, -.03, zs)], mul(CRIM_D, p.rnd(.75, 1.1)) if leaf else OBS, [.7, .7, 1.2, 1.2], moss=0)
            p.face([(a, -.03, zs), (b, -.03, zs), (b, -.03, top(b)), (a, -.03, top(a))] if a > -w / 2 and b < w / 2 else ([(a, -.03, zs), (b, -.03, zs), (b, -.03, top(b))] if a <= -w / 2 else [(a, -.03, zs), (b, -.03, zs), (a, -.03, top(a))]), [G_GOLD, G_GOLD, G_AMB, G_AMB][:4 if a > -w / 2 and b < w / 2 else 3], glow=True)
        p.face([(-.025, -.045, 0), (.025, -.045, 0), (.02, -.045, zs), (-.02, -.045, zs)], G_PALE, glow=True)
        for zz in (.28, .62): p.face([(-w / 2, -.05, zs * zz), (w / 2, -.05, zs * zz), (w / 2, -.05, zs * zz + .09), (-w / 2, -.05, zs * zz + .09)], GOLD, moss=0)
        p.box(w + 1.0, .7, .16, (0, -.35, -at[1]), STONE_L, ch=.05, jit=.02); p.light((0, -.9, zs * .8), G_GOLD, 1.4, R=5)


def buttress(p, x, y, h, w=.5, d=.9, yaw=0., pin=1., col=STONE):
    """contraforte em dois lances, com pináculo"""
    with p.at((x, y, 0), yaw):
        p.box(w * 1.15, d, h * .42, col=mul(col, .9), taper=(.94, .9), jit=.015, back=False); p.box(w, d * .7, h * .5, (0, d * .1, h * .42), col, taper=(.92, .8), back=False, jit=.015, ch=.06)
        p.face([(-w * .58, -d * .47, h * .42), (w * .58, -d * .47, h * .42), (w * .5, -d * .24, h * .56), (-w * .5, -d * .24, h * .56)], STONE_L)
        if pin: pinnacle(p, (0, d * .1, h * .92), w * .8, 2.6 * pin, col, shaft=.22, crock=1)


def fly(p, a, b, rise=.8, w=.3, col=STONE_L, n=4, pin=True):
    """arcobotante de a (chão/pilar) até b (parede)"""
    a, b = V(a), V(b); P = [a.lerp(b, i / n) + Z * rise * sin(pi * .5 * i / n) * (1 - i / n) * 1.3 for i in range(n + 1)]
    for i in range(n): p.beam(P[i], P[i + 1], w, w * 1.3, col, ref=(0, 0, 1) if abs((b - a).normalized().z) < .9 else None, bottom=False, top=False)


# ------------------------------------------------------------------ muralha
def wall_segment():
    p = Prop('wall_segment', moss=.0, ash=.5, grad=(.80, 1.18), ao=1.4)
    for k in (0, 2):
        with side(p, k, 8, 1.7):
            p.bricks(8, 0, .9, 1, 1.9, STONE_D, y0=-.18, y1=-.12, k=1.1); p.face([(-4, -.12, .9), (4, -.12, .9), (4, 0, 1.05), (-4, 0, 1.05)], STONE_L)
            p.bricks(8, 1.05, 5.9, 4 if k == 0 else 3, 1.6 if k == 0 else 2.1, STONE, y1=.06, var=.13)
            p.box(8, .3, .3, (0, -.05, 5.9), STONE_L, bottom=True, ch=.07); p.face([(-4, -.17, 6.03), (4, -.17, 6.03), (4, -.17, 6.1), (-4, -.17, 6.1)] if False else [(-4, -.21, 5.94), (4, -.21, 5.94), (4, -.21, 6.02), (-4, -.21, 6.02)], GOLD_D if k else GOLD, moss=0)
    p.face([(-4, -.8, 6.15), (4, -.8, 6.15), (4, .8, 6.15), (-4, .8, 6.15)], STONE)
    for x in (-4, 4): p.face([(x, -.85, 0), (x, .85, 0), (x, .8, 6.2), (x, -.8, 6.2)][::1 if x > 0 else -1], STONE_D)
    # parapeito de lancetas: ameias ogivais
    for i in range(6):
        x = -3.33 + i * 1.333; h = 1.25 + p.rnd(-.12, .1)
        p.convex([[(x - .42, -.82, 6.15), (x + .42, -.82, 6.15), (x + .34, -.80, 6.15 + h * .55), (x, -.78, 6.15 + h), (x - .34, -.80, 6.15 + h * .55)], [(x - .42, -.5, 6.15), (x + .42, -.5, 6.15), (x + .34, -.52, 6.15 + h * .55), (x, -.54, 6.15 + h), (x - .34, -.52, 6.15 + h * .55)]] + [[(x + s * a[0], -.81, a[1]), (x + s * b[0], -.80, b[1]), (x + s * b[0], -.52, b[1]), (x + s * a[0], -.51, a[1])] for s in (1, -1) for a, b in (((.42, 6.15), (.34, 6.15 + h * .55)), ((.34, 6.15 + h * .55), (0, 6.15 + h)))], mul(STONE, p.rnd(1.05, 1.3)), (x, -.66, 6.6))
    # pilar central com pináculo, nicho com figura e lanceta acesa
    buttress(p, 0, -.95, 6.7, .8, .95, pin=1.05); buttress(p, 0, 1.0, 5.2, .7, .7, yaw=pi, pin=0)
    with p.at((-2.0, .84, 0), yaw=pi): lancet(p, .62, 2.6, (0, .02, 2.3), cols=1, rows=2, seg=1, blood=.5, lk=1.4, side=False)
    with p.at((2.0, -.85, 0)): lancet(p, .62, 2.6, (0, .02, 2.3), cols=1, rows=3, seg=1, blood=.34, lk=1.5)
    with p.at((-2.0, -.80, 1.9)):
        w, h = 1.15, 3.1; top, zs = ogive(w, h); O = [(-w / 2, 0), (w / 2, 0), (w / 2, zs), (w * .28, top(w * .28)), (0, h), (-w * .28, top(w * .28)), (-w / 2, zs)]; p.face([(x, -.06, z) for x, z in O], OBS, moss=0, jit=0)
        for a, b in zip(O[1:], O[2:] + O[:1]): p.strip(a, b, .15, .2, STONE_L)
        p.box(1.3, .5, .2, (0, -.18, -.2), STONE_L, bottom=True, back=False)
        # figura sem rosto simplificada
        p.lathe([(.36, 0), (.25, 1.0), (.33, 1.55), (.12, 1.85)], 6, mul(STONE, 1.25), at=(0, -.14, 0), sy=.6, cap=False); p.lathe([(0, 1.72), (.13, 1.85), (.14, 2.05), (0, 2.24)], 6, BONE, at=(0, -.2, 0), moss=0); ring(p, (0, -.1, 1.99), .26, .31, 8, GOLD, two=False)


def octa(p, rs, zs, n=8, col=STONE, var=.1, ph=None):
    """tambor poligonal: rs/zs por anel"""
    ph = pi / n if ph is None else ph
    for (r0, z0), (r1, z1) in zip(zip(rs, zs), zip(rs[1:], zs[1:])):
        for i in range(n):
            a, b = ph + 2 * pi * i / n, ph + 2 * pi * (i + 1) / n; p.face([(r0 * cos(a), r0 * sin(a), z0), (r0 * cos(b), r0 * sin(b), z0), (r1 * cos(b), r1 * sin(b), z1), (r1 * cos(a), r1 * sin(a), z1)], mul(col, 1 + p.rnd(-var, var)), [.85, .85, 1.12, 1.12])


def spire(p, r, z0, z1, n=8, col=SLATE, rows=4, at=(0, 0), tip=(0, 0), ribs=True, flare=.35, rib_col=GOLD, cro=3):
    """agulha: faces com fiadas + nervuras de ouro"""
    f = lambda i, t: V((at[0] + cos(pi / n + 2 * pi * i / n) * r * (1 - t) * (1 - flare * t * (1 - t) * 2) + tip[0] * t * t, at[1] + sin(pi / n + 2 * pi * i / n) * r * (1 - t) * (1 - flare * t * (1 - t) * 2) + tip[1] * t * t, lerp(z0, z1, t))); T = [i / rows for i in range(rows)] + [1.]
    for a, b in zip(T, T[1:]):
        for i in range(n):
            P = [f(i, a), f(i + 1, a), f(i + 1, b), f(i, b)] if b < 1 else [f(i, a), f(i + 1, a), f(i, 1)]; p.face(P, mul(col, p.rnd(.86, 1.16)), [.85, .85, 1.2, 1.2][:len(P)])
    if ribs:
        for i in range(0, n, 1 if ribs is True else ribs):
            for a, b in ((0, .5), (.5, 1.)):
                A, B = f(i, a), f(i, b); o = V((cos(pi / n + 2 * pi * i / n), sin(pi / n + 2 * pi * i / n), .25)).normalized(); s = V((-o.y, o.x, 0)).normalized() * .07 * (r / 2.5); O = o * .13 * (r / 2.5)
                p.face([A + s * (1 - a), A + O, B + O, B + s * (1 - b)], rib_col, moss=0); p.face([A + O, A - s * (1 - a), B - s * (1 - b), B + O], mul(rib_col, .7), moss=0)
            for c in range(cro): t = (c + .6) / (cro + .6); q = f(i, t); d = V((q.x - at[0] - tip[0] * t * t, q.y - at[1] - tip[1] * t * t, 0)).normalized(); s = .2 * r / 2.5; p.face([q - Z * s, q + d * s * 1.6 + Z * s, q + Z * s], [GOLD_D, GOLD, GOLD_D], two=True, moss=0)
    return V((at[0] + tip[0], at[1] + tip[1], z1))


def finial(p, T, s=1., halo=True):
    p.lathe([(0, -.3 * s), (.14 * s, 0), (.05 * s, .16 * s), (.1 * s, .3 * s), (0, 1.3 * s)], 4, GOLD, at=T, moss=0)
    if halo: c = V(T) + Z * .62 * s; ring(p, c, .42 * s, .52 * s, 12, G_GOLD, glow=True); rays(p, c, .53 * s, .3 * s, 12, .05 * s, GOLD)


def wall_tower():
    p = Prop('wall_tower', ash=.5, ao=1.7, grad=(.80, 1.2))
    octa(p, [3.5, 3.4, 3.05, 2.95, 2.85], [0, 1.0, 1.35, 5.6, 9.6], 8, STONE); octa(p, [2.85, 3.3, 3.3], [9.6, 10.1, 10.5], 8, STONE_L)
    p.lathe([(3.33, 10.12), (3.33, 10.24)], 8, GOLD, phase=pi / 8, cap=False, moss=0)
    for i in range(8):
        a = pi / 8 + 2 * pi * i / 8; c, s = cos(a), sin(a); p.box(.42, .55, 9.6, (c * 3.05, s * 3.05, 0), mul(STONE_L, .95), yaw=a + pi / 2, taper=(.8, .7), top=False, back=False, jit=.02); pinnacle(p, (c * 3.05, s * 3.05, 10.4), .5, 2.7 if i % 2 else 3.6, STONE, shaft=.25, gab=False, yaw=a, lean=(.18, 0))
    for i in range(8):
        a = -pi / 2 + 2 * pi * i / 8
        with p.at((cos(a) * 2.80, sin(a) * 2.80, 0), yaw=a + pi / 2):
            if i % 2 == 0: lancet(p, .8, 3.6, (0, 0, 5.2), cols=2, rows=3, seg=2, lk=1.4, side=False)
            else: p.window(.34, 1.7, (0, -.08, 6.6), arch=.35, fr=.12, t=.1, col=GOLD, bars=0, g0=G_PALE, g1=G_AMB, sill=False, side=False)
            if i == 0: eye(p, (0, -.24, 9.05 - .62), 1.0, lash=0, light=.6) if False else None
    T = spire(p, 2.55, 10.4, 19.2, 8, SLATE, 4, tip=(.35, -.15), ribs=2, cro=3); finial(p, T, 1.3)


def gate_arch():
    p = Prop('gate_arch', ash=.45, ao=1.9, grad=(.80, 1.18), spill=.7)
    # três arquivoltas escalonadas em cada face
    I, O = arch_band(p, 9, 7, 2.6, .5, n=8, col=STONE_L, k=.62, seg_var=.08)
    arch_band(p, 10.0, 7.75, 3.2, .16, n=8, col=GOLD, k=.62, seg_var=.05, inner=False); arch_band(p, 10.32, 7.98, 3.0, .55, n=8, col=STONE, k=.62, inner=False)
    # pano acima do arco até a cornija + frontão agudo (gablete) com rosácea-olho
    top, zs = ogive(11.42, 8.78, .62); X_ = [5.71 * sin(pi * (i / 10 - .5)) for i in range(11)]
    for sy in (-1, 1):
        y = sy * 1.2
        for a, b in zip(X_, X_[1:]):
            za, zb = max(zs, top(a)), max(zs, top(b)); f = [(a, y, za), (b, y, zb), (b, y, 10.2), (a, y, 10.2)]; p.face(f if sy < 0 else f[::-1], mul(STONE, p.rnd(.9, 1.1)), [.85, .85, 1.1, 1.1])
        with p.at((0, sy * 1.25, 0), yaw=0 if sy < 0 else pi):
            gable_face(p, 8.4, 9.4, 15.4, STONE, y=-.15); crockets(p, (4.3, -.3, 9.4), (.1, -.3, 15.5), 6, .3, out=(.8, 0, .5)); crockets(p, (-4.3, -.3, 9.4), (-.1, -.3, 15.5), 6, .3, out=(-.8, 0, .5))
            if sy < 0:
                stainrose(p, (0, -.34, 11.25), 1.25, 10, lk=1.2); rays(p, (0, -.3, 11.25), 1.5, .5, 20, .07, GOLD, two=False)
            else: lancet(p, 1.2, 3.0, (0, -.2, 10.0), cols=2, rows=2, lk=1.)
    p.box(11.4, 2.7, .3, (0, 0, 9.1), STONE_L, bottom=False, ch=.06) if False else None
    finial(p, (0, 0, 15.5), 1.7)
    # torres com pináculos e guardiões velados
    for sx in (-1, 1):
        with p.at((sx * 6.9, 0, 0)):
            octa(p, [2.05, 1.95, 1.62, 1.55, 1.48], [0, .9, 1.2, 6.6, 12.4], 8, STONE); octa(p, [1.48, 1.75, 1.75], [12.4, 12.75, 13.05], 8, STONE_L); p.lathe([(1.77, 12.8), (1.77, 12.9)], 8, GOLD, phase=pi / 8, cap=False, moss=0)
            for i in range(8):
                a = pi / 8 + pi * i / 4; p.box(.26, .34, 12.4, (cos(a) * 1.66, sin(a) * 1.66, 0), STONE_L, yaw=a + pi / 2, taper=.8, top=False, back=False)
                if i % 2: pinnacle(p, (cos(a) * 1.6, sin(a) * 1.6, 13.0), .34, 2.2, STONE, shaft=.2, gab=False, yaw=a)
            T = spire(p, 1.5, 13.0, 19.6, 8, SLATE, 2, ribs=2, cro=1); finial(p, T, 1., halo=False)
            for a, z in ((-pi / 2, 7.6), (pi / 2, 5.0), (0 if sx > 0 else pi, 7.0)):
                with p.at((cos(a) * 1.50, sin(a) * 1.50, z), yaw=a + pi / 2): lancet(p, .52, 3.2, cols=1, rows=3, seg=1, lk=1.3, side=False, sill=False, blood=.35)
        with p.at((sx * 6.9, -2.2, 0)):
            p.box(1.3, 1.1, .9, col=STONE_D, jit=.02, ch=.08); p.box(1.1, .9, .5, (0, 0, .85), STONE_L, ch=.06, taper=.95); figure(p, 4.6, (0, 0, 1.3), robe=mul(STONE, 1.25), n=7)
            for x in (-.42, .42, .25): candle(p, x, -.44 - abs(x) * .1, .9, p.rnd(.18, .35), .06)
            p.light((0, -.9, 1.4), G_GOLD, .9)
        # estandartes de sangue
        with p.at((sx * 4.85, 0, 0)): p.cloth(.95, 4.6, (0, -1.72, 7.4), nx=2, nz=4, wave=.1, tear=.45, two=False, emblem=None); p.beam((-.6, -1.7, 7.42), (.6, -1.7, 7.42), .09, col=GOLD, moss=0)


# ------------------------------------------------------------------ capelas
def leaning(kx, ky, tw=0., h=12.):
    def f(v): t = max(0, v.z) / h; a = tw * t; c, s = cos(a), sin(a); return V((v.x * c - v.y * s + kx * t * t, v.x * s + v.y * c + ky * t * t, v.z))
    return f


def house_a():
    """capela de nave única: fachada-agulha, rosácea, lancetas altas, contrafortes"""
    p = Prop('house_a', ash=.45, ao=1.5, grad=(.80, 1.18), spill=.7); W, D, E = 4.6, 5.4, 6.4
    with p.warp(leaning(.35, .1, .03, 14)):
        for k in range(4):
            with side(p, k, W, D):
                w = W if k % 2 == 0 else D; p.bricks(w + .3, 0, .7, 1, 1.6, STONE_D, y0=-.2, y1=-.12); p.bricks(w, .7, E, 4 if k == 0 else 3, 1.5 if k == 0 else 1.9, STONE, var=.12)
        with side(p, 0, W, D):
            gable_face(p, W, E, 12.0, STONE); portal(p, 1.5, 3.0, (0, .16)); stainrose(p, (0, -.08, 5.35), .98, 10, 1.); lancet(p, .8, 2.6, (0, -.04, 7.2), cols=2, rows=3, lk=1., blood=.3)
            crockets(p, (2.4, -.1, E), (.1, -.1, 12.1), 6, .2, out=(.8, 0, .5)); crockets(p, (-2.4, -.1, E), (-.1, -.1, 12.1), 6, .2, out=(-.8, 0, .5))
            for s in (-1, 1): lancet(p, .42, 2.5, (s * 1.62, 0, 1.6), cols=1, rows=2, seg=1, lk=.7, side=False, blood=.4)
        with side(p, 2, W, D): gable_face(p, W, E, 12.0, STONE, lip=False); lancet(p, 1.0, 3.6, (0, 0, 3.0), cols=2, rows=3, side=False)
        for k in (1, 3):
            with side(p, k, W, D):
                for x in (-1.3, 1.3): lancet(p, .72, 3.4, (x, 0, 2.0), cols=2, rows=2, seg=2, lk=1.1, side=False)
                for x in (0,): buttress(p, x, -.32, E + .2, .45, .7, pin=.7)
        steep_roof(p, W / 2, -D / 2 + .1, D / 2 + .1, E, 11.9, rows=5, cols=4)
        for sx in (-1, 1):
            for sy in (-1, 1): buttress(p, sx * (W / 2 + .12), sy * (D / 2 + .05), E + 1.0, .62, .8, yaw=0 if sy < 0 else pi, pin=1.45 if sy < 0 else 1.)
        T = V((0, .4, 11.8)); p.lathe([(.42, 0), (.36, 1.2)], 6, STONE_L, at=T - Z * .3, cap=False); T2 = spire(p, .5, T.z + .8, T.z + 4.4, 6, SLATE, 2, at=(0, .4), ribs=2, cro=2); finial(p, T2, .75)


def house_b():
    """relicário octogonal: vitrais em todas as faces, coroa de arcobotantes e cúpula nervurada sob um sol negro"""
    p = Prop('house_b', ash=.4, ao=1.5, grad=(.80, 1.18), spill=.75); r = 2.75
    with p.warp(leaning(-.3, .15, -.05, 13)):
        octa(p, [r + .5, r + .4, r, r], [0, .6, .85, 6.2], 8, STONE); octa(p, [r, r + .28, r + .28], [6.2, 6.45, 6.8], 8, STONE_L); p.lathe([(r + .3, 6.5), (r + .3, 6.62)], 8, GOLD, phase=pi / 8, cap=False, moss=0)
        for i in range(8):
            a = -pi / 2 + i * pi / 4; ap = r * cos(pi / 8) + .05
            with p.at((cos(a) * ap, sin(a) * ap, 0), yaw=a + pi / 2):
                if i == 0: portal(p, 1.35, 2.9, (0, .16)); eye(p, (0, -.12, 4.75), 1.35, lash=9, tear=1.0, light=1.)
                else: lancet(p, 1.15, 4.6, (0, 0, 1.35), cols=2, rows=4 if i in (1, 2, 6, 7) else 3, seg=2, lk=1.1, side=False, sill=i in (1, 7))
                p.face([(-1.0, -.32, 6.8), (1.0, -.32, 6.8), (0, -.25, 8.3)], mul(STONE, 1.2), [.85, .85, 1.4], two=True)
            b = a + pi / 8; c, s = cos(b), sin(b); p.box(.4, .75, 6.6, (c * (r + .2), s * (r + .2), 0), STONE_L, yaw=b + pi / 2, taper=(.85, .6), back=False, top=False); pinnacle(p, (c * (r + .12), s * (r + .12), 6.5), .42, 3.0, STONE, shaft=.3, gab=False, yaw=b, crock=1)
        # cúpula ogival nervurada
        pr = [(2.55, 6.7), (2.35, 7.9), (1.75, 9.2), (.95, 10.3), (.42, 11.1), (.36, 12.0)]
        p.lathe(pr, 8, SLATE, phase=pi / 8, cap=True, jit=.0)
        for i in range(8):
            b = pi / 8 + i * pi / 4; o = V((cos(b), sin(b), 0)); s = V((-sin(b), cos(b), 0)) * .055
            for (r0, z0), (r1, z1) in zip(pr[:-1], pr[1:-1]): A, B = o * r0 + Z * z0, o * r1 + Z * z1; O = o * .1 + Z * .03; p.face([A + s, A + O, B + O, B + s], GOLD, moss=0); p.face([A + O, A - s, B - s, B + O], GOLD_D, moss=0)
        p.lathe([(.5, 12.0), (.1, 12.25), (0, 12.9)], 6, GOLD, cap=False, moss=0)
        eclipse(p, (0, 0, 13.9), .95, 14, 14, .45)


def house_tall():
    """campanário torcido de cinco lances: sineira acesa, olho na fachada, arcobotantes"""
    p = Prop('house_tall', ash=.45, ao=1.6, grad=(.80, 1.2), spill=.75); W = 3.7
    with p.warp(leaning(.55, -.1, .13, 18)):
        L = [(W, 0, 4.6), (W - .3, 4.6, 8.6), (W - .55, 8.6, 11.6)]
        for n, (w, z0, z1) in enumerate(L):
            for k in range(4):
                with side(p, k, w, w):
                    p.bricks(w, z0, z1, 3 if n < 2 else 2, 1.4 if k == 0 else 1.8, STONE, var=.12); p.box(w + .24, .26, .26, (0, -.02, z1 - .06), STONE_L, bottom=True, ch=.06); p.face([(-w / 2 - .1, -.16, z1 + .01), (w / 2 + .1, -.16, z1 + .01), (w / 2 + .1, -.16, z1 + .08), (-w / 2 - .1, -.16, z1 + .08)], GOLD, moss=0)
        with side(p, 0, L[0][0], L[0][0]): portal(p, 1.5, 3.3, (0, .16))
        with side(p, 0, L[1][0], L[1][0]):
            eye(p, (0, -.06, 6.6), 2.3, 1.25, lash=11, tear=1.5, light=1.2)
        for k in (1, 2, 3):
            with side(p, k, L[0][0], L[0][0]): lancet(p, .6, 2.6, (0, 0, 1.4), cols=1, rows=2, seg=1, side=False, lk=.9)
            with side(p, k, L[1][0], L[1][0]): lancet(p, .95, 3.0, (0, 0, 5.1), cols=2, rows=3, seg=2, side=False)
        for k in range(4):
            with side(p, k, L[2][0], L[2][0]):  # sineira: arcos acesos
                for x in (-.72, .72): lancet(p, .8, 2.3, (x, -.02, 8.85), cols=1, rows=2, seg=2, blood=0, side=False, sill=False, lk=.9)
                p.face([(-1.2, -.1, 11.75), (1.2, -.1, 11.75), (0, -.02, 14.1)], mul(STONE, 1.2), [.85, .85, 1.4], two=True); ring(p, (0, -.14, 12.45), .26, .36, 8, GOLD, two=False)
        for sx in (-1, 1):
            for sy in (-1, 1):
                x, y = sx * W / 2, sy * W / 2; p.box(.55, .55, 11.6, (x * .98, y * .98, 0), STONE_L, taper=.8, top=False, off=(-sx * .24, -sy * .24)); pinnacle(p, (x * .84, y * .84, 11.5), .46, 3.4, STONE, shaft=.28, crock=1)
        T = spire(p, 1.55, 11.7, 19.4, 8, SLATE, 3, tip=(.25, 0), ribs=2, cro=3); finial(p, T, 1.1)
    for sx in (-1, 1): p.box(.6, .8, 3.6, (sx * 2.75, .6, 0), STONE, taper=.85, jit=.02, ch=.08, top=False); pinnacle(p, (sx * 2.75, .6, 3.5), .5, 2.0, STONE, shaft=.15, crock=0); fly(p, (sx * 2.7, .6, 3.4), (sx * 1.6, .6, 6.0), .5, .28)


# ------------------------------------------------------------------ forja-altar, relicário, mercado
def forge():
    """forja-altar: um rosto colossal de pedra negra cuja boca é a fornalha, sob nervuras de abóbada sem teto"""
    p = Prop('forge', ash=.4, ao=1.6, grad=(.82, 1.16), spill=1.15)
    for x in range(3):
        for y in range(3): p.box(2.6, 1.9, .14, (-2.65 + x * 2.65, -1.95 + y * 1.95, 0), mul(STONE_D, p.rnd(1., 1.3)), ch=.05, jit=.03)
    # rosto
    with p.at((0, 2.35, .1)):
        F = [(-2.1, 0, 0), (2.1, 0, 0)]; sk = mul(STONE, 1.15)
        def half(s):
            q = lambda x, y, z: V((s * x, y, z)); f = lambda P, c=sk, **k: p.face(P if s > 0 else P[::-1], c, **k)
            A = dict(chin=q(0, -1.35, .35), jaw=q(1.35, -.75, .55), ear=q(2.1, .35, 2.4), temple=q(1.95, .2, 4.2), top=q(.0, -.35, 5.6), crown=q(1.2, .0, 5.35), cheek=q(1.35, -1.0, 2.55), ml=q(.95, -1.12, 1.35), mt=q(0, -1.45, 2.42), mt2=q(.6, -1.35, 2.25), nose=q(0, -2.0, 2.75), nw=q(.42, -1.4, 2.8), bridge=q(0, -1.45, 4.0), inb=q(.28, -1.2, 3.95), brow=q(1.0, -1.25, 4.25), broo=q(1.75, -.5, 4.15), eyo=q(1.55, -.55, 3.45), eyb=q(.95, -1.0, 3.15), mb=q(0, -1.3, .75), mb2=q(.62, -1.2, .85), jb=q(1.3, .3, 0), cb=q(.0, -1.0, 0), sb=q(2.0, .6, 0), foretop=q(0, -1.25, 4.9), ft2=q(1.1, -.95, 4.9))
            g = lambda *n: [A[x] for x in n]
            for T, k in ((('nose', 'nw', 'bridge'), 1.35), (('nw', 'inb', 'bridge'), 1.0), (('nose', 'mt', 'nw'), .8), (('mt', 'mt2', 'nw'), 1.), (('mt2', 'cheek', 'eyb', 'nw'), 1.1), (('mt2', 'ml', 'cheek'), 1.), (('ml', 'jaw', 'ear', 'cheek'), .9), (('cheek', 'ear', 'eyo'), 1.05), (('cheek', 'eyo', 'eyb'), 1.2), (('ear', 'temple', 'broo', 'eyo'), .85), (('ml', 'mb2', 'jaw'), .95), (('mb2', 'mb', 'chin', 'jaw'), 1.05), (('chin', 'cb', 'jb', 'jaw'), .75), (('jaw', 'jb', 'sb', 'ear'), .75), (('brow', 'broo', 'temple', 'ft2'), 1.1), (('bridge', 'inb', 'brow', 'ft2', 'foretop'), 1.18), (('foretop', 'ft2', 'crown', 'top'), 1.25), (('ft2', 'temple', 'crown'), 1.05)): f(g(*T), mul(sk, k * 1.0), moss=.6)
            # órbita vazia chorando ouro
            f(g('inb', 'nw', 'eyb'), mul(OBS, .8), moss=0); f(g('inb', 'eyb', 'eyo', 'brow'), mul(OBS, .7), moss=0); f(g('brow', 'eyo', 'broo'), OBS, moss=0)
            a, b = A['eyb'] + V((-s * .25, -.10, .05)), A['cheek'] + V((-s * .42, -.22, -.2)); w = V((.07, 0, 0)); p.face([a - w * 1.5, b - w, b - Z * .5 + V((0, .0, 0)), b + w, a + w * 1.5], [G_GOLD, G_GOLD, G_AMB, G_GOLD, G_GOLD], glow=True)
        half(1); half(-1)
        # nuca: casco fechado por trás
        B = [(-2.0, .6, 0), (-2.1, .35, 2.4), (-1.95, .2, 4.2), (-1.2, 0, 5.35), (0, -.35, 5.6), (1.2, 0, 5.35), (1.95, .2, 4.2), (2.1, .35, 2.4), (2.0, .6, 0)]; Q = [(x * .62, .62 if 0 < i < 8 else .66, z * .86) for i, (x, _, z) in enumerate(B)]
        for i in range(8): p.face([B[i], Q[i], Q[i + 1], B[i + 1]][::-1] if False else [B[i], B[i + 1], Q[i + 1], Q[i]], mul(sk, .9))
        p.face(Q[::1], mul(sk, .85))
        # boca-fornalha: garganta incandescente, dentes
        M = [(-.95, 1.35), (-.62, .85), (0, .75), (.62, .85), (.95, 1.35), (.6, 2.25), (0, 2.42), (-.6, 2.25)]; yb = 0.1
        for i in range(8): a, b = M[i], M[(i + 1) % 8]; p.face([(a[0], -1.2, a[1]), (a[0] * .8, yb, a[1] * .9 + .16), (b[0] * .8, yb, b[1] * .9 + .16), (b[0], -1.2, b[1])][::-1], [G_AMB, G_GOLD, G_GOLD, G_AMB] if i in (0, 1, 2, 3) else [G_BLOOD, G_AMB, G_AMB, G_BLOOD], glow=True)
        p.face([(a[0] * .8, yb, a[1] * .9 + .16) for a in M], [G_PALE] * 5 + [G_GOLD] * 3, glow=True)
        for i in range(7): p.rock(.2, .18, .18, (p.rnd(-.55, .55), p.rnd(-1.0, -.2), .86), (G_PALE, G_GOLD, (.1, .07, .07))[i % 3], n=6, glow=i % 3 < 2)
        for x in (-.55, -.2, .2, .55): p.lathe([(.1, 0), (0, -.38)], 4, BONE, at=(x, -1.28, 2.36), cap=False) if False else p.face([(x - .13, -1.32, 2.36), (x, -1.3, 1.95), (x + .13, -1.32, 2.36)], BONE, two=True, moss=0)
        # coroa: tubos de órgão/chaminés e aro
        for i, x in enumerate((-1.5, -1.0, -.5, 0, .5, 1.0, 1.5)): h = 7.6 - abs(x) * .9 - 4.6; p.lathe([(.24, 0), (.2, h), (.27, h + .15)], 5, mul(STONE_L, p.rnd(.8, 1.05)), at=(x, .25, 4.5), cap=False); p.lathe([(.25, h * .55), (.25, h * .55 + .1)], 5, GOLD, at=(x, .25, 4.5), cap=False, moss=0); p.face([(x + cos(2 * pi * k / 5) * .2, .25 + sin(2 * pi * k / 5) * .2, 4.6 + h) for k in range(5)], G_AMB, glow=True, moss=0)
        rays(p, (0, .55, 3.6), 2.7, 1.1, 15, .13, GOLD, a0=.05, a1=pi - .05); ring(p, (0, .55, 3.6), 2.45, 2.7, 14, GOLD, a0=0., a1=pi)
        p.light((0, -2.4, 1.6), G_GOLD, 4.5, R=7); p.light((0, -1.5, .7), G_AMB, 2.)
    # colunas finas e nervuras
    for x in (-3.75, 3.75):
        for y in (-2.55, 2.4):
            p.box(.7, .7, .35, (x, y, 0), STONE_L, ch=.08); p.lathe([(.2, .35), (.15, 3.9), (.28, 4.2), (.28, 4.35)], 6, STONE_L, at=(x, y, 0), cap=False)
        A = [V((x, -2.55, 4.3)), V((x * .92, -1.6, 5.5)), V((x * .75, 0, 6.25)), V((x * .92, 1.6, 5.5)), V((x, 2.4, 4.3))]
        for a, b in zip(A, A[1:]): p.beam(a, b, .2, .26, STONE_L, ref=(1, 0, 0), bottom=False, top=False)
        pinnacle(p, (x, -2.55, 4.3), .34, 1.9, STONE, shaft=.25)
    for y in (-2.55,):
        A = [V((-3.75, y, 4.3)), V((-2.6, y, 5.6)), V((0, y, 6.5)), V((2.6, y, 5.6)), V((3.75, y, 4.3))]
        for a, b in zip(A, A[1:]): p.beam(a, b, .22, .26, STONE_L, ref=(0, 1, 0), bottom=False, top=False)
        crockets(p, A[1], A[2], 3, .16); crockets(p, A[2], A[3], 3, .16); eclipse(p, (0, y, 7.05), .42, 10, 10, .5, glow=False)
    # bigorna-altar, tina de sangue, espadas penduradas
    with p.at((1.25, -1.0, .12), yaw=.35):
        p.lathe([(.5, 0), (.34, .3), (.3, .5), (.42, .64)], 6, STONE_L, jit=.02); p.box(.8, .36, .22, (.02, 0, .62), STEEL, bottom=True, ch=.05); p.lathe([(.14, 0), (0, .55)], 5, STEEL, at=(-.36, 0, .74), rot=(0, -pi / 2, 0)); p.beam((-.1, -.08, .88), (.75, .1, .9), .1, .05, G_GOLD, glow=True); p.light((.3, -.1, 1.15), G_GOLD, .6)
        p.beam((.05, .12, .9), (.6, .32, .95), .06, col=WOOD_L); p.box(.17, .32, .17, (.05, .12, .85), IRON_L, yaw=.35, bottom=True, ch=.03)
    p.lathe([(.5, 0), (.38, .25), (.56, .85), (.48, .85), (.46, .72)], 8, STONE_L, at=(2.7, 1.0, .12), cap=False); p.face([(2.7 + cos(pi * i / 4) * .46, 1.0 + sin(pi * i / 4) * .46, .86) for i in range(8)], G_BLOOD, glow=True); p.light((2.7, 1.0, 1.3), G_BLOOD, .8)
    for i, x in enumerate((-3.2, -2.8, -2.4)): h = 2.5 - .15 * i; p.beam((x, -2.55, 5.0), (x, -2.55, h + .3), .025, col=IRON_L, bottom=False, top=False); p.box(.34, .06, .06, (x, -2.55, h + .1), GOLD, bottom=True, moss=0); p.lathe([(.075, 0), (.06, -1.2), (0, -1.4)][::-1], 4, STEEL, at=(x, -2.55, h + .1), sy=.35, moss=0)


def vial(p, at, h, c=(G_BLD2, G_BLOOD)):
    r = h * .22
    with p.at(at, yaw=p.rnd(-.3, .3)):  # só a metade da frente
        P = [(-r, 0, 0), (0, -r, 0), (r, 0, 0)]; Q = [(-r * 1.1, 0, h * .5), (0, -r * 1.1, h * .5), (r * 1.1, 0, h * .5)]; t = (0, 0, h * .85)
        for i in range(2): p.face([P[i], P[i + 1], Q[i + 1], Q[i]], [c[1], c[1], c[0], c[0]], glow=True); p.face([Q[i], Q[i + 1], t], [c[0], c[0], c[1]], glow=True)
        p.face([(-r * .6, -r * .5, h * .72), (r * .6, -r * .5, h * .72), (0, -r * .2, h * 1.1)], GOLD, moss=0)


def apothecary():
    """relicário-tríptico: três nichos ogivais de frascos de sangue, altar de velas, cálice transbordante"""
    p = Prop('apothecary', ash=.35, ao=1.4, grad=(.82, 1.16), spill=.95)
    p.box(5.8, 4.8, .22, col=STONE_D, ch=.07, jit=.02); p.box(5.2, 4.0, .2, (0, .3, .2), STONE, ch=.06, jit=.02)
    for x, w, h, y, yw in ((0, 2.0, 5.6, 1.5, 0), (-2.0, 1.55, 4.2, 1.15, .42), (2.0, 1.55, 4.2, 1.15, -.42)):
        with p.at((x, y, .38), yaw=yw):
            top, zs = ogive(w, h); O = [(-w / 2, 0), (w / 2, 0), (w / 2, zs), (w * .3, top(w * .3)), (0, h), (-w * .3, top(w * .3)), (-w / 2, zs)]
            p.face([(a, 0, b) for a, b in O], CRIM_D, moss=0, jit=0); p.face([(a, .62, b) for a, b in O][::-1], STONE)
            arch_band(p, w, h, .75, .2, y=.25, n=6, col=STONE_L, seg_var=.06); arch_band(p, w - .16, h - .1, .1, .1, y=-.16, n=6, col=GOLD, seg_var=.04, inner=False)
            n = 4 if x == 0 else 3; m = 4 if x == 0 else 3
            for i in range(n):
                z = .95 + i * .85; p.box(w - .1, .34, .07, (0, -.12, z), GOLD_D, bottom=True, back=False)
                for j in range(m): vial(p, (lerp(-.36, .36, j / (m - 1)) * w, -.16, z + .07), p.rnd(.34, .56), (G_BLD2, G_BLOOD) if (i + j) % 3 else (G_PALE, G_GOLD))
                p.light((0, -.6, z + .4), G_BLOOD if i % 2 else G_GOLD, .75)
            crockets(p, (w * .62, -.05, zs), (.1, -.05, h + .35), 3, .15, out=(.8, 0, .5)); crockets(p, (-w * .62, -.05, zs), (-.1, -.05, h + .35), 3, .15, out=(-.8, 0, .5))
    eclipse(p, (0, 1.55, 6.75), .55, 12, 12, .5)
    for x in (-1.05, 1.05, -2.72, 2.72): pinnacle(p, (x, 1.6 if abs(x) < 2 else .8, .38), .36, 5.6 if abs(x) < 2 else 4.4, STONE, shaft=.68, crock=1)
    # altar com velas e cálice
    with p.at((0, -.75, .38)):
        p.box(2.9, .85, .85, col=STONE, taper=.94, top=False, jit=.015); p.box(3.2, 1.05, .14, (0, 0, .85), STONE_L, bottom=True, ch=.04)
        for i in range(3): x = -.95 + i * .95; p.window(.5, .55, (x, -.43, .15), arch=.5, fr=.05, t=.04, col=GOLD, bars=0, g0=G_BLD2, g1=G_BLOOD, sill=False, side=False, lk=.6)
        drape(p, (-.55, -.56, 1.0), (.55, -.56, 1.0), .25, 0, CRIM, 3, .18)
        p.lathe([(.2, 0), (.06, .1), (.05, .34), (.24, .5), (.28, .74)], 7, GOLD, at=(0, -.05, .99), cap=False, moss=0); p.face([(cos(2 * pi * i / 7) * .27, -.05 + sin(2 * pi * i / 7) * .27, 1.72) for i in range(7)], G_BLOOD, glow=True); p.light((0, -.3, 2.0), G_BLOOD, 1.)
        for x, y, h in ((-1.35, .1, .5), (-1.1, -.2, .3), (-.85, .2, .4), (.85, .15, .36), (1.1, -.22, .46), (1.38, .12, .28)): candle(p, x, y, .99, h, .06)
        p.light((-1.1, -.15, 1.7), G_GOLD, 1.1); p.light((1.1, -.15, 1.7), G_GOLD, 1.1)
    for x, y in ((-2.3, -1.4), (-2.5, -1.1), (2.35, -1.35), (2.05, -1.55)): candle(p, x, y, .22, p.rnd(.25, .5), .07, light=.5)


def mask_(p, at, s, yaw=0., rx=0., col=BONE):
    """máscara lisa: oval com nariz em lâmina, fendas negras nos olhos"""
    with p.at(at, rot=(rx, 0, yaw)):
        q = lambda x, y, z: V((x * s, y * s, z * s)); E = [q(cos(a) * .36, .02, sin(a) * (.50 if sin(a) > 0 else .58)) for a in [2 * pi * i / 10 for i in range(10)]]; I = [q(cos(a) * .24, -.20, sin(a) * (.32 if sin(a) > 0 else .38)) for a in [2 * pi * i / 10 for i in range(10)]]
        for i in range(10): j = (i + 1) % 10; p.face([I[i], E[i], E[j], I[j]], col, [1.08, .8, .8, 1.08], moss=0)
        p.face(I, mul(col, 1.05), moss=0, jit=0); t, b, l, r = q(0, -.21, .16), q(0, -.33, -.08), q(-.06, -.20, -.10), q(.06, -.20, -.10); p.face([t, l, b], mul(col, 1.15), moss=0); p.face([t, b, r], mul(col, .72), moss=0)
        for k in (-1, 1): p.face([q(k * .05, -.215, .07), q(k * .13, -.215, .035), q(k * .22, -.205, .09), q(k * .13, -.215, .115)][::k], (.05, .035, .04), moss=0, jit=0)
        p.face([q(-.08, -.213, -.21), q(0, -.213, -.235), q(.08, -.213, -.21), q(0, -.213, -.195)], CRIM_D, moss=0, jit=0)


def market_stall():
    """banca de máscaras: dossel negro pontudo, sangrias carmesim, rostos à venda"""
    p = Prop('market_stall', ash=.25, ao=1.1, spill=.85)
    for x in (-1.6, 1.6):
        for y, h in ((-.85, 2.45), (.8, 2.45)): p.tube([(x, y, 0), (x * 1.03, y, h)], [.075, .05], 5, IRON_L); p.lathe([(0, -.12), (.09, .02), (0, .4)], 4, GOLD, at=(x * 1.03, y, h), moss=0)
    R = [V((sx * 1.72, sy, 2.42)) for sx, sy in ((-1, -1.0), (1, -1.0), (1, .9), (-1, .9))]; M = [V((v.x * .42, v.y * .42, 2.95)) for v in R]; T = V((.08, 0, 4.1))
    for i in range(4):
        j = (i + 1) % 4; m0, m1 = (R[i] + R[j]) / 2 - Z * .12, (M[i] + M[j]) / 2 - Z * .05
        for a, b, c, d in ((R[i], m0, m1, M[i]), (m0, R[j], M[j], m1)): p.face([a, b, c, d], (.20, .185, .20), [1.25, 1., .85, 1.], two=True)
        p.face([M[i], m1, T], (.22, .20, .215), [1, .85, 1.5], two=True); p.face([m1, M[j], T], (.18, .165, .18), [.85, 1, 1.5], two=True)
        n = 5 if i % 2 == 0 else 3
        for k in range(n): a, b = R[i].lerp(R[j], k / n), R[i].lerp(R[j], (k + 1) / n); s = -Z * .12 * sin(pi * (k + .5) / n); p.face([a, b, (a + b) / 2 - Z * (.42 if k % 2 else .3)], [GOLD_D, GOLD_D, CRIM] if k % 2 else [CRIM, CRIM, CRIM_D], two=True, moss=0)
    p.lathe([(0, -.1), (.1, .05), (0, .55)], 4, GOLD, at=T, moss=0)
    p.box(3.2, 1.1, .1, (0, -.4, .95), STONE_L, bottom=True, jit=.01); drape(p, (-1.6, -.97, 1.0), (1.6, -.97, 1.0), .12, .0, CRIM_D, 6, .1); 
    for x in (-1.55, 1.55): p.box(.1, 1.0, .95, (x, -.4, 0), WOOD_D, top=False)
    for x, y, z, s, r, c in ((-1.15, -.45, 1.3, .8, -.35, BONE), (-.45, -.5, 1.25, .7, -.45, mul(BONE, .9)), (.25, -.42, 1.34, .85, -.3, GOLD), (.95, -.5, 1.25, .72, -.4, BONE)): mask_(p, (x, y, z), s, p.rnd(-.2, .2), r, c)
    for i, x in enumerate((-1.1, -.35, .4, 1.1)): z = 1.95 + .1 * (i % 2); p.beam((x, -.1, 2.7), (x, -.1, z + .2), .02, col=GOLD_D, bottom=False, top=False); mask_(p, (x, -.1, z), .52, p.rnd(-.4, .4), .1, BONE if i != 1 else CRIM)
    for x, h in ((-1.5, .3), (-.8, .2), (.62, .24), (1.45, .34)): candle(p, x, -.75, 1.05, h, .045)
    p.light((-1.1, -.95, 1.6), G_GOLD, 1.); p.light((1.0, -.95, 1.6), G_GOLD, 1.)


# ------------------------------------------------------------------ praça
def shrine_brazier():
    """duas mãos colossais em concha seguram a Chama"""
    p = Prop('shrine_brazier', ash=.4, ao=1.3, grad=(.85, 1.1), spill=.95)
    for r, z, n, h in ((3.2, 0, 16, .22), (2.6, .22, 14, .22), (2.0, .44, 12, .24)):
        for i in range(n):
            a, b = 2 * pi * i / n + .012, 2 * pi * (i + 1) / n - .012; ri = r - .72; q = lambda an, rad, zz: V((rad * cos(an), rad * sin(an), zz)); c = mul(STONE_L if n != 14 else STONE, p.rnd(.86, 1.1)); zt = z + h
            p.face([q(a, r, z), q(b, r, z), q(b, r - .02, zt - .05), q(a, r - .02, zt - .05)], c, [.8, .8, 1.05, 1.05]); p.face([q(a, r - .02, zt - .05), q(b, r - .02, zt - .05), q(b, r - .08, zt), q(a, r - .08, zt)], mul(GOLD, .8) if n == 14 else mul(c, 1.35), moss=0 if n == 14 else 1); p.face([q(a, r - .08, zt), q(b, r - .08, zt), q(b, ri, zt), q(a, ri, zt)], c)
    p.lathe([(1.32, .67), (0, .68)], 10, STONE)
    # raios incrustados no degrau do meio
    for i in range(24):
        a = 2 * pi * i / 24; o = V((cos(a), sin(a), 0)); s = V((-sin(a), cos(a), 0)) * .035; r1 = 2.42 if i % 2 else 2.5; p.face([o * 2.05 - s + Z * .452, o * r1 + Z * .452, o * 2.05 + s + Z * .452], GOLD, moss=0)
    # mãos: pulsos afundados na plataforma, dedos subindo em volta do fogo
    col = mul(STONE, 1.35)
    for s in (-1, 1):
        with p.at((s * .60, 0, .62), rot=(0, 0, -s * pi / 2)):   # palma voltada para o centro
            with p.at((0, .02, 0), rot=(-.62, 0, 0)):
                hand(p, 3.15, curl=(.36, .44, .42, .44, .50), spread=.12, side=s, col=col, tip=mul(BONE, .8), det=2, n=5, wrist=.1, nail=GOLD, wr=1.1)
    # taça de brasas entre as palmas
    p.lathe([(.2, 1.35), (.72, 1.75), (.98, 2.18), (.9, 2.24)], 9, GOLD, cols=[GOLD_D, GOLD_D, GOLD], cap=False, moss=0)
    p.lathe([(.93, 2.16), (.6, 2.36), (0, 2.5)], 9, None, cols=[[G_AMB, G_AMB, G_GOLD, G_GOLD], [G_GOLD, G_GOLD, G_PALE]], glow=True, jit=.03)
    for i in range(10): a = i * 2.4; r = .74 * math.sqrt((i + .5) / 10); g = i % 3; p.rock(.17, .15, .16, (r * cos(a), r * sin(a), 2.38 - r * .15), (G_PALE, G_GOLD, (.14, .10, .10))[g], n=6, glow=g < 2)
    p.light((0, 0, 2.9), G_GOLD, 3.4, R=6)
    for i in range(6): a = i * pi / 3 + .5; p.light((cos(a) * 1.9, sin(a) * 1.9, 2.0), G_GOLD, .8)


def statue_knight():
    """guardião velado sem rosto, apoiado numa espada, auréola partida"""
    p = Prop('statue_knight', ash=.45, ao=1., grad=(.80, 1.2)); 
    p.box(2.2, 2.0, .28, col=STONE_D, jit=.02, ch=.08); p.box(1.75, 1.55, .8, (0, 0, .27), STONE, taper=.92, jit=.015); p.box(1.85, 1.65, .16, (0, 0, 1.05), STONE_L, bottom=True, ch=.05)
    with p.at((0, -.80, .45)): eye(p, (0, 0, .2), .8, lash=0, light=.35)
    figure(p, 3.75, (0, .1, 1.2), robe=mul(STONE, 1.45), face=BONE, hands='none', n=10)
    for s in (-1, 1): p.tube([(s * .5, .06, 3.84), (s * .56, -.30, 3.25), (s * .09, -.62, 3.12)], [.14, .16, .10], 5, mul(STONE, 1.5)); p.box(.15, .2, .22, (s * .06, -.64, 3.0), BONE, ch=.04, bottom=True, moss=0)
    p.lathe([(0, 3.44), (.09, 3.36), (.05, 3.24)][::-1], 5, GOLD, at=(0, -.64, 0), moss=0); p.box(.07, .07, .3, (0, -.64, 2.8), LEATHER); p.box(.95, .1, .1, (0, -.64, 2.74), GOLD, bottom=True, moss=0); p.convex([[(s * .11, -.64, 2.74), (0, -.64 + t * .05, 2.74), (0, -.64 + t * .05, 1.45), (s * .09, -.64, 1.5)] for s in (1, -1) for t in (1, -1)], STEEL, (0, -.64, 2.1), moss=0)


def lamp_post():
    """candelabro de ferro: fuste facetado, coroa de velas em dois níveis"""
    p = Prop('lamp_post', ash=.2, ao=.7, grad=(.9, 1.15), spill=.8)
    p.lathe([(.34, 0), (.30, .12), (.13, .32), (.07, .55), (.055, 1.6), (.11, 1.7), (.055, 1.82), (.045, 2.95)], 6, IRON_L, cap=False); p.lathe([(.115, 1.66), (.115, 1.74)], 6, GOLD, cap=False, moss=0)
    for i in range(3): a = i * 2 * pi / 3 + .5; c, s = cos(a), sin(a); p.tube([(c * .1, s * .1, .42), (c * .36, s * .36, .3), (c * .46, s * .46, 0)], [.05, .045, .02], 3, IRON_L)
    ring(p, (0, 0, 2.86), .5, .57, 10, GOLD, axis='z', th=.07)
    for i in range(5):
        a = i * 2 * pi / 5 + .3; c, s = cos(a), sin(a); p.tube([(0, 0, 2.45), (c * .34, s * .34, 2.5), (c * .54, s * .54, 2.86)], [.035, .03, .03], 3, IRON_L); candle(p, c * .54, s * .54, 2.9, p.rnd(.22, .4), .055)
    candle(p, 0, 0, 2.95, .55, .07, fl=1.2); p.light((0, 0, 3.5), G_GOLD, .8)
    for i in range(3): a = i * 2.1; p.light((cos(a) * .75, sin(a) * .75, 3.0), G_GOLD, .5)
    rays(p, (0, 0, 3.32), .72, .22, 12, .03, GOLD, axis='z', two=True) if False else None


def banner_cloth(p, w, h, at, two=True, nx=4, nz=6, wave=.18, tear=.5):
    """pano carmesim com o sol negro bordado"""
    x, y, z = at; ph = p.rnd(0, 6)
    yy = lambda u, t: wave * t * sin(t * 4.2 + u * 2.2 + ph)
    pt = lambda i, j, e=0.: V((x + (i / nx - .5) * w * (1 - .12 * j / nz) + .04 * sin(j + ph), y + yy(i / nx - .5, j / nz), z - h * j / nz + e)); E = [p.rnd(-tear, 0) * .5 for _ in range(nx + 1)]
    for j in range(nz):
        for i in range(nx):
            L = j == nz - 1; c = mixc(CRIM, CRIM_D, clamp(j / nz * .9 + p.rnd(-.12, .12))); c = mul(c, 1.12 if (i % 2) else .88); 
            if i in (0, nx - 1): c = mixc(c, GOLD_D, .35)
            f = [pt(i, j + 1, E[i] * L), pt(i + 1, j + 1, E[i + 1] * L), pt(i + 1, j), pt(i, j)]
            if L: f.insert(1, (f[0] + f[1]) / 2 - Z * p.rnd(.15, .5))
            p.face(f, c, two=two, moss=0)
    r = w * .27; zc = z - h * .32; o = .05
    for s in ((-1, 1) if two else (-1,)):
        q = lambda a, k, e: V((x + cos(a) * r * k, y + yy(cos(a) * r * k / w, (z - zc - sin(a) * r * k) / h) + s * (o + e), zc + sin(a) * r * k)); m = 10; P = [q(2 * pi * i / m, 1., 0) for i in range(m)]; p.face(P if s < 0 else P[::-1], (.09, .08, .09), moss=0, jit=0)
        for i in range(m): a, b = 2 * pi * i / m, 2 * pi * (i + 1) / m; f = [q(a, 1, .01), q(a, 1.18, .01), q(b, 1.18, .01), q(b, 1, .01)]; p.face(f if s < 0 else f[::-1], GOLD, moss=0); f = [q(a, 1.24, .005), q((a + b) / 2, 1.75 if i % 2 else 1.5, .005), q(b, 1.24, .005)]; p.face(f if s < 0 else f[::-1], GOLD, moss=0)


def banner_pole():
    p = Prop('banner_pole', ash=.3, ao=.9, grad=(.85, 1.15)); p.lathe([(.42, 0), (.36, .2), (.16, .4)], 6, STONE_L, cap=False); p.tube([(0, 0, .3), (0, 0, 3.4), (0, 0, 6.1)], [.075, .06, .05], 6, IRON_L)
    p.beam((-.85, -.08, 5.75), (.85, -.08, 5.75), .08, col=GOLD, moss=0); eclipse(p, (0, 0, 6.55), .3, 10, 10, .6)
    for s in (-1, 1): p.lathe([(.09, 0), (0, .32)], 4, GOLD, at=(s * .85, -.08, 5.75), rot=(0, s * pi / 2, 0), moss=0)
    banner_cloth(p, 1.5, 4.0, (0, -.14, 5.7))


def crate():
    """arca-relicário negra com cantoneiras de ouro"""
    p = Prop('crate', ash=.25, ao=.5, grad=(.85, 1.15)); p.box(.94, .74, .52, (0, 0, .08), WOOD, taper=1.04, top=False)
    P = [(-.5, .56), (-.42, .80), (0, .93), (.42, .80), (.5, .56)]
    for a, b in zip(P, P[1:]): p.face([(a[0], -.40, a[1]), (b[0], -.40, b[1]), (b[0], .40, b[1]), (a[0], .40, a[1])][::1 if True else -1], mul(WOOD, 1.25))
    for y in (-.40, .40): f = [(x, y, z) for x, z in P]; p.face(f[::-1] if y < 0 else f, WOOD)
    for x in (-.36, .36): p.box(.09, .84, .5, (x, 0, .1), GOLD_D, taper=1.04, top=False, moss=.2); [p.face([(x - .045, -.405, a[1]), (x + .045, -.405, a[1]), (x + .045, .405, a[1]), (x - .045, .405, a[1])], GOLD, moss=0) for a in ((0, .845 - .01),)]
    p.box(1.02, .82, .07, (0, 0, .55), GOLD, moss=.2, bottom=True)
    for x in (-.4, .4):
        for y in (-.3, .3): p.lathe([(0, 0), (.09, .08)], 4, GOLD, at=(x, y, 0), cap=False, moss=0)
    with p.at((0, -.42, .42)): eye(p, (0, -.02, 0), .34, lash=0, light=.12)


def barrel():
    """urna funerária"""
    p = Prop('barrel', ash=.3, ao=.5, grad=(.85, 1.2)); n = 8; p.lathe([(.24, 0), (.18, .1), (.36, .48), (.38, .66), (.22, .84), (.26, .92)], n, STONE, cols=[STONE_L, STONE, mul(STONE, 1.15), mul(STONE, 1.3), GOLD], cap=False); p.lathe([(.385, .58), (.385, .66)], n, GOLD, cap=False, moss=0)
    p.lathe([(.27, .92), (.16, 1.02), (.04, 1.06), (.07, 1.14), (0, 1.26)], n, STONE_L, cols=[STONE_L, STONE_L, GOLD, GOLD], cap=False)
    for s in (-1, 1): p.tube([(s * .24, 0, .86), (s * .44, 0, .80), (s * .37, 0, .56)], [.03, .035, .025], 3, GOLD, moss=0)


def cart():
    """carro fúnebre: corpo amortalhado, velas e aros de lâminas"""
    p = Prop('cart', ash=.25, ao=.9, grad=(.85, 1.15), spill=.8)
    with p.at((0, .1, .72)):
        p.box(1.35, 2.5, .14, col=WOOD, bottom=True, ch=.04)
        for s in (-1, 1): p.box(.09, 2.55, .24, (s * .68, 0, .1), WOOD_L, bottom=True); p.face([(s * .735, -1.25, .30), (s * .735, 1.25, .30), (s * .735, 1.25, .35), (s * .735, -1.25, .35)][::s], GOLD, moss=0); p.tube([(s * .5, -1.2, .02), (s * .46, -2.0, -.02), (s * .4, -2.75, -.3)], [.06, .05, .035], 4, WOOD_L, cap=True)
        # corpo
        pr = [(-.98, .13, .30), (-.78, .17, .38), (-.55, .13, .30), (-.38, .30, .40), (0, .26, .40), (.45, .22, .32), (.9, .14, .30), (1.08, .13, .42)]; n = 6; R = [[V((cos(pi * k / (n - 1)) * r * 1.05, y, .12 + sin(pi * k / (n - 1)) * (h - .08))) for k in range(n)] for y, r, h in pr]
        for A, B in zip(R, R[1:]):
            for k in range(n - 1): p.face([A[k], A[k + 1], B[k + 1], B[k]][::-1], mul(BONE, p.rnd(.72, .9)), moss=0)
        p.face(R[0][::-1], mul(BONE, .7), moss=0) ; p.face(R[-1], mul(BONE, .7), moss=0)
        for y in (-.2, .3, .72): p.box(.62, .06, .012, (0, y, .52 - abs(y) * .10), CRIM, moss=0) if False else None
        p.face([(-.10, -.50, .55), (.10, -.50, .55), (.10, .6, .47), (-.10, .6, .47)], CRIM, moss=0)
        for x, y, h in ((-.5, -1.1, .4), (.5, -1.1, .32), (-.5, 1.1, .3), (.5, 1.1, .42)): candle(p, x, y, .14, h, .05)
        p.light((0, -1.2, .8), G_GOLD, .9); p.light((0, 1.1, .8), G_GOLD, .8)
        ring(p, (0, 1.22, .75), .45, .53, 10, GOLD); rays(p, (0, 1.22, .75), .55, .3, 10, .045, GOLD, a0=0, a1=pi)
    for s in (-1, 1):
        with p.at((s * .98, .25, .62), rot=(0, 0, pi / 2)):
            ring(p, (0, 0, 0), .50, .62, 10, IRON_L, th=.09); 
            for i in range(5): a = i * 2 * pi / 5 + .2; p.beam((0, 0, 0), (cos(a) * .52, 0, sin(a) * .52), .05, col=GOLD_D, bottom=False, top=False)
            p.lathe([(.1, -.1), (.1, .1), (0, .18)], 5, GOLD, rot=(pi / 2 * (1 if s < 0 else -1) * -1, 0, 0), moss=0)
    p.beam((-.95, .25, .62), (.95, .25, .62), .09, col=IRON_L)


def well():
    """poço de onde sobe luz: anel octogonal, arco de ferro e aro de ouro"""
    p = Prop('well', ash=.35, ao=1., grad=(.85, 1.15), spill=1.1)
    octa(p, [1.35, 1.3, 1.12, 1.12, 1.3, 1.3], [0, .22, .3, .72, .8, .98], 8, STONE_L); 
    for i in range(8):
        a, b = pi / 8 + i * pi / 4, pi / 8 + (i + 1) * pi / 4; q = lambda an, r, z: V((cos(an) * r, sin(an) * r, z)); p.face([q(a, 1.3, .98), q(b, 1.3, .98), q(b, .92, .98), q(a, .92, .98)], STONE_L, [.9, .9, 1.4, 1.4]); p.face([q(b, .92, .98), q(b, .8, .3), q(a, .8, .3), q(a, .92, .98)], G_AMB if False else [mul(G_GOLD, .75), G_PALE, G_PALE, mul(G_GOLD, .75)], glow=True)
        m = (a + b) / 2; c = q(m, 1.12 * cos(pi / 8) + .012, .5); t = V((-sin(m), cos(m), 0)); p.face([c - Z * .16, c + t * .10, c + Z * .16, c - t * .10], GOLD, moss=0)
    p.face([(cos(pi / 8 + i * pi / 4) * .81, sin(pi / 8 + i * pi / 4) * .81, .3) for i in range(8)], G_PALE, glow=True); p.light((0, 0, 1.6), G_GOLD, 2.4)
    for k in range(4): a = k * pi / 2 + pi / 4; p.light((cos(a) * 1.0, sin(a) * 1.0, 1.35), G_GOLD, .7)
    for s in (-1, 1):
        p.tube([(s * 1.22, 0, .9), (s * 1.28, 0, 1.9), (s * 1.0, 0, 2.7), (s * .45, 0, 3.25), (0, 0, 3.6)], [.09, .07, .065, .06, .05], 5, IRON_L); [p.face([(s * x, 0, z), (s * (x + .22), 0, z + .25), (s * (x - .05), 0, z + .18)], [IRON, GOLD, IRON], two=True, moss=0) for x, z in ((1.28, 1.8), (1.12, 2.42), (.74, 2.98))]
    eclipse(p, (0, 0, 4.1), .34, 10, 10, .5); chain(p, (0, 0, 3.5), (0, 0, 2.05), .24, .06, GOLD_D); p.lathe([(.05, .32), (.15, .16), (.11, 0)][::-1], 6, GOLD, at=(0, 0, 1.75), bot=True, cap=False, moss=0)


def bench():
    """banco de coro gótico"""
    p = Prop('bench', ash=.2, ao=.5, grad=(.85, 1.2)); p.box(1.95, .5, .09, (0, 0, .42), WOOD_L, bottom=True, ch=.02); p.box(1.85, .07, .62, (0, .24, .5), WOOD, bottom=True)
    for i in range(4): x = -.69 + i * .46; p.face([(x - .2, .2, 1.1), (x + .2, .2, 1.1), (x, .22, 1.42)], WOOD_L, [.9, .9, 1.4], two=True); p.face([(x - .12, .195, .62), (x + .12, .195, .62), (x + .12, .195, .88), (x, .195, 1.04), (x - .12, .195, .88)], OBS, moss=0)
    for s in (-1, 1): p.convex([[(s * .98, -.27, 0), (s * .98, .30, 0), (s * .98, .30, 1.35), (s * .98, .20, 1.62), (s * .98, .10, 1.2), (s * .98, -.24, .72)], [(s * .88, -.27, 0), (s * .88, .30, 0), (s * .88, .30, 1.35), (s * .88, .20, 1.62), (s * .88, .10, 1.2), (s * .88, -.24, .72)], [(s * .98, -.27, 0), (s * .88, -.27, 0), (s * .88, -.24, .72), (s * .98, -.24, .72)], [(s * .98, -.24, .72), (s * .88, -.24, .72), (s * .88, .10, 1.2), (s * .98, .10, 1.2)], [(s * .98, .30, 0), (s * .88, .30, 0), (s * .88, .30, 1.35), (s * .98, .30, 1.35)]], WOOD, (s * .93, .1, .6)); p.lathe([(.05, 0), (0, .2)], 4, GOLD, at=(s * .93, .2, 1.58), cap=False, moss=0)


def weapon_rack():
    """lâminas votivas cravadas num cepo-altar"""
    p = Prop('weapon_rack', ash=.25, ao=.6, grad=(.85, 1.15)); p.box(2.1, .62, .34, col=STONE_L, ch=.07, jit=.02); p.box(1.8, .42, .16, (0, 0, .33), STONE, ch=.04)
    for i, (x, l, t, k) in enumerate(((-.78, 1.5, .12, 0), (-.4, 1.85, -.05, 1), (0, 2.25, .02, 2), (.42, 1.75, .08, 0), (.8, 1.45, -.14, 1))):
        with p.at((x, p.rnd(-.06, .06), .42), rot=(p.rnd(-.06, .06), t, 0)):
            c = STEEL if k != 1 else IRON_L; g = GOLD; bl = l * .68; p.convex([[(s * .075, 0, 0), (0, u * .022, 0), (0, u * .022, bl), (s * .075, 0, bl)] for s in (1, -1) for u in (1, -1)], c, (0, 0, bl / 2), moss=0)
            if k == 2: p.face([(-.02, -.03, .1), (.02, -.03, .1), (.02, -.03, bl), (-.02, -.03, bl)], G_BLOOD, glow=True); p.light((0, -.3, bl * .5), G_BLOOD, .3)
            w = .42 if k else .34; p.convex([[(-w, 0, bl + (.1 if k else 0)), (0, -.05, bl - .06), (w, 0, bl + (.1 if k else 0)), (0, -.04, bl + .07)], [(-w, 0, bl + (.1 if k else 0)), (0, .05, bl - .06), (w, 0, bl + (.1 if k else 0)), (0, .04, bl + .07)]], g, (0, 0, bl), moss=0); p.box(.05, .05, l * .2, (0, 0, bl + .04), LEATHER); p.lathe([(0, 0), (.07, .08), (0, .2)], 4, g, at=(0, 0, bl + l * .2), moss=0)
    for x in (-.95, .97): candle(p, x, -.2, .34, p.rnd(.15, .3), .045, light=.3)


def hay_bale():
    """fardo de mortalhas atado com cordão carmesim"""
    p = Prop('hay_bale', ao=.6, grad=(.8, 1.12), jit=.08); C = mul(BONE, .72)
    for x, y, z, r, l, yw in ((-.02, -.24, .24, .27, 1.35, .04), (.03, .26, .24, .27, 1.25, -.06), (0, 0, .62, .25, 1.2, .1)):
        with p.at((x, y, z), yaw=yw): p.lathe([(r * .45, -l / 2), (r, -l * .36), (r * 1.06, 0), (r, l * .36), (r * .45, l / 2)], 7, mul(C, p.rnd(.88, 1.1)), rot=(0, pi / 2, 0), jit=.025, bot=True, moss=0); [p.lathe([(r * 1.09, a - .03), (r * 1.09, a + .03)], 7, CRIM, rot=(0, pi / 2, 0), cap=False, moss=0) for a in (-l * .22, l * .22)]


def fence_iron():
    p = Prop('fence_iron', ash=.25, ao=.5, grad=(.9, 1.25)); p.box(4, .32, .22, col=STONE_L, ch=.06)
    for z in (.5, 1.55): p.box(4, .05, .06, (0, 0, z), IRON_L, bottom=False)
    for i in range(10):
        x = -1.8 + i * .4; h = 1.95 + (.28 if i % 2 else 0) + .25 * (1 - abs(i - 4.5) / 4.5); p.tube([(x, 0, .2), (x, 0, h)], [.03] * 2, 3, IRON_L); p.lathe([(0, -.05), (.085, .1), (0, .48)], 4, GOLD if i % 2 else IRON_L, at=(x, 0, h - .1), sy=.5, moss=0)
    for i in range(4): x = -1.2 + i * .8; ring(p, (x, 0, 1.02), .24, .28, 8, GOLD_D)
    for x in (-1.97, 1.97): p.box(.15, .15, 2.2, (x * .985, 0, 0), IRON_L, taper=.8, top=False); p.lathe([(0, -.05), (.13, .12), (0, .55)], 4, GOLD, at=(x * .985, 0, 2.2), moss=0)


RUNES = (((-.16, -.09, .16, .09), (.16, .09, .02, -.12)), ((-.18, 0, .18, 0), (.05, 0, .14, .13), (-.02, 0, -.13, -.12)), ((-.15, .1, .15, .1), (0, .1, 0, -.13)), ((-.15, -.11, .02, .11), (.02, .11, .17, -.1)))


def rune(p, o, e, u, n, k, col, s=1., w=.03):
    for x0, y0, x1, y1 in RUNES[k % 4]:
        P, Q = o + (e * x0 + u * y0) * s, o + (e * x1 + u * y1) * s; d = (Q - P).normalized(); t = n.cross(d) * w * s; f = [P - t, Q - t, Q + t, P + t]
        if (f[1] - f[0]).cross(f[2] - f[1]).dot(n) < 0: f.reverse()
        p.face(f, col, glow=True)


def portal_arch():
    """aro de eclipse: anel negro rúnico com coroa de lâminas, segurado por duas mãos"""
    p = Prop('portal_arch', ash=.35, ao=1., grad=(.82, 1.15), spill=.9)
    for r, z, n in ((2.95, 0, 12), (2.45, .17, 10)):
        for i in range(n):
            a, b = 2 * pi * i / n + .02, 2 * pi * (i + 1) / n - .02; q = lambda an, rad, zz: V((rad * cos(an), rad * .72 * sin(an), zz)); c = mul(STONE, p.rnd(.85, 1.12)); zt = z + .17
            p.face([q(a, r, z), q(b, r, z), q(b, r - .05, zt), q(a, r - .05, zt)], mul(c, 1.2), [.8, .8, 1.2, 1.2]); p.face([q(a, r - .05, zt), q(b, r - .05, zt), q(b, r - .7, zt), q(a, r - .7, zt)], c)
    p.lathe([(1.8, .335), (0, .34)], 10, STONE, sy=.72); C = V((0, 0, 2.35))
    N = 20; 
    for i in range(N):
        a, b = 2 * pi * i / N, 2 * pi * (i + 1) / N; m = (a + b) / 2; d = .34; q = lambda an, r, y: C + V((cos(an) * r, y, sin(an) * r)); c = mul(STONE, p.rnd(.95, 1.2))
        fs = [[q(a, 1.72, -d), q(a, 2.18, -d), q(b, 2.18, -d), q(b, 1.72, -d)], [q(a, 1.72, d), q(a, 2.18, d), q(b, 2.18, d), q(b, 1.72, d)], [q(a, 2.18, -d), q(a, 2.32, 0), q(b, 2.32, 0), q(b, 2.18, -d)], [q(a, 2.18, d), q(a, 2.32, 0), q(b, 2.32, 0), q(b, 2.18, d)], [q(a, 1.72, -d), q(b, 1.72, -d), q(b, 1.72, d), q(a, 1.72, d)]]; p.convex(fs, c, q(m, 1.98, 0), ks=[[.85, 1.2, 1.2, .85]] * 2 + [[1.2, 1.5, 1.5, 1.2]] * 2 + [None])
        for sy in (-1, 1):
            if i % 2 == 0: rune(p, q(m, 1.97, sy * (d + .015)), V((cos(m), 0, sin(m))), V((-sin(m), 0, cos(m))), V((0, sy, 0)), i // 2, G_GOLD, 1.0)
        if i % 4 == 0: p.light(q(m, 1.95, -.95), G_GOLD, .6); p.light(q(m, 1.95, .95), G_GOLD, .45)
    ring(p, C, 1.66, 1.73, 24, G_PALE, glow=True); 
    for sy in (-1, 1): ring(p, C + V((0, sy * .36, 0)), 2.13, 2.2, 20, GOLD, two=True) if sy < 0 else None
    for i in range(15):
        a = lerp(-.25, pi + .25, i / 14); l = 1.05 if i == 7 else (.75 if i % 2 else .42); o = V((cos(a), 0, sin(a))); t = V((-sin(a), 0, cos(a))) * .11; b = C + o * 2.24; T = C + o * (2.3 + l); y = V((0, .09, 0)); p.convex([[b - t, b - y, T], [b + t, b - y, T], [b - t, b + y, T], [b + t, b + y, T]], GOLD, b + o * .2, ks=[[.7, .9, 1.3]] * 4, moss=0)
    # mãos de pedra que sustentam o aro
    for s in (-1, 1):
        with p.at((s * 1.62, .02, .25), rot=(-.50, 0, -s * pi / 2)): hand(p, 1.75, curl=(.55, .5, .5, .52, .55), spread=.1, side=s, col=mul(STONE, 1.3), tip=mul(BONE, .75), det=1, n=5, wrist=.2, nail=GOLD)
        for x, h in ((1.35, .3), (1.6, .45), (1.15, .2)): candle(p, s * x, -1.15 - .1 * x, .34, h, .06)
        p.light((s * 1.4, -1.5, 1.0), G_GOLD, .8)


def flagstone():
    """laje negra com arco de ouro incrustado"""
    p = Prop('flagstone', ash=.25, ao=.3, grad=(.98, 1.02), ground=False); N = 8
    for r0, r1, n, c in ((0, .62, 6, STONE_L), (.66, 1.32, 9, STONE), (1.46, 2.12, 11, STONE_L)):
        for i in range(n):
            g = .035 / max(r1, .5); a, b = 2 * pi * i / n + g + r1, 2 * pi * (i + 1) / n - g + r1; h = .05 + p.rnd(-.012, .003); q = lambda an, r, z: V((r * cos(an), r * sin(an), z)); e = p.rnd(-.06, .06) if r1 > 2 else 0; cc = mul(c, p.rnd(.8, 1.05))
            p.face([q(a, r0, h), q(a, r1 + e, h), q(b, r1 + e, h), q(b, r0, h)] if r0 else [q(a, r1, h), q(b, r1, h), (0, 0, h)], cc)
            if r1 > 2: p.face([q(a, r1 + e, h), q(a, r1 + e, 0), q(b, r1 + e, 0), q(b, r1 + e, h)], cc, [1.3, .8, .8, 1.3])
    ring(p, (0, 0, .045), 1.35, 1.43, 18, GOLD_D, axis='z', two=False)


# ------------------------------------------------------------------ props novos
def hand_colossal():
    p = Prop('hand_colossal', ash=.5, ao=3.0, grad=(.72, 1.3), spill=.8); C = mul(STONE, 1.12)
    with p.at((0, .4, 1.6), rot=(.10, .10, .15)): hand(p, 9.6, curl=(.38, .20, .30, .42, .52), spread=.17, side=1, col=C, tip=mul(BONE, .72), det=2, n=7, wrist=.26, nail=GOLD, wr=1.05)
    # estigma: olho na palma; anéis e corrente
    with p.at((.12, .4, 1.6), rot=(.10, .10, .15)): eye(p, (.1, -.92, 2.75), 2.0, 1.0, lash=9, tear=1.5, light=1.3)
    for i in range(9): a = i * 2 * pi / 9 + .2; p.rock(.8, .6, .6, (cos(a) * 2.0, .3 + sin(a) * 1.7, 0), mul(STONE_D, 1.2), n=9, floor=0, yaw=a)
    for i in range(12): a = i * 2.4; r = 1.9 + .9 * (i % 3) / 2; candle(p, cos(a) * r * 1.15, -.2 + sin(a) * r * -.9 if sin(a) > 0 else .1 + sin(a) * r, .12, p.rnd(.3, .7), .09)
    p.light((0, -2.6, .9), G_GOLD, 2.2, R=6)


def stair_floating():
    """lance de escada quebrado que não leva a lugar nenhum"""
    p = Prop('stair_floating', ash=.5, ao=1.2, grad=(.8, 1.2), ground=False); n = 14
    for i in range(n):
        y = -2.9 + i * .44; z = .55 + i * .37; w = 2.0 + p.rnd(-.04, .04); p.box(w, .52, .2, (p.rnd(-.03, .03), y, z), mul(STONE_L, p.rnd(.85, 1.1)), bottom=False, ch=.04, jit=.015); p.face([(-w / 2, y - .265, z + .10), (w / 2, y - .265, z + .10), (w / 2, y - .265, z + .15), (-w / 2, y - .265, z + .15)], GOLD_D, moss=0)
    # ventre de pedra quebrado
    for s in (1, -1):
        a = [(-3.1, .5), (-1.6, .7), (.2, 2.1), (1.8, 3.4), (3.1, 5.5)]; b = [(-3.0, .2), (-1.4, -.35), (.5, .55), (1.9, 2.1), (3.3, 4.6)]
        for i in range(4): f = [(s * .9, b[i][0], b[i][1]), (s * .9, b[i + 1][0], b[i + 1][1]), (s * .9, a[i + 1][0], a[i + 1][1]), (s * .9, a[i][0], a[i][1])]; p.face(f[::s], mul(STONE, p.rnd(.85, 1.1)), [.8, .8, 1.2, 1.2][::s])
    for i in range(4): p.face([(-.9, b[i][0], b[i][1]), (-.9, b[i + 1][0], b[i + 1][1]), (.9, b[i + 1][0], b[i + 1][1]), (.9, b[i][0], b[i][1])], STONE_D)
    for x, y, z, h in ((.3, -.6, -.1, 1.3), (-.4, .6, .4, 1.7), (.4, 1.9, 2.0, 1.2), (-.2, -1.5, -.2, .8)): p.lathe([(0, -h), (.42, .25)], 5, STONE_D, at=(x, y, z), cap=False, jit=.05)
    # corrimão com balaústres e velas
    for s in (-1, 1):
        for i in range(0, n, 3 if s > 0 else 4): y = -2.9 + i * .44; z = .75 + i * .37; pinnacle(p, (s * .92, y, z), .15, 1.25, STONE_L, shaft=.62, gab=False)
        i0 = 0; m = 12 if s > 0 else 8; p.beam((s * .92, -2.9, 1.5), (s * .92, -2.9 + m * .44, 1.5 + m * .37), .09, col=GOLD, ref=(1, 0, 0), moss=0)
    for i in range(1, n, 2): s = 1 if i % 4 == 1 else -1; candle(p, s * p.rnd(.45, .75), -2.9 + i * .44, .75 + i * .37, p.rnd(.15, .4), .06, light=.4)


def door_lone():
    """porta dourada de pé, sozinha, entreaberta para a luz"""
    p = Prop('door_lone', ash=.3, ao=1., grad=(.85, 1.12), spill=1.1); w, h = 1.9, 4.3
    p.box(4.0, 2.4, .16, col=STONE, ch=.05, jit=.02); p.box(3.2, 1.7, .16, (0, 0, .15), STONE_L, ch=.05, jit=.015)
    with p.at((0, 0, .3)):
        arch_band(p, w, h, .62, .30, n=8, col=STONE_L, seg_var=.08); arch_band(p, w - .01, h - .0, .74, .10, n=8, col=GOLD, seg_var=.04, inner=False); 
        for s in (-1, 1): pinnacle(p, (s * 1.45, 0, 0), .42, 5.2, STONE, shaft=.62, crock=2)
        top, zs = ogive(w, h); X_ = [lerp(-w / 2, w / 2, i / 8) for i in range(9)]; P = [(-w / 2, 0), (w / 2, 0)] + [(x, max(zs, top(x))) for x in X_[::-1]]
        m = (-.12, h * .34)
        for i in range(len(P)):  # luz em leque: núcleo pálido, borda de brasa
            a, b = P[i], P[(i + 1) % len(P)]; ca, cb = [mixc(G_GOLD, (.95, .34, .06), clamp(abs(q[1] - m[1]) / h * 1.5)) for q in (a, b)]; p.face([(m[0], .12, m[1]), (a[0], .12, a[1]), (b[0], .12, b[1])], [G_PALE, ca, cb], glow=True); p.face([(m[0], .16, m[1]), (b[0], .16, b[1]), (a[0], .16, a[1])], [G_PALE, cb, ca], glow=True)
        # folhas entreabertas
        for s, op in ((-1, 1.05), (1, .42)):
            with p.at((s * w / 2, -.1, 0), rot=(0, 0, s * op)):
                X2 = [0, w * .16, w * .33, w * .5]; q = lambda x, y, z: (-s * x, y, z)
                for a, b in zip(X2, X2[1:]):
                    ta, tb = max(zs, top(w / 2 - a)), max(zs, top(w / 2 - b))
                    for y in (-.05, .05): f = [q(a, y, .02), q(b, y, .02), q(b, y, tb), q(a, y, ta)]; f = f if (s < 0) == (y < 0) else f[::-1]; p.face(f, mul(GOLD, p.rnd(.72, .95)), [.6, .6, 1.2, 1.2] if (s < 0) == (y < 0) else [1.2, 1.2, .6, .6], moss=0)
                e = w * .5; f = [q(e, -.05, .02), q(e, .05, .02), q(e, .05, h - .02), q(e, -.05, h - .02)]; p.face(f if s < 0 else f[::-1], GOLD, two=True, moss=0)
                for z in (.5, 1.45, 2.4): 
                    c = V(q(w * .25, 0, z)); 
                    for y in (-.065, .065): f = [c + V((0, y, -.36)), c + V((.26, y, 0)), c + V((0, y, .36)), c + V((-.26, y, 0))]; p.face(f if y < 0 else f[::-1], GOLD_D, moss=0, jit=0); g = [c + V((0, y * 1.25, -.2)), c + V((.14, y * 1.25, 0)), c + V((0, y * 1.25, .2)), c + V((-.14, y * 1.25, 0))]; p.face(g if y < 0 else g[::-1], G_BLOOD, glow=True)
        p.light((.1, -1.0, 1.0), G_PALE, 2.4, R=6); p.light((0, -.5, 2.6), G_GOLD, 1.4); p.light((0, .8, 1.5), G_GOLD, 1.8, R=6)
        # luz que escorre pelo chão
        p.face([(-.35, -.55, .02), (-.75, -1.3, -.13 + .15), (.35, -1.3, .02), (.3, -.55, .02)], [G_PALE, G_AMB, G_AMB, G_PALE], glow=True) if False else None
        eclipse(p, (0, 0, h + 1.25), .42, 12, 12, .55)


def eye_obelisk():
    p = Prop('eye_obelisk', ash=.4, ao=1.2, grad=(.8, 1.2), spill=.9); p.box(2.1, 2.1, .3, col=STONE_D, ch=.08, jit=.02); p.box(1.6, 1.6, .5, (0, 0, .28), STONE, ch=.1, jit=.015)
    p.box(1.05, 1.05, 4.6, (0, 0, .75), STONE, taper=.62, top=False); T = V((0, 0, 6.15)); r = .325; q = [V((-r, -r, 5.35)), V((r, -r, 5.35)), V((r, r, 5.35)), V((-r, r, 5.35))]; p.convex([[q[i], q[(i + 1) % 4], T] for i in range(4)], GOLD, (0, 0, 5.4), ks=[[.7, .7, 1.3]] * 4, moss=0)
    for sx in (-1, 1):
        for sy in (-1, 1): p.beam((sx * .52, sy * .52, .75), (sx * .33, sy * .33, 5.35), .07, col=GOLD_D, bottom=False, top=False, moss=0)
    for k in range(4):
        with p.at((0, 0, 0), yaw=k * pi / 2):
            with p.at((0, -.44, 3.55), rot=(-.043, 0, 0)):
                if k == 0: eye(p, (0, -.06, 0), 1.25, .72, lash=9, tear=1.4, light=1.6)
                elif k == 2: eye(p, (0, -.06, 0), 1.0, .5, lash=7, light=1.)
                else: [rune(p, V((0, -.02 - .012 * 0, -.8 + i * .65)), V((1, 0, 0)), Z, V((0, -1, 0)), i + k, G_GOLD, 1.25) for i in range(3)]; p.light((0, -.6, 0), G_GOLD, .7)
            for i in range(2): rune(p, V((0, -.505 + i * .02, 1.35 + i * .55)), V((1, 0, 0)), Z, V((0, -1, 0)), i + k, G_AMB, 1.1)
    ring(p, (0, 0, 5.0), .85, .95, 16, GOLD, axis='z', th=.06); rays(p, (0, 0, 5.0), .96, .3, 16, .04, GOLD, axis='z')


def statue_weeping():
    p = Prop('statue_weeping', ash=.4, ao=1.3, grad=(.78, 1.2), spill=.8)
    p.lathe([(1.5, 0), (1.45, .25), (1.2, .32), (1.15, .75), (1.3, .85), (1.25, .98)], 8, STONE, cols=[STONE_L, STONE_L, STONE, STONE_L, STONE_L], phase=pi / 8)
    figure(p, 5.0, (0, 0, .95), robe=mul(BONE, .62), face=BONE, weep=1.6, n=12, flare=1.1)
    # lágrimas que escorrem pelo manto e poça
    for s in (-1, 1): X_ = s * .13; P = [(X_, -.50, 3.75), (X_ * 1.3, -.53, 3.2), (X_ * 1.5, -.60, 2.5), (X_ * 1.9, -.74, 1.7), (X_ * 2.2, -1.0, 1.0)]; [p.face([V(a) - V((.03, 0, 0)), V(b) - V((.026, 0, 0)), V(b) + V((.026, 0, 0)), V(a) + V((.03, 0, 0))], [G_BLD2, G_BLOOD, G_BLOOD, G_BLD2], glow=True, two=True) for a, b in zip(P[1:], P[2:])] if s else None
    p.face([(cos(a) * (.62 + .16 * sin(3 * a)), -1.62 + sin(a) * (.42 + .1 * cos(2 * a)), .02) for a in [2 * pi * i / 11 for i in range(11)]], G_BLOOD, glow=True); p.light((0, -1.6, .5), G_BLOOD, 1.1)
    for x, y, h in ((-1.0, -1.35, .4), (-1.25, -1.1, .25), (1.05, -1.3, .32), (1.3, -1.0, .5), (.8, -1.55, .2)): candle(p, x, y, 0, h, .065, light=.4)


def candle_field():
    p = Prop('candle_field', ao=.35, ash=0, grad=(.9, 1.05), spill=.5, ao_k=.4); 
    n = 38
    p.face([(cos(a) * (1.3 + .18 * sin(3 * a)), sin(a) * (1.3 + .15 * cos(4 * a)), .025) for a in [2 * pi * i / 12 for i in range(12)]], mul(BONE, .5), moss=0)
    for i in range(n):
        a = i * 2.39996; r = 1.42 * math.sqrt((i + .4) / n) * p.rnd(.92, 1.05); h = p.rnd(.10, .30) + .42 * max(0, 1 - r / 1.1) * p.rnd(.4, 1.); candle(p, cos(a) * r, sin(a) * r, .01, h, p.rnd(.045, .075), n=3)
    for i in range(6): a = i * pi / 3; p.light((cos(a) * .8, sin(a) * .8, .75), G_GOLD, .5)


def chain_censer():
    p = Prop('chain_censer', ash=.1, ao=.6, grad=(1.0, 1.0), spill=.9, ground=False)
    chain(p, (0, 0, 4.15), (0, 0, 14.0), .62, .13, IRON_L); c = 2.5
    # três correntes curtas, corpo perfurado de ouro
    for i in range(3): a = i * 2 * pi / 3 + .3; o = V((cos(a), sin(a), 0)); p.tube([o * .42 + Z * 2.75, o * .2 + Z * 3.5, Z * 4.15], [.025] * 3, 3, GOLD, moss=0)
    p.lathe([(0, c - .75), (.10, c - .55), (.40, c - .22), (.48, c + .02), (.44, c + .18)], 8, GOLD, cols=[GOLD, GOLD_D, GOLD, GOLD], cap=False, moss=0)
    p.lathe([(.38, c + .16), (.42, c + .48)], 8, None, cols=[[G_PALE, G_PALE, G_AMB, G_AMB]], cap=False, glow=True)
    for i in range(8): a = i * pi / 4; o = V((cos(a), sin(a), 0)); p.tube([o * .43 + Z * (c + .14), o * .46 + Z * (c + .5)], [.032] * 2, 3, GOLD_D, moss=0)
    p.lathe([(.50, c + .48), (.36, c + .68), (.13, c + .98), (.16, c + 1.06), (0, c + 1.4)], 8, GOLD, cols=[GOLD, GOLD_D, GOLD, GOLD], bot=True, cap=False, moss=0); ring(p, (0, 0, c + .02), .52, .60, 12, GOLD, axis='z'); rays(p, (0, 0, c + .02), .6, .2, 12, .035, GOLD, axis='z')
    p.light((0, 0, c + .3), G_GOLD, .8); [p.light((cos(a) * .7, sin(a) * .7, c + .3), G_GOLD, .7) for a in (0, 2.1, 4.2)]


def ruin_floating():
    """fragmento de nave: pilar, meio arco e janela, com raízes de pedra; origem no centro"""
    p = Prop('ruin_floating', ash=.5, ao=1.8, grad=(.78, 1.2), ground=False, spill=.7)
    with p.at((0, 0, -4)):
        # ilha de rocha invertida
        P = [(cos(a) * r * p.rnd(.85, 1.15), sin(a) * r * .55 * p.rnd(.85, 1.15), z) for z, r in ((2.7, 3.3), (2.2, 3.1), (1.2, 2.0), (.3, .9), (-.6, .25)) for a in [2 * pi * i / 9 + z for i in range(9)]]; p.hull(P, STONE_D)
        for x, y, h in ((-1.9, .2, 1.6), (1.6, -.3, 1.9), (.5, .5, 2.2)): p.lathe([(0, -h), (.5, .6)], 5, STONE_D, at=(x, y, 1.5), cap=False, jit=.06)
        arch_band(p, 2.6, 4.4, .8, .42, n=8, col=STONE_L, base=0) if False else None
        with p.at((0, 0, 2.6)):
            I, O = arch_band(p, 2.7, 4.5, .85, .45, n=8, col=STONE_L)
            lancet(p, 2.5, 4.35, (0, .1, 0), cols=3, rows=4, lk=1.2, blood=.3, gold=True, side=False, sill=False); 
            with p.at((0, .1, 0), yaw=pi): lancet(p, 2.5, 4.35, (0, -.05, 0), cols=3, rows=4, lk=1.2, blood=.3, side=False, sill=False)
            for s, h in ((-1, 6.6), (1, 4.1)): p.box(.95, 1.15, h * .62, (s * 2.25, 0, 0), STONE, taper=.92, jit=.05, ch=.12); 
            pinnacle(p, (-2.25, 0, 4.0), .8, 3.4, STONE, shaft=.3, crock=2); 
            fly(p, (2.2, 0, 2.5), (3.6, 0, 3.3), .4, .4)
            p.box(.6, .9, .7, (3.75, 0, 3.0), STONE, jit=.08, rot=(.2, .5, .1), bottom=True); p.box(.4, .5, .4, (4.3, .1, 4.0), STONE_L, jit=.05, rot=(.6, .3, .1), bottom=True)
        for x in (-.8, .3, 1.0): candle(p, x, -.9, 2.72, p.rnd(.3, .55), .08, light=.6)


def spire_black():
    """pináculo de catedral, 28 m: silhueta para o horizonte"""
    p = Prop('spire_black', ash=.4, ao=3., grad=(.75, 1.35), spill=.8)
    octa(p, [3.4, 3.2, 2.6, 2.45, 2.3], [0, 1.6, 2.2, 7, 12], 8, STONE); octa(p, [2.3, 2.65, 2.65], [12, 12.5, 13], 8, STONE_L); octa(p, [1.9, 1.7], [13, 17], 8, STONE); octa(p, [1.7, 2.0, 2.0], [17, 17.3, 17.7], 8, STONE_L)
    for i in range(8):
        a = pi / 8 + i * pi / 4; c, s = cos(a), sin(a); p.box(.5, .9, 12.2, (c * 2.75, s * 2.75, 0), STONE_L, yaw=a + pi / 2, taper=(.7, .5), top=False, back=False, off=(0, 0)); pinnacle(p, (c * 2.6, s * 2.6, 12.2), .62, 4.6, STONE, shaft=.28, gab=False, yaw=a, crock=1); fly(p, (c * 2.6, s * 2.6, 13.8), (c * 1.7, s * 1.7, 16.3), .4, .22, n=2); 
        if i % 2: pinnacle(p, (c * 1.85, s * 1.85, 17.5), .4, 3.0, STONE, shaft=.2, gab=False, yaw=a)
        m = i * pi / 4 - pi / 2
        with p.at((cos(m) * 2.2, sin(m) * 2.2, 0), yaw=m + pi / 2): lancet(p, .95, 5.4, (0, -.05, 5.4), cols=1, rows=4, seg=1, side=False, sill=False, lk=1.2)
        with p.at((cos(m) * 1.62, sin(m) * 1.62, 0), yaw=m + pi / 2): p.window(.55, 2.6, (0, -.05, 13.8), arch=.4, fr=.1, t=.1, col=GOLD, bars=0, g0=G_PALE, g1=G_AMB, sill=False, side=False)
    T = spire(p, 1.75, 17.6, 26.4, 8, SLATE, 4, tip=(.3, 0), ribs=2, cro=4); p.lathe([(.12, -.4), (.2, 0), (0, 1.5)], 4, GOLD, at=T, moss=0, cap=False); eclipse(p, T + Z * .6, .75, 14, 14, .5)


def mirror_tall():
    p = Prop('mirror_tall', ash=.15, ao=.7, grad=(.88, 1.12), spill=.7); w, h = 1.35, 3.35
    for s in (-1, 1): p.tube([(s * .95, -.55, 0), (s * .92, -.2, .22), (s * .85, 0, .5)], [.06, .09, .1], 5, GOLD_D, moss=0); p.tube([(s * .95, .6, 0), (s * .92, .2, .22), (s * .85, 0, .5)], [.06, .09, .1], 5, GOLD_D, moss=0)
    p.box(1.9, .3, .16, (0, 0, .35), GOLD_D, bottom=True, ch=.04, moss=0)
    with p.at((0, 0, .5), rot=(-.04, 0, 0)):
        arch_band(p, w, h, .16, .16, n=10, col=GOLD, seg_var=.05); arch_band(p, w + .3, h + .22, .1, .07, n=10, col=GOLD_D, seg_var=.05, inner=False)
        top, zs = ogive(w, h); N = 8; X_ = [lerp(-w / 2, w / 2, i / N) for i in range(N + 1)]
        # vidro pálido com reflexo escuro de uma silhueta que não está lá
        g = lambda x, z: mixc((.95, .88, .72), (.42, .30, .14), clamp(abs(x) / w * 1.3 + abs(z / h - .55) * .7)); Zs = [0, zs * .5, zs]
        for a, b in zip(X_, X_[1:]):
            for z0, z1 in zip(Zs, Zs[1:]): f = [(a, -.02, z0), (b, -.02, z0), (b, -.02, z1), (a, -.02, z1)]; p.face(f, [g(q[0], q[2]) for q in f], glow=True)
            f = [(a, -.02, zs), (b, -.02, zs), (b, -.02, max(zs, top(b))), (a, -.02, max(zs, top(a)))]; f = f if a > -w / 2 and b < w / 2 else (f[:3] if a <= -w / 2 else [f[0], f[1], f[3]]); p.face(f, [g(q[0], q[2]) for q in f], glow=True)
        S = [(-.30, 0), (.30, 0), (.20, .9), (.27, 1.45), (.10, 1.66), (.13, 1.9), (0, 2.12), (-.13, 1.9), (-.10, 1.66), (-.27, 1.45), (-.20, .9)]; p.face([(x, -.035, z) for x, z in S], (.07, .055, .06), moss=0, jit=0)
        for s in (-1, 1): p.face([(s * .025, -.045, 1.90), (s * .085, -.045, 1.92), (s * .055, -.045, 1.95)][::s], G_GOLD, glow=True)
        P = [(x, .03, z) for x, z in [(-w / 2, 0), (w / 2, 0)] + [(x, max(zs, top(x))) for x in X_[::-1]]]; p.face(P[::-1], OBS, moss=0)
        crockets(p, (.88, 0, zs), (.1, 0, h + .35), 4, .12, out=(.8, 0, .5)); crockets(p, (-.88, 0, zs), (-.1, 0, h + .35), 4, .12, out=(-.8, 0, .5)); p.lathe([(0, 0), (.1, .16), (0, .6)], 4, GOLD, at=(0, 0, h + .2), moss=0)
        for s in (-1, 1): 
            with p.at((s * .98, -.02, .55), rot=(0, -s * .12, s * pi / 2)): hand(p, .62, curl=(.3, .45, .45, .45, .5), side=s, col=GOLD_D, tip=GOLD, det=1, n=4, wrist=0)
        p.light((0, -.8, 1.6), G_PALE, 1.1)


# ------------------------------------------------------------------ extras
def wall_banner():
    p = Prop('wall_banner', ash=.2, ao=.6, ground=False, grad=(.9, 1.1)); p.beam((-1.0, -.25, 4.3), (1.0, -.25, 4.3), .1, col=GOLD, moss=0)
    for x in (-.7, .7): p.beam((x, 0, 4.3), (x, -.28, 4.3), .08, col=IRON_L)
    banner_cloth(p, 1.6, 3.9, (0, -.28, 4.28), two=False, wave=.12)
def candle_cluster():
    p = Prop('candle_cluster', ao=.3, grad=(.9, 1.05), spill=.6, ash=0); p.lathe([(.42, 0), (.34, .05)], 8, mul(BONE, .5), jit=.03, moss=0)
    for i in range(8): a = i * 2.4; r = .12 * math.sqrt(i); candle(p, r * cos(a), r * sin(a), .03, p.rnd(.12, .5) * (1.25 - r), .055)
    p.light((0, -.2, .6), G_GOLD, .5); p.light((0, .2, .6), G_GOLD, .4)
def sack_pile():
    """monte de caveiras e máscaras partidas"""
    p = Prop('sack_pile', ash=.15, ao=.5, grad=(.8, 1.12), moss=0)
    for x, y, z, s, yw, rx in ((-.42, -.1, .22, .62, .3, -.5), (.4, -.15, .2, .6, -.4, -.4), (0, -.35, .2, .55, .05, -.7), (0, .05, .52, .66, -.1, -.3), (.35, .3, .3, .6, -1.9, -.4), (-.35, .32, .28, .6, 2.0, -.4)): mask_(p, (x, y, z), s, yw, rx, mul(BONE, p.rnd(.8, 1.)))
    p.rock(.6, .5, .3, (0, 0, 0), mul(STONE, 1.1), n=10, floor=0); p.lathe([(.05, 0), (.05, .1)], 4, BONE, at=(.05, -.1, .7)); candle(p, .02, .02, .78, .16, .05, light=.5)


ALL = [wall_segment, wall_tower, gate_arch, house_a, house_b, house_tall, forge, apothecary, market_stall, shrine_brazier, statue_knight, lamp_post, banner_pole, crate, barrel, cart, well, bench, weapon_rack, hay_bale, fence_iron, portal_arch, flagstone,
       hand_colossal, stair_floating, door_lone, eye_obelisk, statue_weeping, candle_field, chain_censer, ruin_floating, spire_black, mirror_tall, wall_banner, candle_cluster, sack_pile]
if __name__ == '__main__':
    for f in ALL:
        if not SEL or f.__name__ in SEL: f()
    root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../..'))
    export(os.path.join(root, 'game/assets/models/kit_hub.glb'), rows=not SEL)
