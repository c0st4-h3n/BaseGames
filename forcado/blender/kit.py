"""Kit de modelagem low-poly: malhas com UV que segue a forma, AO no Cycles,
pintura de textura em numpy, esqueleto, animação e exportação para JSON + PNG."""
import bpy, math, os, json, zlib
import numpy as np
from mathutils import Matrix, Vector, Euler, Quaternion
from PIL import Image
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get('SAIDA', os.path.join(HERE, '..', 'web', 'assets'))
BLEND = os.path.join(HERE, 'blend')
PHOTOS = os.environ.get('ACG_DIR', os.path.join(HERE, 'photos'))
os.makedirs(OUT, exist_ok=True); os.makedirs(BLEND, exist_ok=True)
V = lambda *a: np.array(a, float)
rad = math.radians

# ------------------------------------------------------------------ malhas
class Part:
    def __init__(s, name, verts, faces, uvs, size, bones, paint, res=1., angle=55, glow=0., dup=None, two=False, **kw):
        s.name, s.v, s.f, s.uv, s.size = name, np.array(verts, float), faces, uvs, size
        s.bones, s.paint, s.res, s.angle, s.glow, s.kw = bones, paint, res, angle, glow, kw
        s.dup = dup or [False] * len(faces)     # faces que reaproveitam a UV (não entram no bake)
        s.two = two                             # duplicar com normais invertidas (peças finas)

def _bone(b, i):
    b = b[i] if isinstance(b, (list, tuple)) else b
    return {b: 1.} if isinstance(b, str) else b

def loft(name, rings, n=10, bone='root', paint='flat', front=(0, -1, 0), shape=None, deform=None, arc=(0, 1), phase=0., **kw):
    """rings: (centro, rx, ry[, eixo][, inclinação]) de uma ponta à outra. u=0.5 aponta para `front`."""
    C = [V(*r[0]) for r in rings]; m = len(rings); front = V(*front)
    verts, idx, bones = [], [], []
    for i, r in enumerate(rings):
        T = V(*r[3]) if len(r) > 3 and r[3] is not None else C[min(i + 1, m - 1)] - C[max(i - 1, 0)]
        if np.linalg.norm(T) < 1e-6: T = V(0, 0, 1)
        T = T / np.linalg.norm(T)
        if T[2] < -1e-3 or (abs(T[2]) <= 1e-3 and C[-1][2] < C[0][2]): T = -T
        F = front - T * front.dot(T)
        if np.linalg.norm(F) < 1e-3: F = V(0, 0, 1) - T * T[2]
        F /= np.linalg.norm(F); X = np.cross(T, F)
        w = _bone(bone, i)
        if r[1] <= 1e-6:
            idx.append([len(verts)] * (n + 1)); verts.append(C[i]); bones.append(w); continue
        row = []
        cnt = n if arc == (0, 1) else n + 1
        for j in range(cnt):
            u = arc[0] + (arc[1] - arc[0]) * (j + phase) / n
            a = 2 * math.pi * (u - .5); k = shape(u, i / (m - 1)) if shape else 1.
            p = C[i] + X * r[1] * math.sin(a) * k + F * r[2] * math.cos(a) * k
            row.append(len(verts)); verts.append(p); bones.append(w)
        if cnt == n: row.append(row[0])
        idx.append(row)
    if deform: verts = [deform(V(*p)) for p in verts]
    L = [0.]
    for i in range(1, m):
        a, b = rings[i - 1], rings[i]
        L.append(L[-1] + math.hypot(np.linalg.norm(C[i] - C[i - 1]), ((a[1] + a[2]) - (b[1] + b[2])) / 2) + 1e-4)
    up = C[-1][2] >= C[0][2] - 1e-6
    vv = [(l / L[-1]) if up else 1 - l / L[-1] for l in L]
    faces, uvs = [], []
    P = np.array(verts); vote = 0.; closed = rings[0][1] <= 1e-6 and rings[-1][1] <= 1e-6
    for i in range(m - 1):
        for j in range(n):
            q = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]
            f = [idx[a][b] for a, b in q]; uv = [(b / n, vv[a]) for a, b in q]
            if idx[i][0] == idx[i][1]:   uv[0] = ((j + .5) / n, vv[i]); del f[1], uv[1]
            elif idx[i + 1][0] == idx[i + 1][1]: uv[2] = ((j + .5) / n, vv[i + 1]); del f[3], uv[3]
            faces.append(f); uvs.append(uv)
            c = P[f].mean(0); nn = np.cross(P[f[1]] - P[f[0]], P[f[2]] - P[f[0]]); vote += nn.dot(c - (P.mean(0) if closed else (C[i] + C[i + 1]) / 2))
    if (vote < 0) != bool(kw.get('inside')): faces = [f[::-1] for f in faces]; uvs = [u[::-1] for u in uvs]
    per = np.mean([math.pi * (r[1] + r[2]) for r in rings if r[1] > 1e-6]) * (arc[1] - arc[0])
    kw.pop('inside', None)
    return Part(name, verts, faces, uvs, (per, L[-1]), bones, paint, **kw)

def lathe(name, prof, at=(0, 0, 0), R=None, n=12, squash=1., **kw):
    """perfil [(raio, altura)]; R gira o eixo Z local para onde a peça aponta."""
    p = loft(name, [((0, 0, z), max(r, 0), max(r, 0) * squash, (0, 0, 1)) for r, z in prof], n=n, **kw)
    M = np.array(R.to_matrix() if hasattr(R, 'to_matrix') else R) if R is not None else np.eye(3)
    p.v = p.v @ M.T + V(*at); return p

