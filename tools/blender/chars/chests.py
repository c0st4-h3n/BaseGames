"""Peitorais: tunica de recruta, gibao de couro, couraca de ferro, armadura de cavaleiro (com capa)."""
from lib import *
from rig import SH, EL, J, eul
from body import SK, PR, SE, VC, ME, GL, LEATHER, LEATHER_D, LEATHER_L, STEEL, STEEL_D, STEEL_L, GOLD, GOLD_L

X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1)); N = 10; PH = math.pi / 10
DARK = hexc(0x3a3f52); DARK_D = hexc(0x23262f); DARK_L = hexc(0x66708a); ROPE = hexc(0xb59a6a)
AMBER = hexc(0xffa628); AMBER_L = hexc(0xffe08a)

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
    return {a: b for a, b in (('hips', 1 - t), ('thigh_r', t * r), ('thigh_l', t * (1 - r))) if b > .003}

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

def skirt(P, z0, z1, r0, r1, mat, col, n=12, jag=.03, seed=3, rows=2, gap=None, fold=.010, yc=-.004, shade=(.85, 1, .92), inner=.45, wt=sw, back=.022):
    """Saia aberta/fechada com pregas e barra esfarrapada, com avesso."""
    rng = random.Random(seed); S = Part(); rings = []
    hem = [rng.uniform(-jag, jag) + (jag * .9 if j % 2 else 0) for j in range(n)]
    for r in range(rows + 1):
        t = r / rows; row = []
        for j in range(n):
            a = 2 * math.pi * j / n + math.pi / n; f = (fold * 2 if j % 2 else 0) * t
            rx, ry = lerp(r0[0], r1[0], t) + f, lerp(r0[1], r1[1], t) + f; e = 2 / 2.3; ca, sa = math.cos(a), math.sin(a)
            row.append(V((math.copysign(abs(ca) ** e, ca) * rx, yc + math.copysign(abs(sa) ** e, sa) * ry - (back * min(1, t * 2) * max(0, -sa)), lerp(z0, z1, t) + (hem[j] if r == rows else 0))))
        rings.append(row)
    S.loft(rings, wt, mat, col, smooth=True, shade=lambda i, j: shade[min(i, 2)] * (1.10 if j % 2 else .80), skip=(lambda i, j: gap(rings[i][j], rings[i][(j + 1) % n], i)) if gap else None)
    I = Part(); I.loft(rings[-2:], wt, mat, mul(col, inner), smooth=True); P.add(S)   # avesso so na faixa de baixo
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

