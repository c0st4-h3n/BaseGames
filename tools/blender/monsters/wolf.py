"""mob_wolf — Lobo das Brumas."""
from mlib import *
m = Model('mob_wolf', 7); m.gain = 1.12; m.ao_dist = .28; m.grad = (0., .95, .66, 1.12); R = m.rng
BACK, MAIN, SIDE, BELLY, TIP = '#2a3350', '#5b7195', '#7f97b8', '#c3cfdd', '#cfe6fa'
B = m.bone
B('root', (0, 0, 0), (0, 0, .2)); B('hips', (0, .42, .80), (0, .10, .82), 'root'); B('spine', (0, .10, .82), (0, -.22, .80), 'hips'); B('chest', (0, -.22, .80), (0, -.52, .84), 'spine')
B('neck', (0, -.52, .86), (0, -.76, .97), 'chest'); B('head', (0, -.76, .97), (0, -1.2, .90), 'neck'); B('jaw', (0, -.84, .90), (0, -1.12, .83), 'head')
B('tail1', (0, .56, .84), (0, .80, .74), 'hips'); B('tail2', (0, .80, .74), (0, 1.02, .60), 'tail1'); B('tail3', (0, 1.02, .60), (0, 1.26, .50), 'tail2')
SD = (('l', 1), ('r', -1))
for s, x in SD:
    B('ear_' + s, (x * .09, -.80, 1.08), (x * .13, -.76, 1.28), 'head')
    B('fup_' + s, (x * .16, -.42, .74), (x * .17, -.31, .45), 'chest'); B('flo_' + s, (x * .17, -.31, .45), (x * .16, -.40, .10), 'fup_' + s); B('fpaw_' + s, (x * .16, -.40, .10), (x * .16, -.54, .02), 'flo_' + s)
    B('hth_' + s, (x * .14, .44, .78), (x * .18, .28, .47), 'hips'); B('hsh_' + s, (x * .18, .28, .47), (x * .16, .60, .32), 'hth_' + s); B('hmt_' + s, (x * .16, .60, .32), (x * .16, .53, .08), 'hsh_' + s); B('hpaw_' + s, (x * .16, .53, .08), (x * .16, .40, .02), 'hmt_' + s)
# --- pelagem: cor por orientação/altura
def fur(p, u, n):
    k = clamp(.5 + n.z * .62 + (p.z - .8) * .7); return ramp(k, (0, BELLY), (.32, SIDE), (.6, MAIN), (.95, BACK))
body = [(.68, .80, .07, .09), (.60, .80, .15, .17), (.44, .79, .185, .215), (.22, .80, .155, .185), (.04, .815, .15, .165), (-.16, .79, .195, .235), (-.36, .775, .225, .285), (-.52, .80, .20, .27), (-.64, .84, .13, .19)]
bp = [1.06, 1.0, 1, 1, .98, .96, .98, 1, 1, 1.0]
m.loft([((0, y, z), rx, rz) for y, z, rx, rz in body], ['hips', 'spine', 'chest'], fur, sides=10, up=(0, 0, 1), prof=bp, jit=.1)
m.loft([((0, -.44, .84), .17, .23), ((0, -.60, .90), .155, .20), ((0, -.76, .965), .125, .145), ((0, -.84, .98), .10, .11)], ['chest', 'neck', 'head'], fur, sides=9, up=(0, 0, 1))
# cernelha/espinhaço eriçado
tuft = lambda k: (lambda p, u, n: mix(mix(BACK, MAIN, k), TIP, u ** 1.5 * (.55 + .4 * k)))
for i in range(13):
    u = i / 12; y = lerp(-.74, .60, u); z = 1.10 if u < .25 else lerp(1.09, .955, (u - .25) / .75); z = lerp(1.07, 1.06, u * 4) if u < .25 else z
    L = (.17 + .15 * math.exp(-((u - .28) / .2) ** 2)) * R.uniform(.9, 1.15); w = ['neck', 'chest', 'spine', 'hips']
    m.spike((R.uniform(-.015, .015), y, z - .05), (R.uniform(-.18, .18), 1, .75 - .3 * u), L, .058, .03, w, tuft(.15), side=(1, 0, 0), bend=(0, .02, .015))
    if 0 < i < 11:
        for x in (1, -1): m.spike((x * .07, y + .04, z - .075), (x * .55, 1, .42), L * .82, .055, .024, w, tuft(.35), side=(1, .1, -.5 * x))
