"""Lamina do Silencio: 5 pares de adagas, 3 mascaras, 3 trajes."""
from gl import *
from mage import hood_shell, whood, mantle, void, HD_

UA, FA, TH, SHN = W('upper_arm_r'), W('forearm_r'), W('thigh_r'), W('shin_r')
# ================================================================================================ base justa
def bodysuit(P, prof, mc, n=12, shade=None):
    """Tronco: prof = (z, y, rx, ry)."""
    cols = [(i + .5) * 360 / n for i in range(n)]
    def w(p, *_):
        if p.z > 1.465 and abs(p.x) < .11: return wmix(W('chest'), W('neck'), s01((p.z - 1.46) / .06) * .6)
        return tw(p)
    Q = Part(); R = [[ell(a, rx, ry, y, z) for a in cols] for z, y, rx, ry in prof]
    Q.loft(R, w, lambda i, j: mc(i, j)[0], lambda i, j: mc(i, j)[1], smooth=True, shade=shade or (lambda i, j: 1.06 if j % 2 else .92)); P.add(orient(Q, radial((0, 0, 0)))); return R
def arm(S, mc, rows=None, n=7, shade=None, tilt=0):
    """Manga justa: rows = (s, rx, ry), s 0..1 ombro->cotovelo, 1..2 cotovelo->punho."""
    d1, d2 = EL - SH, WR - EL; m = (d1.normalized() + d2.normalized()).normalized(); R, WW = [], []
    for s, rx, ry in rows or [(-.10, .066, .073), (.10, .073, .077), (.55, .063, .067), (1.0, .056, .060), (1.35, .062, .064), (1.98, .048, .051)]:
        c = SH + d1 * s if s <= 1 else EL + d2 * (s - 1); ax = d1 if s < .85 else m if s < 1.12 else d2; u, v = frame(ax, Y)
        tl = ax.normalized() * tilt * (1 if 0 < s < .9 or 1.1 < s < 1.9 else 0)
        R.append([c + tl * math.sin(2 * math.pi * (k + .5) / n + 1) + u * math.sin(2 * math.pi * (k + .5) / n) * rx + v * math.cos(2 * math.pi * (k + .5) / n) * ry for k in range(n)])
        WW.append(W(shoulder_r=.6, upper_arm_r=.4) if s < -.05 else W(shoulder_r=.25, upper_arm_r=.75) if s < .2 else UA if s < .85 else W(upper_arm_r=.5, forearm_r=.5) if s < 1.12 else FA)
    S.loft(R, WW, lambda i, j: mc(i, j)[0], lambda i, j: mc(i, j)[1], smooth=True, shade=shade or (lambda i, j: (.8, 1.05, 1, .85, 1, 1, 1, 1)[min(i, 7)] * (1.06 if j % 2 else .9))); return R
def leg(S, mc, rows=None, n=7, shade=None, tilt=0):
    """Perna justa: s 0..1 quadril->joelho, 1..2 joelho->tornozelo."""
    h, k, a = J['thigh_r'][1], J['shin_r'][1], J['foot_r'][1]; R, WW = [], []
    for s, rx, ry in rows or [(.02, .086, .097), (.30, .090, .102), (.82, .069, .077), (1.0, .066, .072), (1.30, .076, .083), (1.85, .055, .065)]:
        c = h.lerp(k, s) if s <= 1 else k.lerp(a, s - 1); off = V((-.008 if s < .2 else 0, .006 if .9 < s < 1.1 else -.012 if 1.2 < s < 1.7 else 0, 0))
        tl = Z * tilt * (1 if .1 < s < .95 else 0)
        R.append([c + off + tl * math.cos(2 * math.pi * (q + .5) / n + .6) + X * math.sin(2 * math.pi * (q + .5) / n) * rx + Y * math.cos(2 * math.pi * (q + .5) / n) * ry for q in range(n)])
        WW.append(W(hips=.45, thigh_r=.55) if s < .15 else TH if s < .7 else W(thigh_r=.85, shin_r=.15) if s < .95 else W(thigh_r=.5, shin_r=.5) if s < 1.06 else SHN)
    S.loft(R, WW, lambda i, j: mc(i, j)[0], lambda i, j: mc(i, j)[1], smooth=True, shade=shade or (lambda i, j: (.75, 1.05, 1, .9, 1.05, .95, 1)[min(i, 6)] * (1.06 if j % 2 else .9))); return R
def wsk(p, *_):   # abas do quadril: seguem a coxa
    t = s01((1.0 - p.z) / .20) * .90; r = s01((p.x + .09) / .18); return top4({'hips': 1 - t, 'thigh_r': t * r, 'thigh_l': t * (1 - r)})
def pelvis(P, col, mat=VC, z0=1.04):
    Q = Part(); cols = [(i + .5) * 45 for i in range(8)]
    def w(p, *_): t = s01((.98 - p.z) / .12) * .45 * min(1, abs(p.x) / .08); return wmix(W('hips'), W('thigh_r' if p.x > 0 else 'thigh_l'), t)
    Q.loft([[ell(a, rx, ry, 0, z) for a in cols] for z, rx, ry in ((z0, .130, .104), (.945, .152, .112), (.862, .112, .086))], w, mat, col, smooth=True, shade=[1, .95, .6]); P.add(orient(Q, radial((0, 0, 0))))
