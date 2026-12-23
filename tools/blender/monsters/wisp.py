"""mob_wisp — Olho Chorão: olho flutuante de íris dourada num aro de espinhos, chorando sangue; mãos em prece sob os panos."""
from nkit import *
m = Model('mob_wisp', 9); m.ao_dist = .16; m.ao_strength = .55; m.grad = (.1, 1.6, .78, 1.1); m.gain = 1.1; m.rim = ('#ffe2b4', .4); R = m.rng; B = m.bone
Z = 1.10; O = V((0, 0, Z)); r0 = .285
m.glows = [((0, -.30, Z - .30), '#ff2418', .30, .7)]
B('root', (0, 0, 0), (0, 0, .2)); B('core', (0, 0, .95), (0, 0, 1.2), 'root'); B('orb', (0, 0, Z), (0, -.3, Z), 'core'); B('lid_u', (0, 0, Z + .001), (0, -.2, Z + .25), 'core'); B('lid_l', (0, 0, Z - .001), (0, -.2, Z - .25), 'core'); B('ring', (0, .03, Z), (0, .03, Z + .4), 'core'); B('flame2', (0, .03, Z + .42), (0, .03, Z + .58), 'core'); B('tear', (0, -.24, Z - .22), (0, -.24, Z - .5), 'core')
sph = lambda th, ph, r=r0: O + V((math.sin(th) * math.sin(ph), -math.cos(th), math.sin(th) * math.cos(ph))) * r   # th a partir da frente
# --- globo: esclera de porcelana com veias
def scl(p, u, n):
    d = (p - O).normalized(); th = math.acos(clamp(-d.y, -1, 1)); a = math.atan2(d.x, d.z); v = clamp(.5 + 1.1 * math.sin(a * 7 + 3 * n3(p, 4))) * sm((th - .62) / .6)
    return mix(mix(mix(BO1, BO2, .6 + .3 * n.z), '#a01418', .75 * v), '#2a1a1e', .95 * sm((th - 1.12) / .35))
rg = [(.50, 1), (.74, 1), (1.02, 1), (1.35, 1), (1.75, 1), (2.3, 1)]
m.loft([(O + V((0, -math.cos(t) * r0, 0)), math.sin(t) * r0, math.sin(t) * r0) for t, _ in rg] + [(O + V((0, r0 * .92, 0)), 0, 0)], 'orb', scl, sides=14, up=(0, 0, 1), cap0=False)
# íris: coroa solar em ouro aceso, pupila = sol negro
N = 14; vs = []; us = []; fs = []; cs = []
prof = ((.50, r0 * 1.0), (.47, r0 * 1.035), (.36, r0 * 1.05), (.20, r0 * 1.04))
for k, (t, r) in enumerate(prof):
    for i in range(N): a = 2 * math.pi * i / N; tt = t + (.075 if i % 2 else -.02) * (k == 3); vs.append(sph(tt, a, r)); us.append(k / 3)
for k in range(3):
    for i in range(N): j = (i + 1) % N; fs.append((k * N + i, (k + 1) * N + i, (k + 1) * N + j, k * N + j))
