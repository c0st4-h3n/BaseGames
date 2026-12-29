"""Personagem com esqueleto, em pecas que se trocam: corpo nu de massa, rostos, marcas, cabelos (cabelos.py) e o que vai na mao.
As roupas saem em outro arquivo (roupas.py), no mesmo esqueleto. O boneco articulado e o IK do braco vem de animacao.py.

Lacos: `parado`, `andar`, `conversar`, `trabalhar`, `comer`, `dancar`, `sentar`. O resto toca uma vez. Nas acoes o contato e sempre
na pose 2 e o essencial do gesto cabe nas poses 0 a 3, porque quem esta andando corta a acao a partir da pose 4.
"""
import os, sys
import numpy as np
from massa import *
import glb
from inimigos import mrot, mtr, em

FPS = 12; G = GLeve
D_ = An.D; L, T_, CC, H, a_ = D_['L'], D_['T'], D_['C'], D_['H'], D_['a']
OSSOS = [('raiz', None), ('corpo', 'raiz'), ('tronco', 'corpo'), ('cabeca', 'tronco'), ('chapeu', 'cabeca')] + \
        [(n + '_' + s, 'corpo') for s in 'ED' for n in ('braco', 'antebraco', 'perna', 'pe')] + [('mao_E', 'corpo')]
IND = {n: i for i, (n, _) in enumerate(OSSOS)}


SOLTA = mrot(0, 0, 62) @ mrot(-12)       # como a mao E fica parada: regador e saquinho sao modelados pendurados e voltam por aqui
ALVO = .7                                # metros na frente: onde a enxada bate e a mao planta


# ------------------------------------------------------------------ poses
def entre(p, q, comp):
    d = q - p; e = d.length / comp; w = 1 / math.sqrt(max(.5, e))
    return np.array(Matrix.LocRotScale(p, V((0, 0, 1)).rotation_difference(d), V((w, w, e))))


def pose(quadril=0, sx=0, pulo=0, sz=1., incl=0, giro=0, tomba=0, cab=(0, 0, 0), chapeu=0, mao_e=(.6, .12, .5), mao_d=(-.47, .1, .44), alfa=102, guin=62, pes=((0, 0, 0), (0, 0, 0)), ferr=None, rola=0, elastico=False):
    """Matriz local de cada osso. Mao = (lado, frente, altura); pe = (frente, altura, bico): bico > 0 aponta para baixo.
    `ferr` = (tombo para a frente, tombo de lado, giro) da ferramenta pendurada na mao E, no lugar de alfa e guin.
    `rola` gira a ferramenta em volta do proprio cabo: e o que deixa o golpe na diagonal.
    `elastico`: braco esticado demais puxa so a parte de cima, para a mao nao virar ovo nem o cotovelo furar a manga."""
    k = 1 / math.sqrt(sz); M = {'raiz': np.eye(4), 'corpo': mtr(0, 0, pulo) @ np.diag([k, k, sz, 1])}
    hip = V((sx, 0, L + quadril)); M['tronco'] = mtr(*hip) @ mrot(incl, tomba, giro); Mt = Matrix(M['tronco'].tolist())
    M['cabeca'] = mtr(0, 0, T_) @ mrot(*cab); M['chapeu'] = mtr(0, 0, chapeu)
    for s, l, mao, pe in ((1, 'E', mao_e, pes[0]), (-1, 'D', mao_d, pes[1])):
        o = Mt @ V((s * CC * .84, 0, T_ * .84)); m = V((mao[0], -mao[1], mao[2])); c = An.braco(o, m, .26, .27, V((s * .7, .45, -.6)))
        if elastico and (m - o).length > .51: c = m - (m - o).normalized() * .27
        M['braco_' + l], M['antebraco_' + l] = entre(o, c, .26), entre(c, m, .27)
        if s > 0: M['mao_E'] = np.array(Matrix.Translation(m) @ Euler((0, 0, R(guin))).to_matrix().to_4x4() @ Euler((R(90 - alfa), 0, 0)).to_matrix().to_4x4() @ Matrix.Rotation(R(rola), 4, 'Z')) if ferr is None else mtr(*m) @ mrot(0, 0, ferr[2]) @ mrot(ferr[0], ferr[1]) @ SOLTA
        F = mtr(s * .16, -pe[0], pe[1]) @ mrot(0, 0, s * 10) @ em((0, -.20 if pe[2] > 0 else .10, 0), mrot(pe[2])); M['pe_' + l] = F
        t = F @ np.array([0, 0, a_ * 1.7, 1]); M['perna_' + l] = entre(Mt @ V((s * .14, 0, .02)), V(t[:3]), .24)
    return M


def parado():
    """2 s: respira fundo uma vez e olha para um lado e para o outro. Cabeca vai em poucas poses fortes, com pausa."""
    vira = An.canal((0, 0.), (3, 0.), (4, -5.), (6, 24.), (11, 26.), (12, 30.), (15, -20.), (20, -22.), (21, -24.), (23, -3.), (24, 0.))
    baixa = An.canal((0, 0.), (4, 5.), (6, 0.), (12, 1.), (13, 7.), (15, 0.), (21, 1.), (22, 5.), (24, 0.)); out = []
    for f in range(24):
        r = .5 - .5 * math.cos(2 * math.pi * f / 24); v = vira(f)      # r: ar no peito
        out.append(pose(quadril=-.012 + .012 * r, sx=.010 * math.sin(2 * math.pi * f / 24), sz=.985 + .035 * r, incl=1.5 - 3 * r, giro=v * .16, tomba=1.2 * math.sin(2 * math.pi * f / 24),
                        cab=(baixa(f) - 2 * r, v * -.10, v), chapeu=.006 if f in (6, 15) else 0, mao_e=(.60 + .012 * r, .12, .50 + .022 * r), mao_d=(-.47 - .016 * r, .10, .44 + .026 * r), alfa=102 - 2 * r))
    return out


def andar():
    """8 poses, dois passos: contato, afunda, passa, sobe. A perna E comeca na frente."""
    frente = [.28, .14, -.01, -.15, -.27, -.19, .03, .25]; alto = [.0, 0, 0, 0, .0, .10, .15, .09]; bico = [-24, 0, 0, 8, 34, 40, 6, -18]
    quadril = [-.02, -.065, .0, .045]; est = [1.0, .945, 1.0, 1.04]; out = []
    for i in range(8):
        k, s = i % 4, 1 if i < 4 else -1; c = math.cos(2 * math.pi * i / 8); c2 = math.cos(2 * math.pi * (i - .6) / 8)     # braco atrasa um pouco
        pe = lambda j: (frente[j], alto[j], bico[j])
        out.append(pose(quadril=quadril[k], sx=s * (.012, .038, .040, .020)[k], sz=est[k], incl=(6, 9, 5, 3)[k], giro=9 * c, tomba=s * (1, 4, 3, 1)[k],
                        cab=((-3, 3, -1, -5)[k], -s * (1, 3, 2, 0)[k], -8 * c), chapeu=(0, -.004, .004, .022)[k],
                        mao_e=(.63, .13 - .17 * c2, .52 + .05 * abs(c2) + (0, -.03, 0, .025)[k]), mao_d=(-.49 + .04 * abs(c2), .04 + .34 * c2, .47 + .11 * abs(c2) + (0, -.03, 0, .025)[k]), alfa=102 + 9 * c2, guin=62,
                        pes=(pe(i), pe((i + 4) % 8))))
    return out


def acao(**k): return pose(elastico=True, **k)