# juba em camadas (pescoço/peito)
for ring, (y, z, rx, rz, L, n) in enumerate([(-.72, .955, .13, .15, .17, 5), (-.60, .90, .165, .20, .21, 5), (-.45, .83, .205, .26, .22, 5)]):
    for x in (1, -1):
        for i in range(n):
            a = math.radians(lerp(52, 172, (i + .5 * (ring % 2)) / n)); nx, nz = math.sin(a) * x, math.cos(a); p = V((nx * rx * .93, y, z + nz * rz * .93))
            k = clamp((a - .9) / 1.8); m.spike(p, (nx * .5, .95, nz * .5 - .15), L * R.uniform(.85, 1.15), .075, .024, ['neck', 'chest'], (lambda k: lambda p, u, n: mix(mix(MAIN, BELLY, k), TIP, u * .6))(k * .8), side=(nz, 0, -nx))
# cauda
m.loft([((0, .54, .84), .06, .07), ((0, .70, .80), .085, .095), ((0, .88, .70), .105, .11), ((0, 1.05, .585), .09, .095), ((0, 1.20, .52), .045, .05), ((0, 1.34, .50), 0, 0)], ['hips', 'tail1', 'tail2', 'tail3'], lambda p, u, n: mix(fur(p, u, n), TIP, sm((u - .55) / .4)), sides=7, up=(0, 0, 1))
for i in range(5):
    u = i / 4; y = lerp(.66, 1.12, u); z = lerp(.86, .60, u); x = (-1) ** i
    m.spike((x * .03, y, z - .02), (x * .3, 1, .12 - .3 * u), .18, .05, .025, ['tail1', 'tail2', 'tail3'], tuft(.5), side=(1, 0, 0)); m.spike((x * .02, y, z - .14), (-x * .25, 1, -.75), .15, .05, .02, ['tail1', 'tail2', 'tail3'], tuft(.9), side=(1, 0, 0))
# --- cabeça
m.loft([((0, -.72, 1.0), .10, .10), ((0, -.82, 1.015), .135, .115), ((0, -.905, 1.005), .125, .10), ((0, -.965, .965), .078, .068), ((0, -1.10, .935), .060, .050), ((0, -1.20, .918), .046, .040), ((0, -1.235, .908), .022, .02)],
       'head', lambda p, u, n: ramp(u, (0, MAIN), (.35, BACK if n.z > .5 else MAIN), (.55, BACK if n.z > .55 else SIDE), (.8, SIDE), (.93, '#8b97a8'), (1, '#20232c')), sides=8, up=(0, 0, 1), start=math.pi / 8, prof=[1, 1, 1, .92, .8, .8, .92, 1])
