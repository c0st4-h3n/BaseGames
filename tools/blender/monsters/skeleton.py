"""mob_skeleton — Armadura Vazia: placas negras e ouro velho flutuando em torno de ninguém; halo no lugar da cabeça."""
from nkit import *
m = Model('mob_skeleton', 5); m.ao_dist = .22; m.ao_strength = .75; m.grad = (0., 1.8, .72, 1.12); m.edge = .3; m.gain = 1.15; m.rim = ('#ffe0ac', .42); R = m.rng; B = m.bone
m.glows = [((0, -.02, 1.52), '#ff2018', .24, .8), ((0, .02, 1.05), '#ff2018', .16, .5)]
SD = (('l', 1), ('r', -1))
B('root', (0, 0, 0), (0, 0, .2)); B('hips', (0, .04, .90), (0, .05, 1.04), 'root'); B('spine', (0, .05, 1.04), (0, .07, 1.22), 'hips'); B('chest', (0, .07, 1.22), (0, .0, 1.50), 'spine'); B('neck', (0, .0, 1.50), (0, -.02, 1.60), 'chest'); B('head', (0, .02, 1.74), (0, .02, 1.92), 'neck'); B('halo', (0, .03, 1.74), (0, .03, 1.9), 'head')
B('cloth_f', (0, -.12, .92), (0, -.15, .45), 'hips'); B('cloth_b', (0, .13, .94), (0, .17, .45), 'hips'); B('cape', (0, .14, 1.44), (0, .22, .9), 'chest'); B('cape2', (0, .22, .9), (0, .28, .35), 'cape')
SH, EL, WR, HD = (.27, .03, 1.44), (.37, .09, 1.14), (.41, -.03, .86), (.42, -.06, .74); HP, KN, AN, TO = (.13, .03, .90), (.15, -.04, .50), (.15, .03, .09), (.17, -.20, .03)
sx = lambda p, x: V((p[0] * x, p[1], p[2]))
for s, x in SD:
    B('arm_' + s, sx(SH, x), sx(EL, x), 'chest'); B('fore_' + s, sx(EL, x), sx(WR, x), 'arm_' + s); B('hand_' + s, sx(WR, x), sx(HD, x), 'fore_' + s)
    B('thigh_' + s, sx(HP, x), sx(KN, x), 'hips'); B('shin_' + s, sx(KN, x), sx(AN, x), 'thigh_' + s); B('foot_' + s, sx(AN, x), sx(TO, x), 'shin_' + s)
