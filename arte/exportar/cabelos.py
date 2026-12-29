"""Cabelos do personagem: bolotas e rolinhos grudados num casco. Cada um sai inteiro e em versao `_chapeu`, amassada e cortada
no aro do chapeu, para nenhum fio furar a copa. Tudo na cor `tinge`: o jogo pinta com a cor escolhida."""
from personagem import *


# aro comum a todos os chapeus: inclinado para tras, com a origem no meio da testa
INCLINA = 20
ARO = np.array(Matrix.Translation(V((0, H * .16, CZ + H * .52))) @ Matrix.Rotation(R(-INCLINA), 4, 'X')); DO_ARO = np.linalg.inv(ARO)


def P_(x, y, z): return V(rosto(x, y, z))


FRENTE = np.array([0, -.507, .862])         # do alto da nuca para a testa
LINHA = (0, 28, 46, 66, 84, 102, 140, 180)      # em volta da cabeca: testa, tempora, costeleta, orelha, nuca


def tirar(p, *a, **k): p = V(p); return p if p.length < 1e-9 else p.normalized()


def malha_aneis(aneis, fecha=None):
    """Costura aneis de pontos; um anel pode ter o dobro de lados do anterior (perto do polo sobra triangulo)."""
    v, t, ini = [], [], []
    for x in aneis: ini.append(len(v)); v += [tuple(q) for q in x]
    for x, y, i, j in zip(aneis, aneis[1:], ini, ini[1:]):
        n, m = len(x), len(y)
        for k in range(max(n, m) if n in (1, m) or m == 1 else n):
            if n == 1: t.append((i, j + k, j + (k + 1) % m))
            elif m == 1: t.append((i + k, j, i + (k + 1) % n))
            elif n == m: a, b = i + k, i + (k + 1) % n; c, d = j + k, j + (k + 1) % n; t += [(a, c, d), (a, d, b)]
            else: a, b = i + k, i + (k + 1) % n; c, d, e = j + 2 * k, j + 2 * k + 1, j + (2 * k + 2) % m; t += [(a, c, d), (a, d, b), (b, d, e)]
    return v, t


def virar(v, t, centro):
    """Todo triangulo olhando para fora do centro."""
    v = np.asarray(v, float); t = np.asarray(t, int); a = v[t]; m = np.einsum('ij,ij->i', np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]), a.mean(1) - centro); return t[:, ::-1] if (m > 0).sum() < (m < 0).sum() else t


def casco(g=.07, frente=106, tempora=100.5, costeleta=105, nuca=99, n=32, nome='casco', beira=((.965, .9), (1.0, .5), (1.012, -.35)), grosso=None, passo=12.5):
    """A touca de massa que todo cabelo tem por baixo, com a linha do cabelo limpa: testa, tempora, costeleta e nuca (em graus a partir da nuca).
    `grosso(direcao)` engorda a touca; os triangulos ficam do mesmo tamanho na touca toda, para o contorno sair redondo de perto."""
    ang = (frente, frente, tempora, tempora, costeleta, 98.5, nuca, nuca); k = max(3, round(beira[0][0] * 102 / passo)); lin = [(beira[0][0] * i / k, 1) for i in range(1, k)] + list(beira); aneis = [[NUCA * (1 + g + (grosso(V(NUCA)) if grosso else 0))]]
    for i, (q, e) in enumerate(lin):
        m = n // 4 if i == 0 else n // 2 if i == 1 else n; x = []
        for j in range(m):
            f = 360 * j / m; th = R(np.interp(abs((f + 180) % 360 - 180), LINHA, ang) * q); d = NUCA * math.cos(th) + (FRENTE * math.cos(R(f)) + np.array([1, 0, 0]) * math.sin(R(f))) * math.sin(th)
            orelha = math.acos(min(1, (abs(d[0]) * .97 - d[1] * .024 - d[2] * .05) / .972)); fino = max(0, g - .03) * math.exp(-(orelha / .27) ** 2)      # rente em volta da orelha: ela sai inteira
            x.append(d * (1 + (grosso(V(d)) + g if grosso else g - fino) * e))
        aneis.append(x)
    v, t = malha_aneis(aneis); d = np.array(v); d /= np.linalg.norm(d, axis=1)[:, None]; v = np.array(v) * (H, H * .95, H * .98) + (0, 0, CZ); t = virar(v, t, np.array([0, 0, CZ])); p = Prim(v, t, 'tinge', nome, 0, 180, cn=normais(v, t))
    # textura aberta a partir da nuca: uma folha so, sem emenda no meio da cabeca
    lado = np.array([1., 0, 0]); th = np.arccos(np.clip(d @ NUCA, -1, 1)); f = np.arctan2(d @ lado, d @ FRENTE); c, q = np.cos(f)[:, None], np.sin(f)[:, None]; raio = (FRENTE * c + lado * q) * np.cos(th)[:, None] - NUCA * np.sin(th)[:, None]
    p.uv = np.stack([H * th * q[:, 0] + .37, 1 + H * th * c[:, 0] + .21], 1)[t]; p.tg = (raio * q + (lado * c - FRENTE * q) * c)[t]; return p


