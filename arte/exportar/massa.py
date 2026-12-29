"""Nucleo da exportacao: troca o acumulador `G` dos testes visuais por um que gera malha leve.

As funcoes de modelagem (pecas.py, animacao.py, gerar_telas.py) sao chamadas como estao. So muda o que
acontece dentro delas: cada primitiva guarda a chamada e so vira malha no `fim()`, com a densidade pedida.
Depois a peca recebe UV em cubo, tangente, corte do que ninguem ve e oclusao pintada na cor de vertice.
"""
import math, os, random, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__))
for p in ('testes-visuais', 'telas-v0'): sys.path.insert(0, os.path.join(AQUI, '..', p))
SAIDA = os.path.normpath(os.path.join(AQUI, '..', '..', 'jogo', 'arte'))
import bpy, bmesh
from mathutils import Euler, Matrix, Vector as V, noise
from mathutils.bvhtree import BVHTree
import base as B, cena as C, pecas as P, gerar, animacao as An, gerar_telas as T

R = math.radians
FOSCA, POLIDA, BRILHA = 1.0, .5, 0.0
EXTRA = dict(miolo_seco='#8E7763', abobora_nova='#D9A83A', tinge='#FFFFFF', tinge2='#DADADA', tinge3='#B4B4B4', tinge4='#8E8E8E')      # 'tinge': a parte que toma a cor escolhida no jogo (vira UV2.x = 1); 2, 3 e 4 sao a mesma cor, cada vez mais escura
SUPERFICIE = dict(olho=POLIDA, branco=POLIDA, metal=POLIDA, ouro=POLIDA, agua=POLIDA, boca=POLIDA,
                  brasa=BRILHA, luz_quente=BRILHA, vidro=BRILHA)


class Q:
    """Densidade em uso. `caber()` mexe em `dens` ate a peca entrar no limite de triangulos."""
    dens = 16          # lados de uma bola de 30 cm de raio
    minimo = 6
    bisel = 1          # segmentos do canto arredondado
    aresta = 9.        # quebra faces grandes, para a oclusao ter onde ser pintada
    torto = 0.         # ondulacao grande, em metros
    fundido = 1200     # triangulos das pecas fundidas (copa, corpo da vaca)
    variar = 0.        # variacao de tom entre pedacos


def lados(r, teto=None):
    n = Q.dens * math.sqrt(max(r, .001) / .3)
    n = max(Q.minimo, min(30, 2 * round(n / 2)))
    return min(n, teto) if teto else n


class Prim:
    """Um pedaco de massa: vertices, triangulos e, por canto, normal, tangente e UV (sempre na pose de repouso)."""
    def __init__(s, v, t, cor, nome='', i=0, suave=180, cn=None, alfa=None):
        s.v, s.t = np.asarray(v, float).reshape(-1, 3), np.asarray(t, int).reshape(-1, 3)
        a, b, c = np.moveaxis(s.v[s.t] - s.v.mean(0), 1, 0)
        if cn is None and np.einsum('ij,ij->i', a, np.cross(b, c)).sum() < 0: s.t = s.t[:, ::-1]      # sempre para fora
        m = len(s.t)
        s.nome, s.i, s.suave, s.junta, s.tinge = nome, i, suave, None, float(isinstance(cor, str) and cor.startswith('tinge'))
        if isinstance(cor, str):
            s.nomecor = cor; a = SUPERFICIE.get(cor, FOSCA) if alfa is None else alfa
            cor = B.rgb(B.E.cores[cor])[:3]
        else: s.nomecor = ''; a = FOSCA if alfa is None else alfa
        s.cor = np.broadcast_to(np.asarray(cor, float), (m, 3)).copy()
        s.alfa = np.broadcast_to(np.asarray(a, float), (m,)).copy()
        s.cn = normais(s.v, s.t, suave) if cn is None else cn
        s.uv = s.tg = None

    def copia(s, mascara=None):
        o = object.__new__(Prim); o.__dict__.update(s.__dict__)
        if mascara is not None:
            for k in ('t', 'cor', 'alfa', 'cn', 'uv', 'tg'):
                if getattr(s, k) is not None: setattr(o, k, getattr(s, k)[mascara])
        return o

    def mover(s, M):
        M = np.asarray(M, float); A = M[:3, :3]
        o = s.copia(); o.v = s.v @ A.T + M[:3, 3]
        o.cn = uni(s.cn @ np.linalg.inv(A))
        if np.linalg.det(A) < 0: o.t = s.t[:, ::-1]; o.cn = o.cn[:, ::-1]; o.uv = None if s.uv is None else s.uv[:, ::-1]
        if s.tg is not None:
            o.tg = s.tg @ A.T
            if np.linalg.det(A) < 0: o.tg = o.tg[:, ::-1]
        return o

    def deformar(s, f):
        """Deforma por uma funcao de pontos e refaz as normais."""
        o = s.copia(); o.v = f(s.v); o.cn = normais(o.v, o.t, s.suave); return o


