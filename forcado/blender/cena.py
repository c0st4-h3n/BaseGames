"""Biblioteca de cenário. Um script de zona faz: from cena import *; define(...); terrain(); peças...; exporta('z_nome').
Coordenadas do Blender: x para leste, y para norte, z para cima. No jogo: x, altura, z = -y.
Materiais conhecidos pelo jogo (nucleo.js, MATS): chao, chao2, muro, pedra, musgo, telha, casca, madeira, ferro, lapide, vela, capim, cartoes, janela, e longe_* para o fundo."""
import sys, os, random; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from PIL import ImageDraw, ImageFont, ImageFilter
R = random.Random(11)
# ================================================================== textura de repetição (gera web/assets/<nome>.jpg)
def tile(name, pid, expo=.30, sat=.6, k=1.25, tint=(1, 1, 1), emb=1.2, size=256, over=None, crop=1.):
    a = np.asarray(Image.open(os.path.join(PHOTOS, pid, f'{pid}_1K-JPG_Color.jpg')).convert('RGB'), float) / 255; h = np.asarray(Image.open(os.path.join(PHOTOS, pid, f'{pid}_1K-JPG_Displacement.jpg')).convert('L').resize(a.shape[1::-1]), float) / 255
    if crop < 1: n = int(a.shape[0] * crop); a, h = a[:n, :n], h[:n, :n]
    h = ndi.gaussian_filter(h, 2, mode='wrap'); gy = np.roll(h, 3, 0) - np.roll(h, -3, 0); gx = np.roll(h, 3, 1) - np.roll(h, -3, 1); s = 1 + np.clip((-gy * 1.0 - gx * .6) * 7 * emb, -.7, .9); cav = 1 + np.clip((h - ndi.gaussian_filter(h, 22, mode='wrap')) * 3.2 * emb, -.8, .5)
    l = lum(a)[..., None]; c = (l + (a - l) * sat) * np.array(tint) * (s * cav)[..., None]
    if over: c = over(c, h)
    c = np.asarray(Image.fromarray((np.clip(c / max(c.max() * .8, 1e-3), 0, 1) * 255).astype(np.uint8)).resize((size, size), Image.BOX), float) / 255; c = np.clip(tone(c, np.ones(c.shape[:2], bool), expo, k), 0, 1); Image.fromarray((c * 255).astype(np.uint8)).save(os.path.join(OUT, name + '.jpg'), quality=88, subsampling=0)
# ================================================================== terreno
CAP, CAMINHO = [], []                              # preenchidos por define()
CFG = dict(relevo=1.5, parede=4.5, parede2=7., lim=(-46, 46, -54, 52), chao=None, lixo=.95)
def define(livre, caminho, **k):
    """livre: [((x0,y0),(x1,y1),raio)] cápsulas onde se pode andar. caminho: [((x0,y0),(x1,y1),meia_largura)] trilhas planas e calçadas.
    k: relevo (m de ondulação fora da trilha), parede/parede2 (altura das encostas), lim=(x0,x1,y0,y1) área detalhada, chao=função(x,y,z)->z para achatar pisos."""
    CAP[:] = livre; CAMINHO[:] = caminho; CFG.update(k)
def _caps(l, x, y):
    m = np.full(np.shape(x), 1e9)
    for a, b, r in l:
        ax, ay = a; bx, by = b[0] - ax, b[1] - ay; q = bx * bx + by * by; t = np.clip(((x - ax) * bx + (y - ay) * by) / q, 0, 1) if q else 0; m = np.minimum(m, np.hypot(x - ax - bx * t, y - ay - by * t) - r)
    return m
