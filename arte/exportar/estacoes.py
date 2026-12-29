"""As quatro estacoes do mato, os marcos de cada terra (estacoes.glb) e a terra seca (terra_seca.glb).

`<Peca>_<estacao>`: mesmo tronco, mesma origem e mesmo tamanho das arvores da fazenda; o jogo so troca a malha do lote.
Primavera florida; verao cheio e com fruta; outono laranja e ralo; inverno sem neve: galho a mostra e nevoa azulada. O ipe da flor rosa no inverno,
sem folha, e amarela na primavera, como no cerrado.
Uso: python estacoes.py [estacoes|terra_seca] [--so Nome*] [--saida PASTA]
"""
import sys
import numpy as np
from casas import *
from casas import CORES as CORES_CASAS
from mathutils.geometry import tessellate_polygon
import massa
from inimigos import fraturar
from maquinas import caco_chato

CORES = dict(CORES_CASAS, copa_primavera='#66B366', copa2_primavera='#3E9270', copa_verao='#3F9A4E', copa2_verao='#2F8259', copa_outono='#D98A3A', copa_outono2='#E8AE45', copa2_outono='#A9893C', copa2_outono2='#C67A35', copa_inverno='#8FB0A6', copa_inverno2='#A9C6C4', copa2_inverno='#5F8F86',
             ipe_rosa='#E77FB0', ipe_rosa2='#F3A3C6', ipe_verao='#5DA552', ipe_outono='#A8783A', galho='#7B5236', galho_frio='#7C6257', tufo_verao='#8FD05A', tufo_outono='#D8B24E', tufo_inverno='#A8C4A4', cacho='#FFF0CF', acerola='#D6433B', manga='#F2A53C',
             capa='#FFFFFF', barro1='#A8714B', barro2='#8F5E42', barro3='#BE8658', limo='#7FA65A', rocha='#A3A5A8', rocha2='#8C9097', feno='#E0B95C', agua_luz='#9BE0EE', seco_claro='#E4D6BD', cogumelo='#D9483B', seco_pau='#CDB48F', seco_pau2='#A98D6C')
E4 = ('primavera', 'verao', 'outono', 'inverno')
C1 = [((0, 0, 2.05), .82), ((.62, -.12, 1.75), .56), ((-.62, .05, 1.7), .58), ((.15, -.55, 1.62), .52), ((-.1, .5, 1.75), .55), ((.1, .05, 2.55), .52)]
C2 = [((.05, 0, 2.15), .66), ((.7, -.2, 1.85), .5), ((-.68, .1, 1.85), .5), ((-.2, -.5, 1.75), .42), ((.2, .5, 2.0), .46), ((-.1, 0, 2.7), .42)]


# ------------------------------------------------------------------ arvores
def tronco(cor_='galho', galhos=False):
    """O tronco de sempre; com `galhos`, a copa aberta que aparece no outono e no inverno."""
    tubo([(0, 0, -.05), (.012, 0, .20), (.04, 0, .80), (.01, 0, 1.15), (-.05, 0, 1.60), (-.05, 0, 1.75)], [.235, .19, .152, .135, .11, .09], cor_, 9, 'tronco', True)
    P = [((.02, 0, .95), (.26, -.05, 1.26), (.5, -.1, 1.6)), ((0, 0, .9), (-.27, .05, 1.20), (-.5, .1, 1.55))]
    if galhos: P = [((.02, 0, .95), (.30, -.05, 1.30), (.52, -.10, 1.62), (.74, -.16, 2.02)), ((0, 0, .9), (-.30, .04, 1.22), (-.54, .08, 1.58), (-.76, .10, 1.98)), ((-.04, 0, 1.55), (.02, -.02, 1.95), (.14, .0, 2.35), (.10, .02, 2.72)), ((-.04, 0, 1.45), (-.16, .10, 1.85), (-.34, .22, 2.32)), ((.0, -.02, 1.35), (.08, -.24, 1.68), (.16, -.46, 1.96)), ((.42, -.08, 1.46), (.72, .02, 1.62), (.98, .06, 1.86)), ((-.44, .07, 1.42), (-.76, -.04, 1.56), (-1.00, -.08, 1.82))]
    for p in P: n = len(p); tubo(p, [.10 - .068 * i / (n - 1) for i in range(n)] if galhos else [.10, .08, .06], cor_, 6, 'galho', True)


def copa(cor_, bolas, alvo=1000, e=(1, 1, .86), voxel=.09): return mole('copa', cor_, lambda g: [g.bola(r, p, e) for p, r in bolas], alvo, voxel)


def enfeitar(obs, n, r, cores, seme=3, zmin=1.3, faz=None):
    """Flores espalhadas na copa, viradas para fora, mais do lado da camera."""
    bv = arvore_bvh(obs); rn = random.Random(seme); feitos = []; k = 0
    while len(feitos) < n and k < 600:
        k += 1; az, el = rn.uniform(150, 390) if rn.random() < .85 else rn.uniform(30, 150), rn.uniform(-5, 78); d = V((math.cos(R(az)) * math.cos(R(el)), math.sin(R(az)) * math.cos(R(el)), math.sin(R(el)))); c, m, _, _ = bv.ray_cast(V((0, 0, 1.95)) + d * 4, -d)
        if not c or c.z < zmin or any((c - q).length < r * 2.5 for q in feitos): continue
        m = m if m.dot(d) > 0 else -m; feitos.append(c); M = V((0, 0, 1)).rotation_difference((m + V((0, -.45, .25))).normalized()).to_matrix().to_4x4(); q = r * rn.uniform(.85, 1.15); (faz or (lambda p, r_, c_, M_, m_: florzinha(p, r_, c_, M_)))(c + m * r * .25, q, cores[len(feitos) % len(cores)], M, m)


def no_chao(n, cores, seme, r0=.45, r1=1.15, r=.075):
    """Folha ou petala caida em volta do tronco."""
    rn = random.Random(seme); ps = []
    for i in range(n):
        a = i * 2.4 + rn.uniform(-.4, .4); d = r0 + (r1 - r0) * math.sqrt(rn.random()); c = V((d * math.cos(a), d * math.sin(a), .012)); g = rn.uniform(0, 6.28); q = r * rn.uniform(.8, 1.25)
        ps.append(por_malha([tuple(c + V((q * u * math.cos(g) - q * w * math.sin(g), q * u * math.sin(g) + q * w * math.cos(g), 0))) for u, w in ((1.1, 0), (.3, .55), (-.8, .3), (-.8, -.3), (.3, -.55))] + [tuple(c + V((0, 0, .025)))], [(k, (k + 1) % 5, 5) for k in range(5)], cores[i % len(cores)], 'caida', i, alfa=1.))
    soltar(ps, 'caida')


