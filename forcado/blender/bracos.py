"""Braços do jogador (primeira pessoa), lanterna pendurada e forcado inicial. bracos = trapos do começo; bracos2 = prêmio do Barão (couro de javali e presa de ouro no direito, remendo bem costurado no esquerdo).
Convenção DESTE arquivo (diferente dos personagens): a câmera olha para +Y, x para a direita, z para cima. .R = x positivo.
Repouso: braços esticados para +Y, punho fechado em torno de um cabo vertical (z). No jogo o cabo das armas é o eixo Y e a origem é onde a mão direita segura."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from g_comum import *
OMB, COT, PUL = V(.20, 0, -.28), V(.20, .30, -.28), V(.20, .575, -.28)
PEGA = (.108, .046)      # centro do cabo no plano da mão: (para a frente, para o lado da palma), em m a partir do pulso. web/bracos.js usa os mesmos números
def mao(s, p):
    """mão fechada em volta do cabo: palma, quatro dedos de três falanges que dão a volta por fora do cabo e polegar por cima do indicador. (a, b, z) = frente, palma, altura"""
    k = 1 if s == 'R' else -1; n = lambda b: f'{b}.{s}'; L = lambda a, b, z=0: tuple(p + V(-k * b, a, z)); P = []
    P.append(tubo(f'palma.{s}', [L(-.036, .001), L(-.010, .001), L(.018, .002), L(.052, .000, .002), L(.092, -.004), L(.118, -.007), L(.132, -.002), L(.136, .004)], [(.0425, .0425), (.0385, .0375), (.0385, .0325), (.047, .028), (.052, .026), (.051, .021), (.044, .011), 0], n=10, bone=[{n('ante'): .85, n('mao'): .15}, {n('ante'): .4, n('mao'): .6}] + [n('mao')] * 6, paint='palma', side=(0, 0, -k), res=1.7, seed=3 * k, tampa=False, angle=50))
    # dedos: indicador em cima (+z), mindinho embaixo
    for i, (z, r, e, dz) in enumerate(((.0375, .0128, 1., .000), (.0128, .0134, 1.05, -.003), (-.0122, .0126, 1., -.005), (-.0358, .0112, .88, -.004))):
        q = lambda a, b, t: L(PEGA[0] + (a - PEGA[0]) * (e if a > .115 else 1), PEGA[1] + (b - PEGA[1]) * e, z + dz * t); M_, D_, T_ = n('mao'), n('dedos'), n('pontas')
        P.append(tubo(f'dedo{i}.{s}', [q(.098, -.002, 0), q(.123, -.006, 0), q(.143, .020, .2), q(.153, .046, .5), q(.143, .068, .7), q(.126, .084, .9), q(.098, .086, 1.), q(.079, .079, 1.2)], [(r * .9, r * .8), (r * 1.10, r * 1.18), (r * .92, r * .95), (r * 1.04, r * 1.12), (r * .90, r * .92), (r * .95, r * 1.02), (r * .88, r * .86), (r * .5, r * .45)],
                      n=6, bone=[M_, {M_: .5, D_: .5}, D_, {D_: .5, T_: .5}, T_, T_, T_, T_], paint='dedo', side=(0, 0, -k), res=2.3, seed=i + 5 * (k > 0), angle=65))
    P.append(tubo(f'polegar.{s}', [L(.010, .008, .018), L(.040, .026, .040), L(.066, .052, .057), L(.086, .082, .060), L(.106, .101, .050), L(.126, .107, .036)], [(.016, .015), (.0205, .019), (.0165, .0165), (.0158, .0150), (.0150, .0125), (.0075, .006)], n=6, bone=[n('mao'), {n('mao'): .6, n('polegar'): .4}] + [n('polegar')] * 4, paint='dedo', dois=True, front=(-k * 1., -.25, .5), res=2.1, seed=21 + k, angle=65))
    w = V(*p); return P, [(n('mao'), None, tuple(w), L(.1, 0)), (n('dedos'), n('mao'), L(.123, -.004), L(.153, .046)), (n('pontas'), n('dedos'), L(.153, .046), L(.126, .084)), (n('polegar'), n('mao'), L(.0324, .0, .045), L(.086, .06, .055))]
def braco(s, couro=False):
    """s = 'R' ou 'L'. Devolve peças e ossos. Ossos: braco, ante, mao, dedos, pontas, polegar + .R/.L"""
    k = 1 if s == 'R' else -1; m = V(k, 1, 1); o, c, p = OMB * m, COT * m, PUL * m; n = lambda b: f'{b}.{s}'; mix_ = {n('braco'): .5, n('ante'): .5}; Y = V(0, 1, 0); up = (0, 0, 1); W = lambda y, x=0, z=0: tuple(V(c[0] + x * k, y, c[2] + z)); cy, py = c[1], p[1]; P, ob = mao(s, p)
    # antebraço: cotovelo grosso, tendões e osso do pulso
    P.append(tubo(f'ante{s}', [W(cy - .04), W(cy + .06), W(cy + .13)], [(.05, .055), (.056, .058), (.046, .047)], n=9, bone=[mix_, n('ante'), n('ante')], paint='pele', front=up, res=.7, tampa=False))
    # ataduras num tubo só, com barriga e cintura irregulares; as voltas são pintadas
    P.append(tubo(f'atadura{s}', [W(py - .168, 0, .002), W(py - .160, .001), W(py - .120, .000, .002), W(py - .085, .002), W(py - .048, -.001, .001), W(py - .026, .001)], [(.0475, .0485), (.0520, .0530), (.0470, .0480), (.0450, .0445), (.0402, .0405), (.0370, .0370)], n=9, bone=n('ante'), paint='atadura', front=up, res=1.7, seed=3 * k, tampa=False))
    # ponta solta da atadura, pendurada no pulso
    if s == 'L': P.append(tubo(f'ponta{s}', [W(py - .062, .030, -.022), W(py - .070, .050, -.038), W(py - .084, .056, -.078), W(py - .076, .068, -.112)], [(.013, .0016), (.0125, .0016), (.011, .0016), (.008, .0014)], n=4, bone=n('ante'), paint='atadura', front=(1, 0, 0), res=1.5, seed=9, angle=30, soltas=True))
    if s == 'L': P.append(tubo('pegaL', [tuple(p + V(-k * PEGA[1], PEGA[0], z)) for z in (-.056, -.048, .044, .052)], [.010, .0155, .0150, .010], n=6, bone=n('mao'), paint='leather', col='#4a3022', folds=5, res=1.2))
    rasga = lambda q: q + V(0, (.024 * math.sin(q[0] * 90) + .020 * math.sin(q[2] * 70 + 1)) if q[1] > cy + .10 else 0, 0)
    if couro and s == 'R': P += couraca(k, n, mix_, W, cy, py, o)
    else: P.append(loft(f'manga{s}', [(o - Y * .08, .10, .10), (o + Y * .12, .085, .088), (c - Y * .02, .078, .084), (c + Y * .06, .082, .088), (c + Y * .115, .076, .086)], n=10, bone=[n('braco'), n('braco'), mix_, n('ante'), n('ante')], paint='trapo', front=up, two=True, shape=lambda u, v: 1 + .09 * math.sin(u * 19 + v * 7), deform=rasga, res=1.05, remendo=(2 if couro else 1) if s == 'L' else 0, seed=2 * k))
    bones = [(n('braco'), None, tuple(o), tuple(c)), (n('ante'), n('braco'), tuple(c), tuple(p))] + [(b, n('ante') if par is None else par, h, t) for b, par, h, t in ob]
    return P, bones
def couraca(k, n, mix_, W, cy, py, o):
    """braço direito depois do Barão: manga curta, três lâminas de couro de javali com crina, braçal amarrado e a presa de ouro"""
    P = []; up = (0, 0, 1); B, A = n('braco'), n('ante')
    P.append(tubo('mangaR', [W(cy - .16), W(cy - .03), W(cy + .045, 0, .002)], [(.080, .084), (.070, .076), (.062, .066)], n=8, bone=[B, mix_, A], paint='trapo', front=up, res=.8, tampa=False, seed=4))
    # ombreira: lâminas que descem do ombro ao cotovelo, cada uma saindo de baixo da outra
    for i, (y0, y1, r0, r1) in enumerate(((cy - .34, cy - .19, .098, .122), (cy - .235, cy - .100, .092, .112), (cy - .135, cy - .015, .082, .100))):
        P.append(loft(f'ombreira{i}', [(W(y0, .004, .010), r0 * .9, r0 * .92, (0, 1, 0)), (W((y0 + y1) / 2, .006, .013), (r0 + r1) / 2 * 1.02, (r0 + r1) / 2 * 1.06, (0, 1, 0)), (W(y1, .008, .010), r1, r1 * 1.02, (0, 1, -.10))], n=8, arc=(.10, .90), bone=B, paint='javali', col='#5e3a22', front=up, two=True, res=1.0, seed=i * 3, costura=(.5,) if i < 2 else (), angle=40))
    P += repete([cone(f'crina{i}', W(y, x, .098 - .006 * abs(i - 4)), (x * 2, .55, .8), h, (.0135, .006), n=3, bone=B, paint='cerda', col='#241812', res=1.3) for i, (y, x, h) in enumerate(((cy - .30, 0, .07), (cy - .265, .02, .085), (cy - .23, -.012, .08), (cy - .195, .012, .09), (cy - .16, -.008, .085), (cy - .125, .015, .08), (cy - .09, -.010, .075), (cy - .06, .010, .065), (cy - .035, -.004, .055)))])
    # braçal: aberto no cotovelo, justo no pulso, borda virada
    P.append(loft('bracal', [(W(cy + .050, .002, .006), .080, .086, (0, 1, -.15)), (W(cy + .078, .002, .003), .067, .072, (0, 1, 0)), (W(cy + .160, .001, .002), .059, .061, (0, 1, 0)), (W(py - .040), .049, .050, (0, 1, 0)), (W(py - .026), .055, .056, (0, 1, 0))], n=10, bone=A, paint='javali', col='#6a4326', front=up, two=True, res=1.25, seed=11, costura=(.30, .70), angle=40))
    for i, (y, r) in enumerate(((cy + .110, .0665), (py - .066, .0545))): P.append(tubo(f'fivela{i}', [W(y - .010), W(y - .008), W(y + .008), W(y + .010)], [(r * .96, r * .98), (r * 1.03, r * 1.05), (r * 1.03, r * 1.05), (r * .96, r * .98)], n=10, bone=A, paint='leather', col='#2a1a12', front=up, res=1.1, tampa=False, riv=((.18, .5, .82), (.5,), .006)))
    P += repete([cone(f'franja{i}', W(cy + .056, .080 * math.sin(a), .086 * math.cos(a)), (math.sin(a) * .9, -.75, math.cos(a) * .9), .055 + .018 * (i % 2), (.014, .006), n=3, front=(math.sin(a), 0, math.cos(a)), bone=A, paint='cerda', col='#3a2618', ponta='#b89a6a', res=1.3) for i, a in enumerate(np.linspace(-1.9, 1.9, 9))])
    # placa de couro nas costas da mão, presa ao braçal
    pl = lambda y, z, x: W(py + y, x, z); P.append(grid('placa', [[pl(y, z * w, x - z * z * 8) for z in (-.040, -.014, .014, .040)] for y, w, x in ((-.026, .85, .0440), (.022, .95, .0385), (.072, 1.12, .0360), (.104, .70, .0345))], bone=[{A: .6, n('mao'): .4}] + [n('mao')] * 3, paint='javali', col='#6a4326', two=True, res=1.5, seed=17, angle=35))
    # presa de ouro: engastada no braçal pelo lado de fora, sobe curva para a frente, acima do punho
    P.append(tubo('presa', [W(py - .115, .026, .034), W(py - .085, .040, .060), W(py - .040, .050, .092), W(py + .010, .046, .126), W(py + .052, .028, .154), W(py + .070, .002, .176)], [.0215, .0225, .0200, .0155, .0095, 0], n=7, bone=A, paint='ouro', front=(0, -.6, .8), res=1.7, tampa=False, angle=60, glow=.34)); P.append(tubo('virola', [W(py - .102, .032, .045), W(py - .094, .037, .053), W(py - .078, .043, .065)], [.0255, .0280, .0245], n=7, bone=A, paint='metal', tint='#6a6f6a', rust=.5, front=(0, -.6, .8), res=1.4, tampa=False))
    return P
def corpo(couro=False):
    PR, bR = braco('R', couro); PL, bL = braco('L', couro)
    # dedos e polegares: a mão esquerda usa a mesma pintura da direita, sobra textura para o resto
    dir_ = {q.name[:-2]: q for q in PR if q.name[-2:] == '.R'}
    for q in PL:
        if q.name[-2:] == '.L' and q.name[:4] in ('dedo', 'pole'): q.share = dir_[q.name[:-2]]; q.dup = [True] * len(q.f)
    return PR + PL, [('raiz', None, (0, 0, -.28), (0, .1, -.28))] + [(b, p or 'raiz', h, t) for b, p, h, t in bR + bL]
SUJO = '#2a1c16'
@painter
def pele(c, col='#b48a70', col2='#7a4a4a', seed=0):
    skin(c, col, col2, seed); c.over(rgb(SUJO), sm(.50, .70, c.noise(20, 4, seed + 7)) * .7); c.mul(1 + .30 * sm(.62, .8, c.streak(26, 5, 2, seed + 1)))
@painter
def dedo(c, seed=0, dois=False):
    """dedo sujo: vincos nas juntas, nó dos dedos claro, unha curta com terra embaixo. u = .5 é o lado de fora; v vai da raiz à ponta"""
    pele(c, '#bd9076', '#84504a', seed); fora = sm(.36, .14, np.abs(c.u - .5)); c.dark(sm(.10, .34, np.abs(c.u - .5)), .62)
    for j, w in ((.27, .055), (.58, .045), (.80, .035)) if not dois else ((.36, .06), (.66, .05)):
        d = c.v - j; c.mul(1 + .75 * sm(w, .0, np.abs(d)) * fora); c.over(rgb('#7a2e2a'), sm(w * .8, 0, np.abs(d)) * fora * .30)
        for q in (-.022, 0, .022): c.dark(sm(.0085, .002, np.abs(d - q + .006 * np.sin(c.u * 30))) * fora, .65)
    a, b = (.885, .055) if not dois else (.86, .075); x, y = (c.u - .5) / .125, (c.v - a) / b; r = np.maximum(np.abs(x), np.abs(y)) * .5 + np.hypot(x, y) * .5; c.dark(sm(1.25, 1.0, r), .8); c.over(rgb('#c9b18e') * (.7 + .6 * c.noise(60, 2)[:, None]), sm(.92, .80, r)); c.over(rgb(SUJO) * .5, sm(.92, .80, r) * sm(.35, .75, y)); c.dark(sm(.10, .0, c.v), .6)
@painter
def palma(c, seed=0):
    """costas da mão: tendões que vão até os nós, tira de pano dando a volta e passando entre o polegar e o indicador"""
    pele(c, '#b98c72', '#7c4b48', seed); dorso = sm(.27, .20, np.abs(c.u - .5)); x = (c.u - .5) * 4; tend = np.abs((x * 2.05 + .5) % 1 - .5) * 2; c.mul(1 + (.55 * sm(.5, .0, tend) - .30 * sm(.6, 1., tend)) * dorso * sm(.45, .75, c.v)); c.H += .004 * sm(.6, 0, tend) * dorso
    k = sm(.80, .90, c.v); c.mul(1 + .5 * k * sm(.55, .1, tend) * dorso); c.dark(k * sm(.55, .9, tend), .8)
    C, H = c.C.copy(), c.H.copy(); borda = .64 + .06 * np.sin(c.u * 6.28 * 1 + 1.0) + .02 * np.sin(c.u * 40); atadura(c, seed); f = sm(borda + .012, borda - .012, c.v); c.C = C * (1 - f)[:, None] + c.C * f[:, None]; c.H = H * (1 - f) + (c.H + .006) * f; c.dark(sm(.05, 0, c.v - borda) * (c.v > borda), .75)
@painter
def atadura(c, seed=0, soltas=False):
    """faixa de pano velha: voltas tortas de larguras diferentes, borda desfiada, encardido e sangue seco"""
    w = (c.noise(7, 3, seed) - .5) * 3.2; f = (c.t / .026 + c.u + .55 * np.sin(2 * math.pi * c.u + seed) + w) % 1 if not soltas else c.v * 0 + .5
    c.col(rgb('#7d7056'), rgb('#cdbf9a'), sm(.25, .75, c.noise(13, 4, seed))); c.mul(.74 + .5 * c.streak(8, 90, 2, seed)); c.mul(.62 + .55 * sm(0, .7, f)); c.dark(sm(.13, .03, f + (c.noise(70, 2, seed) - .5) * .10), .72); c.mul(1 + .35 * sm(.86, .96, f)); c.H += .0045 * sm(0, .9, f)
    c.over(rgb('#4a1a18'), sm(.62, .76, c.noise(15, 4, seed + 9)) * .7); c.over(rgb('#3a3226'), sm(.52, .72, c.noise(17, 4, seed + 2)) * .65)
@painter
def trapo(c, col='#5c4a3a', remendo=0, seed=0):
    """manga de lã crua. remendo: 1 = retalho torto de saco, mal alinhavado; 2 = couro bem cortado, costura dupla"""
    cloth(c, col, '#3c3040', 6, .02, k=.9, seed=seed); r = c.noise((22, 22, 22), 3, 4); c.dark(sm(.60, .70, r) * sm(.55, .95, c.v), .9); c.mul(1 + .35 * sm(.4, .6, c.noise(40, 2, 8)) - .12)
    if not remendo: return
    s, t = (c.u - .50) * c.w, (c.v - .765) * c.h
    if remendo == 1: a = .30; x, y = s * math.cos(a) - t * math.sin(a), s * math.sin(a) + t * math.cos(a); d = np.maximum(np.abs(x) - .040 - .005 * np.sin(y * 60), np.abs(y) - .032 - .005 * np.sin(x * 70)); cor = rgb('#6e5c3a'); tr = c.detail('Fabric030', 4, 1.2) * .8
    else: x, y = s, t; d = np.hypot(np.maximum(np.abs(x) - .034, 0), np.maximum(np.abs(y) - .034, 0)) - .018; cor = rgb('#5c3820'); tr = .35 + 1.1 * c.streak(70, 20, 2, 3)
    m = sm(.002, -.002, d); C = np.clip(cor * (.55 + .9 * c.noise(24, 3, 5)[:, None]) * np.asarray(tr)[:, None] * 1.1, 0, 1); c.over(C, m); c.H += .010 * m; c.dark(sm(.010, .0, np.abs(d)), .75)
    p = np.where(np.abs(x) / .040 > np.abs(y) / .032, y, x) / (.026 if remendo == 1 else .0165) + .3 * (remendo == 1) ; q = np.abs(p % 1 - .5) * 2
    if remendo == 1: c.over(rgb('#d0c49a'), sm(.30, .16, q) * sm(.013, .010, np.abs(d + .001)) * .8)
    else:
        c.over(rgb('#d8c890'), sm(.60, .45, q) * sm(.0052, .0030, np.abs(d + .0085)))
def lanterna():
    """origem = argola de cima (onde a mão ou a tira do pulso segura)"""
    P = []; z = -.02
    P.append(loft('argola', [(V(math.sin(rad(a)) * .032, 0, -.03 + math.cos(rad(a)) * .034), .0055, .0055) for a in (-170, -120, -60, 0, 60, 120, 170)], n=4, paint='metal', tint='#6a716c', rust=.6, bone='r', front=(0, 1, 0)))
    P.append(loft('alca', [(V(math.sin(rad(a)) * .085, 0, -.155 + math.cos(rad(a)) * .10), .006, .006) for a in (-145, -100, -50, 0, 50, 100, 145)], n=4, paint='metal', tint='#6a716c', rust=.6, bone='r', front=(0, 1, 0)))
    d = -.06; P.append(lathe('teto', [(.125, -.235 + d), (.118, -.225 + d), (.07, -.165 + d), (.035, -.13 + d), (.028, -.105 + d), (0, -.10 + d)], n=6, paint='metal', tint='#6f7a74', rust=.6, bone='r', res=1.3, angle=40)); P.append(lathe('vidro', [(.072, -.425 + d), (.092, -.235 + d)], n=5, paint='glass', glow=1., bone='r', res=1.5, angle=30)); P.append(lathe('base', [(0, -.47 + d), (.10, -.47 + d), (.105, -.445 + d), (.078, -.42 + d), (0, -.415 + d)], n=6, paint='metal', tint='#6f7a74', rust=.6, bone='r', angle=40))
    for i in range(5): a = 2 * math.pi * (i / 5 - .5); P.append(loft(f'haste{i}', [(V(math.sin(a) * .076, -math.cos(a) * .076, -.43 + d), .007, .007), (V(math.sin(a) * .097, -math.cos(a) * .097, -.23 + d), .007, .007)], n=4, paint='metal', tint='#5a625e', rust=.6, bone='r'))
    return P
@painter
def glass(c): d = np.abs(c.u * 5 % 1 - .5) * 2; c.col(rgb('#0a8a72'), rgb('#c4fff0'), sm(.75, .1, np.abs(c.v - .42) * 1.7) * (.5 + .5 * c.noise(16, 3, 2)) * 1.1); c.dark(sm(.72, .95, d), .85); x = np.minimum(np.abs((c.u * 5 % 1) - c.v), np.abs((c.u * 5 % 1) - 1 + c.v)); c.dark(sm(.075, .04, x), .8)
def forcado():
    """forcado de estábulo: dois dentes, cabo de freixo torto, amarração de couro. Cabo em z, dentes espalhados em x, curva para +y (costas voltadas ao jogador)."""
    P = [loft('cabo', [((0, 0, -.62), 0, 0), ((.004, 0, -.61), .019, .019), ((.010, 0, -.35), .0205, .0205), ((.002, 0, -.05), .019, .019), ((-.006, .002, .25), .0195, .0195), ((0, 0, .50), .021, .021), ((0, 0, .56), .023, .023), ((0, 0, .565), 0, 0)], n=8, bone='r', paint='wood', col='#7a5232', res=1.3)]
    P.append(loft('couro', [((0, 0, -.09), .0225, .0225), ((0, 0, -.07), .025, .025), ((0, 0, .06), .0245, .0245), ((0, 0, .08), .0225, .0225)], n=8, bone='r', paint='leather', col='#3c281e', folds=6, res=1.5)); P.append(loft('luva', [((0, 0, .47), .0245, .0245), ((0, 0, .48), .029, .029), ((0, 0, .585), .026, .026), ((0, 0, .60), .020, .018)], n=8, bone='r', paint='metal', tint='#6f7672', rust=.7, res=1.4))
    P.append(tubo('corda', [(0, 0, .440), (0, 0, .446), (0, 0, .476), (0, 0, .482)], [.0205, .0262, .0268, .0225], n=8, paint='tira', col='#8a7548', passo=.0085, incl=.1, k=.9, tampa=False, res=1.5))
    # dentes em concha para o jogador, afinando até a ponta
    for s in (-1, 1): P.append(tubo('dente' + 'RL'[s > 0], [(-.006 * s, 0, .575), (.045 * s, .004, .610), (.080 * s, .012, .662), (.084 * s, .016, .78), (.074 * s, .000, .92), (.064 * s, -.040, 1.06)], [(.016, .015), (.0165, .0145), (.0155, .0135), (.0142, .0120), (.0110, .0092), 0], n=6, paint='fio', corte=.15, tint='#98a29c', rust=.55, seed=4 + s, eixo=False, res=1.6, angle=70, tampa=False))
    return P
if __name__ == '__main__':
    so = os.environ.get('SO', '').split(); quer = lambda n: not so or n in so; vazio = {'idle': (1., 1, lambda t: ({}, (0, 0, 0)))}      # SO="bracos bracos2" constrói só esses
    for nm, couro in (('bracos', False), ('bracos2', True)):
        if quer(nm): P, B = corpo(couro); build(nm, P, B, 512, ground=False, ao_dist=.05, ao_pow=.7, anims=vazio)
    if quer('lanterna'): build('lanterna', lanterna(), None, 256, ground=False, ao_dist=.2)
    if quer('g_estabulo'): build('g_estabulo', forcado(), None, 256, ground=False, ao_dist=.15)
