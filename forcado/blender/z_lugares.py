"""Lugares do mundo aberto: as quatro portas ainda fechadas, Cardal e os marcos do caminho. Um arquivo por lugar: web/assets/m_<peca>.json (formato na última seção de ARQUITETURA.md).
Uso: ferramentas/bl.sh z_lugares          todos
     LUG="cardal moinho" ferramentas/bl.sh z_lugares      só esses. LUG=texturas refaz as t_lug_*
Medidas do Blender: a origem é o centro do lugar no chão e quem chega vem de -Y (o +Z do jogo). O chão é do mundo e fica em zero: aqui ninguém desenha terreno, só pisos finos por cima dele.
Paredes descem abaixo de zero porque em volta do lugar o terreno cai. Toda porta é um recinto fechado: não há como dar a volta e entrar."""
import sys, os, base64, tempfile; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from z_comum import *
DESTINO = cena.OUT; cena.hgt = lambda x, y: np.zeros(np.shape(np.asarray(x, float) + np.asarray(y, float)))          # chão plano
SEM = SEM_AO + ('lug_vitral', 'lug_placas', 'lug_olhos', 'cou_brilho', 'cou_agua', 'lug_agua', 'z_brasao', 'z_selo')
CLAREIA = dict(z_osso=.6, z_tabua=.42, z_couro=.4, lug_vitral=1, ferro=.3)          # sombra mínima por material: folha de porta funda não pode sumir
# ================================================================== gravação
def novo(semente):
    G.clear(); COL.clear(); SEG.clear(); LUZ.clear(); MARCA.clear(); PIVO.clear(); PECA[0] = None; R.seed(semente); CFG.update(lim=(-2, 2, -2, 2), chao=None)
def salva(nome, chao=20, piso_ao=.34, teto=6000, amostras=24):
    """assa a sombra com um chão de mentira embaixo, tira o chão, clareia o que ficou enterrado e grava em binário (base64)"""
    if chao: xs = np.linspace(-chao, chao, 9); v = [(x, y, -.005) for y in xs for x in xs]; add('chao', v, [[j * 9 + i, j * 9 + i + 1, j * 9 + i + 10, j * 9 + i + 9] for j in range(8) for i in range(8)], [[(0, 0)] * 4] * 64, 30)
    tmp = tempfile.mkdtemp(); velho = cena.BLEND; cena.OUT = cena.BLEND = tmp
    try: exporta('m_' + nome, amostras, SEM)
    finally: cena.OUT, cena.BLEND = DESTINO, velho
    o = json.load(open(os.path.join(tmp, f'm_{nome}.json'))); o.pop('alt'); o['g'].pop('chao', 0); TP = dict(p='<i2', uv='<i2', i='<u2', n='i1', c='u1', g='i1'); tri = 0; ver = 0
    for m, g in o['g'].items():
        p = np.array(g['p']).reshape(-1, 3); c = np.array(g['c'], float); c = np.where(p[:, 1] < -3, np.maximum(c, piso_ao * 50), c) if chao else c; c = np.maximum(c, 50 * CLAREIA.get(m.split('|')[-1], 0)); g['c'] = np.clip(np.round(c), 0, 255); tri += len(g['i']) // 3; ver += len(p); q = np.array(g['uv']).reshape(-1, 2); g['uv'] = (q - np.round(q.min(0) / 200) * 200).ravel() if np.abs(q).max() > 30000 else q.ravel()
        for k in g: a = np.array(g[k]); t = np.dtype(TP[k]); lim = np.iinfo(t); assert a.min() >= lim.min and a.max() <= lim.max, (nome, m, k, a.min(), a.max()); g[k] = base64.b64encode(a.astype(t).tobytes()).decode()
    arq = os.path.join(DESTINO, f'm_{nome}.json'); json.dump(o, open(arq + '.tmp', 'w'), separators=(',', ':')); os.replace(arq + '.tmp', arq); print('## LUGAR', nome, tri, 'tris', ver, 'vértices', os.path.getsize(arq) // 1024, 'KB', len(o['g']), 'malhas', len(LUZ), 'luzes', 'PASSOU DO TETO' if tri > teto else '', 'marcas:', ' '.join(MARCA), '| peças:', ' '.join(PIVO))
# ================================================================== peças de construção
def muro(pts, topo, m='muro', th=.9, fundo=-1.4, sc=.36, passo=3., cortes=(0, 1.5), capa='pedra', costas=True, colide=True, ruina=0., seed=0, fecha=False, saia=0.):
    """muro por uma linha de pontos; a face de fora é a da direita de quem anda. ponto = (x, y) ou (x, y, fundo). ruina: topo quebrado. saia: engorda embaixo"""
    q = random.Random(seed); P = [V(p[0], p[1]) for p in pts]; F = [p[2] if len(p) > 2 else fundo for p in pts]; n = len(P); S = []; k = n if fecha else n - 1
    for i in range(k): a, b = P[i], P[(i + 1) % n]; j = max(1, round(np.linalg.norm(b - a) / passo)); S += [(a + (b - a) * t / j, F[i] + (F[(i + 1) % n] - F[i]) * t / j) for t in range(j)]
    if not fecha: S.append((P[-1], F[-1]))
    N = len(S); nor = []; lado = lambda d: V(d[1], -d[0]) / (np.linalg.norm(d) or 1)
    for i in range(N): c = S[i][0]; u, w = [lado(d) for d in (c - (S[i - 1][0] if fecha or i else 2 * c - S[i + 1][0]), (S[(i + 1) % N][0] if fecha or i < N - 1 else 2 * c - S[i - 1][0]) - c)]; t = u + w; t = t / (np.linalg.norm(t) or 1); nor.append(t / max(.45, t.dot(w)))
    tp = [topo * (1 - ruina * (.2 + .8 * q.random())) if ruina else topo for _ in range(N)]; v, f, uv, S_ = [], [], [], [0.]; [S_.append(S_[-1] + np.linalg.norm(S[i % N][0] - S[i - 1][0])) for i in range(1, N + 1)]; r = len(cortes) + 2; E = N + 1 if fecha else N
    for i in range(E):
        c, b = S[i % N]
        for s_ in (1, -1): v += [(*(c + nor[i % N] * (th / 2 * s_ + (saia * max(0, 1 - max(z, 0) / topo) if s_ > 0 else 0))), z) for z in (b, *cortes, tp[i % N])]
    for i in range(E - 1):
        o, w = i * 2 * r, (i + 1) * 2 * r; d0, d1 = S_[i] * sc, S_[i + 1] * sc; Z = lambda k: v[k][2] * sc
        for j in range(r - 1):
            f.append([o + j, w + j, w + j + 1, o + j + 1]); uv.append([(d0, Z(o + j)), (d1, Z(w + j)), (d1, Z(w + j + 1)), (d0, Z(o + j + 1))])
            if costas: a, b = w + r + j, o + r + j; f.append([a, b, b + 1, a + 1]); uv.append([(d1, Z(a)), (d0, Z(b)), (d0, Z(b + 1)), (d1, Z(a + 1))])
        a, b = r - 1, 2 * r - 1; f.append([o + a, w + a, w + b, o + b]); uv.append([(d0, 0), (d1, 0), (d1, th * sc), (d0, th * sc)])
    if not fecha:
        for o, s_ in ((0, 1), ((E - 1) * 2 * r, -1)):
            for j in range(r - 1): c = [o + r + j, o + j, o + j + 1, o + r + j + 1]; u = [(k * th * sc, v[e][2] * sc) for k, e in zip((0, 1, 1, 0), c)]; f.append(c[::s_]); uv.append(u[::s_])
    add(m, v, f, uv, 30)
    if capa and not ruina:
        v, f, uv = [], [], []; [v.append((*(S[i % N][0] + nor[i % N] * a), topo + z)) for i in range(E) for a, z in ((th / 2 + .12, -.02), (th / 2 + .12, .2), (-th / 2 - .12, .2), (-th / 2 - .12, -.02))]
        for i in range(E - 1):
            for j in range(3): A, B = i * 4, i * 4 + 4; f.append([A + j, B + j, B + j + 1, A + j + 1]); uv.append([(S_[i] * .5, j * .3), (S_[i + 1] * .5, j * .3), (S_[i + 1] * .5, j * .3 + .3), (S_[i] * .5, j * .3 + .3)])
        add(capa, v, f, uv, 30)
    if colide: [seg(P[i], P[(i + 1) % n], th / 2 + .25) for i in range(k)]
def penhasco(pts, topo, m='pedra', fundo=-3., linhas=5, sc=.16, seed=0, bojo=.9, cume=.8, fecha=True):
    """rocha facetada em volta de um contorno (a face é a da direita de quem anda). topo e fundo: número ou função(x, y)"""
    q = random.Random(seed); n = len(pts); T_, F_ = [(g if callable(g) else (lambda x, y, g=g: g)) for g in (topo, fundo)]; P = [V(*p) for p in pts]; v, L = [], [0.]; r = linhas + 1; [L.append(L[-1] + np.linalg.norm(P[i % n] - P[i - 1])) for i in range(1, n + 1)]
    for i in range(n):
        a, b = P[i - 1] if fecha or i else P[i], P[(i + 1) % n] if fecha or i < n - 1 else P[i]; d = b - a; d = V(d[1], -d[0]) / np.linalg.norm(d); t, f = T_(*P[i]), F_(*P[i])
        for j in range(r): k = j / linhas; z = f + (t - f) * (k + (q.uniform(-.07, .07) if 0 < j < linhas else 0)) + (q.uniform(-.5, .5) if j == linhas else 0); w = P[i] + d * bojo * (q.uniform(-.7, .8) - .9 * k * k + (.5 if j == 0 else 0)); v.append((*w, z))
    f, uv = [], []; U = lambda i, k: ((L[i + 1] if k >= (i + 1) * r or k < i * r else L[i]) * sc, v[k][2] * sc)
    for i in range(n if fecha else n - 1):
        for j in range(linhas): A, B = i * r + j, (i + 1) % n * r + j; [(f.append(list(t)), uv.append([U(i, k) for k in t])) for t in (((A, B, B + 1), (A, B + 1, A + 1)) if (i + j) % 2 else ((A, B, A + 1), (B, B + 1, A + 1)))]
    if cume is not None: o = len(v); c = np.mean([v[i * r + linhas] for i in range(n)], 0); v.append((c[0], c[1], c[2] + cume)); [(f.append(t), uv.append([(v[k][0] * sc, v[k][1] * sc) for k in t])) for t in [[i * r + linhas, (i + 1) % n * r + linhas, o] for i in range(n)]]
    add(m, v, f, uv, 24)
VOLTA = lambda n: np.linspace(0, 2 * math.pi, n + 1)[:-1]
def disco(L, m, x, y, z, r, n=12, sc=.5): add(m, [L.p(x + math.sin(a) * r, y, z - math.cos(a) * r) for a in VOLTA(n)], [list(range(n))], [[(math.sin(a) * r * sc, -math.cos(a) * r * sc) for a in VOLTA(n)]], 30)          # virado para -Y local
def anel(L, m, x, y, z, r, w=.3, e=.3, n=16, sc=.6): L.part(m, lathe('an', [(r, -.05), (r, e), (r + w * .5, e * 1.25), (r + w, e), (r + w, -.05)], n=n, R=eul(90, 0, 0)), sc, (x, y, z), ang=40)          # moldura redonda saliente para -Y local
def velas(x, y, z=0., n=4, k=.8, r=8., esp=.24, cor=(1., .58, .2)):
    for i in range(n): a = R.uniform(0, 6.28); d = R.uniform(.05, esp); h = R.uniform(.1, .32); X, Y = x + math.cos(a) * d, y + math.sin(a) * d; part('vela', loft('v', [((0, 0, 0), .05, .05), ((0, 0, h), .032, .032), ((0, 0, h + .004), 0, 0)], n=4), 1., (X, Y, z - .02), 0, 60); luz(X, Y, z + h + .07, cor, r, k if i == 0 else 0, 'vela', .17)
def altar(x, y, rot=0, chega_=1.7):
    """o altar de velas da beira da estrada, igual ao da Coutada; frente para -Y local"""
    L = Loc(x, y, rot); L.bx('pedra', (0, 0, -.25), (1.9, 1.05, 1.0), sc=.6); L.bx('pedra', (0, .05, .75), (2.2, 1.3, .16), sc=.6, fundo=True); arch(L.p(0, .62, -.1), rot, 1.4, 2.6, .45, 'pedra', bw=.3, N=5); L.seg((-1.05, 0), (1.05, 0), .85)
    for i in range(3): p = L.p(-.65 + i * .62, R.uniform(-.2, .25)); velas(p[0], p[1], .91, 5, 1. if i == 1 else 0, 8, .26)
    for a, b, h in ((-1.4, -.35, .55), (1.35, -.6, .35)): p = L.p(a, b); part('vela', lathe('cera', [(.34, -.1), (.28, .1), (.15, h * .8), (.08, h), (0, h)], n=7), 1, p, 0, 60); luz(p[0], p[1], h + .1, (1., .58, .2), 5, 0, 'vela', .2)
    marca('altar', *L.xy(0, -chega_), rot + 180); return L
PL = dict(poeira=(0, 0, 340, 112), canil=(342, 0, 682, 112), vigilia=(684, 0, 1024, 112), solar=(0, 114, 340, 226), sede=(342, 114, 682, 226), raspada=(684, 114, 1024, 226), agua=(0, 228, 500, 428), acordado=(512, 228, 1024, 428), marcha=(0, 430, 500, 590), caes=(512, 430, 1024, 590), dizimo=(0, 592, 500, 700), passagem=(512, 592, 1024, 700), bebeu=(0, 702, 250, 800), dormiu=(256, 702, 506, 800), cacou=(512, 702, 762, 800), dono=(768, 702, 1024, 800), lousa=(0, 802, 220, 1024),
          **{f'{k}_{c}': (224 + 110 * i, y, 334 + 110 * i, y + 110) for k, y in (('cera', 802), ('vaga', 914)) for i, c in enumerate(('javali', 'sapo', 'coruja', 'lampreia'))}, olhos=(668, 802, 844, 890), olho_sapo=(668, 894, 798, 1024), garra=(848, 802, 1024, 1024))
def placa(L, c, x, y, z, w, h=None, rot=0, m='lug_placas', tilt=0, giro=0, tabua=None, vira=False):
    """recorte de t_lug_placas centrado em (x, y, z), virado para -Y local. tabua: material da prancha atrás. vira: espelha"""
    x0, y0, x1, y1 = [v / 1024 for v in PL[c]]; h = h or w * (y1 - y0) / (x1 - x0); e = eul(0, 0, rot) @ eul(tilt, 0, 0) @ eul(0, giro, 0); x0, x1 = (x1, x0) if vira else (x0, x1); f = lambda y_: [L.p(x + q[0], y + q[1], z + q[2]) for q in (e @ V(a * w / 2, y_, b * h / 2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)))]
    add(m, f(0), [[0, 1, 2, 3]], [[(x0, 1 - y1), (x1, 1 - y1), (x1, 1 - y0), (x0, 1 - y0)]], 30); tabua and add(tabua, f(.035), [[3, 2, 1, 0]], [[(0, 0), (0, w * .6), (h * .6, w * .6), (h * .6, 0)]], 30)
def batente(L, x, y, z, casas, passo=.5):
    """placa de bronze no batente com um ninho redondo para a cera de cada casa; no primeiro já escorreu cera velha. A cera em si é a peça cera_<casa>, que o jogo mostra quando o selo existe"""
    n = len(casas); H = n * passo + .16; L.bx('z_ouro', (x, y, z - H / 2), (.54, .07, H), sc=1.2, fundo=True)
    for i, c in enumerate(casas):
        zz = z + H / 2 - .08 - passo * (i + .5); L.part('ferro', lathe('a', [(.185, 0), (.185, .045), (.215, .06), (.235, .04), (.235, 0)], n=10, R=eul(90, 0, 0)), 1., (x, y - .03, zz), ang=40); placa(L, 'vaga_' + c, x, y - .045, zz, .37)
        if not i: [L.tubo('lug_cera', [(x + a, y - .055, zz - .20), (x + a * 1.02, y - .06, zz - .20 - l)], [.024, .012], n=4) for a, l in ((-.09, .16), (.02, .27), (.11, .1))]
        with peca('cera_' + c, *L.xy(x, y - .07), L.r, z=L.z + zz): L.part('lug_cera', lathe('c', [(.215, 0), (.205, .035), (.17, .05), (0, .05)], n=10, R=eul(90, 0, 0)), 1., (x, y - .035, zz), ang=50); placa(L, 'cera_' + c, x, y - .092, zz, .33)
    marca('cera', *L.xy(x, y - 1.1), L.r + 180)
def balde(x, y, s=1., z=0., deita=None, m='z_tabua'):
    p = lathe('b', [(.12 * s, 0), (.17 * s, .28 * s), (.145 * s, .28 * s), (.10 * s, .04 * s), (0, .04 * s)], n=7, R=None if deita is None else eul(84, 0, deita)); part(m, p, 1.4, (x, y, z + (0 if deita is None else .15 * s)), R.uniform(0, 90) if deita is None else 0, 40)
    if deita is None: tubo('ferro', [(x - .165 * s, y, z + .27 * s), (x - .1 * s, y + .05, z + .42 * s), (x + .1 * s, y + .05, z + .42 * s), (x + .165 * s, y, z + .27 * s)], .009, 3)
def sino(L, x, y, z, s=1., m='ferro', n=8):
    """sino pendurado em (x, y, z), boca para baixo, sem badalo"""
    L.part(m, lathe('s', [(a * s, b * s) for a, b in ((.31, 0), (.38, .0), (.27, .16), (.22, .46), (.13, .62), (0, .66))], n=n), 1. / max(.4, s) ** .5, (x, y, z - .74 * s)); L.bx(m, (x, y, z - .1 * s), (.09 * s, .05 * s, .12 * s), sc=1.)
def pedrinhas(pts, s=(.12, .34), m='pedra'): [pedregulho(x, y, R.uniform(*s), R.randint(0, 99), m) for x, y in pts]
def moitas(pts, s=(.4, .9)): [tuft(x, y, R.uniform(*s)) for x, y in pts]
def grade3(L, x0, x1, y, z, h, passo=.2, r=.022, barras=(.12, .88), m='ferro', pula=()):
    """grade barata: barras de três lados"""
    n = max(2, round(abs(x1 - x0) / passo)); [L.tubo(m, [(x0 + (x1 - x0) * i / n, y, z), (x0 + (x1 - x0) * i / n, y, z + h)], r, n=3) for i in range(n + 1) if i not in pula]; [L.viga(m, (x0, y, z + h * q), (x1, y, z + h * q), .06, .045, pontas=False) for q in barras]
def esfera(L, m, x, y, z, r, n=8, sc=.6, ach=1., R_=None): L.part(m, lathe('e', [(0, -r * ach), (r * .72, -r * .69 * ach), (r, 0), (r * .72, r * .69 * ach), (0, r * ach)], n=n, R=R_), sc, (x, y, z), ang=60)
class inclina:
    """tudo o que for desenhado aqui dentro tomba junto em volta do ponto c"""
    def __init__(s, c, *ang): s.c = V(*c); s.M = eul(*ang)
    def __enter__(s): s.n = {m: len(q['v']) for m, q in G.items()}; s.l = len(LUZ)
    def __exit__(s, *a):
        f = lambda p: tuple(float(k) for k in s.c + s.M @ (V(*p) - s.c))
        for m, q in G.items(): k = s.n.get(m, 0); q['v'][k:] = [f(p) for p in q['v'][k:]]
        for l in LUZ[s.l:]: x, y, z = f((l['p'][0], -l['p'][2], l['p'][1])); l['p'] = [round(x, 2), round(z, 2), round(-y, 2)]
