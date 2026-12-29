"""Os lugares de trabalho das tres familias (trabalho.glb e trabalho.json): granja (2 x 2), leiteria e fiacao (3 x 3).

Oficina de gente: bancada, ferramenta grande e o que sai dali. Nada de cocho, poleiro ou cercado.
Frente de tudo = -Y do Blender = +Z da Godot. Origem no meio do lote, no chao. A parte que mexe tem a origem no proprio eixo.
Uso: python trabalho.py [--saida PASTA] [Nome Nome*]      (com nomes, gera so essas pecas: use outra pasta; RASCUNHO=1 como em criacao.py)
"""
from criacao import *
from criacao import CORES as CORES_CRIACAO, RASCUNHO, bate
from casas import ICO, aqui, arvore_bvh, bate as raio, bolinhas, espigas, gira, mole, pinta, placa, quadro, roda, tubo

CORES = dict(CORES_CRIACAO, piso_t='#E9D3AC', piso_t2='#DDC193', azul_claro='#8FC1E8', ninho='#E9C15F', ninho2='#CF9B3C', palha_clara='#F4D98A', ovo2='#F1C49A', ovo_aceso='#FFE3A0', caixa_ovo='#B8A08E', caixa_ovo2='#A48B79', manteiga='#FFD966', manteiga2='#F4C445', malha_leite='#54403A', la_rosa='#EE7FA8', la_verde='#58B48E', la_roxa='#8E72C8',
             vidro_leite='#F4FAFB', coral_torneira='#EF8A5A')
N_PARADO = .03         # altura do piso, onde a pessoa pisa


def polida(nome):
    for o in B.COL.objects:
        for p in REG.get(o.name, ()):
            if p.nome in nome.split(): p.alfa[:] = POLIDA


def acende(nomes):
    """Alfa 0: brilha de noite, como janela."""
    for o in B.COL.objects:
        for p in REG.get(o.name, ()):
            if p.nome in nomes.split(): p.alfa[:] = 0


def achar(nome): return next(o for o in reversed(list(B.COL.objects)) if o.name.startswith(nome))


def ladrilho(h, cor_='piso_t', cor2='piso_t2', seme=1, faixa=.86):
    """Piso claro de oficina com um friso por dentro: junta as coisas soltas num lugar so."""
    piso(h, cor_, seme); n = 24; v = []
    for f in (faixa, faixa - .07 / h * 1.0):
        for i in range(n): a = 2 * math.pi * i / n; c, s = math.cos(a), math.sin(a); k = 1 / (abs(c) ** 7 + abs(s) ** 7) ** (1 / 7) * h * f; v.append((c * k, s * k, .0365))
    soltar([por_malha(v, [x for i in range(n) for j in [(i + 1) % n] for x in ((i, j, n + j), (i, n + j, n + i))], cor2, 'friso')], 'friso')


def mesa(x, y, w, d, h, cor_='tabua', pe='azul', saia=True, M=Matrix()):
    """Bancada: tampo gordo, pes e uma saia azul."""
    p = G_(pe, 'pes_mesa'); [p.caixa((.11, .11, h - .04), (x + a * (w / 2 - .09), y + b * (d / 2 - .09), (h - .04) / 2), M=M) for a in (-1, 1) for b in (-1, 1)]
    if saia: p.caixa((w - .12, .05, .16), (x, y - d / 2 + .07, h - .15), M=M)
    op = p.fim(bevel=.02); t = G_(cor_, 'tampo'); t.caixa((w, d, .09), (x, y, h - .045), M=M); return t.fim(bevel=.03), op


def ovos(cor_, itens):
    """Ovos de 20 triangulos, deitados de um jeito que a ponta nao fica em cima. itens = [(ponto, raio)]."""
    ps = []; T = Matrix.Diagonal((.86, .86, 1.13, 1)) @ Matrix.Rotation(R(31.7), 4, 'X')
    for i, (p, r) in enumerate(itens): M = Matrix.Translation(p) @ Matrix.Rotation(i * .9, 4, 'Z') @ T; ps.append(por_malha([tuple(M @ (V(x) * r)) for x in ICO[0]], ICO[1], cor_, 'ovos', i, 180))
    soltar(ps, 'ovos')


def ninho(x, y, z, r, quantos=2, seme=0):
    """Ninho de palha com ovo dentro."""
    M = aqui(x, y, z); gira([(r * .70, 0), (r * 1.02, r * .30), (r * .98, r * .62), (r * .78, r * .66), (r * .60, r * .34), (0, r * .30)], 'ninho', M, 10, 'ninho', 70); rn = random.Random(seme); ps = {'palha_clara': [], 'ninho2': []}
    for i in range(10): a = i * .628 + rn.uniform(-.2, .2); p = V((x + r * .98 * math.cos(a), y + r * .98 * math.sin(a), z + r * rn.uniform(.35, .62))); b = a + rn.choice((-1, 1)) * rn.uniform(1.0, 1.45); d = V((math.cos(b), math.sin(b), rn.uniform(-.1, .35))) * r * .42; ps[('palha_clara', 'ninho2')[i % 2]].append((p - d, p + d))
    for k, q in ps.items(): espigas(k, q, r * .085, 'palha', 4)
    if quantos: ovos('ovo', [((x + r * a, y + r * b, z + r * .54), r * .38) for a, b in ((-.27, -.10), (.27, -.04), (0, .30))[:quantos]])


