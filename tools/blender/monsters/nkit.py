"""Peças do "pesadelo lúcido" (docs/ART2.md): mãos, máscaras, halos, correntes, rachaduras de ouro, velas, panos."""
from mlib import *
# paleta rígida: carvão, osso, ouro velho, sangue
K0, K1, K2 = '#252528', '#434347', '#85807e'
BO0, BO1, BO2 = '#6e6055', '#cdbfa9', '#fff4e0'
AU0, AU1, AU2 = '#5c3d12', '#c8922f', '#ffe6a6'
RE0, RE1, RE2 = '#3c070d', '#a5101c', '#e03234'
GL0, GL1, GL2 = '#c26a0c', '#ffb733', '#fff3cc'      # brilho de ouro
BL0, BL1, BL2 = '#8f0410', '#ff1e22', '#ff8a6a'      # brilho de sangue
VOID = '#0b0708'
def n3(p, f): return noise.noise(p * f)
coal = lambda p, u, n: mix(mix(K0, K1, .5 + .4 * n.z + .5 * n3(p, 3)), K2, .30 * clamp(n.z - .2))
cloth = lambda p, u, n: mix(mix('#1f1f23', K1, .4 + .5 * n.z + .5 * n3(p, 4)), RE0, .08)
red = lambda p, u, n: mix(mix(RE0, RE1, .65 + .4 * n.z + .4 * n3(p, 4)), RE2, .25 * clamp(n.z))
gold = lambda p, u, n: mix(mix(AU0, AU1, .75 + .35 * n.z + .3 * n3(p, 7)), AU2, .55 * clamp(n.z + .25))
porc = lambda p, u, n: mix(mix(BO0, BO1, .85 + .25 * n.z), BO2, .45 + .45 * n.z)
gglow = lambda p, u, n: ramp(u, (0, GL2), (.5, GL1), (1, GL0))
bglow = lambda p, u, n: ramp(u, (0, BL2), (.4, BL1), (1, BL0))
def flesh(d=0., tip='#8e2a26'):
    """pele pálida de cadáver-santo: articulações avermelhadas; d escurece para o carvão."""
    def f(p, u, n): c = mix(mix(BO0, BO1, .7 + .35 * n.z + .3 * n3(p, 5)), BO2, .35 * clamp(n.z + .3)); c = mix(c, tip, .30 * max(math.exp(-((u - .42) / .07) ** 2), math.exp(-((u - .74) / .06) ** 2)) + .45 * sm((u - .86) / .14)); return mix(c, K0, d)
    return f
def frame(o, fwd, up):
    """f(x,y,z): x = direita (+X quando fwd=-Y), y = up, z = fwd."""
    o = V(o); u = V(up).normalized(); z = V(fwd); z = (z - u * z.dot(u)).normalized(); x = u.cross(z)
    g = lambda a=0, b=0, c=0: o + x * a + u * b + z * c
    g.x, g.y, g.z, g.o = x, u, z, o; return g
