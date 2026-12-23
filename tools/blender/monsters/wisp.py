"""mob_wisp — Fogo-Fátuo: caveira-lanterna espectral."""
from mlib import *
m = Model('mob_wisp', 9); m.gain = 1.12; m.ao_dist = .2; m.ao_strength = .75; m.grad = (.1, 1.4, .72, 1.12); m.edge = .3; m.glows = [((0, 0, .79), '#18d4ff', .42, .6), ((0, 0, 1.38), '#18d4ff', .3, .45)]; R = m.rng; B = m.bone
BONE, BONE2, CL, CL2, IRON, IRON2, G0, G1, G2 = '#7f8a92', '#e6eee6', '#26345a', '#7391c4', '#262c3a', '#6f7f98', '#0a6cff', '#18d4ff', '#d8fffb'
B('root', (0, 0, 0), (0, 0, .2)); B('core', (0, 0, .80), (0, 0, 1.05), 'root'); B('orb', (0, 0, .78), (0, 0, .92), 'core'); B('head', (0, 0, 1.04), (0, 0, 1.40), 'core'); B('jaw', (0, .02, 1.10), (0, -.15, 1.03), 'head'); B('flame1', (0, .02, 1.28), (0, .03, 1.44), 'head'); B('flame2', (0, .03, 1.44), (0, .05, 1.64), 'flame1')
glow = lambda p, u, n: ramp(u, (0, G2), (.4, G1), (1, G0))
# --- núcleo dentro da gaiola de ferro
m.ico((0, 0, .79), (.105, .105, .125), 'orb', lambda p, u, n: mix(G1, G2, u + .3 * (n.z > 0)), sub=2, mat='mat_glow', amp=.05)
for i in range(4): a = i * 1.571 + .4; m.spike((math.cos(a) * .05, math.sin(a) * .05, .85), (math.cos(a) * .5, math.sin(a) * .5, 1), .16, .032, .022, 'orb', glow, mat='mat_glow')
iron = lambda p, u, n: mix(IRON, IRON2, .35 + .45 * n.z + .4 * noise.noise(p * 9))
for i in range(6):
    if i == 4: continue   # uma barra arrancada
    a = i / 6 * 6.283 + .52; c = V((math.sin(a), -math.cos(a), 0)); m.loft([(c * .10 + V((0, 0, .985)), .013, .016), (c * .185 + V((0, 0, .88)), .013, .016), (c * .185 + V((0, 0, .70)), .013, .016), (c * .09 + V((0, 0, .60)), .013, .016)], 'core', iron, sides=3, up=c, cap0=False, cap1=False)
m.spike((.10, .09, .61), (.75, .7, .35), .15, .014, .016, 'core', iron)
m.loft([((0, 0, .635), .125, .125), ((0, 0, .60), .145, .145), ((0, 0, .565), .07, .07), ((0, 0, .47), 0, 0)], 'core', iron, sides=6); m.loft([((0, 0, .955), .16, .16), ((0, 0, .995), .14, .14), ((0, 0, 1.05), .06, .06)], 'core', iron, sides=6)
# --- caveira rachada
bone = lambda p, u, n: mix(BONE, BONE2, .5 + .35 * n.z + .5 * noise.noise(p * 7))
Z = lambda x, y, z: (x * 1.25, y * 1.25 + .02, 1.03 + (z - 1.60) * 1.18)   # reaproveita proporções do crânio, maior
# calota aberta no topo, borda quebrada: por ali sai a chama
rim = [1.875, 1.90, 1.86, 1.91, 1.83, 1.78, 1.85, 1.80]
rows = [(1.645, .080, .095), (1.71, .120, .135), (1.785, .142, .163)]
vs, fs, us = [], [], []
for z, rx, ry in rows + [(None, .132, .150)]:
    for k in range(8): a = (k + .5) / 8 * 6.283; vs.append(V(Z(math.sin(a) * rx, .035 - math.cos(a) * ry, z or rim[k]))); us.append(.5)
