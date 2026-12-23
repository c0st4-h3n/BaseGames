"""mob_wolf — Cão Sem Olhos: galgo esquelético negro, focinheira de ouro, costelas com sangue aceso por dentro."""
from nkit import *
m = Model('mob_wolf', 11); m.ao_dist = .22; m.ao_strength = .7; m.grad = (0., 1.1, .72, 1.12); m.edge = .3; m.gain = 1.18; m.rim = ('#ffdfae', .5); R = m.rng; B = m.bone
m.glows = [((0, -.34, .72), '#ff1c14', .30, .9)]
SD = (('l', 1), ('r', -1))
B('root', (0, 0, 0), (0, 0, .2)); B('hips', (0, .42, .80), (0, .10, .82), 'root'); B('spine', (0, .10, .82), (0, -.22, .80), 'hips'); B('chest', (0, -.22, .80), (0, -.52, .84), 'spine')
B('neck', (0, -.52, .86), (0, -.76, .97), 'chest'); B('head', (0, -.76, .97), (0, -1.2, .90), 'neck'); B('jaw', (0, -.84, .90), (0, -1.12, .83), 'head')
B('tail1', (0, .56, .84), (0, .80, .74), 'hips'); B('tail2', (0, .80, .74), (0, 1.02, .60), 'tail1'); B('tail3', (0, 1.02, .60), (0, 1.26, .50), 'tail2')
for s, x in SD:
    B('ear_' + s, (x * .06, -.76, 1.05), (x * .10, -.60, 1.20), 'head')
    B('fup_' + s, (x * .16, -.42, .74), (x * .17, -.31, .45), 'chest'); B('flo_' + s, (x * .17, -.31, .45), (x * .16, -.40, .10), 'fup_' + s); B('fpaw_' + s, (x * .16, -.40, .10), (x * .16, -.54, .02), 'flo_' + s)
    B('hth_' + s, (x * .14, .44, .78), (x * .18, .28, .47), 'hips'); B('hsh_' + s, (x * .18, .28, .47), (x * .16, .60, .32), 'hth_' + s); B('hmt_' + s, (x * .16, .60, .32), (x * .16, .53, .08), 'hsh_' + s); B('hpaw_' + s, (x * .16, .53, .08), (x * .16, .40, .02), 'hmt_' + s)
hide = lambda p, u, n: mix(mix('#1e1e22', '#4c4a4f', .45 + .55 * n.z + .4 * n3(p, 5)), '#9a918a', .30 * clamp(n.z - .1))
BODY = ['hips', 'spine', 'chest', 'neck']
# --- dorso: lombo arqueado de galgo, cintura encolhida, garupa ossuda
m.loft([((0, .66, .76), .05, .06), ((0, .56, .82), .115, .10), ((0, .40, .84), .125, .115), ((0, .22, .87), .075, .080), ((0, .04, .90), .060, .060), ((0, -.20, .92), .060, .048), ((0, -.42, .93), .085, .060), ((0, -.55, .92), .095, .090), ((0, -.66, .955), .070, .085), ((0, -.76, 1.0), .055, .070), ((0, -.84, 1.03), .05, .05)], BODY + ['head'], hide, sides=6, up=(0, 0, 1), start=0, noise_amp=.05, jit=.1)
# vértebras: lâminas
for i in range(9): y = .50 - .13 * i; z = (.93, .945, .945, .945, .955, .965, .97, 1.0, 1.045)[i]; m.spike((0, y, z - .01), (0, .75, .9), (.07, .09, .10, .11, .13, .15, .16, .13, .10)[i], .045, .018, BODY, lambda p, u, n: mix(K1, BO1, .25 + .6 * u), side=(0, -.8, .5))
# peito: esterno, coração de sangue e costelas
m.loft([((0, -.10, .72), 0, 0), ((0, -.20, .72), .055, .085), ((0, -.36, .71), .080, .115), ((0, -.50, .73), .050, .075), ((0, -.56, .75), 0, 0)], ['spine', 'chest'], lambda p, u, n: mix(mix('#4a0208', BL1, clamp(.45 + .5 * n.z + .9 * n3(p, 9))), BL2, .35 * clamp(n.z - .3)), sides=6, up=(0, 0, 1), mat='mat_glow')
m.loft([((0, -.63, .84), .04, .05), ((0, -.62, .72), .055, .045), ((0, -.52, .59), .045, .035), ((0, -.34, .55), .030, .028), ((0, -.14, .60), 0, 0)], 'chest', hide, sides=5, up=(1, 0, 0))
for i in range(6):
    y = -.53 + .092 * i; r = (.125, .150, .160, .150, .130, .105)[i]; zb = (.60, .565, .56, .575, .605, .65)[i]
    for s, x in SD: m.tube([(x * .035, y + .02, .925), (x * r, y + .035, .85), (x * r * 1.02, y + .0, .72), (x * r * (.45 if i < 5 else .75), y - .035, zb)], .023, .014 if i < 5 else 0, ['spine', 'chest'], lambda p, u, n: mix(mix(K1, BO1, .55 + .3 * n.z), BO2, .3 * clamp(abs(n.x) - .3)), sides=3, seg=5, cap0=False, cap1=False)