def frutas(cor_, pts, r=.12): [gira([(0, -1.15 * r), (.72 * r, -.72 * r), (r, .05 * r), (.70 * r, .82 * r), (0, 1.12 * r)], cor_, aqui(*p, 0, 8), 8, 'frutas', 180) for p in pts]
MANGAS = ((.5, -.64, 1.75), (-.45, -.54, 1.92), (.1, -1.02, 1.7), (.84, -.52, 1.98), (-.86, -.42, 1.65), (.15, -.76, 2.28))


def arvore(e):
    if e == 'primavera': tronco(); c = copa('copa_primavera', C1); enfeitar([c], 15, .125, ('branco', 'flor', 'branco'), 5); no_chao(5, ('flor', 'branco'), 2)
    elif e == 'verao': tronco(); copa('copa_verao', [(p, r * 1.07) for p, r in C1], 1150)
    elif e == 'outono': tronco(galhos=True); copa('copa_outono', [((.66, -.14, 1.86), .43), ((-.70, .06, 1.80), .45), ((.10, -.02, 2.52), .50), ((-.36, .24, 2.18), .38)], 620, voxel=.08); copa('copa_outono2', [((.20, -.44, 1.86), .36), ((.42, .12, 2.24), .34), ((-.98, -.10, 1.72), .22), ((-.22, -.18, 2.42), .30)], 380, voxel=.08); no_chao(13, ('copa_outono', 'copa_outono2', 'copa2_outono2'), 4)
    else: tronco('galho_frio', True); copa('copa_inverno', [((.76, -.17, 2.08), .27), ((-.78, .10, 2.04), .28), ((.11, .02, 2.74), .30), ((-.36, .22, 2.36), .22), ((.17, -.48, 2.00), .22)], 330, (1.1, 1.1, .72), .07); copa('copa_inverno2', [((1.0, .06, 1.90), .20), ((-1.02, -.09, 1.86), .20), ((.30, -.02, 2.52), .17)], 150, (1.1, 1.1, .72), .07)


def cacho(p, r, cor_, M, m):
    """Cacho de flor em pe: bolinhas que diminuem ate a ponta. Com ponta fina parecia espinho."""
    d = (m + V((0, -.30, .85))).normalized(); l = d.cross(V((0, 1, 0))).normalized(); f = d.cross(l)
    bolinhas(cor_, [(p + d * .02 + l * .070, .080), (p + d * .02 - l * .070, .076), (p + d * .075 - f * .035, .078), (p + d * .165, .060)], 'cacho'); bolinhas('amarelo', [(p + d * .245, .040)], 'cacho')


def mangueira(e):
    if e == 'primavera':           # florada da mangueira: cachos de bolinha, claros, em pe
        tronco(); c = copa('copa2_primavera', C1, 950); enfeitar([c], 10, .18, ('cacho',), 8, faz=cacho)
    elif e == 'verao': tronco(); copa('copa2_verao', [(p, r * 1.07) for p, r in C1], 1100); frutas('manga', MANGAS + ((-.62, -.72, 2.12), (.62, -.60, 2.28), (-.12, -.95, 2.0)), .135)
    elif e == 'outono': tronco(galhos=True); copa('copa2_outono', [((0, 0, 2.18), .62), ((.68, -.12, 1.84), .46), ((-.70, .06, 1.80), .48), ((-.1, .42, 1.95), .40)], 720); copa('copa2_outono2', [((.14, -.46, 1.80), .36), ((.20, .02, 2.62), .36), ((-.40, -.20, 2.40), .26)], 330, voxel=.08); no_chao(10, ('copa2_outono', 'copa2_outono2'), 6)
    else: tronco('galho_frio', True); copa('copa2_inverno', [((.02, 0, 2.18), .52), ((.70, -.12, 1.88), .38), ((-.72, .06, 1.84), .40), ((.10, .04, 2.66), .34)], 620); copa('copa_inverno', [((.14, -.46, 1.92), .27), ((-.36, .16, 2.40), .24), ((1.0, .04, 1.92), .18)], 190, (1.1, 1.1, .74), .07)


def ipe(e):
    if e == 'primavera': tronco(); copa('ipe', C2, 1150); no_chao(9, ('ipe', 'amarelo'), 3)
    elif e == 'verao': tronco(); c = copa('ipe_verao', [(p, r * 1.04) for p, r in C2], 1080); enfeitar([c], 7, .12, ('ipe',), 9)
    elif e == 'outono': tronco(galhos=True); copa('ipe_outono', [((.72, -.18, 1.98), .32), ((-.74, .08, 1.96), .33), ((.10, .0, 2.62), .38), ((.16, -.44, 1.92), .28)], 520, voxel=.08); copa('copa_outono2', [((-.34, .22, 2.28), .28), ((.98, .06, 1.80), .20), ((-.98, -.08, 1.78), .20)], 230, voxel=.07); no_chao(10, ('ipe_outono', 'copa_outono2'), 5)
    else: tronco('galho_frio', True); copa('ipe_rosa', [((.74, -.17, 2.02), .40), ((-.76, .10, 1.98), .41), ((.10, .02, 2.66), .46), ((-.30, .26, 2.28), .32)], 640, voxel=.08); copa('ipe_rosa2', [((.16, -.48, 1.96), .34), ((1.0, .06, 1.84), .24), ((-1.0, -.08, 1.80), .24), ((.40, .06, 2.38), .28)], 420, voxel=.07); no_chao(14, ('ipe_rosa', 'ipe_rosa2'), 7)


def arbusto(e):
    B0 = [((0, 0, .3), .42), ((.36, -.05, .22), .3), ((-.35, .03, .24), .32)]; e_ = (1, 1, .85)
    if e == 'primavera': c = copa('copa_primavera', B0, 330, e_, .05); enfeitar_baixo(c, 7, .085, ('flor', 'branco', 'flor'))
    elif e == 'verao': c = copa('copa_verao', [(p, r * 1.05) for p, r in B0], 350, e_, .05); bolinhas('acerola', [(q, .055) for q in ((-.05, -.42, .42), (.22, -.36, .30), (-.34, -.28, .36), (.42, -.28, .34), (.10, -.36, .56), (-.18, -.30, .60))], 'frutinha')
    elif e == 'outono': copa('copa_outono', [((0, .02, .30), .36), ((-.34, .03, .22), .26)], 200, e_, .05); copa('copa_outono2', [((.33, -.05, .22), .27), ((.05, -.22, .20), .22)], 170, e_, .05); no_chao(6, ('copa_outono', 'copa_outono2'), 9, .40, .66, .055)
    else:
        for a in (0, 1.1, 2.3, 3.6, 4.9): tubo([(0, 0, 0), (.16 * math.cos(a), .14 * math.sin(a), .26), (.34 * math.cos(a), .28 * math.sin(a), .50)], [.045, .032, .016], 'galho_frio', 4, 'galho', True)
        copa('copa_inverno', [((.0, .04, .34), .27), ((.33, -.04, .30), .19), ((-.32, .03, .32), .20)], 200, (1, 1, .8), .05)


