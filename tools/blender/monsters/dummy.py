"""mob_dummy — Efígie de Treino: manequim crucificado de pano negro, máscara de porcelana e aro dourado."""
from nkit import *
m = Model('mob_dummy', 3); m.gain = 1.12; m.ao_dist = .30; m.grad = (0., 1.9, .72, 1.12); R = m.rng; B = m.bone
B('root', (0, 0, 0), (0, 0, .2)); B('post', (0, 0, .05), (0, 0, .8), 'root'); B('body', (0, -.02, .80), (0, 0, 1.45), 'post'); B('head', (0, -.06, 1.56), (0, -.10, 1.95), 'body'); B('halo', (0, .06, 1.80), (0, .06, 2.0), 'head')
B('arm_l', (.17, 0, 1.46), (.82, .02, 1.58), 'body'); B('arm_r', (-.17, 0, 1.46), (-.82, .02, 1.54), 'body'); B('hand_l', (.82, -.03, 1.58), (.92, -.05, 1.35), 'arm_l'); B('hand_r', (-.82, -.03, 1.54), (-.92, -.05, 1.31), 'arm_r'); B('shield', (0, -.06, .82), (0, -.06, .35), 'body')
m.glows = [((0, -.26, 1.30), '#ff2a20', .30, .5), ((.30, -.22, .30), '#ffb24a', .55, .6), ((-.28, .10, .26), '#ffb24a', .5, .5)]
# cruz gótica de ferro negro com pontas em lança
m.loft([((0, .11, 0), .075, .075), ((0, .11, .45), .055, .055), ((0, .11, 1.95), .045, .045), ((0, .11, 2.02), .085, .05), ((0, .11, 2.10), .04, .04), ((0, .11, 2.24), 0, 0)], lambda p: {'post': 1.} if p.z < .7 else {'body': 1.}, coal, sides=4, start=math.pi / 4, up=(0, 1, 0), cap0=False)
for x in (1, -1): m.loft([((0, .11, 1.545), .045, .045), ((x * .90, .11, 1.60 - .04 * (x < 0)), .038, .038), ((x * .93, .11, 1.60 - .04 * (x < 0)), .08, .05), ((x * 1.0, .11, 1.605 - .04 * (x < 0)), .035, .035), ((x * 1.14, .11, 1.61 - .04 * (x < 0)), 0, 0)], lambda p: {'arm_l': 1.} if p.x > .5 else {'arm_r': 1.} if p.x < -.5 else {'body': 1.}, coal, sides=4, up=(0, 1, 0), cap0=False)
# base: degrau de pedra, cera derretida e velas
m.loft([((0, .04, 0), .36, .34), ((0, .04, .07), .34, .32), ((0, .04, .075), .25, .24), ((0, .04, .15), .23, .22)], 'root', coal, sides=6, start=0, cap0=False)
for x, y, z, r, h in ((.29, -.20, .07, .030, .16), (-.31, -.12, .07, .028, .12), (.12, -.32, .06, .026, .08)): candle(m, (x, y, z), r, h, 'root')
# corpo de pano negro: esguio, pernas atadas num só feixe que afina
dk = lambda p, u, n: mix('#26262a', '#525156', .42 + .5 * n.z + .5 * n3(p, 6))
m.loft([((0, .0, .30), .035, .035), ((0, -.03, .42), .075, .06), ((0, -.05, .60), .085, .085), ((0, -.02, .80), .13, .105), ((0, -.01, .95), .155, .115), ((0, -.02, 1.08), .105, .085), ((0, -.05, 1.26), .165, .135), ((0, -.03, 1.42), .185, .115), ((0, -.02, 1.50), .09, .075), ((0, -.05, 1.60), .05, .05)], ['post', 'body'], dk, sides=7, up=(0, -1, 0), noise_amp=.05, jit=.1)
for z, y, rx, ry, w in ((.62, -.05, .092, .092, 'post'), (1.075, -.02, .115, .095, 'body')): ring(m, (0, y, z), (0, 0, 1), rx, .014, w, gold, n=8, sides=3, up=(0, -1, 0), ty=.018)
# faixas carmesins cruzadas no peito
for x in (1, -1): m.tube([(x * .15, -.02, 1.44), (x * .06, -.19, 1.33), (-x * .08, -.17, 1.18), (-x * .11, -.02, 1.09)], .024, .024, 'body', red, sides=3, seg=5, cap0=False, cap1=False)
# relicário no peito: sol de sangue num aro de ouro, trespassado pela espada
g = frame((0, -.215, 1.29), (0, -1, .05), (0, 0, 1)); m.hull([g(0, 0, .03), g(0, 0, -.05)] + [g(math.sin(a) * .036, math.cos(a) * .036) for a in [math.radians(60 * k) for k in range(6)]], 'body', bglow, 'mat_glow', dissolve=0)
ring(m, g.o, g.z, .078, .012, 'body', gold, n=8, sides=3); rays(m, g.o, g.z, .080, 'body', gold, 8, .075, .012, alt=(1.5, .7))
# três espadas cravadas
def sword(tip, d, L, w):
    d = V(d).normalized(); t = V(tip); s = d.cross(V((0, 0, 1))).normalized(); e = t + d * L; m.loft([(t, .022, .006), (e, .026, .008)], w, lambda p, u, n: mix(K1, BO2, .35 + .4 * abs(n.z)), sides=4, up=s.cross(d), mat='mat_metal', cap0=False)
    m.box(e, (.17, .022, .022), w, gold, rot=(0, math.degrees(math.asin(clamp(-s.z, -1, 1))), math.degrees(math.atan2(s.y, s.x))), ch=0, mat='mat_metal'); m.loft([(e, .012, .012), (e + d * .13, .012, .012)], w, '#3a1216', sides=3, cap0=False); m.spike(e + d * .12, d, .05, .022, .022, w, gold, mat='mat_metal')