steel = lambda p, u, n: mix(mix('#222226', '#58575c', .45 + .55 * n.z + .4 * n3(p, 5)), '#a39c94', .35 * clamp(n.z - .1))
inn = lambda p, u, n: VOID
# --- peitoral: quilha afiada, cintura de vespa, gola aberta e vazia
pf = [1.12, 1, .95, 1, .92, 1, .95, 1]
m.loft([((0, .05, 1.12), .108, .088), ((0, .035, 1.24), .150, .125), ((0, .015, 1.385), .212, .162), ((0, .03, 1.48), .185, .125), ((0, .02, 1.53), .10, .09)], 'chest', steel, sides=8, up=(0, -1, 0), prof=[1.18, .96, .94, .95, 1, .95, .94, .96], cap0=False, cap1=False)
m.loft([((0, .02, 1.525), .10, .09), ((0, .015, 1.60), .125, .115), ((0, .0, 1.645), .150, .140)], 'neck', steel, sides=8, up=(0, -1, 0), cap0=False, cap1=False, prof=[.8, .95, 1.05, 1.1, 1.25, 1.1, 1.05, .95])
m.loft([((0, .02, 1.50), .06, .055), ((0, .015, 1.60), .110, .10), ((0, .0, 1.642), .142, .132)], 'neck', lambda p, u, n: ramp(u, (0, '#c01018'), (.5, '#4a060a'), (1, VOID)), sides=8, up=(0, -1, 0), cap0=True, cap1=False, mat='mat_vc~', prof=[.8, .95, 1.05, 1.1, 1.25, 1.1, 1.05, .95])
m.hull([(math.sin(a) * .058, .015 + math.cos(a) * .052, 1.555) for a in [math.radians(45 * k) for k in range(8)]] + [(0, .015, 1.60), (0, .015, 1.53)], 'neck', bglow, 'mat_glow', dissolve=0)
f = frame((0, .02, 1.36), (0, -1, 0), (0, 0, 1))
crack(m, f, [(0, .125), (0, .06), (0, -.02), (0, -.18)], .009, 'chest', col=gold, mat='mat_metal')
for x in (1, -1): crack(m, f, [(x * .01, .02), (x * .07, .055), (x * .13, .05), (x * .165, .09)], .009, 'chest', col=gold, mat='mat_metal'); crack(m, f, [(x * .01, -.07), (x * .06, -.055), (x * .11, -.085)], .007, 'chest', col=gold, mat='mat_metal')
f2 = frame((0, -.168, 1.385), (0, -1, 0), (0, 0, 1)); m.hull([f2(0, 0, .035), f2(.028, 0, 0), f2(-.028, 0, 0), f2(0, .045, 0), f2(0, -.055, 0)], 'chest', bglow, 'mat_glow', dissolve=0)
# vazio entre peitoral e bacia: só uma coluna de fios de ouro
for x in (1, 0, -1): m.tube([(x * .045, .05, 1.16), (x * .018, .045, 1.08), (x * .04, .04, .98)], .009, .009, ['chest', 'spine', 'hips'], gold, sides=3, seg=2, mat='mat_metal', cap0=False, cap1=False)
# --- cinto e escarcelas
m.loft([((0, .04, 1.00), .125, .105), ((0, .04, .95), .165, .135), ((0, .04, .87), .185, .155)], 'hips', steel, sides=8, up=(0, -1, 0), cap1=False, prof=[1.1, 1, 1, 1, 1, 1, 1, 1]); ring(m, (0, .04, .955), (0, 0, 1), .162, .014, 'hips', gold, n=8, sides=3, up=(0, -1, 0))
for s, x in SD:
    m.hull([(x * .07, -.135, .91), (x * .17, -.06, .91), (x * .20, .07, .90), (x * .075, -.165, .74), (x * .215, -.09, .72), (x * .24, .07, .76), (x * .155, -.17, .62), (x * .17, -.06, .70)], {'hips': .7, 'thigh_' + s: .3}, steel)
# tabardo carmesim (frente) e capa esfarrapada (costas)
W = lambda p: {'hips': 1.} if p.z > .86 else {'cloth_f': 1.}
drape(m, [(-.075, -.135, .93), (.075, -.135, .93)], [(-.085, -.20, .42), (.07, -.20, .33)], W, red, trim=C(AU1)); m.spike((.0, -.165, .74), (0, -.12, -1), .24, .028, .006, 'cloth_f', gold, mat='mat_metal', mid=.2)
wc = lambda p: {'chest': 1.} if p.z > 1.42 else {'cape': 1.} if p.z > .95 else {'cape2': .6, 'cape': .4} if p.z > .7 else {'cape2': 1.}
for a, x0, x1, z, c in ((0, -.17, -.21, .30, red), (1, -.06, -.09, .16, red), (2, .06, .04, .26, red), (3, .16, .20, .14, red)): m.loft([((x0, .15, 1.47), .075, .018), ((x0 * 1.1, .21, 1.18), .085, .014), (((x0 + x1) / 2 * 1.2, .24, .80), .088, .012), ((x1 * 1.3, .30, z), 0, 0)], wc, c, sides=4, up=(0, 1, .2), cap0=False)
# --- braços: placas separadas, com o vazio entre elas
def plate(a, b, r0, r1, w, col=steel, k=1.25, sd=5, up=(0, -1, 0), trim=True, sq=1.):
    a, b = V(a), V(b); d = b - a
    m.loft([(a, r0 * k, r0 * k * sq), (a + d * .22, r0, r0 * sq), (a + d * .80, r1, r1 * sq), (b, r1 * k, r1 * k * sq)], w, col, sides=sd, up=up)
