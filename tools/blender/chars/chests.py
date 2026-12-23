"""Peitorais do Cavaleiro Oco: habito de recruta, cota enegrecida, armadura do juramento. Aco negro, ouro velho, sangue."""
from lib import *
from rig import SH, EL, J, eul
from body import *

X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1)); N = 10; PH = math.pi / 10
DARK, DARK_D, DARK_L = BLK, BLK_D, BLK_L; ROPE = hexc(0xb59a6a)
AMBER, AMBER_L = GGOLD, GGOLD_L

def smooth01(t): t = max(0, min(1, t)); return t * t * (3 - 2 * t)
def tw(p, i=0, j=0):
    """Peso do tronco pela altura; perto do ombro mistura a clavicula."""
    z = p.z
    if z < 1.10: w = wmix(W('hips'), W('spine'), smooth01((z - 1.0) / .10))
    else: w = wmix(W('spine'), W('chest'), smooth01((z - 1.12) / .14))
    t = smooth01((abs(p.x) - .11) / .10) * smooth01((z - 1.32) / .08) * .45
    return wmix(w, W('shoulder_r' if p.x > 0 else 'shoulder_l'), t)
def sw(p, i=0, j=0, k=.88):
    """Saiote: acompanha as coxas."""
    t = smooth01((1.0 - p.z) / .17) * k * (lerp(.40, 1, min(1, abs(p.x) / .11)) if p.y < -.05 else 1); r = smooth01((p.x + .07) / .14)
    q = smooth01((.60 - p.z) / .26) * .42    # abaixo do joelho acompanha um pouco a canela
    return {a: b for a, b in (('hips', 1 - t), ('thigh_r', t * r * (1 - q)), ('thigh_l', t * (1 - r) * (1 - q)), ('shin_r', t * r * q), ('shin_l', t * (1 - r) * q)) if b > .003}

def torso(P, prof, mat, col, shade=None, n=N, power=2.35, fn=None, **k):
    rings = [ring(V((0, y, z)), X, Y, rx, ry, n, power, math.pi / n, fn=(lambda j, x, yy, z=z: fn(z, x, yy)) if fn else None) for z, y, rx, ry in prof]
    P.loft(rings, tw, mat, col, shade=shade or 1.0, **k); return rings
def surf_tree(P): return BVHTree.FromPolygons(*P.bvh())
def surf(tree, a, z, off=0.0):
    """Ponto na superficie do tronco no angulo a (graus; 0 = frente, + = direita) e altura z."""
    r = math.radians(a); d = V((math.sin(r), math.cos(r), 0)); h = tree.ray_cast(d * .8 + Z * z, -d)
    return (h[0] if h[0] else d * .12 + Z * z) + d * off
def strap(P, tree, path, wd, col, mat=VC, w=None, off=.004, th=.009, shade=1.0):
    pts = [surf(tree, a, z, off) for a, z in path]; rings = []
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(0, i - 1)]).normalized(); n = V((p.x, p.y, 0)).normalized(); s = t.cross(n).normalized()
        rings.append([p - s * wd - n * .003, p + n * th, p + s * wd - n * .003])
    P.loft(rings, w or tw, mat, col, closed=False, flip=False, shade=lambda i, j: (.80, 1.12, .78)[j] * shade)
def stud(P, tree, a, z, s, col, mat=ME, w=None, off=.008, h=.012, sz=None):
    p = surf(tree, a, z, off); n = V((p.x, p.y, 0)).normalized(); rivet(P, p, n, s, w or tw(p), mat, col, h) if not sz else P.box(p + n * h * .5, n.cross(Z) * -1, Z, n, (s, sz, h * .5), w or tw(p), mat, col, taper=.6, bottom=False)
def rivet(P, p, n, s, w, mat=ME, col=GOLD, h=.012):
    P.spike(p - n * .004, p + n * h, s * 1.3, 4, w, mat, col, tipshade=1.2)
def on(tree, c, d, off=0.0, far=.6):
    """Ponto da superficie visto de fora, na direcao d a partir de c."""
    d = V(d).normalized(); h = tree.ray_cast(V(c) + d * far, -d); return (h[0] if h[0] else V(c) + d * .1) + d * off, d
def limb(P, bone, t0t1r, mat, col, shade, n=8, arc=None, w=None, off=V()):
    """Peca ao longo de um osso: aneis (t, rx, ry). arc=(a0,a1) graus: so uma casca aberta (0 = frente)."""
    a, b = J[bone][1], J[bone][2]; d = b - a; u, v = frame(d, Y); R = []
    if u.x < 0: u = -u
    for t, rx, ry in t0t1r:
        c = a + d * t + off
        A = [math.radians(lerp(arc[0], arc[1], k / (n - 1))) for k in range(n)] if arc else [2 * math.pi * (k + .5) / n for k in range(n)]
        R.append([c + u * math.sin(x) * rx + v * math.cos(x) * ry for x in A])
    Q = Part(); Q.loft(R, w or W(bone), mat, col, shade=shade, closed=not arc)
    P.add(Q); return R
