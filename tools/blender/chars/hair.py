"""Cabelos (mat_hair) longos e dramaticos: 1 desgrenhado ate os ombros, 2 liso ate a cintura, 3 crista que vira crina, laterais raspadas."""
from lib import *
from body import hp, HA, HO

HEADW = W('head'); X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1))
def sm(t): t = max(0, min(1, t)); return t * t * (3 - 2 * t)
def hw(p, i=0, j=0):
    """Peso: cabeca -> pescoco/peito -> ossos da capa (o balanco da capa anima a ponta do cabelo)."""
    if p.z > 1.60: return HEADW
    t = sm((1.60 - p.z) / .20); a = wmix(HEADW, W(chest=1), t * (.92 if p.y < -.02 else .75))
    if p.y < -.06 and p.z < 1.46: a = wmix(a, W('cape_1'), sm((1.46 - p.z) / .22) * .85)
    return a
def cap(line, off=.022, edge=.014, shade=(.5, .72, .95, 1.03, 1.05), col=.92):
    P = Part(); lv = lambda j: line[min(j, 12 - j)]
    rs = [[hp(f(lv(j)), j, o) for j in range(12)] for f, o in ((lambda a: a, .002), (lambda a: a + .1, edge), (lambda a: (a + .2 + 8) / 2, off), (lambda a: 8.0, off * 1.1), (lambda a: 9.0, off * 1.1))]
    ap = sum(rs[-1], V()) / 12 + Z * .010; rs.append([ap] * 12)
    P.loft(rs, HEADW, HA, g(col), shade=(*shade, 1.08)); return P
