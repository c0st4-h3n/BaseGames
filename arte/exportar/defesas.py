"""Defesas novas (defesas.glb e defesas.json): o repolho de mentira e o esguicho.

Origem no centro do quadrado, no chao, frente para +Z da Godot. `Esguicho_topo` tem a origem no eixo e gira em Y; `Jato` tem a origem no meio e aponta para +Z.
Uso: python defesas.py [--saida PASTA] [Nome Nome*]
"""
import os
import numpy as np
from massa import *
import massa, glb
from criacao import CORES as CORES_CRIACAO, argumentos, escrever_json, escrever_pecas, gd, monte, ripa, tubos
from fazenda import por_malha, soltar, G_
from maquinas import cor, fosco, lista, polar

CORES = dict(CORES_CRIACAO, tinta='#5DBB63', tinta2='#8BD36F', tinta3='#3F9450', traco='#24502F', tinta_branca='#FFFBEF', agua_clara='#9FE3F5')
EIXO_ESGUICHO = .50
BICO = (0, -.560, .400)


def lustrar(*nomes):
    for o in B.COL.objects:
        for p in REG.get(o.name, ()):
            if p.nome in nomes: p.alfa[:] = POLIDA


# ------------------------------------------------------------------ isca
C_ISCA, R_ISCA, TOMBO_CARA = V((0, 0, .50)), .285, 15        # a cara olha um pouco para cima, para a camera


def na_isca(x, z, fora=.0):
    """Ponto na frente da bola, na coluna x e altura z a partir do meio dela."""
    r = R_ISCA; y = -math.sqrt(max(1e-4, r * r - x * x - z * z)); n = Matrix.Rotation(R(-TOMBO_CARA), 3, 'X') @ V((x, y, z)).normalized(); return C_ISCA + n * (r + fora), n


def pincelada(pts, larg, cor_, nome, i=0, fora=.012, ponta=.45):
    """Traco de tinta grossa sobre a bola: fita que comeca gorda e acaba fina."""
    q = [na_isca(x, z, fora) for x, z in pts]; v, t = [], []; n = len(q)
    for k, (p, m) in enumerate(q):
        d = (q[min(k + 1, n - 1)][0] - q[max(k - 1, 0)][0]).normalized(); l = d.cross(m).normalized(); w = larg / 2 * (ponta if k in (0, n - 1) else 1)
        v += [tuple(p + l * w - m * .010), tuple(p + m * .006), tuple(p - l * w - m * .010)]
    for k in range(n - 1): a = 3 * k; t += [(a, a + 1, a + 4), (a, a + 4, a + 3), (a + 1, a + 2, a + 5), (a + 1, a + 5, a + 4)]
    f = np.cross(np.array(v[1]) - v[0], np.array(v[4]) - v[0]) @ np.array(q[0][1]); return por_malha(v, t if f > 0 else [x[::-1] for x in t], cor_, nome, i)


def mancha_tinta(x, z, rx, rz, cor_, nome, i=0, fora=.012, n=9, seme=0):
    """Bolota chata de tinta colada na bola."""
    g = random.Random(seme + i); an = [2 * math.pi * k / n for k in range(n)]; q = [na_isca(x + rx * math.cos(a) * g.uniform(.92, 1.08), z + rz * math.sin(a) * g.uniform(.92, 1.08), 0) for a in an]; c, m = na_isca(x, z, fora)
    v = [tuple(p - k * .006) for p, k in q] + [tuple(p + (c - p) * .22 + k * fora * .8) for p, k in q] + [tuple(c)]
    return por_malha(v, [y for k in range(n) for j in [(k + 1) % n] for y in ((k, j, n + j), (k, n + j, n + k), (n + k, n + j, 2 * n))], cor_, nome, i)


def pe_da_isca():
    """Cruz de ripas pregada num toco: brinquedo de quintal, nao planta."""
    m = G_('madeira2', 'cruz'); m.caixa((.74, .13, .060), (0, 0, .032), (0, 0, 38)); m.caixa((.74, .13, .060), (0, .0, .056), (0, 0, -40)); m.fim(bevel=.018); t = G_('madeira', 'toco'); t.membro((0, 0, .05), (0, .01, .30), .058, segs=7); t.fim()


