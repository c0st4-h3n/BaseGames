"""Mapa jogavel: escreve jogo/arte/fazenda.json. Tudo em metros da Godot (x para a direita, z para perto da camera).

O mapa inteiro vai de -32 a 32 em x e de -24 a 24 em z. No meio, de -16 a 16 e de -12 a 12, fica a fazenda do comeco (`fazenda`), que nunca muda
de lugar. Em volta, as 8 terras: cada uma e um desenho de letras em TERRAS, mais os marcos dela em MARCOS. Fora dos 64 x 48 e so moldura, para a
camera nunca ver o fim do mundo.
Cada instancia de terra traz `terra` e `quando`: "viva" (o que aparece depois de reviver) ou "seca" (o que se ve antes). Moldura nao tem nenhum dos dois.
"""
import json, math, os, random, re
AQUI = os.path.dirname(os.path.abspath(__file__)); SAIDA = os.path.normpath(os.path.join(AQUI, '..', '..', 'jogo', 'arte'))
# contorno do caminho; fazenda.py faz a peca com ele
CAMINHO = [(-6.75, -3.92), (-5.45, -3.92), (-4.95, -3.22), (-3.95, -2.80), (-2.70, -2.86), (-1.30, -2.88), (-.55, -2.50), (-.22, -1.70), (-.20, -.75), (-.55, .35), (-.72, 1.8), (-.50, 3.5), (-.12, 5.3), (.22, 7.3), (.48, 9.6), (.68, 12.2), (.85, 15.2), (.95, 19),
           (-.75, 19), (-.85, 15.2), (-1.00, 12.2), (-1.20, 9.6), (-1.48, 7.3), (-1.85, 5.3), (-2.22, 3.5), (-2.36, 1.8), (-2.32, .45), (-2.75, -.62), (-3.85, -1.18), (-5.15, -1.72), (-6.15, -2.50), (-6.80, -3.25)]
CASA, CAIXOTE, LAGO, VACA, PERSONAGEM = (-6, -5.5), (-2, -3.5), (11.2, 8.0), (-10, 2.0, .75), (-1, -1)
LABORATORIO = (3, -5)                                              # centro do 2x2: quadrados x 2..4, z -6..-4
ROCA, MAQUINAS = (0, 9, -2, 5), (1, 11, -8, -3)                    # x0, x1, z0, z1: nada que barre
CONSTRUIR, ENTREGA = (-4, 8, -3, 0), (-4, 0, -6, -2)               # onde se constroi primeiro, e em volta do caixote (a esteira encosta nele)
LESTE, SUL, NORTE, OESTE = (11, 23, -2.4, 3.4), (-3.2, 3.2, 5, 18), (1.6, 4.9, -23, -7), (-23, -8.4, -4.4, -1.1)      # por onde o inimigo entra
LAMPIOES = [(-7.75, -3.35, 0), (4.65, -5.6, math.pi), (9.55, .0, math.pi)]
PASTO = (-14.2, -5.8, -.9, 5.7)
IPE, MANGA, ARV = 'Ipe', 'Mangueira', 'Arvore'
# arvores escolhidas a mao, dentro do mapa
ARVORES = [(-9.7, -5.0, MANGA, 1.0), (-12.8, -5.6, ARV, 1.1), (-3.1, -8.6, IPE, 1.05), (-9.2, -9.0, ARV, 1.1), (12.9, -5.0, IPE, 1.0), (13.9, 4.9, MANGA, .95), (-13.0, 4.2, ARV, .95), (-13.2, 9.2, IPE, .95), (6.2, -10.3, MANGA, 1.05), (0.2, -10.6, ARV, 1.1)]
ARBUSTOS = [(-8.6, -6.3, 1.1), (-3.6, -7.1, 1.0), (-2.7, -6.75, .75), (-11.6, -7.6, 1.0), (12.6, -7.4, 1.1), (12.4, -3.4, .8), (13.6, 9.8, 1.0), (9.3, 10.2, .8), (-6.3, 8.6, 1.0), (-9.8, 10.2, 1.1), (4.6, 10.6, .9), (14.3, 6.6, .9)]
PEDRAS = [(-9.6, -5.9, 1.0), (-4.6, 7.0, 1.2), (8.8, 7.1, 1.0), (13.0, 8.6, 1.3), (10.0, 9.7, .9), (12.1, -4.0, .9), (-11.8, 7.6, 1.2), (5.8, 8.6, .8), (-3.6, 1.6, .7), (-14.8, -6.6, 1.1)]