def flap(P, a, z0, L, w0, w1, r0, r1, mat, col, back=BLD, trim=None, tip=0.0, side=0, mid=.5, backmat=VC):
    """Aba em lamina que cai do cinto no angulo a (graus), com barra opcional de ouro."""
    s, c = math.sin(math.radians(a)), math.cos(math.radians(a)); n = V((s, c, 0)); u = V((c, -s, 0)); q = lambda r, z: V((s * r * 1.18, c * r, z)); R = []
    ts = [0, mid, 1.0] + ([1.0 + .03 / L] if trim else [])
    for i, t in enumerate(ts):
        w = lerp(w0, w1, min(1, t)); k = tip if t >= 1 else 0; cen = q(lerp(r0, r1, min(1, t)) + (.004 if t > 1 else 0), z0 - L * t) + u * side * t
        R.append([cen - u * w + Z * k, cen + n * .012, cen + u * w + Z * k])
    sheet(P, R, wsk, lambda i, j: ME if trim and i == 2 else mat, lambda i, j: trim if trim and i == 2 else col, lambda p, n=n: n, shade=lambda i, j: (.85, 1.0, 1.05, 1.15)[i] * (1.10 if j == 1 else .88), back=back, backmat=backmat, backfrom=1)
def belt(P, z, h, col, r=(.146, .118), buckle=None, mat=VC, n=10, tilt=0, w=None):
    f = lambda dz, e: [ell((i + .5) * 360 / n, r[0] + e, r[1] + e, 0, z + dz + tilt * math.sin(math.radians((i + .5) * 360 / n))) for i in range(n)]
    Q = Part(); Q.loft([f(-h, 0), f(-h * .5, .010), f(h * .5, .010), f(h, 0)][:: 1] if h > .022 else [f(-h, 0), f(0, .011), f(h, 0)], w or tw, mat, col, shade=1.0, smooth=False); P.add(orient(Q, radial((0, 0, 0))))
    if buckle:
        c = V((0, r[1] + .012, z)); P.box(c, X, Z, Y, (h * 1.5, h * 1.5, .009), tw(c), ME, buckle, taper=.78, bottom=False)
def cape(P, a0, a1, rows, hem, mat, col, lin, n=8, linmat=VC, trim=None, fold=.012, z0=1.44, wfn=None):
    """Capa curta rasgada. rows: (z, y, rx, ry); hem(j) = descida da ponta j. Angulos medidos pelas costas."""
    R = []; last = len(rows) - 1
    for i, (z, y, rx, ry) in enumerate(rows):
        t = i / last; R.append([ell(180 + lerp(a0, a1, j / n), rx + fold * t * (1 if j % 2 else -1), ry + fold * t * (1 if j % 2 else -1), y, z - (hem(j) if i == last else 0)) for j in range(n + 1)])
    ww = wfn or cw(z0)
    def w(p, i, j):
        q = ww(V((p.x, p.y, rows[i][0] - (.12 if i == last else 0))))
        t = s01((abs(p.x) - .11) / .12) * .5 * (1 - i / last); return top4(wmix(q, W('shoulder_r' if p.x > 0 else 'shoulder_l'), t))
    sheet(P, R, w, mat, col, radial((0, .05, 1.2)), shade=lambda i, j: (.85, 1.0, 1.0, .95, 1.15)[min(i + (4 - last if i else 0), 4)] * (1.14 if j % 2 else .80), back=lin, backmat=linmat); return R
def knife(P, c, d, n, L, w, blade=K4, hilt=GO):
    """Faca de arremesso embainhada (coldre)."""
    c, d, n = V(c), V(d).normalized(), V(n).normalized(); s = d.cross(n)
    P.loft([[c - s * .011, c + n * .010, c + s * .011], [c + d * L * .7 - s * .013, c + d * L * .7 + n * .012, c + d * L * .7 + s * .013], [c + d * L] * 3], w, ME, blade, closed=False, shade=[.9, 1.1, 1.2]); orient_n(P, n)
    P.loft([[c - d * .05 - s * .006, c - d * .05 + n * .010, c - d * .05 + s * .006], [c - s * .014, c + n * .015, c + s * .014]], w, ME, hilt, closed=False, shade=[1.15, .95]); orient_n(P, n, 2)
def orient_n(P, n, k=4):
    for f in P.f[-k:]:
        a, b, c = (P.v[i][0] for i in f[0][:3]); m = (b - a).cross(c - a)
        if m.dot(n) < 0: f[0] = f[0][::-1]

