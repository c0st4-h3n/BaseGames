"""mob_treant — Ent Apodrecido (elite)."""
from mlib import *
m = Model('mob_treant', 21); m.gain = 1.32; m.ao_dist = .75; m.ao_strength = .8; m.grad = (0., 3.6, .66, 1.14); m.edge = .3; m.glows = [((0, -.85, 2.42), '#5cff2e', .7, .5)]; R = m.rng; B = m.bone
BARK0, BARK1, BARK2, MOSS, MOSS2, ROT, ROT2, CAP, CAP2, INK = '#3a3236', '#75645c', '#b8a48c', '#3f5a2c', '#86a44a', '#5cff2e', '#eaff8a', '#5c2f55', '#b4698f', '#0b0d0c'
SD = (('l', 1), ('r', -1))
B('root', (0, 0, 0), (0, 0, .4)); B('hips', (0, .10, 1.20), (0, .08, 1.65), 'root'); B('spine', (0, .08, 1.65), (.04, .02, 2.25), 'hips'); B('chest', (.04, .02, 2.25), (.02, -.10, 2.80), 'spine'); B('head', (.02, -.05, 2.72), (-.04, -.18, 3.45), 'chest'); B('jaw', (.02, -.45, 2.62), (.02, -.75, 2.30), 'chest')
SH = {'l': (.78, .0, 2.72), 'r': (-.72, .0, 2.62)}; EL = {'l': (1.34, .10, 1.86), 'r': (-1.24, .12, 1.72)}; WR = {'l': (1.46, -.32, .98), 'r': (-1.36, -.26, .86)}
HP, KN, AN = (.36, .08, 1.22), (.50, -.10, .68), (.50, .06, .20)
sx = lambda p, x: V((p[0] * x, p[1], p[2]))
for s, x in SD:
    B('arm_' + s, SH[s], EL[s], 'chest'); B('fore_' + s, EL[s], WR[s], 'arm_' + s); h = V(WR[s]) + V((0, -.10, -.28)); B('hand_' + s, WR[s], h, 'fore_' + s); B('fing_' + s, h, h + V((0, -.06, -.40)), 'hand_' + s)
    B('thigh_' + s, sx(HP, x), sx(KN, x), 'hips'); B('shin_' + s, sx(KN, x), sx(AN, x), 'thigh_' + s); B('foot_' + s, sx(AN, x), sx((.50, -.35, .05), x), 'shin_' + s)
B('twig', (-.10, .05, 3.40), (-.2, .1, 4.0), 'head')
def bark(p, u, n):
    c = mix(BARK0, BARK1, .55 + .8 * noise.noise(V((p.x * 3, p.y * 3, p.z * .9)))); c = mix(c, BARK2, .30 * clamp(.4 + n.z) + .18 * noise.noise(p * 6))
    return mix(c, mix(MOSS, MOSS2, .5 + noise.noise(p * 4)), sm((n.z - .25 + .5 * noise.noise(p * 1.7)) / .5) * .9)
deep = lambda p, u, n: mix(BARK0, BARK1, .25)
def ridges(n, a=1.14, b=.86, seed=0): r = random.Random(seed); return [(a if i % 2 == 0 else b) * r.uniform(.94, 1.06) for i in range(n)]
# --- tronco retorcido
m.loft([((0, .10, 1.02), .40, .36), ((0, .10, 1.22), .56, .47), ((0, .08, 1.50), .50, .42), ((.03, .05, 1.85), .52, .44), ((.05, .02, 2.20), .66, .54), ((.03, -.03, 2.55), .74, .58), ((0, -.08, 2.86), .64, .53), ((-.03, -.12, 3.12), .52, .46), ((-.05, -.14, 3.34), .44, .40)],
       ['hips', 'spine', 'chest', 'head'], bark, sides=12, up=(0, -1, 0), prof=ridges(12), twist=50, jit=.12)