# --- cauda-chicote
m.loft([((0, .60, .82), .040, .040), ((0, .80, .74), .024, .026), ((0, 1.02, .60), .018, .020), ((0, 1.22, .515), .012, .014), ((0, 1.40, .50), 0, 0)], ['hips', 'tail1', 'tail2', 'tail3'], hide, sides=4, up=(0, 0, 1), start=0, cap0=False)
for y, z, b in ((.80, .765, 'tail1'), (.92, .69, 'tail2'), (1.04, .612, 'tail2'), (1.16, .56, 'tail3')): m.spike((0, y, z), (0, .5, 1), .055, .035, .012, b, hide, side=(0, 1, 0))
# --- cabeça: crânio liso sem olhos, focinho longo encapado em ouro
skull = lambda p, u, n: mix(hide(p, u, n), K2, .25 * clamp(n.z))
m.loft([((0, -.74, .995), .06, .06), ((0, -.82, 1.015), .092, .080), ((0, -.92, 1.01), .088, .072), ((0, -1.00, .975), .062, .055), ((0, -1.10, .945), .045, .042)], 'head', skull, sides=8, up=(0, 0, 1), start=math.pi / 8, cap0=False, cap1=False)
gm = lambda p, u, n: gold(p, u, n)
m.loft([((0, -.955, 1.005), .095, .072), ((0, -1.03, .972), .072, .060), ((0, -1.16, .935), .052, .046), ((0, -1.27, .912), .040, .036), ((0, -1.33, .895), .015, .014)], 'head', gm, sides=6, up=(0, 0, 1), start=0, mat='mat_metal', cap0=True)
m.hull([(0, -1.02, 1.045), (.022, -.94, 1.085), (-.022, -.94, 1.085), (0, -.86, 1.105), (0, -.70, 1.17), (.03, -.84, 1.08), (-.03, -.84, 1.08)], 'head', gm, 'mat_metal')
for x in (1, -1):
    m.tube([(x * .075, -.955, 1.00), (x * .10, -.84, 1.0), (x * .055, -.745, 1.0)], .013, .013, 'head', gm, sides=3, seg=3, mat='mat_metal', cap0=False, cap1=False)
    m.loft([((x * .05, -.775, 1.055), .028, .018), ((x * .085, -.67, 1.125), .030, .014), ((x * .13, -.52, 1.20), 0, 0)], 'ear_' + 'lr'[x < 0], hide, sides=4, up=(x, 0, .4), cap0=False)
    f = frame((0, -1.10, .95), (x, 0, 0), (0, 0, 1))
    for i in range(3): m.spike((x * (.050 - .006 * i), -1.09 - .075 * i, .915 - .010 * i), (x * .12, -.05, -1), .075 - .012 * i, .020, .014, 'head', (BO1, BO2), side=(0, 1, 0))
    for i in range(2): m.spike((x * .030, -1.13 - .085 * i, .855 - .005 * i), (x * .15, 0, 1), .055, .016, .012, 'jaw', (BO1, BO2), side=(0, 1, 0))
