"""Armas presas a hand_r. Quadro local: t = ao longo da lamina, d = gume (dedos), p = espessura; origem no centro da empunhadura."""
from lib import *
from rig import GRIP, HD, HT, HP
from body import VC, ME, GL, LEATHER, LEATHER_D, LEATHER_L, STEEL, STEEL_D, STEEL_L, GOLD, GOLD_L
from chests import DARK, DARK_D, DARK_L, AMBER, AMBER_L

H = W('hand_r')
def at(s, d=0, p=0): return GRIP + HT * s + HD * d + HP * p
def grip(P, a, b, r, c1, c2, n=5, turns=3, mat=ME):
    pts, rad = [], []
    for i in range(turns * 2):
        pts.append(at(lerp(a, b, i / (turns * 2 - 1)))); rad.append((r * 1.05 + (.003 if i % 2 else 0), r * .85 + (.003 if i % 2 else 0)))
    P.tube(pts, rad, n, H, mat, lambda i, j: c1 if i % 2 else c2, hint=HP, cap0=True, cap1=True)
def bar(P, pts, rad, col, mat=ME, n=4, **k):  # pts em (s, d, p)
    P.tube([at(*q) for q in pts], rad, n, H, mat, col, hint=HP, phase=math.pi / 4 if n == 4 else 0, cap0=True, cap1=True, **k)
def gem(P, c, r, col, tip, mat=GL, n=5, ax=HP):
    u, v = frame(ax, HT)
    P.loft([[c - ax * r] * n, ring(c, u, v, r, r, n), [c + ax * r] * n], H, mat, lambda i, j: tip if j % 2 == 0 else col)
def stripes(P, poly, p, mat, col, w=H):
    """Poligonos rasos (s,d) nas duas faces, na espessura p(s,d) ou constante."""
    for sg in (1, -1):
        for f in poly:
            ids = [P.vert(at(s, d, sg * (p(s, d) if callable(p) else p)), w) for s, d in f]
            a, b, c = (P.v[i][0] for i in ids[:3]); P.face(ids if (b - a).cross(c - a).dot(HP) * sg > 0 else ids[::-1], mat, col(f) if callable(col) else col)

def rusty():
    P = Part(); I = hexc(0x666c76); R = hexc(0x8a4c2c); E = hexc(0xb4bac2); rng = random.Random(9)
    st = [(.070, .030, .030, .009, 0), (.215, .032, .033, .009, .001), (.235, .016, .033, .008, .003), (.270, .033, .034, .009, .002), (.42, .032, .034, .008, .006),
          (.450, .033, .016, .008, .003), (.485, .031, .033, .008, .008), (.57, .031, .024, .007, .010), (.655, .003, .012, .003, .020)]
    P.blade(GRIP, HD, HT, HP, st, H, ME, (I, E))
    for i, f in enumerate(P.f): f[2] = mix(f[2], R, max(0, rng.uniform(-1.0, .85)))
    P.f[-1][2] = I
    # guarda torta de ferro, cabo de trapo, pomo
    bar(P, [(.050, -.085, .006), (.062, -.030, 0), (.060, .030, 0), (.074, .080, -.006)], [.010, .013, .013, .009], mix(I, R, .45))
    P.box(at(.066), HD, HP, HT, (.026, .017, .010), H, ME, mix(I, R, .2), taper=.8)
    grip(P, -.125, .052, .0165, hexc(0x8b7a62), hexc(0x5e4f40))
    P.tube([at(-.120, .010), at(-.150, .030, .010), at(-.205, .034, .016)], [(.010, .004), (.013, .004), (.008, .003)], 3, H, ME, hexc(0x7a6a55), hint=HP, cap1=True)
    P.box(at(-.140), HD, HP, HT, (.020, .018, .016), H, ME, mix(I, R, .5), taper=.7)
    return P