def irc(p, u, n): d = (p - O).normalized(); a = math.atan2(d.x, d.z); return mix(ramp(u, (0, '#6a3a08'), (.35, '#e0951c'), (.75, GL1), (1, GL2)), '#8a4a08', .5 * clamp(math.sin(a * 14 + 1)) * (u < .9))
m.add(vs, fs, 'orb', irc, 'mat_glow', us=us)
pv = [sph(.20 + (.075 if i % 2 else -.02), 2 * math.pi * i / N, r0 * 1.042) for i in range(N)] + [O + V((0, -r0 * .93, 0))]; m.add(pv, [(i, N, (i + 1) % N) for i in range(N)], 'orb', '#050304')
# --- pálpebras: cascas de obsidiana com borda e cílios de ouro
def lid(b, sgn, e0, sp=1.0):
    nu = 8; R1 = r0 * 1.11; vs = []; fs = []; us = []; rows = 4
    for j in range(rows):
        for i in range(nu + 1):
            a = lerp(-1.42, 1.42, i / nu); el = lerp(e0 * (1 - .75 * abs(math.sin(a)) ** 2.2), 1.62, (j / (rows - 1)) ** .9); vs.append(O + V((math.sin(a) * math.cos(el) if el < 1.5 else math.sin(a) * .06, -math.cos(a) * math.cos(el), sgn * math.sin(el))) * (R1 if j else R1 * 1.03)); us.append(j / (rows - 1))
    for j in range(rows - 1):
        for i in range(nu): q = (j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i); fs.append(q if sgn > 0 else tuple(reversed(q)))
    m.add(vs, fs, b, coal, us=us)
    ep = [vs[i] + V((0, 0, sgn * .006)) for i in range(nu + 1)]; m.loft([(p, .006 if i in (0, nu) else .015, .006 if i in (0, nu) else .017) for i, p in enumerate(ep)], b, gold, sides=3, up=(0, 0, 1), mat='mat_metal', cap0=False, cap1=False)
    for i in range(1, nu): p = vs[i]; o = (p - O).normalized(); m.spike(p, (o.x * 1.1, o.y * .8, sgn * (.75 + .35 * (i % 2))), (.10, .15)[i % 2] * sp, .022, .012, b, gold, mat='mat_metal', side=(1, 0, 0))
lid('lid_u', 1, .52); lid('lid_l', -1, .60, .55)
m.loft([(O + V((0, .06, 0)), r0 * 1.06, r0 * 1.06), (O + V((0, .20, 0)), r0 * .95, r0 * .95), (O + V((0, .34, .0)), r0 * .45, r0 * .45), (O + V((0, .50, -.04)), 0, 0)], 'core', coal, sides=8, up=(0, 0, 1), cap0=False)
# --- aro de espinhos (gira: simetria de 60°)
c = O + V((0, .03, 0)); ring(m, c, (0, -1, 0), .455, .018, 'ring', gold, n=24, sides=3); rays(m, c, (0, -1, 0), .468, 'ring', gold, 12, .15, .021, alt=(1., .5)); ring(m, c + V((0, .03, 0)), (0, -1, 0), .405, .008, 'ring', gglow, n=18, sides=3, mat='mat_glow')
# --- lágrimas de sangue: fios fixos e gotas soltas
for x, L, w in ((-.105, .40, .020), (.085, .54, .024)):
    p = sph(.93, math.pi - x * 5.5, r0 * 1.14); m.loft([(p + V((0, .02, .05)), w * .5, w * .4), (p + V((0, -.01, -.03)), w, w * .7), (p + V((0, .015, -.03 - L * .45)), w * .55, w * .5), (p + V((0, .03, -.03 - L * .82)), w * .95, w * .9), (p + V((0, .03, -.03 - L)), 0, 0)], 'tear', lambda p, u, n: ramp(u, (0, BL0), (.5, BL1), (.85, '#ff4a40'), (1, BL1)), sides=4, up=(0, -1, 0), mat='mat_glow', cap0=False)
DR = []
for i, (x, y, z) in enumerate(((-.10, -.20, .56), (.075, -.20, .42), (0, -.20, .66), (.03, -.18, .50))):
    b = B(f'orb{i}', (x, y, z), (x, y, z - .08), 'root'); DR.append((b, V((x, y, z)))); m.hull([V((x, y, z)) + V(v) for v in ((0, 0, .055), (.018, 0, 0), (-.018, 0, 0), (0, .018, 0), (0, -.018, 0), (0, 0, -.022))], b, lambda p, u, n: mix(BL0, BL2, .5 + .5 * n.z), 'mat_glow', dissolve=0)
