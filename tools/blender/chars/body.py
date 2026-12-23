"""Corpo: cabeca, pescoco, bracos, maos, calcas e botas. (O tronco vem sempre de um chest_*.)"""
from lib import *
from rig import J, HD, HT, HP, HS, WR, EL, SH, GRIP, mx

SK, HA, PR, SE, VC, ME, GL = 'mat_skin', 'mat_hair', 'mat_primary', 'mat_secondary', 'mat_vc', 'mat_metal', 'mat_glow'
LEATHER = hexc(0x5a3d2a); LEATHER_D = hexc(0x3b2920); LEATHER_L = hexc(0x8a6242); SOLE = hexc(0x231c1a)
STEEL = hexc(0x8d95a3); STEEL_D = hexc(0x565d6b); STEEL_L = hexc(0xc9d0dc); GOLD = hexc(0xc99a45); GOLD_L = hexc(0xf0cd7a)

# Secoes da cabeca: 7 colunas (frente-centro ... nuca-centro)
HC = 1.10; HO = V((0, .004, 1.53))
HEAD = [(z, p) for z, p in [
 (1.478, [(0, .046), (.026, .044), (.050, .026), (.060, 0), (.056, -.035), (.036, -.070), (0, -.080)]),
 (1.496, [(0, .108), (.028, .101), (.050, .064), (.066, .016), (.066, -.035), (.042, -.080), (0, -.092)]),
 (1.524, [(0, .116), (.031, .109), (.062, .068), (.083, .014), (.078, -.042), (.047, -.090), (0, -.103)]),
 (1.556, [(0, .114), (.032, .107), (.070, .071), (.091, .014), (.086, -.045), (.052, -.098), (0, -.112)]),
 (1.594, [(0, .112), (.032, .108), (.077, .078), (.095, .015), (.091, -.046), (.056, -.106), (0, -.121)]),
 (1.630, [(0, .109), (.022, .098), (.072, .078), (.096, .015), (.093, -.046), (.059, -.110), (0, -.126)]),
 (1.660, [(0, .121), (.030, .119), (.077, .086), (.097, .015), (.094, -.046), (.060, -.111), (0, -.128)]),
 (1.700, [(0, .119), (.036, .113), (.074, .079), (.095, .012), (.092, -.046), (.059, -.109), (0, -.125)]),
 (1.748, [(0, .092), (.032, .087), (.062, .059), (.079, .005), (.077, -.046), (.048, -.096), (0, -.109)]),
 (1.786, [(0, .034), (.016, .032), (.034, .018), (.043, -.010), (.040, -.040), (.024, -.064), (0, -.071)])]]
def hp(lv, col, off=0.0):
    """Ponto da cabeca (nivel fracionario, coluna 0..11 em volta), afastado 'off' para fora."""
    lv = max(0, min(len(HEAD) - 1, lv)); i = min(int(lv), len(HEAD) - 2); t = lv - i
    c = col % 12; m = c > 6; c = 12 - c if m else c; k = min(int(c), 5); u = c - k
    def at(l):
        a, b = HEAD[l][1][k], HEAD[l][1][k + 1]; return V((lerp(a[0], b[0], u), lerp(a[1], b[1], u), HEAD[l][0]))
    p = at(i).lerp(at(i + 1), t)
    if m: p.x = -p.x
    p = HO + (p - HO) * HC
    if off:
        c0 = V((0, -.01, min(p.z, 1.66))); n = (p - c0).normalized(); p += n * off
    return p
def head_ring(lv, off=0.0): return [hp(lv, j, off) for j in range(12)]