def decal(P, tree, polys, mat, col, off=.007, w=None):
    for poly in polys:
        ids = []
        for x, z in poly:
            h = tree.ray_cast(V((x, .8, z)), -Y); q = (h[0] if h[0] else V((x, .15, z))) + Y * off; ids.append(P.vert(q, w or tw(q)))
        a, b, c = (P.v[i][0] for i in ids[:3])
        P.face(ids if (b - a).cross(c - a).y > 0 else ids[::-1], mat, col)
def armring(t, rx, ry, n=8, off=V()):
    d = EL - SH; u, v = frame(d, Y); return ring(SH + d * t + off, u, v, rx, ry, n, 2.0, math.pi / n)
AS = W(shoulder_r=.55, upper_arm_r=.45); AU = W('upper_arm_r')

def skirt(P, z0, z1, r0, r1, mat, col, n=12, jag=.03, seed=3, ts=(0, .5, 1), gap=None, fold=.010, yc=-.004, shade=(.85, 1, .92, 1), inner=.45, wt=sw, back=.022, hem=None, hmat=None, pts=0):
    """Saia com pregas e barra em pontas, com avesso. hem = cor da ultima faixa."""
    rng = random.Random(seed); S = Part(); rings = []; m = len(ts) - 1
    hm = [rng.uniform(-jag, jag) - (pts if j % 2 else 0) for j in range(n)]
    for r, t in enumerate(ts):
        row = []
        for j in range(n):
            a = 2 * math.pi * j / n + math.pi / n; f = (fold * 2 if j % 2 else 0) * t
            rx, ry = lerp(r0[0], r1[0], t) + f, lerp(r0[1], r1[1], t) + f; e = 2 / 2.3; ca, sa = math.cos(a), math.sin(a)
            row.append(V((math.copysign(abs(ca) ** e, ca) * rx, yc + math.copysign(abs(sa) ** e, sa) * ry - (back * min(1, t * 2) * max(0, -sa)), lerp(z0, z1, t) + hm[j] * t ** 3)))
        rings.append(row)
    sk = (lambda i, j: gap(rings[i][j], rings[i][(j + 1) % n], i)) if gap else None
    S.loft(rings, wt, (lambda i, j: hmat if hmat and i == m - 1 else mat), (lambda i, j: hem if hem and i == m - 1 else col), smooth=True, shade=lambda i, j: shade[min(i, 3)] * (1.12 if j % 2 else .78), skip=sk)
    I = Part(); I.loft(rings[1:], wt, mat, mul(col, inner), smooth=True, skip=(lambda i, j: sk(i + 1, j)) if sk else None); P.add(S)
    for f in I.f: f[0] = f[0][::-1]
    P.add(I)

def belt(P, tree_prof, z, h, col, mat=VC, grow=.012, n=N, buckle=GOLD, y=0, yaw=0):
    rx, ry = tree_prof; f = lambda dz, e: ring(V((0, y, z + dz)), X, Y, rx + e, ry + e, n, 2.35, math.pi / n)
    P.loft([f(-h, grow * .55), f(h * .35, grow), f(h, .001)], tw, mat, col, shade=[.75, 1.05, 1.1])
    if buckle:
        c = V((0, y + ry + grow + .004, z)); P.box(c, X, Z, Y, (h * 1.25, h * 1.15, .010), tw(c), ME, buckle, taper=.82, bottom=False)
        P.box(c + Y * .010, X, Z, Y, (h * .7, h * .6, .003), tw(c), VC, LEATHER_D, taper=.9, bottom=False)
def pouch(P, c, s, col, w, yaw=0):
    R = eul(yaw); u, f = R @ X, R @ Y
    P.box(V(c), u, Z, f, (s, s * 1.05, s * .60), w, VC, col, taper=(.86, .8), bottom=False)
    rivet(P, V(c) + f * s * .60, f, s * .22, w, VC)

def bowl(P, c, axis, prof, w, mat, col, n=8, squash=1.0, hint=Y, inner=.35, cap=True, shade=None, phase=None, fn=None, back=True):
    """Ombreira: aneis (raio, altura no eixo) do apice a borda. Ultima faixa ganha avesso."""
    a = V(axis).normalized(); u, v = frame(a, hint); rings = []
    for i, (r, h) in enumerate(prof):
        rings.append([(q + (fn(i, j, q) if fn else V())) for j, q in enumerate(ring(V(c) + a * h, u, v, r, r * squash, n, 2.0, math.pi / n if phase is None else phase))])
    P.loft(rings, w, mat, col, shade=shade or 1.0, cap0=cap)
    if not back: return rings
    B = Part(); B.loft([rings[-1], [V(c) + a * (prof[-1][1] + .02) + (q - V(c) - a * prof[-1][1]) * .55 for q in rings[-1]]], w, mat, mul(DARK_D, inner * 1.6) if mat != PR else g(.35), flip=None)
    for f in B.f: f[0] = f[0][::-1]
    P.add(B); return rings


