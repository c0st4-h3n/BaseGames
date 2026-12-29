"""Pecas do Marco 1 (fazenda.glb): terra, brotos, colheita, caixote, mira, seta, caminho. O mapa fica em mapa.py; cata-vento, toco, fita e pilhas, em obras.py."""
import os, sys
import numpy as np
from massa import *
import massa, glb
from mapa import CAMINHO

CORES = dict(terra_seca='#BC8D63', terra_umida='#633A28', terra_media='#8F5E42', semente='#F6E3B4', creme='#FFF4E2', coral='#F0694F', gota='#8FDCF2', coracao='#F0566E',
             moeda='#EDB62F', moeda_luz='#FFD64F', papel='#E9CFA0', papel2='#C9A56E', tabua='#D9A46C', tabua2='#A8713F', folha_repolho='#8ACFA0', folha_abobora='#5FAE4A', folha_milho='#7CC24A')
UMIDA = .69         # entre fosca (1) e polida (0,5): o brilho aparece sem parecer agua
AVISO = .22         # quase fosca, com um fio de luz propria: mira e seta nao somem a noite


def G_(*a, **k): return GLeve(*a, **k)


def por_malha(v, t, cor, nome='', i=0, suave=180, alfa=None):
    """Malha feita a mao, aberta embaixo: guarda a ordem dos triangulos como veio (Prim poderia virar do avesso)."""
    v, t = np.asarray(v, float), np.asarray(t, int); return Prim(v, t, cor, nome, i, suave, cn=normais(v, t, suave), alfa=alfa)


def soltar(ps, nome):
    """Guarda pedacos feitos a mao como se tivessem saido de um GLeve."""
    ob = bpy.data.objects.new(nome, None); B.COL.objects.link(ob); REG[ob.name] = ps


def rn3(p, s=1., k=0): return noise.noise(V(p) * s + V((k * 3.7 + 1.3, k * 5.1 + 2.9, k * 1.9 + 4.7)))


# ------------------------------------------------------------------ terra
def altura_terra(x, y):
    """Tres camalhoes ao longo de X, na mesma distancia uns dos outros e dos vizinhos: por isso varios juntos viram roca."""
    return .064 + .036 * math.cos(2 * math.pi * y * 3)


def terra(cor, alfa=None):
    us = (-1, -.925, -.60, -.20, .20, .60, .925, 1); nv = 12; v, t = [], []
    for j in range(nv + 1):
        w = -1 + 2 * j / nv; camalhao = round(w * 1.5)
        for i, u in enumerate(us):
            ponta = abs(u) > .9; x = u * (.541 + .020 * rn3((camalhao * 2.3, math.copysign(3, u), 0), 1, 1) * ponta); y = w * .526      # a ponta entra no vizinho: a linha segue
            canto = 1 - .035 * (abs(u) == 1 and abs(w) == 1); x *= canto; y *= canto
            y += .045 * rn3((x * 3.1, camalhao * 3, 0), 1, 2) * (1 - w ** 4)
            z = altura_terra(x, w * .5) * (.90 if ponta else 1 + .55 * rn3((i * 1.7, camalhao * 2.1, 0), 1, 3) * (camalhao != 0 or abs(u) > .3))      # torta, como apertada com a mao
            if abs(u) == 1 or j in (0, nv): z = -.012
            v.append((x, y, z))
    n = len(us)
    for j in range(nv):
        for i in range(n - 1):
            a, b, c, d = j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i
            t += [(a, b, c), (a, c, d)] if (i + j) % 2 else [(a, b, d), (b, c, d)]
    ps = [por_malha(v, t, cor, 'terra', 0, alfa=alfa)]
    for k, (x, y, r) in enumerate(((-.31, .17, .050), (.34, -.15, .044), (.13, .345, .036))):       # torroezinhos
        z = altura_terra(x, y) + r * .2; a = [k + q * math.pi * 2 / 5 for q in range(5)]
        ps.append(por_malha([(x + r * 1.25 * math.cos(q), y + r * math.sin(q), z - r * .6) for q in a] + [(x, y, z + r * .70)], [(q, (q + 1) % 5, 5) for q in range(5)], cor, 'torrao', k + 1, alfa=alfa))
    soltar(ps, 'terra')


