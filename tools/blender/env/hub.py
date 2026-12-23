"""kit_hub.glb — Bastião de Cinzalva. uso: python3 tools/blender/env/hub.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

SEL = sys.argv[1:]


def side(p, k, W, D, z=0., out=0.):
    """referencial de parede: k 0 frente(-Y) 1 direita(+X) 2 fundos 3 esquerda"""
    d = (D if k % 2 == 0 else W) / 2 + out
    return p.at(((0, -d, z), (d, 0, z), (0, d, z), (-d, 0, z))[k], yaw=k * pi / 2)


def timber(p, w, z0, z1, posts, braces=(), col=WOOD_D, mid=None, bw=.2):
    """enxaimel na parede local"""
    p.strip((-w / 2 - .06, z0 + .1), (w / 2 + .06, z0 + .1), bw * 1.25, .13, col, ends=True, k=1.1)
    p.strip((-w / 2, z1 - .08), (w / 2, z1 - .08), bw, .1, col)
    for x in posts: p.strip((x + p.rnd(-.05, .05), z0 + .15), (x + p.rnd(-.05, .05), z1), bw, .09, col, k=p.rnd(.9, 1.15))
    for a, b in braces: p.strip(a, b, bw * .8, .07, col, k=p.rnd(.85, 1.1))
    if mid: p.strip((mid[0], mid[2]), (mid[1], mid[2]), bw * .75, .08, col)


def plaster(p, w, z0, z1, nx=3, col=PLASTER, wt=None):
    p.bricks(w, z0, z1, 2, w / nx, col, var=.07, moss=.15, wt=wt)


def gable(p, w, z0, z1, col=PLASTER, y=0.):
    """triângulo da empena com dois níveis"""
    h = z1 - z0; m = z0 + h * .45; hw = w / 2 * .55
    for f in ([(-w / 2, y, z0), (0, y, z0), (0, y, m), (-hw, y, m)], [(0, y, z0), (w / 2, y, z0), (hw, y, m), (0, y, m)]): p.face(f, mul(col, p.rnd(.88, 1.0)), [.8, .85, 1, 1], moss=.1)
    p.face([(-hw, y, m), (hw, y, m), (0, y, z1)], mul(col, .85), [1, 1, .75], moss=.1)


def gable_roof(p, hw, y0, y1, ze, zr, over=.45, flare=.35, rows=6, cols=5, col=SLATE, board=WOOD_D, sag=.18, lift=.1, ash=1.):
    """duas águas, cumeeira ao longo de Y (de y0 a y1), beiral arrebitado e cumeeira selada"""
    H = zr - ze
    def fn(sg):
        def f(u, t):
            y = lerp(y0, y1, u if sg > 0 else 1 - u); x = (hw + over) * (1 - t); z = ze - over * H / hw * .55 + (H + over * H / hw * .55) * (t - flare * t * (1 - t) * .75)
            return V((sg * x, y + (0 if t < .8 else 0), z - sag * sin(pi * u) * t))
        return f
    for sg in (1, -1):
        f = fn(sg); p.tiles(f, rows, cols, col, lift=lift, ash=ash)
        for e in (0, 1):
            T = [0, .42, 1]; pts = [f(e, t) for t in T]; sy = -1 if (e == 0) == (sg > 0) else 1
            for a, b in zip(pts, pts[1:]): p.beam(a + V((0, sy * .05, -.06)), b + V((0, sy * .05, -.06)), .13, .28, board, ref=(0, 1, 0), bottom=False, top=False)
    n = 3; R = [fn(1)(i / n, 1) + V((0, 0, .06)) for i in range(n + 1)]; R[0].y -= .18 * (1 if y1 > y0 else -1); R[-1].y += .12
    for a, b in zip(R, R[1:]): p.beam(a, b, .24, .22, mul(col, .8), ref=(0, 0, 1), jit=.03)
    # pináculo torto
    a = R[0]; p.beam(a - V((0, -.05, .25)), a + V((0, -.1, .75)), .14, col=board, taper=.25)
    p.box(.24, .24, .2, a + V((0, -.03, .22)), IRON, yaw=.6, taper=.5)


def chimney(p, at, h, w=.8, col=STONE_D, glow=True):
    x, y, z = at; n = 3; hh = h / n
    for i in range(n):
        q = w * (1 - i * .06); p.box(q, q * .9, hh + .02, (x + p.rnd(-.05, .05), y + p.rnd(-.05, .05), z + i * hh), mul(col, p.rnd(.9, 1.15)), yaw=p.rnd(-.07, .07), taper=.96, jit=.02, top=False)
    p.box(w * 1.12, w * 1.05, .2, (x, y, z + h), mul(col, 1.15), yaw=.05, ch=.06, bottom=True)
    for s in (-1, 1): p.lathe([(w * .19, 0), (w * .14, .48)], 5, (.52, .30, .24), at=(x + s * w * .24, y, z + h + .16), jit=.01, cap=not glow, rot=(p.rnd(-.1, .1), p.rnd(-.1, .1), 0))
    if glow:
        for s in (-1, 1): p.face([(x + s * w * .24 + cos(i * 2 * pi / 5) * w * .15, y + sin(i * 2 * pi / 5) * w * .15, z + h + .6) for i in range(5)], G_ORG, glow=True)


def door(p, w, h, at=(0, 0), col=WOOD, frame=STONE_L, lamp=True, steps=True):
    x, z = at; a = h * .28
    with p.at((x, 0, z)):
        n = 4
        for i in range(n):
            u0, u1 = -w / 2 + w * i / n, -w / 2 + w * (i + 1) / n; top = lambda u: h - a * abs(u) * 2 / w
            p.face([(u0, -.05, 0), (u1, -.05, 0), (u1, -.05, top(u1)), (u0, -.05, top(u0))], mul(col, p.rnd(.8, 1.15)), [.8, .8, 1.05, 1.05])
        for zz in (.25, .66): p.face([(-w * .46, -.07, h * zz), (w * .46, -.07, h * zz), (w * .46, -.07, h * zz + .1), (-w * .46, -.07, h * zz + .1)], IRON)
        p.box(.09, .1, .16, (w * .33, -.1, h * .45), GOLD, back=False)
        pts = [(-w / 2, 0), (-w / 2, h - a), (0, h), (w / 2, h - a), (w / 2, 0)]
        for i, (q, r) in enumerate(zip(pts, pts[1:])):
            m = 1
            for j in range(m):
                A = V((lerp(q[0], r[0], j / m), lerp(q[1], r[1], j / m))); B = V((lerp(q[0], r[0], (j + 1) / m), lerp(q[1], r[1], (j + 1) / m))); d = (B - A).normalized(); o = V((-d.y, d.x)) * .13
                p.strip(A + o, B + o, .3 * p.rnd(.9, 1.2), .17 * p.rnd(.85, 1.3), mul(frame, p.rnd(.85, 1.05)), ends=True)
        if steps:
            p.box(w + .9, .75, .16, (0, -.38, -z), STONE, jit=.03, ch=.05)
            if z > .2: p.box(w + .5, .45, z, (0, -.22, -z), STONE_L, jit=.03, ch=.04)
        if lamp:
            p.beam((w / 2 + .42, 0, h * .93), (w / 2 + .42, -.5, h * 1.0), .06, col=IRON); p.lantern((w / 2 + .42, -.45, h * .93 - .52), .27, hang=.08, lk=1.1)


def lean(kx, ky, tw=0., bulge=0., h=8., cz=0.):
    def f(v):
        t = max(0, v.z - cz) / h; a = tw * t; c, s = cos(a), sin(a); x, y = v.x * c - v.y * s, v.x * s + v.y * c; b = 1 + bulge * sin(pi * clamp(t * 1.3))
        return V((x * b + kx * t * t + kx * .35 * sin(t * 5), y * b + ky * t * t, v.z))
    return f


# ------------------------------------------------------------------ muralha
def wall_segment():
    p = Prop('wall_segment', moss=.55, ash=.45, moss_col=(.34, .43, .30), grad=(.74, 1.08), ao=1.5)
    for k in (0, 2):
        with side(p, k, 8, 2):
            p.bricks(8, 0, 1.1, 2, 1.35, STONE_D, y0=0, y1=.04, k=1.05)
            p.bricks(8, 1.1, 5.2, 6 if k == 0 else 5, 1.15 if k == 0 else 1.6, STONE, proud=.13 if k == 0 else .06, y0=.10, y1=.16)
            p.face([(-4, .04, 1.1), (4, .04, 1.1), (4, .10, 1.13), (-4, .10, 1.13)], STONE_L)
            for i in range(6 if k == 0 else 0): p.box(.34, .3, .5, (-3.33 + i * 1.333, .06, 4.78), STONE_L, taper=(1, 1.), jit=.02, bottom=True, top=False, back=False)
            p.box(8, .34, .34, (0, .06, 5.2), mul(STONE_L, .95), bottom=True, ch=.07)
    p.face([(-4, -.9, 5.5), (4, -.9, 5.5), (4, .9, 5.5), (-4, .9, 5.5)], STONE, moss=.6)
    for x in (-4, 4):
        p.face([(x, -.98, 0), (x, .98, 0), (x, .88, 5.5), (x, -.88, 5.5)][::1 if x > 0 else -1], STONE_D)
    for x in (-3, -1, 1, 3):
        h = 1.42 + p.rnd(-.12, .06); p.box(1.22 + p.rnd(-.08, .08), .5, h, (x, -.72, 5.52), mul(STONE, p.rnd(.93, 1.1)), jit=.03, ch=.16, taper=(.97, .92))
    for x in (-2, 0, 2): p.box(.84, .42, .5, (x, -.72, 5.52), STONE_D, jit=.03)
    p.box(8, .3, .62, (0, .82, 5.52), STONE_D, ch=.07)
    # contraforte central + seteiras
    p.box(1.25, .75, 1.3, (0, -1.0, 0), STONE_D, jit=.04, ch=.12); p.box(.95, .52, 2.5, (0, -.98, 1.2), STONE, jit=.04, taper=(.92, .55), ch=.3)
    for x in (-2, 2):
        with p.at((x, -.86, 2.9)):
            p.window(.2, 1.15, arch=.2, fr=.16, t=.1, col=STONE_L, bars=0, g0=G_AMB, g1=G_ORG, lk=1.8)
    p.rock(.45, .35, .3, (2.9, -1.2, 0), STONE_D, n=8, floor=0)


def ring_bricks(p, rs, zs, n, col, var=.14, proud=0):
    """torre redonda: rs/zs por fiada; cor por pedra"""
    for j in range(len(zs) - 1):
        for i in range(n):
            a, b = 2 * pi * i / n, 2 * pi * (i + 1) / n; q = lambda an, r, z: V((r * cos(an), r * sin(an), z))
            c = mul(col, 1 + p.rnd(-var, var)); o = j % 2 * pi / n
            P = [q(a + o, rs[j], zs[j]), q(b + o, rs[j], zs[j]), q(b + o, rs[j + 1], zs[j + 1]), q(a + o, rs[j + 1], zs[j + 1])]
            if p.r.random() < proud:
                m = sum(P, V((0, 0, 0))) / 4; nn = V((m.x, m.y, 0)).normalized() * .1; T = [m + (v - m) * .84 + nn for v in P]; p.face(T, mul(c, 1.12), [.95, .95, 1.1, 1.1])
                for k in range(4): p.face([P[k], P[(k + 1) % 4], T[(k + 1) % 4], T[k]], c, [.8, .8, 1.15, 1.15])
            else: p.face(P, c, [.8, .8, 1.12, 1.12])


def cone_roof(p, r, z0, z1, n, rows, col=SLATE, at=(0, 0), tip=(0, 0), flare=.3, lift=.1, finial=True, flag=None):
    def fn(u, t):
        a = 2 * pi * u; q = r * (1 - t) * (1 - flare * t * 1.1 * (1 - t) * 1.6)
        return V((at[0] + cos(a) * q + tip[0] * t * t, at[1] + sin(a) * q + tip[1] * t * t, lerp(z0, z1, t)))
    p.tiles(fn, rows, n, col, wrap=True, lift=lift, rag=.3)
    T = V((at[0] + tip[0], at[1] + tip[1], z1))
    if finial:
        k = r / 3.6; p.lathe([(.16 * k, -.5 * k), (.2 * k, -.12 * k), (.07 * k, .02), (.17 * k, .18 * k), (0, 1.0 * k)], 5, IRON_L, at=T, cap=False)
    if flag:
        p.cloth(.9, 1.5, T + V((.55, 0, .75)), nx=2, nz=2, rot=(0, -1.35, 0), emblem=None, wave=.2)


def wall_tower():
    p = Prop('wall_tower', moss=.5, ash=.5, moss_col=(.34, .43, .30), ao=1.8)
    with p.warp(lambda v: V((v.x + .012 * v.z * v.z * .25, v.y, v.z))):
        ring_bricks(p, [3.5, 3.42, 3.12, 3.08, 3.04, 3.0, 2.98, 2.96, 2.95], [0, .9, 1.25, 2.3, 3.3, 4.3, 5.2, 6.1, 6.9], 12, STONE, proud=.06)
        # galeria em balanço
        for i in range(12):
            a = 2 * pi * (i + .5) / 12; p.box(.3, .8, .75, (cos(a) * 3.1, sin(a) * 3.1, 6.25), WOOD_D, yaw=a + pi / 2, taper=1, back=False, top=False, bottom=False, off=(0, -.2))
        ring_bricks(p, [3.42, 3.46], [6.9, 7.15], 12, WOOD_D)
        p.lathe([(2.9, 6.85), (3.42, 6.9)], 12, WOOD_D, cap=False)
        for i in range(12):
            a = 2 * pi * (i + .5) / 12
            with p.at((cos(a) * 3.28, sin(a) * 3.28, 0), yaw=a + pi / 2):
                w = 1.74; p.face([(-w / 2, 0, 7.15), (w / 2, 0, 7.15), (w / 2, 0, 8.7), (-w / 2, 0, 8.7)], mul(PLASTER, p.rnd(.8, .98)), moss=.1)
                p.strip((-w / 2, 7.1), (-w / 2, 8.7), .22, .14, WOOD_D)
                if i % 2: p.window(.62, 1.0, (0, 0, 7.4), fr=.1, col=WOOD_D, sill=False, side=False, lk=.8)
                else: p.strip((-w / 2, 7.3), (w / 2, 8.6), .16, .09, WOOD)
        cone_roof(p, 3.72, 8.3, 12.9, 11, 6, tip=(.45, -.2), flag=1)
    for a, z in ((-pi / 2, 3.4), (-pi / 2 + 1.05, 5.0), (-pi / 2 - 1.05, 5.0), (pi / 2, 4.2), (pi / 2 + 1.05, 2.6)):
        with p.at((cos(a) * 3.02, sin(a) * 3.02, z), yaw=a + pi / 2): p.window(.34, 1.15, arch=.25, fr=.16, t=.14, col=STONE_L, bars=0, lk=1.8)
    p.rock(.6, .5, .4, (2.3, -3.0, 0), STONE_D, n=9, floor=0); p.rock(.4, .4, .3, (-3.2, -1.9, 0), STONE_D, n=8, floor=0)


def gate_arch():
    p = Prop('gate_arch', moss=.45, ash=.5, moss_col=(.34, .43, .30), ao=1.8)
    N = 12; zs = 1.7; rise = 7 - zs; RR = (rise * rise + 4.5 * 4.5) / 9
    def arc(t):  # arco ogival 9 x 7
        x = lerp(-4.5, 4.5, t); return V((x, 0, zs + math.sqrt(max(0, RR * RR - (abs(x) + RR - 4.5) ** 2))))
    A = [arc(t) for t in (0, .012, .05, .125, .22, .35, .5, .65, .78, .875, .95, .988, 1)]
    for sy in (-1, 1):
        y = 1.35 * sy
        for i in range(N):
            a, b = A[i], A[i + 1]; zt = 9.0; m = 3 if max(a.z, b.z) < 6.2 else 2
            for j in range(m):
                q = lambda v, t: V((v.x, y, lerp(v.z, zt, t))); f = [q(a, j / m), q(b, j / m), q(b, (j + 1) / m), q(a, (j + 1) / m)]
                p.face(f if sy < 0 else f[::-1], mul(STONE, p.rnd(.84, 1.12)), [.82, .82, 1.1, 1.1])
        # aduelas
        for i in range(N):
            a, b = A[i], A[i + 1]; c = V((0, 0, 3.2)); da, db = (a - c).normalized(), (b - c).normalized(); t = .75 * p.rnd(.9, 1.15)
            f = [a, a + da * t, b + db * t, b]; o = V((0, sy * (1.35 + .2 * p.rnd(.7, 1.3)), 0)); T = [v + o for v in f]; B = [v + V((0, sy * 1.3, 0)) for v in f]; cc = sum(T, V((0, 0, 0))) / 4 - V((0, sy * .5, 0))
            p.convex([T] + ([[B[k], T[k], T[(k + 1) % 4], B[(k + 1) % 4]] for k in range(4)] if sy < 0 else [[B[k], T[k], T[(k + 1) % 4], B[(k + 1) % 4]] for k in (1, 3)]), mul(STONE_L, p.rnd(.85, 1.08)), cc)
    for i in range(N): p.face([A[i] + V((0, 1.35, 0)), A[i + 1] + V((0, 1.35, 0)), A[i + 1] + V((0, -1.35, 0)), A[i] + V((0, -1.35, 0))][::-1], mul(STONE_D, p.rnd(.9, 1.1)))
    p.box(9.2, 3.1, .35, (0, 0, 9.0), STONE_L, bottom=True, ch=.08)
    for sy in (-1, 1):
        for x in (-3.2, -1.1, 1.1, 3.2): p.box(1.25, .5, 1.25 + p.rnd(-.1, .1), (x, sy * 1.2, 9.3), mul(STONE, p.rnd(.95, 1.1)), ch=.16 if sy < 0 else 0, jit=.03)
    # torres
    for sx in (-1, 1):
        cx = sx * 6.35
        with p.at((cx, 0, 0)):
            for k in range(4):
                with side(p, k, 3.7, 3.9):
                    p.bricks(3.7 if k % 2 == 0 else 3.9, 0, 1.0, 1, 1.3, STONE_D, y0=-.12, y1=-.08); w = 3.7 if k % 2 == 0 else 3.9
                    p.face([(-w / 2, -.08, 1), (w / 2, -.08, 1), (w / 2, 0, 1.06), (-w / 2, 0, 1.06)], STONE_L)
                    p.bricks(w, 1.0, 9.6, 8 if k == 0 else 5, 1.35 if k == 0 else 2.0, STONE, y1=.12, wt=w - .24, proud=.05 if k == 0 else 0)
            for x in (-1, 1):
                for z in range(3): p.box(.66, .66, .95, (x * 1.62, -1.72, .5 + z * 3.1 + (x > 0) * .5), STONE_L, jit=.03, taper=.97, yaw=p.rnd(-.06, .06), bottom=True)
            p.box(4.2, 4.3, .5, (0, 0, 9.5), STONE_L, bottom=True, ch=.1)
            for x in (-1.5, 1.5):
                for y in (-1.55, 1.55): p.box(1.1, 1.1, 1.05, (x, y, 9.95), STONE, ch=.16, jit=.04)
            p.tiles(lambda u, t: V((cos(2 * pi * u + pi / 4) * 2.35 * (1 - t) * (1 - .5 * t * (1 - t)), sin(2 * pi * u + pi / 4) * 2.35 * (1 - t) * (1 - .5 * t * (1 - t)), 10.4 + t * 3.1)), 4, 7, SLATE, wrap=True)
            p.lathe([(.1, -.35), (.16, 0), (0, .8)], 5, IRON_L, at=(0, 0, 13.5), cap=False)
            with p.at((0, -1.95, 0)):
                p.cloth(1.55, 4.3, (0, -.32, 8.1), nx=3, nz=5, wave=.1, tear=.4, two=False); p.beam((-1.0, -.3, 8.12), (1.0, -.3, 8.12), .1, col=IRON_L)
                for x in (-.75, .75): p.beam((x, .1, 8.12), (x, -.35, 8.12), .08, col=IRON)
            for k, z in ((0, 8.55), (2, 5), (1 if sx > 0 else 3, 5.6)):
                with side(p, k, 3.7, 3.9): p.window(.4, .85 if k == 0 else 1.3, (0, -.0 if k == 0 else .05, z), arch=.3, fr=.14, t=.16, col=STONE_L, bars=0, lk=1.8)
        p.beam((sx * 4.55, -1.8, 4.6), (sx * 4.55, -2.75, 5.0), .12, col=IRON); p.lantern((sx * 4.55, -2.65, 3.9), .55, hang=.15, lk=2.2)
        p.beam((sx * 4.55, 1.8, 4.6), (sx * 4.55, 2.6, 5.0), .12, col=IRON); p.lantern((sx * 4.55, 2.5, 3.9), .5, hang=.15, lk=2)
    # grade erguida
    for i in range(7):
        x = -3.6 + i * 1.2; z = arc(x / 9 + .5).z; p.box(.13, .13, z - 5.75 + .2, (x, 0, 5.75), IRON_L, top=False); p.lathe([(0, 5.3), (.13, 5.75)], 4, STEEL, at=(x, 0, 0), cap=False)
    p.box(8.2, .1, .14, (0, 0, 6.0), IRON_L, bottom=True)
    # brasão da Chama
    with p.at((0, -1.62, 8.15)):
        p.convex([[(-.62, -.1, .7), (.62, -.1, .7), (.55, -.16, -.2), (0, -.2, -.95), (-.55, -.16, -.2)], [(-.62, 0, .7), (.62, 0, .7), (.62, -.1, .7), (-.62, -.1, .7)], [(-.62, 0, .7), (-.62, -.1, .7), (-.55, -.16, -.2), (-.55, 0, -.2)], [(.62, 0, .7), (.62, -.1, .7), (.55, -.16, -.2), (.55, 0, -.2)], [(-.55, 0, -.2), (-.55, -.16, -.2), (0, -.2, -.95), (0, 0, -.95)], [(.55, 0, -.2), (.55, -.16, -.2), (0, -.2, -.95), (0, 0, -.95)]], IRON, (0, .1, 0))
        fl = [(0, -.62), (.3, -.25), (.2, .1), (.3, .42), (.07, .22), (0, .62), (-.12, .2), (-.27, .36), (-.2, .05), (-.3, -.25)]
        for i in range(10):
            a, b = fl[i], fl[(i + 1) % 10]; p.face([(0, -.27, -.2), (a[0], -.24, a[1]), (b[0], -.24, b[1])], [G_YEL, G_ORG, G_ORG], glow=True)
        p.light((0, -.7, 0), G_ORG, 1.2)


# ------------------------------------------------------------------ casas
def house_a():
    p = Prop('house_a', moss=.6, ash=.45, ao=1.5, gain=1.32, ao_k=.5, grad=(.78, 1.05)); W, D = 6.0, 5.0
    with p.warp(lean(.38, -.1, .05, .02, 8)):
        for k in range(4):
            with side(p, k, W, D):
                w = W if k % 2 == 0 else D; p.bricks(w + .1, 0, .55, 1, 1.3, STONE_D, y0=-.16, y1=-.1); p.bricks(w, .55, 2.55, 3, 1.0 if k < 1 else 1.5, STONE, proud=.12 if k < 1 else 0)
        for x in (-1, 1):
            for z in range(2): p.box(.55, .55, .75, (x * 2.85, -2.35, .5 + z * 1.05 + (x > 0) * .3), STONE_L, jit=.03, yaw=p.rnd(-.1, .1), bottom=True)
        U, E = 6.6, 5.7
        p.face([(-3.3, 2.85, 2.7), (3.3, 2.85, 2.7), (3.3, -2.85, 2.7), (-3.3, -2.85, 2.7)], WOOD_D, moss=0)
        for k in range(4):
            with side(p, k, U, E):
                w = U if k % 2 == 0 else E; plaster(p, w, 2.7, 4.75, 3)
                if k in (0, 2): timber(p, w, 2.7, 4.75, [-w / 2 + .1, -1.15, 1.15, w / 2 - .1], [((-w / 2 + .3, 2.9), (-1.3, 4.6)), ((w / 2 - .3, 2.9), (1.3, 4.6))] if k else [])
                else: timber(p, w, 2.7, 4.75, [-w / 2 + .1, 0, w / 2 - .1], [((-.2, 2.9), (-w / 2 + .3, 4.0))])
        # empenas
        for k in (0, 2):
            with side(p, k, U, E):
                gable(p, U, 4.75, 7.75); p.strip((-1.95, 6.0), (1.95, 6.0), .2, .1); p.strip((-3.0, 4.95), (3.0, 4.95), .24, .16, k=1.15)
                p.strip((-1.0, 5.0), (-.5, 7.2), .16, .09); p.strip((1.0, 5.0), (.5, 7.2), .16, .09)
                if k == 0: p.window(.8, 1.15, (0, -.02, 5.15), fr=.13, col=WOOD, bars=1, lk=1.2)
        gable_roof(p, 3.3, -3.35, 3.1, 4.75, 7.95, rows=5, cols=5)
        with side(p, 0, W, D):
            door(p, 1.15, 2.05, (-1.1, .25)); p.window(1.05, 1.05, (1.45, 0, 1.0), arch=.3, col=WOOD_L, bars=2)
        with side(p, 0, U, E):
            p.window(.95, 1.25, (0, 0, 3.1), arch=.35, col=WOOD, bars=1)
            p.window(.6, .95, (-2.25, 0, 3.35), arch=.3, col=WOOD, bars=1); p.window(.6, .95, (2.25, 0, 3.35), arch=.3, col=WOOD, bars=1)
            p.box(1.5, .35, .28, (0, -.3, 2.72), WOOD, bottom=True)
            for x in (-.45, -.1, .3): p.rock(.2, .14, .16, (x, -.32, 2.98), CRIM if x < 0 else MOSS, n=6, moss=0)
        with side(p, 1, U, E): p.window(.75, 1.05, (-1.35, 0, 3.3), arch=.3, col=WOOD, bars=1, side=False)
        with side(p, 3, U, E): p.window(.75, 1.05, (1.35, 0, 3.3), arch=.3, col=WOOD, bars=1, side=False)
        with side(p, 1, W, D): p.window(.8, .9, (.7, 0, 1.1), arch=.3, col=WOOD_L, bars=1, side=False)
        with side(p, 2, U, E): p.window(.8, 1.05, (0, 0, 3.3), arch=.3, col=WOOD, bars=1, side=False)
        chimney(p, (1.75, .9, 5.3), 2.5, .85)


def house_b():
    p = Prop('house_b', moss=.7, ash=.4, ao=1.5, gain=1.32, ao_k=.5, grad=(.78, 1.05)); W, D = 4.8, 6.4
    # corpo com cumeeira em X (girado) e anexo com empena para a frente
    with p.warp(lean(-.3, -.22, -.05, .03, 8)):
        with p.at((0, .35, 0), yaw=-pi / 2):
            for k in range(4):
                with side(p, k, W, D):
                    w = W if k % 2 == 0 else D; p.bricks(w, 0, 1.0, 1 if k == 1 else 2, 1.4, STONE_D, y0=-.1, proud=.05); plaster(p, w, 1.0, 3.7, 3 if k == 1 else 2, col=(.60, .58, .60))
                    ps = [-w / 2 + .1, w / 2 - .1] + ([-1.1, 1.1] if k == 1 else [0]); timber(p, w, 1.0, 3.7, ps, [((-w / 2 + .3, 1.3), (-w / 2 + 1.0, 3.5)), ((w / 2 - .3, 1.3), (w / 2 - 1.0, 3.5))])
            for k in (0, 2):
                with side(p, k, W, D):
                    gable(p, W, 3.7, 7.1, (.60, .58, .60)); p.strip((-1.4, 5.0), (1.4, 5.0), .18, .1); p.strip((0, 5.0), (0, 6.6), .18, .08); p.window(.62, .95, (.0, -.06, 3.95), fr=.12, col=WOOD, sill=False)
            gable_roof(p, 2.4, -3.75, 3.75, 3.7, 7.25, rows=5, cols=6, col=SLATE_T, flare=.45, sag=.3)
        # torreão frontal em balanço
        with p.at((1.25, -2.05, 0)):
            a, b = 2.3, 1.7
            for x in (-.95, .95): p.beam((x, .55, 1.7), (x, -.72, 2.75), .18, col=WOOD_D)
            p.face([(-a / 2, b / 2, 2.7), (a / 2, b / 2, 2.7), (a / 2, -b / 2, 2.7), (-a / 2, -b / 2, 2.7)], WOOD_D, moss=0)
            for k in (0, 1, 3):
                with side(p, k, a, b):
                    w = a if k == 0 else b; plaster(p, w, 2.7, 5.0, 2 if k == 0 else 1, col=(.68, .60, .52)); timber(p, w, 2.7, 5.0, [-w / 2 + .08, w / 2 - .08], bw=.17)
                    p.window(1.1 if k == 0 else .65, 1.35, sill=k == 0, at= (0, 0, 3.15), arch=.35, col=WOOD, bars=2 if k == 0 else 1)
            with side(p, 0, a, b): p.face([(-a / 2, 0, 5), (a / 2, 0, 5), (0, 0, 7.0)], PLASTER, [.8, .8, .7]); p.window(.4, .6, (0, -.02, 5.35), arch=.4, col=WOOD, bars=0, sill=False)
            gable_roof(p, a / 2, -1.25, 2.0, 5.0, 7.25, over=.35, rows=3, cols=3, col=SLATE_T, sag=.05, lift=.08)
        with p.at((0, -2.05, 0)):
            door(p, 1.15, 2.0, (-1.0, .22), col=(.30, .42, .42)); p.window(.9, .95, (1.25, -.02, 1.15), arch=.3, col=WOOD_L, bars=1, side=False)
            for x in (-1.85, -.15): p.beam((x, -.0, 2.1), (x, -1.0, 2.45), .1, col=WOOD_D)
            p.tiles(lambda u, t: V((lerp(-2.1, .1, u), lerp(-1.2, .05, t), lerp(2.5, 3.1, t))), 2, 3, SLATE_T, lift=.07)
        with p.at((-3.2, .35, 0), yaw=-pi / 2): p.window(.8, 1.1, (.9, 0, 1.6), col=WOOD, bars=1, side=False)
        with p.at((3.2, .35, 0), yaw=pi / 2): p.window(.8, 1.1, (-.9, 0, 1.6), col=WOOD, bars=1, side=False)
        with p.at((0, 2.75, 0), yaw=pi): p.window(.9, 1.1, (0, 0, 1.7), col=WOOD, bars=1, side=False, sill=False)
        chimney(p, (-2.1, 1.2, 4.2), 3.2, .85)
    for i, (x, y) in enumerate(((2.6, -2.62), (3.0, -2.45))): p.lathe([(.0, .02), (.2, .0 if i < 2 else .3)][:0] + [(.2, 0 if i < 2 else 0), (.23, .35), (.14, .5)], 6, (.55, .33, .26), at=(x, y, 0), jit=.02)


def house_tall():
    p = Prop('house_tall', moss=.45, ash=.5, ao=1.6, gain=1.32, ao_k=.5, grad=(.78, 1.04))
    with p.warp(lean(.75, -.15, .16, .0, 12)):
        W, D = 4.6, 4.6
        for k in range(4):
            with side(p, k, W, D): p.bricks(W, 0, .5, 1, 1.5, STONE_D, y0=-.16, y1=-.1); p.bricks(W, .5, 2.8, 3, 1.15 if k < 2 else 1.6, STONE, proud=.1 if k == 0 else 0)
        z = 2.8; lv = [(5.0, 5.0, 2.8, 5.3), (5.4, 5.3, 5.3, 7.7)]
        for n, (a, b, z0, z1) in enumerate(lv):
            p.face([(-a / 2, b / 2, z0), (a / 2, b / 2, z0), (a / 2, -b / 2, z0), (-a / 2, -b / 2, z0)], WOOD_D, moss=0)
            for k in range(4):
                with side(p, k, a, b):
                    w = a if k % 2 == 0 else b; plaster(p, w, z0, z1, 2, col=mixc(PLASTER, CRIM_D, .12) if n else PLASTER)
                    br = [((-w / 2 + .25, z0 + .3), (-w / 2 + 1.1, z1 - .15)), ((w / 2 - .25, z0 + .3), (w / 2 - 1.1, z1 - .15))] if k == 0 or (n and k < 3) else []
                    timber(p, w, z0, z1, [-w / 2 + .1, w / 2 - .1], br, bw=.19)
                    if k == 0:
                        for x in (-.8, .8): p.window(.75, 1.4, (x, 0, z0 + .55), arch=.35, col=WOOD, bars=1)
                    elif k != 2 or n: p.window(.75, 1.2, (0, 0, z0 + .65), arch=.35, col=WOOD, bars=1, side=False)
        a, b = 5.4, 5.3
        for k in (0, 2):
            with side(p, k, a, b):
                gable(p, a, 7.7, 11.5); p.strip((-1.6, 9.3), (1.6, 9.3), .18, .1); p.strip((0, 9.4), (0, 11.0), .16, .08)
                if k == 0: p.window(.75, 1.15, (0, -.02, 8.0), arch=.4, col=WOOD, bars=1)
        gable_roof(p, 2.7, -3.15, 2.95, 7.7, 11.7, rows=6, cols=5, col=SLATE_P, flare=.45, sag=.2, over=.4)
        with side(p, 0, W, D):
            door(p, 1.15, 2.1, (.9, .3), col=(.50, .20, .18)); p.window(.85, .95, (-1.1, 0, 1.15), arch=.3, col=WOOD_L, bars=1)
        chimney(p, (-1.5, .8, 8.6), 2.6, .75)
        # placa pendurada
        with side(p, 0, 5., 5.):
            p.beam((-2.0, 0, 5.0), (-2.0, -1.15, 5.05), .09, col=IRON); p.box(.08, .8, .62, (-2.0, -.68, 4.2), WOOD_L, bottom=True, jit=.02); p.box(.12, .3, .3, (-2.0, -.68, 4.36), GOLD, bottom=True)


def forge():
    p = Prop('forge', moss=.35, ash=.55, ao=1.6, grad=(.78, 1.05), spill=.95)
    # piso
    for x in range(3):
        for y in range(3): p.box(2.6, 1.9, .14, (-2.65 + x * 2.65 + p.rnd(-.05, .05), -1.95 + y * 1.95, 0), mul(STONE_D, p.rnd(.9, 1.15)), ch=.05, jit=.04)
    # parede de fundo + meia lateral
    with p.at((0, 2.75, 0)):
        p.bricks(7.6, 0, 3.2, 4, 1.25, STONE, proud=.1); p.bricks(7.6, 3.2, 5.0, 1, 1.9, (.52, .40, .32), var=.1)
    with p.at((0, 3.0, 0), yaw=pi): p.bricks(7.6, 0, 3.4, 4, 1.7, STONE); p.bricks(7.6, 3.4, 5.0, 1, .95, (.52, .40, .32), var=.12); p.window(.9, .9, (1.6, -.02, 3.75), arch=0, col=WOOD, bars=1, g0=G_AMB, g1=G_ORG, sill=False); p.window(.8, 1.1, (-1.8, -.02, 1.3), arch=.35, col=STONE_L, bars=1, side=False)
    p.box(7.8, .4, .2, (0, 2.88, 3.2), WOOD_D, bottom=True)
    with p.at((-3.55, 1.7, 0), yaw=pi / 2): p.bricks(2.4, 0, 2.6, 4, 1.1, STONE)
    with p.at((-3.85, 1.7, 0), yaw=-pi / 2): p.bricks(2.4, 0, 2.6, 4, 1.1, STONE)
    p.box(.32, 2.4, .1, (-3.7, 1.7, 2.6), STONE_L)
    with p.at((-3.7, .5, 0)): p.face([(-.15, 0, 0), (.15, 0, 0), (.15, 0, 2.6), (-.15, 0, 2.6)], STONE_L)
    for x in (-3.6, 3.6):
        p.beam((x, -2.5, .1), (x + p.rnd(-.08, .08), -2.5, 3.3), .26, col=WOOD); p.box(.5, .5, .35, (x, -2.5, .05), STONE_L, jit=.03, ch=.06)
        for s in (-1, 1):
            if abs(x + s * .8) < 4: p.beam((x, -2.5, 2.4), (x + s * .85, -2.5, 3.2), .15, col=WOOD_D)
    p.beam((-4.0, -2.5, 3.25), (4.0, -2.5, 3.28), .26, col=WOOD_D)
    # telheiro: água única longa + aba
    def rf(u, t): return V((lerp(-4.35, 4.35, u), lerp(-3.05, 3.4, t), 3.6 + 1.75 * (t - .3 * t * (1 - t)) - .22 * sin(pi * u) - .1 * sin(3 * pi * u)))
    p.tiles(rf, 6, 8, (.44, .37, .42), lift=.12, rag=.45)
    for u in (.02, .5, .98):
        for a, b in ((0, .5), (.5, 1)): p.beam(rf(u, a) - V((0, 0, .16)), rf(u, b) - V((0, 0, .16)), .16, .18, WOOD_D)
    for x in (-3.72, 3.72):
        for s in (1, -1): f = [(x, -2.4, 3.72), (x, 2.9, 3.72), (x, 2.9, 5.0)]; p.face(f if s > 0 else f[::-1], (.50, .38, .31), [.9, .9, 1.1][::s]); 
        p.beam((x, -2.5, 3.65), (x, 3.0, 3.65), .2, col=WOOD_D)
    # fornalha
    with p.at((-1.5, 1.75, .1)):
        p.box(2.5, 1.9, .8, (0, 0, 0), STONE_D, jit=.05, ch=.1)
        for x in (-1, 1): p.box(.5, 1.8, 1.15, (x * 1.0, .02, .8), STONE, jit=.05, ch=.05)
        p.box(2.5, 1.9, .42, (0, 0, 1.9), STONE_L, jit=.04, bottom=True, ch=.05)
        p.box(2.3, 1.75, 2.0, (0, .05, 2.3), STONE, taper=(.48, .55), jit=.05, top=False)
        for x, h in ((-.38, .32), (0, .42), (.36, .3)): p.box(.36, .12, h, (x, -.92, 1.95), STONE_L, bottom=True)
        # boca de fogo
        p.face([(-.76, .55, .78), (.76, .55, .78), (.76, .55, 1.92), (-.76, .55, 1.92)], [G_YEL, G_YEL, G_RED, G_RED], glow=True)
        p.face([(-.76, -.75, .84), (.76, -.75, .84), (.76, .55, .84), (-.76, .55, .84)], [G_ORG, G_ORG, G_YEL, G_YEL], glow=True)
        for i in range(8): p.rock(.2, .18, .16, (p.rnd(-.6, .6), p.rnd(-.7, .4), .84), (G_ORG, G_YEL, G_AMB)[i % 3] if i % 3 else (.25, .16, .16), n=6, glow=i % 3 > 0)
        p.light((0, -1.1, 1.35), G_ORG, 4.); p.light((0, .0, 1.5), G_ORG, 3.); p.light((1.4, -2.6, 1.8), G_AMB, 2.)
        for i, h in enumerate((1.1, 1.1, 1.0)): p.box(1.08 - i * .06, .98 - i * .06, h, (p.rnd(-.04, .04), .05, 4.1 + i * 1.0 - .1), mul(STONE_D, p.rnd(.95, 1.2)), jit=.03, yaw=p.rnd(-.05, .05), top=False)
        p.box(1.2, 1.1, .28, (0, .05, 7.05), STONE_L, bottom=True, ch=.07); p.face([(-.4, -.32, 7.36), (.4, -.32, 7.36), (.4, .42, 7.36), (-.4, .42, 7.36)], G_ORG, glow=True)
        # fole
        p.box(.85, 1.15, .14, (1.95, .1, .55), WOOD, bottom=True, rot=(0, .12, 0)); p.box(.7, .95, .4, (1.95, .1, .68), LEATHER, taper=(.95, .9), jit=.03); p.box(.85, 1.15, .1, (1.95, .1, 1.1), WOOD_L, bottom=True, rot=(0, -.15, 0)); p.beam((1.6, .1, .9), (1.1, .1, .95), .12, col=IRON)
    # bigorna
    with p.at((1.1, -.9, .12), yaw=.35):
        p.lathe([(.42, 0), (.36, .5), (.38, .56)], 7, WOOD, jit=.02); p.box(.5, .34, .14, (0, 0, .56), IRON, taper=.8); p.box(.26, .2, .16, (0, 0, .68), IRON, top=False)
        p.box(.72, .32, .2, (.02, 0, .82), IRON_L, bottom=True, ch=.04, taper=(1, .95)); p.lathe([(.13, 0), (0, .5)], 5, IRON_L, at=(-.32, 0, .93), rot=(0, -pi / 2, 0))
        p.beam((-.1, -.1, 1.05), (.55, .05, 1.06), .09, .05, G_ORG, glow=True); p.light((.25, -.1, 1.25), G_ORG, .5)
        p.beam((.05, .1, 1.07), (.6, .3, 1.12), .06, col=WOOD_L); p.box(.16, .3, .16, (.05, .1, 1.02), STEEL, yaw=.35, bottom=True, ch=.03)
    # tina, carvão, suporte de ferramentas, escudos
    p.lathe([(.4, 0), (.48, .4), (.42, .75), (.36, .72), (.36, .62)], 8, WOOD, at=(2.6, .6, .12), jit=.01, cols=[WOOD, WOOD_L, WOOD_L, (.25, .42, .52)]); p.lathe([(.47, .0), (.49, .09)], 8, IRON, at=(2.6, .6, .35), cap=False)
    p.rock(.75, .55, .5, (2.9, 2.1, 0), (.24, .23, .28), n=14, floor=.1, moss=0)
    for i in range(3): p.rock(.12, .12, .1, (2.6 + i * .25, 1.7 + .1 * i, .32), G_RED if i % 2 else G_ORG, n=6, glow=True)
    with p.at((1.9, 2.7, 0)):
        p.box(2.2, .1, .14, (0, -.05, 2.1), WOOD_L, bottom=True)
        for i, x in enumerate((-.8, -.4, .1, .6)):
            p.beam((x, -.12, 2.1), (x + p.rnd(-.03, .03), -.12, 1.2), .06, col=WOOD_L if i % 2 else IRON_L)
            p.box(.3 if i % 2 else .1, .1, .16 if i % 2 else .3, (x, -.12, 1.1), STEEL, bottom=True)
    p.lathe([(.42, 0), (.3, .06), (.12, .12), (0, .2)], 7, CRIM, at=(3.45, -2.72, 1.75), rot=(pi / 2, 0, 0), cols=[STEEL, CRIM, GOLD])
    p.beam((-1.8, -2.55, 3.3), (-1.8, -3.35, 3.3), .1, col=IRON); p.box(.1, .75, .55, (-1.8, -3.0, 2.55), WOOD_L, bottom=True); p.box(.14, .42, .16, (-1.8, -3.0, 2.82), STEEL, bottom=True); p.box(.14, .12, .3, (-1.8, -3.0, 2.66), WOOD_D, bottom=True)
    p.lantern((1.8, -2.5, 2.5), .34, hang=.15, lk=1.5)


def bottle(p, at, h, c, kind=0):
    x, y, z = at; r = h * (.3 if kind else .2)
    p.lathe([(r * .8, 0), (r, h * .35), (r * .3, h * .72)], 4, None, at=at, cols=[c, mixc(c, (1, 1, 1), .3)], glow=True, cap=False, phase=p.rnd(0, 1)); p.lathe([(r * .42, h * .7), (0, h * .95)], 4, WOOD_L, at=at)


def apothecary():
    p = Prop('apothecary', moss=.8, ash=.25, ao=1.4, grad=(.8, 1.05), spill=.8)
    with p.warp(lean(-.32, -.05, -.09, .04, 6)):
        W, D = 4.4, 3.0
        with p.at((0, .85, 0)):
            for k in range(4):
                with side(p, k, W, D):
                    w = W if k % 2 == 0 else D; p.bricks(w, 0, .8, 1, .9, STONE, y0=-.1, proud=.1); plaster(p, w, .8, 2.75, 2, col=(.54, .60, .58)); 
                    if k: timber(p, w, .8, 2.75, [-w / 2 + .1, w / 2 - .1], [((-w / 2 + .2, 1.1), (-.2, 2.6))] if k != 2 else [])
                    else:
                        for x in (-2.1, .15, 2.1): p.strip((x, .8), (x, 2.75), .2, .12)
            for k in (0, 2):
                with side(p, k, W, D): pass
            with p.at((0, 0, 0), yaw=pi / 2):
                for k in (0, 2):
                    with side(p, k, D, W): gable(p, D, 2.75, 5.2, (.54, .60, .58)); p.window(.55, .8, (0, -.03, 3.05), arch=.4, col=WOOD_L, g0=G_CYL, g1=G_CYAN) if k == 0 else None
                gable_roof(p, D / 2, -2.75, 2.75, 2.75, 5.4, over=.55, rows=5, cols=5, col=SLATE_P, flare=.6, sag=.35, lift=.11)
            with side(p, 0, W, D):
                door(p, 1.05, 1.95, (-1.05, .12), col=(.36, .30, .46), lamp=False); p.window(1.1, 1.05, (1.1, 0, 1.3), arch=.3, col=WOOD_L, bars=2, g0=G_CYL, g1=(.4, .5, 1.))
        chimney(p, (-1.2, 1.7, 3.6), 1.9, .6, glow=False)
        # cogumelos no telhado
        for x, y, z, s in ((1.3, -.05, 4.15, .34), (1.72, -.25, 3.85, .2), (-.6, -.1, 4.0, .24)):
            p.lathe([(.07, 0), (.05, s)], 4, BONE, at=(x, y, z - .1), cap=False); p.lathe([(s, 0), (s * .7, s * .5), (0, s * .75)], 6, None, at=(x, y, z + s * .6), glow=True, cols=[G_PUR, mixc(G_PUR, (1, 1, 1), .4)], bot=True)
        # toldo e balcão
        for x in (-.0, 2.5): p.beam((x, -2.2, 0), (x + .05, -2.2, 2.12), .13, col=WOOD)
        n = 7
        for i in range(n):
            a, b = lerp(-.25, 2.75, i / n), lerp(-.25, 2.75, (i + 1) / n); c = (.44, .30, .62) if i % 2 else (.66, .74, .70)
            p.face([(a, -2.45, 2.12), (b, -2.45, 2.12), (b, -.7, 2.75), (a, -.7, 2.75)], c, [1.05, 1.05, .9, .9], two=True, moss=.2); p.face([(a, -2.45, 2.12), ((a + b) / 2, -2.5, 1.82), (b, -2.45, 2.12)], mul(c, .92), two=True, moss=0)
        p.box(2.7, .75, .1, (1.25, -1.75, .95), WOOD_L, bottom=True, jit=.02)
        for x in (.1, 1.25, 2.4): p.box(.14, .6, .95, (x, -1.75, 0), WOOD_D, top=False)
        p.face([(0, -2.05, .12), (2.5, -2.05, .12), (2.5, -2.05, .88), (0, -2.05, .88)], WOOD, [.6, .6, .9, .9])
        cs = [G_CYAN, G_PUR, G_GRN, G_CYAN, G_PUR, G_CYAN]
        for i in range(5): bottle(p, (.25 + i * .5, -1.75 + p.rnd(-.18, .18), 1.05), p.rnd(.3, .5), cs[i], i % 2)
        p.light((.8, -2.2, 1.4), G_CYAN, .9); p.light((2.0, -2.2, 1.4), G_PUR, .9)
        # estante lateral de frascos
        with p.at((2.35, .85, 0), yaw=pi / 2):
            for z in (1.0, 1.65):
                p.box(2.0, .32, .07, (0, -.2, z), WOOD_L, bottom=True, back=False)
                for i in range(3): bottle(p, (-.65 + i * .62, -.22, z + .07), p.rnd(.28, .45), cs[(i + int(z * 3)) % 5], i % 2)
            p.light((0, -.7, 1.6), G_PUR, 1.2)
        # ervas penduradas
        for i, x in enumerate((.35, .85, 1.7, 2.2)): p.lathe([(0, 0), (.13, .22), (.03, .5)], 4, (.45, .62, .30) if i % 2 else (.62, .38, .52), at=(x, -2.1, 1.62), moss=0)
    # caldeirão
    with p.at((-1.55, -1.85, 0)):
        for i in range(3): a = i * 2.1 + .3; p.beam((cos(a) * .75, sin(a) * .75, 0), (cos(a) * .05, sin(a) * .05, 1.75), .08, col=WOOD_D)
        p.lathe([(.18, .28), (.47, .52), (.49, .8), (.47, 1.03), (.38, .95)], 7, IRON_L, cap=False)
        p.face([(cos(i * pi / 4) * .38, sin(i * pi / 4) * .38, .93) for i in range(8)], G_GRN, glow=True)
        for x, y, s in ((.1, -.1, .12), (-.15, .08, .09), (.12, .17, .07)): p.rock(s, s, s, (x, y, .92), mixc(G_GRN, (1, 1, .8), .5), n=6, glow=True)
        p.light((0, 0, 1.25), G_GRN, 1.8)
        for i in range(4): a = i * 1.6; p.beam((cos(a) * .5, sin(a) * .5, .05), (cos(a) * .08, sin(a) * .08, .14), .11, col=WOOD_D)
        p.rock(.24, .24, .16, (0, 0, .02), G_ORG, n=7, glow=True, floor=.02); p.light((0, 0, .2), G_ORG, .6)


def market_stall():
    p = Prop('market_stall', ash=.25, ao=1.1)
    for x in (-1.5, 1.5): p.beam((x, .75, 0), (x * 1.02, .75, 2.6), .13, col=WOOD); p.beam((x, -.75, 0), (x * 1.04, -.8, 2.08), .13, col=WOOD)
    n = 8
    f = lambda u, t: V((lerp(-1.85, 1.85, u), lerp(-1.3, .95, t), 2.12 + .75 * t - .14 * sin(pi * t) + .06 * sin(u * 9)))
    for i in range(n):
        a, b = i / n, (i + 1) / n; c = CRIM if i % 2 else (.82, .76, .66)
        for t0, t1 in ((0, .5), (.5, 1)): p.face([f(a, t0), f(b, t0), f(b, t1), f(a, t1)], mul(c, p.rnd(.92, 1.05)), [1.05, 1.05, .95, .95], two=True)
        A, B = f(a, 0), f(b, 0); p.face([A, (A + B) / 2 + V((0, -.03, -.36 + p.rnd(-.05, .08))), B], mul(c, .88), two=True, moss=0)
        A, B = f(a, 1), f(b, 1); p.face([A, B, (A + B) / 2 + V((0, .02, -.25))], mul(c, .8), two=True, moss=0)
    p.box(3.3, 1.2, .1, (0, -.35, .92), WOOD_L, bottom=True, jit=.02)
    for i in range(5): p.box(.6, .06, .74, (-1.3 + i * .65, -.9, .16), mul(WOOD, p.rnd(.8, 1.15)), jit=.015, back=False)
    for x in (-1.5, 1.5): p.box(.1, 1.1, .8, (x, -.35, .1), WOOD_D, top=False)
    for i, (x, c) in enumerate(((-1.05, (.78, .22, .18)), (0, (.86, .60, .22)), (1.05, (.50, .66, .34)))):
        with p.at((x, -.42, 1.02), rot=(.16, 0, 0)):
            p.box(.82, .7, .22, (0, 0, 0), WOOD, taper=1.08, top=False); p.face([(-.42, -.36, .17), (.42, -.36, .17), (.42, .36, .17), (-.42, .36, .17)], mul(c, .5))
            for k in range(6): p.rock(.15, .15, .14, (-.25 + (k % 3) * .25, -.17 + (k // 3) * .33, .14), mul(c, p.rnd(.85, 1.15)), n=6, moss=0)
    p.lantern((1.25, -1.0, 1.62), .26, hang=.12, lk=1.3); p.lantern((-1.25, -1.0, 1.66), .22, hang=.1, lk=1.)
    p.lathe([(.26, 0), (.32, .3), (.2, .55), (.26, .64)], 6, (.62, .52, .38), at=(-1.75, -1.2, 0), jit=.03)


def shrine_brazier():
    p = Prop('shrine_brazier', moss=.25, ash=.5, ao=1.1, grad=(.8, 1.0), spill=.6)
    for r, z, n, h in ((3.2, 0, 14, .24), (2.55, .24, 12, .24), (1.9, .48, 10, .26)):
        for i in range(n):
            a, b = 2 * pi * i / n + .015, 2 * pi * (i + 1) / n - .015; ri = r - .75; rr = r - p.rnd(0, .05); q = lambda an, rad, zz: V((rad * cos(an), rad * sin(an), zz)); c = mul(STONE_L if n != 12 else STONE, p.rnd(.86, 1.1)); zt = z + h + p.rnd(-.02, .015)
            A = [q(a, rr, z), q(b, rr, z)]; B = [q(a, rr - .02, zt - .06), q(b, rr - .02, zt - .06)]; C = [q(a, rr - .09, zt), q(b, rr - .09, zt)]; E = [q(a, ri, zt), q(b, ri, zt)]
            p.face([A[0], A[1], B[1], B[0]], c, [.75, .75, 1, 1]); p.face([B[0], B[1], C[1], C[0]], mul(c, 1.25)); p.face([C[0], C[1], E[1], E[0]], c)
    p.lathe([(1.2, .74), (0, .745)], 10, STONE)
    # runas de brasa no degrau do meio
    for i in range(12):
        a = 2 * pi * (i + .5) / 12
        with p.at((cos(a) * 2.2, sin(a) * 2.2, .492), yaw=a + pi / 2):
            for x0, y0, x1, y1 in (((-.12, -.12, .12, .1), (.12, -.12, -.02, .02)), ((0, -.14, 0, .14), (-.1, 0, .1, .1)), ((-.12, .1, .12, .1), (0, .1, 0, -.14)))[i % 3]:
                d = V((x1 - x0, y1 - y0, 0)).normalized(); o = V((-d.y, d.x, 0)) * .042; P, Q = V((x0, y0, 0)), V((x1, y1, 0)); p.face([P - o, Q - o, Q + o, P + o], G_YEL, glow=True)
        if i % 3 == 0: p.light((cos(a) * 2.2, sin(a) * 2.2, .75), G_ORG, .5)
    # pedestal e braseiro
    p.lathe([(.85, .74), (.8, .95), (.5, 1.05), (.42, 1.45), (.62, 1.6)], 8, STONE, cols=[STONE_L, STONE_L, STONE_D, STONE_L], cap=False, jit=.015)
    p.lathe([(.35, 1.55), (.85, 1.78), (1.12, 2.12), (1.2, 2.3), (1.24, 2.34), (1.1, 2.36), (.95, 2.12)], 10, IRON, cols=[IRON, IRON, IRON_L, STEEL, IRON_L, (.5, .22, .14)], cap=False)
    for i in range(6):
        a = 2 * pi * (i + .5) / 6; c, s = cos(a), sin(a); q = lambda r, z: (r * c, r * s, z)
        p.tube([q(.45, 1.35), q(.95, 1.6), q(1.32, 2.1), q(1.38, 2.55), q(1.22, 2.95)], [.09, .11, .1, .07, 0], 4, IRON_L)
        if i % 2: p.tube([q(1.0, .74), q(.85, 1.0), q(.98, 1.3), q(.78, 1.62)], [.1, .09, .07, .05], 4, IRON)
    # corpo de brasas
    p.lathe([(1.03, 2.18), (.7, 2.32), (0, 2.42)], 9, None, cols=[[G_RED, G_RED, G_ORG, G_ORG], [G_ORG, G_ORG, G_YEL]], glow=True, jit=.03)
    for i in range(11):
        a = i * 2.4; r = .82 * math.sqrt((i + .5) / 11); g = i % 3; p.rock(.2, .17, .15, (r * cos(a), r * sin(a), 2.38 - r * .16), (G_YEL, G_ORG, (.22, .15, .16))[g], n=7, glow=g < 2)
    p.light((0, 0, 2.95), G_ORG, 3.); 
    for i in range(6): a = i * pi / 3; p.light((cos(a) * 1.8, sin(a) * 1.8, 2.2), G_AMB, .9)
    # velas nos quatro cantos
    for i in range(4):
        a = pi / 4 + i * pi / 2
        for k in range(2):
            x, y = cos(a) * 2.85 + p.rnd(-.2, .2), sin(a) * 2.85 + p.rnd(-.2, .2); h = p.rnd(.12, .32); p.lathe([(.065, 0), (.055, h)], 4, BONE, at=(x, y, .24), moss=0); p.lathe([(0, 0), (.035, .05), (0, .16)], 3, None, at=(x, y, .25 + h), cols=[G_AMB, G_YEL], glow=True)
        p.light((cos(a) * 2.85, sin(a) * 2.85, .75), G_AMB, .6)


def statue_knight():
    p = Prop('statue_knight', moss=.6, ash=.5, ao=.9, grad=(.8, 1.12), moss_col=(.36, .48, .34)); S = (.56, .58, .62); SD = (.42, .44, .50)
    p.box(2.3, 2.1, .3, col=STONE_D, jit=.03, ch=.08); p.box(1.9, 1.7, .95, (0, 0, .28), STONE, taper=.93, jit=.02); p.box(2.05, 1.85, .22, (0, 0, 1.2), STONE_L, bottom=True, ch=.07, jit=.02)
    with p.at((0, -.86, .5)): p.box(1.1, .1, .5, (0, .03, 0), GOLD, back=False, bottom=True); [p.face([(-.42, -.03, .12 + i * .13), (.42 - .15 * (i == 0), -.03, .12 + i * .13), (.42 - .15 * (i == 0), -.03, .17 + i * .13), (-.42, -.03, .17 + i * .13)], IRON) for i in range(3)]
    with p.at((0, 0, 1.42), sc=1.11):
        # pernas
        for s in (-1, 1):
            x = s * .3; p.box(.3, .55, .2, (x * 1.1, -.12, 0), SD, taper=(.9, .6), yaw=s * .2); p.lathe([(.15, .1), (.19, .5), (.15, .72), (.2, .85), (.2, 1.25)], 6, S, at=(x * 1.05, 0, 0), cap=False); p.box(.26, .2, .24, (x * 1.05, -.14, .68), S, taper=.7, ch=.04, bottom=True)
        # saiote / tronco / peito
        p.lathe([(.62, .78), (.46, 1.28), (.4, 1.42)], 8, SD, sy=.72, cap=False); p.lathe([(.4, 1.38), (.44, 1.48), (.6, 1.95), (.52, 2.2), (.2, 2.34)], 8, S, sy=.68, cap=False); p.box(.95, .62, .12, (0, 0, 1.36), GOLD, bottom=True, ch=.03)
        p.face([(-.16, -.45, 1.36), (.16, -.45, 1.36), (.2, -.5, .72), (0, -.52, .55), (-.2, -.5, .72)][::-1], SD)
        # ombreiras
        for s in (-1, 1):
            with p.at((s * .66, -.02, 2.02), rot=(0, s * .35, 0)): p.lathe([(.36, -.12), (.34, .06), (.2, .26), (0, .32)], 7, S, jit=.01, bot=True); p.lathe([(.39, -.2), (.4, -.08)], 7, SD, cap=False)
            p.tube([(s * .72, -.05, 1.95), (s * .74, -.32, 1.55), (s * .1, -.62, 1.42)], [.17, .16, .14], 6, S); p.box(.24, .24, .24, (s * .06, -.64, 1.32), SD, bottom=True, ch=.05, yaw=.3 * s)
        # espada cravada
        p.lathe([(0, 1.74), (.1, 1.66), (.1, 1.58), (.05, 1.5)][::-1], 6, GOLD, at=(0, -.64, 0)); p.box(.09, .09, .5, (0, -.64, 1.1), SD); p.box(.92, .14, .13, (0, -.64, 1.02), S, bottom=True, ch=.03)
        p.convex([[(-.13, -.64, 1.04), (0, -.7, 1.04), (0, -.7, .1), (-.11, -.64, .16)], [(.13, -.64, 1.04), (0, -.7, 1.04), (0, -.7, .1), (.11, -.64, .16)], [(-.13, -.64, 1.04), (0, -.58, 1.04), (0, -.58, .1), (-.11, -.64, .16)], [(.13, -.64, 1.04), (0, -.58, 1.04), (0, -.58, .1), (.11, -.64, .16)]], IRON_L, (0, -.64, .6))
        # cabeça curvada, elmo com chifres e fenda acesa
        with p.at((0, -.08, 2.3), rot=(.28, 0, 0)):
            p.lathe([(.2, -.05), (.27, .1), (.27, .36), (.18, .54), (0, .62)], 8, S, phase=pi / 8, sy=1.08); p.box(.07, .5, .2, (0, 0, .5), SD, taper=(.6, .6))
            for s in (-1, 1): p.tube([(s * .24, 0, .36), (s * .48, .03, .46), (s * .58, 0, .72), (s * .48, -.06, .98)], [.1, .085, .055, 0], 5, SD)
            p.box(.07, .06, .34, (0, -.29, .0), SD, bottom=True)
            for s in (-1, 1): p.face([(s * .05, -.302, .24), (s * .2, -.255, .28), (s * .2, -.255, .34), (s * .05, -.302, .31)][::s], G_AMB, glow=True)
            p.light((0, -.5, .28), G_AMB, .35)
        # capa
        n = 4; R = []
        for t, z in ((0, 2.18), (.35, 1.6), (.7, .8), (1, .02)): R.append([V(((i / n - .5) * lerp(1.05, 1.75, t), .34 + .3 * t + .1 * ((i % 2) * 2 - 1) * t, z + p.rnd(-.0, .12) * t)) for i in range(n + 1)])
        for A, B in zip(R, R[1:]):
            for i in range(n): p.face([B[i], B[i + 1], A[i + 1], A[i]], SD if i % 2 else S, two=True, moss=.7)
    p.rock(.3, .25, .2, (1.2, -.9, 0), STONE_D, n=8, floor=0)


def lamp_post():
    p = Prop('lamp_post', ash=.2, ao=.7, grad=(.85, 1.1))
    p.box(.62, .62, .28, col=STONE, ch=.07, jit=.02); p.lathe([(.2, .28), (.13, .5), (.09, .62), (.075, 1.9), (.12, 1.96), (.12, 2.04), (.07, 2.1), (.055, 3.2)], 6, IRON_L, cap=False)
    p.tube([(0, 0, 3.15), (.08, 0, 3.55), (.42, 0, 3.72), (.78, 0, 3.55), (.8, 0, 3.4)], [.055, .06, .05, .045, .03], 5, IRON_L); p.tube([(0, 0, 2.75), (.3, 0, 2.95), (.42, 0, 3.3), (.3, 0, 3.45), (.22, 0, 3.32)], [.03, .035, .03, .025, 0], 4, IRON)
    p.lathe([(.08, 3.4), (0, 3.95)], 5, IRON_L, at=(-.02, 0, 0), cap=False)
    p.lantern((.8, 0, 2.62), .44, IRON, hang=.1, lk=1.6)


def banner_pole():
    p = Prop('banner_pole', ash=.3, ao=.9, grad=(.8, 1.08))
    p.box(.8, .8, .3, col=STONE, ch=.09, jit=.03); p.rock(.28, .22, .2, (.42, -.32, 0), STONE_D, n=8, floor=0); p.rock(.24, .22, .2, (-.38, .34, 0), STONE_D, n=8, floor=0)
    p.tube([(0, 0, .25), (.02, 0, 2.5), (-.03, 0, 4.5), (.02, 0, 5.6)], [.09, .075, .065, .05], 6, WOOD); p.lathe([(.05, -.1), (.12, .02), (.05, .1), (.12, .22), (0, .52)], 5, GOLD, at=(.02, 0, 5.6), cap=False)
    p.beam((-.85, -.08, 5.25), (.85, -.08, 5.32), .09, col=WOOD_D)
    for s in (-1, 1): p.lathe([(.08, 0), (0, .2)], 4, GOLD, at=(s * .85, -.08, 5.28), rot=(0, s * pi / 2, 0))
    p.cloth(1.5, 3.3, (0, -.14, 5.25), nx=4, nz=6, wave=.2, tear=.5)


def crate():
    p = Prop('crate', ash=.2, ao=.5, grad=(.85, 1.1)); p.box(.92, .92, .9, (0, 0, .03), WOOD_D, top=True)
    for k in range(4):
        with side(p, k, .92, .92, .03):
            for i in range(3): p.face([(-.42 + i * .28, -.012, .08), (-.15 + i * .28, -.012, .08), (-.15 + i * .28, -.012, .84), (-.42 + i * .28, -.012, .84)], mul(WOOD_L, p.rnd(.8, 1.1)), [.8, .8, 1.05, 1.05])
            for x in (-.42, .42): p.strip((x, 0), (x, .9), .13, .045, WOOD)
            for z in (.06, .84): p.strip((-.46, z), (.46, z), .12, .05, WOOD)
            p.strip((-.38, .12), (.38, .78), .1, .035, WOOD_L)
    for i in range(3): p.box(.28, .86, .04, (-.3 + i * .3, 0, .92), mul(WOOD_L, p.rnd(.85, 1.1)), jit=.008)


def barrel():
    p = Prop('barrel', ash=.2, ao=.5, grad=(.8, 1.1)); n = 9; pr = [(.32, 0), (.41, .28), (.42, .62), (.34, .98), (.29, .98), (.29, .93)]
    for i in range(n):
        a, b = 2 * pi * i / n, 2 * pi * (i + 1) / n; c = mul(WOOD if i % 2 else WOOD_L, p.rnd(.82, 1.02))
        for (r0, z0), (r1, z1) in zip(pr, pr[1:]): p.face([(r0 * cos(a), r0 * sin(a), z0), (r0 * cos(b), r0 * sin(b), z0), (r1 * cos(b), r1 * sin(b), z1), (r1 * cos(a), r1 * sin(a), z1)], c)
    p.face([(.29 * cos(2 * pi * i / n), .29 * sin(2 * pi * i / n), .93) for i in range(n)], WOOD_D)
    for r0, z0, r1, z1 in ((.375, .13, .405, .22), (.425, .72, .4, .81)): p.lathe([(r0, z0), (r1 + .012, z1)], n, IRON_L, cap=False)


def cart():
    p = Prop('cart', ash=.25, ao=.9, grad=(.8, 1.08))
    with p.at((0, 0, .72), rot=(-.07, 0, 0)):
        p.box(1.5, 2.4, .1, (0, 0, 0), WOOD_D, bottom=True)
        for i in range(5): p.box(.28, 2.45, .05, (-.6 + i * .3, 0, .09), mul(WOOD_L, p.rnd(.8, 1.05)), jit=.01)
        for s in (-1, 1):
            for z in (.14, .38): p.box(.07, 2.45, .2, (s * .77, 0, z), mul(WOOD, p.rnd(.85, 1.15)), jit=.015, bottom=True, off=(s * .05, 0))
            for y in (-1.1, 0, 1.1): p.box(.1, .1, .62, (s * .84, y, .02), WOOD_D, off=(s * .06, 0))
            p.tube([(s * .55, -1.1, .02), (s * .5, -2.0, -.02), (s * .45, -2.7, -.34)], [.07, .06, .05], 5, WOOD_L, cap=True)
        p.box(1.55, .07, .42, (0, 1.22, .14), WOOD, bottom=True)
        p.rock(.4, .32, .3, (-.3, .5, .1), (.66, .56, .42), n=10, moss=.3); p.rock(.36, .3, .28, (.32, .65, .1), (.60, .50, .38), n=10, moss=.3); p.lathe([(.22, 0), (.26, .3), (.22, .6)], 7, WOOD, at=(.35, -.35, .12)); p.box(.55, .5, .42, (-.35, -.45, .12), WOOD_L, yaw=.2, ch=.04)
    for s in (-1, 1):
        with p.at((s * 1.02, .15, .62), rot=(0, pi / 2, 0)):
            n = 8
            for i in range(n):
                a, b = 2 * pi * i / n, 2 * pi * (i + 1) / n; q = lambda an, r, z: (r * cos(an), r * sin(an), z); c = mul(WOOD, p.rnd(.85, 1.1))
                p.face([q(a, .62, -.06), q(b, .62, -.06), q(b, .62, .06), q(a, .62, .06)], IRON_L); p.face([q(b, .49, -.06), q(a, .49, -.06), q(a, .49, .06), q(b, .49, .06)], WOOD_D)
                p.face([q(a, .49, .06), q(a, .62, .06), q(b, .62, .06), q(b, .49, .06)], c); p.face([q(b, .49, -.06), q(b, .62, -.06), q(a, .62, -.06), q(a, .49, -.06)], c)
            for i in range(6): a = i * pi / 3 + .2; p.beam((0, 0, 0), (cos(a) * .52, sin(a) * .52, 0), .07, .06, WOOD_L, bottom=False, top=False)
            p.lathe([(.12, -.13), (.12, .1), (.05, .16)], 6, IRON_L, bot=True)
    p.beam((-1.0, .15, .62), (1.0, .15, .62), .1, col=WOOD_D)


def well():
    p = Prop('well', moss=.7, ash=.3, ao=1.)
    for j, (r, z) in enumerate(((1.15, 0), (1.08, .32), (1.08, .62))):
        n = 8
        for i in range(n):
            a = 2 * pi * (i + .5 * (j % 2)) / n; h = .32 if j < 2 else .2
            p.box(.84 if j < 2 else .88, .34 if j < 2 else .42, h, (cos(a) * (r - .15), sin(a) * (r - .15), z), mul(STONE if j < 2 else STONE_L, p.rnd(.85, 1.12)), yaw=a + pi / 2, jit=.025, ch=.05 if j == 2 else 0, top=j == 2)
    p.face([(cos(i * pi / 4) * .82, sin(i * pi / 4) * .82, .4) for i in range(8)], (.10, .30, .42)); p.face([(cos(i * pi / 3) * .4 + .1, sin(i * pi / 3) * .3, .41) for i in range(6)], (.24, .62, .78), glow=True); p.light((0, 0, .8), G_CYAN, .35)
    for s in (-1, 1): p.beam((s * 1.05, 0, .1), (s * .98, 0, 2.35), .17, col=WOOD)
    p.beam((-1.3, 0, 1.65), (1.2, 0, 1.68), .14, col=WOOD_L); p.tube([(1.2, 0, 1.68), (1.35, 0, 1.68), (1.35, -.25, 1.55), (1.5, -.25, 1.55)], [.035] * 4, 4, IRON_L); p.lathe([(.17, 0), (.17, .5)], 6, HAY, at=(-.2, 0, 1.67), rot=(0, pi / 2, 0), bot=True)
    p.beam((.05, -.17, 1.65), (.05, -.17, 1.18), .035, col=HAY); p.lathe([(.13, .0), (.17, .3)], 6, WOOD, at=(.05, -.17, .85), cap=False, bot=True); p.lathe([(.165, .1), (.17, .17)], 6, IRON_L, at=(.05, -.17, .85), cap=False)
    with p.at((0, 0, 0), yaw=pi / 2): gable_roof(p, .85, -1.45, 1.45, 2.25, 3.2, over=.25, rows=3, cols=4, col=SLATE, sag=.1, lift=.07)


def bench():
    p = Prop('bench', ash=.25, ao=.5, grad=(.8, 1.1))
    for x in (-.72, .72): p.box(.24, .5, .4, (x, 0, 0), STONE, taper=(.8, .85), jit=.02); p.beam((x, .2, .4), (x, .32, 1.0), .09, col=IRON_L)
    for y in (-.17, .06): p.box(1.95, .21, .08, (0, y, .4), mul(WOOD_L, p.rnd(.85, 1.1)), bottom=True, jit=.015)
    for z in (.62, .84): p.box(1.9, .06, .16, (0, .24 + (z - .62) * .4, z), mul(WOOD, p.rnd(.9, 1.15)), bottom=True, jit=.015)


def weapon_rack():
    p = Prop('weapon_rack', ash=.15, ao=.6, grad=(.82, 1.1))
    for s in (-1, 1): p.beam((s * 1.0, .45, 0), (s * .97, .05, 1.65), .12, col=WOOD); p.beam((s * 1.0, -.45, 0), (s * .97, .0, 1.6), .12, col=WOOD)
    for z, y in ((.55, -.3), (1.35, -.1)): p.box(2.2, .1, .13, (0, y, z), WOOD_L, bottom=True)
    def sword(x, l, c, g):
        with p.at((x, -.42, .12), rot=(-.2, 0, 0)): p.box(.13, .035, l, (0, 0, 0), c, taper=(.95, 1)); p.box(.42, .08, .07, (0, 0, l), g, bottom=True); p.box(.06, .06, .28, (0, 0, l + .05), LEATHER); p.box(.11, .1, .1, (0, 0, l + .32), g, bottom=True, taper=.7)
    sword(-.75, 1.0, STEEL, GOLD); sword(-.35, 1.1, IRON_L, IRON)
    with p.at((.02, -.45, 0), rot=(-.19, 0, .0)): p.box(.055, .055, 1.9, col=WOOD_L); p.lathe([(.03, 1.85), (.1, 2.0), (0, 2.42)], 4, STEEL, sy=.4)
    with p.at((.4, -.45, 0), rot=(-.19, 0, 0)): p.box(.06, .06, 1.75, col=WOOD); [p.convex([[(s * .03, -.03, 1.4), (s * .34, 0, 1.28), (s * .38, 0, 1.76), (s * .03, -.03, 1.66)], [(s * .03, .03, 1.4), (s * .34, 0, 1.28), (s * .38, 0, 1.76), (s * .03, .03, 1.66)]], STEEL, (s * .1, 0, 1.5)) for s in (-1, 1)]
    with p.at((.82, -.5, .55), rot=(pi / 2 - .3, 0, 0)): p.lathe([(.38, -.03), (.34, .03), (.14, .08), (0, .16)], 8, CRIM, cols=[STEEL, CRIM, GOLD], bot=True)


def hay_bale():
    p = Prop('hay_bale', ao=.5, grad=(.72, 1.12), jit=.1); p.box(1.25, .8, .72, col=HAY, jit=.05, ch=.09)
    for x in (-.32, .32): p.box(.06, .85, .76, (x, 0, -.0), LEATHER, ch=.09)
    for i in range(16):
        a = p.rnd(0, 6.28); s = p.r.choice((-1, 1)); b = V((p.rnd(-.6, .6), s * .4, p.rnd(.02, .7))) if i % 2 else V((s * .62, p.rnd(-.35, .35), p.rnd(.02, .7))); o = V((0, s, 0)) if i % 2 else V((s, 0, 0)); p.blade(b, b + o * p.rnd(.1, .22) + V((p.rnd(-.15, .15), p.rnd(-.15, .15), p.rnd(-.15, .12))), .05, HAY, mul(HAY, 1.25), up=.3, side=(0, 0, 1))


def fence_iron():
    p = Prop('fence_iron', ash=.25, moss=.4, ao=.5, grad=(.8, 1.12)); p.box(4, .34, .28, col=STONE, ch=.06); 
    for z in (.5, 1.35): p.box(4, .06, .07, (0, 0, z), IRON, bottom=True)
    for i in range(12):
        x = -1.83 + i * .333; h = 1.62 + .16 * (i % 2); l = p.rnd(-.03, .03)
        with p.at((x, 0, .26), rot=(l, l * 1.5, 0)): p.tube([(0, 0, 0), (0, 0, h - .26)], [.034] * 2, 3, IRON_L); p.lathe([(.03, 0), (.075, .1), (0, .3)], 4, IRON_L, at=(0, 0, h - .3), cap=False)
    for x in (-2, 2):
        with p.at((x * .97, 0, 0)): p.box(.16, .16, 1.95, col=IRON, taper=.85); p.lathe([(.05, 0), (.13, .12), (0, .32)], 5, GOLD, at=(0, 0, 1.93), cap=False)


def portal_arch():
    p = Prop('portal_arch', moss=.55, ash=.35, ao=1., grad=(.78, 1.1), spill=.9); S = (.45, .48, .58)
    for r, z, n in ((2.95, 0, 12), (2.45, .17, 10)):
        for i in range(n):
            a, b = 2 * pi * i / n + .02, 2 * pi * (i + 1) / n - .02; q = lambda an, rad, zz: V((rad * cos(an), rad * .72 * sin(an), zz)); c = mul(STONE, p.rnd(.85, 1.12)); zt = z + .17 + p.rnd(-.02, .015); rr = r + p.rnd(-.07, .05)
            p.face([q(a, rr, z), q(b, rr, z), q(b, rr - .05, zt), q(a, rr - .05, zt)], mul(c, 1.1), [.75, .75, 1.1, 1.1]); p.face([q(a, rr - .05, zt), q(b, rr - .05, zt), q(b, r - .7, zt), q(a, r - .7, zt)], c)
    p.lathe([(1.8, .335), (0, .34)], 10, STONE_D, sy=.72)
    # arco: blocos em cunha ao redor de vão oval
    N = 15; cz = 2.35; T = [lerp(-.62, pi + .62, i / N) for i in range(N + 1)]
    for i in range(N):
        a, b = T[i] + .02, T[i + 1] - .02; m = (a + b) / 2; key = i == N // 2; w0, w1 = 1.68, 2.35 + p.rnd(-.08, .12) + (.32 if key else 0); d = .42 + p.rnd(-.04, .06) + (.12 if key else 0); H = 1.0
        q = lambda an, r, y, k=1: V((r * cos(an) * (1 if r < 2 else 1), y, cz + r * sin(an) * 1.0))
        f = [q(a, w0, -d), q(a, w1, -d * .88), q(b, w1, -d * .88), q(b, w0, -d)]; g = [V((v.x, -v.y, v.z)) for v in f]; c = mul(S, p.rnd(.85, 1.15))
        p.convex([f, g] + [[f[k], f[(k + 1) % 4], g[(k + 1) % 4], g[k]] for k in range(4)], c, q(m, 2, 0), ks=[[.8, 1.15, 1.15, .8]] * 2 + [None] * 4)
        # runa em cada bloco
        for sy in (-1, 1):
            o = q(m, 2.0, sy * (d * .945 + .012)); e = V((cos(m), 0, sin(m))); u = V((-sin(m), 0, cos(m)))
            R = (((-.16, -.09, .16, .09), (.16, .09, .02, -.12)), ((-.18, 0, .18, 0), (.05, 0, .14, .13), (-.02, 0, -.13, -.12)), ((-.15, .1, .15, .1), (0, .1, 0, -.13)), ((-.15, -.11, .02, .11), (.02, .11, .17, -.1)))[i % 4]
            for x0, y0, x1, y1 in R:
                P, Q = o + e * x0 + u * y0, o + e * x1 + u * y1; dd = (Q - P).normalized(); n = V((0, sy, 0)); w = n.cross(dd) * .03; f = [P - w, Q - w, Q + w, P + w]
                if (f[1] - f[0]).cross(f[2] - f[1]).dot(n) < 0: f.reverse()
                p.face(f, G_CYL if key else mixc(G_CYAN, G_CYL, p.rnd(0, .4)), glow=True)
        if i % 2 == 0: p.light(q(m, 2.0, -.95), G_CYAN, .55); p.light(q(m, 2.0, .95), G_CYAN, .4)
    # cristal na chave
    p.lathe([(0, -.42), (.2, -.05), (.17, .1), (0, .5)], 5, None, at=(0, -.62, cz + 2.45), cols=[G_CYAN, G_CYL, G_CYAN], glow=True); p.light((0, -1, cz + 2.5), G_CYAN, 1.)
    # bases, garras de pedra laterais, entulho
    for s in (-1, 1):
        p.box(1.2, 1.25, .75, (s * 1.85, 0, .3), S, jit=.05, ch=.12, taper=.9)
        p.tube([(s * 2.35, .1, .3), (s * 3.0, .1, 1.3), (s * 3.05, .05, 2.5), (s * 2.6, 0, 3.5)], [.36, .3, .2, 0], 5, STONE_D, jit=.08)
        p.rock(.4, .35, .35, (s * 2.55, -.9, .1), STONE_D, n=9, floor=0); p.lathe([(.08, 0), (.07, .28)], 5, BONE, at=(s * 1.5, -1.2, .33)); p.lathe([(0, 0), (.05, .07), (0, .2)], 4, None, at=(s * 1.5, -1.2, .63), cols=[G_CYAN, G_CYL], glow=True)


def flagstone():
    p = Prop('flagstone', moss=.35, ash=.2, ao=.3, grad=(.95, 1.02), ground=False)
    # voronoi grosseiro: células poligonais com junta, contorno irregular
    pts = [(0.1, 0)] + [(.95 * cos(a + .2) * p.rnd(.85, 1.1), .95 * sin(a + .2) * p.rnd(.85, 1.1)) for a in [i * 2 * pi / 5 for i in range(5)]] + [(1.72 * cos(a) * p.rnd(.95, 1.06), 1.72 * sin(a) * p.rnd(.95, 1.06)) for a in [i * 2 * pi / 8 for i in range(8)]]
    pts = [V((*q, 0)) for q in pts]
    for i, c in enumerate(pts):
        poly = [V((2.15 * cos(2 * pi * k / 12 + .1), 2.15 * sin(2 * pi * k / 12 + .1), 0)) for k in range(12)]
        for j, o in enumerate(pts):
            if i == j: continue
            n = (o - c); m = (o + c) / 2; dd = n.length; n = n / dd; lim = (m - c).dot(n) - .028; out = []
            for a, b in zip(poly, poly[1:] + poly[:1]):
                da, db = (a - c).dot(n) - lim, (b - c).dot(n) - lim
                if da <= 0: out.append(a)
                if da * db < 0: out.append(a.lerp(b, da / (da - db)))
            poly = out
            if len(poly) < 3: break
        if len(poly) < 3: continue
        poly2 = [poly[0]]
        for q in poly[1:]:
            if (q - poly2[-1]).length > .32 and (q - poly2[0]).length > .32: poly2.append(q)
        if len(poly2) < 3: continue
        h = .05 + p.rnd(-.012, .004); col = mul(STONE_L if p.r.random() < .5 else STONE, p.rnd(.86, 1.1)); T = [q.lerp(c, .05) + V((0, 0, h)) for q in poly2]
        p.face(T, col)
        for k in range(len(poly2)): k2 = (k + 1) % len(poly2); p.face([poly2[k], poly2[k2], T[k2], T[k]], mul(col, .8), [.6, .6, 1.2, 1.2], moss=.5)


# ------------------------------------------------------------------ extras
def wall_banner():
    p = Prop('wall_banner', ash=.2, ao=.6, ground=False, grad=(.85, 1.05)); p.beam((-1.0, -.25, 4.3), (1.0, -.25, 4.3), .1, col=IRON_L)
    for x in (-.7, .7): p.beam((x, 0, 4.3), (x, -.28, 4.3), .08, col=IRON)
    p.cloth(1.6, 3.9, (0, -.28, 4.28), nx=4, nz=6, wave=.14, tear=.45, two=False)


def candle_cluster():
    p = Prop('candle_cluster', ao=.3, grad=(.8, 1.1), spill=.8); p.lathe([(.36, 0), (.3, .05)], 8, STONE_D, jit=.02)
    for i in range(7):
        a = i * 2.4; r = .1 * math.sqrt(i); h = p.rnd(.12, .5) * (1.2 - r); x, y = r * cos(a), r * sin(a); p.lathe([(.055, 0), (.045, h)], 4, BONE, at=(x, y, .03)); p.lathe([(0, 0), (.028, .04), (0, .15)], 3, None, at=(x, y, .04 + h), cols=[G_AMB, G_YEL], glow=True)
    p.light((0, -.15, .6), G_AMB, .5); p.light((0, .15, .5), G_AMB, .4)


def sack_pile():
    p = Prop('sack_pile', ash=.25, ao=.5, grad=(.78, 1.12))
    for i, (x, y, z, s) in enumerate(((-.4, .1, 0, .42), (.38, .12, 0, .44), (0, -.3, .0, .38))):
        c = mul((.66, .55, .40), p.rnd(.85, 1.1)); p.lathe([(s * .8, 0), (s * 1.05, s * .5), (s * .8, s * 1.05), (s * .22, s * 1.3), (s * .34, s * 1.55)], 6, c, at=(x, y, z), jit=.03, sy=.85, rot=(p.rnd(-.15, .15), p.rnd(-.15, .15), i)); p.lathe([(s * .27, s * 1.24), (s * .27, s * 1.34)], 6, CRIM_D, at=(x, y, z), cap=False)


ALL = [wall_segment, wall_tower, gate_arch, house_a, house_b, house_tall, forge, apothecary, market_stall, shrine_brazier, statue_knight, lamp_post, banner_pole, crate, barrel, cart, well, bench, weapon_rack, hay_bale, fence_iron, portal_arch, flagstone, wall_banner, candle_cluster, sack_pile]
if __name__ == '__main__':
    for f in ALL:
        if not SEL or f.__name__ in SEL: f()
    root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../..'))
    export(os.path.join(root, 'game/assets/models/kit_hub.glb') if not SEL else '/tmp/claude-0/s/738956326951/scratchpad/sel.glb')
