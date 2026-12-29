"""A voz dos 16 vizinhos: silabas de massinha, risada e susto. Nao e palavra: e boca de massa abrindo e fechando.
Cada bicho e uma linha em BICHOS: tom, tamanho da garganta, brilho, ar, rouquidao, tremor, e as silabas que so ele fala."""
import numpy as np
from sintese import *

# as tres ressonancias da boca em cada vogal (garganta de tamanho 1); maiuscula e a vogal aberta
BOCA = dict(a=(790, 1260, 2550), A=(860, 1400, 2700), e=(470, 1850, 2500), E=(610, 1720, 2480), i=(330, 2150, 2850), o=(500, 900, 2400), O=(630, 1020, 2450), u=(370, 760, 2300), m=(270, 900, 2100))
# de onde a boca sai em cada consoante, quanto demora para abrir (s) e quanto de estalo tem
SAI = dict(b=((260, 760, 2200), .022, .0), p=((300, 800, 2200), .016, .5), m=((270, 900, 2100), .034, .0), n=((280, 1550, 2500), .032, .0), t=((320, 1750, 2650), .014, .7), d=((280, 1650, 2550), .020, .1),
           k=((330, 1900, 2300), .016, .8), g=((290, 1800, 2250), .024, .1), l=((360, 1250, 2550), .030, .0), r=((430, 1300, 1800), .030, .0), w=((330, 640, 2250), .045, .0), y=((310, 2150, 2850), .040, .0), f=((360, 1350, 2500), .030, .6), h=(None, .012, .0))


def silaba(b, som, dur, tom=((0, .96), (.35, 1.05), (1, .90)), forca=((0, 0), (.12, 1), (.6, .85), (1, 0)), r=None, f0=None):
    """`som`: consoante e uma ou duas vogais ('bo', 'rau'). `tom`: vezes o tom do bicho, ao longo da silaba."""
    n = quadros(dur); t = np.arange(n) / SR; r = r or dado('silaba'); g = b['garganta']; tilt = b.get('tilt', -6.5); f = (f0 or b['f0']) * curva(n, *tom)
    f = f * (1 + b.get('solto', .006) * 40 * filtra(r.standard_normal(n), pb(14, 2)))
    if 'treme' in b: f = f * (1 + b['treme'][1] * np.sin(2 * np.pi * b['treme'][0] * t + r.uniform(0, 6)))
    c = som[0] if som[0] in SAI and (som[0] != 'm' or len(som) > 1) else 'h'; vog = [v for v in som[c != 'h' or som[0] == 'h':] if v in BOCA] or ['m']
    alvo, abre, estalo = SAI[c]; pontos = [(0, BOCA[vog[0]] if alvo is None else alvo), (min(abre / dur, .5), BOCA[vog[0]])]
    if len(vog) > 1: pontos += [(.45, BOCA[vog[0]]), (.85, BOCA[vog[1]])]
    elif alvo: pontos += [(1, BOCA[vog[0]])]
    x_, y_ = zip(*pontos); F = [np.interp(np.linspace(0, 1, n), x_, [y[k] for y in y_]) * g for k in range(3)]; B = [b.get('largura', 1) * v for v in (95, 140, 260)]; G = b.get('peso', (1, .62, .20))
    p = varre(f) + r.uniform(0, 6); x = np.zeros(n)
    for k in range(1, int(4600 / f.min()) + 1):
        h = k * f; a = sum(q / (1 + ((h - Fi) / Bi) ** 2) for Fi, Bi, q in zip(F, B, G)) * k ** (tilt / 6.02) * np.clip((4600 - h) / 1400, 0, 1); x += a * np.sin(k * p + .7 * k * k % 6)
    if 'rouco' in b: x *= 1 - b['rouco'] * (.5 + .5 * np.cos(p / 2)) * (.75 + .25 * np.sign(np.sin(p / 4)))           # a garganta falha uma volta sim, outra nao
    if 'pulsa' in b: v, q = b['pulsa']; x *= 1 - q + q * (.5 + .5 * np.cos(2 * np.pi * v * t)) ** 2.2 * 1.6             # coaxado e ronrom
    if c == 'r': x *= 1 - .75 * np.exp(-((t - .030) / .007) ** 2) - (.6 * np.exp(-((t - .062) / .007) ** 2) if dur > .1 else 0)  # a lingua bate
    x /= np.abs(x).max() + 1e-9
    if b.get('ar'): x += b['ar'] * (sopro(r, F[1], 300) + .5 * sopro(r, F[2], 400))
    x *= curva(n, *forca)
    if c in 'mn': x *= np.interp(t, (0, abre * .8, abre * 1.3), (.35, .45, 1))
    if estalo: m = min(quadros(.014), n); x[:m] += estalo * b.get('estalo', .5) * pontas(sopro(r, np.full(m, F[1][0]), 700) * np.exp(-np.arange(m) / SR / .004), .0005, .004)
    bol = bolha(max(230, 1.6 * f[0]), max(330, 2.3 * f[0]), min(.05, dur * .7), .012); x[:len(bol)] += b.get('massinha', .16) * bol                     # o labio de massa descola
    return pontas(filtra(x, pb(3600, 1), pa(110)), .003, min(.022, dur * .28))