def head():
    P = Part(); w = W('head')
    def shade(i, j):
        s = 1.0
        if i == 5 and j in (1, 11): s = .86   # orbitas
        if i == 0: s = .80
        if i == 4 and j in (2, 10): s = 1.04
        return s
    P.loft([head_ring(i) for i in range(10)], w, SK, g(.95), shade=shade, cap1=True, smooth=True)
    # nariz
    a = [hp(5.75, 0, .001), hp(4.75, .30, .002), hp(4.05, .52, -.001), hp(4.05, 11.48, -.001), hp(4.75, 11.7, .002)]
    tip = hp(4.35, 0) + V((0, .034, -.004)); br = hp(5.5, 0) + V((0, .012, 0)); un = hp(4.02, 0) + V((0, .004, 0))
    ids = [P.vert(p, w, .97) for p in a]; t = P.vert(tip, w, 1.05); b = P.vert(br, w, 1.05); u = P.vert(un, w, .7)
    for f in ((0, b, 1), (b, t, 1), (1, t, 2), (2, t, u), (0, 4, b), (b, 4, t), (4, 3, t), (3, u, t)):
        q = [ids[x] if x < 5 else x for x in f]  # 0-4: contorno; b/t/u ja sao indices
        P.face(q[::-1], SK, g(.97))
    # orelhas
    E = Part()
    c = hp(4.6, 3.45); E.loft([[c + V((x, y, z)) for x, y, z in r] for r in
        ([(-.012, .020, -.030), (-.012, .026, .022), (-.012, -.012, .036), (-.012, -.018, -.026)],
         [(.018, .010, -.022), (.022, .010, .024), (.024, -.026, .040), (.018, -.022, -.018)])], w, SK, g(.92), cap1=True, shade=[.75, 1])
    # olhos
    def patch(pts, col, mat=VC, off=.0): E.face([E.vert(p + V((0, off, 0)), w) for p in pts][::-1], mat, col, ao=False)
    ey = hp(4.98, 1.42); n = .0065
    def q(x0, x1, z0, z1, tl=0, o=0):  # retangulo no plano do olho, acompanhando a curvatura
        def s(x, z): return V((ey.x + x, ey.y + n + o - max(0, x + .004) * .52 - abs(z) * .12, ey.z + z))
        return [s(x0, z0), s(x1, z0 + tl * .3), s(x1, z1 + tl), s(x0, z1)]
    patch(q(-.022, .028, -.016, .014, .004), hexc(0xf2efe8))
    patch(q(-.009, .013, -.016, .014, .002, .0016), hexc(0x3d6f94))
    patch(q(-.003, .007, -.010, .010, 0, .0030), hexc(0x0c0d14))
    patch(q(-.007, -.001, .003, .010, 0, .0040), hexc(0xffffff))
    # palpebra: cunha escura que da o olhar serio
    r0 = q(-.026, .034, .012, .022, .006); r1 = [p + V((0, .008, 0)) for p in q(-.024, .032, .013, .018, .006)]
    E.loft([r0, r1], w, SK, g(.55), cap1=True, ao=False)
    # sobrancelha
    bx = [hp(5.90, .62, .004), hp(6.02, 1.35, .005), hp(5.98, 2.12, .002)]
    E.tube(bx, [(.006, .009), (.007, .0105), (.003, .004)], 4, w, HA, g(.85), hint=V((0, 0, 1)), cap0=True, cap1=True, phase=math.pi / 4, ao=False)
    P.add(E.both())
    # boca
    mo = [hp(2.98, x, .0022) for x in (11.05, 0, .95)]; lo = [hp(2.80, x, .0022) for x in (11.3, 0, .7)]
    i1 = [P.vert(p, w) for p in mo]; i2 = [P.vert(p, w) for p in lo]
    for k in (0, 1): P.face([i1[k], i2[k], i2[k + 1], i1[k + 1]][::-1], SK, g(.48), ao=False)
    return P

def neck():
    P = Part()
    rs = [ring(c, V((1, 0, 0)), V((0, 1, 0)), rx, ry, 8, phase=math.pi / 8) for c, rx, ry in
          ((V((0, -.022, 1.40)), .085, .066), (V((0, -.018, 1.455)), .062, .058), (V((0, -.006, 1.53)), .056, .056))]
    P.loft(rs, [W('chest'), W(chest=.35, neck=.65), W(neck=.4, head=.6)], SK, g(.9), shade=[.8, .85, .7], smooth=True)
    return P

