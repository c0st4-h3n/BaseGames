"""Cenário: vale do banquete maldito. Exporta grupos por material, colisão, alturas e luzes."""
import sys, os, random; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from PIL import ImageDraw, ImageFont, ImageFilter
R = random.Random(11)
# ================================================================== texturas de repetição
def tile(name, pid, expo=.30, sat=.6, k=1.25, tint=(1, 1, 1), emb=1.2, size=256, over=None, crop=1.):
    a = np.asarray(Image.open(os.path.join(PHOTOS, pid, f'{pid}_1K-JPG_Color.jpg')).convert('RGB'), float) / 255; h = np.asarray(Image.open(os.path.join(PHOTOS, pid, f'{pid}_1K-JPG_Displacement.jpg')).convert('L').resize(a.shape[1::-1]), float) / 255
    if crop < 1: n = int(a.shape[0] * crop); a, h = a[:n, :n], h[:n, :n]
    h = ndi.gaussian_filter(h, 2, mode='wrap'); gy = np.roll(h, 3, 0) - np.roll(h, -3, 0); gx = np.roll(h, 3, 1) - np.roll(h, -3, 1); s = 1 + np.clip((-gy * 1.0 - gx * .6) * 7 * emb, -.7, .9); cav = 1 + np.clip((h - ndi.gaussian_filter(h, 22, mode='wrap')) * 3.2 * emb, -.8, .5)
    l = lum(a)[..., None]; c = (l + (a - l) * sat) * np.array(tint) * (s * cav)[..., None]
    if over: c = over(c, h)
    c = np.asarray(Image.fromarray((np.clip(c / max(c.max() * .8, 1e-3), 0, 1) * 255).astype(np.uint8)).resize((size, size), Image.BOX), float) / 255; c = np.clip(tone(c, np.ones(c.shape[:2], bool), expo, k), 0, 1); Image.fromarray((c * 255).astype(np.uint8)).save(os.path.join(OUT, name + '.jpg'), quality=88, subsampling=0)
def suja(c, h):                                    # calçamento gasto: vão raso, manchas roxas e esverdeadas
    n = c.shape[0]; ix = np.arange(c.shape[1]) * 512 // c.shape[1]; iy = np.arange(n) * 512 // n; y, x = np.mgrid[0:512, 0:512] / 512 * 2 * math.pi; P3 = lambda k, s: np.stack([np.cos(x) * k + s, np.sin(x) * k + np.cos(y) * k, np.sin(y) * k], -1); w = fbm(P3(1.7, 3), 5, .62)[iy][:, ix]; g = fbm(P3(1.1, 20), 4)[iy][:, ix]; l = np.asarray(c).mean(-1, keepdims=True); l = l.max() * (.16 + .84 * (l / l.max()) ** .8); t = mix(np.array([1.04, .92, 1.10]), np.array([.80, 1.06, .92]), sm(.45, .62, g)); return l * t * (.55 + .9 * w)[..., None]
tile('t_calcada', 'PavingStones138', .30, .3, 1.12, (1, .96, 1.02), 1.0, 512, over=suja, crop=.62)
def grass(c, h):
    n = c.shape[0]; y, x = np.mgrid[0:n, 0:n] / n * 6; w = fbm(np.stack([np.cos(x * 1.047) * 1.6, np.sin(x * 1.047) * 1.6 + np.cos(y * 1.047) * 1.6, np.sin(y * 1.047) * 1.6], -1) + 9, 4); g = np.asarray(Image.open(os.path.join(PHOTOS, 'Grass004', 'Grass004_1K-JPG_Color.jpg')).convert('RGB').resize((n, n)), float) / 255; return mix(c, g * .8, sm(.42, .6, w))
tile('t_terra', 'Ground103', .24, .75, 1.35, (1, 1, .95), 1.6, 512, over=grass)
tile('t_muro', 'Bricks113A', .27, .35, 1.25, (1, 1, 1.02), 1.1, 512); tile('t_pedra', 'Rock051', .27, .35, 1.25, (1, 1, 1), .8); tile('t_musgo', 'Rock064', .26, .6, 1.25, (1, 1, 1), 1.0, 512)
tile('t_telha', 'RoofingTiles003', .24, .4, 1.3, (.95, 1, 1.15), 1.2); tile('t_casca', 'Bark014', .25, .5, 1.35, (1, 1, 1), 1.); tile('t_madeira', 'WoodFloor051', .22, .6, 1.4, (1, .9, .8), 1.4); tile('t_ferro', 'Metal064', .22, .6, 1.25, (1, 1, 1), .8)
# lápide com talheres gravados
W = 256; im = Image.new('L', (W * 2, W * 2), 128); d = ImageDraw.Draw(im)
def fk(x, y, s, a, fork):
    L = Image.new('L', im.size, 0); q = ImageDraw.Draw(L); q.line([(x, y + 130 * s), (x, y - 20 * s)], fill=255, width=int(15 * s)); 
    if fork: q.arc([x - 28 * s, y - 60 * s, x + 28 * s, y - 0 * s], 0, 180, fill=255, width=int(12 * s)); [q.line([(x + k * 22 * s, y - 34 * s), (x + k * 22 * s, y - 100 * s)], fill=255, width=int(9 * s)) for k in (-1, 0, 1)]
    else: q.polygon([(x - 8 * s, y - 10 * s), (x - 8 * s, y - 105 * s), (x + 12 * s, y - 80 * s), (x + 18 * s, y - 40 * s), (x + 14 * s, y - 10 * s)], fill=255)
    return L.rotate(a, center=(x, y + 20 * s), resample=Image.BICUBIC)
