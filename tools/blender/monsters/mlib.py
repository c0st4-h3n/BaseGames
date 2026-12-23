"""Biblioteca comum dos monstros (Véu de Cinzas).
Convenções: Blender Z para cima, frente = -Y, lado ESQUERDO da criatura = +X.
Rotações de pose são em graus, em eixos do MODELO (não do osso), relativas ao osso pai:
  +x = inclina para a frente/baixo (cabeça assente; braço pendurado vai para trás, -x ergue o braço para a frente)
  +z = gira para a esquerda da criatura; +y = tomba para a esquerda (topo vai para +X)
"""
import bpy, bmesh, math, random, os, sys, json, struct
import numpy as np
from mathutils import Vector, Matrix, Quaternion, noise
from mathutils.bvhtree import BVHTree

OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../game/assets/models'))
FPS = 30
V = Vector
def hexc(h):
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
def C(c): return hexc(c) if isinstance(c, str) else tuple(c)
def mix(a, b, t):
    a, b = C(a), C(b); t = max(0, min(1, t)); return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))
def ramp(u, *stops):
    """stops: (u, cor)..."""
    if u <= stops[0][0]: return C(stops[0][1])
    for (u0, c0), (u1, c1) in zip(stops, stops[1:]):
        if u <= u1: return mix(c0, c1, (u - u0) / (u1 - u0 + 1e-9))
    return C(stops[-1][1])
def lerp(a, b, t): return a + (b - a) * t
def clamp(x, a=0., b=1.): return max(a, min(b, x))
def sm(x): x = clamp(x); return x * x * (3 - 2 * x)

def catmull(pts, n):
    """n pontos ao longo de uma Catmull-Rom por pts (aceita tuplas de qualquer dimensão)."""
    P = [tuple(p) for p in pts]; P = [tuple(2 * a - b for a, b in zip(P[0], P[1]))] + P + [tuple(2 * a - b for a, b in zip(P[-1], P[-2]))]
    m = len(P) - 3; out = []
    for i in range(n):
        s = i / (n - 1) * m; k = min(int(s), m - 1); t = s - k
        p0, p1, p2, p3 = P[k:k + 4]
        out.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(p0, p1, p2, p3)))
    return out