def iron():
    P = Part()
    st = [(.070, .037, .037, .011, 0), (.40, .035, .035, .0105, 0), (.74, .029, .029, .009, 0), (.84, .020, .020, .007, 0), (.905, .002, .002, .002, 0)]
    P.blade(GRIP, HD, HT, HP, st, H, ME, (STEEL, STEEL_L))
    stripes(P, [[(.085, -.008), (.085, .008), (.56, .006), (.56, -.006)], [(.56, -.006), (.56, .006), (.60, 0)]], .0122, ME, STEEL_D)
    bar(P, [(.076, -.115, 0), (.060, -.085, 0), (.056, 0, 0), (.060, .085, 0), (.076, .115, 0)], [.013, .0125, .015, .0125, .013], STEEL_D, shade=[1.2, .95, 1, .95, 1.2])
    P.box(at(.060), HD, HP, HT, (.024, .021, .018), H, ME, STEEL, taper=.8)
    grip(P, -.140, .046, .0165, LEATHER, LEATHER_D)
    P.tube([at(-.138), at(-.158), at(-.184)], [.014, .028, .012], 6, H, ME, STEEL, hint=HP, cap1=True, shade=[.8, 1.05, .95])
    return P

def axe():
    P = Part(); B = hexc(0xd2c4a2); BD = hexc(0x8c7a5e); BL = hexc(0xf0e6cc); BLOOD = hexc(0x5a1d1c)
    # cabo: femur com articulacoes
    P.tube([at(-.235), at(-.215), at(-.165), at(.10), at(.62, .010), at(.68, .012), at(.715, .012)], [.012, .032, .017, .0165, .021, .034, .014], 6, H, ME, lambda i, j: B if i != 2 else BD, hint=HP, cap0=True, cap1=True, shade=[.9, 1.05, .9, .9, 1, 1.05, 1])
    P.tube([at(-.222, -.020), at(-.222, -.036)], [.020, .008], 5, H, ME, B, hint=HT, cap1=True); P.tube([at(-.222, .020), at(-.222, .038)], [.020, .008], 5, H, ME, B, hint=HT, cap1=True)
    grip(P, -.090, .058, .0185, LEATHER_L, LEATHER_D)
    # lamina: escapula lascada com dentes
    out = [(.40, .020), (.365, .075), (.330, .150), (.350, .215), (.392, .200), (.430, .250), (.475, .226), (.520, .262), (.565, .232), (.605, .246), (.690, .165), (.640, .090), (.610, .020)]
    c = (.505, .090); top = [at(s, d, 0) for s, d in out]
    for sg in (1, -1):
        inner = [at(lerp(s, c[0], .34), lerp(d, c[1], .34), sg * .020) for s, d in out]
        io = [P.vert(p, H, 1.12) for p in top]; ii = [P.vert(p, H, .95) for p in inner]; cc = P.vert(at(c[0], c[1] - .02, sg * .028), H, .88); n = len(out)
        for k in range(n - 1):
            q = [io[k], io[k + 1], ii[k + 1], ii[k]]; P.face(q if sg > 0 else q[::-1], ME, BL if 2 <= k <= 8 else B)
            q = [ii[k], ii[k + 1], cc]; P.face(q if sg > 0 else q[::-1], ME, mix(B, BLOOD, .55 if k in (4, 5, 7) else .12))
    # corrige orientacao pela direcao da espessura
    for f in P.f[-(len(out) - 1) * 4:]:
        p = [P.v[i][0] for i in f[0]]; nn = (p[1] - p[0]).cross(p[2] - p[0]); side = (sum(p, V()) / len(p) - GRIP).dot(HP)
        if nn.dot(HP) * side < 0: f[0] = f[0][::-1]
    # contra-peso: presas atras + amarras de couro + pena/tira
    for s, L in ((.60, .12), (.52, .15), (.44, .10)): P.spike(at(s, -.010), at(s + .035, -.010 - L), .020, 4, H, ME, BL, mid=at(s + .002, -.010 - L * .55), hint=HP)
    for s in (.40, .60): P.tube([at(s - .020, .006), at(s, .007), at(s + .020, .008)], [.021, .030, .021], 5, H, ME, LEATHER_D if s > .5 else BLOOD, hint=HP)
    P.tube([at(.39, -.012), at(.33, -.040, .014), at(.23, -.050, .010)], [(.008, .004), (.014, .004), (.004, .003)], 3, H, ME, BLOOD, hint=HP, cap1=True)
    return P

