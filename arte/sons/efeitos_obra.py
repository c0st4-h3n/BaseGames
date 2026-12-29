"""A obra e as tres oficinas da 0.4: machado, picareta, moita, arvore, pedra, o Mestre Joao, a casa que cresce, o cata-vento, a granja, a leiteria e a fiacao.
Tudo e massa e madeira de brinquedo: nada estala fino nem assusta. O que tem nota fica em do maior."""
import numpy as np
from sintese import *
from efeitos import junta, melodia
from efeitos_vila import _chiado, kal, mar, range_, rasga, vento


def lasca(r, dur, quantos): return graos(r, dur, quantos, (420, 1300), (.004, .012), 1.7)


# ---- limpar o chao
def machado(k):
    """Entra na madeira de massa e prende um tiquinho. As tres descem de tom: seguidas, parece que avanca."""
    r = dado(f'machado{k}'); f = (345, 320, 368)[k - 1]
    return junta(.40, (0, madeira(f, r), .95), (0, batida(r, .56 * f, .15, .032, .9), .95), (.004, madeira(1.9 * f, r), .30), (.012, massa(r, .11, 900, 480, 380, 44, .006, .03), .55), (.05, lasca(r, .28, 7 + k), .34))


def picareta(k):
    """Ponta na pedra: um tim abafado, que nao e sino, e areia caindo."""
    r = dado(f'picareta{k}'); f = (930, 860, 1010)[k - 1]; tim = modos(f, [(1, 1, .045), (1.47, .6, .03), (2.32, .25, .018), (3.4, .1, .01)], .26, .2, r)
    return junta(.42, (0, tim, .55), (0, batida(r, 205, .12, .024, 1), .95), (.003, madeira(470 + 25 * k, r), .55), (.03, graos(r, .34, 11, (380, 1250), (.004, .011), 1.8), .42))


def moita_sai():
    """Folha que chacoalha, a raiz que segura e o plop de quando solta."""
    r = dado('moita'); p = [(t, vento(r, .13, ((0, 900 + 160 * k), (1, 1500 + 120 * k)), 750, ((0, 0), (.3, 1), (1, 0)), 2700), g) for k, (t, g) in enumerate(((0, .55), (.10, .7), (.20, .85)))]
    return junta(.74, *p, (.12, massa(r, .20, 420, 900, 320, 34, .08, .06), .75), (.33, bolha(210, 720, .15, .042), 1), (.35, lasca(r, .30, 14), .40), (.46, batida(r, 190, .13, .03, .8), .5))


def arvore_cai():
    """Estala duas vezes, range tombando, a copa passa pelo ar e deita num baque de massa. Depois assenta folha e graveto."""
    r = dado('arvore'); m = Mesa(2.55); B = 1.42
    for t, f, g in ((0, 330, .7), (.13, 290, .55), (.46, 250, .5)): m.por(t, madeira(f, r), g); m.por(t, lasca(r, .16, 6), .22 * g)
    m.por(.16, range_(r, 1.10, 330, 205, .030, ((0, .25), (.35, 1), (.85, .8), (1, .2))), .60, eco=.10)
    m.por(.62, vento(r, .92, ((0, 380), (.75, 1250), (1, 700)), 520, ((0, 0), (.8, 1), (1, 0)), 2300), .62)
    for t, f, g in ((B, 122, .95), (B + .16, 158, .4)): m.por(t, batida(r, f, .42, .07, 1), g); m.por(t, batida(r, 2.05 * f, .26, .05, .9), 1.0 * g)
    m.por(B + .01, massa(r, .42, 640, 260, 380, 22, .015, .13), .75); m.por(B + .02, madeira(235, r), .4)
    m.por(B + .02, vento(r, .40, ((0, 1500), (1, 620)), 700, ((0, 0), (.06, 1), (.4, .4), (1, 0)), 2500), .45)
    m.por(B + .06, lasca(r, .85, 30), .42)
    for t, f in ((B + .46, 520), (B + .66, 610)): m.por(t, madeira(f, r), .13)
    return pontas(m.sai(.3), .001, .25)


def pedra_quebra():
    """Racha em dois tempos e desmancha em pedra miuda. Grave, sem caco fino."""
    r = dado('pquebra'); return junta(.92, (0, batida(r, 175, .20, .045, 1), 1), (0, madeira(400, r), .8), (.002, panela(330, r)[:quadros(.3)] * np.linspace(1, 0, quadros(.3)), .30), (.085, madeira(300, r), .8), (.085, batida(r, 145, .22, .05, 1), .85),
                                       (.10, massa(r, .22, 620, 300, 380, 30, .01, .07), .5), (.10, graos(r, .74, 26, (260, 1000), (.006, .017), 1.7), .62), (.30, madeira(255, r), .32), (.44, madeira(290, r), .22))