# ================================================================================================ trajes
def rags():
    P = Part(); rng = random.Random(5); A, B, C = K2, K1, mix(K3, BOD, .42)
    prof = [(1.02, 0, .130, .104), (1.12, .002, .124, .100), (1.20, .004, .140, .110), (1.29, .006, .164, .122), (1.38, 0, .176, .116), (1.442, -.010, .152, .098), (1.482, -.014, .078, .074), (1.520, -.014, .066, .066)]
    bodysuit(P, prof, lambda i, j: (VC, (A, B, A, B, A, K1, K1)[i]), shade=lambda i, j: (.8, .95, 1.0, 1.05, 1.05, 1.0, .85, 1.1)[i] * (1.08 if j % 2 else .88)); T = tree(P)
    # faixas mortuarias cruzadas (osso encardido)
    for pth, c, o in (([(44, 1.462), (28, 1.35), (-20, 1.24), (-64, 1.15), (-100, 1.12)], C, .009), ([(-44, 1.462), (-26, 1.35), (22, 1.225), (66, 1.13)], mul(C, .82), .013), ([(58, 1.29), (16, 1.21), (-30, 1.12), (-70, 1.07)], mul(C, 1.12), .016),
                      ([(100, 1.12), (140, 1.20), (180, 1.29), (-140, 1.38)], C, .011), ([(-100, 1.12), (-146, 1.17), (166, 1.24), (126, 1.34)], mul(C, .85), .015)):
        strap(P, T, pth, .021, c, off=o, th=.004)
    pelvis(P, K1); S = Part()
    arm(S, lambda i, j: (VC, (K2, C, K1, K2, C, K1)[i]), [(-.10, .066, .073), (.30, .074, .078), (.46, .070, .074), (1.0, .062, .066), (1.28, .065, .067), (1.46, .061, .064), (1.98, .048, .050)], tilt=.022)
    leg(S, lambda i, j: (VC, (K1, C, K2, K1, C)[i]), [(.02, .082, .094), (.36, .083, .094), (.50, .080, .090), (.72, .069, .077), (.86, .065, .073), (1.02, .057, .062)], tilt=.026)
    P.add(S.both())
    # tiras soltas no antebraco e na coxa
    for a_, b_, c_, w in ((EL.lerp(WR, .55), V((.050, -.075, -.03)), V((.075, -.150, -.12)), FA), (V((.215, -.03, .80)), V((.03, -.05, -.05)), V((.045, -.075, -.17)), TH)):
        sheet(P, [[a_ + Z * .016, a_ - Z * .016], [a_ + b_ + Z * .015, a_ + b_ - Z * .015], [a_ + c_, a_ + c_ - Z * .02]], w, VC, C, lambda p: X, back=mul(C, .7), shade=[.8, 1.05, 1.2])
    # saiote rasgado, corda, retalho de sangue
    for a, L, w0, c in ((0, .30, .050, K2), (38, .20, .055, K1), (-40, .25, .055, K2), (180, .34, .060, K1), (136, .22, .060, K2), (-138, .27, .058, K2), (88, .15, .050, K2), (-90, .19, .050, K1)):
        flap(P, a, 1.045, L, w0, w0 * .62, .128, .172, VC, c, back=K0, tip=-.03 if L > .24 else .035, side=rng.uniform(-.02, .02))
    flap(P, 20, 1.05, .40, .030, .022, .142, .196, PR, hexc(0xc8bcb8), back=hexc(0x807470), tip=.03, backmat=PR)
    belt(P, 1.048, .018, BOD, r=(.138, .112), tilt=.012)
    # meia capa no ombro esquerdo, rasgada
    h = lambda j: (.02, .16, .05, .24, .08, .30, .10, .20, .02)[j]
    cape(P, -20, 118, [(1.478, -.010, .108, .100), (1.445, -.010, .222, .136), (1.28, -.015, .262, .176), (1.02, -.02, .262, .200)], h, VC, lambda i, j: K2 if j % 3 else K1, K0)
    # cachecol de luto (tingivel)
    Q = Part(); q = lambda z, rx, ry, k: [ell((i + .5) * 40, rx, ry, -.010, z + k * math.cos(math.radians((i + .5) * 40))) for i in range(9)]
    Q.loft([q(1.440, .118, .100, -.020), q(1.474, .134, .118, -.022), q(1.520, .092, .092, -.010), q(1.505, .070, .070, 0)], W('chest'), PR, hexc(0xc0b4b0), smooth=True, shade=lambda i, j: (.7, 1.05, 1.0, .5)[i] * (1.1 if j % 2 else .84)); P.add(orient(Q, radial((0, 0, 1.44), (1, 1, 1))))
    return P

def leather():
    P = Part(); L0, L1, L2 = K1, K2, K3
    prof = [(1.03, 0, .132, .106), (1.12, .004, .128, .104), (1.22, .008, .150, .120), (1.345, .004, .178, .126), (1.442, -.010, .156, .102), (1.480, -.014, .080, .076), (1.540, -.016, .084, .082)]
    bodysuit(P, prof, lambda i, j: (VC, L0) if j in (0, 11) else (VC, L1 if (i + (j in (3, 4, 7, 8))) % 2 else mix(L1, L2, .4)), shade=lambda i, j: (.8, .95, 1.05, 1.1, 1.0, .9, 1.25)[i] * (1.06 if j % 2 else .9)); T = tree(P)
    # costelas de couro e tiras cruzadas com fivelas de ouro
    strap(P, T, [(40, 1.462), (31, 1.37), (4, 1.27), (-26, 1.18), (-66, 1.10), (-100, 1.08)], .019, L0, off=.011, th=.008); strap(P, T, [(-100, 1.10), (-140, 1.17), (180, 1.27), (140, 1.38)], .019, L0, off=.011, th=.008)
    strap(P, T, [(-40, 1.462), (-31, 1.37), (-4, 1.27), (26, 1.18), (66, 1.10), (100, 1.08)], .013, BLD, off=.016, th=.006)
    for a, z in ((17, 1.315), (-15, 1.215), (-46, 1.135)): p = surf(T, a, z, .020); n = V((p.x, p.y, 0)).normalized(); P.box(p, Z.cross(n), Z, n, (.019, .024, .006), T.w(p), ME, GO, taper=.7, bottom=False)
    pelvis(P, L0); S = Part()
    arm(S, lambda i, j: (ME, GO) if i == 4 else (VC, (L1, L1, L0, L0, L0, L2, L1)[i]), [(-.10, .066, .073), (.10, .068, .071), (.70, .063, .067), (1.0, .062, .066), (1.22, .064, .066), (1.30, .067, .069), (1.92, .052, .055)])
    leg(S, lambda i, j: (VC, (L1, L0, L0)[i]), [(.02, .082, .094), (.32, .083, .095), (.86, .066, .074), (1.02, .057, .062)])
    # cinta de facas na coxa
    c = J['thigh_r'][1].lerp(J['shin_r'][1], .42); q = lambda dz, e: [c + Z * dz + X * math.sin(2 * math.pi * (k + .5) / 7) * (.082 + e) + Y * math.cos(2 * math.pi * (k + .5) / 7) * (.093 + e) for k in range(7)]
    Sx = Part(); Sx.loft([q(-.014, 0), q(0, .010), q(.014, 0)], TH, VC, L0); P.add(orient(Sx, radial(c)))
    for y in (-.018, .040): knife(P, c + V((.098 - abs(y - .01) * .25, y, .03)), (0, 0, -1), (1, y * 5, 0), .115, TH)
    P.add(S.both())
    # ombreira de laminas (so no ombro direito) presa por tira
    for i in (1, 0):
        d = (EL - SH).normalized(); cc = SH + V((.004, 0, .022)) + d * i * .058; ax = V((.62, 0, .78)).lerp(V((.95, 0, .12)), i * .6).normalized(); u, v = frame(ax, Y); r = .100 - .010 * i
        R = [[cc + ax * h + u * math.sin(a) * r * k + v * math.cos(a) * r * k * 1.05 for a in [2 * math.pi * (m + .5) / 8 for m in range(8)]] for k, h in (((.40, .062), (.85, .036), (1.08, -.012), (1.14, -.026)) if not i else ((.80, .036), (1.08, -.012), (1.14, -.026)))]
        Q = Part(); m = len(R); Q.loft(R, wmix(W(shoulder_r=.75, upper_arm_r=.25), UA, i * .7), lambda a, j, m=m: ME, lambda a, j, m=m: GO if a == m - 2 else L2, shade=[1.15, 1.0, .9, 1.1][-m:], cap0=not i); P.add(orient(Q, lambda p, cc=cc: p - cc))
    # cinto duplo, fivela, abas em lamina com forro de sangue
    for a, L in ((62, .30), (-62, .30), (118, .40), (-118, .40), (180, .34)): flap(P, a, 1.050, L, .056, .034, .130, .185, VC, L1 if abs(a) != 118 else L0, back=BL, trim=GOD if abs(a) == 118 else None, tip=.045, side=.012 * (1 if a > 0 else -1))
    flap(P, 0, 1.050, .22, .034, .020, .130, .150, PR, hexc(0xc8bcb8), back=BLD, tip=.03)
    belt(P, 1.055, .022, L0, r=(.138, .112), buckle=GO)
    # capa curta rasgada com forro de sangue, gola alta
    h = lambda j: (.04, .20, .02, .28, .06, .34, .04, .24, .00)[j]
    cape(P, -98, 98, [(1.485, -.010, .096, .092), (1.448, -.010, .214, .134), (1.26, -.02, .246, .178), (1.00, -.03, .244, .204)], h, VC, lambda i, j: L2 if i == 0 else L1 if j % 2 else L0, BL, linmat=PR)
    return P