def cavar():
    """Arma, estica la em cima, BATE (pose 2), segura, solta, volta."""
    dois = (-.015, .25, .80)      # a outra mao pega no cabo na hora da batida
    return [acao(quadril=-.07, sx=.02, sz=.90, incl=-7, giro=16, cab=(4, 0, -8), mao_e=(.66, -.10, .80), mao_d=(-.42, .36, .66), alfa=128, guin=34),
            acao(quadril=.05, sx=.03, pulo=.10, sz=1.13, incl=-17, giro=24, tomba=-3, cab=(2, 0, -16), chapeu=.02, mao_e=(.60, -.16, 1.24), mao_d=(-.40, .46, .98), alfa=150, guin=16, pes=((-.05, 0, 18), (.06, 0, 6))),
            acao(quadril=-.13, sx=-.01, sz=.84, incl=33, giro=-20, cab=(-12, 0, 12), chapeu=.0, mao_e=(.205, .385, .655), mao_d=dois, alfa=-38, guin=-34, pes=((.10, 0, 0), (-.12, 0, 0))),
            acao(quadril=-.10, sx=-.01, sz=.90, incl=30, giro=-18, cab=(-8, 0, 10), chapeu=.028, mao_e=(.205, .38, .665), mao_d=(-.015, .245, .81), alfa=-36, guin=-34, pes=((.10, 0, 0), (-.12, 0, 0))),
            acao(quadril=-.03, sz=1.0, incl=12, giro=-4, cab=(2, 0, 4), chapeu=.02, mao_e=(.46, .36, .66), mao_d=(-.40, .22, .60), alfa=40, guin=10),
            acao(quadril=.0, sz=1.03, incl=2, giro=2, cab=(2, 0, 0), mao_e=(.60, .16, .54), mao_d=(-.47, .12, .47), alfa=92, guin=52)]


def cortar():
    """Machado e picareta: sobe ja armado, PARA la em cima com a outra mao apontando o alvo, BATE seco com as duas (pose 2), a lamina fica
    presa enquanto o corpo leva o tranco e puxa (3 e 4), e volta. Cai na diagonal, a um palmo e meio do chao: serve ao tronco em pe, ao caido e a pedra."""
    pes = ((.14, 0, 0), (-.14, 0, 0)); fio = V((0, -.29, .430))      # o fio do machado e a ponta da picareta ficam quase no mesmo lugar do osso
    def presa(sz, alfa, guin, **k):      # acha as maos que deixam o fio no alvo, por mais que o corpo amasse
        g = Euler((0, 0, R(guin))).to_matrix() @ Euler((R(90 - alfa), 0, 0)).to_matrix(); m = V((0, -ALVO * math.sqrt(sz), .345 / sz)) - g @ (Matrix.Rotation(R(-24), 3, 'Z') @ fio); d = m + g @ V((0, 0, -.17))
        return acao(sz=sz, alfa=alfa, guin=guin, rola=-24, pes=pes, mao_e=(m.x, -m.y, m.z), mao_d=(d.x, -d.y, d.z), **k)
    return [acao(quadril=-.02, sx=.03, sz=1.0, incl=-10, giro=24, tomba=-3, cab=(4, 0, -18), mao_e=(.56, -.06, 1.24), mao_d=(-.30, .44, .74), alfa=136, guin=30, rola=50, pes=pes),
            acao(quadril=.04, sx=.045, sz=1.12, incl=-17, giro=32, tomba=-5, cab=(3, 0, -24), chapeu=.015, mao_e=(.55, -.14, 1.28), mao_d=(-.24, .54, .90), alfa=150, guin=26, rola=50, pes=((.14, 0, 0), (-.12, 0, 10))),
            presa(.82, 2, -22, quadril=-.14, sx=-.02, incl=30, giro=-24, tomba=3, cab=(-14, 0, 16)),
            presa(.95, 0, -22, quadril=-.09, sx=-.01, incl=20, giro=-20, cab=(6, 0, 12), chapeu=.028),
            presa(.90, 4, -20, quadril=-.12, sx=.02, incl=6, giro=-14, cab=(8, 0, 8), chapeu=.008),
            acao(quadril=-.02, sz=1.05, incl=0, giro=8, cab=(2, 0, -4), chapeu=.012, mao_e=(.48, .28, .82), mao_d=(-.30, .32, .60), alfa=66, guin=24, rola=10, pes=((.08, 0, 0), (-.08, 0, 0))),
            acao(quadril=-.01, sz=.98, incl=1, giro=2, cab=(2, 0, 0), mao_e=(.60, .16, .54), mao_d=(-.47, .12, .47), alfa=94, guin=52)]


def plantar():
    """Agacha e aperta a semente no chao com a mao livre (pose 2); a outra segura o saquinho."""
    return [acao(quadril=-.06, sz=.95, incl=14, giro=10, cab=(6, 0, -4), mao_e=(.58, .10, .56), mao_d=(-.34, .30, .62), ferr=(0, 0, 0)),
            acao(quadril=-.12, sz=.88, incl=28, giro=22, cab=(2, 0, -8), mao_e=(.60, .10, .56), mao_d=(-.14, .60, .46), ferr=(-6, 0, 0), pes=((.12, 0, 0), (-.08, 0, 10))),
            acao(quadril=-.17, sz=.80, incl=38, giro=26, cab=(-6, 0, -10), mao_e=(.60, .02, .50), mao_d=(.0, ALVO, .15), ferr=(-14, 0, 0), pes=((.16, 0, 0), (-.10, 0, 16))),
            acao(quadril=-.16, sz=.83, incl=36, giro=25, cab=(-2, 0, -12), chapeu=.025, mao_e=(.60, .03, .53), mao_d=(.0, ALVO, .17), ferr=(-8, 0, 0), pes=((.16, 0, 0), (-.10, 0, 16))),
            acao(quadril=-.04, sz=1.0, incl=10, giro=8, cab=(2, 0, -2), mao_e=(.60, .10, .52), mao_d=(-.38, .30, .56), ferr=(0, 0, 0))]


def regar():
    """Levanta, arqueia para tras e despeja: a agua sai da pose 2 a 4, com o bico na frente do queixo.
    O corpo vai para tras para o chapeu nao tapar o regador na camera do jogo."""
    joga = lambda dz, tombo, c: acao(quadril=-.03, sx=-.02, sz=.97, incl=-15, giro=-20, tomba=-5, cab=(8, -5, 14 + c), mao_e=(.32, .44, 1.285 + dz), mao_d=(-.46, .26, .60 + dz * .5), ferr=(tombo, 0, -62), pes=((.08, 0, 0), (-.08, 0, 0)))
    return [acao(quadril=-.06, sz=.93, incl=-2, giro=16, cab=(6, 0, -8), mao_e=(.62, .02, .72), mao_d=(-.45, .22, .55), ferr=(-18, 0, 6)),
            acao(quadril=.03, sz=1.07, incl=-14, giro=-6, tomba=-3, cab=(2, -3, 4), chapeu=.015, mao_e=(.42, .34, 1.20), mao_d=(-.42, .32, .66), ferr=(2, 0, -40), pes=((.06, 0, 0), (-.06, 0, 0))),
            joga(0, 47, 0), joga(.03, 56, -4), joga(-.01, 49, 2),
            acao(quadril=-.01, sz=1.0, incl=-3, giro=-4, cab=(3, 0, 2), mao_e=(.58, .18, .70), mao_d=(-.46, .14, .48), ferr=(4, 0, -12))]


def colher():
    """Agarra, faz forca, ARRANCA (pose 2) e mostra la em cima (poses 4 e 5)."""
    alto = lambda z, sz, c: acao(quadril=.02, pulo=c, sz=sz, incl=-7, cab=(-15, 0, 0), chapeu=c * .6, mao_e=(.40, .27, z), mao_d=(-.40, .27, z), ferr=(0, 0, 0), pes=((0, 0, c * 400), (0, 0, c * 400)))
    return [acao(quadril=-.12, sz=.88, incl=26, cab=(-2, 0, 0), mao_e=(.26, .58, .40), mao_d=(-.26, .58, .40), ferr=(0, 0, 0)),
            acao(quadril=-.17, sz=.80, incl=34, cab=(6, 0, 0), mao_e=(.17, .64, .24), mao_d=(-.17, .64, .24), ferr=(0, 0, 0), pes=((.06, 0, 0), (.06, 0, 0))),
            acao(quadril=.0, sz=1.10, incl=-10, cab=(4, 0, 0), chapeu=.02, mao_e=(.21, .52, .72), mao_d=(-.21, .52, .72), ferr=(0, 0, 0), pes=((.08, 0, -16), (.08, 0, -16))),
            acao(quadril=.03, pulo=.05, sz=1.08, incl=-10, cab=(-6, 0, 0), chapeu=.028, mao_e=(.42, .44, 1.28), mao_d=(-.42, .44, 1.28), ferr=(0, 0, 0)),
            alto(1.70, 1.07, .04), alto(1.66, 1.0, .0)]


