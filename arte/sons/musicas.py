"""Partituras e ambientes. Cada compasso e escrito como 'nota:tempos'; '-' e pausa. O laco fecha sozinho (Mesa com volta)."""
import numpy as np
from sintese import *

# Do violao tenor ao ukulele: as quatro cordas de cada acorde, como a mao faz mesmo
CORDAS = dict(C='G4 C4 E4 C5', F='A4 C4 F4 A4', G='G4 D4 G4 B4', Am='A4 C4 E4 A4', Dm='A4 D4 F4 A4', Em='G4 E4 G4 B4', E='G#4 E4 G#4 B4')
FUND = dict(C='C3', F='F3', G='G3', Am='A3', Dm='D3', Em='E3', E='E3')
QUINTA = dict(C='G3', F='C4', G='D4', Am='E4', Dm='A3', Em='B3', E='B3')

DIA = dict(bpm=84, tempos=4, balanco=.04, cifra='C F  C C F C Am Dm G C  F C  F G Em Am F G C C  C C F C Am Dm G C', kalimba='''
-:4 | -:4
G4:.5 C5:.5 E5:1 D5:.5 C5:.5 -:1 | E5:1.5 G4:.5 -:2 | A4:.5 C5:.5 F5:1 D5:.5 C5:.5 -:1 | E5:2 -:2
C5:.5 E5:.5 A5:1 G5:.5 E5:.5 -:1 | F5:1 D5:1 A4:1 -:1 | D5:.5 E5:.5 D5:.5 B4:.5 G4:1 -:1 | C5:2 -:2
-:2 C5:.5 A4:.5 -:1 | -:4
-:4 | -:3 G4:1 | -:4 | -:3 A4:1 | -:4 | -:4 | -:4 | -:1 G4:.5 E4:.5 C4:1 -:1
G4:.5 C5:.5 E5:1 D5:.5 C5:.5 -:1 | E5:1.5 G4:.5 -:2 | A4:.5 C5:.5 F5:1 D5:.5 C5:.5 -:1 | E5:2 -:2
C5:.5 E5:.5 A5:1 G5:.5 E5:.5 -:1 | F5:1 D5:1 A4:1 -:1 | D5:.5 E5:.5 D5:.5 B4:.5 G4:1 -:1 | C5:2 -:2''', assobio='''
-:4 | -:4 | -:4 | -:4 | -:4 | -:4 | -:4 | -:4 | -:4 | -:4 | -:4 | -:4
C5:1 F5:1 A5:2 | G5:1.5 D5:.5 B4:1 -:1 | B4:1 E5:1 G5:2 | E5:1.5 C5:.5 A4:1 -:1
A4:1 C5:1 F5:1.5 E5:.5 | D5:1 E5:.5 D5:.5 B4:1 -:1 | G5:1 E5:1 C5:2 | -:4
-:4 | -:4 | -:4 | -:4 | -:4 | -:4 | -:4 | -:4''')

NOITE = dict(bpm=66, tempos=3, balanco=0, cifra='C Am F G C Am F C Dm G Em Am F C G C', kalimba='''
E5:2 G5:1 | E5:2 -:1 | C5:2 A4:1 | D5:2 -:1 | E5:2 G5:1 | A5:2 E5:1 | F5:1 C5:2 | -:3
F5:2 D5:1 | B4:2 -:1 | E5:2 B4:1 | C5:2 -:1 | A4:1 C5:1 F5:1 | E5:2 C5:1 | D5:1 B4:1 D5:1 | C5:2 -:1''')