def bandeja(x, y, z, giro=0, cheia=True, n=(3, 2), p=.125, faltam=()):
    """Caixa de papelao com os ovos em pe."""
    M = aqui(x, y, z, 0, 0, giro); g = G_('caixa_ovo', 'caixa_ovo'); g.caixa((n[0] * p + .05, n[1] * p + .05, .075), (0, 0, .038), topo=(.94, .92), M=M); g.fim(bevel=0)
    if cheia: q = [(a, b) for a in range(n[0]) for b in range(n[1]) if (a, b) not in faltam]; [ovos(k, [(M @ V(((a - (n[0] - 1) / 2) * p, (b - (n[1] - 1) / 2) * p, .10)), .057) for a, b in q if ((a + b) % 3 == 0) == (k == 'ovo2')]) for k in ('ovo', 'ovo2')]


# ------------------------------------------------------------------ granja
MESA_G, PRATO_G = .50, (.60, -.545)


def granja(rachado=False):
    """Banca de escolher ovo: painel azul com os ninhos e o ovo gigante, mesa na frente com o ovoscopio aceso e o prato que roda."""
    ladrilho(.965, seme=3); E = Matrix() if not rachado else aqui(-.05, 0, -.03, 0, 4.5, 0)
    # estante: painel de topo redondo, duas prateleiras em degrau
    q = [(-.88, .10), (.88, .10), (.90, .80), (.84, 1.02)] + [(.80 * math.cos(a), 1.06 + .24 * math.sin(a)) for a in np.linspace(.35, math.pi - .35, 6)] + [(-.84, 1.02), (-.90, .80)]; placa('azul', q, E @ aqui(0, .90, 0), .035, .05, .04, nome='painel'); op = achar('painel')
    s = G_('madeira2', 'prateleiras'); s.caixa((1.70, .32, .08), (0, .72, .84), M=E); s.caixa((1.74, .40, .08), (0, .66, .42), M=E); [s.caixa((.09, .36, .80), (k * .82, .72, .42), M=E) for k in (-1, 1)]; os_ = s.fim(bevel=.025)
    for i, x in enumerate((-.54, 0, .54)):
        if not (rachado and i == 2): c = E @ V((x, .70, .88)); ninho(c.x, c.y, c.z, .215, (2, 3, 2)[i] if not rachado else (0, 1)[i], i)
    if rachado: ninho(.70, .30, .03, .20, 0, 9)
    for i, x in enumerate((-.52, .06, .56)):
        if not rachado: bandeja(x, .57, .46, (4, -3, 2)[i])
        elif i == 0: c = E @ V((x, .57, .46)); bandeja(c.x, c.y, c.z, 9, True, faltam=((0, 0), (1, 1), (2, 0)))
    # o ovo gigante no alto, sentado num ninho
    if not rachado: g = G_('madeira2', 'aparador'); g.caixa((.42, .30, .07), (0, .76, 1.235)); g.fim(bevel=.02); ninho(0, .715, 1.27, .235, 0, 21); g = G_('ovo', 'ovao'); g.bola(.215, (0, .715, 1.53), (.86, .86, 1.14), irr=0); g.fim(); polida('ovao')
    else:
        g = G_('ovo2', 'ovao'); g.bola(.205, (.64, .34, .20), (.86, .86, 1.14), (0, 62, 20), irr=0); oo = g.fim(); secar(oo, .30); trinca([((.50, .20, .30), (-.4, -.7, .8)), ((.56, .165, .27), (-.2, -.8, .6)), ((.60, .155, .31), (0, -.8, .6)), ((.68, .150, .27), (0, -.8, .6)), ((.76, .18, .30), (.3, -.7, .6))], .034)
    # mesa da frente
    Mm = Matrix() if not rachado else aqui(.32, -.54, .0, 0, -5, 0) @ aqui(-.32, .54, 0); ot, omp = mesa(.32, -.545, 1.20, .50, MESA_G, M=Mm); z = MESA_G
    # ovoscopio: caixa de lata com a luz por baixo do ovo
    if not rachado:
        X = aqui(-.04, -.53, z); g = G_('metal', 'ovoscopio'); g.caixa((.30, .28, .20), (0, 0, .10), topo=(.86, .86), M=X); g.fim(bevel=.03); gira([(.125, .19), (.135, .235), (.100, .245), (.085, .215)], 'azul', X, 10, 'boca_luz', 50); polida('ovoscopio boca_luz'); gira([(0, .236), (.10, .236)], 'luz_quente', X, 10, 'luz', 180); g = G_('ovo_aceso', 'ovo_aceso'); g.bola(.105, X @ V((0, 0, .345)), (.84, .84, 1.14), irr=0); g.fim(); acende('luz ovo_aceso')
        g = G_('carvao', 'botao'); g.cone(.030, .026, .03, (0, -.145, .10), (90, 0, 0), segs=7, M=X); g.fim(bevel=0); tubo([X @ V(p) for p in ((.14, .02, .06), (.20, .06, .02), (.24, .16, .012), (.20, .24, .0), (.20, .28, -.12))], .014, 'carvao', 4, 'fio_luz')
        gira([(0, 0), (.09, 0), (.07, .035), (.035, .05), (0, .05)], 'azul2', aqui(*PRATO_G, z), 9, 'pe_prato', 50)
    else:
        X = Mm @ aqui(-.04, -.53, z, 0, 0, 14); g = G_('metal', 'ovoscopio'); g.caixa((.30, .28, .20), (0, 0, .10), topo=(.86, .86), M=X); o1 = g.fim(bevel=.03); secar(o1, .4); gira([(0, .20), (.10, .20)], 'carvao', X, 9, 'boca_luz', 180); gira([(0, 0), (.09, 0), (.07, .035), (.035, .05), (0, .05)], 'azul2', Mm @ aqui(*PRATO_G, z), 9, 'pe_prato', 50); trinca([(X @ V((x, -.135, h)), (0, -1, .2)) for x, h in ((-.12, .17), (-.04, .11), (.03, .13), (.11, .05))], .030)
    # pilhas de caixa prontas para sair
    for k in range(3 if not rachado else 1): bandeja(-.70, -.72, .035 + k * .085, (5, -4, 3)[k], cheia=k == (2 if not rachado else 0), n=(3, 2), faltam=() if not rachado else ((1, 0), (2, 1)))
    if rachado:
        for o, k in ((op, .34), (os_, .30), (ot, .30), (omp, .34)): secar(o, k)
        fr = lambda x, h: (E @ V((x, .845, h)), (0, -1, 0)); trinca([fr(-.66, 1.24), fr(-.50, 1.14), fr(-.40, 1.18), fr(-.26, 1.06)], .055); trinca([fr(.20, 1.27), fr(.30, 1.12), fr(.46, 1.10), fr(.56, .98)], .055); remendo(Mm @ V((.62, -.76, .36)), 270, 8, .20); c = lambda x, y: (Mm @ V((x, y, z + .004)), (0, 0, 1)); trinca([c(.16, -.32), c(.24, -.46), c(.20, -.58), c(.32, -.76)], .045)
        ovos('ovo', [((-.36, -.80, .06), .056)]); g = G_('manteiga', 'gema'); g.bola(.10, (-.22, -.86, .034), (1.4, .9, .12), irr=.1); g.fim(bevel=0); polida('gema')