# ------------------------------------------------------------------ modelo
class Model:
    def __init__(self, name, seed=1):
        self.name = name; self.rng = random.Random(seed)
        self.bones = {}      # nome -> (head, tail, parent)
        self.v = []; self.vw = []; self.vu = []
        self.f = []          # (idx, mat, col, smooth, jitter, gradweight)
        self.actions = []
        self.ao_dist = .5; self.ao_strength = .75; self.grad = (0., 1., .72, 1.08)  # z0,z1,mul0,mul1
        self.edge = .22; self.gain = 1.; self.rim = ('#ffdca0', .30); self.glows = []   # glows: (pos, cor, alcance, força) = luz falsa pintada nos vértices vizinhos
    def bone(self, name, head, tail, parent=None): self.bones[name] = (V(head), V(tail), parent); return name
    # --- pesos
    def weights(self, w, p):
        if isinstance(w, str): return {w: 1.}
        if isinstance(w, dict): return w
        if callable(w): return w(p)
        d = []
        for b in w:  # lista de ossos candidatos: por distância ao segmento
            h, t, _ = self.bones[b]; ax = t - h; k = clamp((p - h).dot(ax) / ax.length_squared)
            d.append((((h + ax * k) - p).length / ax.length + .04, b))
        d.sort(); r = {b: 1 / x ** 3 for x, b in d[:3]}; s = sum(r.values())
        r = {b: x / s for b, x in r.items() if x / s > .06}; s = sum(r.values()); return {b: x / s for b, x in r.items()}
    def add(self, verts, faces, w, col, mat='mat_vc', us=None, wp=None, smooth=False, jit=.07, mats=None, cols=None):
        """verts, faces; w=pesos; col=cor|(c0,c1)|fn(p,u,n); us=u por vértice; wp=ponto p/ peso por vértice."""
        if os.environ.get('TRI'):
            fr = sys._getframe(1)
            while os.path.basename(fr.f_code.co_filename) in ('mlib.py', 'nkit.py'): fr = fr.f_back
            self.tc = getattr(self, 'tc', {}); self.tc[fr.f_lineno] = self.tc.get(fr.f_lineno, 0) + sum(len(f) - 2 for f in faces)
        o = len(self.v)
        for i, p in enumerate(verts):
            p = V(p); self.v.append(p); self.vu.append(us[i] if us else 0.); self.vw.append(self.weights(w, V(wp[i]) if wp else p))
        for k, fc in enumerate(faces):
            self.f.append((tuple(o + i for i in fc), mats[k] if mats and mats[k] else mat, cols[k] if cols and cols[k] else col, smooth, jit))
        return range(o, len(self.v))
    # --- primitivas
    def loft(self, rings, w, col, sides=8, up=None, prof=None, mat='mat_vc', cap0=True, cap1=True, twist=0., noise_amp=0., smooth=False, jit=.07, start=0., matfn=None, colfn=None, wfix=None, axis=None, skip=None):
        """rings: (centro, rx, ry[, roll°[, prof]]). rx=0 -> vira ponta. up: vetor de referência de ry (None = transporte paralelo)."""
        R = [(V(r[0]), r[1], r[2] if len(r) > 2 and r[2] is not None else r[1], math.radians(r[3]) if len(r) > 3 and r[3] else 0., r[4] if len(r) > 4 else prof) for r in rings]
        n = len(R); T = []
        for i in range(n):
            if axis: T.append(V(axis).normalized()); continue
            a = R[max(0, i - 1)][0]; b = R[min(n - 1, i + 1)][0]; t = (b - a); T.append(t.normalized() if t.length > 1e-6 else V((0, 0, 1)))
        verts, us, wp, idx = [], [], [], []
        L = [0.]
        for i in range(1, n): L.append(L[-1] + (R[i][0] - R[i - 1][0]).length)
        Lt = L[-1] or 1
        side = None
        for i, (c, rx, ry, roll, pr) in enumerate(R):
            t = T[i]
            if up is not None:
                u_ = V(up); s = t.cross(u_)
                if s.length < 1e-4: s = V((1, 0, 0))
                s.normalize(); u2 = s.cross(t)
            else:
                if side is None:
                    ref = V((0, 1, 0)) if abs(t.y) < .8 else V((0, 0, 1)); s = t.cross(ref).normalized()
                else: s = (side - t * side.dot(t)).normalized()
                side = s; u2 = s.cross(t)
            if rx == 0 and ry == 0:
                idx.append([len(verts)]); verts.append(c); us.append(L[i] / Lt); wp.append(c); continue
            ring = []
            for k in range(sides):
                a = start + 2 * math.pi * k / sides + roll + math.radians(twist) * L[i] / Lt
                m = pr[k % len(pr)] if pr else 1.
                p = c + s * (math.sin(a) * rx * m) + u2 * (math.cos(a) * ry * m)   # k=0 -> direção "up"
                if noise_amp: p += (p - c).normalized() * noise.noise(p * (1.7 / max(.15, rx)) + V((i * .37, 0, k * .11))) * noise_amp * max(rx, ry)
                ring.append(len(verts)); verts.append(p); us.append(L[i] / Lt); wp.append(c)
            idx.append(ring)
        faces, mats, cols = [], [], []
        def put(f, i, k):
            if skip and skip(i, k): return
            faces.append(f); mats.append(matfn(i, k) if matfn else None); cols.append(colfn(i, k) if colfn else None)
        for i in range(n - 1):
            a, b = idx[i], idx[i + 1]
            for k in range(sides):
                k2 = (k + 1) % sides
                if len(a) == 1 and len(b) == 1: break
                if len(a) == 1: put((a[0], b[k], b[k2]), i, k)
                elif len(b) == 1: put((a[k], b[0], a[k2]), i, k)
                else: put((a[k], b[k], b[k2], a[k2]), i, k)
        if cap0 and len(idx[0]) > 1: faces.append(tuple(idx[0])); mats.append(None); cols.append(None)
        if cap1 and len(idx[-1]) > 1: faces.append(tuple(reversed(idx[-1]))); mats.append(None); cols.append(None)
        self.add(verts, faces, w, col, mat, us, wfix and [wfix] * len(verts) or wp, smooth, jit, mats, cols)
    def tube(self, pts, r0, r1, w, col, sides=5, seg=None, gnarl=0., ridge=None, rmid=None, **kw):
        """tubo orgânico (raiz/galho): pts por Catmull-Rom, raio r0->r1 (0 = ponta)."""
        seg = seg or len(pts); P = catmull(pts, seg); rr = []
        for i, p in enumerate(P):
            u = i / (seg - 1); r = lerp(r0, r1, u) if rmid is None else (lerp(r0, rmid, u * 2) if u < .5 else lerp(rmid, r1, u * 2 - 1))
            q = V(p)
            if gnarl and 0 < i < seg - 1: q += V([self.rng.uniform(-1, 1) for _ in 'xyz']) * gnarl * max(r0, r1); r *= self.rng.uniform(1 - gnarl * .6, 1 + gnarl * .6)
            rr.append((q, r, r))
        self.loft(rr, w, col, sides=sides, prof=ridge, **kw)
    def hull(self, pts, w, col, mat='mat_vc', jit=.07, wp=None, dissolve=8, **kw):
        bm = bmesh.new()
        for p in pts: bm.verts.new(p)
        r = bmesh.ops.convex_hull(bm, input=bm.verts)
        bmesh.ops.delete(bm, geom=[g for g in set(r['geom_interior'] + r['geom_unused']) if isinstance(g, bmesh.types.BMVert)], context='VERTS')
        if dissolve: bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(dissolve), verts=bm.verts, edges=bm.edges)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.verts.index_update(); vs = [v.co.copy() for v in bm.verts]; fs = [tuple(v.index for v in f.verts) for f in bm.faces]; bm.free()
        if not vs: return
        c = sum(vs, V()) / len(vs); z0 = min(v.z for v in vs); z1 = max(v.z for v in vs)
        self.add(vs, fs, w, col, mat, [(v.z - z0) / (z1 - z0 + 1e-6) for v in vs], [wp or c] * len(vs), jit=jit, **kw)
    def box(self, c, size, w, col, rot=(0, 0, 0), ch=.12, taper=1., rough=0., **kw):
        """bloco chanfrado; rot graus; ch = chanfro relativo; taper = escala do topo; rough = irregularidade."""
        M = euler(rot); hx, hy, hz = [s / 2 for s in size]; k = ch * min(size); pts = []
        for sx in (-1, 1):
            for sy in (-1, 1):
                for sz in (-1, 1):
                    tp = taper if sz > 0 else 1
                    j = [self.rng.uniform(-1, 1) * rough * min(size) for _ in range(3)]
                    b = V((sx * hx * tp + j[0], sy * hy * tp + j[1], sz * hz + j[2]))
                    if k:
                        for ax in range(3): d = V((-sx, -sy, -sz)) * k; d[ax] = 0; pts.append(b + d)
                    else: pts.append(b)
        self.hull([V(c) + M @ p for p in pts], w, col, **kw)
    def rock(self, c, size, w, col, n=14, rot=(0, 0, 0), flat=0, **kw):
        M = euler(rot); pts = []; g = math.pi * (3 - 5 ** .5)
        for i in range(n):
            z = 1 - 2 * (i + .5) / n; r = math.sqrt(1 - z * z); a = i * g + self.rng.uniform(-.35, .35); s = self.rng.uniform(.82, 1.12)
            pts.append(V(c) + M @ V((r * math.cos(a) * size[0] * s, r * math.sin(a) * size[1] * s, z * size[2] * s)))
        self.hull(pts, w, col, **kw)
    def ico(self, c, size, w, col, sub=1, amp=0., mat='mat_vc', smooth=False, rot=(0, 0, 0), **kw):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1); M = euler(rot); size = size if hasattr(size, '__len__') else (size,) * 3
        vs = [V(c) + M @ V([x * s for x, s in zip(v.co * (1 + self.rng.uniform(-amp, amp)), size)]) for v in bm.verts]; fs = [tuple(v.index for v in f.verts) for f in bm.faces]
        us = [(v.co.z + 1) / 2 for v in bm.verts]; bm.free(); self.add(vs, fs, w, col, mat, us, [c] * len(vs), smooth=smooth, **kw)
    def spike(self, base, d, length, width, thick, w, col, side=None, bend=None, mid=None, base_u=0., cap=False, **kw):
        """tufo/espinho/garra: base losangular -> ponta. bend = deslocamento do meio (vetor) -> 8 tris extra; senão 4 tris."""
        d = V(d).normalized(); b = V(base)
        s = V(side) if side is not None else d.cross(V((0, 0, 1)) if abs(d.z) < .9 else V((0, 1, 0)))
        s = (s - d * s.dot(d)).normalized(); n = s.cross(d)
        ring = lambda c, k: [c + s * width * k, c + n * thick * k, c - s * width * k, c - n * thick * k]
        vs = ring(b, 1); us = [0] * 4; fs = []; tip = b + d * length
        if bend is not None:
            vs += ring(b + d * length * .5 + V(bend) * .5, mid or .72); us += [.5] * 4; tip = tip + V(bend) * 1.6
            fs += [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)]
        o = len(vs) - 4; vs.append(tip); us.append(1); fs += [(o + i, o + (i + 1) % 4, len(vs) - 1) for i in range(4)]
        if cap: fs.append((3, 2, 1, 0))
        self.add(vs, fs, w, col, us=us, wp=[b] * len(vs) if not isinstance(w, (list,)) else None, **kw)
    def slab(self, outline, o, ax, ay, thick, w, col, bulge=0., mat='mat_vc', **kw):
        """polígono 2D extrudado no plano (ax, ay) com espessura; bulge levanta o centro das 2 faces."""
        ax = V(ax); ay = V(ay); nz = ax.cross(ay).normalized(); o = V(o); n = len(outline)
        A = [o + ax * x + ay * y + nz * thick / 2 for x, y in outline]; B = [p - nz * thick for p in A]; vs = A + B; fs = []
        if bulge:
            cx = sum(x for x, _ in outline) / n; cy = sum(y for _, y in outline) / n; c = o + ax * cx + ay * cy
            vs += [c + nz * (thick / 2 + bulge), c - nz * (thick / 2 + bulge * .3)]
            fs += [(i, (i + 1) % n, 2 * n) for i in range(n)] + [(n + (i + 1) % n, n + i, 2 * n + 1) for i in range(n)]
        else: fs += [tuple(range(n)), tuple(reversed(range(n, 2 * n)))]
        fs += [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)]
        ys = [y for _, y in outline]; y0, y1 = min(ys), max(ys); us = [(y - y0) / (y1 - y0) for _, y in outline] * 2 + ([.5, .5] if bulge else [])
        self.add(vs, fs, w, col, mat, us, **kw)
    def proj(self, p, d, off=0.):
        """ponto da malha atual atingido por um raio (p, d), recuado off para fora."""
        n = len(self.f)
        if getattr(self, '_pn', -1) != n and not getattr(self, 'freeze', False): self._bvh = BVHTree.FromPolygons(self.v, [f[0] for f in self.f], epsilon=0); self._pn = n
        h = self._bvh.ray_cast(V(p), V(d).normalized()); return (h[0] if h[0] is not None else V(p) + V(d)) - V(d).normalized() * off
    def decal(self, c, d, up, pts, off, w, col, mat='mat_vc', depth=.1, center=None, jit=0.):
        """polígono 2D projetado sobre a malha ao longo de d (olhos, órbitas, rachaduras). pts em (direita, cima) vistos de quem olha por d."""
        d = V(d).normalized(); u = V(up); u = (u - d * u.dot(d)).normalized(); r = d.cross(u); c = V(c) - d * 3; P = [self.proj(c + r * x + u * y, d, off) for x, y in pts]; n = len(P)
        cx, cy = center or (sum(x for x, _ in pts) / n, sum(y for _, y in pts) / n); C_ = self.proj(c + r * cx + u * cy, d, off * 1.25)
        self.add(P + [C_] + [p + d * depth for p in P], [(i, (i + 1) % n, n) for i in range(n)] + [(i, n + 1 + i, n + 1 + (i + 1) % n, (i + 1) % n) for i in range(n)], w, col, mat, us=[0.] * n + [1.] + [0.] * n, jit=jit)
    def block(self, c, size, w, col, n=16, rot=(0, 0, 0), sq=.55, **kw):
        """pedra lascada: superelipsoide irregular (mais bloco que bola)."""
        M = euler(rot); pts = []; g = math.pi * (3 - 5 ** .5); f = lambda x: math.copysign(abs(x) ** sq, x)
        for i in range(n):
            z = 1 - 2 * (i + .5) / n; r = math.sqrt(1 - z * z); a = i * g + self.rng.uniform(-.5, .5); s = self.rng.uniform(.80, 1.10); pts.append(V(c) + M @ V((f(r * math.cos(a)) * size[0] * s, f(r * math.sin(a)) * size[1] * s, f(z) * size[2] * s)))
        self.hull(pts, w, col, dissolve=14, **kw)
    # --- animação
    def action(self, name, dur, fn, loop=False): self.actions.append((name, dur, fn, loop))
    # --- construção
    def build(self, decim_rot=.0025, decim_loc=.0015):
        bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.fps = FPS
        self._orient(); cols = self._shade()
        me = bpy.data.meshes.new(self.name); me.from_pydata(self.v, [], [f[0] for f in self.f])
        mats = []
        for f in self.f:
            if f[1] not in mats: mats.append(f[1])
        for m in mats: me.materials.append(bpy.data.materials.new(m))
        me.polygons.foreach_set('material_index', [mats.index(f[1]) for f in self.f]); me.polygons.foreach_set('use_smooth', [bool(f[3]) for f in self.f])
        ca = me.color_attributes.new('Color', 'BYTE_COLOR', 'CORNER')
        assert len(ca.data) == len(cols); ca.data.foreach_set('color_srgb', [x for c in cols for x in (*c, 1.)])
        me.color_attributes.active_color = ca; me.color_attributes.render_color_index = 0; me.update()
        ob = bpy.data.objects.new(self.name, me); sc.collection.objects.link(ob)
        ad = bpy.data.armatures.new('rig'); arm = bpy.data.objects.new('rig', ad); sc.collection.objects.link(arm)
        bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT')
        for n, (h, t, p) in self.bones.items():
            b = ad.edit_bones.new(n); b.head = h; b.tail = t
            if p: b.parent = ad.edit_bones[p]
        bpy.ops.object.mode_set(mode='OBJECT')
        vg = {n: ob.vertex_groups.new(name=n) for n in self.bones}
        for i, w in enumerate(self.vw):
            for b, x in w.items(): vg[b].add([i], x, 'REPLACE')
        ob.parent = arm; md = ob.modifiers.new('arm', 'ARMATURE'); md.object = arm
        rest = {b.name: b.matrix_local.copy() for b in ad.bones}
        arm.animation_data_create()
        for pb in arm.pose.bones: pb.rotation_mode = 'QUATERNION'
        for name, dur, fn, loop in self.actions:
            act = bpy.data.actions.new(name); arm.animation_data.action = act; N = round(dur * FPS); data = {n: [] for n in self.bones}
            for f in range(N + 1):
                P = Pose(self); fn(P, f / FPS)
                for n in self.bones: data[n].append(P.basis(n, rest[n]))
            for n in self.bones:
                pb = arm.pose.bones[n]; prev = None
                for f, (l, q, s) in enumerate(data[n]):
                    if prev and prev.dot(q) < 0: q = -q
                    prev = q; pb.location = l; pb.rotation_quaternion = q; pb.scale = s
                    for ch in ('location', 'rotation_quaternion', 'scale'): pb.keyframe_insert(ch, frame=f)
            act.use_fake_user = True
        arm.animation_data.action = None
        for pb in arm.pose.bones: pb.matrix_basis = Matrix()
        path = os.path.join(OUT, self.name + '.glb'); tmp = path + '.tmp.glb'
        bpy.ops.export_scene.gltf(filepath=tmp, export_format='GLB', export_yup=True, export_vertex_color='ACTIVE', export_all_vertex_colors=False,
            export_apply=True, export_animations=True, export_animation_mode='ACTIONS', export_skins=True, export_morph=False, export_materials='EXPORT', export_optimize_animation_size=False, export_texcoords=False)
        optimize(tmp, path, decim_rot, decim_loc); os.remove(tmp)
        if os.environ.get('TRI'): print('tris/linha:', sorted(self.tc.items(), key=lambda x: -x[1]))
        tris = sum(len(f[0]) - 2 for f in self.f); by = {}
        for f in self.f: by[f[1]] = by.get(f[1], 0) + len(f[0]) - 2
        zs = [p.z for p in self.v]
        print(f'== {self.name}: {tris} tris {by}, {len(self.bones)} ossos, z {min(zs):.2f}..{max(zs):.2f}, {os.path.getsize(path) / 1024:.0f} KB, anims ' + ', '.join(f'{a[0]}={a[1]}' for a in self.actions))
    def _orient(self):
        """orienta cada ilha conexa de faces para fora (volume com sinal)."""
        par = list(range(len(self.v)))
        def find(a):
            while par[a] != a: par[a] = par[par[a]]; a = par[a]
            return a
        for f in self.f:
            for i in f[0][1:]: par[find(i)] = find(f[0][0])
        vol = {}; cen = {}
        for f in self.f:
            r = find(f[0][0]); c = cen.setdefault(r, [V(), 0]); c[0] += sum((self.v[i] for i in f[0]), V()) / len(f[0]); c[1] += 1
        for f in self.f:
            r = find(f[0][0]); c = cen[r][0] / cen[r][1]; p = [self.v[i] - c for i in f[0]]
            for a, b in zip(p[1:], p[2:]): vol[r] = vol.get(r, 0) + p[0].dot(a.cross(b))
        self.f = [((tuple(reversed(f[0])) if (vol[find(f[0][0])] < 0) != f[1].endswith('~') and not f[1].endswith('!') else f[0]), f[1].rstrip('!~'), *f[2:]) for f in self.f]
    def _shade(self):
        """cor final por canto: cor base × AO por raios × gradiente de altura × variação por face × realce de quina."""
        bvh = BVHTree.FromPolygons(self.v, [f[0] for f in self.f], epsilon=0); rng = random.Random(5); D = self.ao_dist
        dirs = []; N = 28; g = math.pi * (3 - 5 ** .5)
        for i in range(N): z = math.sqrt(1 - (i + .5) / N); r = math.sqrt(1 - z * z); dirs.append((r * math.cos(i * g), r * math.sin(i * g), z))
        nrm = []; vn = [V() for _ in self.v]; nb = [set() for _ in self.v]
        for f in self.f:
            p = [self.v[i] for i in f[0]]; n = V()
            for a, b in zip(p[1:], p[2:]): n += (a - p[0]).cross(b - p[0])
            n = n.normalized() if n.length > 1e-12 else V((0, 0, 1)); nrm.append(n)
            for i, a in enumerate(f[0]): vn[a] += n; nb[a].add(f[0][i - 1]); nb[f[0][i - 1]].add(a)
        curv = []
        for i, p in enumerate(self.v):
            n = vn[i].normalized() if vn[i].length > 1e-6 else V((0, 0, 1)); curv.append(sum((p - self.v[j]).normalized().dot(n) for j in nb[i]) / max(1, len(nb[i])))
        out = []; z0, z1, m0, m1 = self.grad
        for f, n in zip(self.f, nrm):
            idx, mat, col, _, jit = f; cen = sum((self.v[i] for i in idx), V()) / len(idx); q = n.to_track_quat('Z', 'Y'); fv = 1 + rng.uniform(-jit, jit); hue = rng.uniform(-jit, jit) * .35
            for i in idx:
                p = self.v[i]; u = self.vu[i]
                c = col(p, u, n) if callable(col) else (mix(col[0], col[1], u) if isinstance(col, tuple) and len(col) == 2 else C(col))
                if mat.startswith('mat_glow'): out.append(tuple(clamp(x) for x in c)); continue
                o = p.lerp(cen, .12) + n * (.004 + D * .01); occ = 0
                for d in dirs:
                    h = bvh.ray_cast(o, q @ V(d), D)
                    if h[0] is not None: occ += 1 - (h[3] / D) ** 1.2
                ao = 1 - self.ao_strength * min(1, occ / N * 1.15)
                m = self.gain * ao * lerp(m0, m1, sm((p.z - z0) / (z1 - z0))) * fv * (1 + .10 * n.z) * (1 + self.edge * clamp(curv[i] + .05, -.6, .9))
                cold = 1 - ao  # sombra puxa para o vinho; quinas vivas ganham contraluz de ouro pálido
                rk = self.rim[1] * clamp((curv[i] - .12) * 1.6) * (.35 + .65 * clamp(n.z + .5)) * ao; rc = C(self.rim[0]); r = [c[0] * m * (1 + hue * .4) * (1 + .10 * cold), c[1] * m * (1 - .10 * cold), c[2] * m * (1 - .06 * cold)]; r = [a + (b - a) * rk * (.35 + .65 * a) for a, b in zip(r, rc)]
                for gp, gc, gr, gk in self.glows:
                    d = V(gp) - o; L = d.length
                    if L > gr: continue
                    d /= L; f_ = clamp(.25 + .75 * n.dot(d))
                    if f_ <= 0: continue
                    h = bvh.ray_cast(o, d, L)
                    if h[0] is not None and h[3] < L * .9 and not self.f[h[2]][1].startswith('mat_glow'): f_ *= .15
                    f_ *= gk * (1 - L / gr) ** 1.5; gc_ = C(gc); r = [a + b * f_ for a, b in zip(r, gc_)]
                out.append(tuple(clamp(x) for x in r))
        return out