def semente():
    """Tres montinhos no camalhao do meio, cada um com uma semente gorda espetada."""
    ps = []
    for k, (x, y, r, g, b) in enumerate(((-.27, .015, .135, 15, -16), (.0, -.045, .150, 50, 4), (.28, .010, .130, -10, 18))):
        n = 6; as_ = np.arange(n) * 2 * math.pi / n + k * .5; f = [1 + .22 * rn3((math.cos(a) * 2, math.sin(a) * 2, k), 1, 5) for a in as_]
        v = [(x + r * math.cos(a) * q, y + r * .84 * math.sin(a) * q, -.03) for a, q in zip(as_, f)] + [(x + r * .68 * math.cos(a) * q, y + r * .56 * math.sin(a) * q, r * .42) for a, q in zip(as_, f)] + [(x, y, r * .54)]
        ps.append(por_malha(v, [q for i in range(n) for j in [(i + 1) % n] for q in ((i, j, n + j), (i, n + j, n + i), (n + i, n + j, 2 * n))], 'terra_media', 'montinho', k))
        M = Matrix.Translation((x, y - .012, r * .30)) @ Matrix.Rotation(R(b), 4, 'Y') @ Matrix.Rotation(R(16), 4, 'X') @ Matrix.Rotation(R(g), 4, 'Z')      # gorda embaixo, bico para cima
        q = [(.034, 0, 0), (0, .030, 0), (-.034, 0, 0), (0, -.030, 0), (.043, 0, .040), (0, .037, .040), (-.043, 0, .040), (0, -.037, .040), (0, 0, .150)]
        ps.append(por_malha([tuple(M @ V(c)) for c in q], [t for i in range(4) for j in [(i + 1) % 4] for t in ((i, j, 4 + j), (i, 4 + j, 4 + i), (4 + i, 4 + j, 8))], 'semente', 'semente', k))
    soltar(ps, 'semente')


# ------------------------------------------------------------------ brotos
def broto_repolho():
    """Roseta baixa e larga, de folhas redondas."""
    m = G_('verde_claro', 'miolo'); m.bola(.072, (0, 0, .055), (1, 1, 1.05), irr=0); m.fim()
    f = G_('folha_repolho', 'folhas')
    for i in range(5):
        a = i * 72 + 18; f.bola(.122, (.135 * math.cos(R(a)), .135 * math.sin(R(a)), .085), (1.10, .82, .30), (0, -42, a), irr=0)
    f.fim()


def broto_milho():
    """Laminas altas e finas, que caem para os lados."""
    f = G_('folha_milho', 'laminas')
    for az, c, l, s, cai, z in ((15, .24, .066, .42, .18, 0), (168, .26, .066, .40, .20, 0), (262, .22, .064, .35, .18, 0), (100, .07, .062, .37, .03, .0)): f.folha((0, 0, z), az, c, l, s, cai, n=4, dobra=.6, esp=.05)
    f.fim(); t = G_('verde_claro', 'pe'); t.membro((0, 0, -.02), (0, 0, .045), .046, .040, segs=6); t.fim()


def broto_abobora():
    """Duas folhas gordas abertas como asas, e a pontinha da flor em cima."""
    t = G_('verde_folha', 'cabo'); t.membro((0, 0, -.02), (.0, 0, .20), .034, .024, segs=5); t.fim()
    f = G_('folha_abobora', 'folhas')
    for s, z, r in ((1, .165, .135), (-1, .145, .125)): f.bola(r, (s * .140, -.01, z), (1.10, 1.0, .30), (14, s * -22, s * 10), irr=0)
    f.fim(); b = G_('ipe', 'botao'); b.bola(.050, (0, 0, .235), (1, 1, 1.35), irr=0); b.fim()


# ------------------------------------------------------------------ colheita, centrada na origem
def colhido_repolho():
    m = G_('verde_claro', 'miolo'); m.bola(.172, (0, 0, .015), (1, 1, .98), irr=0); m.fim()
    f = G_('repolho', 'folhas')
    for i in range(5):
        a = i * 72 + 270; f.bola(.150, (.108 * math.cos(R(a)), .108 * math.sin(R(a)), -.055), (.42, 1.0, 1.02), (0, 24, a), irr=0)
    f.fim()