def dist(x, y): return _caps(CAP, np.asarray(x, float), np.asarray(y, float))
def pathd(x, y): return _caps(CAMINHO, np.asarray(x, float), np.asarray(y, float)) if CAMINHO else np.full(np.shape(x), 9.)
def hgt(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); p = np.stack([x * .13, y * .13, 0 * x], -1); n = fbm(p + 3, 4); d = dist(x, y); e = np.maximum(0, d - .3); flat_ = sm(-1., 2.2, pathd(x, y)); x0, x1, y0, y1 = CFG['lim']; far = sm(max(x1 - x0, y1 - y0) * .32, max(x1 - x0, y1 - y0) * .8, np.hypot(x - (x0 + x1) / 2, y - (y0 + y1) / 2))
    z = (n - .5) * CFG['relevo'] * flat_ + np.minimum(e * CFG['lixo'], CFG['parede'] + CFG['parede2'] * fbm(p * .7 + 30, 3)) * (.65 + .8 * fbm(p * 2.4 + 9, 3)) * (1 - far * .55)
    return CFG['chao'](x, y, z) if CFG['chao'] else z
G = {}
PECA, PIVO = [None], {}
class peca:
    """with peca('portao', x, y, rot): box(...); part(...)   desenha uma peça móvel, separada do cenário: no jogo vira J.z.pecas['portao'], um grupo com origem em (x, y, chão).
    Colisão de peça é do JS (J.obstaculo): col() e seg() chamados aqui dentro são ignorados."""
    def __init__(s, nome, x, y, rot=0, z=None): s.n = nome; PIVO[nome] = [round(x, 2), round(Hh(x, y) if z is None else z, 2), round(-y, 2), round(math.radians(rot), 3)]
    def __enter__(s): PECA[0] = s.n
    def __exit__(s, *a): PECA[0] = None
def grp(m): return G.setdefault(f'{PECA[0]}|{m}' if PECA[0] else m, dict(v=[], f=[], uv=[], g=[], ang=[]))
def add(m, v, f, uv, ang=45, g=None):
    q = grp(m); o = len(q['v']); q['v'] += [tuple(map(float, p)) for p in v]; q['f'] += [[i + o for i in a] for a in f]; q['uv'] += uv; q['ang'] += [ang] * len(f); q['g'] += [0.] * len(v) if g is None else list(g)
def part(m, p, sc=.6, at=(0, 0, 0), rot=0., ang=45):
    """peça do kit com UV em metros"""
    M = eul(0, 0, rot); v = p.v @ M.T + V(*at); add(m, v, p.f, [[(a * p.size[0] * sc, b * p.size[1] * sc) for a, b in u] for u in p.uv], ang)
COL, SEG, LUZ, MARCA = [], [], [], {}
def marca(nome, x, y, rot=0, z=None):
    """ponto com nome para o JS da zona. rot em graus: 0 olha para -Y do Blender (+Z do jogo)"""
    MARCA[nome] = [round(x, 2), round(-y, 2), round(math.radians(rot), 3)] + ([round(z, 2)] if z is not None else [])
def col(x, y, r): PECA[0] or COL.append([round(x, 2), round(-y, 2), round(r, 2)])
def seg(a, b, w=.4): PECA[0] or SEG.append([round(a[0], 2), round(-a[1], 2), round(b[0], 2), round(-b[1], 2), w])
def luz(x, y, z, c, r, k, f='fogo', s=.5): LUZ.append(dict(p=[round(x, 2), round(z, 2), round(-y, 2)], c=c, r=r, k=k, f=f, s=s))
Hh = lambda x, y: float(hgt(np.array(x), np.array(y)))
def terrain(mat='chao', passo=1.45, longe=100):
    x0, x1, y0, y1 = CFG['lim']; nx, ny = round((x1 - x0) / passo) + 1, round((y1 - y0) / passo) + 1; ex = np.array([1, .72, .5, .34, .22, .13, .06]) * longe
    xs = np.concatenate([x0 - ex, np.linspace(x0, x1, nx), x1 + ex[::-1]]); ys = np.concatenate([y0 - ex, np.linspace(y0, y1, ny), y1 + ex[::-1]]); X, Y = np.meshgrid(xs, ys); Z = hgt(X, Y); n = len(xs); m = len(ys)
    v = np.stack([X, Y, Z], -1).reshape(-1, 3); f = [[j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i] for j in range(m - 1) for i in range(n - 1)]; uv = [[(v[k][0] * .22, v[k][1] * .22) for k in q] for q in f]; w = sm(.9, -.7, pathd(X, Y) + (fbm(np.stack([X * .9, Y * .9, 0 * X], -1), 3) - .5) * 2.2).ravel(); add(mat, v, f, uv, 180, w)
