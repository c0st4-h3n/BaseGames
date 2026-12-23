"""Corpo v2 (pesadelo lucido): figura esguia, cabeca pequena, rosto quase ausente (orbitas em sombra), panos e couro negros.
O tronco vem sempre de um chest_*/robe_*/garb_*."""
from lib import *
from rig import J, HD, HT, HP, HS, WR, EL, SH, GRIP, mx

SK, HA, PR, SE, VC, ME, GL = 'mat_skin', 'mat_hair', 'mat_primary', 'mat_secondary', 'mat_vc', 'mat_metal', 'mat_glow'
# paleta: preto (nunca puro), ouro velho, sangue, osso
BLK = hexc(0x292a32); BLK_D = hexc(0x1b1c21); BLK_L = hexc(0x43444f); CLO = hexc(0x2e2c33); CLO_D = hexc(0x1d1c21); CLO_L = hexc(0x474450)
GOLD = hexc(0xb38a45); GOLD_L = hexc(0xe4c88e); GOLD_D = hexc(0x6f5024)
BLOOD = hexc(0x7a1420); BLOOD_L = hexc(0xb81c2c); BONE = hexc(0xd8ccb6); BONE_D = hexc(0x8d8272)
GBLOOD = hexc(0xe0182a); GBLOOD_L = hexc(0xff6a5a); GGOLD = hexc(0xf0a040); GGOLD_L = hexc(0xffe2a8)
# nomes antigos, mantidos para quem importar deste modulo
LEATHER, LEATHER_D, LEATHER_L, SOLE = hexc(0x322f35), hexc(0x201f24), hexc(0x4e4a54), hexc(0x18181c)
STEEL, STEEL_D, STEEL_L = BLK, BLK_D, BLK_L

# Secoes da cabeca: 7 colunas (frente-centro ... nuca-centro)
HC = .855; HO = V((0, .004, 1.53)); HUP = .020
HEAD = [(z, p) for z, p in [
 (1.468, [(0, .030), (.022, .028), (.042, .016), (.052, -.004), (.050, -.036), (.034, -.070), (0, -.080)]),
 (1.482, [(0, .104), (.016, .099), (.038, .058), (.056, .010), (.061, -.036), (.041, -.079), (0, -.091)]),
 (1.522, [(0, .108), (.026, .100), (.051, .062), (.071, .010), (.073, -.042), (.046, -.089), (0, -.102)]),
 (1.562, [(0, .110), (.026, .101), (.056, .063), (.080, .010), (.081, -.045), (.051, -.097), (0, -.111)]),
 (1.604, [(0, .107), (.030, .101), (.071, .073), (.089, .012), (.087, -.046), (.055, -.105), (0, -.120)]),
 (1.640, [(0, .102), (.026, .086), (.066, .068), (.090, .012), (.089, -.046), (.058, -.109), (0, -.125)]),
 (1.672, [(0, .119), (.031, .117), (.073, .083), (.091, .012), (.090, -.046), (.059, -.110), (0, -.127)]),
 (1.714, [(0, .115), (.036, .108), (.069, .073), (.088, .008), (.088, -.046), (.058, -.108), (0, -.124)]),
 (1.764, [(0, .086), (.031, .080), (.057, .052), (.073, .000), (.073, -.046), (.047, -.095), (0, -.108)]),
 (1.800, [(0, .030), (.015, .028), (.031, .014), (.040, -.012), (.038, -.040), (.024, -.064), (0, -.071)])]]
def hp(lv, col, off=0.0):
    """Ponto da cabeca (nivel fracionario, coluna 0..11 em volta), afastado 'off' para fora."""
    lv = max(0, min(len(HEAD) - 1, lv)); i = min(int(lv), len(HEAD) - 2); t = lv - i
    c = col % 12; m = c > 6; c = 12 - c if m else c; k = min(int(c), 5); u = c - k
    def at(l):
        a, b = HEAD[l][1][k], HEAD[l][1][k + 1]; return V((lerp(a[0], b[0], u), lerp(a[1], b[1], u), HEAD[l][0]))
    p = at(i).lerp(at(i + 1), t)
    if m: p.x = -p.x
    p = HO + (p - HO) * HC + V((0, 0, HUP))
    if off:
        c0 = V((0, -.01, min(p.z, 1.655))); n = (p - c0).normalized(); p += n * off
    return p
