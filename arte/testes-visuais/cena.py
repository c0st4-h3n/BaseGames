"""Monta a mesma cena para qualquer estilo: posicoes, cameras e luz."""
import math, random
import bpy
from mathutils import Vector as V
import base as B, pecas as P
from base import G, R, asset, por

# posicoes compartilhadas pelos cinco estilos
CASA, TORRE, HEROI, VACA = (-3.9, 3.1), (5.7, 2.95), (-1.15, -1.75), (-3.55, -1.35)
CANTEIROS = [(2.75, .55, 'milho'), (2.75, -.75, 'repolho'), (2.75, -2.05, 'abobora')]
MAQUINA, ESTEIRA = (.35, 2.15), (1.05, 2.15)
LAGO = (4.6, -4.55)
CAMINHO = [(-4.6, 1.75), (-3.4, 1.65), (-2.5, .9), (-1.0, .75), (-.2, 1.1), (.15, .6), (-.35, -.6), (-.35, -2.6), (-.8, -4.4), (-.7, -9), (-2.3, -9), (-2.2, -4.4), (-1.9, -2.6), (-2.0, -.9), (-2.9, .35), (-4.2, .95)]
ARVORES = [(1.6, 5.2, 'ipe', 1.05), (-7.3, 1.9, 'manga', 1.0), (8.6, .6, 'manga', 1.0), (-6.9, 5.4, 'copa', 1.15), (4.2, 7.0, 'copa', 1.2), (8.6, 5.6, 'copa', 1.1), (-1.2, 7.0, 'copa', 1.15), (-4.4, 7.6, 'ipe', 1.1), (-8.9, -1.6, 'copa', 1.1), (8.9, -3.2, 'ipe', .95), (-9.8, 3.6, 'copa', 1.1), (11, 3.2, 'copa', 1.1), (6.6, 8.8, 'copa', 1.2), (1.4, 9.2, 'copa', 1.2), (-8, 9, 'copa', 1.2), (11, 8, 'copa', 1.2), (-11, 7, 'copa', 1.2)]
ARBUSTOS = [(-6.2, 3.6), (-1.6, 3.9), (3.7, 4.4), (7.4, 2.2), (-6.4, -4.0), (6.9, -2.9)]
PEDRAS = [(-5.9, .3), (6.4, -.9), (2.4, -4.2), (6.6, -4.1), (-3.3, -4.6), (3.9, 4.0)]
CERCA = [(-7.0 + i * 1.2, -3.0, 0) for i in range(4)] + [(1.75 + i * 1.2, 3.3, 0) for i in range(2)]
POSTES = [(-2.2, -3.0), (4.15, 3.3)]        # poste que fecha cada cerca