# ================================================================== arquitetura
def box(m, c, s, rot=0, tilt=(0, 0), sc=.6, taper=1., ang=30):
    x, y, z = s[0] / 2, s[1] / 2, s[2]; k = taper; vs = [(-x, -y, 0), (x, -y, 0), (x, y, 0), (-x, y, 0), (-x * k, -y * k, z), (x * k, -y * k, z), (x * k, y * k, z), (-x * k, y * k, z)]; M = eul(0, 0, rot) @ eul(tilt[0], tilt[1], 0); v = np.array(vs) @ M.T + V(*c)
    f = [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7]]; o = R.random() * 3; u = lambda w, h: [(o, o), (o + w * sc, o), (o + w * sc, o + h * sc), (o, o + h * sc)]; add(m, v, f, [u(s[0], z), u(s[1], z), u(s[0], z), u(s[1], z), u(s[0], s[1])], ang)
def wall(a, b, h, th=.7, ruin=.5, m='muro', step=1.1, sc=.36, holes=(), base=None, collide=True, seed=0):
    """muro com topo quebrado; holes = [(posição, largura, altura do vão, peitoril)] em metros"""
    a, b = V(*a), V(*b); L = np.linalg.norm(b - a); d = (b - a) / L; nr = V(-d[1], d[0]); n = max(1, round(L / step)); rr = random.Random(seed + int(L * 10)); ts = sorted(set([i * L / n for i in range(n + 1)] + [q for ho in holes for q in (ho[0] - ho[1] / 2, ho[0] + ho[1] / 2)])); ph = rr.random() * 9
    tops = [h * (1 - ruin * (.5 + .5 * math.sin(t * .55 + ph)) * (.55 + .45 * rr.random())) for t in ts]
    for i in range(len(ts) - 1):
        t0, t1 = ts[i], ts[i + 1]; tm = (t0 + t1) / 2; ho = next((q for q in holes if abs(tm - q[0]) < q[1] / 2), None); h0, h1 = (tops[i], tops[i + 1]) if ruin else (h, h); sp = [(0, None)] if not ho else ([(0, ho[3])] if ho[3] > 0 else []) + ([(ho[3] + ho[2], None)] if ho[3] + ho[2] < min(h0, h1) else [])
        for z0, z1 in sp:
            P0, P1 = a + d * t0, a + d * t1; g = (Hh(*P0) if base is None else base) - .3 if z0 == 0 else (0 if base is None else base); e0, e1 = (z1, z1) if z1 is not None else (h0, h1); gz = 0 if base is None else base; vs = []
            for P, e in ((P0, e0), (P1, e1)):
                for s in (-1, 1): vs += [(*(P + nr * th / 2 * s), g + z0 if z0 == 0 else gz + z0), (*(P + nr * th / 2 * s), gz + e)]
            u = lambda t, z: (t * sc, z * sc); f = [[0, 4, 5, 1], [6, 2, 3, 7], [1, 5, 7, 3], [0, 1, 3, 2], [4, 6, 7, 5]] + ([[0, 2, 6, 4]] if z0 > 0 else []); uv = [[u(t0, z0), u(t1, z0), u(t1, e1), u(t0, e0)], [u(t1, z0), u(t0, z0), u(t0, e0), u(t1, e1)], [u(t0, 0), u(t1, 0), u(t1, th), u(t0, th)], [u(0, z0), u(0, e0), u(th, e0), u(th, z0)], [u(0, z0), u(th, z0), u(th, e1), u(0, e1)]] + ([[u(t0, 0), u(t0, th), u(t1, th), u(t1, 0)]] if z0 > 0 else []); add(m, vs, f, uv, 30)
    if collide:
        cur = 0.
        for ho in sorted(q for q in holes if q[3] < .4): seg(a + d * cur, a + d * (ho[0] - ho[1] / 2), th / 2 + .32); cur = ho[0] + ho[1] / 2
        seg(a + d * cur, b, th / 2 + .32)