def liso(pts, k):
    """Passa uma curva macia pelos pontos (cada ponto pode levar o raio junto): k pedacos entre um e outro."""
    p = [np.array(x, float) for x in pts]; p = [2 * p[0] - p[1]] + p + [2 * p[-1] - p[-2]]; out = []
    for i in range(1, len(p) - 2):
        for j in range(k): t = j / k; out.append(.5 * (2 * p[i] + (p[i + 1] - p[i - 1]) * t + (2 * p[i - 1] - 5 * p[i] + 4 * p[i + 1] - p[i + 2]) * t * t + (3 * p[i] - p[i - 1] - 3 * p[i + 1] + p[i + 2]) * t ** 3))
    return out + [p[-2]]


def fita(pts, r1, r2=None, cor='tinge', nome='rolo', achata=1., eixo=(0, 1, 0), lado_n=None, k=1):
    """Um rolinho so, liso, com o raio variando ao longo do caminho (r = numero, par ou lista) e a ponta redonda."""
    pts = [V(p) for p in pts]; raios = r1 if isinstance(r1, (list, tuple)) else [r1 + ((r1 if r2 is None else r2) - r1) * i / (len(pts) - 1) for i in range(len(pts))]
    if k > 1: q = liso([(*p, r) for p, r in zip(pts, raios)], k); pts, raios = [V(x[:3]) for x in q], [max(.004, float(x[3])) for x in q]
    n = lado_n or max(5, lados(max(raios))); v, t = [], []
    dirs = [(b - a).normalized() for a, b in zip(pts, pts[1:])]; tg = [dirs[0]] + [(a + b).normalized() for a, b in zip(dirs, dirs[1:])] + [dirs[-1]]
    lado = V((1, 0, 0)) if abs(tg[0].x) < .8 else V((0, 1, 0)); an = [(pts[0] - tg[0] * raios[0] * .7, tg[0], raios[0] * .70)] + list(zip(pts, tg, raios)) + [(pts[-1] + tg[-1] * raios[-1] * .7, tg[-1], raios[-1] * .70)]; e = V(eixo)
    v.append((pts[0] - tg[0] * raios[0])[:])
    for c, d, r in an:
        lado = (lado - d * lado.dot(d)).normalized(); o = d.cross(lado)
        for i in range(n):
            a = 2 * math.pi * i / n; q = (lado * math.cos(a) + o * math.sin(a)) * r; q -= e * q.dot(e) * (1 - achata); v.append((c + q)[:])
    v.append((pts[-1] + tg[-1] * raios[-1])[:]); k = len(an)
    for i in range(n):
        j = (i + 1) % n; t += [(0, 1 + j, 1 + i), (len(v) - 1, 1 + (k - 1) * n + i, 1 + (k - 1) * n + j)]
        for q in range(k - 1): a, b = 1 + q * n, 1 + (q + 1) * n; t += [(a + i, a + j, b + j), (a + i, b + j, b + i)]
    p = Prim(v, t, cor, nome, 0, 180, cn=np.zeros((len(t), 3, 3))); p.cn = normais(p.v, p.t); return p