m.hull([(x * .032, -1.215, .945) for x in (1, -1)] + [(x * .036, -1.245, .925) for x in (1, -1)] + [(0, -1.25, .895), (0, -1.2, .955), (0, -1.19, .90)], 'head', '#0f1015')
# mandíbula + boca
m.loft([((0, -.85, .905), .072, .035), ((0, -.98, .872), .052, .028), ((0, -1.10, .852), .040, .022), ((0, -1.165, .850), .018, .012)], 'jaw', lambda p, u, n: '#4a1520' and C('#5b1d29') if n.z > .5 else mix(SIDE, BELLY, u), sides=6, up=(0, 0, 1), start=math.pi / 6)
for x in (1, -1):
    m.spike((x * .042, -1.165, .90), (x * .06, .05, -1), .085, .017, .015, 'head', ('#cfc7b2', '#fff8e6')); m.spike((x * .05, -1.05, .905), (0, 0, -1), .045, .018, .012, 'head', '#e4dcc6', side=(0, 1, 0))
    m.spike((x * .030, -1.135, .862), (x * .1, 0, 1), .065, .014, .012, 'jaw', ('#cfc7b2', '#fff8e6'))
    # sobrancelha em cunha + olho
    m.hull([(x * .035, -.985, 1.022), (x * .035, -.90, 1.088), (x * .135, -.845, 1.085), (x * .142, -.90, 1.045), (x * .085, -.965, 1.018), (x * .12, -.80, 1.05)], 'head', BACK)
    m.hull([(x * .062, -.985, .994), (x * .078, -.972, 1.022), (x * .134, -.905, 1.046), (x * .137, -.896, 1.022), (x * .095, -.955, .985), (x * .08, -.90, 1.01)], 'head', lambda p, u, n: ramp(u, (0, '#ff8a10'), (1, '#ffd658')), 'mat_glow')
    # orelha
    m.hull([(x * .035, -.80, 1.09), (x * .152, -.785, 1.05), (x * .09, -.735, 1.075), (x * .085, -.845, 1.085), (x * .135, -.755, 1.30)], 'ear_' + 'lr'[x < 0], (MAIN, BACK), wp=(x * .09, -.79, 1.1))
    m.hull([(x * .058, -.838, 1.10), (x * .130, -.818, 1.09), (x * .133, -.768, 1.25), (x * .09, -.80, 1.10)], 'ear_' + 'lr'[x < 0], '#7d5a66')
    # bochechas
    for i in range(4): m.spike((x * .11, -.86 + .025 * i, .985 - .035 * i), (x * (.75 - .1 * i), .95, -.12 - .22 * i), .15, .045, .018, 'head', tuft(.55 + .12 * i), side=(0, -.3, 1))
# --- pernas
for s, x in SD:
    leg = lambda p, u, n: ramp(p.z, (.05, '#46546f'), (.16, '#9fb0c6'), (.34, SIDE), (.62, MAIN), (.8, MAIN))
    W = ['chest', 'fup_' + s, 'flo_' + s]
    m.loft([((x * .15, -.44, .86), .055, .11), ((x * .175, -.42, .74), .085, .145), ((x * .185, -.36, .58), .07, .105), ((x * .17, -.31, .45), .048, .066), ((x * .165, -.345, .30), .036, .045), ((x * .16, -.385, .15), .034, .04), ((x * .16, -.405, .08), .046, .05)], ['fup_' + s, 'flo_' + s], leg, sides=6, up=(0, -1, 0))
    m.spike((x * .172, -.27, .50), (x * .1, 1, -.25), .14, .05, .025, ['fup_' + s, 'flo_' + s], tuft(.6), side=(0, 0, 1))
    m.loft([((x * .13, .50, .90), .06, .12), ((x * .165, .44, .78), .10, .17), ((x * .19, .37, .62), .09, .135), ((x * .18, .32, .48), .058, .085), ((x * .17, .45, .395), .042, .058), ((x * .16, .585, .325), .034, .044), ((x * .16, .575, .20), .031, .036), ((x * .16, .535, .08), .042, .048)], ['hth_' + s, 'hsh_' + s, 'hmt_' + s], leg, sides=6, up=(0, -1, .25))
    m.spike((x * .165, .60, .34), (0, 1, .35), .10, .035, .02, 'hmt_' + s, tuft(.6), side=(0, 0, 1))
    for i in range(3): m.spike((x * .245, .46 + .05 * i, .72 - .10 * i), (x * .25, .8, -.7), .16, .055, .022, 'hth_' + s, tuft(.45 + .15 * i), side=(0, .6, .8))
    for i in range(3): m.spike((x * .22, -.36 + .03 * i, .76 - .09 * i), (x * .3, .9, -.45), .15, .055, .022, ['chest', 'fup_' + s], tuft(.4 + .15 * i), side=(0, .4, .9))
    for b, y in (('fpaw_' + s, -.47), ('hpaw_' + s, .46)):
        c = x * .16; m.hull([(c + a * .058, y + .07, .0) for a in (1, -1)] + [(c + a * .070, y - .05, .0) for a in (1, -1)] + [(c + a * .042, y - .105, .012) for a in (1, -1)] + [(c + a * .045, y + .05, .085) for a in (1, -1)] + [(c + a * .045, y - .05, .07) for a in (1, -1)], b, ('#465470', '#8b9cb6'))
        for a in (-1, 0, 1): m.spike((c + a * .038, y - .085 + abs(a) * .012, .026), (a * .15, -1, -.35), .062, .014, .013, b, ('#1a1c24', '#cfd6df'))