for s, x in SD:
    S_, E, W_, H = (sx(p, x) for p in (SH, EL, WR, HD))
    # ombreira gótica em três lâminas
    for i, (dz, r, L) in enumerate(((.085, .125, .20), (.02, .115, .15), (-.045, .10, .12))):
        c = S_ + V((x * (.01 + .012 * i), 0, dz)); m.loft([(c + V((-x * .10, 0, .03)), .085, r * .85), (c + V((x * .0, 0, .045)), .06, r), (c + V((x * .085, 0, -.005)), .035, r * .82), (c + V((x * L, 0, -.02 if i else .10)), 0, 0)], 'arm_' + s, steel, sides=5, up=(0, 0, 1), start=0, cap0=False)
    ring(m, S_ + V((x * .055, 0, .115)), (x * .9, 0, .5), .072, .011, 'arm_' + s, gold, n=5, sides=3)
    plate(S_.lerp(E, .36), S_.lerp(E, .84), .052, .044, 'arm_' + s, sd=5)
    m.hull([E + V(p) for p in ((x * .055, .0, .05), (-x * .05, 0, .04), (0, -.05, 0), (x * .06, .02, -.045), (-x * .045, .02, -.04), (x * .02, .125, .02))], 'fore_' + s, gold, 'mat_metal')
    plate(E.lerp(W_, .20), W_ + V((0, 0, .02)), .046, .062, 'fore_' + s, k=1.15); m.spike(E.lerp(W_, .55) + V((x * .045, .02, 0)), (x * .6, .6, 1.2), .17, .05, .02, 'fore_' + s, steel); ring(m, W_ + V((0, 0, .015)), E - W_, .072, .010, 'fore_' + s, gold, n=5, sides=3)
    # pernas
    h, k, a = (sx(p, x) for p in (HP, KN, AN)); plate(h.lerp(k, .16), h.lerp(k, .84), .082, .058, 'thigh_' + s, k=1.1)
    m.hull([k + V(p) for p in ((x * .055, -.02, .05), (-x * .05, -.02, .05), (0, -.075, .10), (0, -.10, .0), (x * .05, -.03, -.05), (-x * .05, -.03, -.05), (0, .03, 0), (0, -.06, -.09))], 'shin_' + s, gold, 'mat_metal')
    plate(k.lerp(a, .18), k.lerp(a, .92), .060, .040, 'shin_' + s, k=1.12)
    m.hull([a + V(p) for p in ((x * .045, .06, .02), (-x * .045, .06, .02), (x * .05, -.05, .04), (-x * .05, -.05, .04), (x * .055, .05, -.09), (-x * .055, .05, -.09), (x * .06, -.12, -.09), (-x * .055, -.12, -.09), (x * .01, -.31, -.085))], 'foot_' + s, steel)
# --- manoplas
hand(m, sx(WR, -1) + V((0, -.005, -.02)), (-.03, -.12, -1), (.9, -.3, 0), .155, 'hand_r', th=1, curl=(1.1, 1.0), spread=.05, sides=3, lod=0, col=steel, thumb=(.7, .7))
hand(m, sx(WR, 1) + V((0, -.005, -.02)), (.1, -.25, -1), (-.9, -.4, 0), .185, 'hand_l', th=-1, curl=(.25, .35), spread=.22, lod=0, col=steel, thumb=(.8, .3))
# --- espada longa: lâmina com veio de sangue
c = sx(HD, -1) + V((.03, -.02, 0)); fd = V((.02, -1, -.08)).normalized(); up = V((0, -.08, 1)).normalized(); blade = lambda p, u, n: mix('#4b4a4e', '#efe6d6', .30 + .6 * abs(n.x) + .25 * n.z)
m.loft([(c - fd * .17, .013, .013), (c + fd * .10, .014, .014)], 'hand_r', '#3a0d12', sides=4, cap0=False, cap1=False); m.hull([c - fd * .17 + V(p) * .032 for p in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, 1.6, 0), (0, -.6, 0))], 'hand_r', gold, 'mat_metal', dissolve=0)
g = c + fd * .11; m.loft([(g + up * .19 - fd * .05, 0, 0), (g + up * .10 + fd * .015, .016, .024), (g, .022, .034), (g - up * .10 + fd * .015, .016, .024), (g - up * .19 - fd * .05, 0, 0)], 'hand_r', gold, sides=4, up=fd, mat='mat_metal')
m.loft([(g, .034, .011), (g + fd * .14, .028, .010), (g + fd * .80, .034, .009), (g + fd * .92, .026, .007), (g + fd * 1.12, 0, 0)], 'hand_r', blade, sides=4, up=(1, 0, 0), mat='mat_metal', cap0=False)
for x in (1, -1): q = [g + fd * (.06 + .78 * k) + V((x * .012, 0, 0)) for k in (0, .5, 1)]; m.add([q[0] + up * .006, q[0] - up * .006, q[1] + up * .007 + V((x * .001, 0, 0)), q[1] - up * .007 + V((x * .001, 0, 0)), q[2]], [(0, 1, 3, 2), (2, 3, 4)] if x < 0 else [(2, 3, 1, 0), (4, 3, 2)], 'hand_r', bglow, 'mat_glow')
# --- halo: aro quebrado e lâminas, flutuando onde ficaria a cabeça
o = (0, .03, 1.84); ax = (0, -1, .0); ring(m, o, ax, .150, .011, 'halo', gglow, n=14, sides=3, mat='mat_glow', arc=(28, 338)); rays(m, o, ax, .165, 'halo', gold, 8, .115, .017, alt=(1.3, .6), arc=(-125, 95)); ring(m, o, ax, .055, .007, 'halo', gold, n=5, sides=3)