def shadow():
    P = Part(); L0, L1, L2 = K0, K1, K2
    prof = [(1.03, 0, .132, .106), (1.11, .004, .126, .104), (1.21, .010, .150, .122), (1.345, .008, .182, .130), (1.444, -.010, .158, .104), (1.480, -.014, .080, .078)]
    def mc(i, j):
        if j in (0, 11): return VC, L0
        return VC, L1 if i % 2 else L2
    bodysuit(P, prof, mc, shade=lambda i, j: (.8, .95, 1.05, 1.1, 1.0, .9)[i] * (1.06 if j % 2 else .9)); T = tree(P)
    # costelas de ouro que se fecham sobre o peito
    for sg in (1, -1):
        for k, (z, e) in enumerate(((1.350, .030), (1.272, .038), (1.195, .032))):
            pts = [surf(T, sg * 78, z + e, .002), surf(T, sg * 44, z + .012, .006), surf(T, sg * 14, z - .022, .010)]
            P.tube(pts, [(.010, .008), (.0100, .009), (.0, .0)], 3, [T.w(p) for p in pts], ME, GO if k % 2 else GOL, hint=Z, shade=[.85, 1.05, 1.25])
    # esterno: lamina negra com veio de sangue aceso
    decal(P, T, [[(0, 1.385), (.013, 1.33), (0, 1.095), (-.013, 1.33)]], ME, GO, .010); decal(P, T, [[(0, 1.365), (.0065, 1.325), (0, 1.14), (-.0065, 1.325)]], GL, GB, .014)
    pelvis(P, L0); S = Part()
    arm(S, lambda i, j: (ME, GOL if j % 2 else GO) if i == 4 else (VC, (L2, L1, L0, L0, L1, L1)[i]), [(-.10, .066, .073), (.10, .068, .071), (.70, .063, .067), (1.0, .062, .066), (1.20, .066, .068), (1.27, .070, .072), (1.86, .052, .055)])
    leg(S, lambda i, j: (VC, (L1, L0, L1)[i]), [(.02, .082, .094), (.32, .083, .095), (.86, .066, .074), (1.02, .057, .062)])
    # lamina no antebraco e joelheira em ponta
    e = EL.lerp(WR, .28); S.spike(e + OD * .058, e + OD * .105 - (WR - EL).normalized() * .150, .020, 4, FA, ME, GOL, mid=e + OD * .108 - (WR - EL).normalized() * .040, hint=X, flat=.6)
    k = J['shin_r'][1]; S.loft([[k + V((x, y, z)) for x, y, z in ((-.050, .064, .010), (0, .088, .115), (.050, .064, .010), (0, .082, -.120))], [k + V((0, .108, .018))] * 4], W(thigh_r=.35, shin_r=.65), ME, lambda i, j: GOL if j in (0, 1) else GO, shade=[.85, 1.2]); P.add(S.both())
    # ombreiras: penas-laminas em leque (3 por lado)
    B = Part(); wb = W(shoulder_r=.72, upper_arm_r=.28)
    for a, L, h in ((-46, .125, .060), (-2, .165, .125), (42, .125, .060)):
        r = math.radians(a); d = V((math.cos(r), math.sin(r), 0)); b = SH + V((-.020, 0, .045)) + d * .012; m1 = b + d * L * .62 + Z * .022
        B.tube([b, m1, b + d * L * 1.02 + Z * h], [(.046, .026), (.032, .017), (0, 0)], 4, wb, ME, lambda i, j: (L2, GOL if j in (0, 1) else GO)[i], hint=Z, shade=[.9, 1.1, 1.25], phase=0)
    P.add(B.both())
    # abas do quadril com barra de ouro, painel de sangue
    for a, L in ((58, .34), (-58, .34), (112, .46), (-112, .46)): flap(P, a, 1.050, L, .056, .030, .130, .195, VC, L1, back=BL, trim=GO, tip=.05, side=.016 * (1 if a > 0 else -1))
    flap(P, 0, 1.050, .36, .034, .024, .130, .165, PR, hexc(0xd0c4c0), back=BLD, trim=GO, tip=.03)
    belt(P, 1.055, .022, L0, r=(.138, .112), buckle=GOL); gemstone(P, (0, .136, 1.055), Y, .012, W(hips=.5, spine=.5), setting=None)
    # capa em penas negras, forro de sangue, barra de ouro nas pontas; gola em laminas
    h = lambda j: (.02, .22, .00, .32, .04, .40, .04, .32, .00, .22, .02)[j]
    cape(P, -104, 104, [(1.485, -.010, .096, .092), (1.448, -.010, .206, .130), (1.24, -.025, .250, .186), (.92, -.04, .262, .226)], h, VC, lambda i, j: L1 if j % 2 else L0, BL, n=10, linmat=PR); emblem(P, tree(P), 0, 1.200, .056, n=10, rays=6, off=.012)
    A = [70, 106, 143, 180, 217, 254, 290]; hh = [.0, .055, .03, .13, .03, .055, .0]; ro = [.2, .35, .8, 1, .8, .35, .2]
    sheet(P, [[ell(a, .090 + r * f, .086 + r * f, -.012, z + q * k) for a, q, f in zip(A, hh, ro)] for r, z, k in ((0, 1.474, 0), (.055, 1.540, 1))], W('chest'), VC, L2, radial((0, 0, 1.5)), smooth=False, shade=[.8, 1.25], back=hexc(0xd0c4c0), backmat=PR)
    return P