def colhido_milho():
    M = Matrix.Rotation(R(-24), 4, 'Y'); ps = []; n, zs = 10, (-.15, -.09, -.03, .03, .09, .145, .185, .205); rs = (.070, .084, .088, .087, .080, .066, .042, 0)
    v = [tuple(M @ V((r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z))) for z, r in zip(zs[:-1], rs) for i in range(n)] + [tuple(M @ V((0, 0, zs[-1])))]; t, c = [], []
    a, b = np.array(B.rgb(B.E.cores['amarelo'])[:3]), np.array(B.rgb('#F2B21E')[:3])
    for j in range(len(zs) - 2):
        for i in range(n): k = (i + 1) % n; t += [(j * n + i, j * n + k, (j + 1) * n + k), (j * n + i, (j + 1) * n + k, (j + 1) * n + i)]; c += [a if (i + j) % 2 else b] * 2      # graos em xadrez
    j = len(zs) - 2
    for i in range(n): t.append((j * n + i, j * n + (i + 1) % n, len(v) - 1)); c.append(a)
    p = por_malha(v, t, 'amarelo', 'espiga'); p.cor = np.array(c); soltar([p], 'espiga')
    f = G_('folha_milho', 'palha')
    for az, cmp, s in ((-90, .19, .34), (150, .20, .30), (30, .20, .30)): f.folha((.02 * math.cos(R(az)), .02 * math.sin(R(az)), -.20), az, cmp, .125, s, .10, n=4, dobra=.5, M=M, esp=.05)
    f.membro((0, 0, -.27), (0, 0, -.15), .034, .050, segs=6, M=M); f.fim()


def abobora_leve(k, pos, n=3, nome='abobora'):
    """Abobora de oito gomos com vinco marcado. n = lados por gomo."""
    perf = [(0, .04), (.20, .015), (.335, .10), (.372, .215), (.325, .335), (.19, .415), (0, .375)]; m = 8 * n; v = [(pos[0], pos[1], pos[2] + perf[0][1] * k)]; t = []
    for r, z in perf[1:-1]:
        for i in range(m): a = 2 * math.pi * i / m; f = k * r * (.86 if i % n == 0 else 1.03); v.append((pos[0] + f * math.cos(a), pos[1] + f * math.sin(a), pos[2] + z * k))
    v.append((pos[0], pos[1], pos[2] + perf[-1][1] * k)); q = len(perf) - 2; u = len(v) - 1
    for i in range(m):
        j = (i + 1) % m; t += [(0, 1 + j, 1 + i), (u, 1 + (q - 1) * m + i, 1 + (q - 1) * m + j)]
        for a in range(q - 1): b, c = 1 + a * m, 1 + (a + 1) * m; t += [(b + i, b + j, c + j), (b + i, c + j, c + i)]
    soltar([por_malha(v, t, 'laranja', nome)], nome)


def colhido_abobora():
    abobora_leve(.57, (0, 0, -.145))
    t = G_('madeira', 'cabinho'); t.membro((0, 0, .055), (.050, -.03, .175), .036, .028, segs=6); t.fim()
    f = G_('verde_folha'); f.folha((.0, -.02, .085), 215, .20, .085, .03, .09, n=3, dobra=.3); f.fim()


# ------------------------------------------------------------------ caixote
def disco_moeda(r, esp, M, seg=12, costas=True):
    """Moeda grossinha: aro alto e miolo mais claro, um pouco afundado."""
    e = esp / 2; anel = [(r * .72, e * .5), (r * .88, e)]; perf = anel + [(r, 0)] + [(a, -b) for a, b in reversed(anel)] if costas else anel + [(r, e * .3), (r, -e)]
    v = [tuple(M @ V((a * math.cos(2 * math.pi * i / seg), a * math.sin(2 * math.pi * i / seg), z))) for a, z in perf for i in range(seg)]; t = []
    for j in range(len(perf) - 1):
        for i in range(seg): k = (i + 1) % seg; t += [((j + 1) * seg + i, (j + 1) * seg + k, j * seg + k), ((j + 1) * seg + i, j * seg + k, j * seg + i)]
    ps = [por_malha(v, t, 'moeda', 'aro', 0, 65, alfa=.5)]
    for s in ((1, -1) if costas else (1,)):
        c = [tuple(M @ V((r * .72 * math.cos(2 * math.pi * i / seg), r * .72 * math.sin(2 * math.pi * i / seg), s * e * .5))) for i in range(seg)]
        ps.append(por_malha(c, [(0, i, i + 1)[::s] for i in range(1, seg - 1)], 'moeda_luz', 'miolo', 1, 65, alfa=.5))
    return ps


