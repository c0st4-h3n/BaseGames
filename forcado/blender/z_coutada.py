"""A Coutada: a floresta de caça proibida do Barão. Ordem do arquivo: texturas, traçado e relevo, árvores e adereços, lugares do percurso, passarelas, exportação.
Variáveis de ambiente: TEX=1 refaz as texturas t_cou_*; SO_TEX=1 para depois delas; RAPIDO=1 baixa a amostragem da oclusão (para testar)."""
import base64
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cena import *
import cena
SERIF = next((f for f in ('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', '/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf') if os.path.exists(f)), None)
fonte = lambda n: ImageFont.truetype(SERIF, n) if SERIF else ImageFont.load_default(n)
# ================================================================== texturas
def foto(pid, n=512, kind='Color', crop=1.):
    im = Image.open(os.path.join(PHOTOS, pid, f'{pid}_1K-JPG_{kind}.jpg')).convert('RGB'); k = int(im.width * crop); return np.asarray(im.crop((0, 0, k, k)).resize((n, n), Image.LANCZOS), float) / 255
def toro(n, k, s, o=4, g=.5, fio=1.):
    """ruído que se repete sem emenda e sem direção preferida (fio > 1 estica na vertical). média .5"""
    r = np.random.default_rng(int(s * 100) + 7); t = 0
    for i in range(o): e = n / (k * 5.2 * 2 ** i); q = ndi.gaussian_filter(r.standard_normal((n, n)), (e * fio, e), mode='wrap'); t = t + q / q.std() * g ** i
    return np.clip(.5 + t / t.std() * .16, 0, 1)
def cinza(c, k): l = lum(c)[..., None]; return l + (c - l) * k
def grava(c, nome, expo=.25, k=1.25, size=512, q=86):
    c = tone(np.clip(c, 0, 4), np.ones(c.shape[:2], bool), expo, k); Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)).resize((size, size), Image.LANCZOS).save(os.path.join(OUT, nome + '.jpg'), quality=q, subsampling=0)
def relevo(h, k=6., s=1): h = ndi.gaussian_filter(h, s, mode='wrap'); return np.clip(1 + ((np.roll(h, -2, 0) - np.roll(h, 2, 0)) + (np.roll(h, -2, 1) - np.roll(h, 2, 1)) * .6) * k, .25, 1.9)
def folhas_mortas(c, n, seed, tam=(8, 19), cores=('#5b3a22', '#6d4a26', '#3d2a26', '#4a3a30', '#74603a', '#352438'), k=1.):
    """espalha folhas secas numa textura que se repete"""
    q = random.Random(seed); S = c.shape[0]; im = Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)); som = Image.new('L', (S, S), 0)
    def folha(d, x, y, a, t, cor, dx=0):
        p = [(0, -1), (.42, -.35), (.5, .1), (.28, .6), (0, 1), (-.28, .6), (-.5, .1), (-.42, -.35)]; ca, sa = math.cos(a), math.sin(a); P = [(x + dx + (u * ca * .8 - v * sa) * t, y + dx + (u * sa * .8 + v * ca) * t) for u, v in p]; d.polygon(P, fill=cor); return ca, sa
    for i in range(n):
        x, y, a, t = q.random() * S, q.random() * S, q.random() * 6.28, q.uniform(*tam); v = q.uniform(.55, 1.35) * k; cor = tuple(int(min(255, u * 255 * v)) for u in rgb(q.choice(cores)))
        for ox in (-S, 0, S):
            for oy in (-S, 0, S):
                if -30 < x + ox < S + 30 and -30 < y + oy < S + 30:
                    d = ImageDraw.Draw(im); folha(d, x + ox, y + oy, a, t * 1.12, tuple(int(u * .34) for u in cor), 1.6); ca, sa = folha(d, x + ox, y + oy, a, t, cor); d.line([(x + ox + sa * t, y + oy - ca * t), (x + ox - sa * t, y + oy + ca * t)], fill=tuple(int(u * .5) for u in cor), width=1)
    return np.asarray(im, float) / 255
JAVALI = [(8, 60), (5, 50), (11, 44), (27, 40), (42, 29), (47, 20), (49, 8), (59, 18), (64, 20), (68, 9), (73, 20), (80, 11), (83, 23), (92, 17), (91, 31), (100, 32), (94, 44), (101, 54), (92, 60), (97, 74), (85, 73), (82, 86), (73, 78), (65, 90), (60, 78), (47, 80), (35, 75), (24, 73), (14, 68)]
def javali(d, x, y, s, cor, olho, presa):
    """cabeça de javali do brasão, de perfil"""
    f = lambda l: [(x + a * s, y + b * s) for a, b in l]; d.polygon(f(JAVALI), fill=cor); d.polygon(f([(22, 66), (17, 58), (15, 46), (12, 36), (21, 45), (26, 56), (31, 65)]), fill=presa); d.polygon(f([(34, 68), (32, 60), (33, 52), (39, 60), (42, 68)]), fill=presa); d.polygon(f([(45, 40), (54, 36), (55, 42), (49, 44)]), fill=olho); d.line(f([(9, 60), (24, 66), (44, 69), (56, 64)]), fill=olho, width=max(1, int(2.2 * s))); d.line(f([(62, 34), (68, 48), (66, 62)]), fill=olho, width=max(1, int(2 * s))); d.line(f([(74, 34), (80, 48), (78, 62)]), fill=olho, width=max(1, int(2 * s)))
def texturas():
    N = 512
    # chão da mata: musgo, raiz e folha morta
    M = 1024; g = cinza(foto('Ground068', M), .5) * V(.80, .9, .95); m = foto('Ground103', M) * V(.84, .74, .88); h = toro(M, 1.6, 4, 5, .6); c = mix(m * .85, g, sm(.42, .62, h)); c *= (relevo(lum(foto('Ground068', M, 'Displacement')), 3.4) * (.74 + .5 * toro(M, 2.2, 11, 4, .6)))[..., None]
    c = folhas_mortas(c, 330, 5, (9, 19), k=.80); f = folhas_mortas(c, 170, 15, (8, 17)); c = .35 * ndi.gaussian_filter(f, (.8, .8, 0), mode='wrap') + .65 * f; grava(c, 't_cou_mata', .22, 1.2, M, 80)
    # trilha: terra pisada, areia, pedrinha solta, raiz rasa e pouca folha. Contraste baixo: quem desenha o claro e o escuro é a luz
    c = cinza(foto('Ground103', M), .7) * V(1.05, .92, .98); a = cinza(foto('Ground054', M), .5) * V(.92, .86, .95); h = toro(M, 2.4, 8, 5, .62); c = mix(c, a, sm(.46, .74, h) * .55); p = cinza(foto('Gravel043', M), .4) * V(1.15, 1.05, 1.1); c = mix(c, p, sm(.60, .78, toro(M, 3.4, 23, 4, .6)) * .7)
    fundo_ = toro(M, 1.5, 31, 3); c *= (relevo(lum(foto('Ground103', M, 'Displacement')), 2.2, .8) * relevo(toro(M, 7, 12, 4, .6), 1.5, 2) * (.80 + .4 * fundo_))[..., None]
    q = random.Random(3); im = Image.new('L', (M, M), 0); im2 = Image.new('L', (M, M), 0)
    for k in range(9):                                   # raízes rasas, finas e tortas
        x, y, a, w = q.random() * M, q.random() * M, q.random() * 6.28, q.uniform(5, 9)
        for i in range(q.randint(12, 24)):
            a += q.uniform(-.38, .38); x2, y2 = x + math.cos(a) * 19, y + math.sin(a) * 19; w = max(2, w * .95)
            for ox in (-M, 0, M):
                for oy in (-M, 0, M): ImageDraw.Draw(im).line([(x + ox, y + oy), (x2 + ox, y2 + oy)], fill=255, width=int(w)); ImageDraw.Draw(im2).line([(x + ox + 2, y + oy + 3), (x2 + ox + 2, y2 + oy + 3)], fill=255, width=int(w + 3))
            x, y = x2, y2
    r1, r2 = (ndi.gaussian_filter(np.asarray(u, float) / 255, 1.3, mode='wrap')[..., None] for u in (im, im2)); c = c * (1 - .42 * r2); c = mix(c, rgb('#6b5444') * (.5 + lum(c)[..., None]), r1[..., 0] * .75)
    c = folhas_mortas(c, 95, 9, (8, 16), k=.9); grava(c, 't_cou_trilha', .222, 1.26, M, 80)
    # casca torcida: sulcos compridos ao longo do tronco, escama da foto, musgo em mancha
    y, x = np.mgrid[0:N, 0:N] / N; w = toro(N, 1.2, 3, 3, .5, 2.4); a = x * 8 + y * 2 + w * 2.6; s = np.abs((a % 1) - .5) * 2; f = sm(0, .7, s + (toro(N, 4, 5, 3, .5, 3.5) - .5) * .9); b = mix(cinza(foto('Bark012', N), .5) * V(.92, .84, .86), cinza(foto('Bark014', N), .45) * V(1.2, 1.1, 1.1), .45); d = lum(foto('Bark012', N, 'Displacement'))
    c = b * (.42 + .68 * f)[..., None] * relevo(f * .32 + .5 * d, 4.5, 1.1)[..., None]; c = mix(c, rgb('#3f5a34') * (.45 + .8 * f[..., None]) * (.6 + d[..., None]), sm(.58, .76, toro(N, 1.8, 21, 4)) * .6); grava(c, 't_cou_casca', .235, 1.12)
    # couro de caça: pelo em mechas, costura, mancha
    st = toro(N, 1.5, 6, 3); u = np.stack([x * 60 + st * 5, y * 9 + st * 3, x * 0], -1); fio = fbm(u, 3); c = mix(rgb('#2e2019'), rgb('#8a6440'), fio)[..., :] * (.55 + .9 * toro(N, 2, 14, 4, .6))[..., None]; c *= (.8 + .4 * lum(foto('Leather030', N)) / .2)[..., None]
    for k in (.25, .75):
        q = np.abs(x - k - .012 * np.sin(y * 25)); c *= (1 - .75 * sm(.012, .003, q))[..., None]; c = mix(c, rgb('#b8a07a'), sm(.022, .012, q) * (np.sin(y * 2 * math.pi * 26) > .35) * .8)
    grava(c, 't_cou_couro', .23, 1.3, 256)
    # carne pendurada: costela de um lado (u<.5), couro do outro
    r = np.abs(((y * 11 + .8 * np.sin(x * 9)) % 1) - .5) * 2; c = mix(rgb('#5a1f22'), rgb('#c79a86'), sm(.25, .7, r) * .75)[..., :] * (.55 + .8 * toro(N, 2.4, 40, 4, .6))[..., None]; c = mix(c, rgb('#2a0d12'), sm(.35, .1, r) * .7); hide = mix(rgb('#33241c'), rgb('#7d5c40'), fio); c = mix(c, hide, sm(.50, .56, x + .06 * (w - .5) * 4)); c = mix(c, rgb('#1d0a10'), sm(.05, 0, np.abs(x - .53)) * .8); grava(c, 't_cou_carne', .24, 1.25, 256)
    # água parada da ravina
    c = mix(rgb('#0b2a22'), rgb('#4fae84'), sm(.42, .72, toro(N, 2.2, 17, 5, .55)))[..., :]; c = mix(c, rgb('#102a30'), sm(.5, .7, toro(N, 1.3, 33, 4))); grava(c, 't_cou_agua', .20, 1.4, 256)
    # placas, estandarte e marcas (com transparência)
    S = 1024; tab = cinza(foto('WoodFloor051', S), .5) * V(.78, .62, .5); ds = lum(foto('Wood051', S)); tab *= (.35 + 3.2 * ds)[..., None]; tab = (np.clip(tone(tab, np.ones((S, S), bool), .24, 1.2), 0, 1) * 255).astype(np.uint8)
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); T = Image.fromarray(tab).convert('RGBA'); q = random.Random(4)
    def placa(x0, y0, x1, y1, linhas, seta=False, cor=(226, 214, 180, 255)):
        M = Image.new('L', (S, S), 0); d = ImageDraw.Draw(M); a = 34 if seta else 0; b = [(x0 + 6, y0 + 8 + q.random() * 8)] + [(x0 + (x1 - a - x0) * i / 9, y0 + 5 + q.random() * 9) for i in range(1, 9)] + [(x1 - a, y0 + 8), (x1 - 4, (y0 + y1) / 2 if seta else y0 + 30), (x1 - a - 3, y1 - 6)] + [(x0 + (x1 - a - x0) * i / 9, y1 - 5 - q.random() * 9) for i in range(8, 0, -1)] + [(x0 + 4, y1 - 9), (x0 + 12, (y0 + y1) / 2)]; d.polygon(b, fill=255); im.paste(T, (0, 0), M); e = ImageDraw.Draw(im); e.line(b + [b[0]], fill=(16, 9, 8, 255), width=5)
        e.line([(x0 + 14, (y0 + y1) / 2 + 3), (x1 - a - 10, (y0 + y1) / 2 - 2)], fill=(18, 11, 10, 255), width=4) if len(linhas) > 1 else None
        for nx in (x0 + 24, x1 - a - 24): [e.ellipse([nx - 6, ny - 6, nx + 6, ny + 6], fill=(12, 8, 10, 255)) for ny in (y0 + 26, y1 - 26)]
        for i, (tx, cy) in enumerate(linhas):
            n = 200; 
            while n > 10 and (e.textbbox((0, 0), tx, font=fonte(n))[2] > (x1 - x0 - a - 70) or n > cy): n -= 2
            f = fonte(n); bb = e.textbbox((0, 0), tx, font=f); hh = (y1 - y0) / len(linhas); xx = (x0 + x1 - a) / 2 - bb[2] / 2; yy = y0 + hh * (i + .5) - (bb[1] + bb[3]) / 2
            for k, cc in enumerate(tx): cx = xx + e.textlength(tx[:k], font=f); j = q.uniform(-4, 4); e.text((cx + 3, yy + j + 4), cc, font=f, fill=(14, 8, 8, 255)); e.text((cx, yy + j), cc, font=f, fill=cor)
    placa(0, 0, 1024, 222, [('COUTADA DO BARÃO', 100), ('NEM LENHA, NEM LEBRE', 74)]); placa(0, 232, 512, 412, [('LADRÃO', 76), ('DE LENHA', 76)], cor=(190, 70, 52, 255)); placa(520, 232, 1024, 412, [('PAVILHÃO', 86)], True); placa(420, 742, 1024, 872, [('CANIL DE CAÇA', 84)]); placa(420, 884, 1024, 1018, [('QUEM CORRE, CAI', 84)], cor=(190, 70, 52, 255))
    # estandarte rasgado com o brasão
    M = Image.new('L', (S, S), 0); d = ImageDraw.Draw(M); b = [(6, 424), (402, 424)] + [(402 - i * 33, 1016 - (0 if i % 2 else q.uniform(40, 130))) for i in range(13)]; d.polygon(b, fill=255); pano = cinza(foto('Fabric030', S), .2); pano = np.clip(mix(rgb('#4a1420'), rgb('#7d2430'), toro(S, 2, 7, 4))[..., :] * (.35 + 1.5 * lum(pano))[..., None] * (.7 + .5 * np.sin(np.mgrid[0:S, 0:S][1] / 30.) ** 2)[..., None], 0, 1); im.paste(Image.fromarray((pano * 255).astype(np.uint8)).convert('RGBA'), (0, 0), M); d = ImageDraw.Draw(im); d.rectangle([24, 440, 384, 452], fill=(170, 128, 58, 255)); javali(d, 34, 505, 3.35, (188, 146, 72, 255), (58, 16, 24, 255), (232, 220, 190, 255)); d.polygon([(196, 950), (208, 880), (222, 950)], fill=(188, 146, 72, 255)); d.polygon([(150, 940), (164, 880), (178, 940)], fill=(188, 146, 72, 255)); d.polygon([(240, 940), (254, 880), (268, 940)], fill=(188, 146, 72, 255))
    # brasão queimado na casca (ferro em brasa) e a marca de giz dos lenhadores: um forcado apontando
    d.ellipse([424, 430, 724, 730], fill=(20, 9, 8, 255)); d.ellipse([440, 446, 708, 714], fill=(150, 62, 30, 255)); d.ellipse([452, 458, 696, 702], fill=(34, 14, 12, 255)); javali(d, 474, 474, 2.05, (176, 82, 40, 255), (24, 10, 9, 255), (222, 170, 110, 255))
    for l, w in (([(876, 724), (876, 560)], 20), ([(800, 440), (806, 540), (840, 566), (912, 566), (946, 540), (952, 440)], 20)): d.line(l, fill=(206, 222, 206, 255), width=w, joint='curve')
    a = np.asarray(im, float); al = a[..., 3:] / 255; ix = ndi.distance_transform_edt(al[..., 0] < .5, return_indices=True, return_distances=False); cor = a[ix[0], ix[1]][..., :3] * (.62 + .7 * fbm(np.stack([np.mgrid[0:S, 0:S][0] / 60., np.mgrid[0:S, 0:S][1] / 60., np.zeros((S, S))], -1), 4))[..., None] * .82; giz = fbm(np.stack([np.mgrid[0:S, 0:S][0] / 9., np.mgrid[0:S, 0:S][1] / 9., np.zeros((S, S))], -1), 3); al = np.where((np.mgrid[0:S, 0:S][1] > 760) & (np.mgrid[0:S, 0:S][0] > 425) & (np.mgrid[0:S, 0:S][0] < 735), al[..., 0] * sm(.34, .5, giz), al[..., 0])[..., None]
    o = Image.fromarray((np.clip(np.concatenate([cor, al * 255], -1), 0, 255)).astype(np.uint8)).resize((512, 512), Image.BOX); A = o.getchannel('A').point(lambda v: 255 if v > 110 else 0); o.putalpha(A); o.quantize(160, method=Image.Quantize.FASTOCTREE).save(os.path.join(OUT, 't_cou_placas.png'), optimize=True)
    folhagem(); fundo()
