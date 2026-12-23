"""mob_morvak — Morvak, o Colosso Oco (chefe): colosso de pedra negra e ouro, buraco perfeito atravessando a cabeça, halo de
lâminas girando, coração de sangue no peito aberto, seis braços. Direita (-X) = braço-clava; esquerda (+X) = grande mão."""
from nkit import *
m = Model('mob_morvak', 42); m.gain = 1.2; m.ao_dist = 1.0; m.ao_strength = .78; m.grad = (0., 5.6, .66, 1.16); m.edge = .32; m.rim = ('#ffe0a8', .42); R = m.rng; B = m.bone
HE = V((0, -.42, 3.46)); m.glows = [(HE, '#ff1c14', 1.35, 1.0), ((0, -.30, 5.2), '#ffb040', .62, .35), ((0, .35, 5.05), '#ffb040', 1.0, .22)]
SD = (('l', 1), ('r', -1)); sx = lambda p, x: V((p[0] * x, p[1], p[2]))
B('root', (0, 0, 0), (0, 0, .6)); B('hips', (0, .30, 2.0), (0, .28, 2.6), 'root'); B('spine', (0, .28, 2.55), (0, .20, 3.1), 'hips'); B('chest', (0, .20, 3.05), (0, -.05, 4.3), 'spine')
B('heart', HE, HE + V((0, 0, .3)), 'chest'); B('neck', (0, .0, 4.35), (0, -.20, 4.70), 'chest'); B('head', (0, -.20, 4.70), (0, -.30, 5.9), 'neck'); B('jaw', (0, -.32, 4.72), (0, -.34, 4.40), 'head')
B('rib_l', (.80, -.20, 3.45), (.25, -.75, 3.45), 'chest'); B('rib_r', (-.80, -.20, 3.45), (-.25, -.75, 3.45), 'chest'); B('hump', (0, .55, 4.2), (0, .65, 5.0), 'chest'); HC = V((0, .62, 4.98)); B('halo', HC, HC + V((0, 0, .8)), 'hump')
SHl, ELl, WRl, HDl = V((1.42, .05, 4.10)), V((2.15, .30, 2.85)), V((2.22, -.35, 1.62)), V((2.22, -.55, 1.15))
SHr, ELr, WRr, HDr = V((-1.42, .05, 4.18)), V((-2.15, .25, 3.00)), V((-2.35, -.25, 1.95)), V((-2.40, -.45, .55))
B('arm_l', SHl, ELl, 'chest'); B('fore_l', ELl, WRl, 'arm_l'); B('hand_l', WRl, HDl, 'fore_l'); B('arm_r', SHr, ELr, 'chest'); B('fore_r', ELr, WRr, 'arm_r'); B('club', WRr, HDr, 'fore_r')
HS, FD = 1.38, V((0, -.30, -1)).normalized(); hf = frame(WRl, (0, 1, 0), FD)
for i, dx in enumerate((-.135, -.045, .09)): p = hf(dx * HS, .35 * HS, 0); B(f'fing_{i}', p, p + FD * .7, 'hand_l')
p = hf(-.13 * HS, .10 * HS, 0); B('thumb', p, p + V((-.4, -.1, -.4)), 'hand_l')
HP, KN, AN = V((.56, .28, 2.05)), V((.80, -.08, 1.15)), V((.88, .12, .36))
for s, x in SD: B('thigh_' + s, sx(HP, x), sx(KN, x), 'hips'); B('shin_' + s, sx(KN, x), sx(AN, x), 'thigh_' + s); B('foot_' + s, sx(AN, x), sx((.92, -.5, .1), x), 'shin_' + s)
B('hang_f', (0, -.32, 2.05), (0, -.45, 1.1), 'hips'); B('hang_b', (0, .75, 2.2), (0, .9, 1.1), 'hips'); B('flag', (-1.55, .50, 4.55), (-1.75, .75, 3.4), 'arm_r')
BS, BE, BW = V((.80, .55, 4.05)), V((1.72, .95, 4.42)), V((1.98, .52, 5.42)); LS, LE, LW = V((.60, -.02, 2.98)), V((1.18, -.42, 2.52)), V((.50, -1.16, 2.74))
for s, x in SD: B('bup_' + s, sx(BS, x), sx(BE, x), 'chest'); B('bfo_' + s, sx(BE, x), sx(BW, x), 'bup_' + s); B('low_' + s, sx(LS, x), sx(LE, x), 'chest'); B('lfo_' + s, sx(LE, x), sx(LW, x), 'low_' + s)
# --- cores
def stone(p, u, n): return mix(mix('#1f1f24', '#4d4b51', .42 + .5 * n.z + .55 * n3(p, 1.6)), '#a39a92', .38 * clamp(n.z - .25) + .14 * clamp(n3(p, 4)))
dark = lambda p, u, n: mix('#19181c', '#38363c', .45 + .4 * n.z + .4 * n3(p, 3))
bonec = lambda p, u, n: mix(flesh(0)(p, u, n), BO2, .25)
G_ = dict(mat='mat_metal')
# ============ TRONCO: cintura estreita, nicho ogival no peito
m.loft([((0, .30, 1.72), .50, .40), ((0, .30, 1.98), .74, .54), ((0, .28, 2.22), .66, .50), ((0, .26, 2.52), .46, .38)], ['hips', 'spine'], stone, sides=10, up=(0, -1, 0), prof=[1.1, .94] * 5, jit=.1)
ring(m, (0, .29, 2.30), (0, 0, 1), .60, .055, 'hips', gold, n=10, sides=3, up=(0, -1, 0), ty=.08)
CH = [(2.50, .25, .44, .36), (2.70, .22, .56, .46), (2.95, .17, .78, .62), (3.30, .10, 1.06, .80), (3.68, .06, 1.24, .88), (3.98, .06, 1.24, .84), (4.22, .09, 1.02, .72), (4.40, .12, .66, .52)]
HOLE = (0, 0, 27, 37, 36, 28, 0, 0); NC = 11; vs, us, fs = [], [], []
for r_, ((z, y, rx, ry), h_) in enumerate(zip(CH, HOLE)):
    for i in range(NC + 1): a = math.radians(lerp(h_, 360 - h_, i / NC)); q = 1 if i in (0, NC) else (1.05, .97)[i % 2]; vs.append(V((math.sin(a) * rx * q, y - math.cos(a) * ry * q, z))); us.append(r_ / 7)
for r_ in range(7):
    for i in range(NC): a = r_ * (NC + 1) + i; fs.append((a, a + 1, a + NC + 2, a + NC + 1))
m.add(vs, fs, ['spine', 'chest'], stone, us=us, jit=.12); m.add([V((math.sin(t) * .66, .12 - math.cos(t) * .52, 4.40)) for t in [2 * math.pi * k / 8 for k in range(8)]] + [V((0, .1, 4.46))], [(k, (k + 1) % 8, 8) for k in range(8)], 'chest', stone)
cav = lambda p, u, n: mix('#0d0506', '#4a0a0e', .45 + .5 * n3(p, 3))
m.loft([((0, .16, 2.70), .26, .2), ((0, .10, 2.94), .60, .46), ((0, .06, 3.42), .86, .62), ((0, .04, 3.84), .84, .60), ((0, .0, 4.18), .30, .3)], 'chest', cav, sides=8, up=(0, -1, 0), start=math.pi / 8, mat='mat_vc~', skip=lambda i, k: k in (0, 7), axis=(0, 0, 1), jit=.15)
def SF(a, z, off=0.):
    for (z0, y0, x0, r0), (z1, y1, x1, r1) in zip(CH, CH[1:]):
        if z <= z1 or z1 == CH[-1][0]: f = clamp((z - z0) / (z1 - z0)); y, rx, ry = lerp(y0, y1, f), lerp(x0, x1, f), lerp(r0, r1, f); a = math.radians(a); return V((math.sin(a) * (rx + off), y - math.cos(a) * (ry + off), z))