for k in range(8): a = (k + .5) / 8 * 6.283; vs.append(V(Z(math.sin(a) * .108, .035 - math.cos(a) * .122, rim[k] - .012)))
for k in range(8): a = (k + .5) / 8 * 6.283; vs.append(V(Z(math.sin(a) * .09, .035 - math.cos(a) * .10, 1.76)))
for r in range(5): fs += [(r * 8 + k, r * 8 + (k + 1) % 8, (r + 1) * 8 + (k + 1) % 8, (r + 1) * 8 + k) for k in range(8)]
m.add(vs, fs + [tuple(range(8))], 'head', bone, mats=[None] * 32 + ['mat_glow'] * 8 + [None], cols=[None] * 32 + [G1] * 8 + [None], jit=.09)
for x in (1, -1):
    h = lambda pts, c, w='head', **k: m.hull([Z(x * a, b + .09, c_) for a, b, c_ in pts], w, c, **k)
    h([(.012, -.222, 1.80), (.012, -.232, 1.83), (.06, -.235, 1.862), (.134, -.17, 1.86), (.145, -.13, 1.81), (.07, -.222, 1.825), (.06, -.17, 1.87)], bone)
    h([(.045, -.218, 1.70), (.10, -.208, 1.725), (.150, -.13, 1.745), (.14, -.10, 1.72), (.105, -.165, 1.685), (.06, -.20, 1.675)], bone)
    h([(.020, -.206, 1.80), (.020, -.20, 1.735), (.10, -.19, 1.73), (.125, -.165, 1.81), (.07, -.10, 1.77)], '#0a1524', jit=0)
    h([(.040, -.214, 1.785), (.075, -.222, 1.755), (.108, -.200, 1.803), (.078, -.206, 1.805), (.072, -.17, 1.78)], (G1, G2), mat='mat_glow', jit=0)
    for i in range(3): m.spike(Z(x * (.012 + .02 * i), -.128 + .004 * i, 1.672), (x * .05, 0, -1), .05, .013, .012, 'head', '#e8f0dc')
