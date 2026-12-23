"""mob_morvak — Morvak, o Colosso Oco (chefe). Direita (-X) = braço-clava; esquerda (+X) = garras."""
from mlib import *
m = Model('mob_morvak', 42); m.gain = 1.22; m.ao_dist = 1.15; m.ao_strength = .82; m.grad = (0., 5.6, .66, 1.16); m.edge = .32; R = m.rng; B = m.bone
BK0, BK1, BK2, ST0, ST1, ST2, MS, MS2, G0, G1, G2, RED, HORN, HORN2, INK = '#383844', '#787078', '#c2b8aa', '#3b4456', '#76849c', '#b9c6d8', '#35593f', '#86b45c', '#06b890', '#1cf5bd', '#d8fff0', '#b81f30', '#5f5649', '#e6dabb', '#07100f'
HE = V((0, -.38, 3.42)); m.glows = [(HE, '#1cf5bd', 1.35, 1.0), ((0, -1.45, 4.55), '#1cf5bd', .55, .35)]
SD = (('l', 1), ('r', -1))
B('root', (0, 0, 0), (0, 0, .6)); B('hips', (0, .30, 2.0), (0, .28, 2.6), 'root'); B('spine', (0, .28, 2.55), (0, .20, 3.1), 'hips'); B('chest', (0, .20, 3.05), (0, -.05, 4.3), 'spine')
B('heart', HE, HE + V((0, 0, .3)), 'chest'); B('neck', (0, -.35, 4.25), (0, -.85, 4.60), 'chest'); B('head', (0, -.85, 4.60), (0, -1.75, 4.25), 'neck'); B('jaw', (0, -1.0, 4.28), (0, -1.65, 3.98), 'head')
B('rib_l', (.80, -.20, 3.45), (.25, -.75, 3.45), 'chest'); B('rib_r', (-.80, -.20, 3.45), (-.25, -.75, 3.45), 'chest'); B('hump', (0, .55, 4.2), (0, .75, 5.0), 'chest')
SHl, ELl, WRl, HDl = V((1.42, .05, 4.10)), V((2.15, .30, 2.85)), V((2.22, -.35, 1.62)), V((2.22, -.55, 1.15))
SHr, ELr, WRr, HDr = V((-1.50, .05, 4.25)), V((-2.20, .25, 3.00)), V((-2.35, -.25, 1.95)), V((-2.40, -.45, .55))
B('arm_l', SHl, ELl, 'chest'); B('fore_l', ELl, WRl, 'arm_l'); B('hand_l', WRl, HDl, 'fore_l'); B('arm_r', SHr, ELr, 'chest'); B('fore_r', ELr, WRr, 'arm_r'); B('club', WRr, HDr, 'fore_r')
FI = [(-.30, -.10), (-.06, -.22), (.20, -.16)]
for i, (dx, dy) in enumerate(FI): B(f'fing_{i}', HDl + V((dx, dy, 0)), HDl + V((dx * 1.7, dy - .25, -.7)), 'hand_l')
B('thumb', HDl + V((-.32, .10, .22)), HDl + V((-.62, -.25, -.25)), 'hand_l')
HP, KN, AN = V((.62, .28, 2.05)), V((.88, -.08, 1.15)), V((.92, .12, .36)); sx = lambda p, x: V((p[0] * x, p[1], p[2]))
for s, x in SD: B('thigh_' + s, sx(HP, x), sx(KN, x), 'hips'); B('shin_' + s, sx(KN, x), sx(AN, x), 'thigh_' + s); B('foot_' + s, sx(AN, x), sx((.92, -.5, .1), x), 'shin_' + s)
B('hang_f', (.10, -.30, 2.05), (.10, -.38, 1.1), 'hips'); B('hang_b', (0, .75, 2.2), (0, .9, 1.1), 'hips'); B('flag', (-1.55, .55, 5.25), (-1.75, .75, 4.0), 'arm_r')
# --- cores
def moss(c, p, n, lo=.52, k=.88): return mix(c, mix(MS, MS2, .45 + .9 * noise.noise(p * 2.7)), sm((n.z - lo + .55 * noise.noise(p * 1.1)) / .4) * k)
def bark(p, u, n):
    c = mix(BK0, BK1, .55 + .85 * noise.noise(V((p.x * 2.2, p.y * 2.2, p.z * .6)))); return moss(mix(c, BK2, .32 * clamp(.35 + n.z) + .2 * noise.noise(p * 4)), p, n)
barkd = lambda p, u, n: mix(BK0, BK1, .4 + .8 * noise.noise(p * 2.5) + .2 * n.z)
def stone(p, u, n): return moss(mix(ST0, ST1, .5 + .4 * n.z + .6 * noise.noise(p * 1.6)) if n.z < .3 else mix(ST1, ST2, .3 + .8 * noise.noise(p * 2)), p, n, .5)
clean = lambda p, u, n: mix(mix(ST0, ST2, .45 + .3 * n.z + .6 * noise.noise(p * 2)), '#6b5a48', .15)
gl = lambda p, u, n: ramp(u, (0, G2), (.45, G1), (1, G0))
def ridges(n, a=1.13, b=.87, seed=0): r = random.Random(seed); return [(a if i % 2 == 0 else b) * r.uniform(.93, 1.07) for i in range(n)]
def root(pts, r0, r1, w, seg=None, sides=5, col=bark, g=.12, **k): m.tube([V(p) for p in pts], r0, r1, w, col, sides=sides, seg=seg or len(pts) + 1, gnarl=g, cap0=k.pop('cap0', False), **k)
# ============ TRONCO: quadril, cintura de raízes torcidas, casco do peito oco
m.loft([((0, .30, 1.72), .52, .44), ((0, .30, 1.98), .86, .60), ((0, .28, 2.26), .80, .58), ((0, .26, 2.52), .60, .48)], ['hips', 'spine'], bark, sides=11, up=(0, -1, 0), prof=ridges(11, seed=1), twist=25, jit=.12)
for i in range(7):  # raízes que sobem torcidas pela cintura
    a = i / 7 * 6.283 + .35; f = lambda a, r, ry, z, y: (math.sin(a) * r, y - math.cos(a) * ry, z); root([f(a, .74, .54, 2.12, .28), f(a + .35, .60, .50, 2.55, .24), f(a + .7, .80, .62, 2.95, .16), f(a + .85, 1.02, .74, 3.30, .10)], .15, .10, ['hips', 'spine', 'chest'], seg=4, rmid=.13, sides=4)