for x in (1, -1):  # moldura ogival em ouro
    q = [SF(x * a, z, .035) for a, z in ((0, 4.34), (0, 4.22), (16, 4.10), (28, 3.98), (36, 3.68), (37, 3.30), (27, 2.95), (0, 2.70), (0, 2.56))]; m.loft([(p, r, r * 1.2) for p, r in zip(q, (0, .055, .06, .06, .06, .06, .06, .06, 0))], 'chest', gold, sides=3, up=(0, -1, 0), cap0=False, cap1=False, **G_)
# ============ CORAÇÃO de sangue, cingido por espinhos de ouro
m.ico(HE, (.36, .28, .46), 'heart', lambda p, u, n: mix(mix('#5a0208', '#f0101a', clamp(.42 + .55 * n.z - .25 * n.y + .9 * n3(p, 4))), '#ff7a50', .55 * clamp(n.z - .35 + n3(p, 6))), sub=2, amp=.12, mat='mat_glow')
for d, L, r in (((.45, -.1, 1), .34, .09), ((-.35, .1, 1), .40, .10), ((.05, .2, 1), .30, .07)): m.spike(HE + V(d).normalized() * .24, d, L, r, r, 'heart', (BL1, BL0), mat='mat_glow')
ring(m, HE + V((0, 0, -.02)), (.35, -.25, 1), .40, .024, 'heart', gold, n=8, sides=3, wob=.08); rays(m, HE + V((0, 0, -.02)), (.35, -.25, 1), .41, 'heart', gold, 5, .19, .034)
for (a, z), b in (((70, 3.75), (.05, .1)), ((-68, 3.80), (-.05, .1)), ((58, 3.02), (.1, -.1)), ((-60, 3.10), (-.1, -.1))):
    e = SF(a, z, -.06); q = HE + V((b[0] * 1.6, 0, b[1] * 2.)); m.tube([q, q.lerp(e, .5) + V((R.uniform(-.1, .1), .06, R.uniform(-.12, .12))), e], .055, .022, lambda p, q=q: {'heart': 1.} if (p - q).length < .06 else {'chest': 1.}, (BL1, BL0), sides=3, seg=4, mat='mat_glow', cap0=False, cap1=False)
# costelas: nervuras de abóbada com ponta de ouro; abrem no enrage
for s, x in SD:
    for i, (z, r, tip) in enumerate(((3.92, .085, .17), (3.54, .095, .27), (3.16, .085, .20))):
        a0, a1, a2 = SF(x * 62, z + .16, -.02), SF(x * 44, z + .08, .13), SF(x * 26, z - .03, .19); a3 = V((x * tip, a2.y - .03, z - .20)); m.tube([a0, a1, a2, a3], r, 0., 'rib_' + s, lambda p, u, n: mix(stone(p, u, n), BO1, .55 * sm((u - .25) / .5)), sides=4, seg=4, cap0=False); d = (a3 - a2).normalized(); m.spike(a3 - d * .16, d + V((0, -.1, -.3)), .28, .055, .045, 'rib_' + s, gold, side=(0, 0, 1), **G_)
# veios de ouro na pedra
for path, w_ in (([(150, 4.0), (165, 3.7), (155, 3.4), (172, 3.1)], .028),):
    m.tube([SF(a, z, .035) for a, z in path], w_, .008, 'chest', gglow, sides=3, seg=len(path) + 1, mat='mat_glow', cap0=False, cap1=False)
# espinhaço: lâminas de pedra
for i, (y, z) in enumerate(((.92, 3.90), (1.00, 3.50), (.88, 3.08), (.72, 2.68))): m.spike((0, y - .16, z), (0, 1, .75 - .1 * i), .62 - .08 * i, .22, .10, 'chest' if i < 2 else 'spine', stone, side=(0, -.6, 1))
# ============ PESCOÇO E CABEÇA: monólito ogival com um buraco perfeito
m.loft([((0, .08, 4.30), .50, .42), ((0, -.02, 4.46), .30, .28), ((0, -.12, 4.62), .20, .20), ((0, -.20, 4.78), .22, .16)], ['chest', 'neck', 'head'], dark, sides=8, up=(0, -1, 0), prof=[1.1, .9] * 4, cap0=False)
ring(m, (0, .03, 4.42), (0, -.25, 1), .40, .045, 'neck', gold, n=9, sides=3, up=(0, -1, 0), ty=.05); rays(m, (0, .03, 4.42), (0, -.25, 1), .42, 'neck', gold, 5, .28, .045, up=(0, -1, 0), arc=(-100, 100))
HK, HR, NH = V((0, -.32, 5.20)), .335, 20
def outl(a):  # contorno: ogiva no alto, queixo truncado em baixo (o caco do queixo é outro osso)
    c, s_ = math.cos(a), math.sin(a); r = .56 + (.30 * max(0, c) ** 5) + .02 * max(0, -c); return r * (1 - .07 * abs(s_) ** 3)
rows = ((HR, -.150), (HR + .055, -.215), (None, -.120), (1., .02), (None, .16), (HR + .02, .20)); vs, us = [], []
for j, (r, y) in enumerate(rows):
    for i in range(NH): a = 2 * math.pi * i / NH; o = outl(a); rr = r if r and r != 1. else o if r == 1. else lerp(HR, o, .72); vs.append(HK + V((math.sin(a) * rr, y, math.cos(a) * rr))); us.append(j / 5)
fs = [(j * NH + i, ((j + 1) % 6) * NH + i, ((j + 1) % 6) * NH + (i + 1) % NH, j * NH + (i + 1) % NH) for j in range(6) for i in range(NH)]
hs = lambda p, u, n: mix(stone(p, u, n), '#0a0608', .0) if (p - HK).length > HR + .02 else mix('#2a1210', '#5a3410', .4)
m.add(vs, [tuple(reversed(f_)) for f_ in fs], 'head', stone, us=us, cols=[None] * (5 * NH) + ['#1a0d08'] * NH)
ring(m, HK + V((0, -.175, 0)), (0, -1, 0), HR + .012, .026, 'head', gglow, n=NH, sides=3, mat='mat_glow')
f = frame(HK, (0, -1, 0), (0, 0, 1))
for a0, L in ((38, 0), (130, 0), (-62, 0), (-140, 0)):  # rachaduras de ouro que saem do buraco
    a = math.radians(a0); o = outl(a); crack(m, f, [(math.sin(a + da) * r, math.cos(a + da) * r) for r, da in ((HR + .06, 0), (lerp(HR, o, .45), .10), (lerp(HR, o, .72), -.02), (lerp(HR, o, .9), .06))], .017, 'head', col=gold, mat='mat_metal', off=.004)
