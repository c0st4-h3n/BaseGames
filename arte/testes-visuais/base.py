"""Ferramentas de modelagem e materiais compartilhadas pelos estilos."""
import math, random
import bpy, bmesh
from mathutils import Vector, Matrix, Euler, noise

V = Vector
R = math.radians


class Estilo:
    """Parametros que mudam a modelagem e o material de cada estilo."""
    def __init__(s, nome, tipo, cores, segs=24, liso=True, bevel=0.0, bevseg=1,
                 contorno=0.0, irregular=0.0, corpo=None):
        s.nome, s.tipo, s.cores = nome, tipo, cores
        s.segs, s.liso, s.bevel, s.bevseg = segs, liso, bevel, bevseg
        s.contorno, s.irregular = contorno, irregular
        s.corpo = corpo or {}
        s.mats = {}


E = None          # estilo atual
COL = None        # colecao onde as pecas entram
RNG = random.Random(7)


def usar(estilo):
    global E, RNG
    E = estilo
    RNG = random.Random(7)


def rgb(h, a=1.0):
    """#hex sRGB -> linear"""
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c) + (a,)


# ------------------------------------------------------------------ materiais
def _no(nt, tipo, **kw):
    n = nt.nodes.new(tipo)
    for k, v in kw.items():
        setattr(n, k, v)
    return n


def _cor_saida(nt, nome):
    """Devolve um socket de cor: lisa, manchada (vaca) ou em dois tons (grama)."""
    c = E.cores
    if nome in ('vaca', 'grama') and E.tipo != 'lowpoly':
        a, b = c[nome], c[nome + '2']
        tc = _no(nt, 'ShaderNodeTexCoord')
        nz = _no(nt, 'ShaderNodeTexNoise')
        nz.inputs['Scale'].default_value = 1.55 if nome == 'vaca' else .38
        nz.inputs['Detail'].default_value = 0 if nome == 'vaca' else 1.5
        nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
        rp = _no(nt, 'ShaderNodeValToRGB')
        rp.color_ramp.interpolation = 'CONSTANT' if E.tipo in ('toon', 'pixel') or nome == 'vaca' else 'EASE'
        rp.color_ramp.elements[0].color = rgb(a)
        rp.color_ramp.elements[1].color = rgb(b)
        rp.color_ramp.elements[1].position = .53
        rp.color_ramp.elements[0].position = 0 if rp.color_ramp.interpolation == 'CONSTANT' else .42
        nt.links.new(nz.outputs[0], rp.inputs[0])
        return rp.outputs[0]
    n = _no(nt, 'ShaderNodeRGB')
    n.outputs[0].default_value = rgb(c[nome])
    return n.outputs[0]


def mat(nome):
    if nome in E.mats:
        return E.mats[nome]
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    m.cycles.emission_sampling = 'NONE'
    m.diffuse_color = rgb(E.cores[nome])
    nt = m.node_tree
    nt.nodes.clear()
    out = _no(nt, 'ShaderNodeOutputMaterial')
    cor = _cor_saida(nt, nome)
    agua = nome == 'agua'
    metal = nome in ('metal', 'ouro')
    if E.tipo in ('toon', 'pixel'):
        # luz chapada: tom de sombra (emissao) + tom de luz com borda dura
        som = _no(nt, 'ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY')
        som.inputs[0].default_value = 1
        som.inputs[7].default_value = rgb(E.cores['_sombra'])
        nt.links.new(cor, som.inputs[6])
        em = _no(nt, 'ShaderNodeEmission')
        nt.links.new(som.outputs[2], em.inputs[0])
        tn = _no(nt, 'ShaderNodeBsdfToon')
        tn.inputs['Size'].default_value = .86
        tn.inputs['Smooth'].default_value = .02 if E.tipo == 'toon' else .25
        nt.links.new(cor, tn.inputs[0])
        ad = _no(nt, 'ShaderNodeAddShader')
        nt.links.new(em.outputs[0], ad.inputs[0])
        nt.links.new(tn.outputs[0], ad.inputs[1])
        nt.links.new(ad.outputs[0], out.inputs[0])
    else:
        b = _no(nt, 'ShaderNodeBsdfPrincipled')
        nt.links.new(b.outputs[0], out.inputs[0])
        if E.tipo == 'lowpoly':
            at = _no(nt, 'ShaderNodeAttribute', attribute_name='tom')
            mx = _no(nt, 'ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY')
            mx.inputs[0].default_value = 1
            nt.links.new(cor, mx.inputs[6])
            nt.links.new(at.outputs['Color'], mx.inputs[7])
            cor = mx.outputs[2]
            b.inputs['Roughness'].default_value = .12 if agua else .85
            b.inputs['Specular IOR Level'].default_value = .5 if agua or metal else .15
        elif E.tipo == 'massinha':
            b.inputs['Roughness'].default_value = .12 if agua else (.3 if metal or nome == 'olho' else .5)
            b.inputs['Coat Weight'].default_value = .6 if agua else .12
            b.inputs['Coat Roughness'].default_value = .25
            b.inputs['Subsurface Weight'].default_value = 0 if agua or nome == 'olho' else .12
            b.inputs['Subsurface Scale'].default_value = .08
            if not agua and nome != 'olho':       # marcas de dedo
                tc = _no(nt, 'ShaderNodeTexCoord')
                nz = _no(nt, 'ShaderNodeTexNoise')
                nz.inputs['Scale'].default_value = 7
                nz.inputs['Detail'].default_value = 3
                bp = _no(nt, 'ShaderNodeBump')
                bp.inputs['Strength'].default_value = .28
                bp.inputs['Distance'].default_value = .05
                nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
                nt.links.new(nz.outputs[0], bp.inputs['Height'])
                nt.links.new(bp.outputs[0], b.inputs['Normal'])
        nt.links.new(cor, b.inputs['Base Color'])
        if metal:
            b.inputs['Metallic'].default_value = .5
    E.mats[nome] = m
    return m


