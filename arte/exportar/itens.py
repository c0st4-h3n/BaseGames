"""Tudo que anda na esteira e vai na mochila, menos a colheita (itens.glb): `Item_<id>` de itens.json.

Na tela o item tem uns 40 pontos: uma silhueta, duas ou tres cores grandes e um enfeite que diz o que e (a frutinha no rotulo).
Nenhum repete a forma do outro; quem e chato vem tombado para a camera. Uns 0,32 m de altura, que e o que encosta na esteira.
Uso: python itens.py [--saida PASTA] [Nome Nome*]      (com nomes, gera so essas pecas: use outra pasta)
"""
import numpy as np
from massa import *
import massa
from fazenda import soltar, almofada
from plantas import CORES as CORES_PLANTAS, UMIDA, M_, cor, misto, polar, pedaco, degrade, folha, haste, conta, estrela, florzinha, espiga, OVAL, LAMINA, principal

VIDRO = .56         # vidro com coisa dentro: brilha quase como polido
CORES = dict(CORES_PLANTAS, rachadura='#3A2420', casca_ovo='#F6D3AE', casca_ovo2='#FFF0DC', palha1='#F0C860', palha2='#C98F35', leite='#FFFDF6', azul_leite='#3E86C8', la='#F3E2C6', la2='#D9BB8C', agulha='#4A8CC9',
             linho='#F7ECD8', corda2='#B9804A', oleo='#F4AE12', tampa_verde='#3F9550', queijinho='#F5CB72', queijinho2='#C9731F', pano='#76B2E3',
             massa_bolo='#E9B257', creme2='#FFF6E4', cereja='#C8102A', cereja2='#F0453A', massa_cenoura='#EE7F1F', chocolate='#4A2113', crosta='#D98F38', crosta2='#F0B860', mussarela='#FFD565', manjericao='#3F9B45',
             queijo='#FFCB45', queijo2='#E8951F', furo='#D98E1C', tecido='#E25A92', tecido2='#FFE3EC', papelao='#B98B52', molho='#C4170F', molho2='#E8402A', geleia='#A80E3E', dourado='#E9B030', suco='#4F2387', rolha='#D9A66C',
             melancia_suco='#E43A46', melancia_suco2='#FF7F7A', copo='#D3EEF3', compota='#F7B21C', roxo_doce='#7A3796', roxo_doce2='#A25BC0', papel_forma='#FFF1D8', pacote='#23A096', chip='#F08B2E', chip2='#8A2F62',
             pao='#D98A35', pao2='#F2B75E', miolo_pao='#FBE3B0', ferro='#6E8CA6', ferro2='#B4BFC9', papel_selo='#FFF6E2', ceu_selo='#5FB6DE', angola='#454B5E', barro='#CC7646', barro2='#E0936A', cupom='#FFC428', cupom2='#F29A1C', fio='#DB3A34', fio2='#F2695C',
             lata='#AAB5C0', t1='#F0694F', t2='#FFC93C', t3='#3FA9D6', nota='#7C55C8', nota2='#A583E6', trana='#F2CD6A', trana2='#C99437', apito='#F5A623', capa='#2F8F6B', capa2='#46B386', pagina='#FFF6E0', pergaminho='#F2DBA6', pergaminho2='#CDA567', tinta_x='#D9342B', mato='#7DBB62', rio='#5CBBD9',
             casca_lenha='#8A5B3C', casca_lenha2='#A06C45', cerne='#F0CB96', cerne2='#CF9A60', pedra_item='#AEB4B8', pedra_item2='#8F989F', pedra_item3='#C6CACA', tijolo='#CC6B45', tijolo2='#DE8259', tijolo3='#7E3A26')


def frente(p, sobe=0, gira=0):
    """Encaixe virado para a frente (-Y); +Y local e para cima. `sobe` tomba para o ceu."""
    return Matrix.Translation(p) @ Matrix.Rotation(R(90 - sobe), 4, 'X') @ Matrix.Rotation(R(gira), 4, 'Z')


def torno(perfil, n, c, M=None, faixas=None, onda=None, arco=None, corte=None, suave=52, alfa=None, nome='torno', i=0, esc=(1, 1), giro=0., luz=None):
    """Peca de torno: perfil = [(raio, altura)]. `faixas` = cor de cada anel; `onda` = {anel: (raio, altura)} que sobe e desce de vertice em vertice;
    `arco` = (de, ate) em graus, com o corte pintado pelas cores de `corte`; `luz` = brilho por ponto do perfil (degrade)."""
    M = M or Matrix(); onda = onda or {}; volta = arco is None; m = n if volta else n + 1; a0, a1 = (0, 360) if volta else arco; v, t, tons, vc, an = [], [], [], [], []
    for j, (r, z) in enumerate(perfil):
        if r < 1e-5: an.append([len(v)] * m); v.append(M @ V((0, 0, z))); vc.append(cor(c) * (luz[j] if luz else 1)); continue
        an.append(list(range(len(v), len(v) + m))); dr, dz = onda.get(j, (0, 0))
        for k in range(m): a = R(a0 + (a1 - a0) * k / n) + giro; s = 1 if k % 2 else -1; v.append(M @ V(((r + dr * s) * math.cos(a) * esc[0], (r + dr * s) * math.sin(a) * esc[1], z + dz * s))); vc.append(cor(c) * (luz[j] if luz else 1))
    for j in range(len(perfil) - 1):
        A_, B_ = an[j], an[j + 1]
        for k in range(n):
            q = (k + 1) % m
            for x in ((A_[k], A_[q], B_[q]), (A_[k], B_[q], B_[k])):
                if len(set(x)) == 3: t.append(x); tons.append(faixas[j] if faixas else c)
    ps = [pedaco(v, t, c, nome, i, suave, alfa=alfa, tons=None if luz else tons)]
    if luz: degrade(ps[0], vc)
    if not volta:
        for lado, k in ((1, 0), (-1, m - 1)):
            a = R((a0, a1)[k > 0]) + giro
            for j in range(len(perfil) - 1):
                (r0, z0), (r1, z1) = perfil[j], perfil[j + 1]
                if abs(z1 - z0) < 1e-4 and (r0 < 1e-5 or r1 < 1e-5): continue
                q = [M @ V((r * math.cos(a) * esc[0], r * math.sin(a) * esc[1], z)) for r, z in ((0, z0), (r0, z0), (r1, z1), (0, z1))]; f = [(0, 1, 2), (0, 2, 3)]; ps.append(pedaco(q, f if lado > 0 else [x[::-1] for x in f], (corte or [c] * 99)[j], 'corte', i * 20 + j + 10 * k, 60))
    return ps


def caixa(dim, M, c, bv=.02, alfa=None, nome='caixa', i=0, topo=(1, 1)):
    v, t, su = massa._caixa(dim, (0, 0, 0), topo=topo, M=M, bv=bv); return Prim(v, t, c, nome, i, su, alfa=alfa)


def placa(contorno, M, c, meia=.018, bojo=.028, dentro=.016, suave=75, nome='placa', i=0, alfa=None, fundo=True):
    """Contorno (x, y) com espessura e frente estufada para +Z local. Quem tomba 47 graus ou mais nunca mostra o fundo: nao gasta triangulo com ele."""
    n = len(contorno); v, t = almofada(contorno, meia, bojo, dentro)
    if not fundo: t = [x for x in t if max(x) < 3 * n]
    return pedaco([M @ V((x, z, -y)) for x, y, z in v], t, c, nome, i, suave, alfa=alfa)


def disco(M, r, c, n=8, alto=.25, nome='disco', i=0, luz=None, alfa=None):
    """Botao de massa colado numa superficie, estufado para +Z local."""
    v = [M @ V((r * math.cos(a), r * math.sin(a), 0)) for a in np.arange(n) * 2 * math.pi / n] + [M @ V((r * .72 * math.cos(a), r * .72 * math.sin(a), r * alto * .8)) for a in np.arange(n) * 2 * math.pi / n] + [M @ V((0, 0, r * alto))]
    p = pedaco(v, [x for k in range(n) for j in [(k + 1) % n] for x in ((k, j, n + j), (k, n + j, n + k), (n + k, n + j, 2 * n))], c, nome, i, alfa=alfa); return degrade(p, [cor(c)] * n + [cor(luz)] * (n + 1)) if luz else p