# ================================================================================================ mascaras
HF = V((0, .004, 1.640))
def faceplate(P, rows, mat, col, w=HD_, n=9, shade=None, off=0.0, skip=None):
    """Placa do rosto: rows = (z, meia-largura, y no centro, curvatura)."""
    R = [[V((hw * u, y + off - cv * abs(u) ** 2.2, z)) for u in [k / (n - 1) * 2 - 1 for k in range(n)]] for z, hw, y, cv in rows]
    Q = Part(); Q.loft(R, w, mat, col, closed=False, smooth=True, shade=shade or 1.0, skip=skip); P.add(orient(Q, lambda p: Y)); return R
def patch(P, pts, y, mat, col, w=HD_):
    """Poligono (x, z) logo a frente da placa: y(x, z)."""
    ids = [P.vert(V((x, y(x, z), z)), w) for x, z in pts]; a, b, c = (P.v[i][0] for i in ids[:3]); P.face(ids if (b - a).cross(c - a).y > 0 else ids[::-1], mat, col, False, False)
def ahood(P, edge, lin, col=lambda i, j: K1 if j % 2 else K2, pk=0):
    """Capuz de assassino: justo, com bico baixo sobre a testa e ponta para tras."""
    prof = [(38, .284, .094, .040), (33.5, .310, .107, .058), (4, .326, .116, .046), (-26, .318, .114, .040), (-56, .270, .102, .034), (-86, .185, .088, 0)]
    hood_shell(P, prof, whood, col, lin, edge=edge)

def mask_cloth():
    P = Part(); V0 = K1
    # veu de luto: cai do alto da cabeca sobre o rosto ate o peito, dobras fundas
    n = 13; cols = [lerp(-104, 104, k / (n - 1)) for k in range(n)]; hem = [.02, .07, -.01, .08, .01, .10, .03, .10, .01, .08, -.01, .07, .02]
    rows = [(1.748, .086, .108, 0, .001), (1.690, .094, .122, 0, .003), (1.590, .092, .130, .0, .006), (1.490, .106, .138, .002, .011), (1.390, .126, .152, .004, .016)]
    def w(p, i, j): t = (0, 0, .15, .55, .85)[i]; return wmix(HD_, W('chest'), t)
    R = [[ell(a, rx + f * (1 if j % 2 else -1), ry + f * (1 if j % 2 else -1) - (-.010 if i == 1 and abs(a) < 5 else 0), y, z - (hem[j] if i == 4 else 0), pw=2.0) for j, a in enumerate(cols)] for i, (z, rx, ry, y, f) in enumerate(rows)]
    sheet(P, R, w, VC, lambda i, j: K0 if i in (1, 2) and 4 <= j <= 7 else V0, radial((0, 0, 1.6), (1, 1, 1)), shade=lambda i, j: (1.0, 1.05, .95, 1.0, 1.25)[i] * (1.16 if j % 2 else .74), back=K0, backfrom=1)
    # coifa por cima, amarrada com fio de sangue e um aro fino de osso
    prof = [(22, .262, .092, .004), (18, .296, .098, .004), (-6, .312, .106, .010), (-36, .300, .108, .016), (-64, .245, .100, .012), (-86, .190, .090, 0)]
    hood_shell(P, prof, whood, lambda i, j: K2 if j % 2 else K1, K0, n=9, linto=2, shade=lambda i, j: (1.2, 1.1, 1.05, 1.0, .9, .8)[i] * (1.08 if j % 2 else .92))
    Q = Part(); q = lambda z, e: [ell(k * 30 + 15, .090 + e, .112 + e, .0, z + .020 * math.cos(math.radians(k * 30 + 15)), pw=2.0) for k in range(12)]
    Q.loft([q(1.722, .008), q(1.733, .016), q(1.745, .008)], HD_, PR, hexc(0xc8bcb8)); P.add(orient(Q, radial((0, 0, 0))))
    mantle(P, [(1.500, -.010, .108, .098), (1.462, -.010, .150, .118), (1.418, -.012, .226, .152)], K1, n=10, jag=.022)
    # duas marcas de lagrima no pano
    for x, z, L in ((.034, 1.640, .085), (-.034, 1.640, .055)): patch(P, [(x - .006, z), (x, z + .012), (x + .006, z), (x + .002, z - L), (x - .002, z - L)], lambda a, b: .150 - abs(a) * .45 + max(0, 1.62 - b) * .06, PR, hexc(0xd8ccc8))
    return P