def granja_prato():
    """O prato de escolher ovo. Origem no eixo, em cima do pe: gira em Y."""
    gira([(0, .0), (.20, .0), (.235, .025), (.235, .045), (.205, .040), (0, .030)], 'creme', Matrix(), 14, 'prato', 50); gira([(.10, .040), (.115, .042)], 'azul', Matrix(), 14, 'friso_prato', 180); polida('prato')
    [ovos(k, [((.150 * math.cos(R(a)), .150 * math.sin(R(a)), .098), .062) for a in q]) for k, q in (('ovo', (0, 120, 180, 300)), ('ovo2', (60, 240)))]
    g = G_('ouro', 'pino'); g.bola(.035, (0, 0, .055), irr=0); g.fim()


# ------------------------------------------------------------------ leiteria
EIXO_B = (.86, -.52, .66)      # eixo da batedeira


def latao(x, y, r=.17, z=0, faixa='azul', M=None, alca=True):
    """Latao de leite de tampa."""
    X = (M or Matrix()) @ aqui(x, y, z); gira([(0, 0), (r, 0), (r * 1.06, r * .25), (r * 1.06, r * 1.75), (r * .62, r * 2.35), (r * .62, r * 2.65), (r * .84, r * 2.75), (r * .84, r * 2.98), (0, r * 3.08)], 'lata', X, 10, 'latao', 42); ob = achar('latao'); polida('latao'); gira([(r * 1.09, r * .62), (r * 1.09, r * .98)], faixa, X, 10, 'faixa', 60)
    if alca: [tubo([X @ V((s * r * a, 0, r * b)) for a, b in ((.95, 1.95), (1.34, 1.95), (1.34, 1.45), (1.02, 1.40))], r * .10, 'metal', 4, 'alca') for s in (-1, 1)]
    return ob


