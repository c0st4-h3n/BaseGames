"""Arauto do Eclipse: 5 cajados, 3 cabecas, 3 mantos."""
from gl import *

# ================================================================================================ mantos
def shell(rows, cols, folds, dz=None, out=None):
    """rows: (z, y, rx, ry, prega). cols: graus (0 = frente). folds: deslocamento relativo por coluna. dz(i, j), out(i, j): ajustes."""
    return [[ell(a, rx + f * folds[j] + (out(i, j) if out else 0), ry + f * folds[j] + (out(i, j) if out else 0), y, z + (dz(i, j) if dz else 0)) for j, a in enumerate(cols)] for i, (z, y, rx, ry, f) in enumerate(rows)]
def wrobe(p, i=0, j=0):
    if p.z > 1.465 and abs(p.x) < .115: t = s01((p.z - 1.46) / .06) * .6; return wmix(W('chest'), W('neck'), t)
    return rw(p)
def body_shell(P, R, matcol, shade, lin, linrows=2, smooth=True, motifs=()):
    """motifs: (i, j, v, du, dv, du2, dv2, cor1, cor2) = losango duplo (ouro + brilho) recortado NA malha da celula; deforma com o pano sem atravessar."""
    sk = {(m[0], m[1]) for m in motifs}
    Q = Part(); Q.loft(R, wrobe, lambda i, j: matcol(i, j)[0], lambda i, j: matcol(i, j)[1], smooth=smooth, shade=shade, skip=lambda i, j: (i, j) in sk); P.add(orient(Q, radial((0, 0, 0))))
    B = Part(); B.loft(R[-1 - linrows:], wrobe, lin[0], lin[1], smooth=smooth, shade=lambda i, j: .45 + .3 * i / linrows); P.add(flipped(orient(B, radial((0, 0, 0)))))
    for i, j, vc, du, dv, du2, dv2, c1, c2 in motifs:
        k = (j + 1) % len(R[0]); A, B_, C, D = R[i][j], R[i][k], R[i + 1][k], R[i + 1][j]; H = ((A - D).length + (B_ - C).length) / 2; w4 = [wrobe(x) for x in (A, B_, C, D)]; Q = Part()
        def pt(u, v, sh=1.0):   # u, v em 0..1; peso bilinear igual ao da celula
            x = A.lerp(B_, u).lerp(D.lerp(C, u), v); return Q.vert(x, top4(wmix(wmix(w4[0], w4[1], u), wmix(w4[3], w4[2], u), v)), sh)
        o = [pt(0, 0, shade(i, j)), pt(1, 0, shade(i, k)), pt(1, 1, shade(i + 1, k)), pt(0, 1, shade(i + 1, j))]; m, c = matcol(i, j)
        dm = lambda a, b, sh: [pt(.5, vc - b / H, sh * 1.1), pt(.5 + a / 2, vc, sh), pt(.5, vc + b / H, sh * .85), pt(.5 - a / 2, vc, sh)]
        d1 = dm(du, dv, 1.0); d1b = dm(du, dv, 1.0); d2 = dm(du2, dv2, 1); d2b = dm(du2, dv2, .9)
        for x in range(4): y = (x + 1) % 4; Q.face([o[x], o[y], d1[x]], m, c); Q.face([o[y], d1[y], d1[x]], m, c); Q.face([d1b[x], d1b[y], d2b[y], d2b[x]], ME, c1)
        Q.face(d2, GL, c2, False, False); P.add(orient(Q, radial((0, 0, 0))))

def novice():
    P = Part(); rng = random.Random(12); n = 16; cols = [i * 22.5 + 11.25 for i in range(n)]; folds = [1 if j % 2 else -1 for j in range(n)]
    rows = [(1.505, -.012, .068, .066, 0), (1.470, -.012, .086, .080, 0), (1.440, -.010, .162, .100, 0), (1.360, 0, .184, .120, 0), (1.230, .005, .160, .116, .002), (1.085, 0, .128, .102, .003),
            (.950, .002, .180, .143, .007), (.780, .004, .206, .182, .012), (.590, .014, .238, .236, .013), (.340, -.005, .246, .230, .026), (.170, -.016, .270, .258, .034)]
    hem = [rng.uniform(-.03, .05) + (.10 if j % 3 == 1 else -.045 if j % 3 == 0 else -.01) for j in range(n)]
    R = shell(rows, cols, folds, dz=lambda i, j: hem[j] if i == 10 else hem[j] * .35 if i == 9 else 0)
    ash = mix(K3, BO, .30)
    def mc(i, j):
        if i == 0: return VC, K2
        if i == 9: return VC, (mix(K1, BLD, .35) if j % 4 == 1 else K1)
        return VC, K2 if (j * 7 + i) % 11 else mix(K2, K3, .5)
    body_shell(P, R, mc, lambda i, j: (.95, .8, 1.0, 1.05, 1.0, .85, 1.0, 1.0, .95, .85, 1.35)[i] * (1.14 if j % 2 else .78), (VC, K1)); T = tree(P)
    # traspasse em V: lapelas com forro de sangue (tingivel)
    strap(P, T, [(38, 1.455), (24, 1.36), (4, 1.24), (-18, 1.12)], .030, K1, off=.004, th=.006); strap(P, T, [(-38, 1.455), (-24, 1.36), (-4, 1.24), (18, 1.12)], .030, K1, off=.010, th=.006)
    strap(P, T, [(-29, 1.462), (-15, 1.36), (6, 1.24), (28, 1.125)], .010, BL, mat=PR, off=.012, th=.006)
    # faixa de pano (tingivel) e corda de osso com pontas
    Q = Part(); q = lambda z, e: [ell(a, .137 + e, .109 + e, 0, z) for a in cols[::2]]
    Q.loft([q(1.135, .0), q(1.120, .012), q(1.050, .014), q(1.036, .004)], tw, PR, hexc(0xc4bcb8), smooth=True, shade=lambda i, j: (.7, 1.05, .8)[min(i, 2)] * (1 if j % 2 else .85)); P.add(Q)
    Q = Part(); q = lambda z, e: [ell(a, .150 + e, .122 + e, 0, z - .018 * math.cos(math.radians(a - 25))) for a in cols[1::2]]
    Q.loft([q(1.098, -.004), q(1.085, .008), q(1.072, -.004)], tw, VC, lambda i, j: BO if (i + j) % 2 else BOD); P.add(Q)
    for x, L, k in ((.052, .34, 0), (.078, .25, 1)):
        pts = [(x - .004, .126, 1.07), (x + .012, .168, 1.07 - L * .5), (x + .010, .190 + .010 * k, 1.07 - L)]; P.tube(pts, [.0075, .0065, .012], 3, [T.w(V(q)) for q in pts], VC, BO, cap1=True)
    P.box((.060, .130, 1.070), X, Z, Y, (.018, .020, .012), tw(V((0, 0, 1.06))), VC, BO, taper=.7, bottom=False)
    # pingente: sol negro de osso
    c = surf(T, 0, 1.265, .020); band(P, c, X, Z, .020, .036, .005, 0, 360, 8, W('chest'), VC, BO, closed=True)
    # sol negro mal pintado nas costas
    A = [math.radians(20 + 36 * k) for k in range(9)]; k_ = lambda a, r: (math.sin(a) * r * .9, 1.255 + math.cos(a) * r); decal(P, T, [[k_(a, .036), k_(a + .63, .038), k_(a + .63, .052), k_(a, .050)] for a in A], VC, mix(BOD, K3, .25), .006, sg=-1)
    # remendo e queimado
    decal(P, T, [[(-.13, .70), (-.075, .69), (-.080, .60), (-.125, .615)]], VC, K3, off=.006, w=rw); decal(P, T, [[(.085, .43), (.13, .46), (.14, .37), (.10, .33)]], VC, mix(K1, BLD, .5), off=.006, w=rw)
    # mangas
    S = Part(); sleeve(S, [(-.12, .064), (.06, .068), (.45, .073), (1.0, .070), (1.5, .084), (2.02, .098)], VC, lambda i, j: K2 if i < 4 else (K1 if j % 2 else K2), BLD, .15, .10)
    P.add(S.both()); return P

