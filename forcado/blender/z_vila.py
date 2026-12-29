"""Vila de Poeira: praça em volta de um poço seco. Norte: capela (Monge e altar) e cemitério. Leste: forja de Dita. Sudeste: carroça do Caranguejo.
Sudoeste: casa da Ama Quitéria. Sul: roça de espantalhos. Nordeste: estrada do canil. Oeste: estrada da Coutada."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from z_comum import *
CASAS = ((-16, 5.2), (-10.6, 14.8), (8.2, 16.6), (17.6, 7.2), (8.4, -18.6), (-7.0, -18.0), (-13.2, -13.2), (18, -11))
area(cap=[((-3, -1), (4, 0), 11.2), ((0, 8), (0, 18), 3.4), ((-4, 13.5), (-8.5, 19), 2.6), ((-9.3, 20), (-9.6, 29.5), 4.2), ((6, 6.5), (21, 19), 2.5), ((-10, -3), (-26.6, -5.9), 2.7), ((-6, -7), (-9.4, -10.2), 3.4), ((9, -2), (13.6, -2.3), 3.4), ((7, -6), (9.2, -9.2), 3.4), ((1, -10), (2, -23), 5.2), ((3, -23), (5.8, -27.6), 2.4)] + [((x, y), (x, y), 3.3) for x, y in CASAS],
     ret=[(-3.9, 17, 3.9, 30.3), (12, -5.8, 18.6, .8)], tcap=[((-1, 0), (1, 0), 6.4), ((0, 5), (0, 20), 1.7), ((3, 4), (21, 19), 1.5), ((-5, -1.5), (-27, -6), 1.5), ((3, -1), (12, -2.2), 1.4), ((-4, -4), (-9.6, -9.6), 1.2), ((4, -4), (9, -9), 1.3)], tret=[(-4.6, 18, 4.6, 31.4), (13.4, -6, 19.4, 1)], relevo=.7, lim=(-32, 28, -34, 40), parede=1.1, parede2=2.6, lixo=.5)
terrain(passo=2.3); fura_chao((-4.1, 19.4, 4.1, 30.8))
def poste(x, y, h=2.6, rot=0, r=.2): bx('z_tabua', (x, y, Hh(x, y) - .3), (r, r, h + .3), rot, (R.uniform(-4, 4), R.uniform(-4, 4))); col(x, y, .32)
def varal(a, b, h=2.35, pecas=(), folga=.22):
    a, b = V(*a), V(*b); za, zb = Hh(*a) + h, Hh(*b) + h; [poste(*p, h + .15, r=.13) for p in (a, b)]; corrente('z_couro', (*a, za), (*b, zb), folga, 7, .014); rot = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
    for i, (t, m, s) in enumerate(pecas): k = (i + 1) / (len(pecas) + 1); p = a + (b - a) * k; z = za + (zb - za) * k - folga * 4 * k * (1 - k); roupa(Loc(p[0], p[1], rot, z), 0, 0, -.46 * s if t != 'camisinha' else -.28 * s, t, m, s, tilt=R.uniform(-7, 7))
def cerca_ferro(a, b, h=1.5):
    a, b = V(*a), V(*b); L = np.linalg.norm(b - a); d = (b - a) / L; n = int(L / .36)
    for i in range(n + 1):
        if R.random() < .12: continue
        p = a + d * L * i / n; z = Hh(*p) - .1; k = V(R.uniform(-.06, .06), R.uniform(-.06, .06)); viga('ferro', (*p, z), (*(p + k), z + h * R.uniform(.92, 1.08)), .045, w2=.012, pontas=False)
    for i in range(3): p, q = a + (b - a) * i / 3, a + (b - a) * (i + 1) / 3; [viga('ferro', (*p, Hh(*p) + z), (*q, Hh(*q) + z), .045, .05, pontas=False) for z in (.25, h - .35)]
    seg(a, b, .35)
# ---------------------------------------------------------------- poço seco
W = Loc(0, 0, 14, 0.); W.part('muro', lathe('p', [(1.32, -.2), (1.28, .74), (1.02, .78), (.98, .1)], n=12), .5); W.part('pedra', lathe('b', [(1.40, .70), (1.40, .88), (.98, .90), (.98, .74)], n=12), .6); add('z_breu', [W.p(math.cos(a) * 1., math.sin(a) * 1., .22) for a in np.linspace(0, 2 * math.pi, 13)[:-1]], [list(range(12))], [[(0, 0)] * 12], 30); W.col(0, 0, 1.55)
for k in (-1, 1): W.bx('z_tabua', (k * 1.2, 0, -.1), (.17, .19, 2.75), tilt=(0, k * 1.5)); W.viga('z_tabua', (k * 1.2, 0, 1.7), (k * .7, 0, 2.55), .1)
telhado(W, 'z_palha', 2.5, 1.7, 2.5, .8, bei=.3, esp=.16, cede=.06, cols=3); W.tubo('z_tabua', [(-1.35, 0, 1.45), (1.35, 0, 1.45)], .075, n=6); W.tubo('ferro', [(1.35, 0, 1.45), (1.5, 0, 1.45), (1.5, .28, 1.45), (1.68, .28, 1.45)], .024, n=4); W.tubo('z_couro', [(.1, -.09, 1.45), (.12, -.10, .95), (.34, -1.2, .92), (.6, -1.5, .3), (.9, -1.75, .05)], .02, n=4)
Bd = Loc(1.35, -1.75, 30, .0); Bd.part('z_tabua', lathe('b', [(.15, 0), (.21, .34), (.18, .34), (.13, .03), (0, .03)], n=8, R=eul(82, 0, 0)), 1.2, (0, 0, .2)); W.pinta('riscos', 0, -1.36, .42, .8, .5); [ossinho(R.uniform(-2.2, 2.2), R.uniform(-2.6, -1.8), R.uniform(0, 180)) for _ in range(3)]
# ---------------------------------------------------------------- forca vazia (contra a lua, para quem olha do poço)
F0 = Loc(-5.6, 7.0, -24); H = 1.0
[F0.bx('z_tabua', (-1.5 + i * .34 + .16, 0, H - .08), (.31, 2.5, .08), R.uniform(-1, 1)) for i in range(10) if i != 6]; [F0.bx('z_tabua', (a * 1.55, b * 1.1, -.4), (.2, .2, H + .34)) for a in (-1, 1) for b in (-1, 1)]; [F0.viga('z_tabua', (-1.7, b * 1.1, H - .16), (1.9, b * 1.1, H - .16), .16) for b in (-1, 1)]; F0.viga('z_tabua', (-1.55, -1.1, .1), (.2, -1.1, H - .1), .12); F0.viga('z_tabua', (1.55, 1.1, .1), (1.55, -1.1, H - .1), .12)
F0.bx('z_tabua', (-1.1, .55, H - .2), (.24, .24, 3.9)); F0.viga('z_tabua', (-1.35, .55, H + 3.55), (1.15, .55, H + 3.62), .2); F0.viga('z_tabua', (-1.1, .55, H + 2.6), (-.2, .55, H + 3.55), .15); [F0.bx('z_tabua', (-.9 + i * .0, -1.45 - i * .32, -.3), (1., .34, .3 + H - .24 * (i + 1))) for i in range(4)]
with peca('laco', *F0.xy(.75, .55), F0.r, z=F0.z + H + 3.5): F0.tubo('z_linho', [(.75, .55, H + 3.72), (.75, .55, H + 2.62)], .028, n=5); F0.tubo('z_linho', [(.75 + math.sin(a) * .19, .55, H + 2.36 - math.cos(a) * -.26) for a in np.linspace(0, 6.283, 9)], .03, n=5); F0.part('z_linho', lathe('n', [(.055, 0), (.06, .2), (.03, .24)], n=6), 1, (.75, .55, H + 2.6))
F0.seg((-1.6, 0), (1.6, 0), 1.35); F0.bx('z_tabua', (.72, .5, H), (.34, .3, .36), 20); cranio(F0, 1.75, -1.15, H + .1, .8, rot=20, tilt=-10)
# edital do Barão
E0 = Loc(3.6, 5.2, -28); poste(*E0.xy(-.62, .1), 2.5, E0.r); poste(*E0.xy(.62, .1), 2.4, E0.r); E0.bx('z_tabua', (0, 0, 1.0), (1.45, .07, 1.35), 0, (0, 2)); E0.viga('z_tabua', (-.85, 0, 2.42), (.85, 0, 2.38), .12, .3); E0.pinta('edito', -.05, -.055, 1.68, 1.1, 1.18, tilt=0); E0.seg((-.6, .1), (.6, .1), .4); marca('edital', *E0.xy(0, -1.1), E0.r + 180)
# ---------------------------------------------------------------- casas
casa(-16, 5.2, 74, 6.2, 4.6, 2.5, 2.7, luzes=(0,), seed=1); casa(-10.6, 14.8, 38, 5.6, 4.4, 2.5, 2.5, luzes=(), seed=2, porta_x=1.0, cob='telha')
casa(8.2, 16.6, -26, 6., 4.6, 2.5, 2.6, luzes=(4,), seed=3, andar=True); casa(17.6, 7.2, -64, 6., 4.6, 2.5, 2.6, luzes=(0, 2), seed=4)
casa(8.4, -18.6, 206, 5.6, 4.4, 2.4, 2.5, luzes=(), seed=5, chamine=False); casa(-7.0, -18.0, 158, 6., 4.6, 2.5, 2.6, luzes=(0,), seed=6, cob='telha')
Q = casa(-13.2, -13.2, 135, 6.4, 5., 2.6, 2.9, luzes=(0, 2), seed=7, marcada='riscos', porta_x=-1.1)
# ruína queimada a leste da carroça
for a, b, h, hs in (((15.4, -8.6), (20.6, -9.8), 2.5, [(1.4, 1.1, 2.0, 0)]), ((20.6, -9.8), (21.4, -14.4), 2.8, []), ((15.4, -8.6), (14.6, -13.4), 1.9, [])): wall(a, b, h, .34, .5, m='z_reboco', holes=hs, seed=int(a[0]), sc=.34)
[viga('z_tabua', (15.4 + i * 1.3, -8.9 - i * .3, 1.6 + R.uniform(0, 1.2)), (15.6 + i * 1.5, -13.2 - i * .2, R.uniform(.1, .5)), .17) for i in range(4)]; seg((14.6, -13.4), (21.4, -14.4), .4)
# ---------------------------------------------------------------- casa da Quitéria: horta, caldeirão, banco
QF = Loc(-10.6, -10.6, 135)                         # um passo à frente da porta; -Y local aponta para a praça
P0 = QF.sub(2.6, -.1); [P0.viga('z_tabua', (math.cos(a) * .62, math.sin(a) * .62, -.1), (0, 0, 1.75), .07) for a in (.4, 2.5, 4.6)]; P0.part('ferro', lathe('c', [(0, .30), (.26, .34), (.37, .52), (.36, .74), (.40, .80), (.33, .79), (.31, .70)], n=10), .9); add('z_agua', [P0.p(math.cos(a) * .32, math.sin(a) * .32, .70) for a in np.linspace(0, 6.283, 9)[:-1]], [list(range(8))], [[(math.cos(a) * .3, math.sin(a) * .3) for a in np.linspace(0, 6.283, 9)[:-1]]], 30); corrente('ferro', P0.p(0, 0, 1.7), P0.p(0, 0, .85), 0, 3); P0.luz(0, 0, .22, (1., .42, .12), 6.5, 1.3, 'fogo', .55); [P0.viga('casca', (math.cos(a) * .5, math.sin(a) * .5, .04), (0, 0, .16), .1) for a in (0, 1.3, 2.6, 3.9, 5.2)]; P0.part('z_brasa', lathe('br', [(.32, 0), (.2, .1), (0, .13)], n=7), 1.); P0.col(0, 0, .72); marca('sopa', *P0.xy(-.2, -1.35), 135 + 180)
B0 = QF.sub(-2.9, .35); B0.bx('z_tabua', (0, 0, .42), (1.7, .4, .08)); [B0.bx('z_tabua', (k * .65, 0, -.1), (.12, .34, .55)) for k in (-1, 1)]; B0.seg((-.8, 0), (.8, 0), .45); tigela(*B0.xy(.4, 0), B0.z + .5, .13); B0.sub(-1.35, -.2); barril(*QF.xy(4.1, .5)); lampiao(QF, -.62, .15, 2.02, 1.3, 8.); QF.viga('z_tabua', (-.62, .5, 2.44), (-.62, .1, 2.44), .06)
[(bx('z_tabua', (*QF.xy(-4.9 + (i % 5) * .0 + i * .0, -.6 - i * .42), QF.z - .1), (.09, .09, .7), 45, (R.uniform(-8, 8), 0))) for i in range(7)]; [tuft(*QF.xy(-5.7 - (i % 3) * .5, -.4 - (i // 3) * .6), .45) for i in range(12)]
marca('quiteria', -9.4, -9.4, 135); marca('jonas', *QF.xy(-1.75, -.95), 118); H0 = QF
# ---------------------------------------------------------------- forja da Dita (aberta para oeste)
K = Loc(16.6, -2.4, -90, 0.); fw, fd = 6.2, 4.6      # x local corre para o sul... frente (-Y) = oeste
[K.bx('z_tabua', (a * 3.0, b * 2.1, -.3), (.26, .26, 3.0 if b < 0 else 3.0)) for a in (-1, 1) for b in (-1, 1)]; [K.viga('z_tabua', (-3.4, b * 2.1, 2.6), (3.4, b * 2.1, 2.6), .24) for b in (-1, 1)]; [K.viga('z_tabua', (a, -2.0, 2.66), (a, 2.1, 2.66), .16) for a in np.linspace(-3, 3, 4)]
telhado(K, 'telha', 6.4, 4.6, 2.8, 2.3, bei=.55, empena='z_tabua', cede=.18); K.wall((-3.1, 2.25), (3.1, 2.25), 2.75, .3, m='muro', collide=False, step=1.6); K.wall((3.1, 2.25), (3.1, -.6), 2.7, .3, m='z_tabua', collide=False, step=1.6, sc=.5); K.seg((-3.1, 2.25), (3.1, 2.25), .5); K.seg((3.1, 2.25), (3.1, -.6), .45); [K.col(a * 3.0, -2.1, .34) for a in (-1, 1)]; K.col(-3, 2.1, .4)
# fornalha de tijolo com brasa, coifa e fole
G1 = K.sub(1.2, 1.35); G1.bx('muro', (0, 0, -.1), (2.1, 1.5, .95), sc=.6); [G1.bx('muro', (k * .86, .1, .8), (.38, 1.3, .85), sc=.6) for k in (-1, 1)]; G1.bx('muro', (0, .1, 1.62), (2.1, 1.3, .9), sc=.6, taper=.55, fundo=True); G1.bx('muro', (0, .2, 2.4), (.95, .8, 3.4), sc=.6, taper=.85); G1.bx('z_brasa', (0, .0, .78), (1.34, 1.1, .16), sc=.9); G1.painel('z_breu', -.7, .7, .8, 1.7, .68, 1, 1); [G1.part('z_brasa', lathe('b', [(.12, 0), (.09, .08), (0, .11)], n=5), 1.4, (R.uniform(-.5, .5), R.uniform(-.45, .3), .92), R.uniform(0, 90)) for _ in range(7)]
G1.luz(0, -.35, 1.3, (1., .38, .10), 12., 2.6, 'brasa', 0); G1.luz(-.2, .1, 1.05, (1., .45, .12), 4, 0, 'fogo', .62); G1.luz(.25, .15, 1.02, (1., .45, .12), 4, 0, 'fogo', .5); G1.seg((-1, 0), (1, 0), .95); G1.viga('ferro', (.1, -.8, 1.02), (.2, .3, .95), .05); G1.viga('z_ouro', (.12, -.2, .99), (.16, .3, .965), .06)
FL = G1.sub(-1.75, .1, .0, 8); FL.bx('z_tabua', (0, 0, .5), (.9, .62, .07), 0, (0, -10)); FL.bx('z_couro', (0, 0, .56), (.8, .54, .42), 0, (0, -6), taper=.9); FL.bx('z_tabua', (0, 0, 1.0), (.95, .62, .07), 0, (0, 4)); FL.viga('z_tabua', (-.45, 0, 1.06), (-1.0, 0, 1.3), .07); [FL.bx('z_tabua', (a * .35, b * .25, -.1), (.08, .08, .65)) for a in (-1, 1) for b in (-1, 1)]; FL.col(0, 0, .7)
# bigorna, tina, bancada com ferramentas, cunhas e grades por entregar
A1 = K.sub(-.1, -.55); A1.part('casca', lathe('c', [(.36, -.1), (.31, .1), (.30, .52), (0, .53)], n=9), 1.); A1.bx('ferro', (0, 0, .52), (.36, .22, .12)); A1.bx('ferro', (0, 0, .62), (.2, .16, .12)); A1.bx('ferro', (.04, 0, .73), (.56, .22, .15)); A1.part('ferro', loft('ch', [((-.22, 0, .81), .07, .09), ((-.42, 0, .82), .05, .06), ((-.58, 0, .84), 0, 0)], n=6), 1.2); A1.viga('z_tabua', (.05, -.05, .92), (.42, -.2, .95), .035); A1.bx('ferro', (.0, -.03, .88), (.10, .20, .09), 12); A1.col(0, 0, .6)
barril(*K.xy(-1.7, -1.35), .42, .75); T1 = K.sub(2.35, -.3, 0, 90); T1.bx('z_tabua', (0, 0, .82), (2.2, .75, .09)); [T1.bx('z_tabua', (a * 1., b * .3, -.1), (.1, .1, .95)) for a in (-1, 1) for b in (-1, 1)]; T1.seg((-1, 0), (1, 0), .55); [T1.viga('ferro', (-.8 + i * .3, -.25, .94), (-.72 + i * .28, .22, .94), .05) for i in range(6)]
for i in range(7): x = -2.8 + i * .42; K.viga('z_tabua', (x, 2.02, 1.35 + .1 * (i % 2)), (x, 2.02, 2.1), .04); K.bx('ferro', (x, 2.0, 1.2 + .1 * (i % 2)), (.16, .06, .2 + .08 * (i % 3)))
for i in range(5): K.part('ferro', lathe('f', [(.11, 0), (.11, .02), (.08, .02), (.08, 0), (.11, 0)], n=8, R=eul(90, 0, 0)), 1., (-2.4 + i * .9, -2.24, 2.45 - .05 * (i % 2)))
barril(*K.xy(-3.6, -1.6)); caixa(*K.xy(-3.9, -.3), .7, 14); lampiao(K, -1.9, -2.3, 2.12, 1.1, 7.); marca('dita', *K.xy(-.15, -2.55 + .9), -90)
marca('dita', 14.3, -1.7, -90)
# ---------------------------------------------------------------- carroça do Caranguejo-Torre
C = Loc(12.3, -9.3, -66); C.bx('z_tabua', (0, 0, .78), (2.9, 1.6, .12), 0, (0, -3)); [C.bx('z_tabua', (0, k * .8, .85), (2.9, .08, .5), 0, (0, -3)) for k in (-1, 1)]; [C.bx('z_tabua', (k * 1.45, 0, .85), (.08, 1.6, .5)) for k in (-1, 1)]; [roda(C, a, k * .95, .62, .62) for k in (-1, 1) for a in (-.75, .85)]; [C.viga('z_tabua', (-1.4, k * .45, .75), (-2.9, k * .4, .12), .09) for k in (-1, 1)]
arco = lambda x: [(x, math.cos(a) * .86, 1.35 + math.sin(a) * 1.15) for a in np.linspace(0, math.pi, 7)]; C.folha('z_vermelho', [arco(x) for x in (-1.3, -.45, .45, 1.35)], .6, ang=70); [C.tubo('z_tabua', arco(x), .035, n=4) for x in (-1.32, 1.36)]
for x, y, z, s in ((-.8, -.3, .9, .5), (-.2, .35, .9, .45), (.6, -.25, .9, .55), (.55, -.2, 1.38, .36)): C.bx('z_tabua', (x, y, z), (s, s, s * .85), R.uniform(-20, 20), sc=1.)
C.folha('z_pardo', [[(x, -1.0, .98) for x in (-1.2, -.3, .5, 1.2)], [(x, -1.7, .90 - .03 * (x > 0)) for x in (-1.2, -.3, .5, 1.2)], [(x, -1.86, .42) for x in (-1.25, -.3, .5, 1.25)]][::-1], .7); C.bx('z_tabua', (0, -1.38, .82), (2.5, .75, .06)); [C.bx('z_tabua', (a, -1.65, -.1), (.08, .08, .95)) for a in (-1.1, 1.1)]
for i, (x, m) in enumerate(((-1., 'z_ouro'), (-.62, 'ferro'), (-.2, 'z_osso'), (.25, 'z_ouro'), (.6, 'ferro'), (1., 'z_osso'))): C.part(m, lathe('v', [(.05, 0), (.09, .06 + .02 * (i % 3)), (.075, .16), (.035, .2), (.05, .25), (0, .25)], n=7), 1.5, (x, -1.45 + .12 * (i % 2), .97))
cranio(C, .05, -.95, 2.42, .85, tilt=-8, chifre=.7); [C.tubo('ferro', [(x, -.95, 2.3 - abs(x) * .55), (x, -1.0, 1.95 - abs(x) * .5)], .012, n=3) for x in (-.8, .8)]; [C.part('ferro', lathe('p', [(0, 0), (.13, .02), (.15, .12), (.13, .12)], n=8), 1., (x, -1.0, 1.42)) for x in (-.8, .8)]
lampiao(C, 1.3, -1.15, 1.55, 1.2, 7.5); lampiao(C, -1.3, -1.15, 1.6, 0, 6.); C.seg((-1.2, -.35), (1.2, -.35), 1.35); C.seg((-1.2, -1.3), (1.2, -1.3), .55); marca('caranguejo', 8.5, -10.6, -152); barril(*C.xy(2.2, .6)); caixa(*C.xy(2.3, -.5), .6, 20)
# ---------------------------------------------------------------- capela
def capela():
    y0, y1, wx, h, hr = 18.9, 31.1, 4.55, 4.9, 5.0; ym = (y0 + y1) / 2; J_ = [(y, .62, 2.5, 1.4) for y in (2.6, 5.4, 8.2)]
    for k in (-1, 1): wall((k * wx, y0), (k * wx, y1), h, .7, 0, m='muro', holes=J_, seed=60, base=0.); [arch((k * wx, y0 + q[0], 1.4), 90, .62, 2.5, .84, bw=.16, N=3) for q in J_]
    for k in (-1, 1):
        for q in J_: v = [(k * wx, y0 + q[0] + a * .3, 1.42 + b) for a, b in ((-1, 0), (1, 0), (1, 1.95), (0, 2.45), (-1, 1.95))]; add('janela' if q[0] > 3 else 'z_breu', v, [[0, 1, 2, 3, 4]], [[(.1, 0), (.3, 0), (.3, .4), (.2, .5), (.1, .4)]], 30)
        for y in (y0 + .3, y0 + 4.0, y0 + 6.8, y1 - .4): bx('pedra', (k * (wx + .55), y, -.3), (.8, .75, 3.3), sc=.5); bx('pedra', (k * (wx + .42), y, 2.9), (.55, .7, 1.4), sc=.5, taper=.6)
    def oitao(y, porta_=False, fr=-1):
        wall((-wx - .35, y), (wx + .35, y), h, .7, 0, m='muro', holes=[(wx + .35, 2.44, 3.5, 0)] if porta_ else [], seed=61, base=0.)
        for s in (-1, 1):
            yy = y + s * .35; xs = np.linspace(-wx - .35, wx + .35, 9); tp = lambda x: h + (hr + .5) * (1 - abs(x) / (wx + .35)) + .12; v = [(x, yy, h - .02 + (tp(x) - h + .02) * t) for x in xs for t in (0, .3, .68, 1)]; f = [[i * 4 + j, i * 4 + 4 + j, i * 4 + 5 + j, i * 4 + 1 + j] for i in range(8) for j in range(3)]; f = f if s < 0 else [q[::-1] for q in f]; add('muro', v, f, [[(v[k][0] * .36, v[k][2] * .36) for k in q] for q in f], 30)
        for k in (-1, 1): viga('pedra', (k * (wx + .5), y, h - .0), (0, y, h + hr + .72), .9, .2, sc=.5)
    oitao(y0, True); oitao(y1)
    L = Loc(0, ym, 90, 0.); telhado(L, 'telha', y1 - y0 - .4, 2 * wx + .4, h, hr, bei=.45, cede=.12, cols=6)
    [viga('z_tabua', (-wx, y, h - .1), (wx, y, h - .1), .26) for y in np.linspace(y0 + 1.6, y1 - 1.6, 4)]; [viga('z_tabua', (0, y, h), (0, y, h + hr - .3), .18) for y in np.linspace(y0 + 1.6, y1 - 1.6, 4)]
    # fachada: arco, portas abertas, rosácea, sineira
    arch((0, y0, 0), 0, 2.3, 3.9, 1.0, bw=.34, N=4); cantos((0, y0, 0), 0, 2.3, 3.9, 2.44, 3.5, .68, bw=.34); [bx('z_tabua', (k * 1.72, y0 - .95, 0), (1.12, .1, 3.0), k * -68) for k in (-1, 1)]; piso('pedra', -1.7, y0 - 1.3, 1.7, y0 + .1, .045, .5, .5)
    n = 16; c = (0, y0 - .42, 6.45); r = 1.25; add('rosacea', [c] + [(r * math.cos(a), c[1], c[2] + r * math.sin(a)) for a in np.linspace(0, 6.2832, n + 1)[:-1]], [[0, 1 + i, 1 + (i + 1) % n] for i in range(n)], [[(.5, .5), (.5 + .5 * math.cos(i * 6.2832 / n), .5 + .5 * math.sin(i * 6.2832 / n)), (.5 + .5 * math.cos((i + 1) * 6.2832 / n), .5 + .5 * math.sin((i + 1) * 6.2832 / n))] for i in range(n)], 30); part('pedra', lathe('ro', [(1.24, -.05), (1.52, -.05), (1.52, .16), (1.24, .16)], n=n, R=eul(90, 0, 0)), .6, (0, y0 - .34, 6.45))
    luz(0, y0 - 1.6, 6.3, (.8, .45, 1.), 9., .8, 'janela', 0)
    for k in (-1, 1): bx('muro', (k * .72, y0, h + hr + .4), (.34, .7, 1.5), sc=.5)
    bx('pedra', (0, y0, h + hr + 1.85), (2.1, .95, .22), sc=.5, fundo=True); part('ferro', lathe('sino', [(0, .62), (.12, .6), (.2, .42), (.25, .14), (.36, 0), (.31, 0), (.1, .5)], n=9), 1., (0, y0, h + hr + .95)); viga('pedra', (0, y0, h + hr + 2.0), (0, y0, h + hr + 3.5), .16); viga('pedra', (-.5, y0, h + hr + 2.95), (.5, y0, h + hr + 2.95), .15)
    # dentro
    piso('z_laje', -4.3, y0 - .3, 4.3, y1 - .3, .035, 1.5, .33)
    for i, y in enumerate((21.6, 23.4, 25.2)):
        for k in (-1, 1):
            if (i, k) == (1, 1): B = Loc(2.5, y, 16, .02); B.bx('z_tabua', (0, 0, .1), (2.3, .42, .08), 0, (82, 0)); B.bx('z_tabua', (0, .3, 0), (2.3, .08, .5)); B.seg((-1, 0), (1, 0), .5); continue
            B = Loc(k * 2.55, y, R.uniform(-3, 3), .02); B.bx('z_tabua', (0, 0, .42), (2.4, .42, .07)); [B.bx('z_tabua', (a * 1.05, .05, 0), (.09, .5, .46)) for a in (-1, 1)]; B.bx('z_tabua', (0, .24, .42), (2.4, .06, .5), 0, (-8, 0)); B.seg((-1.05, .05), (1.05, .05), .5)
    bx('pedra', (0, 29.35, 0), (6.4, 2.9, .13), sc=.5); bx('pedra', (-.6, 29.6, .1), (2.4, .85, .92), sc=.6); bx('pedra', (-.6, 29.6, 1.0), (2.7, 1.05, .14), sc=.6, fundo=True); folha('z_linho', [[(x, 29.02, .52 + .06 * math.sin(x * 9)) for x in np.linspace(-1.4, .2, 6)], [(x, 29.04, 1.16) for x in np.linspace(-1.4, .2, 6)], [(x, 29.95, 1.165) for x in np.linspace(-1.4, .2, 6)]], .7); seg((-1.7, 29.6), (.5, 29.6), .85)
    for x, y, z, n_ in ((-1.5, 29.6, 1.14, 4), (-.6, 29.75, 1.14, 2), (.35, 29.55, 1.14, 4), (-2.6, 29.3, .1, 4), (2.9, 29.9, .1, 4), (-3.5, 25.6, .02, 3)): candles(x, y, z, n_)
    part('vela', loft('cera', [((-1.5, 29.05, 1.18), .16, .10), ((-1.5, 28.98, 1.0), .12, .05), ((-1.46, 28.98, .7), .06, .03), ((-1.46, 28.98, .5), 0, 0)], n=6), 1., (0, 0, 0)); part('vela', loft('cera2', [((.3, 29.05, 1.18), .2, .10), ((.3, 28.98, .9), .13, .05), ((.33, 28.98, .4), .07, .03), ((.33, 28.98, .1), .16, .1), ((.33, 28.98, .05), 0, 0)], n=6), 1., (0, 0, 0))
    # santo sem cabeça, com um balde no lugar
    bx('pedra', (-.6, 30.45, 0), (1.1, .8, 1.5), sc=.6); part('pedra', loft('st', [((-.6, 30.4, 1.5), .42, .32), ((-.6, 30.4, 1.9), .34, .27), ((-.6, 30.38, 2.6), .30, .22), ((-.6, 30.4, 2.95), .34, .2), ((-.6, 30.4, 3.12), .12, .1), ((-.6, 30.4, 3.2), 0, 0)], n=9), .8, (0, 0, 0)); [part('pedra', loft('br', [((-.6 + k * .32, 30.35, 2.9), .1, .1), ((-.6 + k * .42, 30.2, 2.5), .09, .09), ((-.6 + k * .12, 29.98, 2.55), .06, .06), ((-.6 + k * .02, 29.95, 2.7), 0, 0)], n=6), .8, (0, 0, 0)) for k in (-1, 1)]; part('ferro', lathe('balde', [(.2, 0), (.24, .3), (0, .31)], n=8, R=eul(180, 0, 0)), 1., (-.6, 30.38, 3.5)); arch((-.6, 30.72, 0), 0, 1.9, 4.0, .4, bw=.25, N=4)
    for k in (-1, 1): lampiao(Loc(k * 1.6, 24.4, 0, 0.), 0, 0, 3.0, 1.0 if k > 0 else 0, 8.); viga('ferro', (k * 1.6, 24.4, 3.35), (k * 1.6, 24.4, 4.7), .03, pontas=False)
    luz(-.6, 28.4, 2.2, (1., .48, .18), 9.5, 1.5, 'janela', 0); marca('monge', 1.75, 28.3, -22); marca('altar', -.6, 27.7, 180)
capela()
# ---------------------------------------------------------------- cemitério e segredo 1
for i, (x, y, k, r) in enumerate(((-7.6, 20.4, 0, 8), (-10.6, 20.0, 2, -10), (-13., 21.4, 1, 14), (-7.2, 23.4, 1, -6), (-11.7, 24.2, 0, 12), (-7.4, 26.6, 4, 4), (-12.9, 26.8, 3, -8), (-8.0, 32.8, 2, 0), (-12.6, 30.4, 0, 20), (-13.4, 24.4, 0, -20))): tomb(x, y, k, r)
cerca_ferro((-13.8, 18.6), (-14.4, 32.8), 1.5); cerca_ferro((-14.4, 33.4), (-5.4, 34.), 1.5); tree(-13.4, 17.2, 6., 41, .3, lod=1); tree(-6.0, 33.0, 6.5, 44, .32, lod=1); tomb(-9.7, 32.3, 4, 90); candles(-9.0, 31.2, None, 4); marca('segredo1', -9.9, 30.0, 0); pt = V(-10.8, 27.9); part('chao2', loft('terra', [((0, 0, -.1), .9, .6, (0, 0, 1)), ((0, 0, .35), .55, .35, (0, 0, 1)), ((0, 0, .5), 0, 0)], n=9), .5, (-11.6, 28.6, Hh(-11.6, 28.6))); viga('z_tabua', (-11.5, 28.5, .2), (-11.3, 28.9, 1.6), .05)
arch((-6.9, 16.6, Hh(-6.9, 16.6) - .1), -42, 2.4, 3.1, .5, 'ferro', bw=.12, N=3); cerca_ferro((-8.3, 15.4), (-8.9, 14.8), 1.5); cerca_ferro((-5.6, 17.8), (-4.9, 18.4), 1.5)
# ---------------------------------------------------------------- roça de espantalhos e segredo 2
def espanta(x, y, rot, s=1., m='z_pardo', aponta=None, tomba=0):
    L = Loc(x, y, rot); L.viga('z_tabua', (0, 0, -.3), (.03, tomba, 2.2 * s), .10); L.viga('z_tabua', (-.75 * s, tomba * .7, (1.52 if not aponta else 1.40) * s), (.75 * s, tomba * .7, (1.50 if not aponta else 1.72) * s), .07); roupa(L, .0, -.06 + tomba * .6, 1.12 * s, 'tunica', m, 1.05 * s, onda=.09); L.part('z_linho', loft('cab', [((0, 0, 1.62), .06, .06), ((0, -.02, 1.72), .14, .13), ((0, -.02, 1.88), .17, .15), ((0, 0, 2.02), .10, .09), ((0, 0, 2.07), 0, 0)], n=8), 1., (.02, tomba * .85, 0)); [L.part('z_breu', lathe('o', [(.03, 0), (0, .01)], n=5, R=eul(90, 0, 0)), 1, (k * .065, -.16 + tomba * .85, 1.88)) for k in (-1, 1)]
    for k in (-1, 1): z = (1.51 if not aponta else 1.56 + k * .16) * s; L.part('z_monte', loft('mao', [((k * .62 * s, 0, z), .05, .05), ((k * .78 * s, 0, z - .02), .10, .09), ((k * .92 * s, 0, z - .06), 0, 0)], n=6), 1.4, (0, tomba * .7, 0))
    L.part('z_monte', loft('chapeu', [((0, 0, 1.94), .32, .32), ((0, 0, 2.0), .16, .16), ((0, 0, 2.2), .10, .10), ((.04, 0, 2.24), 0, 0)], n=9), 1., (.02, tomba * .85, 0)); L.col(0, 0, .38)
espanta(-1.6, -15.2, 176, 1., 'z_pardo'); espanta(4.6, -14.6, 190, .95, 'z_azul', tomba=.25); espanta(-.8, -20.4, 185, 1.05, 'z_linho'); espanta(4.9, -20.2, 172, 1., 'z_vermelho'); espanta(2.2, -25.6, 268, 1., 'z_pardo', aponta=1); espanta(-3.4, -24.6, 200, .8, 'z_linho', tomba=-.2)
for j in range(6):
    y = -13.4 - j * 2.05
    for i in range(9):
        x = -3.4 + i * 1.12 + R.uniform(-.2, .2)
        if abs(x - 1.4) > .9 and R.random() < .8: tuft(x, y + R.uniform(-.25, .25), R.uniform(.4, .85))
palheiro(7.0, -24.4, 1.4, 1.5, 4); palheiro(4.2, -30.0, 1.5, 1.2, 6); palheiro(-3.6, -28.0, 1.7, 1.4, 7); marca('segredo2', 6.1, -27.4, 0); caixa(7.1, -28.3, .7, 25); lampiao(Loc(7.1, -28.3, 0), 0, 0, .62, .8, 4.5); varal((-4.6, -13.2), (-8.2, -12.0), 2.3, [('lencol', 'z_linho', 1.), ('camisinha', 'z_azul', .9), ('calca', 'z_pardo', .9)])
# ---------------------------------------------------------------- varais, trastes da praça, cercas
varal((-13.0, 8.4), (-9.0, 11.4), 2.5, [('tunica', 'z_linho', 1.), ('saia', 'z_vermelho', 1.), ('camisinha', 'z_linho', 1.), ('calca', 'z_azul', .95)]); varal((11.6, 5.8), (14.0, 9.6), 2.4, [('tunica', 'z_pardo', 1.), ('lencol', 'z_linho', .8), ('camisinha', 'z_vermelho', 1.)])
barril(-12.6, 2.2); barril(-12.2, 1.2, .34, .85); caixa(5.4, 11.8, .8, 20); caixa(6.2, 12.2, .6, -12); barril(12.4, 3.6); palheiro(-3.4, 11.4, 1.0, .7, 2); roda(Loc(-13.4, -.4, 70), 0, 0, .58, .62, tilt=-14); roda(Loc(13.2, -7.6, -40), 0, 0, .5, .55, tilt=-16)
for a, b, c in (((-15, -.8), (-26, -2.2), 0), ((-14.6, -8.0), (-26, -9.6), 0), ((10.4, 13.8), (18.6, 21.0), 0), ((14.2, 9.8), (22.4, 16.4), 0), ((-3.8, -21.4), (-5.4, -29), 0), ((7.4, -21.6), (9.4, -29), 0), ((-3.6, 33.2), (4.8, 33.2), 0)):
    a, b = V(*a), V(*b); L_ = np.linalg.norm(b - a); n = max(2, round(L_ / 2.0)); ps = [a + (b - a) * i / n for i in range(n + 1)]
    for i, p in enumerate(ps): bx('z_tabua', (*p, Hh(*p) - .3), (.15, .15, 1.45 + R.uniform(-.15, .15)), R.uniform(0, 90), (R.uniform(-8, 8), R.uniform(-8, 8)))
    for i in range(n):
        for z in (.45, .92):
            if R.random() < .82: q0, q1 = ps[i], ps[i + 1]; viga('z_tabua', (*q0, Hh(*q0) + z + R.uniform(-.1, .1)), (*q1, Hh(*q1) + z + R.uniform(-.18, .1)), .05, .12, pontas=False)
    seg(a, b, .4)
for x, y in ((-2.4, 14.6), (10.6, 11.4), (-17.4, -2.2)): poste(x, y, 2.8, r=.16); O = Loc(x, y, 0 if x < 0 else 180); O.viga('z_tabua', (0, 0, 2.62), (.72, 0, 2.7), .1); lampiao(O, .64, 0, 2.18, 1.1, 8.)
# portal da Coutada (oeste): dois mastros com presas e o brasão; portal do canil (nordeste)
def portal(x, y, rot, brasao, ouro=False):
    L = Loc(x, y, rot); [L.bx('z_tabua', (k * 2.3, 0, -.4), (.34, .34, 4.4), 0, (0, k * -2)) for k in (-1, 1)]; L.viga('z_tabua', (-3., 0, 3.75), (3., 0, 3.68), .3); L.viga('z_tabua', (-2.3, 0, 2.9), (-1.4, 0, 3.7), .16); L.viga('z_tabua', (2.3, 0, 2.9), (1.4, 0, 3.7), .16); L.escudo(brasao, 0, -.24, 3.35, 1.15, tilt=-6); [L.col(k * 2.3, 0, .42) for k in (-1, 1)]
    if ouro: [L.tubo('z_osso', [(k * 1.1, -.1, 3.95), (k * 1.7, -.15, 4.1), (k * 2.0, -.1, 4.6), (k * 1.8, -.05, 5.1)], [.10, .09, .06, 0.], n=6) for k in (-1, 1)]
    return L
portal(-23.6, -5.3, 90 - 8, 'javali', True); portal(17.6, 16.2, -40, 'raspado')
marca('saida_coutada', -26.0, -5.8, -90); marca('de_coutada', -22.0, -5.1, 90); marca('saida_canil', 20.6, 18.6, 140); marca('de_canil', 17.6, 16.0, -45)
# ---------------------------------------------------------------- luzes de festa (acesas depois do Barão): janelas que estavam escuras e lanternas de papel
with peca('luz_festa', 0, 0, 0, z=0.):
    for x, y, r, w_, d_, z0 in ((-10.6, 14.8, 38, 5.6, 4.4, 0), (8.2, 16.6, -26, 6., 4.6, 0), (8.4, -18.6, 206, 5.6, 4.4, 0)):
        L = Loc(x, y, r); L.z = min(Hh(*L.xy(a, b)) for a in (-w_ / 2, w_ / 2) for b in (-d_ / 2, d_ / 2)) - .05; add('janela', [L.p(w_ * .2 + a * .34, -d_ / 2 - .165, 1.17 + b * .68) for a, b in ((-1, 0), (1, 0), (1, 1), (-1, 1))], [[0, 1, 2, 3]], [[(0, 0), (.3, 0), (.3, .3), (0, .3)]], 30)
    A_, B_ = (-1.2, 0, 2.95), (-9.6, 11.8, 3.3)
    for a, b in (((1.2, .3, 2.95), (5.2, 11.6, 3.4)), ((-1.2, -.3, 2.95), (-10.4, -9.4, 3.2)), ((1.2, -.3, 2.95), (13.4, -1.6, 3.))):
        a, b = V(*a), V(*b); corrente('z_couro', tuple(a), tuple(b), .7, 8, .014)
        for i in range(1, 6): t = i / 6; p = a + (b - a) * t - V(0, 0, .7 * 4 * t * (1 - t)); part('janela', lathe('l', [(0, -.30), (.07, -.28), (.10, -.17), (.07, -.06), (0, -.04)], n=6), 1, tuple(p))
for x, y, z in ((2.9, 5.0, 2.3), (-5.0, -4.4, 2.2), (6.6, -.9, 2.2), (-9.6, 11.6, 2.)): luz(x, y, z, (1., .55, .2), 8., 1.3, 'janela', 0); LUZ[-1]['id'] = 'festa'
TR = Loc(6.4, 3.0, -52); [TR.bx('z_tabua', (k * .85, 0, -.2), (.2, .2, 1.75)) for k in (-1, 1)]; TR.bx('z_tabua', (0, 0, .92), (1.9, .12, .26), fundo=True); TR.bx('z_tabua', (0, 0, 1.19), (1.9, .12, .26), 0, (0, 1), fundo=True); [TR.part('z_breu', lathe('f', [(r, 0), (0, .004)], n=9, R=eul(90, 0, 0)), 1, (x, -.064, 1.185)) for x, r in ((0, .13), (-.46, .065), (.46, .065))]; TR.pinta('marca', 0, -.07, 1.44, .3, .3); TR.seg((-.85, 0), (.85, 0), .42); TR.bx('z_tabua', (0, .75, 0), (1.5, .35, .4)); TR.col(0, .75, .55)
CO = Loc(9.6, 3.4, 58); CO.bx('z_tabua', (0, 0, .1), (2.2, .75, .10)); [CO.bx('z_tabua', (0, k * .34, .12), (2.2, .08, .42)) for k in (-1, 1)]; [CO.bx('z_tabua', (k * 1.08, 0, .0), (.10, .8, .58)) for k in (-1, 1)]; CO.seg((-1, 0), (1, 0), .55); cranio(CO, .3, .1, .3, .9, rot=50, tilt=-30)
tree(-7.6, -2.6, 5.4, 77, .38, lod=0, dens=.8); T0 = Loc(-7.6, -2.6, 0); [T0.tubo('z_linho', [(a, b, 3.6), (a * 1.05, b, c)], .02, n=3) for a, b, c in ((.7, .2, 2.3), (-.5, -.6, 2.5))]; lampiao(T0, .74, .2, 1.95, .9, 6.5)
# ---------------------------------------------------------------- mato, árvores, fundo
for i, (x, y, h) in enumerate(((-21, 1.5, 7), (-20, -10.5, 7.5), (-29.5, -1, 8), (-19, 12.5, 7), (6.2, 26, 7.5), (8.5, 32, 7), (14.5, 21.5, 7), (24, 12, 7.5), (22.5, -5, 7.5), (13, -24, 7), (-12, -23.5, 7.5), (0, -33, 7.5), (-19.5, -18, 7.5))): arvore(x, y, h, 500 + i, dens=.5)
fora = [(6.4, 3, 1.4), (9.6, 3.4, 1.4), (0, 0, 2.6), (0, -1.6, 2.4), (-5.6, 7, 2.3)]
espalha(180, -26, 21, -29, 33, lambda x, y: tuft(x, y, R.uniform(.35, .8)), .3, -.4, evita=fora + [(16.6, -2.4, 4)]); espalha(115, -31, 27, -33, 38, lambda x, y: tuft(x, y, R.uniform(.5, 1.2)), .5, 5., .8)
espalha(20, -11, 12, -10, 10, lambda x, y: feno(x, y, R.uniform(.2, .4)), -.6, -1.); espalha(24, -14, 14, -12, 12, lambda x, y: pedregulho(x, y, R.uniform(.12, .3), R.randint(0, 99)), .4, -.4, evita=fora); espalha(14, -28, 24, -28, 34, lambda x, y: pedregulho(x, y, R.uniform(.4, .9), R.randint(0, 99)), .5, 3., .6)
def longe_():                                       # o solar do duque sobre o morro, com a janela dele acesa; a muralha da Coutada a oeste
    for x, y, r, h, rf, l in ((36, 40, 4.5, 26, 11, 3), (30, 47, 3.4, 18, 9, 2), (-52, -4, 4, 17, 0, 1), (-50, -24, 4, 15, 8, 1), (-48, 18, 3.6, 15, 0, 1), (2, 62, 3.6, 19, 9, 1), (-24, 56, 3.2, 14, 7, 1)): tower(x, y, r, h, 8, rf, True, l, base=2.5, sc=.2, collide=False)
    for a, b, h in (((30, 47), (36, 40), 13), ((-52, -4), (-48, 18), 9), ((-52, -4), (-50, -24), 9)): wall(a, b, h, 1.8, .06, step=4, sc=.2, base=2.5, collide=False)
far(longe_)
fecha('z_vila', clareia={'z_reboco': .24, 'z_tabua': .10})