for i, (a, L) in enumerate(((0, .42), (26, .30), (-26, .30), (50, .24), (-50, .24), (74, .17), (-74, .17))): t = math.radians(a); d = V((math.sin(t), 0, math.cos(t))); m.spike(HK + d * (outl(t) - .05) + V((0, .02, 0)), d + V((0, 0, .35)), L, .075, .05, 'head', gold, side=(math.cos(t), 0, -math.sin(t)), **G_)
# queixo: caco flutuante com lágrima de sangue
m.hull([HK + V(p) for p in ((-.24, .05, -.63), (.24, .05, -.63), (-.20, -.15, -.62), (.20, -.15, -.62), (0, -.20, -.60), (0, -.12, -.98), (0, .02, -.92), (-.13, -.12, -.80), (.13, -.12, -.80))], 'jaw', stone); m.hull([HK + V(p) for p in ((-.16, .0, -.605), (.16, .0, -.605), (0, -.13, -.60), (0, .07, -.60), (0, -.03, -.55), (0, -.03, -.66))], 'jaw', bglow, 'mat_glow', dissolve=0)
# ============ HALO de lâminas (gira: 12 lâminas, 30° de simetria)
ring(m, HC, (0, -1, 0), 1.12, .050, 'halo', gold, n=18, sides=3, ty=.05, **G_); ring(m, HC + V((0, -.02, 0)), (0, -1, 0), .985, .018, 'halo', gglow, n=18, sides=3, mat='mat_glow')
f = frame(HC, (0, -1, 0), (0, 0, 1))
for i in range(12):
    a = math.radians(30 * i); d = f.x * math.sin(a) + f.y * math.cos(a); s_ = f.z.cross(d); L = .58 if i % 2 == 0 else .32; p0 = HC + d * 1.08; m.loft([(p0, .075, .030), (p0 + d * L * .35 + s_ * .02, .105 if L > .4 else .075, .024), (p0 + d * L * 1.05 + s_ * .16, 0, 0)], 'halo', lambda p, u, n: ramp(u, (0, AU1), (.35, '#6a6468'), (1, BO2)), sides=4, up=(0, -1, 0), start=math.pi / 2, cap0=False, **G_)
m.hull([(x * .34, y, z) for x in (1, -1) for y, z in ((.42, 4.34), (.86, 4.10), (.60, 3.9), (.70, 4.40))], 'hump', stone)
# ============ OMBROS: contrafortes com pináculos e velas
for s, x, S_ in (('l', 1, SHl), ('r', -1, SHr)):
    for i, (dx, z, rx, L) in enumerate(((.0, .34, .52, .62), (.10, .10, .48, .52), (.20, -.14, .42, .42))): c = S_ + V((x * dx, 0, z)); m.loft([(c + V((-x * .44, 0, .10)), .40, rx * .86), (c + V((-x * .02, 0, .16)), .26, rx), (c + V((x * .30, 0, .02)), .15, rx * .84), (c + V((x * L, 0, -.22)), 0, 0)], 'arm_' + s, stone, sides=5, up=(0, 0, 1), start=0, cap0=False); e = c + V((x * .30, 0, .02))
    ring(m, S_ + V((x * .24, 0, .42)), (x * .95, 0, .32), .30, .032, 'arm_' + s, gold, n=8, sides=3, up=(0, 0, 1))
    for (dx, dy, r, h) in ((-.10, -.30, .055, .22), (.24, -.22, .050, .17)): candle(m, S_ + V((x * dx, dy, .36 - abs(dx) * .3)), r, h, 'arm_' + s, 1.15)
# ============ BRAÇO ESQUERDO: a grande mão
A, E, W = SHl, ELl, WRl
m.loft([((.78, .06, 3.98), .36, .38), (A + V((.04, 0, -.10)), .40, .42), (A.lerp(E, .45), .27, .29), (A.lerp(E, .86), .20, .21), (E + V((.03, .03, 0)), .25, .25), (E.lerp(W, .30), .25, .27), (E.lerp(W, .80), .16, .17), (W, .17, .16)], ['chest', 'arm_l', 'fore_l'], stone, sides=7, prof=[1.08, .95, 1.02, .95, 1.05, .95, 1.0], jit=.1)
for u, r_, b in ((.52, .285, 'arm_l'),): ring(m, A.lerp(E, u), E - A, r_, .04, b, gold, n=9, sides=3, ty=.055)
ring(m, E.lerp(W, .80), W - E, .19, .045, 'fore_l', gold, n=9, sides=3, ty=.09); m.spike(E + V((.02, .14, .05)), (.25, 1, .55), .62, .20, .11, 'fore_l', gold, side=(1, 0, 0), **G_)
hand(m, W, FD, (0, 1, 0), HS, 'hand_l', th=-1, curl=(.10, .28), spread=.20, lod=1, col=lambda p, u, n: mix(stone(p, u, n), BO1, .30 * sm((u - .3) / .6)), wf=['fing_0', 'fing_1', 'fing_2', 'fing_2', 'thumb'], nail=gold, thumb=(.95, .25), sides=5)
g0 = frame(hf(0, .19 * HS, -.075 * HS), (0, -1, 0), (0, 0, 1)); m.hull([g0(0, 0, .05), g0(0, 0, -.05)] + [g0(math.sin(a) * .10, math.cos(a) * .10) for a in [k * math.pi / 3 for k in range(6)]], 'hand_l', gold, 'mat_metal', dissolve=0)
# ============ BRAÇO-CLAVA (direito): pináculo invertido, cintado de ouro, com flanges
A, E, W = SHr, ELr, WRr
m.loft([((-.78, .06, 4.04), .40, .42), (A + V((-.02, 0, -.08)), .46, .48), (A.lerp(E, .42), .36, .38), (A.lerp(E, .82), .29, .30), (E + V((-.03, .04, 0)), .35, .35), (E.lerp(W, .45), .34, .34), (W, .30, .30)], ['chest', 'arm_r', 'fore_r'], stone, sides=8, prof=[1.07, .95] * 4, jit=.1)
ring(m, A.lerp(E, .60), E - A, .37, .045, 'arm_r', gold, n=9, sides=3, ty=.06); m.spike(E + V((-.02, .20, .05)), (-.25, 1, .55), .66, .24, .13, 'fore_r', gold, side=(1, 0, 0), **G_)
cd = V((-.03, -.15, -1)).normalized(); C0 = W + V((0, 0, .06)); cp = lambda L: C0 + cd * L
m.loft([(cp(-.10), .31, .31), (cp(.14), .40, .40), (cp(.18), .33, .33), (cp(.55), .40, .40), (cp(1.05), .56, .56), (cp(1.35), .50, .50), (cp(1.62), .26, .26), (cp(1.80), 0, 0)], 'club', stone, sides=8, up=(0, -1, 0), prof=[1.06, .94] * 4, cap0=False, jit=.1)
for L, r_, tr in ((.16, .40, .05), (1.22, .565, .055)): ring(m, cp(L), cd, r_, tr, 'club', gold, n=8, sides=3, up=(0, -1, 0), ty=tr * 1.5)
f = frame(cp(.92), cd, (0, -1, 0))
for i in range(6): a = 2 * math.pi * (i + .5) / 6; d = f.x * math.sin(a) + f.y * math.cos(a); m.hull([cp(.66) + d * .38, cp(1.18) + d * .48, cp(.86) + d * (.78 if i % 2 else .70), cp(1.02) + d * (.76 if i % 2 else .66)] + [cp(.92) + d * .42 + d.cross(cd) * w_ for w_ in (.07, -.07)], 'club', lambda p, u, n: mix(mix('#3a383d', '#8b8480', .5 + .5 * n.z), BO2, .35 * clamp(((p - C0).cross(cd)).length - .5) * 2), 'mat_metal')
for i in range(3): a = 2 * math.pi * i / 3 + .0; d = f.x * math.sin(a) + f.y * math.cos(a); s_ = d.cross(cd); m.tube([cp(.24) + d * .355, cp(.42) + d * .385 + s_ * .05, cp(.60) + d * .435 - s_ * .03, cp(.98) + d * .565 + s_ * .03, cp(1.16) + d * .56], .035, .012, 'club', bglow, sides=3, seg=5, mat='mat_glow', cap0=False, cap1=False)
# ============ BRAÇOS DE BÊNÇÃO (altos, de osso) e BRAÇOS DE OFERTA (baixos)
for s, x in SD:
    a, e, w = sx(BS, x), sx(BE, x), sx(BW, x)
    m.loft([(a - V((x * .20, 0, -.03)), .17, .19), (a.lerp(e, .5), .13, .14), (e + V((x * .02, .02, -.04)), .125, .125), (e.lerp(w, .28), .14, .13), (e.lerp(w, .62), .12, .11)], ['chest', 'bup_' + s, 'bfo_' + s], stone, sides=4, up=(0, -1, 0), cap0=False); ring(m, e.lerp(w, .62), w - e, .125, .03, 'bfo_' + s, gold, n=6, sides=3, ty=.05)
    m.loft([(e.lerp(w, .60), .095, .09), (e.lerp(w, .85), .070, .065), (w, .070, .055)], 'bfo_' + s, bonec, sides=5, up=(0, -1, 0), cap0=False, cap1=False); hand(m, w, (-x * .10, -.10, 1), (-x * .25, -1, 0), .82, 'bfo_' + s, th=x if 0 else -x, curl=(.04, .08), curls={2: (1.35, 1.35), 3: (1.45, 1.35)}, spread=.05, lod=0, col=bonec, thumb=(.65, .30))
    a, e, w = sx(LS, x), sx(LE, x), sx(LW, x); m.loft([(a - V((x * .16, -.10, 0)), .13, .14), (a.lerp(e, .5), .105, .11), (e, .095, .095), (e.lerp(w, .45), .085, .08)], ['chest', 'low_' + s, 'lfo_' + s], stone, sides=4, cap0=False); ring(m, e.lerp(w, .45), w - e, .09, .024, 'lfo_' + s, gold, n=5, sides=3, ty=.04); m.loft([(e.lerp(w, .42), .068, .064), (w, .050, .042)], 'lfo_' + s, bonec, sides=4, cap0=False, cap1=False)
    hand(m, w, (-x * .85, -.42, .22), (-x * .15, -.25, 1), .60, 'lfo_' + s, th=-x if 0 else x, curl=(.18, .30), spread=.18, lod=0, col=bonec, thumb=(.8, .35))
