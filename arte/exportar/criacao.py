"""Criacao (criacao.glb e criacao.json): tacho, queijeira e tear, e as ferramentas de modelar que trabalho.py, defesas.py e ressecados.py usam.

Frente de tudo = -Y do Blender = +Z da Godot. Origem no meio do lote, no chao.
Uso: python criacao.py [--saida PASTA] [Nome Nome*]      (com nomes, gera so essas pecas: use outra pasta)
RASCUNHO=1 pula o corte do que nao se ve e quase toda a sombra dos cantos: serve para olhar, nunca para entregar.
"""
import json, os, sys, time
import numpy as np
from massa import *
import massa, glb
from fazenda import por_malha, soltar, G_
from maquinas import CORES as CORES_MAQUINAS, polar, lista, secar, quebrar, trinca, remendo, fosco, centrar
from inimigos import mrot, mtr, mesc, em, achatar, pedrinha

CORES = dict(CORES_MAQUINAS, pena2='#EFC98F', crista='#E2463F', bico='#F2A32C', la='#FFF6E6', la2='#F0E0C6', cara='#A8745C', orelha_dentro='#F2A7A2', palha_sol='#F1CF73', palha_som='#DDB252',
             piso='#E3BC8C', ovo='#FFF1DC', cobre='#D0713F', cobre2='#A9532F', geleia='#CF2F52', geleia2='#EE6A83', tomate='#E8503A', folha_tomate='#4E9A45', queijo='#FFD25A',
             queijo2='#F4B93E', queijo_branco='#FFF8E6', soro='#F7EBAE', leite='#FFFDF6', fio='#FFF3DA', pano1='#4A8CC9', pano2='#FFD23F', pano3='#EE7FA8', pano4='#FFF4E2',
             lata='#C3D0DA')
RASCUNHO = os.environ.get('RASCUNHO') == '1'


# ------------------------------------------------------------------ ferramentas desta casa
def ripa(base, alto, larg, esp, giro=0, tomba=0, cor_='creme', nome='ripas', i=0):
    """Ripa em pe com a ponta redonda. `tomba` inclina para o lado; `giro` vira em volta do pe. A normal lisa faz a almofada."""
    w, e = larg / 2, esp / 2; c = [(-w, 0), (w, 0), (w * 1.08, alto - w * .85), (w * .48, alto), (-w * .48, alto), (-w * 1.08, alto - w * .85)]; n = len(c)
    M = Matrix.Translation(base) @ Matrix.Rotation(R(giro), 4, 'Z') @ Matrix.Rotation(R(tomba), 4, 'Y'); v = [tuple(M @ V((x, y, z))) for y in (-e, e) for x, z in c]
    t = [x for k in range(1, n - 1) for x in ((0, k, k + 1), (n, n + k + 1, n + k))] + [x for k in range(1, n) for j in [(k + 1) % n] for x in ((k, n + k, n + j), (k, n + j, j))]; return por_malha(v, t, cor_, nome, i, 100)


def _fio(pts, r, n, fecha=False):
    """Aneis de n lados em volta de uma linha. Devolve vertices, triangulos e quantos aneis."""
    P_ = [V(p) for p in pts]; k = len(P_); r = r if isinstance(r, (list, tuple)) else [r] * k; v = []; lado = None
    for q, p in enumerate(P_):
        a, b = P_[(q - 1) % k if fecha else max(0, q - 1)], P_[(q + 1) % k if fecha else min(k - 1, q + 1)]; d = (b - a).normalized(); lado = (V((0, 0, 1)) if abs(d.z) < .9 else V((0, -1, 0))) if lado is None else lado; lado = (lado - d * lado.dot(d)).normalized(); o = d.cross(lado); v += [tuple(p + (lado * math.cos(2 * math.pi * i / n) + o * math.sin(2 * math.pi * i / n)) * r[q]) for i in range(n)]
    return v, [x for q in range(k if fecha else k - 1) for i in range(n) for a, b, j in [(q * n, (q + 1) % k * n, (i + 1) % n)] for x in ((a + i, a + j, b + j), (a + i, b + j, b + i))], k


def corda(pts, r, cor_, nome, i=0, n=3, fecha=False):
    """Fio de poucos lados, aberto nas pontas: a normal lisa ja o faz redondo."""
    v, t, _ = _fio(pts, r, n, fecha); return por_malha(v, t, cor_, nome, i)


def tubos(g, pts, r, segs=5, r2=None):
    """Rolinho por varios pontos."""
    r2 = r if r2 is None else r2; k = len(pts) - 1
    if r2 == r:
        for a, b in zip(pts, pts[1:]): g.membro(a, b, r, segs=segs)
    else:
        for i, (a, b) in enumerate(zip(pts, pts[1:])): g.membro(a, b, r + (r2 - r) * i / k, r + (r2 - r) * (i + 1) / k, segs=segs)


def piso(h, cor_='piso', seme=1, n=24):
    """Chao batido: um bolachao de massa com a beirada torta."""
    v = []
    for f, z in ((1., -.004), (.965, .030)):
        for i in range(n):
            a = 2 * math.pi * i / n; c, s = math.cos(a), math.sin(a); k = 1 / (abs(c) ** 7 + abs(s) ** 7) ** (1 / 7) * h * f * (1 - .035 * (1 + noise.noise(V((c * 2 + seme, s * 2, 3)))))
            v.append((c * k, s * k, z))
    v.append((0, 0, .034)); t = [x for i in range(n) for j in [(i + 1) % n] for x in ((i, j, n + j), (i, n + j, n + i), (n + i, n + j, 2 * n))]; soltar([por_malha(v, t, cor_, 'piso')], 'piso')


