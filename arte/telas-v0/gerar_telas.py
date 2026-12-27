"""Cenas-conceito da V0 em massinha: fazenda de dia, ataque a noite e os inimigos (Ressecados).

Uso: python gerar_telas.py [dia] [noite] [inimigos] [--amostras 32] [--saida PASTA]
"""
import math, os, random, sys
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..', 'testes-visuais'))
import bpy
from mathutils import Matrix, Vector as V
import base as B, cena as C, pecas as P, gerar, animacao as An
from base import G, R, asset, por

SECO = dict(seca='#D9C6AC', seca2='#B59C82', brasa='#FFB347', luz_quente='#FFD890')


def rachar(m, fenda=.03, escala=3.4):
    """Massa ressecada: rachaduras escuras e fundas."""
    nt = m.node_tree; no, li = nt.nodes.new, nt.links.new
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); bp = next(n for n in nt.nodes if n.type == 'BUMP')
    tc = next(n for n in nt.nodes if n.type == 'TEX_COORD')
    vo = no('ShaderNodeTexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = escala
    li(tc.outputs['Object'], vo.inputs['Vector'])
    rp = no('ShaderNodeValToRGB'); rp.color_ramp.elements[0].position = fenda * .35; rp.color_ramp.elements[1].position = fenda * 1.7
    li(vo.outputs['Distance'], rp.inputs[0])
    mx = no('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[6].default_value = B.rgb('#5A463B')
    li(rp.outputs[0], mx.inputs[0]); li(b.inputs['Base Color'].links[0].from_socket, mx.inputs[7]); li(mx.outputs[2], b.inputs['Base Color'])
    velho = bp.inputs['Height'].links[0].from_socket
    s = no('ShaderNodeMath'); s.operation = 'ADD'; li(velho, s.inputs[0])
    k = no('ShaderNodeMath'); k.operation = 'MULTIPLY'; k.inputs[1].default_value = 1.6; li(rp.outputs[0], k.inputs[0]); li(k.outputs[0], s.inputs[1])
    li(s.outputs[0], bp.inputs['Height']); bp.inputs['Strength'].default_value = .7
    b.inputs['Roughness'].default_value = .95; b.inputs['Coat Weight'].default_value = 0


def brilhar(nome, forca):
    b = next(n for n in B.mat(nome).node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Emission Color'].default_value = B.rgb(B.E.cores[nome]); b.inputs['Emission Strength'].default_value = forca


def farelo():
    """Pequeno e rapido: vai na plantacao."""
    c, d = G('seca', 'farelo'), G('seca2', 'pes')
    c.bola(.3, (0, 0, .4), (1, .92, 1.02), irr=.045); c.bola(.13, (.17, .05, .64), irr=.12); c.bola(.1, (-.13, .02, .68), irr=.12)
    for s in (-1, 1):
        d.bola(.1, (s * .14, -.03, .08), (1, 1.25, .8), irr=.05); c.membro((s * .26, -.05, .42), (s * .37, -.22, .33), .06, .075)
    c.fim(bevel=0); d.fim(bevel=0); cara(.3, .43, .92)


def torrao():
    """Grande e lento: vai nas maquinas."""
    c, d = G('seca2', 'torrao'), G('seca', 'placas')
    c.bola(.62, (0, 0, .82), (1.08, .9, .98), quad=.88, irr=.035)
    for x, y, z, r in ((.42, .1, 1.28, .22), (-.38, .15, 1.33, .19), (0, .3, 1.42, .2)): d.bola(r, (x, y, z), (1.1, .9, .8), irr=.1)
    for s in (-1, 1):
        c.membro((s * .3, 0, .4), (s * .32, -.03, .1), .2, .22)
        c.membro((s * .6, -.05, .92), (s * .82, -.3, .5), .17, .2); d.bola(.24, (s * .84, -.34, .42), irr=.08)
    c.fim(bevel=0); d.fim(bevel=0); cara(.62, .92, .87)


def cara(r, z, prof):
    f, o, b = G('olho', 'orbita'), G('brasa', 'olhos_acesos'), G('olho', 'boca_seca')
    for s in (-1, 1):
        f.bola(r * .22, (s * r * .36, -r * prof * .93, z + r * .08), (1, .45, 1.05), irr=0)
        o.bola(r * .12, (s * r * .36, -r * prof * 1.02, z + r * .06), (1, .5, 1), irr=0)
        f.membro((s * r * .14, -r * prof * 1.0, z + r * .25), (s * r * .6, -r * prof * .86, z + r * .37), r * .055)
    pts = [V((r * x, -r * prof * (1.05 - abs(x) * .3), z - r * (.3 + (.07 if i % 2 else 0)))) for i, x in enumerate((-.28, -.14, 0, .14, .28))]
    for u, v in zip(pts, pts[1:]): b.membro(u, v, r * .045)
    f.fim(bevel=0); o.fim(bevel=0); b.fim(bevel=0)


def lampiao():
    m, l = G('madeira', 'poste'), G('luz_quente', 'vidro_aceso')
    m.membro((0, 0, 0), (0, 0, 1.25), .06, .05); m.membro((0, 0, 1.2), (.28, 0, 1.3), .04)
    l.bola(.12, (.28, 0, 1.12), (1, 1, 1.15), irr=0); m.cone(.16, .03, .12, (.28, 0, 1.22)); m.fim(); l.fim(bevel=0)


def ponto(pos, forca, cor=(1, .68, .32), raio=.15):
    l = bpy.data.lights.new('quente', 'POINT'); l.energy, l.color, l.shadow_soft_size = forca, cor, raio
    o = bpy.data.objects.new('quente', l); o.location = pos; bpy.context.scene.collection.objects.link(o)


def esmagada():
    """Abobora atacada: metade no chao."""
    a = G('laranja', 'pedacos')
    for i, (x, y, r) in enumerate(((-.2, .02, .17), (.14, -.12, .14), (.22, .12, .1), (-.02, .2, .09), (-.08, -.2, .07))): a.bola(r, (x, y, .05), (1.25, 1, .45), irr=.1)
    a.fim(); f = G('verde_folha'); f.folha((0, 0, .05), 200, .42, .13, .1, .12, n=4, dobra=.3); f.fim()


def preparar(cena):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    e = gerar.ESTILOS['4_massinha']; e.mats = {}; e.cores = dict(e.cores, **SECO); B.usar(e)
    noite = cena == 'noite'
    if cena == 'inimigos':
        c = asset('Chao', lambda: (lambda g: (g.caixa((60, 60, .2), (0, 6, -.1)), g.fim(bevel=0)))(G('grama')))
        por(c, 0, 0); por(asset('Farelo', farelo), -1.15, -.15, 0, 14); por(asset('Torrao', torrao), .45, .25, 0, -10)
        for x, y in ((-2.1, .9), (1.75, -.5), (-.35, -.75), (2.1, 1.2), (-1.9, -.7)): por(asset('Tufo', P.tufo), x, y, 0, x * 90)
        cam = C.camera('cam', (-.2, .1, .72), 17, 9, 4.3)
    else:
        hero = P.personagem, P.vaca
        if noite: P.personagem = P.vaca = lambda: None       # todo mundo dormindo
        C.montar(); P.personagem, P.vaca = hero
        cam = C.camera('cam', (.35, .62, .4), 43, 30, 15.8)
        lp = asset('Lampiao', lampiao)
        for x, y, g in ((-5.9, 1.0, 0), (-.35, 1.05, 180), (5.75, 1.3, 180)): por(lp, x, y, 0, g)
    if noite:
        f, t = asset('Farelo', farelo), asset('Torrao', torrao)
        for x, y, g in ((5.75, -.35, -48), (6.75, -1.45, -40), (5.3, -2.95, -62), (6.45, -2.75, -45), (7.35, -.35, -52), (.95, -3.3, 48), (2.75, -3.35, 25), (7.8, -2.1, -38)): por(f, x, y, 0, g)
        for x, y, g in ((-1.0, -2.5, 42), (7.2, 1.0, -46)): por(t, x, y, 0, g)
        # aboboras da ponta ja foram atacadas
        es = asset('Abobora esmagada', esmagada)
        for o in list(bpy.context.scene.collection.objects):
            if o.name.startswith('Abobora') and o.instance_type == 'COLLECTION' and o.location.x > 3.3: p = o.location; por(es, p.x, p.y, .1, 40 * p.x); o.instance_type = 'NONE'
        # flecha da besta no ar
        d = V((6.9, -1.4, .5)) - V((5.6, 2.4, 2.9))
        fl = asset('Flecha', lambda: (lambda g: (g.membro((0, 0, -.35), (0, 0, .3), .03), g.cone(.07, .005, .16, (0, 0, .3)), g.fim()))(G('branco', 'flecha')))
        o = por(fl, 6.15, .8, 1.85); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = V((0, 0, 1)).rotation_difference(d)
    for n, m in list(e.mats.items()):
        if cena != 'inimigos' or n != 'grama': An.digitais(m, False)      # de perto, dedo no chao parece poca
    for n in ('seca', 'seca2'):
        if n in e.mats: rachar(e.mats[n], escala=3.4 if n == 'seca' else 2.1)
    if 'brasa' in e.mats: brilhar('brasa', 9 if noite else 1.2)
    if 'luz_quente' in e.mats: brilhar('luz_quente', 9 if noite else .3)
    if noite:
        brilhar('vidro', 0); b = next(n for n in e.mats['vidro'].node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
        b.inputs['Emission Color'].default_value = B.rgb('#FFC869'); b.inputs['Emission Strength'].default_value = 9
        C.sol(1.7, (.55, .68, 1), 6, alt=46, az=-30); C.ceu('#5A6FC4', .42)
        for x, y in ((-5.62, 1.0), (-.63, 1.05), (5.47, 1.3)): ponto((x, y - .1, 1.05), 95)
        ponto((-3.9, 1.2, 1.3), 45)
    else:
        C.sol(3.0, (1, .94, .85), 9, alt=42); C.ceu('#FFF1E0', .75)
    sc = bpy.context.scene; bpy.context.view_layer.layer_collection.children['ASSETS'].exclude = True
    eixo = cam.rotation_euler.to_matrix() @ V((0, 0, -1)); alvo = V((0, 0, .7)) if cena == 'inimigos' else V((.5, -1.4, .5))
    cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = .9 if cena == 'inimigos' else .16; cam.data.dof.focus_distance = (alvo - cam.location).dot(eixo)
    sc.camera = cam; sc.render.engine = 'CYCLES'; cy = sc.cycles
    cy.device = 'CPU'; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .04; cy.use_denoising = True
    cy.max_bounces = 3; cy.diffuse_bounces = 1; cy.glossy_bounces = 2; cy.use_fast_gi = True
    for m in bpy.data.materials:
        for n in (m.node_tree.nodes if m.node_tree else ()):
            if n.type == 'BSDF_PRINCIPLED': n.inputs['Subsurface Weight'].default_value = 0
    sc.view_settings.view_transform = 'AgX'
    try: sc.view_settings.look = 'AgX - Medium High Contrast'
    except TypeError: pass
    sc.render.resolution_x, sc.render.resolution_y = (1500, 940) if cena == 'inimigos' else (2000, 900)


def main():
    a = sys.argv[1:]; op = lambda n, d: a[a.index(n) + 1] if n in a else d
    saida = op('--saida', os.path.join(AQUI, 'cenas')); os.makedirs(saida, exist_ok=True)
    for c in [c for c in ('dia', 'noite', 'inimigos') if c in a] or ('dia', 'noite', 'inimigos'):
        preparar(c); sc = bpy.context.scene; sc.cycles.samples = int(op('--amostras', 48)); sc.render.resolution_percentage = int(op('--tamanho', 100))
        sc.render.filepath = os.path.join(saida, c + '.png'); bpy.ops.render.render(write_still=True); print('==', c, flush=True)


if __name__ == '__main__': main()
