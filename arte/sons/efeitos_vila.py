"""Efeitos da vila, dos bichos de criacao, das maquinas novas e dos Ressecados novos. Mesma familia de efeitos.py: bolha, massa, madeira, kalimba, marimba, ukulele, assobio.
O que tem nota fica em do maior."""
import numpy as np
from sintese import *
from efeitos import junta, melodia, mugido
from vozes import silaba


def kal(d=.7): return lambda f, r: kalimba(f, r, d)
def mar(d=.5): return lambda f, r: marimba(f, r, d)
def rasga(m, t, notas, r, g=.4, passo=.016, eco=.25):
    """Ukulele: os dedos passam pelas quatro cordas."""
    for k, n in enumerate(notas.split()): m.por(t + passo * k, uku(hz(n), r), g, eco=eco)


def vento(r, dur, f, largura, forca, corte=2600):
    """Ar passando: pano, papel, poeira, esguicho."""
    n = quadros(dur); return pontas(filtra(sopro(r, curva(n, *f), largura), pb(corte, 2)) * curva(n, *forca) * .5, .006, .03)


# ---- amizade e vila
def presente():
    """Desembrulha, abre e brilha."""
    r = dado('presente'); m = Mesa(1.35); m.por(0, massa(r, .15, 700, 1500, 420, 50, .03, .06), .5); m.por(.13, massa(r, .15, 900, 1900, 450, 55, .03, .06), .45); m.por(.27, bolha(300, 900, .13, .035), .8)
    melodia(m, kal(.8), [(.30, 'C5', .7), (.38, 'E5', .75), (.46, 'G5', .85), (.58, 'C6', 1)], .7, .35, r); rasga(m, .57, 'G4 C5 E5 C6', r, .30); return pontas(m.sai(.45), .001, .45)


def coracao():
    """Uma batidinha dupla e a terca que sobe."""
    r = dado('coracao'); m = Mesa(.72); m.por(0, bolha(210, 330, .11, .035), .75); m.por(.11, bolha(260, 430, .12, .035), .85); melodia(m, kal(.55), [(.11, 'E5', .7), (.21, 'G5', .9)], .75, .35, r); return pontas(m.sai(.35), .001, .25)


def subiu_nivel():
    r = dado('subiu'); m = Mesa(1.7); melodia(m, mar(.7), [(0, 'G4', .7), (.10, 'C5', .75), (.20, 'E5', .8), (.30, 'G5', .85), (.46, 'E5', .6), (.56, 'G5', .8), (.70, 'C6', 1)], .75, .25, r)
    rasga(m, .69, 'G4 C5 E5 C6', r, .42); melodia(m, kal(.9), [(.70, 'E5', .5), (.80, 'G5', .5), (.90, 'C6', .6)], .6, .4, r)
    for t, f in ((.10, 420), (.30, 540), (.56, 640)): m.por(t, bolha(f, f * 1.7, .08, .02), .3)
    for t in (0, .20, .46, .70): m.por(t, chocalho(r), .22)
    m.por(.70, batida(r, 180, .2, .05), .5); return pontas(m.sai(.5), .001, .5)


def carta():
    """O papel escorrega para fora do envelope."""
    r = dado('carta'); m = Mesa(.80); m.por(0, vento(r, .20, ((0, 1500), (1, 2300)), 900, ((0, 0), (.25, 1), (.6, .5), (1, 0)), 3000), .55); m.por(.17, massa(r, .09, 1500, 900, 500, 70, .01, .03), .35); m.por(.20, madeira(700, r), .35)
    melodia(m, kal(.55), [(.24, 'E5', .7), (.36, 'D5', .6), (.48, 'G5', .8)], .6, .3, r); return pontas(m.sai(.3), .001, .25)


def selo():
    """Carimbo de batata: bate, gruda e solta."""
    r = dado('selo'); return junta(.40, (0, batida(r, 185, .16, .04, .8), 1), (0, madeira(390, r), .5), (.02, massa(r, .10, 700, 420, 300, 40, .008, .03), .5), (.17, massa(r, .07, 700, 1500, 380, 55, .02, .03), .4), (.22, bolha(420, 980, .09, .022), .65))


def mesa():
    """Travessa de barro na mesa de madeira."""
    r = dado('mesa'); return junta(.42, (0, batida(r, 205, .13, .03, .7), .8), (.004, madeira(430, r), .6), (.008, panela(560, r)[:quadros(.3)] * np.linspace(1, 0, quadros(.3)), .28), (.07, massa(r, .09, 900, 500, 300, 40, .01, .03), .35), (.13, bolha(380, 620, .08, .02), .35))


def banca():
    r = dado('banca'); return junta(.36, (0, madeira(560, r), .55), (.03, bolha(330, 900, .12, .03), .9), (.09, vento(r, .10, ((0, 1300), (1, 1900)), 700, ((0, 0), (.3, 1), (1, 0))), .3), (.10, kalimba(hz('G5'), r, .24), .22))