# --- panos pendentes
RAG = []
for i, (a, L, w, col, rr) in enumerate(((38, .72, .085, cloth, .20), (-38, .78, .085, cloth, .20), (100, .66, .10, red, .22), (-100, .60, .10, red, .22), (158, .88, .12, cloth, .20), (-158, .80, .12, cloth, .20))):
    d = V((math.sin(math.radians(a)), -math.cos(math.radians(a)), 0)); p = O + d * rr + V((0, .04, -.22)); a1, a2 = f'rag{i}a', f'rag{i}b'; mid = p + V((d.x * .05, d.y * .05, -L * .48)); B(a1, p, mid, 'core'); B(a2, mid, p + V((0, 0, -L)), a1); RAG.append((i, d, a1, a2))
    m.loft([(p + V((0, 0, .06)) - d * .05, w * .7, .012), (p + d * .03 + V((0, 0, -L * .22)), w, .014), (mid, w * .92, .012), (p + d * .03 + V((0, 0, -L * .74)), w * .62, .010), (p + V((d.x * .01, 0, -L)), 0, 0)], ['core', a1, a2], col, sides=4, up=d, cap0=False)
# --- mãos em prece, pálidas, saindo dos panos
for s, x in (('l', 1), ('r', -1)):
    w0 = V((x * .034, -.30, .34)); B('hand_' + s, w0, w0 + V((0, -.06, .25)), 'core'); hand(m, w0, (-x * .02, -.22, 1), (-x, 0, 0), (.30), 'hand_' + s, th=-x, curl=(.03, .05), spread=.04, lod=0, col=lambda p, u, n: mix(flesh(0)(p, u, n), BO2, .45), thumb=(.35, -.25))
    m.loft([(w0 + V((x * .13, .24, .16)), .03, .03), (w0 + V((x * .09, .12, -.02)), .055, .06), (w0 + V((x * .015, .01, -.02)), .050, .045), (w0 + V((0, 0, .015)), .026, .024)], 'hand_' + s, cloth, sides=5, up=(0, -1, 0), cap1=False); ring(m, w0, (0, -.2, 1), .032, .008, 'hand_' + s, gold, n=5, sides=3, up=(0, -1, 0))

# ================= animação
SD = (('l', 1), ('r', -1))
def drift(P, t, T, back=0., amp=1.):
    for i, d, a, b in RAG: ph = i * .23; P.rot(a, x=back * (1 if d.y > -.3 else .55) + amp * 7 * S(t, T, ph), y=amp * 6 * S(t, T, ph + .2)); P.rot(b, x=back * .8 + amp * 13 * S(t, T, ph - .16), y=amp * 11 * S(t, T, ph + .05))
def drops(P, t, T, k=1.):  # cada gota incha, solta e cai; some junto do chão
    for i, (b, p) in enumerate(DR):
        u = (t / T * 2 + i * .27) % 1; z0 = Z - .30 - .16 * (i % 2)
        if u < .35: P.loc(b, z=z0 - p.z); P.scl(b, max(.02, u / .35 * 1.1 * k))
        else: f = (u - .35) / .60; P.loc(b, z=lerp(z0, .05, min(1, f) ** 2) - p.z); q = max(.02, (1.1 if f < .92 else 1.1 * (1 - f) / .08 if f < 1 else .02) * k); P.scl(b, q, q, q * 1.25)