def plate(name, outline, thick, at=(0, 0, 0), R=None, bone='root', paint='flat', bend=None, bevel=0., **kw):
    """contorno 2D (x, z) extrudado em y; frente voltada para -Y local. O verso reaproveita a UV."""
    o = np.array(outline, float); area = np.sum(o[:, 0] * np.roll(o[:, 1], -1) - np.roll(o[:, 0], -1) * o[:, 1])
    if area < 0: o = o[::-1]
    n = len(o); lo, hi = o.min(0), o.max(0); size = np.maximum(hi - lo, 1e-3); c = o.mean(0)
    oi = c + (o - c) * (1 - bevel)
    vs = [(x, -thick / 2, z) for x, z in oi] + [(x, thick / 2, z) for x, z in oi]
    uv0 = [tuple((p - lo) / size) for p in oi]; ins = [tuple((c + (p - c) * .93 - lo) / size) for p in oi]
    faces = [list(range(n)), list(range(2 * n - 1, n - 1, -1))] if thick > 0 else [list(range(n))]
    uvs = [uv0, [uv0[i - n] for i in range(2 * n - 1, n - 1, -1)]][:len(faces)]; dup = [False, True][:len(faces)]
    if thick > 0:
        for i in range(n):
            j = (i + 1) % n
            faces.append([i, i + n, j + n, j]); uvs.append([uv0[i], ins[i], ins[j], uv0[j]]); dup.append(True)
    v = np.array(vs, float)
    if bend: v = np.array([bend(V(*p)) for p in v])
    M = np.array(R.to_matrix() if hasattr(R, 'to_matrix') else R) if R is not None else np.eye(3)
    v = v @ M.T + V(*at)
    return Part(name, v, faces, uvs, tuple(size), [_bone(bone, 0)] * len(v), paint, dup=dup, **kw)

def grid(name, pts, bone='root', paint='flat', size=None, **kw):
    """grade [linhas][colunas] de pontos 3D; v cresce com as linhas."""
    P = np.array(pts, float); r, c = P.shape[:2]
    faces, uvs = [], []
    for i in range(r - 1):
        for j in range(c - 1):
            faces.append([i * c + j, i * c + j + 1, (i + 1) * c + j + 1, (i + 1) * c + j])
            uvs.append([(j / (c - 1), i / (r - 1)), ((j + 1) / (c - 1), i / (r - 1)), ((j + 1) / (c - 1), (i + 1) / (r - 1)), (j / (c - 1), (i + 1) / (r - 1))])
    if size is None:
        size = (np.linalg.norm(np.diff(P, axis=1), axis=2).sum(1).mean(), np.linalg.norm(np.diff(P, axis=0), axis=2).sum(0).mean())
    b = [_bone(bone, i) for i in range(r) for j in range(c)]
    return Part(name, P.reshape(-1, 3), faces, uvs, size, b, paint, **kw)

def eul(x=0, y=0, z=0, order='XYZ'): return np.array(Euler((rad(x), rad(y), rad(z)), order).to_matrix())
def xf(p, at=(0, 0, 0), R=None, s=1., pivot=(0, 0, 0)):
    M = np.eye(3) if R is None else np.array(R); p.v = (p.v - V(*pivot)) * s @ M.T + V(*pivot) + V(*at); return p
def mirror(p, name=None, swap=True):
    q = Part(name or p.name.replace('.R', '.L'), p.v * V(-1, 1, 1), [f[::-1] for f in p.f], [u[::-1] for u in p.uv], p.size,
             [{(k[:-1] + 'L' if swap and k.endswith('.R') else k): w for k, w in b.items()} for b in p.bones], p.paint, p.res, p.angle, p.glow, list(p.dup), p.two, **p.kw)
    return q

def hand(side, wrist, d, palm, bone, paint='skin', s=1., curl=(55, 70), n=4, thumb=True, spread=.0, long=1., **kw):
    """mão facetada: palma + dedos de dois segmentos. d = direção dos dedos, palm = para onde a palma olha."""
    d = V(*d) / np.linalg.norm(d); pm = V(*palm); pm = pm - d * pm.dot(d); pm /= np.linalg.norm(pm); sd = np.cross(d, pm)
    w = V(*wrist); parts = []; rs = kw.pop('res', 1.)
    parts.append(loft(f'palma.{side}', [(w - d * .015 * s, .036 * s, .03 * s, d), (w + d * .035 * s, .052 * s, .03 * s, d), (w + d * .095 * s, .056 * s, .027 * s, d), (w + d * .108 * s, .04 * s, .012 * s, d), (w + d * .11 * s, 0, 0, d)],
                      n=8, bone=bone, paint=paint, front=-pm, res=rs, **kw))
    for k in range(n):
        o = (k - (n - 1) / 2) / max(n - 1, 1) * 2
        b0 = w + d * (.092 - .01 * o * o) * s + sd * o * .04 * s
        dd = d + sd * o * spread; dd /= np.linalg.norm(dd)
        def turn(v, a): a = rad(a); return v * math.cos(a) + pm * math.sin(a)
        d1 = turn(dd, curl[0]); q = pm * math.cos(rad(curl[0])) - dd * math.sin(rad(curl[0]))
        a2 = rad(curl[1]); d2 = d1 * math.cos(a2) + q * math.sin(a2)
        l1, l2 = .052 * s * long, .046 * s * long; r = .0155 * s
        b1 = b0 + d1 * l1; b2 = b1 + d2 * l2
        parts.append(loft(f'dedo{k}.{side}', [(b0 - dd * .012 * s, r * 1.05, r * 1.1, dd), (b0 + d1 * l1 * .15, r * 1.12, r * 1.15, d1), (b1, r, r * 1.05, d1 + d2), (b2 - d2 * .01 * s, r * .8, r * .8, d2), (b2 + d2 * .006 * s, 0, 0, d2)],
                          n=5, bone=bone, paint=paint, front=-pm, res=.9 * rs, **kw))
    if thumb:
        t = sd * (1 if side == 'R' else -1); b0 = w + d * .03 * s + t * .042 * s
        d1 = d * .6 + t * .55 + pm * .55; d1 /= np.linalg.norm(d1); d2 = d * .75 - t * .15 + pm * .75; d2 /= np.linalg.norm(d2)
        b1 = b0 + d1 * .045 * s; b2 = b1 + d2 * .045 * s * long; r = .018 * s
        parts.append(loft(f'polegar.{side}', [(b0 - d1 * .02 * s, r, r, d1), (b0, r * 1.15, r * 1.15, d1), (b1, r, r, d1 + d2), (b2, r * .75, r * .75, d2), (b2 + d2 * .012 * s, 0, 0, d2)], n=5, bone=bone, paint=paint, front=-pm, res=.9 * rs, **kw))
    return parts

