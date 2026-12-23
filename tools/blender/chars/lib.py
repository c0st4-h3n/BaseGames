"""Mini-biblioteca de malha: lofts, lâminas, espelhamento, oclusão assada em cor de vértice.
Espaço de autoria: +X = direita do personagem, +Y = frente, +Z = cima (metros).
A conversão para o Blender (frente = -Y) é um giro de 180 graus em Z, feito em build.py."""
import math, random
from mathutils import Vector as V, Matrix, Quaternion
from mathutils.bvhtree import BVHTree

def hexc(h):
    if isinstance(h, str):
        h = int(h, 16)
    return ((h >> 16 & 255) / 255, (h >> 8 & 255) / 255, (h & 255) / 255)
def g(x): return (x, x, x)
def mul(c, k): return tuple(max(0, min(1, a * k)) for a in c)
def mix(a, b, t): return tuple(x + (y - x) * t for x, y in zip(a, b))
def lerp(a, b, t): return a + (b - a) * t
def W(name=None, **k):
    return {name: 1.0} if name else dict(k)
def wmix(a, b, t):
    o = {}
    for k, v in a.items(): o[k] = o.get(k, 0) + v * (1 - t)
    for k, v in b.items(): o[k] = o.get(k, 0) + v * t
    return {k: v for k, v in o.items() if v > 1e-4}
def swap_lr(n):
    return n[:-2] + '_l' if n.endswith('_r') else n[:-2] + '_r' if n.endswith('_l') else n

def frame(axis, hint=V((0, 1, 0))):
    """Base ortonormal (u, v) perpendicular ao eixo; v aponta o mais perto possivel de hint."""
    a = V(axis).normalized()
    v = V(hint) - a * V(hint).dot(a)
    v.normalize()
    return v.cross(a).normalized(), v

def ring(c, u, v, rx, ry, n, power=2.0, phase=0.0, fn=None):
    out = []
    for j in range(n):
        a = 2 * math.pi * j / n + phase
        ca, sa = math.cos(a), math.sin(a)
        e = 2 / power
        x = math.copysign(abs(ca) ** e, ca) * rx
        y = math.copysign(abs(sa) ** e, sa) * ry
        if fn: x, y = fn(j, x, y)
        out.append(V(c) + u * x + v * y)
    return out

