"""Elmos: capuz de couro, elmo aberto com nasal, elmo fechado de cavaleiro com chifres."""
from lib import *
from body import hp, PR, VC, ME, GL, LEATHER, LEATHER_D, LEATHER_L, STEEL, STEEL_D, STEEL_L, GOLD, GOLD_L
from chests import DARK, DARK_D, DARK_L, AMBER, AMBER_L

X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1)); H = W('head')

def leather():
    P = Part(); L = hexc(0x5e4433)
    # capuz: arcos em leque em torno de um eixo na base do pescoco (da borda do rosto a nuca)
    O = V((0, -.005, 1.50))
    def arc(th, rho, hw, n=9, pk=0, dz=0):
        r = math.radians(th); u = V((0, math.sin(r), math.cos(r))); out = []
        for k in range(n):
            a = math.pi * k / (n - 1); c, s = math.cos(a), math.sin(a)
            out.append(O + X * math.copysign(abs(c) ** .62, c) * hw * (1 - .16 * (1 - s) ** 2) + u * (abs(s) ** .80 * rho + (pk if k == n // 2 else 0)) + Z * dz * (1 - s))
        return out
    R = [arc(25, .315, .112, pk=.018), arc(20, .352, .136, pk=.030), arc(-4, .372, .150, pk=.022), arc(-30, .350, .148, pk=.014), arc(-58, .285, .128, pk=.02), arc(-88, .195, .100)]
    def w(p, i, j):
        t = max(0, min(1, (1.55 - p.z) / .07)); return wmix(H, W(neck=.5, chest=.5), t * .5)
    P.loft(R, w, VC, lambda i, j: LEATHER_L if i == 0 else L, closed=False, smooth=True, shade=lambda i, j: [.8, 1.15, 1.02, .95, .85, .7][i] * (1.06 if j == 4 else .96 if j % 2 else 1))
    orient3(P, V((0, -.02, 1.62)))
    I = Part(); I.loft([R[0], arc(2, .30, .118), arc(-50, .26, .105)], w, VC, mul(LEATHER_D, .45), closed=False); orient3(I, V((0, -.02, 1.62)), -1); P.add(I)
    # ponta caida atras
    P.spike(V((0, -.100, 1.785)), V((.035, -.330, 1.640)), .085, 5, H, VC, mul(L, .92), mid=V((.008, -.235, 1.785)), hint=Z)
    # murca sobre os ombros
    N = 10; q = lambda z, rx, ry, y, jag=0: [p + Z * ((jag if j % 2 else -jag) - (.05 if p.y > .06 and abs(p.x) < .05 else 0) * (jag > 0)) for j, p in enumerate(ring(V((0, y, z)), X, Y, rx, ry, N, 2.1, math.pi / N))]
    P.loft([q(1.520, .112, .104, -.004), q(1.478, .150, .134, -.008), q(1.405, .232, .172, -.010, .016), q(1.41, .215, .158, -.010, .016)], lambda p, i, j: [W(head=.35, neck=.4, chest=.25), W(neck=.2, chest=.8), W(chest=.72, **{'shoulder_r' if p.x > 0 else 'shoulder_l': .28}), W('chest')][i], VC, lambda i, j: (L, L, LEATHER_D)[i], shade=lambda i, j: [.7, .95, 1.1, .5][i] * (1 if j % 2 else .92))
    # testeira com placas e fivela
    P.box((0, .150, 1.812), X, V((0, -.4, 1)), V((0, 1, .4)), (.020, .024, .008), H, VC, GOLD, taper=.55, bottom=False)
    P.box((0, .128, 1.452), X, Z, Y, (.024, .020, .014), W('chest'), VC, GOLD, taper=.6, bottom=False)
    return P

def orient3(Q, c, sg=1):
    for f in Q.f:
        p = [Q.v[i][0] for i in f[0]]; n = (p[1] - p[0]).cross(p[2] - p[1])
        if n.dot(sum(p, V()) / len(p) - c) * sg < 0: f[0] = f[0][::-1]

def iron():
    P = Part()
    # calota conica com aro
    top = V((0, -.012, 1.905))
    R = [ring(V((0, -.008, z)), X, Y, rx, ry, 12, 2.1, math.pi / 12) for z, rx, ry in ((1.700, .126, .152), (1.745, .125, .151), (1.812, .100, .121))] + [[top + V((0, 0, 0))] * 12]
    P.loft(R, H, ME, lambda i, j: STEEL if j % 3 else STEEL_D, shade=[.85, .98, 1.1, 1.25])
    P.loft([ring(V((0, -.008, z)), X, Y, .128 + e, .154 + e, 12, 2.1, math.pi / 12) for z, e in ((1.686, -.010), (1.692, .009), (1.744, .006))], H, ME, lambda i, j: (STEEL_D, GOLD)[i], shade=[.6, .95, 1.15])
    # nervuras em cruz e botao
    for a in range(4):
        r = a * math.pi / 2; u = V((math.sin(r), math.cos(r), 0)); s = V((u.y, -u.x, 0)); k = abs(u.x) * .126 + abs(u.y) * .152
        pts = [u * (k * f) + V((0, -.008, z)) for f, z in ((1.05, 1.745), (.84, 1.816), (.06, 1.912))]
        P.loft([[p - s * .012, p + (u + Z).normalized() * .010, p + s * .012] for p in pts], H, ME, STEEL_L, closed=False, flip=True, shade=[.9, 1.03, 1.1])
    P.spike(V((0, -.010, 1.900)), V((0, -.012, 1.965)), .020, 4, H, ME, GOLD, mid=V((0, -.012, 1.925)))
    # nasal
    P.loft([[V((x * hw, y + (.008 if abs(x) < .5 else 0), z)) for x in (-1, 0, 1)] + [V((x * hw, y - .010, z)) for x in (1, -1)] for z, hw, y in ((1.735, .020, .152), (1.660, .013, .158), (1.600, .020, .164), (1.585, .008, .160))], H, ME, STEEL_L, shade=[.9, 1.0, 1.08, 1], cap1=True)
    # arcos das sobrancelhas
    S = Part(); S.tube([V((.010, .156, 1.690)), V((.050, .150, 1.700)), V((.098, .108, 1.690)), V((.122, .050, 1.680))], [(.010, .010)] * 3 + [(.006, .008)], 4, H, ME, GOLD, hint=Z)
    # protetor de bochecha
    S.loft([[V((x + e * .012, y, z)) for y, z, x in ((.105, 1.690, .108), (.112, 1.600, .102), (.090, 1.520, .088), (.040, 1.505, .100), (-.030, 1.560, .118), (-.050, 1.690, .124))] for e in (0, 1)], H, ME, STEEL_D, shade=[.7, 1.0], cap1=True, capcol=mul(STEEL, .95), flip=None)
    S.box((.120, .030, 1.655), Y, Z, X, (.014, .014, .010), H, ME, GOLD, taper=.5, bottom=False)
    P.add(S.both())
    # cobre-nuca de laminas
    for i in range(2):
        z = 1.690 - i * .074; e = i * .016; ang = [math.radians(x) for x in (105, 135, 165, 195, 225, 255)]
        a = lambda dz, ex: [V((math.sin(t) * (.122 + ex), -.008 + math.cos(t) * (.146 + ex), z + dz)) for t in ang]
        Q = Part(); Q.loft([a(.012, e - .004), a(-.066, e + .016), a(-.080, e + .016)], wmix(H, W('neck'), i * .35), ME, lambda r, j: STEEL_L if r else STEEL_D, closed=False, shade=[.75, 1.05, 1.1]); P.add(orient(Q, V((0, -.008, z))))
    return P

def orient(Q, c):
    for f in Q.f:
        p = [Q.v[i][0] for i in f[0]]; n = (p[1] - p[0]).cross(p[2] - p[1]); m = sum(p, V()) / len(p) - c; m.z = 0
        if n.dot(m) < 0: f[0] = f[0][::-1]
    return Q

def knight():
    P = Part(); D, L = DARK, DARK_L
    # corpo do elmo: 12 lados, frente em quilha
    def fn(kf, z): return lambda j, x, y: (x * (.93 if y > .06 else 1), y + (kf if y > .06 and abs(x) < .06 else 0))
    prof = [(1.468, .098, .108, .012), (1.560, .125, .137, .038), (1.628, .130, .144, .030), (1.664, .131, .146, .026), (1.730, .128, .146, .012), (1.800, .108, .128, .004), (1.852, .066, .082, 0)]
    R = [ring(V((0, -.004, z)), X, Y, rx, ry, 12, 2.15, math.pi / 12, fn=fn(kf, z)) for z, rx, ry, kf in prof] + [[V((0, -.012, 1.875))] * 12]
    front = lambda i, j: i == 2 and R[2][j].y > .03 and R[2][(j + 1) % 12].y > .03
    P.loft(R, H, ME, lambda i, j: D if i else DARK_D, shade=[.7, .98, 1.0, 1.08, 1.05, 1.08, 1.12, 1.2], skip=front, cap0=True)
    # fundo escuro + fenda acesa do visor
    vis = [j for j in range(12) if front(2, j)]; js = vis + [(vis[-1] + 1) % 12]
    js = sorted(set(js), key=lambda j: -R[2][j].x)
    lo = [R[2][j] for j in js]; hi = [R[3][j] for j in js]; c = V((0, -.004, 0))
    pull = lambda p, k: V((p.x * k, (p.y + .004) * k - .004, p.z))
    G = Part(); G.loft([[pull(a, .955).lerp(pull(b, .955), .20) for a, b in zip(lo, hi)], [pull(a, .955).lerp(pull(b, .955), .55) for a, b in zip(lo, hi)], [pull(a, .955).lerp(pull(b, .955), .92) for a, b in zip(lo, hi)]], H, GL, lambda i, j: hexc(0xff7a12) if i else AMBER, closed=False); P.add(orient(G, c))
    for a, b, m in ((lo, .955, .6), (hi, .955, .5)):
        Q = Part(); Q.loft([a, [pull(p, b) for p in a]], H, ME, DARK_D, closed=False, shade=[.8, .5])
        for f in Q.f:
            p = [Q.v[i][0] for i in f[0]]; n = (p[1] - p[0]).cross(p[2] - p[1])
            if (n.z < 0) == (a is lo): f[0] = f[0][::-1]
        P.add(Q)
    # sobrancelha de ouro em V sobre a fenda e quilha
    S = Part(); e = lambda p, k, dz: pull(p, k) + V((0, 0, dz))
    half = [p for p in hi if p.x > 0][::-1]; cen = V((0, max(p.y for p in hi) + .004, 1.664))
    pts = [cen + V((0, .010, -.016)), e(half[0], 1.03, .000), e(half[1], 1.03, .016) if len(half) > 1 else e(half[0], 1.03, .01), e(half[-1], 1.02, .034)]
    S.tube(pts, [(.012, .014), (.011, .013), (.010, .012), (.006, .007)], 4, H, ME, GOLD, hint=Z, shade=[1.05, 1, 1, .95], phase=math.pi / 4)
    # respiros e rebites na mandibula
    for k in range(3):
        z = 1.560 - k * .024; a = V((.040, .158 - k * .002, z)); b = V((.086, .126 - k * .006, z + .010))
        S.loft([[a + Z * .005, a - Z * .005], [b + Z * .005, b - Z * .005]], H, ME, hexc(0x0b0c12), closed=False, flip=True, ao=False)
    # chifres: grossos, curvos para fora, para cima e a frente
    b = V((.104, .000, 1.755)); pts = [b, b + V((.075, -.004, .024)), b + V((.136, .008, .095)), b + V((.138, .042, .185)), b + V((.082, .084, .275))]
    bone = [hexc(0x3a2f2c), hexc(0x5a4a40), hexc(0x8a765f), hexc(0xb8a284), hexc(0xe0d0ae)]
    S.tube(pts, [.041, .037, .029, .018, .0], 5, H, ME, lambda i, j: bone[i + (i > 0)], hint=Y, shade=[.8, .95, 1, 1.05, 1.15])
    S.tube([b - V((.008, 0, .003)), b + V((.024, 0, .007))], [.054, .046], 6, H, ME, GOLD, shade=[.85, 1.1], cap1=True)
    P.add(S.both())
    # crista central recortada
    ys = [(.150, 1.690, 0), (.150, 1.760, .030), (.108, 1.835, .040), (.030, 1.878, .052), (-.060, 1.868, .058), (-.130, 1.800, .050), (-.165, 1.715, .034), (-.150, 1.640, 0)]
    c0 = V((0, 0, 1.70)); I, O = [], []
    for k, (y, z, h) in enumerate(ys):
        p = V((0, y, z)); n = (p - c0).normalized(); I.append(p - n * .015); O.append(p + n * h * (1.0 if k % 2 else .72))
    P.loft([[i + X * .015, o + X * .003, o - X * .003, i - X * .015] for i, o in zip(I, O)], H, ME, lambda i, j: GOLD_L if j == 1 else GOLD, shade=lambda i, j: .75 if j in (0, 3) else 1.12)
    # aro da base
    P.loft([ring(V((0, -.004 + y, z)), X, Y, rx, ry, 12, 2.15, math.pi / 12, fn=fn(kf, z)) for z, rx, ry, kf, y in ((1.462, .102, .112, .014, 0), (1.470, .118, .129, .024, 0), (1.500, .120, .130, .034, 0))], H, ME, GOLD, shade=[.7, 1.0, 1.12])
    return P

def build(): return {'helm_leather': leather(), 'helm_iron': iron(), 'helm_knight': knight()}
