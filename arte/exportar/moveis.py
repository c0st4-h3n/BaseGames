"""Moveis da casa (moveis.glb; pontos no enfeites.json). Mesmo jeito e mesmos ajudantes de enfeites.py.

Frente = -Y do Blender. `parede` (quadros e relogio): costas em y = +.48, na altura da parede.
Uso: python moveis.py [--saida PASTA] [Nome Nome*]
"""
from enfeites import *
from enfeites import P_, V, R

COSTAS = .48


def grade(X, Y, z, cor_de, M=None, estufa=.018, nome='grade'):
    """Pano de retalho: uma almofadinha por casa. `z(x, y)` = altura; `cor_de(i, j)` = cor."""
    for i in range(len(X) - 1):
        for j in range(len(Y) - 1):
            q = [V((x, y, z(x, y))) if not isinstance(z(x, y), tuple) else V(z(x, y)) for x, y in ((X[i], Y[j]), (X[i + 1], Y[j]), (X[i + 1], Y[j + 1]), (X[i], Y[j + 1]))]; n = (q[2] - q[0]).cross(q[3] - q[1]).normalized(); leque(q, sum(q, V((0, 0, 0))) / 4 + n * estufa, cor_de(i, j), nome, M, suave=50)


def pes(m, xs, ys, h, r=.030, cor_='madeira2'): [palito([(x * 1.03, y * 1.03, -.005), (x, y, h)], r * .8, r, cor_, 6, ponta=False) for x in xs for y in ys]


def travesseiro(M, w, d, h, c, afunda=.4):
    """Almofada com um amassado no meio."""
    b = [(-w, -d), (-w * .5, -d * .90), (w * .5, -d * .90), (w, -d), (w * .92, 0), (w, d), (w * .5, d * .90), (-w * .5, d * .90), (-w, d), (-w * .92, 0)]; k = len(b); v = [(x, y, h * .35) for x, y in b] + [(x * .72, y * .66, h) for x, y in b] + [(x * .5, y * .5, 0) for x, y in b] + [(0, 0, h * (1 - afunda))]
    malha(v, [t for i in range(k) for j in [(i + 1) % k] for t in ((i, j, k + j), (i, k + j, k + i), (2 * k + i, 2 * k + j, j), (2 * k + i, j, i), (k + i, k + j, 3 * k))], c, 'travesseiro', M, 70)


def ursinho(M, c='couro', c2='grao'):
    """So o que aparece: cabeca, orelha e as duas patinhas."""
    bolota((0, 0, 0), .085, c, (1.08, .95, 1), M); grao((0, -.070, -.018), .042, c2, (1.1, .8, .85), M); grao((0, -.105, -.004), .016, 'olho', (1.2, .7, .8), M)
    for s in (-1, 1): grao((s * .066, .005, .066), .036, c, (1, .6, 1), M); grao((s * .036, -.072, .026), .012, 'olho', M=M)


def cama(m):
    """Colcha de retalho, travesseiro amassado e um urso que chegou primeiro."""
    g = m('madeira2', .025); g.caixa((.90, .075, .44), (0, .435, .36), (0, 0, 1), (.90, 1)).caixa((.90, .065, .20), (0, -.435, .21)); m('madeira', .02).caixa((.84, .86, .10), (0, 0, .17)); m('madeira', 0).membro((-.40, .435, .60), (.40, .435, .60), .040, segs=7)
    for s in (-1, 1): [g.membro((s * .43, y, -.01), (s * .43, y, h), .042, .038, segs=7) for y, h in ((.435, .66), (-.435, .33))]; m('ouro', 0).bola(.048, (s * .43, .435, .70), irr=0)
    m('leite', .04).caixa((.82, .84, .14), (0, .005, .27)); m.fim(); X = [-.445, -.42, -.215, 0, .215, .42, .445]; Y = [-.40, -.19, .0, .17]
    grade(X, Y, lambda x, y: .185 if abs(x) > .43 else .345 + .022 * math.cos(x * 3.2) + .010 * math.sin(y * 9 + x * 6), lambda i, j: ('tinge', 'leite', 'tinge2', 'amarelo', 'tinge', 'petala')[(i * 2 + j * 3) % 6], estufa=.024)
    malha([(-.45, .165, .20), (-.425, .165, .372), (0, .165, .392), (.425, .165, .372), (.45, .165, .20), (.45, .245, .20), (.425, .245, .365), (0, .245, .385), (-.425, .245, .365), (-.45, .245, .20)], [(0, 1, 8), (0, 8, 9), (1, 2, 7), (1, 7, 8), (2, 3, 6), (2, 6, 7), (3, 4, 5), (3, 5, 6)], 'tinge', 'dobra', suave=40, tons=None, dupla=True)
    travesseiro(onde((-.19, .325, .345), 14, 0, 4), .185, .105, .085, 'leite'); U = onde((.20, .315, .445), -22, 0, -14, 1.1); ursinho(U); [grao((.20 + s * .085, .20, .400), .036, 'couro', (1, 1.3, .8)) for s in (-1, 1)]


def guarda_roupa(m):
    """A porta nao fecha porque a manga quer sair."""
    y = .17; c = m('tinge', .025); c.caixa((.84, .06, 1.12), (0, y + .23, .66)).caixa((.06, .50, 1.12), (-.39, y, .66)).caixa((.06, .50, 1.12), (.39, y, .66)).caixa((.84, .50, .06), (0, y, .13)); t = m('madeira2', .025); t.caixa((.92, .58, .075), (0, y - .01, 1.245)); t.caixa((.88, .54, .06), (0, y, .085))
    for x in (-.36, .36): m('madeira2', 0).bola(.050, (x, y - .20, .035), irr=0).bola(.050, (x, y + .20, .035), irr=0)
    leque([(-.36, y - .14, .16), (.36, y - .14, .16), (.36, y - .14, 1.20), (-.36, y - .14, 1.20)], (0, y - .13, .7), 'carvao', 'escuro')
    for s, giro in ((-1, 0), (1, 24)):      # portas
        D = onde((s * .405, y - .255, .66), 0, 0, giro) @ onde((-s * .200, 0, 0)); m('tinge', .02, f'porta{s}').caixa((.395, .045, 1.02), (0, 0, 0), M=D)
        if s > 0: [placa((.275, .40, .018), 'tinge2', D @ onde((0, -.020, z), 90), .5) for z in (.245, -.245)]
        m('ouro', 0).bola(.030, (-s * .155, -.045, .0), irr=0, M=D)
    E_ = onde((-.205, y - .278, .72), 90); b = [(.115 * math.cos(w), .30 * math.sin(w), .0) for w in np.arange(12) * math.pi / 6]; leque([(x * 1.18, z * 1.08, .0) for x, z, _ in b], (0, 0, .012), 'ouro', 'moldura', E_); leque([(x, z, .013) for x, z, _ in b], (0, 0, .016), 'vidro_claro', 'espelho', E_)
    malha([(-.05, .13, .017), (-.02, .16, .017), (-.07, .02, .017), (-.09, .0, .017)], [(0, 2, 1), (0, 3, 2)], 'leite', 'brilho', E_); m.fim()
    q = [(.02, y - .24, .78), (-.01, y - .335, .72), (.0, y - .365, .55), (.03, y - .350, .40)]      # manga listrada
    for i in range(3): a, b_ = V(q[i]), V(q[i + 1]); h = (a + b_) / 2; a = a - (b_ - a) * .10; palito([a, h], .058 + .006 * i, .061 + .006 * i, 'leite', 6, ponta=False); palito([h - (b_ - a) * .04, b_], .062 + .006 * i, .066 + .006 * i, 'rubro', 6, ponta=i == 2)
    H = onde((-.17, y, 1.283)); m('petala', .02).cone(.165, .165, .13, (0, 0, .065), segs=11, M=H).cone(.180, .180, .045, (0, 0, .14), segs=11, M=H); m.fim(); aro((0, 0, .06), .168, .168, .03, 'leite', 11, .003, H); W_ = onde((.21, y - .02, 1.283), 0, 0, 0); m('palha', .012).torno([(0, 0), (.175, -.002), (.180, .018), (.105, .035), (.090, .115), (0, .130)], segs=11, M=W_); aro((0, 0, .050), .103, .098, .038, 'azul', 11, .004, W_)


