"""Peças comuns às zonas canil, vila e pavilhão: área andável por retângulos, madeira com veio certo, casas, móveis, troféus, grades.
Uso: from z_comum import *  (já traz tudo de cena.py). Medidas em metros, giros em graus; frente das peças = -Y local."""
import json, os
import cena
from cena import *
# ================================================================== área andável exata (retângulos + cápsulas)
AREA = dict(ret=[], cap=[], tret=[], tcap=[])
def _ret(l, x, y):
    m = np.full(np.shape(x), 1e9)
    for x0, y0, x1, y1 in l: dx, dy = np.maximum(x0 - x, x - x1), np.maximum(y0 - y, y - y1); m = np.minimum(m, np.hypot(np.maximum(dx, 0), np.maximum(dy, 0)) + np.minimum(np.maximum(dx, dy), 0))
    return m
def area(ret=(), cap=(), tret=(), tcap=(), **k):
    """ret/cap: onde se pode andar. tret/tcap: calçada e chão plano. k: opções de define()"""
    AREA.update(ret=list(ret), cap=list(cap), tret=list(tret), tcap=list(tcap)); f = lambda r, c: (lambda x, y: np.minimum(_ret(AREA[r], np.asarray(x, float), np.asarray(y, float)), cena._caps(AREA[c], np.asarray(x, float), np.asarray(y, float)))); cena.dist = f('ret', 'cap'); cena.pathd = f('tret', 'tcap'); define(list(cap), list(tcap), **k)
D = lambda x, y: float(cena.dist(np.array(float(x)), np.array(float(y)))); T = lambda x, y: float(cena.pathd(np.array(float(x)), np.array(float(y))))
def fura_chao(*rets):
    """tira do terreno as faces cobertas por piso de construção"""
    q = G['chao']; v = np.array(q['v']); dentro = lambda f: any(all(x0 <= v[i][0] <= x1 and y0 <= v[i][1] <= y1 for i in f) for x0, y0, x1, y1 in rets); k = [i for i, f in enumerate(q['f']) if not dentro(f)]; q['f'] = [q['f'][i] for i in k]; q['uv'] = [q['uv'][i] for i in k]; q['ang'] = [q['ang'][i] for i in k]
def piso(m, x0, y0, x1, y1, z=.03, passo=1.5, sc=.4, cima=True, gira=False):
    nx, ny = max(1, round((x1 - x0) / passo)), max(1, round((y1 - y0) / passo)); xs, ys = np.linspace(x0, x1, nx + 1), np.linspace(y0, y1, ny + 1); v = [(x, y, z) for y in ys for x in xs]; w = nx + 1; f = [[j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i] for j in range(ny) for i in range(nx)]
    if not cima: f = [q[::-1] for q in f]
    add(m, v, f, [[((v[k][1], v[k][0]) if gira else (v[k][0], v[k][1])) for k in q] for q in f], 30); G[(f'{PECA[0]}|{m}' if PECA[0] else m)]['uv'][-len(f):] = [[(a * sc, b * sc) for a, b in u] for u in G[(f'{PECA[0]}|{m}' if PECA[0] else m)]['uv'][-len(f):]]
def wall(a, b, h, th=.7, ruin=.5, m='muro', step=1.1, sc=.36, holes=(), base=None, collide=True, seed=0, cortes=None, costas=True):
    """como em cena.py, com cortes em altura e ao lado dos vãos (a sombra assada fica certa) e sem faces escondidas entre os trechos"""
    a, b = V(*a), V(*b); L = np.linalg.norm(b - a); d = (b - a) / L; nr = V(-d[1], d[0]); n = max(1, round(L / step)); rr = random.Random(seed + int(L * 10)); fixo = [q for ho in holes for q in (ho[0] - ho[1] / 2, ho[0] + ho[1] / 2)]; extra = [q for ho in holes for q in (ho[0] - ho[1] / 2 - .6, ho[0] + ho[1] / 2 + .6) if 0 < q < L]; ts = [q for q in [i * L / n for i in range(n + 1)] if all(abs(q - e) > .35 for e in fixo + extra) or q in (0, L)]; ts = sorted(set(ts + fixo + extra)); ph = rr.random() * 9
    cortes = ((.7, 2.3, 4.4) if h > 2.9 else (.7,) if h > 1.8 else ()) if cortes is None else cortes; tops = [h * (1 - ruin * (.5 + .5 * math.sin(t * .55 + ph)) * (.55 + .45 * rr.random())) if ruin else h for t in ts]; vao = lambda i: next((q for q in holes if 0 <= i < len(ts) - 1 and abs((ts[i] + ts[i + 1]) / 2 - q[0]) < q[1] / 2), None)
    for i in range(len(ts) - 1):
        t0, t1 = ts[i], ts[i + 1]; ho = vao(i); h0, h1 = tops[i], tops[i + 1]; sp = [(0, None)] if not ho else ([(0, ho[3])] if ho[3] > 0 else []) + ([(ho[3] + ho[2], None)] if ho[3] + ho[2] < min(h0, h1) else [])
        for z0, z1 in sp:
            P0, P1 = a + d * t0, a + d * t1; gz = 0 if base is None else base; e0, e1 = (z1, z1) if z1 is not None else (h0, h1); b0, b1 = (((Hh(*P0) if base is None else base) - .3, (Hh(*P1) if base is None else base) - .3) if z0 == 0 else (gz + z0, gz + z0)); zs = [c for c in cortes if z0 + .5 < c < min(e0, e1) - .4]; lin = [(b0, b1)] + [(gz + c, gz + c) for c in zs] + [(gz + e0, gz + e1)]; k = len(lin); vs = [(*(P + nr * th / 2 * s_), l[j]) for l in lin for j, P in ((0, P0), (1, P1)) for s_ in (-1, 1)]       # por linha: 0 frente t0, 1 costas t0, 2 frente t1, 3 costas t1
            u = lambda t, z: (t * sc, (z - gz) * sc); f, uv = [], []; pf = lambda fc, us: (f.append(fc), uv.append(us))
            for q in range(k - 1):
                o, w = q * 4, q * 4 + 4; (z00, z01), (z10, z11) = lin[q], lin[q + 1]; pf([o, o + 2, w + 2, w], [u(t0, z00), u(t1, z01), u(t1, z11), u(t0, z10)])
                if costas: pf([o + 3, o + 1, w + 1, w + 3], [u(t1, z01), u(t0, z00), u(t0, z10), u(t1, z11)])
                if i == 0 or vao(i - 1) is not ho and (ho is None or z1 is None and False): pf([o + 1, o, w, w + 1], [u(0, z00), u(th, z00), u(th, z10), u(0, z10)])
                if i == len(ts) - 2 or vao(i + 1) is not ho and ho is None: pf([o + 2, o + 3, w + 3, w + 2], [u(0, z01), u(th, z01), u(th, z11), u(0, z11)])
            w = (k - 1) * 4; pf([w, w + 2, w + 3, w + 1], [u(t0, gz), u(t1, gz), u(t1, gz + th), u(t0, gz + th)]); (pf([0, 1, 3, 2], [u(t0, gz), u(t0, gz + th), u(t1, gz + th), u(t1, gz)]) if z0 > 0 else None); add(m, vs, f, uv, 30)
    if collide:
        cur = 0.
        for ho in sorted(q for q in holes if q[3] < .4): seg(a + d * cur, a + d * (ho[0] - ho[1] / 2), th / 2 + .32); cur = ho[0] + ho[1] / 2
        seg(a + d * cur, b, th / 2 + .32)