def uni(a): return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12)


def normais(v, t, suave=180):
    """Normal por canto, com peso pela area: face grande fica reta e so o canto arredonda."""
    p = v[t]; fn = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
    if suave >= 180:
        a = np.zeros_like(v)
        for k in range(3): np.add.at(a, t[:, k], fn)
        return uni(a)[t]
    u = uni(fn); lim = math.cos(R(suave))
    viz = [[] for _ in range(len(v))]
    for i, f in enumerate(t):
        for k in f: viz[k].append(i)
    out = np.zeros((len(t), 3, 3))
    for i, f in enumerate(t):
        for k in range(3):
            w = viz[f[k]]; ok = u[w] @ u[i] > lim
            out[i, k] = (fn[w] * ok[:, None]).sum(0)
    return uni(out)


# ------------------------------------------------------------------ primitivas leves
def _bm(bm):
    bmesh.ops.triangulate(bm, faces=bm.faces, quad_method='BEAUTY', ngon_method='BEAUTY')
    bm.verts.index_update(); bm.verts.ensure_lookup_table()
    v = [x.co[:] for x in bm.verts]; t = _ordem([[x.index for x in f.verts] for f in bm.faces])
    bm.free(); return v, t


def _ordem(t):
    """Ordem fixa dos triangulos: o Blender devolve em ordem diferente a cada vez, e o arquivo mudaria sem motivo."""
    t = np.asarray(t, int).reshape(-1, 3); k = t.argmin(1); t = np.stack([t[np.arange(len(t)), (k + i) % 3] for i in range(3)], 1)
    return t[np.lexsort((t[:, 2], t[:, 1], t[:, 0]))]


def fixo(v, t):
    """Mesma malha, com os vertices sempre na mesma ordem."""
    v = np.asarray(v, float); k = np.lexsort(np.round(v, 5).T); novo = np.empty(len(v), int); novo[k] = np.arange(len(v)); return v[k], _ordem(novo[np.asarray(t, int)])


def _quebrar(bm, lim):
    """Divide arestas compridas ate todas caberem em `lim`."""
    bmesh.ops.triangulate(bm, faces=bm.faces, quad_method='BEAUTY', ngon_method='BEAUTY')
    for _ in range(12):
        g = [e for e in bm.edges if e.calc_length() > lim]
        if not g: break
        mx = max(e.calc_length() for e in g); g = sorted((e for e in g if e.calc_length() > max(lim, mx * .6)), key=lambda e: [round(x, 4) for x in e.verts[0].co + e.verts[1].co])
        bmesh.ops.subdivide_edges(bm, edges=g, cuts=1)
        bmesh.ops.triangulate(bm, faces=bm.faces, quad_method='BEAUTY', ngon_method='BEAUTY')


def _bisel(bm, arestas, larg):
    if larg > 1e-4 and arestas:
        bmesh.ops.bevel(bm, geom=arestas, offset=larg, offset_type='OFFSET', segments=Q.bisel, profile=.5,
                        affect='EDGES', clamp_overlap=True)


def _bola(r, pos, esc=(1, 1, 1), rot=(0, 0, 0), quad=1.0, M=None, irr=0, seme=0, denso=1):
    n = lados(r * sorted(esc)[1]) * denso; m = max(4, round(n * .62))
    bm = bmesh.new(); vs = bmesh.ops.create_uvsphere(bm, u_segments=n, v_segments=m, radius=1)['verts']
    f = 1.5 if r > .15 else 1.9
    for v in vs:
        c = v.co.copy()
        if quad != 1: c = V([math.copysign(abs(a) ** quad, a) for a in c])
        if irr: c *= 1 + 2.1 * irr * noise.noise(v.co * f + V((seme * 7.3, seme * 3.1, seme * 1.7)))
        v.co = c
    bmesh.ops.transform(bm, matrix=(M or Matrix()) @ Matrix.LocRotScale(V(pos), Euler([R(a) for a in rot]), V(esc) * r), verts=vs)
    return *_bm(bm), 180