def enfeitar_baixo(ob, n, r, cores):
    bv = arvore_bvh([ob]); rn = random.Random(4); feitos = []; k = 0
    while len(feitos) < n and k < 300:
        k += 1; az, el = rn.uniform(170, 370), rn.uniform(15, 80); d = V((math.cos(R(az)) * math.cos(R(el)), math.sin(R(az)) * math.cos(R(el)), math.sin(R(el)))); c, m, _, _ = bv.ray_cast(V((rn.uniform(-.3, .3), 0, .22)) + d * 2, -d)
        if not c or any((c - q).length < r * 2.6 for q in feitos): continue
        m = m if m.dot(d) > 0 else -m; feitos.append(c); florzinha(c + m * r * .3, r, cores[len(feitos) % len(cores)], V((0, 0, 1)).rotation_difference((m + V((0, -.4, .2))).normalized()).to_matrix().to_4x4())


def tufo(e):
    """Tres dedos de capim, 60 triangulos: ha centenas na tela."""
    c, h, k, n = dict(primavera=('grama_luz', .20, 1.0, 3), verao=('tufo_verao', .27, 1.25, 3), outono=('tufo_outono', .23, 2.1, 3), inverno=('tufo_inverno', .15, 1.5, 3))[e]
    for i, (x, y) in enumerate(((0, 0), (.09, .03), (-.08, .04))): z = h - i * .03 * h / .2; d = (x + (.04 if i == 0 else 0)) * k; tubo([(x, y, -.01), (x + d * .35, y * 1.3, z * .55), (x + d * .9, y * 1.6, z)], [.050, .042, .020], c, 5, 'tufo', True)


def fina(cor_, pts, dobra):
    """Folha solta no ar, dos dois lados, dobrada no meio."""
    v = [V((x, y, abs(y) * dobra)) for x, y in pts] + [V((0, 0, 0))]; n = len(pts); dupla(v, [(i, (i + 1) % n, n) for i in range(n)], cor_, 'folha', 1.)


# ------------------------------------------------------------------ marcos das terras
def contorno_liso(pts, n):
    P = [V((x, y, 0)) for x, y in pts]; m = len(P); out = []
    for k in range(n): f = k * m / n; i = int(f); q = [P[(i + j) % m] for j in (-1, 0, 1, 2)]; out.append(catmull(q, 1, f - i))
    return out


def normais(C): n = len(C); return [V(((C[(i + 1) % n] - C[i - 1]).y, -(C[(i + 1) % n] - C[i - 1]).x, 0)).normalized() for i in range(n)]


def agua(pts, n, margem=.34, z=.03, alto=.075, cor_margem='areia', luz=()):
    """Agua lisa cercada por um cordao de areia. pts no sentido anti-horario."""
    C_ = contorno_liso(pts, n); N = normais(C_); rn = random.Random(n); v, t = [], []; w = [margem * rn.uniform(.8, 1.2) for _ in C_]
    for c, m, q in zip(C_, N, w): v += [c + V((0, 0, z - .01)), c + m * q * .30 + V((0, 0, alto)), c + m * q * .72 + V((0, 0, alto * .8)), c + m * q + V((0, 0, -.01))]
    for i in range(n):
        a, b = i * 4, (i + 1) % n * 4
        for j in range(3): t += [(a + j, a + j + 1, b + j + 1), (a + j, b + j + 1, b + j)]
    soltar([por_malha([tuple(x) for x in v], t, cor_margem, 'margem', 0, 70)], 'margem'); L = [c + V((0, 0, z)) for c in C_]; T = tessellate_polygon([L]); T = [q if (L[q[1]] - L[q[0]]).cross(L[q[2]] - L[q[0]]).z > 0 else q[::-1] for q in T]; soltar([por_malha([tuple(x) for x in L], T, 'agua', 'agua', 0, 180, alfa=POLIDA)], 'agua')
    for x, y, l, g in luz:         # risco claro curvo
        K = [(-1, 0), (-.5, .16), (0, .22), (.5, .16), (1, 0), (.5, .06), (0, .10), (-.5, .06)]; M = aqui(x, y, z + .006, 0, 0, g); soltar([por_malha([tuple(M @ V((a * l, b * l, 0))) for a, b in K], [(0, 7, 1), (1, 7, 6), (1, 6, 2), (2, 6, 5), (2, 5, 3), (3, 5, 4)], 'agua_luz', 'brilho_agua', 0, 180, alfa=POLIDA)], 'brilho_agua')


def regia(x, y, r, z=.045, flor_=None, g=0): n = 9; soltar([por_malha([(x + r * math.cos(R(g + 25 + 310 * i / n)), y + r * math.sin(R(g + 25 + 310 * i / n)), z) for i in range(n + 1)] + [(x, y, z + .012)], [(i, i + 1, n + 1) for i in range(n)], 'regia2', 'regia', 0, 180)], 'regia'); flor_ and florzinha((x, y, z + .05), r * .55, flor_)


def pedras_soltas(itens, cor_='rocha', nome='pedras'): soltar([pedrinha(r, (x, y, z), cor_ if i % 3 else 'rocha2', i + 5, (1, 1, .8)) for i, (x, y, z, r) in enumerate(itens)], nome)


def lago_grande():
    """Lago de cintura fina: dois bojos, com a passagem da ponte no meio (x = -.4)."""
    P = [(-4.6, .1), (-4.1, -1.7), (-2.6, -2.35), (-1.35, -1.75), (-.4, -1.05), (.7, -1.6), (2.2, -2.45), (4.0, -2.0), (4.8, -.2), (4.2, 1.8), (2.5, 2.5), (.9, 1.8), (-.4, 1.10), (-1.5, 1.75), (-2.8, 2.35), (-4.2, 1.6)]
    agua(P, 46, .42, luz=((-2.9, .9, .55, 8), (-3.3, -.8, .40, -6), (2.4, 1.2, .60, -5), (3.4, -.6, .45, 6), (1.6, -.7, .35, 0)))
    for x, y, r, f, g in ((-3.5, .3, .34, 'flor', 20), (-2.9, -.2, .24, None, 200), (3.3, 1.0, .36, 'branco', 120), (2.7, .5, .22, None, 300), (3.9, .4, .24, None, 60)): regia(x, y, r, .045, f, g)
    pedras_soltas([(-4.75, -1.15, .06, .26), (-4.9, -.75, .04, .17), (1.35, -2.25, .06, .24), (4.95, 1.0, .06, .28), (5.05, .55, .04, .16), (-1.9, 2.45, .05, .22), (3.0, 1.75, .02, .20)])


def ponte():
    """Ponte baixa de tabua, para quem anda no chao; ao longo da profundidade."""
    t = G_('tabua', 'tabuas'); rn = random.Random(3); n = 11
    for i in range(n): t.caixa((1.62, .30, .075), (rn.uniform(-.02, .02), -1.78 + i * 3.56 / (n - 1), .075), (0, 0, rn.uniform(-2.2, 2.2)))
    t.fim(bevel=.02)
    for s in (-1, 1):
        Y = (-1.75, -.6, .6, 1.75); [tubo([(s * .80, y, -.02), (s * .82, y, .62)], [.075, .065], 'madeira', 7, 'mourao', True) for y in Y]; tubo([(s * .82, -1.92, .50), (s * .82, -.6, .56), (s * .82, .6, .56), (s * .82, 1.92, .50)], .045, 'madeira2', 6, 'corrimao', True)