def arch(c, rot, w, h, th=.6, m='pedra', dz=0., N=7, bw=.38, sc=.6, leg=True):
    """arco gótico apontado"""
    rr = w * 1.0; pts = []; sp = h - w * .866
    for i in range(N + 1): a = rad(60 * i / N); pts.append((-w / 2 - 0 + rr - rr * math.cos(a) - 0, sp + rr * math.sin(a)))
    full = ([(-w / 2, 0)] if leg else []) + pts; full = full + [(-x, z) for x, z in full[:-1][::-1]]; M = eul(0, 0, rot); vs = []; f = []; uv = []; s = 0
    for i, (x, z) in enumerate(full):
        a, b = full[max(0, i - 1)], full[min(len(full) - 1, i + 1)]; t = V(b[0] - a[0], b[1] - a[1]); t /= np.linalg.norm(t); n = V(-t[1], t[0]); s += math.dist(full[i - 1], (x, z)) if i else 0
        for k, y in ((0, -th / 2), (bw, -th / 2), (bw, th / 2), (0, th / 2)): vs.append((x + n[0] * k, y, z + n[1] * k))
        if i:
            o = (i - 1) * 4; L = math.dist(full[i - 1], (x, z)) * sc; q = s * sc
            for k in range(4): k2 = (k + 1) % 4; f.append([o + k, o + 4 + k, o + 4 + k2, o + k2]); w_ = [bw, th, bw, th][k] * sc; uv.append([(0, q - L), (0, q), (w_, q), (w_, q - L)])
    v = np.array(vs) @ M.T + V(*c) + V(0, 0, dz); add(m, v, f, uv, 40)
def tower(x, y, r, h, n=12, roof=0., cren=True, lit=3, m='muro', base=None, sc=.3, tilt=0., collide=True):
    z = (Hh(x, y) if base is None else base) - 1.; hs = [0, h * .1, h * .4, h * .72, h * .9, h * .93, h]; rs = [r * 1.16, r * 1.05, r, r * .97, r * .97, r * 1.14, r * 1.15]; p = loft('t', [((0, 0, a), b, b, (0, 0, 1)) for a, b in zip(hs, rs)], n=n); part(m, p, sc, (x, y, z), R.random() * 90, 35)
    if cren:
        k = max(6, int(r * 2 * math.pi / 1.5))
        for i in range(k):
            if R.random() < .82: a = 2 * math.pi * i / k; box(m, (x + math.sin(a) * r * 1.03, y + math.cos(a) * r * 1.03, z + h - .05), (min(1., r * .55), .38, R.uniform(.5, .9)), -math.degrees(a), sc=sc)
    if roof: part('telha', lathe('c', [(r * 1.22, 0), (r * .8, roof * .33), (r * .36, roof * .72), (0, roof)], n=n), .5, (x, y, z + h - .1), 0, 35)
    for i in range(lit): a = rad(R.uniform(-70, 70)) + math.atan2(-x, -(-8 - y) * -1 if False else (y + 8)) ; a = math.atan2(-x, y + 8) + rad(R.uniform(-55, 55)); zz = z + h * R.uniform(.45, .86); win(x + math.sin(a) * r * 1.0, y - math.cos(a) * r * 1.0, zz, math.degrees(a), .28 + r * .05, .8 + r * .16)
    if collide: col(x, y, r * 1.05 + .3)