def tubo(pts, r1, r2=None, segs=None, M=None):
    """Rolinho de massa por varios pontos, com pontas redondas."""
    P_ = [V(p) for p in pts]; r2 = r1 if r2 is None else r2
    n = max(5 if max(r1, r2) < .035 else Q.minimo, lados(max(r1, r2), segs)); tampa = 1 if max(r1, r2) < .06 else 2
    comp = [0]
    for a, b in zip(P_, P_[1:]): comp.append(comp[-1] + (b - a).length)
    raio = [r1 + (r2 - r1) * c / max(comp[-1], 1e-6) for c in comp]
    dirs = [(b - a).normalized() for a, b in zip(P_, P_[1:])]
    tg = [dirs[0]] + [(a + b).normalized() for a, b in zip(dirs, dirs[1:])] + [dirs[-1]]
    lado = V((1, 0, 0)) if abs(tg[0].x) < .8 else V((0, 1, 0)); aneis = []
    angs = [90 * k / (tampa + 1) for k in range(1, tampa + 1)]
    for a in angs: aneis.append((P_[0] - tg[0] * r1 * math.cos(R(a)), tg[0], r1 * math.sin(R(a))))
    aneis += list(zip(P_, tg, raio))
    for a in reversed(angs): aneis.append((P_[-1] + tg[-1] * r2 * math.cos(R(a)), tg[-1], r2 * math.sin(R(a))))
    v, t = [(P_[0] - tg[0] * r1)[:]], []
    for c, d, r in aneis:
        lado = (lado - d * lado.dot(d)).normalized(); o = d.cross(lado)
        for i in range(n):
            a = 2 * math.pi * i / n; v.append((c + (lado * math.cos(a) + o * math.sin(a)) * r)[:])
    v.append((P_[-1] + tg[-1] * r2)[:]); k = len(aneis)
    for i in range(n):
        j = (i + 1) % n
        t.append((0, 1 + j, 1 + i)); t.append((len(v) - 1, 1 + (k - 1) * n + i, 1 + (k - 1) * n + j))
        for q in range(k - 1):
            a, b = 1 + q * n, 1 + (q + 1) * n
            t += [(a + i, a + j, b + j), (a + i, b + j, b + i)]
    if M: v = [(M @ V(x))[:] for x in v]
    return v, t, 180


def _folha(base, az, comp, larg, sobe, cai, n=5, dobra=.25, M=None, esp=.034):
    """Folha como fita grossa: corte em losango, borda macia."""
    n = max(3, n - (1 if Q.dens < 14 else 0)); base, az = V(base), R(az); up = V((0, 0, 1))
    d, lado = V((math.cos(az), math.sin(az), 0)), V((-math.sin(az), math.cos(az), 0)); v, t = [], []
    for i in range(n + 1):
        k = i / n; p = base + d * comp * k + up * (sobe * k - cai * k * k)
        w = larg * math.sin(math.pi * (.18 + .82 * k)) if k < 1 else larg * .12
        e = esp * (.55 if i == n else 1) * .5; b = up * (w * dobra)
        v += [(p - lado * w + b)[:], (p - up * e)[:], (p + lado * w + b)[:], (p + up * e)[:]]
    for i in range(n):
        a = i * 4
        for j in range(4):
            k = (j + 1) % 4; t += [(a + j, a + 4 + j, a + 4 + k), (a + j, a + 4 + k, a + k)]
    f = n * 4; t += [(0, 1, 2), (0, 2, 3), (f, f + 2, f + 1), (f, f + 3, f + 2)]
    if M: v = [(M @ V(x))[:] for x in v]
    return v, t, 180