def madeira_pega():
    """Dois toquinhos de tora que se encostam, e o plop de guardar."""
    r = dado('mpega'); return junta(.38, (0, madeira(395, r), .8), (.0, batida(r, 220, .09, .02), .4), (.075, madeira(500, r), .7), (.13, bolha(320, 760, .11, .03), .75), (.15, madeira(445, r), .28))


# ---- o Mestre Joao
def martelo_joao(k):
    """Cabo curto em tijolo de barro: toc seco e redondo. As notas sao as do assobio dele."""
    r = dado(f'martelo{k}'); f = (hz('E4'), hz('G4'), hz('C5'))[k - 1] * 1.12
    return junta(.26, (0, madeira(f, r), .9), (.002, panela(1.62 * f, r)[:quadros(.12)] * np.linspace(1, 0, quadros(.12)), .22), (0, batida(r, 215, .10, .022, .8), .7), (.02, massa(r, .06, 620, 400, 280, 50, .008, .02), .22))


def assobio_joao():
    """A primeira voz de um dueto: sobe, brinca e para no ar, esperando a segunda."""
    r = dado('ajoao'); m = Mesa(1.95); ant = None
    for t, n, d, g in ((0, 'G5', .13, .8), (.15, 'E5', .13, .75), (.30, 'G5', .13, .8), (.46, 'C6', .32, 1), (.84, 'A5', .15, .8), (1.02, 'B5', .60, .9)):
        m.por(t, assobio(hz(n), d, ant, r), .42 * g, eco=.45); ant = hz(n)
    m.por(0, madeira(560, r), .12); m.por(.46, madeira(660, r), .12); return pontas(m.sai(.55), .002, .3)


def casa_cresce():
    """Tres punhados de barro que sobem, martelada em cima, e a janela nova que acende."""
    r = dado('cresce'); m = Mesa(2.15)
    for k in range(3):
        t = .19 * k; m.por(t, massa(r, .20, 380 + 110 * k, 720 + 240 * k, 330, 30, .04, .06), .75); m.por(t + .07, bolha(200 * 1.25 ** k, 430 * 1.25 ** k, .15, .045), .7); m.por(t + .10, batida(r, 180 + 14 * k, .13, .03, .8), .5)
    for t, n in ((.62, 'E4'), (.74, 'G4'), (.86, 'C5')): m.por(t, madeira(1.12 * hz(n), r), .55); m.por(t, batida(r, 210, .08, .018), .35)
    melodia(m, mar(.6), [(.62, 'E4', .6), (.74, 'G4', .7), (.86, 'C5', .8), (1.02, 'E5', 1)], .55, .3, r); rasga(m, 1.01, 'G4 C5 E5 G5', r, .36); m.por(1.02, baixo(hz('C3'), r, .9), .36)
    melodia(m, kal(1.0), [(1.04, 'G5', .6), (1.15, 'C6', .8), (1.29, 'E6', .5)], .55, .45, r); m.por(1.02, bolha(320, 880, .13, .036), .45); return pontas(m.sai(.5), .001, .5)


def catavento(k):
    """Vai e volta: ferro velho e leve no pino de madeira. Pode repetir a manha toda sem encher."""
    r = dado(f'catavento{k}'); a, b = ((455, 590), (560, 430))[k - 1]
    return junta(.60, (0, range_(r, .40, a, b, .021, ((0, .2), (.45, 1), (1, .15))), .8), (.02, vento(r, .44, ((0, 520), (.5, 900), (1, 560)), 300, ((0, 0), (.5, 1), (1, 0)), 1600), .30), (.44, madeira((610, 540)[k - 1], r), .30))


def cuco():
    """O relogio de casa: portinha, duas notas de flauta de barro e portinha."""
    r = dado('cuco'); m = Mesa(1.0); flauta = lambda n, d: assobio(hz(n), d, hz(n) * 1.02, r) + .25 * np.pad(marimba(hz(n), r, .2), (0, quadros(d + .06)))[:quadros(d + .06)]
    m.por(0, madeira(820, r), .45); m.por(.09, flauta('G5', .16), .55, eco=.3); m.por(.34, flauta('E5', .26), .55, eco=.3); m.por(.76, madeira(700, r), .35); return pontas(m.sai(.3), .001, .12)