# ------------------------------------------------------------------ a fazenda do comeco
def dentro(x, z, pol):
    c = False
    for (x1, y1), (x2, y2) in zip(pol, pol[1:] + pol[:1]):
        if (y1 > z) != (y2 > z) and x < (x2 - x1) * (z - y1) / (y2 - y1) + x1: c = not c
    return c


def em(x, z, r, m=0): return r[0] - m < x < r[1] + m and r[2] - m < z < r[3] + m
def no_caminho(x, z, m): return any(dentro(x + dx, z + dz, CAMINHO) for dx in (-m, 0, m) for dz in (-m, 0, m))


def fazenda():
    """A fazenda do comeco, com a mata que ficava em volta dela. Nao mexa na ordem dos sorteios: os testes contam com cada arvore no lugar."""
    r = random.Random(27); L = []; cheio = []                       # cheio: circulos onde nao cabe mais nada
    def por(p, x, z, giro=0., e=1., raio=0., y=0): L.append(dict(peca=p, x=round(x, 3), y=round(y, 3), z=round(z, 3), giro=round(giro % (2 * math.pi), 4), escala=round(e, 3))); raio and cheio.append((x, z, raio))
    longe = lambda x, z, m: all(math.hypot(x - a, z - b) > c + m for a, b, c in cheio)
    por('Caminho_fazenda', 0, 0); por('Casa', *CASA); por('Caixote', *CAIXOTE); por('Laboratorio', *LABORATORIO); por('Lago', *LAGO, 0, 1.15)
    for x, z, g in LAMPIOES: por('Lampiao', x, z, g, 1, .3)
    cheio += [(-7.2, -5.5, 1.75), (-6, -5.5, 1.8), (-4.8, -5.5, 1.75), (-2.5, -3.5, .8), (-1.5, -3.5, .8), *((LABORATORIO[0] + a, LABORATORIO[1] + b, .75) for a in (-.5, .5) for b in (-.5, .5)), (LAGO[0] - 1.2, LAGO[1], 1.45), (LAGO[0], LAGO[1], 1.5), (LAGO[0] + 1.2, LAGO[1], 1.45), (VACA[0], VACA[1], .9)]
    # pasto: cerca em volta, com uma passagem de 4 m para o lado da casa e outra de quase 3 m ao norte
    x0, x1, z0, z1 = PASTO; n = 7; p = (x1 - x0) / n; k = p / 1.2
    def cerca(x, z, g): por('Cerca', x, z, g, k); [cheio.append((x + math.cos(g) * p * t, z - math.sin(g) * p * t, .22)) for t in (.1, .5, .9)]
    for i in range(n): cerca(x0 + i * p, z1, 0)
    for i in range(4): cerca(x0 + i * p, z0, 0)
    m = round((z1 - z0) / p); q = (z1 - z0) / m
    for i in range(m): cerca(x0, z0 + i * p, -math.pi / 2)
    for i in range(2): cerca(x1, z1 - (2 - i) * p, -math.pi / 2)
    por('Poste', x1, z1, 0, k); por('Poste', x0 + 4 * p, z0, 0, k)
    # arvores do mapa, depois a mata em volta
    for x, z, t, e in ARVORES: por(t, x, z, r.uniform(-.45, .45), e, 1.15 * e)
    livre = lambda x, z, m: not (em(x, z, LESTE, m) or em(x, z, SUL, m) or em(x, z, NORTE, m) or em(x, z, OESTE, m) or em(x, z, ROCA, m) or em(x, z, MAQUINAS, m) or em(x, z, CONSTRUIR, m) or em(x, z, ENTREGA, m) or em(x, z, PASTO, m * .3) or no_caminho(x, z, m * .6))
    def tentar(n, faixa, dist, faz):
        for _ in range(n):
            x, z = r.uniform(*faixa[:2]), r.uniform(*faixa[2:])
            if longe(x, z, dist): faz(x, z)
    def arvore(emin, emax, folga=.6):
        def f(x, z):
            if not livre(x, z, folga): return
            t = r.choices((ARV, MANGA, IPE), (6, 2, 1.5))[0]; e = r.uniform(emin, emax); por(t, x, z, r.uniform(-.5, .5), e, 1.0 * e)
        return f
    tentar(900, (-23, 23, -22.5, -11.2), 1.05, arvore(1.0, 1.35)); tentar(500, (-23, -14.9, -11.5, 13), 1.05, arvore(.95, 1.25)); tentar(500, (15.2, 23, -11.5, 13), 1.05, arvore(.95, 1.25))
    # ao sul, so arbusto e pedra perto do mapa; copa so la embaixo, para nao tapar quem anda
    tentar(160, (-23, -5.2, 14.6, 17.5), 1.5, arvore(.85, 1.05)); tentar(160, (5.2, 23, 14.6, 17.5), 1.5, arvore(.85, 1.05))
    for x, z, e in ARBUSTOS: por('Arbusto', x, z, r.uniform(0, 6.28), e, .6 * e)
    for x, z, e in PEDRAS: por('Pedra', x, z, r.uniform(0, 6.28), e, .42 * e)
    def mato(x, z):
        if not livre(x, z, .5): return
        if r.random() < .72: por('Arbusto', x, z, r.uniform(0, 6.28), r.uniform(.75, 1.25), .75)
        else: por('Pedra', x, z, r.uniform(0, 6.28), r.uniform(.8, 1.5), .55)
    for faixa, n in (((-22, 22, -15.5, -10.6), 120), ((-19, -14.4, -11, 13), 70), ((14.5, 19, -11, 13), 70), ((-22, 22, 11.2, 14.4), 110)): tentar(n, faixa, .45, mato)
    # mato rasteiro: em manchas, e ralo onde a pessoa vai plantar
    ondas = [(r.uniform(.25, .7), r.uniform(.25, .7), r.uniform(0, 6.28)) for _ in range(4)]; cor = [(r.uniform(-22, 22), r.uniform(-21, 16), c) for c in ('branca', 'rosa', 'amarela') * 9]
    def rasteiro(x, z):
        mancha = sum(math.sin(a * x + b * z + c) for a, b, c in ondas) / 4; dentro_ = em(x, z, (-16, 16, -12, 12)); obra = em(x, z, CONSTRUIR, .1) or em(x, z, ENTREGA, .1); ralo = obra or em(x, z, ROCA, .4) or em(x, z, MAQUINAS, .2)
        if no_caminho(x, z, .22) or not longe(x, z, .12): return
        if r.random() > (.55 if ralo else .92 + .6 * mancha if dentro_ else .6): return
        if r.random() < (0 if obra else .12 if ralo else .22):
            c = min(cor, key=lambda q: math.hypot(q[0] - x, q[1] - z))[2] if r.random() < .6 else r.choice(('branca', 'rosa', 'amarela'))
            for i in range(2 if ralo else 3):
                a = r.uniform(0, 6.28) + i * 2.1; xx, zz = x + math.cos(a) * r.uniform(.12, .24), z + math.sin(a) * r.uniform(.12, .24)
                por('Flor_leve_' + c, xx, zz, r.uniform(0, 6.28), r.uniform(1.0, 1.4))
            cheio.append((x, z, .28))
        else: por('Tufo', x, z, r.uniform(0, 6.28), r.uniform(.75, 1.35), .18)
    for i in range(-23, 23):            # um sorteio por metro quadrado, para ficar parelho
        for j in range(-21, 17): rasteiro(i + r.random(), j + r.random())
    return dict(instancias=L, personagem=list(PERSONAGEM), vaca=list(VACA))