def boca(L, m, miolo, borda, perfil, sc=.35, roda=False, ang=50):
    """fachada com um vão no meio: anéis do vão até a borda. miolo e borda = mesmos números de pontos (x, z), da direita para a esquerda por cima; perfil = [(t do vão à borda, y)]; roda: volta inteira"""
    n = len(miolo); r = len(perfil); e = n + 1 if roda else n; v, f, uv = [], [], []; P = lambda i, t: V(miolo[i % n][0] + (borda[i % n][0] - miolo[i % n][0]) * t, miolo[i % n][1] + (borda[i % n][1] - miolo[i % n][1]) * t); U, W = [0.], [0.]
    for i in range(1, e): U.append(U[-1] + np.linalg.norm(P(i, .5) - P(i - 1, .5)))
    for j in range(1, r): W.append(W[-1] + math.hypot(perfil[j][1] - perfil[j - 1][1], (perfil[j][0] - perfil[j - 1][0]) * np.linalg.norm(P(n // 2, 1) - P(n // 2, 0))))
    k = max(1, round(U[-1] * sc)) / U[-1] if roda else sc
    for i in range(e): v += [L.p(P(i, t)[0], y, P(i, t)[1]) for t, y in perfil]
    for i in range(e - 1):
        for j in range(r - 1): a, b = i * r + j, i * r + r + j; f.append([a, a + 1, b + 1, b]); uv.append([(U[i] * k, W[j] * sc), (U[i] * k, W[j + 1] * sc), (U[i + 1] * k, W[j + 1] * sc), (U[i + 1] * k, W[j] * sc)])
    add(m, v, f, uv, ang)
def raio(m, o, d):
    """primeiro ponto em que a reta o + d t bate na malha m"""
    q = G[m]; v = np.array(q['v']); T_ = np.array([[a[0], a[i], a[i + 1]] for a in q['f'] for i in range(1, len(a) - 1)]); a, b, c = v[T_[:, 0]], v[T_[:, 1]], v[T_[:, 2]]; o, d = V(*o), V(*d) / np.linalg.norm(d); e1, e2 = b - a, c - a; h = np.cross(d, e2); D = (e1 * h).sum(1); D = np.where(np.abs(D) < 1e-9, 1e-9, D); s = o - a; u = (s * h).sum(1) / D; k = np.cross(s, e1); w = (k @ d) / D; t = (e2 * k).sum(1) / D; t = t[(u >= 0) & (w >= 0) & (u + w <= 1) & (t > .05)]; return o + d * t.min() if len(t) else None
def cadeado(L, x, y, z, s=.3): L.bx('ferro', (x, y, z - s), (s * .9, s * .3, s * .8), sc=1.); L.tubo('ferro', [(x - s * .3, y, z - s * .2), (x - s * .28, y, z + s * .2), (x + s * .28, y, z + s * .2), (x + s * .3, y, z - s * .2)], s * .09, n=4)
def sapo(L, x, y, z, s=1., rot=0, m='lug_sapo'):
    """sapo de pedra agachado, inchado; frente para -Y"""
    P = L.sub(x, y, z, rot); k = lambda *p: tuple(a * s for a in p); P.part(m, loft('sapo', [(k(0, .1, 0), .52 * s, .46 * s), (k(0, .05, .18), .66 * s, .60 * s), (k(0, -.05, .46), .60 * s, .52 * s), (k(0, -.14, .68), .42 * s, .36 * s), (k(0, -.10, .80), 0, 0)], n=9), .5, ang=60)
    for a in (-1, 1): esfera(P, m, a * .27 * s, -.22 * s, .78 * s, .15 * s, 6); P.part(m, loft('coxa', [(k(a * .62, .16, 0), .16 * s, .36 * s), (k(a * .60, .18, .30), .15 * s, .28 * s), (k(a * .52, .2, .46), 0, 0)], n=6), .6); P.tubo(m, [k(a * .40, -.36, .42), k(a * .52, -.56, .20), k(a * .46, -.66, .0)], [.12 * s, .09 * s, .11 * s], n=5, sc=.7)
    P.tubo('z_breu', [k(-.40, -.44, .52), k(0, -.545, .50), k(.40, -.44, .52)], .018 * s, n=3); return P
def bota(L, x, y, s=1., rot=0, tomba=False):
    """botinha vazia de recruta, um palmo de altura"""
    P = L.sub(x, y, 0, rot); k = lambda *p: tuple(a * s for a in p); m = 'z_couro'
    if tomba: P.bx(m, k(0, .1, .0), k(.13, .32, .13), sc=1.6); P.bx(m, k(.09, -.09, 0), k(.26, .13, .10), sc=1.6)
    else: P.bx(m, k(0, 0, 0), k(.13, .30, .10), sc=1.6, taper=.85); P.bx(m, k(0, .07, .08), k(.12, .15, .25), sc=1.6, taper=1.08); add('z_breu', [P.p(*k(a, b, .334)) for a, b in ((-.045, .015), (.045, .015), (.045, .125), (-.045, .125))], [[0, 1, 2, 3]], [[(0, 0)] * 4], 30)
# ================================================================== texturas novas (t_lug_*)
def texturas():
    from z_texturas import foto, per, relevo, grava, rosto, X, Y, n, g3; arq = lambda q: os.path.join(DESTINO, q); r = random.Random(12)
    # couro de sapo em pedra: verrugas de três tamanhos, limo nos vãos
    h = per(n, 12, 12, 3, 4) * .35
    for k, (a, b) in enumerate(((20, 40), (90, 17), (330, 7))):
        for _ in range(a): x, y, s = r.random(), r.random(), b * r.uniform(.6, 1.3); d = np.hypot((X - x + .5) % 1 - .5, (Y - y + .5) % 1 - .5) * n; h = np.maximum(h, (.95 - .2 * k) * np.sqrt(np.clip(1 - (d / s) ** 2, 0, 1)) + .15)
    c = mix(np.array([.16, .22, .15]), np.array([.52, .56, .40]), g3(sm(.2, .95, h))) * g3(relevo(ndi.gaussian_filter(h, 1.5, mode='wrap'), 7., 2)) * g3(.5 + .95 * per(n, 6, 6, 12, 5, .6)); c = mix(c, np.array([.07, .13, .07]), g3(sm(.55, .7, per(n, 5, 7, 40, 4)) * .8)); grava('t_lug_sapo', c, .24, 1.3)
    # madeira queimada: escamas de carvão em pé, cinza nas quinas
    P = [(r.random(), r.random()) for _ in range(150)]; d1 = np.full((n, n), 9.); d2 = d1.copy()
    for x, y in P: d = np.hypot(((X - x + .5) % 1 - .5) * 2.1, (Y - y + .5) % 1 - .5); d2 = np.where(d < d1, d1, np.minimum(d2, d)); d1 = np.minimum(d1, d)
    b = d2 - d1; w = per(n, 70, 4, 6, 3); c = np.array([.30, .28, .29]) * g3(sm(.0, .035, b)) * g3(.35 + .9 * w) * g3(relevo(sm(0, .06, b) + .2 * w, 1.6, 2)); c = mix(c, np.array([.80, .77, .74]) * g3(.5 + .8 * w), g3(sm(.56, .72, per(n, 9, 5, 21, 5)) * sm(.02, .05, b) * .75)); grava('t_lug_queimado', c, .15, 1.35)
    # cascalho branco varrido em linhas
    a = foto('Gravel043'); l = lum(a); f = np.sin(Y * 2 * math.pi * 12 + .5 * np.sin(X * 6.283)) * .5 + .5; c = (g3(l) + (a - g3(l)) * .25) / l.mean() * np.array([.60, .59, .62]) * g3(.84 + .26 * f) * g3(.7 + .6 * per(n, 6, 6, 9, 4)); grava('t_lug_cascalho', c, .40, 1.15)
    # olho de vitral: penas roxas em volta, íris de âmbar, pupila; alguns vidros já caíram (transparentes)
    N = 1024; im = Image.new('RGBA', (N, N), (0, 0, 0, 0)); d = ImageDraw.Draw(im); o = N / 2; pt = lambda a, q: (o + math.sin(a) * q * o, o - math.cos(a) * q * o); ch = (10, 8, 12, 255)
    for j, (r0, r1, m, cor, falta) in enumerate(((.80, .985, 24, [(70, 40, 150), (46, 52, 140), (96, 52, 160)], .13), (.58, .80, 18, [(34, 60, 120), (30, 96, 110), (66, 40, 130)], .10), (.24, .58, 12, [(236, 150, 34), (250, 190, 60), (214, 104, 22)], .06))):
        for i in range(m):
            a, b = (i + .5 * (j % 2)) * 6.2832 / m, (i + 1 + .5 * (j % 2)) * 6.2832 / m; q = [pt(a + (b - a) * t, r1) for t in np.linspace(0, 1, 5)]; q = ([pt(a, r0), pt(a, (r0 + r1) / 2), pt((a + b) / 2, r1), pt(b, (r0 + r1) / 2), pt(b, r0)] if j < 2 else [pt(a, r0)] + q + [pt(b, r0)]); some = r.random() < falta; k = r.uniform(.75, 1.2)
            if j < 2: d.polygon([pt(a, r0), pt(a, r1), pt((a + b) / 2, r1 * 1.01), pt(b, r1), pt(b, r0)], fill=(24, 20, 60, 255))
            d.polygon(q, fill=(0, 0, 0, 0) if some else tuple(int(min(255, v * k)) for v in r.choice(cor)) + (255,)); d.line(q + [q[0]], fill=ch, width=13)
            if not some and r.random() < .3: u = pt(a + (b - a) * r.random(), r0); v_ = pt(a + (b - a) * r.random(), r1); d.line([u, v_], fill=(230, 220, 190, 255), width=3)
    d.ellipse([o * .76, o * .76, o * 1.24, o * 1.24], fill=(12, 9, 16, 255)); d.ellipse([o * .86, o * .82, o * .98, o * .94], fill=(255, 226, 150, 255)); [d.ellipse([o * (1 - q), o * (1 - q), o * (1 + q), o * (1 + q)], outline=ch, width=18) for q in (.99, .80, .58)]
    a = np.asarray(im, float) / 255; y, x = np.mgrid[0:N, 0:N] / N; q = fbm(np.stack([x * 9, y * 9, 0 * x], -1), 4); c = a[..., :3] * g3(.45 + 1.1 * q); k = Image.fromarray((np.clip(np.concatenate([c, a[..., 3:]], -1), 0, 1) * 255).astype(np.uint8)).resize((512, 512), Image.BOX); k.quantize(160, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).save(arq('t_lug_vitral.png'), optimize=True)
    # tábuas, avisos, ceras, olhos
    at = Image.new('RGBA', (1024, 1024), (0, 0, 0, 0)); fp = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'; ft = lambda k: ImageFont.truetype(fp, k) if os.path.exists(fp) else ImageFont.load_default(k)
    vm = np.asarray(Image.open(os.path.join(cena.PHOTOS, 'Wood094', 'Wood094_1K-JPG_Color.jpg')).convert('RGB').resize((1024, 1024)), float) / 255; vm = vm / vm.mean()
    def lasca(w, h, seta=False, j=7):
        e = [(r.uniform(2, j), y) for y in np.linspace(4, h - 5, 7)][::-1]; t = [(x, r.uniform(2, j * .7)) for x in np.linspace(10, w - (h * .42 if seta else 10), 9)]; dr = [(w - 3, h / 2)] if seta else [(w - r.uniform(2, j), y) for y in np.linspace(4, h - 5, 7)]; b = [(x, h - r.uniform(2, j * .7)) for x in np.linspace(w - (h * .42 if seta else 10), 10, 9)]; return e + t + dr + b
    def tabua(c, txt, seta=False, cor=(222, 206, 170), fundo=(92, 62, 42), tam=None, raspa=False, prego=True):
        x0, y0, x1, y1 = PL[c]; w, h = x1 - x0 - 2, y1 - y0 - 2; im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); p = lasca(w, h, seta); d.polygon(p, fill=fundo + (255,)); l = txt.split('\n')
        W_ = w - (h * .3 if seta else 0); tam = tam or min(int(h / len(l) * .62), 200)
        while max(d.textlength(s, font=ft(tam)) for s in l) > W_ - 34: tam -= 1
        for i, s in enumerate(l): xx, yy = W_ / 2 - d.textlength(s, font=ft(tam)) / 2, h / 2 + (i - len(l) / 2) * tam * 1.16 + tam * .02; [d.text((xx + a, yy + b), s, font=ft(tam), fill=(20, 12, 10, 255)) for a, b in ((-3, 0), (3, 3), (0, 4))]; d.text((xx, yy), s, font=ft(tam), fill=cor + (255,))
        if raspa: [d.line([(x, y), (x + r.uniform(30, 90), y + r.uniform(-10, 8))], fill=r.choice(((150, 116, 84), (122, 90, 62), (70, 46, 32), (168, 134, 100))) + (255,), width=r.randint(3, 9)) for x, y in [(r.uniform(14, w * .72), r.uniform(12, h - 14)) for _ in range(120)]]
        if prego: [d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(18, 14, 16, 255)) for x in (16, W_ - 14) for y in (h * .25, h * .75)]
        a = np.asarray(im, float) / 255; v = vm[y0:y0 + h, x0:x0 + w] if fundo[0] < 200 else 1 + 0 * vm[:h, :w]; b = a[..., :3] * (.25 + .8 * v) * g3(.6 + .75 * fbm(np.stack(np.mgrid[0:h, 0:w] / 90. + y0, -1) @ np.array([[1, 0, 0], [0, 1, 0]]), 4)); at.paste(Image.fromarray((np.clip(np.concatenate([b, a[..., 3:]], -1), 0, 1) * 255).astype(np.uint8)), (x0 + 1, y0 + 1))
    for c, t in (('poeira', 'POEIRA'), ('canil', 'CANIL'), ('vigilia', 'VIGÍLIA'), ('solar', 'SOLAR'), ('sede', 'SEDE')): tabua(c, t, True)
    tabua('raspada', 'CARDAL', True, cor=(130, 100, 74), raspa=True); tabua('agua', 'ÁGUA DA VISCONDESSA\nBEBER É ROUBAR', cor=(206, 216, 150), fundo=(60, 72, 48)); tabua('acordado', 'É PROIBIDO\nFECHAR OS OLHOS', cor=(236, 214, 140), fundo=(52, 50, 84)); tabua('marcha', 'PASSOU DA MARCA,\nMARCHA', cor=(190, 214, 206), fundo=(50, 72, 76))
    tabua('caes', 'NESTA CASA\nNÃO HÁ CÃES', cor=(44, 38, 44), fundo=(214, 208, 196)); tabua('dizimo', 'DE CADA DEZ, NOVE'); tabua('passagem', 'PASSAGEM: UM FILHO', cor=(190, 214, 206), fundo=(50, 72, 76)); tabua('dono', 'A SEDE\nTEM DONO', cor=(206, 216, 150), fundo=(60, 72, 48))
    for c, t in (('bebeu', 'BEBEU'), ('dormiu', 'DORMIU'), ('cacou', 'CAÇOU')): tabua(c, t, cor=(196, 44, 34))
    x0, y0, x1, y1 = PL['lousa']; im = Image.new('RGBA', (x1 - x0, y1 - y0), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.polygon(lasca(x1 - x0, y1 - y0), fill=(70, 48, 36, 255)); d.rectangle([14, 14, x1 - x0 - 16, y1 - y0 - 16], fill=(30, 34, 38, 255)); [(d.text((26, 20 + i * 36), s, font=ft(26), fill=(196, 200, 192, 255)), d.line([(22, 38 + i * 36), (190, 34 + i * 36)], fill=(196, 200, 192, 255), width=4) if i < 4 else None) for i, s in enumerate(('Bento, 11', 'Lia, 10', 'Tonho, 9', 'Nino, 8', 'Zefa, 7'))]; at.paste(im, (x0, y0))
    for c, f, t in (('javali', (150, 22, 24), (214, 78, 60)), ('sapo', (40, 88, 36), (120, 170, 80)), ('coruja', (44, 50, 120), (130, 140, 210)), ('lampreia', (24, 92, 96), (110, 180, 176))):
        for k in ('cera', 'vaga'):
            x0, y0, x1, y1 = PL[f'{k}_{c}']; q = 440; im = Image.new('RGBA', (q, q), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
            if k == 'cera': d.ellipse([16, 16, q - 16, q - 16], fill=f + (255,)); d.ellipse([16, 16, q - 16, q - 16], outline=tuple(int(v * .5) for v in f) + (255,), width=16); rosto(d, c, q / 2, q / 2 + 4, q * .34, tuple(int(v * .45) for v in f) + (255,), t + (255,)); rosto(d, c, q / 2 - 7, q / 2 - 4, q * .33, t + (255,), f + (255,))
            else: d.ellipse([8, 8, q - 8, q - 8], fill=(26, 22, 24, 255)); rosto(d, c, q / 2, q / 2 + 4, q * .33, (124, 108, 84, 255), (26, 22, 24, 255))
            at.paste(im.resize((x1 - x0, y1 - y0), Image.LANCZOS), (x0, y0))
    x0, y0, x1, y1 = PL['olhos']; im = Image.new('RGBA', ((x1 - x0) * 4, (y1 - y0) * 4), (0, 0, 0, 0)); d = ImageDraw.Draw(im); W_, H_ = im.size
    for s in (-1, 1): cx = W_ / 2 + s * W_ * .235; [d.ellipse([cx - a, H_ / 2 - a, cx + a, H_ / 2 + a], fill=q + (255,)) for a, q in ((150, (96, 40, 8)), (128, (238, 140, 24)), (96, (255, 206, 80)), (56, (16, 8, 10)), (14, (255, 240, 190)))]
    at.paste(im.resize((x1 - x0, y1 - y0), Image.LANCZOS), (x0, y0)); x0, y0, x1, y1 = PL['olho_sapo']; im = Image.new('RGBA', (520, 520), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.ellipse([10, 10, 510, 510], fill=(30, 60, 14, 255)); d.ellipse([40, 40, 480, 480], fill=(120, 190, 40, 255)); d.ellipse([90, 110, 430, 410], fill=(206, 232, 90, 255)); d.ellipse([80, 200, 440, 320], fill=(10, 14, 8, 255)); d.ellipse([150, 130, 200, 180], fill=(244, 255, 210, 255)); at.paste(im.resize((x1 - x0, y1 - y0), Image.LANCZOS), (x0, y0))
    x0, y0, x1, y1 = PL['garra']; im = Image.new('RGBA', ((x1 - x0) * 2, (y1 - y0) * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im); W_, H_ = im.size
    for k in range(4):
        q = [(W_ * (.10 + .21 * k + .10 * u + .03 * math.sin(u * 3 + k)), H_ * (.06 + .05 * abs(k - 1.4) + (.86 - .09 * abs(k - 1.2)) * u)) for u in np.linspace(0, 1, 12)]
        for dx, cor, e in ((9, (112, 104, 104, 255), .6), (0, (16, 13, 18, 255), 1.)): [d.line([(q[j][0] + dx, q[j][1]), (q[j + 1][0] + dx, q[j + 1][1])], fill=cor, width=int((4 + 26 * math.sin(math.pi * (j + .7) / 12)) * e)) for j in range(11)]
    at.paste(im.resize((x1 - x0, y1 - y0), Image.LANCZOS), (x0, y0)); a = np.asarray(at, float) / 255; al = a[..., 3]; ix = ndi.distance_transform_edt(al < .5, return_indices=True, return_distances=False); c = a[..., :3][ix[0], ix[1]]
    k = Image.fromarray((np.clip(np.concatenate([c, g3(al)], -1), 0, 1) * 255).astype(np.uint8)); k.quantize(220, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).save(arq('t_lug_placas.png'), optimize=True); print('## texturas', [(q, os.path.getsize(arq(q)) // 1024) for q in sorted(os.listdir(DESTINO)) if q.startswith('t_lug')])
# ================================================================== A PORTA DA SEDE (Viscondessa, sapo)
def porta_sapo():
    m = 'lug_sapo'; F_ = 3.; L = Loc(0, F_, 0, 0.); N = 18; th = np.linspace(0, math.pi, N + 1); pot = lambda v, e: math.copysign(abs(v) ** e, v)
    mi = [(3.5, -1.5)] + [(3.5 * pot(math.cos(a), .75), 4.1 * math.sin(a) ** .8 if 0 < a < 3.14 else 0) for a in th] + [(-3.5, -1.5)]; bo = [(7.9, -1.5)] + [(7.7 * pot(math.cos(a), .82), 7.3 * max(0, math.sin(a)) ** .85 + 1.25 * math.exp(-((abs(math.cos(a)) - .60) / .17) ** 2)) for a in th] + [(-7.9, -1.5)]
    boca(L, m, mi, bo, [(0, 1.4), (0, -.9), (.05, -1.75), (.13, -1.95), (.20, -1.5), (.27, -1.45), (.45, -2.3), (.68, -1.7), (.88, -.3), (1, 1.4), (.93, 4.2)], .3, ang=70)
    for k in (-1, 1):
        esfera(L, m, k * 4.5, -.75, 7.35, 1.42, 8, .5); disco(L.sub(k * 4.45, -2.02, 7.2, k * 9), 'z_breu', 0, .02, 0, 1.12, 12); placa(L.sub(k * 4.45, -2.06, 7.2, k * 9), 'olho_sapo', 0, 0, 0, 2.0, 1.9, m='lug_olhos', tilt=8); L.part(m, loft('palpebra', [((-1.5, -1.95, 8.0), .1, .3, (1, 0, 0)), ((-.6, -2.05, 8.25), .22, .42, (1, 0, 0)), ((.6, -2.05, 8.15), .22, .42, (1, 0, 0)), ((1.5, -1.95, 7.8), .1, .3, (1, 0, 0))], n=6, front=(0, 0, 1)), .5, (k * 4.45, 0, -.12), 0, 60)
        L.tubo('z_breu', [(k * .55, -1.98, 5.55), (k * .95, -2.02, 5.75), (k * 1.2, -1.9, 5.6)], .13, n=5); L.luz(k * 4.4, -3.0, 7.0, (.62, 1., .30), 8., 1.1, 'janela', 0)
        L.tubo(m, [(k * 6.6, .2, 4.2), (k * 8.2, -2.0, 3.0), (k * 7.7, -3.6, 1.2), (k * 7.0, -4.0, .15)], [1.2, 1.05, .72, .6], n=8, sc=.4); [L.tubo(m, [(k * 7.0, -4.0, .25), (k * 7.0 + math.sin(a) * 1.1, -4.0 - math.cos(a) * 1.0, .26), (k * 7.0 + math.sin(a) * 1.75, -4.0 - math.cos(a) * 1.6, .1)], [.34, .20, .27], n=5, sc=.5) for a in (-.95, -.3, .35, 1.)]; L.seg((k * 7.9, -.6), (k * 7.0, -5.0), .95); L.seg((k * 3.9, -.9), (k * 7.9, -.6), 1.35)
        for a, b, r_ in ((5.6, 4.9, .42), (6.4, 3.4, .30), (4.6, 2.2, .34), (5.2, 1.2, .26), (2.6, 6.3, .3), (6.9, 2.0, .36)):
            q = raio(m, L.p(k * a, -9, b), (0, 1, 0)); q is not None and esfera(Loc(0, 0, 0, 0.), m, q[0], q[1] + r_ * .25, q[2], r_, 6, .8)
    # coroa de ferro quebrada
    with inclina(L.p(.2, -.2, 7.6), 12, 14, 0):
        K = L.sub(.1, .2, 7.35); K.part('z_ouro', lathe('k', [(1.55, 0), (1.62, .1), (1.62, .55), (1.5, .6)], n=12), .8)
        for i, a in enumerate(VOLTA(9)):
            if i not in (4, 6): h = 1.25 if i % 2 else .85; K.viga('z_ouro', (math.cos(a) * 1.55, math.sin(a) * 1.55, .4), (math.cos(a) * 1.75, math.sin(a) * 1.75, .55 + h), .34, .1, w2=.03); esfera(K, 'z_ouro', math.cos(a) * 1.78, math.sin(a) * 1.78, .62 + h, .12, 5)
    # comporta: tábuas e ferro, dois fusos, luz verde do outro lado
    C = L.sub(0, .3); [C.bx('z_tabua', (-3.0 + i * 1.0, .02 * (i % 2), -.3), (.97, .22, 3.35 - .05 * (i % 3)), sc=.6) for i in range(7)]; [C.bx('ferro', (0, -.15, z), (7.0, .1, .22), sc=.7) for z in (.35, 1.65, 2.85)]; [C.bx('ferro', (x, -.17, -.2), (.2, .12, 3.4), sc=.7) for x in (-2.1, 2.1)]; grade3(C, -3.1, 3.1, .05, 3.0, 1.5, .34, .035, ()); C.painel('z_breu', -3.6, 3.6, -.5, 4.6, 1.0, 2, 2)
    for k in (-1, 1): C.tubo('ferro', [(k * 1.3, -.1, 3.0), (k * 1.3, -.1, 4.4)], .09, n=5); corrente('ferro', C.p(k * 2.1, -.22, 2.95), C.p(k * 2.7, -1.6, 3.75), .1, 5, .035)
    C.luz(0, -.6, 3.5, (.45, 1., .35), 7.5, 1.2, 'janela', 0); C.escudo('sapo', 0, -.24, 1.95, 1.35); C.seg((-3.6, 0), (3.6, 0), .55); [C.tubo('gosma', [(x, -.21, z), (x + .02, -.225, z - h)], [.012, .035], n=4) for x, z, h in ((-2.6, 2.8, .55), (1.4, 1.6, .5), (2.7, 2.8, .7))]
    B = L.sub(-4.75, -2.6); B.bx('pedra', (0, 0, -.6), (1.0, .8, 3.1), sc=.6); B.bx('pedra', (0, 0, 2.5), (1.25, 1.05, .22), sc=.6, fundo=True); batente(B, 0, -.42, 1.72, ('javali',), .5); B.col(0, 0, .7); lampiao(B, .0, 0, 3.35, 1.1, 7.5); B.tubo('ferro', [(0, 0, 2.7), (0, 0, 3.35)], .04, n=4)
    # muro da represa, com sapos em cima
    muro([(-15.5, 27), (-15.5, 4.2), (-7.2, 4.2)], 3.3, 'musgo', 1.2, sc=.4, passo=3.6); muro([(7.2, 4.2), (15.5, 4.2), (15.5, 27)], 3.3, 'musgo', 1.2, sc=.4, passo=3.6); muro([(15.5, 27), (-15.5, 27)], 3.3, 'musgo', 1.2, sc=.4, passo=6, costas=False); [sapo(Loc(x, 4.1, r_, 3.45), 0, 0, 0, s) for x, r_, s in ((-10.6, 14, 1.15), (14.6, -30, 1.3))]
    for x in (-12.6, 11.6): L.sub(x, .5).bx('z_breu', (0, 0, .9), (1.1, .1, .9)); anel(L.sub(x, .55), 'pedra', 0, 0, 1.35, .5, .22, .16, 10); L.sub(x, .5).folha('gosma', [[(-.32, -.12, 1.0), (.3, -.12, 1.0)], [(-.2, -.2, -.1), (.16, -.2, -.1)]], .5)
    # o solar afundado, torto
    with inclina((1, 15, 0), 5, 10, 0):
        S_ = Loc(1.5, 15.5, 6, .4); w = lambda a, b: S_.wall(a, b, 13.4, .5, base=-1.5, m='musgo', collide=False, sc=.3, step=6.4, cortes=(5., 9.), costas=False); w((-6.6, -4), (6.6, -4)); w((6.6, -4), (6.6, 4.5)); w((-6.6, 4.5), (-6.6, -4)); telhado(S_.sub(0, .25), 'telha', 13.2, 8.5, 13.4, 5.6, bei=.6, cede=.35, cols=5, empena='musgo'); S_.bx('musgo', (4.4, 1.4, 14), (1.3, 1.2, 6.), sc=.4)
        for x, z in ((-4.2, 10.6), (0, 10.8), (4.1, 10.6)): arch(S_.p(x, -4.3, z), S_.r, 1.0, 2.0, .3, 'pedra', bw=.22, N=3); S_.painel('cou_brilho' if x == 0 else 'z_breu', x - .5, x + .5, z, z + 1.7, -4.28, 1, 1)
        S_.bx('pedra', (0, -4.35, 9.7), (13.4, .3, .3), sc=.5, fundo=True)
    # a fonte seca, guardada; fila de baldes vazios
    W = Loc(-7.4, -10.2, 28, 0.); W.part('pedra', lathe('b', [(2.0, -.3), (1.95, .5), (2.12, .58), (2.12, .72), (1.8, .72), (1.75, .12), (0, .10)], n=12), .5); W.part('pedra', lathe('c', [(.5, 0), (.34, .2), (.3, 1.0), (.62, 1.18), (.62, 1.3), (0, 1.32)], n=8), .6); sapo(W, 0, 0, 1.3, .85); W.bx('z_tabua', (0, -.55, 1.68), (.2, .3, .18), 0, (70, 0)); W.tubo('ferro', [(-.5, -.35, 1.72), (0, -.68, 1.70), (.5, -.35, 1.72), (.3, .4, 1.8), (-.3, .4, 1.8), (-.5, -.35, 1.72)], .03, n=3)
    q = [(2.75 * math.cos(a), 2.75 * math.sin(a)) for a in VOLTA(10)]; [W.tubo('ferro', [(x, y, -.2), (x, y, 1.75), (x * 1.09, y * 1.09, 2.1)], [.04, .035, 0], n=3) for x, y in q]; [W.tubo('ferro', [(x, y, z) for x, y in q + q[:1]], .026, n=3) for z in (.45, 1.55)]; W.col(0, 0, 2.95); W.viga('z_tabua', (1.1, -2.95, -.2), (1.1, -2.95, 2.0), .13); placa(W, 'agua', .4, -3.04, 1.55, 1.75, tabua='z_tabua', rot=-3); marca('ler1', *W.xy(.4, -4.2), 208)
    for i in range(8): u = i / 7; balde(-4.1 + 1.9 * u + .25 * math.sin(i * 2.6), -8.2 - 8.6 * u, R.uniform(.8, 1.15), 0., 70 if i == 6 else None)
    P = Loc(-3.0, -10.4, 40, 0.); cranio(P, 0, 0, .1, 1., 30, -20); ossinho(*P.xy(.4, .1), 20, 1.2); ossinho(*P.xy(.6, -.2), 80, 1.)
    # dois poços acorrentados
    for x, y, a in ((10.8, -.8, -24), (6.6, -13.4, 30)):
        Z = Loc(x, y, a, 0.); Z.part('musgo', lathe('p', [(1.2, -.3), (1.14, .75), (1.0, .8)], n=10), .5); Z.part('z_tabua', lathe('t', [(1.08, .78), (1.08, .9), (0, .92)], n=10), .6, ang=30); [Z.tubo('ferro', [(math.cos(b) * 1.28, math.sin(b) * 1.28, .12), (math.cos(b) * 1.17, math.sin(b) * 1.17, .93), (0, 0, 1.0), (-math.cos(b) * 1.17, -math.sin(b) * 1.17, .93), (-math.cos(b) * 1.28, -math.sin(b) * 1.28, .12)], .05, n=4) for b in (.5, 2.1)]; cadeado(Z, 0, -.12, 1.12, .34); Z.col(0, 0, 1.4); balde(*Z.xy(-1.5, -.9), 1., 0., 200)
    placa(Z, 'dono', 0, -1.22, .5, .95, tilt=-4); marca('ler2', *Z.xy(-.2, -2.2), 210)
    altar(-11.6, -1.6, 46); marca('porta', 0, -.6, 180); marca('chega', 0, -13, 180); marca('ini1', 3.6, -5.5, 0); marca('ini2', -4.5, -4.5, 0); marca('ini3', 11.5, -6.5, -40); marca('item1', 13.2, 2.4, 200)
# ================================================================== A PORTA DA VIGÍLIA (Conde, coruja)
def pena(L, x, y, z, w, h, inc=12, giro=0, m='lug_pena'): e = eul(-inc, giro, 0); f = lambda *p: L.p(*(V(x, y, z) + e @ V(*p))); add(m, [f(-w / 2, 0, h * .45), f(-w / 2, 0, -h * .25), f(0, -.02, -h * .55), f(w / 2, 0, -h * .25), f(w / 2, 0, h * .45)], [[0, 1, 2, 3, 4]], [[(x + a * .4, z + b * .4) for a, b in ((0, h), (0, h * .3), (w / 2, 0), (w, h * .3), (w, h))]], 20)
def porta_coruja():
    q = random.Random(4); C = [(5.7, 2.6), (7.6, 1.6), (9.6, -.4), (11.4, -3.2), (14.2, -4.4), (17.2, -2.2), (18.6, 2.4), (18.2, 7.4), (16.4, 12), (12.6, 16.4), (7, 19), (0, 20), (-7, 19), (-12.6, 16.4), (-16.4, 12), (-18.2, 7.4), (-18.6, 2.4), (-17.2, -2.2), (-14.2, -4.4), (-11.4, -3.2), (-9.6, -.4), (-7.6, 1.6), (-5.7, 2.6)]
    alt = {c: 11 + 4 * abs(math.sin(i * 1.7)) - (3.5 if abs(c[0]) > 11 and c[1] < 0 else 0) for i, c in enumerate(C)}; penhasco(C, lambda x, y: alt[min(alt, key=lambda c: math.hypot(c[0] - x, c[1] - y))], 'lug_rocha', lambda x, y: -12. if x > 12 or y > 10 else -3., 5, .14, 9, 1.3, 1.5); [seg(C[i], C[i + 1], 1.4) for i in range(len(C) - 1)]
    L = Loc(0, 2.4, 0, 0.); L.painel('muro', -5.9, 5.9, -1.5, 11., 0, 8, 7, .33); o = [(-5.9, -1.5), (5.9, -1.5), (5.9, 11.), (4.8, 12.6), (3.2, 11.6), (0, 10.9), (-3.2, 11.6), (-4.8, 12.6), (-5.9, 11.)]; L.part('muro', plate('fachada', o, 3.), .33, (0, 1.52, 0), ang=30); L.seg((-5.9, .6), (5.9, .6), 1.1)
    for k in (-1, 1):
        E = L.sub(k * 2.75, -.05, 8.0); disco(E, 'z_breu', 0, -.02, 0, 2.05, 16); add('lug_vitral', [E.p(a * 2.05 * k, -.07, b * 2.05) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [[0, 1, 2, 3] if k > 0 else [1, 0, 3, 2]], [[(0, 0), (1, 0), (1, 1), (0, 1)] if k > 0 else [(1, 0), (0, 0), (0, 1), (1, 1)]], 30); anel(E, 'pedra', 0, 0, 0, 1.98, .55, .5, 16, .5); E.luz(0, -2.4, -.6, (1., .62, .22), 9., 1.2, 'janela', 0)
        L.viga('pedra', (k * .1, -.75, 9.35), (k * 5.9, -.55, 11.6), 1.5, .75, sc=.5, w2=1.0); L.part('pedra', lathe('orelha', [(1.15, 0), (.95, 1.2), (.35, 3.6), (0, 5.4)], n=5), .4, (k * 5.0, .9, 11.0), k * 20, 30); L.part('telha', lathe('o2', [(.7, 0), (.2, 2.2), (0, 3.2)], n=4), .5, (k * 3.7, .6, 11.2), 30, 30)
        [L.tubo('pedra', [(k * (5.4 + a), -.1, 11.2), (k * (5.9 + 1.6 * a), -.5, 12.8 + b)], [.22, 0], n=4) for a, b in ((.3, .2), (.6, -.4), (.8, -1.1))]
        # penas de ardósia: peito e asas
        for r_ in range(5):
            for j in range(3): pena(L, k * (2.55 + j * 1.05 + .5 * (r_ % 2)), -.28 - .02 * r_, 5.2 - r_ * 1.0, 1.02, 1.5, 9, 0)
        for r_ in range(7):
            for j in range(4): pena(L.sub(k * (6.2 + .95 * j), -.9 - .62 * j, 0, -k * 38), 0, -.25, 9.8 - r_ * 1.3 - .55 * j + .3 * (j % 2), 1.25, 2.3, 10, k * 8)
    L.part('pedra', loft('bico', [((0, -.3, 8.6), .35, .25), ((0, -.75, 7.7), .85, .7), ((0, -1.15, 6.7), .62, .72), ((0, -1.2, 5.9), .28, .36), ((0, -1.0, 5.2), 0, 0)], n=8, shape=lambda u, v: 1 + .12 * math.cos(2 * u)), .5, ang=40)
    # porta fechada: pestana de pedra, ferro, olho no meio
    arch(L.p(0, -.25), 0, 3.1, 4.7, .8, 'pedra', bw=.5, N=6); arch(L.p(0, -.1), 0, 2.7, 4.4, .6, 'pedra', bw=.3, N=6); o = [(0, 0), (1.36, 0), (1.36, 2.0), (1.1, 3.0), (.6, 3.85), (0, 4.4)]
    for k in (-1, 1): L.part('z_tabua', plate('f', [(k * a, b) for a, b in o], .16), .55, (0, -.12, 0), ang=30); [L.bx('ferro', (k * .66, -.25, z), (1.24, .05, .15)) for z in (.5, 1.3, 2.9)]; [L.part('ferro', loft('cr', [((k * x, -.27, z + .07), .05, .05, (0, -1, 0)), ((k * x, -.36, z + .07), 0, 0, (0, -1, 0))], n=4), 1.) for x in (.3, .95) for z in (.5, 1.3, 2.9)]
    L.pinta('coruja', 0, -.30, 2.15, 1.3, 1.45); batente(L, -2.12, -.72, 1.75, ('javali', 'sapo'), .5); L.bx('pedra', (-2.12, -.45, -.5), (.75, .45, 3.1), sc=.6); placa(L, 'acordado', 3.25, -1.0, 1.95, 1.9, tabua='z_tabua', rot=2); L.viga('z_tabua', (3.25, -.9, -.3), (3.25, -.9, 1.7), .14); marca('ler1', *L.xy(3.1, -2.3), 180)
    # cordas de guizos
    for a, b, n_ in (((-5.4, 1.2, 10.4), (-12.2, -4.4, 6.6), 6), ((5.4, 1.2, 10.4), (12.2, -4.4, 7.0), 6), ((-10.6, -2.2, 7.2), (10.6, -2.2, 7.6), 9)):
        a, b = V(*a), V(*b); f = lambda t: a + (b - a) * t - V(0, 0, 1.5 * math.sin(math.pi * t)); tubo('lug_corda', [tuple(f(t)) for t in np.linspace(0, 1, 7)], .025, 3)
        for i in range(n_): p = f((i + .7) / (n_ + .4)); sino(Loc(p[0], p[1], q.uniform(0, 90), p[2]), 0, 0, .02, q.uniform(.34, .62), 'z_ouro' if i % 3 else 'ferro', 6)
    # bancos de vigia: sem encosto, com um espeto debaixo do queixo
    for x, y, a in ((-5.4, -4.4, 192), (-6.6, -8.4, 200), (5.4, -4.4, 168), (6.6, -8.4, 160)):
        B = Loc(x, y, a, 0.); B.bx('pedra', (0, 0, .36), (1.9, .55, .16), sc=.6, fundo=True); [B.bx('pedra', (k * .72, 0, -.2), (.22, .5, .6), sc=.6) for k in (-1, 1)]; B.seg((-.8, 0), (.8, 0), .4)
        for k in (-.45, .45): B.tubo('ferro', [(k, -.42, -.1), (k, -.38, .9), (k, -.20, 1.12), (k, -.1, 1.30)], [.022, .02, .018, 0], n=4); B.viga('ferro', (k - .1, -.36, .95), (k + .1, -.36, .95), .035)
        velas(*B.xy(.0, 0), .52, 2, .9 if y > -6 else 0, 7., .16)
    # olhos no escuro da pedra; piscam por grupos
    alvo = [(-9.6, 5.2), (-12.4, 7.4), (-11.4, 3.4), (-15.2, 5.6), (-14.4, 9.0), (-8.2, 11.2), (-12.6, 2.2), (9.2, 4.6), (11.6, 7.2), (12.2, 3.0), (15.0, 6.2), (14.6, 8.8), (8.4, 11.4), (12.8, 1.7), (-17.4, 3.6), (17.2, 4.0)]; T = {1: [], 2: [], 3: []}
    for i, (x, z) in enumerate(alvo):
        o = V(x * .35, -13, z + .6); p = raio('lug_rocha', o, V(x, -1, z) - o)
        if p is not None: T[i % 3 + 1].append(p + (o - p) / np.linalg.norm(o - p) * .3)
    for g_, l in T.items():
        with peca(f'olhos{g_}', *l[0][:2], 0, z=float(l[0][2])):
            for p in l: u = q.uniform(.55, 1.15); placa(Loc(p[0], p[1], -math.degrees(math.atan2(p[0] * .7, 13 + p[1])), p[2]), 'olhos', 0, 0, 0, u, rot=q.uniform(-9, 9), m='lug_olhos')
    # a torre onde ninguém dorme
    tower(-3.4, 12, 3.1, 25, 10, 7., True, 0, 'muro', base=8., sc=.3, collide=False); [win(-3.4 + 3.05 * math.sin(a), 12 - 3.05 * math.cos(a), z, math.degrees(a), .5, 1.5) for z in (15.4, 18.4, 21.4) for a in (-.31, .31)]
    tree(-13.2, 1.4, 5.4, 12, .3, 9.6, False, .5, 1); tree(12.2, 4, 6.4, 21, .34, 11.6, False, .5, 1); L.luz(0, -3.2, 3.4, (.55, .45, 1.), 9., 1.0, 'janela', 0)
    cacos = [(x_, y_) for x_, y_ in ((-2.2, -.6), (-3.1, -1.4), (1.9, -.8), (3.0, -1.9), (.6, -1.8), (-1.2, -2.3), (2.4, -3.0))]; [add('lug_vitral', [(x + a, y + b, .03) for a, b in ((0, 0), (.26, .06), (.1, .3))], [[0, 1, 2]], [[(u, .5), (u + .1, .5), (u + .05, .62)]], 30) for (x, y), u in zip(cacos, (.2, .7, .3, .05, .85, .66, .25))]
    altar(-9.4, -8.6, 62); marca('porta', 0, .4, 180); marca('chega', 0, -14, 180); marca('ini1', -3.4, -6, 0); marca('ini2', 3.4, -6, 0); marca('ini3', 0, -2.6, 0); marca('item1', 9.8, -6.4, 220)
# ================================================================== A PORTA DA MARCHA (Marechal, lampreia)
def porta_lampreia():
    m = 'lug_lodo'; F_ = 3.2; L = Loc(0, F_, 0, 0.); Zc, N = 3.55, 24; an = [2 * math.pi * i / N - math.pi / 2 for i in range(N)]; mi = [(3.45 * math.cos(a), Zc + 3.45 * math.sin(a)) for a in an]; bo = [(5.9 * math.cos(a) * (1 + .06 * abs(math.cos(a))), Zc + 5.4 * math.sin(a)) for a in an]
    boca(L, m, mi, bo, [(0, 2.2), (0, .1), (.10, -.9), (.30, -1.7), (.52, -2.0), (.70, -1.7), (.88, -.7), (1, .6), (1, 3.2)], .3, True, 70); disco(L, 'z_breu', 0, 2.0, Zc, 3.5, 16)
    # três anéis de dentes que rodam uns contra os outros
    for i, (r0, r1, n_, y0, d_) in enumerate(((3.5, 2.75, 22, -.1, 1.15), (2.75, 1.95, 16, .45, .95), (1.95, 1.05, 11, .95, .8))):
        with peca(f'anel{i + 1}', *L.xy(0, y0), 0, z=Zc):
            A = L.sub(0, y0, Zc); A.part('ferro' if i % 2 == 0 else 'z_ouro', lathe('a', [(r1, .0), (r1, .16), ((r0 + r1) / 2, .3), (r0, .16)], n=16, R=eul(90, 0, 0)), .5, ang=40)
            for a in VOLTA(n_): c, s = math.cos(a), math.sin(a); ra = (r0 + r1) / 2 + .1; A.tubo('z_osso', [(c * ra, -.14, s * ra), (c * (ra - d_ * .45), -.52, s * (ra - d_ * .45)), (c * (ra - d_), -.72, s * (ra - d_))], [.20 - .03 * i, .12, 0], n=3, sc=.8)
    with peca('lingua', *L.xy(0, 1.3), 0, z=Zc): A = L.sub(0, 1.3, Zc); A.part('ferro', lathe('d', [(1.12, 0), (1.05, .25), (.5, .45), (0, .5)], n=14, R=eul(90, 0, 0)), .6); A.pinta('lampreia', 0, -.53, 0, 1.25, 1.3)
    L.luz(0, -1.0, Zc + .4, (.42, .95, 1.), 11., 2.4, 'janela', 0); L.seg((-4, 0), (4, 0), .9); [L.seg((k * 3.6, -1.2), (k * 6.2, -.6), 1.1) for k in (-1, 1)]
    # muro com as sete guelras de cada lado, por onde sai água
    for k in (-1, 1):
        muro([(5.6, F_ + 1.), (17.4, F_ + 1.), (17.4, 28)] if k > 0 else [(-17.4, 28), (-17.4, F_ + 1.), (-5.6, F_ + 1.)], 5.4, m, 1.4, sc=.32, passo=4., saia=.7, cortes=(0, 2.6)); tower(k * 17.2, F_ + 1.2, 2.2, 8.6, 9, 4.6, False, 0, m, base=-1.6, sc=.32)
        for i in range(7):
            x = k * (7.0 + i * 1.28); r_ = .52 - .018 * i; Y = -.10; zz = 2.75 + .22 * math.sin(i * .9); disco(L, 'z_breu', x, Y - .04, zz, r_, 9); anel(L, m, x, Y, zz, r_ - .03, .2, .2, 9)
            if i % 2 == 0: L.folha('lug_agua', [[(x - .24, Y - .2, zz - .3), (x + .24, Y - .2, zz - .3)], [(x - .2, Y - .5, zz - .9), (x + .22, Y - .5, zz - .9)], [(x - .3, Y - .75, -.05), (x + .3, Y - .75, -.05)]], .5)
    muro([(17.4, 28), (-17.4, 28)], 5.4, m, 1.2, sc=.32, passo=6, costas=False)
    # estrada afogada, água dos dois lados
    piso('z_laje', -2.6, -18.6, 2.6, F_ - 1.0, .06, 2.4, .3); [bx('pedra', (k * 2.75, y, -.4), (.34, 3.2, .62), sc=.5) for k in (-1, 1) for y in (-16.8, -13.4, -10, -6.6, -3.2)]
    for k in (-1, 1): x0, x1 = (2.9, 15.6) if k > 0 else (-15.6, -2.9); folha('lug_agua', [[(x, y, .035) for x in np.linspace(x0, x1, 4)] for y in np.linspace(-16.5, F_ - .2, 5)], .12)
    # botinhas de quem marchou: diminuem até a porta
    for k in (-1, 1):
        for i in range(8): u = i / 7; y = -15.4 + 14.4 * u; s = 1.35 - .62 * u; [bota(Loc(k * 3.25, y, 180 + R.uniform(-9, 9), .0), d * .13 * s, R.uniform(-.05, .05), s, 0, i == 6 and k > 0) for d in (-1, 1)]; seg((k * 3.25, -15.6), (k * 3.25, -.6), .3)
    # régua de medir criança
    M_ = Loc(4.7, -4.2, -16, 0.); M_.viga('z_tabua', (0, 0, -.4), (0, 0, 2.7), .2); M_.bx('ferro', (.35, -.02, 1.18), (.95, .12, .07)); [M_.bx('z_osso', (0, -.115, .5 + i * .17), (.18 if i % 3 else .24, .02, .03)) for i in range(10)]; placa(M_, 'marcha', .1, -.17, 2.15, 1.85, tabua='z_tabua', rot=2); M_.col(0, 0, .35); marca('ler1', *M_.xy(-.4, -1.6), 180)
    B = L.sub(-5.3, -2.7); B.bx('pedra', (0, 0, -.8), (1.0, .9, 3.3), sc=.6); B.bx('pedra', (0, 0, 2.5), (1.25, 1.1, .2), sc=.6, fundo=True); batente(B, 0, -.47, 1.62, ('javali', 'sapo', 'coruja'), .47); B.col(0, 0, .75)
    # tambores de marcha, estandartes, faróis
    for x, y, d in ((-4.5, -6.4, 0), (-5.6, -5.4, 1), (5.9, -7.2, 0)): T = Loc(x, y, R.uniform(0, 90), .28 if d else 0.); T.part('z_azul', lathe('t', [(.36, 0), (.38, .06), (.38, .5), (.36, .56), (0, .55)], n=9, R=eul(84, 0, 0) if d else None), .8); T.col(0, 0, .45); [T.part('z_ouro', lathe('t', [(.39, z), (.395, z + .05)], n=9, R=eul(84, 0, 0) if d else None), .8) for z in (.02, .48)]
    for k in (-1, 1): L.tubo('ferro', [(k * 8.6, .1, 5.2), (k * 8.6, -.9, 6.9), (k * 8.6, -1.1, 7.0)], .05, n=4); L.folha('z_azul', [[(k * 8.6 - .62, -.98, 6.85), (k * 8.6, -1.02, 6.9), (k * 8.6 + .62, -.98, 6.85)], [(k * 8.6 - .6, -1.1, 5.4), (k * 8.6, -1.2, 5.4), (k * 8.6 + .6, -1.05, 5.4)], [(k * 8.6 - .55, -1.0, 4.0), (k * 8.6, -1.05, 3.4), (k * 8.6 + .5, -.95, 4.05)]], .7); L.pinta('lampreia', k * 8.6, -1.24, 5.6, .95, 1.0)
    for k, y in ((-1, -11.6), (1, -11.6), (-1, -2.6), (1, -2.6)): bx('pedra', (k * 3.9, y, -.4), (.55, .55, .9), sc=.6); tubo('ferro', [(k * 3.9, y, .4), (k * 3.9, y, 2.4)], .05, 4); lampiao(Loc(k * 3.9, y, 0, 0.), 0, 0, 2.4, 1.0, 7., (.45, .95, 1.)); col(k * 3.9, y, .45)
    # do outro lado: mastros de galé e o quartel
    for x, y, h, t_ in ((-7, 14, 15, 3), (1.5, 17, 18, -2), (9, 13, 14, 4)):
        with inclina((x, y, 0), 0, t_, 0): tubo('casca', [(x, y, 0), (x, y, h)], [.3, .12], 5); viga('casca', (x - 3.4, y, h * .78), (x + 3.4, y, h * .82), .2); folha('cou_trapo', [[(x - 3 + i * 1.5, y - .1, h * .78) for i in range(5)], [(x - 2.8 + i * 1.4, y - .5, h * .56 + .5 * math.sin(i * 2.)) for i in range(5)]], .4); [tubo('lug_corda', [(x + k * 3.3, y, h * .8), (x, y, h * .98)], .03, 3) for k in (-1, 1)]
    altar(-9.2, -9.6, 58); marca('porta', 0, .2, 180); marca('chega', 0, -14, 180); marca('ini1', -7.4, -4, 20); marca('ini2', 7.8, -4.4, -20); marca('ini3', 0, -3.4, 0); marca('item1', 12.6, 1.2, 200)
# ================================================================== O SOLAR DO ESCUDO RASPADO
def cao(L, x, y, z, s=1., rot=0, m='lug_estatua'):
    """cão de pedra sentado, de coleira, com o focinho cortado rente: não tem rosto"""
    P = L.sub(x, y, z, rot); k = lambda *p: tuple(v * s for v in p)
    P.part(m, loft('corpo', [(k(0, .20, 0), .36 * s, .52 * s), (k(0, .22, .30), .43 * s, .56 * s), (k(0, .12, .72), .37 * s, .43 * s), (k(0, -.02, 1.16), .32 * s, .31 * s), (k(0, -.10, 1.50), .23 * s, .24 * s), (k(0, -.10, 1.74), .19 * s, .20 * s)], n=9), .5, ang=50)
    P.part(m, loft('cabeca', [(k(0, .26, 1.94), 0, 0), (k(0, .20, 1.96), .17 * s, .17 * s), (k(0, .02, 2.0), .23 * s, .225 * s), (k(0, -.18, 1.95), .205 * s, .20 * s), (k(0, -.30, 1.90), .175 * s, .165 * s), (k(0, -.301, 1.90), 0, 0)], n=9, front=(0, 0, 1)), .7, ang=35)
    for a in (-1, 1): P.tubo(m, [k(a * .20, -.12, 1.12), k(a * .24, -.36, .62), k(a * .22, -.36, .10)], [.12 * s, .10 * s, .085 * s], n=6, sc=.7); P.bx(m, k(a * .22, -.46, 0), k(.2, .36, .13), sc=.7, taper=.8); P.part(m, loft('coxa', [(k(a * .36, .30, .1), .13 * s, .30 * s), (k(a * .40, .28, .42), .15 * s, .30 * s), (k(a * .34, .26, .74), 0, 0)], n=6), .6); P.tubo(m, [k(a * .17, .04, 2.12), k(a * .29, .02, 2.05), k(a * .31, -.03, 1.74)], [.09 * s, .10 * s, 0.], n=4, sc=.7)
    P.part('z_couro', lathe('col', [(.215 * s, 0), (.25 * s, .02 * s), (.25 * s, .13 * s), (.205 * s, .15 * s)], n=9), 1., k(0, -.10, 1.55)); P.part('ferro', lathe('m', [(.065 * s, 0), (.065 * s, .02 * s), (0, .02 * s)], n=7, R=eul(90, 0, 0)), 1., k(0, -.355, 1.55))
def porta_solar():
    m = 'lug_solar'; T_ = 5.2; W_, F_ = 21, 4.
    muro([(-W_, 27, -3), (-W_, F_, -1.4), (-3.5, F_, -1.4)], T_, m, 1., sc=.34, passo=4.4); muro([(3.5, F_, -1.4), (W_, F_, -3.5), (W_, 27, -5.5)], T_, m, 1., sc=.34, passo=4.4); muro([(W_, 27, -5.5), (-W_, 27, -4)], T_, m, 1., sc=.34, passo=6, costas=False)
    for x in (-19.8, -14.4, -9.4, 9.4, 14.4, 19.8): bx('pedra', (x, F_ - .55, -2.5), (1.0, 1.0, 8.1), sc=.5); esfera(Loc(x, F_ - .5, 0, 0.), 'pedra', 0, 0, 5.95, .44, 8)
    for x in list(np.arange(-19, -4, 1.05)) + list(np.arange(5, 20, 1.05)): tubo('ferro', [(x, F_, T_ + .15), (x, F_ + .05, T_ + .55), (x, F_ + .62, T_ + 1.0)], [.045, .04, 0.], 3)          # pontas viradas para dentro: não são para quem chega
    # pórtico
    D_ = Loc(0, F_, 0, 0.)
    for k in (-1, 1): D_.bx('pedra', (k * 3.55, -.4, -1.4), (2.3, 2.6, 2.4), sc=.5); D_.bx(m, (k * 3.5, -.3, 1.), (1.9, 2.2, 6.2), sc=.34); D_.bx('pedra', (k * 3.5, -.3, 7.2), (2.3, 2.6, .35), sc=.5, fundo=True); D_.bx(m, (k * 3.5, -.2, 7.5), (1.5, 1.7, 2.1), sc=.34, taper=.85); D_.part('pedra', lathe('p', [(.62, 0), (.5, .5), (.18, 1.5), (0, 2.5)], n=4), .5, (k * 3.5, -.2, 9.55), 45); D_.seg((k * 3.5, -1.1), (k * 3.5, .6), 1.25)
    D_.wall((-2.7, 0), (2.7, 0), 9.4, 1.4, m=m, holes=[(2.7, 4.9, 4.7, 0)], collide=False, sc=.34, step=1.8, cortes=(6.4, 8.), base=0.); cantos(D_.p(0, 0), 0, 4.5, 5.7, 4.9, 4.7, 1.4, m, bw=.5, sc=.34); arch(D_.p(0, -.72), 0, 4.5, 5.7, .55, 'pedra', bw=.5, N=6); arch(D_.p(0, -.45), 0, 4.0, 5.3, .5, 'pedra', bw=.34, N=6)
    o = [(-3.0, 0), (3.0, 0), (3.0, .5), (0, 3.3), (-3.0, .5)]; D_.part(m, plate('front', o, 1.3), .4, (0, 0, 9.4), ang=30); [D_.viga('pedra', (k * 3.2, -.15, 9.7), (0, -.15, 12.9), 1.7, .28, sc=.5) for k in (-1, 1)]
    # portas: carvalho e ferro, argolas em forma de coleira, arranhões na altura de um cão
    o = [(0, 0), (2.02, 0), (2.02, 1.85), (1.86, 2.9), (1.44, 3.85), (.8, 4.75), (0, 5.4)]
    for k in (-1, 1):
        D_.part('z_tabua', plate('f', [(k * a, b) for a, b in o], .2), .55, (0, -.1, .0), ang=30); [D_.bx('ferro', (k * w / 2, -.24, z), (w - .1, .06, .2)) for z, w in ((.55, 2.), (2.0, 2.), (3.45, 1.6))]; [D_.part('ferro', loft('cr', [((k * x, -.26, z + .1), .06, .06, (0, -1, 0)), ((k * x, -.36, z + .1), 0, 0, (0, -1, 0))], n=4), 1.) for x in (.35, .9, 1.5) for z in (.55, 2.0)]
        D_.part('ferro', lathe('b', [(.14, 0), (.10, .06), (0, .08)], n=7, R=eul(90, 0, 0)), 1., (k * .42, -.22, 1.62)); D_.part('z_couro', lathe('c', [(.20, -.03), (.20, .03), (.165, .03), (.165, -.03), (.20, -.03)], n=10, R=eul(78, 0, 0)), 1., (k * .42, -.34, 1.42)); D_.bx('z_ouro', (k * .42, -.40, 1.18), (.09, .03, .08))
    placa(D_, 'garra', -.95, -.225, .95, .62, .8); placa(D_, 'garra', 1.0, -.225, .8, .5, .62, vira=True)
    # o escudo raspado, com garras por baixo da raspagem que passam para a parede
    o = [(-1.02, .95), (1.02, .95), (1.02, -.02), (.80, -.62), (.42, -1.02), (0, -1.28), (-.42, -1.02), (-.80, -.62), (-1.02, -.02)]; [D_.part('pedra', plate('e', [(a * q, b * q) for a, b in o], t), .5, (0, y, 8.0), ang=30) for q, t, y in ((1.42, .3, -.8), (1.24, .34, -.88))]; D_.pinta('raspado', 0, -1.07, 7.88, 2.44, 2.72); D_.bx('pedra', (0, -.8, 9.4), (3.7, .6, .22), fundo=True)
    placa(D_, 'garra', .55, -1.09, 7.75, 1.5, 2.1, giro=-8); placa(D_, 'garra', 1.75, -.735, 6.75, 1.3, 1.9, giro=-8)
    for k in (-1, 1): cao_ = Loc(k * 5.9, -.9, k * 8); cao_.bx('pedra', (0, 0, -.6), (1.7, 2.1, .95), sc=.5); cao_.bx(m, (0, 0, .35), (1.4, 1.8, .85), sc=.5); cao_.bx('pedra', (0, 0, 1.2), (1.62, 2.0, .18), sc=.5, fundo=True); cao(cao_, 0, .05, 1.38, 1.18); cao_.seg((0, -.5), (0, .5), .95)
    # gancho da coleira: vazio, com o gasto redondo na pedra e a corrente solta
    H_ = D_.sub(2.62, -1.42); H_.bx('ferro', (0, 0, 1.18), (.2, .05, .34)); H_.tubo('ferro', [(0, -.03, 1.42), (0, -.22, 1.38), (0, -.27, 1.24), (0, -.19, 1.17)], [.032, .03, .026, .0], n=5); corrente('ferro', H_.p(.0, -.04, 1.22), H_.p(.05, -.10, .62), 0, 4, .02); H_.part('ferro', lathe('g', [(.06, 0), (.06, .02), (.04, .02), (.04, 0), (.06, 0)], n=6, R=eul(70, 0, 0)), 1., (.05, -.1, .56)); marca('coleira', *H_.xy(-.2, -1.1), 200)
    for k in (-1, 1): D_.tubo('ferro', [(k * 3.45, -1.4, 3.7), (k * 3.45, -1.95, 3.9), (k * 3.45, -2.05, 3.6)], .035, n=4); lampiao(D_, k * 3.45, -2.05, 3.2, 1.25, 8.)
    placa(D_, 'caes', 3.62, -1.66, 2.15, 1.3, tabua='ferro'); marca('ler1', *D_.xy(3.3, -2.9), 180); batente(D_, -3.55, -1.72, 1.75, ('javali', 'sapo', 'coruja', 'lampreia'), .44)
    # cascalho branco varrido, meio-fio, lampiões
    piso('lug_cascalho', -3.3, -17.5, 3.3, F_ - .2, .035, 2.6, .4, gira=True); piso('lug_cascalho', -8.4, -3.2, -3.3, F_ - .5, .035, 2.6, .4); piso('lug_cascalho', 3.3, -3.2, 8.4, F_ - .5, .035, 2.6, .4)
    for k in (-1, 1): [bx('pedra', (k * 3.42, y, -.2), (.24, 3.3, .34), sc=.6) for y in (-15.8, -12.4, -9., -5.6)]; bx('pedra', (k * 5.9, -3.3, -.2), (5.1, .24, .34), sc=.6)
    for k in (-1, 1):
        for y in (-5.4, -13.4): bx('pedra', (k * 4.3, y, -.2), (.5, .5, .45), sc=.7); tubo('ferro', [(k * 4.3, y, .2), (k * 4.3, y, 2.5)], [.05, .035], 5); lampiao(Loc(k * 4.3, y, 0, 0.), 0, 0, 2.5, 1.0, 7.5); col(k * 4.3, y, .42)
    # sebes mortas, podadas em bola
    for k in (-1, 1):
        for y in (-9.4, -16.6): L = Loc(k * 4.6, y, 0, 0.); L.tubo('casca', [(0, 0, -.2), (0, 0, .8)], .06, n=5); esfera(L, 'lug_sebe', 0, 0, 1.25, .62, 8, 1.4); col(k * 4.6, y, .45)
    # o casarão por trás do muro: janela acesa com alguém parado
    C = Loc(-3, 15.5, 0, 0.); C.wall((-9, -3.6), (9, -3.6), 9.6, .6, m=m, collide=False, sc=.3, step=6, cortes=(5.2,), costas=False); C.wall((9, -3.6), (9, 5), 9.6, .6, m=m, collide=False, sc=.3, step=6, cortes=(5.2,), costas=False); C.wall((-9, 5), (-9, -3.6), 9.6, .6, m=m, collide=False, sc=.3, step=6, cortes=(5.2,), costas=False); telhado(C.sub(0, .7), 'telha', 18, 8.6, 9.6, 5.2, bei=.5, cede=.1, cols=5, empena=m); [C.bx(m, (x, 1.2, 12.), (1.3, 1.1, 5.2), sc=.4) for x in (-6.2, 4.8)]
    for x in (-5.5, 6.): win(*C.p(x, -3.95, 6.9), 0, .34, 1.7)
    win(*C.p(.6, -3.95, 6.4), 0, .62, 2.5); arch(C.p(.6, -3.95, 6.35), 0, 1.3, 2.65, .4, bw=.24, N=3); C.bx('ferro', (.6, -4.02, 6.4), (.07, .05, 2.4)); [C.bx('ferro', (.6, -4.02, 6.4 + z), (1.24, .05, .06)) for z in (.75, 1.5)]; add('z_breu', [C.p(.6 + a * 1.15, -4.01, 6.4 + b * 1.15) for a, b in ((-.10, 0), (.40, 0), (.38, .62), (.27, .80), (.27, 1.02), (.18, 1.12), (.08, 1.02), (.08, .80), (-.10, .62))], [list(range(9))], [[(0, 0)] * 9], 30)
    tower(10.5, 17, 2.6, 15, 10, 6.5, True, 0, m, base=0., sc=.3, collide=False); win(9.6, 14.42, 11.2, -18, .32, 1.4); luz(-2.4, 10.4, 7.6, (1., .5, .18), 9., .9, 'janela', 0); luz(0, .4, 6.6, (1., .62, .34), 8., .9, 'janela', 0)
    marca('porta', 0, 1.6, 180); marca('chega', 0, -14, 180); marca('ini1', -8.5, -6, 20); marca('ini2', 8.5, -6, -20); marca('ini3', 0, -4, 0); marca('item1', -11.2, 1.8, 60); marca('escudo', 0, -3, 180); seg((-2.6, F_), (2.6, F_), .9)
# ================================================================== CARDAL
def casa_queimada(x, y, rot, s=1., alt=6.4, forno=True, porta_=False):
    """chaminé de pé, soleira de pedra e o que o fogo deixou do madeirame; a lareira dá para -Y local"""
    L = Loc(x, y, rot, 0.); q = R; t = q.uniform(-1.6, 1.6); m = 'lug_queimado'
    [L.bx('muro', (k * .82, 0, -.4), (.62, 1.35, 1.75), sc=.45) for k in (-1, 1)]; L.bx('muro', (0, .38, -.4), (1.1, .6, 1.75), sc=.45); L.bx('pedra', (0, -.12, 1.3), (2.5, 1.7, .22), sc=.6, fundo=True); L.bx('muro', (0, .1, 1.5), (2.1, 1.3, .9), sc=.45, taper=.62); L.bx('muro', (0, .1, 2.3), (1.15, 1., alt - 2.3), 0, (t, -t), sc=.45, taper=.74); L.bx('pedra', (0, .1 - math.sin(rad(t)) * (alt - 2.3), alt - .08), (1.15, 1.05, .22), 0, (t, -t), sc=.6, fundo=True); L.bx('pedra', (0, -.55, -.1), (1.9, 1.0, .16), sc=.6); L.col(0, 0, 1.15)
    if forno: L.part('z_brasa', lathe('b', [(.40, 0), (.22, .12), (0, .17)], n=7), .8, (0, -.2, .05)); L.luz(0, -.25, .3, (1., .42, .12), 13., 2.5, 'fogo', .42); L.viga('casca', (-.35, -.3, .1), (.3, .0, .24), .11)
    w, d = 5.2 * s, 4.4 * s; y0 = -d + .7; e = -1 if x < 0 else 1
    for a, b in (((-w / 2, .4), (-w / 2, y0)), ((-w / 2, y0), (-.9, y0)), ((w / 2, y0), (w / 2, .4)), ((-w / 2, .4), (-1.2, .4)), ((1.2, .4), (w / 2, .4))): L.viga('musgo', (*a, -.02), (*b, .02), .36, .5, sc=.5)          # soleira de pedra
    for a, b, h in ((-e * w / 2, y0, 2.0), (-e * w / 2, .4, 2.4), (-.9, y0, 2.2), (.6, y0, 1.1)):
        h *= q.uniform(.5, 1.1); z = V(q.uniform(-.14, .14), q.uniform(-.14, .14)); L.viga(m, (a, b, -.2), (a + z[0], b + z[1], h), .24, w2=.13); L.col(a, b, .3)
    e = -1 if x < 0 else 1; [L.viga(m, (e * w / 2, y_, -.2), (e * w / 2, y_, 2.7), .22) for y_ in (.4, y0)]; L.viga(m, (e * w / 2, .55, 2.65), (e * w / 2, y0 - .15, 2.65), .2); c = (y0 + .4) / 2; L.viga(m, (e * w / 2, .75, 2.5), (e * w / 2, c - .12, 4.7), .18); L.viga(m, (e * w / 2, y0 - .35, 2.5), (e * w / 2, c - .35 * q.random(), 4.3), .18, w2=.12); L.viga(m, (e * w / 2, c, 4.45), (e * w / 2 - e * 2.4, c, 4.0 - q.random()), .17, w2=.1)          # empena sem telhado
    L.viga(m, (-e * w / 2, .4, 2.3), (-e * (w / 2 - .3), y0 + .4, 1.7), .19); L.viga(m, (w / 2 - .2, .3, 1.9), (w / 2 - 1.8, -1.9, .05), .2, w2=.14); L.viga(m, (-1.4, -.6, .1), (.6, y0 + .3, .32), .2, w2=.13); L.viga(m, (-w / 2 + .3, -1.4, .08), (-.4, -2.3, .12), .15); L.col(e * w / 2, y0, .3)
    L.seg((-w / 2, .4), (-w / 2, y0), .36); L.seg((w / 2, .4), (w / 2, y0), .36); L.seg((-w / 2, y0), (-1.0, y0), .3)
    if porta_: L.bx(m, (-.16, y0, 0), (.98, .09, 2.02), 0, (0, 0), sc=.7); [L.bx(m, (-.16 + k * .58, y0, -.1), (.16, .2, 2.3)) for k in (-1, 1)]; L.bx(m, (-.16, y0, 2.14), (1.5, .22, .18), fundo=True); L.pinta('marca', -.16, y0 - .06, 1.2, .8, .84); L.seg((-.7, y0), (.4, y0), .3)
    return L
def forcado(L, s=1., inclina=(4, -7)):
    """o forcado de estábulo da tela de título: dois dentes, cabo torto, fincado pelo pé"""
    Q = eul(*inclina, 0); f = lambda *p: L.p(*(Q @ V(*p) * s)); tubo('z_tabua', [f(0, 0, -.35), f(.006, 0, .30), f(.012, 0, .72), f(-.004, 0, 1.2)], [0.033, 0.034, 0.033, 0.034], 7, 1.6); tubo('ferro', [f(-.004, 0, 1.13), f(-.004, 0, 1.17), f(0, 0, 1.25)], [0.040, 0.048, 0.034], 7); tubo('z_couro', [f(.004, 0, .50), f(.006, 0, .64)], [0.040, 0.042], 7)
    for k in (-1, 1): tubo('ferro', [f(-.004, 0, 1.22), f(k * .045, 0, 1.262), f(k * .082, .012, 1.315), f(k * .086, .016, 1.43), f(k * .076, 0, 1.57), f(k * .066, -.04, 1.71)], [0.026, 0.026, 0.024, 0.022, 0.017, 0.000], 6)
    return f
def cardal():
    m = 'lug_queimado'
    for a in ((-10.4, -7.0, 124, 1., 6.8, 1), (9.6, -10.2, -128, 1., 5.6, 0, 1), (13.8, 1.8, -84, 1., 7.4, 1), (-15.0, 1.6, 84, .95, 7.0, 0, 1), (8.2, 13.2, -30, 1.05, 6.2, 1), (-3.6, 14.4, 12, 1.1, 8.0, 1), (-14.8, 15.4, 40, .9, 5.4, 0)): casa_queimada(a[0], a[1], a[2], a[3], a[4], bool(a[5]), len(a) > 6)
    # o garfo e a coleira, no meio da praça
    part('lug_cinza', loft('m', [((0, 0, -.1), 3.2, 2.9, (0, 0, 1)), ((0, 0, .10), 2.0, 1.75, (0, 0, 1)), ((.05, 0, .28), .55, .5, (0, 0, 1)), ((.05, 0, .30), 0, 0)], n=11, shape=lambda u, v: 1 + .12 * math.sin(u * 19)), .5); F = Loc(.05, 0, 24, .20); f = forcado(F, 1.22); col(.05, 0, .38); c = f(-.080, .0, 1.36)
    with peca('coleira', c[0], c[1], 24, z=c[2]):
        L = Loc(c[0], c[1], 24, c[2]); M = eul(84, 0, 20); pf = [(.112, -.017), (.120, .0), (.112, .017), (.104, .0), (.112, -.017)]; p = lathe('c', pf, n=14, R=M); p.v = (p.v * V(1, 1, 1.12) + V(.0, -.005, -.112)) * 1.3; L.part('z_couro', p, 2.4, ang=50); L.bx('ferro', (.123, -.04, -.17), (.06, .042, .055), 0, (0, 20)); L.part('ferro', lathe('p', [(.058, -.006), (.058, .006), (0, .006)], n=8, R=eul(90, 0, 20)), 1.6, (.0, -.02, -.375)); L.pinta('raspado', 0, -.032, -.377, .085, .092, rot=20)
    marca('ler1', .05, -1.2, 180); marca('garfo', .05, 0, 24)
    # poço com a cobertura caída
    W = Loc(5.6, 5.4, -20, 0.); W.part('muro', lathe('p', [(1.2, -.3), (1.14, .7), (.9, .74), (.88, .1)], n=10), .5); add('z_breu', [W.p(math.cos(a) * .92, math.sin(a) * .92, .2) for a in VOLTA(10)], [list(range(10))], [[(0, 0)] * 10], 30); W.col(0, 0, 1.4); W.viga(m, (-1.15, 0, -.1), (-1.05, 0, 2.3), .17); W.viga(m, (1.15, 0, -.1), (1.2, .1, 1.1), .17, w2=.09); W.viga(m, (-1.2, 0, 2.1), (.9, -1.5, .1), .14); W.viga(m, (.7, -1.6, .08), (2.3, -.9, .1), .13); balde(*W.xy(-1.3, -1.2), 1.1, 0., 40, m); marca('ler2', *W.xy(-.4, -1.9), 160)
    # berço que balança sozinho, e o cavalinho igual ao da cela
    with peca('berco', -4.6, 3.4, 32, z=0.):
        B = Loc(-4.6, 3.4, 32, 0.); B.bx(m, (0, 0, .16), (.52, .96, .05), fundo=True, sc=1.); [B.bx(m, (k * .27, 0, .16), (.045, .96, .34), 0, (0, k * 12), sc=1.) for k in (-1, 1)]; [B.bx(m, (0, k * .48, .14), (.6, .05, h), sc=1.) for k, h in ((-1, .42), (1, .74))]; [B.tubo(m, [(a, k * .38, .05 + .10 * abs(a) * 3.) for a in (-.36, -.18, 0, .18, .36)], .03, n=4) for k in (-1, 1)]; B.folha('z_linho', [[(-.2, y, .30), (0, y, .40), (.2, y + .04, .32), (.36, y, .12)] for y in (-.38, 0, .3)], 1.)
    col(-4.6, 3.4, .62); marca('ler3', -4.0, 2.2, 150); K = Loc(-3.3, 2.9, -50, 0.); K.bx(m, (0, 0, .13), (.30, .09, .11), 0, (0, 0), sc=1.5); [K.bx(m, (a * .11, b * .03, 0), (.035, .035, .14)) for a, b in ((-1, -1), (1, -1), (-1, 1))]; K.viga(m, (-.12, 0, .21), (-.19, 0, .35), .07); K.viga(m, (-.17, 0, .34), (-.28, 0, .31), .06)
    # estacas de trela: os cães da casa esperaram aqui
    for x, y, a in ((2.6, -7.4, 20), (3.9, -6.6, 80), (4.8, -8.0, -30)): viga('ferro', (x, y, -.1), (x + .04, y, .75), .06, w2=.045); corrente('ferro', (x, y, .62), (x + math.cos(rad(a)) * 1.2, y + math.sin(rad(a)) * 1.2, .03), .08, 5, .02)
    part('z_couro', lathe('c', [(.13, 0), (.13, .05), (.11, .05), (.11, 0), (.13, 0)], n=8, R=eul(14, 0, 0)), 1., (4.95, -5.5, .02)); marca('ler4', 3.4, -5.4, 0)
    # mesa posta, cama de ferro, panela, carroça tombada
    T1 = Loc(-9.4, -6.2, 124, 0.); T1.bx(m, (0, -1.2, .68), (1.5, .8, .08), 0, (0, 6), fundo=True); [T1.bx(m, (a * .6, -1.2 + b * .28, -.05), (.09, .09, .72)) for a, b in ((-1, -1), (-1, 1), (1, 1))]; tigela(*T1.xy(-.3, -1.3), .80, .14, 'z_osso'); tigela(*T1.xy(.2, -1.1), .75, .14, 'z_osso'); T1.col(0, -1.2, .7)
    Cm = Loc(11.4, 3.0, 6, 0.); [Cm.tubo('ferro', [(k * .45, y, 0), (k * .45, y, .95 if y > 0 else .6), (0, y, 1.15 if y > 0 else .75), (-k * .0, y, 1.15 if y > 0 else .75)], .022, n=3) for k in (-1, 1) for y in (-.95, .95)]; [Cm.viga('ferro', (k * .45, -.95, .36), (k * .45, .95, .36), .045) for k in (-1, 1)]; [Cm.viga('ferro', (-.45, y, .36), (.45, y, .33), .03) for y in (-.6, -.2, .2, .6)]; Cm.seg((0, -.8), (0, .8), .5)
    Q = Loc(-3.4, -12.6, 25, 0.); Q.bx(m, (0, 0, .42), (1.5, 2.5, .1), 0, (0, 24), fundo=True); Q.bx(m, (.68, 0, .2), (.09, 2.5, .4), 0, (0, 24)); roda(Q, .9, -.7, .45, .55, rot=90, tilt=16, m=m); roda(Q, -1.5, 1.0, .05, .55, tilt=-84, m=m); [Q.viga(m, (k * .4, -1.2, .45), (k * .3, -2.7, .08), .1) for k in (-1, 1)]; Q.seg((0, -1), (0, 1), .85)
    # brasas teimosas, cinza, entulho
    for x, y, k in ((1.0, -.7, 1), (10.4, -7.6, 1), (-12.4, 3.0, 1), (6.4, 10.6, 0)): part('z_brasa', lathe('b', [(.34, 0), (.16, .08), (0, .11)], n=6), .8, (x, y, 0)); viga('casca', (x - .4, y - .1, .08), (x + .35, y + .15, .16), .12); luz(x, y, .2, (1., .44, .14), 9., 1.7 if k else 0, 'fogo', .26)
    for x, y, r in ((-8.6, -5.6, 2.2), (7.8, -8.8, 2.), (11.4, 1.6, 2.2), (7.2, 11.4, 2.), (-3.2, 11.8, 2.2), (-12.6, 1.4, 2.)): part('lug_cinza', loft('c', [((0, 0, -.02), r, r * .8, (0, 0, 1)), ((0, 0, .10), r * .6, r * .5, (0, 0, 1)), ((0, 0, .15), 0, 0)], n=9, shape=lambda u, v: 1 + .2 * math.sin(u * 17 + x)), .5, (x, y, 0), R.uniform(0, 360), 80)
    pedrinhas([(R.uniform(-20, 20), R.uniform(-20, 20)) for _ in range(12)], (.14, .32)); tree(-12.4, 8.6, 5.6, 31, .3, dens=.6, lod=1); tree(18.4, -10.4, 6.4, 45, .34, dens=.6, lod=1); [ossinho(R.uniform(-9, 9), R.uniform(-9, 9), R.uniform(0, 180), 1.) for _ in range(4)]
    altar(-8.6, 7.6, 50); marca('chega', 0, -21, 180); marca('item1', 9.6, 17.6, 0); marca('item2', -17.0, 3.4, 90); marca('ini1', -7, -2, 0); marca('ini2', 8, -3, 0); marca('ini3', 1, 11, 0)
# ================================================================== MARCOS DO CAMINHO
def saco(x, y, s=1., z=0., tomba=None, m='z_linho'):
    p = loft('saco', [((0, 0, 0), .26 * s, .22 * s), ((0, 0, .22 * s), .33 * s, .27 * s), ((.02, 0, .50 * s), .22 * s, .18 * s), ((0, 0, .60 * s), .06 * s, .05 * s), ((.02, 0, .72 * s), .11 * s, .08 * s)], n=6); p.v = p.v if tomba is None else p.v @ eul(82, 0, 0).T + V(0, 0, .2 * s); part(m, p, 1.2, (x, y, z), R.uniform(0, 360) if tomba is None else tomba, 60)
def corvo(L, x, y, z, rot=0, s=1.): P = L.sub(x, y, z, rot); k = lambda *p: tuple(a * s for a in p); P.part('z_escuro', loft('corvo', [(k(0, .34, .10), .05 * s, .012 * s), (k(0, .16, .14), .06 * s, .05 * s), (k(0, 0, .20), .085 * s, .10 * s), (k(0, -.10, .30), .055 * s, .055 * s), (k(0, -.15, .36), .05 * s, .05 * s), (k(0, -.21, .355), .018 * s, .018 * s), (k(0, -.30, .33), 0, 0)], n=5, front=(0, 0, 1)), 1.4, ang=70)
def cova(x, y, rot=0, s=1.): L = Loc(x, y, rot, 0.); L.part('musgo', loft('c', [((0, -.9 * s, 0), .30, .06, (0, 1, 0)), ((0, 0, .02), .44, .22, (0, 1, 0)), ((0, .9 * s, 0), .32, .06, (0, 1, 0))], n=6, front=(0, 0, 1)), .6); L.viga('z_tabua', (0, 1.15 * s, -.2), (.05, 1.18 * s, 1.0), .09); L.viga('z_tabua', (-.3, 1.12 * s, .68), (.32, 1.12 * s, .72), .08); L.col(0, 1.15 * s, .3)
def seta(x, y, z, c, dire, w=1.3, h=.46):
    """tábua apontando para o rumo dire (graus, 0 = +x, 90 = para o fundo); o letreiro fica sempre para o lado de quem chega"""
    v = math.cos(rad(dire)) < 0; L = Loc(x, y, dire - 180 if v else dire, 0.); s = -1 if v else 1; x0, y0, x1, y1 = [q / 1024 for q in PL[c]]; x1 = x0 + (x1 - x0) * .885; a, b = s * .15 - w / 2, s * .15 + w / 2; Y = -.10
    add('lug_placas', [L.p(a, Y, z - h / 2), L.p(b, Y, z - h / 2), L.p(b, Y, z + h / 2), L.p(a, Y, z + h / 2)], [[0, 1, 2, 3]], [[(x0, 1 - y1), (x1, 1 - y1), (x1, 1 - y0), (x0, 1 - y0)]], 30); e = b if s > 0 else a; q = [(e, z - h * .47), (e + s * .3, z), (e, z + h * .47)]; o = [(a, z - h * .47), (b, z - h * .47), (b, z + h * .47), (a, z + h * .47)]
    add('z_tabua', [L.p(k, Y, j) for k, j in q], [[0, 1, 2][::s]], [[(0, 0), (.3, .2), (0, .4)][::s]], 30); add('z_tabua', [L.p(k, Y + .05, j) for k, j in o], [[3, 2, 1, 0]], [[(0, 0), (0, .8), (.3, .8), (.3, 0)]], 30); add('z_tabua', [L.p(k, Y + .05, j) for k, j in q], [[2, 1, 0][::s]], [[(0, 0), (.3, .2), (0, .4)][::s]], 30)
def cruzeiro():
    n = 8; [part('pedra', lathe('d', [(r + .06, -.4), (r, h - .04), (r - .05, h), (0, h)], n=n, R=eul(0, 0, 22.5)), .5, (0, 0, 0), 0, 30) for r, h in ((2.3, .22), (1.65, .46), (1.05, .72))]; col(0, 0, 2.55); L = Loc(0, 0, 0, 0.); L.part('pedra', lathe('f', [(.36, .7), (.30, 1.0), (.23, 1.15), (.19, 3.5), (.30, 3.65), (.34, 3.8)], n=8), .6); L.bx('pedra', (0, 0, 3.8), (.92, .92, .95), sc=.6); L.bx('pedra', (0, 0, 4.75), (1.12, 1.12, .14), sc=.6, fundo=True)
    L.bx('pedra', (0, 0, 4.85), (.30, .26, 2.0), sc=.6); L.bx('pedra', (0, 0, 5.75), (1.5, .24, .30), sc=.6, fundo=True); [L.bx('pedra', (k * .78, 0, 5.68), (.14, .3, .44), sc=.6, fundo=True) for k in (-1, 1)]
    for i, c in enumerate(('javali', 'lampreia', 'coruja', 'sapo')): K = L.sub(0, 0, 0, i * 90); K.pinta(c, 0, -.475, 4.27, .80, .86); K.tubo('lug_cera', [(-.2 + .1 * i, -.48, 3.86), (-.18 + .1 * i, -.5, 3.45 - .1 * i)], [.05, .02], n=4)
    [L.tubo('ferro', [(k * .72, -.14, 5.72), (k * .74, -.16, 5.2 - .2 * k)], .025, n=3) for k in (-1, 1)]; velas(0, -.75, .72, 4, 0, 6, .2); velas(-1.15, -.9, .46, 3, .8, 7, .2); velas(1.2, -.75, .46, 3, 0, 6, .2); altar(0, -3.5, 0, 1.7)
    # placas: rumos de verdade a partir do cruzeiro (o lugar é girado .9 no mundo)
    g = .9; rumo = lambda X, Z: math.degrees(math.atan2(-((X - 97) * math.sin(g) + (Z + 51) * math.cos(g)), (X - 97) * math.cos(g) - (Z + 51) * math.sin(g)))
    for x, y, l in ((-3.5, -2.3, (('poeira', 0, 0), ('sede', -338, 193), ('vigilia', 176, -478))), (3.6, -2.1, (('canil', 196, -128), ('solar', 336, -222), ('raspada', 264, 200)))):
        viga('z_tabua', (x, y, -.4), (x + .05, y + .02, 3.1), .17); col(x, y, .35); [seta(x, y, 2.72 - .54 * i, c, rumo(a, b)) for i, (c, a, b) in enumerate(l)]
    cova(-4.6, 1.8, 12); cova(4.8, 2.2, -18, .8); moitas([(-2.6, 1.8), (2.7, 1.5), (-1.9, -2.0), (2.1, 2.4), (-4.2, -.6), (4.5, -.4), (.4, 2.8)]); marca('ler1', 3.4, -3.5, 170); marca('ler2', 0, 2.95, 0); marca('item1', -4.4, 3.6, 20); marca('chega', 0, -6.6, 180)
def moinho():
    X, Y = 0, 3.; T = Loc(X, Y, 0, 0.); n = 12; T.part('muro', lathe('b', [(3.55, -1.4), (3.35, .9), (3.3, 1.3)], n=n), .4); T.part('z_reboco', lathe('c', [(3.28, 1.25), (3.05, 2.6), (2.72, 4.6), (2.40, 6.6), (2.36, 6.8)], n=n), .34, ang=50); T.part('z_tabua', lathe('v', [(2.75, 6.62), (2.8, 6.8), (2.3, 6.95)], n=n), .6); T.part('z_palha', loft('cap', [((0, 0, 6.8), 2.6, 2.6), ((0, .05, 7.6), 2.25, 2.5), ((0, .15, 8.6), 1.35, 1.75), ((0, .3, 9.2), .35, .6), ((0, .3, 9.3), 0, 0)], n=10), .45, ang=60); T.col(0, 0, 3.7)
    for a in (40, 160, 275): k = T.sub(0, 0, 0, a); [k.bx('z_tabua', (0, -2.98, 3.2), (.09, .1, .8)), k.bx('z_breu', (0, -2.78, 3.0), (.8, .1, 1.0)), k.bx('z_tabua', (0, -2.94, 2.86), (1.05, .3, .14), fundo=True), k.bx('z_tabua', (0, -2.86, 4.0), (1.05, .3, .14), fundo=True)]
    D = T.sub(0, -3.36); arch(D.p(0, .02, -.1), 0, 1.35, 2.5, .5, 'pedra', bw=.28, N=4); D.bx('z_tabua', (0, -.02, 0), (1.3, .16, 2.3), sc=.7); [D.bx('ferro', (0, -.12, z), (1.24, .05, .09)) for z in (.5, 1.75)]; placa(D, 'dizimo', 0, -.40, 2.9, 2.2, tabua='z_tabua', rot=-2); [D.viga('z_tabua', (-.75, -.16, z), (.75, -.16, z + d), .16) for z, d in ((.9, .5), (1.5, -.4))]
    # eixo e pás: quatro braços de treliça com pano rasgado
    T.tubo('casca', [(0, 0, 7.35), (0, -3.05, 7.2)], [.26, .22], n=6)
    with peca('pas', *T.xy(0, -3.1), 0, z=7.2):
        A = T.sub(0, -3.1, 7.2); A.part('ferro', lathe('m', [(.42, 0), (.42, .3), (.2, .48), (0, .5)], n=8, R=eul(90, 0, 0)), .8)
        for i in range(4):
            a = rad(90 * i + 17); u, w = V(math.cos(a), 0, math.sin(a)), V(-math.sin(a), 0, math.cos(a)); f = lambda r, s, y=-.16: tuple(u * r + w * s + V(0, y, 0)); A.viga('z_tabua', f(0, 0), f(5.4, 0), .19, w2=.11); fim = (5.2, 4.1, 5.2, 3.2)[i]; A.viga('z_tabua', f(1.2, .95, -.12), f(fim, .95, -.05), .07, pontas=False); [A.viga('z_tabua', f(r, -.12), f(r, .98, -.1), .06, pontas=False) for r in np.arange(1.2, fim + .1, 1.0)]
            if i != 3: q = R.uniform(.5, 1.); A.folha('cou_trapo', [[f(1.25, .02, -.22), f(1.25, .92, -.16)], [f(2.4, .02, -.30), f(2.4, .94, -.24)], [f(3.5 + q * .5, .02, -.24), f(3.1 + q, .7, -.2)], [f(4.0 + q, .04, -.2), f(3.6 + q, .3, -.12)]], .5)
    # rabo do moinho, mós, sacos, carroça
    T.viga('casca', (0, 2.2, 7.1), (.3, 6.2, .2), .2); T.viga('casca', (-1.1, 2.0, 7.0), (.2, 5.4, 1.4), .13); T.col(.3, 6.0, .4)
    for x, y, tl in ((3.0, -2.6, 74), (3.9, -3.4, 0)): L = Loc(x, y, 20, .02 if not tl else .78); L.part('pedra', lathe('mo', [(.12, 0), (.85, 0), (.85, .24), (.12, .24), (.12, 0)], n=12, R=eul(tl, 0, 0)), .7, ang=40); col(x, y, .8)
    [saco(x, y, s, z, to) for x, y, s, z, to in ((-2.2, -1.4, 1.1, 0, None), (-2.8, -1.0, 1., 0, None), (-2.5, -1.25, .95, .62, 40), (-1.9, -2.2, 1.05, 0, 110))]; col(-2.4, -1.4, .8); part('z_monte', loft('g', [((0, 0, -.02), 1.1, .7, (0, 0, 1)), ((0, 0, .1), .6, .4, (0, 0, 1)), ((0, 0, .15), 0, 0)], n=8), .6, (-1.5, -3.0, 0))
    B = Loc(-6.0, -2.4, 28, 0.); B.bx('z_tabua', (0, 0, .55), (1.4, 2.4, .1), 0, (8, 0), fundo=True); [B.bx('z_tabua', (k * .68, 0, .6), (.07, 2.4, .42), 0, (8, 0)) for k in (-1, 1)]; [roda(B, k * .85, .2, .55, .55, rot=90, tilt=0, n=8) for k in (-1, 1)]; [B.viga('z_tabua', (k * .45, -1.1, .5), (k * .35, -2.6, .1), .09) for k in (-1, 1)]; B.seg((0, -.8), (0, .9), .85)
    lampiao(T, -1.15, -3.5, 2.0, .9, 6.5); corvo(Loc(0, 0, 0, 0.), -5.7, -1.4, 1.02, 60); corvo(T, .9, -2.1, 6.95, 20); moitas([(3.6, 1.2), (-3.9, 2.0), (4.6, -1.6), (-4.6, -3.8), (2.2, 6.4)]); marca('ler1', X, Y - 4.8, 180); marca('item1', 3.6, 5.6, 0); marca('ini1', 4.6, -5, 0); marca('ini2', -3.4, -6.4, 0); marca('chega', 0, -10, 180)
def forca():
    # a árvore: tronco oco e um galho comprido demais, escorado
    T = Loc(-1.6, 2.4, 0, 0.); T.tubo('casca', [(0, 0, -.5), (.05, 0, .5), (.25, -.05, 2.2), (.1, .1, 4.2), (-.3, .2, 6.2), (-.9, .4, 8.4), (-1.1, .7, 10.2)], [.95, .62, .48, .46, .32, .18, 0], n=8, sc=.7); T.col(0, 0, .9); [T.tubo('casca', [(math.cos(a) * .4, math.sin(a) * .4, .5), (math.cos(a) * 1.1, math.sin(a) * 1.1, .1), (math.cos(a) * 1.9, math.sin(a) * 1.9, -.2)], [.3, .2, 0], n=5, sc=.8) for a in (.4, 1.6, 2.9, 4.0, 5.2)]
    ga = [(.1, 0, 4.1), (1.6, -.5, 4.75), (3.6, -1.0, 4.95), (5.6, -1.3, 4.75), (7.0, -1.2, 5.3), (7.8, -1.3, 6.4)]; T.tubo('casca', ga, [.40, .32, .27, .22, .13, 0], n=7, sc=.8)
    for a, b, c, r in (((-.1, .1, 5.4), (-1.8, .2, 6.5), (-3.4, -.2, 8.2), .2), ((-.5, .3, 7.2), (.6, .8, 8.6), (.9, 1.2, 10.3), .15), ((3.6, -1., 4.95), (4.1, -.4, 6.2), (4.0, -.2, 7.6), .13), ((-1.8, .2, 6.5), (-2.6, .9, 7.4), (-3.0, 1.2, 8.8), .1), ((5.6, -1.3, 4.75), (6.4, -1.9, 4.9), (7.1, -2.4, 5.7), .1), ((-.9, .4, 8.4), (-2.0, .3, 9.4), (-2.4, .4, 10.6), .09)): T.tubo('casca', [a, b, c], [r, r * .7, 0], n=4, sc=.8)
    for x, y, z, s in ((-3.0, 0, 7.6, 2.6), (.6, 1, 9., 2.4), (4.1, -.3, 6.6, 2.0), (-2.3, .4, 9.6, 2.0)): p = V(*T.p(x, y, z)); add('cartoes', [p + V(-s / 2, 0, -.2 * s), p + V(s / 2, 0, -.2 * s), p + V(s / 2, 0, .8 * s), p + V(-s / 2, 0, .8 * s)], [[0, 1, 2, 3]], [[(.505, .01), (.995, .01), (.995, .99), (.505, .99)]], 180)
    T.viga('z_tabua', (5.0, -1.25, -.3), (5.05, -1.25, 4.62), .2); T.viga('z_tabua', (4.55, -1.25, 4.5), (5.55, -1.25, 4.5), .16); T.col(5.0, -1.25, .35)
    # três cordas, cada uma com o seu crime
    for i, (x, y, z, h, c) in enumerate(((1.7, -.52, 4.5, 1.5, 'bebeu'), (2.9, -.84, 4.68, 1.75, 'dormiu'), (4.1, -1.07, 4.7, 1.35, 'cacou'))):
        with peca(f'corda{i + 1}', *T.xy(x, y), 0, z=z):
            C = T.sub(x, y, z); C.tubo('lug_corda', [(0, 0, .3), (0, 0, -h)], .032, n=4); C.part('lug_corda', lathe('no', [(.05, 0), (.07, .08), (.06, .3), (.03, .36)], n=6), 1., (0, 0, -h - .1)); C.tubo('lug_corda', [(0, 0, -h - .08), (.17, 0, -h - .28), (.13, 0, -h - .5), (0, 0, -h - .58), (-.13, 0, -h - .5), (-.17, 0, -h - .28), (0, 0, -h - .08)], .03, n=4); placa(C, c, .0, -.03, -h - .86, .74, tabua='z_tabua', rot=(-4, 3, -7)[i]); C.tubo('lug_corda', [(-.12, 0, -h - .5), (-.25, -.01, -h - .74)], .014, n=3); C.tubo('lug_corda', [(.12, 0, -h - .5), (.25, -.01, -h - .74)], .014, n=3)
    for x, y, s, to in ((1.75, -.6, 1., False), (4.2, -1.3, .78, True), (2.8, -1.4, 1., True)):
        B = T.sub(x, y, 0, R.uniform(-30, 30))
        with inclina(B.p(0, 0, 0), *((0, 0, 0) if not to else (0, 88, 0))): Q = B; Q.part('z_tabua', lathe('b', [(.2 * s, .42 * s), (.2 * s, .48 * s), (0, .48 * s)], n=8), 1.); [Q.viga('z_tabua', (math.cos(a) * .19 * s, math.sin(a) * .19 * s, 0), (math.cos(a) * .1 * s, math.sin(a) * .1 * s, .44 * s), .05) for a in (.3, 2.4, 4.5)]
    cova(4.9, 3.4, -8); cova(3.2, 4.2, 6); cova(-5.0, -.2, 24, .7); cova(-4.6, 3.6, 40); cova(5.6, .4, -30, .55); [corvo(T, x, y, z, a) for x, y, z, a in ((6.2, -1.28, 4.98, 30), (3.2, -.92, 5.12, -20), (-2.2, .1, 6.85, 90))]; corvo(Loc(0, 0, 0, 0.), 3.25, 5.4, .98, 200)
    velas(-2.4, .9, 0, 3, .9, 7, .22); ossinho(1.4, -1.6, 30); ossinho(-3.4, -2.2, 100, 1.3); pedrinhas([(-3.6, -3.4), (4.4, -3.6), (1.2, 5.4)]); moitas([(-3.0, .6), (.4, 4.0), (5.6, 2.4), (-5.4, 1.8), (2.4, -3.8), (-1.2, -4.4)]); marca('ler1', 1.2, .0, 180); marca('item1', -2.6, 4.6, 0); marca('ini1', 3, 2, 0); marca('ini2', -4.4, -2.6, 0); marca('chega', 0, -7, 180)
def ermida():
    W_, F_, B_ = 3.7, -5.4, 6.2; k = dict(th=.62, m='muro', step=1.7); wall((-W_, F_), (W_, F_), 5.6, holes=[(W_, 1.7, 2.75, 0)], ruin=.42, seed=3, base=0., **k); arch((0, F_ - .06, -.1), 0, 1.7, 2.8, .8, 'pedra', bw=.34, N=5); wall((W_, F_), (W_, B_), 4.2, ruin=.55, seed=8, base=0., **k); wall((-W_, B_), (-W_, F_), 4.2, ruin=.5, seed=12, base=0., **k); wall((W_, B_), (-W_, B_), 6.4, holes=[(W_, 1.5, 3.0, 2.3)], ruin=.3, seed=5, base=0., **k); arch((0, B_, 2.2), 0, 1.5, 3.1, .7, 'pedra', bw=.26, N=4)
    [bx('pedra', (s * (W_ + .5), y, -.4), (.7, .8, 2.9), taper=.7, sc=.5) for s in (-1, 1) for y in (-3, 2.4)]; [col(s * (W_ + .55), y, .5) for s in (-1, 1) for y in (-3, 2.4)]
    for y, q in ((-1.6, 1), (2.8, 0)): viga('casca', (-W_ - .1, y, 3.5), (W_ * (.9 if q else -.1), y + .3, 3.7 if q else 1.7), .22); viga('casca', (-W_, y, 3.6), (-.2, y + .1, 6.0), .17); q and viga('casca', (W_, y + .2, 3.7), (.1, y + .1, 5.9), .17)
    piso('z_laje', -W_ + .3, F_ - .3, W_ - .3, B_ - .3, .03, 2.6, .35)
    # enxergas em duas filas: quem veio dormir dobrou a manta e não acordou o suficiente para levar
    for s in (-1, 1):
        for i in range(4):
            y = -3.6 + i * 2.0; L = Loc(s * 2.25, y, 90 * s + R.uniform(-5, 5), .02); L.part('z_palha', loft('e', [((0, -1.0, .08), .40, .06, (0, 1, 0)), ((0, -.9, .10), .46, .12, (0, 1, 0)), ((0, .9, .10), .46, .12, (0, 1, 0)), ((0, 1.0, .08), .40, .06, (0, 1, 0))], n=6, front=(0, 0, 1)), .8); (L.bx('z_linho', (0, .62, .18), (.5, .36, .14), R.uniform(-9, 9), fundo=False) if (i + s) % 3 else L.folha('z_pardo', [[(a, b, .24 + .16 * math.exp(-a * a * 9) * (.6 + .4 * math.sin(b * 5))) for a in (-.52, -.2, .15, .5)] for b in (-.95, -.3, .35, .7)], .7)); velas(*L.xy(.62, .8), .03, 1, .55 if i == 1 else 0, 6., .06)
    # a santa de olhos fechados
    S = Loc(0, 4.9, 0, 0.); S.bx('pedra', (0, 0, -.1), (1.7, 1.1, 1.0), sc=.6); S.part('lug_estatua', loft('s', [((0, .05, .9), .46, .38), ((0, .02, 1.5), .36, .30), ((0, .0, 2.1), .33, .24), ((0, 0, 2.35), .30, .20), ((0, -.02, 2.5), .15, .14), ((0, -.05, 2.62), .19, .19), ((0, -.03, 2.82), .20, .21), ((0, .02, 2.98), .10, .12), ((0, .03, 3.02), 0, 0)], n=9), .7, ang=60); S.tubo('lug_estatua', [(-.36, 0, 2.2), (-.32, -.28, 1.85), (0, -.36, 1.95), (.32, -.28, 1.85), (.36, 0, 2.2)], [.12, .10, .11, .10, .12], n=5); [S.viga('z_breu', (s * .04, -.225, 2.69), (s * .125, -.20, 2.675), .022, .014) for s in (-1, 1)]; [S.tubo('lug_cera', [(s * .085, -.215, 2.66), (s * .09, -.24, 2.45)], [.012, .008], n=3) for s in (-1, 1)]; S.seg((-.5, 0), (.5, 0), .75); velas(0, 4.6, .9, 5, 1.1, 8.5, .5)
    for x, y, r, z in ((-W_ + .33, 1.2, 90, 1.5), (W_ - .33, -.8, -90, 1.4), (-1.9, F_ + .34, 180, 1.5)): Loc(x, y, r, 0.).pinta('riscos', 0, 0, z, 1.2, 1.2)
    pedrinhas([(-2.8, -6.6), (3.0, -6.8), (4.9, -.8), (-5.2, 4.2), (1.6, 7.4), (4.8, 5.0), (-1.2, -.8)], (.2, .5), 'muro'); moitas([(-4.7, -1.2), (4.9, 1.0), (-3.0, 7.0), (2.6, -6.3), (-5.0, -5.4)]); marca('ler1', 0, 3.1, 180); marca('ler2', -2.3, 1.2, 90); marca('item1', 2.6, 5.1, 200); marca('ini1', 0, 0, 0); marca('ini2', -5.2, 2, 90); marca('chega', 0, -9, 180)
def menires():
    r = random.Random(9)
    def velha(x, y, rot, h, s=1., k=0):
        """pedra curvada: saia larga, corcunda, cabeça de lenço caída sobre o peito, braços fechados no colo"""
        L = Loc(x, y, rot, 0.); c = [((0, .1, -.7), 1.0, .74), ((0, .12, h * .20), .88, .64), ((.03, .16, h * .46), .72, .54), ((.02, .20, h * .68), .76, .58), ((0, .10, h * .84), .60, .52), ((0, -.06, h * .93), .30, .32), ((0, -.10, h * .95), 0, 0)]; f = lambda u, v: 1 + .10 * math.sin(u * 12.566 + k) + .05 * math.sin(u * 31 + v * 3)
        L.part('cou_menir', loft('v', [(tuple(np.array(p) * (s, s, 1)), a * s, b * s) for p, a, b in c], n=8, shape=f), .45, ang=35); L.part('cou_menir', loft('cab', [((0, -.40 * s, h * .62), 0, 0), ((0, -.46 * s, h * .66), .20 * s, .17 * s), ((0, -.50 * s, h * .74), .34 * s, .31 * s), ((0, -.38 * s, h * .84), .36 * s, .36 * s), ((0, -.22 * s, h * .92), .20 * s, .22 * s), ((0, -.16 * s, h * .945), 0, 0)], n=7), .5, ang=35)
        L.part('cou_menir', loft('nariz', [((0, -.86 * s, h * .70), 0, 0), ((0, -.76 * s, h * .73), .07 * s, .07 * s), ((0, -.70 * s, h * .78), 0, 0)], n=4), .6); L.tubo('cou_menir', [(-.80 * s, .0, h * .58), (-.66 * s, -.52 * s, h * .40), (-.05, -.78 * s, h * .43), (.66 * s, -.52 * s, h * .40), (.80 * s, .0, h * .58)], [.15 * s, .19 * s, .17 * s, .19 * s, .15 * s], n=4, sc=.6); L.col(0, .05, 1.0 * s); return L
    for i in range(7):
        a = rad(180 - 126 + 42 * i); x, y = math.sin(a) * 6.7, -math.cos(a) * 6.7; h = (3.3, 3.7, 3.0, 4.1, 3.5, 3.1, 3.8)[i]; L = velha(x, y, math.degrees(a) + 180 + r.uniform(-9, 9), h, 1. + .08 * (i % 3), i); tigela(*L.xy(.2, -1.5), .0, .2, 'z_osso' if i % 2 else 'ferro'); i % 2 and L.viga('casca', (.42, -1.15, -.2), (.16, -.86, h * .52), .09)
        if i == 3: C = L.sub(-.75, -1.55, 0, 8); C.part('cou_menir', loft('c', [((0, 0, -.3), .34, .28), ((0, 0, .5), .30, .24), ((0, -.02, .85), .16, .15), ((0, -.05, 1.05), .20, .20), ((0, -.04, 1.25), 0, 0)], n=7), .7, ang=40); C.col(0, 0, .5); velas(*C.xy(.55, -.2), 0, 3, 1., 7.5, .16)
    F = Loc(0, 0, 0, 0.); [pedregulho(math.sin(a) * 1.0, math.cos(a) * 1.0, .26, i) for i, a in enumerate(VOLTA(6))]; F.part('lug_cinza', loft('c', [((0, 0, 0), .95, .95, (0, 0, 1)), ((0, 0, .1), .4, .4, (0, 0, 1)), ((0, 0, .12), 0, 0)], n=8), .5); [viga('lug_queimado', (math.cos(a) * .6, math.sin(a) * .6, .1), (-math.cos(a) * .1, -math.sin(a) * .1, .34), .12) for a in (.4, 2.5, 4.4)]; F.part('z_brasa', lathe('b', [(.3, .1), (0, .2)], n=6), .8); F.luz(0, 0, .3, (1., .42, .14), 8., 1.1, 'fogo', .3); col(0, 0, 1.15)
    for x, y, s in ((-7.6, -6.4, .9), (7.4, -6.8, 1.2)): part('cou_menir', loft('m', [((0, 0, -.5), .6 * s, .45 * s), ((0, 0, .6 * s), .55 * s, .4 * s), ((.05, 0, 1.2 * s), 0, 0)], n=7), .6, (x, y, 0), 30 * s, 30); col(x, y, .6 * s)
    moitas([(r.uniform(-9, 9), r.uniform(-9, 9)) for _ in range(9)], (.4, .8)); pedrinhas([(r.uniform(-9, 9), r.uniform(-9, 9)) for _ in range(5)]); marca('ler1', .8, 4.4, 180); marca('item1', -2.6, 8.6, 0); marca('ini1', -3.5, 1, 0); marca('ini2', 3.5, 1, 0); marca('chega', 0, -10, 180)
def celeiro():
    W_, F_, B_, H_ = 4.4, -5.6, 6.0, 3.5; m = 'z_tabua'; k = dict(th=.22, m=m, ruin=0, step=2.6, sc=.5, base=0., cortes=(1.6,)); wall((-W_, F_), (W_, F_), H_, holes=[(W_, 3.0, 2.95, 0)], **k); wall((W_, F_), (W_, B_), H_, **k); wall((W_, B_), (-W_, B_), H_, **k); wall((-W_, B_), (-W_, F_), H_, **k)
    [viga('muro', a, b, .5, .7, sc=.4) for a, b in (((-W_, F_, .02), (-1.6, F_, .02)), ((1.6, F_, .02), (W_, F_, .02)), ((W_, F_, .02), (W_, B_, .02)), ((-W_, F_, .02), (-W_, B_, .02)), ((-W_, B_, .02), (W_, B_, .02)))]
    C = Loc(0, (F_ + B_) / 2, 90, 0.); telhado(C, 'z_palha', B_ - F_, W_ * 2, H_, 4.6, bei=.7, esp=.34, cede=.5, sc=.42, cols=5, empena=m, forro=m)
    for x in (-W_, -1.62, 1.62, W_): vigao('casca', (x, F_ - .1, -.2), (x, F_ - .1, H_), .26)
    for y in (-2., 2.2): [vigao('casca', (s * 2.3, y, -.2), (s * 2.3, y, H_ + 1.6), .24) for s in (-1, 1)]; vigao('casca', (-W_, y, H_), (W_, y, H_), .24); [col(s * 2.3, y, .34) for s in (-1, 1)]; [viga('casca', (s * 2.3, y, H_ - 1.), (s * 1.3, y, H_ - .05), .13) for s in (-1, 1)]
    vigao('casca', (-W_ - .2, F_ - .14, H_), (W_ + .2, F_ - .14, H_), .26); viga('casca', (0, F_ + .3, H_ + 3.7), (0, F_ - 1.7, H_ + 3.7), .2); tubo('lug_corda', [(0, F_ - 1.5, H_ + 3.6), (0, F_ - 1.5, 3.9)], .03, 4); tubo('ferro', [(0, F_ - 1.5, 3.95), (.12, F_ - 1.5, 3.7), (0, F_ - 1.5, 3.6), (-.1, F_ - 1.5, 3.72)], [.03, .03, .025, 0], 4)
    for s, a in ((-1, 112), (1, -128)):              # folhas da porta escancaradas
        P = Loc(s * 1.52, F_ - .12, (0 if s < 0 else 180) - a, 0.); P.bx(m, (.74, 0, .06), (1.45, .1, 2.8), sc=.6, fundo=True); P.viga(m, (.1, -.07, .4), (1.4, -.07, 2.5), .14); P.viga(m, (.1, .07, .4), (1.4, .07, 2.5), .14); P.seg((.1, 0), (1.4, 0), .25)
    placa(Loc(0, F_ - .42, 0, 0.), 'dizimo', 0, 0, 3.55, 3.0, tabua=m, rot=1.5)
    # sacos até o teto, apodrecidos; o chão coalhado de grão preto
    q = random.Random(2)
    for x0, y0, nx, ny, nz in ((-3.6, -3.4, 1, 3, 2), (3.6, -3.4, 1, 3, 2), (-3.3, 4.6, 4, 1, 2)):
        for z in range(nz):
            for i in range(nx - z * (nx > 1)):
                for j in range(ny - z * (ny > 1)): saco(x0 + (i + z * .5 * (nx > 1)) * 1.02 + q.uniform(-.06, .06), y0 + (j + z * .5 * (ny > 1)) * .95 + q.uniform(-.06, .06), 1.18, z * .46, 90 * (nx > 1) + q.uniform(-14, 14), 'z_linho' if q.random() < .6 else 'z_pardo')
    seg((-3.6, -3.7), (-3.6, -1.), .5); seg((3.6, -3.7), (3.6, -1.), .5); seg((-3.5, 4.6), (.2, 4.6), .5)
    [part('z_monte', loft('g', [((0, 0, -.02), a, b, (0, 0, 1)), ((0, 0, h), a * .5, b * .5, (0, 0, 1)), ((0, 0, h * 1.4), 0, 0)], n=9), .6, (x, y, 0), a * 50, 70) for x, y, a, b, h in ((3.0, 2.2, 1.2, 1.5, .55), (-2.4, 3.2, 1.1, .8, .22), (-2.5, -2.0, .9, 1.4, .16))]; col(3.0, 2.2, 1.05)
    # balança viciada: o prato do Duque desce sozinho
    B = Loc(0, 2.2, 0, 0.); tubo('ferro', [(0, 2.2, H_ + .1), (0, 2.2, 2.55)], .03, 4)
    with peca('balanca', 0, 2.2, 0, z=2.5):
        A = B.sub(0, 0, 2.5); A.viga('ferro', (-.95, 0, .10), (.95, 0, -.10), .07)
        for s in (-1, 1): z = -.1 * s; [A.tubo('ferro', [(s * .92, 0, z), (s * .92 + math.cos(a) * .32, math.sin(a) * .32, z - .85)], .012, n=3) for a in (.5, 2.6, 4.7)]; A.part('z_ouro', lathe('p', [(.34, .06), (.2, 0), (0, 0)], n=9), .9, (s * .92, 0, z - .9)); s > 0 and A.bx('ferro', (.92, 0, z - .88), (.2, .2, .26), taper=.8)
    lampiao(Loc(0, 0, 0, 0.), 2.05, -2., 2.3, 1.3, 9.); tubo('ferro', [(2.3, -2, 2.75), (2.05, -2, 2.7), (2.05, -2, 2.5)], .02, 3); velas(-.6, 4.2, 0, 3, .8, 7, .2); barril(3.7, 4.9); balde(1.2, -4.4, 1.1, 0., 30); corvo(Loc(0, 0, 0, 0.), .0, F_ - 1.2, H_ + 3.82, 0)
    moitas([(-5.2, -3), (5.3, 1.4), (-5.1, 4.2), (2.8, 6.9), (-2.6, -6.6)]); marca('ler1', 0, F_ - 1.6, 180); marca('ler2', 0, 1.1, 180); marca('item1', 2.0, 5.0, 200); marca('item2', -2.3, -.4, 90); marca('ini1', 0, 3.4, 0); marca('ini2', -1.4, 0, 0); marca('ini3', 5.8, -4.6, -30); marca('chega', 0, -11, 180)
def sinos():
    q = random.Random(7); O = Loc(0, 0, 0, 0.); i_ = 0
    for i, (x, y, h, s, r, mv) in enumerate(((-3.2, -2.6, 3.2, 1.0, 12, 1), (2.8, -3.4, 2.7, .75, -20, 1), (0, 1.0, 4.2, 1.5, 4, 1), (-5.4, 2.2, 3.6, 1.15, 40, 1), (4.8, 1.2, 3.4, 1.05, -34, 1), (-2.4, 5.2, 3.0, .85, 18, 0), (2.4, 5.6, 3.7, 1.2, -12, 0), (6.6, -3.0, 2.5, .7, -50, 0), (-6.8, -4.0, 2.6, .8, 60, 0), (6.0, 5.2, 3.1, .9, -30, 0))):
        L = Loc(x, y, r, 0.); a = q.uniform(-.12, .12); b = .55 + s * .35; L.viga('z_tabua', (0, .1, -.4), (a, .1, h + .25), .20, w2=.16); L.viga('z_tabua', (a, .1, h), (a + b + .25, .06, h + .08), .15); L.viga('z_tabua', (a, .1, h - .75), (a + b * .7, .08, h), .10); L.col(0, .1, .32); X = a + b
        if mv: i_ += 1
        with (peca(f'sino{i_}', *L.xy(X, .06), r, z=h) if mv else inclina((0, 0, 0), 0, 0, 0)): P = L.sub(X, .06, h); P.tubo('lug_corda', [(0, 0, .02), (0, 0, -.14)], .03, n=4); sino(P, 0, 0, -.10, s, 'z_ouro' if i in (2, 4, 6) else 'ferro', 9)
    # o sino grande que caiu e o monte de badalos arrancados
    with inclina((3.6, 3.2, .3), 24, 38, 0): B = Loc(3.6, 3.2, 0, -.35); B.part('ferro', lathe('g', [(1.16, .5), (1.32, 0), (1.42, 0), (1.05, .6), (.86, 1.7), (.55, 2.25), (0, 2.4)], n=12), .5); B.part('z_breu', lathe('g', [(0, .8), (1.2, .1)], n=10), .5)
    col(3.8, 3.4, 1.6)
    for i in range(13): a, d = q.uniform(0, 6.28), q.uniform(0, .75); x, y, z = -.9 + math.cos(a) * d, -1.6 + math.sin(a) * d, .08 + .16 * (i // 5); b = q.uniform(0, 6.28); tubo('ferro', [(x, y, z + .1), (x + math.cos(b) * .5, y + math.sin(b) * .5, z), (x + math.cos(b) * .56, y + math.sin(b) * .56, z), (x + math.cos(b) * .7, y + math.sin(b) * .7, z - .02), (x + math.cos(b) * .8, y + math.sin(b) * .8, z - .02)], [.025, .03, .09, .10, 0], 5)
    col(-.9, -1.6, .95); S = Loc(1.5, -6.0, -14, 0.); S.viga('z_tabua', (0, .05, -.4), (0, .05, 1.7), .13); placa(S, 'acordado', 0, -.05, 1.35, 1.6, tabua='z_tabua', rot=3); S.col(0, 0, .3); marca('ler1', *S.xy(-.1, -1.2), 180); velas(-1.9, -2.3, 0, 3, .9, 7.5, .2); velas(1.0, .4, 0, 2, .7, 7., .15); corvo(Loc(-3.2, -2.6, 12, 0.), .4, .08, 3.3, 70)
    moitas([(q.uniform(-8, 8), q.uniform(-7, 7)) for _ in range(13)], (.35, .8)); marca('item1', 5.2, 4.4, 200); marca('ini1', -3.8, .4, 0); marca('ini2', 2.2, -.8, 0); marca('chega', 0, -8, 180)
def jaulas():
    m = 'z_tabua'
    for i, x in enumerate((-5.6, -2.8, 0, 2.8, 5.6)):
        L = Loc(x, 1.6 + .35 * abs(i - 2) * -1, (i - 2) * -7, 0.); w, d, h = 1.0, .85, 1.55; L.bx(m, (0, 0, .28), (w * 2 + .2, d * 2 + .2, .12), sc=.6, fundo=True); [L.bx('pedra', (a * .8, 0, -.2), (.3, 1.7, .5)) for a in (-1, 1)]; L.bx(m, (0, 0, .4 + h), (w * 2 + .24, d * 2 + .24, .12), sc=.6, fundo=True); [L.bx('ferro', (a * w, b * d, .4), (.09, .09, h)) for a in (-1, 1) for b in (-1, 1)]
        for P, l in ((L.sub(0, d, 0, 180), w), (L.sub(-w, 0, 0, -90), d), (L.sub(w, 0, 0, 90), d)): grade3(P, -l, l, 0, .4, h, .46, .026, (.55,))
        aberta = i == 3; D = L.sub(-w + .05, -d, 0, -112 if aberta else 0); grade3(D, .05, w * 2 - .1, 0, .45, h - .1, .38, .024, (.03, .55, .97)); cadeado(D, w * 2 - .12, -.06, 1.35, .2) if not aberta else None; L.seg((-w, 0), (w, 0), d + .25)
        L.bx('z_azul', (.4, .3, .4), (.7, .5, .13), 8); [bota(L.sub(-.45, -.35, .4, R.uniform(-20, 20)), k * .09, 0, (.95, .85, .8, .72, .62)[i]) for k in (-1, 1)]; tigela(*L.xy(.35, -.45), .4, .13)
    S = Loc(-1.6, -1.7, 12, 0.); S.viga(m, (-.42, .1, -.2), (-.3, .04, 1.75), .09); S.viga(m, (.42, .1, -.2), (.3, .04, 1.75), .09); placa(S, 'lousa', 0, -.03, 1.15, 1.0, 1.06, tabua=m, tilt=-5); S.col(0, 0, .5); marca('ler1', *S.xy(.1, -1.2), 180); M_ = Loc(6.2, -2.0, -22, 0.); M_.viga(m, (0, 0, -.4), (0, 0, 2.7), .17); M_.bx('ferro', (.3, -.02, 1.18), (.8, .1, .06)); placa(M_, 'marcha', 0, -.13, 2.2, 1.7, tabua=m, rot=-3); M_.col(0, 0, .3)
    for x, y in ((-7.4, -1.6), (3.0, -2.4)): bx('pedra', (x, y, -.3), (.5, .5, .5)); tubo('ferro', [(x, y, .1), (x, y, 2.3)], .045, 4); lampiao(Loc(x, y, 0, 0.), 0, 0, 2.3, 1.1, 8., (.5, .95, 1.)); col(x, y, .35)
    T = Loc(4.4, -2.4, 0, 0.); T.part('z_azul', lathe('t', [(.36, 0), (.38, .5), (0, .52)], n=9), .8); T.col(0, 0, .42); [T.viga(m, (-.2, -.1 + .12 * k, .54), (.25, -.05 + .1 * k, .56), .03) for k in (0, 1)]; [bota(Loc(.8, -4.4, 150, 0.), k * .12, 0, .85, 0, k > 0) for k in (-1, 1)]
    moitas([(-6.6, 3.4), (-1.4, 3.6), (4.2, 3.3), (7.2, .6), (-4.4, -3.6)]); marca('ler2', *M_.xy(.1, -1.3), 180); marca('item1', 2.3, -.5, 0); marca('ini1', -4, -1.2, 0); marca('ini2', 4.6, -1.0, 0); marca('chega', 0, -7, 180)
def vigia():
    m = 'casca'; H_ = 6.4; X, Y = 0, 1.6; L = Loc(X, Y, 0, 0.); a, b = 1.95, 1.35; f = lambda s, k, z: (s * (a + (b - a) * z / H_), k * (a + (b - a) * z / H_), z)
    for s in (-1, 1):
        for k in (-1, 1): L.viga(m, f(s, k, -.5), f(s, k, H_ + 2.3), .26, w2=.2); L.col(*f(s, k, .6)[:2], .38)
    for z0, z1 in ((.5, 3.2), (3.3, 6.0)):
        for k in (-1, 1): L.viga(m, f(-1, k, z0), f(1, k, z1), .12); L.viga(m, f(k, -1, z1), f(k, 1, z0), .12); L.viga(m, f(-1, k, z1), f(1, k, z1), .14)
    [L.bx('z_tabua', (-1.65 + .55 * i, 0, H_ - .02 * (i % 2)), (.52, 3.7, .10), fundo=True) for i in range(7) if i != 5]; [L.viga(m, (-1.9, k * 1.8, H_ + .95), (1.9, k * 1.8, H_ + .95), .10) for k in (-1, 1)]; [L.viga(m, (k * 1.9, -1.8, H_ + .95), (k * 1.9, 1.8, H_ + .95), .10) for k in (-1, 1)]; [L.viga(m, (x, y, H_), (x, y, H_ + .95), .09) for x in (-1.88, 0, 1.88) for y in (-1.8, 1.8)]
    telhado(L, 'z_palha', 3.3, 3.3, H_ + 2.2, 1.7, bei=.45, esp=.2, cede=.2, cols=3, empena=None); lampiao(L, 0, -.9, H_ + 1.6, 1.5, 11., (1., .62, .24), .32); L.tubo('ferro', [(0, -.9, H_ + 2.6), (0, -.9, H_ + 1.95)], .02, n=3)
    # escada sem os degraus do meio: ninguém sobe
    E = [(-.32, -2.9, -.1), (-.32, -1.75, H_ + .5), (.32, -2.9, -.1), (.32, -1.75, H_ + .5)]; L.viga('z_tabua', E[0], E[1], .09); L.viga('z_tabua', E[2], E[3], .09); g = lambda z: -2.9 + 1.15 * z / (H_ + .5); [L.viga('z_tabua', (-.36, g(z), z), (.36, g(z), z + (.12 if i == 3 else 0)), .06) for i, z in enumerate(np.arange(.4, H_ + .3, .42)) if i in (0, 1, 3, 11, 12, 14)]; L.viga('z_tabua', (.36, g(2.5), 2.5), (.05, g(2.2) - .1, 2.1), .06); L.seg((-.3, -2.8), (.3, -2.8), .3)
    # lenha empilhada, cepo com o machado, machados na trave
    q = random.Random(4)
    for z in range(4):
        for i in range(8 - z): x = 3.4 + i * .30 + z * .15; r = q.uniform(.12, .155); tubo(m, [(x, 2.0 + q.uniform(-.1, .1), .14 + z * .26), (x, 3.3 + q.uniform(-.1, .1), .14 + z * .26)], r, 5, 1.)
    seg((3.4, 2.65), (5.5, 2.65), .8); C = Loc(-3.4, -1.8, 20, 0.); C.part(m, lathe('c', [(.42, -.1), (.36, .1), (.35, .55), (0, .56)], n=9), .8, ang=40); C.viga('z_tabua', (.05, 0, .68), (.55, -.25, 1.15), .05); C.part('ferro', plate('ax', [(-.05, .05), (.05, .06), (.13, -.18), (-.12, -.2)], .05), 1., (.03, 0, .72), 25); C.col(0, 0, .5); [viga(m, (x, y, .08), (x + math.cos(a) * .5, y + math.sin(a) * .5, .1), .14, .1) for x, y, a in ((-2.6, -2.2, .4), (-4.2, -1.2, 1.9), (-3.0, -2.9, 2.6))]
    for x, y in ((-5.2, 2.6), (4.8, -2.4), (-4.9, -4.2)): part(m, lathe('t', [(.55, -.2), (.36, .1), (.32, .5), (0, .47)], n=8), .8, (x, y, 0), 0, 40); col(x, y, .5)
    tubo(m, [(-6.2, 4.4, .3), (-2.6, 5.6, .35), (.4, 6.3, .3)], [.34, .3, .24], 7, .8); seg((-6.2, 4.4), (.4, 6.3), .4); moitas([(-2.6, 3.6), (2.6, -1.0), (5.8, .6), (-5.6, -.4), (1.6, 5.2)]); marca('ler1', 0, -2.6, 180); marca('item1', 4.4, 4.2, 0); marca('ini1', -2, -3.6, 0); marca('ini2', 3, -.6, 0); marca('chega', 0, -7, 180)
def balsa():
    m = 'z_tabua'; B = Loc(1.2, 1.4, -24, 0.)
    with inclina((1.2, 1.4, 0), 3, -7, 0):
        [B.bx(m, (0, -2.7 + i * .6, .34 - .02 * (i % 2)), (3.6, .57, .1), sc=.5, fundo=True) for i in range(10) if i != 6]; [B.viga('casca', (x, -3.2, .18), (x, 3.2, .18), .34) for x in (-1.6, 0, 1.6)]
        for s in (-1, 1): [B.viga(m, (s * 1.7, y, .3), (s * 1.72, y, 1.25), .11) for y in (-2.6, 0, 2.6)]; B.viga(m, (s * 1.7, -2.7, 1.2), (s * 1.7, 2.7, 1.2 if s < 0 else .9), .10)
        B.tubo('lug_corda', [(.6, 1.2, .5), (1.0, 1.7, .48), (.6, 2.1, .5), (.2, 1.7, .52), (.6, 1.25, .56)], .05, n=4)
    B.seg((-1.75, -2.8), (-1.75, 2.8), .3); B.seg((1.75, -2.8), (1.75, 2.8), .3); B.seg((-.6, -2.3), (-.6, 2.4), .95); B.seg((.8, -2.3), (.8, 2.4), .95)
    # guincho: tambor de corda entre dois postes
    G_ = Loc(-3.6, -.6, 26, 0.); [G_.viga('casca', (s * .85, 0, -.4), (s * .8, 0, 1.6), .24) for s in (-1, 1)]; [G_.viga('casca', (s * .85, .9, -.1), (s * .82, .05, 1.1), .14) for s in (-1, 1)]; G_.seg((-.9, 0), (.9, 0), .5)
    with peca('guincho', *G_.xy(0, 0), 26, z=1.12):
        A = G_.sub(0, 0, 1.12); A.tubo('casca', [(-1.05, 0, 0), (1.05, 0, 0)], .13, n=7); A.tubo('lug_corda', [(-.55, 0, 0), (-.5, 0, 0), (.5, 0, 0), (.55, 0, 0)], [.13, .27, .25, .13], n=9, sc=1.6); [A.viga(m, (1.0, -.62 * c - 0, -.62 * s), (1.0, .62 * c, .62 * s), .07) for c, s in ((1, 0), (0, 1))]
    tubo('lug_corda', [G_.p(.1, -.25, 1.2), (-4.4, -3.2, .75), (-5.4, -5.6, .2), (-5.9, -6.8, -.6)], .035, 4); tubo('lug_corda', [G_.p(-.1, .2, 1.3), (-1.8, 1.0, .8), B.p(-1.7, .4, .95)], .035, 4)
    # placa dos dois lados, remos, sapatinho no banco
    P = Loc(3.6, -3.4, -8, 0.); [P.viga('casca', (s * .95, .05, -.4), (s * .92, .05, 2.2), .15) for s in (-1, 1)]; placa(P, 'passagem', 0, -.06, 1.75, 2.2, tabua=m, rot=1.5); K = P.sub(0, .12, 0, 180); placa(K, 'passagem', 0, -.05, 1.75, 2.2, rot=-1.5); [P.col(s * .95, .05, .3) for s in (-1, 1)]; lampiao(P, .92, -.1, 2.35, 1.1, 8., (.5, .95, 1.)); [P.tubo('lug_corda', [(-.7 + .35 * i, -.05, 1.52), (-.7 + .35 * i, -.06, 1.25)], .01, n=3) for i in range(5)]; [bota(P.sub(-.7 + .35 * i, -.06, .98), 0, 0, .8 - .06 * i) for i in range(5)]
    [viga(m, (x, y, .06), (x + 1.9, y + .5, .1), .07) for x, y in ((-2.2, -3.2), (-2.4, -3.7))]; barril(-4.6, 1.8, .36, .9); [viga('casca', (x, y, -.8), (x + .05, y, h), .26) for x, y, h in ((-5.2, -2.6, .9), (-1.0, -5.2, .7), (5.6, .6, 1.1))]; [col(x, y, .35) for x, y in ((-5.2, -2.6), (-1.0, -5.2), (5.6, .6))]
    moitas([(4.4, 3.4), (-2.4, 4.2), (-5.8, .4), (5.2, -2.2)], (.6, 1.1)); marca('ler1', *P.xy(0, -1.4), 180); marca('ler2', *G_.xy(0, -1.4), 200); marca('item1', *B.xy(.2, 4.0), 0); marca('ini1', -1.4, -2.6, 0); marca('ini2', 4.4, 1.8, 0); marca('chega', 0, -6.6, 180)
def poco_lacrado():
    P = Loc(0, 0, 0, 0.); n = 14; P.part('pedra', lathe('d', [(3.5, -.4), (3.4, .16), (0, .17)], n=n), .5); P.part('musgo', lathe('p', [(2.15, 0), (2.05, 1.0), (2.2, 1.06), (2.2, 1.24), (1.8, 1.25)], n=n), .5); P.part('ferro', lathe('t', [(1.95, 1.2), (1.95, 1.36), (1.7, 1.44), (0, 1.5)], n=n), .5, ang=40); P.col(0, 0, 2.45)
    for a in (.05, .95, 2.2): c, s = math.cos(a), math.sin(a); Q = [(c * 3.0, s * 3.0, .1), (c * 2.3, s * 2.3, 1.05), (c * 2.05, s * 2.05, 1.42), (0, 0, 1.56), (-c * 2.05, -s * 2.05, 1.42), (-c * 2.3, -s * 2.3, 1.05), (-c * 3.0, -s * 3.0, .1)]; P.tubo('ferro', Q, .075, n=5); [P.bx('ferro', (k * c * 3.0, k * s * 3.0, 0), (.4, .4, .3), math.degrees(a)) for k in (-1, 1)]
    cadeado(P, 0, -2.02, 1.62, .46); P.escudo('sapo', 0, -2.24, .56, .95); sapo(P, 0, .35, 1.5, 1.7)
    for x, y, r in ((-.42, -2.05, .06), (.46, -1.9, 0)): P.tubo('z_palha', [(x, y + .2, 1.2), (x * 1.1, y - .1, 1.75), (x * 1.3, y - .5, 2.1)], .02, n=3)          # canudos de junco: tentaram beber por eles
    S = Loc(-3.5, -2.3, 22, 0.); S.viga('z_tabua', (0, .06, -.4), (0, .06, 2.1), .15); placa(S, 'dono', 0, -.05, 1.65, 1.35, tabua='z_tabua', rot=-3); S.col(0, 0, .32); marca('ler1', *S.xy(.2, -1.2), 200)
    for i in range(7): a = rad(-62 + i * 21); balde(math.sin(a) * 4.0, -math.cos(a) * 4.0, R.uniform(.8, 1.1), 0., 30 * i if i in (2, 5) else None)
    for x, y in ((3.7, -1.9), (-3.9, 1.9)): bx('pedra', (x, y, -.3), (.55, .55, .8)); tubo('ferro', [(x, y, .4), (x, y, 2.5)], .05, 4); lampiao(Loc(x, y, 0, 0.), 0, 0, 2.5, 1.1, 8., (.62, 1., .35)); col(x, y, .42)
    D = Loc(4.2, 2.0, -30, 0.); cranio(D, 0, 0, .1, 1., 20, -16); ossinho(*D.xy(.4, .2), 60, 1.1); tigela(*D.xy(-.35, -.35), 0., .16); moitas([(-3.4, 3.4), (2.6, 4.0), (5.0, -.4), (-5.2, -.4)]); marca('ler2', 0, -3.5, 180); marca('item1', 3.0, 3.9, 0); marca('ini1', -4, 2.8, 0); marca('ini2', 4.8, .8, 0); marca('chega', 0, -6.6, 180)
# ================================================================== quem constrói o quê: semente e teto de triângulos
TODOS = dict(porta_sapo=(porta_sapo, 1, 6000), porta_coruja=(porta_coruja, 2, 6000), porta_lampreia=(porta_lampreia, 4, 6000), porta_solar=(porta_solar, 3, 6000), cardal=(cardal, 5, 6000),
             **{f.__name__: (f, 20 + i, 2200) for i, f in enumerate((moinho, forca, ermida, menires, celeiro, sinos, jaulas, vigia, balsa, poco_lacrado, cruzeiro))})
if __name__ == '__main__':
    for n_ in os.environ.get('LUG', '').split() or TODOS:
        if n_ == 'texturas': texturas(); continue
        f_, s_, t_ = TODOS[n_]
        try: novo(s_); f_(); salva(n_, 30 if t_ > 3000 else 14, teto=t_)
        except Exception: import traceback; print('## FALHOU', n_); traceback.print_exc()
