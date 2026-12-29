"""O lugar onde a vila acontece: as 12 casas e a obra (casas.glb), a praca e as festas (praca.glb) e o quarto (interior.glb).

Frente de tudo = -Y do Blender = +Z da Godot, virada para a camera. Origem no meio do lote, no chao. Casa cabe em 2,8 m.
A parede principal usa a cor `tinge`: sai quase branca e o jogo pinta. Os pontos de encaixe (porta, fumaca, luz, trabalho) vao em casas.json.
Uso: python casas.py [casas|praca|interior ...] [--so Nome,Nome*] [--saida PASTA]      (com --so, gera so essas pecas: use outra pasta)
"""
import fnmatch, json, os, sys, time
import numpy as np
from massa import *
import massa, glb
from fazenda import por_malha, soltar, almofada, rn3, G_
from maquinas import CORES as CORES_MAQUINAS, lista, cor, polar
from inimigos import pedrinha

CORES = dict(CORES_MAQUINAS, crosta='#D58C3C', crosta2='#F6DFA6', casco_tatu='#8A7565', casco_tatu2='#B9A48E', noite='#4B5570', correio='#F3BF2E', grama_teto='#74B94E', grama_teto2='#5FA845', listra='#EE9A32', rabo='#8C5330',
             pena_azul='#2F7FD0', pena_ouro='#F5BE34', pena_vinho='#C8405A', linha='#E0639A', breu='#35333F', tinta1='#F39A2B', tinta2='#3FA7D6', tinta3='#E8628F', tinta4='#F6CF3E', tinta5='#58B368', regia='#5FAE4A', regia2='#86C964', viola='#C9783A', viola2='#8C4B28',
             melancia='#E5566B', palha_teto='#DDBB72', palha_teto2='#C9A25A', musgo='#7FA65A', pelo='#E0A03A', pinta='#4A3526', casco='#6E5F33', casco2='#C9A94F', lona='#D0692E', meia='#3A2A28', livro1='#4A8CC9', livro2='#D9A83A', livro3='#58A45F', livro4='#C0567E',
             barro_novo='#C98E62', toalha='#FFF4E2', toalha2='#4A8CC9', prato='#FFFFFF', folha_coco='#5BAA62', coco='#7A5236', vinho='#7D4C8E', uva='#8E6BC4', balao1='#E8628F', balao2='#F6CF3E', parede_quarto='#FFFFFF', tabua_piso='#D3A06B', tabua_piso2='#C48F5B', rodape='#A8713F')
PONTOS = {}         # nome -> pontos de encaixe, em metros da Godot


def ponto(nome, **k):
    """Guarda pontos (x, y, z do Blender) ja no eixo da Godot."""
    f = lambda p: [round(p[0], 3), round(p[2], 3) if len(p) > 2 else 0., round(-p[1], 3)]
    PONTOS.setdefault(nome, {}).update({a: ([f(p) for p in b] if isinstance(b, list) else f(b)) for a, b in k.items()})


# ------------------------------------------------------------------ jeitos de fazer
def mole(nome, cor_, faz, alvo=240, voxel=.055, chato=None):
    """Massa fundida: monta com pedacos lisos, funde, simplifica e guarda a normal da malha fina. `chato` achata embaixo."""
    g = G_(cor_, nome); faz(g); velho, Q.fundido = Q.fundido, alvo; ob = g.fim(bevel=0, fundir=voxel); Q.fundido = velho
    if chato is not None:
        for p in lista(ob): p.v[:, 2] = np.maximum(p.v[:, 2], chato)
    return ob


def aqui(x, y, z, rx=0, ry=0, rz=0): return Matrix.Translation((x, y, z)) @ Euler((R(rx), R(ry), R(rz))).to_matrix().to_4x4()


def arco(w, h, n=5):
    """Contorno de porta: reto embaixo, redondo em cima."""
    r = w / 2; return [(r, 0)] + [(r * math.cos(a), h - r + r * math.sin(a)) for a in np.linspace(0, math.pi, n + 2)] + [(-r, 0)]


def quadro(w, h, r=.06):
    """Retangulo de canto gordo, com o meio na origem."""
    a, b = w / 2, h / 2; return [(a - r, -b), (a, -b + r), (a, b - r), (a - r, b), (-a + r, b), (-a, b - r), (-a, -b + r), (-a + r, -b)]


def roda(r, n=10, esc=1.): return [(r * math.cos(a) * esc, r * math.sin(a)) for a in np.arange(n) * 2 * math.pi / n]


def placa(cor_, contorno, M, meia=.035, bojo=.055, dentro=.035, alfa=None, nome='placa'):
    """Massa cortada no contorno (x, z) e estufada; a frente e -Y de M."""
    v, t = almofada(contorno, meia, bojo, dentro); soltar([por_malha([tuple(M @ V(p)) for p in v], t, cor_, nome, 0, 70, alfa=alfa)], nome)


def porta(M, w=.62, h=1.08, cor_='madeira2', moldura='madeira', vidro=False, reta=False):
    """Porta gorda com moldura, macaneta e, se quiser, olho de vidro. M: soleira, no plano da parede."""
    c = arco if not reta else (lambda a, b, n=5: [(x, z + b / 2) for x, z in quadro(a, b)])
    placa(moldura, c(w + .16, h + .08), M, .05, .07, .03, nome='moldura'); placa(cor_, c(w, h), M @ aqui(0, -.045, 0), .04, .065, .03, nome='porta')
    g = G_('ouro', 'macaneta'); g.bola(.042, (w * .30, -.125, h * .46), M=M, irr=0); g.fim()
    if vidro: placa('vidro', roda(w * .20, 8), M @ aqui(0, -.085, h * .70), .02, .035, .02, nome='vidro')


def janela(M, w=.46, h=.46, cor_='creme', redonda=False, cruz=True, peitoril=True):
    """Janela que acende: moldura, vidro (alfa 0) e travessas. M: meio da janela, no plano da parede."""
    c = (lambda a, b: roda(a / 2, 10, 1.)) if redonda else (lambda a, b: quadro(a, b, .07))
    placa(cor_, c(w + .15, h + .15), M, .045, .06, .03, nome='caixilho'); placa('vidro', c(w, h), M @ aqui(0, -.04, 0), .02, .035, .02, nome='vidro')
    if cruz:
        g = G_(cor_, 'travessa'); g.membro((0, -.075, -h * .46), (0, -.075, h * .46), .022, segs=4, M=M); g.membro((-w * .46, -.08, 0), (w * .46, -.08, 0), .022, segs=4, M=M); g.fim()
    if peitoril and not redonda: g = G_(cor_, 'peitoril'); g.caixa((w + .24, .13, .07), (0, -.07, -h / 2 - .09), M=M); g.fim(bevel=.02)


def escamas(nome, cor_, a, b, desce, n, esp=.07, m=3, fundo=.42, alfa=None):
    """Uma fiada de telha, pena ou palha: tira que desce de a-b com a beirada em lobos gordos."""
    a, b, d = V(a), V(b), V(desce); N = (b - a).cross(d).normalized(); N = N if N.z > 0 or abs(N.z) < 1e-3 and N.y < 0 else -N; v, t = [], []; rn = random.Random(n * 7 + len(nome)); q = [rn.uniform(-.06, .06) for _ in range(n)]
    for k in range(n * m + 1):
        i, u = min(k // m, n - 1), (k % m) / m if k < n * m else 1.; s = 4 * u * (1 - u); e = 1 - fundo * (1 - s ** .42 if s > 0 else 1) + q[i] * s; p = a + (b - a) * (k / (n * m))
        for c, h in ((0, -.01), (.5, .55 + .45 * s), (e - .06, .30 + .55 * s), (e, -.25)): v.append(p + d * c + N * esp * h)
    for k in range(n * m):
        for j in range(3): x = k * 4 + j; t += [(x, x + 1, x + 5), (x, x + 5, x + 4)]
    if (v[1] - v[0]).cross(v[4] - v[0]).dot(N) < 0: t = [x[::-1] for x in t]
    soltar([por_malha([tuple(x) for x in v], t, cor_, nome, 0, 75, alfa=alfa)], nome)


def listrado(nome, cores, x0, x1, perfil, n, m=2, lobo=.10, M=None):
    """Lona listrada: perfil (y, z) puxado de x0 a x1, em n listras; a ultima volta cai em lobos."""
    larg = (x1 - x0) / n; M = M or Matrix()
    for q, c in enumerate(cores):
        ps = []
        for i in range(q, n, len(cores)):
            v, t = [], []; l = len(perfil)
            for k in range(m + 1):
                u = k / m; s = math.sqrt(max(0, 4 * u * (1 - u)))
                for j, (y, z) in enumerate(perfil): v.append((x0 + larg * (i + u), y, z + .022 * s * (0 < j < l - 1) - lobo * s * (j == l - 1)))
            for k in range(m):
                for j in range(l - 1): a = k * l + j; t += [(a, a + l, a + l + 1), (a, a + l + 1, a + 1)]
            f = np.cross(np.array(v[l]) - v[0], np.array(v[1]) - v[0]); t = t if f[2] < 0 else [x[::-1] for x in t]; ps.append(por_malha([tuple(M @ V(x)) for x in v], [x[::-1] for x in t], c, nome, i, 75))
        soltar(ps, nome)


def arvore_bvh(obs): v, t = juntar([p for o in obs for p in lista(o)]); return BVHTree.FromPolygons(v.tolist(), t.tolist())


def bate(bv, p, d=(0, 0, -1)):
    """Ponto e normal onde um raio vindo de longe encosta na peca."""
    d = V(d).normalized(); p = V((*p, 0)[:3]); c, n, _, _ = bv.ray_cast(p - d * 6, d); return (c, n if n.dot(d) < 0 else -n) if c else (None, None)


def pinta(bv, x, y, r, cor_, alto=.025, frente=False, n=7, esc=(1, 1), g=0, alfa=None, nome='pinta'):
    """Bolota chata grudada numa superficie, vista de cima (x, y) ou da frente (x, z)."""
    P = (lambda a, b: (a, 0, b)) if frente else (lambda a, b: (a, b, 0)); d = (0, 1, 0) if frente else (0, 0, -1); v = []; rn = random.Random(int(x * 97 + y * 31)); k0 = rn.uniform(0, 6)
    for i in range(n + 1):
        a = k0 + 2 * math.pi * i / n; q = r * (rn.uniform(.88, 1.1) if i < n else 0); u, w = math.cos(a) * q * esc[0], math.sin(a) * q * esc[1]; u, w = u * math.cos(R(g)) - w * math.sin(R(g)), u * math.sin(R(g)) + w * math.cos(R(g))
        c, m = bate(bv, P(x + u, y + w), d)
        if c is None: return
        v.append(c + m * (alto * .55 if i < n else alto))
    s = 1 if not frente else 1; t = [(i, (i + 1) % n, n) for i in range(n)]; f = (v[1] - v[0]).cross(v[n] - v[0]); t = t if f.dot(V((0, -1, 0) if frente else (0, 0, 1))) > 0 else [q[::-1] for q in t]
    soltar([por_malha([tuple(q) for q in v], t, cor_, nome, 0, 180, alfa=alfa)], nome)


def fita(bv, pts, larg, alto, cor_, nome='fita', passos=5, alfa=None):
    """Cordao de massa deitado por cima de uma peca, seguindo pts (x, y), gordo no meio e fino nas pontas."""
    P = [V((x, y, 0)) for x, y in pts]; C = []
    for i in range(passos + 1): f = i / passos * (len(P) - 1); k = min(int(f), len(P) - 2); C.append(P[k].lerp(P[k + 1], f - k))
    v, t = [], []
    for i, p in enumerate(C):
        d = (C[min(i + 1, passos)] - C[max(i - 1, 0)]).normalized(); l = V((-d.y, d.x, 0)); w = larg / 2 * (.25 + .75 * math.sin(math.pi * i / passos))
        for s, h in ((-1, .004), (0, alto), (1, .004)):
            c, m = bate(bv, p + l * w * s)
            if c is None: return
            v.append(c + m * h)
    for i in range(passos): a = i * 3; t += [(a, a + 3, a + 4), (a, a + 4, a + 1), (a + 1, a + 4, a + 5), (a + 1, a + 5, a + 2)]
    if (v[3] - v[0]).cross(v[4] - v[0]).z < 0: t = [q[::-1] for q in t]
    soltar([por_malha([tuple(q) for q in v], t, cor_, nome, 0, 180, alfa=alfa)], nome)


def flor(p, r, cor_, M=None, n=5, miolo='amarelo'):
    """Flor gorda de poucas faces, virada para cima (ou para onde M mandar)."""
    M = (M or Matrix()); T_ = Matrix.Translation(p) @ M; ps = []
    for i in range(n):
        a = 2 * math.pi * i / n + .4; c = V((math.cos(a) * r * .62, math.sin(a) * r * .62, 0)); v = [c + V((math.cos(a + b) * r * .50, math.sin(a + b) * r * .44, -.012 - .03 * (abs(b) > 2))) for b in np.arange(6) * math.pi / 3 - math.pi * 2 / 3] + [c + V((0, 0, r * .20))]
        ps.append(por_malha([tuple(T_ @ x) for x in v], [(k, (k + 1) % 6, 6) for k in range(6)], cor_, 'petala', i, alfa=1.))
    v = [(r * .28 * math.cos(b), r * .28 * math.sin(b), r * .10) for b in np.arange(5) * 2 * math.pi / 5] + [(0, 0, r * .36)]; ps.append(por_malha([tuple(T_ @ V(x)) for x in v], [(k, (k + 1) % 5, 5) for k in range(5)], miolo, 'miolo', n)); soltar(ps, 'flor')


def tubo(pts, r, cor_, segs=3, nome='corda', ponta=False, alfa=None):
    """Fio ou pau de uma peca so, sem emenda: bem mais barato que uma fileira de membros. r = raio ou lista de raios."""
    P = [V(p) for p in pts]; rs = r if isinstance(r, (list, tuple)) else [r] * len(P); v, t, l = [], [], None
    for i, p in enumerate(P):
        d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); l = (l - d * l.dot(d)).normalized() if l else d.cross(V((0, 0, 1)) if abs(d.z) < .9 else V((1, 0, 0))).normalized(); b = d.cross(l); v += [p + (l * math.cos(a) + b * math.sin(a)) * rs[i] for a in np.arange(segs) * 2 * math.pi / segs]
    for i in range(len(P) - 1):
        for j in range(segs): a, c = i * segs + j, i * segs + (j + 1) % segs; t += [(a, c, c + segs), (a, c + segs, a + segs)]
    if ponta:
        for q, d, inv in ((0, P[0] - P[1], 1), (len(P) - 1, P[-1] - P[-2], 0)): v.append(P[q] + d.normalized() * rs[q] * .35); f = [(q * segs + j, q * segs + (j + 1) % segs, len(v) - 1) for j in range(segs)]; t += [x[::-1] for x in f] if inv else f
    soltar([por_malha([tuple(x) for x in v], t, cor_, nome, 0, 60, alfa=alfa)], nome)


def gira(perfil, cor_, M=None, segs=10, nome='giro', suave=50, listras=None):
    """Torno com numero certo de lados (o `torno` da massa muda com a densidade). perfil = [(raio, z)]; listras = cor dos gomos alternados."""
    M = M or Matrix(); v, t, c = [], [], []; m = segs
    for r, z in perfil: v += [tuple(M @ V((r * math.cos(2 * math.pi * j / m), r * math.sin(2 * math.pi * j / m), z))) for j in range(m)]
    for i, (a, b) in enumerate(zip(perfil, perfil[1:])):
        for j in range(m):
            p, q = i * m + j, i * m + (j + 1) % m; f = ([] if a[0] == 0 else [(p, q, q + m if b[0] else p + m)]) + ([] if b[0] == 0 else [(p, q + m, p + m)]); t += f; c += [listras if listras and j % 2 else cor_] * len(f)
    p = por_malha(v, t, cor_, nome, 0, suave); p.cor = np.array([cor(x) for x in c]); soltar([p], nome)