def onda_solta(pts, n=9):
    """Fio mole: passa por todos os pontos sem quina (Catmull-Rom)."""
    p = [V(x) for x in pts]; p = [p[0] * 2 - p[1]] + p + [p[-1] * 2 - p[-2]]; r = []
    for u in np.linspace(0, len(pts) - 1 - 1e-6, n): k = int(u); t = u - k; a, b, c, d = p[k:k + 4]; r.append((b * 2 + (c - a) * t + (a * 2 - b * 5 + c * 4 - d) * t * t + (b * 3 - a - c * 3 + d) * t ** 3) * .5)
    return r


# ------------------------------------------------------------------ da criacao
def item_ovo():
    """Um ovo so, bem grande, no ninho de palha."""
    ps = [conta((0, 0, .175), .115, 'casca_ovo', n=12, aneis=6, esc=(1, 1, 1.34), perfil=lambda z: 1 - .16 * z, luz='casca_ovo2')]
    ps += torno([(.150, 0), (.186, .045), (.152, .086), (.105, .076), (.075, .02)], 12, 'palha1', onda={3: (.004, .010), 2: (.008, -.010), 1: (-.010, .008)}, luz=[.55, .92, 1.1, .92, .55], suave=180, nome='ninho')
    for k in range(7): az = k * 51 + 8; a = polar(.165, az, .05); ps.append(haste([a - polar(.05, az + 80), a + polar(.05, az + 60, .02)], .011, .006, n=3, c='palha1' if k % 2 else 'palha2', nome='fiapo', i=k, ponta=True))
    soltar(ps, 'ovo')


def item_leite():
    """Garrafa branca de boca larga, tampa azul e uma gota no peito."""
    ps = torno([(0, 0), (.080, 0), (.098, .018), (.100, .165), (.082, .205), (.052, .245), (.050, .275)], 12, 'leite', luz=[.8, .82, .92, 1, 1, 1, .96], alfa=.62, suave=70, nome='garrafa'); ps += torno([(.100, .050), (.104, .058), (.104, .158), (.100, .166)], 12, 'azul_leite', nome='faixa')
    ps += torno([(.050, .270), (.066, .274), (.068, .312), (.050, .326), (0, .330)], 10, 'azul_leite', nome='tampa', i=1); M = frente((0, -.110, .124)); ps += [placa([(0, .040), (.016, .010), (.025, -.010), (.016, -.027), (0, -.032), (-.016, -.027), (-.025, -.010), (-.016, .010)], M, 'leite', .010, .016, .008, 180, 'gota')]; soltar(ps, 'leite')


def item_la():
    """Novelo com as voltas do fio por cima e duas agulhas de trico."""
    r = .145; ps = [haste([V((s * .06, .03, .10)), V((s * -.175, .055, .315))], .013, .013, n=4, c='agulha', nome='agulha', i=s) for s in (-1, 1)] + [conta((s * .178, .056, .322), .026, 'dourado', n=5, aneis=2, nome='bolinha', i=s) for s in (-1, 1)]
    ps.append(conta((0, 0, r), r, 'la', n=11, aneis=5, luz='leite'))
    for i, (eixo, fora) in enumerate((((.5, .25, .9), .035), ((.5, .25, .9), -.030), ((-.75, .35, .45), .045), ((-.75, .35, .45), -.015))):
        e = V(eixo).normalized(); u = e.cross(V((0, 0, 1))).normalized(); w = e.cross(u); q = math.sqrt(r * r - fora * fora) * 1.015; pts = [V((0, 0, r)) + e * fora + (u * math.cos(a) + w * math.sin(a)) * q for a in np.linspace(0, 2 * math.pi, 10)]; ps.append(haste(pts, .015, n=3, c='la2', nome='fio', i=i))
    ps.append(haste(onda_solta([(.09, -.08, .025), (.15, -.13, .014), (.205, -.09, .014), (.200, .0, .014)], 6), .013, n=3, c='la2', nome='ponta', ponta=True)); soltar(ps, 'la')


# ------------------------------------------------------------------ do moinho, do forno, do tacho, da queijeira e do tear
def item_farinha():
    """Saco de pano branco amarrado no pescoco, com a espiga na frente. O do fuba e aberto; este e fechado."""
    ps = torno([(0, 0), (.115, 0), (.155, .045), (.158, .115), (.120, .185), (.062, .225)], 12, 'linho', luz=[.7, .74, .92, 1.02, 1.04, .84], suave=180, esc=(1, .86), nome='saco'); ps += torno([(.060, .218), (.078, .222), (.078, .244), (.060, .248)], 10, 'corda2', esc=(1, .9), nome='corda')
    ps += torno([(.060, .242), (.098, .292), (.112, .318), (.080, .306), (0, .285)], 10, 'linho', onda={1: (.010, .004), 2: (.016, .012)}, luz=[.8, 1, 1.05, .9, .74], suave=180, esc=(1, .9), nome='boca', i=1)
    ps.append(espiga(M_((0, -.135, .050), 270, 84), .026, .125, i=1)); ps += [folha(LAMINA, M_((s * .004, -.136, .048), 270 + s * 62, 52), .075, .014, 'trigo_folha', esp=.014, cai=.2, i=k, fundo=False) for k, s in enumerate((-1, 1))]; soltar(ps, 'farinha')


def item_oleo():
    """Garrafa de oleo dourado, tampa verde e um girassol no rotulo."""
    ps = torno([(0, 0), (.080, 0), (.096, .020), (.096, .150), (.062, .205), (.034, .235), (.032, .275)], 10, 'oleo', luz=[.7, .74, .9, 1.05, 1.12, 1.0, 1.0], alfa=VIDRO, suave=70, esc=(1, .84), nome='garrafa'); ps += torno([(.032, .270), (.044, .272), (.044, .318), (.030, .328), (0, .330)], 8, 'tampa_verde', nome='tampa')
    M = frente((0, -.088, .090)); ps.append(disco(M, .068, 'creme', 12, .12, 'rotulo')); G2 = M @ Matrix.Translation((0, 0, .010)); ps.append(estrela(G2, .056, 'gir', n=9, alto=.012, cai=.05, dentro=.62, nome='petalas')); ps.append(disco(G2 @ Matrix.Translation((0, 0, .008)), .026, 'gir_miolo', 7, .4, 'miolo')); soltar(ps, 'oleo')


def item_pao_de_queijo():
    """Monte de quatro bolinhas douradas, tostadas em cima."""
    ps = [conta(p, r, 'queijinho', n=9, aneis=4, esc=(1.06, 1.02, .90), luz='queijinho2', i=k, giro=k, nome='pao') for k, (p, r) in enumerate((((-.092, -.050, .085), .094), ((.096, -.042, .083), .092), ((.0, .095, .083), .092), ((.002, .002, .218), .096)))]
    a = [(k, .205 + (.022 if k % 2 else 0)) for k in range(12)]; ps.append(pedaco([(0, 0, .012)] + [(r * math.cos(R(k * 30)), r * math.sin(R(k * 30)), .004 + .012 * (k % 2)) for k, r in a], [(0, 1 + k, 1 + (k + 1) % 12) for k in range(12)], 'pano', 'pano'))
    soltar(ps, 'pao')


