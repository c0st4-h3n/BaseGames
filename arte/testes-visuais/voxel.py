"""Estilo voxel: tudo modelado em cubinhos de 8 cm."""
import math, random
import bpy
import base as B
from base import rgb, asset, por
import cena as C

U = .08
RN = random.Random(11)


def material():
    m = bpy.data.materials.new('voxel'); m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'cor'
    nt.links.new(a.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = .7
    b.inputs['Specular IOR Level'].default_value = .2
    return m


class Vox:
    def __init__(s): s.g = {}

    def caixa(s, x0, x1, y0, y1, z0, z1, cor):
        """limites inclusivos"""
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                for z in range(z0, z1 + 1): s.g[x, y, z] = cor
        return s

    def elips(s, c, r, cor):
        for x in range(math.floor(c[0] - r[0]), math.ceil(c[0] + r[0]) + 1):
            for y in range(math.floor(c[1] - r[1]), math.ceil(c[1] + r[1]) + 1):
                for z in range(math.floor(c[2] - r[2]), math.ceil(c[2] + r[2]) + 1):
                    if sum(((p - q) / k) ** 2 for p, q, k in zip((x, y, z), c, r)) <= 1:
                        s.g[x, y, z] = cor(x, y, z) if callable(cor) else cor
        return s

    def linha(s, a, b, cor, e=0):
        n = int(max(abs(p - q) for p, q in zip(a, b))) or 1
        for i in range(n + 1):
            p = [round(u + (v - u) * i / n) for u, v in zip(a, b)]
            s.caixa(p[0], p[0] + e, p[1], p[1] + e, p[2], p[2] + e, cor)
        return s

    def fim(s, nome, u=U, var=.06, centro=True):
        F = (((1, 0, 0), ((1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1))), ((-1, 0, 0), ((0, 0, 0), (0, 0, 1), (0, 1, 1), (0, 1, 0))),
             ((0, 1, 0), ((0, 1, 0), (0, 1, 1), (1, 1, 1), (1, 1, 0))), ((0, -1, 0), ((0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1))),
             ((0, 0, 1), ((0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1))), ((0, 0, -1), ((0, 0, 0), (0, 1, 0), (1, 1, 0), (1, 0, 0))))
        vs, idx, fs, cs = [], {}, [], []
        o = .5 if centro else 0
        for (x, y, z), cor in s.g.items():
            k = 1 + RN.uniform(-var, var)
            c = [min(1, v * k) for v in rgb(B.E.cores[cor])[:3]] + [1]
            for (dx, dy, dz), q in F:
                if (x + dx, y + dy, z + dz) in s.g: continue
                f = []
                for a, b, d in q:
                    p = (x + a, y + b, z + d)
                    if p not in idx:
                        idx[p] = len(vs); vs.append(((p[0] - o) * u, (p[1] - o) * u, p[2] * u))
                    f.append(idx[p])
                fs.append(f); cs.append(c)
        me = bpy.data.meshes.new(nome)
        me.from_pydata(vs, [], fs)
        at = me.color_attributes.new('cor', 'FLOAT_COLOR', 'CORNER')
        at.data.foreach_set('color', [v for c in cs for _ in range(4) for v in c])
        if 'voxel' not in B.E.mats: B.E.mats['voxel'] = material()
        me.materials.append(B.E.mats['voxel'])
        B.COL.objects.link(bpy.data.objects.new(nome, me))


def personagem():
    v = Vox()
    for s in (-1, 1):
        x0, x1 = (-3, -1) if s < 0 else (1, 3)
        v.caixa(x0, x1, -2, 1, 0, 1, 'bota').caixa(x0, x1, -1, 1, 2, 2, 'bota').caixa(x0, x1, -1, 1, 3, 6, 'jeans')
    v.caixa(-3, 3, -1, 1, 6, 9, 'jeans').caixa(-3, 3, -1, 1, 10, 13, 'camisa')
    v.caixa(-2, 2, -2, -2, 7, 11, 'jeans').caixa(-1, 1, -2, -2, 9, 10, 'jeans2')
    for x in (-2, 2): v.caixa(x, x, -2, 2, 13, 13, 'jeans').caixa(x, x, -2, -2, 11, 13, 'jeans').caixa(x, x, 2, 2, 8, 13, 'jeans')
    v.caixa(-2, 2, -2, 1, 14, 14, 'vermelho').caixa(-1, 1, -2, -2, 13, 13, 'vermelho')
    v.caixa(-6, -4, -1, 1, 9, 13, 'camisa').caixa(-7, -5, -4, 1, 8, 9, 'pele').caixa(-6, -4, -1, 1, 10, 10, 'camisa')
    v.caixa(4, 6, -1, 1, 11, 13, 'camisa').caixa(6, 7, -1, 1, 12, 15, 'camisa').caixa(6, 7, -1, 1, 16, 18, 'pele')
    v.caixa(-4, 4, -3, 3, 15, 22, 'pele').caixa(-5, -5, -1, 0, 17, 18, 'pele').caixa(5, 5, -1, 0, 17, 18, 'pele')
    v.caixa(-4, 4, 1, 4, 16, 23, 'cabelo').caixa(-5, -5, 0, 3, 18, 22, 'cabelo').caixa(5, 5, 0, 3, 18, 22, 'cabelo')
    v.caixa(-4, 4, -4, -3, 22, 22, 'cabelo').caixa(-4, -2, -4, -4, 21, 21, 'cabelo').caixa(3, 4, -4, -4, 21, 21, 'cabelo')
    for x in (-2, 2): v.caixa(x, x, -3, -3, 18, 19, 'olho')
    for x in (-3, 3): v.caixa(x, x, -3, -3, 17, 17, 'bochecha')
    v.caixa(0, 0, -4, -4, 18, 18, 'pele').caixa(-1, 1, -3, -3, 16, 16, 'boca')
    v.elips((0, 1, 23), (7.6, 6.6, .6), 'palha')
    for x in range(-3, 4): v.g[x, -6, 24] = v.g.pop((x, -5, 23), 'palha')      # aba da frente levantada
    v.caixa(-4, 4, -3, 4, 24, 25, 'vermelho').caixa(-4, 4, -3, 4, 26, 27, 'palha').caixa(-3, 3, -2, 3, 28, 28, 'palha')
    v.caixa(-8, -8, -5, -5, 0, 26, 'madeira').caixa(-8, -7, -5, -4, 8, 9, 'pele').caixa(-9, -7, -7, -4, 26, 27, 'metal').caixa(-9, -7, -8, -8, 23, 27, 'metal')
    v.fim('Personagem')


def vaca():
    v = Vox()
    def pele(x, y, z): return 'vaca2' if B.noise.noise(B.V((x, y, z)) * .19 + B.V((2.2, 5, 1))) > .1 else 'vaca'
    def cx(a, b, c, d, e, f):
        for x in range(a, b + 1):
            for y in range(c, d + 1):
                for z in range(e, f + 1): v.g[x, y, z] = pele(x, y, z)
    cx(-10, 7, -5, 5, 6, 15)
    for x in (-10, 5):
        for y in (-5, 3): cx(x, x + 2, y, y + 2, 2, 6); v.caixa(x, x + 2, y, y + 2, 0, 1, 'olho')
    cx(8, 9, -3, 3, 10, 17); cx(9, 15, -4, 4, 12, 19)
    v.caixa(16, 18, -4, 4, 11, 15, 'rosa'); v.caixa(18, 18, -2, -2, 13, 14, 'boca').caixa(18, 18, 2, 2, 13, 14, 'boca')
    for y in (-3, 3): v.caixa(16, 16, y, y, 16, 18, 'olho')
    v.caixa(10, 11, -8, -5, 17, 18, 'vaca2').caixa(10, 11, 5, 8, 17, 18, 'vaca2')
    for y in (-3, 3): v.caixa(10, 11, y, y, 20, 22, 'chifre')
    v.caixa(8, 8, -4, 4, 9, 16, 'vermelho').caixa(9, 10, -1, 1, 7, 9, 'ouro')
    v.caixa(-4, 0, -2, 2, 5, 5, 'rosa')
    v.caixa(-11, -11, 0, 0, 7, 14, 'vaca').caixa(-12, -11, -1, 1, 4, 6, 'olho')
    v.fim('Vaca')


def milho():
    v = Vox(); v.caixa(0, 0, 0, 0, 0, 15, 'milho_folha')
    for i, (dx, dy) in enumerate(((1, 0), (0, 1), (-1, 0), (0, -1), (1, 1), (-1, -1), (1, -1))):
        z = 2 + i * 2
        for k, h in ((1, 0), (2, 1), (3, 2), (4, 2), (5, 1)): v.g[dx * k, dy * k, z + h] = 'milho_folha' if k < 4 else 'verde_claro'
    v.caixa(0, 1, -2, -1, 8, 12, 'amarelo').caixa(0, 1, -2, -1, 7, 8, 'verde_claro').caixa(-1, 0, 1, 2, 10, 14, 'amarelo').caixa(-1, 0, 1, 2, 9, 10, 'verde_claro')
    v.caixa(0, 0, 0, 0, 16, 18, 'palha')
    for d in ((1, 0), (-1, 0), (0, 1), (0, -1)): v.g[d[0], d[1], 17] = 'palha'
    v.fim('Milho')


def abobora():
    v = Vox()
    v.elips((0, 0, 2.4), (4.6, 4.6, 3), lambda x, y, z: 'laranja2' if (x + y) % 3 == 0 else 'laranja')
    v.g = {k: c for k, c in v.g.items() if k[2] >= 0}
    v.caixa(0, 0, 0, 0, 5, 7, 'madeira').caixa(1, 1, 0, 0, 7, 7, 'madeira')
    for x, y in ((5, 1), (6, 1), (6, 2), (5, 2), (-5, -2), (-6, -2), (-6, -1), (-1, 5), (0, 6), (-1, 6)): v.g[x, y, 1] = 'verde_folha'
    v.fim('Abobora')


def repolho():
    v = Vox()
    v.elips((0, 0, 1.4), (4.6, 4.6, 2.4), 'repolho').elips((0, 0, 2.2), (3, 3, 2.6), 'verde_claro')
    for x in range(-5, 6):
        for y in range(-5, 6):
            if 3.8 < math.hypot(x, y) < 5.2 and (x * y) % 2 == 0: v.g[x, y, 3] = 'repolho'
    v.g = {k: c for k, c in v.g.items() if k[2] >= 0}
    v.fim('Repolho')


def arvore(copa, fruta=None):
    v = Vox()
    v.caixa(-2, 1, -2, 1, 0, 20, 'tronco').linha((0, 0, 11), (6, -1, 19), 'tronco', 1).linha((0, 0, 11), (-7, 1, 18), 'tronco', 1)
    f = lambda x, y, z: copa + '_luz' if RN.random() < .16 else copa
    for c, r in (((0, 0, 26), (10, 10, 8)), ((8, -2, 22), (7, 7, 5.5)), ((-8, 1, 22), (7, 7, 5.5)), ((1, -7, 21), (6.5, 6, 5)), ((-1, 7, 22), (6.5, 6, 5)), ((1, 0, 32), (6.5, 6.5, 5))): v.elips(c, r, f)
    if fruta:
        for x, y, z in ((6, -9, 22), (-5, -7, 25), (1, -13, 21), (11, -6, 24), (-11, -5, 21), (2, -9, 29)): v.caixa(x, x + 1, y - 1, y, z, z + 2, fruta)
    v.fim('Arvore')


def casa():
    v = Vox()
    v.caixa(-23, 23, -16, 16, 0, 3, 'pedra').caixa(-21, 21, -15, 15, 4, 24, 'cal')
    for i in range(16): v.caixa(-21, 21, -15 + i, 15 - i, 25 + i, 25 + i, 'cal')
    for i in range(19):
        for x in range(-25, 26):
            c = 'telha' if (x // 2) % 2 else 'telha2'
            for y in (-19 + i, 19 - i):
                for z in (22 + i, 23 + i) + ((24 + i,) if (x // 2) % 2 else ()): v.g[x, y, z] = c
    v.caixa(-25, 25, -1, 1, 41, 42, 'telha2')
    y = -16
    v.caixa(-7, 5, y, y, 4, 21, 'azul').caixa(-5, 3, y, y, 4, 19, 'azul2').caixa(2, 2, y - 1, y - 1, 11, 11, 'ouro')
    for x in (-15, 13):
        v.caixa(x - 4, x + 4, y, y, 11, 20, 'azul').caixa(x - 3, x + 3, y, y, 12, 19, 'vidro').caixa(x, x, y, y, 12, 19, 'cal').caixa(x - 3, x + 3, y, y, 15, 16, 'cal')
    v.caixa(-8, 6, -20, -17, 0, 1, 'pedra').caixa(11, 16, 3, 8, 30, 48, 'tijolo').caixa(10, 17, 2, 9, 47, 49, 'pedra')
    v.fim('Casa')


def torre():
    v = Vox()
    for x in (-8, 6):
        for y in (-8, 6): v.caixa(x, x + 2, y, y + 2, 0, 26, 'madeira')
    for s in (-1, 1): v.linha((-7, -8, 4), (7, -8, 13), 'madeira').linha((7, -8, 14), (-7, -8, 23), 'madeira').linha((-8, -7, 4), (-8, 7, 13), 'madeira')
    for i in range(20): v.caixa(-10 + i, -10 + i, -10, 9, 27, 28, 'madeira2' if i % 4 else 'madeira')
    for x in (-10, 9):
        for y in (-10, 9): v.caixa(x, x, y, y, 29, 34, 'madeira')
    for a in (-10, 9): v.caixa(-10, 9, a, a, 34, 34, 'madeira2').caixa(a, a, -10, 9, 34, 34, 'madeira2')
    v.caixa(-1, 0, 0, 1, 29, 35, 'madeira2').caixa(-1, 0, -9, 7, 36, 37, 'madeira')
    for x in range(-9, 9): v.caixa(x, x, -8 + (abs(x) ** 2) // 13, -7 + (abs(x) ** 2) // 13, 37, 38, 'metal')
    v.linha((-9, -1, 38), (-1, 5, 38), 'branco').linha((8, -1, 38), (0, 5, 38), 'branco').caixa(-1, 0, -13, -9, 38, 38, 'metal')
    v.caixa(9, 9, 9, 9, 35, 50, 'madeira').caixa(10, 18, 9, 9, 44, 50, 'vermelho').caixa(17, 18, 9, 9, 46, 48, 'vermelho')
    v.g.pop((18, 9, 47), None)
    v.fim('Torre')


def esteira():
    v = Vox(); L = 47
    v.caixa(0, L, -4, 4, 5, 6, 'borracha').caixa(0, L, -5, -5, 4, 7, 'metal2').caixa(0, L, 5, 5, 4, 7, 'metal2')
    for x in range(1, L, 4): v.caixa(x, x, -4, 4, 6, 6, 'metal')
    for x in (1, 16, 31, L - 1):
        for y in (-5, 5): v.caixa(x, x, y, y, 0, 4, 'metal2')
    for x, c in ((7, 'laranja'), (22, 'amarelo'), (37, 'laranja')):
        v.caixa(x - 3, x + 3, -3, 3, 7, 10, 'madeira2').caixa(x - 2, x + 2, -2, 2, 10, 10, c)
        for a, b in ((-2, -1), (1, 1), (0, -2), (2, 0), (-1, 2)): v.g[x + a, b, 11] = c
    v.fim('Esteira')


def maquina():
    v = Vox()
    v.caixa(-9, 8, -8, 7, 0, 1, 'metal2').caixa(-8, 7, -7, 6, 2, 15, 'azul').caixa(-9, 8, -8, 7, 16, 17, 'metal2')
    for i, r in enumerate((1, 2, 3, 4, 5, 5)):            # funil aberto
        for x in range(-r, r + 1):
            for y in range(-r, r + 1):
                if math.hypot(x, y) < r + .5: v.g[x - 3, y + 1, 18 + i] = 'metal' if math.hypot(x, y) > r - 1 or i < 2 else 'borracha'
                if i > 2 and math.hypot(x, y) <= r - 1: v.g.pop((x - 3, y + 1, 18 + i), None)
    v.caixa(4, 6, 2, 4, 18, 28, 'metal').caixa(3, 7, 1, 5, 28, 29, 'metal2')
    for x in range(-7, 2):
        for z in range(4, 13):
            d = math.hypot(x + 3, z - 8)
            if d < 3.4 or (d < 4.6 and (x + 3 == 0 or z == 8 or abs(x + 3) == abs(z - 8))): v.g[x, -8, z] = 'ouro' if d > 1.2 else 'metal2'
    v.caixa(4, 5, -8, -8, 11, 12, 'amarelo').caixa(4, 5, -8, -8, 7, 8, 'vermelho')
    v.fim('Maquina')


def simples(nome):
    v = Vox()
    if nome == 'cerca':
        v.caixa(0, 1, 0, 1, 0, 10, 'madeira2')
        for z in (4, 8): v.caixa(0, 14, -1, -1, z, z, 'madeira2')
    elif nome == 'poste': v.caixa(0, 1, 0, 1, 0, 10, 'madeira2')
    elif nome == 'pedra': v.elips((0, 0, 0), (4, 3, 3), 'pedra').elips((4, -1, 0), (2, 2, 2), 'pedra')
    elif nome == 'arbusto':
        f = lambda x, y, z: 'copa_luz' if RN.random() < .16 else 'copa'
        v.elips((0, 0, 3), (6, 5, 5), f).elips((5, -1, 2), (4, 4, 3.5), f).elips((-5, 0, 2), (4, 4, 4), f)
    elif nome == 'tufo': v.caixa(0, 0, 0, 0, 0, 2, 'grama_luz').caixa(1, 1, 0, 0, 0, 1, 'grama_luz').caixa(-1, -1, 1, 1, 0, 1, 'grama_luz')
    elif nome.startswith('flor'):
        v.caixa(0, 0, 0, 0, 0, 1, 'verde_folha'); c = nome.split()[1]
        for d in ((1, 0), (-1, 0), (0, 1), (0, -1)): v.g[d[0], d[1], 2] = c
        v.g[0, 0, 2] = 'amarelo' if c != 'amarelo' else 'laranja'
    elif nome == 'canteiro':
        v.caixa(-30, 29, -5, 4, 0, 0, 'terra').caixa(-29, 28, -4, 3, 1, 1, 'terra')
        for x in range(-28, 28, 3): v.caixa(x, x, -3, 2, 1, 1, 'terra2')
    v.g = {k: c for k, c in v.g.items() if k[2] >= 0}
    v.fim(nome.capitalize())


def chao():
    """Chao em blocos de 32 cm; agua e caminho um degrau abaixo."""
    v = Vox(); u = .32
    for x in range(-52, 53):
        for y in range(-38, 66):
            X, Y = x * u, y * u
            q = ((X - C.LAGO[0]) / 1.95) ** 2 + ((Y - C.LAGO[1]) / 1.15) ** 2
            if q < 1: v.g[x, y, -2] = 'agua' if RN.random() > .12 else 'agua_luz'
            elif C.dentro(X, Y, C.CAMINHO): v.g[x, y, -2] = 'caminho'; continue
            elif q < 1.75: v.g[x, y, -1] = 'areia'
            else: v.g[x, y, -1] = 'grama' if B.noise.noise(B.V((X * .5, Y * .5, 3))) > -.05 else 'grama2'
            if q >= 1: v.g[x, y, -2] = 'terra'
    v.fim('Chao', u=u, var=.035)
    B.COL.objects[-1].location.z = 0


def montar():
    H = asset
    por(H('PERSONAGEM', personagem), *C.HEROI, giro=12)
    por(H('VACA', vaca), *C.VACA, giro=-38)
    por(H('Casa', casa), *C.CASA); por(H('Torre de defesa', torre), *C.TORRE); por(H('Maquina', maquina), *C.MAQUINA)
    por(H('Esteira', esteira), *C.ESTEIRA); por(H('Chao', chao), 0, 0)
    pl = {'milho': H('Milho', milho), 'abobora': H('Abobora', abobora), 'repolho': H('Repolho', repolho)}
    cant = H('Canteiro', simples, 'canteiro')
    r = random.Random(3)
    for cx, cy, p in C.CANTEIROS:
        por(cant, cx, cy)
        for i in range(5): por(pl[p], cx - 1.9 + i * .95, cy, .12, r.choice((0, 90, 180, 270)))
    av = {'ipe': H('Ipe amarelo', arvore, 'ipe'), 'manga': H('Mangueira', arvore, 'copa2', 'manga'), 'copa': H('Arvore', arvore, 'copa')}
    for x, y, t, e in C.ARVORES: por(av[t], x, y, 0, r.choice((0, 90, 180, 270)) if t != 'manga' else 0, 1)
    arb, ped, cer, tuf = (H(n.capitalize(), simples, n) for n in ('arbusto', 'pedra', 'cerca', 'tufo'))
    for x, y in C.ARBUSTOS: por(arb, x, y, 0, r.choice((0, 90)))
    for x, y in C.PEDRAS: por(ped, x, y, 0, r.choice((0, 90, 180)))
    for x, y, g in C.CERCA: por(cer, x, y, 0, g)
    fim = H('Poste', simples, 'poste')
    for x, y in C.POSTES: por(fim, x, y)
    fl = [H('Flor ' + c, simples, 'flor ' + c) for c in ('branco', 'flor', 'amarelo')]
    for i in range(330):
        x, y = r.uniform(-10, 10), r.uniform(-7, 9)
        if C.livre(x, y, .35): por(r.choice(fl) if i % 5 == 0 else tuf, round(x / U) * U, round(y / U) * U)