def mao_viva(side, wrist, d, palm, paint='skin', s=1., curl=(48, 52), pref='mao', **kw):
    """mão com dedos que abrem e fecham. Devolve (peças, ossos): mao, dedos (falange de baixo), pontas (de cima), polegar.
    Girar 'dedos' e 'pontas' em torno do eixo sd (d x palma) fecha a mão."""
    P = hand(side, wrist, d, palm, 'x', paint, s, curl, **kw); d = V(*d) / np.linalg.norm(d); pm = V(*palm); pm = pm - d * pm.dot(d); pm /= np.linalg.norm(pm); sd = np.cross(d, pm); w = V(*wrist)
    n = lambda k: f'{k}.{side}'; b0 = w + d * .09 * s; b1 = b0 + (d * math.cos(rad(curl[0])) + pm * math.sin(rad(curl[0]))) * .052 * s * kw.get('long', 1.); t0 = w + d * .03 * s + sd * (1 if side == 'R' else -1) * .042 * s
    for p in P:
        if p.name.startswith('palma'): p.bones = [{n(pref): 1.} for _ in p.v]
        elif p.name.startswith('polegar'): p.bones = [{n('polegar'): 1.} for _ in p.v]
        else:
            k = len(p.v); r = max(1, (k - 1) // 4) if (k - 1) % 5 == 0 else k // 5; p.bones = []
            for v in p.v: q = (v - b0).dot(d * math.cos(rad(curl[0])) + pm * math.sin(rad(curl[0]))) / (.052 * s); p.bones.append({n(pref): .5, n('dedos'): .5} if q < .1 else {n('dedos'): 1.} if q < .8 else {n('dedos'): .5, n('pontas'): .5} if (v - b1).dot(pm * math.cos(rad(curl[0])) - d * math.sin(rad(curl[0]))) < .012 * s else {n('pontas'): 1.})
    return P, [(n(pref), None, tuple(w), tuple(b0)), (n('dedos'), n(pref), tuple(b0), tuple(b1)), (n('pontas'), n('dedos'), tuple(b1), tuple(b1 + pm * .04 * s)), (n('polegar'), n(pref), tuple(t0), tuple(t0 + d * .05 * s))]

# ------------------------------------------------------------------ ruído e fotos
_tab = np.random.default_rng(7).random(4096)
def vnoise(p):
    i = np.floor(p).astype(np.int64); f = p - i; f = f * f * (3 - 2 * f)
    def h(a, b, c): return _tab[((a * 73856093) ^ (b * 19349663) ^ (c * 83492791)) & 4095]
    r = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (f[..., 0] if dx else 1 - f[..., 0]) * (f[..., 1] if dy else 1 - f[..., 1]) * (f[..., 2] if dz else 1 - f[..., 2])
                r = r + w * h(i[..., 0] + dx, i[..., 1] + dy, i[..., 2] + dz)
    return r
def fbm(p, o=4, g=.5):
    a, t, s = 1., 0., 0.
    for k in range(o): s = s + a * vnoise(p * 2.03 ** k + k * 17.3); t += a; a *= g
    return s / t
_ph = {}
def photo_map(pid, kind='Color', blur=0):
    k = (pid, kind, blur)
    if k not in _ph:
        im = Image.open(os.path.join(PHOTOS, pid, f'{pid}_1K-JPG_{kind}.jpg')).convert('RGB').resize((512, 512), Image.LANCZOS)
        a = np.asarray(im, float) / 255
        _ph[k] = ndi.gaussian_filter(a, (blur, blur, 0), mode='wrap') if blur else a
    return _ph[k]
def samp(a, s, t):
    h, w = a.shape[:2]; x = (s % 1) * w - .5; y = (-t % 1) * h - .5
    x0 = np.floor(x).astype(int); y0 = np.floor(y).astype(int); fx = (x - x0)[..., None]; fy = (y - y0)[..., None]
    g = lambda i, j: a[i % h, j % w]
    return (g(y0, x0) * (1 - fx) + g(y0, x0 + 1) * fx) * (1 - fy) + (g(y0 + 1, x0) * (1 - fx) + g(y0 + 1, x0 + 1) * fx) * fy
lum = lambda c: c @ np.array([.3, .59, .11])
def sm(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, t):
    a, b, t = np.asarray(a, float), np.asarray(b, float), np.asarray(t, float)
    if t.ndim and (a.ndim and a.shape[-1] == 3 or b.ndim and b.shape[-1] == 3) and t.shape[-1] != 1 and t.ndim < max(a.ndim, b.ndim, t.ndim + (max(a.ndim, b.ndim) == 1)): t = t[..., None]
    return a * (1 - t) + b * t
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255.
def poly_sd(px, py, pts):
    """distância com sinal a um polígono (negativa dentro)."""
    pts = np.array(pts, float); d = np.full(px.shape, 1e9); s = np.ones(px.shape)
    for i in range(len(pts)):
        a, b = pts[i], pts[i - 1]; ex, ey = b - a; wx, wy = px - a[0], py - a[1]
        t = np.clip((wx * ex + wy * ey) / (ex * ex + ey * ey), 0, 1); d = np.minimum(d, np.hypot(wx - ex * t, wy - ey * t))
        c1, c2, c3 = py >= a[1], py < b[1], ex * wy > ey * wx
        s = np.where((c1 & c2 & c3) | (~c1 & ~c2 & ~c3), -s, s)
    return d * s

class Tx:
    """Texels de uma peça. u,v no recorte; s,t em metros; p posição; n normal; ao oclusão do Cycles."""
    def __init__(c, u, v, size, p, n, ao, part):
        c.u, c.v, c.p, c.n, c.ao, c.part = u, v, p, n, ao, part; c.w, c.h = size; c.s, c.t = u * size[0], v * size[1]
        c.x, c.y, c.z = p.T; c.H = np.zeros(len(u)); c.C = np.ones((len(u), 3)) * .5; c.off = (zlib.crc32(part.name.encode()) % 97) / 9.7
    def noise(c, f=(8, 8, 8), o=4, seed=0): return fbm(c.p * np.array(f if np.ndim(f) else (f,) * 3) + seed + 40, o)
    def streak(c, fu, fv, o=3, seed=0):      # veios que correm ao longo da peça
        a = 2 * math.pi * c.u; r = fu * c.w / (2 * math.pi)
        return fbm(np.stack([np.cos(a) * r, np.sin(a) * r, c.t * fv], -1) + 50 + seed + c.off, o)
    def photo(c, pid, scale=1., rot=False, blur=0, kind='Color'):
        s, t = (c.t, c.s) if rot else (c.s, c.t); return samp(photo_map(pid, kind, blur), s * scale + c.off, t * scale + c.off * .7)
    def detail(c, pid, scale=1., k=1., rot=False, blur=0):
        """textura fotográfica só como variação de luz em torno de 1"""
        l = lum(c.photo(pid, scale, rot, blur)); m = photo_map(pid, 'Color', blur); mu = lum(m).mean(); sd = lum(m).std() + 1e-3
        return np.clip(1 + (l - mu) / sd * .22 * k, .1, 2.2)
    def col(c, a, b=None, t=None): c.C = np.tile(a, (len(c.u), 1)) if b is None else mix(np.tile(a, (len(c.u), 1)), np.tile(b, (len(c.u), 1)), np.clip(t, 0, 1))
    def mul(c, k): c.C = c.C * (np.asarray(k)[:, None] if np.ndim(k) == 1 else k)
    def over(c, colr, a): c.C = mix(c.C, np.broadcast_to(colr, c.C.shape), np.clip(a, 0, 1))
    def dark(c, m, k=1.): c.mul(1 - np.clip(m, 0, 1) * k)
    def rivets(c, us, vs, r=.012, k=1.):
        for u in us:
            for v in vs:
                d = np.hypot(((c.u - u + .5) % 1 - .5) * c.w, (c.v - v) * c.h); b = np.clip(1 - (d / r) ** 2, 0, 1)
                c.H += .006 * np.sqrt(b) * k; c.dark(sm(r * 1.9, r * .9, d) * (d > r * .8), .55)
    def cells(c, cw, ch, stag=.5, jit=0.):
        """fileiras deslocadas; devolve coordenadas locais (-1..1), identidade aleatória"""
        nrow = c.h / ch; row = np.floor(c.t / ch); ncol = max(1, round(c.w / cw)); x = c.u * ncol + (row % 2) * stag; colm = np.floor(x) % ncol
        rid = _tab[((row.astype(int) * 131 + colm.astype(int) * 37 + 11) & 4095)]
        return (x % 1) * 2 - 1, (c.t / ch % 1) * 2 - 1, rid, row

PAINT = {}
def painter(f): PAINT[f.__name__] = f; return f
@painter
def flat(c, color='#808080'): c.col(rgb(color)); c.mul(.8 + .4 * c.noise(20))

# ------------------------------------------------------------------ montagem
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = 48; s.render.threads_mode = 'AUTO'
    w = bpy.data.worlds.new('mundo'); s.world = w; w.light_settings.distance = .35; return s

def pack(sizes, pad):
    """prateleiras: maior densidade que cabe em 1x1"""
    order = sorted(range(len(sizes)), key=lambda i: -sizes[i][1])
    def attempt(k):
        x = y = pad; row = 0; pos = {}
        for i in order:
            w, h = sizes[i][0] * k, sizes[i][1] * k
            if w > 1 - 2 * pad: return None
            if x + w + pad > 1: x = pad; y += row + pad; row = 0
            if y + h + pad > 1: return None
            pos[i] = (x, y, w, h); x += w + pad; row = max(row, h)
        return pos
    lo, hi = 0., 20.
    for _ in range(40):
        m = (lo + hi) / 2
        if attempt(m): lo = m
        else: hi = m
    return attempt(lo), lo

def tone(c, m, expo, k):
    c = c * expo / max(lum(c)[m].mean(), 1e-3); c = expo * (np.clip(c, 0, 8) / expo) ** k; return np.where(c > .36, .36 + (1 - np.exp(-(c - .36) / .34)) * .36, c)

def build(name, parts, bones=None, size=512, relief=1., ao_pow=1.2, top=.34, contrast=1.04, expo=.215, soft=.75, anims=None, ao_dist=.35, sky=True, ground=True):
    sc = reset(); sc.world.light_settings.distance = ao_dist
    R = size * 2; ex = []
    for p in parts:
        ex.append(p)
        if p.two:
            fn = np.zeros_like(p.v)
            for f in p.f:
                nn = np.cross(p.v[f[1]] - p.v[f[0]], p.v[f[2]] - p.v[f[0]]); fn[f] += nn / (np.linalg.norm(nn) + 1e-9)
            q = Part(p.name + '_v', p.v - fn / (np.linalg.norm(fn, axis=1, keepdims=True) + 1e-9) * .007, [f[::-1] for f in p.f], [u[::-1] for u in p.uv], p.size, p.bones, p.paint, p.res, p.angle, p.glow, [True] * len(p.f), **p.kw); q.share = p; ex.append(q)
    own = [p for p in ex if not hasattr(p, 'share')]
    pos, dens = pack([(p.size[0] * p.res, p.size[1] * p.res) for p in own], 5 / R * 1.6)
    rect = {id(p): pos[i] for i, p in enumerate(own)}
    verts, faces, uvb, uvk, fpart = [], [], [], [], []; off = 0
    for k, p in enumerate(ex):
        x, y, w, h = rect[id(getattr(p, 'share', p))]
        for f, uv, d in zip(p.f, p.uv, p.dup):
            faces.append([i + off for i in f]); fpart.append(k); g = [(x + u * w, y + v * h) for u, v in uv]; uvb += g; uvk += [(-9, -9)] * len(g) if d else g
        verts += p.v.tolist(); off += len(p.v)
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces)
    l1 = me.uv_layers.new(name='UVMap'); l2 = me.uv_layers.new(name='bake')
    l1.data.foreach_set('uv', np.array(uvb).ravel()); l2.data.foreach_set('uv', np.array(uvk).ravel())
    ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob); bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    # arestas vivas por peça
    me.shade_smooth() if hasattr(me, 'shade_smooth') else None
    for pl in me.polygons: pl.use_smooth = True
    ek = {tuple(sorted(e.vertices)): e.index for e in me.edges}; ef = {}
    for pl in me.polygons:
        for e in pl.edge_keys: ef.setdefault(tuple(sorted(e)), []).append(pl.index)
    sharp = np.zeros(len(me.edges), bool)
    for e, fs in ef.items():
        if len(fs) == 2:
            a = me.polygons[fs[0]].normal.angle(me.polygons[fs[1]].normal, 0); sharp[ek[e]] = a > rad(ex[fpart[fs[0]]].angle)
    at = me.attributes.new('sharp_edge', 'BOOLEAN', 'EDGE'); at.data.foreach_set('value', sharp); me.update()
    # ---- AO no Cycles
    img = bpy.data.images.new(name + '_ao', R // 2, R // 2, float_buffer=True); mat = bpy.data.materials.new(name); mat.use_nodes = True
    nd = mat.node_tree.nodes.new('ShaderNodeTexImage'); nd.image = img; mat.node_tree.nodes.active = nd; me.materials.append(mat)
    me.uv_layers.active = me.uv_layers['bake']; me.uv_layers['bake'].active_render = True
    gnd = None
    if ground:
        gm = bpy.data.meshes.new('chao'); gm.from_pydata([(-4, -4, 0), (4, -4, 0), (4, 4, 0), (-4, 4, 0)], [], [(0, 1, 2, 3)]); gnd = bpy.data.objects.new('chao', gm); sc.collection.objects.link(gnd)
    bpy.ops.object.bake(type='AO', margin=6, use_clear=True)
    a = np.array(img.pixels[:]).reshape(R // 2, R // 2, 4)[..., 0]; a = ndi.zoom(a, 2, order=1)
    if gnd: bpy.data.objects.remove(gnd)
    # ---- texels
    me.calc_loop_triangles(); nl = len(me.loops); vi = np.zeros(nl, int); me.loops.foreach_get('vertex_index', vi)
    vc = np.array(verts); cn = np.zeros(nl * 3); me.corner_normals.foreach_get('vector', cn); cn = cn.reshape(-1, 3)
    tl = np.array([t.loops[:] for t in me.loop_triangles]); tp = np.array([t.polygon_index for t in me.loop_triangles]); fpart = np.array(fpart); uvb = np.array(uvb)
    dupf = np.array([d for p in ex for d in p.dup])
    pid = np.full((R, R), -1); PP = np.zeros((R, R, 3)); NN = np.zeros((R, R, 3)); UV = np.zeros((R, R, 2))
    for tri, pi in zip(tl, tp):
        if dupf[pi]: continue
        q = uvb[tri] * R; lo = np.maximum(np.floor(q.min(0) - 1), 0).astype(int); hi = np.minimum(np.ceil(q.max(0) + 1), R - 1).astype(int)
        X, Y = np.meshgrid(np.arange(lo[0], hi[0] + 1) + .5, np.arange(lo[1], hi[1] + 1) + .5)
        d = (q[1, 1] - q[2, 1]) * (q[0, 0] - q[2, 0]) + (q[2, 0] - q[1, 0]) * (q[0, 1] - q[2, 1])
        if abs(d) < 1e-9: continue
        l0 = ((q[1, 1] - q[2, 1]) * (X - q[2, 0]) + (q[2, 0] - q[1, 0]) * (Y - q[2, 1])) / d; l1_ = ((q[2, 1] - q[0, 1]) * (X - q[2, 0]) + (q[0, 0] - q[2, 0]) * (Y - q[2, 1])) / d; l2_ = 1 - l0 - l1_
        ins = (l0 >= -.02) & (l1_ >= -.02) & (l2_ >= -.02)
        if not ins.any(): continue
        yy, xx = Y[ins].astype(int), X[ins].astype(int); L = np.stack([l0[ins], l1_[ins], l2_[ins]], -1)
        pid[yy, xx] = fpart[pi]; PP[yy, xx] = L @ vc[vi[tri]]; NN[yy, xx] = L @ cn[tri]; UV[yy, xx] = L @ uvb[tri]
    col = np.zeros((R, R, 3)); H = np.zeros((R, R)); lit = np.ones((R, R)); LV = {}
    for k, p in enumerate(ex):
        if getattr(p, 'ao', None) is not None: a[pid == k] = p.ao                    # peça que só aparece com a boca aberta: a oclusão de boca fechada seria preta
    for k, p in enumerate(ex):
        if hasattr(p, 'share'): continue
        m = pid == k
        if not m.any(): continue
        x, y, w, h = rect[id(p)]; nn = NN[m]; nn /= np.linalg.norm(nn, axis=1, keepdims=True) + 1e-9
        c = Tx((UV[m][:, 0] - x) / w, (UV[m][:, 1] - y) / h, p.size, PP[m], nn, a[m], p); kw = dict(p.kw); lv = kw.pop('lv', 1.); PAINT[p.paint](c, **kw); LV[k] = lv
        col[m] = c.C; H[m] = c.H; lit[m] = 0 if p.glow else 1
    far, ix = ndi.distance_transform_edt(pid < 0, return_indices=True)
    H = H[ix[0], ix[1]]; col = col[ix[0], ix[1]]; NZ = NN[..., 2][ix[0], ix[1]]; a = a[ix[0], ix[1]]; lit = lit[ix[0], ix[1]]
    # luz pintada: relevo iluminado de cima, fundo das reentrâncias escuro, AO, topo mais claro
    px = dens / 1. * R / 1.  # px por metro
    gy, gx = np.gradient(ndi.gaussian_filter(H, .8)); sl = np.clip((-gy * 1. + gx * -.35) * px * 1.1 * relief, -1.2, 1.2)
    cav = np.clip((H - ndi.gaussian_filter(H, 7)) * 90 * relief, -.6, .5)
    sh = (1 + sl * .75) * (1 + cav) * np.clip(a, .02, 1) ** ao_pow * (1 - top + top * (NZ * .5 + .5) * 2)
    sh = np.where(lit > 0, sh, 1.)
    for i_, lv in LV.items():        # nivela cada peça para nenhuma virar borrão preto nem estourar
        m = pid == i_
        if not ex[i_].glow: mu = (lum(col[m]) * np.clip(sh[m], .02, 2.6)).mean(); sh[m] *= np.clip((expo * lv / max(mu, 1e-3)) ** .72, .3, 4.)
    fin = col * np.clip(sh, 0.02, 2.6)[..., None]; g = lum(fin)[..., None]
    fin = np.where(lit[..., None] > 0, tone(fin, (pid >= 0) & (lit > 0), expo, contrast), np.clip(fin, 0, 1))
    fin = ndi.gaussian_filter(fin, (soft, soft, 0))
    im = Image.fromarray((fin[::-1] * 255).astype(np.uint8)).resize((size, size), Image.BOX); im.save(os.path.join(OUT, name + '.png'))
    im.convert('RGB').save(os.path.join(OUT, name + '.jpg'), quality=90, subsampling=0); os.remove(os.path.join(OUT, name + '.png'))
    # material visível no .blend
    ti = bpy.data.images.load(os.path.join(OUT, name + '.jpg')); ti.pack(); nd.image = ti; me.uv_layers.active = me.uv_layers['UVMap']; me.uv_layers['UVMap'].active_render = True
    mat.node_tree.links.new(nd.outputs[0], mat.node_tree.nodes['Principled BSDF'].inputs['Base Color']); mat.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 1
    # ---- pesos, armadura
    vb = [b for p in ex for b in p.bones]; bn = [b[0] for b in bones] if bones else []; arm = None
    if bones:
        ad = bpy.data.armatures.new(name + '_rig'); arm = bpy.data.objects.new(name + '_rig', ad); sc.collection.objects.link(arm); bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT')
        for b, par, h, t in bones:
            e = ad.edit_bones.new(b); e.head, e.tail = h, t
            if par: e.parent = ad.edit_bones[par]
        bpy.ops.object.mode_set(mode='OBJECT')
        for b in bn: ob.vertex_groups.new(name=b)
        for i, w in enumerate(vb):
            for b, x in w.items(): ob.vertex_groups[b].add([i], x, 'REPLACE')
        ob.parent = arm; ob.modifiers.new('Armature', 'ARMATURE').object = arm
    # ---- exportação (eixos do three: x, z, -y)
    cv = lambda q: (q[0], q[2], -q[1]); gl = np.array([p.glow for p in ex]); key = {}; out = dict(p=[], n=[], uv=[], g=[], i=[], j=[], w=[])
    for tri, pi in zip(tl, tp):
        for l in tri:
            q, n_, u_ = vc[vi[l]], cn[l], uvb[l]; g_ = gl[fpart[pi]]; kk = (vi[l], tuple(np.round(n_, 2)), tuple(np.round(u_, 4)), g_)
            if kk not in key:
                key[kk] = len(key); out['p'] += [round(float(x), 4) for x in cv(q)]; out['n'] += [round(float(x), 3) for x in cv(n_)]; out['uv'] += [round(float(x), 4) for x in u_]; out['g'].append(float(g_))
                if bones:
                    ws = sorted(vb[vi[l]].items(), key=lambda t: -t[1])[:2]; tt = sum(x for _, x in ws); ws += [(ws[0][0], 0.)] * (2 - len(ws))
                    out['j'] += [bn.index(b) for b, _ in ws]; out['w'] += [round(x / tt, 3) for _, x in ws]
            out['i'].append(key[kk])
    out['tris'] = len(tl)
    mf = exporta_morfos(ex, vc, tl, vi, cn, key)
    if mf: out['morfos'] = mf
    if bones:
        hd = {b: h for b, _, h, _ in bones}
        out['bones'] = [[b, bn.index(par) if par else -1, [round(float(x), 4) for x in cv(hd[b])]] for b, par, h, t in bones]
        out['anims'] = bake_anims(arm, bones, anims or {}, sc)
    json.dump(out, open(os.path.join(OUT, name + '.json'), 'w'), separators=(',', ':'))
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BLEND, name + '.blend'), compress=True)
    print(f'## {name}: {len(tl)} tris, {len(key)} verts, {size}px, {dens * size:.0f} px/m', flush=True)