# coroa lascada: estilhaços de casca + galhos quebrados
for i in range(9): a = i / 9 * 6.283 + .2; r = .38; m.spike((-.05 + math.sin(a) * r, -.14 - math.cos(a) * r * .9, 3.24), (math.sin(a) * .28, -math.cos(a) * .28, 1), (.62, .36, .5, .3, .72, .4, .58, .34, .46)[i], .15, .075, 'head', bark, side=(math.cos(a), math.sin(a), 0))
def branch(pts, r0, w, twigs=(), sides=5, r1=0., leaf=0):
    P = [V(p) for p in pts]; m.tube(P, r0, r1, w, bark, sides=sides, seg=len(P) + 1, gnarl=.18, cap0=False)
    for u, d, L in twigs:
        q = V(catmull(P, 21)[int(u * 20)]); rr = lerp(r0, r1, u); m.spike(q, d, L, rr * .62, rr * .62, w, bark, bend=(0, 0, .12 * L)); e = q + V(d).normalized() * L * .9
        for k in range(leaf): m.spike(e - V(d).normalized() * L * .22 * k, (R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-1., .1)), R.uniform(.16, .24), .06, .012, w, (MOSS, MOSS2))
branch([(.18, -.08, 3.25), (.48, .02, 3.60), (.62, .10, 3.92), (.98, .06, 4.22)], .13, 'head', [(.45, (.9, -.3, .3), .42), (.72, (-.3, .1, 1), .36)], leaf=2)
branch([(-.26, -.05, 3.25), (-.52, .08, 3.55), (-.95, .10, 3.62), (-1.20, .0, 3.95)], .12, 'twig', [(.5, (-.1, .1, 1), .44), (.78, (-.9, -.4, .1), .30)], leaf=2)
branch([(-.02, .12, 3.25), (.02, .32, 3.62), (-.12, .46, 3.95)], .10, 'head', [(.6, (.5, .5, .7), .3)], leaf=1)
# --- rosto oco
fy = lambda x, z: -.66 - .02 * (z < 2.9) + abs(x) * .42 + (z - 2.7) * .10
def patch(pts, off, w, col, mat='mat_vc', deep_=.12):  # placa escura/luminosa que acompanha a frente do tronco
    P = [V((x, fy(x, z) - off, z)) for x, z in pts]; n = len(P); c = sum(P, V()) / n; m.add(P + [c] + [p + V((0, deep_, 0)) for p in P], [(i, (i + 1) % n, n) for i in range(n)] + [(i, n + 1 + i, n + 1 + (i + 1) % n, (i + 1) % n) for i in range(n)], w, col, mat, us=[0.] * n + [1.] + [0.] * n, jit=0)
gl = lambda p, u, n: mix(ROT, ROT2, u)
patch([(-.24, 2.66), (-.13, 2.80), (.02, 2.76), (.17, 2.81), (.25, 2.64), (.20, 2.40), (.10, 2.22), (-.06, 2.18), (-.19, 2.36)], .045, 'chest', INK)   # boca
patch([(-.12, 2.44), (-.05, 2.54), (.03, 2.47), (.10, 2.56), (.14, 2.42), (.05, 2.28), (-.06, 2.27)], .070, 'chest', gl, 'mat_glow')
for x, ez, k in ((1, 3.00, 1.15), (-1, 2.95, .92)):
    patch([(x * .06, ez - .03), (x * .10, ez + .07 * k), (x * .25 * k, ez + .13 * k), (x * .31 * k, ez + .02), (x * .22 * k, ez - .09 * k), (x * .11, ez - .09 * k)], .06, 'head', INK)
    patch([(x * .105, ez - .025), (x * .17, ez + .055 * k), (x * .255 * k, ez + .065 * k), (x * .215 * k, ez - .035 * k)], .095, 'head', gl, 'mat_glow')