def frase(b, dur, r, *partes, eco=0.0):
    """partes: (quando, silaba, duracao, tons, forca)"""
    m = Mesa(dur)
    for q, s, d, tom, g in partes: m.por(q, silaba(b, s, d, tom if isinstance(tom, tuple) else ((0, tom * .97), (.3, tom * 1.03), (1, tom * .90)), r=r), g, eco=eco)
    return m.sai(.2)


CAI, SOBE, MORRO, RETO = ((0, 1.08), (.3, 1.02), (1, .84)), ((0, .92), (.6, 1.04), (1, 1.14)), ((0, .92), (.45, 1.10), (1, .92)), ((0, .99), (.5, 1.02), (1, .97))
sobe = lambda a, z: ((0, a), (.5, (a + z) / 2), (1, z))
def ha(s, n, t0, passo, tons, d, g=1, cai=.10): return [(t0 + k * passo, s if isinstance(s, str) else s[k % len(s)], d, tons[k], g * (1 - cai * k)) for k in range(n)]


# silabas: (som, duracao, melodia). `ri` e `susto`: duracao total e as partes.
BICHOS = dict(
    # calma, redonda, meio de boca cheia
    capivara=dict(f0=208, garganta=.92, tilt=-4.6, ar=.05, solto=.004, peso=(1, .55, .08), sil=[('bO', .13, CAI), ('mei', .14, MORRO), ('no', .12, RETO), ('ua', .14, CAI)],
                  ri=(.74, ha('mo', 4, 0, .165, (1.06, 1.12, 1.02, .90), .15)), susto=(.34, [(0, 'uo', .30, sobe(.95, 1.55), 1)])),
    # martelada: curta, seca, nasal, arranha um pouco
    tatu=dict(f0=148, garganta=.93, tilt=-4.5, rouco=.35, ar=.04, estalo=.9, peso=(1, .75, .30), sil=[('do', .085, CAI), ('ka', .08, RETO), ('gE', .085, CAI), ('ta', .09, ((0, 1.02), (1, .80)))],
              ri=(.44, ha('hE', 3, 0, .135, (1.05, 1.15, .92), .10)), susto=(.26, [(0, 'o', .07, 1.15, .8), (.095, 'pa', .15, sobe(1.6, 1.25), 1)])),
    # picadinha e aguda: to-fraco, to-fraco
    angola=dict(f0=440, garganta=1.22, tilt=-5, solto=.012, ar=.03, estalo=.8, peso=(1, .8, .15), sil=[('to', .062, RETO), ('fa', .068, SOBE), ('ko', .06, CAI), ('ti', .06, SOBE)],
                ri=(.56, [(k * .17 + a, s, .06, v * (1.0 + .05 * k), g) for k in range(3) for a, s, v, g in ((0, 'to', .92, .8), (.075, 'ka', 1.16, 1))]), susto=(.30, [(0, 'ka', .07, 1.15, .8), (.09, 'kA', .19, sobe(1.15, 1.6), 1)])),
    # focinho comprido: sopra e escorre
    tamandua=dict(f0=188, garganta=.80, tilt=-4.6, ar=.20, solto=.005, peso=(.8, 1, .10), sil=[('lo', .14, MORRO), ('wO', .14, CAI), ('mo', .13, RETO), ('fi', .13, SOBE)],
                  ri=(.78, ha('ho', 4, 0, .18, (1.0, 1.10, 1.04, .92), .15)), susto=(.42, [(0, 'uo', .38, ((0, .9), (.35, 1.5), (1, 1.15)), 1)])),
    # vendedor: rapido e sempre subindo no fim
    quati=dict(f0=305, garganta=1.10, tilt=-5.5, ar=.03, solto=.009, estalo=.7, sil=[('ke', .075, SOBE), ('ta', .075, MORRO), ('ni', .08, SOBE), ('po', .07, SOBE)],
               ri=(.50, ha(('ki', 'ke'), 4, 0, .115, (1.05, 1.18, 1.26, 1.12), .085)), susto=(.28, [(0, 'E', .08, 1.0, .8), (.10, 'pa', .15, sobe(1.55, 1.25), 1)])),
    # opera: abre a boca toda, faz curva grande e enrola o erre
    arara=dict(f0=385, garganta=1.12, tilt=-4.2, treme=(7.5, .018), peso=(1, .7, .22), largura=1.15, sil=[('rA', .125, ((0, .92), (.4, 1.18), (1, .86))), ('re', .11, SOBE), ('Ai', .13, ((0, 1.2), (1, .84))), ('lu', .10, MORRO)],
               ri=(.72, ha('hA', 5, 0, .125, (1.34, 1.24, 1.13, 1.02, .90), .115)), susto=(.44, [(0, 'Ai', .40, ((0, 1.0), (.25, 1.55), (.6, 1.50), (1, 1.15)), 1)])),
    # bico de madeira antes de cada silaba
    tucano=dict(f0=250, garganta=1.0, tilt=-6.5, solto=.008, bico=.55, peso=(1, .8, .12), sil=[('kO', .10, CAI), ('kro', .11, MORRO), ('u', .10, RETO), ('ke', .095, SOBE)],
                ri=(.62, ha('kO', 4, 0, .145, (1.12, 1.04, 1.12, .94), .11)), susto=(.34, [(0, 'k', .05, 1.0, .5), (.10, 'Oo', .22, sobe(1.0, 1.45), 1)])),
    # coaxado: papo cheio que pulsa
    sapo=dict(f0=132, garganta=.98, tilt=-3.6, pulsa=(41, .85), ar=.02, massinha=.34, peso=(1, .85, .12), sil=[('wO', .13, SOBE), ('bo', .12, CAI), ('rE', .12, SOBE), ('wa', .13, MORRO)],
              ri=(.66, ha('wa', 4, 0, .15, (1.0, 1.12, 1.24, 1.06), .125)), susto=(.36, [(0, 're', .11, 1.05, .9), (.13, 'bi', .19, sobe(1.25, 1.9), 1)])),
    # arrastada, quase bocejo
    preguica=dict(f0=228, garganta=.94, tilt=-8, ar=.10, solto=.003, massinha=.08, sil=[('aa', .14, ((0, 1.10), (1, .80))), ('mo', .14, ((0, 1.02), (1, .86))), ('neu', .14, ((0, 1.08), (1, .84))), ('uu', .14, RETO)],
                  ri=(1.06, [(0, 'ha', .22, ((0, 1.02), (1, .88)), .9), (.36, 'ha', .22, ((0, 1.08), (1, .90)), 1), (.76, 'ha', .28, ((0, .98), (1, .76)), .7)]), susto=(.62, [(0, 'm', .16, .9, .5), (.20, 'Oo', .40, ((0, .9), (.6, 1.25), (1, 1.12)), 1)])),
    # ronrom por baixo, silaba firme
    onca=dict(f0=170, garganta=.92, tilt=-4.8, pulsa=(25, .42), rouco=.18, ar=.03, peso=(1, .75, .22), sil=[('ga', .10, CAI), ('rau', .115, CAI), ('ne', .10, RETO), ('ya', .10, CAI)],
              ri=(.60, ha('rA', 4, 0, .14, (1.0, 1.08, 1.0, .88), .12)), susto=(.36, [(0, 'miA', .32, ((0, 1.7), (.3, 2.5), (1, 1.8)), 1)])),
    # vozinho: treme e chia
    jabuti=dict(f0=140, garganta=1.08, tilt=-3.6, treme=(8.5, .055), rouco=.30, ar=.08, solto=.010, peso=(1, .65, .28), sil=[('hE', .12, RETO), ('bei', .13, CAI), ('o', .12, CAI), ('ne', .11, SOBE)],
                ri=(.70, ha('hE', 5, 0, .125, (1.12, 1.18, 1.12, 1.02, .90), .10)), susto=(.46, [(0, 'o', .09, 1.05, .7), (.12, 'o', .09, 1.15, .8), (.24, 'oi', .20, sobe(1.2, 1.5), 1)])),
    # longe, rouco e baixo
    lobo=dict(f0=112, garganta=.80, tilt=-4.8, rouco=.55, ar=.12, solto=.006, massinha=.08, peso=(1, .8, .20), sil=[('ro', .13, CAI), ('uo', .12, RETO), ('au', .14, CAI), ('gO', .12, CAI)],
              ri=(.62, ha('ho', 3, 0, .19, (1.04, 1.12, .92), .15)), susto=(.58, [(0, 'auu', .54, ((0, 1.2), (.3, 2.1), (.7, 2.0), (1, 1.5)), 1)])),
)