def nascente():
    """Olho d'agua: pedras com limo, um fio de agua que cai e o corregoinho que vai embora."""
    P = [(-1.25, .55), (-1.1, -.55), (-.2, -1.05), (.55, -1.35), (1.5, -1.55), (2.6, -1.95), (3.6, -2.75), (4.05, -2.55), (3.2, -1.55), (2.1, -1.0), (1.35, -.55), (1.2, .35), (.6, .95), (-.5, 1.05)]
    agua(P, 38, .30, luz=((-.3, -.25, .34, -10), (1.2, -.95, .30, -14), (2.5, -1.45, .26, -28))); a = mole('rochas', 'rocha', lambda g: [g.bola(r, p, e, irr=.06) for p, r, e in (((-.75, 1.30, .42), .72, (1.1, .9, 1)), ((.35, 1.45, .62), .80, (1, .9, 1.1)), ((1.15, 1.10, .28), .50, (1.1, .9, .9)), ((-1.45, .85, .20), .42, (1.1, 1, .8)))], 420, .09); bv = arvore_bvh([a])
    q = [V((.18, .98, 1.02)), V((.16, .70, .95)), V((.14, .56, .62)), V((.13, .50, .05))]; v = [p + V((s * w, 0, o)) for p, w in zip(q, (.13, .16, .15, .21)) for s, o in ((-1, 0), (0, .03), (1, 0))]; v = [V((p.x, p.y - (.05 if i % 3 == 1 else 0), p.z)) for i, p in enumerate(v)]; soltar([por_malha([tuple(x) for x in v], [f for k in range(3) for j in (0, 1) for b in [k * 3 + j] for f in ((b, b + 3, b + 4), (b, b + 4, b + 1))], 'agua_luz', 'queda', 0, 180, alfa=POLIDA)], 'queda')
    bolinhas('branco', [((.13 + d, .42 + e, .05), r, (1, 1, .6)) for d, e, r in ((-.16, 0, .08), (.02, -.07, .10), (.18, .02, .07))], 'espuma')
    for x, y, r in ((-.75, 1.2, .34), (.5, 1.5, .36), (1.2, 1.1, .22)): pinta(bv, x, y, r, 'limo', .07, n=9, nome='limo')
    pedras_soltas([(-1.45, -.25, .05, .20), (1.75, -.62, .05, .19), (.30, -1.55, .05, .17), (2.9, -2.45, .04, .16), (3.35, -1.35, .04, .14)])
    for x, y, g in ((-1.55, .30, 0), (1.75, .55, 60), (.85, -1.75, 20)): [tubo([(x + .05 * d, y, 0), (x + .13 * d, y - .03, .24), (x + .26 * d, y - .08, .36)], [.045, .035, .012], 'verde_folha', 4, 'samambaia', True) for d in (-1, 0, 1)]
    regia(-.55, .15, .19, .045, 'branco', 40)


def rochedo():
    """Pedra grande de pedreira: tres blocos fundidos, com laje clara em cima."""
    g = G_('rocha', 'rocha'); g.caixa((1.30, 1.00, 1.20), (-.12, .12, .52), (5, -7, 14), topo=(.66, .70)); g.caixa((.62, .60, .52), (-.66, -.44, .20), (8, 6, 30), topo=(.72, .70)); a = g.fim(bevel=.17); g = G_('rocha2', 'rocha2'); g.caixa((.92, .84, .84), (.60, -.10, .34), (-5, 10, -20), topo=(.68, .72)); b = g.fim(bevel=.15)
    bv = arvore_bvh([a, b]); pinta(bv, -.12, .14, .27, 'limo', .05, n=9, nome='limo'); pinta(bv, .64, -.06, .16, 'limo', .05, n=8, nome='limo')
    pedras_soltas([(.25, -.78, .08, .17), (-.18, -.86, .05, .11), (1.12, -.42, .07, .15), (1.02, .42, .06, .13)])


BARRANCO = 4.35                     # metade do comprimento


def ponta(x):
    """1 no meio do barranco, descendo redondo ate quase 0 nas pontas."""
    k = max(0., (abs(x) - (BARRANCO - 1.25)) / 1.25); return max(.06, math.sqrt(max(0., 1 - k * k)))


def curva(x): return .13 * math.sin(x * .95 + .4) + .05 * math.sin(x * 2.3)


def barranco():
    """Degrau de terra de 8,7 m, em camadas, com as pontas morrendo no chao; a grama de cima e a peca Barranco_capa, que muda com a estacao."""
    for c, z0, z1, d0, d1, s in (('barro2', -.03, .30, .62, .56, 1), ('barro3', .26, .54, .57, .50, 2), ('barro1', .50, .80, .51, .46, 3)):
        n = 30; v, t = [], []; rn = random.Random(s); w = [rn.uniform(-.05, .05) for _ in range(n + 1)]
        for i in range(n + 1):
            x = -BARRANCO + 2 * BARRANCO * i / n; e = ponta(x); f = .09 * math.sin(i * 1.3 + s) + w[i]; m = curva(x)
            for y, z in ((-d0 - f, z0), (-(d0 + d1) / 2 - .05 - f, (z0 + z1) / 2), (-d1 - f, z1), (.24, z1 - .02), (.40, z0)): v.append((x, y * (.35 + .65 * e) + m, z * e if z > 0 else z))
        for i in range(n):
            for j in range(4): a = i * 5 + j; t += [(a, a + 5, a + 6), (a, a + 6, a + 1)]
        A = np.array(v); a = n // 2 * 8; f = np.cross(A[t[a][1]] - A[t[a][0]], A[t[a][2]] - A[t[a][0]]); soltar([por_malha(v, t if f[1] < 0 else [q[::-1] for q in t], c, 'camada', s, 50)], 'camada')
    pedras_soltas([(x, -y * (.35 + .65 * ponta(x)) + curva(x), z * ponta(x), r) for x, y, z, r in ((-3.1, .60, .16, .12), (-2.2, .62, .44, .14), (-1.0, .62, .18, .11), (.1, .60, .52, .09), (1.1, .64, .20, .16), (2.3, .60, .46, .11), (3.2, .60, .18, .13))])
    r = lambda x, z: tubo([(x, -.50 + curva(x), z), (x + .05, -.64 + curva(x), z - .14), (x - .02, -.65 + curva(x), z - .32)], [.03, .024, .01], 'galho', 4, 'raiz', True); r(-1.6, .78); r(.6, .76); r(2.7, .74)