# ============ PERNAS: pilares de catedral
for s, x in SD:
    H, K, A_ = sx(HP, x), sx(KN, x), sx(AN, x); W_ = ['thigh_' + s, 'shin_' + s, 'foot_' + s]
    m.loft([(H + V((-x * .10, 0, .22)), .34, .38), (H + V((x * .06, -.02, -.12)), .40, .44), (H.lerp(K, .70), .29, .31), (K + V((0, 0, .02)), .30, .31), (K.lerp(A_, .35), .31, .34), (A_ + V((0, .02, .10)), .24, .25), (A_ + V((0, .0, -.10)), .36, .38), (A_ + V((0, .0, -.12)), .46, .50), (A_ + V((0, .0, -.36)), .50, .54)], W_, stone, sides=7, up=(0, -1, 0), jit=.1)
    m.hull([K + V((x * a, b, c)) for a, b, c in ((-.22, -.26, .16), (.22, -.26, .16), (0, -.30, .46), (0, -.44, .08), (-.17, -.26, -.18), (.17, -.26, -.18), (0, -.30, -.44))], 'shin_' + s, gold, 'mat_metal'); ring(m, A_ + V((0, .01, .10)), (0, 0, 1), .27, .038, 'shin_' + s, gold, n=8, sides=3, up=(0, -1, 0), ty=.06)
    for a in (0,): t = math.radians(a); d = V((math.sin(t), -math.cos(t), 0)); m.loft([(A_ + d * .24 + V((0, 0, -.02)), .20, .22), (A_ + d * .66 + V((0, 0, -.22)), .15, .13), (A_ + d * 1.10 + V((0, 0, -.345)), 0, 0)], 'foot_' + s, stone, sides=4, up=(0, 0, 1), cap0=False)
    # escarcelas longas
    for a, L in ((50, 1.45), (112, 1.35)): t = math.radians(a) * x; d = V((math.sin(t), -math.cos(t), 0)); q = V((0, .29, 2.30)) + V((d.x * .60, d.y * .50, 0)); t_ = V((d.y, -d.x, 0)); m.loft([(q, .22, .05), (q + d * .24 + V((0, 0, -.40)), .33, .06), (q + d * .36 + V((0, 0, -L * .72)), .27, .05), (q + d * .38 + V((0, 0, -L)), 0, 0)], {'hips': .65, 'thigh_' + s: .35}, stone, sides=4, up=d, cap0=False)
# ============ PANOS carmesins, brasão e correntes partidas
drape(m, [(-.28, -.29, 2.28), (0, -.33, 2.28), (.28, -.29, 2.28)], [(-.36, -.62, .95), (0, -.68, .62), (.36, -.62, .95)], lambda p: {'hips': 1.} if p.z > 2. else {'hang_f': 1.}, red, th=.04, trim=C(AU1))
f = frame((0, -.50, 1.62), (0, -1, .24), (0, .24, 1)); ring(m, f(0, 0, .03), f.z, .125, .024, 'hang_f', gold, n=8, sides=3); rays(m, f(0, 0, .03), f.z, .14, 'hang_f', gold, 6, .14, .030, alt=(1.3, .7))
for x0, z, c_ in ((-.36, .75, cloth), (.0, .42, red), (.36, .85, cloth)): m.loft([((x0, .78, 2.26), .19, .04), ((x0 * 1.08, .90, 1.70), .22, .03), ((x0 * 1.12, .98, 1.2), .13, .03), ((x0 * 1.1, 1.0, z), 0, 0)], lambda p: {'hips': 1.} if p.z > 2. else {'hang_b': 1.}, c_, sides=4, up=(0, 1, 0), cap0=False)
fw = lambda p: {'arm_r': 1.} if p.z > 4.45 else {'flag': 1.}
for dx, z, wd in ((-.26, 2.9, .17), (.06, 2.45, .19)): m.loft([((-1.58 + dx, .42, 4.62), wd * .8, .04), ((-1.62 + dx * 1.1, .64, 4.1), wd, .03), ((-1.68 + dx * 1.15, .72, 3.4), wd * .9, .03), ((-1.70 + dx * 1.1, .74, z), 0, 0)], fw, red, sides=4, up=(-.3, 1, 0), cap0=False)
chain(m, [WRl + V((.17, .05, .22)), WRl + V((.30, .10, -.05)), WRl + V((.30, .14, -.42))], .085, 'fore_l', n=3); chain(m, [WRr + V((-.30, .10, .10)), WRr + V((-.52, .16, -.22)), WRr + V((-.50, .20, -.70))], .09, 'club', n=4)
chain(m, [(.60, -.12, 2.30), (.52, -.40, 1.95), (.30, -.44, 2.28)], .06, 'hips', n=6)

# ================= ANIMAÇÃO
def ex(P, t, T=4., up=0., op=0., low=0., spin=0., amp=1., hs=1., fall_=0.):
    """braços extras, halo e queixo. up = braços de bênção sobem, op = abrem, low = oferta se abre, spin = giro do halo em graus."""
    for s, x in SD:
        P.rot('bup_' + s, x=-10 * up + 2 * amp * S(t, T, -.1), y=-x * (16 * op + 1.6 * amp * S(t, T, .05)) + x * 34 * fall_, z=x * 10 * op); P.rot('bfo_' + s, x=14 * up + 3 * amp * S(t, T, -.22 + .07 * x) + 60 * fall_, y=x * (18 * op + 2 * amp * S(t, T, .12)) + x * 60 * fall_)
        P.rot('low_' + s, x=1.5 * amp * S(t, T, -.15) + 26 * fall_, z=x * 24 * low); P.rot('lfo_' + s, x=-10 * low + 2.5 * amp * S(t, T, -.25) + 40 * fall_, z=x * 34 * low)
    P.rot('halo', y=spin); P.scl('halo', hs)
    if 'jaw' in P.q: a = math.degrees(P.q['jaw'].angle); P.q['jaw'] = euler((a * .10, 0, 0)).to_quaternion(); P.l['jaw'] = V((0, -.0012 * a, -.0045 * a))
