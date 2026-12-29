"""O cata-vento da casa e as pecas de limpar terreno (vao em fazenda.glb, gerado por fazenda.py), com os pontos em obras.json.

`Fita` serve para toda arvore de pe, porque o tronco e o mesmo em todas e nas quatro estacoes; `Fita_<Peca>` e a do tronco caido e a do rochedo.
Cada uma tem a mesma origem, o mesmo giro e a mesma escala da peca que ela marca: e so por no mesmo lugar.
"""
from casas import *
from casas import CORES as CORES_CASAS
import estacoes
from estacoes import rochedo, tronco, tronco_caido
import json

CORES = dict(estacoes.CORES, coral='#F0694F', coral2='#D9503A', toco='#8A5B3C', cerne='#EBC48C', cerne2='#CF9A60', broto='#7CC24A', galo='#F8EAD0', galo_asa='#E0A04B', galo_rabo='#4A8CC9', galo_rabo2='#2F6FA8', galo_rabo3='#3FA796', crista='#E2463F', bico='#F5A92E', casca_lenha='#8A5B3C', casca_lenha2='#A06C45', pedra_a='#AAB0B4', pedra_b='#8E969C', pedra_c='#C2C6C6')
ALTO_GALO = 2.12


# ------------------------------------------------------------------ cata-vento
def letra(pts, M): tubo([M @ V((x, 0, z)) for x, z in pts], .046, 'creme', 5, 'letra', True)


def catavento_poste():
    """Monte de pedra com flor, poste torto e a cruz dos quatro lados. As letras olham para a camera; N e para cima do mapa."""
    p = [(.0, -.30, .20), (.27, -.16, .19), (.30, .14, .18), (.05, .30, .20), (-.24, .20, .19), (-.30, -.10, .20)]; ps = [pedrinha(r, (x, y, r * .55), ('pedra_a', 'pedra_b', 'pedra_c')[i % 3], i + 3, (1, 1, .80)) for i, (x, y, r) in enumerate(p)] + [pedrinha(.20, (0, 0, .30), 'pedra_a', 11, (1, 1, .8))]; soltar(ps, 'pedras')
    tubo([(0, 0, .15), (.015, 0, .70), (-.012, 0, 1.30), (0, 0, ALTO_GALO - .06)], [.100, .090, .080, .070], 'madeira2', 8, 'poste', True); g = G_('ouro', 'cubo'); g.cone(.095, .095, .10, (0, 0, 1.40), segs=8); g.cone(.075, .050, .07, (0, 0, ALTO_GALO - .10), segs=8); g.fim(bevel=.015)
    h = 1.45; b = G_('azul', 'bracos'); b.membro((-.50, 0, h), (.50, 0, h), .036, segs=6); b.membro((0, -.44, h), (0, .44, h), .036, segs=6); b.fim(); k = .150
    N = [[(-.78, -1), (-.78, 1)], [(-.78, .95), (.78, -.95)], [(.78, -1), (.78, 1)]]; S = [(.75, .62), (.20, 1), (-.55, .85), (-.60, .25), (.55, -.25), (.60, -.85), (-.15, -1), (-.78, -.62)]; L = [(-.6, 1), (-.6, -1), (.7, -1)]; O = [(.85 * math.cos(a), math.sin(a)) for a in np.arange(10) * math.pi / 4.5 + .3]
    for t, x, y in (*((n, 0, .60) for n in N), (S, 0, -.58), (L, .66, 0), (O, -.66, 0)): letra([(k * a, k * b) for a, b in t], aqui(x, y, h, -34))      # o N em tres paus: na quina fechada o rolinho murcha
    for x, y, c in ((.16, -.40, 'flor'), (-.20, -.34, 'branco'), (.42, -.02, 'amarelo'), (-.42, .10, 'flor')): florzinha((x, y, .24), .075, c, Euler((R(26), 0, 0)).to_matrix().to_4x4())
    bolinhas('verde_folha', [((.24, -.36, .10), .11, (1.2, .9, .7)), ((-.36, -.30, .09), .12, (1.2, .9, .7)), ((.44, .10, .09), .10, (1, 1, .7))], 'folhas')