# ================= animação
def feet(P, L=(0, 0, 0, 0), Rr=(0, 0, 0, 0), yaw=(10, -12)):
    for (s, x), (dx, dy, dz, pt), yw in zip(SD, (L, Rr), yaw):
        k = max(0, math.sin(math.radians(pt))) * .22 + max(0, -math.sin(math.radians(pt))) * .09; P.ik('thigh_' + s, 'shin_' + s, (x * .15 + dx, .03 + dy, .09 + dz + k), (x * .18, -1, 0)); P.world('foot_' + s, pt, 0, yw)
# guarda solene: ereta, espada baixa apontada para o alvo, mão esquerda aberta
GUARD = {'hips': (2, 0, -16), 'spine': (4, 0, 4), 'chest': (4, 0, 6), 'neck': (0, 0, 4), 'head': (4, 0, 4), 'arm_r': (16, 14, 0), 'fore_r': (-40, 0, 8), 'hand_r': (34, 0, 0), 'arm_l': (-8, -16, 0), 'fore_l': (-34, 0, -20), 'hand_l': (-10, 0, 0), 'hips@': (0, 0, -.035), 'cape': (-2, 0, 0)}
def add(P, d, k=1.): P.apply(d, k)
def drift(P, t, T, k=1.):  # placas flutuam: respiram para fora e para dentro
    for b, ph, d in (('chest', 0, (0, 0, .014)), ('neck', -.12, (0, 0, .012)), ('halo', -.25, (0, 0, .020)), ('fore_l', .1, (.008, 0, -.010)), ('fore_r', .3, (-.008, 0, -.010)), ('hand_l', .2, (0, 0, -.010)), ('hand_r', .4, (0, 0, -.006))): P.loc(b, *(V(d) * k * S(t, T, ph)))
def idle(P, t):
    T = 2.6; b = S(t, T); add(P, GUARD); drift(P, t, T)
    P.apply({'hips@': (.012 * S(t, T, .1), 0, .008 * b), 'spine': (1.2 * b, 0, 0), 'chest': (1.5 * S(t, T, -.08), 0, 2.5 * S(t, T, .2)), 'halo': (3 * S(t, T, -.2), 14 * S(t, T, .1), 5 * S(t, T, .15)), 'arm_r': (3 * S(t, T, -.12), 0, 0), 'fore_r': (3 * S(t, T, -.2), 0, 0), 'arm_l': (3 * S(t, T, -.1), 0, 0), 'hand_l': (6 * S(t, T, -.2), 0, 0), 'cloth_f': (3 * S(t, T, -.2), 0, 0), 'cape': (3 * S(t, T, -.2), 2 * S(t, T, .1), 0), 'cape2': (5 * S(t, T, -.38), 3 * S(t, T, -.1), 0)})
    feet(P, (.03, -.13, 0, 0), (-.04, .15, 0, 0))
def gait(ph, stride, lift, st):
    ph %= 1
    if ph < st: k = ph / st; return (0, lerp(-stride / 2, stride / 2, k), 0, max(-14 * (1 - k * 7), 0 if k < .65 else 42 * ((k - .65) / .35) ** 2))
    k = (ph - st) / (1 - st); return (0, lerp(stride / 2, -stride / 2, sm(k)), lift * math.sin(math.pi * k), lerp(42, -16, sm(k)))