def garrafa(x, y, z, r=.075, tampa='azul', cheia=.8, M=None):
    """Garrafa de leite: o branco de dentro, o vidro no gargalo e a tampinha."""
    X = (M or Matrix()) @ aqui(x, y, z); gira([(0, 0), (r * .9, 0), (r, r * .3), (r, r * 2.6), (r * .52, r * 3.6), (r * .52, r * 4.2)], 'leite' if cheia else 'vidro_leite', X, 8, 'garrafa', 50); gira([(r * .66, r * 4.1), (r * .66, r * 4.5), (0, r * 4.6)], tampa, X, 8, 'tampinha', 50); polida('garrafa')


def leiteria(rachado=False):
    """Tanque de lata e a garrafa gigante no fundo; na frente o balcao de garrafa e manteiga, e a batedeira de barril na manivela."""
    ladrilho(1.455, seme=5, faixa=.90); T_ = Matrix() if not rachado else aqui(0, 0, -.02, 0, -4, 0)
    # tanque deitado no berco azul, com torneira e regua de vidro
    g = G_('azul', 'berco'); [g.caixa((.20, .74, .40), (x, .92, .22)) for x in (-1.10, -.28)]; g.caixa((1.02, .16, .12), (-.69, .92, .12)); ob = g.fim(bevel=.035); X = T_ @ aqui(-1.32, .92, .78, 0, 90, 0); per = [(0, .0), (.24, .015), (.37, .10), (.385, .22), (.385, 1.04), (.37, 1.16), (.24, 1.245), (0, 1.26)]; gira(per, 'lata', X, 16, 'tanque', 48); ot = achar('tanque'); polida('tanque'); [gira([(.40, a), (.408, a + .035), (.40, a + .07)], 'azul2', X, 16, 'cinta', 70) for a in (.24, .95)]
    gira([(0, 0), (.13, 0), (.13, .07), (.05, .10), (0, .10)], 'azul', T_ @ aqui(-.69, .92, 1.145), 9, 'tampa_tanque', 50); M = T_ @ aqui(-.69, .53, .66); g = G_('metal2', 'torneira'); g.membro((0, .02, 0), (0, -.13, 0), .035, segs=6, M=M); g.membro((0, -.13, .01), (0, -.14, -.10), .030, segs=6, M=M); g.fim(); g = G_('coral_torneira', 'volante'); g.cone(.07, .07, .03, (0, -.10, .075), segs=7, M=M); g.fim(bevel=.01)
    # placa redonda de relogio no tanque
    placa('creme', roda(.12, 10), T_ @ aqui(-.32, .535, .86, -12), .02, .035, .02, nome='relogio'); g = G_('carvao', 'ponteiro'); g.membro((-.32, .485, .85), (-.27, .482, .91), .012, segs=3, M=T_); g.fim(bevel=0)
    # garrafa gigante: e ela que se ve de longe
    G = aqui(.82, .92, .03) if not rachado else aqui(.86, .92, -.02, 3, 7, 0); per = [(0, 0), (.33, 0), (.36, .06), (.36, .96), (.33, 1.10), (.19, 1.34), (.175, 1.52)]; gira(per if not rachado else per[:-1] + [(.15, 1.30), (0, 1.22)], 'leite', G, 16, 'garrafao', 44); og = achar('garrafao'); polida('garrafao'); C = G @ aqui(0, 0, 1.50) if not rachado else aqui(1.20, .16, .12, 74, 0, 24); gira([(.21, .0), (.225, .04), (.225, .16), (.18, .21), (0, .22)], 'azul', C, 12, 'tampa_garrafao', 40); oc = achar('tampa_garrafao')
    bg = arvore_bvh([og]); [pinta(bg, x, z, r, 'malha_leite', .040, True, 9, nome='mancha') for x, z, r in ((.72, .82, .145), (.94, .50, .150), (.70, .36, .075), (.98, .96, .085))]
    # balcao: garrafas em pe, tijolo de manteiga e o queijinho da cesta
    Mb = Matrix() if not rachado else aqui(-.30, -.36, 0, 0, 5, 0) @ aqui(.30, .36, 0); om, omp = mesa(-.30, -.40, 1.26, .50, .56, M=Mb); z = .56
    if not rachado:
        [garrafa(x, y, z, .070, c) for x, y, c in ((-.80, -.32, 'azul'), (-.62, -.34, 'coral_torneira'), (-.44, -.32, 'azul'), (-.71, -.52, 'azul'), (-.53, -.53, 'azul'))]
    else: garrafa(-.78, -.36, z, .070, 'azul', 0, Mb); garrafa(-.30, -.98, .085, .070, 'azul', 0, aqui(0, 0, 0) @ aqui(-.30, -.98, .085, 0, 82, 30) @ aqui(.30, .98, -.085))
    g = G_('creme', 'prato_m'); g.caixa((.44, .27, .035), (.04, -.42, z + .018), M=Mb); g.fim(bevel=.012); g = G_('manteiga', 'manteiga'); g.caixa((.30, .17, .13), (.0, -.42, z + .10), M=Mb); g.caixa((.045, .17, .125), (.185, -.42, z + .090), (0, 16, 0), M=Mb); g.fim(bevel=.02); polida('manteiga'); g = G_('manteiga2', 'cachinho'); g.bola(.045, (-.0, -.42, z + .175), (1.2, .8, .6), M=Mb, irr=0); g.fim()
    rachado or acende('relogio')
    # berco da batedeira
    x, y, h = EIXO_B; Mc = Matrix() if not rachado else aqui(x, y, 0, 0, 6, 0) @ aqui(-x, -y, 0); g = G_('madeira', 'cavalete')
    for s in (-1, 1): g.membro((x + s * .37, y - .25, .0), (x + s * .37, y, h), .050, segs=6, M=Mc); (rachado and s > 0) or g.membro((x + s * .37, y + .25, .0), (x + s * .37, y, h), .050, segs=6, M=Mc)
    g.membro((x - .37, y - .19, .17), (x + .37, y - .19, .17), .036, segs=5, M=Mc); ov = g.fim(); g = G_('azul', 'mancais'); [g.bola(.075, (x + s * .37, y, h), (.7, 1, 1), M=Mc, irr=0) for s in (-1, 1)]; g.fim()
    if rachado: g = G_('madeira', 'perna_caida'); g.membro((x + .10, y + .34, .06), (x + .50, y + .46, .07), .050, segs=6); g.fim()
    # latoes na entrada
    if not rachado: latao(-1.14, -1.02, .17); latao(-.74, -1.16, .15, 0, 'azul_claro'); latao(1.16, .32, .15)
    else: secar(latao(-1.14, -1.02, .17), .3); secar(latao(0, 0, .15, 0, 'azul_claro', aqui(-.62, -1.00, .16, 88, 0, 24)), .35); g = G_('leite', 'poca'); g.bola(.24, (-.42, -.78, .034), (1.3, .7, .10), irr=.12); g.fim(bevel=0); polida('poca')
    if rachado:
        for o, k in ((ob, .34), (ot, .40), (og, .34), (oc, .3), (om, .30), (omp, .34), (ov, .30)): secar(o, k)
        bt = arvore_bvh([ot]); fr = lambda x, z: (lambda q: (tuple(q[0] + q[1] * .02), tuple(q[1])))(raio(bt, (x, 0, z), (0, 1, 0))); trinca([fr(-1.00, 1.06), fr(-.92, .96), fr(-.96, .88), fr(-.84, .80), fr(-.86, .70)], .060); trinca([fr(-.52, 1.06), fr(-.46, .97), fr(-.50, .89)], .045); cima = lambda x, y: (tuple(Mb @ V((x, y, z + .004))), (0, 0, 1)); trinca([cima(-.40, -.17), cima(-.30, -.30), cima(-.36, -.44), cima(-.24, -.62)], .048); remendo((-.98, .505, .60), 270, -6, .22)
        al = lambda x, z: (lambda q: (tuple(q[0] + q[1] * .02), tuple(q[1])))(raio(bg, (x, 0, z), (0, 1, 0))); trinca([al(.90, 1.26), al(.82, 1.14), al(.90, 1.06), al(.80, .94), al(.84, .84)], .060); trinca([al(.82, .22), al(.90, .32), al(.84, .40)], .040); g = G_('leite', 'poca2'); g.bola(.26, (.84, .50, .034), (1.3, .62, .10), irr=.12); g.fim(bevel=0); polida('poca2')