g = np.maximum(np.asarray(fk(256, 210, 1.15, 38, True), float), np.asarray(fk(256, 210, 1.15, -38, False), float)) / 255; T = Image.new('L', im.size, 0); q = ImageDraw.Draw(T)
fp = next((f for f in ('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', '/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf') if os.path.exists(f)), None); ft = ImageFont.truetype(fp, 50) if fp else ImageFont.load_default(50)
for i, s in enumerate(('AQUI JAZ', 'O JANTAR')): b = q.textbbox((0, 0), s, font=ft); q.text((256 - b[2] / 2, 385 + i * 56), s, font=ft, fill=255)
g = np.maximum(g, np.asarray(T, float) / 255); g = ndi.gaussian_filter(g, 2.2); rk = np.asarray(Image.open(os.path.join(PHOTOS, 'Rock051', 'Rock051_1K-JPG_Color.jpg')).convert('L').resize((512, 512)), float)[..., None].repeat(3, 2) / 255
gy = np.roll(g, 3, 0) - np.roll(g, -3, 0); c = rk * (1 + gy * 1.6)[..., None] * (1 - g * .62)[..., None]; y, x = np.mgrid[0:512, 0:512] / 512; e = np.minimum(np.minimum(x, 1 - x), np.minimum(y, 1 - y)); c *= (1 + .8 * sm(.05, .02, e) - .7 * sm(.028, 0, np.abs(e - .062)))[..., None]; w = fbm(np.stack([x * 5, y * 5, x * 0], -1) + 4, 5); c = mix(c, rgb('#4a6a30') * .7, sm(.52, .7, w + .2 * (y - .5)) * .8); c = tone(c, np.ones((512, 512), bool), .28, 1.2)
Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)).resize((256, 256), Image.BOX).save(os.path.join(OUT, 't_lapide.jpg'), quality=88, subsampling=0)
# cartões com transparência: capim | galho
def cards():
    S = 1024; im = Image.new('RGBA', (S * 2, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i in range(150):
        x = R.gauss(S / 2, S * .17); h = R.uniform(.35, .97) * S * (1 - abs(x - S / 2) / S * .9); b = R.uniform(-.28, .28) * S * h / S; s = R.random(); col = (int(60 + 90 * s), int(66 + 84 * s), int(44 + 50 * s)); w = R.uniform(9, 17); p = [(x + b * (t / 9) ** 2, S - h * t / 9) for t in range(10)]
        for k in range(9): ww = w * (1 - k / 9.2); d.polygon([(p[k][0] - ww, p[k][1]), (p[k][0] + ww, p[k][1]), (p[k + 1][0] + ww * .8, p[k + 1][1]), (p[k + 1][0] - ww * .8, p[k + 1][1])], fill=tuple(int(c * (.35 + .8 * k / 9)) for c in col) + (255,))
    def br(x, y, a, L, w, n):
        if n == 0 or L < 12: return
        x2, y2 = x + math.cos(a) * L, y - math.sin(a) * L; v = R.randint(50, 92); d.line([(x, y), (x2, y2)], fill=(v, int(v * .92), int(v * .86), 255), width=max(3, int(w))); 
        for k in range(R.choice((2, 2, 3))): br(x2, y2, a + R.uniform(-.75, .75), L * R.uniform(.62, .86), w * .68, n - 1)
        if n > 2: br((x + x2) / 2, (y + y2) / 2, a + R.choice((-1, 1)) * R.uniform(.6, 1.1), L * .6, w * .5, n - 2)
    for a in (1.57, 1.1, 2.05): br(S * 1.5, S, a, S * .24, 24, 7)
    a = np.asarray(im, float) / 255; al = a[..., 3:]; ix = ndi.distance_transform_edt(al[..., 0] < .5, return_indices=True, return_distances=False); rgbf = a[ix[0], ix[1]][..., :3]; Image.fromarray((np.concatenate([rgbf, al], -1) * 255).astype(np.uint8)).resize((512, 256), Image.BOX).save(os.path.join(OUT, 't_cartoes.png'), optimize=True)
cards()
# ================================================================== terreno
CAP = [((0, -42), (0, 0), 4.6), ((-11, -19), (-11, -19), 9.5), ((11, -17), (11, -17), 8), ((0, 0), (0, 0), 11.5), ((0, 0), (-22, 6), 3.4), ((-25, 7), (-25, 7), 9.5), ((0, 0), (22, 4), 3.4), ((25, 5), (25, 5), 10), ((0, 8), (0, 30), 4.4), ((0, 33), (0, 33), 11)]
def dist(x, y):
    m = np.full(np.shape(x), 1e9)
    for a, b, r in CAP:
        ax, ay = a; bx, by = b[0] - ax, b[1] - ay; q = bx * bx + by * by; t = np.clip(((x - ax) * bx + (y - ay) * by) / q, 0, 1) if q else 0; m = np.minimum(m, np.hypot(x - ax - bx * t, y - ay - by * t) - r)
    return m
def pathd(x, y):
    m = np.full(np.shape(x), 1e9)
    for (a, b, w) in (((0, -46), (1.2, -24), 1.9), ((1.2, -24), (-.6, -12), 1.9), ((-.6, -12), (0, 0), 2), ((0, 0), (0, 0), 7.4), ((0, 0), (-12, 2), 1.5), ((-12, 2), (-24, 7), 1.4), ((0, 0), (12, .5), 1.6), ((12, .5), (24, 5), 1.6), ((25, 5), (25, 5), 6.5), ((0, 0), (0, 40), 2.6), ((0, 33), (0, 33), 8.5), ((-.6, -20), (-10, -20), 1.), ((0, -16), (9, -15), 1.1)):
        bx, by = b[0] - a[0], b[1] - a[1]; q = bx * bx + by * by; t = np.clip(((x - a[0]) * bx + (y - a[1]) * by) / q, 0, 1) if q else 0; m = np.minimum(m, np.hypot(x - a[0] - bx * t, y - a[1] - by * t) - w)
    return m
def hgt(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); p = np.stack([x * .13, y * .13, 0 * x], -1); n = fbm(p + 3, 4); d = dist(x, y); e = np.maximum(0, d - .3); flat_ = sm(-1., 2.2, pathd(x, y)); far = sm(30, 75, np.hypot(x, y))
    return (n - .5) * 1.5 * flat_ + np.minimum(e * .95, 4.5 + 7 * fbm(p * .7 + 30, 3)) * (.65 + .8 * fbm(p * 2.4 + 9, 3)) * (1 - far * .55)
G = {}
def grp(m): return G.setdefault(m, dict(v=[], f=[], uv=[], g=[], ang=[]))
def add(m, v, f, uv, ang=45, g=None):
    q = grp(m); o = len(q['v']); q['v'] += [tuple(map(float, p)) for p in v]; q['f'] += [[i + o for i in a] for a in f]; q['uv'] += uv; q['ang'] += [ang] * len(f); q['g'] += [0.] * len(v) if g is None else list(g)
def part(m, p, sc=.6, at=(0, 0, 0), rot=0., ang=45):
    """peça do kit com UV em metros"""
    M = eul(0, 0, rot); v = p.v @ M.T + V(*at); add(m, v, p.f, [[(a * p.size[0] * sc, b * p.size[1] * sc) for a, b in u] for u in p.uv], ang)
COL, SEG, LUZ = [], [], []
def col(x, y, r): COL.append([round(x, 2), round(-y, 2), round(r, 2)])
def seg(a, b, w=.4): SEG.append([round(a[0], 2), round(-a[1], 2), round(b[0], 2), round(-b[1], 2), w])
def luz(x, y, z, c, r, k, f='fogo', s=.5): LUZ.append(dict(p=[round(x, 2), round(z, 2), round(-y, 2)], c=c, r=r, k=k, f=f, s=s))
Hh = lambda x, y: float(hgt(np.array(x), np.array(y)))
def terrain():
    xs = np.concatenate([np.linspace(-150, -46, 14)[:-1], np.linspace(-46, 46, 64), np.linspace(46, 150, 14)[1:]]); ys = np.concatenate([np.linspace(-150, -54, 13)[:-1], np.linspace(-54, 52, 74), np.linspace(52, 160, 14)[1:]]); X, Y = np.meshgrid(xs, ys); Z = hgt(X, Y); n = len(xs); m = len(ys)
    v = np.stack([X, Y, Z], -1).reshape(-1, 3); f = [[j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i] for j in range(m - 1) for i in range(n - 1)]; uv = [[(v[k][0] * .22, v[k][1] * .22) for k in q] for q in f]; w = sm(.9, -.7, pathd(X, Y) + (fbm(np.stack([X * .9, Y * .9, 0 * X], -1), 3) - .5) * 2.2).ravel(); add('chao', v, f, uv, 180, w)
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
    v = np.array(vs) @ M.T + V(*c) + V(0, 0, dz); add(m, v, [x[::-1] for x in f], [x[::-1] for x in uv], 40)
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
# ================================================================== composição
terrain()
# portão do cemitério
for s in (-1, 1): box('muro', (s * 3.0, -30, Hh(s * 3, -30) - .3), (1.1, 1.1, 3.9), sc=.36); box('pedra', (s * 3.0, -30, Hh(s * 3, -30) + 3.55), (1.45, 1.45, .3)); part('pedra', lathe('b', [(.12, 0), (.34, .16), (.36, .42), (.18, .62), (.10, .7), (0, .95)], n=8), .7, (s * 3.0, -30, Hh(s * 3, -30) + 3.8)); col(s * 3.0, -30, .95); fence((s * 3.6, -30), (s * 9.5, -28.6)); brazier(s * 2.1, -27.6, 1.25)
arch((0, -30, Hh(0, -30)), 0, 4.9, 6.1, .34, 'ferro', bw=.14, leg=False, N=6)
for i in range(9): x = -1.6 + i * .4; part('ferro', loft('p', [((0, 0, 0), .03, .03), ((0, 0, .5 + .25 * math.cos(i - 4)), .02, .02), ((0, 0, .8 + .25 * math.cos(i - 4)), 0, 0)], n=4), 1, (x, -30, 4.6 + 1.05 * (1 - (x / 2.3) ** 2)), 0, 80)
# lápides oeste e leste
for i, (cx, cy, rr) in enumerate(((-11, -19, 8.3), (11, -17, 6.8))):
    for gx in range(-4, 5):
        for gy in range(-4, 5):
            x, y = cx + gx * 2.1 + R.uniform(-.4, .4) + (gy % 2) * .8, cy + gy * 2.3 + R.uniform(-.4, .4)
            if math.hypot(x - cx, y - cy) < rr and pathd(np.array(x), np.array(y)) > .8 and R.random() < .8 and not (i == 1 and math.hypot(x - 9.3, y + 14.6) < 4.4) and not (i == 0 and math.hypot(x + 17, y + 19) < 3.4): tomb(x, y, R.choice((0, 0, 0, 1, 1, 2, 2, 3, 4)), R.uniform(-14, 14) + 0); (candles(x + .1, y - .55) if R.random() < .11 else None)
# cripta aberta do sal, no fundo do cemitério oeste
cx, cy = -17.6, -19; z0 = Hh(cx, cy) - .1
for y in (-1.7, 1.7): wall((cx - 2, cy + y), (cx + 1.6, cy + y), 2.9, .5, 0, 'musgo', base=z0, sc=.4)
wall((cx - 2, cy - 1.9), (cx - 2, cy + 1.9), 2.9, .5, 0, 'musgo', base=z0, sc=.4); arch((cx + 1.55, cy, z0), 90, 2.5, 3.0, .6, 'pedra'); 
v = [(cx - 2.5, cy - 2.3, z0 + 2.85), (cx + 2., cy - 2.3, z0 + 2.85), (cx + 2., cy, z0 + 4.4), (cx - 2.5, cy, z0 + 4.4), (cx - 2.5, cy + 2.3, z0 + 2.85), (cx + 2., cy + 2.3, z0 + 2.85)]; add('telha', v, [[0, 1, 2, 3], [3, 2, 5, 4], [1, 5, 2], [4, 0, 3], [1, 0, 4, 5]], [[(0, 0), (2.4, 0), (2.4, 1.4), (0, 1.4)], [(0, 1.4), (2.4, 1.4), (2.4, 0), (0, 0)], [(0, 0), (2.4, 0), (1.2, .8)], [(0, 0), (2.4, 0), (1.2, .8)], [(0, 0), (2, 0), (2, 2), (0, 2)]], 30); box('pedra', (cx - .9, cy, z0), (1., 1.5, .85)); candles(cx - 1.1, cy + .5, z0 + .85, 3); candles(cx - 1.0, cy - .5, z0 + .85, 3); col(cx - .9, cy, .9)
# praça do caldeirão
ca = Hh(0, 0); part('ferro', loft('cald', [((0, 0, .42), 0, 0), ((0, 0, .44), .5, .5), ((0, 0, .7), .98, .98), ((0, 0, 1.15), 1.14, 1.14), ((0, 0, 1.5), 1.0, 1.0), ((0, 0, 1.62), 1.12, 1.12), ((0, 0, 1.7), 1.14, 1.14), ((0, 0, 1.68), .98, .98), ((0, 0, 1.3), .96, .96)], n=16), .7, (0, 0, ca), 0, 60); col(0, 0, 1.55)
for a in (0, 120, 240): x, y = math.sin(rad(a)) * .82, math.cos(rad(a)) * .82; part('ferro', loft('pe', [((x * 1.25, y * 1.25, -.05), .1, .1), ((x * 1.1, y * 1.1, .3), .08, .08), ((x, y, .62), .13, .13)], n=6), 1, (0, 0, ca))
for i in range(9): a = i * .7; part('casca', loft('lenha', [((math.cos(a) * 1.35, math.sin(a) * 1.35, .06), .09, .09), ((math.cos(a) * .2, math.sin(a) * .2, .3), .075, .075), ((math.cos(a) * .15, math.sin(a) * .15, .31), 0, 0)], n=6), 1, (0, 0, ca))
v = [(math.sin(a) * .97, math.cos(a) * .97, ca + 1.52) for a in np.arange(16) * math.pi / 8]; add('gosma', v, [list(range(15, -1, -1))], [[(p[0] * .5 + .5, p[1] * .5 + .5) for p in v[::-1]]], 30); luz(0, 0, ca + 2.0, (.15, 1., .55), 9.5, 1.5, 'verde', 0); luz(0, -.4, ca + .3, (1., .4, .1), 6, 1.1, 'fogo', .9); luz(.5, .3, ca + .25, (1., .4, .1), 5, 0, 'fogo', .7); luz(-.5, .2, ca + .28, (1., .4, .1), 5, 0, 'fogo', .8)
for i, a in enumerate((28, 62, 118, 152, 208, 242, 298, 332)): x, y = math.sin(rad(a)) * 9.2, math.cos(rad(a)) * 9.2; h = (4.6, 2.2, 4.9, 1.5, 3.2, 4.7, 1.9, 4.8)[i]; column(x, y, h, .46, h < 4.5)
for a, b in ((118, 152), (298, 332)): pass
arch((math.sin(rad(45)) * 9.2, math.cos(rad(45)) * 9.2, ca), -45, 4.6, 5.3, .7, 'pedra', leg=False, N=3)
for x, y in ((-3.6, 5.2), (3.6, 5.2), (-4.4, -4.6), (4.6, -4.4)): brazier(x, y, 1.45)
def bigfork(x, y, rot, h, tilt=(8, -6)):
    M = eul(0, 0, rot) @ eul(*tilt, 0); z = Hh(x, y) - .6; P = [loft('c', [((0, 0, 0), .16, .1), ((0, 0, h * .55), .11, .08), ((0, 0, h * .62), .2, .09), ((0, 0, h * .68), .42, .1), ((0, 0, h * .7), .4, .08)], n=7)] + [loft('d', [((k * .32, 0, h * .68), .085, .07), ((k * .34, -.02, h * .85), .07, .06), ((k * .32, .03, h), 0, 0)], n=5) for k in (-1, 0, 1)]
    for p in P: p.v = p.v @ M.T; part('ferro', p, .7, (x, y, z), 0, 70)
    col(x, y, .5)
bigfork(-7.2, -8.4, 25, 5.4); bigfork(8.6, 7.2, -30, 6.2, (-7, 9)); bigfork(-15.5, 9.5, 60, 4.6, (12, 4))
# pátio leste (cozinha em ruínas) do Cavaleiro Chaleira
wall((17.2, -2.6), (24.5, -5.6), 3.6, .8, .6, seed=1); wall((24.5, -5.6), (33.6, -1.4), 5.2, .8, .45, holes=[(3.2, 1.3, 1.9, 1.1), (6.8, 1.3, 1.9, 1.1)], seed=2); wall((33.6, -1.4), (34.4, 8.4), 6., .8, .4, holes=[(3., 1.4, 2., 1.2), (6.6, 1.4, 2., 1.2)], seed=3); wall((34.4, 8.4), (28, 14.2), 4.6, .8, .55, seed=4); wall((28, 14.2), (18, 11.6), 3.2, .8, .7, seed=5)
tower(35.4, -2.8, 2.6, 12.5, roof=5.5, lit=4); box('muro', (33.0, 3.6, Hh(33, 3.6) - .2), (1.8, 3.2, 1.6), sc=.36); box('muro', (33.5, 3.6, Hh(33, 3.6) + 1.3), (1.0, 2.0, 5.2), sc=.36, taper=.75); arch((32.1, 3.6, Hh(33, 3.6)), 90, 1.5, 1.35, .25, bw=.22, N=4); luz(31.8, 3.6, .7, (1., .4, .1), 9, 1.6, 'fogo', 1.1); seg((33, 1.8), (33, 5.4), 1.3)
for x, y, r in ((20.5, 9.8, .42), (21.4, 10.4, .42), (20.8, 10.9, .4), (30.6, 11.3, .42)): z = Hh(x, y) - .05; part('madeira', lathe('barril', [(r * .8, 0), (r * 1.02, .32), (r * 1.05, .5), (r * 1.0, .7), (r * .8, 1.), (r * .72, .99), (0, .97)], n=10), 1.1, (x, y, z)); [part('ferro', loft('aro', [((0, 0, a), r * b, r * b), ((0, 0, a + .07), r * b, r * b)], n=10), 1, (x, y, z)) for a, b in ((.2, 1.0), (.72, 1.02))]; col(x, y, r + .3)
for x, y in ((22.2, -3.2), (31.4, 9.6)): z = Hh(x, y) - .05; box('madeira', (x, y, z), (.85, .85, .8), R.uniform(0, 60), sc=1.1); col(x, y, .8)
brazier(20.2, 6.6, 1.5); brazier(28.4, -2.8, 1.5)
# pomar morto do Conde
for i, (x, y, h) in enumerate(((-30.5, 1.8, 5.2), (-33.2, 8.4, 5.8), (-28.2, 14.6, 5.), (-20.4, 13.2, 4.6), (-19.8, .4, 4.6), (-25.5, -1.4, 5.4))): tree(x, y, h, 40 + i, .34)
mz = Hh(-31.5, 9.5) - .2; 
for a in range(4): box('pedra', (-31, 10.5, mz + a * .28), (4.2 - a * .8, 3.4 - a * .8, .3), 38, sc=.5)
tomb(-31.2, 10.8, 3, 38); G['pedra'] = G['pedra']; candles(-29.9, 9.4, mz + .28, 5); candles(-31.8, 8.9, mz + .28, 4); col(-31, 10.5, 2.1); brazier(-21.4, 4.0, 1.4, (.85, .18, .75), 1.3); brazier(-27.2, 10.9, 1.4, (.85, .18, .75), 1.3)
for i in range(16): x, y = -25 + R.uniform(-8, 8), 7 + R.uniform(-8, 8); (part('beterraba', lathe('b', [(0, -.12), (.10, -.02), (.16, .1), (.13, .2), (.05, .25), (0, .25)], n=7), 1.5, (x, y, Hh(x, y))) if pathd(np.array(x), np.array(y)) > 1. and dist(np.array(x), np.array(y)) < -1 else None)
# capela em ruínas
for s in (-1, 1): wall((s * 5.2, 14.5), (s * 5.2, 23), 6.4, .9, .35, holes=[(2.2, 1.5, 3.2, 1.6), (6.2, 1.5, 3.2, 1.6)], seed=10 + s); [arch((s * 5.2, y, 1.6), 90, 1.5, 3.4, 1.05, bw=.24, leg=False, N=4) for y in (16.7, 20.7)]; wall((s * 5.2, 23), (s * 11.4, 27.4), 6.8, .9, .3, seed=20 + s); wall((s * 11.4, 27.4), (s * 11.9, 37.5), 7.6, .9, .35, holes=[(3., 1.7, 3.8, 1.8), (7.2, 1.7, 3.8, 1.8)], seed=30 + s); [arch((s * (11.4 + .05 * k), y, 1.8), 90, 1.7, 4.1, 1.05, bw=.26, leg=False, N=4) for k, y in enumerate((30.4, 34.6))]; wall((s * 11.9, 37.5), (s * 6.4, 43.8), 9., .9, .22, seed=40 + s); wall((s * 6.4, 43.8), (0, 45.2), 11.5, .9, .1, holes=[(6.4 if s < 0 else 6.4, .01, .1, 20)], seed=50 + s)
wall((-5.2, 14.5), (5.2, 14.5), 8.2, 1.1, .12, holes=[(5.2, 3.4, 4.6, 0)], seed=60); arch((0, 14.45, Hh(0, 14.5) - .1), 0, 3.4, 4.75, 1.4, bw=.5, N=6); arch((0, 14.0, Hh(0, 14.5) - .1), 0, 4.4, 5.6, .5, bw=.35, N=6)
for s in (-1, 1):
    for y in (18.6, 26.2, 31., 36.): column(s * (3.7 if y < 24 else 7.2), y, 5.4 if (y + s) % 3 > .7 else 3.1, .5, (y + s) % 3 <= .7)
    brazier(s * 2.9, 12.9, 1.5, (.2, 1., .6), 1.4); brazier(s * 4.6, 40.2, 1.6, (.2, 1., .6), 1.5); brazier(s * 8.6, 28.6, 1.5, (.2, 1., .6), 1.3)
for i in range(3): box('pedra', (0, 41.5, Hh(0, 41.5) - .1 + i * .25), (6 - i * .9, 3.4 - i * .7, .27), sc=.5)
box('pedra', (0, 41.9, .75), (2.8, 1.1, 1.05), sc=.5); candles(-.9, 41.8, 1.8, 5); candles(.9, 41.8, 1.8, 5); seg((-2.6, 41), (2.6, 41), 1.2)
rw = [(math.sin(a) * 2.1, 0, math.cos(a) * 2.1) for a in np.arange(14) * math.pi / 7]; add('rosacea', [(p[0], 44.35, 7.1 + p[2]) for p in rw], [list(range(14))], [[(p[0] / 4.2 + .5, p[2] / 4.2 + .5) for p in rw]], 30); part('pedra', loft('aro', [((0, 44.25, 7.1), 2.45, 2.45, (0, 1, .001)), ((0, 44.0, 7.1), 2.35, 2.35, (0, 1, .001)), ((0, 44.0, 7.1), 2.05, 2.05, (0, 1, .001)), ((0, 44.3, 7.1), 2.05, 2.05, (0, 1, .001))], n=14, front=(0, 0, 1)), .6)
# árvores nas encostas
for i in range(46):
    for _ in range(40):
        x, y = R.uniform(-46, 46), R.uniform(-50, 50); dd = dist(np.array(x), np.array(y))
        if 1.6 < dd < 9: break
    tree(x, y, R.uniform(4.5, 8), 100 + i, R.uniform(.24, .42), col_=False, dens=.9, lod=1)
for x, y, h in ((-5.6, -25.5, 5.5), (6.2, -24, 6), (5.8, -9.8, 5), (-3.4, -38, 6), (4.4, -36, 6.5)): tree(x, y, h, int(x * 10) + 400, .33)
# capim
n = 0
while n < 760:
    x, y = R.uniform(-36, 36), R.uniform(-46, 44); pd_, dd = pathd(np.array(x), np.array(y)), dist(np.array(x), np.array(y))
    if pd_ > .5 and dd < 3.5: tuft(x, y, R.uniform(.45, 1.15) * (1.2 if dd > -1 else 1)); n += 1
for i in range(70):
    x, y = R.uniform(-34, 36), R.uniform(-44, 40)
    if pathd(np.array(x), np.array(y)) > .3 and dist(np.array(x), np.array(y)) < 4: s = R.uniform(.15, .6); part('pedra', loft('r', [((0, 0, -.1), s, s * .8, (0, 0, 1)), ((0, 0, s * .4), s * 1.05, s * .9, (.1, 0, 1)), ((.1 * s, 0, s * .85), s * .6, s * .55, (0, 0, 1)), ((.1 * s, 0, s), 0, 0)], n=6, shape=lambda u, v: 1 + .22 * math.sin(u * 17 + i)), .6, (x, y, Hh(x, y)), R.uniform(0, 360), 30)
# castelo ao fundo: norte (atrás da capela) e leste
KEEP = set(G); 
def far(fn):
    for m in ('muro', 'telha', 'pedra', 'janela'): G['_' + m] = G.pop(m, dict(v=[], f=[], uv=[], g=[], ang=[]))
    fn(); 
    for m in ('muro', 'telha', 'pedra', 'janela'): G['longe_' + m] = G.pop(m, dict(v=[], f=[], uv=[], g=[], ang=[])); G[m] = G.pop('_' + m)
def castle():
    for x, y, r, h, rf, l in ((-24, 74, 6.5, 40, 17, 9), (-9, 86, 8.5, 58, 24, 12), (9, 80, 6, 44, 18, 8), (24, 72, 5, 33, 13, 6), (-38, 66, 5, 27, 0, 5), (38, 62, 5.5, 30, 14, 6), (1, 68, 4, 26, 11, 5), (-58, 34, 5, 26, 12, 5), (-66, 12, 6, 34, 15, 6), (62, 26, 6, 32, 14, 6), (70, -4, 5, 27, 0, 5), (-54, -34, 4.5, 24, 11, 4), (52, -40, 5, 28, 13, 5), (-16, -84, 6, 32, 14, 6), (22, -78, 5, 26, 0, 4)): tower(x, y, r, h, 10, rf, True, l, base=2., sc=.16, collide=False)
    for a, b, h in (((-38, 66), (-24, 74), 17), ((-24, 74), (1, 68), 21), ((1, 68), (24, 72), 19), ((24, 72), (38, 62), 15), ((-58, 34), (-66, 12), 14), ((62, 26), (70, -4), 13)): wall(a, b, h, 2.4, .12, step=4, sc=.16, base=2., collide=False)
far(castle)
# ================================================================== AO nos vértices + exportação
sc = reset(); sc.cycles.samples = 40; sc.world.light_settings.distance = 2.6; mats = [m for m in G if G[m]['v']]; objs = {}
for m in mats:
    q = G[m]; me = bpy.data.meshes.new(m); me.from_pydata(q['v'], [], q['f']); uv = me.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv', np.array([c for f in q['uv'] for c in f], float).ravel()); [setattr(p, 'use_smooth', True) for p in me.polygons]
    ob = bpy.data.objects.new(m, me); sc.collection.objects.link(ob); ek = {tuple(sorted(e.vertices)): e.index for e in me.edges}; ef = {}
    for p in me.polygons:
        for e in p.edge_keys: ef.setdefault(tuple(sorted(e)), []).append(p.index)
    sh = np.zeros(len(me.edges), bool); [sh.__setitem__(ek[e], True) for e, fs in ef.items() if len(fs) == 2 and me.polygons[fs[0]].normal.angle(me.polygons[fs[1]].normal, 0) > rad(q['ang'][fs[0]])]; me.attributes.new('sharp_edge', 'BOOLEAN', 'EDGE').data.foreach_set('value', sh); me.color_attributes.new('ao', 'FLOAT_COLOR', 'CORNER'); me.update(); objs[m] = ob
    mt = bpy.data.materials.new(m); mt.use_nodes = True; me.materials.append(mt)
nob = ('capim', 'cartoes', 'janela', 'longe_janela', 'gosma', 'rosacea'); [setattr(objs[m], 'hide_render', True) for m in ('capim', 'cartoes') if m in objs]
bpy.ops.object.select_all(action='DESELECT'); act = [m for m in mats if m not in nob]
for m in act: objs[m].select_set(True)
bpy.context.view_layer.objects.active = objs[act[0]]; sc.render.bake.target = 'VERTEX_COLORS'; bpy.ops.object.bake(type='AO')
out = dict(g={}, col=COL, seg=SEG, luz=LUZ); T_ = 0
for m in mats:
    me = objs[m].data; me.calc_loop_triangles(); nl = len(me.loops); vi = np.zeros(nl, int); me.loops.foreach_get('vertex_index', vi); vc = np.array(G[m]['v']); cn = np.zeros(nl * 3); me.corner_normals.foreach_get('vector', cn); cn = cn.reshape(-1, 3); uv = np.zeros(nl * 2); me.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); a = np.ones(nl * 4); (me.color_attributes['ao'].data.foreach_get('color', a) if m not in nob else None); a = a.reshape(-1, 4)[:, 0]; w = np.array(G[m]['g'])
    if m not in nob: s = np.zeros(len(vc)); k = np.zeros(len(vc)); np.add.at(s, vi, a); np.add.at(k, vi, 1); a = .5 * a + .5 * (s / np.maximum(k, 1))[vi]; a = np.clip(a, .03, 1) ** 1.25
    if m == 'capim': a = np.where(uv[:, 1] < .5, .28, 1.); cn[:] = (0, 0, 1)
    if m == 'cartoes': a = np.full(nl, .8)
    key = {}; o = dict(p=[], n=[], uv=[], c=[], i=[]); 
    if m == 'chao': o['g'] = []
    for t in me.loop_triangles:
        for l in t.loops:
            p, n_, u_ = vc[vi[l]], cn[l], uv[l]; kk = (vi[l], tuple(np.round(n_, 1)), tuple(np.round(u_, 2)), round(a[l], 1))
            if kk not in key:
                key[kk] = len(key); o['p'] += [round(p[0] * 100), round(p[2] * 100), round(-p[1] * 100)]; o['n'] += [round(n_[0] * 50), round(n_[2] * 50), round(-n_[1] * 50)]; o['uv'] += [round(u_[0] * 200), round(u_[1] * 200)]; o['c'].append(round(float(a[l]) * 50)); (o['g'].append(round(float(w[vi[l]]) * 20)) if m == 'chao' else None)
            o['i'].append(key[kk])
    out['g'][m] = o; T_ += len(me.loop_triangles)
xs, ys = np.arange(-48, 48.1, 1.), np.arange(-54, 54.1, 1.); X, Y = np.meshgrid(xs, -ys[::1]); out['alt'] = dict(x0=-48, z0=-54, n=len(xs), m=len(ys), h=[round(float(v), 2) for v in hgt(X, Y).ravel()], d=[round(float(v), 1) for v in dist(X, Y).ravel()])
json.dump(out, open(os.path.join(OUT, 'mundo.json'), 'w'), separators=(',', ':')); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BLEND, 'mundo.blend'), compress=True); print('## mundo', T_, 'tris', {m: len(out['g'][m]['i']) // 3 for m in mats}, os.path.getsize(os.path.join(OUT, 'mundo.json')) // 1024, 'KB')
