"""Efeitos curtos, em mono. Cada funcao devolve o som cru; gerar.py acerta o volume.
O que e musical fica em do maior, para nao brigar com musica_dia."""
import numpy as np
from sintese import *


def junta(dur, *partes, sala=0, eco=.0):
    """partes: (tempo, som, ganho)"""
    m = Mesa(dur)
    for t, s, g in partes: m.por(t, s, g, eco=eco)
    return m.sai(sala or .2)


def melodia(m, inst, notas, ganho=1.0, eco=.25, r=None):
    for t, n, *g in notas: m.por(t, inst(hz(n), r), ganho * (g[0] if g else 1), eco=eco)


# ---- fazenda
def passo(k):
    r = dado(f'passo{k}'); f = (205, 180, 228)[k - 1]
    return junta(.15, (0, batida(r, f, .12, .022, .5), .8), (.004, massa(r, .12, 700 + 90 * k, 420, 420, 60, .008, .028), .55))


def cavar(k):
    r = dado(f'cavar{k}'); f = (175, 158)[k - 1]
    return junta(.42, (0, batida(r, f, .16, .04, .8), 1), (.015, massa(r, .20, 520, 980, 420, 34, .03, .07), .8), (.13, graos(r, .27, 13, (380, 1100)), .30))


def plantar():
    r = dado('plantar'); return junta(.30, (0, massa(r, .10, 900, 500, 300, 40, .01, .03), .45), (.05, bolha(230, 620, .13, .035), .9), (.17, batida(r, 210, .11, .022), .55))


def regar():
    r = dado('regar'); n = quadros(.70); chuva = sopro(r, np.geomspace(1500, 1050, n), 700) * curva(n, (0, 0), (.15, 1), (.6, .8), (1, 0)) * .16
    p = [(0, pontas(filtra(chuva, pb(2800, 2)), .01, .08), 1)]
    for u in np.sort(r.random(15)): f = r.uniform(520, 1050); p.append((.04 + u * .54, bolha(f, f * r.uniform(1.35, 1.8), .075, .016), r.uniform(.25, .6)))
    return junta(.75, *p)


def colher(k):
    r = dado(f'colher{k}'); f = (300, 340, 382)[k - 1]                      # sobe um tom por colheita
    return junta(.34, (0, massa(r, .10, 520, 1150, 300, 45, .03, .04), .6), (.075, bolha(f, f * 2.6, .14, .035), 1), (.14, kalimba((783.99, 880, 1046.5)[k - 1], r, .2), .22))


def tapar():
    r = dado('tapar'); return junta(.40, (0, massa(r, .22, 950, 420, 420, 30, .04, .08), .8), (.17, batida(r, 165, .17, .045, .8), 1), (.05, graos(r, .2, 7, (350, 800)), .2))


def moeda():
    r = dado('moeda'); m = Mesa(.60); melodia(m, lambda f, r: marimba(f, r, .45), [(0, 'G5', .8), (.075, 'C6')], .9, .2, r); m.por(0, madeira(1050, r), .25); return m.sai(.25)


def comprar():
    r = dado('comprar'); m = Mesa(.70); melodia(m, lambda f, r: marimba(f, r, .5), [(0, 'E5', .7), (.08, 'G5', .8), (.16, 'C6')], .9, .2, r)
    m.por(0, bolha(260, 520, .09, .025), .6); m.por(.24, madeira(760, r), .35); return m.sai(.25)


def abastecer():
    r = dado('abastecer'); return junta(.42, (0, massa(r, .14, 1000, 560, 380, 40, .02, .05), .5), (.09, madeira(440, r), .7), (.10, batida(r, 190, .14, .035), .8), (.17, madeira(523, r), .4), (.19, graos(r, .18, 6, (450, 1000)), .22))


def pegar(): return junta(.22, (0, bolha(340, 860, .12, .03), 1), (.05, madeira(700, dado('pegar')), .25))


def pronto():
    r = dado('pronto'); m = Mesa(.80); melodia(m, lambda f, r: kalimba(f, r, .7), [(0, 'C5', .8), (.13, 'G5', 1)], .8, .3, r); m.por(0, madeira(620, r), .4); m.por(.13, madeira(820, r), .3); return pontas(m.sai(.35), .001, .3)