def sknight():
    P = Part(); S1 = hexc(0x9aa3b8); S2 = hexc(0xe3e9f5)
    st = [(.085, .030, .030, .012, 0), (.115, .050, .050, .012, 0), (.165, .039, .039, .012, 0), (.55, .041, .041, .011, 0), (.96, .031, .031, .009, 0), (1.09, .0, .0, .002, 0)]
    P.blade(GRIP, HD, HT, HP, st, H, ME, (S1, S2))
    # canaleta escura com runas ambar
    stripes(P, [[(.12, -.012), (.12, .012), (.72, .008), (.72, -.008)], [(.72, -.008), (.72, .008), (.78, 0)]], .0135, ME, DARK_D)
    for s in (.18, .31, .44, .57): stripes(P, [[(s, 0), (s + .022, .006), (s + .055, 0), (s + .022, -.006)]], .0150, GL, AMBER)
    # guarda em asas
    for sg in (1, -1):
        bar(P, [(.060, 0, 0), (.058, sg * .060, 0), (.078, sg * .115, 0), (.125, sg * .160, 0), (.150, sg * .152, 0)], [.018, .016, .014, .010, .002], GOLD, shade=[.9, 1, 1.05, 1.15, 1.2])
        bar(P, [(.054, sg * .040, 0), (.030, sg * .085, 0), (.012, sg * .096, 0)], [.011, .008, .001], GOLD_L)
    P.box(at(.066), HD, HP, HT, (.034, .025, .026), H, ME, DARK, taper=.75)
    gem(P, at(.066, 0, .018), .014, AMBER, AMBER_L); gem(P, at(.066, 0, -.018), .014, AMBER, AMBER_L)
    grip(P, -.150, .042, .0165, DARK_L, DARK_D)
    P.tube([at(-.146), at(-.158), at(-.172)], [.014, .027, .018], 6, H, ME, GOLD, hint=HP, shade=[.8, 1.1, .9], cap1=True)
    gem(P, at(-.192), .021, hexc(0xff8a1c), AMBER_L, ax=HT)
    return P

def ember():
    P = Part(); D = hexc(0x3b3a44); E = hexc(0x8c8894); HOT = hexc(0xff6a14); CORE = hexc(0xffc44a)
    st = [(.095, .046, .046, .016, 0), (.120, .098, .085, .018, 0), (.170, .088, .092, .018, 0), (.215, .066, .070, .018, 0), (.60, .080, .084, .017, 0), (.645, .062, .088, .016, .002), (.70, .086, .086, .016, 0),
          (1.10, .096, .092, .014, 0), (1.20, .092, .066, .012, -.006), (1.31, .044, .020, .008, -.030), (1.385, .002, .002, .002, -.052)]
    P.blade(GRIP, HD, HT, HP, st, H, ME, (D, E))
    for f in P.f:  # gume chamuscado, mais quente perto da ponta
        if f[2] == E: f[2] = mix(E, hexc(0xb0502a), .10 + .35 * random.Random(len(f[0]) + f[0][0]).random())
    # veio de brasa em ziguezague com ramos
    z = [(.14, .0, .010), (.26, -.016, .016), (.40, .018, .012), (.54, -.014, .018), (.70, .018, .014), (.86, -.018, .018), (1.02, .012, .014), (1.16, -.014, .010), (1.28, -.026, .001)]
    for (a, x, w), (b, y, v) in zip(z, z[1:]):
        stripes(P, [[(a, x - w), (a, x + w), (b, y + v), (b, y - v)]], .0192, GL, HOT)
        stripes(P, [[(a, x - w * .4), (a, x + w * .4), (b, y + v * .4), (b, y - v * .4)]], .0204, GL, CORE)
    for s, d, L in ((.40, .026, .038), (.54, -.026, -.040), (.70, .028, .040), (.86, -.030, -.044), (1.02, .022, .046)):
        stripes(P, [[(s - .010, d), (s + .012, d), (s + .045, d + L)]], .0190, GL, HOT)
    # guarda: garras de ferro negro; pomo em brasa
    for sg in (1, -1):
        bar(P, [(.066, 0, 0), (.070, sg * .070, 0), (.050, sg * .130, 0), (.090, sg * .172, 0), (.150, sg * .168, 0)], [.024, .021, .018, .013, .002], D, shade=[.9, 1.1, 1.1, 1.3, 1.6])
    P.box(at(.078), HD, HP, HT, (.044, .030, .030), H, ME, D, taper=.8)
    gem(P, at(.080, 0, .024), .018, HOT, CORE); gem(P, at(.080, 0, -.024), .018, HOT, CORE)
    grip(P, -.190, .048, .0180, hexc(0x5a2a22), hexc(0x2a1a1a))
    P.tube([at(-.186), at(-.200), at(-.232), at(-.252)], [.016, .031, .028, .010], 5, H, ME, D, hint=HP, cap1=True, shade=[.8, 1.2, 1.1, 1])
    gem(P, at(-.252), .016, HOT, CORE, ax=HT)
    return P