def hand(m, o, fdir, palm, s, w, th=1, curl=(.15, .25), spread=.13, sides=4, lod=1, col=None, wf=None, nail=None, fl=1., thumb=(.75, .25), fingers=(0, 1, 2, 3), curls=None):
    """mão alongada. o = punho, fdir = direção dos dedos, palm = para onde a palma olha, s = tamanho, th = lado do polegar (±1 em x)."""
    f = frame(o, palm, fdir); col = col or flesh(); wf = wf or w; pc = lambda p, u, n: col(p, .2, n)
    m.hull([f(x * s, y * s, z * s) for x, y, z in ((-.085, -.03, -.05), (.085, -.03, -.05), (-.075, -.03, .045), (.075, -.03, .045), (-.175, .36, -.045), (.175, .38, -.045), (-.165, .35, .04), (.165, .37, .04), (.0, .42, -.06), (th * .20, .16, .03), (0, .18, .07))], w, pc, dissolve=16)
    L = (.40, .50, .54, .47); wfs = wf
    for i in fingers:
        wf = wfs[i] if isinstance(wfs, (list, tuple)) else wfs
        k = i if th < 0 else 3 - i; x0 = (-.135, -.045, .045, .135)[k] if th < 0 else (-.135, -.045, .045, .135)[k]; ln = L[(3 - i) if False else i] * s * fl; a0 = (x0 / .135) * spread; c1, c2 = (curls or {}).get(i, curl); r = s * (.043 if i else .036)
        d1 = f.y * math.cos(c1) + f.z * math.sin(c1) + f.x * a0; d1.normalize(); d2 = f.y * math.cos(c1 + c2) + f.z * math.sin(c1 + c2) + f.x * a0 * .7; d2.normalize(); d3 = f.y * math.cos(c1 + c2 * 1.7) + f.z * math.sin(c1 + c2 * 1.7) + f.x * a0 * .5; d3.normalize()
        b = f(x0 * s, .35 * s, 0); p1 = b + d1 * ln * .48; p2 = p1 + d2 * ln * .32; p3 = p2 + d3 * ln * .30
        if lod: m.loft([(b, r, r * 1.05), (p1, r * 1.12, r * 1.12), (p2, r * .82, r * .82), (p3, 0, 0)], wf, col, sides=sides, up=-f.z, cap0=False)
        else: m.loft([(b, r * 1.15, r * 1.15), (p1.lerp(p2, .25), r * 1.05, r * 1.05), (p3, 0, 0)], wf, col, sides=3, up=-f.z, cap0=False)
        if nail: m.spike(p2.lerp(p3, .35) - d3 * 0, d3, ln * .34, r * .62, r * .55, wf, nail, mat='mat_metal', side=f.x)
    if thumb:
        wf = wfs[4] if isinstance(wfs, (list, tuple)) else wfs; t1, t2 = thumb; r = s * .048; d1 = (f.x * th * math.sin(t1) + f.y * math.cos(t1) + f.z * t2).normalized(); d2 = (f.x * th * math.sin(t1 * .45) + f.y * math.cos(t1 * .45) + f.z * t2 * 1.5).normalized(); b = f(th * .13 * s, .10 * s, .01 * s); p1 = b + d1 * .24 * s; p2 = p1 + d2 * .22 * s * fl
        m.loft([(b, r * 1.2, r * 1.2), (p1, r, r), (p2, 0, 0)], wf, col, sides=sides if lod else 3, up=-f.z, cap0=False)
        if nail: m.spike(p1.lerp(p2, .55), d2, .10 * s, r * .55, r * .5, wf, nail, mat='mat_metal', side=f.x)
def ring(m, o, axis, r, tr, w, col, n=20, sides=3, mat='mat_metal', up=(0, 0, 1), arc=(0, 360), wob=0., ty=None, start=0.):
    """aro (toro facetado) em torno de axis; arc em graus a partir de up; ty = meia-largura ao longo do eixo."""
    f = frame(o, axis, up); full = abs(arc[1] - arc[0]) >= 360; k = n if full else n + 1; vs, us, fs = [], [], []; ty = ty or tr
    for i in range(k):
        a = math.radians(lerp(arc[0], arc[1], i / n)); e = (0 if full else clamp(min(i, n - i) / 1.5 + .15)); q = 1 if full else e; d = f.x * math.sin(a) + f.y * math.cos(a); rr = r * (1 + wob * math.sin(i * 2.4))
        for j in range(sides): b = 2 * math.pi * j / sides + start; vs.append(f.o + d * (rr + math.cos(b) * tr * q) + f.z * math.sin(b) * ty * q); us.append(j / sides)
    for i in range(n):
        for j in range(sides): a, b = i * sides, ((i + 1) % k) * sides; j2 = (j + 1) % sides; fs.append((a + j, b + j, b + j2, a + j2))
    m.add(vs, fs, w, col, mat, us=us)
def rays(m, o, axis, r, w, col, n, L, wd, mat='mat_metal', up=(0, 0, 1), arc=(0, 360), alt=None, th=.3, off=0., inner=0., skip=()):
    """lâminas/raios saindo de um aro. alt = comprimentos alternados. inner = quanto entram para dentro."""
    f = frame(o, axis, up)
    for i in range(n):
        if i in skip: continue
        a = math.radians(lerp(arc[0], arc[1], (i + off) / (n if abs(arc[1] - arc[0]) >= 360 else max(1, n - 1)))); d = f.x * math.sin(a) + f.y * math.cos(a); l = L * (alt[i % len(alt)] if alt else 1); b = f.o + d * r; s = f.z.cross(d)
        P = [b + s * wd * .45, b + f.z * wd * th, b - s * wd * .45, b - f.z * wd * th]; md = b + d * l * .22; Q = [md + s * wd, md + f.z * wd * th * 1.2, md - s * wd, md - f.z * wd * th * 1.2]
        if not inner: m.add(P + Q + [b + d * l], [(j, (j + 1) % 4, 4 + (j + 1) % 4, 4 + j) for j in range(4)] + [(4 + j, 4 + (j + 1) % 4, 8) for j in range(4)], w, col, mat, us=[0] * 4 + [.25] * 4 + [1]); continue
        m.add(P + Q + [b + d * l, b - d * inner], [(j, (j + 1) % 4, 4 + (j + 1) % 4, 4 + j) for j in range(4)] + [(4 + j, 4 + (j + 1) % 4, 8) for j in range(4)] + [((j + 1) % 4, j, 9) for j in range(4)], w, col, mat, us=[0] * 4 + [.25] * 4 + [1, 0])