def ks(t, *kk): return keys(t, [(a, {'#v': v}, *e) for a, v, *e in kk])['#v']
def feet(P, L=(0, 0, 0, 0), Rr=(0, 0, 0, 0), k=1.):
    for (s, x), (dx, dy, dz, pt) in zip(SD, (L, Rr)): c = abs(math.sin(math.radians(pt))) * .62; P.ik('thigh_' + s, 'shin_' + s, (x * .92 + dx, .12 + dy, .36 + dz + c), (x * .4, -1, 0)); P.world('foot_' + s, pt)
def beat(t, T, ph=0.):  # tum-tum
    u = (t / T + ph) % 1; e = lambda c, w: math.exp(-((u - c) / w) ** 2); return e(.10, .055) + .6 * e(.30, .06) + e(1.10, .055)
POSE = {'hips@': (0, 0, -.05), 'hips': (1, 0, 0), 'spine': (2, 0, 0), 'chest': (2, 0, 0), 'neck': (0, 0, 0), 'head': (2, 0, 0), 'jaw': (5, 0, 0), 'arm_l': (-16, -4, 0), 'fore_l': (-20, 0, 0), 'hand_l': (-6, 0, 0), 'fing_0': (10, 0, 0), 'fing_1': (12, 0, 0), 'fing_2': (8, 0, 0), 'thumb': (8, 0, 0), 'arm_r': (-9, 5, 0), 'fore_r': (-14, 0, 0), 'club': (3, 0, 0)}
FL, FR = (.05, -.16, 0, 0), (-.05, .14, 0, 0)
def idle(P, t):
    T = 4.; b = S(t, T); P.apply(POSE); P.apply({'hips@': (.05 * S(t, T, .1), 0, .035 * b), 'hips': (0, 1.2 * S(t, T, .1), 0), 'spine': (1.8 * b, -1.6 * S(t, T, .06), 1.5 * S(t, T, .22)), 'chest': (2.2 * S(t, T, -.07), 0, 2. * S(t, T, .18)), 'chest*': (1 + .015 * b, 1 + .005 * b, 1 + .02 * b), 'hump': (1.5 * S(t, T, -.12), 0, 0), 'neck': (2 * S(t, T, -.12), 0, 4 * S(t, T, .2)), 'head': (2.5 * S(t, T, -.18), 5 * S(t, T, .02), 7 * S(t, T, .25)), 'jaw': (6 + 6 * S(t, T, -.1), 0, 0),
        'rib_l': (0, 0, 4 + 5 * b), 'rib_r': (0, 0, -4 - 5 * b), 'arm_l': (3 * S(t, T, -.10), -2 - 1.5 * b, 0), 'fore_l': (4 * S(t, T, -.18), 0, 0), 'hand_l': (6 * S(t, T, -.26), 0, 0), 'arm_r': (2 * S(t, T, -.08), 2 + 1.5 * b, 0), 'fore_r': (2 * S(t, T, -.15), 0, 0), 'hang_f': (4 * S(t, T, -.2), 0, 0), 'hang_b': (4 * S(t, T, -.25), 0, 0), 'flag': (5 * S(t, T, -.1, 2), 4 * S(t, T, .1), 0)})
    for i in range(3): P.rot(f'fing_{i}', x=9 * S(t, T, -.32 - .06 * i))
    P.rot('thumb', x=8 * S(t, T, -.4)); P.scl('heart', 1 + .17 * beat(t, T / 3)); feet(P, FL, FR); ex(P, t, T, spin=60 * t / T, low=.12 + .12 * b)
def gait(ph, stride, lift, st):
    ph %= 1
    if ph < st: k = ph / st; return (0, lerp(-stride / 2, stride / 2, k), 0, 0 if k < .72 else 20 * ((k - .72) / .28) ** 2)
    k = (ph - st) / (1 - st); return (0, lerp(stride / 2, -stride / 2, sm(k)), lift * math.sin(math.pi * k ** .8), lerp(20, -8, sm(k * 1.2)) if k < .8 else lerp(-8, 0, (k - .8) / .2))
def walk(P, t):
    T = 1.6; p = t / T; imp = math.exp(-((p * 2 % 1) / .16)) # tranco do passo
    P.apply(POSE); P.apply({'hips@': (.15 * S(t, T, .02), 0, -.02 + .08 * S(t, T, .10, 2)), 'hips': (2, 4.5 * S(t, T, .02), 8 * S(t, T, .22)), 'spine': (3 + 2 * S(t, T, .02, 2), -5 * S(t, T, .0), -6 * S(t, T, .2)), 'chest': (2.5 * S(t, T, -.05, 2), -4 * S(t, T, -.03), -9 * S(t, T, .18)), 'neck': (2 * S(t, T, -.1, 2), 2 * S(t, T, -.06), 3 * S(t, T, .2)), 'head': (3 * S(t, T, -.16, 2), 5 * S(t, T, -.08), 6 * S(t, T, .18)), 'jaw': (7 + 5 * S(t, T, -.05, 2), 0, 0), 'hump': (2.5 * S(t, T, -.16, 2), 0, 0),
        'arm_l': (-20 * S(t, T, .22) - 3, -3, 0), 'fore_l': (-9 - 11 * S(t, T, .13), 0, 0), 'hand_l': (-12 * S(t, T, .05), 0, 0), 'arm_r': (15 * S(t, T, .20) - 4, 3, 0), 'fore_r': (-8 + 8 * S(t, T, .1), 0, 0), 'club': (9 * S(t, T, .02), 0, 0), 'hang_f': (-5 + 9 * S(t, T, -.1, 2), 5 * S(t, T, .1), 0), 'hang_b': (8 + 9 * S(t, T, .2, 2), 5 * S(t, T, .1), 0), 'flag': (9 + 8 * S(t, T, -.1, 2), 7 * S(t, T, -.05), 0), 'rib_l': (0, 0, 4), 'rib_r': (0, 0, -4)})
    for i in range(3): P.rot(f'fing_{i}', x=-14 * S(t, T, -.03 - .04 * i))
    P.scl('heart', 1 + .17 * beat(t, T / 2)); feet(P, gait(p, 1.15, .36, .60), gait(p + .5, 1.15, .32, .60)); P.clear('arm_r', ['club'], .02); P.clear('fore_l', ['fing_0', 'fing_1', 'fing_2'], .02); ex(P, t, T, spin=60 * t / T, amp=1.8)