def pedido():
    """Alguem chama: assobio de duas notas que fica no ar, e um toque na porta."""
    r = dado('pedido'); m = Mesa(.95); m.por(0, madeira(520, r), .5); m.por(.10, madeira(610, r), .55); m.por(.24, assobio(hz('G5'), .13, None, r), .34, eco=.35); m.por(.40, assobio(hz('D6'), .24, hz('G5'), r), .30, eco=.4)
    m.por(.24, kalimba(hz('G4'), r, .5), .35, eco=.3); m.por(.40, kalimba(hz('D5'), r, .5), .4, eco=.3); return pontas(m.sai(.4), .001, .25)


def pedido_feito():
    """A mesma pergunta, agora respondida."""
    r = dado('pfeito'); m = Mesa(1.25); melodia(m, mar(.6), [(0, 'G4', .7), (.10, 'D5', .75), (.24, 'E5', .8), (.36, 'G5', .85), (.50, 'C6', 1)], .75, .25, r); rasga(m, .49, 'G4 C5 E5 C6', r, .36)
    m.por(.50, kalimba(hz('E5'), r, .7), .35, eco=.35); m.por(0, bolha(260, 560, .1, .025), .5); m.por(.50, batida(r, 185, .16, .04), .45); m.por(.62, madeira(880, r), .25); return pontas(m.sai(.45), .001, .4)


def vestir():
    """Pano que passa pela cabeca, e o puxao para ajeitar."""
    r = dado('vestir'); return junta(.58, (0, vento(r, .27, ((0, 600), (.7, 1500), (1, 1100)), 700, ((0, 0), (.5, 1), (1, 0))), .8), (.05, massa(r, .16, 500, 1100, 340, 36, .05, .06), .4), (.29, vento(r, .11, ((0, 1500), (1, 800)), 700, ((0, 0), (.2, 1), (1, 0))), .5), (.33, bolha(360, 760, .11, .03), .8), (.35, batida(r, 220, .1, .02), .4))


def tingir():
    """Mergulha na tinta, mexe e pinga."""
    r = dado('tingir'); p = [(0, bolha(620, 210, .16, .045), .9), (.02, massa(r, .20, 900, 420, 420, 26, .015, .07), .55)]
    for k, (t, f) in enumerate(((.17, 300), (.25, 380), (.31, 340), (.39, 470), (.46, 540), (.55, 700))): p.append((t, bolha(f, f * 1.8, .09, .02), .5 - .02 * k))
    m = Mesa(.95)
    for t, s, g in p: m.por(t, s, g)
    melodia(m, kal(.45), [(.40, 'C5', .5), (.47, 'D5', .5), (.54, 'E5', .55), (.61, 'G5', .7)], .5, .35, r); return pontas(m.sai(.35), .001, .25)


CANTADO = {}


def coro(notas, dur, r, forca=((0, 0), (.4, 1), (.8, .8), (1, 0)), boca='uo'):
    """Vozes de massinha cantando de boca pequena, tres por nota, cada uma um tiquinho fora."""
    n = quadros(dur); x = np.zeros(n); k = (notas, n, forca, boca)
    if k in CANTADO: return CANTADO[k]
    for a in notas.split():
        for d in (-.006, .001, .007): x += silaba(dict(f0=hz(a) * (1 + d), garganta=1.02, tilt=-9, ar=.02, solto=.002, treme=(4.6 + 90 * abs(d), .006), massinha=0), boca, dur, ((0, .985), (.12, 1), (1, 1)), forca, r)
    CANTADO[k] = x / (3 * len(notas.split())) ** .5; return CANTADO[k]