def balde_de_tinta(x, y, tombado=False):
    M = Matrix.Translation((x, y, .012 if not tombado else .085)) @ (Matrix.Rotation(R(96), 4, 'X') @ Matrix.Rotation(R(18), 4, 'Y') if tombado else Matrix()); b = G_('lata', 'latinha'); b.torno([(0, 0), (.082, 0), (.082, .135), (.066, .135), (.066, .112), (0, .112)], segs=9, M=M); b.fim(bevel=0); t = G_('tinta', 'tinta_lata'); t.cone(.068, .066, .012, (0, 0, .112), segs=9, M=M)
    if not tombado: t.membro((x - .035, y - .083, .135), (x - .038, y - .088, .055), .020, .026, segs=5)
    t.fim(bevel=0)
    if not tombado: p = G_('madeira2', 'pincel'); p.membro((x + .02, y + .01, .10), (x + .10, y + .05, .30), .017, .022, segs=5); p.fim(bevel=0)


def isca(comida=False):
    """Bola pintada de repolho, com cara feliz e torta. Comida: sobra a casca, com o recheio de palha aparecendo."""
    pe_da_isca(); c, r = C_ISCA, R_ISCA
    if not comida:
        b = G_('tinta2', 'bola'); b.bola(r, c, irr=0); b.fim(); f = G_('tinta', 'folhas')
        for i, a in enumerate((20, 90, 160, 212, 328)): f.bola(.205, (c.x + .195 * math.cos(R(a)), c.y + .195 * math.sin(R(a)), c.z - .135 - .02 * (i % 2)), (.36, 1.02, .98), (0, 32, a), irr=0)
        f.bola(.19, (c.x, c.y - .150, c.z - .235), (1.05, .36, .72), (50, 0, 0), irr=0)
        for a, z in ((60, .02), (120, .035), (180, -.01), (0, .0)): f.bola(.175, (c.x + .225 * math.cos(R(a)), c.y + .225 * math.sin(R(a)), c.z + z), (.34, .95, .98), (0, 8, a), irr=0)
        f.fim(); t = G_('tinta3', 'cabinho'); tubos(t, [c + V((0, .02, r - .02)), c + V((.01, .02, r + .06)), c + V((.055, .0, r + .105))], .034, 6); t.fim()
        # cara: olhos de tamanhos diferentes, sorriso torto, bochecha, tinta escorrendo
        ps = [mancha_tinta(-.100, .055, .066, .078, 'tinta_branca', 'olho_pintado', 0, .012), mancha_tinta(.108, .068, .056, .064, 'tinta_branca', 'olho_pintado', 1, .012), mancha_tinta(-.082, .046, .032, .040, 'olho', 'pupila', 2, .022, 7), mancha_tinta(.088, .072, .030, .036, 'olho', 'pupila', 3, .022, 7),
              mancha_tinta(-.185, -.045, .040, .032, 'flor', 'bochechas', 4, .010, 7), mancha_tinta(.188, -.030, .040, .032, 'flor', 'bochechas', 5, .010, 7),
              pincelada([(-.130, -.055), (-.070, -.112), (.0, -.132), (.080, -.104), (.142, -.035)], .040, 'traco', 'sorriso', 6, .014, .7), pincelada([(-.165, .148), (-.112, .182), (-.055, .176)], .028, 'traco', 'sobrancelha', 7), pincelada([(.062, .196), (.118, .208), (.168, .172)], .028, 'traco', 'sobrancelha', 8),
              mancha_tinta(.030, -.140, .034, .030, 'crista', 'lingua', 9, .020, 7)]
        for i, p in enumerate(ps):
            if p.nome == 'pupila': p.alfa[:] = FOSCA
        soltar(ps, 'cara'); balde_de_tinta(.345, -.330)
        return
    # casca mordida: a beirada sobe e desce como mordida, mais alta na esquerda da frente, onde sobrou um olho
    n = 20; az = [2 * math.pi * i / n for i in range(n)]; alto = [(.115 if 3.7 < a < 4.75 else -.055 if a > 5.0 or a < .7 else .01) + (.045 if i % 3 == 0 else -.030 if i % 3 == 1 else .0) for i, a in enumerate(az)]; v, t = [], []; hs = (-.94, -.70, -.38)
    for k in range(5):
        for i, a in enumerate(az):
            z = hs[k] * r if k < 3 else (hs[2] * r + (alto[i] - hs[2] * r) * (.55 if k == 3 else 1)); q = math.sqrt(max(0, r * r - z * z)); v.append((c.x + q * math.cos(a), c.y + q * math.sin(a), c.z + z))
    for i, a in enumerate(az): z = alto[i] - .012; q = math.sqrt(r * r - z * z) - .045; v.append((c.x + q * math.cos(a), c.y + q * math.sin(a), c.z + z))
    for i, a in enumerate(az): v.append((c.x + .17 * math.cos(a), c.y + .17 * math.sin(a), c.z - .10))
    for k in range(6):
        for i in range(n): j = (i + 1) % n; x, y = k * n, (k + 1) * n; t += [(x + i, x + j, y + j), (x + i, y + j, y + i)]
    p = por_malha(v, t, 'tinta2', 'casca', 0, 70); m = np.arange(len(t)) >= 8 * n; p.cor[m] = cor('juta'); soltar([p], 'casca')
    monte((c.x, c.y, c.z - .13), .20, .20, .13, 'palha_sol', 'palha', 11, 5); s = G_('palha_som', 'fiapos')
    for a, l, h, x in ((285, .22, .20, .10), (320, .24, .12, .12), (20, .20, .20, .11), (70, .17, .22, .08), (345, .13, .25, .05)): d = polar(1, a); s.membro((c.x + d[0] * x, c.y + d[1] * x, c.z - .05), (c.x + d[0] * (x + l), c.y + d[1] * (x + l), c.z - .05 + h), .020, .012, segs=4)
    s.fim(bevel=0); f = G_('tinta', 'folhas'); [f.bola(.200, (c.x + .195 * math.cos(R(a)), c.y + .195 * math.sin(R(a)), c.z - .150), (.36, 1.0, .92), (0, 34, a), irr=0) for a in (30, 90, 150, 212)]; f.bola(.17, (.32, -.27, .035), (1.05, .85, .20), (6, -8, 20), irr=0); f.bola(.12, (-.36, .10, .035), (1.1, .8, .22), (-4, 6, 70), irr=0); f.fim()
    ps = [mancha_tinta(-.098, .040, .062, .060, 'tinta_branca', 'olho_pintado', 0, .012), mancha_tinta(-.185, -.055, .036, .030, 'flor', 'bochechas', 4, .010, 7), pincelada([(-.145, -.125), (-.085, -.088), (-.015, -.090), (.055, -.120)], .036, 'traco', 'sorriso', 6, .014, .7)]
    ps += [pincelada([(-.098 + s_ * .028, .040 + .028), (-.098, .040), (-.098 - s_ * .028, .040 - .028)], .020, 'olho', 'xis', 7 + s_, .022, .9) for s_ in (-1, 1)]; [p_.alfa.__setitem__(slice(None), FOSCA) for p_ in ps]; soltar(ps, 'cara')
    # o outro olho caiu no chao
    e = G_('tinta_branca', 'olho_caido'); e.bola(.062, (.07, -.40, .022), (1, 1, .34), irr=0); e.fim(bevel=0); e = G_('traco', 'pupila_caida'); e.bola(.030, (.075, -.405, .040), (1, 1, .30), irr=0); e.fim(bevel=0); balde_de_tinta(-.33, -.33, True)