m.hull([Z(*p) for p in [(-.05, -.11, 1.72), (.05, -.11, 1.72), (.06, -.12, 1.655), (-.06, -.12, 1.655), (0, -.15, 1.70), (0, -.145, 1.655), (.05, 0, 1.66), (-.05, 0, 1.66)]], 'head', bone)
m.hull([Z(*p) for p in [(0, -.153, 1.765), (.022, -.142, 1.705), (-.022, -.142, 1.705), (0, -.11, 1.72)]], 'head', '#0a1524', jit=0)
m.slab([(0, 0), (.022, .035), (.006, .07), (.032, .115), (-.004, .14), (-.022, .085), (-.004, .055), (-.022, .02)], Z(.050, -.128, 1.80), (.94, .30, .0), (-.10, .10, 1), .06, 'head', (G1, G2), mat='mat_glow')  # rachadura na testa
m.loft([(Z(.118, 0, 1.70), .014, .026), (Z(.10, -.05, 1.615), .017, .028), (Z(.04, -.135, 1.585), .020, .028), (Z(-.04, -.135, 1.585), .020, .028), (Z(-.10, -.05, 1.615), .017, .028), (Z(-.118, 0, 1.70), .014, .026)], 'jaw', bone, sides=4, up=(0, -.3, 1), cap0=False, cap1=False)
for i in range(4): x = -.036 + i * .024; m.spike(Z(x, -.135 + abs(x) * .4, 1.60), (0, -.1, 1), .045, .014, .012, 'jaw', '#e8f0dc')
# alça de lanterna partida (arco de ferro) com elo
arc = [(.185, .03, 1.24), (.215, .04, 1.40), (.165, .05, 1.55), (.05, .06, 1.63), (-.05, .06, 1.625)]
m.loft([(V(p), .016, .020) for p in arc], 'head', iron, sides=4, up=(0, 1, 0)); m.loft([(V(p), .016, .020) for p in [(-.185, .03, 1.24), (-.215, .04, 1.36), (-.19, .05, 1.47)]] + [(V((-.16, .05, 1.52)), 0, 0)], 'head', iron, sides=4, up=(0, 1, 0))
for x in (1, -1): m.box((x * .185, .03, 1.24), (.035, .06, .06), 'head', iron, ch=0)
# --- chamas no topo
def flame(p, h, r, lean, w): p = V(p); L = V(lean); m.loft([(p, r * .7, r * .7), (p + V((0, 0, h * .28)) + L * .1, r, r), (p + V((0, 0, h * .6)) + L * .5, r * .55, r * .55), (p + V((0, 0, h)) + L, 0, 0)], w, glow, sides=5, mat='mat_glow', cap0=False)
flame((0, .03, 1.24), .46, .108, (-.02, .07, 0), ['flame1', 'flame2']); flame((.065, .02, 1.25), .24, .055, (.06, .03, 0), ['flame1', 'flame2']); flame((-.06, .05, 1.25), .34, .058, (-.07, .05, 0), ['flame1', 'flame2']); flame((.0, .10, 1.25), .22, .05, (.02, .09, 0), ['flame1', 'flame2'])
# --- manto rasgado: gola + tiras longas articuladas
cloth = lambda p, u, n: mix(mix(CL, CL2, clamp(.15 + .35 * n.z + .5 * noise.noise(p * 5))), '#86d8ea', .55 * sm((u - .72) / .28))
RAG = []
for i, (a, L, wd) in enumerate([(62, .62, .095), (108, .78, .115), (150, .70, .11), (195, .84, .12), (240, .72, .11), (292, .66, .10)]):
    ar = math.radians(a); d = V((math.sin(ar), -math.cos(ar), 0)); t = V((-d.y, d.x, 0)); z0 = 1.03; b1, b2 = f'rag{i}a', f'rag{i}b'; p0 = d * .10 + V((0, 0, z0)); p1 = d * .245 + V((0, 0, .93)); p2 = d * .29 + V((0, 0, z0 - L * .5)); p3 = d * .27 + t * R.uniform(-.04, .04) + V((0, 0, z0 - L * .82)); p4 = d * .24 + t * R.uniform(-.07, .07) + V((0, 0, z0 - L * 1.08))
    B(b1, p1, p2, 'core'); B(b2, p2, p4, b1); RAG.append((i, d, b1, b2))
    m.loft([(p0, wd * .7, .012), (p1, wd * 1.05, .014), (p2, wd, .011), (p3, wd * .62, .009), (p4, 0, 0)], lambda p, b1=b1, b2=b2, p1=p1, p2=p2: {'core': 1.} if p.z > .92 else ({b1: 1.} if p.z > p2.z + .02 else ({b1: .5, b2: .5} if p.z > p2.z - .02 else {b2: 1.})), cloth, sides=4, up=d, cap0=False)
    q = p2 + t * wd * .6; m.spike(q + d * .012, V((0, 0, -1)) + t * .5, .16, .05, .008, b1, cloth, side=t)
    q = p1 - t * wd * .7 + d * .02; m.spike(q, V((0, 0, -1)) - t * .4 + d * .25, .22, .06, .010, b1, cloth, side=t)
