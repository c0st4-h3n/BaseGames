"""Biblioteca de construção de props (env). Geometria em Python puro -> bpy só para montar malha e exportar.
Convenção: Z para cima, frente em -Y. Cor por canto = base x variação x gradiente x AO (raios) + luz derramada pelos brilhos."""
import bpy, math, random, zlib, contextlib
from mathutils import Vector, Matrix, Euler, noise
from mathutils.bvhtree import BVHTree
import bmesh

V = Vector
pi = math.pi
sin, cos = math.sin, math.cos


def lerp(a, b, t): return a + (b - a) * t
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def mixc(a, b, t): return tuple(lerp(x, y, t) for x, y in zip(a, b))
def mul(c, k): return tuple(x * k for x in c)
def smooth(a, b, x):
    t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t)


# ---- paleta v2 (sRGB): preto, ouro e sangue. Carvões com borda clara; nada de verde/azul/roxo
STONE = (.315, .303, .318); STONE_L = (.45, .43, .43); STONE_D = (.225, .216, .232); OBS = (.175, .165, .182)
WOOD = (.25, .215, .20); WOOD_D = (.17, .15, .148); WOOD_L = (.34, .295, .27)
SLATE = (.255, .247, .268)
CRIM = (.62, .055, .075); CRIM_D = (.34, .03, .05); GOLD = (.90, .64, .24); GOLD_D = (.56, .345, .125); BONE = (.82, .775, .70); BONE_D = (.56, .52, .475)
IRON = (.20, .195, .21); IRON_L = (.34, .33, .345); STEEL = (.62, .60, .60); LEATHER = (.26, .20, .18)
ASH = (.50, .475, .47); MOSS = (.36, .335, .33); MOSS_C = (.30, .25, .25); HAY = (.62, .56, .47)
BARK = (.20, .185, .195); BARK_L = (.36, .335, .34); DEADW = (.60, .55, .50)
G_PALE = (1., .94, .70); G_GOLD = (1., .74, .24); G_AMB = (1., .52, .10); G_DEEP = (.78, .30, .04)
G_BLOOD = (.98, .045, .05); G_BLD2 = (1., .26, .16); G_BLK = (.05, .035, .04)
G_YEL = G_PALE; G_ORG = G_AMB; G_RED = G_BLOOD

REG = []


def samples(P, n):
    """malha de pontos sobre a face (para decidir se ela está enterrada)"""
    A, B, C, D = (P[0], P[1], P[2], P[3]) if len(P) > 3 else (P[0], P[1], P[2], P[2])
    e = [.03, .2, .4, .6, .8, .97]
    for u in e:
        for v in e:
            q = A.lerp(B, u).lerp(D.lerp(C, u), v); yield q + n * .012; yield q + n * .07
    if len(P) > 4:
        c = sum(P, V((0, 0, 0))) / len(P)
        for p in P:
            yield p.lerp(c, .1) + n * .012; yield p.lerp(c, .5) + n * .012


