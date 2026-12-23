"""Cabelos (mat_hair): 1 curto baguncado, 2 longo preso, 3 moicano com laterais raspadas."""
from lib import *
from body import hp, HA, VC, LEATHER_D, HO

HEADW = W('head')
def cap(line, off=.022, edge=.014, shade=(.5, .72, .95, 1.03, 1.05), col=.92):
    """Calota: segue os niveis do cranio (para nao cortar a testa) da linha do cabelo ao topo."""
    P = Part(); lv = lambda j: line[min(j, 12 - j)]
    rs = [[hp(f(lv(j)), j, o) for j in range(12)] for f, o in ((lambda a: a, .002), (lambda a: a + .1, edge), (lambda a: (a + .2 + 8) / 2, off), (lambda a: 8.0, off * 1.1), (lambda a: 9.0, off * 1.1))]
    P.loft(rs, HEADW, HA, g(col), shade=shade, cap1=True, smooth=True)
    return P

def lock(P, a, m, t, r, col=.96, n=3, w=HEADW, tk=.40, sh=(.72, 1.05, 1.12)):
    """Mecha achatada que segue o cranio: pontos (nivel, coluna, afastamento) de raiz, meio e ponta."""
    A, M, T = hp(*a), hp(*m), hp(*t); nrm = (M - V((0, -.01, 1.62))).normalized()
    P.tube([A, M, T], [(r * .8, r * tk), (r, r * tk), (0, 0)], n, w, HA, g(col), hint=nrm, shade=sh, phase=math.pi / 2 if n == 3 else 0)

def hair1():
    P = cap([7.2, 7.1, 6.6, 5.4, 4.3, 3.4, 3.2], off=.020)
    for i, k in enumerate([  # do redemoinho no topo para fora, em duas camadas; pontas viradas para cima
        ((8.8, 5.0, .010), (7.0, 5.9, .050), (4.6, 6.1, .060), .058), ((8.8, 4.2, .010), (7.0, 4.5, .046), (4.9, 4.5, .066), .054), ((8.8, 7.6, .010), (7.0, 7.4, .046), (4.8, 7.6, .064), .054),
        ((8.9, 3.4, .012), (7.4, 3.3, .044), (5.4, 3.0, .050), .050), ((8.9, 8.8, .012), (7.4, 8.7, .044), (5.5, 9.1, .052), .050),
        ((8.9, 4.0, .015), (8.4, 1.9, .062), (6.7, 1.75, .066), .052), ((8.9, 7.0, .015), (8.4, 11.0, .070), (6.6, 10.3, .062), .050),
        ((8.9, 5.5, .015), (8.5, .7, .076), (6.8, .9, .052), .050), ((8.9, 6.5, .015), (8.6, 11.7, .078), (7.0, 11.55, .060), .046),
        ((8.7, 6.0, .012), (8.9, 3.0, .046), (7.9, 1.6, .082), .046)]):
        lock(P, *k, col=.98 if i % 2 else .92)
    return P

def hair2():
    P = cap([7.35, 7.1, 6.5, 5.2, 3.6, 3.0, 2.8], off=.019)
    # mechas soltas emoldurando o rosto
    for sx, c0, c1 in ((1, 1.7, 3.0), (-1, 10.3, 9.0)):
        a, b = hp(7.6, c0, .018), hp(6.2, c0 + sx * .55, .020)
        P.tube([a, b + V((sx * .010, .006, 0)), hp(4.2, c0 + sx * .8, .022), hp(2.2, c0 + sx * .85, .026) + V((0, .004, -.035))],
               [(.018, .010), (.024, .012), (.020, .010), (0, 0)], 4, HEADW, HA, g(.97), hint=V((sx, .5, 0)), shade=[.85, 1.05, .98, .9], phase=math.pi / 4)
    # risco puxado para tras
    for c, s in ((.6, 1), (11.0, .96)):
        P.tube([hp(7.35, c, .010), hp(8.4, c * .7 if c < 6 else 11.4, .034), hp(7.8, 6, .034)], [(.026, .010), (.046, .018), (.022, .012)], 4, HEADW, HA, g(.97 * s), hint=V((0, .3, 1)), phase=math.pi / 4)
    # no + presilha + rabo
    k = hp(7.0, 6, .02); wt = [HEADW, HEADW, W(head=.85, neck=.15), W(head=.6, chest=.4), W(head=.4, chest=.6), W(head=.3, chest=.7)]
    P.tube([k + V((0, .02, .005)), k + V((0, -.030, .012))], [.030, .034], 6, HEADW, HA, g(.42), hint=V((0, 0, 1)), shade=[1, 1.2], cap1=True)
    pts = [k + V(p) for p in ((0, -.02, .012), (0, -.075, .030), (.005, -.125, -.040), (.004, -.120, -.150), (-.004, -.095, -.260), (.010, -.085, -.370))]
    P.tube(pts, [(.024, .024), (.046, .042), (.058, .050), (.052, .042), (.036, .030), (0, 0)], 5, wt, HA, g(.95), hint=V((0, 0, 1)), shade=[.7, 1.05, 1, .92, .85, .8])
    P.spike(pts[2] + V((.020, -.01, .0)), pts[4] + V((.060, -.05, .03)), .034, 3, W(head=.5, chest=.5), HA, g(.9), flat=.6)
    return P

def hair3():
    # laterais raspadas: sombra rente
    P = cap([7.5, 7.3, 6.9, 5.6, 4.4, 3.6, 3.4], off=.012, edge=.007, shade=(.9, .95, 1, 1, 1), col=.55)
    # crista em laminas sobrepostas, da testa a nuca
    seq = [(7.45, 0, (0, .62, .78), .135, .050), (8.15, 0, (0, .42, .90), .165, .056), (8.85, 0, (0, .12, 1), .185, .060), (8.95, 6, (0, -.25, .97), .190, .062),
           (8.2, 6, (0, -.62, .78), .175, .062), (6.9, 6, (0, -.90, .42), .150, .060), (5.3, 6, (0, -.97, -.10), .115, .050), (4.0, 6, (0, -.85, -.5), .085, .036)]
    for i, (lv, c, d, L, r) in enumerate(seq):
        d = V(d).normalized(); b = hp(lv, c, .002); sx = (-1) ** i * .006
        u = V((1, 0, 0)); f = d.cross(u)
        rings = [[c + u * x * a + f * y * e for x, y in ((-1, 0), (0, -1), (1, 0), (0, 1))] for c, a, e in
                 ((b - d * .02, .036, r), (b + d * L * .5 + V((sx, 0, 0)), .026, r * .95), (b + d * L + V((sx * 2, -.034, -.006)), 0, 0))]
        P.loft(rings, HEADW, HA, g(.97), shade=[.6, .98, 1.12])
    return P

def build(): return {'hair_1': hair1(), 'hair_2': hair2(), 'hair_3': hair3()}