def mask_porcelain():
    P = Part(); ahood(P, None, K0); P1, P2 = BOL, BO
    rows = [(1.768, .040, .112, .020), (1.735, .070, .133, .048), (1.672, .086, .146, .076), (1.608, .083, .150, .080), (1.546, .062, .144, .062), (1.496, .028, .130, .024)]
    # canto superior esquerdo quebrado: falta uma lasca, ve-se o vazio
    faceplate(P, rows, VC, P1, shade=lambda i, j: (1.0, 1.04, 1.04, 1.0, .94, .84)[i] * (1 - .035 * abs(j - 4)), skip=lambda i, j: (i == 0 and j <= 2) or (i == 1 and j <= 0) or (i == 1 and j == 1))
    void(P, y=.122, z=1.632, rx=.082, rz=.128, back=.09)
    yy = lambda x, z: .1535 - abs(x / .086) ** 2.2 * .078 - abs(z - 1.625) ** 2 * 1.3
    D = hexc(0x1a1416)
    for pts in ([(-.030, 1.715), (-.022, 1.716), (-.006, 1.672), (-.011, 1.668)], [(-.011, 1.668), (-.006, 1.672), (.012, 1.640), (.009, 1.634)], [(.009, 1.634), (.013, 1.640), (.006, 1.590)], [(-.010, 1.670), (-.006, 1.664), (-.046, 1.640)], [(.010, 1.640), (.012, 1.634), (.044, 1.622)]): patch(P, pts, yy, VC, D)
    # orbitas apenas sugeridas (sem olhos): dois vincos de palpebra
    for sg in (1, -1): patch(P, [(sg * .014, 1.652), (sg * .032, 1.645), (sg * .056, 1.653), (sg * .033, 1.6485)], yy, VC, BOD)
    # mancha de sangue na borda, broche e murca
    patch(P, [(.018, 1.528), (.040, 1.548), (.034, 1.575), (.026, 1.556)], lambda a, b: yy(a, b) + .001, PR, hexc(0xf0e4e0))
    mantle(P, [(1.510, -.008, .100, .094), (1.468, -.010, .146, .122), (1.424, -.012, .218, .156), (1.408, -.012, .222, .160)], K1, n=12, jag=.022, matcol=lambda i, j: (VC, BLD) if i == 2 else (VC, K2))
    for sg in (1, -1): gemstone(P, (sg * .040, .122, 1.468), (sg * .3, 1, .3), .010, W('chest'), col=GO, tip=GOL, mat=ME, setting=None)
    return P

def mask_gold():
    P = Part(); void(P, y=.108, z=1.632, rx=.082, rz=.128, back=.08); ahood(P, GO, BL, col=lambda i, j: K1 if j % 2 else K0, pk=.02)
    # rosto esculpido: 11 colunas, testa, palpebras fechadas, nariz, labios
    U = [-1, -.74, -.50, -.28, -.10, 0, .10, .28, .50, .74, 1]
    rows = [(1.754, .044, .108, .020, {}), (1.722, .068, .128, .040, {}), (1.690, .078, .136, .054, {3: .003, 7: .003}), (1.668, .080, .137, .060, {2: -.004, 3: -.010, 4: .004, 5: .010, 6: .004, 7: -.010, 8: -.004}), (1.650, .080, .137, .062, {2: .004, 3: .003, 5: .016, 7: .003, 8: .004}),
            (1.622, .078, .137, .062, {2: .003, 3: .002, 4: .006, 5: .028, 6: .006, 7: .002, 8: .003}), (1.608, .075, .137, .060, {4: .0, 5: .006, 6: .0}), (1.590, .068, .136, .054, {4: .008, 5: .006, 6: .008}), (1.580, .064, .134, .050, {4: .000, 5: -.001, 6: .000}), (1.566, .058, .133, .046, {4: .008, 5: .009, 6: .008}), (1.522, .026, .128, .016, {5: .004})]
    R = [[V((hw * u, y - cv * abs(u) ** 2.2 + d.get(k, 0), z)) for k, u in enumerate(U)] for z, hw, y, cv, d in rows]
    Q = Part(); Q.loft(R, HD_, ME, mix(GO, GOL, .45), closed=False, smooth=True, shade=lambda i, j: (1.05, 1.1, 1.14, .66, 1.05, 1.04, .80, 1.12, .55, 1.08, .85)[i] * (1 - .03 * abs(j - 5))); P.add(orient(Q, lambda p: Y))
    # fenda das palpebras e lagrima de sangue
    for sg in (1, -1): patch(P, [(sg * .012, 1.652), (sg * .026, 1.647), (sg * .046, 1.652), (sg * .027, 1.6505)], lambda a, b: .1435 - abs(a / .08) ** 2.2 * .062, VC, VOID)
    yy = lambda a, b: .1465 - abs(a / .078) ** 2.2 * .062
    patch(P, [(-.0265, 1.648), (-.0305, 1.590), (-.0245, 1.574), (-.0185, 1.590), (-.0235, 1.648)], yy, GL, GB); patch(P, [(-.0285, 1.590), (-.0245, 1.579), (-.0215, 1.590), (-.0245, 1.604)], lambda a, b: yy(a, b) + .002, GL, GBL)
    # diadema: tres laminas de ouro sobre o capuz e meia-lua
    for x, L, y in ((0, .150, .150), (.046, .095, .135), (-.046, .095, .135)):
        b = V((x, y - .030, 1.800 - abs(x) * .55)); P.spike(b - Z * .02, b + V((x * .9, -.030, L)), .017, 4, HD_, ME, GOL, hint=Y, flat=.55, tipshade=1.25)
    gemstone(P, (0, .164, 1.785), (0, 1, .5), .013, HD_)
    mantle(P, [(1.510, -.008, .100, .094), (1.468, -.010, .146, .122), (1.420, -.012, .222, .158), (1.402, -.012, .228, .164)], K1, n=12, jag=.024, matcol=lambda i, j: (ME, GO) if i == 2 else (VC, K1 if j % 2 else K0))
    return P