CH = [(2.62, .24, .56, .46), (2.90, .20, .86, .66), (3.25, .12, 1.14, .82), (3.65, .06, 1.30, .90), (4.02, .06, 1.34, .88), (4.32, .10, 1.12, .78), (4.55, .14, .74, .58)]
N = 14; pf = ridges(N, 1.06, .94, 4); hole = lambda i, k: 1 <= i <= 3 and k in (0, 1, N - 1, N - 2)
rg = lambda s_, dy=0.: [((0, y + dy, z), rx * s_, ry * s_) for z, y, rx, ry in CH]
m.loft(rg(1.), ['spine', 'chest'], bark, sides=N, up=(0, -1, 0), prof=pf, skip=hole, jit=.12, axis=(0, 0, 1), cap0=False)
cav = lambda p, u, n: mix(INK, '#1c3a3a', .5 + .5 * noise.noise(p * 3))
m.loft([((0, .16, 2.86), .30, .2), ((0, .10, 3.02), .74, .48), ((0, .06, 3.42), .92, .62), ((0, .04, 3.80), .86, .60), ((0, .0, 4.06), .30, .3)], 'chest', cav, sides=9, up=(0, -1, 0), start=math.pi / 9, mat='mat_vc~', skip=lambda i, k: k in (0, 8), axis=(0, 0, 1), jit=.15)
def SF(a, z, off=0.):  # ponto na casca do peito
    for (z0, y0, x0, r0), (z1, y1, x1, r1) in zip(CH, CH[1:]):
        if z <= z1 or z1 == CH[-1][0]: f = clamp((z - z0) / (z1 - z0)); y, rx, ry = lerp(y0, y1, f), lerp(x0, x1, f), lerp(r0, r1, f); a = math.radians(a); return V((math.sin(a) * (rx + off), y - math.cos(a) * (ry + off), z))
# moldura da cavidade: lábio de casca lascada
rim = [(0, 4.10), (30, 4.06), (54, 3.86), (62, 3.50), (56, 3.12), (32, 2.88), (0, 2.82), (-32, 2.90), (-58, 3.16), (-60, 3.56), (-50, 3.90), (-26, 4.08)]
P = [SF(a, z, .02) for a, z in rim]; m.tube(P + [P[0]], .13, .13, 'chest', bark, sides=5, seg=16, gnarl=.12, cap0=False, cap1=False)
for a, z in rim: d = (SF(a, z) - V((0, -.55, 3.45))); d.y = -.55; m.spike(SF(a, z, .0), d * V((.6, .9, .6)) if False else V((d.x * .7, -.7, d.z * .7)), R.uniform(.22, .42), .10, .07, 'chest', bark)
# ============ CORAÇÃO
m.ico(HE, (.235, .20, .30), 'heart', lambda p, u, n: mix(G1, G2, clamp(.35 + .5 * n.z - .4 * n.y)), sub=2, amp=.10, mat='mat_glow')
for d, L, r in (((.45, -.1, 1), .30, .07), ((-.35, .1, 1), .34, .08), ((.05, .2, 1), .26, .06)): m.spike(HE + V(d).normalized() * .20, d, L, r, r, 'heart', (G2, G0), mat='mat_glow')
for (a, z), b in (((70, 3.75), (.05, .1)), ((-68, 3.80), (-.05, .1)), ((58, 3.02), (.1, -.1)), ((-60, 3.10), (-.1, -.1)), ((170, 3.9), (.2, .2)), ((190, 3.0), (-.2, -.2))):
    e = SF(a, z, -.10); q = HE + V((b[0] * 1.4, 0, b[1] * 1.8)); m.tube([q, q.lerp(e, .5) + V((R.uniform(-.1, .1), .06, R.uniform(-.12, .12))), e], .055, .022, lambda p, q=q: {'heart': 1.} if (p - q).length < .06 else {'chest': 1.}, (G1, G0), sides=3, seg=4, mat='mat_glow', cap0=False, cap1=False)
# costelas-raiz que fecham sobre a cavidade (abrem no enrage)
for s, x in SD:
    for i, (z, r, tip) in enumerate(((4.00, .115, .12), (3.70, .13, .20), (3.36, .13, .15), (3.04, .11, .24))):
        if s == 'l' and i == 1: tip = .52   # costela quebrada: deixa ver o coração
        a0 = SF(x * 74, z + .10, -.04); a1 = SF(x * 50, z + .05, .14); a2 = SF(x * 26, z - .02, .20); a3 = V((x * tip, a2.y - .02, z - .12)); root([a0, a1, a2, a3] if tip < .5 else [a0, a1, a2.lerp(a1, .4)], r, 0. if tip < .5 else r * .7, 'rib_' + s, seg=5 if tip < .5 else 3, sides=4, col=lambda p, u, n: mix(bark(p, u, n), HORN2, sm((u - .55) / .45) * .55), g=.05)
# fendas luminosas na casca
for path in ([(70, 3.6), (84, 3.75), (90, 4.0), (104, 4.1)], [(66, 3.2), (82, 3.1), (88, 2.92)], [(-70, 3.4), (-86, 3.3), (-92, 3.05), (-106, 3.0)], [(-64, 3.8), (-80, 3.95)], [(12, 2.80), (20, 2.62), (10, 2.48)], [(-14, 2.80), (-20, 2.66)]):
    m.tube([SF(a, z, .045) if z > 2.62 else V((math.radians(a) * .6, -.24, z)) for a, z in path], .035, .008, 'chest', (G1, G0), sides=3, seg=len(path) + 1, gnarl=.3, mat='mat_glow', cap0=False, cap1=False)
# ============ CORCOVA + RUÍNAS
for c, sz, b, rt, n in (((-1.42, .12, 4.60), (.70, .62, .50), 'arm_r', (4, -20, 14), 18), ((-1.98, .02, 4.18), (.42, .46, .40), 'arm_r', (0, 28, 8), 14), ((-1.02, -.44, 4.58), (.36, .30, .30), 'arm_r', (10, 0, 34), 12), ((-.42, .70, 4.52), (.66, .46, .42), 'hump', (18, 8, 12), 16), ((.50, .66, 4.30), (.50, .44, .40), 'hump', (10, -14, -16), 14), ((1.40, .08, 4.40), (.50, .50, .34), 'arm_l', (0, 18, 12), 15), ((1.80, .02, 4.12), (.30, .36, .26), 'arm_l', (0, 40, 0), 11)): m.block(c, sz, b, stone, n=n, rot=rt)
for i, (y, z, s_) in enumerate(((1.02, 4.10, .36), (1.10, 3.66, .33), (1.02, 3.24, .28), (.86, 2.84, .23))): m.block((.05 * (-1) ** i, y - .10, z), (s_ * .85, s_ * .75, s_ * .62), 'chest' if i < 3 else 'spine', stone, n=11, rot=(18 - 10 * i, 0, 8 * (-1) ** i)); m.spike((.05 * (-1) ** i, y + .08, z), (0, 1, .55 - .25 * i), .42 - .05 * i, .12, .10, 'chest' if i < 3 else 'spine', clean, side=(1, 0, 0))
def column(o, d, r, L, w, frac=True):  # coluna partida com caneluras
    d = V(d).normalized(); o = V(o); m.loft([(o, r * 1.45, r * 1.45), (o + d * .14, r * 1.45, r * 1.45), (o + d * .15, r * 1.02, r * 1.02), (o + d * L, r * .9, r * .9)], w, clean, sides=8, prof=[1, .92] * 4, cap0=False, cap1=False, jit=.1)
    e = o + d * L; s = d.orthogonal().normalized(); q = d.cross(s)
    for i in range(4): a = i * 1.57 + .5; m.spike(e + (s * math.cos(a) + q * math.sin(a)) * r * .45 - d * .05, d + (s * math.cos(a) + q * math.sin(a)) * .2, (.34, .14, .24, .10)[i], r * .5, r * .5, w, clean)
