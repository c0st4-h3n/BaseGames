"""Canil do Duque: pátio murado atrás do solar. Sul: celas (a do meio é a do jogador). Norte: fachada do solar com o escudo raspado e a janela acesa.
Leste: parede dos quatro selos e a jaula do sabujo. Oeste: portão para a vila."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from z_comum import *
area(ret=[(-13, -9.2, 13, 11.2), (-9, -12.8, 9, -9), (-18.6, 3.1, -12.6, 6.3), (12.6, -5.6, 16.6, -2.6)], tret=[(-13, 3.4, 0, 6), (-1.6, -12.8, 1.6, 11), (-9, -12.8, 9, -9.6), (12, -6, 17, -2)], tcap=[((0, 1.5), (0, 1.5), 3.6)], relevo=.55, lim=(-26, 24, -22, 24), parede=3.2, parede2=6.)
terrain(passo=1.4)
# ---------------------------------------------------------------- muros do pátio
def ameias(a, b, h, seed=0, m='muro'):
    a, b = V(*a), V(*b); L = np.linalg.norm(b - a); d = (b - a) / L; r = math.degrees(math.atan2(d[1], d[0])); q = random.Random(seed)
    for i in range(int(L / 1.5)):
        t = .8 + i * 1.5; p = a + d * t
        if q.random() < .86: bx(m, (p[0], p[1], h - .06), (.78, .52, q.uniform(.55, .8)), r, (0, q.uniform(-3, 3)), sc=.4)
        if q.random() < .5: viga('ferro', (p[0] + d[0] * .6, p[1] + d[1] * .6, h - .1), (p[0] + d[0] * .6 + q.uniform(-.1, .1), p[1] + d[1] * .6, h + 1.), .05, w2=.01, pontas=False)
H = 4.7
wall((-13, -13), (-13, 11.4), H, .8, .04, holes=[(17.7, 3.04, 3.3, 0)], seed=1, step=1.6); ameias((-13, -13), (-13, 3), H, 1); ameias((-13, 6.4), (-13, 11), H, 2)
wall((13, 11.4), (13, -13), H, .8, .04, holes=[(15.5, 2.4, 2.4, 0)], seed=2, step=1.6); ameias((13, 11), (13, -13), H, 3)
wall((-13, -13.1), (13, -13.1), H, .8, .04, seed=3, step=1.6); ameias((-13, -13.1), (13, -13.1), H, 4)
# túnel do portão, torres e grade
arch((-13, 4.7, 0), 90, 2.9, 3.5, 1.1, bw=.36, N=4); cantos((-13, 4.7, 0), 90, 2.9, 3.5, 3.04, 3.3, .76, bw=.36); wall((-18.8, 3.0), (-13, 3.0), 3.6, .6, .05, seed=5, m='musgo'); wall((-18.8, 6.4), (-13, 6.4), 3.6, .6, .05, seed=6, m='musgo'); [bx('muro', (-16, y, 3.4), (6., .8, .5), sc=.4, fundo=True) for y in (3.2, 4, 4.8, 5.6, 6.3)]
seg((-18.9, 3), (-18.9, 6.4), .5); add('z_breu', [(-18.6, 3, -.2), (-18.6, 6.4, -.2), (-18.6, 6.4, 3.6), (-18.6, 3, 3.6)], [[0, 1, 2, 3]], [[(0, 0), (1, 0), (1, 1), (0, 1)]], 30)
O = Loc(-15.0, 4.7, 90); O.viga('ferro', (0, 0, 3.4), (0, 0, 2.95), .03, pontas=False); lampiao(O, 0, 0, 2.6, 1.3, 7.)
for y, r in ((1.5, 1.5), (7.9, 1.5)): tower(-13.6, y, r, 7.6, 9, 2.6, True, 0, sc=.36)
with peca('portao', -16.2, 4.7, 90):
    P = Loc(-16.2, 4.7, 90); [P.bx('z_tabua', (x, 0, -.05), (.17, .15, 3.2), sc=.8) for x in np.linspace(-1.35, 1.35, 8)]; [P.bx('ferro', (0, -.09, z), (3.0, .05, .14)) for z in (.45, 1.4, 2.4)]; [P.part('ferro', lathe('e', [(.07, .22), (0, 0)], n=4), 1, (x, 0, -.2)) for x in np.linspace(-1.35, 1.35, 8)]
# ---------------------------------------------------------------- celas (sul)
xs = (-9, -5.4, -1.8, 1.8, 5.4, 9); F = -9.2
for i, x in enumerate(xs): wall((x, -12.9), (x, F), 2.75, .42, 0, m='musgo', seed=i, step=1.3, sc=.45); bx('pedra', (x, F - .02, -.2), (.62, .62, 2.95), sc=.6)
wall((-9, -12.75), (9, -12.75), 3.5, .3, 0, m='musgo', collide=False, step=1.8, sc=.45); viga('z_tabua', (-9.4, F - .05, 2.72), (9.4, F - .05, 2.66), .30, .26)
zt = lambda y: 3.72 + (y + 12.9) * -.24
f = lambda x, y, e=0.: (x, y, zt(y) + .07 * math.sin(x * 1.7) + e); X9 = np.linspace(-9.6, 9.6, 10); folha('telha', [[f(x, -8.45, -.14) for x in X9], [f(x, -8.45) for x in X9], [f(x, -10.6) for x in X9], [f(x, -12.9) for x in X9]], .55, 50); folha('z_tabua', [[f(x, -8.5, -.13) for x in X9][::-1], [f(x, -12.9, -.13) for x in X9][::-1]], .6)
[viga('z_tabua', f(x, -8.6, -.20), f(x, -12.7, -.20), .13) for x in np.linspace(-9, 9, 11)]
for x in (-9.6, 9.6): add('musgo', [(x, -12.9, 0), (x, F, 0), (x, F, zt(F) - .1), (x, -12.9, zt(-12.9) - .1)][::1 if x > 0 else -1], [[0, 1, 2, 3]], [[(0, 0), (1.5, 0), (1.5, 1.2), (0, 1.5)][::1 if x > 0 else -1]], 30)
for k, x in enumerate((-7.2, -3.6, 0, 3.6, 7.2)):
    L = Loc(x, F, 0, 0.)
    if k != 2:                                      # celas fechadas: palha, tigela, ossos
        grade(L, -1.5, 1.5, 0, 2.62, 0, .24, .024); L.seg((-1.8, 0), (1.8, 0), .4); palheiro(x + (-.5, .6, 0, -.6, .4)[k], -11.7, 1.05, .32, k, c=False); tigela(x + .7, -10.1); [ossinho(x + R.uniform(-1.2, 1.2), R.uniform(-11.6, -10), R.uniform(0, 180), R.uniform(.7, 1.1)) for _ in range(3)]
        corrente('ferro', (x - 1.0, -12.55, 1.35), (x - .2, -11.3, .08), .10, 5)
    L.bx('z_tabua', (0, -.10 if k != 2 else .1, 2.36), (.9, .06, .3), 0, (0, R.uniform(-4, 4)))
grade(Loc(1.62, F, 0, 0.).sub(0, 0, 0, 74), .08, 3.0, 0, 2.5, .03, .24, .024)        # o portão da cela do jogador, aberto para fora
seg((1.7, -9.1), (2.4, -6.4), .34)
# a cela do jogador: catre, manta, tigela, riscos dos dias e um cavalinho de pau
C0 = Loc(-.95, -11.7, 0); C0.bx('z_tabua', (0, 0, 0), (1.15, 2.0, .22), sc=.8); part('z_palha', loft('col', [((0, 0, .2), .55, .96, (0, 0, 1)), ((0, 0, .34), .58, .98, (0, 0, 1)), ((0, 0, .42), .44, .84, (0, 0, 1)), ((0, 0, .43), 0, 0)], n=10), .9, (-.95, -11.7, 0), 0, 60)
folha('z_pardo', [[(-1.55, y, .24), (-1.3, y, .47), (-.9, y + .05, .50), (-.5, y, .46), (-.32, y + .06, .16)][::1] for y in (-12.0, -11.6, -11.1, -10.72)], .7, 60); part('z_linho', loft('trav', [((-1.35, -12.35, .5), 0, 0), ((-1.3, -12.35, .5), .11, .10), ((-.95, -12.38, .52), .14, .12), ((-.6, -12.35, .5), .11, .10), ((-.55, -12.35, .5), 0, 0)], n=7), 1., (0, 0, 0))
seg((-1.0, -12.4), (-1.0, -11.1), .62); W0 = Loc(0, -12.6, 180, 0.); W0.pinta('riscos', 0, -.03, 1.45, 1.7, 1.25); Loc(-1.58, -11.3, 90, 0.).pinta('riscos', 0, 0, 1.25, 1.2, .9)
tigela(1.05, -10.4, None, .2); bx('z_tabua', (1.2, -12.1, 0), (.5, .4, .42), 12, sc=1.); part('vela', loft('v', [((0, 0, 0), .05, .05), ((0, 0, .1), .035, .035), ((0, 0, .102), 0, 0)], n=6), 1, (1.2, -12.1, .42)); luz(1.2, -12.1, .58, (1., .5, .16), 6.5, 1.9, 'fogo', .2); col(1.25, -12.1, .5)
K = Loc(.45, -12.2, 30, 0.); K.bx('z_tabua', (0, 0, .14), (.30, .09, .11), sc=1.5); [K.bx('z_tabua', (a * .11, b * .03, 0), (.035, .035, .15)) for a in (-1, 1) for b in (-1, 1)]; K.viga('z_tabua', (-.12, 0, .22), (-.19, 0, .36), .07); K.viga('z_tabua', (-.17, 0, .35), (-.28, 0, .32), .06)
corrente('ferro', (1.55, -11.2, 1.45), (1.50, -11.5, .75), -.02, 4); part('z_couro', lathe('col', [(.13, 0), (.13, .06), (.11, .06), (.11, 0), (.13, 0)], n=9, R=eul(0, 70, 0)), 1, (1.5, -11.5, .66))
marca('inicio', .1, -10.7, 180)
# ---------------------------------------------------------------- fachada do solar (norte)
wall((-13, 11.7), (-3.6, 11.7), 6.0, 1., .03, seed=11, step=1.7); ameias((-13, 11.7), (-4, 11.7), 6.0, 7); bx('pedra', (-8.3, 11.15, 3.2), (9.4, .3, .22), sc=.5)
for x, h in ((-10.6, 4.6), (-6.2, 4.6), (-3.6, 9.6), (3.6, 9.6), (8.4, 8.4), (12.4, 8.4)): bx('muro', (x, 11.0, -.2), (.95, 1.3, h * .55), sc=.4); bx('muro', (x, 11.2, h * .55 - .3), (.8, .9, h * .45), sc=.4, taper=.7); col(x, 10.9, .85)
wall((-3.6, 11.9), (3.6, 11.9), 11.2, 1.2, 0, seed=12, step=1.5, collide=False); wall((3.6, 11.7), (13, 11.7), 9.0, 1., .03, seed=13, step=1.7); ameias((3.6, 11.7), (13, 11.7), 9., 8); seg((-3.6, 11.7), (3.6, 11.7), .9)
v = [(-4.1, 11.2, 11.0), (4.1, 11.2, 11.0), (0, 11.2, 15.8), (-4.1, 14.4, 11.0), (4.1, 14.4, 11.0), (0, 14.4, 15.8)]; add('muro', v[:3], [[0, 1, 2]], [[(0, 0), (3, 0), (1.5, 1.8)]], 30); telhado(Loc(0, 13.2, 90, 0.), 'telha', 4.2, 7.4, 11., 4.7, bei=.35, esp=.25, cede=0)
Z = Loc(0, 11.3, 0, 0.); arch((0, 11.25, 0), 0, 2.7, 4.2, .7, bw=.42, N=5); arch((0, 11.05, 0), 0, 3.5, 4.95, .4, bw=.3, N=5); porta(Z, -.68, .05, 1.3, 3.3, ferragem=True, esp=.14); porta(Z, .68, .05, 1.3, 3.3, ferragem=True, esp=.14); degraus(Z, 3.6, 3, .42, .13, y=-.3)
[Z.part('z_tabua', plate('p', [(k * .02, 3.2), (k * 1.36, 3.2), (k * .9, 3.75), (k * .02, 4.15)], .12), .75, (0, .08, 0)) for k in (-1, 1)]
# o escudo raspado, em pedra
o = [(-1.02, .95), (1.02, .95), (1.02, -.02), (.80, -.62), (.42, -1.02), (0, -1.28), (-.42, -1.02), (-.80, -.62), (-1.02, -.02)]; Z.part('pedra', plate('esc', o, .34), .6, (0, -.42, 6.25), ang=30); Z.part('pedra', plate('esc2', [(a * 1.18, b * 1.14 + .02) for a, b in o], .16), .6, (0, -.36, 6.25), ang=30); Z.pinta('raspado', 0, -.62, 6.16, 2.0, 2.22); Z.bx('pedra', (0, -.35, 7.35), (3.0, .5, .2)); [Z.bx('pedra', (k * 1.7, -.3, 4.95), (.34, .4, 2.2), taper=.8) for k in (-1, 1)]
# janela alta acesa, com cruz de ferro e uma sombra parada atrás
def janelao(x, y, z, w, h, sombra=False):
    win(x, y, z, 0, w, h); arch((x, y + .04, z - .05), 0, w * 2 + .1, h + .12, .34, bw=.2, N=3, leg=True); bx('ferro', (x, y - .10, z), (.06, .05, h)); [bx('ferro', (x, y - .10, z + h * q), (w * 2, .05, .05)) for q in (.3, .6)]
    if sombra: add('z_breu', [(x + a, y - .09, z + b) for a, b in ((-.02, 0), (.40, 0), (.38, .62), (.27, .80), (.27, 1.02), (.18, 1.12), (.08, 1.02), (.08, .80), (-.02, .62))], [list(range(9))], [[(0, 0)] * 9], 30)
janelao(1.9, 11.26, 8.0, .52, 2.2, True); luz(1.9, 10.4, 9.0, (1., .50, .18), 10., 1.5, 'janela', 0)
[(win(x, 11.15, z, 0, .26, .9), None) for x, z in ((6.6, 6.4),)]; tower(12.6, 14.6, 2.7, 16.5, 11, 6.5, True, 0, collide=False, sc=.34); win(11.8, 11.95, 12.4, -8, .3, 1.3)
for s in (-1, 1): tocha(Z, s * 2.55, -.05, 2.5, k=1.5, r=9.5)
# ---------------------------------------------------------------- parede dos selos (leste)
E = Loc(12.6, 6.9, -90, 0.)                           # frente de E olha para oeste; x local corre para o norte... (-Y local = -X do mundo)
E.bx('pedra', (0, .06, .0), (7.4, .35, 3.35), sc=.5); E.painel('z_reboco', -3.4, 3.4, .1, 3.2, -.14, 9, 4, .4); E.bx('pedra', (0, -.22, -.1), (7.4, .8, .3), sc=.5); E.bx('pedra', (0, -.18, 3.2), (7.9, .85, .22), sc=.5, fundo=True)
[E.bx('pedra', (x, -.20, .15), (.34, .36, 3.1), sc=.6) for x in (-3.55, 3.55)]; E.folha('telha', [[(x, -.85, 3.34) for x in (-4.1, 0, 4.1)], [(x, -.85, 3.46) for x in (-4.1, 0, 4.1)], [(x, .25, 4.15) for x in (-4.1, 0, 4.1)]], .55); E.folha('z_tabua', [[(x, -.82, 3.33) for x in (4.1, 0, -4.1)], [(x, .25, 4.0) for x in (4.1, 0, -4.1)]], .6)
for i, (c, x) in enumerate((('javali', -2.55), ('sapo', -.85), ('coruja', .85), ('lampreia', 2.55))):
    E.part('z_vermelho', lathe('n', [(.46, 0), (.40, .02), (0, .02)], n=14, R=eul(90, 0, 0)), 1, (x, -.165, 1.98)); E.part('pedra', lathe('a', [(.60, 0), (.60, .09), (.47, .09), (.45, 0), (.60, 0)], n=14, R=eul(90, 0, 0)), .8, (x, -.15, 1.98))
    E.tubo('ferro', [(x, -.12, 2.42), (x, -.36, 2.40), (x, -.40, 2.28), (x, -.34, 2.22)], [.035, .03, .026, .0], n=5); E.escudo(c, x, -.22, .98, .72)
    with peca('selo_' + c, *E.xy(x, -.33), -90, z=2.24):
        S = E.sub(x, -.33, 1.93); S.part('z_ouro', lathe('d', [(0, -.045), (.29, -.045), (.35, -.02), (.35, .03), (.30, .055), (.27, .035), (0, .035)], n=14, R=eul(90, 0, 0)), 1.6); S.pinta(c if c != 'javali' else 'marca', 0, -.052, .0 if c != 'javali' else -.03, .44, .46, m='z_selo'); S.part('z_ouro', lathe('a', [(.07, -.015), (.07, .015), (.045, .015), (.045, -.015), (.07, -.015)], n=7, R=eul(90, 0, 0)), 1, (0, 0, .36))
E.seg((-3.7, -.1), (3.7, -.1), .5)
for x in (-3.0, 0, 3.0): candles(*E.xy(x, -.42), .2, 4)
luz(*E.p(-1.3, -1.6, 2.2), (1., .52, .20), 5.5, 1.1, 'janela', 0); luz(*E.p(2.7, -1.6, 2.0), (1., .52, .20), 5.5, .9, 'janela', 0)
marca('selos', 10.4, 6.9, -90)
# ---------------------------------------------------------------- jaula do sabujo (leste, embaixo)
for y in (-5.5, -2.7): wall((13, y), (16.8, y), 3.0, .5, .1, m='musgo', seed=int(y * 3) + 40)
wall((16.7, -5.8), (16.7, -2.4), 3.0, .5, .1, m='musgo', seed=44); [bx('z_tabua', (15, y, 2.72), (4.2, .8, .1), R.uniform(-3, 3), fundo=True) for y in (-5.1, -4.3, -3.5, -2.8)]; palheiro(15.7, -4.8, .8, .3, 9, c=False); [ossinho(R.uniform(13.4, 16), R.uniform(-5, -3.2), R.uniform(0, 180), 1.2) for _ in range(6)]; cranio(Loc(12.45, -4.1, -90, 0.), 0, 0, 2.95, 1.25, tilt=-12, chifre=.7)
with peca('grade_sabujo', 12.7, -4.1, -90): grade(Loc(12.7, -4.1, -90), -1.2, 1.2, 0, 2.4, -.02, .2, .026, (.12, .5, .88))
marca('sabujo_treino', 14.9, -4.1, -90)
# ---------------------------------------------------------------- pátio: treino, feno, ferramentas
def poste(x, y, h=2.6, rot=0): bx('z_tabua', (x, y, -.2), (.2, .2, h + .2), rot, (R.uniform(-3, 3), R.uniform(-3, 3))); col(x, y, .32)
def coleira(x, y, z, rot):
    P = Loc(x, y, rot, z); P.part('ferro', lathe('arg', [(.07, 0), (.07, .02), (.05, .02), (.05, 0), (.07, 0)], n=6, R=eul(90, 0, 0)), 1); corrente('ferro', P.p(0, -.05, -.02), P.p(R.uniform(-.2, .2), -.10, -.72), -.01, 4); P.part('z_couro', lathe('col', [(.15, 0), (.15, .07), (.125, .07), (.125, 0), (.15, 0)], n=9, R=eul(68, 0, 20)), 1, (0, -.14, -.84))
for i, y in enumerate((-7.4, -5.6, -3.8, -2.0)): coleira(-12.55, y, 1.75 - .08 * i, 90)
palheiro(-9.6, -5.6, 1.9, 1.5, 3); palheiro(-11.2, -3.2, 1.2, .9, 5); palheiro(10.4, -7.4, 1.25, .8, 8)
G0 = Loc(-9.3, -5.2, 20); G0.viga('z_tabua', (.6, -.9, .6), (.25, 0, 2.5), .06); [G0.viga('ferro', (.25 + k * .1, 0, 2.45), (.2 + k * .16, .08, 3.0), .035, w2=.01) for k in (-1, 1)]; G0.viga('ferro', (.10, 0, 2.46), (.40, 0, 2.46), .04)
# carrinho de mão tombado, bebedouro, cepo com cutelo, estante de forcados
Q = Loc(-7.6, -2.6, 62); Q.bx('z_tabua', (0, 0, .30), (.9, 1.3, .08), 0, (12, 0)); [Q.bx('z_tabua', (k * .45, 0, .34), (.06, 1.3, .34), 0, (12, k * 8)) for k in (-1, 1)]; [Q.viga('z_tabua', (k * .38, .3, .42), (k * .42, 1.6, .62), .07) for k in (-1, 1)]; roda(Q, 0, -.85, .28, .3, rot=90); Q.col(0, 0, .75)
B = Loc(9.8, .2, 90); B.bx('z_tabua', (0, 0, .12), (2.4, .75, .10)); [B.bx('z_tabua', (0, k * .34, .14), (2.4, .08, .42)) for k in (-1, 1)]; [B.bx('z_tabua', (k * 1.18, 0, .0), (.10, .8, .60)) for k in (-1, 1)]; add('z_agua', [B.p(a, b, .47) for a, b in ((-1.1, -.3), (1.1, -.3), (1.1, .3), (-1.1, .3))], [[0, 1, 2, 3]], [[(0, 0), (.8, 0), (.8, .25), (0, .25)]], 30); B.seg((-1.1, 0), (1.1, 0), .55)
U = Loc(9.6, -5.0, 12); U.part('casca', lathe('cepo', [(.42, -.1), (.36, .1), (.34, .62), (0, .64)], n=9), 1.); U.viga('z_tabua', (.02, .05, .62), (.42, .1, 1.0), .05); U.bx('ferro', (-.02, .03, .60), (.05, .30, .24), 0, (0, -35)); U.col(0, 0, .6)
P = Loc(-11.9, .4, 90); P.bx('z_tabua', (0, 0, .7), (2.3, .12, .12), fundo=True); P.bx('z_tabua', (0, 0, 1.55), (2.3, .12, .12), fundo=True); [P.bx('z_tabua', (k * 1.1, 0, -.1), (.14, .14, 1.95)) for k in (-1, 1)]; P.seg((-1.1, 0), (1.1, 0), .42)
for i in range(4):
    x = -.8 + i * .52; P.viga('z_tabua', (x, -.35, .05), (x + .04, -.06, 1.75), .05); [P.viga('ferro', (x + .04 + k * .05, -.06, 1.72), (x + .04 + k * (.05 + .035 * (i % 3)), -.02, 2.2), .03, w2=.008) for k in ((-1, 1) if i % 2 else (-1, 0, 1))]
# alvos de palha crivados e barris
for x, y, r in ((6.2, 8.6, 14), (8.3, 8.2, -10)):
    A = Loc(x, y, r); A.part('z_palha', lathe('alvo', [(.62, -.11), (.64, .0), (.62, .11), (.3, .13), (0, .13)], n=12, R=eul(80, 0, 0)), 1., (0, 0, 1.25)); [A.viga('z_tabua', (k * .45, .1, -.1), (k * .15, .22, 1.9), .09) for k in (-1, 1)]; A.escudo('marca' if x < 7 else 'riscos', 0, -.17, 1.25, .01); A.pinta('marca', 0, -.18, 1.28, .8, .85, tilt=-10); A.viga('z_tabua', (.1, -.12, 1.3), (.25, -.9, 1.5), .035); A.col(0, 0, .7)
barril(-10.9, 8.9); barril(-10.1, 9.5, .36, .9); barril(-11.6, 9.8, .4, 1.); caixa(-9.0, 9.3, .8, 14); barril(11.4, 2.0, .38, .95); caixa(11.5, -.9 - .6, .7, 30)
for x, y in ((-5.2, -7.2), (5.6, -7.0)):
    poste(x, y, 2.7); O = Loc(x, y, 0 if x < 0 else 180); O.viga('z_tabua', (0, 0, 2.55), (.75, 0, 2.6), .1); lampiao(O, .68, 0, 2.08, 1.0, 8.)
seg((9.6, -8.6), (11.6, -7.6), .4)
# marcas do treino
marca('espantalho', 0, 1.5, 0); marca('duque', 2.9, 4.0, -36); marca('saida', -13.7, 4.7, -90); marca('de_vila', -11.3, 4.7, 90); marca('sabujo_fim', 5., -2., 0)
# ---------------------------------------------------------------- fora dos muros: morro, árvores, solar ao longe
for i, (x, y, h) in enumerate(((-18, -10, 7), (-21, -3, 8), (-19, 10.5, 6.5), (-16.5, -17, 7), (-6, -18, 7.5), (5, -17.5, 8), (15, -16, 7), (20.5, -8, 7.5), (19, 4, 7.5), (20.5, 11, 8), (-10, 17.5, 7), (-20.5, 17, 8))): arvore(x, y, h, 300 + i, dens=.8)
espalha(150, -12.6, 12.6, -8.6, 11, lambda x, y: tuft(x, y, R.uniform(.3, .75)), .15, -.5, evita=[(0, 1.5, 3.2)]); espalha(90, -24, 22, -20, 22, lambda x, y: tuft(x, y, R.uniform(.5, 1.1)), .5, 6., 1.2)
espalha(26, -11, 11, -8.5, 9.5, lambda x, y: feno(x, y, R.uniform(.2, .4)), -.5, -.8); espalha(16, -12, 12, -8.5, 10, lambda x, y: ossinho(x, y, R.uniform(0, 360), R.uniform(.7, 1.2)), -.3, -.8); espalha(18, -12.4, 12.4, -8.8, 10.8, lambda x, y: pedregulho(x, y, R.uniform(.1, .26), R.randint(0, 99)), .3, -.4)
def solar():
    for x, y, r, h, rf, l in ((-9, 24, 3.4, 21, 9, 2), (5, 27, 4.6, 27, 12, 0), (22, 26, 3.6, 24, 10, 2), (-30, 30, 4, 22, 0, 2), (34, 4, 4, 24, 10, 3), (-38, 6, 4.4, 26, 11, 3)): tower(x, y, r, h, 10, rf, True, l, base=1.5, sc=.2, collide=False)
    for a, b, h in (((-9, 24), (5, 27), 14), ((5, 27), (22, 26), 16), ((-30, 30), (-9, 24), 11), ((22, 26), (34, 4), 10)): wall(a, b, h, 1.8, .06, step=4, sc=.2, base=1.5, collide=False)
far(solar)
fecha('z_canil')