def win(x, y, z, rot, w, h):
    o = [(-w, 0), (w, 0), (w, h * .6), (0, h), (-w, h * .6)]; M = eul(0, 0, rot); v = np.array([(a, -.05, b) for a, b in o]) @ M.T + V(x, y, z); add('janela', v, [[0, 1, 2, 3, 4]], [[(.5 + a / w * .5, b / h) for a, b in o]], 30)
    v = np.array([(-w * 1.35, -.12, -.12), (w * 1.35, -.12, -.12), (w * 1.35, -.12, .0), (-w * 1.35, -.12, .0), (-w * 1.35, .1, .0), (w * 1.35, .1, .0)]) @ M.T + V(x, y, z); add('pedra', v, [[0, 1, 2, 3], [3, 2, 5, 4]], [[(0, 0), (1, 0), (1, .1), (0, .1)]] * 2, 30)
def column(x, y, h, r=.42, broken=True, z=None):
    z = Hh(x, y) - .15 if z is None else z; box('pedra', (x, y, z), (r * 3, r * 3, .42), 0, sc=.6); part('pedra', loft('c', [((0, 0, .4), r * 1.25, r * 1.25), ((0, 0, .6), r, r), ((0, 0, h * .5), r * .94, r * .94), ((0, 0, h), r * .88, r * .88)] + ([((.05, .02, h + .02), 0, 0)] if broken else []), n=9, shape=(lambda u, v: 1 + .0 * u), deform=(lambda p: V(p[0], p[1], p[2] + (math.sin(p[0] * 5 + x) * .3 + math.cos(p[1] * 6 + y) * .2 if p[2] >= h - .01 else 0))) if broken else None), .55, (x, y, z), 0, 40)
    if not broken: box('pedra', (x, y, z + h), (r * 2.8, r * 2.8, .35), 0, sc=.6)
    col(x, y, r * 1.5 + .25)
def tomb(x, y, kind, rot=0):
    z = Hh(x, y) - .12; t = (R.uniform(-9, 9), R.uniform(-7, 7)); M = eul(0, 0, rot) @ eul(*t, 0)
    def pl(o, th, m='lapide', w=1.):
        p = plate('l', o, th); q = p.v @ M.T + V(x, y, z); a = np.array(o); lo, hi = a.min(0), a.max(0); add(m, q, p.f, [[tuple(b) for b in u] for u in p.uv] if m == 'lapide' else [[(b[0] * (hi[0] - lo[0]) * .8, b[1] * (hi[1] - lo[1]) * .8) for b in u] for u in p.uv], 40)
    if kind == 0: w, h = R.uniform(.36, .46), R.uniform(.95, 1.25); pl([(-w, 0), (w, 0), (w, h * .72), (w * .82, h * .88), (w * .45, h * .97), (0, h), (-w * .45, h * .97), (-w * .82, h * .88), (-w, h * .72)], .2)
    elif kind == 1: w, h = .4, R.uniform(1., 1.3); pl([(-w, 0), (w, 0), (w, h * .7), (0, h), (-w, h * .7)], .2)
    elif kind == 2: pl([(-.11, 0), (.11, 0), (.10, .92), (.42, .94), (.42, 1.16), (.09, 1.17), (.08, 1.6), (-.08, 1.6), (-.09, 1.17), (-.42, 1.16), (-.42, .94), (-.10, .92)], .17, 'pedra'); box('pedra', (x, y, z), (.75, .5, .3), rot)
    elif kind == 3: box('pedra', (x, y, z), (.9, .9, .35), rot); box('pedra', (x, y, z + .33), (.55, .55, 1.9), rot, (t[0] * .3, t[1] * .3), taper=.55); part('pedra', lathe('b', [(.0, 0), (.16, .06), (.2, .2), (.12, .34), (0, .4)], n=7), .6, (x, y, z + 2.15))
    elif kind == 4: box('pedra', (x, y, z), (1.05, 2.1, .55), rot, sc=.5); box('pedra', (x + .06, y, z + .55), (1.2, 2.25, .16), rot + R.uniform(-7, 7), sc=.5)   # sepultura
    col(x, y, .5 if kind != 4 else .95)
    if R.random() < .55 and kind != 4: a = rad(rot); part('chao2', loft('m', [((0, 0, 0), .42, .85, (0, 0, 1)), ((0, 0, .13), .33, .72, (0, 0, 1)), ((0, 0, .2), .12, .4, (0, 0, 1)), ((0, 0, .21), 0, 0)], n=9), .5, (x + math.sin(a) * .95, y - math.cos(a) * .95, z + .08), rot, 80)