def monte(pos, rx, ry, alto, cor_, nome, n=12, seme=0):
    """Monte baixo e fofo, de beirada torta: palha, racao."""
    g = random.Random(seme); an = [2 * math.pi * i / n for i in range(n)]; v = []
    for f, z in ((1, -.01), (.93, .42), (.55, .92)):
        for a in an: k = f * g.uniform(.93, 1.07); v.append((pos[0] + rx * k * math.cos(a), pos[1] + ry * k * math.sin(a), pos[2] + alto * z * g.uniform(.85, 1.1)))
    v.append((pos[0], pos[1], pos[2] + alto)); t = [x for q in range(2) for i in range(n) for j in [(i + 1) % n] for x in ((q * n + i, q * n + j, (q + 1) * n + j), (q * n + i, (q + 1) * n + j, (q + 1) * n + i))] + [(2 * n + i, 2 * n + (i + 1) % n, 3 * n) for i in range(n)]; soltar([por_malha(v, t, cor_, nome)], nome)


def novelo(r, pos, cor_='la', cor2='la2', voltas=3, agulhas=False, giro=0):
    """Bola de fio: a bola e as voltas de rolinho por cima, em tres sentidos."""
    b = G_(cor_, 'novelo'); b.bola(r, pos, irr=.01); liso(b, 11 if r > .2 else 0); ps = []; p = V(pos); q = 12 if r > .2 else 9; w = .085 if r > .2 else .13
    for k in range(voltas):
        M = Matrix.Rotation(R(giro + 65 * k), 4, 'Z') @ Matrix.Rotation(R((22, 78, 48)[k % 3]), 4, 'X')
        for d in ((-.30, .30) if r > .2 and k < 1 else (0,)):      # cada volta e uma lombada: as duas beiradas entram na bola
            v = [tuple(p + M @ (V((c * math.cos(a), c * math.sin(a), h)) * r * f)) for a in np.arange(q) * 2 * math.pi / q for u, f in ((-w, .985), (0, 1.075), (w, .985)) for h in [d + u] for c in [math.sqrt(1 - h * h)]]
            ps.append(por_malha(v, [x for i in range(q) for a, b_ in [(i * 3, (i + 1) % q * 3)] for m in (0, 1) for x in ((a + m, b_ + m, b_ + m + 1), (a + m, b_ + m + 1, a + m + 1))], cor2, 'fio', len(ps)))
    soltar(ps, 'fio')
    if agulhas:
        a = G_('madeira', 'agulhas'); h = G_('pano2', 'cabecas')
        for s in (-1, 1): d = V((s * .62, -.25, .78)).normalized(); a.membro(p - d * r * .2, p + d * r * 1.75, r * .085, segs=5); h.bola(r * .17, p + d * r * 1.8, irr=0)
        a.fim(); h.fim()


def botao(pos, normal, rx, ry, alto, cor_, nome, i=0, n=7, M=Matrix(), funda=.3):
    """Gominho colado numa superficie: so a frente existe. `funda` e quanto da altura entra na pele, para nao abrir fresta."""
    T_ = M @ Matrix.Translation(pos) @ V(normal).normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4(); an = [2 * math.pi * (k + .5) / n for k in range(n)]
    return por_malha([tuple(T_ @ V((rx * math.cos(a), ry * math.sin(a), -alto * funda))) for a in an] + [tuple(T_ @ V((0, 0, alto)))], [(k, (k + 1) % n, n) for k in range(n)], cor_, nome, i)


def liso(g, minimo=15, **k):
    """`fim` de quem faz a silhueta: nunca fica com poucos lados, mesmo quando o resto da peca emagrece."""
    d = Q.dens; Q.dens = max(d, minimo); ob = g.fim(**k); Q.dens = d; return ob


# ------------------------------------------------------------------ tacho
BORDA_TACHO, CALDA = 1.00, .885