def comemorar():
    """Dois pulinhos com os bracos para cima; cai amassando e volta. O chapeu sobe no maximo 3 cm: embaixo dele o cabelo e cortado."""
    def p(sz, pulo=0., q=0., z=1.12, lado=.64, cab=(0, 0, 0), ch=0., bico=0): return acao(quadril=q, pulo=pulo, sz=sz, incl=-3, cab=cab, chapeu=ch, mao_e=(lado, .08, z), mao_d=(-lado, .08, z + .02), alfa=94, guin=40, pes=((.0, 0, bico), (.0, 0, bico)))
    return [p(.86, q=-.09, z=.62, lado=.56, cab=(8, 0, 0)), p(1.12, .10, .02, 1.30, .72, (-6, 4, 4), .02, 26), p(1.05, .24, .02, 1.46, .70, (-10, 9, 10), .02, 22), p(1.0, .16, .02, 1.42, .74, (-9, 4, 14), .03, 14),
            p(.85, 0, -.09, 1.20, .76, (4, 0, 14), .02), p(1.10, .08, .02, 1.34, .72, (-6, -5, 6), .01, 26), p(1.04, .18, .02, 1.46, .70, (-9, -9, 0), .02, 20), p(.88, 0, -.07, 1.20, .74, (3, -3, 0), .03),
            p(1.02, 0, 0, .90, .66, (0, 0, 0), .01), p(1.0, 0, 0, .60, .58)]


def livre(e=(.47, .10, .44), d=(-.47, .10, .44), **k):
    """Gesto de maos livres: o que estiver na mao E fica pendurado, na vertical."""
    return acao(mao_e=e, mao_d=d, **{'ferr': (0, 0, 0), **k})


def acenar():
    """Encolhe, joga o braco livre la em cima (pose 2) e balanca a mao."""
    p = lambda lado, z, **k: livre(d=(-lado, .16, z), **k)
    return [p(.38, .36, quadril=-.08, sz=.90, tomba=4, cab=(9, 0, -6)), p(.52, 1.28, quadril=.03, sz=1.11, tomba=-4, cab=(-6, 0, 4), chapeu=.02, pes=((0, 0, 10), (0, 0, 10))),
            p(.78, 1.42, quadril=.01, sz=1.04, tomba=-7, cab=(-6, -6, 10)), p(.46, 1.54, sz=1.05, tomba=-2, cab=(-6, -2, 6), chapeu=.01), p(.82, 1.38, sz=1.0, tomba=-7, cab=(-5, -7, 10)), p(.46, 1.54, sz=1.04, tomba=-2, cab=(-6, -2, 6), chapeu=.01),
            p(.80, 1.38, sz=1.0, tomba=-6, cab=(-5, -6, 9)), p(.58, 1.40, sz=1.02, tomba=-3, cab=(-4, -3, 6)), p(.52, .80, quadril=-.05, sz=.93, tomba=1, cab=(5, 0, 2)), p(.47, .50, sz=1.02)]


def conversar():
    """Laco: conta um caso. Abre uma mao, abre as duas e balanca a cabeca, com uma encolhida antes de cada gesto."""
    p = lambda e, d, **k: livre(e, d, **k)
    return [p((.46, .16, .50), (-.38, .30, .60), cab=(2, 0, 5)), p((.45, .16, .48), (-.32, .30, .54), quadril=-.03, sz=.95, cab=(8, 0, 4)),
            p((.47, .16, .54), (-.58, .40, .90), quadril=.01, sz=1.05, tomba=-3, giro=-6, cab=(-6, 5, 12), chapeu=.012), p((.47, .16, .52), (-.60, .39, .86), sz=1.02, tomba=-3, giro=-6, cab=(-4, 6, 13)), p((.47, .16, .52), (-.58, .38, .84), tomba=-2, giro=-5, cab=(-3, 5, 11)),
            p((.38, .28, .54), (-.40, .32, .58), quadril=-.03, sz=.95, cab=(8, 0, 0)), p((.54, .38, .88), (-.54, .38, .88), quadril=.01, sz=1.05, tomba=2, giro=3, cab=(-7, -6, -8), chapeu=.012), p((.57, .36, .84), (-.57, .36, .84), sz=1.02, tomba=2, giro=3, cab=(-5, -8, -9)), p((.55, .36, .82), (-.55, .36, .82), tomba=1, giro=2, cab=(-4, -7, -8)),
            p((.46, .22, .56), (-.42, .28, .58), quadril=-.03, sz=.95, cab=(9, 0, -4)), p((.46, .18, .54), (-.40, .30, .62), sz=1.02, cab=(-3, 0, 0)), p((.46, .17, .51), (-.38, .30, .60), sz=.99, cab=(7, 0, 3))]


def presente():
    """Leva um susto bom, pega (pose 2), abraca forte e balanca de um lado para o outro."""
    ab = lambda t, sz, c=0, y=0.: livre((.13, .37, .86 + y), (-.07, .45, .64 + y), quadril=-.05, sz=sz, tomba=t, cab=(12, -t * 1.5, t * 1.4), chapeu=c)
    return [livre((.54, .26, .86), (-.54, .26, .86), quadril=.02, sz=1.09, incl=-9, cab=(-8, 0, 0), chapeu=.02, pes=((0, 0, 12), (0, 0, 12))), livre((.26, .54, .78), (-.26, .56, .70), quadril=-.06, sz=.93, incl=8, cab=(2, 0, 0)),
            livre((.11, .62, .84), (-.13, .62, .62), quadril=-.05, sz=.95, incl=15, cab=(-6, 0, 0), pes=((.08, 0, 0), (-.05, 0, 0))), livre((.13, .46, .96), (-.12, .48, .74), quadril=.02, sz=1.08, incl=-6, cab=(4, 0, 0), chapeu=.015),
            ab(6, .88), ab(-6, .92, .01), ab(6, .90, .01), ab(-3, .94), livre((.14, .48, .88), (-.13, .50, .64), sz=1.04, incl=-2, cab=(14, 0, 0)), livre((.16, .44, .80), (-.14, .46, .58), sz=1.0, cab=(6, 0, 0))]


def entregar():
    """Junta ao peito, estica e ENTREGA (pose 2) com uma mesura; na pose 5 as maos ja soltaram."""
    da = lambda i, sz, c, ch=0.: livre((.11, .74, .84), (-.11, .68, .58), quadril=-.06, sz=sz, incl=i, cab=(c, 0, 0), chapeu=ch, pes=((.12, 0, 0), (-.08, 0, 8)))
    return [livre((.13, .38, .82), (-.10, .43, .58), quadril=-.06, sz=.92, incl=-3, cab=(8, 0, 0)), livre((.14, .36, 1.00), (-.12, .42, .76), quadril=.02, sz=1.09, incl=-11, cab=(0, 0, 0), chapeu=.015),
            da(21, .94, -14), da(19, .97, -12, .02), da(18, .96, -4), livre((.38, .56, .74), (-.38, .56, .74), sz=1.05, incl=6, cab=(-6, 0, 0), chapeu=.01), livre((.46, .26, .54), (-.46, .26, .54), quadril=-.04, sz=.94, incl=2, cab=(6, 0, 0)), livre(sz=1.02)]


def trabalhar():
    """Laco com o martelo: arma, estica, BATE (poses 2 e 6), segura e volta. A outra mao firma a peca."""
    bate = lambda sz, al, ch=0.: acao(quadril=-.08, sz=sz, incl=19, giro=-12, cab=(2, 0, 8), chapeu=ch, mao_e=(.19, .47, .66), mao_d=(-.24, .50, .50), alfa=al, guin=-12, pes=((.10, 0, 0), (-.08, 0, 0)))
    alto = lambda z, sz, al, i, ch: acao(quadril=.03, sz=sz, incl=i, giro=16, cab=(6, 0, -10), chapeu=ch, mao_e=(.48, .06, z), mao_d=(-.34, .42, .58), alfa=al, guin=14, pes=((.10, 0, 0), (-.08, 0, 6)))
    return [acao(quadril=-.05, sz=.93, incl=3, giro=8, cab=(5, 0, -4), mao_e=(.50, .18, .84), mao_d=(-.32, .42, .54), alfa=112, guin=26, pes=((.10, 0, 0), (-.08, 0, 0))), alto(1.36, 1.12, 138, -11, .02), bate(.86, -4), bate(.92, 4, .02),
            acao(quadril=-.03, sz=1.0, incl=8, giro=0, cab=(3, 0, 0), mao_e=(.36, .38, .92), mao_d=(-.28, .47, .53), alfa=52, guin=4, pes=((.10, 0, 0), (-.08, 0, 0))), alto(1.20, 1.07, 122, -6, .015), bate(.88, -4), bate(.95, 14, .015)]