lip = lambda pts, r0, w, rm=None, **k: m.tube([V((x, fy(x, z) - o, z)) for x, z, o in pts], r0, k.pop('r1', r0 * .5), w, bark, sides=5, rmid=rm, **k)
lip([(-.42, 3.20, -.02), (-.24, 3.17, .08), (-.05, 3.02, .11), (.02, 2.97, .12)], .05, 'head', .095, r1=.05); lip([(.46, 3.28, -.02), (.28, 3.24, .08), (.08, 3.05, .11), (0, 2.97, .12)], .05, 'head', .115, r1=.06)   # sobrancelhas
lip([(.0, 3.05, .10), (.02, 2.92, .17), (-.02, 2.80, .15)], .07, 'head', .085, r1=.03)   # nariz-nó
lip([(-.34, 2.86, .02), (-.30, 2.66, .07), (-.27, 2.44, .06), (-.16, 2.20, .06)], .07, 'chest', .075, r1=.05); lip([(.36, 2.90, .02), (.31, 2.66, .07), (.27, 2.42, .06), (.16, 2.18, .06)], .075, 'chest', .08, r1=.05)
m.hull([V((x, fy(x, z) - o, z)) for x, z, o in ((-.24, 2.30, .05), (.24, 2.32, .05), (-.15, 2.33, .20), (.13, 2.35, .20), (-.16, 2.10, .16), (.15, 2.12, .16), (0, 2.02, .10), (-.22, 2.14, .0), (.22, 2.16, .0))], 'jaw', bark)
for x, L, z, w, d in ((-.16, .19, 2.80, 'chest', -1), (-.05, .26, 2.79, 'chest', -1), (.07, .20, 2.80, 'chest', -1), (.17, .16, 2.80, 'chest', -1), (-.12, .15, 2.30, 'jaw', 1), (.0, .20, 2.29, 'jaw', 1), (.12, .14, 2.31, 'jaw', 1)): m.spike((x, fy(x, z) - .10 - .02 * (d > 0), z), (x * -.3, -.05, d), L, .042, .035, w, (BARK2, '#d9c7a0'))
# barba de musgo
for i in range(8): x = -.21 + i * .06; m.spike((x, fy(x, 2.1) - .10 + abs(x) * .2, 2.12), (x * .4, .10, -1), R.uniform(.28, .5), .05, .02, 'jaw', (MOSS, MOSS2), side=(1, 0, 0))
# --- braços
for s, x in SD:
    k = 1.22 if s == 'l' else 1.; a, e, w = V(SH[s]), V(EL[s]), V(WR[s]); W = ['arm_' + s, 'fore_' + s]
    m.loft([((x * .42, -.02, a.z + .02), .22 * k, .26 * k), (a + V((0, 0, .06)), .27 * k, .29 * k), (a.lerp(e, .42) + V((x * .03, .03, 0)), .165 * k, .17 * k), (a.lerp(e, .78), .15 * k, .155 * k), (e + V((x * .03, .03, 0)), .19 * k, .185 * k), (e.lerp(w, .40), .155 * k, .16 * k), (e.lerp(w, .80), .18 * k, .185 * k), (w, .13 * k, .13 * k)], ['chest', 'arm_' + s, 'fore_' + s], bark, sides=8, prof=ridges(8, 1.12, .88, 3), twist=70, jit=.12, wfix=None)
    h = w + V((0, -.08, -.18)); m.rock(h, (.17 * k, .16 * k, .19 * k), 'hand_' + s, bark, n=12)
    for i in range(4):
        d = V(((i - 1.5) * .19, -.16 + .10 * abs(i - 1.5), 0)); b = h + d * .62 * k + V((0, -.02, -.10)); L = (.44, .56, .60, .46)[i] * k ** .5; m.loft([(b, .058 * k, .055 * k), (b + d * .55 + V((0, -.03, -L * .48)), .050 * k, .046 * k), (b + d * .60 + V((0, .06, -L)), 0, 0)], lambda p, s=s, z=b.z: {'hand_' + s: 1.} if p.z > z - .05 else {'fing_' + s: 1.}, lambda p, u, n: mix(bark(p, u, n), '#cdb893', sm((u - .5) / .5) * .7), sides=5, cap0=False)
    b = h + V((-x * .13 * k, -.08, .0)); m.loft([(b, .055 * k, .05 * k), (b + V((-x * .13, -.10, -.14)), .046, .044), (b + V((-x * .10, -.16, -.34)), 0, 0)], 'hand_' + s, bark, sides=5, cap0=False)
    m.spike(e + V((x * .08, .10, .04)), (x * .55, .9, .5), .50 * k, .085, .075, 'fore_' + s, bark, bend=(0, 0, .14)); m.spike(e.lerp(w, .45) + V((x * .08, .08, 0)), (x * .8, .5, .35), .30, .055, .05, 'fore_' + s, bark)
    for i in range(5): q = a.lerp(e, .15 + .2 * i); m.spike(q + V((0, 0, -.10)), (0, .08, -1), R.uniform(.24, .46), .065, .018, 'arm_' + s, (MOSS, MOSS2), side=(1, 0, 0) if i % 2 else (.5, 1, 0))
    for i in range(3): q = e.lerp(w, .15 + .22 * i); m.spike(q + V((0, .06, -.08)), (0, .1, -1), R.uniform(.2, .36), .055, .016, 'fore_' + s, (MOSS, MOSS2), side=(0, 1, 0))
    # pernas-raiz
    H, K, A = sx(HP, x), sx(KN, x), sx(AN, x)
    m.loft([(H + V((-x * .06, 0, .18)), .26, .28), (H + V((0, 0, -.05)), .27, .29), (H.lerp(K, .6), .21, .22), (K, .23, .235), (K.lerp(A, .55), .19, .20), (A + V((0, 0, .0)), .24, .25), (A + V((0, 0, -.20)), .30, .32)], ['thigh_' + s, 'shin_' + s, 'foot_' + s], bark, sides=8, up=(0, -1, 0), prof=ridges(8, 1.12, .88, 5), twist=40, jit=.12)
    for i in range(6): t = i / 6 * 6.283 + .5; d = V((math.sin(t), -math.cos(t), 0)); L = .46 if d.y < 0 else .32; m.loft([(A + d * .16 + V((0, 0, -.03)), .10, .09), (A + d * (.16 + L * .5) + V((0, 0, -.11)), .068, .06), (A + d * (.2 + L) + V((0, 0, -.19)), 0, 0)], 'foot_' + s, bark, sides=4, up=(0, 0, 1), cap0=False)