def tacho(rachado=False):
    """Fogareiro azul com um tacho de cobre maior que ele, cheio de geleia ate a boca."""
    b = G_('pedra', 'base'); b.torno([(0, 0), (.74, 0), (.76, .10), (.70, .15), (0, .15)], segs=14); ob = b.fim(); f = G_('azul', 'fogareiro'); f.torno([(0, .10), (.60, .10), (.64, .22), (.56, .56), (0, .56)], segs=14); of = f.fim()
    # boca do fogo
    n = 7; yy = lambda x, z: -math.sqrt((.655 - .24 * max(0, z - .22) / 1.) ** 2 - x * x) - .012; ab = [(.25 * math.cos(math.pi * i / n), .27 + .17 * math.sin(math.pi * i / n)) for i in range(n + 1)] + [(-.25, .16), (.25, .16)]
    soltar([por_malha([(x, yy(x, z), z) for x, z in ab] + [(0, yy(0, .27), .27)], [(i, (i + 1) % len(ab), len(ab)) for i in range(len(ab))], 'carvao', 'boca')], 'boca')
    ar = G_('creme', 'arco'); tubos(ar, [(.27, yy(.27, .16), .16)] + [(.275 * math.cos(math.pi * i / 6), yy(.275 * math.cos(math.pi * i / 6), .27), .27 + .19 * math.sin(math.pi * i / 6)) for i in range(7)] + [(-.27, yy(-.27, .16), .16)], .042, 6); oa = ar.fim()
    if not rachado:
        for x, w, h, c_, k in ((-.12, .07, .17, 'brasa', .02), (.12, .065, .15, 'brasa', .02), (0, .10, .235, 'brasa', .028), (0, .055, .13, 'chama', .044)):
            pts = [(-w, 0), (-w * .92, h * .34), (-w * .3, h * .62), (0, h), (w * .42, h * .6), (w * .95, h * .3), (w, 0)]; soltar([por_malha([(x + u, yy(x + u, .17 + z) - k, .17 + z) for u, z in pts] + [(x, yy(x, .2) - k - .012, .17 + h * .3)], [((i + 1) % 7, i, 7) for i in range(7)], c_, 'chama')], 'chama')
    le, mi = G_('madeira', 'lenha'), G_('juta', 'corte')
    for x, y, g, r in ((-.16, -.78, 78, .055), (.12, -.80, 101, .060), (.0, -.82, 86, .050)): d = V((math.cos(R(g)), math.sin(R(g)), 0)); c = V((x, y, .05 if r != .050 else .135)); le.membro(c + d * .18, c - d * .10, r, segs=6); mi.cone(r * .74, r * .7, .014, c - d * (.10 + r * .93), (90, 0, g - 90), segs=6)
    le.fim(); mi.fim(bevel=0)
    # tacho de cobre
    T_ = Matrix() if not rachado else Matrix.Translation((-.09, -.02, -.04)) @ Matrix.Rotation(R(8), 4, 'Y'); t = G_('cobre', 'tacho'); t.torno([(0, .50), (.36, .52), (.62, .66), (.755, .86), (.80, .955), (.865, .965), (.865, 1.015), (.79, 1.025), (.745, .95), (.70, .84), (0, .80)], segs=18, M=T_); ot = t.fim(bevel=.012)
    al = G_('cobre2', 'alcas')
    for s in (-1, 1): tubos(al, [T_ @ V((s * (.80 + .115 * math.sin(a)), .17 * math.cos(a), .93 + .10 * math.sin(a))) for a in np.linspace(0, math.pi, 6)], .034, 5)
    oal = al.fim(); no = 18
    if not rachado:
        v = [(.735 * math.cos(2 * math.pi * i / no), .735 * math.sin(2 * math.pi * i / no), CALDA - .02) for i in range(no)] + [(.42 * math.cos(2 * math.pi * (i + .5) / 9), .42 * math.sin(2 * math.pi * (i + .5) / 9), CALDA + .022 * math.sin(i * 2.1)) for i in range(9)] + [(0, 0, CALDA - .03)]
        tr = [q for i in range(9) for a, b_, c, d, e in [(2 * i, 2 * i + 1, (2 * i + 2) % 18, 18 + i, 18 + (i + 1) % 9)] for q in ((a, b_, d), (b_, c, d), (c, e, d), (d, e, 27))]; soltar([por_malha(v, tr, 'geleia', 'calda', 0, 180, alfa=POLIDA)], 'calda')
        g = G_('geleia2', 'bolhas'); [g.bola(r, (x, y, CALDA + .008), (1, 1, .72), irr=0) for x, y, r in ((-.38, -.30, .085), (.30, -.42, .066), (.46, .10, .078), (-.12, .40, .070), (-.52, .12, .050), (.06, -.55, .046))]; liso(g, 18, bevel=0); [p.alfa.__setitem__(slice(None), POLIDA) for ob_ in B.COL.objects if ob_.name.startswith('bolhas') for p in lista(ob_)]
        e = G_('geleia', 'escorrido'); [(e.membro((x * .845, y * .845, 1.012), (x * .885, y * .885, .95 - k), .036, .052, segs=6)) for a, k in ((292, .10), (246, .05)) for x, y in [polar(1, a)[:2]]]; e.fim(bevel=0); [p.alfa.__setitem__(slice(None), POLIDA) for ob_ in B.COL.objects if ob_.name.startswith('escorrido') for p in lista(ob_)]
    else:
        d = G_('seca2', 'crosta'); d.torno([(0, .84), (.60, .84), (.735, .885), (0, .87)], segs=14, M=T_); od = d.fim(bevel=.01)
    # caixote de tomate e potes prontos
    K = (-.66, -.70); k = G_('tabua', 'caixa'); [k.caixa((.40, .045, .19), (K[0], K[1] + s * .135, .115)) for s in (-1, 1)]; [k.caixa((.045, .27, .19), (K[0] + s * .180, K[1], .115)) for s in (-1, 1)]; ok = k.fim(bevel=.015)
    m = G_('tomate', 'tomates'); q = [(-.10, -.055), (.01, -.06), (.11, -.045), (-.055, .055), (.06, .06)] if not rachado else [(-.09, .02), (.08, -.03)]; [m.bola(.078, (K[0] + x, K[1] + y, .205), (1, 1, .86), irr=0) for x, y in q]; m.fim(); c = G_('folha_tomate', 'cabinhos'); [c.cone(.034, .012, .030, (K[0] + x, K[1] + y, .262), segs=4) for x, y in q]; c.fim(bevel=0)
    for i, (x, y, r, c_) in enumerate(((.60, -.74, .105, 'geleia'), (.80, -.58, .092, 'doce')) if not rachado else ((.62, -.74, .105, 'geleia'),)):
        g = G_(c_, 'pote'); g.torno([(0, 0), (r * .86, 0), (r, r * .25), (r, r * 1.35), (r * .72, r * 1.75), (0, r * 1.75)], pos=(x, y, 0), segs=9); g.fim(bevel=.012); lista(next(o for o in reversed(list(B.COL.objects)) if o.name.startswith('pote')))[0].alfa[:] = POLIDA; z = G_('tampa' if i == 0 else 'creme', 'paninho'); z.cone(r * 1.10, r * .72, r * .52, (x, y, r * 1.62), segs=9); z.fim(bevel=.012)
    if rachado:
        for o, q_ in ((ob, .30), (of, .34), (oa, .3), (ot, .42), (oal, .42), (ok, .3)): secar(o, q_)
        quebrar(of, [polar(.45, a, z) for a, z in ((250, .2), (296, .42), (340, .22), (30, .4), (120, .3), (200, .4))], .022, 2.5, {1: mtr(.42, -.80, .07) @ mrot(70, 0, 25) @ mesc(.5)}); oc = G_('carvao', 'oco'); oc.torno([(0, .12), (.52, .12), (.48, .55), (0, .55)], segs=9); oc.fim(bevel=0)
        no_fundo = lambda x, y: (tuple(T_ @ V((x, y, .874 + .020 * math.hypot(x, y)))), (.12, 0, 1))      # a calda secou: barro rachado
        for l, q_ in ((.066, ((-.52, .22), (-.30, .10), (-.20, -.12), (.06, -.18), (.14, -.42), (.06, -.60))), (.052, ((.06, -.18), (.26, -.04), (.30, .20), (.50, .30))), (.046, ((-.30, .10), (-.18, .34), (.02, .42))), (.044, ((-.20, -.12), (-.40, -.28), (-.42, -.46)))): trinca([no_fundo(*k_) for k_ in q_], l)
        remendo(T_ @ V((-.40, -.62, .83)), 238, 12, .24)