# ------------------------------------------------------------------ as terras em volta
# Um desenho por terra, uma letra por metro quadrado, de cima para baixo. Ponto = livre.
# A arvore  M mangueira  I ipe  b arbusto  p pedra  t taboa
LETRAS = dict(A=ARV, M=MANGA, I=IPE, b='Arbusto', p='Pedra', t='Taboa')
AREAS = dict(sul=(-16, 12, 32, 12), leste=(16, -12, 16, 24), oeste=(-32, -12, 16, 24), norte=(-16, -24, 32, 12), sudeste=(16, 12, 16, 12), sudoeste=(-32, 12, 16, 12), nordeste=(16, -24, 16, 12), noroeste=(-32, -24, 16, 12))      # x, z, largura, altura
TERRAS = dict(
    # pomar dos dois lados e o largo no meio, onde o caminho da fazenda chega
    sul="""
A..b......b...............b...bA
M..............................M
..M...M...M...............M...bA
b..............................b
A..............................A
M...............................
A.M...M...M...............M....A
b..............................b
A..............................M
M.b.......b..............b.....A
A.A..b.A...Ab..........A..A..bA.
AbAMA.AbA.MAA.b........AbA.AMAbA""",
    # ipes em cima, o lago embaixo
    leste="""
..b..A.....b..AA
A...........A.bM
....I.....I....A
..............bA
b.......I......M
...............A
..I.........b..A
..............Ab
................
................
................
................
................
................
...............b
..............bA
...............A
...............M
...............A
...............A
...............M
...............A
b.............bA
Ab..bA..A..b.AMA""",
    # campo aberto: cerca, fardo e uma mangueira sozinha
    oeste="""
AMAbA..A.bA...A.
MA..b.........b.
A...............
Ab..............
A..........M....
M...............
Ab.............b
A...............
................
................
................
................
................
Ab..............
A...............
M...............
A...............
Ab..............
A...............
M...............
Ab..............
A..............b
MA.b.........b..
AAMbA.bA..AbA.MA""",
    # a mata: fechada em cima e nos lados, com duas clareiras
    norte="""
AMAAAIA.AMA.AA.AM.....AAMA.AIAMA
MAbAA.bAA.bM.A.bA.....MbA.AbA.AM
A.bA..A.b.A...A.b.....AbA..A.bAA
bA.A..........A.......A.b....AbA
AA............b..............bAM
Mb..............A.....b.......AA
A..............Ab.....A.......bA
bA............b...............Ab
A..A...................b.....A.b
.A..b....A.............A......b.
A.b..A.......bA..........b....AA
..b......b...A..............b..b""",
    # baixada: poca, taboa e pouca arvore
    sudeste="""
...b..........bA
...............A
..............bM
.t.............A
...............b
...............A
...............M
..............bA
.....t.........A
b..............M
.b..b.b...b.bbAA
AMbbb.bbAb.bMbAM""",
    # dois degraus de terra
    sudoeste="""
Ab.............b
M...............
A...............
b...............
A...............
A...............
M..............b
Ab..............
A...............
M.b.............
AAb.b..b.b...bb.
AMbbAbb.bMbbb.bA""",
    # pedreira: rochedo e pedra solta
    nordeste="""
A.pAb.A.p..AbpAA
b..............M
.p........p....A
...............b
p..............A
...............p
...............A
...............b
...............A
p......p.......M
...............A
..b...........bA""",
    # a nascente, com ipes em volta
    noroeste="""
AMAbA.IA..AbA.MA
MA.b..........bA
Ab............I.
A...............
I..............b
A...............
Mb..............
A...............
A.............I.
bI..............
A...............
Ab...b....I..b..""")
# (peca, x, z, giro em graus, escala)
PONTE = 24.5
MARCOS = dict(
    sul=[('Largo', 0, 18, 0, 1), ('Fardo_redondo', -11.5, 16.5, 20, .9)],
    leste=[('Lago_grande', PONTE + .4, 7.0, 0, 1), ('Ponte', PONTE, 7.0, 0, 1), ('Taboa', 20.1, 5.2, 0, 1.1), ('Taboa', 20.4, 9.4, 40, 1), ('Taboa', 29.5, 9.5, 80, 1.15), ('Taboa', 27.4, 10.4, 10, .9), ('Pedra', 21.5, 4.5, 90, 1.1), ('Tronco_caido', 28.5, -8.5, 8, .95)],
    oeste=[('Fardo_redondo', -25.5, 5.5, 0, 1), ('Fardo_redondo', -21.5, 8.5, 90, 1), ('Fardo_redondo', -20.5, 4.5, 6, .92), ('Carroca', -25, 9.5, 0, 1), ('Fardo_redondo', -27.5, -6.5, 4, .95)],
    norte=[('Tronco_caido', -10.5, -17.5, 4, 1), ('Tronco_caido', 9.5, -18.5, 176, .95), ('Tronco_caido', -1.5, -21.5, -4, .9), ('Rochedo', -13.5, -13.5, 0, .75)],
    sudeste=[('Poca', 19, 16.5, 0, 1.1), ('Poca', 27, 15.5, 4, 1.2), ('Poca', 23, 21.0, 176, 1.05), ('Taboa', 28.5, 14.5, 30, 1.1), ('Taboa', 20.5, 17.5, 60, 1), ('Tronco_caido', 24.5, 12.5, 4, .85)],
    sudoeste=[(p, x, z, 0, 1) for x, z in ((-25.5, 15.5), (-21.5, 19.5)) for p in ('Barranco', 'Barranco_capa')] + [('Pedra', -20.5, 16.5, 0, 1.1), ('Pedra', -26.5, 20.5, 90, .9)],
    nordeste=[('Rochedo', 19.5, -21.5, 0, 1.08), ('Rochedo', 25.5, -17.5, 180, 1.12), ('Rochedo', 29.5, -21.5, 0, 1), ('Rochedo', 29.5, -13.5, 0, .95)],
    noroeste=[('Nascente', -25.5, -17.6, 0, 1), ('Taboa', -20.6, -15.8, 20, .9), ('Pedra', -28.5, -16.5, 0, 1), ('Tronco_caido', -20.5, -20.5, 5, .9)])