column((-1.62, .42, 4.90), (-.32, .30, 1), .235, 1.02, 'arm_r'); column((.70, .80, 4.55), (.42, .55, 1), .17, .62, 'hump')
for ang, sz in ((6, .44), (33, .42), (60, .40), (85, .34)):  # resto de arco gótico cravado nas costas (aduelas encaixadas)
    a = math.radians(ang); m.box((.44 - math.cos(a) * .92, .92, 4.66 + math.sin(a) * .92), (.36, .32, sz), 'hump', clean, rot=(0, ang, 0), ch=0, rough=.06, taper=.94)
m.slab([(-.20, 0), (.20, 0), (.20, .46), (.12, .60), (0, .66), (-.13, .60), (-.20, .44)], (1.36, .22, 4.72), (.94, .22, -.18), (.22, .10, 1), .13, 'arm_l', clean)   # lápide no ombro esquerdo
m.slab([(-.03, 0), (.03, 0), (.03, .30), (-.03, .30)], (1.385, .135, 4.92), (.94, .22, -.18), (.22, .10, 1), .05, 'arm_l', ST0); m.slab([(-.10, 0), (.10, 0), (.10, .055), (-.10, .055)], (1.41, .135, 5.08), (.94, .22, -.18), (.22, .10, 1), .05, 'arm_l', ST0)
cl = lambda p, u, n: mix(mix('#3c0d16', RED, clamp((p.z - 3.6) / 1.4 + .15)), '#e0545c', .4 * max(0, noise.noise(p * 3)))
m.slab([(-.30, 0), (.30, 0), (.33, -.55), (.24, -1.15), (.10, -.86), (.02, -1.42), (-.12, -.95), (-.24, -1.25), (-.34, -.5)], (-1.74, .60, 5.20), (.85, .52, 0), (.12, -.20, 1), .03, lambda p: {'arm_r': 1.} if p.z > 5. else {'flag': 1.}, cl); m.loft([((-2.06, .40, 5.22), .035, .035), ((-1.42, .80, 5.22), .035, .035)], 'arm_r', (HORN, HORN2), sides=4)
m.slab([(-.36, 0), (.36, 0), (.42, -.45), (.34, -.98), (.20, -.74), (.12, -1.26), (-.03, -.86), (-.14, -1.10), (-.24, -.80), (-.40, -.95), (-.40, -.4)], (.02, -.46, 2.16), (.98, .12, 0), (0, .07, 1), .03, lambda p: {'hips': 1.} if p.z > 2. else {'hang_f': 1.}, lambda p, u, n: mix(mix('#4a0f1a', RED, clamp((p.z - 1.0) / .9)), '#e0545c', .4 * max(0, noise.noise(p * 3))))
m.slab([(.02, .28), (.09, .08), (.13, -.05), (.07, -.18), (-.07, -.18), (-.13, -.05), (-.10, .06), (-.04, .11)], (.02, -.505, 1.78), (.98, .12, 0), (0, .07, 1), .03, 'hang_f', '#d9b25a')
# ============ PESCOÇO E CABEÇA (caveira-máscara de madeira e pedra)
m.loft([((0, .0, 4.28), .62, .50), ((0, -.38, 4.46), .48, .42), ((0, -.80, 4.62), .36, .33), ((0, -1.05, 4.66), .28, .26)], ['chest', 'neck', 'head'], bark, sides=9, up=(0, 0, 1), prof=ridges(9, seed=8), jit=.12)
for i in range(6): a = math.radians(-115 + i * 46); root([(math.sin(a) * .52, -.10, 4.36 + math.cos(a) * .42), (math.sin(a) * .56, -.48, 4.52 + math.cos(a) * .42), (math.sin(a) * .36, -.92, 4.63 + math.cos(a) * .32)], .11, .05, ['chest', 'neck'], seg=3, sides=4, g=.05)
hc = lambda p, u, n: mix(mix(mix(HORN, HORN2, .36 + .42 * n.z + .8 * noise.noise(p * 3.2)), ST0, .45 * clamp(-n.z + .2)), mix(MS, MS2, .4), .75 * sm((p.y + 1.22) / .3 + .5 * noise.noise(p * 4)))
hd = [(-.86, 4.72, .30, .28), (-1.04, 4.80, .40, .34), (-1.22, 4.78, .42, .33), (-1.40, 4.64, .30, .27), (-1.62, 4.48, .22, .20), (-1.84, 4.31, .19, .165), (-1.96, 4.20, .12, .10)]
m.loft([((0, y, z), rx, rz) for y, z, rx, rz in hd], 'head', hc, sides=10, up=(0, 0, 1), start=math.pi / 10, prof=[1, 1, 1.02, .86, .80, .80, .86, 1.02, 1, 1], jit=.10)
for x in (1, -1):
    H = lambda pts, c, w='head', **k: m.hull([(x * a, b, c_) for a, b, c_ in pts], w, c, **k)
    D = V((-x * .50, .84, -.18)); EC = V((x * .33, -1.36, 4.72)); fx = lambda pts: [(-x * a, b) for a, b in pts]   # (para fora, para cima) vistos de frente
    m.decal(EC, D, (0, 0, 1), fx([(-.20, -.10), (-.18, .04), (.0, .17), (.15, .22), (.17, .04), (.07, -.15), (-.08, -.20)]), .014, 'head', INK, depth=.14)
    m.decal(EC, D, (0, 0, 1), fx([(-.155, -.065), (-.05, .055), (.135, .155), (.125, .02), (.0, -.10)]), .050, 'head', lambda p, u, n: mix(G1, G2, u), 'mat_glow')
    m.loft([((x * .03, -1.60, 4.70), .07, .06), ((x * .16, -1.54, 4.85), .115, .085), ((x * .36, -1.38, 5.00), .125, .095), ((x * .56, -1.10, 5.14), .09, .07), ((x * .70, -.86, 5.24), 0, 0)], 'head', hc, sides=5, up=(0, -.5, 1))   # arcada franzida
    H([(.20, -1.56, 4.50), (.40, -1.30, 4.56), (.56, -1.02, 4.62), (.48, -.94, 4.48), (.38, -1.24, 4.38), (.22, -1.52, 4.40)], hc)   # zigoma
    m.spike((x * .47, -1.24, 4.80), (x * .80, .55, .55), .62, .075, .035, 'head', (G2, G0), mat='mat_glow', side=(0, .5, 1), bend=(0, .04, .10))   # chama do olhar
    H([(.05, -1.90, 4.40), (.10, -1.82, 4.40), (.12, -1.80, 4.33), (.07, -1.95, 4.31), (.07, -1.8, 4.3)], INK, jit=0)
    for i, (y, z, r_) in enumerate(((-1.90, 4.20, .125), (-1.78, 4.24, .165), (-1.62, 4.31, .18), (-1.46, 4.38, .18))): m.spike((x * r_, y, z), (x * .1, -.12, -1), (.30, .20, .24, .16)[i], .045, .038, 'head', (HORN, HORN2))
    for i in range(3): m.spike((x * (.40 + .03 * i), -1.0 + .10 * i, 4.60 - .12 * i), (x * .8, .9, -.25 - .3 * i), .50 - .08 * i, .10, .05, 'head', bark)