def tacho_colher():
    """Colher de pau enorme. Origem no meio do tacho, na altura da calda: girar em Y mexe a geleia."""
    c = G_('madeira2', 'cabo'); c.membro((.36, 0, .02), (-.20, 0, 1.12), .046, .040, segs=7); c.fim(); b = G_('madeira', 'ponta'); b.bola(.075, (-.215, 0, 1.15), irr=0); b.fim(); p = G_('madeira2', 'pa'); p.bola(.17, (.40, 0, -.045), (.42, 1.0, .85), (0, -24, 0), irr=0); p.fim()
    g = G_('geleia', 'melada'); g.torno([(0, -.02), (.13, -.02), (.12, .015), (.06, .035), (0, .035)], pos=(.36, 0, 0), segs=8); g.fim(bevel=0); [q.alfa.__setitem__(slice(None), POLIDA) for q in lista(next(o for o in B.COL.objects if o.name.startswith('melada')))]


# ------------------------------------------------------------------ queijeira
MESA_Q, PRENSA_ALTA, PRENSA_CURSO = .60, 1.16, .13


def queijo_inteiro(x, y, z, r, h, corte=None, cor_='queijo'):
    """Roda de queijo; `corte` = angulo da fatia que falta."""
    n = 12; a0 = 0 if corte is None else R(corte + 30); fim_ = 2 * math.pi if corte is None else R(corte + 330); an = np.linspace(a0, fim_, n + 1) if corte is not None else np.arange(n) * 2 * math.pi / n
    if corte is None: g = G_(cor_, 'queijo'); g.torno([(0, 0), (r * .94, 0), (r, h * .3), (r, h * .7), (r * .92, h), (0, h)], pos=(x, y, z), segs=n); return g.fim(bevel=.015)
    v = []; q = [(.0, 0), (r * .95, 0), (r, h * .5), (r * .93, h), (0, h)]
    for a in an: v += [(x + k * math.cos(a), y + k * math.sin(a), z + w) for k, w in q]
    m = len(q); t = [s for i in range(n) for k in range(m - 1) for s in ((i * m + k, (i + 1) * m + k, (i + 1) * m + k + 1), (i * m + k, (i + 1) * m + k + 1, i * m + k + 1))]; soltar([por_malha(v, t, cor_, 'queijo', 0, 50)], 'queijo')
    faces = [por_malha(v[:m], [(0, k + 1, k)[::-1] for k in range(1, m - 1)], 'queijo2', 'miolo', 1, 20), por_malha(v[-m:], [(0, k + 1, k) for k in range(1, m - 1)], 'queijo2', 'miolo', 2, 20)]; soltar(faces, 'miolo')


