"""Peças soltas do mundo aberto: árvores, mato, pedra, beira de estrada e lugares sem nome que o gerador espalha pelo terreno. Saída: web/assets/mundo.json.
Ordem do arquivo: texturas (t_mun_*), ferramentas de malha, plantas por terra, pedras, beira de estrada, lugares pequenos, forno e gravação.
Cada peça é uma função com nome, desenhada em volta da origem num chão plano e enterrada uns 40 cm. LOD[0] = 1 pede a versão de longe (até um quarto dos triângulos).
Variáveis de ambiente: TEX=1 refaz as texturas; SO_TEX=1 para depois delas; SO=nome,nome assa só essas; RAPIDO=1 baixa a amostragem; SAIDA muda a pasta."""
import base64, json, os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from z_comum import *
import cena
from scipy.spatial import ConvexHull
cena.hgt = lambda x, y: np.zeros(np.broadcast(np.asarray(x, float), np.asarray(y, float)).shape)          # chão de prova: plano
PI = math.pi
# ================================================================== texturas
def foto(pid, n=512, kind='Color'): return np.asarray(Image.open(os.path.join(PHOTOS, pid, f'{pid}_1K-JPG_{kind}.jpg')).convert('RGB').resize((n, n), Image.LANCZOS), float) / 255
def toro(n, k, s, o=4, g=.5, fio=1.):
    """ruído que se repete sem emenda; fio > 1 estica na vertical. média .5"""
    r = np.random.default_rng(int(s * 100) + 7); t = 0
    for i in range(o): e = n / (k * 5.2 * 2 ** i); q = ndi.gaussian_filter(r.standard_normal((n, n)), (e * fio, e), mode='wrap'); t = t + q / q.std() * g ** i
    return np.clip(.5 + t / t.std() * .16, 0, 1)