def _caixa(dim, pos, rot=(0, 0, 0), topo=(1, 1), M=None, bv=0):
    bm = bmesh.new(); vs = bmesh.ops.create_cube(bm, size=1)['verts']
    for v in vs:
        if v.co.z > 0: v.co.x *= topo[0]; v.co.y *= topo[1]
    bmesh.ops.transform(bm, matrix=(M or Matrix()) @ Matrix.LocRotScale(V(pos), Euler([R(a) for a in rot]), V(dim)), verts=vs)
    _bisel(bm, bm.edges[:], min(bv, .3 * min(dim)))
    _quebrar(bm, Q.aresta); return *fixo(*_bm(bm)), 70


def _cone(r1, r2, h, pos, rot=(0, 0, 0), segs=None, M=None, bv=0):
    n = lados(max(r1, r2), segs)
    bm = bmesh.new(); vs = bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r1, radius2=max(r2, .001), depth=h)['verts']
    for v in vs: v.co.z += h / 2
    ar = [e for e in bm.edges if any(len(f.verts) > 4 for f in e.link_faces) and (e.verts[0].co.xy.length > .02 or n <= 4)]
    bmesh.ops.transform(bm, matrix=(M or Matrix()) @ Matrix.LocRotScale(V(pos), Euler([R(a) for a in rot]), V((1, 1, 1))), verts=vs)
    _bisel(bm, ar, min(bv, .35 * h, .4 * max(r1, r2)))
    _quebrar(bm, Q.aresta); return *fixo(*_bm(bm)), 62


def _torno(perfil, pos=(0, 0, 0), esc=(1, 1, 1), segs=None, gomos=0, amp=0, M=None, bv=0):
    n = lados(max(r for r, _ in perfil), segs)
    if gomos:
        n = gomos * 3 if Q.dens < 12 else gomos * 4      # abobora: gomo inteiro e perfil mais redondo
        if Q.dens >= 14:
            q = [V((-perfil[1][0], perfil[1][1]))] + [V(x) for x in perfil] + [V((-perfil[-2][0], perfil[-2][1]))]
            perfil = [x for i in range(1, len(q) - 2) for x in (tuple(q[i]), tuple((9 * (q[i] + q[i + 1]) - q[i - 1] - q[i + 2]) / 16))] + [tuple(q[-2])]
    bm = bmesh.new(); aneis = []
    for r, z in perfil:
        if r <= 1e-5: aneis.append([bm.verts.new((0, 0, z))]); continue
        an = []
        for i in range(n):
            t = 2 * math.pi * i / n; rr = r * (1 - amp * (1 - abs(math.cos(gomos * t / 2)))) if gomos else r
            an.append(bm.verts.new((rr * math.cos(t), rr * math.sin(t), z)))
        aneis.append(an)
    for a, b in zip(aneis, aneis[1:]):
        for i in range(n):
            j = (i + 1) % n
            if len(a) == 1 and len(b) == 1: continue
            if len(a) == 1: bm.faces.new((a[0], b[j], b[i]))
            elif len(b) == 1: bm.faces.new((a[i], a[j], b[0]))
            else: bm.faces.new((a[i], a[j], b[j], b[i]))
    for a, inv in ((aneis[0], True), (aneis[-1], False)):
        if len(a) > 2: bm.faces.new(a[::-1] if inv else a)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ar, larg = [], bv
    seg = [V((b[0] - a[0], b[1] - a[1])) for a, b in zip(perfil, perfil[1:])]
    for i, an in enumerate(aneis):
        if len(an) == 1: continue
        s0, s1 = (seg[i - 1] if i else V((1, 0))), (seg[i] if i < len(seg) else V((-1, 0)))
        if s0.length < 1e-6 or s1.length < 1e-6 or math.degrees(s0.angle(s1)) < 48: continue
        for j in range(n): ar.append(bm.edges.get((an[j], an[(j + 1) % n])))
        larg = min(larg, .4 * min([s.length for s in (seg[i - 1:i] + seg[i:i + 1])]))
    bmesh.ops.transform(bm, matrix=(M or Matrix()) @ Matrix.LocRotScale(V(pos), None, V(esc)), verts=bm.verts[:])
    if not gomos: _bisel(bm, [e for e in ar if e], larg)
    _quebrar(bm, Q.aresta); return *fixo(*_bm(bm)), 75


