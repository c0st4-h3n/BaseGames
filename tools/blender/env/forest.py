"""kit_forest.glb — Bosque dos Sussurros. uso: python3 tools/blender/env/forest.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

SEL = sys.argv[1:]
FOL = (.19, .34, .35); FOL_L = (.38, .55, .46); FERN = (.26, .48, .32); GRASS = (.27, .44, .34); GRASS_L = (.50, .66, .44)
SKULL = (.86, .82, .70); WEB = (.86, .90, .96)


def path(p, a, d, L, segs, wob=.25, grav=(0, 0, 0), curl=0., ca=None):
    """caminho anguloso: grav soma à direção a cada passo; curl gira a ponta (garra)"""
    q = V(a); d = V(d).normalized(); out = [q.copy()]; ax = V(ca) if ca else V((-d.y, d.x, 0)); ax = ax.normalized() if ax.length > .01 else V((1, 0, 0))
    for i in range(segs):
        d = (d + V((p.rnd(-wob, wob), p.rnd(-wob, wob), p.rnd(-wob, wob))) + V(grav) * (1 / segs)).normalized()
        if curl: d = Matrix.Rotation(curl * (i + 1) / segs, 3, ax) @ d
        q = q + d * L / segs * p.rnd(.85, 1.15); out.append(q.copy())
    return out


def bark(base=BARK, tip=BARK_L): return lambda t: mixc(base, tip, t)


def roots(p, n, r, L, col=BARK, rad=.22, z=.55, seg=3, a0=0., sides=4):
    for i in range(n):
        a = a0 + 2 * pi * i / n + p.rnd(-.25, .25); l = L * p.rnd(.75, 1.25); c, s = cos(a), sin(a); t = V((-s, c, 0)) * p.rnd(-.35, .35) * l
        pts = [V((c * r * .3, s * r * .3, z)), V((c * (r + l * .3), s * (r + l * .3), z * .42)) + t * .3, V((c * (r + l), s * (r + l), -.06)) + t]
        if seg > 3: pts.insert(2, pts[1].lerp(pts[2], .5) + V((0, 0, .1)))
        p.tube(pts, [rad * 1.15, rad * .75] + ([rad * .5] if seg > 3 else []) + [0], sides, col, jit=.1)


def dead_tree(name, H, lean_, nb, seed_dir, r=.42, claw=2, first=.42, moss=.6, crown=1., fork=False, glow=None):
    p = Prop(name, moss=moss, ao=1.2, grad=(.70, 1.22), moss_col=MOSS_C, ao_k=.5, ash=.25)
    d = V((lean_[0], lean_[1], 1)); tr = [V((0, 0, -.05)), V((0, 0, .45))] + path(p, (lean_[0] * .4, lean_[1] * .4, H * .17), d, H * .66, 5, wob=.36, grav=(-lean_[0] * 2.2, -lean_[1] * 2.2, .4))
    R = [r * 1.75, r * 1.12, r * .92, r * .8, r * .66, r * .5, r * .34, r * .16]
    p.tube(tr, R, 6, jit=.10, colfn=bark())
    roots(p, 5, r * .9, r * 2.6, rad=r * .5, a0=seed_dir, sides=3)
    for i in range(nb):
        t = lerp(first, 1., i / max(1, nb - 1)); f = t * (len(tr) - 1.001); k = int(f); s = tr[k].lerp(tr[k + 1], f - k); rr = lerp(R[k], R[k + 1], f - k)
        a = seed_dir + i * 2.4 + p.rnd(-.3, .3); up = lerp(.02, .75, t); L = H * lerp(.50, .36, t) * p.rnd(.85, 1.2) * crown
        b = path(p, s, (cos(a), sin(a), up), L, 4, wob=.30, grav=(0, 0, lerp(1.9, 1.0, t))); br = max(.09, rr * .68); BR = [br, br * .8, br * .62, br * .44, 0]
        p.tube(b, BR, 4, jit=.08, colfn=bark(BARK, mixc(BARK_L, ASH, .25)))
        for j in range(claw):  # garras: galhos finos que sobem e se curvam para baixo
            m = [3, 3, 2][j % 3]; sg = 1 if j % 2 else -1; da = a + sg * p.rnd(.55, .95)
            c = path(p, b[m], (cos(da), sin(da), p.rnd(.3, .8)), L * p.rnd(.40, .56), 3, wob=.16, grav=(0, 0, .1), curl=.55, ca=(-sin(da), cos(da), 0))
            w = BR[m] * .8; p.tube(c, [w, w * .8, w * .5, 0], 3, jit=.05, colfn=bark(BARK_L, mixc(BARK_L, ASH, .35)))
    if glow:  # olho/oco com brilho
        a = -pi / 2 + .2; x, y = tr[1].lerp(tr[2], .8).xy
        z = tr[1].lerp(tr[2], .8).z; rr = r * .97
        with p.at((x + cos(a) * rr, y + sin(a) * rr, z), yaw=a + pi / 2):
            q = [(-.16, -.02, -.32), (.02, -.05, -.42), (.17, -.02, -.22), (.12, -.0, .22), (-.04, .0, .42), (-.18, .0, .12)]
            p.face([V(v) * 1.5 + V((0, -.02, 0)) for v in q], (.10, .10, .13), moss=0); p.face([V(v) + V((0, -.07, 0)) for v in q], [glow] * 3 + [mixc(glow, (1, 1, 1), .4)] * 3, glow=True); p.light((0, -.5, 0), glow, 1.1)
    return p, tr


def fungi(p, tr, idx, col=G_CYAN, n=3, s=.2, rr=.4):
    for i in range(n):
        t = idx + i * .33; k = int(t); q = tr[k].lerp(tr[k + 1], t - k); a = i * 1.3 - 1.8; r = rr * (1 - .08 * i)
        with p.at((q.x + cos(a) * r, q.y + sin(a) * r, q.z), yaw=a + pi / 2): p.lathe([(s, 0), (s * .55, s * .42), (0, s * .5)], 5, None, sy=.7, cols=[col, mixc(col, (1, 1, 1), .45)], glow=True, bot=True)
        p.light((q.x + cos(a) * (r + .35), q.y + sin(a) * (r + .35), q.z), col, .35)


def tree_dead_a():
    p, tr = dead_tree('tree_dead_a', 8.6, (.28, -.12), 6, .5, r=.44, claw=2, first=.40, crown=1.0)
def tree_dead_b():
    p, tr = dead_tree('tree_dead_b', 7.2, (-.55, .1), 6, 2.4, r=.5, claw=2, first=.36, crown=1.2, moss=.75, glow=G_CYAN)
def tree_dead_c():
    p, tr = dead_tree('tree_dead_c', 10.2, (.12, .22), 6, 4.0, r=.40, claw=2, first=.48, crown=.85, moss=.45); fungi(p, tr, 1.4, G_TEAL, 1, .32, .36)


def pine(name, H, layers, r0, tilt, col=FOL, seed_n=8, droop=.55, bare=.16, tr=.26):
    p = Prop(name, moss=0, ash=.38, ao=1.3, grad=(.62, 1.22), ao_k=.45, jit=.07)
    ax = lambda z: V((tilt[0] * (z / H) ** 2 * H + .10 * sin(z * .9), tilt[1] * (z / H) ** 2 * H + .10 * cos(z * 1.1) - .1, z))
    p.tube([ax(-.0), ax(.5), ax(H * .3), ax(H * .62), ax(H * .97)], [tr * 1.7, tr, tr * .8, tr * .5, .03], 5, colfn=bark((.36, .29, .28), BARK), jit=.08)
    for i in range(4):
        a = i * pi / 2 + .4; p.tube([ax(.42), V((cos(a) * tr * 2.1, sin(a) * tr * 2.1, .16)), V((cos(a) * tr * 3.6, sin(a) * tr * 3.6, -.05))], [tr * .5, tr * .35, 0], 3, (.36, .29, .28))
    for i in range(3):
        a = i * 2.2 + 1; z = H * bare * (.55 + .22 * i); c = ax(z); d = V((cos(a), sin(a), -.12)); p.tube([c, c + d * .7, c + d * 1.2 + V((0, 0, .15))], [.06, .04, 0], 3, BARK_L)
    for L in range(layers):
        f = L / (layers - 1); z0 = H * lerp(bare, .85, f ** .95); r = r0 * (1 - f) ** .8 * p.rnd(.78, 1.2) + .42; h = H * lerp(.20, .16, f)
        n = seed_n if f < .55 else seed_n - 2; c = ax(z0); top = ax(min(H, z0 + h)); ph = p.rnd(0, 6); tx, ty = p.rnd(-.2, .2), p.rnd(-.2, .2)
        if L == layers - 1: top = ax(H)
        rim, notch = [], []
        for i in range(n):
            a = ph + 2 * pi * i / n + p.rnd(-.1, .1); q = r * p.rnd(.62, 1.25); rim.append(V((c.x + cos(a) * q, c.y + sin(a) * q, c.z - droop * q * .42 + tx * cos(a) * r + ty * sin(a) * r)))
            b = a + pi / n; q = r * p.rnd(.30, .44); notch.append(V((c.x + cos(b) * q, c.y + sin(b) * q, c.z + h * .22)))
        cc = mixc(mul(col, .9), mixc(col, FOL_L, .35), f); tip = mixc(cc, FOL_L, .65); inn = mul(cc, .55)
        for i in range(n):
            m, m0 = notch[i], notch[i - 1]
            p.face([top, m0, rim[i]], [inn, cc, tip]); p.face([top, rim[i], m], [inn, tip, cc])
            p.face([c + V((0, 0, h * .22)), m, rim[i], m0], [mul(inn, .7), inn, mul(cc, .8), inn], moss=0)


def tree_pine_a(): pine('tree_pine_a', 11.8, 7, 2.75, (.06, .02), seed_n=8, droop=.8)
def tree_pine_b(): pine('tree_pine_b', 9.4, 5, 2.2, (-.13, .06), col=(.18, .31, .37), seed_n=7, droop=1.05, bare=.27, tr=.24)


def tree_twisted():
    p = Prop('tree_twisted', moss=.9, ao=1.6, grad=(.72, 1.2), moss_col=MOSS_C, ao_k=.5, ash=.1)
    tr = [V(v) for v in ((0, 0, -.05), (.05, 0, .7), (.45, -.15, 2.2), (.1, .25, 3.9), (-.75, .2, 5.4), (-.6, -.25, 7.0), (.35, -.3, 8.3), (1.0, .1, 9.8))]; R = [1.5, .98, .78, .72, .64, .54, .42, .24]
    p.tube(tr, R, 6, jit=.13, colfn=bark((.33, .29, .31), BARK_L)); roots(p, 6, .85, 1.9, rad=.42, z=.95, seg=3, a0=.3)
    ends = []
    for k, a, up, L, r in ((3, 2.9, .5, 3.6, .34), (4, .2, .35, 4.4, .38), (5, 4.3, .5, 3.6, .30), (6, 1.5, .55, 3.5, .28), (7, -.4, .9, 2.8, .2), (7, 2.6, 1.1, 2.9, .2)):
        b = path(p, tr[k], (cos(a), sin(a), up), L, 4, wob=.32, grav=(0, 0, .55)); p.tube(b, [r, r * .75, r * .55, r * .36, .03], 4, jit=.09, colfn=bark(BARK, BARK_L)); ends.append((b, a, L))
        if k % 2: continue
        da = a + 1.0; c = path(p, b[2], (cos(da), sin(da), .1), L * .5, 3, wob=.2, curl=.35, ca=(-sin(da), cos(da), 0)); p.tube(c, [r * .4, r * .28, r * .18, 0], 3, BARK_L)
    for i, (b, a, L) in enumerate(ends):  # copa rala em chumaços achatados + musgo pendente
        for q, s in ((b[4], 1.35), (b[3], 1.0)):
            if s < 1.1 and i % 3 != 1: continue
            s *= p.rnd(.9, 1.2); c = mixc(FOL, FERN, p.rnd(0, .8)); n = 7 if s > 1.1 else 6; ph = p.rnd(0, 6); top = q + V((p.rnd(-.3, .3), p.rnd(-.3, .3), s * .62)); lo = q + V((0, 0, .1)); rim, notch = [], []
            for k in range(n):
                g = ph + 2 * pi * k / n + p.rnd(-.15, .15); e = s * p.rnd(1.15, 1.75); rim.append(q + V((cos(g) * e, sin(g) * e, -s * p.rnd(.25, .75)))); g += pi / n; e = s * p.rnd(.7, .95); notch.append(q + V((cos(g) * e, sin(g) * e, s * p.rnd(.05, .25))))
            for k in range(n):
                p.face([top, notch[k - 1], rim[k], notch[k]], [mixc(c, FOL_L, .55), c, FOL_L, c], moss=.6); p.face([lo, notch[k], rim[k], notch[k - 1]], [mul(c, .45), mul(c, .6), mul(c, .85), mul(c, .6)], moss=0)
            for j in range(2):
                g = a + j * 3.1 + p.rnd(-.4, .4); o = q + V((cos(g) * s * .85, sin(g) * s * .85, -.05)); l = p.rnd(.9, 2.0); w = .16
                t = V((-sin(g), cos(g), 0)) * w; p.face([o - t, o + V((0, 0, -l)) + t * .3, o + t], [MOSS_C, mul(FOL_L, 1.1), MOSS_C], two=True, up=.35, moss=0)
    fungi(p, tr, 1.35, G_CYAN, 3, .32, .84)


def tree_stump():
    p = Prop('tree_stump', moss=.9, ao=.7, moss_col=MOSS_C, grad=(.75, 1.12)); n = 8; r0 = [.52 * p.rnd(.9, 1.1) for _ in range(n)]; h = [.62 + .3 * max(0, sin(i * .8 + 1)) + p.rnd(-.06, .1) for i in range(n)]
    P = lambda i, k, z: V((cos(2 * pi * i / n) * r0[i % n] * k, sin(2 * pi * i / n) * r0[i % n] * k, z))
    for i in range(n):
        j = (i + 1) % n; p.face([P(i, 1.35, 0), P(j, 1.35, 0), P(j, 1, .3), P(i, 1, .3)], BARK); p.face([P(i, 1, .3), P(j, 1, .3), P(j, .95, h[j]), P(i, .95, h[i])], BARK_L); p.face([P(i, .95, h[i]), P(j, .95, h[j]), P(j, .72, .60), P(i, .72, .60)], DEADW, moss=.3); p.face([P(i, .72, .6), P(j, .72, .6), (0, 0, .56)], (.66, .54, .42) if i % 2 else (.58, .47, .37), moss=.15)
    roots(p, 5, .5, .7, rad=.2, z=.3, a0=.4)
    for x, y, z, s in ((.5, -.28, .42, .13), (.56, -.12, .28, .1), (.36, -.44, .24, .09)): p.lathe([(s, 0), (s * .6, s * .45), (0, s * .6)], 5, None, at=(x, y, z), cols=[G_CYAN, G_CYL], glow=True, bot=True); 
    p.light((.7, -.5, .4), G_CYAN, .5)


def log_fallen():
    p = Prop('log_fallen', moss=1., ao=.8, moss_col=MOSS_C, grad=(.72, 1.15))
    pts = [(-2.5, .1, .42), (-1.3, -.05, .42), (0, .05, .40), (1.3, -.05, .36), (2.45, .1, .40)]; p.tube(pts, [.46, .42, .40, .36, .33], 8, jit=.08, colfn=bark(BARK, BARK_L))
    for x, r, s in ((-2.5, .46, -1), (2.45, .33, 1)):
        C = [V((x + s * p.rnd(-.02, .14), .1 + cos(2 * pi * i / 8) * r, .41 + sin(2 * pi * i / 8) * r)) for i in range(8)]; I = [V((x - s * .3, .1 + (v.y - .1) * .6, .41 + (v.z - .41) * .6)) for v in C]
        O = [V((x - s * .1, v.y, v.z)) for v in C]
        for i in range(8):
            j = (i + 1) % 8; f = [C[i], C[j], I[j], I[i]]; p.face(f if s > 0 else f[::-1], DEADW, [1.1, 1.1, .5, .5], moss=.2); g = [O[i], O[j], C[j], C[i]]; p.face(g[::-1] if s < 0 else g, BARK_L)
        p.face([v for v in (I if s > 0 else I[::-1])], (.16, .13, .14), moss=0)
    for x, a, l in ((-1.4, .6, 1.1), (.5, 1.9, .9), (1.6, 1.0, .8)): b = path(p, (x, 0, .6), (.3, cos(a), sin(a) + .3), l, 3, wob=.25); p.tube(b, [.13, .09, .05, 0], 4, BARK_L)
    for x, y, z, s in ((-.6, -.40, .5, .16), (-.35, -.42, .34, .12), (-.85, -.41, .34, .11), (.95, -.36, .5, .13)): p.lathe([(s, 0), (s * .6, s * .4), (0, s * .5)], 5, None, at=(x, y, z), cols=[G_TEAL, G_CYL], glow=True, bot=True)
    p.light((-.6, -.85, .5), G_TEAL, .6)


def rock_a():
    p = Prop('rock_a', moss=1., ao=.6, grad=(.72, 1.1)); p.rock(.62, .5, .52, col=STONE, n=16, floor=0); p.rock(.3, .26, .26, (.55, -.3, 0), STONE_D, n=10, floor=0)
def rock_b():
    p = Prop('rock_b', moss=1., ao=1., grad=(.70, 1.12)); p.rock(1.1, .85, 1.0, col=STONE, n=20, floor=0, yaw=.4, rot=None); p.rock(.65, .6, .6, (-.95, -.35, 0), STONE_D, n=14, floor=0); p.rock(.32, .3, .28, (.95, -.6, 0), STONE, n=10, floor=0)
def rock_c():
    p = Prop('rock_c', moss=1., ao=1.4, grad=(.66, 1.12)); p.rock(1.7, 1.35, 1.75, col=STONE, n=24, floor=0, jit=.2, rot=(0, .18, .3)); p.rock(1.05, .9, 1.0, (1.4, -.5, 0), STONE_D, n=16, floor=0); p.rock(.8, .7, .55, (-1.45, -.7, 0), STONE, n=14, floor=0); p.rock(.35, .3, .3, (.4, -1.6, 0), STONE_D, n=9, floor=0)


def rock_spire():
    p = Prop('rock_spire', moss=.75, ao=1.4, grad=(.66, 1.2))
    for x, y, r, h, tx, ty in ((0, 0, .95, 5.0, .5, .1), (-.75, -.3, .7, 3.2, -.35, -.1), (.8, -.35, .6, 2.3, .4, -.25), (.2, .8, .7, 2.7, .0, .4), (-.4, -.95, .42, 1.3, -.1, -.2)):
        n = 6; ph = p.rnd(0, 6); pts = []
        for z, k in ((-.1, 1.15), (.35, .82), (.72, .46), (1., .1)):
            for i in range(n if k > .2 else 3): a = ph + 2 * pi * i / (n if k > .2 else 3) + z; q = r * k * p.rnd(.82, 1.15); pts.append((x + cos(a) * q + tx * max(z, 0) ** 1.4, y + sin(a) * q + ty * max(0, z) ** 1.4, z * h + p.rnd(-.06, .06) * h * (0 < z < 1)))
        p.hull(pts, STONE if h > 3 else STONE_D, floor=0)
    # fissuras rúnicas
    for z, w in ((1.5, .3), (1.95, .22), (2.35, .3)): pass


def leafy(name, n, r, h, col, col2, w, layers=2, berries=None, core=True):
    p = Prop(name, ao=.4, grad=(.7, 1.15), moss=0, jit=.09)
    if core: p.rock(r * .55, r * .55, h * .42, (0, 0, 0), mul(col, .62), n=9, jit=.2, floor=0)
    for l in range(layers):
        for i in range(n):
            a = 2 * pi * (i + .5 * l) / n + p.rnd(-.25, .25); u = lerp(.25, .85, l / max(1, layers - 1)); q = r * p.rnd(.85, 1.15) * lerp(1, .6, u); b = V((cos(a) * r * .15, sin(a) * r * .15, h * u * .35)); t = V((cos(a) * q, sin(a) * q, h * u * p.rnd(.9, 1.2)))
            p.blade(b, t, w * p.rnd(.8, 1.2), mul(col, .8), mixc(col, col2, p.rnd(.5, 1)), up=.55, mid=True, bend=h * .16)
    return p


def bush_a():
    p = leafy('bush_a', 7, .85, 1.05, (.24, .42, .33), (.46, .62, .40), .34, 3)
def bush_b():  # sarça espinhosa com bagas acesas
    p = Prop('bush_b', ao=.5, grad=(.7, 1.15), moss=.25, moss_col=MOSS_C)
    for i in range(7):
        a = i * 2 * pi / 7 + p.rnd(-.3, .3); L = p.rnd(1.1, 1.7); d = (cos(a), sin(a), 2.4); b = path(p, (cos(a) * .1, sin(a) * .1, 0), d, L, 4, wob=.2, curl=.38, ca=(-sin(a), cos(a), 0)); p.tube(b, [.06, .05, .04, .028, 0], 3, colfn=bark((.40, .30, .34), (.52, .38, .42)))
        for k in (1, 2, 3):
            q = V((p.rnd(-1, 1), p.rnd(-1, 1), .4)).normalized(); p.blade(b[k], b[k] + q * .3, .2, (.26, .36, .34), (.50, .52, .40), up=.5)
        if i % 2 == 0: p.lathe([(0, -.075), (.07, 0), (0, .075)], 4, None, at=b[2] + V((0, 0, -.1)), cols=[G_RED, (1, .4, .3)], glow=True)
    for i in range(3): p.light((cos(i * 2.1) * .6, sin(i * 2.1) * .6, .5), G_RED, .2)


def fern():
    p = Prop('fern', ao=.3, grad=(.75, 1.15), jit=.08)
    for i in range(7):
        a = 2 * pi * i / 7 + p.rnd(-.2, .2); L = p.rnd(.65, .95); w = .26; c, s = cos(a), sin(a); f = lambda t: V((c * L * t, s * L * t, .55 * sin(t * 2.3) * L + .02)); sd = V((-s, c, 0)); C = [mul(FERN, .7), FERN, mixc(FERN, GRASS_L, .5), GRASS_L]
        q = [f(0), f(.4), f(.75), f(1.05)]; W = [.03, w * .55, w * .36, 0]
        for k in range(3):
            A, B = q[k], q[k + 1]; dz = V((0, 0, -.05))
            for sg in (1, -1):
                e0, e1 = A + sd * W[k] * sg + dz * (k > 0), B + sd * W[k + 1] * sg + dz; g = [A, e0, e1, B] if W[k + 1] else [A, e0, B]; cc = [C[k], mul(C[k], 1.05), mul(C[k + 1], 1.1), C[k + 1]] if W[k + 1] else [C[k], mul(C[k], 1.05), C[3]]
                p.face(g if sg < 0 else g[::-1], cc if sg < 0 else cc[::-1], up=.6, moss=0, two=True)


def grass_tuft():
    p = Prop('grass_tuft', ao=.2, grad=(.62, 1.15), jit=.06)
    for i in range(6):
        a = i * 2.4 + .3; r = .05 + .035 * i; h = p.rnd(.34, .54) if i else .56; b = V((cos(a) * r, sin(a) * r, 0)); t = V((cos(a) * (r + p.rnd(.1, .26)), sin(a) * (r + p.rnd(.1, .26)), h)); yaw = p.rnd(0, pi); p.blade(b, t, .13, GRASS, mixc(GRASS_L, (.72, .74, .52), p.rnd(0, .6)), up=.85, side=(cos(yaw), sin(yaw), 0))


def reed():
    p = Prop('reed', ao=.2, grad=(.65, 1.15))
    for i in range(6): a = i * 2.4; r = .06 + .03 * i; b = V((cos(a) * r, sin(a) * r, 0)); p.blade(b, b + V((cos(a) * p.rnd(.1, .4), sin(a) * p.rnd(.1, .4), p.rnd(.9, 1.45))), .085, (.32, .46, .32), (.66, .68, .42), up=.7, side=(cos(a + 1), sin(a + 1), 0))
    for x, y, h in ((.05, -.03, 1.35),): p.tube([(x, y, 0), (x + .01, y, h + .05), (x + .02, y, h + .40)], [0, .055, 0], 3, colfn=lambda t: (.40, .48, .32) if t < .5 else (.58, .37, .24))  # taboa


def mush(p, x, y, h, r, col, tilt=(0, 0), n=8, stem=(.70, .74, .72), spots=True):
    top = V((x + tilt[0] * h, y + tilt[1] * h, h)); p.tube([(x, y, 0), (x + tilt[0] * h * .2, y + tilt[1] * h * .2, h * .5), top + V((0, 0, r * .1))], [r * .26, r * .16, r * .18], 4, colfn=lambda t: mixc(stem, mixc(stem, col, .5), t))
    with p.at(top, rot=(-tilt[1] * .8, tilt[0] * .8, 0)):
        lo = mixc(col, (0, .1, .3), .25); p.lathe([(r, 0), (r * .86, r * .34), (r * .45, r * .62), (0, r * .72)], n, None, cols=[lo, col, mixc(col, (1, 1, 1), .4)], glow=True, jit=r * .03)
        p.lathe([(0, r * .16), (r, 0)], n, None, cols=[[mixc(col, (1, 1, 1), .75), mixc(col, (1, 1, 1), .2), mixc(col, (1, 1, 1), .2)]], glow=True, cap=False)
    p.light(top + V((0, 0, -r * .5)), col, r * 1.6)


def mushroom_glow_a():
    p = Prop('mushroom_glow_a', moss=.5, moss_col=MOSS_C, ao=.4, spill=.8); mush(p, 0, .05, .95, .46, G_CYAN, (.08, -.05), 7); mush(p, .42, -.22, .5, .25, G_CYAN, (.2, -.15), 5); mush(p, -.36, -.2, .36, .2, (.2, .75, 1.), (-.2, -.1), 5); p.rock(.45, .4, .12, (0, 0, 0), STONE_D, n=9, floor=0)
def mushroom_glow_b():
    p = Prop('mushroom_glow_b', moss=.5, moss_col=MOSS_C, ao=.4, spill=.8)
    for x, y, h, r, t in ((0, 0, .5, .2, (.05, 0)), (.24, .1, .36, .15, (.2, .1)), (-.2, .12, .4, .16, (-.2, .1)), (.0, -.22, .24, .13, (-.05, -.25))): mush(p, x, y, h, r, G_TEAL if r < .16 else G_CYAN, t, 5)


def root_arch():
    p = Prop('root_arch', moss=1., ao=1.2, moss_col=MOSS_C, grad=(.72, 1.15))
    def arc(w, h, y0, y1, r, n, a0=0., a1=pi, k=8, col=None):
        pts = [V((-cos(lerp(a0, a1, i / k)) * w + p.rnd(-.12, .12), lerp(y0, y1, i / k) + .25 * sin(i * 1.7 + w) + p.rnd(-.08, .08), sin(lerp(a0, a1, i / k)) * h + p.rnd(-.1, .1) * (0 < i < k))) for i in range(k + 1)]
        p.tube(pts, [r * lerp(1.45, .8, sin(pi * i / k)) for i in range(k + 1)], n, jit=.12, colfn=lambda t: mixc(BARK, BARK_L, sin(pi * t))); return pts
    A = arc(3.35, 3.9, -.2, .3, .40, 6); B = arc(3.5, 3.4, .5, -.45, .26, 5); C = arc(3.1, 4.3, .1, .1, .17, 4)
    for q, a in ((A[2], 2.6), (A[4], 1.6), (B[6], .5), (A[6], .9), (C[3], 1.9)): b = path(p, q, (cos(a), p.rnd(-.5, .5), sin(a)), 1.4, 3, wob=.25, curl=.3); p.tube(b, [.14, .1, .06, 0], 3, BARK_L)
    for i in range(6): q = A[2 + i % 5] + V((p.rnd(-.3, .3), -.3 + .3 * (i % 3), -.25)); l = p.rnd(.6, 1.3); p.face([q + V((-.13, 0, 0)), q + V((0, 0, -l)), q + V((.13, 0, 0))], [MOSS_C, FOL_L, MOSS_C], two=True, up=.3, moss=0)
    for s in (-1, 1):
        for j in range(3): a = (0 if s > 0 else pi) + (j - 1) * .8; p.tube([(s * 3.35, 0, .4), (s * 3.35 + cos(a) * .7, sin(a) * .7, .18), (s * 3.35 + cos(a) * 1.4, sin(a) * 1.4, -.05)], [.3, .18, 0], 4, BARK)
    for x, y, z in ((-3.0, -.55, .9), (-2.75, -.5, 1.35), (3.05, -.5, 1.1)): s = .2; p.lathe([(s, 0), (s * .6, s * .42), (0, s * .5)], 6, None, at=(x, y, z), cols=[G_CYAN, G_CYL], glow=True, bot=True); p.light((x, y - .4, z), G_CYAN, .45)


# ------------------------------------------------------------------ cemitério
GS = (.50, .53, .58)


def slab(p, prof, d, col=GS, rot=(0, 0, 0), at=(0, 0, 0), ch=.05):
    """lápide: perfil frontal (x,z) extrudado com chanfro na frente"""
    c = sum((V((x, 0, z)) for x, z in prof), V((0, 0, 0))) / len(prof)
    with p.at(at, rot=rot):
        F = [V((x, -d / 2, z)) for x, z in prof]; I = [v.lerp(V((c.x, -d / 2, c.z)), ch / .4) + V((0, -ch * .7, 0)) for v in F]; B = [V((x, d / 2, z)) for x, z in prof]; n = len(prof)
        fs = [I, B] + [[F[i], F[(i + 1) % n], I[(i + 1) % n], I[i]] for i in range(n)] + [[F[i], B[i], B[(i + 1) % n], F[(i + 1) % n]] for i in range(n)]
        p.convex(fs, col, (c.x, 0, c.z), ks=[[.8 + .3 * (x[1] / max(q[1] for q in prof)) for x in prof]] * 2 + [[1.2] * 4] * n + [None] * n)


def etch(p, lines, y, col=(.27, .29, .35), w=.03, glow=False):
    for x0, z0, x1, z1 in lines:
        P, Q = V((x0, y, z0)), V((x1, y, z1)); d = (Q - P).normalized(); o = V((-d.z, 0, d.x)) * w; f = [P - o, Q - o, Q + o, P + o]
        if (f[1] - f[0]).cross(f[2] - f[1]).y > 0: f.reverse()
        p.face(f, col, glow=glow, moss=0)


def mound(p, y=-1.0): p.rock(.5, .85, .2, (0, y, 0), (.40, .37, .36), n=11, floor=0, sink=.5, moss=.6)


def gravestone_a():
    p = Prop('gravestone_a', moss=.8, ao=.6, grad=(.75, 1.12)); r = (.10, -.05, 0)
    slab(p, [(-.42, .05), (.42, .05), (.43, .95), (.30, 1.18), (.0, 1.30), (-.31, 1.16), (-.43, .92)], .2, rot=r); p.box(1.1, .45, .18, col=STONE_D, jit=.03, ch=.04); mound(p)
    with p.at((0, 0, 0), rot=r): etch(p, [(0, .72, 0, 1.12), (-.14, .98, .14, .98), (-.2, .58, .2, .58), (-.15, .45, .15, .45)], -.142)
def gravestone_b():
    p = Prop('gravestone_b', moss=.9, ao=.6, grad=(.75, 1.12)); r = (-.06, .16, 0)
    slab(p, [(-.36, 0), (.36, 0), (.38, .72), (.18, .86), (.08, .78), (-.12, 1.02), (-.37, .98)], .18, (.46, .50, .56), rot=r); p.rock(.24, .16, .12, (.45, -.42, 0), GS, n=9, floor=0); p.rock(.6, .4, .14, (0, 0, 0), STONE_D, n=9, floor=0)
    with p.at((0, 0, 0), rot=r): etch(p, [(-.2, .6, .2, .6), (-.2, .47, .12, .47), (-.2, .34, .18, .34)], -.132)
def gravestone_c():
    p = Prop('gravestone_c', moss=.7, ao=.7, grad=(.75, 1.12), spill=.8); r = (.04, .03, 0)
    p.box(1.2, .6, .25, col=STONE_D, ch=.05, jit=.02); slab(p, [(-.45, .2), (.45, .2), (.45, 1.15), (.56, 1.3), (0, 1.85), (-.56, 1.3), (-.45, 1.15)], .28, rot=r); mound(p, -1.15)
    with p.at((0, 0, 0), rot=r):  # caveira em relevo + vela
        p.lathe([(.0, .0), (.17, .0), (.2, .15), (.13, .3), (0, .34)], 6, (.62, .64, .66), at=(0, -.18, 1.12), sy=.5); [p.face([(s * .03, -.292, 1.27), (s * .13, -.27, 1.27), (s * .12, -.275, 1.35), (s * .04, -.29, 1.34)][::s], G_CYAN, glow=True) for s in (1, -1)]
        etch(p, [(-.26, .92, .26, .92), (-.2, .76, .2, .76), (-.24, .6, .24, .6)], -.182)
    p.light((0, -.5, 1.3), G_CYAN, .3)
    for x, h in ((.42, .2), (.3, .12)): p.lathe([(.05, 0), (.045, h)], 4, BONE, at=(x, -.4, .02)); p.lathe([(0, 0), (.03, .04), (0, .14)], 3, None, at=(x, -.4, h + .03), cols=[G_AMB, G_YEL], glow=True)
    p.light((.36, -.5, .35), G_AMB, .4)
def grave_cross():
    p = Prop('grave_cross', moss=.8, ao=.6, grad=(.75, 1.12)); p.box(.95, .6, .2, col=STONE_D, jit=.03, ch=.05); p.box(.68, .42, .2, (0, 0, .18), GS, jit=.02, ch=.04)
    with p.at((0, 0, .3), rot=(.05, .11, 0)):
        p.box(.24, .18, 1.75, col=GS, taper=.86, ch=.04); p.box(.95, .16, .22, (0, 0, 1.05), GS, bottom=True, ch=.03)
        n = 8; q = lambda a, r, y: V((cos(a) * r, y, 1.16 + sin(a) * r))
        for i in range(n):
            a, b = 2 * pi * i / n, 2 * pi * (i + 1) / n
            for f in ([q(a, .30, -.06), q(b, .30, -.06), q(b, .38, -.06), q(a, .38, -.06)], [q(a, .30, .06), q(b, .30, .06), q(b, .38, .06), q(a, .38, .06)][::-1], [q(a, .38, -.06), q(b, .38, -.06), q(b, .38, .06), q(a, .38, .06)], [q(b, .30, -.06), q(a, .30, -.06), q(a, .30, .06), q(b, .30, .06)]): p.face(f[::-1] if False else f, GS)
    mound(p, -1.0)


def crypt():
    p = Prop('crypt', moss=.75, ao=1.4, grad=(.74, 1.12), spill=.8); C = (.47, .51, .57)
    p.box(5.2, 6.0, .3, col=STONE_D, ch=.07, jit=.03); p.box(4.7, 5.5, .25, (0, 0, .28), STONE, ch=.06, jit=.02)
    p.box(2.4, .5, .28, (0, -2.95, 0), STONE_L, ch=.05, jit=.02)
    W, D = 3.7, 4.0
    for k in range(4):
        d = (D if k % 2 == 0 else W) / 2; w = W if k % 2 == 0 else D
        with p.at(((0, -d + .2, 0), (d, .2, 0), (0, d + .2, 0), (-d, .2, 0))[k], yaw=k * pi / 2):
            if k: p.bricks(w, .5, 3.1, 4, 1.05, C, proud=.08)
            else:  # frente com vão da porta
                for x in (-1.27, 1.27): p.bricks(1.16, .5, 2.75, 4, .7, C, x0=x - .58)
                p.bricks(w, 2.75, 3.1, 1, .9, C)
                p.face([(-.69, .55, .5), (.69, .55, .5), (.69, .55, 2.75), (-.69, .55, 2.75)], [G_CYL, G_CYL, (.05, .45, .65), (.05, .45, .65)], glow=True)
                p.face([(-.69, 0, .5), (-.69, .55, .5), (-.69, .55, 2.75), (-.69, 0, 2.75)], STONE_D); p.face([(.69, .55, .5), (.69, 0, .5), (.69, 0, 2.75), (.69, .55, 2.75)], STONE_D); p.face([(-.69, 0, .54), (.69, 0, .54), (.69, .55, .54), (-.69, .55, .54)], (.4, .6, .66))
                p.light((0, -.35, 1.4), G_CYAN, 3.); p.light((.2, .35, 1.2), G_CYAN, 1.5)
                with p.at((-.66, -.02, .52), yaw=-1.0): p.box(1.3, .14, 2.18, (.65, 0, 0), (.38, .42, .47), jit=.02, bottom=True); p.box(.16, .1, .3, (1.05, -.1, 1.0), GOLD, bottom=True); [p.box(1.2, .06, .12, (.65, -.08, z), IRON, bottom=True) for z in (.35, 1.7)]
                for x in (-.92, .92): p.box(.4, .3, 2.3, (x, -.1, .5), STONE_L, jit=.02, taper=.93)
                p.box(2.5, .42, .34, (0, -.12, 2.78), STONE_L, jit=.02, ch=.06, bottom=True)
    # colunas do pórtico
    for x in (-1.75, 1.75):
        p.box(.62, .62, .22, (x, -2.35, .5), STONE_L, ch=.05); p.lathe([(.24, .7), (.2, 3.0)], 7, STONE_L, at=(x, -2.35, 0), jit=.012, cap=False); p.box(.44, .44, .25, (x, -2.35, 2.9), STONE_L, taper=1.4, bottom=True)
    p.box(4.4, 5.2, .32, (0, -.15, 3.1), STONE_L, bottom=True, ch=.07, jit=.02)
    # frontão e telhado de lajes
    for y, s in ((-2.6, 1), (2.3, -1)):
        f = [(-2.05, y, 3.4), (2.05, y, 3.4), (0, y, 4.75)]; p.face(f if s > 0 else f[::-1], C, [.85, .85, 1.05])
    for sg in (1, -1): p.tiles(lambda u, t: V((sg * 2.4 * (1 - t), lerp(-2.85, 2.5, u if sg > 0 else 1 - u), 3.32 + 1.55 * t)), 4, 5, SLATE, lift=.09, ucol=STONE_D, miss=.0)
    p.box(.3, 5.4, .22, (0, -.17, 4.78), STONE_L, ch=.05, bottom=True)
    with p.at((0, -2.7, 4.95)): p.box(.15, .13, .85, col=STONE_L); p.box(.55, .12, .15, (0, 0, .45), STONE_L, bottom=True)
    # caveira do frontão com olhos acesos
    p.lathe([(.2, -.1), (.22, .05), (.33, .2), (.32, .42), (.18, .58), (0, .62)], 7, SKULL, at=(0, -2.62, 3.62), sy=.6, bot=True)
    for s in (1, -1): p.face([(s * .05, -2.835, 3.85), (s * .22, -2.79, 3.84), (s * .2, -2.79, 3.99), (s * .06, -2.835, 3.97)][::s], G_CYAN, glow=True)
    p.light((0, -3.1, 3.9), G_CYAN, .5)
    for x, y in ((2.3, -2.5), (-2.35, 2.2)): p.rock(.45, .4, .35, (x, y, .1), STONE_D, n=9, floor=0)
    for x, h in ((-1.05, .26), (-1.22, .16), (1.08, .2)): p.lathe([(.06, 0), (.05, h)], 4, BONE, at=(x, -2.62, .53)); p.lathe([(0, 0), (.035, .05), (0, .16)], 3, None, at=(x, -2.62, .54 + h), cols=[G_AMB, G_YEL], glow=True)
    p.light((-1.1, -2.9, .95), G_AMB, .5); p.light((1.1, -2.9, .95), G_AMB, .4)


# ------------------------------------------------------------------ ruínas
def drum(p, r, z0, z1, n=8, col=STONE, at=(0, 0), k=.97, off=.03, cap=True, rag=0.):
    ox, oy = p.rnd(-off, off), p.rnd(-off, off); ph = p.rnd(0, .3); P = lambda i, q, z: V((at[0] + ox + cos(ph + 2 * pi * i / n) * q, at[1] + oy + sin(ph + 2 * pi * i / n) * q, z)); hs = [z1 + p.rnd(-rag, rag) for _ in range(n)]
    for i in range(n):
        j = (i + 1) % n; c = mul(col, p.rnd(.88, 1.1)); p.face([P(i, r, z0), P(j, r, z0), P(j, r * k, hs[j]), P(i, r * k, hs[i])], c, [.78, .78, 1.12, 1.12])
        if cap: p.face([P(i, r * k, hs[i]), P(j, r * k, hs[j]), V((at[0] + ox, at[1] + oy, z1 - rag * .5))], mul(c, 1.1))


def ruin_pillar():
    p = Prop('ruin_pillar', moss=.9, ao=.9, grad=(.72, 1.12)); p.box(1.35, 1.35, .32, col=STONE_D, ch=.07, jit=.03, yaw=.05); p.lathe([(.62, .3), (.5, .52)], 8, STONE_L, cap=False)
    z = .5; r = .45
    for h in (1.05, .95, 1.0, .85): drum(p, r, z, z + h, k=.965, cap=False); z += h; r *= .965
    p.lathe([(.4, z), (.62, z + .3)], 8, STONE_L, cap=False); p.box(1.3, 1.3, .3, (0, 0, z + .3), STONE_L, ch=.08, jit=.03, bottom=True, yaw=.08); p.rock(.35, .3, .28, (.7, -.55, 0), STONE_D, n=9, floor=0)
def ruin_pillar_broken():
    p = Prop('ruin_pillar_broken', moss=.95, ao=.9, grad=(.72, 1.12)); p.box(1.35, 1.35, .32, col=STONE_D, ch=.07, jit=.03, yaw=-.06); p.lathe([(.62, .3), (.5, .52)], 8, STONE_L, cap=False); drum(p, .45, .5, 1.5, cap=False); drum(p, .43, 1.5, 2.2, rag=.28, off=.05)
    with p.at((1.15, -.55, .38), rot=(pi / 2, 0, .9)): drum(p, .4, -.5, .5, rag=.08); p.lathe([(0, -.5), (.4, -.5)], 8, STONE_L, cap=False)
    p.rock(.3, .3, .25, (-.8, -.6, 0), STONE_D, n=9, floor=0); p.rock(.2, .18, .16, (.5, -1.1, 0), STONE, n=8, floor=0)


def voussoir_arch(p, R0, R1, cz, d, N, t0, t1, col, missing=()):
    for i in range(N):
        if i in missing: continue
        a, b = lerp(t0, t1, i / N) + .015, lerp(t0, t1, (i + 1) / N) - .015; r1 = R1 * p.rnd(.97, 1.05); dd = d * p.rnd(.9, 1.08); q = lambda an, r, y: V((r * cos(an), y, cz + r * 1.12 * sin(an)))
        f = [q(a, R0, -dd), q(a, r1, -dd * .92), q(b, r1, -dd * .92), q(b, R0, -dd)]; g = [V((v.x, -v.y, v.z)) for v in f]; p.convex([f, g] + [[f[k], f[(k + 1) % 4], g[(k + 1) % 4], g[k]] for k in range(4)], mul(col, p.rnd(.86, 1.12)), q((a + b) / 2, (R0 + R1) / 2, 0), ks=[[.85, 1.12, 1.12, .85]] * 2 + [None] * 4)


def ruin_arch():
    p = Prop('ruin_arch', moss=.9, ao=1.1, grad=(.72, 1.12))
    for x in (-2.0, 2.0):
        p.box(1.35, 1.35, .35, (x, 0, 0), STONE_D, ch=.07, jit=.03); z = .35
        for h in (.8, .75, .8): p.box(.98 + p.rnd(-.05, .05), 1.0 + p.rnd(-.05, .05), h, (x + p.rnd(-.04, .04), 0, z), mul(STONE, p.rnd(.88, 1.12)), yaw=p.rnd(-.05, .05), jit=.03, ch=.05); z += h
        p.box(1.25, 1.2, .26, (x, 0, z), STONE_L, ch=.06, bottom=True)
    voussoir_arch(p, 1.55, 2.4, 2.95, .45, 9, 0, pi, STONE, missing=(6,))
    p.box(1.0, .85, .55, (-1.95, 0, 4.4), STONE_D, jit=.06, rot=(0, -.1, 0), ch=.08, bottom=True)
    p.rock(.5, .4, .4, (1.0, -.95, 0), STONE_D, n=11, floor=0); p.box(.7, .55, .45, (.3, -1.2, .0), STONE, rot=(.2, .25, .5), jit=.04, ch=.05, bottom=True)
    for x, l in ((-1.0, 1.3), (-.4, .9), (.4, 1.1), (2.1, 1.5)): y = -.5; z = 4.4 if abs(x) < 1.5 else 3.0; p.face([(x - .14, y, z), (x + .05, y - .04, z - l), (x + .16, y, z)], [MOSS_C, FOL_L, MOSS_C], two=True, up=.3, moss=0)


def ruin_wall():
    p = Prop('ruin_wall', moss=.9, ao=1.1, grad=(.72, 1.12)); prof = [3.3, 3.5, 2.6, 2.2, 1.3, 1.6, .7]; n = 6; W = 6.0; rows = 5; H = 3.5; d = .42
    # fiadas de blocos truncadas pelo perfil quebrado
    for r in range(rows):
        z0, z1 = r * H / rows, (r + 1) * H / rows; m = 5; e = [i / m for i in range(m + 1)] if r % 2 == 0 else [0] + [(i + .5) / m for i in range(m)] + [1]; e = [x + (p.rnd(-.03, .03) if 0 < x < 1 else 0) for x in e]
        for a, b in zip(e, e[1:]):
            c = (a + b) / 2 * n; k = int(c); hh = lerp(prof[k], prof[k + 1], c - k)
            if z0 > hh - .25: continue
            x = lerp(-W / 2, W / 2, (a + b) / 2); w = (b - a) * W - .02
            if 1 <= r <= 2 and .30 < (a + b) / 2 < .47: continue
            p.box(w, d * 2 * p.rnd(.93, 1.05), z1 - z0, (x, p.rnd(-.03, .03), z0), mul(STONE, p.rnd(.84, 1.14)), jit=.035, ch=.045 if r % 2 == 0 or z1 > hh - .7 else 0)
    p.box(1.5, 1.0, .25, (-.65, 0, H / rows * 3 - .1), STONE_L, bottom=True, jit=.03, ch=.04); p.box(1.4, 1.05, .14, (-.7, 0, H / rows - .02), STONE_L, ch=.03)
    p.rock(.5, .42, .38, (2.3, -.85, 0), STONE_D, n=11, floor=0); p.rock(.34, .3, .28, (1.6, -.9, 0), STONE, n=9, floor=0); p.rock(.38, .3, .28, (2.8, .7, 0), STONE_D, n=9, floor=0)
    for x, z, l in ((-2.6, 3.4, 1.6), (-2.2, 3.4, 1.0), (.1, 2.2, 1.0), (-1.4, 2.7, 1.2)): p.face([(x - .16, -.5, z), (x + .04, -.52, z - l), (x + .18, -.5, z)], [MOSS_C, FOL_L, MOSS_C], two=True, up=.3, moss=0)


def fence_broken():
    p = Prop('fence_broken', moss=.6, ao=.5, grad=(.75, 1.12), moss_col=MOSS_C)
    for x, h, l in ((-1.9, 1.35, .06), (-.65, 1.25, -.1), (.7, 1.3, .12), (1.9, .85, -.22)):
        with p.at((x, 0, 0), rot=(l * .6, l, 0)): p.box(.17, .15, h, col=WOOD, jit=.015, taper=.9, top=False); p.lathe([(.11, h), (0, h + .16)], 4, DEADW, phase=pi / 4, cap=False)
    for a, b, w in (((-2.0, -.1, .95), (-.55, -.1, 1.0), .15), ((-1.95, -.1, .5), (-.6, -.1, .42), .15), ((-.7, -.1, 1.02), (.6, -.1, .9), .14), ((-.6, -.1, .45), (.35, -.14, .12), .14), ((.75, -.1, .95), (1.6, -.16, .35), .15), ((.7, -.1, .42), (2.0, -.1, .5), .14)): p.beam(a, b, .06, w, mul(WOOD_L, p.rnd(.75, 1.05)), ref=(0, 1, 0), jit=.018)


# ------------------------------------------------------------------ teias, ossos, acampamento
def web(p, P0, ax, up, r, n=8, rings=3, sag=.12):
    """teia plana: raios e fios (tiras finas dupla face)"""
    P0, ax, up = V(P0), V(ax), V(up); nn = ax.cross(up).normalized(); ang = [2 * pi * i / n + p.rnd(-.15, .15) for i in range(n)]; L = [r * p.rnd(.8, 1.25) for _ in range(n)]
    pt = lambda i, t: P0 + (ax * cos(ang[i % n]) + up * sin(ang[i % n])) * L[i % n] * t
    def thread(a, b, w, c=WEB):
        d = (b - a).normalized(); s = nn.cross(d) * w; p.face([a - s, b - s, b + s, a + s], c, two=True, up=.5, moss=0)
    for i in range(n): thread(P0, pt(i, 1), .012)
    for k in range(rings):
        t = (k + 1) / (rings + .6)
        for i in range(n): thread(pt(i, t), pt(i + 1, t).lerp(P0, 0), .010)


def web_cluster():
    p = Prop('web_cluster', moss=.4, ao=.6, moss_col=MOSS_C, grad=(.8, 1.15))
    S = [((-1.5, .1), 2.9, (.25, -.1)), ((.15, -.25), 3.3, (-.1, .15)), ((1.6, .35), 2.5, (-.3, -.1))]; T = []
    for (x, y), h, l in S:
        t = [V((x, y, -.05)), V((x + l[0] * .3 + .1, y + l[1] * .3, h * .4)), V((x + l[0] * .7 - .06, y + l[1] * .7, h * .75)), V((x + l[0] * 2, y + l[1] * 2, h))]; p.tube(t, [.13, .1, .075, 0], 5, colfn=bark(BARK, BARK_L), jit=.1); T.append(t); b = path(p, t[2], (l[0] * 3 + p.rnd(-.5, .5), l[1], .7), .8, 2, wob=.3); p.tube(b, [.05, .035, 0], 3, BARK_L)
    web(p, (-.66, -.08, 1.55), (1, -.2, 0), (0, 0, 1), .82, 8, 3); web(p, (.85, .05, 1.35), (1, .42, 0), (0, .05, 1), .74, 7, 3)
    for x, y, z, s in ((-.42, -.15, 1.1, .12), (1.05, .1, 1.6, .09)): p.rock(s, s * .85, s * 1.4, (x, y, z - s), WEB, n=8, moss=0)  # presas enroladas


def cocoon():
    p = Prop('cocoon', ao=.5, grad=(.78, 1.12), moss=0); C = (.80, .82, .84)
    p.lathe([(.15, 0), (.40, .22), (.50, .7), (.44, 1.2), (.27, 1.6), (.09, 1.85)], 7, C, jit=.035, sy=.85, cols=[mul(C, k) for k in (.8, .95, 1.05, .98, 1.05)])
    for i in range(5):  # faixas de seda em espiral
        z = .3 + i * .28; r = [.45, .50, .49, .42, .33][i]; a0 = i * 1.1; n = 5
        for k in range(n):
            a, b = a0 + k * .62, a0 + (k + 1) * .62; q = lambda an, zz, e=.03: V((cos(an) * (r + e), sin(an) * (r + e) * .85, zz)); p.face([q(a, z + k * .05 - .04), q(b, z + (k + 1) * .05 - .04), q(b, z + (k + 1) * .05 + .04), q(a, z + k * .05 + .04)], (.95, .96, 1.))
    for i in range(5): a = i * 1.26 + .3; t = V((cos(a) * p.rnd(.8, 1.05), sin(a) * p.rnd(.8, 1.05), .01)); m = V((cos(a) * .4, sin(a) * .34, p.rnd(.4, 1.0))); s = V((-sin(a), cos(a), 0)) * .05; p.face([m - s, t, m + s], WEB, two=True, up=.4)
    for x, z in ((-.12, .85), (.14, .72), (.02, 1.08)): p.lathe([(0, -.07), (.07, 0), (0, .07)], 4, None, at=(x, -.44 + .1 * (z > 1), z), cols=[G_GRN, (.7, 1, .5)], glow=True)
    p.light((0, -.8, .9), G_GRN, .45)


def skull(p, at, s, yaw=0., rot=None, eye=None):
    with p.at(at, yaw, rot):
        p.rock(.5 * s, .58 * s, .5 * s, (0, .05 * s, .22 * s), SKULL, n=11, sink=.35, jit=.05); p.box(.5 * s, .4 * s, .3 * s, (0, -.32 * s, .02 * s), mul(SKULL, .93), taper=(1.2, 1.2), bottom=True)
        for sg in (1, -1): f = [(sg * .06 * s, -.60 * s, .34 * s), (sg * .32 * s, -.54 * s, .36 * s), (sg * .30 * s, -.54 * s, .56 * s), (sg * .08 * s, -.60 * s, .53 * s)][::sg]; p.face(f, eye or (.16, .12, .14), glow=bool(eye), moss=0)


def bone(p, a, b, r, col=BONE):
    a, b = V(a), V(b); d = (b - a).normalized() * r; p.tube([a - d * 1.2, a, a + d * 2, b - d * 2, b, b + d * 1.2], [r * .7, r * 1.7, r * .85, r * .85, r * 1.7, r * .7], 4, col, cap=True)


def bone_pile():
    p = Prop('bone_pile', moss=.3, ao=.45, grad=(.72, 1.12)); p.rock(.75, .6, .24, (0, 0, 0), mul(BONE, .66), n=12, jit=.25, floor=0)
    skull(p, (.1, -.25, .24), .42, .2); skull(p, (-.5, -.3, .02), .36, -.6)
    for a, b, r in (((-.7, .1, .16), (.1, .35, .32), .045), ((.2, -.5, .06), (.85, -.2, .14), .045), ((.3, .1, .3), (.8, .4, .08), .04), ((-.2, -.62, .05), (-.95, -.2, .07), .04)): bone(p, a, b, r)
    for i in range(4): x = -.15 + i * .17; p.tube([(x, .2, .2), (x - .05, .02, .62 - .04 * i), (x, -.18, .60 - .05 * i)], [.035, .03, 0], 3, BONE)


def lantern_post():
    p = Prop('lantern_post', moss=.5, ao=.7, grad=(.8, 1.12), moss_col=MOSS_C); p.tube([(0, 0, -.05), (.06, 0, 1.0), (-.04, .02, 2.0), (.08, 0, 2.95)], [.14, .1, .085, .06], 6, colfn=bark(WOOD, WOOD_L), jit=.08, cap=True)
    p.tube([(0, 0, 2.35), (.35, 0, 2.72), (.72, 0, 2.74), (.88, 0, 2.62)], [.06, .055, .045, .03], 4, WOOD); p.beam((.0, 0, 1.9), (.4, 0, 2.7), .05, col=WOOD_D); p.lantern((.8, 0, 1.95), .38, IRON, hang=.12, lk=1.8)
    for i in range(3): p.lathe([(.125 - .012 * i, 0), (.125 - .012 * i, .05)], 6, HAY, at=(0, 0, 2.2 + i * .06), cap=False)
    p.rock(.3, .26, .22, (.12, -.18, 0), STONE, n=9, floor=0); p.rock(.24, .2, .18, (-.2, .1, 0), STONE_D, n=8, floor=0); p.face([(-.05, -.1, 1.7), (.16, -.1, 1.68), (.1, -.13, 1.2), (0, -.12, 1.32), (-.08, -.11, 1.15)][::-1], CRIM, two=True)


def tent():
    p = Prop('tent', ash=.15, moss=.25, ao=.9, grad=(.76, 1.12), spill=.9); C = (.62, .54, .42); L, W, H = 3.4, 1.55, 2.3
    f = lambda sg, u, t: V((sg * W * (1 - t) * (1 - .22 * sin(pi * t)), lerp(-L / 2, L / 2, u), H * t - .16 * sin(pi * u) * t))
    for sg in (1, -1):
        for i in range(3):
            for j in range(3):
                q = [f(sg, i / 3, j / 3), f(sg, (i + 1) / 3, j / 3), f(sg, (i + 1) / 3, (j + 1) / 3), f(sg, i / 3, (j + 1) / 3)]; c = mul(CRIM_D if (i == 1) else C, p.rnd(.9, 1.1) * (1.25 if i == 1 else 1)); p.face(q if sg > 0 else q[::-1], c, [.85, .85, 1.08, 1.08]); q2 = [v * .985 for v in q]; p.face(q2[::-1] if sg > 0 else q2, mul(C, .62), moss=0)
    B = [f(1, 1, 0), f(1, 1, .5), f(1, 1, 1), f(-1, 1, .5), f(-1, 1, 0)]; p.face(B, mul(C, .85)); p.face([v + V((0, -.03, 0)) for v in B[::-1]], [mixc(C, G_AMB, .5)] * 5, moss=0)
    for sg in (1, -1):  # abas da entrada
        a, m, t = f(sg, 0, 0), f(sg, 0, .55), f(sg, 0, 1); p.face([a, a + V((-sg * .35, -.45, 0)), m + V((-sg * .1, -.25, 0)), t][::sg], mul(C, 1.05), two=True)
        for y in (-1, 1): p.beam((sg * 1.02, y * L / 2, 0) if False else (sg * .3, y * (L / 2 + .02), H + .3), (-sg * W * .98, y * (L / 2 + .02), 0), .07, col=WOOD_L, bottom=False)
        for y in (-1.2, 0, 1.2): p.beam(f(sg, y / L + .5, .5), (sg * 2.05, y, 0), .025, col=HAY, top=False, bottom=False); p.box(.07, .07, .22, (sg * 2.05, y, 0), WOOD, rot=(0, sg * .4, 0))
    p.beam((0, -L / 2 - .25, H + .02), (0, L / 2 + .25, H + .02), .08, col=WOOD_L)
    p.box(.95, 1.9, .16, (.35, .5, 0), CRIM, ch=.05, jit=.03); p.box(.8, .4, .16, (.35, 1.2, .14), BONE, ch=.05, bottom=True); p.lantern((-.55, -.5, 1.05), .28, hang=.7, lk=2.5)


def campfire():
    p = Prop('campfire', moss=.2, ao=.5, grad=(.85, 1.08), spill=1.)
    for i in range(9): a = 2 * pi * i / 9 + p.rnd(-.08, .08); p.rock(.2, .16, .17, (cos(a) * .72, sin(a) * .72, 0), mul(STONE, p.rnd(.8, 1.1)), yaw=a, n=9, floor=0)
    p.lathe([(.56, .02), (0, .07)], 8, (.2, .17, .18), cap=False)
    for i in range(5): a = i * 1.2566 + .3; p.tube([(cos(a) * .62, sin(a) * .62, .05), (cos(a) * .08, sin(a) * .08, .5)], [.085, .07], 5, colfn=lambda t: (.34, .24, .20), cap=True, jit=.1)
    for i in range(10): a = i * 2.4; r = .4 * math.sqrt((i + .3) / 10); p.rock(.12, .1, .1, (r * cos(a), r * sin(a), .05 + (.4 - r) * .35), (G_YEL, G_ORG, G_AMB)[i % 3], n=6, glow=True)
    p.light((0, 0, .55), G_ORG, 1.6)
    for i in range(5): a = i * 1.2566; p.light((cos(a) * .35, sin(a) * .35, .4), G_AMB, .4)


def signpost():
    p = Prop('signpost', moss=.55, ao=.6, grad=(.78, 1.12), moss_col=MOSS_C); p.tube([(0, 0, -.05), (.04, 0, 1.2), (-.03, 0, 2.55)], [.11, .09, .075], 6, colfn=bark(WOOD, WOOD_L), jit=.08, cap=True)
    def arrow(z, s, w, yaw, tilt, c):
        with p.at((0, -.08, z), rot=(0, tilt, yaw)):
            f = [V((-.28 * s, -.05, 0)), V((w * s, -.05, .02)), V(((w + .28) * s, -.05, .16)), V((w * s, -.05, .33)), V((-.25 * s, -.05, .30)), V((-.33 * s, -.05, .17))]; g = [v + V((0, .08, 0)) for v in f]
            p.convex([f, g] + [[f[i], f[(i + 1) % 6], g[(i + 1) % 6], g[i]] for i in range(6)], c, (w * s / 2, 0, .16)); etch(p, [(.0, .20, w * s * .85, .21), (.0, .11, w * s * .6, .115)], -.058, mul(c, .45), .022)
    arrow(2.0, 1, .95, .15, .06, WOOD_L); arrow(1.58, -1, .85, -.2, .09, mul(WOOD_L, .88)); arrow(1.2, 1, .7, -.25, -.12, mul(WOOD_L, .8))
    p.rock(.32, .28, .24, (.1, -.14, 0), STONE, n=9, floor=0); p.rock(.22, .2, .16, (-.22, .08, 0), STONE_D, n=8, floor=0); skull(p, (0, 0, 2.5), .3, .1, eye=G_AMB); p.light((0, -.4, 2.62), G_AMB, .3)


# ------------------------------------------------------------------ arena do chefe
def throne_roots():
    p = Prop('throne_roots', moss=.75, ao=2.2, grad=(.74, 1.25), moss_col=MOSS_C, spill=.8, ash=.15); B0, B1 = (.33, .29, .33), (.50, .44, .47); bk = lambda t: mixc(B0, B1, t)
    # dois troncos entrelaçados que se abrem numa coroa de galhadas
    for sg in (1, -1):
        t = [V((sg * v[0], v[1], v[2])) for v in ((2.7, .9, -.1), (2.35, .9, 1.6), (1.9, 1.0, 3.6), (1.35, 1.1, 5.4), (1.05, .9, 7.0), (1.5, .7, 8.7), (2.5, .5, 10.2))]; R = [1.9, 1.35, 1.15, 1.05, .92, .72, .5]
        p.tube(t, R, 7, jit=.13, colfn=bk)
        for k, d, L, r in ((6, (sg * .9, -.1, 1.1), 4.8, .46), (5, (sg * 1.2, -.35, .35), 4.6, .42), (4, (sg * 1.4, .1, .25), 4.4, .4), (6, (-sg * .25, .1, 1.3), 4.2, .36)):
            b = path(p, t[k], d, L, 5, wob=.2, grav=(0, -.15, 1.3)); BR = [r, r * .8, r * .6, r * .42, r * .25, 0]; p.tube(b, BR, 5, jit=.09, colfn=lambda u: mixc(B0, mixc(B1, ASH, .3), u))
            p.lathe([(0, -.2), (.17, .06), (0, .34)], 4, None, at=b[4] + V((0, -.32, -.1)), cols=[G_TEAL, G_CYL], glow=True); p.light(b[4] + V((0, -.6, .1)), G_TEAL, .9)
            for m, q in ((2, 1), (3, -1), (4, 1)): dd = (b[m + 1] - b[m]).normalized(); e = V((-dd.z * q, -.25, dd.x * q + .55)); c = path(p, b[m], e, L * .3, 2, wob=.15, grav=(0, 0, .6)); p.tube(c, [BR[m] * .7, BR[m] * .45, 0], 3, B1)
        # raízes abertas em leque, abraçando a arena
        for a, L, h in ((-.15, 5.6, 1.5), (-.65, 5.9, 1.9), (-1.12, 4.6, 1.3), (.35, 4.4, 1.2)):
            c, s = cos(a), sin(a); w = p.rnd(-.4, .4); q = [V((2.0, .6, 1.7)), V((2.2 + c * L * .3, .6 + s * L * .3, h)), V((2.2 + c * L * .55, .6 + s * L * .55 + w, h * .75)), V((2.2 + c * L * .8, .6 + s * L * .8, .45)), V((2.2 + c * L, .6 + s * L - w * .5, -.12))]
            p.tube([V((sg * v.x, v.y, v.z)) for v in q], [.72, .55, .42, .28, 0], 5, jit=.12, colfn=bk)
            if L > 4.5: p.tube([V((sg * q[2].x, q[2].y, q[2].z)), V((sg * (q[2].x + c * .3), q[2].y + s * .3, q[2].z + .9)), V((sg * (q[2].x + c * 1.0), q[2].y + s * 1.0, q[2].z + 1.5))], [.24, .16, 0], 4, B1)
    # assento e encosto de raízes, pedras
    p.rock(2.1, 1.4, 1.0, (0, -.1, 0), STONE_D, n=16, floor=0); p.box(2.9, 1.7, .5, (0, -.35, 1.15), STONE, jit=.09, ch=.12, taper=.92); p.box(2.2, .9, .6, (0, -1.55, 0), STONE, jit=.07, ch=.1); p.box(3.0, .9, .32, (0, -2.05, 0), STONE_D, jit=.07, ch=.08)
    for sg in (1, -1): p.tube([(sg * 1.5, .3, 1.4), (sg * 1.65, -.5, 2.3), (sg * 1.45, -1.25, 2.35), (sg * 1.5, -1.6, 1.7), (sg * 1.55, -1.55, .9)], [.4, .34, .3, .22, .05], 5, jit=.1, colfn=bk)
    for i in range(7): x = -1.2 + i * .4; h = 5.6 - abs(i - 3) * .55; p.tube([(x * 1.1, .55, 1.4), (x * .9, .42, 3.2), (x * 1.25, .1, h)], [.3, .24, 0], 4, jit=.12, colfn=lambda t: mixc(B0, B1, t))
    # cavidade ardente entre os troncos + veios
    q = [(-.62, 5.2), (0, 4.7), (.62, 5.2), (.72, 6.1), (.38, 7.1), (0, 7.8), (-.38, 7.1), (-.72, 6.1)]
    cc = (0, .62, 6.1); p.face([(x * 1.0, .75, z) for x, z in q], (.12, .14, .16))
    for i in range(8): a, b = q[i], q[(i + 1) % 8]; p.face([(0, .5, 6.1), (a[0], .68, a[1]), (b[0], .68, b[1])], [(.85, 1, .95), G_TEAL, G_TEAL], glow=True)
    p.light((0, -.6, 6.1), G_TEAL, 5.); p.light((0, -.4, 3.8), G_TEAL, 2.5)
    for sg in (1, -1):
        for P in ([(2.35, -.42, 2.0), (2.2, -.25, 2.7), (2.05, -.18, 3.3), (1.85, -.1, 4.0)], [(3.9, -1.0, 1.75), (4.4, -1.35, 1.78), (4.9, -1.8, 1.55)]):
            P = [V((sg * a, b, c)) for a, b, c in P]
            for a, b in zip(P, P[1:]): pass
    # cogumelos e pústulas brilhantes
    for x, y, z, s in ((2.6, -.55, 1.9, .34), (2.95, -.35, 2.5, .26), (-2.5, -.5, 2.3, .36), (-2.95, -.5, 1.7, .26), (-2.1, -.25, 3.3, .24), (3.9, -2.0, 1.3, .24), (-4.0, -2.0, 1.3, .26), (1.9, -.2, 3.7, .22)): p.lathe([(s, 0), (s * .6, s * .45), (0, s * .55)], 6, None, at=(x, y, z), cols=[G_TEAL, G_CYL], glow=True, bot=True); p.light((x, y - .5, z), G_TEAL, .8)
    # caveiras e espadas cravadas de campeões caídos
    skull(p, (-1.15, -2.1, .3), .55, -.3); skull(p, (.95, -1.7, .58), .45, .4); skull(p, (0, -.35, 5.75 - 1.7), .8, 0, eye=G_TEAL); p.light((0, -1.2, 4.4), G_TEAL, .6)
    for x, y, a in ((1.9, -2.6, .25), (-2.2, -2.7, -.3)):
        with p.at((x, y, 0), rot=(.15, a, 0)): p.box(.16, .05, 1.35, col=STEEL, taper=(1.1, 1), top=False); p.box(.6, .1, .1, (0, 0, 1.35), IRON_L, bottom=True); p.box(.08, .08, .4, (0, 0, 1.42), LEATHER)


def root_spike():
    p = Prop('root_spike', moss=.7, ao=1.1, grad=(.72, 1.25), moss_col=MOSS_C, spill=.8); B0, B1 = (.33, .29, .33), (.52, .46, .48); bk = lambda t: mixc(B0, B1, t)
    M = [V(v) for v in ((-.5, .3, -.1), (-.45, .2, 1.1), (-.05, 0, 2.5), (.55, -.1, 3.9), (.85, -.3, 5.1), (.6, -.6, 6.0))]; p.tube(M, [.85, .6, .46, .32, .18, 0], 6, jit=.12, colfn=bk)
    p.tube([(.6, .2, -.1), (.55, 0, .9), (.1, -.35, 2.0), (-.1, -.1, 3.0), (.35, .3, 3.9), (.9, .3, 4.4)], [.45, .34, .27, .2, .12, 0], 5, jit=.1, colfn=bk)
    for k, d in ((1, (-1, -.2, .7)), (2, (-1, .3, .6)), (3, (1, .2, .6)), (4, (-.8, .4, .8)), (2, (.3, 1, .5))): b = [M[k], M[k] + V(d).normalized() * .45, M[k] + V(d).normalized() * .85 + V((0, 0, .25))]; p.tube(b, [.16, .1, 0], 4, B1)
    roots(p, 5, .6, 1.2, col=B0, rad=.28, z=.5, a0=.2)
    for x, y, z, s in ((-.62, -.38, 1.0, .2), (-.35, -.42, 1.5, .15), (.3, -.45, 2.7, .13)): p.lathe([(s, 0), (s * .6, s * .45), (0, s * .55)], 5, None, at=(x, y, z), cols=[G_TEAL, G_CYL], glow=True, bot=True); p.light((x, y - .4, z), G_TEAL, .5)


# ------------------------------------------------------------------ extras
def tree_sapling():
    p, tr = dead_tree('tree_sapling', 3.6, (.3, .1), 4, 1.2, r=.15, claw=1, first=.4, crown=1.1, moss=.5)
def rune_stone():
    p = Prop('rune_stone', moss=.9, ao=.8, grad=(.72, 1.15), spill=.8); p.hull([(x * k + z * .08, y * k, z) for z, k in ((-.1, 1.1), (1.2, 1.), (2.1, .82), (2.6, .35)) for x, y in ((-.5, -.24), (.48, -.26), (.55, .2), (-.52, .22), (0, -.32 * (z < 2.2) - .1), (0, .3))], STONE, floor=0)
    L = [(-.2, .7, -.2, 1.9), (-.2, 1.9, .22, 1.5), (.22, 1.5, -.2, 1.2), (-.2, 1.2, .25, .7), (.02, 2.05, .18, 2.2)]; etch(p, [(a + b * .06 + .04, b, c + d * .06 + .04, d) for a, b, c, d in L], -.445, G_CYAN, .04, True)
    p.light((0, -.9, 1.4), G_CYAN, 1.6); p.rock(.35, .3, .26, (.6, -.3, 0), STONE_D, n=9, floor=0); p.rock(.3, .25, .2, (-.6, .2, 0), STONE_D, n=8, floor=0)
def flower_ash():
    p = Prop('flower_ash', ao=.2, grad=(.8, 1.1))
    for i in range(3):
        a = i * 2.2; b = V((cos(a) * .08, sin(a) * .08, 0)); t = V((cos(a) * .2, sin(a) * .2, .34 + .1 * i)); p.tube([b, t], [.015, .01], 3, FERN); p.blade(b, b + V((cos(a + 1) * .22, sin(a + 1) * .22, .15)), .09, FERN, GRASS_L, up=.7)
        for k in range(5): g = 2 * pi * k / 5; p.face([t, t + V((cos(g - .4) * .06, sin(g - .4) * .06, .05)), t + V((cos(g) * .13, sin(g) * .13, .07)), t + V((cos(g + .4) * .06, sin(g + .4) * .06, .05))], [G_CYL, G_PUR, (.55, .5, 1.), G_PUR], glow=True, two=True)
        p.light(t + V((0, 0, .1)), G_PUR, .15)


ALL = [tree_dead_a, tree_dead_b, tree_dead_c, tree_pine_a, tree_pine_b, tree_twisted, tree_stump, log_fallen, rock_a, rock_b, rock_c, rock_spire, bush_a, bush_b, fern, grass_tuft, reed, mushroom_glow_a, mushroom_glow_b, root_arch, gravestone_a, gravestone_b, gravestone_c, grave_cross, crypt, ruin_pillar, ruin_pillar_broken, ruin_arch, ruin_wall, fence_broken, web_cluster, cocoon, bone_pile, lantern_post, tent, campfire, signpost, throne_roots, root_spike, tree_sapling, rune_stone, flower_ash]
if __name__ == '__main__':
    for f in ALL:
        if not SEL or f.__name__ in SEL: f()
    root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../..'))
    export(os.path.join(root, 'game/assets/models/kit_forest.glb') if not SEL else '/tmp/claude-0/s/738956326951/scratchpad/sel.glb')
