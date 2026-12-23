"""kit_forest.glb — jardim morto do pesadelo: osso, espinho, obsidiana, velas. uso: python3 tools/blender/env/forest.py [props...]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sculpt import *

SEL = sys.argv[1:]
BW = (.60, .545, .485)      # osso-madeira (árvores mortas)
BWD = (.27, .225, .21)     # base manchada
THN = (.175, .155, .168)   # espinho negro


# ------------------------------------------------------------------ árvores
def finger(p, a, d, l, r, col, n=4, bend=(0, 0, 0), joints=3, tip=None, nail=True):
    """galho-falange: segmentos com nós inchados, ponta de unha"""
    d = V(d).normalized(); b = V(bend); P = [V(a)]; R = [r]; q = V(a)
    for j in range(joints):
        f = (.44, .33, .23)[j] if joints == 3 else 1 / joints; e = q + d * l * f; k = 1 - .20 * (j + 1); P += [q.lerp(e, .5), e] if n > 3 else [e]; R += ([r * (k + .06) * .66] if n > 3 else []) + [r * k * (1.24 if j < joints - 1 else .7)]; q = e; d = (d + b * l * .16 + V((p.rnd(-.12, .12), p.rnd(-.12, .12), p.rnd(-.03, .10)))).normalized()
    P.append(q + d * r * 2.2); R.append(0); t = tip or mul(BONE, 1.05); p.tube(P, R, n, jit=.05, colfn=lambda u: mixc(col, t, u * u)); return P


def dead_tree(p, H, lean, arms, seed_yaw=0., r=.42, twig=3, crown=True):
    """tronco ossudo com vértebras + ramos que terminam em mãos de dedos finos"""
    n = 7; T = [V((0, 0, -.3))]; R = [r * 1.35]; 
    for i, (t, k) in enumerate(((.05, 1.0), (.20, .72), (.38, .62), (.56, .50), (.72, .40))): T.append(V((lean[0] * t * t + .10 * sin(t * 9 + seed_yaw), lean[1] * t * t + .10 * cos(t * 7 + seed_yaw), H * t))); R.append(r * k)
    p.tube(T, R, n, jit=.10, colfn=lambda t: mixc(BWD, BW, smooth(.0, .55, t)))
    for i in range(5):  # raízes-dedos
        a = seed_yaw + i * 2 * pi / 5 + p.rnd(-.2, .2); o = V((cos(a), sin(a), 0)); L = p.rnd(.7, 1.2); p.tube([o * r * .4 + Z * .55, o * (r + L * .35) + Z * .20, o * (r + L) - Z * .08], [r * .45, r * .26, 0], 4, BWD, jit=.08)
    def at_(t): i = min(len(T) - 2, max(0, int(t * (len(T) - 1)))); f = t * (len(T) - 1) - i; return T[i].lerp(T[i + 1], f), lerp(R[i], R[i + 1], f)
    for t, a, el, L, k in arms:   # (altura, azimute, elevação, comprimento, nº de dedos)
        b, rr = at_(t); d = V((cos(a) * cos(el), sin(a) * cos(el), sin(el))); m = b + d * L * .5 + Z * L * .04; e = m + (d + V((0, 0, .55))).normalized() * L * .5; rb = min(rr * .8, r * .42)
        p.tube([b, b.lerp(m, .55), m, m.lerp(e, .5), e], [rb, rb * .62, rb * .78, rb * .46, rb * .58], 4, jit=.08, colfn=lambda t: mixc(BW, mul(BW, 1.12), t))
        dd = (e - m).normalized(); s = dd.cross(Z).normalized()
        for i in range(k): f = (i / max(1, k - 1) - .5) if k > 1 else 0; finger(p, e, dd * .9 + s * f * 1.7 + Z * p.rnd(.0, .3), L * p.rnd(.42, .60), rb * .46, BW, 3, bend=(0, 0, .5 if i % 2 else -.2), joints=2)
    return T[-1], R[-1]


def tree_dead_a():
    p = Prop('tree_dead_a', ash=.12, ao=1.2, grad=(.62, 1.12)); T, r = dead_tree(p, 8.2, (.7, -.2), [(.52, .3, .55, 1.9, 3), (.62, 2.6, .6, 2.0, 3), (.76, 4.4, .7, 1.7, 3), (.88, 1.4, .8, 1.5, 2)])
    for i in range(4): a = i * 1.57 + .4; finger(p, T, (cos(a) * .55, sin(a) * .55, 1), p.rnd(2.0, 2.7), .15, BW, 3, bend=(-cos(a) * .3, -sin(a) * .3, 0))
def tree_dead_b():
    """tronco com rosto adormecido entre as fibras"""
    p = Prop('tree_dead_b', ash=.12, ao=1.2, grad=(.62, 1.12)); T, r = dead_tree(p, 9.2, (-.6, .3), [(.50, 3.3, .5, 2.1, 3), (.66, .2, .6, 2.1, 3), (.80, 5.1, .7, 1.6, 2), (.90, 2.0, .9, 1.5, 2)], 1.1, .46)
    for i in range(4): a = i * 1.57 + .9; finger(p, T, (cos(a) * .5, sin(a) * .5, 1), p.rnd(2.2, 3.0), .15, BW, 3, bend=(-cos(a) * .3, -sin(a) * .3, 0))
    with p.at((-.02, -.30, 2.55), rot=(.06, 0, 0), sc=1.45):
        O = [(0, .62), (.24, .40), (.27, .05), (.15, -.38), (0, -.52), (-.15, -.38), (-.27, .05), (-.24, .40)]; c = mul(BONE, .95); N = V((0, -.24, -.08)); B = V((0, -.13, .22))
        for i in range(8): a, b = O[i], O[(i + 1) % 8]; hub = B if a[1] + b[1] > .35 else N; p.face([hub, (b[0], .04, b[1]), (a[0], .04, a[1])], c, [1.15, .85, .85])
        for s in (-1, 1): p.face([(s * .06, -.145, .12), (s * .13, -.115, .085), (s * .20, -.09, .13)][::s], (.06, .04, .045), two=True, moss=0)
def tree_dead_c():
    """bifurcada: dois braços que se erguem e se abrem em mãos"""
    p = Prop('tree_dead_c', ash=.12, ao=1.2, grad=(.62, 1.12)); r = .42; p.tube([(0, 0, -.3), (.05, 0, .4), (-.05, .05, 1.6), (0, 0, 2.7)], [r * 1.4, r, r * .72, r * .85], 7, jit=.1, colfn=lambda t: mixc(BWD, BW, t))
    for i in range(5): a = i * 1.257 + .5; o = V((cos(a), sin(a), 0)); L = p.rnd(.7, 1.1); p.tube([o * .2 + Z * .5, o * (.4 + L * .35) + Z * .2, o * (.42 + L) - Z * .08], [.19, .11, 0], 4, BWD, jit=.08)
    for s, h, y in ((-1, 6.0, .3), (1, 5.4, -.35)):
        A = [V((s * .1, 0, 2.5)), V((s * .85, y * .4, 3.3)), V((s * 1.15, y * .8, 4.2)), V((s * .95, y, h - .5))]; p.tube(A, [.29, .20, .23, .14], 6, BW, jit=.08)
        with p.at(A[-1], rot=(0, -s * .22, 0)): hand(p, 1.9, curl=(.30, .12, .06, .10, .16), spread=.22, side=s, col=BW, tip=mul(BONE, 1.05), det=1, n=4, wrist=0)
    finger(p, (0, 0, 2.6), (.1, .5, 1), 2.2, .13, BW, 4); finger(p, (0, 0, 2.2), (-.3, -.9, .7), 1.5, .11, BW, 4)


def cypress(p, H, W, tiers, n=7, tw=.0):
    """cipreste negro: labaredas de lâminas verticais, estreito como uma agulha"""
    p.tube([(0, 0, -.3), (0, 0, .5), (.04, 0, 1.6)], [.26, .17, .13], 5, THN, jit=.08)
    C0, C1 = (.135, .125, .135), (.40, .365, .37)
    for t in range(tiers):
        f = t / tiers; z = lerp(.75, H * .80, f ** .92); rr = W * (sin(pi * lerp(.24, .90, f)) ** .8) * .5; L = H * lerp(.27, .22, f); m = n - (t > tiers * .6) - (t == tiers - 1)
        for i in range(m):
            a = 2 * pi * (i + .5 * (t % 2)) / m + tw * t + p.rnd(-.12, .12); o = V((cos(a), sin(a), 0)); s = V((-sin(a), cos(a), 0)); r1 = rr * p.rnd(.86, 1.14); l = L * p.rnd(.85, 1.2); w = r1 * 2.6 / m + .12
            b0 = o * r1 * .55 + Z * (z - l * .12); mL, mR, k = o * r1 * .92 - s * w + Z * (z + l * .30), o * r1 * .92 + s * w + Z * (z + l * .30), o * (r1 * 1.10) + Z * (z + l * .40); T = o * r1 * 1.22 + Z * (z + l * 1.05) + s * p.rnd(-.08, .08)
            p.face([b0, k, mL], [C0, mixc(C0, C1, .4), C0], moss=.4); p.face([b0, mR, k], [C0, C0, mixc(C0, C1, .4)], moss=.4); p.face([mL, k, T], [C0, mixc(C0, C1, .5), C1], moss=.4); p.face([k, mR, T], [mixc(C0, C1, .4), C0, C1], moss=.4)
    p.lathe([(W * .20, H * .74), (W * .17, H * .84), (0, H)], 5, None, cols=[C0, [C0, C0, C1]], cap=False)


def tree_pine_a(): p = Prop('tree_pine_a', ash=.25, ao=.9, grad=(.75, 1.25), ao_k=.5); cypress(p, 11.0, 2.3, 6)
def tree_pine_b(): p = Prop('tree_pine_b', ash=.25, ao=.9, grad=(.75, 1.25), ao_k=.5); cypress(p, 14.0, 2.5, 7, tw=.3)


def tree_twisted():
    """torso colossal de madeira-osso: braços erguidos abrindo-se em galhos, cabeça sem rosto pendida"""
    p = Prop('tree_twisted', ash=.2, ao=1.8, grad=(.60, 1.14)); c0, c1 = (.26, .225, .215), (.58, .53, .48)
    # saia de raízes -> cintura -> costelas -> ombros
    prof = [(1.55, 1.25, -.2, 0, 0), (1.02, .88, .9, .05, 0), (.78, .66, 2.3, .18, .05), (.62, .52, 3.7, .10, -.05), (.92, .66, 5.0, -.08, -.12), (1.22, .70, 6.2, -.10, -.05), (.95, .55, 6.9, -.05, .05), (.34, .30, 7.25, 0, .02)]; n = 10; R = []
    for j, (rx, ry, z, x, y) in enumerate(prof): R.append([V((x + cos(a) * rx * (1 + .13 * (1 if i % 2 else -1)), y + sin(a) * ry * (1 + .13 * (1 if i % 2 else -1)), z)) for i in range(n) for a in [2 * pi * (i + j * .28) / n]])
    for j, (A, B) in enumerate(zip(R, R[1:])):
        for i in range(n): k = (i + 1) % n; c = mixc(c0, c1, clamp(j / 5)); p.face([A[i], A[k], B[k], B[i]], mul(c, 1.12 if i % 2 else .9))
    for i in range(8): a = i * pi / 4 + .2; o = V((cos(a), sin(a), 0)); L = p.rnd(1.6, 2.7); p.tube([o * .9 + Z * .9, o * (1.2 + L * .35) + Z * .42 + V((0, 0, p.rnd(-.1, .1))), o * (1.3 + L * .75) + Z * .12, o * (1.4 + L) - Z * .15], [.42, .27, .15, 0], 5, c0, jit=.1)
    # costelas
    for i in range(4):
        z = 4.75 + i * .40; w = .86 + .09 * i
        for s in (-1, 1): p.tube([(s * .08 - .08, -.74, z - .10), (s * w * .62 - .08, -.68, z - .02), (s * w * 1.06 - .08, -.20, z + .22)], [.05, .075, .03], 3, mul(BONE, .92), jit=.05)
    # cabeça pendida, véu de raízes
    with p.at((.06, -.42, 7.55), rot=(.55, .18, .1)):
        p.lathe([(0, -.68), (.24, -.52), (.38, -.10), (.40, .24), (.26, .56), (0, .70)], 8, mul(BONE, .92), sy=1.1, phase=pi / 8, moss=.1); p.face([(-.04, -.44, .14), (0, -.55, -.16), (.04, -.44, .14)], BONE, moss=0)
        for i in range(5): a = lerp(.35, pi - .35, i / 4); p.tube([(cos(a) * .3, .1 + sin(a) * .1, .5), (cos(a) * .7, .3, .75 + sin(a) * .5), (cos(a) * .9, .35, 1.35 + sin(a) * .8)], [.10, .06, 0], 3, c1)
    # braços -> galhos -> dedos
    for s, el in ((-1, 0), (1, 1)):
        A = [V((s * 1.0, 0, 6.45)), V((s * 1.95, -.15, 6.9 + el * .1)), V((s * 2.5, -.25, 8.3)), V((s * 2.25, -.2, 9.7 + el * .5))]; p.tube(A, [.46, .33, .36, .22], 6, mixc(c0, c1, .85), jit=.08); W_ = A[-1]
        for i in range(5):
            f = i / 4 - .5; d = V((f * 1.5 + s * .25, p.rnd(-.4, .4), 1)); P = finger(p, W_ - Z * .1, d, p.rnd(2.6, 3.5), .16, c1, 3, bend=(f * .25 + s * .1, 0, .1)); q = P[2].lerp(P[1], .3)
            for u in (-1, 1): finger(p, q, d.normalized() + V((u * .75, p.rnd(-.6, .6), .1)), p.rnd(1.1, 1.7), .065, c1, 3, joints=2)
        p.tube([A[1], A[1] + V((s * .9, .3, .5)), A[1] + V((s * 1.9, .2, .35))], [.17, .1, 0], 4, c1); P = A[2]; finger(p, P, (s * 1, .2, .6), 2.2, .12, c1, 4)
    # coração oco: vela dentro das costelas
    p.face([(-.30, -.72, 4.05), (.14, -.72, 4.05), (.10, -.74, 4.55), (-.08, -.74, 4.80), (-.26, -.74, 4.55)], [G_AMB, G_AMB, G_GOLD, G_PALE, G_GOLD], glow=True); p.light((-.08, -1.3, 4.5), G_GOLD, 1.6)


# ------------------------------------------------------------------ chão da floresta
def tree_stump():
    p = Prop('tree_stump', ash=.2, ao=.5, grad=(.7, 1.2), spill=.7); p.lathe([(.68, -.05), (.48, .20), (.42, .5), (.47, .62)], 7, BWD, cols=[BWD, mixc(BWD, BW, .5), BW], jit=.05, cap=False); p.lathe([(.46, .61), (.26, .57), (0, .56)], 7, mul(BW, 1.1), jit=.02, moss=0)
    for i in range(5): a = i * 1.257 + .3; o = V((cos(a), sin(a), 0)); p.tube([o * .35 + Z * .28, o * .75 + Z * .1, o * p.rnd(1.0, 1.25) - Z * .05], [.15, .09, 0], 3, BWD)
    for x, y, h in ((-.12, .05, .26), (.1, -.12, .16), (.16, .14, .34)): candle(p, x, y, .57, h, .05, light=.4)
def log_fallen():
    """antebraço de pedra tombado"""
    p = Prop('log_fallen', ash=.45, ao=.7, grad=(.7, 1.15)); C = mul(STONE, 1.5)
    with p.at((.35, 0, .42), rot=(pi / 2 - .1, 0, pi / 2)): 
        with p.at((0, 0, 0), yaw=pi): hand(p, 2.7, curl=(.5, .26, .22, .30, .40), spread=.15, side=1, col=C, tip=mul(BONE, .8), det=1, n=5, wrist=0)
    p.tube([(-2.6, .06, .42), (-1.9, 0, .44), (-.7, 0, .43), (.5, 0, .44)], [.50, .46, .40, .30], 8, C, jit=.05); p.face([(-2.6, .06 + cos(a) * .47, .42 + sin(a) * .47) for a in [-2 * pi * i / 8 for i in range(8)]], STONE_D)
    p.lathe([(.44, -.12), (.44, .12)], 8, GOLD, at=(-.45, 0, .43), rot=(0, pi / 2, 0), cap=False, moss=.3)


def shard(p, at, r, h, lean=(0, 0), n=5, col=OBS, vein=False, yaw=0., cut=.72):
    """lasca de obsidiana: prisma irregular, facetas claras, topo oblíquo"""
    with p.at(at, yaw):
        L = V((lean[0], lean[1], 0)); ph = p.rnd(0, 1); A = [V((cos(a) * r * p.rnd(.85, 1.15), sin(a) * r * p.rnd(.7, .95), -.25)) for i in range(n) for a in [ph + 2 * pi * i / n]]; M = [v * p.rnd(.86, 1.0) + L * cut + Z * (h * cut * p.rnd(.72, 1.08) + .25) for v in A]; M = [V((L.x * cut + (v.x - L.x * cut) * .82, L.y * cut + (v.y - L.y * cut) * .82, v.z)) for v in M]; T = L + Z * h
        for i in range(n):
            j = (i + 1) % n; k = p.rnd(.8, 1.35); p.face([A[i], A[j], M[j], M[i]], mul(col, k), [.8, .8, 1.35, 1.35], moss=.3); p.face([M[i], M[j], T], mul(STONE, p.rnd(.65, 1.05)), [.8, .8, 1.5], moss=.3)
            if vein and i in vein: a0 = (A[i] * .55 + A[j] * .45); b0 = M[i] * .4 + M[j] * .6; nrm = (A[j] - A[i]).cross(M[i] - A[i]).normalized() * .02; u = (A[j] - A[i]).normalized() * r * .07; m = a0.lerp(b0, .5) + u * 2; p.face([a0 - u * .3 + nrm, a0 + u * .7 + nrm, m + u + nrm, m - u + nrm], [G_AMB, G_AMB, G_GOLD, G_GOLD], glow=True); p.face([m - u + nrm, m + u + nrm, b0 + nrm], [G_GOLD, G_GOLD, G_PALE], glow=True); p.light(m + nrm * 30, G_GOLD, .6)
    return


def rock_a(): p = Prop('rock_a', ash=.4, ao=.5, grad=(.8, 1.2)); shard(p, (0, 0, 0), .52, .95, (.18, -.1)); shard(p, (.42, .12, 0), .33, .55, (.22, .1)); shard(p, (-.40, -.15, 0), .30, .42, (-.2, -.08), 4)
def rock_b(): p = Prop('rock_b', ash=.4, ao=.8, grad=(.8, 1.2)); shard(p, (.05, .1, 0), .85, 1.75, (.35, 0), 6); shard(p, (-.70, -.1, 0), .55, 1.1, (-.35, -.1)); shard(p, (.72, -.35, 0), .45, .72, (.3, -.2)); shard(p, (0, -.75, 0), .36, .5, (0, -.2), 4)
def rock_c(): p = Prop('rock_c', ash=.4, ao=1.2, grad=(.8, 1.2), spill=.8); shard(p, (.1, .2, 0), 1.25, 2.9, (.5, 0), 6, vein=(3, 4, 5)); shard(p, (-1.1, 0, 0), .8, 1.9, (-.6, -.1), vein=(3,)); shard(p, (1.15, -.35, 0), .68, 1.25, (.5, -.25)); shard(p, (-.1, -1.05, 0), .55, .85, (-.1, -.35)); shard(p, (-.5, .95, 0), .6, 1.1, (-.2, .4))
def rock_spire(): p = Prop('rock_spire', ash=.35, ao=1.2, grad=(.75, 1.25)); shard(p, (0, 0, 0), .85, 5.2, (.55, .1), 6, cut=.62); shard(p, (-.6, -.2, 0), .55, 3.2, (-.45, -.1), cut=.62); shard(p, (.62, -.32, 0), .46, 2.0, (.5, -.25)); shard(p, (.1, .62, 0), .42, 1.5, (.1, .4), 4)


def bramble(p, n, R, H, col=THN, thorns_=2, tip=(.62, .10, .09), roots=.2):
    for i in range(n):
        a = 2 * pi * i / n + p.rnd(-.25, .25); o = V((cos(a), sin(a), 0)); h = H * p.rnd(.7, 1.1); r = R * p.rnd(.75, 1.05); s = V((-sin(a), cos(a), 0)) * p.rnd(-.25, .25); b = o * roots * p.rnd(.2, 1)
        P = [b, b + o * r * .35 + Z * h * .72 + s * .5, b + o * r * .78 + Z * h * .92 + s, b + o * r + Z * h * p.rnd(.35, .6) + s * 1.5]; p.tube(P, [.045, .035, .024, 0], 3, colfn=lambda t: mixc(col, mul(col, 1.7), t), up=.0)
        for j in range(thorns_):
            q = P[1].lerp(P[2], (j + .4) / thorns_) if j < 2 else P[2].lerp(P[3], .4); d = (P[2] - P[1]).normalized(); u = (Z * p.rnd(.4, 1) + s * 3 * (1 if j % 2 else -1) + o * .3).normalized(); L = .26 * H * p.rnd(.7, 1.2); p.face([q - d * .045, q + d * .045, q + u * L + d * .05], [col, col, tip], two=True, moss=0)


def bush_a(): p = Prop('bush_a', ao=.35, grad=(.85, 1.25), ao_k=.4); bramble(p, 8, .78, 1.05, thorns_=2)
def bush_b():
    p = Prop('bush_b', ao=.35, grad=(.85, 1.25), ao_k=.4); bramble(p, 7, .9, 1.25, thorns_=2)
    for i in range(4): a = i * 1.7 + .5; r = p.rnd(.35, .65); p.lathe([(0, -.06), (.06, .02), (0, .13)], 4, CRIM, at=(cos(a) * r, sin(a) * r, p.rnd(.8, 1.05)), moss=0)
def fern():
    """samambaia de cinza: frondes pálidas recurvas"""
    p = Prop('fern', ao=.3, grad=(.75, 1.2), ao_k=.3)
    for i in range(7):
        a = 2 * pi * i / 7 + p.rnd(-.2, .2); o = V((cos(a), sin(a), 0)); s = V((-sin(a), cos(a), 0)); L = p.rnd(.5, .66); h = p.rnd(.42, .66); P = [o * .04, o * L * .5 + Z * h, o * L + Z * h * .55]; c0, c1 = (.10, .085, .09), (.19, .165, .168); w = .065
        p.face([P[0], P[1] + s * w, P[1] - s * w], [c0, c1, c1], two=True, up=.75, moss=0); p.face([P[1] - s * w, P[1] + s * w, P[2]], [c1, c1, mul(c1, 1.25)], two=True, up=.75, moss=0)
def reed():
    """juncos-alfinete com cabeça de osso"""
    p = Prop('reed', ao=.2, grad=(.8, 1.15), ao_k=.2)
    for i in range(5): a = i * 1.257 + .3; b = V((cos(a) * .16, sin(a) * .16, 0)); h = p.rnd(1.05, 1.65); t = b * p.rnd(1.6, 2.6) + Z * h; p.blade(b, t, .05, (.15, .135, .145), (.46, .40, .38), up=.7, side=(-sin(a), cos(a), 0)); 
    for i in (0, 2): a = i * 1.257 + .3; t = V((cos(a) * .30, sin(a) * .30, 1.15 + i * .1)); s = V((-sin(a), cos(a), 0)) * .045; p.face([t - Z * .12, t + s, t + Z * .16, t - s], mul(BONE, .85), two=True, moss=0)


def mushroom_glow_a():
    """tufo de velas derretidas, altas"""
    p = Prop('mushroom_glow_a', ao=.35, grad=(.85, 1.1), spill=.7, ao_k=.45); p.lathe([(.52, -.02), (.40, .09), (.18, .2), (0, .24)], 7, mul(BONE, .72), jit=.04, moss=0)
    for i, (x, y, h, r) in enumerate(((0, .04, .92, .075), (-.19, -.04, .62, .065), (.18, -.08, .70, .06), (.06, -.24, .40, .06), (-.12, .22, .50, .055), (.32, .14, .32, .05), (-.36, -.14, .26, .05))): candle(p, x, y, .05, h, r, fl=1.1)
    p.light((0, -.3, .9), G_GOLD, .7); p.light((0, .35, .8), G_GOLD, .5)
def mushroom_glow_b():
    """crânio-castiçal"""
    p = Prop('mushroom_glow_b', ao=.35, grad=(.8, 1.12), spill=.8, ao_k=.45); c = mul(BONE, .95); p.rock(.25, .30, .20, (0, .04, .10), c, n=16, jit=.04, sink=.0, moss=0); p.box(.19, .16, .17, (0, -.15, .0), mul(c, .85), taper=(1.35, 1.3), jit=.01, moss=0)
    for s in (-1, 1): p.face([(s * .035, -.285, .27), (s * .13, -.275, .24), (s * .15, -.235, .33), (s * .06, -.27, .35)][::s], G_AMB, glow=True)
    for x, y, z, h, r in ((0, .06, .46, .30, .065), (-.14, .08, .38, .18, .05), (.15, .02, .36, .22, .05), (-.36, -.12, 0, .24, .05), (.38, .06, 0, .32, .055), (.28, -.24, 0, .14, .045)): candle(p, x, y, z, h, r)
    p.light((0, -.4, .7), G_GOLD, .7); p.light((0, .4, .7), G_GOLD, .4)


def grass_tuft():
    p = Prop('grass_tuft', ao=.1, grad=(.9, 1.1), ao_k=.1)
    for i in range(6): a = i * 2.4; r = .05 + .025 * i; b = V((cos(a) * r, sin(a) * r, 0)); h = p.rnd(.34, .62); t = b * 1.0 + V((cos(a) * .18, sin(a) * .18, h)); p.blade(b, t, .055, (.10, .085, .095), (.31, .26, .255) if i % 3 else (.52, .16, .14), up=.85, side=(-sin(a), cos(a), 0))
def flower_ash():
    p = Prop('flower_ash', ao=.1, grad=(1, 1), ao_k=.1); C = V((.03, 0, .5)); p.blade((0, 0, 0), C, .03, (.16, .14, .15), (.34, .3, .3), up=.6)
    for i in range(5): a = i * 1.257; o = V((cos(a), sin(a), 0)); s = V((-sin(a), cos(a), 0)); p.face([C, C + o * .12 + s * .05 + Z * .05, C + o * .2 - Z * .02, C + o * .12 - s * .05 + Z * .05], [mul(BONE, .6), BONE, mul(BONE, 1.1), BONE], two=True, up=.7, moss=0)
    p.face([C + V((cos(a) * .035, sin(a) * .035, .05)) for a in (0, 2.09, 4.19)], G_GOLD, glow=True)
def flower_blood():
    """lírio-aranha vermelho: 5 pétalas recurvas + estames (<=40 tris). instanciado aos milhares"""
    p = Prop('flower_blood', ao=.1, grad=(1, 1), ao_k=.0, jit=.03, gain=1.0); C = V((0, 0, .60))
    p.face([(-.014, 0, 0), (.014, 0, 0), C], [(.16, .10, .10), (.16, .10, .10), (.30, .08, .08)], two=True, up=.7, moss=0)
    for i in range(6):
        a = i * pi / 3 + .2; o = V((cos(a), sin(a), 0)); s = V((-sin(a), cos(a), 0)) * .034; m = C + o * .15 + Z * .13; T = C + o * .27 - Z * .03
        p.face([C, m - s, m + s], [(.55, .01, .02), (1., .10, .09), (1., .10, .09)], glow=True); p.face([m - s, T, m + s], [(1., .10, .09), (.86, .02, .04), (1., .10, .09)], glow=True); p.face([m + s, m - s, C], [(.80, .04, .05), (.80, .04, .05), (.40, .01, .02)], glow=True)
    for i in range(6): a = i * pi / 3 + .72; o = V((cos(a), sin(a), 0)); s = V((-sin(a), cos(a), 0)) * .007; p.face([C + s, C + o * .19 + Z * .20 - s, C + o * .27 + Z * .33], [(.80, .04, .05), (1., .16, .10), (1., .66, .30)], glow=True, two=True)


def sapling(p): pass
def tree_sapling():
    """mão-muda: um braço fino de osso que brota"""
    p = Prop('tree_sapling', ash=.05, ao=.5, grad=(.65, 1.12)); p.tube([(0, 0, -.1), (.05, .03, .8), (-.04, 0, 1.6), (.02, 0, 2.3)], [.11, .065, .075, .05], 5, jit=.08, colfn=lambda t: mixc(BWD, BW, t))
    with p.at((.02, 0, 2.25), rot=(-.05, .1, .3)): hand(p, 1.0, curl=(.3, .16, .1, .14, .2), spread=.2, col=BW, tip=BONE, det=1, n=4, wrist=0)
    finger(p, (-.03, 0, 1.5), (-.8, .2, .7), .8, .04, BW, 3, joints=2)


# ------------------------------------------------------------------ pedra, túmulos
def grave_base(p, w=1.0, d=.6): p.box(w, d, .16, col=mul(BONE_D, .75), ch=.04, jit=.015)
def gravestone_a():
    """lápide ogival com halo e figura velada em relevo"""
    p = Prop('gravestone_a', ash=.3, ao=.4, grad=(.72, 1.12)); grave_base(p)
    with p.at((0, .04, .14), rot=(-.05, .03, 0)):
        O = [(-.38, 0), (.38, 0), (.38, .72), (.20, 1.06), (0, 1.30), (-.20, 1.06), (-.38, .72)]; f = [(x, -.09, z) for x, z in O]; b = [(x, .09, z) for x, z in O]; p.convex([f, b] + [[f[i], f[(i + 1) % 7], b[(i + 1) % 7], b[i]] for i in range(1, 7)], mul(BONE_D, 1.0), (0, 0, .6))
        ring(p, (0, -.105, .80), .17, .21, 9, GOLD, two=False); p.convex([[(s * .13, -.10, .08), (0, -.18, .08), (0, -.17, .60), (s * .10, -.10, .56)] for s in (1, -1)] + [[(s * .10, -.10, .56), (0, -.17, .60), (0, -.11, .92)] for s in (1, -1)], mul(BONE, .95), (0, 0, .5), moss=0)
def gravestone_b():
    """lápide com olho aberto"""
    p = Prop('gravestone_b', ash=.3, ao=.4, grad=(.72, 1.12), spill=.7); grave_base(p)
    with p.at((0, .04, .14), rot=(.04, -.08, 0)):
        O = [(-.34, 0), (.34, 0), (.42, .80), (.28, 1.10), (.10, 1.18), (0, 1.42), (-.10, 1.18), (-.28, 1.10), (-.42, .80)]; f = [(x, -.09, z) for x, z in O]; b = [(x, .09, z) for x, z in O]; p.convex([f, b] + [[f[i], f[(i + 1) % 9], b[(i + 1) % 9], b[i]] for i in range(1, 9)], BONE_D, (0, 0, .6))
        eye(p, (0, -.10, .68), .50, lash=5, tear=.7, light=.5)
def gravestone_c():
    """tampa de caixão erguida, máscara de osso no alto"""
    p = Prop('gravestone_c', ash=.3, ao=.4, grad=(.72, 1.12)); grave_base(p)
    with p.at((0, .06, .12), rot=(-.08, .06, .05)):
        O = [(-.22, 0), (.22, 0), (.40, .85), (.24, 1.28), (-.24, 1.28), (-.40, .85)]; f = [(x, -.08, z) for x, z in O]; b = [(x, .08, z) for x, z in O]; p.convex([f, b] + [[f[i], f[(i + 1) % 6], b[(i + 1) % 6], b[i]] for i in range(1, 6)], mul(STONE_L, 1.0), (0, 0, .6)); p.lathe([(0, -.23), (.12, -.10), (.13, .08), (0, .20)], 6, BONE, at=(0, -.09, .96), sy=.6, moss=0); p.box(.05, .03, .62, (0, -.095, .08), GOLD, moss=.2); ring(p, (0, -.10, .94), .19, .235, 9, GOLD, two=False)
def grave_cross():
    p = Prop('grave_cross', ash=.25, ao=.4, grad=(.72, 1.15)); grave_base(p, .8, .55)
    with p.at((0, .02, .12), rot=(0, .06, 0)): p.box(.15, .13, 1.75, col=BONE_D, taper=.7, top=False); p.lathe([(0, 0), (.09, .06), (0, .28)], 4, GOLD, at=(0, 0, 1.74), cap=False, moss=0); [p.lathe([(.075, 0), (.055, .36), (0, .50)], 4, BONE_D, at=(0, 0, 1.22), rot=(0, s * pi / 2, 0), cap=False) for s in (-1, 1)]; ring(p, (0, 0, 1.22), .27, .33, 12, GOLD, th=.06)
def rune_stone():
    p = Prop('rune_stone', ash=.3, ao=.6, grad=(.8, 1.2), spill=.8); shard(p, (0, 0, 0), .55, 2.2, (.1, 0), 5, vein=(3, 4)); shard(p, (.5, -.1, 0), .28, .8, (.15, -.05), 4)


def crypt():
    """mausoléu de osso: frontão-agulha, dois guardiões velados, porta com luz, sol negro"""
    p = Prop('crypt', ash=.35, ao=1.4, grad=(.72, 1.14), spill=.95); C = mul(BONE_D, .82); W, D, H = 4.2, 5.0, 3.7
    p.box(5.3, 6.3, .22, (0, 0, 0), mul(C, .8), ch=.06, jit=.02); p.box(4.9, 5.8, .22, (0, 0, .2), C, ch=.06, jit=.02)
    with p.at((0, .15, .4)):
        for k in range(4):
            w, d = (W, D / 2) if k % 2 == 0 else (D, W / 2)
            with p.at((0, 0, 0), yaw=k * pi / 2):
                with p.at((0, -d, 0)): p.bricks(w, 0, H, 3, 1.4 if k == 0 else 1.8, C, var=.1); p.box(w + .3, .3, .22, (0, -.02, H - .1), mul(C, 1.2), bottom=True, ch=.05); p.face([(-w / 2 - .1, -.18, H - .02), (w / 2 + .1, -.18, H - .02), (w / 2 + .1, -.18, H + .05), (-w / 2 - .1, -.18, H + .05)], GOLD, moss=0)
                if k % 2:
                    with p.at((0, -d, 0)):
                        for x in (-1.3, 1.3): lancet(p, .62, 2.2, (x, 0, .8), cols=1, rows=2, seg=1, lk=.9, side=False, blood=.5)
        steep = 7.0
        for s in (1, -1):
            f = lambda u, t, s=s: V((s * (W / 2 + .3) * (1 - t), lerp(-D / 2 - .1, D / 2 + .1, u if s > 0 else 1 - u), lerp(H - .05, steep, t - .18 * t * (1 - t)))); p.tiles(f, 4, 4, mul(STONE, 1.05), lift=.06, var=.12, ucol=OBS)
        for y in (-1, 1): f = [(-W / 2 - .15, y * D / 2, H), (W / 2 + .15, y * D / 2, H), (0, y * D / 2, steep + .15)]; p.face(f if y < 0 else f[::-1], mul(C, 1.05), [.85, .85, 1.3][::y * -1 or 1])
        for s in (-1, 1): p.beam((s * (W / 2 + .3), -D / 2 - .1, H - .05), (0, -D / 2 - .1, steep + .25), .2, .3, mul(C, 1.35), ref=(0, 1, 0), bottom=False, top=False); crockets_(p, (s * 2.4, -D / 2 - .1, H + .1), (s * .15, -D / 2 - .1, steep + .2), 5, .18, s)
        with p.at((0, -D / 2, 0)):
            arch_band(p, 1.5, 3.0, .5, .28, y=-.12, n=6, col=mul(C, 1.35), seg_var=.05); arch_band(p, 1.44, 2.96, .1, .08, y=-.40, n=6, col=GOLD, seg_var=.04, inner=False)
            top, zs = ogive(1.5, 3.0); P = [(-.75, 0), (.75, 0), (.75, zs), (.4, top(.4)), (0, 3.0), (-.4, top(.4)), (-.75, zs)]; p.face([(x, -.03, z) for x, z in P], [G_PALE, G_PALE, G_GOLD, G_AMB, G_AMB, G_AMB, G_GOLD], glow=True)
            for i in range(5): x = -.5 + i * .25; p.face([(x - .025, -.10, 0), (x + .025, -.10, 0), (x + .025, -.10, top(x)), (x - .025, -.10, top(x))], IRON, moss=0)
            p.face([(-.75, -.105, 1.1), (.75, -.105, 1.1), (.75, -.105, 1.16), (-.75, -.105, 1.16)], GOLD_D, moss=0); p.light((0, -1.1, .9), G_GOLD, 2.6, R=6); eclipse(p, (0, -.16, 4.9), .52, 12, 12, .55, two=False); p.light((0, -.9, 4.9), G_GOLD, .7)
            for s in (-1, 1): p.box(.8, .7, .55, (s * 1.55, -.42, -.02), mul(C, 1.1), ch=.05); figure(p, 2.7, (s * 1.55, -.40, .52), robe=mul(BONE, .72), n=7)
        p.lathe([(.14, 0), (.05, .3), (0, 1.3)], 4, GOLD, at=(0, -D / 2 - .1, steep + .2), cap=False, moss=0)
        for sx in (-1, 1):
            for sy in (-1, 1): pinnacle(p, (sx * (W / 2 + .05), sy * (D / 2 - .1), 0), .5, 5.6, mul(C, 1.05), shaft=.70, gab=sy < 0, crock=0)
    for x, y in ((-1.0, -2.95), (-.85, -2.75), (1.05, -2.9), (.8, -2.98)): candle(p, x, y, .42, p.rnd(.15, .4), .06, light=.3)


def crockets_(p, a, b, n, s, sg):
    a, b = V(a), V(b); d = (b - a).normalized(); o = V((sg * .85, 0, .5))
    for i in range(n): q = a.lerp(b, (i + .5) / n); p.face([q - d * s * .6, q + o * s * 1.5 + d * s * .7, q + d * s * .6], [GOLD_D, GOLD, GOLD_D], two=True, moss=0)


def pillar(p, h, r=.42, broken=False, col=None):
    """feixe de colunetas góticas"""
    C = col or mul(BONE_D, .85); p.box(1.25, 1.25, .25, col=mul(C, .85), ch=.06, jit=.02); p.lathe([(.62, .23), (.60, .42), (.46, .56)], 8, C, phase=pi / 8, cap=False)
    n = 12; tz = lambda a: h + (.55 * sin(a * 2 + 1) + .3 * sin(a * 5)) * (1 if broken else 0); R = [[V((cos(a) * r * (1.12 if i % 2 else .86) * k, sin(a) * r * (1.12 if i % 2 else .86) * k, z if z is not None else tz(a))) for i in range(n) for a in [2 * pi * i / n]] for k, z in ((1.05, .5), (.95, h * .5), (.93, None))]
    for A, B in zip(R, R[1:]):
        for i in range(n): j = (i + 1) % n; p.face([A[i], A[j], B[j], B[i]], mul(C, 1.08 if i % 2 else .92))
    if broken:
        c = V((0, 0, h - .25)); [p.face([R[2][i], R[2][(i + 1) % n], c], mul(C, .7)) for i in range(n)]
    return C
def ruin_pillar():
    p = Prop('ruin_pillar', ash=.35, ao=.9, grad=(.72, 1.15)); C = pillar(p, 4.3); p.lathe([(.42, 4.25), (.66, 4.62), (.70, 4.80)], 8, mul(C, 1.15), phase=pi / 8); p.lathe([(.45, 4.16), (.45, 4.26)], 8, GOLD, phase=pi / 8, cap=False, moss=0)
    for a, l in ((0, 1.0), (pi, .55), (pi / 2, .4)): o = V((cos(a), sin(a), 0)); p.beam(o * .3 + Z * 4.7, o * (.3 + l * .8) + Z * (4.8 + l), .26, .3, C, ref=(-sin(a), cos(a), 0), jit=.04)
def ruin_pillar_broken():
    p = Prop('ruin_pillar_broken', ash=.35, ao=.8, grad=(.72, 1.15)); C = pillar(p, 2.0, broken=True); p.rock(.34, .28, .24, (.85, -.45, 0), C, n=9, floor=0)
    for x, y, h in ((.1, -.08, .3), (-.12, .1, .2)): candle(p, x, y, 1.72, h, .06, light=.4)
def ruin_arch():
    """arco ogival rompido por onde se vê o nada: um lado mais alto, rendilhado pendente"""
    p = Prop('ruin_arch', ash=.35, ao=1., grad=(.72, 1.15), spill=.8); C = mul(BONE_D, .88)
    for s in (-1, 1): p.box(1.3, 1.25, .3, (s * 2.12, 0, 0), mul(C, .85), ch=.07, jit=.02)
    arch_band(p, 3.4, 5.3, .8, .62, n=10, col=C); arch_band(p, 3.42, 5.3, .92, .12, n=10, col=GOLD, seg_var=.05, inner=False)
    for s, h in ((-1, 7.0), (1, 5.2)): pinnacle(p, (s * 2.45, 0, 0), .78, h, C, shaft=.6 if s < 0 else .72, crock=1)
    crockets_(p, (-2.1, 0, 4.4), (-.2, 0, 6.1), 4, .24, -1); crockets_(p, (2.1, 0, 4.4), (.2, 0, 6.1), 4, .24, 1); eclipse(p, (0, 0, 6.85), .5, 12, 12, .5); chain(p, (0, 0, 5.2), (0, 0, 3.75), .24, .06, GOLD_D); eye(p, (0, 0, 3.4), .72, lash=5, tear=.6, light=.8)
    with p.at((0, .02, 3.4), yaw=pi): eye(p, (0, 0, 0), .72, lash=0, light=.6)
def ruin_wall():
    """pedaço de claustro: três janelas ogivais vazias, topo ruído"""
    p = Prop('ruin_wall', ash=.35, ao=.8, grad=(.72, 1.15), spill=.8); C = mul(BONE_D, .85); p.box(6, .85, .75, col=C, jit=.03, ch=.08)
    for i, (x, h) in enumerate(((-2, 2.5), (0, 2.6), (2, 2.3))):
        with p.at((x, 0, .7)): 
            if i < 2: arch_band(p, 1.35, h - .75, .55, .30, n=6, col=mul(C, 1.12), seg_var=.08)
            else: p.box(.5, .55, 1.5, (-.85, 0, 0), C, jit=.06, taper=.85); p.box(.45, .5, .55, (.78, 0, 0), C, jit=.07, taper=.7)
    for x, h in ((-2.85, 2.9), (-1, 2.7)): pinnacle(p, (x, 0, .7), .42, h, C, shaft=.5, crock=0)
    p.rock(.5, .4, .34, (2.4, -.85, 0), C, n=10, floor=0); p.rock(.32, .3, .25, (1.7, -.75, 0), mul(C, 1.1), n=8, floor=0)
    for x, h in ((-2.2, .4), (-1.9, .25), (-1.72, .5), (.15, .3)): candle(p, x, -.05, .74, h, .06, light=.4)


def fence_broken():
    """cerca de costelas e lanças tortas"""
    p = Prop('fence_broken', ash=.2, ao=.4, grad=(.72, 1.2))
    for i in range(8):
        x = -1.85 + i * .53; b = i in (3, 6); h = p.rnd(1.15, 1.55) * (.5 if b else 1); t = p.rnd(-.15, .15); c = mul(BW, .85) if i % 2 else IRON_L; p.tube([(x, 0, -.1), (x + t * .4, -.07, h * .55), (x + t, .05, h)], [.05, .045, .035 if b else .03], 4, c, jit=.05, cap=b)
        if not b: p.lathe([(0, -.06), (.07, .06), (0, .34)], 4, GOLD_D if i % 2 else c, at=(x + t, .05, h), sy=.5, moss=0)
    p.beam((-2, 0, .48), (-.2, .02, .42), .05, col=IRON_L); p.beam((-.1, 0, .40), (2, .02, .52), .05, col=IRON_L); p.beam((-2, 0, 1.0), (-.6, .02, .92), .05, col=IRON_L); p.beam((.4, 0, .85), (2, .02, 1.0), .05, col=IRON_L)


def web_cluster():
    """teia de fios de ouro entre dois galhos-dedo"""
    p = Prop('web_cluster', ao=.6, grad=(.68, 1.15), spill=.7)
    A = [V((-1.75, .1, -.2)), V((-1.95, 0, 1.2)), V((-1.65, -.05, 2.4)), V((-.95, 0, 3.3))]; B = [V((1.7, -.1, -.2)), V((1.95, 0, 1.0)), V((1.75, .05, 2.2)), V((1.15, 0, 3.05))]
    for P in (A, B): p.tube(P + [P[-1] + (P[-1] - P[-2]) * .5], [.20, .13, .12, .07, 0], 5, jit=.08, colfn=lambda t: mixc(BWD, BW, t))
    finger(p, A[1], (.2, -.3, 1), .9, .06, BW, 3, joints=2); finger(p, B[2], (.6, .1, .8), .9, .06, BW, 3, joints=2)
    C = V((.05, -.02, 1.75)); E = [A[3], A[3].lerp(A[2], .6), A[1].lerp(A[2], .5), A[1] - Z * .3, V((-.9, 0, .15)), V((.7, 0, .12)), B[1] - Z * .2, B[1].lerp(B[2], .6), B[2].lerp(B[3], .4), B[3], V((.1, 0, 3.05))]; n = len(E); g0, g1 = (1., .72, .30), (.62, .34, .08)
    def th(a, b, w, c0, c1): d = (b - a).normalized(); s = V((-d.z, 0, d.x)) * w; p.face([a - s, b - s, b + s, a + s], [c0, c1, c1, c0], glow=True, two=True)
    for e in E: th(C, e, .012, g0, g1)
    for k in (.16, .32, .50, .70, .88):
        for i in range(n):
            if (i * 7 + int(k * 50)) % 9 == 0: continue
            a, b = C.lerp(E[i], k), C.lerp(E[(i + 1) % n], k); m = (a + b) / 2; m = m.lerp(C, .10); th(a, m, .008, g0, g0); th(m, b, .008, g0, g0)
    for i in range(5): q = C.lerp(E[(i * 2) % n], .5 if i % 2 else .7); p.lathe([(0, -.09), (.028, -.045), (0, .02)], 3, G_BLOOD if i % 2 else G_PALE, at=q, glow=True)
    p.light(C + V((0, -.6, 0)), G_GOLD, .7)
def cocoon():
    """casulo pálido de onde escapa uma mão"""
    p = Prop('cocoon', ao=.5, grad=(.72, 1.1), spill=.8); n = 8; pr = [(.12, 0), (.32, .22), (.42, .62), (.36, 1.08), (.20, 1.45), (.07, 1.72)]; R = [[V((cos(a) * r * (1 + .07 * (1 if (i + j) % 2 else -1)), sin(a) * r * (1 + .07 * (1 if (i + j) % 2 else -1)), z)) for i in range(n) for a in [2 * pi * i / n + j * .35]] for j, (r, z) in enumerate(pr)]
    for j, (A, B) in enumerate(zip(R, R[1:])):
        for i in range(n): k = (i + 1) % n; c = mul(BONE, .95 if (i + j) % 2 else .80); p.face([A[i], A[k], B[k]], c, moss=0); p.face([A[i], B[k], B[i]], mul(c, .92), moss=0)
    p.lathe([(.09, 1.68), (.03, 1.95), (0, 2.1)], 5, BONE, cap=False, moss=0)
    p.face([(-.05, -.425, .50), (.05, -.42, .46), (.10, -.375, .86), (.03, -.345, 1.12), (-.04, -.375, .90)], [G_BLOOD, G_BLOOD, G_BLD2, G_BLOOD, G_BLD2], glow=True); p.light((0, -.8, .8), G_BLOOD, .5)
    with p.at((.02, -.33, .82), rot=(1.15, .1, .15)): hand(p, .62, curl=(.4, .3, .2, .28, .4), spread=.18, col=mul(BONE, 1.0), tip=mul(BONE_D, .8), det=1, n=4, wrist=.1)
    for a in (.8, 2.6, 4.4): p.tube([(cos(a) * .3, sin(a) * .3, .3), (cos(a) * .55, sin(a) * .55, .08), (cos(a) * .85, sin(a) * .85, 0)], [.03, .02, .012], 3, GOLD_D, moss=0)
def bone_pile():
    p = Prop('bone_pile', ash=.05, ao=.35, grad=(.72, 1.12), moss=0); C = mul(BONE, .88)
    for i in range(8): a = i * 2.4; r = .28 + .05 * i; x, y = cos(a) * r * .8, sin(a) * r * .8; d = V((cos(a * 1.7), sin(a * 1.7), p.rnd(-.05, .35))) * p.rnd(.2, .34); c = V((x, y, .08 + .05 * (i % 3))); p.tube([c - d, c - d * .75, c + d * .75, c + d], [.055, .028, .028, .06], 4, mul(C, p.rnd(.8, 1.08)), cap=True)
    for x, y, z, yw, s in ((0, -.08, .20, .2, 1), (-.32, .16, .12, 2.2, .85), (.30, .22, .10, -1.2, .8)):
        with p.at((x, y, z), yaw=yw, sc=s):
            p.rock(.15, .18, .14, (0, .03, 0), C, n=12, jit=.03, sink=.5); p.box(.15, .10, .11, (0, -.12, -.10), mul(C, .9), taper=1.25)
            for u in (-1, 1): p.face([(u * .015, -.168, .035), (u * .08, -.162, .025), (u * .09, -.140, .085), (u * .03, -.158, .095)][::u], (.05, .035, .04), moss=0)


def lantern_post():
    """gancho de osso com gaiola e vela; braço em +X"""
    p = Prop('lantern_post', ash=.2, ao=.6, grad=(.72, 1.2), spill=.95); p.tube([(0, 0, -.15), (-.06, .02, 1.1), (-.03, 0, 2.3), (.10, 0, 3.05), (.42, 0, 3.32), (.68, 0, 3.10)], [.11, .075, .07, .055, .045, .02], 5, jit=.08, colfn=lambda t: mixc(BWD, BW, t)); 
    for i in range(3): a = i * 2.09 + .5; p.tube([(0, 0, .3), (cos(a) * .3, sin(a) * .3, .1), (cos(a) * .5, sin(a) * .5, -.05)], [.06, .045, 0], 3, BWD)
    cage(p, (.66, 0, 1.98), .26, .72); chain(p, (.66, 0, 2.86), (.66, 0, 3.10), .12, .035, IRON_L)
def cage(p, at, r, h, n=6, fl=1.5):
    """gaiola de ferro e ouro com vela acesa dentro"""
    with p.at(at):
        p.lathe([(r * .3, -.12 * h), (r * 1.08, 0), (r * 1.08, .06 * h)], n, IRON_L, bot=True); 
        for i in range(n): a = 2 * pi * i / n; o = V((cos(a), sin(a), 0)); p.tube([o * r, o * r * 1.12 + Z * h * .45, o * r * .85 + Z * h * .82, o * r * .15 + Z * h * 1.08], [.04 * r + .008] * 4, 3, IRON_L, moss=0)
        p.lathe([(r * 1.17, h * .42), (r * 1.17, h * .47)], n, GOLD, cap=False, moss=0); p.lathe([(r * .35, h * 1.02), (r * .12, h * 1.12), (0, h * 1.3)], 4, GOLD, bot=True, moss=0); candle(p, 0, 0, .05 * h, h * .30, r * .28, fl=fl); p.light((0, 0, h * .55), G_GOLD, 1.0)
        for a in (0, 2.1, 4.2): p.light((cos(a) * r * 1.8, sin(a) * r * 1.8, h * .5), G_GOLD, .4)


def tent():
    """tenda negra de peregrino com barra de ouro"""
    p = Prop('tent', ash=.15, ao=1., grad=(.8, 1.2), spill=.9); C = (.27, .245, .255); L, W, H = 1.9, 1.7, 2.75
    for y in (-L, L):
        for s in (-1, 1): p.tube([(s * W * 1.02, y, -.05), (-s * .16, y, H + .42)], [.055, .035], 4, WOOD_L)
    p.beam((0, -L - .15, H), (0, L + .15, H), .07, col=WOOD_L); n = 4
    for s in (-1, 1):
        for i in range(n):
            y0, y1 = lerp(-L, L, i / n), lerp(-L, L, (i + 1) / n); sg = lambda y: .14 * sin(pi * (y + L) / (2 * L)); a, b = V((s * W, y0, .04)), V((s * W, y1, .04)); m0, m1 = V((s * (W * .47 - sg(y0)), y0, H * .5)), V((s * (W * .47 - sg(y1)), y1, H * .5)); t0, t1 = V((0, y0, H + .05 - sg(y0) * .6)), V((0, y1, H + .05 - sg(y1) * .6)); c = mul(C, 1.1 if i % 2 else .92)
            for f, k in (([a, b, m1, m0], [.8, .8, 1, 1]), ([m0, m1, t1, t0], [1, 1, 1.25, 1.25])): f = f if s > 0 else f[::-1]; p.face(f, c, k); p.face([v - V((s * .02, 0, .02)) for v in f[::-1]], mul(CRIM_D, .8), moss=0)
            e = [a, b, b + V((-s * .10, 0, .16)), a + V((-s * .10, 0, .16))]; o = V((s * .012, 0, .006)); e = [v + o for v in e]; p.face(e if s > 0 else e[::-1], GOLD_D, moss=0)
    for s in (-1, 1): f = [(0, -L + .02, H), (s * W * .98, -L + .02, .04), (s * W * .62, -L - .18, .04)]; p.face(f if s < 0 else f[::-1], C, two=True)
    p.face([(-W, L - .02, .04), (W, L - .02, .04), (0, L - .02, H)][::-1], mul(C, .9), two=True); p.box(1.0, 2.2, .12, (.1, .2, 0), CRIM_D, jit=.03); p.box(.7, .4, .14, (.1, 1.1, .1), BONE_D, jit=.03)
    candle(p, -.55, -1.2, 0, .3, .06, light=1.); candle(p, -.7, -1.0, 0, .18, .05); eclipse(p, (0, -L - .16, H + .62), .2, 8, 8, .6)
def campfire():
    p = Prop('campfire', ash=.15, ao=.5, grad=(.85, 1.1), spill=1.1)
    for i in range(9): a = i * 2 * pi / 9 + .1; p.rock(p.rnd(.15, .2), .15, .15, (cos(a) * .62, sin(a) * .62, 0), mul(STONE_L, p.rnd(.85, 1.1)), n=7, floor=0, yaw=a)
    p.lathe([(.52, .03), (.3, .10), (0, .13)], 8, None, cols=[[G_DEEP, G_DEEP, G_AMB, G_AMB], [G_AMB, G_AMB, G_PALE]], glow=True)
    for i in range(6): a = i * pi / 3 + .3; o = V((cos(a), sin(a), 0)); p.tube([o * .52 + Z * .05, o * .25 + Z * .26, o * .02 + Z * .52], [.06, .05, .045], 4, colfn=lambda t: mixc(mul(BONE, .75), (.12, .08, .08), t), cap=True)
    p.light((0, 0, .55), G_AMB, 2.4)
    for i in range(3): a = i * 2.1; p.light((cos(a) * .9, sin(a) * .9, .6), G_AMB, .6)
def signpost():
    """mãos de pedra que apontam"""
    p = Prop('signpost', ash=.2, ao=.4, grad=(.75, 1.15)); p.tube([(0, 0, -.1), (.03, 0, 1.2), (-.02, 0, 2.55)], [.10, .07, .055], 5, WOOD_L, jit=.06); p.lathe([(.12, 0), (.05, .08), (0, .42)], 4, GOLD, at=(-.02, 0, 2.5), moss=0)
    for z, s, t in ((2.05, 1, .06), (1.55, -1, -.08)):
        with p.at((0, -.06, z), rot=(0, s * (pi / 2 + t), 0)):
            with p.at((0, 0, .1), yaw=pi / 2 * s): hand(p, 1.05, curl=(.55, .02, .95, 1.0, 1.0), spread=.05, side=1, col=mul(BONE_D, 1.1), tip=BONE, det=1, n=4, wrist=.18)


# ------------------------------------------------------------------ raízes, espinhos, trono
def root_arch():
    """dois braços colossais que se erguem da terra e quase se tocam sobre a estrada (vão ~6.4 x 4.2)"""
    p = Prop('root_arch', ash=.3, ao=1.3, grad=(.66, 1.15), spill=.8); c0, c1 = BWD, mul(BW, .92)
    for s in (-1, 1):
        A = [V((s * 4.1, 0, -.4)), V((s * 4.05, 0, .8)), V((s * 3.9, -.05, 2.2)), V((s * 3.45, 0, 3.6)), V((s * 2.5, .05, 4.65))]; p.tube(A, [.92, .66, .50, .56, .33], 8, jit=.07, colfn=lambda t: mixc(c0, c1, t)); d = V((-s * .93, 0, .22)).normalized(); yaw = 0
        with p.at(A[-1] - d * .15, rot=(0, -s * 1.33, 0)):
            with p.at((0, 0, 0), yaw=s * pi / 2): hand(p, 2.95, curl=(.42, .06, .14, .24, .34), spread=.14, side=s, col=c1, tip=mul(BONE, 1.0), det=2, n=5, wrist=0, nail=GOLD)
        for i in range(4): a = i * pi / 2 + .6; o = V((cos(a), sin(a) * .8, 0)); b = V((s * 4.05, 0, 0)); p.tube([b + o * .5 + Z * .8, b + o * 1.0 + Z * .28, b + o * p.rnd(1.4, 1.75) - Z * .1], [.28, .17, 0], 4, c0, jit=.08)
        thorns(p, [V((s * 4.6, -.25, .2)), V((s * 4.35, -.55, 1.2)), V((s * 3.6, -.45, 2.0)), V((s * 3.9, .55, 2.9)), V((s * 3.3, .5, 3.9)), V((s * 2.7, -.35, 4.5))], .075, THN, 3, l=.3, tip=CRIM)
        p.lathe([(.52, -.10), (.50, .10)], 8, GOLD, at=A[3].lerp(A[4], .62), rot=(0, -s * .82, 0), cap=False, sx=.85, sy=.85, moss=0)
    p.lathe([(0, -.22), (.09, -.10), (0, .02)], 4, G_BLOOD, at=(0, 0, 4.72), glow=True) if False else None


def root_spike():
    """dedo colossal de 6 m rompendo o chão, unha de ouro"""
    p = Prop('root_spike', ash=.3, ao=1., grad=(.66, 1.15)); c0, c1 = BWD, mul(BW, .95)
    p.tube([(0, .1, -.4), (.0, .08, 1.0), (.05, .0, 2.1), (.06, -.02, 2.45), (.02, .05, 3.4), (-.02, -.05, 4.25), (-.05, -.12, 4.55), (-.10, -.42, 5.3), (-.12, -.75, 5.75), (-.13, -.98, 5.95)], [.78, .60, .58, .66, .47, .46, .50, .38, .26, 0], 8, jit=.05, colfn=lambda t: mixc(c0, c1, smooth(0, .5, t)))
    n = [V((-.36, -.32, 5.32)), V((.16, -.32, 5.32)), V((.10, -.75, 6.0)), V((-.12, -1.12, 6.38)), V((-.33, -.75, 6.0))]; p.face([v + V((0, .14, .08)) for v in n], GOLD, two=True, moss=0)
    for z, k in ((2.28, .70), (4.42, .54)): p.lathe([(k, -.05), (k, .05)], 8, mul(c1, 1.15), at=(.03, .02, z), cap=False)
    for i in range(6): a = i * pi / 3 + .4; o = V((cos(a), sin(a), 0)); p.rock(.34, .24, .28, o * .92, mul(STONE, 1.2), n=8, floor=0, yaw=a)
    thorns(p, [V((.7, -.3, 0)), V((.55, -.55, .9)), V((-.35, -.62, 1.6)), V((-.6, .35, 2.3)), V((.3, .62, 3.0)), V((.5, -.2, 3.5))], .06, THN, 3, l=.26, tip=CRIM)


def throne_roots():
    """trono colossal de mãos e espinhos sob um anel de eclipse de 15 m"""
    p = Prop('throne_roots', ash=.35, ao=2.2, grad=(.70, 1.18), spill=1.); C = mul(STONE, 1.05); H = mul(BW, .82)
    # estrado de três degraus e assento
    for i, (w, d, z) in enumerate(((9.4, 6.4, 0), (7.4, 5.2, .45), (5.4, 4.0, .9))): p.box(w, d, .46, (0, .3 + .2 * i, z), mul(C, .9 + .1 * i), ch=.1, jit=.05); p.face([(-w / 2 + .1, .3 + .2 * i - d / 2 - .012, z + .22), (w / 2 - .1, .3 + .2 * i - d / 2 - .012, z + .22), (w / 2 - .1, .3 + .2 * i - d / 2 - .012, z + .30), (-w / 2 + .1, .3 + .2 * i - d / 2 - .012, z + .30)], GOLD_D, moss=0)
    p.box(3.0, 2.2, 1.35, (0, .7, 1.35), C, jit=.03, ch=.1); drape(p, (-.9, -.43, 2.75), (.9, -.43, 2.75), 1.0, .0, CRIM, 4, .3); p.box(1.8, 2.0, .08, (0, .65, 2.68), CRIM, moss=0)
    for i in range(3): z = .46 + .45 * i; y = -2.92 + i * .82; p.face([(-.75, y - .03, z + .01), (.75, y - .03, z + .01), (.75, y + .85, z + .015), (-.75, y + .85, z + .015)], CRIM_D, moss=0)
    # encosto: agulhas ogivais
    for x, h in ((0, 9.2), (-1.0, 8.2), (1.0, 8.2), (-1.95, 6.8), (1.95, 6.8)): pinnacle(p, (x, 1.9, 1.3), .92, h, C, shaft=.55, crock=2, yaw=0)
    eye(p, (0, 1.36, 6.4), 2.2, 1.15, lash=9, tear=1.9, light=2.4)
    with p.at((0, 1.45, 2.8)): lancet(p, .9, 2.4, (0, -.10, 0), cols=1, rows=3, seg=2, blood=1., lk=1.4, sill=False)
    # mãos-braço do trono + mãos que se erguem dos lados
    for s in (-1, 1):
        with p.at((s * 1.95, .7, 2.0), rot=(1.18, 0, 0)): 
            with p.at((0, 0, 0), yaw=pi): hand(p, 2.6, curl=(.35, .42, .38, .42, .48), spread=.12, side=-s, col=H, tip=BONE, det=1, n=5, wrist=.25, nail=GOLD)
        for x, y, L, tl, cu in ((3.7, .5, 6.2, .20, .16), (5.9, .9, 4.2, .42, .26)):
            with p.at((s * x, y, 1.0 if x < 5 else .7), rot=(.10, s * tl, -s * .35)): hand(p, L, curl=(.4, cu, cu * .8, cu, cu * 1.5), spread=.13, side=-s, col=H, tip=BONE, det=2 if x < 5 else 1, n=6, wrist=.28, nail=GOLD)
        P = [V((s * 7.4, 1.5, -.2)), V((s * 6.6, 1.3, 2.4)), V((s * 5.0, 1.7, 3.6)), V((s * 3.6, 1.9, 5.2)), V((s * 4.4, 2.0, 7.0)), V((s * 3.2, 2.0, 8.8)), V((s * 1.4, 2.1, 9.8))]; thorns(p, P, .24, THN, 5, l=1.0, tip=CRIM); P = [V((s * 4.6, -2.0, -.1)), V((s * 5.2, -1.6, 1.3)), V((s * 4.2, -1.0, 2.0)), V((s * 2.8, -.6, 1.9)), V((s * 2.4, .2, 3.2))]; thorns(p, P, .15, THN, 4, l=.6, tip=CRIM)
        for x, y, h in ((1.6, -2.1, .5), (1.9, -2.3, .8), (2.3, -2.0, .4), (3.1, -2.3, .6)): candle(p, s * x, y, .46 if y < -1.8 else .9, h, .10)
        p.light((s * 2.2, -2.7, 1.5), G_GOLD, 1.6)
    # anel de eclipse
    c = V((0, 2.5, 8.6)); n = 30
    ring(p, c, 5.45, 6.1, n, mul(C, 1.15), th=.7, gaps=(4, 13)); ring(p, c + V((0, -.38, 0)), 5.42, 5.60, n, G_GOLD, glow=True, two=False, gaps=(4, 13)); ring(p, c + V((0, -.37, 0)), 5.95, 6.12, n, GOLD, two=False, gaps=(4, 13)); ring(p, c + V((0, .38, 0)), 5.42, 5.60, n, G_AMB, glow=True, gaps=(4, 13))
    rays(p, c, 6.15, 1.5, 28, .16, GOLD, a0=-.62, a1=pi + .62, alt=.5)
    p.light((0, .2, 11), G_GOLD, 1.8, R=8); [p.light((s * 4.2, .8, 8.5), G_GOLD, 1.4, R=7) for s in (-1, 1)]


# ------------------------------------------------------------------ props novos
def hand_ground_a():
    """mão de pedra pedindo o céu"""
    p = Prop('hand_ground_a', ash=.35, ao=.9, grad=(.66, 1.18)); 
    with p.at((0, .05, .55), rot=(.06, .06, .1)): hand(p, 2.45, curl=(.42, .30, .20, .34, .48), spread=.17, col=mul(BONE_D, .88), tip=mul(BONE, .9), det=1, n=5, wrist=.28, nail=GOLD)
    for i in range(4): a = i * 1.57 + .4; p.rock(.3, .22, .22, (cos(a) * .5, sin(a) * .45, 0), mul(STONE, 1.2), n=7, floor=0)
def hand_ground_b():
    """mão que se arrasta para fora da terra, dedos cravados"""
    p = Prop('hand_ground_b', ash=.35, ao=.9, grad=(.66, 1.18)); 
    with p.at((.05, .35, 1.0), rot=(.55, -.08, -.1)): hand(p, 2.1, curl=(.55, .62, .55, .62, .70), spread=.20, side=-1, col=mul(BONE_D, .88), tip=mul(BONE, .9), det=1, n=5, wrist=.85, nail=GOLD)
    for i in range(4): a = i * 1.57 + .9; p.rock(.32, .24, .24, (cos(a) * .55, .45 + sin(a) * .42, 0), mul(STONE, 1.2), n=7, floor=0)


def face_buried():
    """máscara colossal semi-enterrada: um olho aberto de ouro, outro cerrado chorando sangue"""
    p = Prop('face_buried', ash=.5, ao=1.8, grad=(.68, 1.14), spill=.9); C = mul(BONE, .86)
    with p.at((0, .9, 1.2), rot=(-.42, .10, 0)):
        half = {}
        def pt(x, y, z): return V((x, y, z))
        K = dict(crown=(0, -.6, 5.0), cr2=(1.7, -.35, 4.55), fh=(0, -1.95, 3.7), fh2=(1.45, -1.55, 3.6), tmp=(2.75, .1, 3.0), br=(0, -2.35, 2.45), b1=(.75, -2.35, 2.62), b2=(1.75, -1.75, 2.70), b3=(2.55, -.55, 2.25), nb=(0, -2.62, 1.95), nt=(0, -3.55, .15), nw=(.62, -2.45, .10), i1=(.62, -2.15, 1.75), i2=(2.20, -1.15, 1.72), lb=(1.45, -1.95, 1.05), ck=(1.75, -2.0, .15), ear=(3.0, .55, 1.2), jaw=(2.35, -.5, -1.0), ul=(0, -2.75, -.45), lipc=(.85, -2.25, -.72), ul2=(.32, -2.68, -.40), ll=(0, -2.62, -1.05), chin=(0, -2.45, -1.9), chn2=(.85, -2.0, -1.9), bot=(0, -.8, -2.6), bt2=(1.6, -.2, -2.2))
        T = [('crown', 'fh', 'fh2', 'cr2'), ('cr2', 'fh2', 'tmp'), ('fh', 'br', 'b1', 'fh2'), ('fh2', 'b1', 'b2'), ('fh2', 'b2', 'b3', 'tmp'), ('br', 'nb', 'i1', 'b1'), ('nb', 'nt', 'nw', 'i1'), ('i1', 'nw', 'ck', 'lb'), ('lb', 'ck', 'i2'), ('i2', 'ck', 'jaw', 'ear'), ('b3', 'i2', 'ear', 'tmp'), ('nt', 'ul', 'ul2', 'nw'), ('nw', 'ul2', 'lipc', 'ck'), ('ck', 'lipc', 'chn2', 'jaw'), ('ul', 'll', 'lipc', 'ul2'), ('ll', 'chin', 'chn2', 'lipc'), ('chin', 'bot', 'bt2', 'chn2'), ('chn2', 'bt2', 'jaw')]
        for s in (1, -1):
            g = lambda n: V((K[n][0] * s, K[n][1], K[n][2]))
            for t in T:
                f = [g(n) for n in t]; N = sum(((a).cross(b) for a, b in zip([v - f[0] for v in f], [v - f[0] for v in f[1:]])), V((0, 0, 0))); m = sum(f, V((0, 0, 0))) / len(f) - V((0, 1.2, 1.0)); lip = t in (('ul', 'll', 'lipc', 'ul2'),); p.face(f if N.dot(m) > 0 else f[::-1], mul(C, .5) if lip else mul(C, p.rnd(.96, 1.05)), moss=.6)
            # casco de trás
            back = [(('crown', 'cr2'), 0), (('cr2', 'tmp'), 0), (('tmp', 'ear'), 0), (('ear', 'jaw'), 0), (('jaw', 'bt2'), 0)]
            for (a, b), _ in back: A, B = g(a), g(b); b2, a2 = B + V((-B.x * .12, 1.3, 0)), A + V((-A.x * .12, 1.3, 0)); f = [A, B, b2, a2]; N = (B - A).cross(b2 - A); m = (A + B) / 2 - V((0, .5, 1.0)); p.face(f if N.dot(m) > 0 else f[::-1], mul(C, .75), moss=.6)
            # órbita
            S = [g('i1'), g('b1'), g('b2'), g('b3'), g('i2'), g('lb')]; cc = V((s * 1.45, -1.62, 1.85)); d = V((0, .28, 0))
            for a, b in zip(S, S[1:] + S[:1]): f = [a, b, cc + (b - cc) * .8 + d, cc + (a - cc) * .8 + d]; N = (f[1] - f[0]).cross(f[2] - f[0]); p.face(f if N.dot(cc - (a + b) / 2) > 0 else f[::-1], mul(C, .55), moss=0)
            with p.at((s * 1.42, -1.62, 1.86), yaw=s * .47):
                if s > 0: eye(p, (0, -.10, 0), 1.75, 1.0, lids=mul(BONE, .9), lash=0, tear=0, light=2.6)
                else:
                    p.face([(-.80, -.02, .05), (0, -.16, -.32), (.80, -.02, .05), (.45, -.18, .38), (-.45, -.18, .38)], mul(C, .95), [.8, .9, .8, 1.15, 1.15], moss=0); p.face([(-.80, -.03, .05), (0, -.17, -.32), (.80, -.03, .05), (0, -.17, -.40)][::-1], (.07, .05, .05), two=True, moss=0)
                    p.face([(-.13, -.20, -.36), (-.09, -.72, -1.6), (0, -.70, -2.5), (.09, -.72, -1.6), (.13, -.20, -.36)], [G_BLD2, G_BLOOD, G_BLOOD, G_BLOOD, G_BLD2], glow=True); p.light((0, -1.6, -1.2), G_BLOOD, 1.2)
        # rachadura dourada na testa
        for a, b in (((-.9, -1.92, 3.95), (-.62, -2.02, 3.3)), ((-.62, -2.02, 3.3), (-.95, -2.0, 2.85)), ((-.62, -2.02, 3.3), (-.1, -2.22, 3.05))): a, b = V(a), V(b); u = V((.05, 0, .03)); p.face([a - u - Y * .06, b - u - Y * .06, b + u - Y * .06, a + u - Y * .06], G_AMB, glow=True, two=True)
        rays(p, (0, .9, 2.4), 3.7, 1.7, 13, .22, GOLD, a0=.12, a1=pi - .12, alt=.6)
    for i in range(9): a = -pi / 2 + (i - 4) * .52; r = p.rnd(3.4, 3.9); p.rock(p.rnd(.5, .95), .6, p.rnd(.4, .7), (cos(a) * r, .4 + sin(a) * r * .86, 0), mul(STONE, 1.15), n=8, floor=0, yaw=a)
    for x, y, h in ((-1.5, -3.6, .5), (-1.2, -3.8, .8), (-.8, -3.7, .35), (.9, -3.8, .6), (1.3, -3.6, .4)): candle(p, x, y, 0, h, .10, light=.5)


def cage_hanging():
    """poste torto de espinho com gaiola em +X (vela em ~2.6)"""
    p = Prop('cage_hanging', ash=.15, ao=.8, grad=(.75, 1.2), spill=1.); p.tube([(0, 0, -.2), (-.22, .05, 1.3), (-.12, 0, 2.8), (-.05, .02, 4.0), (.30, 0, 4.85), (.85, 0, 5.0), (1.12, 0, 4.65)], [.17, .12, .11, .09, .075, .05, .015], 5, jit=.08, colfn=lambda t: mixc(THN, mul(THN, 1.9), t))
    for i, (a, b) in enumerate((((-.2, 0, 1.6), (-.65, -.1, 2.0)), ((-.12, 0, 2.6), (.3, .15, 2.95)), ((-.08, 0, 3.4), (-.5, .1, 3.85)), ((.4, 0, 4.95), (.35, .1, 5.45)))): p.tube([a, b], [.06, 0], 3, THN)
    for i in range(4): a = i * 1.57 + .4; p.tube([(0, 0, .35), (cos(a) * .4, sin(a) * .4, .12), (cos(a) * .75, sin(a) * .75, -.05)], [.10, .06, 0], 3, THN)
    cage(p, (.9, 0, 2.18), .42, 1.25, 7, fl=1.6); chain(p, (.9, 0, 3.75), (.9, 0, 4.98), .24, .06, GOLD_D)
    # osso dentro da gaiola
    p.tube([(1.12, -.1, 2.24), (1.18, -.18, 2.7)], [.03, .03], 3, BONE, cap=True); p.rock(.12, .14, .11, (.72, -.14, 2.24), BONE, n=8, jit=.03, sink=.2, moss=0)


def thorn_coil():
    """rolo de espinhos negros"""
    p = Prop('thorn_coil', ash=.05, ao=.5, grad=(.9, 1.35), ao_k=.4); n = 30; P = []
    for i in range(n + 1): t = i / n; a = t * 2 * pi * 3.4 + .4; r = .68 + .16 * sin(t * 9); P.append(V((lerp(-1.4, 1.4, t), cos(a) * r, max(.03, .66 + sin(a) * r * .95))))
    thorns(p, P, .08, THN, 3, l=.36, tip=(.72, .10, .09), rad=[.085 if 0 < i < n else .02 for i in range(n + 1)]); Q = [V((-1.5, -.5, .05)), V((-.6, .3, .75)), V((.2, -.35, 1.25)), V((.9, .3, .8)), V((1.5, -.4, .1))]; thorns(p, Q, .07, THN, 3, l=.4, tip=(.72, .10, .09))
    for x, y, z in ((-.5, -.62, .7), (.6, -.55, 1.05)): p.lathe([(0, -.12), (.10, .02), (0, .10)], 5, CRIM, at=(x, y, z), moss=0)


def rock_floating():
    """lasca de obsidiana suspensa; origem no centro"""
    p = Prop('rock_floating', ash=.35, ao=.7, grad=(.8, 1.25), ground=False, spill=.9); n = 6; A = [V((cos(a) * p.rnd(.95, 1.25), sin(a) * p.rnd(.75, 1.0), p.rnd(.25, .75))) for i in range(n) for a in [2 * pi * i / n + .3]]; B = [V((v.x * .72, v.y * .72, p.rnd(-.55, -.25))) for v in A]; T, D = V((.25, .05, 1.45)), V((-.15, 0, -1.95))
    for i in range(n): j = (i + 1) % n; p.face([A[i], A[j], T], mul(STONE, p.rnd(.7, 1.0)), [.8, .8, 1.5]); p.face([B[i], B[j], A[j], A[i]], mul(OBS, p.rnd(.9, 1.3)), [.85, .85, 1.45, 1.45]); p.face([D, B[j], B[i]], mul(OBS, p.rnd(.9, 1.3)))
    for i in (4, 1): j = (i + 1) % n; a, b = B[i].lerp(B[j], .5), A[i].lerp(A[j], .45); nn = (B[j] - B[i]).cross(A[i] - B[i]).normalized() * .025; u = (A[j] - A[i]).normalized() * .05; d = a.lerp(D, .6); p.face([a - u + nn, a + u + nn, b + u * .4 + nn, b - u * .4 + nn], [G_GOLD, G_GOLD, G_PALE, G_PALE], glow=True); p.light((a + b) / 2 + nn * 25, G_GOLD, .7)
    for x, y, z, s in ((1.35, .3, -.4, .24), (-1.2, -.35, -.9, .2), (.7, -.5, -1.5, .16)): p.rock(s, s * .8, s * 1.4, (x, y, z), STONE, n=7, sink=1.)


def ribcage_giant():
    """caixa torácica colossal: túnel de 8 m ao longo de Z (three), vão livre ~7.4 x 6.5"""
    p = Prop('ribcage_giant', ash=.3, ao=1.6, grad=(.66, 1.12)); C = mul(BONE, .76)
    for i in range(6):
        y = -3.7 + i * 1.48; k = 1 - .045 * abs(i - 2.2); lean = -.28
        for s in (-1, 1):
            A = [V((0, y + .3, 7.75 * k)), V((s * 1.7, y + .15, 7.75 * k)), V((s * 3.5, y, 6.7 * k)), V((s * 4.45, y + lean * .3, 4.7 * k)), V((s * 4.65, y + lean * .7, 2.6)), V((s * 4.25, y + lean, .9)), V((s * 3.95, y + lean * 1.2, -.3))]
            if i == 4 and s > 0: A = A[:4] + [A[3].lerp(A[4], .5)]
            R = [.30, .28, .30, .29, .27, .22, .13][:len(A)]; p.tube(A, R, 6, jit=.06, flat=.7, colfn=lambda t: mixc(C, mul(BONE_D, .55), smooth(.35, 1, t)), cap=len(A) < 7)
    # coluna com processos espinhosos
    V_ = [(-4.9 + i * .70, 7.75 * (1 - .045 * abs((-4.9 + i * .7 + 3.7) / 1.48 - 2.2)) + .05) for i in range(15)]
    for i, (y, z) in enumerate(V_): p.lathe([(.36, -.26), (.44, 0), (.36, .26)], 6, mul(C, p.rnd(.88, 1.05)), at=(0, y, z), rot=(pi / 2, 0, 0), bot=True); p.convex([[(-.09, y - .18, z + .3), (.09, y - .18, z + .3), (0, y + .28, z + 1.25)], [(-.09, y + .18, z + .3), (.09, y + .18, z + .3), (0, y + .28, z + 1.25)], [(-.09, y - .18, z + .3), (-.09, y + .18, z + .3), (0, y + .28, z + 1.25)], [(.09, y - .18, z + .3), (.09, y + .18, z + .3), (0, y + .28, z + 1.25)]], mul(C, 1.08), (0, y, z + .5))
    for y, z1 in ((-1.4, 5.6), (1.6, 5.2)): chain(p, (0, y, 7.2), (0, y, z1), .34, .08, GOLD_D); cage(p, (0, y, z1 - .95), .30, .8, 5)


def eye_stalk():
    """haste carnuda com olho de ouro entre pétalas-pálpebra"""
    p = Prop('eye_stalk', ao=.4, grad=(.75, 1.15), spill=.8); RD = (.40, .10, .11); P = [V((0, 0, -.1)), V((.06, .05, .5)), V((-.05, .08, 1.05)), V((.0, .04, 1.55)), V((0, -.04, 1.76))]; p.tube(P, [.10, .065, .055, .05, .06], 5, jit=.06, colfn=lambda t: mixc((.20, .13, .14), RD, t))
    for i in range(4): a = i * 1.57 + .5; o = V((cos(a), sin(a), 0)); p.tube([o * .03 + Z * .16, o * .22 + Z * .08, o * .42 - Z * .03], [.05, .03, 0], 3, (.20, .13, .14)); 
    for z, a in ((.6, .4), (.95, 2.8), (1.25, 5.0)): p.face([(cos(a) * .04, sin(a) * .04, z - .04), (cos(a) * .22, sin(a) * .22, z + .14), (cos(a) * .04, sin(a) * .04, z + .05)], [THN, CRIM, THN], two=True, moss=0)
    with p.at((0, -.08, 1.86), rot=(-.08, 0, 0)):
        p.rock(.19, .17, .19, (0, .06, 0), mul(BONE, .95), n=16, jit=.02, sink=1., moss=0); eye(p, (0, -.12, 0), .34, .24, lids=RD, lash=0, light=.6)
        for i in range(7): a = lerp(-.5, pi + .5, i / 6); d = V((cos(a), 0, sin(a))); t = V((-sin(a), 0, cos(a))) * .06; p.face([d * .15 - t, d * .15 + t + V((0, .02, 0)), d * .40 + V((0, -.06, .02))], [RD, RD, CRIM], two=True, moss=0)


def monolith_gold():
    """monólito negro partido por um veio de ouro"""
    p = Prop('monolith_gold', ash=.3, ao=.9, grad=(.78, 1.25), spill=1.); w0, w1, d0, d1 = .92, .70, .52, .36; c = mul(OBS, 1.25)
    with p.at((0, 0, -.2), rot=(0, .03, 0)):
        A = [V((-w0, -d0, 0)), V((w0, -d0, 0)), V((w0, d0, 0)), V((-w0, d0, 0))]; B = [V((-w1, -d1, 4.5)), V((w1, -d1, 5.25)), V((w1, d1, 5.35)), V((-w1, d1, 4.6))]; e = .10
        for i in range(4):
            j = (i + 1) % 4; a, b, C_, D_ = A[i], A[j], B[j], B[i]; t = (b - a).normalized() * e; p.face([a + t, b - t, C_ - t, D_ + t], mul(c, p.rnd(.9, 1.1)), [.8, .8, 1.2, 1.2]); a2 = A[j] + (A[(j + 1) % 4] - A[j]).normalized() * e; b2 = B[j] + (B[(j + 1) % 4] - B[j]).normalized() * e; p.face([b - t, a2, b2, C_ - t], STONE_L, [.8, .8, 1.5, 1.5])
        p.face([B[i].lerp(B[(i + 2) % 4], .06) for i in range(4)], STONE_L); y = lambda z, s: s * (lerp(d0, d1, z / 5) + .012)
        for s in (-1, 1):
            Z_ = [(-.15, .1, .05), (.12, .9, .09), (-.10, 1.7, .06), (.20, 2.5, .10), (.0, 3.3, .06), (.24, 4.1, .07), (.12, 4.75, .02)]
            for (x0, z0, k0), (x1, z1, k1) in zip(Z_, Z_[1:]): f = [(x0 - k0, y(z0, s), z0), (x0 + k0, y(z0, s), z0), (x1 + k1, y(z1, s), z1), (x1 - k1, y(z1, s), z1)]; g = [mixc(G_AMB, G_PALE, clamp(z / 3)) for z in (z0, z0, z1, z1)]; p.face(f if s < 0 else f[::-1], g if s < 0 else g[::-1], glow=True)
            for x0, z0, x1, z1 in ((.20, 2.5, .62, 3.1), (-.10, 1.7, -.62, 2.2), (.12, .9, .70, 1.15), (0, 3.3, -.5, 3.75)): f = [(x0, y(z0, s), z0 - .05), (x1, y(z1, s), z1), (x0, y(z0, s), z0 + .05)]; g = [G_GOLD, G_DEEP, G_GOLD]; p.face(f if s < 0 else f[::-1], g, glow=True)
            for z in (1., 2.3, 3.6): p.light((0, s * 1.2, z), G_GOLD, .9)
    for i in range(5): a = i * 1.257 + .4; shard(p, (cos(a) * 1.05, sin(a) * .8, 0), .24, p.rnd(.4, .8), (cos(a) * .2, sin(a) * .2), 4)


ALL = [tree_dead_a, tree_dead_b, tree_dead_c, tree_pine_a, tree_pine_b, tree_twisted, tree_stump, log_fallen, rock_a, rock_b, rock_c, rock_spire, bush_a, bush_b, fern, reed, mushroom_glow_a, mushroom_glow_b, grass_tuft, flower_ash, tree_sapling, root_arch, gravestone_a, gravestone_b, gravestone_c, grave_cross, rune_stone, crypt,
       ruin_pillar, ruin_pillar_broken, ruin_arch, ruin_wall, fence_broken, web_cluster, cocoon, bone_pile, lantern_post, tent, campfire, signpost, throne_roots, root_spike,
       hand_ground_a, hand_ground_b, flower_blood, face_buried, cage_hanging, thorn_coil, rock_floating, ribcage_giant, eye_stalk, monolith_gold]
if __name__ == '__main__':
    for f in ALL:
        if not SEL or f.__name__ in SEL: f()
    root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../..'))
    export(os.path.join(root, 'game/assets/models/kit_forest.glb'), rows=not SEL)