sword((.10, -.06, 1.40), (.55, -1, .62), .44, 'body'); sword((-.07, -.08, 1.02), (-.62, -1, .10), .42, 'body'); sword((-.06, .0, 1.40), (-.75, -.35, .95), .44, 'body')
# braços enfaixados e mãos de porcelana pendentes
for s, x, dz in (('l', 1, 0), ('r', -1, -.04)):
    m.loft([((x * .12, -.02, 1.45), .07, .075), ((x * .22, -.02, 1.47), .062, .062), ((x * .48, .0, 1.51 + dz * .5), .045, .045), ((x * .82, .0, 1.575 + dz), .030, .030)], 'arm_' + s, dk, sides=5, up=(0, 0, 1), noise_amp=.10, jit=.1)
    for a in (.73,): ring(m, (x * a, .02, 1.555 + dz), (x, 0, .1), .052, .022, 'arm_' + s, red, n=6, sides=3, mat='mat_vc', up=(0, 0, 1))
    m.spike((x * .74, .0, 1.53 + dz), (x * .1, -.1, -1), .34, .035, .008, 'arm_' + s, red, side=(1, 0, 0))
    hand(m, (x * .82, -.02, 1.565 + dz), (x * .30, -.12, -1), (-x * .25, -.9, .1), .22, 'hand_' + s, th=-x, curl=(.25, .35), spread=.16, lod=0, col=flesh(0), thumb=(.6, .4))
# trapos da cintura (osso shield = pano solto)
for a, L, w_, c in ((-14, .50, .075, red), (12, .62, .085, dk), (-75, .50, .07, dk), (170, .55, .10, dk), (85, .44, .07, dk)):
    r = math.radians(a); d = V((math.sin(r), -math.cos(r), 0)); p = V((0, -.01, 1.0)) + d * .13; strip(m, [p, p + d * .055 + V((0, 0, -L * .35)), p + d * .06 + V((.01, 0, -L * .7)), p + d * .03 + V((0, 0, -L))], [w_, w_ * 1.15, w_ * .7, 0], (-d.y, d.x, 0), lambda q: {'body': 1.} if q.z > .92 else {'shield': 1.}, c)