def caixote():
    """Caixa de feira cheia ate a boca. A beirada azul e a moeda dizem que aqui se faz negocio."""
    LX, LY = 1.80, .88; po, ta = G_('tabua2', 'postes'), G_('tabua', 'tabuas')
    for x in (-1, 1):
        for y in (-1, 1): po.caixa((.15, .15, .64), (x * LX / 2, y * LY / 2, .32))
    for j, z in enumerate((.115, .315, .515)):
        for s in (-1, 1):
            ta.caixa((LX - .02, .08, .165), (0, s * (LY / 2 + .035), z), (0, (j - 1) * s * .8, 0)); ta.caixa((.08, LY - .04, .165), (s * (LX / 2 + .035), 0, z), ((j - 1) * -.8, 0, 0))
    po.fim(); ta.fim(); fx, fy = LX / 2, LY / 2; soltar([por_malha([(-fx, -fy, .56), (fx, -fy, .56), (fx, fy, .56), (-fx, fy, .56)], [(0, 1, 2), (0, 2, 3)], 'tabua2')], 'fundo')
    az = G_('azul', 'beirada')
    for s in (-1, 1): az.caixa((LX + .20, .13, .075), (0, s * (LY / 2 + .01), .645)); az.caixa((.13, LY + .06, .075), (s * (LX / 2 + .01), 0, .645))
    az.fim()
    mv, fr = G_('verde_claro', 'miolos'), G_('repolho', 'folhas')
    for x, y, z, r in ((-.60, -.11, .67, .235), (-.20, .16, .68, .22)):
        mv.bola(r * .84, (x, y, z + .05), irr=0)
        for i in range(4): a = i * 90 + 250; fr.bola(r * .95, (x + r * .60 * math.cos(R(a)), y + r * .60 * math.sin(R(a)), z), (.40, 1, 1), (0, 24, a), irr=0)
    mv.fim(); fr.fim(); abobora_leve(.90, (.52, .02, .53), 3); cb = G_('madeira', 'cabinho'); cb.membro((.52, .02, .84), (.57, -.01, .93), .046, .036, segs=6); cb.fim()
    es, pa = G_('amarelo', 'espigas'), G_('folha_milho', 'palhas')
    for x, y, g, i in ((-.24, -.24, -26, -24), (.02, -.25, 10, -30), (.07, .06, -4, -10)):
        d = V((math.sin(R(g)), math.sin(R(i)), 1)).normalized(); p = V((x, y, .60)); es.membro(p, p + d * .30, .088, .056); pa.membro(p - d * .02, p + d * .13, .104, .100)
    es.fim(); pa.fim()
    # a moeda: grande, na frente, virada um pouco para cima
    M = Matrix.Translation((0, -LY / 2 - .135, .33)) @ Matrix.Rotation(R(90 - 14), 4, 'X'); soltar(disco_moeda(.30, .11, M, 20, False), 'moeda')
    br = G_('moeda', 'emblema'); br.membro(M @ V((0, -.125, .03)), M @ V((0, .02, .03)), .028, segs=6)
    for s in (-1, 1): br.bola(.092, (s * .080, .060, .035), (1.05, .62, .40), (0, 0, s * 32), M=M, irr=0)
    br.fim()