def terra_revive():
    """Tres segundos: a terra seca estala, a agua sobe, e tudo floresce de uma vez. La menor, fa, sol e abre em do."""
    r = dado('revive'); m = Mesa(3.4)
    m.por(0, graos(r, .75, 22, (260, 900), (.005, .016), 1.0), .42)                                                        # chao rachado
    for t, f, g in ((0, 300, .5), (.13, 380, .35), (.30, 270, .45), (.52, 340, .3)): m.por(t, madeira(f, r), g)
    m.por(0, corda(hz('A3'), 1.4, .45, .2, 1.3, r), .42, eco=.3); m.por(0, batida(r, 130, .3, .08), .5)
    m.por(.35, vento(r, 1.45, ((0, 260), (1, 1100)), 260, ((0, 0), (.85, 1), (1, 0)), 1800), .30, eco=.2)                      # o folego que sobe
    for k in range(18): u = k / 17; f = 240 * 2.6 ** u * r.uniform(.92, 1.08); m.por(.50 + 1.18 * u ** .8, bolha(f, f * 1.7, .10, .024), .10 + .10 * u, eco=.15)   # agua entrando na terra
    for t, ns in ((.58, 'F4 A4 C5 F5'), (1.12, 'G4 B4 D5 G5')):
        for k, n in enumerate(ns.split()): m.por(t + .115 * k, kalimba(hz(n), r, 1.1), .24 + .04 * k, eco=.4); m.por(t + .115 * k, uku(hz(n), r), .16, eco=.3)
        m.por(t, baixo(hz(ns[0] + '3'), r, 1.0), .34)
    m.por(.60, coro('A4 C5', 1.25, r, ((0, 0), (.7, .8), (1, 0))), .22, eco=.5)
    B = 1.72                                                                                                              # floresceu
    m.por(B, baixo(hz('C3'), r, 1.5), .42); m.por(B, batida(r, 165, .25, .06), .55); m.por(B, panela(523.25, r), .16, eco=.3)
    for k, n in enumerate(('G4', 'C5', 'E5', 'G5', 'C6')): m.por(B + .022 * k, uku(hz(n), r), .46, eco=.35)
    for k, n in enumerate(('C5', 'E5', 'G5', 'C6', 'E6')): m.por(B + .10 * k, kalimba(hz(n), r, 1.5), .56 - .05 * k, eco=.45)
    for t, n, d in ((B, 'E5', .30), (B + .32, 'G5', .88)): m.por(t, assobio(hz(n), d, hz('D5') if n == 'E5' else hz('E5'), r), .26, eco=.5)
    m.por(B, coro('C5 E5 G5', 1.55, r, ((0, 0), (.12, 1), (.5, .75), (1, 0)), 'oa'), .46, eco=.5)
    for k, n in enumerate(('E5', 'G5', 'C6', 'G5', 'D6', 'E6', 'C6')): f = hz(n) / 2; m.por(B + .12 + .155 * k + r.uniform(-.02, .02), bolha(f * .7, f, .11, .03), .34 - .03 * k, eco=.3)   # cada flor e um plop afinado
    return pontas(m.sai(.9), .002, .75)


def estacao():
    """Vira a folha do calendario: um vento, e a escada que desce e sobe em outro lugar."""
    r = dado('estacao'); m = Mesa(2.6); m.por(0, vento(r, .95, ((0, 350), (.5, 1300), (1, 500)), 420, ((0, 0), (.45, 1), (1, 0)), 2200), .55, eco=.2); m.por(.02, massa(r, .16, 1200, 1900, 500, 60, .04, .06), .28)
    melodia(m, kal(1.2), [(.22, 'E6', .45), (.33, 'C6', .55), (.44, 'A5', .6), (.55, 'G5', .65), (.66, 'E5', .7), (.86, 'F5', .7), (.97, 'A5', .75), (1.08, 'C6', .8), (1.30, 'G5', .8), (1.41, 'C6', .7), (1.52, 'E6', .6)], .55, .5, r)
    for t, n in ((.22, 'A3'), (.86, 'F3'), (1.30, 'C3')): m.por(t, baixo(hz(n), r, 1.1), .36)
    rasga(m, 1.30, 'G4 C5 E5 G5', r, .32, .03, .4); m.por(1.30, assobio(hz('G5'), .8, hz('F5'), r), .13, eco=.5); return pontas(m.sai(.8), .002, .7)


def carinho(k):
    """Mao que alisa duas vezes, e um ronronzinho satisfeito."""
    r = dado(f'carinho{k}'); f = (1, 1.12)[k - 1]; m = Mesa(.72)
    for t, g in ((0, .8), (.20, .7)): m.por(t, vento(r, .20, ((0, 420 * f), (.5, 800 * f), (1, 480 * f)), 260, ((0, 0), (.4, 1), (1, 0)), 1500), g)
    m.por(.30, silaba(dict(f0=300 * f, garganta=1.05, tilt=-6, pulsa=(24, .45), ar=.04), 'mu', .34, ((0, .92), (.5, 1.08), (1, 1.0)), ((0, 0), (.25, 1), (.7, .8), (1, 0)), r), .55); m.por(.40, kalimba(hz(('E5', 'G5')[k - 1]), r, .3), .20, eco=.3); return pontas(m.sai(.3), .002, .1)