ICO = (lambda f: ([V(x).normalized() for x in ((-1, f, 0), (1, f, 0), (-1, -f, 0), (1, -f, 0), (0, -1, f), (0, 1, f), (0, -1, -f), (0, 1, -f), (f, 0, -1), (f, 0, 1), (-f, 0, -1), (-f, 0, 1))],
       ((0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1))))((1 + 5 ** .5) / 2)


def bolinhas(cor_, itens, nome='bolinha'):
    """Muitas bolas pequenas (20 triangulos cada): (ponto, raio[, escala, giro Z])."""
    ps = []
    for i, (p, r, *k) in enumerate(itens): e = k[0] if k else (1, 1, 1); M = Matrix.Translation(p) @ Matrix.Rotation(R(k[1] if len(k) > 1 else i * 37), 4, 'Z'); ps.append(por_malha([tuple(M @ V((x.x * r * e[0], x.y * r * e[1], x.z * r * e[2]))) for x in ICO[0]], ICO[1], cor_, nome, i, 180))
    soltar(ps, nome)


def espigas(cor_, pares, r, nome='espiga', n=5):
    """Graos compridos de ponta dos dois lados (10 triangulos)."""
    ps = []
    for i, (a, b) in enumerate(pares):
        a, b = V(a), V(b); d = (b - a).normalized(); l = d.cross(V((0, 1, 0)) if abs(d.y) < .9 else V((1, 0, 0))).normalized(); m = d.cross(l); c = a.lerp(b, .42); v = [a] + [c + (l * math.cos(q) + m * math.sin(q)) * r for q in np.arange(n) * 2 * math.pi / n] + [b]
        ps.append(por_malha([tuple(x) for x in v], [f for j in range(n) for k in [(j + 1) % n] for f in ((0, 1 + k, 1 + j), (n + 1, 1 + j, 1 + k))], cor_, nome, i, 100))
    soltar(ps, nome)


def florzinha(p, r, cor_, M=None, miolo='amarelo'):
    """Flor de 15 triangulos, para guirlanda e canteiro."""
    T_ = Matrix.Translation(p) @ (M or Matrix()); v = [(r * (1 if i % 2 == 0 else .52) * math.cos(i * math.pi / 5), r * (1 if i % 2 == 0 else .52) * math.sin(i * math.pi / 5), -.10 * r if i % 2 == 0 else .10 * r) for i in range(10)] + [(0, 0, .22 * r)]; w = [(r * .30 * math.cos(b), r * .30 * math.sin(b), r * .14) for b in np.arange(5) * 2 * math.pi / 5] + [(0, 0, r * .42)]
    soltar([por_malha([tuple(T_ @ V(x)) for x in v], [(k, (k + 1) % 10, 10) for k in range(10)], cor_, 'petala', 0, 60, alfa=1.), por_malha([tuple(T_ @ V(x)) for x in w], [(k, (k + 1) % 5, 5) for k in range(5)], miolo, 'miolo', 1)], 'flor')


def vaso(x, y, r, cor_, flores, z=0):
    """Vasinho com folhas e flores. flores = [(dx, dy, altura, cor)]."""
    g = G_(cor_, 'vaso'); g.torno([(0, 0), (r * .72, 0), (r, r * 1.25), (r * 1.14, r * 1.3), (r * 1.14, r * 1.6), (0, r * 1.5)], pos=(x, y, z), segs=8); g.fim(bevel=.012); bolinhas('verde_folha', [((x + r * .6 * math.cos(i * 1.57 + .5), y + r * .6 * math.sin(i * 1.57 + .5), z + r * 1.75), r * .62, (1.15, .85, .55), i * 90) for i in range(4)], 'folhas')
    for dx, dy, h, c in flores: (florzinha if r > .185 else flor)((x + dx * r, y + dy * r, z + r * 1.6 + h), r * .85, c, Euler((R(24), R(dx * 18), 0)).to_matrix().to_4x4())


def lampiao(p, r=.09, gancho=None):
    """Lampiao pequeno: vidro quente (alfa 0) entre duas tampas."""
    x, y, z = p; g = G_('luz_quente', 'luz'); g.bola(r, (x, y, z), (1, 1, 1.1), irr=0); g.fim(); t = G_('madeira', 'tampa'); t.cone(r * 1.25, r * .3, r * .9, (x, y, z + r * .7), segs=7); t.cone(r * .8, r * .9, r * .4, (x, y, z - r * 1.3), segs=7); t.fim(bevel=.01)
    if gancho: h = G_('madeira', 'gancho'); [h.membro(a, b, .028, segs=5) for a, b in zip(gancho, gancho[1:])]; h.fim()


def degrau(x, y, w=.9, d=.38, h=.12, cor_='pedra'): g = G_(cor_, 'degrau'); g.caixa((w, d, h + .04), (x, y, h / 2 - .02)); g.fim(bevel=.05)


def paredes(W, D, A, y0, z0=.12, alvo=230, extra=None, cor_='tinge'):
    """Bloco de massa com canto de dedo. y0 = plano da frente."""
    def faz(g):
        g.caixa((W, D, A), (0, y0 + D / 2, z0 + A / 2)); extra and extra(g)
    return mole('paredes', cor_, faz, alvo)


def base(W, D, y0, h=.2, cor_='pedra', f=.10): g = G_(cor_, 'base'); g.caixa((W + 2 * f, D + 2 * f, h + .04), (0, y0 + D / 2, h / 2 - .02)); g.fim(bevel=.06)


def chamine(x, y, z0, z1, l=.36, cor_='tijolo', gola='pedra'):
    c = G_(cor_, 'chamine'); c.caixa((l, l, z1 - z0), (x, y, (z0 + z1) / 2), topo=(.9, .9)); c.fim(bevel=.04); g = G_(gola, 'gola'); g.caixa((l * 1.22, l * 1.22, .13), (x, y, z1)); g.fim(bevel=.04); f = G_('carvao', 'furo'); f.cone(l * .33, l * .33, .02, (x, y, z1 + .062), segs=8); f.fim(bevel=0)


def e_ob(nome): return [o for o in B.COL.objects if o.name.startswith(nome)][0]


def tipo(ob, a=POLIDA):
    """Muda o tipo de superficie: polida (tinta, agua, metal) ou fosca (papel)."""
    for p in lista(ob): p.alfa[:] = a
    return ob


# ------------------------------------------------------------------ as casas
def casa_capivara():
    """Padaria: o telhado e um pao gigante."""
    y0 = -.58; base(2.28, 1.72, y0); paredes(2.28, 1.72, 1.40, y0)
    pao = mole('pao', 'crosta', lambda g: (g.bola(1, (0, .24, 1.62), (1.40, 1.13, .80), quad=.86, irr=.012), g.bola(1, (0, .22, 1.50), (1.40, 1.13, .34), quad=.8, irr=0)), 420, .06, 1.34)
    for p in lista(pao): k = np.clip((p.v[p.t].mean(1)[:, 2] - 1.40) / .55, 0, 1)[:, None]; p.cor = cor('crosta2') * (1 - k) * .75 + p.cor * (k + (1 - k) * .25)       # embaixo mais claro, como pao assado na pedra
    bv = arvore_bvh([pao])
    for x in (-.78, -.06, .66): fita(bv, [(x - .30, -.42), (x, .06), (x + .26, .62)], .30, .055, 'crosta2', 'corte', 6)
    chamine(.88, .80, 1.6, 2.72, .36)
    porta(aqui(-.62, y0, .16), .64, 1.08, 'madeira2', 'madeira', True); degrau(-.62, -.88, .86, .42, .13)
    janela(aqui(.48, y0, .98), .92, .42, 'madeira', cruz=False, peitoril=False); listrado('toldo', ('creme', 'listra'), -.10, 1.06, [(-.54, 1.44), (-.80, 1.37), (-.97, 1.25), (-1.0, 1.17)], 6, 3, .055)
    p = G_('tabua', 'prateleira'); p.caixa((1.12, .30, .07), (.48, -.73, .66)); p.fim(bevel=.02); q = G_('madeira', 'maos'); [q.membro((.48 + s * .42, -.60, .42), (.48 + s * .42, -.80, .62), .035, segs=5) for s in (-1, 1)]; q.fim()
    b = G_('broa', 'paes'); b.bola(.135, (.12, -.75, .77), (1.1, .9, .75), irr=.03); b.bola(.12, (.84, -.75, .77), (1.2, .85, .72), irr=.03); b.membro((.34, -.80, .76), (.62, -.70, .77), .075, .07, segs=8); b.fim()
    c = G_('crosta2', 'cortes'); [c.membro((x - .05, -.78, z), (x + .05, -.74, z), .018, segs=4) for x, z in ((.12, .868), (.84, .856), (.42, .835), (.53, .838))]; c.fim()
    ce = G_('saco2', 'cesto'); ce.torno([(0, 0), (.19, 0), (.235, .30), (.20, .31), (.17, .20), (0, .20)], pos=(1.08, -1.10, 0), segs=10); ce.fim(bevel=.02); bg = G_('broa', 'baguetes')
    for dx, dy, i, j in ((-.07, .03, -14, 6), (.06, .06, 12, 10), (.02, -.07, 6, -14)): d = V((math.sin(R(i)), math.sin(R(j)), 1)).normalized(); o = V((1.08 + dx, -1.10 + dy, .12)); bg.membro(o, o + d * .50, .062, .052, segs=7)
    bg.fim(); s = G_('juta', 'saco'); s.bola(.21, (-1.13, -.92, .19), (.95, .8, 1.05), quad=.85, irr=.03); s.torno([(.05, 0), (.10, .07), (.06, .08)], pos=(-1.13, -.92, .38), segs=7); s.fim()
    ponto('capivara', porta=(-.62, -1.12), fumaca=(.88, .80, 2.85), luz=[(.48, -.95, .95)], oficio=(.48, -1.30))


def casa_tatu():
    """Ferraria: telhado em faixas, como a carapaca do dono, forja acesa e bigorna no toco."""
    y0 = -.52; base(2.2, 1.60, y0, .2, 'pedra'); paredes(2.2, 1.60, 1.32, y0)
    xs = [(-1.38, 0), (-1.34, .30), (-1.22, .58)]; n = 7       # perfil (x, raio) girado em volta do eixo X: a carapaca
    for i in range(n): a, b = -1.14 + i * 2.28 / n, -1.14 + (i + 1) * 2.28 / n; f = lambda x: math.sqrt(1 - (x / 1.62) ** 2); xs += [(a + .02, f(a) * .95), ((a + b) / 2, f((a + b) / 2) * 1.0), (b - .015, f(b) * 1.045)]
    xs += [(1.22, .60), (1.34, .32), (1.38, 0)]; m = 11; v, t, c = [], [], []
    for x, r in xs:
        for j in range(m + 1): a = math.pi * j / m; v.append((x, .28 - math.cos(a) * r * 1.07, 1.30 + math.sin(a) * r * 1.02))
    for i in range(len(xs) - 1):
        k = cor('casco_tatu2') if 3 <= i < 3 + 3 * n and (i - 3) // 3 % 2 else cor('casco_tatu')
        for j in range(m): a = i * (m + 1) + j; t += [(a, a + m + 1, a + m + 2), (a, a + m + 2, a + 1)]; c += [k, k]
    p = por_malha(v, [x[::-1] for x in t], 'casco_tatu', 'carapaca', 0, 48)
    if p.cn[:, :, 2].mean() < 0: p = por_malha(v, t, 'casco_tatu', 'carapaca', 0, 48)
    p.cor = np.array(c); soltar([p], 'carapaca')
    chamine(-.62, .86, 1.7, 2.95, .42, 'metal2', 'metal2')
    # forja
    M = aqui(-.48, y0, .16); placa('tijolo', arco(1.02, .98, 6), M, .06, .11, .06, nome='boca'); placa('carvao', arco(.72, .78, 6), M @ aqui(0, -.075, 0), .02, .04, .02, nome='fundo'); b = G_('brasa', 'brasa'); b.bola(.30, (-.48, y0 - .10, .24), (1.05, .35, .42), irr=.1); b.fim()
    for x, w, h, c_ in ((-.62, .09, .30, 'brasa'), (-.34, .09, .26, 'brasa'), (-.48, .12, .42, 'chama')): placa(c_, [(w, 0), (w * .8, h * .4), (0, h), (-w * .9, h * .45), (-w, 0)], aqui(x, y0 - .15, .28), .012, .03, .02, nome='chama')
    porta(aqui(.66, y0, .16), .62, 1.04, 'madeira', 'metal2'); fe = G_('metal2', 'ferragens'); [fe.caixa((.50, .03, .07), (.66, y0 - .115, z)) for z in (.45, .88)]; fe.fim(bevel=.01); degrau(.66, -.80, .84, .40, .13)
    f = G_('ouro', 'ferradura'); q = [(.66 + .13 * math.cos(R(a)), y0 - .07, 1.42 + .13 * math.sin(R(a))) for a in (-60, -10, 40, 90, 140, 190, 240)]; [f.membro(a, b, .038, segs=5) for a, b in zip(q, q[1:])]; f.fim()
    janela(aqui(.09, y0, .92), .24, .24, 'metal2', True, False)
    # bigorna
    t_ = G_('madeira', 'toco'); t_.cone(.25, .22, .34, (.06, -1.12, 0), segs=9); t_.fim(bevel=.03); g = G_('pedra_ponta', 'bigorna'); g.caixa((.32, .22, .09), (.06, -1.12, .385), topo=(.8, .8)); g.caixa((.17, .15, .13), (.06, -1.12, .47)); g.caixa((.40, .23, .13), (.08, -1.12, .59)); g.cone(.075, .012, .24, (-.12, -1.12, .60), (0, -90, 0), segs=7); tipo(g.fim(bevel=.025))
    h = G_('madeira2', 'cabo'); h.membro((.02, -1.26, .69), (.28, -1.04, .72), .026, segs=5); h.fim(); h = G_('metal2', 'martelo'); h.caixa((.12, .20, .11), (.04, -1.24, .70), (0, 0, 40)); h.fim(bevel=.02)
    o = G_('ouro', 'porcas'); [o.cone(r, r, .07, p, rt, segs=6) for r, p, rt in ((.13, (1.14, -.93, .0), (0, 0, 10)), (.10, (1.10, -1.16, .0), (0, 0, 40)), (.12, (1.24, -.72, .13), (68, 0, 20)))]; o.fim(bevel=.02); k = G_('carvao', 'carvao'); [k.bola(r, (x, y, r * .6), irr=.12) for x, y, r in ((-1.15, -.90, .14), (-.98, -1.02, .11), (-1.22, -1.08, .10))]; k.fim()
    ponto('tatu', porta=(.66, -1.05), fumaca=(-.62, .86, 3.05), luz=[(-.48, -.95, .55)], oficio=(.06, -1.40))