# ================= animação
FY, HY = -.40, .53
def feet(P, tg):
    """tg[nome]=(dx,dy,dz,pitch da pata) para fl fr hl hr"""
    for s, x in SD:
        dx, dy, dz, pt = tg.get('f' + s, (0, 0, 0, 0)); a = math.radians(pt); tl = max(0, math.sin(a))
        P.ik('fup_' + s, 'flo_' + s, (x * .16 + dx, FY + dy, .10 + dz + tl * .16), (0, 1, .1)); P.world('fpaw_' + s, pt)
        dx, dy, dz, pt = tg.get('h' + s, (0, 0, 0, 0)); a = math.radians(pt * .6)
        ank = V((x * .16 + dx, HY + dy, .08 + dz + max(0, math.sin(math.radians(pt))) * .15)); hk = ank + Matrix.Rotation(a, 3, 'X') @ V((0, .07, .24))
        P.ik('hth_' + s, 'hsh_' + s, hk, (0, -1, .1)); P.aim('hmt_' + s, ank - hk, (0, -1, 0), (0, -1, 0)); P.world('hpaw_' + s, pt)
def gait(ph, stride, lift, st):
    ph %= 1
    if ph < st: k = ph / st; return (0, lerp(-stride / 2, stride / 2, k), 0, 0 if k < .7 else 38 * ((k - .7) / .3) ** 2)
    k = (ph - st) / (1 - st); e = sm(k); return (0, lerp(stride / 2, -stride / 2, e), lift * math.sin(math.pi * k ** .85), lerp(38, -14, sm(k * 1.3)) if k < .85 else lerp(-14, 0, (k - .85) / .15))
def tail(P, t, T, ax, az, base=0, n=1):
    for i in range(3): P.rot('tail%d' % (i + 1), x=base + S(t, T, -.10 * (i + 1), n) * ax * (1 + .3 * i), z=S(t, T, -.12 * (i + 1), 1) * az * (1 + .35 * i))
def idle(P, t):
    T = 2.8; b = S(t, T); P.apply({'hips@': (0, 0, -.012 + .008 * b), 'spine': (1.5 * b, 0, 0), 'chest': (-1.5 * b, 0, 0), 'chest*': (1 + .025 * b, 1, 1 + .02 * b), 'neck': (8 + 2.5 * S(t, T, -.1), 0, 3 * S(t, T, .2)), 'head': (-5 - 2 * S(t, T, -.15), 3 * S(t, T, .1), 8 * S(t, T, .22)), 'jaw': (6 + 4 * S(t, T, .1, 2), 0, 0)})
    e = lambda c: math.exp(-((t - c) / .07) ** 2); P.rot('ear_l', y=-16 * e(1.0), z=14 * e(1.0)); P.rot('ear_r', y=16 * (e(1.75) + e(1.95)))
    tail(P, t, T, 3, 9, 4); feet(P, {})
def walk(P, t):
    T = .8; P.apply({'hips@': (0, 0, -.03 + .016 * S(t, T, .1, 2)), 'hips': (0, 3 * S(t, T), 4 * S(t, T, .05)), 'spine': (0, 0, -4 * S(t, T, .05)), 'chest': (1.5 * S(t, T, .3, 2), -3 * S(t, T), -3 * S(t, T, .05)), 'neck': (14 + 2.5 * S(t, T, .2, 2), 0, 2 * S(t, T)), 'head': (-10 - 2.5 * S(t, T, .1, 2), 0, 1 * S(t, T)), 'jaw': (7 + 3 * S(t, T, 0, 2), 0, 0)})
    tail(P, t, T, 4, 9, 2, 2); p = t / T; feet(P, {'fl': gait(p, .42, .11, .55), 'hr': gait(p + .06, .42, .10, .55), 'fr': gait(p + .5, .42, .11, .55), 'hl': gait(p + .56, .42, .10, .55)})