def mesa_jantar(m):
    """Toalha xadrez e uma pizza que ja nao esta inteira. Ninguem viu nada."""
    X = [-.47, -.45, -.225, 0, .225, .45, .47]; Y = [-.36, -.34, -.115, .115, .34, .36]; z = lambda x, y: (x * (1.0 + .015 * math.sin(y * 20)), y, .31 + .02 * math.sin(x * 15 + y * 11)) if abs(x) > .46 or abs(y) > .35 else (x, y, .470)
    grade(X, Y, z, lambda i, j: 'tinge' if (i + j) % 2 else 'leite', estufa=.004); pes(m, (-.36, .36), (-.26, .26), .46, .042); T_ = onde((-.03, -.01, .474), 0, 0, 8)
    m('casca', .012).cone(.240, .240, .030, (0, 0, .015), segs=14, M=T_); m('casca', .012).caixa((.16, .075, .028), (.30, 0, .015), M=T_); m.fim(); n = 15; a = [R(300) + R(318) * i / n for i in range(n + 1)]; P2 = lambda r, h: [(r * math.cos(w), r * math.sin(w), h) for w in a]
    v = P2(.222, .030) + P2(.226, .060) + P2(.190, .066) + P2(.183, .052) + [(0, 0, .055), (0, 0, .030)]; k = n + 1; malha(v[:3 * k + k], [t for q in range(3) for i in range(n) for t in ((q * k + i, q * k + i + 1, q * k + k + i + 1), (q * k + i, q * k + k + i + 1, q * k + k + i))], 'casca_pao', 'borda', T_, 60); malha(v, [(3 * k + i, 3 * k + i + 1, 4 * k) for i in range(n)], 'amarelo', 'queijo', T_); malha(v, [(4 * k + 1, 0, 3 * k), (4 * k + 1, 3 * k, 4 * k), (4 * k + 1, 4 * k, 3 * k + n), (4 * k + 1, 3 * k + n, n), (0, k, 2 * k), (0, 2 * k, 3 * k), (n, 3 * k + n, 2 * k + n), (n, 2 * k + n, k + n)], 'casca_pao', 'corte', T_, 30)
    for w, r in ((20, .11), (75, .13), (130, .10), (185, .13), (235, .11)): x, y_, _ = polar(r, w); leque([(x + .036 * math.cos(g), y_ + .036 * math.sin(g), .056) for g in np.arange(7) * 2 * math.pi / 7], (x, y_, .068), 'rubro', 'calabresa', T_)
    for w, r in ((48, .07), (100, .06), (160, .15), (212, .06), (258, .15)): x, y_, _ = polar(r, w); leque([(x - .024, y_ - .006, .058), (x + .006, y_ - .016, .058), (x + .026, y_ + .006, .058), (x - .004, y_ + .014, .058)], (x, y_, .068), 'mata', 'manjericao', T_)
    for x, y_ in ((-.35, -.24), (.33, .22)): D = onde((x, y_, .474)); anel(((.045, 0), (.085, .020), (.078, .022), (.040, .008)), 'leite', 10, D); disco(.045, .008, 'leite', 8, D)
    grao((-.36, -.24, .488), .016, 'casca_pao'); grao((-.335, -.225, .486), .011, 'casca_pao'); C = onde((.345, -.22, .474)); anel(((.036, 0), (.046, .115), (.038, .115), (.034, .080)), 'vidro_claro', 8, C); disco(.036, .085, 'laranja', 8, C); palito([(.0, .0, .08), (.025, .0, .175)], .008, .008, 'rubro', 3, C)


def cadeira(m):
    """Quatro pernas: tres iguais e uma com um livro embaixo."""
    G_ = onde((0, 0, 0), 0, 1.5)
    for x, y, z0 in ((-.20, -.19, -.005), (.20, -.19, .060), (-.20, .20, -.005), (.20, .20, -.005)): m('madeira2', 0).membro((x * 1.10, y * 1.10, z0), (x, y, .40), .030, .036, segs=7)
    m('madeira2', .03).caixa((.50, .48, .060), (0, 0, .415), (0, 0, 0), M=G_)
    for s in (-1, 1): m('madeira2', 0).membro((s * .205, .205, .42), (s * .215, .285, .97), .034, .030, segs=7, M=G_)
    t = m('tinge', .03); t.caixa((.52, .050, .17), (0, .272, .885), (-8, 0, 0), M=G_); [m('madeira2', .012).caixa((.055, .030, .34), (x, .238, .62), (-8, 0, 0), M=G_) for x in (-.10, 0, .10)]; palito([(-.20, -.19, .20), (.20, -.19, .20)], .020, .020, 'madeira', 5, ponta=False); m.fim(); coracao_chato(G_ @ onde((0, .243, .885), 82), .052, 'leite', .012)
    travesseiro(G_ @ onde((0, -.005, .440)), .215, .205, .085, 'tinge', .45); grao((0, -.005, .492), .024, 'leite', (1, 1, .6), G_)
    for s in (-1, 1): palito([(s * .19, .19, .47), (s * .245, .225, .45), (s * .250, .215, .37)], .011, .008, 'leite', 3, G_); palito([(s * .19, .19, .47), (s * .225, .255, .46), (s * .270, .270, .39)], .011, .008, 'leite', 3, G_)
    L = onde((.225, -.215, 0), 0, 0, 16); placa((.17, .22, .060), 'azul', L, .12); placa((.02, .19, .036), 'leite', L @ onde((.080, 0, .012)), .1)


def sofa(m):
    """O lado esquerdo e o preferido: ja tem o formato de alguem."""
    y = .06; c = m('tinge', .045); c.caixa((.90, .20, .60), (0, y + .28, .37), (-7, 0, 0)).caixa((.90, .66, .20), (0, y - .02, .17)); a = m('tinge', 0, 'braco')
    for s in (-1, 1): c.caixa((.13, .64, .34), (s * .405, y - .04, .28)); a.membro((s * .405, y - .37, .46), (s * .405, y + .24, .47), .090, segs=10); leque([(s * .405 + .062 * math.cos(w), y - .455, .46 + .062 * math.sin(w)) for w in np.arange(9) * 2 * math.pi / 9], (s * .405, y - .470, .46), 'tinge2', 'rolo')
    for x in (-.36, .36): m('madeira', 0).cone(.040, .028, .09, (x, y - .29, .04), (180, 0, 0), segs=7)
    m.fim(); travesseiro(onde((-.170, y - .10, .270)), .178, .275, .155, 'tinge', .75); travesseiro(onde((.170, y - .10, .270)), .178, .275, .155, 'tinge', -.10); [travesseiro(onde((s * .170, y + .185, .54), 78, 0, 0), .172, .155, .10, 'tinge2', .15) for s in (-1, 1)]
    M = onde((.185, y + .075, .515), 66, 0, 0) @ Matrix.Rotation(R(-12), 4, 'Z'); travesseiro(M, .130, .125, .085, 'leite', -.1); coracao_chato(M @ onde((0, 0, .095)), .062, 'rubro')
    [grao((x, yy, .015), r, 'leite') for x, yy, r in ((-.05, -.42, .020), (.02, -.44, .016), (.10, -.41, .018))]; B_ = onde((.23, -.385, 0), 0, 0, 12); anel(((.055, 0), (.078, .105), (.066, .105), (.056, .07)), 'leite', 8, B_, tons=(1, .60)); [grao((.045 * math.cos(w), .045 * math.sin(w), .100 + .012 * (i % 2)), .034, 'leite' if i % 2 else 'casca_queijo', M=B_) for i, w in enumerate(np.arange(5) * 1.256)]