# ---------------------------------------------------------------------------------------------------- recruta
def cloth():
    P = Part(); ln = hexc(0xb8a586)
    prof = [(1.03, 0, .141, .107), (1.14, .002, .146, .112), (1.25, .006, .178, .134), (1.36, .002, .204, .138), (1.446, -.010, .186, .112), (1.486, -.018, .110, .084)]
    torso(P, prof, PR, g(.93), shade=[.85, .92, 1, 1.02, 1.0, .9], smooth=True); T = surf_tree(P)
    # gola frouxa de linho + decote
    P.loft([ring(V((0, -.016, z)), X, Y, rx, ry, N, 2.1, PH, fn=lambda j, x, y, d=d: (x, y + (d if y > .5 * ry and abs(x) < .05 else 0))) for z, rx, ry, d in
            ((1.468, .134, .098, .0), (1.502, .104, .090, .012), (1.496, .078, .070, .006), (1.455, .068, .060, 0))], tw, VC, ln, shade=[.8, 1.05, .95, .5])
    decal(P, T, [[(-.034, 1.455), (.034, 1.455), (.0, 1.355)]], VC, mul(ln, .62), off=.006)
    for z in (1.42, 1.392): decal(P, T, [[(-.022, z), (-.018, z + .010), (.024, z - .010), (.018, z - .018)]], VC, mul(ln, 1.15), off=.0095)
    # brasao: chama sob o veu
    k = lambda pts, ox=0, oz=0, s=1: [(ox + x * s, oz + z * s) for x, z in pts]
    sh = [(-.062, .052), (0, .060), (.062, .052), (.056, -.020), (0, -.075), (-.056, -.020)]; c = (0, 1.262)
    decal(P, T, [k([sh[0], sh[1], (0, 0), (-.059, .0)], *c), k([sh[1], sh[2], (.059, .0), (0, 0)], *c), k([(-.059, .0), (0, 0), sh[4], sh[5]], *c), k([(0, 0), (.059, .0), sh[3], sh[4]], *c)], SE, g(1.0), off=.006)
    fl = hexc(0xd9a441); decal(P, T, [k([(-.030, -.022), (0, -.045), (0, .010)], *c), k([(.030, -.022), (0, .010), (0, -.045)], *c), k([(-.030, -.022), (0, .010), (-.020, .022)], *c), k([(.030, -.022), (.016, .040), (0, .010)], *c), k([(-.006, .006), (.016, .040), (0, -.010)], *c)], VC, fl, off=.011)
    # remendo costurado
    decal(P, T, [[(-.106, 1.072), (-.056, 1.066), (-.060, 1.122), (-.100, 1.128)]], VC, hexc(0x8d7a5c), off=.007)
    # mangas largas, bainha rasgada
    S = Part(); rg = [armring(-.30, .046, .060, off=V((0, 0, -.012))), armring(.04, .080, .087, off=V((0, 0, .002))), armring(.34, .087, .090), armring(.62, .082, .084)]
    for j, q in enumerate(rg[-1]): q += (EL - SH).normalized() * (.022 if j % 2 else -.018)
    S.loft(rg, [W(chest=.5, shoulder_r=.5), AS, AU, AU], PR, g(.93), smooth=True, shade=lambda i, j: [.8, 1.02, 1, .86][i] * (1.0 if j % 2 else .94))
    I = Part(); I.loft([rg[-1], armring(.50, .056, .058)], AU, PR, g(.4)); I.f = [[f[0][::-1], *f[1:]] for f in I.f]; S.add(I)
    P.add(S.both())
    skirt(P, 1.02, .765, (.164, .126), (.222, .186), PR, g(.93), n=12, jag=.030, seed=5)
    # corda na cintura com no e pontas
    q = lambda dz, e: [p + Z * .012 * math.copysign(1, p.x) * min(1, abs(p.x) / .1) for p in ring(V((0, 0, 1.035 + dz)), X, Y, .148 + e, .112 + e, N, 2.35, PH)]
    P.loft([q(-.022, .004), q(0, .015), q(.022, .002)], W(hips=.6, spine=.4), VC, lambda i, j: mul(ROPE, 1.08 if (i + j) % 2 else .78), shade=[.8, 1.1, .9])
    P.box((.045, .122, 1.032), X, Z, Y, (.020, .022, .016), W('hips'), VC, ROPE, taper=.7, bottom=False)
    for x, L in ((.038, .15), (.060, .11)): P.tube([(x - .0, .130, 1.03), (x + .010, .150, 1.03 - L * .5), (x + .006, .156, 1.03 - L)], [.008, .007, .011], 3, [W('hips'), W(hips=.6, thigh_r=.4), W(hips=.4, thigh_r=.6)], VC, mul(ROPE, .92), hint=Y, cap1=True)
    pouch(P, (-.135, .070, .985), .036, LEATHER, W(hips=.8, thigh_l=.2), yaw=52)
    return P