def mecha(pts, larg, alto, segs=12, tiras=6, chao=1.0, nome='mecha', ponta=(.16, .16)):
    """Mecha grossa deitada na cabeca: so a casca de fora, macia, com as duas pontas arredondadas. `pts`, `larg` e `alto` em cabecas."""
    k = len(pts); par = lambda x: list(x) if isinstance(x, (list, tuple)) else [x] * k; q = np.array(liso([(*p, w, h) for p, w, h in zip(pts, par(larg), par(alto))], 16)); s = np.linspace(0, 1, len(q)); aneis = []
    ts = sorted({0., .25 * ponta[0], .6 * ponta[0], 1 - .6 * ponta[1], 1 - .25 * ponta[1], 1.} | set(np.linspace(ponta[0], 1 - ponta[1], segs - 5)))
    em = lambda t: np.array([np.interp(t, s, q[:, c]) for c in range(5)])
    for t in ts:
        x = em(t); d = tirar(em(min(1, t + .02))[:3] - em(max(0, t - .02))[:3]); c = V(x[:3]); up = c.normalized(); d = (d - up * d.dot(up)).normalized(); lado = d.cross(up); f = min(1., t / ponta[0], (1 - t) / ponta[1]); f = math.sqrt(max(0, 1 - (1 - f) ** 2))
        if f < 1e-6: aneis.append([up * (c.length - .02)]); continue
        aneis.append([(c + lado * x[3] * f * math.sin(a)).normalized() * ((c.length - .02) + (x[4] * f + .02) * math.cos(a) - .05 * (abs(math.sin(a)) > .99)) for a in np.linspace(-math.pi / 2, math.pi / 2, tiras + 1)])
    v, t, ini = [], [], []
    for x in aneis: ini.append(len(v)); v += [tuple(y) for y in x]
    for x, y, i, j in zip(aneis, aneis[1:], ini, ini[1:]):
        for k in range(tiras): t += [(i, j + k, j + k + 1)] if len(x) == 1 else [(i + k, j, i + k + 1)] if len(y) == 1 else [(i + k, j + k, j + k + 1), (i + k, j + k + 1, i + k + 1)]
    v = np.array(v) * (H, H * .95, H * .98) + (0, 0, CZ); t = virar(v, t, np.array([0, 0, CZ])); return Prim(v, t, 'tinge', nome, 0, 180, cn=normais(v, t))


def gomos(bolas, cor='tinge', centro=(0, .06, .06), nome='gomo', fino=1., raios=.68, aneis=None):
    """Bolas de massa encostadas umas nas outras. Cada uma sai so com a parte de fora, cortada bem na dobra com a vizinha: todo triangulo vai para o contorno.
    bolas = [(centro na cabeca, raio em cabecas, escala, giro)]"""
    B_ = []
    for c, r, *e in bolas: M = Euler([R(a) for a in (e[1] if len(e) > 1 else (0, 0, 0))]).to_matrix() @ Matrix.Diagonal(V(e[0] if e else (1, 1, 1))) * (r * H); B_.append((np.array(P_(*c)), np.array(M), np.linalg.inv(np.array(M))))
    base = (np.array([0, 0, CZ]), None, np.diag([1 / (H * .98), 1 / (H * .95 * .98), 1 / (H * .98 * .98)])); out = []; O = np.array(P_(*centro))
    dentro = lambda p, i: any(j != i and np.linalg.norm(I @ (p - c)) < 1 for j, (c, _, I) in enumerate(B_ + [base]))
    for i, (c, M, I) in enumerate(B_):
        r = abs(np.linalg.det(M)) ** (1 / 3); n = max(6, 2 * round(lados(r) * raios * fino / 2)); eixo = tirar(I @ (c - O)); x = tirar(eixo.cross(V((.3, .2, 1)))); y = eixo.cross(x); fim = []
        P = lambda th, a: c + M @ np.array(eixo * math.cos(th) + (x * math.cos(a) + y * math.sin(a)) * math.sin(th))
        if dentro(P(0, 0), i): continue
        for j in range(n):
            a = 2 * math.pi * j / n; fora = [th for th in range(0, 151, 5) if not dentro(P(R(th), a), i)]; fim.append(R(min(150, fora[-1] + 7)))
        fim = [max(fim)] * n      # ate o ultimo ponto que aparece; o que fica dentro da vizinha sai no corte
        m = max(3, round(max(fim) / R(aneis or 360 / max(8, lados(r) * fino)))); an = [[P(0, 0)]] + [[P(fim[j] * (q / m) ** .92, 2 * math.pi * j / n) for j in range(n)] for q in range(1, m + 1)]; v, t = malha_aneis(an); v = np.array(v); t = virar(v, t, c); nn = (v - c) @ I.T @ I; nn /= np.linalg.norm(nn, axis=1)[:, None]
        out.append(Prim(v, t, cor, nome, 0, 180, cn=nn[t]))
    return out


