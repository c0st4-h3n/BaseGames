"""mob_spider — Tecelã de Dedos: dedos humanos longos e pálidos, máscara de porcelana por corpo, fuso de fio dourado."""
from nkit import *
m = Model('mob_spider', 7); m.ao_dist = .24; m.ao_strength = .75; m.grad = (0., .9, .72, 1.10); m.gain = 1.06; m.rim = ('#ffe6bc', .25); R = m.rng; B = m.bone
m.glows = [((0, .55, .62), '#ffb040', .32, .4)]
B('root', (0, 0, 0), (0, 0, .2)); B('body', (0, .10, .50), (0, -.45, .52), 'root'); B('head', (0, -.10, .56), (0, -.55, .58), 'body'); B('abdomen', (0, .22, .56), (0, .95, .80), 'body')
for s, x in (('l', 1), ('r', -1)): B('fang_' + s, (x * .07, -.40, .46), (x * .06, -.58, .20), 'head')
LEGS = []; DZ = .235  # altura da última falange
for i, (by, fx, fy, kz) in enumerate(((-.26, .44, -.86, .80), (-.08, .84, -.50, .90), (.10, .86, .32, .90), (.25, .52, .90, .84))):
    for s, x in (('l', 1), ('r', -1)):
        n = f'{i + 1}{s}'; base = V((x * .15, by, .50)); foot = V((x * fx, fy, 0)); d = V((foot.x - base.x, foot.y - base.y, 0)); o = d.normalized(); k = V((base.x + d.x * .42, base.y + d.y * .42, kz)); a = foot + o * .035 + V((0, 0, DZ)); LEGS.append((n, x, i, base, k, foot))
        B('fem' + n, base, k, 'body'); B('tib' + n, k, a, 'fem' + n); B('tip' + n, a, foot, 'tib' + n)
# --- dedos
for n, x, i, b, k, f in LEGS:
    o = V((f.x - b.x, f.y - b.y, 0)).normalized(); a = f + o * .035 + V((0, 0, DZ)); W = ['body', 'fem' + n, 'tib' + n, 'tip' + n]; L = [(b - o * .06 - V((0, 0, .03)), .070), (b.lerp(k, .30), .050), (b.lerp(k, .80), .040), (k + V((0, 0, .012)), .064), (k.lerp(a, .28), .038), (k.lerp(a, .84), .030), (a + o * .012, .043), (a.lerp(f, .45), .031), (f, .0)]
    cu = (0, .12, .26, .34, .45, .62, .70, .82, 1)
    sk = lambda p, u, nn, _c=cu: (lambda e: mix(mix(mix('#4f4642', '#b5a391', .62 + .35 * nn.z + .4 * n3(p, 6)), BO2, .30 * clamp(nn.z)), '#6e1518', clamp(.38 * math.exp(-((e - .345) / .05) ** 2) + .34 * math.exp(-((e - .70) / .045) ** 2) + .8 * sm((e - .80) / .2) + .55 * sm((.10 - e) / .1))))(u)
    m.loft([(p, r, r * 1.05) for p, r in L], W, sk, sides=5, up=o, cap0=False, wfix=None) if 0 else m.loft([(p, r, r * 1.05) for p, r in L], W, sk, sides=5, up=o, cap0=False)
    m.spike(a.lerp(f, .42) + o * .020, (f - a).normalized() + o * -.05, .155, .026, .014, 'tip' + n, lambda p, u, nn: mix('#1c1012', '#8a1a1e', .3 + .4 * u), side=(-o.y, o.x, 0))
    if i in (1, 2): r0 = b.lerp(k, .52); ring(m, r0, k - b, .050, .013, 'fem' + n, gold, n=5, sides=3)