# ---------------------------------------------------------------------------------------------------- couro
def leather():
    P = Part(); L = hexc(0x6b4730)
    prof = [(1.03, 0, .137, .105), (1.15, .004, .150, .117), (1.25, .008, .180, .140), (1.355, .004, .205, .142), (1.442, -.010, .184, .114), (1.480, -.018, .116, .088)]
    torso(P, prof, VC, L, shade=[.8, .93, 1.05, 1.08, 1, .85]); T = surf_tree(P)
    # painel central de tecido com cadarco
    for x0, x1 in ((-.034, 0), (0, .034)): decal(P, T, [[(x0, a), (x1, a), (x1, b), (x0, b)] for a, b in ((1.43, 1.35), (1.35, 1.25), (1.25, 1.15), (1.15, 1.07))], PR, g(.88), off=.005)
    for z in (1.14, 1.22, 1.30, 1.38):
        decal(P, T, [[(-.040, z + .014), (-.040, z + .005), (.040, z - .014), (.040, z - .005)]], VC, hexc(0xcbb489), off=.012)
    for x in (-13.5, 13.5): strap(P, T, [(x, 1.45), (x, 1.355), (x, 1.25), (x * 1.2, 1.07)], .011, LEATHER_D, off=.001, th=.008)
    # lenco/gola no pescoco (cor principal)
    P.loft([ring(V((0, y, z)), X, Y, rx, ry, 10, 2.1, math.pi / 10) for z, y, rx, ry in ((1.430, -.006, .160, .122), (1.468, -.004, .142, .120), (1.516, -.010, .098, .090), (1.500, -.012, .070, .064))],
           tw, PR, g(.95), shade=lambda i, j: [.7, 1.0, 1.05, .55][i] * (1.0 if j % 2 else .88))
    P.loft([[V((x, y, z)) for x, y, z in r] for r in ([(-.050, .100, 1.452), (.030, .112, 1.440), (.034, .100, 1.44), (-.046, .088, 1.46)], [(-.040, .148, 1.38), (.010, .154, 1.375), (.012, .140, 1.38), (-.036, .134, 1.385)], [(-.020, .160, 1.30), (-.014, .161, 1.30), (-.014, .150, 1.30), (-.020, .149, 1.30)])], W('chest'), PR, g(.9), shade=[.9, 1.05, .9])
    # correia cruzada com fivelas (frente e costas)
    strap(P, T, [(62, 1.41), (36, 1.345), (18, 1.295), (-18, 1.19), (-54, 1.10), (-80, 1.07)], .021, LEATHER_D, off=.010)
    strap(P, T, [(-90, 1.06), (-126, 1.11), (-162, 1.20), (162, 1.31), (126, 1.41)], .021, LEATHER_D, off=.010)
    stud(P, T, 21, 1.30, .026, GOLD, off=.020); stud(P, T, 21, 1.30, .015, LEATHER_D, mat=VC, off=.030, h=.006)
    # manga curta de tecido + ombreira em escamas (maior no ombro da espada)
    S = Part(); rg = [armring(-.18, .068, .080), armring(.05, .078, .083), armring(.40, .076, .080), armring(.56, .072, .076)]
    S.loft(rg[1:], [AS, AU, AU], PR, g(.9), shade=[.75, 1, .8], smooth=True)
    P.add(S.both())
    ax = V((.72, 0, .70))
    def pad(k, nl):
        S = Part(); d = (EL - SH).normalized()
        for i in range(nl):
            t = i / max(1, nl - 1); c = SH + V((.0, 0, .020)) + d * (i * .052 * k); r = (.098 + .006 * i) * k
            a = ax.lerp(d * -1 + V((.9, 0, .4)), t * .5)
            pf = [(r * .45, .062 * k), (r * .88, .034 * k), (r * 1.08, -.012), (r * 1.12, -.030)][min(i, 1):]
            bowl(S, c, a, pf, wmix(PAD, AU, t * .8), VC, lambda q, j, i=i, m=len(pf): LEATHER_D if q == m - 2 else mul(L, 1.12 - .08 * i), n=8, squash=1.02, shade=[1.12, 1.02, .92, 1.0][min(i, 1):], cap=(i == 0), back=(i == nl - 1))
        t = surf_tree(S)
        for a in (-48, 0, 48):
            r = math.radians(a); q, n = on(t, SH, (.80 * math.cos(r), math.sin(r), .60 * math.cos(r))); rivet(S, q, n, .010, wmix(AS, W('shoulder_r'), .5))
        return S
    P.add(pad(1.14, 2)); P.add(pad(.98, 2).mirrored())
    # saiote de tecido + tiras de couro (pteruges)
    skirt(P, 1.01, .80, (.164, .124), (.208, .170), PR, g(.86), n=10, jag=.02, seed=8)
    for k in range(10):
        a = math.radians(18 + 36 * k); s, c = math.sin(a), math.cos(a); n = V((s, c, 0)); u = V((c, -s, 0)); L0 = .185 if k % 2 else .215
        top = V((s * .166, c * .130 - .002, 1.03)); bot = V((s * .238, c * .200 - .004, 1.03 - L0)); mid = top.lerp(bot, .55) + n * .008
        S = Part(); S.loft([[top - u * .034, top + n * .010, top + u * .034], [bot - u * .033, bot + n * .012 - Z * .026, bot + u * .033]], sw, VC, mul(L, 1.02 if k % 2 else .86), closed=False, flip=False, shade=[.75, 1.1])
        P.add(S); q = bot + n * .010
        if k % 2 == 0: rivet(P, q, n, .012, sw(q))
    belt(P, (.148, .112), 1.03, .026, LEATHER_D, grow=.016)
    pouch(P, (.140, .085, .975), .038, LEATHER_L, W(hips=.75, thigh_r=.25), yaw=-55); pouch(P, (-.150, .060, .98), .032, LEATHER, W(hips=.75, thigh_l=.25), yaw=65)
    return P