# ------------------------------------------------------------------ marcas e pedacinhos
def mira():
    """Quatro cantos em L, de rolinho achatado. Vai de 3 a 10 cm de altura: aparece na grama e por cima da terra fofa."""
    ps = []; e, l, r = .485, .28, .13; arco = [(e - l, e)] + [(e - r + r * math.sin(R(a)), e - r + r * math.cos(R(a))) for a in (0, 30, 60, 90)] + [(e, e - l)]
    for q in range(4):
        M = Matrix.Rotation(R(90 * q), 3, 'Z'); pts = [V((*p, 0)) for p in arco]; v, t = [], []
        for i, p in enumerate(pts):
            d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized(); n = V((-d.y, d.x, 0))
            for w, z in ((.062, .03), (.040, .110), (-.040, .110), (-.062, .03)): v.append(p + n * w + V((0, 0, z)))
        for i in range(len(pts) - 1):
            for j in range(3): a = i * 4 + j; t += [(a, a + 1, a + 5), (a, a + 5, a + 4)]
        for i, s in ((0, -1), (len(pts) - 1, 1)):       # pontas arredondadas
            d = (pts[1] - pts[0]).normalized() if s < 0 else (pts[-1] - pts[-2]).normalized(); k = len(v); v += [pts[i] + d * s * .055 + V((0, 0, .03)), pts[i] + d * s * .034 + V((0, 0, .100))]; b = i * 4
            t += [(b, k, k + 1), (b, k + 1, b + 1), (b + 1, k + 1, b + 2), (b + 2, k + 1, b + 3), (b + 3, k + 1, k)] if s < 0 else [(b, k + 1, k), (b, b + 1, k + 1), (b + 1, b + 2, k + 1), (b + 2, b + 3, k + 1), (b + 3, k, k + 1)]
        ps.append(por_malha([tuple(M @ x) for x in v], t, 'creme', 'canto', q, alfa=AVISO))
    soltar(ps, 'mira')


def almofada(contorno, meia, bojo, dentro):
    """Contorno 2D (x, z) com espessura e frente estufada, como massa cortada e alisada."""
    from mathutils.geometry import tessellate_polygon
    c = [V((x, z, 0)) for x, z in contorno]; n = len(c); ce = sum(c, V()) / n; ins = []
    for i in range(n):          # borda recuada pela bissetriz
        a, b = (c[i] - c[i - 1]).normalized(), (c[(i + 1) % n] - c[i]).normalized(); q = V((a.y + b.y, -a.x - b.x, 0)).normalized(); ins.append(c[i] - q * dentro)
    tri = tessellate_polygon([ins]); aneis = [(ins, -bojo), (c, -meia), (c, meia), (ins, bojo)]; v = [(p.x, y, p.y) for a, y in aneis for p in a]; t = []
    for k in range(3):
        for i in range(n): j = (i + 1) % n; t += [(k * n + i, k * n + j, (k + 1) * n + j), (k * n + i, (k + 1) * n + j, (k + 1) * n + i)]
    for a, b, d in tri:
        if (ins[b] - ins[a]).cross(ins[d] - ins[a]).z < 0: b, d = d, b
        t += [(a, b, d), (3 * n + a, 3 * n + d, 3 * n + b)]
    return v, [x[::-1] for x in t[:6 * n]] + t[6 * n:]


def seta():
    """Ponta na origem, apontando para baixo; o resto sobe."""
    m = [(.035, .010), (.262, .215), (.285, .262), (.255, .300), (.122, .300), (.118, .520), (.082, .565)]
    v, t = almofada(m + [(-x, z) for x, z in reversed(m)], .055, .100, .040); soltar([por_malha(v, t, 'coral', 'seta', 0, 75, alfa=AVISO)], 'seta')


def moeda():
    """Em pe, virada para a frente."""
    soltar(disco_moeda(.15, .080, Matrix.Rotation(R(90), 4, 'X')), 'moeda')


def gota():
    """Grande, porque tambem e o aviso de sede em cima da planta."""
    v, t, su = massa._torno([(0, -.110), (.076, -.054), (.058, .026), (0, .112)], segs=8); soltar([Prim(v, t, 'gota', 'gota', alfa=.5)], 'gota')


def bolinha():
    g = G_('terra_media', 'bolinha'); g.bola(.060, (0, 0, 0), (1.05, .9, .85), irr=.10); g.fim()


def coracao():
    ps = []
    for s in (-1, 1):
        v, t, su = massa._bola(.082, (s * .068, 0, .052), (1, .78, 1)); ps.append(Prim(v, t, 'coracao', 'x'))
        v, t, su = massa.tubo([(s * .070, 0, .040), (s * .012, 0, -.118)], .078, .024); v = [(x, y * .78, z) for x, y, z in v]; ps.append(Prim(v, t, 'coracao', 'x'))
    v, t, su = massa._bola(.080, (0, 0, -.012), (1, .74, 1)); ps.append(Prim(v, t, 'coracao', 'x'))
    soltar([fundir_prims(ps, .012, 116, 'coracao', 'coracao', alisar=4)], 'coracao')