# ================================================================================================ adagas (par)
def dblade(P, st, mat, flat, edge, cap=True):
    """Lamina curta: st = (s, dentro, fora, espessura, centro); gume nos dois lados, no plano HT x HD."""
    P.blade(GRIP, HD, HT, HP, st, HR, mat, (flat, edge))
def dgrip(P, a, b, r, c1, c2, mat=VC, m=5):
    rod(P, [(lerp(a, b, i / (m - 1)), 0, 0) for i in range(m)], [(r * 1.1 + (.0025 if i % 2 else 0), r * .85 + (.0025 if i % 2 else 0)) for i in range(m)], 5, mat, lambda i, j: c1 if i % 2 else c2, cap0=True, cap1=True)
def stripes(P, polys, p, mat, col):
    for sg in (1, -1):
        for f in polys:
            ids = [P.vert(at(s, d, sg * p), HR) for s, d in f]; a, b, c = (P.v[i][0] for i in ids[:3]); P.face(ids if (b - a).cross(c - a).dot(HP) * sg > 0 else ids[::-1], mat, col, False, mat != GL)
def guard(P, pts, rad, col, n=4): rod(P, pts, rad, n, ME, col, cap0=True, cap1=True, phase=math.pi / 4)

def rust():
    P = Part(); I, R, E = hexc(0x6a6466), hexc(0x5e2e28), hexc(0xa49c98); rng = random.Random(6)
    dblade(P, [(.055, .022, .022, .007, 0), (.150, .024, .023, .007, 0), (.168, .010, .023, .006, .002), (.190, .025, .022, .006, 0), (.275, .022, .020, .006, .003), (.292, .021, .008, .006, 0), (.315, .018, .017, .005, .004), (.375, .003, .008, .003, .012)], ME, I, E)
    for f in P.f: f[2] = mix(f[2], R, max(0, rng.uniform(-.8, .8)))
    guard(P, [(.050, -.050, .004), (.056, 0, 0), (.050, .046, -.004)], [.009, .012, .008], mix(I, R, .5)); dgrip(P, -.085, .046, .0145, BOD, mul(BOD, .7)); P.box(at(-.094), HD, HP, HT, (.016, .015, .012), HR, ME, mix(I, R, .4), taper=.7)
    sheet(P, [[at(-.080, .010 + .004, -.012), at(-.080, .010, .012)], [at(-.130, .030, -.010), at(-.128, .028, .012)], [at(-.190, .036, 0), at(-.205, .040, .010)]], HR, PR, hexc(0xa89c98), lambda p: HD, back=hexc(0x786c68), shade=[.8, 1, 1.15]); return P.both()
def diron():
    P = Part(); dblade(P, [(.060, .013, .013, .008, 0), (.095, .024, .024, .008, 0), (.130, .017, .017, .0075, 0), (.300, .016, .016, .0065, 0), (.430, .001, .001, .001, 0)], ME, K2, hexc(0xb9b2ae))
    stripes(P, [[(.10, -.004), (.10, .004), (.32, .0025), (.32, -.0025)]], .0092, ME, GO)
    guard(P, [(.082, -.062, 0), (.056, -.034, 0), (.052, 0, 0), (.056, .034, 0), (.082, .062, 0)], [.002, .0085, .0115, .0085, .002], K3); dgrip(P, -.085, .046, .0135, K1, K0)
    band(P, at(-.112), HD, HT, .012, .024, .005, 0, 360, 6, HR, ME, GO, closed=True); return P.both()