def morador_chegou():
    """Toc-toc no portao, o comeco do tema assobiado, e a vila responde."""
    r = dado('chegou'); m = Mesa(2.95); b = 60 / 132
    for t, f in ((0, 470), (.12, 470), (.24, 540)): m.por(t, madeira(f, r), .7, eco=.15); m.por(t, batida(r, 200, .1, .02), .35)
    a = .52; ant = None
    for t, n, d in ((0, 'G4', .5), (.5, 'C5', .5), (1, 'E5', 1), (2, 'D5', .5), (2.5, 'C5', .5), (3, 'G5', 1.4)): m.por(a + t * b, assobio(hz(n), d * b * .94, ant, r), .30, eco=.35); m.por(a + t * b, marimba(hz(n), r, .6), .42, eco=.25); ant = hz(n)
    for t, ac in ((0, 'G4 C4 E4 C5'), (1, 'G4 C4 E4 C5'), (1.5, 'G4 C4 E4 C5'), (2, 'G4 D4 G4 B4'), (3, 'G4 C5 E5 G5')): rasga(m, a + t * b, ac, r, .24 if t < 3 else .36)
    for t, n in ((0, 'C3'), (2, 'G3'), (3, 'C3')): m.por(a + t * b, baixo(hz(n), r, .9), .42)
    for t in (1, 2, 3, 3.5): m.por(a + t * b, palma(r), .20, eco=.25)
    m.por(a + 3 * b, batida(r, 180, .2, .05), .5); m.por(a + 3 * b, kalimba(hz('C6'), r, 1), .28, eco=.4); return pontas(m.sai(.5), .001, .5)


def conquista():
    r = dado('conquista'); m = Mesa(2.7)
    for k in range(7): m.por(.055 * k, panela(494, r), .10 + .035 * k)                                                      # rufo de panela
    melodia(m, mar(.8), [(.42, 'C5', .8), (.55, 'C5', .6), (.68, 'C5', .7), (.81, 'E5', .9), (1.07, 'D5', .8), (1.20, 'E5', .85), (1.36, 'G5', 1)], .75, .25, r); melodia(m, mar(.7), [(.42, 'E4'), (.68, 'E4'), (.81, 'G4'), (1.07, 'B4'), (1.36, 'E5')], .42, .2, r)
    for t, ac in ((.42, 'G4 C4 E4 C5'), (.81, 'G4 C4 E4 C5'), (1.07, 'G4 D4 G4 B4'), (1.36, 'G4 C5 E5 C6')): rasga(m, t, ac, r, .32)
    for t, n in ((.42, 'C3'), (1.07, 'G3'), (1.36, 'C3')): m.por(t, baixo(hz(n), r, 1), .42); m.por(t, batida(r, 175, .2, .05), .5)
    melodia(m, kal(1.1), [(1.36, 'C6', .8), (1.48, 'E6', .6), (1.60, 'C6', .5)], .45, .45, r)
    for t in (1.36, 1.50, 1.62, 1.75, 1.88): m.por(t, palma(r), .20 - .02 * (t - 1.36) * 5, eco=.3)
    return pontas(m.sai(.6), .001, .6)


def bater_palma(k):
    """Mao de massa: gordinha, quatro ou cinco bichos juntos."""
    r = dado(f'palma{k}'); m = Mesa(1.05)
    for bicho in range(5):
        passo, t, f = r.uniform(.17, .23), r.uniform(0, .10), r.uniform(.85, 1.2)
        while t < .80: p = palma(r)[:quadros(.10)]; p = p * np.linspace(1, 0, len(p)) ** 1.5; m.por(t, np.interp(np.arange(int(len(p) / f)) * f, np.arange(len(p)), p), r.uniform(.22, .42) * (1 - .45 * t), eco=.2); m.por(t, batida(r, 260 * f, .06, .014), .25 * (1 - .45 * t)); t += passo * r.uniform(.92, 1.08)
    return pontas(m.sai(.25), .001, .2)


# ---- bichos de criacao
GALINHA = dict(f0=430, garganta=1.10, tilt=-5, ar=.03, solto=.010, estalo=.5, peso=(1, .7, .12))
OVELHA = dict(f0=310, garganta=1.02, tilt=-4.2, solto=.006, treme=(9.5, .045), peso=(1, .8, .2), massinha=.08)


def galinha(k):
    r = dado(f'galinha{k}'); co = lambda t, d, a, z, g, s='ko': (t, silaba(GALINHA, s, d, ((0, a), (1, z)), r=r), g)
    return junta(*((.40, co(0, .08, 1, .92, .8), co(.14, .08, 1.02, .94, .9), co(.27, .10, .98, .84, .8)), (.62, co(0, .07, .98, .92, .7), co(.12, .07, 1, .94, .8), co(.24, .34, 1.12, 1.62, 1, 'kO')), (.34, co(0, .16, .92, 1.12, .7, 'mu'), co(.20, .09, 1.05, .9, .8)))[k - 1], sala=.15, eco=.08)


def ovelha(k):
    r = dado(f'ovelha{k}'); f, d = ((.98, .62), (1.16, .50))[k - 1]; n = quadros(d); x = silaba(OVELHA, 'mE', d, ((0, .90 * f), (.25, 1.04 * f), (.7, 1.0 * f), (1, .86 * f)), ((0, 0), (.12, .8), (.4, 1), (.75, .8), (1, 0)), r)
    return x * (1 - .38 * (.5 + .5 * np.sin(2 * np.pi * 9.5 * np.arange(n) / SR)) * np.clip(np.arange(n) / quadros(.15), 0, 1))