# --- cogumelos nos ombros, pústulas
def shroom(p, r, w, d=(0, 0, 1), st=.18):
    p = V(p); d = V(d).normalized(); t = p + d * st; pr = [1, 1.06, .95, 1.04, .96, 1.05, .98]
    m.loft([(p, r * .26, r * .26), (t, r * .22, r * .22)], w, ('#8f8468', '#d8caa0'), sides=5, cap0=False, cap1=False)
    m.loft([(t - d * r * .06, r * .20, r * .20), (t - d * r * .10, r * .92, r * .92)], w, (ROT2, ROT), sides=7, prof=pr, mat='mat_glow', cap0=False, cap1=False)
    m.loft([(t - d * r * .13, r * .93, r * .93), (t + d * r * .02, r, r), (t + d * r * .34, r * .66, r * .66), (t + d * r * .50, 0, 0)], w, lambda p_, u, n: mix(CAP, CAP2, .25 + .7 * u), sides=7, prof=pr, cap0=False)
shroom((.72, -.10, 2.98), .30, 'arm_l', (.25, -.15, 1), .26); shroom((1.0, .06, 2.88), .21, 'arm_l', (.6, .1, 1), .20); shroom((.60, .24, 2.95), .20, 'arm_l', (.0, .4, 1), .30); shroom((.88, -.28, 2.80), .13, 'arm_l', (.5, -.7, 1), .14)
shroom((-.74, .12, 2.84), .19, 'arm_r', (-.4, .3, 1), .20); shroom((-.92, -.06, 2.74), .13, 'arm_r', (-.7, -.2, 1), .14); shroom((.30, .50, 2.2), .17, 'spine', (.3, 1, .7), .14)
def pus(p, r, w, d): # pústula: colar de casca + bolha luminosa
    p = V(p); d = V(d).normalized(); m.loft([(p - d * r * .5, r * 1.5, r * 1.5), (p + d * r * .32, r * 1.12, r * 1.12)], w, bark, sides=6, cap0=False, cap1=False); m.loft([(p - d * .02, r * 1.05, r * 1.05), (p + d * r * .6, r * .78, r * .78), (p + d * r * .98, 0, 0)], w, (ROT, ROT2), sides=6, mat='mat_glow', cap0=False)
pus((.34, -.43, 1.78), .11, 'spine', (.55, -1, .1)); pus((.18, -.42, 1.55), .075, 'spine', (.3, -1, -.1)); pus((-.40, -.34, 1.92), .085, 'spine', (-.8, -.8, .1)); pus((-.34, .52, 2.45), .13, 'chest', (-.4, 1, .3)); pus((-.02, .52, 1.95), .10, 'spine', (.1, 1, .1))
pus((-1.40, .02, 1.40), .10, 'fore_r', (-1, .1, .3)); pus((-1.42, -.16, 1.16), .07, 'fore_r', (-1, -.3, 0)); pus((1.24, -.12, 2.20), .10, 'arm_l', (.7, -.8, .3)); pus((-.62, -.10, .80), .075, 'thigh_r', (-1, -.4, .1))