def item_bolo():
    """Bolo de duas camadas com cobertura branca escorrendo e uma cereja."""
    ps = torno([(0, 0), (.150, 0), (.155, .012), (.155, .060), (.150, .066), (.150, .084), (.155, .090), (.155, .150)], 12, 'massa_bolo', faixas=['massa_bolo', 'crosta', 'massa_bolo', 'creme2', 'creme2', 'creme2', 'massa_bolo'], suave=60, nome='bolo')
    ps += torno([(.160, .118), (.168, .150), (.158, .182), (.110, .194), (0, .196)], 12, 'creme2', onda={0: (0, .026)}, luz=[.86, .96, 1, 1, .98], suave=180, nome='cobertura', i=1)
    for k in range(6): az = k * 60 + 30; ps.append(conta(polar(.118, az, .205), .028, 'creme2', n=5, aneis=2, ate=100, esc=(1, 1, 1.2), nome='bico', i=k))
    ps += [conta((0, 0, .232), .046, 'cereja', n=8, aneis=3, luz='cereja2', alfa=UMIDA, nome='cereja'), haste([(0, 0, .268), (.012, 0, .300), (.040, -.006, .325)], .009, n=3, c='tomate_folha', ponta=True)]; soltar(ps, 'bolo')


def item_bolo_cenoura():
    """Pedaco quadrado de bolo de cenoura, com calda grossa de chocolate e uma cenourinha em cima."""
    w, d = .145, .125; ps = [caixa((2 * w, 2 * d, .150), Matrix.Translation((0, 0, .075)), 'massa_cenoura', .022, nome='bolo'), caixa((2 * w + .018, 2 * d + .018, .050), Matrix.Translation((0, 0, .166)), 'chocolate', .020, .60, 'calda')]
    for k, (x, y, az, h) in enumerate(((-.095, -d, 270, .085), (-.030, -d, 270, .045), (.040, -d, 270, .100), (.105, -d, 270, .055), (w, -.070, 0, .075), (w, .010, 0, .045), (w, .075, 0, .090), (-w, -.060, 180, .055), (-w, .050, 180, .085), (-.050, d, 90, .070), (.060, d, 90, .05))):      # a calda escorre
        o, l = polar(1, az), polar(1, az + 90); p = V((x, y, 0)); r = .024; v = [p + o * a + l * b + V((0, 0, z)) for z, q, a in ((.160, 1, .009), (.160 - h * .7, .85, .008), (.160 - h, .45, .005)) for b, a in ((-r * q, .002), (0, a + .010), (r * q, .002))]; ps.append(pedaco(v, [y for j in range(2) for k_ in range(2) for y in ((j * 3 + k_, (j + 1) * 3 + k_, (j + 1) * 3 + k_ + 1), (j * 3 + k_, (j + 1) * 3 + k_ + 1, j * 3 + k_ + 1))], 'chocolate', 'pingo', k, alfa=.60))
    C = Matrix.Translation((-.025, -.015, .214)) @ Matrix.Rotation(R(-28), 4, 'Z') @ Matrix.Rotation(R(96), 4, 'Y'); ps += torno([(0, -.050), (.036, -.025), (.034, .010), (.018, .070), (0, .105)], 8, 'cen', M=C, luz=[.8, 1.05, 1.1, .95, .8], suave=180, nome='cenourinha')
    ps += [folha(LAMINA, C @ M_((0, 0, -.040), g, -52), .075, .016, 'cen_folha2', esp=.016, cai=.1, i=k) for k, g in enumerate((60, 180, 300))]; ps += [furo((x, -d - .001, z), V((0, -1, 0)), r, 40 + k, 5, 'cen2') for k, (x, z, r) in enumerate(((-.060, .035, .010), (.010, .055, .008), (.080, .040, .011)))]; soltar(ps, 'bolo')


def item_pizza():
    """Pizza tombada para a camera, com uma fatia escapando."""
    T = Matrix.Rotation(R(36), 4, 'X'); perf = [(0, .024), (.140, .024), (.150, .040), (.178, .042), (.192, .020), (.182, -.006), (0, -.010)]; fx = ['mussarela', 'crosta2', 'crosta2', 'crosta', 'crosta', 'crosta']; ps = []
    for i, (a0, a1, n, d) in enumerate(((-28, 270, 13, 0), (270, 332, 3, .046))): m = R((a0 + a1) / 2); ps += torno(perf[::-1], n, 'mussarela', M=T @ Matrix.Translation((d * math.cos(m), d * math.sin(m), d * .3)), faixas=fx[::-1], arco=(a0, a1), corte=['crosta2'] * 9, suave=60, nome='pizza', i=i)
    P0 = T @ Matrix.Translation((0, 0, .024)); fat = polar(.046, 301); ps += [disco(P0 @ Matrix.Translation(p), r, 'molho2', 8, .30, 'tomate', k, luz='molho', alfa=UMIDA) for k, (p, r) in enumerate(((polar(.090, 20), .034), (polar(.095, 95), .036), (polar(.095, 165), .034), (polar(.090, 232), .036), (polar(.0, 0) + V((.0, .018, 0)), .032), (polar(.100, 301) + fat + V((0, 0, .013)), .032)))]
    ps += [folha(OVAL, P0 @ M_(polar(d, az, .006), g, 8), .055, .020, 'manjericao', esp=.012, cai=.4, i=k, fundo=False) for k, (d, az, g) in enumerate(((.075, 58, 100), (.080, 130, 20), (.085, 198, 250), (.045, 270, 200)))]; soltar(ps, 'pizza')


def item_torta():
    """Torta de borda franzida, grade de massa e um morango no meio."""
    T = Matrix.Rotation(R(22), 4, 'X'); ps = torno([(0, 0), (.130, 0), (.165, .060), (.192, .082), (.186, .108), (.156, .098), (.150, .078)], 18, 'crosta', M=T, onda={3: (.009, .006), 4: (.008, .008)}, luz=[.7, .74, .95, 1.1, 1.25, 1.15, .9], suave=180, nome='forma')
    ps += torno([(.156, .080), (.100, .094), (0, .098)], 12, 'geleia', M=T, luz=[.9, 1.2, 1.3], alfa=UMIDA, suave=180, nome='recheio', i=1); alto = lambda x, y: .104 - .9 * (x * x + y * y)
    for k, (d, g) in enumerate(((-.055, 0), (.055, 0), (-.055, 90), (.055, 90))):
        q = [Matrix.Rotation(R(g + 45), 4, 'Z') @ V((x, d, alto(x, d) + (.006 if k > 1 else 0))) for x in (-.142, -.05, .05, .142)]; ps.append(haste([T @ x for x in q], .017, n=4, c='crosta2', nome='grade', i=k))
    ps += [disco(T @ Matrix.Translation((0, 0, .100)), .064, 'crosta2', 9, .30, 'botao')] + [conta((0, 0, 0), .044, 'mor', n=8, aneis=4, esc=(1, 1, 1.25), perfil=lambda z: 1 + .26 * z, luz='cereja2', alfa=UMIDA, M=T @ Matrix.Translation((0, -.004, .160)), nome='morango'), estrela(T @ Matrix.Translation((0, -.004, .206)), .046, 'mor_folha2', n=5, alto=.010, cai=.15)]; soltar(ps, 'torta')


def item_queijo():
    """Cunha de queijo amarelo, cheia de furo."""
    M = Matrix.Rotation(R(-126), 4, 'Z') @ Matrix.Translation((-.15, 0, 0)); ps = torno([(0, 0), (.300, 0), (.316, .016), (.316, .150), (.300, .168), (0, .168)], 6, 'queijo', M=M, faixas=['queijo2', 'queijo2', 'queijo2', 'queijo2', 'queijo'], arco=(-34, 34), corte=['queijo'] * 9, suave=50, nome='queijo')
    for k, (d, z, r) in enumerate(((.085, .100, .022), (.150, .052, .030), (.195, .118, .026), (.255, .062, .028))): a = R(-34); p = M @ V((d * math.cos(a), d * math.sin(a), z)); nn = (M.to_3x3() @ V((math.sin(a), -math.cos(a), 0))).normalized(); ps.append(furo(p, nn, r, k))
    for k, (d, z, r) in enumerate(((.120, .110, .026), (.200, .060, .032), (.262, .118, .022))): a = R(34); p = M @ V((d * math.cos(a), d * math.sin(a), z)); nn = (M.to_3x3() @ V((-math.sin(a), math.cos(a), 0))).normalized(); ps.append(furo(p, nn, r, 10 + k))
    for k, (d, g, r) in enumerate(((.105, 4, .020), (.190, -14, .030), (.235, 14, .024), (.160, 16, .018))): a = R(g); ps.append(furo(M @ V((d * math.cos(a), d * math.sin(a), .168)), V((0, 0, 1)), r, 20 + k))
    soltar(ps, 'queijo')