def comer():
    """Laco: leva a comida da mao E a boca, MORDE (pose 2) e mastiga amassando e esticando."""
    m = lambda e, sz, cab, q=0.: livre(e, (-.30, .30, .56), quadril=q, sz=sz, cab=cab)
    return [m((.26, .46, .78), 1.0, (4, 0, 4)), m((.17, .54, .90), 1.06, (-9, 0, 6), .01), m((.10, .50, 1.01), .93, (9, 0, 8), -.04), m((.24, .50, .84), 1.04, (-5, -3, 4)),
            m((.32, .42, .68), .94, (6, 5, 0), -.03), m((.33, .42, .70), 1.04, (0, -5, -2)), m((.32, .42, .68), .95, (5, 4, 0), -.02), m((.30, .44, .72), 1.02, (0, 0, 2))]


def dancar():
    """Laco de quatro tempos: dois passos com um braco no alto, dois com os dois. O pe de fora sai do chao."""
    out = []
    for i in range(16):
        k, l, dois = i % 4, 1 if i // 4 % 2 == 0 else -1, i >= 8; alto = (.95, 1.40, 1.50, 1.28)[k]; ergue = ((.0, 0, 0), (.06, .11, 16), (.08, .13, 10), (.02, .03, 0))[k]; chao = (0, 0, (0, 14, 6, 0)[k])
        cima, baixo = (.62 - .10 * (k == 2), .14, alto), (.40, .26, (.52, .66, .62, .56)[k]); outro = (.56, .14, alto - .12) if dois else baixo
        e, d = (cima, outro) if l > 0 else (outro, cima)
        out.append(livre(e, (-d[0], d[1], d[2]), quadril=(-.08, .03, .02, -.02)[k], pulo=(0, .05, .03, 0)[k], sx=l * (.01, .06, .07, .04)[k], sz=(.88, 1.10, 1.03, .97)[k], tomba=l * (-3, 8, 9, 4)[k], giro=l * (-4, 14, 18, 8)[k],
                         cab=((7, -6, -4, 2)[k], l * (3, -9, -10, -4)[k], l * (0, 8, 12, 5)[k]), chapeu=(0, .025, .012, 0)[k], pes=(chao, ergue) if l > 0 else (ergue, chao)))
    return out


def sentar():
    """Laco: sentado no chao (ou no banco), maos nos joelhos, balancando a ponta dos pes."""
    vira = An.canal((0, 0.), (2, 0.), (3, 20.), (5, 22.), (6, -4.), (7, -20.), (9, -21.), (11, 0.)); out = []
    for f in range(12):
        r = .5 - .5 * math.cos(2 * math.pi * f / 12); v = vira(f); b = 9 * math.sin(2 * math.pi * f / 6)
        out.append(livre((.27, .38, .31 + .01 * r), (-.27, .38, .31 + .01 * r), quadril=-.225 + .008 * r, sz=.97 + .035 * r, incl=-3 - 2 * r, giro=v * .12, cab=(3 - 3 * r, v * -.1, v), pes=((.50, .02, -58 + b), (.50, .02, -58 - b))))
    return out


def assustar():
    """Encolhe, pula de bracos para cima e cai com as maos no rosto, tremendo."""
    s = lambda g, sz, y=.98: livre((.27, .47, y), (-.27, .47, y), quadril=-.06, sz=sz, incl=-2, giro=g, tomba=-g, cab=(5, g, -g * 2), chapeu=.01)
    return [livre((.36, .26, .46), (-.36, .26, .46), quadril=-.11, sz=.83, incl=6, cab=(8, 0, 0)), livre((.60, .22, 1.28), (-.60, .22, 1.28), pulo=.13, sz=1.17, incl=-9, cab=(-8, 0, 0), chapeu=.028, pes=((0, 0, 26), (0, 0, 26))),
            livre((.74, .16, 1.42), (-.74, .16, 1.42), pulo=.22, sz=1.10, incl=-11, cab=(-11, 0, 0), chapeu=.03, pes=((.08, .02, 14), (-.08, .02, 20))), livre((.38, .42, 1.06), (-.38, .42, 1.06), quadril=-.10, sz=.83, incl=2, cab=(6, 0, 0), chapeu=.01),
            s(4, .91), s(-4, .94, .97), s(3, .92), livre((.45, .20, .56), (-.45, .20, .56), sz=1.03, cab=(2, 0, 0))]


def carinho():
    """Agacha, encosta a mao livre no bicho (pose 2, a 0,64 m) e afaga de um lado para o outro."""
    b = lambda d, sz, c, ch=0.: livre((.44, .22, .44), d, quadril=-.16, sz=sz, incl=24, giro=20, cab=c, chapeu=ch, pes=((.16, 0, 0), (-.10, 0, 16)))
    return [livre((.47, .12, .46), (-.36, .32, .62), quadril=-.07, sz=.94, incl=10, giro=6, cab=(6, 0, -4)), livre((.45, .18, .46), (-.18, .54, .78), quadril=-.12, sz=.90, incl=18, giro=16, cab=(0, 4, -6), pes=((.12, 0, 0), (-.08, 0, 10))),
            b((-.04, .64, .52), .82, (-6, 6, -8)), b((-.14, .70, .54), .85, (-6, 9, -4), .01), b((.06, .60, .56), .84, (-6, 4, -10)), b((-.14, .71, .53), .85, (-6, 9, -4), .01), b((.06, .60, .56), .84, (-6, 4, -10)), b((-.12, .70, .53), .85, (-6, 8, -4)),
            b((-.04, .62, .68), .90, (-4, 6, -8), .01), b((-.04, .64, .51), .81, (-5, 8, -8)), livre((.46, .14, .46), (-.38, .34, .70), quadril=-.03, sz=1.05, incl=6, giro=6, cab=(-2, 0, -2), chapeu=.01), livre((.47, .11, .44), (-.46, .14, .48))]


def consertar():
    """Duas marteladas (poses 2 e 5), confere de perto e enxuga a testa."""
    bate = lambda sz, al, ch=0.: acao(quadril=-.13, sz=sz, incl=24, giro=-14, cab=(-4, 0, 10), chapeu=ch, mao_e=(.16, .50, .54), mao_d=(-.22, .54, .46), alfa=al, guin=-12, pes=((.14, 0, 0), (-.10, 0, 12)))
    return [acao(quadril=-.07, sz=.93, incl=6, giro=6, cab=(4, 0, -4), mao_e=(.52, .16, .78), mao_d=(-.30, .42, .52), alfa=112, guin=28, pes=((.08, 0, 0), (-.06, 0, 0))), acao(quadril=-.01, sz=1.09, incl=-7, giro=14, cab=(6, 0, -10), chapeu=.02, mao_e=(.48, .08, 1.26), mao_d=(-.32, .44, .58), alfa=132, guin=14, pes=((.10, 0, 0), (-.08, 0, 8))),
            bate(.84, -8), bate(.90, 2, .02), acao(quadril=-.08, sz=1.0, incl=8, giro=6, cab=(2, 0, -2), mao_e=(.42, .24, .98), mao_d=(-.26, .50, .50), alfa=100, guin=8, pes=((.14, 0, 0), (-.10, 0, 8))), bate(.85, -8), bate(.91, 2, .015),
            acao(quadril=-.08, sz=.98, incl=17, giro=10, cab=(-2, 12, -10), mao_e=(.50, .26, .54), mao_d=(-.28, .52, .56), alfa=96, guin=40, pes=((.10, 0, 0), (-.08, 0, 6))), acao(sz=1.03, incl=-3, cab=(4, -8, -4), mao_e=(.54, .14, .50), mao_d=(-.20, .52, 1.30), alfa=100, guin=56), acao(mao_e=(.60, .12, .50), mao_d=(-.46, .14, .50))]