def fingers(c, sp=0.): return {'fing_0': (c, sp, 0), 'fing_1': (c, 0, 0), 'fing_2': (c, -sp, 0), 'thumb': (c * .7, sp, 0)}
def attack(P, t):
    k = keys(t, [(0, dict(POSE, **{'#l': FL[1:3], '#r': FR[1:3], 'rib_l': (0, 0, 4), 'rib_r': (0, 0, -4)})),
        (.34, dict({'hips@': (-.16, .20, -.06), 'hips': (-3, -4, 20), 'spine': (-8, -6, 14), 'chest': (-12, -8, 24), 'neck': (0, 0, -14), 'head': (4, 8, -26), 'jaw': (36, 0, 0), 'arm_l': (-112, -52, 0), 'fore_l': (-34, 0, 0), 'hand_l': (-22, 0, 0), 'arm_r': (18, 14, 0), 'fore_r': (-22, 0, 0), 'hang_f': (-10, 0, 0), 'flag': (-14, 0, 0), '#l': (-.30, .26), '#r': (.22, 0)}, **fingers(-28, 12)), 'out'),
        (.45, {'chest': (-15, -9, 27), 'arm_l': (-119, -56, 0), 'hand_l': (-28, 0, 0)}, 'lin'),
        (.60, dict({'hips@': (.12, -.34, -.34), 'hips': (10, 4, -14), 'spine': (20, 5, -12), 'chest': (22, 6, -24), 'neck': (-14, 0, 8), 'head': (-22, -6, 18), 'jaw': (14, 0, 0), 'arm_l': (-82, 22, 0), 'fore_l': (-16, 0, 14), 'hand_l': (18, 0, 0), 'arm_r': (34, 26, 0), 'fore_r': (-30, 0, 0), 'hang_f': (18, 0, 0), 'hang_b': (24, 0, 0), 'flag': (34, 0, 0), '#l': (-.72, 0), '#r': (.34, 0)}, **fingers(20, -4)), 'hard'),
        (.74, {'hips@': (.16, -.38, -.42), 'chest': (25, 8, -34), 'arm_l': (-60, 40, 0), 'fore_l': (-22, 0, 24), 'hand_l': (26, 0, 0), 'flag': (-8, 0, 0), '#l': (-.72, 0), '#r': (.34, 0)}, 'out'), (.90, {'#l': (-.72, 0)}),
        (1.35, dict(POSE, **{'hang_f': (0, 0, 0), 'hang_b': (0, 0, 0), 'flag': (0, 0, 0), '#l': FL[1:3], '#r': FR[1:3]}))]); P.apply(k)
    (ly, lz), (ry, _) = k['#l'], k['#r']; w = .16 * math.sin(math.pi * clamp((t - .98) / .3)); P.scl('heart', 1 + .2 * beat(t, .45)); feet(P, (.05, ly, lz + w, -20 * min(1, lz * 4)), (-.05, ry, 0, 0)); P.clear('arm_l', ['fing_0', 'fing_1', 'fing_2', 'thumb'], -.02); P.clear('arm_r', ['club'], .0); u, o, l, sp, h = ks(t, (0, (0, 0, 0, 0, 1)), (.36, (1, .6, .4, 60, 1.06), 'out'), (.60, (-1.2, -.3, .8, 180, 1.0), 'hard'), (1.35, (0, 0, 0, 240, 1))); ex(P, t, 1.35, u, o, l, sp, .3, h)
def special(P, t):   # esmagar com os dois braços
    k = keys(t, [(0, dict(POSE, **{'#s': (0, 0)})),
        (.32, dict({'hips@': (0, .02, -.46), 'hips': (6, 0, 0), 'spine': (18, 0, 0), 'chest': (20, 0, 0), 'neck': (-10, 0, 0), 'head': (4, 0, 0), 'jaw': (0, 0, 0), 'arm_l': (24, -16, 0), 'arm_r': (26, 14, 0), 'fore_l': (-34, 0, 0), 'fore_r': (-26, 0, 0), '#s': (.1, 0)}, **fingers(26))),
        (.95, dict({'hips@': (0, .26, .10), 'hips': (-7, 0, 0), 'spine': (-13, 0, 0), 'chest': (-18, 0, 0), 'neck': (8, 0, 0), 'head': (14, 0, 0), 'jaw': (44, 0, 0), 'arm_l': (-136, -20, 0), 'arm_r': (-140, 16, 0), 'fore_l': (-28, 0, 0), 'fore_r': (-22, 0, 0), 'club': (-12, 0, 0), 'hand_l': (-10, 0, 0), 'rib_l': (0, 0, 30), 'rib_r': (0, 0, -30), 'hang_f': (-10, 0, 0), 'flag': (-20, 0, 0), '#s': (.24, 0)}, **fingers(-26, 10))),
        (1.46, {'hips@': (0, .30, .14), 'chest': (-23, 0, 0), 'head': (12, 0, 0), 'jaw': (56, 0, 0), 'arm_l': (-146, -18, 0), 'arm_r': (-150, 14, 0)}, 'lin'),
        (1.66, dict({'hips@': (0, -.42, -.60), 'hips': (16, 0, 0), 'spine': (26, 0, 0), 'chest': (28, 0, 0), 'neck': (-24, 0, 0), 'head': (-24, 0, 0), 'jaw': (26, 0, 0), 'arm_l': (-106, 8, 0), 'arm_r': (-104, -6, 0), 'fore_l': (-8, 0, 0), 'fore_r': (-6, 0, 0), 'hand_l': (4, 0, 0), 'club': (6, 0, 0), 'rib_l': (0, 0, 4), 'rib_r': (0, 0, -4), 'hang_f': (22, 0, 0), 'hang_b': (30, 0, 0), 'flag': (40, 0, 0), 'hump': (8, 0, 0), '#s': (.24, 0)}, **fingers(26))), (1.7, {'hips@': (0, -.44, -.66), 'chest': (30, 0, 0)}, 'out')]); P.apply(k)
    q = sm((t - .6) / .4) * (t < 1.48); P.apply({'spine': (0, 0, 1.4 * math.sin(t * 74) * q), 'arm_l': (2 * math.sin(t * 67) * q, 0, 0), 'arm_r': (2 * math.sin(t * 71 + 1) * q, 0, 0), 'head': (0, 2 * math.sin(t * 60) * q, 0)}); sp = k['#s'][0]; P.scl('heart', 1 + .22 * beat(t, .5) + .25 * q); feet(P, (.05 + sp, -.16, 0, 0), (-.05 - sp, .14, 0, 0)); P.clear('arm_l', ['fing_0', 'fing_1', 'fing_2'], -.10); P.clear('arm_r', ['club'], -.10); u, o, l, sp, h = ks(t, (0, (0, 0, 0, 0, 1)), (.32, (-1, -.5, -.3, -20, .92)), (.95, (1.4, 1.2, 1, 200, 1.14)), (1.46, (1.6, 1.4, 1, 560, 1.18), 'lin'), (1.66, (-1.8, -.2, .6, 660, 1.0), 'hard'), (1.7, (-1.8, -.2, .6, 690, 1.0), 'lin')); ex(P, t, .3, u, o, l, sp, .4 * q, h)