def mask(m, o, fwd, up, w_, h, d, bone, col=porc, nu=8, nv=8, nose=.20, brow=.16, chin=.22, mouth=0., back=VOID, lids=0.):
    """rosto liso de porcelana (casca frontal). devolve a função f(x,y,z) do referencial."""
    f = frame(o, fwd, up); vs, us = [], []; fs = []
    G = lambda x, s: math.exp(-(x / s) ** 2)
    def P(u, v):
        pr = math.sqrt(max(0, 1 - abs(v) ** 2.3)); pr *= 1 - chin * max(0, -v) ** 1.3; x = math.sin(u * math.pi / 2) * pr; z = math.cos(u * math.pi / 2) ** .8 * math.sqrt(max(0, 1 - (v * .98) ** 2)) ** .8
        z += nose * G(x, .13) * (clamp((.22 - v) / .5) if v > -.28 else clamp((v + .42) / .14) * .9) * (v < .22); z -= brow * G(abs(x) - .40, .20) * G(v - .10, .13); z += .07 * G(v - .30, .08) * G(x, .55); z += (.05 + mouth) * G(x, .16) * G(v + .50, .06) + lids * G(abs(x) - .40, .15) * G(v - .08, .05)
        return f(x * w_, v * h, z * d)
    for j in range(nv + 1):
        for i in range(nu + 1): vs.append(P(-1 + 2 * i / nu, -1 + 2 * j / nv)); us.append(j / nv)
    fs = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]
    fs = [tuple(dict.fromkeys(q)) for q in fs]
    e = len(vs); rim = [j * (nu + 1) for j in range(nv + 1)] + [j * (nu + 1) + nu for j in range(nv - 1, 0, -1)]
    vs.append(f(0, 0, -.12 * d)); us.append(.5); fs += [(rim[i], rim[(i + 1) % len(rim)], e) for i in range(len(rim))]
    # funde polos coincidentes
    keep = {}; mp = []
    for i, p in enumerate(vs): k = tuple(round(c, 4) for c in p); mp.append(keep.setdefault(k, i))
    out = []; cl = []
    for k, q in enumerate(fs):
        q = tuple(dict.fromkeys(mp[i] for i in q))
        if len(q) < 3: continue
        c_ = back if k >= nu * nv else None
        # triangula já aqui, espelhado: a projeção de olhos/rachaduras vê a mesma superfície que o jogo
        if len(q) == 4: ts = ((q[0], q[1], q[2]), (q[0], q[2], q[3])) if k % nu < nu / 2 else ((q[0], q[1], q[3]), (q[1], q[2], q[3]))
        else: ts = (q,)
        for t in ts: out.append(t); cl.append(c_)
    m.add(vs, out, bone, col, us=us, cols=cl); f.P = P; return f
def crack(m, f, pts, r, w, dirn=None, col=None, mat='mat_glow', dist=3., off=0.):
    """linha de ouro (kintsugi) projetada na malha. pts 2D no referencial f."""
    P = [m.proj(f(x, y, dist), -f.z, off) for x, y in pts]; P = [p for i, p in enumerate(P) if i == 0 or (p - P[i - 1]).length < 4 * (V((*pts[i], 0)) - V((*pts[i - 1], 0))).length + .02]; n = len(P); vs, fs, us = [], [], []
    for i, p in enumerate(P):
        t = (P[min(n - 1, i + 1)] - P[max(0, i - 1)]).normalized(); s = t.cross(f.z).normalized(); k = r * (1 - .85 * i / (n - 1)) if i else r * .6; vs += [p + s * k, p + f.z * k * .8, p - s * k]; us += [i / (n - 1)] * 3
    for i in range(n - 1): a = i * 3; fs += [(a, a + 3, a + 4, a + 1), (a + 1, a + 4, a + 5, a + 2)]
    fs = [q if (vs[q[1]] - vs[q[0]]).cross(vs[q[2]] - vs[q[0]]).dot(f.z) > 0 else tuple(reversed(q)) for q in fs]; m.add(vs, fs, w, col or gglow, mat + '!', us=us)   # '!' = tira aberta, orientação já certa