def barranco_capa():
    """Tampa de grama do barranco, quase branca: o jogo pinta com a cor da estacao. Atras ela desce redonda ate o chao."""
    n = 46; v, t = [], []
    for i in range(n + 1):
        x = -BARRANCO - .06 + 2 * (BARRANCO + .06) * i / n; e = ponta(x); m = curva(x); g = abs(math.sin(x * 1.9 + .5 * math.sin(x * .8))) ** .5; b = .50 + .15 * g; o = .03 * math.sin(x * 1.7)
        for y, z in ((-b, .76 - .15 * g), (-b - .05, .82 - .06 * g), (-b + .07, .885), (-.05, .93 + o), (.28, .88 + o), (.56, .70), (.78, .42), (.95, .14), (1.08, -.05)): v.append((x, y * (.35 + .65 * e) + m, z * e if z > 0 else z))
    m = 9
    for i in range(n):
        for j in range(m - 1): a = i * m + j; t += [(a, a + m, a + m + 1), (a, a + m + 1, a + 1)]
    A = np.array(v); a = n // 2 * 2 * (m - 1) + 6; f = np.cross(A[t[a][1]] - A[t[a][0]], A[t[a][2]] - A[t[a][0]]); soltar([por_malha(v, t if f[2] > 0 else [q[::-1] for q in t], 'capa', 'capa', 0, 80)], 'capa')


def taboa():
    """Touceira de taboa, para beira de agua."""
    rn = random.Random(2)
    for i in range(7): a = i * .9; x, y = .20 * math.cos(a), .15 * math.sin(a); h = rn.uniform(.75, 1.15); d = rn.uniform(.08, .20); tubo([(x, y, -.02), (x * 1.3, y * 1.3, h * .5), (x * (1.6 + d * 3), y * 1.7, h)], [.040, .032, .010], 'folha_milho', 4, 'folha', True)
    for x, y, h in ((.05, -.05, 1.02), (-.13, .04, .86), (.17, .06, .78)): tubo([(x, y, 0), (x * 1.3, y, h)], .018, 'folha_milho', 4, 'haste'); tubo([(x * 1.3, y, h - .06), (x * 1.32, y, h - .01), (x * 1.35, y, h + .20), (x * 1.36, y, h + .24)], [.03, .058, .056, .02], 'madeira', 7, 'espiga', True)


def poca():
    agua([(-1.0, .05), (-.75, -.52), (-.1, -.60), (.55, -.70), (1.05, -.25), (.95, .35), (.35, .62), (-.45, .55)], 20, .24, .025, .055, 'barro3', ((-.25, .12, .24, 6), (.42, -.22, .20, -8))); regia(.45, .22, .19, .04, 'flor', 30)


def fardo_redondo():
    """Rolo de feno de lado para a camera."""
    M = aqui(0, 0, .52, 0, 90, 8) @ Matrix.Translation((0, 0, -.45)); gira([(0, .03), (.20, .0), (.42, .02), (.515, .06), (.53, .45), (.515, .84), (.42, .88), (.20, .90), (0, .87)], 'feno', M, 16, 'rolo', 40); [gira([(.535, z - .025), (.545, z + .025)], 'madeira', M, 16, 'corda') for z in (.26, .64)]
    for s in (0, 1): q = [M @ V((r * math.cos(a), r * math.sin(a), .905 if s else -.005)) for a, r in ((k * .9, .08 + .036 * k) for k in range(10))]; tubo(q, .020, 'palha_teto2', 3, 'espiral')
    bolinhas('feno', [((.62, -.30, .04), .11, (1.3, 1, .5)), ((-.55, -.42, .03), .09, (1.3, 1, .5))], 'feno_solto')


def carroca():
    """Carrocinha de feno parada no pasto, com os varais no chao e o forcado espetado. Do tamanho do que havia aqui antes: 1,44 x 0,6."""
    c = G_('madeira', 'caixa'); c.caixa((1.16, .46, .08), (.06, 0, .33)); [c.caixa((1.24, .055, .15), (.06, s * .235, .45), topo=(1.05, 1)) for s in (-1, 1)]; c.caixa((.055, .46, .15), (.66, 0, .45)); c.caixa((.055, .46, .15), (-.54, 0, .45)); c.fim(bevel=.02)
    [tubo([(-.50, s * .17, .34), (-.68, s * .17, .20), (-.80, s * .15, .04)], [.034, .030, .028], 'madeira2', 5, 'varal', True) for s in (-1, 1)]
    for s in (-1, 1): M = aqui(.12, s * .275, .27) @ Matrix.Rotation(R(90 * -s), 4, 'X'); gira([(.27, -.03), (.27, .03), (.205, .032), (.195, .008), (0, .008)] if s < 0 else [(.27, -.03), (.27, .03), (0, .03)], 'madeira2', M, 12, 'roda', 40); gira([(.075, .0), (.065, .06), (0, .07)], 'azul', M, 6, 'cubo_roda')
    M = aqui(.12, -.275, .27) @ Matrix.Rotation(R(90), 4, 'X'); g = G_('tabua', 'raios'); [g.membro((0, 0, .012), (.21 * math.cos(a), .21 * math.sin(a), .012), .022, segs=4, M=M) for a in np.arange(5) * 2 * math.pi / 5 + .4]; g.fim()
    mole('feno', 'feno', lambda g: (g.bola(.33, (.06, 0, .56), (1.62, .66, .80), irr=.02), g.bola(.24, (.16, .02, .76), (1.25, .80, .85), irr=.02)), 130, .035)
    for i, (x, y, z, a, b) in enumerate(((-.36, -.20, .62, 200, 30), (.10, -.20, .84, 250, 40), (.48, -.18, .66, 320, 20), (.34, -.12, .90, 20, 50), (-.10, .0, .93, 130, 55), (-.42, .10, .60, 170, 10))): d = V((math.cos(R(a)) * math.cos(R(b)), math.sin(R(a)) * math.cos(R(b)), math.sin(R(b)))); tubo([V((x, y, z)) - d * .05, V((x, y, z)) + d * .13], [.020, .006], ('palha_teto2', 'feno')[i % 2], 3, 'fiapo')
    tubo([(.30, .02, .80), (.44, .05, 1.30)], .024, 'madeira2', 5, 'cabo_forcado', True); bolinhas('feno', [((-.30, -.40, .03), .08, (1.4, 1, .5)), ((.58, -.38, .03), .07, (1.4, 1, .5))], 'feno_solto')