def leiteria_batedeira():
    """Barril de fazer manteiga, com a manivela. Origem no eixo: gira em X."""
    M = aqui(-.27, 0, 0, 0, 90, 0); gira([(0, 0), (.20, 0), (.215, .02), (.262, .15), (.275, .27), (.262, .39), (.215, .52), (.20, .54), (0, .54)], 'madeira2', M, 12, 'barril', 46, listras='tabua'); [gira([(r1, a), (r2, a + .055)], 'ouro', M, 12, 'aro', 60) for a, r1, r2 in ((.055, .240, .256), (.43, .256, .240))]; polida('aro')
    g = G_('azul', 'tampa_barril'); g.caixa((.20, .15, .06), (0, 0, .275)); g.fim(bevel=.02); g = G_('ouro', 'fecho'); g.bola(.035, (0, 0, .315), irr=0); g.fim(); g = G_('metal2', 'manivela'); g.membro((.26, 0, 0), (.47, 0, 0), .030, segs=5); g.membro((.47, 0, 0), (.47, 0, -.20), .028, segs=5); g.fim(); g = G_('azul', 'punho'); g.membro((.46, 0, -.20), (.585, 0, -.20), .040, segs=6); g.fim(); g = G_('metal2', 'ponta_eixo'); g.membro((-.26, 0, 0), (-.40, 0, 0), .030, segs=5); g.fim()


# ------------------------------------------------------------------ fiacao
EIXO_R, RAIO_R = (-.34, -.42, .74), .50      # a roda da roca