class Prop:
    def __init__(s, name, moss=0., ash=0., moss_col=MOSS, grad=(.72, 1.08), jit=.055, ao=1.6, ao_k=.6, spill=.55, ground=True, gain=1.36):
        s.name = name; s.r = random.Random(zlib.crc32(name.encode())); s.F = []; s.M = Matrix(); s.L = []
        s.moss, s.ash, s.moss_col, s.grad, s.jit, s.ao, s.ao_k, s.spill, s.ground, s.gain = moss, ash, moss_col, grad, jit, ao, ao_k, spill, ground, gain
        REG.append(s)

    # ---- transformações
    @contextlib.contextmanager
    def at(s, loc=(0, 0, 0), yaw=0., rot=None, sc=1.):
        o = s.M
        R = Euler(rot).to_matrix().to_4x4() if rot else Matrix.Rotation(yaw, 4, 'Z')
        s.M = o @ Matrix.Translation(loc) @ R @ Matrix.Diagonal((sc, sc, sc, 1) if not isinstance(sc, tuple) else (*sc, 1))
        try: yield s
        finally: s.M = o

    @contextlib.contextmanager
    def warp(s, fn):
        """aplica fn(V)->V a todas as faces criadas dentro do bloco (coordenadas do prop)"""
        i = len(s.F); j = len(s.L)
        yield s
        for f in s.F[i:]: f['p'] = [fn(v) for v in f['p']]
        for l in s.L[j:]: l[0] = fn(l[0])

    def rnd(s, a, b): return s.r.uniform(a, b)

    def light(s, pos, col, k=1., R=4.5): s.L.append([s.M @ V(pos), col, k, R])

    # ---- faces
    def face(s, pts, col, k=None, glow=False, up=0., moss=1., jit=1., two=False):
        P = [s.M @ V(p) for p in pts]
        if s.M.determinant() < 0: P.reverse(); k = k[::-1] if k else k; col = col[::-1] if isinstance(col, list) else col
        s.F.append(dict(p=P, c=col, k=k, g=glow, up=up, m=moss, j=jit))
        if two:
            s.F.append(dict(p=P[::-1], c=col[::-1] if isinstance(col, list) else col, k=k[::-1] if k else k, g=glow, up=up, m=moss, j=jit))

    def convex(s, faces, col, c, **kw):
        """orienta as faces para fora em relação ao centro c"""
        c = V(c); kf = kw.pop('ks', None)
        for i, f in enumerate(faces):
            f = [V(p) for p in f]
            n = V((0, 0, 0))
            for a, b in zip(f, f[1:] + f[:1]): n += (a - c).cross(b - c)
            m = sum(f, V((0, 0, 0))) / len(f) - c
            k = kf[i] if kf else None
            if n.dot(m) < 0: f.reverse(); k = k[::-1] if isinstance(k, list) else k
            s.face(f, col, k=k, **kw)

    def box(s, w, d, h, at=(0, 0, 0), col=STONE, rot=None, yaw=0., taper=1., ch=0., jit=0., bottom=False, top=True, back=True, off=(0, 0), **kw):
        """caixa com base em `at`; ch = chanfro no topo; taper = escala do topo; off = desloca o topo"""
        if not isinstance(taper, tuple): taper = (taper, taper)
        J = lambda: s.rnd(-jit, jit) if jit else 0.
        q = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        def ring(sx, sy, z, ox=0, oy=0): return [V((a * sx / 2 + J() + ox, b * sy / 2 + J() + oy, z + J())) for a, b in q]
        wt, dt = w * taper[0], d * taper[1]
        R = [ring(w, d, 0)]
        if ch:
            t = 1 - ch / h
            R.append(ring(lerp(w, wt, t), lerp(d, dt, t), h - ch, off[0] * t, off[1] * t)); R.append(ring(max(wt - 2 * ch, .01), max(dt - 2 * ch, .01), h, *off))
        else: R.append(ring(wt, dt, h, *off))
        fs, ks = [], []
        for n, (A, B) in enumerate(zip(R, R[1:])):
            for i in range(4):
                if not back and i == 2: continue
                fs.append([A[i], A[(i + 1) % 4], B[(i + 1) % 4], B[i]]); ks.append([1.24] * 4 if n else [.86, .86, 1.08, 1.08])
        if top: fs.append(R[-1]); ks.append([1.1] * 4)
        if bottom: fs.append(R[0]); ks.append([.8] * 4)
        with s.at(at, yaw, rot): s.convex(fs, col, (off[0] / 2, off[1] / 2, h / 2), ks=ks, **kw)

    def _frame(s, a, b, ref=None):
        a, b = V(a), V(b); z = (b - a).normalized(); ref = V(ref) if ref else (V((0, 1, 0)) if abs(z.y) < .9 else V((1, 0, 0)))
        x = ref.cross(z).normalized(); y = z.cross(x)
        return Matrix(((x.x, y.x, z.x, a.x), (x.y, y.y, z.y, a.y), (x.z, y.z, z.z, a.z), (0, 0, 0, 1))), (b - a).length

    def beam(s, a, b, w, d=None, col=WOOD_D, ref=None, bottom=True, **kw):
        M, l = s._frame(a, b, ref); o = s.M; s.M = o @ M; s.box(w, d or w, l, col=col, bottom=bottom, **kw); s.M = o

    def strip(s, a, b, w, t, col=WOOD_D, ends=False, k=1.):
        """viga colada na parede local (plano y=0, frente -Y): 3 faces"""
        a, b = V((a[0], 0, a[1])), V((b[0], 0, b[1])); d = (b - a).normalized(); n = V((0, -1, 0)); u = n.cross(d) * w / 2
        w1 = s.rnd(.88, 1.12); u2 = u * w1
        A = [a - u, a + u, b + u2, b - u2]; T = [p + n * t for p in A]
        fs = [T, [A[0], T[0], T[3], A[3]], [A[1], T[1], T[2], A[2]]]
        if ends: fs += [[A[0], T[0], T[1], A[1]], [A[3], T[3], T[2], A[2]]]
        s.convex(fs, mul(col, k), (a + b) / 2 - n * .2, ks=[[1.12, .95, .95, 1.12], None, None, None, None])

    def lathe(s, prof, n, col, jit=0., cap=True, bot=False, phase=0., cols=None, sx=1., sy=1., at=(0, 0, 0), rot=None, smooth_k=None, arc=None, **kw):
        """revolução: prof=[(r,z)...]. r=0 fecha em ponta. cols = cor por anel de faces"""
        R = []
        for r, z in prof:
            if r <= 1e-4: R.append(V((0, 0, z))); continue
            R.append([V((r * sx * cos(phase + 2 * pi * i / n) + s.rnd(-jit, jit), r * sy * sin(phase + 2 * pi * i / n) + s.rnd(-jit, jit), z + s.rnd(-jit, jit) * .6)) for i in range(n)])
        with s.at(at, rot=rot or (0, 0, 0)):
            for j, (A, B) in enumerate(zip(R, R[1:])):
                c = cols[j] if cols else col
                for i in range(n):
                    i2 = (i + 1) % n
                    if isinstance(A, V) and isinstance(B, V): continue
                    if isinstance(A, V): f = [A, B[i2], B[i]]
                    elif isinstance(B, V): f = [A[i], A[i2], B]
                    else: f = [A[i], A[i2], B[i2], B[i]]
                    s.face(f, c, **kw)
            if cap and not isinstance(R[-1], V): s.face(R[-1], cols[-1] if cols else col, **kw)
            if bot and not isinstance(R[0], V): s.face(R[0][::-1], cols[0] if cols else col, **kw)

    def tube(s, pts, rad, n=5, col=BARK, cap=False, jit=0., flat=1., colfn=None, phase=0., **kw):
        """tubo ao longo de pts; raio final 0 = ponta"""
        pts = [V(p) for p in pts]; R = []; x = None
        for i, p in enumerate(pts):
            t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            if x is None:
                ref = V((0, 1, 0)) if abs(t.y) < .8 else V((1, 0, 0)); x = ref.cross(t).normalized()
            else: x = (x - t * x.dot(t)).normalized()
            y = t.cross(x); r = rad[i]
            if r <= 1e-4: R.append(p); continue
            R.append([p + (x * cos(phase + 2 * pi * k / n) + y * flat * sin(phase + 2 * pi * k / n)) * r * (1 + s.rnd(-jit, jit)) for k in range(n)])
        m = len(R) - 1
        for j, (A, B) in enumerate(zip(R, R[1:])):
            c = colfn((j + .5) / m) if colfn else col
            for k in range(n):
                k2 = (k + 1) % n
                if isinstance(B, V): s.face([A[k], A[k2], B], c, **kw)
                elif isinstance(A, V): s.face([A, B[k2], B[k]], c, **kw)
                else: s.face([A[k], A[k2], B[k2], B[k]], c, **kw)
        if cap and not isinstance(R[-1], V): s.face(R[-1], mixc(colfn(1) if colfn else col, DEADW, .5), **kw)

    def hull(s, pts, col, floor=None, **kw):
        bm = bmesh.new()
        for p in pts:
            p = V(p)
            if floor is not None: p.z = max(p.z, floor)
            bm.verts.new(p)
        r = bmesh.ops.convex_hull(bm, input=bm.verts)
        bmesh.ops.dissolve_limit(bm, angle_limit=.12, verts=bm.verts, edges=bm.edges)
        bm.normal_update(); c = sum((v.co for v in bm.verts if v.link_faces), V((0, 0, 0))) / max(1, len([v for v in bm.verts if v.link_faces]))
        fs = [[v.co.copy() for v in f.verts] for f in bm.faces if not (floor is not None and f.normal.z < -.95)]
        bm.free(); s.convex(fs, col, c, **kw)

    def rock(s, rx, ry, rz, at=(0, 0, 0), col=STONE, n=18, rot=None, yaw=0., sink=.35, jit=.18, floor=None, **kw):
        """pedra facetada: casca convexa de pontos numa esfera achatada e irregular"""
        pts = []; g = pi * (3 - math.sqrt(5)); ph = s.rnd(0, 6)
        for i in range(n):
            z = 1 - 2 * (i + .5) / n; r = math.sqrt(1 - z * z); q = 1 + s.rnd(-jit, jit)
            pts.append(V((r * cos(g * i + ph) * rx * q, r * sin(g * i + ph) * ry * q, (z * q + 1 - sink) * rz)))
        with s.at(at, yaw, rot): s.hull(pts, col, floor=floor, **kw)

    # ---- alvenaria / madeira / telhado em plano local (y=0, frente -Y)
    def bricks(s, w, z0, z1, rows, bw, col=STONE, proud=0., pd=.09, x0=None, y0=0., y1=0., var=.16, moss=1., wt=None, k=1.):
        """pedras coplanares com gradiente por pedra (falso relevo); algumas saltadas. wt = largura no topo"""
        x0 = -w / 2 if x0 is None else x0; cx = x0 + w / 2; wt = wt or w
        zs = [z0 + (z1 - z0) * i / rows + (s.rnd(-.06, .06) * (z1 - z0) / rows if 0 < i < rows else 0) for i in range(rows + 1)]
        for r in range(rows):
            cnt = max(1, round(w / bw)); e = [i / cnt for i in range(cnt + 1)]
            if r % 2 and cnt > 1: e = [0] + [(i + .5) / cnt for i in range(cnt)] + [1]
            e = [x + (s.rnd(-.16, .16) / cnt if 0 < x < 1 else 0) for x in e]
            f0, f1 = (zs[r] - z0) / (z1 - z0), (zs[r + 1] - z0) / (z1 - z0)
            wa, wb = lerp(w, wt, f0), lerp(w, wt, f1); ya, yb = lerp(y0, y1, f0), lerp(y0, y1, f1)
            for a, b in zip(e, e[1:]):
                P = [V((cx + (a - .5) * wa, ya, zs[r])), V((cx + (b - .5) * wa, ya, zs[r])), V((cx + (b - .5) * wb, yb, zs[r + 1])), V((cx + (a - .5) * wb, yb, zs[r + 1]))]
                c = mul(col, k * (1 + s.rnd(-var, var)))
                if s.r.random() < proud:
                    m = sum(P, V((0, 0, 0))) / 4; T = [m + (p - m) * .84 + V((0, -pd * s.rnd(.7, 1.3), 0)) for p in P]
                    s.face(T, mul(c, 1.12), [.95, .95, 1.1, 1.1], moss=moss)
                    for i in range(4): s.face([P[i], P[(i + 1) % 4], T[(i + 1) % 4], T[i]], c, [.8, .8, 1.15, 1.15], moss=moss)
                else: s.face(P, c, [.76, .84, 1.14, 1.06], moss=moss)

    def tiles(s, fn, rows, cols, col=SLATE, lift=.09, over=.2, wrap=False, rag=.35, under=True, var=.16, ash=1., ucol=WOOD_D, miss=0.):
        """telhado: fn(u,t)->V (u ao longo do beiral, t beiral->cumeeira). Fiadas sobrepostas e irregulares"""
        e = 1e-2
        def nrm(u, t):
            u = clamp(u, e, 1 - e) if not wrap else u; t = clamp(t, e, 1 - e)
            return (fn(u + e, t) - fn(u - e, t)).cross(fn(u, t + e) - fn(u, t - e)).normalized()
        for r in range(rows):
            t0, t1 = r / rows, (r + 1) / rows; h = 1 / rows
            ed = [i / cols for i in range(cols + 1)] if not (r % 2) else ([(i + .5) / cols for i in range(-1 if wrap else 0, cols)] if wrap else [0] + [(i + .5) / cols for i in range(cols)] + [1])
            ed = [u + (s.rnd(-.12, .12) / cols if (wrap or 0 < u < 1) else 0) for u in ed]
            if wrap: ed[-1] = ed[0] + 1
            for a, b in zip(ed, ed[1:]):
                if s.r.random() < miss: continue
                dr = s.rnd(-rag, rag * .3) * h; m = (a + b) / 2; n = nrm(m, (t0 + t1) / 2); l = lift * s.rnd(.6, 1.5)
                tb = max(-.06, t0 + dr) if r else t0 + s.rnd(-.04, .0)
                P = [fn(a, tb) + n * l, fn(b, tb) + n * l * s.rnd(.8, 1.2), fn(b, min(1, t1 + over * h)) + n * .005, fn(a, min(1, t1 + over * h)) + n * .005]
                if t1 >= .999 and (P[2] - P[3]).length < .02: P = P[:3]
                s.face(P, mul(col, 1 + s.rnd(-var, var)), [1.2, 1.2, .7, .7][:len(P)], moss=ash)
        if under:
            cu = max(3, cols // 2) if wrap else 3
            for i in range(cu):
                for j in range(2 if wrap else 1):
                    q = 2 if wrap else 1; a, b, c, d = i / cu, (i + 1) / cu, j / q, (j + 1) / q
                    n = nrm((a + b) / 2, .5) * (.03 if wrap else .13); s.face([fn(a, d) - n, fn(b, d) - n, fn(b, c) - n * .6, fn(a, c) - n * .6], ucol, moss=0)

    def window(s, w, h, at=(0, 0, 0), arch=.35, fr=.12, t=.12, col=WOOD_D, g0=G_YEL, g1=G_AMB, bars=1, sill=True, k=1., lk=1., side=True):
        """janela gótica (ponta) no plano local; vidro emissivo, moldura saliente"""
        x, y, z = at; a = h * arch; side = side and w >= .7
        O = [(-w / 2, 0), (w / 2, 0), (w / 2, h - a), (0, h), (-w / 2, h - a)] if arch else [(-w / 2, 0), (w / 2, 0), (w / 2, h), (-w / 2, h)]
        with s.at((x, y, z)):
            cols = [mixc(g0, g1, clamp(q[1] / h + s.rnd(-.05, .05))) for q in O]; cols[0] = mixc(cols[0], (1, 1, .8), .25)
            s.face([(q[0], -.02, q[1]) for q in O], [mul(c, k) for c in cols], glow=True)
            m = (0, h * .45); E = [(m[0] + (q[0] - m[0]) * (1 + 2 * fr / w), m[1] + (q[1] - m[1]) * (1 + 2 * fr / h)) for q in O]
            for i in range(len(O)):
                if i == 0 and sill: continue
                p, q, P, Q = O[i], O[(i + 1) % len(O)], E[i], E[(i + 1) % len(O)]
                s.face([(P[0], -t, P[1]), (Q[0], -t, Q[1]), (q[0], -t, q[1]), (p[0], -t, p[1])], mul(col, 1.15 if i else .9))
                if side: s.face([(P[0], 0, P[1]), (Q[0], 0, Q[1]), (Q[0], -t, Q[1]), (P[0], -t, P[1])], mul(col, .8))
            if sill: s.box(w + fr * 3, t * 2, fr * 1.1, (0, -t * .9, -fr), mul(col, 1.1), back=False, bottom=True)
            bw = min(.05, w * .07)
            for i in range(bars):
                bx = w * ((i + 1) / (bars + 1) - .5); top = h - a * (abs(bx) * 2 / w) if arch else h
                s.face([(bx - bw, -.05, 0), (bx + bw, -.05, 0), (bx + bw, -.05, top), (bx - bw, -.05, top)], mul(col, .55), moss=0)
            zz = (h - a) * .62; s.face([(-w / 2, -.05, zz - bw), (w / 2, -.05, zz - bw), (w / 2, -.05, zz + bw), (-w / 2, -.05, zz + bw)], mul(col, .55), moss=0)
            s.light((0, -.45, h * .4), g1, lk * min(1.3, w * h) * .9)

    def lantern(s, at, sz=.4, col=IRON, g=(G_YEL, G_AMB), hang=0., lk=1., yaw=0.):
        """lanterna de ferro com vidro emissivo; at = centro da base"""
        with s.at(at, yaw):
            a = sz / 2
            s.lathe([(a * 1.25, 0), (a * 1.25, sz * .12), (a * .8, sz * .2)], 4, col, phase=pi / 4, cap=False, bot=True)
            s.lathe([(a * .72, sz * .14), (a * 1.12, sz * .95)], 4, None, phase=pi / 4, cap=False, cols=[[g[0], g[0], g[1], g[1]]], glow=True)
            for i in range(4):
                q = pi / 4 + i * pi / 2; s.tube([(cos(q) * a * .8, sin(q) * a * .8, sz * .12), (cos(q) * a * 1.22, sin(q) * a * 1.22, sz)], [sz * .07] * 2, 3, col, phase=q)
            s.lathe([(a * 1.65, sz * .93), (a * .7, sz * 1.3), (0, sz * 1.62)], 4, col, phase=pi / 4, bot=True)
            if hang: s.beam((0, 0, sz * 1.5), (0, 0, sz * 1.5 + hang), sz * .08, col=col, bottom=False, top=False)
            s.light((0, 0, sz * .5), g[1], .8 * lk)

    def cloth(s, w, h, at=(0, 0, 0), yaw=0., nx=3, nz=5, col=CRIM, col2=CRIM_D, wave=.12, tear=.35, emblem=GOLD, taper=1., rot=None, two=True):
        """estandarte rasgado (dupla face), topo em `at`, cai para baixo; frente -Y"""
        ph = s.rnd(0, 6)
        def pt(i, j, dz=0):
            u, t = i / nx - .5, j / nz
            return V((u * w * lerp(1, taper, t) + .04 * sin(t * 5 + ph) * t, wave * t * sin(t * 4.2 + u * 2.6 + ph) + .05 * sin(u * 7) * w, -h * t + dz))
        ends = [s.rnd(-tear, tear * .1) * h * .5 for _ in range(nx + 1)]
        with s.at(at, yaw, rot):
            for j in range(nz):
                for i in range(nx):
                    last = j == nz - 1; c = mixc(col, col2, clamp(j / nz + s.rnd(-.1, .15)))
                    if i in (0, nx - 1) and nx > 2: c = mixc(c, GOLD, .22)
                    A, B, C, D = pt(i, j + 1, -ends[i] * 0 if not last else ends[i]), pt(i + 1, j + 1, ends[i + 1] if last else 0), pt(i + 1, j), pt(i, j)
                    if last:
                        m = (A + B) / 2 + V((0, 0, -h * s.rnd(.06, .2))) if s.r.random() < .6 else (A + B) / 2 + V((0, 0, h * .1)); s.face([A, m, B, C, D], c, two=two, moss=0)
                    else: s.face([A, B, C, D], c, two=two, moss=0)
            if emblem:
                e = min(w, h) * .3; yy = lambda z: wave * (-z / h) * sin(-z / h * 4.2 + ph) - .05; zc = -h * .36
                sh = [(0, -1.1), (.62, -.35), (.42, .25), (.55, .75), (.16, .45), (0, 1.3), (-.2, .4), (-.5, .7), (-.42, .2), (-.62, -.35)]
                for sg in ((1, -1) if two else (1,)):
                    P = [V((x * e * .8, 0, zc + z * e)) for x, z in sh]
                    P = [V((p.x, yy(p.z) if sg > 0 else yy(p.z) + .1, p.z)) for p in P]
                    c0 = V((0, yy(zc) if sg > 0 else yy(zc) + .1, zc))
                    for i in range(len(P)):
                        f = [c0, P[i], P[(i + 1) % len(P)]]; s.face(f if sg > 0 else f[::-1], mixc(emblem, G_ORG, .15 if i % 2 else 0), moss=0)

    def blade(s, base, tip, w, col, col2, bend=.0, up=.8, side=None, mid=False):
        """folha: triângulo (ou 2 segmentos) dupla face com normal para cima"""
        base, tip = V(base), V(tip); d = tip - base; sd = V(side) if side else V((-d.y, d.x, 0)); sd = sd.normalized() * w / 2 if sd.length > 1e-5 else V((w / 2, 0, 0))
        if mid:
            m = base.lerp(tip, .55) + V((0, 0, bend)); a, b = m - sd * 1.1, m + sd * 1.1
            s.face([base - sd * .5, base + sd * .5, b, a], [col, col, mixc(col, col2, .5), mixc(col, col2, .5)], two=True, up=up, moss=0); s.face([a, b, tip], [mixc(col, col2, .5)] * 2 + [col2], two=True, up=up, moss=0)
        else: s.face([base - sd, base + sd, tip], [col, col, col2], two=True, up=up, moss=0)

    # ---- fechamento
    def build(s):
        F = s.F; r = s.r; verts = []; polys = []
        for f in F:
            i = len(verts); verts += f['p']; polys.append(range(i, i + len(f['p'])))
        zmax = max(v.z for v in verts); zmin = min(0, min(v.z for v in verts))
        bvh = BVHTree.FromPolygons(verts, [list(p) for p in polys], epsilon=0.)
        rays = []; g = pi * (3 - math.sqrt(5)); N = 20
        for i in range(N):
            z = 1 - (i + .5) / N; q = math.sqrt(1 - z * z); rays.append(V((q * cos(g * i), q * sin(g * i), z)))
        out = {False: ([], []), True: ([], [])}; culled = 0
        for f in F:
            P = f['p']; n = V((0, 0, 0)); cen = sum(P, V((0, 0, 0))) / len(P)
            for a, b in zip(P, P[1:] + P[:1]): n += (a - cen).cross(b - cen)
            if n.length < 1e-9: continue
            n.normalize(); cs = []; nn = n
            if f['up']: nn = (n * (1 - f['up']) * (1 if n.z > 0 else -.0) + V((0, 0, f['up'])) + V((cen.x, cen.y, 0)) * .15).normalized()
            jv = 1 + r.uniform(-s.jit, s.jit) * f['j']; jh = r.uniform(-.03, .03) * f['j']
            Q = V((0, 0, 1)).rotation_difference(n); RQ = [Q @ d for d in rays]
            if not f['up']:
                hid = True
                if not (n.z < -.9 and max(p.z for p in P) < .06):
                    for o in samples(P, n):
                        for d in RQ:
                            if bvh.ray_cast(o, d, 2.2)[0] is None and not (d.z < 0 and o.z + d.z * 2.2 < -.02): hid = False; break
                        if not hid: break
                if hid: culled += len(P) - 2; continue
            for i, p in enumerate(P):
                c = f['c'][i] if isinstance(f['c'], list) else f['c']
                if f['k']: c = mul(c, f['k'][i])
                if f['g']: cs.append(tuple(clamp(x) for x in c)); continue
                h = (p.z - zmin) / max(zmax - zmin, .01)
                o = p.lerp(cen, .08) + n * .015; occ = 0.
                if not f['up']:
                    for d in RQ:
                        hit = bvh.ray_cast(o, d, s.ao)
                        if hit[0] is not None: occ += 1 - .6 * hit[3] / s.ao
                        elif s.ground and d.z < 0 and o.z + d.z * s.ao < 0: occ += .5 * (1 - clamp(o.z / -d.z / s.ao))
                    occ /= N
                ao = 1 - s.ao_k * occ
                # musgo / cinza acumulada em faces viradas para cima
                q = noise.noise(p * .9 + V((7.1, 3.3, 1.7))) * .5 + noise.noise(p * 2.7) * .3
                upf = smooth(.25, .85, n.z)
                if s.moss and f['m']:
                    a = clamp(upf * (.75 + q) * s.moss + smooth(.25, 0, h) * s.moss * clamp(.35 + q) * .8) * f['m']; c = mixc(c, mul(s.moss_col, 1 + r.uniform(-.1, .1)), clamp(a, 0, .92))
                if s.ash and f['m']: c = mixc(c, ASH, clamp(upf * (.45 + q * 1.3) * s.ash * f['m'], 0, .8))
                v = s.gain * jv * lerp(s.grad[0], s.grad[1], smooth(0, 1, h)) * ao * (1 + .10 * n.z)
                w = c[0] - c[2]; dk = clamp(1 - v) * clamp(w * 2.2)   # ouro/osso na sombra puxa para o vermelho, nunca para o oliva
                c = [c[0] * v * (1 + jh), c[1] * v * (1 - .12 * dk), c[2] * v * (1 - jh) * (1 - .15 * dk) + (1 - ao) * .02]
                for lp, lc, lk, LR in s.L:
                    d = lp - o; D = d.length
                    if D > LR or D < 1e-4: continue
                    nd = n.dot(d / D)
                    if nd <= .02 and not f['up']: continue
                    hit = bvh.ray_cast(o, d / D, D - .02)
                    vis = 1 if hit[0] is None or F[hit[2]]['g'] else .15
                    e = s.spill * lk * vis * (nd * .7 + .3) / (.55 + (D * 4.5 / LR) ** 2 * .8) * (1 - D / LR)
                    for x in range(3): c[x] += (lc[x], lc[1] * .80, lc[2] * .9)[x] * e * (.35 + c[x])
                mx = max(c)
                if mx > .72: k = (.72 + .24 * (1 - math.exp(-(mx - .72) * 2.2))) / mx; c = [x * k for x in c]   # ombro suave: preserva o matiz
                cs.append(tuple(clamp(x) for x in c))
            out[f['g']][0].append(P); out[f['g']][1].append((cs, nn if f['up'] else None))
        obs = []
        for g in (False, True):
            if not out[g][0]: continue
            nm = s.name + ('__glow' if g else ''); vs = []; idx = []; col = []; nor = []; cust = any(x[1] for x in out[g][1]); key = {}
            for P, (cs, nn) in zip(*out[g]):
                f = []
                for p, c in zip(P, cs): vs.append(p); f.append(len(vs) - 1); col += [*c, 1.]
                idx.append(f); nor += [nn] * len(P)
            me = bpy.data.meshes.new(nm); me.from_pydata(vs, [], idx)
            a = me.color_attributes.new('Color', 'BYTE_COLOR', 'CORNER'); a.data.foreach_set('color_srgb', col)
            me.color_attributes.active_color = a; me.color_attributes.render_color_index = 0
            me.materials.append(mat('mat_glow' if g else 'mat_vc'))
            me.shade_flat()
            if cust: me.normals_split_custom_set([tuple(nor[l] or p.normal) for p in me.polygons for l in p.loop_indices])
            ob = bpy.data.objects.new(nm, me); bpy.context.scene.collection.objects.link(ob)
            if g and obs: ob.parent = obs[0]
            obs.append(ob)
        tr = sum(len(f['p']) - 2 for f in F) - culled; mn = [min(v[i] for v in verts) for i in range(3)]; mx = [max(v[i] for v in verts) for i in range(3)]
        gt = sum(len(f['p']) - 2 for f in F if f['g'])
        print(f"{s.name:20s} tris {tr:5d} (glow {gt:3d}, cull {culled:3d})  L{mx[0]-mn[0]:6.2f} x P{mx[1]-mn[1]:6.2f} x A{mx[2]:6.2f}  z0 {mn[2]:.2f} cx {(mx[0]+mn[0])/2:.2f} cy {(mx[1]+mn[1])/2:.2f}", flush=True)
        return tr


def mat(name):
    m = bpy.data.materials.get(name)
    if not m:
        m = bpy.data.materials.new(name)
        if m.node_tree is None: m.use_nodes = True
    return m


def export(path, rows=True):
    """rows=False: só mede (não grava), para iterar em props isolados"""
    import os
    bpy.ops.wm.read_factory_settings(use_empty=True)
    tot = sum(p.build() for p in REG)
    if not rows: return
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', export_yup=True, export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_apply=True,
                              export_animations=False, export_skins=False, export_morph=False, export_materials='EXPORT', export_texcoords=False)
    shrink(path)
    print(f'{path}: {len(REG)} props, {tot} tris, {os.path.getsize(path)/1024:.0f} KB')