def tronco_caido():
    """Tronco deitado com limo e cogumelos."""
    tubo([(-1.05, .06, .22), (-.95, .06, .24), (0, 0, .25), (.95, -.08, .22), (1.0, -.08, .22)], [.20, .235, .225, .20, .17], 'galho', 10, 'tronco', True); tubo([(.35, -.02, .36), (.50, .06, .62), (.62, .10, .74)], [.085, .06, .05], 'galho', 6, 'galho', True); soltar([por_malha([(-1.075 - .015 * (r < .1), .06 + r * math.cos(a), .22 + r * math.sin(a)) for r in (.165,) for a in np.arange(10) * math.pi / 5] + [(-1.10, .06, .22)], [((i + 1) % 10, i, 10) for i in range(10)], 'madeira2', 'corte', 0)], 'corte')
    bolinhas('limo', [((-.45, -.04, .42), .19, (1.5, .9, .42)), ((.72, -.08, .36), .15, (1.4, .9, .42)), ((.05, -.12, .40), .11, (1.3, .9, .42))], 'limo')
    for x, y, k in ((-.25, -.34, 1.), (-.02, -.40, .7), (.42, -.33, .85)): gira([(.035 * k, 0), (.030 * k, .13 * k)], 'creme', aqui(x, y, 0), 6, 'pe'); gira([(.02 * k, .10 * k), (.105 * k, .12 * k), (.085 * k, .18 * k), (0, .215 * k)], 'cogumelo', aqui(x, y, 0), 9, 'chapeu', 60)


def largo():
    """Terreiro redondo no fim do caminho, com a estrada que segue para o sul: o lugar da praca. O meio dele e a origem."""
    r = 3.25; C_ = []
    for a in np.linspace(118, 422, 26): f = 1 + .035 * math.sin(a * .11) + .02 * math.sin(a * .27); C_.append((r * f * math.cos(R(a)), r * f * math.sin(R(a))))
    # abre em cima para o caminho da fazenda (z = 19) e embaixo para a saida
    C_ = [p for p in C_ if not (-1.15 < p[0] - .15 < 1.15 and p[1] > 0) and not (1.35 < p[0] < 3.3 and p[1] < -1.2)]
    ang = lambda p: (math.degrees(math.atan2(p[1], p[0])) - 118) % 360
    C_ += [(-1.35, 2.95), (1.55, 2.85)]; C_.sort(key=ang); i = next(k for k, p in enumerate(C_) if p[1] < 0 and p[0] > 1.35); C_[i:i] = [(1.75, -3.05), (2.45, -4.2), (2.95, -5.8), (3.05, -8.0), (3.0, -11.0), (4.75, -11.0), (4.85, -8.0), (4.65, -5.4), (4.1, -3.4), (3.45, -1.9)]
    soltar(massa_chata(C_, 'caminho', .045), 'largo'); rn = random.Random(3); ps = []
    for k, a in enumerate(np.arange(0, 360, 20)):
        x, y = 2.78 * math.cos(R(a)), 2.78 * math.sin(R(a))
        if (abs(x) < 1.2 and y > 0) or (x > 1.0 and y < -1.3): continue
        q = rn.uniform(.17, .24); ps.append(por_malha([(x + q * math.cos(b) * rn.uniform(.85, 1.1), y + q * .85 * math.sin(b), z) for z in (.02, .072) for b in np.arange(7) * 2 * math.pi / 7] + [(x, y, .082)], [f for j in range(7) for l in [(j + 1) % 7] for f in ((j, l, l + 7), (j, l + 7, j + 7), (j + 7, l + 7, 14))], ('areia', 'pedra')[k % 2], 'laje', k, 70))
    soltar(ps, 'lajes')


def massa_chata(C_, cor_, alto):
    """Mancha de massa: contorno com beirada redonda e o miolo liso."""
    L = [V((x, y, 0)) for x, y in C_]; n = len(L); ar = sum(L[i - 1].x * L[i].y - L[i].x * L[i - 1].y for i in range(n)); L = L if ar > 0 else L[::-1]; N = normais(L); v = [p - V((0, 0, .02)) for p in L] + [p - m * .07 + V((0, 0, alto * .8)) for p, m in zip(L, N)] + [p - m * .22 + V((0, 0, alto)) for p, m in zip(L, N)]
    t = [f for k in (0, n) for i in range(n) for j in [(i + 1) % n] for f in ((k + i, k + j, k + n + j), (k + i, k + n + j, k + n + i))]; m = v[2 * n:]; T = [q if (m[q[1]] - m[q[0]]).cross(m[q[2]] - m[q[0]]).z > 0 else q[::-1] for q in tessellate_polygon([m])]; return [por_malha([tuple(p) for p in v], t + [tuple(2 * n + k for k in q) for q in T], cor_, 'mancha', 0, 180)]


# ------------------------------------------------------------------ a terra seca
def seco_chao():
    """Um quadrado de chao rachado que casa com o vizinho: beirada reta em z = 0, placas gordas no meio."""
    rn = random.Random(5); S = [(-.27, -.25), (.20, -.30), (.30, .10), (-.05, .05), (-.32, .22), (.12, .34)]; base_ = por_malha([(-.5, -.5, 0), (.5, -.5, 0), (.5, .5, 0), (-.5, .5, 0)], [(0, 1, 2), (0, 2, 3)], 'miolo_seco', 'fundo', 0); base_.cor *= 1.12; ps = [base_]
    for i, (x, y) in enumerate(S):
        C_ = [(-.47, -.47), (.47, -.47), (.47, .47), (-.47, .47)]
        for j, (a, b) in enumerate(S):
            if i != j: C_ = cortar(C_, ((x + a) / 2, (y + b) / 2), (a - x, b - y), .022)
        ps += placa_seca(C_, .030 + rn.uniform(0, .012), ('seca', 'seco_claro', 'seca')[i % 3], i)
    soltar(ps, 'chao_seco')


def cortar(C_, p, n, folga):
    """Corta o contorno pelo meio-plano que fica do lado de ca de p."""
    l = math.hypot(*n); n = (n[0] / l, n[1] / l); d = lambda q: (q[0] - p[0]) * n[0] + (q[1] - p[1]) * n[1] + folga; out = []
    for a, b in zip(C_, C_[1:] + C_[:1]):
        da, db = d(a), d(b)
        if da <= 0: out.append(a)
        if (da < 0) != (db < 0) and da != db: k = da / (da - db); out.append((a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k))
    return out


def placa_seca(C_, alto, cor_, i, vira=0.):
    """Placa de lama seca: beirada escura, tampo claro um pouco fundo no meio, quina virada para cima (`vira`)."""
    n = len(C_); cx, cy = sum(p[0] for p in C_) / n, sum(p[1] for p in C_) / n; q = lambda k, z, up=0.: [(cx + (x - cx) * k, cy + (y - cy) * k, z + up * math.hypot(x - cx, y - cy)) for x, y in C_]
    v = q(1, 0) + q(.98, alto * .75, vira) + q(.86, alto, vira * .7) + [(cx, cy, alto * .82)]; lado = [f for j in range(n) for l in [(j + 1) % n] for f in ((j, l, l + n), (j, l + n, j + n))]; topo = [f for j in range(n) for l in [(j + 1) % n] for f in ((j + n, l + n, l + 2 * n), (j + n, l + 2 * n, j + 2 * n), (j + 2 * n, l + 2 * n, 3 * n))]
    return [por_malha(v, lado, 'seca2', 'placa', i * 2, 30), por_malha(v, topo, cor_, 'placa', i * 2 + 1, 50)]