def flor_leve(cor):
    """Cinco petalas gordas de 8 triangulos, miolo e cabo. Vista de cima e quase igual a de 223."""
    ps = []; cabo = [(.016 * math.cos(a), .016 * math.sin(a), z) for z in (-.01, .20) for a in (0, 2.1, 4.2)]
    ps.append(por_malha(cabo, [q for i in range(3) for j in [(i + 1) % 3] for q in ((i, j, 3 + j), (i, 3 + j, 3 + i))], 'verde_folha', 'cabo'))
    for i in range(5):
        a = R(i * 72 + 90); d, l = V((math.cos(a), math.sin(a), 0)), V((-math.sin(a), math.cos(a), 0)); c = d * .068 + V((0, 0, .225)); r = .056
        v = [c + (d * math.cos(b) + l * math.sin(b) * .96) * r + V((0, 0, -.018)) for b in np.arange(8) * math.pi / 4] + [c + V((0, 0, .020))]
        ps.append(por_malha([tuple(x) for x in v], [(k, (k + 1) % 8, 8) for k in range(8)], cor, 'petala', i, alfa=1.))
    n = 6; v = [(.036 * math.cos(b), .036 * math.sin(b), .228) for b in np.arange(n) * 2 * math.pi / n] + [(.026 * math.cos(b), .026 * math.sin(b), .262) for b in np.arange(n) * 2 * math.pi / n] + [(0, 0, .272)]
    t = [q for i in range(n) for j in [(i + 1) % n] for q in ((i, j, n + j), (i, n + j, n + i), (n + i, n + j, 2 * n))]
    ps.append(por_malha(v, t, 'ipe' if cor == 'amarelo' else 'amarelo', 'miolo')); soltar(ps, 'flor')


# ------------------------------------------------------------------ caminho (x, z da Godot; o contorno vem de mapa.py)
PEDRAS = [(-5.95, -3.05), (-5.10, -2.45), (-4.10, -1.95), (-3.05, -1.75), (-1.95, -1.95), (-1.05, -1.65), (-1.45, -.55), (-1.60, .75), (-1.30, 1.95), (-1.55, 3.15), (-.95, 4.35), (-1.0, 5.65), (-.40, 6.85), (-.62, 8.15), (-.05, 9.45), (-.35, 10.8), (.20, 12.2), (-.10, 13.6), (.25, 15.0)]


def laje(x, z, r, i, rn):
    """Pedra chata de contorno torto: 9 lados, borda macia."""
    n, y, g = 9, -z, i * .7; f = [1 + rn.uniform(-.10, .10) for _ in range(n)]; c = [(math.cos(g + 2 * math.pi * k / n) * f[k] * r * 1.08, math.sin(g + 2 * math.pi * k / n) * f[k] * r * .94) for k in range(n)]
    v = [(x + a, y + b, .018) for a, b in c] + [(x + a * .84, y + b * .84, .066) for a, b in c] + [(x, y, .070)]
    return por_malha(v, [q for a in range(n) for b in [(a + 1) % n] for q in ((a, b, n + b), (a, n + b, n + a), (n + a, n + b, 2 * n))], 'areia', 'pedras', i)


def caminho():
    from mathutils.geometry import tessellate_polygon
    c = B.curva([(x, -z) for x, z in CAMINHO], 4); n = len(c); area = sum(a.x * b.y - b.x * a.y for a, b in zip(c, c[1:] + c[:1])); c = c if area > 0 else c[::-1]; ins = []
    for i in range(n):
        d = (c[(i + 1) % n] - c[i - 1]).normalized(); q = V((-d.y, d.x, 0)); ins.append(c[i] + q * .045)
    v = [(p.x, p.y, -.02) for p in c] + [(p.x + (q.x - p.x) * .25, p.y + (q.y - p.y) * .25, .020) for p, q in zip(c, ins)] + [(p.x, p.y, .032) for p in ins]; t = []
    for k in range(2):
        for i in range(n): j = (i + 1) % n; t += [(k * n + i, k * n + j, (k + 1) * n + j), (k * n + i, (k + 1) * n + j, (k + 1) * n + i)]
    for a, b, d in tessellate_polygon([ins]):
        if (ins[b] - ins[a]).cross(ins[d] - ins[a]).z < 0: b, d = d, b
        t.append((2 * n + a, 2 * n + b, 2 * n + d))
    r = random.Random(2); soltar([por_malha(v, t, 'caminho', 'caminho', 0, 60)] + [laje(x, z, r.uniform(.24, .31), i, r) for i, (x, z) in enumerate(PEDRAS)], 'caminho')