m.decal((-.02, -1.45, 4.72), (0, .75, -.66), (0, .4, 1), [(-.02, -.34), (.05, -.20), (.0, -.08), (.075, .06), (.03, .22), (.09, .36), (-.01, .24), (-.04, .08), (-.06, -.06), (.0, -.20)], .012, 'head', INK, depth=.06, center=(.01, .02))   # rachadura do focinho à testa
m.loft([((0, -1.02, 4.36), .30, .11), ((0, -1.26, 4.24), .255, .12), ((0, -1.58, 4.09), .175, .10), ((0, -1.82, 4.02), .13, .07), ((0, -1.90, 4.02), .06, .04)], 'jaw', hc, sides=7, up=(0, 0, 1), start=math.pi / 7, jit=.1)
for x in (1, -1):
    for i, (y, z, r_) in enumerate(((-1.82, 4.05, .085), (-1.66, 4.12, .13), (-1.48, 4.20, .16))): m.spike((x * r_, y, z), (x * .2, -.1, 1), (.26, .17, .15)[i], .04, .034, 'jaw', (HORN, HORN2))
for i in range(9): u = i / 8; x = (-1) ** i * (.03 + .10 * (1 - u)); m.spike((x, lerp(-1.80, -1.1, u), lerp(3.98, 4.16, u)), (x * 1.5, .25, -1), R.uniform(.45, .85) * (1.1 - .4 * abs(u - .4)), .07, .03, 'jaw', (MS, MS2), side=(1, 0, 0))
# ============ GALHADA
def antler(main, r0, tines, brk=False):
    P = [V(p) for p in main]; ac = lambda p, u, n: ramp(u, (0, BK1), (.3, HORN), (.75, HORN2), (1, '#fff6dc')); m.tube(P, r0, r0 * .5 if brk else 0, 'head', ac, sides=6, seg=len(P) + 1, gnarl=.10, cap0=False)
    for u, d, L in tines: q = V(catmull(P, 41)[round(u * 40)]); r = r0 * (1 - u * .75); m.spike(q - V(d).normalized() * r * .4, d, L, r * .78, r * .78, 'head', lambda p, u, n: ramp(u, (0, HORN), (.6, HORN2), (1, '#fff6dc')), mid=.7, bend=(0, -.03 * L, .16 * L) if L > .5 else None)
    if brk: e = P[-1]; d = (P[-1] - P[-2]).normalized(); [m.spike(e - d * .04, d + V([R.uniform(-.4, .4) for _ in 'xyz']), .20, .04, .04, 'head', '#fff0cf') for _ in range(3)]
antler([(.26, -1.02, 4.98), (.62, -.82, 5.30), (1.18, -.70, 5.42), (1.72, -.84, 5.72), (1.98, -1.02, 6.20), (1.88, -1.16, 6.62)], .165, [(.10, (.15, -1, .35), .55), (.30, (.0, -.35, 1), .82), (.48, (.25, -.7, .9), .66), (.62, (1, .1, .15), .62), (.80, (-.7, -.2, .8), .48), (.84, (1, -.1, .4), .42)])
antler([(-.26, -1.02, 4.98), (-.54, -.80, 5.36), (-1.0, -.72, 5.74), (-1.16, -.86, 6.24)], .175, [(.14, (-.2, -1, .3), .62), (.42, (-1, -.4, .25), .92), (.60, (.75, -.2, .9), .60), (.80, (-.8, -.3, .7), .55)], brk=True)
for q, L in (((.95, -.74, 5.30), .7), ((1.35, -.76, 5.46), .55), ((1.66, -.82, 5.62), .8), ((-.72, -.75, 5.42), .6)): m.spike(q, (0, .05, -1), L, .07, .022, 'head', (MS, MS2), side=(1, 0, 0))
# ============ BRAÇO DE GARRAS (esquerdo)
A, E, W = SHl, ELl, WRl
m.loft([((.72, .06, 4.02), .44, .46), (A + V((.02, 0, .04)), .46, .48), (A.lerp(E, .38) + V((.05, .02, 0)), .31, .32), (A.lerp(E, .78), .235, .24), (E + V((.04, .04, 0)), .29, .29), (E.lerp(W, .32), .27, .29), (E.lerp(W, .75), .20, .21), (W, .19, .19)], ['chest', 'arm_l', 'fore_l'], bark, sides=8, prof=ridges(8, seed=6), twist=80, jit=.12)
root([A + V((-.1, -.42, .1)), A.lerp(E, .4) + V((.12, -.32, 0)), E + V((-.12, -.24, .1)), E.lerp(W, .5) + V((.18, -.14, 0)), W + V((.1, .1, .1))], .12, .07, ['arm_l', 'fore_l'], sides=4); root([A + V((.35, .2, .1)), A.lerp(E, .5) + V((.22, .22, 0)), E + V((.2, -.1, -.1)), E.lerp(W, .6) + V((-.2, .1, 0))], .11, .06, ['arm_l', 'fore_l'], sides=4)
for u, L in ((.02, .72), (.30, .50), (.55, .36)): q = E.lerp(W, u); m.spike(q + V((.10, .16, 0)), (.55, 1, .45 - u * .5), L, .12, .10, 'fore_l', bark, bend=(0, 0, .16))
m.hull([HDl + V(p) for p in ((-.36, -.10, .06), (.30, -.18, .06), (-.30, .14, .12), (.26, .12, .12), (-.20, -.02, .50), (.20, -.02, .50), (0, .22, .30), (-.10, -.32, .04), (0, -.10, -.10), (.02, -.22, .34))], 'hand_l', stone)
def talon(o, d1, d2, L, r, b):  # dedo: falange de raiz + garra de obsidiana com fio luminoso
    o = V(o); a = o + V(d1) * L * .5; t = a + V(d2) * L * .62; m.loft([(o - V(d1) * .10, r, r), (o + V(d1) * L * .28, r * .86, r * .86), (a, r * 1.10, r * 1.05), (a.lerp(t, .30), r * .70, r * .80)], b, bark, sides=6, cap0=True); m.loft([(a.lerp(t, .20), r * .62, r * .86), (a.lerp(t, .58) + V((0, -.05, 0)), r * .42, r * .56), (t, 0, 0)], b, lambda p, u, n: ramp(u, (0, '#15181f'), (.55, '#39434f'), (1, '#8ff5dc')), sides=4, up=(0, -1, 0), cap0=False)
for i, (dx, dy) in enumerate(FI): talon(HDl + V((dx, dy, 0)), V((dx * .7, -.45, -.85)).normalized(), V((dx * .2, .05, -1)).normalized(), (1.0, 1.15, 1.02)[i], .125, f'fing_{i}')
talon(HDl + V((-.32, .10, .22)), V((-.85, -.35, -.45)).normalized(), V((-.1, -.35, -1)).normalized(), .82, .12, 'thumb')
# ============ BRAÇO-CLAVA (direito)
A, E, W = SHr, ELr, WRr
m.loft([((-.72, .06, 4.10), .52, .54), (A, .58, .58), (A.lerp(E, .42) + V((-.05, .03, 0)), .42, .43), (A.lerp(E, .80), .36, .36), (E + V((-.04, .05, 0)), .42, .42), (E.lerp(W, .45), .42, .42), (W, .46, .46), (W.lerp(HDr, .25), .50, .50)], ['chest', 'arm_r', 'fore_r', 'club'], bark, sides=8, prof=ridges(8, 1.15, .85, 9), twist=-90, jit=.12)
CC = V((-2.40, -.42, .98)); cw = lambda p: {'club': 1.} if p.z < 2.05 else ({'fore_r': 1.} if p.z > 2.5 else {'club': .5, 'fore_r': .5})
m.block(CC, (.66, .64, .74), 'club', stone, n=18, rot=(10, 20, 0)); m.block(CC + V((-.42, .22, -.30)), (.40, .40, .38), 'club', stone, n=11); m.block(CC + V((.36, -.30, -.42)), (.38, .36, .34), 'club', stone, n=11); m.block(CC + V((-.24, -.40, .34)), (.36, .30, .34), 'club', clean, n=11)
for i in range(7):  # raízes que estrangulam a pedra
    a = i / 7 * 6.283; p = lambda da, r, z, dx=0.: (CC.x + math.sin(a + da) * r + dx, CC.y - math.cos(a + da) * r, z); root([V(p(-.5, .34, 2.60)) + V((.06, .22, 0)), p(-.2, .50, 1.95), p(.25, .74, 1.35), p(.65, .76, .80), p(1.0, .46, .30)], .14, .06, cw, seg=6, sides=4, rmid=.15)