def tree(x, y, h, seed, r=.3, z=None, col_=True, dens=1., lod=0):
    q = random.Random(seed); z = Hh(x, y) - .25 if z is None else z
    def branch(p, d, L, r, n):
        pts = [(tuple(p), r, r)]; c = V(*p); dd = V(*d); S = 4 if n > 1 and not lod else 3 if n > 1 else 2
        for i in range(S): dd = dd + V(q.uniform(-.34, .34), q.uniform(-.34, .34), q.uniform(-.12, .2)); dd /= np.linalg.norm(dd); c = c + dd * L / S; pts.append((tuple(c), r * (1 - (i + 1) / (S + .6)), r * (1 - (i + 1) / (S + .6))))
        part('casca', loft('g', pts, n=(5 if n == 3 else 4 if n == 2 else 3) if lod else (7 if n == 3 else 5 if n == 2 else 3)), .8, ang=80)
        if n > lod:
            for k in range(int((4 if n == 3 else 3) * dens)):
                i = q.randint(1 if n < 3 else 2, S); a = q.uniform(0, 6.28); nd = dd * .35 + V(math.cos(a), math.sin(a), q.uniform(.05, .75)); nd /= np.linalg.norm(nd); branch(pts[i][0], nd, L * q.uniform(.45, .68), pts[i][1] * .78 + .012, n - 1)
        if n <= 1 + lod: s = L * q.uniform(.9, 1.35) * (1 + .5 * lod); a = q.uniform(0, 3.14); sd = V(math.cos(a), math.sin(a), 0) * s * .5; up = dd * s; b = V(*pts[-2][0]); add('cartoes', [b - sd, b + sd, b + sd + up, b - sd + up], [[0, 1, 2, 3]], [[(.505, .01), (.995, .01), (.995, .99), (.505, .99)]], 180)
    branch((x, y, z), (q.uniform(-.15, .15), q.uniform(-.15, .15), 1), h, r, 3)
    for k in range(5): a = k * 1.256 + q.random(); part('casca', loft('rz', [((math.cos(a) * r * .5, math.sin(a) * r * .5, r * 1.6), r * .55, r * .55), ((math.cos(a) * r * 1.6, math.sin(a) * r * 1.6, r * .5), r * .36, r * .36), ((math.cos(a) * r * 3.2, math.sin(a) * r * 3.2, -.1), 0, 0)], n=5), .8, (x, y, z), ang=80)
    if col_: col(x, y, r * 1.3 + .3)
def tuft(x, y, s):
    z = Hh(x, y) - .05
    for k in range(2): a = R.uniform(0, 3.14) if k == 0 else a + 1.57; sd = V(math.cos(a), math.sin(a), 0) * s * .5; b = V(x, y, z); u = V(R.uniform(-.12, .12), R.uniform(-.12, .12), 1) * s * R.uniform(.75, 1.); add('capim', [b - sd, b + sd, b + sd + u, b - sd + u], [[0, 1, 2, 3]], [[(.01, .005), (.49, .005), (.49, .99), (.01, .99)]], 180)
