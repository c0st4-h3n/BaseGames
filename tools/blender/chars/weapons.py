"""Armas presas a hand_r. Quadro local: t = ao longo da lamina, d = gume (dedos), p = espessura; origem no centro da empunhadura."""
from lib import *
from rig import GRIP, HD, HT, HP
from body import *
from chests import face_to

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


STL = hexc(0x6a6d7a); STL_L = hexc(0xb9bcc8)      # aco frio dos gumes
def arcbar(P, c, r, a0, a1, rad, col, n=9, mat=ME, m=4):
    """Arco/aro no plano da lamina; c = (s, d); angulos em graus (0 = para a ponta)."""
    bar(P, [(c[0] + r * math.cos(math.radians(lerp(a0, a1, k / (n - 1)))), c[1] + r * math.sin(math.radians(lerp(a0, a1, k / (n - 1)))), 0) for k in range(n)], rad if isinstance(rad, list) else [rad] * n, col, mat, m)
def ray(P, c, a, r0, r1, wd, col, th=.006, mat=ME):
    """Raio/lamina em losango no plano da arma, a partir do centro c."""
    a = math.radians(a); q = lambda r, s, p=0: at(c[0] + r * math.cos(a) - s * math.sin(a), c[1] + r * math.sin(a) + s * math.cos(a), p); m = lerp(r0, r1, .30)
    for sg in (1, -1):
        Q = Part(); ids = [Q.vert(p, H, z) for p, z in ((q(r0, 0), .8), (q(m, wd), 1), (q(r1, 0), 1.25), (q(m, -wd), 1))]; t = Q.vert(q(m, 0, th * sg), H, 1.05)
        for k in range(4): Q.face([ids[k], ids[(k + 1) % 4], t], mat, col if k % 2 else mul(col, .86))
        P.add(face_to(Q, HP * sg))
def disc(P, c, r, th, col, mat=ME, n=12, w=H):
    for sg in (1, -1):
        Q = Part(); o = [Q.vert(at(c[0] + r * math.cos(2 * math.pi * k / n), c[1] + r * math.sin(2 * math.pi * k / n), sg * th * .6), w) for k in range(n)]; m = Q.vert(at(c[0], c[1], sg * th), w, 1.2)
        for k in range(n): Q.face([o[k], o[(k + 1) % n], m], mat, col)
        P.add(face_to(Q, HP * sg))

def rusty():
    """Espada Lascada: lamina negra mordida, guarda que ja foi dourada, trapo de sangue."""
    P = Part(); E = STL; rng = random.Random(9)
    st = [(.060, .024, .024, .009, 0), (.18, .025, .026, .009, 0), (.205, .011, .026, .008, .001), (.245, .026, .027, .009, .001), (.42, .024, .026, .008, .003), (.455, .025, .010, .008, .001), (.50, .023, .026, .008, .004), (.66, .024, .018, .007, .006), (.70, .012, .018, .007, .008), (.80, .001, .006, .003, .016)]
    P.blade(GRIP, HD, HT, HP, st, H, ME, (BLK_L, E))
    for f in P.f: f[2] = mix(f[2], GOLD_D, max(0, rng.uniform(-.9, .55)))
    bar(P, [(.022, -.098, .004), (.052, -.058, 0), (.055, .0, 0), (.052, .060, 0), (.078, .092, -.004)], [.002, .010, .013, .010, .003], GOLD_D, shade=[1.2, 1, .9, 1.1, 1.4])
    grip(P, -.115, .046, .0145, CLO_L, CLO_D, turns=4)
    P.tube([at(-.108, .008), at(-.145, .030, .010), at(-.215, .038, .016), at(-.290, .030, .012)], [(.010, .003), (.014, .003), (.011, .003), (.001, .001)], 3, H, ME, BLOOD, hint=HP)
    gem(P, at(-.134), .019, GOLD_D, mul(GOLD, .8), mat=ME, ax=HT); return P

def iron():
    """Espada do Vigia: estoque negro muito fino com fio de ouro velho."""
    P = Part()
    P.blade(GRIP, HD, HT, HP, [(.060, .021, .021, .010, 0), (.10, .029, .029, .010, 0), (.16, .023, .023, .010, 0), (.62, .021, .021, .009, 0), (.88, .015, .015, .007, 0), (1.02, .0, .0, .002, 0)], H, ME, (BLK_D, GOLD), b=.72)
    stripes(P, [[(.10, -.003), (.10, .003), (.70, .002), (.70, -.002)]], .0115, ME, GOLD_D)
    for sg in (1, -1): bar(P, [(.052, 0, 0), (.050, sg * .055, 0), (.074, sg * .098, 0), (.125, sg * .108, 0)], [.013, .010, .008, .001], BLK_L, shade=[.9, 1, 1.15, 1.5])
    ray(P, (.052, 0), 90, .0, .040, .012, GOLD, .018); ray(P, (.052, 0), -90, .0, .040, .012, GOLD, .018)
    grip(P, -.135, .044, .0140, CLO_L, CLO_D, turns=4); arcbar(P, (-.166, 0), .022, 0, 360, .0055, GOLD, n=9); return P