# cerca do campo: (x, z, para baixo?, quantas); no meio do quadrado, para fechar uma fila so
CERCAS = [(-29.5, 2.5, 0, 4), (-22.3, 2.5, 0, 4), (-29.5, 2.5, 1, 7), (-29.5, -8.5, 0, 5)]
MOLDURA = (11., 11., 8.5)           # metros de mata em volta: em cima, dos lados e embaixo
# o que cada peca vira na terra seca
SECA = {ARV: 'Seco_tronco_', MANGA: 'Seco_tronco_', IPE: 'Seco_tronco_', 'Arbusto': 'Seco_moita', 'Pedra': 'Seco_pedra_', 'Rochedo': 'Seco_pedra_', 'Fardo_redondo': 'Seco_moita', 'Tronco_caido': 'Seco_tronco_3', 'Largo': 'Largo', 'Ponte': 'Ponte', 'Cerca': 'Cerca', 'Barranco': 'Barranco', 'Barranco_capa': 'Barranco_capa'}
SEM_CHAO = {'Lago_grande': [(-2.75, 0, 2.3), (2.45, 0, 2.6), (-.4, 0, 1.5)], 'Largo': [(0, 0, 3.3), (2.3, 4.3, 1.2), (3.3, 6.2, 1.1), (3.8, 8, 1.1)], 'Nascente': [(-.1, -.4, 1.9), (1.9, 1.1, .9), (3.3, 2.0, .9)], 'Poca': [(0, 0, 1.25)], 'Barranco': [(a, 0, .95) for a in range(-4, 5)], 'Rochedo': [(0, 0, 1.0)], 'Fardo_redondo': [(0, 0, .7)], 'Carroca': [(0, 0, .8)], 'Tronco_caido': [(-.6, 0, .5), (.6, 0, .5)], 'Ponte': [], 'Barranco_capa': []}