def queijeira(rachado=False):
    """Prensa de queijo: portico alto com parafuso, forma embaixo, soro pingando no balde e uma fatia furada de placa."""
    pe = G_('azul', 'bancada'); pe.caixa((1.44, .86, .50), (0, .16, .27)); op = pe.fim(); t = G_('tabua', 'tampo'); t.caixa((1.64, 1.04, .10), (0, .14, MESA_Q - .05)); ot = t.fim(); r_ = G_('tabua2', 'rodape'); r_.caixa((1.56, .96, .09), (0, .16, .045)); r_.fim()
    pt = G_('creme', 'paineis'); [pt.caixa((.44, .03, .28), (x, -.275, .29)) for x in (-.40, .40)]; pt.fim(bevel=.02)
    # portico
    Mx = Matrix() if not rachado else Matrix.Translation((0, .3, MESA_Q)) @ Matrix.Rotation(R(7), 4, 'Y') @ Matrix.Translation((0, -.3, -MESA_Q)); p = G_('madeira2', 'portico')
    p.caixa((.15, .17, 1.18), (-.42, .26, MESA_Q + .56), M=Mx)
    if not rachado: p.caixa((.15, .17, 1.18), (.42, .26, MESA_Q + .56))
    else: p.caixa((.15, .17, .42), (.42, .26, MESA_Q + .18), (0, 4, 0)); p.caixa((.15, .17, .66), (.60, .22, MESA_Q + .82), (0, -13, 0))
    p.caixa((1.14, .22, .19), (0, .26, 1.74), M=Mx); oq = p.fim(); an = G_('metal2', 'porca'); an.cone(.135, .125, .23, (0, .26, 1.625), segs=9, M=Mx); an.fim(bevel=.02)
    # placa: fatia de queijo furada, de frente
    S = Mx @ Matrix.Translation((0, .20, 1.83)) @ Matrix.Rotation(R(-8), 4, 'X'); q = [(-.34, 0), (.34, 0), (.34, .16), (-.34, .36)]; bz = [(-.31, .0), (.31, .0), (.35, .04), (.345, .14), (.31, .175), (-.29, .37), (-.335, .345), (-.35, .04)]; n = len(bz)
    v = [tuple(S @ V((x * f, y, .02 + z * f))) for y, f in ((-.10, .94), (-.075, 1), (.075, 1), (.10, .94)) for x, z in bz]; tr = [(0, k, k + 1) for k in range(1, n - 1)] + [(3 * n, 3 * n + k + 1, 3 * n + k) for k in range(1, n - 1)] + [x for a in range(3) for k in range(n) for j in [(k + 1) % n] for x in ((a * n + k, (a + 1) * n + k, (a + 1) * n + j), (a * n + k, (a + 1) * n + j, a * n + j))]; soltar([Prim(v, tr, 'queijo', 'fatia', 0, 60)], 'fatia'); of = next(o for o in B.COL.objects if o.name.startswith('fatia'))
    fu = G_('queijo2', 'furos'); [fu.cone(r, r * .9, .012, S @ V((x, -.098, z + .02)), (90 - 8, 0, 0), segs=8) for x, z, r in ((-.21, .20, .058), (-.06, .11, .040), (.08, .14, .050), (.23, .08, .036), (-.24, .07, .034))]; fu.fim(bevel=0)
    # forma com o queijo e a bica do soro
    Q0 = (0, .18); f = G_('madeira', 'forma'); f.torno([(0, 0), (.33, 0), (.33, .24), (.285, .245), (.27, .20), (0, .20)], pos=(*Q0, MESA_Q), segs=14); f.fim(bevel=.012); a = G_('ouro', 'aros'); [a.torno([(.31, z - .022), (.345, z - .022), (.345, z + .022), (.31, z + .022)], pos=(*Q0, MESA_Q), segs=14) for z in (.06, .18)]; a.fim(bevel=0)
    qb = G_('queijo_branco', 'massa_queijo'); qb.torno([(0, .19), (.27, .19), (.262, .285), (0, .30)], pos=(*Q0, MESA_Q), segs=12); qb.fim(bevel=.02)
    bi = G_('metal2', 'bica'); bi.membro((0, -.13, MESA_Q + .055), (0, -.41, MESA_Q + .022), .034, .030, segs=6); bi.fim()
    BX = (0, -.60); bl = G_('lata', 'balde'); bl.torno([(0, 0), (.145, 0), (.19, .26), (.158, .265), (.145, .20), (0, .20)], pos=(*BX, 0), segs=10); bl.fim(bevel=.012); so = G_('soro', 'soro'); so.cone(.150, .150, .012, (*BX, .213), segs=9)
    if not rachado: so.membro((0, -.44, MESA_Q + .01), (0, -.545, MESA_Q - .10), .020, segs=5); so.membro((0, -.545, MESA_Q - .10), (0, -.56, .22), .020, .028, segs=5)
    so.fim(bevel=0); [x.alfa.__setitem__(slice(None), POLIDA) for x in lista(next(o for o in B.COL.objects if o.name.startswith('balde')))]
    # queijos prontos e latao de leite
    o1 = queijo_inteiro(-.60, .02, MESA_Q, .185, .125); queijo_inteiro(-.605, .03, MESA_Q + .13, .165, .115, 285); queijo_inteiro(.62, -.02, MESA_Q, .15, .11, None, 'queijo2')
    LX = (.62, -.58); l = G_('lata', 'latao'); l.torno([(0, 0), (.17, 0), (.185, .05), (.185, .30), (.105, .42), (.105, .48), (0, .48)], pos=(*LX, 0), segs=11); l.cone(.135, .125, .055, (*LX, .485), segs=9); l.bola(.036, (*LX, .555), irr=0); l.membro((LX[0] - .17, LX[1], .33), (LX[0] - .19, LX[1], .24), .020, segs=4); l.membro((LX[0] + .17, LX[1], .33), (LX[0] + .19, LX[1], .24), .020, segs=4); l.fim(bevel=.015); [x.alfa.__setitem__(slice(None), POLIDA) for x in lista(next(o for o in B.COL.objects if o.name.startswith('latao')))]
    g = G_('azul', 'gota_placa'); g.bola(.062, (LX[0], LX[1] - .180, .165), (1, .28, 1.15), irr=0); g.fim(bevel=0)
    if rachado:
        for o, k in ((op, .34), (ot, .3), (oq, .32), (of, .34)): secar(o, k)
        quebrar(op, [(-.5, -.1, .4), (-.15, -.15, .2), (.25, -.15, .42), (.6, -.1, .2), (0, .4, .3)], .020, 1.5, {2: None}); oc = G_('carvao', 'oco'); oc.caixa((1.34, .76, .46), (0, .16, .27)); oc.fim(bevel=0)
        c = lambda x, y: ((x, y, MESA_Q + .004), (0, 0, 1)); trinca([c(.18, -.37), c(.27, -.24), c(.38, -.18), c(.46, .0), c(.58, .12), c(.62, .30)], .055); trinca([c(.38, -.18), c(.52, -.26), c(.66, -.24)], .040); remendo((-.24, -.315, .32), 270, 8, .26)
        s = G_('soro', 'poca'); s.bola(.20, (.10, -.78, .0), (1.5, .6, .10), irr=.10); s.fim(bevel=0); [x.alfa.__setitem__(slice(None), POLIDA) for x in lista(next(o for o in B.COL.objects if o.name.startswith('poca')))]