ATAQUE = dict(bpm=118, tempos=4, balanco=.11, cifra='Am Am Dm Am Am Am E Am  F F Am Am Dm Dm E E  Am Am Dm Am Am Am E Am', marimba='''
A4:1 C5:1 E5:1 C5:1 | C5:.5 D5:.5 C5:.5 B4:.5 A4:1 -:1 | D5:1 F5:1 A5:1 F5:1 | E5:.5 F5:.5 E5:.5 D5:.5 C5:1 -:1
A4:1 C5:1 E5:1 C5:1 | C5:.5 D5:.5 C5:.5 B4:.5 A4:1 -:1 | B4:.5 C5:.5 B4:.5 G#4:.5 E4:1 -:1 | A4:1 -:3
A4:1 C5:1 F5:1 -:1 | -:4 | A4:1 C5:1 E5:1 -:1 | -:4 | D5:.5 E5:.5 F5:1 D5:1 -:1 | A4:1 -:1 D5:1 -:1 | E5:.5 -:.5 E5:.5 -:.5 G#4:1 B4:1 | -:2 E5:.5 D5:.5 B4:.5 G#4:.5
A4:1 C5:1 E5:1 C5:1 | C5:.5 D5:.5 C5:.5 B4:.5 A4:1 -:1 | D5:1 F5:1 A5:1 F5:1 | E5:.5 F5:.5 E5:.5 D5:.5 C5:1 -:1
A4:1 C5:1 E5:1 C5:1 | C5:.5 D5:.5 C5:.5 B4:.5 A4:1 -:1 | B4:.5 C5:.5 B4:.5 G#4:.5 E4:1 -:1 | A4:1 -:3''')

FIM = dict(bpm=100, tempos=4, balanco=.04, cifra='C G Am F C F G C  F G Em Am F G C C', marimba='''
G4:.5 C5:.5 E5:1 D5:.5 C5:.5 E5:1 | D5:1.5 B4:.5 G4:1 -:1 | A4:.5 C5:.5 E5:1 D5:.5 C5:.5 E5:1 | C5:1.5 A4:.5 F4:1 -:1
G4:.5 C5:.5 E5:1 G5:2 | A5:1 G5:.5 F5:.5 C5:1 -:1 | D5:.5 E5:.5 D5:.5 B4:.5 G4:1 B4:1 | C5:2 -:2
-:4 | -:3 G4:1 | -:4 | -:3 A4:1 | A4:.5 C5:.5 F5:1 A5:1 F5:1 | G5:1 D5:.5 E5:.5 D5:1 B4:1 | C5:.5 E5:.5 G5:1 E5:1 C5:1 | C5:1 -:3''', assobio='''
-:4 | -:4 | -:4 | -:4 | -:4 | -:4 | -:4 | -:4
C5:1 F5:1 A5:2 | G5:1.5 D5:.5 B4:1 -:1 | B4:1 E5:1 G5:2 | E5:1.5 C5:.5 A4:1 -:1
A4:1 C5:1 F5:2 | D5:2 B4:1 -:1 | E5:3 -:1 | C5:2 -:2''')


def linhas(texto): return [[(p.rsplit(':', 1)[0], float(p.rsplit(':', 1)[1])) for p in c.split()] for l in texto.strip().split('\n') for c in l.split('|')]


def segunda(nota, acorde):
    """A segunda voz da dupla caipira: a nota do acorde logo abaixo, a uma terca ou mais."""
    base = {midi(n) % 12 for n in CORDAS[acorde].split()}; m = midi(nota) - 3
    while m % 12 not in base: m -= 1
    return 440 * 2 ** ((m - 69) / 12)


