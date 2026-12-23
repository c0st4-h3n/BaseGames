"""Cabecas do Cavaleiro Oco: capuz do penitente, elmo sem rosto, coroa do vigia (halo de laminas flutuando atras)."""
from lib import *
from body import *
from chests import leaf, face_to, sun, tw, smooth01

X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1)); H = W('head'); N = 14

def leather():
    P = Part(); O = V((0, -.012, 1.515))
    # capuz: arcos em leque, borda do rosto em ogiva, interior vazio e negro
    def arc(th, rho, hw, n=11, pk=0, dz=0):
        r = math.radians(th); u = V((0, math.sin(r), math.cos(r))); out = []
        for k in range(n):
            a = math.pi * k / (n - 1); c, s = math.cos(a), math.sin(a)
            out.append(O + X * math.copysign(abs(c) ** .70, c) * hw * (1 - .20 * (1 - s) ** 2) + u * (abs(s) ** .72 * rho + (pk if k == n // 2 else 0)) + Z * dz * (1 - s))
        return out
    R = [arc(27, .285, .092, pk=.040), arc(23, .312, .108, pk=.050), arc(2, .325, .120, pk=.036), arc(-24, .312, .118, pk=.030), arc(-52, .255, .106, pk=.03), arc(-84, .175, .086)]
    w = lambda p, *_: wmix(H, W(neck=.5, chest=.5), max(0, min(1, (1.55 - p.z) / .07)) * .5)
    c = V((0, -.02, 1.62))
    def out(Q, s=1):
        for f in Q.f:
            p = [Q.v[i][0] for i in f[0]]; n = (p[1] - p[0]).cross(p[2] - p[1])
            if n.dot(sum(p, V()) / len(p) - c) * s < 0: f[0] = f[0][::-1]
        return Q
    Q = Part(); Q.loft(R, w, lambda i, j: ME if i == 0 else VC, lambda i, j: GOLD if i == 0 else CLO, closed=False, shade=lambda i, j: [.9, 1.15, 1.05, .95, .85, .7][i] * (1.10 if j == 5 else .92 if j % 2 else 1)); P.add(out(Q))
    I = Part(); I.loft([R[0], arc(6, .268, .098, pk=.02), arc(-40, .24, .09)], w, VC, mul(CLO_D, .62), closed=False, shade=[1, .7, .5]); P.add(out(I, -1))
    # rosto: veu negro liso, com uma lagrima de ouro
    F = Part(); F.loft([[hp(lv, j, o) for j in (8, 9, 10, 11, 0, 1, 2, 3, 4)] for lv, o in ((9, .018), (7.6, .022), (6.0, .024), (4.6, .026), (3.4, .026), (2.2, .024), (.9, .020))] + [[V((x * .012, .118 - abs(x) * .012, 1.452)) for x in range(-4, 5)]], H, VC, mul(CLO_D, .85), closed=False, smooth=True, shade=[.7, .9, 1.0, 1.0, 1.0, 1.0, 1.0, 1.15]); P.add(face_to(F, Y))
    leaf(P, hp(6.2, 0, .028), hp(2.6, 0, .030), Y, .0085, H, GOLD, None, back=False, prof=((0, 0), (.7, .8), (.86, 1), (1, .1)))
    # ponta caida
    P.spike(V((0, -.105, 1.775)), V((.030, -.300, 1.545)), .070, 5, H, VC, CLO, mid=V((.006, -.225, 1.735)), hint=Z)
    # murca em pontas com barra de ouro
    nn = 12; q = lambda z, rx, ry, y, pt=0: [p - Z * pt * (1 if j % 2 else 0) - Z * (.09 * pt / .03 if p.y > .07 and abs(p.x) < .06 else 0) * (pt > 0) for j, p in enumerate(ring(V((0, y, z)), X, Y, rx, ry, nn, 2.1, math.pi / nn))]
    P.loft([q(1.530, .090, .086, -.010), q(1.485, .132, .116, -.012), q(1.424, .206, .160, -.014, .03), q(1.410, .212, .164, -.014, .03), q(1.42, .19, .135, -.012, .03)], lambda p, i, j: [W(head=.35, neck=.4, chest=.25), W(neck=.2, chest=.8)][i] if i < 2 else tw(p), lambda i, j: ME if i == 2 else VC, lambda i, j: (CLO, CLO, GOLD, CLO_D)[i], shade=lambda i, j: [.7, 1, 1.08, 1.1, .5][i] * (1.06 if j % 2 else .90))
    # espinhos na testa: coroa torta
    S = Part()
    for x, z, L in ((.022, 1.838, .050), (.055, 1.810, .064), (.080, 1.760, .046)): p = V((x, .122 - x * .5, z)); S.spike(p, p + V((x * 1.1, .030, .060)).normalized() * L, .007, 4, H, ME, GOLD)
    P.add(S.both()); return P

def egg(kf=.022, k=1.0, top=1.850):
    """Superficie do elmo sem rosto: ovo ogival com quilha suave."""
    prof = [(1.490, .046, .052, .030), (1.512, .064, .074, .034), (1.560, .084, .101, .026), (1.620, .097, .116, .014), (1.680, .103, .122, .008), (1.740, .099, .117, .004), (1.790, .080, .095, .000), (1.828, .048, .058, 0)]
    f = lambda q: lambda j, x, y: (x, y + (q * max(0, 1 - abs(x) / .06) if y > .02 else 0))
    return [ring(V((0, -.004, z)), X, Y, rx * k, ry * k, N, 2.12, math.pi / 2, fn=f(kk * kf / .022)) for z, rx, ry, kk in prof] + [[V((0, -.012, top))] * N]
def ngrd(P, col=BLK, rim=GOLD, e=0):
    """Cobre-nuca em laminas."""
    for i in range(3):
        z = 1.600 - i * .046; ang = [math.radians(x) for x in (100, 130, 160, 200, 230, 260)]; r = .088 + i * .013 + e; k = wmix(H, W('neck'), i * .35)
        a = lambda dz, x: [V((math.sin(t) * (r + x), -.010 + math.cos(t) * (r + x + .014), z + dz - (.018 if abs(t - math.pi) < .5 else 0))) for t in ang]
        Q = Part(); Q.loft([a(.020, -.006), a(-.036, .012), a(-.046, .013)], k, ME, lambda r_, j: rim if r_ else col, closed=False, shade=[.75, 1.05, 1.1])
        for f in Q.f:
            p = [Q.v[x][0] for x in f[0]]; n = (p[1] - p[0]).cross(p[2] - p[1]); m = sum(p, V()) / len(p) - V((0, -.01, z)); m.z = 0
            if n.dot(m) < 0: f[0] = f[0][::-1]
        P.add(Q)

def iron():
    P = Part(); R = egg()
    P.loft(R, H, ME, BLK, smooth=True, cap0=True, shade=[.7, .85, 1.0, 1.1, 1.2, 1.25, 1.3, 1.4, 1.5])
    T = BVHTree.FromPolygons(*P.bvh())
    def on(x, z, o=0): h = T.ray_cast(V((x, 1, z)), Y * -1); return (h[0] if h[0] else V((x, .05, z))) + Y * o
    # uma costura de ouro, fina e torta, do alto ao queixo
    pts = [(.0, 1.812), (.004, 1.75), (.0, 1.69), (-.007, 1.655), (.002, 1.62), (0, 1.56), (0, 1.505)]; Q = Part()
    Q.loft([[on(x - .0035, z, .0005), on(x, z, .005), on(x + .0035, z, .0005)] for x, z in pts], H, ME, GOLD_L, closed=False); P.add(face_to(Q, Y))
    # aro alto atras da testa: diadema partido
    for s in (-1, 1):
        A = [math.radians(a) for a in (24, 60, 95, 130, 168)]; e = lambda t, dz, o: V((s * math.sin(t) * (.103 + o), -.004 + math.cos(t) * (.122 + o), 1.735 + dz + .035 * (1 - math.cos(t)) * .5))
        Q = Part(); Q.loft([[e(t, -.009, .0), e(t, 0, .009), e(t, .009, -.001)] for t in A], H, ME, GOLD, closed=False)
        for f in Q.f:
            p = [Q.v[x][0] for x in f[0]]; n = (p[1] - p[0]).cross(p[2] - p[1]); m = sum(p, V()) / len(p) - V((0, 0, 1.74)); m.z = 0
            if n.dot(m) < 0: f[0] = f[0][::-1]
        P.add(Q)
    leaf(P, V((0, -.128, 1.74)), V((0, -.200, 1.925)), V((0, -.9, .3)), .030, H, BLK, GOLD, h=.3)
    S = Part(); leaf(S, V((.086, -.010, 1.600)), V((.112, .030, 1.475)), V((1, .1, .1)), .040, H, BLK_L, GOLD, h=.2); leaf(S, V((.090, -.060, 1.75)), V((.135, -.150, 1.875)), V((.8, -.5, .3)), .024, H, BLK, GOLD, h=.3); P.add(S.both())
    ngrd(P); return P

def knight():
    P = Part(); R = egg(kf=.034)
    P.loft(R, H, ME, BLK, smooth=True, cap0=True, shade=[.7, .85, 1.0, 1.05, 1.1, 1.15, 1.2, 1.3, 1.4])
    T = BVHTree.FromPolygons(*P.bvh())
    def on(x, z, o=0): h = T.ray_cast(V((x, 1, z)), Y * -1); return (h[0] if h[0] else V((x, .05, z))) + Y * o
    def line(pts, wd, col, mat=ME, h=.005):
        Q = Part(); m = len(pts) - 1; Q.loft([[on(x - wd * k, z, .0008), on(x, z, h), on(x + wd * k, z, .0008)] for (x, z), k in zip(pts, [.3] + [1] * (m - 1) + [.1])], H, mat, col, closed=False); P.add(face_to(Q, Y))
    line([(0, 1.80), (0, 1.72), (0, 1.62), (0, 1.505)], .006, GOLD_L, h=.010)
    for s in (-1, 1):   # filigrana: arcos que sugerem orbitas onde nao ha olhos
        line([(s * .010, 1.672), (s * .036, 1.700), (s * .066, 1.692), (s * .085, 1.655)], .0045, GOLD); line([(s * .012, 1.560), (s * .040, 1.585), (s * .068, 1.622), (s * .082, 1.648)], .0038, GOLD)
    line([(.040, 1.690), (.041, 1.640), (.036, 1.590), (.034, 1.545)], .0058, GBLOOD, GL, h=.007)   # uma so lagrima de sangue
    # coroa rente a testa
    S = Part()
    for t, L in ((14, .085), (42, .066), (72, .054), (104, .046)):
        r = math.radians(t); o = V((math.sin(r) * .102, math.cos(r) * .120, 0)); a = o + Z * 1.752; leaf(S, a - Z * .016, a + V((o.x * .22, o.y * .22, L)), o, .017, H, GOLD, None, h=.35, prof=((0, .8), (.25, 1), (1, 0)), back=False)
    leaf(S, V((.084, -.004, 1.590)), V((.120, .050, 1.462)), V((1, .1, .1)), .042, H, BLK, GOLD, h=.2); P.add(S.both())
    ngrd(P)
    # halo de laminas: flutua atras da cabeca, sem tocar o elmo
    C = V((0, -.205, 1.735)); ax = V((0, 1, .12)).normalized(); up = V((0, -.12, 1)).normalized(); K = lambda a, r, y=0: C + X * math.sin(a) * r + up * math.cos(a) * r + ax * y
    n = 16; A = [2 * math.pi * k / n for k in range(n + 1)]
    B = Part(); B.loft([[K(a, .150), K(a, .160, .007), K(a, .170), K(a, .160, -.007)] for a in A], H, lambda i, j: GL if j in (0, 3) else ME, lambda i, j: GGOLD if j in (0, 3) else GOLD, smooth=False, flip=False)
    f = B.f[0][0]; p = [B.v[i][0] for i in f]; m = (p[1] - p[0]).cross(p[2] - p[1])
    if m.dot(sum(p, V()) / 4 - K((A[0] + A[1]) / 2, .160)) < 0:
        for f in B.f: f[0] = f[0][::-1]
    P.add(B)
    for k in range(13):
        d = (k - 6) * 22; a = math.radians(d); L = lerp(.215, .075, (abs(d) / 132) ** .85) * (1 if k % 2 == 0 else .62); D = X * math.sin(a) + up * math.cos(a); s = D.cross(ax); wd = .016 if k % 2 == 0 else .011
        r0, r1 = .184, .184 + L; Q = Part(); q = [C + D * r0, C + D * (r0 + L * .26) + s * wd, C + D * r1, C + D * (r0 + L * .26) - s * wd]; mid = C + D * (r0 + L * .28)
        ids = [Q.vert(x, H, z) for x, z in zip(q, (.8, 1, 1.25, 1))]; fr, bk = Q.vert(mid + ax * .007, H, 1.1), Q.vert(mid - ax * .007, H, 1.0)
        for t in range(4): Q.face([ids[t], ids[(t + 1) % 4], fr], ME, GOLD_L if t < 2 else GOLD); Q.face([ids[(t + 1) % 4], ids[t], bk], ME, GOLD if t < 2 else GOLD_L)
        nr = [i for i, f in enumerate(Q.f)]
        for i, f in enumerate(Q.f):
            pp = [Q.v[x][0] for x in f[0]]; g_ = (pp[1] - pp[0]).cross(pp[2] - pp[1]).dot(ax)
            if (g_ < 0) == (i % 2 == 0): f[0] = f[0][::-1]
        P.add(Q)
    return P

def build(): return {'helm_leather': leather(), 'helm_iron': iron(), 'helm_knight': knight()}