def lanterna():
    """Ergue a lanterna (alto na pose 2) e balanca de um lado para o outro, para o bando ver."""
    v = lambda l, sz, dz=0.: livre((.44 + l * .13, .46, 1.46 + dz), (-.48, .18, .56), quadril=-.01, sz=sz, incl=-4, giro=-l * 7, tomba=l * 3, cab=(-8, -l * 3, l * 9), ferr=(4, l * 24, 0), pes=((.08, 0, 0), (-.06, 0, 0)))
    return [livre((.50, .16, .48), (-.44, .16, .44), quadril=-.08, sz=.91, incl=5, cab=(6, 0, 4), ferr=(-14, 0, 0)), livre((.48, .40, 1.14), (-.46, .20, .54), quadril=.02, sz=1.10, incl=-7, cab=(-4, 0, 6), chapeu=.02, ferr=(-26, 0, 0), pes=((.06, 0, 0), (-.05, 0, 0))),
            v(0, 1.05, .05), v(1, 1.02), v(.1, 1.0, .02), v(-1, 1.02), v(-.1, 1.0, .02), v(.8, 1.02), livre((.50, .32, .86), (-.46, .14, .46), quadril=-.04, sz=.94, cab=(3, 0, 4), ferr=(12, 0, 0)), livre((.50, .16, .50), sz=1.01, ferr=(-4, 0, 0))]


LACOS = ('parado', 'andar', 'conversar', 'trabalhar', 'comer', 'dancar', 'sentar')
NA_MAO = dict(cavar='Enxada', plantar='Saquinho', regar='Regador', presente='Cesta', entregar='Cesta', trabalhar='Martelo', consertar='Martelo', lanterna='Lanterna', cortar='Machado')      # o que cada gesto espera ver na mao
BOCA_ABERTA = ('comemorar', 'acenar', 'presente', 'dancar', 'assustar', 'carinho', 'conversar')
GESTOS = (parado, andar, cavar, plantar, regar, colher, comemorar, acenar, conversar, presente, entregar, trabalhar, comer, dancar, sentar, assustar, carinho, consertar, lanterna, cortar)


def globais(M):
    G_ = {}
    for n, pai in OSSOS: G_[n] = (G_[pai] if pai else np.eye(4)) @ M[n]
    return G_


# ------------------------------------------------------------------ ferramentas que o codigo troca na mao
def regador():
    """Pendurado: origem no meio da mao, bico para a frente (-Y)."""
    a, c, m = G('azul', 'corpo'), G('azul2', 'alca'), G('metal', 'crivo'); a.torno([(0, -.345), (.150, -.345), (.158, -.30), (.138, -.125), (.095, -.095), (0, -.10)], segs=12, pos=(0, .02, 0))
    pts = [(0, -.085, -.12), (0, -.075, -.01), (0, .0, .035), (0, .10, .0), (0, .175, -.10), (0, .150, -.24)]
    for u, v in zip(pts, pts[1:]): c.membro(u, v, .026, segs=5)
    b, t = V((0, -.10, -.29)), V((0, -.34, -.085)); d = (t - b).normalized(); a.membro(b, t, .046, .032, segs=8)
    m.cone(.034, .078, .055, (0, 0, 0), segs=10, M=Matrix.Translation(t) @ V((0, 0, 1)).rotation_difference(d).to_matrix().to_4x4()); a.fim(bevel=.012); c.fim(); m.fim(bevel=.010)


BICO = V((0, -.34, -.085)) + V((0, -.24, .205)).normalized() * .055


def saquinho():
    """Saco de papel com a boca enrolada e uma folhinha na frente."""
    s, b, f = G('papel', 'saco'), G('papel2', 'boca'), G('verde_folha', 'folha'); s.caixa((.235, .135, .25), (0, 0, -.215), topo=(.80, .62)); b.caixa((.215, .115, .055), (0, 0, -.085))
    for k in (-1, 1): f.bola(.046, (k * .038, -.070, -.215), (1.05, .35, .62), (0, k * -34, 0), irr=0)
    s.fim(bevel=.035); b.fim(bevel=.018); f.fim()


def lanterna_mao():
    """Lampiao de mao: alca, tampa, vidro aceso com grade e base."""
    c, v, m, h = G('vermelho', 'corpo'), G('luz_quente', 'vidro'), G('metal2', 'alca'), G('metal2', 'grade'); pts = [(math.sin(R(t)) * .085, 0, -.105 + math.cos(R(t)) * .105) for t in (-105, -60, 0, 60, 105)]
    for u, w in zip(pts, pts[1:]): m.membro(u, w, .013, segs=5)
    c.torno([(0, -.095), (.045, -.10), (.098, -.155), (.098, -.175), (0, -.175)], segs=10); v.torno([(.062, -.175), (.084, -.245), (.062, -.315)], segs=10); c.torno([(0, -.305), (.092, -.305), (.105, -.33), (.105, -.365), (0, -.365)], segs=10)
    for t in (30, 150, 270): h.caixa((.018, .018, .16), (math.cos(R(t)) * .086, math.sin(R(t)) * .086, -.242), (0, 0, t))
    c.fim(bevel=.008); v.fim(); m.fim(); h.fim(bevel=0)


def enxada():
    c, f = G('madeira', 'cabo'), G('metal', 'lamina'); c.membro((0, 0, -.27), (0, 0, .66), a_ * .36); f.caixa((a_ * 1.1, a_ * 1.0, a_ * .95), (0, 0, .6)); f.caixa((a_ * 2.9, a_ * 2.6, a_ * .42), (0, -a_ * 1.5, .62), (-14, 0, 0)); c.fim(); f.fim()


def martelo():
    """Pega como a enxada: cabo em Z, a cara do martelo para -Y."""
    c, f = G('madeira', 'cabo'), G('metal', 'cabeca'); c.membro((0, 0, -.14), (0, 0, .33), .034, .030); f.caixa((.105, .19, .105), (0, 0, .31)); f.cone(.070, .062, .055, (0, -.085, .31), (90, 0, 0), segs=10); f.caixa((.085, .10, .05), (0, .125, .31), (8, 0, 0), (.9, .6)); c.fim(); f.fim(bevel=.018)


def machado():
    """Cabo em Z com a ponta mais grossa, cunha gorda de fio claro para -Y e a costa curta. Uma fita vermelha para achar de longe."""
    c, f, l, v = G('madeira', 'cabo'), G('metal2', 'cabeca'), G('metal', 'fio'), G('vermelho', 'fita'); c.membro((0, 0, -.27), (0, 0, .56), a_ * .40, a_ * .34); f.caixa((.092, .175, .145), (0, .030, .475))
    M = Matrix.Translation((0, -.050, .475)) @ Matrix.Rotation(R(90), 4, 'X'); f.caixa((.082, .155, .150), (0, 0, .065), topo=(.55, 1.85), M=M); l.caixa((.046, .320, .070), (0, 0, .165), topo=(.35, .92), M=M); v.cone(a_ * .49, a_ * .48, .070, (0, 0, .300), segs=8)
    c.fim(); f.fim(bevel=.018); l.fim(bevel=.012); v.fim(bevel=.008)


def picareta():
    """Mesmo cabo; o ferro e um arco comprido, de um lado ponta e do outro pa. O arco e a silhueta."""
    c, f, l, v = G('madeira', 'cabo'), G('metal2', 'cabeca'), G('metal', 'ponta'), G('azul', 'fita'); c.membro((0, 0, -.27), (0, 0, .54), a_ * .40, a_ * .34); f.caixa((.105, .130, .120), (0, 0, .500))
    f.membro((0, -.04, .510), (0, -.200, .478), .056, .048, segs=6); l.membro((0, -.190, .481), (0, -.330, .395), .048, .014, segs=6); f.membro((0, .04, .510), (0, .180, .482), .056, .046, segs=6); l.caixa((.125, .130, .042), (0, .235, .448), (-28, 0, 0)); v.cone(a_ * .49, a_ * .48, .070, (0, 0, .310), segs=8)
    c.fim(); f.fim(bevel=.014); l.fim(bevel=.008); v.fim(bevel=.008)