def exporta_morfos(ex, vc, tl, vi, cn, key):
    """caretas: Part.m = {nome: deslocamento de cada vértice da peça, em metros}. Vira {nome: {i, d, n}} no JSON: índices (em diferenças), posição em décimos de milímetro e normal em 1/50,
    já nos eixos do jogo. Quem soma é web/rosto.js, antes do esqueleto. A normal gira com a pele, então ruga e bico pegam a luz."""
    D, off = {}, 0
    for p in ex:
        for nm, d in getattr(getattr(p, 'share', p), 'm', {}).items(): D.setdefault(nm, np.zeros((len(vc), 3)))[off:off + len(p.v)] = d
        off += len(p.v)
    if not D: return None
    F = vi[tl]; ch = list(key); vk = np.array([k[0] for k in ch]); nk = np.array([k[1] for k in ch], float); cv = lambda a: np.stack([a[:, 0], a[:, 2], -a[:, 1]], 1); res = {}
    def nor(P): f = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); n = np.zeros_like(P); [np.add.at(n, F[:, k], f) for k in range(3)]; return n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)
    n0 = nor(vc)
    for nm, d in D.items():
        n1 = nor(vc + d); ax = np.cross(n0, n1); c = np.clip((n0 * n1).sum(1), -.5, 1)[:, None]; ax, c = ax[vk], c[vk]; r = nk * c + np.cross(ax, nk) + ax * (ax * nk).sum(1, keepdims=True) / (1 + c); dn = np.round(cv(r - nk) * 50).astype(int); dp = np.round(cv(d[vk]) * 1e4).astype(int)
        i = np.where(np.abs(dp).max(1) > 1)[0]
        if len(i): res[nm] = dict(i=np.diff(i, prepend=0).tolist(), d=dp[i].ravel().tolist(), n=dn[i].ravel().tolist())
    print('## morfos: ' + ' '.join(f"{k}:{len(v['i'])}" for k, v in res.items()), flush=True); return res