for d, L, r, z in (((-1, -.2, .15), .62, .19, .0), ((-.5, -1, -.05), .66, .20, -.05), ((.55, -.9, .2), .56, .17, .1), ((-.7, .8, .1), .60, .19, .0), ((.9, .2, -.2), .50, .17, -.15), ((-.3, -.75, -.75), .52, .17, -.2), ((-.8, .1, -.8), .50, .17, -.2)): q = CC + V(d).normalized() * .56 + V((0, 0, z)); m.spike(q, d, L, r, r * .85, 'club', lambda p, u, n: mix(clean(p, u, n), HORN2, u * .6))
for p_ in ([(-.30, -.66, .40), (-.05, -.76, .15), (.10, -.72, -.15), (-.05, -.70, -.42)], [(-.74, -.10, .30), (-.80, .05, -.02), (-.72, -.05, -.30)], [(.45, .50, .20), (.55, .42, -.15)]): m.tube([CC + V(q) for q in p_], .075, .02, 'club', (G2, G0), sides=4, seg=len(p_) + 1, gnarl=.3, mat='mat_glow', cap0=False, cap1=False)
# ============ PERNAS
for s, x in SD:
    H, K, A_ = sx(HP, x), sx(KN, x), sx(AN, x); W_ = ['thigh_' + s, 'shin_' + s, 'foot_' + s]
    m.loft([(H + V((-x * .12, 0, .22)), .40, .44), (H + V((x * .05, -.02, -.12)), .47, .50), (H.lerp(K, .58), .38, .40), (K + V((0, -.02, .02)), .40, .41), (K.lerp(A_, .5), .34, .36), (A_ + V((0, 0, .05)), .42, .44), (A_ + V((0, -.03, -.36)), .52, .56)], W_, bark, sides=8, up=(0, -1, 0), prof=ridges(8, seed=12), twist=35 * x, jit=.12)
    m.block(K + V((x * .05, -.30, .06)), (.32, .22, .34), 'shin_' + s, stone, n=11); m.block(A_ + V((x * .02, -.24, .14)), (.34, .30, .20), 'foot_' + s, stone, n=10)
    root([H + V((x * .32, -.30, .10)), H.lerp(K, .5) + V((x * .38, -.18, 0)), K + V((x * .30, .15, -.05)), K.lerp(A_, .6) + V((x * .10, .34, 0))], .12, .06, ['thigh_' + s, 'shin_' + s], sides=4)
    for i in range(6): t = i / 6 * 6.283 + .52; d = V((math.sin(t), -math.cos(t), 0)); L = .72 if d.y < 0 else .48; m.loft([(A_ + d * .26 + V((0, 0, -.06)), .17, .15), (A_ + d * (.28 + L * .5) + V((0, 0, -.20)), .115, .10), (A_ + d * (.34 + L) + V((0, 0, -.35)), 0, 0)], 'foot_' + s, bark, sides=4, up=(0, 0, 1), cap0=False)
# ============ RAÍZES/MUSGO PENDENTES
def hang(c, L, w, b, c0=MS, c1=MS2, side=(1, 0, 0), th=.03): m.spike(c, (R.uniform(-.06, .06), R.uniform(-.06, .06), -1), L, w, th, b, (c0, c1), side=side)
for i in (0, 1, 5, 6): x = -.54 + i * .18; m.tube([(x, -.32 + abs(x) * .3, 2.12), (x * 1.05, -.40 + abs(x) * .3, 1.75), (x * .95 + R.uniform(-.06, .06), -.38 + abs(x) * .3, 1.55 - R.uniform(.0, .5))], .075, 0, lambda p: {'hips': 1.} if p.z > 2.0 else {'hang_f': 1.}, barkd, sides=3, seg=3, cap0=False)
for i in range(5): x = -.5 + i * .25; m.tube([(x, .84 - abs(x) * .3, 2.2), (x * 1.05, .92 - abs(x) * .3, 1.75), (x + R.uniform(-.08, .08), .88 - abs(x) * .3, 1.5 - R.uniform(0, .5))], .08, 0, lambda p: {'hips': 1.} if p.z > 2.0 else {'hang_b': 1.}, bark, sides=3, seg=3, cap0=False)
for q, L, w, b in (((-1.9, -.40, 4.05), .8, .12, 'arm_r'), ((-1.55, -.55, 4.22), .65, .11, 'arm_r'), ((-2.2, .1, 3.95), .9, .12, 'arm_r'), ((-1.85, .45, 4.1), .75, .12, 'arm_r'), ((-2.1, -.2, 2.72), .5, .09, 'fore_r'), ((-2.45, .1, 2.75), .55, .09, 'fore_r'), ((1.55, -.40, 4.05), .7, .11, 'arm_l'), ((1.80, .20, 3.7), .8, .10, 'arm_l'), ((1.7, .38, 3.9), .7, .10, 'arm_l'), ((2.2, .1, 2.65), .65, .09, 'fore_l'), ((2.1, .30, 2.70), .5, .08, 'fore_l'), ((.25, 1.1, 4.0), .9, .13, 'chest'), ((-.35, 1.12, 4.1), 1.1, .13, 'chest'), ((-.75, .85, 4.0), .8, .12, 'chest'), ((.72, .82, 3.95), .8, .12, 'chest')): hang(q, L, w, b, side=(1, .3, 0) if abs(q[0]) < 1 else (.3, 1, 0))

# ================= ANIMAÇÃO
def feet(P, L=(0, 0, 0, 0), Rr=(0, 0, 0, 0), k=1.):
    for (s, x), (dx, dy, dz, pt) in zip(SD, (L, Rr)): c = abs(math.sin(math.radians(pt))) * .62; P.ik('thigh_' + s, 'shin_' + s, (x * .92 + dx, .12 + dy, .36 + dz + c), (x * .4, -1, 0)); P.world('foot_' + s, pt)
def beat(t, T, ph=0.):  # tum-tum
    u = (t / T + ph) % 1; e = lambda c, w: math.exp(-((u - c) / w) ** 2); return e(.10, .055) + .6 * e(.30, .06) + e(1.10, .055)