def cult():
    P = Part(); half = [9.5, 13, 42, 72, 104, 138, 163, 167]; cols = mirror_cols(half, False); n = len(cols); fv = {9.5: .2, 13: .2, 42: .9, 72: -.9, 104: 1, 138: -.9, 163: .1, 167: .1}; folds = [fv[abs(a)] for a in cols]
    rows = [(1.528, -.014, .070, .070, 0), (1.470, -.012, .084, .080, 0), (1.440, -.010, .164, .102, 0), (1.310, .002, .180, .124, 0), (1.140, .002, .134, .106, 0), (1.050, 0, .136, .108, 0),
            (.930, .002, .184, .148, .006), (.640, .010, .224, .212, .013), (.400, -.002, .250, .230, .024), (.205, -.014, .284, .266, .034), (.150, -.017, .293, .277, .036), (.100, -.020, .302, .287, .038)]
    R = shell(rows, cols, folds); pan = lambda j: -10 < cols[j] < 9 or cols[j] == 167; trim = lambda j: cols[j] in (-13, 9.5, 163, -167)
    def mc(i, j):
        if i == 4: return PR, hexc(0xb8aca8)              # faixa
        if i == 0: return (ME, GO) if trim(j) else (VC, K1)
        if i == 10: return VC, BLD
        if i == 9: return ME, (GO if not pan(j) else GOL)
        if trim(j): return ME, GO
        if pan(j): return (VC, K0)
        return VC, K2 if j % 2 else K1
    body_shell(P, R, mc, lambda i, j: (1.1, .85, 1, 1.02, .8, .85, 1.0, 1.0, .95, .95, 1.1, .9)[i] * (1.0 if abs(cols[j]) < 14 or abs(cols[j]) > 160 else 1.14 if folds[j] > 0 else .80), (VC, BLD), motifs=[(7, cols.index(-9.5), .5, .80, .034, .27, .029, GO, GG), (8, cols.index(-9.5), .5, .80, .040, .28, .034, GO, GG), (7, n - 1, .45, .80, .046, .28, .040, GO, GG)]); T = tree(P)
    eye(P, T, 0, 1.262, .034)
    # murca pontuda com friso
    mc_ = [i * 30 + 15 for i in range(12)]; pt = lambda j: .050 if j % 2 else -.012
    def mw(p, *_):
        t = s01((abs(p.x) - .12) / .14); s = '_r' if p.x > 0 else '_l'; return top4({'chest': 1 - t, 'shoulder' + s: t * .62, 'upper_arm' + s: t * .38})
    M = [[ell(a, rx, ry, -.010, z + up * abs(math.sin(math.radians(a))) - (pt(j) if i > 0 else 0) * k) for j, a in enumerate(mc_)] for i, (z, rx, ry, k, up) in enumerate(((1.490, .086, .084, 0, 0), (1.432, .226, .134, .1, .058), (1.340, .288, .170, 1.0, .034), (1.324, .292, .174, 1.0, .034)))]
    sheet(P, M, mw, lambda i, j: ME if i == 2 else VC, lambda i, j: GO if i == 2 else K3, radial((0, 0, 1.2), (1, 1, 1)), closed=True, shade=lambda i, j: (.8, 1.0, .95, 1.1)[i] * (1.08 if j % 2 else .84), back=BLD, backmat=VC, backfrom=1)
    # broche de olho e correntes
    gemstone(P, (0, .134, 1.385), (0, 1, .35), .017, W('chest'))
    # no e pontas da faixa
    for x, L, y in ((.080, .52, .010), (.112, .40, 0)):
        zz = (1.075, 1.075 - L * .5, 1.075 - L); C = [surf(T, math.degrees(math.atan2(x, .12 + (1.075 - z) * .10)), z, .019 + y) for z in zz]
        sheet(P, [[c - X * (.020 + .008 * i) + Z * (0 if i < 2 else .03), c + X * (.020 + .008 * i)] for i, c in enumerate(C)], lambda p, i, j: T.w(C[i]), PR, hexc(0xb8aca8), lambda p: Y, shade=[.8, 1.05, 1.1])
    P.box(surf(T, 32, 1.085, .008), X - Y * .6, Z, Y + X * .6, (.024, .028, .016), tw(V((0, 0, 1.08))), PR, hexc(0xc8bcb8), taper=.6, bottom=False)
    S = Part(); sleeve(S, [(-.12, .064), (.06, .068), (.45, .072), (1.0, .070), (1.5, .092), (1.95, .116), (2.06, .121)], lambda i, j: ME if i == 5 else VC, lambda i, j: GO if i == 5 else (K2 if j % 2 else K1), BL, .22, .13, linmat=PR, lin=[3, 5, 6])
    P.add(S.both()); return P