def cantos(c, rot, w, h, hw, hh, th=.6, m='muro', N=5, bw=.38, sc=.36):
    """fecha os cantos entre um vão reto (hw x hh) e o arco apontado (w x h) que fica dentro dele"""
    sp = h - w * .866; M = eul(0, 0, rot); P = [(max(0., w / 2 - (w - w * math.cos(rad(60 * i / N))) + bw * .5 * math.cos(rad(60 * i / N))), sp + w * math.sin(rad(60 * i / N)) + bw * .5 * math.sin(rad(60 * i / N))) for i in range(N + 1)]; q = []
    for (x0, z0), (x1, z1) in zip(P, P[1:]):
        if z0 >= hh + .1: break
        if z1 > hh + .1: k = (hh + .1 - z0) / (z1 - z0); x1, z1 = x0 + (x1 - x0) * k, hh + .1
        q.append(((x0, z0), (hw / 2 + .05, z0), (hw / 2 + .05, z1), (x1, z1)))
    for s_ in (-1, 1):
        for k in (-1, 1):
            for f in q: v = [V(k * x, s_ * th / 2, z) @ M.T + V(*c) for x, z in f]; o = (s_ * k > 0); add(m, v if not o else v, [[0, 1, 2, 3] if s_ * k < 0 else [3, 2, 1, 0]], [[(k * x * sc, z * sc) for x, z in (f if s_ * k < 0 else f[::-1])]], 30)
# ================================================================== caixas e vigas com o veio ao longo do comprimento
def bx(m, c, s, rot=0, tilt=(0, 0), sc=.6, taper=1., ang=30, fundo=False):
    x, y, z = s[0] / 2, s[1] / 2, s[2]; k = taper; M = eul(0, 0, rot) @ eul(tilt[0], tilt[1], 0); v = np.array([(-x, -y, 0), (x, -y, 0), (x, y, 0), (-x, y, 0), (-x * k, -y * k, z), (x * k, -y * k, z), (x * k, y * k, z), (-x * k, y * k, z)]) @ M.T + V(*c); L = max(range(3), key=lambda i: s[i]); a, b = R.random() * 3, R.random() * 3
    n = lambda w, h: [(a, b), (a + w * sc, b), (a + w * sc, b + h * sc), (a, b + h * sc)]; g = lambda w, h: [(a, b), (a, b + w * sc), (a + h * sc, b + w * sc), (a + h * sc, b)]
    f = [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7]] + ([[3, 2, 1, 0]] if fundo else []); px, py = (g if L == 0 else n), (g if L == 1 else n); u = [px(s[0], z), py(s[1], z), px(s[0], z), py(s[1], z), px(s[0], s[1])] + ([px(s[0], s[1])] if fundo else []); add(m, v, f, u, ang)