def fang():
    P = Part(); cv = lambda s: -.075 * max(0, (s - .06) / .38) ** 2 * 1.0 + .030 * math.sin(max(0, (s - .06) / .38) * math.pi)
    S = [.062, .13, .21, .29, .365, .425]; W_ = [.024, .025, .022, .0165, .010, .0]
    P.loft([[at(s, cv(s) + math.cos(a) * w, math.sin(a) * w * .62) for a in [2 * math.pi * k / 6 for k in range(6)]] for s, w in zip(S, W_)], HR, VC, lambda i, j: (BOD, BO, BO, BOL, BOL)[i], shade=lambda i, j: (.85, .95, 1, 1.05, 1.12, 1.2)[i] * (1.08 if j in (0, 3) else .94))
    # capsula de ouro com dentes subindo pela presa
    P.loft([[at(s, cv(max(.062, s)) + math.cos(a) * w, math.sin(a) * w * .68) for a in [2 * math.pi * k / 6 for k in range(6)]] for s, w in ((.040, .020), (.066, .031), (.092, .028))], HR, ME, lambda i, j: GO if i else GOD, cap0=True, shade=[.85, 1.05, 1.15])
    for k in range(6):
        a = 2 * math.pi * (k + .5) / 6; q = lambda s, a_, w: at(s, cv(s) + math.cos(a_) * w, math.sin(a_) * w * .68); ids = [P.vert(p, HR, m) for p, m in ((q(.092, a - .50, .0275), 1), (q(.092, a + .50, .0275), 1), (q(.092 + (.062 if k % 2 else .040), a, .0262), 1.25))]
        x = (P.v[ids[1]][0] - P.v[ids[0]][0]).cross(P.v[ids[2]][0] - P.v[ids[0]][0]); c = P.v[ids[2]][0] - at(.12, cv(.12)); P.face(ids if x.dot(c) > 0 else ids[::-1], ME, GOL)
    for sg in (1, -1): thorn(P, (.052, sg * .018, 0), (.100, sg * .066, 0), .010, ME, GOL, mid=(.056, sg * .048, 0), n=4, hint=HP)
    dgrip(P, -.085, .042, .0140, BLD, K1); octa(P, at(-.104), (HD * .017, HP * .015, HT * .022), ME, GO, GOL, n=5); octa(P, at(.056, 0, .022), (HD * .008, HP * .005, HT * .011), GL, GB, GBL, n=4); octa(P, at(.056, 0, -.022), (HD * .008, HP * .005, HT * .011), GL, GB, GBL, n=4); return P.both()
def dgold():
    def one(gl, gll, flat, edge):
        P = Part(); wv = lambda s: .012 * math.sin((s - .08) * 26)
        dblade(P, [(s, w, w, t, wv(s)) for s, w, t in ((.070, .020, .009), (.110, .030, .009), (.165, .021, .0085), (.225, .025, .008), (.290, .019, .0075), (.355, .018, .0065), (.480, .001, .001))], ME, flat, edge)
        ss = [.095, .165, .225, .290, .355, .425]; ww = [.003, .0065, .0055, .0060, .0045, .0005]
        for a, b, x, y in zip(ss, ss[1:], ww, ww[1:]): stripes(P, [[(a, wv(a) - x), (a, wv(a) + x), (b, wv(b) + y), (b, wv(b) - y)]], .0105, GL, gl)
        # guarda: crescente com o sol negro no centro
        c = at(.056)
        for sg in (1, -1): guard(P, [(.040, sg * .010, 0), (.034, sg * .050, 0), (.066, sg * .084, 0), (.120, sg * .080, 0)], [.013, .011, .009, .001], GOL if gl is GG else GO, n=3)
        for sg in (1, -1):
            cc = c + HP * sg * .012; flatring(P, cc, HD, HT, .012, .022, 6, HR, ME, GOL, sides=(sg if (HD.cross(HT)).dot(HP) > 0 else -sg,)); ids = [P.vert(cc + HP * sg * .001 + (HD * math.sin(2 * math.pi * k / 6) + HT * math.cos(2 * math.pi * k / 6)) * .010, HR) for k in range(6)]
            a_, b_, d_ = (P.v[i][0] for i in ids[:3]); P.face(ids if (b_ - a_).cross(d_ - a_).dot(HP) * sg > 0 else ids[::-1], GL, gll, ao=False)
        dgrip(P, -.085, .040, .0140, K1, GOD, m=4); octa(P, at(-.106), (HD * .016, HP * .014, HT * .026), GL, gl, gll, n=4); return P
    return Part().add(one(GG, GGL, K1, GOL)).add(one(GB, GBL, GO, hexc(0xe8c878)).mirrored())
def dmorvak():
    P = Part(); S1, S2, S3 = hexc(0x2b272e), hexc(0x4a434d), hexc(0x8d8288); cv = lambda s: -.030 * math.sin((s - .06) * 7.0)
    dblade(P, [(s, l, r, t, cv(s)) for s, l, r, t in ((.055, .024, .024, .012), (.120, .034, .026, .012), (.150, .022, .028, .011), (.215, .026, .040, .011), (.245, .025, .022, .010), (.320, .034, .020, .009), (.350, .017, .019, .008), (.430, .013, .014, .006), (.540, .001, .001, .001))], ME, S1, S3)
    ss = [.075, .145, .215, .285, .355, .440]; ww = [.004, .0085, .006, .008, .0055, .0005]
    for a, b, x, y in zip(ss, ss[1:], ww, ww[1:]): stripes(P, [[(a, cv(a) - x), (a, cv(a) + x), (b, cv(b) + y), (b, cv(b) - y)]], .0135, GL, GB)
    for s, sg, L in ((.120, -1, .052), (.215, 1, .058)): thorn(P, (s - .014, cv(s) + sg * .018, 0), (s + .052, cv(s) + sg * (.022 + L), 0), .0085, ME, GO, mid=(s, cv(s) + sg * (.018 + L * .7), 0), hint=HP)
    for k, (d, p) in enumerate(((.055, 0), (-.055, 0), (.020, .034), (-.020, -.034))): thorn(P, (.046, d * .2, p * .2), (.098 - .05 * (k > 1), d * 1.35, p * 1.3), .0110, ME, S2, mid=(.040, d, p), n=3)
    dgrip(P, -.090, .040, .0150, BLD, S1, m=4); octa(P, at(-.112), (HD * .015, HP * .015, HT * .024), GL, GB, GBL, n=4)
    return P.both()

def build():
    return {'dagger_rust': rust(), 'dagger_iron': diron(), 'dagger_fang': fang(), 'dagger_gold': dgold(), 'dagger_morvak': dmorvak(),
            'mask_cloth': mask_cloth(), 'mask_porcelain': mask_porcelain(), 'mask_gold': mask_gold(), 'garb_rags': rags(), 'garb_leather': leather(), 'garb_shadow': shadow()}
