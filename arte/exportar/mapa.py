"""Mapa jogavel: escreve jogo/arte/fazenda.json. Tudo em metros da Godot (x para a direita, z para perto da camera).

O mapa vai de -16 a 16 em x e de -12 a 12 em z. Fora disso e so moldura, para a camera nunca ver o fim do mundo.
"""
import json, math, os, random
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


def dentro(x, z, pol):
    c = False
    for (x1, y1), (x2, y2) in zip(pol, pol[1:] + pol[:1]):
        if (y1 > z) != (y2 > z) and x < (x2 - x1) * (z - y1) / (y2 - y1) + x1: c = not c
    return c


def em(x, z, r, m=0): return r[0] - m < x < r[1] + m and r[2] - m < z < r[3] + m
def no_caminho(x, z, m): return any(dentro(x + dx, z + dz, CAMINHO) for dx in (-m, 0, m) for dz in (-m, 0, m))


def montar():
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


def principal():
    d = montar(); arq = os.path.join(SAIDA, 'fazenda.json')
    with open(arq + '.tmp', 'w') as f: f.write('{"instancias": [\n' + ',\n'.join(json.dumps(i) for i in d['instancias']) + '\n],\n"personagem": %s,\n"vaca": %s}\n' % (json.dumps(d['personagem']), json.dumps(d['vaca'])))
    os.replace(arq + '.tmp', arq); q = {}
    for i in d['instancias']: q[i['peca']] = q.get(i['peca'], 0) + 1
    print('fazenda.json:', len(d['instancias']), q)


if __name__ == '__main__': principal()