def gold():
    P = Part(); half = [9, 12.5, 31, 34.5, 66, 100, 134, 160, 164]; cols = mirror_cols(half, False); fv = {9: .2, 12.5: .2, 31: .5, 34.5: .8, 66: .3, 100: -.9, 134: 1, 160: .1, 164: .1}; folds = [fv[abs(a)] for a in cols]; n = len(cols)
    rows = [(1.505, -.012, .070, .068, 0), (1.442, -.010, .160, .102, 0), (1.310, .002, .182, .126, 0), (1.125, .002, .134, .108, 0), (1.050, 0, .138, .111, 0),
            (.920, .002, .190, .154, .006), (.630, .008, .232, .218, .014), (.385, -.018, .268, .252, .028), (.165, -.050, .322, .322, .042), (.095, -.062, .342, .350, .046), (.060, -.066, .350, .360, .048)]
    train = lambda i, j: (max(0, abs(cols[j]) - 95) / 85) * (0, .015, .05, .08, .09)[max(0, i - 6)]
    R = shell(rows, cols, folds, out=train); pan = lambda j: cols[j] == -9; trim = lambda j: cols[j] in (-12.5, 9, -34.5, 31, 160, -164); stole = lambda j: cols[j] in (12.5, -31, 164)
    def mc(i, j):
        if i == 3: return ME, GO if j % 2 else GOL
        if i == 8: return ME, (GO if (j % 2 or pan(j)) else GOL)
        if i == 9: return VC, BL
        if trim(j): return ME, GO
        if pan(j): return VC, K0
        if stole(j): return PR, hexc(0xd8ccc8)
        return VC, K1 if j % 2 else K2
    body_shell(P, R, mc, lambda i, j: (.9, 1, 1.02, .85, .95, 1.0, 1.0, .95, 1.0, 1.05, .8)[i] * (1.0 if abs(cols[j]) < 36 or abs(cols[j]) > 155 else 1.16 if folds[j] > 0 else .80), (VC, BLD), linrows=1, motifs=[(6, cols.index(-9), .5, .55, .066, .30, .038, GOL, GG), (7, cols.index(-9), .45, .58, .078, .32, .046, GOL, GG), (6, n - 1, .5, .62, .100, .30, .052, GOL, GG)]); T = tree(P)
    # agulhas goticas de ouro subindo da barra (fora do painel central)
    for j in range(n):
        k = (j + 1) % n
        if abs(cols[j]) < 34 and abs(cols[k]) < 35 or abs(cols[j]) >= 160 and abs(cols[k]) >= 160: continue
        a, b, c, d = R[8][j], R[8][k], R[7][k], R[7][j]; m = (a + b) / 2 - V((0, -.02, 0)); m.z = 0; o = m.normalized() * .013; tp = ((a + b) / 2).lerp((c + d) / 2, .97 if j % 2 else .60); mid = (c + d) / 2
        q = [a.lerp(b, .12) + o, a.lerp(b, .88) + o, tp + o]; Q = Part(); Q.face([Q.vert(x, T.w(x), sh) for x, sh in zip(q, (.8, .8, 1.25))], ME, GO, False); P.add(orient(Q, lambda p, o=o: o))
    # sol negro no peito: aro de ouro, coroa acesa, raios
    c = surf(T, 0, 1.262, .014); w = W('chest'); C = lambda r, h: [c + X * math.sin(a) * r + Z * math.cos(a) * r + Y * h for a in [math.pi * 2 * k / 8 for k in range(8)]]
    Q = Part(); Q.loft([C(.060, -.014), C(.055, .006), C(.045, .006)], w, ME, GOL, shade=[.7, 1.1, .9]); Q.loft([C(.045, .006), C(.036, .003)], w, GL, GG, ao=False); Q.face([Q.vert(q, w) for q in C(.036, .003)], VC, VOID); P.add(orient(Q, lambda p: Y + (p - c) * 4))
    for k in range(1, 8, 2):
        a = math.radians(k * 45 + 22.5); d = X * math.sin(a) + Z * math.cos(a); s = d.cross(Y); L = .046 if k % 2 else .028; Q = Part()
        Q.face([Q.vert(q, w, m) for q, m in ((c + d * .056 - s * .010, .9), (c + d * .056 + s * .010, .9), (c + d * (.056 + L) + Y * .006, 1.2))], ME, GOL); P.add(orient(Q, lambda p: Y))
    # murca de laminas de ouro (raios)
    ang = [i * 22.5 for i in range(16)]
    def mw(p, *_):
        t = s01((abs(p.x) - .12) / .14); s = '_r' if p.x > 0 else '_l'; return top4({'chest': 1 - t, 'shoulder' + s: t * .62, 'upper_arm' + s: t * .38})
    L = lambda j: 1 if j % 2 == 0 else 0
    M = [[ell(a, rx + e * L(j), ry + e * .6 * L(j), -.010, z + up * abs(math.sin(math.radians(a))) - d * L(j) + u * (1 - L(j))) for j, a in enumerate(ang)] for (z, rx, ry, e, d, u, up) in ((1.484, .092, .088, 0, 0, 0, 0), (1.434, .220, .134, .010, 0, .004, .056), (1.372, .268, .160, .030, .075, .014, .040))]
    sheet(P, M, mw, lambda i, j: ME, lambda i, j: (GO if j % 2 else GOL) if i else K3, radial((0, 0, 1.2), (1, 1, 1)), closed=True, smooth=False, shade=lambda i, j: (.75, 1.0, 1.12 if L(j) else .7)[i], back=BLD, backmat=VC, backfrom=1)
    # gola alta em leque atras da cabeca, forro de sangue, fio de ouro
    A = [60, 90, 122, 152, 180, 208, 238, 270, 300]; hi = [.0, .020, .045, .100, .165, .100, .045, .020, .0]
    bk = lambda a: s01((180 - abs(a - 180)) / 150 * 1.9 - 1.05) * .92 + .08
    C = [[ell(a, .092 + r * bk(a), .086 + r * bk(a), -.010, z + h * k) for a, h in zip(A, hi)] for r, z, k in ((0, 1.476, 0), (.078, 1.548, .93), (.084, 1.558, 1.0))]
    sheet(P, C, W('chest'), lambda i, j: ME if i else VC, lambda i, j: GOL if i else K1, radial((0, 0, 1.5)), smooth=False, shade=lambda i, j: (.8, 1.05, 1.15)[i]); Q = Part(); Q.loft([C[0], C[2]], W('chest'), PR, hexc(0xd0c4c0), closed=False, shade=[.7, 1.05]); P.add(flipped(orient(Q, radial((0, 0, 1.5)))))
    gemstone(P, surf(T, 0, 1.088, .010), Y, .022, tw(V((0, 0, 1.09))))
    S = Part(); sleeve(S, [(-.12, .064), (.10, .071), (1.0, .072), (1.5, .104), (1.98, .136), (2.09, .143)], lambda i, j: ME if i == 4 else VC, lambda i, j: GO if i == 4 else (K2 if j % 2 else K1), BL, .28, .16, linmat=PR, lin=[2, 4, 5])
    P.add(S.both()); return P

