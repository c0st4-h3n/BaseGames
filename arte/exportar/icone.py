"""Icones do app: o rosto do personagem em massinha, renderizado no Blender. Uso: python icone.py [--saida PASTA] [--amostras N]

icone.png        512x512, cantos redondos (loja, tela inicial antiga e projeto)
icone_frente.png 432x432, so o personagem; rosto e chapeu dentro do circulo central de 264 px
icone_fundo.png  432x432, a parede de massa, sem transparencia
icone_mono.png   432x432, a mesma pose em branco puro (icone com a cor do tema)
"""
import math, os, sys, tempfile
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__))
for p in ('testes-visuais', 'telas-v0'): sys.path.insert(0, os.path.join(AQUI, '..', p))
import bpy        # sem massa.py de proposito: aqui vale o modelo cheio, nao a malha leve do jogo
from mathutils import Vector as V
import base as B, cena as C, gerar, animacao as An

R = math.radians; JOGO = os.path.join(AQUI, '..', '..', 'jogo'); FRENTE = 432; SEGURO = 264; CENTRO = V((0, 0, 1.335))
RAIO = .705        # do centro ate a ponta da aba, em metros: e o que tem de caber no circulo seguro


def heroi():
    """Busto de frente, cabeca tombada de leve e sorrindo. Bracos soltos; sem enxada nem pernas."""
    e = gerar.ESTILOS['4_massinha']; e.mats = {}; B.usar(e); B.COL = bpy.context.scene.collection; J, _ = An.heroi(); D = An.D; some = []
    J['pos'].location = (0, 0, 0); J['pos'].rotation_euler.z = 0; J['tronco'].rotation_euler = (0, 0, R(-6)); J['cabeca'].rotation_euler = (R(-3), R(-5), R(-7))
    for n in ('anteE', 'anteD', 'pernaE', 'pernaD', 'peE', 'peD', 'enxada'): some.append(J[n])
    for n, o in J['rosto'].items():
        if n not in ('olho_aberto', 'boca_sorriso'): some.append(o)
    for s, l in ((1, 'E'), (-1, 'D')):
        p = V((s * D['C'] * .84, 0, D['L'] + D['T'] * .74)); q = p + V((s * .13, -.03, -.24)); r = V((0, 0, 1)).rotation_difference(q - p)
        for n, a in (('braco', p), ('manga', p.lerp(q, .8))): J[n + l].location = a; J[n + l].rotation_quaternion = r
    for o in some:
        for c in o.children_recursive: c.hide_render = True
    return J


def parede():
    """Parede verde com um disco mais claro apertado nela e bolinhas de massa em volta."""
    antes = set(bpy.context.scene.collection.objects); g = B.G
    p = g('grama', 'parede'); p.caixa((9, .3, 9), (0, 1.25, 1.3)); p.fim(bevel=0)
    d = g('grama_luz', 'disco'); d.cone(.98, .98, .12, (0, 1.10, CENTRO.z), (90, 0, 0), segs=64); d.fim(bevel=.05)
    b = g('cal', 'bolinhas')
    for i in range(16): a = R(i * 22.5 + 11); b.bola(.062, (1.20 * math.cos(a), 1.09, CENTRO.z + 1.20 * math.sin(a)), (1, .5, 1), irr=.03)
    b.fim(); return [o for o in bpy.context.scene.collection.objects if o not in antes]


def camera(meia, alvo=CENTRO):
    """Camera quase reta de frente, com `meia` metros do centro ate a beirada da imagem."""
    c = C.camera('cam', alvo, 5, 7.5, 2 * meia); bpy.context.scene.camera = c