def lock(P, pts, wd, tk=.34, col=.96, n=4, sh=None):
    """Mecha achatada por uma lista de pontos; largura por ponto, ponta fina."""
    pts = [V(p) for p in pts]; m = pts[len(pts) // 2]; nr = V((m.x, m.y + .02, 0)); nr = nr.normalized() if nr.length > .02 else V((0, -1, .2)); L = len(pts)
    P.tube(pts, [(a, a * tk) for a in wd], n, hw, HA, g(col), hint=nr, shade=sh or [lerp(.72, 1.12, i / (L - 1)) for i in range(L)], phase=0)

def hair1():
    P = cap([7.3, 7.0, 6.3, 5.0, 3.6, 2.6, 2.2], off=.022)
    # franja longa jogada para um lado, cobrindo um olho
    lock(P, [hp(8.7, 3.2, .012), hp(7.6, 1.2, .040), hp(5.9, .75, .038), hp(3.6, 1.1, .034), hp(1.4, 1.5, .030)], [.022, .034, .032, .022, .001])
    lock(P, [hp(8.7, 3.6, .012), hp(7.4, 2.2, .034), hp(5.4, 2.2, .034), hp(2.8, 2.5, .034), hp(1.2, 2.4, .040) - Z * .03], [.022, .036, .034, .024, .001], col=.90)
    lock(P, [hp(8.7, 8.8, .012), hp(7.5, 10.9, .038), hp(5.8, 10.3, .034), hp(3.2, 9.7, .034), hp(1.0, 9.8, .036) - Z * .02], [.020, .032, .032, .022, .001])
    # corpo: camadas ate os ombros, pontas para fora
    for i, (c, l, e) in enumerate(((3.1, .05, .03), (3.9, .10, .035), (4.8, .15, .03), (5.6, .19, .02), (6.4, .19, .02), (7.2, .15, .03), (8.1, .10, .035), (8.9, .05, .03))):
        k = .016 * (i % 2); o = hp(1.6, c, .034 + k); d = V((o.x, o.y + .02, 0)).normalized()
        lock(P, [hp(8.5, c, .014), hp(6.6, c, .036 + k), hp(3.8, c, .044 + k), o, o + d * e - Z * (l * .55 + .02), o + d * (e + .040) - Z * (l * .72 + .03)], [.026, .042, .044, .038, .022, .001], tk=.42, col=1.0 if i % 2 else .80)
    return P

def hair2():
    P = cap([7.5, 7.0, 6.2, 4.6, 3.0, 2.2, 2.0], off=.018)
    # repartido ao meio: duas cortinas lisas a frente dos ombros
    for sx, C in ((1, lambda c: c), (-1, lambda c: 12 - c)):
        z1 = 1.20 if sx > 0 else 1.13
        lock(P, [hp(8.9, C(.6), .010), hp(7.4, C(1.35), .030), hp(5.2, C(2.05), .030), hp(2.4, C(2.35), .030), V((sx * .082, .100, 1.46)), V((sx * .098, .160, 1.34)), V((sx * .088, .172, z1))], [.018, .034, .034, .032, .028, .024, .001], sh=[.9, 1.08, 1, .95, .9, .95, 1.1])
        lock(P, [hp(8.7, C(2.2), .010), hp(7.0, C(2.9), .030), hp(4.4, C(3.1), .030), hp(1.8, C(3.5), .030), V((sx * .110, .004, 1.49)), V((sx * .158, -.040, 1.455))], [.018, .036, .036, .034, .024, .001], col=.86)
    # manto liso pelas costas
    cols = 7; R = []
    for k, (z, y, hwd) in enumerate(((None, 4.2, 0), (None, 2.0, 0), (1.44, -.150, .090), (1.30, -.200, .092), (1.17, -.216, .082), (1.00, -.218, .052))):
        row = []
        for c in range(cols):
            u = c / (cols - 1) * 2 - 1; al = .010 * (1 if c % 2 else -1)
            if z is None: row.append(hp(y, 6 - u * 2.6, .030 + al * .5))
            else: row.append(V((u * hwd, y + abs(u) ** 2 * .050 + al, z + ((.05 if c % 2 else -.05) * (k == 5)) + (.05 * abs(u) if k == 5 else 0))))
        R.append(row)
    Q = Part(); Q.loft(R, hw, HA, g(.95), closed=False, flip=False, shade=lambda i, j: (.85, .95, 1, .98, .95, 1.05)[i] * (1.12 if j % 2 else .78))
    f = Q.f[2]; a, b, c = (Q.v[i][0] for i in f[0][:3])
    if (b - a).cross(c - a).y > 0:
        for f in Q.f: f[0] = f[0][::-1]
    P.add(Q.doubled(.5)); return P

def hair3():
    P = cap([7.6, 7.3, 6.7, 5.4, 4.2, 3.2, 3.0], off=.010, edge=.006, shade=(.9, .95, 1, 1, 1), col=.50)
    # crista alta varrida para tras, em laminas
    for i, (lv, c, d, L, r) in enumerate([(7.5, 0, (0, .55, .85), .080, .038), (8.2, 0, (0, .20, .98), .115, .044), (8.9, 0, (0, -.30, .95), .150, .048), (8.8, 6, (0, -.70, .72), .175, .050), (7.9, 6, (0, -.90, .42), .170, .050), (6.6, 6, (0, -.98, .08), .140, .046)]):
        d = V(d).normalized(); b = hp(lv, c, .000); sx = (-1) ** i * .007; f = d.cross(X)
        P.loft([[q + X * x * a + f * y * e for x, y in ((-1, 0), (0, -1), (1, 0), (0, 1))] for q, a, e in
                ((b - d * .02, .030, r), (b + d * L * .5 + V((sx, -.010, 0)), .023, r * .95), (b + d * L + V((sx * 2, -.060, .004)), 0, 0))], HEADW, HA, g(.97), shade=[.6, .98, 1.15])
    # crina longa descendo pelas costas
    for i, (x, z1, c) in enumerate(((0, 1.06, .97), (.034, 1.16, .86), (-.036, 1.12, .90))):
        lock(P, [hp(6.8, 6, .010) + X * x * .4, hp(5.0, 6, .066) + X * x, hp(2.8, 6, .076) + X * x * 1.2, V((x * 1.3, -.205, 1.42)), V((x * 1.5, -.222, 1.26)), V((x * 1.1, -.215, z1))], [.018, .026, .034, .030, .020, .001], tk=.75, col=c)
    return P

def build(): return {'hair_1': hair1(), 'hair_2': hair2(), 'hair_3': hair3()}