# ------------------------------------------------------------------ esguicho
def esguicho_base():
    """Tina baixa de pedra com agua, e o pe de madeira onde o regador gira."""
    b = G_('pedra', 'tina'); b.torno([(0, 0), (.42, 0), (.445, .10), (.42, .21), (.345, .22), (.325, .13), (0, .13)], segs=12); b.fim(bevel=.02); a = G_('agua', 'agua'); a.cone(.345, .345, .012, (0, 0, .158), segs=12); a.fim(bevel=0)
    g = G_('agua_clara', 'ondas'); [g.bola(r, (x, y, .170), (1.5, .8, .18), (0, 0, k), irr=0) for x, y, r, k in ((-.20, -.17, .050, 20), (.22, -.12, .040, -30), (.10, -.25, .030, 0))]; g.fim(bevel=0); lustrar('agua', 'ondas')
    p = G_('madeira', 'pe'); p.membro((0, 0, .10), (0, 0, EIXO_ESGUICHO - .09), .080, .072, segs=8); p.fim(); m = G_('azul_escuro', 'giro'); m.cone(.150, .130, .075, (0, 0, EIXO_ESGUICHO - .085), segs=10); m.fim(bevel=.02)
    t = G_('verde_folha', 'mato'); [t.membro(polar(.43, k, 0), polar(.475, k + 4, h), .030, .012, segs=4) for k, h in ((214, .13), (226, .17), (330, .15))]; t.fim(bevel=0)