# cabeça: capuz negro e máscara de porcelana inclinada, rachada em ouro
m.loft([((0, -.03, 1.56), .06, .06), ((0, -.03, 1.66), .115, .12), ((0, -.02, 1.80), .128, .135), ((0, .0, 1.92), .085, .09), ((0, .03, 1.99), 0, 0)], 'head', dk, sides=8, up=(0, -1, 0), cap0=False)
f = mask(m, (0, -.075, 1.765), (0, -1, -.10), (0, -.10, 1), .115, .17, .115, 'head', nu=6, nv=7)
crack(m, f, [(.03, .165), (.045, .10), (.02, .05), (.055, .0), (.04, -.06), (.06, -.11)], .006, 'head'); crack(m, f, [(.052, .0), (.085, .025), (.105, .01)], .004, 'head')
for x in (1, -1): slit(m, f, x * .045, .010, .027, .008, 'head', off=.006)
crack(m, f, [(-.045, .005), (-.047, -.05), (-.043, -.12)], .005, 'head', col=bglow)
ring(m, (0, .07, 1.80), (0, -1, 0), .245, .011, 'halo', gglow, n=15, sides=3, mat='mat_glow'); rays(m, (0, .07, 1.80), (0, -1, 0), .262, 'halo', gold, 10, .12, .016, alt=(1.3, .55), skip=(5,))
def idle(P, t):
    T = 3.2; P.apply({'post': (.8 * S(t, T, .1), 1.0 * S(t, T), 0), 'body': (1.0 * S(t, T, 0), 1.2 * S(t, T, -.08), 2 * S(t, T, .2)), 'head': (9 + 2.5 * S(t, T, -.15), 7 + 3 * S(t, T, -.12), 4 * S(t, T, .1)), 'halo': (-6, 0, 0), 'arm_l': (0, 1.2 * S(t, T, -.12), 0), 'arm_r': (0, 1.2 * S(t, T, -.2), 0), 'hand_l': (6 * S(t, T, -.2), 5 * S(t, T, -.1), 0), 'hand_r': (6 * S(t, T, -.3), 5 * S(t, T, -.15), 0), 'shield': (5 * S(t, T, -.2), 3 * S(t, T, -.1), 0)}); P.rot('halo', y=360 * t / T / 1 * 0 + 3 * S(t, T, 0, 2))
def hit(P, t):
    idle(P, 0); sp = lambda a, f, d, ph=0: a * math.exp(-d * t) * math.sin(f * t * 6.283 + ph) * sm(t / .03) * sm((.8 - t) / .2)
    P.apply({'post': (-sp(11, 2.6, 4.2, .5), sp(5, 2.2, 4, 0), 0), 'body': (-sp(11, 2.9, 4, .3), 0, sp(16, 2.4, 4.5, .4)), 'head': (-sp(34, 3.2, 4, -.2), sp(20, 2.7, 4), sp(16, 3, 4)), 'halo': (sp(26, 4, 4), sp(20, 3.4, 3.6), 0), 'arm_l': (0, sp(9, 3.8, 4), -sp(12, 3, 4)), 'arm_r': (0, sp(9, 3.6, 4, .6), -sp(12, 3.1, 4, .5)), 'hand_l': (sp(50, 3.4, 3.4), sp(30, 3, 3.6), 0), 'hand_r': (sp(50, 3.2, 3.4, .5), -sp(30, 3, 3.6), 0), 'shield': (sp(40, 3, 3.6), 0, sp(16, 4, 4))})
m.action('idle', 3.2, idle, True); m.action('hit', .8, hit)
m.build()