def queijeira_prensa():
    """Parafuso com cabo atravessado (abaixo da travessa, para nao furar a placa) e o prato que aperta. Origem no meio da face de baixo do prato: desce em Y e pode girar."""
    p = G_('madeira', 'prato'); p.cone(.262, .245, .085, (0, 0, 0), segs=14); p.fim(bevel=.02); e = G_('ouro', 'cubo'); e.cone(.10, .075, .07, (0, 0, .085), segs=8); e.fim(bevel=.012)
    s = G_('metal2', 'rosca'); z0, z1 = .13, .66; n = 6
    s.torno([(0, z0)] + [(r, z0 + (z1 - z0) * (i + .5 * k) / n) for i in range(n) for k, r in ((0, .062), (1, .044))] + [(.05, z1), (0, z1)], segs=7); s.fim(bevel=0); c = G_('madeira2', 'cabo'); c.membro((-.25, 0, .26), (.25, 0, .26), .040, segs=6); c.fim(); b = G_('azul', 'bolas'); [b.bola(.062, (x * .255, 0, .26), irr=0) for x in (-1, 1)]; b.fim()


# ------------------------------------------------------------------ tear
TOMBO_TEAR = 24        # o quadro deita para tras: de cima se ve o pano inteiro
PE_TEAR = (0, -.16, .30)


def no_tear(x, h, fora=0.):
    """Ponto do quadro do tear: x para o lado, h ao longo dele, `fora` para a frente."""
    a = R(TOMBO_TEAR); return V((PE_TEAR[0] + x, PE_TEAR[1] + h * math.sin(a) - fora * math.cos(a), PE_TEAR[2] + h * math.cos(a) + fora * math.sin(a)))