CHAO_DE_PLANTAR = .10      # altura do meio da Terra: semente, broto e planta nascem ai

# nome: (funcao, limite, ajustes de densidade, alcance da oclusao, 'chao' ou 'solta')
PECAS = {
    'Terra': (lambda: terra('terra_seca'), 220, {}, .16, 'chao'), 'Terra_molhada': (lambda: terra('terra_umida', UMIDA), 220, {}, .16, 'chao'), 'Semente': (semente, 90, {}, .12, 'chao'),
    'Broto_repolho': (broto_repolho, 180, dict(minimo=5), .18, 'chao'), 'Broto_milho': (broto_milho, 180, dict(minimo=5), .2, 'chao'), 'Broto_abobora': (broto_abobora, 180, dict(minimo=5), .2, 'chao'),
    'Colhido_repolho': (colhido_repolho, 350, dict(minimo=5), .16, 'solta'), 'Colhido_milho': (colhido_milho, 350, dict(minimo=5), .16, 'solta'), 'Colhido_abobora': (colhido_abobora, 350, dict(minimo=5), .16, 'solta'),
    'Caixote': (caixote, 1800, dict(minimo=5, aresta=1.1, torto=.012, variar=.05), .4, 'chao'), 'Mira': (mira, 160, {}, .05, 'chao'), 'Seta': (seta, 120, {}, .2, 'solta'), 'Moeda': (moeda, 120, {}, .05, 'solta'),
    'Gota': (gota, 40, {}, .05, 'solta'), 'Bolinha': (bolinha, 40, dict(minimo=5), .05, 'solta'), 'Coracao': (coracao, 120, {}, .12, 'solta'),
    'Caminho_fazenda': (caminho, 1500, {}, .3, 'chao'),
    **{'Flor_leve_' + n: (lambda c=c: flor_leve(c), 90, {}, .12, 'chao') for n, c in (('branca', 'branco'), ('rosa', 'flor'), ('amarela', 'amarelo'))},
}


def centrar(ps, sim=True):
    """Poe o meio da caixa da peca na origem."""
    if sim:
        v = np.concatenate([p.v[np.unique(p.t)] for p in ps]); m = (v.min(0) + v.max(0)) / 2
        for p in ps: p.v = p.v - m
    return ps


def pecas():
    import obras as O       # so aqui: ela usa ferramentas que usam este arquivo
    comecar(); B.E.cores.update(CORES); g = glb.Glb(); tab = {}; t0 = __import__('time').time()
    for n, (fn, lim, aj, alc, modo) in {**PECAS, **O.PECAS}.items():
        if n in O.PECAS: B.E.cores.update(O.CORES)
        rn = random.Random(sum(map(ord, n))); solta = modo == 'solta'
        def faz():
            limpar(); ps = [uv_cubo(p, rn) for p in centrar(modelar(fn)[0], n.startswith('Colhido'))]; ps = cortar_escondidos(ps, ceu=not solta)
            return ps if solta else aparar_chao(ps)
        ps, d = caber(faz, lim, **aj); m = fechar(ps, alc, chao=not solta)
        if n.startswith('Terra'):       # camalhao claro, sulco escuro: le de longe mesmo sem sombra
            k = np.clip((m['pos'][:, 2] - .025) / .065, 0, 1)[:, None]; m['cor'][:, :3] = np.clip(m['cor'][:, :3] * (np.array([.86, .74, 1.0]) * (1 - k) + 1.1 * k), 0, 1)      # menos verde no escuro: o AgX puxa marrom para oliva
        g.no(n, mesh=g.malha(n, m)); tab[n] = contar(ps); print(f'{n}: {tab[n]}/{lim} (densidade {d}, {__import__("time").time() - t0:.0f}s)', flush=True)
    arq = os.path.join(SAIDA, 'fazenda.glb'); O.principal_pontos(SAIDA); g.salvar(arq + '.tmp'); os.replace(arq + '.tmp', arq); return tab


if __name__ == '__main__': import fazenda; fazenda.pecas()       # pelo nome, para existir um arquivo so na memoria