def furo(p, nn, r, i, n=8, c='furo'):
    """Buraco pintado: fundo escuro e beirada clara, quase no plano."""
    q = V((0, 0, 1)).rotation_difference(V(nn)).to_matrix(); v = [V(p) + q @ V((r * k * math.cos(a), r * k * math.sin(a), h)) for k, h in ((1.0, .002), (.80, .003)) for a in np.arange(n) * 2 * math.pi / n] + [V(p) + V(nn) * .003]
    x = pedaco(v, [y for k in range(n) for j in [(k + 1) % n] for y in ((k, j, n + j), (k, n + j, n + k), (n + k, n + j, 2 * n))], c, 'furo', i, 60); return degrade(x, [cor(c) * 1.25] * n + [cor(c) * .72] * (n + 1))


def item_tecido():
    """Rolo de pano listrado com a ponta solta caindo na frente."""
    r, L, n = .098, .310, 12; T = Matrix.Translation((0, .015, r)); X = T @ Matrix.Rotation(R(90), 4, 'Y'); zs = [-L / 2, -L * .30, -L * .22, L * .22, L * .30, L / 2]; ps = torno([(r * .95, zs[0] - .006)] + [(r, z) for z in zs] + [(r * .95, zs[-1] + .006)], n, 'tecido', M=X, faixas=['tecido', 'tecido', 'tecido2', 'tecido', 'tecido2', 'tecido', 'tecido'], suave=60, nome='rolo')
    for s in (-1, 1):
        E = T @ Matrix.Translation((s * (L / 2 + .006), 0, 0)) @ Matrix.Rotation(R(90 * s), 4, 'Y'); ps += torno([(r * .95, 0), (r * .66, .001), (r * .40, .002), (r * .26, .003), (0, -.006)], n, 'tecido', M=E, faixas=['tecido2', 'tecido', 'tecido2', 'papelao'], suave=60, nome='ponta', i=s)
    q = [(-.060, .072), (-.112, .045), (-.142, .006), (-.190, -.082), (-.215, -.092)]; v, t, tons = [], [], []; xs = [-L / 2, -L * .30, -L * .22, L * .22, L * .30, L / 2]
    for y, z in q: v += [(x, .015 + y * .98, r + z + .012) for x in xs]
    for j in range(len(q) - 1):
        for k in range(5): a, b = j * 6 + k, (j + 1) * 6 + k; t += [(a, b, b + 1), (a, b + 1, a + 1)]; tons += ['tecido2' if k in (1, 3) else 'tecido'] * 2
    ps.append(pedaco(v, t, 'tecido', 'aba', tons=tons)); soltar(ps, 'tecido')


def item_molho():
    """Pote bojudo de tomate: vermelho com a tampa verde, igual a fruta."""
    ps = torno([(0, 0), (.095, 0), (.140, .035), (.152, .095), (.130, .160), (.092, .188)], 12, 'molho', luz=[.7, .74, .95, 1.15, 1.35, 1.1], alfa=VIDRO, suave=180, nome='pote'); ps += torno([(.092, .184), (.112, .188), (.114, .232), (.095, .246), (0, .250)], 12, 'tampa_verde', luz=[.8, .95, 1.05, 1.15, 1.1], suave=62, nome='tampa')
    ps += [estrela(Matrix.Translation((0, 0, .252)), .092, 'tomate_folha2', n=5, alto=.016, cai=.05, dentro=.42), haste([(0, 0, .25), (.010, 0, .292), (.030, 0, .306)], .017, .018, n=5, c='tomate_folha', ponta=True)]
    M = frente((0, -.150, .092), 4); ps.append(disco(M, .070, 'creme', 12, .10, 'rotulo')); ps.append(disco(M @ Matrix.Translation((0, -.004, .006)), .044, 'molho', 9, .45, 'tomate', luz='molho2')); ps.append(estrela(M @ Matrix.Translation((0, .026, .020)), .026, 'tomate_folha2', n=5, alto=.006, cai=.1)); soltar(ps, 'molho')


def item_geleia():
    """Potinho de seis lados, baixinho, com tampa dourada e um morango no rotulo."""
    ps = torno([(0, 0), (.130, 0), (.150, .020), (.150, .150), (.125, .176), (.112, .186)], 6, 'geleia', luz=[.7, .8, 1, 1.25, 1.6, 1.3], alfa=VIDRO, suave=35, nome='pote'); ps += torno([(.112, .182), (.136, .184), (.138, .226), (.122, .242), (0, .246)], 12, 'dourado', luz=[.7, .9, 1.05, 1.15, 1.1], alfa=.75, suave=62, nome='tampa')
    M = frente((0, -.134, .086)); ps.append(placa([(-.064, -.056), (.064, -.056), (.064, .056), (-.064, .056)], M, 'creme', .006, .012, .008, 60, 'rotulo')); q = [(0, -.046), (.026, -.018), (.038, .010), (.024, .026), (-.024, .026), (-.038, .010), (-.026, -.018)]
    ps += [placa(q, M @ Matrix.Translation((0, 0, .012)), 'mor', .004, .018, .010, 180, 'morango'), estrela(M @ Matrix.Translation((0, .028, .026)), .032, 'mor_folha2', n=5, alto=.006, cai=.1)]; soltar(ps, 'geleia')


def item_suco():
    """Garrafa roxa de pescoco comprido, com rolha e um cachinho no rotulo."""
    ps = torno([(0, 0), (.070, 0), (.086, .018), (.088, .130), (.066, .175), (.032, .205), (.028, .270), (.036, .274), (.036, .288), (.028, .290)], 12, 'suco', luz=[.7, .74, .95, 1.2, 1.6, 1.4, 1.2, 1.3, 1.4, 1.2], alfa=VIDRO, suave=70, nome='garrafa'); ps += torno([(.026, .285), (.030, .300), (.028, .330), (0, .334)], 8, 'rolha', nome='rolha')
    M = frente((0, -.086, .076)); ps.append(caixa((.108, .096, .020), M, 'creme', .009, nome='rotulo')); ps += [disco(M @ Matrix.Translation((x, y, .010)), .017, 'uva', 6, .7, 'uva', k, luz='uva2') for k, (x, y) in enumerate(((-.026, .014), (0, .014), (.026, .014), (-.013, -.008), (.013, -.008), (0, -.029)))]
    ps.append(folha(OVAL, M @ M_((0, .026, .012), 30, 6), .040, .015, 'uva_folha', esp=.010, fundo=False)); soltar(ps, 'suco')


