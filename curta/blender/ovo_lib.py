"""Biblioteca de cena do curta "O ovo preto" para Blender 4.2 (Cycles).
Tudo é construído em coordenadas do Three.js (Y para cima) dentro de um vazio-raiz
girado 90° em X, para reaproveitar as posições de film.html sem conversão.
"""
import bpy, bmesh, math, random, os
import numpy as np
from mathutils import Vector, Euler, Quaternion, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, 'fonts')
PI = math.pi
OLK = 1.5   # multiplicador global da espessura do traço

# ------------------------------------------------------------------ cena
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    root = bpy.data.objects.new('W', None); s.collection.objects.link(root)
    root.rotation_euler = (PI / 2, 0, 0)
    return root

def srgb(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c]

# ------------------------------------------------------------------ materiais
_mats = {}
def mat(hexc, kind='plastic', emit=0.0, ehex=None, key=None):
    k = key or (hexc, kind, emit, ehex)
    if k in _mats: return _mats[k]
    m = bpy.data.materials.new(f'{kind}_{hexc}')
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    col = srgb(hexc) + [1]
    b.inputs['Base Color'].default_value = col
    rough = {'plastic': .42, 'cloth': .78, 'skin': .5, 'hair': .5, 'glossy': .18, 'metal': .3, 'stone': .85, 'paint': .6, 'fur': .7}.get(kind, .5)
    b.inputs['Roughness'].default_value = rough
    if kind == 'skin':
        b.inputs['Subsurface Weight'].default_value = .35
        b.inputs['Subsurface Radius'].default_value = (1.0, .42, .25)
        b.inputs['Subsurface Scale'].default_value = .06
    if kind in ('cloth', 'fur'):
        b.inputs['Sheen Weight'].default_value = .6 if kind == 'fur' else .35
        b.inputs['Sheen Roughness'].default_value = .4
    if kind == 'metal':
        b.inputs['Metallic'].default_value = .85
    if kind == 'glass':
        b.inputs['Transmission Weight'].default_value = 1
        b.inputs['Roughness'].default_value = .04
        b.inputs['IOR'].default_value = 1.3
    if kind == 'hair':
        b.inputs['Coat Weight'].default_value = .25
    if emit:
        b.inputs['Emission Color'].default_value = srgb(ehex or hexc) + [1]
        b.inputs['Emission Strength'].default_value = emit
    _mats[k] = m
    return m

def emission_mat(hexc, strength=1.0):
    k = ('emi', hexc, strength)
    if k in _mats: return _mats[k]
    m = bpy.data.materials.new(f'emi_{hexc}'); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    o = nt.nodes.new('ShaderNodeOutputMaterial'); e = nt.nodes.new('ShaderNodeEmission')
    e.inputs['Color'].default_value = srgb(hexc) + [1]; e.inputs['Strength'].default_value = strength
    nt.links.new(e.outputs[0], o.inputs[0]); _mats[k] = m; return m

def outline_mat():
    if 'OL' in _mats: return _mats['OL']
    m = bpy.data.materials.new('outline'); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    o = nt.nodes.new('ShaderNodeOutputMaterial')
    g = nt.nodes.new('ShaderNodeNewGeometry')
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (.004, .004, .006, 1); e.inputs['Strength'].default_value = 1
    t = nt.nodes.new('ShaderNodeBsdfTransparent')
    mx = nt.nodes.new('ShaderNodeMixShader')
    lp = nt.nodes.new('ShaderNodeLightPath')
    inv = nt.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1
    nt.links.new(g.outputs['Backfacing'], inv.inputs[1])
    mm = nt.nodes.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'
    nt.links.new(inv.outputs[0], mm.inputs[0]); nt.links.new(lp.outputs['Is Camera Ray'], mm.inputs[1])
    nt.links.new(mm.outputs[0], mx.inputs[0]); nt.links.new(t.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], o.inputs[0])
    _mats['OL'] = m; return m

# ------------------------------------------------------------------ malhas
_mesh = {}
RX = Matrix.Rotation(-PI / 2, 4, 'X')   # malhas do bmesh vêm em Z-up; giramos para Y-up

def _finish(bm, name, closed=True, smooth=True):
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    if closed:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    if smooth: me.shade_smooth()
    return me

def grid(name, nu, nv, f, wrap_u=True, closed=True, uv=False):
    if name in _mesh: return _mesh[name]
    bm = bmesh.new(); cols = nu if wrap_u else nu + 1
    vs = [[bm.verts.new(f(i / nu, j / nv)) for i in range(cols)] for j in range(nv + 1)]
    uvl = bm.loops.layers.uv.new() if uv else None
    for j in range(nv):
        for i in range(nu):
            i2 = (i + 1) % cols if wrap_u else i + 1
            q = [vs[j][i], vs[j][i2], vs[j + 1][i2], vs[j + 1][i]]
            if len(set(q)) < 3: continue
            try: fc = bm.faces.new(q)
            except ValueError: continue
            if uv:
                for lp, (uu, vv) in zip(fc.loops, [(i / nu, j / nv), ((i + 1) / nu, j / nv), ((i + 1) / nu, (j + 1) / nv), (i / nu, (j + 1) / nv)]):
                    lp[uvl].uv = (uu, 1 - vv)
    if not closed:
        # aponta normais para fora (forma convexa centrada na origem)
        s = sum(fc.normal.dot(fc.calc_center_median()) for fc in bm.faces)
        if s < 0:
            for fc in bm.faces: fc.normal_flip()
    me = _finish(bm, name, closed)
    _mesh[name] = me; return me

def sphere(r=1, nu=40, nv=24, th0=0, th1=PI, ph0=-PI, ph1=PI, uv=False):
    full = th0 == 0 and th1 == PI and ph1 - ph0 >= 2 * PI - 1e-6
    def f(u, v):
        ph = ph0 + (ph1 - ph0) * u; th = th0 + (th1 - th0) * v
        return (r * math.sin(th) * math.sin(ph), r * math.cos(th), r * math.sin(th) * math.cos(ph))
    return grid(f'sph{r:.4f}_{nu}_{nv}_{th0:.3f}_{th1:.3f}_{ph0:.3f}_{ph1:.3f}_{uv}', nu, nv, f, wrap_u=full, closed=full, uv=uv)

def capsule(r, h, nu=24, nv=16):
    nv += nv % 2; NV = nv + 1
    def f(u, v):
        j = round(v * NV); ph = -PI + 2 * PI * u
        if j <= nv // 2: th = j * PI / nv; off = h / 2
        else: th = (j - 1) * PI / nv; off = -h / 2
        return (r * math.sin(th) * math.sin(ph), r * math.cos(th) + off, r * math.sin(th) * math.cos(ph))
    return grid(f'cap{r:.3f}_{h:.3f}_{nu}_{nv}', nu, NV, f, wrap_u=True)