# ---------------------------------------------------------------------------------------------------- ferro
def iron():
    P = Part(); C = STEEL
    fn = lambda z, x, y: (x, y + (.020 * smooth01((z - 1.10) / .15) * (1 - smooth01((z - 1.38) / .07)) if y > 0 and abs(x) < .06 else 0))
    prof = [(1.06, 0, .143, .110), (1.165, .006, .168, .138), (1.26, .010, .192, .154), (1.36, .006, .210, .152), (1.442, -.008, .188, .122), (1.478, -.016, .122, .094)]
    torso(P, prof, ME, lambda i, j: mul(STEEL_D, 1.15) if i == 0 else C, shade=[.72, .98, 1.08, 1.12, 1.0, .85], fn=fn); T = surf_tree(P)
    # nervura e frisos
    strap(P, T, [(0, 1.43), (0, 1.35), (0, 1.25), (0, 1.09)], .009, STEEL_L, mat=ME, off=0, th=.012)
    for s in (-1, 1):
        for a, z in ((30, 1.112),): stud(P, T, s * a, z, .008, STEEL_L, off=0, h=.010)
    # amasso/brasao: runa simples na cor principal
    decal(P, T, [[(.045, 1.325), (.085, 1.335), (.080, 1.275), (.062, 1.250), (.048, 1.270)]], PR, g(.95), off=.007)
    # gorjal
    P.loft([ring(V((0, y, z)), X, Y, rx, ry, 10, 2.1, math.pi / 10) for z, y, rx, ry in ((1.450, -.010, .160, .118), (1.505, -.012, .102, .094), (1.524, -.012, .108, .100), (1.500, -.012, .074, .068))],
           tw, ME, lambda i, j: (STEEL, STEEL_L, STEEL_D)[i], shade=[.8, .98, 1.12, .4])
    # cota/manga de tecido + ombreira de tres laminas
    S = Part(); S.loft([armring(.10, .078, .083), armring(.42, .076, .080), armring(.60, .073, .077)], [AS, AU, AU], PR, g(.88), shade=[.7, 1, .8], smooth=True)
    d = (EL - SH).normalized()
    for i in (2, 1, 0):
        t = i / 2; c = SH + V((-.002, 0, .024)) + d * (i * .056); r = .126 - .020 * i; a = V((.50, 0, .86)).lerp(V((.95, 0, .10)), t * .6)
        pf = [(r * .42, .074), (r * .84, .046), (r * 1.06, -.004), (r * 1.14, -.020)]
        bowl(S, c, a, pf if i == 0 else pf[1:], wmix(PAD, AU, t * .85), ME, lambda q, j, i=i: STEEL_L if q == (2 if i == 0 else 1) else (STEEL if i == 0 else STEEL_D), n=8, squash=1.0, shade=[1.15, 1.08, .92, 1.08] if i == 0 else [1.05, .9, 1.08], cap=(i == 0), back=(i == 2))
    t = surf_tree(S)
    for a in (-50, 0, 50):
        r = math.radians(a); q, n = on(t, SH + Z * .02, (.72 * math.cos(r), math.sin(r), .55 * math.cos(r))); rivet(S, q, n, .010, PAD)
    vambrace(S, STEEL, STEEL_L, STEEL_D); P.add(S.both())
    # saiote de tecido, faldas e coxotes de aco
    skirt(P, 1.02, .73, (.164, .124), (.218, .186), PR, g(.93), n=12, jag=.018, seed=11, back=.036)
    for i in range(1):
        z = 1.030; e = .026; q = lambda dz, x: ring(V((0, 0, z + dz)), X, Y, .148 + x, .114 + x, N, 2.35, PH)
        P.loft([q(.02, e - .012), q(-.052, e + .020), q(-.070, e + .024)], lambda p, *_: sw(p, k=.5), ME, lambda a, b, i=i: STEEL_L if a == 1 else STEEL, shade=[.75, 1.0, 1.1])
    S = Part()
    for ang, k in ((34, 1), (78, .92)):
        a = math.radians(ang); s, c = math.sin(a), math.cos(a); n = V((s, c, 0)); u = V((c, -s, 0))
        R = [[V((s * rx, c * ry, z)) + u * x * hw * k + n * o for x, o in ((-1, -.012), (0, .014), (1, -.012))] for z, rx, ry, hw in ((.985, .192, .156, .054), (.845, .224, .190, .062), (.812, .232, .198, .046))]
        Q = Part(); Q.loft(R, lambda p, *_: sw(p, k=.85), ME, lambda i, j: STEEL_L if i == 1 else STEEL, closed=False, flip=False, shade=[.75, 1.0, 1.1]); S.add(Q)
    P.add(S.both()); belt(P, (.150, .114), 1.055, .022, LEATHER_D, grow=.014)
    return P