def _mancha(pts, z=0, alt=.05, bv=0):
    c = B.curva(pts, max(2, min(6, round(Q.dens / 4)))); bm = bmesh.new()
    a = [bm.verts.new((p.x, p.y, z)) for p in c]; b = [bm.verts.new((p.x, p.y, z + alt)) for p in c]; n = len(a)
    bm.faces.new(b)
    for i in range(n): j = (i + 1) % n; bm.faces.new((a[i], a[j], b[j], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if sum(f.normal.z * f.calc_area() for f in bm.faces) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    _bisel(bm, [bm.edges.get((b[i], b[(i + 1) % n])) for i in range(n)], min(bv, alt * .6))
    _quebrar(bm, Q.aresta); return *fixo(*_bm(bm)), 70


REG = {}            # nome do objeto -> lista de Prim
_SEME = [0]


class GLeve:
    """Mesma interface de base.G, mas cada primitiva so vira malha no fim(), na densidade certa."""
    def __init__(s, cor, nome=None): s.cor, s.nome, s.ch, s.bm = cor, nome or cor, [], bmesh.new()
    def _a(s, tipo, *a, **k): _SEME[0] += 1; s.ch.append([tipo, a, k, _SEME[0]]); return s
    def caixa(s, *a, **k): return s._a('caixa', *a, **k)
    def cone(s, *a, **k): return s._a('cone', *a, **k)
    def torno(s, *a, **k): return s._a('torno', *a, **k)
    def folha(s, *a, **k): return s._a('folha', *a, **k)
    def mancha(s, *a, **k): return s._a('mancha', *a, **k)
    def bola(s, r, pos, esc=(1, 1, 1), rot=(0, 0, 0), quad=1.0, sub=None, M=None, irr=None):
        return s._a('bola', r, pos, esc, rot, quad, M, B.E.irregular if irr is None else irr)
    def membro(s, p1, p2, r1, r2=None, segs=None, M=None):
        p1, p2 = V(p1), V(p2)
        u = s.ch[-1] if s.ch else None      # rolinhos emendados viram um so
        if u and u[0] == 'tubo' and r2 in (None, r1) and u[1][1] == r1 and u[1][2] in (None, r1) and (u[1][0][-1] - p1).length < 1e-5:
            u[1][0].append(p2); return s
        return s._a('tubo', [p1, p2], r1, r2, segs, M)

    def fim(s, bevel=None, contorno=True, fundir=0, espessura=None, sub=0, facetado=False):
        bv = B.E.bevel if bevel is None else bevel; ps = []
        guarda = Q.dens, Q.minimo, Q.aresta
        if fundir: Q.dens, Q.minimo, Q.aresta = 26, 14, 9.
        for i, (tipo, a, k, seme) in enumerate(s.ch):
            if tipo in ('caixa', 'cone', 'torno', 'mancha'): k = dict(k, bv=bv)
            if tipo == 'bola': k = dict(k, seme=seme)
            v, t, su = globals()['tubo' if tipo == 'tubo' else '_' + tipo](*a, **k)
            ps.append(Prim(v, t, s.cor, s.nome, i, su))
        if len(s.bm.verts): v, t = _bm(s.bm); ps.append(Prim(v, t, s.cor, s.nome, 'solta', 40))
        else: s.bm.free()
        Q.dens, Q.minimo, Q.aresta = guarda
        if fundir: ps = [fundir_prims(ps, fundir, Q.fundido[s.nome] if isinstance(Q.fundido, dict) else Q.fundido, s.cor, s.nome)]
        if Q.torto: ps = [p.deformar(entortar) for p in ps]
        if Q.variar:
            for p in ps: p.cor *= 1 + RN.uniform(-Q.variar, Q.variar)
        ob = bpy.data.objects.new(s.nome, bpy.data.meshes.new(s.nome)); B.COL.objects.link(ob); REG[ob.name] = ps
        return ob


RN = random.Random(11)


def entortar(v):
    """Leve torto: ondulacao grande e fraca, continua no espaco, para nada sair com regua.
    (noise_vector() do Blender muda de uma execucao para outra, por isso tres noise().)"""
    return np.array([p + Q.torto * np.array([noise.noise(V(p) * 1.7 + V(k)) for k in ((5, 9, 2), (1, 4, 8), (7, 3, 6))]) * (1, 1, min(1, abs(p[2]) * 6)) for p in v])


for m in (B, C, P, An, T): m.G = GLeve


# ------------------------------------------------------------------ fundir e simplificar
def _avaliar(v, t, *mods):
    me = bpy.data.meshes.new('tmp'); me.from_pydata([tuple(x) for x in v], [], [tuple(map(int, x)) for x in t])
    ob = bpy.data.objects.new('tmp', me); bpy.context.scene.collection.objects.link(ob)
    for tipo, kw in mods:
        md = ob.modifiers.new(tipo, tipo)
        for k, x in kw.items(): setattr(md, k, x)
    dg = bpy.context.evaluated_depsgraph_get(); ev = ob.evaluated_get(dg); m2 = ev.to_mesh(); m2.calc_loop_triangles()
    n, q = len(m2.vertices), len(m2.loop_triangles)
    vv, tt = np.zeros(n * 3), np.zeros(q * 3, int)
    m2.vertices.foreach_get('co', vv); m2.loop_triangles.foreach_get('vertices', tt)
    ev.to_mesh_clear(); bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)
    return fixo(vv.reshape(-1, 3), tt.reshape(-1, 3))


def juntar(ps):
    v, t, n = [], [], 0
    for p in ps: v.append(p.v); t.append(p.t + n); n += len(p.v)
    return np.concatenate(v), np.concatenate(t)


def fundir_prims(ps, voxel, alvo, cor, nome, alisar=6):
    v, t = juntar(ps)
    v, t = _avaliar(v, t, ('REMESH', dict(mode='VOXEL', voxel_size=voxel)), ('SMOOTH', dict(iterations=alisar)))
    return simplificar(Prim(v, t, cor, nome, 0, 180), alvo)


def simplificar(p, alvo):
    """Baixa os triangulos e guarda a normal da malha fina: silhueta leve, sombra de massa inteira."""
    if len(p.t) <= alvo: return p
    v, t = _avaliar(p.v, p.t, ('DECIMATE', dict(ratio=alvo / len(p.t), use_collapse_triangulate=True)))
    q = Prim(v, t, p.cor[0], p.nome, p.i, 180, alfa=p.alfa[0]); q.nomecor = p.nomecor; q.tinge = p.tinge
    bvh = BVHTree.FromPolygons(p.v.tolist(), p.t.tolist()); vn = np.zeros_like(p.v); vn[p.t] = p.cn
    nn = np.zeros_like(v)
    for i, x in enumerate(v):
        c, _, f, _ = bvh.find_nearest(V(x)); tri = p.t[f]; a, b, d = p.v[tri]
        m = np.linalg.lstsq(np.stack([a, b, d], 1), np.array(c), rcond=None)[0]; nn[i] = np.clip(m, 0, 1) @ vn[tri]
    q.cn = uni(uni(nn)[t] + .25 * normais(v, t))
    return q


# ------------------------------------------------------------------ UV em cubo + tangente
EIXOS = np.array([[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]], float)
CIMA = np.array([[0, 0, 1]] * 4 + [[0, 1, 0]] * 2, float)
DIR = np.cross(CIMA, EIXOS)


def uv_cubo(p, sorteio, frente=1.0):
    """1 unidade de UV = 1 m. Tangente analitica (direcao em que U cresce), w sempre +1."""
    a = p.v[p.t]; fn = uni(np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]) + 1e-9)
    ax = np.argmax(fn @ EIXOS.T * np.array([1, 1, 1, frente, 1, 1]), 1)
    des = np.array([[sorteio.random(), sorteio.random()] for _ in range(6)])
    u = np.einsum('mkj,mj->mk', a, DIR[ax]) + des[ax, 0:1]
    w = np.einsum('mkj,mj->mk', a, CIMA[ax]) + des[ax, 1:2]
    p.uv = np.stack([u, 1 - w], -1); p.tg = np.repeat(DIR[ax][:, None], 3, 1); return p