def torus(R, r, nu=40, nv=14, arc=2 * PI):
    full = arc >= 2 * PI - 1e-6
    def f(u, v):
        a = arc * u; b = 2 * PI * v
        return ((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b))
    name = f'tor{R:.3f}_{r:.3f}_{arc:.3f}'
    if name in _mesh: return _mesh[name]
    bm = bmesh.new(); cols = nu if full else nu + 1
    vs = [[bm.verts.new(f(i / nu, j / nv)) for i in range(cols)] for j in range(nv)]
    for j in range(nv):
        for i in range(nu):
            i2 = (i + 1) % cols
            bm.faces.new([vs[j][i], vs[(j + 1) % nv][i], vs[(j + 1) % nv][i2], vs[j][i2]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = _finish(bm, name, closed=False); _mesh[name] = me; return me

def cone(r1, r2, h, seg=24, smooth=True):
    name = f'cone{r1:.3f}_{r2:.3f}_{h:.3f}_{seg}_{smooth}'
    if name in _mesh: return _mesh[name]
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r1, radius2=r2, depth=h)
    bmesh.ops.transform(bm, matrix=RX, verts=bm.verts)
    me = _finish(bm, name, smooth=smooth)
    if smooth:  # tampas planas: separa normais por ângulo
        me.set_sharp_from_angle(angle=math.radians(50))
    _mesh[name] = me; return me

def rbox(w, h, d, r, m=4):
    name = f'rbox{w:.3f}_{h:.3f}_{d:.3f}_{r:.3f}'
    if name in _mesh: return _mesh[name]
    hx, hy, hz = w / 2, h / 2, d / 2
    def axis(H):
        rr = min(r, H * .999)
        a = [-H + rr * (1 - math.cos(k / m * PI / 2)) for k in range(m + 1)]
        mid = [] if H - rr < 1e-4 else [0.0]
        return a + mid + [-p for p in reversed(a)]
    X, Y, Z = axis(hx), axis(hy), axis(hz)
    bm = bmesh.new(); cache = {}
    def V(p):
        k = tuple(round(c, 6) for c in p)
        if k not in cache: cache[k] = bm.verts.new(p)
        return cache[k]
    def face(us, vs, mk):
        for j in range(len(vs) - 1):
            for i in range(len(us) - 1):
                q = [V(mk(us[i], vs[j])), V(mk(us[i + 1], vs[j])), V(mk(us[i + 1], vs[j + 1])), V(mk(us[i], vs[j + 1]))]
                try: bm.faces.new(q)
                except ValueError: pass
    face(Y, Z, lambda a, b: (hx, a, b)); face(Y, Z, lambda a, b: (-hx, a, b))
    face(X, Z, lambda a, b: (a, hy, b)); face(X, Z, lambda a, b: (a, -hy, b))
    face(X, Y, lambda a, b: (a, b, hz)); face(X, Y, lambda a, b: (a, b, -hz))
    ix, iy, iz = hx - r, hy - r, hz - r
    cl = lambda a, mm: max(-mm, min(mm, a))
    for v in bm.verts:
        p = v.co; c = Vector((cl(p.x, max(ix, 0)), cl(p.y, max(iy, 0)), cl(p.z, max(iz, 0))))
        o = p - c
        if o.length > 1e-9: v.co = c + o.normalized() * min(r, hx, hy, hz)
    me = _finish(bm, name); _mesh[name] = me; return me

# ------------------------------------------------------------------ objetos
def empty(name, parent, loc=(0, 0, 0), rot=(0, 0, 0), scale=1):
    o = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(o)
    o.parent = parent; o.location = loc; o.rotation_mode = 'ZYX'; o.rotation_euler = rot
    o.scale = (scale,) * 3 if isinstance(scale, (int, float)) else scale
    return o

def P(mesh, material, parent, loc=(0, 0, 0), rot=(0, 0, 0), scale=1, ol=.012, name='p', shadow=True):
    o = bpy.data.objects.new(name, mesh); bpy.context.scene.collection.objects.link(o)
    o.parent = parent; o.location = loc; o.rotation_mode = 'ZYX'; o.rotation_euler = rot
    o.scale = (scale,) * 3 if isinstance(scale, (int, float)) else scale
    o.data.materials.clear() if False else None
    o.material_slots  # noqa
    if len(o.data.materials) == 0:
        o.data.materials.append(material); o.data.materials.append(outline_mat())
    else:
        # malha compartilhada: material por objeto
        pass
    o.material_slots[0].link = 'OBJECT'; o.material_slots[0].material = material
    if ol:
        sc = o.scale; avg = (abs(sc[0]) + abs(sc[1]) + abs(sc[2])) / 3
        md = o.modifiers.new('ol', 'SOLIDIFY'); md.thickness = ol * OLK / max(avg, 1e-3); md.offset = 1
        md.use_flip_normals = True; md.material_offset = 1; md.use_rim = False
    o.visible_shadow = shadow
    return o

def text(s, font, size, parent, loc, rot=(0, 0, 0), color='#ffd23f', extrude=.01, emit=0, align='CENTER'):
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = s
    cu.font = bpy.data.fonts.load(os.path.join(FONTS, font), check_existing=True)
    cu.size = size; cu.extrude = extrude; cu.align_x = align; cu.align_y = 'CENTER'
    o = bpy.data.objects.new('txt', cu); bpy.context.scene.collection.objects.link(o)
    o.parent = parent; o.location = loc; o.rotation_mode = 'ZYX'
    # texto do Blender nasce no plano XY (Z-up); em coords Three já está "de frente" (normal +Z)
    o.rotation_euler = rot
    o.data.materials.append(mat(color, 'plastic', emit) if emit else mat(color, 'paint'))
    return o

def look_quat(dir_vec):
    return Vector((0, 1, 0)).rotation_difference(Vector(dir_vec).normalized())

HSV = Vector((1, .97, .94))
def onS(r, ax, ay):
    return Vector((math.sin(ax) * math.cos(ay) * r, math.sin(ay) * r, math.cos(ax) * math.cos(ay) * r))
def surf(ax, ay, r=.5):
    v = onS(r, ax, ay); return Vector((v.x * HSV.x, v.y * HSV.y, v.z * HSV.z))

# ------------------------------------------------------------------ rosto (textura)
FACE_PH = (-1.3, 1.3); FACE_TH = (.7, 2.45)
def face_texture(name, mouth='sorriso', bandaid=False, freckles=False, blush=True, W=1024, H=690):
    """Textura equiretangular: u = azimute (0.5 = frente), v = latitude."""
    u = (np.arange(W) + .5) / W; v = (np.arange(H) + .5) / H
    U, V = np.meshgrid(u, v)          # V: 0 = fundo da imagem (pixels do Blender começam embaixo)
    yaw = FACE_PH[0] + (FACE_PH[1] - FACE_PH[0]) * U
    pitch = PI / 2 - (FACE_TH[0] + (FACE_TH[1] - FACE_TH[0]) * (1 - V))
    X = yaw * np.cos(pitch); Y = pitch
    img = np.zeros((H, W, 4), np.float32)
    def paint(mask, rgb, a=1.0):
        m = mask.astype(np.float32) * a
        for c in range(3): img[..., c] = img[..., c] * (1 - m) + rgb[c] * m
        img[..., 3] = np.maximum(img[..., 3], m)
    def ell(cx, cy, rx, ry, rot=0):
        dx, dy = X - cx, Y - cy
        if rot: dx, dy = dx * math.cos(rot) + dy * math.sin(rot), -dx * math.sin(rot) + dy * math.cos(rot)
        return (dx / rx) ** 2 + (dy / ry) ** 2
    ink = srgb('#16161d'); lw = .02
    if blush:
        for s in (-1, 1):
            paint(ell(s * .45, -.14, .13, .065) < 1, srgb('#ff7a90'), .38)
            for k in (-1, 0, 1):   # tracinhos de rubor
                cx = s * .45 + k * .05
                d = np.abs((X - cx) * .8 + (Y + .14) * .45)
                paint((d < .007) & (ell(cx, -.14, .03, .05) < 1), srgb('#e0486a'), .55)
    if freckles:
        for s in (-1, 1):
            for (fx, fy) in [(.36, -.08), (.42, -.12), (.33, -.14), (.47, -.07), (.4, -.03)]:
                paint(ell(s * fx, fy, .012, .012) < 1, srgb('#a8643a'), .7)
    if bandaid:
        e1 = None
        dx, dy = X - .5, Y + .22; rr = -.35
        qx, qy = dx * math.cos(rr) + dy * math.sin(rr), -dx * math.sin(rr) + dy * math.cos(rr)
        box = (np.abs(qx) < .15) & (np.abs(qy) < .052)
        edge = (np.abs(qx) < .15 + lw * .7) & (np.abs(qy) < .052 + lw * .7) & ~box
        paint(edge, ink); paint(box, srgb('#f3c48e')); paint((np.abs(qx) < .05) & (np.abs(qy) < .036), srgb('#dfa36c'))
        for px in (-.1, .1):
            for py in (-.02, .02):
                paint(ell(.44 + px * math.cos(-rr) - py * math.sin(-rr) * 0, -.1 + py, .006, .006) < 1, srgb('#c88a58'))
    my = -.42
    def fill_outline(inside_d, fill_rgb, inner=None):
        paint(inside_d < 1.0 + 0, fill_rgb)
    if mouth in ('sorriso', 'grande'):
        big = mouth == 'grande'
        rx = .2 if not big else .23; ry = .23 if not big else .27; top = my + .07
        ytop = top - .025 * (X / rx) ** 2
        inside = (ell(0, top, rx, ry) < 1) & (Y < ytop)
        outer = (ell(0, top, rx + lw, ry + lw) < 1) & (Y < ytop + lw)
        paint(outer, ink); paint(inside, srgb('#6e1230'))
        paint(inside & (Y > ytop - .05), [1, 1, 1])
        paint(inside & (ell(0, top - ry * .85, rx * .55, ry * .35) < 1), srgb('#ff7c8f'))
    elif mouth in ('o', 'grito'):
        rx, ry = (.075, .1) if mouth == 'o' else (.12, .16)
        paint(ell(0, my, rx + lw, ry + lw) < 1, ink); paint(ell(0, my, rx, ry) < 1, srgb('#6e1230'))
        paint(ell(0, my - ry * .55, rx * .65, ry * .35) < 1, srgb('#ff7c8f'))
        if mouth == 'grito': paint((ell(0, my, rx, ry) < 1) & (Y > my + ry * .62), [1, 1, 1])
    elif mouth == 'dentes':
        box = (np.abs(X) < .12) & (np.abs(Y - my) < .05)
        paint((np.abs(X) < .12 + lw) & (np.abs(Y - my) < .05 + lw), ink); paint(box, [1, 1, 1])
        for xx in (-.06, 0, .06): paint(box & (np.abs(X - xx) < .006), ink)
        paint(box & (np.abs(Y - my) < .006), ink)
    else:
        if mouth == 'reta': yc = my + .02 * (X / .08) ** 2 * 0 + 0.0; curve = lambda x: my + .01 * (x / .08) ** 2
        elif mouth == 'triste': curve = lambda x: my - .04 + .05 * (1 - (x / .09) ** 2)
        else: curve = lambda x: my + .03 * (x / .1) + .02 * (x / .1) ** 2   # convencido
        xs = .1 if mouth != 'reta' else .08
        paint((np.abs(Y - curve(X)) < lw * .7) & (np.abs(X) < xs), ink)
    im = bpy.data.images.new(name, W, H, alpha=True, float_buffer=True)
    im.colorspace_settings.name = 'Non-Color'
    im.pixels.foreach_set(img.ravel())
    im.update()
    return im

def decal_mat(img):
    m = bpy.data.materials.new('decal_' + img.name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = img; t.interpolation = 'Cubic'
    nt.links.new(t.outputs['Color'], b.inputs['Base Color']); nt.links.new(t.outputs['Alpha'], b.inputs['Alpha'])
    b.inputs['Roughness'].default_value = .5
    return m

# ------------------------------------------------------------------ personagens
CHARS = {
 'zeca': dict(skin='#f2c29b', hair='#1d1d2b', hs='espetado', top='#ff3b3b', topDark='#c8243f', ts='moletom', pants='#3557c9', shoe='#ff3b3b', eye='#6b3f1f', bandaid=True, badge=True),
 'prefeito': dict(skin='#e9b48b', hair='#a3a3b2', hs='calvo', top='#34344a', topDark='#23233a', ts='terno', pants='#26263a', shoe='#16161d', eye='#3b2a1a', mayor=True),
}
EXPR = {
 'feliz': dict(lid=(.05, .05), bR=(0, 0), bY=(.045, .045), look=(0, 0), iris=1, m='sorriso'),
 'neutro': dict(lid=(.2, .2), bR=(0, 0), bY=(0, 0), look=(0, 0), iris=1, m='reta'),
 'susto': dict(lid=(-.14, -.14), bR=(0, 0), bY=(.1, .1), look=(0, .15), iris=.68, m='grito'),
 'espanto': dict(lid=(-.12, -.12), bR=(.18, -.18), bY=(.09, .09), look=(0, 0), iris=.78, m='o'),
 'maravilha': dict(lid=(-.1, -.1), bR=(.22, -.22), bY=(.1, .1), look=(0, .1), iris=1.08, m='o'),
 'convencido': dict(lid=(.42, .3), bR=(0, .28), bY=(-.025, .06), look=(.6, 0), iris=1, m='convencido'),
 'euforia': dict(lid=(.0, .0), bR=(.15, -.15), bY=(.08, .08), look=(0, .2), iris=1.05, m='grande'),
 'bravo': dict(lid=(.38, .38), bR=(-.5, .5), bY=(-.025, -.025), look=(0, 0), iris=.9, m='dentes'),
}
def pose_params(name):
    p = dict(hipY=.92, torX=0, torZ=0, hX=0, hY=0, hZ=0, s0x=0, s0z=-.13, s1x=0, s1z=.13, e0x=-.25, e0z=0, e1x=-.25, e1z=0, l0x=0, l0z=0, l1x=0, l1z=0)
    if name == 'oferece': p.update(hX=.18, s1x=-1.25, s1z=-.05, e1x=-.45, s0x=.15, s0z=-.25, e0x=-.6, torX=.04)
    if name == 'recua': p.update(torX=-.16, hX=-.08, s0x=-.65, s0z=-.45, s1x=-.65, s1z=.45, e0x=-1.35, e1x=-1.35, l0x=.12, l1x=-.08)
    if name == 'comemora': p.update(hipY=1.02, s0z=-2.65, s1z=2.55, e0x=-.15, e1x=-.15, hX=-.15, l0x=.35, l1x=-.15, l0z=-.1, l1z=.1)
    if name == 'maos': p.update(s0x=-2.2, s0z=-.6, e0x=-1.9, e0z=.3, s1x=-2.2, s1z=.6, e1x=-1.9, e1z=-.3, torX=-.08, hX=-.05)
    if name == 'peito': p.update(s0x=-.9, s0z=-.15, e0x=-1.55, e0z=.6, s1x=-.5, s1z=.3, e1x=-.4, hZ=.05)
    if name == 'parado': p.update(hZ=.04, s0z=-.16, s1z=.16)
    if name == 'aponta': p.update(s1x=-1.5, s1z=.1, e1x=-.1, hX=.05)
    return p

def make_char(root, cfg, name='c', pose='parado', expr='neutro', loc=(0, 0, 0), roty=0, scale=1, detail=1.0, look=None):
    c = dict(CHARS[cfg]) if isinstance(cfg, str) else dict(cfg)
    E = EXPR[expr]; pp = pose_params(pose)
    seg = lambda n: max(10, int(n * detail))
    g = empty(name, root, loc, (0, roty, 0), scale)
    skin = mat(c['skin'], 'skin'); top = mat(c['top'], 'cloth'); topD = mat(c.get('topDark', c['top']), 'cloth')
    pants = mat(c['pants'], 'cloth'); hair = mat(c['hair'], 'hair')
    white = mat('#f7f4ee', 'plastic')
    hips = empty('hips', g, (0, pp['hipY'], 0))
    P(rbox(.6, .28, .42, .13), pants, hips, ol=.016)
    for i, s in enumerate((-1, 1)):
        L = empty('leg', hips, (s * .16, -.04, 0), (pp[f'l{i}x'], 0, pp[f'l{i}z']))
        P(capsule(.12, .5, seg(20), seg(12)), pants, L, (0, -.36, 0), ol=.014)
        sh = empty('shoe', L, (0, -.78, .03))
        P(rbox(.29, .08, .47, .035), mat('#16161d' if c.get('mayor') else '#f7f4ee'), sh, (0, -.06, .03), ol=.012)
        P(rbox(.26, .18, .4, .085), mat(c['shoe'], 'plastic'), sh, (0, .04, 0), ol=.012)
        if not c.get('mayor'):
            P(rbox(.15, .1, .12, .05), white, sh, (0, 0, .18), ol=.008)
    torso = empty('torso', hips, (0, .1, 0), (pp['torX'], 0, pp['torZ']))
    P(rbox(.78, .72, .52, .21), top, torso, (0, .36, 0), ol=.018)
    ts = c.get('ts', 'camiseta')
    if ts == 'moletom':
        P(rbox(.46, .17, .07, .05), topD, torso, (0, .16, .245), ol=.01)
        P(rbox(.64, .2, .3, .1), topD, torso, (0, .67, -.16), ol=.012)
        for x in (-.09, .09): P(capsule(.018, .14, 8, 6), white, torso, (x, .52, .262), ol=.006)
        P(rbox(.8, .1, .54, .05), topD, torso, (0, .04, 0), ol=.01)
    elif ts == 'terno':
        P(rbox(.22, .6, .04, .02), white, torso, (0, .42, .262), ol=0)
        P(rbox(.08, .4, .05, .02), mat('#ff3b3b', 'cloth'), torso, (0, .42, .275), ol=.005)
        for s in (-1, 1): P(rbox(.14, .42, .04, .02), mat('#4a4a66', 'cloth'), torso, (s * .14, .5, .27), (0, 0, s * .35), ol=.005)
        P(rbox(.12, .95, .05, .02), mat('#ffc93c', 'metal'), torso, (0, .36, .285), (0, 0, .68), ol=.006)
        P(rbox(.8, .1, .54, .05), topD, torso, (0, .04, 0), ol=.01)
    elif ts == 'guarda':
        P(rbox(.8, .09, .54, .04), mat('#16161d', 'plastic'), torso, (0, .1, 0), ol=.006)
        P(rbox(.1, .08, .02, .02), mat('#ffd23f', 'metal'), torso, (0, .1, .27), ol=.004)
        P(cone(.06, .06, .02, 16), mat('#ffd23f', 'metal'), torso, (.17, .5, .262), (PI / 2, 0, 0), ol=.004)
        for x in (-.2, .2): P(rbox(.14, .12, .04, .02), topD, torso, (x, .45, .255), ol=.004)
    elif ts == 'listrada':
        for y in (.18, .34, .5): P(rbox(.8, .06, .54, .03), topD, torso, (0, y, 0), ol=0)
    elif ts == 'jaqueta':
        P(rbox(.04, .62, .04, .015), mat('#5a4a1a'), torso, (0, .38, .262), ol=0)
        P(rbox(.5, .16, .42, .08), topD, torso, (0, .72, -.02), ol=.01)
    else:
        P(torus(.15, .04, 20, 8), topD, torso, (0, .73, 0), (PI / 2, 0, 0), ol=.006)
    if c.get('badge'):
        P(rbox(.26, .2, .03, .04), mat('#16161d'), torso, (.17, .47, .262), ol=.005)
        P(rbox(.22, .16, .02, .03), mat('#ffd23f', 'plastic'), torso, (.17, .47, .27), ol=0)
        P(rbox(.2, .14, .02, .025), mat('#16161d'), torso, (.17, .47, .275), ol=0)
        text('16', 'Bangers.ttf', .13, torso, (.17, .465, .29), color='#ffffff', extrude=.004)
    hands = []
    for i, s in enumerate((-1, 1)):
        Sh = empty('sh', torso, (s * .47, .6, 0), (pp[f's{i}x'], 0, pp[f's{i}z']))
        P(capsule(.105, .2, seg(18), seg(10)), top, Sh, (0, -.2, 0), ol=.014)
        El = empty('el', Sh, (0, -.37, 0), (pp[f'e{i}x'], 0, pp[f'e{i}z']))
        P(capsule(.1, .2, seg(18), seg(10)), top, El, (0, -.17, 0), ol=.014)
        P(torus(.095, .036, 20, 8), mat('#f7f4ee' if c.get('mayor') else c.get('topDark', c['top']), 'cloth'), El, (0, -.33, 0), (PI / 2, 0, 0), ol=.006)
        Hd = empty('hand', El, (0, -.46, 0))
        P(sphere(.12, seg(20), seg(14)), skin, Hd, scale=(.95, 1, .74), ol=.01)
        P(capsule(.04, .07, 10, 6), skin, Hd, (-s * .1, .02, .035), (0, 0, -s * .9), ol=.006)
        for x in (-.052, 0, .052): P(capsule(.036, .06, 10, 6), skin, Hd, (x, -.11, .01), ol=.006)
        hands.append(Hd)
    P(cone(.1, .11, .16, 16), skin, torso, (0, .77, 0), ol=.01)
    head = empty('head', torso, (0, 1.22, 0), (pp['hX'], pp['hY'], pp['hZ']))
    sk = P(sphere(.5, seg(56), seg(36)), skin, head, scale=tuple(HSV), ol=.02)
    for s in (-1, 1): P(sphere(.1, 14, 10), skin, head, (s * .48, -.04, -.02), scale=(.45, 1, .8), ol=.008)
    P(sphere(.055, 14, 10), skin, head, (0, -.07, .468), scale=(1, .85, .9), ol=.007)
    im = face_texture(f'face_{name}', E['m'], c.get('bandaid', False), c.get('freckles', False), W=1024 if detail >= 1 else 512, H=690 if detail >= 1 else 345)
    P(sphere(.503, seg(64), seg(40), th0=FACE_TH[0], th1=FACE_TH[1], ph0=FACE_PH[0], ph1=FACE_PH[1], uv=True), decal_mat(im), head, scale=tuple(HSV), ol=0, shadow=False)
    lk = look or E['look']
    brow = '#b8431a' if c['hair'] == '#e2652a' else ('#6d6d7c' if c.get('mayor') else c['hair'])
    for i, s in enumerate((-1, 1)):
        ax, ay = s * .22, .06
        eg = empty('eye', head, tuple(surf(ax, ay, .43)), (-ay, ax, 0)); eg.rotation_mode = 'ZXY'; eg.rotation_euler = (-ay, ax, 0)
        P(sphere(.15, 32, 20), mat('#ffffff', 'glossy'), eg, scale=(.82, 1.1, .62), ol=.01)
        ir = empty('iris', eg, (lk[0] * .032, lk[1] * .032, .084), scale=E['iris'])
        P(sphere(.078, 24, 16), mat(c['eye'], 'glossy'), ir, scale=(1, 1.1, .3), ol=0)
        P(sphere(.042, 16, 12), mat('#0e0e14', 'glossy'), ir, (0, 0, .014), scale=(1, 1.1, .3), ol=0)
        P(sphere(.024, 12, 8), emission_mat('#ffffff', 1.2), ir, (.028, .036, .016), ol=0, shadow=False)
        P(sphere(.012, 10, 6), emission_mat('#ffffff', 1.2), ir, (-.024, -.03, .014), ol=0, shadow=False)
        lid = E['lid'][i]
        lidp = empty('lid', eg, (0, 0, 0), (-PI / 2 + max(-.2, lid) * PI * .97, 0, 0))
        if lid > -.05:
            P(sphere(.156, 32, 12, th0=0, th1=PI / 2), skin, lidp, scale=(.86, 1.15, .84), ol=.009)
        bx = s * .25
        bg = empty('brow', head, tuple(surf(bx, .42 + E['bY'][i] * 1.0, .505)), (0, 0, 0)); bg.rotation_mode = 'ZXY'; bg.rotation_euler = (-.42, bx, E['bR'][i])
        P(rbox(.17, .06, .07, .028), mat(brow, 'hair'), bg, ol=.008)
    hs = c.get('hs', 'curto')
    if hs == 'espetado':
        P(sphere(.52, 40, 20, th1=1.2), hair, head, rot=(-.3, 0, 0), scale=tuple(HSV), ol=.016)
        for sp in [(0, 1.25, .17, .52), (.55, 1.0, .16, .48), (-.55, 1.0, .16, .48), (1.05, .75, .14, .42), (-1.05, .75, .14, .42), (1.75, .9, .15, .46), (-1.75, .9, .15, .46), (2.5, .75, .15, .44), (-2.5, .75, .15, .44), (3.14, .5, .16, .46), (3.14, 1.0, .16, .46), (1.45, .35, .12, .32), (-1.45, .35, .12, .32), (-.3, .8, .1, .26, .5), (.3, .8, .1, .26, .5)]:
            ax, ay, r, h = sp[:4]
            d = onS(1, ax, sp[4] if len(sp) > 4 else ay).normalized()
            o = P(cone(r, 0, h, 12, smooth=False), hair, head, ol=.012)
            o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = look_quat(d)
            o.location = surf(ax, ay, .43) + d * h * .42; o.visible_shadow = False
    elif hs in ('rabo', 'coque'):
        P(sphere(.525, 40, 20, th1=1.42), hair, head, rot=(-.28, 0, 0), scale=tuple(HSV), ol=.016)
        P(sphere(.3, 20, 14), hair, head, (.08, .38, .27), (-.3, 0, -.3), scale=(1.3, .36, .55), ol=.01)
        if hs == 'rabo':
            P(torus(.1, .045, 18, 8), mat(c.get('acc', '#ff3b3b'), 'plastic'), head, (0, .42, -.38), (1.0, 0, 0), ol=.006)
            P(capsule(.14, .42, 16, 10), hair, head, (0, .28, -.72), (.75, 0, 0), ol=.012)
        else:
            P(sphere(.2, 20, 14), hair, head, (0, .55, -.12), ol=.012)
            P(torus(.12, .04, 18, 8), mat(c.get('acc', '#ff3b3b'), 'plastic'), head, (0, .43, -.1), (.3, 0, 0), ol=.006)
    elif hs == 'afro':
        P(sphere(.52, 32, 18, th1=1.4), hair, head, rot=(-.3, 0, 0), scale=tuple(HSV), ol=.014)
        for ay in (.35, .75, 1.12, 1.45):
            n = 3 if ay > 1.4 else 7 if ay > 1 else 10
            for i in range(n):
                ax = i / n * 2 * PI + ay
                if math.cos(ax) > .55 and ay < .9: continue
                p = surf(ax, ay, .52 + (i % 2) * .04)
                P(sphere(.2 + ((i * 7) % 3) * .025, 16, 12), hair, head, tuple(p), ol=.012)
    elif hs == 'calvo':
        P(sphere(.525, 32, 14, th0=1.05, th1=1.8, ph0=.95, ph1=2 * PI - .95), hair, head, scale=tuple(HSV), ol=.012)
        for s in (-1, 1): P(sphere(.1, 16, 10), mat('#c9c9d4', 'hair'), head, (s * .08, -.125, .45), (0, 0, s * .35), scale=(1.35, .48, .6), ol=.008)
        hat = empty('hat', head, (0, .4, -.02), (-.08, 0, 0))
        P(cone(.62, .62, .05, 40), mat('#16161d', 'cloth'), hat, ol=.012)
        P(cone(.4, .38, .62, 36), mat('#16161d', 'cloth'), hat, (0, .33, 0), ol=.014)
        P(cone(.405, .405, .1, 36), mat('#ff3b3b', 'cloth'), hat, (0, .1, 0), ol=0)
    elif hs == 'quepe':
        P(sphere(.515, 32, 16, th1=1.35), hair, head, rot=(-.25, 0, 0), scale=tuple(HSV), ol=.012)
        cap = empty('cap', head, (0, .38, .02), (-.12, 0, 0))
        P(cone(.43, .4, .26, 32), mat('#1e2a6b', 'cloth'), cap, (0, .1, 0), ol=.012)
        P(cone(.44, .44, .06, 32), mat('#16161d', 'plastic'), cap, (0, -.02, 0), ol=.008)
        P(rbox(.5, .04, .28, .02), mat('#16161d', 'plastic'), cap, (0, -.04, .36), (.15, 0, 0), ol=.008)
        P(cone(.065, .065, .02, 16), mat('#ffd23f', 'metal'), cap, (0, .12, .43), (PI / 2 - .12, 0, 0), ol=.004)
    elif hs == 'bone':
        P(sphere(.515, 32, 16, th1=1.35), hair, head, rot=(-.25, 0, 0), scale=tuple(HSV), ol=.012)
        P(sphere(.53, 32, 14, th1=1.15), mat(c.get('acc', '#2e6bff'), 'cloth'), head, rot=(-.15, 0, 0), scale=tuple(HSV), ol=.012)
        P(rbox(.5, .04, .36, .02), mat(c.get('acc', '#2e6bff'), 'cloth'), head, (0, .36, .5), (.25, 0, 0), ol=.008)
    else:  # curto
        P(sphere(.522, 36, 18, th1=1.3), hair, head, rot=(-.32, 0, 0), scale=tuple(HSV), ol=.014)
        for (ax, ay) in [(-.25, .95), (.05, 1.0), (.32, .92)]:
            d = onS(1, ax, .55)
            o = P(sphere(.13, 14, 10), hair, head, tuple(surf(ax, ay, .48)), scale=(1, .55, .9), ol=.008)
    if c.get('glasses'):
        for s in (-1, 1):
            p = surf(s * .22, .07, .6)
            P(torus(.135, .026, 28, 8), mat('#16161d', 'plastic'), head, tuple(p), (0, s * .2, 0), ol=0)
            P(rbox(.03, .03, .46, .012), mat('#16161d', 'plastic'), head, (s * .47, .08, .18), ol=0)
        P(cone(.018, .018, .13, 8), mat('#16161d', 'plastic'), head, (0, .1, .6), (0, 0, PI / 2), ol=0)
    return dict(g=g, head=head, torso=torso, hands=hands)

# ------------------------------------------------------------------ pets
def pet_eyes(par, pts, r, iris='#16161d', pupil=.5, glow=0, iris_emit=None):
    for (x, y, z) in pts:
        e = empty('pe', par, (x, y, z))
        P(sphere(r, 28, 18), mat('#ffffff', 'glossy'), e, scale=(1, 1.12, .72), ol=.008)
        i = empty('pi', e, (0, -r * .05, r * .5))
        P(sphere(r * .66, 24, 16), mat(iris, 'glossy', glow, iris_emit) if glow else mat(iris, 'glossy'), i, scale=(1, 1.12, .5), ol=0)
        P(sphere(r * .66 * pupil, 16, 12), mat('#0e0e14', 'glossy'), i, (0, 0, r * .16), scale=(1, 1.12, .5), ol=0)
        P(sphere(r * .24, 12, 8), emission_mat('#ffffff', 1.3), i, (r * .25, r * .3, r * .3), ol=0, shadow=False)
        P(sphere(r * .11, 10, 6), emission_mat('#ffffff', 1.3), i, (-r * .22, -r * .25, r * .3), ol=0, shadow=False)

def dragon(root, loc, rot=(0, 0, 0), scale=1, glow=1.2):
    g = empty('dragon', root, loc, rot, scale)
    gold = mat('#ffc93c', 'plastic', glow * .35, '#ff9a1f'); dk = mat('#ff8a1f', 'plastic'); cr = mat('#fff1b0', 'plastic')
    P(capsule(.2, .12, 24, 14), gold, g, (0, .3, 0), scale=(1.05, 1, .95), ol=.012)
    P(sphere(.15, 20, 14), cr, g, (0, .29, .12), scale=(1, 1.25, .55), ol=.006)
    for k in range(3): P(rbox(.16 - k * .02, .02, .03, .01), mat('#f0d27a'), g, (0, .22 + k * .075, .2), ol=0)
    for s in (-1, 1):
        P(capsule(.06, .06, 12, 8), gold, g, (s * .12, .08, .08), ol=.008)
        for t in (-1, 0, 1): P(sphere(.018, 8, 6), cr, g, (s * .12 + t * .025, .03, .15), ol=.003)
        P(capsule(.04, .08, 10, 6), gold, g, (s * .16, .33, .15), (-1.1, 0, s * .3), ol=.006)
        w = empty('wing', g, (s * .14, .45, -.13), (0, s * -.35, s * .5))
        P(rbox(.32, .025, .2, .01), dk, w, (s * .17, .05, 0), (0, 0, s * .3), ol=.008)
        for k in range(3): P(cone(.012, .004, .2, 6), mat('#c86410'), w, (s * (.08 + k * .09), .06 + k * .02, -.06 + k * .03), (0, 0, -s * (1.0 - k * .2)), ol=0)
    t1 = P(capsule(.07, .22, 12, 8), gold, g, (0, .12, -.25), (1.15, 0, 0), ol=.008)
    P(cone(.08, 0, .16, 4, smooth=False), dk, g, (0, .06, -.46), (1.95, 0, 0), ol=.006)
    hd = empty('dhead', g, (0, .7, .04), (.12, 0, 0))
    P(sphere(.25, 36, 24), gold, hd, scale=(1.05, .95, .95), ol=.014)
    P(rbox(.26, .13, .17, .065), gold, hd, (0, -.08, .2), ol=.01)
    for s in (-1, 1):
        P(sphere(.015, 8, 6), mat('#7a3a00'), hd, (s * .05, -.04, .29), ol=0)
        h = P(cone(.045, .005, .2, 12), cr, hd, (s * .12, .2, -.05), (-.5, 0, -s * .3), ol=.006)
        P(sphere(.05, 12, 8), mat('#ff9fb0'), hd, (s * .17, -.05, .14), scale=(1, .6, .4), ol=0)
    P(rbox(.16, .035, .08, .015), mat('#8a1f2a'), hd, (0, -.14, .23), (.2, 0, 0), ol=.004)
    for i in range(3): P(cone(.04, 0, .1, 6), dk, g, (0, .62 - i * .14, -.18 + i * .02), (-.8, 0, 0), ol=.004)
    pet_eyes(hd, [(-.1, .04, .18), (.1, .04, .18)], .075, '#ff5b2e', .5)
    return g

def breu(root, loc, rot=(0, 0, 0), scale=1):
    g = empty('breu', root, loc, rot, scale)
    body = mat('#2a2638', 'fur'); hrn = mat('#4b3a6b', 'plastic')
    P(sphere(.21, 40, 28), body, g, (0, .21, 0), scale=(1.05, 1, .95), ol=.012)
    # tufos de "pelo"
    for i, (ax, ay) in enumerate([(0, 1.25), (.5, 1.1), (-.5, 1.1), (.25, 1.4), (-.25, 1.4), (PI, .9), (2.4, 1.0), (-2.4, 1.0)]):
        d = onS(1, ax, ay * .85).normalized(); pos = Vector((0, .21, 0)) + Vector((d.x * .2, d.y * .19, d.z * .18))
        o = P(sphere(.06, 14, 10), body, g, tuple(pos), scale=(1, 1.5, 1), ol=.004)
        o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = look_quat(d)
    for s in (-1, 1):
        P(cone(.04, 0, .13, 12), hrn, g, (s * .11, .41, -.01), (0, 0, -s * .38), ol=.006)
        P(sphere(.06, 12, 8), body, g, (s * .09, .03, .07), scale=(1, .6, 1.2), ol=.006)
        P(sphere(.04, 12, 8), mat('#ff5fa0'), g, (s * .14, .17, .17), scale=(1, .6, .4), ol=0)
    tl = empty('tail', g, (0, .13, -.18), (-1.1, 0, .3))
    P(capsule(.035, .2, 10, 6), body, tl, (0, .12, 0), ol=.005)
    P(sphere(.06, 12, 8), mat('#c9a7ff', 'plastic', 2.0, '#b37bff'), tl, (0, .27, 0), scale=(1, .6, 1), ol=.006)
    pet_eyes(g, [(-.085, .26, .165), (.085, .26, .165)], .09, '#7a45f0', .42, glow=.55, iris_emit='#9a62ff')
    P(sphere(.035, 12, 8), mat('#6e1230'), g, (0, .13, .2), scale=(1.3, .7, .4), ol=0)
    return g

# ------------------------------------------------------------------ props
RAR = {'comum': ('#b9bccb', '#8f93a6'), 'raro': ('#2e6bff', '#9fd0ff'), 'epico': ('#9b4dff', '#e0c6ff'), 'lendario': ('#ffc93c', '#fff1b0'), 'preto': ('#1f1d29', '#5b3a80')}
def egg(root, loc, rar='lendario', cracked=False, top_off=(0, 0, 0), top_rot=(0, 0, 0), scale=1):
    g = empty('egg', root, loc, (0, 0, 0), scale)
    c0, c1 = RAR[rar]
    m0 = mat(c0, 'glossy', .9 if rar == 'lendario' else 0, '#ffb300') if rar == 'lendario' else mat(c0, 'glossy')
    m1 = mat(c1, 'glossy', .6 if rar == 'lendario' else 0, '#fff1b0') if rar == 'lendario' else mat(c1, 'glossy')
    if rar == 'preto': m0 = mat(c0, 'glossy'); m1 = mat(c1, 'plastic', .8, '#7a4bc0')
    bot = empty('bot', g)
    P(sphere(.32, 40, 14, th0=PI / 2, th1=PI), m0, bot, scale=(1, 1.15, 1), ol=.012)
    top = empty('top', g, top_off, top_rot)
    P(sphere(.32, 40, 14, th0=0, th1=PI / 2), m0, top, scale=(1, 1.45, 1), ol=.012)
    if cracked:
        for i in range(16):
            a = i / 16 * 2 * PI
            P(cone(.036, 0, .075, 4, smooth=False), m0, bot, (math.sin(a) * .305, .025, math.cos(a) * .305), (0, a, 0), ol=.004)
    for (an, el) in [(.4, .6), (2.2, .3), (4.1, .7), (5.3, .2), (1.3, -.4), (3.4, -.5), (0, -.2), (2.9, .9)]:
        par = top if el > 0 else bot
        sy = 1.45 if el > 0 else 1.15
        p = Vector((math.sin(an) * math.cos(el) * .32, math.sin(el) * .32 * sy, math.cos(an) * math.cos(el) * .32))
        o = P(sphere(.06, 14, 10), m1, par, tuple(p * 1.005), scale=(1, 1, .3), ol=0)
        o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(p.normalized())
    return g

def plaza(root, sky='dia', crowd=None, detail=1.0):
    rnd = random.Random(7)
    # chão de pedras: material procedural
    gm = bpy.data.materials.new('chao'); gm.use_nodes = True
    nt = gm.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .85
    tc = nt.nodes.new('ShaderNodeTexCoord'); vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 2.6
    vo.feature = 'F1'
    vo2 = nt.nodes.new('ShaderNodeTexVoronoi'); vo2.feature = 'DISTANCE_TO_EDGE'; vo2.inputs['Scale'].default_value = 2.6
    nt.links.new(tc.outputs['Object'], vo.inputs['Vector']); nt.links.new(tc.outputs['Object'], vo2.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = srgb('#d9cdb0') + [1]; ramp.color_ramp.elements[1].color = srgb('#f1e8d4') + [1]
    nt.links.new(vo.outputs['Color'], ramp.inputs['Fac'])
    edge = nt.nodes.new('ShaderNodeMapRange'); edge.inputs['From Min'].default_value = 0; edge.inputs['From Max'].default_value = .06
    nt.links.new(vo2.outputs['Distance'], edge.inputs['Value'])
    mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'
    nt.links.new(edge.outputs['Result'], mix.inputs['Factor']); mix.inputs['A'].default_value = srgb('#b3a588') + [1]
    nt.links.new(ramp.outputs['Color'], mix.inputs['B']); nt.links.new(mix.outputs['Result'], b.inputs['Base Color'])
    bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = .35
    nt.links.new(edge.outputs['Result'], bump.inputs['Height']); nt.links.new(bump.outputs['Normal'], b.inputs['Normal'])
    P(cone(15, 15, .4, 96), gm, root, (0, -.2, 0), ol=.016)
    P(cone(4.4, 4.4, .02, 80), mat('#efe3c8', 'stone'), root, (0, .005, 1.2), ol=0)
    for r in (4.5, 7.5, 10.5): P(torus(r, .06, 120, 6), mat('#c9b88f', 'stone'), root, (0, .005, 0), (PI / 2, 0, 0), ol=0)
    P(cone(60, 60, .2, 64), mat('#7ea36a', 'stone'), root, (0, -.34, 0), ol=0)
    # prédios
    BC = [('#ff7a59', '#c8433f'), ('#ffd23f', '#d9822b'), ('#3fb0ff', '#2a6fc7'), ('#1f9aa8', '#13707c'), ('#ff9fb0', '#d96a84'), ('#f7f4ee', '#b9bccb'), ('#a8d5c2', '#4f9a80')]
    glass = mat('#9fe3ff', 'glossy', .25 if sky == 'tensao' else 0, '#ffcf6b')
    for i in range(16):
        a = i / 16 * 2 * PI + .1; rad = 17.5 + (i % 3)
        col, trim = BC[i % len(BC)]; w = 3.2 + (i % 2) * 1.4; h = 4.5 + ((i * 5) % 4) * 1.5; d = 2.6
        bg = empty('bld', root, (math.sin(a) * rad, 0, math.cos(a) * rad), (0, a + PI, 0))
        P(rbox(w, h, d, .1), mat(col, 'paint'), bg, (0, h / 2, 0), ol=.025)
        P(rbox(w + .2, .25, d + .2, .08), mat(trim, 'paint'), bg, (0, h, 0), ol=.02)
        P(rbox(w + .05, .9, d + .05, .05), mat(trim, 'paint'), bg, (0, .45, 0), ol=.015)
        cols = max(2, round(w / .85))
        y = 1.6
        while y < h - .6:
            for k in range(cols):
                wx = (k - (cols - 1) / 2) * (w / cols)
                P(rbox(.58, .74, .1, .04), mat('#fff7e6', 'paint'), bg, (wx, y, d / 2), ol=.01)
                P(rbox(.44, .58, .08, .03), glass, bg, (wx, y, d / 2 + .03), ol=0)
                if (k + int(y)) % 3 == 0:
                    P(rbox(.62, .12, .22, .04), mat('#8a5233'), bg, (wx, y - .44, d / 2 + .1), ol=.006)
                    for f in (-.18, 0, .18): P(sphere(.08, 10, 8), mat(['#ff3b3b', '#ffd23f', '#ff9fb0'][(k + int(f * 10)) % 3]), bg, (wx + f, y - .34, d / 2 + .12), ol=.004)
            y += 1.1
        # toldo listrado na loja térrea
        for s in range(6):
            P(rbox(w / 6, .06, .9, .02), mat(['#ffffff', trim][s % 2], 'cloth'), bg, (-w / 2 + w / 12 + s * w / 6, 1.05, d / 2 + .4), (-.35, 0, 0), ol=.006)
    # árvores
    for (x, z) in [(-9, -6), (9, -6), (-11.5, 2), (11.5, 2), (-7, 11), (7, 11), (-12.5, 8), (12.5, 8)]:
        t = empty('tree', root, (x, 0, z), (0, 0, 0), 1.35)
        P(cone(.38, .42, .42, 20), mat('#d3c9b1', 'stone'), t, (0, .21, 0), ol=.014)
        P(cone(.09, .12, .9, 10), mat('#8a4b2a', 'paint'), t, (0, .8, 0), ol=.01)
        for (a, b_, c, r) in [(0, 1.45, 0, .5), (.32, 1.22, .15, .36), (-.3, 1.28, -.1, .38), (.05, 1.7, -.1, .3)]:
            P(sphere(r, 24, 16), mat('#3ecf6e', 'paint'), t, (a, b_, c), ol=.016)
        for k in range(5):
            aa = k * 1.3; P(sphere(.06, 10, 8), mat('#ff9fb0'), t, (math.sin(aa) * .38, 1.25 + (k % 3) * .2, math.cos(aa) * .38), ol=.004)
    # postes
    for (x, z, ry) in [(-6, -2, 0), (6, -2, PI), (-7, 6, 0), (7, 6, PI)]:
        lp = empty('lamp', root, (x, 0, z), (0, ry, 0))
        P(rbox(.34, .18, .34, .05), mat('#2d3047', 'metal'), lp, (0, .09, 0), ol=.01)
        P(cone(.05, .065, 3.1, 12), mat('#2d3047', 'metal'), lp, (0, 1.6, 0), ol=.01)
        P(torus(.32, .045, 16, 8, arc=PI / 2), mat('#2d3047', 'metal'), lp, (-.32, 3.15, 0), ol=.008)
        P(cone(.2, .05, .2, 16), mat('#2d3047', 'metal'), lp, (-.64, 3.38, 0), (PI, 0, 0), ol=.008)
        P(sphere(.11, 14, 10), mat('#fff3d0', 'plastic', 3 if sky == 'tensao' else 0, '#ffcf6b'), lp, (-.64, 3.22, 0), ol=0)
    # barraquinhas
    for (x, z, ry, cA, label) in [(-9.5, 4.5, PI / 2 - .5, '#ff3b3b', 'PIPOCA'), (9.5, 4.5, -PI / 2 + .5, '#2e6bff', 'SORVETE'), (-8.5, -3.2, PI / 2 + .3, '#3ecf6e', 'SUCO'), (8.5, -3.2, -PI / 2 - .3, '#9b4dff', 'BALAS')]:
        st = empty('stall', root, (x, 0, z), (0, ry, 0))
        P(rbox(1.8, .9, .8, .06), mat('#f7f4ee', 'paint'), st, (0, .45, 0), ol=.012)
        P(rbox(1.84, .12, .84, .04), mat(cA, 'paint'), st, (0, .92, 0), ol=.01)
        for sx in (-.85, .85):
            for sz in (-.35, .35): P(cone(.03, .03, 1.2, 8), mat('#8a5233'), st, (sx, 1.5, sz), ol=.006)
        for s in range(6):
            P(rbox(.34, .06, 1.2, .02), mat(['#ffffff', cA][s % 2], 'cloth'), st, (-.85 + .17 + s * .34, 2.15, .1), (-.2, 0, 0), ol=.006)
        P(rbox(1.4, .3, .04, .04), mat('#16161d'), st, (0, .58, .42), ol=.006)
        text(label, 'Bangers.ttf', .24, st, (0, .56, .445), color=cA, extrude=.005)
    # balões
    for k in range(9):
        a = rnd.uniform(-1.0, 1.0) + (PI if k % 2 else 0); rr = rnd.uniform(9.5, 12)
        bx, bz = math.sin(a) * rr, math.cos(a) * rr + 1; by = rnd.uniform(3.3, 4.6)
        col = ['#ff3b3b', '#ffd23f', '#2e6bff', '#ff9fb0', '#3ecf6e', '#9b4dff'][k % 6]
        P(sphere(.36, 28, 20), mat(col, 'glossy'), root, (bx, by, bz), scale=(1, 1.18, 1), ol=.012)
        P(cone(.006, .006, by - .4, 4), mat('#ffffff'), root, (bx, (by - .4) / 2, bz), ol=0)
    # varais de bandeirinhas cruzando a praça
    def bunting_line(a, b_, n, sag):
        A, B = Vector(a), Vector(b_)
        K = 24
        for k in range(K):
            u0, u1 = k / K, (k + 1) / K
            p0 = A.lerp(B, u0); p0.y -= sag * 4 * u0 * (1 - u0); p1 = A.lerp(B, u1); p1.y -= sag * 4 * u1 * (1 - u1)
            seg_ = P(cone(.012, .012, (p1 - p0).length, 6), mat('#f7f4ee', 'cloth'), root, tuple((p0 + p1) / 2), ol=0, shadow=False)
            seg_.rotation_mode = 'QUATERNION'; seg_.rotation_quaternion = look_quat(p1 - p0)
        for i in range(n):
            u = (i + .5) / n; p = A.lerp(B, u); p.y -= sag * 4 * u * (1 - u)
            col = ['#ff3b3b', '#ffd23f', '#2e6bff', '#ffffff', '#3ecf6e'][i % 5]
            d = (B - A).normalized()
            o = P(cone(.11, 0, .22, 3, smooth=False), mat(col, 'cloth'), root, tuple(p - Vector((0, .11, 0))), ol=.004, shadow=True)
            o.rotation_mode = 'ZYX'; o.rotation_euler = (PI, math.atan2(d.x, d.z) + PI / 2, 0); o.scale = (1, 1, .12)
    for (a, b_) in [((-13, 7.4, -7), (13, 7.4, 7)), ((-13, 7.2, 7), (13, 7.2, -7)), ((-15, 6.6, 3), (15, 6.6, 3.5))]:
        bunting_line(a, b_, 60, 1.0)
    # palco
    stage_red = mat('#e0323c', 'paint'); gold = mat('#ffc93c', 'metal')
    P(rbox(5.6, .6, 3.4, .1), stage_red, root, (0, .3, 1.2), ol=.02)
    for (w_, d_, x_, z_) in ((5.75, .14, 0, 2.95), (5.75, .14, 0, -.55), (.14, 3.55, 2.85, 1.2), (.14, 3.55, -2.85, 1.2)):
        P(rbox(w_, .12, d_, .05), gold, root, (x_, .6, z_), ol=.01)
    for i in range(3): P(rbox(2, .2, .36, .05), mat('#e8e0cc', 'stone'), root, (0, .1 + i * .2, 3.95 - i * .36), ol=.01)
    for x in (-2.6, -1.3, 0, 1.3, 2.6): P(sphere(.07, 12, 8), mat('#fff3d0', 'plastic', 2.0, '#ffd23f'), root, (x, .42, 2.92), ol=0)
    P(cone(.42, .48, .32, 40), gold, root, (0, .76, .5), ol=.014)
    P(torus(.27, .09, 40, 14), mat('#ff3b3b', 'cloth'), root, (0, .95, .5), (PI / 2, 0, 0), ol=.01)
    # chocadeira
    ch = empty('choc', root, (0, 0, -3.2))
    P(cone(2.3, 2.0, 1.8, 64), mat('#ff3b3b', 'paint'), ch, (0, .9, 0), ol=.022)
    for y, r in ((1.5, 2.08), (.35, 2.25)): P(torus(r, .09, 80, 10), gold, ch, (0, y, 0), (PI / 2, 0, 0), ol=.01)
    P(cone(1.95, 1.95, .16, 64), mat('#c8243f', 'paint'), ch, (0, 1.86, 0), ol=.014)
    for i in range(20):
        a = i / 20 * 2 * PI
        P(sphere(.08, 12, 8), mat('#ffffff', 'plastic', 3.0, ['#ffd23f', '#ff3b3b'][i % 2]), ch, (math.sin(a) * 2.04, 1.15, math.cos(a) * 2.04), ol=0)
    P(sphere(1.85, 64, 24, th1=PI / 2), mat('#e8fbff', 'glass'), ch, (0, 1.9, 0), ol=.015, shadow=False)
    P(torus(1.86, .055, 80, 8), mat('#16161d', 'metal'), ch, (0, 1.92, 0), (PI / 2, 0, 0), ol=0)
    RL = ['comum'] * 4 + ['raro', 'comum', 'raro', 'comum', 'epico', 'comum', 'raro', 'comum', 'lendario', 'comum', 'raro', 'comum', 'epico', 'comum', 'comum', 'raro', 'comum', 'epico']
    for i, r in enumerate(RL):
        a = i * 2.4; rr = .35 + (i % 4) * .33
        P(sphere(.2, 20, 14), mat(RAR[r][0], 'glossy'), ch, (math.sin(a) * rr, 2.12 + (i % 4) * .2, math.cos(a) * rr), (0, 0, (i % 5 - 2) * .3), scale=(1, 1.3, 1), ol=.008)
    P(cone(.4, .5, .5, 24), gold, ch, (0, 3.85, 0), ol=.012)
    P(rbox(4.3, 1.1, .18, .08), mat('#16161d', 'paint'), ch, (0, 4.6, 0), ol=.016)
    text('CHOCADEIRA', 'Bangers.ttf', .78, ch, (.04, 4.55, .08), color='#ff3b3b', extrude=.01)
    text('CHOCADEIRA', 'Bangers.ttf', .78, ch, (0, 4.59, .11), color='#ffd23f', extrude=.012, emit=.4)
    for s in (-1, 1):
        gg = empty('gear', ch, (s * 2.27, 1.1, .2), (0, s * PI / 2, 0))
        P(cone(.5, .5, .14, 32), gold, gg, (0, 0, 0), (PI / 2, 0, 0), ol=.01)
        for i in range(10):
            a = i / 10 * 2 * PI
            P(rbox(.16, .16, .14, .03), gold, gg, (math.cos(a) * .56, math.sin(a) * .56, 0), (0, 0, a), ol=.006)
        P(cone(.14, .14, .2, 16), mat('#c8243f'), gg, (0, 0, 0), (PI / 2, 0, 0), ol=.006)
    P(rbox(1.0, .16, 1.7, .06), gold, ch, (0, 1.35, 2.6), (.32, 0, 0), ol=.012)
    for s in (-1, 1): P(rbox(.08, .24, 1.7, .03), mat('#c8243f'), ch, (s * .52, 1.47, 2.6), (.32, 0, 0), ol=.008)
    P(rbox(1.2, .9, .3, .12), mat('#16161d'), ch, (0, 1.45, 1.95), ol=.012)
    # canteiros
    for (x, z) in [(-3.6, -.6), (3.6, -.6), (-3.4, 3.4), (3.4, 3.4)]:
        P(rbox(1.0, .42, 1.0, .08), mat('#d3c9b1', 'stone'), root, (x, .21, z), ol=.012)
        for k in range(7):
            a = k * .9; P(sphere(.13 + (k % 2) * .04, 12, 10), mat(['#3ecf6e', '#ff3b3b', '#ffd23f', '#ff9fb0'][k % 4], 'paint'), root, (x + math.sin(a) * .3, .5 + (k % 3) * .05, z + math.cos(a) * .3), ol=.006)
    return ch

HAIRS = ['#1d1d2b', '#3b2412', '#e2652a', '#24120c', '#7a5a3a', '#16161d', '#d9a441']
SKINS = ['#f2c29b', '#c98b5e', '#8d5a3b', '#f7dcc4', '#e0a984', '#6b4430']
TOPS = [('#ffd23f', '#d99a1c'), ('#2e6bff', '#1f4fc0'), ('#3ecf6e', '#269950'), ('#ff9fb0', '#d96a84'), ('#9b4dff', '#6b2fc0'), ('#ff7a59', '#c8433f'), ('#f7f4ee', '#b9bccb'), ('#1f9aa8', '#13707c'), ('#a8d5c2', '#4f9a80')]
def random_cfg(rnd):
    t = rnd.choice(TOPS)
    return dict(skin=rnd.choice(SKINS), hair=rnd.choice(HAIRS), hs=rnd.choice(['curto', 'rabo', 'afro', 'coque', 'espetado', 'bone', 'curto']),
                top=t[0], topDark=t[1], ts=rnd.choice(['camiseta', 'listrada', 'moletom', 'jaqueta', 'camiseta']),
                pants=rnd.choice(['#3a3f5c', '#5a4a3a', '#2a2a40', '#6a6f8c', '#3557c9']), shoe=rnd.choice(['#ff3b3b', '#2e6bff', '#16161d', '#ffd23f', '#f7f4ee']),
                eye=rnd.choice(['#6b3f1f', '#3b2412', '#2f7a3b', '#2a5aa0']), freckles=rnd.random() < .3, glasses=rnd.random() < .15,
                acc=rnd.choice(['#ff3b3b', '#ffd23f', '#2e6bff', '#3ecf6e']))

def crowd(root, expr='espanto', pose='recua', detail=.6, rings=3, seed=11, skip=None):
    rnd = random.Random(seed); out = []
    for ring in range(rings):
        rad = 5.8 + ring * 1.25; n = 12 + ring * 3
        for i in range(n):
            a = -1.15 + i / (n - 1) * 2.3; x = math.sin(a) * rad; z = math.cos(a) * rad + 1.2
            if abs(x) < 1.7: continue
            if skip and skip(x, z): continue
            x += rnd.uniform(-.15, .15); z += rnd.uniform(-.15, .15)
            ry = math.atan2(-x, -(z - 1.2)) + rnd.uniform(-.2, .2)
            e = expr if rnd.random() < .8 else rnd.choice(['susto', 'espanto', 'maravilha'])
            ps = pose if rnd.random() < .6 else rnd.choice(['maos', 'peito', 'parado', 'recua'])
            out.append(make_char(root, random_cfg(rnd), f'cr{ring}_{i}', ps, e, (x, 0, z), ry, rnd.uniform(.9, 1.02), detail))
    return out

# ------------------------------------------------------------------ luz, câmera, render
def world(kind='dia'):
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True
    nt = w.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputWorld')
    lp = nt.nodes.new('ShaderNodeLightPath')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Window'], sep.inputs[0])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    top, bot = {'dia': ('#2f9cf5', '#c8eeff'), 'tensao': ('#c8203e', '#ffb347')}[kind]
    ramp.color_ramp.elements[0].color = srgb(bot) + [1]; ramp.color_ramp.elements[1].color = srgb(top) + [1]
    nt.links.new(sep.outputs['Y'], ramp.inputs['Fac'])
    # retícula de pontos no céu (gibi)
    mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (54 * 1080 / 1920, 54, 1)
    nt.links.new(tc.outputs['Window'], mp.inputs['Vector'])
    vor = nt.nodes.new('ShaderNodeTexVoronoi'); vor.voronoi_dimensions = '2D'; vor.inputs['Randomness'].default_value = 0
    nt.links.new(mp.outputs['Vector'], vor.inputs['Vector'])
    dot = nt.nodes.new('ShaderNodeMapRange'); dot.inputs['From Min'].default_value = .16; dot.inputs['From Max'].default_value = .2
    dot.inputs['To Min'].default_value = 1.18 if kind == 'dia' else .82; dot.inputs['To Max'].default_value = 1.0
    nt.links.new(vor.outputs['Distance'], dot.inputs['Value'])
    mul = nt.nodes.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 1
    nt.links.new(ramp.outputs['Color'], mul.inputs['A'])
    cmb = nt.nodes.new('ShaderNodeCombineXYZ'); [nt.links.new(dot.outputs['Result'], cmb.inputs[k]) for k in range(3)]
    nt.links.new(cmb.outputs[0], mul.inputs['B'])
    bg_cam = nt.nodes.new('ShaderNodeBackground'); nt.links.new(mul.outputs['Result'], bg_cam.inputs['Color']); bg_cam.inputs['Strength'].default_value = 1.0
    amb = nt.nodes.new('ShaderNodeBackground')
    amb.inputs['Color'].default_value = srgb({'dia': '#bfe3ff', 'tensao': '#ff9a7a'}[kind]) + [1]
    amb.inputs['Strength'].default_value = {'dia': .9, 'tensao': .55}[kind]
    mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); nt.links.new(amb.outputs[0], mx.inputs[1]); nt.links.new(bg_cam.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])

def track(o, target):
    c = o.constraints.new('TRACK_TO'); c.target = target; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'

def light(root, kind, loc, target, color='#ffffff', energy=3, size=1, angle=.05):
    ld = bpy.data.lights.new(kind, kind)
    ld.color = srgb(color); ld.energy = energy
    if kind == 'SUN': ld.angle = angle
    if kind == 'AREA': ld.size = size; ld.shape = 'DISK'
    if kind in ('POINT', 'SPOT'): ld.shadow_soft_size = size
    o = bpy.data.objects.new(kind, ld); bpy.context.scene.collection.objects.link(o); o.parent = root; o.location = loc
    if target is not None:
        t = empty('lt', root, target); track(o, t)
    return o

def camera(root, pos, target, fov=40, dof=None, fstop=2.8):
    cd = bpy.data.cameras.new('cam'); cd.sensor_fit = 'VERTICAL'; cd.angle_y = math.radians(fov)
    cd.clip_start = .05; cd.clip_end = 300
    o = bpy.data.objects.new('cam', cd); bpy.context.scene.collection.objects.link(o); o.parent = root; o.location = pos
    t = empty('ct', root, target); track(o, t)
    if dof is not None:
        cd.dof.use_dof = True; cd.dof.focus_distance = dof; cd.dof.aperture_fstop = fstop
    bpy.context.scene.camera = o
    return o

def render_settings(out, res=(1080, 1920), pct=100, samples=128, glare=.9, vignette=.35):
    s = bpy.context.scene
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'
    s.cycles.samples = samples; s.cycles.adaptive_threshold = .03; s.cycles.use_denoising = True; s.cycles.denoiser = 'OPENIMAGEDENOISE'
    s.cycles.max_bounces = 6; s.cycles.diffuse_bounces = 3; s.cycles.glossy_bounces = 3; s.cycles.transmission_bounces = 6; s.cycles.transparent_max_bounces = 24
    s.cycles.caustics_reflective = False; s.cycles.caustics_refractive = False; s.cycles.blur_glossy = 1.0
    s.render.resolution_x, s.render.resolution_y = res; s.render.resolution_percentage = pct
    s.render.film_transparent = False
    s.view_settings.view_transform = 'Khronos PBR Neutral'; s.view_settings.look = 'None'; s.view_settings.exposure = 0
    s.render.filepath = out; s.render.image_settings.file_format = 'PNG'
    s.use_nodes = True; nt = s.node_tree; nt.nodes.clear()
    rl = nt.nodes.new('CompositorNodeRLayers'); comp = nt.nodes.new('CompositorNodeComposite')
    gl = nt.nodes.new('CompositorNodeGlare'); gl.glare_type = 'FOG_GLOW'; gl.quality = 'HIGH'; gl.threshold = glare; gl.size = 8; gl.mix = -.55
    nt.links.new(rl.outputs['Image'], gl.inputs['Image'])
    # vinheta
    el = nt.nodes.new('CompositorNodeEllipseMask'); el.width = .95; el.height = .78
    bl = nt.nodes.new('CompositorNodeBlur'); bl.size_x = bl.size_y = 260; bl.filter_type = 'FAST_GAUSS'
    nt.links.new(el.outputs['Mask'], bl.inputs['Image'])
    mr = nt.nodes.new('CompositorNodeMapRange'); mr.inputs['To Min'].default_value = 1 - vignette; mr.inputs['To Max'].default_value = 1
    nt.links.new(bl.outputs['Image'], mr.inputs['Value'])
    mu = nt.nodes.new('CompositorNodeMixRGB'); mu.blend_type = 'MULTIPLY'
    nt.links.new(gl.outputs['Image'], mu.inputs[1]); nt.links.new(mr.outputs['Value'], mu.inputs[2])
    nt.links.new(mu.outputs['Image'], comp.inputs['Image'])

def world_pos(o):
    bpy.context.view_layer.update(); return o.matrix_world.translation.copy()

def to_three(v):
    """posição global do Blender -> coordenadas Three (dentro do W)."""
    return Vector((v.x, v.z, -v.y))