def special2(P, t):  # varrida horizontal com a clava
    k = keys(t, [(0, dict(POSE, **{'#l': FL[1:3], '#r': FR[1:3]})),
        (.55, dict({'hips@': (-.24, .12, -.26), 'hips': (2, -5, -14), 'spine': (4, -7, -13), 'chest': (2, -9, -20), 'neck': (-4, 0, 16), 'head': (-6, 8, 28), 'jaw': (22, 0, 0), 'arm_r': (0, 84, -8), 'fore_r': (-10, 16, 0), 'club': (0, 14, 0), 'arm_l': (-62, -8, 0), 'fore_l': (-52, 0, 20), 'flag': (0, -16, 0), 'hang_f': (0, 10, 0), '#l': (-.42, 0), '#r': (.40, 0)}, **fingers(-14, 8)), 'io'),
        (1.02, {'hips@': (-.30, .18, -.34), 'spine': (4, -9, -16), 'chest': (2, -11, -26), 'arm_r': (0, 92, -14), 'jaw': (42, 0, 0), '#l': (-.42, 0), '#r': (.40, 0)}, 'lin'),
        (1.18, {'arm_r': (0, 74, 26), 'chest': (10, 0, 14)}, 'in'),
        (1.27, dict({'hips@': (.20, -.26, -.38), 'hips': (8, 4, 20), 'spine': (12, 6, 20), 'chest': (12, 8, 34), 'neck': (-12, 0, -12), 'head': (-10, -6, -30), 'jaw': (52, 0, 0), 'arm_r': (0, 62, 62), 'fore_r': (0, -6, 0), 'club': (0, -8, 0), 'arm_l': (34, -44, 0), 'fore_l': (-26, 0, 0), 'flag': (0, 44, 0), 'hang_f': (0, -26, 0), 'hang_b': (0, -26, 0), '#l': (-.42, 0), '#r': (.40, 0)}, **fingers(-20, 10)), 'lin'), (1.3, {'hips': (8, 4, 23), 'chest': (12, 8, 38), 'arm_r': (0, 60, 68)}, 'out')]); P.apply(k)
    q = sm((t - .3) / .4) * (t < 1.04); P.apply({'arm_r': (0, 1.6 * math.sin(t * 70) * q, 0), 'chest': (0, 0, 1.1 * math.sin(t * 64) * q)}); P.scl('heart', 1 + .22 * beat(t, .5)); feet(P, (.22, k['#l'][0], 0, 0), (-.22, k['#r'][0], 0, 0)); P.clear('arm_r', ['club'], .12, x=0, y=2.5); u, o, l, sp, h = ks(t, (0, (0, 0, 0, 0, 1)), (.55, (.6, .8, .5, -60, 1.05)), (1.02, (.8, 1, .6, -120, 1.08), 'lin'), (1.27, (-.6, 1.5, 1, 180, 1.12), 'in'), (1.3, (-.6, 1.5, 1, 210, 1.12), 'lin')); ex(P, t, .3, u, o, l, sp, .3 * q, h)
def cast(P, t):      # crava as garras no chão e chama as raízes
    k = keys(t, [(0, dict(POSE, **{'#s': (0, 0)})),
        (.42, dict({'hips@': (.10, .16, .04), 'hips': (-5, 0, 10), 'spine': (-10, -6, 8), 'chest': (-14, -8, 14), 'neck': (0, 0, -8), 'head': (0, 6, -14), 'jaw': (18, 0, 0), 'arm_l': (-132, -14, 0), 'fore_l': (-40, 0, 0), 'hand_l': (-14, 0, 0), 'arm_r': (12, 20, 0), 'fore_r': (-30, 0, 0), '#s': (0, 0)}, **fingers(-34, 14)), 'out'), (.50, {'arm_l': (-137, -14, 0)}, 'lin'),
        (.66, dict({'hips@': (.10, -.40, -.78), 'hips': (16, 4, -8), 'spine': (24, 4, -8), 'chest': (26, 6, -12), 'neck': (-22, 0, 4), 'head': (-14, 0, 8), 'jaw': (8, 0, 0), 'arm_l': (-94, 6, 0), 'fore_l': (-6, 0, 0), 'hand_l': (22, 0, 0), 'arm_r': (10, 40, 0), 'fore_r': (-26, 0, 0), 'flag': (30, 0, 0), 'hang_b': (26, 0, 0), '#s': (1, 0)}, **fingers(18, 10)), 'hard'),
        (.80, {'flag': (-6, 0, 0), 'rib_l': (0, 0, 10), 'rib_r': (0, 0, -10)}, 'out'), (1.05, {'chest': (22, 5, -10), 'neck': (-30, 0, 4), 'head': (-34, 0, 4), 'jaw': (56, 0, 0), 'rib_l': (0, 0, 44), 'rib_r': (0, 0, -44)}, 'io'), (1.4, {'chest': (20, 5, -10), 'head': (-38, 0, 2), 'jaw': (60, 0, 0), 'flag': (8, 0, 0)}, 'lin')]); P.apply(k)
    q = sm((t - .72) / .3); P.apply({'spine': (1.2 * math.sin(t * 78) * q, 0, 0), 'head': (0, 2.6 * math.sin(t * 66) * q, 0), 'arm_r': (0, 2 * math.sin(t * 58) * q, 0)}); P.scl('heart', 1 + .2 * beat(t, .35) + .45 * q); s = k['#s'][0]; feet(P, (.05, -.16 - .18 * s, 0, 0), (-.05, .14 + .20 * s, 0, 0)); P.clear('arm_l', ['fing_0', 'fing_1', 'fing_2'], -.38, x=-2); P.clear('arm_r', ['club'], -.02, x=0, y=2.5); u, o, l, sp, h = ks(t, (0, (0, 0, 0, 0, 1)), (.45, (1, .5, .2, 60, 1.05), 'out'), (.66, (-1, 0, .6, 150, .96), 'hard'), (1.05, (1.3, 1.3, 1.3, 330, 1.18), 'io'), (1.4, (1.5, 1.5, 1.4, 630, 1.22), 'lin')); ex(P, t, .3, u, o, l, sp, .5 * q, h)
def enrage(P, t):    # rugido de peito aberto
    k = keys(t, [(0, dict(POSE, **{'#s': (0, 0), 'rib_l': (0, 0, 0), 'rib_r': (0, 0, 0)})),
        (.36, dict({'hips@': (0, 0, -.62), 'hips': (10, 0, 0), 'spine': (24, 0, 0), 'chest': (30, 0, 0), 'neck': (16, 0, 0), 'head': (20, 0, 0), 'jaw': (0, 0, 0), 'arm_l': (-44, 26, 0), 'arm_r': (-34, -16, 0), 'fore_l': (-74, 0, -14), 'fore_r': (-44, 0, 8), 'rib_l': (0, 0, -8), 'rib_r': (0, 0, 8), '#s': (0, 0)}, **fingers(44))),
        (.60, dict({'hips@': (0, .16, .06), 'hips': (-6, 0, 0), 'spine': (-13, 0, 0), 'chest': (-18, 0, 0), 'neck': (10, 0, 0), 'head': (14, 0, 0), 'jaw': (58, 0, 0), 'arm_l': (-40, -76, 0), 'arm_r': (-34, 66, 0), 'fore_l': (-46, 0, 0), 'fore_r': (-36, 0, 0), 'hand_l': (-24, 0, 0), 'rib_l': (0, 0, 82), 'rib_r': (0, 0, -82), 'hump': (-6, 0, 0), 'flag': (-30, 0, 0), 'hang_f': (-18, 0, 0), '#s': (1, 0)}, **fingers(-36, 18)), 'back'),
        (1.25, {'chest': (-21, 0, 0), 'head': (10, 0, 0), 'jaw': (64, 0, 0), 'arm_l': (-44, -82, 0), 'arm_r': (-38, 72, 0), 'rib_l': (0, 0, 88), 'rib_r': (0, 0, -88), '#s': (1, 0)}, 'lin'),
        (1.5, dict({'hips@': (0, .02, -.10), 'hips': (0, 0, 0), 'spine': (2, 0, 0), 'chest': (0, 0, 0), 'neck': (-8, 0, 0), 'head': (-10, 0, 0), 'jaw': (26, 0, 0), 'arm_l': (-26, -30, 0), 'arm_r': (-20, 26, 0), 'fore_l': (-34, 0, 0), 'fore_r': (-22, 0, 0), 'hand_l': (-8, 0, 0), 'rib_l': (0, 0, 34), 'rib_r': (0, 0, -34), 'hump': (0, 0, 0), 'flag': (6, 0, 0), 'hang_f': (6, 0, 0), '#s': (1, 0)}, **fingers(0, 4)))]); P.apply(k)
    q = sm((t - .5) / .1) * sm((1.4 - t) / .2); P.apply({'chest': (0, 0, 2.2 * math.sin(t * 82) * q), 'head': (1.5 * math.sin(t * 95) * q, 4.5 * math.sin(t * 73) * q, 0), 'arm_l': (0, 3 * math.sin(t * 77) * q, 0), 'arm_r': (0, 3 * math.sin(t * 69) * q, 0), 'flag': (12 * math.sin(t * 40) * q, 0, 0)}); P.scl('heart', 1 + .75 * q + .22 * beat(t, .3)); s = k['#s'][0]; feet(P, (.05 + .22 * s, -.16, 0, 0), (-.05 - .22 * s, .14, 0, 0)); P.clear('arm_r', ['club'], .0, x=0, y=2.5); u, o, l, sp, h = ks(t, (0, (0, 0, 0, 0, 1)), (.36, (-2, -.8, -.4, -40, .80)), (.60, (1.6, 1.7, 2.0, 120, 1.30), 'back'), (1.25, (1.8, 1.9, 2.2, 660, 1.34), 'lin'), (1.5, (.4, .5, .5, 840, 1.10))); ex(P, t, .3, u, o, l, sp, .7 * q, h)