def sknight():
    """Lamina do Juramento: folha longa, guarda em halo, votos gravados em ouro aceso."""
    P = Part()
    P.blade(GRIP, HD, HT, HP, [(.050, .018, .018, .011, 0), (.130, .020, .020, .011, 0), (.175, .042, .042, .011, 0), (.26, .031, .031, .011, 0), (.70, .036, .036, .010, 0), (.95, .027, .027, .008, 0), (1.15, .0, .0, .002, 0)], H, ME, (BLK, STL_L))
    stripes(P, [[(.19, -.010), (.19, .010), (.80, .008), (.80, -.008)], [(.80, -.008), (.80, .008), (.88, 0)]], .0122, ME, BLK_D)
    for k, s in enumerate((.22, .315, .41, .505, .60, .695)):
        o = .0040 if k % 2 else -.0040; stripes(P, [[(s, 0), (s + .018, .0068), (s + .062, 0), (s + .018, -.0068)]] if k % 2 == 0 else [[(s, -.002), (s, .002), (s + .06, .002), (s + .06, -.002)], [(s + .020, -.008), (s + .020, .008), (s + .028, .008), (s + .028, -.008)]], .0134, GL, GGOLD)
    arcbar(P, (.095, 0), .052, 0, 360, .0065, GOLD_L, n=15)
    for sg in (1, -1):
        ray(P, (.095, 0), sg * 90, .056, .165, .013, GOLD, .009); ray(P, (.095, 0), sg * 58, .058, .118, .008, GOLD, .006); ray(P, (.095, 0), sg * 122, .058, .118, .008, GOLD, .006)
    P.box(at(.046), HD, HP, HT, (.022, .018, .010), H, ME, BLK_L, taper=.8)
    grip(P, -.150, .040, .0142, CLO_L, CLO_D, turns=5); gem(P, at(-.178), .024, GOLD, GOLD_L, mat=ME, ax=HT); gem(P, at(-.178, 0, .014), .011, GBLOOD, GBLOOD_L); gem(P, at(-.178, 0, -.014), .011, GBLOOD, GBLOOD_L); return P

def ember():
    """Montante do Sol Negro: eclipse na guarda, veio de sangue aceso ate a ponta."""
    P = Part(); c = (.150, 0)
    P.blade(GRIP, HD, HT, HP, [(.235, .040, .040, .015, 0), (.285, .078, .078, .016, 0), (.335, .054, .054, .016, 0), (.80, .064, .064, .015, 0), (1.08, .058, .058, .013, 0), (1.26, .036, .036, .010, 0), (1.44, .0, .0, .002, 0)], H, ME, (BLK, STL), b=.68)
    z = [(.235, 0, .006), (.36, -.013, .010), (.50, .014, .008), (.64, -.012, .011), (.80, .013, .009), (.96, -.011, .010), (1.12, .009, .007), (1.30, 0, .001)]
    th = lambda s, d: lerp(.0180, .0085, max(0, (s - .8) / .5) ** 1.3)
    for (a, x, w), (b, y, v) in zip(z, z[1:]):
        stripes(P, [[(a, x - w), (a, x + w), (b, y + v), (b, y - v)]], th, GL, GBLOOD); stripes(P, [[(a, x - w * .3), (a, x + w * .3), (b, y + v * .3), (b, y - v * .3)]], lambda s, d: th(s, d) + .0012, GL, GBLOOD_L)
    for s, d, L in ((.36, -.018, -.028), (.50, .018, .030), (.64, -.018, -.032), (.80, .018, .032), (.96, -.016, -.028)): stripes(P, [[(s - .008, d), (s + .010, d), (s + .050, d + L)]], lambda s, d: th(s, d) - .0006, GL, GBLOOD)
    # sol negro
    disc(P, c, .066, .024, BLK_D, n=14); arcbar(P, c, .072, 0, 360, .0100, GOLD_L, n=17)
    for k in range(1, 16):
        a = 360 * k / 16; big = k % 2 == 0
        if a in (180,): continue
        ray(P, c, a, .080, (.205 if a in (90, 270) else .150 if big else .118) if 30 < a < 330 else .10, .014 if big else .009, GOLD, .008)
    for sg in (1, -1): stripes(P, [[(.150 - .036, 0), (.150, .011), (.150 + .036, 0), (.150, -.011)]], .0265, GL, GBLOOD)
    P.box(at(.062), HD, HP, HT, (.020, .018, .020), H, ME, BLK_L, taper=1.2)
    grip(P, -.200, .046, .0155, mul(BLOOD, .8), CLO_D, turns=6); P.tube([at(-.198), at(-.210), at(-.262)], [.013, .024, .002], 6, H, ME, GOLD, hint=HP, shade=[.8, 1.1, 1.3]); return P