# Os da 0.4. As tres familias falam como gente da vila: nenhuma cacareja, muge ou bale.
BICHOS.update(
    # assobia no meio da frase; fala cheia, de peito aberto
    joao=dict(f0=262, garganta=.98, tilt=-4.4, ar=.06, solto=.007, estalo=.8, assobia=.55, peso=(1, .9, .22), sil=[('bA', .10, CAI), ('ro', .10, MORRO), ('fiu', .125, SOBE), ('to', .09, CAI)],
              ri=(.70, ha('ha', 3, 0, .15, (1.06, 1.14, 1.0), .12) + [(.47, 'fiu', .19, sobe(1.0, 1.35), .9)]), susto=(.36, [(0, 'o', .08, 1.0, .7), (.11, 'fiu', .22, sobe(1.1, 1.7), 1)])),
    # maezona: rapida, redonda, sempre a um passo do susto
    galinha=dict(f0=352, garganta=.95, tilt=-6.2, ar=.12, solto=.013, massinha=.22, peso=(1, .7, .10), sil=[('bO', .085, MORRO), ('ma', .09, SOBE), ('de', .08, CAI), ('nei', .10, SOBE)],
                 ri=(.70, ha(('hi', 'ha'), 5, 0, .125, (1.10, 1.22, 1.16, 1.08, .94), .09)), susto=(.50, [(0, 'A', .16, sobe(1.2, 1.75), 1), (.20, 'i', .08, 1.35, .6), (.31, 'hO', .16, sobe(1.05, .85), .7)])),
    # mansa e firme: poucas silabas, compridas e graves, de boca quase fechada
    vaca=dict(f0=157, garganta=.86, tilt=-5.2, ar=.03, solto=.003, massinha=.10, peso=(1, .42, .05), sil=[('mo', .14, MORRO), ('nau', .14, CAI), ('be', .13, RETO), ('lo', .14, CAI)],
              ri=(.90, [(0, 'mo', .20, ((0, .96), (.5, 1.08), (1, .98)), .8), (.30, 'ho', .20, ((0, 1.06), (1, .94)), 1), (.58, 'ho', .24, ((0, .98), (1, .80)), .75)]), susto=(.56, [(0, 'm', .16, 1.0, .5), (.24, 'o', .26, ((0, 1.0), (.5, 1.28), (1, 1.10)), 1)])),
    # baixinha, com mais ar que voz, e um tremor de frio
    ovelha=dict(f0=296, garganta=1.14, tilt=-7.2, ar=.26, treme=(7.2, .030), solto=.006, massinha=.09, estalo=.3, peso=(1, .75, .16), sil=[('mi', .11, SOBE), ('fe', .12, CAI), ('lo', .12, MORRO), ('ni', .11, RETO)],
                ri=(.60, ha('hi', 4, 0, .13, (1.04, 1.12, 1.06, .96), .095)), susto=(.40, [(0, 'hi', .09, 1.15, .7), (.13, 'ui', .22, sobe(1.25, 1.55), 1)])),
)