def hit(P, t):
    P.apply(keys(t, [(0, POSE), (.08, {'hips@': (0, .12, -.17), 'spine': (-1, 0, 5), 'chest': (-4, 4, 10), 'neck': (-14, 0, 6), 'head': (-20, -10, 12), 'jaw': (34, 0, 0), 'arm_l': (-22, -14, 0), 'arm_r': (-12, 11, 0), 'rib_l': (0, 0, -10), 'rib_r': (0, 0, 10), 'flag': (-18, 0, 0), 'hang_f': (-10, 0, 0)}, 'out'), (.42, dict(POSE, rib_l=(0, 0, 0), rib_r=(0, 0, 0), flag=(0, 0, 0), hang_f=(0, 0, 0)))])); P.scl('heart', 1 + .35 * math.sin(math.pi * clamp(t / .3))); feet(P, FL, FR); w = sm(t / .08) * sm((.42 - t) / .3); ex(P, t, .42, .8 * w, .9 * w, .8 * w, 60 * sm(t / .42) - 18 * w, 0., 1 + .05 * w)
def death(P, t):
    k = keys(t, [(0, dict(POSE, **{'#k': (0, 0), 'heart*': 1.})),
        (.30, dict({'hips@': (0, .24, -.02), 'hips': (-6, 0, 0), 'spine': (-14, 0, 10), 'chest': (-20, 6, 14), 'neck': (8, 0, 0), 'head': (6, 12, -10), 'jaw': (60, 0, 0), 'arm_l': (-60, -54, 0), 'arm_r': (-24, 36, 0), 'fore_l': (-70, 0, 0), 'rib_l': (0, 0, 80), 'rib_r': (0, 0, -80), 'heart*': 1.9, 'flag': (-24, 0, 0), '#k': (0, 0)}, **fingers(-34, 14)), 'out'),
        (.62, {'hips@': (.10, .10, -.10), 'chest': (-8, -10, -14), 'head': (-10, -14, 14), 'heart*': 1.2, '#k': (0, 0)}), (.80, {'heart*': 2.1}, 'out'), (.92, {'heart*': .06}, 'in'),
        (1.10, dict({'hips@': (0, -.10, -1.12), 'hips': (8, 0, 0), 'spine': (14, 0, 0), 'chest': (16, 4, 4), 'neck': (6, 0, 0), 'head': (14, 8, 0), 'jaw': (24, 0, 0), 'arm_l': (-30, -14, 0), 'arm_r': (-26, 14, 0), 'fore_l': (-30, 0, 0), 'rib_l': (0, 0, 50), 'rib_r': (0, 0, -50), 'flag': (24, 0, 0), 'hang_f': (-10, 0, 0), '#k': (1, 0)}, **fingers(20)), 'in'), (1.24, {'hips@': (0, -.10, -1.04), 'chest': (10, 4, 4), 'flag': (-6, 0, 0)}, 'out'), (1.45, {'chest': (18, 5, 6), 'hips': (8, 0, 0), 'spine': (14, 0, 0)}),
        (1.95, {'hips@': (0, -.35, -1.36), 'hips': (52, 10, 6), 'spine': (20, 4, 0), 'chest': (16, 8, 6), 'arm_l': (-116, -34, 0), 'rib_l': (0, 0, 20), 'rib_r': (0, 0, -20)}, 'in'), (2.06, {'hips': (47, 10, 6)}, 'out'), (2.2, {'hips': (52, 10, 6)}, 'in')]); P.apply(k); q = k['#k'][0]
    P.rot('chest', z=2.5 * math.sin(t * 70) * (1 - sm((t - .85) / .1))); feet(P, FL, FR)
    if q > 0:
        for s, x in SD: P.ik('thigh_' + s, 'shin_' + s, V((x * .95, .0, .36)).lerp(V((x * 1.05, 1.02, .66)), q), (x * .3, -1, -.5)); P.world('foot_' + s, 62 * q)
    P.clear('arm_l', ['fing_0', 'fing_1', 'fing_2', 'hand_l'], -.05); P.clear('arm_r', ['club'], -.05, x=0, y=2.5)
    if t > 1.2: P.ground('hips', bones=['chest', 'spine', 'hips', 'rib_l', 'rib_r'], pct=4)
    if t > 1.2: P.clear('arm_l', ['fore_l', 'fing_0', 'fing_1', 'fing_2', 'hand_l', 'thumb'], -.12)
    if q > 0: P.rot('hang_f', x=-64 * q)
    # desmorona: clava, corcova e cabeça se soltam e rolam
    G = {b: P.pt(b, m.bones[b][0]) for b in ('arm_r', 'fore_r', 'head', 'hump', 'flag')}
    if t > 1.12:
        c, sp = fall(t, 1.12, G['arm_r'], (-.35, -.10, .6), .62, .18); u = sm(sp / .85); P.q['fore_r'] = euler((-12, 14 * u, 0)).to_quaternion(); P.q['club'] = euler((0, 6 * u, 0)).to_quaternion(); yy = 70 * u
        while True:
            P.place('arm_r', c, (14 * u, yy, 18 * u), sm((t - 1.12) / .15))
            if P.low(['club'], 2) > -.25 or yy > 115: break
            yy += 3
    if t > 1.40: c, sp = fall(t, 1.40, G['head'], (.18, -.95, .8), 1.10, .30); u = sm(sp / .95); P.place('head', c, (40 * u, 96 * u, -20 * u), sm((t - 1.40) / .12)); P.q['jaw'] = euler((30, 0, 0)).to_quaternion()
    if t > 1.55: c, sp = fall(t, 1.55, G['hump'], (.35, .75, .5), .55, .25); u = sm(sp / .9); P.place('hump', c, (-70 * u, 24 * u, 20 * u), sm((t - 1.55) / .15))
    u, o, l, sp, h, fa = ks(t, (0, (0, 0, 0, 0, 1, 0)), (.30, (1.5, 1.6, 1.8, 60, 1.2, 0), 'out'), (.80, (1.7, 1.7, 1.8, 420, 1.24, 0), 'lin'), (.95, (0, 0, .5, 470, 1.0, .25)), (1.30, (0, 0, .5, 505, 1., .8)), (1.70, (0, 0, .4, 510, 1., 1))); ex(P, t, .3, u, o, l, sp, .5 * (t < .85), h, fa)
m.action('idle', 4., idle, True); m.action('walk', 1.6, walk, True); m.action('attack', 1.35, attack); m.action('special', 1.7, special); m.action('special2', 1.3, special2); m.action('cast', 1.4, cast); m.action('enrage', 1.5, enrage); m.action('hit', .42, hit); m.action('death', 2.5, death)
m.build(.005, .006)
