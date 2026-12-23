"""Base do modulo gear: importa a biblioteca do heroi (chars/lib.py, chars/rig.py, somente leitura) e acrescenta
paleta, grades de pano com frisos embutidos (sem z-fighting), mangas, saias longas, decalques e quadro da mao."""
import os, sys, math, random
HERE = os.path.dirname(os.path.abspath(__file__)); CH = os.path.abspath(os.path.join(HERE, '../chars'))
if CH not in sys.path: sys.path.append(CH)
from lib import *
from mathutils.interpolate import poly_3d_calc
import rig
from rig import J, SH, EL, WR, HD, HT, HP, HS, GRIP

PR, SE, VC, ME, GL = 'mat_primary', 'mat_secondary', 'mat_vc', 'mat_metal', 'mat_glow'
X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1))
# paleta rigida: preto, ouro, sangue, osso
K0, K1, K2, K3, K4 = (hexc(h) for h in (0x141216, 0x25222a, 0x37333c, 0x514b55, 0x78707a))
VOID = hexc(0x060507)
GO, GOL, GOD = hexc(0xbd8d3c), hexc(0xf0d28e), hexc(0x6f5024)
BL, BLL, BLD = hexc(0x8f1622), hexc(0xc92431), hexc(0x4d0d16)
BO, BOL, BOD = hexc(0xcfc3aa), hexc(0xefe7d6), hexc(0x8b7f6b)
GG, GGL = hexc(0xffb52e), hexc(0xffefb4)          # brilho de ouro
GB, GBL = hexc(0xf0101f), hexc(0xff6a55)          # brilho de sangue

def s01(t): t = max(0, min(1, t)); return t * t * (3 - 2 * t)
def top4(w):
    k = sorted(w.items(), key=lambda a: -a[1])[:4]; s = sum(v for _, v in k); return {a: v / s for a, v in k if v / s > .004}
def tw(p, *_):
    """Tronco: hips/spine/chest pela altura, com a clavicula perto do ombro."""
    z = p.z
    w = wmix(W('hips'), W('spine'), s01((z - 1.0) / .10)) if z < 1.10 else wmix(W('spine'), W('chest'), s01((z - 1.12) / .14))
    t = s01((abs(p.x) - .11) / .10) * s01((z - 1.32) / .08) * .45
    return wmix(w, W('shoulder_r' if p.x > 0 else 'shoulder_l'), t)
def rw(p, *_, cape=.55, k=.94):
    """Saia longa: cada lado acompanha a sua perna (atras cola na canela, na frente pende do joelho); o centro das costas segue a capa."""
    if p.z > 1.02: return tw(p)
    z = p.z; t = s01((1.02 - z) / .20) * k; r = s01((p.x + .09) / .18)
    b = s01((.03 - p.y) / .16); t *= 1 - .20 * s01((.55 - z) / .4); c = b * (1 - s01(abs(p.x) / .15)) * cape * s01((.98 - z) / .25)
    sh = s01((lerp(.55, .68, b) - z) / lerp(.28, .34, b)) * lerp(.36, .70, b); c2 = s01((.95 - z) / .35)
    q = t * (1 - c); return top4({'hips': 1 - max(t, c), 'thigh_r': q * r * (1 - sh), 'thigh_l': q * (1 - r) * (1 - sh), 'shin_r': q * r * sh,
                                  'shin_l': q * (1 - r) * sh, 'cape_1': c * (1 - c2), 'cape_2': c * c2})
def cw(z0=1.44):
    """Capa curta presa ao peito: chest -> cape_1 -> cape_2."""
    def f(p, *_):
        a = s01((z0 - p.z) / .20); b = s01((1.10 - p.z) / .26)
        return {k: v for k, v in (('chest', 1 - a), ('cape_1', a * (1 - b)), ('cape_2', a * b)) if v > .004}
    return f

def ell(a, rx, ry, y, z, pw=2.3):
    r = math.radians(a); s, c = math.sin(r), math.cos(r); e = 2 / pw
    return V((math.copysign(abs(s) ** e, s) * rx, y + math.copysign(abs(c) ** e, c) * ry, z))
def mirror_cols(half, back=True):
    """[a0, a1, ...] (0 < a < 180) -> colunas simetricas em volta do corpo, da esquerda-tras para a direita-tras."""
    return [-a for a in reversed(half)] + list(half) + ([180] if back else [])