# ================================================================================================ cabecas
HD_ = W('head')
def hood_shell(P, prof, w, col, lin, edge=None, n=9, matedge=ME, drape=None, smooth=True, shade=None, linto=4):
    """Capuz: arcos em leque da borda do rosto a nuca. prof = (graus, alcance, meia-largura, pico)."""
    O = V((0, -.005, 1.50)); R = []
    for th, rho, hw, pk in prof:
        r = math.radians(th); u = V((0, math.sin(r), math.cos(r))); row = []
        for k in range(n):
            a = math.pi * k / (n - 1); c, s = math.cos(a), math.sin(a)
            row.append(O + X * math.copysign(abs(c) ** .62, c) * hw * (1 - .18 * (1 - s) ** 2) + u * (abs(s) ** .80 * rho + (pk if k == n // 2 else pk * .35 if abs(k - n // 2) == 1 else 0)))
        R.append(row)
    cen = V((0, -.02, 1.62)); m = n // 2
    sheet(P, R, w, lambda i, j: matedge if edge and i == 0 else VC, lambda i, j: edge if edge and i == 0 else col(i, j) if callable(col) else col, radial(cen, (1, 1, 1)), smooth=smooth,
          shade=shade or (lambda i, j: (1.15, 1.1, 1.0, .95, .9, .8, .8)[i] * (1.12 if j == m else .92 if j % 2 else 1)))
    B = Part(); r = [R[0], R[1] if not edge else R[2]]; r = [R[0]] + [[cen + (p - cen) * .955 for p in R[k]] for k in range(1, linto)]
    B.loft(r, w, VC, lin, closed=False, smooth=smooth, shade=[.8, .5, .3, .2, .2][:len(r)]); P.add(flipped(orient(B, radial(cen, (1, 1, 1))))); return R
def whood(p, *_): t = s01((1.57 - p.z) / .09); return wmix(HD_, W(neck=.45, chest=.55), t * .75)
def mantle(P, rows, col, n=12, w=None, jag=0, seed=2, back=None, matcol=None, yf=0, shade=None):
    rng = random.Random(seed); h = [rng.uniform(-jag, jag) + (jag if j % 2 else -jag) for j in range(n)]; last = len(rows) - 1
    R = [[ell(j * 360 / n + 180 / n, rx, ry, y, z - (h[j] if i == last else 0)) for j in range(n)] for i, (z, y, rx, ry) in enumerate(rows)]
    def wm(p, *_):
        c = s01((1.53 - p.z) / .06); t = s01((abs(p.x) - .13) / .12) * .5; s = '_r' if p.x > 0 else '_l'; return top4({'head': (1 - c) * .4, 'neck': (1 - c) * .6, 'chest': c * (1 - t), 'shoulder' + s: c * t})
    mc = matcol or (lambda i, j: (VC, col))
    sheet(P, R, w or wm, lambda i, j: mc(i, j)[0], lambda i, j: mc(i, j)[1], radial((0, 0, 1.3), (1, 1, .6)), closed=True, shade=shade or (lambda i, j: (.8, .95, 1.05, 1.1)[min(i, 3)] * (1.08 if j % 2 else .85)), back=back or K0, backfrom=1); return R
def void(P, y=.140, z=1.632, rx=.086, rz=.136, back=.10):
    """O rosto que nao esta la: concha negra em frente a face, dentro do capuz."""
    rows = [[V((math.sin(a) * rx * s, y - h - .35 * abs(math.sin(a) * rx * s), z + math.cos(a) * rz * s)) for a in [2 * math.pi * k / 10 for k in range(10)]] for s, h in ((1.12, back), (1.0, .012), (.5, 0))]
    Q = Part(); Q.loft(rows, HD_, VC, VOID, cap1=True, ao=False); P.add(orient(Q, lambda p: Y))

def hood_cloth():
    P = Part(); prof = [(37, .300, .098, .032), (30, .338, .118, .056), (6, .350, .128, .044), (-22, .334, .126, .030), (-54, .282, .112, .026), (-86, .195, .092, 0)]
    hood_shell(P, prof, whood, lambda i, j: K3 if i == 0 else K2 if (i + j) % 5 else mix(K2, K3, .4), K0); void(P)
    P.spike(V((0, -.105, 1.775)), V((.030, -.370, 1.480)), .075, 5, HD_, VC, K2, mid=V((.006, -.255, 1.730)), hint=Z)
    mantle(P, [(1.530, -.006, .094, .092), (1.488, -.008, .140, .124), (1.440, -.010, .240, .160), (1.366, -.012, .276, .188)], K2, jag=.026, back=K0)
    # broche: pequeno sol negro de osso + fio de sangue
    band(P, (0, .142, 1.452), X, V((0, -.35, 1)).normalized(), .012, .030, .006, 0, 360, 8, W('chest'), VC, BO, closed=True)
    strap(P, tree(P), [(0, 1.44), (3, 1.40), (-2, 1.36)], .011, BL, mat=PR, off=.006, flat=True, w=W('chest'))
    return P

def head_loop(z, off, n=14, y=0): return [V((math.sin(a) * (.081 + off), y - .002 + math.cos(a) * (.105 + off), z)) for a in [2 * math.pi * k / n for k in range(n)]]
def circlet_thorn():
    P = Part(); n = 14
    # venda negra sobre os olhos, com no e pontas longas atras
    Q = Part(); Q.loft([head_loop(1.622, .008), head_loop(1.648, .014), head_loop(1.678, .012)], HD_, VC, K1, smooth=True, shade=lambda i, j: (.85, 1.05, 1.1)[i] * (1 if j % 2 else .85)); P.add(orient(Q, radial((0, 0, 0))))
    P.box((0, -.126, 1.650), X, Z, -Y, (.026, .022, .016), HD_, VC, K2, taper=.6, bottom=False)
    for sg, L in ((1, .34), (-1, .42)):
        R = [[V((sg * (.010 + .035 * t) - .022 * (1 + t * .5), -.150 - .06 * math.sin(t * 2.6), 1.650 - L * t)), V((sg * (.010 + .035 * t) + .022 * (1 + t * .5), -.154 - .06 * math.sin(t * 2.6), 1.650 - L * t - (.03 if t == 1 else 0)))] for t in (0, .35, .7, 1)]
        sheet(P, R, lambda p, i, j: [HD_, HD_, W(head=.5, chest=.5), W(chest=.6, cape_1=.4)][i], VC, K1, lambda p: -Y, shade=[.9, 1.05, .95, 1.15], back=BLD)
    # coroa de espinhos: dois ramos trancados
    for ph, c, r0 in ((0, GO, .0105), (math.pi, GOD, .0095)):
        pts = []
        for k in range(n + 1):
            a = 2 * math.pi * k / n; q = 3.5 * a + ph; b = head_loop(1.716 + .011 * math.cos(q) + .012 * math.cos(a), .034 + .009 * math.sin(q), n)[k % n]; pts.append(b)
        P.tube(pts, [r0] * (n + 1), 3, HD_, ME, c, hint=Z)
    rng = random.Random(4)
    for k in range(13):
        a = 2 * math.pi * (k + .15) / 13; d = V((math.sin(a), math.cos(a), 0)); b = V((d.x * .117, -.002 + d.y * .141, 1.722)); fr = max(0, d.y); L = .050 + .062 * fr ** 2 + rng.uniform(0, .022)
        P.spike(b, b + d * (.040 + .02 * (k % 2)) + Z * L, .0105, 3, HD_, ME, GOL, mid=b + d * .036 + Z * L * .35, hint=d, tipshade=1.25)
    # olho de ouro na venda + gota de sangue
    T = tree(P); eye(P, T, 0, 1.651, .030, HD_, off=.004, lash=False)
    for x, z, s in ((.034, 1.606, .009), (-.038, 1.590, .007)):
        y = .112; ids = [P.vert(V((x + a * s, y - abs(x) * .55, z + b * s)), HD_) for a, b in ((0, 2.6), (1, -.4), (0, -1.4), (-1, -.4))]; P.face(ids[::-1] if (P.v[ids[1]][0] - P.v[ids[0]][0]).cross(P.v[ids[2]][0] - P.v[ids[0]][0]).y < 0 else ids, GL, GB, ao=False)
    return P

def crown_halo():
    P = Part(); c = V((0, -.200, 1.765)); tl = V((0, -.10, 1)).normalized()
    # aureola partida: dois arcos deslocados, face interna acesa, laminas em raio
    for a0, a1, off, m in ((14, 168, V((.012, 0, .016)), 11), (196, 346, V((-.014, -.012, -.012)), 11)):
        cc = c + off; band(P, cc, X, tl, .222, .246, .007, a0, a1, m, HD_, ME, GO); flatring(P, cc, X, tl, .198, .216, m, HD_, GL, GG, a0=a0 + 3, a1=a1 - 3)
        for k in range(6):
            a = math.radians(lerp(a0 + 9, a1 - 9, k / 5)); d = X * math.sin(a) + tl * math.cos(a); s = d.cross(Y).normalized(); L = (.135 if k % 2 else .075) * (1.15 if math.cos(a) > .3 else .9)
            b = cc + d * .240; P.loft([[b - s * .015, b + Y * .006, b + s * .015, b - Y * .006], [b + d * L] * 4], HD_, ME, lambda i, j: GOL if j in (0, 3) else GO, shade=[.9, 1.25], cap0=True)
    # lascas soltas na fenda
    for p, r in ((V((-.004, 0, .245)), 20), (V((.034, -.004, .285)), 50), (V((.000, 0, -.232)), 10)):
        q = c + p; a = math.radians(r); u, v = X * math.cos(a) + Z * math.sin(a), Z * math.cos(a) - X * math.sin(a); octa(P, q, (u * .012, Y * .006, v * .024), GL, GG, GGL, w=HD_, n=4)
    # viseira lisa sem olhos + diadema
    A = [-84, -58, -32, 0, 32, 58, 84]; f = lambda z, o, dz=lambda a: 0: [V((math.sin(math.radians(a)) * (.081 + o), -.002 + math.cos(math.radians(a)) * (.105 + o), z + dz(a))) for a in A]
    R = [f(1.606, .010, lambda a: -.026 * (a == 0) + .022 * (abs(a) > 60)), f(1.644, .020), f(1.686, .018), f(1.708, .014, lambda a: .050 * (a == 0) + .014 * (abs(a) == 32))]
    sheet(P, R, HD_, ME, lambda i, j: (GO, GOL, GO)[i], radial((0, 0, 0)), smooth=False, shade=lambda i, j: (.85, 1.08, 1.0, 1.15)[i], back=GOD, backshade=.5)
    band(P, (0, -.002, 1.690), X, Y, .112, .122, .008, 70, 290, 8, HD_, ME, GOD)
    gemstone(P, (0, .124, 1.700), (0, 1, .15), .012, HD_)
    ids = [P.vert(V((.036 + a * .007, .117, 1.600 + b * .007)), HD_) for a, b in ((0, 5), (1, -.6), (0, -1.8), (-1, -.6))]; P.face(ids[::-1], GL, GB, ao=False)
    orient_last(P); return P
def orient_last(P):
    f = P.f[-1]; a, b, c = (P.v[i][0] for i in f[0][:3])
    if (b - a).cross(c - a).y < 0: f[0] = f[0][::-1]

# ================================================================================================ cajados (HT = para cima; plano do ornamento = HT x HP; frente = HD)
U_, V_ = HP, HT
def shaft(P, pts, rad, n, col, mat=ME, **k): rod(P, pts, rad, n, mat, col, hint=HD, cap0=True, cap1=True, **k)
def disc(P, c, r, th, n, w, mat, col, m2=None, c2=None):
    """Lente: duas faces rasas."""
    for sg in (1, -1):
        rim = [c + U_ * math.sin(2 * math.pi * k / n) * r + V_ * math.cos(2 * math.pi * k / n) * r for k in range(n)]; ids = [P.vert(q, w, 1.0) for q in rim]; m = P.vert(c + HD * th * sg, w, 1.1)
        for k in range(n):
            f = [ids[k], ids[(k + 1) % n], m]; a, b, d = (P.v[i][0] for i in f); P.face(f if (b - a).cross(d - a).dot(HD) * sg > 0 else f[::-1], mat, col, False, mat != GL)

def ash():
    P = Part(); B = hexc(0x3a3236); D = hexc(0x211c20); A = hexc(0x8d8580)
    pts = [(-.98, .006, 0), (-.72, -.010, .008), (-.40, .008, -.006), (-.10, 0, 0), (.16, 0, 0), (.42, .012, .010), (.68, -.006, -.014), (.84, 0, .006)]
    shaft(P, pts, [.008, .017, .019, .0165, .0165, .021, .024, .030], 5, lambda i, j: (A, B, D, B, D, B, D)[i] if j != 2 else A, shade=lambda i, j: 1.0 + .2 * (j % 2))
    # forquilha: garras de galho abracando a brasa
    for pts_, r in (([(.82, 0, 0), (.93, .012, .085), (1.06, 0, .100), (1.17, -.010, .040)], .021), ([(.82, 0, 0), (.92, -.010, -.080), (1.02, .006, -.104), (1.12, .010, -.078), (1.20, 0, -.030)], .021), ([(.86, 0, .0), (.95, -.060, 0), (1.04, -.062, .006), (1.10, -.036, .010)], .015), ([(.86, 0, 0), (.94, .058, -.010), (1.02, .064, -.012)], .014)):
        m = len(pts_); shaft(P, pts_, [r * (1 - i / (m - 1)) ** .7 for i in range(m)], 4, lambda i, j: (D, B, A, A)[min(i, 3)], shade=lambda i, j: .9 + .12 * i)
    thorn(P, (.55, 0, .010), (.64, .010, .085), .011, ME, B, mid=(.57, 0, .050)); thorn(P, (.28, 0, -.008), (.35, -.010, -.070), .010, ME, B, mid=(.29, 0, -.040))
    octa(P, at(1.01, 0, -.002), (HD * .030, HP * .030, HT * .048), GL, GG, GGL, n=5)
    # trapo de sangue e amarras
    for s in (.74, .79): shaft(P, [(s - .012, 0, -.004), (s, 0, -.004), (s + .012, 0, -.002)], [.024, .032, .025], 5, BLD if s < .77 else BOD, mat=VC)
    for sg, L in ((1, .24), (-1, .17)):
        R = [[at(.76 - L * t, .022 * sg + .010 * sg * math.sin(t * 3), .030 * sg + .020 * t * sg - .016), at(.76 - L * t - .02 * (t == 1), .022 * sg + .010 * sg * math.sin(t * 3), .030 * sg + .020 * t * sg + .018)] for t in (0, .5, 1)]
        sheet(P, R, HR, PR, hexc(0xb0a4a0), lambda p, sg=sg: HD * sg, back=hexc(0x807470), shade=[.8, 1, 1.15])
    grip_(P, -.075, .075, .0195, K1, K3); return P
def grip_(P, a, b, r, c1, c2, mat=VC, m=4):
    rod(P, [(lerp(a, b, i / (m - 1)), 0, 0) for i in range(m)], [r + (.003 if i % 2 else 0) for i in range(m)], 5, mat, lambda i, j: c1 if i % 2 else c2, cap0=True, cap1=True)

def bone():
    P = Part()
    # haste: falanges encadeadas (nos largos, corpos finos)
    s = -.98; seg = [.42, .40, .41, .40]; pts, rad = [(-1.02, 0, 0)], [.003]
    for L in seg: pts += [(s + .010, 0, 0), (s + L * .5, 0, .004), (s + L - .020, 0, 0)]; rad += [.0235, .0135, .0200]; s += L
    pts.append((s, 0, 0)); rad.append(.026); shaft(P, pts, rad, 4, lambda i, j: BOD if i % 3 == 0 else BO if i % 3 == 1 else BOL, shade=lambda i, j: .92 + .16 * (j % 2))
    # duas maos longas em prece, com uma chama entre os dedos
    for sg in (1, -1):
        b = lambda s_, d, p: at(s_, d, sg * p)
        pal = [[b(.655, -.022, .030), b(.655, .022, .030), b(.655, .016, .012), b(.655, -.016, .012)], [b(.745, -.046, .056), b(.745, .046, .056), b(.745, .042, .034), b(.745, -.042, .034)], [b(.815, -.042, .046), b(.815, .042, .046), b(.815, .040, .026), b(.815, -.040, .026)]]
        Q = Part(); Q.loft(pal, HR, ME, BO, shade=[.8, 1.05, .95], cap1=True); P.add(Q)
        for k, (d, L) in enumerate(((-.034, .245), (-.012, .300), (.011, .285), (.033, .225))):
            P.tube([b(.800, d, .038), b(.800 + L * .40, d * 1.12, .064), b(.800 + L * .72, d * .8, .040), b(.800 + L, d * .55, .004)], [.0105, .0125, .0100, .0045], 3, HR, ME, BOL, hint=HD, shade=[.75, 1.1, .95, 1.2], phase=k)
        P.tube([b(.725, .046, .044), b(.815, .078, .030), b(.880, .070, .010)], [.012, .011, .005], 3, HR, ME, BOL, shade=[.8, 1.1, 1.15])
    octa(P, at(.905, 0, 0), (HD * .024, HP * .022, HT * .070), GL, GG, GGL, n=4)
    # punhos de ouro e tercos de sangue
    for s_ in (.640, -.380): shaft(P, [(s_ - .014, 0, 0), (s_, 0, 0), (s_ + .014, 0, 0)], [.022, .034 if s_ > .5 else .027, .024], 5, GO)
    for k in range(3): a = .2 + .3 * k; octa(P, at(.600 - .09 * math.sin(a * math.pi) - .015, .034 + .012 * math.sin(a * math.pi), lerp(-.03, .03, a)), (HD * .008, HP * .008, HT * .009), VC, BL, BLL, n=3)
    grip_(P, -.075, .075, .0195, K1, BLD); return P

def goldeye():
    P = Part(); shaft(P, [(-1.02, 0, 0), (-.93, 0, 0), (-.90, 0, 0), (-.50, 0, 0), (.36, 0, 0), (.70, 0, 0)], [.002, .017, .012, .0155, .0155, .0135], 6, lambda i, j: (GO, GOL, K2, K2, K2)[i] if j % 2 or i < 2 else K3)
    for s, r in ((-.52, .025), (.70, .034)): shaft(P, [(s - .018, 0, 0), (s, 0, 0), (s + .018, 0, 0)], [r * .7, r, r * .7], 5, lambda i, j: GO if i else GOL)
    # filete de ouro espiralado
    rod(P, [(.18 + .44 * i / 7, math.cos(i * 1.5) * .017, math.sin(i * 1.5) * .017) for i in range(8)], [.0045] * 8, 3, ME, GOL)
    c = at(.915); A = 13
    lid = lambda k, rs, h: c + HP * rs * .150 * math.cos(math.pi * 2 * k / A) + HT * h * math.copysign(abs(math.sin(math.pi * 2 * k / A)) ** 1.15, math.sin(math.pi * 2 * k / A))
    A = 12
    R = [[lid(k, 1, .105) + HD * .0, lid(k, .88, .082) + HD * .020, lid(k, .78, .066) + HD * .010, lid(k, .78, .066) - HD * .010, lid(k, .88, .082) - HD * .020] for k in range(A)]; R.append(R[0])
    P.loft(R, HR, ME, lambda i, j: (GOL, GO, GOD, GO, GOL)[j], shade=lambda i, j: (1.1, 1.1, .8, .8, 1.1)[j])
    for sg in (1, -1):   # globo negro, iris acesa, fenda
        n = 12; el = lambda q, h: [c + HP * q * 1.0 * math.cos(2 * math.pi * k / 8) + HT * q * math.sin(2 * math.pi * k / 8) + HD * h * sg for k in range(8)]
        gl = [P.vert(lid(k, .80, .068), HR) for k in range(A)]; m = P.vert(c + HD * .022 * sg, HR)
        for k in range(A):
            f = [gl[k], gl[(k + 1) % A], m]; P.face(f, VC, VOID); orient_hd(P, sg)
        P.face([P.vert(q, HR) for q in el(.050, .021)], GL, GG, ao=False); orient_hd(P, sg); P.face([P.vert(q, HR) for q in el(.032, .024)], GL, GGL, ao=False); orient_hd(P, sg)
        P.face([P.vert(c + HP * a + HT * b + HD * .027 * sg, HR) for a, b in ((0, .046), (.012, 0), (0, -.046), (-.012, 0))], VC, VOID, ao=False); orient_hd(P, sg)
    for k in range(9):   # cilios em raio
        a = math.radians(-68 + 17 * k); d = HP * math.sin(a) + HT * math.cos(a); b = c + HP * .128 * math.sin(a) + HT * (.034 + .062 * math.cos(a)); L = (.115 if k % 2 == 0 else .070) * (1.35 if k == 4 else 1)
        P.spike(b, b + d * L, .013, 4, HR, ME, GOL, hint=HD, flat=.6, tipshade=1.25)
    for sg in (1, -1): shaft(P, [(.72, 0, 0), (.755, 0, sg * .060), (.83, 0, sg * .125), (.895, 0, sg * .180)], [.016, .013, .010, .001], 3, GO)
    octa(P, at(.768), (HD * .013, HP * .013, HT * .024), GL, GB, GBL, n=4); grip_(P, -.075, .075, .0195, BLD, K1); return P
def orient_hd(P, sg):
    f = P.f[-1]; a, b, c = (P.v[i][0] for i in f[0][:3])
    if (b - a).cross(c - a).dot(HD) * sg < 0: f[0] = f[0][::-1]

def eclipse():
    P = Part(); shaft(P, [(-1.02, 0, 0), (-.90, 0, 0), (-.86, 0, 0), (-.20, 0, 0), (.60, 0, 0), (.70, 0, 0)], [.002, .021, .013, .0165, .0155, .022], 4, lambda i, j: GOL if i < 2 else (K2 if j % 2 else K3))
    for s, r in ((-.55, .026), (.62, .032)): shaft(P, [(s - .022, 0, 0), (s, 0, 0), (s + .022, 0, 0)], [r * .6, r, r * .6], 4, GO)
    c = at(.945); disc(P, c, .135, .022, 12, HR, VC, VOID)
    # aro aceso atras do disco e aro de ouro com coroa irregular
    flatring(P, c, HP, HT, .122, .156, 12, HR, GL, GG)
    band(P, c, HP, HT, .164, .180, .010, 24, 336, 12, HR, ME, GO)
    rng = random.Random(3)
    for k in range(13):
        a = math.radians(30 + 300 * k / 12 + 180 * 0); d = HP * math.sin(a) + HT * math.cos(a); L = (.120 if k % 2 == 0 else .062) * (1.25 if 3 < k < 9 else 1); b = c + d * .174
        a2 = a - math.pi; d = HP * math.sin(a2) + HT * math.cos(a2); b = c + d * .174
        P.spike(b, b + d * L, .0125, 4, HR, ME, GOL if k % 2 == 0 else GO, hint=HD, flat=.55, tipshade=1.3)
    # crescente que sustenta o sol: duas laminas negras
    for sg in (1, -1):
        shaft(P, [(.68, 0, 0), (.725, 0, sg * .085), (.80, 0, sg * .165), (.90, 0, sg * .215), (1.01, 0, sg * .222)], [.020, (.019), .016, .011, .001], 4, lambda i, j: K3 if j % 2 else K2, shade=[.9, 1, 1.1, 1.2, 1.4])
        rod(P, [(.66, 0, sg * .010), (.605, 0, sg * .045), (.50, 0, sg * .049)], [.004, .003, .006], 3, ME, GOL)
    octa(P, at(.700, .024), (HD * .010, HP * .016, HT * .022), GL, GB, GBL, n=4); octa(P, at(.700, -.024), (HD * .010, HP * .016, HT * .022), GL, GB, GBL, n=4)
    grip_(P, -.075, .075, .0205, K1, GOD); return P

def morvak():
    P = Part(); S1, S2, S3 = hexc(0x2b272e), hexc(0x4a434d), hexc(0x857a80)
    # haste: duas raizes de pedra negra trancadas, com veio de ouro
    for ph, col, r in ((0, S2, .0145), (math.pi, S1, .0155)):
        pts = [(lerp(-.98, .70, i / 10), math.cos(ph + i * 1.05) * .011, math.sin(ph + i * 1.05) * .011) for i in range(11)]
        rod(P, pts, [.002] + [r * (1.12 if i % 3 == 0 else .95) for i in range(9)] + [.022], 3, ME, lambda i, j, c_=col: S3 if j == 0 and c_ == S2 else c_, shade=lambda i, j: .9 + .2 * (i % 2))
    c = at(.945)
    # coracao: lobos assimetricos com arterias
    H = [(-.105, .004, .0), (-.050, .050, -.006), (.005, .078, .0), (.050, .070, .008), (.078, .036, .012)]
    P.loft([[c + HT * h + HP * (o + math.cos(2 * math.pi * k / 7) * r) + HD * math.sin(2 * math.pi * k / 7) * r * .72 for k in range(7)] for h, r, o in H], HR, GL, lambda i, j: GB if (i + j) % 3 else mix(GB, GBL, .6), cap1=True, cap0=True, ao=False)
    for o, L, r in ((.030, .070, .020), (-.018, .085, .017)): P.tube([c + HT * .070 + HP * o, c + HT * (.070 + L) + HP * o * 1.7], [r, r * .75], 5, HR, GL, BL, cap1=True, capcol=GBL, ao=False)
    # gaiola de espinhos
    for k in range(5):
        a = 2 * math.pi * k / 5 + .3; d = HP * math.sin(a) + HD * math.cos(a); q = lambda s, r: at(s) + d * r; r = [.018, .105, .128, .100, .022]
        pts = [q(.66, r[0]), q(.80, r[1]), q(.935, r[2]), q(1.065, r[3]), q(1.19 + .05 * (k % 2), r[4])]
        P.tube(pts, [.020, .0145, .012, .0095, .0], 3, HR, ME, lambda i, j: (S1, S2, S2, S3)[i], hint=d, shade=[.8, 1, 1.05, 1.15, 1.4])
        P.spike(pts[2], pts[2] + d * .085 + HT * (.030), .010, 3, HR, ME, GO, tipshade=1.3); P.spike(pts[1], pts[1] + d * .060 - HT * .030, .009, 3, HR, ME, S3, tipshade=1.3)
        if k % 2 == 0: P.spike(pts[3], pts[3] + d * .055 + HT * .055, .009, 3, HR, ME, GO, tipshade=1.3)
    shaft(P, [(.625, 0, 0), (.655, 0, 0), (.690, 0, 0)], [.020, .034, .022], 6, lambda i, j: GO if i == 0 else GOL)
    # gotas de sangue escorrendo na haste
    for s, d, p in ((.54, .020, .010), (.36, -.018, -.012)): octa(P, at(s, d, p), (HD * .007, HP * .007, HT * .030), GL, GB, GBL, n=3)
    grip_(P, -.075, .075, .024, BLD, K1); return P

def build():
    return {'staff_ash': ash(), 'staff_bone': bone(), 'staff_gold': goldeye(), 'staff_eye': eclipse(), 'staff_morvak': morvak(),
            'hood_cloth': hood_cloth(), 'circlet_thorn': circlet_thorn(), 'crown_halo': crown_halo(), 'robe_novice': novice(), 'robe_cult': cult(), 'robe_gold': gold()}