def catavento_galo():
    galo_da_seta(); crescer(1.22)


def crescer(k):
    for o in B.COL.objects:
        for p in REG.get(o.name, ()): p.v = np.asarray(p.v) * k


def galo_da_seta():
    """O galo em cima da seta. Origem no eixo; no giro 0 a seta aponta para +Z da Godot (para baixo no mapa). Rabo grande atras do eixo, como manda o vento."""
    s = G_('ouro', 'seta'); s.membro((0, .52, .06), (0, -.46, .06), .034, segs=6); s.cone(.135, .010, .24, (0, -.46, .06), (90, 0, 0), segs=8); s.cone(.075, .055, .14, (0, 0, -.06), segs=8); s.fim(bevel=.012)
    for a in (-1, 1): placa('ouro', [(0, -.02), (.15, .08), (.15, .24), (0, .14)], Matrix.Translation((0, .40, .06)) @ Matrix.Rotation(R(-90), 4, 'X') @ Matrix.Scale(a, 4, (1, 0, 0)), .012, .022, .012, nome='pena_seta') if a > 0 else None
    # corpo de barco, peito para a frente, pescoco e cabeca
    mole('galo', 'galo', lambda g: (g.bola(.21, (0, .02, .33), (.86, 1.25, .95), irr=0), g.bola(.16, (0, -.13, .42), (.90, .95, 1.1), irr=0), g.membro((0, -.15, .44), (0, -.19, .66), .125, .095), g.bola(.115, (0, -.21, .72), irr=0), g.membro((0, .16, .38), (0, .28, .50), .13, .09)), 190, .035)
    q = G_('bico', 'pe_galo'); q.membro((0, .01, .06), (0, .01, .18), .035, segs=5); q.fim()
    mole('crista', 'crista', lambda g: [g.bola(r, (0, y, z), (.62, 1, 1.15), irr=0) for y, z, r in ((-.28, .835, .050), (-.21, .870, .062), (-.13, .840, .052), (-.21, .82, .06))], 60, .025); g = G_('crista', 'barbela'); g.bola(.042, (0, -.300, .620), (.8, .7, 1.4), irr=0); g.fim(); b = G_('bico', 'bico'); b.cone(.050, .008, .12, (0, -.305, .715), (96, 0, 0), segs=6); b.fim(bevel=0)
    o = G_('carvao', 'olho'); [o.bola(.024, (k * .093, -.262, .755), (.6, .9, 1.2), irr=0) for k in (-1, 1)]; o.fim(); tipo(e_ob('olho')); w = G_('galo_asa', 'asa'); [w.bola(.13, (k * .165, .07, .41), (.40, 1.20, .72), (-24, 0, 0), irr=0) for k in (-1, 1)]; w.fim()
    # rabo: cinco penas em arco, abertas para os lados para aparecerem tambem de frente e de cima
    for i, (lado, ab, l, c) in enumerate(((0, 0, 1.0, 'galo_rabo'), (.55, .10, .92, 'galo_rabo3'), (-.55, .10, .92, 'galo_rabo3'), (1., .17, .76, 'galo_rabo2'), (-1., .17, .76, 'galo_rabo2'))):
        tubo(curva_([(lado * .04, .20, .44), (lado * .12, .36 * l, .44 + .34 * l), (lado * .24, .56 * l, .44 + .40 * l), (lado * .30, .70 * l, .44 + .20 * l)], 6), [.050, .068, .078, .076, .060, .026], c, 6, 'rabo', True)


def curva_(P, n): import casas_familia; return casas_familia.curva(P, n)


# ------------------------------------------------------------------ limpar o terreno
def contorno(P):
    """Fecho convexo no plano: fita esticada nao entra nas reentrancias."""
    P = sorted(set(P)); meia = lambda Q: __import__('functools').reduce(lambda h, p: (lambda f: f(f, h) + [p])(lambda f, h: f(f, h[:-1]) if len(h) > 1 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]) <= 1e-9 else h), Q, []); return meia(P)[:-1] + meia(P[::-1])[:-1]