def cell(v, i, j): return v(i, j) if callable(v) else v
def orient(Q, fn):
    """Vira as faces para que a normal concorde com fn(centro)."""
    for f in Q.f:
        ps = [Q.v[i][0] for i in f[0]]; n = V()
        for i in range(len(ps)): n += (ps[i] - ps[0]).cross(ps[(i + 1) % len(ps)] - ps[0])
        if n.dot(fn(sum(ps, V()) / len(ps))) < 0: f[0] = f[0][::-1]
    return Q
def radial(c, k=(1, 1, 0)):
    c = V(c); k = V(k); return lambda p: V(((p.x - c.x) * k.x, (p.y - c.y) * k.y, (p.z - c.z) * k.z))
def flipped(Q):
    for f in Q.f: f[0] = f[0][::-1]
    return Q
def sheet(P, rings, w, mat, col, out, shade=1.0, smooth=True, closed=False, skip=None, back=None, backmat=None, backfrom=0, backshade=None):
    """Pano aberto ou fechado. out: fn(centro) -> direcao externa. back: cor do avesso (ou None)."""
    Q = Part(); Q.loft(rings, w, mat, col, closed=closed, smooth=smooth, shade=shade, skip=skip); P.add(orient(Q, out))
    if back is not None:
        B = Part(); r = rings[backfrom:]; sk = (lambda i, j: skip(i + backfrom, j)) if skip else None
        B.loft(r, w, backmat or mat, back, closed=closed, smooth=smooth, shade=backshade or .9, skip=sk); P.add(flipped(orient(B, out)))
    return rings

class tree:
    """Superficie de uma peca: raycast + peso interpolado da face sob o ponto (decalques deformam junto com o pano)."""
    def __init__(self, P):
        self.b = BVHTree.FromPolygons(*P.bvh()); self.f = [list(f[0]) for f in P.f]; self.v = [(V(a), dict(w)) for a, w, _ in P.v]
        self.ray_cast = self.b.ray_cast
    def w(self, p):
        h = self.b.find_nearest(p); f = self.f[h[2]]; o = {}
        for i, k in zip(f, poly_3d_calc([self.v[i][0] for i in f], h[0])):
            for b, x in self.v[i][1].items(): o[b] = o.get(b, 0) + x * k
        return top4(o)
def surf(t, a, z, off=0.0):
    r = math.radians(a); d = V((math.sin(r), math.cos(r), 0)); h = t.ray_cast(d * .9 + Z * z, -d)
    return (h[0] if h[0] else d * .12 + Z * z) + d * off
def strap(P, t, path, wd, col, mat=VC, w=None, off=.004, th=.009, shade=1.0, flat=False):
    pts = [surf(t, a, z, off) for a, z in path]; R = []
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(0, i - 1)]).normalized(); n = V((p.x, p.y, 0)).normalized(); s = d.cross(n).normalized()
        R.append([p - s * wd, p + s * wd] if flat else [p - s * wd - n * .003, p + n * th, p + s * wd - n * .003])
    Q = Part(); Q.loft(R, w or (lambda p, i, j: t.w(p)), mat, col, closed=False, shade=(lambda i, j: (.82, 1.12, .82)[j] * shade) if not flat else shade); P.add(orient(Q, radial((0, 0, 0))))
def decal(P, t, polys, mat, col, off=.006, w=tw, sg=1):
    """Poligonos (x, z) projetados na frente (sg=1) ou nas costas (sg=-1)."""
    for poly in polys:
        ids = []
        for x, z in poly:
            h = t.ray_cast(V((x, .9 * sg, z)), -Y * sg); q = (h[0] if h[0] else V((x, .15 * sg, z))) + Y * off * sg; ids.append(P.vert(q, t.w(q)))
        a, b, c = (P.v[i][0] for i in ids[:3]); P.face(ids if (b - a).cross(c - a).y * sg > 0 else ids[::-1], mat, col, False, mat != GL)
def eye(P, t, x, z, s, w=tw, off=.007, lash=True, iris=GG, sg=1, white=GO):
    """Olho bordado: amendoa de ouro, iris acesa, pupila-fenda e cilios."""
    k = lambda pts: [(x + a * s, z + b * s) for a, b in pts]
    decal(P, t, [k([(-1, 0), (-.42, -.42), (.42, -.42), (1, 0), (.42, .42), (-.42, .42)])], ME, white, off, w, sg)
    decal(P, t, [k([(-.72, 0), (-.28, -.27), (.28, -.27), (.72, 0), (.28, .27), (-.28, .27)])], VC, K0, off + .003, w, sg)
    decal(P, t, [k([(0, -.30), (.30, 0), (0, .30), (-.30, 0)])], GL, iris, off + .006, w, sg)
    if lash: decal(P, t, [k(q) for q in ([(-.10, .50), (.10, .50), (0, 1.05)], [(-.62, .40), (-.46, .52), (-.78, .86)], [(.62, .40), (.46, .52), (.78, .86)])], ME, white, off, w, sg)