def euler(r): return (Matrix.Rotation(math.radians(r[2]), 3, 'Z') @ Matrix.Rotation(math.radians(r[1]), 3, 'Y') @ Matrix.Rotation(math.radians(r[0]), 3, 'X'))

# ------------------------------------------------------------------ pose
class Pose:
    def __init__(self, m): self.m = m; self.q = {}; self.l = {}; self.s = {}
    def rot(self, b, x=0, y=0, z=0): self.q[b] = euler((x, y, z)).to_quaternion() @ self.q.get(b, Quaternion()); return self
    def loc(self, b, x=0, y=0, z=0): self.l[b] = self.l.get(b, V()) + V((x, y, z)); return self
    def scl(self, b, x=1, y=None, z=None):
        y = x if y is None else y; z = x if z is None else z; o = self.s.get(b, V((1, 1, 1))); self.s[b] = V((o.x * x, o.y * y, o.z * z)); return self
    def G(self, b):
        """matriz de skinning (espaço do modelo) do osso."""
        if b is None: return Matrix()
        h, t, p = self.m.bones[b]
        sc = Matrix.Identity(4)
        if b in self.s:
            R = self._r(b); sc = (R @ Matrix.Diagonal(self.s[b]) @ R.inverted()).to_4x4()
        return self.G(p) @ Matrix.Translation(h + self.l.get(b, V())) @ self.q.get(b, Quaternion()).to_matrix().to_4x4() @ sc @ Matrix.Translation(-h)
    def _r(self, b):
        h, t, _ = self.m.bones[b]; return bpy.types.Bone.MatrixFromAxisRoll((t - h).normalized(), 0.)
    def pt(self, b, p): return self.G(b) @ V(p)
    def aim(self, b, d, rest_pole=None, pole=None):
        """gira b para que o osso aponte (mundo) para d; pole mantém a torção."""
        h, t, p = self.m.bones[b]; r = (t - h).normalized(); Gq = self.G(p).to_3x3().normalized()
        d = V(d).normalized(); rp = V(rest_pole or (0, -1, 0)); pw = V(pole or (0, -1, 0))
        def fr(a, k): x = a.cross(k); x = x.normalized() if x.length > 1e-5 else a.orthogonal().normalized(); return Matrix((x, a, x.cross(a))).transposed()
        W = fr(d, pw) @ fr(r, rp).transposed(); self.q[b] = (Gq.transposed() @ W).to_quaternion()
    def ik(self, a, b, target, pole=(0, -1, 0), rest_pole=None):
        """IK de 2 ossos analítico: ponta de b no alvo (mundo); o joelho dobra para pole."""
        ha, ta, pa = self.m.bones[a]; hb, tb, _ = self.m.bones[b]; H = self.G(pa) @ (ha + self.l.get(a, V())); T = V(target); L1 = (hb - ha).length; L2 = (tb - hb).length
        d = T - H; D = min(max(d.length, abs(L1 - L2) + 1e-3), (L1 + L2) * .9995); d.normalize(); pl = V(pole); pl = pl - d * pl.dot(d); pl = pl.normalized() if pl.length > 1e-5 else d.orthogonal().normalized()
        c = clamp((L1 * L1 + D * D - L2 * L2) / (2 * L1 * D), -1, 1); K = H + d * L1 * c + pl * L1 * math.sqrt(1 - c * c); E = H + d * D
        self.aim(a, K - H, rest_pole or pole, pole); self.aim(b, E - K, rest_pole or pole, pole)
    def world(self, b, x=0, y=0, z=0):
        """orientação do osso no mundo = repouso girado por (x,y,z), ignorando o pai."""
        self.q[b] = (self.G(self.m.bones[b][2]).to_3x3().normalized().transposed() @ euler((x, y, z))).to_quaternion()
    def place(self, b, pos, r=(0, 0, 0), k=1.):
        """solta o osso da hierarquia: cabeça em pos (mundo) com rotação r (graus, sobre o repouso). k mistura com a pose atual."""
        h, _, p = self.m.bones[b]; Q = euler(r).to_quaternion(); pos = V(pos)
        if k < 1: g = self.G(b); pos = (g @ h).lerp(pos, k); Q = g.to_3x3().normalized().to_quaternion().slerp(Q, k)
        gi = self.G(p).inverted(); self.l[b] = gi @ pos - h; self.q[b] = (gi.to_3x3().normalized() @ Q.to_matrix()).to_quaternion()
    def low(self, bones=None, pct=1.):
        """z mais baixo (percentil pct) dos vértices deformados; bones filtra pelo osso dominante."""
        m = self.m
        if not hasattr(m, '_np') or m._np[0].shape[0] != len(m.v):
            names = list(m.bones); W = np.zeros((len(m.v), len(names))); ix = {n: i for i, n in enumerate(names)}
            for i, w in enumerate(m.vw):
                for b, x in w.items(): W[i, ix[b]] = x
            m._np = (np.array([tuple(v) + (1.,) for v in m.v]), W, names)
        X, W, names = m._np; Z = np.array([list(self.G(n)[2]) for n in names]); z = ((X @ Z.T) * W).sum(1)
        if bones: z = z[np.isin(W.argmax(1), [names.index(b) for b in bones])]
        return float(np.percentile(z, pct))
    def ground(self, b, k=1., bones=None, pct=1., stick=False):
        """levanta b até nada atravessar o chão (stick: também abaixa até tocar)."""
        z = self.low(bones, pct)
        if z < 0 or stick: self.loc(b, 0, 0, -z * k)
    def clear(self, b, bones, z=-.06, x=-2.5, y=0., n=40):
        """gira b em passos até os vértices de bones ficarem acima de z (mão que bate no chão não atravessa)."""
        cur = self.low(bones, 2)
        if cur >= z: return
        q0 = self.q.get(b, Quaternion()).copy(); best = (cur, q0)
        for sg in (1, -1):   # tenta o sentido pedido; se não resolver, o oposto
            self.q[b] = q0.copy()
            for _ in range(n):
                self.rot(b, x=x * sg, y=y * sg); c = self.low(bones, 2)
                if c > best[0]: best = (c, self.q[b].copy())
                if c >= z: return
        self.q[b] = best[1]
    def basis(self, b, rest):
        R = rest.to_3x3(); Q = self.q.get(b, Quaternion()).to_matrix()
        return (R.transposed() @ self.l.get(b, V()), (R.transposed() @ Q @ R).to_quaternion(), self.s.get(b, V((1, 1, 1))))
    def apply(self, d, k=1.):
        """dict de canais: 'osso':(x,y,z)° | 'osso@':(dx,dy,dz) | 'osso*':escala."""
        for n, v in d.items():
            if n[0] == '#': continue
            if n[-1] == '@': self.loc(n[:-1], *[x * k for x in v])
            elif n[-1] == '*': v = v if hasattr(v, '__len__') else (v, v, v); self.scl(n[:-1], *[1 + (x - 1) * k for x in v])
            else: self.rot(n, *[x * k for x in v])
        return self