def _png(im, nome, w, h, cores=48):
    a = np.asarray(im, float) / 255; al = a[..., 3:]; ix = ndi.distance_transform_edt(al[..., 0] < .5, return_indices=True, return_distances=False); c = a[ix[0], ix[1]][..., :3]; o = Image.fromarray((np.concatenate([c, al], -1) * 255).astype(np.uint8)).resize((w, h), Image.BOX); o.quantize(cores, method=Image.Quantize.FASTOCTREE).save(os.path.join(OUT, nome + '.png'), optimize=True)
class Pena:
    """desenho com a origem deslocada, para nada ser cortado antes da hora"""
    def __init__(s, im, ox, oy): s.d, s.o = ImageDraw.Draw(im), (ox, oy)
    def polygon(s, p, **k): s.d.polygon([(x + s.o[0], y + s.o[1]) for x, y in p], **k)
    def line(s, p, **k): s.d.line([(x + s.o[0], y + s.o[1]) for x, y in p], **k)
def encaixa(c, w, h, m, topo=False):
    """recorta o que foi desenhado e encolhe para caber na célula com margem m dos lados e em cima (topo: a base fica em cima)"""
    b = c.getbbox(); c = c.crop(b); mx, my = int(w * m), int(h * m); c = c.resize((w - 2 * mx, h - my), Image.LANCZOS); o = Image.new('RGBA', (w, h), (0, 0, 0, 0)); o.paste(c, (mx, 0 if topo else my)); return o
def folhagem():
    """atlas em 4 colunas: galho torto com folha rala | samambaia | cipó e musgo pendurado | espinheiro"""
    S = 1024; F_ = 700; cel = [Image.new('RGBA', (S + 2 * F_, S + F_), (0, 0, 0, 0)) for _ in range(4)]; d = Pena(cel[0], F_, F_); q = random.Random(8)
    def folha(x, y, a, t, cor): p = [(0, 0), (.5, -.34), (1, 0), (.5, .34)]; ca, sa = math.cos(a), -math.sin(a); d.polygon([(x + (u * ca - v * sa) * t, y + (u * sa + v * ca) * t) for u, v in p], fill=cor)
    def br(x, y, a, L, w, n, fol):
        if n == 0 or L < 14: return
        s = 3; px, py = x, y
        for i in range(s): a += q.uniform(-.5, .5); x2, y2 = px + math.cos(a) * L / s, py - math.sin(a) * L / s; v = q.randint(34, 66); d.line([(px, py), (x2, y2)], fill=(v, int(v * .86), int(v * .84), 255), width=max(4, int(w * (1 - i / s * .35)))); px, py = x2, y2
        for k in range(q.choice((2, 3))): br(px, py, a + q.uniform(-.95, .95), L * q.uniform(.6, .84), w * .62, n - 1, fol)
        if n > 2: br((x + px) / 2, (y + py) / 2, a + q.choice((-1, 1)) * q.uniform(.7, 1.3), L * .55, w * .5, n - 2, fol)
        if n <= 2 and fol:
            for k in range(q.choice((1, 2, 3))): v = q.uniform(.6, 1.25); c = q.choice(((92, 60, 40), (74, 66, 42), (58, 70, 46), (84, 48, 52))); folha(px + q.uniform(-18, 18), py + q.uniform(-18, 18), q.uniform(-2.6, .4), q.uniform(24, 46), tuple(int(u * v) for u in c) + (255,))
    for a in (1.57, 1.0, 2.15): br(S * .5, S - 2, a, S * .25, 30, 7, True)
    d = Pena(cel[1], F_ - S, F_)
    for i in range(15):                                  # samambaia
        a = 1.57 + (i - 7) * .185 + q.uniform(-.08, .08); L = S * q.uniform(.55, .92); x, y = S * 1.5, S - 4; n = 16
        for k in range(n):
            t = k / n; a2 = a + (a - 1.57) * 1.0 * t * t + (.5 if a < 1.57 else -.5) * 0; x2, y2 = x + math.cos(a2) * L / n, y - math.sin(a2) * L / n + t * t * 14; v = .5 + .7 * t; c = (int(58 * v), int(92 * v), int(58 * v), 255); d.line([(x, y), (x2, y2)], fill=(int(40 * v), int(52 * v), int(34 * v), 255), width=8)
            for sd in (-1, 1): folha(x2, y2, a2 + sd * 1.05, S * .15 * (1 - t * .85) * (.4 + min(1, t * 4) * .6), c)
            x, y = x2, y2
    d = Pena(cel[2], F_ - S * 2, F_)
    for i in range(34):                                  # cipó e barba-de-velho, de cima para baixo
        x = S * 2 + q.uniform(.06, .94) * S; L = S * q.uniform(.3, .98) * (1 - abs(x - S * 2.5) / S * .8); y = 0; w = q.uniform(5, 15); n = 14; v0 = q.uniform(.6, 1.2)
        for k in range(n):
            x2, y2 = x + q.uniform(-13, 13), y + L / n; t = k / n; c = tuple(int(u * v0 * (1.1 - .5 * t)) for u in (78, 92, 74)) + (255,); d.line([(x, y), (x2, y2)], fill=c, width=max(4, int(w * (1.1 - t)))); 
            if q.random() < .8: folha(x2, y2, -1.57 + q.uniform(-.7, .7), q.uniform(28, 64) * (1.1 - t), c)
            x, y = x2, y2
    d = Pena(cel[3], F_ - S * 3, F_)
    for i in range(22):                                  # espinheiro
        a = q.uniform(.25, 2.9); x, y = S * 3.5 + q.uniform(-.2, .2) * S, S - 2; L = S * q.uniform(.4, .8); n = 12; da = q.uniform(-.14, .14)
        for k in range(n):
            a += da + q.uniform(-.12, .12); x2, y2 = x + math.cos(a) * L / n, min(S - 3, y - math.sin(a) * L / n); v = q.randint(44, 78); d.line([(x, y), (x2, y2)], fill=(v, int(v * .74), int(v * .78), 255), width=int(15 * (1 - k / n) + 5)); [folha(x2, y2, a + sd * 1.3, 30, (int(v * 1.35), int(v * 1.1), v, 255)) for sd in (-1, 1)]
            if q.random() < .45: folha(x2, y2, q.uniform(0, 6.28), 48, (int(v * .8), int(v * 1.15), int(v * .7), 255))
            x, y = x2, y2
    im = Image.new('RGBA', (S * 4, S), (0, 0, 0, 0)); [im.paste(encaixa(c, S, S, .05, i == 2), (i * S, 0)) for i, c in enumerate(cel)]; _png(im, 't_cou_folhas', 1024, 256, 64)
def fundo():
    """mata ao longe em quatro moitas soltas: troncos tortos e galhos, com contorno irregular"""
    W = H = 1024; q = random.Random(12); im = Image.new('RGBA', (W * 4, H), (0, 0, 0, 0))
    for cl in range(4):
        c = Image.new('RGBA', (3000, 2200), (0, 0, 0, 0)); d = Pena(c, 988, 1170)
        def br(x, y, a, L, w, n, v):
            if n == 0 or L < 16: return
            for i in range(3): a += q.uniform(-.42, .42); x2, y2 = x + math.cos(a) * L / 3, min(H, y - math.sin(a) * L / 3); d.line([(x, y), (x2, y2)], fill=(v, int(v * .93), int(v * .98), 255), width=max(7, int(w * (1 - i * .16)))); x, y = x2, y2
            for k in range(q.choice((2, 2, 3))): br(x, y, a + q.uniform(-1., 1.), L * q.uniform(.55, .8), w * .6, n - 1, v)
            if n <= 2:
                for k in range(2): r = q.uniform(14, 40); u = int(v * q.uniform(.7, 1.1)); d.polygon([(x + math.cos(t) * r * q.uniform(.5, 1.1) + q.uniform(-20, 20), y + math.sin(t) * r * q.uniform(.4, .9)) for t in np.arange(7) * .9], fill=(int(u * .95), u, int(u * .82), 255))
        for i in range(5): t = (i + .5 + q.uniform(-.3, .3)) / 5; v = q.randint(46, 92); br(W * (.14 + .72 * t), H, 1.57 + (.5 - t) * .3 + q.uniform(-.2, .2), H * q.uniform(.24, .42) * (1.15 - 1.1 * abs(t - .5)), q.uniform(28, 62), 6, v)
        for i in range(44):
            x = W * q.gauss(.5, .22); v = q.randint(34, 62); h = q.uniform(50, 210) * max(.25, 1 - abs(x / W - .5) * 1.5); d.polygon([(x - 16, H), (x + 16, H), (x + q.uniform(-40, 40), H - h)], fill=(v, int(v * 1.12), int(v * .9), 255))
        im.paste(encaixa(c, W, H, .03), (cl * W, 0))
    _png(im, 't_cou_fundo', 2048, 512, 32)
if os.environ.get('TEX') or not all(os.path.exists(os.path.join(OUT, f't_cou_{n}')) for n in ('mata.jpg', 'trilha.jpg', 'casca.jpg', 'couro.jpg', 'carne.jpg', 'agua.jpg', 'placas.png', 'folhas.png', 'fundo.png')): texturas(); print('## texturas prontas')
if os.environ.get('SO_TEX'): sys.exit()
# ================================================================== traçado
"""Do sul para o norte: estrada, clareira dos laços, canil, cornija da ravina, ponte (desvio), acampamento, vau, círculo de Montaria, saída.
Trilha de luz quente = caminho do Barão. Luz verde = lugar baixo, escondido ou proibido."""
PONTE, CIRCULO = (-24., 24.5), (0., 64.)
rota = lambda r, *p: [(a, b, r) for a, b in zip(p[:-1], p[1:])]; disco = lambda x, y, r: [((x, y), (x, y), r)]
ESTRADA = [(20, -93), (20, -84), (17, -76), (9, -69), (0, -64), (-6, -57), (-7, -49)]
VALETA = [(15.5, -76), (4, -79.5), (-8, -78), (-17, -70), (-20, -58), (-18, -47)]
CORNIJA = [(-27, 6), (-16, 8), (-5, 9.4), (5, 8), (13, 6)]
ATALHO = [(26, -1), (31, -10), (36, -24), (33, -40), (36, -54), (32, -65), (28.5, -74), (22, -82)]
VAU = [(18, 12), (16, 22), (11, 31), (6, 40), (1.2, 46.5)]
LIVRE = (rota(3., *ESTRADA) + disco(2, -61.5, 6.4) + rota(1.75, *VALETA) + rota(1.55, (-17, -70), (-25, -74), (-30, -73)) + disco(-33, -72, 3.7)
    + disco(-14, -38, 10.5) + disco(-20, -33, 9.5) + disco(-9, -44, 6) + rota(1.8, (-7, -48), (1, -43), (3, -35), (-2, -27), (-7, -25.2)) + rota(2.7, (-18, -25.2), (-7, -25.2))
    + rota(2.8, (-27, -32), (-34, -26), (-38, -19)) + disco(-42, -8, 11) + disco(-40, -14, 7.5) + disco(-36, -2, 5.6) + rota(1.75, (-33, -26), (-27.5, -19), (-26, -8), (-27, 3)) + rota(2.6, (-36, -2), (-27, 6))
    + disco(-27, 6, 3.6) + rota(2.9, *CORNIJA) + rota(2.4, (-26, 6), (-24, 12)) + rota(1.9, (-24, 10), (-24, 40)) + disco(*PONTE, 5.1) + rota(2.3, (-24, 38), (-28, 45)) + disco(-33, 50, 6.2) + rota(1.9, (-27, 44), (-20.5, 51), (-18, 58)) + disco(-17.8, 59, 2.4)
    + disco(20, 4, 10) + disco(27, 7, 8.5) + disco(18, 11, 6) + rota(2.2, (29, 10), (37, 13.4)) + disco(38.5, 14, 3.9) + rota(2.4, *ATALHO) + rota(1.8, (35.4, -28), (43, -32), (50, -37)) + disco(54, -41, 5.2)
    + rota(2.5, *VAU) + rota(2.5, (1.2, 46.5), (0, 50)) + rota(2.2, (0, 49), (0, 54)) + disco(*CIRCULO, 13) + rota(2.4, (0, 74), (0, 87)))
TRILHA = (rota(1.7, (20, -120), *ESTRADA) + rota(.7, *VALETA) + rota(.4, (-17, -70), (-33, -72)) + rota(1.6, (-7, -49), (-10, -43), (-17, -37), (-26, -32), (-34, -26), (-38, -19), (-39, -12)) + disco(-41, -8, 5) + rota(1.5, (-39, -8), (-34, 0), (-27, 6))
    + rota(1.5, *CORNIJA) + rota(1.4, (-26, 6), (-24, 12), (-24, 40), (-28, 45), (-33, 50)) + rota(.6, (-27, 44), (-20.5, 51), (-18, 59)) + rota(1.6, (13, 6), (20, 5)) + disco(20, 5, 4.5) + rota(1.1, (24, 7), (37, 13.4)) + disco(38.5, 14, 2) + rota(1.3, (20, 5), *ATALHO) + rota(.5, (35.4, -28), (43, -32), (54, -41))
    + rota(1.5, (20, 5), *VAU, (0, 50), (0, 64)) + disco(*CIRCULO, 8.5) + rota(1.8, (0, 64), (0, 120)))
COTA = np.array([(20, -93, 0), (17, -78, .3), (9, -69, .8), (0, -64, 1.6), (4, -60, 1.6), (-6, -57, 1.3), (-7, -49, .4), (4, -79.5, -1.2), (-8, -78, -2.), (-17, -70, -2.2), (-20, -58, -1.8), (-18, -48, -.3), (-26, -74, -2.5), (-33, -72, -2.8), (-14, -38, 0), (-20, -33, .2), (-9, -44, .1), (-16, -25, .7), (-8, -25, .7), (1, -43, .9), (3, -35, 1.5), (-2, -27, 1.2), (-30, -29, .7), (-38, -20, 1.3), (-42, -8, 1.6), (-33, 0, 1.9), (-27.5, -19, .9), (-26, -8, 1.4), (-27, 6, 2.2), (-24, 12, 2.2), (-16, 8, 2.0), (-5, 9, 1.5), (5, 8, .9), (13, 6, .6), (20, 4, .5), (27, 7, .5), (18, 11, .4), (38.5, 14, 1.5), (16, 22, .3), (11, 31, .1), (6, 40, .8), (1, 47, 1.7), (0, 64, 2.), (0, 87, 2.8), (-24, 38, 2.2), (-28, 45, 2.6), (-33, 50, 3.), (-20.5, 51, 4.2), (-18, 59, 5.6), (31, -10, 1.1), (36, -24, 2.3), (33, -40, 2.2), (36, -54, 1.2), (32, -65, .6), (28.5, -74, .4), (43, -32, 2.3), (54, -41, 1.6)], float)
RIO = np.array([(-90, 27, 6), (-48, 25, 7), (-24, 24.5, 7.4), (-12, 21.5, 6.2), (-2, 21, 4.8), (5, 25.5, 3.), (11, 31, 2.3), (24, 40, 2.4), (48, 52, 3), (90, 66, 3)], float)
def rio(x, y):
    """distância ao leito e profundidade da ravina no ponto mais próximo"""
    x, y = np.asarray(x, float), np.asarray(y, float); m = np.full(np.shape(x), 1e9); p = np.zeros(np.shape(x))
    for a, b in zip(RIO[:-1], RIO[1:]): bx, by = b[0] - a[0], b[1] - a[1]; t = np.clip(((x - a[0]) * bx + (y - a[1]) * by) / (bx * bx + by * by), 0, 1); d = np.hypot(x - a[0] - bx * t, y - a[1] - by * t); p = np.where(d < m, a[2] + (b[2] - a[2]) * t, p); m = np.minimum(m, d)
    return m, p