# --- palmas unidas por baixo da máscara
m.loft([((0, -.36, .47), .09, .05), ((0, -.24, .49), .19, .085), ((0, .0, .51), .175, .10), ((0, .22, .53), .15, .085), ((0, .33, .55), .07, .06)], 'body', lambda p, u, n: mix(flesh(.12)(p, .2, n), '#5a1618', .3 + .3 * clamp(-n.z)), sides=8, up=(0, 0, 1), noise_amp=.06)
# --- máscara virada para o céu, inclinada para a presa
f = mask(m, (0, -.17, .60), (0, -.55, .84), (0, .84, .55), .215, .315, .165, 'head', nu=8, nv=8, nose=.24, brow=.20)
crack(m, f, [(-.06, .30), (-.05, .19), (-.10, .10), (-.07, .02), (-.12, -.07), (-.10, -.16)], .011, 'head'); crack(m, f, [(-.10, .10), (-.17, .12)], .007, 'head'); crack(m, f, [(-.07, .02), (-.02, .06), (-.01, .13)], .006, 'head')
for x in (1, -1): slit(m, f, x * .088, .022, .058, .021, 'head', off=.012); crack(m, f, [(x * .088, .012), (x * .090, -.06), (x * .082, -.15), (x * .075, -.21)], .010, 'head', col=bglow, off=.010)
slit(m, f, .0, -.155, .045, .012, 'head', off=.012, shape=[(-1, 0), (-.3, 1), (.3, 1), (1, 0), (0, -1)])
f3 = frame((0, -.17, .60), (0, -.55, .84), (0, .84, .55)); rays(m, f3(0, 0, -.02), f3.z, .365, 'head', gold, 9, .17, .024, up=f3.y, arc=(-80, 80), alt=(.6, 1)); ring(m, f3(0, .0, -.02), f3.z, .350, .012, 'head', gglow, n=12, sides=3, mat='mat_glow', up=f3.y, arc=(-92, 92))
# --- quelíceras: polegares
for s, x in (('l', 1), ('r', -1)): m.loft([((x * .10, -.32, .48), .05, .05), ((x * .085, -.47, .42), .040, .042), ((x * .08, -.52, .37), .042, .044), ((x * .06, -.58, .28), .030, .032), ((x * .045, -.56, .17), 0, 0)], ['head', 'fang_' + s], flesh(.0), sides=5, up=(0, -1, 0), cap0=False); m.spike((x * .058, -.592, .285), (-x * .1, .10, -1), .13, .026, .014, 'fang_' + s, '#5a1216')
# --- fuso de fio dourado
A0, ad = V((0, .22, .56)), V((0, .92, .40)).normalized(); up = V((0, -.4, .92))
m.loft([(A0, .05, .05), (A0 + ad * .10, .10, .10), (A0 + ad * .26, .165, .165), (A0 + ad * .42, .135, .135), (A0 + ad * .56, .065, .065), (A0 + ad * .66, .028, .028)], 'abdomen', lambda p, u, n: mix(AU0, AU2, clamp(.35 + .4 * n.z + .35 * math.sin((p - A0).dot(ad) * 95 + n.x * 3))), sides=8, up=up, mat='mat_metal', cap0=False, cap1=False)
m.spike(A0 + ad * .60, ad, .34, .034, .034, 'abdomen', coal); m.hull([A0 + ad * .10 + V(v) for v in [(math.cos(a) * .13, -math.sin(a) * .40 * .13, math.sin(a) * .92 * .13) for a in [k * math.pi / 3 for k in range(6)]]] + [A0 + ad * .05, A0 + ad * .14], 'abdomen', coal)
m.hull([A0 + ad * .26 + up * .165 + V(v) for v in ((.035, 0, 0), (-.035, 0, 0))] + [A0 + ad * .17 + up * .135, A0 + ad * .37 + up * .15, A0 + ad * .26 + up * .19], 'abdomen', bglow, 'mat_glow', dissolve=0)
# --- fios esticados do fuso aos nós dos dedos
for n, x, i, b, k, f_ in LEGS:
    if i == 0: continue
    p, q = A0 + ad * .50 + V((x * .05, 0, .02)), k + V((0, 0, .045)); vs = [c + V(v) * .0055 for c in (p, q) for v in ((0, 0, 1), (.87, 0, -.5), (-.87, 0, -.5))]
    m.add(vs, [(0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)], lambda pt, _q=q, _n=n: {'fem' + _n: 1.} if (pt - _q).length < .03 else {'abdomen': 1.}, gold, 'mat_metal')

# ================= animação
def legs(P, fn, TW=None):
    for n, x, i, b, k, f in LEGS:
        T, up = fn(n, x, i, f); o = V((T.x - b.x * .5, T.y - b.y, 0)); o = o.normalized() if o.length > .05 else V((x, 0, 0)); r = V((f.x - b.x, f.y - b.y, 0)).normalized()
        off = r * .035 + V((0, 0, DZ)); q = TW(n, x, i) if TW else None; A = T + (q if q else (o * .035 + V((0, 0, DZ))))
        P.ik('fem' + n, 'tib' + n, A, (o * .25 + V((0, 0, 1))) if up is None else up, r * .25 + V((0, 0, 1))); P.aim('tip' + n, T - A, r, o)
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
    legs(P, fn, lambda n, x, i: (V((x * .03, 0, DZ))).lerp(g @ V((x * .19, .02, .13)), fl))
m.action('idle', 2.4, idle, True); m.action('walk', .6, walk, True); m.action('attack', .76, attack); m.action('hit', .33, hit); m.action('death', 1.2, death)
m.build()