def cesta():
    """Cesta de palha pendurada pela alca, com pano e duas frutas."""
    p, q, n, f = G('palha', 'cesta'), G('madeira2', 'aro'), G('branco_pano', 'pano'), G('laranja', 'fruta'); p.torno([(0, -.375), (.115, -.375), (.158, -.30), (.170, -.215), (0, -.215)], segs=12, esc=(1, .86, 1)); q.torno([(.150, -.235), (.186, -.235), (.186, -.200), (.150, -.200)], segs=12, esc=(1, .86, 1))
    pts = [(math.cos(R(t)) * .165, 0, -.205 + math.sin(R(t)) * .205) for t in range(0, 181, 30)]
    for u, w in zip(pts, pts[1:]): q.membro(u, w, .017, segs=5)
    n.bola(.142, (0, 0, -.205), (1, .84, .36), irr=0); f.bola(.062, (-.055, -.035, -.155), irr=0); f.bola(.060, (.060, .020, -.155), irr=0); p.fim(bevel=.02); q.fim(bevel=.01); n.fim(); f.fim()


FERRAMENTAS = dict(Enxada=(enxada, 200, {}), Regador=(regador, 270, dict(minimo=5)), Saquinho=(saquinho, 200, dict(minimo=5)), Lanterna=(lanterna_mao, 265, dict(minimo=5)), Martelo=(martelo, 260, dict(minimo=5)), Cesta=(cesta, 270, dict(minimo=5)),
                   Machado=(machado, 260, dict(minimo=5)), Picareta=(picareta, 260, dict(minimo=5)))
DE_CABO = ('Enxada', 'Martelo', 'Machado', 'Picareta')           # seguram como um cabo, direto no osso; as outras sao modeladas penduradas


def ferramenta(nome):
    fn, lim, aj = FERRAMENTAS[nome]; rn = random.Random(sum(map(ord, nome))); M = np.eye(4) if nome in DE_CABO else np.linalg.inv(SOLTA)
    def faz(): limpar(); ps = [uv_cubo(p, rn, 1.2) for p in modelar(fn)[0]]; return cortar_escondidos(ps, ceu=False)
    ps, _ = caber(faz, lim, **aj); out = []
    for p in ps: q = p.mover(M); q.junta = IND['mao_E']; out.append(q)
    return out


# ------------------------------------------------------------------ malha
CZ = H * .86                                # altura do meio da cabeca, no osso dela
NUCA = np.array([0, .862, .507])            # para onde fica o cabelo: todo cabelo cobre daqui para tras
_uv = random.Random(4)


def rosto(x, y, z): return (H * x, H * y, CZ + H * z)
def na_cara(x, z, e=.01): return V((H * x, -H * .95 * math.sqrt(max(0, 1 - x * x - z * z)) - e, CZ + H * z * .98))


def no_osso(osso, fn, *a, **k):
    """Roda a modelagem no espaco do osso e prende tudo nele. `fn` pode devolver pedacos prontos, alem dos G."""
    ps, _, r = modelar(fn, *a, **k); ps = ps + [p for p in (r if isinstance(r, list) else [])]
    for p in ps:
        if p.uv is None: uv_cubo(p, _uv, 1.2)
        if p.junta is None: p.junta = IND[osso]
    return ps


LEMBRA = os.environ.get('DENSIDADES')      # rascunho: guarda a densidade que coube de cada peca e recomeca dali, em vez de tentar todas
_dens = eval(open(LEMBRA).read()) if LEMBRA and os.path.exists(LEMBRA) else {}


def peca(partes, limite, raios=90, escala=(24, 22, 20, 19, 18, 17, 16, 15, 14, 13, 12, 11, 10, 9, 8, 7), corte=None, **q):
    """partes = [(osso, funcao, *args)]. Corta so o que fica escondido dentro do proprio osso: assim nenhuma pose abre buraco."""
    velho = {k: getattr(Q, k) for k in q}
    for k, x in q.items(): setattr(Q, k, x)
    nome = str([(o, f.__name__, a) for o, f, *a in partes] + [limite]); escala = [d for d in escala if d <= _dens.get(nome, 99) + 1]
    ps = []
    for d in escala:
        Q.dens = d; _uv.seed(4); limpar(); gs = [no_osso(o, f, *a) for o, f, *a in partes]
        if corte: gs = [corte(g) for g in gs]
        if sum(map(contar, gs)) * .42 > limite and d != escala[-1]: continue
        ps = [p for g in gs for p in cortar_escondidos(g, ceu=False, n=raios, fino=raios > 200)]
        if contar(ps) <= limite: break
    else:
        if not os.environ.get('RASCUNHO'): raise SystemExit(f'nao coube em {limite}: {contar(ps)}')
        print(f'  AVISO: nao coube em {limite}: {contar(ps)}')
    if LEMBRA: _dens[nome] = d; open(LEMBRA, 'w').write(repr(_dens))
    for k, x in velho.items(): setattr(Q, k, x)
    return ps


def cabeca():
    p = G('tinge', 'pele'); p.membro((0, 0, -.03), (0, 0, CZ), a_ * .9); p.bola(H, (0, 0, CZ), (1, .95, .98), irr=0)
    for s in (-1, 1): p.bola(H * .2, rosto(s * .97, -.024, -.05), (.6, .9, 1.1))
    p.bola(H * .13, rosto(0, -.97, -.14), irr=0); p.fim()


def sem_nuca(ps):
    """Todo cabelo cobre a nuca e o alto: a pele de baixo nao precisa existir."""
    out = []
    for p in ps:
        if p.i == 1: d = (p.v - [0, 0, CZ]) @ NUCA; p = p.copia((d[p.t] < -.08 * H).any(1))
        if p.i == 4: p.alfa[:] = POLIDA          # nariz
        out.append(p)
    return out


def tronco():
    """Malha clara de baixo: sem roupa nenhuma, o boneco ainda esta de camiseta e calcao."""
    m = G('malha', 'malha'); m.torno([(0, .06), (CC * .95, .07), (CC * .95, .16), (CC * .93, .30), (CC * .80, .42), (CC * .40, .5), (0, .505)], esc=(1, .82, 1)); m.fim()


def quadril():
    m = G('malha', 'malha'); m.torno([(0, -.065), (CC * .72, -.055), (CC * .97, .02), (CC * .985, .13), (0, .15)], esc=(1, .82, 1)); m.fim()


def bola_lisa(r, pos, esc=(1, 1, 1), cor='tinge', nome='bola', n=12, aneis=6, eixo=2):
    """Bola em aneis desencontrados, com o polo em `eixo` (vira a ponta da mao ou o bico da bota) e normal exata: contorno mais redondo com menos triangulos."""
    v = [(0, 0, -1)]; t = []
    for i in range(1, aneis):
        g = math.pi * i / aneis; v += [(math.sin(g) * math.cos(2 * math.pi * (j + i * .5) / n), math.sin(g) * math.sin(2 * math.pi * (j + i * .5) / n), -math.cos(g)) for j in range(n)]
    v.append((0, 0, 1)); q = lambda i, j: 1 + (i - 1) * n + j % n; u = len(v) - 1
    t = [(0, q(1, j + 1), q(1, j)) for j in range(n)] + [(u, q(aneis - 1, j), q(aneis - 1, j + 1)) for j in range(n)]
    for i in range(1, aneis - 1):
        for j in range(n): t += [(q(i, j), q(i, j + 1), q(i + 1, j)), (q(i, j + 1), q(i + 1, j + 1), q(i + 1, j))]
    v = np.roll(np.array(v), eixo + 1, axis=1); e = np.array(esc, float); t = np.array(t); return Prim(v * e * r + np.array(pos), t, cor, nome, 0, 180, cn=uni(v / e)[t])


def cano_liso(perfil, n, nome, cor='tinge'):
    """Tubo em pe por perfil (raio, altura), aberto em cima: a ponta fica dentro de outra peca."""
    v = [(0, 0, perfil[0][1])] + [(r * math.cos(2 * math.pi * j / n), r * math.sin(2 * math.pi * j / n), z) for r, z in perfil[1:] for j in range(n)]; q = lambda i, j: 1 + i * n + j % n
    t = [(0, q(0, j + 1), q(0, j)) for j in range(n)]
    for i in range(len(perfil) - 2):
        for j in range(n): t += [(q(i, j), q(i, j + 1), q(i + 1, j + 1)), (q(i, j), q(i + 1, j + 1), q(i + 1, j))]
    v, t = np.array(v), np.array(t); return Prim(v, t, cor, nome, 0, 180, cn=normais(v, t))