# ================= animação
def feet(P, L=(0, 0, 0, 0), Rr=(0, 0, 0, 0)):
    for (s, x), (dx, dy, dz, pt) in zip(SD, (L, Rr)):
        c = abs(math.sin(math.radians(pt))) * .36; P.ik('thigh_' + s, 'shin_' + s, (x * .50 + dx, .06 + dy, .20 + dz + c), (x * .35, -1, 0)); P.world('foot_' + s, pt)
POSE = {'hips@': (0, 0, -.05), 'spine': (6, 0, 0), 'chest': (8, 0, 0), 'head': (-8, 0, 0), 'jaw': (6, 0, 0), 'arm_l': (-12, 0, 0), 'arm_r': (-10, 0, 0), 'fore_l': (-14, 0, 0), 'fore_r': (-16, 0, 0), 'fing_l': (14, 0, 0), 'fing_r': (14, 0, 0)}
def idle(P, t):
    T = 3.6; b = S(t, T); P.apply(POSE); P.apply({'hips@': (.03 * S(t, T, .1), 0, .015 * b), 'hips': (0, 1.2 * S(t, T, .1), 0), 'spine': (1.6 * b, -1.5 * S(t, T, .05), 1.5 * S(t, T, .2)), 'chest': (1.8 * S(t, T, -.08), 0, 2 * S(t, T, .15)), 'chest*': (1 + .012 * b, 1, 1 + .015 * b), 'head': (2 * S(t, T, -.15), 5 * S(t, T, .02), 6 * S(t, T, .2)), 'jaw': (7 + 6 * S(t, T, -.1), 0, 0), 'twig': (0, 3 * S(t, T, 0, 2), 0)})
    for s, x in SD: P.apply({'arm_' + s: (3 * S(t, T, -.1 + .05 * x), -x * (1.5 + 1.5 * b), 0), 'fore_' + s: (3.5 * S(t, T, -.18 + .05 * x), 0, 0), 'hand_' + s: (5 * S(t, T, -.26 + .05 * x), 0, 0), 'fing_' + s: (10 * S(t, T, -.32 + .1 * x), 0, 0)})
    feet(P, (.04, -.06, 0, 0), (-.04, .08, 0, 0))
def gait(ph, stride, lift, st):
    ph %= 1
    if ph < st: k = ph / st; return (0, lerp(-stride / 2, stride / 2, k), 0, 0 if k < .7 else 22 * ((k - .7) / .3) ** 2)
    k = (ph - st) / (1 - st); return (0, lerp(stride / 2, -stride / 2, sm(k)), lift * math.sin(math.pi * k ** .8), lerp(22, -8, sm(k * 1.2)) if k < .8 else lerp(-8, 0, (k - .8) / .2))
def walk(P, t):
    T = 1.4; p = t / T; P.apply(POSE); P.apply({'hips@': (.09 * S(t, T, .02), 0, -.03 + .05 * S(t, T, .10, 2)), 'hips': (3, 5 * S(t, T, .02), 8 * S(t, T, .22)), 'spine': (4 + 2 * S(t, T, 0, 2), -6 * S(t, T, .0), -6 * S(t, T, .2)), 'chest': (2 * S(t, T, -.05, 2), -4 * S(t, T, -.03), -9 * S(t, T, .18)), 'head': (3 * S(t, T, -.12, 2), 5 * S(t, T, -.05), 7 * S(t, T, .18)), 'jaw': (8 + 5 * S(t, T, 0, 2), 0, 0), 'twig': (4 * S(t, T, -.2, 2), 5 * S(t, T, -.1), 0)})
    for s, x in SD: q = x * S(t, T, .22); P.apply({'arm_' + s: (-22 * q - 4, -x * 5, 0), 'fore_' + s: (-13 - 13 * x * S(t, T, .14), 0, 0), 'hand_' + s: (-12 * x * S(t, T, .06), 0, 0), 'fing_' + s: (-14 * x * S(t, T, .0), 0, 0)})
    feet(P, gait(p, .84, .24, .60), gait(p + .5, .84, .24, .60))