def seco_rachado():
    """Fundo de lago seco: placas grandes de beirada virada e, na fenda do meio, um brotinho que nao desistiu."""
    S = [(0, .05), (-.62, .28), (.58, .36), (-.42, -.44), (.40, -.46), (-.02, .74), (.98, -.10), (-1.02, -.22), (.05, -.86)]; rn = random.Random(8); ps = []; E = [(1.25 * math.cos(a) * (1 + .10 * math.sin(a * 3)), .98 * math.sin(a) * (1 + .08 * math.cos(a * 4))) for a in np.arange(16) * 2 * math.pi / 16]
    fundo = por_malha([(x * 1.05, y * 1.05, .006) for x, y in E] + [(0, 0, .006)], [(i, (i + 1) % 16, 16) for i in range(16)], 'miolo_seco', 'fundo', 0, 180); ps.append(fundo)
    for i, (x, y) in enumerate(S):
        C_ = list(E)
        for j, (a, b) in enumerate(S):
            if i != j: C_ = cortar(C_, ((x + a) / 2, (y + b) / 2), (a - x, b - y), .035)
        if len(C_) > 2: ps += placa_seca(C_, .055 + rn.uniform(0, .02), ('seca', 'seco_claro', 'seca')[i % 3], i, .14 + rn.uniform(0, .06))
    soltar(ps, 'rachado'); x, y = .235, -.215; tubo([(x, y, 0), (x + .01, y - .01, .13)], [.022, .018], 'verde_claro', 5, 'broto'); bolinhas('verde_claro', [((x + s * .055, y - .01, .16), .062, (1.2, .8, .40), 0) for s in (-1, 1)], 'broto')


def pau_seco(caminho_, raios, cor_='seco_pau', segs=8, nome='tronco'): tubo(caminho_, raios, cor_, segs, nome, True)


def rachas(itens, larg=.05):
    for pts in itens: trinca_livre([V(p) for p in pts], larg)


def trinca_livre(P, larg):
    """Fenda escura na frente do tronco, encostada na casca."""
    bv = arvore_bvh([o for o in B.COL.objects if o.name.startswith(('tronco', 'pedra'))]); Q_ = []
    for p in P: c, n, _, _ = bv.ray_cast(V((p.x, -3, p.z)), V((0, 1, 0))); c and Q_.append((c, n if n.y < 0 else -n))
    if len(Q_) > 2: from maquinas import trinca; trinca(Q_, larg, 'rachadura')


def torroes(itens, z=.03): soltar([pedrinha(r, (x, y, z), ('seca', 'seca2')[i % 2], i + 11, (1, 1, .8)) for i, (x, y, r) in enumerate(itens)], 'torrao')


def seco_tronco(k):
    """Quatro arvores que secaram, do mesmo tamanho das vivas: forquilha, torta, quebrada no meio e a caida."""
    if k == 0:
        pau_seco([(0, 0, -.05), (.02, 0, .25), (.05, 0, .85), (.0, 0, 1.30), (-.03, 0, 1.52)], [.26, .20, .165, .14, .11]); [pau_seco(p, r, c, 6, 'galho') for p, r, c in (([(.02, 0, 1.0), (.32, -.05, 1.36), (.56, -.10, 1.80), (.60, -.10, 2.16)], [.105, .085, .06, .03], 'seco_pau'), ([(-.02, 0, 1.25), (-.28, .04, 1.60), (-.60, .06, 1.86), (-.72, .06, 2.26)], [.10, .08, .055, .028], 'seco_pau'), ([(.40, -.07, 1.52), (.72, -.04, 1.66), (.94, 0, 1.92)], [.055, .042, .018], 'seco_pau2'), ([(-.03, 0, 1.45), (.06, .02, 1.86), (.0, .04, 2.42)], [.095, .062, .025], 'seco_pau'), ([(-.44, .05, 1.74), (-.86, -.02, 1.80), (-1.02, -.04, 2.02)], [.05, .036, .016], 'seco_pau2'))]
        rachas([[(-.02, 0, .30), (.05, 0, .52), (.01, 0, .76), (.06, 0, .98)], [(.10, 0, .18), (.08, 0, .34), (.12, 0, .48)]]); torroes(((.34, -.22, .10), (-.36, -.14, .08), (.16, -.40, .06)))
    elif k == 1:
        pau_seco([(-.12, 0, -.05), (-.08, 0, .28), (.10, 0, .74), (.42, -.02, 1.12), (.66, -.04, 1.44), (.62, -.04, 1.72)], [.25, .20, .165, .14, .11, .08]); [pau_seco(p, r, c, 6, 'galho') for p, r, c in (([(.62, -.04, 1.62), (.42, 0, 1.96), (.10, .04, 2.16)], [.075, .055, .022], 'seco_pau'), ([(.64, -.04, 1.55), (.96, -.08, 1.76), (1.12, -.08, 2.10)], [.075, .055, .022], 'seco_pau'), ([(.08, 0, .78), (-.24, .04, 1.10), (-.44, .06, 1.52)], [.075, .055, .022], 'seco_pau2'), ([(.86, -.06, 1.70), (1.14, -.02, 1.68), (1.34, 0, 1.84)], [.042, .03, .013], 'seco_pau2'))]
        rachas([[(-.06, 0, .28), (.02, 0, .50), (.08, 0, .66), (.22, 0, .86)]]); torroes(((.30, -.24, .09), (-.42, -.10, .10), (-.22, -.34, .06)))
    elif k == 2:
        pau_seco([(0, 0, -.05), (.0, 0, .22), (.03, 0, .70), (.02, 0, .95)], [.30, .235, .20, .195], segs=10)
        ps = [por_malha([(.02 + a * .18, b * .18, .90) for a, b in ((-1, -.5), (.2, -1), (.5, .6))] + [(.02 + x, y, h)], [(0, 1, 3), (1, 2, 3), (2, 0, 3)], 'seco_pau2', 'lasca', i, 20) for i, (x, y, h) in enumerate(((-.10, -.04, 1.36), (.04, .02, 1.24)))]; soltar(ps, 'lasca'); espigas('seco_pau2', [((.02 + .13 * math.cos(a), .13 * math.sin(a), .80), (.02 + .15 * math.cos(a), .15 * math.sin(a), h)) for a, h in ((3.6, 1.44), (4.6, 1.22), (5.6, 1.32), (.7, 1.18), (2.2, 1.26))], .085, 'lasca')
        pau_seco([(.02, -.06, .62), (.38, -.12, .86), (.56, -.14, 1.14)], [.075, .055, .022], 'seco_pau', 6, 'galho'); pau_seco([(.28, -.62, .13), (.75, -.50, .15), (1.10, -.40, .13)], [.13, .12, .095], 'seco_pau', 8, 'pedaco'); pau_seco([(.80, -.50, .20), (.96, -.62, .40)], [.05, .025], 'seco_pau2', 5, 'pedaco'); rachas([[(-.06, 0, .20), (.02, 0, .42), (-.03, 0, .62), (.03, 0, .84)]]); torroes(((-.38, -.24, .10), (-.18, -.40, .07), (.24, -.30, .08)))
    else:
        pau_seco([(-1.10, .10, .20), (-1.0, .10, .22), (-.2, .02, .24), (.60, -.06, .21), (1.05, -.10, .19)], [.21, .235, .21, .17, .13], segs=9); [pau_seco(p, r, c, 6, 'galho') for p, r, c in (([(.42, -.05, .32), (.62, .06, .70), (.92, .08, .98)], [.075, .055, .022], 'seco_pau'), ([(.95, -.10, .20), (1.20, -.16, .40), (1.32, -.18, .66)], [.075, .05, .02], 'seco_pau'), ([(.0, -.06, .32), (-.06, -.30, .52), (-.02, -.42, .76)], [.06, .042, .018], 'seco_pau2'))]
        [pau_seco([(-1.05, .10, .22), (-1.22, .10 + .22 * math.cos(a), .24 + .22 * math.sin(a)), (-1.34, .10 + .36 * math.cos(a), max(.03, .24 + .38 * math.sin(a)))], [.09, .06, .022], 'seco_pau2', 5, 'raiz') for a in (.3, 1.4, 2.6, 4.0, 5.4)]; rachas([[(-.75, 0, .20), (-.40, 0, .25), (-.10, 0, .20), (.25, 0, .24)]]); torroes(((-1.0, -.30, .12), (-1.35, -.12, .09), (.30, -.34, .07)))