def tirar(lado, amostras, vazado, tom='AgX'):
    sc = bpy.context.scene; r = sc.render; r.engine = 'CYCLES'; cy = sc.cycles; cy.device = 'CPU'; cy.samples = amostras; cy.use_denoising = True; cy.max_bounces = 4; r.film_transparent = vazado; r.resolution_x = r.resolution_y = lado * 2; r.resolution_percentage = 100
    sc.view_settings.view_transform = tom; sc.view_settings.look = 'AgX - Medium High Contrast' if tom == 'AgX' else 'None'; arq = os.path.join(tempfile.mkdtemp(), 'x.png'); r.filepath = arq; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(arq); a = np.empty(lado * lado * 16, 'f4'); im.pixels.foreach_get(a); a = a.reshape(lado * 2, lado * 2, 4)[::-1]; a = np.concatenate([a[..., :3] * a[..., 3:], a[..., 3:]], 2).reshape(lado, 2, lado, 2, 4).mean((1, 3)); al = a[..., 3:]; return np.concatenate([np.where(al > 1e-4, a[..., :3] / np.maximum(al, 1e-4), 0), al], 2)


def salvar(a, arq, alfa=True):
    n = a.shape[0]; im = bpy.data.images.new('s', n, n, alpha=alfa); im.alpha_mode = 'STRAIGHT' if alfa else 'NONE'; im.pixels.foreach_set(np.clip(a[::-1], 0, 1).astype('f4').ravel()); im.update()
    sc = bpy.context.scene; sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA' if alfa else 'RGB'; sc.render.image_settings.color_depth = '8'; im.filepath_raw = arq; im.file_format = 'PNG'; im.save(); print(os.path.basename(arq), n, flush=True)


def principal():
    a = sys.argv[1:]; op = lambda n, d: a[a.index(n) + 1] if n in a else d
    saida = op('--saida', JOGO); am = int(op('--amostras', 96)); os.makedirs(saida, exist_ok=True); f = lambda n: os.path.join(saida, n + '.png')
    bpy.ops.wm.read_factory_settings(use_empty=True); J = heroi(); fundo = parede()
    for m in B.E.mats.values():
        An.digitais(m, False)
        for n in m.node_tree.nodes:
            if n.type == 'BSDF_PRINCIPLED': n.inputs['Subsurface Weight'].default_value = 0
    C.sol(3.0, (1, .94, .85), 12, alt=46, az=-32); C.ceu('#FFF1E0', .85); mostra = lambda sim: [setattr(o, 'hide_render', not sim) for o in fundo]; gente = [o for o in J['pos'].children_recursive if o.type == 'MESH' and not o.hide_render]
    # icone cheio: mais perto, com a parede atras
    camera(.80, CENTRO + V((0, 0, -.04))); q = tirar(512, am, False); y, x = np.mgrid[:512, :512] + .5; r = 96; d = np.hypot(np.maximum(np.abs(x - 256) - 256 + r, 0), np.maximum(np.abs(y - 256) - 256 + r, 0)); q[..., 3] = np.clip(r - d + .5, 0, 1); salvar(q, f('icone'))
    # camadas do icone que o Android recorta
    camera(RAIO * FRENTE / SEGURO); mostra(False); salvar(tirar(FRENTE, am, True), f('icone_frente'))
    mostra(True); [setattr(o, 'hide_render', True) for o in gente]; salvar(tirar(FRENTE, am, False), f('icone_fundo'), False)
    # uma cor so: pele, palha e roupa brancas; cabelo, fita, olhos e boca vazados
    mostra(False); [setattr(o, 'hide_render', False) for o in gente]
    for n, m in B.E.mats.items():
        nt = m.node_tree; s = next(x for x in nt.nodes if x.type == 'OUTPUT_MATERIAL'); vaza = n in ('cabelo', 'vermelho', 'olho'); e = nt.nodes.new('ShaderNodeHoldout' if vaza else 'ShaderNodeEmission'); nt.links.new(e.outputs[0], s.inputs['Surface'])
    q = tirar(FRENTE, 32, True, 'Standard'); q[..., :3] = 1; salvar(q, f('icone_mono'))


if __name__ == '__main__': principal()