def morvak():
    """Cinzalamina: osso do colosso com o buraco perfeito, coracao de sangue suspenso, dedos por guarda."""
    P = Part(); S0 = hexc(0x3b3a42); S1 = hexc(0x65636e); c = (.330, 0); r = .074; n = 20
    def Ro(a):   # contorno externo do anel de pedra
        k = math.cos(a); return .112 + .030 * max(0, k) ** 2 + .020 * max(0, -k) ** 2 + (.012 if round(a / (2 * math.pi / n)) % 3 == 0 else 0)
    R = []
    for k in range(n + 1):
        a = 2 * math.pi * (k % n) / n; q = lambda rr, p: at(c[0] + rr * math.cos(a), c[1] + rr * math.sin(a), p); R0 = Ro(a); m = lerp(r, R0, .45)
        R.append([q(r, .010), q(m, .020), q(R0, 0), q(m, -.020), q(r, -.010)])
    Q = Part(); Q.loft(R, H, ME, lambda i, j: GOLD_L if j == 4 else S1 if j in (1, 2) else S0, flip=False)
    f = Q.f[0][0]; p = [Q.v[i][0] for i in f]; o = R[0]
    if (p[1] - p[0]).cross(p[2] - p[1]).dot(sum(p, V()) / 4 - at(c[0] + .5 * (r + Ro(.1)), .02)) < 0:
        for f in Q.f: f[0] = f[0][::-1]
    P.add(Q)
    # lamina: laje negra assimetrica, mordida
    P.blade(GRIP, HD, HT, HP, [(.440, .070, .070, .018, 0), (.56, .058, .066, .018, .002), (.60, .058, .046, .017, .002), (.66, .056, .068, .017, .004), (.86, .052, .064, .016, .008), (.90, .036, .064, .015, .008), (.97, .050, .060, .015, .010), (1.20, .044, .044, .012, .016), (1.46, .0, .006, .002, .046)], H, ME, (S0, S1))
    k = [(.450, 0, .004), (.56, .010, .008), (.70, -.008, .006), (.84, .012, .008), (.98, .002, .005), (1.14, .016, .005), (1.32, .026, .001)]; th = lambda s, d: lerp(.0205, .0100, max(0, (s - .85) / .5))
    for (a, x, w), (b, y, v) in zip(k, k[1:]): stripes(P, [[(a, x - w), (a, x + w), (b, y + v), (b, y - v)]], th, GL, GGOLD if a > .9 else GBLOOD)
    for s, d, L in ((.56, .016, .034), (.70, -.014, -.034), (.84, .018, .034)): stripes(P, [[(s - .008, d), (s + .010, d), (s + .055, d + L)]], lambda s, d: th(s, d) - .0015, GL, GBLOOD)
    # coracao suspenso no vazio
    h = at(c[0] - .004, 0); u, v = HT, HD
    P.loft([[h - u * .036] * 6, ring(h - u * .008, v, HP, .023, .017, 6), ring(h + u * .014, v, HP, .021, .015, 6), [h + u * .024] * 6], H, GL, lambda i, j: GBLOOD if (i + j) % 2 else GBLOOD_L)
    for a in (35, 145, 215, 325): bar(P, [(c[0] + .024 * math.cos(math.radians(a)), .024 * math.sin(math.radians(a)), 0), (c[0] + .066 * math.cos(math.radians(a)), .066 * math.sin(math.radians(a)), 0)], [.0022, .0022], GOLD, n=3)
    # dedos do colosso agarrando o anel
    for sg in (1, -1):
        for d0, d1, s1, L in ((.030, .100, .235, .118), (.012, .050, .185, .062)):
            bar(P, [(.060, sg * d0 * .5, 0), (.115, sg * d1 * .85, .012), (s1 - .03, sg * (d1 + .030), .026), (s1 + .035, sg * (L + .008), .024), (s1 + .085, sg * (L - .018), .022)] if d0 > .02 else [(.070, sg * d0, .012), (.130, sg * d1 * .7, .026), (s1, sg * d1, .034), (s1 + .055, sg * d1 * .9, .026)], [.018, .015, .0165, .012, .002] if d0 > .02 else [.014, .012, .013, .002], S1, n=5, shade=[.8, 1, 1.1, 1.1, 1.35][:5 if d0 > .02 else 4])
    P.box(at(.062), HD, HP, HT, (.034, .024, .026), H, ME, S0, taper=.8); arcbar(P, (.044, 0), .001, 0, 1, .030, GOLD, n=2)
    grip(P, -.190, .040, .0160, CLO_L, CLO_D, turns=6)
    for i in range(3):
        a = i * math.pi / 1.5 + .4; u = HD * math.cos(a) + HP * math.sin(a); P.spike(at(-.180) + u * .008, at(-.262) + u * .008, .011, 4, H, ME, S1, mid=at(-.215) + u * .030, tipshade=1.3)
    gem(P, at(-.220), .017, GBLOOD, GBLOOD_L, ax=HT); return P

def build(): return {'sword_rusty': rusty(), 'sword_iron': iron(), 'sword_knight': sknight(), 'greatsword_ember': ember(), 'blade_morvak': morvak()}