# ---------------------------------------------------------------------------------------------------- cavaleiro
PAD = W(shoulder_r=.82, upper_arm_r=.18)
def vambrace(S, c, rim, dark, spike=False):
    """Avambraco de placas sobre a bracadeira (segue o forearm)."""
    limb(S, 'forearm_r', [(.06, .084, .086), (.16, .082, .083), (.86, .058, .062), (1.0, .064, .068)], ME, lambda i, j: (rim, c, rim)[i], [.8, 1.05, .95, 1.05])
    a, b = EL, J['forearm_r'][2]; d = (b - a).normalized(); o = V((.75, -.60, 0)); o = (o - d * o.dot(d)).normalized(); s = d.cross(o)
    q = lambda t, r, h: a + d * t + o * r + s * h     # cotoveleira em leque
    S.loft([[q(.060, .068, -.050), q(.10, .080, 0), q(.060, .068, .050)], [q(.0, .070, -.066), q(-.004, .086, 0), q(.0, .070, .066)], [q(-.045, .056, -.040), q(-.060, .066, 0), q(-.045, .056, .040)]], W(forearm_r=.75, upper_arm_r=.25), ME, lambda i, j: (c, rim)[i], closed=False, shade=[.9, 1.1, 1.15])
    if spike: S.spike(q(.12, .066, 0), q(.05, .128, 0), .018, 4, W('forearm_r'), ME, rim, tipshade=1.4)