def celulas(n, k, s, est=1.):
    """rachas em placas (Voronoi que se repete): distância até a borda da placa, 0 na racha, e um número por placa. est > 1: placas mais altas que largas"""
    q = np.random.default_rng(s); P = q.random((k, 2)); Y, X = np.mgrid[0:n, 0:n] / n; w = (toro(n, 3, s + 3, 3) - .5) * .06; X, Y = X + w, Y + np.roll(w, n // 3, 0); D = []
    for a, b in P: dx, dy = (X - a + .5) % 1 - .5, ((Y - b + .5) % 1 - .5) / est; D.append(np.hypot(dx, dy))
    D = np.array(D); i = np.argmin(D, 0); o = np.sort(D, 0); return (o[1] - o[0]) * math.sqrt(k), q.random(k)[i]
cinza_ = lambda c, k: lum(c)[..., None] + (c - lum(c)[..., None]) * k
def relevo(h, k=6., s=1): h = ndi.gaussian_filter(h, s, mode='wrap'); return np.clip(1 + ((np.roll(h, -2, 0) - np.roll(h, 2, 0)) + (np.roll(h, -2, 1) - np.roll(h, 2, 1)) * .6) * k, .25, 1.9)
def grava(c, nome, expo=.25, k=1.25, size=512, q=84): c = tone(np.clip(c, 0, 4), np.ones(c.shape[:2], bool), expo, k); Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)).resize((size, size), Image.LANCZOS).save(os.path.join(OUT, nome + '.jpg'), quality=q, subsampling=0); print('##', nome, os.path.getsize(os.path.join(OUT, nome + '.jpg')) // 1024, 'KB')
def texturas():
    N = 512; g3 = lambda a: a[..., None]
    # rocha da serra: veio inclinado, fraturas finas que aparecem e somem, líquen claro em mancha
    a = cinza_(foto('Rock058', N), .4) * V(1.25, 1.15, 1.18); b = cinza_(foto('Rock051', N), .4) * V(.95, .93, 1.0); d, p = celulas(N, 9, 4, .55); d2, p2 = celulas(N, 34, 14, .5); h = lum(foto('Rock051', N, 'Displacement')); h2 = lum(foto('Rock058', N, 'Displacement')); on_ = sm(.42, .62, toro(N, 2.2, 71, 3)); c = mix(a, b, sm(.36, .60, toro(N, 1.6, 9, 4)))
    ra = 1 - (1 - sm(.0, .05, d + (toro(N, 14, 3, 3) - .5) * .05)) * (.35 + .65 * on_); rb = 1 - (1 - sm(.0, .06, d2)) * sm(.55, .7, toro(N, 3, 72, 3)) * .7
    c *= g3((.74 + .42 * p) * (.86 + .26 * p2) * (.2 + .8 * ra) * (.3 + .7 * rb) * relevo(h * .9 + h2 * .5 + sm(0, .10, d) * .10 + p2 * .10, 4.2, 1.) * (.55 + .9 * toro(N, 2.2, 31, 5, .62)))
    li = sm(.60, .70, toro(N, 3.2, 44, 5, .62)) * sm(.45, .6, toro(N, 9, 45, 3)); c = mix(c, V(.60, .62, .54) * g3(.4 + .9 * toro(N, 12, 46, 3)), li * .55); c = mix(c, c * V(.66, .80, .56) * .85, sm(.58, .78, toro(N, 1.5, 61, 4)) * .7); grava(c, 't_mun_rocha', .225, 1.3)
    # madeira carbonizada: fibra em pé, placas de jacaré miúdas, quina de cinza, fundo quase preto
    d, p = celulas(N, 190, 8, 2.4); f = toro(N, 14, 12, 4, .62, 5.); f2 = toro(N, 30, 13, 3, .6, 4.); w = lum(np.rot90(foto('Wood051', N))); w = w / w.mean(); c = V(.150, .130, .140) * g3((.35 + 1.1 * p) * (.25 + 1.5 * f) * np.clip(w, .4, 1.8)); br = sm(.16, .30, d) * sm(.75, .36, d) * sm(.40, .62, f2)
    c += V(.40, .40, .46) * g3(br * sm(.46, .70, toro(N, 3, 21, 4)) * .75); c *= g3(.10 + .90 * sm(.02, .20, d + (f2 - .5) * .25)) * g3(relevo(sm(0, .3, d) * .22 + f2 * .5, 3.4, .8)); c = mix(c, V(.27, .17, .12) * g3(.3 + 1.2 * f), sm(.70, .78, toro(N, 2.4, 52, 4, .5, 2.)) * .5); grava(c, 't_mun_carvao', .135, 1.25)
    # cerca viva morta: gravetos emaranhados, folha seca presa, buraco escuro
    r = random.Random(5); M = N * 2; im = Image.new('RGB', (M, M), (10, 8, 12)); D_ = ImageDraw.Draw(im); k = toro(N, 3, 5, 4)
    def nas9(f):
        for ox in (-M, 0, M):
            for oy in (-M, 0, M): f(ox, oy)
    for i in range(2300):
        x, y, a, l = r.random() * M, r.random() * M, r.gauss(1.57, .85), r.uniform(60, 190); u = (.16 + .84 * i / 2300) * r.uniform(.6, 1.25) * (.5 + k[int(y / 2) % N, int(x / 2) % N]); q = tuple(int(min(255, v * u)) for v in r.choice(((116, 98, 90), (100, 88, 92), (128, 102, 80)))); dx, dy, cu = math.cos(a) * l / 2, math.sin(a) * l / 2, r.uniform(-22, 22); w = r.choice((4, 5, 6, 8))
        if -200 < x < M + 200: nas9(lambda ox, oy: D_.line([(x + ox - dx, y + oy - dy), (x + ox + cu, y + oy + cu * .4), (x + ox + dx, y + oy + dy)], fill=q, width=w) if -160 < x + ox < M + 160 and -160 < y + oy < M + 160 else None)
        if i > 500 and i % 2:
            t = r.uniform(11, 24); b = r.uniform(0, 6.28); u *= r.uniform(.7, 1.2); q2 = tuple(int(min(255, v * u)) for v in r.choice(((112, 70, 44), (92, 88, 52), (74, 84, 56), (120, 84, 50)))); P = [(math.cos(b + g) * t * e, math.sin(b + g) * t * e) for g, e in ((0, 1.25), (1.1, .55), (2.2, .5), (3.14, 1.1), (4.1, .5), (5.2, .55))]; nas9(lambda ox, oy: D_.polygon([(x + ox + u_, y + oy + v_) for u_, v_ in P], fill=q2) if -40 < x + ox < M + 40 and -40 < y + oy < M + 40 else None)
    c = np.asarray(im.resize((N, N), Image.BOX), float) / 255; c *= g3(.5 + .95 * toro(N, 2.2, 77, 4)); grava(c, 't_mun_sebe', .185, 1.2)
    folhagem()
class Pena:
    """desenho com a origem deslocada, para nada ser cortado antes da hora"""
    def __init__(s, im, o): s.d, s.o = ImageDraw.Draw(im), o
    def pol(s, p, c): s.d.polygon([(x + s.o, y + s.o) for x, y in p], fill=c)
    def lin(s, p, c, w): s.d.line([(x + s.o, y + s.o) for x, y in p], fill=c, width=int(w), joint='curve')
def folhagem():
    """dois atlas de quatro células de 256. t_mun_mato (balança e o pé some no chão): trigo morto | capim seco | junco | taboa. t_mun_ramos (parado): pinho | cardo | galho pelado | cerca viva"""
    S, F_ = 1024, 700; q = random.Random(21); cel = [Image.new('RGBA', (S + 2 * F_, S + F_), (0, 0, 0, 0)) for _ in range(8)]; esc = lambda c, v: tuple(int(min(255, u * v)) for u in c) + (255,)
    def gota(d, x, y, a, t, c, g=.34): ca, sa = math.cos(a), -math.sin(a); d.pol([(x + (u * ca - v * sa) * t, y + (u * sa + v * ca) * t) for u, v in ((0, 0), (.45, -g), (1, 0), (.45, g))], c)
    def talo(d, x, y, a, L, w, c, da=0., n=10, fim=.35):
        """talo curvo; devolve os pontos e o ângulo da ponta. Escuro no pé, claro no alto"""
        P = [(x, y)]
        for k in range(n): a += da / n + q.uniform(-.03, .03); x, y = x + math.cos(a) * L / n, y - math.sin(a) * L / n; P.append((x, y))
        for k in range(n): d.lin([P[k], P[k + 1]], esc(c, .42 + .62 * k / n), max(6, w * (1 - (1 - fim) * k / n)))
        return P, a
    d = Pena(cel[0], F_)                                 # trigo morto: colmo fino, espiga caída com barba
    for i in range(62):
        x = S * (.5 + q.uniform(-.40, .40)); v = q.uniform(.55, 1.15) * (.6 + .5 * i / 62); c = q.choice(((168, 138, 84), (150, 118, 72), (132, 110, 82), (116, 92, 70))); s_ = q.choice((-1, 1)); P, a = talo(d, x, S, 1.57 + (x / S - .5) * .5 + q.uniform(-.16, .16), S * q.uniform(.45, .86), 10, esc(c, v)[:3], s_ * -q.uniform(.1, 1.1)); x, y = P[-1]
        if q.random() < .26: P2 = [(x, y), (x + s_ * q.uniform(60, 130), y + q.uniform(80, 200))]; d.lin(P2, esc(c, v * .8), 8); continue           # colmo quebrado
        for k in range(8):
            a -= s_ * .13; x, y = x + math.cos(a) * 17, y - math.sin(a) * 17
            for e in (-1, 1): gota(d, x, y, a + e * .55, 40, esc(c, v * q.uniform(.95, 1.35)), .3)
            if k % 2: gota(d, x, y, a + q.uniform(-.5, .5), 92, esc(c, v * .9), .07)
        if q.random() < .5: k = q.randint(3, 6); gota(d, *P[k], 1.57 + q.choice((-1, 1)) * q.uniform(.6, 1.5), q.uniform(110, 210), esc(c, v * .75), .08)
    d = Pena(cel[1], F_)                                 # capim comprido e seco, penteado pelo vento
    for i in range(130): x = S * (.5 + q.uniform(-.42, .42)); v = q.uniform(.55, 1.15) * (.5 + .6 * i / 95); c = q.choice(((156, 146, 104), (134, 136, 98), (172, 148, 108), (122, 116, 104))); talo(d, x, S, 1.57 + (x / S - .5) * 1.1 + q.uniform(-.25, .25), S * q.uniform(.35, .92), 23, esc(c, v)[:3], q.uniform(-1.3, .5), 9, .3)
    d = Pena(cel[2], F_)                                 # junco: vara alta, lâmina quebrada, penacho
    for i in range(44):
        x = S * (.5 + q.uniform(-.38, .38)); v = q.uniform(.55, 1.1) * (.6 + .5 * i / 44); c = q.choice(((132, 142, 108), (154, 142, 104), (112, 124, 102))); P, a = talo(d, x, S, 1.57 + (x / S - .5) * .3 + q.uniform(-.09, .09), S * q.uniform(.55, .96), 19, esc(c, v)[:3], q.uniform(-.25, .25), 9, .5)
        for k in range(3): j = q.randint(2, 8); s_ = q.choice((-1, 1)); L = q.uniform(130, 270); x0, y0 = P[j]; x1, y1 = x0 + s_ * L * .55, y0 - L * .62; d.pol([(x0 - 7, y0), (x1, y1), (x1 + s_ * L * .4, y1 + L * q.uniform(.1, .7)), (x1 - s_ * 4, y1 + 24), (x0 + 7, y0)], esc(c, v * q.uniform(.7, 1.1)))
        if i % 3 == 0:
            for k in range(13): gota(d, P[-1][0] + q.uniform(-14, 14), P[-1][1] + k * 13 - 60, 1.57 + q.uniform(-.8, .8), q.uniform(50, 90), esc((128, 104, 96), v * q.uniform(.8, 1.2)), .16)
    d = Pena(cel[3], F_)                                 # taboa: lâminas largas e charutos de felpa
    for i in range(30): x = S * (.5 + q.uniform(-.34, .34)); v = q.uniform(.45, 1.0) * (.55 + .55 * i / 30); talo(d, x, S, 1.57 + (x / S - .5) * .8 + q.uniform(-.1, .1), S * q.uniform(.5, .9), 27, esc(q.choice(((84, 106, 72), (108, 112, 74), (70, 90, 70))), v)[:3], q.uniform(-.6, .6), 9, .18)
    for i in range(9): x = S * (.14 + .72 * (i + q.uniform(.1, .9)) / 9); P, a = talo(d, x, S, 1.57 + (x / S - .5) * .35 + q.uniform(-.06, .06), S * q.uniform(.6, .88), 11, (120, 116, 80), q.uniform(-.15, .15), 8, .8); (x0, y0), (x1, y1) = P[-1], (P[-1][0] + math.cos(a) * 150, P[-1][1] - math.sin(a) * 150); d.lin([(x0, y0), (x1, y1)], (64, 40, 28, 255), 40); [d.lin([(X - 14, Y), (X + 14, Y)], (64, 40, 28, 255), 26) for X, Y in ((x0, y0 + 6), (x1, y1 - 8))]; d.lin([(x0 - 9, y0), (x1 - 9, y1)], (124, 82, 52, 255), 13); d.lin([(x1, y1), (x1 + 6, y1 - 60)], (120, 104, 70, 255), 9)
    d = Pena(cel[4], F_)                                 # pinho: galho com agulha rala caída, meio pelado
    def pinho(x, y, a, L, w, n):
        P, a2 = talo(d, x, y, a, L, w, (82, 68, 62), q.uniform(-.5, .5), 8, .3)
        for k in range(2, 9):
            for e in (-1, 1):
                if n > 1 and q.random() < .72: pinho(*P[k - 1], a + e * q.uniform(.7, 1.15), L * q.uniform(.24, .40) * (1.35 - k / 9), w * .45, n - 1)
                elif n == 1:
                    for j in range(4): v = q.uniform(.5, 1.2); gota(d, P[k - 1][0] + q.uniform(-9, 9), P[k - 1][1], -1.57 + e * q.uniform(.1, 1.5), q.uniform(70, 150), esc(q.choice(((70, 92, 70), (96, 90, 64), (112, 82, 58), (58, 78, 68))), v), .055)
    pinho(S * .5, S, 1.57, S * .95, 30, 2)
    d = Pena(cel[5], F_)                                 # cardo: candelabro de espinho
    def folhao(x, y, a, L, c):
        for k in range(7): t = k / 7; X, Y = x + math.cos(a - t * .5) * L * t, y - math.sin(a - t * .5) * L * t; [gota(d, X, Y, a + e * 1.0, L * .34 * (1.1 - t), esc(c, q.uniform(.6, 1.1)), .16) for e in (-1, 1)]; gota(d, X, Y, a - t * .5, L * .3, esc(c, .8), .22)
    for i, (x, a, L) in enumerate(((.36, 1.75, .66), (.62, 1.42, .74), (.50, 1.57, .93), (.28, 1.95, .42), (.74, 1.2, .48))):
        c = ((104, 112, 88), (122, 104, 86))[i % 2]; P, _ = talo(d, S * x, S, a, S * L, 21, c, q.uniform(-.2, .2), 9, .55); [folhao(*P[k], 1.57 + (-1) ** k * q.uniform(.5, 1.2), q.uniform(150, 250) * (1.2 - k / 9), c) for k in range(0, 8)]
        for X, Y, s_ in [(*P[-1], 1.)] + [(P[6][0] + e * 120, P[6][1] - 90, .7) for e in (-1, 1)]:
            d.lin([P[6], (X, Y)], esc(c, .8), 13); [gota(d, X, Y - 26 * s_, b, 62 * s_, esc((88, 84, 66), q.uniform(.7, 1.2)), .2) for b in np.linspace(-.6, 3.7, 12)]; [gota(d, X, Y - 40 * s_, b, 92 * s_, esc((132, 76, 118), q.uniform(.7, 1.15)), .10) for b in np.linspace(.5, 2.6, 11)]
    d = Pena(cel[6], F_)                                 # galho pelado: leque de garras
    def garra(x, y, a, L, w, n):
        for k in range(3): a += q.uniform(-.45, .45); x2, y2 = x + math.cos(a) * L / 3, y - math.sin(a) * L / 3; v = q.uniform(.75, 1.15); d.lin([(x, y), (x2, y2)], esc((138, 130, 128), v * (.7 + .1 * n)), max(9, w * (1 - k * .14))); x, y = x2, y2; (garra(x, y, a + q.choice((-1, 1)) * q.uniform(.5, 1.1), L * q.uniform(.5, .75), w * .6, n - 1) if n > 1 and k else None)
        if n > 1: garra(x, y, a + q.uniform(-.5, .5), L * q.uniform(.6, .85), w * .7, n - 1)
    [garra(S * .5, S, a, S * .34, 36, 5) for a in (1.57, 1.05, 2.1)]
    d = Pena(cel[7], F_)                                 # beira de cerca viva: ponta de graveto aparada
    for i in range(110):
        x = S * (.5 + q.uniform(-.47, .47)); v = q.uniform(.5, 1.) * (.5 + .6 * i / 110); P, a = talo(d, x, S, 1.57 + q.uniform(-.5, .5), S * q.uniform(.18, .52), 12, esc((112, 98, 92), v)[:3], q.uniform(-.7, .7), 6, .5)
        for k in range(1, 7):
            if q.random() < .55: gota(d, *P[k], q.uniform(0, 3.1), q.uniform(34, 62), esc(q.choice(((112, 72, 46), (92, 88, 54), (74, 82, 56), (122, 88, 54))), v * q.uniform(.8, 1.25)))
    for at, l in (('t_mun_mato', cel[:4]), ('t_mun_ramos', cel[4:])):
        o = Image.new('RGBA', (S * 4, S), (0, 0, 0, 0))
        for i, c in enumerate(l): c = c.crop(c.getbbox()); m = int(S * .04); baixo = at == 't_mun_ramos' and i == 3; c = c.resize((S - 2 * m, int(S * .55) if baixo else S - m), Image.LANCZOS); o.paste(c, (i * S + m, S - c.height))
        a = np.asarray(o.resize((2048, 512), Image.BOX), float) / 255; al = a[..., 3:]; ix = ndi.distance_transform_edt(al[..., 0] < .5, return_indices=True, return_distances=False); c = a[ix[0], ix[1]][..., :3]; o = Image.fromarray((np.concatenate([c, al], -1) * 255).astype(np.uint8)).resize((1024, 256), Image.BOX); o.quantize(80, method=Image.Quantize.FASTOCTREE).save(os.path.join(OUT, at + '.png'), optimize=True); print('##', at, os.path.getsize(os.path.join(OUT, at + '.png')) // 1024, 'KB')
if os.environ.get('TEX') or not all(os.path.exists(os.path.join(OUT, f't_mun_{n}')) for n in ('rocha.jpg', 'carvao.jpg', 'sebe.jpg', 'mato.png', 'ramos.png')): texturas()
if os.environ.get('SO_TEX'): sys.exit()
# ================================================================== ferramentas de malha
LOD = [0]; longe = lambda: LOD[0] == 1
PECAS = {}                                           # nome -> (grupo, função, tem versão de longe)
def peca_(nome, grupo, dist=False):
    """@peca_('nome', 'terra', True): registra a peça. dist: desenha também a versão de longe (a função consulta longe())"""
    def d(f): PECAS[nome] = (grupo, f, dist); return f
    return d
un = lambda v: V(*v) / max(1e-9, np.linalg.norm(v))
pol = lambda a, r, z=0.: V(math.cos(a) * r, math.sin(a) * r, z)
def haste(m, pts, rs, n=6, sc=.42, forma=None, ang=80, achata=1., pe=False, torce=0., tampa=False, ao=0., dobra=False):
    """tubo por qualquer caminho, sem torcer sozinho; a textura fecha certa na emenda. forma(u, t) deforma o corte; torce: voltas do corte até a ponta; pe: primeiro anel deitado no chão; ao: sombra fixa (0 = assada). Ao longe, vara fina vira um cone reto, a não ser com dobra"""
    if longe() and n <= 3 and not pe and not dobra: pts, rs = [pts[0], pts[-1]], [rs[0], rs[-1]]
    P = [V(*p) for p in pts]; k = len(P); T = [un(P[min(i + 1, k - 1)] - P[max(i - 1, 0)]) for i in range(k)]
    if pe: T[0] = V(0, 0, 1)
    F = V(0, -1, 0) if abs(T[0][1]) < .9 else V(0, 0, 1); v, L, ini = [], [0.], []; nu = max(1, round(2 * PI * np.mean([r for r in rs if r > 1e-6]) * sc))
    for i in range(k):
        F = un(F - T[i] * F.dot(T[i])); X = np.cross(T[i], F); i and L.append(L[-1] + np.linalg.norm(P[i] - P[i - 1])); ini.append(len(v)); t = i / (k - 1)
        if rs[i] <= 1e-6: v.append(P[i]); continue
        for j in range(n): a = 2 * PI * (j / n + torce * t); q = rs[i] * (forma(j / n, t) if forma else 1.); v.append(P[i] + X * math.sin(a) * q + F * math.cos(a) * q * achata)
    g = lambda i, j: ini[i] + (0 if rs[i] <= 1e-6 else j % n); f, uv = [], []; w = lambda i, j: (j / n * nu, L[i] * sc)
    for i in range(k - 1):
        for j in range(n):
            q = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]
            if rs[i] <= 1e-6: del q[1]
            elif rs[i + 1] <= 1e-6: del q[3]
            f.append([g(*c) for c in q]); uv.append([w(*c) for c in q])
    if tampa and rs[-1] > 1e-6: f.append([g(k - 1, j) for j in range(n)]); uv.append([(.5 + math.sin(2 * PI * j / n) * rs[-1] * sc, .5 + math.cos(2 * PI * j / n) * rs[-1] * sc) for j in range(n)])
    add(m, v, f, uv, ang, [ao] * len(v)); return P
# folhagem em cartão: nome -> material e célula (u0, u1, v0, v1)
FOLHA = {'galho': ('cou_folhas', 0, .25, 0, 1), 'samambaia': ('cou_folhas', .25, .5, 0, 1), 'cipo': ('cou_folhas', .5, .75, 0, 1), 'espinho': ('cou_folhas', .75, 1, 0, 1), 'graveto': ('cartoes', .5, 1, 0, 1), 'branco': ('mun_galho', .5, .75, 0, 1),
         **{n: (m, i * .25, i * .25 + .25, 0, 1) for m, l in (('mun_mato', ('trigo', 'capim', 'junco', 'taboa')), ('mun_ramos', ('pinho', 'cardo', 'pelado', 'sebe'))) for i, n in enumerate(l)}}
CARTAO = ('cou_folhas', 'mun_mato', 'mun_ramos', 'mun_galho', 'cartoes', 'capim')
def carta(qual, b, lado, sobe, ao=(.3, 1.), alto=1.):
    """cartão solto: b é o meio da base, lado a largura inteira, sobe o vetor até o alto. alto < 1 usa só a parte de baixo da célula"""
    m, u0, u1, v0, v1 = FOLHA[qual]; e = .004; u0, u1, v0, v1 = u0 + e, u1 - e, v0 + e, v0 + (v1 - v0) * alto - e; u0, u1 = (u1, u0) if R.random() < .5 else (u0, u1); b, l, s = V(*b), V(*lado) * .5, V(*sobe); add(m, [b - l, b + l, b + l + s, b - l + s], [[0, 1, 2, 3]], [[(u0, v0), (u1, v0), (u1, v1), (u0, v1)]], 180, [ao[0], ao[0], ao[1], ao[1]])
def cruz_(qual, b, d, w, h, a=0., n=2, ao=(.3, 1.)):
    """cartões cruzados em volta da direção d: nunca somem de perfil"""
    d = un(d); x = un(np.cross(d, V(0, 0, 1) if abs(d[2]) < .9 else V(1, 0, 0))); y = np.cross(d, x)
    for i in range(n): t = a + PI * i / n; carta(qual, b, (x * math.cos(t) + y * math.sin(t)) * w, d * h, ao)
def tufo(qual, x, y, w, h, n=2, a=None, pende=.14, z=-.12, vento=(0, 0), ao=(.3, 1.)):
    """mato: n cartões em leque, cada um um pouco torto"""
    a = R.uniform(0, PI) if a is None else a
    for i in range(n): t = a + PI * i / n + R.uniform(-.15, .15); carta(qual, (x, y, z), pol(t, w * R.uniform(.9, 1.1)), V(R.uniform(-pende, pende) + vento[0], R.uniform(-pende, pende) + vento[1], 1) * h * R.uniform(.88, 1.08), ao)
def pende(p, L, w, a=0.): carta('cipo', (p[0], p[1], p[2] - L), pol(a, w), (0, 0, L), (.45, .9))
def lascas(m, c, r, k, h, sc=.5, d=(0, 0, 1), n=3):
    """ponta rasgada: farpas em volta de um tronco partido"""
    d = un(d); x = un(np.cross(d, V(0, 1, 0) if abs(d[1]) < .9 else V(1, 0, 0))); y = np.cross(d, x)
    for i in range(k): a = 2 * PI * i / k + R.uniform(-.3, .3); o = (x * math.cos(a) + y * math.sin(a)) * r * .62; haste(m, [V(*c) + o - d * h * .2, V(*c) + o * R.uniform(.9, 1.35) + d * h * R.uniform(.2, 1.)], [r * R.uniform(.26, .5), 0], n, sc)
def casco(m, q, c, s, n=14, sc=.42, giro=(0, 0, 0), caixa=.75, ang=24, corta=None, topo=None, jit=.16, afina=0.):
    """pedra lascada: casca convexa de pontos soltos num elipsoide meio quadrado, em facetas. topo/corta: aparam em cima e embaixo (alturas locais, -1 a 1)"""
    n = max(6, round(n * .38)) if longe() else n; P = []; o = q.uniform(0, 6)
    for i in range(n): z = 1 - 2 * (i + .5) / n; r = math.sqrt(1 - z * z); a = i * 2.39996 + o; p = V(math.cos(a) * r, math.sin(a) * r, z); p = np.sign(p) * np.abs(p) ** caixa * q.uniform(1 - jit, 1 + jit * .6); P.append(p)
    P = np.array(P); P[:, 2] = np.clip(P[:, 2], corta if corta is not None else -9, topo if topo is not None else 9); P += np.array([[q.uniform(-.02, .02) for _ in range(3)] for _ in P]); P[:, :2] *= (1 - afina * (P[:, 2:] + 1) / 2); P = P * V(*s); H = ConvexHull(P); M = eul(*giro); vi = {}; v, f, uv = [], [], []; W = lambda p: tuple(M @ p + V(*c)); k = q.uniform(0, 3)
    for t, e in zip(H.simplices, H.equations):
        t = list(t); nr = np.cross(P[t[1]] - P[t[0]], P[t[2]] - P[t[0]])
        if nr.dot(e[:3]) < 0: t = t[::-1]
        for i in t:
            if i not in vi: vi[i] = len(v); v.append(W(P[i]))
        ax = int(np.argmax(np.abs(e[:3]))); a, b = ((1, 2), (0, 2), (0, 1))[ax]; f.append([vi[i] for i in t]); uv.append([(P[i][a] * sc + k, P[i][b] * sc + k) for i in t])
    add(m, v, f, uv, ang)
def tabua(m, a, b, w=.16, e=.05, sc=.8, gira=0., pontas=True): viga(m, a, b, w, e, sc, gira, pontas and not longe())
def pau(m, a, b, r=.05, n=4, sc=.6, r2=None, ponta=False, tampa=True): haste(m, [a, b], [r, 0 if ponta else (r2 or r * .85)], 3 if longe() else n, sc, ang=50, tampa=tampa and not ponta and not longe())
def corda_(pts, r=.02, m='cou_corda'): longe() or haste(m, pts, [r] * len(pts), 3, 1.5)
# ------------------------------------------------------------------ árvore: primeiro o esqueleto, depois a malha de perto ou de longe
class Arv:
    def __init__(s, seed, m, folha, sc=.42): s.q, s.m, s.folha, s.sc, s.t, s.g, s.c, s.rz, s.pares, s.copa = random.Random(seed), m, folha, sc, [], [], [], [], True, {'galho': 1.75, 'graveto': 1.9}.get(folha, 1.25)
    def eixo(s, H, r, S=4, giro=.42, inc=(0, 0), ph=0., passo=1.95):
        """caminho do tronco: sobe em cotovelos, em espiral"""
        P = [V(0, 0, -.42), V(0, 0, r * .9)]; d = un((*inc, 1.))
        for i in range(S): P.append(P[-1] + un(d + pol(ph + i * passo, giro)) * H / S)
        return P
    def tronco(s, pts, rs, n=6, forma=None, torce=0., nl=4, pula=None): s.t.append(([V(*p) for p in pts], list(rs), n, forma, torce, nl, pula)); return s.t[-1][0]
    def ramo(s, p, d, L, r, n=2, mole=.42, sobe=(-.1, .55), filhos=(1, 2), S=None, fol=1., esp=None):
        """galho com cotovelos: vira garra na ponta"""
        q = s.q; pts, rs = [V(*p)], [r]; dd = un(d); S = S or (3 if n > 1 else 2); a = q.uniform(0, 6.28)
        for i in range(S): dd = un(dd + V(math.cos(a), math.sin(a), q.uniform(*sobe)) * mole); a += q.choice((2.1, 2.7, -2.4)); pts.append(pts[-1] + dd * L / S); rs.append(0 if i == S - 1 else r * (1 - (i + 1) / (S + .35)))
        s.g.append((n, pts, rs))
        if n > 1:
            for k in range(q.choice(filhos)): i = q.randint(1, S - 1); b = q.uniform(0, 6.28); s.ramo(pts[i], dd * .5 + V(math.cos(b), math.sin(b), q.uniform(-.1, .5) + sum(sobe) * .3), L * q.uniform(.5, .72), max(rs[i], r * .3) * .72 + .01, n - 1, mole, sobe, filhos, None, fol, esp)
        if fol and s.folha: k = L * q.uniform(.85, 1.2) * fol; s.c.append((n, pts[-2] if n == 1 else pts[-3], dd, k * (esp or 1.15) * s.copa, k * .5 * (1 + s.copa), q.uniform(0, 3.14)))
        return pts
    def raizes(s, k, r, alc=(3.2, 4.8), alto=1.6, ph=0., longas=False):
        for i in range(k):
            a = ph + i * 2 * PI / k + s.q.uniform(-.3, .3); R2 = r * s.q.uniform(*alc); b = a + s.q.choice((-1, 1)) * s.q.uniform(.15, .4); P = [pol(a, r * .55, r * alto), pol(a, r * 1.75, .16 + r * .42), pol(b, R2, -.32)]; w = [r * .52, r * .34, 0]
            if longas: P.insert(2, pol((a + b) / 2, (r * 1.75 + R2) * .56, .10 + r * .12)); w.insert(2, r * .2)
            s.rz.append((P, w))
    def cipos(s, k, L=(1.6, 3.2), w=(1., 1.9)):
        """cipó pendurado no meio dos galhos grossos, ao comprido deles"""
        g = [q for q in s.g if q[0] > 1]
        for i in range(k): _, P, _r = g[(i * 2 + 1) % len(g)]; j = 1 + i % 2; d = P[j] - P[j - 1]; x, y, l = s.q.uniform(.4, .8), s.q.uniform(*L), s.q.uniform(*w); (pende(P[j - 1] + d * x + V(0, 0, .12), y, l, math.atan2(d[1], d[0])) if not longe() or i == 0 else None)
    def poe(s, esc=.92, dois=True):
        """esc: quanto crescem os cartões que sobram ao longe"""
        for P, rs, n, forma, torce, nl, pula in s.t:
            if longe(): i = pula or sorted({1, (len(P)) // 2, len(P) - 1}); haste(s.m, [P[0]] + [P[j] for j in i], [rs[0]] + [rs[j] for j in i], nl, s.sc, pe=True)
            else: haste(s.m, P, rs, n, s.sc, forma, pe=True, torce=torce)
        for P, w in s.rz: longe() or haste(s.m, P, w, 3, s.sc)
        grossos = sorted((q for q in s.g if q[0] > 1), key=lambda q: -q[2][0])[:2]
        for q in s.g:
            n, P, w = q
            if not longe(): haste(s.m, P, w, 4 if w[0] > .24 else 3, s.sc)
            elif n > 1: haste(s.m, [P[0], P[-2] if len(P) > 3 else P[1], P[-1]], [w[0], w[1] * .8, 0], 3, s.sc, dobra=any(q is g for g in grossos))
        so1 = all(c[0] == 1 for c in s.c)
        for i, (n, b, d, w, h, a) in enumerate(s.c):
            if so1 and longe():
                if i % 2: continue
                w, h = w * 1.35, h * 1.35
            elif (n > 1) != longe() and s.pares: continue                  # de perto a ponta dos galhos grossos fica pelada, em garra; de longe só eles levam folha
            e = esc if longe() else 1.; d = un(d); x = un(np.cross(d, V(0, 0, 1) if abs(d[2]) < .9 else V(1, 0, 0))); y = np.cross(d, x); carta(s.folha, b, (x * math.cos(a) + y * math.sin(a)) * w * e, d * h * e); (carta(s.folha, b + d * h * .12, (x * math.sin(a) - y * math.cos(a)) * w * .62, d * h * .82) if dois and not longe() else None)
sulco = lambda k=3, f=.2, ph=0., v=1.3: (lambda u, t: 1 + f * math.sin(2 * PI * (k * u + v * t) + ph))
# ================================================================== MATA: floresta de caça, troncos grossos e tortos
@peca_('arv_mata1', 'mata', True)
def _():
    """saca-rolha: o tronco dá uma volta inteira antes de abrir"""
    A = Arv(301, 'cou_casca', 'galho'); r = .50; P = A.tronco(A.eixo(5.4, r, 4, .50, (.12, .05), .6), [r * 1.9, r * 1.2, r * 1.05, r * .74, r * .72, r * .46], 6, sulco(3, .2), .35)
    for a, z, L in ((.5, -1, 3.9), (2.7, -1, 4.3), (4.5, -2, 3.7)): A.ramo(P[z], pol(a, 1, .55), L, r * .44)
    A.raizes(4, r, longas=False); A.poe(); A.cipos(2); col(0, 0, r * 1.15 + .3)
@peca_('arv_mata2', 'mata', True)
def _():
    """forquilha: dois troncos que brigaram desde cedo, um muito mais alto"""
    A = Arv(212, 'cou_casca', 'galho'); r = .60
    P = A.tronco([(0, 0, -.42), (0, 0, .5), (.1, 0, 1.6), (-.6, .15, 3.4), (-.45, -.35, 5.4), (-1.6, -.1, 7.2), (-1.4, .3, 8.8)], [r * 1.9, r * 1.2, r * 1.1, r * .74, r * .60, r * .44, r * .26], 6, sulco(2, .16, 1.), .12, 4, [2, 4, 6]); Q = A.tronco([(.05, 0, 1.0), (.75, -.05, 2.5), (1.7, .1, 3.5), (2.0, .5, 4.8), (3.1, .4, 5.8)], [r * .9, r * .72, r * .54, r * .42, r * .26], 5, None, 0, 3, [2, 4])
    for p, a, up, L in ((P[-1], 1.2, .9, 3.7), (P[-1], 3.6, .4, 3.6), (P[4], .4, .5, 3.0), (Q[-1], .2, .5, 3.2), (Q[3], 4.6, .4, 2.7)): A.ramo(p, pol(a, 1, up), L, r * .26, filhos=(1,))
    A.raizes(3, r, (2.8, 4.2), ph=.7); A.poe(); A.cipos(2); col(0, 0, r * 1.2 + .3)
@peca_('arv_mata3', 'mata', True)
def _():
    """corcunda: sobe, desiste e desce; os galhos brotam das costas"""
    A = Arv(93, 'cou_casca', 'galho'); r = .52; P = A.tronco([(0, 0, -.42), (0, 0, .5), (-.75, .15, 2.2), (-.55, -.2, 4.0), (.9, 0, 5.4), (2.7, .25, 5.6), (3.8, .1, 4.5), (4.3, -.2, 3.0)], [r * 1.9, r * 1.2, r * 1.0, r * .92, r * .8, r * .58, r * .36, 0], 6, sulco(2, .18, 2.), .3, 4, [2, 4, 6])
    for i, a, up, L in ((4, 2.6, 1.1, 3.1), (5, 1.2, 1.5, 2.9), (5, 5.0, .9, 2.7), (3, 3.5, .5, 2.6), (6, .3, .2, 1.7)): A.ramo(P[i], pol(a, 1, up), L, r * .3, filhos=(1,), sobe=(.0, .6))
    A.raizes(4, r, (3., 5.), ph=2.2); A.poe(); [pende(P[i] + V(x, 0, .1), L, w, a) for i, x, L, w, a in ((4, .3, 2.6, 1.7, .3), (5, .1, 3.3, 1.9, 1.), (5, .8, 1.9, 1.3, 2.))[:1 if longe() else 3]]; col(0, 0, r * 1.15 + .3)
@peca_('arv_mata4', 'mata', True)
def _():
    """oca: tronco enorme, aberto na frente, topo arrancado e três braços"""
    A = Arv(64, 'cou_casca', 'galho', .42); r = .95; boca = lambda u, t: (1 + .13 * math.sin(2 * PI * 3 * u + 1)) * (.42 if u == 0 and .15 < t < .75 else 1.06 if u in (1 / 9, 8 / 9) else 1.); A.tronco([(0, 0, -.42), (0, 0, .35), (.08, .05, 1.5), (-.12, .1, 2.9), (-.05, .05, 4.1), (-.05, .1, 3.4)], [r * 1.65, r * 1.22, r, r * .92, r * 1.0, 0], 9, boca, .06, 5, [2, 4, 5])
    for a, z, up, L, k in ((.4, 3.7, .75, 4.6, .42), (2.5, 3.5, .95, 4.4, .40), (4.3, 3.3, .5, 3.9, .36)): A.ramo(pol(a, .55, z), pol(a, 1, up), L, k, filhos=(1, 2), mole=.5)
    A.raizes(5, r * .8, (2.6, 3.8), ph=.62); A.poe(); [haste('cou_casca', [pol(a, .72, 3.9), pol(a, .86, h)], [.3, 0], 3, .5) for a, h in ((5.6, 5.2), (1.5, 4.7), (3.4, 4.9))] if not longe() else None; A.cipos(2); col(0, 0, r * 1.1 + .3)
@peca_('arv_mata5', 'mata', True)
def _():
    """vara de gigante: treze metros em S, tocos de galho no caminho e a copa só no fim"""
    A = Arv(77, 'cou_casca', 'galho'); r = .46; P = A.tronco([(0, 0, -.42), (0, 0, .6), (.55, .2, 2.7), (.25, .7, 5.0), (-.75, .3, 7.0), (-.55, -.4, 9.0), (.2, -.2, 10.4)], [r * 2., r * 1.2, r * .95, r * .84, r * .72, r * .5, r * .3], 6, sulco(3, .16, .5), .5, 4, [2, 4, 6])
    for i, a, up, L in ((6, .4, .5, 3.1), (6, 2.6, .8, 2.9), (5, 4.4, .25, 3.3), (4, 3.2, .3, 2.6)): A.ramo(P[i], pol(a, 1, up), L, r * .34, filhos=(1,))
    A.raizes(4, r, (3.4, 5.2), 1.9, ph=1.1); A.poe()
    if not longe(): [haste('cou_casca', [P[i], P[i] + pol(a, L, up)], [.13, 0], 3, .5) for i, a, L, up in ((2, 2.9, 1.0, .5), (3, .3, 1.3, .2), (3, 4.6, .8, .7))]
    A.cipos(1); col(0, 0, r * 1.15 + .3)
@peca_('moita1', 'mata')
def _(): [tufo('espinho', x, y, w, h, n, a) for x, y, w, h, n, a in ((0, 0, 2.4, 1.6, 3, .3), (.75, .45, 1.5, 1.0, 2, 1.), (-.7, -.5, 1.6, 1.15, 2, .1))]
@peca_('moita2', 'mata')
def _(): [cruz_('galho', (x, y, -.2), (dx, dy, 1), w, h, a, 2, (.22, .95)) for x, y, dx, dy, w, h, a in ((0, .1, .15, 0, 2.3, 2.0, .4), (.5, -.2, .7, -.2, 1.9, 1.6, 1.), (-.45, -.1, -.75, .1, 1.9, 1.7, 0), (0, -.35, .1, -.8, 1.7, 1.35, .7))]
@peca_('moita3', 'mata')
def _(): tufo('espinho', .1, .15, 2.0, 1.25, 2, .7); [tufo('samambaia', x, y, w, h, 2, a) for x, y, w, h, a in ((-.65, -.2, 1.5, .85, .2), (.7, -.35, 1.3, .75, 1.1))]; cruz_('galho', (-.1, .1, -.15), (-.3, .1, 1), 1.5, 1.9, .3, 2, (.25, 1))
@peca_('samambaia1', 'mata')
def _(): tufo('samambaia', 0, 0, 1.7, 1.0, 3, .2, .2)
@peca_('samambaia2', 'mata')
def _(): [tufo('samambaia', x, y, w, h, 2, a, .22) for x, y, w, h, a in ((.3, .1, 1.35, .85, .5), (-.45, .3, 1.1, .62, 1.3), (-.1, -.5, 1.2, .7, 0))]
def musgo_(m, c, s): longe() or casco(m, random.Random(7), c, s, 9, .5, caixa=1., ang=60)
@peca_('tronco1', 'mata')
def _():
    """caído há anos: meio enterrado, partido na ponta, um galho em pé"""
    P = [(-2.7, .15, .10), (-2.3, .1, .26), (-.6, -.1, .30), (1.2, .1, .26), (2.5, .0, .20)]; haste('cou_casca', P, [.50, .47, .43, .37, .33], 7, .5, sulco(2, .13), tampa=False); lascas('cou_casca', P[-1], .33, 5, .8, d=(1, 0, .1)); haste('z_breu', [(-2.72, .15, .10), (-2.45, .12, .2)], [.38, 0], 6, 1.)
    haste('cou_casca', [(-.2, 0, .5), (.15, .25, 1.2), (.0, .5, 1.9)], [.16, .11, 0], 3, .5); haste('cou_casca', [(1.1, -.1, .4), (1.6, -.75, .7), (2.1, -1.0, .5)], [.12, .08, 0], 3, .5); tufo('samambaia', -1.3, .55, 1.2, .7, 2); tufo('samambaia', .9, -.6, .9, .5, 1); seg((-2.6, .1), (2.4, 0), .74)
@peca_('tronco2', 'mata', True)
def _():
    """arrancado com raiz e tudo: o prato de terra ficou em pé"""
    haste('cou_casca', [(-1.7, 0, .75), (-.6, .05, .62), (1.0, -.1, .42), (2.9, .1, .12)], [.46, .40, .34, .22], 3 if longe() else 6, .5, sulco(2, .13, 1)); casco('mun_lama', random.Random(4), (-1.95, 0, .62), (.34, 1.15, 1.2), 12, .5, (0, 12, 0), 1.)
    for i in range(0, 7, 3 if longe() else 1): a = i * .9 + .2; o = V(-2.05, math.cos(a) * .8, .65 + math.sin(a) * .8); haste('cou_casca', [o, o + V(-.35, math.cos(a) * .5, math.sin(a) * .45), o + V(-.2 - R.random() * .5, math.cos(a + .4) * 1.0, math.sin(a + .4) * .9)], [.13, .07, 0], 3, .5)
    cruz_('galho', (2.4, 0, .1), (1, .15, .35), 2.1, 2.3, .5, 1 if longe() else 2); longe() or haste('cou_casca', [(.9, .1, .5), (1.2, .7, 1.2), (1.1, 1.0, 1.6)], [.12, .08, 0], 3, .5); seg((-1.9, 0), (2.6, 0), .72); col(-2., 0, 1.15)
@peca_('toco1', 'mata')
def _():
    """toco de machado, com a farpa que sobrou da queda"""
    r = .52; haste('cou_casca', [(0, 0, -.42), (0, 0, .2), (.02, 0, .82)], [r * 1.6, r * 1.1, r], 8, .5, sulco(3, .1), pe=True); add('mun_cerne', [(math.sin(a) * r * .97 + .02, -math.cos(a) * r * .97, .82 + (.14 if math.sin(a) > .3 else 0.)) for a in np.arange(8) * PI / 4] + [(.02, 0, .80)], [[i, (i + 1) % 8, 8] for i in range(8)], [[(.5 + math.sin(b) * .45, .5 + math.cos(b) * .45), (.5 + math.sin(c) * .45, .5 + math.cos(c) * .45), (.5, .5)] for b, c in ((i * PI / 4, (i + 1) * PI / 4) for i in range(8))], 40); lascas('mun_cerne', (.36, .1, .86), .22, 3, .5, 1.)
    A = Arv(9, 'cou_casca', None); A.raizes(5, r, (2.6, 4.), 1.2); A.poe(); tufo('samambaia', -.7, -.5, .8, .5, 1); col(0, 0, .85)
@peca_('toco2', 'mata')
def _():
    """toco podre, oco, com orelha-de-pau"""
    r = .60; haste('cou_casca', [(0, 0, -.42), (0, 0, .25), (-.05, 0, .9), (-.12, .05, 1.35), (-.08, .05, .35)], [r * 1.5, r * 1.05, r * .92, r * .8, 0], 8, .5, lambda u, t: (1 + .14 * math.sin(2 * PI * 3 * u)) * (.6 if .4 < u < .6 and t > .4 else 1), pe=True); lascas('cou_casca', (-.1, .05, 1.2), r * .95, 6, .6)
    for z, a, s in ((.45, -1.9, .30), (.72, -1.3, .24), (.95, -2.2, .2)): c = pol(a, r * .85, z); add('mun_lama', [c + pol(a + b, s if b is not None else 0, h) for b, h in ((-1.2, 0), (-.4, .03), (.4, .03), (1.2, 0))] + [c + V(0, 0, .10), c - V(0, 0, .07)], [[0, 1, 4], [1, 2, 4], [2, 3, 4], [1, 0, 5], [2, 1, 5], [3, 2, 5]], [[(0, 0), (.3, 0), (.15, .3)]] * 6, 40)
    A = Arv(19, 'cou_casca', None); A.raizes(4, r, (2.4, 3.6), 1.); A.poe(); col(0, 0, .92)
# ================================================================== CAMPO: talha podre, árvore sozinha
@peca_('arv_campo1', 'campo', True)
def _():
    """rachada pelo raio: metade caiu, metade teima"""
    A = Arv(51, 'casca', 'graveto', .7); r = .44; F = V(0, 0, 2.2); A.tronco([(0, 0, -.42), (0, 0, .4), (.1, 0, 1.4), F], [r * 1.9, r * 1.15, r, r * 1.05], 7, sulco(3, .14), .1, 4, [3])
    P = A.tronco([F - V(.15, 0, .5), (-.75, .1, 3.4), (-.55, -.25, 4.6), (-1.35, -.1, 5.5)], [r * .72, r * .55, r * .42, r * .24], 5, None, 0, 3); A.ramo(P[-1], (-.5, .2, .8), 2.0, .10, filhos=(1,)); A.ramo(P[2], (.6, -.5, .7), 2.2, .11, filhos=(1, 2)); A.ramo(P[1], (-1, .5, .25), 2.0, .12, filhos=(1,)); A.ramo(P[-1], (.4, .8, .5), 1.7, .09, filhos=(1,))
    A.raizes(4, r, (2.4, 3.8)); A.poe(); haste('casca', [F + V(.1, 0, -.6), F + V(.42, .05, .7), F + V(.75, -.05, 1.5)], [r * .75, r * .42, 0], 4, .7); longe() or lascas('casca', F + V(.1, 0, -.1), r, 4, .7, .7); col(0, 0, r * 1.15 + .3)
@peca_('arv_campo2', 'campo', True)
def _():
    """braço de forca: um galho comprido demais, com um resto de corda"""
    A = Arv(58, 'casca', 'graveto', .7); r = .5; P = A.tronco([(0, 0, -.42), (0, 0, .5), (-.35, .1, 1.9), (-.15, -.1, 3.2), (-.6, .1, 4.4)], [r * 1.9, r * 1.15, r * .95, r * .85, r * .5], 7, sulco(3, .16, 1.), .3, 4, [2, 4]); Q = A.tronco([P[3] - V(0, 0, .3), (1.0, -.05, 3.75), (2.3, .1, 3.7), (3.6, 0, 4.2)], [r * .55, r * .46, r * .34, r * .2], 5, None, 0, 3)
    for p, d, L in ((P[-1], (-.6, .3, .9), 2.3), (P[-1], (.4, -.5, .9), 2.2), (Q[-1], (.6, .2, .6), 1.8), (Q[1], (.1, .5, .8), 1.7), (P[2], (-1, -.2, .5), 1.9)): A.ramo(p, d, L, r * .22, filhos=(1,))
    A.raizes(3, r, (2.6, 4.2), ph=.5); A.poe(); corda_([(2.3, .1, 3.7), (2.28, .1, 2.0)], .025); longe() or haste('cou_corda', [(2.28, .1, 2.02), (2.15, .1, 1.80), (2.40, .1, 1.76), (2.28, .1, 2.02)], [.022] * 4, 3, 1.5); col(0, 0, r * 1.15 + .3)
@peca_('arv_campo3', 'campo', True)
def _():
    """mão que sai da terra: cinco dedos, um quebrado"""
    A = Arv(35, 'casca', 'graveto', .7); r = .6; A.tronco([(0, 0, -.42), (0, 0, .4), (.15, 0, 1.3), (0, .05, 2.0), (0, .05, 2.3)], [r * 1.5, r * 1.05, r * .8, r * 1.0, 0], 8, sulco(2, .12, .5), .15, 4, [2, 3, 4])
    for i, (a, L, t) in enumerate(((3.05, 2.5, .8), (2.2, 3.4, 1.35), (1.3, 3.9, 1.7), (.5, 3.3, 1.35), (-.5, 1.3, .7))):
        o = pol(a, r * .62, 1.85); d = un(V(math.cos(a), math.sin(a) * .7, t)); k = o + d * L * .5; f = k + un(V(-math.cos(a) * .25, -.35, 1)) * L * .5; A.g.append((2, [o, k, f], [r * .36, r * .26, 0 if i < 4 else .12])); i < 4 and A.ramo(k + (f - k) * .35, d + V(0, .2, .1), L * .42, .07, 1); i in (1, 2, 3) and A.ramo(k + (f - k) * .7, V(-d[0], -.4, .8), L * .3, .05, 1, fol=1.2)
    A.raizes(5, r, (2.2, 3.4), 1.3); A.poe(1.2); col(0, 0, r * 1.05 + .3)
def leira(qual, n, r, w, h, vento=(0, 0), pende=.14, seed=0, ao=(.3, 1.)):
    """moita densa: cartões espalhados numa roda, nenhum paralelo ao vizinho"""
    if longe(): n, w = max(2, n // 3), w * 1.5
    for i in range(n): a = i * 2.4 + seed; d = r * math.sqrt((i + .3) / n); tufo(qual, math.cos(a) * d, math.sin(a) * d, w * R.uniform(.85, 1.15), h * R.uniform(.82, 1.12), 1, i * 1.17 + seed * .6 + R.uniform(-.2, .2), pende, -.12, vento, ao)
@peca_('trigo1', 'campo')
def _(): leira('trigo', 10, .85, 1.25, 1.25)
@peca_('trigo2', 'campo')
def _(): leira('trigo', 9, .85, 1.25, 1.12, (.45, .15), .1, 1)
@peca_('trigo3', 'campo')
def _(): leira('trigo', 5, .8, 1.15, 1.3, (-.1, .1), .3, 2); leira('capim', 5, .9, 1.0, .55, (0, 0), .3, 4)
@peca_('capim1', 'campo')
def _(): tufo('capim', 0, 0, 1.0, .75, 2)
@peca_('capim2', 'campo')
def _(): leira('capim', 5, .4, 1.1, 1.15, (.12, .05), .16)
@peca_('capim3', 'campo')
def _(): leira('capim', 6, .8, 1.15, .6, (.2, -.1), .25, 3)
@peca_('cardo1', 'campo')
def _(): tufo('cardo', 0, 0, 1.15, 1.35, 3, .2, .08)
@peca_('cardo2', 'campo')
def _(): [tufo('cardo', x, y, w, h, 2, a, .12) for x, y, w, h, a in ((0, .2, 1.1, 1.5, .4), (.7, -.3, .85, .95, 1.), (-.65, -.15, .9, 1.1, 0))]; tufo('capim', .1, -.2, 1.2, .5, 2)
# ================================================================== SERRA: pinho dobrado pelo vento e pedra nua (o vento sopra para +x)
def pinho(seed, pts, rs, galhos, r, tocos=()):
    """galhos: (altura no tronco 0-1, ângulo, comprimento). Quase tudo cresce a favor do vento"""
    A = Arv(seed, 'casca', None, .7); P = A.tronco(pts, rs, 6, sulco(3, .12, seed), .3, 4, [2, len(pts) - 2, len(pts) - 1]); A.raizes(4, r, (2.6, 4.4), 1.4, longas=False); A.poe(); at = lambda t: (lambda x: P[int(x)] + (P[min(int(x) + 1, len(P) - 1)] - P[int(x)]) * (x % 1))(1 + t * (len(P) - 2.001))
    for i, (t, a, L) in enumerate(galhos):
        if longe() and i % 2: continue
        o = at(t); d = un(pol(a, 1, .10 + .25 * t)); e = 1.25 if longe() else 1.; m_ = o + d * L * .5; f = m_ + un(d + V(.35, 0, .22)) * L * .5; longe() or haste('casca', [o, m_, f], [.085 * (1.3 - t * .7), .05, 0], 3, .7); l = un(np.cross(d, V(0, 0, 1))); b = o + d * L * .22; s = f - b; longe() or carta('pinho', b, (l + V(0, 0, .3 * (-1) ** i)) * L * .62 * e, s * 1.2 * e, (.4, 1)); carta('pinho', b + s * .15 - V(0, 0, .06), (V(0, 0, 1) + l * (.7 * (-1) ** i if longe() else .3)) * L * .42 * e, s * 1.0 * e, (.35, .9))
    if not longe(): [haste('casca', [at(t), at(t) + pol(a, L, .1)], [.07, 0], 3, .7) for t, a, L in tocos]
    col(0, 0, r * 1.15 + .3)
@peca_('pinho1', 'serra', True)
def _(): pinho(5, [(0, 0, -.42), (0, 0, .4), (-.15, .1, 2.2), (.25, 0, 4.0), (1.1, -.1, 5.6), (2.5, 0, 6.9), (3.3, .05, 7.2)], [.62, .38, .30, .25, .18, .09, 0], [(.30, .7, 2.3), (.40, -.8, 2.7), (.53, .35, 3.0), (.64, -.5, 2.5), (.76, .8, 2.2), (.85, -.6, 1.7), (.93, .1, 1.5)], .34, ((.25, 3.0, .7), (.4, 2.6, .9), (.55, 3.5, .7)))
@peca_('pinho2', 'serra', True)
def _(): pinho(16, [(0, 0, -.42), (0, 0, .35), (.5, .1, 1.5), (1.6, .1, 2.3), (3.0, -.1, 2.8), (4.2, 0, 3.7), (4.7, 0, 4.3)], [.70, .44, .36, .30, .22, .12, 0], [(.30, 1.3, 1.6), (.42, -1.1, 2.1), (.56, .9, 2.5), (.70, -.6, 2.4), (.84, .5, 2.0), (.93, -.3, 1.6)], .4, ((.3, 1.9, .7), (.55, 1.6, .8), (.5, -1.7, .6)))
@peca_('pinho3', 'serra', True)
def _(): pinho(27, [(0, 0, -.42), (0, 0, .5), (.1, -.1, 2.6), (.0, .1, 4.8), (.45, 0, 6.8), (1.0, .1, 8.4), (1.9, 0, 9.4)], [.66, .40, .33, .27, .2, .1, 0], [(.34, .3, 2.3), (.45, -.9, 2.6), (.56, .9, 2.5), (.66, -.3, 2.6), (.77, .5, 2.2), (.87, -.6, 1.8), (.95, .1, 1.4)], .36, ((.2, 2.8, .6), (.32, .4, .8), (.42, 3.4, 1.1), (.5, 1.6, .6)))
@peca_('rocha1', 'serra', True)
def _(): q = random.Random(3); casco('mun_rocha', q, (0, 0, .75), (1.6, 1.25, 1.55), 20, .30, (6, -9, 20), .72); casco('mun_rocha', q, (1.75, -.5, .25), (.95, .8, .85), 13, .36, (0, 14, 50)); longe() or casco('mun_rocha', q, (-1.5, -.8, .05), (.6, .5, .5), 9, .4); col(0, 0, 1.75); col(1.75, .5 * -1, 1.1)
@peca_('rocha2', 'serra', True)
def _():
    """lajes deitadas uma na outra, como livro caído"""
    q = random.Random(8)
    for x, z, h, w, t in ((-1.3, .5, 1.9, .55, 24), (-.35, .8, 2.5, .6, 28), (.75, .55, 2.1, .5, 33), (1.7, .2, 1.4, .5, 40)): casco('mun_rocha', q, (x, q.uniform(-.2, .2), z), (w, 1.5 * q.uniform(.75, 1.1), h), 13, .34, (0, t, q.uniform(-8, 8)), .6)
    seg((-1.3, 0), (2.0, 0), 1.45)
@peca_('rocha3', 'serra', True)
def _():
    """pedra equilibrada: ninguém pôs ali, ninguém passa embaixo"""
    q = random.Random(15); casco('mun_rocha', q, (-.1, 0, .55), (1.35, 1.2, 1.3), 16, .34, (0, 0, 30), .7, topo=.7); casco('mun_rocha', q, (.35, .05, 2.12), (1.75, 1.25, 1.05), 18, .32, (5, 12, 10), .75); longe() or casco('mun_rocha', q, (-1.35, -.9, .1), (.55, .7, .5), 9, .4); col(0, 0, 1.7)
@peca_('rocha4', 'serra', True)
def _():
    """degrau de laje: larga e baixa, com um dente"""
    q = random.Random(23); casco('mun_rocha', q, (-.4, .1, .25), (2.4, 1.6, .85), 18, .32, (4, 5, 8), .6, topo=.75); casco('mun_rocha', q, (.9, .6, .75), (1.35, .95, 1.15), 14, .34, (-5, -8, -20), .65); casco('mun_rocha', q, (1.9, .3, .9), (.5, .6, 1.5), 10, .36, (0, 16, 0), .8); seg((-1.5, .1), (1.6, .3), 1.75)
@peca_('agulha1', 'serra', True)
def _():
    """dedo de pedra apontando para o vento"""
    q = random.Random(31); [casco('mun_rocha', q, c, s, n, .28, g, .8, afina=k) for c, s, n, g, k in (((0, 0, 1.2), (1.45, 1.2, 2.2), 16, (0, 3, 0), .3), ((.10, .1, 3.7), (1.1, .95, 2.5), 15, (0, 6, 40), .4), ((.72, .05, 6.3), (.80, .62, 2.3), 14, (3, 16, 10), .75))]; longe() or [casco('mun_rocha', q, c, s, n, .36, g) for c, s, n, g in (((-1.3, -.5, .3), (.65, .55, 1.2), 10, (0, -12, 0)), ((1.4, .3, .2), (.7, .6, .7), 9, (0, 20, 0)))]; col(0, 0, 1.6)
@peca_('agulha2', 'serra', True)
def _():
    """dois chifres e o vão entre eles"""
    q = random.Random(44); [casco('mun_rocha', q, c, s, n, .28, g, .8, afina=k) for c, s, n, g, k in (((-.9, 0, 1.6), (1.15, 1.0, 2.6), 15, (0, -7, 0), .35), ((-1.5, .1, 4.3), (.8, .68, 2.3), 13, (0, -15, 30), .75), ((1.1, .1, 1.1), (1.05, .85, 2.0), 14, (0, 9, 15), .35), ((1.7, .05, 3.0), (.68, .55, 1.8), 11, (0, 20, 0), .75))]; longe() or casco('mun_rocha', q, (.1, -.8, .1), (.8, .6, .7), 10, .36); col(-1., 0, 1.35); col(1.2, 0, 1.25)
def monte_pedra(seed, n, r, s0, s1, m='mun_rocha', pt=7):
    q = random.Random(seed)
    for i in range(n): a = i * 2.4 + q.uniform(-.4, .4); d = r * math.sqrt((i + .2) / n); s = q.uniform(s0, s1) * (1.25 - .5 * i / n); casco(m, q, (math.cos(a) * d, math.sin(a) * d, s * .12), (s * q.uniform(.8, 1.3), s, s * q.uniform(.6, .9)), pt, .7, (q.uniform(-15, 15), q.uniform(-15, 15), q.uniform(0, 360)), .8)
@peca_('cascalho1', 'serra')
def _(): monte_pedra(3, 9, 1.0, .13, .26)
@peca_('cascalho2', 'serra')
def _(): monte_pedra(13, 7, .75, .16, .34); monte_pedra(5, 3, 1.4, .1, .16)
for i_, (s_, n_, g_) in enumerate((((.42, .34, .30), 13, (4, 8, 0)), ((.62, .40, .52), 14, (0, 14, 30)), ((.50, .55, .24), 12, (6, -5, 0)), ((.34, .30, .46), 12, (8, 10, 0)))):
    peca_(f'pedra{i_ + 1}', 'geral')(lambda s=s_, n=n_, g=g_, i=i_: (casco('mun_rocha', random.Random(60 + i), (0, 0, s[2] * .35), s, n, .55, g, .75), casco('mun_rocha', random.Random(80 + i), (s[0] * 1.1, -s[1] * .7, .03), (s[0] * .4, s[1] * .45, s[2] * .4), 7, .7) if i in (0, 1) else None, col(0, 0, max(s[:2]) * .85 + .3) if i == 1 else None))
# ================================================================== SOLAR: o domínio arrumado demais do Duque
def alamo(seed, H, r, fios, esb=1.):
    """álamo morto: coluna fechada, galhos em pé colados ao tronco"""
    A = Arv(seed, 'casca', None, .7); q = A.q; P = A.tronco(A.eixo(H * .9, r, 5, .05, (.01, .01), q.uniform(0, 6)), [r * 1.7, r * 1.1, r, r * .84, r * .64, r * .42, r * .16], 6, sulco(3, .1), .1, 4, [2, 4, 6]); A.raizes(3, r, (2., 2.8), 1.2, q.uniform(0, 6)); A.poe(); at = lambda z: next(a + (b - a) * ((z - a[2]) / (b[2] - a[2])) for a, b in zip(P, P[1:]) if b[2] >= z)
    for i in range(fios):
        if longe() and i % 2: continue
        t = i / (fios - 1); z = H * (.13 + .62 * t); a = i * 2.4 + q.uniform(-.3, .3); L = H * (.30 - .10 * t) * q.uniform(.85, 1.15); o = at(z); d = un(pol(a, .24 * esb, 1)); k = o + pol(a, .28 * esb) + d * L * .3; f = o + pol(a, .30 * esb) + d * L
        longe() or haste('casca', [o, k, f], [r * .30 * (1.2 - t * .6), r * .2, 0], 3, .7); cruz_('graveto', o + pol(a, .16) + d * L * .10, d, L * .46 * esb * (1.5 if longe() else 1), L * 1.02, a, 1 if longe() else 2, (.4, 1))
    carta('graveto', (P[-1][0], P[-1][1], H * .74), (0, H * .10, 0), (0, 0, H * .27), (.5, 1)); longe() or carta('graveto', (P[-1][0], P[-1][1], H * .74), (H * .10, 0, 0), (0, 0, H * .27), (.5, 1)); col(0, 0, r * 1.1 + .3)
@peca_('alamo1', 'solar', True)
def _(): alamo(4, 13.2, .34, 10)
@peca_('alamo2', 'solar', True)
def _(): alamo(11, 11.4, .30, 9, 1.15)
def sebe(seed, buraco=False):
    """bloco de 3 m de cerca viva podada: morreu e continuam aparando. As pontas emendam com a vizinha"""
    q = random.Random(seed); X = (-1.5, -.8, -.05, .75, 1.5); perf = [(-.60, -.35), (-.64, .55), (-.58, 1.52), (-.30, 1.70), (.30, 1.70), (.58, 1.52), (.64, .55), (.60, -.35)] if not longe() else [(-.60, -.35), (-.56, 1.66), (.56, 1.66), (.60, -.35)]; v, f, uv = [], [], []; s_ = [0.]; [s_.append(s_[-1] + math.dist(a, b)) for a, b in zip(perf, perf[1:])]
    for i, x in enumerate(X):
        for j, (y, z) in enumerate(perf): k = 0 if i in (0, 4) else 1; v.append((x, y + k * q.uniform(-.09, .09), z + (k * q.uniform(-.10, .07) if z > 1 else 0) - (.62 if buraco and i == 2 and z > 1 else 0) - (.16 if buraco and i in (1, 3) and z > 1 else 0)))
    n = len(perf); f = [[i * n + j + 1, i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1] for i in range(4) for j in range(n - 1)]; w = lambda i, j: (X[i] / 3 * 2, s_[j] * .62); uv = [[w(i, j + 1), w(i, j), w(i + 1, j), w(i + 1, j + 1)] for i in range(4) for j in range(n - 1)]
    for i in (0, 4): f.append([i * n + j for j in (range(n) if i == 0 else range(n - 1, -1, -1))]); uv.append([(perf[j][0] * .62, perf[j][1] * .62) for j in (range(n) if i == 0 else range(n - 1, -1, -1))])
    add('mun_sebe', v, f, uv, 50)
    for i in range(4):
        if longe() or buraco and i in (1, 2): continue
        x = (X[i] + X[i + 1]) / 2; [carta('sebe', (x, y, 1.38), (.86, q.uniform(-.1, .1), 0), (0, y * .35, .92), (.7, 1)) for y in (-.34, .34)]
    if buraco: [haste('cou_casca', [(x, 0, .2), (x + .05, .05, .9), (x + dx, dy, 1.75)], [.07, .05, 0], 3, .6) for x, dx, dy in ((-.1, -.3, .1), (.05, .35, -.1))]
    seg((-1.5, 0), (1.5, 0), .62 + .32)
@peca_('sebe1', 'solar', True)
def _(): sebe(3)
@peca_('sebe2', 'solar', True)
def _(): sebe(7, True)
# ================================================================== TERRA RASPADA: o que o fogo deixou
@peca_('carvao1', 'cinza', True)
def _():
    """pau de carvão partido no alto, dois tocos de braço"""
    r = .42; A = Arv(3, 'mun_carvao', None, .5); P = A.tronco([(0, 0, -.42), (0, 0, .5), (.12, .05, 2.0), (-.08, 0, 3.6), (.10, -.05, 4.9), (.08, -.05, 4.4)], [r * 1.7, r * 1.15, r, r * .82, r * .66, 0], 7, sulco(3, .16), .2, 4, [2, 4, 5]); A.raizes(4, r, (2.4, 3.6), 1.5); A.poe(); lascas('mun_carvao', P[4], r * .7, 4 if not longe() else 2, 1.0)
    for i, a, L, up in ((3, .4, 1.5, .8), (2, 2.8, 1.0, .5), (3, 4.2, 1.1, 1.2)): d = pol(a, L, up * L); haste('mun_carvao', [P[i], P[i] + d * .6, P[i] + d + pol(a + 1, .2)], [.17, .12, .05], 3 if longe() else 4, .5)
    col(0, 0, r * 1.15 + .3)
@peca_('carvao2', 'cinza', True)
def _():
    """quebrou na metade e a copa ficou pendurada no próprio tronco"""
    r = .40; A = Arv(3, 'mun_carvao', None, .5); P = A.tronco([(0, 0, -.42), (0, 0, .4), (-.10, 0, 1.6), (.05, .05, 2.7), (.05, .05, 2.4)], [r * 1.8, r * 1.15, r * .95, r * .85, 0], 7, sulco(3, .16), .2, 4, [2, 3, 4]); A.raizes(4, r, (2.4, 3.4), 1.4, .8); A.poe(); longe() or lascas('mun_carvao', P[3], r * .8, 4, .9)
    Q = [V(.10, .05, 2.75), V(1.0, .1, 2.25), V(2.2, -.05, 1.15), V(3.3, 0, .02)]; haste('mun_carvao', Q, [r * .75, r * .66, r * .5, r * .3], 4 if longe() else 6, .5); [haste('mun_carvao', [Q[i], Q[i] + V(*d) * .55, Q[i] + V(*d)], [.11, .08, 0], 3, .5) for i, d in ((2, (.3, -.9, .7)), (2, (.7, .8, .5)), (1, (.4, .3, 1.1)), (3, (.5, -.6, .1)))[:2 if longe() else 4]]; col(0, 0, r * 1.15 + .3); seg((1.6, 0), (3.2, 0), .55)
@peca_('carvao3', 'cinza', True)
def _():
    """garra preta: dois troncos finos, pontas em gancho"""
    r = .32; A = Arv(3, 'mun_carvao', None, .5); A.tronco([(0, 0, -.42), (0, 0, .4), (.2, 0, 1.5), (.55, .1, 3.0), (.35, 0, 4.6), (.9, -.1, 5.9), (1.7, -.1, 6.4)], [r * 1.9, r * 1.2, r, r * .7, r * .5, r * .3, 0], 6, sulco(2, .14), .2, 4, [2, 4, 6]); A.tronco([(.1, 0, 1.0), (-.5, -.1, 2.1), (-.45, .1, 3.4), (-1.2, 0, 4.3), (-2.0, .1, 4.4)], [r * .8, r * .62, r * .45, r * .26, 0], 4, None, 0, 3); A.raizes(4, r, (2.8, 4.4), 1.5)
    for p, *q_ in (((.35, 0, 4.4), (-.4, .5, 5.2), (-.9, .5, 5.9)), ((.5, .1, 3.0), (1.2, -.4, 3.4), (1.9, -.5, 3.2)), ((-.45, .1, 3.3), (.0, .7, 3.9), (-.1, 1.1, 4.6))): A.g.append((2, [V(*p)] + [V(*x) for x in q_], [.11, .07, 0]))
    A.poe(); col(0, 0, r * 1.2 + .3)
@peca_('brasa1', 'cinza')
def _():
    """toco que ainda arde por dentro"""
    r = .46; haste('mun_carvao', [(0, 0, -.42), (0, 0, .15), (.03, 0, .72), (.03, 0, .30)], [r * 1.6, r * 1.15, r * .95, 0], 8, .6, sulco(3, .12), pe=True); lascas('mun_carvao', (.03, 0, .7), r, 5, .55); haste('z_brasa', [(.03, 0, .52), (.03, 0, .56)], [r * .7, 0], 7, .8)
    for a, z0, z1, w in ((-1.9, .12, .52, .035), (-1.0, .05, .40, .03), (.6, .1, .5, .035), (2.6, .08, .45, .03)): c = lambda z, k, r2: pol(a + k, r2, z); q = r * 1.17; add('z_brasa', [c(z0, 0, q * 1.12), c((z0 + z1) / 2, w * 3, q * 1.0), c(z1, .05, q * .93), c((z0 + z1) / 2, -w * 2, q * 1.0)], [[0, 1, 2, 3]], [[(0, 0), (.1, .15), (0, .3), (-.1, .15)]], 30)
    A = Arv(5, 'mun_carvao', None, .6); A.raizes(4, r, (2.2, 3.2), 1.); A.poe(); luz(.03, 0, .75, (1., .30, .08), 5.5, .75, 'brasa', 0); col(0, 0, .82)
def monte(m, r, h, n=9, seed=0, sc=.5, z=0.):
    """montinho de cinza, terra ou palha, de contorno torto"""
    q = random.Random(seed); an = ((1., -.22), (.72, h * .45), (.34, h * .88)); k = [[q.uniform(.78, 1.18) for _ in range(n)] for _ in an]; v = [(math.sin(2 * PI * j / n) * r * a * k[i][j], -math.cos(2 * PI * j / n) * r * a * k[i][j], z + b * (k[i][(j + 2) % n] if i else 1)) for i, (a, b) in enumerate(an) for j in range(n)] + [(r * .06, 0, z + h)]
    f = [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(2) for j in range(n)] + [[2 * n + j, 2 * n + (j + 1) % n, 3 * n] for j in range(n)]; add(m, v, f, [[(v[i][0] * sc, v[i][1] * sc) for i in q_] for q_ in f], 28)
@peca_('cinza1', 'cinza')
def _():
    monte('mun_cinza', 1.5, .55, 9, 3); [haste('mun_carvao', [a, b], [r, r * .8], 4, .6, tampa=True, ang=40) for a, b, r in (((-1.2, -.3, .05), (.6, .5, .95), .10), ((-.3, -.9, .0), (.3, .9, .70), .08), ((.2, .1, .2), (1.3, -.6, .30), .09))]; haste('mun_carvao', [(.5, .2, .1), (.7, .3, 1.25)], [.06, 0], 3, .6); col(0, 0, 1.1)
@peca_('cinza2', 'cinza')
def _(): monte('mun_cinza', 1.1, .32, 8, 8); monte('mun_cinza', .7, .26, 7, 9, z=0); [haste('mun_carvao', [a, b], [.07, .05], 4, .6, tampa=True, ang=40) for a, b in (((-.9, .3, .08), (.4, -.2, .34)), ((.1, .8, .02), (.5, -.7, .3)))]; [casco('mun_carvao', random.Random(i), pol(i * 2.2, 1.0, .05), (.16, .13, .12), 7, .8) for i in range(3)]
# ================================================================== ENCHENTE: afogadas brancas, junco, entulho. A linha d'água fica marcada no tronco
def mare(z0=.75, k=.5):
    """escurece até a linha da cheia: vira sombra pintada nos vértices"""
    for m in ('mun_branco',):
        if m in G: G[m]['mare'] = (z0, k)
@peca_('afogada1', 'alagado', True)
def _():
    """galhada: abre em dois chifres iguais"""
    A = Arv(12, 'mun_branco', 'branco', .7); r = .40; F = V(.05, 0, 1.9); A.tronco([(0, 0, -.42), (0, 0, .4), (.1, 0, 1.2), F, F + V(0, 0, .3)], [r * 1.9, r * 1.15, r * .95, r * 1.0, 0], 7, sulco(3, .12), .15, 4, [2, 3, 4])
    for s in (-1, 1):
        P = A.tronco([F - V(-s * .12, 0, .4), (s * 1.0, .1 * s, 2.7), (s * 1.75, -.1, 3.9), (s * 1.5, .1 * s, 5.2), (s * .85, 0, 6.2 + .5 * s)], [r * .66, r * .52, r * .42, r * .30, 0], 5, None, 0, 3)
        for i, d, L in ((1, (s * 1., -.4, .35), 1.6), (2, (s * .9, .5, .6), 1.8), (3, (s * .8, -.3, .8), 1.5), (2, (-s * .5, -.6, .9), 1.4)): A.ramo(P[i], d, L, r * .22, 1, .35, fol=1.15)
    A.raizes(5, r, (2.8, 4.4), 1.9); A.poe(); mare(); col(0, 0, r * 1.15 + .3)
@peca_('afogada2', 'alagado', True)
def _():
    """quase deitada: a raiz já saiu do barro"""
    A = Arv(29, 'mun_branco', 'branco', .7); r = .42; P = A.tronco([(-.5, 0, -.42), (-.25, 0, .5), (.7, .1, 1.7), (2.0, -.1, 2.6), (3.1, .1, 3.9), (4.3, 0, 4.6)], [r * 1.6, r * 1.15, r * .92, r * .74, r * .5, r * .24], 6, sulco(3, .13), .25, 4, [2, 4, 5])
    for i, d, L in ((5, (.8, .3, .5), 1.9), (5, (.5, -.8, .7), 1.7), (4, (-.1, .7, 1), 2.1), (3, (.1, -.8, .9), 2.0), (3, (-.3, .3, 1), 2.2), (2, (-.2, .5, 1.), 1.5)): A.ramo(P[i], d, L, r * .24, 1, .4, fol=1.15)
    A.rz += [([pol(a, .2) + V(-.35, 0, .55), pol(a, 1.0) + V(-.5, 0, h), pol(a + .3, 1.8) + V(-.5, 0, h - .35)], [.17, .11, 0]) for a, h in ((2.4, 1.0), (3.2, 1.35), (4.0, .8), (1.7, .5), (4.7, .35))]; A.poe(); mare(); col(-.3, 0, r * 1.2 + .3); seg((0, 0), (1.3, .1), .6)
@peca_('afogada3', 'alagado', True)
def _():
    """mastro: partida no topo, um braço só, dobrado em cotovelo"""
    A = Arv(41, 'mun_branco', 'branco', .7); r = .44; P = A.tronco([(0, 0, -.42), (0, 0, .5), (-.2, .1, 2.3), (.1, -.1, 4.4), (-.1, .05, 6.3), (-.1, .05, 5.7)], [r * 1.9, r * 1.12, r * .92, r * .8, r * .58, 0], 7, sulco(3, .14), .3, 4, [2, 4, 5]); Q = A.tronco([P[3] - V(0, 0, .3), (1.3, .1, 4.7), (2.3, -.2, 4.2), (2.7, 0, 5.4), (2.3, .1, 6.6)], [r * .55, r * .46, r * .38, r * .28, 0], 5, None, 0, 3)
    for p, d, L in ((Q[3], (.8, .3, .7), 1.6), (Q[2], (.7, -.6, -.1), 1.5), (Q[3], (-.6, -.5, .7), 1.4), (P[2], (-.9, .2, .4), 1.5)): A.ramo(p, d, L, r * .2, 1, .4, fol=1.15)
    A.raizes(4, r, (3., 4.8), 2.0, 1.); A.poe(); longe() or lascas('mun_branco', P[4], r * .62, 4, 1.1, .7); mare(); col(0, 0, r * 1.15 + .3)
@peca_('junco1', 'alagado', True)
def _(): leira('junco', 6, .45, 1.45, 2.3, (.05, .0), .07)
@peca_('junco2', 'alagado')
def _(): leira('junco', 9, .9, 1.4, 1.7, (.1, .05), .12, 1)
@peca_('junco3', 'alagado')
def _(): leira('junco', 5, .6, 1.35, 1.78, (.5, .2), .1, 2); leira('capim', 4, .8, 1.1, .75, (.3, .1), .2, 5)
@peca_('entulho1', 'alagado')
def _():
    """o que a cheia largou: tábuas, meia porta, um barril"""
    P = Loc(.1, .1, 12, .1); P.bx('z_tabua', (0, 0, -.05), (1.0, .09, 1.7), 0, (-62, 8)); [tabua('z_tabua', a, b, w) for a, b, w in (((-1.5, -.4, .05), (.4, .3, .55), .2), ((-.8, .9, .0), (.5, -.9, .42), .16), ((.2, -1.0, .1), (1.6, .1, .3), .22), ((-1.2, .5, .45), (.9, .5, .15), .18))]; B = Loc(1.15, .55, 35, .22); haste('z_tabua', [B.p(-.45, 0, -.05), B.p(-.15, 0, 0), B.p(.2, 0, .02), B.p(.5, 0, .06)], [.27, .34, .34, .28], 7, .8, tampa=True); haste('mun_branco', [(-1.5, .2, .05), (-.2, -.2, .7), (1.0, -.5, .5), (1.7, -.4, .9)], [.13, .10, .07, 0], 4, .7); tufo('capim', -1., -.7, 1.0, .5, 1); seg((-1., 0), (1.1, .1), .95)
@peca_('entulho2', 'alagado')
def _():
    """galhos presos uns nos outros, com um pano que era de alguém"""
    q = random.Random(4)
    for i in range(7): a = q.uniform(-.5, .5) + (i % 2) * PI; d = pol(a, q.uniform(1.0, 1.7)); y = V(0, q.uniform(-.6, .6), 0); haste('mun_branco' if i % 3 else 'cou_casca', [y - d + V(0, 0, q.uniform(-.1, .2)), y + V(0, 0, q.uniform(.2, .6)), y + d + V(0, 0, q.uniform(.0, .8))], [.05, .11, 0], 3, .7)
    folha('z_pardo', [[(-.5, -.5, .12), (.0, -.62, .05), (.5, -.5, .10)], [(-.4, -.05, .55), (.05, -.1, .62), (.5, 0, .5)], [(-.5, .5, .2), (.0, .55, .28), (.45, .6, .1)]], .8); cruz_('pelado', (.6, .3, .2), (.6, .2, .6), 1.4, 1.4, 0, 2); col(0, 0, .95)
# ================================================================== BREJO: mangue de perna alta, musgo pendurado
def mangue(seed, r, zc, pernas, alc, eixo_, ramos, cip, ph=0.):
    """tronco suspenso em raízes de aranha. zc: altura onde as pernas nascem"""
    A = Arv(seed, 'cou_casca', 'galho', .5); q = A.q; P = A.tronco([(0, 0, zc - .55), (0, 0, zc)] + eixo_, [r * .45, r * 1.15] + [r * k for k in np.linspace(1., .42, len(eixo_))], 6, sulco(2, .18), .3, 4, [1, 2, len(eixo_) + 1])
    for i, d, L in ramos: A.ramo(P[i], d, L, r * .42, filhos=(1,), sobe=(-.25, .35))
    A.poe()
    for i in range(pernas):
        if longe() and i % 2: continue
        a = ph + i * 2 * PI / pernas + q.uniform(-.25, .25); R2 = alc * q.uniform(.8, 1.2); z = zc + q.uniform(-.25, .35); g_ = q.uniform(.7, 1.35); j_ = q.uniform(.42, .68); pts = [pol(a, r * .5, z), pol(a + q.uniform(-.2, .2), R2 * j_, z - .1 + q.uniform(-.25, .2)), pol(a + q.uniform(-.1, .35), R2 * q.uniform(.8, 1.0), z * q.uniform(.3, .55)), pol(a + q.uniform(-.1, .4), R2 * 1.05, -.42)]; haste('cou_casca', pts[::1] if not longe() else [pts[0], pts[1], pts[3]], [r * .5 * g_, r * .36 * g_, r * .27 * g_, r * .20] if not longe() else [r * .5, r * .4, r * .22], 3, .6, dobra=i < 2)
    for i, x, y, L, w, a in cip[::2 if longe() else 1]: pende(P[i] + V(x, y, .15), L, w, a)
    col(0, 0, alc * .62 + .3)
@peca_('mangue1', 'brejo', True)
def _(): mangue(6, .36, 1.7, 6, 1.7, [(.15, .1, 2.8), (-.3, -.1, 3.9), (.1, 0, 5.0)], ((-1, (.9, .3, .4), 2.8), (-1, (-.8, .5, .45), 2.9), (3, (-.3, -1, .35), 2.4)), ((-1, 1.4, .5, 2.6, 1.5, .4), (-1, -1.2, .8, 2.2, 1.7, 1.2), (3, -.4, -1.3, 1.9, 1.2, 2.), (-1, .2, -.3, 2.8, 1.3, .8)))
@peca_('mangue2', 'brejo', True)
def _(): mangue(18, .42, 1.35, 6, 2.1, [(.6, .1, 2.2), (1.5, -.1, 3.0), (2.7, .1, 3.5), (3.6, 0, 4.4)], ((-1, (.7, .5, .5), 2.4), (-1, (.6, -.7, .4), 2.3), (3, (.1, .9, .7), 2.3), (4, (.2, -.9, .5), 2.0)), ((4, .2, .0, 2.4, 1.8, .2), (4, 1.2, .2, 2.7, 1.4, 1.), (3, .4, .2, 1.7, 1.5, 0), (-1, 1.2, .3, 2.4, 1.5, 2.1)), .4)
@peca_('mangue3', 'brejo', True)
def _(): mangue(33, .33, 2.3, 5, 1.5, [(-.2, .2, 3.6), (.3, -.1, 5.0), (-.1, .1, 6.3)], ((-1, (.8, -.5, .3), 2.5), (-1, (-.9, .1, .4), 2.7), (3, (.7, .8, .2), 2.1)), ((-1, 1.3, -.7, 2.8, 1.3, .5), (-1, -1.5, .2, 3.4, 1.6, 1.5), (3, .9, .9, 2.2, 1.2, 2.3)), 1.1)
@peca_('taboa1', 'brejo')
def _(): leira('taboa', 5, .45, 1.3, 1.95, (0, 0), .08)
@peca_('taboa2', 'brejo')
def _(): leira('taboa', 6, .8, 1.25, 1.5, (.12, 0), .14, 2); leira('capim', 3, .7, 1.1, .6, (0, 0), .2, 5)
def fungo(x, y, h, r, a=0., m='mun_fungo'): t = V(x, y, 0) + pol(a, h * .22, h); haste('vela', [(x, y, -.08), t], [r * .24, r * .16], 3, 1.); haste(m, [t - V(0, 0, r * .12), t + V(0, 0, r * .16), t + V(0, 0, r * .62)], [r, r * .78, 0], 6, .8, ang=50, pe=True)
@peca_('fungo1', 'brejo')
def _(): [fungo(*q) for q in ((0, 0, .42, .24, .4), (.26, -.12, .24, .15, 5.5), (-.22, -.16, .30, .17, 3.6))]; luz(0, 0, .55, (.12, 1., .48), 4.5, .4, 'verde', 0)
@peca_('fungo2', 'brejo')
def _():
    haste('cou_casca', [(0, 0, -.42), (0, 0, .2), (.05, 0, .72), (.05, 0, .4)], [.46, .34, .28, 0], 7, .6, sulco(3, .12), pe=True)
    for a, z, r in ((-1.8, .52, .22), (-1.1, .32, .17), (-2.4, .28, .15)): c = pol(a, .27, z); haste('mun_fungo', [c, c + V(0, 0, .05), c + V(0, 0, .11)], [r, r * .8, 0], 6, .8, ang=50, pe=True)
    fungo(.5, -.35, .22, .14, 5.); luz(0, -.35, .6, (.12, 1., .48), 4.5, .4, 'verde', 0)
# ================================================================== BEIRA DE ESTRADA
def placa_escudo(c, cel, k=.5, rot=0, tilt=0, m='z_brasao', esp=.07): Loc(c[0], c[1], rot, c[2]).escudo(cel, 0, 0, 0, k, tilt=tilt, esp=esp, borda='pedra')
def marco(cel):
    """marco de légua: pedra fincada com o escudo da casa que cobra a estrada"""
    L = Loc(0, 0, 0, 0.); v = lambda w, d, z, dx=0.: [(-w + dx, -d, z), (w + dx, -d, z), (w + dx, d, z), (-w + dx, d, z)]; A = v(.36, .24, -.42) + v(.33, .21, .62, .02) + v(.29, .19, 1.02, .04) + v(.13, .13, 1.24, .05); f = [[i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j] for i in range(3) for j in range(4)] + [[12, 13, 14, 15]]
    add('mun_rocha', A, f, [[(A[i][0] * .6 + A[i][1] * .6 + .2, A[i][2] * .6) for i in q] for q in f], 30); L.sub(.02, -.215, .70).escudo(cel, 0, 0, 0, .50, tilt=3, borda='pedra', esp=.09); casco('mun_rocha', random.Random(4), (.45, -.15, 0), (.22, .2, .16), 7, .7); tufo('capim', -.35, -.2, .7, .4, 1); col(0, 0, .66)
@peca_('marco', 'estrada')
def _(): marco('javali')
for i_, (n_, c_) in enumerate((('sapo', 'sapo'), ('coruja', 'coruja'), ('lampreia', 'lampreia'), ('cao', 'raspado'))): peca_(f'marco_{n_}', 'estrada')(lambda c=c_: marco(c))
def lampiao(x, y, z, r=.15, h=.36):
    """gaiola de ferro com fogo; z é o gancho"""
    haste('ferro', [(x, y, z), (x, y, z - .16), (x, y, z - .28)], [.0, .05, r * 1.35], 3 if longe() else 6, 1., ang=40)
    if longe(): haste('ferro', [(x, y, z - .28 - h), (x, y, z - .40 - h)], [r * 1.2, 0], 3, 1.); return
    [haste('ferro', [(*(V(x, y, 0) + pol(a, r))[:2], z - .27), (*(V(x, y, 0) + pol(a, r))[:2], z - .28 - h)], [.016, .016], 3, 1.) for a in (PI / 4 + i * PI / 2 for i in range(4))]; haste('ferro', [(x, y, z - .28 - h), (x, y, z - .32 - h), (x, y, z - .40 - h)], [r * 1.2, r * 1.15, 0], 6, 1., ang=40)
@peca_('lanterna', 'estrada', True)
def _():
    """poste torto com lampião: alguém ainda acende"""
    P = [(0, 0, -.42), (.06, .02, 1.0), (-.08, .0, 2.1), (.06, 0, 2.95)]; haste('z_tabua', P, [.12, .10, .09, .075], 3 if longe() else 5, .7, ang=50, tampa=True); viga('z_tabua', (-.18, 0, 2.62), (.92, 0, 2.86), .10, .09, .7); longe() or [viga('z_tabua', (.02, 0, 2.2), (.52, 0, 2.74), .07, .06, .7), haste('ferro', [(.80, 0, 2.80), (.80, 0, 2.62)], [.014, .014], 3, 1.)]; lampiao(.80, 0, 2.62)
    luz(.80, 0, 2.13, (1., .46, .14), 9, 1.5, 'fogo', .35); longe() or [casco('mun_rocha', random.Random(i), pol(i * 2.1 + .5, .24, .02), (.2, .17, .16), 7, .7) for i in range(3)]; col(0, 0, .5)
def seta(z, w, h, rot, lado, tilt=0.):
    """tábua em seta, lisa, para escrever por cima; aponta para o lado (+1 = +x)"""
    o = [(-w * .46, 0), (w * .34, .01), (w * .5, h * .5), (w * .34, h), (-w * .46, h * .97), (-w * .42, h * .5)]; o = [(x * lado, y) for x, y in o]; p = plate('s', o, .055); M = eul(0, 0, rot) @ eul(0, tilt, 0); q = p.v @ M.T + V(0, 0, z) + M @ V(lado * w * .16, -.13, 0); add('z_tabua', q, p.f, [[(b[1] * h * .8 + z, b[0] * w * .8) for b in u] for u in p.uv], 30)
@peca_('placa', 'estrada', True)
def _():
    """poste de duas setas sem nome: o jogo escreve por cima (ver PLACAS no relatório das peças)"""
    haste('z_tabua', [(0, 0, -.42), (.03, .03, 1.2), (.0, .02, 2.62)], [.11, .095, .08], 3 if longe() else 5, .7, ang=50); haste('z_tabua', [(0, .02, 2.6), (0, .02, 2.82)], [.10, 0], 5, .7, ang=40); seta(1.98, 1.35, .36, -9, 1, -2.); seta(1.48, 1.25, .34, 11, -1, 3.); longe() or [[casco('mun_rocha', random.Random(i + 9), pol(i * 2.3, .22, .03), (.2, .17, .18), 7, .7) for i in range(3)], tufo('capim', .2, -.2, .8, .4, 1)]; col(0, 0, .5)
@peca_('cerca1', 'estrada')
def _():
    """3 m de cerca; as varas emendam na altura certa com a próxima"""
    for x, t, h in ((-.78, (4, -5), 1.25), (.74, (-6, 4), 1.35)): M = eul(*t, 0); haste('z_tabua', [M @ V(0, 0, -.45) + V(x, 0, 0), M @ V(0, 0, h - .16) + V(x, 0, 0), M @ V(0, 0, h) + V(x, 0, 0)], [.085, .075, 0], 4, .8, ang=40)
    for z, d in ((.45, .06), (.95, -.05)): haste('z_tabua', [(-1.5, -.07, z), (-.2, -.09, z + d), (1.5, -.07, z)], [.05, .055, .048], 4, .8, ang=50, tampa=True)
    seg((-1.5, 0), (1.5, 0), .42)
@peca_('cerca2', 'estrada')
def _():
    """a mesma, arrombada: vara de cima no chão, mourão tombado"""
    for x, y, t, h in ((-.78, 0, (3, 4), 1.3), (.80, .05, (-24, 14), 1.2)): M = eul(*t, 0); haste('z_tabua', [M @ V(0, 0, -.45) + V(x, y, 0), M @ V(0, 0, h - .16) + V(x, y, 0), M @ V(0, 0, h) + V(x, y, 0)], [.085, .075, 0], 4, .8, ang=40)
    haste('z_tabua', [(-1.5, -.07, .95), (-.7, -.09, .90), (-.35, -.12, .84)], [.05, .05, .03], 4, .8, tampa=True); haste('z_tabua', [(-1.5, -.07, .45), (-.3, -.09, .42), (.55, -.25, .02)], [.05, .052, .045], 4, .8, tampa=True); haste('z_tabua', [(-.1, -.55, .03), (1.5, -.30, .10)], [.05, .045], 4, .8, tampa=True); haste('z_tabua', [(.82, .16, .75), (1.5, -.07, .95)], [.045, .05], 4, .8, tampa=True); tufo('capim', .3, .1, .9, .5, 1); seg((-1.5, 0), (-.5, 0), .42)
def murinho(seed, caiu=False):
    """muro baixo de pedra solta, 3 m, sem argamassa. As pontas emendam"""
    q = random.Random(seed); X = (-1.5, -.9, -.3, .3, .9, 1.5); hs = [.78, .84, .74, .80, .86, .78] if not caiu else [.78, .70, .30, .16, .52, .78]; v, f, uv = [], [], []
    for i, x in enumerate(X): k = 0 if i in (0, 5) else 1; h = hs[i]; j = lambda a: k * q.uniform(-a, a); v += [(x, -.36 + j(.08), -.4), (x + j(.1), -.33 + j(.12), h * .5), (x, -.24 + j(.08), h), (x, .24 + j(.08), h), (x + j(.1), .33 + j(.12), h * .5), (x, .36 + j(.08), -.4)]
    g = (0, .9, 1.4, 1.85, 2.3, 3.2)
    for i in range(5):
        for j in range(5): a = i * 6 + j; f.append([a + 1, a, a + 6, a + 7]); uv.append([(X[i] / 3 + .5, g[j + 1] * .4), (X[i] / 3 + .5, g[j] * .4), (X[i + 1] / 3 + .5, g[j] * .4), (X[i + 1] / 3 + .5, g[j + 1] * .4)])
    f += [[0, 1, 2, 3, 4, 5], [35, 34, 33, 32, 31, 30]]; uv += [[(a * .4, b * .4) for _, a, b in (v[i] for i in q_)] for q_ in f[-2:]]; add('musgo', v, f, uv, 35)
    for i in range(5 if not caiu else 3):
        x = -1.22 + i * .61 if not caiu else (-1.25, .98, 1.28)[i]; h = np.interp(x, X, hs); casco('mun_rocha', q, (x, q.uniform(-.06, .06), h + .07), (.35, .30, q.uniform(.14, .26)), 8, .7, (q.uniform(-10, 10), q.uniform(-16, 16), q.uniform(-25, 25)), .65)
    if caiu: [casco('mun_rocha', q, (x, y, .06), (.28, .22, .19), 7, .7, (0, q.uniform(-20, 20), q.uniform(0, 90)), .6) for x, y in ((-.25, -.5), (.35, -.7), (.75, -.45), (.45, .5), (.0, .1))]; seg((-1.5, 0), (-.55, 0), .62); seg((.75, 0), (1.5, 0), .62)
    else: seg((-1.5, 0), (1.5, 0), .62)
@peca_('murinho1', 'estrada')
def _(): murinho(5)
@peca_('murinho2', 'estrada')
def _(): murinho(8, True)
def palicada3(seed, extra=None):
    """3 m do muro da Coutada: oito toras apontadas, encostadas, com travessas por dentro. Não deixa ver o outro lado"""
    q = random.Random(seed); p = .375
    for i in range(8):
        x = -1.5 + p * (i + .5); h = 3.6 * (q.uniform(.86, 1.05) if i not in (0, 7) else .97); y = .05 * (-1) ** i; r = .262; t = q.uniform(-.03, .03)
        if longe(): u = i * .125; add('mun_tora', [(x - .24, y, -.4), (x + .24, y, -.4), (x + .24 + t, y, h - .5), (x + t, y - .05, h), (x - .24 + t, y, h - .5)], [[0, 1, 2, 3, 4]], [[(u, 0), (u + .12, 0), (u + .12, 1.8), (u + .06, 2.), (u, 1.8)]], 30, [0, 0, .85, .95, .85]); continue
        haste('mun_tora', [(x, y, -.42), (x + t, y, h - .55), (x + t * 1.2, y + q.uniform(-.04, .04), h)], [r, r * .92, 0], 5, .5, ang=60)
    if not longe(): [haste('mun_tora', [(-1.5, .28, z), (1.5, .28, z)], [.09, .09], 4, .6) for z in (.9, 2.55)]
    seg((-1.5, 0), (1.5, 0), .26 + .32); extra and not longe() and extra()
@peca_('palicada1', 'estrada', True)
def _(): palicada3(4)
@peca_('palicada2', 'estrada', True)
def _(): palicada3(9, lambda: (galhada_(.05, -.36, 2.15, 1.15, poucas=True), haste('cou_corda', [(-.6, -.26, 2.5), (0, -.32, 2.3), (.6, -.30, 2.55)], [.025] * 3, 3, 1.5)))
def galhada_(x, y, z, s=1., rot=0, m='cou_osso', poucas=False):
    """caveira de veado, olhando para -Y"""
    M = eul(0, 0, rot); g = lambda *p: M @ (V(*p) * s) + V(x, y, z); haste(m, [g(0, .10, .04), g(0, -.02, .05), g(0, -.22, -.12), g(0, -.40, -.30)], [.09 * s, .14 * s, .08 * s, .045 * s], 4 if poucas else 5, 1.4, ang=50, tampa=True)
    for k in (-1, 1): haste(m, [g(k * .08, .02, .14), g(k * .34, .08, .36), g(k * .46, -.02, .72), g(k * .34, -.10, 1.0)], [.032 * s, .028 * s, .02 * s, 0], 3, 1.4); haste(m, [g(k * .34, .08, .36), g(k * .30, -.16, .60)], [.022 * s, 0], 3, 1.4); poucas or haste(m, [g(k * .45, 0, .70), g(k * .66, -.08, .92)], [.02 * s, 0], 3, 1.4)
@peca_('portico', 'estrada', True)
def _():
    """entrada das terras do Barão: passa uma carroça por baixo. Presas cruzadas, escudo do javali e uma corrente de cada lado"""
    for s in (-1, 1):
        haste('mun_tora', [(s * 3.15, 0, -.5), (s * 3.12, 0, 2.4), (s * 3.28, .05, 5.2)], [.36, .31, .27], 4 if longe() else 7, .5, sulco(3, .08), ang=60, tampa=not longe()); col(s * 3.15, 0, .68)
        if not longe(): haste('mun_tora', [(s * 3.9, .3, -.4), (s * 3.25, .05, 2.6)], [.17, .14], 5, .6); casco('musgo', random.Random(3 + s), (s * 3.2, 0, .1), (.62, .58, .42), 10, .45); col(s * 3.8, -.25 * -1, .5); haste('cou_osso', [(s * 3.05, -.28, 3.2), (s * 2.55, -.62, 3.35), (s * 2.2, -.72, 4.0), (s * 2.35, -.55, 4.6)], [.13, .11, .075, 0], 5, .8); [corrente('ferro', (s * 1.0, -.1, 4.65), (s * 2.7, -.1, 4.6), .55, 5, .03)]
    haste('mun_tora', [(-4.0, 0, 4.72), (0, .02, 4.86), (4.05, 0, 4.70)], [.27, .29, .25], 4 if longe() else 7, .5, ang=60, tampa=not longe()); haste('mun_tora', [(-3.6, 0, 5.35), (3.7, 0, 5.42)], [.13, .12], 3 if longe() else 5, .5, tampa=not longe())
    Loc(0, -.34, 0, 4.98).escudo('javali', 0, 0, 0, 1.45, tilt=5, borda='ferro', esp=.1)
    for s in (-1, 1): haste('cou_osso', [(s * .2, -.2, 5.35), (s * 1.0, -.28, 5.55), (s * 1.5, -.25, 6.2), (s * 1.25, -.2, 6.95)], [.21, .19, .12, 0], 3 if longe() else 5, .8)
    longe() or [luz(s * 2.75, -.1, 4.05, (1., .42, .12), 7, .0, 'fogo', 0) for s in ()]
# ================================================================== forno: assa a sombra de todas de uma vez e grava em binário
def desenha(nome, lod):
    """roda a função da peça e devolve as malhas e a colisão"""
    G.clear(); COL.clear(); SEG.clear(); LUZ.clear(); PECA[0] = None; LOD[0] = lod; R.seed(nome); PECAS[nome][1](); return {m: {k: list(v) if isinstance(v, list) else v for k, v in q.items()} for m, q in G.items() if q['v']}, list(COL), list(SEG), [dict(q) for q in LUZ]
SEM_AO = CARTAO + ('janela', 'longe_janela', 'z_brasa', 'mun_fungo', 'z_olho')
def assa(itens, amostras, dist=2.6):
    """itens: [(chave, malhas)]. Cada um ganha o seu pedaço de chão, longe dos outros, e tudo vai ao forno junto. Devolve {chave: {material: malha pronta}}"""
    sc = reset(); sc.cycles.samples = amostras; sc.world.light_settings.distance = dist; obs = []; lado = math.ceil(math.sqrt(len(itens))); mt = bpy.data.materials.new('m'); mt.use_nodes = True
    for i, (ch, g) in enumerate(itens):
        o = V((i % lado) * 60., (i // lado) * 60., 0); me = bpy.data.meshes.new('chao'); me.from_pydata([tuple(o + V(x * 22, y * 22, 0)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [], [[0, 1, 2, 3]]); sc.collection.objects.link(bpy.data.objects.new('chao', me))
        for m, q in g.items():
            me = bpy.data.meshes.new(m); me.from_pydata([tuple(V(*p) + o) for p in q['v']], [], q['f']); uv = me.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv', np.array([c for f in q['uv'] for c in f], float).ravel()); [setattr(p, 'use_smooth', True) for p in me.polygons]; ob = bpy.data.objects.new(m, me); sc.collection.objects.link(ob); ek = {tuple(sorted(e.vertices)): e.index for e in me.edges}; ef = {}
            for p in me.polygons:
                for e in p.edge_keys: ef.setdefault(tuple(sorted(e)), []).append(p.index)
            sh = np.zeros(len(me.edges), bool); [sh.__setitem__(ek[e], True) for e, fs in ef.items() if len(fs) == 2 and me.polygons[fs[0]].normal.angle(me.polygons[fs[1]].normal, 0) > rad(q['ang'][fs[0]])]; me.attributes.new('sharp_edge', 'BOOLEAN', 'EDGE').data.foreach_set('value', sh); me.color_attributes.new('ao', 'FLOAT_COLOR', 'CORNER'); me.materials.append(mt); me.update(); ob.hide_render = m in CARTAO; obs.append((ch, m, q, ob, o))
    bpy.ops.object.select_all(action='DESELECT'); act = [ob for _, m, _, ob, _ in obs if m not in SEM_AO]; [ob.select_set(True) for ob in act]; bpy.context.view_layer.objects.active = act[0]; sc.render.bake.target = 'VERTEX_COLORS'; bpy.ops.object.bake(type='AO'); out = {}
    for ch, m, q, ob, o in obs:
        me = ob.data; me.calc_loop_triangles(); nl = len(me.loops); vi = np.zeros(nl, int); me.loops.foreach_get('vertex_index', vi); vc = np.array(q['v']); cn = np.zeros(nl * 3); me.corner_normals.foreach_get('vector', cn); cn = cn.reshape(-1, 3); uv = np.zeros(nl * 2); me.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); a = np.ones(nl * 4); (me.color_attributes['ao'].data.foreach_get('color', a) if m not in SEM_AO else None); a = a.reshape(-1, 4)[:, 0]; fx = np.array(q['g'])[vi]
        if m not in SEM_AO: s = np.zeros(len(vc)); k = np.zeros(len(vc)); np.add.at(s, vi, a); np.add.at(k, vi, 1); a = .5 * a + .5 * (s / np.maximum(k, 1))[vi]; a = np.clip(a, .05, 1) ** 1.2
        z = vc[vi][:, 2]
        if m not in SEM_AO: a = np.where(z < .02, np.maximum(a, .30), a)          # debaixo da terra ninguém vê: só não pode escurecer a face inteira
        if 'mare' in q: z0, k = q['mare']; a = a * np.where(z < z0, k, 1.)
        a = np.where(fx > 0, fx, a); (cn.__setitem__(slice(None), (0, 0, 1)) if m in CARTAO and m not in ('mun_mato', 'mun_ramos') else None); T_ = np.array([t.loops[:] for t in me.loop_triangles]).ravel()
        P = np.round(vc[vi] * 100)[:, [0, 2, 1]] * (1, 1, -1); N = np.round(cn * 50)[:, [0, 2, 1]] * (1, 1, -1); uv = uv - np.floor(uv.min(0)) if m not in CARTAO and m not in ('z_brasao', 'z_selo', 'cou_placas') else uv; U = np.round(uv * 200); K = np.concatenate([P, np.round(N / 9), np.round(U / 2)], 1).astype(int); _, um, inv, qt = np.unique(K, axis=0, return_index=True, return_inverse=True, return_counts=True); inv = inv.ravel(); c = np.round(np.bincount(inv, a) / qt * 50)
        t = inv[T_].reshape(-1, 3); t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]; out.setdefault(ch, {})[m] = dict(p=P[um].ravel(), n=(np.round(N[um] / 2) * 2).ravel(), uv=U[um].ravel(), c=c, i=t.ravel())
    return out
TIPO = dict(p='<i2', uv='<i2', i='<u2', n='i1', c='u1')
def b64(v, t): v = np.asarray(v).astype(int); l = np.iinfo(t); assert v.min() >= l.min and v.max() <= l.max, (v.min(), v.max(), t); return base64.b64encode(v.astype(t).tobytes()).decode()
def grava_pecas(arq, nomes, amostras=48):
    itens, meta = [], {}
    for n in nomes:
        g, c, s, l = desenha(n, 0); itens.append(((n, 0), g)); meta[n] = (c, s, l); PECAS[n][2] and itens.append(((n, 1), desenha(n, 1)[0]))
    pr = assa(itens, amostras); out = {}; tab = {}
    for n in nomes:
        g = pr[(n, 0)]; P = np.concatenate([q['p'].reshape(-1, 3) for q in g.values()]) / 100; c, s, l = meta[n]; o = dict(r=round(float(np.hypot(P[:, 0], P[:, 2]).max()), 2), alto=round(float(P[:, 1].max()), 2)); c and o.update(col=c); s and o.update(seg=[[float(v) for v in q] for q in s]); l and o.update(luz=l); o['g'] = {m: {k: b64(v, TIPO[k]) for k, v in q.items()} for m, q in g.items()}; t = [sum(len(q['i']) for q in g.values()) // 3, 0]
        if (n, 1) in pr: g = pr[(n, 1)]; o['g1'] = {m: {k: b64(v, TIPO[k]) for k, v in q.items()} for m, q in g.items()}; t[1] = sum(len(q['i']) for q in g.values()) // 3
        out[n] = o; tab.setdefault(PECAS[n][0], []).append((n, *t, o['alto'], len(o['g'])))
    json.dump(dict(pecas=out), open(os.path.join(OUT, arq), 'w'), separators=(',', ':')); print('##', arq, len(out), 'peças', sum(x[1] + x[2] for v in tab.values() for x in v), 'tris', os.path.getsize(os.path.join(OUT, arq)) // 1024, 'KB')
    for k, v in tab.items(): print('##', k, ' '.join(f'{n}:{a}' + (f'/{b}' if b else '') + f'({h}m,{q}mat)' for n, a, b, h, q in v))
if __name__ == '__main__': so = os.environ.get('SO'); grava_pecas('mundo.json', [n for n in PECAS if not so or n in so.split(',')], 6 if os.environ.get('RAPIDO') else 48)