# ------------------------------------------------------------------ corte do que nao se ve e oclusao
def _direcoes(n, cima):
    i = np.arange(n) + .5; z = i / n if cima else 1 - 2 * i / n
    a = math.pi * (1 + 5 ** .5) * i; r = np.sqrt(np.maximum(0, 1 - z * z)); return np.stack([r * np.cos(a), r * np.sin(a), z], 1)


def cortar_escondidos(ps, quais=None, oclusores=None, n=56, ceu=True, fino=False):
    """Tira triangulo que nenhuma direcao do ceu alcanca (dentro de outra peca, colado no chao). `fino` olha mais pontos por triangulo."""
    v, t = juntar(oclusores or ps); bvh = BVHTree.FromPolygons(v.tolist(), t.tolist())
    D = _direcoes(n if ceu else 2 * n, ceu); D = D[np.argsort(-np.abs(D[:, 2] - .55) * -1)]; Dv = [V(d) for d in D]; saida = []
    for p in ps:
        if quais and p not in quais: saida.append(p); continue
        a = p.v[p.t]; fn = uni(np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]) + 1e-12); c = a.mean(1)
        am = np.concatenate([c[:, None], a * .86 + c[:, None] * .14, (a[:, [0, 1, 2]] + a[:, [1, 2, 0]]) * .47 + c[:, None] * .06], 1)
        if fino: am = np.concatenate([am, a * .55 + c[:, None] * .45, (a[:, [0, 1, 2]] * 2 + a[:, [1, 2, 0]]) * .32 + c[:, None] * .04, (a[:, [0, 1, 2]] + a[:, [1, 2, 0]] * 2) * .32 + c[:, None] * .04], 1)
        dot = fn @ D.T; ok = np.zeros(len(p.t), bool)
        for i in range(len(p.t)):
            o = [V(x + fn[i] * 6e-4) for x in am[i]]
            for k in np.nonzero(dot[i] > .02)[0]:
                if any(bvh.ray_cast(x, Dv[k])[0] is None for x in o): ok[i] = True; break
        if ok.any(): saida.append(p.copia(ok))
    return saida