def slit(m, f, x, y, w_, h, w, col=VOID, mat='mat_vc', off=.003, dist=3., tilt=0., shape=None):
    """fresta/olho fechado projetado na superfície (4 tris)."""
    c, s_ = math.cos(tilt), math.sin(tilt); q = [(-1, .1), (-.45, 1), (.45, .9), (1, 0), (.4, -.8), (-.45, -.8)] if not shape else shape; q = q if x >= 0 else [(-a, b) for a, b in reversed(q)]
    P = [m.proj(f(x + a * w_ * c - b * h * s_, y + a * w_ * s_ + b * h * c, dist), -f.z, off) for a, b in q]; n = len(P); m.add(P, [tuple(reversed(range(n)))] if sum((P[i].cross(P[(i + 1) % n]) for i in range(n)), V()).dot(f.z) < 0 else [tuple(range(n))], w, col, mat + '!')
def chain(m, pts, r, w, col=gold, n=None, mat='mat_metal'):
    """corrente: elos alternados (losangos vazados sugeridos)."""
    L = sum((V(b) - V(a)).length for a, b in zip(pts, pts[1:])); n = n or max(2, round(L / (r * 2.6))); P = [V(p) for p in catmull(pts, n + 1)]
    for i in range(n):
        a, b = P[i], P[i + 1]; d = (b - a); l = d.length; d.normalize(); s = d.cross(V((0, 1, 0)) if abs(d.y) < .8 else V((1, 0, 0))).normalized(); s = s if i % 2 else d.cross(s); q = d.cross(s); c = (a + b) / 2
        m.add([c - d * l * .72, c + s * r, c + d * l * .72, c - s * r, c + q * r * .32, c - q * r * .32], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)], w, col, mat)
def candle(m, p, r, h, w, flame=1.):
    p = V(p); m.loft([(p, r * 1.25, r * 1.25), (p + V((0, 0, h)), r, r)], w, lambda q, u, n: mix(BO0, BO2, .35 + .6 * u), sides=5, cap0=False)
    if flame: q = p + V((0, 0, h * 1.02)); a = r * 1.1 * flame; m.hull([q + V((0, 0, 0)), q + V((a, 0, a * 1.3)), q + V((-a, 0, a * 1.3)), q + V((0, a, a * 1.3)), q + V((0, -a, a * 1.3)), q + V((0, 0, a * 4.2))], w, gglow, 'mat_glow', dissolve=0)
def strip(m, pts, wd, side, w, col=cloth, th=.012, tipw=0., tear=0.):
    """tira de pano pelas posições pts; larguras interpoladas até a ponta."""
    P = [V(p) for p in pts]; n = len(P); wd = wd if hasattr(wd, '__len__') else [lerp(wd, tipw, (i / (n - 1)) ** 1.6) for i in range(n)]
    m.loft([(p, wd[i], th) if i < n - 1 or wd[i] > 0 else (p, 0, 0) for i, p in enumerate(P)], w, col, sides=4, up=V(side).cross(P[-1] - P[0]), cap0=False)
def drape(m, top, bot, w, col, th=.02, trim=None):
    """painel de pano: duas polilinhas (topo e barra) -> faixa dupla; trim = cor da barra."""
    n = len(top); A = [V(p) for p in top]; B = [V(p) for p in bot]; M = [a.lerp(b, .5) for a, b in zip(A, B)]; nz = (A[-1] - A[0]).cross(B[0] - A[0]).normalized() * th; vs = A + M + B + [p + nz for p in A + M + B]; o = 3 * n; fs = []; cl = []
    for r in (0, n):
        for i in range(n - 1): fs += [(r + i, r + i + 1, r + n + i + 1, r + n + i), (o + r + i, o + r + n + i, o + r + n + i + 1, o + r + i + 1)]; cl += [None, None]
    for i in range(n - 1): fs.append((2 * n + i, 2 * n + i + 1, o + 2 * n + i + 1, o + 2 * n + i)); cl.append(trim)
    for i in (0, n - 1):
        for r in (0, n): q = (r + i, r + n + i, o + r + n + i, o + r + i); fs.append(q if i == 0 else tuple(reversed(q))); cl.append(trim)
    m.add(vs, fs, w, col, us=[0] * n + [.5] * n + [1] * n + [0] * n + [.5] * n + [1] * n, cols=cl)
def spire(m, p, d, h, r, w, col=coal, tip=gold, sides=4, seg=1):
    """pináculo gótico: corpo, colar dourado e agulha."""
    p = V(p); d = V(d).normalized(); m.loft([(p, r, r), (p + d * h * .38, r * .82, r * .82), (p + d * h * .40, r * 1.15, r * 1.15), (p + d * h * .46, r * .8, r * .8), (p + d * h * .88, r * .12, r * .12)], w, col, sides=sides, cap0=False); m.spike(p + d * h * .80, d, h * .22, r * .22, r * .22, w, tip, mat='mat_metal')