def item_suco_melancia():
    """Jarra com alca, suco vermelho e uma fatia de melancia na borda."""
    ps = torno([(0, 0), (.085, 0), (.108, .020), (.118, .110), (.106, .175), (.098, .190)], 10, 'melancia_suco', luz=[.8, .82, 1, 1.1, 1.15, 1.2], alfa=VIDRO, suave=70, nome='suco'); ps += torno([(.099, .186), (.106, .232), (.116, .242), (.106, .246), (.094, .232), (.090, .196), (0, .194)], 10, 'copo', faixas=['copo', 'copo', 'copo', 'copo', 'copo', 'melancia_suco2'], alfa=VIDRO, suave=62, nome='jarra', i=1)
    ps.append(haste([(.100, .02, .205), (.165, .03, .200), (.186, .035, .140), (.165, .03, .075), (.108, .02, .055)], .018, n=4, c='copo', nome='alca')); M = frente((-.050, -.140, .232), 24, 12); fat = lambda r, h, c, i: placa([(r * math.cos(R(a)), r * math.sin(R(a))) for a in range(180, 361, 30)], M @ Matrix.Translation((0, h * .4, 0)), c, .010 + h * .1, .016 + h * .25, .006, 60, 'fatia', i)
    ps += [fat(.092, 0, 'mel', 0), fat(.080, .010, 'casca', 1), fat(.068, .022, 'polpa', 2)] + [disco(M @ Matrix.Translation((x, y, .021)), .009, 'semente_preta', 4, .5, 'semente', k) for k, (x, y) in enumerate(((-.030, -.018), (0, -.034), (.030, -.018)))]; soltar(ps, 'jarra')


def item_compota():
    """Pote alto com as rodelas de abacaxi empilhadas; a tampa leva a coroa da fruta."""
    p = [(0, 0), (.095, 0)]; luz = [.7, .72]
    for k in range(3): z = .008 + k * .056; p += [(.104, z), (.124, z + .014), (.124, z + .040)]; luz += [.62, 1.0, 1.12]
    ps = torno(p + [(.104, .176), (.096, .192)], 10, 'compota', luz=luz + [.7, 1], alfa=VIDRO, suave=62, nome='pote'); ps += torno([(.094, .188), (.116, .190), (.118, .222), (.100, .238), (0, .242)], 10, 'creme2', luz=[.75, .9, 1, 1.02, 1], suave=62, nome='tampa')
    ps += [folha(LAMINA, M_(polar(.030, k * 60, .238), k * 60, 46), .088, .022, 'abx_coroa', esp=.016, cai=.6, dobra=.3, nome='coroa', i=k, fundo=False) for k in range(6)] + [folha(LAMINA, M_(polar(.008, k * 120 + 30, .24), k * 120 + 30, 78), .098, .022, 'abx_folha2', esp=.016, cai=.1, dobra=.3, nome='coroa', i=9 + k) for k in range(3)]; soltar(ps, 'compota')


CORACAO_2D = [(0, -.130), (.060, -.082), (.112, -.022), (.126, .032), (.104, .078), (.060, .092), (.022, .076), (0, .048)]


def coracao(M, k, c, i=0, bojo=.046):
    q = [(x * k, y * k) for x, y in CORACAO_2D]; return placa(q + [(-x, y) for x, y in q[-2:0:-1]], M, c, .026 * k, bojo * k, .034 * k, 180, 'coracao', i, alfa=.86)


def item_doce_batata():
    """Dois coracoes de batata-doce roxa, cobertos de acucar, na forminha de papel."""
    ps = torno([(.095, 0), (.125, .010), (.185, .062), (.172, .060), (.110, .022), (0, .020)], 16, 'papel_forma', onda={2: (.010, .010), 3: (.010, .010)}, luz=[.8, .85, 1, 1, .85, .8], suave=180, nome='forma'); A_, B_ = frente((-.030, -.030, .150), 34, 8), frente((.062, .066, .195), 26, -14)
    ps += [coracao(A_, 1.0, 'roxo_doce', 0), coracao(B_, .92, 'roxo_doce2', 1)]
    for k, (x, y) in enumerate(((-.060, .045), (.062, .040), (0, -.010), (-.040, -.030), (.046, -.022), (0, -.078), (-.012, .034))): ps.append(disco(A_ @ Matrix.Translation((x, y, .043 - 1.2 * (x * x + y * y))), .011, 'leite', 4, .7, 'acucar', k))
    soltar(ps, 'doce')


def item_chips():
    """Pacote verde-agua aberto em cima, com as rodelas laranja de beirada roxa saltando."""
    def anel(w, d, z, on=0.): return [V((w * x, d * y, z + on * ((k % 2) * 2 - 1))) for k, (x, y) in enumerate(((-1, -.35), (-.62, -.92), (0, -1.06), (.62, -.92), (1, -.35), (1, .35), (.62, .92), (0, 1.06), (-.62, .92), (-1, .35)))]
    an = [anel(.105, .040, 0), anel(.118, .062, .030), anel(.128, .078, .110), anel(.122, .066, .190), anel(.134, .058, .236, .010), anel(.112, .044, .200)]; v = [x for a in an for x in a]; n = 10; t = [y for j in range(5) for k in range(n) for q in [(k + 1) % n] for y in ((j * n + k, j * n + q, (j + 1) * n + q), (j * n + k, (j + 1) * n + q, (j + 1) * n + k))]
    ps = [degrade(pedaco(v, t, 'pacote', 'pacote', alfa=.72), [cor('pacote') * k for k in (.7, .85, 1.05, 1.0, 1.25, .5) for _ in range(n)])]
    def rodela(M, r, i): return torno([(0, -.010), (r * .9, -.008), (r, 0), (r * .9, .008), (0, .012)], 9, 'chip', M=M, faixas=['chip', 'chip2', 'chip2', 'chip'], onda={1: (0, .004), 2: (0, .004), 3: (0, .004)}, suave=60, nome='chip', i=i)
    for i, (x, y, z, s, g) in enumerate(((-.062, -.012, .262, 16, 22), (.010, -.022, .285, 22, -8), (.074, -.008, .258, 14, -26))): ps += rodela(frente((x, y, z), s, 0) @ Matrix.Rotation(R(g), 4, 'Y'), .058, i)
    M = frente((0, -.080, .112), 0); ps.append(disco(M, .060, 'creme', 10, .10, 'rotulo')); ps.append(disco(M @ Matrix.Translation((0, 0, .006)), .044, 'chip2', 9, .12, 'aro')); ps.append(disco(M @ Matrix.Translation((0, 0, .010)), .034, 'chip', 9, .25, 'miolo')); soltar(ps, 'chips')


# ------------------------------------------------------------------ o que so a vila faz
def item_pao():
    """Filao da Capivara: comprido, com tres cortes, enrolado num paninho."""
    T = Matrix.Translation((0, 0, .105)) @ Matrix.Rotation(R(-16), 4, 'Z') @ Matrix.Rotation(R(-10), 4, 'Y'); ps = [conta((0, 0, 0), .105, 'pao', n=10, aneis=7, eixo=(1, 0, 0), esc=(1, .98, 1.78), perfil=lambda z: 1 + .10 * z * z, M=T)]; p = ps[0]; al = (p.v[:, 2] - .02) / .19; degrade(p, [misto('pao', 'pao2', max(0, min(1, 1.3 - 1.0 * k))) * (.72 + .36 * min(1, k * 1.6)) for k in al])
    top = lambda x, y: math.sqrt(max(0, 1 - (x / .187) ** 2 - (y / .106) ** 2)) * .106 * 1.02
    for k, x in enumerate((-.105, -.035, .035)): ps.append(haste([T @ V((x + d * .30, d, top(x + d * .3, d) + .001)) for d in (-.062, -.02, .02, .062)], .014, .014, n=4, c='miolo_pao', nome='corte', i=k))
    an = []; n = 12
    for x in (.082, .096, .150, .162): r = math.sqrt(max(0, 1 - (x / .195) ** 2)) * .108 + (.012 if x in (.096, .150) else .002); an.append((r, x))
    ps += torno(an, n, 'pano', M=T @ Matrix.Rotation(R(90), 4, 'Y'), suave=180, nome='pano'); q = math.sqrt(1 - (.125 / .195) ** 2) * .108 + .012; ps += [conta(T @ V((.123 + s * .024, -.02, q + .012)), .026, 'pano', n=6, aneis=2, esc=(1.25, .8, .8), nome='laco', i=s) for s in (-1, 1)]; soltar(ps, 'pao')