def greave(S, c, rim, hi):
    """Greva e joelheira sobre a bota."""
    f = V((0, .010, 0)); limb(S, 'shin_r', [(.08, .094, .092), (.20, .090, .096), (.55, .080, .088), (.90, .066, .072), (.97, .070, .080)], ME, lambda i, j: (rim, c, c, rim)[i], [.85, 1.08, 1.0, .85, .95], n=5, arc=(-108, 108), off=f)
    k = J['shin_r'][1] + V((.002, .078, .008)); w = W(thigh_r=.35, shin_r=.65)
    o = [(-.072, .02), (-.040, .075), (0, .095), (.040, .075), (.072, .02), (.036, -.060), (0, -.085), (-.036, -.060)]
    S.loft([[k + V((x, -abs(x) * .55 - .004, z)) for x, z in o], [k + V((x * .80, .012 - abs(x) * .40, z * .80)) for x, z in o], [k + V((0, .052, .010))] * 8], w, ME, lambda i, j: rim if i == 0 else (hi if j in (1, 2) else c), shade=[.85, 1.0, 1.25])
    # bico de aco da bota
    S.loft([[V((.150 + x * .070, y, z)) for x, y, z in ((-1.02, .085, .020), (-.72, .080, .095), (.72, .080, .095), (1.02, .085, .020))], [V((.158 + x * .070, y, z)) for x, y, z in ((-1.0, .150, .018), (-.66, .150, .086), (.66, .150, .086), (1.0, .150, .018))], [V((.166 + x * .050, y, z)) for x, y, z in ((-1, .212, .018), (-.4, .224, .052), (.4, .224, .052), (1, .212, .018))]], W('foot_r'), ME, lambda i, j: (c, rim)[i], closed=False, shade=[.9, 1.05, 1.1])

def cape():
    P = Part(); cols, rows = 7, 5; rng = random.Random(4); rings = []
    zs = [1.470, 1.34, 1.10, .84, .59]; hem = [.03, -.055, .035, -.03, .06, -.07, .02, -.045, .03]
    for r, z in enumerate(zs):
        t = r / (rows - 1); hw = lerp(.165, .300, t ** .8); row = []
        for c in range(cols):
            u = c / (cols - 1) * 2 - 1; wrap = abs(u) ** 2.2
            y = -lerp(.150, .200, t) + wrap * lerp(.085, .055, t) - (.026 * t + .006) * (1 if c % 2 else -1)
            if r == 0: y = -.132 + wrap * .075
            row.append(V((u * hw, y, z + (hem[c] if r == rows - 1 else 0))))
        rings.append(row)
    def w(p, i, j):
        z = zs[i]
        return [W('chest'), W(chest=.5, cape_1=.5), W(cape_1=.9, cape_2=.1), W(cape_1=.2, cape_2=.8), W('cape_2')][i]
    P.loft(rings, w, PR, g(.95), closed=False, flip=True, smooth=True, shade=lambda i, j: [.8, .98, 1.0, .92, .80][i] * (1.08 if j % 2 else .80))
    return P.doubled(.5)

