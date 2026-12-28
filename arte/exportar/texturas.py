"""Texturas repetidas (1024 px = 1 m): massa com marca de dedo e massa seca rachada. So numpy."""
import math, os
import numpy as np
from PIL import Image
AQUI = os.path.dirname(os.path.abspath(__file__))
SAIDA = os.path.normpath(os.path.join(AQUI, '..', '..', 'jogo', 'arte'))
N = 1024
Y, X = np.mgrid[0:N, 0:N] / N             # em metros; Y cresce para baixo na imagem


def ruido(rng, onda, larg=.45):
    """Ruido que repete, com detalhe por volta de `onda` metros. Media 0, desvio 1."""
    f = np.fft.fftfreq(N, 1 / N); k = np.hypot(*np.meshgrid(f, f)); alvo = 1 / onda
    m = np.exp(-(np.log(np.maximum(k, 1e-6) / alvo) / larg) ** 2 / 2); m[0, 0] = 0
    a = np.fft.ifft2(np.fft.fft2(rng.standard_normal((N, N))) * m).real; return a / a.std()


def volta(d): return d - np.round(d)       # distancia no toro de 1 m
def suave(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def borrar(a, m):
    f = np.fft.fftfreq(N, 1 / N); kx, ky = np.meshgrid(f, f)
    return np.fft.ifft2(np.fft.fft2(a) * np.exp(-2 * (math.pi * m) ** 2 * (kx * kx + ky * ky))).real


def normal(h, forca=1.0):
    """Altura em metros -> normal OpenGL (Y para cima)."""
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * N / 2; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * N / 2
    n = np.stack([-dx * forca, dy * forca, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return Image.fromarray(np.round((n * .5 + .5) * 255).astype('u1'), 'RGB')


def massa():
    r = np.random.default_rng(4)
    h = .0036 * ruido(r, .30) + .0007 * ruido(r, .12) + .00007 * ruido(r, .03)
    # amassados: alisadas de polegar, compridas e rasas
    for _ in range(9):
        cx, cy, a = r.random(), r.random(), r.random() * math.pi; dx, dy = volta(X - cx), volta(Y - cy)
        u, v = dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a)
        h -= .0030 * np.exp(-(u / .11) ** 2 - (v / .045) ** 2)
    # dedadas: oval afundado com cristas em arco, tortas e falhadas
    pos = [(.14, .20), (.47, .09), (.80, .27), (.30, .52), (.66, .60), (.93, .72), (.17, .85)]; tx, ty = ruido(r, .07), ruido(r, .07); falha = ruido(r, .035)
    for i, (cx, cy) in enumerate(pos):
        cx, cy, a = cx + r.uniform(-.04, .04), cy + r.uniform(-.04, .04), r.uniform(-.9, .9) + (math.pi if i % 3 == 0 else 0)
        dx, dy = volta(X - cx), volta(Y - cy); u, v = dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a)
        ra, rb = r.uniform(.046, .058), r.uniform(.066, .082); d = np.hypot(u / ra, v / rb + .12 * (u / ra) ** 2)
        oval = (1 - suave(.38, 1.08, d + .10 * falha)) * r.uniform(.55, 1.0)
        # arcos: o centro das cristas fica fora do oval, perto da ponta, e a curva abre para baixo
        w = u + .0028 * tx; z = v + .0034 * ty; fase = np.hypot(w * 1.15, z + rb * r.uniform(.95, 1.25)) + .010 * np.sin(w * 42 + i)
        crista = np.sin(2 * math.pi * fase / .0112); crista = np.sign(crista) * np.abs(crista) ** .8
        h += oval * (.00052 * crista * (.62 + .38 * np.clip(.7 + falha * .5, 0, 1))) - .0019 * (1 - suave(.1, 1.15, d)) + .0003 * np.exp(-((d - 1.1) / .2) ** 2)
    normal(h, 1.2).save(os.path.join(SAIDA, 'massa_normal.png'), optimize=True)


def celulas(r, g, jit):
    """Sementes numa grade torta que repete; devolve distancia ate a borda da celula e o numero da celula."""
    s = np.array([((i + .5 + (.5 if j % 2 else 0) * .8 + r.uniform(-jit, jit)) / g, (j + .5 + r.uniform(-jit, jit)) / g) for j in range(g) for i in range(g)]) % 1
    ent = .011 * ruido(r, .19), .011 * ruido(r, .19); fino = .0011 * ruido(r, .045), .0011 * ruido(r, .045)
    px, py = X + ent[0] + fino[0], Y + ent[1] + fino[1]
    d = np.stack([np.hypot(volta(px - a), volta(py - b)) for a, b in s]); q = np.argmin(d, 0)
    bx, by = volta(s[q][..., 0] - px), volta(s[q][..., 1] - py); borda = np.full((N, N), 9.)
    for k, (a, b) in enumerate(s):
        ox, oy = volta(a - px), volta(b - py); ex, ey = ox - bx, oy - by; c = np.hypot(ex, ey)
        e = np.where((q == k) | (c < 1e-6), 9., ((bx + ox) * ex + (by + oy) * ey) / 2 / np.maximum(c, 1e-6)); borda = np.minimum(borda, e)
    return borda, q, s


def seca():
    r = np.random.default_rng(12); b, q, s = celulas(r, 4, .30); n = len(s)
    larg = np.clip(.0078 + .0030 * ruido(r, .22), .0034, .0130)              # meia largura: abre e fecha ao longo da rachadura
    m = suave(larg * .55, larg * 1.45 + .0025, b)
    # trincas finas que nascem da borda e morrem no meio da placa
    b2, _, _ = celulas(np.random.default_rng(31), 7, .38); vivo = suave(.55, 1.5, ruido(np.random.default_rng(8), .17)); fina = 1 - (1 - suave(.0008, .0060, b2)) * vivo * .75
    m = m * fina
    placa = r.uniform(-1, 1, n)[q]; ix, iy = r.uniform(-1, 1, n)[q], r.uniform(-1, 1, n)[q]
    cx, cy = volta(X - s[q][..., 0]), volta(Y - s[q][..., 1])
    h = .0016 * ruido(r, .11) + .00030 * ruido(r, .028) + .00008 * ruido(r, .010)
    h += (ix * cx + iy * cy) * .045 * suave(0, .05, b)                          # cada placa pende para um lado
    h += .0040 * (np.exp(-b / .030) - .5)                                       # beira levantada, como barro seco
    h = h * (.35 + .65 * m) - .0135 * (1 - m); h = borrar(h, .0011)
    normal(h, 1.0).save(os.path.join(SAIDA, 'massa_seca_normal.png'), optimize=True)
    Image.fromarray(np.round(np.clip(borrar(m, .0009), 0, 1) * 255).astype('u1'), 'L').save(os.path.join(SAIDA, 'massa_seca_mascara.png'), optimize=True)
    a = np.bincount(q.ravel(), minlength=n) / N / N; print('celulas', n, 'diametro medio', np.sqrt(4 * a / math.pi).round(2).min(), '-', np.sqrt(4 * a / math.pi).round(2).max())


def principal(): os.makedirs(SAIDA, exist_ok=True); massa(); seca(); print('texturas ok')


if __name__ == '__main__': principal()