JIRAU, RAMPA = (-18.6, -14.6, -27., -23.4), (-14.6, -8.4, -26.4, -24.)       # x0, x1, y0, y1
FASE = ['chao']                                                                # 'alt': inclui ponte, jirau e rampa nas alturas de andar
def cota(x, y):
    f = lambda x, y: (lambda w: (w * COTA[:, 2]).sum(-1) / w.sum(-1))(1 / ((x[..., None] - COTA[:, 0]) ** 2 + (y[..., None] - COTA[:, 1]) ** 2 + 7) ** 2); x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float))
    return f(x, y) if x.size < 4000 else np.concatenate([f(a, b) for a, b in zip(np.array_split(x.ravel(), x.size // 4000 + 1), np.array_split(y.ravel(), x.size // 4000 + 1))]).reshape(x.shape)
def tabuleiro(y): t = np.clip((y - 11.5) / 26., 0, 1); return 2.2 + .55 * np.sin(math.pi * t)
def relevo_coutada(x, y, _):
    p = np.stack([x * .13, y * .13, 0 * x], -1); d = dist(x, y); ds, pr = rio(x, y); e = np.maximum(0, d - .35); livre_rio = sm(6.5, 11.5, ds); plano = sm(-.8, 2., pathd(x, y))
    z = cota(x, y) + (fbm(p * 1.7 + 3, 3) - .5) * (.28 + .5 * plano) + 6. * np.exp(-((x - 8) ** 2 + (y + 15) ** 2) / 72.) * sm(0, 5, d)
    z = z + np.minimum(e * .95, 1.3 + 2.9 * fbm(p * .9 + 30, 3)) * (.6 + .85 * fbm(p * 2.6 + 9, 3)) * (.12 + .88 * livre_rio) + sm(9, 42, d) * 9 * (.5 + fbm(p * .35 + 5, 3))
    rc = np.hypot(x - CIRCULO[0], y - CIRCULO[1]); z = mix(z, 2. + (fbm(p * 2 + 3, 3) - .5) * .22, sm(14.5, 12., rc)); z = z - pr * (1 - sm(1.8, 6.4 + .36 * pr, ds)) * (.9 + .2 * fbm(p * 2.4, 2))
    if FASE[0] == 'alt':
        na = ((np.abs(x - PONTE[0]) < 3.3) & (y > 11.4) & (y < 37.6)) | (np.hypot(x - PONTE[0], y - PONTE[1]) < 6.6); z = np.where(na, tabuleiro(y), z)
        a, b, c, e_ = JIRAU; q = (x > a - .6) & (x < b + .4) & (y > c - .6) & (y < e_ + .6); z = np.where(q, ZJ, z); a, b, c, e_ = RAMPA; q = (x >= a + .4) & (x < b + .1) & (y > c - .6) & (y < e_ + .6); z = np.where(q, np.maximum(z, ZJ + (z - ZJ) * np.clip((x - a) / (b - a), 0, 1)), z)
    return z
ZJ = 3.15
# versões vetorizadas das medidas de cena.py (este mapa tem mais de cem cápsulas e milhares de consultas)
_cap = {}
def _caps_rapido(l, x, y):
    k = id(l); 
    if k not in _cap or _cap[k][0] != len(l): a = np.array([(*p, *q, r) for p, q, r in l], float); _cap[k] = (len(l), a[:, 0], a[:, 1], a[:, 2] - a[:, 0], a[:, 3] - a[:, 1], a[:, 4])
    _, ax, ay, bx, by, r = _cap[k]; q = bx * bx + by * by; q2 = np.where(q > 0, q, 1.)
    def um(x, y): x, y = x[..., None] - ax, y[..., None] - ay; t = np.where(q > 0, np.clip((x * bx + y * by) / q2, 0, 1), 0); return (np.hypot(x - bx * t, y - by * t) - r).min(-1)
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); return um(x, y) if x.ndim < 1 or x.size < 4000 else np.concatenate([um(a, b) for a, b in zip(np.array_split(x.ravel(), x.size // 4000 + 1), np.array_split(y.ravel(), x.size // 4000 + 1))]).reshape(x.shape)
cena._caps = _caps_rapido
def hgt(x, y): return relevo_coutada(np.asarray(x, float), np.asarray(y, float), 0)
cena.hgt = hgt
define(LIVRE, TRILHA, lim=(-62, 64, -97, 92))
D1 = lambda x, y: float(dist(np.array(x), np.array(y))); T1 = lambda x, y: float(pathd(np.array(x), np.array(y)))
def malha_chao():
    """chão com pontos densos onde se anda e ralos na mata"""
    from scipy.spatial import Delaunay
    q = np.random.default_rng(3); P = []; x0, x1, y0, y1 = CFG['lim']
    def camada(passo, ok, borda=0.):
        ys = np.arange(y0 - borda, y1 + borda, passo * .87); 
        for j, y in enumerate(ys): xs = np.arange(x0 - borda, x1 + borda, passo) + (j % 2) * passo / 2; xs = xs + q.uniform(-.14, .14, len(xs)) * passo; yy = np.full(len(xs), y) + q.uniform(-.14, .14, len(xs)) * passo; k = ok(xs, yy); P.append(np.stack([xs[k], yy[k]], -1))
    perto = lambda x, y: (dist(x, y) < 1.7) | ((rio(x, y)[0] < 8.5) & (dist(x, y) < 11)); medio = lambda x, y: (dist(x, y) < 6.5) | (rio(x, y)[0] < 9) & (dist(x, y) < 24)
    camada(1.85, perto); camada(3.3, lambda x, y: ~perto(x, y) & medio(x, y)); camada(6.6, lambda x, y: ~medio(x, y) & (dist(x, y) < 22)); camada(19, lambda x, y: ~medio(x, y) & (dist(x, y) >= 22), 95.)
    P = np.concatenate(P); X, Y = P[:, 0], P[:, 1]; Z = hgt(X, Y); f = [list(map(int, t)) for t in Delaunay(P).simplices]; f = [t if np.cross(P[t[1]] - P[t[0]], P[t[2]] - P[t[0]]) > 0 else t[::-1] for t in f]
    f = [t for t in f if max(np.hypot(*(P[t[i]] - P[t[i - 1]])) for i in range(3)) < 50]; w = sm(.9, -.6, pathd(X, Y) + (fbm(np.stack([X * .8, Y * .8, 0 * X], -1), 3) - .5) * 2.4); add('chao_cou', np.stack([X, Y, Z], -1), f, [[(X[i] * .21, Y[i] * .21) for i in t] for t in f], 180, w)
# ================================================================== árvores
FOL = {'galho': (0, .25), 'samambaia': (.25, .5), 'cipo': (.5, .75), 'espinho': (.75, 1.)}
def carta(qual, b, lado, sobe):
    """folha solta: b é o meio da base; cipó pendura para baixo"""
    u0, u1 = FOL[qual]; b, lado, sobe = V(*b), V(*lado) * .5, V(*sobe); add('folhas', [b - lado, b + lado, b + lado + sobe, b - lado + sobe], [[0, 1, 2, 3]], [[(u0 + .004, .01), (u1 - .004, .01), (u1 - .004, .99), (u0 + .004, .99)]], 180)
def cipo(p, L, w=1.3, a=0.): lado = V(math.cos(a), math.sin(a), 0) * w; carta('cipo', (p[0], p[1], p[2] - L), lado, (0, 0, L))
def galho(q, p, d, L, r, n, lod, mole=.42, fol=1.):
    """galho com cotovelos: vira garra na ponta"""
    pts = [(tuple(p), r, r)]; c, dd = V(*p), V(*d); S = 3 if n > 1 and not lod else 2; ang = q.uniform(0, 6.28)
    for i in range(S): dd = dd + V(math.cos(ang), math.sin(ang), q.uniform(-.1, .55)) * mole; ang += q.choice((2.1, 2.7, -2.4)); dd /= np.linalg.norm(dd); c = c + dd * L / S; k = 0 if i == S - 1 else 1 - (i + 1) / (S + .35); pts.append((tuple(c), r * k, r * k))
    part('cou_casca', loft('g', pts, n=4 if r > .3 and not lod else 3), .5, ang=80)
    if n > 1:
        for k in range(q.choice((1, 2)) if not lod else 0): i = q.randint(1, S - 1); a = q.uniform(0, 6.28); nd = dd * .5 + V(math.cos(a), math.sin(a), q.uniform(-.1, .5)); galho(q, pts[i][0], nd / np.linalg.norm(nd), L * q.uniform(.5, .72), max(pts[i][1], r * .3) * .72 + .01, n - 1, lod, mole, fol)
    if fol and (n == 1 or lod): s = L * q.uniform(.8, 1.15) * (1.25 if lod else 1); a = q.uniform(0, 3.14); carta('galho', pts[-2][0], V(math.cos(a), math.sin(a), 0) * s * 1.05, dd * s * 1.05)
    return pts
def arvore(x, y, h, seed, r=.42, lod=0, col_=True, inclina=None, brasa=None, cip=.5, z=None, m='cou_casca', giro=.42):
    """árvore torcida. lod 0: perto do jogador; 1: na beira. inclina: (dx, dy) para onde o tronco pende. brasa: ângulo do brasão queimado na casca"""
    q = random.Random(seed); z = Hh(x, y) - .3 if z is None else z; ph = q.uniform(0, 6.28); S = 4 if not lod else 2; n = 6 if not lod else 4; inc = V(*(inclina or (q.uniform(-.22, .22), q.uniform(-.22, .22))), 0); d = V(0, 0, 1.) + inc; d /= np.linalg.norm(d); c = V(x, y, z); H = h * .56
    pts = [((x, y, z), r * 1.75, r * 1.75, (0, 0, 1)), ((x, y, z + r * 1.3), r * 1.12, r * 1.12, (0, 0, 1))]; c = V(x, y, z + r * 1.3); eixo = [c]
    for i in range(S): a = ph + i * 1.95; dd = d + V(math.cos(a), math.sin(a), 0) * giro; dd /= np.linalg.norm(dd); c = c + dd * H / S; t = (i + 1) / S; k = r * (1 - .5 * t) * (1 + .13 * (-1) ** i); pts.append((tuple(c), k, k * .86)); eixo.append(c)
    pts.append((tuple(c + dd * r * .8), 0, 0)); part(m, loft('t', pts, n=n, shape=(lambda u, v: 1 + .2 * math.sin(2 * math.pi * (3 * u + 1.3 * v) + ph)) if not lod else None), .42, ang=80)
    for k in range(3):                # galhos grossos no alto
        i = S - (k % 2) - (1 if k > 2 else 0); a = ph + k * 2.1 + q.uniform(-.4, .4); up = q.uniform(.25, .9); nd = V(math.cos(a), math.sin(a), up) + inc * .8; galho(q, eixo[i], nd / np.linalg.norm(nd), h * q.uniform(.34, .5), r * (1 - .5 * i / S) * .62, 2, lod)
    for k in range(3 if not lod else 2):                # raiz
        a = ph + k * 6.28 / (3 if not lod else 2) + q.uniform(-.3, .3); R1, R2 = r * 1.9, r * q.uniform(3.2, 4.6); part(m, loft('rz', [((x + math.cos(a) * r * .7, y + math.sin(a) * r * .7, z + r * 1.7), r * .5, r * .5), ((x + math.cos(a) * R1, y + math.sin(a) * R1, z + .3 + r * .35), r * .34, r * .34), ((x + math.cos(a + .3) * R2, y + math.sin(a + .3) * R2, z + .05), 0, 0)][:: 1 if not lod else 2], n=3), .6, ang=80)
    if cip:
        for k in range(3 if not lod else 1):
            if q.random() < cip: a = q.uniform(0, 6.28); e = eixo[-1] + V(math.cos(a), math.sin(a), .1) * h * q.uniform(.12, .3); cipo(e, h * q.uniform(.2, .36), q.uniform(1., 1.9), q.uniform(0, 3.14))
    if brasa is not None: a = rad(brasa); i = 1; o = eixo[1] * .55 + eixo[0] * .45; zz = z + 1.75; o = eixo[0] + (eixo[1] - eixo[0]) * min(1, (zz - eixo[0][2]) / max(.2, eixo[1][2] - eixo[0][2])); quadro('brasa', o + V(math.cos(a), math.sin(a), 0) * r * 1.24, a, .62, .62)
    if col_: col(x, y, r * 1.15 + .3)
    return eixo
# ================================================================== placas e adereços
ATLAS = dict(aviso=(0, 0, 1024, 222), ladrao=(0, 232, 512, 412), pavilhao=(520, 232, 1024, 412), canil=(420, 742, 1024, 872), corre=(420, 884, 1024, 1018), estandarte=(0, 420, 408, 1024), brasa=(420, 426, 728, 734), giz=(780, 430, 970, 735))
def quadro(qual, c, a, w, h, roda=0., pende=0.):
    """retângulo do atlas virado para o ângulo a (radianos no plano)"""
    x0, y0, x1, y1 = [v / 1024 for v in ATLAS[qual]]; f = V(math.cos(a), math.sin(a), 0); l = V(-f[1], f[0], 0); u = V(0, 0, 1) + f * pende; ca, sa = math.cos(rad(roda)), math.sin(rad(roda)); l, u = l * ca + u * sa, u * ca - l * sa; c = V(*c); l, u = l * w / 2, u * h / 2
    add('cou_placas', [c - l - u, c + l - u, c + l + u, c - l + u], [[0, 1, 2, 3]], [[(x0, 1 - y1), (x1, 1 - y1), (x1, 1 - y0), (x0, 1 - y0)]], 30)
def corda(pts, r=.022, m='cou_corda', n=3): part(m, loft('c', [(tuple(p), r, r) for p in pts], n=n), 1.5, ang=80)
def fuste(m, p, sc, at=(0, 0, 0), ang=45):
    """como part(), com o veio da madeira correndo ao longo da peça"""
    add(m, p.v + V(*at), p.f, [[(b * p.size[1] * sc, a * p.size[0] * sc) if m == 'madeira' else (a * p.size[0] * sc, b * p.size[1] * sc) for a, b in u] for u in p.uv], ang)
def tora(a, b, r=.16, m='cou_casca', n=6, colide=False, pontas=True):
    a, b = V(*a), V(*b); d = (b - a) / np.linalg.norm(b - a); c = [(tuple(a), r, r)] + ([(tuple((a + b) / 2 + V(0, 0, r * .12)), r * .94, r * .94)] if r > .3 else []) + [(tuple(b), r * .86, r * .86)]; n = 3 if r < .06 else n; pontas = pontas and r > .1; fuste(m, loft('t', ([(tuple(a - d * .02), 0, 0)] if pontas else []) + c + ([(tuple(b + d * .02), 0, 0)] if pontas else []), n=n), .6, ang=50)
    if colide: seg(a[:2], b[:2], r + .32)
def estaca(x, y, h, r=.09, tilt=(0, 0), m='madeira', z=None, ponta=True):
    z = Hh(x, y) - .2 if z is None else z; M = eul(*tilt, R.uniform(0, 90)); L = [((0, 0, 0), r, r), ((0, 0, h - r * 3), r * .9, r * .9), ((0, 0, h), 0, 0)]; p = loft('e', L, n=4); p.v = p.v @ M.T; fuste(m, p, .8, (x, y, z), 50)
def cerca(pts, h=1.15, colide=True, falha=.12):
    """cerca de varas, torta, com paus caídos"""
    for a, b in zip(pts[:-1], pts[1:]):
        a, b = V(*a), V(*b); L = np.linalg.norm(b - a); n = max(1, round(L / 2.3)); P = [a + (b - a) * i / n for i in range(n + 1)]; T = [R.uniform(-.07, .07) for _ in P]
        for i, p in enumerate(P): estaca(p[0], p[1], h + R.uniform(.1, .35), .085, (R.uniform(-9, 9), R.uniform(-9, 9)))
        for p, q in zip(P[:-1], P[1:]):
            for k in (.42, .9):
                if R.random() < falha: q2 = p + (q - p) * .9; tora((*p, Hh(*p) + h * k), (*q2, Hh(*q2) + .05), .05, 'madeira', 4, pontas=False); continue
                tora((*p, Hh(*p) + h * k + R.uniform(-.08, .08)), (*q, Hh(*q) + h * k + R.uniform(-.08, .08)), .052, 'madeira', 4, pontas=False)
        if colide: seg(a, b, .42)
def palicada(pts, h=2.4, passo=.42, colide=True, fora=8):
    for a, b in zip(pts[:-1], pts[1:]):
        a, b = V(*a), V(*b); L = np.linalg.norm(b - a); n = max(1, round(L / passo))
        for i in range(n):
            if R.random() < .06: continue
            p = a + (b - a) * (i + .5) / n; estaca(p[0] + R.uniform(-.05, .05), p[1] + R.uniform(-.05, .05), h * R.uniform(.82, 1.1), .15, (R.uniform(-fora, fora), R.uniform(-fora, fora)), 'cou_casca')
        if colide: seg(a, b, .5)
def pedregulho(x, y, s, rot=None, m='musgo', colide=True, afunda=.12):
    k = R.uniform(0, 9); part(m, loft('r', [((0, 0, -.15 * s), s * .9, s * .75, (0, 0, 1)), ((0, 0, s * .35), s, s * .85, (.1, 0, 1)), ((.1 * s, 0, s * .85), s * .62, s * .55, (0, 0, 1)), ((.12 * s, 0, s * 1.05), 0, 0)], n=6, shape=lambda u, v: 1 + .2 * math.sin(u * 17 + k)), .5, (x, y, Hh(x, y) - afunda * s), R.uniform(0, 360) if rot is None else rot, 32)
    if colide: col(x, y, s * .85 + .3)
def cru(m, p, at, rot=0., ang=60): M = eul(0, 0, rot); add(m, p.v @ M.T + V(*at), p.f, p.uv, ang)     # peça com a UV inteira da textura
def carcaca(x, y, z, rot=0, s=1.):
    """veado pendurado pelas pernas de trás, aberto na frente. z = altura do gancho"""
    c = loft('b', [((0, 0, -1.95), .0, .0), ((0, -.02, -1.72), .10, .13), ((0, .02, -1.45), .11, .14), ((0, 0, -1.15), .25, .30), ((0, .02, -.62), .16, .17), ((0, 0, -.38), .21, .2), ((0, 0, -.12), 0, 0)], n=6); c.v *= s; cru('cou_carne', c, (x, y, z), rot)
    for k in (-1, 1): 
        for L in ([((k * .1, 0, -.32), .075, .075), ((k * .17, .02, -.05), .035, .035), ((k * .1, 0, .06), .03, .03)], [((k * .12, -.12, -1.3), .06, .06), ((k * .2, -.24, -1.52), .035, .035), ((k * .16, -.3, -1.82), .02, .02)]): p = loft('p', L, n=3); p.v *= s; part('cou_couro', p, 1.2, (x, y, z), rot, 80)
        g = loft('ch', [((k * .05, .03, -1.84), .03, .03), ((k * .24, .06, -2.02), .02, .02), ((k * .3, -.05, -2.28), 0, 0)], n=3); g.v *= s; part('cou_osso', g, 1.2, (x, y, z), rot, 80)
    corda([(x, y, z - .02), (x, y, z + .5)], .02)
def cavalete(x, y, rot, L=2.8, h=2.7, n=2, colide=True):
    """armação de pendurar caça"""
    M = eul(0, 0, rot); g = lambda a, b, c: tuple(M @ V(a, b, c) + V(x, y, Hh(x, y)))
    for s in (-1, 1): tora(g(s * L / 2 - .1, -.55, -.15), g(s * L / 2 + .05, .06, h + .2), .07, 'madeira', 4); tora(g(s * L / 2 - .1, .55, -.15), g(s * L / 2 + .05, -.06, h + .2), .07, 'madeira', 4)
    tora(g(-L / 2 - .3, 0, h), g(L / 2 + .3, 0, h), .08, 'madeira', 5)
    for i in range(n): p = g((i - (n - 1) / 2) * L / max(n, 1.6), 0, h - .42); carcaca(*p, rot + R.uniform(-50, 50), R.uniform(.9, 1.1))
    if colide: a, b = g(-L / 2, 0, 0), g(L / 2, 0, 0); seg(a[:2], b[:2], .55)
def galhada(x, y, z, rot, s=1., m='cou_osso'):
    """caveira de veado. rot 0 olha para -Y"""
    M = eul(0, 0, rot); L = [loft('cr', [((0, .1, .02), .0, .0), ((0, .08, .02), .13, .12), ((0, -.1, 0), .12, .11), ((0, -.3, -.1), .055, .06), ((0, -.42, -.15), .04, .04), ((0, -.43, -.15), 0, 0)], n=5)]
    for k in (-1, 1): L += [loft('a', [((k * .08, .06, .1), .03, .03), ((k * .34, .16, .38), .026, .026), ((k * .46, .05, .74), .018, .018), ((k * .34, -.05, 1.02), 0, 0)], n=3), loft('b', [((k * .34, .16, .38), .02, .02), ((k * .30, -.12, .62), 0, 0)], n=3), loft('c', [((k * .45, .06, .72), .018, .018), ((k * .66, -.05, .95), 0, 0)], n=3)]
    for p in L: p.v = p.v * s @ M.T; part(m, p, 1.4, (x, y, z), 0, 70)
def cabeca_javali(x, y, z, rot, s=1., m='pedra'):
    M = eul(0, 0, rot); L = [(m, loft('c', [((0, .35, 0), 0, 0), ((0, .33, 0), .33, .38), ((0, .05, .04), .36, .40), ((0, -.3, -.04), .24, .26), ((0, -.62, -.14), .14, .14), ((0, -.7, -.15), .15, .13), ((0, -.71, -.15), 0, 0)], n=7))]
    for k in (-1, 1): L += [(m, loft('o', [((k * .2, .05, .3), .10, .05), ((k * .34, .12, .66), 0, 0)], n=3)), ('cou_ouro', loft('p', [((k * .12, -.5, -.22), .045, .045), ((k * .27, -.62, -.06), .035, .035), ((k * .24, -.6, .16), 0, 0)], n=4))]
    for a, p in L: p.v = p.v * s @ M.T; part(a, p, .9, (x, y, z), 0, 50)
def placa(x, y, rot, qual, w=2.2, h=None, alt=1.45, postes=2):
    """tábua de aviso em estacas; rot em graus, 0 virada para -Y"""
    r = ATLAS[qual]; h = h or w * (r[3] - r[1]) / (r[2] - r[0]); a = rad(rot - 90); f = V(math.cos(a), math.sin(a)); l = V(-f[1], f[0]); z = Hh(x, y); t = R.uniform(-4, 4)
    for s in ((-1, 1) if postes == 2 else (0,)): p = V(x, y) + l * s * w * .36 - f * .08; estaca(p[0], p[1], alt + h + .35, .075, (R.uniform(-4, 4), R.uniform(-4, 4))); col(p[0], p[1], .38)
    box('madeira', (x, y, z + alt), (w * .97, .05, h * .92), rot, (0, 0)); quadro(qual, (x + f[0] * .04, y + f[1] * .04, z + alt + h * .46), a, w, h * 1.02, t * .3)
def velas(x, y, z=None, n=4, cor=(.3, 1., .55), k=.8, r=5., esp=.24):
    """velas com a cor pedida; só a primeira ilumina"""
    z = Hh(x, y) if z is None else z
    for i in range(n): a = R.uniform(0, 6.28); d = R.uniform(.05, esp); h = R.uniform(.1, .32); X, Y = x + math.cos(a) * d, y + math.sin(a) * d; part('vela', loft('v', [((0, 0, 0), .05, .05), ((0, 0, h), .032, .032), ((0, 0, h + .004), 0, 0)], n=4), 1., (X, Y, z - .02), 0, 60); luz(X, Y, z + h + .07, cor, r, k if i == 0 else 0, 'vela', .17)
def cogumelos(x, y, n=5, k=.55, alt=None):
    """cogumelo que brilha verde: marca de lugar escondido"""
    for i in range(n): a = R.uniform(0, 6.28); d = R.uniform(0, .55); X, Y = x + math.cos(a) * d, y + math.sin(a) * d; h = R.uniform(.08, .26); z = Hh(X, Y) - .03; part('vela', loft('p', [((0, 0, 0), .025, .025), ((0, 0, h), .02, .02)], n=3), 1, (X, Y, z)); part('cou_brilho', lathe('c', [(h * .75, h - .02), (0, h + .11)], n=5), 1, (X, Y, z), 0, 80)
    if k: luz(x, y, Hh(x, y) + .5, (.12, 1., .48), 5.5, k, 'verde', 0)
def lanterna_pendurada(p, L=1.2, c=(1., .42, .12), k=1.3, r=8.):
    """gaiola de ferro com fogo, pendurada num galho: marca o caminho"""
    x, y, z = p; corda([(x, y, z), (x + .03, y, z - L)], .018, 'ferro'); z -= L; part('ferro', lathe('l', [(0, .12), (.2, 0), (.2, -.05), (.13, -.06)], n=6), 1., (x, y, z), 0, 40); part('ferro', lathe('f', [(.13, -.44), (.17, -.42), (.12, -.52), (0, -.55)], n=6), 1., (x, y, z), 0, 40)
    for a in range(4): b = a * 1.57; tora((x + math.cos(b) * .15, y + math.sin(b) * .15, z - .05), (x + math.cos(b) * .15, y + math.sin(b) * .15, z - .43), .012, 'ferro', 3, pontas=False)
    luz(x, y, z - .34, c, r, k, 'fogo', .34)
def estandarte(x, y, rot, h=3.9, w=1.25):
    """mastro com o pano do Barão"""
    z = Hh(x, y); a = rad(rot - 90); f = V(math.cos(a), math.sin(a)); l = V(-f[1], f[0]); estaca(x, y, h + .5, .07, (R.uniform(-3, 3), R.uniform(-3, 3))); q = V(x, y) + f * .1; tora((*(q - l * w * .56), z + h), (*(q + l * w * .56), z + h + .04), .04, 'madeira', 4); quadro('estandarte', (*(q + f * .04), z + h - w * .78), a, w, w * 1.5, 0, .04); col(x, y, .4)
def ossos(x, y, n=7, r=.7):
    for i in range(n): a = R.uniform(0, 6.28); d = R.uniform(0, r); X, Y = x + math.cos(a) * d, y + math.sin(a) * d; b = R.uniform(0, 6.28); L = R.uniform(.18, .42); z = Hh(X, Y) + .03; tora((X, Y, z), (X + math.cos(b) * L, Y + math.sin(b) * L, z + R.uniform(0, .12)), .026, 'cou_osso', 3, pontas=False)
def barraca(x, y, rot, L=3.2, w=2.7, h=2.15, colide=True):
    """tenda de couro costurado, aberta na frente (-Y local)"""
    M = eul(0, 0, rot); g = lambda a, b, c: tuple(M @ V(a, b, c) + V(x, y, Hh(x, y))); n = 4
    for s in (-1, 1):
        v = []; uv = []; f = []
        for j in range(n + 1):
            t = j / n; b = -L / 2 + L * t; cai = .16 * math.sin(math.pi * t)
            for i, (k, c) in enumerate(((0, h - cai), (.36, h * .56 - cai * .5), (1, -.12))): v.append(g(s * w / 2 * k, b, c)); uv.append((t * L * .45, i * .62))
        for j in range(n):
            for i in range(2): q = [j * 3 + i, j * 3 + i + 1, j * 3 + i + 4, j * 3 + i + 3]; f.append(q if s < 0 else q[::-1])
        add('cou_couro', v, f, [[uv[i] for i in q] for q in f], 80)
    v = [g(-w / 2, L / 2, -.1), g(w / 2, L / 2, -.1), g(0, L / 2, h)]; add('cou_couro', v, [[0, 1, 2]], [[(0, 0), (1.2, 0), (.6, .95)]], 30); v = [g(0, -L / 2, h - .02), g(-w * .5, -L / 2, -.1), g(-w * .22, -L / 2 - .25, -.1)]; add('cou_couro', v, [[0, 1, 2]], [[(.5, 1), (0, 0), (.4, 0)]], 30)
    for b in (-L / 2 - .05, L / 2 + .02): tora(g(-.18, b, -.2), g(.06, b, h + .35), .05, 'madeira', 4); tora(g(.18, b, -.2), g(-.06, b, h + .35), .05, 'madeira', 4)
    tora(g(0, -L / 2 - .2, h + .02), g(0, L / 2 + .2, h + .02), .05, 'madeira', 4)
    if colide: a, b = g(-w * .42, L / 2, 0), g(-w * .42, -L / 2, 0); seg(a[:2], b[:2], .5); a, b2 = g(w * .42, L / 2, 0), g(w * .42, -L / 2, 0); seg(a[:2], b2[:2], .5); a, b = g(-w * .42, L / 2, 0), g(w * .42, L / 2, 0); seg(a[:2], b[:2], .5); c = g(0, .3, 0); col(c[0], c[1], w * .42)
def fogueira(x, y, r=.8, k=1.7):
    z = Hh(x, y)
    for i in range(8): a = i * .785 + R.uniform(-.1, .1); pedregulho(x + math.cos(a) * r, y + math.sin(a) * r, R.uniform(.16, .25), colide=False, m='pedra')
    for i in range(5): a = i * 1.26; tora((x + math.cos(a) * r * .8, y + math.sin(a) * r * .8, z + .05), (x + math.cos(a + .3) * .08, y + math.sin(a + .3) * .08, z + .42), .07, 'cou_casca', 5)
    luz(x, y, z + .45, (1., .42, .12), 11, k, 'fogo', .95); luz(x + .25, y + .1, z + .3, (1., .42, .12), 5, 0, 'fogo', .6); luz(x - .22, y - .12, z + .3, (1., .42, .12), 5, 0, 'fogo', .55); col(x, y, r + .35)
def feixe(x, y, z, rot, L=1.3, n=7, r=.2):
    """feixe de lenha amarrado"""
    M = eul(0, 0, rot)
    for i in range(n): a = i * 6.28 / (n - 1); k = r if i else 0; o = V(0, math.cos(a) * k, math.sin(a) * k + r + .06); p, q = M @ (o + V(-L / 2 + R.uniform(-.12, .12), 0, 0)), M @ (o + V(L / 2 + R.uniform(-.12, .12), 0, 0)); tora(p + V(x, y, z), q + V(x, y, z), .07, 'cou_casca', 4)
    p = loft('am', [((0, 0, r + .06), 0, 0)] * 0 + [((-.07, 0, r + .06), r + .1, r + .1, (1, 0, 0)), ((.07, 0, r + .06), r + .1, r + .1, (1, 0, 0))], n=7, front=(0, 0, 1)); part('cou_corda', p, 1.2, (x, y, z), rot, 60)
def barril(x, y, r=.4): z = Hh(x, y) - .05; part('madeira', lathe('barril', [(r * .8, 0), (r * 1.04, .4), (r * 1.0, .7), (r * .8, 1.), (0, .97)], n=8), 1.1, (x, y, z), R.uniform(0, 90), 40); part('ferro', loft('aro', [((0, 0, .28), r * 1.03, r * 1.03), ((0, 0, .36), r * 1.05, r * 1.05)], n=8), 1, (x, y, z)); col(x, y, r + .3)
def lancas(x, y, rot, n=4):
    """cavalete de lanças de cruzeta"""
    M = eul(0, 0, rot); g = lambda a, b, c: tuple(M @ V(a, b, c) + V(x, y, Hh(x, y))); tora(g(-.9, 0, 1.05), g(.9, 0, 1.05), .05, 'madeira', 4); [estaca(*g(s * .85, .05, 0)[:2], 1.25, .06) for s in (-1, 1)]
    for i in range(n): a = -.66 + i * 1.32 / (n - 1); b, c = V(*g(a, -.35, -.05)), V(*g(a + R.uniform(-.1, .1), .22, 2.35)); tora(b, c, .028, 'madeira', 4, pontas=False); d = (c - b) / np.linalg.norm(c - b); part('ferro', loft('l', [(tuple(c - d * .05), .05, .03), (tuple(c + d * .12), .085, .02), (tuple(c + d * .5), 0, 0)], n=4), 1, ang=30); m = c - d * .05; l = M @ V(.17, 0, 0); tora(m - l, m + l, .02, 'ferro', 3, pontas=False)
    a, b = g(-.9, 0, 0), g(.9, 0, 0); seg(a[:2], b[:2], .5)
def brazier(x, y, h=1.3, c=(1., .42, .12), k=1.5, r=8.5):
    """braseiro de três pernas, com cesto de ferro"""
    z = Hh(x, y) - .1; part('ferro', loft('p', [((0, 0, h * .62), 0, 0), ((0, 0, h * .7), .17, .17), ((0, 0, h), .3, .3), ((0, 0, h - .06), .2, .2)], n=6), 1., (x, y, z), 0, 50); luz(x, y, z + h + .22, c, r, k, 'fogo', .75); col(x, y, .4)
    for i in range(3): a = i * 2.094; tora((x + math.cos(a) * .32, y + math.sin(a) * .32, z), (x - math.cos(a) * .1, y - math.sin(a) * .1, z + h * .78), .035, 'ferro', 3)
# ================================================================== lugares
CONTA = {}
def mede(nome):
    """soma os triângulos que cada tipo de peça gasta (só para o relatório da montagem)"""
    f = globals()[nome]
    def g(*a, **k):
        t = lambda: sum(len(q) - 2 for m in G.values() for q in m['f'][n0.get(id(m), 0):]); n0 = {id(m): len(m['f']) for m in G.values()}; r = f(*a, **k); c = CONTA.setdefault(nome, [0, 0]); c[0] += 1; c[1] += t(); return r
    globals()[nome] = g
if os.environ.get('CONTA'): [mede(n) for n in ('arvore', 'galho', 'tora', 'estaca', 'cerca', 'carcaca', 'brazier', 'pedregulho', 'ossos', 'velas', 'tuft', 'corda', 'cogumelos', 'lanterna_pendurada', 'feixe', 'wall', 'carta', 'tower', 'box', 'column')]
malha_chao(); QUENTE = (1., .42, .12); VERDE = (.12, 1., .48); on = lambda a, b, t: tuple(V(*a) + (V(*b) - V(*a)) * t)
# ---------------- água da ravina
pts = [p for a, b in zip(RIO[1:-2], RIO[2:-1]) for p in [V(*a[:2]) + (V(*b[:2]) - V(*a[:2])) * t for t in np.arange(0, 1, 4 / np.hypot(*(b - a)[:2]))]] + [RIO[-2][:2]]; vs, uv = [], []
for i, p in enumerate(pts):
    d = V(*pts[min(i + 1, len(pts) - 1)]) - V(*pts[max(i - 1, 0)]); d /= np.linalg.norm(d); nr = V(-d[1], d[0]); z = min(Hh(*(p + nr * k)) for k in (-1, 0, 1)) + .42
    for k in (-3.4, 3.4): vs.append((*(p + nr * k), z)); uv.append((k * .16, i * .62))
add('cou_agua', vs, [[i * 2 + 1, i * 2, i * 2 + 2, i * 2 + 3] for i in range(len(pts) - 1)], [[uv[j] for j in (i * 2 + 1, i * 2, i * 2 + 2, i * 2 + 3)] for i in range(len(pts) - 1)], 180)
for x, y in ((-40, 25), (-29, 24), (-17, 23), (-6, 20.5), (3, 23.5), (11, 31)): z = Hh(x, y); luz(x, y, z + 1.6, VERDE, 11, 1.25, 'verde', 0)
# ---------------- porteira
def porteira(x, y, L, h, qual=None, w=3.6, lados=True):
    z = Hh(x, y)
    for s in (-1, 1): tora((x + s * L / 2, y, z - .3), (x + s * (L / 2 + .12), y, z + h + .7), .27, 'cou_casca', 6); col(x + s * L / 2, y, .62); galhada(x + s * L / 2, y - .34, z + h - .55, 0, .85)
    tora((x - L / 2 - .9, y, z + h), (x + L / 2 + .9, y + .1, z + h + .15), .2, 'cou_casca', 6); tora((x - L / 2 - .5, y, z + h + .55), (x + L / 2 + .5, y + .1, z + h + .5), .11, 'cou_casca', 5)
    if qual: box('madeira', (x, y - .1, z + h - 1.02), (w * .98, .06, w * .2), 0); quadro(qual, (x, y - .16, z + h - .64), -math.pi / 2, w, w * .217); [corda([(x + s * w * .4, y, z + h), (x + s * w * .4, y - .1, z + h - .3)], .025, 'ferro') for s in (-1, 1)]
porteira(20, -84.5, 5.2, 4.1, 'aviso', 4.2); brazier(17.0, -86.3, 1.3); brazier(23.0, -86.3, 1.3); cerca([(16.9, -84.5), (13.6, -83.2), (12.4, -80.5)], colide=False); cerca([(23.1, -84.5), (25.6, -84.8)], colide=False)
for s in (-1, 1): tora((20 + s * 3.4, -95.6, Hh(20 + s * 3.4, -95.6) - .4), (20 + s * 3.4, -95.6, Hh(20 + s * 3.4, -95.6) + 3.2), .3, 'cou_casca', 6)
cerca([(16.6, -95.6), (16.4, -88)], colide=False); cerca([(23.4, -95.6), (23.6, -88)], colide=False)
# o ladrão de lenha: boneco de galhos pendurado como aviso
def boneco(x, y, z, rot):
    M = eul(0, 0, rot); g = lambda a, b, c: tuple(M @ V(a, b, c) + V(x, y, z)); part('cou_couro', loft('sa', [((0, 0, -1.35), .26, .2), ((0, 0, -.95), .2, .15), ((0, 0, -.6), .27, .19), ((0, 0, -.5), .1, .1), ((.03, -.03, -.36), .15, .16), ((.05, -.05, -.2), .12, .13), ((.05, -.05, -.12), 0, 0)], n=7), 1.2, (x, y, z), rot, 60)
    for s in (-1, 1): tora(g(s * .2, 0, -.66), g(s * .52, -.05, -1.12), .035, 'cou_casca', 3); tora(g(s * .1, 0, -1.3), g(s * .16, .02, -1.95), .04, 'cou_casca', 3)
    corda([g(.05, -.05, -.4), g(0, 0, .0), g(0, 0, .9)], .025)
# ---------------- estrada: fogueira dos batedores e carroça de lenha apreendida
fogueira(2.6, -60.4, .75); tora((4.8, -62.2, Hh(4.8, -62.2) + .2), (5.9, -60, Hh(5.9, -60) + .2), .24, 'cou_casca', 6, True); tora((1.2, -57.6, Hh(1.2, -57.6) + .2), (3.9, -57.4, Hh(3.9, -57.4) + .2), .22, 'cou_casca', 6, True)
def carroca(x, y, rot):
    M = eul(0, 0, rot); z = Hh(x, y); g = lambda a, b, c: tuple(M @ V(a, b, c) + V(x, y, z)); box('madeira', g(0, 0, .62), (1.5, 2.7, .12), rot, (7, 5))
    for s in (-1, 1): box('madeira', g(s * .74, 0, .72), (.07, 2.7, .5), rot, (7, 5)); tora(g(s * .5, -1.3, .6), g(s * .42, -3.1, .1), .05, 'madeira', 4)
    for s, t, h in ((-1, 12, .52), (1, 4, .5)):
        r = [(math.sin(a) * .62, math.cos(a) * .62) for a in np.arange(9) * math.pi / 4]
        for a, b in zip(r[:-1], r[1:]): tora(g(s * .92 + t * .01, a[0], h + a[1]), g(s * .92 + t * .01, b[0], h + b[1]), .06, 'madeira', 4, pontas=False)
        for k in range(4): tora(g(s * .92 + t * .01, r[k][0], h + r[k][1]), g(s * .92 + t * .01, r[k + 4][0], h + r[k + 4][1]), .035, 'madeira', 3, pontas=False)
    for i in range(3): p = g((i - 1) * .42, .1 * i, .74 + .05 * i); feixe(*p, rot + 90 + R.uniform(-6, 6), 2.2, 6, .16)
    p = g(.1, .1, 1.12); feixe(*p, rot + 84, 2.1, 6, .16); a, b = g(0, -1.0, 0), g(0, 1.0, 0); seg(a[:2], b[:2], 1.15)
carroca(6.3, -65.6, 52); feixe(3.7, -66.9, Hh(3.7, -66.9), 20); feixe(.2, -61, Hh(.2, -61), 130); brazier(11.8, -72.6, 1.4); placa(-2.8, -60.8, 40, 'ladrao', 1.6); estandarte(-1.8, -66.6, 25); brazier(-9.6, -51.4, 1.45); placa(-3.9, -49.2, 25, 'corre', 2.3); cerca([(12.6, -73.2), (9.4, -71.9), (4.6, -69.4), (2., -67.6)], colide=False)
# ---------------- valeta e toca dos lenhadores (segredo 1)
def tronco_oco(a, b, r=1.95):
    a, b = V(*a), V(*b); za, zb = Hh(*a) + .75, Hh(*b) + .75; f = lambda t, k, i=False: ((*(a + (b - a) * t), za + (zb - za) * t), k, k); q = lambda u, v: 1 + .10 * math.sin(2 * math.pi * 3 * u + v * 2)
    part('cou_casca', loft('oco', [f(-.02, r * 1.1), f(.3, r * 1.0), (f(.65, r * 1.04)), f(1.03, r * 1.12)], n=11, front=(0, 0, 1), shape=q), .34, ang=80); part('madeira', loft('dentro', [f(-.02, r * .9), f(.5, r * .84), f(1.03, r * .92)], n=11, front=(0, 0, 1), shape=q, inside=True), .3, ang=80)
    for t in (-.02, 1.03): part('madeira', loft('borda', [f(t, r * 1.1), f(t + .002, r * .9)], n=11, front=(0, 0, 1), shape=q), .4, ang=80)
    d = (b - a) / np.linalg.norm(b - a); nr = V(-d[1], d[0]); [seg(a + nr * s * r * .98, b + nr * s * r * .98, .5) for s in (-1, 1)]
tronco_oco((-19.2, -71.1), (-23.4, -73.2)); cogumelos(-17.9, -68.4, 6); cogumelos(-25.6, -72.9, 5, .5); quadro('giz', (-18.1, -71.5, Hh(-18.1, -71.5) + 2.35), rad(25), .5, .8)
barraca(-34.6, -70.2, 200, 2.8, 2.4, 1.9); feixe(-31.6, -70.2, Hh(-31.6, -70.2), 75); feixe(-31.3, -69.6, Hh(-31.3, -69.6), 60); part('madeira', lathe('cepo', [(.42, -.2), (.36, .1), (.36, .5), (0, .52)], n=8), .9, (-34.4, -73.9, Hh(-34.4, -73.9)), 0, 40); col(-34.4, -73.9, .6); velas(-34.0, -74.5, None, 5); velas(-32.2, -75, None, 3, k=0); luz(-33.4, -72.6, Hh(-33.4, -72.6) + 1.6, VERDE, 7, .8, 'verde', 0); marca('segredo1', -33.4, -73.2, 0); cogumelos(-8.5, -79.2, 5, .5); cogumelos(-21.2, -61, 5, .5); ossos(-9.2, -77.3)
# ---------------- clareira dos laços
def jirau():
    x0, x1, y0, y1 = JIRAU; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; g = min(Hh(x, y) for x in (x0, x1) for y in (y0, y1)); H = ZJ
    for x in (x0, x1):
        for y in (y0, y1): tora((x, y, g - .4), (x + (.12 if x == x0 else -.12), y, H + 2.5), .13, 'cou_casca', 5)
    for i in range(7): box('madeira', (x0 + .33 + i * (x1 - x0 - .1) / 6.4 - .02, cy, H - .12), (.58, y1 - y0 + .5, .12), R.uniform(-2, 2), sc=.9)
    for y in (y0, y1): tora((x0 - .3, y, H - .2), (x1 + .3, y, H - .2), .1, 'cou_casca', 5)
    for k in range(5):                                   # toras empilhadas fecham embaixo
        z = g + .1 + k * .44; tora((x0 + .1, y0 + .1, z), (x1 - .1, y0 + .1, z + .05), .22, 'cou_casca', 5); tora((x0 + .1, y0 + .2, z + .1), (x0 + .1, y1 - .2, z + .1), .22, 'cou_casca', 5)
    for z, r in ((.95, .07), (.5, .05)): tora((x0, y0, H + z), (x1, y0, H + z), r, 'madeira', 4); tora((x0, y0, H + z), (x0, y1, H + z), r, 'madeira', 4); tora((x0, y1, H + z), (x1, y1, H + z), r, 'madeira', 4)
    for i in range(5): box('madeira', (x0 + .5 + i * .78, y0 - .06, H - .1), (.52, .05, R.uniform(.7, 1.0)), 0, (0, R.uniform(-3, 3)), sc=.9)
    v = [(x0 - .5, y0 - .7, H + 2.15), (x1 + .5, y0 - .7, H + 2.2), (x1 + .5, y1 + .5, H + 2.95), (x0 - .5, y1 + .5, H + 2.9), (cx, y0 - .8, H + 2.0), (cx, y1 + .5, H + 2.75)]; add('cou_couro', v, [[0, 4, 5, 3], [4, 1, 2, 5]], [[(0, 0), (.9, 0), (.9, 1.5), (0, 1.5)], [(.9, 0), (1.8, 0), (1.8, 1.5), (.9, 1.5)]], 80)
    a, b, c, e = RAMPA; n = 11; zb = Hh(b, (c + e) / 2)
    for i in range(n): t = (i + .5) / n; box('madeira', (a + (b - a) * t, (c + e) / 2, H + (zb - H) * t - .12), ((b - a) / n * .92, e - c, .1), R.uniform(-3, 3), (0, math.degrees(math.atan2(H - zb, b - a))), sc=.9)
    for y in (c + .1, e - .1): tora((a, y, H - .25), (b, y, zb - .15), .11, 'cou_casca', 5); tora((a, y, H + .85), (b - .8, y, zb + 1.1), .05, 'madeira', 4); [estaca((a + (b - a) * t), y, H + (zb - H) * t + 1.05 - Hh(a + (b - a) * t, y) + .2, .06) for t in (.02, .45, .86)]
    galhada(cx, y0 - .15, H + 1.25, 0, 1.); luz(x1 - .25, y1 - .2, H + 1.75, QUENTE, 9, 1.3, 'fogo', .4); tora((x1 - .1, y1 - .1, H), (x1 - .25, y1 - .2, H + 1.6), .04, 'madeira', 4)
jirau(); marca('besteiro1', -16.6, -25.4, 0); marca('jirau_rampa', -7.6, -25.2, 90)
LACOS = [(-10.6, -42.6), (-13.8, -39.4), (-9.4, -38.4), (-17.2, -42), (-17.6, -36.2), (-13.4, -34.2), (-21.2, -38.6), (-21, -32.8), (-24.6, -35.4), (-25.4, -30.6)]
for i, (x, y) in enumerate(LACOS):
    a = R.uniform(0, 6.28); z = Hh(x, y) + .05
    with peca(f'laco{i + 1}', x, y):
        n = 10; corda([(x + math.cos(k * 6.283 / n) * .56, y + math.sin(k * 6.283 / n) * .56, Hh(x + math.cos(k * 6.283 / n) * .56, y + math.sin(k * 6.283 / n) * .56) + .06 + .03 * (k % 2)) for k in range(n + 1)], .035); px, py = x + math.cos(a) * .95, y + math.sin(a) * .95; estaca(px, py, .55, .05); corda([(x + math.cos(a) * .56, y + math.sin(a) * .56, z + .04), (px, py, Hh(px, py) + .28)], .03)
        for k in range(4): b = R.uniform(0, 6.28); part('cou_osso', loft('o', [((math.cos(b) * .1, math.sin(b) * .1, .04), .04, .03), ((math.cos(b) * .32, math.sin(b) * .32, .06), .03, .03)], n=3), 1, (x, y, z - .02))
    # vara vergada com trapo: mostra o laço de longe
    qx, qy = x + math.cos(a) * 1.9, y + math.sin(a) * 1.9; qz = Hh(qx, qy) - .1; mx, my = (px + qx) / 2, (py + qy) / 2; tp = V(px * .6 + mx * .4, py * .6 + my * .4, Hh(px, py) + 1.45); part('cou_casca', loft('v', [((qx, qy, qz), .06, .06), ((qx * .8 + px * .2, qy * .8 + py * .2, qz + 1.15), .045, .045), ((mx, my, qz + 1.75), .035, .035), (tuple(tp), .02, .02)], n=4), .8, ang=80); corda([tuple(tp), (px, py, Hh(px, py) + .5)], .02); q = V(mx, my, qz + 1.72); add('cou_trapo', [q, q + V(.05, .02, -.62), q + V(-math.sin(a) * .3, math.cos(a) * .3, -.5), q + V(-math.sin(a) * .22, math.cos(a) * .22, .02)], [[0, 1, 2, 3]], [[(0, 1), (0, 0), (1, .1), (1, 1)]], 30)
    marca(f'laco{i + 1}', x, y)
cavalete(-16.2, -38.6, 20, 2.8, 2.7, 2); tora((-23.4, -33.9, Hh(-23.4, -33.9) + .32), (-19.6, -34.8, Hh(-19.6, -34.8) + .36), .42, 'cou_casca', 7, True); pedregulho(-12.2, -36.6, .95); pedregulho(-7.2, -41.2, .7); feixe(-12.6, -45.6, Hh(-12.6, -45.6), 15, 1.6, 9, .28); col(-12.6, -45.6, .85); part('madeira', lathe('cepo', [(.55, -.2), (.46, .1), (.46, .55), (0, .57)], n=8), .9, (-20.4, -41, Hh(-20.4, -41)), 0, 40); col(-20.4, -41, .75); ossos(-19.4, -36.6, 8, 1.2); brazier(-27.4, -29.2, 1.45); estandarte(-24.2, -26.6, 10); cavalete(-26.2, -39.6, 65, 2.2, 2.6, 1)
# ---------------- canil de caça
def canil():
    x0, x1 = -53.6, -49.6; ys = [-15.6, -12.4, -9.2, -6.0, -2.8]; g = Hh(-50, -9) - .1
    for i, y in enumerate(ys):
        for k in range(6): tora((x0, y, g + .15 + k * .42), (x1 + .1, y, g + .15 + k * .42), .2, 'cou_casca', 5)
        tora((x1, y, g - .3), (x1, y, g + 3.2), .17, 'cou_casca', 6); seg((x0, y), (x1, y), .55)
    for k in range(7): tora((x0, ys[0] - .3, g + .15 + k * .42), (x0, ys[-1] + .3, g + .15 + k * .42), .21, 'cou_casca', 5)
    seg((x0, ys[0]), (x0, ys[-1]), .55); v = [(x1 + 1.3, ys[0] - .8, g + 2.7), (x1 + 1.3, ys[-1] + .8, g + 2.75), (x0 - .6, ys[-1] + .8, g + 4.1), (x0 - .6, ys[0] - .8, g + 4.05)]; add('telha', v, [[0, 1, 2, 3]], [[(0, 0), (7.4, 0), (7.4, 2.9), (0, 2.9)]], 30); tora((x1 + .1, ys[0] - .7, g + 3.05), (x1 + .1, ys[-1] + .7, g + 3.1), .15, 'cou_casca', 6)
    for i in range(4):
        a, b = ys[i] + .2, ys[i + 1] - .2
        if i == 2:                                       # baia aberta: porta arrombada no chão, pão lá dentro
            for k in range(5): tora((x1 + 1.0 + k * .02, a + .3 + k * .5, g + .16), (x1 + 2.5, a + .1 + k * .52, g + .2), .035, 'ferro', 4)
            continue
        for k in range(8): y = a + (b - a) * (k + .5) / 8; tora((x1, y, g - .1), (x1 + R.uniform(-.04, .04), y, g + 2.4), .035, 'ferro', 4, pontas=False)
        for z in (.35, 1.5, 2.35): tora((x1 - .03, a, g + z), (x1 - .03, b, g + z), .04, 'ferro', 4, pontas=False)
        seg((x1, a), (x1, b), .4)
    ossos(-51.8, -10.6, 8, .8); ossos(-51.6, -4.4, 6, .8); feixe(-52.4, -13.8, g + .1, 80, 1.6, 8, .24)
canil(); marca('item_pao', -51.6, -7.6, 90)
def gaiola(x, y):
    """gaiola redonda de ferro, pendurada num braço de madeira, a um palmo do chão"""
    g = Hh(x, y); z = g + .34; r, H, n = 1.05, 2.2, 14; pt = lambda k, h, q=1.: (x + math.sin(k * 2 * math.pi / n) * r * q, y - math.cos(k * 2 * math.pi / n) * r * q, z + h); porta = (-2, -1, 0, 1, 2)
    part('ferro', loft('base', [((x, y, z - .08), 0, 0, (0, 0, 1)), ((x, y, z - .08), r * 1.05, r * 1.05, (0, 0, 1)), ((x, y, z + .03), r * 1.05, r * 1.05, (0, 0, 1)), ((x, y, z + .031), 0, 0, (0, 0, 1))], n=n), .6, ang=40)
    for k in range(-6, 8): 
        if k not in porta: tora(pt(k, 0), pt(k, H), .03, 'ferro', 3, pontas=False)
        tora(pt(k, H), pt(k, H + .5, .12), .025, 'ferro', 3, pontas=False)
    for h in (1.1, H): [tora(pt(k, h), pt(k + 1, h), .038, 'ferro', 3, pontas=False) for k in range(-7, 7) if h == H or not -3 <= k <= 2]
    corda([(x, y, z + H + .5), (x, y, z + H + 1.5)], .045, 'ferro', 4); seg(pt(2.6, 0)[:2], pt(5.2, 0)[:2], .36); seg(pt(5.2, 0)[:2], pt(7, 0)[:2], .36); seg(pt(-2.6, 0)[:2], pt(-5.2, 0)[:2], .36); seg(pt(-5.2, 0)[:2], pt(-7, 0)[:2], .36)
    with peca('gaiola', pt(-3, 0)[0], pt(-3, 0)[1], 0, z):
        for k in porta: tora(pt(k, .06, 1.02), pt(k, H - .06, 1.02), .032, 'ferro', 3, pontas=False)
        for h in (.08, 1.05, H - .08): [tora(pt(k, h, 1.03), pt(k + 1, h, 1.03), .04, 'ferro', 3, pontas=False) for k in range(-3, 3)]
        q = pt(2.4, 1.0, 1.1); box('ferro', (q[0], q[1], q[2] - .1), (.24, .12, .3), 60)
    tora((x + 2.1, y + 1.5, g - .4), (x + 1.5, y + 1.2, z + H + 2.1), .2, 'cou_casca', 6); tora((x + 2.0, y + 1.5, z + H + 1.35), (x - .35, y - .15, z + H + 1.62), .13, 'cou_casca', 5); tora((x + 1.7, y + 1.3, z + H + .3), (x + .8, y + .65, z + H + 1.42), .08, 'cou_casca', 4); col(x + 1.85, y + 1.35, .5); ossos(x - .9, y - 1.9, 6, .6)
GX, GY = -43.6, .2; gaiola(GX, GY); marca('jonas', GX, GY, 0); marca('gaiola', GX, GY - 2.3, 180); marca('fuga1', -34, -26, 0); marca('fuga2', -27, -31.5, 0)
porteira(-38, -21.2, 5., 3.5, 'canil', 2.8); brazier(-41.6, -21.6, 1.4); brazier(-34.9, -18.6, 1.4); palicada([(-34.9, -21), (-31.9, -17.6), (-30.2, -12), (-29.9, -6.4), (-31.2, -2.4)], 2.3, .5); palicada([(-41, -20.8), (-45.6, -18.8), (-49, -17.6)], 2.2, .55, False)
tora((-40.4, -9.2, Hh(-40.4, -9.2) - .3), (-40.3, -9.2, Hh(-40.4, -9.2) + 1.9), .2, 'cou_casca', 7); col(-40.4, -9.2, .55); part('ferro', loft('ar', [((-40.4, -9.2, Hh(-40.4, -9.2) + 1.4), .24, .24), ((-40.4, -9.2, Hh(-40.4, -9.2) + 1.52), .24, .24)], n=7), 1)
for a, L in ((.4, 2.6), (2.5, 2.2), (4.4, 2.9)): corda([(-40.4 + math.cos(a) * .22, -9.2 + math.sin(a) * .22, Hh(-40.4, -9.2) + 1.45), (-40.4 + math.cos(a) * .7, -9.2 + math.sin(a) * .7, Hh(-40.4, -9.2) + .2), (-40.4 + math.cos(a + .2) * L, -9.2 + math.sin(a + .2) * L, Hh(-40.4 + math.cos(a + .2) * L, -9.2 + math.sin(a + .2) * L) + .06)], .035, 'ferro')
box('madeira', (-44.8, -12.6, Hh(-44.8, -12.6) - .05), (.7, 2.4, .5), 24, sc=.9); seg((-45.2, -13.5), (-44.4, -11.7), .7); ossos(-43.6, -14.2, 9, 1.1); ossos(-38, -6, 7, 1.2); cavalete(-35.2, -6.2, 80, 2.8, 2.7, 2); brazier(-47.2, -1.2, 1.4); barril(-46.4, -16.4); barril(-47.3, -15.8, .36); estandarte(-46.8, 1.0, 20); brazier(-33.6, -8.6, 1.3)
# ---------------- cornija, ponte do Cavaleiro Chaleira
placa(-20.0, 9.9, -14, 'pavilhao', 2.0); brazier(-30.4, 6.8, 1.4); cerca([(-19.6, 11.6), (-14.6, 11.4), (-10.6, 12.2), (-5.2, 12.9), (0., 12.1), (4.4, 11.3)], 1.0, False, .2); brazier(-12.6, 5.4, 1.35); tora((-2.6, 11.6, Hh(-2.6, 11.6) + .3), (1.2, 9.3, Hh(1.2, 9.3) + .35), .4, 'cou_casca', 7, True); pedregulho(-7.2, 7.0, .85); brazier(7.6, 11.2, 1.4); pedregulho(3.8, 5.6, .8); ossos(-9.4, 8.8, 6, .8)
def ponte():
    cx, cy = PONTE; ys = list(np.linspace(11.2, 37.8, 15)); top = [float(tabuleiro(y)) for y in ys]; W = 2.6
    def fundo_(y): 
        for a, b in ((12.6, 19.6), (29.4, 36.4)):
            if a <= y <= b: t = (y - (a + b) / 2) / ((b - a) / 2); return -1.0 - 5.2 * abs(t) ** 2.6
        return -9.
    fino = sorted(set([round(y, 2) for y in ys] + [12.6, 13.0, 13.7, 14.8, 16.1, 17.4, 18.5, 19.2, 19.6, 29.4, 29.8, 30.5, 31.6, 32.9, 34.2, 35.3, 36., 36.4])); vt = []; 
    for y in fino: t = float(tabuleiro(y)); b = t + fundo_(y); vt += [(cx - W, y, t), (cx + W, y, t), (cx + W, y, b), (cx - W, y, b)]
    ft, ut, fs, us = [], [], [], []
    for i in range(len(fino) - 1):
        a, b = i * 4, i * 4 + 4; y0, y1 = fino[i] * .36, fino[i + 1] * .36; z = lambda k: vt[k][2] * .36
        pass
        fs += [[a + 1, a + 2, b + 2, b + 1], [a + 3, a, b, b + 3], [a + 2, a + 3, b + 3, b + 2]]; us += [[(y0, z(a + 1)), (y0, z(a + 2)), (y1, z(b + 2)), (y1, z(b + 1))], [(y0, z(a + 3)), (y0, z(a)), (y1, z(b)), (y1, z(b + 3))], [(0, y0), (1.9, y0), (1.9, y1), (0, y1)]]
    xs = (-2.6, -2.12, -1.2, 0., 1.2, 2.12, 2.6); vd = [(cx + u, y, float(tabuleiro(y))) for y in fino for u in xs]; n_ = len(xs)
    for i in range(len(fino) - 1):
        for k in range(n_ - 1): a = i * n_ + k; ft.append([a, a + 1, a + 1 + n_, a + n_]); ut.append([(vd[j][0] * .36, vd[j][1] * .36) for j in ft[-1]])
    add('cou_laje', vd, ft, ut, 30); add('muro', vt, fs, us, 30); t = float(tabuleiro(cy)); r = 6.0; n = 16
    part('muro', loft('pilar', [((cx, cy, -8.5), r * .8, r * .8), ((cx, cy, -3), r * .72, r * .72), ((cx, cy, t - 1.6), r * .78, r * .78), ((cx, cy, t - .7), r * 1.02, r * 1.02), ((cx, cy, t + .02), r * 1.02, r * 1.02)], n=n), .36, ang=40); v = [(cx + math.sin(a) * r * 1.02, cy + math.cos(a) * r * 1.02, t + .03) for a in np.arange(n) * 2 * math.pi / n]; add('cou_laje', v, [list(range(n))[::-1]], [[(p[0] * .36, p[1] * .36) for p in v[::-1]]], 30)
    for s in (-1, 1):
        for a, b in ((11.6, 19.2), (29.8, 37.4)): wall((cx + s * 2.42, a), (cx + s * 2.42, b), .95, .42, .55, 'muro', 1.25, .4, base=float(tabuleiro((a + b) / 2)) + .02, collide=False, seed=int(a + s * 3))
    ang = [k * 22.5 for k in range(17)]
    for a, b in zip(ang[:-1], ang[1:]):
        if min(a % 180, 180 - b % 180 if b % 180 else 0) < 22: continue
        wall((cx + math.sin(rad(a)) * 5.75, cy + math.cos(rad(a)) * 5.75), (cx + math.sin(rad(b)) * 5.75, cy + math.cos(rad(b)) * 5.75), 1.0, .42, .4, 'muro', 1.2, .4, base=t + .02, collide=False, seed=int(a))
    for s in (-1, 1): box('pedra', (cx + s * 4.9, cy, t - .05), (1.1, 1.1, 1.15), 0, sc=.6); col(cx + s * 4.9, cy, .95)
    cabeca_javali(cx + 4.8, cy, t + 1.62, -90, 1.15)      # o javali olha para o cão
    p = [loft('c', [((0, .1, 0), .42, .5, (0, 0, 1)), ((0, .12, .35), .40, .46, (0, 0, 1)), ((0, -.02, .85), .27, .3, (0, 0, 1)), ((0, -.12, 1.15), .2, .22, (0, 0, 1)), ((0, -.16, 1.42), .22, .25, (0, 0, 1)), ((0, -.14, 1.62), .16, .18, (0, 0, 1)), ((0, -.14, 1.66), 0, 0)], n=8)] + [loft('pa', [((k * .17, -.42, 0), .1, .12, (0, 0, 1)), ((k * .15, -.3, .5), .085, .09, (0, 0, 1)), ((k * .12, -.12, .8), .06, .06, (0, 0, 1))], n=5) for k in (-1, 1)] + [loft('or', [((k * .14, -.1, 1.52), .07, .04), ((k * .27, -.02, 1.36), .05, .03), ((k * .27, 0, 1.2), 0, 0)], n=3) for k in (-1, 1)]
    for q in p: part('pedra', q, .8, (cx - 4.9, cy, t + 1.1), 90, 50)          # o cão sentado: alguém raspou a cara dele
    box('lapide', (cx - 4.62, cy, t + 2.38), (.07, .3, .3), 0, (0, 12))
    for x, y in ((cx - 2.3, 12.4), (cx + 2.3, 12.4), (cx - 2.3, 36.6), (cx + 2.3, 36.6)): z = float(tabuleiro(y)) - .4; box('muro', (x, y, z), (.9, .9, 2.3), 0, sc=.4); part('pedra', lathe('b', [(.1, 0), (.34, .14), (.36, .4), (.14, .62), (0, .82)], n=7), .7, (x, y, z + 2.3))
    luz(cx - 2.3, 12.4, float(tabuleiro(12.4)) + 2.95, (.35, .75, 1.), 8, 1.2, 'fogo', .5); luz(cx + 2.3, 12.4, float(tabuleiro(12.4)) + 2.95, (.35, .75, 1.), 8, 0, 'fogo', .5); luz(cx - 2.3, 36.6, float(tabuleiro(36.6)) + 2.95, VERDE, 8, 1.1, 'fogo', .4)
ponte(); marca('chaleira', -24, 26.2, 0); marca('ponte_sul', -24, 14.5, 180); marca('ponte_norte', -24, 34.5, 0)
with peca('corrente_ponte', -24, 30.4, 0, float(tabuleiro(30.4))):
    z = float(tabuleiro(30.4))
    def elos(a, b, cai, n):
        a, b = V(*a), V(*b); L = [tuple(a + (b - a) * t / n + V(0, 0, -cai * math.sin(math.pi * t / n))) for t in range(n + 1)]
        for k in range(n): corda([L[k], L[k + 1]], .055 if k % 2 else .085, 'ferro', 4 if k % 2 else 3)
    elos((-26.35, 30.4, z + 1.85), (-21.65, 30.4, z + .75), .22, 13); elos((-26.35, 30.36, z + .75), (-21.65, 30.44, z + 1.85), .22, 13); elos((-26.35, 30.4, z + .4), (-21.65, 30.4, z + .4), .12, 11)
    part('ferro', loft('d', [((0, -.08, 0), 0, 0, (0, 1, 0)), ((0, -.08, 0), .30, .30, (0, 1, 0)), ((0, .08, 0), .30, .30, (0, 1, 0)), ((0, .08, 0), 0, 0, (0, 1, 0))], n=9), 1.2, (-24, 30.4, z + 1.08), 0, 40); box('cou_ouro', (-24, 30.29, z + .92), (.2, .06, .2), 0)
# ermida (segredo 2)
wall((-38.4, 46.2), (-39.2, 53.6), 4.2, .7, .5, 'muro', seed=2); wall((-39.2, 53.6), (-32.8, 56), 4.8, .7, .4, 'muro', holes=[(3.4, 1.2, 2., 1.4)], seed=4); wall((-32.8, 56), (-27.6, 53.4), 3., .7, .65, 'muro', seed=6); arch((-29.6, 46.4, Hh(-29.6, 46.4) - .1), 38, 2.6, 3.5, .7, 'pedra', bw=.4, N=5, leg=True)
for s in (-1, 1): col(-29.6 + s * math.cos(rad(38)) * 1.5, 46.4 + s * math.sin(rad(38)) * 1.5, .55)
column(-35.6, 47.6, 2.6, .36); column(-29.6, 51.4, 1.7, .36); box('pedra', (-35.6, 52.6, Hh(-35.6, 52.6) - .1), (2.2, 1.0, 1.0), 22, sc=.6); seg((-36.5, 52.2), (-34.7, 53), .8)
part('pedra', loft('santa', [((0, 0, 0), .46, .4, (0, 0, 1)), ((0, 0, .7), .34, .3, (0, 0, 1)), ((0, 0, 1.2), .3, .25, (0, 0, 1)), ((0, 0, 1.55), .36, .24, (0, 0, 1)), ((0, 0, 1.72), .14, .14, (0, 0, 1)), ((.03, 0, 1.82), .1, .1, (0, 0, 1)), ((.03, 0, 1.84), 0, 0)], n=8, shape=lambda u, v: 1 + .1 * math.sin(u * 50) * (1 - v)), .8, (-36.6, 54.2, Hh(-36.6, 54.2)), 22, 50); [part('cou_palha', loft('tr', [((-36.45 + k * .05, 53.86, Hh(-36.6, 54.2) + .75), .03, .03), ((-36.45 + k * .13, 53.8, Hh(-36.6, 54.2) + 1.6), .06, .05), ((-36.45 + k * .16, 53.78, Hh(-36.6, 54.2) + 1.95), 0, 0)], n=4), 1) for k in range(-3, 4)]
velas(-36.2, 52.4, Hh(-35.6, 52.6) + .9, 6); velas(-35, 52.9, Hh(-35.6, 52.6) + .9, 5, k=0); cogumelos(-37.4, 48, 6); marca('segredo2', -34.6, 51.2, 20); luz(-34.8, 51.4, Hh(-34.8, 51.4) + 1.8, VERDE, 8, .8, 'verde', 0)
marca('mirante', -17.6, 59.2, 110); cerca([(-15.9, 56.6), (-15.2, 59), (-16.4, 61.6)], 1.0, False, .1); ossos(-18.8, 60.4, 6, .5); marca('item_mirante', -18.6, 60, 0); lancas(-19.4, 57.2, 70, 3)
# ---------------- acampamento do monteiro
fogueira(20, 5.4, .95, 2.); [tora((20 + s * 1.15, 5.4, Hh(20, 5.4)), (20 + s * 1.0, 5.4, Hh(20, 5.4) + 1.5), .05, 'madeira', 4) for s in (-1, 1)]; tora((18.6, 5.4, Hh(20, 5.4) + 1.42), (21.4, 5.4, Hh(20, 5.4) + 1.42), .035, 'ferro', 4); part('cou_couro', loft('assado', [((-.75, 0, 0), 0, 0), ((-.6, 0, 0), .17, .17), ((-.1, 0, .02), .27, .27), ((.4, 0, 0), .22, .22), ((.75, 0, -.02), .1, .1), ((.92, 0, -.04), 0, 0)], n=7, front=(0, 0, 1)), 1.4, (20, 5.4, Hh(20, 5.4) + 1.42))
barraca(12.6, .6, 60, 3.4, 2.9); barraca(18.2, -4.2, 160, 3.4, 2.9, 2.3); barraca(27.6, 14.2, -55 + 90, 3.2, 2.7); cavalete(24.6, 12.6, 15, 3.2, 2.8, 2); cavalete(13.6, 9.6, 70, 2.6, 2.7, 1); lancas(16.8, 10.2, -20); lancas(29.6, 2.2, 75, 3); barril(24.4, -3.2); barril(23.5, -3.8, .36); tora((17.2, 7.8, Hh(17.2, 7.8) + .2), (19.4, 8.8, Hh(19.4, 8.8) + .2), .23, 'cou_casca', 6, True); tora((22.8, 7.6, Hh(22.8, 7.6) + .2), (23.9, 5.6, Hh(23.9, 5.6) + .2), .23, 'cou_casca', 6, True)
def mesa(x, y, rot): M = eul(0, 0, rot); g = lambda a, b, c: tuple(M @ V(a, b, c) + V(x, y, Hh(x, y))); box('madeira', g(0, 0, .78), (2.2, .95, .1), rot, sc=.9); [box('madeira', g(a, b, -.05), (.13, .13, .85), rot) for a in (-.9, .9) for b in (-.32, .32)]; seg(g(-.75, 0, 0)[:2], g(.75, 0, 0)[:2], .85); part('cou_carne', loft('c', [((-.4, 0, .9), 0, 0), ((-.25, 0, .95), .14, .1), ((.2, .05, .95), .18, .12), ((.5, .1, .9), 0, 0)], n=6), 1.2, (x, y, Hh(x, y)), rot); galhada(*g(.75, 0, 1.0), rot + 20, .6)
mesa(28.2, 6.4, 70)
for i, (x, y) in enumerate(((11.2, 4.6), (10.9, 6.2))): estaca(x, y, 2.6, .1); galhada(x, y - .1, Hh(x, y) + 2.35, 100, 1.)
estandarte(15.2, 9.4 + 3.9, 20); estandarte(24.2, -5.4, 170); placa(16.2, 15.4, 0, 'pavilhao', 1.9)
for x, y, rot in ((29.8, -1.2, 60), (9.9, 8.4, 95)):       # pele esticada para secar
    M = eul(0, 0, rot); g = lambda a, b, c: tuple(M @ V(a, b, c) + V(x, y, Hh(x, y))); P = [(-.9, 0, -.1), (-.8, .05, 2.2), (.8, .05, 2.2), (.9, 0, -.1)]; [tora(g(*a), g(*b), .055, 'madeira', 4) for a, b in zip(P[:-1], P[1:])]; tora(g(-.95, 0, .35), g(.95, 0, .35), .05, 'madeira', 4); h = [(-.55, .5), (-.72, .9), (-.5, 1.3), (-.68, 1.8), (-.2, 1.95), (0, 2.1), (.2, 1.95), (.68, 1.8), (.5, 1.3), (.72, .9), (.55, .5), (0, .62)]; add('cou_couro', [g(a, .03, b) for a, b in h], [list(range(12))], [[(a * .6 + .5, b * .5) for a, b in h]], 30); a, b = g(-.85, 0, 0), g(.85, 0, 0); seg(a[:2], b[:2], .42)
# altar de velas
ax, ay = 40.6, 14.9; az = Hh(ax, ay); box('pedra', (ax, ay, az - .1), (1.2, 2.3, .95), 20, sc=.6); box('pedra', (ax + .1, ay + .05, az + .85), (1.45, 2.6, .18), 20, sc=.6); arch((ax + .75, ay + .25, az), 110, 1.7, 2.9, .5, 'pedra', bw=.34, N=5); seg((ax - .25, ay - 1.0), (ax - .1 + .2, ay + 1.1), 1.0)
for i in range(4): velas(ax - .1 + R.uniform(-.25, .25), ay - .9 + i * .62, az + 1.02, 5, (1., .58, .2), 1.0 if i == 1 else 0, 8, .3)
for x, y, h in ((ax - .2, ay - 1.6, .5), (ax - .5, ay + 1.7, .7), (ax - 1.0, ay - 1.5, .25)): part('vela', lathe('cera', [(.36, -.1), (.3, .1), (.16, h * .8), (.09, h), (0, h)], n=7), 1, (x, y, Hh(x, y)), 0, 60); luz(x, y, Hh(x, y) + h + .1, (1., .58, .2), 5, 0, 'vela', .2)
def oratorio(ax, ay, rot):
    """altar de beira de estrada: laje, nicho de pedra e velas; a frente é o -x local"""
    guarda = R.getstate(); az = Hh(ax, ay); M = eul(0, 0, rot); g = lambda a, b, c=0.: tuple(M @ V(a, b, c) + V(ax, ay, az)); box('pedra', g(0, 0, -.25), (1.05, 1.9, 1.0), rot, sc=.6); box('pedra', g(.05, 0, .75), (1.3, 2.2, .16), rot, sc=.6); arch(g(.62, 0, -.1), rot + 90, 1.4, 2.6, .45, 'pedra', bw=.3, N=5); a, b = g(0, -1.05), g(0, 1.05); seg(a[:2], b[:2], 1.0)
    for i in range(3): p = g(R.uniform(-.3, .2), -.65 + i * .62); velas(p[0], p[1], az + .91, 5, (1., .58, .2), 1.0 if i == 1 else 0, 8, .26)
    for x, y, h in ((-.35, -1.4, .55), (-.6, 1.35, .35)): p = g(x, y); part('vela', lathe('cera', [(.34, -.1), (.28, .1), (.15, h * .8), (.08, h), (0, h)], n=7), 1, (p[0], p[1], Hh(p[0], p[1])), 0, 60); luz(p[0], p[1], Hh(p[0], p[1]) + h + .1, (1., .58, .2), 5, 0, 'vela', .2)
    R.setstate(guarda)
ORAT = (-28.9, 10.5); oratorio(*ORAT, 133); marca('altar_ponte', -27.1, 8.7, 225)
marca('altar_acampamento', 38.4, 14., 70); marca('papel_monteiro', 27.1, 6.0, 90); marca('papel_batedores', 4.3, -61.5, 60); marca('papel_carta', -34.2, 51.9, 160)
# ---------------- vau e subida
for i, t in enumerate(np.linspace(.36, .66, 6)): x, y = on((16, 22), (6, 40), t); pedregulho(x + (.35 if i % 2 else -.35), y, .55, m='musgo', colide=False, afunda=.42)
brazier(19.0, 20.4, 1.4); brazier(8.9, 38.6, 1.45); brazier(3.6, 40.6, 1.45); pedregulho(13.4, 28.4, .8); cogumelos(8.6, 30.2, 5, .5); ossos(9.4, 34.6, 8, .9); lancas(8.6, 42.4, 60, 3)
for x, y, a in ((7.6, 36.2, 60), (4.8, 43.6, 20), (13.4, 25.2, 130)): p = (x, y, Hh(x, y) - .1); tora(p, (x + math.cos(rad(a)) * .5, y + math.sin(rad(a)) * .5, p[2] + 1.9), .03, 'madeira', 4)
# ---------------- círculo de Montaria
def menir(x, y, h, w, seed, m='cou_menir', rot=None, tilt=(0, 0), z=None):
    q = random.Random(seed); z = Hh(x, y) if z is None else z; ph = q.uniform(0, 6.28); L = [((0, 0, -.6), w * 1.05, w * .62, (0, 0, 1)), ((0, 0, h * .3), w, w * .6, (0, 0, 1)), ((q.uniform(-.1, .1), 0, h * .66), w * .86, w * .52, (0, 0, 1)), ((q.uniform(-.16, .16), 0, h * .92), w * .62, w * .42, (.2, 0, 1)), ((q.uniform(-.2, .2), 0, h), 0, 0)]; p = loft('m', L, n=8, shape=lambda u, v: 1 + .15 * math.sin(2 * math.pi * 2 * u + ph + v * 2) + .07 * math.sin(2 * math.pi * 5 * u + ph)); p.v = p.v @ eul(*tilt, 0).T; part(m, p, .5, (x, y, z), q.uniform(0, 360) if rot is None else rot, 30)
cx, cy = CIRCULO
for i in range(5):
    a = 72 * i; x, y = cx + math.sin(rad(a)) * 8.2, cy + math.cos(rad(a)) * 8.2; h = (4.6, 3.7, 4.1, 3.9, 3.5)[i]
    with peca(f'pedra{i + 1}', x, y): menir(x, y, h, .95, 50 + i, 'cou_menir', -a, (R.uniform(-4, 4), R.uniform(-4, 4))); quadro('brasa', (x - math.sin(rad(a)) * .66, y - math.cos(rad(a)) * .66, Hh(x, y) + 1.9), rad(-90 - a), .85, .85, R.uniform(-9, 9), .05)
    marca(f'pedra{i + 1}', x, y, -a)
for i in range(18):                                      # costelas de um javali antigo fecham o círculo
    a = 10 + i * 20
    if min(a % 180, 180 - a % 180) < 11 and i not in (): continue
    s, c = math.sin(rad(a)), math.cos(rad(a)); bx, by = cx + s * 14.6, cy + c * 14.6; z = Hh(bx, by) - .4; h = R.uniform(3.6, 5.4); part('cou_osso', loft('co', [((bx, by, z), .26, .2), ((bx + s * .7, by + c * .7, z + h * .45), .21, .16), ((bx + s * .2, by + c * .2, z + h * .8), .15, .12), ((bx - s * 1.0, by - c * 1.0, z + h), 0, 0)], n=5), .8, ang=80)
    if i % 2: menir(cx + math.sin(rad(a + 10)) * 14.8, cy + math.cos(rad(a + 10)) * 14.8, R.uniform(1.2, 2.4), .7, 70 + i, tilt=(R.uniform(-14, 14), R.uniform(-14, 14)))
for a in (24, 66, 110, 152, 208, 250, 294, 336): x, y = cx + math.sin(rad(a)) * 13.0, cy + math.cos(rad(a)) * 13.0; brazier(x, y, 1.75, QUENTE, 1.7, 9.5)
for i in range(7): a = R.uniform(0, 360); r = R.uniform(3, 11.5); x, y = cx + math.sin(rad(a)) * r, cy + math.cos(rad(a)) * r; p = V(x, y, Hh(x, y) - .1); q = p + V(R.uniform(-.7, .7), R.uniform(-.7, .7), R.uniform(.7, 1.6)); tora(p, q, .028, 'madeira', 4)
marca('montaria', cx, cy + 1.5, 0); marca('entrada_montaria', .5, 47.4, 180); ossos(2.5, 60, 9, 1.6); ossos(-4, 67, 8, 1.4)
def portal(x, y, h=4.4, L=2.75):
    z = Hh(x, y)
    for s in (-1, 1): menir(x + s * L, y, h, .95, int(90 + s * 7 + y), 'cou_menir', 90, z=z); col(x + s * L, y, 1.0); cabeca_javali(x + s * L, y - .7, z + 2.5, 0, 1.)
    tora((x - L - .7, y, z + h - .25), (x + L + .7, y, z + h - .1), .3, 'cou_casca', 7)
def grade_portao(nome, x, y, L=4.3, h=3.4):
    z = Hh(x, y)
    with peca(nome, x, y, 0, z):
        for i in range(8): X = x - L / 2 + L * (i + .5) / 8; tora((X, y, z + .12), (X + R.uniform(-.05, .05), y, z + h), .13, 'cou_casca', 5); part('ferro', loft('p', [((X, y, z + .32), .15, .15), ((X, y, z - .12), 0, 0)], n=5), 1)
        for k in (.7, 1.9, 3.): tora((x - L / 2 - .1, y - .15, z + k), (x + L / 2 + .1, y - .15, z + k), .1, 'madeira', 5); part('ferro', loft('f', [((x - L / 2, y - .27, z + k), .05, .03), ((x + L / 2, y - .27, z + k), .05, .03)], n=4, front=(0, 0, 1)), 1)
portal(0, 50.6); grade_portao('portao_montaria', 0, 50.6); brazier(-3.9, 48.2, 1.5) if D1(-3.9, 48.2) < 1.2 else None; portal(0, 78.4, 4.8); grade_portao('portao_saida', 0, 78.4); marca('portao_montaria', 0, 50.6); marca('portao_saida', 0, 78.4)
for s in (-1, 1): brazier(s * 1.95, 83.4, 1.5); estandarte(s * 2.25, 80.4, 0, 3.6, 1.1)
marca('saida_pavilhao', 0, 86.4, 180); marca('de_pavilhao', 0, 82.4, 0); placa(-2.9, 76.2, 0, 'pavilhao', 1.6) if D1(-2.9, 76.2) < 1 else None
# ---------------- volta: atalho e segredo 3
def barricada(nome, x, y, rot, L, h, seed, forte=False):
    M = eul(0, 0, rot); z = Hh(x, y); g = lambda a, b, c: tuple(M @ V(a, b, c) + V(x, y, z))
    for s in (-1, 1): c = g(s * (L / 2 + .55), 0, 0); menir(c[0], c[1], h + .9, .72, seed + s, 'cou_menir', rot + 90, z=z); col(c[0], c[1], .95); q = g(s * (L / 2 + 1.9), .1, 0); pedregulho(q[0], q[1], 1.05, colide=True)
    with peca(nome, x, y, rot, z):
        for i in range(6): a = -L / 2 + L * (i + .5) / 6; b = R.uniform(-9, 9); q = V(0, 0, h * R.uniform(.85, 1.1)); tora(g(a, 0, -.2), g(a + math.sin(rad(b)) * h * .5, R.uniform(-.1, .1), q[2]), .15 if not forte else .2, 'cou_casca', 6)
        for k, (za, zb) in enumerate(((.5, .9), (1.3, 1.1), (1.75, 2.1))): tora(g(-L / 2 - .1, -.22, za), g(L / 2 + .1, -.24, zb), .11 if not forte else .16, 'madeira', 5)
        for s in (-1, 1): tora(g(s * L * .3, 1.35, -.1), g(s * L * .25, .1, h * .75), .09, 'madeira', 5)     # escoras do lado de dentro (+Y local)
        if forte: M2 = eul(0, 0, rot); f = M2 @ V(0, -1, 0); quadro('brasa', V(*g(0, -.42, 1.4)), math.atan2(f[1], f[0]), 1.15, 1.15)
barricada('barricada_atalho', 30.4, -69.2, 180 - 24, 2.9, 2.3, 200); marca('barricada_atalho', 30.4, -69.2, 180 - 24); marca('atalho_dentro', 31.4, -66.4, 0); marca('atalho_fora', 29.2, -72.2, 180); luz(28.4, -73.4, Hh(28.4, -73.4) + 1.9, QUENTE, 7, 0, 'fogo', 0)
barricada('barricada_segredo', 42.4, -31.6, 62 + 0, 2.5, 2.5, 220, True); marca('barricada_segredo', 42.4, -31.6, 62); marca('segredo_fora', 40, -30.4, 62)
arvore(57.4, -43.2, 8.5, 901, .75, brasa=None, cip=.2); velas(55.9, -42.7, None, 6); velas(56.3, -44.6, None, 5, k=0); velas(57., -41.2, None, 5, k=0); cogumelos(52, -38, 6); cogumelos(53.6, -45.2, 6, .4); marca('segredo3', 54.6, -42, 60); luz(54.6, -42, Hh(54.6, -42) + 2, VERDE, 8, .9, 'verde', 0)
for i in range(9):                                       # fitas, colheres e trouxas que o povo amarrou na árvore
    a = R.uniform(0, 6.28); r = R.uniform(1.2, 2.8); x, y = 57.4 + math.cos(a) * r, -43.2 + math.sin(a) * r; z = Hh(x, y) + R.uniform(2.6, 3.5); L = R.uniform(.7, 1.5); corda([(x, y, z + 1.4), (x, y, z - L + .5)], .014); q = V(x, y, z - L + .5); b = R.uniform(0, 3); l = V(math.cos(b), math.sin(b), 0) * .13; add('cou_trapo', [q - l, q + l, q + l * .7 + V(0, 0, -.7), q - l * .9 + V(0, 0, -.6)], [[0, 1, 2, 3]], [[(0, 1), (1, 1), (1, 0), (0, 0)]], 30)
quadro('giz', (39.6, -33.4, Hh(39.6, -33.4) + 1.7), rad(150), .55, .85)
for x, y in ((28.4, -7.4), (38.6, -25.2), (31., -44.6), (34.6, -57.4)): brazier(x, y, 1.4)
cerca([(33.6, -9.2), (36.2, -14.6), (38.4, -20.8)], 1.1, False); cerca([(31.4, -28.6), (30.2, -34.8), (30.4, -40)], 1.1, False); cerca([(38.6, -48.4), (38.9, -55.6)], 1.1, False); placa(36.6, -50.4, -70, 'ladrao', 1.6); ossos(33.4, -36.4, 7, .9); pedregulho(35., -18.6, .7); boneco_ps = ((38., -44.5, 90),)
brazier(25.6, -79.4, 1.4)
marca('de_vila', 20, -90.2, 180); marca('inicio', 20, -90.2, 180); marca('saida_vila', 20, -92.4, 0)
# ---------------- o Carvalho do Brasão, no morro do meio: ponto de orientação da zona inteira
def carvalho(x, y, h, r, seed):
    q = random.Random(seed); z = Hh(x, y) - .8; ph = 1.; c = V(x, y, z); pts = [((x, y, z), r * 2.1, r * 2.1, (0, 0, 1)), ((x, y, z + 1.6), r * 1.15, r * 1.15, (0, 0, 1))]; eixo = [V(x, y, z + 1.6)]
    for i in range(4): a = ph + i * 1.9; eixo.append(eixo[-1] + V(math.cos(a) * .9, math.sin(a) * .9, h * .13)); k = r * (1.05 - .13 * i); pts.append((tuple(eixo[-1]), k, k * .85))
    pts.append((tuple(eixo[-1] + V(0, 0, .6)), 0, 0)); part('cou_marco', loft('t', pts, n=10, shape=lambda u, v: 1 + .16 * math.sin(2 * math.pi * (4 * u + 1.2 * v))), .3, ang=80)
    for k in range(7):
        a = k * .898 + .3; d = V(math.cos(a), math.sin(a), q.uniform(.25, .8)); p = V(*eixo[2 + k % 3]); L = h * q.uniform(.4, .58); rr = r * .5; L_ = [(tuple(p), rr, rr)]
        for i in range(4): d = d + V(math.cos(a + (1.7 if i % 2 else -1.7)), math.sin(a + (1.7 if i % 2 else -1.7)), .42 * (1 if i % 2 else -.45)) * .55; d /= np.linalg.norm(d); p = p + d * L / 4; kk = rr * (1 - (i + 1) / 4.6); L_.append((tuple(p), kk, kk))
        part('cou_marco', loft('g', L_, n=5), .4, ang=80)
        for i in (2, 3, 4): b = V(*L_[i][0]); e = q.uniform(0, 6.28); u = d * .4 + V(math.cos(e), math.sin(e), q.uniform(.1, .7)); u /= np.linalg.norm(u); s = h * q.uniform(.2, .3); lado = V(-u[1], u[0], 0); lado /= np.linalg.norm(lado); u0, u1 = FOL['galho']; add('cou_marco_folha', [b - lado * s * .5, b + lado * s * .5, b + lado * s * .5 + u * s, b - lado * s * .5 + u * s], [[0, 1, 2, 3]], [[(u0 + .004, .01), (u1 - .004, .01), (u1 - .004, .99), (u0 + .004, .99)]], 180)
        if k % 2 == 0: b = V(*L_[3][0]); corda([b, b - V(0, 0, 1.6)], .04, 'ferro'); luz(b[0], b[1], b[2] - 1.9, (1., .3, .1), 9, .9, 'fogo', .7)
        else: b = V(*L_[2][0]); carcaca(b[0], b[1], b[2] - .7, k * 40, 1.5)
carvalho(8, -15, 15.5, 1.35, 5)
# ================================================================== mata
HEROIS = [  # x, y, altura, raio, inclinação, brasão (graus)
    (14.6, -86.5, 8.5, .5, (.25, .1), -20), (24.8, -81.5, 9, .55, (-.3, .1), 200), (12.4, -78.2, 8, .5, (.15, .3), None), (4.4, -73.6, 8.5, .55, (.2, .25), -60), (12.2, -65.2, 9, .55, (-.3, -.2), 215), (8.6, -57.6, 8, .5, (-.35, -.1), 190), (-5.4, -64.6, 9, .55, (.3, .1), 0), (-1.2, -53, 8.5, .5, (-.3, .1), 200), (-11.4, -55.4, 9, .6, (.3, .1), 10), (-13.6, -63.6, 8, .5, (-.2, -.2), None), (-23.2, -64.6, 8, .5, (.3, 0), None), (-22.6, -53, 8.5, .55, (.25, .2), None), (-13, -73.6, 8, .5, (.1, -.3), None), (-2, -75.2, 7.5, .45, (0, -.3), None),
    (-24.6, -45, 9.5, .6, (.25, .25), 40), (-5.6, -34.4, 9, .62, (-.2, 0), 200), (-31.4, -36.6, 9, .55, (.3, .1), 20), (-22, -22.4, 9, .6, (.1, -.25), None), (-9.8, -21, 8.5, .5, (0, -.3), None), (4.6, -46.4, 8.5, .5, (-.35, 0), None), (5.8, -30.4, 9, .55, (-.35, -.1), None), (-33.8, -31, 8.5, .5, (0, .3), None), (-30.6, -22.6, 8, .5, (-.2, -.1), None),
    (-43.4, -25, 9, .55, (.25, .1), -30), (-52.6, -18.8, 9.5, .6, (.3, 0), None), (-54.4, 1.4, 9.5, .6, (.3, -.2), None), (-44.8, 6.2, 9, .55, (.1, -.35), None), (-36.4, 6.4, 8.5, .55, (.1, -.3), -90), (-38.6, -3.4, 8, .5, (.1, .1), 230), (-23.6, -14, 8.5, .5, (-.35, 0), None), (-22.4, -2, 9, .55, (-.3, .1), None),
    (-20.6, 3, 8.5, .5, (0, .3), None), (-9.8, 3.8, 9, .55, (.1, .35), -90 + 180), (.4, 3.6, 8.5, .5, (0, .3), None), (8.4, 3, 9, .5, (.1, .25), None), (9.8, 13.2, 8.5, .5, (0, -.2), None),
    (11.4, -7.4, 9, .55, (.3, .2), None), (23.8, -8.6, 9.5, .6, (0, .3), None), (36.4, 3.2, 9.5, .6, (-.35, 0), 180), (31.8, 17, 9, .55, (-.2, -.2), None), (22.2, 17.2, 9, .55, (-.25, 0), None), (42.6, 9.6, 9, .55, (-.3, .1), None), (37, 19.4, 8.5, .5, (.1, -.35), None),
    (20.6, 25, 8.5, .5, (-.3, 0), None), (11.8, 20.6, 8.5, .5, (.3, 0), None), (2.2, 36.6, 8.5, .5, (.3, 0), None), (10.4, 43.2, 9, .55, (-.3, -.1), None), (-4.8, 45.2, 8.5, .5, (.3, 0), -30), (5.6, 48.6, 8, .5, (-.2, 0), None),
    (-29.6, 40.6, 8.5, .5, (.2, .1), None), (-41.4, 48.4, 9, .55, (.3, 0), None), (-33.2, 58, 9.5, .6, (0, -.3), None), (-24, 50.6, 8, .5, (.1, .3), None), (-24.4, 57.4, 8.5, .5, (.3, 0), None),
    (27, -12.4, 9, .55, (.3, 0), None), (34.8, -16, 0, 0, None, None), (40.4, -18, 9, .55, (-.3, 0), 180), (30.6, -23, 9, .5, (.3, 0), None), (29.4, -47, 9, .55, (.3, 0), 0), (40, -58.4, 9, .55, (-.35, 0), None), (28, -60.6, 8.5, .5, (.3, 0), None), (36.6, -70.4, 9, .55, (-.3, 0), None), (23.8, -73.6, 8.5, .5, (.3, -.1), None), (46.4, -39.6, 8.5, .5, (.2, .2), None), (48, -30.6, 8.5, .5, (0, -.3), None), (60.4, -37, 9, .55, (-.3, 0), None), (-6.4, 91, 9, .55, (.3, 0), None), (6.6, 88, 9, .55, (-.3, 0), None)]
PLANTAS = [(*ORAT, 2.2)]
for i, (x, y, h, r, inc, br) in enumerate(HEROIS):
    if h: arvore(x, y, h, 300 + i, r, 0, D1(x, y) < 1.2, inc, br); PLANTAS.append((x, y, 2.6))
boneco(-3.4, -65.2, Hh(-3.4, -65.2) + 4.3, 30); boneco(39.2, -57.4, Hh(39.2, -57.4) + 4.2, -90)
for x, y, z in ((-21.8, -50.8, 4.6), (-35.2, 4.2, 4.6), (-9.6, 6.6, 4.8), (28.6, -14.6, 4.6)): carcaca(x, y, Hh(x, y) + z, R.uniform(0, 360), 1.05)
for x, y, z in ((13.6, -78., 4.3), (-4.6, -61.8, 4.6), (-1.6, 6.2, 4.4), (32.6, -46.2, 4.4), (-29.4, -22.4, 4.4)): lanterna_pendurada((x, y, Hh(x, y) + z), 1.7)
def livre_de(x, y, r):
    if any(math.hypot(x - a, y - b) < r + q for a, b, q in PLANTAS): return False
    return not any(math.hypot(x - c[0], -y - c[1]) < r * .5 + c[2] for c in COL) and not any(np.hypot(x - s[0] - (s[2] - s[0]) * t, -y - s[1] - (s[3] - s[1]) * t) < 1. for s in SEG for t in [min(1, max(0, ((x - s[0]) * (s[2] - s[0]) + (-y - s[1]) * (s[3] - s[1])) / max(1e-6, (s[2] - s[0]) ** 2 + (s[3] - s[1]) ** 2)))])
def espalha(n, d0, d1, esp, f, rio_=8.5, tent=30000, area=None):
    x0, x1, y0, y1 = area or CFG['lim']; q = np.random.default_rng(int(esp * 100 + n)); X, Y = q.uniform(x0, x1, tent), q.uniform(y0, y1, tent); D = dist(X, Y); ds = rio(X, Y)[0]; k = 0
    for x, y in zip(X[(D > d0) & (D < d1) & (ds > rio_)], Y[(D > d0) & (D < d1) & (ds > rio_)]):
        if k >= n: break
        if livre_de(x, y, esp): f(float(x), float(y), k); PLANTAS.append((x, y, esp)); k += 1
    return k
def dentro(x, y): e = .5; g = V(D1(x + e, y) - D1(x - e, y), D1(x, y + e) - D1(x, y - e)); g /= max(1e-6, np.linalg.norm(g)); return -g
FORA_ANEL = lambda x, y: math.hypot(x - CIRCULO[0], y - CIRCULO[1]) > 17.5
def beira(x, y, k): 
    if FORA_ANEL(x, y): g = dentro(x, y) * R.uniform(.05, .32); arvore(x, y, R.uniform(6.5, 9.5), 500 + k, R.uniform(.34, .52), 0 if k % 11 == 0 else 1, False, tuple(g), None, .35)
def longe_(x, y, k): (arvore(x, y, R.uniform(7.5, 11), 900 + k, R.uniform(.36, .55), 1, False, None, None, 0) if FORA_ANEL(x, y) else None)
print('## beira', espalha(104, 1.3, 3.4, 2.0, beira), 'fundo', espalha(34, 3.6, 8.5, 3.2, longe_))
# parede de mata em três fileiras de cartões
def cartao(x, y, k, w=13., h=10.5):
    if not FORA_ANEL(x, y): return
    g = dentro(x, y); l = V(-g[1], g[0], 0) * w / 2; z = min(Hh(x, y), Hh(x + l[0], y + l[1]), Hh(x - l[0], y - l[1])) - .4; u = int(R.random() * 4) / 4; hh = h * R.uniform(.85, 1.25); u, du = (u, .25) if R.random() < .5 else (u + .25, -.25); b = V(x, y, z); add('cou_fundo', [b - l, b + l, b + l + V(0, 0, hh), b - l + V(0, 0, hh)], [[0, 1, 2, 3]], [[(u, .0), (u + du, .0), (u + du, .985), (u, .985)]], 180)
PLANTAS_ = list(PLANTAS); PLANTAS[:] = []; print('## cartões', espalha(120, 7., 9.5, 3.9, cartao), espalha(110, 13, 17, 4.3, lambda x, y, k: cartao(x, y, k, 15, 13)), espalha(70, 22, 30, 6, lambda x, y, k: cartao(x, y, k, 22, 17)))
# mato: capim, samambaia, espinheiro, pedra
def mato(x, y, k):
    s = R.uniform(.55, 1.15)
    if R.random() < .3: a = R.uniform(0, 3.14); [carta('samambaia', (x, y, Hh(x, y) - .06), V(math.cos(b), math.sin(b), 0) * s * 1.7, (R.uniform(-.1, .1), R.uniform(-.1, .1), s * 1.05)) for b in (a, a + 1.57)]
    else: tuft(x, y, s)
SEM = lambda f, folga=.35: (lambda x, y, k: f(x, y, k) if T1(x, y) > folga else None)
PLANTAS0 = list(PLANTAS); PLANTAS[:] = []; print('## mato', espalha(620, -2.6, 1.6, .5, SEM(mato), 6.5))
def alto(x, y, k): tuft(x, y, R.uniform(1.15, 1.6))
for a, b, r in rota(1.7, *VALETA[1:]) + rota(1.7, (1, -43), (3, -35), (-2, -27)) + rota(1.7, (-27.5, -19), (-26, -8), (-27, 2)):
    L = math.dist(a, b); d = (V(*b) - V(*a)) / L; nr = V(-d[1], d[0])
    for i in range(int(L * 1.5)): t = R.uniform(0, L); s = R.choice((-1, 1)); p = V(*a) + d * t + nr * s * R.uniform(.75, 1.9); tuft(p[0], p[1], R.uniform(.95, 1.45))
def espinheiro(x, y, k): s = R.uniform(1.6, 2.6); a = R.uniform(0, 3.14); [carta('espinho', (x, y, Hh(x, y) - .15), V(math.cos(b), math.sin(b), 0) * s * 1.25, (0, 0, s * .85)) for b in (a, a + 1.4)]
print('## espinho', espalha(210, .7, 2.6, 1.0, espinheiro, 7.), 'pedra', espalha(60, .3, 2.2, 1.6, lambda x, y, k: pedregulho(x, y, R.uniform(.35, 1.0), colide=False), 5), 'ravina', espalha(26, 1.5, 9, 1.7, lambda x, y, k: pedregulho(x, y, R.uniform(.6, 1.5), colide=False), 1.5))
for i in range(26): t = R.uniform(.05, .8); p = pts[int(t * len(pts))]; a = R.uniform(0, 6.28); r = R.uniform(2.6, 5.5); x, y = p[0] + math.cos(a) * r, p[1] + math.sin(a) * r; (carta('samambaia', (x, y, Hh(x, y) - .1), V(math.cos(a), math.sin(a), 0) * 2.6, (0, 0, 1.6)) if D1(x, y) > 1 else None)
# ---------------- o pavilhão e as torres ao longe
def longe_torres():
    for x, y, r, h, rf, l in ((-16, 142, 5.5, 34, 15, 8), (0, 150, 8, 50, 22, 12), (15, 143, 5.5, 37, 16, 8), (32, 150, 4.5, 27, 12, 5), (-34, 150, 4.5, 26, 12, 5), (7, 134, 3.6, 24, 10, 5), (-88, 60, 5, 30, 14, 5), (92, -20, 5, 32, 14, 5)): tower(x, y, r, h, 7, rf, y > 100 and x in (0, 7, -16), l, base=6., sc=.16, collide=False)
    for a, b, h in (((-34, 150), (-16, 142), 15), ((-16, 142), (7, 134), 17), ((7, 134), (15, 143), 18), ((15, 143), (32, 150), 14)): wall(a, b, h, 2.4, .12, step=5, sc=.16, base=6., collide=False)
far(longe_torres)
# ================================================================== marcas de inimigos e rotas (x, y, rot)
for n, x, y, rot in (('bat1', 8.6, -69.6, 130), ('r1a', 13.6, -73, 0), ('r1b', 2.4, -66.4, 0), ('bat2', 1.0, -59.6, 100), ('bat3', 4.4, -59, -160), ('bat4', -24.4, -28, 60), ('r4a', -28.4, -31.4, 0), ('r4b', -19.2, -29.2, 0), ('r4c', -10.8, -31.4, 0),
    ('sab1', -39.6, -15.4, 20), ('r5a', -37, -16.6, 0), ('r5b', -45.4, -10.2, 0), ('r5c', -42.6, -4.4, 0), ('r5d', -36.6, -9.4, 0), ('sab2', -46.6, -7.2, 80), ('sab3', -46.4, -3.6, 60), ('bat5', -40.6, -1.6, 150), ('bes2', 3.2, 8.2, -90), ('sab4', -6.4, 9.6, -80), ('r6a', -13.6, 7.6, 0), ('r6b', -4.4, 8.8, 0),
    ('monteiro1', 20.6, 1.6, -90), ('rm1', 13.4, 5.6, 0), ('rm2', 25.4, 2.4, 0), ('rm3', 24.2, 9.6, 0), ('bat6', 16.4, 12.6, 200), ('bat7', 35.4, -26.2, 160), ('r7a', 33.4, -38.6, 0), ('r7b', 32.4, -13, 0), ('sab5', 34.8, -52, 170), ('item_valeta', -19.4, -57.4, 0), ('item_canil', -47.6, -13.8, 0)): marca(n, x, y, rot)
# ================================================================== exportação
def mapa(fn):
    """planta da zona, para conferir o traçado"""
    x0, x1, y0, y1 = CFG['lim']; s = 9; X, Y = np.meshgrid(np.arange(x0, x1, 1 / s), np.arange(y1, y0, -1 / s)); D = dist(X, Y); Z = hgt(X, Y); T = pathd(X, Y); c = np.zeros(X.shape + (3,)); g = np.clip((Z + 6) / 16, 0, 1); c[...] = (g * .45)[..., None]; c = mix(c, V(.35, .42, .30) * (.5 + g[..., None]), (D < .1) * 1.); c = mix(c, V(.62, .5, .36) * (.5 + g[..., None]), ((D < .1) & (T < 0)) * 1.); c = np.where((np.abs((Z * 1.) % 1) < .06)[..., None], c * .7, c)
    im = Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(im); P = lambda x, y: ((x - x0) * s, (y1 - y) * s); f = fonte(13)
    for x, z, r in COL: a, b = P(x, -z); q = (r - .3 + .02) * s; d.ellipse([a - q, b - q, a + q, b + q], outline=(255, 120, 90))
    for a, b, e, g_, w in SEG: d.line([P(a, -b), P(e, -g_)], fill=(255, 60, 60), width=max(2, int((w - .32) * 2 * s)))
    for q in LUZ: a, b = P(q['p'][0], -q['p'][2]); r = 6 if q['k'] > 0 else 2; d.ellipse([a - r, b - r, a + r, b + r], fill=tuple(int(v * 255) for v in q['c']))
    for n, m in MARCA.items(): a, b = P(m[0], -m[1]); d.ellipse([a - 3, b - 3, a + 3, b + 3], fill=(255, 255, 255)); d.line([(a, b), (a + math.sin(m[2]) * 12, b + math.cos(m[2]) * 12)], fill=(255, 255, 255)); d.text((a + 5, b - 7), n, font=f, fill=(255, 255, 255))
    im.save(fn, quality=88)
FASE[0] = 'alt'
if os.environ.get('MAPA'): mapa(os.environ['MAPA'])
RAP = bool(os.environ.get('RAPIDO')); FORA = ('capim', 'cartoes', 'folhas', 'janela', 'longe_janela', 'cou_fundo', 'cou_placas', 'cou_brilho', 'cou_agua', 'cou_marco_folha', 'cou_trapo')
conta = {}; 
for m in G: conta[m] = sum(len(f) - 2 for f in G[m]['f'])
print('## por lugar', CONTA); print('## antes', sum(conta.values()), sorted(((v, k) for k, v in conta.items()), reverse=True)[:16])
if not os.environ.get('SO_MAPA'):
    exporta('z_coutada', amostras=4 if RAP else 40, sem_ao=FORA)
    # acabamento do arquivo: nome próprio para o atlas de folhas, grade de alturas mais curta
    arq = os.path.join(OUT, 'z_coutada.json'); o = json.load(open(arq)); o['g']['cou_folhas'] = o['g'].pop('folhas'); a = o['alt']; a['d'] = [int(v) if v > 4 else v for v in [min(v, 9) for v in a['d']]]; a['h'] = [h if d < 3 else round(h, 1) for h, d in zip(a['h'], a['d'])]
    for n, g in o['g'].items():                          # funde vértices que só diferem por um triz de oclusão
        P = np.array(g['p']).reshape(-1, 3); N = np.array(g['n']).reshape(-1, 3); U = np.array(g['uv']).reshape(-1, 2); K = np.concatenate([P, np.round(N / 9), np.round(U / 2)], 1).astype(int); _, um, inv, qt = np.unique(K, axis=0, return_index=True, return_inverse=True, return_counts=True); inv = inv.ravel(); med = lambda v: np.bincount(inv, np.array(v, float)) / qt; ordem = np.argsort(um); pos = np.empty_like(ordem); pos[ordem] = np.arange(len(ordem)); um = um[ordem]; T_ = pos[inv][np.array(g['i'])].reshape(-1, 3); T_ = T_[(T_[:, 0] != T_[:, 1]) & (T_[:, 1] != T_[:, 2]) & (T_[:, 0] != T_[:, 2])]
        g.update(p=P[um].ravel().tolist(), n=(np.round(N[um] / 2) * 2).astype(int).ravel().tolist(), uv=U[um].ravel().tolist(), c=np.round(med(g['c'])[ordem]).astype(int).tolist(), i=T_.ravel().tolist()); (g.update(g=np.round(med(g['g'])[ordem]).astype(int).tolist()) if 'g' in g else None)
        if n in ('cou_folhas', 'capim', 'cou_fundo', 'cou_marco_folha'): g['n'] = [int(v) for v in g['n']]
    tri, ver = (sum(len(g[k]) for g in o['g'].values()) // 3 for k in 'ip')
    def curto(v, t): v = np.array(v); lim = np.iinfo(t); assert v.min() >= lim.min and v.max() <= lim.max, (v.min(), v.max(), t); return base64.b64encode(v.astype(t).tobytes()).decode()
    o['g'] = {n: {k: curto(v, dict(p='<i2', uv='<i2', i='<u2', n='i1', c='u1', g='i1')[k]) for k, v in g.items()} for n, g in o['g'].items()}      # malhas em binário (base64): coutada.js abre em 'monta'
    json.dump(o, open(arq, 'w'), separators=(',', ':')); print('## final', os.path.getsize(arq) // 1024, 'KB', tri, 'tris', ver, 'vértices', len(COL), 'col', len(SEG), 'seg', len(LUZ), 'luz')