def casa_angola():
    """Correio: casa alta de telhado pintadinho, envelope na testa e caixa de correio cheia."""
    y0, W, D, zt, zc = -.46, 1.86, 1.62, 1.72, 2.72; base(W, D, y0); paredes(W, D, 1.62, y0, alvo=260, extra=lambda g: g.caixa((W, D, zc - zt), (0, y0 + D / 2, (zc + zt) / 2 - .02), topo=(.03, 1)))
    ang = math.degrees(math.atan2(zc - zt, W / 2)); L = math.hypot(zc - zt, W / 2) + .30; obs = []
    for s in (-1, 1): obs.append(mole('telhado', 'noite', lambda g: g.caixa((L, D + .38, .17), (s * (L / 2 - .02) * math.cos(R(ang)), y0 + D / 2 - .06, zc + .13 - (L / 2 - .02) * math.sin(R(ang))), (0, s * ang, 0)), 110, .055))
    c = G_('noite', 'cumeeira'); c.membro((0, y0 - .24, zc + .15), (0, y0 + D + .08, zc + .15), .10, segs=8); c.fim(); bv = arvore_bvh(obs); rn = random.Random(4)
    for s in (-1, 1):
        for i, x in enumerate((.22, .50, .78, 1.02)):
            for j in range(4): pinta(bv, s * x, y0 - .02 + (j + (.5 if i % 2 else 0)) * .42 + rn.uniform(-.03, .03), .068 + .02 * (i + j) % 3 * .01, 'branco', .02, n=6, alfa=1.)
    # envelope
    M = aqui(0, y0 - .06, 1.96, -8); placa('azul', quadro(.96, .66, .07), M @ aqui(0, .02, 0), .035, .05, .02, nome='borda'); placa('pena_vinho', [(-.12, .345), (-.36, .345), (-.49, .20), (-.49, -.02)], M @ aqui(0, -.035, 0), .01, .015, .005, nome='tarja'); placa('pena_vinho', [(.12, -.345), (.36, -.345), (.49, -.20), (.49, .02)], M @ aqui(0, -.035, 0), .01, .015, .005, nome='tarja'); placa('creme', quadro(.80, .50, .05), M @ aqui(0, -.02, 0), .035, .055, .03, nome='envelope'); g = G_('saco2', 'dobra'); g.membro((-.38, -.065, .23), (0, -.085, -.02), .022, segs=4, M=M); g.membro((.38, -.065, .23), (0, -.085, -.02), .022, segs=4, M=M); g.fim(); g = G_('pena_vinho', 'lacre'); g.bola(.10, (0, -.08, -.03), (1, .42, 1), M=M, irr=.03); g.fim()
    porta(aqui(-.38, y0, .16), .60, 1.06, 'azul', 'creme', True); degrau(-.38, -.74, .80, .38, .13); janela(aqui(.45, y0, 1.0), .40, .46, 'azul')
    # caixa de correio: amarela, com cartas saindo
    x, y = .98, -.98; p = G_('madeira', 'poste'); p.membro((x, y, 0), (x, y, .62), .06, segs=7); p.fim(); b = mole('caixa', 'correio', lambda g: (g.caixa((.40, .54, .26), (x, y, .74)), g.cone(.20, .20, .54, (x, y + .27, .86), (90, 0, 0), segs=14)), 130, .035); placa('azul_escuro', quadro(.24, .10, .03), aqui(x, y - .275, .82), .01, .02, .01, nome='fenda')
    e = G_('branco', 'cartas'); e.caixa((.20, .03, .20), (x - .03, y - .30, .90), (-16, 8, 0)); e.caixa((.18, .16, .025), (x + .02, y - .29, .80), (10, 0, 12)); tipo(e.fim(bevel=.008), FOSCA)
    f = G_('pena_vinho', 'bandeirinha'); f.caixa((.03, .20, .13), (x + .225, y + .02, 1.10)); f.membro((x + .22, y + .10, .80), (x + .22, y + .10, 1.12), .018, segs=4); f.fim(bevel=.01)
    s = G_('juta', 'malote'); s.bola(.23, (-1.08, -.92, .20), (1.05, .85, .95), quad=.85, irr=.03); s.fim(); e = G_('creme', 'cartas2'); [e.caixa((.20, .025, .15), q, r) for q, r in (((-1.15, -.93, .42), (0, 14, 8)), ((-1.02, -.95, .43), (0, -16, -10)), ((-.76, -1.12, .012), (90, 0, 25)))]; e.fim(bevel=.008)
    ponto('angola', porta=(-.38, -1.0), luz=[(.45, -.85, 1.0)], oficio=(.62, -1.28))


def casa_tamandua():
    """Jardim: o telhado e um morrinho de grama florido que escorre pela parede."""
    y0 = -.50; base(2.16, 1.60, y0); paredes(2.16, 1.60, 1.40, y0)
    def morro(g):
        g.bola(1, (0, .32, 1.50), (1.38, 1.04, .84), irr=.02); g.bola(1, (0, .32, 1.55), (1.36, 1.02, .22), quad=.8, irr=0)
        for x, y, r in ((-1.10, -.46, .22), (-.50, -.62, .16), (.02, -.64, .22), (.58, -.62, .15), (1.08, -.44, .23)): g.bola(r, (x, y, 1.42), (1.1, .75, 1.0), irr=0)
    t = mole('morro', 'grama_teto', morro, 520, .06); bv = arvore_bvh([t]); rn = random.Random(9); CF = ('branco', 'flor', 'amarelo', 'pena_vinho', 'uva', 'branco')
    for i, (x, y) in enumerate(((-.92, -.18), (-.48, -.42), (-.08, -.22), (.40, -.44), (.86, -.18), (-.62, .10), (.22, .08), (.68, .22), (-.18, .46), (-.90, .52), (.34, .74))):
        c, n = bate(bv, (x, y)); M = V((0, 0, 1)).rotation_difference((n + V((0, -.35, 0))).normalized()).to_matrix().to_4x4(); flor(c + n * .03, rn.uniform(.145, .20), CF[i % 6], M, miolo='ipe' if CF[i % 6] == 'amarelo' else 'amarelo')
    f = G_('grama_teto2', 'moitas')
    for x, y in ((-.72, -.50), (.12, -.50), (.98, .10), (-.30, .02), (.55, -.16), (-.98, .16)): c, n = bate(bv, (x, y)); f.membro(c, c + V((-.05, -.02, .13)), .045, .015, segs=4); f.membro(c, c + V((.06, -.03, .11)), .045, .015, segs=4)
    f.fim()
    M = aqui(-.52, y0, .68); placa('madeira', roda(.56, 14), M, .05, .08, .04, nome='moldura'); placa('verde_claro', roda(.45, 14), M @ aqui(0, -.05, 0), .04, .07, .04, nome='porta'); g = G_('ouro', 'macaneta'); g.bola(.05, (.0, -.15, 0), M=M, irr=0); g.fim(); degrau(-.52, -.80, .90, .44, .14)
    janela(aqui(.55, y0, .82), .54, .40, 'madeira2', peitoril=False); j = G_('madeira', 'jardineira'); j.caixa((.80, .24, .20), (.55, y0 - .13, .46)); j.fim(bevel=.03); v = G_('verde_folha', 'folhas'); [v.bola(.10, (x, y0 - .15, .58), (1.2, .9, .6), irr=0) for x in (.28, .46, .64, .82)]; v.fim(); T_ = Euler((R(35), 0, 0)).to_matrix().to_4x4()
    for x, c in ((.30, 'flor'), (.55, 'amarelo'), (.80, 'flor')): flor((x, y0 - .22, .68), .115, c, T_, miolo='amarelo' if c != 'amarelo' else 'ipe')
    r = G_('azul', 'regador'); X, Y = -1.12, -1.08; r.torno([(0, 0), (.17, 0), (.15, .27), (0, .27)], pos=(X, Y, 0), segs=10); r.membro((X + .12, Y, .08), (X + .33, Y - .04, .30), .035, .03, segs=5); r.cone(.035, .075, .07, (X + .32, Y - .04, .28), (0, 48, 0), segs=7)
    q = [(X - .13, Y, .08), (X - .27, Y, .20), (X - .14, Y, .33)]; [r.membro(a, b, .025, segs=4) for a, b in zip(q, q[1:])]; r.fim(bevel=.015)
    vaso(.62, -1.18, .13, 'vaso', [(0, -.2, .10, 'pena_vinho')]); vaso(1.04, -1.02, .16, 'vaso2', [(-.5, 0, .10, 'branco'), (.5, .1, .16, 'amarelo')])
    ponto('tamandua', porta=(-.52, -1.10), luz=[(.55, -.95, .85)], oficio=(.10, -1.32))


def casa_quati():
    """Barraca de feira que virou casa: lona listrada, balcao cheio e o rabo anelado de bandeira."""
    y0 = -.44; base(2.36, 1.60, y0, .14, 'tabua2'); paredes(2.2, .90, 1.30, .22, extra=lambda g: (g.caixa((.86, 1.0, 1.30), (.68, y0 + .5, .77)), g.caixa((2.2, 1.3, .62), (0, .40, 1.72), topo=(1, .04))), alvo=260)
    listrado('lona', ('listra', 'creme'), -1.34, 1.34, [(1.36, 1.30), (1.34, 1.46), (.86, 1.86), (.40, 2.22), (.30, 2.24), (-.18, 1.94), (-.66, 1.68), (-.92, 1.58), (-.96, 1.46)], 8, 2, .10)
    c = G_('madeira', 'cumeeira'); c.membro((-1.34, .35, 2.25), (1.34, .35, 2.25), .055, segs=6); [c.membro((x, -.86, 0), (x, -.84, 1.56), .055, .05, segs=6) for x in (-1.24, .16)]; c.fim()
    b = mole('balcao', 'tinge', lambda g: g.caixa((1.26, .40, .66), (-.54, -.66, .33)), 90, .05); t = G_('tabua', 'tampo'); t.caixa((1.42, .56, .08), (-.54, -.68, .68)); t.fim(bevel=.03); f = G_('listra', 'faixa'); [f.caixa((.16, .03, .52), (x, -.865, .32)) for x in (-.96, -.54, -.12)]; f.fim(bevel=.01)
    d = G_('carvao', 'dentro'); d.caixa((1.30, .05, .82), (-.44, .20, 1.12)); d.fim(bevel=.02)
    cx = G_('tabua2', 'caixotes')
    for x in (-.94, -.52): cx.caixa((.38, .34, .14), (x, -.70, .78), topo=(1.1, 1.1))
    cx.fim(bevel=.02); o = G_('laranja', 'laranjas'); [o.bola(.082, (-.94 + dx, -.70 + dy, .89 + dz), irr=0) for dx, dy, dz in ((-.09, -.07, 0), (.09, -.07, 0), (-.08, .08, 0), (.08, .08, 0), (0, 0, .09))]; o.fim(); o = G_('verde_claro', 'repolhos'); [o.bola(.105, (-.52 + dx, -.70 + dy, .90), irr=.03) for dx, dy in ((-.09, .03), (.09, -.03))]; o.fim()
    m = G_('verde_folha', 'casca'); m.bola(.19, (-.10, -.70, .74), (1, .42, .98), irr=0); m.fim(); m = G_('melancia', 'melancia'); m.bola(.16, (-.10, -.745, .755), (1, .30, 1), irr=0); m.fim()
    ba = G_('amarelo', 'bananas'); [ba.membro((-.72 + i * .055, -.84, 1.40), (-.74 + i * .085, -.90, 1.19), .036, .022, segs=5) for i in range(4)]; ba.fim()
    porta(aqui(.70, y0, .12), .56, 1.04, 'madeira2', 'madeira', True); degrau(.70, -.70, .72, .36, .09, 'tabua')
    lz = G_('luz_quente', 'luzes'); [lz.bola(.062, (x, -.93, z), (1, 1, 1.2), irr=0) for x, z in ((-1.02, 1.34), (-.34, 1.32), (.34, 1.32), (1.02, 1.34))]; lz.fim(); f = G_('madeira', 'fio'); q = [V((x, -.92, z)) for x, z in ((-1.24, 1.46), (-1.02, 1.42), (-.34, 1.40), (.34, 1.40), (1.02, 1.42), (1.24, 1.46))]; [f.membro(a, b_, .014, segs=3) for a, b_ in zip(q, q[1:])]; f.fim()
    # o rabo do quati: aneis claros e escuros, enrolado para cima
    q = [V((1.02, .35, 2.22)), V((1.12, .35, 2.42)), V((1.20, .34, 2.63)), V((1.20, .32, 2.85)), V((1.07, .30, 3.02)), V((.87, .28, 3.02)), V((.78, .27, 2.86))]
    for i, (a, b_) in enumerate(zip(q, q[1:])): g = G_('rabo' if i % 2 == 0 else 'crosta2', 'rabo'); g.membro(a, b_, .115 - i * .010, .108 - i * .012, segs=8); g.fim()
    soltar(moeda(.24, .09, aqui(.70, y0 - .10, 1.42, 80)), 'moeda')
    vaso_ = G_('juta', 'saco'); vaso_.bola(.20, (1.16, -.96, .17), (.95, .85, .95), quad=.85, irr=.03); vaso_.fim(); g = G_('milho_folha', 'milhos'); g = G_('amarelo', 'espigas'); [g.membro((1.16 + dx, -.98 + dy, .28), (1.16 + dx * 2, -.99 + dy * 2, .48), .055, .035, segs=6) for dx, dy in ((-.06, 0), (.05, .04), (.02, -.06))]; g.fim()
    ponto('quati', porta=(.70, -.98), luz=[(-.5, -.95, 1.15)], oficio=(-.52, -1.26))


def moeda(r, esp, M):
    from fazenda import disco_moeda
    return disco_moeda(r, esp, M, 14, False)


def casa_arara():
    """Atelie de costura: telhado de penas, carretel gigante, agulha espetada e botao na porta."""
    y0, W, D, zt, zc = -.46, 2.12, 1.50, 1.64, 2.40; base(W, D, y0); ym = y0 + D / 2; paredes(W, D, 1.56, y0, extra=lambda g: g.caixa((W, D, zc - zt), (0, ym, (zc + zt) / 2), topo=(1, .04)))
    m = D / 2 + .30; h = zc - zt + .30 * (zc - zt) / (D / 2); X = W / 2 + .24
    for s, n in ((-1, 6), (1, 4)):
        d = V((0, s * m, -h))
        for k, c in ((2, 'pena_azul'), (1, 'pena_ouro'), (0, 'pena_vinho')): a = V((-X, ym, zc + .13)) + d * (k * .315); escamas('penas', c, a, a + V((2 * X, 0, 0)), d * .42, n, .10 + .02 * (2 - k) / 2, 4 if s < 0 else 3)
    c = G_('pena_vinho', 'cumeeira'); c.membro((-X, ym, zc + .14), (X, ym, zc + .14), .09, segs=7); c.fim()
    porta(aqui(-.18, y0, .16), .62, 1.08, 'pena_azul', 'creme', True); degrau(-.18, -.74, .84, .38, .13); janela(aqui(.62, y0, .92), .44, .50, 'pena_ouro')
    # botao em cima da porta
    M = aqui(-.18, y0 - .36, 1.70, -32); placa('linha', roda(.27, 14), M, .03, .05, .05, nome='botao'); b = G_('pena_vinho', 'aro'); q = [(.225 * math.cos(a), -.055, .225 * math.sin(a)) for a in np.arange(13) * math.pi / 6]; [b.membro(u, w, .032, segs=4, M=M) for u, w in zip(q, q[1:])]; b.fim(); f = G_('madeira', 'furos'); [f.cone(.036, .036, .02, (x, -.045, z), (90, 0, 0), segs=6, M=M) for x in (-.07, .07) for z in (-.07, .07)]; f.fim(bevel=0)
    # carretel
    x, y = -1.03, -.86; t = G_('madeira2', 'carretel'); t.cone(.33, .33, .11, (x, y, 0), segs=14); t.cone(.33, .33, .11, (x, y, .92), segs=14); t.cone(.10, .09, .05, (x, y, 1.03), segs=8); t.fim(bevel=.035); l = G_('linha', 'fio'); l.torno([(0, .10), (.23, .10), (.265, .19), (.235, .26), (.27, .35), (.24, .43), (.27, .52), (.24, .60), (.27, .69), (.235, .77), (.26, .86), (.22, .93), (0, .93)], pos=(x, y, 0), segs=12); l.fim(bevel=0)
    # agulha atravessando o telhado, com a linha
    a, b_ = V((.62, -.66, 1.66)), V((1.04, .30, 3.02)); g = G_('metal', 'agulha'); d = (b_ - a).normalized(); g.membro(a, b_, .022, .046, segs=6); u = d.cross(V((0, 0, 1))).normalized(); q = [b_ + d * (.10 + .10 * math.sin(k)) + u * .062 * math.cos(k) for k in np.arange(9) * math.pi / 4 - math.pi / 2]; [g.membro(i, j, .026, segs=4) for i, j in zip(q, q[1:])]; tipo(g.fim())
    q = [b_ + d * .10, V((.88, -.02, 3.02)), V((.52, -.42, 2.62)), V((.10, -.86, 2.16)), V((-.52, -1.08, 1.56)), V((-1.0, -1.10, .92))]; q = [q[0].lerp(q[1], .0)] + [V(p) for i in range(5) for k in (.5, 1) for p in [catmull(q, i, k)]]; g = G_('linha', 'linha'); [g.membro(i, j, .020, segs=4) for i, j in zip(q, q[1:])]; g.fim()
    # manequim
    x, y = 1.06, -1.0; p = G_('madeira', 'pe'); p.cone(.17, .13, .05, (x, y, 0), segs=9); p.membro((x, y, .04), (x, y, .90), .030, segs=5); p.bola(.05, (x, y, .92), irr=0); p.fim(bevel=.015); v = G_('pena_azul', 'vestido'); v.torno([(0, .30), (.25, .29), (.13, .55), (.155, .72), (.10, .80), (0, .82)], pos=(x, y, 0), segs=10); v.fim(bevel=.02); f = G_('pena_ouro', 'cinto'); f.torno([(.10, .52), (.155, .53), (.155, .59), (.10, .60)], pos=(x, y, 0), segs=10); f.fim(bevel=0)
    ponto('arara', porta=(-.18, -1.0), luz=[(.62, -.85, .95)], oficio=(.62, -1.22))


