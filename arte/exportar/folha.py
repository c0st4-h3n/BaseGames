"""Folha de contato: abre o .glb pronto, monta as pecas lado a lado e renderiza com cor de vertice e texturas.

Uso: python folha.py farelo|torrao|vaca|personagem|cenario|fazenda|maquinas|cena [--so NOME,NOME] [--giro G] [--lado PX] [--colunas N] [--saida ARQ] [--noite]
     python folha.py cena --mapa fazenda [--alvo X,Z]      (o mapa jogavel, na camera do jogo)
     python folha.py personagem --anim cavar [--ferramenta Enxada|Regador|Saquinho|nada]
"""
import json, math, os, sys
import bpy
from mathutils import Matrix, Vector as V
AQUI = os.path.dirname(os.path.abspath(__file__)); ARTE = os.path.normpath(os.path.join(AQUI, '..', '..', 'jogo', 'arte'))
FOLHAS = os.environ.get('FOLHAS', os.path.join(os.environ.get('TMPDIR', '/tmp'), 'folhas'))
R = math.radians


def material(seca=False, noite=False):
    """Imita o que o jogo faz: cor de vertice x textura, alfa como tipo de superficie."""
    m = bpy.data.materials.new('massa'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); no, li = nt.nodes.new, nt.links.new
    b, out = no('ShaderNodeBsdfPrincipled'), no('ShaderNodeOutputMaterial'); li(b.outputs[0], out.inputs[0])
    at = no('ShaderNodeVertexColor'); at.layer_name = 'Color'; uv = no('ShaderNodeUVMap'); cor = at.outputs['Color']
    def img(n): t = no('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(ARTE, n), check_existing=True); t.image.colorspace_settings.name = 'Non-Color'; li(uv.outputs[0], t.inputs[0]); return t
    def mt(op, a, x): n = no('ShaderNodeMath'); n.operation = op; li(a, n.inputs[0]); n.inputs[1].default_value = x; return n.outputs[0]
    fosca = mt('GREATER_THAN', at.outputs['Alpha'], .75); brilha = mt('LESS_THAN', at.outputs['Alpha'], .25)
    nm = no('ShaderNodeNormalMap'); li(img('massa_seca_normal.png' if seca else 'massa_normal.png').outputs[0], nm.inputs['Color']); li(fosca, nm.inputs['Strength']); li(nm.outputs[0], b.inputs['Normal'])
    if seca:
        mx = no('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[6].default_value = (.102, .061, .044, 1)
        k = no('ShaderNodeMath'); k.operation = 'MAXIMUM'; li(img('massa_seca_mascara.png').outputs[0], k.inputs[0]); li(mt('SUBTRACT', fosca, 0), no('ShaderNodeMath').inputs[0])
        inv = no('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1; li(fosca, inv.inputs[1]); li(inv.outputs[0], k.inputs[1])
        li(k.outputs[0], mx.inputs[0]); li(cor, mx.inputs[7]); cor = mx.outputs[2]
    li(cor, b.inputs['Base Color']); li(cor, b.inputs['Emission Color']); li(mt('MULTIPLY', brilha, 6 if noite else 1.1), b.inputs['Emission Strength'])
    rg = no('ShaderNodeMapRange'); rg.inputs[1].default_value, rg.inputs[2].default_value = .5, 1; rg.inputs[3].default_value, rg.inputs[4].default_value = .3, .92 if seca else .62; li(at.outputs['Alpha'], rg.inputs[0]); li(rg.outputs[0], b.inputs['Roughness'])
    return m


def luz(noite=False):
    sc = bpy.context.scene; l = bpy.data.lights.new('Sol', 'SUN'); l.energy = 1.4 if noite else 3.2; l.color = (.55, .68, 1) if noite else (1, .94, .85); l.angle = R(8)
    o = bpy.data.objects.new('Sol', l); o.rotation_euler = (R(46), 0, R(-32)); sc.collection.objects.link(o)
    w = bpy.data.worlds.new('Ceu'); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
    bg.inputs[0].default_value = (.1, .16, .5, 1) if noite else (1, .88, .75, 1); bg.inputs[1].default_value = .35 if noite else .62
    sc.render.engine = 'CYCLES'; c = sc.cycles; c.device = 'CPU'; c.samples = 20; c.use_denoising = True; c.max_bounces = 2; c.diffuse_bounces = 1; c.use_adaptive_sampling = True; c.adaptive_threshold = .06
    sc.render.threads_mode = 'FIXED'; sc.render.threads = 3; sc.view_settings.view_transform = 'AgX'
    try: sc.view_settings.look = 'AgX - Medium High Contrast'
    except TypeError: pass


def chao(cor=(.262, .552, .130, 1), tam=80):
    me = bpy.data.meshes.new('chao'); me.from_pydata([(-tam, -tam, 0), (tam, -tam, 0), (tam, tam, 0), (-tam, tam, 0)], [], [(0, 1, 2, 3)]); o = bpy.data.objects.new('chao', me); bpy.context.scene.collection.objects.link(o)
    m = bpy.data.materials.new('chao'); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = cor; b.inputs['Roughness'].default_value = .9; me.materials.append(m)


def camera(alvo, larg, alt, incl=32, giro=0):
    sc = bpy.context.scene; c = bpy.data.cameras.new('cam'); c.type = 'ORTHO'; c.ortho_scale = max(larg, alt * sc.render.resolution_x / sc.render.resolution_y) if sc.render.resolution_x >= sc.render.resolution_y else max(alt, larg * sc.render.resolution_y / sc.render.resolution_x)
    o = bpy.data.objects.new('cam', c); d = V((math.sin(R(giro)) * math.cos(R(incl)), -math.cos(R(giro)) * math.cos(R(incl)), math.sin(R(incl)))); o.location = V(alvo) + d * 60
    o.rotation_euler = (V(alvo) - o.location).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o); sc.camera = o


def abrir(nome):
    antes = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(ARTE, nome + '.glb')); return [o for o in bpy.data.objects if o not in antes]


def grade(malhas, arq, giro=0, colunas=4, lado=420, incl=32, seca=False, noite=False, folga=1.12):
    """malhas = [(nome, mesh, matriz)]; cada uma na sua casa da grade, com o nome embaixo."""
    sc = bpy.context.scene; mt = material(seca, noite); cx = [[(M @ v.co) for v in me.vertices] for _, me, M in malhas]
    tam = max(max(max(abs(p.x) for p in c), max(abs(p.y) for p in c)) for c in cx) * 2 * folga; alt = max(max(p.z for p in c) for c in cx)
    passo_y = tam * .5 + alt * 1.02 / math.tan(R(90 - incl)) if False else (tam * math.sin(R(incl)) + alt * math.cos(R(incl))) / math.sin(R(incl)); lin = math.ceil(len(malhas) / colunas)
    for i, (nome, me, M) in enumerate(malhas):
        o = bpy.data.objects.new(nome, me); me.materials.clear(); me.materials.append(mt); sc.collection.objects.link(o)
        x, y = (i % colunas) * tam, -(i // colunas) * passo_y; o.matrix_world = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(R(giro), 4, 'Z') @ M
        t = bpy.data.curves.new('t', 'FONT'); t.body = nome; t.size = tam * .075; t.align_x = 'CENTER'; to = bpy.data.objects.new('t', t); to.location = (x, y - tam * .47, .01); to.rotation_euler.x = R(incl * .6); sc.collection.objects.link(to)
        k = bpy.data.materials.get('letra') or bpy.data.materials.new('letra'); k.diffuse_color = (0, 0, 0, 1); k.use_nodes = True; next(n for n in k.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = (.02, .02, .02, 1); t.materials.append(k)
    chao(); luz(noite); L, A = colunas * tam, lin * passo_y * math.sin(R(incl)); sc.render.resolution_x = colunas * lado; sc.render.resolution_y = round(colunas * lado * A / L)
    camera(((colunas - 1) * tam / 2, -(lin - 1) * passo_y / 2, alt * .5 * math.cos(R(incl)) ** 2 * .9), L, A, incl); sc.render.filepath = arq; bpy.ops.render.render(write_still=True); print('folha', arq)


def op(a, n, d): return a[a.index(n) + 1] if n in a else d


def cena(a):
    """A cena inteira a partir do cenario.json (ou do fazenda.json, com --mapa fazenda), na camera do jogo."""
    mapa = op(a, '--mapa', 'cenario'); d = json.load(open(os.path.join(ARTE, mapa + '.json'))); noite = '--noite' in a; mt, ms = material(False, noite), material(True, noite); sc = bpy.context.scene; pecas = {}
    for n in ('cenario', 'vaca', 'farelo', 'torrao') if mapa == 'cenario' else ('cenario', 'fazenda', 'maquinas', 'vaca'):
        if not os.path.exists(os.path.join(ARTE, n + '.glb')): continue
        for o in abrir(n):
            if o.type == 'MESH': o.data.materials.clear(); o.data.materials.append(ms if n in ('farelo', 'torrao') else mt); pecas[o.name] = o.data; o.hide_render = True
    def por(n, x, z, giro=0, y=0, e=1): o = bpy.data.objects.new(n, pecas[n]); o.location = (x, -z, y); o.rotation_euler.z = giro; o.scale = (e,) * 3; sc.collection.objects.link(o)
    for i in d['instancias']: por(i['peca'], i['x'], i['z'], i['giro'], i['y'], i['escala'])
    if 'parada_0' in pecas: por('parada_0', d['vaca'][0], d['vaca'][1], d['vaca'][2])
    for k, (x, y, g) in enumerate(((5.75, -.35, -48), (6.75, -1.45, -40), (5.3, -2.95, -62), (.95, -3.3, 48), (2.75, -3.35, 25)) if 'andar_0' in pecas else ()): por(f'andar_{k}', x, -y, R(g))
    chao(); luz(noite); sc.render.resolution_x, sc.render.resolution_y = 1600, 760; c = bpy.data.cameras.new('c'); c.angle = 2 * math.atan(15.8 / 2 / 30); o = bpy.data.objects.new('c', c); ax, az = map(float, op(a, '--alvo', '.35,-.62').split(',')); al = V((ax, -az, .4)); o.location = al + V((0, -math.cos(R(43)), math.sin(R(43)))) * 30
    o.rotation_euler = (al - o.location).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o); sc.camera = o
    sc.render.filepath = op(a, '--saida', os.path.join(FOLHAS, ('cena' if mapa == 'cenario' else mapa + '_mapa') + ('_noite.png' if noite else '.png'))); bpy.ops.render.render(write_still=True); print('folha', sc.render.filepath)


def main():
    a = sys.argv[1:]; nome = a[0]; os.makedirs(FOLHAS, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True)
    if nome == 'cena': return cena(a)
    giro = float(op(a, '--giro', -28 if nome not in ('cenario', 'fazenda', 'maquinas') else 0)); so = op(a, '--so', None); obs = abrir(nome); ms = []
    if nome == 'personagem':
        arm = next(o for o in obs if o.type == 'ARMATURE'); sc = bpy.context.scene; esconder = set(op(a, '--sem', 'Olhos_fechados,Boca_aberta').split(','))
        anim, poses = op(a, '--anim', 'andar'), op(a, '--poses', None); ac = next(x for x in bpy.data.actions if x.name.startswith(anim)); arm.animation_data.action = ac
        for t in arm.animation_data.nla_tracks: t.mute = True
        n = dict(parado=24, andar=8, plantar=5, comemorar=10, cortar=7).get(anim, 6); import bmesh; ferr = op(a, '--ferramenta', dict(plantar='Saquinho', regar='Regador', colher='nada', comemorar='nada', cortar='Machado').get(anim, 'Enxada'))
        for f in ([int(x) for x in poses.split(',')] if poses else range(n)):
            t = f / 12 * sc.render.fps + .01; sc.frame_set(int(t), subframe=t - int(t)); dg = bpy.context.evaluated_depsgraph_get(); bm = bmesh.new()
            for o in obs:
                if o.type != 'MESH' or o.name in esconder or not o.name.startswith(('Corpo_', 'Olhos_redondo', 'Boca_sorriso', 'Cabelo_' + op(a, '--cabelo', 'curto'), ferr)) or o.name.endswith('_chapeu'): continue
                ev = o.evaluated_get(dg); me = bpy.data.meshes.new_from_object(ev, depsgraph=dg); me.transform(o.matrix_world); bm.from_mesh(me)
            me = bpy.data.meshes.new(f'{anim}_{f}'); bm.to_mesh(me); bm.free(); ms.append((f'{anim} {f}', me, Matrix()))
    else:
        for o in obs:
            if o.type == 'MESH' and (not so or o.name in so.split(',') or any(o.name.startswith(x[:-1]) for x in so.split(',') if x.endswith('*'))): ms.append((o.name, o.data, Matrix()))
    if nome in ('cenario', 'fazenda', 'maquinas'):           # cada peca centrada, no chao e do mesmo tamanho na folha
        for i, (n, me, M) in enumerate(ms):
            c = [v.co for v in me.vertices]; m = V([min(p[k] for p in c) for k in range(3)]); b = V([max(p[k] for p in c) for k in range(3)])
            e = 1 / max(b.x - m.x, b.y - m.y, (b.z - m.z) * .8); ms[i] = (n, me, Matrix.Scale(e, 4) @ Matrix.Translation(-V(((m.x + b.x) / 2, (m.y + b.y) / 2, min(0, m.z) if m.z < -.05 else 0))))
    for o in obs: o.hide_render = True
    grade(ms, op(a, '--saida', os.path.join(FOLHAS, nome + '.png')), giro, int(op(a, '--colunas', 4)), int(op(a, '--lado', 420)), float(op(a, '--incl', 32)), nome in ('farelo', 'torrao'), '--noite' in a)


if __name__ == '__main__': main()