blink = lambda t, c, w=.07: math.exp(-((t - c) / w) ** 2)
def lids(P, o): P.rot('lid_u', x=o); P.rot('lid_l', x=-o * .55)      # + fecha, - arregala
def idle(P, t):
    T = 3.; P.loc('core', .02 * S(t, T, .2), .015 * S(t, T, .4), .07 * S(t, T)); P.rot('core', x=2 * S(t, T, .1), y=3 * S(t, T, .3))
    g = sm((t - .55) / .12) - sm((t - 1.25) / .12); h = sm((t - 1.75) / .12) - sm((t - 2.5) / .15); P.rot('orb', x=-5 * g + 8 * h, z=20 * g - 17 * h); P.scl('orb', 1 + .012 * S(t, T, 0, 4))
    lids(P, -3 + 3 * S(t, T, .1) + 34 * blink(t, 1.5)); P.rot('ring', y=60 * t / T); P.scl('tear', 1, 1, 1 + .12 * S(t, T, .2, 2)); drops(P, t, T)
    for s, x in SD: P.rot('hand_' + s, x=3 * S(t, T, .1), y=x * (1.5 + 1.5 * S(t, T, .4)))
    drift(P, t, T)
def walk(P, t):
    T = 1.5; P.loc('core', .03 * S(t, T, .1), -.04, .05 * S(t, T, 0, 2)); P.rot('core', x=14 + 2 * S(t, T, .1, 2), y=5 * S(t, T, .1)); P.rot('orb', x=-10, z=7 * S(t, T)); lids(P, 7 + 2 * S(t, T, 0, 2)); P.rot('ring', y=60 * t / T); P.rot('tear', x=14); drops(P, t, T, .8)
    for s, x in SD: P.rot('hand_' + s, x=12 + 3 * S(t, T, .1, 2), y=x * 2)
    drift(P, t, T, 28, .8)
def attack(P, t):  # o olho se fecha, treme... e se arregala num clarão
    k = keys(t, [(0, {'core@': (0, 0, 0), 'core': (0, 0, 0), 'orb*': 1., '#b': (0, 0), '#l': (-3, 0), '#h': (0, 0), '#r': (0, 0), 'ring*': 1., 'orb': (0, 0, 0)}),
        (.30, {'core@': (0, .20, .08), 'core': (-20, 0, 0), 'orb*': .96, '#b': (-10, 0), '#l': (36, 0), '#h': (0, 0), '#r': (-50, 0), 'ring*': .84, 'orb': (12, 0, 0)}, 'io'), (.43, {'core@': (0, .24, .10), 'core': (-24, 0, 0), '#l': (38, 0), '#r': (-60, 0), 'ring*': .80}, 'lin'),
        (.50, {'core@': (0, -.32, .04), 'core': (20, 0, 0), 'orb*': 1.12, '#b': (46, 0), '#l': (-24, 0), '#h': (1, 0), '#r': (120, 0), 'ring*': 1.22, 'orb': (-10, 0, 0)}, 'in'), (.62, {'core@': (0, -.34, .02), 'core': (24, 0, 0), 'orb*': 1.08, '#b': (38, 0), '#l': (-22, 0), '#h': (1, 0), '#r': (150, 0), 'ring*': 1.12}, 'out'),
        (1.0, {'core@': (0, 0, 0), 'core': (0, 0, 0), 'orb*': 1., '#b': (0, 0), '#l': (-3, 0), '#h': (0, 0), '#r': (180, 0), 'ring*': 1., 'orb': (0, 0, 0)})]); P.apply(k); lids(P, k['#l'][0] + (1.5 * math.sin(t * 95) if .2 < t < .44 else 0)); P.rot('ring', y=k['#r'][0]); h = k['#h'][0]
    for s, x in SD: P.rot('hand_' + s, x=-34 * h, y=x * 46 * h, z=x * -20 * h); P.loc('hand_' + s, x * .20 * h, -.06 * h, .02 * h)
    P.scl('tear', 1 + .3 * h, 1 + .3 * h, 1 + .5 * h); drift(P, t, 1., k['#b'][0], .7); drops(P, t, 1. * 2, 1.)