def rot3(e):
    """rotação de pose: graus (x, y, z) nos eixos do personagem ou matriz 3x3 pronta"""
    return e if isinstance(e, np.ndarray) and e.shape == (3, 3) else np.array(Euler([rad(float(x)) for x in e], 'XYZ').to_matrix())
def bake_anims(arm, bones, anims, sc, fps=24):
    """anims: nome -> (duração em s, laço, função, {metadados}). função(t em s) -> (poses, raiz).
    Aceita também o formato antigo: lista de chaves normalizadas. Viram Actions no .blend e trilhas no JSON."""
    sc.render.fps = fps; res = {}; arm.animation_data_create(); rest = {b[0]: arm.data.bones[b[0]].matrix_local.to_3x3() for b in bones}
    for nm, an in anims.items():
        dur, loop, src = an[:3]; meta = an[3] if len(an) > 3 else {}
        act = bpy.data.actions.new(f'{arm.name[:-4]}_{nm}'); act.use_fake_user = True; arm.animation_data.action = act
        N = max(2, int(round(dur * fps))); tr = {b[0]: [] for b in bones}; rt = []; ant = {}
        for f in range(N + 1):
            t = f / N; pose, root = src(t * dur) if callable(src) else keyed(src, t)
            for b in bones:
                pb = arm.pose.bones[b[0]]; q = Matrix(rot3(pose.get(b[0], (0, 0, 0))).tolist()).to_quaternion()
                if b[0] in ant and q.dot(ant[b[0]]) < 0: q.negate()
                ant[b[0]] = q.copy(); B = rest[b[0]]; pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (B.inverted() @ q.to_matrix() @ B).to_quaternion(); pb.keyframe_insert('rotation_quaternion', frame=f + 1)
                tr[b[0]].append([q.x, q.z, -q.y, q.w])
            r0 = arm.pose.bones[bones[0][0]]; r0.location = rest[bones[0][0]].inverted() @ Vector(root); r0.keyframe_insert('location', frame=f + 1)
            rt.append([root[0], root[2], -root[1]])
        tracks = {}
        for k, (b, q) in enumerate(tr.items()):
            q = np.array(q)
            if np.abs(q[:, :3]).max() > 1e-3: tracks[k] = [int(round(float(x) * 2000)) for x in q.ravel()]
        res[nm] = dict(n=N, d=round(dur, 4), loop=int(loop), q=tracks, s=.001, r=[int(round(float(x) * 1000)) for x in np.array(rt).ravel()], **meta)
    for pb in arm.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
    return res