def vaquinha(k): f = (1.30, 1.48)[k - 1]; return mugido(f'vaquinha{k}', [(0, 175 * f), (.3, 218 * f), (.65, 208 * f), (1, 165 * f)], (.72, .56)[k - 1], [(0, 0), (.12, .55), (.35, 1), (.7, .85), (1, 0)], .004)


# ---- ajuda na noite
def lanterna():
    """Abre a portinha e a chama acorda."""
    r = dado('lanterna'); m = Mesa(.85); m.por(0, madeira(880, r), .5); m.por(.045, madeira(1180, r), .35); m.por(.07, vento(r, .34, ((0, 350), (.4, 1100), (1, 700)), 420, ((0, 0), (.25, 1), (1, 0)), 1900), .75); m.por(.09, bolha(240, 480, .16, .05), .45)
    melodia(m, kal(.6), [(.16, 'G4', .7), (.25, 'E5', .8)], .55, .4, r); return pontas(m.sai(.4), .001, .3)


def apito():
    """Apito de barro com bolinha dentro: prri, priiii."""
    r = dado('apito'); m = Mesa(.95)
    for t0, d, g in ((0, .15, .85), (.21, .48, 1)):
        n = quadros(d); t = np.arange(n) / SR; bola = .5 + .5 * np.sin(2 * np.pi * 27 * t); f = 1760 * (1 - .10 * np.exp(-t / .02)) * (1 + .035 * bola) * curva(n, (0, .97), (.2, 1), (.85, 1.0), (1, .93)); p = varre(f)
        m.por(t0, pontas((np.sin(p) + .10 * np.sin(2 * p) + .10 * sopro(r, f, 350)) * (.45 + .55 * bola) * curva(n, (0, 0), (.08, 1), (.8, .9), (1, 0)), .004, .03), .7 * g, eco=.45)
    return pontas(m.sai(.4), .002, .12)


def recarregar():
    """Manivela: quatro dentes cada vez mais esticados, e trava."""
    r = dado('recarregar'); p = []
    for k in range(4): p += [(.10 * k, madeira(430 * 1.13 ** k, r), .6), (.10 * k + .012, corda(110 * 1.13 ** k, .16, .45, .3, .14, r), .4), (.10 * k, massa(r, .08, 500 + 140 * k, 700 + 160 * k, 240, 60, .02, .03), .25)]
    return junta(.68, *p, (.45, madeira(360, r), .9), (.45, batida(r, 190, .14, .03), .8), (.50, madeira(720, r), .4))


def levantar():
    r = dado('levantar'); return junta(.56, (0, massa(r, .24, 380, 1250, 340, 32, .09, .07), .8), (.10, bolha(220, 520, .16, .05), .6), (.27, madeira(400, r), .8), (.27, batida(r, 185, .16, .04, .7), .8), (.37, madeira(520, r), .35))


# ---- Ressecados novos
def casca_rola(k):
    """Coco seco rolando: bate torto a cada meia volta."""
    r = dado(f'crola{k}'); p = [(0, vento(r, .80, ((0, 330), (.5, 420), (1, 300)), 160, ((0, 0), (.2, 1), (.7, .8), (1, 0)), 1100), .5)]; t = .03; j = 0
    while t < .68: f = (300, 250)[j % 2] * r.uniform(.94, 1.06); g = (.75, .5)[j % 2] * (1 - .5 * t); p += [(t, madeira(f, r), g), (t, batida(r, f * .62, .10, .02, .8), g * .7), (t + .01, graos(r, .08, 4, (400, 1100), (.003, .009)), .22)]; t += (.115, .085)[(j + k) % 2]; j += 1
    return junta(.86, *p)


def casca_quebra():
    """A casca racha em tres e quem estava dentro leva um susto."""
    r = dado('cquebra2'); dono = dict(f0=520, garganta=1.2, tilt=-6, ar=.04)
    return junta(.80, (0, panela(410, r), .4), (0, madeira(520, r), .8), (0, batida(r, 190, .16, .04, 1), .8), (.05, madeira(690, r), .6), (.10, madeira(450, r), .7), (.06, graos(r, .60, 26, (420, 1600), (.004, .013), 1.6), .55), (.22, bolha(300, 760, .10, .025), .5), (.34, silaba(dono, 'ui', .20, ((0, .9), (.5, 1.25), (1, 1.05)), r=r), .42))