def catmull(P, i, t):
    a, b, c, d = P[max(i - 1, 0)], P[i], P[min(i + 1, len(P) - 1)], P[min(i + 2, len(P) - 1)]; return .5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)


def escorrido(x, larg, y_topo, y_fim, z, queda, cor_, pingo=.085, alto=.055):
    """Tinta derramada: larga no alto do telhado, vira pingo e morre na telha (queda = 0) ou passa da beirada e escorre pela frente. z(y) = altura do telhado."""
    K = ((-1, .0), (-.6, .85), (.6, .85), (1, .0)); v = []; d = lambda k: .03 * math.sin(k * 1.9 + x * 7)
    for k, (f, w) in enumerate(((0, larg), (.30, larg * 1.04), (.52, larg * .94), (.68, larg * .62), (.80, pingo * 1.1), (.94, pingo))):
        y = y_topo + (y_fim - y_topo) * f; v += [(x + u * w + d(k), y, z(y) + alto * h) for u, h in K]
    if queda:
        zb = z(y_fim); v += [(x + u * w + d(6), y_fim - o * (.25 + h), zb + .01 - queda * f) for f, w, o in ((.04, pingo, .035), (.5, pingo * .85, .045), (.84, pingo * 1.25, .075), (1., pingo * .5, .02)) for u, h in K]
    else: v += [(x + u * w + d(5), y_fim - q, z(y_fim - q) + alto * h * g) for q, w, g in ((0, pingo * 1.45, 1.25), (.07, pingo * 1.35, 1.1), (.13, pingo * .6, .3)) for u, h in K]
    n = len(v) // 4; t = [q for i in range(n - 1) for j in range(3) for a in [i * 4 + j] for q in ((a, a + 1, a + 5), (a, a + 5, a + 4))] + [(n * 4 - 4, n * 4 - 3, n * 4 - 2), (n * 4 - 4, n * 4 - 2, n * 4 - 1)]
    A = np.array(v); f = np.cross(A[1] - A[0], A[5] - A[0]); soltar([por_malha(v, t if f[2] > 0 else [q[::-1] for q in t], cor_, 'tinta', 0, 100, alfa=POLIDA)], 'tinta')


def casa_tucano():
    """Atelie do pintor: tinta derramada no telhado, toldo em forma de bico e cavalete na porta."""
    y0, W, D = -.44, 2.16, 1.62; base(W, D, y0); y1 = y0 + D; a = 16; z = lambda y: 1.62 + (y - y0) * math.tan(R(a)) + .20
    def corpo(g): g.caixa((W, D, 1.40), (0, y0 + D / 2, .82)); g.caixa((W, D * .98, .52), (0, y0 + D / 2, 1.60), (a, 0, 0))
    paredes(W, D, .5, y0, extra=corpo, alvo=260); mole('telhado', 'breu', lambda g: g.caixa((W + .42, (D + .56) / math.cos(R(a)), .20), (0, y0 + D / 2 - .04, z(y0 + D / 2 - .04) - .11), (a, 0, 0)), 170, .06)
    yb, yt = y0 - .33, y1 + .20
    for x, w, fim, q, c in ((-1.07, .19, yb, .42, 'tinta2'), (-.70, .20, .16, 0, 'tinta4'), (-.30, .22, yb, .30, 'tinta1'), (.10, .20, -.12, 0, 'tinta5'), (.50, .22, yb, .52, 'tinta3'), (.92, .22, .30, 0, 'tinta2'), (1.14, .12, yb, .28, 'tinta4')): escorrido(x, w, yt, fim, z, q, c)
    porta(aqui(-.52, y0, .16), .62, 1.04, 'tinta5', 'breu', True); degrau(-.52, -.72, .84, .38, .13); janela(aqui(.52, y0, .92), .74, .56, 'breu')
    # placa em forma de paleta, na beirada do telhado
    M = aqui(-.74, y0 - .46, 1.68, -32, 0, 0); pal = [(.42, -.04), (.36, .20), (.14, .31), (-.16, .30), (-.38, .16), (-.44, -.08), (-.30, -.27), (-.08, -.22), (.04, -.12), (.18, -.22), (.34, -.20)]; placa('madeira2', pal, M, .03, .05, .035, nome='paleta')
    for x, w, r, c in ((-.27, -.10, .085, 'tinta3'), (-.23, .11, .085, 'tinta4'), (-.02, .18, .085, 'tinta2'), (.19, .13, .085, 'tinta5'), (.29, -.05, .075, 'tinta1')): placa(c, [(p + x, q + w) for p, q in roda(r, 7)], M @ aqui(0, -.045, 0), .01, .035, .025, nome='tinta_paleta', alfa=POLIDA)
    # respingos na parede
    bv = arvore_bvh([e_ob('paredes')])
    for x, h, r, c in ((.06, .48, .07, 'tinta3'), (-.02, 1.12, .05, 'tinta2'), (.96, .42, .08, 'tinta4'), (.40, .36, .05, 'tinta5'), (-.96, .60, .07, 'tinta1')): pinta(bv, x, h, r, c, .03, True, alfa=POLIDA)
    # cavalete
    x, y = .60, -1.12; m = G_('madeira', 'cavalete'); [m.membro((x + a_, y + b_, 0), (x + c_, y + .06, 1.02), .030, .026, segs=5) for a_, b_, c_ in ((-.24, -.06, -.06), (.24, -.06, .06), (0, .24, 0))]; m.caixa((.50, .10, .05), (x, y - .06, .38)); m.fim(bevel=.015); T_ = aqui(x, y - .055, .68, -10); placa('creme', quadro(.56, .50, .03), T_, .025, .035, .02, nome='tela')
    for u, w, r, e, c in ((0, -.13, .22, (1.05, .38), 'tinta5'), (.10, .10, .085, (1, 1), 'tinta1'), (-.12, .06, .06, (1.6, .8), 'tinta2')): placa(c, [(p * r * e[0] + u, q * r * e[1] + w) for p, q in roda(1, 8)], T_ @ aqui(0, -.032, 0), .006, .014, .02, nome='pintura', alfa=POLIDA)
    # baldes e pincel gigante
    for x, y, r, c in ((1.16, -.86, .15, 'tinta3'), (-1.16, -.98, .16, 'tinta2'), (-.90, -1.20, .12, 'tinta4')):
        g = G_('metal', 'balde'); g.torno([(0, 0), (r * .82, 0), (r, r * 1.7), (r * .8, r * 1.72), (0, r * 1.5)], pos=(x, y, 0), segs=10); g.fim(bevel=.012); g = G_(c, 'tinta_balde'); g.cone(r * .86, r * .86, .03, (x, y, r * 1.62), segs=10); g.membro((x - r * .5, y - r * .9, r * 1.62), (x - r * .45, y - r * .98, r * .7), r * .22, r * .26, segs=5); tipo(g.fim(bevel=0))
    a_, b_ = V((-1.22, -.62, .05)), V((-1.16, -.38, 1.40)); d = (b_ - a_).normalized(); g = G_('madeira2', 'cabo'); g.membro(a_, a_ + d * .92, .040, .055, segs=6); g.fim(); g = G_('metal', 'virola'); g.membro(a_ + d * .92, a_ + d * 1.10, .070, .075, segs=8); g.fim(); g = G_('tinta1', 'cerdas'); g.membro(a_ + d * 1.14, a_ + d * 1.36, .090, .03, segs=8); g.fim()
    ponto('tucano', porta=(-.52, -.98), luz=[(.52, -.85, .95)], oficio=(.18, -1.28))


def casa_sapo():
    """Casa de lagoa: telhado de vitoria-regia com dois olhos que acendem, agua em volta e viola encostada."""
    r0 = 1.38; g = G_('areia', 'margem'); g.torno([(0, 0), (r0, 0), (r0 - .02, .06), (r0 - .16, .085), (r0 - .20, .04), (0, .04)], esc=(1, .98, 1), segs=22); g.fim(bevel=0); a = G_('agua', 'agua'); a.cone(1.20, 1.20, .02, (0, 0, .045), segs=20); a.fim(bevel=0)
    y0 = -.44; yc = .30; b = G_('madeira', 'estacas'); [b.membro((x, y, 0), (x, y, .24), .08, segs=6) for x, y in ((-.62, -.18), (.62, -.18), (0, -.42))]; b.fim(); p = G_('tabua', 'piso'); p.cone(.98, .96, .12, (0, yc - .06, .20), segs=16); p.fim(bevel=.04)
    mole('paredes', 'tinge', lambda g: g.torno([(0, .28), (.86, .28), (.88, .7), (.80, 1.40), (0, 1.42)], pos=(0, yc, 0), segs=26), 200)
    # folha: disco de beirada virada, com o corte e as nervuras
    n, R_ = 22, 1.24; M = aqui(0, yc - .06, 1.44, 7); per = [(0, .10), (.40, .10), (.80, .05), (1.02, .06), (1.10, .20), (1.05, .235), (.985, .12), (.80, .13), (.40, .19), (0, .21)]; v, t = [], []
    for k in range(n + 1):
        a_ = R(-90 + 14 + (360 - 28) * k / n)
        for q, h in per: v.append(tuple(M @ V((R_ * q * math.cos(a_) * 1.02, R_ * q * math.sin(a_) * .93, h))))
    m = len(per)
    for k in range(n):
        for j in range(m - 1): a_, c = k * m + j, (k + 1) * m + j; t += [(a_, c, c + 1), (a_, c + 1, a_ + 1)]
    for k in (0, n): c = k * m; f = [(c, c + i, c + i + 1) for i in range(1, m - 1)]; t += f if k == 0 else [x[::-1] for x in f]
    A = np.array(v); f = np.cross(A[t[0][1]] - A[t[0][0]], A[t[0][2]] - A[t[0][0]]); ob = por_malha(v, t if f[2] < 0 else [x[::-1] for x in t], 'regia', 'folha', 0, 60); k = m - 2; ob = ob if np.cross(ob.v[ob.t[2 * k][1]] - ob.v[ob.t[2 * k][0]], ob.v[ob.t[2 * k][2]] - ob.v[ob.t[2 * k][0]])[2] > 0 else por_malha(v, ob.t[:, ::-1], 'regia', 'folha', 0, 60)       # o meio de cima olha para o ceu
    cl = np.array([j in (3, 4, 5) for _ in range(n) for j in range(m - 1) for _ in (0, 1)] + [False] * (len(t) - 2 * n * (m - 1))); ob.cor[cl] = cor('regia2'); soltar([ob], 'folha'); bv = arvore_bvh([e_ob('folha')])
    for a_ in (-52, -10, 32, 74, 106, 148, 190, 232): fita(bv, [polar(.22, a_)[:2], (polar(1.08, a_)[0], polar(1.08, a_)[1] * .92 + .02)], .075, .025, 'regia2', 'nervura', 3)
    # olhos: duas lucarnas redondas
    for s in (-1, 1):
        o = Matrix.Translation((s * .50, -.30, 1.74)); mole('olho_casa', 'grama_teto2', lambda g: g.bola(.33, o @ V((0, .05, 0)), (1, .95, 1), irr=0), 84, .05); W = o @ aqui(0, -.26, .04, -14); placa('creme', roda(.23, 12), W, .03, .05, .03, nome='caixilho'); placa('vidro', roda(.17, 10), W @ aqui(0, -.035, 0), .02, .045, .02, nome='vidro'); q = G_('madeira', 'pupila'); q.membro((0, -.075, -.16), (0, -.075, .16), .020, segs=4, M=W); q.membro((-.16, -.08, 0), (.16, -.08, 0), .020, segs=4, M=W); q.fim()
    # flor de lotus no meio
    c, _ = bate(bv, (.05, .52)); fl = G_('flor', 'lotus')
    for i in range(6): fl.bola(.16, V((0, 0, 0)), (1.0, .55, .42), M=Matrix.Translation(c + V((.15 * math.cos(i * 1.047), .15 * math.sin(i * 1.047), .11))) @ Matrix.Rotation(i * 1.047, 4, 'Z') @ Matrix.Rotation(R(-48), 4, 'Y'), irr=0)
    fl.fim(); q = G_('amarelo', 'miolo'); q.bola(.09, c + V((0, 0, .13)), irr=0); q.fim()
    P = aqui(0, yc - .87, .30); placa('madeira', arco(.76, 1.02, 6), P, .05, .07, .03, nome='moldura'); placa('viola2', arco(.60, .93, 6), P @ aqui(0, -.045, 0), .04, .065, .03, nome='porta'); q = G_('ouro', 'macaneta'); q.bola(.045, (.18, -.12, .44), M=P, irr=0); q.fim(); placa('vidro', roda(.13, 8), P @ aqui(0, -.085, .66), .02, .035, .02, nome='vidro')
    d = G_('tabua', 'ponte'); [d.caixa((.62, .19, .07), (0, -.72 - i * .215, .20 - i * .045), (0, 0, (-3, 2, -2)[i])) for i in range(3)]; d.fim(bevel=.025)
    # viola: caixa em oito, boca, braco e cordas
    T_ = aqui(.94, -.58, .10, -16, 14, -10); vi = mole('viola', 'viola', lambda g: (g.bola(.26, T_ @ V((0, 0, .25)), (1, .36, .92), irr=0), g.bola(.20, T_ @ V((0, 0, .53)), (1, .42, .92), irr=0)), 150, .035); g = G_('viola2', 'braco'); g.caixa((.085, .07, .52), (0, -.05, .90), M=T_); g.caixa((.13, .06, .16), (0, -.04, 1.20), M=T_); g.caixa((.19, .04, .05), (0, -.10, .20), M=T_); g.fim(bevel=.015); g = G_('carvao', 'boca'); g.cone(.075, .075, .02, (0, -.075, .43), (90, 0, 0), segs=9, M=T_); g.fim(bevel=0); g = G_('creme', 'cordas'); [g.membro((x, -.115, .20), (x * .8, -.095, 1.12), .009, segs=3, M=T_) for x in (-.025, .025)]; g.fim()
    f = G_('regia2', 'folhinhas'); [f.cone(r, r * 1.05, .035, (x, y, .06), segs=9) for x, y, r in ((-.86, -.72, .19), (-1.06, -.36, .13), (.45, -1.02, .16), (1.12, .10, .14))]; f.fim(bevel=.01); flor((-.86, -.72, .11), .12, 'flor')
    t = G_('folha_milho', 'taboa'); [t.membro((x, y, 0), (x + d, y, h), .022, .014, segs=4) for x, y, d, h in ((-1.10, .42, -.05, .85), (-1.20, .28, -.12, .66), (-1.02, .56, .03, .98))]; t.fim(); t = G_('madeira', 'espiga_taboa'); [t.membro((x, y, z), (x, y, z + .16), .045, segs=6) for x, y, z in ((-1.15, .42, .74), (-.99, .56, .88))]; t.fim()
    ponto('sapo', porta=(0, -1.30), luz=[(-.50, -.80, 1.60), (.50, -.80, 1.60)], oficio=(.50, -1.25))


