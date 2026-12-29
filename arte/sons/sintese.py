"""Oscilador, filtro e instrumento de brinquedo, so com numpy. Tudo em mono, 44,1 kHz, sem amostra gravada."""
import zlib
import numpy as np
SR = 44100
NOTAS = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)


def dado(nome): return np.random.default_rng(zlib.crc32(nome.encode()))      # mesmo nome, mesmo som
def quadros(s): return int(round(s * SR))
def tempo(s): return np.arange(quadros(s)) / SR
def midi(nota): return 12 * (int(nota[-1]) + 1) + NOTAS[nota[0]] + ('#' in nota)
def hz(nota): return 440 * 2 ** ((midi(nota) - 69) / 12)


def curva(n, *pontos):
    """Curva macia passando por (fracao, valor)."""
    if n > SR: return np.interp(np.arange(n), np.linspace(0, n - 1, 2000), curva(2000, *pontos))      # mais de um segundo: faz pequena e estica
    x, y = zip(*pontos); a = np.interp(np.linspace(0, 1, n), x, y); m = max(3, n // 24) | 1
    j = np.hanning(m + 2)[1:-1]; return np.convolve(np.pad(a, m // 2, 'edge'), j / j.sum(), 'valid')[:n]


def queda(n, ataque, decai):
    """Sobe em `ataque` s e cai a 1/e a cada `decai` s."""
    t = np.arange(n) / SR; s = np.clip(t / max(ataque, 1e-4), 0, 1); return np.sin(s * np.pi / 2) ** 2 * np.exp(-np.maximum(t - ataque, 0) / decai)


def pontas(x, entra=.0015, sai=.012):
    """Comeco e fim em zero, sem clique."""
    x = x.copy(); a, b = min(quadros(entra), len(x) // 3), min(quadros(sai), len(x) // 2)
    x[:a] *= np.sin(np.linspace(0, np.pi / 2, a)) ** 2; x[-b:] *= np.cos(np.linspace(0, np.pi / 2, b)) ** 2; return x


# ---- filtros: resposta calculada na frequencia. Com `volta`, o som da a volta e o laco nao emenda.
def pb(f, vezes=1):
    a = np.exp(-2 * np.pi * f / SR); return lambda z: ((1 - a) / (1 - a * z)) ** vezes


def pa(f, vezes=1):
    a = np.exp(-2 * np.pi * f / SR); return lambda z: ((1 + a) / 2 * (1 - z) / (1 - a * z)) ** vezes


def pf(f, q=1.0):
    w = 2 * np.pi * f / SR; a = np.sin(w) / (2 * q); return lambda z: a * (1 - z * z) / (1 + a - 2 * np.cos(w) * z + (1 - a) * z * z)


def filtra(x, *filtros, volta=False):
    n = len(x) if volta else 2 ** int(np.ceil(np.log2(len(x) + SR // 4))); X = np.fft.rfft(x, n, axis=0)
    z = np.exp(-2j * np.pi * np.arange(len(X)) / n); z = z[:, None] if x.ndim > 1 else z
    for f in filtros: X = X * f(z)
    return np.fft.irfft(X, n, axis=0)[:len(x)]


# ---- materia prima
def varre(f):
    """Fase de uma frequencia que muda no tempo."""
    return 2 * np.pi * np.cumsum(f) / SR


def sopro(r, f, largura):
    """Chiado em volta de uma frequencia que pode andar. Desvio 1."""
    n = len(f); c = filtra(r.standard_normal((n, 2)), pb(largura, 2)); c /= c.std() + 1e-9
    p = varre(f); return c[:, 0] * np.cos(p) - c[:, 1] * np.sin(p)


def bolha(f0, f1, dur, decai=None, ataque=.002, sobe=.35):
    """Plop: um tom que escorrega de f0 para f1."""
    n = quadros(dur); u = np.linspace(0, 1, n) ** sobe; p = varre(f0 * (f1 / f0) ** u)
    return pontas((np.sin(p) + .18 * np.sin(2 * p)) * queda(n, ataque, decai or dur / 4))


def massa(r, dur, f0, f1, largura=350, grude=28, ataque=.02, decai=None):
    """Massa apertada: chiado grave que anda, com a textura de coisa grudenta."""
    n = quadros(dur); g = np.abs(filtra(r.standard_normal(n), pb(grude, 2))); g = (g / g.max()) ** .7
    x = sopro(r, np.geomspace(f0, f1, n), largura) * (.25 + g) * queda(n, ataque, decai or dur / 3)
    return pontas(filtra(x, pb(3200, 2), pa(90)), .003, .02)


def batida(r, f=150, dur=.16, decai=.04, corpo=.5):
    """Baque macio. O segundo harmonico existe porque o alto-falante do celular nao toca o grave."""
    n = quadros(dur); p = varre(f * (.62 + .38 * np.exp(-np.arange(n) / SR / .025)))
    x = (np.sin(p) + .55 * np.sin(2 * p + .4) + .25 * np.sin(3 * p)) * queda(n, .002, decai)
    return pontas(x + corpo * filtra(r.standard_normal(n), pb(700, 2)) * 5 * queda(n, .001, decai * .6))


def modos(f, lista, dur, batidinha=0, r=None):
    """Corpo que ressoa: (proporcao, forca, decaimento em s)."""
    t = tempo(dur); x = sum(g * np.sin(2 * np.pi * f * k * t) * np.exp(-t / d) for k, g, d in lista if f * k < 7000)
    x *= np.sin(np.clip(t / .0018, 0, 1) * np.pi / 2)
    if batidinha: x = x + batidinha * filtra(r.standard_normal(len(t)), pb(900, 2)) * 5 * np.exp(-t / .008)
    return pontas(x, .001, .02)


def graos(r, dur, quantos, f=(500, 1800), decai=(.004, .014), vazio=1.8, forca=(.3, 1)):
    """Farelo caindo: pedacinhos que batem, mais juntos no comeco."""
    n = quadros(dur); x = np.zeros(n)
    for u in np.sort(r.random(quantos)) ** vazio:
        d = r.uniform(*decai); g = modos(r.uniform(*f), [(1, 1, d), (1.71, .5, d * .6), (2.6, .2, d * .4)], min(d * 7, .12)); i = int(u * (n - len(g) - 1))
        if i < 0: continue
        x[i:i + len(g)] += g * r.uniform(*forca) * (1 - .6 * u)
    return pontas(x)


def voz(f0, formantes, forca, r=None, ar=.0, queda_db=-7.0):
    """Voz de bicho: harmonicos pesados por formantes (frequencia, largura, ganho), que podem andar."""
    n = len(f0); f0 = f0 * (1 + .004 * filtra((r or dado('voz')).standard_normal(n), pb(12, 2)) * 40) if r else f0
    p = varre(f0); x = np.zeros(n)
    for k in range(1, int(4800 / f0.min()) + 1):
        f = k * f0; a = sum(g / (1 + ((f - F) / B) ** 2) for F, B, g in formantes) * k ** (queda_db / 6.02) * np.clip((5200 - f) / 1200, 0, 1); x += a * np.sin(k * p + .7 * k * k % 6)
    if ar and r: x += ar * sum(g * sopro(r, np.broadcast_to(F, n), B) for F, B, g in formantes[:2])
    return pontas(x * forca, .004, .03)


# ---- instrumentos (nota em Hz)
def kalimba(f, r=None, dur=2.2):
    d = 1.0 * (440 / f) ** .5; r = r or dado('kalimba')
    return modos(f, [(1, .62, d), (1.0016, .38, d * .8), (2.0, .10, d * .45), (5.42, .09, .07), (8.9, .02, .03)], dur, .10, r)


def marimba(f, r=None, dur=1.0):
    d = .34 * (262 / f) ** .55; r = r or dado('marimba')
    return modos(f, [(1, 1, d), (2.0, .08, d * .5), (3.95, .20, d * .28), (9.3, .03, .02)], dur, .16, r)


def corda(f, dura=1.6, brilho=.42, onde=.19, dur=2.4, r=None):
    """Karplus-Strong resolvido na frequencia: afina em qualquer nota. `dura` = tempo ate cair 60 dB."""
    r = r or dado('corda'); n = 2 ** 17; P = SR / f; m = int(P)
    e = np.zeros(n); e[:m] = np.hanning(m) * (1 + .5 * r.standard_normal(m)); e[:m] -= e[:m].mean()
    w = 2 * np.pi * np.arange(n // 2 + 1) / n; z = np.exp(-1j * w); g = 10 ** (-3 / (f * dura))
    H = (1 - brilho) + brilho * z; Y = np.fft.rfft(e) * pb(2600, 1)(z) * (1 - np.exp(-1j * w * P * onde)) / (1 - g * H * np.exp(-1j * w * (P - brilho)))
    y = np.fft.irfft(Y, n)[:quadros(dur)]; y = filtra(y, pa(80)); y /= np.abs(y).max(); return pontas(y, .001, .08)


def uku(f, r=None): return corda(f, 1.5, .40, .21, 1.9, r)
def pizz(f, r=None): return corda(f, .42, .47, .27, .6, r)


def baixo(f, r=None, dur=1.5):
    t = tempo(dur); x = (np.sin(2 * np.pi * f * t) + .5 * np.sin(4 * np.pi * f * t) * np.exp(-t / .25) + .22 * np.sin(6 * np.pi * f * t) * np.exp(-t / .12)) * queda(len(t), .006, .34)
    return pontas(x, .003, .25)


def assobio(f, dur, antes=None, r=None):
    """Assobio de boca: escorrega da nota anterior e treme um pouco quando segura."""
    r = r or dado('assobio'); n = quadros(dur + .06); t = np.arange(n) / SR; de = antes or f * .94
    c = f * (de / f) ** np.exp(-t / .028) * (1 + .006 * np.clip((t - .22) / .3, 0, 1) * np.sin(2 * np.pi * 5.1 * t))
    p = varre(c); e = np.sin(np.clip(t / .055, 0, 1) * np.pi / 2) ** 2 * (1 - .15 * np.clip(t / dur, 0, 1)); s = quadros(.11); e[-s:] *= np.cos(np.linspace(0, np.pi / 2, s)) ** 2
    return (np.sin(p) + .05 * np.sin(2 * p) + .045 * sopro(r, c, 160)) * e


def madeira(f, r=None): return modos(f, [(1, 1, .035), (1.62, .45, .02), (2.72, .2, .012)], .22, .25, r or dado('madeira'))
def panela(f, r=None): return modos(f, [(1, 1, .13), (1.51, .55, .10), (2.24, .4, .06), (3.17, .22, .045), (4.3, .1, .03)], .6, .18, r or dado('panela'))


def chocalho(r=None, dur=.075):
    r = r or dado('chocalho'); n = quadros(dur); return pontas(filtra(r.standard_normal(n), pf(3000, 1.1), pb(4200, 2)) * 3 * np.sin(np.linspace(0, np.pi, n)) ** 1.5)


def palma(r=None):
    r = r or dado('palma'); n = quadros(.16); x = np.zeros(n)
    for a, g in ((0, .6), (.011, .8), (.021, 1)): i = quadros(a); x[i:] += g * r.standard_normal(n - i) * np.exp(-np.arange(n - i) / SR / (.05 if a == .021 else .006))
    return pontas(filtra(x, pf(1150, 1.3), pb(3600, 2)) * 2)


# ---- mistura
class Mesa:
    """Soma sons no tempo. `volta`: o que passa do fim reaparece no comeco, e o laco fica perfeito."""
    def __init__(s, dur, volta=False, canais=1): s.n = quadros(dur); s.volta = volta; s.x = np.zeros((s.n, canais)); s.eco = np.zeros((s.n, canais)); s.canais = canais

    def por(s, t, som, ganho=1.0, lado=0.0, eco=0.0):
        a = np.array([[1.0]]) if s.canais == 1 else np.array([[np.cos((lado + 1) * np.pi / 4), np.sin((lado + 1) * np.pi / 4)]]) * 2 ** .5
        y = som[:, None] * a * ganho; i = quadros(t)
        if s.volta:
            i %= s.n
            while len(y): k = min(len(y), s.n - i); s.x[i:i + k] += y[:k]; s.eco[i:i + k] += eco * y[:k]; y = y[k:]; i = 0
        else:
            i = max(i, 0); k = min(len(y), s.n - i)
            if k > 0: s.x[i:i + k] += y[:k]; s.eco[i:i + k] += eco * y[:k]
        return s

    def sai(s, sala=.45, *filtros):
        """Junta o eco: uma caixinha de madeira, curta e sem agudo."""
        x = s.x
        if np.abs(s.eco).max() > 0:
            r = dado('sala'); m = quadros(sala * 1.3); h = r.standard_normal((m, s.canais)) * np.exp(-6.9 * np.arange(m) / SR / sala)[:, None]
            h[:quadros(.009)] = 0; h = filtra(h, pb(2600, 2), pa(220)); h /= np.sqrt((h ** 2).sum(0)); n = s.n if s.volta else 2 ** int(np.ceil(np.log2(s.n + m)))
            if m > n: h = h[:n]
            x = x + np.fft.irfft(np.fft.rfft(s.eco, n, axis=0) * np.fft.rfft(h, n, axis=0), n, axis=0)[:s.n]
        if filtros: x = filtra(x, *filtros, volta=s.volta)
        return x[:, 0] if s.canais == 1 else x


# ---- medida: volume percebido (ITU BS.1770, o mesmo filtro do LUFS)
def _peso(x, volta=False):
    def b(b0, b1, b2, a1, a2): return lambda z: (b0 + b1 * z + b2 * z * z) / (1 + a1 * z + a2 * z * z)
    # coeficientes para 44,1 kHz
    return filtra(x, b(1.5308412300498355, -2.6509799951536985, 1.1690790799210682, -1.6636551132560204, .7125954280732254), b(1, -2, 1, -1.9891696736297957, .9891990357870394), volta=volta)


def volume(x, janela=.4):
    """O trecho mais alto, em LUFS, com janela de 0,4 s. Som curto conta como se tivesse silencio depois."""
    y = x[:, None] if x.ndim == 1 else x; m = quadros(janela); y = np.vstack([y, np.zeros((m, y.shape[1]))]); e = np.cumsum((_peso(y) ** 2).sum(1)); return -.691 + 10 * np.log10(max((e[m:] - e[:-m]).max() / m, 1e-12))


def volume_medio(x):
    """LUFS integrado, com os dois portoes da norma."""
    y = x[:, None] if x.ndim == 1 else x; m, p = quadros(.4), quadros(.1); e = np.concatenate([[0], np.cumsum((_peso(y) ** 2).sum(1))]); b = (e[m::p] - e[:-m:p][:len(e[m::p])]) / m
    l = lambda v: -.691 + 10 * np.log10(np.maximum(v, 1e-12)); b = b[l(b) > -70]; b = b[l(b) > l(b.mean()) - 10]; return l(b.mean())


def segura(x, teto=.708):
    """Limite macio: ate 70% do teto nao mexe, dali para cima dobra. teto .708 = -3 dBFS."""
    j = .7 * teto; a = np.abs(x); return np.where(a <= j, x, np.sign(x) * (j + (teto - j) * np.tanh((a - j) / (teto - j))))