def poeira_voa():
    """Um punhado de po com asa: sopro que bate."""
    r = dado('pvoa'); n = quadros(.95); t = np.arange(n) / SR; x = vento(r, .95, ((0, 480), (.45, 1050), (1, 560)), 300, ((0, 0), (.4, 1), (1, 0)), 1800) * (.35 + .65 * (.5 + .5 * np.sin(2 * np.pi * 11 * t)) ** 1.5)
    return junta(1.0, (0, x, 1), (.18, silaba(dict(f0=390, garganta=1.15, tilt=-9, ar=.30), 'uu', .42, ((0, .85), (.5, 1.15), (1, .9)), r=r), .16), (.05, graos(r, .8, 12, (700, 1700), (.002, .006), 1.0), .14))


def poeira_solta():
    """Puf! Espirra e larga o que levava."""
    r = dado('psolta'); return junta(.66, (0, vento(r, .24, ((0, 1500), (1, 480)), 600, ((0, 0), (.06, 1), (.4, .4), (1, 0)), 2600), 1), (.0, batida(r, 230, .12, .03, .9), .6), (.03, silaba(dict(f0=480, garganta=1.2, tilt=-7, ar=.2), 'ti', .11, ((0, 1.2), (1, .8)), r=r), .4),
                                   (.27, bolha(700, 340, .10, .03), .6), (.38, batida(r, 215, .10, .022), .55), (.38, madeira(560, r), .35), (.47, madeira(620, r), .16))


def grandao_passo(k):
    """O chao inteiro sente. O corpo do som fica em 190-400 Hz para o celular tambem sentir."""
    r = dado(f'gpasso{k}'); f = (96, 104)[k - 1]; return junta(.72, (0, batida(r, f, .45, .065, 1), .75), (.004, batida(r, 2.1 * f, .30, .055, .9), 1.1), (.01, madeira(230 + 25 * k, r), .6), (.02, graos(r, .55, 20, (240, 850), (.006, .018), 1.7), .42), (.05, massa(r, .28, 420, 230, 220, 22, .03, .09), .35), (.16, batida(r, 1.9 * f, .16, .03, .7), .25))


def grandao_bate():
    r = dado('gbate'); return junta(.92, (0, vento(r, .22, ((0, 300), (1, 820)), 260, ((0, 0), (.8, 1), (1, 0)), 1600), .6), (.18, batida(r, 105, .50, .075, 1), .8), (.18, batida(r, 230, .28, .055, 1), 1.1), (.18, madeira(290, r), .8), (.20, panela(300, r), .25), (.20, massa(r, .24, 800, 320, 420, 28, .01, .07), .5), (.22, graos(r, .62, 24, (300, 1200), (.005, .015), 1.6), .42))


def grandao_cai():
    """Geme, balanca, tomba em tres tempos e vira farelo. No fim, um chapeu que cai."""
    r = dado('gcai'); G = dict(f0=118, garganta=.72, tilt=-4.5, rouco=.4, ar=.10, massinha=.05); m = Mesa(2.5)
    m.por(0, silaba(G, 'uO', .62, ((0, 1.0), (.3, 1.35), (1, .72)), ((0, 0), (.15, 1), (.7, .9), (1, 0)), r), .62, eco=.15)
    for t, f, g in ((.12, 260, .35), (.30, 215, .4), (.46, 300, .3)): m.por(t, madeira(f, r), g)
    for t, f, g in ((.62, 135, .75), (.86, 118, .85), (1.14, 94, 1)): m.por(t, batida(r, f, .45, .07, 1), .75 * g); m.por(t, batida(r, f * 2.1, .28, .055, .9), g); m.por(t + .01, madeira(f * 2.4, r), .4 * g)
    m.por(.60, graos(r, 1.75, 85, (240, 1300), (.005, .018), 1.35), .55); m.por(1.14, massa(r, .55, 620, 240, 380, 20, .02, .18), .5); m.por(1.2, vento(r, .9, ((0, 520), (1, 300)), 260, ((0, 0), (.15, 1), (1, 0)), 1200), .40)
    m.por(1.98, bolha(560, 300, .11, .03), .42); m.por(2.10, madeira(610, r), .28); m.por(2.19, madeira(650, r), .16); return pontas(m.sai(.35), .002, .2)


def esguicho():
    """Pressao, jato e pingos."""
    r = dado('esguicho'); p = [(0, bolha(260, 520, .08, .02), .5), (.03, vento(r, .52, ((0, 900), (.15, 1700), (1, 1150)), 800, ((0, 0), (.1, 1), (.5, .7), (1, 0)), 2900), .85)]
    for u in np.sort(r.random(13)): f = r.uniform(480, 1000); p.append((.18 + u * .55, bolha(f, f * r.uniform(1.4, 1.8), .07, .015), r.uniform(.2, .45)))
    return junta(.84, *p)