# ---------------------------------------------------------------------------------------------------- motivos
def face_to(Q, n, i0=0):
    """Vira as faces de Q para o lado n."""
    for f in Q.f[i0:]:
        p = [Q.v[i][0] for i in f[0]]; m = V()
        for k in range(1, len(p) - 1): m += (p[k] - p[0]).cross(p[k + 1] - p[0])
        if m.dot(n) < 0: f[0] = f[0][::-1]
    return Q
LEAF = ((0, .66), (.32, 1), (.74, .60), (1, 0))
def leaf(P, a, b, n, wd, w, col=BLK, rim=GOLD, h=.42, bend=0, prof=LEAF, rr=.22, back=True, mat=ME, hi=None):
    """Placa em folha/lamina: vinco central, friso de ouro, ponta. bend curva para fora (+n) ao longo do comprimento."""
    a, b = V(a), V(b); t = (b - a).normalized(); n = V(n); n = (n - t * n.dot(t)).normalized(); s = t.cross(n); R = []
    for u, k in prof:
        c = a + (b - a) * u + n * bend * u * u; q = wd * k
        R.append([c + s * q * x + n * q * h * y for x, y in ((-1, 0), (-(1 - rr), .30), (0, 1), (1 - rr, .30), (1, 0))])
    Q = Part(); Q.loft(R, w, mat, (lambda i, j: rim if j in (0, 3) else (hi or col) if j == 1 else col) if rim else col, closed=False, shade=lambda i, j: (.80, 1.0, 1.08, 1.25)[min(i, 3)] * (1.12 if j == 2 else 1)); face_to(Q, n)
    if back:
        B = Part(); B.loft([[r[0], r[0].lerp(r[4], .24), r[0].lerp(r[4], .76), r[4]] for r in R] if back == 2 else [[r[0], r[4]] for r in R], w, mat, (lambda i, j: GOLD if j != 1 else BLK_L) if back == 2 else mul(col, .55), closed=False); face_to(B, n * -1); Q.add(B)
    P.add(Q); return Q