# ---- as tres oficinas: gente trabalhando, nenhum bicho
def granja_laco():
    """Palha na caixa, ovo por ovo no lugar, de dois em dois, e a tampa que fecha."""
    r = dado('granja'); d = 3.6; m = Mesa(d, True); t = np.arange(m.n) / SR; _chiado(m, r, 320, .8, 650, .8 + .2 * np.sin(2 * np.pi * 2 / d * t), .10)
    ovo = lambda f: modos(f, [(1, 1, .020), (1.9, .35, .012), (2.9, .12, .006)], .11, .18, r)
    for k, q in enumerate((.10, .34, .78, 1.02, 1.46, 1.70)):
        f = (690, 760)[k % 2] * r.uniform(.98, 1.02); m.por(q, vento(r, .16, ((0, 1100), (1, 1750)), 700, ((0, 0), (.35, 1), (1, 0)), 2500), .34); m.por(q + .11, ovo(f), .55); m.por(q + .11, batida(r, 230, .07, .016), .25)
    for q, g in ((2.12, .5), (2.30, .38)): m.por(q, vento(r, .26, ((0, 800), (.5, 1600), (1, 1000)), 650, ((0, 0), (.4, 1), (1, 0)), 2500), g)
    m.por(2.66, madeira(410, r), .55); m.por(2.66, batida(r, 200, .12, .028), .45); m.por(2.80, madeira(520, r), .30); m.por(3.14, bolha(330, 560, .10, .028), .22); return m.sai()


def leiteria_laco():
    """A pa sobe e desce no creme: chuap, toc. O leite engrossa e pinga no balde."""
    r = dado('leiteria'); d = 3.2; m = Mesa(d, True); t = np.arange(m.n) / SR; _chiado(m, r, 260, .8, 520, .8 + .2 * np.sin(2 * np.pi * 4 / d * t), .16)
    for k in range(4):
        a = k * d / 4 + .06; m.por(a, massa(r, .26, 360, 760, 260, 20, .09, .08), .75); m.por(a + .04, bolha(170 + 12 * k, 330 + 20 * k, .17, .055, .01), .50); m.por(a + .36, massa(r, .20, 700, 330, 260, 20, .04, .08), .60); m.por(a + .47, madeira((330, 352)[k % 2], r), .38); m.por(a + .47, batida(r, 170, .12, .03), .40)
    for q, f in ((.28, 560), (.98, 640), (1.24, 520), (1.90, 600), (2.62, 540), (2.86, 670)): m.por(q + r.uniform(-.02, .02), bolha(f, f * 1.6, .08, .020), r.uniform(.20, .32))
    return m.sai()


def fiacao_laco():
    """A roda gira macia, o pedal marca o passo e o fio canta baixinho."""
    r = dado('fiacao'); d = 3.0; m = Mesa(d, True); t = np.arange(m.n) / SR; roda = .55 + .45 * np.sin(2 * np.pi * 5 / d * t)
    _chiado(m, r, 560, 1.3, 1200, roda, .55); _chiado(m, r, 1150, 1.6, 2100, .5 + .5 * np.sin(2 * np.pi * 5 / d * t + 1.4), .42)
    fio = 2 * np.pi * np.cumsum(round(d * hz('G4')) / d + 3 * np.cos(2 * np.pi * 5 / d * t)) / SR; m.por(0, (np.sin(fio) + .35 * np.sin(2 * fio) + .12 * np.sin(3 * fio)) * (.6 + .4 * roda), .06)
    for k in range(5): a = k * d / 5 + .05; m.por(a, madeira((410, 440)[k % 2], r), .40); m.por(a, batida(r, 185, .11, .028), .28); m.por(a + .30, madeira(620, r), .20)
    return m.sai()


EFEITOS = {_f.__name__: _f for _f in (moita_sai, arvore_cai, pedra_quebra, madeira_pega, assobio_joao, casa_cresce, cuco)}
for _f, _n in ((machado, 3), (picareta, 3), (martelo_joao, 3), (catavento, 2)): EFEITOS.update({f'{_f.__name__}_{k}': (lambda f=_f, k=k: f(k)) for k in range(1, _n + 1)})
LACOS = dict(granja_laco=granja_laco, leiteria_laco=leiteria_laco, fiacao_laco=fiacao_laco)
LONGOS = ('arvore_cai', 'assobio_joao', 'casa_cresce')           # mais de um segundo: vao em ogg
# O machado, a picareta e o martelo tocam muitas vezes seguidas; o cata-vento, a manha inteira.
ALVO = dict(machado_1=-20, machado_2=-20, machado_3=-20, picareta_1=-21, picareta_2=-21, picareta_3=-21, moita_sai=-20, madeira_pega=-21, martelo_joao_1=-23, martelo_joao_2=-23, martelo_joao_3=-23, assobio_joao=-23, catavento_1=-26, catavento_2=-26, cuco=-22,
            pedra_quebra=-19, casa_cresce=-19, granja_laco=-31, leiteria_laco=-30, fiacao_laco=-31)