def shrink(path):
    """normais em int8 normalizado (KHR_mesh_quantization): -25% no arquivo, three lê direto"""
    import json, struct
    b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); B = b[28 + n:]
    NR = {p['attributes']['NORMAL'] for m in j['meshes'] for p in m['primitives']}; byview = {j['accessors'][i]['bufferView']: j['accessors'][i] for i in NR}; out = bytearray()
    for i, v in enumerate(j['bufferViews']):
        d = B[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']]
        if i in byview:
            a = byview[i]; f = struct.unpack(f'<{a["count"] * 3}f', d[:a['count'] * 12]); d = b''.join(struct.pack('<3bx', *(max(-127, min(127, round(x * 127))) for x in f[k:k + 3])) for k in range(0, len(f), 3))
            a.update(componentType=5120, normalized=True); a.pop('min', 0); a.pop('max', 0); v['byteStride'] = 4
        v['byteOffset'] = len(out); v['byteLength'] = len(d); out += d + b'\0' * (-len(d) % 4)
    for k in ('extensionsUsed', 'extensionsRequired'): j[k] = sorted(set(j.get(k, []) + ['KHR_mesh_quantization']))
    j['buffers'][0]['byteLength'] = len(out); J = json.dumps(j, separators=(',', ':')).encode(); J += b' ' * (-len(J) % 4)
    open(path, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(J) + len(out)) + struct.pack('<II', len(J), 0x4E4F534A) + J + struct.pack('<II', len(out), 0x004E4942) + out)