FORCA_AO = .45


def oclusao(pos, nor, bvh, alcance, chao=True, n=40):
    """0 = aberto, 1 = fechado. Raios com peso de cosseno; o chao e um plano em z=0."""
    i = np.arange(n) + .5; r = np.sqrt(i / n); a = math.pi * (1 + 5 ** .5) * i
    base = np.stack([r * np.cos(a), r * np.sin(a), np.sqrt(1 - r * r)], 1); out = np.zeros(len(pos))
    for k, (p, m) in enumerate(zip(pos, nor)):
        x = np.array([1., 0, 0]) if abs(m[0]) < .8 else np.array([0, 1., 0])
        x = uni(np.cross(x, m)); D = base @ np.stack([x, np.cross(m, x), m]); o = V(p + m * .004); s = 0.
        for d in D:
            h = bvh.ray_cast(o, V(d), alcance)[3]; z = alcance if h is None else h
            if chao and d[2] < -1e-3: z = min(z, max(0, -o.z / d[2]))
            s += (1 - z / alcance) ** .8 if z < alcance else 0
        out[k] = s / n
    return out


def fechar(ps, alcance=.5, chao=True, oclusores=None, ganho=1.35, corte=.08):
    """Junta tudo numa malha so, com a oclusao pintada: dicionario pronto para o glb."""
    pos = np.concatenate([p.v[p.t].reshape(-1, 3) for p in ps]); nor = np.concatenate([p.cn.reshape(-1, 3) for p in ps])
    z = np.linalg.norm(nor, axis=1) < .5          # lasca sem area: usa a normal da face, ou para cima
    if z.any(): a = pos.reshape(-1, 3, 3); f = np.repeat(uni(np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]) + [0, 0, 1e-9]), 3, 0); nor[z] = f[z]
    uv = np.concatenate([p.uv.reshape(-1, 2) for p in ps]); tg = np.concatenate([p.tg.reshape(-1, 3) for p in ps])
    cor = np.concatenate([np.repeat(p.cor, 3, 0) for p in ps]); alfa = np.concatenate([np.repeat(p.alfa, 3) for p in ps])
    tg = tg - nor * (tg * nor).sum(1, keepdims=True); ruim = np.linalg.norm(tg, axis=1) < 1e-4
    tg[ruim] = np.cross(nor[ruim], [0.3, .5, .8]); tg = uni(tg)
    v, t = juntar(oclusores or ps); bvh = BVHTree.FromPolygons(v.tolist(), t.tolist())
    ch = np.round(np.concatenate([pos, nor], 1), 4); _, um, inv = np.unique(ch, axis=0, return_index=True, return_inverse=True)
    inv = inv.reshape(-1); oc = oclusao(pos[um], nor[um], bvh, alcance, chao)
    # alisa entre vizinhos, para nao sobrar mancha de um vertice so
    tri = inv.reshape(-1, 3); viz = np.zeros(len(oc)); q = np.zeros(len(oc))
    for a, b in ((0, 1), (1, 2), (2, 0)):
        for x, y in ((a, b), (b, a)): np.add.at(viz, tri[:, x], oc[tri[:, y]]); np.add.at(q, tri[:, x], 1)
    oc = .6 * oc + .4 * viz / np.maximum(q, 1)
    k = 1 - FORCA_AO * np.clip((oc - corte) * ganho, 0, 1)[inv]; k[alfa < .01] = 1
    rgba = np.concatenate([np.clip(cor * k[:, None], 0, 1), alfa[:, None]], 1)
    junta = np.concatenate([p.junta[p.t].reshape(-1) if isinstance(p.junta, np.ndarray) else np.full(len(p.t) * 3, p.junta if isinstance(p.junta, int) else 0) for p in ps])      # um osso por pedaco, ou um por vertice (barra de saia)
    tinge = np.concatenate([np.full(len(p.t) * 3, p.tinge) for p in ps])
    tudo = np.concatenate([pos, nor, tg, uv, rgba, junta[:, None], tinge[:, None]], 1)
    _, um, inv = np.unique(np.round(tudo, 5), axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1)
    # ordem original dos vertices ajuda o cache da GPU
    ordem = np.argsort(um); novo = np.empty(len(um), int); novo[ordem] = np.arange(len(um)); um = um[ordem]; idx = novo[inv]
    tri = idx.reshape(-1, 3); bom = (tri[:, 0] != tri[:, 1]) & (tri[:, 1] != tri[:, 2]) & (tri[:, 0] != tri[:, 2]); idx = tri[bom].reshape(-1)
    return dict(pos=pos[um], nor=nor[um], tg=tg[um], uv=uv[um], cor=rgba[um], junta=junta[um].astype(int), tinge=tinge[um], idx=idx)