def esguicho_topo():
    """Regador gordo que gira: bojo azul, bico comprido e a flor de cobre de onde sai a agua."""
    b = G_('azul', 'bojo'); b.bola(.235, (0, .06, .215), (.98, 1.08, .92), irr=0); b.fim(); g = G_('creme', 'faixa'); g.torno([(.20, -.030), (.243, -.030), (.243, .030), (.20, .030)], esc=(.99, 1.09, 1), pos=(0, .06, .205), segs=14); g.fim(bevel=0); t = G_('azul_escuro', 'tampa'); t.cone(.120, .105, .055, (0, .06, .415), segs=10); t.fim(bevel=.015); o = G_('ouro', 'pino'); o.bola(.040, (0, .06, .490), irr=0); o.fim()
    s = G_('azul', 'bico'); s.membro((0, -.10, .150), (0, -.440, .345), .078, .046, segs=8); s.fim(); d = V((0, -.86, .50)).normalized(); k = V((0, -.420, .333)); M = Matrix.Translation(k) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4(); f = G_('ouro', 'flor'); f.torno([(0, 0), (.048, 0), (.125, .095), (.128, .125), (.0, .125)], segs=10, M=M); f.fim(bevel=.012)
    c = G_('creme', 'crivo'); c.cone(.100, .096, .016, (0, 0, .122), segs=10, M=M); c.fim(bevel=0); h = G_('agua', 'furos'); [h.bola(.017, M @ V((.055 * math.cos(a), .055 * math.sin(a), .140)), irr=0) for a in np.arange(5) * 2 * math.pi / 5]; h.bola(.017, M @ V((0, 0, .140)), irr=0); h.fim(bevel=0)
    al = G_('madeira', 'alca'); tubos(al, [(0, .255, .32), (0, .375, .375), (0, .430, .27), (0, .375, .13), (0, .26, .10)], .036, 6); al.fim()


def esguicho():
    """Os dois juntos, para a previa e a foto."""
    esguicho_base(); antes = set(o.name for o in B.COL.objects); esguicho_topo(); M = np.eye(4); M[2, 3] = EIXO_ESGUICHO
    for o in B.COL.objects:
        if o.name not in antes: REG[o.name] = [p.mover(M) for p in REG[o.name]]


def jato():
    """Gota comprida: cabeca redonda na frente, rabinho atras."""
    n = 6; an = [(-.235, .030), (-.170, .060), (-.080, .066), (.050, .042)]; v = [(0, -.275, 0)] + [(r * math.cos(2 * math.pi * i / n), y, r * math.sin(2 * math.pi * i / n)) for y, r in an for i in range(n)] + [(0, .275, 0)]; k = len(v) - 1
    t = [x for i in range(n) for j in [(i + 1) % n] for x in ((0, 1 + i, 1 + j), (k, 1 + 3 * n + j, 1 + 3 * n + i))] + [x for q in range(3) for i in range(n) for j in [(i + 1) % n] for x in ((1 + q * n + i, 1 + (q + 1) * n + i, 1 + (q + 1) * n + j), (1 + q * n + i, 1 + (q + 1) * n + j, 1 + q * n + j))]
    p = Prim(v, t, 'agua_clara', 'jato', alfa=POLIDA); soltar([p], 'jato')


UM = dict(minimo=5, aresta=.9, variar=.03)
PECAS = {'Isca': (isca, 1200, UM, .30, 'chao'), 'Isca_comida': (lambda: isca(True), 1300, UM, .30, 'chao'), 'Esguicho_base': (esguicho_base, 550, UM, .25, 'chao'), 'Esguicho_topo': (esguicho_topo, 900, UM, .22, 'eixo'), 'Esguicho': (esguicho, 1400, UM, .25, 'chao'), 'Jato': (jato, 60, {}, .05, 'solta')}


def pontos(saida=SAIDA):
    """`Esguicho.topo` a partir do chao do quadrado; `Esguicho_topo.bico` a partir do eixo do topo, antes de girar."""
    d = {'Esguicho': dict(topo=[0., EIXO_ESGUICHO, 0.]), 'Esguicho_topo': dict(bico=gd(BICO)), 'Isca': dict(cara=gd((0, -.30, .52)))}; escrever_json(os.path.join(saida, 'defesas.json'), d); return d


def principal():
    quais, saida = argumentos(); comecar(); B.E.cores.update(CORES); g = glb.Glb(); escrever_pecas(g, PECAS, quais); g.salvar(os.path.join(saida, 'defesas.glb.tmp')); os.replace(os.path.join(saida, 'defesas.glb.tmp'), os.path.join(saida, 'defesas.glb')); pontos(saida)


if __name__ == '__main__': principal()