def viga(m, a, b, w=.18, h=None, sc=.6, gira=0., pontas=True, w2=None):
    """viga de seção w x h entre dois pontos 3D"""
    a, b = V(*a), V(*b); h = h or w; d = b - a; L = np.linalg.norm(d); d /= L; u = V(0, 0, 1) if abs(d[2]) < .95 else V(0, 1, 0); s = np.cross(d, u); s /= np.linalg.norm(s); t = np.cross(s, d); c, e = math.cos(rad(gira)), math.sin(rad(gira)); s, t = s * c + t * e, t * c - s * e; k = (w2 or w) / w
    v = [p + s * i * w / 2 * q + t * j * h / 2 * q for p, q in ((a, 1), (b, k)) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; o, q = R.random() * 3, R.random() * 3; f = [[i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4] for i in range(4)] + ([[3, 2, 1, 0], [4, 5, 6, 7]] if pontas else []); uv = [[(o, q), (o + (w, h, w, h)[i] * sc, q), (o + (w, h, w, h)[i] * sc, q + L * sc), (o, q + L * sc)] for i in range(4)] + ([[(o, q), (o + w * sc, q), (o + w * sc, q + h * sc), (o, q + h * sc)]] * 2 if pontas else []); add(m, v, [q[::-1] for q in f], [q[::-1] for q in uv], 30)
def tubo(m, pts, r=.05, n=5, sc=1., ang=80, fim=None):
    """tubo por qualquer caminho, sem torcer nas curvas (o loft inverte os anéis que descem)"""
    P = [V(*p) for p in pts]; k = len(P); rs = r if isinstance(r, (list, tuple)) else [r] * k; T = [P[min(i + 1, k - 1)] - P[max(i - 1, 0)] for i in range(k)]; T = [t / (np.linalg.norm(t) or 1) for t in T]
    F = V(0, -1, 0) if abs(T[0][1]) < .9 else V(0, 0, 1); v, L, ini = [], [0.], []
    for i in range(k):
        F = F - T[i] * F.dot(T[i]); F = F / (np.linalg.norm(F) or 1); X = np.cross(T[i], F); i and L.append(L[-1] + np.linalg.norm(P[i] - P[i - 1])); ini.append(len(v))
        v += [P[i]] if rs[i] <= 1e-6 else [P[i] + (X * math.sin(2 * math.pi * j / n) + F * math.cos(2 * math.pi * j / n)) * rs[i] for j in range(n)]
    per = 2 * math.pi * max(rs) / n * sc; f, uv = [], []; g = lambda i, j: ini[i] + (0 if rs[i] <= 1e-6 else j % n)
    for i in range(k - 1):
        for j in range(n):
            q = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]
            if rs[i] <= 1e-6: del q[1]
            elif rs[i + 1] <= 1e-6: del q[3]
            f.append([g(*c) for c in q]); uv.append([(c[1] * per, L[c[0]] * sc) for c in q])
    A = np.array(v); vote = sum(np.cross(A[q[1]] - A[q[0]], A[q[2]] - A[q[0]]).dot(A[q].mean(0) - (P[i // n] + P[i // n + 1]) / 2) for i, q in enumerate(f))
    if vote < 0: f, uv = [q[::-1] for q in f], [q[::-1] for q in uv]
    add(m, v, f, uv, ang)
def vigao(m, a, b, w=.3, h=None, sc=.6, folga=.4):
    """viga com as pontas enterradas em paredes: dois cortes perto das pontas para a sombra assada não escurecer tudo"""
    a, b = V(*a), V(*b); d = b - a; L = np.linalg.norm(d); d /= L; q = [a, a + d * folga, b - d * folga, b]; [viga(m, x, y, w, h, sc, pontas=False) for x, y in zip(q, q[1:])]
def aro(P, m, w, h, b=.13, e=.15, y=0., z=0., sc=1.4):
    """moldura retangular inteiriça com cantos em meia-esquadria"""
    pf = [(b / 2, 0), (b / 2, -e), (-b / 2, -e * .7), (-b / 2, 0)]; c = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; v = [P.p(sx * (w / 2 + o), y + d, z + sz * (h / 2 + o)) for sx, sz in c for o, d in pf]; f, uv = [], []
    for i in range(4):
        l = (w, h, w, h)[i]
        for j in range(3): A, B = i * 4, (i + 1) % 4 * 4; f.append([A + j, B + j, B + j + 1, A + j + 1]); uv.append([(j * .14 * sc, 0), (j * .14 * sc, l * sc), ((j + 1) * .14 * sc, l * sc), ((j + 1) * .14 * sc, 0)])
    add(m, v, f, uv, 30)
def folha(m, pts, sc=.6, ang=60, uv=None):
    """grade de pontos 3D [linhas][colunas] (telhados, panos). v cresce com as linhas"""
    p = grid('f', pts); part(m, p, sc, ang=ang) if uv is None else add(m, p.v, p.f, [[(uv[0] + a * (uv[2] - uv[0]), uv[1] + b * (uv[3] - uv[1])) for a, b in u] for u in p.uv], ang)
CEL = dict(javali=0, sapo=1, coruja=2, lampreia=3, raspado=4, marca=5, riscos=6, edito=7)
def _cel(c, a, b): c = CEL.get(c, c); return ((c % 4 + .004 + a * .992) / 4, (1 - c // 4 + .004 + b * .992) / 2)
class Loc:
    """referencial de uma peça: origem (x, y), giro em graus, chão z. Tudo em medidas locais."""
    def __init__(s, x, y, rot=0, z=None): s.x, s.y, s.r = x, y, rot; s.z = Hh(x, y) if z is None else z; s.M = eul(0, 0, rot)
    def p(s, x, y, z=0.): q = s.M @ V(x, y, 0); return (float(s.x + q[0]), float(s.y + q[1]), s.z + z)
    def xy(s, x, y): return s.p(x, y)[:2]
    def sub(s, x, y, z=0., rot=0): p = s.p(x, y, z); return Loc(p[0], p[1], s.r + rot, p[2])
    def bx(s, m, c, t, rot=0, tilt=(0, 0), **k): bx(m, s.p(*c), t, s.r + rot, tilt, **k)
    def viga(s, m, a, b, w=.18, h=None, **k): viga(m, s.p(*a), s.p(*b), w, h, **k)
    def tubo(s, m, pts, r=.05, **k): tubo(m, [s.p(*p) for p in pts], r, **k)
    def folha(s, m, pts, sc=.6, **k): folha(m, [[s.p(*p) for p in l] for l in pts], sc, **k)
    def part(s, m, p, sc=.6, at=(0, 0, 0), rot=0, ang=45): part(m, p, sc, s.p(*at), s.r + rot, ang)
    def col(s, x, y, r): col(*s.xy(x, y), r)
    def seg(s, a, b, w=.4): seg(s.xy(*a), s.xy(*b), w)
    def luz(s, x, y, z, *a, **k): luz(*s.p(x, y, z), *a, **k)
    def wall(s, a, b, h, th=.4, **k): k.setdefault('base', s.z); k.setdefault('ruin', 0); wall(s.xy(*a), s.xy(*b), h, th, **k)
    def painel(s, m, x0, x1, z0, z1, y=0., nx=4, nz=3, sc=.5):
        """parede lisa virada para -Y local, em grade, para a sombra assada ficar suave"""
        xs, zs = np.linspace(x0, x1, nx + 1), np.linspace(z0, z1, nz + 1); v = [s.p(x, y, z) for z in zs for x in xs]; w = nx + 1; f = [[j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i] for j in range(nz) for i in range(nx)]; P = [(x * sc, z * sc) for z in zs for x in xs]; add(m, v, f, [[P[k] for k in q] for q in f], 30)
    def pinta(s, c, x, y, z, w, h, rot=0, m='z_brasao', tilt=0):
        """decalque do atlas de brasões, centrado em (x, y, z), virado para -Y local"""
        e = eul(0, 0, rot) @ eul(tilt, 0, 0); v = [s.p(x + q[0], y + q[1], z + q[2]) for q in (e @ V(a * w / 2, 0, b * h / 2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)))]; add(m, v, [[0, 1, 2, 3]], [[_cel(c, a, b) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]], 30)
    def escudo(s, c, x, y, z, k=1., rot=0, tilt=0, giro=0, esp=.07, borda='ferro'):
        """escudo com brasão pintado"""
        o = [(.06, .96), (.94, .96), (.94, .50), (.86, .28), (.70, .12), (.5, .015), (.30, .12), (.14, .28), (.06, .50)][::-1]; q = plate('e', [((a - .5) * k, (b - .5) * k) for a, b in o], esp); M = eul(0, 0, rot) @ eul(tilt, 0, 0) @ eul(0, giro, 0); w = q.v @ M.T; w = np.array([s.p(x + a[0], y + a[1], z + a[2]) for a in w]); n = len(q.f)
        uv = [[_cel(c, .06 + a * .88, .015 + b * .945) for a, b in u] for u in q.uv]; add('z_brasao', w, q.f[:1], uv[:1], 30); add(borda, w, q.f[1:], [[(a * k * .8, b * k * .8) for a, b in u] for u in q.uv[1:]], 30)
# ================================================================== telhados, casas, portas
def telhado(L, m, w, d, h, hr, bei=.45, esp=.22, cede=.14, sc=.5, cols=5, forro='z_tabua', empena=None, x0=0.):
    """duas águas com cumeeira ao longo de x local. w x d = planta, h = altura das paredes, hr = altura do telhado"""
    xs = np.linspace(-w / 2 - bei, w / 2 + bei, cols); s_ = lambda x: -cede * (1 - (2 * x / (w + 2 * bei)) ** 2) + .05 * math.sin(x * 2.3 + L.x); inc = hr / (d / 2)
    for k in (-1, 1):
        ye = d / 2 + bei; ze = h - bei * inc; f = lambda x, t, e=0.: (x0 + x, k * ye * (1 - t), ze + (h + hr - ze) * t + s_(x) * (.4 + .6 * t) + .10 * math.sin(t * math.pi) + e); l = [[f(x, .015, -esp * .9) for x in xs], [f(x, 0) for x in xs], [f(x, .5) for x in xs], [f(x, 1., .02) for x in xs]]; L.folha(m, l if k < 0 else [a[::-1] for a in l], sc, ang=50); b = [[f(x, .015, -esp * .9) for x in xs], [f(x, 1., -esp) for x in xs]]; L.folha(forro, [a[::-1] for a in b] if k < 0 else b, .6)
    for e in (0, -1): x = x0 + xs[e]; p = [(x, k * (d / 2 + bei) * (1 - t), h - bei * inc + (hr + bei * inc) * t + s_(xs[e]) * (.4 + .6 * t) + .10 * math.sin(t * math.pi)) for k, t in ((-1, 0), (-1, .5), (-1, 1), (1, .5), (1, 0))]; q = [(a, b, c - esp) for a, b, c in p]; [add(m, [L.p(*r) for r in (p[i], p[i + 1], q[i + 1], q[i])], [[0, 1, 2, 3] if e else [3, 2, 1, 0]], [[(i, 0), (i + 1, 0), (i + 1, .12), (i, .12)]], 30) for i in range(4)]
    if empena:
        for e in (-1, 1):                          # em fiadas, com vértices no meio, para a sombra assada não escurecer tudo
            x = x0 + e * w / 2; fs = (0, .3, .62); v, uv = [], []
            for f in fs:
                for c in (-1, -.33, .33, 1): y_, z_ = c * d / 2 * (1 - f) * .99, h - .05 + (hr - .12) * f; v.append(L.p(x, y_, z_)); uv.append((y_ * .34, z_ * .34))
            v.append(L.p(x, 0, h + hr - .16)); uv.append((0, (h + hr) * .34)); q = [[j * 4 + i, j * 4 + i + 1, j * 4 + i + 5, j * 4 + i + 4] for j in range(2) for i in range(3)] + [[8 + i, 9 + i, 12] for i in range(3)]; q = q if e > 0 else [k[::-1] for k in q]; add(empena, v, q, [[uv[k] for k in c] for c in q], 30)
def porta(L, x, y, w=1.1, h=2.1, rot=0, marcada=None, m='z_tabua', aro='z_tabua', ferragem=True, z=0., esp=.1):
    P = L.sub(x, y, z, rot); P.bx(m, (0, 0, 0), (w, esp, h), sc=.75); [P.bx(aro, (k * (w / 2 + .08), 0, 0), (.17, .24, h + .1)) for k in (-1, 1)]; P.bx(aro, (0, 0, h + .02), (w + .5, .28, .2), fundo=True)
    if ferragem: [P.bx('ferro', (0, -esp / 2 - .012, h * q), (w * .92, .03, .07)) for q in (.2, .78)]; P.part('ferro', lathe('a', [(.075, 0), (.075, .02), (.05, .02), (.05, 0)], n=6, R=eul(90, 0, 0)), 1, (w * .32, -esp / 2 - .02, h * .47))
    if marcada: P.pinta(marcada, 0, -esp / 2 - .035, h * .56, w * .92, w * .92 * 1.05)
def janela_(L, x, y, z, w=.7, h=.8, rot=0, acesa=True, m='z_tabua'):
    P = L.sub(x, y, z, rot); v = [P.p(a * w / 2, -.02, b * h) for a, b in ((-1, 0), (1, 0), (1, 1), (-1, 1))]; add('janela' if acesa else 'z_breu', v, [[0, 1, 2, 3]], [[(0, 0), (.3, 0), (.3, .3), (0, .3)]], 30); [P.bx(m, (k * w / 2, -.04, -.06), (.1, .14, h + .12)) for k in (-1, 1)]; P.bx(m, (0, -.05, h), (w + .22, .16, .1), fundo=True); P.bx(m, (0, -.07, -.1), (w + .26, .22, .1), fundo=True); P.bx(m, (0, -.04, 0), (.05, .06, h)); P.bx(m, (0, -.04, h * .48), (w, .06, .05), fundo=True)
def casa(x, y, rot, w=6., d=4.6, h=2.5, hr=2.4, luzes=(1,), marcada='marca', cob='z_palha', lado=0, chamine=True, porta_x=-1.2, seed=0, andar=False, torta=1.5):
    """casa de barro e madeira. luzes: índices de janelas acesas (0 e 1 na frente, 2 no lado direito, 3 no esquerdo)"""
    q = random.Random(seed); L = Loc(x, y, rot); L.z = min(Hh(*L.xy(a, b)) for a in (-w / 2, w / 2) for b in (-d / 2, d / 2)) - .05; F = -d / 2
    [L.bx('musgo', (0, k * d / 2, -.3), (w + .5, .5, .85), sc=.4) for k in (-1, 1)]; [L.bx('musgo', (k * w / 2, 0, -.3), (.5, d, .85), sc=.4) for k in (-1, 1)]
    def cx(z0, w, d, h, F):
        for a, b in (((-w / 2, F), (w / 2, F)), ((w / 2, F), (w / 2, -F)), ((w / 2, -F), (-w / 2, -F)), ((-w / 2, -F), (-w / 2, F))): L.wall(a, b, h, .22, m='z_reboco', base=L.z + z0, collide=False, step=1.7, sc=.34, cortes=(.75, h - .5), costas=False)
        for a in (-1, 1):
            for b in (-1, 1): L.viga('z_tabua', (a * w / 2, b * d / 2, z0 - .1), (a * w / 2 + q.uniform(-.05, .05), b * d / 2, z0 + h + .05), .24, pontas=False)
        for b in (-1, 1): L.viga('z_tabua', (-w / 2 - .2, b * (d / 2 + .06), z0 + h - .24), (w / 2 + .2, b * (d / 2 + .06), z0 + h - .24 + q.uniform(-.05, .05)), .2); L.viga('z_tabua', (-w / 2, b * (d / 2 + .03), z0 + .02), (w / 2, b * (d / 2 + .03), z0 + .02), .18, pontas=False)
        for a in (-1, 1): L.viga('z_tabua', (a * (w / 2 + .06), -d / 2, z0 + h - .1), (a * (w / 2 + .06), d / 2, z0 + h - .1), .2, pontas=False); L.viga('z_tabua', (a * (w / 2 + .03), -d / 2, z0 + .1), (a * (w / 2 + .03), d * .1, z0 + h), .13, pontas=False)
        L.viga('z_tabua', (w * .5 - .1, F - .04, z0 + .1), (w * .5 - 1., F - .04, z0 + h), .13, pontas=False); L.viga('z_tabua', (-w / 6, F - .04, z0), (-w / 6 + .05, F - .04, z0 + h), .15, pontas=False)
    cx(0, w, d, h, F); H = h; W2, D2 = w, d
    if andar: cx(h + .05, w + .7, d + .7, h * .85, -(d + .7) / 2); H = h * 1.85 + .05; W2, D2 = w + .7, d + .7; [janela_(L, a, -D2 / 2 - .13, h + .75, .62, .75, acesa=i in luzes) for i, a in ((4, -w * .28), (5, w * .22))]; [L.viga('z_tabua', (a, F + .2, h), (a, -D2 / 2 - .1, h), .16) for a in np.linspace(-w / 2, w / 2, 5)]
    telhado(L, cob, W2, D2, H, hr, empena='z_reboco', cols=5); porta(L, porta_x * w / 6, F - .16, 1.05, 2.0, marcada=marcada, z=.1); L.bx('pedra', (porta_x * w / 6, F - .75, -.1), (1.5, .8, .22), q.uniform(-4, 4))
    janela_(L, w * .20, F - .13, 1.15, .75, .72, acesa=0 in luzes); janela_(L, w / 2 + .13, d * .05, 1.15, .7, .75, rot=90, acesa=2 in luzes)
    if chamine: L.bx('muro', (w * .28, d * .30, H * .5), (.95, .85, hr + H * .55 + .5), sc=.45, taper=.8); L.bx('pedra', (w * .28, d * .30, H + hr + .45), (1., .9, .16))
    [L.seg(a, b, .34) for a, b in (((-w / 2, F), (w / 2, F)), ((w / 2, F), (w / 2, -F)), ((w / 2, -F), (-w / 2, -F)), ((-w / 2, -F), (-w / 2, F)))]; L.seg((-w / 2, 0), (w / 2, 0), d / 2); return L
# ================================================================== objetos
def arvore(x, y, h, seed, r=.32, dens=.62):
    """árvore de fundo: a de cena.py sem as raízes, que ninguém vê de longe"""
    velho = cena.part; cena.part = lambda m, p, *a, **k: None if getattr(p, 'name', '') == 'rz' else velho(m, p, *a, **k)
    try: tree(x, y, h, seed, r, col_=False, dens=dens, lod=1)
    finally: cena.part = velho
def barril(x, y, r=.38, h=.95, z=None, deitado=None, m='z_tabua', cheio=False, c=True):
    z = Hh(x, y) - .04 if z is None else z; Q = eul(90, 0, deitado) if deitado is not None else np.eye(3); at = (x, y, z + (r if deitado is not None else 0)); o = V(0, 0, h / 2) if deitado is not None else V(0, 0, 0)
    for mt, p, s in [(m, lathe('b', [(r * .80, 0), (r * 1.0, h * .3), (r * 1.05, h * .5), (r * 1.0, h * .7), (r * .8, h), (r * .70, h * .985), (0, h * .94)], n=9), .9)] + [('ferro', lathe('a', [(r * a, h * b), (r * a, h * (b + .07))], n=9), 1) for a, b in ((.98, .16), (1.03, .74))]: p.v = (p.v - o) @ Q.T; part(mt, p, s, at, 0, 40)
    if c and not PECA[0]: col(x, y, r + .28)
def caixa(x, y, s=.8, rot=0, z=None, c=True):
    z = Hh(x, y) - .04 if z is None else z; L = Loc(x, y, rot, z); L.bx('z_tabua', (0, 0, 0), (s, s, s * .85), sc=.9); [L.bx('z_tabua', (a * s * .46, b * s * .46, -.01), (.09, .09, s * .88)) for a in (-1, 1) for b in (-1, 1)]; L.bx('z_tabua', (0, -s * .5, s * .72), (s, .05, .1)); 
    if c and not PECA[0]: col(x, y, s * .62 + .2)
def roda(L, x, y, z, r=.55, rot=0, tilt=0, n=10, m='z_tabua'):
    M = eul(0, 0, rot) @ eul(90 + tilt, 0, 0); P = L.sub(x, y, z)
    for mt, p, s in ((m, lathe('r', [(r, -.045), (r, .045), (r * .84, .045), (r * .84, -.045), (r, -.045)], n=n), 1.), (m, lathe('c', [(0, -.12), (.10, -.12), (.10, .12), (0, .12)], n=6), 1.)): p.v = p.v @ M.T; P.part(mt, p, s, ang=40)
    for i in range(6): a = i * math.pi / 3; e = M @ V(math.cos(a) * r * .9, math.sin(a) * r * .9, 0); P.viga(m, (0, 0, 0), tuple(e), .07, .05, pontas=False)
def corrente(m, a, b, folga=.3, n=6, r=.022):
    """corrente frouxa entre dois pontos: fita em cruz, barata"""
    a, b = V(*a), V(*b); ps = [a + (b - a) * t - V(0, 0, folga * 4 * t * (1 - t)) for t in np.linspace(0, 1, n)]; tubo(m, [tuple(p) for p in ps], r, 3, 2.)
def tigela(x, y, z=None, r=.17, m='ferro'): part(m, lathe('t', [(0, .02), (r * .7, 0), (r, .09), (r * .9, .095), (r * .62, .03), (0, .03)], n=9), 1.2, (x, y, Hh(x, y) if z is None else z), 0, 40)
def ossinho(x, y, rot=0, s=1., z=None):
    z = Hh(x, y) + .03 if z is None else z; L = Loc(x, y, rot, z); L.part('z_osso', loft('o', [((-.17 * s, 0, 0), .0, 0), ((-.16 * s, 0, 0), .045 * s, .03 * s), ((-.11 * s, 0, 0), .02 * s, .02 * s), ((.11 * s, 0, 0), .02 * s, .02 * s), ((.16 * s, 0, 0), .045 * s, .03 * s), ((.17 * s, 0, 0), 0, 0)], n=5), 1.5)
def cranio(L, x, y, z, s=1., rot=0, tilt=0, chifre=0.):
    """crânio de bicho visto de frente (-Y); chifre > 0 põe galhada"""
    P = L.sub(x, y, z, rot); M = eul(tilt, 0, 0); f = lambda *p: tuple(M @ V(*p) * s); r = [((0, .10, .04), 0, 0), ((0, .08, .04), .09, .08), ((0, -.02, .05), .12, .11), ((0, -.12, .02), .085, .075), ((0, -.27, -.03), .05, .045), ((0, -.34, -.05), .035, .03), ((0, -.35, -.05), 0, 0)]; P.part('z_osso', loft('c', [(f(*c), a * s, b * s, tuple(M @ V(0, -1, .05))) for c, a, b in r], n=8, front=(0, 0, 1)), 1.4, ang=40)
    for k in (-1, 1): e = lathe('o', [(.034 * s, 0), (0, .008 * s)], n=6, R=zto(M @ V(k * .75, -.62, .3))); P.part('z_breu', e, 1, f(k * .082, -.085, .07))
    if chifre: galhada(P, 0, .0, 0, s * chifre, M, .10 * s)
def galhada(P, x, y, z, s=1., M=np.eye(3), dz=.1, pontas=3, m='z_osso'):
    for k in (-1, 1):
        f = lambda *p: tuple(V(x, y, z) + M @ (V(*p) * s) + V(0, 0, dz)); H = [(k * .05, 0, 0), (k * .22, .06, .12), (k * .38, .05, .34), (k * .42, -.03, .60), (k * .34, -.10, .84)]; P.tubo(m, [f(*p) for p in H], [.032 * s, .028 * s, .025 * s, .02 * s, 0.], n=5, sc=1.2)
        for i, d in ((1, (k * .02, -.20, .20)), (2, (k * .20, -.02, .24)), (3, (k * .22, .04, .20)))[:pontas]: a = V(*H[i]); P.tubo(m, [f(*a), f(*(a + V(*d) * .55)), f(*(a + V(*d) + V(0, 0, .06)))], [.022 * s, .016 * s, 0.], n=4, sc=1.2)
def trofeu(L, x, y, z, bicho='javali', s=1., rot=0, m=None, placa=True):
    """cabeça empalhada numa placa, virada para -Y local"""
    P = L.sub(x, y, z, rot); q = lambda *p: tuple(V(*p) * s); m = m or 'z_pelo'
    if placa: o = [(-.30, .36), (-.36, .05), (-.26, -.30), (0, -.46), (.26, -.30), (.36, .05), (.30, .36), (0, .44)][::-1]; e = plate('p', [(a * s, b * s) for a, b in o], .07 * s); P.part('z_tabua', e, .8, (0, -.03 * s, 0))
    an = {'javali': [((0, 0, .02), .25, .30), ((0, -.18, .05), .25, .31), ((0, -.36, .03), .21, .25), ((0, -.54, -.05), .14, .165), ((0, -.72, -.12), .095, .10), ((0, -.80, -.14), .10, .095), ((0, -.815, -.14), 0, 0)],
          'cervo': [((0, 0, -.12), .17, .26), ((0, -.18, .02), .15, .21), ((0, -.32, .20), .13, .15), ((0, -.42, .26), .125, .125), ((0, -.56, .18), .085, .095), ((0, -.72, .08), .058, .062), ((0, -.76, .06), 0, 0)],
          'lobo': [((0, 0, 0), .24, .27), ((0, -.18, .04), .23, .25), ((0, -.32, .06), .19, .18), ((0, -.42, .02), .125, .12), ((0, -.60, -.05), .07, .07), ((0, -.66, -.05), .06, .055), ((0, -.67, -.05), 0, 0)],
          'urso': [((0, 0, 0), .32, .34), ((0, -.22, .05), .31, .32), ((0, -.40, .05), .26, .25), ((0, -.52, -.02), .16, .15), ((0, -.68, -.07), .12, .105), ((0, -.74, -.07), .10, .09), ((0, -.75, -.07), 0, 0)],
          'bode': [((0, 0, -.06), .18, .25), ((0, -.16, .04), .16, .21), ((0, -.30, .14), .14, .16), ((0, -.44, .08), .10, .11), ((0, -.62, -.04), .07, .075), ((0, -.65, -.05), 0, 0)]}[bicho]
    P.part(m, loft('c', [(q(*c), a * s, b * s, (0, -1, .05)) for c, a, b in an], n=9, front=(0, 0, 1)), .9, ang=55); oy = {'javali': (.145, -.45, .13), 'cervo': (.105, -.46, .30), 'lobo': (.115, -.385, .115), 'urso': (.13, -.50, .10), 'bode': (.105, -.38, .20)}[bicho]
    for k in (-1, 1):
        P.part('z_olho', lathe('o', [(.030 * s, 0), (.024 * s, .016 * s), (0, .024 * s)], n=6, R=zto(V(k * .8, -.55, .2))), 1, q(k * oy[0], oy[1], oy[2])); u = {'javali': ((.13, -.30, .24), (.24, -.20, .50), .075), 'cervo': ((.11, -.34, .30), (.33, -.22, .40), .06), 'lobo': ((.10, -.26, .20), (.16, -.20, .46), .075), 'urso': ((.17, -.28, .27), (.24, -.25, .41), .09), 'bode': ((.12, -.28, .20), (.32, -.20, .16), .05)}[bicho]; a, b, r = V(*u[0]), V(*u[1]), u[2]; c = (a + b) / 2; c[0] *= 1.0; P.tubo(m, [q(k * a[0], a[1], a[2]), q(k * c[0], c[1], c[2]), q(k * b[0], b[1], b[2])], [r * s * .8, r * s, 0.], n=4, sc=1.)
        if bicho == 'javali': P.tubo('z_osso', [q(k * .07, -.68, -.17), q(k * .17, -.74, -.13), q(k * .21, -.72, .02), q(k * .17, -.68, .14)], [.034 * s, .032 * s, .022 * s, 0.], n=5, sc=1.4)
        if bicho == 'bode': P.tubo('z_osso', [q(k * .07, -.26, .28), q(k * .15, -.14, .48), q(k * .30, .0, .48), q(k * .36, -.04, .28), q(k * .32, -.16, .16)], [.055 * s, .05 * s, .042 * s, .03 * s, 0.], n=5, sc=1.4)
    if bicho == 'cervo': galhada(P, 0, -.34 * s, .28 * s, s * 1.05, np.eye(3), .05 * s)
    if bicho == 'javali': [P.tubo('z_pelo', [q(.0, y_, .28), q(0, y_ + .10, .46)], [.05 * s, 0.], n=3) for y_ in (-.10, -.22, -.34)]
ROUPA = {'tunica': [(-.13, .5), (-.42, .40), (-.62, .02), (-.46, -.05), (-.30, .18), (-.28, -.10), (-.40, -.62), (-.12, -.56), (0, -.64), (.16, -.55), (.40, -.60), (.28, -.10), (.30, .18), (.46, -.05), (.62, .02), (.42, .40), (.13, .5), (0, .41)],
         'camisinha': [(-.10, .30), (-.26, .24), (-.40, .02), (-.29, -.03), (-.19, .10), (-.20, -.30), (0, -.27), (.20, -.31), (.19, .10), (.29, -.03), (.40, .02), (.26, .24), (.10, .30), (0, .25)],
         'saia': [(-.17, .48), (-.20, .40), (-.48, -.52), (-.24, -.46), (0, -.56), (.22, -.47), (.48, -.54), (.20, .40), (.17, .48)],
         'calca': [(-.24, .50), (-.28, .1), (-.30, -.56), (-.08, -.55), (0, .08), (.08, -.56), (.30, -.54), (.28, .1), (.24, .50)], 'lencol': [(-.8, .5), (-.8, -.62), (-.4, -.56), (0, -.64), (.42, -.55), (.8, -.63), (.8, .5)]}
def roupa(L, x, y, z, tipo='tunica', m='z_linho', s=1., rot=0, tilt=0, onda=.05):
    P = L.sub(x, y, z, rot); M = eul(tilt, 0, 0); p = plate('r', [(a * s, b * s) for a, b in ROUPA[tipo]][::-1], .03 * s, bend=lambda v: V(v[0], v[1] + onda * math.sin(v[0] * 8 / s + x * 3) * s - onda * s, v[2])); p.v = p.v @ M.T; P.part(m, p, .8, ang=60)
def moldura(L, x, y, z, tipo='tunica', m='z_linho', s=1., rot=0, w=1.35, h=1.55):
    """roupa de camponês emoldurada como troféu"""
    P = L.sub(x, y, z, rot); add('z_escuro', [P.p(a * w / 2, -.03, b * h / 2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [[0, 1, 2, 3]], [[(0, 0), (w * .7, 0), (w * .7, h * .7), (0, h * .7)]], 30)
    aro(P, 'z_ouro', w, h)
    roupa(P, 0, -.08, .02, tipo, m, s, onda=.03); P.bx('z_ouro', (0, -.17, -h / 2 - .045), (.34, .03, .1), sc=1.5)
    for k in (-1, 1): P.part('ferro', lathe('p', [(.02, 0), (0, .03)], n=5, R=eul(90, 0, 0)), 1, (k * .22 * s, -.12, .34 * s if tipo != 'camisinha' else .2 * s))
def grade(L, x0, x1, y=0, h=2.2, z=0., passo=.2, r=.022, barras=(.25, .85), m='ferro'):
    n = max(2, round(abs(x1 - x0) / passo)); [L.bx(m, (x0 + (x1 - x0) * i / n + R.uniform(-.012, .012), y, z), (r * 2, r * 2, h), R.uniform(0, 45), sc=1.) for i in range(n + 1)]; [L.viga(m, (x0, y, z + h * q), (x1, y, z + h * q), .07, .05) for q in barras]
def tocha(L, x, y, z=2., rot=0, k=1.1, r=8., c=(1., .42, .12)):
    """tocha de parede, presa em y, chama para -Y"""
    P = L.sub(x, y, z, rot); P.viga('ferro', (0, 0, -.12), (0, -.22, .02), .05); P.tubo('z_tabua', [(0, -.16, -.32), (0, -.26, .16)], [.035, .05], n=5); P.part('ferro', lathe('c', [(.05, 0), (.10, .10), (.085, .10), (0, .05)], n=7), 1, (0, -.26, .10)); P.luz(0, -.28, .32, c, r, k, 'fogo', .42)
def lampiao(L, x, y, z, k=.8, r=6., c=(1., .55, .18), s=.24):
    P = L.sub(x, y, z); P.part('ferro', lathe('t', [(.13, .24), (.05, .36), (0, .40)], n=6), 1); P.bx('ferro', (0, 0, -.03), (.22, .22, .04), fundo=True); [P.bx('ferro', (a * .09, b * .09, 0), (.022, .022, .25)) for a in (-1, 1) for b in (-1, 1)]; P.luz(0, 0, .09, c, r, k, 'fogo', s)
def palheiro(x, y, r=1.2, h=.9, seed=0, m='z_monte', c=True):
    q = random.Random(seed); part(m, loft('p', [((0, 0, -.1), r * 1.05, r * .95, (0, 0, 1)), ((0, 0, h * .30), r * .98, r * .88, (0, 0, 1)), ((.03, 0, h * .62), r * .80, r * .72, (0, 0, 1)), ((.06, 0, h * .88), r * .46, r * .42, (0, 0, 1)), ((.05, .02, h), 0, 0)], n=10, shape=lambda u, v: 1 + .15 * math.sin(u * 19 + seed + v * 5) + .10 * math.sin(u * 37 - v * 9)), .55, (x, y, Hh(x, y)), q.uniform(0, 360), 60); [feno(x + math.cos(a) * r * .95, y + math.sin(a) * r * .9, q.uniform(.35, .6)) for a in [i * .7 + q.random() for i in range(9)]]; c and col(x, y, r * .85)
def feno(x, y, s=.5, m='z_feno'):
    z = Hh(x, y) - .06
    for k in range(2): a = R.uniform(0, 3.14) if k == 0 else a + 1.4; sd = V(math.cos(a), math.sin(a), 0) * s * .7; b = V(x, y, z); u = V(R.uniform(-.5, .5), R.uniform(-.5, .5), .8) * s * R.uniform(.7, 1.); add(m, [b - sd, b + sd, b + sd + u, b - sd + u], [[0, 1, 2, 3]], [[(.01, .005), (.49, .005), (.49, .99), (.01, .99)]], 180)
def pedregulho(x, y, s=.4, seed=0, m='pedra', c=False): part(m, loft('r', [((0, 0, -.1), s, s * .8, (0, 0, 1)), ((0, 0, s * .4), s * 1.05, s * .9, (.1, 0, 1)), ((.1 * s, 0, s * .85), s * .6, s * .55, (0, 0, 1)), ((.1 * s, 0, s), 0, 0)], n=6, shape=lambda u, v: 1 + .22 * math.sin(u * 17 + seed)), .6, (x, y, Hh(x, y)), R.uniform(0, 360), 30); c and col(x, y, s * .9 + .2)
def espalha(n, x0, x1, y0, y1, f, livre=.45, dmax=2.5, dmin=-99, evita=(), tenta=60):
    """chama f(x, y) em n pontos soltos: fora da trilha, perto da área andável e longe dos discos de evita [(x, y, r)]"""
    for _ in range(n):
        for _ in range(tenta):
            x, y = R.uniform(x0, x1), R.uniform(y0, y1)
            if T(x, y) > livre and dmin < D(x, y) < dmax and all(math.hypot(x - a, y - b) > r for a, b, r in evita): f(x, y); break
def degraus(L, w, n=3, p=.42, h=.17, m='pedra', y=0.): [L.bx(m, (0, y - (n - i) * p + p * 1.5 + (n - i - 1) * 0, -.2), (w + (n - i - 1) * p * 1.1, p * 2 + (n - i - 1) * p * .0 + .3, .2 + h * (i + 1)), sc=.5) for i in range(n)]
SEM_AO = ('capim', 'cartoes', 'folhas', 'janela', 'longe_janela', 'gosma', 'rosacea', 'z_brasa', 'z_olho', 'z_feno', 'z_breu')
def fecha(nome, amostras=32, clareia=None):
    """exporta com os materiais das zonas; feno usa cartões, então some do cálculo de sombra. clareia: {material: piso da sombra assada, 0 a 1}"""
    exporta(nome, amostras, SEM_AO)
    if clareia:
        arq = os.path.join(cena.OUT, nome + '.json'); o = json.load(open(arq))
        for m, k in clareia.items(): g = o['g'].get(m); g and g.update(c=[round(50 * k + (1 - k) * c) for c in g['c']])
        json.dump(o, open(arq, 'w'), separators=(',', ':'))