for a in (20, -20): ar = math.radians(a); d = V((math.sin(ar), -math.cos(ar), 0)); m.spike(d * .13 + V((0, 0, 1.02)), d * .8 + V((0, 0, -.6)), .17, .075, .012, 'core', cloth, side=(-d.y, d.x, 0))
# --- mãos espectrais soltas
for s, x in (('l', 1), ('r', -1)):
    c = V((x * .42, -.16, .78)); hb = B('hand_' + s, c, c + V((0, -.14, 0)), 'core')
    m.hull([c + V(p) for p in ((-.035, .04, 0), (.035, .04, .0), (-.05, -.05, .012), (.05, -.05, .012), (0, .05, .02), (0, -.02, .032), (-.04, -.04, -.012), (.04, -.04, -.012), (0, .09, .005))], hb, bone)
    for i in range(4): a = (i - 1.5) * .28; o = c + V(((i - 1.5) * .027, -.045, .0)); m.spike(o, (a, -1, -.18), .15 - .02 * abs(i - 1.5), .013, .014, hb, lambda p, u, n: mix(bone(p, u, n), '#7ff0ff', sm((u - .4) / .5)), bend=(a * .02, 0, -.035), side=(1, 0, 0))
    m.spike(c + V((-x * .035, -.0, 0)), (-x * .9, -.7, -.2), .10, .014, .014, hb, bone)
    m.hull([c + V((0, .105, .005)) + V(o) for o in ((.028, 0, 0), (-.028, 0, 0), (0, -.02, .02), (0, -.02, -.02), (0, .09, .01))], hb, (G1, G1), mat='mat_glow')
# --- fragmentos em órbita
for i, (r, z, s) in enumerate(((.46, 1.20, .055), (.40, 1.40, .042), (.50, .66, .05), (.38, .50, .035))):
    b = B(f'orb{i}', (0, 0, z), (0, 0, z + .15), 'core'); a = i * 2.2; c = V((math.cos(a) * r, math.sin(a) * r, z)); m.rock(c, (s, s * .7, s * 1.25), b, bone if i != 2 else iron, n=7, rot=(20 * i, 30, 0))
    if i < 3: a2 = a - .32; c2 = V((math.cos(a2) * r, math.sin(a2) * r, z + .02)); m.hull([c2 + V(o) * s * .42 for o in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1.4), (0, 0, -1.4))], b, (G1, G2), mat='mat_glow')

# ================= animação
def drift(P, t, T, back=0., amp=1.):
    for i, d, a, b in RAG:
        ph = i * .23; P.rot(a, x=back * (1 if d.y > -.3 else .55) + amp * 7 * S(t, T, ph), y=amp * 6 * S(t, T, ph + .2)); P.rot(b, x=back * .8 + amp * 13 * S(t, T, ph - .16), y=amp * 11 * S(t, T, ph + .05))
def flick(P, t, T, k=1., back=0.):
    f = S(t, T, 0, 5) * .5 + S(t, T, .3, 8) * .5; P.scl('flame1', 1 - .06 * f, 1 + .12 * f * k, 1 - .06 * f); P.rot('flame1', x=back + 6 * S(t, T, .1, 3), y=8 * S(t, T, 0, 4)); P.scl('flame2', 1, 1 + .18 * S(t, T, .2, 7) * k, 1); P.rot('flame2', x=back + 12 * S(t, T, -.1, 3), y=14 * S(t, T, -.2, 4))
def orbit(P, t, T, k=(1, -1, 1, -1)):
    for i in range(4): P.rot(f'orb{i}', x=7 * math.sin(6.283 * t / T + i), z=360 * k[i] * t / T); P.loc(f'orb{i}', z=.04 * S(t, T, i * .3, 2))
def idle(P, t, k=1.):
    T = 3.; P.loc('core', .02 * S(t, T, .2), .015 * S(t, T, .4), .075 * S(t, T)); P.rot('core', x=2 * S(t, T, .1), y=3 * S(t, T, .3)); P.rot('head', x=4 * S(t, T, -.12), y=5 * S(t, T, .15), z=11 * S(t, T, .05)); P.rot('jaw', x=9 + 5 * S(t, T, .1, 2)); P.scl('orb', 1 + .09 * S(t, T, 0, 3)); P.rot('orb', z=120 * 0)
    for s, x in (('l', 1), ('r', -1)): P.loc('hand_' + s, x * .02 * S(t, T, .3), .02 * S(t, T, .1), .05 * S(t, T, .55 + .08 * x)); P.rot('hand_' + s, x=8 * S(t, T, .2 * x), y=x * 12, z=-x * 14)
    drift(P, t, T); flick(P, t, T); orbit(P, t, T)