def terras(L, beira):
    """Acrescenta as 8 terras, vivas e secas. `beira`: o que ja encostava na fazenda pelo lado de fora fica onde estava."""
    for nome, (x0, z0, larg, alt) in AREAS.items():
        linhas = TERRAS[nome].split(); assert len(linhas) == alt and all(len(l) == larg for l in linhas), (nome, [len(l) for l in linhas]); cheio = []; k = 0; s = random.Random(nome)
        def por(p, x, z, giro=0., e=1., quando='viva'): L.append(dict(peca=p, x=round(x, 3), y=0, z=round(z, 3), giro=round(giro % (2 * math.pi), 4), escala=round(e, 3), terra=nome, quando=quando))
        def seco(p, x, z, giro, e):
            nonlocal k
            if p == 'Lago_grande': [por('Seco_rachado', x + a, z + b, g, c, 'seca') for a, b, g, c in ((-3.05, -.15, .2, 1.45), (.35, .15, 3.0, 1.35), (3.35, -.25, .1, 1.35), (-1.2, 2.2, 1.6, .8), (2.0, 2.35, .4, .85))]; return
            if p == 'Poca': por('Seco_rachado', x, z, giro, e * .92, 'seca'); return
            if p == 'Nascente': [por('Seco_pedra_%d' % j, x + a, z + b, g, c, 'seca') for j, a, b, g, c in ((0, -.9, -1.2, 0, 2.0), (1, .5, -1.5, 1.4, 1.9), (2, 1.6, -1.0, .5, 1.5))]; por('Seco_rachado', x + .1, z + .35, .1, .95, 'seca'); por('Seco_rachado', x + 2.7, z + 1.7, 2.7, .7, 'seca'); return
            n = SECA.get(p)
            if not n: return
            if n == 'Seco_tronco_': n += str(s.choice((0, 0, 1, 1, 2, 3))); e *= s.uniform(.85, 1.0); giro = s.uniform(-.6, .6) + (math.pi if s.random() < .4 else 0)
            elif n == 'Seco_pedra_': n += str(s.randrange(3)); e *= 2.3 if p == 'Rochedo' else 1.0
            elif n == 'Cerca' and s.random() < .4: return        # da cerca sobrou pedaco
            k += 1; por(n, x, z, giro, e, 'seca')
        for i in beira:
            if x0 <= i['x'] < x0 + larg and z0 <= i['z'] < z0 + alt: por(i['peca'], i['x'], i['z'], i['giro'], i['escala']); seco(i['peca'], i['x'], i['z'], i['giro'], i['escala']); cheio.append((i['x'], i['z'], .6))
        for p, x, z, g, e in MARCOS[nome]: por(p, x, z, math.radians(g), e); seco(p, x, z, math.radians(g), e); cheio += [(x + a * math.cos(math.radians(g)) + b * math.sin(math.radians(g)), z - a * math.sin(math.radians(g)) + b * math.cos(math.radians(g)), c * e) for a, b, c in SEM_CHAO.get(p, [(0, 0, .45)])]
        if nome == 'oeste':
            for x, z, baixo, n in CERCAS:
                for i in range(n): g = -math.pi / 2 if baixo else 0.; a, b = (x, z + i * 1.2) if baixo else (x + i * 1.2, z); por('Cerca', a, b, g); seco('Cerca', a, b, g, 1); cheio += [(a + math.cos(g) * t, b - math.sin(g) * t, .3) for t in (.15, .6, 1.05)]
                por('Poste', a + (0 if baixo else 1.2), b + (1.2 if baixo else 0))
        for j, l in enumerate(linhas):
            for i, c in enumerate(l):
                if c == '.': continue
                p = LETRAS[c]; arv = p in (ARV, MANGA, IPE); q = .16 if arv else .03; x, z = x0 + i + .5 + s.uniform(-q, q), z0 + j + .5 + s.uniform(-q, q); g = s.uniform(-.45, .45) if arv else s.randrange(4) * math.pi / 2 + s.uniform(-.1, .1); e = s.uniform(.95, 1.18) if arv else s.uniform(.85, 1.12)
                if any(abs(x - b['x']) < 1.3 and abs(z - b['z']) < 1.3 for b in beira): continue
                por(p, x, z, g, e); seco(p, x, z, g, e); cheio.append((x, z, .45 if arv else .55))
        # mato rasteiro da terra viva, em manchas; e o capim seco, moita e chao rachado de antes
        for p, x, z, g, e in MARCOS[nome]:                       # capim e flor em cima do barranco
            if p == 'Barranco_capa':
                for a, q in ((-2.9, 'Tufo'), (-1.7, 'Flor_leve_branca'), (-1.5, 'Tufo'), (-.3, 'Tufo'), (.9, 'Flor_leve_amarela'), (1.15, 'Flor_leve_amarela'), (1.8, 'Tufo'), (2.9, 'Tufo')): L.append(dict(peca=q, x=round(x + a, 3), y=.89, z=round(z - .05 - .13 * math.sin(a * .95 + .4), 3), giro=round(s.uniform(0, 6.28), 4), escala=round(s.uniform(.9, 1.3), 3), terra=nome, quando='viva'))
        ondas = [(s.uniform(.25, .7), s.uniform(.25, .7), s.uniform(0, 6.28)) for _ in range(4)]; cor = [(s.uniform(x0, x0 + larg), s.uniform(z0, z0 + alt), c) for c in ('branca', 'rosa', 'amarela') * 3]; ralo = dict(oeste=1.15, norte=1.1, nordeste=.6, sul=.85).get(nome, .95); vazio = lambda x, z, m: all(math.hypot(x - a, z - b) > c + m for a, b, c in cheio)
        for j in range(alt):
            for i in range(larg):
                x, z = x0 + i + s.random(), z0 + j + s.random(); mancha = sum(math.sin(a * x + b * z + c) for a, b, c in ondas) / 4
                if vazio(x, z, .05) and s.random() < (.50 + .55 * mancha) * ralo:
                    if s.random() < .26:
                        c = min(cor, key=lambda q: math.hypot(q[0] - x, q[1] - z))[2]
                        for t in range(3): a = s.uniform(0, 6.28) + t * 2.1; por('Flor_leve_' + c, min(max(x + math.cos(a) * s.uniform(.12, .24), x0 + .02), x0 + larg - .02), min(max(z + math.sin(a) * s.uniform(.12, .24), z0 + .02), z0 + alt - .02), s.uniform(0, 6.28), s.uniform(1.0, 1.4))
                    else: por('Tufo', x, z, s.uniform(0, 6.28), s.uniform(.75, 1.35))
                if vazio(x, z, .25) and s.random() < .085: por('Tufo_outono', x, z, s.uniform(0, 6.28), s.uniform(.7, 1.1), 'seca')
        n = 0; soltos = []
        for _ in range(400):
            x, z = x0 + s.uniform(1.2, larg - 1.2), z0 + s.uniform(1.2, alt - 1.2); t = 'Seco_rachado' if n % 3 == 0 else 'Seco_pedra_%d' % s.randrange(3) if n % 3 == 1 else 'Seco_moita'; m = 1.35 if n % 3 == 0 else .4
            if n < larg * alt / 26 and vazio(x, z, m) and all(math.hypot(x - a, z - b) > c + m for a, b, c in soltos): por(t, x, z, s.uniform(-.4, .4) if n % 3 == 0 else s.uniform(0, 6.28), s.uniform(.7, 1.0), 'seca'); soltos.append((x, z, m)); n += 1