def isca_come():
    """Nhoc no repolho de mentira: e de pano e pau. Hm?"""
    r = dado('isca'); return junta(.62, (0, massa(r, .10, 620, 1200, 420, 55, .015, .035), .7), (.02, madeira(480, r), .6), (.15, massa(r, .10, 700, 1300, 420, 55, .015, .03), .6), (.17, madeira(430, r), .5), (.33, silaba(dict(f0=410, garganta=1.15, tilt=-6, ar=.08), 'mu', .20, ((0, .85), (.5, .95), (1, 1.35)), r=r), .5))


# ---- casa, foto
def range_(r, dur, f0, f1, passo, forca):
    """Dobradica: madeira que prende e solta, muitas vezes por segundo."""
    n = quadros(dur); x = np.zeros(n + quadros(.05)); t = 0.0
    while t < dur - .02: u = t / dur; g = modos(np.interp(u, (0, .6, 1), (f0, f1, f1 * .93)), [(1, 1, .012), (2.02, .5, .008), (3.1, .2, .005)], .045); i = quadros(t); x[i:i + len(g)] += g * np.interp(u, *zip(*forca)); t += passo * r.uniform(.9, 1.1) * (1.25 - .5 * u)
    return pontas(x[:n])


def porta():
    r = dado('porta'); return junta(.66, (0, madeira(680, r), .55), (.02, batida(r, 230, .08, .018), .4), (.07, range_(r, .30, 420, 610, .017, ((0, .2), (.4, 1), (1, .1))), .42), (.40, batida(r, 165, .18, .045, .7), .9), (.40, madeira(370, r), .5), (.45, madeira(720, r), .22))


def movel():
    r = dado('movel'); n = quadros(.26); treme = .4 + .6 * np.abs(np.sin(2 * np.pi * 19 * np.arange(n) / SR)); return junta(.46, (0, vento(r, .26, ((0, 330), (1, 470)), 150, ((0, 0), (.2, 1), (.8, .8), (1, 0)), 1300)[:n] * treme, 1), (.27, batida(r, 190, .15, .035, .7), .9), (.27, madeira(410, r), .6), (.33, madeira(440, r), .25))


def foto():
    r = dado('foto'); m = Mesa(.62); m.por(0, madeira(1250, r), .6); m.por(.012, madeira(900, r), .4); m.por(.075, madeira(760, r), .7); m.por(.08, batida(r, 260, .07, .014), .5); m.por(.09, vento(r, .13, ((0, 1300), (1, 2100)), 700, ((0, 0), (.4, 1), (1, 0)), 2800), .28)
    m.por(.17, kalimba(hz('C6'), r, .42), .26, eco=.35); return pontas(m.sai(.3), .001, .2)


# ---- lacos: tudo da a volta
def _chiado(m, r, f, q, corte, forca, ganho): m.por(0, filtra(r.standard_normal(m.n), pf(f, q), pb(corte, 2), volta=True) * forca, ganho)


def tacho_laco():
    """Doce borbulhando grosso, e a colher de pau que passa duas vezes no fundo."""
    r = dado('tacho'); d = 3.2; m = Mesa(d, True); t = np.arange(m.n) / SR; volta = (.5 + .5 * np.cos(2 * np.pi * 2 / d * t)) ** 2
    _chiado(m, r, 300, .8, 700, 1 + .2 * np.sin(2 * np.pi * 3 / d * t), .30); _chiado(m, r, 620, 2.2, 1100, volta, .75)
    for k in range(24): f = r.uniform(190, 420); m.por((k + r.random()) * d / 24, bolha(f, f * r.uniform(1.5, 2.1), .12, r.uniform(.02, .04), .004), r.uniform(.20, .50))
    for k in range(2): m.por(k * d / 2 + .02, madeira(330 + 30 * k, r), .28); m.por(k * d / 2 + .03, panela(420, r)[:quadros(.35)] * np.linspace(1, 0, quadros(.35)), .07)
    return m.sai()


def queijeira_laco():
    """A prensa desce rangendo, o soro pinga, a prensa volta."""
    r = dado('queijeira'); d = 3.0; m = Mesa(d, True); t = np.arange(m.n) / SR; _chiado(m, r, 280, .8, 600, .8 + .2 * np.sin(2 * np.pi * 2 / d * t), .22)
    for k in range(2):
        a = k * d / 2; m.por(a + .05, range_(r, .42, 300, 380, .030, ((0, .3), (.7, 1), (1, .2))), .30); m.por(a + .42, massa(r, .34, 760, 380, 300, 22, .05, .12), .75); m.por(a + .50, batida(r, 180, .14, .035), .55); m.por(a + .95, madeira(470 + 40 * k, r), .32)
    for q, f in ((.72, 620), (.92, 540), (1.18, 660), (1.42, 560), (2.20, 600), (2.44, 680), (2.70, 540), (2.92, 640)): m.por(q + r.uniform(-.02, .02), bolha(f, f * 1.7, .08, .018), r.uniform(.28, .42))
    return m.sai()


