"""Horizonte: as cinco casas vistas de muito longe, só silhueta contra o céu violeta. Saída: web/assets/horizonte.json ({pecas: {solar, coruja, sapo, lampreia, pavilhao}}).
Base no zero, frente para -Y (+Z no jogo), 45 a 70 m de altura, até 900 triângulos cada, poucas janelas acesas. Usa as ferramentas e o forno de z_pecas.py.
Cada casa tem a cara do dono: cão de orelha cortada, coruja, sapo-boi afundado, boca de lampreia, cabeça de javali e galhada."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from z_pecas import *
PECAS.clear(); LM, LT, LP, LJ = 'longe_muro', 'longe_telha', 'longe_pedra', 'longe_janela'; I = np.eye(3); SC = .15
def olho(x, y, z, w, h, rot=0, m=LJ, tilt=0, n=0):
    """janela solta, virada para -Y. n > 0: redonda, de n lados"""
    M = eul(0, 0, rot) @ eul(tilt, 0, 0); P = [(-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5)] if not n else [(.5 * math.sin(2 * PI * i / n), -.5 * math.cos(2 * PI * i / n)) for i in range(n)]; add(m, [M @ V(a * w, 0, b * h) + V(x, y, z) for a, b in P], [list(range(len(P)))], [[(a * .5 + .3, b * .5 + .3) for a, b in P]], 30)
def bloco(x, y, z, w, d, h, rot=0, tilt=(0, 0), afina=1., m=LM): bx(m, (x, y, z), (w, d, h), rot, tilt, SC, afina)
def torre(pts, rs, n=8, m=LM, dentes=0, alt=2.2, sc=SC, **k):
    """torre por qualquer caminho; dentes: ameias em volta da boca"""
    P = haste(m, pts, rs, n, sc, ang=50, tampa=True, **k); d = un(P[-1] - P[-2]); x = un(np.cross(d, V(0, 1, 0) if abs(d[1]) < .9 else V(1, 0, 0))); y = np.cross(d, x); r = rs[-1]
    for i in range(dentes): a, b = 2 * PI * (i + .1) / dentes, 2 * PI * (i + .62) / dentes; e = lambda t, h: P[-1] + (x * math.cos(t) + y * math.sin(t)) * r * .97 + d * h; add(LP, [e(a, -.2), e(b, -.2), e(b, alt), e(a, alt)], [[0, 1, 2, 3]], [[(0, 0), (.3, 0), (.3, .4), (0, .4)]], 30)
    return P
def aguas(x, y, z, w, d, h, rot=0, m=LT, bei=1.2, cai=0., ponta=0.):
    """telhado de duas águas com a cumeeira ao longo de y local (a empena olha para a frente). ponta: quanto a cumeeira avança"""
    g = quadro_((x, y, z), eul(0, 0, rot)); W, D = w / 2 + bei, d / 2 + bei; v = [g(-W, -D, -bei * .8), g(W, -D, -bei * .8), g(W, D, -bei * .8), g(-W, D, -bei * .8), g(0, -D - ponta, h), g(0, D, h), g(-W * .46, -D - ponta * .4, h * .46 - cai), g(W * .46, -D - ponta * .4, h * .46 - cai), g(W * .46, D, h * .46 - cai), g(-W * .46, D, h * .46 - cai)]
    L = math.hypot(W, h) * SC; u = lambda a, b: [(0, 0), (D * 2 * SC, 0), (D * 2 * SC, L / 2), (0, L / 2)]; add(m, v, [[3, 0, 6, 9], [9, 6, 4, 5], [1, 2, 8, 7], [7, 8, 5, 4]], [u(0, 0)] * 4, 25); add(LM, [g(-w / 2, -d / 2, -bei), g(w / 2, -d / 2, -bei), g(w * .25, -d / 2, h * .46 - cai), g(-w * .25, -d / 2, h * .46 - cai), g(0, -d / 2, h * .97), g(-w / 2, d / 2, -bei), g(w / 2, d / 2, -bei), g(w * .25, d / 2, h * .46 - cai), g(-w * .25, d / 2, h * .46 - cai), g(0, d / 2, h * .97)], [[0, 1, 2, 3], [3, 2, 4], [6, 5, 8, 7], [7, 8, 9]], [[(0, 0), (w * SC, 0), (w * .75 * SC, h * .4 * SC), (w * .25 * SC, h * .4 * SC)], [(0, 0), (w * SC / 2, 0), (w * SC / 4, h * SC / 2)]] * 2, 30)
def morro(seed, r, h, n=22, y=0., m=LP): casco(m, random.Random(seed), (0, y, 0), (r, r * .75, h), n, .10, caixa=.8, ang=26)
@peca_('solar', 'horizonte')
def _():
    """Solar do Escudo Raspado: degraus severos, simétricos demais. O corpo do alto é uma cabeça de cão: duas orelhas em pé, dois olhos acesos, o escudo raspado no lugar do focinho"""
    morro(3, 44, 7); bloco(0, 0, -4, 66, 30, 17, afina=.97); bloco(0, 1, 13, 46, 24, 13, afina=.96); bloco(0, 2, 26, 27, 18, 21, afina=.90); [bloco(s * 28, -2, -4, 13, 34, 27, afina=.92) for s in (-1, 1)]
    for s in (-1, 1):
        for i, w in enumerate((11.4, 8.0, 4.6, 1.9)): bloco(s * 28, -2, 23 + i * 3.2, w, 30 - i, 3.3)          # empena em degrau
        for i, w in enumerate((8.2, 5.4, 2.6)): bloco(s * 17, 1, 26 + i * 3., w, 20, 3.1)
        torre([(s * 8.0, 2, 44), (s * 9.4, 1.6, 51.5), (s * 12.0, 1.2, 60), (s * 14.6, 1.0, 69)], [6.4, 5.6, 3.1, 0], 4, LT); torre([(s * 13.1, -7.5, 8), (s * 13.0, -7.3, 43), (s * 13, -7.3, 44.5)], [2.0, 1.7, 2.3], 6); torre([(s * 13, -7.3, 44.5), (s * 13, -7.3, 52)], [2.2, 0], 6, LT)
        olho(s * 5.0, -7.45, 41.2, 3.2, 1.7, 0); torre([(s * 34.3, -18, -4), (s * 34.2, -18, 20), (s * 34.2, -18, 22)], [3.3, 2.8, 3.6], 7, dentes=6); torre([(s * 34.2, -18, 22), (s * 34.2, -18, 32)], [2.7, 0], 7, LT); [bloco(s * x, -15.6, 13, 2.2, 1.6, 2.3) for x in (4, 9.5, 15, 20)]
    bloco(0, 2, 46.6, 24, 16, 2.); aguas(0, 2, 48, 14, 14, 6.5, bei=.4)
    o = [(-5.6, 8.2), (5.6, 8.2), (5.6, 1), (4.2, -3.8), (0, -8.2), (-4.2, -3.8), (-5.6, 1)][::-1]; add(LP, [(a, -8.6 + b * .03, 31 + b) for a, b in o] + [(a * 1.0, -6.4, 31 + b) for a, b in o], [list(range(7))] + [[(i + 1) % 7, i, i + 7, (i + 1) % 7 + 7] for i in range(7)], [[(a * .1, b * .1) for a, b in o]] + [[(0, 0), (.4, 0), (.4, .2), (0, .2)]] * 7, 30)
    add(LT, [(a * 1.26, -7.62 - .06 * (b < -3), 30.9 + b * 1.2) for a, b in o], [list(range(7))], [[(a * .1, b * .1) for a, b in o]], 30, [.06] * 7)          # sombra em volta: sem ela o escudo some na névoa
    for i, x in enumerate((-3.0, -.2, 2.6)): add(LT, [(x - 1.5, -8.98, 26.6 + abs(x) * .4), (x - .5, -8.98, 26.2), (x + 2.1, -8.98, 36.6), (x + 1.0, -8.98, 37.4)], [[0, 1, 2, 3]], [[(0, 0), (.1, 0), (.1, 1), (0, 1)]], 30, [.05] * 4)
    olho(0, -15.25, 3.4, 5.4, 9, m=LT); olho(-6.4, -11.3, 20.5, 1.5, 3.2); olho(28.1, -18.9, 16, 1.7, 3.4)
@peca_('coruja', 'horizonte')
def _():
    """Torre da Vigília: fina demais para ficar em pé. A coroa tombou para o lado, como cabeça de coruja que escuta, com as duas rosáceas por olhos"""
    morro(9, 20, 8, 20); torre([(0, 0, -3), (0, 0, 8), (-.7, 0, 21), (.7, 0, 34), (0, 0, 43.5), (.5, 0, 47)], [6.2, 3.8, 2.9, 2.5, 2.8, 5.4], 9); M = eul(0, 13, 0); g = quadro_((.6, 0, 46.5), M)
    haste(LM, [g(0, 0, 0), g(0, 0, 2.2), g(0, 0, 11), g(0, 0, 12.4)], [6.0, 7.2, 6.7, 7.5], 10, SC, ang=50); haste(LT, [g(0, 0, 12.2), g(0, .6, 15.4), g(0, .9, 17.0)], [7.6, 3.6, 0], 10, SC, ang=40)
    for s in (-1, 1): torre([g(s * 4.6, 0, 11.6), g(s * 6.8, 0, 16.5), g(s * 9.6, .2, 22.4)], [3.3, 2.1, 0], 5, LT)
    for s in (-1, 1):                                       # rosácea: aro de pedra, vidro aceso, pupila
        c = lambda r, y, n=10: [g(s * 3.1 + r * math.sin(2 * PI * i / n), y - .10 * abs(s * 3.1 + r * math.sin(2 * PI * i / n)) * -.55, 6.6 + r * math.cos(2 * PI * i / n)) for i in range(n)]; a, b = c(3.3, -7.3), c(2.5, -7.75); add(LP, a + b, [[(i + 1) % 10, i, i + 10, (i + 1) % 10 + 10] for i in range(10)], [[(0, 0), (.3, 0), (.3, .2), (0, .2)]] * 10, 30); add(LJ, b, [list(range(10))[::-1]], [[(.3, .3)] * 10], 30); add(LT, c(.95, -7.95, 6), [list(range(6))[::-1]], [[(.3, .3)] * 6], 30)
    haste(LP, [g(0, -6.6, 5.4), g(0, -9.0, 3.6), g(0, -8.0, .8)], [1.5, 1.0, 0], 4, SC, dobra=True); [haste(LP, [g(s * .8, -7.4, 9.2), g(s * 7.2, -5.6, 12.2)], [.9, .5], 4, SC) for s in (-1, 1)]
    for x, y, z, r, h, a in ((3.3, -1, 29, 1.6, 6, 1), (-3.5, .5, 19, 1.9, 7, -1), (3.6, 1, 11.5, 2.1, 6, 1)): torre([(x * .55, y, z - 5), (x, y, z), (x * 1.08, y, z + h)], [.5, r, r * .95], 6); torre([(x * 1.08, y, z + h), (x * 1.12, y, z + h + 5.5)], [r * 1.35, 0], 6, LT)
    for a in (.5, 2.3, 3.9, 5.5): haste(LP, [pol(a, 13.5, -3), pol(a, 11.2, 8), pol(a, 6.0, 15.5), pol(a, 3.0, 17.5)], [1.6, 1.2, 1.0, .8], 4, SC); torre([pol(a, 11.4, 7.5), pol(a, 11.6, 14)], [1.2, 0], 4, LT)
    olho(.1, -3.0, 26.5, .9, 2.4); olho(-3.65, -1.55, 23, .8, 1.8); haste(LP, [(3.6, 0, 11.4), (14, 2, 10)], [.45, .45], 3, SC); torre([(14.5, 2, -3), (14.2, 2, 11), (14.2, 2, 12)], [2.4, 1.9, 2.5], 7, dentes=6, alt=1.5)
@peca_('sapo', 'horizonte')
def _():
    """Casarão da Sede: largo, inchado, afundando de um lado. Duas cúpulas por olhos, um avarandado comprido por boca, o papo na frente"""
    M = eul(0, 0, 0) @ eul(2, 6, 0); g = quadro_((0, 0, -5), M); F = lambda u, t: 1 + .05 * math.sin(2 * PI * 3 * u + 2 * t); ov = lambda m, x, y, rs, k, n=14, s=.62, **w: haste(m, [g(x, y, z) for z, _ in rs], [r * k for _, r in rs], n, SC, F, 45, achata=s, **w)
    ov(LM, 0, 4, [(-2, 41), (5, 43.5), (13, 42.5), (17, 39)], 1., 16); ov(LT, 0, 4, [(16.4, 42), (20, 37), (27, 27), (33, 16), (35.5, 0)], 1., 16)
    for s, r, h in ((-1, 10.5, 1.0), (1, 9.2, .92)):       # olhos: tambor, cúpula de cebola, fenda acesa
        x = s * 19.5; ov(LM, x, -4, [(18, .92), (29, 1.0), (31, 1.08)], r, 11, 1.); ov(LT, x, -4, [(30.4, 1.16), (34 * h + 2, 1.20), (39 * h + 1, .92), (43 * h, .42), (45 * h + .5, .13), (51 * h, 0)], r, 11, 1.); a = V(*g(x, -4 - r * 1.05, 25.2)); olho(a[0], a[1], a[2], 8.6, 2.1, tilt=0, n=8); olho(a[0], a[1] - .25, a[2], 1.5, 2.4, m=LT)
    haste(LM, [g(0, -23, -3), g(0, -25.5, 3), g(0, -24.5, 8), g(0, -21, 11)], [17, 18.5, 15.5, 9], 12, SC, F, 50, achata=.62); haste(LT, [g(0, -21, 10.6), g(0, -20, 13), g(0, -17, 15)], [11.5, 7, 0], 12, SC, None, 40, achata=.6)
    for i in range(13): x = -30 + i * 5.0; y = -.62 * math.sqrt(max(0, 43 ** 2 - x * x)) + 3.4; a = g(x, y - .5, 12.8 + .012 * x * x * .30); olho(a[0], a[1], a[2], 3.2, 3.6, rot=x * .75, m=LT if i not in (2, 9, 10) else LJ)          # boca: arcada torta de ponta a ponta
    for i in range(11): x = -32.5 + i * 6.5; y = -.62 * math.sqrt(max(0, 43.6 ** 2 - x * x)) + 3.0; haste(LP, [g(x, y - .8, 10.2), g(x, y - .8, 16.6)], [.8, .7], 3, SC)
    for x, y, h, t in ((-36, 6, 30, -9), (37, 2, 24, 12), (4, 10, 43, 7), (-8, 12, 40, -5)): torre([g(x, y, 6), g(x + t * .12, y, h * .7), g(x + t * .5, y, h)], [3.0, 2.3, 2.6] if h < 35 else [1.8, 1.5, 1.9], 6); torre([g(x + t * .5, y, h), g(x + t * .8, y, h + 6.5)], [3.4, 0] if h < 35 else [2.2, 0], 6, LT)
    [casco(LP, random.Random(i), (x, y, -1), (r, r * .7, h), 11, .1) for i, (x, y, r, h) in enumerate(((-41, -14, 9, 5), (38, -20, 11, 4), (12, -38, 7, 3)))]
@peca_('lampreia', 'horizonte')
def _():
    """Castelo da Enchente: um anel de torres em gancho, dentes para dentro, erguido da água como boca aberta. As sete guelras ficam na frente"""
    N = 16; R0, inc = 27, 21.; c = lambda a, r=R0: V(math.cos(a) * r * 1.12, math.sin(a) * r * .86, 0); alto = lambda a: 6.5 + inc * (.5 + .5 * math.sin(a)) ** 1.1 * 1.25
    v, f, uv = [], [], []
    for i in range(N):                                      # muralha em anel: mais alta no fundo, para a boca se ver de frente
        a = 2 * PI * i / N; h = alto(a); v += [c(a, R0 + 5.5) - V(0, 0, 5), c(a, R0 + 3.0) + V(0, 0, h * .55), c(a, R0 + 3.6) + V(0, 0, h), c(a, R0 - 1.0) + V(0, 0, h - .6), c(a, R0 - 4.5) - V(0, 0, 5)]
    for i in range(N):
        k = (i + 1) % N
        for j in range(4): f.append([i * 5 + j, k * 5 + j, k * 5 + j + 1, i * 5 + j + 1]); uv.append([(i * 1.4, j * 1.3), (i * 1.4 + 1.4, j * 1.3), (i * 1.4 + 1.4, j * 1.3 + 1.3), (i * 1.4, j * 1.3 + 1.3)])
    add(LM, v, f, uv, 40)
    for i in range(N):                                      # dentes grandes: torres curvas
        a = 2 * PI * (i + .5) / N; fu = .5 + .5 * math.sin(a); h = alto(a); L = (9 + 17 * fu ** 1.4) * (1.0 if i % 2 else .72); r = 3.1 if i % 2 else 2.3; o = c(a, R0 + 1.4); d = -un(c(a)); haste(LP if i % 2 else LM, [o + V(0, 0, h - 3), o + V(0, 0, h + L * .42) - d * 1.4, o + d * (2.0 + 3 * fu) + V(0, 0, h + L * .80), o + d * (6.5 + 6 * fu) + V(0, 0, h + L)], [r, r * .84, r * .46, 0], 5, SC, ang=55)
    for i in range(11): a = 2 * PI * i / 11 + .2; fu = .5 + .5 * math.sin(a); o = c(a, R0 - 2.2) + V(0, 0, alto(a) - 5); d = -un(c(a)); haste(LP, [o, o + d * (5 + 2 * fu) + V(0, 0, 3 + 2 * fu), o + d * (8.5 + 2 * fu) + V(0, 0, 8 + 5 * fu)], [1.5, 1.0, 0], 4, SC, dobra=True)
    torre([(0, 3, -5), (-1.6, 3, 14), (1.8, 3, 29), (.4, 3, 40), (2.4, 2, 50)], [5.2, 3.6, 2.7, 1.9, 0], 7, LM); olho(.95, .15, 25.5, 1.3, 3.4); olho(.9, .9, 33.5, .9, 2.2)
    for i in range(7): a = -PI / 2 + (i - 3) * .30; p = c(a, R0 + 4.6); h = alto(a) * .30 + 1.0; olho(p[0], p[1] - .5, h, 2.9, 2.9, rot=math.degrees(a) + 90, tilt=-12, m=LJ if i in (1, 4) else LT, n=8)
    for a, r, h in ((2.6, 38, 17), (.45, 39, 13), (-.55, 37, 8)): p = c(a, r); torre([p - V(0, 0, 5), p + V(0, 0, h * .6), p + V(-p[0] * .03, 0, h)], [2.7, 2.1, 2.7], 6, dentes=6, alt=1.6); q = c(a, R0 + 3); haste(LP, [p + V(0, 0, h * .55), q + V(0, 0, h * .55)], [.8, .8], 4, SC)
@peca_('pavilhao', 'horizonte')
def _():
    """Pavilhão de Caça: telhados em ponta como lombo de javali, presas cruzadas na empena, galhada na cumeeira"""
    morro(5, 40, 6, 22); bloco(0, 2, -4, 30, 44, 17, afina=.98); bloco(0, 2, 13, 27, 42, 6); aguas(0, 2, 18, 27, 42, 31, bei=2.8, cai=2.6, ponta=5); [bloco(s * 25, 8, -4, 22, 24, 13, afina=.97) for s in (-1, 1)]; [aguas(s * 25, 8, 9, 22, 24, 20, rot=0, bei=2.2, cai=1.6, ponta=3) for s in (-1, 1)]
    for s in (-1, 1):
        haste(LP, [(s * 9.5, -26, 25), (s * 6, -28.5, 36), (-s * 1.0, -28.5, 46), (-s * 7.5, -28, 54.5), (-s * 10.5, -27, 62)], [1.5, 1.75, 1.5, 1.0, 0], 5, SC, ang=60)          # presas cruzadas
        haste(LP, [(s * 10.5, -21.5, 12), (s * 15.5, -26.5, 11.5), (s * 18.5, -28, 17), (s * 17.5, -27, 24)], [1.9, 1.7, 1.2, 0], 5, SC, ang=60)                              # presas da porta
        G_ = [V(s * 1.0, 12, 47), V(s * 7.0, 12, 53), V(s * 12.5, 11, 60.5), V(s * 11.5, 10, 69)]; haste(LP, G_, [1.15, 1.0, .75, 0], 4, SC, ang=60)                                # galhada
        for b, e in ((G_[1], (s * 5.5, 9, 61.5)), (G_[1] * .5 + G_[2] * .5, (s * 16.5, 11, 58.5)), (G_[2], (s * 18.5, 11, 65.5))): haste(LP, [b, V(*e)], [.72, 0], 3, SC, dobra=True)
        for y in (-3, 19): haste(LP, [(s * 25, y - 9, 28), (s * (25 + 2.5), y - 10, 33.5), (s * (25 + 7), y - 10, 36.5)], [.9, .7, 0], 4, SC, dobra=True)
        torre([(s * 14.8, 21, 8), (s * 15.4, 21, 36), (s * 15.4, 21, 37.5)], [2.2, 1.7, 2.3], 6); [viga(LP, (s * x, -19.6, 13), (s * x * .62, -19.6, 13 + 27 * (1 - x / 14)), .9) for x in (12, 5)]
        for i in range(6): x = s * (17 + i * 4.3); torre([(x, -16 + i * 1.3, -4), (x + s * .3, -16 + i * 1.3, 8.5 + (i * 37 % 5) * .55)], [1.5, 0], 4, LM)
    olho(0, -19.4, 29.5, 6.4, 6.4, n=10); olho(0, -19.9, 29.5, 1.0, 6.6, m=LT); olho(0, -19.9, 29.5, 6.6, 1.0, m=LT); olho(0, -20.35, 4.6, 7, 9.5, m=LT); olho(0, -20.55, 3.2, 3.4, 6.2); olho(-25, -4.3, 13.5, 2.6, 3.6); [haste(LT, [(0, y, z), (0, y + 2.5, z + 5.2)], [1.2, 0], 3, SC) for y, z in ((-14, 48.2), (-8, 48.4), (-2, 48.4), (4, 48.4))]
if __name__ == '__main__': grava_pecas('horizonte.json', list(PECAS), 6 if os.environ.get('RAPIDO') else 64, dist=14., passo=260.)