def mat_contorno():
    """Casco invertido (normais para dentro): so aparece em volta da peca, e so para a camera."""
    if '_contorno' in E.mats:
        return E.mats['_contorno']
    m = bpy.data.materials.new('contorno')
    m.use_nodes = True
    m.cycles.emission_sampling = 'NONE'
    nt = m.node_tree
    nt.nodes.clear()
    out = _no(nt, 'ShaderNodeOutputMaterial')
    geo = _no(nt, 'ShaderNodeNewGeometry')
    lp = _no(nt, 'ShaderNodeLightPath')
    frente = _no(nt, 'ShaderNodeMath', operation='SUBTRACT')
    frente.inputs[0].default_value = 1
    nt.links.new(geo.outputs['Backfacing'], frente.inputs[1])
    mul = _no(nt, 'ShaderNodeMath', operation='MULTIPLY')
    nt.links.new(frente.outputs[0], mul.inputs[0])
    nt.links.new(lp.outputs['Is Camera Ray'], mul.inputs[1])
    tr = _no(nt, 'ShaderNodeBsdfTransparent')
    em = _no(nt, 'ShaderNodeEmission')
    em.inputs[0].default_value = rgb(E.cores['_linha'])
    mx = _no(nt, 'ShaderNodeMixShader')
    nt.links.new(mul.outputs[0], mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])
    E.mats['_contorno'] = m
    return m


# ------------------------------------------------------------------ colecoes
def asset(nome, fn, *a, **k):
    """Modela na origem, numa colecao propria, para ser instanciada na cena."""
    global COL
    raiz = bpy.data.collections.get('ASSETS')
    if not raiz:
        raiz = bpy.data.collections.new('ASSETS')
        bpy.context.scene.collection.children.link(raiz)
    COL = bpy.data.collections.new(nome)
    raiz.children.link(COL)
    fn(*a, **k)
    c, COL = COL, bpy.context.scene.collection
    return c


def por(col, x, y, z=0, giro=0, esc=1):
    e = bpy.data.objects.new(col.name, None)
    e.instance_type = 'COLLECTION'
    e.instance_collection = col
    e.location = (x, y, z)
    e.rotation_euler = (0, 0, R(giro))
    e.scale = (esc,) * 3 if not isinstance(esc, tuple) else esc
    e.empty_display_size = .2
    bpy.context.scene.collection.objects.link(e)
    return e