def casa_preguica():
    """Casa de sape com a rede armada na varanda."""
    y0, W, D = -.16, 2.04, 1.24; base(W, D + .0, y0, .16, 'tabua2'); v_ = G_('tabua', 'varanda'); [v_.caixa((2.62, .25, .10), (0, -.36 - i * .255, .07)) for i in range(4)]; v_.fim(bevel=.03); paredes(W, D, 1.34, y0)
    # teto de palha: morro largo com tres saias de palha
    ym = y0 + D / 2 + .02; mole('sape', 'palha_teto', lambda g: (g.bola(1, (0, ym, 1.36), (1.02, .72, 1.06), quad=.92, irr=.02),), 120, .06, 1.30); 
    def saia(z, rx, ry, h, n, c, f=0.):
        """Volta de palha: cone aberto com a beirada em tufos."""
        v, t = [], []; q = n * 2
        for k in range(q): a = 2 * math.pi * k / q + f; j = 1 + (.05 if k % 2 else -.03) + .03 * math.sin(k * 1.7); v += [(rx * .66 * math.cos(a), ym + ry * .62 * math.sin(a), z + h), (rx * .92 * math.cos(a), ym + ry * .90 * math.sin(a), z + h * .42), (rx * j * math.cos(a), ym + ry * j * math.sin(a), z - (.09 if k % 2 else -.02)), (rx * .86 * math.cos(a), ym + ry * .84 * math.sin(a), z - .02)]
        for k in range(q):
            a, b = k * 4, (k + 1) % q * 4
            for j in range(3): t += [(a + j, a + j + 1, b + j + 1), (a + j, b + j + 1, b + j)]
        A = np.array(v); fz = np.cross(A[t[0][1]] - A[t[0][0]], A[t[0][2]] - A[t[0][0]])[2]; soltar([por_malha(v, t if fz > 0 else [x[::-1] for x in t], c, 'saia', 0, 60)], 'saia')
    saia(1.38, 1.36, .92, .46, 14, 'palha_teto2'); saia(1.70, 1.20, .82, .46, 12, 'palha_teto', .1); saia(2.02, .96, .66, .44, 10, 'palha_teto2', .2); saia(2.30, .66, .46, .38, 8, 'palha_teto', .3)
    c = G_('madeira', 'nó'); c.torno([(0, 2.52), (.17, 2.52), (.19, 2.62), (.11, 2.68), (.14, 2.84), (0, 2.86)], pos=(0, ym, 0), segs=9); c.fim(bevel=.02)
    mu = G_('musgo', 'musgo'); [mu.bola(r, (x, y, z), (1.25, .8, .34), (24, 0, 0), irr=.08) for x, y, z, r in ((-.74, -.20, 1.66, .20), (-.50, -.32, 1.60, .13), (.86, -.12, 1.68, .15), (.28, -.16, 2.02, .15))]; mu.fim()
    porta(aqui(-.52, y0, .16), .60, 1.02, 'madeira2', 'madeira'); janela(aqui(.50, y0, .92), .54, .44, 'madeira2')
    # rede entre dois mouroes, com franja
    X, Y, Z = 1.16, -.98, 1.02; m = G_('madeira', 'mouroes')
    for s in (-1, 1): m.membro((s * (X + .06), Y, 0), (s * (X + .10), Y, 1.34), .085, .070, segs=8); m.membro((s * (X + .09), Y, 1.02), (s * (X - .06), Y - .02, 1.26), .045, .03, segs=5)
    m.fim(); n, v, t, cs = 12, [], [], []; corda = lambda u: Z - .60 * (1 - (2 * u - 1) ** 2)
    for i in range(n + 1):
        u = i / n; x = -X + 2 * X * u; z = corda(u); w = .10 + .30 * math.sin(math.pi * u) ** .7
        for k, (a, b) in enumerate(((-1, .16), (-.55, .02), (0, -.03), (.55, .04), (1, .20))): v.append((x, Y + a * w, z + b * (w / .4)))
    for i in range(n):
        for k in range(4): a = i * 5 + k; t += [(a, a + 5, a + 6), (a, a + 6, a + 1)]; cs += [cor('pena_ouro' if i // 2 % 2 else 'creme')] * 2 if i not in (0, n - 1) else [cor('palha_teto2')] * 2
    p = por_malha(v, t, 'creme', 'rede', 0, 180); p.cor = np.array(cs); q = p.copia(); q.t = p.t[:, ::-1]; q.v = p.v - [0, 0, .025]; q.cn = -p.cn[:, ::-1]; soltar([p, q], 'rede')
    f = G_('creme', 'franja'); [f.membro((-X + 2 * X * i / n, Y - .10 - .30 * math.sin(math.pi * i / n) ** .7, corda(i / n) + .14), (-X + 2 * X * i / n + .01, Y - .12 - .30 * math.sin(math.pi * i / n) ** .7, corda(i / n) - .02), .022, .030, segs=4) for i in range(2, n - 1)]; f.fim(); a = G_('linha', 'almofada'); a.bola(.17, (-.62, Y + .02, .74), (1.1, .9, .5), (0, 30, 0), quad=.8, irr=0); a.fim()
    c = G_('vaso2', 'caneca'); c.cone(.07, .08, .13, (.02, -.62, .12), segs=8); c.fim(bevel=.015); lampiao((1.05, -.42, 1.02), .075)
    g = G_('verde_folha', 'folhona'); [g.folha((-1.14, -.42, .1), az, .26, .11, .46, .26, n=4, dobra=.3) for az in (190, 250, 320, 100)]; g.fim()
    ponto('preguica', porta=(-.52, -.62), luz=[(.50, -.55, .95)], oficio=(0, -1.02))


def casa_onca():
    """Torre de vigia: base de casa, mirante com luneta e telhado pintado com orelhas."""
    y0, W, D = -.52, 1.72, 1.52; ym = y0 + D / 2; base(W, D, y0); paredes(W, D, 1.40, y0); zp = 1.56
    t = G_('tabua', 'mirante'); [t.caixa((.36, D + .62, .12), (-.90 + i * .36, ym - .04, zp + .04)) for i in range(6)]; t.fim(bevel=.03); m = G_('madeira', 'postes'); X, Y = .92, (ym - .04 - (D + .62) / 2 + .10, ym - .04 + (D + .62) / 2 - .10)
    for x in (-X, X):
        for y in Y: m.membro((x, y, zp), (x * .92, y * .92 + ym * .08, zp + 1.06), .070, .060, segs=6)
    for s in (-1, 1): m.membro((s * W * .42, y0 - .02, .86), (s * X, Y[0] + .06, zp - .02), .055, segs=5)
    m.fim(); r = G_('madeira2', 'guarda'); r.membro((-X, Y[0], zp + .44), (X, Y[0], zp + .44), .050, segs=6); [r.membro((x, Y[0], zp + .08), (x, Y[0], zp + .42), .035, segs=5) for x in (-.55, -.18, .18, .55)]
    for s in (-1, 1): r.membro((s * X, Y[0], zp + .44), (s * X, Y[1], zp + .44), .050, segs=6); [r.membro((s * X, y, zp + .08), (s * X, y, zp + .42), .035, segs=5) for y in (ym - .35, ym + .25)]
    r.fim(); zt = zp + 1.04
    def chapeu(g): g.bola(1, (0, ym - .04, zt), (1.12, 1.04, .86), quad=.88, irr=0); g.bola(1, (0, ym - .04, zt + .04), (1.17, 1.09, .13), quad=.80, irr=0); [g.bola(.28, (s * .76, ym + .02, zt + .66), (.95, .55, 1.10), (0, s * 30, 0), irr=0) for s in (-1, 1)]
    te = mole('chapeu', 'pelo', chapeu, 330, .05, zt); bv = arvore_bvh([te]); o = G_('pinta', 'orelha')
    for s in (-1, 1): o.bola(.16, (s * .79, ym - .12, zt + .70), (.85, .30, 1.05), (0, s * 30, 0), irr=0)
    o.fim(); rn = random.Random(3)
    for i, (x, y) in enumerate(((-.62, -.60), (-.18, -.62), (.30, -.58), (.68, -.52), (-.34, -.28), (.10, -.22), (.44, -.20), (-.72, .10), (.72, .18), (-.66, .55), (.60, .62), (.0, .62))): x, y = x, y + ym - .02; pinta(bv, x, y, .125, 'pinta', .020, n=7, nome='roseta'); pinta(bv, x + .012, y + .01, .060, 'crosta', .036, n=6, nome='miolo_roseta')
    porta(aqui(-.36, y0, .16), .60, 1.02, 'madeira', 'pelo'); degrau(-.36, -.80, .80, .38, .13); janela(aqui(.42, y0, .90), .38, .44, 'madeira2')
    # escada do lado, luneta, sino e lampiao
    e = G_('madeira2', 'escada'); a, b = V((1.24, -.56, 0)), V((1.06, -.28, zp + .30)); [e.membro(a + V((0, d, 0)), b + V((0, d, 0)), .042, segs=5) for d in (-.17, .17)]; [e.membro(a.lerp(b, k) + V((0, -.17, 0)), a.lerp(b, k) + V((0, .17, 0)), .034, segs=5) for k in (.14, .30, .46, .62, .78)]; e.fim()
    P0, d = V((-.36, Y[0] + .10, zp + .66)), V((-.34, -.86, .16)).normalized(); l, k = G_('azul_escuro', 'luneta'), G_('ouro', 'aneis'); l.membro(P0 - d * .26, P0 + d * .02, .060, .065, segs=8); l.membro(P0 + d * .02, P0 + d * .30, .085, .098, segs=8); [k.membro(P0 + d * s - d * .02, P0 + d * s + d * .02, q, segs=8) for s, q in ((-.26, .075), (.01, .098), (.29, .112))]; l.fim(); k.fim(); q = G_('madeira', 'tripe'); q.membro(P0, (P0.x, P0.y, zp + .44), .035, segs=5); q.fim()
    s = G_('ouro', 'sino'); s.torno([(0, 0), (.15, 0), (.105, .13), (.055, .22), (0, .23)], pos=(.44, Y[0] + .10, zp + .66), segs=10); s.bola(.04, (.44, Y[0] + .10, zp + .65), irr=0); tipo(s.fim(bevel=.015)); lampiao((.90, -.86, 1.28), .085)
    b = G_('pena_vinho', 'faixa'); p = V((0, ym, zt + .82)); b.membro(p, p + V((0, 0, .52)), .028, segs=5); b.caixa((.42, .035, .24), (.23, ym, zt + 1.22), (0, 8, 0), topo=(1, 1)); b.fim(bevel=.012)
    ponto('onca', porta=(-.36, -1.05), luz=[(.42, -.90, .9), (.90, -1.0, 1.28)], oficio=(.52, -1.22))


def casa_jabuti():
    """A casa e um casco de jabuti, com a estante de historias na porta."""
    yc = .18; g = G_('pedra', 'base'); g.torno([(0, 0), (1.28, 0), (1.27, .14), (1.20, .18), (0, .18)], pos=(0, yc, 0), esc=(1, .92, 1), segs=20); g.fim(bevel=0)
    mole('paredes', 'tinge', lambda g: (g.torno([(0, .14), (1.12, .14), (1.12, .95), (0, .97)], pos=(0, yc, 0), esc=(1, .92, 1), segs=30), g.caixa((.98, .62, 1.10), (-.42, -.72, .66)), g.cone(.49, .49, .62, (-.42, -.41, 1.20), (90, 0, 0), segs=20)), 300, .055)
    C, Rz = V((0, yc, .78)), 1.16; rx, ry = 1.36, 1.18; casco = mole('casco', 'casco', lambda g: (g.bola(1, C, (rx - .08, ry - .07, Rz), irr=0), g.bola(1, C + V((0, 0, .04)), (rx, ry, .20), irr=0)), 340, .06, .74); bv = arvore_bvh([casco])
    # placas: uma no alto, seis em volta e doze na beirada
    def placa_casco(az, el, r, c, n=6, g0=0.):
        d = V((math.cos(R(az)) * math.cos(R(el)) * rx, math.sin(R(az)) * math.cos(R(el)) * ry, math.sin(R(el)) * Rz)).normalized(); c0, nn, _, _ = bv.ray_cast(C + d * 4, -d); nn = nn if nn.dot(d) > 0 else -nn
        u = V((0, 0, 1)).cross(nn); u = u.normalized() if u.length > .05 else V((1, 0, 0)); w = nn.cross(u); v = []
        for k, h in ((1., .0), (.86, .055), (.45, .080)):
            for i in range(n):
                a = 2 * math.pi * (i + .5) / n + g0; p = c0 + (u * math.cos(a) + w * math.sin(a)) * r * k; q, m, _, _ = bv.ray_cast(p + nn * .8, -nn); q, m = (q, m if m.dot(nn) > 0 else -m) if q else (p, nn); v.append(q + m * h)
        v.append(c0 + nn * .085); t = [x for l in (0, 1) for i in range(n) for j in [(i + 1) % n] for x in ((l * n + i, l * n + j, (l + 1) * n + j), (l * n + i, (l + 1) * n + j, (l + 1) * n + i))] + [(2 * n + i, 2 * n + (i + 1) % n, 3 * n) for i in range(n)]
        p = por_malha([tuple(x) for x in v], t, c, 'placa_casco', 0, 60); p.cor[-3 * n:] = p.cor[-3 * n:] * 1.12; soltar([p], 'placa_casco')
    placa_casco(270, 86, .42, 'casco2')
    for i in range(6): placa_casco(270 + 60 * i + 30, 44, .42, 'casco2', g0=0)
    for i in range(12):
        if i not in (11,): placa_casco(285 + 30 * i, 14, .235, 'palha_teto2', 5)
    P = aqui(-.42, -1.03, .14); placa('madeira', arco(.84, 1.12, 6), P, .05, .07, .03, nome='moldura'); placa('verde_folha', arco(.66, 1.02, 6), P @ aqui(0, -.045, 0), .04, .065, .03, nome='porta'); q = G_('ouro', 'macaneta'); q.bola(.045, (.20, -.12, .46), M=P, irr=0); q.fim(); placa('vidro', roda(.14, 8), P @ aqui(0, -.085, .72), .02, .035, .02, nome='vidro'); degrau(-.42, -1.20, .92, .32, .11)
    # janela redonda e estante
    janela(aqui(.34, -.80, .64, 0, 0, 14), .34, .34, 'madeira2', True)
    X, Y = .92, -.98; e = G_('madeira2', 'estante'); T_ = aqui(X, Y, 0, 0, 0, 16); [e.caixa((.07, .30, 1.02), (s * .36, 0, .51), M=T_) for s in (-1, 1)]; [e.caixa((.72, .30, .06), (0, 0, z), M=T_) for z in (.08, .40, .72, 1.03)]; e.caixa((.70, .04, 1.0), (0, .13, .52), M=T_); e.fim(bevel=.02); rn = random.Random(5)
    for fila, z in enumerate((.11, .43, .75)):
        x = -.28; i = 0
        while x < .27:
            w = rn.uniform(.065, .095); h = rn.uniform(.18, .25); c = ('livro1', 'livro2', 'pena_vinho', 'livro3', 'livro4', 'creme')[(i * 5 + fila * 2) % 6]; g = G_(c, 'livro'); g.caixa((w * .92, .20, h), (x + w / 2, -.03, z + h / 2), (0, rn.choice((0, 0, 0, 7)), 0), M=T_); g.fim(bevel=.012); x += w; i += 1
    l = G_('creme', 'livro_aberto'); [l.caixa((.17, .22, .035), (.30 + s * .08, -1.24, .035), (0, s * 9, 8)) for s in (-1, 1)]; l.fim(bevel=.01); l = G_('pena_vinho', 'capa'); l.caixa((.38, .26, .02), (.30, -1.24, .01), (0, 0, 8)); l.fim(bevel=0); lampiao((T_ @ V((.16, -.02, 1.20))), .085)
    ponto('jabuti', porta=(-.42, -1.36), luz=[(.34, -1.1, .7), (.98, -1.15, 1.2)], oficio=(.30, -1.30))


def casa_lobo():
    """Tenda de andarilho: lona remendada, paus cruzados, fogueira e mochila."""
    yc = .16; n, H = 12, 2.42; rr = lambda z: 1.22 * (1 - z / (H + .30)) ** .92 + .02; g = G_('lona', 'saia'); v, t, cs = [], [], []; zs = (0, .10, .34, .40, .80, 1.25, 1.70, 2.10, H - .05)
    ab = R(28)          # meia abertura da porta
    for j, z in enumerate(zs):
        f = max(0, 1 - z / 1.50)
        for i in range(2 * n + 1):
            k = i / (2 * n); a = -math.pi / 2 + ab * f + (2 * math.pi - 2 * ab * f) * k; pr = 1 + (.035 if i % 2 == 0 else -.045) * (z < 2.0); r = rr(z) * pr; v.append((r * math.cos(a), yc + r * math.sin(a) * .95, z))
    m = 2 * n + 1
    for j in range(len(zs) - 1):
        for i in range(2 * n): a = j * m + i; t += [(a, a + 1, a + m + 1), (a, a + m + 1, a + m)]; cs += [j] * 2
    A = np.array(v); fz = np.cross(A[t[0][1]] - A[t[0][0]], A[t[0][2]] - A[t[0][0]]); t = t if fz @ (A[list(t[0])].mean(0) - [0, yc, 0]) > 0 else [x[::-1] for x in t]; cs = np.array(cs); T = np.array(t)
    faixa = np.isin(cs, (0, 1)); topo = cs >= 6; soltar([por_malha(v, T[~faixa & ~topo], 'tinge', 'lona', 0, 80)], 'lona'); soltar([por_malha(v, T[faixa], 'lona', 'barra', 0, 80)], 'barra'); soltar([por_malha(v, T[topo], 'lona', 'bico', 0, 80)], 'bico'); g.bm.free()
    # por dentro: luz quente e tapete
    d = G_('luz_quente', 'dentro'); d.torno([(0, .02), (.95, .02), (.42, 1.30), (0, 1.35)], pos=(0, yc + .06, 0), esc=(1, .90, 1), segs=12); tipo(d.fim(bevel=0), 0.); 
    # abas da porta dobradas para fora
    for s in (-1, 1):
        a0, a1 = V((s * .60, -.92, .0)), V((s * .03, -.42, 1.50)); fora = V((s * .30, -.10, 0)); q = [a0, a0.lerp(a1, .33), a0.lerp(a1, .66), a1]; w = (.9, 1., .7, .05); vv = []
        for p, k in zip(q, w): vv += [p + V((0, -.02, 0)), p + fora * k * .5 + V((0, -.10 * k, 0)), p + fora * k + V((0, -.02, 0))]
        tt = [x for i in range(3) for j in range(2) for x in ((i * 3 + j, i * 3 + j + 1, i * 3 + j + 4), (i * 3 + j, i * 3 + j + 4, i * 3 + j + 3))]; f = (vv[1] - vv[0]).cross(vv[4] - vv[0]); tt = tt if f.y < 0 else [x[::-1] for x in tt]; soltar([por_malha([tuple(x) for x in vv], tt, 'pena_ouro', 'aba', 0, 180)], 'aba')
    p = G_('meia', 'paus')
    for a in (15, 80, 150, 205, 265, 330): a_ = R(a); b0, b1 = V((.10 * math.cos(a_), yc + .10 * math.sin(a_), 2.22)), V((-.30 * math.cos(a_), yc - .30 * math.sin(a_), 2.92)); p.membro(b0, b1, .045, .035, segs=5)
    p.fim(); f = G_('pena_ouro', 'amarra'); f.torno([(.10, 2.26), (.19, 2.27), (.18, 2.42), (.10, 2.43)], pos=(0, yc, 0), segs=10); f.fim(bevel=.015)
    # remendos, com janelinha que acende
    bv = arvore_bvh([e_ob('lona')])
    def remendo(x, z, l, c, gira):
        c0, nn = bate(bv, (x, 0, z), (0, 1, 0)); M = Matrix.Translation(c0 + nn * .02) @ V((0, -1, 0)).rotation_difference(nn).to_matrix().to_4x4() @ Matrix.Rotation(R(gira), 4, 'Y'); placa(c, quadro(l, l * .86, .03), M, .012, .025, .02, nome='remendo'); return M
    M = remendo(.66, .86, .40, 'pena_azul', 8); placa('vidro', roda(.115, 8), M @ aqui(0, -.03, 0), .01, .02, .015, nome='vidro'); remendo(-.72, .72, .30, 'pena_ouro', -12); remendo(-.42, 1.36, .24, 'livro3', 10); remendo(.34, 1.55, .20, 'pena_vinho', -8)
    # fogueira com panela
    x, y = .74, -1.04; r = [uv_pedra(.085, (x + .24 * math.cos(a), y + .24 * math.sin(a), .03), i) for i, a in enumerate(np.arange(7) * 2 * math.pi / 7)]; soltar(r, 'pedras'); l = G_('madeira', 'lenha'); [l.membro((x + .16 * math.cos(a), y + .16 * math.sin(a), .05), (x - .10 * math.cos(a), y - .10 * math.sin(a), .13), .045, segs=5) for a in (.3, 1.5, 2.7)]; l.fim(); fogo((x, y, .10), .16, .34)
    # mochila e cajado com lampiao
    mole('mochila', 'viola', lambda g: (g.bola(.24, (-.92, -.98, .27), (1, .72, 1.12), quad=.8, irr=0), g.bola(.13, (-.92, -1.14, .18), (1.1, .55, .8), quad=.8, irr=0)), 130, .035); c = G_('pena_azul', 'rolo'); c.membro((-1.12, -.98, .60), (-.72, -.98, .60), .105, segs=9); c.fim(); c = G_('viola2', 'tiras'); [c.membro((-.92 + s * .13, -1.0, .70), (-.92 + s * .13, -1.13, .42), .024, segs=4) for s in (-1, 1)]; c.fim()
    c = G_('madeira2', 'cajado'); q = [V((1.22, -.62, 0)), V((1.16, -.56, .90)), V((1.14, -.56, 1.28)), V((1.02, -.60, 1.42)), V((.92, -.66, 1.34))]; [c.membro(a, b, .042, segs=6) for a, b in zip(q, q[1:])]; c.fim(); lampiao((.92, -.67, 1.12), .085, [(.92, -.66, 1.34), (.92, -.67, 1.22)])
    ponto('lobo', porta=(0, -1.10), fumaca=(.74, -1.04, .55), luz=[(0, -.90, .55), (.74, -1.10, .40)], oficio=(.18, -1.34))


def uv_pedra(r, pos, i, cor_='pedra'): return pedrinha(r, pos, cor_, i + 3, (1, 1, .85))


def fogo(p, r, h, lados_=3):
    """Labaredas de massa que acendem (alfa 0), viradas para todo lado."""
    x, y, z = p; g = G_('brasa', 'brasas'); g.bola(r * 1.0, (x, y, z - .02), (1, 1, .35), irr=.12); g.fim()
    for c, k, f in (('brasa', 1., 0), ('chama', .62, .5)):
        l = G_(c, 'labareda')
        for i in range(lados_): a = 2 * math.pi * (i + f) / lados_ - math.pi / 2; o = V((x + r * .42 * math.cos(a) * k, y + r * .42 * math.sin(a) * k, z)); l.cone(r * .52 * k, .008, h * k * (.8 + .2 * (i % 2)), o, (6 * math.sin(a) * -1, 6 * math.cos(a), 0), segs=5)
        l.cone(r * .50 * k, .008, h * k * 1.15, (x, y, z), segs=5); l.fim(bevel=0)


def casa_andaime():
    """O dia da obra: esqueleto de madeira, parede pela metade, andaime, escada e tijolos."""
    y0, W, D = -.46, 2.16, 1.60; base(W, D, y0); y1 = y0 + D; m = G_('madeira2', 'esqueleto')
    for x in (-W / 2 + .08, W / 2 - .08):
        for y in (y0 + .08, y1 - .08): m.caixa((.13, .13, 1.40), (x, y, .86))
    for y in (y0 + .08, y1 - .08): m.caixa((W + .04, .13, .13), (0, y, 1.60))
    for x in (-W / 2 + .08, W / 2 - .08): m.caixa((.13, D, .13), (x, y0 + D / 2, 1.60)); [m.membro((x, y0 + D / 2 + s * (D / 2 + .16), 1.56), (x, y0 + D / 2, 2.42), .058, segs=6) for s in (-1, 1)]
    m.membro((-W / 2 - .06, y0 + D / 2, 2.44), (W / 2 + .06, y0 + D / 2, 2.44), .062, segs=6); [m.membro((0, y0 + D / 2 + s * (D / 2 + .16), 1.56), (0, y0 + D / 2, 2.42), .055, segs=6) for s in (-1, 1)]; m.fim(bevel=.03)
    # parede subindo em degraus
    paredes(W - .10, D - .10, .3, y0 + .05, extra=lambda g: (g.caixa((.62, .30, .92), (.72, y0 + .20, .62)), g.caixa((.62, .30, .60), (.40, y0 + .20, .46)), g.caixa((.30, D - .12, .74), (W / 2 - .20, y0 + D / 2, .52)), g.caixa((W - .12, .30, 1.02), (0, y1 - .20, .66)), g.caixa((.30, .60, .50), (-W / 2 + .20, y1 - .4, .42))), alvo=300)
    # andaime na frente
    a = G_('madeira', 'andaime')
    for x in (-1.22, -.16): [a.membro((x, y, 0), (x, y, 1.42), .042, segs=6) for y in (-.72, -1.18)]; a.membro((x, -.66, .98), (x, -1.24, .98), .038, segs=5)
    a.membro((-1.22, -1.18, .10), (-.16, -1.18, .90), .030, segs=5); a.fim(); t = G_('tabua', 'tabuas'); [t.caixa((1.30, .17, .06), (-.69, -.78 - i * .175, 1.045), (0, 0, (-1, 1.5, -.5)[i])) for i in range(3)]; t.fim(bevel=.02)
    b = G_('metal', 'balde'); b.torno([(0, 0), (.09, 0), (.12, .19), (.09, .195), (0, .15)], pos=(-.98, -.92, 1.08), segs=9); b.fim(bevel=.01); b = G_('barro_novo', 'massa'); b.bola(.095, (-.98, -.92, 1.24), (1, 1, .5), irr=.05); b.fim()
    e = G_('madeira2', 'escada'); a_, b_ = V((.06, -1.30, 0)), V((.06, -.74, 1.70)); [e.membro(a_ + V((s * .17, 0, 0)), b_ + V((s * .15, 0, 0)), .040, segs=5) for s in (-1, 1)]; [e.membro(a_.lerp(b_, k) + V((-.16, 0, 0)), a_.lerp(b_, k) + V((.16, 0, 0)), .032, segs=5) for k in (.14, .30, .46, .62, .78)]; e.fim()
    ti = G_('tijolo', 'tijolos')
    for k, (x, y, z, g) in enumerate(((.70, -1.04, .06, 0), (.98, -1.02, .06, 3), (.70, -.88, .06, 2), (.98, -.86, .06, 0), (.84, -1.03, .18, 0), (.84, -.88, .18, -3), (.86, -.96, .30, 12), (1.22, -1.22, .06, 40))): ti.caixa((.26, .14, .115), (x, y, z), (0, 0, g))
    ti.fim(bevel=.025); s = G_('juta', 'saco'); s.bola(.20, (.42, -1.18, .16), (1.1, .85, .8), quad=.85, irr=.04); s.fim()
    M = aqui(.55, -.62, 1.30, -6, 5); placa('tabua', quadro(.62, .34, .05), M, .025, .04, .02, nome='placa_obra'); pl = G_('azul', 'casinha'); pl.caixa((.18, .02, .12), (0, -.045, -.05), M=M); pl.caixa((.26, .025, .11), (0, -.045, .065), topo=(.05, 1), M=M); pl.fim(bevel=.008)
    ponto('andaime', porta=(0, -1.0), oficio=(.40, -1.36), luz=[])


# ------------------------------------------------------------------ praca
def prato(x, y, z, r=.13): g = G_('branco', 'pratos'); g.torno([(0, 0), (r * .6, 0), (r, .028), (r * .92, .036), (r * .55, .014), (0, .014)], pos=(x, y, z), segs=10); g.fim(bevel=0)


def mesa_vila():
    """Mesa comprida com toalha, dois bancos e seis pratos esperando comida."""
    m = G_('madeira', 'pes'); [m.membro((s * .66, t * .24, 0), (s * .60, t * .20, .60), .062, segs=6) for s in (-1, 1) for t in (-1, 1)]; m.membro((-.62, 0, .24), (.62, 0, .24), .045, segs=5); m.fim(); t = G_('tabua', 'tampo'); [t.caixa((1.84, .27, .085), (0, -.28 + i * .28, .645), (0, 0, (-.6, .4, -.3)[i])) for i in range(3)]; t.fim(bevel=.03)
    # toalha: caminho xadrez que cai nas pontas
    c = G_('toalha', 'toalha'); c.caixa((1.30, .50, .03), (0, 0, .70)); c.fim(bevel=.01); a = G_('toalha2', 'listras'); [a.caixa((.10, .505, .032), (x, 0, .703)) for x in (-.54, .54)]; [a.caixa((1.29, .055, .031), (0, y, .704)) for y in (-.17, .17)]; a.fim(bevel=0)
    pr = [(x, y) for y in (-.30, .30) for x in (-.55, 0, .55)]; [prato(x, y, .722) for x, y in pr]
    v = G_('vaso2', 'jarro'); v.torno([(0, 0), (.075, 0), (.10, .09), (.06, .16), (.075, .20), (0, .19)], pos=(0, 0, .715), segs=9); v.fim(bevel=.01); f = G_('verde_folha', 'folhas'); [f.bola(.06, (.05 * math.cos(q), .05 * math.sin(q), .93), (1.2, .8, .6), irr=0) for q in (0, 2, 4)]; f.fim(); [flor((x, y, z), .085, c_, Euler((R(28), R(x * 200), 0)).to_matrix().to_4x4()) for x, y, z, c_ in ((-.07, -.02, .99, 'flor'), (.075, -.03, .98, 'amarelo'), (0, .04, 1.05, 'branco'))]
    for s in (-1, 1):
        b = G_('tabua', 'banco'); b.caixa((1.62, .25, .075), (0, s * .76, .335), (0, 0, s * .6)); b.fim(bevel=.03); p = G_('madeira', 'pes_banco'); [p.caixa((.09, .20, .30), (x, s * .76, .15), topo=(1, .8)) for x in (-.60, .60)]; p.fim(bevel=.02)
    ponto('mesa', pratos=[(x, y, .745) for x, y in pr], lugares=[(x, s * .95) for s in (-1, 1) for x in (-.5, 0, .5)])


def coracao_placa(M, r, cor_, nome='coracao'):
    q = [(0, -1.0), (.55, -.42), (.92, .12), (.80, .62), (.42, .74), (.10, .55), (0, .36)]; c = q + [(-x, z) for x, z in reversed(q[1:-1])]; placa(cor_, [(x * r, z * r) for x, z in c], M, .025, .06, .04, nome=nome)


def banca_vila():
    """Carrinho de feira com toldo de lobos e um coracao: aqui os vizinhos deixam o que fizeram."""
    r = G_('madeira', 'rodas'); e = G_('ouro', 'cubos')
    for s in (-1, 1): r.torno([(0, -.045), (.30, -.045), (.33, 0), (.30, .045), (0, .045)], segs=14, M=aqui(s * .80, .10, .33, 0, 90, 0)); e.cone(.065, .055, .07, (0, 0, 0), segs=8, M=aqui(s * .84, .10, .33, 0, s * 90, 0))
    r.membro((-.62, -.60, 0), (-.62, -.60, .40), .05, segs=6); r.membro((.62, -.60, 0), (.62, -.60, .40), .05, segs=6); r.fim(bevel=.02); e.fim(bevel=.01); c = G_('tabua2', 'corpo'); c.caixa((1.46, 1.04, .30), (0, -.10, .48)); c.fim(bevel=.04); f = G_('linha', 'faixa'); f.caixa((1.50, .04, .10), (0, -.625, .52)); f.fim(bevel=.015)
    # dois degraus de mostrar
    t = G_('tabua', 'prateleiras'); t.caixa((1.62, .52, .07), (0, -.40, .66)); t.caixa((1.50, .40, .07), (0, .06, .92)); t.caixa((1.50, .05, .24), (0, -.12, .78)); t.caixa((1.46, .06, .78), (0, .30, 1.10)); t.fim(bevel=.025); p = G_('madeira', 'postes'); [p.membro((s * .74, y, .60), (s * .74, y, z), .042, segs=6) for s in (-1, 1) for y, z in ((.32, 1.78), (-.46, 1.52))]; p.fim()
    listrado('toldo', ('linha', 'creme'), -.92, .92, [(.52, 1.64), (.50, 1.74), (.28, 1.86), (.10, 1.86), (-.30, 1.70), (-.64, 1.56), (-.68, 1.47)], 6, 3, .09); M = aqui(0, -.44, 1.86, -30); placa('madeira2', roda(.25, 12), M, .03, .05, .04, nome='disco'); coracao_placa(M @ aqui(0, -.05, -.005), .165, 'pena_vinho')
    ce = G_('saco2', 'cestinho'); ce.torno([(0, 0), (.13, 0), (.165, .13), (.135, .14), (.11, .05), (0, .05)], pos=(-.56, -.44, .695), segs=9); ce.fim(bevel=.01); lampiao((.80, -.50, 1.30), .075)
    ponto('banca', lugares=[(x, -.44, .70) for x in (-.20, .16, .52)] + [(x, .06, .96) for x in (-.52, -.17, .18, .53)], cesto=(-.56, -.44, .75))


def portao():
    """Onde chega quem quer morar: dois troncos, um arco torto florido e a placa com uma casinha."""
    p = G_('pedra', 'pes'); [p.cone(.34, .28, .24, (s * 1.22, 0, 0), segs=10) for s in (-1, 1)]; p.fim(bevel=.05); t = G_('madeira', 'troncos'); [t.membro((s * 1.22, 0, .1), (s * 1.18, 0, 2.05), .15, .12, segs=9) for s in (-1, 1)]; q = [V((-1.42, 0, 2.02)), V((-.75, 0, 2.30)), V((0, 0, 2.38)), V((.75, 0, 2.30)), V((1.42, 0, 2.02))]; [t.membro(a, b, .13, segs=9) for a, b in zip(q, q[1:])]; t.fim()
    c = G_('juta', 'cordas'); [c.membro((x, -.02, 2.28), (x, -.05, 1.94), .025, segs=4) for x in (-.42, .42)]; c.fim(); M = aqui(0, -.06, 1.70, -6, 1.5); placa('tabua', quadro(1.24, .54, .10), M, .045, .07, .035, nome='placa'); pl = G_('azul', 'casinha'); pl.caixa((.22, .04, .16), (-.36, -.075, -.06), M=M); pl.caixa((.34, .045, .15), (-.36, -.075, .095), topo=(.05, 1), M=M); pl.fim(bevel=.01); coracao_placa(M @ aqui(.36, -.06, .0), .155, 'pena_vinho')
    d = G_('creme', 'tracos'); [d.caixa((.20, .03, .05), (0, -.075, z), M=M) for z in (.09, -.03, -.15)]; d.fim(bevel=.01)
    # trepadeira
    rn = random.Random(8); pts = [(-1.24, .5), (-1.10, .9), (-1.30, 1.3), (-1.12, 1.7), (-1.30, 2.05), (-.95, 2.24), (-.55, 2.36), (-.15, 2.42), (.30, 2.42), (.72, 2.34), (1.10, 2.18), (1.34, 2.0), (1.14, 1.6), (1.30, 1.2)]
    bolinhas('verde_folha', [((x, -.10, z), rn.uniform(.13, .18), (1.2, .75, .85), rn.uniform(-20, 20)) for x, z in pts], 'folhas'); T_ = Euler((R(62), 0, 0)).to_matrix().to_4x4(); [flor((x, -.23, z + .02), .12, ('flor', 'branco', 'amarelo')[i % 3], T_) for i, (x, z) in enumerate(pts[1::2])]
    for s in (-1, 1): lampiao((s * 1.46, -.14, 1.50), .10, [(s * 1.20, 0, 1.78), (s * 1.44, -.14, 1.80), (s * 1.46, -.14, 1.62)])
    ponto('portao', espera=(.55, -.70), luz=[(-1.46, -.25, 1.5), (1.46, -.25, 1.5)])


# ------------------------------------------------------------------ festas: um anel de 6 x 6 m com o meio livre
def cordao(a, b, barriga, n, faz, cor_='juta', r=.018):
    """Corda com barriga entre dois pontos; faz(i, ponto, direcao) pendura coisas nela."""
    a, b = V(a), V(b); P = [a.lerp(b, i / n) - V((0, 0, barriga * 4 * (i / n) * (1 - i / n))) for i in range(n + 1)]; tubo(P, r, cor_)
    for i in range(n): faz(i, (P[i] + P[i + 1]) / 2, (P[i + 1] - P[i]).normalized())


def dupla(v, t, cor_, nome='bandeira', alfa=None):
    """Folha fina que se ve dos dois lados."""
    p = por_malha([tuple(x) for x in v], t, cor_, nome, 0, 180, alfa=alfa); q = por_malha([tuple(x) for x in v], [x[::-1] for x in t], cor_, nome, 1, 180, alfa=alfa); soltar([p, q], nome)


def bandeirinha(p, d, l, h, cor_):
    """Bandeirinha de sao joao: retangulo com o corte em V."""
    x = V((d.x, d.y, 0)).normalized() * l / 2; z = V((0, 0, -h)); o = V((d.y, -d.x, 0)) * .02; v = [p - x, p + x, p + x + z + o, p + z * .68 + o, p - x + z + o]; dupla(v, [(0, 3, 1), (1, 3, 2), (0, 4, 3)], cor_)


def mourao(x, y, h, cor_='madeira', r=.06): tubo([(x, y, 0), (x, y, h)], [r, r * .85], cor_, 7, 'mourao', True)


def tocha(x, y, h=1.15):
    tubo([(x, y, 0), (x, y, h)], [.045, .055], 'madeira', 5, 'tocha'); tubo([(x, y, h - .02), (x, y, h + .14)], [.065, .125], 'saco2', 6, 'copo'); tubo([(x, y, h + .11), (x, y, h + .20), (x + .01, y, h + .32), (x + .04, y, h + .46)], [.09, .115, .07, .008], 'brasa', 5, 'chama')


def coqueirinho(x, y, h, inclina=.18):
    q = [V((x + inclina * k * k, y, h * k)) for k in (0, .32, .34, .65, .67, 1)]; tubo(q, [.12, .085, .105, .075, .092, .065], 'coco', 7, 'tronco'); f = G_('folha_coco', 'palmas'); [f.folha(q[-1] + V((0, 0, .02)), az, .82, .18, .34, .72, n=3, dobra=.35) for az in range(18, 378, 72)]; f.fim(); bolinhas('viola2', [(q[-1] + V((.10 * math.cos(a), .10 * math.sin(a), -.07)), .09) for a in (-2.4, -1.2, .2)], 'cocos')


def fogueirao(x, y, r=.30, junina=False):
    if not junina: soltar([uv_pedra(.115, (x + r * 1.35 * math.cos(a), y + r * 1.35 * math.sin(a), .04), i) for i, a in enumerate(np.arange(7) * 2 * math.pi / 7)], 'pedras')
    pau = lambda a, b: tubo([a, b], .062, 'madeira', 6, 'lenha', True)
    if junina:
        for k in range(4): z = .06 + k * .11; [pau((x + s * r * .72, y - r, z), (x + s * r * .72, y + r, z)) if k % 2 == 0 else pau((x - r, y + s * r * .72, z), (x + r, y + s * r * .72, z)) for s in (-1, 1)]
    else: [pau((x + r * .85 * math.cos(a), y + r * .85 * math.sin(a), .05), (x - r * .2 * math.cos(a), y - r * .2 * math.sin(a), .30)) for a in np.arange(5) * 2 * math.pi / 5]
    fogo((x, y, .16 if not junina else .30), r * .62, .62 if not junina else .72, 4)


def melancia(x, y, r, inteira=True, g=0):
    if inteira: gira([(0, -1.25 * r), (.62 * r, -1.0 * r), (.96 * r, -.38 * r), (.96 * r, .38 * r), (.62 * r, 1.0 * r), (0, 1.25 * r)], 'verde_folha', aqui(x, y, r * .86, 0, 90, g), 8, 'melancia', 180, 'livro3')
    else:
        n = 6; M = aqui(x, y, .02, 0, 0, g) @ aqui(0, 0, 0, -24); a = [math.pi * i / n for i in range(n + 1)]
        placa('verde_folha', [(r * math.cos(q), -r * math.sin(q) + r) for q in reversed(a)], M, .05, .055, .01, nome='casca'); placa('branco', [(r * .90 * math.cos(q), -r * .90 * math.sin(q) + r) for q in reversed(a)], M, .058, .062, .01, nome='polpa'); placa('melancia', [(r * .82 * math.cos(q), -r * .82 * math.sin(q) + r + .004) for q in reversed(a)], M, .064, .070, .01, nome='polpa')


def e_ult(nome): return sorted((o for o in B.COL.objects if o.name.startswith(nome)), key=lambda o: o.name)[-1]


def festa_flores():
    """Arco florido atras, guirlandas dos lados e canteiros nos cantos."""
    CF = ('flor', 'branco', 'amarelo', 'pena_vinho', 'uva'); up = Euler((R(48), 0, 0)).to_matrix().to_4x4()
    q = [V((1.25 * math.cos(k), 2.62, .15 + 1.95 * math.sin(k) ** .8 if math.sin(k) > .01 else 0)) for k in np.linspace(math.pi, 0, 9)]; tubo(q, .055, 'madeira', 6, 'arco'); bolinhas('verde_folha', [(p.lerp(r, k) + V((0, -.04, 0)), .185, (1.15, .8, .9)) for p, r in zip(q, q[1:]) for k in (.1, .6)], 'folhas')
    [flor(p.lerp(r, .5) + V((0, -.20, .03)), .185, CF[i % 5], up) for i, (p, r) in enumerate(zip(q, q[1:]))]
    for s in (-1, 1):
        P = [(s * 2.80, 2.35, 1.45), (s * 2.86, .35, 1.45), (s * 2.80, -1.70, 1.25)]; [mourao(x, y, z + .10, r=.05) for x, y, z in P]
        for k, (u, v) in enumerate(zip(P, P[1:])): cordao(u, v, .34, 4, lambda i, p, d: florzinha(p + V((-s * .02, -.05, .03)), .17, CF[(i + k * 2) % 5], up), 'verde_folha', .036)
        for x, y, r, c1, c2 in ((s * 2.45, 2.55, .20, 'flor', 'branco'), (s * 2.52, -2.30, .22, 'amarelo', 'pena_vinho')): vaso(x, y, r, 'vaso2', [(-.6, 0, .12, c1), (.6, -.1, .10, c2), (0, .4, .26, c1)])
    rn = random.Random(6); ps = []
    for i in range(16):
        a_ = rn.uniform(0, 6.28); r = rn.uniform(2.05, 2.75); c = V((r * math.cos(a_), max(-2.75, r * math.sin(a_)), .02)); ps.append(por_malha([tuple(c + V((.075 * math.cos(b + i), .05 * math.sin(b + i), 0))) for b in np.arange(5) * 2 * math.pi / 5] + [tuple(c + V((0, 0, .02)))], [(k, (k + 1) % 5, 5) for k in range(5)], ('flor', 'pena_vinho', 'branco')[i % 3], 'petalas', i, alfa=1.))
    soltar(ps, 'petalas')


def festa_luau():
    """Fogueira, tochas, coqueirinhos, melancia e luzes de cor."""
    coqueirinho(-2.45, 2.30, 2.15, .30); coqueirinho(2.42, 2.38, 1.80, -.28); [tocha(x, y) for x, y in ((-2.75, .55), (2.75, .55), (-1.10, 2.72), (1.10, 2.72), (-2.86, -1.62))]; fogueirao(2.28, -2.12, .34)
    melancia(-2.30, -2.42, .26, True, 20); melancia(-2.78, -2.30, .20, True, -30); melancia(-2.02, -2.72, .22, False, -14)
    [gira([(.17, 0), (.18, .26), (.15, .29), (0, .29)], 'tabua2', aqui(*p), 9, 'banquinho', 40) for p in ((1.38, -2.66, 0), (2.80, -1.18, 0))]; e = G_('listra', 'canga'); e.caixa((.62, .98, .025), (-2.46, -.66, .012), (0, 0, 8)); e.fim(bevel=.01); e = G_('toalha', 'listras'); [e.caixa((.625, .10, .028), (-2.46 - y * .14, -.66 + y, .014), (0, 0, 8)) for y in (-.28, 0, .28)]; e.fim(bevel=0)
    T_ = aqui(2.62, 1.70, .02, -14, 10, -20); placa('viola', [(.0, 0), (.20, .06), (.25, .22), (.15, .38), (.185, .54), (.08, .66), (-.08, .66), (-.185, .54), (-.15, .38), (-.25, .22), (-.20, .06)], T_, .06, .09, .03, nome='viola'); placa('carvao', roda(.07, 7), T_ @ aqui(0, -.075, .43), .01, .02, .01, nome='boca'); tubo([T_ @ V((0, -.06, .60)), T_ @ V((0, -.04, 1.10)), T_ @ V((0, -.04, 1.12)), T_ @ V((0, -.03, 1.26))], [.045, .04, .075, .06], 'viola2', 4, 'braco', True)
    # lanternas de papel entre os coqueiros
    C_ = ('tinta1', 'tinta3', 'tinta2', 'tinta4'); cordao((-2.18, 2.30, 1.98), (2.18, 2.38, 1.66), .30, 5, lambda i, p, d: papel(p + V((0, 0, -.14)), .13, C_[i % 4]))


def papel(p, r, c): g = G_(c, 'lanterna'); g.bola(r, p, (1, 1, 1.12), irr=0); tipo(g.fim(), 0.); tubo([p + V((0, 0, r * .95)), p + V((0, 0, r * 1.35))], r * .4, 'madeira', 5, 'tampinha', True)


def barril(x, y, r, h, cor_='tabua2', deitado=None, uvas=False):
    M = Matrix.Translation((x, y, 0)) if deitado is None else aqui(x, y, r * 1.05, 90, 0, deitado) @ Matrix.Translation((0, 0, -h / 2)); borda = [(r * .84, h), (r * .45, h * .93)] if uvas else [(r * .84, h), (r * .72, h * .99), (0, h * .92)]; gira([(r * .84, 0), (r, h * .30), (r, h * .70)] + borda, cor_, M, 12, 'barril')
    [gira([(q + .012 - c, z - .04), (q + .012 + c, z + .04)], 'metal2', M, 12, 'aros') for q, z, c in ((r * .94, h * .19, .018), (r * .94, h * .81, -.018))]
    if uvas:
        bolinhas('uva', [((x + r * .42 * math.cos(q), y + r * .42 * math.sin(q), h * .96), .095) for q in np.arange(5) * 1.256] + [((x, y, h * 1.05), .11)], 'uvas'); bolinhas('verde_folha', [((x + .08, y - .10, h * 1.15), .10, (1.3, .9, .35))], 'folha_uva')


def abobora(x, y, k, g=0):
    n, m = 3, 18; perf = [(0, .04), (.30, .03), (.385, .17), (.31, .345), (.14, .41), (0, .37)]; v = [(x, y, 0)]; t = []
    for r, z in perf[1:-1]:
        for i in range(m): a = 2 * math.pi * i / m + g; f = k * r * (.86 if i % n == 0 else 1.03); v.append((x + f * math.cos(a), y + f * math.sin(a), z * k))
    v.append((x, y, perf[-1][1] * k)); q = len(perf) - 2; u = len(v) - 1
    for i in range(m):
        j = (i + 1) % m; t += [(u, 1 + (q - 1) * m + i, 1 + (q - 1) * m + j)]
        for a in range(q - 1): b, c = 1 + a * m, 1 + (a + 1) * m; t += [(b + i, b + j, c + j), (b + i, c + j, c + i)]
    soltar([por_malha(v, t, 'laranja', 'abobora')], 'abobora'); tubo([(x, y, .34 * k), (x + .05 * k, y - .02, .54 * k)], [.06 * k, .042 * k], 'madeira', 5, 'cabinho', True)


def feixe(x, y, h=.95, r=.17):
    """Feixe de trigo amarrado."""
    t = G_('palha_teto', 'feixe'); t.torno([(0, 0), (r * 1.15, 0), (r * .62, h * .48), (r * 1.25, h * .86), (0, h * .92)], pos=(x, y, 0), segs=9); t.fim(bevel=0); espigas('ipe', [((x + r * k * math.cos(a), y + r * k * math.sin(a), h * .74), (x + r * k * 1.7 * math.cos(a), y + r * k * 1.7 * math.sin(a), h * z)) for k, z, l in ((.95, 1.10, 7), (.4, 1.2, 3)) for a in np.arange(l) * 2 * math.pi / l], .062); f = G_('pena_vinho', 'laco'); f.torno([(r * .76, h * .42), (r * .80, h * .53)], pos=(x, y, 0), segs=9); f.fim(bevel=0)


def fardo(x, y, g=0, z=0): b = G_('palha_teto', 'fardo'); b.caixa((.74, .46, .40), (x, y, z + .20), (0, 0, g)); b.fim(bevel=.07); a = G_('madeira', 'cordas'); M = aqui(x, y, z, 0, 0, g); [a.caixa((.045, .475, .415), (d, 0, .20), M=M) for d in (-.19, .19)]; a.fim(bevel=0)


def festa_colheita():
    """Toneis de uva, abobora, trigo e fardos: o melhor do ano em volta da mesa."""
    barril(-2.38, 2.36, .40, .80, uvas=True); barril(-1.52, 2.62, .30, .58, uvas=True); barril(2.50, 2.42, .34, .82, deitado=70); fardo(1.55, 2.62, 4); fardo(-2.62, .72, 86); fardo(2.66, .60, 94)
    for x, y, k, g in ((-2.40, -2.20, 1.25, 0), (-1.82, -2.56, .85, 1), (-2.78, -1.62, .70, 2), (2.72, 1.28, .80, .5)): abobora(x, y, k, g)
    [feixe(*p) for p in ((2.35, -2.30, 1.05, .20), (2.78, -1.75, .85, .17), (-2.70, 1.52, .95, .18))]
    c = G_('tabua', 'caixote'); c.caixa((.62, .44, .24), (1.72, -2.62, .12), (0, 0, -8), topo=(1.08, 1.08)); c.fim(bevel=.03); espigas('amarelo', [((1.54 + i * .12, -2.78, .22), (1.52 + i * .13, -2.44, .38)) for i in range(4)], .07, 'milhos', 6); bolinhas('melancia', [((1.58 + i * .14, -2.80, .28), .085) for i in range(3)], 'tomates')


def balao(x, y, z, r=.36):
    """Balao de sao joao: gomos coloridos e um fogo quieto dentro."""
    perf = [(.10, -.95), (.62, -.42), (1.0, .18), (.62, .72), (0, .98)]; n = 8; ps = []
    for q, c in enumerate(('balao1', 'balao2')):
        v, t = [], []
        for i in range(q, n, 2):
            k = len(v); v += [(x + r * a * math.cos(2 * math.pi * (i + d) / n), y + r * a * math.sin(2 * math.pi * (i + d) / n), z + r * h) for a, h in perf for d in (0, 1)]
            for j in range(len(perf) - 1): a = k + j * 2; t += [(a, a + 1, a + 3), (a, a + 3, a + 2)]
        ps.append(por_malha(v, t, c, 'balao', q, 30))
    soltar(ps, 'balao'); f = G_('luz_quente', 'fogo'); f.bola(r * .16, (x, y, z - r * 1.02), irr=0); f.fim()


def festa_junina():
    """Bandeirinha de ponta a ponta, balao, fogueira em gaiola e o mastro."""
    H, Q = 2.25, 2.80; C_ = ('tinta3', 'tinta4', 'tinta2', 'tinta5', 'tinta1'); [mourao(s * Q, y, H if y > 0 else H - .35, r=.065) for s in (-1, 1) for y in (2.55, -1.55)]
    cordao((-Q, 2.55, H - .04), (Q, 2.55, H - .04), .42, 13, lambda i, p, d: bandeirinha(p, d, .27, .34, C_[i % 5])); [cordao((s * Q, 2.55, H - .04), (s * Q, -1.55, H - .39), .30, 9, lambda i, p, d: bandeirinha(p, V((1, -s * .5, 0)), .27, .30, C_[(i + 2) % 5])) for s in (-1, 1)]
    # mastro com fita em espiral e a bandeira do santo
    x, y = -1.55, 2.72; tubo([(x, y, 0), (x, y, 3.05)], [.07, .058], 'creme', 8, 'mastro', True); q = [(x + .078 * math.cos(a), y + .078 * math.sin(a), .1 + a * .098) for a in np.arange(0, 29, 1.05)]; tubo(q, .024, 'tinta3', 3, 'fita'); M = aqui(x + .30, y - .03, 2.72); placa('tinta2', quadro(.52, .42, .04), M, .012, .025, .02, nome='bandeira'); placa('tinta4', [(.13 * math.cos(a) * (1 if k % 2 else .5), .13 * math.sin(a) * (1 if k % 2 else .5)) for k, a in enumerate(np.arange(10) * math.pi / 5 + math.pi / 2)], M @ aqui(0, -.03, 0), .008, .014, .01, nome='estrela')
    balao(1.55, 2.60, 1.38, .40); mourao(1.55, 2.78, 1.95, r=.045); tubo([(1.55, 2.78, 1.93), (1.55, 2.60, 1.74)], .02, 'juta', 4, 'gancho'); fogueirao(2.32, -2.36, .36, True); fardo(-2.44, -2.42, 18); fardo(-2.70, .10, 88); fardo(2.72, .30, 92)
    # tabuleiro de comida de festa no fardo: milho e bolo
    espigas('amarelo', [((-2.66 + i * .14, -2.56, .44), (-2.62 + i * .14, -2.20, .46)) for i in range(3)], .065, 'milhos', 6); bolinhas('viola2', [((-2.18 + dx, -2.40 + dy, .44), .065, (.8, 1.2, .8)) for dx, dy in ((0, 0), (.09, .06), (.02, .11))], 'pinhao')


# ------------------------------------------------------------------ o quarto
def quarto():
    """Quarto de 8 x 6 m visto pela camera do jogo: piso de tabua, tres paredes, porta e janela no fundo. A frente fica aberta."""
    X, Y, H, E = 4., 3., 2.05, .22; rn = random.Random(12); ps = []
    n = 12; l = 2 * Y / n          # 12 tabuas ao longo de X, cada fila com a emenda num lugar
    for i in range(n):
        y0 = -Y + i * l; cortes = sorted((-X, X, rn.uniform(-2.6, -.6), rn.uniform(.8, 2.8)))
        for k, (a, b) in enumerate(zip(cortes, cortes[1:])):
            f, z = .018, rn.uniform(.006, .018); v = [(a, y0, -.015), (b, y0, -.015), (b, y0 + l, -.015), (a, y0 + l, -.015), (a + f, y0 + f, z), (b - f, y0 + f, z), (b - f, y0 + l - f, z), (a + f, y0 + l - f, z)]
            nx = max(1, round((b - a) / 1.0)); m = [(a + f + (b - a - 2 * f) * j / nx, y0 + q, z) for j in range(nx + 1) for q in (f, l - f)]; o = len(v); v += m
            t = [(0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7)] + [q for j in range(nx) for a_ in [o + j * 2] for q in ((a_, a_ + 2, a_ + 3), (a_, a_ + 3, a_ + 1))]; p = por_malha(v, t, 'tabua_piso' if rn.random() < .6 else 'tabua_piso2', 'piso', len(ps), 40); p.cor *= rn.uniform(.94, 1.06); ps.append(p)
    soltar(ps, 'piso')
    # paredes: a cor e trocavel; rodape e barra de cima em madeira
    mole('fundo', 'tinge', lambda g: g.caixa((2 * X + 2 * E, E, H + .1), (0, Y + E / 2, H / 2 - .05)), 170, .08); [mole('lado', 'tinge', lambda g: g.caixa((E, 2 * Y + .10, H + .1), (s * (X + E / 2), -.05, H / 2 - .05)), 120, .08) for s in (-1, 1)]
    r = G_('rodape', 'rodape'); [r.caixa((w, .06, .17), (x, Y - .03, .085)) for x, w in ((-1.0, 6.02), (3.50, 1.02))]; [r.caixa((.06, 2 * Y - .06, .17), (s * (X - .03), 0, .085)) for s in (-1, 1)]; r.fim(bevel=.02); t = G_('tabua2', 'viga'); t.caixa((2 * X + 2 * E + .08, E + .10, .11), (0, Y + E / 2, H)); [t.caixa((E + .10, 2 * Y + .06, .11), (s * (X + E / 2), -.08, H)) for s in (-1, 1)]; t.fim(bevel=.035)
    # beirada da frente: o corte do piso
    b = G_('tabua2', 'beirada'); b.caixa((2 * X + 2 * E + .04, .16, .22), (0, -Y - .08, -.09)); b.fim(bevel=.04)
    porta(aqui(2.5, Y - .02, .0), .84, 1.52, 'madeira2', 'madeira', True); cp = G_('listra', 'capacho'); cp.caixa((.80, .42, .03), (2.5, Y - .34, .015)); cp.fim(bevel=.01)
    janela(aqui(-2.0, Y - .02, 1.22), 1.30, .80, 'madeira2'); c = G_('pena_ouro', 'cortina')
    for s in (-1, 1): c.torno([(0, .0), (.17, .0), (.13, .40), (.20, .92), (0, .92)], pos=(-2.0 + s * .80, Y - .10, .82), esc=(1, .55, 1), segs=10)
    c.fim(bevel=.02); v = G_('madeira', 'varao'); v.membro((-3.02, Y - .10, 1.76), (-.98, Y - .10, 1.76), .032, segs=6); [v.bola(.055, (x, Y - .10, 1.76), irr=0) for x in (-3.04, -.96)]; v.fim(); bolinhas('verde_folha', [((-1.62 + a, Y - .18, 1.0 + b), .085, (1, .8, 1.1)) for a, b in ((-.08, 0), (.08, .01), (0, .10))], 'planta'); vz = G_('vaso2', 'vasinho'); vz.cone(.07, .09, .14, (-1.62, Y - .14, .80), segs=8); vz.fim(bevel=.01)
    ponto('quarto', porta=(2.5, 2.4), janela=(-2.0, 2.9, 1.2)); PONTOS['quarto'].update(coluna_porta=[6], colunas_janela=[1, 2])


# ------------------------------------------------------------------ gerar
LIMITE_CASA = 2800
CASAS = {'Casa_' + n: (globals()['casa_' + n], LIMITE_CASA, dict(minimo=5, aresta=1.2, torto=.012, variar=.04), .8) for n in ('capivara', 'tatu', 'angola', 'tamandua', 'quati', 'arara', 'tucano', 'sapo', 'preguica', 'onca', 'jabuti', 'lobo', 'andaime')}
# cor da parede enquanto a pessoa nao pintar: indice nenhum, so sugestao para o jogo (casas.json)
PAREDE = dict(capivara='#F7DDB0', tatu='#C9CDD2', angola='#FFF1C9', tamandua='#FFE3E6', quati='#FFF0D2', arara='#FFE9A8', tucano='#FFFDF6', sapo='#D9F0C2', preguica='#F3DDB4', onca='#F6E2B8', jabuti='#F0E2BC', lobo='#F2C79A', andaime='#F4D9B4')
DENSIDADES = (18, 16, 14, 12, 11, 10, 9, 8, 7, 6, 5)


def gerar_glb(arquivo, pecas, so=None, saida=None, cores=None, ajuste=None):
    """Modela cada peca na maior densidade que cabe no limite e escreve o .glb. pecas = {nome: (funcao, limite, ajustes, alcance da sombra[, 'solta'])}."""
    comecar(); B.E.cores.update(cores or CORES); g = glb.Glb(); tab = {}; t0 = time.time()
    for n, (fn, lim, aj, alc, *modo) in pecas.items():
        if so and not any(fnmatch.fnmatch(n, x) for x in so): continue
        rn = random.Random(sum(map(ord, n))); solta = 'solta' in modo
        def faz():
            limpar(); ps = [uv_cubo(p, rn) for p in modelar(fn)[0]]; ps = cortar_escondidos(ps, ceu=not solta); return ps if solta else aparar_chao(ps)
        ps, d = caber(faz, lim, DENSIDADES, **aj); m = fechar(ps, alc, chao=not solta); ajuste and ajuste(n, m)
        g.no(n, mesh=g.malha(n, m)); tab[n] = contar(ps); v = m['pos']; print(f'{n}: {tab[n]}/{lim} (densidade {d}, x {v[:, 0].min():.2f}..{v[:, 0].max():.2f}, y {v[:, 1].min():.2f}..{v[:, 1].max():.2f}, z ..{v[:, 2].max():.2f}, {time.time() - t0:.0f}s)', flush=True)
    arq = os.path.join(saida or SAIDA, arquivo + '.glb'); g.salvar(arq + '.tmp'); os.replace(arq + '.tmp', arq); print(arquivo + '.glb', round(os.path.getsize(arq) / 1024), 'KB,', sum(tab.values()), 'triangulos'); return tab


def principal(a):
    import casas_familia as F; CASAS.update(F.CASAS); PAREDE.update(F.PAREDE)      # so aqui: ela usa as ferramentas deste arquivo
    val = lambda n: a[a.index(n) + 1] if n in a else None; so = val('--so'); so = so and so.split(','); saida = val('--saida'); quais = [x for x in a if x in ARQUIVOS] or list(ARQUIVOS)
    for q in quais: gerar_glb(q, ARQUIVOS[q], so, saida)
    if not so:
        with open(os.path.join(saida or SAIDA, 'casas.json'), 'w') as f: json.dump(dict(casas={n: dict(parede=PAREDE.get(n, '#FFFFFF'), **p) for n, p in PONTOS.items() if n in PAREDE}, **{n: p for n, p in PONTOS.items() if n not in PAREDE}), f, indent=1, ensure_ascii=False)


PRACA = {n: (f, 2000, dict(minimo=5, aresta=1.3, torto=t, variar=.04), .5) for n, f, t in (('Mesa_vila', mesa_vila, .006), ('Banca_vila', banca_vila, .008), ('Portao', portao, .014), ('Festa_flores', festa_flores, 0.), ('Festa_luau', festa_luau, 0.), ('Festa_colheita', festa_colheita, .01), ('Festa_junina', festa_junina, 0.))}
ARQUIVOS = {'casas': CASAS, 'praca': PRACA, 'interior': {'Quarto': (quarto, 2500, dict(minimo=5, aresta=1.6, torto=0., variar=.0), .9)}}
if __name__ == '__main__': import casas; casas.principal(sys.argv[1:])       # pelo nome, para existir um arquivo so na memoria