def knight():
    P = Part()
    fn = lambda z, x, y: (x, y + (.026 * smooth01((z - 1.10) / .15) * (1 - smooth01((z - 1.38) / .07)) if y > 0 and abs(x) < .06 else 0))
    prof = [(1.04, 0, .144, .112), (1.15, .006, .160, .132), (1.25, .012, .200, .160), (1.36, .008, .220, .158), (1.442, -.006, .196, .126), (1.478, -.014, .134, .100)]
    torso(P, prof, ME, DARK, shade=[.7, .98, 1.1, 1.14, 1.0, .85], fn=fn); T = surf_tree(P)
    # placa abdominal em V, frisos de ouro
    for s in (-1, 1):
        strap(P, T, [(s * 3, 1.395), (s * 18, 1.36), (s * 54, 1.36), (s * 66, 1.43)], .012, GOLD, mat=ME, off=.003, th=.013)
        strap(P, T, [(s * 2, 1.15), (s * 18, 1.18), (s * 54, 1.22), (s * 90, 1.25)], .013, GOLD, mat=ME, off=.003, th=.013)
        # veios ambar que partem da gema
        decal(P, T, [[(s * .030, 1.300), (s * .034, 1.290), (s * .085, 1.312), (s * .100, 1.330)], [(s * .024, 1.262), (s * .032, 1.268), (s * .066, 1.236), (s * .078, 1.216)]], GL, AMBER, off=.007)
    # gema do peito com engaste
    q = surf(T, 0, 1.28, .0); w = W('chest')
    rh = lambda r, k, y: [q + V((x * r, y, z * r * k)) for x, z in ((0, 1), (.62, .5), (.62, -.5), (0, -1.25), (-.62, -.5), (-.62, .5))]
    P.loft([rh(.058, 1, -.012), rh(.050, 1, .017), rh(.034, 1, .012)], w, ME, lambda i, j: (GOLD, GOLD_L)[i], shade=[.8, 1.05, 1.0])
    P.loft([rh(.036, 1, .008), rh(.016, 1, .026)], w, GL, lambda i, j: AMBER if j % 2 else hexc(0xff8416), cap1=True, capcol=AMBER_L)
    # gorjal alto com pontas
    zf = lambda k: [ring(V((0, y, z)), X, Y, rx, ry, N, 2.1, PH, fn=lambda j, a, b, rx=rx, ry=ry: (a, b)) for z, y, rx, ry in k]
    G = zf(((1.452, -.008, .170, .126), (1.515, -.014, .116, .108), (1.552, -.020, .132, .124), (1.545, -.020, .116, .108), (1.47, -.014, .072, .064)))
    for i in (2, 3):
        for j, p in enumerate(G[i]): p.z += (-.045 if p.y > .05 else .012 + (.018 if abs(p.x) < .06 else 0))
    P.loft(G, tw, ME, lambda i, j: (DARK, DARK, GOLD_L, DARK_D)[i], shade=[.8, 1.0, 1.12, .9, .4])
    # manga de malha + ombreiras enormes
    S = Part(); S.loft([armring(.30, .076, .080), armring(.66, .076, .080), armring(.72, .056, .058)], AU, ME, lambda i, j: (DARK_D, GOLD)[i], shade=[.8, 1.0, .7])
    d = (EL - SH).normalized()
    for i in (2,):
        c = SH + V((.006, 0, .010)) + d * .112; r = .112; a = V((.95, 0, .22))
        bowl(S, c, a, [(r * .85, .030), (r * 1.06, -.006), (r * 1.14, -.020)], wmix(AS, AU, .45 + i * .25), ME, lambda q, j: GOLD if q == 1 else DARK, n=8, shade=[1.05, .9, 1.05], cap=False, back=(i == 2))
    a = V((.42, 0, .90)); c = SH + V((.006, 0, .040))
    # calota principal: borda externa alongada e levantada
    def fl(i, j, q):
        o = q - c; k = [0, .02, .14, .24][i]; return V((max(0, o.x) * k * 1.6, o.y * k * .3, max(0, o.x) * k * .15))
    bowl(S, c, a, [(.050, .094), (.110, .064), (.150, .000), (.164, -.016)], PAD, ME, lambda q, j: GOLD if q == 2 else DARK, n=12, squash=1.05, shade=[1.2, 1.12, .92, 1.08], fn=fl)
    # crista vertical (protecao do pescoco) e espinhos
    we = PAD; e0 = c + V((-.030, 0, .074))
    R = [[e0 + V((ox + th, y, z)) for ox, y, z, th in pr] for pr in (
        [(.0, -.088, -.035, -.008), (-.012, -.050, .045, -.006), (-.016, .0, .066, -.006), (-.012, .050, .045, -.006), (.0, .088, -.035, -.008)],
        [(.0, -.088, -.035, .008), (-.012, -.050, .045, .006), (-.016, .0, .066, .006), (-.012, .050, .045, .006), (.0, .088, -.035, .008)])]
    ids = [[S.vert(p, we, (.7 if k in (0, 4) else 1.15)) for k, p in enumerate(r)] for r in R]
    S.face(ids[0], ME, DARK_L); S.face(ids[1][::-1], ME, DARK)
    for k in range(4): S.face([ids[0][k], ids[1][k], ids[1][k + 1], ids[0][k + 1]][::-1], ME, GOLD_L)
    for y, L, r in ((0, .165, .026), (.074, .115, .021), (-.074, .125, .021)):
        b = c + V((.074, y, .056)); S.spike(b, b + V((.62, y * 2.2, .80)).normalized() * L, r, 4, we, ME, DARK_L, mid=b + V((.95, y * 1.8, .45)).normalized() * L * .5, tipshade=1.5)
        if y == 0: S.tube([b - V((.004, 0, .004)), b + V((.022, y * .06, .012))], [r * 1.5, r * 1.05], 5, we, ME, GOLD, shade=[.85, 1.1])
    # runa ambar na calota
    q0 = c + V((.108, 0, .040)); S.box(q0 + V((.026, 0, .010)), Y, V((-.6, 0, .8)), V((.8, 0, .6)), (.016, .024, .007), we, GL, AMBER, taper=.35, bottom=False)
    P.add(S.both())
    # faldas, coxotes e tabardo
    for i in range(1):
        z = 1.020; e = .012; q = lambda dz, x: ring(V((0, 0, z + dz)), X, Y, .148 + x, .116 + x, N, 2.35, PH)
        P.loft([q(.022, e - .012), q(-.052, e + .020), q(-.072, e + .025)], lambda p, *_: sw(p, k=.5), ME, lambda a, b: GOLD if a == 1 else DARK, shade=[.75, 1.0, 1.08])
    S = Part()
    for ang, k in ((44, 1.0), (92, .95)):
        a_ = math.radians(ang); s, cc = math.sin(a_), math.cos(a_); n = V((s, cc, 0)); u = V((cc, -s, 0))
        R = [[V((s * rx, cc * ry, z)) + u * x * hw * k + n * o + V((0, 0, dz)) for x, o, dz in ((-1, -.014, .014), (0, .020, -.018 * (z < .84)), (1, -.014, .014))] for z, rx, ry, hw in ((.970, .182, .150, .058), (.88, .204, .172, .070), (.785, .222, .190, .058), (.757, .230, .198, .044))]
        Q = Part(); Q.loft(R, lambda p, *_: sw(p, k=.85), ME, lambda i, j: GOLD if i == 2 else DARK, closed=False, flip=False, shade=[.7, 1.02, 1.05, 1.12]); S.add(Q)
    vambrace(S, DARK, GOLD, DARK_D, spike=True); greave(S, DARK, GOLD, DARK_L); P.add(S.both())
    for sgn, L in ((1, .60), (-1, .70)):   # tabardo frente/costas
        R = []; ws = [(1.0, .062, .134), (.86, .076, .170), (L, .090, .186)]
        for i, (z, hw, y) in enumerate(ws):
            R.append([V((x * hw * sgn, sgn * (y + o), z + (dz if i == 2 else 0))) for x, o, dz in ((-1, -.010, .035), (-.35, .008, -.03), (.3, .0, .02), (1, -.010, -.02))])
        Q = Part(); Q.loft(R, lambda p, *_: sw(p, k=.62), PR, g(.95), closed=False, flip=False, smooth=True, shade=lambda i, j: [.8, 1, .88][i] * (.98, 1.05, .92, 1.0)[j]); P.add(Q.doubled(.45))
    # chama bordada no tabardo
    f = lambda x, z: V((x, .186 + (.80 - z) * .06, z)); wq = lambda p: sw(p, k=.62)
    for tri in ([(-.026, .800), (0, .765), (0, .845)], [(.026, .800), (0, .845), (0, .765)], [(-.026, .800), (0, .845), (-.018, .860)], [(.026, .800), (.012, .885), (0, .845)]):
        ps = [f(*t) for t in tri]; ids = [P.vert(p, wq(p)) for p in ps]; P.face(ids if (ps[1] - ps[0]).cross(ps[2] - ps[0]).y > 0 else ids[::-1], VC, GOLD_L)
    belt(P, (.150, .118), 1.040, .022, LEATHER_D, grow=.016, buckle=None)
    c = V((0, .142, 1.040)); P.box(c, X, Z, Y, (.036, .032, .014), W('hips'), ME, GOLD, taper=.72, bottom=False); P.box(c + Y * .014, X + Z, X * -1 + Z, Y, (.013, .013, .008), W('hips'), GL, AMBER, taper=.4, bottom=False)
    # capa e presilhas
    P.add(cape())
    for s in (-1, 1): P.box((s * .125, -.085, 1.480), X, Y, Z, (.026, .026, .012), W('chest'), ME, GOLD, taper=.6, bottom=False)
    return P

def build(): return {'chest_cloth': cloth(), 'chest_leather': leather(), 'chest_iron': iron(), 'chest_knight': knight()}