def _sopra(b, x, r, onde=0.0):
    """O fiu do Mestre Joao: um assobio curto por cima da silaba, duas oitavas e pouco acima dela."""
    d = min(.17, len(x) / SR - onde - .01); f = 4.5 * b['f0']; a = assobio(f * 1.12, d - .06, f * .86, r)[:quadros(d)]; m = Mesa(len(x) / SR); m.por(0, x, 1); m.por(onde, pontas(a, .006, .03), b['assobia']); return m.sai()


def _bico(b, x, r, onde=0.0):
    """O bico do tucano bate antes da voz."""
    k = madeira(1180, r); m = Mesa(len(x) / SR); m.por(0, x, 1); m.por(onde, k[:quadros(.05)] * np.linspace(1, 0, quadros(.05)), b['bico']); return m.sai()


def _fiu(b, x, r, partes):
    for q, s, *_ in partes:
        if 'assobia' in b and s == 'fiu': x = _sopra(b, x, r, q)
    return x


def fala(quem, k):
    b = BICHOS[quem]; r = dado(f'{quem}{k}'); s, d, tom = b['sil'][k - 1]; x = silaba(b, s, d, tom, r=r)
    if 'assobia' in b and s == 'fiu': x = _sopra(b, x, r)
    return _bico(b, x, r) if 'bico' in b else x


def ri(quem):
    b = BICHOS[quem]; r = dado(quem + 'ri'); d, p = b['ri']; x = frase(b, d, r, *p)
    if 'bico' in b:
        for q, *_ in p: x = _bico(b, x, r, q)
    return _fiu(b, x, r, p)


def susto(quem):
    b = BICHOS[quem]; r = dado(quem + 'susto'); d, p = b['susto']; x = _fiu(b, frase(b, d, r, *p), r, p); return _bico(b, x, r) if 'bico' in b else x


VOZES = {**{f'voz_{q}_{k}': (lambda q=q, k=k: fala(q, k)) for q in BICHOS for k in (1, 2, 3, 4)}, **{f'voz_{q}_ri': (lambda q=q: ri(q)) for q in BICHOS}, **{f'voz_{q}_susto': (lambda q=q: susto(q)) for q in BICHOS}}
# A silaba e baixa porque vem uma atras da outra: junta, a conversa fica uns 5 dB acima da musica. O acerto fino de cada bicho esta em FALAS, no som.gd.
ALVO = {n: -24 if n[-1].isdigit() else -20 for n in VOZES}