def cinta(bv, centro, eixo, raio_, larg, cor_, borda, n=14, vale=None, folga=.014):
    """Faixa esticada em volta de uma peca, medida por raios que vem de fora. Devolve os pontos do meio e as normais. `vale` larga o que fica embaixo do chao."""
    e = V(eixo).normalized(); u = e.orthogonal().normalized() if abs(e.z) < .9 else V((1, 0, 0)); u = (u - e * u.dot(e)).normalized(); w = e.cross(u); C0 = V(centro); P = []
    for k in range(72):
        a = 2 * math.pi * k / 72; d = u * math.cos(a) + w * math.sin(a); m = 0
        for s in np.linspace(-.5, .5, 7):
            o = C0 + e * s * larg; c = bv.ray_cast(o + d * raio_ * 3, -d)[0]; m = max(m, (c - o).dot(d) if c else 0)
        if m: P.append((round((m + folga) * math.cos(a), 4), round((m + folga) * math.sin(a), 4)))
    H = contorno(P); area = lambda i: abs((H[i][0] - H[i - 1][0]) * (H[(i + 1) % len(H)][1] - H[i - 1][1]) - (H[i][1] - H[i - 1][1]) * (H[(i + 1) % len(H)][0] - H[i - 1][0]))
    while len(H) > n: H.pop(min(range(len(H)), key=area))         # fica a quina de verdade
    N = []; v, t, tons = [], [], []; m = len(H)
    for i in range(m):
        p, q, z = H[i - 1], H[i], H[(i + 1) % m]; d = (V((q[1] - p[1], p[0] - q[0])).normalized() + V((z[1] - q[1], q[0] - z[0])).normalized()).normalized(); N.append((u * d[0] + w * d[1]).normalized())
    M = [C0 + u * p[0] + w * p[1] for p in H]
    for c, d in zip(M, N): v += [tuple(c + e * h * larg + d * f) for h, f in ((-.5, -.05), (-.5, .004), (-.30, .014), (.30, .014), (.5, .004), (.5, -.05))]
    for k in range(m):
        j = (k + 1) % m
        if vale and not (vale(M[k]) and vale(M[j])): continue
        for q in range(5): a, b = k * 6 + q, j * 6 + q; t += [(a, b, b + 1), (a, b + 1, a + 1)]; tons += [borda if q in (1, 3) else cor_] * 2
    A = np.array(v); x = t[4]; f = np.cross(A[x[1]] - A[x[0]], A[x[2]] - A[x[0]]); t = t if f @ np.array(N[x[0] // 6]) > 0 else [y[::-1] for y in t]; p = por_malha(A, t, cor_, 'faixa', 0, 60); p.cor = np.array([cor(c) for c in tons]); soltar([p], 'faixa'); return M, N


def laco(M, r=.17, cor_='coral', cor2='coral2', ponta=.34):
    """Laco gordo de presente: duas alcas de massa com o vao escuro, o no e as pontas caidas. M: no plano da peca, frente = -Y."""
    g = G_(cor_, 'alca_laco'); h = G_(cor2, 'vao_laco')
    for s in (-1, 1):
        g.bola(r * .62, (s * r * .74, -.045, r * .16), (1.18, .34, .74), (0, -s * 20, 0), M=M, irr=0); h.bola(r * .30, (s * r * .84, -.045 - r * .155, r * .19), (1.35, .34, .62), (0, -s * 20, 0), M=M, irr=0)
        q = [(s * .015, -.03), (s * (.085 + ponta * .10), -ponta * .30), (s * (.10 + ponta * .38), -ponta * .84), (s * (.03 + ponta * .28), -ponta * .76), (s * (-.02 + ponta * .18), -ponta * .98), (s * -.02, -ponta * .3)]; v = [tuple(M @ V((x, -.035 - .03 * (z < -.1), z))) for x, z in q]; t = [(0, i, i + 1) for i in range(1, 5)]; n = np.cross(np.subtract(v[1], v[0]), np.subtract(v[2], v[0])) @ np.array(M.to_3x3() @ V((0, -1, 0))); soltar([por_malha(v, t if n > 0 else [x[::-1] for x in t], cor_, 'ponta_laco', 0, 60)], 'ponta_laco')
    g.bola(r * .30, (0, -.07, r * .02), (1.05, .8, 1.1), M=M, irr=0); g.fim(); h.fim()


def medir(faz, so=''):
    """Monta a peca que vai ser amarrada, guarda a superficie dela e limpa a mesa."""
    faz(); obs = [o for o in B.COL.objects if o.name in REG]; bv = arvore_bvh([o for o in obs if o.name.startswith(so)])
    for o in obs: del REG[o.name]; bpy.data.objects.remove(o)
    return bv


def fita(nome):
    """O laco fica do lado da camera, virado um pouco para o ceu, que e de onde ela olha."""
    if nome == 'Tronco_caido':
        P, N = cinta(medir(tronco_caido, 'tronco'), (.12, -.01, .25), (1, -.08, 0), .24, .16, 'coral', 'creme', 14, lambda p: p.z > -.02); i = max(range(len(P)), key=lambda k: N[k].z - N[k].y); laco(Matrix.Translation(P[i] - V((0, .0, 0))) @ Matrix.Rotation(R(-48), 4, 'X'), .23, ponta=.28); return
    if nome == 'Rochedo':
        P, N = cinta(medir(rochedo), (.02, .02, .50), (.05, .0, 1), 1.0, .17, 'coral', 'creme', 18, folga=.022); laco(aqui(-.05, frente_de(P, -.05) - .02, .52, -24), .30, ponta=.42); return
    P, N = cinta(medir(lambda: tronco('galho')), (.015, 0, .47), (.03, 0, 1), .2, .14, 'coral', 'creme', 12); laco(aqui(.01, frente_de(P, .01) - .02, .48, -22), .235, ponta=.33)


def frente_de(P, x):
    """O y da faixa, do lado da camera, neste x."""
    m = len(P); return min(P[i].y + (P[(i + 1) % m].y - P[i].y) * (x - P[i].x) / (P[(i + 1) % m].x - P[i].x) for i in range(m) if (P[i].x - x) * (P[(i + 1) % m].x - x) < 0)


def toco():
    """O que fica da arvore cortada: raiz, cerne claro com os aneis e um broto teimoso."""
    n = 14; f = [1 + .11 * math.cos(3 * 2 * math.pi * i / n + .5) + .03 * math.sin(i * 4.1) for i in range(n)]; v = []
    for r, z, k in ((.35, -.01, 1.5), (.262, .085, .9), (.235, .22, .5), (.238, .275, .4)): v += [(r * (1 + (f[i] - 1) * k) * math.cos(2 * math.pi * i / n), r * (1 + (f[i] - 1) * k) * math.sin(2 * math.pi * i / n), z + .02 * math.sin(i * 1.7) * (z > .2)) for i in range(n)]
    soltar([por_malha(v, [x for j in range(3) for i in range(n) for q in [(i + 1) % n] for x in ((j * n + i, j * n + q, (j + 1) * n + q), (j * n + i, (j + 1) * n + q, (j + 1) * n + i))], 'toco', 'toco', 0, 60)], 'toco'); T_ = aqui(0, 0, .288, 4, -3)
    for r, c, z in ((.225, 'cerne', .0), (.165, 'cerne2', .006), (.128, 'cerne', .011), (.070, 'cerne2', .016), (.038, 'cerne', .020)): gira([(0, z + .004), (r, z)][::-1], c, T_, 11, 'aneis', 180)
    M = aqui(.20, -.16, .12); tubo([M @ V((0, 0, 0)), M @ V((.03, -.03, .13)), M @ V((.02, -.04, .24))], [.020, .016, .012], 'broto', 4, 'broto'); g = G_('broto', 'folhinha'); [g.bola(.062, M @ V((.02 + a * .06, -.04, .26 + b)), (1.25, .55, .5), (0, -a * 30, 0), irr=0) for a, b in ((-1, .0), (1, .02))]; g.fim()
    bolinhas('limo', [((-.24, -.12, .06), .085, (1.2, 1, .7))], 'limo')


def tora(a, b, r, cor_, ponta=True, i=0):
    """Tora curta: casca com torcao leve e os dois cortes claros."""
    a, b = V(a), V(b); tubo([a, a.lerp(b, .5) + V((0, 0, .008)), b], [r, r * 1.05, r * .96], cor_, 8, 'tora'); d = (b - a).normalized(); Q_ = d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    for p, s in ((a, -1), (b, 1)):         # o corte de tras so tem a tampa
        M = Matrix.Translation(p) @ Q_ @ (Matrix.Rotation(math.pi, 4, 'X') if s < 0 else Matrix()); gira([(r, 0), (r * .86, .012), (0, .016)] if s < 0 else [(r * .96, 0), (0, .012)], 'cerne', M, 8, 'corte', 60)
        if s < 0: gira([(r * .50, .018), (0, .022)], 'cerne2', M, 8, 'anel_corte', 180)


def pilha_madeira():
    """Seis toras empilhadas com o corte virado para a camera, entre duas estacas."""
    for i, (x, z, r, d, k) in enumerate(((-.27, .115, .118, 0, 0), (-.02, .110, .112, .03, 1), (.23, .115, .118, -.02, 0), (-.15, .305, .108, .02, 1), (.11, .310, .114, -.03, 0), (-.02, .495, .106, .01, 1))): tora((x, -.36 + d, z), (x + .01, .34 + d, z), r, ('casca_lenha', 'casca_lenha2')[k], i=i)
    [tubo([(s * .42, y, 0), (s * .435, y, .40)], .034, 'madeira', 5, 'estaca', True) for s in (-1, 1) for y in (-.20, .22)]
    bolinhas('broto', [((.36, -.42, .04), .06, (1.4, .8, .6))], 'folha')


def pilha_pedra():
    """Monte de pedra quebrada, com a maior em cima."""
    q = [(-.26, -.16, .20), (.02, -.26, .19), (.28, -.14, .20), (.26, .16, .21), (-.02, .24, .20), (-.28, .13, .19), (0, 0, .20)]; ps = [pedrinha(r, (x, y, r * .60), ('pedra_a', 'pedra_b', 'pedra_c')[i % 3], i + 5, (1, 1, .82)) for i, (x, y, r) in enumerate(q)] + [pedrinha(r, (x, y, z), c, s, (1, 1, .86)) for x, y, z, r, c, s in ((-.12, -.04, .34, .18, 'pedra_c', 21), (.14, .04, .33, .17, 'pedra_b', 22), (.01, .0, .50, .15, 'pedra_a', 23))] + [pedrinha(.07, (.40, -.34, .04), 'pedra_c', 31), pedrinha(.06, (-.42, -.32, .035), 'pedra_a', 32)]; soltar(ps, 'pedras')


def principal_pontos(saida):
    d = {'Catavento_poste': dict(galo=[0., ALTO_GALO, 0.])}
    with open(os.path.join(saida, 'obras.json'), 'w') as f: json.dump(d, f, indent=1); f.write('\n')


MOLDE = dict(minimo=5, aresta=1.3, torto=.0, variar=.03)
PECAS = {'Catavento_poste': (catavento_poste, 1000, MOLDE, .25, 'chao'), 'Catavento_galo': (catavento_galo, 900, MOLDE, .16, 'solta'), 'Toco': (toco, 300, MOLDE, .2, 'chao'), 'Pilha_madeira': (pilha_madeira, 600, MOLDE, .2, 'chao'), 'Pilha_pedra': (pilha_pedra, 300, MOLDE, .2, 'chao'),
         'Fita': (lambda: fita('Arvore'), 300, MOLDE, .12, 'solta'), 'Fita_Tronco_caido': (lambda: fita('Tronco_caido'), 300, MOLDE, .12, 'solta'), 'Fita_Rochedo': (lambda: fita('Rochedo'), 360, MOLDE, .12, 'solta')}