def pesquisa():
    r = dado('pesquisa'); m = Mesa(1.2)
    melodia(m, lambda f, r: marimba(f, r, .7), [(0, 'G4', .7), (.09, 'C5', .7), (.18, 'E5', .8), (.27, 'G5', .9), (.42, 'C6', 1)], .7, .3, r)
    melodia(m, lambda f, r: kalimba(f, r, .75), [(.42, 'E5', .6), (.42, 'G5', .5), (.44, 'C6', .7)], .7, .35, r)
    for t, f in ((.40, 500), (.52, 660), (.62, 840)): m.por(t, bolha(f, f * 1.7, .08, .02), .28)
    return pontas(m.sai(.45), .001, .4)


# ---- botoes
def toque(): return junta(.08, (0, bolha(430, 640, .07, .016, .0015), 1), (0, madeira(900, dado('toque')), .15))
def escolher(): return junta(.16, (0, madeira(660, dado('escolher')), .7), (.004, bolha(520, 800, .09, .02), .7))
def erro(): r = dado('erro'); return junta(.42, (0, marimba(hz('A4'), r, .3), .8), (.12, marimba(hz('E4'), r, .29), .9), (0, batida(r, 180, .1, .02), .4), (.12, batida(r, 160, .1, .02), .4))
def abrir(): r = dado('abrir'); return junta(.30, (0, massa(r, .13, 480, 1200, 320, 40, .03, .05), .6), (.05, bolha(300, 760, .13, .035), .8), (.12, madeira(780, r), .2))
def fechar(): r = dado('fechar'); return junta(.24, (0, massa(r, .12, 1100, 460, 320, 40, .02, .05), .6), (.05, bolha(640, 270, .12, .035), .8), (.11, batida(r, 190, .1, .02), .35))
def girar(): r = dado('girar'); return junta(.24, (0, madeira(560, r), .8), (.055, madeira(750, r), .7), (0, massa(r, .1, 700, 900, 260, 50, .02, .03), .3))


def construir():
    r = dado('construir'); return junta(.52, (0, madeira(420, r), .8), (0, batida(r, 200, .12, .03), .7), (.13, madeira(470, r), .7), (.13, batida(r, 215, .12, .03), .6),
                                        (.27, massa(r, .12, 1000, 480, 380, 40, .015, .05), .6), (.28, batida(r, 165, .18, .05), 1), (.28, marimba(hz('C4'), r, .24), .35))


def remover():
    r = dado('remover'); return junta(.36, (0, massa(r, .16, 460, 1250, 340, 34, .05, .06), .7), (.12, bolha(560, 240, .14, .04), .9), (.21, madeira(480, r), .4))



# ---- maquinas em laco: tudo da a volta, sem emenda
def moinho_laco():
    r = dado('moinho'); d = 2.4; m = Mesa(d, True); n = m.n; t = np.arange(n) / SR; gira = .62 + .38 * np.cos(2 * np.pi * 5 / d * t)
    m.por(0, filtra(r.standard_normal(n), pf(330, .8), pb(900, 2), volta=True) * gira, .95)
    m.por(0, filtra(r.standard_normal(n), pf(950, 1.4), pb(1800, 2), volta=True) * (1.0 - gira) ** 2, .8)
    for k in range(10): m.por(k * d / 10 + r.uniform(-.006, .006), madeira((392, 330)[k % 2] * r.uniform(.985, 1.015), r), (.36, .24)[k % 2])
    for k in range(26): m.por((k + r.random()) * d / 26, graos(r, .06, 2, (500, 1200), (.003, .008)), r.uniform(.03, .10))
    return m.sai()


def forno_laco():
    r = dado('forno'); d = 2.8; m = Mesa(d, True); n = m.n; t = np.arange(n) / SR; treme = 1 + .22 * np.sin(2 * np.pi * 3 / d * t) + .16 * np.sin(2 * np.pi * 7 / d * t + 1) + .10 * np.sin(2 * np.pi * 11 / d * t + 2)
    m.por(0, filtra(r.standard_normal(n), pf(260, .7), pb(620, 2), volta=True) * treme, 1.0)
    m.por(0, filtra(r.standard_normal(n), pf(700, 1), pb(1300, 2), volta=True) * treme[::-1], .22)
    for k in range(17): m.por((k + r.random()) * d / 17, modos(r.uniform(480, 1300), [(1, 1, .006), (1.8, .5, .004)], .05, .3, r), r.uniform(.08, .30))
    for k in range(4): f = r.uniform(230, 330); m.por((k + r.random() * .8) * d / 4, bolha(f, f * 1.7, .11, .028), .16)
    return m.sai()