def lofte(niveis, n=22, cor='tinge', nome='massa'):
    """Massa que desce pelas costas: aneis deitados (z, meio y, meia largura, fundo atras, fundo na frente), em cabecas."""
    aneis = [[P_(math.sin(a) * rx, cy + (rb if math.cos(a) > 0 else rf) * math.cos(a), z) for a in 2 * math.pi * np.arange(n) / n] for z, cy, rx, rb, rf in niveis]; z, cy = niveis[-1][:2]
    v, t = malha_aneis(aneis + [[P_(0, cy, z - .03)]]); v = np.array([tuple(p) for p in v]); t = virar(v, t, v.mean(0)); cn = normais(v, t); e = (v - [0, 0, CZ]) / np.array([1, .95, .98]) ** 2; e /= np.linalg.norm(e, axis=1)[:, None]
    for q, peso in ((0, 1.), (1, .45)): m = (t >= q * n) & (t < (q + 1) * n); cn[m] = cn[m] * (1 - peso) + e[t[m]] * peso      # sai do casco sem degrau de luz
    return Prim(v, t, cor, nome, 0, 180, cn=cn / np.linalg.norm(cn, axis=2)[..., None])


def elastico(c, d, r, out, n=14):
    x = tirar(d.cross(V((.3, .2, 1)))); y = d.cross(x); v, t = malha_aneis([[c + d * z + (x * math.cos(a) + y * math.sin(a)) * r * k for a in 2 * math.pi * np.arange(n) / n] for z, k in ((-.034, .80), (0, 1.04), (.036, .80))])
    v = np.array([tuple(p) for p in v]); t = virar(v, t, np.array(c)); out.append(Prim(v, t, 'vermelho', 'elastico', 0, 180, cn=normais(v, t)))


# ------------------------------------------------------------------ os sete penteados (e o raspado)
def raspado(ch): return [casco(.030, 107, 101, 107, 99)]


def curto(ch):
    """Franja de bolotas e um redemoinho no alto."""
    b = [((x, -(.80 - abs(x) * .42), z), r, (1, .75, .85)) for x, z, r in ((-.62, .47, .33), (-.2, .56, .36), (.27, .55, .36), (.66, .44, .32))]
    if not ch: b += [((x, y, z), r, (1.15, 1.15, .56), (0, x * 40, 0)) for x, y, z, r in ((-.36, -.30, .84, .44), (.28, -.26, .88, .46), (-.04, .20, .98, .46))]
    return [casco(.085, n=28)] + gomos(b, raios=1.2 if ch else 1.0)


def cacheado(ch):
    """Bolas de tamanhos diferentes, bem juntas."""
    rn = random.Random(5); b = [((x, -math.sqrt(max(0, 1 - x * x - z * z)) * .95, z), r) for x, z, r in ((-.62, .55, .40), (.04, .72, .42), (.66, .52, .39))]
    aneis = [(-8, 5, .42, 110)] if ch else [(56, 3, .62, 180), (14, 5, .57, 112), (-26, 2, .52, 34)]
    for el, n, r, lim in aneis:
        for k in range(n):
            az = -lim + 2 * lim * (k + .5) / n if lim == 180 else -lim + 2 * lim * k / (n - 1); e = el + rn.uniform(-4, 4); b.append(((math.sin(R(az)) * math.cos(R(e)), .10 + math.cos(R(az)) * math.cos(R(e)), .10 + math.sin(R(e))), r * rn.uniform(.93, 1.07)))
    return [casco(.10, n=20, passo=17)] + gomos(b, centro=(0, .10, .10), raios=1.25 if ch else 1.15, aneis=28 if ch else 31)


