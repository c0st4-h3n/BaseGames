"""Montaria, guardião da casa do Javali: javali do tamanho de uma carroça, com uma sela vazia que manda nele.
Um bicho usado: marcado a ferro, com lanças velhas que nunca saíram, uma presa quebrada e um olho cego.
Olha para -Y. Os ossos r{R,L}0..6 (rédeas de corrente) são movidos por corda física em web/inimigos/montaria.js."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *; from mats import *; from anima import *; from caretas import *
RG = np.random.default_rng(11); un = lambda v: np.array(v, float) / (np.linalg.norm(v) + 1e-9)

# ------------------------------------------------------------------ forma do corpo: y, topo, fundo, meia largura
TAB = np.array([(-1.24, 1.84, 1.02, .40), (-1.06, 1.99, .88, .52), (-.82, 2.15, .74, .64), (-.54, 2.24, .63, .715), (-.24, 2.14, .61, .71), (.08, 1.96, .67, .665), (.40, 1.83, .77, .60), (.72, 1.74, .85, .56), (1.0, 1.64, .89, .50), (1.22, 1.50, .98, .35), (1.34, 1.33, 1.12, .13)])
perfil = lambda y: [float(np.interp(y, TAB[:, 0], TAB[:, k])) for k in (1, 2, 3)]
def molda(p):
    """lombo afinado em crista na cernelha, barriga pesada embaixo"""
    t, b, _ = perfil(p[1]); k = (p[2] - (t + b) / 2) / ((t - b) / 2); g = .55 + .45 * float(sm(.5, -.35, p[1]))
    p = p.copy(); p[0] *= 1 - .40 * g * float(sm(.1, 1.05, k)) + .05 * float(sm(.1, -.6, k)); return p
def pele(y, a, off=0.):
    """ponto na pele; a = graus a partir do topo, + para a esquerda dele"""
    t, b, w = perfil(y); r = rad(a); return molda(V(math.sin(r) * w, y, (t + b) / 2 + math.cos(r) * (t - b) / 2)) + un(V(math.sin(r) * .9, 0, math.cos(r))) * off
OSSOS_Y = [(-1.0, 'neck'), (-.62, 'chest'), (-.02, 'chest'), (.40, 'lombo'), (.80, 'hips')]
def pesa(y):
    if y <= OSSOS_Y[0][0]: return {'neck': 1.}
    for (a, p), (b, q) in zip(OSSOS_Y, OSSOS_Y[1:]):
        if y <= b: k = (y - a) / (b - a); return {p: 1.} if p == q else {p: 1 - k, q: k}
    return {'hips': 1.}
def pesa_corpo(v):
    k = .6 * float(sm(-.5, -.15, v[1]) * sm(.42, .12, v[1]) * sm(1.85, 1.45, v[2])); return {'chest': 1 - k, 'costela': k} if k > .02 and v[1] < .12 else pesa(v[1])

# ------------------------------------------------------------------ cabeça: eixo reto da nuca ao focinho; s ao longo, h para cima
CA, CD = V(0, -.90, 1.54), un((0, -.868, -.497)); CF = V(0, CD[2], -CD[1])
TC = np.array([(0, .41, .45), (.20, .45, .45), (.42, .39, .39), (.62, .29, .29), (.85, .215, .22), (1.08, .178, .18), (1.22, .18, .172), (1.30, .215, .20), (1.345, .20, .185)])
cab = lambda s, x, h: CA + CD * s + CF * h + V(x, 0, 0)
def molda_cab(p):
    q = p - CA; s, h, x = q @ CD, q @ CF, p[0]; ry = float(np.interp(s, TC[:, 0], TC[:, 2])); ax = abs(x)
    if s > .45: h = max(h, -ry * (1 - .45 * float(sm(.45, .7, s)))); x *= 1 - .22 * float(sm(.1, 1, h / ry)) * float(sm(.45, .7, s) * sm(1.3, 1.15, s))
    h += .075 * math.exp(-((ax - .20) / .10) ** 2 - ((s - .34) / .13) ** 2) * (h > .1) - .05 * math.exp(-(ax / .12) ** 2 - ((s - .58) / .2) ** 2) * (h > .1)      # sobrancelha saltada, testa funda
    h += .03 * math.exp(-(ax / .1) ** 2 - ((s - .98) / .12) ** 2) * (h > 0); x *= 1 + .09 * math.exp(-((s - .25) / .14) ** 2) * float(sm(.1, -.25, h))
    return cab(s, x, h)
def cab_pele(s, a, off=0.): r = rad(a); rx, ry = [float(np.interp(s, TC[:, 0], TC[:, k])) for k in (1, 2)]; return molda_cab(cab(s, math.sin(r) * rx, math.cos(r) * ry)) + (V(math.sin(r), 0, 0) + CF * math.cos(r)) * off

# feridas: base das lanças (y, ângulo), direção do cabo, comprimento, quebrada
LAN = [(-.46, 26, (.30, .42, .95), 1.02, 0), (-.58, -34, (-.62, .30, .85), .62, 1), (.92, 20, (.22, .30, 1.), 1.0, 0), (1.00, -34, (-.55, .55, .80), .58, 1), (.86, 58, (.95, .45, .62), .66, 1), (-.34, -66, (-1., .38, .40), .74, 0)]
FER = [pele(y, a) for y, a, *_ in LAN]

# ------------------------------------------------------------------ pintura
def pelo(c, a, b, fl=(0, .86, -.5), f=30, al=4.2, seed=0, k=1.):
    """cerda grossa que corre na direção fl; tufos escuros por baixo"""
    fl = un(fl); t1 = un(np.cross(fl, (1, .1, 0))); t2 = np.cross(fl, t1); w = fbm(c.p * 3.1 + seed, 3)[:, None] * .22; p = c.p + w; q = lambda s, l, z: fbm(np.stack([p @ t1 * s, p @ t2 * s, p @ fl * l], -1) + 60 + z, 4, .6)
    n, m = q(f, al, seed), q(f * .33, al * .55, seed + 9); c.col(rgb(a), rgb(b), sm(.30, .80, n * .6 + m * .4)); r = q(f * 2.1, al * .8, seed + 20); c.H += (.016 * n + .02 * m) * k; c.dark(sm(.48, .34, m), .5 * k); c.dark(sm(.44, .30, n), .55 * k); c.mul(.62 + .76 * r); c.mul(1 + .55 * sm(.62, .8, n))
def lama(c, z0=.95, k=.8): c.over(rgb('#4a3a24') * (.35 + .9 * c.noise(17, 4, 3)[:, None]), sm(z0, z0 - .55, c.z + .35 * (c.noise(5, 3, 8) - .5)) * k)
def cicatriz(c, a, b, w=.014, k=1.):
    a, b = V(*a), V(*b); u = b - a; t = np.clip((c.p - a) @ u / (u @ u), 0, 1); d = np.linalg.norm(c.p - a - t[:, None] * u, axis=1) + .012 * (c.noise(28, 2, 5) - .5); w = w * (.35 + .65 * np.sin(np.pi * np.clip(t, .06, .94)))
    c.dark(sm(w * 3.2, w * 1.2, d), .65 * k); c.over(rgb('#b98a78'), sm(w * 1.25, w * .5, d) * .85 * k); c.H += .012 * sm(w * 1.4, 0, d) * k; return d
def ferida(c, p, r=.085):
    d = np.linalg.norm(c.p - p, axis=1) * (1 + .5 * (c.noise(16, 3, 2) - .5)); c.dark(sm(r * 2.6, r, d), .6); c.over(rgb('#581511') * (.5 + c.noise(30)[:, None]), sm(r * 1.25, r * .7, d)); c.over(rgb('#c06a50'), sm(.02, .0, np.abs(d - r * 1.15)) * .7)
    lado = np.where(np.abs(p[0]) > .02, np.sign(p[0]), 0); fora = c.x * lado > np.abs(p[0]) * .8; esc = (np.abs(c.y - p[1] - .05 * np.sin(c.z * 9)) < .035 + .02 * c.noise(9, 2)) & (c.z < p[2]) & fora; c.over(rgb('#3c0d0c'), esc * sm(p[2] - .75, p[2] - .1, c.z) * .8 * sm(.35, .55, c.noise((30, 30, 4), 3, 7)))
def brasao(c, y0, z0, e):
    """escudo com cabeça de javali, marcado a ferro: borda queimada, miolo de cicatriz clara e lisa"""
    u, v = -(c.y - y0) / e, (c.z - z0) / e; esc = poly_sd(u, v, [(-.5, .62), (.5, .62), (.52, .05), (.34, -.38), (0, -.66), (-.34, -.38), (-.52, .05)]); borda = np.abs(esc + .03) - .038
    bicho = np.minimum.reduce([poly_sd(u, v, [(.42, -.10), (.45, .07), (.20, .12), (.06, .24), (-.12, .22), (-.33, .10), (-.36, -.16), (-.20, -.36), (-.05, -.22), (.16, -.24), (.32, -.18)]), poly_sd(u, v, [(.05, .20), (-.02, .46), (-.16, .20)])]); presa = np.abs(np.hypot(u - .10, v - .02) - .17) - .032; presa = np.where((u > .12) & (v < .10) & (v > -.17), presa, 1.); olho = np.hypot(u - .03, v - .10) - .04
    d = np.minimum(borda, np.maximum(bicho, -np.minimum(presa, olho))); d = d + .05 * (c.noise(26, 3, 4) - .5) - .012; c.dark(sm(.17, .0, d), .72); c.over(rgb('#b0806c') * (.62 + .7 * c.noise(24, 3, 9)[:, None]), sm(.022, -.018, d)); c.H += .02 * sm(.03, -.02, d); c.over(rgb('#7a2418'), sm(.035, .0, np.abs(d)) * .55)
PEL = ('#211611', '#74492c')
def dobra(c, k=.24):
    """pele que só aparece quando a junta dobra: a oclusão da pose parada não pode deixá-la preta"""
    at = np.clip(c.ao, .02, 1) ** 1.2; c.mul(np.clip(np.maximum(at, k + .28 * c.ao) / at, 1, 22))
@painter
def couro(c):
    pelo(c, *PEL, seed=1); c.over(rgb('#86695a') * (.4 + .8 * c.noise(24)[:, None]), sm(.62, .8, c.noise(4, 4, 14)) * .18)
    k = c.x < 0                                                                      # costelas aparecendo e lanhos no flanco direito
    rib = np.sin((c.y * 1. + .25 * c.z) * 2 * math.pi / .135) * sm(.62, .40, np.abs(c.y - .12)) * sm(1.62, 1.4, c.z) * sm(.85, 1.02, c.z); c.H += .016 * rib; c.mul(1 + .30 * rib)
    for y, z in ((.62, 1.52), (.74, 1.46), (.87, 1.42)): cicatriz(c, pele(y, -62), pele(y - .32, -104), .02)
    cicatriz(c, pele(-.30, 40), pele(-.75, 78), .024); cicatriz(c, pele(-.95, 28), pele(-.62, 60), .018)
    for y0 in (.11, .36): d = np.abs(c.y - y0); c.over(rgb('#8a4a3c') * (.5 + c.noise(26)[:, None]), sm(.13, .055, d) * sm(1.75, 1.5, c.z) * .6 * sm(.35, .6, c.noise(9, 3, 6)))    # carne viva onde a cilha aperta
    for p in FER: ferida(c, p)
    lama(c, .98); c.dark(sm(.16, .02, 1 - np.abs(c.u - .5) * 2), .35); dobra(c)
@painter
def pernao(c, marca=0, z0=.72, seed=3):
    pelo(c, *PEL, fl=(0, .35, -.94), seed=seed)
    if marca: brasao(c, .86, 1.24, .56)
    lama(c, z0); c.over(rgb('#1a1512'), sm(.34, .16, c.z) * .5); dobra(c)
@painter
def cara(c):
    q = c.p - CA; s, h, ax = q @ CD, q @ CF, np.abs(c.x); pelo(c, *PEL, fl=(0, .87, .40), f=36, seed=5); ry = np.interp(s, TC[:, 0], TC[:, 2])
    c.over(rgb('#8a7a6c') * (.45 + .8 * c.noise(30, 4, 2)[:, None]), sm(.52, .95, s + .25 * (c.noise(7, 3) - .5)) * .75)                               # focinho grisalho
    c.over(rgb('#7a4f48') * (.5 + .8 * c.noise(22, 4, 4)[:, None]), sm(1.18, 1.27, s) * .9); c.H += .012 * np.sin(s * 2 * math.pi / .055) * sm(.75, .95, s) * sm(1.2, 1.1, s) * sm(.0, .5, h / ry)   # rugas do focinho
    for k in (-1, 1): d = np.hypot((c.x - k * .075) / .038, (h + .0) / .055); c.over(V(.012, .006, .006), sm(1.15, .75, d) * (s > 1.31)); c.mul(1 + .5 * sm(.3, .0, np.abs(d - 1.35)) * (s > 1.31))
    olho = np.hypot(s - .47, (h - .175) * 1.1); c.dark(sm(.17, .06, olho) * (ax > .15), .85); c.dark(sm(.05, .02, np.abs(ax - .30 + .35 * (s - .5))) * sm(.55, .7, s) * sm(1., .8, s) * (h < .1), .45)      # lágrima seca
    c.over(rgb('#2c0c0c') * (.5 + c.noise(20)[:, None]), sm(-.42, -.54, h / ry) * sm(.56, .66, s) * sm(1.2, 1.1, s))                                      # céu da boca
    cicatriz(c, cab_pele(.18, 62), cab_pele(.78, 34), .022); cicatriz(c, cab_pele(.82, -12), cab_pele(.98, -62), .016)
    for s0 in (.70, .985): c.over(rgb('#8a4a3c') * (.5 + c.noise(26)[:, None]), sm(.075, .035, np.abs(s - s0)) * .55)
    dobra(c)
@painter
def queixo(c): pelo(c, *PEL, fl=(0, .87, .2), seed=6); q = c.p - CA; s, h = q @ CD, q @ CF; c.over(rgb('#8a7a6c') * (.4 + .8 * c.noise(26)[:, None]), sm(.7, 1.1, s) * .6); c.over(rgb('#3a1012') * (.5 + c.noise(20)[:, None]), sm(.55, .85, c.n @ CF)); dobra(c, .16)
@painter
def presa(c, k=1.): a, b = rgb('#5a4630'), rgb('#d8c8a0'); c.col(a, b, sm(.12, .42, c.v + .12 * (c.noise(14) - .5))); c.mul(.62 + .7 * c.streak(26, 3.5, 3)); c.dark(sm(.55, .7, c.streak(40, 1.2, 3, 5)), .6); c.dark(sm(.10, .0, c.v), .7)
@painter
def quebrada(c): c.col(rgb('#4a3826'), rgb('#cbb88e'), c.noise(24)); c.mul(.7 + .6 * c.noise((60, 60, 8)))
@painter
def casco(c): c.col(rgb('#14100e'), rgb('#4a3d31'), c.streak(26, 3, 4, 2)); c.dark(sm(.5, .7, c.streak(50, 1, 3)), .6); c.mul(1 + .6 * sm(.04, 0, np.abs(c.z - .10)))
@painter
def cerda(c): c.col(rgb('#171110'), rgb('#8a6244'), sm(.05, 1., c.v) * (.5 + .7 * c.streak(30, 2, 3))); c.over(rgb('#b9a48a'), sm(.72, 1., c.v) * .55)
@painter
def orelha(c): pelo(c, *PEL, fl=(0, .1, -1), f=40, seed=8); c.over(rgb('#7a4038') * (.5 + c.noise(26)[:, None]), sm(.20, .08, np.abs(c.u - .5)) * sm(.95, .6, c.v) * .75); edge_wear(c, .02, .5)
@painter
def ouro(c, seed=0): PAINT['metal'](c, tint='#a8823a', rust=.42, rusttint='#2c2618', seed=seed, polish=.6, dents=1.4, drip=.8)
@painter
def selim(c, seed=0):
    PAINT['leather'](c, col='#5c231c', seed=seed); c.dark(sm(.55, .75, c.noise(6, 4, seed + 3)), .5); d = np.minimum(np.minimum(c.u * c.w, (1 - c.u) * c.w), np.minimum(c.v * c.h, (1 - c.v) * c.h)); t = np.abs(d - .035); g = sm(.018, .008, t); c.over(rgb('#a8823a') * (.35 + 1.1 * c.noise(30, 3, 7)[:, None]), g * sm(.3, .5, c.noise(8, 3, 9))); c.H += .008 * g
    c.over(rgb('#b59a74') * (.4 + .8 * c.noise(26)[:, None]), sm(.64, .74, c.noise(9, 4, 21)) * .8); dobra(c, 0.2)  # estofo saindo dos rasgos
@painter
def manta(c):
    PAINT['cloth'](c, col='#4c2438', col2='#1a0c14', folds=0, seed=4); w = np.minimum(c.u, 1 - c.u) * c.w; b = sm(.11, .10, np.abs(w - .16) * 1.6); m = (np.abs(((c.t / .16) % 1) - .5) * .16 + np.abs(w - .16) * .9 < .062); c.over(rgb('#a07a34') * (.3 + 1.1 * c.noise(34, 3, 3)[:, None]), (np.abs(np.abs(w - .16) - .10) < .014) * .85 + m * .7 * (np.abs(w - .16) < .085)); c.over(rgb('#4a3d2c') * (.4 + c.noise(18)[:, None]), sm(.55, .72, c.noise(5, 4, 12)) * .7); c.dark(sm(.06, 0, w) * c.noise(22), .9); dobra(c, 0.22)
@painter
def tira(c, seed=0): PAINT['leather'](c, col='#2e1d16', seed=seed); d = np.minimum(c.u, 1 - c.u) * c.w; c.over(rgb('#a8823a') * (.4 + c.noise(30)[:, None]), (np.hypot(((c.t / .13) % 1 - .5) * .13, (c.u - .5) * c.w) < .020) * .95); dobra(c, 0.16)

# ------------------------------------------------------------------ peças
def tubo(name, pts, r, n=4, nrm=None, fecha=False, bone='root', paint='metal', raios=None, **kw):
    """tubo por pontos no plano de normal nrm; fecha = anel"""
    P = [V(*p) for p in pts]; m = len(P); N = un(nrm); vs = []
    for i in range(m):
        t = un(P[(i + 1) % m] - P[i - 1]) if fecha or 0 < i < m - 1 else un(P[min(i + 1, m - 1)] - P[max(i - 1, 0)]); o = un(np.cross(N, t)); rr = raios[i] if raios else r; vs += [P[i] + rr * (o * math.cos(2 * math.pi * (j + .5) / n) + N * math.sin(2 * math.pi * (j + .5) / n)) for j in range(n)]
    F, U = [], []; k = m if fecha else m - 1
    for i in range(k):
        for j in range(n): F.append([i * n + j, i * n + (j + 1) % n, ((i + 1) % m) * n + (j + 1) % n, ((i + 1) % m) * n + j]); U.append([(j / n, i / k), ((j + 1) / n, i / k), ((j + 1) / n, (i + 1) / k), (j / n, (i + 1) / k)])
    vs = np.array(vs); f = F[0]; nn = np.cross(vs[f[1]] - vs[f[0]], vs[f[2]] - vs[f[0]])
    if nn @ (vs[f].mean(0) - (P[0] + P[1]) / 2) < 0: F = [f[::-1] for f in F]; U = [u[::-1] for u in U]
    comp = sum(np.linalg.norm(P[(i + 1) % m] - P[i]) for i in range(k)); return Part(name, vs, F, U, (2 * math.pi * r, comp), [_b(bone)] * len(vs), paint, **kw)
_b = lambda b: {b: 1.} if isinstance(b, str) else b
def igual(p, de): p.share = de; p.dup = [True] * len(p.f); return p                   # reaproveita a pintura de outra peça igual
def faixa(name, f, k, larg, paint='tira', bone=None, two=False, **kw):
    """tira de couro: f(i/k, lado -1..1) -> ponto"""
    p = grid(name, [[f(i / k, s) for s in (-1, 1)] for i in range(k + 1)], bone='root', paint=paint, size=None, two=two, **kw); p.bones = [bone(v) if callable(bone) else _b(bone) for v in p.v]; return p
def fora(p, c):
    """vira a peça para fora em relação ao centro c(face)"""
    s = sum(np.cross(p.v[f[1]] - p.v[f[0]], p.v[f[2]] - p.v[f[0]]) @ (p.v[f].mean(0) - c(p.v[f].mean(0))) for f in p.f)
    if s < 0: p.f = [f[::-1] for f in p.f]; p.uv = [u[::-1] for u in p.uv]
    return p
eixo_corpo = lambda m: V(0, m[1], sum(perfil(m[1])[:2]) / 2)
eixo_cab = lambda m: CA + CD * ((m - CA) @ CD)
FR = [((.30, -.36, 1.88), .10, .18), ((.47, -.41, 1.60), .235, .37), ((.50, -.45, 1.26), .235, .35), ((.445, -.50, .96), .180, .250), ((.39, -.545, .76), .132, .160), ((.365, -.565, .62), .122, .142), ((.36, -.55, .52), .100, .114), ((.36, -.50, .36), .084, .098), ((.36, -.47, .22), .090, .104), ((.36, -.475, .13), .100, .114)]
TR = [((.26, .72, 1.60), .10, .20), ((.40, .78, 1.42), .185, .37), ((.44, .77, 1.16), .205, .40), ((.41, .80, .94), .168, .30), ((.36, .93, .76), .115, .190), ((.335, 1.07, .62), .096, .136), ((.33, 1.115, .53), .096, .118), ((.33, 1.065, .37), .076, .090), ((.33, 1.0, .22), .086, .100), ((.33, .975, .13), .096, .110)]
def perna(nome, R, pai, a, b, c, junta, paint, **kw):
    def w(i):
        if i == 0: return {pai: 1.}
        if i == 1: return {pai: .55, a: .45}
        if i < junta: return {a: 1.}
        if i == junta: return {a: .55, b: .45}
        return {b: 1.} if i < len(R) - 1 else {b: .4, c: .6}
    return loft(nome, R, n=9, bone=[w(i) for i in range(len(R))], paint=paint, angle=60, **kw)
def unhas(lado, x, y, bone):
    P = []; k = -1 if lado == 'R' else 1
    for j in (-1, 1): P.append(loft(f'unha{bone}{j}', [((k * x + j * .052, y + .02, .185), .044, .076, (0, .35, 1)), ((k * x + j * .062, y - .03, .09), .062, .104, (0, .35, 1)), ((k * x + j * .070, y - .055, .0), .072, .135, (0, .0, 1))], n=6, bone=bone, paint='casco', res=.8, angle=40))
    for j in (-1, 1): P.append(loft(f'paleta{bone}{j}', [((k * x + j * .055, y + .075, .155), .022, .022), ((k * x + j * .062, y + .115, .085), 0, 0)], n=4, bone=bone, paint='casco', res=.7))
    return P

RED = {}                                                                          # nós das rédeas em repouso
def redea(k):
    p0, p1, p2, p3 = V(k * .285, 0, 0) + cab(.80, 0, -.20), V(k * .92, -1.35, .92), V(k * .98, -.55, 1.40), V(k * .24, -.22, 2.36); b = lambda t: p0 * (1 - t) ** 3 + 3 * p1 * t * (1 - t) ** 2 + 3 * p2 * t * t * (1 - t) + p3 * t ** 3
    q = np.array([b(t) for t in np.linspace(0, 1, 200)]); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]); return [V(*[np.interp(L[-1] * i / 7, L, q[:, j]) for j in range(3)]) for i in range(8)]
for _s, _k in (('R', -1), ('L', 1)): RED[_s] = redea(_k)
def elo(nome, a, b, giro, bone, r=.021, meia=.058):
    """elo comprido entre a e b"""
    d = un(b - a); x = un(np.cross(d, V(.3, .2, 1))); y = np.cross(d, x); N = x * math.cos(giro) + y * math.sin(giro); o = np.cross(N, d); L = np.linalg.norm(b - a); c = (a + b) / 2
    return tubo(nome, [c + d * L * u + o * meia * w for u, w in ((-.5, 0), (-.27, -1), (.27, -1), (.5, 0), (.27, 1), (-.27, 1))], r, 3, N, True, bone, 'metal', tint='#8a8272', rust=.5, rusttint='#7a4a2c', res=.55, angle=80, lv=1.35)

def parts():
    P = []
    # ---- tronco
    y = TAB[::-1]; an = [((0, 1.375, 1.27), 0, 0, (0, -1, .002))] + [((0, q[0], (q[1] + q[2]) / 2), q[3], (q[1] - q[2]) / 2, (0, -1, .002)) for q in y] + [((0, -1.26, 1.44), 0, 0, (0, -1, .002))]
    c = loft('tronco', an, n=16, front=(0, 0, 1), paint='couro', deform=molda, angle=62, res=1.0); c.bones = [pesa_corpo(v) for v in c.v]; P.append(c)
    # ---- pernas (a da frente reaproveita a pintura no outro lado; a de trás esquerda leva o brasão)
    f = perna('frente.L', FR, 'chest', 'arm.L', 'fore.L', 'hand.L', 5, 'pernao', res=.82); P += [f, igual(mirror(f, 'frente.R'), f)]
    for s, k in (('.L', 1), ('.R', -1)): R = [((k * a[0], a[1], a[2]), rx, ry) for a, rx, ry in TR]; P.append(perna('tras' + s, R, 'hips', 'thigh' + s, 'shin' + s, 'foot' + s, 6, 'pernao', marca=int(k > 0), seed=4 + k, res=1.05 if k > 0 else .85))
    for s in 'LR': u = unhas(s, .36, -.47, 'hand.' + s) + unhas(s, .33, .975, 'foot.' + s); P += u if s == 'L' else [igual(a, b) for a, b in zip(u, UN)]; UN = u
    # ---- cabeça
    an = [((0, *CA[1:]), 0, 0, -CD)] + [(tuple(CA + CD * s), rx, ry, -CD) for s, rx, ry in TC] + [(tuple(CA + CD * 1.352), 0, 0, -CD)]
    an = adensa(an, 4, 7); h = loft('cabeca', an, n=20, front=(0, 0, 1), paint='cara', deform=molda_cab, angle=58, res=1.75); h.bones = [{'snout': 1.} if (v - CA) @ CD > 1.15 else {'head': .5, 'snout': .5} if (v - CA) @ CD > 1.0 else {'head': 1.} if (v - CA) @ CD > .1 else {'head': .5, 'neck': .5} for v in h.v]; P.append(h)
    P.append(loft('queixo', [(tuple(cab(.18, 0, -.24)), 0, 0, -CD), (tuple(cab(.22, 0, -.27)), .29, .15, -CD), (tuple(cab(.50, 0, -.262)), .235, .125, -CD), (tuple(cab(.80, 0, -.215)), .158, .09, -CD), (tuple(cab(1.05, 0, -.178)), .122, .066, -CD), (tuple(cab(1.17, 0, -.165)), .10, .045, -CD), (tuple(cab(1.19, 0, -.16)), 0, 0, -CD)], n=10, bone='jaw', front=(0, 0, 1), paint='queixo', res=1.3, angle=60))
    # presas: a esquerda inteira e enorme; a direita quebrada, com um anel de ouro que alguém pôs para esconder
    TU = [((.115, -1.60, .925), .058), ((.215, -1.685, .925), .062), ((.315, -1.775, 1.01), .058), ((.375, -1.80, 1.17), .050), ((.385, -1.755, 1.34), .038), ((.350, -1.66, 1.49), .023), ((.295, -1.565, 1.585), 0)]
    P.append(loft('presa.L', [(a, r, r) for a, r in TU], n=7, bone='jaw', paint='presa', res=1.7, angle=70, lv=1.5))
    D = [((-a[0], a[1], a[2]), r, r) for a, r in TU[:4]]; P.append(loft('presa.R', D + [((-.383, -1.79, 1.235), .047, .040)], n=7, bone='jaw', paint='presa', res=1.7, angle=70, lv=1.4)); P.append(loft('lasca.R', [((-.383, -1.79, 1.234), .046, .039), ((-.368, -1.775, 1.262), .026, .016), ((-.350, -1.765, 1.315), 0, 0)], n=6, bone='jaw', paint='quebrada', res=1.4, lv=1.3))
    P.append(loft('anel_presa', [((-.350, -1.792, 1.075), .062, .062), ((-.366, -1.80, 1.115), .066, .066), ((-.374, -1.80, 1.155), .058, .058)], n=8, bone='jaw', paint='ouro', res=1.2, lv=1.4))
    for k, s in ((-1, '.R'), (1, '.L')):
        p = loft('canino' + s, [(tuple(cab(.90, k * .150, -.085)), .034, .038), (tuple(cab(.93, k * .225, -.055)), .036, .038), (tuple(cab(.93, k * .275, .02)), .026, .026), (tuple(cab(.89, k * .285, .095)), 0, 0)], n=6, bone='head', paint='presa', res=1.4, angle=70, lv=1.4); P.append(p)
        # olho: o esquerdo é uma brasa; o direito, cego e leitoso
        o = cab(.475, k * .272, .178); d = (k * .88, -.42, .26); cor = ('#ffb02a', '#7a1c04') if k > 0 else ('#a9b4b0', '#525a58'); P.append(eye('olho' + s, tuple(o), d, .058, 'olho' + s, cor, slit=.35 if k > 0 else 0, n=10, glow=1. if k > 0 else .35)); P.append(lid('palpebra' + s, tuple(o), d, .058, 'palp' + s, 'cara', tilt=-k * 26, cut=.12 if k > 0 else .30, lv=.6))
        # orelha: a direita rasgada
        e0 = cab_pele(.10, k * 40, -.03); e1, e2, e3 = e0 + V(k * .11, .03, .14), e0 + V(k * .20, .07, .27), e0 + V(k * (.25 if k > 0 else .20), .12, .43 if k > 0 else .32); P.append(loft('orelha' + s, [(tuple(e0), .05, .035), (tuple(e1), .125, .030), (tuple(e2), .10 if k > 0 else .075, .024), (tuple(e3), 0, 0)], n=7, bone='ear' + s, front=(k * .45, -1, 0), paint='orelha', res=1.3, angle=75, lv=.9))
    # ---- crina: cerdas duras da testa à cernelha e do fim da sela à garupa (quatro moldes de pintura)
    mol = []; n = 0
    def tufo(b, d, L, w, bone, vergar):
        nonlocal n; b, d = V(*b), un(d); lado = un(np.cross(d, V(0, 1, .2)));  q = b + d * L * .5 + V(0, vergar * .35, 0) * L; e = b + d * L + V(0, vergar, -.12) * L
        p = loft(f'tufo{n}', [(tuple(b - d * .05), w, w * .55), (tuple(q), w * .72, w * .4), (tuple(e), 0, 0)], n=3, bone=bone, front=(1, .3, 0), paint='cerda', res=1., angle=30, lv=1.0); (mol.append(p) if n < 4 else igual(p, mol[n % 4])); P.append(p); n += 1
    for i, yy in enumerate(np.linspace(-1.02, -.20, 10)):
        t = i / 9; L = .34 + .38 * math.sin(math.pi * min(1, .25 + t * .75)) ** .8; bone = {'neck': 1 - float(sm(-.85, -.6, yy)), 'crina1': 0}; bone = 'crina1' if yy < -.68 else 'crina2'
        for a in (-15, -5, 6, 16) if i % 2 else (-10, 1, 11): tufo(pele(yy + RG.uniform(-.03, .03), a + RG.uniform(-3, 3)), (a / 26, .42 + .25 * t + RG.uniform(-.12, .12), 1), L * RG.uniform(.82, 1.18), .062, bone, RG.uniform(.10, .34))
    for i, s in enumerate((.02, .16, .29)):
        for a in (-14, 0, 14): tufo(cab_pele(s, a + RG.uniform(-4, 4)), (a / 30, .30, 1), RG.uniform(.22, .32) * (1 - .25 * i), .044, 'head', .25)
    for yy in np.linspace(.80, 1.22, 5):
        for a in (-8, 7): tufo(pele(yy, a + RG.uniform(-5, 5)), (a / 20, .9, 1), RG.uniform(.22, .34), .05, 'crina3', .3)
    for k, s in ((-1, '.R'), (1, '.L')):                                             # barba dos cantos da mandíbula
        for j, (ss, hh) in enumerate(((.16, -.16), (.26, -.26), (.38, -.30))): tufo(cab(ss, k * (.40 - .05 * j), hh), (k * .55, .75, -.75), RG.uniform(.24, .32), .055, 'jaw' if j else 'head', .1)
    # rabo
    P.append(loft('rabo', [((0, 1.28, 1.50), .055, .05), ((0, 1.40, 1.34), .036, .036), ((.02, 1.44, 1.10), .026, .026), ((.03, 1.44, .98), .020, .020)], n=5, bone=['tail', 'tail', {'tail': .5, 'tail2': .5}, 'tail2'], paint='pernao', z0=0, res=.7)); P.append(loft('pincel', [((.03, 1.44, 1.0), .018, .018), ((.035, 1.45, .90), .050, .045), ((.05, 1.47, .70), 0, 0)], n=5, bone='tail2', paint='cerda', res=.8))
    # ---- manta, sela, arreios
    ys = np.linspace(-.24, .58, 7); an_ = np.linspace(-104, 104, 13); G = []
    for i, yy in enumerate(ys): G.append([pele(yy, a, .030) + (V(0, 0, 0) if abs(a) < 95 else V(np.sign(a) * .05, .0, -.05 - .16 * RG.random())) for a in an_])
    m = fora(grid('manta', G, paint='manta', two=True, res=.8, angle=60), eixo_corpo); m.bones = [({'chest': 1 - q, ('manta.L' if v[0] > 0 else 'manta.R'): q} if (q := .85 * float(sm(1.55, 1.05, v[2]))) > .02 and abs(v[0]) > .3 else pesa(v[1])) for v in m.v]; P.append(m)
    alt = lambda yy, a: .06 + (.16 * float(sm(.12, -.10, yy)) + .19 * float(sm(.30, .56, yy))) * float(sm(56, 8, abs(a)))
    ys = [-.13, -.06, .06, .22, .38, .50, .60]; an_ = [-78, -58, -36, -16, 0, 16, 36, 58, 78]
    P.append(fora(grid('assento', [[pele(yy + (.05 * abs(a) / 78 if yy < .1 else -.05 * abs(a) / 78), a, alt(yy, a)) for a in an_] for yy in ys], bone='sela', paint='selim', two=True, res=1.25, angle=50), eixo_corpo))
    arco = lambda w, h, ponta: [(-w, -.14), (-w * 1.02, .04), (-w * .80, h * .62), (-w * .42, h * .92), (0, h * (1 + ponta)), (w * .42, h * .92), (w * .80, h * .62), (w * 1.02, .04), (w, -.14), (w * .55, -.03), (0, .03), (-w * .55, -.03)]
    P.append(plate('arcao', arco(.33, .44, .30), .085, at=(0, -.13, 2.06), R=eul(14, 0, 0), bone='sela', paint='selim', seed=5, res=1.3, bevel=.06, angle=40)); P.append(plate('encosto', arco(.40, .62, .10), .085, at=(0, .58, 1.88), R=eul(-20, 0, 0), bone='sela', paint='selim', seed=9, res=1.3, bevel=.06, angle=40))
    for nm, w, h, pt, at, R in (('arcao', .33, .44, .30, (0, -.13, 2.06), eul(14, 0, 0)), ('encosto', .40, .62, .10, (0, .58, 1.88), eul(-20, 0, 0))): o = [V(x, 0, z) for x, z in arco(w, h, pt)[1:8]]; P.append(tubo('filete_' + nm, [R @ q + V(*at) for q in o], .036, 4, R @ V(0, 1, 0), False, 'sela', 'ouro', res=.9, lv=1.35))
    P.append(lathe('pomo', [(.022, -.05), (.03, .0), (.055, .03), (.058, .07), (.032, .105), (0, .115)], at=(0, -.27, 2.60), R=eul(14, 0, 0), n=8, bone='sela', paint='ouro', res=1.2, lv=1.4))
    for nm, y0, w in (('cilha1', .11, .052), ('cilha2', .36, .045)): P.append(fora(faixa(nm, lambda t, s, y0=y0, w=w: pele(y0 + s * w, 62 + t * 236, .044), 12, 0, bone=lambda v: pesa(v[1]), res=.8), eixo_corpo))
    P.append(fora(faixa('peitoral', lambda t, s: pele(-.16 - .74 * math.sin(math.pi * t) ** 1.3 + s * .05, 38 + t * 284, .040), 18, 0, bone=lambda v: pesa(v[1]), res=.9), eixo_corpo)); P.append(fora(faixa('retranca', lambda t, s: pele(.62 + t * .62, s * 6, .03), 6, 0, bone=lambda v: pesa(v[1]), res=.8), eixo_corpo))
    for j, t in enumerate((.20, .335, .665, .80)): q = pele(-.16 - .74 * math.sin(math.pi * t) ** 1.3, 38 + t * 284, .05); d = un(q - eixo_corpo(q)); P.append(lathe(f'medalha{j}', [(.085, 0), (.078, .022), (.05, .026), (.034, .045), (0, .052)], at=tuple(q), R=zto(d), n=9, bone=pesa(q[1]), paint='ouro', seed=j, res=1.2, lv=1.4))
    # cabresto de ouro e couro, argolas onde as correntes prendem
    for nm, s0, w in (('focinheira', .985, .034), ('testeira', .70, .030)): P.append(fora(faixa(nm, lambda t, s, s0=s0, w=w: cab_pele(s0 + s * w, -128 + t * 256, .014), 10, 0, bone='head', res=1.3, lv=1.1), eixo_cab))
    for k, s in ((-1, '.R'), (1, '.L')):
        P.append(fora(faixa('faceira' + s, lambda t, u, k=k: cab_pele(.12 + t * .86, k * (74 + 8 * t) + u * 4.5 / (1 - .35 * t), .012), 5, 0, bone='head', res=1.2, lv=1.1), eixo_cab)); o = RED[s[1]][0]; P.append(tubo('argola' + s, [o + (CD * math.cos(a) + CF * math.sin(a)) * .062 for a in np.linspace(0, 2 * math.pi, 8, endpoint=False)], .016, 4, (1, 0, 0), True, 'head', 'ouro', res=1., lv=1.4)); q = cab(.80, k * .235, -.115); P.append(lathe('cravo' + s, [(.05, -.02), (.05, .02), (.025, .038), (0, .042)], at=tuple(q), R=zto((k, 0, 0)), n=7, bone='head', paint='ouro', res=1., lv=1.4))
        # estribo: loro e estribo de ouro
        a, b = pele(.17, k * 74, .085), pele(.17, k * 96, .10) + V(k * .03, 0, -.22); P.append(faixa('loro' + s, lambda t, u, a=a, b=b: a * (1 - t) + b * t + V(0, u * .032, 0), 3, 0, bone='estribo' + s, two=True, res=.8)); P.append(tubo('estribo' + s, [b + V(0, x, z) for x, z in ((0, .03), (-.075, -.03), (-.105, -.14), (-.10, -.21), (.10, -.21), (.105, -.14), (.075, -.03))], .019, 4, (1, 0, 0), True, 'estribo' + s, 'ouro', res=1., lv=1.35))
    # ---- rédeas de corrente, grilhão velho na pata da frente esquerda
    e0 = None
    for s in 'RL':
        for i, (a, b) in enumerate(zip(RED[s], RED[s][1:])):
            m, d = (a + b) / 2, (b - a) * .08
            for j, (u, v) in enumerate(((a - d, m + d * .6), (m - d * .6, b + d))): q = elo(f'elo{s}{i}{j}', u, v, math.pi / 2 * j + .5, f'r{s}{i}'); P.append(q if e0 is None else igual(q, e0)); e0 = e0 or q
    P.append(tubo('grilhao', [V(.36 + .098 * math.sin(a), -.485 - .112 * math.cos(a), .30) for a in np.linspace(0, 2 * math.pi, 9, endpoint=False)], .03, 4, (0, 0, 1), True, 'fore.L', 'metal', tint='#544c46', rust=.8, res=.9))
    for j, (a, b) in enumerate(((V(.46, -.49, .30), V(.50, -.485, .17)), (V(.495, -.485, .19), V(.515, -.47, .05)))): P.append(igual(elo(f'gril{j}', a, b, 1.57 * j, f'gril{j}', .018, .045), e0))
    # ---- lanças velhas
    base = {}
    for j, (yy, a, d, L, q) in enumerate(LAN):
        b, d = FER[j], un(d); nm = f'lanca{j + 1}'; p0 = b - d * .30
        h = loft('haste' + nm, [(tuple(p0), .024, .024), (tuple(b + d * L * .5), .027, .027), (tuple(b + d * L), .025, .025), (tuple(b + d * (L + (.09 if q else .02)) + (V(.012, .01, 0) if q else 0)), 0, 0)], n=5, bone=nm, paint='wood', col='#5e4630', seed=j, res=.8, lv=1.15); P.append(h if q not in base else igual(h, base[q])); base.setdefault(q, h)
        if j in (0, 2): P.append(loft('ferro' + nm, [(tuple(p0 - d * .34), 0, 0), (tuple(p0 - d * .12), .055, .014), (tuple(p0 - d * .02), .034, .022), (tuple(p0 + d * .08), .030, .030)], n=6, bone=nm, paint='metal', tint='#77736a', rust=.6, res=.8))
        if j == 0: P.append(plate('flamula', [(0, 0), (.34, -.03), (.30, -.10), (.44, -.20), (.24, -.19), (0, -.16)], 0, at=tuple(b + d * L * .92), R=eul(0, 0, 80), bone='fita', paint='cloth', col='#6e2a26', folds=2, two=True, res=1., lv=1.1))
    # caretas: beiço levanta por cima das presas, couro do focinho dobra, testa pesa sobre os olhos
    for p in acha(P, 'palpebra*'): p.ao = .55
    ca = acha(P, 'cabeca'); eu_ = lambda v: ((v - CA) @ CD, (v - CA) @ CF)
    for k, s in ((-1, '.R'), (1, '.L')):
        campo(ca, 'nojo' + s, cab(.96, k * .17, -.10), (.10, .20, .16), CF * .062 + V(k * .020, 0, 0)); campo(ca, 'franze', cab(.40, k * .20, .30), (.13, .16, .16), CF * -.050 + CD * .045); campo(ca, 'sob_d' + s, cab(.42, k * .15, .32), (.10, .14, .14), CF * .055)
    campo(ca, 'ruga', cab(.86, 0, .18), (.24, .26, .26), lambda v: (CF * (.020 + .020 * math.sin(eu_(v)[0] * 44)) - CD * .030) if eu_(v)[1] > .04 else V(0, 0, 0))
    return P

# ------------------------------------------------------------------ ossos
def ossos():
    b = [('root', None, (0, 0, 0), (0, 0, .3)), ('hips', 'root', (0, .80, 1.40), (0, .42, 1.50)), ('lombo', 'hips', (0, .42, 1.50), (0, -.02, 1.52)), ('chest', 'lombo', (0, -.02, 1.52), (0, -.62, 1.60)), ('costela', 'chest', (0, 0, 1.36), (0, 0, 1.5)), ('neck', 'chest', (0, -.62, 1.60), (0, -.96, 1.52)), ('head', 'neck', (0, -.96, 1.52), tuple(cab(.8, 0, 0))), ('jaw', 'head', tuple(cab(.30, 0, -.20)), tuple(cab(1.1, 0, -.18))), ('snout', 'head', tuple(cab(1.02, 0, 0)), tuple(cab(1.3, 0, 0))), *[o for s, k in (('.R', -1), ('.L', 1)) for o in ossos_olho(s, cab(.475, k * .272, .178), (k * .88, -.42, .26))[:2]]]
    for k, s in ((-1, '.R'), (1, '.L')): e0 = cab_pele(.10, k * 40, -.03); b.append(('ear' + s, 'head', tuple(e0), tuple(e0 + V(k * .2, .07, .3))))
    b += [('tail', 'hips', (0, 1.29, 1.50), (.02, 1.44, 1.10)), ('tail2', 'tail', (.02, 1.44, 1.10), (.05, 1.47, .75))]
    for k, s in ((-1, '.R'), (1, '.L')):
        b += [('arm' + s, 'chest', (k * .36, -.42, 1.44), (k * .36, -.56, .62)), ('fore' + s, 'arm' + s, (k * .36, -.56, .62), (k * .36, -.47, .15)), ('hand' + s, 'fore' + s, (k * .36, -.47, .15), (k * .36, -.60, .0)), ('thigh' + s, 'hips', (k * .33, .78, 1.34), (k * .33, 1.12, .55)), ('shin' + s, 'thigh' + s, (k * .33, 1.12, .55), (k * .33, .975, .15)), ('foot' + s, 'shin' + s, (k * .33, .975, .15), (k * .33, .845, .0))]
    b += [('sela', 'chest', (0, .22, 1.90), (0, .22, 2.3)), ('crina1', 'neck', (0, -.80, 2.0), (0, -.7, 2.4)), ('crina2', 'chest', (0, -.42, 2.08), (0, -.3, 2.5)), ('crina3', 'hips', (0, 1.0, 1.66), (0, 1.1, 1.9))]
    for k, s in ((-1, '.R'), (1, '.L')): b += [('estribo' + s, 'sela', tuple(pele(.17, k * 74, .085)), tuple(pele(.17, k * 96, .10) + V(0, 0, -.4))), ('manta' + s, 'chest', tuple(pele(.26, k * 72, .03)), tuple(pele(.26, k * 100, .03)))]
    for j, (yy, a, d, L, q) in enumerate(LAN): b.append((f'lanca{j + 1}', 'chest' if yy < .3 else 'hips', tuple(FER[j]), tuple(FER[j] + un(d) * L)))
    q = FER[0] + un(LAN[0][2]) * LAN[0][3] * .92; b += [('fita', 'lanca1', tuple(q), tuple(q + V(.08, .4, -.1))), ('gril0', 'fore.L', (.46, -.49, .30), (.50, -.485, .18)), ('gril1', 'gril0', (.50, -.485, .18), (.515, -.47, .04))]
    for s in 'RL': b += [(f'r{s}{i}', 'root', tuple(RED[s][i]), tuple(RED[s][i + 1])) for i in range(7)] + [(f'r{s}7', 'root', tuple(RED[s][7]), tuple(RED[s][7] + V(0, 0, .1)))]
    return b
bones = ossos(); E = Esq(bones)

# ------------------------------------------------------------------ animação de quadrúpede
# Canais extras das poses: T gira o corpo todo em torno das patas de trás (empinar), F em torno das da frente (coice), C no meio (rodar, balançar), D na beira direita (tombar).
PIV = dict(T=V(0, 1.0, 0), F=V(0, -.5, 0), C=V(0, .25, 0), D=V(-.60, 0, 0))
PATAS = (('thigh.L', 'shin.L', 'foot.L', 0., (0, 1, 0)), ('arm.L', 'fore.L', 'hand.L', .75, (0, -1, 0)), ('thigh.R', 'shin.R', 'foot.R', .5, (0, 1, 0)), ('arm.R', 'fore.R', 'hand.R', .25, (0, -1, 0)))
APE = dict(q='hips', l='lombo', c='chest', n='neck', h='head', j='jaw', f='snout', s='sela', r='tail', r2='tail2', T='T', F='F', C='C', D='D')
def K(**k):
    """pose curta: q quadril, l lombo, c peito, n pescoço, h cabeça, j boca (graus), f focinho, o orelhas, r rabo, s sela, T F C D giros do corpo todo"""
    r = {}
    for a, v in k.items():
        v = (v, 0, 0) if np.isscalar(v) else v
        if a == 'o': r['ear.R'] = v; r['ear.L'] = (v[0], -v[1], -v[2])
        else: r[APE.get(a, a)] = v
    return r
def corpo(pose, raiz):
    """junta T, F, C, D num só giro da raiz"""
    pose = dict(pose); R, t = np.eye(3), V(0, 0, 0)
    for k in 'TFCD':
        q = rot3(pose.pop(k, (0, 0, 0))); R = q @ R; t = q @ (t - PIV[k]) + PIV[k]
    pose['root'] = R; return pose, tuple(t + V(*raiz))
Rz = lambda a: eul(0, 0, a)
def quatro(f, pes=None, desl=(), n=None, dur=None, arco=.34):
    """patas. pes = {'hand.R': [(t, (dx, dy, dz), ponta, presa ao corpo 0..1, giro)]}: no chão a pata fica parada no mundo; presa ao corpo, viaja com ele.
    desl = [(t0, t1, metros)]: o que o jogo anda para a frente no golpe (o mesmo do avanco), para a pata não escorregar. O corpo baixa sozinho quando a perna não alcança."""
    pes = pes or {}; anda_ = lambda t: sum(m * min(1, max(0, (t - a) / (b - a))) for a, b, m in desl)
    def pata(L, t, R, raiz):
        c = L[2]; rp = E.b[c][1]; ks = pes.get(c) or [(0, (0, 0, 0))]; ks = [(*k, 0, 0, 0)[:5] if len(k) < 5 else k for k in ks]; ks = [(k[0], k[1], k[2], k[3], k[4]) for k in ks]
        i = max(0, sum(1 for k in ks if k[0] <= t) - 1); a, b = ks[i], ks[min(i + 1, len(ks) - 1)]; x = 0 if a is b else min(1, max(0, (t - a[0]) / max(1e-6, b[0] - a[0]))); e = x * x * (3 - 2 * x)
        d = V(*a[1]) * (1 - e) + V(*b[1]) * e; tip, w, g = [a[k] * (1 - e) + b[k] * e for k in (2, 3, 4)]; mov = np.linalg.norm((V(*b[1]) - V(*a[1]))[:2]) + abs(b[4] - a[4]) * .012
        if mov > .02 and a[3] == b[3] == 0 and a[1][2] == b[1][2] == 0: d[2] += min(.20, mov * arco + .03) * math.sin(math.pi * x); tip += 26 * math.sin(math.pi * x)
        G = Rz(g); no = G @ (rp + d - PIV['C']) + PIV['C'] + V(0, anda_(t), 0); pr = R @ (rp + d) + V(*raiz); O0, O1 = G @ eul(tip, 0, 0), R @ eul(tip, 0, 0)
        if w <= 0: return no, O0, w
        q0, q1 = [Matrix(o.tolist()).to_quaternion() for o in (O0, O1)]; return no * (1 - w) + pr * w, np.array(q0.slerp(q1, min(1, w)).to_matrix()), w
    def cru(t): p, r = f(t); return corpo(p, r)
    D = dur or max([k[0] for v in pes.values() for k in v] + [1.]); n = n or max(12, int(D * 44)); baixa = np.zeros(n + 1)
    for i in range(n + 1):
        pose, raiz = cru(D * i / n); H, _ = E.fk(pose, raiz)
        for L in PATAS:
            al, _, w = pata(L, D * i / n, pose['root'], raiz); m = (np.linalg.norm(E.b[L[1]][1] - E.b[L[0]][1]) + np.linalg.norm(E.b[L[2]][1] - E.b[L[1]][1])) * .992; r = H[L[0]] - al
            if w < .02 and al[2] < .30: baixa[i] = max(baixa[i], r[2] - math.sqrt(max(.01, m * m - r[0] ** 2 - r[1] ** 2)))
    pad = lambda v, k: np.concatenate([[v[0]] * k, v, [v[-1]] * k]); v = pad(baixa, 2); v = np.max([v[j:j + n + 1] for j in range(5)], 0); v = pad(v, 2); baixa = np.mean([v[j:j + n + 1] for j in range(5)], 0)
    def h(t):
        pose, raiz = cru(t); u = min(n, max(0, t / D * n)); i = min(n - 1, int(u)); raiz = (raiz[0], raiz[1], raiz[2] - (baixa[i] + (baixa[i + 1] - baixa[i]) * (u - i))); R = pose['root']
        for L in PATAS:
            al, ori, w = pata(L, t, R, raiz); po = un(R @ V(*L[4])); junta = lambda k: (E.ik(pose, raiz, L[0], L[1], L[2], al, tuple(un(po + V(0, 0, k))), ori, polo0=L[4]), E.fk(pose, raiz)[0][L[1]][2])[1]
            z0 = junta(0)
            if L[4][1] > 0 and z0 < .09:            # jarrete que entraria no chão abre para cima só o necessário, sem passar do lado de lá da perna
                u = un(al - E.fk(pose, raiz)[0][L[0]]); pr = lambda k: un((po + V(0, 0, k)) - u * u.dot(po + V(0, 0, k))); ks = [k for k in np.arange(.15, 3.1, .15) if pr(k).dot(pr(0)) > .5]
                k = next((k for k in ks if junta(k) >= .09), ks[-1] if ks else 0.); junta(k if junta(k) > z0 else 0)
        return pose, raiz
    return cabeca_livre(h)
PCAB = (('snout', cab(1.34, 0, -.10)), ('jaw', cab(1.12, 0, -.235)), ('jaw', V(.37, -1.80, 1.10)), ('jaw', V(-.37, -1.80, 1.10)))
def cabeca_livre(f, folga=.045):
    """se o focinho for entrar no chão, o pescoço e a cabeça cedem para cima"""
    def h(t):
        p, r = f(t); p = dict(p)
        def baixo(q): P, Q = E.fk(q, r); return min((P[o] + Q[o] @ (x - E.b[o][1]))[2] for o, x in PCAB) - folga
        if E.fk(p, r)[1]['chest'][2, 2] < .6: return p, r
        z = baixo(p)
        for _ in range(6):
            if z >= -.002: break
            def com(g): q = dict(p); q['neck'] = eul(-g * .55, 0, 0) @ rot3(p.get('neck', (0, 0, 0))); q['head'] = eul(-g * .45, 0, 0) @ rot3(p.get('head', (0, 0, 0))); return q
            d = (baixo(com(2.)) - z) / 2.; p = com(min(14., -z / max(d, .004))); z = baixo(p)
        return p, r
    return h
def vira(dur, graus, corpo_, contato=.62):
    """roda no lugar para a esquerda sem arrastar as patas; graus por segundo no metadado w"""
    A = graus * dur * contato
    def f(t):
        fz = t / dur % 1; pose, raiz = corpo(*corpo_(fz)); pose = dict(pose)
        for L in PATAS:
            g = (fz + L[3]) % 1; rp = E.b[L[2]][1]
            if g < contato: a, z, tip = A * (.5 - g / contato), 0, 0
            else: x = (g - contato) / (1 - contato); a, z, tip = A * (-.5 + x * x * (3 - 2 * x)), .13 * math.sin(math.pi * x), 24 * math.sin(math.pi * x)
            E.ik(pose, raiz, L[0], L[1], L[2], Rz(a) @ (rp - PIV['C']) + PIV['C'] + V(0, 0, z), L[4], Rz(a) @ eul(tip, 0, 0))
        return pose, raiz
    return (dur, 1, f, dict(w=graus))
jan = lambda t, a, b, s=.12: float(sm(a, a + s, t) * sm(b, b - s, t))                # janela suave
B0 = (0, 0, -.05); PE = K(n=(5, 0, 0), h=(3, 0, 0))                                 # de pé: a cabeça já pesa
rz = lambda *a: (a[0], a[1], a[2] - .05)
def patas(**k): return {('hand.' if a[0] == 'f' else 'foot.') + a[1].upper(): v for a, v in k.items()}   # fr fl = frente; tr tl = trás

# ---- parado: respira fundo, troca o peso, espanta mosca, poupa a pata do grilhão
def idle_(t):
    d = 4.8; r = S(t * 2 / d); p = S(t / d); m = jan(t, 3.35, 3.95, .15); c = jan(t, 1.1, 2.4, .35)
    return K(q=(-1.2 * r, 1.6 * p, 1.2 * p), l=(1. * r, -.8 * p, 0), c=(1.6 * r, -1.2 * p - 1.5 * c, -1.5 * p), n=(9 + 2.6 * S(t * 2 / d, -.12) + 5 * c, 0, 7 * S(t / d, .1) - 6 * c), h=(4 + 2. * S(t * 2 / d, -.2), 15 * m * S(t * 5.4) + 3 * p, 6 * S(t / d, .02)), j=3 + 3 * S(t * 2 / d, .1), f=(5 * jan(t, .3, 1.) * S(t * 5) + 3 * r, 0, 0), o=(-10 - 26 * m + 6 * S(t * 3 / d), 0, 10 * m * S(t * 5.4)), r=(8, 0, 16 * S(t * 3 / d))), (.035 * p - .02 * c, 0, -.055 + .012 * r)
idle = (4.8, 1, quatro(idle_, patas(fl=[(0, (0, 0, 0)), (1.1, (0, 0, 0)), (1.42, (0, .03, .07), 24), (1.95, (0, .03, .06), 26), (2.35, (0, 0, 0)), (4.8, (0, 0, 0))]), dur=4.8))
# ---- passo manco, trote, galope, recuo, de lado, rodar
walk = anda(E, 1.24, 1.35, lambda f: corpo(K(q=(0, 2.4 * S(f), 4 * S(f)), l=(0, 0, -3 * S(f)), c=(1.6 * S(2 * f, .1), -2.8 * S(f, .25), -4.5 * S(f, .25)), n=(11 + 4.5 * S(2 * f, .30) + 4 * max(0, S(f, .52)), 0, 3 * S(f, .1)), h=(3 - 3 * S(2 * f, .42), 0, 3 * S(f)), j=3, r=(10, 0, 16 * S(f, .3)), o=(-8 + 5 * S(2 * f, .4), 0, 0)), (.045 * S(f, .02), 0, -.02 + .018 * S(2 * f, .15))), pernas=PATAS, contato=.66, altura=.15, ponta=24)
TROTE = tuple((*l[:3], f, l[4]) for l, f in zip(PATAS, (0., .52, .5, .02)))
corre = anda(E, .60, 3.5, lambda f: corpo(K(q=(3 * S(2 * f), 0, 5 * S(f)), l=(-2 * S(2 * f), 0, -3 * S(f)), c=(2.5 * S(2 * f, .2), 0, -5 * S(f)), n=(14 + 5 * S(2 * f, -.12), 0, 4 * S(f)), h=(8 - 5 * S(2 * f, -.2), 0, 0), j=5 + 3 * S(2 * f), r=(48, 0, 12 * S(f)), o=(-26 + 9 * S(2 * f, .3), 0, 0)), (0, 0, -.03 + .045 * S(2 * f, .12))), pernas=TROTE, contato=.46, altura=.20, ponta=26)
GAL = tuple((*l[:3], f, l[4]) for l, f in zip(PATAS, (0., .56, .89, .45)))
def galope_(f): u = 2 * math.pi * f; return corpo(K(T=(-7.5 * math.cos(u - .75), 1.6 * math.sin(u), 0), q=(-11 * math.cos(u), 0, 1.5 * S(f)), l=(8 * math.cos(u), 0, 0), c=(9 * math.cos(u), 0, -2 * S(f)), n=(24 + 11 * math.cos(u - 2.3), 0, 0), h=(20 - 8 * math.cos(u - 2.7), 0, 2 * S(f)), j=9 + 5 * S(f), r=(66 + 12 * S(f, .4), 0, 0), o=(-46 + 10 * S(f, .2), 0, 0)), (0, .06 * math.sin(u), -.05 + .05 * math.cos(u - 5.2)))
galope = anda(E, .43, 9.5, galope_, pernas=GAL, contato=.27, altura=.30, ponta=34); galope = (*galope[:2], cabeca_livre(galope[2]), galope[3])
re = anda(E, 1.1, 1.0, lambda f: corpo(K(q=(-2, 2 * S(f), -4 * S(f)), c=(-1.5, -2 * S(f, .25), 4 * S(f, .25)), n=(16 + 3 * S(2 * f), 0, 5 * S(f)), h=(10, 0, 0), j=6, o=(-34, 0, 0), r=(4, 0, 10 * S(f))), (.03 * S(f), 0, -.07 + .015 * S(2 * f))), pernas=PATAS, contato=.62, altura=.12, desvio=180, ponta=14)
lado = anda(E, 1.16, .95, lambda f: corpo(K(q=(0, 2 * S(f), 5), c=(0, -2 * S(f, .25), 5), n=(13 + 3 * S(2 * f, .2), 0, 4), h=(5, 0, 6 + 2 * S(f)), j=4, o=(-18, 0, 0), r=(8, 0, 14 * S(f, .3))), (.03 * S(f), 0, -.04 + .016 * S(2 * f, .1))), pernas=PATAS, contato=.62, altura=.12, desvio=90, ponta=14)
gira = vira(.94, 78, lambda f: (K(q=(0, 0, -7 + 2 * S(f)), l=(0, 0, 5), c=(0, -2.5, 9 + 2 * S(f, .25)), n=(12 + 3 * S(2 * f), 0, 16), h=(6, -4, 12), j=4, o=(-18, 0, 0), r=(8, 0, -14 + 8 * S(f))), (.0, 0, -.07 + .018 * S(2 * f, .1))))
# ---- investida: raspa o chão duas vezes com a direita, encolhe e dispara
def respira(f, k=1., hz=.9): return mais(f, lambda t: (K(c=(1.2 * k * S(t * hz), 0, 0), n=(1.6 * k * S(t * hz, -.12), 0, 0), j=2 * k * (1 + S(t * hz)), o=(4 * S(t * 1.7), 0, 0)), (0, 0, .006 * k * S(t * hz))))
raspa = quatro(respira(chaves([(0, PE, rz(0, 0, 0)), (.30, K(q=(-3, 0, 3), c=(3, 2, -4), n=(17, 0, 6), h=(9, 0, 2), j=6, o=(-30, 0, 0), r=(30, 0, 0)), rz(.06, .12, -.06)), (.64, K(q=(-3, -2, 0), c=(7, 3, 5), n=(24, 0, -7), h=(12, 6, -4), j=10, o=(-44, 0, 0), r=(52, 0, 0)), rz(.07, .02, -.12)), (.80, K(q=(-4, 0, 3), c=(5, 2, -4), n=(20, 0, 6), h=(13, -5, 3), j=5, o=(-46, 0, 0), r=(60, 0, 0)), rz(.07, .14, -.10)),
    (1.08, K(q=(-7, -2, 0), l=(4, 0, 0), c=(7, 3, 5), n=(25, 0, -6), h=(13, 6, -3), j=14, o=(-52, 0, 0), r=(70, 0, 0)), rz(.06, .16, -.17)), (1.20, K(q=(-11, 0, 0), l=(8, 0, 0), c=(8, 0, 0), n=(24, 0, 0), h=(13, 0, 0), j=4, o=(-56, 0, 0), r=(76, 0, 0)), rz(0, .30, -.25)), (1.30, K(q=(4, 0, 0), l=(-3, 0, 0), c=(-3, 0, 0), n=(27, 0, 0), h=(16, 0, 0), j=12, o=(-50, 0, 0), r=(66, 0, 0)), rz(0, -.18, -.12), 'acel')])),
    patas(fr=[(0, (0, 0, 0)), (.16, (0, 0, 0)), (.32, (0, -.30, .22), 34), (.44, (0, -.40, .004)), (.64, (0, .30, .004), 40), (.80, (0, -.28, .26), 36), (.91, (0, -.42, .004)), (1.09, (0, .32, .004), 42), (1.21, (0, -.12, 0)), (1.30, (0, -.32, .22), 20)], tl=[(0, (0, 0, 0)), (.84, (0, 0, 0)), (1.0, (0, -.16, 0))], tr=[(0, (0, 0, 0)), (.98, (0, 0, 0)), (1.12, (0, -.10, 0))], fl=[(0, (0, 0, 0)), (1.22, (0, 0, 0)), (1.30, (0, .18, .10), 34)]), dur=1.3)
# freada: patas da frente cravadas, garupa quase no chão, o peso passa do ponto e volta
freia = quatro(chaves([(0, K(q=(6, 0, 0), n=(22, 0, 0), h=(12, 0, 0), j=8, o=(-40, 0, 0), r=(60, 0, 0)), rz(0, 0, -.04)), (.14, K(T=-3, q=(-13, 0, 0), l=(6, 0, 0), c=(-4, 0, 0), n=(-10, 0, 6), h=(-8, 0, 0), j=18, o=(-20, 0, 0), r=(80, 0, 0)), rz(0, .18, -.17), 'freia'), (.55, K(T=-2, q=(-12, 2, 0), l=(6, 0, 0), c=(-2, -2, 0), n=(0, 0, -6), h=(2, 0, -3), j=12, o=(-24, 0, 0), r=(54, 0, 0)), rz(0, .15, -.19)), (.82, K(q=(2, 0, 0), c=(6, 0, 0), n=(24, 0, 0), h=(10, 0, 0), j=5, o=(6, 0, 0), r=(12, 0, 0)), rz(0, -.10, -.09)), (1.02, K(n=(1, 0, 3), h=(2, 0, 0), j=8), rz(0, .02, -.03)), (1.2, PE, rz(0, 0, 0))]),
    patas(fl=[(0, (0, -.1, .1)), (.13, (.05, -.46, 0)), (.66, (.05, -.42, 0)), (.86, (0, 0, 0))], fr=[(0, (0, -.2, .1)), (.10, (-.05, -.38, 0)), (.78, (-.05, -.36, 0)), (.98, (0, 0, 0))], tl=[(0, (0, .2, .1)), (.16, (.08, -.40, 0)), (.84, (.08, -.38, 0)), (1.04, (0, 0, 0))], tr=[(0, (0, .3, .1)), (.20, (-.08, -.30, 0)), (.94, (-.08, -.28, 0)), (1.14, (0, 0, 0))]), dur=1.2)
# presada: mergulha a cabeça à direita, segura, e rasga para cima com o corpo inteiro atrás
AV_PRE = [(.66, .86, .8)]
presada_ = quatro(arrasta(chaves([(0, PE, rz(0, 0, 0)), (.32, K(q=(0, 0, 4), c=(5, -4, -7), n=(15, -8, -15), h=(8, -8, -10), j=4, o=(-34, 0, 0), r=(24, 0, 0)), rz(-.08, .10, -.14)), (.60, K(q=(-7, 0, 5), l=(5, 0, 0), c=(7, -6, -9), n=(20, -12, -20), h=(11, -12, -13), j=3, o=(-50, 0, 0), r=(40, 0, 0)), rz(-.11, .22, -.27)), (.70, K(q=(-8, 0, 5), l=(6, 0, 0), c=(7, -6, -9), n=(21, -12, -20), h=(12, -12, -13), j=3, o=(-52, 0, 0), r=(44, 0, 0)), rz(-.11, .25, -.29)),
    (.85, K(T=(-9, 0, 0), q=(5, 0, -3), l=(-6, 0, 0), c=(-13, 5, 8), n=(-30, 10, 13), h=(-20, 12, 9), j=16, o=(-30, 0, 0), r=(70, 0, 0)), rz(.06, -.20, .03), 'acel'), (.96, K(T=(-12, 0, 0), q=(5, 0, -3), l=(-6, 0, 0), c=(-14, 6, 9), n=(-37, 12, 15), h=(-27, 14, 10), j=22, o=(-10, 0, 0), r=(76, 0, 0)), rz(.07, -.20, .04), 'freia'), (1.18, K(T=(1, 0, 0), q=(1, 0, 0), c=(5, 0, 2), n=(16, 2, 4), h=(4, 3, 3), j=8, o=(12, 0, 0), r=(26, 0, 0)), rz(.02, -.06, -.13)), (1.34, K(c=(3, 0, 0), n=(13, 0, 0), h=(8, 0, 0), j=4), rz(0, 0, -.07)), (1.6, PE, rz(0, 0, 0))]), {'head': .025, 'tail': .06}),
    patas(fr=[(0, (0, 0, 0)), (.22, (0, 0, 0)), (.42, (-.12, .06, 0)), (.76, (-.12, .06, 0)), (.90, (0, -.20, .16), 40, .6), (1.0, (0, -.24, .16), 34, .6), (1.15, (0, -.86, 0)), (1.36, (0, -.86, 0)), (1.52, (0, -.8, 0))], fl=[(0, (0, 0, 0)), (.74, (0, 0, 0)), (.88, (0, -.10, .22), 46, .6), (.99, (0, -.16, .20), 34, .6), (1.18, (0, -.8, 0))], tl=[(0, (0, 0, 0)), (.40, (0, 0, 0)), (.58, (.06, -.16, 0)), (.90, (.06, -.16, 0)), (1.12, (0, -.8, 0))], tr=[(0, (0, 0, 0)), (.66, (0, 0, 0)), (.84, (-.05, -.62, 0)), (1.24, (-.05, -.62, 0)), (1.42, (0, -.8, 0))]), desl=AV_PRE, dur=1.6)
# gancho: a cabeça sai do lado direito dele e varre rasteira até o esquerdo (o jogo espelha para o outro lado)
AV_GAN = [(.46, .62, .45)]
gancho = quatro(arrasta(chaves([(0, PE, rz(0, 0, 0)), (.32, K(q=(0, 0, 6), l=(0, 0, -4), c=(3, -6, -14), n=(9, -10, -32), h=(6, -10, -22), j=4, o=(-36, 0, 0), r=(20, 0, 20)), rz(-.12, .08, -.14)), (.46, K(q=(0, 0, 7), l=(0, 0, -5), c=(4, -7, -16), n=(10, -12, -37), h=(7, -12, -26), j=3, o=(-46, 0, 0), r=(26, 0, 26)), rz(-.14, .10, -.16)), (.58, K(q=(0, 0, -6), l=(0, 0, 5), c=(3, 7, 14), n=(7, 14, 34), h=(2, 18, 26), j=14, o=(-30, 0, 0), r=(40, 0, -30)), rz(.10, -.14, -.14), 'acel'), (.70, K(q=(0, 0, -8), l=(0, 0, 6), c=(1, 9, 17), n=(-2, 16, 42), h=(-6, 20, 34), j=16, o=(-10, 0, 0), r=(30, 0, -34)), rz(.13, -.10, -.09), 'freia'), (.94, K(c=(2, 0, 2), n=(12, 0, 4), h=(6, 0, 4), j=6), rz(.02, 0, -.09)), (1.2, PE, rz(0, 0, 0))]), {'head': .02, 'tail': .07}),
    patas(fl=[(0, (0, 0, 0)), (.38, (0, 0, 0)), (.54, (.16, -.34, 0)), (.86, (.16, -.34, 0)), (1.04, (0, -.45, 0))], fr=[(0, (0, 0, 0)), (.14, (0, 0, 0)), (.32, (-.12, .04, 0)), (.68, (-.12, .04, 0)), (.88, (0, -.45, 0))], tr=[(0, (0, 0, 0)), (.50, (0, 0, 0)), (.70, (-.05, -.45, 0)), (1.0, (-.05, -.45, 0)), (1.14, (0, -.45, 0))], tl=[(0, (0, 0, 0)), (.76, (0, 0, 0)), (.96, (0, -.45, 0))]), desl=AV_GAN, dur=1.2)
# giro de flanco: olha o alvo, enrola para o lado contrário e roda por cima das patas de trás com as presas na frente
GIRO = 190
giro = quatro(arrasta(chaves([(0, PE, rz(0, 0, 0)), (.26, K(C=(0, 0, 4), q=(0, 0, 2), c=(0, 0, 8), n=(4, 0, 28), h=(2, -4, 24), j=6, o=(-24, 0, 0), r=(16, 0, 14)), rz(-.04, .02, -.03)), (.54, K(C=(0, 0, -16), q=(0, 0, 12), l=(0, 0, -5), c=(5, 5, -14), n=(15, -4, -20), h=(8, -6, -12), j=4, o=(-46, 0, 0), r=(36, 0, -30)), rz(.10, .16, -.24)), (.62, K(C=(0, 0, -18), q=(0, 0, 13), l=(0, 0, -6), c=(5, 5, -15), n=(16, -4, -21), h=(9, -6, -13), j=4, o=(-50, 0, 0), r=(40, 0, -34)), rz(.11, .17, -.26)),
    (.80, K(T=(-5, 0, 0), C=(0, 0, 62), q=(0, -5, -8), l=(0, 0, 8), c=(-3, -7, 16), n=(2, 6, 28), h=(-2, 12, 20), j=16, o=(-30, 0, 0), r=(60, 0, 30)), rz(-.03, .04, -.10), 'acel'), (.96, K(T=(-5, 0, 0), C=(0, 0, 146), q=(0, -6, -6), l=(0, 0, 7), c=(-3, -8, 13), n=(1, 7, 26), h=(-3, 12, 18), j=18, o=(-26, 0, 0), r=(60, 0, 40)), rz(-.04, .02, -.10), 'linear'), (1.14, K(T=(0, 0, 0), C=(0, 0, 194), q=(0, 3, 9), c=(6, 6, -6), n=(16, -3, -14), h=(6, 0, -8), j=8, o=(0, 0, 0), r=(24, 0, -34)), rz(.06, .04, -.20), 'freia'), (1.34, K(C=(0, 0, 191), c=(3, 0, 2), n=(11, 0, 4), h=(6, 0, 3), j=5), rz(-.02, 0, -.09)), (1.65, K(C=(0, 0, GIRO), n=(5, 0, 0), h=(3, 0, 0)), rz(0, 0, 0))]), {'head': .02, 'tail': .06}),
    patas(tl=[(0, (0, 0, 0)), (.60, (0, 0, 0)), (.76, (0, 0, 0), 0, 0, 52), (.84, (0, 0, 0), 0, 0, 52), (.98, (0, 0, 0), 0, 0, 142), (1.08, (0, 0, 0), 0, 0, 142), (1.24, (0, 0, 0), 0, 0, GIRO)], tr=[(0, (0, 0, 0)), (.66, (0, 0, 0)), (.86, (0, 0, 0), 0, 0, 98), (.94, (0, 0, 0), 0, 0, 98), (1.12, (0, 0, 0), 0, 0, GIRO)], fl=[(0, (0, 0, 0)), (.30, (0, 0, 0)), (.46, (.08, .04, 0)), (.60, (.08, .04, 0)), (.68, (.06, -.02, .22), 34, .5), (.76, (.03, -.06, .22), 34, 1), (.98, (.03, -.10, .20), 26, 1), (1.12, (0, 0, 0), 0, 0, GIRO)], fr=[(0, (0, 0, 0)), (.64, (0, 0, 0)), (.76, (-.03, -.02, .24), 38, 1), (1.02, (-.03, -.08, .20), 24, 1), (1.18, (0, 0, 0), 0, 0, GIRO)]), dur=1.65)
# coice: espia para trás, junta as patas de trás debaixo do corpo, a garupa sobe e as duas saem juntas
coice = quatro(arrasta(chaves([(0, PE, rz(0, 0, 0)), (.26, K(q=(0, 0, -8), l=(0, 0, 4), c=(0, 0, 10), n=(2, -6, 34), h=(-2, -6, 30), j=6, o=(-40, 0, 0), r=(30, 0, -20)), rz(.04, -.02, -.03)), (.54, K(F=(-3, 0, 0), q=(-14, 0, 0), l=(8, 0, 0), c=(9, 0, 3), n=(17, 0, 10), h=(8, 0, 8), j=4, o=(-52, 0, 0), r=(-10, 0, 0)), rz(0, .02, -.21)), (.70, K(F=(9, 0, 0), q=(-6, 0, 0), l=(4, 0, 0), c=(-3, 0, 0), n=(14, 0, 4), h=(4, 0, 4), j=8, o=(-52, 0, 0), r=(60, 0, 0)), rz(0, .04, -.12), 'acel'), (.79, K(F=(13, 0, 0), q=(9, 0, 0), l=(-7, 0, 0), c=(-8, 0, 0), n=(4, 0, 0), h=(-10, 0, 0), j=22, o=(-40, 0, 0), r=(105, 0, 0)), rz(0, .24, -.12), 'linear'), (.90, K(F=(14, 0, 0), q=(10, 0, 0), l=(-8, 0, 0), c=(-8, 0, 0), n=(1, 0, 0), h=(-12, 0, 0), j=24, o=(-34, 0, 0), r=(110, 0, 0)), rz(0, .27, -.12), 'freia'),
    (1.08, K(F=(7, 0, 0), q=(2, 0, 0), c=(-3, 0, 0), n=(8, 0, 0), h=(2, 0, 0), j=8, r=(60, 0, 0)), rz(0, .10, -.05)), (1.22, K(F=(-2, 0, 0), q=(-7, 0, 0), c=(5, 0, 0), n=(14, 0, 0), h=(7, 0, 0), j=6, r=(-6, 0, 0)), rz(0, .04, -.18), 'acel'), (1.38, K(q=(1, 0, 0), n=(8, 0, -4), h=(4, 0, 0), j=4, r=(14, 0, 0)), rz(0, 0, -.03)), (1.6, PE, rz(0, 0, 0))]), {'tail': .05}),
    patas(tl=[(0, (0, 0, 0)), (.30, (0, 0, 0)), (.46, (0, -.30, 0)), (.58, (0, -.30, 0)), (.70, (0, -.22, .36), 30, 1), (.79, (.05, .95, .60), 70, 1), (.90, (.06, 1.0, .64), 76, 1), (1.06, (0, .10, .26), 50, 1), (1.21, (0, 0, 0))], tr=[(0, (0, 0, 0)), (.38, (0, 0, 0)), (.53, (0, -.34, 0)), (.60, (0, -.34, 0)), (.71, (0, -.24, .33), 30, 1), (.80, (-.05, .92, .52), 68, 1), (.91, (-.06, .97, .56), 74, 1), (1.09, (0, .06, .22), 46, 1), (1.24, (0, 0, 0))], fl=[(0, (0, 0, 0)), (.32, (0, 0, 0)), (.50, (.08, -.10, 0)), (1.26, (.08, -.10, 0)), (1.44, (0, 0, 0))]), dur=1.6)
# pisão: senta o peso, empina devagar, fica um instante no alto e desaba
pisao = quatro(arrasta(chaves([(0, PE, rz(0, 0, 0)), (.36, K(q=(-9, 0, 0), l=(5, 0, 0), c=(7, 0, 0), n=(16, 0, 0), h=(9, 0, 0), j=5, o=(-38, 0, 0), r=(30, 0, 0)), rz(0, .14, -.24)), (.80, K(T=(-35, 0, 0), q=(-4, 0, 0), c=(-9, 0, 2), n=(6, 0, 4), h=(12, 0, 3), j=18, o=(-24, 0, 0), r=(20, 0, 0)), rz(0, -.04, -.07)), (.99, K(T=(-41, 0, 0), q=(-2, 0, 0), c=(-12, 0, -2), n=(-3, 0, -5), h=(6, 0, -4), j=32, o=(-10, 0, 0), r=(26, 0, 0)), rz(0, -.06, -.05)), (1.14, K(T=(2, 0, 0), q=(3, 0, 0), c=(7, 0, 0), n=(17, 0, 0), h=(8, 0, 0), j=8, o=(20, 0, 0), r=(50, 0, 0)), rz(0, -.06, -.24), 'acel'), (1.24, K(T=(2, 0, 0), q=(4, 0, 0), c=(9, 0, 0), n=(19, 0, 0), h=(9, 0, 0), j=4, o=(26, 0, 0), r=(56, 0, 0)), rz(0, -.05, -.31), 'freia'), (1.52, K(q=(-2, 0, 0), c=(1, 0, 0), n=(4, 0, 3), h=(3, 0, 0), j=10, r=(10, 0, 0)), rz(0, .03, -.04)), (1.72, K(c=(2, 0, 0), n=(10, 0, 0), h=(5, 0, 0), j=5), rz(0, 0, -.05)), (2.0, PE, rz(0, 0, 0))]), {'head': .03, 'tail': .05}),
    patas(tl=[(0, (0, 0, 0)), (.14, (0, 0, 0)), (.30, (.08, -.20, 0)), (1.50, (.08, -.20, 0)), (1.70, (0, 0, 0))], tr=[(0, (0, 0, 0)), (.24, (0, 0, 0)), (.40, (-.08, -.14, 0)), (1.62, (-.08, -.14, 0)), (1.82, (0, 0, 0))], fl=[(0, (0, 0, 0)), (.44, (0, 0, 0)), (.62, (0, .12, .34), 56, 1), (.86, (0, .06, .46), 60, 1), (1.02, (0, -.20, .44), 10, 1), (1.13, (0, -.08, 0)), (1.70, (0, -.08, 0)), (1.86, (0, 0, 0))], fr=[(0, (0, 0, 0)), (.40, (0, 0, 0)), (.60, (0, .10, .40), 60, 1), (.86, (0, .08, .52), 66, 1), (1.02, (0, -.18, .50), 12, 1), (1.14, (0, -.08, 0)), (1.56, (0, -.08, 0)), (1.72, (0, 0, 0))]), dur=2.0)
# chuva de lanças: abre as patas e se sacode como cão molhado; a onda corre da cabeça à garupa
def sacode_(t):
    e = jan(t, .55, 1.62, .22); w = lambda a, p: a * e * S(t * 4.4, -p)
    p, r = chaves([(0, PE, rz(0, 0, 0)), (.40, K(q=(-4, 0, 0), c=(8, 0, 0), n=(17, 0, 0), h=(9, 0, 0), o=(-40, 0, 0), r=(20, 0, 0)), rz(0, .06, -.20)), (.60, K(q=(-5, 0, 0), l=(4, 0, 0), c=(9, 0, 0), n=(17, 0, 0), h=(8, 0, 0), o=(-46, 0, 0), r=(30, 0, 0)), rz(0, .08, -.23)), (.95, K(q=(2, 0, 0), l=(5, 0, 0), c=(3, 0, 0), n=(6, 0, 0), h=(4, 0, 0), j=14, r=(50, 0, 0)), rz(0, 0, -.02)), (1.6, K(l=(3, 0, 0), c=(4, 0, 0), n=(9, 0, 0), h=(5, 0, 0), j=12, r=(40, 0, 0)), rz(0, 0, -.06)), (1.85, K(c=(4, 0, 0), n=(16, 0, 0), h=(8, 0, 0), j=8), rz(0, 0, -.12)), (2.2, PE, rz(0, 0, 0))])(t)
    return soma(p, K(C=(0, w(5, .22), 0), q=(0, w(5, .34), w(5, .30)), l=(0, 0, w(4, .2)), c=(0, w(8, .16), w(5, .1)), n=(0, w(12, .06), w(12, .03)), h=(0, w(20, 0), w(9, 0)), o=(20 * e, 0, 30 * e * S(t * 4.4)), r=(0, 0, w(40, .5)), s=(0, w(6, .05), 0))), (r[0] + .05 * e * S(t * 4.4, -.2), r[1], r[2] + .03 * e * abs(S(t * 4.4)))
sacode = quatro(sacode_, patas(fl=[(0, (0, 0, 0)), (.18, (0, 0, 0)), (.34, (.14, -.10, 0)), (1.74, (.14, -.10, 0)), (1.92, (0, 0, 0))], fr=[(0, (0, 0, 0)), (.30, (0, 0, 0)), (.46, (-.14, -.04, 0)), (1.86, (-.14, -.04, 0)), (2.04, (0, 0, 0))], tl=[(0, (0, 0, 0)), (.10, (0, 0, 0)), (.26, (.12, .04, 0)), (1.94, (.12, .04, 0)), (2.10, (0, 0, 0))], tr=[(0, (0, 0, 0)), (.36, (0, 0, 0)), (.52, (-.12, .08, 0)), (1.66, (-.12, .08, 0)), (1.82, (0, 0, 0))]), dur=2.2)
# urro: enche o peito com a cabeça erguida e solta para a frente
def urro_(t):
    e = jan(t, .86, 1.72, .10); p, r = chaves([(0, PE, rz(0, 0, 0)), (.34, K(q=(-3, 0, 0), c=(3, 0, 0), n=(15, 0, 0), h=(8, 0, 0), j=3, o=(-20, 0, 0)), rz(0, .06, -.12)), (.76, K(T=(-5, 0, 0), q=(-6, 0, 0), l=(-2, 0, 0), c=(-9, 0, 0), n=(-26, 0, 5), h=(-4, 0, 4), j=9, o=(-50, 0, 0), r=(40, 0, 0)), rz(0, .20, -.05)), (.93, K(q=(3, 0, 0), c=(5, 0, 0), n=(-4, 0, 0), h=(-16, 0, 0), j=38, o=(-56, 0, 0), r=(60, 0, 0)), rz(0, -.18, -.15), 'acel'), (1.30, K(q=(3, 0, 0), c=(5, 0, 0), n=(-7, 0, -9), h=(-18, -3, -7), j=42, o=(-56, 0, 0), r=(64, 0, 0)), rz(0, -.19, -.16)), (1.66, K(q=(3, 0, 0), c=(5, 0, 0), n=(-3, 0, 9), h=(-14, 3, 7), j=36, o=(-50, 0, 0), r=(60, 0, 0)), rz(0, -.18, -.15)), (1.92, K(c=(3, 0, 0), n=(15, 0, 0), h=(6, 0, 0), j=9), rz(0, -.02, -.11)), (2.3, PE, rz(0, 0, 0))])(t)
    return soma(p, K(h=(1.6 * e * S(t * 13), 2 * e * S(t * 9.3), 0), n=(1. * e * S(t * 11), 0, 0), j=4 * e * S(t * 14), f=(-14 * e, 0, 0))), r
urro = quatro(urro_, patas(fl=[(0, (0, 0, 0)), (.70, (0, 0, 0)), (.90, (.10, -.24, 0)), (1.86, (.10, -.24, 0)), (2.06, (0, 0, 0))], fr=[(0, (0, 0, 0)), (.76, (0, 0, 0)), (.94, (-.10, -.12, 0)), (2.0, (-.10, -.12, 0)), (2.18, (0, 0, 0))]), dur=2.3)
# ---- fase 2: as rédeas mandam. curva = puxão para a direita dele, patas trocando, e o arranque torto
curva = quatro(arrasta(chaves([(0, PE, rz(0, 0, 0)), (.12, K(c=(-3, 0, -5), n=(-22, 0, -26), h=(-12, -10, -18), j=20, o=(-40, 0, 0), r=(30, 0, 0), s=(-7, 0, 0)), rz(-.05, .08, 0), 'freia'), (.40, K(q=(-4, 0, 4), c=(2, 0, -5), n=(-2, 0, -20), h=(6, -8, -16), j=8, o=(-44, 0, 0), r=(40, 0, 0), s=(-3, 0, 4)), rz(-.06, .12, -.10)), (.54, K(q=(-4, 0, 5), c=(-3, 0, -8), n=(-24, 0, -30), h=(-10, -12, -20), j=22, o=(-46, 0, 0), r=(50, 0, 0), s=(-8, 0, 4)), rz(-.08, .16, -.06), 'freia'), (.86, K(q=(-9, 0, 7), l=(5, 0, 0), c=(6, 0, -8), n=(10, 0, -20), h=(10, -8, -14), j=5, o=(-54, 0, 0), r=(66, 0, 0), s=(8, 0, 0)), rz(-.06, .28, -.24)), (1.0, K(q=(4, 0, 0), l=(-3, 0, 0), c=(-2, 0, -4), n=(20, 0, -10), h=(14, 0, -8), j=12, o=(-50, 0, 0), r=(66, 0, 0), s=(12, 0, 0)), rz(0, -.18, -.12), 'acel')]), {'head': .03, 'tail': .06}),
    patas(fl=[(0, (0, 0, 0)), (.10, (0, 0, 0)), (.24, (-.04, .0, .20), 30), (.38, (.04, .02, 0)), (.92, (.04, .02, 0)), (1.0, (0, .16, .1), 30)], fr=[(0, (0, 0, 0)), (.44, (0, 0, 0)), (.60, (-.10, -.05, .24), 36), (.76, (-.12, .06, 0)), (.90, (-.12, .06, 0)), (1.0, (0, -.32, .22), 20)], tl=[(0, (0, 0, 0)), (.62, (0, 0, 0)), (.78, (0, -.16, 0))], tr=[(0, (0, 0, 0)), (.20, (0, 0, 0)), (.36, (-.06, -.10, 0))]), dur=1.0)
# volta: a cabeça vai primeiro, arrancada para a esquerda; a garupa derrapa atrás
VOLTA = 168
volta = quatro(arrasta(chaves([(0, K(q=(6, 0, 0), n=(20, 0, 0), h=(12, 0, 0), j=8, o=(-40, 0, 0), r=(60, 0, 0)), rz(0, 0, -.04)), (.16, K(T=(-4, 0, 0), C=(0, 0, 6), q=(-10, 0, -6), l=(4, 0, 4), c=(-6, 0, 12), n=(-24, 0, 36), h=(-12, 10, 24), j=26, o=(-30, 0, 0), r=(80, 0, -20), s=(-8, 0, 0)), rz(0, .14, -.11), 'freia'), (.42, K(T=(-10, 0, 0), C=(0, -5, 72), q=(-8, 0, -8), l=(3, 0, 6), c=(-7, -5, 13), n=(-20, 0, 32), h=(-8, 8, 22), j=22, o=(-30, 0, 0), r=(60, 0, 20), s=(-6, 0, 0)), rz(0, .08, -.10)), (.64, K(T=(-7, 0, 0), C=(0, -4, 140), q=(-6, 0, -4), c=(-3, -4, 8), n=(-10, 0, 20), h=(-2, 4, 14), j=16, o=(-36, 0, 0), r=(56, 0, 30)), rz(0, .05, -.10)), (.82, K(C=(0, 0, 172), q=(-6, 0, 5), c=(6, 0, -5), n=(16, 0, -8), h=(8, 0, -4), j=6, o=(-46, 0, 0), r=(40, 0, -20)), rz(0, .06, -.20)), (.98, K(C=(0, 0, VOLTA), q=(3, 0, 0), c=(-2, 0, 0), n=(22, 0, 0), h=(14, 0, 0), j=12, o=(-48, 0, 0), r=(64, 0, 0)), rz(0, 0, -.10), 'acel')]), {'tail': .06}),
    patas(tl=[(0, (0, .2, .1)), (.14, (.10, -.26, 0)), (.34, (.10, -.26, 0)), (.50, (.08, -.10, 0), 0, 0, 80), (.64, (.08, -.10, 0), 0, 0, 80), (.82, (0, 0, 0), 0, 0, VOLTA)], tr=[(0, (0, .3, .1)), (.18, (-.10, -.20, 0)), (.44, (-.10, -.20, 0)), (.62, (0, -.05, 0), 0, 0, 120), (.72, (0, -.05, 0), 0, 0, 120), (.90, (0, 0, 0), 0, 0, VOLTA)], fl=[(0, (0, -.1, .1)), (.12, (0, -.30, 0)), (.24, (0, -.1, .18), 30, 1), (.66, (.03, -.08, .22), 30, 1), (.80, (0, 0, 0), 0, 0, VOLTA)], fr=[(0, (0, -.2, .1)), (.16, (-.04, -.24, 0)), (.30, (-.02, 0, .22), 36, 1), (.70, (-.03, -.06, .20), 26, 1), (.86, (0, 0, 0), 0, 0, VOLTA)]), dur=.98)
# transição: a sela acorda, as correntes esticam e puxam a cabeça; ele briga, perde e urra
def redeas_(t):
    e = jan(t, 3.02, 4.05, .12); tr_ = jan(t, .55, 1.05, .1); p, r = chaves([(0, PE, rz(0, 0, 0)), (.35, K(c=(7, 0, 0), n=(17, 0, -3), h=(9, 0, 0), j=9, o=(-14, 0, 0)), rz(0, .04, -.16)), (.95, K(c=(5, 0, 0), n=(15, 0, 8), h=(8, 0, 6), j=6, o=(16, 0, 0), s=(4, 6, 0)), rz(0, .03, -.13)), (1.12, K(T=(-4, 0, 0), q=(-4, 0, 0), c=(-8, 0, 5), n=(-32, 0, 22), h=(-20, 8, 16), j=26, o=(-46, 0, 0), r=(40, 0, 0), s=(-14, 0, 0)), rz(.03, .18, -.05), 'freia'), (1.50, K(c=(6, 0, -4), n=(8, 0, -16), h=(8, -10, -12), j=10, o=(-50, 0, 0), r=(20, 0, 0), s=(10, -6, 0)), rz(-.05, .04, -.14)), (1.86, K(c=(8, 0, -3), n=(18, 0, -10), h=(10, -6, -8), j=6, o=(-50, 0, 0), r=(20, 0, 0), s=(12, 4, 0)), rz(-.04, .02, -.18)),
        (2.06, K(T=(-17, 0, 0), q=(-6, 0, 0), c=(-13, 0, -4), n=(-38, 0, -12), h=(-24, -6, -8), j=30, o=(-50, 0, 0), r=(60, 0, 0), s=(-16, 0, 0)), rz(-.02, .10, -.04), 'freia'), (2.36, K(T=(-19, 0, 0), q=(-4, 0, 0), c=(-12, 0, 4), n=(-34, 0, 8), h=(-20, 4, 6), j=22, o=(-50, 0, 0), r=(50, 0, 0), s=(-12, 0, 0)), rz(0, .08, -.05)), (2.62, K(T=(1, 0, 0), q=(1, 0, 0), c=(6, 0, 0), n=(8, 0, 4), h=(12, 0, 0), j=5, o=(-50, 0, 0), s=(-4, 0, 0)), rz(0, 0, -.20), 'acel'), (2.90, K(q=(-3, 0, 0), c=(-4, 0, 0), n=(-18, 0, 0), h=(6, 0, 0), j=8, o=(-56, 0, 0), r=(20, 0, 0), s=(-8, 0, 0)), rz(0, .16, -.06)), (3.06, K(T=(-5, 0, 0), c=(-3, 0, 0), n=(-26, 0, 0), h=(-14, 0, 0), j=40, o=(-58, 0, 0), r=(60, 0, 0), s=(-12, 0, 0)), rz(0, -.08, -.08), 'acel'), (3.95, K(T=(-6, 0, 0), c=(-3, 0, 0), n=(-30, 0, 5), h=(-14, 0, 0), j=40, o=(-58, 0, 0), r=(60, 0, 0), s=(-13, 0, 0)), rz(0, -.08, -.09)), (4.3, K(n=(-2, 0, 0), h=(11, 0, 0), j=8, o=(-40, 0, 0), s=(-3, 0, 0)), rz(0, 0, -.09)), (4.6, PE, rz(0, 0, 0))])(t)
    return soma(p, K(h=(1.8 * e * S(t * 13), 2 * e * S(t * 9), 0), n=(1.2 * e * S(t * 11), 0, 0), j=4 * e * S(t * 14), s=(3 * tr_ * S(t * 9), 5 * tr_ * S(t * 6), 0))), r
redeas = quatro(redeas_, patas(fl=[(0, (0, 0, 0)), (1.06, (0, 0, 0)), (1.24, (.10, .10, 0)), (1.44, (.10, .10, 0)), (1.62, (.06, -.14, 0)), (1.84, (.06, -.14, 0)), (2.0, (0, 0, .24), 40, 1), (2.44, (0, -.06, .26), 30, 1), (2.62, (.08, -.10, 0)), (4.1, (.08, -.10, 0)), (4.3, (0, 0, 0))], fr=[(0, (0, 0, 0)), (1.24, (0, 0, 0)), (1.44, (-.10, -.12, 0)), (1.86, (-.10, -.12, 0)), (1.98, (0, .04, .30), 46, 1), (2.42, (0, -.02, .28), 34, 1), (2.58, (-.08, 0, 0)), (4.24, (-.08, 0, 0)), (4.44, (0, 0, 0))], tl=[(0, (0, 0, 0)), (1.30, (0, 0, 0)), (1.52, (.08, .08, 0)), (4.2, (.08, .08, 0)), (4.4, (0, 0, 0))], tr=[(0, (0, 0, 0)), (1.60, (0, 0, 0)), (1.80, (-.08, -.06, 0)), (4.32, (-.08, -.06, 0)), (4.5, (0, 0, 0))]), dur=4.6)
# ---- apanhou demais: ajoelha, arfa, e se levanta
JO = (0, .40, .015)
def arfa(f, a, b, k=1., hz=1.5): return mais(f, lambda t: (lambda e: (K(c=(1.8 * e * S(t * hz), 0, 0), n=(2.6 * e * S(t * hz, -.1), 0, 0), h=(1.5 * e * S(t * hz, -.2), 0, 0), j=5 * e * (1 + S(t * hz))), (0, 0, .012 * e * S(t * hz))))(k * jan(t, a, b, .3)))
aberto = quatro(arfa(chaves([(0, PE, rz(0, 0, 0)), (.14, K(T=(-4, 0, 0), c=(-6, 0, 3), n=(-24, 8, 10), h=(-14, 12, 6), j=26, o=(10, 0, 0), r=(40, 0, 0)), rz(.04, .12, -.04), 'freia'), (.50, K(T=(12, 0, 0), q=(-6, 0, 0), c=(5, 5, 0), n=(3, 6, -8), h=(-4, 8, -6), j=8, o=(20, 0, 0), r=(-10, 0, 0)), rz(-.03, -.08, -.34), 'acel'), (.62, K(T=(12, 0, 0), q=(-6, 0, 0), c=(3, 5, 0), n=(-4, 4, -8), h=(-7, 6, -6), j=12, o=(14, 0, 0)), rz(-.03, -.08, -.30)), (1.2, K(T=(12, 0, 0), q=(-7, 0, 0), c=(4, 3, 2), n=(-2, 0, 8), h=(-5, -4, 8), j=9, o=(-6, 0, 0)), rz(.02, -.08, -.32)), (1.95, K(T=(11, 0, 0), q=(-7, 0, 0), c=(5, 0, 0), n=(4, 0, -4), h=(-2, 0, -4), j=7, o=(-20, 0, 0)), rz(0, -.06, -.34)), (2.30, K(T=(3, 0, 0), c=(-3, 0, 0), n=(-12, 0, 3), h=(-6, 0, 0), j=12, o=(-40, 0, 0), r=(20, 0, 0)), rz(0, .04, -.16)), (2.56, K(c=(2, 0, 0), n=(12, 6, 0), h=(6, 10, 0), j=6, o=(-30, 0, 0)), rz(0, 0, -.05)), (2.8, PE, rz(0, 0, 0))]), .55, 2.1),
    patas(fl=[(0, (0, 0, 0)), (.18, (0, 0, 0)), (.46, JO, 84), (2.02, JO, 84), (2.26, (0, -.05, 0)), (2.6, (0, 0, 0))], fr=[(0, (0, 0, 0)), (.24, (0, 0, 0)), (.50, (0, .37, .015), 84), (2.20, (0, .37, .015), 84), (2.44, (0, 0, 0))], tl=[(0, (0, 0, 0)), (.30, (0, 0, 0)), (.50, (.10, .06, 0)), (2.36, (.10, .06, 0)), (2.56, (0, 0, 0))]), dur=2.8)
# batida na pedra: o pescoço engole o choque, o corpo volta, senta, a cabeça roda sozinha, sacode e acorda
def tonto_(t):
    e = jan(t, 1.15, 3.35, .4); w = jan(t, 3.42, 3.92, .12); p, r = chaves([(0, K(q=(3, 0, 0), l=(2, 0, 0), c=(5, 0, 0), n=(13, 0, 0), h=(8, 0, 0), j=10, o=(-40, 0, 0), r=(70, 0, 0)), rz(0, -.30, -.10)), (.07, K(q=(8, 0, 0), l=(9, 0, 0), c=(9, 0, 4), n=(6, 0, 10), h=(-26, 0, 8), j=28, o=(30, 0, 0), r=(90, 0, 0)), rz(0, -.32, -.06), 'freia'), (.30, K(T=(-12, 0, 0), q=(-6, 0, 0), c=(-10, 0, -4), n=(-30, 10, -12), h=(-22, 16, -10), j=24, o=(30, 0, 0), r=(40, 0, 0)), rz(.06, .18, -.06)), (.62, K(T=(2, 0, 0), c=(4, 0, 0), n=(9, -6, 6), h=(4, -8, 0), j=12, o=(24, 0, 0)), rz(.10, .16, -.20), 'acel'), (.95, K(T=(-3, 0, 0), q=(-4, 4, 0), c=(-2, 3, 0), n=(-4, 8, -8), h=(0, 10, -6), j=14, o=(16, 0, 0)), rz(-.10, .22, -.12)), (1.35, K(T=(-14, 0, 0), q=(-10, 0, 0), l=(5, 0, 0), c=(5, 0, 0), n=(6, 0, 0), h=(3, 0, 0), j=14, o=(20, 0, 0), r=(-10, 0, 0)), rz(0, .20, -.38)), (3.2, K(T=(-14, 0, 0), q=(-10, 0, 0), l=(5, 0, 0), c=(6, 0, 0), n=(8, 0, 0), h=(4, 0, 0), j=10, o=(6, 0, 0), r=(-10, 0, 0)), rz(0, .20, -.39)), (3.55, K(T=(-4, 0, 0), q=(-3, 0, 0), c=(5, 0, 0), n=(13, 0, 0), h=(7, 0, 0), j=8, o=(-20, 0, 0)), rz(0, .08, -.22)), (3.95, K(c=(-2, 0, 0), n=(-3, 0, 0), h=(0, 0, 0), j=8, o=(-34, 0, 0), r=(20, 0, 0)), rz(0, 0, -.02)), (4.2, PE, rz(0, 0, 0))])(t)
    return soma(p, K(c=(0, 3 * e * S(t * .62, .1), 3 * e * S(t * .62)), n=(7 * e * S(t * .62, .25), 6 * e * S(t * .62, -.1), 17 * e * S(t * .62, -.06)), h=(6 * e * S(t * .62, .15), 9 * e * S(t * .62, -.18) + 20 * w * S(t * 5.), 12 * e * S(t * .62, -.16)), o=(20 * w * S(t * 5.), 0, 26 * w * S(t * 5., .2)), s=(0, 4 * e * S(t * .62, -.2), 0))), (r[0] + .04 * e * S(t * .62, -.1), r[1], r[2])
tonto = quatro(tonto_, patas(fr=[(0, (0, -.3, .10), 20), (.10, (0, -.10, .16), 40), (.42, (-.06, .02, .16), 30), (.60, (-.16, .10, 0)), (3.40, (-.16, .10, 0)), (3.62, (0, 0, 0))], fl=[(0, (0, .1, .10), 30), (.14, (0, .05, .22), 50), (.46, (.10, .04, .10), 20), (.58, (.16, -.02, 0)), (.90, (.16, -.02, 0)), (1.12, (.20, .10, 0)), (3.62, (.20, .10, 0)), (3.84, (0, 0, 0))], tl=[(0, (0, .3, .12), 40), (.22, (.05, -.05, 0)), (.70, (.05, -.05, 0)), (.92, (.14, .08, 0)), (1.06, (.14, .08, 0)), (1.30, (.14, -.24, 0)), (3.3, (.14, -.24, 0)), (3.55, (0, 0, 0))], tr=[(0, (0, .1, .1), 30), (.18, (-.05, 0, 0)), (.86, (-.05, 0, 0)), (1.04, (-.20, .10, 0)), (1.18, (-.20, .10, 0)), (1.40, (-.16, -.28, 0)), (3.44, (-.16, -.28, 0)), (3.70, (0, 0, 0))]), dur=4.2)
dor = quatro(chaves([(0, PE, rz(0, 0, 0)), (.09, K(q=(0, 0, 5), c=(-4, 5, 7), n=(-12, 10, 14), h=(-9, 12, 9), j=22, o=(-50, 0, 0), r=(40, 0, 0)), rz(.07, .08, -.08), 'freia'), (.30, K(c=(4, -2, -2), n=(13, -3, -4), h=(6, 0, 0), j=8, o=(-30, 0, 0)), rz(-.02, .02, -.09)), (.55, PE, rz(0, 0, 0))]), dur=.55)
# ---- entrada: deitado entre as pedras, levanta pela frente como os porcos, fareja e hesita
DE = K(q=(-3, 0, 0), c=(-2, 0, 0), n=(7, 0, 0), h=(8, 0, 0)); DF, DT = (0, .02, -.085), (0, .02, -.07)
def deitado_(t): d = 3.8; r = S(t / d); return soma(DE, K(q=(0, 1.2, 0), c=(1.6 * r, 1.4, 0), n=(1.8 * S(t / d, -.1), 0, 6 + 2 * S(t / d, .2)), h=(1.2 * S(t / d, -.16), 5, 3), j=2 + 2 * S(t / d, .1), o=(-6 + 20 * jan(t, 2.4, 2.75, .1) * S(t * 6), 0, 0), r=(0, 0, 14 * jan(t, 1.0, 1.9, .3) * S(t * 1.6)))), (0, 0, -.66 + .012 * r)
deitado = quatro(deitado_, patas(fl=[(0, DF, 88)], fr=[(0, DF, 88)], tl=[(0, DT, -30)], tr=[(0, DT, -30)]), dur=3.8, n=12)
d0 = deitado_(0); levanta = quatro(chaves([(0, d0[0], d0[1]), (.40, soma(DE, K(n=(-22, 0, 10), h=(-8, 0, 8), j=4, o=(26, 0, 0))), (0, .02, -.66)), (.80, soma(DE, K(c=(6, 3, 0), n=(4, 0, -6), h=(2, 0, -4), j=6, o=(-10, 0, 0))), (.05, .05, -.60)), (1.16, K(T=(-17, 0, 0), q=(-9, 0, 0), l=(4, 0, 0), c=(2, 0, 0), n=(-4, 0, 6), h=(4, 0, 4), j=12, o=(-20, 0, 0)), (0, -.20, -.55)), (1.50, K(T=(-15, 0, 0), q=(-9, 0, 0), l=(4, 0, 0), c=(6, 0, 0), n=(10, 0, -4), h=(8, 0, 0), j=8, o=(-20, 0, 0)), (0, -.20, -.52)), (1.95, K(T=(4, 0, 0), q=(6, 0, 0), l=(-3, 0, 0), c=(4, 0, 0), n=(16, 0, 4), h=(8, 0, 0), j=10, o=(-30, 0, 0), r=(30, 0, 0)), (0, -.08, -.12)), (2.25, K(q=(-2, 0, 0), c=(-2, 0, 0), n=(2, 0, 0), h=(2, 0, 0), j=5), (0, .02, -.05)), (2.6, PE, rz(0, 0, 0))]),
    patas(fl=[(0, DF, 88), (.56, DF, 88), (.80, (.26, .02, .16), 60), (.96, (.10, -.16, .08), 14), (1.04, (.06, -.12, 0)), (2.10, (.06, -.12, 0)), (2.36, (0, 0, 0))], fr=[(0, DF, 88), (.80, DF, 88), (1.02, (-.24, .02, .18), 60), (1.16, (-.09, -.12, .08), 14), (1.24, (-.05, -.08, 0)), (2.24, (-.05, -.08, 0)), (2.48, (0, 0, 0))], tl=[(0, DT, -30), (1.46, DT, -30), (1.62, (0, -.08, 0))], tr=[(0, DT, -30), (1.54, DT, -30), (1.72, (0, 0, 0))]), dur=2.6)
def fareja_(t):
    e = jan(t, .35, 1.65, .2); p, r = chaves([(0, PE, rz(0, 0, 0)), (.45, K(c=(4, 0, 0), n=(4, 0, 5), h=(-12, 0, 5), j=2, o=(26, 0, 0)), rz(0, -.10, -.09)), (.95, K(c=(5, 0, 0), n=(7, 0, -7), h=(-15, -5, -6), j=2, o=(30, 0, 0)), rz(0, -.20, -.12)), (1.55, K(c=(4, 0, 0), n=(1, 0, 3), h=(-13, 7, 4), j=2, o=(32, 0, 0)), rz(0, -.22, -.11)), (1.95, K(c=(-3, 0, 0), n=(-6, 0, 0), h=(9, 0, 0), j=1, o=(-46, 0, 0), r=(-10, 0, 0)), rz(0, .10, -.08)), (2.45, K(c=(1, 0, -5), n=(12, 0, -22), h=(6, 6, -16), j=2, o=(-30, 0, 0), r=(-10, 0, 0)), rz(-.03, .12, -.09)), (3.05, K(c=(1, 0, -4), n=(11, 0, -17), h=(6, 4, -12), j=2, o=(-20, 0, 0)), rz(-.03, .11, -.09)), (3.6, PE, rz(0, 0, 0))])(t)
    return soma(p, K(f=(6 * e * S(t * 6.5), 0, 5 * e * S(t * 3.1)), h=(1.5 * e * S(t * 3.2), 0, 0))), r
fareja = quatro(fareja_, patas(fr=[(0, (0, 0, 0)), (.50, (0, 0, 0)), (.82, (0, -.28, 0)), (1.66, (0, -.28, 0)), (1.94, (0, .10, 0)), (3.2, (0, .10, 0)), (3.45, (0, 0, 0))], fl=[(0, (0, 0, 0)), (1.90, (0, 0, 0)), (2.16, (0, .10, 0)), (3.3, (0, .10, 0)), (3.55, (0, 0, 0))]), dur=3.6)
# ---- morte: joga a cabeça, um joelho, tenta se erguer, os dois joelhos, olha para quem o matou, e tomba de lado
MF, MT = (0, .16, .20), (0, -.12, .16)
morre = quatro(arfa(chaves([(0, PE, rz(0, 0, 0)), (.14, K(T=(-5, 0, 0), c=(-8, 5, 5), n=(-28, 12, 14), h=(-16, 14, 8), j=30, o=(-40, 0, 0), r=(50, 0, 0)), rz(.05, .14, -.02), 'freia'), (.55, K(q=(0, 4, 0), c=(5, 6, 4), n=(12, 6, -8), h=(4, 6, -6), j=14, o=(-20, 0, 0)), rz(.12, .06, -.14)), (.98, K(T=(9, 0, 0), D=(0, 4, 0), c=(6, 5, 0), n=(4, 8, 6), h=(-2, 8, 4), j=12, o=(10, 0, 0)), rz(.10, -.06, -.26), 'acel'), (1.50, K(T=(4, 0, 0), D=(0, 2, 0), c=(-4, 0, 0), n=(-16, 0, -8), h=(-10, 0, -4), j=26, o=(-40, 0, 0), r=(20, 0, 0)), rz(.04, .0, -.20)), (2.02, K(T=(13, 0, 0), q=(-6, 0, 0), c=(5, 0, 0), n=(4, 0, 4), h=(-3, 0, 0), j=10, o=(20, 0, 0), r=(-10, 0, 0)), rz(0, -.10, -.36), 'acel'), (2.55, K(T=(13, 0, 0), q=(-6, 0, 0), c=(-3, 0, 0), n=(-22, 0, 0), h=(-12, 8, 0), j=5, o=(28, 0, 0), r=(-10, 0, 0)), rz(0, -.10, -.35)), (3.05, K(T=(13, 0, 0), q=(-6, 0, 0), c=(-2, 0, 0), n=(-18, 0, 0), h=(-9, 10, 0), j=4, o=(24, 0, 0), r=(-10, 0, 0)), rz(0, -.10, -.36)), (3.40, K(T=(11, 0, 0), D=(0, -10, 0), q=(-6, 0, 0), c=(4, 0, 0), n=(6, 0, 0), h=(-2, 0, 0), j=6, o=(0, 0, 0)), rz(0, -.08, -.42)),
    (3.92, K(D=(0, -82, 0), l=(3, 0, 0), c=(3, 0, 5), n=(6, 0, 10), h=(2, 0, 8), j=16, o=(20, 0, 0)), rz(-.06, 0, .06), 'acel'), (4.05, K(D=(0, -77, 0), l=(3, 0, 0), c=(2, 0, 2), n=(0, 0, -6), h=(-4, 0, -8), j=18, o=(-20, 0, 0)), rz(-.07, 0, .09), 'freia'), (4.22, K(D=(0, -83, 0), l=(3, 0, 0), c=(3, 0, 4), n=(5, 0, 7), h=(2, 0, 6), j=9, o=(6, 0, 0)), rz(-.07, 0, .05), 'acel'), (4.7, K(D=(0, -83, 0), l=(4, 0, 0), c=(1, 0, 3), n=(1, 0, 6), h=(-1, 0, 5), j=12), rz(-.07, 0, .055)), (5.4, K(D=(0, -83, 0), l=(5, 0, 0), c=(5, 0, 4), n=(9, 0, 7), h=(5, 0, 6), j=7, o=(-8, 0, 0)), rz(-.07, 0, .045))]), 1.0, 3.3, .9),
    patas(fl=[(0, (0, 0, 0)), (.36, (0, 0, 0)), (.54, (.16, -.06, 0)), (.70, (.16, -.06, 0)), (.96, (.10, .40, .015), 84), (3.42, (.10, .40, .015), 84), (3.85, MF, 60, 1), (4.05, (0, .06, .14), 46, 1), (5.4, (0, .14, .16), 54, 1)], fr=[(0, (0, 0, 0)), (.18, (0, 0, 0)), (.40, (-.10, .05, 0)), (1.74, (-.10, .05, 0)), (2.0, (-.04, .40, .015), 84), (3.26, (-.04, .40, .015), 84), (3.42, (.05, .38, .48), 84, 1), (3.62, (.04, .34, .44), 80, 1), (3.82, (0, .30, .20), 70, 1), (5.4, (0, .20, .08), 60, 1)], tl=[(0, (0, 0, 0)), (.60, (0, 0, 0)), (.82, (.12, -.10, 0)), (3.36, (.12, -.10, 0)), (3.80, MT, 20, 1), (4.02, (0, .02, .06), 14, 1), (5.4, (0, -.08, .10), 24, 1)], tr=[(0, (0, 0, 0)), (1.10, (0, 0, 0)), (1.32, (-.10, .04, 0)), (3.40, (-.10, .04, 0)), (3.86, (0, -.20, .08), 24, 1), (5.4, (0, -.20, .08), 24, 1)]), dur=5.4)

CL = dict(raspa=(1.3, raspa), freia=(1.2, freia), presada=(1.6, presada_), gancho=(1.2, gancho), giro=(1.65, giro), coice=(1.6, coice), pisao=(2.0, pisao), sacode=(2.2, sacode), urro=(2.3, urro), curva=(1.0, curva), volta=(.98, volta), redeas=(4.6, redeas), aberto=(2.8, aberto), tonto=(4.2, tonto), dor=(.55, dor), levanta=(2.6, levanta), fareja=(3.6, fareja), morre=(5.4, morre))
anims = dict(idle=idle, walk=walk, corre=corre, galope=galope, re=re, lado=lado, gira=gira, deitado=(3.8, 1, deitado), **{n: (d, 0, f) for n, (d, f) in CL.items()}); anims['alerta'] = (2.3, 0, urro)
# espelhados no jogo (web/inimigos/montaria.js): ganchoD giroD ladoE giraD curvaE voltaD

def confere():
    """focinho, presas e barriga dentro do chão? patas que não alcançam? onde passa a ponta da presa?"""
    PT = dict(focinho=('snout', tuple(cab(1.34, 0, -.05))), queixo=('jaw', tuple(cab(1.1, 0, -.23))), presa=('jaw', (.37, -1.80, 1.1)), barriga=('chest', (0, -.3, .62)), peito=('chest', (0, -.62, .70)), lombo=('hips', (0, .9, .9)), joelhoL=('fore.L', (.36, -.62, .60)), joelhoR=('fore.R', (-.36, -.62, .60)), jarreteL=('shin.L', (.33, 1.18, .55)), jarreteR=('shin.R', (-.33, 1.18, .55)), cascoL=('hand.L', (.36, -.60, .0)), cascoR=('hand.R', (-.36, -.60, .0)), cotoL=('fore.L', tuple(E.b['fore.L'][1])), cotoR=('fore.R', tuple(E.b['fore.R'][1])))
    for n, a in anims.items():
        d, _, f = a[:3]; mi = {}; N = 40
        for i in range(N + 1):
            p, r = f(d * i / N); P, Q = E.fk(p, r)
            for k, (o, x) in PT.items(): z = (P[o] + Q[o] @ (V(*x) - E.b[o][1]))[2]; mi[k] = min(mi.get(k, (9, 0)), (round(float(z), 2), round(d * i / N, 2)))
        print('##', n, ' '.join(f'{k}={v[0]}@{v[1]}' for k, v in mi.items() if v[0] < (-.03 if k[:5] in ('casco', 'cotoL', 'cotoR') else .02)))
    for n in ('presada', 'gancho', 'giro', 'coice', 'pisao'):
        d, _, f = anims[n]; o, x = (('foot.L', (.33, .84, .05)) if n == 'coice' else ('hand.L', (.36, -.6, .05)) if n == 'pisao' else ('jaw', (0, -1.80, 1.1)))
        print('##', n, 'x,-y,z:', ' '.join(f'{t:.2f}:({q[0]:.1f},{-q[1]:.1f},{q[2]:.1f})' for t in np.arange(.4, d, .06) for q in [E.ponto(*f(t), o, x)]))
def enxuga(nome, passo):
    """reamostra os clipes lentos em menos quadros por segundo: o motor interpola"""
    c = os.path.join(OUT, nome + '.json'); d = json.load(open(c)); d['anims'].pop('alerta', None)
    for n, fps in passo.items():
        a = d['anims'][n]; N = a['n']; M = max(4, round(a['d'] * fps))
        if M >= N: continue
        def re_(v, k):
            v = np.array(v).reshape(-1, k); u = np.linspace(0, N, M + 1); i = np.minimum(u.astype(int), N - 1); f = (u - i)[:, None]; p, q = v[i], v[i + 1]
            if k == 4: q = q * np.where((p * q).sum(1, keepdims=True) < 0, -1, 1)
            r = p * (1 - f) + q * f; r = r / np.linalg.norm(r, axis=1, keepdims=True) if k == 4 else r; return [round(float(x), 4) for x in r.ravel()]
        a['q'] = {k: re_(q, 4) for k, q in a['q'].items()}; a['r'] = re_(a['r'], 3); a['n'] = M
    json.dump(d, open(c, 'w'), separators=(',', ':')); print('##', nome, 'json', os.path.getsize(c) // 1024, 'KB', {k: v['n'] for k, v in d['anims'].items()})
if __name__ == '__main__':
    if os.environ.get('SO_CONFERE'): confere(); sys.exit()
    confere(); build('montaria', parts(), bones, 768, anims=anims, ao_dist=.6, expo=.175); enxuga('montaria', dict(idle=8, deitado=7, levanta=16, fareja=14, aberto=17, tonto=17, redeas=17, morre=17, re=14, lado=14))