def tapete_redondo(m):
    """De croche. Alguem pisou descalco, como mandava o texto."""
    n = 18; F = lambda r, z, pt=0., k=n: [((r + pt * (i % 2)) * math.cos(w), (r + pt * (i % 2)) * math.sin(w), z) for i, w in enumerate(np.arange(k) * 2 * math.pi / k)]
    for r0, r1, c, z0, z1, pt in ((.475, .405, 'leite', -.004, .026, -.035), (.415, .295, 'tinge', .024, .030, 0), (.300, .205, 'leite', .029, .034, 0), (.210, .115, 'tinge2', .033, .038, 0)): v = F(r0, z0, pt) + F(r1, z1); malha(v, [t for i in range(n) for j in [(i + 1) % n] for t in ((i, j, n + j), (i, n + j, n + i))], c, 'volta', tons=[1 if (i // 2) % 2 else .93 for i in range(2 * n)])
    leque(F(.122, .037), (0, 0, .046), 'tinge', 'meio')
    for i in range(9): x, y, _ = polar(.355, 40 * i + 10); leque([(x + .026 * math.cos(w), y + .026 * math.sin(w), .029) for w in np.arange(5) * 2 * math.pi / 5], (x, y, .036), 'leite', 'pontinho')
    for x, y, a in ((.075, -.225, 12), (.225, -.120, 4)):      # pegada
        M = onde((x, y, .0385), 0, 0, a); leque([(.040 * math.cos(w) * (1 + .22 * math.sin(w)), .070 * math.sin(w), 0) for w in np.arange(8) * math.pi / 4], (0, 0, .002), 'tinge3', 'pe', M); [leque([(dx + g * math.cos(w), dy + g * math.sin(w), 0) for w in np.arange(5) * 2 * math.pi / 5], (dx, dy, .002), 'tinge3', 'dedo', M) for dx, dy, g in ((-.036, .088, .017), (-.008, .102, .014), (.018, .097, .012), (.040, .082, .011))]


def tapete_listrado(m):
    """Comprido, com franja, e uma ponta que sempre enrola."""
    N = 11; X = np.linspace(-.44, .44, N + 1); Y = (-.27, -.255, 0, .255, .27)
    def z(x, y):
        k = max(0, (x - .26) / .18) * max(0, (-y - .06) / .21); return (x - .10 * k, y + .055 * k, (.0 if abs(y) > .26 else .024 + .004 * math.sin(x * 21)) + .085 * k ** 1.3)
    for i in range(N): v = [z(X[i + a], y) for a in (0, 1) for y in Y]; malha(v, [t for j in range(4) for t in ((j, 5 + j, 6 + j), (j, 6 + j, j + 1))], ('tinge', 'leite', 'tinge2', 'leite', 'tinge', 'amarelo', 'tinge', 'leite', 'tinge2', 'leite', 'tinge')[i], 'listra', suave=60)
    malha([z(.44 - .001, y) for y in Y[:3]] + [z(.28, y) for y in Y[:3]], [(0, 1, 4), (0, 4, 3), (1, 2, 5), (1, 5, 4)][::1], 'tinge3', 'avesso')
    for s in (-1, 1):
        for i in range(9): y = -.245 + .061 * i; a = V(z(s * .44, y)); d = V((s * .050, .010 * math.sin(i * 2.3), -a.z * .6)); w = V((0, .016, 0)); malha([a - w, a + w, a + d + w * .7, a + d - w * .7], [(0, 1, 2), (0, 2, 3)], 'leite', 'franja', dupla=True)


def livro(x, y, z, w, h, d, c, tomba=0., deitado=False):
    M = onde((x, y, z), 0, tomba); g = [(-w / 2, -d / 2, 0), (w / 2, -d / 2, 0), (w / 2, d / 2, 0), (-w / 2, d / 2, 0), (-w / 2, -d / 2, h), (w / 2, -d / 2, h), (w / 2, d / 2, h), (-w / 2, d / 2, h)]; malha(g, [(0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5), (3, 0, 4), (3, 4, 7)], c, 'livro', M, 30); malha(g, [(4, 5, 6), (4, 6, 7)], c if deitado else 'leite', 'paginas', M)
    if not deitado: malha([(-w * .5, -d / 2 - .002, h * .70), (w * .5, -d / 2 - .002, h * .70), (w * .5, -d / 2 - .002, h * .82), (-w * .5, -d / 2 - .002, h * .82)], [(0, 1, 2), (0, 2, 3)], 'leite', 'faixa', M)


def potinho(x, y, z, r, h, c, tampa):
    M = onde((x, y, z)); anel(((r * .92, 0), (r, h * .4), (r * .86, h)), c, 7, M @ onde((0, 0, 0), 0, 0, 13)); anel(((r * 1.02, h), (r * 1.02, h + .030)), tampa, 7, M); leque([(r * 1.02 * math.cos(w), r * 1.02 * math.sin(w), h + .030) for w in np.arange(7) * 2 * math.pi / 7], (0, 0, h + .042), tampa, 'tampa', M); malha([(-r * .55, -r * 1.02, h * .24), (r * .55, -r * 1.02, h * .24), (r * .55, -r * 1.0, h * .68), (-r * .55, -r * 1.0, h * .68)], [(0, 1, 2), (0, 2, 3)], 'leite', 'rotulo', M)


def estante(m):
    """Livro, potinho, uma planta que cresceu demais e um gato que era para ser enfeite."""
    y = .24; c = m('tinge', .022)
    for s in (-1, 1): c.caixa((.055, .38, 1.16), (s * .420, y, .58))
    m('tinge2', .01).caixa((.82, .035, 1.10), (0, y + .175, .58))
    c.caixa((.88, .40, .050), (0, y - .005, 1.135)); m.fim(); f = y - .04; [placa((.80, .36, .050), 'tinge', onde((0, y - .005, z - .025)), .28) for z in (.085, .435, .785)]
    for i, (x, w, h, c_, t) in enumerate(((-.355, .055, .235, 'rubro', 0), (-.295, .050, .200, 'amarelo', 0), (-.240, .045, .250, 'azul', 0), (-.180, .055, .215, 'mata', 0), (-.095, .045, .230, 'roxo', -16))): livro(x, f, .810, w, h, .22, c_, t)
    potinho(.110, f, .810, .065, .13, 'rubro', 'leite'); potinho(.285, f - .01, .810, .075, .165, 'amarelo', 'rubro')
    potinho(-.300, f, .460, .070, .15, 'mata2', 'palha'); potinho(-.140, f - .01, .460, .060, .11, 'uva2', 'moeda_luz'); [livro(.20 + .02 * (-1) ** i, f, .460 + .052 * i, .27 - .02 * i, .050, .20, c_, 0, True) for i, c_ in enumerate(('turquesa', 'laranja', 'petala'))]
    for i, (x, w, h, c_, t) in enumerate(((.355, .055, .240, 'turquesa', 0), (.295, .050, .200, 'laranja', 0), (.240, .045, .225, 'noite', 0), (.150, .050, .235, 'petala', 17))): livro(x, f, .110, w, h, .22, c_, t)
    grao((-.265, f - .03, .200), .090, 'rubro'); grao((-.120, f - .06, .175), .065, 'azul'); palito([(-.06, f - .09, .13), (.02, f - .15, .125), (.06, f - .10, .12)], .009, .009, 'azul', 3)
    V_ = onde((-.24, y - .04, 1.160)); anel(((.060, 0), (.085, .095), (.090, .110)), 'vaso', 9, V_); disco(.090, .108, 'terra_media', 8, V_)
    for a, l, h in ((200, .13, .12), (262, .13, .10), (325, .14, .13), (20, .10, .20), (150, .09, .22)): fronde(V_ @ V((0, 0, .105)), a, l, .060, h, .06, 'mata' if a % 20 else 'mata2', 2, .95, .2, dupla=False)
    passarinho(onde((.22, y - .04, 1.160), 0, 0, 24, 1.35), 'azul', 'leite')


def radio(m):
    """Pega duas estacoes: a do Sapo e a do Sapo com chuva."""
    pes(m, (-.27, .27), (-.12, .22), .36, .034); m('madeira2', .03).caixa((.70, .48, .065), (0, .05, .385)); T_ = onde((0, .05, .418), 0, 0, 4); g = m('tinge', .060); g.caixa((.62, .27, .40), (0, 0, .215), M=T_); m('madeira', .012).caixa((.50, .30, .030), (0, 0, .010), M=T_)
    F = T_ @ onde((0, -.137, .215), 90); m.fim()
    b = [(-.145 + .125 * math.cos(w), .125 * math.sin(w), .004) for w in np.arange(12) * math.pi / 6]; leque(b, (-.145, 0, .018), 'leite', 'fala', F); [leque([(-.145 + r * math.cos(a) + .015 * math.cos(w), r * math.sin(a) + .015 * math.sin(w), .021) for w in np.arange(5) * 1.2566], (-.145 + r * math.cos(a), r * math.sin(a), .018), 'casca2', 'furinho', F) for r, k in ((0, 1), (.052, 6), (.092, 8)) for a in np.arange(k) * 2 * math.pi / k + r * 9]
    placa((.235, .115, .014), 'moeda_luz', F @ onde((.140, .070, .0)), .4); [risco([(.050 + .036 * i, .050), (.050 + .036 * i, .070 + .016 * (i % 2))], .010, 'casca2', F @ onde((0, 0, .015))) for i in range(6)]; risco([(.165, .035), (.165, .110)], .014, 'rubro', F @ onde((0, 0, .017)))
    for x in (.080, .200): B_ = F @ onde((x, -.075, 0)); anel(((.046, 0), (.042, .034), (0, .038)), 'leite', 9, B_); risco([(0, .0), (.018, .030)], .012, 'casca2', B_ @ onde((0, 0, .041)))
    palito([(.22, .06, .39), (.30, .06, .82)], .011, .008, 'metal', 4, T_); grao((.302, .06, .835), .022, 'rubro', M=T_); q = [(-.17, 0, .40), (-.16, 0, .475), (.09, 0, .475), (.10, 0, .40)]; palito(q, .018, .018, 'madeira2', 5, T_, False)
    S = T_ @ onde((-.215, -.03, .415), 0, 0, -14); C = onde((.0, .0, 0)); [grao(p, r, 'casca_mel', e, S) for p, r, e in (((0, 0, .028), .046, (1.2, 1, .75)), ((-.026, -.022, .062), .020, (1, 1, 1)), ((.026, -.022, .062), .020, (1, 1, 1)))]; [grao((s * .027, -.040, .066), .009, 'olho', M=S) for s in (-1, 1)]


def radio_nota(m):
    """Colcheia gordinha. Origem no alto-falante: treme em volta dele."""
    M = onde((-.02, -.02, .30), 0, 8); grao((-.055, 0, 0), .050, 'tinge', (1.25, .7, .95), M); grao((.085, 0, .025), .050, 'tinge', (1.25, .7, .95), M); palito([(-.008, 0, .01), (-.008, 0, .185)], .014, .014, 'tinge', 4, M); palito([(.132, 0, .035), (.132, 0, .210)], .014, .014, 'tinge', 4, M); m('tinge', .012).caixa((.175, .034, .050), (.062, 0, .205), (0, -9, 0), M=M); m.fim()
    N = onde((.26, -.02, .16), 0, -14, 0, .72); grao((0, 0, 0), .050, 'amarelo', (1.25, .7, .95), N); palito([(.046, 0, .01), (.046, 0, .19)], .015, .015, 'amarelo', 4, N); palito([(.046, 0, .185), (.10, 0, .13), (.10, 0, .08)], .018, .010, 'amarelo', 4, N)


def moldura(m, w, h, z, e=.075, cor_='tinge'):
    """Moldura gorda de quatro rolos com bolinha no canto, prego e barbante. Devolve o plano da tela."""
    y = COSTAS - .040; g = m(cor_, 0, 'moldura_'); a, b = w / 2, h / 2; T_ = onde((0, y, z), 0, 1.8)
    for s in (-1, 1): g.membro((-a, 0, s * b), (a, 0, s * b), e / 2, segs=8, M=T_).membro((s * a, 0, -b), (s * a, 0, b), e / 2, segs=8, M=T_)
    m.fim(); [grao((s * a, -.012, t * b), e * .72, 'tinge2', (1, .8, 1), T_) for s in (-1, 1) for t in (-1, 1)]; grao((0, COSTAS - .02, z + b + .155), .024, 'moeda_luz'); [palito([(s * a * .62, COSTAS - .018, z + b + .02), (0, COSTAS - .018, z + b + .150)], .008, .008, 'corda', 3) for s in (-1, 1)]
    return T_ @ onde((0, .010, 0), 90)


def mancha(pts, z, cor_, T_, alto=.012): c = np.mean(pts, 0); return leque([(x, y, z) for x, y in pts], (c[0], c[1], z + alto), cor_, 'mancha', T_)
def bolha(cx, cy, rx, ry, n=10, g=0., ir=0.): return [(cx + rx * (1 + ir * math.sin(3 * w + 1)) * math.cos(w) * math.cos(g) - ry * math.sin(w) * math.sin(g), cy + rx * math.cos(w) * math.sin(g) + ry * (1 + ir * math.cos(2 * w)) * math.sin(w) * math.cos(g)) for w in np.arange(n) * 2 * math.pi / n]


def quadro_vaca(m):
    """A Mimosa posou meia hora e comeu o pincel. Dai ser a dedo."""
    T_ = moldura(m, .68, .68, 1.10); mancha([(-.33, -.33), (.33, -.33), (.33, .33), (-.33, .33)], 0, 'ceu', T_, .002); mancha([(-.33, -.33), (.33, -.33), (.33, -.14), (.12, -.09), (-.10, -.13), (-.33, -.08)], .004, 'mata2', T_, .006)
    mancha(bolha(-.02, -.27, .20, .13, 10), .012, 'leite', T_)
    for s in (-1, 1): mancha(bolha(s * .225 - .01, .055 + .015 * s, .085, .045, 8, s * .35), .016, 'leite' if s > 0 else 'casca2', T_); mancha(bolha(s * .225 - .01, .052 + .015 * s, .048, .022, 6, s * .35), .027, 'petala', T_, .005); malha([(s * .075 - .01, .16, .014), (s * .150 - .01, .13, .014), (s * .185 - .01, .265, .020), (s * .120, .215, .026)], [(0, 1, 3), (1, 2, 3), (2, 0, 3)] if s > 0 else [(1, 0, 3), (2, 1, 3), (0, 2, 3)], 'grao', 'chifre', T_)
    mancha([(-.155, .165), (-.175, .02), (-.13, -.12), (.10, -.13), (.150, .01), (.135, .165), (-.01, .195)][::1], .020, 'leite', T_, .022); mancha(bolha(.075, .085, .078, .092, 8, .3, .1), .034, 'casca2', T_, .008); mancha(bolha(-.02, -.115, .165, .095, 12), .032, 'petala', T_, .026)
    for s in (-1, 1): mancha(bolha(s * .068 - .02, -.095, .020, .028, 6), .052, 'casca2', T_, .002)
    for x, y, r in ((-.085, .065, .036), (.080, .075, .030)): mancha(bolha(x, y, r, r * 1.25, 8), .046, 'leite', T_, .004); mancha(bolha(x + .008, y - .006, r * .60, r * .80, 7), .052, 'olho', T_, .004)
    risco([(-.10, -.160), (-.03, -.182), (.06, -.158)], .013, 'casca2', T_ @ onde((0, 0, .055))); flor((.085, .195, .045), 'moeda_luz', .062, 0, 20, 5, 'laranja', 1, T_); risco([(-.16, -.145), (-.23, -.175), (-.27, -.130)], .014, 'mata', T_ @ onde((0, 0, .050)))
    for x, y in ((-.27, .27), (.24, .275)): mancha(bolha(x, y, .055, .024, 7), .006, 'leite', T_, .006)
    [mancha(bolha(x, y, .020, .027, 7, .4), .010, c, T_, .003) for x, y, c in ((.27, -.27, 'rubro'), (.235, -.29, 'azul'), (.28, -.225, 'amarelo'))]


def quadro_fazenda(m):
    """Feito de memoria: o celeiro era menor e o sol nao tinha cara."""
    T_ = moldura(m, .84, .60, 1.12); mancha([(-.41, -.29), (.41, -.29), (.41, .29), (-.41, .29)], 0, 'ceu', T_, .002); mancha([(-.41, -.29), (.41, -.29), (.41, .055), (.22, .10), (.0, .03), (-.22, .085), (-.41, .03)], .004, 'mata2', T_, .010); mancha([(-.41, -.29), (.41, -.29), (.41, -.10), (.10, -.045), (-.15, -.10), (-.41, -.075)], .016, 'mata', T_, .010)
    S = bolha(.265, .185, .068, .068, 9); mancha(S, .008, 'moeda_luz', T_, .024); [risco([(.265 + .083 * math.cos(w), .185 + .083 * math.sin(w)), (.265 + .118 * math.cos(w), .185 + .118 * math.sin(w))], .016, 'moeda_luz', T_ @ onde((0, 0, .012))) for w in np.arange(8) * math.pi / 4 + .2]; [mancha(bolha(.265 + s * .024, .195, .008, .012, 5), .030, 'olho', T_, .001) for s in (-1, 1)]; risco([(.243, .168), (.265, .158), (.287, .168)], .009, 'olho', T_ @ onde((0, 0, .033)))
    malha([(-.27, -.06, .016), (-.05, -.06, .016), (-.05, .085, .020), (-.10, .155, .020), (-.16, .180, .020), (-.22, .155, .020), (-.27, .085, .020), (-.27, -.06, .045), (-.05, -.06, .045), (-.05, .085, .045), (-.10, .155, .045), (-.16, .180, .045), (-.22, .155, .045), (-.27, .085, .045)], [(7, 8, 9), (7, 9, 13), (13, 9, 10), (13, 10, 12), (12, 10, 11)] + [t for i in range(7) for j in [(i + 1) % 7] for t in ((i, j, 7 + j), (i, 7 + j, 7 + i))], 'rubro', 'celeiro', T_, 30)
    risco([(-.285, .080), (-.225, .162), (-.16, .190), (-.095, .162), (-.035, .080)], .022, 'leite', T_ @ onde((0, 0, .050))); mancha([(-.205, -.06), (-.115, -.06), (-.115, .045), (-.205, .045)], .046, 'casca2', T_, .002); risco([(-.205, -.06), (-.115, .045)], .012, 'leite', T_ @ onde((0, 0, .050))); risco([(-.115, -.06), (-.205, .045)], .012, 'leite', T_ @ onde((0, 0, .051))); mancha(bolha(-.16, .105, .022, .022, 7), .046, 'leite', T_, .003)
    for k, y in enumerate((-.135, -.190, -.245)): risco([(-.02 + .02 * k, y), (.16, y + .012), (.37, y + .002)], .028, 'terra_media', T_ @ onde((0, 0, .030))); [mancha(bolha(.03 + .02 * k + .078 * i, y + .020, .020, .026, 6), .036, ('laranja', 'amarelo', 'petala')[k], T_, .014) for i in range(5)]
    risco([(.13, .02), (.13, .10)], .024, 'casca', T_ @ onde((0, 0, .030))); mancha(bolha(.13, .145, .072, .062, 9, 0, .08), .030, 'mata', T_, .022); [mancha(bolha(x, y, .012, .012, 5), .046, 'rubro', T_, .004) for x, y in ((.10, .155), (.155, .165), (.135, .115))]
    V2 = bolha(-.31, -.185, .062, .036, 8); mancha(V2, .028, 'leite', T_, .018); mancha(bolha(-.245, -.165, .028, .025, 6), .032, 'leite', T_, .014); mancha(bolha(-.32, -.180, .022, .016, 6), .046, 'casca2', T_, .002); [risco([(x, -.205), (x, -.245)], .014, 'leite', T_ @ onde((0, 0, .032))) for x in (-.345, -.28)]; [mancha(bolha(x, y, .055, .022, 7), .008, 'leite', T_, .010) for x, y in ((-.30, .235), (.03, .24))]


def relogio_cuco(m):
    """Atrasa um pouquinho porque o cuco demora para acordar."""
    y = COSTAS - .115; m('tinge', .022).caixa((.42, .23, .44), (0, y, 1.17)); v = [(s * .21, y + d, 1.385) for d in (-.115, .115) for s in (-1, 1)] + [(0, y - .115, 1.575), (0, y + .115, 1.575)]; malha(v, [(0, 1, 4)], 'tinge', 'frontao')
    for s in (-1, 1): [m('madeira2', .016, 'telhado').caixa((.375, .30, .045), (s * .136, y - .015, 1.478), (0, s * 42, 0))]; palito([(s * .275, y - .13, 1.325), (s * .275, y + .10, 1.325)], .020, .020, 'madeira', 4)
    palito([(0, y - .175, 1.612), (0, y + .10, 1.612)], .024, .024, 'madeira', 5); m('madeira2', .015).caixa((.48, .27, .045), (0, y - .010, .955)); m.fim(); F = onde((0, y - .117, 1.125), 90); anel(((.155, .0), (.158, .022), (.128, .026), (.124, .010)), 'madeira2', 14, F); leque([(.128 * math.cos(w), .128 * math.sin(w), .008) for w in np.arange(12) * math.pi / 6], (0, 0, .010), 'leite', 'mostrador', F)
    for i in range(12): w = i * math.pi / 6; risco([(.090 * math.cos(w), .090 * math.sin(w)), ((.112 if i % 3 else .118) * math.cos(w), (.112 if i % 3 else .118) * math.sin(w))], .010 if i % 3 else .018, 'casca2', F @ onde((0, 0, .0125)))
    risco([(0, 0), (-.045, .052)], .020, 'casca2', F @ onde((0, 0, .015))); risco([(0, 0), (.020, .098)], .014, 'casca2', F @ onde((0, 0, .018))); grao((0, 0, .018), .016, 'ouro', M=F); J = onde((0, y - .118, 1.375), 90); leque([(-.062, -.062, 0), (.062, -.062, 0), (.062, .030, 0), (0, .072, 0), (-.062, .030, 0)], (0, 0, .001), 'carvao', 'janela', J)
    for s in (-1, 1): placa((.055, .110, .014), 'leite', onde((s * .066, y - .118, 1.368), 0, 0, s * 62) @ onde((s * .030, 0, 0), 90), .2)
    palito([(0, y - .10, 1.335), (0, y - .20, 1.335)], .016, .016, 'madeira', 4); passarinho(onde((0, y - .185, 1.338), 6, 0, 0, .98), 'moeda_luz', 'laranja')
    for s in (-1, 1): palito([(s * .13, y - .05, .94), (s * .13, y - .05, .72 if s < 0 else .82)], .007, .007, 'ouro', 3, ponta=False); z = .70 if s < 0 else .80; m('madeira2', 0).cone(.040, .020, .11, (s * .13, y - .05, z - .02), (180, 0, 0), segs=7); aro((s * .13, y - .05, z - .010), .036, .040, .016, 'madeira', 7, .004)
    m.fim()
    for s in (-1, 1): [fronde((s * .035, y - .165, 1.560), a, .13, .055, .045, .05, 'mata', 2, .9, .2) for a in ((325, 352) if s > 0 else (215, 188))]
    grao((0, y - .165, 1.575), .032, 'rubro'); grao((-.035, y - .165, 1.555), .024, 'rubro')


def relogio_cuco_pendulo(m):
    """Folha dourada na ponta. Origem no eixo, atras do mostrador."""
    palito([(0, 0, .0), (0, 0, -.40)], .010, .010, 'madeira', 4, ponta=False); D = onde((0, 0, -.425), 90); anel(((.058, -.010), (.062, .008), (.0, .024)), 'ouro', 11, D); coracao_chato(D @ onde((0, 0, .017)), .032, 'rubro', .012)


def pinguim(M):
    m_ = lambda p, r, c, e=(1, 1, 1): grao(p, r, c, e, M); bolota((0, 0, .105), .098, 'noite', (1, .95, 1.12), M, 9, 5); bolota((0, -.022, .095), .088, 'leite', (.86, .95, 1.05), M, 9, 5); bolota((0, -.005, .235), .072, 'noite', M=M); [m_((s * .029, -.050, .232), .036, 'leite', (.95, .8, 1.15)) for s in (-1, 1)]; [m_((s * .029, -.078, .240), .011, 'olho') for s in (-1, 1)]; palito([(0, -.060, .222), (0, -.115, .212)], .022, .004, 'laranja', 4, M)
    for s in (-1, 1): m_((s * .045, -.060, .010), .040, 'laranja', (1, 1.4, .5)); leque([(s * .085, .0, .175), (s * .105, -.03, .10), (s * .150, .0, .055), (s * .110, .035, .10)][::-s], (s * .128, .0, .105), 'noite', 'asa', M, dupla=True)
    aro((0, -.004, .172), .078, .076, .040, 'rubro', 8, .010, M); palito([(.045, -.070, .170), (.060, -.095, .095)], .022, .024, 'rubro', 4, M)


def geladeira(m):
    """O pinguim nao e enfeite, e a gerencia."""
    y = .13; m('tinge', .075).caixa((.66, .58, 1.12), (0, y, .60)); m('noite', .01).caixa((.58, .50, .07), (0, y, .035)); f = y - .29
    for z, h in ((.375, .60), (.915, .42)): m('tinge', .035, 'portinha').caixa((.63, .060, h), (0, f - .010, z))
    for z, h in ((.50, .22), (.80, .14)): m('metal', 0).membro((-.245, f - .075, z - h / 2), (-.245, f - .075, z + h / 2), .020, segs=6); [palito([(-.245, f - .03, z + s * h * .42), (-.245, f - .075, z + s * h * .42)], .014, .014, 'metal', 4, ponta=False) for s in (-1, 1)]
    m.fim(); F = onde((0, f - .041, 0), 90); placa((.20, .16, .008), 'leite', F @ onde((.060, .44, 0), 0, 0, -5), .1); D = F @ onde((.060, .44, .010), 0, 0, -5); risco([(-.05, -.055), (-.05, .0), (.02, .0), (.02, -.055)], .010, 'azul', D); risco([(-.062, -.002), (-.015, .038), (.032, -.002)], .012, 'rubro', D); mancha(bolha(.062, .045, .018, .018, 6), .0, 'moeda_luz', D, .003); risco([(.05, -.055), (.05, -.02)], .010, 'mata', D); mancha(bolha(.05, -.008, .016, .014, 6), 0, 'petala', D, .003)
    for x, z, c, r in ((.060, .535, 'rubro', .026), (.20, .60, 'moeda_luz', .034), (-.02, .24, 'mata2', .030), (.19, .26, 'laranja', .034)): leque([(x + r * math.cos(w), z + r * math.sin(w), .004) for w in np.arange(8) * math.pi / 4], (x, z, .032), c, 'ima', F)
    M = F @ onde((.13, .92, .012)); b = [(.075 * math.cos(R(a)), .075 * math.sin(R(a)), 0) for a in np.linspace(180, 360, 7)]; leque(b, (0, -.028, .022), 'melancia', 'ima', M); risco([(p[0] * 1.08, p[1] * 1.08) for p in b], .020, 'casca_mel', M @ onde((0, 0, .004))); [mancha(bolha(x, -.030, .007, .010, 5), .020, 'olho', M, .003) for x in (-.030, .010, .042)]
    pinguim(onde((.10, y - .06, 1.158), 0, 0, 12, 1.12)); B_ = onde((-.17, y - .02, 1.158)); anel(((.075, 0), (.125, .070), (.112, .072), (.06, .02)), 'palha', 10, B_); [grao(p, .055, c, M=B_) for p, c in (((-.045, -.03, .075), 'rubro'), ((.050, -.035, .075), 'laranja'), ((.0, .045, .080), 'mata2'))]; palito([(-.09, .02, .085), (-.02, -.055, .135), (.07, -.02, .125)], .024, .020, 'banana', 5, B_)


def fogao_lenha(m):
    """Barro caiado, chapa quente, bule azul. A chamine e quem avisa que tem cafe."""
    y = .08; g = m('leite', .045); g.caixa((.92, .66, .16), (0, y, .08)); g.caixa((.26, .62, .42), (-.32, y, .27)).caixa((.30, .62, .42), (.30, y, .27)).caixa((.88, .20, .42), (0, y + .20, .27)).caixa((.40, .60, .11), (-.02, y, .425)); g.caixa((.25, .22, .86), (.29, y + .20, .92), (0, 0, 0), (.80, .84)); m('rubro', .025).caixa((.94, .68, .055), (0, y, .497)); m('rubro', .02).caixa((.27, .25, .06), (.29, y + .20, 1.375)); m('noite', .012).caixa((.56, .46, .022), (-.13, y - .04, .533)); m.fim()
    leque([(-.20, y - .16, .165), (.16, y - .16, .165), (.16, y - .16, .37), (-.20, y - .16, .37)], (-.02, y - .15, .26), 'carvao', 'boca')
    for x, a in ((-.10, 12), (.07, -14)): palito([(x - .10, y - .22, .19), (x + .10, y - .24 - a * .001, .20)], .036, .034, 'casca', 6); grao((x + .118, y - .24, .20), .020, 'laranja')
    for i, (x, h, w) in enumerate(((-.11, .13, .045), (-.02, .185, .058), (.075, .12, .045))): v = [(x - w, y - .25, .195), (x - w * .7, y - .27, .195 + h * .4), (x + .01, y - .25, .195 + h), (x + w * .75, y - .27, .195 + h * .35), (x + w, y - .25, .195)]; leque(v[::-1], (x, y - .275, .195 + h * .3), 'brasa', 'chama'); leque([(x + (p[0] - x) * .5, p[1] - .012, .195 + (p[2] - .195) * .55) for p in v[::-1]], (x, y - .295, .195 + h * .18), 'lume', 'chama')
    for x, yy in ((-.28, y + .02), (.02, y - .06)): anel(((.105, .0), (.100, .010), (.0, .010)), 'metal2', 10, onde((x, yy, .543)))
    B_ = onde((.02, y - .06, .553), 0, 0, 20); m('azul', .012).torno([(0, 0), (.090, 0), (.095, .03), (.062, .155), (.058, .170), (0, .185)], segs=10, M=B_); m.fim(); palito([(.070, 0, .06), (.130, 0, .12), (.155, 0, .165)], .026, .014, 'azul', 5, B_); palito([(-.060, 0, .15), (-.145, 0, .14), (-.140, 0, .05), (-.085, 0, .035)], .012, .012, 'noite', 4, B_, False); grao((0, 0, .200), .022, 'noite', M=B_); [mancha(bolha(-.035 + .035 * i, .07 + .022 * (i % 2), .010, .010, 5), .0, 'leite', B_ @ onde((0, -.083, 0), 78), .003) for i in range(3)]
    P2 = onde((-.28, y + .02, .553)); anel(((.090, 0), (.115, .045), (.110, .105), (.098, .105), (.09, .06)), 'metal2', 10, P2); disco(.100, .080, 'casca_feijao', 9, P2, .006); [palito([(s * .108, -.03, .085), (s * .150, 0, .088), (s * .108, .03, .085)], .012, .012, 'metal2', 4, P2, False) for s in (-1, 1)]; palito([(.02, .02, .07), (.075, .05, .22)], .012, .016, 'madeira', 4, P2)
    for i, (x, z) in enumerate(((.20, .045), (.32, .045), (.26, .13))): palito([(x, -.44 + .02 * i, z), (x, -.20, z)], .046, .046, ('casca', 'casca2', 'couro')[i], 7, ponta=False); leque([(x + .046 * math.cos(w), -.44 + .02 * i, z + .046 * math.sin(w)) for w in np.arange(7) * 2 * math.pi / 7], (x, -.448 + .02 * i, z), 'saco', 'corte')
    palito([(.17, y + .085, .70), (.41, y + .085, .70)], .010, .010, 'metal2', 4); [palito([(x, y + .078, .70), (x, y + .078, .70 - h)], .009, .011, 'madeira', 4) for x, h in ((.22, .11), (.29, .09), (.36, .12))]; grao((.22, y + .070, .575), .028, 'metal', (1, .5, 1.2)); grao((.36, y + .070, .565), .030, 'casca', (1, .5, 1.3))


def aquario(m):
    """Aberto na frente, porque agua de massinha nao foge."""
    y = .10; m('tinge', .035).caixa((.86, .50, .33), (0, y, .205)); m('tinge2', .02).caixa((.90, .54, .045), (0, y, .385)); [m('madeira2', 0).bola(.045, (sx * .36, y + sy * .18, .030), irr=0) for sx in (-1, 1) for sy in (-1, 1)]; f = y - .25
    for s in (-1, 1): placa((.375, .235, .022), 'tinge2', onde((s * .205, f, .205), 90), .4); grao((s * .045, f - .030, .205), .024, 'ouro')
    z0, z1 = .408, .90; b, t_ = m('tinge', .014, 'quadro'), .042
    for z in (z0 + .01, z1): b.caixa((.88, t_, t_), (0, y + .24, z)); [b.caixa((t_, .50, t_), (s * .42, y, z)) for s in (-1, 1)]
    b.caixa((.88, t_, t_), (0, y - .235, z0 + .01)); [b.caixa((t_, t_, z1 - z0), (s * .42, y + .24, (z0 + z1) / 2)) for s in (-1, 1)]; [b.caixa((t_ * .8, t_ * .8, z1 - z0), (s * .42, y - .235, (z0 + z1) / 2)) for s in (-1, 1)]; m.fim(); W = .405; D0, D1, zt = y - .215, y + .222, .845
    malha([(-W, D1, z0), (W, D1, z0), (W, D1, zt), (-W, D1, zt)], [(0, 1, 2), (0, 2, 3)], 'agua', 'fundo', tons=(.78, .92)); [malha([(s * W, D0, z0), (s * W, D1, z0), (s * W, D1, zt), (s * W, D0, zt)], [(0, 2, 1), (0, 3, 2)] if s > 0 else [(0, 1, 2), (0, 2, 3)], 'agua', 'lado', tons=(.88, .88), dupla=True) for s in (-1, 1)]
    palito([(-W, D1 - .01, zt), (-.13, D1 - .02, zt + .012), (.13, D1 - .01, zt - .006), (W, D1 - .01, zt)], .014, .014, 'agua_luz', 4, ponta=False); [palito([(s * (W - .008), D0, zt), (s * (W - .012), D1, zt)], .012, .012, 'agua_luz', 4, ponta=False) for s in (-1, 1)]
    X = np.linspace(-W, W, 7); v = [(x, yy, .440 + .030 * math.sin(x * 9 + yy * 7) + .05 * (yy > y)) for yy in (D0, y, D1) for x in X]; malha(v + [(x, D0, z0) for x in X], [t for j in range(2) for i in range(6) for a in [j * 7 + i] for t in ((a, a + 1, a + 8), (a, a + 8, a + 7))] + [t for i in range(6) for t in ((21 + i, 22 + i, i + 1), (21 + i, i + 1, i))], 'areia', 'areia')
    for x, yy, h, c in ((-.33, y + .12, .34, 'mata'), (-.27, y + .06, .25, 'mata2'), (.34, y + .13, .30, 'mata2')): palito([(x, yy, .44), (x + .035, yy, .44 + h * .35), (x - .030, yy, .44 + h * .7), (x + .015, yy, .44 + h)], .026, .012, c, 4)
    C = onde((.17, y + .10, .47), 0, 0, -12); m('petala', .012).caixa((.17, .10, .13), (0, 0, .065), M=C); [palito([(s * .095, 0, -.03), (s * .095, 0, .20)], .050, .048, 'petala', 7, C, False) for s in (-1, 1)]; m.fim(); [malha([(s * .095 + .058 * math.cos(w), .058 * math.sin(w), .20) for w in np.arange(7) * 2 * math.pi / 7] + [(s * .095, 0, .29)], [(i, (i + 1) % 7, 7) for i in range(7)], 'roxo', 'torre', C, 80) for s in (-1, 1)]; leque([(-.032, -.052, .0), (.032, -.052, .0), (.032, -.052, .05), (0, -.052, .080), (-.032, -.052, .05)], (0, -.053, .03), 'carvao', 'porta', C)
    for x, yy, r in ((-.02, y - .13, .040), (-.17, y - .15, .026)): grao((x, yy, .455), r, 'pedra3' if r > .03 else 'rubro', (1.1, 1, .75))
    E_ = onde((.075, y - .150, .468), -14, 0, 20); leque([((.045 if i % 2 == 0 else .020) * math.sin(math.pi * i / 5), (.045 if i % 2 == 0 else .020) * math.cos(math.pi * i / 5), 0) for i in range(10)][::-1], (0, 0, .018), 'laranja', 'estrela', E_)
    P2 = onde((.30, y + .10, z1 + .02), 0, 0, 25); anel(((.045, 0), (.048, .10), (.030, .115), (0, .118)), 'rubro', 8, P2); aro((0, 0, .055), .049, .050, .030, 'leite', 8, .002, P2)


def aquario_peixe(m):
    """Gordo, laranja, com marca de dedo. Origem no meio dele: gira devagar olhando a sala."""
    m('laranja', 0).bola(.090, (0, 0, 0), (1.15, .72, .98), irr=0); m.fim()
    for s in (-1, 1): grao((-.058, s * .046, .028), .028, 'branco', (1, .8, 1)); grao((-.070, s * .062, .030), .014, 'olho'); leque([(.005, s * .060, -.02), (.055, s * .100, -.045), (.060, s * .095, .0), (.020, s * .060, .010)][::s], (.035, s * .092, -.015), 'moeda_luz', 'nadadeira', dupla=True)
    aro((0, 0, 0), .078, .078, .026, 'leite', 9, .006, onde((.032, 0, 0), 0, 90, 0) @ Matrix.Diagonal((1.10, .82, 1, 1))); leque([(.085, 0, .0), (.165, .012, -.075), (.150, 0, 0), (.170, -.012, .080)], (.125, .020, .0), 'moeda_luz', 'rabo', dupla=True); leque([(-.02, 0, .075), (.045, 0, .070), (.070, 0, .120), (.010, 0, .128)], (.025, .012, .10), 'moeda_luz', 'dorso', dupla=True); palito([(-.100, -.014, -.020), (-.108, 0, -.026), (-.100, .014, -.020)], .008, .008, 'rubro', 3)
    [grao((-.15 - .02 * i, .01, .06 + .06 * i), .014 + .003 * (i % 2), 'agua_luz') for i in range(3)]


def bau(m):
    """Guarda saudade: o urso, as cartas com laco e o retrato dos dois."""
    y = .02; W, D_, H_ = .42, .26, .34; c = m('tinge', .022); c.caixa((.86, .05, H_), (0, y - .245, .055 + H_ / 2)).caixa((.86, .05, H_), (0, y + .245, .055 + H_ / 2)).caixa((.05, .54, H_), (-.405, y, .055 + H_ / 2)).caixa((.05, .54, H_), (.405, y, .055 + H_ / 2)).caixa((.80, .48, .05), (0, y, .09)); [m('madeira2', 0).bola(.050, (sx * .35, y + sy * .20, .034), irr=0) for sx in (-1, 1) for sy in (-1, 1)]; m.fim()
    T_ = onde((0, y + .265, .055 + H_ + .01), -112, 0, 0); n = 6; pf = [(-.265 * math.cos(math.pi * i / n) + .265, .175 * math.sin(math.pi * i / n) + .02) for i in range(n + 1)]; v = [(s * .43, -p[0], p[1]) for s in (-1, 1) for p in pf]; k = n + 1      # tampa aberta para tras
    malha(v, [t for i in range(n) for t in ((i, i + 1, k + i + 1), (i, k + i + 1, k + i))] + [(0, i + 1, i) for i in range(1, n)] + [(k, k + i, k + i + 1) for i in range(1, n)], 'tinge', 'tampa', T_, 50, dupla=True); vi = [(s * .38, -(.265 + (p[0] - .265) * .86), p[1] * .84 - .004) for s in (-1, 1) for p in pf]; malha(vi, [t for i in range(n) for t in ((i, k + i + 1, i + 1), (i, k + i, k + i + 1))], 'petala', 'forro', T_, 60)
    for x in (-.25, .25): placa((.075, .30, .014), 'metal2', onde((x, y - .270, .055 + H_ / 2), 90), .2); malha([(x + s * .038, -p[0] * 1.02 + .005, p[1] * 1.05 + .008) for s in (-1, 1) for p in pf], [t for i in range(n) for t in ((i, i + 1, k + i + 1), (i, k + i + 1, k + i))], 'metal2', 'cinta', T_, 60)
    placa((.13, .14, .024), 'ouro', onde((0, y - .270, .055 + H_ - .070), 90), .3); L = onde((0, y - .296, .055 + H_ - .070), 90); mancha(bolha(0, .012, .020, .020, 7), .0, 'carvao', L, .001); risco([(0, .01), (0, -.035)], .018, 'carvao', L)
    leque([(-.38, y - .22, .30), (.38, y - .22, .30), (.38, y + .22, .30), (-.38, y + .22, .30)], (0, y, .32), 'lilas', 'pano'); ursinho(onde((-.19, y - .06, .455), -14, 0, 14, 1.32)); [grao((-.19 + s * .095, y - .235, .400), .040, 'couro', (.9, 1, 1.1)) for s in (-1, 1)]
    C = onde((.10, y - .10, .345), 24, 0, -8); [placa((.21, .135, .022), 'leite' if i % 2 else 'semente', C @ onde((.006 * i, 0, .022 * i), 0, 0, 4 * (-1) ** i), .15) for i in range(3)]; risco([(0, -.068), (0, .068)], .022, 'rubro', C @ onde((.01, 0, .069))); risco([(-.10, 0), (.115, 0)], .022, 'rubro', C @ onde((.01, 0, .070))); [leque([(s * .005, 0, .072), (s * .05, -.030, .080), (s * .055, .030, .080)][::s], (s * .036, 0, .095), 'rubro', 'laco', C) for s in (-1, 1)]
    P2 = onde((.265, y + .06, .43), 62, 0, 0) @ Matrix.Rotation(R(-10), 4, 'Z'); placa((.17, .21, .020), 'ouro', P2, .25); placa((.13, .17, .004), 'ceu', P2 @ onde((0, 0, .020)), .05); [mancha(bolha(x, -.02, .030, .034, 8), .024, c_, P2, .008) for x, c_ in ((-.028, 'grao'), (.034, 'capivara2'))]; mancha([(-.06, -.085), (.06, -.085), (.06, -.055), (-.06, -.055)], .024, 'mata2', P2, .004)


def luminaria(m):
    """Abajur de cupula na mesinha, e a mariposa que mora com ele."""
    m('madeira2', 0).membro((0, .02, .04), (0, .02, .37), .055, .042, segs=8); m('madeira2', .02).cone(.30, .30, .045, (0, .02, .385), segs=16); [palito([V((0, .02, .10)), V(polar(.13, a, .06)) + V((0, .02, 0)), V(polar(.22, a, .0)) + V((0, .02, 0))], .034, .028, 'madeira2', 5) for a in (90, 210, 330)]; L = onde((.03, .05, .408))
    m('tinge2', .012).torno([(0, 0), (.080, 0), (.085, .02), (.045, .045), (.080, .13), (.070, .20), (.028, .245), (0, .245)], segs=12, M=L); m('ouro', 0).membro((0, 0, .24), (0, 0, .30), .018, segs=6, M=L); m.fim(); n = 14
    v = [(r * math.cos(w), r * math.sin(w), z) for r, z in ((.225, .285), (.205, .36), (.130, .545)) for w in np.arange(n) * 2 * math.pi / n]; malha(v, [t for q in range(2) for i in range(n) for j in [(i + 1) % n] for t in ((q * n + i, q * n + j, q * n + n + j), (q * n + i, q * n + n + j, q * n + n + i))], 'tinge_luz', 'cupula', L, 180, [f for q in range(2) for i in range(n) for f in ((1, .93)[i % 2],) * 2]); disco(.126, .538, 'lume', n, L); [aro((0, 0, z), r + .004, r2 + .004, .026, 'tinge2', n, .006, L) for z, r, r2 in ((.293, .226, .222), (.538, .136, .130))]
    grao((.12, -.155, .235), .020, 'ouro', M=L); palito([(.12, -.155, .30), (.12, -.155, .24)], .006, .006, 'ouro', 3, L, False); M = L @ onde((-.165, -.165, .47), 40, 0, 24, 1.0); grao((0, 0, 0), .018, 'casca2', (.7, 1.8, .8), M); [malha([(0, -.02, 0), (s * .060, -.045, .030), (s * .068, .010, .034), (s * .030, .035, .015), (0, .02, 0)], [(0, 1, 2), (0, 2, 4), (2, 3, 4)], 'semente', 'asa', M, 60, None, True) for s in (-1, 1)]
    B_ = onde((-.17, -.09, .408), 0, 0, 18); placa((.17, .125, .034), 'rubro', B_, .15); placa((.150, .118, .030), 'azul', B_ @ onde((.005, 0, .034), 0, 0, -9), .15); O_ = B_ @ onde((.0, -.01, .072), 0, 0, 10); [anel(((.026, 0), (.034, .0), (.034, .008), (.026, .008)), 'noite', 7, O_ @ onde((s * .038, 0, 0))) for s in (-1, 1)]; palito([(-.010, 0, .006), (.010, 0, .006)], .005, .005, 'noite', 3, O_, False)


def planta_sala(m):
    """Espada-de-sao-jorge: aguenta sombra, sede, vento e visita. O curativo e so charme."""
    [palito([V(polar(.215, a, -.005)), V(polar(.175, a, .20))], .024, .028, 'madeira2', 6, ponta=False) for a in (45, 135, 225, 315)]; m('madeira2', .015).cone(.225, .225, .040, (0, 0, .180), segs=12); m.fim(); P2 = onde((0, 0, .20)); anel(((.135, 0), (.200, .14), (.215, .235), (.180, .235), (.165, .17)), 'tinge', 13, P2, tons=(1, 1, .94, .94)); aro((0, 0, .195), .207, .213, .050, 'tinge2', 13, .008, P2); disco(.175, .195, 'terra_media', 11, P2)
    for i in range(7): x, y, _ = polar(.184, 360 / 13 * (i + .5) + 180, .095); M = P2 @ onde((x, y, .100), 0, 0, 360 / 13 * (i + .5) + 180 + 90) @ onde((0, 0, 0), 66); leque([(.026 * math.cos(w), .026 * math.sin(w), .0) for w in np.arange(6) * math.pi / 3], (0, 0, .012), 'leite', 'bolinha', M)
    for i, (x, y, h, gx, gy, w) in enumerate(((0, .04, .82, .02, .04, .070), (-.085, .03, .66, -.10, .05, .064), (.090, .02, .70, .11, .02, .066), (-.045, -.065, .58, -.05, -.06, .064), (.055, -.070, .46, .08, -.07, .060), (-.115, -.03, .40, -.15, -.03, .054), (.12, .07, .50, .16, .08, .054))):
        z0 = .385; e = [(0, .60, 0), (.35, 1.0, .25), (.75, .80, .70), (1, 0, 1)]
        for c, f, dy in (('amarelo', 1, 0), ('mata', .62, -.010)):
            v = []; [v.extend([(x + gx * u + s * w * l * f, y + gy * u + dy + (.018 if s else -.012), z0 + (h - (.03 if f < 1 else 0)) * t) for s in (-1, 0, 1)]) for t, l, u in e[:3]]; v.append((x + gx, y + gy + dy, z0 + h - (.05 if f < 1 else 0))); T2 = [q for a in (0, 1) for b in (0, 1) for k in [a * 3 + b] for q in ((k, k + 1, k + 4), (k, k + 4, k + 3))] + [(6, 7, 9), (7, 8, 9)]; malha(v, T2, c, 'espada', None, 60); f == 1 and malha(v, [x[::-1] for x in T2], 'mata2', 'espada_costas', None, 60)
        if i < 5: [malha([(x + gx * t * .8 - w * .55, y + gy * t * .8 - .012, z0 + h * t), (x + gx * t * .8, y + gy * t * .8 - .026, z0 + h * t - .022), (x + gx * t * .8 + w * .55, y + gy * t * .8 - .012, z0 + h * t), (x + gx * t * .8, y + gy * t * .8 - .026, z0 + h * t + .006)], [(0, 1, 3), (1, 2, 3)], 'mata2', 'zebra') for t in (.30, .46, .62)]
    M = onde((-.082, -.128, .735), 82, 0, 0) @ Matrix.Rotation(R(28), 4, 'Z'); placa((.135, .046, .010), 'grao', M, .4); placa((.046, .040, .006), 'leite', M @ onde((0, 0, .010)), .2)
    R_ = onde((.31, -.26, 0), 0, 0, 200); m('metal', .012).cone(.080, .070, .12, (0, 0, .06), segs=9, M=R_); m.fim(); palito([(.07, 0, .04), (.155, 0, .135)], .018, .013, 'metal', 5, R_); grao((.162, 0, .142), .026, 'metal', (.7, 1, 1), R_); palito([(-.06, 0, .115), (-.125, 0, .10), (-.115, 0, .03), (-.075, 0, .02)], .010, .010, 'metal', 4, R_, False)


CORES.update(casca_pao='#E0A35A', casca_queijo='#FFE08F', casca_feijao='#7A4536')
PECAS_CASA = {
    'Cama': P_(cama), 'Guarda_roupa': P_(guarda_roupa), 'Mesa_jantar': P_(mesa_jantar), 'Cadeira': P_(cadeira), 'Sofa': P_(sofa), 'Tapete_redondo': P_(tapete_redondo, 400, .1, torto=0.), 'Tapete_listrado': P_(tapete_listrado, 400, .1, torto=0.),
    'Estante': P_(estante), 'Radio': P_(radio), 'Radio_nota': P_(radio_nota, 300, modo='eixo'), 'Quadro_vaca': P_(quadro_vaca), 'Quadro_fazenda': P_(quadro_fazenda), 'Relogio_cuco': P_(relogio_cuco), 'Relogio_cuco_pendulo': P_(relogio_cuco_pendulo, 200, modo='eixo'),
    'Geladeira': P_(geladeira), 'Fogao_lenha': P_(fogao_lenha), 'Aquario': P_(aquario), 'Aquario_peixe': P_(aquario_peixe, 320, modo='eixo'), 'Bau': P_(bau), 'Luminaria': P_(luminaria), 'Planta_sala': P_(planta_sala),
}


if __name__ == '__main__': principal(PECAS_CASA, 'moveis')