def run(P, t):
    T = .5; c = S(t, T); fl = S(t, T, .02)  # galope: coluna flexiona e estende
    P.apply({'hips@': (0, -.02 * c, .02 + .055 * S(t, T, .30)), 'hips': (14 * fl, 0, 0), 'spine': (-13 * fl, 0, 0), 'chest': (-13 * fl - 2, 0, 0), 'neck': (10 + 11 * S(t, T, -.06), 0, 0), 'head': (-8 + 3 * S(t, T, -.12), 0, 0), 'jaw': (13 + 5 * c, 0, 0), 'ear_l': (-32, 0, 0), 'ear_r': (-32, 0, 0)})
    tail(P, t, T, 13, 2, -14); p = t / T; feet(P, {'hl': gait(p + .02, .80, .17, .36), 'hr': gait(p + .12, .80, .17, .36), 'fl': gait(p + .52, .82, .20, .36), 'fr': gait(p + .64, .82, .20, .36)})
def attack(P, t):
    k = keys(t, [(0, {'hips@': (0, 0, 0), 'hips': (0, 0, 0), '#f': (0, 0, 0), '#h': (0, 0, 0), 'jaw': (6, 0, 0), 'neck': (8, 0, 0), 'head': (-5, 0, 0)}),
        (.17, {'hips@': (0, .22, -.17), 'hips': (13, 0, 0), 'spine': (4, 0, 0), 'chest': (4, 0, 0), 'neck': (24, 0, 0), 'head': (-38, 0, 0), 'jaw': (14, 0, 0), '#f': (.03, 0, 0), '#h': (0, 0, 0), 'tail1': (-30, 0, 0), 'tail2': (-10, 0, 0), 'ear_l': (-45, 0, 0), 'ear_r': (-45, 0, 0)}, 'out'),
        (.25, {'hips@': (0, -.22, .10), 'hips': (-27, 0, 0), 'neck': (-4, 0, 0), 'head': (0, 0, 0), 'jaw': (55, 0, 0), '#f': (-.48, .62, 10), '#h': (.06, .02, 40)}, 'lin'),
        (.30, {'hips@': (0, -.52, .10), 'hips': (-14, 0, 0), 'spine': (-3, 0, 0), 'chest': (2, 0, 0), 'neck': (18, 0, 0), 'head': (4, 12, 0), 'jaw': (0, 0, 0), '#f': (-.80, .50, 15), '#h': (.02, .16, 55), 'tail1': (30, 0, 0), 'tail2': (16, 0, 0)}, 'lin'),
        (.38, {'hips@': (0, -.54, -.02), 'hips': (2, 0, 0), 'neck': (26, 0, 0), 'head': (6, 20, 16), 'jaw': (0, 0, 0), '#f': (-.72, 0, 0), '#h': (-.24, .13, 40)}, 'lin'),
        (.48, {'hips@': (0, -.40, -.09), 'hips': (6, 0, 0), 'spine': (0, 0, 0), 'neck': (14, 0, 0), 'head': (-4, -16, -14), '#f': (-.50, 0, 0), '#h': (-.30, 0, 0), 'ear_l': (-20, 0, 0), 'ear_r': (-20, 0, 0), 'jaw': (4, 0, 0), 'tail1': (-6, 0, 0)}),
        (.8, {'hips@': (0, 0, 0), 'hips': (0, 0, 0), 'chest': (0, 0, 0), 'neck': (8, 0, 0), 'head': (-5, 0, 0), 'jaw': (6, 0, 0), '#f': (0, 0, 0), '#h': (0, 0, 0), 'tail1': (4, 0, 0), 'tail2': (4, 0, 0), 'ear_l': (0, 0, 0), 'ear_r': (0, 0, 0)})])
    P.apply(k); y, z, pt = k['#f']; hy, hz, hp = k['#h']; w = .10 * math.sin(math.pi * clamp((t - .5) / .15)) ; w2 = .10 * math.sin(math.pi * clamp((t - .62) / .15))
    feet(P, {'fl': (.02, y, z + w, pt), 'fr': (-.02, y + .05 * bool(z), z * .82 + w2, pt), 'hl': (0, hy, hz + w2, hp), 'hr': (0, hy + .05 * (hz > 0), hz * .8 + w, hp)})