def hand():
    """Mao direita em punho (serve para empunhar e para gestos)."""
    P = Part(); w = W('hand_r'); s = HS
    pt = lambda d, t, p: WR + (HD * d + HT * t + HP * p) * s
    # palma: secao octogonal achatada
    sec = lambda d, ht, hp_, cp, ct=0: [pt(d, ct + x * ht, cp + y * hp_) for x, y in ((1, 0), (.62, 1), (-.62, 1), (-1, 0), (-.62, -1), (.62, -1))]
    P.loft([sec(-.012, .030, .024, 0), sec(.022, .038, .026, 0), sec(.094, .047, .018, -.004)], w,
           lambda i, j: VC if i < 1 else SK, lambda i, j: LEATHER if i < 1 else g(.95), shade=[.8, 1, 1], cap1=True)
    # reforco de couro no dorso
    P.box(pt(.050, 0, -.024), HD, HT, HP * -1, (.026 * s, .032 * s, .006 * s), w, VC, LEATHER_D, taper=.72, bottom=False)
    # dedos enrolados no cabo
    for k in range(4):
        t = .0345 - k * .0230; L = [1, 1.06, 1.02, .9][k]; r = .0112
        path = [(.086, -.006), (.086 + .032 * L, .012), (.080 + .020 * L, .050)]
        rings = []
        for i, (d, p) in enumerate(path):
            a = path[min(i + 1, 2)]; b = path[max(i - 1, 0)]; tx, ty = a[0] - b[0], a[1] - b[1]; m = math.hypot(tx, ty)
            nx, ny = -ty / m, tx / m; h = [.0125, .0135, .0095][i]
            rings.append([pt(d + nx * h * y, t + r * x, p + ny * h * y) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        P.loft(rings, w, SK, g(.95), shade=[.80, 1.04, .90])
    # polegar
    P.tube([pt(.026, .034, .010), pt(.058, .054, .032), pt(.102, .026, .062)],
           [.0155 * s, .0155 * s, .010 * s], 5, w, SK, g(.96), hint=HP, cap1=True, shade=[.8, 1.04, .95])
    return P

def arm():
    P = Part(); a, b = SH, EL; d1 = (EL - SH); d2 = (WR - EL); sh = 'shoulder_r'; ua = 'upper_arm_r'; fa = 'forearm_r'
    m = (d1.normalized() + d2.normalized()).normalized()
    def rg(c, ax, rx, ry): u, v = frame(ax, V((0, 1, 0))); return ring(c, u, v, rx, ry, 8, phase=math.pi / 8)
    # manga (tecido)
    P.loft([rg(a - d1 * .06, d1, .060, .062), rg(a + d1 * .34, d1, .069, .071), rg(a + d1 * .74, d1, .056, .059),
            rg(b + m * -.012 + V((0, -.004, 0)), m, .050, .054), rg(b + d2 * .14, d2, .054, .054)],
           [W(**{sh: .5, ua: .5}), W(ua), W(ua), W(**{ua: .5, fa: .5}), W(fa)], SE, g(.95), shade=[.7, 1, .88, .84, .75], smooth=True)
    # bracadeira de couro, com aba no cotovelo e tiras
    P.loft([rg(b + d2 * .10, d2, .050, .050), rg(b + d2 * .15, d2, .074, .072), rg(b + d2 * .25, d2, .068, .067), rg(b + d2 * .52, d2, .060, .061), rg(b + d2 * .64, d2, .056, .057),
            rg(b + d2 * .97, d2, .046, .049), rg(b + d2 * 1.04, d2, .034, .034)],
           W(fa), VC, lambda i, j: (LEATHER_D, LEATHER_L, LEATHER, LEATHER_D, LEATHER, LEATHER_D)[i], shade=[.6, 1.1, .95, 1, .95, 1.05, .6], smooth=True)
    return P

def pelvis():
    P = Part(); X, Y = V((1, 0, 0)), V((0, 1, 0))
    def w(p, i, j):
        t = [0, .12, .25, .2][i] * min(1, abs(p.x) / .08); s = 'thigh_r' if p.x > 0 else 'thigh_l'
        return wmix(W('hips'), W(s), t)
    P.loft([ring(V((0, y, z)), X, Y, rx, ry, 8, 2.3, math.pi / 8) for z, y, rx, ry in
            ((1.06, 0, .134, .100), (.945, .002, .144, .096), (.88, .006, .122, .080), (.845, .006, .05, .042))],
           w, SE, g(.9), shade=[.8, .85, .7, .55], cap1=True, smooth=True)
    return P

def leg():
    P = Part(); th, sh, ft = 'thigh_r', 'shin_r', 'foot_r'; h, k, a, toe = J[th][1], J[sh][1], J[ft][1], J[ft][2]
    X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1)); o = math.pi / 8
    R = lambda c, rx, ry, pw=2.2: ring(c, X, Y, rx, ry, 8, pw, o)
    at = lambda t: h.lerp(k, t); bt = lambda t: k.lerp(a, t)
    # coxa
    P.loft([R(at(.02) + V((-.008, -.004, 0)), .082, .092), R(at(.34) + V((-.002, -.002, 0)), .090, .101), R(at(.88) + Y * .004, .067, .073),
            R(k + Y * .004, .061, .066), R(bt(.10), .062, .064)],
           [W(hips=.45, thigh_r=.55), W(th), W(thigh_r=.85, shin_r=.15), W(thigh_r=.5, shin_r=.5), W(sh)], SE, g(.95), shade=[.65, 1.0, .95, .85, .75], smooth=True)
    # bota: aba, cano, tornozelo
    P.loft([R(bt(.05), .062, .066), R(bt(.09) + Y * -.002, .084, .088), R(bt(.50) + Y * -.012, .074, .080), R(bt(.62) + Y * -.010, .068, .074), R(bt(.84) + Y * -.004, .055, .062), R(bt(1.0) + Y * .004 - Z * .02, .056, .066)],
           [W(sh)] * 5 + [W(shin_r=.45, foot_r=.55)], VC, lambda i, j: (LEATHER_D, LEATHER, LEATHER_D, LEATHER, LEATHER)[i], shade=[.6, 1.15, 1, .95, .82, .85], smooth=True)
    # joelheira de couro/metal
    c = k + V((.002, .066, .005))
    P.loft([[c + V((x * .058, -.034 - abs(x) * .02, z)) for x, z in ((-1, .0), (-.6, .062), (.6, .062), (1, 0), (.55, -.082), (-.55, -.082))],
            [c + V((x * .034, .012, z)) for x, z in ((-1, .004), (-.6, .034), (.6, .034), (1, .004), (.45, -.044), (-.45, -.044))]],
           W(thigh_r=.35, shin_r=.65), VC, LEATHER, shade=[.75, 1.2], cap1=True, capcol=LEATHER_L)
    # pe: do calcanhar a ponta; secoes no plano XZ
    cx = lambda y: lerp(a.x, toe.x, (y - a.y) / (toe.y - a.y))
    def sec(y, hw, top, z0=.0, r=.7): x = cx(y); return [V((x + p * hw, y, z)) for p, z in ((-1, z0), (1, z0), (1.04, z0 + .026), (1.0, lerp(z0 + .026, top, .55)), (r * .72, top), (-r * .72, top), (-1.0, lerp(z0 + .026, top, .55)), (-1.04, z0 + .026))]
    S = [sec(-.096, .044, .100, .002), sec(.005, .054, .128), sec(.070, .062, .092), sec(.140, .064, .072, .002), sec(.198, .046, .050, .012)]
    P.loft(S, lambda p, i, j: W(ft), VC, lambda i, j: SOLE if j in (0, 1, 7) else LEATHER_L if i == 3 else LEATHER, shade=[.8, .9, 1, 1.05, 1.0], cap0=True, cap1=True, capcol=LEATHER_D)
    return P

def build():
    P = Part(); P.add(head()); P.add(neck()); P.add(pelvis())
    side = Part(); side.add(hand()); side.add(arm()); side.add(leg())
    return P.add(side.both())