def fence(a, b, h=1.5, gate=None):
    a, b = V(*a), V(*b); L = np.linalg.norm(b - a); d = (b - a) / L; n = int(L / .26); rot = math.degrees(math.atan2(d[1], d[0]))
    for i in range(n + 1):
        t = i * L / n; p = a + d * t
        if R.random() < .1: continue
        z = Hh(*p) - .1; hh = h * R.uniform(.93, 1.04); w = .022; box('ferro', (p[0], p[1], z), (w * 1.6, w * 1.6, hh), rot, (R.uniform(-3, 3), R.uniform(-3, 3)), ang=80); part('ferro', loft('e', [((0, 0, hh), .02, .02), ((0, 0, hh + .05), .045, .02), ((0, 0, hh + .2), 0, 0)], n=4), 1, (p[0], p[1], z), rot, 80)
    for z_ in (.28, h - .2): m = (a + b) / 2; box('ferro', (m[0], m[1], (Hh(*a) + Hh(*b)) / 2 + z_), (L, .04, .05), rot)
    seg(a, b, .35)
def brazier(x, y, h=1.3, c=(1., .42, .12), k=1.5, r=8.5):
    z = Hh(x, y) - .1; part('ferro', loft('p', [((0, 0, 0), .16, .16), ((0, 0, .08), .05, .05), ((0, 0, h * .8), .04, .04), ((0, 0, h * .86), .09, .09), ((0, 0, h), .27, .27), ((0, 0, h + .02), .23, .23), ((0, 0, h * .92), 0, 0)], n=8), 1., (x, y, z), 0, 50); luz(x, y, z + h + .22, c, r, k, 'fogo', .75); col(x, y, .4)
def candles(x, y, z=None, n=4):
    z = Hh(x, y) if z is None else z
    for i in range(n): a = R.uniform(0, 6.28); d = R.uniform(.05, .24); h = R.uniform(.12, .34); part('vela', loft('v', [((0, 0, 0), .05, .05), ((0, 0, h * .3), .035, .035), ((0, 0, h), .03, .03), ((0, 0, h + .004), 0, 0)], n=6), 1., (x + math.cos(a) * d, y + math.sin(a) * d, z - .02), 0, 60); luz(x + math.cos(a) * d, y + math.sin(a) * d, z + h + .07, (1., .5, .16), 4.2, .55 if i == 0 else 0, 'fogo', .2)
def far(fn):
    for m in ('muro', 'telha', 'pedra', 'janela'): G['_' + m] = G.pop(m, dict(v=[], f=[], uv=[], g=[], ang=[]))
    fn(); 
    for m in ('muro', 'telha', 'pedra', 'janela'): G['longe_' + m] = G.pop(m, dict(v=[], f=[], uv=[], g=[], ang=[])); G[m] = G.pop('_' + m)
    """fn desenha com tower/wall; as peças vão para longe_* (mais claras e sem colisão)"""