POSE = {'hips@': (0, 0, -.12), 'hips': (3, 0, 0), 'spine': (7, 0, 0), 'chest': (9, 0, 0), 'neck': (-8, 0, 0), 'head': (-6, 0, 0), 'jaw': (5, 0, 0), 'arm_l': (-16, -4, 0), 'fore_l': (-20, 0, 0), 'hand_l': (-6, 0, 0), 'fing_0': (10, 0, 0), 'fing_1': (12, 0, 0), 'fing_2': (8, 0, 0), 'thumb': (8, 0, 0), 'arm_r': (-9, 5, 0), 'fore_r': (-14, 0, 0), 'club': (3, 0, 0)}
FL, FR = (.05, -.16, 0, 0), (-.05, .14, 0, 0)
def idle(P, t):
    T = 4.; b = S(t, T); P.apply(POSE); P.apply({'hips@': (.05 * S(t, T, .1), 0, .035 * b), 'hips': (0, 1.2 * S(t, T, .1), 0), 'spine': (1.8 * b, -1.6 * S(t, T, .06), 1.5 * S(t, T, .22)), 'chest': (2.2 * S(t, T, -.07), 0, 2. * S(t, T, .18)), 'chest*': (1 + .015 * b, 1 + .005 * b, 1 + .02 * b), 'hump': (1.5 * S(t, T, -.12), 0, 0), 'neck': (2 * S(t, T, -.12), 0, 4 * S(t, T, .2)), 'head': (2.5 * S(t, T, -.18), 5 * S(t, T, .02), 7 * S(t, T, .25)), 'jaw': (6 + 6 * S(t, T, -.1), 0, 0),
        'rib_l': (0, 0, 4 + 5 * b), 'rib_r': (0, 0, -4 - 5 * b), 'arm_l': (3 * S(t, T, -.10), -2 - 1.5 * b, 0), 'fore_l': (4 * S(t, T, -.18), 0, 0), 'hand_l': (6 * S(t, T, -.26), 0, 0), 'arm_r': (2 * S(t, T, -.08), 2 + 1.5 * b, 0), 'fore_r': (2 * S(t, T, -.15), 0, 0), 'hang_f': (4 * S(t, T, -.2), 0, 0), 'hang_b': (4 * S(t, T, -.25), 0, 0), 'flag': (5 * S(t, T, -.1, 2), 4 * S(t, T, .1), 0)})
    for i in range(3): P.rot(f'fing_{i}', x=11 * S(t, T, -.32 - .06 * i))
    P.rot('thumb', x=8 * S(t, T, -.4)); P.scl('heart', 1 + .17 * beat(t, T / 3)); feet(P, FL, FR)
def gait(ph, stride, lift, st):
    ph %= 1
    if ph < st: k = ph / st; return (0, lerp(-stride / 2, stride / 2, k), 0, 0 if k < .72 else 20 * ((k - .72) / .28) ** 2)
    k = (ph - st) / (1 - st); return (0, lerp(stride / 2, -stride / 2, sm(k)), lift * math.sin(math.pi * k ** .8), lerp(20, -8, sm(k * 1.2)) if k < .8 else lerp(-8, 0, (k - .8) / .2))
def walk(P, t):
    T = 1.6; p = t / T; imp = math.exp(-((p * 2 % 1) / .16)) # tranco do passo
    P.apply(POSE); P.apply({'hips@': (.15 * S(t, T, .02), 0, -.02 + .08 * S(t, T, .10, 2)), 'hips': (2, 4.5 * S(t, T, .02), 8 * S(t, T, .22)), 'spine': (3 + 2 * S(t, T, .02, 2), -5 * S(t, T, .0), -6 * S(t, T, .2)), 'chest': (2.5 * S(t, T, -.05, 2), -4 * S(t, T, -.03), -9 * S(t, T, .18)), 'neck': (2 * S(t, T, -.1, 2), 2 * S(t, T, -.06), 3 * S(t, T, .2)), 'head': (3 * S(t, T, -.16, 2), 5 * S(t, T, -.08), 6 * S(t, T, .18)), 'jaw': (7 + 5 * S(t, T, -.05, 2), 0, 0), 'hump': (2.5 * S(t, T, -.16, 2), 0, 0),
        'arm_l': (-20 * S(t, T, .22) - 3, -3, 0), 'fore_l': (-9 - 11 * S(t, T, .13), 0, 0), 'hand_l': (-12 * S(t, T, .05), 0, 0), 'arm_r': (15 * S(t, T, .20) - 4, 3, 0), 'fore_r': (-8 + 8 * S(t, T, .1), 0, 0), 'club': (9 * S(t, T, .02), 0, 0), 'hang_f': (-5 + 9 * S(t, T, -.1, 2), 5 * S(t, T, .1), 0), 'hang_b': (8 + 9 * S(t, T, .2, 2), 5 * S(t, T, .1), 0), 'flag': (9 + 8 * S(t, T, -.1, 2), 7 * S(t, T, -.05), 0), 'rib_l': (0, 0, 4), 'rib_r': (0, 0, -4)})
    for i in range(3): P.rot(f'fing_{i}', x=-14 * S(t, T, -.03 - .04 * i))
    P.scl('heart', 1 + .17 * beat(t, T / 2)); feet(P, gait(p, 1.15, .36, .60), gait(p + .5, 1.15, .32, .60)); P.clear('arm_r', ['club'], .02); P.clear('fore_l', ['fing_0', 'fing_1', 'fing_2'], .02)
def fingers(c, sp=0.): return {'fing_0': (c, sp, 0), 'fing_1': (c, 0, 0), 'fing_2': (c, -sp, 0), 'thumb': (c * .7, sp, 0)}
def attack(P, t):
    k = keys(t, [(0, dict(POSE, **{'#l': FL[1:3], '#r': FR[1:3], 'rib_l': (0, 0, 4), 'rib_r': (0, 0, -4)})),
        (.34, dict({'hips@': (-.16, .20, -.06), 'hips': (-3, -4, 20), 'spine': (-8, -6, 14), 'chest': (-12, -8, 24), 'neck': (0, 0, -14), 'head': (4, 8, -26), 'jaw': (36, 0, 0), 'arm_l': (-112, -52, 0), 'fore_l': (-34, 0, 0), 'hand_l': (-22, 0, 0), 'arm_r': (18, 14, 0), 'fore_r': (-22, 0, 0), 'hang_f': (-10, 0, 0), 'flag': (-14, 0, 0), '#l': (-.30, .26), '#r': (.22, 0)}, **fingers(-28, 12)), 'out'),
        (.45, {'chest': (-15, -9, 27), 'arm_l': (-119, -56, 0), 'hand_l': (-28, 0, 0)}, 'lin'),
        (.60, dict({'hips@': (.12, -.34, -.34), 'hips': (10, 4, -14), 'spine': (20, 5, -12), 'chest': (22, 6, -24), 'neck': (-14, 0, 8), 'head': (-22, -6, 18), 'jaw': (14, 0, 0), 'arm_l': (-82, 22, 0), 'fore_l': (-16, 0, 14), 'hand_l': (18, 0, 0), 'arm_r': (34, 26, 0), 'fore_r': (-30, 0, 0), 'hang_f': (18, 0, 0), 'hang_b': (24, 0, 0), 'flag': (34, 0, 0), '#l': (-.72, 0), '#r': (.34, 0)}, **fingers(20, -4)), 'hard'),
        (.74, {'hips@': (.16, -.38, -.42), 'chest': (25, 8, -34), 'arm_l': (-60, 40, 0), 'fore_l': (-22, 0, 24), 'hand_l': (26, 0, 0), 'flag': (-8, 0, 0), '#l': (-.72, 0), '#r': (.34, 0)}, 'out'), (.90, {'#l': (-.72, 0)}),
        (1.35, dict(POSE, **{'hang_f': (0, 0, 0), 'hang_b': (0, 0, 0), 'flag': (0, 0, 0), '#l': FL[1:3], '#r': FR[1:3]}))]); P.apply(k)
    (ly, lz), (ry, _) = k['#l'], k['#r']; w = .16 * math.sin(math.pi * clamp((t - .98) / .3)); P.scl('heart', 1 + .2 * beat(t, .45)); feet(P, (.05, ly, lz + w, -20 * min(1, lz * 4)), (-.05, ry, 0, 0)); P.clear('arm_l', ['fing_0', 'fing_1', 'fing_2', 'thumb'], -.02); P.clear('arm_r', ['club'], .0)