class Musica:
    def __init__(s, nome, p):
        s.p, s.r = p, dado(nome); s.b = 60 / p['bpm']; s.T = p['tempos']; s.cifra = p['cifra'].split(); s.mesa = Mesa(len(s.cifra) * s.T * s.b, True, 2); s.guarda = {}

    def quando(s, tempo):
        """Tempo em segundos, com o balanco no contratempo."""
        return (tempo + (s.p['balanco'] if abs(tempo % 1 - .5) < .01 else 0)) * s.b

    def som(s, inst, f):
        """Tres versoes de cada nota, para nao soar maquina."""
        k = (inst.__name__, round(f, 2), int(s.r.integers(3)))
        if k not in s.guarda: s.guarda[k] = inst(f, s.r)
        return s.guarda[k]

    def por(s, tempo, inst, f, ganho, lado=0, eco=.2, solto=.007): s.mesa.por(s.quando(tempo) + s.r.normal(0, solto), s.som(inst, f), ganho * s.r.uniform(.86, 1.08), lado, eco)

    def canta(s, voz, inst, ganho, lado, eco, dupla=None, so=None, oitava=1):
        for c, notas in enumerate(linhas(s.p[voz])):
            t = c * s.T
            for n, d in notas:
                if n != '-' and (so is None or c in so):
                    s.por(t, inst, hz(n) * oitava, ganho, lado, eco)
                    if dupla: s.por(t, dupla[0], segunda(n, s.cifra[c]) * oitava, dupla[1], -lado, eco)
                t += d

    def assobia(s, ganho, lado, eco):
        antes = None
        for c, notas in enumerate(linhas(s.p['assobio'])):
            t = c * s.T
            for n, d in notas:
                if n != '-': s.mesa.por(s.quando(t) - .03, assobio(hz(n), d * s.b * .94, antes, s.r), ganho, lado, eco); antes = hz(n)
                else: antes = None
                t += d


def musica_dia():
    m = Musica('dia', DIA); r = m.r; m.canta('kalimba', kalimba, .50, .12, .30, so=range(0, 20)); m.canta('kalimba', kalimba, .48, .15, .30, (marimba, .20), so=range(20, 28)); m.assobia(.17, -.12, .55)
    dedos = [(0, 1), (1, 2), (1.5, 0), (2.5, 3), (3, 2)]
    for c, a in enumerate(m.cifra):
        t = 4 * c; cordas = CORDAS[a].split(); vazio = c in (1, 11, 19, 27)
        for d, k in dedos:
            if (vazio and d > 1.5) or r.random() < .12: continue
            m.por(t + d, uku, hz(cordas[k]), .40 if d else .46, -.35, .22, .010)
        m.por(t, baixo, hz(FUND[a]), .34, 0, .05)
        if not vazio and c % 2: m.por(t + 2, baixo, hz(QUINTA[a]), .20, 0, .05)
        if 12 <= c < 19 or c >= 20:
            m.mesa.por(m.quando(t + 1), chocalho(r), .048, .4, .1); m.mesa.por(m.quando(t + 3), chocalho(r), .060, .4, .1)
            if c % 2: m.por(t + 3.5, madeira, 520, .09, .45, .3)
    return m.mesa.sai(.55, pb(6500, 1), pa(70))


def musica_noite():
    m = Musica('noite', NOITE); r = m.r; m.canta('kalimba', kalimba, .42, .1, .60, oitava=1)
    for c, a in enumerate(m.cifra):
        t = 3 * c; cordas = CORDAS[a].split(); m.por(t, baixo, hz(FUND[a]), .26, 0, .2)
        for d, k in ((1, 1), (2, 2)) if c % 4 != 3 else ((1, 1),): m.por(t + d, uku, hz(cordas[k]), .32, -.3, .45, .014)
        if c % 4 == 1: m.por(t + 1.5, marimba, hz(cordas[3]), .10, .35, .6, .02)
    return m.mesa.sai(.9, pb(3800, 1), pa(70))