def black(ch):
    """Uma nuvem redonda e macia, com ondas de massa apertada."""
    D = [V((math.sqrt(1 - z * z) * math.cos(k * 2.39996), math.sqrt(1 - z * z) * math.sin(k * 2.39996), z)) for k in range(26) for z in [1 - 2 * (k + .5) / 26]]
    def grosso(d): return .37 + .24 * max(0, d.z) + .18 * max(0, d.y) - .14 * max(0, -d.y) - .22 * max(0, -d.z) + .075 * (max(math.exp(-(d.angle(q) / .36) ** 2) for q in D) - .4)
    def baixo(d): z = ((DO_ARO @ np.array([*P_(*d), 1]))[2]) / H; k = min(1, max(0, (.14 - z) / .74)); return (.50 + .12 * max(0, d.y) - .16 * max(0, -d.y)) * k * k * (3 - 2 * k)      # com chapeu so estufa da aba para baixo
    return [casco(.02, 107, 102, 101, 98, n=36, grosso=baixo if ch else grosso, beira=((.87, 1), (.955, .93), (1.01, .70), (1.025, .38), (1.0, -.04)), passo=10)]


def trancas(ch):
    """Trancinhas rentes da testa a nuca e tres soltas, com bolinha de cor na ponta."""
    out = [casco(.035, 107, 104, 105, 99, n=22, passo=18)]
    for k in range(-2, 3):       # cada fileira e um arco que comeca na testa, passa pelo alto e desce na nuca
        x = k * .37; q = math.sqrt(1 - x * x); a0 = 40 if ch else -60
        out.append(mecha([(x * (1 - .10 * max(0, t) / 90), .06 + .99 * q * math.sin(R(t)), .05 + 1.0 * q * math.cos(R(t))) for t in np.linspace(a0, 94, 3 if ch else 6)], .155, .135, segs=7 if ch else 12, tiras=3, nome='fileira', ponta=(.05, .05) if not ch else (.1, .1)))
    for x, y, z0, dx, dy in ((1.02, .04, .06, .045, .0), (-1.02, .04, .06, -.045, .0), (.0, 1.02, -.20, .0, .06)):
        out.append(fita([P_(x + dx * i, y + dy * i, z0 - .155 * i) for i in range(5)], [H * r for r in (.20, .13, .19, .125, .17)], nome='tranca', lado_n=6))
        e = G('amarelo', 'bolinha'); e.bola(H * .125, P_(x + dx * 5.2, y + dy * 5, z0 - .80), irr=0); e.fim()
    return out


def franja(ch, lado=1, baixo=0., solta=0.):
    """Franja de uma mecha so, grossa e macia, penteada para um lado, com a ponta redonda; outra menor, por cima, acompanha."""
    s = lado; pts = [(-.80 * s, -.52, .46), (-.42 * s, -.80, .60 + baixo), (.06 * s, -.90, .57 + baixo), (.52 * s, -.80, .42 + baixo), (.84 * s, -.52, .16 + baixo * .5 - solta)]
    return [mecha(pts, [.17, .25, .28, .25, .17], [.12, .17, .19, .17, .12], segs=13, tiras=5)] + ([] if ch else [mecha([(-.52 * s, -.52, .80), (-.10 * s, -.66, .83), (.38 * s, -.62, .74), (.76 * s, -.42, .52)], [.17, .22, .22, .16], [.10, .14, .14, .10], segs=10, tiras=4)])