def seco_pedra(k):
    """Pedra de massa seca partida: os cacos se afastaram um dedo."""
    esc, sem_, r = (((1.15, .95, .80), ((-.12, -.05, .1), (.16, .02, .12), (.02, .14, .2)), .34), ((1.0, .9, 1.05), ((-.10, 0, .30), (.12, -.05, .10), (-.08, -.06, .05), (.08, .12, .2)), .36), ((1.35, .95, .55), ((-.24, 0, .08), (.0, .05, .1), (.24, -.03, .08)), .33))[k]
    ob = mole('pedra', 'seca', lambda g: g.bola(r, (0, 0, r * esc[2] * .55), esc, quad=.86, irr=.05), 150, .05); p = lista(ob)[0]; meio = p.v.mean(0); g = random.Random(k); novos = []
    for c in fraturar(p, sem_, 'miolo_seco', .012): d = c.v.mean(0) - meio; d = d / (np.linalg.norm(d) + 1e-6); novos.append(c.mover(Matrix.Translation(V((d[0], d[1], 0)) * .035) @ Matrix.Translation(V(c.v.mean(0))) @ Euler([R(g.uniform(-5, 5)) for _ in range(3)]).to_matrix().to_4x4() @ Matrix.Translation(-V(c.v.mean(0)))))
    REG[ob.name] = novos; torroes([(.42 * math.cos(a) * esc[0], .42 * math.sin(a), s) for a, s in ((3.6 + k, .075), (4.6 + k, .095), (5.6 + k, .06))])


def seco_moita():
    """Bola de galho seco, torcida."""
    rn = random.Random(6)
    for i in range(12): a = i * 2 * math.pi / 12 + rn.uniform(-.2, .2); h = rn.uniform(.34, .60); r = rn.uniform(.26, .42); tubo([(.05 * math.cos(a), .05 * math.sin(a), -.02), (r * .7 * math.cos(a), r * .7 * math.sin(a), h * .55), (r * math.cos(a + .35), r * math.sin(a + .35), h), (r * .55 * math.cos(a + .9), r * .55 * math.sin(a + .9), h * 1.12)], [.036, .028, .020, .008], ('seco_pau2', 'seco_pau', 'miolo_seco')[i % 3], 4, 'galho')
    torroes(((.0, -.10, .12), (.20, -.26, .07), (-.26, -.16, .08)))


# ------------------------------------------------------------------ gerar
_a = dict(torto=.012)
ESTACOES = {f'{n}_{e}': ((lambda f=f, e=e: f(e)), lim, dict(aj), alc) for n, f, lim, aj, alc in (('Arvore', arvore, 2000, _a, 1.), ('Mangueira', mangueira, 2100, _a, 1.), ('Ipe', ipe, 2000, _a, 1.), ('Arbusto', arbusto, 600, dict(minimo=5), .6), ('Tufo', tufo, 100, dict(minimo=5), .2)) for e in E4}
ESTACOES |= {
    'Petala': (lambda: fina('ipe_rosa2', [(.055, 0), (.02, .038), (-.035, .030), (-.050, 0), (-.035, -.030), (.02, -.038)], .5), 40, dict(minimo=5), .05, 'solta'), 'Folha_cai': (lambda: fina('copa_outono', [(.085, 0), (.030, .042), (-.040, .034), (-.075, 0), (-.040, -.034), (.030, -.042)], .45), 40, dict(minimo=5), .05, 'solta'),
    'Lago_grande': (lago_grande, 1200, dict(minimo=5), .3), 'Ponte': (ponte, 1050, dict(minimo=5, torto=.0, aresta=1.), .4), 'Nascente': (nascente, 1400, dict(minimo=5), .5), 'Rochedo': (rochedo, 700, dict(minimo=5), .7), 'Barranco': (barranco, 1100, dict(minimo=5), .5), 'Barranco_capa': (barranco_capa, 800, dict(minimo=5), .3),
    'Taboa': (taboa, 500, dict(minimo=5), .3), 'Poca': (poca, 400, dict(minimo=5), .3), 'Fardo_redondo': (fardo_redondo, 700, dict(minimo=5), .5), 'Carroca': (carroca, 700, dict(minimo=5, torto=.0), .4), 'Tronco_caido': (tronco_caido, 500, dict(minimo=5), .4), 'Largo': (largo, 700, dict(minimo=5), .2)}
SECA = {'Seco_chao': (seco_chao, 200, dict(minimo=5), .06), **{f'Seco_tronco_{k}': ((lambda k=k: seco_tronco(k)), 700, dict(minimo=5), .7) for k in range(4)}, **{f'Seco_pedra_{k}': ((lambda k=k: seco_pedra(k)), 700, dict(minimo=5), .35) for k in range(3)}, 'Seco_moita': (seco_moita, 500, dict(minimo=5), .3), 'Seco_rachado': (seco_rachado, 700, dict(minimo=5), .08)}
ARQUIVOS = {'estacoes': ESTACOES, 'terra_seca': SECA}


def principal(a):
    val = lambda n: a[a.index(n) + 1] if n in a else None; so = val('--so'); so = so and so.split(',')
    for q in [x for x in a if x in ARQUIVOS] or list(ARQUIVOS): gerar_glb(q, ARQUIVOS[q], so, val('--saida'), CORES)


if __name__ == '__main__': principal(sys.argv[1:])