def attack(P, t):
    k = keys(t, [(0, dict(POSE, **{'#l': (0, 0), '#r': (0, 0)})),
        (.33, {'hips@': (-.10, .14, .02), 'hips': (-6, -5, 22), 'spine': (-10, -6, 14), 'chest': (-14, -8, 22), 'head': (-2, 6, -34), 'jaw': (30, 0, 0), 'arm_l': (-142, -16, 0), 'fore_l': (-28, 0, 0), 'hand_l': (18, 0, 0), 'fing_l': (-24, 0, 0), 'arm_r': (14, 26, 0), 'fore_r': (-46, 0, 0), '#l': (-.10, .20), '#r': (.12, 0)}, 'out'),
        (.42, {'spine': (-12, -6, 16), 'chest': (-17, -8, 25), 'arm_l': (-150, -16, 0)}, 'lin'),
        (.55, {'hips@': (.06, -.24, -.29), 'hips': (12, 5, -14), 'spine': (24, 4, -10), 'chest': (31, 6, -20), 'head': (-40, 0, 22), 'jaw': (44, 0, 0), 'arm_l': (-99, 4, 0), 'fore_l': (-10, 0, 0), 'hand_l': (10, 0, 0), 'fing_l': (30, 0, 0), 'arm_r': (34, 30, 0), 'fore_r': (-30, 0, 0), 'twig': (16, 0, 0), '#l': (-.40, 0), '#r': (.24, 0)}, 'hard'),
        (.64, {'hips@': (.06, -.24, -.30), 'spine': (27, 4, -11), 'chest': (31, 6, -20), 'arm_l': (-100, 4, 0), 'twig': (-10, 0, 0), '#l': (-.40, 0), '#r': (.24, 0)}, 'out'), (.80, {'jaw': (16, 0, 0), 'arm_l': (-98, 2, 0), 'twig': (4, 0, 0), '#l': (-.40, 0)}),
        (1.2, dict(POSE, **{'hips': (0, 0, 0), 'hand_l': (0, 0, 0), 'twig': (0, 0, 0), '#l': (0, 0), '#r': (0, 0)}))]); P.apply(k)
    (ly, lz), (ry, _) = k['#l'], k['#r']; w = .10 * math.sin(math.pi * clamp((t - .88) / .26)); feet(P, (.06, ly, lz + w, -22 * min(1, lz * 5)), (-.05, ry, 0, 0)); P.clear('arm_l', ['hand_l', 'fing_l']); P.clear('arm_r', ['hand_r', 'fing_r'], 0)
def special(P, t):
    k = keys(t, [(0, dict(POSE, **{'#l': (0, 0), '#r': (0, 0)})),
        (.30, {'hips@': (0, .02, -.22), 'spine': (20, 0, 0), 'chest': (18, 0, 0), 'head': (-14, 0, 0), 'jaw': (2, 0, 0), 'arm_l': (22, -16, 0), 'arm_r': (22, 16, 0), 'fore_l': (-40, 0, 0), 'fore_r': (-40, 0, 0)}),
        (.85, {'hips@': (0, .16, .06), 'hips': (-8, 0, 0), 'spine': (-14, 0, 0), 'chest': (-22, 0, 0), 'head': (-20, 0, 0), 'jaw': (40, 0, 0), 'arm_l': (-134, -20, 0), 'arm_r': (-137, 20, 0), 'fore_l': (-26, 0, 0), 'fore_r': (-26, 0, 0), 'hand_l': (10, 0, 0), 'hand_r': (10, 0, 0), 'fing_l': (-30, 0, 0), 'fing_r': (-30, 0, 0)}, 'io'),
        (1.28, {'hips@': (0, .20, .09), 'spine': (-17, 0, 0), 'chest': (-26, 0, 0), 'head': (-24, 0, 0), 'jaw': (52, 0, 0), 'arm_l': (-144, -18, 0), 'arm_r': (-146, 18, 0)}, 'lin'),
        (1.46, {'hips@': (0, -.30, -.36), 'hips': (18, 0, 0), 'spine': (30, 0, 0), 'chest': (32, 0, 0), 'head': (-48, 0, 0), 'jaw': (30, 0, 0), 'arm_l': (-118, 8, 0), 'arm_r': (-120, -8, 0), 'fore_l': (-8, 0, 0), 'fore_r': (-8, 0, 0), 'hand_l': (6, 0, 0), 'hand_r': (6, 0, 0), 'fing_l': (34, 0, 0), 'fing_r': (34, 0, 0), 'twig': (18, 0, 0), '#l': (-.16, 0), '#r': (-.10, 0)}, 'hard'), (1.5, {'hips@': (0, -.31, -.40), 'chest': (34, 0, 0)}, 'out')]); P.apply(k)
    q = sm((t - .5) / .4) * (t < 1.3); P.apply({'spine': (0, 0, 1.6 * math.sin(t * 74) * q), 'arm_l': (2.4 * math.sin(t * 67) * q, 0, 0), 'arm_r': (2.4 * math.sin(t * 71 + 1) * q, 0, 0), 'twig': (0, 6 * math.sin(t * 60) * q, 0)}); feet(P, (.10, k['#l'][0], 0, 0), (-.10, k['#r'][0], 0, 0)); P.clear('arm_l', ['hand_l', 'fing_l']); P.clear('arm_r', ['hand_r', 'fing_r'])