def moldura(L):
    """Mata em volta dos 64 x 48: copa encostada em copa. O jogo mostra tronco seco onde a terra vizinha ainda nao reviveu."""
    r = random.Random(64); cima, lado, baixo = MOLDURA; feitos = [(i['x'], i['z'], i['escala']) for i in L if i['peca'] in (ARV, MANGA, IPE) and (abs(i['x']) > 28 or abs(i['z']) > 20)]; novos = []
    for passo, dist, n in ((0, 1.02, 9000), (1, .8, 1500)):
        for _ in range(n):
            x, z = r.uniform(-32 - lado, 32 + lado), r.uniform(-24 - cima, 24 + baixo); fora = max(-32 - x, x - 32, -24 - z, z - 24)
            if fora < .75: continue
            # o corredor de cada vao continua mata adentro, ate sumir
            if (1.2 < x < 5.8 and -30 < z < -24) or (1.2 < x < 6.8 and 24 < z < 30) or (-3.8 < z < 2.8 and 32 < x < 38) or (-4.8 < z < .8 and -38 < x < -32): continue
            p = r.choices((ARV, MANGA, IPE), (6, 2.2, 1.3))[0] if passo == 0 else r.choice(('Arbusto', 'Arbusto', 'Pedra')); e = r.uniform(1.0, 1.35) if passo == 0 else r.uniform(.8, 1.25)
            if passo == 1 and fora > 4.5: continue
            if all(math.hypot(x - a, z - b) > dist * (e + c) for a, b, c in feitos): feitos.append((x, z, e if passo == 0 else .5)); novos.append(dict(peca=p, x=round(x, 3), y=0, z=round(z, 3), giro=round(r.uniform(-.5, .5) % 6.2832 if passo == 0 else r.uniform(0, 6.28), 4), escala=round(e, 3)))
    L += novos