EASE = {'io': sm, 'lin': clamp, 'in': lambda x: clamp(x) ** 2.4, 'out': lambda x: 1 - (1 - clamp(x)) ** 2.4, 'hard': lambda x: clamp(x) ** 4,
        'back': lambda x: 1 + 2.7 * (clamp(x) - 1) ** 3 + 1.7 * (clamp(x) - 1) ** 2}
def keys(t, ks):
    """ks: [(tempo, {canal: valor}, ease)]. Canal ausente num quadro-chave: interpola entre os que o definem; antes do 1o = neutro."""
    out = {}; chans = {c for k in ks for c in k[1]}
    for c in chans:
        neutral = 1. if c.endswith('*') else 0.
        tr = [(k[0], k[1][c], k[2] if len(k) > 2 else 'io') for k in ks if c in k[1]]
        dim = max([len(v) if hasattr(v, '__len__') else 1 for _, v, _ in tr]); vec = lambda v: tuple(v) if hasattr(v, '__len__') else (v,) * dim
        if tr[0][0] > ks[0][0]: tr.insert(0, (ks[0][0], (neutral,) * dim, 'io'))
        if t <= tr[0][0]: r = vec(tr[0][1])
        elif t >= tr[-1][0]: r = vec(tr[-1][1])
        else:
            for (t0, a, _), (t1, b, e) in zip(tr, tr[1:]):
                if t <= t1: x = EASE[e]((t - t0) / (t1 - t0)); r = tuple(p + (q - p) * x for p, q in zip(vec(a), vec(b))); break
        out[c] = r if dim > 1 else r[0]
    return out