def plack(P, T, rows, col=BLK, rim=GOLD, off=.008, ridge=.014, a0=0, mat=ME, w=None, rr=.80):
    """Placa colada ao tronco. rows: (z no centro, meio-angulo, desnivel da borda)."""
    R = [[surf(T, a0 + k * a, z + abs(k) * dz, off + (ridge if k == 0 else ridge * .30 if abs(k) < .9 else -.004)) for k in (-1, -rr, 0, rr, 1)] for z, a, dz in rows]
    Q = Part(); Q.loft(R, w or tw, mat, lambda i, j: rim if j in (0, 3) else col, closed=False, shade=lambda i, j: 1.12 if j == 2 else 1); c = surf(T, a0, rows[len(rows) // 2][0]); face_to(Q, V((c.x, c.y, 0))); P.add(Q); return Q
def sun(P, at, r, w, n=10, long=1.9, short=1.42, gold=GOLD, disc=BLK_D, mat=ME, core=None, ring=True, lift=.004):
    """Sol negro: disco escuro, aro e raios de ouro. at(x, z, off) -> ponto."""
    Q = Part(); wv = w if callable(w) else (lambda p: w); vt = lambda x, z, o, s=1.0: (lambda p: Q.vert(p, wv(p), s))(at(x, z, o))
    A = [2 * math.pi * k / n + math.pi / 2 for k in range(n)]; c = lambda a, q: (math.cos(a) * q, math.sin(a) * q)
    i0 = [vt(*c(a, r * .74), lift) for a in A]; i1 = [vt(*c(a, r), lift * 1.8, 1.1) for a in A]; m = vt(0, 0, lift * .6, .7)
    for k in range(n):
        j = (k + 1) % n; Q.face([m, i0[k], i0[j]], VC, disc)
        Q.face([i0[k], i1[k], i1[j], i0[j]], mat, GOLD_L if gold == GOLD else gold)
        d = .5 * 2 * math.pi / n * .62; L = long if k % 2 == 0 else short
        Q.face([vt(*c(A[k] - d, r * 1.10), lift, .85), vt(*c(A[k], r * L), lift, 1.2), vt(*c(A[k] + d, r * 1.10), lift, .85)], mat, gold)
    face_to(Q, (at(1e-3, 0, 0) - at(0, 0, 0)).cross(at(0, 1e-3, 0) - at(0, 0, 0)) * (1 if (at(1e-3, 0, 0) - at(0, 0, 0)).cross(at(0, 1e-3, 0) - at(0, 0, 0)).dot(at(0, 0, .1) - at(0, 0, 0)) > 0 else -1))
    if core:
        k = r * .30; q = [Q.vert(at(x * k, z * k * 1.5, lift * 1.6), wv(at(0, 0, 0))) for x, z in ((0, 1), (1, 0), (0, -1), (-1, 0))]; t = Q.vert(at(0, 0, lift * 4), wv(at(0, 0, 0))); B = len(Q.f)
        for a in range(4): Q.face([q[a], q[(a + 1) % 4], t], GL, core if a % 2 else GBLOOD_L)
        face_to(Q, at(0, 0, .1) - at(0, 0, 0), B)
    P.add(Q); return Q

PAD = W(shoulder_r=.82, upper_arm_r=.18)
def cape(zs, hw, cols=9, hem=(), x0=0, y0=.140, y1=.205, col=g(.96), mat=PR, lin=None, wrap=(.075, .050), edge=None, fold=.026, low=None):
    """Capa/manto pelas costas, presa ao peito e aos ossos cape_*. hem: desnivel por coluna na barra. Devolve a superficie (x, z) -> ponto."""
    P = Part(); rows = len(zs); R = []
    for r, z in enumerate(zs):
        t = r / (rows - 1); row = []
        for c in range(cols):
            u = c / (cols - 1) * 2 - 1; q = abs(u) ** 2.2
            y = -lerp(y0, y1, min(1, t * 1.6)) + q * lerp(*wrap, t) - (fold * t + .004) * (1 if c % 2 else -1)
            row.append(V((x0 * (1 - t * .5) + u * lerp(hw[0], hw[1], t ** .8), y, z + (hem[c % len(hem)] if hem and r == rows - 1 else hem[c % len(hem)] * .6 if hem and edge and r == rows - 2 else 0))))
        R.append(row)
    def w(p, i, j):
        z = zs[i]
        if z > 1.42: return W('chest')
        if z > 1.0: t = (1.42 - z) / .42; a = min(1, t * 1.6); return dict(chest=1 - a, cape_1=a) if a < 1 else dict(cape_1=.92, cape_2=.08)
        t = min(1, (1.0 - z) / .26); return dict(cape_1=1 - t, cape_2=t) if t < 1 else W('cape_2')
    sh = lambda i, j: lerp(1.0, .74, i / (rows - 1)) * (1.10 if j % 2 else .76) * (.85 if i == 0 else 1)
    A = Part(); A.loft(R, w, mat, (lambda i, j: edge if edge and i == rows - 2 else col), closed=False, smooth=True, shade=sh); face_to(A, V((0, -1, 0)))
    B = Part(); B.loft(R, w, VC if lin else mat, lin or mul(col, .5), closed=False, smooth=True, shade=lambda i, j: .8); face_to(B, V((0, 1, 0)))
    P.add(A); P.add(B); T = BVHTree.FromPolygons(*A.bvh())
    def at(x, z, o):
        h = T.ray_cast(V((x, -2, z)), V((0, 1, 0))); return (h[0] if h[0] else V((x, -.2, z))) - Y * (o + .003)
    def wa(p):
        z = p.z; i = min(range(rows), key=lambda k: abs(zs[k] - z)); a = max(0, min(rows - 2, i if zs[i] >= z else i - 1)); t = max(0, min(1, (zs[a] - z) / (zs[a] - zs[a + 1]))); return wmix(w(p, a, 0), w(p, a + 1, 0), t)
    return P, at, wa
def panel(P, sg, rows, w, mat, col, end=None, lin=.45, cx=0, hem=0, emat=ME):
    """Pano pendente: rows (z, meia-largura, y). sg=+1 frente, -1 costas. Barra em ponta; end = cor da faixa final."""
    R = [[V((cx + x * h, sg * (y + o), z - (hem * (1 - abs(x)) if i >= len(rows) - (2 if end else 1) else 0))) for x, o in ((-1, -.012), (-.36, .008), (0, .000), (.36, .008), (1, -.012))] for i, (z, h, y) in enumerate(rows)]
    m = len(rows) - 2; Q = Part(); Q.loft(R, w, (lambda i, j: emat if end and i == m else mat), (lambda i, j: end if end and i == m else col), closed=False, shade=lambda i, j: (1.08, 1.02, .86, 1.02, 1.08)[j] * (.85 if i == 0 else 1), smooth=True); face_to(Q, V((0, sg, 0)))
    B = Part(); B.loft(R[1:], w, mat, mul(col, lin), closed=False, smooth=True); face_to(B, V((0, -sg, 0))); P.add(Q); P.add(B); return R
def collar(P, k, col, mat, rim=GOLD, n=N, dip=.045):
    """Gola/gorjal alto, aberto na frente. k: (z, y, rx, ry); penultimo anel = borda."""
    G = [ring(V((0, y, z)), X, Y, rx, ry, n, 2.1, math.pi / n) for z, y, rx, ry in k]; m = len(G)
    for i in (m - 3, m - 2):
        for p in G[i]: p.z += -dip if p.y > .045 else .010 + (.016 if abs(p.x) < .05 else 0)
    P.loft(G, tw, mat, lambda i, j: rim if i == m - 3 else mul(col, .6) if i == m - 2 else col, shade=lambda i, j: [.8, 1, 1.1, 1.0, .4][i + 5 - m] * (1 if j % 2 else .92))
def vambrace(S, c=BLK, rim=GOLD, dark=BLK_D, fin=.10):
    """Avambraco esguio com barbatana no cotovelo e guarda-mao em ponta."""
    limb(S, 'forearm_r', [(.08, .058, .060), (.17, .060, .063), (.80, .042, .047), (.98, .046, .052)], ME, lambda i, j: (rim, c, rim)[i], [.8, 1.05, .95, 1.1])
    a, b = EL, J['forearm_r'][2]; d = (b - a).normalized(); o = V((.75, -.60, 0)); o = (o - d * o.dot(d)).normalized()
    leaf(S, a + d * .115 + o * .050, a - d * (fin * .75) + o * (.062 + fin * .35), o, .040, W(forearm_r=.75, upper_arm_r=.25), c, rim, bend=.012)
    leaf(S, a + d * .10 + o * .052, a + d * .245 + o * .046, o, .026, W('forearm_r'), dark, rim, back=False)
    leaf(S, WR + HD * .004 - HP * .024, WR + HD * .098 - HP * .030, HP * -1, .036, W('hand_r'), c, rim, back=False)
def greave(S, c=BLK, rim=GOLD, hi=BLK_L):
    """Greva, joelheira em lamina e bico de aco."""
    f = V((0, .006, 0)); limb(S, 'shin_r', [(.10, .066, .068), (.20, .066, .074), (.55, .056, .066), (.88, .046, .056), (.96, .050, .062)], ME, lambda i, j: (rim, c, c, rim)[i], [.85, 1.08, 1.0, .85, .95], n=6, arc=(-120, 120), off=f)
    a, b = J['shin_r'][1], J['shin_r'][2]; k = a + V((.002, .058, 0)); w = W(thigh_r=.35, shin_r=.65)
    leaf(S, k + Z * -.150, k + V((.004, .030, .120)), Y, .046, w, c, rim, h=.55, prof=((0, .15), (.45, .9), (.62, 1), (1, 0)))
    leaf(S, a.lerp(b, .30) + Y * .066, a.lerp(b, .92) + Y * .062, Y, .022, W('shin_r'), hi, None, back=False)
    S.loft([[V((x_ + x * h, y, z)) for x, z in ((-1.0, .012), (-.5, zt), (.5, zt), (1.0, .012))] for y, h, zt, x_ in ((.040, .056, .108, .150), (.120, .056, .074, .158), (.218, .006, .026, .173))], W('foot_r'), ME, lambda i, j: (c, rim)[i], closed=False, shade=[.9, 1.05, 1.15])

# ---------------------------------------------------------------------------------------------------- recruta
def slit(p, q, i): m = (p + q) * .5; return i > 0 and abs(m.x) / math.hypot(m.x, m.y * 1.12) > .80
def cloth():
    P = Part()
    prof = [(1.02, 0, .116, .090), (1.12, .002, .118, .094), (1.25, .006, .152, .116), (1.36, .002, .180, .122), (1.44, -.010, .166, .102), (1.482, -.018, .098, .076)]
    torso(P, prof, VC, CLO, shade=[.85, .92, 1, 1.05, 1.0, .9], smooth=True); T = surf_tree(P)
    # cintas negras cruzadas e faixa alta na cintura
    for z, c, e in ((1.092, CLO_D, .008), (1.128, CLO_L, .011), (1.164, CLO_D, .017)): belt(P, (.117, .093), z, .017, c, grow=e, buckle=None)
    # murca de ombros em pontas, barra de ouro
    nn = 14; mz = lambda a, k: 1.392 - k * (.085 * max(0, abs(math.sin(a)) - .55) / .45) + k * .012
    def mr(z0, rx, ry, y, k=0): return [V((math.copysign(abs(math.cos(a)) ** .9, math.cos(a)) * rx, y + math.copysign(abs(math.sin(a)) ** .9, math.sin(a)) * ry, mz(a, k) + z0)) for a in (2 * math.pi * (j + .5) / nn for j in range(nn))]
    P.loft([ring(V((0, -.016, 1.512)), X, Y, .070, .064, nn, 2.0, math.pi / nn), ring(V((0, -.016, 1.478)), X, Y, .120, .100, nn, 2.0, math.pi / nn), mr(.040, .212, .148, -.010, .5), mr(0, .236, .160, -.008, 1), mr(-.014, .240, .163, -.008, 1), mr(.010, .205, .140, -.008, 1)],
           lambda p, *_: wmix(tw(p), W('shoulder_r' if p.x > 0 else 'shoulder_l'), .30 * smooth01((abs(p.x) - .12) / .08)), lambda i, j: ME if i == 3 else VC, lambda i, j: (CLO_L, CLO, CLO, GOLD, CLO_D)[i], shade=lambda i, j: [.8, 1.05, 1.0, .95, 1.1, .4][i] * (1.06 if j % 2 else .9))
    collar(P, ((1.468, -.012, .108, .092), (1.548, -.022, .092, .086), (1.560, -.023, .096, .090), (1.480, -.016, .058, .054)), CLO_L, VC, dip=.052)
    # mangas justas
    S = Part(); S.loft([armring(.02, .064, .070), armring(.40, .062, .066), armring(.74, .054, .058), armring(.80, .046, .050)], [AS, AU, AU, AU], VC, lambda i, j: (CLO, CLO_D, GOLD_D)[i], smooth=True, shade=[.8, 1, .9, .7]); P.add(S.both())
    # guarda-ombro unico, torto: so no ombro esquerdo
    S = Part(); d = (EL - SH).normalized(); c = SH + V((.002, 0, .030))
    bowl(S, c, (.45, 0, .89), [(.028, .076), (.080, .054), (.110, .008), (.118, -.006)], PAD, ME, lambda q, j: GOLD if q == 2 else BLK, n=10, squash=.98, shade=[1.2, 1.12, .92, 1.1])
    for i, (o, L, wd) in enumerate(((.060, .115, .076), (.112, .120, .064))): a = SH + d * o + V((.036, 0, .040)); leaf(S, a, a + V((.64, 0, -.76)).normalized() * L, V((.86, 0, .5)), wd, wmix(PAD, AU, .45 + .4 * i), BLK if i else BLK_D, GOLD, h=.62, bend=.012, prof=((0, .8), (.45, 1), (.82, .55), (1, 0)), back=False)
    P.add(S.mirrored())
    # saia longa fendida
    skirt(P, 1.03, .47, (.124, .098), (.226, .200), VC, CLO, n=14, jag=.03, pts=.045, seed=5, ts=(0, .35, .93, 1), gap=slit, hem=GOLD_D, shade=(.8, 1, .88, 1.1), back=.030)
    # estola de sangue: duas faixas na frente, um pano com o sol negro atras
    for x in (-1, 1): panel(P, 1, [(1.37, .026, .110), (1.30, .030, .134), (1.20, .030, .127), (1.06, .028, .114)], lambda p, *_: tw(p), PR, g(.95), cx=x * .046)
    for x, z in ((-1, .44), (1, .52)): panel(P, 1, [(1.06, .030, .116), (.88, .036, .160), (z + .05, .044, .222), (z, .044, .226)], sw, PR, g(.92), end=GOLD, cx=x * .050, hem=.03)
    sun(P, lambda x, z, o: surf(T, math.degrees(math.atan2(x, .12)), 1.245 + z, .030 + o), .034, W('chest'), n=8)
    C, at, wa = cape((1.41, 1.31, 1.10, .86, .56, .53), (.095, .165), cols=5, hem=(.05, .0, -.06, .0, .05), y0=.136, y1=.205, edge=GOLD, wrap=(.02, .03)); P.add(C)
    sun(P, lambda x, z, o: at(x, z + 1.14, o), .058, wa, n=10)
    # cinto de corda com argola e sineta de ouro
    belt(P, (.118, .092), 1.050, .018, BLK_D, grow=.014, buckle=None); q = V((0, .124, 1.050)); sun(P, lambda x, z, o: q + V((x, o - abs(x) * .3, z)), .026, W('hips'), n=8, long=1.0, short=1.0)
    for x, L in ((-.100, .20), (-.118, .13)):
        c = V((x, .070 if x > -.11 else .055, 1.04)); d = V((-.25, .30, -1)).normalized(); P.tube([c, c + d * L], [.0035, .0035], 3, [W('hips'), W(hips=.4, thigh_l=.6)], ME, GOLD_D); P.spike(c + d * (L + .045), c + d * (L - .01), .015, 5, W(hips=.4, thigh_l=.6), ME, GOLD_L)
    return P

# ---------------------------------------------------------------------------------------------------- cota enegrecida
def iron():
    P = Part()
    prof = [(1.03, 0, .118, .094), (1.12, .004, .124, .102), (1.25, .010, .166, .134), (1.355, .006, .188, .136), (1.44, -.008, .170, .108), (1.476, -.016, .108, .084)]
    torso(P, prof, ME, lambda i, j: BLK_D if i == 0 else BLK, shade=[.72, .98, 1.08, 1.15, 1.0, .85], fn=lambda z, x, y: (x, y + (.020 * smooth01((z - 1.10) / .15) * (1 - smooth01((z - 1.40) / .07)) if y > 0 and abs(x) < .06 else 0))); T = surf_tree(P)
    # placa abdominal gotica em ogiva + caneluras em leque
    plack(P, T, [(1.045, 58, .0), (1.13, 60, .022), (1.22, 40, .010), (1.31, 17, -.004), (1.375, 3, 0)], col=BLK, off=.004, ridge=.008, rr=.76)
    strap(P, T, [(180, 1.43), (180, 1.30), (180, 1.16), (180, 1.05)], .014, GOLD_D, mat=ME, off=.001, th=.014)
    for s in (-1, 1):
        for a0, z0, a1, z1 in ((20, 1.330, 50, 1.425), (34, 1.285, 66, 1.375), (150, 1.32, 128, 1.41)): strap(P, T, [(s * a0, z0), (s * lerp(a0, a1, .5), lerp(z0, z1, .55)), (s * a1, z1)], .006, GOLD, mat=ME, off=.001, th=.009)
    collar(P, ((1.446, -.010, .146, .108), (1.500, -.014, .096, .088), (1.540, -.020, .098, .092), (1.552, -.021, .104, .098), (1.480, -.014, .060, .056)), BLK, ME, dip=.040)
    # ombreiras em laminas sobrepostas
    S = Part(); d = (EL - SH).normalized()
    S.loft([armring(.20, .062, .066), armring(.62, .058, .062), armring(.80, .052, .056), armring(.84, .044, .048)], AU, ME, lambda i, j: (BLK_D, BLK_D, GOLD)[i], shade=[.7, .95, 1, .7])
    c = SH + V((-.004, 0, .022))
    bowl(S, c, (.45, 0, .89), [(.030, .072), (.078, .050), (.106, .006), (.114, -.008)], PAD, ME, lambda q, j: GOLD if q == 2 else BLK, n=10, squash=.96, shade=[1.2, 1.12, .92, 1.1])
    for i, (o, L, wd) in enumerate(((.062, .110, .076), (.112, .105, .066))):
        a = SH + d * o + V((.034, 0, .040)); leaf(S, a, a + V((.62, 0, -.78)).normalized() * L, V((.86, 0, .5)), wd, wmix(PAD, AU, .45 + .4 * i), BLK if i else BLK_D, GOLD, h=.62, bend=.012, prof=((0, .8), (.45, 1), (.82, .55), (1, 0)), back=False)
    leaf(S, c + V((-.020, 0, .060)), c + V((.090, 0, .205)), V((-.8, 0, .6)), .046, PAD, BLK_L, GOLD, h=.30, bend=-.02, back=2)
    vambrace(S); P.add(S.both())
    # cota, pano de sangue, escarcelas em folha
    skirt(P, 1.03, .76, (.124, .098), (.190, .166), ME, BLK_D, n=12, jag=.012, pts=.03, seed=11, back=.030, hem=GOLD_D, ts=(0, .5, .94, 1))
    panel(P, 1, [(1.03, .050, .118), (.84, .066, .176), (.52, .078, .216), (.485, .078, .220)], sw, PR, g(.95), end=GOLD, hem=.075)
    panel(P, -1, [(1.03, .056, .118), (.84, .080, .196), (.50, .096, .236), (.465, .096, .240)], sw, PR, g(.90), end=GOLD, hem=.075)
    sun(P, lambda x, z, o: V((x, .196 + o - (z) * .11, .70 + z)), .030, lambda p: sw(p), n=8)
    S = Part()
    for ang, L, wd in ((44, .27, .060), (92, .30, .068), (138, .25, .058)):
        a = math.radians(ang); s, k = math.sin(a), math.cos(a); n = V((s, k, .1)); leaf(S, V((s * .140, k * .114, 1.020)), V((s * .216, k * .190 - .010 * (k < 0), 1.02 - L)), n, wd, lambda p, *_: sw(p, k=.85), BLK, GOLD, h=.32, prof=((0, .72), (.40, 1), (.74, .70), (1, 0)), back=False)
    P.add(S.both()); belt(P, (.120, .096), 1.046, .018, BLK_D, grow=.018, buckle=None); q = V((0, .132, 1.046)); sun(P, lambda x, z, o: q + V((x, o - abs(x) * .3, z)), .024, W('hips'), n=8, long=1.35, short=1.35)
    # meia capa rasgada, so de um lado
    C, at, wa = cape((1.46, 1.33, 1.12, .88, .60), (.110, .170), cols=6, hem=(.10, -.02, .04, -.08, .0, -.12), x0=-.070, y0=.128, y1=.200, lin=mul(BLOOD, .5)); P.add(C)
    return P

# ---------------------------------------------------------------------------------------------------- juramento
def knight():
    P = Part()
    prof = [(1.02, 0, .120, .096), (1.11, .004, .128, .106), (1.25, .012, .176, .144), (1.355, .008, .198, .144), (1.44, -.006, .178, .114), (1.476, -.014, .116, .090)]
    torso(P, prof, ME, BLK, shade=[.7, .98, 1.1, 1.16, 1.0, .85], fn=lambda z, x, y: (x, y + (.026 * smooth01((z - 1.10) / .15) * (1 - smooth01((z - 1.40) / .07)) if y > 0 and abs(x) < .06 else 0))); T = surf_tree(P)
    # costelas de ouro que se abrem do esterno (caixa toracica) sobre o abdome
    plack(P, T, [(1.035, 40, .0), (1.12, 34, .015), (1.20, 16, .0), (1.245, 2, 0)], col=BLK_D, off=.005)
    for s in (-1, 1):
        for a1, z0, z1 in ((74, 1.265, 1.335), (78, 1.225, 1.280), (76, 1.185, 1.225), (70, 1.145, 1.170)):
            strap(P, T, [(s * 5, z0 - .012), (s * a1 * .42, z0 + .016), (s * a1 * .8, lerp(z0, z1, .75)), (s * a1, z1)], .0085, GOLD, mat=ME, off=.001, th=.014)
        strap(P, T, [(s * 14, 1.350), (s * 30, 1.405), (s * 56, 1.432)], .010, GOLD, mat=ME, off=.001, th=.012)
    strap(P, T, [(180, 1.44), (180, 1.30), (180, 1.15), (180, 1.05)], .016, GOLD, mat=ME, off=.001, th=.016)
    # sol negro no peito, com gota de sangue acesa
    q0 = surf(T, 0, 1.325, .020); sun(P, lambda x, z, o: q0 + V((x, o - abs(x) * .30, z)), .046, W('chest'), n=12, core=GBLOOD, long=1.85)
    collar(P, ((1.446, -.008, .152, .114), (1.505, -.014, .100, .094), (1.565, -.026, .112, .110), (1.582, -.028, .120, .118), (1.480, -.014, .062, .058)), BLK, ME, dip=.075)
    S = Part(); d = (EL - SH).normalized()
    S.loft([armring(.24, .060, .064), armring(.66, .058, .062), armring(.82, .052, .056), armring(.86, .044, .048)], AU, ME, lambda i, j: (BLK_D, BLK_D, GOLD)[i], shade=[.8, .95, 1.0, .7])
    # ombreiras: calota + asas de laminas erguidas
    c = SH + V((.000, 0, .026))
    bowl(S, c, (.42, 0, .90), [(.030, .080), (.086, .056), (.120, .004), (.130, -.012)], PAD, ME, lambda q, j: GOLD if q == 2 else BLK, n=12, squash=.98, shade=[1.2, 1.12, .92, 1.1])
    for y, tx, tz, L, wd, col in ((0, .74, .67, .285, .050, BLK), (.052, .84, .54, .205, .042, BLK_D), (-.056, .72, .69, .245, .044, BLK_D), (-.096, .60, .74, .180, .034, BLK)):
        a = c + V((.030, y, .056)); t = V((tx, y * 2.4, tz)).normalized(); leaf(S, a, a + t * L, V((-.67, y * 2, .74)), wd, PAD, col, GOLD_L if y == 0 else GOLD, h=.30, bend=.030, prof=((0, .8), (.30, 1), (.72, .55), (1, 0)), rr=.26, back=2)
    for i, (o, L, wd) in enumerate(((.060, .125, .082), (.115, .118, .070))):
        a = SH + d * o + V((.040, 0, .042)); leaf(S, a, a + V((.66, 0, -.75)).normalized() * L, V((.86, 0, .5)), wd, wmix(PAD, AU, .45 + .4 * i), BLK if i else BLK_D, GOLD, h=.62, bend=.014, prof=((0, .8), (.45, 1), (.82, .55), (1, 0)), back=False)
    vambrace(S, fin=.15); greave(S); P.add(S.both())
    # saia de sangue comprida, tabardo com sol, escarcelas
    skirt(P, 1.02, .50, (.126, .100), (.222, .200), PR, g(.62), n=14, jag=.02, pts=.05, seed=8, ts=(0, .4, .94, 1), gap=slit, back=.030, hem=GOLD_D)
    panel(P, 1, [(1.02, .052, .124), (.86, .068, .184), (.50, .084, .236), (.46, .084, .240)], sw, VC, CLO, end=GOLD, hem=.09)
    sun(P, lambda x, z, o: V((x, .210 + o - z * .13, .70 + z)), .036, lambda p: sw(p), n=10, core=GBLOOD)
    S = Part()
    for ang, L, wd in ((46, .33, .058), (88, .38, .066), (130, .33, .060)):
        a = math.radians(ang); s, k = math.sin(a), math.cos(a); n = V((s, k, .1))
        leaf(S, V((s * .150, k * .124, 1.010)), V((s * .240, k * .214 - .012 * (k < 0), 1.01 - L)), n, wd, lambda p, *_: sw(p, k=.85), BLK, GOLD, h=.32, prof=((0, .72), (.36, 1), (.74, .66), (1, 0)), back=False)
        leaf(S, V((s * .156, k * .130, 1.030)), V((s * .204, k * .176, 1.03 - L * .52)), n, wd * .80, lambda p, *_: sw(p, k=.6), BLK_L, GOLD, h=.40, back=False)
    P.add(S.both()); belt(P, (.124, .100), 1.046, .018, BLK_D, grow=.020, buckle=None); q1 = V((0, .138, 1.046)); sun(P, lambda x, z, o: q1 + V((x, o - abs(x) * .3, z)), .027, W('hips'), n=8, long=1.4, short=1.4)
    # capa longa em farrapos com o sol negro
    C, at, wa = cape((1.480, 1.34, 1.12, .86, .60, .40), (.150, .300), cols=9, hem=(.05, -.05, .06, -.04, .05, -.08, .05, -.05, .06), y0=.128, y1=.215, lin=mul(BLOOD, .45)); P.add(C)
    sun(P, lambda x, z, o: at(x, z + 1.10, o), .078, wa, n=12, long=2.0, short=1.45)
    for s in (-1, 1): sun(P, lambda x, z, o, s=s: V((s * .118 + x, -.050 + z * .3, 1.478 - o * 0 + o + z * .2)), .020, W('chest'), n=6, long=1.0, short=1.0)
    return P

def build(): return {'chest_cloth': cloth(), 'chest_iron': iron(), 'chest_knight': knight()}