def gemstone(P, c, n, r, w, col=GB, tip=GBL, mat=GL, setting=GO, k=1.35):
    """Gema em losango com engaste de ouro."""
    n = V(n).normalized(); u, v = frame(n, Z); q = lambda s, h: [V(c) + n * h + u * a * r * s + v * b * r * s * k for a, b in ((0, 1), (1, 0), (0, -1), (-1, 0))]
    if setting: P.loft([q(1.45, -.004), q(1.25, .008)], w, ME, setting, shade=[.8, 1.15], cap1=True)
    P.loft([q(1, .008), q(.35, .008 + r * .7)], w, mat, lambda i, j: col if j % 2 else mix(col, tip, .5), cap1=True, capcol=tip)
def limb(P, a, b, rows, w, mat, col, shade=1.0, n=8, hint=Y, off=V(), phase=.5, smooth=True, fn=None, **k):
    """Tubo ao longo do osso a->b; rows = (t, rx, ry)."""
    a, b = V(a), V(b); d = b - a; u, v = frame(d, hint)
    if u.x < 0: u = -u
    R = [[(fn(i, q) if fn else V()) + a + d * t + off + u * math.sin(q) * rx + v * math.cos(q) * ry for q in (2 * math.pi * (m + phase) / n for m in range(n))] for i, (t, rx, ry) in enumerate(rows)]
    Q = Part(); Q.loft(R, w, mat, col, shade=shade, smooth=smooth, **k); P.add(Q); return R

# --- manga larga ---------------------------------------------------------------------------------------------------
_d1, _d2 = (EL - SH), (WR - EL)
OD = V((.62, -.70, -.22)); OD = (OD - _d2.normalized() * OD.dot(_d2.normalized())).normalized()   # lado do cotovelo: para onde a manga pende
def sleeve(P, rows, mat, col, lining, drop, tip, n=8, linmat=VC, shade=None, linfrom=-3, lin=None, fold=.05, lag=.30):
    """rows: (s, raio) com s em 0..1 = ombro->cotovelo e 1..2 = cotovelo->punho. A boca pende 'drop' m para o lado do cotovelo e 'tip' m alem do punho."""
    m = (_d1.normalized() + _d2.normalized()).normalized(); R, WW = [], []
    for s, r in rows:
        if s <= 1: c = SH + _d1 * s; ax = _d1 if s < .85 else m
        else: c = EL + _d2 * (s - 1); ax = _d2
        ux, v = frame(ax, -OD); e = max(0, (s - 1.0)) ** 1.6; row, ww = [], []
        for j in range(n):
            a = 2 * math.pi * j / n; q = -v * math.cos(a) + ux * math.sin(a); g_ = max(0, math.cos(a))    # j=0 -> ponta que pende
            p = c + q * r * (1 + (fold if j % 2 else -fold) * min(1, e + .15)) + OD * drop * e * g_ ** 1.25 + _d2.normalized() * tip * e * g_ ** 1.5
            row.append(p)
            if s <= .02: q_ = W(shoulder_r=.7, upper_arm_r=.3) if s < -.05 else W(shoulder_r=.55, upper_arm_r=.45)
            elif s <= .8: q_ = wmix(W(shoulder_r=.35, upper_arm_r=.65), W('upper_arm_r'), s01(s / .35))
            elif s <= 1.0: q_ = W(upper_arm_r=.62, forearm_r=.38)
            else: q_ = wmix(W(upper_arm_r=.38, forearm_r=.62), W('forearm_r'), s01((s - 1) / .3)); q_ = wmix(q_, W('upper_arm_r'), lag * e * g_)
            ww.append(q_)
        R.append(row); WW.append(ww)
    w = lambda p, i, j: WW[i][j]; sh = shade or (lambda i, j: (1.08 if j % 2 else .86) * lerp(.9, 1.05, i / len(R)))
    Q = Part(); Q.loft(R, w, mat, col, shade=sh, smooth=True); P.add(Q)
    K = lin or list(range(len(R) + linfrom, len(R)))   # aneis usados pelo forro: precisa comecar no cotovelo, senao a manga "some" vista por dentro
    B = Part(); B.loft([R[k] for k in K], lambda p, i, j: WW[K[i]][j], linmat, lining, smooth=True, shade=lambda i, j: (.35, .9, 1.1, 1.1)[i + (1 if i and len(K) == 2 else 0)]); P.add(flipped(B))
    return R