def hit(P, t):
    P.apply(keys(t, [(0, {'hips@': (0, 0, 0)}), (.07, {'hips@': (.02, .13, -.07), 'hips': (-5, 0, 8), 'chest': (-6, 10, 10), 'neck': (-20, 0, 18), 'head': (-14, -22, 20), 'jaw': (30, 0, 0), 'ear_l': (-45, 0, 0), 'ear_r': (-45, 0, 0), 'tail1': (22, 0, -12)}, 'out'),
        (.35, {'hips@': (0, 0, 0), 'hips': (0, 0, 0), 'chest': (0, 0, 0), 'neck': (8, 0, 0), 'head': (-5, 0, 0), 'jaw': (6, 0, 0), 'ear_l': (0, 0, 0), 'ear_r': (0, 0, 0), 'tail1': (4, 0, 0)})])); feet(P, {})
def death(P, t):
    k = keys(t, [(0, {'hips@': (0, 0, 0), 'hips': (0, 0, 0), '#g': 1.}), (.18, {'hips@': (0, .10, .06), 'hips': (-14, -8, 0), 'neck': (-32, 0, 0), 'head': (-30, 0, 15), 'jaw': (42, 0, 0), '#g': 1., 'tail1': (30, 0, 0)}, 'out'),
        (.48, {'hips@': (.04, .02, -.36), 'hips': (8, 26, 4), 'chest': (6, 6, 0), 'neck': (10, 0, 0), 'head': (-6, 10, 0), '#g': .75, 'tail1': (-10, 0, 0)}, 'in'),
        (.78, {'hips@': (.10, 0, -.60), 'hips': (0, 84, 6), 'spine': (0, 0, 0), 'chest': (0, 0, -2), 'neck': (6, 4, -6), 'head': (-6, 8, -6), 'jaw': (26, 0, 0), '#g': 0., 'tail1': (0, 0, 2), 'tail2': (0, 0, 2)}, 'in'),
        (.88, {'hips@': (.10, 0, -.555), 'neck': (4, 0, -14), 'head': (-10, 4, -12), 'tail1': (0, 0, -8)}, 'out'), (1.0, {'hips@': (.10, 0, -.60), 'neck': (8, 4, -5), 'head': (-4, 8, -4), 'jaw': (16, 0, 0), 'tail1': (0, 0, 4)}, 'in'), (1.2, {'jaw': (20, 0, 0)})]); P.apply(k); g = k['#g']
    feet(P, {})
    if g < 1:  # as pernas soltam do chão e ficam estendidas de lado
        for s, x in SD:
            e = 1 - g; up = s == 'l'
            tgt = {'fup_': (-30 + 12 * up, 0, 0), 'flo_': (28, 0, 0), 'fpaw_': (30, 0, 0), 'hth_': (18 - 14 * up, 0, 0), 'hsh_': (-16, 0, 0), 'hmt_': (26, 0, 0), 'hpaw_': (24, 0, 0)}
            for b, r in tgt.items(): P.q[b + s] = P.q[b + s].slerp(euler(r).to_quaternion(), sm(e))
        P.ground('hips')
m.action('idle', 2.8, idle, True); m.action('walk', .8, walk, True); m.action('run', .5, run, True); m.action('attack', .8, attack); m.action('hit', .35, hit); m.action('death', 1.2, death)

m.build()