def morvak():
    P = Part(); D = hexc(0x2f2a33); M = hexc(0x55485a); L = hexc(0x8f8296); G1 = hexc(0x2ff0b0); G2 = hexc(0xc8ffe6); MOSS = hexc(0x3f5a3a)
    # corpo da lamina: curva, com gume serrilhado de espinhos
    cv = lambda s: .030 * math.sin((s - .1) * 3.0) - .055 * max(0, s - .75) ** 1.4 * 3
    st = [(.090, .034, .034, .016), (.16, .050, .046, .018), (.26, .040, .044, .017), (.30, .062, .044, .017), (.42, .046, .046, .016), (.50, .046, .066, .016), (.62, .050, .046, .015), (.68, .076, .046, .015), (.84, .048, .062, .013), (1.02, .040, .036, .011), (1.24, .002, .002, .002)]
    P.blade(GRIP, HD, HT, HP, [(s, l, r, t, cv(s)) for s, l, r, t in st], H, ME, (D, M))
    # nucleo aceso visivel entre as raizes
    k = [.13, .28, .44, .60, .76, .92, 1.05, 1.15]; wd = [.004, .016, .011, .017, .012, .014, .008, .001]
    for a, b, x, y in zip(k, k[1:], wd, wd[1:]):
        stripes(P, [[(a, cv(a) - x), (a, cv(a) + x), (b, cv(b) + y), (b, cv(b) - y)]], .0190, GL, G1)
        stripes(P, [[(a, cv(a) - x * .4), (a, cv(a) + x * .4), (b, cv(b) + y * .4), (b, cv(b) - y * .4)]], .0202, GL, G2)
    # duas raizes trancadas espiralando pela lamina
    for ph, c in ((0, L), (math.pi, M)):
        pts, rad = [], []
        for i in range(9):
            t = i / 8; s = lerp(.05, 1.06, t); a = ph + t * math.pi * 2.5; r = lerp(.050, .022, t)
            pts.append(at(s, cv(s) + math.cos(a) * r, math.sin(a) * lerp(.028, .016, t))); rad.append(lerp(.0155, .004, t) * (1.15 if i % 2 else .9))
        P.tube(pts, rad, 3, H, ME, c, hint=HP, shade=lambda i, j: .85 + .25 * (i % 2))
    # espinhos
    for s, sg, Ln in ((.32, -1, .062), (.52, 1, .060), (.80, -1, .060)): P.spike(at(s - .02, cv(s) + sg * .044), at(s + .050, cv(s) + sg * (.050 + Ln)), .015, 4, H, ME, L, mid=at(s, cv(s) + sg * (.044 + Ln * .6)), hint=HP, tipshade=1.4)
    # guarda: raizes abertas como galhada
    for sg in (1, -1):
        bar(P, [(.055, 0, 0), (.060, sg * .055, .006), (.045, sg * .105, -.004), (.080, sg * .150, .004), (.150, sg * .165, 0)], [.022, .019, .015, .011, .001], M, mat=ME, n=4, shade=[.8, .95, 1.1, 1.3, 1.6])
        bar(P, [(.050, sg * .095, 0), (.005, sg * .130, .008), (-.030, sg * .125, .010)], [.011, .008, .001], L, mat=ME)
    gem(P, at(.066, 0, .016), .020, G1, G2); gem(P, at(.066, 0, -.016), .020, G1, G2)
    grip(P, -.165, .040, .0175, hexc(0x4a3f4c), hexc(0x231f28))
    # pomo: garra de raiz segurando um caroco aceso
    gem(P, at(-.196), .022, G1, G2, ax=HT)
    for i in range(3):
        a = i * math.pi / 1.5 + .4; u = HD * math.cos(a) + HP * math.sin(a); P.spike(at(-.160) + u * .010, at(-.232) + u * .010, .013, 3, H, ME, M, mid=at(-.192) + u * .034, tipshade=1.3)
    return P

def build(): return {'sword_rusty': rusty(), 'sword_iron': iron(), 'axe_bone': axe(), 'sword_knight': sknight(), 'greatsword_ember': ember(), 'blade_morvak': morvak()}