def walk(P, t):
    T = .9; p = t / T; add(P, GUARD, .8); drift(P, t, T, .8)
    P.apply({'hips@': (.022 * S(t, T, .02), 0, -.02 + .024 * S(t, T, .13, 2)), 'hips': (4, 3 * S(t, T, .02), 10 * S(t, T, .22)), 'spine': (2, -3 * S(t, T), -7 * S(t, T, .22)), 'chest': (2 * S(t, T, .1, 2), -2 * S(t, T, .02), -10 * S(t, T, .20)), 'halo': (-10 + 4 * S(t, T, .2, 2), 6 * S(t, T, .1), 6 * S(t, T, .2)), 'arm_r': (16 * S(t, T, .22), 0, 0), 'fore_r': (-6 + 7 * S(t, T, .14), 0, 0), 'arm_l': (-20 * S(t, T, .22), 0, 0), 'fore_l': (-8 * S(t, T, .12), 0, 0), 'cloth_f': (-9 + 9 * S(t, T, .0, 2), 0, 5 * S(t, T)), 'cape': (20 + 4 * S(t, T, .3, 2), 0, -4 * S(t, T)), 'cape2': (12 + 9 * S(t, T, .12, 2), 0, -6 * S(t, T, -.15))})
    feet(P, gait(p, .60, .12, .56), gait(p + .5, .60, .11, .56))
def attack(P, t):
    g = GUARD; k = keys(t, [(0, dict(g, **{'#l': (-.13, 0), '#r': (.15, 0)})),
        (.24, {'hips@': (-.03, .09, -.03), 'hips': (-4, 0, -36), 'spine': (-8, 0, -14), 'chest': (-14, -6, -24), 'neck': (0, 0, 14), 'head': (-4, 0, 38), 'halo@': (0, .04, .05), 'arm_r': (-146, 26, 0), 'fore_r': (-52, 0, 0), 'fore_r@': (0, 0, .03), 'hand_r': (92, 0, 0), 'arm_l': (-62, -10, 0), 'fore_l': (-30, 0, -20), 'hand_l': (-20, 0, 0), 'cape': (-6, 0, 0), '#l': (-.16, .10), '#r': (.16, 0)}, 'out'),
        (.32, {'arm_r': (-152, 26, 0), 'chest': (-16, -6, -27)}, 'lin'),
        (.42, {'hips@': (.02, -.22, -.15), 'hips': (14, 0, 16), 'spine': (20, 0, 12), 'chest': (26, 6, 20), 'neck': (-14, 0, -6), 'head': (-10, 0, -22), 'halo@': (0, -.06, 0), 'arm_r': (-92, -6, 0), 'fore_r': (-14, 0, 0), 'fore_r@': (0, -.05, 0), 'hand_r': (58, 0, 0), 'hand_r@': (0, -.05, 0), 'arm_l': (22, -36, 0), 'fore_l': (-30, 0, 0), 'cloth_f': (16, 0, 0), 'cape': (30, 0, 0), 'cape2': (22, 0, 0), '#l': (-.44, 0), '#r': (.24, 0)}, 'hard'),
        (.50, {'hips@': (.02, -.23, -.18), 'spine': (24, 0, 14), 'chest': (31, 6, 24), 'arm_r': (-78, -12, 0), 'fore_r': (-10, 0, 0), 'hand_r': (32, 0, 0), 'cape': (14, 0, 0), 'cape2': (34, 0, 0), '#l': (-.44, 0), '#r': (.24, 0)}, 'out'),
        (.62, {'cape': (4, 0, 0), 'cape2': (6, 0, 0), '#l': (-.44, 0)}), (.95, dict(g, **{'cloth_f': (0, 0, 0), 'cape2': (0, 0, 0), 'fore_r@': (0, 0, 0), 'hand_r@': (0, 0, 0), 'halo@': (0, 0, 0), '#l': (-.13, 0), '#r': (.15, 0)}))]); P.apply(k)
    (ly, lz), (ry, rz) = k['#l'], k['#r']; w = .08 * math.sin(math.pi * clamp((t - .66) / .22)); feet(P, (.03, ly, lz + w, -20 * min(1, lz * 10)), (-.04, ry, rz, 34 * sm((ry - .16) / .08)))