# ------------------------------------------------------------------ modelar
def comecar():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    e = gerar.ESTILOS['4_massinha']; e.mats = {}; e.cores = dict(e.cores, **T.SECO, **EXTRA); B.usar(e); B.mat = lambda n: None
    REG.clear()


def modelar(fn, *a, **k):
    """Roda uma funcao de modelagem e devolve os pedacos (ainda soltos) e os objetos."""
    B.RNG = random.Random(7); RN.seed(11); _SEME[0] = 0
    col = bpy.data.collections.new('x'); bpy.context.scene.collection.children.link(col); B.COL = col
    r = fn(*a, **k); obs = list(col.objects); ps = []
    for o in obs:
        for p in REG.get(o.name, ()): ps.append(p)
    return ps, obs, r


def limpar():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    for m in list(bpy.data.meshes): bpy.data.meshes.remove(m)
    for c in list(bpy.data.collections): bpy.data.collections.remove(c)
    REG.clear()


def aparar_chao(ps, z=-.02):
    """O que esta enterrado some; o que passa um pouco do chao e achatado em `z`."""
    out = []
    for p in ps:
        if p.v[:, 2].min() < z:
            p = p.copia((p.v[p.t][:, :, 2] > 0).any(1)); p.v = np.concatenate([p.v[:, :2], np.maximum(p.v[:, 2:], z)], 1)
        if len(p.t): out.append(p)
    return out


def contar(ps): return sum(len(p.t) for p in ps)


def caber(faz, limite, escala=(26, 24, 22, 20, 18, 16, 14, 12, 11, 10, 9, 8, 7, 6), **q):
    """Modela com a maior densidade que cabe no limite. `faz()` devolve a lista de pedacos ja cortada."""
    velho = {k: getattr(Q, k) for k in q}
    for k, x in q.items(): setattr(Q, k, x)
    for d in escala:
        Q.dens = d; ps = faz(); n = contar(ps)
        if n <= limite: break
    else: raise SystemExit(f'nao coube: {n} > {limite}')
    for k, x in velho.items(): setattr(Q, k, x)
    return ps, d