class Part:
    def __init__(self):
        self.v = []; self.f = []
    def vert(self, p, w, s=1.0):
        self.v.append((V(p), dict(w), s)); return len(self.v) - 1
    def face(self, idx, mat, col, smooth=False, ao=True):
        self.f.append([list(idx), mat, col, smooth, ao])

    def loft(self, rings, w, mat, col, shade=1.0, cap0=False, cap1=False, closed=True, smooth=False,
             flip=None, skip=None, capcol=None, ao=True):
        """rings: lista de aneis. w: dict | lista por anel | fn(p,i,j). mat/col: valor | fn(i,j). shade: valor | lista | fn(i,j)"""
        ids = []
        for i, r in enumerate(rings):
            row = []
            for j, p in enumerate(r):
                ww = w(p, i, j) if callable(w) else (w[i] if isinstance(w, list) else w)
                s = shade(i, j) if callable(shade) else (shade[i] if isinstance(shade, (list, tuple)) else shade)
                row.append(self.vert(p, ww, s))
            ids.append(row)
        faces = []; score = 0.0
        for i in range(len(rings) - 1):
            n = len(rings[i]); cen = sum(rings[i], V()) / n * .5 + sum(rings[i + 1], V()) / n * .5
            for j in range(n if closed else n - 1):
                if skip and skip(i, j): continue
                k = (j + 1) % n
                pts = [rings[i][j], rings[i][k], rings[i + 1][k], rings[i + 1][j]]
                idx = [ids[i][j], ids[i][k], ids[i + 1][k], ids[i + 1][j]]
                nn = (pts[2] - pts[0]).cross(pts[3] - pts[1])
                score += nn.dot(sum(pts, V()) / 4 - cen)
                q = []  # remove pontos coincidentes (pontas)
                for a, b in zip(idx, pts):
                    if all((b - self.v[c][0]).length > 1e-5 for c in q): q.append(a)
                if len(q) < 3: continue
                faces.append((q, mat(i, j) if callable(mat) else mat, col(i, j) if callable(col) else col))
        if flip is None: flip = score < 0
        for q, m, c in faces: self.face(q[::-1] if flip else q, m, c, smooth, ao)
        for on, row, end, b in ((cap0, ids[0], 0, 0), (cap1, ids[-1], 1, len(rings) - 2)):
            if on:
                q = row if (end == 1) != flip else row[::-1]
                m = mat(b, 0) if callable(mat) else mat
                c = capcol or (col(b, 0) if callable(col) else col)
                self.face(q, m, c, False, ao)
        return ids

    def tube(self, pts, rad, n, w, mat, col, hint=V((0, 1, 0)), power=2.0, phase=0.0, **k):
        """Tubo ao longo de pontos. rad: lista de r | (rx, ry)"""
        pts = [V(p) for p in pts]; rings = []
        for i, p in enumerate(pts):
            a = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]
            u, v = frame(a, hint)
            r = rad[i]; rx, ry = r if isinstance(r, tuple) else (r, r)
            rings.append(ring(p, u, v, max(rx, 1e-6), max(ry, 1e-6), n, power, phase))
        return self.loft(rings, w, mat, col, **k)

    def spike(self, base, tip, r, n, w, mat, col, mid=None, hint=V((0, 1, 0)), flat=1.0, tipshade=1.15, phase=0.0, ry=None):
        """Ponta: base larga -> (meio curvado) -> ponta."""
        base, tip = V(base), V(tip); ry = ry or r * flat
        if mid is not None:
            pts = [base, V(mid), tip]; rad = [(r, ry), (r * .72, ry * .72), (0, 0)]; sh = [.8, 1, tipshade]
        else: pts = [base, tip]; rad = [(r, ry), (0, 0)]; sh = [.8, tipshade]
        return self.tube(pts, rad, n, w, mat, col, hint=hint, shade=sh, phase=phase)

    def box(self, c, u, v, w3, h, wt, mat, col, taper=1.0, inset=None, bottom=True):
        """Caixa orientada (u,v,w3) com meias-dimensoes h; topo (w3+) escalado por taper."""
        c = V(c); u, v, w3 = V(u).normalized(), V(v).normalized(), V(w3).normalized()
        tu, tv = taper if isinstance(taper, tuple) else (taper, taper)
        r = []
        for s, a, b in ((-1, 1, 1), (1, tu, tv)):
            r.append([c + w3 * s * h[2] + u * x * h[0] * a + v * y * h[1] * b for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        return self.loft(r, wt, mat, col, cap0=bottom, cap1=True)

    def blade(self, O, d, t, p, st, w, mat, col, smooth=False, glow=None):
        """Lamina: estacoes (s, wL, wR, thick, center). secao hexagonal: gume, bisel, plano, bisel, gume.
        col=(face, bisel, gume). d = largura, t = comprimento, p = espessura."""
        rings = []
        for (s, l, r, th, c) in st:
            b = .52
            q = [(c - l, 0), (c - l * b, th), (c + r * b, th), (c + r, 0), (c + r * b, -th), (c - l * b, -th)]
            rings.append([O + t * s + d * x + p * y for x, y in q])
        cf, cb = col
        return self.loft(rings, w, mat, lambda i, j: cf if j in (1, 4) else cb, cap0=True, smooth=smooth)

    def add(self, o):
        n = len(self.v); self.v += [(V(a), dict(b), c) for a, b, c in o.v]
        self.f += [[[i + n for i in f[0]], *f[1:]] for f in o.f]; return self
    def mirrored(self):
        o = Part(); o.v = [(V((-a.x, a.y, a.z)), {swap_lr(k): x for k, x in b.items()}, c) for a, b, c in self.v]
        o.f = [[f[0][::-1], *f[1:]] for f in self.f]; return o
    def both(self): return Part().add(self).add(self.mirrored())
    def doubled(self, k=.55, off=.0):
        """Adiciona o avesso (materiais do jogo sao FrontSide)."""
        o = Part(); o.v = [(V(a), b, c) for a, b, c in self.v]
        o.f = [[f[0][::-1], f[1], mul(f[2], k), f[3], f[4]] for f in self.f]
        return Part().add(self).add(o)
    def xform(self, fn):
        self.v = [(fn(a), b, c) for a, b, c in self.v]; return self
    def tris(self): return sum(len(f[0]) - 2 for f in self.f)

    def bvh(self): return [v[0] for v in self.v], [f[0] for f in self.f]

_rng = random.Random(7)
_RAYS = []
for i in range(28):
    z = math.sqrt((i + .5) / 28); r = math.sqrt(1 - z * z); a = i * 2.399963
    _RAYS.append((r * math.cos(a), r * math.sin(a), z))

def bake(part, occluders, dist=.2, strength=.75, facing=True, seed=1, jitter=.035, grad=None):
    """Cor final por canto: base * sombra do vertice * AO (raycast) * direcao da face * variacao."""
    vs, fs = [], []
    for o in occluders:
        a, b = o.bvh(); n = len(vs); vs += a; fs += [[i + n for i in f] for f in b]
    tree = BVHTree.FromPolygons(vs, fs)
    rng = random.Random(seed); out = []
    vn = {}; cache = {}   # tecido (smooth): cor e normal por vertice, para soldar vertices no arquivo
    for idx, *_r in part.f:
        if _r[2]:
            q = [part.v[i][0] for i in idx]; n = V()
            for i in range(len(q)): n += (q[i] - q[0]).cross(q[(i + 1) % len(q)] - q[0])
            for i in idx: vn[i] = vn.get(i, V()) + n
    for idx, mat, col, smooth, ao in part.f:
        ps = [part.v[i][0] for i in idx]
        n = V()
        for i in range(len(ps)): n += (ps[i] - ps[0]).cross(ps[(i + 1) % len(ps)] - ps[0])
        n = n.normalized() if n.length > 1e-12 else V((0, 0, 1))
        cen = sum(ps, V()) / len(ps)
        j = 1 + rng.uniform(-jitter, jitter)
        face = (1.0 + .10 * n.z if n.z > 0 else 1.0 + .20 * n.z) if facing else 1
        t1 = n.orthogonal().normalized(); t2 = n.cross(t1); cs = []
        for i, p in zip(idx, ps):
            if smooth and (i, str(col)) in cache: cs.append(cache[i, str(col)]); continue
            if smooth:
                n = vn[i].normalized(); t1 = n.orthogonal().normalized(); t2 = n.cross(t1); j = 1
                face = 1.0 + (.10 if n.z > 0 else .20) * n.z if facing else 1
            k = part.v[i][2] * j
            if ao and mat != 'mat_glow':
                o = p.lerp(cen, .02 if smooth else .18) + n * .004; hit = 0.0
                for a, b, c in _RAYS:
                    h = tree.ray_cast(o, t1 * a + t2 * b + n * c, dist)
                    if h[0] is not None: hit += 1 - .6 * h[3] / dist
                occ = hit / len(_RAYS)
                k *= (1 - strength * occ) * face
                if grad: k *= grad(p)
            c = col(p) if callable(col) else col
            if ao and mat != 'mat_glow' and k < 1:  # sombra puxa para o frio
                cs.append((min(1, c[0] * k), min(1, c[1] * k ** .97), min(1, c[2] * k ** .88)))
            else: cs.append(mul(c, k))
            if smooth: cache[i, str(col)] = cs[-1]
        out.append(cs)
    return out

def cull(part, occluders=(), near=None):
    """Remove faces que nunca podem ser vistas (todos os raios do hemisferio batem em outra face da peca)."""
    vs, fs = [], []
    for o in (part, *occluders):
        a, b = o.bvh(); n = len(vs); vs += a; fs += [[i + n for i in f] for f in b]
    tree = BVHTree.FromPolygons(vs, fs); keep = []
    for f in part.f:
        ps = [part.v[i][0] for i in f[0]]; n = V(); cen = sum(ps, V()) / len(ps)
        for i in range(len(ps)): n += (ps[i] - ps[0]).cross(ps[(i + 1) % len(ps)] - ps[0])
        if n.length < 1e-9: continue
        n.normalize(); t1 = n.orthogonal().normalized(); t2 = n.cross(t1); vis = False
        for s in [cen] + [p.lerp(cen, .12) for p in ps]:
            for a, b, c in _RAYS:
                h = tree.ray_cast(s + n * .0015, t1 * a + t2 * b + n * c, near or 10)
                if h[0] is None: vis = True; break
            if vis: break
        if vis: keep.append(f)
    part.f = keep
    used = sorted({i for f in keep for i in f[0]}); m = {o: k for k, o in enumerate(used)}
    part.v = [part.v[i] for i in used]
    for f in keep: f[0] = [m[i] for i in f[0]]
    return part