def head_ring(lv, off=0.0): return [hp(lv, j, off) for j in range(12)]

def head():
    P = Part(); w = W('head')
    def shade(i, j):
        if i == 5 and j in (1, 11): return .34    # orbitas fundas
        if i == 5 and j in (2, 10): return .72
        if i == 0: return .62
        if i in (2, 3) and j in (2, 10): return .80   # macas do rosto cavadas
        if i == 4 and j in (2, 10): return 1.06
        if i == 6 and j in (0, 1, 11): return .98
        return .98
    T = head_ring(9); ap = sum(T, V()) / 12 + V((0, 0, .009))
    P.loft([head_ring(i) for i in range(10)] + [[ap] * 12], w, SK, g(.96), shade=shade, smooth=True)
    # nariz: uma quilha reta, sem narinas
    a = [hp(5.8, 0, .001), hp(4.6, .34, .001), hp(3.75, .42, .000), hp(3.75, 11.58, .000), hp(4.6, 11.66, .001)]
    tip = hp(4.0, 0) + V((0, .021, 0)); br = hp(5.5, 0) + V((0, .010, 0)); un = hp(3.72, 0) + V((0, .003, 0))
    ids = [P.vert(p, w, .97) for p in a]; t = P.vert(tip, w, 1.08); b = P.vert(br, w, 1.04); u = P.vert(un, w, .6)
    for f in ((0, b, 1), (b, t, 1), (1, t, 2), (2, t, u), (0, 4, b), (b, 4, t), (4, 3, t), (3, u, t)):
        q = [ids[x] if x < 5 else x for x in f]; P.face(q[::-1], SK, g(.97))
    E = Part()
    c = hp(4.5, 3.45); E.loft([[c + V((x, y, z)) * .82 for x, y, z in r] for r in
        ([(-.012, .020, -.030), (-.012, .026, .022), (-.012, -.012, .036), (-.012, -.018, -.026)],
         [(.014, .008, -.022), (.018, .008, .024), (.020, -.026, .044), (.014, -.022, -.018)])], w, SK, g(.90), cap1=True, shade=[.7, 1])
    # olhos: so um corte de sombra na orbita
    q = [hp(5.42, .55, .003), hp(5.50, 1.25, .004), hp(5.32, 1.95, .002), hp(4.86, 1.70, .003), hp(4.76, 1.05, .004), hp(5.0, .60, .003)]
    ids = [E.vert(p, w) for p in q]; cc = E.vert(sum(q, V()) / 6 + V((0, -.003, 0)), w)
    for k in range(6): E.face([ids[k], cc, ids[(k + 1) % 6]][::-1], SK, g(.10 if k in (0, 1) else .17), ao=False)
    fa = E.f[-1][0]; pa, pb, pc = (E.v[i][0] for i in fa)
    if (pb - pa).cross(pc - pa).y < 0:
        for f in E.f[-6:]: f[0] = f[0][::-1]
    P.add(E.both())
    # boca: quase nada
    mo = [hp(2.62, x, .0016) for x in (11.25, 0, .75)]; lo = [hp(2.50, x, .0016) for x in (11.4, 0, .6)]
    i1 = [P.vert(p, w) for p in mo]; i2 = [P.vert(p, w) for p in lo]
    for k in (0, 1): P.face([i1[k], i2[k], i2[k + 1], i1[k + 1]][::-1], SK, g(.62), ao=False)
    return P

def neck():
    P = Part()
    rs = [ring(c, V((1, 0, 0)), V((0, 1, 0)), rx, ry, 8, phase=math.pi / 8) for c, rx, ry in
          ((V((0, -.022, 1.395)), .080, .060), (V((0, -.019, 1.455)), .049, .047), (V((0, -.012, 1.535)), .046, .047))]
    P.loft(rs, [W('chest'), W(chest=.35, neck=.65), W(neck=.4, head=.6)], SK, g(.9), shade=[.75, .85, .55], smooth=True)
    return P

