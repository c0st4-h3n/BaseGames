"""mob_spider — Tecelã Sombria."""
from mlib import *
m = Model('mob_spider', 11); m.gain = 1.18; m.ao_dist = .3; m.grad = (0., 1., .74, 1.1); R = m.rng; B = m.bone
DARK, BODY, LIT, BAND, VEN, VEN2 = '#1d1429', '#3f2b55', '#6e4c8c', '#b096cc', '#4dff5a', '#c6ff6a'
B('root', (0, 0, 0), (0, 0, .2)); B('body', (0, .10, .50), (0, -.45, .52), 'root'); B('head', (0, -.42, .50), (0, -.72, .46), 'body'); B('abdomen', (0, .12, .54), (0, .95, .72), 'body')
LEGS = []
for s, x in (('l', 1), ('r', -1)):
    B('fang_' + s, (x * .09, -.66, .46), (x * .09, -.74, .20), 'head')
    for i, (by, fx, fy, kz) in enumerate([(-.40, .62, -1.12, 1.02), (-.24, 1.14, -.52, 1.0), (-.06, 1.16, .30, .96), (.08, .82, 1.04, 1.04)]):
        n = f'{i + 1}{s}'; base = V((x * .20, by, .50)); foot = V((x * fx, fy, 0)); d = foot - base; k = V((base.x + d.x * .42, base.y + d.y * .42, kz)); LEGS.append((n, x, i, base, k, foot)); B('fem' + n, base, k, 'body'); B('tib' + n, k, foot, 'fem' + n)
# --- abdômen
AB = [(.06, .55, .07, .07), (.16, .60, .20, .19), (.32, .70, .335, .31), (.52, .77, .405, .375), (.72, .775, .385, .36), (.90, .72, .285, .27), (1.03, .65, .155, .15), (1.12, .60, .05, .05)]
def onA(u, a, off=.012):
    """ponto na superfície do abdômen: u 0..7 (anel), a = graus a partir do topo (+ = esquerda)."""
    i = min(int(u), 6); f = u - i; y, z, rx, rz = [lerp(p, q, f) for p, q in zip(AB[i], AB[i + 1])]; a = math.radians(a); return V((math.sin(a) * (rx + off), y, z + math.cos(a) * (rz + off)))
m.loft([((0, y, z), rx, rz) for y, z, rx, rz in AB], 'abdomen', lambda p, u, n: ramp(.5 + .5 * n.z + .12 * math.sin(p.y * 24), (0, DARK), (.45, BODY), (1, LIT)), sides=12, up=(0, 0, 1), start=math.pi / 12, jit=.12, axis=(0, 1, 0))
def mark(pts, c0=VEN, c1=VEN2):  # retalho luminoso colado à superfície
    P = [onA(u, a, .014) for u, a in pts]; c = sum(P, V()) / len(P); cu = sum(u for u, _ in pts) / len(pts); ca = sum(a for _, a in pts) / len(pts); q = onA(cu, ca, .022); n = len(P)
    base = [onA(u, a, -.03) for u, a in pts]
    m.add(P + [q] + base, [(i, (i + 1) % n, n) for i in range(n)] + [(i, n + 1 + i, n + 1 + (i + 1) % n, (i + 1) % n) for i in range(n)], 'abdomen', (c0, c1), 'mat_glow', us=[.15] * n + [1.] + [0.] * n)
for x in (1, -1):  # caveira no dorso: órbitas, nariz, dentes; laterais com lágrimas
    mark([(3.05, 7 * x), (2.75, 24 * x), (3.15, 40 * x), (3.85, 34 * x), (3.75, 12 * x)])
    mark([(2.3, 2.5 * x), (2.75, 2.5 * x), (2.45, 8 * x)])
    for a in (5, 18, 31): mark([(1.45 + a * .008, (a - 4.5) * x), (1.45 + a * .008, (a + 4.5) * x), (2.05 + a * .006, a * x)])
    mark([(4.6, 14 * x), (5.6, 5 * x), (5.0, 30 * x)]); mark([(3.4, 72 * x), (4.1, 62 * x), (4.9, 74 * x), (4.1, 84 * x)]); mark([(2.2, 82 * x), (2.7, 74 * x), (3.1, 86 * x), (2.7, 94 * x)])