def tear(rachado=False):
    """Tear de pe, inclinado: fio esticado em cima, pano colorido saindo embaixo, cesto de novelos do lado."""
    L, H = .70, 1.52; b = G_('azul', 'pes')
    for s in (-1, 1): b.caixa((.17, 1.40, .15), (s * (L + .02), .16, .075)); b.membro(no_tear(s * (L + .02), .86), (s * (L + .02), .78, .10), .062, segs=6)
    ob = b.fim(); m = G_('madeira2', 'quadro')
    if not rachado: m.membro(no_tear(-L, -.22), no_tear(-L, H), .080, segs=7); m.membro(no_tear(L, -.22), no_tear(L, H), .080, segs=7); m.membro(no_tear(-L - .12, H - .10), no_tear(L + .12, H - .10), .076, segs=7)
    else: m.membro(no_tear(-L, -.22), no_tear(-L, H), .080, segs=7); m.membro(no_tear(L, -.22), no_tear(L, .66), .080, segs=7); m.membro(no_tear(L - .04, .70, .07), no_tear(L + .10, H - .24, .20), .078, segs=7); m.membro(no_tear(-L - .12, H - .06), no_tear(L + .10, H - .46, .06), .076, segs=7)
    om = m.fim(); f = G_('ouro', 'pontas'); [f.bola(.098, no_tear(s * L, H + .03) if not (rachado and s > 0) else no_tear(L + .11, H - .18, .22), irr=0) for s in (-1, 1)]; f.fim()
    # rolo do pano pronto
    ro = G_('pano1', 'rolo'); ro.membro(no_tear(-L + .09, .02), no_tear(L - .09, .02), .125, segs=10); ro.fim(); li = G_('pano2', 'listra_rolo'); [li.torno([(.10, -.035), (.147, -.035), (.147, .035), (.10, .035)], M=Matrix.Translation(no_tear(x, .02)) @ Matrix.Rotation(R(90), 4, 'Y'), segs=10) for x in (-.36, 0, .36)]; li.fim(bevel=0)
    # pano: grade com desenho em zigue-zague
    nx, ny, W, H0, H1 = 12, 7, .585, .06, .74; sup = lambda i: H1 + .018 * math.sin(i * 1.9) - (.20 * (i > nx * .62) * (i - nx * .62) / (nx * .38) if rachado else 0); v = [tuple(no_tear(-W + 2 * W * i / nx, H0 + (sup(i) - H0) * j / ny, .030 + .012 * math.sin(i * 1.3 + j))) for j in range(ny + 1) for i in range(nx + 1)]; t, cs = [], []
    cor_ = lambda i, j: 'pano1' if j in (0, ny - 1) else ('pano3', 'pano4', 'pano2', 'pano4')[int(j + abs(i % 6 - 2.5) + .5) % 4]
    for j in range(ny):
        for i in range(nx): a = j * (nx + 1) + i; c = cor_(i, j); t += [(a, a + 1, a + nx + 2), (a, a + nx + 2, a + nx + 1)]; cs += [c, c]
    p = por_malha(v, t, 'pano4', 'pano'); p.cor = np.array([B.rgb(B.E.cores[c])[:3] for c in cs]); soltar([p], 'pano')
    # fio esticado
    ps = []; n = 13; topo = lambda x: H - .12 if not rachado else H - .10 - .22 * max(0, x + L) / (2 * L)
    for i in range(n):
        x = -W + .03 + (2 * W - .06) * i / (n - 1)
        if rachado and i in (5, 8, 9, 11): q = [no_tear(x, topo(x), .02), no_tear(x + .02, topo(x) - .16, .10), no_tear(x + .06, topo(x) - .30 - .03 * (i % 3), .07)]
        else: q = [no_tear(x, .72, .025), no_tear(x, topo(x), .02)]
        l = .017; v = [tuple(c + V((s * l, 0, 0)) + (V((0, -.012, .006)) if s == 0 else V())) for c in q for s in (-1, 0, 1)]; ps.append(por_malha(v, [y for k in range(len(q) - 1) for a in (0, 1) for y in ((k * 3 + a, k * 3 + a + 1, k * 3 + a + 4), (k * 3 + a, k * 3 + a + 4, k * 3 + a + 3))], 'fio', 'fios', i)); 
        if rachado and i in (5, 8, 9, 11): ps[-1].t = ps[-1].t[:, ::-1]; ps[-1].cn = -ps[-1].cn[:, ::-1] if False else normais(ps[-1].v, ps[-1].t, 180)
    soltar(ps, 'fios')
    # cesto de novelos e um rolo de tecido pronto
    N = (.56, -.64); q = G_('tabua2', 'cesto'); q.torno([(0, 0), (.20, 0), (.27, .20), (.225, .205), (.20, .12), (0, .12)], pos=(*N, 0), segs=11); oq = q.fim(bevel=.012)
    novelo(.140, (N[0] - .11, N[1] - .05, .24), 'pano3', 'geleia', 2, giro=20); novelo(.130, (N[0] + .12, N[1] - .02, .235), 'pano2', 'doce', 2, giro=70); novelo(.145, (N[0] + .01, N[1] + .09, .30), 'la', 'pena2', 2, giro=120)
    tc = G_('pano1', 'tecido'); tc.membro((-.78, -.70, .12), (-.30, -.80, .12), .115, segs=10); tc.fim(); d = V((-.48, .10, 0)).normalized(); li = G_('pano4', 'listra_tecido'); [li.torno([(.09, -.035), (.126, -.035), (.126, .035), (.09, .035)], M=Matrix.Translation(V((-.54, -.75, .12)) + d * k) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4(), segs=10) for k in (-.13, .13)]; li.fim(bevel=0)
    if rachado:
        for o, k in ((ob, .34), (om, .34), (oq, .3)): secar(o, k)
        for o in B.COL.objects:
            if o.name.startswith(('pano', 'rolo')): secar(o, .22)
        l = G_('juta', 'farpas'); c = no_tear(L, .70); [l.cone(.034, .002, .12, c + V((x, y, -.02)), (g, h, 0), segs=4) for x, y, g, h in ((-.03, -.02, 20, -8), (.035, .0, 10, 14), (0, .03, -6, 0))]; l.fim(bevel=0); a = lambda x, h: (tuple(no_tear(x, h, .083)), (0, -1, .4)); trinca([a(-L - .02, .50), a(-L + .02, .62), a(-L - .02, .74), a(-L + .015, .86)], .040); remendo(no_tear(-L, .30, .09), 270, 0, .20)


def tear_pente():
    """Pente que bate o fio. Origem no meio da barra; ja vem inclinado como o quadro, e so subir e descer entre `pente` e `pente_ate`."""
    a = Matrix.Rotation(R(-TOMBO_TEAR), 4, 'X'); b = G_('madeira', 'barra'); b.membro((-.74, 0, .02), (.74, 0, .02), .056, segs=7, M=a); b.fim(); k = G_('azul', 'punhos'); [k.bola(.080, (s * .76, 0, .02), M=a, irr=0) for s in (-1, 1)]; k.fim(); ps = []
    for i in range(12): x = -.555 + 1.11 * i / 11; p = ripa((x, 0, 0), .135, .042, .030, 0, 0, 'tabua', 'dentes', i); ps.append(p.mover(np.array(a) @ mrot(180, 0, 0)))
    soltar(ps, 'dentes')