def hit(P, t):
    k = keys(t, [(0, {'#b': (0, 0), '#l': (-3, 0), '#r': (0, 0)}), (.07, {'core@': (.03, .20, -.04), 'core': (-20, 14, 12), 'orb': (-10, 0, -18), 'orb*': (1.08, .9, 1.08), 'ring': (22, 0, -16), 'ring*': 1.1, '#l': (30, 0), '#b': (-28, 0)}, 'out'), (.36, {'core@': (0, 0, 0), 'core': (0, 0, 0), 'orb': (0, 0, 0), 'orb*': 1., 'ring': (0, 0, 0), 'ring*': 1., '#l': (-3, 0), '#b': (0, 0)})]); P.apply(k); lids(P, k['#l'][0]); w = sm(t / .07) * sm((.36 - t) / .25)
    for s, x in SD: P.rot('hand_' + s, y=x * 26 * w, x=-14 * w); P.loc('hand_' + s, x * .08 * w, 0, .03 * w)
    drift(P, t, .36, k['#b'][0], .4); drops(P, 0, 3.)
def death(P, t):  # arregala, sangra, fecha-se para sempre; o aro cai e assenta como moeda
    k = keys(t, [(0, {'core@': (0, 0, 0), '#l': (-3, 0), 'orb*': 1.}), (.20, {'core@': (0, .05, .18), 'core': (-16, 0, 0), 'orb*': 1.12, '#l': (-24, 0)}, 'out'), (.36, {'core@': (0, .05, .16), 'orb*': 1.08, '#l': (-20, 0)}, 'lin'), (.46, {'orb*': 1., '#l': (39, 0)}, 'in')]); P.apply(k); lids(P, k['#l'][0]); tr = sm(t / .1) * (t < .45); P.rot('core', y=4 * math.sin(t * 90) * tr); P.scl('tear', *(lambda q: (q, q, q * (1 + .8 * sm(t / .25))))(max(.02, 1 - sm((t - .5) / .15)))); drift(P, t, 1., 0, .6 * (t < .5)); drops(P, min(t, .4), 1.5, 1 - sm((t - .3) / .15))
    for s, x in SD: h = sm(t / .2) * (1 - sm((t - .6) / .2)); P.rot('hand_' + s, x=-30 * h, y=x * 40 * h); P.loc('hand_' + s, x * .16 * h, 0, .02 * h)
    if t > .40:
        G = {b: P.pt(b, m.bones[b][0]) for b in m.bones}; dz = Z - .95
        q, sp = fall(t, .40, G['orb'], (.0, -.12, .5), .315, .30); u = sm((t - .55) / .45); rx = 34 * u; n = euler((rx, 14 * u, 0)); P.place('core', q - n @ V((0, 0, dz)), (rx, 14 * u, 0), sm((t - .40) / .08))
        for i, d, a, b in RAG: g = sm((t - .58) / .28); P.place(a, q + V((d.x * .24, d.y * .22 + .06, lerp(-.18, -.27, g))), (-V((d.x, d.y, 0)).y * -80 * g, -d.x * 80 * g, 0), sm((t - .42) / .16)); P.rot(b, x=5 * (i % 3) * g, y=4 * (i % 2) * g)
        k2 = sm((t - .62) / .3); w = math.exp(-5 * max(0, t - .72)) * sm((t - .55) / .2) * sm((1.19 - t) / .3); a = 850 * (t - .5); z = G['ring'].z - (G['ring'].z - .05) * clamp((t - .40) / .34) ** 2; P.place('ring', (.05, -.02, max(z, .03 + .18 * w)), (90 * k2 + 26 * w * math.sin(math.radians(a)), 26 * w * math.cos(math.radians(a)), 160 * k2), sm((t - .40) / .06))
        for j, (s, x) in enumerate(SD): p, sp = fall(t, .42, G['hand_' + s], (x * .75, -.5, .5), .05, .25); e = sm((t - .55) / .25); P.place('hand_' + s, p, (lerp(-20, 84, e), 0, x * 38 * e), sm((t - .42) / .1))
m.action('idle', 3., idle, True); m.action('walk', 1.5, walk, True); m.action('attack', 1., attack); m.action('hit', .36, hit); m.action('death', 1.2, death)
m.build()
