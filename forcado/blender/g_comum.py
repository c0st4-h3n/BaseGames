"""Peças e pinturas que as formas do garfo dividem (g_guerra, g_ferrao, g_candelabro) e que os braços também usam.
Convenção da arma: cabo em z, origem na pegada da mão direita, dentes abertos em x, a face que o jogador vê é -y.
A mão esquerda corre no cabo de -.40 a +.46: nesse trecho nada pode passar de uns 3 cm de raio.
Na guarda o jogador vê a cabeça da arma por trás e por baixo: na tela, "para cima" é .6 z - .74 y. Por isso os dentes fazem concha para o jogador (pontas em -y), como num forcado de verdade segurado com a concha para cima, e as velas se inclinam para ele."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *; from mats import *

# ------------------------------------------------------------------ malhas
def tubo(name, pts, r, n=6, bone='r', paint='ferro', front=(0, -1, 0), side=None, closed=False, twist=0., tampa=True, **kw):
    """tubo por um caminho qualquer, sem torcer quando ele desce ou fecha um laço. r: raio, (rx, ry) ou lista. ry fica na direção de `front` (u = .5); rx, de lado (u = .25 e .75).
    side: em vez de front, fixa o eixo de lado (bom para dedos que dão a volta). twist: graus somados do começo ao fim. closed: laço."""
    C = [V(*p) for p in pts]; m = len(C); rr = r if isinstance(r, list) else [r] * m; rr = [q if isinstance(q, (tuple, list)) else (q, q) for q in rr]; tw = twist if isinstance(twist, (list, tuple)) else [twist * i / max(1, m - 1) for i in range(m)]
    vs, ix, bs = [], [], []
    for i in range(m):
        a, b = (C[(i - 1) % m], C[(i + 1) % m]) if closed else (C[max(i - 1, 0)], C[min(i + 1, m - 1)]); t = b - a; t = t / (np.linalg.norm(t) + 1e-12); w = bone[i] if isinstance(bone, list) else bone; w = {w: 1.} if isinstance(w, str) else w
        if side is not None: X = V(*side); X = X - t * t.dot(X); X /= np.linalg.norm(X); F = np.cross(X, t)
        else:
            F = V(*front); F = F - t * t.dot(F)
            if np.linalg.norm(F) < 1e-3: F = V(0, 0, 1) - t * t[2]
            F /= np.linalg.norm(F); X = np.cross(t, F)
        if rr[i][0] <= 1e-6: ix.append([len(vs)] * (n + 1)); vs.append(C[i]); bs.append(w); continue
        row = []
        for j in range(n): q = 2 * math.pi * (j / n - .5) + rad(tw[i]); row.append(len(vs)); vs.append(C[i] + X * rr[i][0] * math.sin(q) + F * rr[i][1] * math.cos(q)); bs.append(w)
        ix.append(row + [row[0]])
    seg = m if closed else m - 1; L = [0.]
    for i in range(seg): L.append(L[-1] + np.linalg.norm(C[(i + 1) % m] - C[i]) + abs(rr[i][0] - rr[(i + 1) % m][0]) * .5 + 1e-4)
    fs, uv, dup = [], [], []
    for i in range(seg):
        A, B = ix[i], ix[(i + 1) % m]; v0, v1 = L[i] / L[-1], L[i + 1] / L[-1]
        for j in range(n):
            f = [A[j], A[j + 1], B[j + 1], B[j]]; u = [(j / n, v0), ((j + 1) / n, v0), ((j + 1) / n, v1), (j / n, v1)]
            if A[0] == A[1]: u[0] = ((j + .5) / n, v0); del f[1], u[1]
            elif B[0] == B[1]: u[2] = ((j + .5) / n, v1); del f[3], u[3]
            fs.append(f); uv.append(u); dup.append(False)
    if tampa and not closed:
        for k, v in ((0, .01), (m - 1, .99)):
            if ix[k][0] != ix[k][1]: f = ix[k][:n]; fs.append(f[::-1] if k == 0 else f); uv.append([(((n - 1 - j) if k == 0 else j) / n, v) for j in range(n)]); dup.append(True)
    per = np.mean([math.pi * (3 * (a + b) - math.sqrt((3 * a + b) * (a + 3 * b))) for a, b in rr if a > 1e-6]); return Part(name, vs, fs, uv, (per, L[-1]), bs, paint, dup=dup, **kw)
def repete(ps):
    """várias peças de mesma topologia usando o mesmo pedaço de textura (a primeira é a pintada)"""
    for q in ps[1:]: q.share = ps[0]; q.dup = [True] * len(q.f)
    return ps
def arco(cx, cz, r, a0, a1, n, y=0., rz=None): return [(cx + r * math.sin(rad(a)), y, cz + (rz or r) * math.cos(rad(a))) for a in np.linspace(a0, a1, n)]
def espelha(pts, s): return [(x * s, y, z) for x, y, z in pts]
def cabo(z0, z1, r, torto=.008, n=7, col='#7a5232', paint='wood', fase=0., seg=4, **kw):
    zs = np.linspace(z0 + .008, z1 - .004, seg); P = [((torto * math.sin(z * 5.3 + fase) if z0 + .02 < z < z1 - .08 else 0), torto * .4 * math.sin(z * 4 + fase * 2) if z < z1 - .08 else 0, z) for z in zs]
    return tubo('cabo', [(P[0][0], P[0][1], z0)] + P + [(P[-1][0], P[-1][1], z1)], [0] + [r * (1 + .05 * math.sin(i * 2.4 + fase)) for i in range(seg)] + [0], n=n, paint=paint, col=col, **kw)
def cone(name, at, d, h, r, n=4, meio=None, bend=(0, 0, 0), **kw):
    """espinho, prego, tufo de pelo. r = raio ou (largo, fino). bend = desvio da ponta em m"""
    at, d = V(*at), V(*d) / np.linalg.norm(d); r = r if isinstance(r, tuple) else (r, r); b = V(*bend)
    if meio: return tubo(name, [at, at + d * h * .45 + b * .3, at + d * h + b], [r, (r[0] * meio, r[1] * meio), 0], n=n, tampa=False, **kw)
    return tubo(name, [at, at + d * h + b], [r, 0], n=n, tampa=False, **kw)
def gola(name, z, r, nq, comp, larg, paint, abre=.8, var=.3, n=3, semente=1, queda=-1., fase=0., fino=.35, meio=None, **kw):
    """coroa de tufos (cerdas, penas) em volta do pescoço, caindo para o cabo"""
    g = np.random.default_rng(semente); P = []
    for i in range(nq):
        a = 2 * math.pi * (i + fase + g.uniform(-.2, .2)) / nq; o = V(math.sin(a), -math.cos(a), 0); d = o * abre + V(0, 0, queda * g.uniform(.7, 1.2)); h = comp * g.uniform(1 - var, 1 + var)
        P.append(cone(f'{name}{i}', o * r * .8 + V(0, 0, z + g.uniform(-.012, .012)), d, h, (larg, larg * fino), n=n, meio=meio, bend=(0, 0, -.02 * h / .1 * (1 if queda < 0 else -1)), front=tuple(o), paint=paint, **kw))
    return repete(P)

def fita(name, pts, w, paint='tira', **kw):
    """tira de pano ou couro solta (chata, fechada dos dois lados)"""
    return tubo(name, pts, [(w * (1 - .25 * i / (len(pts) - 1)), .0016) for i in range(len(pts))], n=4, paint=paint, angle=30, **kw)
def faz(nome, f, estagios=4, size=256, **kw):
    """constrói nome1..nome4. SO=34 no ambiente constrói só os estágios 3 e 4"""
    so = os.environ.get('SO', '')
    for s in range(1, estagios + 1):
        if so and str(s) not in so: continue
        P = f(s); build(f'{nome}{s}', P, None, size.get(s, 256) if isinstance(size, dict) else size, ground=False, ao_dist=.15, **kw); q = np.concatenate([p.v for p in P]); print(f'## {nome}{s}: ponta z={q[:, 2].max():.3f} base z={q[:, 2].min():.3f} largura={np.ptp(q[:, 0]):.3f}', flush=True)

# ------------------------------------------------------------------ pinturas
@painter
def ferro(c, tint='#7a827c', rust=.5, seed=0, **kw):
    """ferro de forja: manchas grandes e riscos ao comprido (o metal() do kit é granulado demais numa peça de 3 cm vista de perto)"""
    metal(c, tint, rust, seed=seed, **kw); C = c.C.copy(); t = rgb(tint); n = c.noise((11, 11, 7), 3, seed + 31); s = c.streak(20, 5, 3, seed + 32); c.C = np.tile(t, (len(c.u), 1)) * (.18 + 1.5 * sm(.30, .72, n * .55 + s * .45))[:, None]
    r = sm(.60 - rust * .22, .74 - rust * .22, c.noise((13, 13, 9), 4, seed + 41)); c.over(rgb('#7a4022') * (.35 + 1.2 * c.noise(26, 3, seed + 2)[:, None]), r * .9); c.C = C * .38 + c.C * .62; c.dark(sm(.66, .82, c.streak(30, 2.5, 2, seed + 50)), .6)
@painter
def fio(c, tint='#8c9690', rust=.4, corte=.7, seed=0, eixo=True, **kw):
    """lâmina de seção em losango: fio claro nas duas quinas, nervura escura no meio, ferrugem na raiz"""
    ferro(c, tint, rust, seed=seed, **kw); e = np.minimum(np.abs(c.u - .25), np.abs(c.u - .75)) * c.w; w = c.w * .055; k = c.noise((60, 60, 60), 2, seed + 3)
    c.over(np.clip(rgb(tint) * 1.75, 0, 1), sm(w, w * .25, e + (k - .5) * w * 1.1) * corte); m = np.minimum(c.u % 1, np.minimum(np.abs(c.u - .5), np.abs(c.u - 1))) * c.w
    if eixo: c.dark(sm(c.w * .05, 0, m), .35)
    c.over(rgb('#4a2a1c') * (.5 + c.noise(30)[:, None]), sm(.28, .0, c.v) * sm(.40, .60, c.noise(22, 3, seed + 6)) * .8)
@painter
def tira(c, col='#4a3f52', col2=None, passo=.034, incl=.5, seed=0, suja=.5, k=.55):
    """tira de pano enrolada torto: borda gasta em cima de cada volta, sombra curta onde uma entra debaixo da outra"""
    w = (c.noise(7, 3, seed) - .5) * 2.4; f = (c.t / passo + c.u + incl * np.sin(2 * math.pi * c.u + seed) + w) % 1; a = rgb(col); c.col(rgb(col2) if col2 else a * .45, a * 1.4, sm(.3, .7, c.noise(16, 4, seed))); c.mul(c.detail('Fabric030', 5, .7)); c.mul(1 - k * .5 + k * f); c.dark(sm(.10, .02, f), .8 * k + .15); c.over(rgb(col) * 1.9, sm(.88, .97, f) * .35); c.H += .004 * f; c.mul(.75 + .5 * c.noise((90, 90, 20), 2, seed)); blotch(c, 26, 1., seed)
    c.over(rgb('#2a1c14'), sm(.50, .70, c.noise(12, 3, seed + 8)) * suja)
@painter
def cerda(c, col='#3a2a20', ponta='#a08058', seed=0):
    """pelo de javali: raiz escura, ponta gasta"""
    c.col(rgb(col) * .55, rgb(ponta), sm(.35, 1., c.v + (c.streak(60, 3, 2, seed) - .5) * .9)); c.mul(.45 + 1.1 * c.streak(110, 4, 2, seed + 2)); c.dark(sm(.18, .0, c.v), .7)
@painter
def javali(c, col='#4c3324', seed=0, costura=None, faixas=0, k=1.):
    """couro grosso com pelo raspado: riscos curtos, cicatrizes claras, costura em x"""
    leather(c, col, seed); s = c.streak(90, 22, 2, seed + 4); c.mul(.62 + .76 * s); n = c.noise(16, 3, seed + 11); c.over(rgb('#1a100c'), sm(.52, .66, n) * .75 * k); c.over(rgb('#a5825a') * (.6 + .6 * s[:, None]), sm(.045, .0, np.abs(c.noise(9, 3, seed + 5) - .5)) * .55)
    if faixas: f = c.v * faixas % 1; c.H += .008 * f; c.dark(sm(.14, .0, f), .85); c.mul(1 + .45 * sm(.80, .97, f))
    for u in costura or ():
        d = ((c.u - u + .5) % 1 - .5) * c.w; q = (c.t / .022) % 1 - .5; c.dark(sm(.010, .004, np.abs(d)), .55); x = np.abs(np.abs(d) - np.abs(q) * .022); c.over(rgb('#b9a272'), sm(.0036, .0014, x) * sm(.013, .010, np.abs(d)))
@painter
def ouro(c, seed=0, col='#a87224'):
    """ouro velho de presa: riscos ao comprido, sulcos pretos de sujeira, ponta gasta e clara"""
    a = rgb(col); c.col(a * .35, a * 1.45, c.noise(14, 4, seed)); c.mul(.6 + .8 * c.streak(34, 7, 3, seed)); c.over(rgb('#2a2412'), sm(.50, .68, c.noise(18, 4, seed + 5)) * .85); blotch(c, 24, .9, seed); c.over(rgb('#ffe9a0'), sm(.62, .74, c.streak(40, 5, 2, seed + 7)) * .55); c.dark(sm(.44, .30, c.streak(16, 3, 3, seed + 12)), .75); c.dark(sm(.30, .0, c.v), .6); c.over(rgb('#e8c878'), sm(.80, 1., c.v) * .5)
@painter
def cera(c, col='#cfc19a', seed=0, fuligem=.0):
    a = rgb(col); c.col(a * .55, a * 1.12, sm(.25, .75, c.noise(18, 3, seed))); s = c.streak(46, 6, 3, seed + 2); c.H += .008 * s; c.mul(.62 + .7 * s); c.dark(sm(.46, .30, s), .55); c.over(rgb('#5a4a2c'), sm(.55, .75, c.noise(14, 3, seed + 6)) * .6); c.dark(sm(1 - fuligem, 1., c.v) if fuligem else c.v * 0, .9)
@painter
def vela(c, k=.4, col='#d8caa0', tint='#5a5e58', seed=0):
    """aparador de ferro (até k) e vela (depois): cera clara escorrida, borda queimada"""
    cera(c, col, seed); c.mul(1.25); C = c.C.copy(); H = c.H.copy(); metal(c, tint, .6, seed=seed); c.mul(.45); f = sm(k - .02, k + .02, c.v + (c.streak(16, 1, 2, seed) - .5) * .34); c.over(C, f); c.H = c.H * (1 - f) + H * f; c.dark(sm(.03, .0, np.abs(c.v - k)), .5); c.over(rgb('#1a140c'), sm(.955, 1., c.v) * .9)
@painter
def chama(c, a='#0b5a34', b='#3fae66', nucleo='#c4e69a'):
    t = c.v; s = c.streak(9, 14, 3); c.col(rgb(b), rgb(a), sm(.35, .95, t + (s - .5) * .5)); c.over(rgb(nucleo), sm(.30, .08, np.abs(t - .30) + (s - .5) * .3)); c.dark(sm(.10, .0, t), .75); c.mul(.80 + .4 * s)
@painter
def raposa(c, col='#93481c', ponta='#e2d6ba', seed=0):
    """rabo de raposa: ferrugem, preto antes da ponta, ponta branca"""
    k = c.v + (c.streak(50, 4, 2, seed) - .5) * .22; c.col(rgb(col) * .5, rgb(col) * 1.4, c.streak(70, 7, 3, seed)); c.over(rgb('#1c0f0a'), sm(.48, .60, k) * .9); c.over(rgb(ponta), sm(.72, .80, k)); c.mul(.5 + 1. * c.streak(100, 9, 2, seed + 4)); c.dark(sm(.10, 0, c.v), .7)
@painter
def vitral(c, seed=0):
    """rosácea: oito pétalas de vidro sujo (âmbar, sangue, musgo), chumbo grosso entre elas"""
    x, y = (c.u - .5) * 2, (c.v - .5) * 2; r = np.hypot(x, y); a = (np.arctan2(x, y) / (2 * math.pi)) % 1; q = a * 8; i = np.floor(q).astype(int); f = np.abs(q % 1 - .5) * 2; am, sa, mu = rgb('#a3591a'), rgb('#5e1018'), rgb('#1f5a38')
    dentro = np.array([am, sa])[i % 2]; foraC = np.array([mu, sa])[((q + .5).astype(int)) % 2]; fora = r > .68; c.C = np.where(fora[:, None], foraC * .8, dentro * (.45 + 1.1 * sm(.75, .25, r))[:, None]); c.mul(.35 + 1.25 * c.noise(24, 3, seed)); c.over(rgb('#e8d890'), sm(.60, .78, c.noise(34, 2, seed + 2)) * sm(.7, .3, r) * .6)
    ch = np.minimum(np.minimum(np.abs(r - .68), np.abs(r - .97)), np.where(fora, f, 1 - f) * r * .39); c.C = np.where((ch < .06)[:, None], rgb('#0c0c0e') * (.5 + c.noise(50)[:, None]), c.C); c.dark(sm(.13, .06, ch), .6)
@painter
def pena(c, col='#17141f', brilho='#4b5a78', seed=0):
    d = np.minimum(np.abs(c.u - .5), np.minimum(c.u, 1 - c.u)) * 4; g = np.sin((c.v * 26 + d * 5) * 2 * math.pi) * .5 + .5; c.col(rgb(col), rgb(brilho), sm(.3, 1., g * c.noise(20, 3, seed) * 1.5)); c.over(rgb('#b8ab8c'), sm(.16, .05, d) * sm(.85, .5, c.v)); c.dark(sm(.75, 1., d), .5); c.mul(.7 + .6 * c.streak(40, 6, 2, seed))
@painter
def vidro(c, col='#120d22', luz='#6d5aa6', fio_='#d6cdf6', seed=0, passo=.030):
    """vidro escuro lascado: facetas grandes quase pretas, uma ou outra acesa, quina viva clara"""
    lado = np.floor(c.u * 4); d = np.abs(c.u * 4 % 1 - .5) * 2; q = c.t / passo + d * .9 * np.where(lado % 2 == 0, 1, -1) + fbm(c.p * 14 + seed, 2) * 1.6; i = np.floor(q); f = q % 1; h = _t[((i.astype(int) * 131 + lado.astype(int) * 37 + 7 + seed) & 4095)]
    c.col(rgb(col) * .5, rgb(col) * 2.2, h); c.over(rgb(luz), sm(.70, .95, h) * (.25 + .75 * f)); c.mul(.7 + .6 * f); c.over(rgb(fio_), sm(.07, .02, np.minimum(f, 1 - f)) * .28 * (h > .4)); e = np.minimum(np.abs(c.u - .25), np.abs(c.u - .75)) * c.w
    c.over(rgb(fio_), sm(c.w * .055, c.w * .012, e) * (.30 + .70 * c.noise(40, 2, seed))); c.mul(.75 + .5 * c.noise(60, 2, seed + 1)); c.H += .004 * f
_t = np.random.default_rng(11).random(4096)