def keyed(keys, t):
    ks = [k if len(k) > 2 else (*k, (0, 0, 0)) for k in keys]
    for a, b in zip(ks, ks[1:]):
        if t <= b[0] + 1e-9:
            x = (t - a[0]) / max(b[0] - a[0], 1e-6); x = x * x * (3 - 2 * x); names = set(a[1]) | set(b[1])
            return {n: tuple(np.array(a[1].get(n, (0, 0, 0)), float) * (1 - x) + np.array(b[1].get(n, (0, 0, 0)), float) * x) for n in names}, tuple(np.array(a[2], float) * (1 - x) + np.array(b[2], float) * x)
    return ks[-1][1], ks[-1][2]

def humanoid(hip=.92, chest=1.2, neck=1.52, head=1.6, sh=(.27, 0, 1.44), el=(.36, .02, 1.16), wr=(.34, -.2, .98), elL=None, wrL=None, legx=.12, knee=.5, extra=()):
    """ossos na pose de repouso; .R é o lado direito do personagem (x negativo)."""
    f = lambda p: (-p[0], p[1], p[2]); elL = elL or el; wrL = wrL or wr
    b = [('root', None, (0, 0, 0), (0, 0, .2)), ('hips', 'root', (0, 0, hip), (0, 0, hip + .12)), ('chest', 'hips', (0, 0, chest), (0, 0, neck)), ('head', 'chest', (0, 0, head), (0, 0, head + .3)),
         ('arm.R', 'chest', f(sh), f(el)), ('fore.R', 'arm.R', f(el), f(wr)), ('hand.R', 'fore.R', f(wr), tuple(V(*f(wr)) + (V(*f(wr)) - V(*f(el))) * .3)),
         ('arm.L', 'chest', sh, elL), ('fore.L', 'arm.L', elL, wrL), ('hand.L', 'fore.L', wrL, tuple(V(*wrL) + (V(*wrL) - V(*elL)) * .3))]
    for s, k in (('.R', -1), ('.L', 1)):
        b += [('thigh' + s, 'hips', (k * legx, 0, hip - .04), (k * legx, 0, knee)), ('shin' + s, 'thigh' + s, (k * legx, 0, knee), (k * legx, .02, .1)), ('foot' + s, 'shin' + s, (k * legx, .02, .1), (k * legx, -.15, .03))]
    return b + list(extra)