for i in range(18):  # cerdas
    x = 1 if i % 2 else -1; u = 1.6 + (i // 2) * .52; a = (48 if i % 4 < 2 else 100) * x + R.uniform(-8, 8); p = onA(u, a, -.02); d = p - V((0, p.y, .72)); m.spike(p, d.normalized() + V((0, .9, .25)), R.uniform(.13, .22), .022, .015, 'abdomen', (DARK, BAND))
for x in (1, -1): m.spike((x * .03, 1.08, .60), (x * .35, 1, .1), .14, .035, .03, 'abdomen', (BODY, '#d9c9e6'))
# --- cefalotórax + cabeça
m.loft([((0, .14, .52), .08, .08), ((0, .04, .53), .19, .15), ((0, -.16, .55), .255, .185), ((0, -.36, .55), .235, .175), ((0, -.50, .54), .17, .14)], ['body'], lambda p, u, n: ramp(.5 + .5 * n.z, (0, DARK), (.5, BODY), (1, LIT)), sides=8, up=(0, 0, 1), prof=[1.12, 1, 1, .95, .8, .95, 1, 1], jit=.1)
m.loft([((0, -.42, .54), .16, .13), ((0, -.54, .555), .185, .145), ((0, -.66, .545), .165, .13), ((0, -.75, .51), .11, .085)], 'head', lambda p, u, n: ramp(.5 + .5 * n.z, (0, DARK), (.5, BODY), (1, LIT)), sides=8, up=(0, 0, 1), start=math.pi / 8)
for x in (1, -1):
    for i in range(3): m.spike((x * (.05 + .045 * i), -.20 + .06 * i - .1, .70 - .03 * i), (x * .5, .8, .9), .17 - .03 * i, .03, .02, 'body', (BODY, BAND))
    m.spike((x * .10, -.60, .65), (x * .45, .3, 1), .15, .035, .025, 'head', (BODY, BAND), bend=(0, .03, 0))
    # olhos (4 por lado, tamanhos diferentes)
    for ex, ey, ez, r in ((.052, -.768, .572, .046), (.125, -.725, .598, .034), (.045, -.715, .660, .026), (.172, -.645, .580, .026)):
        c = V((x * ex, ey, ez)); m.hull([c + V(o) * r for o in ((1, 0, 0), (-1, 0, 0), (0, -1.1, 0), (0, 0, 1), (0, 0, -1)) + (((x * .6, -.75, .5),) if r > .03 else ())], 'head', ('#c00612', '#ff5a3c'), 'mat_glow')
    # quelíceras com ponta de veneno
    b = 'fang_' + 'lr'[x < 0]
    m.loft([((x * .075, -.66, .50), .068, .07), ((x * .085, -.76, .445), .075, .072), ((x * .09, -.80, .36), .055, .055), ((x * .088, -.79, .30), .032, .032)], b, (BODY, LIT), sides=6)
    m.loft([((x * .088, -.79, .32), .034, .034), ((x * .078, -.80, .235), .024, .024), ((x * .058, -.765, .165), 0, 0)], b, ('#d8c8a0', '#fff2c8'), sides=5)
    m.hull([V((x * .060, -.768, .172)) + V(o) for o in ((.016, 0, .02), (-.016, 0, .02), (0, .016, .02), (0, -.016, .02), (0, .003, -.03))], b, VEN2, 'mat_glow')
    m.loft([((x * .15, -.56, .47), .03, .03), ((x * .22, -.74, .52), .036, .036), ((x * .20, -.88, .40), .026, .026), ((x * .16, -.92, .27), 0, 0)], b, (BODY, BAND), sides=5)
# --- pernas
for n, x, i, b, k, f in LEGS:
    d = (k - b); t = (f - k); o = V((f.x - b.x, f.y - b.y, 0)).normalized(); F, T = 'fem' + n, 'tib' + n
    c1 = lambda p, u, n_: ramp(u, (0, DARK), (.55, BODY), (.62, BAND), (.92, LIT), (1, DARK)); c2 = lambda p, u, n_: ramp(u, (0, DARK), (.10, DARK), (.38, BAND), (.46, BODY), (.78, '#2a1c3a'), (1, '#f0e6f6'))
    th = 1.12 if i in (0, 3) else 1.
    m.loft([(b - o * .06, .055, .055), (b + d * .28 + o * .02, .072 * th, .072 * th), (b + d * .62, .055 * th, .055 * th), (k + V((0, 0, .02)), .058, .058)], [F], c1, sides=5, up=(0, 0, 1), cap0=False)
    m.loft([(k + V((0, 0, .03)), .035, .035), (k + t * .07 + o * .04, .058 * th, .058 * th), (k + t * .36 + o * .065, .040 * th, .040 * th), (k + t * .72 + o * .03, .026, .026), (f, 0, 0)], [T], c2, sides=5, up=(0, 0, 1))
    m.spike(k + V((0, 0, .02)), o * .5 + V((0, 0, 1)), .14, .03, .022, T, (BODY, BAND))
    for j, u in enumerate((.36,)): m.spike(k + t * u + o * .06, o + V((0, 0, .5 - .3 * j)), .10, .018, .014, T, (DARK, BAND), side=(0, 0, 1))

# ================= animação
def legs(P, fn, pole_up=1.):
    for n, x, i, b, k, f in LEGS:
        T, up = fn(n, x, i, f); o = V((T.x - b.x * .5, T.y - b.y, 0)); o = o.normalized() if o.length > .05 else V((x, 0, 0)); r = V((f.x - b.x, f.y - b.y, 0)).normalized()
        P.ik('fem' + n, 'tib' + n, T, (o * .25 + V((0, 0, 1))) if up is None else up, r * .25 + V((0, 0, 1)))
plant = lambda P: legs(P, lambda n, x, i, f: (f, None))
def idle(P, t):
    T = 2.4; b = S(t, T); P.apply({'body@': (0, 0, .015 * b), 'body': (1.2 * b, 0, 0), 'abdomen': (3 * S(t, T, -.15), 0, 3 * S(t, T, .2)), 'abdomen*': (1 + .025 * S(t, T, .1), 1 + .01 * b, 1 + .025 * S(t, T, .1)), 'head': (2 * S(t, T, .3), 0, 7 * S(t, T, .1)), 'fang_l': (6 * S(t, T, 0, 4), 0, 5 * S(t, T, 0, 4)), 'fang_r': (6 * S(t, T, .4, 4), 0, -5 * S(t, T, .4, 4))})
    tap = lambda c: max(0, math.sin(math.pi * clamp((t - c) / .22))) * .16
    legs(P, lambda n, x, i, f: (f + V((0, 0, (tap(.6) + tap(.85)) if n == '1l' else tap(1.6) if n == '1r' else 0)), None))
def walk(P, t):
    T = .6; P.apply({'body@': (0, 0, .02 + .022 * S(t, T, .1, 2)), 'body': (2 * S(t, T, .2, 2), 4 * S(t, T), 3 * S(t, T, .1)), 'abdomen': (3 * S(t, T, 0, 2), -5 * S(t, T, -.05), -8 * S(t, T, .02)), 'head': (0, 0, -3 * S(t, T, .1)), 'fang_l': (5 * S(t, T, 0, 2), 0, 0), 'fang_r': (-5 * S(t, T, 0, 2), 0, 0)})
    def fn(n, x, i, f):
        ph = (t / T + (.5 if (i % 2) ^ (x > 0) else 0) + i * .06) % 1; st = .5; A = .50
        if ph < st: return f + V((0, lerp(-A / 2, A / 2, ph / st), 0)), None
        k = (ph - st) / (1 - st); return f + V((-x * .06 * math.sin(math.pi * k), lerp(A / 2, -A / 2, sm(k)), .24 * math.sin(math.pi * k))), None
    legs(P, fn)
def attack(P, t):
    k = keys(t, [(0, {'body@': (0, 0, 0), 'body': (0, 0, 0), '#r': (0,), '#s': (0,)}),
        (.20, {'body@': (0, .16, .10), 'body': (-34, 0, 0), 'abdomen': (30, 0, 0), 'head': (-6, 0, 0), 'fang_l': (-22, 0, 20), 'fang_r': (-22, 0, -20), '#r': (1,), '#s': (0,)}, 'out'),
        (.32, {'body@': (0, -.36, -.03), 'body': (9, 0, 0), 'abdomen': (-24, 0, 0), 'head': (8, 0, 0), 'fang_l': (14, 0, -6), 'fang_r': (14, 0, 6), '#s': (1,)}, 'hard'),
        (.40, {'body@': (0, -.36, -.05), 'body': (10, 0, 0), 'abdomen': (-14, 0, 0), '#s': (1,), 'abdomen*': (1.07, .95, 1.07)}, 'out'),
        (.75, {'body@': (0, 0, 0), 'body': (0, 0, 0), 'abdomen': (0, 0, 0), 'abdomen*': 1., 'head': (0, 0, 0), 'fang_l': (0, 0, 0), 'fang_r': (0, 0, 0), '#r': (0,), '#s': (0,)})]); P.apply(k)
    r = clamp(k['#r'][0] if hasattr(k['#r'], '__len__') else k['#r']); s = clamp(k['#s'][0] if hasattr(k['#s'], '__len__') else k['#s']); w = .12 * math.sin(math.pi * clamp((t - .45) / .25)); tr = .05 * math.sin(t * 70) * r * (1 - s)
    def fn(n, x, i, f):
        if i == 0:
            up = V((x * .52, -.82, 1.62 + tr)); hit = V((x * .24, -1.72, .0)); 
            if t < .2: return f.lerp(up, r), None
            if t < .42: return up.lerp(hit, s) + V((0, -.25 * math.sin(math.pi * s), 0)), None
            return hit.lerp(f, sm((t - .42) / .3)) + V((0, 0, w)), None
        if i == 1:
            up = V((x * 1.10, -.80, 1.10 - tr)); hit = V((x * .85, -1.12, .0))
            if t < .2: return f.lerp(up, r), None
            if t < .42: return up.lerp(hit, s), None
            return hit.lerp(f, sm((t - .46) / .27)) + V((0, 0, w)), None
        return f, None
    legs(P, fn)
def hit(P, t):
    k = keys(t, [(0, {'#c': (0, 0)}), (.07, {'body@': (0, .16, -.10), 'body': (-12, 9, 8), 'abdomen': (18, 0, -12), 'abdomen*': (1.1, .9, 1.1), 'head': (-10, 0, 12), 'fang_l': (-25, 0, 25), 'fang_r': (-25, 0, -25), '#c': (1, 0)}, 'out'), (.33, {'body@': (0, 0, 0), 'body': (0, 0, 0), 'abdomen': (0, 0, 0), 'abdomen*': 1., 'head': (0, 0, 0), 'fang_l': (0, 0, 0), 'fang_r': (0, 0, 0), '#c': (0, 0)})]); P.apply(k); c = k['#c'][0]
    legs(P, lambda n, x, i, f: (V((f.x * (1 - .14 * c), f.y * (1 - .1 * c), .14 * c * (i == 0))), None))
def death(P, t):
    k = keys(t, [(0, {'body@': (0, 0, 0), 'body': (0, 0, 0), '#c': (0, 0)}), (.14, {'body@': (0, .05, -.18), 'body': (-10, 0, 0), '#c': (0, 0)}, 'out'), (.42, {'body@': (0, .05, .62), 'body': (0, 100, 0), 'abdomen': (-14, 0, 0), '#c': (.35, 0), 'fang_l': (-30, 0, 30), 'fang_r': (-30, 0, -30)}, 'out'),
        (.66, {'body@': (0, .05, -.05), 'body': (0, 184, 0), 'abdomen': (10, 0, 0), '#c': (.45, 0)}, 'in'), (.76, {'body@': (0, .05, .05), 'body': (0, 177, 0), 'abdomen': (-4, 0, 0), '#c': (.7, 0)}, 'out'), (.88, {'body@': (0, .05, -.05), 'body': (0, 180, 0), 'abdomen': (0, 0, 0)}, 'in'), (1.05, {'#c': (1.04, 0)}, 'io'), (1.2, {'#c': (1, 0), 'fang_l': (0, 0, 0), 'fang_r': (0, 0, 0)})])
    P.apply(k); c = k['#c'][0]; P.ground('body', bones=['body', 'abdomen', 'head']); G = P.G('body'); g = G.to_3x3(); fl = sm((t - .16) / .2)
    def fn(n, x, i, f):
        spread = V((f.x * .9, f.y * .85, -.10 + .12 * math.sin(i * 2.1 + x + t * 30) * (1 - c))); curl = V((x * (.16 + .04 * i), f.y * .22 - .15, -.20 - .05 * ((i * 7) % 3))); q = G @ spread.lerp(curl, clamp(c, 0, 1.1))
        T = f.lerp(q, fl); o = g @ V((x * .9, f.y * .5, .8)); return T, (V((x * .3, 0, 1)).lerp(o, fl))
    legs(P, fn)
m.action('idle', 2.4, idle, True); m.action('walk', .6, walk, True); m.action('attack', .76, attack); m.action('hit', .33, hit); m.action('death', 1.2, death)
m.build()