def braco_nu(): return [cano_liso([(0, -a_ * .82), (a_ * .62, -a_ * .60), (a_ * .86, 0), (a_ * .82, .24), (a_ * .50, .32)], 8, 'braco')]
def antebraco(): return [cano_liso([(0, -a_ * .70), (a_ * .62, -a_ * .50), (a_ * .80, 0), (a_ * .72, .24)], 8, 'antebraco')]


def palma(): return [bola_lisa(a_ * 1.12, (0, 0, .27), nome='palma')]
def perna_nua(): return [cano_liso([(0, -a_ * .9), (a_ * .68, -a_ * .66), (a_ * .96, 0), (a_ * .91, .22), (a_ * .55, .31)], 8, 'perna')]


def pe_nu():
    p = G('tinge', 'pe'); p.bola(a_ * 1.16, (0, -a_ * .45, a_ * .62), (1, 1.5, .80)); p.membro((0, 0, a_ * .6), (0, 0, a_ * 1.75), a_ * .90, a_ * .92); p.fim()


def no_chao(ps):
    for p in ps: p.v[:, 2] = np.maximum(p.v[:, 2], 0); p.cn = normais(p.v, p.t)
    return ps


def nos_dois(osso, fn, *a): return [(osso + '_E', fn, *a), (osso + '_D', fn, *a)]


def calota(r, c, esc=(1, 1, 1), giro=(0, 0, 0), eixo=(0, -1, 0), cor='olho', n=16, aneis=(48, 104), nome='calota', macio=0.):
    """So a frente de uma bola achatada, com normal exata: os triangulos que iam para dentro da cabeca vao para o contorno."""
    M = np.array(Euler([R(a) for a in giro]).to_matrix() @ Matrix.Diagonal(V(esc))) * r; I = np.linalg.inv(M); e = V(I @ np.array(eixo)).normalized(); x = e.cross(V((.3, .2, 1))).normalized(); y = e.cross(x); e, x, y = map(np.array, (e, x, y))
    v = np.array([e] + [e * math.cos(R(q)) + (x * math.cos(a) + y * math.sin(a)) * math.sin(R(q)) for q in aneis for a in 2 * math.pi * np.arange(n) / n]); t = [(0, 1 + j, 1 + (j + 1) % n) for j in range(n)]
    for i in range(len(aneis) - 1):
        for j in range(n): a, b = 1 + i * n + j, 1 + i * n + (j + 1) % n; t += [(a, a + n, b + n), (a, b + n, b)]
    p = v @ M.T + np.array(c); t = np.array(t); f = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]); t = t[:, ::-1] if (f @ (M @ e)).sum() < 0 else t; return Prim(p, t, cor, nome, 0, 180, cn=uni(uni(v @ I) + uni(np.array(eixo, float)) * macio)[t])      # `macio` vira a luz para a frente: sem aro claro na borda


def sobrancelhas(g, i=(.24, .31), f=(.48, .27), r=.034):
    for s in (-1, 1): g.membro(na_cara(s * i[0], i[1], .0), na_cara(s * f[0], f[1], .0), H * r)


def olhos(tipo):
    """Rosto de troca, com a sobrancelha junto (ela toma a cor do cabelo)."""
    o, s_, extra = G('olho'), G('tinge', 'sobrancelha'), []
    brilho = lambda r, c: extra.append(calota(H * r, c, cor='branco', n=8, aneis=(52, 100), nome='brilho'))
    for s in (-1, 1):
        p = na_cara(s * .36, .02)
        if tipo == 'redondo': extra.append(calota(H * .135, p, (.74, .35, 1.25), n=18, macio=.9)); brilho(.046, p + V((-H * .04, -H * .040, H * .07)))
        elif tipo == 'amendoa':       # mais larga que alta, com o canto de fora puxado para cima
            extra.append(calota(H * .135, p, (1.18, .35, .86), (0, s * -14, 0), n=16, macio=.9)); o.membro(na_cara(s * .46, .075, .012), na_cara(s * .565, .135, .0), H * .030, H * .016); brilho(.042, p + V((-H * .045, -H * .042, H * .04)))
        elif tipo == 'sonolento':     # meia bola, com a palpebra pesada por cima
            extra.append(calota(H * .135, p + V((0, 0, -H * .035)), (.86, .35, .74), n=14, macio=.9)); o.membro(na_cara(s * .215, .035, .014), na_cara(s * .36, .062, .022), H * .036); o.membro(na_cara(s * .36, .062, .022), na_cara(s * .515, .015, .010), H * .036); brilho(.036, p + V((-H * .035, -H * .042, -H * .03)))
        elif tipo == 'fechado':
            pts = [na_cara(s * .36 + dx, .02 - (.075 - (dx / .15) ** 2 * .1)) for dx in (-.15, -.08, 0, .08, .15)]
            for u, v in zip(pts, pts[1:]): o.membro(u, v, H * .036)
    if tipo == 'sonolento': sobrancelhas(s_, (.22, .27), (.50, .235))
    elif tipo == 'amendoa': sobrancelhas(s_, (.22, .25), (.50, .32), .030)
    else: sobrancelhas(s_)
    if tipo == 'estrela':
        for s in (-1, 1):
            p = na_cara(s * .36, .02); extra.append(calota(H * .150, p, (.92, .35, 1.12), n=18, macio=.9)); extra.append(estrela(p + V((0, -H * .062, H * .005)), H * .092, H * .030, 'amarelo', s * 8))
    if o.ch: o.fim()
    else: o.bm.free()
    s_.fim()
    return extra


def estrela(c, r, esp, cor, giro=0, pontas=5, dentro=.50, eixo=None):
    """Estrelinha de massa, gordinha, virada para a frente (-Y) ou para `eixo`."""
    v = [(0, -esp, 0)]; n = pontas * 2
    for k in range(n): t = R(90 + giro + k * 180 / pontas); q = r * (1 if k % 2 == 0 else dentro); v.append((q * math.cos(t), 0, q * math.sin(t)))
    t = [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)]; M = Matrix.Translation(V(c)) @ (Matrix() if eixo is None else V((0, -1, 0)).rotation_difference(V(eixo)).to_matrix().to_4x4())
    v = np.array([(M @ V(x))[:] for x in v]); f = V(eixo or (0, -1, 0)); u = [V(v[i]) for i in t[0]]
    if (u[1] - u[0]).cross(u[2] - u[0]).dot(f) < 0: t = [x[::-1] for x in t]
    p = Prim(v, t, cor, 'estrela', 0, 180, cn=np.zeros((n, 3, 3)), alfa=POLIDA if cor == 'amarelo' else None); p.cn = normais(p.v, p.t, 50); return p


def boca(aberta):
    if aberta:
        o, l = G('boca', 'boca'), G('rosa', 'lingua'); o.bola(H * .2, na_cara(0, -.42, -.012), (1.15, .3, .8), irr=0); l.bola(H * .12, na_cara(0, -.5, .012), (1, .3, .55), irr=0); o.fim(); l.fim(); return
    o = G('olho', 'sorriso'); pts = [na_cara(x, z) for x, z in ((-.2, -.33), (-.145, -.375), (-.075, -.41), (0, -.42), (.075, -.41), (.145, -.375), (.2, -.33))]
    for u, v in zip(pts, pts[1:]): o.membro(u, v, H * .024)
    o.fim()


def marca(tipo):
    if tipo == 'bochecha':
        return [calota(H * .13, rosto(s * .6, -.74, -.2), (1, .4, .7), (0, 0, s * 35), rosto(s * .6, -.74, 0)[:2] + (0,), 'bochecha', 18, nome='bochecha') for s in (-1, 1)]
    elif tipo == 'sardas':
        g = G('tinge', 'sardas')
        for s in (-1, 1):
            for x, z, r in ((.42, -.17, .036), (.58, -.13, .034), (.47, -.28, .034), (.63, -.25, .036)): g.bola(H * r, na_cara(s * x, z, .0), (1, .55, 1), (0, 0, s * x * 60), irr=0)
    else:       # barba: colar de bolotas de orelha a orelha e um bigodinho aberto, sem tapar a boca
        g = G('tinge', 'barba'); fios = []
        for t in range(-3, 4):
            x = math.sin(R(t * 27)) * .80; z = -.30 - .40 * math.cos(R(t * 27)); f = -math.sqrt(max(0, 1 - x * x - z * z)) * .93; fios.append(calota(H * (.27 - .018 * abs(t)), rosto(x, f + .04, z - .02), (1, .82, 1), (0, 0, 0), (x, f - .3, z * .5), 'tinge', 10, (50, 104), 'barba'))
        for s in (-1, 1): g.membro(na_cara(s * .05, -.275, .008), na_cara(s * .27, -.325, .002), H * .062, H * .030)
        g.fim(); return fios
    g.fim()