m.loft([((0, -.86, .925), .060, .035), ((0, -.98, .885), .044, .026), ((0, -1.12, .858), .032, .020), ((0, -1.25, .850), .012, .010)], 'jaw', lambda p, u, n: mix(BL0, RE1, .4) if n.z > .5 else skull(p, u, n), sides=6, up=(0, 0, 1), start=math.pi / 6, cap0=False)
# testa: cicatriz de ouro onde estariam os olhos
# --- coleira de ouro partida, elos pendentes
ring(m, (0, -.655, .95), (0, -.85, .45), .098, .013, 'neck', gold, n=8, sides=3); chain(m, [(0, -.72, .865), (.005, -.73, .80), (.0, -.73, .72)], .024, 'neck', n=3)
# --- pernas de galgo
for s, x in SD:
    leg = lambda p, u, n: mix(hide(p, u, n), BO1, .32 * sm((.22 - p.z) / .16))
    m.loft([((x * .095, -.47, .90), .030, .075), ((x * .155, -.45, .77), .036, .070), ((x * .172, -.37, .58), .036, .054), ((x * .17, -.305, .455), .034, .042), ((x * .165, -.335, .32), .022, .027), ((x * .16, -.385, .15), .019, .022), ((x * .16, -.405, .07), .026, .030)], ['chest', 'fup_' + s, 'flo_' + s], leg, sides=5, up=(0, -1, 0), cap0=False, cap1=False)
    m.loft([((x * .08, .50, .88), .045, .085), ((x * .135, .43, .76), .068, .135), ((x * .175, .34, .59), .054, .085), ((x * .18, .295, .475), .036, .048), ((x * .17, .45, .395), .024, .034), ((x * .16, .60, .33), .024, .030), ((x * .16, .575, .20), .019, .022), ((x * .16, .535, .07), .026, .030)], ['hips', 'hth_' + s, 'hsh_' + s, 'hmt_' + s], leg, sides=5, up=(0, -1, .25), cap0=False, cap1=False)
    m.spike((x * .17, -.285, .46), (x * .1, 1, .15), .10, .03, .018, 'flo_' + s, leg, side=(0, 0, 1)); m.spike((x * .16, .60, .33), (0, 1, .45), .10, .03, .018, 'hmt_' + s, leg, side=(0, 0, 1))
    ring(m, (x * .16, -.37, .19), (0, -.25, 1), .030, .009, 'flo_' + s, gold, n=5, sides=3, up=(0, -1, 0))
    for b, y in (('fpaw_' + s, -.44), ('hpaw_' + s, .49)):
        c = x * .16; m.hull([(c - .034, y + .05, 0), (c + .034, y + .05, 0), (c - .045, y - .05, 0), (c + .045, y - .05, 0), (c, y + .035, .085), (c, y - .07, .045)], b, leg)
        for a in (-1, 0, 1): m.spike((c + a * .030, y - .045 + abs(a) * .012, .022), (a * .22, -1, -.18), .10, .018, .016, b, ('#3a3436', BO2))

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
    T = 2.8; b = S(t, T); P.apply({'hips@': (0, 0, -.012 + .008 * b), 'spine': (1.5 * b, 0, 0), 'chest': (-1.5 * b, 0, 0), 'chest*': (1 + .025 * b, 1, 1 + .02 * b), 'neck': (-20 + 2.5 * S(t, T, -.1), 0, 3 * S(t, T, .2)), 'head': (15 - 2 * S(t, T, -.15), 3 * S(t, T, .1), 8 * S(t, T, .22)), 'jaw': (6 + 4 * S(t, T, .1, 2), 0, 0)})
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