# ------------------------------------------------------------------ malhas
class G:
    """Acumula primitivas numa malha so, de uma cor."""
    def __init__(s, cor, nome=None):
        s.cor, s.nome, s.bm = cor, nome or cor, bmesh.new()

    def _m(s, vs, m):
        bmesh.ops.transform(s.bm, matrix=m, verts=vs)
        return s

    def caixa(s, dim, pos, rot=(0, 0, 0), topo=(1, 1), M=None):
        vs = bmesh.ops.create_cube(s.bm, size=1)['verts']
        for v in vs:
            if v.co.z > 0:
                v.co.x *= topo[0]; v.co.y *= topo[1]
        return s._m(vs, (M or Matrix()) @ Matrix.LocRotScale(V(pos), Euler([R(a) for a in rot]), V(dim)))

    def cone(s, r1, r2, h, pos, rot=(0, 0, 0), segs=None, M=None):
        vs = bmesh.ops.create_cone(s.bm, cap_ends=True, segments=segs or E.segs,
                                   radius1=r1, radius2=max(r2, .001), depth=h)['verts']
        for v in vs:
            v.co.z += h / 2
        return s._m(vs, (M or Matrix()) @ Matrix.LocRotScale(V(pos), Euler([R(a) for a in rot]), V((1, 1, 1))))

    def bola(s, r, pos, esc=(1, 1, 1), rot=(0, 0, 0), quad=1.0, sub=None, M=None, irr=None):
        if E.liso:
            n = max(10, E.segs)
            vs = bmesh.ops.create_uvsphere(s.bm, u_segments=n, v_segments=n * 2 // 3, radius=1)['verts']
        else:
            vs = bmesh.ops.create_icosphere(s.bm, subdivisions=sub or 2, radius=1)['verts']
        irr = E.irregular if irr is None else irr
        for v in vs:
            if quad != 1:
                v.co = V([math.copysign(abs(c) ** quad, c) for c in v.co])
            if irr:
                v.co *= 1 + RNG.uniform(-irr, irr)
        return s._m(vs, (M or Matrix()) @ Matrix.LocRotScale(V(pos), Euler([R(a) for a in rot]), V(esc) * r))

    def membro(s, p1, p2, r1, r2=None, segs=None, M=None):
        """Cilindro entre dois pontos, com pontas redondas nos estilos lisos."""
        p1, p2 = V(p1), V(p2)
        r2 = r1 if r2 is None else r2
        d = p2 - p1
        q = V((0, 0, 1)).rotation_difference(d)
        m = (M or Matrix()) @ Matrix.LocRotScale(p1, q, V((1, 1, 1)))
        L = d.length
        n = segs or E.segs
        if E.liso:
            perf = [(0, -r1)] + [(r1 * math.sin(a), -r1 * math.cos(a)) for a in (R(30), R(60), R(90))]
            perf += [(r2 * math.cos(a), L + r2 * math.sin(a)) for a in (0, R(30), R(60))] + [(0, L + r2)]
        else:
            perf = [(0, -r1 * .3), (r1, 0), (r2, L), (0, L + r2 * .3)]
        return s.torno(perf, segs=n, M=m)

    def torno(s, perfil, pos=(0, 0, 0), esc=(1, 1, 1), segs=None, gomos=0, amp=0, M=None):
        n = segs or E.segs
        aneis, novos = [], []
        for r, z in perfil:
            if r <= 1e-5:
                v = s.bm.verts.new((0, 0, z)); novos.append(v); aneis.append([v]); continue
            an = []
            for i in range(n):
                t = 2 * math.pi * i / n
                rr = r * (1 - amp * (1 - abs(math.cos(gomos * t / 2)))) if gomos else r
                an.append(s.bm.verts.new((rr * math.cos(t), rr * math.sin(t), z)))
            novos += an; aneis.append(an)
        for a, b in zip(aneis, aneis[1:]):
            for i in range(n):
                j = (i + 1) % n
                if len(a) == 1 and len(b) == 1: continue
                if len(a) == 1: s.bm.faces.new((a[0], b[j], b[i]))
                elif len(b) == 1: s.bm.faces.new((a[i], a[j], b[0]))
                else: s.bm.faces.new((a[i], a[j], b[j], b[i]))
        for a, inv in ((aneis[0], True), (aneis[-1], False)):
            if len(a) > 2: s.bm.faces.new(a[::-1] if inv else a)
        return s._m(novos, (M or Matrix()) @ Matrix.LocRotScale(V(pos), None, V(esc)))

    def folha(s, base, az, comp, larg, sobe, cai, n=5, dobra=.25, M=None):
        """Tira curva com vinco no meio."""
        base, az = V(base), R(az)
        d, lado = V((math.cos(az), math.sin(az), 0)), V((-math.sin(az), math.cos(az), 0))
        lin = []
        for i in range(n + 1):
            t = i / n
            p = base + d * comp * t + V((0, 0, sobe * t - cai * t * t))
            w = larg * math.sin(math.pi * (.18 + .82 * t)) if t < 1 else 0
            if w < 1e-4:
                lin.append([s.bm.verts.new(p)])
            else:
                lin.append([s.bm.verts.new(p - lado * w + V((0, 0, w * dobra))), s.bm.verts.new(p),
                            s.bm.verts.new(p + lado * w + V((0, 0, w * dobra)))])
        for a, b in zip(lin, lin[1:]):
            if len(b) == 1:
                s.bm.faces.new((a[0], a[1], b[0])); s.bm.faces.new((a[1], a[2], b[0]))
            else:
                s.bm.faces.new((a[0], a[1], b[1], b[0])); s.bm.faces.new((a[1], a[2], b[2], b[1]))
        if M: s._m([v for l in lin for v in l], M)
        s.fina = True
        return s

    def mancha(s, pts, z=0, alt=.05):
        """Poligono organico extrudado (caminho, lago, canteiro)."""
        c = curva(pts)
        a = [s.bm.verts.new((p.x, p.y, z)) for p in c]
        b = [s.bm.verts.new((p.x, p.y, z + alt)) for p in c]
        s.bm.faces.new(b)
        for i in range(len(a)):
            j = (i + 1) % len(a)
            s.bm.faces.new((a[i], a[j], b[j], b[i]))
        return s

    def fim(s, bevel=None, contorno=True, fundir=0, espessura=None, sub=0, facetado=False):
        me = bpy.data.meshes.new(s.nome)
        bm = s.bm
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces) if not getattr(s, 'fina', False) else None
        if E.tipo == 'lowpoly':
            cam = bm.loops.layers.color.new('tom')
            vaca = s.cor == 'vaca'
            for f in bm.faces:
                k = 1 + RNG.uniform(-.1, .1)
                for l in f.loops: l[cam] = (k, k, k, 1)
                if vaca and noise.noise(f.calc_center_median() * 1.9 + V((3.1, 0, 7))) > .04:
                    f.material_index = 1
        bm.to_mesh(me); bm.free()
        ob = bpy.data.objects.new(s.nome, me)
        me.materials.append(mat(s.cor))
        if E.tipo == 'lowpoly' and s.cor == 'vaca': me.materials.append(mat('vaca2'))
        COL.objects.link(ob)
        liso = E.liso and not facetado
        for p in me.polygons: p.use_smooth = liso
        if liso: me.set_sharp_from_angle(angle=R(42 if E.tipo != 'massinha' else 70))
        fina = getattr(s, 'fina', False)
        if fina and E.tipo != 'lowpoly':
            md = ob.modifiers.new('espessura', 'SOLIDIFY')
            md.thickness = espessura or (.035 if E.tipo == 'massinha' else .012); md.offset = 0
        if fundir and E.tipo == 'massinha':
            md = ob.modifiers.new('fundir', 'REMESH'); md.mode = 'VOXEL'; md.voxel_size = fundir
            md.use_smooth_shade = True
            md = ob.modifiers.new('alisar', 'SMOOTH'); md.iterations = 6
        bv = E.bevel if bevel is None else bevel
        if bv and not fina and not fundir:
            md = ob.modifiers.new('chanfro', 'BEVEL'); md.width = bv; md.segments = E.bevseg
            md.limit_method = 'ANGLE'; md.angle_limit = R(40); md.harden_normals = False
        if sub or (fina and E.tipo == 'massinha'):
            md = ob.modifiers.new('subdiv', 'SUBSURF'); md.levels = md.render_levels = sub or 1
        if E.contorno and contorno:
            me.materials.append(mat_contorno())
            md = ob.modifiers.new('contorno', 'SOLIDIFY')
            md.thickness = E.contorno * (contorno if contorno is not True else 1)
            md.use_flip_normals = True      # a casca de fora recebe o material de contorno
            md.offset = 1; md.use_rim = False; md.material_offset = 1
            md.use_even_offset = False
        return ob


def curva(pts, passos=6):
    """Catmull-Rom fechada."""
    if E.tipo == 'lowpoly': passos = 2
    P = [V((p[0], p[1], 0)) for p in pts]
    n, out = len(P), []
    for i in range(n):
        a, b, c, d = P[i - 1], P[i], P[(i + 1) % n], P[(i + 2) % n]
        for k in range(passos):
            t = k / passos
            out.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out