def hit(P, t):  # as placas se separam num tranco e voltam
    g = GUARD; z = (0, 0, 0); P.apply(keys(t, [(0, g), (.07, {'hips@': (0, .10, -.03), 'hips': (-8, 0, -4), 'spine': (-10, 0, 10), 'chest': (-16, 8, 22), 'chest@': (0, .05, .05), 'neck@': (0, .06, .04), 'halo@': (0, .14, .06), 'halo': (-34, 20, 24), 'arm_r': (-20, 40, 0), 'arm_r@': (-.06, .03, .02), 'fore_r': (-40, 0, 0), 'fore_r@': (-.05, 0, 0), 'arm_l': (-30, -46, 0), 'arm_l@': (.07, .04, .02), 'fore_l@': (.06, .02, 0), 'cloth_f': (-22, 0, 0), 'cape': (-10, 0, 0), 'cape2': (22, 0, 0)}, 'out'), (.33, dict(g, **{'cloth_f': z, 'cape2': z, 'halo': z, 'chest@': z, 'neck@': z, 'halo@': z, 'arm_r@': z, 'fore_r@': z, 'arm_l@': z, 'fore_l@': z}))])); feet(P, (.03, -.13, 0, 0), (-.04, .15, 0, 0))
def death(P, t):
    k = keys(t, [(0, GUARD), (.12, {'hips@': (0, .05, 0), 'spine': (-14, 0, 0), 'chest': (-20, 0, 0), 'arm_l': (-20, -70, 0), 'arm_r': (-20, 70, 0)}, 'out')]); P.apply(k); feet(P, (.03, -.13, 0, 0), (-.04, .15, 0, 0))
    G0 = {b: P.pt(b, m.bones[b][0]) for b in m.bones}
    parts = [('hips', .22, (0, .1, 0), .16, (14, 0, 20)), ('spine', .20, (.05, .05, .2), .10, (80, 0, 50)), ('chest', .19, (0, .25, .5), .20, (-72, 14, 25)), ('neck', .16, (.1, .5, .8), .10, (-60, 0, 30)), ('arm_l', .15, (.45, -.1, .7), .17, (70, 60, 40)), ('fore_l', .15, (.55, -.25, .6), .12, (-20, 82, 10)), ('hand_l', .16, (.5, -.5, .8), .05, (80, 0, 60)), ('arm_r', .14, (-.4, .1, .7), .13, (80, 0, -50)), ('fore_r', .15, (-.45, -.3, .7), .08, (85, 0, 30)), ('hand_r', .14, (-.35, -.1, .9), .05, (0, 88, -42)),
             ('thigh_l', .30, (.35, -.3, 0), .08, (82, 0, 50)), ('shin_l', .32, (.4, -.5, .2), .07, (86, 0, 110)), ('foot_l', .30, (.2, -.2, .1), .09, (0, 0, 30)), ('thigh_r', .28, (-.4, -.1, 0), .08, (84, 0, -70)), ('shin_r', .31, (-.5, -.35, .2), .08, (86, 0, -20)), ('foot_r', .30, (-.2, .1, .1), .09, (0, 0, -40)), ('cloth_f', .24, (0, -.4, 0), .03, (80, 0, 10)), ('cape', .22, (.1, .4, 0), .16, (86, 0, 10))]
    for b, t0, v, zf, r in parts:
        if t <= t0: continue
        p, sp = fall(t, t0, G0[b], v, zf, .28); P.place(b, p, r, sm(clamp(sp / .34)) if sp < .34 else 1.)
    if t > .22: P.rot('cape2', x=10 * sm((t - .22) / .3))
    # o halo fica no ar um instante, cai e assenta girando como moeda
    if t > .12:
        k = sm((t - .55) / .35); w = math.exp(-5 * max(0, t - .78)) * sm((t - .5) / .2) * sm((1.18 - t) / .3); z = 1.74 + .05 * math.sin((t - .12) * 7) - (1.70 * clamp((t - .45) / .33) ** 2); a = 900 * (t - .5); P.place('halo', (.0, -.10 - .22 * k, max(z, .035 + .12 * w)), (88 * k + 30 * w * math.sin(math.radians(a)), 30 * w * math.cos(math.radians(a)), 200 * k), 1.)
m.action('idle', 2.6, idle, True); m.action('walk', .9, walk, True); m.action('attack', .97, attack); m.action('hit', .34, hit); m.action('death', 1.2, death)
m.build()