def fall(t, t0, p0, vel, zf, bounce=.35, g=9.8):
    """trajetória balística com quiques; devolve (posição, tempo em voo acumulado p/ rotação)."""
    p = V(p0)
    if t <= t0: return p, 0.
    t -= t0; vz = vel[2]; z = p0[2]; spin = 0.; left = t; slide = 1.
    for _ in range(4):
        T = (vz + math.sqrt(max(0, vz * vz + 2 * g * max(0, z - zf)))) / g
        if left < T: z = z + vz * left - .5 * g * left * left; spin += left * slide; left = 0; break
        left -= T; spin += T * slide; vz = (g * T - vz) * bounce; z = zf; slide *= .5
        if vz < .25: break
    return V((p.x + vel[0] * spin, p.y + vel[1] * spin, max(z, zf) if left <= 0 or z > zf else zf)), spin
def S(t, T, ph=0., n=1): return math.sin(2 * math.pi * (n * t / T + ph))
def shake(t, t0, amp, freq=11, decay=7): return 0. if t < t0 else amp * math.exp(-decay * (t - t0)) * math.sin((t - t0) * freq * 2 * math.pi)

# ------------------------------------------------------------------ pós-processo do GLB
def optimize(src, dst, tol_r, tol_l):
    """Compacta: pesos/juntas u8, normais i8, cor u8; remove trilhas constantes e chaves redundantes. Sem extensões exóticas."""
    b = open(src, 'rb').read(); jl = struct.unpack('<I', b[12:16])[0]; g = json.loads(b[20:20 + jl]); bn = b[28 + jl:]
    CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}; NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}
    def rd(i):
        a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]; nc = NC[a['type']]; dt = np.dtype(CT[a['componentType']]); o = v.get('byteOffset', 0) + a.get('byteOffset', 0); st = v.get('byteStride') or dt.itemsize * nc
        return np.ndarray((a['count'], nc), dt, bn, o, (st, dt.itemsize)).copy()
    def fl(x): return x.astype(np.float64) / np.iinfo(x.dtype).max if x.dtype.kind in 'iu' else x.astype(np.float64)
    out = bytearray(); acc, bvs = [], []
    def wr(arr, typ, target=None, norm=False, mm=False):
        while len(out) % 4: out.append(0)
        nc = arr.shape[1]; sz = arr.dtype.itemsize * nc; pad = (-sz) % 4 if target == 34962 else 0
        raw = arr.tobytes() if not pad else np.concatenate([arr, np.zeros((len(arr), pad // arr.dtype.itemsize), arr.dtype)], 1).tobytes()
        bv = {'buffer': 0, 'byteOffset': len(out), 'byteLength': len(raw)}
        if target: bv['target'] = target
        if pad: bv['byteStride'] = sz + pad
        out.extend(raw); bvs.append(bv); a = {'bufferView': len(bvs) - 1, 'componentType': {v: k for k, v in CT.items()}[arr.dtype.type], 'count': len(arr), 'type': typ}
        if norm: a['normalized'] = True
        if mm: a['min'] = [float(x) for x in arr.min(0)]; a['max'] = [float(x) for x in arr.max(0)]
        acc.append(a); return len(acc) - 1
    for me in g['meshes']:
        for p in me['primitives']:
            A = p['attributes']; pos = rd(A['POSITION']).astype(np.float32); nor = np.round(rd(A['NORMAL']) * 127).astype(np.int8)
            ck = [k for k in A if k.startswith('COLOR')][0]; col = np.round(fl(rd(A[ck]))[:, :3] * 255).astype(np.uint8)
            j = rd(A['JOINTS_0']).astype(np.uint8); w = fl(rd(A['WEIGHTS_0'])); w /= w.sum(1, keepdims=True); wi = np.floor(w * 255); wi[np.arange(len(w)), w.argmax(1)] += 255 - wi.sum(1); wi = wi.astype(np.uint8); j[wi == 0] = 0
            ix = rd(p['indices']).ravel()
            key = np.concatenate([np.round(pos, 5).view(np.uint8).reshape(len(pos), -1), nor.view(np.uint8), col.view(np.uint8).reshape(len(pos), -1), j, wi], 1); _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); ix = inv[ix]
            order = np.argsort(first); rank = np.empty_like(order); rank[order] = np.arange(len(order)); ix = rank[ix]; f = first[order]
            p['attributes'] = {'POSITION': wr(pos[f], 'VEC3', 34962, mm=True), 'NORMAL': wr(nor[f], 'VEC3', 34962, True), 'COLOR_0': wr(col[f], 'VEC3', 34962, True), 'JOINTS_0': wr(j[f], 'VEC4', 34962), 'WEIGHTS_0': wr(wi[f], 'VEC4', 34962, True)}
            p['indices'] = wr(ix.astype(np.uint16).reshape(-1, 1), 'SCALAR', 34963)
    geo = len(out); pool = {'q': bytearray(), 'v': bytearray(), 't': bytearray()}; pend = []
    def wa(arr, typ, k, norm=False, mm=False):   # dados de animação em 3 bufferViews compartilhados (JSON menor)
        a = {'bufferView': k, 'byteOffset': len(pool[k]), 'componentType': {v: k_ for k_, v in CT.items()}[arr.dtype.type], 'count': len(arr), 'type': typ}
        if norm: a['normalized'] = True
        if mm: a['min'] = [float(x) for x in arr.min(0)]; a['max'] = [float(x) for x in arr.max(0)]
        pool[k].extend(arr.tobytes()); acc.append(a); pend.append(a); return len(acc) - 1
    for s in g.get('skins', []): s['inverseBindMatrices'] = wr(rd(s['inverseBindMatrices']).astype(np.float32), 'MAT4')
    tcache = {}
    def rdp(t, v, tol):
        keep = {0, len(t) - 1}; st = [(0, len(t) - 1)]
        while st:
            a, b_ = st.pop()
            if b_ - a < 2: continue
            k = ((t[a + 1:b_] - t[a]) / (t[b_] - t[a]))[:, None]; e = np.abs(v[a] + (v[b_] - v[a]) * k - v[a + 1:b_]).max(1); m = int(e.argmax())
            if e[m] > tol: keep.add(a + 1 + m); st += [(a, a + 1 + m), (a + 1 + m, b_)]
        return sorted(keep)
    DEF = {'translation': [0, 0, 0], 'rotation': [0, 0, 0, 1], 'scale': [1, 1, 1]}
    for an in g.get('animations', []):
        ch, sa, tr = [], [], []
        for c in an['channels']:
            sp_ = an['samplers'][c['sampler']]; t = rd(sp_['input']).ravel().astype(np.float64); v = rd(sp_['output']).astype(np.float64); path = c['target']['path']; nd = g['nodes'][c['target']['node']]
            rest = np.array(nd.get(path, DEF[path])); tol = {'rotation': tol_r, 'translation': tol_l, 'scale': .004}[path]
            if path == 'rotation' and rest.dot(v[0]) < 0: v = -v
            if np.abs(v - rest).max() < tol * .5: continue
            tr.append((c, path, t, v, tol))
        # tempos compartilhados entre trilhas (menos JSON) ou próprios, o que ocupar menos bytes
        t = tr[0][2]; assert all(len(x[2]) == len(t) for x in tr); full = rdp(t, np.concatenate([x[3] / x[4] for x in tr], 1), 1.); own = [rdp(t, x[3], x[4]) for x in tr]; solo = []
        for x, k in zip(tr, own): solo.append(len(k) * ((8 if x[1] == 'rotation' else 12) + 4) + 135 < len(full) * (8 if x[1] == 'rotation' else 12))
        rest_ = [x for x, z_ in zip(tr, solo) if not z_]; full = rdp(t, np.concatenate([x[3] / x[4] for x in rest_], 1), 1.) if rest_ else [0, len(t) - 1]
        def tin(kp):
            tk = t[kp].astype(np.float32).reshape(-1, 1); key = tk.tobytes()
            if key not in tcache: tcache[key] = wa(tk, 'SCALAR', 't', mm=True)
            return tcache[key]
        for (c, path, _, v, tol), z_, k in zip(tr, solo, own):
            kp = k if z_ else full; v = v[kp]
            o = np.round(np.clip(v, -1, 1) * 32767).astype(np.int16) if path == 'rotation' else v.astype(np.float32)
            sa.append({'input': tin(kp), 'output': wa(o, *(('VEC4', 'q', True) if path == 'rotation' else ('VEC3', 'v')))}); ch.append({'sampler': len(sa) - 1, 'target': c['target']})
        an['channels'], an['samplers'] = ch, sa
    for k in pool:
        while len(out) % 4: out.append(0)
        if pool[k]: bvs.append({'buffer': 0, 'byteOffset': len(out), 'byteLength': len(pool[k])}); out.extend(pool[k])
        for a in pend:
            if a['bufferView'] == k: a['bufferView'] = len(bvs) - 1
    if os.environ.get('TRI'): print(f'geometria {geo // 1024} KB, animação {(len(out) - geo) // 1024} KB, json {len(json.dumps(g, separators=(',', ':'))) // 1024}, verts', sum(acc[p['attributes']['POSITION']]['count'] for me in g['meshes'] for p in me['primitives']))
    while len(out) % 4: out.append(0)
    g['accessors'], g['bufferViews'], g['buffers'] = acc, bvs, [{'byteLength': len(out)}]; g['extensionsUsed'] = sorted(set(g.get('extensionsUsed', [])) | {'KHR_mesh_quantization'}); g['extensionsRequired'] = ['KHR_mesh_quantization']
    js = json.dumps(g, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4)
    open(dst, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(out)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(out), 0x004E4942) + bytes(out))