def walk(P, t):
    T = 1.5; P.loc('core', .03 * S(t, T, .1), -.04, .05 * S(t, T, 0, 2)); P.rot('core', x=17 + 2 * S(t, T, .1, 2), y=4 * S(t, T, .1)); P.rot('head', x=-9 + 3 * S(t, T, 0, 2), y=5 * S(t, T, .2), z=6 * S(t, T)); P.rot('jaw', x=16 + 5 * S(t, T, 0, 2)); P.scl('orb', 1 + .08 * S(t, T, 0, 2))
    for s, x in (('l', 1), ('r', -1)): P.loc('hand_' + s, 0, .16 + .05 * S(t, T, .25 * x), .02 + .05 * S(t, T, .5 + .25 * x)); P.rot('hand_' + s, x=30 + 10 * S(t, T, .2 * x), y=x * 10, z=-x * 6)
    drift(P, t, T, 30, .8); flick(P, t, T, 1, -24); orbit(P, t, T)
def attack(P, t):
    T = 3.; k = keys(t, [(0, {'core@': (0, 0, 0), 'core': (0, 0, 0), 'orb*': 1., '#b': (0, 0), 'jaw': (9, 0, 0), '#h': (0, 0, 0), '#o': (0, 0)}),
        (.34, {'core@': (0, .20, .09), 'core': (-22, 0, 0), 'head': (-14, 0, 0), 'jaw': (4, 0, 0), 'orb*': .55, 'flame1*': (.7, .6, .7), '#h': (-.20, .06, .26), '#b': (-10, 0), 'hand_l': (-50, 0, 50), 'hand_r': (-50, 0, -50), '#o': (.8, 0)}, 'io'),
        (.44, {'core@': (0, .23, .10), 'core': (-26, 0, 0), 'orb*': .5, '#h': (-.24, .08, .28)}, 'lin'),
        (.50, {'core@': (0, -.30, .02), 'core': (26, 0, 0), 'head': (-16, 0, 0), 'jaw': (46, 0, 0), 'orb*': 1.75, 'flame1*': (1.25, 1.8, 1.25), '#h': (-.10, -.44, .24), '#b': (48, 0), 'hand_l': (-24, 0, 6), 'hand_r': (-24, 0, -6), '#o': (.1, 0)}, 'in'),
        (.60, {'core@': (0, -.33, .0), 'core': (30, 0, 0), 'orb*': 1.35, '#h': (-.04, -.46, .20), '#b': (40, 0)}, 'out'),
        (1.0, {'core@': (0, 0, 0), 'core': (0, 0, 0), 'head': (0, 0, 0), 'jaw': (9, 0, 0), 'orb*': 1., 'flame1*': (1, 1, 1), '#h': (0, 0, 0), '#b': (0, 0), 'hand_l': (0, 0, 0), 'hand_r': (0, 0, 0), '#o': (0, 0)})]); P.apply(k); hx, hy, hz = k['#h']
    for s, x in (('l', 1), ('r', -1)): P.loc('hand_' + s, x * hx, hy, hz); P.rot('hand_' + s, y=x * 12, z=-x * 14)
    drift(P, t, 1., k['#b'][0], .7); flick(P, t, 1.); orbit(P, t, 1., (1, -1, 1, -1))
    for i in range(4): c = V((math.cos(i * 2.2) * .4, math.sin(i * 2.2) * .4, 0)); P.loc(f'orb{i}', *(-c * .0), ); P.scl(f'orb{i}', 1 - .35 * k['#o'][0])