# ---- dia, noite e bichos
def dormir():
    r = dado('dormir'); m = Mesa(1.5); melodia(m, lambda f, r: kalimba(f, r, 1.0), [(0, 'G5', .8), (.24, 'E5', .75), (.48, 'D5', .7), (.76, 'C5', .7)], .8, .45, r)
    m.por(.76, kalimba(hz('G4'), r, .7), .4, eco=.4); return pontas(m.sai(.6), .001, .35)


def acordar():
    """Galo de brinquedo: co, co-ri, coooo."""
    r = dado('galo'); m = Mesa(1.5); O = [(560, 160, 1), (980, 200, .55), (2300, 400, .08)]; I = [(480, 150, .8), (1700, 300, .6), (2500, 400, .15)]
    def silaba(f, d, forma, *env): n = quadros(d); return voz(curva(n, *f), forma, curva(n, *env), r, .05, -5)
    e = ((0, 0), (.15, 1), (.7, .9), (1, 0))
    m.por(.02, silaba([(0, 430), (.4, 500), (1, 440)], .15, O, *e), .7, eco=.12); m.por(.21, silaba([(0, 450), (.5, 540), (1, 520)], .13, O, *e), .75, eco=.12)
    m.por(.36, silaba([(0, 560), (.5, 680), (1, 700)], .15, I, *e), .8, eco=.12)
    m.por(.53, silaba([(0, 600), (.18, 740), (.55, 700), (.8, 610), (1, 470)], .78, O, (0, 0), (.08, 1), (.5, .9), (.8, .55), (1, 0)), 1, eco=.12); return pontas(m.sai(.3), .002, .1)


def mugido(nome, f, d, forca, treme=0):
    r = dado(nome); n = quadros(d); t = np.arange(n) / SR; f0 = curva(n, *f) * (1 + treme * np.sin(2 * np.pi * 8.5 * t)); u = np.linspace(0, 1, n); abre = curva(n, (0, 0), (.12, 0), (.35, 1), (.75, .9), (1, .1))
    return voz(f0, [(300 + 170 * abre, 110, 1), (650 + 330 * abre, 160, .15 + .55 * abre), (2100, 350, .05)], curva(n, *forca), r, .03, -4)


def vaca(): return mugido('vaca', [(0, 175), (.3, 215), (.65, 205), (1, 160)], .95, [(0, 0), (.12, .55), (.35, 1), (.7, .85), (1, 0)])


def vaca_nervosa():
    a = mugido('vaca_n1', [(0, 235), (.5, 290), (1, 265)], .24, [(0, 0), (.2, .9), (.7, .9), (1, 0)], .012); b = mugido('vaca_n2', [(0, 250), (.3, 335), (.7, 300), (1, 220)], .56, [(0, 0), (.15, 1), (.6, .9), (1, 0)], .03)
    return junta(.86, (0, a, .8), (.27, b, 1))


# ---- ataque
def aviso():
    """O sininho da vaca e tres notas graves de madeira. Serio, mas de brinquedo."""
    r = dado('aviso'); m = Mesa(1.5); sino = lambda f: modos(f, [(1, 1, .16), (1.48, .7, .12), (2.1, .3, .07), (3.0, .12, .04)], .6, .2, r)
    for t, f, g in ((0, 540, .55), (.09, 575, .35), (.19, 540, .5)): m.por(t, sino(f), g, eco=.15)
    for t, n, g in ((.34, 'A3', .9), (.60, 'A3', .8), (.86, 'C4', 1)): m.por(t, marimba(hz(n), r, .6), g, eco=.3); m.por(t, marimba(hz(n) * 2, r, .5), .35 * g, eco=.3); m.por(t, batida(r, 165, .16, .05), .55 * g)
    return pontas(m.sai(.5), .001, .25)


def pegada(): r = dado('pegada'); return junta(.24, (0, batida(r, 170, .15, .03, .8), .9), (.01, graos(r, .20, 9, (420, 1000)), .42))


def besta_tiro():
    r = dado('besta'); n = quadros(.13); vento = pontas(filtra(sopro(r, np.geomspace(1300, 600, n), 380), pb(2600, 2)) * queda(n, .02, .035), .004, .03)
    return junta(.38, (0, madeira(520, r), .8), (.004, corda(146.8, .28, .45, .3, .34, r), .9), (.02, vento, .26), (.03, batida(r, 200, .1, .02), .35))


def besta_acerto(): r = dado('acerto'); return junta(.26, (0, batida(r, 215, .13, .03, .9), 1), (0, madeira(610, r), .5), (.012, graos(r, .2, 8, (600, 1500)), .4))