def musica_ataque():
    m = Musica('ataque', ATAQUE); r = m.r; m.canta('marimba', marimba, .40, .08, .18, so=range(0, 16)); m.canta('marimba', marimba, .38, .08, .18, (marimba, .22), so=range(16, 24)); m.canta('marimba', pizz, .28, -.1, .12)
    def bate(t, inst, f, g, lado): m.por(t, inst, f, g, lado, .12, .005)
    for c, a in enumerate(m.cifra):
        t = 4 * c; meio = 8 <= c < 16; solo = c in (9, 11, 15); fecho = c in (7, 23)
        for k, n in enumerate((FUND[a], QUINTA[a], FUND[a], QUINTA[a])):                        # na ponta dos pes
            if not solo or k == 0: m.por(t + k, pizz, hz(n), .60 if k % 2 == 0 else .46, -.15, .1)
        for k, f in enumerate((880, 0, 660, 880, 0, 660, 880, 660)):                            # tique-taque
            if f and not (solo and k < 2): bate(t + k / 2, madeira, f, (.34, .24)[k % 2], .35)
        for k in (0, 1.5) if c % 2 == 0 else (0, 1.5, 3): m.mesa.por(m.quando(t + k), batida(r, 155, .2, .05), .42 if k == 0 else .30, 0, .06)   # baiao de leve
        if not solo:
            for k in (1, 3) if meio else (3,): bate(t + k, panela, 494, .19, -.4)
        if solo:                                                                                # a panela responde
            for k, f in ((0, 440), (.5, 440), (1, 587), (2, 494), (2.5, 587), (3, 440)) if c < 15 else ((0, 440), (.5, 494), (1, 587)): bate(t + k, panela, f, .32, -.25)
        if fecho:
            for k, f in ((1.5, 587), (2, 494), (3, 392)): bate(t + k, panela, f, .30, -.25)
        if meio or c >= 16:
            for k in range(8): m.mesa.por(m.quando(t + k / 2), chocalho(r, .05), (.045, .022)[k % 2], .5, .05)
    return m.mesa.sai(.35, pb(6000, 1), pa(75))


def musica_fim():
    m = Musica('fim', FIM); r = m.r; m.canta('marimba', marimba, .44, .1, .25, (marimba, .20)); m.canta('marimba', kalimba, .16, .25, .35, oitava=1); m.assobia(.17, -.15, .5)
    for c, a in enumerate(m.cifra):
        t = 4 * c; cordas = CORDAS[a].split(); fecho = c in (7, 15)
        for d, sobe, g in ((0, 0, .22), (1, 0, .17), (1.5, 1, .13), (2.5, 1, .13), (3, 0, .18), (3.5, 1, .12)):          # batida baixo-baixo-cima
            if fecho and d > 1: continue
            for k, n in enumerate(cordas[::-1] if sobe else cordas): m.por(t + d + .022 * k, uku, hz(n), g * 1.35, -.35, .18, .003)
        m.por(t, baixo, hz(FUND[a]), .34, 0, .05); m.por(t + 2, baixo, hz(QUINTA[a]), .25, 0, .05)
        if fecho: [m.por(t + d, madeira, f, .22, .3, .2) for d, f in ((2, 660), (2.5, 660), (3, 880))]; continue
        for k in range(8): m.mesa.por(m.quando(t + k / 2), chocalho(r, .05), (.045, .025)[k % 2], .45, .05)
        for k in (1, 3): m.mesa.por(m.quando(t + k), palma(r), .11, .2, .25)
        m.mesa.por(m.quando(t), batida(r, 160, .2, .05), .34, 0, .05); m.mesa.por(m.quando(t + 2.5), batida(r, 160, .2, .05), .22, 0, .05)
    return m.mesa.sai(.5, pb(6000, 1), pa(70))


# ---- ambientes
def ondas(r, n, quantas, forte=1.0):
    """Sobe e desce devagar e volta ao comeco no fim do laco."""
    t = np.arange(n) / n; x = sum(r.uniform(.5, 1) / k ** .5 * np.sin(2 * np.pi * (k * t + r.random())) for k in range(1, quantas + 1)); return np.clip(1 + forte * x / np.abs(x).max(), .05, None)