def coque(ch):
    c, r = (P_(0, 1.16, -.30), .36) if ch else (P_(0, .34, 1.32), .46); d = (c - P_(0, .1, .1)).normalized(); out = [casco(.075, n=28, passo=13)] + franja(ch, 1)
    out += gomos([((0, 1.16, -.30), .36, (1.1, .9, 1)) if ch else ((0, .34, 1.32), .46, (1.06, 1.06, .96))], raios=1.1, aneis=20); elastico(c - d * H * r * .80, d, H * r * .86, out)
    return out


def comprido(ch):
    """Cai atras dos ombros, com franja cheia de lado e uma mecha em cada lado do rosto."""
    out = [casco(.075, n=28, passo=13), lofte([(.44, 0, .990, .990, .30), (.16, .02, 1.078, 1.062, .32), (-.10, .08, 1.115, 1.025, .36), (-.36, .20, 1.14, .945, .42), (-.62, .34, 1.10, .82, .46), (-.98, .46, 1.0, .68, .44), (-1.26, .52, .82, .52, .36), (-1.40, .53, .48, .30, .22)])] + franja(ch, 1, .02)
    for s in (-1, 1): out.append(mecha([(s * .70, -.58, .60), (s * .96, -.42, .26), (s * 1.06, -.25, -.12), (s * 1.06, -.14, -.52)], [.20, .24, .24, .17], [.10, .13, .13, .10], segs=9, tiras=4, nome='lateral'))
    return out


def rabo(ch):
    out = [casco(.075, n=28, passo=13)] + franja(ch, -1)
    if ch: b, pts, rr = P_(0, 1.10, -.20), [P_(0, 1.08, -.18), P_(0, 1.36, -.36), P_(.04, 1.46, -.74), P_(.10, 1.36, -1.10)], [.19, .27, .24, .12]
    else: b, pts, rr = P_(0, 1.02, .78), [P_(0, 1.00, .76), P_(0, 1.44, .92), P_(.03, 1.74, .50), P_(.08, 1.78, -.06), P_(.16, 1.62, -.52)], [.20, .31, .33, .26, .13]
    d = (pts[1] - pts[0]).normalized(); out.append(fita(pts, [H * r for r in rr], nome='rabo', k=2, lado_n=10)); elastico(b + d * H * .10, d, H * .27, out); return out


CABELOS = dict(raspado=(raspado, 560, 460), curto=(curto, 930, 800), cacheado=(cacheado, 935, 800), black=(black, 900, 690), trancas=(trancas, 945, 780), coque=(coque, 925, 780), comprido=(comprido, 920, 775), rabo=(rabo, 920, 800))


# ------------------------------------------------------------------ o chapeu amassa o cabelo
FOLGA = .985            # raio que cabe em toda copa, em cabecas
CORTE = .17             # quanto o cabelo sobe por dentro da copa: o chapeu pode levantar 3 cm sem abrir buraco


def amassar(ps):
    out = []
    for p in ps:
        v = np.c_[p.v, np.ones(len(p.v))] @ DO_ARO.T[:, :3]; z = v[:, 2] / H; r = np.hypot(v[:, 0], v[:, 1]) / H; lim = np.where(z > 0, FOLGA, FOLGA - z * 1.5); k = np.minimum(1, lim / np.maximum(r, 1e-6))
        w = np.c_[v[:, :2] * k[:, None], np.minimum(v[:, 2], CORTE * 1.6 * H), np.ones(len(v))]; q = p.copia(~(z[p.t] > CORTE).all(1))
        if not len(q.t): continue
        q.v = (w @ ARO.T)[:, :3]
        if (k < .999).any(): q.cn = np.where((k[q.t] < .999).any(1)[:, None, None], normais(q.v, q.t), q.cn)
        out.append(q)
    return out


def modelo(nome, ch):
    fn, lim, lim_ch = CABELOS[nome]; return peca([('cabeca', fn, ch)], lim_ch if ch else lim, corte=amassar if ch else None, raios=240, minimo=8 if nome != 'trancas' else 6)


def exportar(arq, corpo, so=None):
    for n in CABELOS:
        for ch in (False, True):
            if so is None or n in so: arq.malha('Cabelo_' + n + ('_chapeu' if ch else ''), modelo(n, ch), corpo)