def item_ferragem():
    """Engrenagem em pe e uma porca dourada encostada."""
    M = frente((0, .02, .165), 38, 8); c = []; d = 8
    for k in range(d):
        for a, r in ((-15, .118), (-9, .160), (9, .160), (15, .118)): c.append((r * math.cos(R(k * 45 + a)), r * math.sin(R(k * 45 + a))))
    n = len(c); e = .034; ci = lambda r: [(r * math.cos(2 * math.pi * (k + .0) / n - R(15)), r * math.sin(2 * math.pi * k / n - R(15))) for k in range(n)]; v = [M @ V((x, y, -e)) for x, y in c] + [M @ V((x, y, e * .6)) for x, y in c] + [M @ V((x * .93, y * .93, e)) for x, y in c]
    f = 8; v += [M @ V((.050 * math.cos(R(q * 45 + 0)), .050 * math.sin(R(q * 45)), e)) for q in range(f)] + [M @ V((.050 * math.cos(R(q * 45)), .050 * math.sin(R(q * 45)), -e)) for q in range(f)]; t = []
    for k in range(n): j = (k + 1) % n; t += [(k, j, n + j), (k, n + j, n + k), (n + k, n + j, 2 * n + j), (n + k, 2 * n + j, 2 * n + k)]
    for q in range(f):
        b, b2 = 3 * n + q, 3 * n + (q + 1) % f
        for w in range(4): k = 2 * n + (q * 4 + w) % n; k2 = 2 * n + (q * 4 + w + 1) % n; t.append((k, k2, b if w < 2 else b2)) if w != 2 else t.append((k, k2, b2))
        t.append((2 * n + (q * 4 + 2) % n, b2, b)); t += [(b, b2, b2 + f), (b, b2 + f, b + f)]
    ps = [pedaco(v, t, 'ferro', 'engrenagem', suave=50, alfa=.62)]; P_ = M_((.108, -.128, .035), 0) @ Matrix.Rotation(R(16), 4, 'X')
    ps += torno([(.030, -.030), (.066, -.030), (.070, -.022), (.070, .022), (.062, .034), (.034, .034), (.030, .024), (.030, -.030)], 6, 'dourado', M=P_, suave=40, alfa=.62, nome='porca'); soltar(ps, 'ferragem')


def item_selo():
    """Selo picotado com a Angola no retrato."""
    M = frente((0, 0, .16), 48, -7); c = []; w, h = .130, .155
    for (x0, y0), (x1, y1), n in (((-w, -h), (w, -h), 3), ((w, -h), (w, h), 4), ((w, h), (-w, h), 3), ((-w, h), (-w, -h), 4)):
        dx, dy = (x1 - x0) / n, (y1 - y0) / n; nx, ny = -dy, dx; q = math.hypot(nx, ny); nx, ny = nx / q * .020, ny / q * .020
        for i in range(n): c += [(x0 + dx * (i + a) + nx * f, y0 + dy * (i + a) + ny * f) for a, f in ((.26, 0), (.5, 1.1), (.74, 0))]
    ps = [placa(c, M, 'papel_selo', .016, .020, .007, 60, 'selo', fundo=False), placa([(-.088, -.108), (.088, -.108), (.088, .108), (-.088, .108)], M @ Matrix.Translation((0, 0, .016)), 'ceu_selo', .006, .010, .006, 60, 'retrato', fundo=False)]; F = M @ Matrix.Translation((0, 0, .024))
    ps += [disco(F @ Matrix.Translation((.012, -.036, 0)) @ Matrix.Diagonal(V((1.25, 1, 1, 1))), .052, 'angola', 10, .42, 'corpo'), disco(F @ Matrix.Translation((-.036, .040, .004)), .032, 'leite', 8, .6, 'cabeca'), placa([(-.052, .066), (-.040, .100), (-.030, .070), (-.018, .092), (-.014, .060)], F @ Matrix.Translation((0, 0, .008)), 'tinta_x', .004, .008, .004, 60, 'crista', fundo=False), placa([(-.064, .046), (-.088, .034), (-.062, .028)], F @ Matrix.Translation((0, 0, .010)), 'dourado', .004, .008, .003, 60, 'bico', fundo=False)]
    ps += [disco(F @ Matrix.Translation((x, y, z)), .011, 'leite', 4, .5, 'pinta', i) for i, (x, y, z) in enumerate(((-.018, -.024, .016), (.014, -.016, .021), (.046, -.024, .015), (.0, -.050, .017), (.034, -.052, .017)))]; ps.append(disco(F @ Matrix.Translation((-.044, .044, .022)), .008, 'olho', 4, .6, 'olho')); soltar(ps, 'selo')


def item_muda():
    """Vaso de barro com quatro folhas novas."""
    ps = torno([(0, 0), (.078, 0), (.108, .110), (.128, .112), (.130, .150), (.112, .152), (.104, .132), (0, .140)], 12, 'barro', faixas=['barro', 'barro', 'barro2', 'barro2', 'barro2', 'terra_media', 'terra_media'], suave=50, nome='vaso'); ps.append(haste([(0, 0, .13), (.004, 0, .185), (0, 0, .235)], .015, .012, n=4, c='tampa_verde', nome='talo'))
    for k, (az, z, s, c) in enumerate(((215, .200, 34, .150), (325, .205, 32, .150), (90, .210, 40, .140), (265, .235, 58, .115))): ps.append(folha(OVAL, M_((0, 0, z), az, s), c, c * .40, 'mel_folha2' if k % 2 else 'gir_folha2', esp=.026, cai=.45, dobra=.15, i=k, gorda=True))
    soltar(ps, 'muda')


def item_cupom():
    """Bilhete dourado, mordido nas duas pontas, com uma estrela."""
    M = frente((0, 0, .15), 48, 10); w, h = .190, .108; b = [(.046 * math.cos(R(a)), .046 * math.sin(R(a))) for a in (-90, -45, 0, 45, 90)]
    c = [(-w, -h + .012), (-w + .012, -h), (w - .012, -h), (w, -h + .012)] + [(w - x, y) for x, y in b] + [(w, h - .012), (w - .012, h), (-w + .012, h), (-w, h - .012)] + [(-w + x, -y) for x, y in b]; ps = [placa(c, M, 'cupom', .020, .026, .010, 60, 'cupom', fundo=False)]
    F = M @ Matrix.Translation((0, 0, .024)); s = [((.066 if k % 2 == 0 else .029) * math.cos(R(90 + k * 36)), (.066 if k % 2 == 0 else .029) * math.sin(R(90 + k * 36))) for k in range(10)]; ps += [disco(F, .084, 'creme2', 12, .06, 'miolo'), placa(s, F @ Matrix.Translation((0, 0, .008)), 'coral', .004, .018, .008, 180, 'estrela', fundo=False)]
    ps += [disco(F @ Matrix.Translation((x, y, .001)), .013, 'cupom2', 4, .3, 'picote', k) for k, (x, y) in enumerate([(s_ * .112, y) for s_ in (-1, 1) for y in (-.066, 0, .066)])]; soltar(ps, 'cupom')


def item_linha():
    """Carretel de madeira cheio de linha vermelha, com a agulha espetada."""
    T = Matrix.Rotation(R(14), 4, 'Y') @ Matrix.Rotation(R(10), 4, 'X'); ps = []
    for i, z in enumerate((0, .200)): ps += torno([(.108, z), (.120, z + .012), (.120, z + .030), (.108, z + .042), (.030, z + .042), (0, z + .024)], 10, 'rolha', M=T, luz=[.85, 1, 1.05, 1.1, .9, .4], suave=60, nome='madeira', i=i)
    p = [(.092, .040)]; luz = [.7]
    for k in range(4): z = .042 + k * .040; p += [(.107, z + .020), (.095, z + .040)]; luz += [1.15, .70]
    ps += torno(p, 10, 'fio', M=T, luz=luz, suave=180, nome='linha'); ps.append(haste([T @ V((-.060, -.128, .055)), T @ V((.075, -.108, .260))], .009, .012, n=4, c='metal', nome='agulha', ponta=True)); ps.append(haste([T @ x for x in onda_solta([(.072, -.108, .250), (.130, -.120, .215), (.140, -.100, .110), (.195, -.110, .040)], 6)], .011, n=3, c='fio2', nome='ponta', ponta=True)); soltar(ps, 'linha')