# ------------------------------------------------------------------ a mesma conta da Grade do jogo, para conferir aqui
def barras():
    """Tamanhos do que barra, lidos de jogo/regras/mapa.gd: um lugar so para mudar."""
    t = open(os.path.join(AQUI, '..', '..', 'jogo', 'regras', 'mapa.gd')).read(); V2 = r'Vector2\(([-\d.]+), ([-\d.]+)\)'; b = lambda nome: re.search(r'const %s := \{(.*?)\n?\}\n' % nome, t, re.S).group(1); f = lambda a: (float(a[0]), float(a[1]))
    um = {n: [((0., 0.), f((x, y)))] for n, x, y in re.findall(r'"(\w+)": ' + V2, b('BARRA'))}
    for n, x, y in re.findall(r'"(\w+)": ' + V2, b('CENTRO')): um[n] = [(f((x, y)), um[n][0][1])]
    for n, l in re.findall(r'"(\w+)": \[(.*?)\],\n', b('PARTES'), re.S): v = [f(x) for x in re.findall(V2, l)]; um[n] = list(zip(v[::2], v[1::2]))
    return um, {n: f((x, y)) for n, x, y in re.findall(r'"(\w+)": ' + V2, b('SO_OBRA'))}


def fechados(inst, so_chao=False, vaca=None):
    """Quadrados (x, y) em que nao se constroi, ou em que nao se pisa."""
    um, obra = barras(); F = set()
    def fechar(cx, cz, mx, mz, g, folga):
        a = math.hypot(mx, mz) + 1; c, s = math.cos(g), math.sin(g)
        for y in range(math.floor(cz - a) + 12, math.floor(cz + a) + 13):
            for x in range(math.floor(cx - a) + 16, math.floor(cx + a) + 17):
                dx, dz = x - 15.5 - cx, y - 11.5 - cz
                if -16 <= x < 48 and -12 <= y < 36 and abs(dx * c - dz * s) - mx < folga and abs(dx * s + dz * c) - mz < folga: F.add((x, y))
    for i in inst:
        if i.get('quando') == 'seca' or ('terra' not in i and not (abs(i['x']) <= 16.01 and abs(i['z']) <= 12.01)): continue
        g, e = i['giro'], i['escala']; c, s = math.cos(g), math.sin(g); partes = um.get(i['peca'], []) + ([] if so_chao or i['peca'] not in obra else [((0., 0.), obra[i['peca']])])
        for (a, b), (mx, mz) in partes: fechar(i['x'] + (a * c + b * s) * (1 if i['peca'] == 'Cerca' else e), i['z'] + (-a * s + b * c) * (1 if i['peca'] == 'Cerca' else e), mx * e * (.9 if so_chao else 1), mz * e * (.9 if so_chao else 1), g, .12 if so_chao else .42)
    if vaca: fechar(vaca[0], vaca[1], *((.4, .8) if so_chao else (.5, .95)), vaca[2], .12 if so_chao else .42)
    return F


