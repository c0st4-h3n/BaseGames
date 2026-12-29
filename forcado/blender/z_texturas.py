"""Texturas novas das zonas canil, vila e pavilhão (prefixo t_zon_). Rode: ferramentas/bl.sh z_texturas"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cena import *
S2 = 512
def foto(pid, n=S2, kind='Color'): return np.asarray(Image.open(os.path.join(PHOTOS, pid, f'{pid}_1K-JPG_{kind}.jpg')).convert('RGB').resize((n, n), Image.LANCZOS), float) / 255
def per(n, fx, fy, s=0, o=4, g=.5):
    """ruído que se repete nas duas direções; fx, fy = manchas por ladrilho"""
    y, x = np.mgrid[0:n, 0:n] / n * 2 * math.pi; a, b = fx / 6.28 * 1.6, fy / 6.28 * 1.6
    return fbm(np.stack([np.cos(x) * a + s, np.sin(x) * a + np.cos(y) * b + s * .7, np.sin(y) * b + s * 1.3], -1) + 20, o, g)
def relevo(h, k=6., d=2): return 1 + np.clip(((np.roll(h, d, 0) - np.roll(h, -d, 0)) * -1. - (np.roll(h, d, 1) - np.roll(h, -d, 1)) * .5) * k, -.75, .9)
def grava(nome, c, expo=.27, k=1.25, size=256):
    c = np.asarray(Image.fromarray((np.clip(c / max(np.percentile(c, 99.7), 1e-3) * .85, 0, 1) * 255).astype(np.uint8)).resize((size, size), Image.BOX), float) / 255
    c = np.clip(tone(c, np.ones(c.shape[:2], bool), expo, k), 0, 1); Image.fromarray((c * 255).astype(np.uint8)).save(os.path.join(OUT, nome + '.jpg'), quality=86, subsampling=0); print('##', nome, size, os.path.getsize(os.path.join(OUT, nome + '.jpg')) // 1024, 'KB')
n = S2; Y, X = np.mgrid[0:n, 0:n] / n; g3 = lambda a: a[..., None]
# ------------------------------------------------------------------ tábuas em pé: veio vertical, vãos escuros, pregos
def tabuas():
    r = random.Random(4); cortes = [0, .17, .37, .55, .72, .88, 1.]; w = np.rot90(foto('Wood051')); w2 = np.rot90(foto('Wood094')); c = np.zeros((n, n, 3)); h = np.zeros((n, n))
    for i in range(6):
        a, b = int(cortes[i] * n), int(cortes[i + 1] * n); o = r.randrange(n); t = r.uniform(.72, 1.35); q = np.roll(w * .72 + w2 * .22, (o, o // 2), (0, 1))[:, a:b]; c[:, a:b] = q * t * np.array([1, r.uniform(.9, 1), r.uniform(.8, .95)]); u = np.linspace(0, 1, b - a); h[:, a:b] = np.minimum(1, np.minimum(u, 1 - u) * (b - a) / 7.)[None]
    v = per(n, 60, 3, 2, 3); l = lum(c); hh = h * .5 + v * .30 + l * .9; c = c * g3(relevo(hh, 3.2, 2)) * g3(.25 + .75 * sm(0, .8, h)) * g3(.55 + .9 * per(n, 9, 4, 8)); c *= g3(1 - .55 * sm(.6, .75, per(n, 22, 3, 14, 4)))
    for i in range(6):
        x = (cortes[i] + cortes[i + 1]) / 2
        for y in (.09, .59):
            d = np.hypot((X - x + .5) % 1 - .5, (Y - y + .5) % 1 - .5) * n; c *= g3(1 - .8 * sm(9, 3, d)); c += g3(.35 * sm(4, 1.5, np.hypot((X - x + .003 + .5) % 1 - .5, (Y - y + .003 + .5) % 1 - .5) * n))
    grava('t_zon_tabua', c, .22, 1.3)
# ------------------------------------------------------------------ reboco de barro caído, com ripas aparecendo
def reboco():
    p = foto('Plaster001') * np.array([.92, .84, .70]); m = per(n, 5, 5, 3, 5, .58); racha = sm(.012, .0, np.abs(per(n, 6, 7, 31, 4) - .5)) * sm(.44, .56, per(n, 3, 3, 40)); h = per(n, 40, 40, 5, 3) * .4
    c = p * g3(.45 + 1.0 * per(n, 7, 7, 12, 5, .6)) * g3(relevo(h, 3.5, 2)); b = sm(.60, .625, m); ripas = np.abs((Y * 22 + .25 * np.sin(X * 6.283 * 3)) % 1 - .5) * 2; barro = np.array([.42, .30, .20]) * g3(.35 + .9 * ripas) * g3(.6 + .8 * per(n, 30, 30, 50))
    c = mix(c, barro, b); borda = sm(.585, .60, m) * (1 - b); c = c * g3(1 + .55 * sm(.57, .60, m) * (1 - b)) * g3(1 - .75 * sm(.60, .612, m) * sm(.65, .62, m)); c *= g3(1 - .8 * racha * (1 - b)); esc = sm(.52, .7, per(n, 26, 3, 60, 4)); c *= g3(1 - .5 * esc) * mix(np.ones(3), np.array([.78, .84, .70]), g3(sm(.45, .8, per(n, 4, 4, 70)))); grava('t_zon_reboco', c, .27, 1.3, 512)
# ------------------------------------------------------------------ colmo: fiadas de palha com barra escura embaixo de cada uma
def palha():
    fi = per(n, 120, 5, 3, 3, .6); f2 = per(n, 60, 9, 9, 3); q = Y * 4 + .10 * per(n, 14, 2, 5, 3) - .04; k = q % 1; l = np.floor(q) % 4; bico = k + .22 * (per(n, 90, 2, 11, 2) - .5); c = mix(np.array([.30, .24, .13]), np.array([.86, .74, .44]), g3(sm(.28, .72, fi * .6 + f2 * .4)))
    s = .35 + .85 * sm(0, .75, bico) ; s = np.where(bico > .95, .25, s); c = c * g3(s) * g3(.65 + .7 * per(n, 6, 5, 21)) * g3(relevo(fi, 1.8, 1)); c = mix(c, c * np.array([.55, .66, .42]), g3(sm(.48, .80, per(n, 5, 4, 33)))); grava('t_zon_palha', c, .24, 1.3)
# ------------------------------------------------------------------ feno solto: talos em todas as direções, com buracos escuros
def feno():
    from PIL import ImageDraw
    r = random.Random(8); im = Image.new('RGB', (n * 2, n * 2), (26, 18, 9)); d = ImageDraw.Draw(im); N = n * 2; k = per(n, 5, 5, 60, 4)
    for i in range(5200):
        x, y, a, l = r.random() * N, r.random() * N, r.gauss(0, .75) + (1.57 if r.random() < .25 else 0), r.uniform(50, 190); u = (.25 + .75 * i / 5200) * (.45 + 1.1 * k[int(y / 2) % n, int(x / 2) % n]) * r.uniform(.6, 1.3); q = tuple(int(min(255, v * u)) for v in (226, 188, 104)); dx, dy = math.cos(a) * l / 2, math.sin(a) * l / 2; c = r.uniform(-14, 14)
        for ox in (-N, 0, N):
            for oy in (-N, 0, N):
                if -200 < x + ox < N + 200 and -200 < y + oy < N + 200: d.line([(x + ox - dx, y + oy - dy), (x + ox + c * .5, y + oy + c), (x + ox + dx, y + oy + dy)], fill=q, width=r.choice((4, 5, 7)))
    c = np.asarray(im.resize((n, n), Image.BOX), float) / 255; c *= g3(.6 + .8 * per(n, 4, 4, 9, 4)); grava('t_zon_feno', c, .25, 1.3)
# ------------------------------------------------------------------ pelo grosso
def pelo():
    y, x = np.mgrid[0:n, 0:n] / n; w = per(n, 5, 4, 3, 3); a = per(n, 90, 12, 7, 3, .62); b = np.asarray(a); ix = (np.arange(n)[None] + (w - .5) * 60).astype(int) % n; b = a[np.arange(n)[:, None], ix]; c = mix(np.array([.10, .07, .05]), np.array([.80, .60, .42]), g3(sm(.30, .72, b))); c *= g3(.45 + 1.1 * per(n, 8, 5, 15, 4)) * g3(relevo(b, 2.4, 1)); grava('t_zon_pelo', c, .21, 1.35)
# ------------------------------------------------------------------ pano de lã crua (as cores vêm do material no jogo)
def pano():
    f = per(n, 7, 1.6, 4, 3); d = np.sin(X * 6.283 * 5 + f * 9) * .5 + .5; t = lum(foto('Fabric030')); t = t / t.mean(); c = np.ones((n, n, 3)) * np.array([.80, .76, .68]) * g3(.42 + .8 * d) * g3(np.clip(t, .5, 1.6)) * g3(.55 + .9 * per(n, 12, 9, 6, 5, .6)); c *= g3(1 - .40 * sm(.50, .80, per(n, 6, 7, 17, 4))); grava('t_zon_pano', c, .27, 1.3)
# ------------------------------------------------------------------ lajes grandes de salão, gastas no meio
def laje():
    a = foto('Bricks108A'); h = lum(foto('Bricks108A', kind='Displacement')); l = g3(lum(a)); c = (l + (a - l) * .5) * np.array([1.05, .93, .84]) * g3(relevo(h, 3.5, 2)) * g3(.55 + .85 * per(n, 6, 6, 9, 5)); c = mix(c, c * np.array([.75, .36, .30]) * .75, g3(sm(.60, .70, per(n, 4, 4, 23, 4)) * .8)); grava('t_zon_laje', c, .25, 1.25, 512)
# ------------------------------------------------------------------ ouro velho lavrado
def ouro():
    a = lum(foto('Metal064')); b = per(n, 24, 24, 5, 4); t = (X * 6 + (np.floor(Y * 6) % 2) * .5) % 1 - .5; s = (Y * 6) % 1 - .5; fl = np.hypot(t, s); r = np.sin(fl * 26 - 1) * sm(.5, .2, fl); h = r * .25 + b * .5; c = mix(np.array([.16, .10, .05]), np.array([.98, .74, .30]), g3(sm(.25, .8, a * .5 + b * .5 + r * .18))) * g3(relevo(h, 3.4, 2)); c *= g3(.4 + 1.1 * per(n, 7, 7, 40, 4)); c = mix(c, c * np.array([.45, .75, .55]) * .6, g3(sm(.58, .7, per(n, 9, 9, 55)))); grava('t_zon_ouro', c, .25, 1.35)
# ------------------------------------------------------------------ osso
def osso():
    a = per(n, 30, 4, 5, 4); c = mix(np.array([.42, .33, .22]), np.array([.93, .86, .70]), g3(sm(.25, .55, per(n, 7, 5, 2, 4)))); c *= g3(.6 + .7 * a) * g3(1 - .7 * sm(.02, .0, np.abs(per(n, 14, 5, 9, 3) - .5))) * g3(relevo(a, 1.6, 1)); grava('t_zon_osso', c, .31, 1.2)
# ------------------------------------------------------------------ brasa: carvão com rachas acesas
def brasa():
    a = per(n, 11, 11, 5, 4, .55); cel = np.abs(a - .5) * 2; f = sm(.24, .0, cel); q = sm(.40, .62, per(n, 5, 5, 30)); c = np.array([.05, .03, .03]) * g3(.5 + per(n, 30, 30, 8)); fogo = mix(np.array([.85, .13, .02]), np.array([1., .72, .22]), g3(f * q)); c = c + fogo * g3(f * (.25 + .9 * q)); im = Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)).resize((256, 256), Image.BOX); im.save(os.path.join(OUT, 't_zon_brasa.jpg'), quality=86, subsampling=0); print('## t_zon_brasa')
# ------------------------------------------------------------------ tapete: vermelho gasto, barra dourada, javalis
def rosto(d, bicho, cx, cy, s, tinta, fundo):
    """brasões de frente, desenhados com o centro em (cx, cy) e meia-altura s"""
    P = lambda l: [(cx + x * s, cy + y * s) for x, y in l]; E = lambda l: P(l) + [(2 * cx - x, y) for x, y in P(l)[::-1]]
    def bola(x, y, rx, ry, f):
        for k in ((1, -1) if x else (1,)): d.ellipse([cx + (k * x - rx) * s, cy + (y - ry) * s, cx + (k * x + rx) * s, cy + (y + ry) * s], fill=f)
    if bicho == 'javali':
        d.polygon(E([(0, -.98), (-.10, -.78), (-.20, -1.0), (-.28, -.72), (-.56, -.98), (-.62, -.66), (-.44, -.44), (-.60, -.10), (-.62, .12), (-.44, .42), (-.34, .72), (-.20, .92), (0, .98)]), fill=tinta)
        for k in (1, -1): d.polygon([(cx + k * x * s, cy + y * s) for x, y in ((.14, -.20), (.46, -.38), (.42, -.16), (.22, -.08))], fill=fundo); d.polygon([(cx + k * x * s, cy + y * s) for x, y in ((.30, .58), (.52, .60), (.78, .30), (.86, -.12), (.62, .16), (.46, .34), (.34, .40))], fill=fundo); d.polygon([(cx + k * x * s, cy + y * s) for x, y in ((.34, .54), (.52, .53), (.71, .28), (.80, .02), (.60, .22), (.44, .40))], fill=tinta)
        d.ellipse([cx - .28 * s, cy + .48 * s, cx + .28 * s, cy + .88 * s], fill=fundo); d.ellipse([cx - .23 * s, cy + .53 * s, cx + .23 * s, cy + .83 * s], fill=tinta); bola(.10, .68, .055, .085, fundo); d.line(P([(-.16, .10), (0, .22), (.16, .10)]), fill=fundo, width=max(2, int(.05 * s))); d.line(P([(-.12, .30), (0, .40), (.12, .30)]), fill=fundo, width=max(2, int(.05 * s)))
    elif bicho == 'sapo':
        d.polygon(E([(0, -.30), (-.22, -.40), (-.70, -.36), (-.92, .02), (-.96, .30), (-.62, .62), (0, .74)]), fill=tinta); bola(.52, -.46, .32, .32, tinta); bola(.52, -.46, .20, .20, fundo); bola(.52, -.46, .07, .15, tinta); d.line(P([(-.88, .18), (-.4, .34), (0, .38), (.4, .34), (.88, .18)]), fill=fundo, width=max(3, int(.085 * s))); bola(.12, .06, .04, .05, fundo)
        d.polygon(E([(0, -.98), (-.12, -.68), (-.30, -.90), (-.30, -.52), (0, -.46)]), fill=tinta)
        for x, y in ((.3, .52), (.55, .44), (.12, .56)): bola(x, y, .05, .04, fundo)
    elif bicho == 'coruja':
        d.polygon(E([(0, -.62), (-.30, -.70), (-.72, -1.0), (-.70, -.50), (-.78, -.10), (-.66, .42), (-.36, .82), (0, .98)]), fill=tinta); bola(.36, -.24, .33, .33, fundo); bola(.36, -.24, .25, .25, tinta); bola(.36, -.24, .13, .13, fundo); d.polygon(P([(-.13, -.02), (.13, -.02), (0, .34)]), fill=fundo)
        for j, y in enumerate((.40, .58, .76)):
            for x in range(-2 + j, 3 - j): d.arc([cx + (x * .22 - .11) * s, cy + (y - .1) * s, cx + (x * .22 + .11) * s, cy + (y + .1) * s], 0, 180, fill=fundo, width=max(2, int(.05 * s)))
    elif bicho == 'lampreia':
        d.line(P([(.0, .1), (.55, .55), (.35, .92), (-.30, .90), (-.72, .60), (-.86, .10), (-.70, -.45), (-.2, -.85), (.45, -.80), (.82, -.35)]), fill=tinta, width=int(.24 * s), joint='curve'); d.polygon(P([(.70, -.42), (.95, -.42), (.92, .12)]), fill=tinta); d.ellipse([cx - .52 * s, cy - .48 * s, cx + .52 * s, cy + .56 * s], fill=fundo); d.ellipse([cx - .46 * s, cy - .42 * s, cx + .46 * s, cy + .50 * s], fill=tinta); d.ellipse([cx - .32 * s, cy - .28 * s, cx + .32 * s, cy + .36 * s], fill=fundo)
        for r0, r1, m, f in ((.34, .17, 11, 0), (.15, .04, 6, .3)):
            for i in range(m): a = (i + f) * 6.283 / m; b = 3.1416 / m * .62; d.polygon([(cx + math.sin(a - b) * r0 * s, cy + .04 * s + math.cos(a - b) * r0 * s), (cx + math.sin(a + b) * r0 * s, cy + .04 * s + math.cos(a + b) * r0 * s), (cx + math.sin(a) * r1 * s, cy + .04 * s + math.cos(a) * r1 * s)], fill=tinta)
def tapete():
    W = 1024; im = Image.new('RGB', (W, W), (118, 22, 26)); d = ImageDraw.Draw(im); o = (190, 140, 56)
    for x0, x1, c in ((0, .035, (40, 14, 16)), (.035, .06, o), (.06, .13, (66, 14, 22)), (.13, .15, o)): [d.rectangle([a * W, 0, b * W, W], fill=c) for a, b in ((x0, x1), (1 - x1, 1 - x0))]
    for i in range(10): y = (i + .5) / 10 * W; [d.polygon([(x * W, y - 34), (x * W + 26, y), (x * W, y + 34), (x * W - 26, y)], fill=o) for x in (.095, .905)]
    for j in range(2):
        for i in range(2 if j else 1): rosto(d, 'javali', W * ((.32, .68)[i] if j else .5), W * (.25 + .5 * j), W * (.13 if j else .17), (176, 122, 48), (118, 22, 26))
        [d.polygon([(W * x, W * (.25 + .5 * j) - 26), (W * x + 18, W * (.25 + .5 * j)), (W * x, W * (.25 + .5 * j) + 26), (W * x - 18, W * (.25 + .5 * j))], fill=o) for x in ((.24, .76) if not j else (.5,))]
    a = np.asarray(im.resize((n, n), Image.BOX), float) / 255; t = lum(foto('Fabric061')); a = a * g3(np.clip(t / t.mean(), .5, 1.6)) * g3(.45 + 1.1 * per(n, 9, 9, 4, 5, .6)); a = mix(a, np.array([.20, .13, .10]) * g3(.6 + .6 * per(n, 40, 40, 9)), g3(sm(.58, .66, per(n, 7, 7, 27, 5)) * .85)); grava('t_zon_tapete', a, .22, 1.2, 512)
# ------------------------------------------------------------------ atlas de brasões e marcas pintadas, com transparência: 4 x 2 células
def brasoes():
    C_ = 512; at = Image.new('RGBA', (C_ * 4, C_ * 2), (0, 0, 0, 0)); esc = [(.06, .04), (.94, .04), (.94, .50), (.86, .72), (.70, .88), (.5, .985), (.30, .88), (.14, .72), (.06, .50)]; en = lambda k: [((x - .5) * k + .5, (y - .46) * k + .46) for x, y in esc]
    casas = [('javali', (116, 26, 22), (214, 190, 140)), ('sapo', (38, 74, 40), (196, 206, 132)), ('coruja', (34, 40, 84), (204, 206, 220)), ('lampreia', (24, 60, 66), (190, 196, 186))]
    for i, (b, f, t) in enumerate(casas):
        im = Image.new('RGBA', (C_, C_), (0, 0, 0, 0)); d = ImageDraw.Draw(im); q = lambda k: [(x * C_, y * C_) for x, y in en(k)]; d.polygon(q(1.), fill=(34, 28, 24, 255)); d.polygon(q(.945), fill=t + (255,)); d.polygon(q(.86), fill=f + (255,)); rosto(d, b, C_ * .5, C_ * .47, C_ * .30, t + (255,), f + (255,)); at.paste(im, (i * C_, 0))
    # 4: escudo de pedra raspado, com quatro riscos de garra por baixo da raspagem
    im = Image.new('RGBA', (C_, C_), (0, 0, 0, 0)); d = ImageDraw.Draw(im); q = lambda k: [(x * C_, y * C_) for x, y in en(k)]; d.polygon(q(1.), fill=(58, 58, 64, 255)); d.polygon(q(.93), fill=(150, 146, 140, 255)); d.polygon(q(.84), fill=(116, 112, 110, 255)); r = random.Random(3)
    for k in range(150): x, y = r.uniform(.16, .84) * C_, r.uniform(.10, .84) * C_; l = r.uniform(26, 90); v = r.choice((88, 98, 140, 160, 176)); d.line([(x, y), (x + l, y - l * .24 + r.uniform(-9, 9))], fill=(v, v - 3, v - 6, 255), width=r.randint(3, 11))
    for k in range(4): x = (.25 + k * .125) * C_; pts = [(x + 78 * u + 20 * math.sin(u * 2.6 + k), (.17 + .055 * abs(k - 1.4) + (.60 - .05 * abs(k - 1.2)) * u) * C_) for u in np.linspace(0, 1, 9)]; [d.line([pts[j], pts[j + 1]], fill=(22, 20, 24, 255), width=int(5 + 22 * math.sin(math.pi * (j + .7) / 9))) for j in range(8)]; [d.line([(pts[j][0] + 13, pts[j][1]), (pts[j + 1][0] + 13, pts[j + 1][1])], fill=(186, 182, 174, 255), width=4) for j in range(1, 7)]
    m = Image.new('L', (C_, C_), 0); ImageDraw.Draw(m).polygon(q(1.), fill=255); im.putalpha(Image.fromarray(np.minimum(np.asarray(m), np.asarray(im)[..., 3]))); at.paste(im, (0, C_))
    # 5: javali pintado a mão nas portas, escorrendo   6: riscos de contar dias   7: édito em pergaminho
    im = Image.new('RGBA', (C_, C_), (0, 0, 0, 0)); d = ImageDraw.Draw(im); v = (150, 18, 16, 255); rosto(d, 'javali', C_ * .5, C_ * .42, C_ * .36, v, (0, 0, 0, 0))
    for k in range(9): x = r.uniform(.26, .74) * C_; y = r.uniform(.45, .72) * C_; d.line([(x, y), (x + r.uniform(-4, 4), min(.98 * C_, y + r.uniform(60, 200)))], fill=v, width=r.randint(6, 12))
    at.paste(im, (C_, C_)); im = Image.new('RGBA', (C_, C_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for j in range(5):
        for i in range(5):
            x, y = (.08 + i * .18) * C_, (.06 + j * .19) * C_
            if j == 4 and i > 2: continue
            for k in range(4): d.line([(x + k * 15 + r.uniform(-3, 3), y + r.uniform(-4, 4)), (x + k * 15 + r.uniform(-5, 5), y + 70 + r.uniform(-8, 6))], fill=(206, 200, 184, 255), width=6)
            if not (j == 4 and i == 2): d.line([(x - 10, y + 58), (x + 58, y + 10)], fill=(206, 200, 184, 255), width=6)
    at.paste(im, (2 * C_, C_)); im = Image.new('RGBA', (C_, C_), (0, 0, 0, 0)); d = ImageDraw.Draw(im); bd = [(.10 + .02 * r.random(), .04 + i * .0) for i in range(1)]
    esq = [(.10 + r.uniform(-.015, .015), y) for y in np.linspace(.04, .96, 14)]; dr = [(.90 + r.uniform(-.015, .015), y) for y in np.linspace(.96, .04, 14)]; d.polygon([(x * C_, y * C_) for x, y in esq + dr], fill=(196, 172, 122, 255)); tx = (48, 26, 20, 255); fp = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'; ft = ImageFont.truetype(fp, 50) if os.path.exists(fp) else ImageFont.load_default(50); f2 = ImageFont.truetype(fp, 40) if os.path.exists(fp) else ft; rosto(d, 'javali', C_ * .5, C_ * .225, C_ * .15, (120, 20, 18, 255), (196, 172, 122, 255))
    for k, (s, f) in enumerate((('TODA CARNE', f2), ('É DO BARÃO', f2), ('os ossos', f2), ('também', f2))): b = d.textbbox((0, 0), s, font=f); d.text((C_ / 2 - b[2] / 2, C_ * (.44 + k * .115)), s, font=f, fill=tx)
    d.ellipse([C_ * .66, C_ * .80, C_ * .82, C_ * .94], fill=(140, 20, 18, 255)); at.paste(im, (3 * C_, C_))
    a = np.asarray(at, float) / 255; al = a[..., 3]; hh, ww = al.shape; y, x = np.mgrid[0:hh, 0:ww] / C_; p = np.stack([x * 1., y * 1., 0 * x], -1); de = fbm(p * 22 + 3, 5, .6); f = fbm(p * 5 + 30, 4); c = a[..., :3] * g3(.45 + 1.15 * fbm(p * 13 + 9, 5, .6)) * g3(.75 + .5 * fbm(p * 60, 2)); vivo = (al > .5)
    casc = sm(.60, .66, de * .75 + f * .25); cel = (np.floor(y) * 4 + np.floor(x)).astype(int); mad = np.array([.20, .13, .08]) * g3(.5 + 1. * fbm(p * np.array([40, 5, 1]) + 5, 3)); c = np.where(g3(cel < 4), mix(c, mad, g3(casc)), c)           # tinta descascada nos escudos
    al = np.where((cel == 5) | (cel == 6), al * sm(.70, .60, de * .7 + f * .3), al); ix = ndi.distance_transform_edt(~vivo, return_indices=True, return_distances=False); c = c[ix[0], ix[1]]
    k = Image.fromarray((np.clip(np.concatenate([c * .92, g3(al)], -1), 0, 1) * 255).astype(np.uint8)).resize((1024, 512), Image.BOX); q = k.quantize(200, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE); q.save(os.path.join(OUT, 't_zon_brasoes.png'), optimize=True); print('## t_zon_brasoes', os.path.getsize(os.path.join(OUT, 't_zon_brasoes.png')) // 1024, 'KB')
if __name__ == '__main__':
    for f in [globals()[a] for a in sys.argv[sys.argv.index('--') + 1:]] if '--' in sys.argv and len(sys.argv) > sys.argv.index('--') + 1 else (tabuas, reboco, palha, feno, pelo, pano, laje, ouro, osso, brasa, tapete, brasoes): f()