def item_tinta():
    """Lata de tinta com tres cores escorrendo e o pincel atravessado."""
    ps = torno([(0, 0), (.118, 0), (.126, .010), (.120, .020), (.120, .170), (.128, .178), (.128, .198), (.112, .198), (.108, .180)], 12, 'lata', luz=[.7, .8, 1, .85, 1, 1.15, 1.25, 1.1, .7], alfa=.62, suave=50, nome='lata'); v, t, tons = [(0, 0, .192)], [], []
    for k in range(13): a = R(k * 30 + 45); v.append((.114 * math.cos(a), .114 * math.sin(a), .188))
    for k in range(12): t.append((0, 1 + k, 2 + k)); tons.append(('t1', 't2', 't3')[k // 4])
    ps.append(pedaco(v, t, 't1', 'tinta', tons=tons, alfa=UMIDA))
    for i, (az, c, h) in enumerate(((225, 't2', .115), (250, 't2', .070), (278, 't3', .135), (300, 't3', .080), (322, 't3', .100), (195, 't2', .080), (70, 't1', .110), (120, 't1', .080), (20, 't3', .08))):      # pingos: lingueta gorda por cima da beirada
        d, l = polar(1, az), polar(1, az + 90); q = [(.108, .200, .021), (.134, .200, .023), (.134, .200 - h * .55, .017), (.133, .200 - h, .015)]; w = [d * r + V((0, 0, z)) for r, z, _ in q]; vv = []
        for (r, z, la), p in zip(q, w): vv += [p - l * la, p + (d if z < .199 else V((0, 0, 1))) * .010, p + l * la]
        vv.append(w[-1] - V((0, 0, .014)) + d * .004); f = [y for j in range(3) for k in range(2) for y in ((j * 3 + k, (j + 1) * 3 + k, (j + 1) * 3 + k + 1), (j * 3 + k, (j + 1) * 3 + k + 1, j * 3 + k + 1))] + [(9, 12, 10), (10, 12, 11)]; ps.append(pedaco(vv, f, c, 'pingo', i, alfa=UMIDA))
    ps.append(haste([(-.045, .015, .206), (.165, .050, .262)], .017, .013, n=5, c='rolha', nome='cabo', ponta=True)); ps.append(caixa((.050, .050, .030), Matrix.Translation((-.052, .012, .206)) @ Matrix.Rotation(R(10), 4, 'Z') @ Matrix.Rotation(R(-14), 4, 'Y'), 'ferro2', .006, .62, 'virola')); ps.append(caixa((.066, .054, .034), Matrix.Translation((-.102, .003, .196)) @ Matrix.Rotation(R(10), 4, 'Z') @ Matrix.Rotation(R(-14), 4, 'Y'), 't1', .012, UMIDA, 'cerdas')); soltar(ps, 'tinta')


def item_cancao():
    """Duas notas ligadas, gordas, viradas para a camera."""
    M = frente((0, 0, .16), 30, 0); ps = []
    for i, (x, y) in enumerate(((-.095, -.105), (.090, -.080))): ps.append(conta((0, 0, 0), .060, 'nota', n=10, aneis=4, esc=(1.18, .86, .72), M=M @ Matrix.Translation((x, y, 0)) @ Matrix.Rotation(R(20), 4, 'Z'), nome='cabeca', i=i)); ps.append(caixa((.034, .235, .046), M @ Matrix.Translation((x + .050, y + .120, 0)), 'nota', .012, nome='haste', i=i))
    ps.append(placa([(-.062, .078), (.157, .103), (.157, .160), (-.062, .135)], M, 'nota2', .026, .036, .012, 180, 'barra')); ps.append(conta((0, 0, 0), .026, 'dourado', n=6, aneis=2, M=M @ Matrix.Translation((-.150, .070, 0)), nome='brilho')); ps.append(conta((0, 0, 0), .018, 'dourado', n=6, aneis=2, M=M @ Matrix.Translation((-.120, .130, 0)), nome='brilho', i=1)); soltar(ps, 'nota')


def item_palha():
    """Tranca de palha: gomos que se cruzam, amarrada nas duas pontas."""
    T = Matrix.Translation((0, 0, .15)) @ Matrix.Rotation(R(34), 4, 'X') @ Matrix.Rotation(R(-24), 4, 'Z'); ps = []
    for k in range(8): s = -1 if k % 2 else 1; x = -.126 + k * .036; ps.append(conta((0, 0, 0), .060, 'trana', n=7, aneis=2, esc=(1.12, .56, .62), M=T @ Matrix.Translation((x, s * .034, .012 * math.cos(k * math.pi))) @ Matrix.Rotation(R(-s * 44), 4, 'Z'), nome='gomo', i=k, luz='trigo'))
    for i, s in enumerate((-1, 1)):
        ps.append(conta((0, 0, 0), .040, 'azul', n=6, aneis=2, esc=(.62, 1, .95), M=T @ Matrix.Translation((s * .168, 0, 0)), nome='no', i=i)); ps += [haste([T @ V((s * .175, 0, 0)), T @ V((s * .226, d * .040, .006 * d))], .014, .017, n=3, c='trana2' if d == 0 else 'trana', nome='franja', i=i * 5 + d, ponta=True) for d in (-1, 0, 1)]
    soltar(ps, 'palha')


def item_apito():
    """Apito de juiz, amarelo-onca, com o cordao."""
    M = frente((-.030, 0, .150), 34, -10); r, e = .102, .062; ps = torno([(0, -e), (r * .90, -e), (r, -e * .80), (r, e * .80), (r * .90, e), (r * .62, e), (r * .54, e * .82), (0, e * .82)], 14, 'apito', M=M, luz=[.8, .85, 1, 1.05, 1.2, 1.15, .7, .82], alfa=.62, suave=50, nome='camara')
    ps.append(caixa((.185, .062, e * 1.72), M @ Matrix.Translation((.120, .066, 0)), 'apito', .014, .62, 'bocal')); ps.append(caixa((.034, .030, e * 1.35), M @ Matrix.Translation((.040, .092, 0)), 'rachadura', .004, nome='fenda')); ps.append(disco(M @ Matrix.Translation((0, 0, e * .83)), .034, 'rachadura', 9, .10, 'buraco')); ps.append(conta((0, 0, 0), .026, 'rolha', n=7, aneis=2, M=M @ Matrix.Translation((.006, -.004, e * .92)), nome='bolinha'))
    arg = [M @ V((-.112 + .026 * math.cos(a), .056 + .026 * math.sin(a), 0)) for a in np.linspace(0, 2 * math.pi, 8)]; ps.append(haste(arg, .009, n=3, c='ferro2', nome='argola')); ps.append(haste([M @ p for p in onda_solta([(-.130, .065, 0), (-.175, .075, 0), (-.180, -.010, .010), (-.140, -.080, .010), (-.175, -.145, .010)], 9)], .015, n=4, c='coral', nome='cordao', ponta=True)); soltar(ps, 'apito')


def item_historia():
    """Livro gordo de capa verde com o casco do Jabuti e a fita marcando a pagina."""
    M = frente((0, 0, .15), 44, 12); w, h = .105, .140; ps = [caixa((2 * w, 2 * h, .022), M @ Matrix.Translation((0, 0, -.040)), 'capa', .009, nome='capa'), caixa((2 * w - .014, 2 * h - .024, .070), M @ Matrix.Translation((.004, 0, 0)), 'pagina', .008, nome='paginas', i=1), caixa((2 * w, 2 * h, .022), M @ Matrix.Translation((0, 0, .040)), 'capa', .009, nome='capa', i=2), caixa((.026, 2 * h, .100), M @ Matrix.Translation((-w, 0, 0)), 'capa2', .011, nome='lombada', i=3)]
    F = M @ Matrix.Translation((.010, .012, .050)); ps.append(disco(F, .062, 'dourado', 6, .34, 'casco')); ps += [disco(F @ Matrix.Translation(polar(.068, a)), .018, 'dourado', 6, .5, 'pata', k) for k, a in enumerate((40, 140, 220, 320))] + [disco(F @ Matrix.Translation((0, .078, 0)), .023, 'dourado', 7, .5, 'cabeca')]
    ps.append(haste([M @ V((.045, -h + .010, .004)), M @ V((.045, -h - .030, .010)), M @ V((.052, -h - .058, .004))], .015, .012, n=4, c='coral', nome='fita', ponta=True)); soltar(ps, 'livro')


def item_mapinha():
    """Pergaminho aberto entre dois rolos, com rio, mato, caminho pontilhado e o xis."""
    M = frente((0, 0, .15), 48, -8); w, h, nx = .165, .108, 6; v, t = [], []; on = lambda x: .012 * math.sin(x * 26)
    for s in (1, -1): v += [M @ V((-w + 2 * w * k / nx, y, on(-w + 2 * w * k / nx) + s * .007)) for y in (-h, h) for k in range(nx + 1)]
    m = nx + 1
    for k in range(nx): a, b, c, d = k, k + m, k + 2 * m, k + 3 * m; t += [(a, a + 1, b + 1), (a, b + 1, b), (c, d + 1, c + 1), (c, d, d + 1), (c, c + 1, a + 1), (c, a + 1, a), (b, b + 1, d + 1), (b, d + 1, d)]
    ps = [pedaco(v, t, 'pergaminho', 'papel', suave=60)]
    for i, s in enumerate((-1, 1)):
        X = M @ Matrix.Translation((s * (w + .010), 0, .012)) @ Matrix.Rotation(R(90), 4, 'X'); ps += torno([(0, -h - .016), (.018, -h - .016), (.034, -h - .010), (.034, h + .010), (.018, h + .016), (0, h + .016)], 8, 'pergaminho', M=X, faixas=['pergaminho2', 'pergaminho2', 'pergaminho', 'pergaminho2', 'pergaminho2'], suave=60, nome='rolo', i=i)
    P0 = lambda x, y, k=.010: M @ Matrix.Translation((x, y, on(x) + k)); ps.append(haste([P0(-.13, .096, .006) @ V((0, 0, 0)), P0(-.085, .055, .006) @ V((0, 0, 0)), P0(-.09, .005, .006) @ V((0, 0, 0)), P0(-.045, -.045, .006) @ V((0, 0, 0)), P0(-.05, -.10, .006) @ V((0, 0, 0))], .017, n=4, c='rio', nome='rio'))
    ps += [disco(P0(x, y, .007), r, 'mato', 6, .35, 'mato', k) for k, (x, y, r) in enumerate(((-.022, .062, .030), (.012, .074, .022), (-.120, -.050, .026)))] + [disco(P0(x, y, .007), .012, 'gir_miolo', 4, .5, 'passo', k) for k, (x, y) in enumerate(((-.012, -.062), (.022, -.050), (.052, -.024)))]
    ps += [caixa((.076, .021, .016), P0(.088, .046, .012) @ Matrix.Rotation(R(g), 4, 'Z'), 'tinta_x', .005, nome='xis', i=g) for g in (45, -45)]; soltar(ps, 'mapa')


def item_madeira():
    """Tres toras curtas em piramide, com o corte claro para a camera e a corda na volta."""
    ps = []; M = Matrix.Rotation(R(-24), 4, 'Z') @ Matrix.Rotation(R(-14), 4, 'X')
    for i, (x, z, r, c) in enumerate(((-.084, .082, .080, 'casca_lenha'), (.084, .080, .078, 'casca_lenha2'), (.002, .222, .082, 'casca_lenha'))):
        X = M @ Matrix.Translation((x, 0, z)) @ Matrix.Rotation(R(90), 4, 'X') @ Matrix.Rotation(i, 4, 'Z'); ps += torno([(0, -.150), (r * .92, -.150), (r, -.135), (r * 1.03, 0), (r, .135), (r * .86, .152), (r * .52, .156), (0, .160)], 8, c, M=X, faixas=['cerne', 'cerne', c, c, 'cerne', 'cerne', 'cerne2'], i=i, nome='tora')
    volta_ = [(cx + .090 * math.cos(R(a)), cz + .090 * math.sin(R(a))) for cx, cz, l in ((-.084, .082, (262, 215, 165)), (.002, .222, (140, 90, 40)), (.084, .080, (15, -35, -82))) for a in l]; ps.append(haste([M @ V((x, -.02, z)) for x, z in volta_], .017, n=4, c='corda2', nome='corda', ponta=True)); soltar(ps, 'madeira')


def item_pedra():
    """Bloco tirado da pedreira: uma pedra gorda de quinas moles, com a lasca clara e duas pedrinhas."""
    ps = []
    for i, (x, y, z, r, c, k, n) in enumerate(((.015, .02, .165, .175, 'pedra_item', (1.05, .90, .92), 3), (-.135, -.105, .062, .072, 'pedra_item2', (1.1, .9, .85), 8), (.125, -.125, .050, .060, 'pedra_item3', (1.1, .9, .85), 9))): ps.append(rocha(r, (x, y, z), c, n, k, i))
    soltar(ps, 'pedra')


def rocha(r, pos, c, semente, esc, i=0):
    """Pedra facetada de quina macia: esfera de poucos lados amassada, com a face de cima mais clara."""
    b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=2 if r > .1 else 1, radius=1.); planos = [V((math.sin(semente + k * 2.4) * .8, math.cos(semente * 1.7 + k * 1.9) * .8, .95 - k * .22)).normalized() for k in range(9)]
    for q in b.verts:
        d = q.co.normalized()
        for n in planos: x = d.dot(n) - .74; d = d - n * x * .97 if x > 0 else d
        q.co = V((d.x * r * esc[0], d.y * r * esc[1], max(-pos[2] + .002, d.z * r * esc[2]))) + V(pos)
    b.verts.index_update(); v = [tuple(q.co) for q in b.verts]; t = [[q.index for q in f.verts] for f in b.faces]; b.free(); return pedaco(v, t, c, 'pedra', i, 18)


def item_tijolo():
    """Tres tijolos de barro, dois embaixo e um atravessado, com os furos aparecendo."""
    ps = []; T = Matrix.Rotation(R(-22), 4, 'Z') @ Matrix.Rotation(R(-10), 4, 'X')
    for i, (x, y, z, g, c) in enumerate(((-.082, .0, .065, 90, 'tijolo'), (.082, .01, .065, 90, 'tijolo2'), (.0, -.01, .200, 6, 'tijolo'))):
        M = T @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(R(g), 4, 'Z'); ps.append(caixa((.300, .150, .124), M, c, .020, nome='tijolo', i=i))
        lado = M @ (Matrix.Translation((-.151, 0, 0)) @ Matrix.Rotation(R(-90), 4, 'Y') if i < 2 else Matrix.Translation((0, -.076, 0)) @ Matrix.Rotation(R(90), 4, 'X'))
        ps += [disco(lado @ Matrix.Translation(((0, a, 0) if i < 2 else (a, 0, 0))), .024, 'tijolo3', 6, .1, 'furo', i * 3 + k) for k, a in enumerate((-.040, .040) if i < 2 else (-.085, 0, .085))]
    soltar(ps, 'tijolo')


# ------------------------------------------------------------------ lista
ALCANCE = dict(pizza=.10, selo=.08, cupom=.08, mapinha=.08)
PECAS = {'Item_' + n[5:]: (f, 400, ALCANCE.get(n[5:], .13), 'solta') for n, f in list(globals().items()) if n.startswith('item_')}

if __name__ == '__main__': principal(PECAS, CORES, 'itens')