# --- armas: quadro da mao -----------------------------------------------------------------------------------------
HR = W('hand_r')
def at(s, d=0, p=0): return GRIP + HT * s + HD * d + HP * p
def rod(P, pts, rad, n, mat, col, hint=HP, w=HR, **k):   # pts em (s, d, p)
    return P.tube([at(*q) for q in pts], rad, n, w, mat, col, hint=hint, **k)
def thorn(P, b, t, r, mat, col, mid=None, n=3, hint=HD, w=HR, **k):
    P.spike(at(*b), at(*t), r, n, w, mat, col, mid=at(*mid) if mid else None, hint=hint, **k)
def octa(P, c, axes, mat, col, tip, w=HR, n=6):
    """Bipiramide: axes = (u*ru, v*rv, a*ra)."""
    u, v, a = axes; c = V(c)
    P.loft([[c - a] * n, [c + u * math.cos(2 * math.pi * j / n) + v * math.sin(2 * math.pi * j / n) for j in range(n)], [c + a] * n], w, mat, lambda i, j: tip if i else col, ao=mat != GL)
def band(P, c, u, v, r0, r1, th, a0, a1, n, w, mat, col, face=None, closed=False, r1fn=None):
    """Aro chato (arco de a0 a a1 graus) no plano u,v com espessura th: frente, costas, bordas. face = cor/mat opcional da frente/tras."""
    a_ = V(u).cross(V(v)).normalized(); R = []
    for i in range(n + 1):
        a = math.radians(lerp(a0, a1, i / n)); d = V(u) * math.sin(a) + V(v) * math.cos(a); ro = r1fn(i) if r1fn else r1
        R.append([V(c) + d * r0 + a_ * th, V(c) + d * ro + a_ * th * .3, V(c) + d * ro - a_ * th * .3, V(c) + d * r0 - a_ * th])
    fm, fc = face or (mat, col)
    P.loft(R, w, lambda i, j: fm if j == 3 else mat, lambda i, j: fc if j == 3 else col, cap0=not closed, cap1=not closed, shade=lambda i, j: 1.12 if j in (1, 2) else .92, capcol=col)

def flatring(P, c, u, v, r0, r1, n, w, mat, col, sides=(1, -1), a0=0, a1=360, ao=False):
    """Aro sem espessura (duas faces): brilhos e frisos baratos."""
    nn = V(u).cross(V(v)).normalized(); closed = a1 - a0 >= 360; m = n if closed else n + 1
    for sg in sides:
        ids = [[P.vert(V(c) + (V(u) * math.sin(a) + V(v) * math.cos(a)) * r, w) for a in [math.radians(lerp(a0, a1, k / n)) for k in range(m)]] for r in (r0, r1)]
        for k in range(n):
            f = [ids[0][k], ids[0][(k + 1) % m], ids[1][(k + 1) % m], ids[1][k]]; a, b, d = (P.v[i][0] for i in f[:3])
            P.face(f if (b - a).cross(d - a).dot(nn) * sg > 0 else f[::-1], mat, col, False, ao)

def emblem(P, t, x, z, r, sg=-1, n=12, rays=8, off=.010, glow=None):
    """Sol negro bordado (aro + raios) projetado no pano; sg=-1 = costas."""
    k = lambda a, q: (x + math.sin(a) * q, z + math.cos(a) * q)
    A = [2 * math.pi * i / n for i in range(n)]
    decal(P, t, [[k(a, r * .74), k(a + 2 * math.pi / n, r * .74), k(a + 2 * math.pi / n, r), k(a, r)] for a in A], ME, GOL, off, sg=sg)
    if glow: decal(P, t, [[k(a, r * .62), k(a + 2 * math.pi / n, r * .62), k(a + 2 * math.pi / n, r * .72), k(a, r * .72)] for a in A], GL, glow, off, sg=sg)
    B = [2 * math.pi * i / rays for i in range(rays)]; decal(P, t, [[k(a - .16, r * 1.08), k(a + .16, r * 1.08), k(a, r * (1.85 if i % 2 == 0 else 1.45))] for i, a in enumerate(B)], ME, GO, off, sg=sg)