def hand():
    """Mao direita em punho: luva negra sem dedos, dedos longos e palidos."""
    P = Part(); w = W('hand_r'); s = HS; k0 = .90
    pt = lambda d, t, p: GRIP + (WR + (HD * d + HT * t + HP * p) * s - GRIP) * k0
    sec = lambda d, ht, hp_, cp, ct=0: [pt(d, ct + x * ht, cp + y * hp_) for x, y in ((1, 0), (.62, 1), (-.62, 1), (-1, 0), (-.62, -1), (.62, -1))]
    P.loft([sec(-.020, .025, .021, 0), sec(.020, .034, .023, 0), sec(.094, .045, .016, -.004)], w, VC, lambda i, j: LEATHER_D if i < 1 else LEATHER, shade=[.8, 1, 1.05], cap1=True)
    for k in range(4):
        t = .0345 - k * .0230; L = [1.10, 1.20, 1.14, .98][k]; r = .0100
        path = [(.086, -.008), (.086 + .034 * L, .012), (.076 + .018 * L, .052)]; rings = []
        for i, (d, p) in enumerate(path):
            a = path[min(i + 1, 2)]; b = path[max(i - 1, 0)]; tx, ty = a[0] - b[0], a[1] - b[1]; m = math.hypot(tx, ty)
            nx, ny = -ty / m, tx / m; h = [.0115, .0125, .0065][i]; rr = [r, r * 1.05, r * .62][i]
            rings.append([pt(d + nx * h * y, t + rr * x, p + ny * h * y) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        P.loft(rings, w, SK, g(.95), shade=[.62, 1.08, .88])
    P.tube([pt(.026, .034, .010), pt(.060, .056, .034), pt(.108, .026, .064)], [.0145 * s, .0140 * s, .007 * s], 5, w, SK, g(.96), hint=HP, cap1=True, shade=[.7, 1.06, .95])
    return P

def arm():
    P = Part(); a, b = SH, EL; d1 = (EL - SH); d2 = (WR - EL); sh = 'shoulder_r'; ua = 'upper_arm_r'; fa = 'forearm_r'
    m = (d1.normalized() + d2.normalized()).normalized()
    def rg(c, ax, rx, ry): u, v = frame(ax, V((0, 1, 0))); return ring(c, u, v, rx, ry, 8, phase=math.pi / 8)
    P.loft([rg(a - d1 * .06, d1, .050, .054), rg(a + d1 * .30, d1, .056, .060), rg(a + d1 * .74, d1, .046, .049),
            rg(b + m * -.012 + V((0, -.004, 0)), m, .041, .045), rg(b + d2 * .16, d2, .045, .047)],
           [W(**{sh: .5, ua: .5}), W(ua), W(ua), W(**{ua: .5, fa: .5}), W(fa)], SE, g(.62), shade=[.7, 1, .9, .84, .75], smooth=True)
    # antebraco enfaixado: faixas negras em espiral
    ts = [.10, .20, .34, .35, .50, .51, .66, .67, .82, .83, 1.0, 1.05]; rr = [.043, .053, .053, .049, .049, .045, .045, .041, .041, .037, .037, .027]
    P.loft([[p + d2.normalized() * (.010 * math.sin(2 * math.pi * j / 8 + 1) if 1 < i < 10 else 0) for j, p in enumerate(rg(b + d2 * t, d2, r, r * 1.04))] for i, (t, r) in enumerate(zip(ts, rr))],
           W(fa), VC, lambda i, j: (LEATHER_D, LEATHER_L, LEATHER_D, CLO, LEATHER_D, LEATHER, LEATHER_D, CLO, LEATHER_D, LEATHER, LEATHER_D)[i], shade=[.6, 1.05, .8, 1.05, .8, 1.05, .8, 1.05, .8, 1.05, .9, .6], smooth=True)
    return P

def pelvis():
    P = Part(); X, Y = V((1, 0, 0)), V((0, 1, 0))
    def w(p, i, j):
        t = [0, .12, .25, .2][i] * min(1, abs(p.x) / .08); s = 'thigh_r' if p.x > 0 else 'thigh_l'
        return wmix(W('hips'), W(s), t)
    P.loft([ring(V((0, y, z)), X, Y, rx, ry, 8, 2.3, math.pi / 8) for z, y, rx, ry in
            ((1.06, 0, .112, .086), (.945, .002, .130, .088), (.88, .006, .112, .074), (.845, .006, .05, .042))],
           w, SE, g(.58), shade=[.8, .85, .7, .55], cap1=True, smooth=True)
    return P

def leg():
    P = Part(); th, sh, ft = 'thigh_r', 'shin_r', 'foot_r'; h, k, a, toe = J[th][1], J[sh][1], J[ft][1], J[ft][2]
    X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1)); o = math.pi / 8
    R = lambda c, rx, ry, pw=2.2: ring(c, X, Y, rx, ry, 8, pw, o)
    at = lambda t: h.lerp(k, t); bt = lambda t: k.lerp(a, t)
    P.loft([R(at(.02) + V((-.010, -.004, 0)), .072, .082), R(at(.30) + V((-.004, .002, 0)), .074, .086), R(at(.84) + Y * .004, .053, .059),
            R(k + Y * .006, .047, .052), R(bt(.10), .049, .051)],
           [W(hips=.45, thigh_r=.55), W(th), W(thigh_r=.85, shin_r=.15), W(thigh_r=.5, shin_r=.5), W(sh)], SE, g(.62), shade=[.65, 1.0, .95, .85, .75], smooth=True)
    # bota alta e fina, cano em ponta sobre o joelho
    cuff = R(bt(.07) - Y * .002, .060, .064); cuff = [p + Z * (.075 if p.y > .05 + k.y - .02 and abs(p.x - k.x) < .035 else 0) for p in cuff]
    P.loft([R(bt(.06), .046, .050), cuff, R(bt(.14) - Y * .002, .059, .064), R(bt(.36) + Y * -.016, .058, .066), R(bt(.66) + Y * -.010, .045, .053), R(bt(.88) + Y * -.002, .038, .046), R(bt(1.0) + Y * .004 - Z * .02, .042, .054)],
           [W(sh)] * 6 + [W(shin_r=.45, foot_r=.55)], VC, lambda i, j: (LEATHER_D, GOLD_D, LEATHER, LEATHER, LEATHER_D, LEATHER)[i], shade=[.5, 1.2, 1.05, 1, .9, .85, .85], smooth=True)
    # tiras no tornozelo e no cano
    for t, r1, r2 in ((.52, .056, .064), (.86, .042, .050)):
        c = bt(t) + Y * (-.013 if t < .8 else -.003); P.loft([R(c + Z * .016, r1 - .004, r2 - .004), R(c + Z * .006, r1, r2), R(c - Z * .014, r1 - .003, r2 - .003)], W(sh), VC, LEATHER_L, shade=[.8, 1.05, .8])
    # pe: fino, em ponta, salto baixo
    cx = lambda y: lerp(a.x, toe.x, (y - a.y) / (toe.y - a.y))
    def sec(y, hw, top, z0=.0, r=.55): x = cx(y); return [V((x + p * hw, y, z)) for p, z in ((-.85, z0), (.85, z0), (1.0, lerp(z0, top, .35)), (r, top), (-r, top), (-1.0, lerp(z0, top, .35)))]
    S = [sec(-.082, .032, .110, .0), sec(-.020, .038, .125, .010), sec(.055, .045, .092, .012), sec(.125, .046, .058, .000), sec(.198, .011, .030, .010, .3)]
    P.loft(S, lambda p, i, j: W(ft), VC, lambda i, j: SOLE if j == 0 else LEATHER_L if i == 3 else LEATHER, shade=[.8, .9, 1, 1.05, 1.15], cap0=True, cap1=True, capcol=LEATHER)
    return P

def build():
    P = Part(); P.add(head()); P.add(neck()); P.add(pelvis())
    side = Part(); side.add(hand()); side.add(arm()); side.add(leg())
    return P.add(side.both())