# ------------------------------------------------------------------ ajudas
def zto(d):
    """rotação que leva +Z para a direção d"""
    return np.array(Vector((0, 0, 1)).rotation_difference(Vector(d)).to_matrix())
def lid(name, at, d, r, bone, paint, tilt=0., cut=.45, n=8, **kw):
    """pálpebra: meia casca sobre o olho, inclinada para franzir"""
    d = V(*d) / np.linalg.norm(d); M = zto(d); up = V(0, 0, 1) - d * d[2]; up /= np.linalg.norm(up); sd = np.cross(up, d); c, s = math.cos(rad(tilt)), math.sin(rad(tilt)); up, sd = up * c + sd * s, sd * c - up * s
    rows = [[V(*at) + r * 1.13 * (d * math.sin(b) + (up * math.sin(a) + sd * math.cos(a)) * math.cos(b)) for a in np.linspace(-.12, math.pi + .12, n + 1)] for b in (-.25, .3, .75)]
    rows.append([V(*at) + r * (1.2 * d * .86 + up * (cut * 1.05 - .1 * math.cos(a) ** 2) + sd * math.cos(a) * .86) for a in np.linspace(-.12, math.pi + .12, n + 1)])
    return grid(name, rows, bone=bone, paint=paint, two=True, res=1.1, **kw)