# ================================================================== exportação: AO nos vértices + JSON
def exporta(nome, amostras=40, sem_ao=('capim', 'cartoes', 'folhas', 'janela', 'longe_janela', 'gosma', 'rosacea')):
    sc = reset(); sc.cycles.samples = amostras; sc.world.light_settings.distance = 2.6; mats = [m for m in G if G[m]['v']]; objs = {}
    for m in mats:
        q = G[m]; me = bpy.data.meshes.new(m); me.from_pydata(q['v'], [], q['f']); uv = me.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv', np.array([c for f in q['uv'] for c in f], float).ravel()); [setattr(p, 'use_smooth', True) for p in me.polygons]
        ob = bpy.data.objects.new(m, me); sc.collection.objects.link(ob); ek = {tuple(sorted(e.vertices)): e.index for e in me.edges}; ef = {}
        for p in me.polygons:
            for e in p.edge_keys: ef.setdefault(tuple(sorted(e)), []).append(p.index)
        sh = np.zeros(len(me.edges), bool); [sh.__setitem__(ek[e], True) for e, fs in ef.items() if len(fs) == 2 and me.polygons[fs[0]].normal.angle(me.polygons[fs[1]].normal, 0) > rad(q['ang'][fs[0]])]; me.attributes.new('sharp_edge', 'BOOLEAN', 'EDGE').data.foreach_set('value', sh); me.color_attributes.new('ao', 'FLOAT_COLOR', 'CORNER'); me.update(); objs[m] = ob
        mt = bpy.data.materials.new(m); mt.use_nodes = True; me.materials.append(mt)
    bn = lambda m: m.split('|')[-1]; nob = tuple(m for m in mats if bn(m) in sem_ao); [setattr(objs[m], 'hide_render', True) for m in mats if bn(m) in ('capim', 'cartoes', 'folhas')]
    bpy.ops.object.select_all(action='DESELECT'); act = [m for m in mats if m not in nob]
    for m in act: objs[m].select_set(True)
    bpy.context.view_layer.objects.active = objs[act[0]]; sc.render.bake.target = 'VERTEX_COLORS'; bpy.ops.object.bake(type='AO')
    out = dict(g={}, col=COL, seg=SEG, luz=LUZ); T_ = 0
    for m in mats:
        me = objs[m].data; me.calc_loop_triangles(); nl = len(me.loops); vi = np.zeros(nl, int); me.loops.foreach_get('vertex_index', vi); vc = np.array(G[m]['v']); cn = np.zeros(nl * 3); me.corner_normals.foreach_get('vector', cn); cn = cn.reshape(-1, 3); uv = np.zeros(nl * 2); me.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); a = np.ones(nl * 4); (me.color_attributes['ao'].data.foreach_get('color', a) if m not in nob else None); a = a.reshape(-1, 4)[:, 0]; w = np.array(G[m]['g'])
        if m not in nob: s = np.zeros(len(vc)); k = np.zeros(len(vc)); np.add.at(s, vi, a); np.add.at(k, vi, 1); a = .5 * a + .5 * (s / np.maximum(k, 1))[vi]; a = np.clip(a, .03, 1) ** 1.25
        if bn(m) in ('capim', 'folhas'): a = np.where(uv[:, 1] < .5, .28, 1.); cn[:] = (0, 0, 1)
        if bn(m) == 'cartoes': a = np.full(nl, .8)
        key = {}; o = dict(p=[], n=[], uv=[], c=[], i=[]); 
        if bn(m).startswith('chao'): o['g'] = []
        for t in me.loop_triangles:
            for l in t.loops:
                p, n_, u_ = vc[vi[l]], cn[l], uv[l]; kk = (vi[l], tuple(np.round(n_, 1)), tuple(np.round(u_, 2)), round(a[l], 1))
                if kk not in key:
                    key[kk] = len(key); o['p'] += [round(p[0] * 100), round(p[2] * 100), round(-p[1] * 100)]; o['n'] += [round(n_[0] * 50), round(n_[2] * 50), round(-n_[1] * 50)]; o['uv'] += [round(u_[0] * 200), round(u_[1] * 200)]; o['c'].append(round(float(a[l]) * 50)); (o['g'].append(round(float(w[vi[l]]) * 20)) if bn(m).startswith('chao') else None)
                o['i'].append(key[kk])
        out['g'][m] = o; T_ += len(me.loop_triangles)
    x0, x1, y0, y1 = CFG['lim']; xs, ys = np.arange(math.floor(x0) - 2, x1 + 2.1, 1.), np.arange(math.floor(-y1) - 2, -y0 + 2.1, 1.); X, Y = np.meshgrid(xs, -ys); out['alt'] = dict(x0=float(xs[0]), z0=float(ys[0]), n=len(xs), m=len(ys), h=[round(float(v), 2) for v in hgt(X, Y).ravel()], d=[round(float(v), 1) for v in dist(X, Y).ravel()])
    out['marcas'] = MARCA; out['pecas'] = PIVO; json.dump(out, open(os.path.join(OUT, nome + '.json'), 'w'), separators=(',', ':')); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BLEND, nome + '.blend'), compress=True); print('##', nome, T_, 'tris', {m: len(out['g'][m]['i']) // 3 for m in mats}, os.path.getsize(os.path.join(OUT, nome + '.json')) // 1024, 'KB')