def tom_marca(tipo):
    """Sarda e bochecha tomam a cor da pele: sarda = pele mais escura; bochecha = rosa puxado um pouco para a pele."""
    def f(ps):
        for p in ps:
            if tipo == 'sardas': p.cor[:] = (.46, .36, .32)
            if tipo == 'bochecha': p.tinge = .45; p.cor[:] = np.array(B.rgb('#F0806E')[:3])
        return ps
    return f


# ------------------------------------------------------------------ esqueleto e animacoes
def firmar(M, solas):
    """Nada enterrado: se a sola passar do chao em alguma pose, sobe o pe."""
    G_ = globais(M)
    for l in 'ED':
        z = min((v @ G_['pe_' + l][2, :3] + G_['pe_' + l][2, 3]).min() for v in solas)
        if z < 0: M['pe_' + l] = mtr(0, 0, -z) @ M['pe_' + l]


def repouso(P0):
    """Primeira pose de "parado", sem esticar nada: e o esqueleto em que toda malha e amarrada."""
    rep = {}
    for n, M in P0.items(): t, _, _ = glb.decompor(M); r = M[:3, :3] / np.linalg.norm(M[:3, :3], axis=0); m = np.eye(4); m[:3, :3] = r; m[:3, 3] = t; rep[n] = m
    return rep


SOLA = [np.array([(x * a_ * .95, y * a_, 0.) for x, y in ((-.7, .75), (.7, .75), (1.1, -.5), (-1.1, -.5), (.8, -2.1), (-.8, -2.1), (0, -2.45), (0, .95))])]        # a pegada comum a pe, botina e galocha


def todas_as_poses():
    out = [(f.__name__, f()) for f in GESTOS]
    for _, ps in out:
        for M in ps: firmar(M, SOLA)
    return out


class Arquivo:
    """Um .glb com o esqueleto do personagem. personagem.glb e roupas.glb saem daqui, amarrados na mesma pose."""
    def __init__(s, nome, rep):
        s.rep, s.G0, s.tab = rep, globais(rep), {}; g = s.g = glb.Glb(); s.osso = {}; s.raiz = g.no(nome, raiz=True)
        for n, pai in OSSOS:
            t, q, e = glb.decompor(glb.matriz(rep[n])); s.osso[n] = g.no(n, raiz=False, translation=t.round(6).tolist(), rotation=q.round(7).tolist(), scale=[1, 1, 1])
            if pai: g.d['nodes'][s.osso[pai]].setdefault('children', []).append(s.osso[n])
        ibm = np.stack([np.linalg.inv(glb.matriz(s.G0[n])).T for n, _ in OSSOS]).astype('<f4').reshape(-1, 16)
        g.d['skins'] = [dict(name='esqueleto', skeleton=s.osso['raiz'], joints=[s.osso[n] for n, _ in OSSOS], inverseBindMatrices=g.dado(ibm, 'MAT4', 5126))]; s.filhos = [s.osso['raiz']]

    def no_lugar(s, ps):
        """Do espaco do osso para a pose de repouso. Pedaco com um osso por vertice (saia) e modelado no espaco do tronco."""
        return [p.mover(s.G0['tronco']) if isinstance(p.junta, np.ndarray) else p.mover(s.G0[OSSOS[p.junta][0]]) for p in ps]

    def malha(s, nome, ps, em_volta=(), alcance=.45, chao=True):
        q = s.no_lugar(ps); m = fechar(q, alcance, chao=chao, oclusores=list(em_volta) + q); s.tab[nome] = len(m['idx']) // 3
        s.filhos.append(s.g.no(nome, raiz=False, mesh=s.g.malha(nome, m, pele=True), skin=0)); print(f'  {nome:28s} {s.tab[nome]:5d}', flush=True); return q

    def salvar(s, arq, animacoes=()):
        g = s.g; g.d['nodes'][s.raiz]['children'] = s.filhos
        if animacoes: g.d['animations'] = []
        for nome, poses in animacoes:
            k = len(poses); tempo = g.dado((np.arange(k + 1) / FPS).astype('<f4').reshape(-1, 1), 'SCALAR', 5126, limites=True); an = dict(name=nome, samplers=[], channels=[])
            for n, _ in OSSOS[1:]:
                trs = [glb.decompor(glb.matriz(M[n])) for M in poses]; trs.append(trs[0] if nome in LACOS else trs[-1])       # chave a mais para durar as N poses: no laco volta para a primeira
                for c, i, tipo in (('translation', 0, 'VEC3'), ('rotation', 1, 'VEC4'), ('scale', 2, 'VEC3')):
                    a = np.array([x[i] for x in trs]).astype('<f4'); an['samplers'].append(dict(input=tempo, output=g.dado(a, tipo, 5126), interpolation='STEP')); an['channels'].append(dict(sampler=len(an['samplers']) - 1, target=dict(node=s.osso[n], path=c)))
            g.d['animations'].append(an)
        arq = os.path.join(SAIDA, arq); g.salvar(arq + '.tmp'); os.replace(arq + '.tmp', arq); print(os.path.basename(arq), 'total', sum(s.tab.values()), f'{os.path.getsize(arq) / 1024:.0f} KB')


CORPO = dict(Corpo_cabeca=([('cabeca', cabeca)], 640, sem_nuca), Corpo_tronco=([('tronco', tronco)], 170, None), Corpo_quadril=([('tronco', quadril)], 130, None),
             Corpo_bracos=(nos_dois('braco', braco_nu) + nos_dois('antebraco', antebraco), 200, None), Corpo_maos=(nos_dois('antebraco', palma), 240, None), Corpo_pernas=(nos_dois('perna', perna_nua), 150, None), Corpo_pes=(nos_dois('pe', pe_nu), 240, no_chao))
ROSTO = {**{'Olhos_' + n: (olhos, t, l) for n, t, l in (('redondo', 'redondo', 240), ('amendoa', 'amendoa', 305), ('sonolento', 'sonolento', 310), ('estrela', 'estrela', 240), ('fechados', 'fechado', 230))},
         'Boca_sorriso': (boca, False, 120), 'Boca_aberta': (boca, True, 110)}
MARCAS = dict(sardas=260, bochecha=110, barba=290)


def cores_novas(): B.E.cores.update(papel='#E9CFA0', papel2='#C9A56E', malha='#F1E6D6', branco_pano='#F6EEDD')


def corpo_modelado():
    """As partes do corpo nu, no espaco do osso: roupas.py usa para a oclusao e para conferir."""
    return {n: peca(partes, lim, corte=c) for n, (partes, lim, c) in CORPO.items()}


def principal():
    import cabelos
    comecar(); cores_novas(); Q.minimo = 6; Q.bisel = 1; anim = todas_as_poses(); arq = Arquivo('Personagem', repouso(anim[0][1][0]))
    corpo = corpo_modelado(); todo = [q for ps in corpo.values() for q in arq.no_lugar(ps)]
    for n, ps in corpo.items(): arq.malha(n, ps, [q for m, o in corpo.items() if m != n for q in arq.no_lugar(o)])
    for n, (fn, t, lim) in ROSTO.items(): arq.malha(n, peca([('cabeca', fn, t)], lim, minimo=5), todo)
    for n, lim in MARCAS.items(): arq.malha('Marca_' + n, peca([('cabeca', marca, n)], lim, corte=tom_marca(n), minimo=5), todo)
    cabelos.exportar(arq, todo)
    for n in FERRAMENTAS: arq.malha(n, ferramenta(n), alcance=.3, chao=False)
    arq.salvar('personagem.glb', anim); return arq.tab


if __name__ == '__main__': principal()
