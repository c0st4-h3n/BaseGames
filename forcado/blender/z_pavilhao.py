"""Pavilhão de caça do Barão. Sul: pátio murado com fogueira, couros e canis. Meio: salão comprido de troféus, com roupas de camponês entre as cabeças.
Oeste do salão: despensa escondida atrás de tábuas. Leste: nicho do altar. Norte: sala do Barão, com a lareira em forma de boca de javali."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from z_comum import *
area(ret=[(-11.6, -23.6, 11.6, -5.2), (-1.9, -30.2, 1.9, -23), (-1.5, -6, 1.5, -3), (-4.2, -3.8, 4.2, 20.1), (-9.6, 6.2, -5.0, 10.8), (-5.2, 7.8, -4, 9.2), (4, 11.9, 8.6, 16.1), (-1.6, 20, 1.6, 21.4), (-8.7, 21.2, 8.7, 34.6)],
     tret=[(-3, -30, 3, -22), (-2.2, -24, 2.2, -4), (-14, -5, 14, 38), (-13, 5, 13, 38)], tcap=[((0, -15), (0, -15), 4.4)], relevo=.5, lim=(-24, 24, -36, 42), parede=1.8, parede2=3.5, lixo=.6)
terrain(passo=2.0); fura_chao((-10.6, -4.6, 10.6, 37))
VX, VY = 4.5, 9.0                                   # meia largura do salão e da sala do Barão
# ================================================================ pátio
MU = 3.6
def estacas(a, b, seed=0):
    """muro de pedra baixo com paliçada de troncos por cima"""
    a, b = V(*a), V(*b); L = np.linalg.norm(b - a); d = (b - a) / L; q = random.Random(seed); wall(a, b, 1.7, .8, .04, m='musgo', seed=seed, step=2.2)
    for i in range(int(L / .62)):
        p = a + d * (.31 + i * .62); h = 1.6 + q.uniform(1.5, 2.3); part('casca', loft('e', [((0, 0, 1.4), .27, .25), ((0, 0, h - .45), .25, .23), ((q.uniform(-.05, .05), q.uniform(-.05, .05), h), 0, 0)], n=5), .7, (*p, Hh(*p)), q.uniform(0, 90), 50)
estacas((-12.2, -24.2), (-12.2, -5.0), 1); estacas((12.2, -5.0), (12.2, -24.2), 2); estacas((-12.2, -24.2), (-2.5, -24.2), 3); estacas((2.5, -24.2), (12.2, -24.2), 4)
# porteira: dois troncos com presas gigantes e crânio
P0 = Loc(0, -24.2, 180, 0.)
for k in (-1, 1): part('casca', loft('t', [((k * 2.35, -24.2, -.3), .46, .46), ((k * 2.3, -24.2, 2.4), .38, .38), ((k * 2.2, -24.2, 5.2), .32, .32), ((k * 2.2, -24.2, 5.4), 0, 0)], n=8), .7, (0, 0, 0)); col(k * 2.35, -24.2, .75); tubo('z_osso', [(k * 2.2, -24.5, 4.3), (k * 3.4, -24.7, 4.7), (k * 3.9, -24.6, 6.0), (k * 3.2, -24.4, 7.2)], [.26, .24, .16, 0.], 7, 1.)
viga('casca', (-2.9, -24.2, 4.75), (2.9, -24.2, 4.7), .42); cranio(Loc(0, -24.5, 0, 0.), 0, 0, 4.95, 2.5, tilt=-14, chifre=.8); Loc(0, -24.5, 0, 0.).escudo('javali', 0, 0, 3.75, 1.15, tilt=-8); [viga('ferro', (k * .35, -24.45, 4.6), (k * .35, -24.5, 4.25), .03, pontas=False) for k in (-1, 1)]
wall((-3.2, -30.6), (-3.0, -24.4), 1.5, .6, .3, m='musgo', seed=8); wall((3.0, -24.4), (3.2, -30.6), 1.5, .6, .3, m='musgo', seed=9)
for k in (-1, 1): brazier(k * 2.9, -22.6, 1.35, r=9.)
# fogueira com espeto
FG = Loc(-4.6, -14.6, 25); [pedregulho(*FG.xy(math.cos(a) * 1.05, math.sin(a) * 1.05), .27, int(a * 9)) for a in np.linspace(0, 5.7, 9)]; FG.part('z_brasa', lathe('b', [(.85, 0), (.5, .14), (0, .2)], n=10), .8); [FG.viga('casca', (math.cos(a) * .85, math.sin(a) * .85, .05), (math.cos(a + 2.6) * .25, math.sin(a + 2.6) * .25, .32), .16) for a in (0, 1.2, 2.5, 3.7, 5.0)]; [FG.viga('ferro', (k * 1.35, 0, -.1), (k * 1.35, 0, 1.5), .07) for k in (-1, 1)]; FG.tubo('ferro', [(-1.7, 0, 1.42), (1.7, 0, 1.42)], .035, n=5); FG.part('z_couro', loft('assado', [((-.75, 0, 1.40), 0, 0), ((-.6, 0, 1.40), .16, .15), ((-.1, 0, 1.38), .29, .27), ((.45, 0, 1.38), .25, .24), ((.75, 0, 1.42), .13, .13), ((.98, 0, 1.44), .08, .08), ((1.0, 0, 1.44), 0, 0)], n=9), 1.2); [FG.tubo('z_couro', [(x, y, 1.3), (x + .1, y * 1.7, 1.02), (x + .3, y * 1.4, .9)], [.07, .05, .03], n=4) for x in (-.4, .4) for y in (-.16, .16)]
FG.luz(0, 0, .5, (1., .42, .12), 12., 2.4, 'fogo', 1.15); FG.luz(.3, .2, .35, (1., .42, .12), 5, 0, 'fogo', .8); FG.col(0, 0, 1.35)
for a in (150, 245): B = FG.sub(math.cos(rad(a)) * 2.5, math.sin(rad(a)) * 2.5, 0, a + 90); B.part('casca', loft('tora', [((-.9, 0, .22), 0, 0), ((-.9, 0, .22), .24, .22), ((.9, 0, .22), .22, .22), ((.9, 0, .22), 0, 0)], n=8), .8); B.seg((-.8, 0), (.8, 0), .5)
# varal de couros, caça pendurada, canis, pilha de galhadas
def armacao(x, y, rot, itens):
    L = Loc(x, y, rot); w = len(itens) * .85 + .5; [L.viga('z_tabua', (k * w / 2, s * .5, -.2), (k * w / 2, 0, 2.7), .11) for k in (-1, 1) for s in (-1, 1)]; L.viga('z_tabua', (-w / 2 - .2, 0, 2.6), (w / 2 + .2, 0, 2.6), .12); L.seg((-w / 2, 0), (w / 2, 0), .5)
    for i, t in enumerate(itens):
        cx = (i - (len(itens) - 1) / 2) * .85
        if t == 'couro': roupa(L, cx, 0, 1.75, 'lencol', 'z_pelo', .62, onda=.12); [L.viga('ferro', (cx + k * .3, 0, 2.06), (cx + k * .3, 0, 2.58), .02, pontas=False) for k in (-1, 1)]
        elif t == 'bicho':                           # cervo de cabeça para baixo
            L.part('z_pelo', loft('c', [((cx, 0, 2.05), 0, 0), ((cx, 0, 1.98), .13, .11), ((cx, 0, 1.6), .19, .16), ((cx, 0, 1.15), .20, .17), ((cx, -.02, .9), .11, .11), ((cx, -.06, .66), .08, .08), ((cx, -.16, .5), .085, .09), ((cx, -.30, .40), .035, .04), ((cx, -.32, .39), 0, 0)], n=8), 1.); [L.tubo('z_pelo', [(cx + k * .1, 0, 1.95), (cx + k * .06, 0, 2.3), (cx, 0, 2.52)], [.05, .03, .02], n=4) for k in (-1, 1)]; [L.tubo('z_pelo', [(cx + k * .13, -.05, 1.1), (cx + k * .2, -.14, .75), (cx + k * .14, -.2, .5)], [.045, .03, .015], n=4) for k in (-1, 1)]
        else: roupa(L, cx, 0, 1.7, t, 'z_linho', .95)
armacao(8.2, -9.4, 24, ['couro', 'bicho', 'couro']); armacao(-8.8, -9.2, -28, ['bicho', 'camisinha', 'couro']); armacao(9.6, -19.2, 72, ['couro', 'couro'])
for i, y in enumerate((-15.6, -12.9)): C = Loc(10.9, y, -90); [C.bx('z_tabua', (k * 1.05, .3, -.1), (.1, 1.5, 1.35)) for k in (-1, 1)]; C.bx('z_tabua', (0, .95, 0), (2.1, .1, 1.3)); C.folha('z_palha', [[(x, -.65, 1.18) for x in (-1.3, 0, 1.3)], [(x, 1.1, 1.65) for x in (-1.3, 0, 1.3)]], .6); C.folha('z_tabua', [[(x, -.65, 1.14) for x in (1.3, 0, -1.3)], [(x, 1.1, 1.6) for x in (1.3, 0, -1.3)]], .6); palheiro(*C.xy(0, .3), .7, .2, i, c=False); C.seg((-1.1, .3), (1.1, .3), 1.0); corrente('ferro', C.p(-.8, -.45, .9), C.p(-1.3, -1.5, .06), .1, 5)
GP = Loc(-9.8, -19.6, 10); [galhada(GP.sub(R.uniform(-.6, .6), R.uniform(-.5, .5), R.uniform(-.1, .7), R.uniform(0, 360)), 0, 0, 0, R.uniform(.9, 1.3), eul(R.uniform(-60, 60), R.uniform(-30, 30), 0), 0, 2) for _ in range(7)]; [cranio(GP, R.uniform(-.9, .9), R.uniform(-1.1, -.6), .1, 1., rot=R.uniform(-60, 60), tilt=-15) for _ in range(3)]; GP.col(0, 0, 1.2)
barril(4.6, -6.6); barril(5.5, -6.3, .42, 1.05); caixa(-4.9, -6.4, .9, 12); barril(-10.8, -22.4); caixa(10.4, -22.6, .9, 20); caixa(9.4, -23.0, .6, 48); U = Loc(4.9, -18.8, -30); U.part('casca', lathe('cepo', [(.55, -.1), (.46, .1), (.44, .7), (0, .72)], n=9), 1.); U.viga('z_tabua', (.05, .05, .7), (.55, .2, 1.15), .055); U.bx('ferro', (-.02, .0, .66), (.06, .36, .28), 0, (0, -35)); U.col(0, 0, .72); [ossinho(U.x + R.uniform(-1.3, 1.3), U.y + R.uniform(-1.3, 1.3), R.uniform(0, 180), 1.4) for _ in range(6)]
# ================================================================ fachada
FY = -4.6; Z = Loc(0, FY, 0, 0.); wall((-12.6, FY), (12.6, FY), 4.4, .9, 0, m='muro', holes=[(12.6, 2.76, 3.6, 0)], seed=20, step=1.9, base=0.); wall((-5.4, FY), (5.4, FY), 9.2, .8, 0, m='z_tabua', holes=[(5.4, 10.7, 4.3, 0)], collide=False, seed=21, step=1.8, sc=.5, base=0., cortes=(5.6, 7.4))
for k in (-1, 1):
    bx('muro', (k * 5.3, FY - .2, -.2), (1.1, 1.5, 5.2), sc=.45); bx('pedra', (k * 5.3, FY - .2, 4.95), (1.35, 1.75, .3), sc=.5, fundo=True); col(k * 5.3, FY - .3, 1.05); [Z.viga('z_tabua', (k * x, -.50, 4.3), (k * x, -.50, 9.2), .3) for x in (1.9, 5.2)]; Z.viga('z_tabua', (k * 5.2, -.50, 4.5), (k * 1.9, -.50, 8.9), .22); win(k * 3.55, FY - .46, 5.5, 0, .42, 1.7)
    bx('muro', (k * 11.9, FY - .1, -.2), (1.3, 1.6, 5.4), sc=.45); T1 = Loc(k * 8.6, FY + 1.3, 0, 0.); telhado(T1, 'telha', 7.6, 3.4, 4.2, 2.4, bei=.5, cede=.1, cols=4); win(k * 8.6, FY - .47, 1.7, 0, .4, 1.4)
Z.viga('z_tabua', (-5.6, -.50, 4.5), (5.6, -.50, 4.5), .34); Z.viga('z_tabua', (-5.6, -.50, 7.4), (5.6, -.50, 7.4), .24)
oy = lambda y, m: [add(m, v, [q if s < 0 else q[::-1] for q in f], [[(v[k][0] * .5, v[k][2] * .5) for k in (q if s < 0 else q[::-1])] for q in f], 30) for s in (-1, 1) for v in [[(x * (1 - t), y + s * .3, 9.1 + 5.0 * t) for t in (0, .35, .7) for x in (-5.4, -1.8, 1.8, 5.4)] + [(0, y + s * .3, 14.1)]] for f in [[[j * 4 + i, j * 4 + i + 1, j * 4 + i + 5, j * 4 + i + 4] for j in range(2) for i in range(3)] + [[8 + i, 9 + i, 12] for i in range(3)]]]
oy(FY, 'z_tabua'); [Z.viga('z_tabua', (k * 6.4, -.62, 8.3), (0, -.62, 14.6), .34, .42) for k in (-1, 1)]; telhado(Loc(0, 7.7, 90, 0.), 'telha', 26.6, 10.8, 9.1, 5.1, bei=.7, cede=.25, cols=7, sc=.4)
arch((0, FY, 0), 0, 2.6, 4.0, 1.3, bw=.42, N=4); cantos((0, FY, 0), 0, 2.6, 4.0, 2.76, 3.6, .8, bw=.42); [bx('z_tabua', (k * 1.95, FY - 1.15, 0), (1.3, .12, 3.2), k * -72) for k in (-1, 1)]; degraus(Z, 3.4, 2, .4, .07, y=-.4)
cranio(Z, 0, -.95, 6.05, 3.2, tilt=-10); galhada(Z, 0, -.75, 6.3, 3.9, eul(-4, 0, 0), 0); [trofeu(Z, k * 3.55, -.52, 4.2 - .1, 'bode', 1.1) for k in ()]
for k in (-1, 1): tocha(Z, k * 2.35, -.5, 2.5, k=1.7, r=10.)
luz(0, FY - 1.6, 6.4, (1., .5, .2), 9., 1., 'janela', 0)
# ================================================================ salão de troféus
HH = 5.4; piso('z_laje', -4.7, FY, 4.7, 20.6, .02, 1.9, .3); piso('z_tapete', -1.15, -3.2, 1.15, 19.4, .045, 2.3, 1 / 2.3)
wall((-VX - .2, FY), (-VX - .2, 20.6), HH, .4, 0, m='muro', holes=[(13.1, 1.7, 2.5, 0)], seed=30, step=2.0, base=0., sc=.4, cortes=(1.1, 3.2)); wall((VX + .2, 20.6), (VX + .2, FY), HH, .4, 0, m='muro', holes=[(6.6, 3.0, 3.6, 0)], seed=31, step=2.0, base=0., sc=.4, cortes=(1.1, 3.2))
for k in (-1, 1): X = lambda y: Loc(k * VX, y, -90 * k, 0.); [add('z_tabua', [(k * VX, y0, 5.35), (k * VX, y1, 5.35), (k * .2, y1, 9.6), (k * .2, y0, 9.6)][::k], [[0, 1, 2, 3]], [[(y0 * .5, 0), (y1 * .5, 0), (y1 * .5, 3), (y0 * .5, 3)][::k]], 30) for y0, y1 in zip(np.linspace(FY, 20.6, 8)[:-1], np.linspace(FY, 20.6, 8)[1:])]
for y in np.linspace(-2.6, 18.6, 6): vigao('z_tabua', (-VX, y, 5.2), (VX, y, 5.2), .32, .36); viga('z_tabua', (0, y, 5.2), (0, y, 9.4), .2, pontas=False); [viga('z_tabua', (k * VX, y, 3.9), (k * 3.3, y, 5.1), .2, pontas=False) for k in ((-1, 1) if y < 14 or y > 15 else (-1,))]; [bx('z_tabua', (k * (VX - .12), y, 0), (.26, .3, 5.1), sc=.7) for k in ((-1, 1) if y < 14 or y > 15 else (-1,))]
PY = list(np.linspace(-2.6, 18.6, 6)); FR = [(a + .2, b - .2) for a, b in zip([FY + .5] + PY, PY + [20.2])]
for a, b in FR:
    for k in (-1, 1):
        for y0, y1 in ([(a, b)] if not (a < 8.5 < b and k < 0) and not (a < 14 < b and k > 0) else [(a, 7.55), (9.45, b)] if k < 0 else [(a, 12.2)] if b < 15.8 else [(a, 12.2), (15.8, b)]):
            if y1 - y0 > .3: viga('z_tabua', (k * (VX - .10), y0, 1.25), (k * (VX - .10), y1, 1.25), .10, .16)
W = lambda y: Loc(-VX, y, 90, 0.); E = lambda y: Loc(VX, y, -90, 0.)
# das cabeças de bicho para as roupas de gente; as últimas molduras são pequenas
# cada vão entre postes (-2.6, 1.6, 5.9, 10.1, 14.4, 18.6) recebe duas peças
for y, b, z, k in ((-1.5, 'javali', 3.1, 1.25), (.5, 'lobo', 2.7, 1.1), (4.8, 'cervo', 3.0, 1.2), (11.2, 'urso', 2.9, 1.15)): trofeu(W(y), 0, -.02, z, b, k)
for y, b, z, k in ((-1.5, 'cervo', 3.0, 1.25), (2.75, 'urso', 3.0, 1.25), (9.0, 'bode', 3.0, 1.2), (17.3, 'javali', 3.0, 1.3)): trofeu(E(y), 0, -.02, z, b, k)
moldura(E(.5), 0, 0, 2.55, 'tunica', 'z_linho', 1.); moldura(W(2.75), 0, 0, 2.6, 'calca', 'z_azul', 1.); moldura(E(4.8), 0, 0, 2.55, 'saia', 'z_vermelho', 1.05); moldura(W(6.75), 0, 0, 2.55, 'tunica', 'z_pardo', 1., w=1.2); moldura(E(7.0), 0, 0, 2.55, 'tunica', 'z_azul', 1.05)
moldura(W(13.2), 0, 0, 2.5, 'saia', 'z_linho', .95); moldura(W(15.4), 0, 0, 2.4, 'camisinha', 'z_vermelho', 1.1, w=1.0, h=1.0); moldura(W(16.65), 0, 0, 2.35, 'camisinha', 'z_azul', 1., w=.9, h=.9)
O_ = W(17.82); add('z_escuro', [O_.p(a * .42, -.03, 2.3 + b * .42) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [[0, 1, 2, 3]], [[(0, 0), (.6, 0), (.6, .6), (0, .6)]], 30); aro(O_, 'z_ouro', .9, .9, z=2.3); O_.bx('z_ouro', (0, -.17, 1.8), (.34, .03, .1), sc=1.5)      # moldura vazia, já com plaquinha
# móveis encostados: arcas, bancos, suporte de lanças, mesa de escrever com a carta
def arca(L, x, y, w=1.3): L.bx('z_tabua', (x, y, 0), (w, .6, .5)); L.part('z_tabua', loft('t', [((x - w / 2, y, .5), 0, 0), ((x - w / 2, y, .5), .30, .22), ((x + w / 2, y, .5), .30, .22), ((x + w / 2, y, .5), 0, 0)], n=8, front=(0, -1, 0)), .8); [L.bx('ferro', (x + a * w * .3, y, -.0), (.07, .64, .53)) for a in (-1, 1)]; L.seg((x - w / 2, y), (x + w / 2, y), .5)
def banco(L, x, y, w=1.6): L.bx('z_tabua', (x, y, .42), (w, .4, .08), fundo=True); [L.bx('z_tabua', (x + a * w * .4, y, 0), (.1, .36, .44)) for a in (-1, 1)]; L.seg((x - w / 2, y), (x + w / 2, y), .42)
def lancas(L, x, y, n=5):
    [L.bx('z_tabua', (x + k * .8, y, 0), (.1, .3, 1.5)) for k in (-1, 1)]; L.bx('z_tabua', (x, y, 1.35), (1.7, .12, .1), fundo=True); L.bx('z_tabua', (x, y - .05, .2), (1.7, .3, .1), fundo=True); L.seg((x - .8, y), (x + .8, y), .4)
    for i in range(n): a = x - .62 + i * 1.24 / max(1, n - 1); L.viga('z_tabua', (a, y - .16, .2), (a + .03, y + .05, 2.35), .05, pontas=False); L.part('ferro', loft('p', [((a + .03, y + .05, 2.3), .03, .03), ((a + .03, y + .06, 2.5), .075, .02), ((a + .035, y + .08, 2.85), 0, 0)], n=4), 1.); L.viga('ferro', (a - .13, y + .05, 2.3), (a + .19, y + .05, 2.3), .03, pontas=False)
arca(W(.5), 0, -.45); banco(E(3.75), 0, -.4); banco(W(3.7), 0, -.4); arca(E(7.0), 0, -.45); lancas(E(11.15), 0, -.35); banco(W(12.2), 0, -.4)
ME = W(18.3); ME.bx('z_tabua', (0, -.5, .76), (1.5, .75, .08), fundo=True); [ME.bx('z_tabua', (a * .65, -.5 + b * .28, 0), (.09, .09, .78)) for a in (-1, 1) for b in (-1, 1)]; ME.seg((-.7, -.5), (.7, -.5), .55); add('z_linho', [ME.p(a * .16 - .1, -.56 + b * .22, .85) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [[0, 1, 2, 3]], [[(0, 0), (.2, 0), (.2, .3), (0, .3)]], 30); ME.part('z_breu', lathe('g', [(.07, 0), (.08, .16), (.03, .24), (.035, .34), (0, .34)], n=7), 1., (.42, -.42, .84)); ME.part('z_ouro', lathe('t', [(.05, 0), (.015, .03), (.015, .1), (.06, .14), (.055, .22), (.045, .15), (0, .14)], n=7), 1., (.2, -.35, .84)); candles(*ME.xy(-.5, -.42), .84, 3); marca('vinho', *ME.xy(0, -1.35), -90)
# rodas de carroça com velas
def roda_luz(x, y, z=3.6, r=.85, k=2.7):
    L = Loc(x, y, 0, 0.); part('z_tabua', lathe('r', [(r, -.06), (r, .06), (r * .86, .06), (r * .86, -.06), (r, -.06)], n=12), 1., (x, y, z), 0, 40); [L.viga('z_tabua', (-r * .9 * math.cos(a), -r * .9 * math.sin(a), z), (r * .9 * math.cos(a), r * .9 * math.sin(a), z), .08, pontas=False) for a in (0, 1.047, 2.094)]; [viga('ferro', (x + math.cos(a) * r * .9, y + math.sin(a) * r * .9, z), (x, y, z + .9), .02, pontas=False) for a in (.5, 2.6, 4.7)]; viga('ferro', (x, y, z + .9), (x, y, 5.2 if z < 5 else 7.6), .03, pontas=False)
    for i in range(6): a = i * 1.047 + .5; part('vela', loft('v', [((0, 0, 0), .035, .035), ((0, 0, .16), .028, .028), ((0, 0, .165), 0, 0)], n=5), 1., (x + math.cos(a) * r * .93, y + math.sin(a) * r * .93, z + .05)); luz(x + math.cos(a) * r * .93, y + math.sin(a) * r * .93, z + .28, (1., .5, .16), 4, 0, 'fogo', .2)
    if k: luz(x, y, z - .25, (1., .52, .22), 13., k, 'janela', 0)
roda_luz(0, 1.0); roda_luz(0, 7.4); roda_luz(0, 13.6)
# despensa: tábuas pregadas no vão (peça quebrável), presuntos, saco, a lasca
with peca('tabuas', -VX - .1, 8.5, 90, z=0.):
    D_ = Loc(-VX - .02, 8.5, 90, 0.); [D_.bx('z_tabua', (-.68 + i * .34, .02 * (i % 2), 0), (.30, .06, 2.45), 0, (0, (-3, 2, -1.5, 3, -2)[i]), sc=.9) for i in range(5)]; D_.viga('z_tabua', (-.84, -.13, .55), (.84, -.13, 1.9), .06, .2); D_.viga('z_tabua', (-.84, -.17, 1.75), (.84, -.17, .7), .06, .2)
wall((-10.0, 5.8), (-4.8, 5.8), 2.9, .4, 0, m='musgo', seed=40, base=0.); wall((-4.8, 11.2), (-10.0, 11.2), 2.9, .4, 0, m='musgo', seed=41, base=0.); wall((-10.0, 11.4), (-10.0, 5.6), 2.9, .4, 0, m='musgo', seed=42, base=0.); piso('z_tabua', -10, 5.8, -4.6, 11.2, 2.85, 1.8, .5, cima=False); piso('z_laje', -10, 5.8, -4.6, 11.2, .02, 1.8, .3)
for i, (x, y) in enumerate(((-6.4, 7.2), (-7.6, 6.9), (-8.8, 7.4), (-7.2, 10.2), (-8.6, 9.9))): corrente('ferro', (x, y, 2.85), (x, y, 2.2), 0, 2, .015); part('z_couro', loft('ps', [((0, 0, 2.25), 0, 0), ((0, 0, 2.2), .05, .05), ((0, 0, 1.95), .10, .09), ((.02, 0, 1.6), .20, .16), ((.03, 0, 1.4), .15, .12), ((.03, 0, 1.33), 0, 0)], n=7), 1., (x, y, 0), i * 50)
barril(-9.3, 10.5, .42, 1.0, 0.); barril(-9.4, 6.6, .4, .95, 0.); caixa(-6.0, 10.6, .7, 12, 0.); lampiao(Loc(-8.1, 8.6, 0, 0.), 0, 0, 2.35, 1.5, 7.); marca('segredo1', -8.6, 8.5, 90); W(9.68).pinta('riscos', 0, -.04, 1.75, .55, .45)
# nicho do altar (leste)
arch((VX + .1, 14.0, 0), 90, 3.0, 4.3, .8, bw=.4, N=4); cantos((VX + .2, 14.0, 0), 90, 3.0, 4.3, 3.0, 3.6, .36, bw=.4, sc=.4); wall((4.4, 11.5), (9.1, 11.5), 4.6, .4, 0, m='muro', seed=50, base=0.); wall((9.1, 16.5), (4.4, 16.5), 4.6, .4, 0, m='muro', seed=51, base=0.); wall((9.0, 11.3), (9.0, 16.7), 4.6, .4, 0, m='muro', seed=52, base=0.); piso('z_laje', 4.4, 11.5, 9.1, 16.5, .02, 1.6, .3); piso('z_tabua', 4.4, 11.5, 9.1, 16.5, 4.55, 1.6, .5, cima=False)
A = Loc(8.3, 14.0, -90, 0.); A.bx('pedra', (0, 0, 0), (2.2, .8, .95), sc=.6); A.bx('pedra', (0, 0, .95), (2.5, 1.0, .14), sc=.6, fundo=True); A.folha('z_vermelho', [[(x, -.52, .45 + .05 * math.sin(x * 9)) for x in np.linspace(-.7, .7, 5)], [(x, -.51, 1.10) for x in np.linspace(-.7, .7, 5)], [(x, .3, 1.11) for x in np.linspace(-.7, .7, 5)]], .7); A.seg((-1., 0), (1., 0), .8)
part('vela', loft('monge', [((0, 0, 1.05), .30, .26), ((0, 0, 1.4), .22, .2), ((0, 0, 1.75), .17, .16), ((0, 0, 1.95), .10, .10), ((0, -.02, 2.1), .13, .13), ((0, 0, 2.25), .05, .05), ((0, 0, 2.27), 0, 0)], n=8, shape=lambda u, v: 1 + .1 * math.sin(u * 31)), 1., (8.35, 14, .05)); luz(8.35, 14, 2.5, (1., .5, .18), 8.5, 1.7, 'fogo', .34); [candles(*A.xy(x, .0), 1.08, 4) for x in (-.8, .8)]; candles(*A.xy(-1.6, -.6), .02, 5); candles(*A.xy(1.6, -.5), .02, 4); marca('altar', 6.5, 14.0, 90)
[banco(Loc(5.7, y, 0, 0.), .6, 0, 1.2) for y in (12.3,)]
# ================================================================ passagem e porta do Barão
SH = 7.6; wall((-VY - .9, 20.9), (VY + .9, 20.9), SH, 1.0, 0, m='muro', holes=[(VY + .9, 3.24, 4.2, 0)], seed=60, step=2.2, base=0., sc=.4); arch((0, 20.42, 0), 0, 3.1, 4.6, .5, bw=.42, N=4); cantos((0, 20.9, 0), 0, 3.1, 4.6, 3.24, 4.2, .94, bw=.42, sc=.4); arch((0, 21.38, 0), 0, 3.1, 4.6, .5, bw=.42, N=4)
S0 = Loc(0, 20.38, 0, 0.); [S0.tubo('z_osso', [(k * 1.95, -.2, .3), (k * 2.55, -.55, 1.2), (k * 2.5, -.55, 2.6), (k * 1.9, -.3, 3.6)], [.24, .22, .15, 0.], n=7) for k in (-1, 1)]; trofeu(S0, 0, -.25, 5.0, 'javali', 1.7); [tocha(S0, k * 3.35, 0, 2.5, k=1.7, r=9.5) for k in (-1, 1)]
with peca('porta_barao', 0, 20.9, 0, z=0.):
    PB = Loc(0, 20.9, 0, 0.); [PB.bx('z_tabua', (-1.35 + i * .45, 0, .02), (.44, .22, 4.12), sc=.7) for i in range(7)]; [PB.bx('ferro', (0, s * .13, z), (3.1, .05, .2)) for z in (.5, 1.9, 3.3) for s in (-1, 1)]; [PB.pinta('javali', 0, s * .16, 2.45, 1.9, 2.0, rot=0 if s < 0 else 180) for s in (-1, 1)]; [PB.part('ferro', loft('cr', [((x, s * .13, z), .06, .06, (0, s, 0)), ((x, s * .26, z), 0, 0, (0, s, 0))], n=5), 1.) for x in (-1.2, 1.2) for z in (.6, 2., 3.4) for s in (-1, 1)]
marca('antessala', 0, 18.4, 180); marca('entrada_barao', 0, 23.7, 180); marca('barao', 0, 28.6, 0)
# ================================================================ sala do Barão
Y0, Y1 = 21.4, 35.0; piso('z_laje', -VY, 20.4, VY, Y1 + .2, .02, 1.7, .27)
wall((-VY - .3, 20.6), (-VY - .3, 35.6), SH, .6, 0, m='muro', seed=61, step=2.2, base=0., sc=.4); wall((VY + .3, 35.6), (VY + .3, 20.6), SH, .6, 0, m='muro', seed=62, step=2.2, base=0., sc=.4); wall((VY + .6, 35.3), (-VY - .6, 35.3), SH, .6, 0, m='muro', seed=63, step=2.0, base=0., sc=.4)
piso('z_tabua', -VY - .3, 20.4, VY + .3, 35.6, SH - .05, 2.6, .4, cima=False); [vigao('z_tabua', (-VY, y, SH - .35), (VY, y, SH - .35), .36, .5) for y in (22.6, 25.0, 28.0, 31.2, 33.6)]; [viga('z_tabua', (x, Y0, SH - .75), (x, Y1, SH - .75), .3, .36) for x in (-5.8, 5.8)]
for x in (-5.8, 5.8):
    for y in (24.7, 31.6): column(x, y, SH - 1.2, .46, broken=False, z=-.1); Loc(x, y, -90 if x > 0 else 90, 0.).escudo('javali', 0, -.60, 3.7, .85, tilt=-6); Loc(x, y, 0, 0.).tubo('ferro', [(math.cos(a) * .52, math.sin(a) * .52, 4.2) for a in np.linspace(0, 6.283, 9)], .03, n=4); tocha(Loc(x, y, 180 if y < 28 else 0, 0.), 0, -.46, 2.35, k=.9, r=7.5)
# lareira: boca aberta de javali. O fogo queima na garganta
LA = Loc(0, 35.0, 0, 0.); LA.bx('muro', (-3.35, -.55, 0), (1.9, 1.3, 3.4), sc=.45); LA.bx('muro', (3.35, -.55, 0), (1.9, 1.3, 3.4), sc=.45); LA.painel('z_breu', -2.4, 2.4, 0, 3.4, -.02, 2, 1); LA.bx('pedra', (0, -.75, 0), (4.9, 1.6, .16), sc=.6)
LA.part('pedra', loft('focinho', [((0, .1, 4.3), 3.0, 1.75), ((0, -.5, 4.25), 2.85, 1.6), ((0, -1.2, 4.05), 2.1, 1.15), ((0, -1.75, 3.9), 1.45, .82), ((0, -1.95, 3.85), 1.35, .75), ((0, -1.98, 3.85), 0, 0)], n=14, front=(0, 0, 1)), .5, ang=50); [LA.part('z_breu', lathe('n', [(.30, 0), (0, .02)], n=8, R=eul(90, 0, 0)), 1., (k * .52, -2.0, 3.85)) for k in (-1, 1)]; [LA.part('z_olho', lathe('o', [(.26, 0), (.2, .12), (0, .17)], n=8, R=zto(V(k * .5, -.8, .35))), 1., (k * 1.45, -1.18, 5.05)) for k in (-1, 1)]; [LA.viga('pedra', (k * .7, -1.35, 5.1), (k * 2.3, -.75, 5.75), .34, .5) for k in (-1, 1)]; [LA.part('pedra', loft('or', [((k * 2.2, -.3, 5.4), .5, .3), ((k * 2.75, -.35, 6.2), .42, .2), ((k * 3.0, -.4, 6.95), 0, 0)], n=6), .6) for k in (-1, 1)]
[LA.tubo('z_osso', [(k * 2.25, -1.25, .5), (k * 2.75, -1.75, 1.3), (k * 2.85, -1.8, 2.5), (k * 2.35, -1.6, 3.6)], [.34, .32, .22, 0.], n=8) for k in (-1, 1)]; [LA.part('z_osso', loft('d', [((x, -1.1, 3.35), .15, .12), ((x, -1.15, 2.95 - .1 * (i % 2)), 0, 0)], n=5), 1.) for i, x in enumerate(np.linspace(-1.7, 1.7, 7))]
LA.part('z_brasa', loft('cama', [((0, -.55, .12), 2.1, .62, (0, 0, 1)), ((0, -.5, .42), 1.5, .42, (0, 0, 1)), ((0, -.45, .6), 0, 0)], n=11), .6); [LA.viga('casca', (a, -.95, .35), (b, -.2, .75), .26) for a, b in ((-1.5, -.6), (-.5, .7), (.9, 0.), (1.6, 1.0))]
for x, y, z, s_ in ((-1.2, -.6, .9, 1.25), (-.35, -.5, 1.05, 1.6), (.5, -.55, 1.0, 1.5), (1.3, -.6, .85, 1.2)): LA.luz(x, y, z, (1., .42, .12), 6, 0, 'fogo', s_)
LA.luz(0, -2.6, 1.7, (1., .40, .11), 17., 3.4, 'brasa', 0); LA.seg((-4.3, -.6), (4.3, -.6), 1.05); [LA.col(k * 2.75, -1.6, .55) for k in (-1, 1)]
# mesa virada, bancos, trono, restos do banquete
MV = Loc(-7.3, 28.4, 96, 0.); MV.bx('z_tabua', (0, 0, 0), (4.4, .14, 1.35), 0, (-9, 0), sc=.6); [MV.viga('z_tabua', (a * 1.8, .1, .2 + b), (a * 1.8, 1.0, .3 + b), .14) for a in (-1, 1) for b in (0, .85)]; MV.seg((-2.2, .1), (2.2, .1), .55); [bx('z_tabua', (x, y, .0), (1.6, .38, .09), r, (t, 0)) for x, y, r, t in ((-6.6, 32.9, 30, 0), (7.4, 25.9, 95, 58))]
TR = Loc(7.0, 33.2, -52, 0.); TR.bx('z_tabua', (0, 0, 0), (1.5, 1.2, .75), sc=.6); TR.bx('z_tabua', (0, .55, .7), (1.6, .2, 2.3), 0, (-5, 0)); [TR.bx('z_tabua', (k * .72, -.05, .7), (.18, 1.1, .45)) for k in (-1, 1)]; TR.folha('z_vermelho', [[(x, -.62, .35) for x in (-.6, 0, .6)], [(x, -.6, .80) for x in (-.6, 0, .6)], [(x, .4, .82) for x in (-.6, 0, .6)], [(x, .42, 2.5) for x in (-.6, 0, .6)]], .8); galhada(TR, 0, .55, 2.9, 1.5); [cranio(TR, k * .72, -.65, 1.2, .7) for k in (-1, 1)]; TR.col(0, 0, 1.1)
for i in range(16): x, y = R.uniform(-8, 8), R.uniform(22.4, 33); (ossinho(x, y, R.uniform(0, 180), R.uniform(1.1, 1.9), z=.05) if i % 3 else tigela(x, y, .02, .2, 'z_ouro'))
barril(8.3, 22.4, .42, 1., 0.); barril(7.4, 22.3, .4, .95, 0.); barril(-8.3, 22.3, .45, 1.05, 0.); lancas(Loc(VY, 28.2, -90, 0.), 0, -.35, 6); caixa(-8.3, 23.6, .7, 10, 0.)
# pele de urso no chão, tapeçarias, cabeças enormes, molduras com três roupas da mesma casa
part('z_pelo', plate('pele', [(-1.0, 1.7), (-1.9, 2.0), (-2.0, 1.4), (-1.2, .8), (-1.15, -.8), (-2.1, -1.4), (-1.9, -2.0), (-.8, -1.6), (0, -1.9), (.8, -1.6), (1.9, -2.0), (2.1, -1.4), (1.15, -.8), (1.2, .8), (2.0, 1.4), (1.9, 2.0), (1.0, 1.7), (0, 1.9)][::-1], .03, R=eul(-90, 0, 0)), .5, (0, 28.2, .045), 0, 40)
for k in (-1, 1):
    L = Loc(k * VY, 28.2 if k < 0 else 24.6, -90 * k, 0.); L.folha('z_vermelho', [[(x, -.10 - .05 * math.sin(x * 6), 2.4 + .1 * abs(math.sin(x * 5))) for x in np.linspace(-1.2, 1.2, 7)], [(x, -.12 - .06 * math.sin(x * 6 + 1), 4.3) for x in np.linspace(-1.2, 1.2, 7)], [(x, -.08, 6.2) for x in np.linspace(-1.2, 1.2, 7)]], .6); L.viga('z_ouro', (-1.4, -.12, 6.2), (1.4, -.12, 6.2), .1); L.pinta('javali', 0, -.24, 4.5, 1.7, 1.85)
trofeu(Loc(-VY, 24.4, 90, 0.), 0, -.02, 4.0, 'urso', 1.9); trofeu(Loc(-VY, 32.4, 90, 0.), 0, -.02, 4.2, 'cervo', 1.8); trofeu(Loc(VY, 31.8, -90, 0.), 0, -.02, 4.2, 'javali', 2.0); trofeu(Loc(VY, 28.2, -90, 0.), 0, -.02, 4.3, 'lobo', 1.7)
SW = Loc(0, 21.4, 180, 0.); [moldura(SW, x, 0, 2.7, t, m, s, w=w, h=h) for x, t, m, s, w, h in ((-5.6, 'tunica', 'z_pardo', 1.1, 1.5, 1.7), (-3.6, 'saia', 'z_azul', 1.0, 1.4, 1.6), (3.6, 'camisinha', 'z_linho', 1.1, 1.1, 1.1), (5.4, 'camisinha', 'z_vermelho', .9, .95, .95))]
# lustres: rodas de galhada e velas. A origem fica no aro; a corrente é do teto e sobra balançando quando eles caem
def lustre(nome, x, y, z):
    with peca(nome, x, y, 0, z=z):
        L = Loc(x, y, 0, z); L.part('ferro', lathe('a', [(1.05, -.05), (1.08, .06), (1.0, .06), (.98, -.05), (1.05, -.05)], n=14), 1., (0, 0, 0), 0, 40); [L.viga('ferro', (-1.0 * math.cos(a), -1.0 * math.sin(a), 0), (1.0 * math.cos(a), 1.0 * math.sin(a), 0), .05, pontas=False) for a in (0, 1.047, 2.094)]; [L.viga('ferro', (math.cos(a) * 1.0, math.sin(a) * 1.0, 0), (0, 0, .95), .025, pontas=False) for a in (.52, 2.62, 4.71)]
        for i in range(4): galhada(L.sub(0, 0, -.12, i * 90), 0, -.55, 0, .85, eul(38, 0, 0), 0, 2)
        for i in range(8): a = i * .785; L.part('vela', loft('v', [((0, 0, 0), .045, .045), ((0, 0, .2), .035, .035), ((0, 0, .205), 0, 0)], n=5), 1., (math.cos(a) * 1.03, math.sin(a) * 1.03, .05))
    for i in range(8): a = i * .785; luz(x + math.cos(a) * 1.03, y + math.sin(a) * 1.03, z + .36, (1., .5, .16), 4, 0, 'fogo', .26)
    luz(x, y, z - .5 + 1.0, (1., .48, .17), 12.5, 2.0, 'janela', 0); corrente('ferro', (x, y, SH - .3), (x, y, z + .95), 0, 2, .035)
lustre('lustre1', -2.9, 26.0, 4.5); lustre('lustre2', 2.9, 30.4, 4.5)
# ================================================================ inimigos do pátio
marca('bat1', -2.0, -17.4, -60); marca('r1a', -1.6, -19.8, 90); marca('r1b', 6.4, -14.4, 0); marca('r1c', -.8, -10.6, -90); marca('sab1', 7.6, -14.2, 200); marca('mon1', 1.6, -7.6, 0); marca('rm1', -6.6, -7.4, 0); marca('rm2', 6.6, -8.0, 0)
marca('de_coutada', 0, -26.6, 180); marca('saida_coutada', 0, -28.9, 0); seg((-3.2, -30.7), (3.2, -30.7), .4)
# ================================================================ mato, árvores, telhado visto de fora, fundo
for i, (x, y, h) in enumerate(((-16, -20, 9), (-17, -11, 10), (-15.5, -2, 9), (16, -22, 9), (17, -13, 10), (15.5, -4, 9), (-8, -29, 9), (8, -29.5, 9), (-19, -28, 10), (19, -30, 10), (-3, -35, 9), (15, 8, 10), (-16, 10, 10))): arvore(x, y, h, 700 + i, .4, .7)
espalha(120, -11.4, 11.4, -23.4, -5.6, lambda x, y: tuft(x, y, R.uniform(.3, .7)), .3, -.4, evita=[(-4.6, -14.6, 2.2)]); espalha(90, -23, 23, -35, -2, lambda x, y: tuft(x, y, R.uniform(.5, 1.2)), .5, 5., .8); espalha(14, -11, 11, -23, -6, lambda x, y: ossinho(x, y, R.uniform(0, 360), R.uniform(.8, 1.5)), -.2, -.6); espalha(14, -11, 11, -23, -6, lambda x, y: feno(x, y, R.uniform(.25, .4)), -.2, -.6)
wall((-VY - 1., 20.4), (-VY - 1., 36), 9.0, .4, 0, m='muro', seed=80, step=3., collide=False, base=0., cortes=()); telhado(Loc(0, 28.4, 0, 0.), 'telha', 19.6, 16.4, 8.0, 7.5, bei=.6, cede=.2, cols=4, sc=.4); bx('muro', (0, 35.8, 7), (3.6, 1.6, 11.), sc=.4, taper=.8)
def longe_():
    for x, y, r, h, rf, l in ((-34, -8, 4, 15, 8, 1), (-30, 30, 3.6, 16, 0, 1), (34, 6, 4, 16, 9, 1), (28, 44, 3.8, 17, 9, 1)): tower(x, y, r, h, 10, rf, True, l, base=2, sc=.2, collide=False)
far(longe_)
fecha('z_pavilhao')