def eye(name, at, d, r, bone, cols, slit=0., n=10, flat_=1., glow=1., **kw):
    return lathe(name, [(r, 0), (r * .93, r * .36 * flat_), (r * .7, r * .7 * flat_), (r * .37, r * .92 * flat_), (0, r * flat_)], at=at, R=zto(d), n=n, bone=bone, paint='iris', cols=cols, slit=slit, glow=glow, res=1.6, **kw)
@painter
def iris(c, cols, slit):
    d = 1 - c.v; a = 2 * math.pi * c.u; c.col(rgb(cols[1]), rgb(cols[0]), sm(.72, .15, d)); c.mul(.75 + .5 * fbm(np.stack([np.cos(a) * 5, np.sin(a) * 5, d * 2], -1), 3)); c.dark(sm(.62, .95, d), .92)
    r = d * np.sqrt(np.cos(a) ** 2 * (1 - slit * .55) + np.sin(a) ** 2 * (1 + slit * 6)); c.dark(sm(.27, .17, r), .97); c.over(V(1, 1, 1), sm(.09, .04, np.hypot(d * np.sin(a) - .16, d * np.cos(a) + .2)) * .8)
def weigh(p, f): p.bones = [f(v) for v in p.v]; return p
def skirt(z1=.95, z0=.1, k=.85):
    def f(v):
        t = min(1, max(0, (z1 - v[2]) / (z1 - z0))) * k * min(1, abs(v[0]) / .16); return {'hips': 1 - t, 'thigh.' + ('L' if v[0] > 0 else 'R'): t} if t > 1e-3 else {'hips': 1.}
    return f
def grip(side, pole, pd, bone, paint='skin', s=1., palm=None, **kw):
    """mão fechada em torno de um cabo que passa por `pole` na direção pd; devolve (peças, pulso)"""
    k = 1 if side == 'R' else -1; pm = V(k, 0, 0) if palm is None else V(*palm); d = np.cross(pm, V(*pd)) ; d = d if d[1] < 0 else -d; d /= np.linalg.norm(d)
    w = V(*pole) - d * .1 * s - pm * .043 * s; return hand(side, w, d, pm, bone, paint, s, curl=(82, 98), **kw), w
S_ = lambda t, k=1, p=0: math.sin(2 * math.pi * (t * k + p))