def meada(p, cor_, alto=.62, r=.115):
    """Meada pendurada: um laco comprido e gordo, torcido, com o amarrilho na cor clara."""
    x, y, z = p; k = [(0, -1), (-.62, -.88), (-.92, -.66), (-1.0, -.42), (-.95, -.18), (-.60, -.03), (0, .015), (.60, -.03), (.95, -.18), (1.0, -.42), (.92, -.66), (.62, -.88), (0, -1)]; tubo([V((x + r * a, y - .03 * (abs(b) > .3), z + b * alto + .03)) for a, b in k], [.070, .076, .076, .074, .070, .066, .062, .066, .070, .074, .076, .076, .070], cor_, 5, 'meada'); bolinhas(cor_, [((x, y - .03, z + .03 - alto), .072)], 'meada'); tubo([V((x + a * .175, y - .062 - .03 * (a == 0), z - alto * .60)) for a in (-1, 0, 1)], .034, 'la' if cor_ != 'la' else 'azul', 4, 'amarrilho')


def cesto(x, y, r, alto, itens, cor_='tabua2', M=None):
    """Cesto de vime com novelos. itens = [(dx, dy, dz, raio, cor, cor do fio)]."""
    X = (M or Matrix()) @ aqui(x, y, 0); gira([(0, .02), (r * .74, 0), (r * .92, alto * .5), (r, alto), (r * 1.06, alto * 1.04), (r * .92, alto * 1.08), (r * .84, alto * .7), (0, alto * .66)], cor_, X, 11, 'cesto', 50); gira([(r * .90, alto * .34), (r * .97, alto * .44), (r * .96, alto * .56)], 'ninho', X, 11, 'trama', 60); [novelo(q, X @ V((a, b, c)), k, f, 2, giro=30 * i) for i, (a, b, c, q, k, f) in enumerate(itens)]; return achar('cesto')