def dentro(x, y, pol):
    c = False
    for (x1, y1), (x2, y2) in zip(pol, pol[1:] + pol[:1]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1: c = not c
    return c


def livre(x, y, m=.25):
    if any(dentro(x + dx, y + dy, CAMINHO) for dx in (-m, 0, m) for dy in (-m, 0, m)): return False
    if -m < x - .2 < 5.2 + m and -2.6 - m < y < 2.8 + m: return False
    if abs(x - CASA[0]) < 2.1 + m and abs(y - CASA[1]) < 1.7 + m: return False
    if abs(x - TORRE[0]) < .9 and abs(y - TORRE[1]) < .9: return False
    if ((x - LAGO[0]) / 2.1) ** 2 + ((y - LAGO[1]) / 1.3) ** 2 < 1: return False
    return math.hypot(x - HEROI[0], y - HEROI[1]) > .5 and math.hypot(x - VACA[0], y - VACA[1]) > .9


def montar():
    A = {
        'ipe': asset('Ipe amarelo', P.arvore, 'ipe', None, True),
        'manga': asset('Mangueira', P.arvore, 'copa2', 'manga'),
        'copa': asset('Arvore', P.arvore, 'copa'),
        'milho': asset('Milho', P.milho), 'abobora': asset('Abobora', P.abobora), 'repolho': asset('Repolho', P.repolho),
    }
    por(asset('PERSONAGEM', P.personagem), *HEROI, giro=12)
    por(asset('VACA', P.vaca), *VACA, giro=-38)
    por(asset('Casa', P.casa), *CASA)
    por(asset('Torre de defesa', P.torre), *TORRE, giro=-14)
    por(asset('Maquina', P.maquina), *MAQUINA)
    por(asset('Esteira', P.esteira), *ESTEIRA)
    por(asset('Lago', P.lago), *LAGO)
    cant = asset('Canteiro', P.canteiro)
    r = random.Random(3)
    for cx, cy, planta in CANTEIROS:
        por(cant, cx, cy)
        for i in range(5):
            por(A[planta], cx - 1.9 + i * .95, cy + r.uniform(-.04, .04), .1, r.uniform(0, 360), r.uniform(.9, 1.08))
    for x, y, t, e in ARVORES: por(A[t], x, y, 0, r.uniform(-25, 25), e)
    arb, ped, cer = asset('Arbusto', P.arbusto), asset('Pedra', P.pedra), asset('Cerca', P.cerca)
    for x, y in ARBUSTOS: por(arb, x, y, 0, r.uniform(0, 360), r.uniform(.8, 1.15))
    for x, y in PEDRAS: por(ped, x, y, 0, r.uniform(0, 360), r.uniform(.8, 1.3))
    for x, y, g in CERCA: por(cer, x, y, 0, g)
    fim = asset('Poste', P.poste)
    for x, y in POSTES: por(fim, x, y)
    tufo = asset('Tufo', P.tufo)
    flores = [asset('Flor ' + c, P.flor, c) for c in ('branco', 'flor', 'amarelo')]
    n = 0
    while n < 330:
        x, y = r.uniform(-10, 10), r.uniform(-7, 9)
        if livre(x, y):
            n += 1
            if n % 6 == 0:
                k = r.choice(flores)
                for _ in range(3): por(k, x + r.uniform(-.25, .25), y + r.uniform(-.25, .25), 0, 0, r.uniform(.85, 1.25))
            else: por(tufo, x, y, 0, r.uniform(0, 360), r.uniform(.7, 1.3))
    asset_chao = asset('Chao', chao)
    por(asset_chao, 0, 0)


def chao():
    g = G('grama')
    if B.E.tipo == 'lowpoly':
        import bmesh
        N, S = 56, 44.0
        vs = bmesh.ops.create_grid(g.bm, x_segments=N, y_segments=N, size=S / 2)['verts']
        for v in vs:
            v.co.x += B.RNG.uniform(-.22, .22); v.co.y += B.RNG.uniform(-.22, .22); v.co.z = B.RNG.uniform(-.05, 0)
        bmesh.ops.triangulate(g.bm, faces=g.bm.faces)
    else:
        g.caixa((60, 60, .2), (0, 6, -.1))
    g.fim(bevel=0, contorno=False)
    c = G('caminho'); c.mancha(CAMINHO, -.02, .05); c.fim(bevel=.02 if B.E.bevel else 0, contorno=False)
    p = G('areia', 'pedras_caminho')
    for i, (x, y) in enumerate(((-3.6, 1.2), (-2.75, .85), (-1.9, .35), (-1.1, -.1), (-1.35, -3.0), (-1.1, -3.9), (-1.6, -4.8), (-1.2, -5.7))):
        p.cone(.27, .24, .06, (x, y, .02), (0, 0, i * 40), segs=7 if not B.E.liso else 14)
    p.fim(contorno=.6, bevel=.02 if B.E.bevel else 0)


# ------------------------------------------------------------------ camera e luz
def camera(nome, alvo, incl, dist, largura, giro=0, orto=False):
    cam = bpy.data.cameras.new(nome)
    ob = bpy.data.objects.new(nome, cam)
    d = V((math.sin(R(giro)) * math.cos(R(incl)), -math.cos(R(giro)) * math.cos(R(incl)), math.sin(R(incl))))
    ob.location = V(alvo) + d * dist
    ob.rotation_euler = (V(alvo) - ob.location).to_track_quat('-Z', 'Y').to_euler()
    if orto: cam.type, cam.ortho_scale = 'ORTHO', largura
    else: cam.angle = 2 * math.atan(largura / 2 / dist)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def sol(forca, cor, angulo, alt=48, az=-30):
    l = bpy.data.lights.new('Sol', 'SUN')
    l.energy, l.color, l.angle = forca, cor, R(angulo)
    o = bpy.data.objects.new('Sol', l)
    o.rotation_euler = (R(90 - alt), 0, R(az))
    bpy.context.scene.collection.objects.link(o)


def ceu(cor, forca):
    w = bpy.data.worlds.new('Ceu'); bpy.context.scene.world = w
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
    bg.inputs[0].default_value = B.rgb(cor); bg.inputs[1].default_value = forca
