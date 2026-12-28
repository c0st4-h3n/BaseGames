"""Personagem com esqueleto: reaproveita o boneco articulado de animacao.py (heroi, IK do braco e curvas de pose).

`parado` e `andar` sao laco. As acoes (cavar, plantar, regar, colher, comemorar) tocam uma vez: o contato e sempre na pose 2
e o essencial do gesto cabe nas poses 0 a 3, porque quem esta andando corta a acao a partir da pose 4.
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
DONO = dict(tronco='tronco', cabeca='cabeca', sobrancelha='cabeca', chapeu='chapeu', enxada='mao_E', olho_aberto='cabeca', olho_pisca='cabeca', boca_sorriso='cabeca', boca_aberta='cabeca')
for s in 'ED': DONO.update({'braco' + s: 'braco_' + s, 'ante' + s: 'antebraco_' + s, 'manga' + s: 'antebraco_' + s, 'perna' + s: 'perna_' + s, 'pe' + s: 'pe_' + s})
SOLTAS = dict(olho_aberto='Olhos_abertos', olho_pisca='Olhos_fechados', boca_sorriso='Boca_sorriso', boca_aberta='Boca_aberta', enxada='Enxada')


SOLTA = mrot(0, 0, 62) @ mrot(-12)       # como a mao E fica parada: regador e saquinho sao modelados pendurados e voltam por aqui
ALVO = .7                                # metros na frente: onde a enxada bate e a mao planta


# ------------------------------------------------------------------ poses
def entre(p, q, comp):
    d = q - p; e = d.length / comp; w = 1 / math.sqrt(max(.5, e))
    return np.array(Matrix.LocRotScale(p, V((0, 0, 1)).rotation_difference(d), V((w, w, e))))


def pose(quadril=0, sx=0, pulo=0, sz=1., incl=0, giro=0, tomba=0, cab=(0, 0, 0), chapeu=0, mao_e=(.6, .12, .5), mao_d=(-.47, .1, .44), alfa=102, guin=62, pes=((0, 0, 0), (0, 0, 0)), ferr=None, elastico=False):
    """Matriz local de cada osso. Mao = (lado, frente, altura); pe = (frente, altura, bico): bico > 0 aponta para baixo.
    `ferr` = (tombo para a frente, tombo de lado, giro) da ferramenta pendurada na mao E, no lugar de alfa e guin.
    `elastico`: braco esticado demais puxa so a parte de cima, para a mao nao virar ovo nem o cotovelo furar a manga."""
    k = 1 / math.sqrt(sz); M = {'raiz': np.eye(4), 'corpo': mtr(0, 0, pulo) @ np.diag([k, k, sz, 1])}
    hip = V((sx, 0, L + quadril)); M['tronco'] = mtr(*hip) @ mrot(incl, tomba, giro); Mt = Matrix(M['tronco'].tolist())
    M['cabeca'] = mtr(0, 0, T_) @ mrot(*cab); M['chapeu'] = mtr(0, 0, chapeu)
    for s, l, mao, pe in ((1, 'E', mao_e, pes[0]), (-1, 'D', mao_d, pes[1])):
        o = Mt @ V((s * CC * .84, 0, T_ * .84)); m = V((mao[0], -mao[1], mao[2])); c = An.braco(o, m, .26, .27, V((s * .7, .45, -.6)))
        if elastico and (m - o).length > .51: c = m - (m - o).normalized() * .27
        M['braco_' + l], M['antebraco_' + l] = entre(o, c, .26), entre(c, m, .27)
        if s > 0: M['mao_E'] = np.array(Matrix.Translation(m) @ Euler((0, 0, R(guin))).to_matrix().to_4x4() @ Euler((R(90 - alfa), 0, 0)).to_matrix().to_4x4()) if ferr is None else mtr(*m) @ mrot(0, 0, ferr[2]) @ mrot(ferr[0], ferr[1]) @ SOLTA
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


FERRAMENTAS = dict(Regador=(regador, 400, dict(minimo=5)), Saquinho=(saquinho, 200, dict(minimo=5)))


def ferramenta(nome):
    fn, lim, aj = FERRAMENTAS[nome]; rn = random.Random(sum(map(ord, nome))); M = np.linalg.inv(SOLTA)
    def faz(): limpar(); ps = [uv_cubo(p, rn, 1.2) for p in modelar(fn)[0]]; return cortar_escondidos(ps, ceu=False)
    ps, _ = caber(faz, lim, **aj); out = []
    for p in ps: q = p.mover(M); q.junta = IND['mao_E']; out.append(q)
    return out


# ------------------------------------------------------------------ malha
def alcas():
    """Alca do macacao dando a volta pelas costas: no original ela atravessava a camisa, e no jogo se ve muito as costas."""
    g = GLeve('jeans', 'alcas'); pz = L + T_
    for s in (-1, 1):
        pts = [(s * CC * .48, -CC * .80, L + T_ * .80), (s * CC * .55, -CC * .10, pz * 1.012), (s * CC * .52, CC * .36, L + T_ * .945), (s * CC * .48, CC * .655, L + T_ * .82), (s * CC * .44, CC * .775, L + T_ * .62), (s * CC * .41, CC * .82, L + T_ * .44)]
        for u, v in zip(pts, pts[1:]): g.membro(u, v, a_ * .28)
    g.fim()


def engrossar(p, k):
    """Alarga em volta do eixo do osso, para duas camadas de massa nao ficarem na mesma altura (borda serrilhada)."""
    return p.deformar(lambda v: v * [k, k, 1])


def pecas_locais():
    limpar(); _, obs, (J, _) = modelar(An.heroi); rn = random.Random(4); corpo, soltas = [], {v: [] for v in SOLTAS.values()}
    for o in obs:
        if o.type != 'MESH' or o.parent.name not in DONO: continue
        dono = o.parent.name; base = o.matrix_parent_inverse.copy()
        if dono in ('olho_aberto', 'olho_pisca', 'boca_sorriso', 'boca_aberta'): base = Matrix.Translation(J['rosto'][dono].parent.location) @ base     # espaco do rosto -> da cabeca
        for p in REG[o.name]:
            if dono == 'tronco' and p.nome == 'jeans' and p.i >= 2: continue       # alca antiga
            if dono in ('peE', 'peD') and p.i == 1: continue                       # cano da bota: some dentro da calca e vaza quando a perna estica
            if dono.startswith('manga'): p = engrossar(p, 1.07)
            uv_cubo(p, rn, 1.2); q = p.mover(base); q.junta = IND[DONO[dono]]
            if p.nomecor == 'pele' and dono == 'cabeca' and p.i == 4: q.alfa[:] = POLIDA       # nariz
            if dono == 'olho_aberto' and p.nomecor == 'branco': q.alfa[:] = POLIDA
            (soltas[SOLTAS[dono]] if dono in SOLTAS else corpo).append(q)
    for p in modelar(alcas)[0]: q = uv_cubo(p, rn, 1.2).mover(mtr(0, 0, -L)); q.junta = IND['tronco']; corpo.append(q)
    return corpo, soltas


def cortar(corpo, soltas):
    """So corta o que fica escondido dentro do proprio osso: assim nenhuma pose nova abre buraco."""
    out = []; chapeu = [p for p in corpo if p.junta == IND['chapeu']]
    for j in dict.fromkeys(p.junta for p in corpo):
        g = [p for p in corpo if p.junta == j]; out += cortar_escondidos(g, oclusores=g + (chapeu if j == IND['cabeca'] else []), ceu=False)
    for n, ps in soltas.items(): soltas[n] = cortar_escondidos(ps, oclusores=ps + (corpo if n != 'Enxada' else []), ceu=False)
    return out, soltas


def principal():
    comecar(); B.E.cores.update(papel='#E9CFA0', papel2='#C9A56E'); Q.minimo = 6; Q.bisel = 1; limite = 9000
    for d in (26, 24, 22, 21, 20, 19, 18, 17, 16, 15, 14):
        Q.dens = d; corpo, soltas = cortar(*pecas_locais()); n = contar(corpo) + sum(map(contar, soltas.values())); print('personagem densidade', d, '->', n, flush=True)
        if n <= limite: break
    P_, W = parado(), andar(); acoes = [(f.__name__, f()) for f in (cavar, plantar, regar, colher, comemorar)]
    # nada enterrado: se a sola passar do chao em alguma pose, sobe o pe
    for M in P_ + W + [m for _, ps in acoes for m in ps]:
        for l in 'ED':
            z = min(p.mover(globais(M)['pe_' + l]).v[:, 2].min() for p in corpo if p.junta == IND['pe_' + l])
            if z < 0: M['pe_' + l] = mtr(0, 0, -z) @ M['pe_' + l]
    # repouso = primeira pose de "parado", sem esticar nada
    rep = {}
    for n, M in P_[0].items(): t, _, _ = glb.decompor(M); r = M[:3, :3] / np.linalg.norm(M[:3, :3], axis=0); m = np.eye(4); m[:3, :3] = r; m[:3, 3] = t; rep[n] = m
    G0 = globais(rep); no_lugar = lambda ps: [p.mover(G0[OSSOS[p.junta][0]]) for p in ps]
    g = glb.Glb(); osso = {}
    raiz = g.no('Personagem', raiz=True)
    for n, pai in OSSOS:
        t, q, e = glb.decompor(glb.matriz(rep[n])); osso[n] = g.no(n, raiz=False, translation=t.round(6).tolist(), rotation=q.round(7).tolist(), scale=[1, 1, 1])
        if pai: g.d['nodes'][osso[pai]].setdefault('children', []).append(osso[n])
    ibm = np.stack([np.linalg.inv(glb.matriz(G0[n])).T for n, _ in OSSOS]).astype('<f4').reshape(-1, 16)
    g.d['skins'] = [dict(name='esqueleto', skeleton=osso['raiz'], joints=[osso[n] for n, _ in OSSOS], inverseBindMatrices=g.dado(ibm, 'MAT4', 5126))]
    corpo0 = no_lugar(corpo); fixo = corpo0; filhos = [osso['raiz']]; tab = {}
    for n, ps in [('Corpo', corpo)] + list(soltas.items()):
        q = no_lugar(ps); m = fechar(q, .45, oclusores=fixo if n == 'Corpo' else fixo + q if n != 'Enxada' else q); tab[n] = len(m['idx']) // 3
        filhos.append(g.no(n, raiz=False, mesh=g.malha(n, m, pele=True), skin=0))
    for n in FERRAMENTAS:
        q = no_lugar(ferramenta(n)); m = fechar(q, .3, chao=False); tab[n] = len(m['idx']) // 3; filhos.append(g.no(n, raiz=False, mesh=g.malha(n, m, pele=True), skin=0))
    g.d['nodes'][raiz]['children'] = filhos; g.d['animations'] = []
    for nome, poses in [('parado', P_), ('andar', W)] + acoes:
        k = len(poses); tempo = g.dado((np.arange(k + 1) / FPS).astype('<f4').reshape(-1, 1), 'SCALAR', 5126, limites=True); an = dict(name=nome, samplers=[], channels=[])
        for n, _ in OSSOS[1:]:
            trs = [glb.decompor(glb.matriz(M[n])) for M in poses]; trs.append(trs[0] if nome in ('parado', 'andar') else trs[-1])       # chave a mais para durar as N poses: no laco volta para a primeira
            for c, i, tipo in (('translation', 0, 'VEC3'), ('rotation', 1, 'VEC4'), ('scale', 2, 'VEC3')):
                a = np.array([x[i] for x in trs]).astype('<f4'); an['samplers'].append(dict(input=tempo, output=g.dado(a, tipo, 5126), interpolation='STEP')); an['channels'].append(dict(sampler=len(an['samplers']) - 1, target=dict(node=osso[n], path=c)))
        g.d['animations'].append(an)
    arq = os.path.join(SAIDA, 'personagem.glb'); g.salvar(arq + '.tmp'); os.replace(arq + '.tmp', arq); print(tab, 'total', sum(tab.values())); return tab


if __name__ == '__main__': principal()