def farelo_come():
    r = dado('come'); p = []
    for t, g in ((0, 1), (.17, .85), (.33, .7)): p += [(t, massa(r, .11, 620, 1250, 420, 55, .015, .035), .8 * g), (t + .015, graos(r, .09, 7, (600, 1500), (.003, .008), 1), .55 * g), (t + .06, bolha(280, 420, .07, .018), .4 * g)]
    return junta(.50, *p)


def farelo_cai(): r = dado('fcai'); return junta(.62, (0, bolha(520, 230, .14, .04), .55), (.03, batida(r, 200, .13, .03, .8), .7), (.05, graos(r, .54, 34, (480, 1700), (.004, .013), 1.7), .62))


def farelo_ri():
    """He-he-he de barriga cheia, com um arrotinho no fim."""
    r = dado('ri'); m = Mesa(.80); E1 = [(520, 130, 1), (1500, 260, .5), (2400, 400, .1)]
    for k, (t, f) in enumerate(((0, 410), (.13, 440), (.26, 395), (.39, 350))):
        n = quadros(.11); m.por(t, voz(curva(n, (0, f * .9), (.35, f), (1, f * .82)), E1, curva(n, (0, 0), (.3, 1), (.6, .8), (1, 0)), r, .16, -5), .9 - .08 * k)
    n = quadros(.17); m.por(.58, voz(curva(n, (0, 170), (.5, 205), (1, 150)), [(430, 120, 1), (820, 180, .5)], curva(n, (0, 0), (.2, 1), (.7, .8), (1, 0)), r, .1, -4), .75); return m.sai()


def torrao_passo(): r = dado('tpasso'); return junta(.40, (0, batida(r, 128, .3, .07, .9), 1), (.01, batida(r, 260, .14, .035, .8), .6), (.03, graos(r, .26, 9, (280, 700), (.006, .016)), .32))
def torrao_bate(): r = dado('tbate'); return junta(.42, (0, batida(r, 145, .28, .06, 1), 1), (0, madeira(340, r), .7), (.012, massa(r, .16, 700, 380, 380, 36, .01, .05), .5), (.04, graos(r, .3, 9, (350, 900)), .3))


def torrao_cai():
    r = dado('tcai'); return junta(.92, (0, batida(r, 175, .2, .05, .9), .7), (0, madeira(300, r), .5), (.15, batida(r, 150, .2, .05, .9), .8), (.32, batida(r, 120, .34, .09, 1), 1), (.05, graos(r, .82, 38, (260, 1000), (.006, .018), 1.3), .62), (.34, massa(r, .3, 620, 300, 380, 24, .02, .1), .4))


def cerca_bate(): r = dado('cbate'); return junta(.28, (0, madeira(330, r), 1), (.004, madeira(495, r), .5), (0, batida(r, 190, .13, .03), .6), (.07, madeira(360, r), .22))


def cerca_quebra():
    r = dado('cquebra'); return junta(.62, (0, madeira(410, r), .8), (.03, madeira(540, r), .7), (.055, madeira(365, r), .8), (.06, batida(r, 180, .18, .04, .9), .7), (.17, madeira(470, r), .5), (.27, madeira(395, r), .4), (.36, madeira(330, r), .3), (.05, graos(r, .5, 15, (500, 1200)), .3))


def racha():
    """Estalo seco em tres passos e um 'puf' de fumaca."""
    r = dado('racha'); n = quadros(.3); puf = pontas(filtra(sopro(r, np.geomspace(700, 330, n), 300), pb(1500, 2)) * queda(n, .05, .08), .01, .08)
    return junta(.66, (0, panela(330, r), .55), (0, madeira(620, r), .7), (.06, madeira(760, r), .5), (.10, madeira(540, r), .7), (.10, batida(r, 170, .18, .04, .9), .6), (.12, graos(r, .3, 12, (500, 1400)), .35), (.26, puf, .5))