def hit(P, t):
    k = keys(t, [(0, {'#b': (0, 0), 'jaw': (9, 0, 0)}), (.07, {'core@': (.03, .20, -.04), 'core': (-20, 14, 12), 'head': (-20, -18, 20), 'jaw': (38, 0, 0), 'orb*': .7, 'flame1*': (1.3, .5, 1.3), '#b': (-28, 0)}, 'out'), (.36, {'core@': (0, 0, 0), 'core': (0, 0, 0), 'head': (0, 0, 0), 'jaw': (9, 0, 0), 'orb*': 1., 'flame1*': 1., '#b': (0, 0)})]); P.apply(k)
    for s, x in (('l', 1), ('r', -1)): P.rot('hand_' + s, y=x * 12, z=-x * 14); P.loc('hand_' + s, x * .1 * sm(t / .07) * sm((.36 - t) / .25), 0, .08 * sm(t / .07) * sm((.36 - t) / .25))
    drift(P, t, .36, k['#b'][0], .4); orbit(P, 0, 1.)
def death(P, t):
    k = keys(t, [(0, {'core@': (0, 0, 0), 'orb*': 1., 'flame1*': (1, 1, 1)}), (.24, {'core@': (0, .04, .20), 'core': (-16, 0, 0), 'head': (-34, 0, 0), 'jaw': (55, 0, 0), 'orb*': 1.9, 'flame1*': (1.4, 2.0, 1.4)}, 'out'), (.34, {'orb*': 2.1}, 'lin'), (.42, {'orb*': .04, 'flame1*': (.05, .05, .05), 'core': (10, 0, 0)}, 'in')])
    P.apply(k); tr = 5 * math.sin(t * 90) * (t < .4); P.rot('core', y=tr); drift(P, t, 1., 0, .6 * (t < .5)); orbit(P, min(t, .34) * 1.2, 1.); f = clamp((t - .4) / .8)
    for s, x in (('l', 1), ('r', -1)): P.rot('hand_' + s, x=-40 * sm(t / .24), y=x * 12, z=-x * 14); P.loc('hand_' + s, x * .12 * sm(t / .24), 0, .1 * sm(t / .24))
    if t > .38:
        G = {b: P.pt(b, m.bones[b][0]) for b in m.bones}
        c, _ = fall(t, .38, G['core'], (0, .02, .4), .25, .2); cz = sm((t - .55) / .3); P.place('core', c, (62 * cz, 22 * cz, 10 * cz), sm((t - .38) / .15))
        for i, d, a, b in RAG: g = sm((t - .6) / .25); P.place(a, c + V((d.x * .22, d.y * .2, lerp(.0, -.12, g))), (V((d.x, d.y, 0)).y * 78 * g, -d.x * 78 * g, 0), sm((t - .5) / .2)); P.rot(b, x=6 * (i % 3), y=5 * (i % 2))
        q, sp = fall(t, .38, G['head'], (.10, -.62, 1.5), .06, .4); u = sm(sp / .72); P.place('head', q, (360 * u - 14, 20 * u, -24 * u), sm((t - .38) / .08)); P.q['jaw'] = euler((lerp(50, 12, sm((t - .8) / .2)), 0, 0)).to_quaternion()
        for j, (b, v) in enumerate((('hand_l', (.4, -.2, .8)), ('hand_r', (-.5, .1, .9)))): q, sp = fall(t, .36, G[b], v, .04, .3); P.place(b, q, (0, 25 * j, 70 * sm(sp / .5) * (1 - 2 * j)), sm((t - .36) / .1))
        for i in range(4):
            z = m.bones[f'orb{i}'][0].z; q, sp = fall(t, .36 + .03 * i, V((G[f'orb{i}'].x, G[f'orb{i}'].y, z)), (.15 * (-1) ** i, .1, .5), .05, .3); P.place(f'orb{i}', q, (0, 0, 360 * (1, -1, 1, -1)[i] * .41 + 40), 1.)
m.action('idle', 3., idle, True); m.action('walk', 1.5, walk, True); m.action('attack', 1., attack); m.action('hit', .36, hit); m.action('death', 1.2, death)
m.build()