def tapar(L, vaca):
    """Buraco no meio da mata aonde ninguem chega vira moita."""
    F = fechados(L, True, vaca); chega = {(18, 13)}; fila = [(18, 13)]
    while fila:
        x, y = fila.pop()
        for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if -16 <= q[0] < 48 and -12 <= q[1] < 36 and q not in F and q not in chega: chega.add(q); fila.append(q)
    for x, y in sorted((x, y) for x in range(-16, 48) for y in range(-12, 36) if (x, y) not in F and (x, y) not in chega and not (0 <= x < 32 and 0 <= y < 24)):
        t = next(n for n, (a, b, l, h) in AREAS.items() if a <= x - 15.5 < a + l and b <= y - 11.5 < b + h)
        L.append(dict(peca='Arbusto', x=x - 15.5, y=0, z=y - 11.5, giro=round((x * 7 + y * 13) % 63 / 10, 4), escala=.9, terra=t, quando='viva'))


def montar():
    d = fazenda(); L = d['instancias']; na_fazenda = lambda i: abs(i['x']) <= 16 and abs(i['z']) <= 12; L2 = [i for i in L if na_fazenda(i)]
    beira = [i for i in L if not na_fazenda(i) and abs(i['x']) < 17 and abs(i['z']) < 13 and any(0 <= x < 32 and 0 <= y < 24 for x, y in fechados([dict(i, terra='x')]))]
    # o cata-vento esta onde a vaca ficava, reto, para o N apontar para cima do mapa; `vaca` continua enquanto regras/mapa.gd fechar o lugar por ela
    terras(L2, beira); tapar(L2, d['vaca']); moldura(L2); return dict(instancias=L2, personagem=d['personagem'], vaca=d['vaca'], catavento=[*d['vaca'][:2], 0.], lugares=dict(praca=[0, 18], portao=[0, 11]))


def principal():
    d = montar(); arq = os.path.join(SAIDA, 'fazenda.json')
    with open(arq + '.tmp', 'w') as f: f.write('{"instancias": [\n' + ',\n'.join(json.dumps(i, separators=(',', ':')) for i in d['instancias']) + '\n],\n' + ',\n'.join('"%s": %s' % (k, json.dumps(d[k])) for k in ('personagem', 'vaca', 'catavento', 'lugares')) + '}\n')
    os.replace(arq + '.tmp', arq); q = {}
    for i in d['instancias']: q[i['peca']] = q.get(i['peca'], 0) + 1
    print('fazenda.json:', len(d['instancias']), 'instancias,', round(os.path.getsize(arq) / 1024), 'KB', q)


if __name__ == '__main__': principal()