def pio(r, tipo, f):
    """Passarinho: tres jeitos de cantar, sempre abaixo de 3,6 kHz."""
    def nota(f0, f1, d, meio=None): n = quadros(d); c = curva(n, (0, f0), (.5, meio or (f0 + f1) / 2), (1, f1)); return pontas((np.sin(varre(c)) + .06 * np.sin(2 * varre(c))) * np.sin(np.linspace(0, np.pi, n)) ** 1.2, .004, .01)
    if tipo == 0: return [(k * .17, nota(f * 1.12, f * .92, .11), 1 - .12 * k) for k in range(3)]                                      # tiu tiu tiu
    if tipo == 1: return [(0, nota(f * .9, f, .22, f * 1.06), .9), (.30, nota(f * .75, f * .78, .30, f * .72), .8)]                     # bem-te-vi de longe
    return [(k * .085, nota(f * (1 + .10 * (k % 2)), f * (.94 + .10 * (k % 2)), .06), .5 + .5 * np.sin(np.pi * (k + 1) / 8)) for k in range(7)]   # trinado


def ambiente_dia():
    r = dado('amb_dia'); d = 22.0; m = Mesa(d, True, 2); n = m.n
    for lado in (-.7, .7): m.por(0, filtra(r.standard_normal(n), pf(420, .6), pb(900, 2), volta=True) * ondas(r, n, 5, .75), .085, lado)
    m.por(0, filtra(r.standard_normal(n), pf(1500, .8), pb(2200, 2), volta=True) * ondas(r, n, 7, .95) ** 2, .016, .1)                   # folhas
    for t, tipo, f, g, lado in ((1.2, 1, 2300, .9, -.6), (4.1, 0, 2900, .55, .7), (6.9, 2, 2650, .4, .2), (9.8, 1, 2180, .7, .55), (13.0, 0, 2550, .5, -.75), (15.6, 2, 3000, .35, -.3), (18.3, 1, 2300, .6, -.5), (20.2, 0, 2900, .4, .75)):
        for a, x, v in pio(r, tipo, f): m.por(t + a, filtra(x, pb(3200, 2)), .060 * g * v, lado, 1.3)
    return m.sai(1.1)


def ambiente_noite():
    r = dado('amb_noite'); d = 20.0; m = Mesa(d, True, 2); n = m.n
    for lado in (-.6, .6): m.por(0, filtra(r.standard_normal(n), pf(300, .6), pb(600, 2), volta=True) * ondas(r, n, 4, .6), .060, lado)
    for f, cada, pulsos, g, lado, passo in ((2450, 20, 3, .030, -.65, .042), (2760, 16, 4, .022, .6, .036), (2130, 9, 2, .018, .15, .055)):   # tres grilos macios, cada um no seu passo
        for k in range(cada):
            if r.random() < .16: continue
            t = (k + .5) * d / cada + r.normal(0, .035); v = g * r.uniform(.7, 1.1)
            for p in range(pulsos): q = tempo(passo * .85); x = np.sin(2 * np.pi * f * r.uniform(.997, 1.003) * q) * np.sin(np.linspace(0, np.pi, len(q))) ** 2; m.por(t + p * passo, x, v * (.75 + .25 * p / pulsos), lado, .8)
    for t, f in ((5.3, 300), (5.75, 285), (14.6, 300)): m.por(t, bolha(f, f * 1.35, .14, .04, .012), .020, .4, 1.5)                          # um sapinho longe
    return m.sai(1.0)


MUSICAS = dict(musica_dia=musica_dia, musica_noite=musica_noite, musica_ataque=musica_ataque, musica_fim=musica_fim, ambiente_dia=ambiente_dia, ambiente_noite=ambiente_noite)
ALVO = dict(musica_dia=-24, musica_noite=-28, musica_ataque=-21, musica_fim=-19, ambiente_dia=-36, ambiente_noite=-38)     # LUFS integrado: a musica fica embaixo dos efeitos
PARTITURAS = dict(musica_dia=DIA, musica_noite=NOITE, musica_ataque=ATAQUE, musica_fim=FIM)