def fiacao(rachado=False):
    """Roca de roda grande virada para quem ve, varal de meada colorida no fundo, a la branca chegando de um lado e os cestos de novelo do outro."""
    ladrilho(1.455, seme=8, faixa=.90); E = Matrix() if not rachado else aqui(.2, 1.0, 0, 0, 0, 0)
    # varal
    Y = 1.02; H = 1.62; q = G_('azul', 'varal'); alto = lambda x: H - .02 * math.cos(x * 2)
    if not rachado: q.membro((-1.26, Y, 0), (-1.22, Y, H + .10), .068, .058, segs=7); q.membro((1.26, Y, 0), (1.22, Y, H + .10), .068, .058, segs=7); q.membro((-1.34, Y, H), (1.34, Y, H), .050, segs=7)
    else: q.membro((-1.26, Y, 0), (-1.22, Y, H + .10), .068, .058, segs=7); q.membro((1.26, Y, 0), (1.25, Y, .74), .068, .062, segs=7); q.membro((-1.30, Y, H - .02), (1.10, Y - .22, .60), .050, segs=7); q.membro((1.02, Y - .34, .07), (.42, Y - .52, .06), .060, segs=7)
    ov = q.fim(); b = G_('luz_quente' if not rachado else 'seca', 'bolas_varal'); [b.bola(.090, (s * 1.22, Y, H + .17), irr=0) for s in ((-1, 1) if not rachado else (-1,))]; b.fim(); rachado or acende('bolas_varal'); cs = ('la_rosa', 'pano2', 'la', 'la_verde', 'la_roxa')
    if not rachado: [meada((x, Y - .02, H + .02), k, l) for x, k, l in zip((-.92, -.46, 0, .46, .92), cs, (.74, .66, .78, .64, .74))]
    else: [meada((x, Y - .02 - .02 * i, H - .04 - (x + 1.3) * .43), k, l) for i, (x, k, l) in enumerate(((-.92, 'la_rosa', .74), (-.40, 'pano2', .66)))]; tubo([(-.10 + .16 * math.cos(a) * 2.0, .58 + .20 * math.sin(a), .085 + .012 * math.sin(3 * a)) for a in np.linspace(0, 2 * math.pi, 11)], .062, 'pano1', 6, 'meada_caida')
    # roca: banco inclinado, pes torneados, os dois postes da roda e a cabeca com o carretel
    x, y, h = EIXO_R; K = Matrix() if not rachado else aqui(x, y, 0, 0, -5, 0) @ aqui(-x, -y, 0); g = G_('tabua', 'banco_roca'); g.caixa((1.16, .24, .09), (x + .24, y, .34), (0, -7, 0), M=K); ob = g.fim(bevel=.03); g = G_('madeira', 'pes_roca'); [g.membro((a, y + b, .0), (a + (.10 if a < x + .2 else -.08), y + b * .4, c), .045, .038, segs=6, M=K) for a, b, c in ((x - .36, -.22, .28), (x - .36, .22, .28), (x + .82, -.20, .40), (x + .82, .20, .40))]; [g.membro((x + s * 0, y + s * .125, .32), (x, y + s * .125, h + .06), .042, segs=6, M=K) for s in (-1, 1)]; op = g.fim()
    cx = x + .72; g = G_('azul', 'cabeca_roca'); [g.membro((cx, y + s * .12, .40), (cx, y + s * .12, .86), .040, segs=6, M=K) for s in (-1, 1)]; g.caixa((.13, .36, .08), (cx, y, .46), M=K); g.fim(bevel=.015); g = G_('ouro', 'pontas_roca'); [g.bola(.052, (cx, y + s * .12, .90), M=K, irr=0) for s in (-1, 1)]; g.fim()
    g = G_('madeira2', 'carretel'); [g.cone(.095, .095, .03, (cx, y + s * .075 - s * .012, .74), (90, 0, 0), segs=9, M=K) for s in (-1, 1)]; g.fim(bevel=.008); g = G_('la_rosa', 'fio_carretel'); g.cone(.072, .072, .11, (cx, y + .055, .74), (90, 0, 0), segs=9, M=K); g.fim(bevel=.01)
    if not rachado:
        # correia da roda ao carretel, e o fio que vem da la
        for s in (1, -1): tubo([V((x + .10, y - .02, h + s * RAIO_R * .985)), V((cx - .02, y - .02, .74 + s * .088))], .012, 'la', 4, 'correia')
        # roca de mao com a la branca na ponta
        g = G_('madeira', 'haste'); g.membro((x + .98, y, .30), (x + 1.02, y, 1.02), .030, segs=5); g.fim(); mole('la_bruta', 'la', lambda g: [g.bola(r, (x + 1.02 + a, y + b, c), irr=0) for a, b, c, r in ((0, 0, 1.06, .14), (.06, .02, 1.20, .11), (-.06, -.02, 1.18, .11))], 90, .04); tubo([(x + .98, y - .02, 1.02), (x + .88, y - .03, .84), (cx + .02, y - .02, .75)], .014, 'la', 4, 'fiapo')
    g = G_('azul', 'pedal'); g.caixa((.34, .20, .045), (x - .02, y - .06, .10), (0, 6, 0), M=K); g.fim(bevel=.015)
    if rachado:      # a roda quebrou: ficou o meio aro no eixo e o resto encostado
        for a0, a1, D in ((-10, 200, K @ aqui(x, y, h)), (20, 130, aqui(.42, -.90, .10, 78, 0, 30))): tubo([D @ V((RAIO_R * math.cos(R(a)), 0, RAIO_R * math.sin(R(a)))) for a in np.linspace(a0, a1, 9)], .052, 'madeira2', 6, 'aro_quebrado', True); secar(achar('aro_quebrado'), .3)
        g = G_('tabua', 'raios_quebrados'); [g.membro((0, 0, 0), (l * math.cos(R(a)), 0, l * math.sin(R(a))), .026, segs=4, M=K @ aqui(x, y, h)) for a, l in ((30, .47), (90, .47), (150, .47), (200, .22), (-20, .26))]; g.fim(bevel=0)
    # mesa de cardar: la bruta, escovas
    Mc = Matrix() if not rachado else aqui(1.0, -.2, 0, 0, 4, 6) @ aqui(-1.0, .2, 0); om, omp = mesa(1.04, -.30, .62, .52, .52, M=Mc)
    if not rachado: mole('monte_la', 'la', lambda g: [g.bola(r, (1.04 + a, -.24 + b, .52 + c), (1, 1, .85), irr=0) for a, b, c, r in ((-.12, .06, .07, .125), (.11, .07, .07, .13), (0, -.03, .07, .11), (0, .08, .14, .10))], 130, .045)
    [(lambda X: (placa('madeira2', quadro(.20, .13, .02), X, .015, .03, .012, nome='carda'), tubo([X @ V((0, 0, .06)), X @ V((0, 0, .20))], .020, 'madeira', 5, 'cabo_carda', True)))(Mc @ aqui(a, -.46, .545, -90, 0, g_)) for a, g_ in ((.90, 18), (1.18, -14))]
    # cestos
    if not rachado: cesto(-1.02, -1.00, .27, .28, ((-.10, -.05, .31, .150, 'la_verde', 'pano4'), (.12, -.04, .30, .140, 'pano2', 'doce'), (.0, .11, .34, .145, 'pano1', 'azul2'))); cesto(.62, -1.12, .21, .22, ((-.06, -.03, .25, .125, 'la_rosa', 'pano4'), (.09, .03, .24, .110, 'la_roxa', 'pano4')))
    else: secar(cesto(-1.02, -1.00, .27, .28, ((-.02, .0, .28, .150, 'la_verde', 'pano4'),)), .3); novelo(.13, (-.52, -1.14, .13), 'pano2', 'doce', 2, giro=40); tubo([(-.52, -1.26, .03), (-.30, -1.34, .035), (-.12, -1.22, .035), (.10, -1.30, .035)], .016, 'pano2', 4, 'fio_solto', True)
    if rachado:
        for o, k in ((ov, .34), (ob, .32), (op, .32), (om, .3), (omp, .34)): secar(o, k)
        c = lambda a, b: (tuple(Mc @ V((a, b, .524))), (0, 0, 1)); trinca([c(.86, -.06), c(.94, -.18), c(.90, -.28), c(1.04, -.40), c(1.02, -.54)], .050); remendo((-1.24, Y - .07, .86), 270, 10, .20); trinca([((-1.26, Y - .066, .30), (0, -1, 0)), ((-1.22, Y - .070, .42), (0, -1, 0)), ((-1.27, Y - .066, .52), (0, -1, 0)), ((-1.22, Y - .066, .64), (0, -1, 0))], .040)