def special(P, t):   # esmagar com os dois braços
    k = keys(t, [(0, dict(POSE, **{'#s': (0, 0)})),
        (.32, dict({'hips@': (0, .02, -.46), 'hips': (6, 0, 0), 'spine': (18, 0, 0), 'chest': (20, 0, 0), 'neck': (-10, 0, 0), 'head': (4, 0, 0), 'jaw': (0, 0, 0), 'arm_l': (24, -16, 0), 'arm_r': (26, 14, 0), 'fore_l': (-34, 0, 0), 'fore_r': (-26, 0, 0), '#s': (.1, 0)}, **fingers(26))),
        (.95, dict({'hips@': (0, .26, .10), 'hips': (-7, 0, 0), 'spine': (-13, 0, 0), 'chest': (-18, 0, 0), 'neck': (-8, 0, 0), 'head': (-12, 0, 0), 'jaw': (44, 0, 0), 'arm_l': (-136, -20, 0), 'arm_r': (-140, 16, 0), 'fore_l': (-28, 0, 0), 'fore_r': (-22, 0, 0), 'club': (-12, 0, 0), 'hand_l': (-10, 0, 0), 'rib_l': (0, 0, 30), 'rib_r': (0, 0, -30), 'hang_f': (-10, 0, 0), 'flag': (-20, 0, 0), '#s': (.24, 0)}, **fingers(-26, 10))),
        (1.46, {'hips@': (0, .30, .14), 'chest': (-23, 0, 0), 'head': (-20, 0, 0), 'jaw': (56, 0, 0), 'arm_l': (-146, -18, 0), 'arm_r': (-150, 14, 0)}, 'lin'),
        (1.66, dict({'hips@': (0, -.42, -.60), 'hips': (16, 0, 0), 'spine': (26, 0, 0), 'chest': (28, 0, 0), 'neck': (-24, 0, 0), 'head': (-24, 0, 0), 'jaw': (26, 0, 0), 'arm_l': (-106, 8, 0), 'arm_r': (-104, -6, 0), 'fore_l': (-8, 0, 0), 'fore_r': (-6, 0, 0), 'hand_l': (4, 0, 0), 'club': (6, 0, 0), 'rib_l': (0, 0, 4), 'rib_r': (0, 0, -4), 'hang_f': (22, 0, 0), 'hang_b': (30, 0, 0), 'flag': (40, 0, 0), 'hump': (8, 0, 0), '#s': (.24, 0)}, **fingers(26))), (1.7, {'hips@': (0, -.44, -.66), 'chest': (30, 0, 0)}, 'out')]); P.apply(k)
    q = sm((t - .6) / .4) * (t < 1.48); P.apply({'spine': (0, 0, 1.4 * math.sin(t * 74) * q), 'arm_l': (2 * math.sin(t * 67) * q, 0, 0), 'arm_r': (2 * math.sin(t * 71 + 1) * q, 0, 0), 'head': (0, 2 * math.sin(t * 60) * q, 0)}); sp = k['#s'][0]; P.scl('heart', 1 + .22 * beat(t, .5) + .25 * q); feet(P, (.05 + sp, -.16, 0, 0), (-.05 - sp, .14, 0, 0)); P.clear('arm_l', ['fing_0', 'fing_1', 'fing_2'], -.10); P.clear('arm_r', ['club'], -.10)
def special2(P, t):  # varrida horizontal com a clava
    k = keys(t, [(0, dict(POSE, **{'#l': FL[1:3], '#r': FR[1:3]})),
        (.55, dict({'hips@': (-.24, .12, -.26), 'hips': (2, -5, -14), 'spine': (4, -7, -13), 'chest': (2, -9, -20), 'neck': (-4, 0, 16), 'head': (-6, 8, 28), 'jaw': (22, 0, 0), 'arm_r': (0, 84, -8), 'fore_r': (-10, 16, 0), 'club': (0, 14, 0), 'arm_l': (-62, -8, 0), 'fore_l': (-52, 0, 20), 'flag': (0, -16, 0), 'hang_f': (0, 10, 0), '#l': (-.42, 0), '#r': (.40, 0)}, **fingers(-14, 8)), 'io'),
        (1.02, {'hips@': (-.30, .18, -.34), 'spine': (4, -9, -16), 'chest': (2, -11, -26), 'arm_r': (0, 92, -14), 'jaw': (42, 0, 0), '#l': (-.42, 0), '#r': (.40, 0)}, 'lin'),
        (1.18, {'arm_r': (0, 74, 26), 'chest': (10, 0, 14)}, 'in'),
        (1.27, dict({'hips@': (.20, -.26, -.38), 'hips': (8, 4, 20), 'spine': (12, 6, 20), 'chest': (12, 8, 34), 'neck': (-12, 0, -12), 'head': (-10, -6, -30), 'jaw': (52, 0, 0), 'arm_r': (0, 62, 62), 'fore_r': (0, -6, 0), 'club': (0, -8, 0), 'arm_l': (34, -44, 0), 'fore_l': (-26, 0, 0), 'flag': (0, 44, 0), 'hang_f': (0, -26, 0), 'hang_b': (0, -26, 0), '#l': (-.42, 0), '#r': (.40, 0)}, **fingers(-20, 10)), 'lin'), (1.3, {'hips': (8, 4, 23), 'chest': (12, 8, 38), 'arm_r': (0, 60, 68)}, 'out')]); P.apply(k)
    q = sm((t - .3) / .4) * (t < 1.04); P.apply({'arm_r': (0, 1.6 * math.sin(t * 70) * q, 0), 'chest': (0, 0, 1.1 * math.sin(t * 64) * q)}); P.scl('heart', 1 + .22 * beat(t, .5)); feet(P, (.22, k['#l'][0], 0, 0), (-.22, k['#r'][0], 0, 0)); P.clear('arm_r', ['club'], .12, x=0, y=2.5)