def tear_laco():
    """Clac do pente, vuup da lancadeira, clac-clac: um baiao de madeira bem de leve."""
    r = dado('tear'); d = 2.8; m = Mesa(d, True); _chiado(m, r, 340, .8, 700, 1.0, .10)
    for k in range(4):
        a = k * d / 4 + .07; f = (390, 350)[k % 2]; m.por(a, madeira(f, r), .75); m.por(a, batida(r, 185, .12, .028), .5); m.por(a + .115, madeira(f * 1.36, r), .30)
        m.por(a + .20, vento(r, .24, ((0, (700, 1000)[k % 2]), (1, (1000, 700)[k % 2])), 360, ((0, 0), (.5, 1), (1, 0)), 1900), .42); m.por(a + .45, madeira(f * 1.9, r), .28); m.por(a + .55, madeira(f * 1.36, r), .38)
    return m.sai()


def fogueira_laco():
    r = dado('fogueira'); d = 4.0; m = Mesa(d, True); t = np.arange(m.n) / SR; treme = 1 + .25 * np.sin(2 * np.pi * 3 / d * t) + .20 * np.sin(2 * np.pi * 7 / d * t + 1) + .15 * np.sin(2 * np.pi * 13 / d * t + 2)
    _chiado(m, r, 210, .7, 480, treme, .34); _chiado(m, r, 700, .9, 1500, treme[::-1] ** 2, .14)
    for k in range(34): m.por((k + r.random()) * d / 34, modos(r.uniform(420, 1700), [(1, 1, .005), (1.7, .5, .003)], .04, .35, r), r.uniform(.06, .34) ** 1.2)
    for k in range(4): a = (k + r.random() * .7) * d / 4; [m.por(a + .022 * j + r.uniform(0, .008), modos(r.uniform(700, 1500), [(1, 1, .006), (1.9, .4, .004)], .05, .4, r), r.uniform(.18, .42)) for j in range(r.integers(3, 6))]   # um no da lenha
    return m.sai()


def agua_laco():
    """Fonte e laguinho: agua fina, feita quase toda de bolha."""
    r = dado('agua'); d = 3.6; m = Mesa(d, True); t = np.arange(m.n) / SR; _chiado(m, r, 1100, .8, 2100, 1 + .2 * np.sin(2 * np.pi * 2 / d * t) + .12 * np.sin(2 * np.pi * 5 / d * t + 1), .20)
    for k in range(95): f = r.uniform(420, 1250) * (.75 if k % 5 == 0 else 1); m.por((k + r.random()) * d / 95, bolha(f, f * r.uniform(1.2, 1.7), .07, r.uniform(.010, .022), .003), r.uniform(.05, .32))
    return m.sai()


EFEITOS = {}
for _f in (presente, coracao, subiu_nivel, carta, selo, mesa, banca, pedido, pedido_feito, vestir, tingir, terra_revive, estacao, lanterna, apito, recarregar, levantar, casca_quebra, poeira_voa, poeira_solta, grandao_bate, grandao_cai,
           esguicho, isca_come, porta, movel, foto, morador_chegou, conquista): EFEITOS[_f.__name__] = _f
for _f, _n in ((carinho, 2), (galinha, 3), (ovelha, 2), (vaquinha, 2), (casca_rola, 2), (grandao_passo, 2), (bater_palma, 2)): EFEITOS.update({f'{_f.__name__}_{k}': (lambda f=_f, k=k: f(k)) for k in range(1, _n + 1)})
LACOS = dict(tacho_laco=tacho_laco, queijeira_laco=queijeira_laco, tear_laco=tear_laco, fogueira_laco=fogueira_laco, agua_laco=agua_laco)
LONGOS = ('presente', 'pedido_feito', 'subiu_nivel', 'terra_revive', 'estacao', 'morador_chegou', 'conquista', 'grandao_cai', 'poeira_voa', 'bater_palma_1', 'bater_palma_2')      # um segundo ou mais: vao em ogg
ALVO = dict(coracao=-20, mesa=-20, banca=-20, carta=-20, selo=-19, vestir=-20, carinho_1=-22, carinho_2=-22, galinha_1=-23, galinha_2=-22, galinha_3=-23, ovelha_1=-22, ovelha_2=-22, vaquinha_1=-21, vaquinha_2=-21, lanterna=-19, apito=-20,
            casca_rola_1=-23, casca_rola_2=-23, poeira_voa=-23, grandao_passo_1=-18, grandao_passo_2=-18, grandao_bate=-16, grandao_cai=-17.5, esguicho=-22, isca_come=-21, porta=-20, movel=-20, foto=-20, bater_palma_1=-21, bater_palma_2=-21, pedido=-20,
            terra_revive=-16, tacho_laco=-30, queijeira_laco=-30, tear_laco=-30, fogueira_laco=-31, agua_laco=-32)