# ------------------------------------------------------------------ escrever
GRANDE = dict(minimo=5, aresta=1.2, torto=.010, variar=.035); LEVE = dict(minimo=5, variar=.03)
# nome: (funcao, limite, ajustes, alcance da sombra dos cantos, 'chao' ou 'eixo')
PECAS = {
    'Tacho': (tacho, 2000, GRANDE, .40, 'chao'), 'Tacho_colher': (tacho_colher, 260, LEVE, .2, 'eixo'), 'Tacho_rachado': (lambda: tacho(True), 2000, GRANDE, .40, 'chao'),
    'Queijeira': (queijeira, 2000, GRANDE, .40, 'chao'), 'Queijeira_prensa': (queijeira_prensa, 500, LEVE, .2, 'eixo'), 'Queijeira_rachada': (lambda: queijeira(True), 2000, GRANDE, .40, 'chao'),
    'Tear': (tear, 2000, GRANDE, .40, 'chao'), 'Tear_pente': (tear_pente, 420, LEVE, .2, 'eixo'), 'Tear_rachado': (lambda: tear(True), 2000, GRANDE, .40, 'chao'),
}
def bate(n, quais): return not quais or any(n == q or (q.endswith('*') and n.startswith(q[:-1])) for q in quais)


def cortar(ps, **k): return ps if RASCUNHO else cortar_escondidos(ps, **k)


def fechar_(ps, alc, chao=True):
    """Como `fechar`, e ainda escurece os vales de quem trouxe `tom` (um numero por vertice): a la precisa disso para nao virar bola lisa."""
    m = _fechar(ps, alc, chao); k = np.concatenate([np.stack([p.tom[p.t]] * 1).reshape(-1) if hasattr(p, 'tom') else np.ones(p.t.size) for p in ps])
    if (k == 1).all(): return m
    pos = np.concatenate([p.v[p.t].reshape(-1, 3) for p in ps]); de = {}
    for x, q in zip(map(tuple, np.round(pos, 5)), k): de[x] = min(q, de.get(x, 9)) if q < 1 else max(q, de.get(x, 1)) if x not in de or de[x] >= 1 else de[x]
    m['cor'][:, :3] = np.clip(m['cor'][:, :3] * np.array([de.get(x, 1) for x in map(tuple, np.round(m['pos'], 5))])[:, None], 0, 1); return m


def _fechar(ps, alc, chao=True):
    if not RASCUNHO: return fechar(ps, alc, chao=chao)
    velho = massa.oclusao; massa.oclusao = lambda p, n, b, a, c=True, n_=10: velho(p, n, b, a, c, 10)
    try: return fechar(ps, alc, chao=chao)
    finally: massa.oclusao = velho


def escrever_pecas(g, tabela, quais=None):
    """Pecas soltas: a maior densidade que cabe no limite. Devolve {nome: triangulos}."""
    tab = {}; t0 = time.time()
    for n, (fn, lim, aj, alc, modo) in tabela.items():
        if not bate(n, quais): continue
        def faz():
            limpar(); rn = random.Random(sum(map(ord, n))); ps = [uv_cubo(p, rn) for p in modelar(fn)[0]]
            ps = cortar(centrar(ps) if modo == 'solta' else ps, ceu=modo == 'chao'); return aparar_chao(ps) if modo == 'chao' else ps
        ps, d = caber(faz, lim if not RASCUNHO else lim * 2, **aj); g.no(n, mesh=g.malha(n, fechar_(ps, alc, modo == 'chao'))); tab[n] = contar(ps); print(f'{n}: {tab[n]}/{lim} (densidade {d}, {time.time() - t0:.0f}s)', flush=True)
    return tab


def gd(p): return [round(float(p[0]), 3), round(float(p[2]), 3), round(float(-p[1]), 3)]


def escrever_json(arq, d):
    with open(arq + '.tmp', 'w') as f: json.dump(d, f, indent=1); f.write('\n')
    os.replace(arq + '.tmp', arq)


def pontos(saida=SAIDA):
    """Onde encaixar, em metros da Godot, a partir da origem do lote."""
    d = {'Tacho': dict(colher=gd((0, 0, CALDA)), fumaca=gd((0, .05, 1.15)), fogo=gd((0, -.72, .30)), pronto=gd((0, -.1, 1.75))),
         'Queijeira': dict(prensa=gd((0, .18, PRENSA_ALTA)), prensa_ate=gd((0, .18, PRENSA_ALTA - PRENSA_CURSO)), fumaca=gd((.1, .2, 1.55)), pronto=gd((0, 0, 2.55)), pingo=gd((0, -.545, .24))),
         'Tear': dict(pente=gd(no_tear(0, 1.12, .085)), pente_ate=gd(no_tear(0, .90, .085)), fumaca=gd(no_tear(0, 1.3)), pronto=gd((0, .3, 2.15)))}
    escrever_json(os.path.join(saida, 'criacao.json'), d); return d


def argumentos():
    a = sys.argv[1:]; saida = SAIDA
    if '--saida' in a: i = a.index('--saida'); saida = a[i + 1]; del a[i:i + 2]
    if (a or RASCUNHO) and saida == SAIDA: sys.exit('com nomes ou em rascunho, diga outra --saida: o arquivo do jogo tem que ter todas as pecas')
    os.makedirs(saida, exist_ok=True); return a or None, saida


def principal():
    quais, saida = argumentos(); comecar(); B.E.cores.update(CORES, vidro_claro='#CDEBF2'); g = glb.Glb(); escrever_pecas(g, PECAS, quais)
    g.salvar(os.path.join(saida, 'criacao.glb.tmp')); os.replace(os.path.join(saida, 'criacao.glb.tmp'), os.path.join(saida, 'criacao.glb')); pontos(saida)


if __name__ == '__main__': principal()