# ---- vinhetas, com o comeco do tema do dia: sol do mi
def defendeu():
    r = dado('defendeu'); m = Mesa(2.1)
    for t, a, b in ((0, 'G4', 'E4'), (.13, 'C5', 'G4'), (.26, 'E5', 'C5'), (.46, 'D5', 'B4'), (.59, 'E5', 'C5'), (.78, 'G5', 'E5')): m.por(t, marimba(hz(a), r, 1), .8, eco=.25); m.por(t, marimba(hz(b), r, .8), .4, eco=.2)
    for k, n in enumerate(('G4', 'C5', 'E5', 'C6')): m.por(.78 + .014 * k, uku(hz(n), r), .42, eco=.25)
    m.por(.80, kalimba(hz('C6'), r, 1.2), .3, eco=.3)
    for t, f in ((0, 620), (.26, 780), (.46, 620), (.59, 780)): m.por(t, madeira(f, r), .3)
    m.por(.78, batida(r, 180, .2, .05), .6); m.por(.78, panela(523, r), .22, eco=.2); return pontas(m.sai(.5), .001, .4)


def estrago():
    """Desce devagar e termina com uma piscadela para cima: amanha conserta."""
    r = dado('estrago'); m = Mesa(2.1)
    for t, n, g in ((0, 'E4', .8), (.26, 'D4', .75), (.52, 'C4', .75), (.82, 'A3', .85)): m.por(t, marimba(hz(n), r, 1), g, eco=.3); m.por(t, marimba(hz(n) * 2, r, .8), .3 * g, eco=.3); m.por(t, corda(hz(n), .7, .4, .2, .8, r), .5 * g, eco=.2)
    m.por(.82, marimba(hz('E4'), r, .8), .35, eco=.3); m.por(.82, batida(r, 160, .2, .05), .4)
    for t, n in ((1.24, 'C5'), (1.38, 'E5')): m.por(t, kalimba(hz(n), r, .7), .42, eco=.35)
    return pontas(m.sai(.5), .001, .35)


def fim():
    """O tema inteiro em 5 segundos."""
    r = dado('fim'); m = Mesa(5.2); b = 60 / 104
    for t, n in ((0, 'G4'), (.5, 'C5'), (1, 'E5'), (2, 'D5'), (2.5, 'C5'), (3, 'E5'), (4, 'G5')): m.por(t * b, marimba(hz(n), r, 1), .8, eco=.25); m.por(t * b, kalimba(hz(n) * (1 if n[1] == '5' else 2), r, 1.4), .22, eco=.3)
    for t, ac in ((0, ('G4', 'C4', 'E4', 'C5')), (2, ('G4', 'D4', 'G4', 'B4')), (3, ('G4', 'C4', 'E4', 'C5')), (4, ('G4', 'C5', 'E5', 'C6')), (5, ('G4', 'C5', 'E5', 'C6'))):
        for k, n in enumerate(ac): m.por(t * b + .016 * k, uku(hz(n), r), .36, eco=.2)
    for t, n in ((0, 'C3'), (2, 'G3'), (3, 'C3'), (4, 'C3')): m.por(t * b, baixo(hz(n), r), .5)
    m.por(4 * b, assobio(hz('G5'), 1.5, hz('E5'), r), .16, eco=.4); m.por(4 * b, assobio(hz('E5'), 1.5, hz('C5'), r), .12, eco=.4)
    for t in (0, 1, 2, 3, 4): m.por(t * b, madeira((620, 780)[t % 2], r), .28)
    m.por(4 * b, batida(r, 180, .2, .05), .5); m.por(4 * b, panela(523, r), .2, eco=.2); return pontas(m.sai(.6), .001, 1.0)


EFEITOS = {**{f'passo_{k}': (lambda k=k: passo(k)) for k in (1, 2, 3)}, **{f'cavar_{k}': (lambda k=k: cavar(k)) for k in (1, 2)}, **{f'colher_{k}': (lambda k=k: colher(k)) for k in (1, 2, 3)}}
for _f in (plantar, regar, tapar, moeda, comprar, erro, toque, abrir, fechar, escolher, construir, remover, girar, abastecer, pegar, pronto, pesquisa, dormir, acordar, vaca, vaca_nervosa, aviso, pegada, besta_tiro, besta_acerto,
           farelo_come, farelo_cai, farelo_ri, torrao_passo, torrao_bate, torrao_cai, cerca_bate, cerca_quebra, racha, defendeu, estrago, fim): EFEITOS[_f.__name__] = _f
LACOS = dict(moinho_laco=moinho_laco, forno_laco=forno_laco)
# Volume percebido (LUFS no trecho mais alto). O que se repete o tempo todo fica um pouco abaixo.
ALVO = dict(toque=-23, escolher=-22, passo_1=-23, passo_2=-23, passo_3=-23, girar=-21, torrao_passo=-20, pegada=-21, farelo_come=-20, moinho_laco=-29, forno_laco=-30, dormir=-20)
PADRAO = -18