def hit(P, t):
    P.apply(keys(t, [(0, POSE), (.08, {'hips@': (0, .09, -.06), 'spine': (-6, 0, 6), 'chest': (-8, 5, 12), 'head': (-20, -10, 14), 'jaw': (34, 0, 0), 'arm_l': (-18, -14, 0), 'arm_r': (-16, 14, 0), 'fing_l': (-20, 0, 0), 'fing_r': (-20, 0, 0), 'twig': (-16, 0, 0)}, 'out'), (.4, dict(POSE, twig=(0, 0, 0)))])); feet(P, (0, 0, 0, 0), (0, 0, 0, 0))
def death(P, t):
    k = keys(t, [(0, dict(POSE, **{'#k': (0, 0)})), (.22, {'hips@': (0, .08, .02), 'hips': (-4, 0, 0), 'spine': (-14, 0, 8), 'chest': (-18, 6, 10), 'head': (-30, 10, 0), 'jaw': (52, 0, 0), 'arm_l': (-70, -50, 0), 'arm_r': (-60, 56, 0), 'fore_l': (-60, 0, 0), 'fore_r': (-70, 0, 0), 'fing_l': (-30, 0, 0), 'fing_r': (-30, 0, 0), '#k': (0, 0)}, 'out'),
        (.52, {'hips@': (0, -.06, -.62), 'hips': (8, 0, 0), 'spine': (10, 0, 4), 'chest': (12, 0, 4), 'head': (-14, 0, 8), 'arm_l': (-20, -20, 0), 'arm_r': (-20, 24, 0), 'fore_l': (-30, 0, 0), 'fore_r': (-30, 0, 0), '#k': (1, 0)}, 'in'), (.62, {'hips@': (0, -.06, -.58), 'spine': (4, 0, 0)}, 'out'),
        (1.0, {'hips@': (0, -.30, -.78), 'hips': (62, 6, 0), 'spine': (16, 0, 0), 'chest': (8, 4, 0), 'head': (-16, 14, 0), 'jaw': (30, 0, 0), 'arm_l': (-118, -34, 0), 'arm_r': (-96, 46, 0), 'fore_l': (-10, 0, 0), 'fore_r': (-40, 0, 0), 'fing_l': (0, 0, 0), 'fing_r': (30, 0, 0), 'twig': (-14, 0, 0), '#k': (1, 0)}, 'in'), (1.09, {'hips': (57, 6, 0), 'head': (-20, 14, 0), 'twig': (16, 0, 0)}, 'out'), (1.2, {'hips': (62, 6, 0), 'head': (-10, 16, 0), 'jaw': (18, 0, 0), 'twig': (0, 0, 0)}, 'in')]); P.apply(k); q = k['#k'][0]
    feet(P, (.06 * q, .10 * q, 0, 0), (-.06 * q, .22 * q, 0, 0))
    if q > 0:
        for s, x in SD: P.ik('thigh_' + s, 'shin_' + s, V((x * .5, .06, .20)).lerp(V((x * .58, .62, .38)), q), (x * .3, -1, -.5)); P.world('foot_' + s, 60 * q)
    if t > .6: P.ground('hips', bones=['chest', 'head', 'spine', 'jaw', 'arm_l', 'arm_r'], pct=2)
    for s, x in SD: P.clear('arm_' + s, ['fore_' + s, 'hand_' + s, 'fing_' + s], -.10)
m.action('idle', 3.6, idle, True); m.action('walk', 1.4, walk, True); m.action('attack', 1.2, attack); m.action('special', 1.5, special); m.action('hit', .4, hit); m.action('death', 1.2, death)
m.build()