def cast(P, t):      # crava as garras no chão e chama as raízes
    k = keys(t, [(0, dict(POSE, **{'#s': (0, 0)})),
        (.42, dict({'hips@': (.10, .16, .04), 'hips': (-5, 0, 10), 'spine': (-10, -6, 8), 'chest': (-14, -8, 14), 'neck': (0, 0, -8), 'head': (0, 6, -14), 'jaw': (18, 0, 0), 'arm_l': (-132, -14, 0), 'fore_l': (-40, 0, 0), 'hand_l': (-14, 0, 0), 'arm_r': (12, 20, 0), 'fore_r': (-30, 0, 0), '#s': (0, 0)}, **fingers(-34, 14)), 'out'), (.50, {'arm_l': (-137, -14, 0)}, 'lin'),
        (.66, dict({'hips@': (.10, -.40, -.78), 'hips': (16, 4, -8), 'spine': (24, 4, -8), 'chest': (26, 6, -12), 'neck': (-22, 0, 4), 'head': (-14, 0, 8), 'jaw': (8, 0, 0), 'arm_l': (-94, 6, 0), 'fore_l': (-6, 0, 0), 'hand_l': (22, 0, 0), 'arm_r': (10, 40, 0), 'fore_r': (-26, 0, 0), 'flag': (30, 0, 0), 'hang_b': (26, 0, 0), '#s': (1, 0)}, **fingers(18, 10)), 'hard'),
        (.80, {'flag': (-6, 0, 0), 'rib_l': (0, 0, 10), 'rib_r': (0, 0, -10)}, 'out'), (1.05, {'chest': (22, 5, -10), 'neck': (-30, 0, 4), 'head': (-34, 0, 4), 'jaw': (56, 0, 0), 'rib_l': (0, 0, 44), 'rib_r': (0, 0, -44)}, 'io'), (1.4, {'chest': (20, 5, -10), 'head': (-38, 0, 2), 'jaw': (60, 0, 0), 'flag': (8, 0, 0)}, 'lin')]); P.apply(k)
    q = sm((t - .72) / .3); P.apply({'spine': (1.2 * math.sin(t * 78) * q, 0, 0), 'head': (0, 2.6 * math.sin(t * 66) * q, 0), 'arm_r': (0, 2 * math.sin(t * 58) * q, 0)}); P.scl('heart', 1 + .2 * beat(t, .35) + .45 * q); s = k['#s'][0]; feet(P, (.05, -.16 - .18 * s, 0, 0), (-.05, .14 + .20 * s, 0, 0)); P.clear('arm_l', ['fing_0', 'fing_1', 'fing_2'], -.38, x=-2); P.clear('arm_r', ['club'], -.02, x=0, y=2.5)
def enrage(P, t):    # rugido de peito aberto
    k = keys(t, [(0, dict(POSE, **{'#s': (0, 0), 'rib_l': (0, 0, 0), 'rib_r': (0, 0, 0)})),
        (.36, dict({'hips@': (0, 0, -.62), 'hips': (10, 0, 0), 'spine': (24, 0, 0), 'chest': (30, 0, 0), 'neck': (16, 0, 0), 'head': (20, 0, 0), 'jaw': (0, 0, 0), 'arm_l': (-44, 26, 0), 'arm_r': (-34, -16, 0), 'fore_l': (-74, 0, -14), 'fore_r': (-44, 0, 8), 'rib_l': (0, 0, -8), 'rib_r': (0, 0, 8), '#s': (0, 0)}, **fingers(44))),
        (.60, dict({'hips@': (0, .16, .06), 'hips': (-6, 0, 0), 'spine': (-13, 0, 0), 'chest': (-18, 0, 0), 'neck': (-14, 0, 0), 'head': (-26, 0, 0), 'jaw': (58, 0, 0), 'arm_l': (-40, -76, 0), 'arm_r': (-34, 66, 0), 'fore_l': (-46, 0, 0), 'fore_r': (-36, 0, 0), 'hand_l': (-24, 0, 0), 'rib_l': (0, 0, 82), 'rib_r': (0, 0, -82), 'hump': (-6, 0, 0), 'flag': (-30, 0, 0), 'hang_f': (-18, 0, 0), '#s': (1, 0)}, **fingers(-36, 18)), 'back'),
        (1.25, {'chest': (-21, 0, 0), 'head': (-32, 0, 0), 'jaw': (64, 0, 0), 'arm_l': (-44, -82, 0), 'arm_r': (-38, 72, 0), 'rib_l': (0, 0, 88), 'rib_r': (0, 0, -88), '#s': (1, 0)}, 'lin'),
        (1.5, dict({'hips@': (0, .02, -.10), 'hips': (0, 0, 0), 'spine': (2, 0, 0), 'chest': (0, 0, 0), 'neck': (-8, 0, 0), 'head': (-10, 0, 0), 'jaw': (26, 0, 0), 'arm_l': (-26, -30, 0), 'arm_r': (-20, 26, 0), 'fore_l': (-34, 0, 0), 'fore_r': (-22, 0, 0), 'hand_l': (-8, 0, 0), 'rib_l': (0, 0, 34), 'rib_r': (0, 0, -34), 'hump': (0, 0, 0), 'flag': (6, 0, 0), 'hang_f': (6, 0, 0), '#s': (1, 0)}, **fingers(0, 4)))]); P.apply(k)
    q = sm((t - .5) / .1) * sm((1.4 - t) / .2); P.apply({'chest': (0, 0, 2.2 * math.sin(t * 82) * q), 'head': (1.5 * math.sin(t * 95) * q, 4.5 * math.sin(t * 73) * q, 0), 'arm_l': (0, 3 * math.sin(t * 77) * q, 0), 'arm_r': (0, 3 * math.sin(t * 69) * q, 0), 'flag': (12 * math.sin(t * 40) * q, 0, 0)}); P.scl('heart', 1 + .75 * q + .22 * beat(t, .3)); s = k['#s'][0]; feet(P, (.05 + .22 * s, -.16, 0, 0), (-.05 - .22 * s, .14, 0, 0)); P.clear('arm_r', ['club'], .0, x=0, y=2.5)
def hit(P, t):
    P.apply(keys(t, [(0, POSE), (.08, {'hips@': (0, .12, -.17), 'spine': (-1, 0, 5), 'chest': (-4, 4, 10), 'neck': (-14, 0, 6), 'head': (-20, -10, 12), 'jaw': (34, 0, 0), 'arm_l': (-22, -14, 0), 'arm_r': (-12, 11, 0), 'rib_l': (0, 0, -10), 'rib_r': (0, 0, 10), 'flag': (-18, 0, 0), 'hang_f': (-10, 0, 0)}, 'out'), (.42, dict(POSE, rib_l=(0, 0, 0), rib_r=(0, 0, 0), flag=(0, 0, 0), hang_f=(0, 0, 0)))])); P.scl('heart', 1 + .35 * math.sin(math.pi * clamp(t / .3))); feet(P, FL, FR)
def death(P, t):
    k = keys(t, [(0, dict(POSE, **{'#k': (0, 0), 'heart*': 1.})),
        (.30, dict({'hips@': (0, .24, -.02), 'hips': (-6, 0, 0), 'spine': (-14, 0, 10), 'chest': (-20, 6, 14), 'neck': (-10, 0, 0), 'head': (-30, 12, -10), 'jaw': (60, 0, 0), 'arm_l': (-60, -54, 0), 'arm_r': (-24, 36, 0), 'fore_l': (-70, 0, 0), 'rib_l': (0, 0, 80), 'rib_r': (0, 0, -80), 'heart*': 1.9, 'flag': (-24, 0, 0), '#k': (0, 0)}, **fingers(-34, 14)), 'out'),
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
m.action('idle', 4., idle, True); m.action('walk', 1.6, walk, True); m.action('attack', 1.35, attack); m.action('special', 1.7, special); m.action('special2', 1.3, special2); m.action('cast', 1.4, cast); m.action('enrage', 1.5, enrage); m.action('hit', .42, hit); m.action('death', 2.5, death)
m.build(.005, .006)