def fiacao_roda():
    """A roda da roca. Origem no eixo: gira em Z (o eixo aponta para quem ve)."""
    n = 18; pts = lambda r: [V((r * math.cos(a), 0, r * math.sin(a))) for a in np.linspace(0, 2 * math.pi, n + 1)]; tubo(pts(RAIO_R), .052, 'madeira2', 6, 'aro'); tubo([p + V((0, -.052, 0)) for p in pts(RAIO_R)], .014, 'azul', 3, 'friso_aro')
    g = G_('tabua', 'raios'); [g.membro((.07 * math.cos(a), 0, .07 * math.sin(a)), (RAIO_R * .97 * math.cos(a), 0, RAIO_R * .97 * math.sin(a)), .024, segs=4) for a in np.arange(8) * math.pi / 4]; g.fim(bevel=0); g = G_('azul', 'cubo'); g.cone(.095, .085, .15, (0, .075, 0), (90, 0, 0), segs=9); g.fim(bevel=.015); g = G_('ouro', 'pino'); g.bola(.045, (0, -.09, 0), irr=0); g.fim()


# ------------------------------------------------------------------ escrever
G2 = dict(GRANDE); G2.update(aresta=1.3)
PECAS = {'Granja': (granja, 2000, G2, .40, 'chao'), 'Granja_prato': (granja_prato, 300, LEVE, .2, 'eixo'), 'Granja_rachada': (lambda: granja(True), 2000, G2, .40, 'chao'),
         'Leiteria': (leiteria, 2800, G2, .45, 'chao'), 'Leiteria_batedeira': (leiteria_batedeira, 420, LEVE, .2, 'eixo'), 'Leiteria_rachada': (lambda: leiteria(True), 2800, G2, .45, 'chao'),
         'Fiacao': (fiacao, 2800, G2, .45, 'chao'), 'Fiacao_roda': (fiacao_roda, 520, LEVE, .2, 'eixo'), 'Fiacao_rachada': (lambda: fiacao(True), 2800, G2, .45, 'chao')}


def pontos(saida=SAIDA):
    """Em metros da Godot, a partir da origem do lote. `lugares`: onde cada pessoa da familia fica em pe, na ordem em que chegam (a dona primeiro), e o giro em Y em
    radianos (0 = de frente para a camera). `gira`: em que eixo da Godot a parte que mexe roda. `luz`: o que acende de noite."""
    olha = lambda x, y, a: dict(onde=gd((x, y, N_PARADO)), giro=round(R(a), 3))
    d = {'Granja': dict(prato=gd((*PRATO_G, MESA_G + .05)), gira='y', pronto=gd((0, .72, 1.95)), fumaca=gd((-.04, -.5, .95)), luz=[gd((-.04, -.53, .85))], lugares=[olha(.02, .08, 0), olha(-.70, .17, 160), olha(.66, .06, -20), olha(-.54, -.36, 60)]),
         'Leiteria': dict(batedeira=gd(EIXO_B), gira='x', pronto=gd((.82, .92, 2.10)), fumaca=gd((-.69, .9, 1.35)), luz=[gd((-.32, .48, .86))], lugares=[olha(-.22, .20, 0), olha(.86, .06, 0), olha(-1.12, -.36, 90), olha(.12, -1.08, 200)]),
         'Fiacao': dict(roda=gd(EIXO_R), gira='z', pronto=gd((0, 1.0, 2.05)), fumaca=gd((0, .9, 1.7)), luz=[gd((-1.22, 1.0, 1.79)), gd((1.22, 1.0, 1.79))], lugares=[olha(-.30, .20, 0), olha(1.02, .30, 0), olha(-1.12, -.30, 90), olha(.10, -1.06, 210)])}
    escrever_json(os.path.join(saida, 'trabalho.json'), d); return d


def principal():
    quais, saida = argumentos(); comecar(); B.E.cores.update(CORES, vidro_claro='#CDEBF2', luz_quente='#FFF0B8'); g = glb.Glb(); escrever_pecas(g, PECAS, quais)
    arq = os.path.join(saida, 'trabalho.glb'); g.salvar(arq + '.tmp'); os.replace(arq + '.tmp', arq); pontos(saida); print('trabalho.glb', os.path.getsize(arq) // 1024, 'KB')


if __name__ == '__main__': principal()
