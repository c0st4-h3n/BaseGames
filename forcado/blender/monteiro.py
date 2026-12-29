"""Monteiro: caçador grande da Casa do Javali. Pele de javali nas costas, a cabeça do bicho de capuz, barba, dentes ruins, cinto de armadilhas e lança de cruzeta.
A lança é animada pelo caminho dela no espaço (P: onde a mão direita pega; D: guinada, inclinação, giro; M: distância da mão esquerda pelo cabo) e os dois braços vão atrás por IK."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from passos import *; from mats import *; from caretas import *

# ------------------------------------------------------------------ pintura
@painter
def pelego(c, col='#1e1712', col2='#8a6a48', seed=0, cerda=1.):
    """pelo de javali: cerdas escuras de ponta clara, em tufos"""
    s = c.streak(58, 6, 3, seed); t = c.noise((13, 13, 9), 3, seed + 2); c.col(rgb(col), rgb(col2), sm(.42, .80, s * .75 + t * .35)); c.mul(.55 + .95 * c.streak(30, 3.2, 3, seed + 5)); c.H += .016 * cerda * s; blotch(c, 10, .8, seed); c.over(rgb('#5a2c18'), sm(.58, .74, c.noise(5, 3, seed + 9)) * .35)
ENC, CAB = .88, V(0, -.05, 1.66); molde = lambda c: [CAB[i] + (q - CAB[i]) / ENC for i, q in enumerate((c.x, c.y, c.z))]      # a cabeça foi modelada maior e encolhida em volta da nuca
@painter
def javali(c):
    PAINT['pelego'](c, col='#241a14', col2='#94704a', seed=8); x, y, z = molde(c); c.over(rgb('#8a5648') * (.6 + .7 * c.noise(26, 3)[:, None]), sm(-.38, -.47, y) * .9); c.dark(sm(.55, .8, np.sin(y * 110) * .5 + .5) * sm(-.20, -.30, y) * sm(-.46, -.40, y), .55)
    for s in (-1, 1): d = np.hypot((y + .225) / 1.5, (z - 2.075)); m = x * s > .06; c.dark(sm(.030, .016, d) * m, .93); c.mul(1 + .8 * sm(.012, 0, np.abs(d - .038)) * m)
    for s in (-1, 1): d = np.hypot((x - s * .034) / .8, (z - 2.022) / 1.2); c.dark(sm(.026, .016, d) * (y < -.505), .95)
@painter
def rosto(c):
    PAINT['skin'](c, col='#a8745a', col2='#4a2a22', seed=5, wr=1.3); x, y, z = molde(c); f = y < -.10
    for s in (-1, 1): d = np.hypot((x - s * .058) / 1.25, z - 1.868); c.dark(sm(.052, .018, d) * f, .88)
    c.dark(sm(.014, .0, np.abs(z - 1.912 - .10 * np.abs(x))) * f, .5); c.dark(sm(.03, .0, np.abs(np.abs(x) - .075 - (1.85 - z) * .25)) * f * (z < 1.85), .45); c.over(rgb('#7a2a22'), sm(.07, .02, np.hypot(x, (z - 1.835))) * f * .5)
    q = np.abs(x * 1. + (z - 1.88) * .45 - .075); c.over(rgb('#c89a86'), sm(.007, .002, q) * f * (z > 1.80)); c.dark(sm(.016, .008, q) * (q > .006) * f * (z > 1.80), .4)          # cicatriz
    c.dark(sm(1.785, 1.768, z), .7)
@painter
def mandib(c): PAINT['skin'](c, col='#8a5a48', col2='#3a2019', seed=7); c.over(V(.03, .008, .008), sm(.70, .80, c.v))
@painter
def dente(c, col='#a88a4a'): PAINT['bone'](c, col=col, seed=3); c.over(rgb('#3a2410'), sm(.45, .7, c.noise(40, 3, 5)) * .8)
@painter
def barba_p(c, seed=0): PAINT['pelo_m'](c, '#241a16', '#8d7f70', seed); c.over(rgb('#5a3a22'), sm(.5, .7, c.noise(9, 3, seed)) * .4)
@painter
def pelo_m(c, col='#241a16', col2='#8a7a68', seed=0): c.col(rgb(col), rgb(col2), sm(.35, .75, c.streak(44, 4, 3, seed))); c.mul(.5 + 1. * c.streak(70, 6, 3, seed + 3)); c.H += .012 * c.streak(40, 4, 2, seed)
@painter
def gibao(c):
    PAINT['leather'](c, col='#5e3420', seed=12, sm_=[.18, .34, .66, .82], folds=0); blotch(c, 8, .9, 4); x, z = c.x, c.z; f = c.y < 0
    c.H -= .02 * sm(.022, .006, np.abs(x)) * f; c.dark(sm(.020, .008, np.abs(x)) * f, .9)                          # abertura da frente e cadarço
    k = (z % .07) / .07; d = np.minimum(np.abs(np.abs(x) - k * .05), np.abs(np.abs(x) - (1 - k) * .05)); c.over(rgb('#b09a6c'), sm(.010, .004, d) * (np.abs(x) < .055) * f * (z > 1.08)); c.dark(sm(.55, .8, c.streak(20, 1.4, 3, 9)), .5)
    c.over(rgb('#3a120e'), sm(.60, .72, c.noise(7, 4, 21)) * f * .75)                                             # sangue velho
@painter
def ferro_m(c, seed=0, rust=.6): PAINT['metal'](c, tint='#6f7674', rust=rust, seed=seed + 13, dents=1.4, rusttint='#86461f'); edge_wear(c, .006, 1.3)
@painter
def lamina(c): PAINT['metal'](c, tint='#8f9896', rust=.34, seed=5, polish=.7, dents=1.2); d = np.abs((c.u * 4) % 1 - .5) * 2; c.mul(1 + .9 * sm(.82, 1, d)); c.over(rgb('#4a1410'), sm(.52, .66, c.noise(12, 4, 3)) * .6)
@painter
def cinta(c, col='#6a4a2c', lam=None): PAINT['leather'](c, col=col, seed=31, lam=lam); c.dark(sm(.012, .004, np.minimum(c.v, 1 - c.v) * c.h), .6)

# ------------------------------------------------------------------ medidas
SR, ER, WR = (-.37, .02, 1.55), (-.53, .07, 1.17), (-.47, -.26, 1.02); SL, EL, WL = (.37, .02, 1.55), (.53, .07, 1.17), (.47, -.26, 1.02); K = 1.45
GR, GL = V(-.47 + .043 * K, -.26 - .1 * K, 1.02), V(.47 - .043 * K, -.26 - .1 * K, 1.02)      # eixo do cabo em cada mão, em repouso (cabo na vertical)
CB = {'head', 'queixo', 'barba', 'orelha.R', 'orelha.L', 'olho.R', 'olho.L', 'palp.R', 'palp.L'}; enc = lambda p: CAB + (V(*p) - CAB) * ENC
def parts():
    P = []; H = 'head'; cima = (0, 0, 1); tras = (0, 1, 0)
    # rosto fundo no capuz
    P.append(loft('cara', [((0, -.12, 1.762), .112, .128), ((0, -.135, 1.80), .134, .152), ((0, -.135, 1.86), .140, .156), ((0, -.12, 1.92), .130, .142), ((0, -.10, 1.98), .09, .10), ((0, -.09, 2.0), 0, 0)], n=12, bone=H, paint='rosto', res=1.8, angle=62)); P.append(plate('ceu_b', [(-.10, -.11), (.10, -.11), (.10, .11), (-.10, .11)], 0, at=(0, -.12, 1.766), R=eul(90, 0, 0), bone=H, paint='black', res=.3, two=True))
    P.append(loft('mandib', [((0, -.09, 1.622), 0, 0), ((0, -.11, 1.63), .080, .092), ((0, -.135, 1.68), .118, .135), ((0, -.142, 1.738), .120, .138), ((0, -.135, 1.735), .098, .112), ((0, -.12, 1.70), .06, .07), ((0, -.12, 1.69), 0, 0)], n=12, bone='queixo', paint='mandib', res=1.1))
    P.append(loft('nariz', [((-.004, -.285, 1.888), .013, .014), ((.004, -.312, 1.862), .024, .024), ((.012, -.332, 1.828), .036, .032), ((.012, -.312, 1.806), .030, .022), ((.010, -.29, 1.80), 0, 0)], n=6, bone=H, paint='skin', col='#a45e4a', col2='#5a2a22', res=1.5))
    P.append(loft('sobr', adensa([((-.135, -.195, 1.906), .006, .010, (1, 0, 0)), ((-.075, -.278, 1.914), .024, .020, (1, 0, 0)), ((0, -.292, 1.896), .018, .016, (1, 0, 0)), ((.075, -.278, 1.914), .024, .020, (1, 0, 0)), ((.135, -.195, 1.906), .006, .010, (1, 0, 0))]), n=5, bone=H, paint='barba_p', front=(0, -1, 0), res=1.2))
    for s, k in (('R', -1), ('L', 1)): at, d = (k * .057, -.272, 1.870), (k * .18, -1, -.02); P.append(eye('olho' + s, at, d, .021, 'olho.' + s, ('#ffb43a', '#fff2b8'), n=7, flat_=.7)); P.append(lid('palp' + s, at, d, .024, 'palp.' + s, 'skin', tilt=k * -20, cut=.45, n=6, col='#7a4a3c'))
    for i, (a, h, w, dz) in enumerate(((-44, .036, .015, 0), (-26, .044, .017, 0), (-9, .030, .016, 0), (24, .040, .018, 0), (42, .030, .014, 0))): P.append(plate(f'dente_c{i}', [(-w, 0), (w, 0), (w * .75, -h), (-w * .5, -h * .85)], .014, at=(.122 * math.sin(rad(a)), -.125 - .138 * math.cos(rad(a)), 1.768), R=eul(0, 0, a) @ eul(6, 4 * math.sin(i * 3), 0), bone=H, paint='dente', res=1.3))
    for i, (a, h, w) in enumerate(((-36, .034, .015), (-14, .046, .017), (6, .026, .015), (34, .042, .017))): P.append(plate(f'dente_b{i}', [(-w, 0), (w, 0), (w * .4, h), (-w * .7, h * .8)], .014, at=(.112 * math.sin(rad(a)), -.135 - .122 * math.cos(rad(a)), 1.728), R=eul(0, 0, a) @ eul(-6, 5 * math.sin(i * 2), 0), bone='queixo', paint='dente', res=1.3))
    for k in (-1, 1): P.append(loft('bigode' + 'RL'[k > 0], [((k * .012, -.306, 1.790), .012, .016), ((k * .060, -.300, 1.782), .024, .024), ((k * .110, -.250, 1.735), .022, .024), ((k * .130, -.215, 1.655), .013, .014), ((k * .128, -.215, 1.60), 0, 0)], n=5, bone=H, paint='barba_p', seed=k, front=(0, -1, 0)))
    def rag(p): p[0] += .012 * math.sin(p[2] * 60 + p[1] * 40); p[1] += .010 * math.sin(p[2] * 47 + p[0] * 50); return p
    P.append(loft('barba', [((0, -.170, 1.715), .128, .105), ((0, -.205, 1.64), .150, .100), ((0, -.238, 1.53), .125, .078), ((0, -.262, 1.43), .078, .052), ((.012, -.272, 1.355), .036, .028), ((.02, -.275, 1.29), 0, 0)], n=9, bone=['queixo', 'queixo', {'queixo': .35, 'barba': .65}, 'barba', 'barba', 'barba'], paint='barba_p', seed=4, deform=rag, res=1.15))
    P.append(loft('anel_b', [((.004, -.264, 1.408), .066, .048), ((.004, -.266, 1.376), .056, .042)], n=7, bone='barba', paint='ferro_m', seed=2, res=1.2))
    # capuz: cabeça do javali
    P.append(loft('javali', [((0, .20, 1.72), .10, .10, (0, -1, .9)), ((0, .15, 1.84), .165, .13, (0, -1, .8)), ((0, .05, 1.98), .192, .135, (0, -1, .5)), ((0, -.07, 2.055), .196, .125, (0, -1, .1)), ((0, -.19, 2.072), .160, .105, (0, -1, 0)), ((0, -.31, 2.055), .112, .080, (0, -1, 0)), ((0, -.43, 2.030), .084, .066, (0, -1, 0)), ((0, -.50, 2.022), .096, .080, (0, -1, 0)), ((0, -.518, 2.020), .086, .070, (0, -1, 0)), ((0, -.516, 2.020), 0, 0, (0, -1, 0))], n=11, bone=[{H: .4, 'chest': .6}] + [H] * 9, paint='javali', front=cima, res=1.35, angle=60))
    for k in (-1, 1):
        P.append(loft('presa' + 'RL'[k > 0], [((k * .062, -.385, 1.985), .024, .024), ((k * .122, -.425, 1.985), .021, .021), ((k * .165, -.452, 2.045), .015, .015), ((k * .160, -.440, 2.125), 0, 0)], n=6, bone=H, paint='dente', col='#d0b880', front=(0, -1, 0), res=1.1))
        P.append(plate('orelha' + '.RL'[1 + (k > 0)], [(-.06, -.02), (.06, -.02), (.052, .08), (.018, .10 if k > 0 else .06), (-.004, .19), (-.05, .09)], .018, at=(k * .150, .01, 2.135), R=eul(-22, k * 34, k * -30), bone='orelha' + ('.L' if k > 0 else '.R'), paint='pelego', seed=22 + k, res=.9))
        for j, y in enumerate((-.21, -.29, -.36)): P.append(plate(f'dente_j{j}' + 'RL'[k > 0], [(-.014, 0), (.014, 0), (.0, -.05 - .012 * (j == 1))], .014, at=(k * (.128 - .022 * j), y, 1.992), R=eul(0, 0, k * -70), bone=H, paint='dente', res=.8))
        P.append(plate('aba' + 'RL'[k > 0], [(-.12, .10), (.10, .10), (.11, -.10), (.05, -.20), (.02, -.15), (-.05, -.30), (-.10, -.18), (-.14, -.22)], .022, at=(k * .178, -.02, 1.90), R=eul(0, 0, k * 90) @ eul(k * 0 + 8, 0, 0), bone={H: .65, 'chest': .35}, paint='pelego', seed=30 + k, res=.9, bend=lambda p: V(p[0], p[1] - .05 * max(0, -p[2] / .3) ** 1.3, p[2])))
    for i, (y, z, h, b) in enumerate(((-.16, 2.165, .09, H), (-.06, 2.175, .13, H), (.05, 2.10, .15, H), (.15, 1.95, .15, H), (.22, 1.80, .14, {H: .4, 'chest': .6}), (.30, 1.64, .15, 'chest'), (.37, 1.48, .14, 'chest'))):
        a = [8, -4, -28, -48, -58, -64, -76][i]; P.append(plate(f'cerda{i}', [(-.065, -.03), (.065, -.03), (.10, h * .55), (.07, h * .5), (.085, h), (.02, h * .62), (.0, h * 1.02), (-.04, h * .55), (-.07, h * .8)], .026, at=(.01 * math.sin(i * 2.3), y, z), R=eul(a, 0, 0) @ eul(0, 0, 90), bone=b, paint='pelego', seed=40 + i, res=.9, lv=.75))
    # tronco, barriga, cinto
    P.append(loft('gibao', [((0, .02, .92), .245, .195), ((0, -.015, 1.03), .300, .265), ((0, -.03, 1.16), .312, .285), ((0, .0, 1.31), .322, .250), ((0, .015, 1.46), .330, .215), ((0, .01, 1.57), .25, .17), ((0, -.02, 1.65), .13, .125)], n=13, bone=['hips', 'hips', {'hips': .5, 'chest': .5}, 'chest', 'chest', 'chest', {'chest': .7, H: .3}], paint='gibao', res=1.1))
    P.append(loft('cinto', [((0, -.005, .965), .302, .262), ((0, -.012, .975), .322, .285), ((0, -.018, 1.045), .330, .298), ((0, -.02, 1.055), .306, .272)], n=13, bone='hips', paint='cinta', col='#3a2216', res=1.)); P.append(plate('fivela', [(-.06, -.05), (.06, -.05), (.07, 0), (.06, .05), (-.06, .05), (-.07, 0)], .03, at=(0, -.318, 1.01), bone='hips', paint='metal', tint='#b08a44', rust=.35, res=1.2))
    bd = [(-.30, -.12, 1.02), (-.21, -.285, 1.14), (-.03, -.305, 1.26), (.15, -.232, 1.42), (.27, -.05, 1.585)]; P.append(loft('bandol', [(p, .040, .015) for p in bd], n=5, bone=['hips', {'hips': .5, 'chest': .5}, 'chest', 'chest', 'chest'], paint='cinta', col='#5a3a20', front=(-.2, -1, .1), res=1.1))
    for i, (p, r) in enumerate((((-.125, -.312, 1.20), 24), ((.06, -.285, 1.34), -14))): P.append(loft(f'presa_b{i}', [(V(*p) + V(-.012, 0, .02), .016, .016), (V(*p) + V(0, -.025, -.04), .015, .015), (V(*p) + V(.018, -.02, -.12), 0, 0)], n=5, bone='chest', paint='dente', col='#c8b078', front=(0, -1, 0)))
    P.append(weigh(loft('saiote', [((0, .02, .68), .300, .268), ((0, .015, .82), .288, .252), ((0, .01, .985), .262, .225)], n=12, paint='leather', col='#4e2c1c', lam=[0, .5, 1.], sm_=[i / 9 for i in range(9)], two=True, deform=lambda p: V(p[0], p[1], p[2] + (.05 * math.sin(math.atan2(p[0], p[1]) * 6.) if p[2] < .75 else 0)), res=.8), skirt(.96, .45, .8)))
    # armadilhas de urso penduradas no cinto
    for i, (a, r, b) in enumerate(((62, .15, 'trapa1'), (108, .14, 'trapa2'), (-98, .155, 'trapa3'))):
        o = V(math.sin(rad(a)) * .335, -math.cos(rad(a)) * .305, .95); R_ = eul(0, 0, a) @ eul(-6, 0, 0); n = 14; est = [(math.sin(j / (2 * n) * 2 * math.pi) * (r if j % 2 else r * .74), math.cos(j / (2 * n) * 2 * math.pi) * (r if j % 2 else r * .74) - r - .05) for j in range(2 * n)]
        P.append(plate(f'trapa{i}', est, .022, at=tuple(o + V(math.sin(rad(a)), -math.cos(rad(a)), 0) * .035), R=R_, bone=b, paint='ferro_m', seed=i, res=.85)); P.append(plate(f'trapa_m{i}', [(math.sin(j / 7 * 6.283) * r * .42, math.cos(j / 7 * 6.283) * r * .42 - r - .05) for j in range(7)], .05, at=tuple(o + V(math.sin(rad(a)), -math.cos(rad(a)), 0) * .035), R=R_, bone=b, paint='ferro_m', seed=i + 5, rust=.8, res=.8)); P.append(loft(f'elo{i}', [(o + V(0, 0, .03), .010, .014), (o + V(math.sin(rad(a)) * .035, -math.cos(rad(a)) * .035, -.07), .010, .014)], n=4, bone=b, paint='ferro_m', seed=i))
    # pele de javali: manto de cerdas nas costas
    def rasga(p): t = max(0, (.80 - p[2]) / .25); a = math.atan2(p[0], p[1]); p[2] += t * (.075 * math.sin(a * 7) + .05 * math.sin(a * 11 + 1)); k = 1 + .03 * math.sin(a * 9); return V(p[0] * k, p[1] * k, p[2])
    P.append(loft('manto', [((0, .11, .55), .37, .33), ((0, .10, .74), .41, .355), ((0, .08, .98), .43, .345), ((0, .06, 1.22), .455, .325), ((0, .04, 1.45), .462, .295), ((0, .03, 1.61), .35, .225), ((0, .03, 1.71), .16, .165)], n=13, arc=(-.285, .285), bone=['capa2', 'capa2', {'capa1': .5, 'capa2': .5}, {'capa1': .8, 'chest': .2}, {'chest': .8, 'capa1': .2}, 'chest', {'chest': .8, H: .2}], paint='pelego', seed=3, deform=rasga, two=True, res=.85))
    for s, S0, E0, W0, k in (('.R', SR, ER, WR, -1), ('.L', SL, EL, WL, 1)):
        S0, E0, W0 = V(*S0), V(*E0), V(*W0); A, F = 'arm' + s, 'fore' + s
        P.append(loft('ombro' + s, [((k * .545, .035, 1.27), .135, .155, (k * .35, 0, 1)), ((k * .515, .03, 1.38), .160, .185, (k * .4, 0, 1)), ((k * .45, .02, 1.50), .150, .185, (k * .5, 0, 1)), ((k * .36, .02, 1.61), .10, .135, (k * .5, 0, 1)), ((k * .28, .02, 1.66), 0, 0)], n=9, bone={A: .6, 'chest': .4}, paint='pelego', seed=50 + k, res=.9, deform=lambda p: V(p[0], p[1], p[2] + (.035 * math.sin(math.atan2(p[1], p[0]) * 5) if p[2] < 1.33 else 0)), two=False))
        P.append(loft('manga' + s, [(S0, .105, .115), (S0 * .5 + E0 * .5, .100, .105), (S0 * .22 + E0 * .78, .112, .116)], n=8, bone=A, paint='cloth', col='#5a5546', col2='#201c18', folds=3, amp=.02)); P.append(loft('cotov' + s, [(S0 * .3 + E0 * .7, .070, .074), (E0 + V(0, .012, 0), .072, .076), (E0 * .72 + W0 * .28, .076, .080)], n=8, bone=[A, {A: .5, F: .5}, F], paint='skin', col='#94604a', col2='#40251c', seed=9))
        P.append(loft('braçal' + s, [(E0 * .78 + W0 * .22, .070, .074), (E0 * .70 + W0 * .30, .092, .094), (E0 * .30 + W0 * .70, .078, .080), (E0 * .10 + W0 * .90, .070, .072), (E0 * .04 + W0 * .96, .054, .056)], n=8, bone=F, paint='leather', col='#4a2a1a', lam=[0, .3, .6, 1.], riv=([.2, .5, .8], [.15, .45, .75], .012))); P.append(loft('pulso' + s, [(E0 * .1 + W0 * .9, .046, .050), (W0, .046, .050)], n=7, bone=[F, {F: .5, 'hand' + s: .5}], paint='skin', col='#94604a'))
        P += grip('RL'[k > 0], tuple(GR if k < 0 else GL), (0, 0, 1), 'hand' + s, 'skin', K, col='#a06a52', col2='#4a2a20')[0]
    # pernas: calça de lã, canela enfaixada em pelo, bota
    for s, k in (('.R', -1), ('.L', 1)):
        T_, C, Q = 'thigh' + s, 'shin' + s, 'foot' + s
        P.append(loft('coxa' + s, [((k * .185, -.02, .50), .098, .104), ((k * .180, -.005, .68), .125, .132), ((k * .155, .015, .95), .135, .150)], n=8, bone=[{T_: .5, C: .5}, T_, T_], paint='cloth', col='#4a4436', col2='#1a1814', folds=4, amp=.02, fray=False)); P.append(loft('joelho' + s, [((k * .185, -.075, .47), .06, .05), ((k * .185, -.085, .54), .088, .070), ((k * .184, -.065, .62), .06, .05)], n=7, bone={C: .6, T_: .4}, paint='leather', col='#3a2218'))
        P.append(loft('canela' + s, [((k * .19, .045, .13), .080, .086), ((k * .19, .035, .24), .098, .104), ((k * .188, .015, .37), .112, .118), ((k * .186, -.01, .50), .092, .098)], n=8, bone=[{C: .7, Q: .3}, C, C, C], paint='pelego', seed=60 + k)); 
        for j, z in enumerate((.20, .31, .42)): P.append(loft(f'tira{j}{s}', [((k * .189, .035 - .06 * (z - .2), z - .016), .112, .118, (.18 * (-1) ** j, 0, 1)), ((k * .189, .035 - .06 * (z - .2), z + .016), .114, .120, (.18 * (-1) ** j, 0, 1))], n=8, bone=C, paint='cinta', res=.8))
        P.append(loft('bota' + s, [((k * .20, -.268, .045), 0, 0), ((k * .20, -.255, .05), .052, .040, (0, 1, 0)), ((k * .199, -.17, .062), .086, .062, (0, 1, 0)), ((k * .195, -.05, .080), .086, .082, (0, 1, 0)), ((k * .19, .08, .072), .078, .072, (0, 1, 0)), ((k * .19, .135, .06), 0, 0)], n=8, bone=Q, paint='leather', col='#33201a', seed=65, front=cima, lam=[0, .34, 1.])); P.append(loft('cano' + s, [((k * .19, .04, .07), .078, .088), ((k * .19, .045, .17), .088, .096)], n=8, bone=[Q, {Q: .5, C: .5}], paint='leather', col='#33201a', seed=66))
    # lança de cruzeta, de pé na mão direita
    g = GR; zz = lambda z, dx=0, dy=0: (g[0] + dx, g[1] + dy, z); L = 'lanca'
    P.append(loft('haste', [(zz(.03), .022, .022), (zz(.40, .004), .023, .023), (zz(1.02), .022, .022), (zz(1.6, -.005), .023, .023), (zz(2.30), .024, .024)], n=6, bone=L, paint='wood', col='#6a4526', res=.9)); P.append(loft('ponteira', [(zz(.0), 0, 0), (zz(.03), .028, .028), (zz(.12), .028, .028), (zz(.125), .02, .02)], n=6, bone=L, paint='ferro_m', seed=3, res=.8))
    P.append(loft('soquete', [(zz(2.12), .028, .028), (zz(2.16), .034, .034), (zz(2.36), .030, .030), (zz(2.42), .020, .020)], n=6, bone=L, paint='ferro_m', seed=4)); P.append(loft('lamina', [(zz(2.38), .022, .018), (zz(2.46), .086, .017), (zz(2.56), .078, .016), (zz(2.70), .044, .012), (zz(2.82), 0, 0)], n=4, bone=L, paint='lamina', front=(0, -1, 0), res=1.6, angle=20))
    P.append(loft('cruzeta', [(zz(2.30, -.175), 0, 0), (zz(2.265, -.165), .016, .018, (1, 0, .3)), (zz(2.235, -.10), .018, .020, (1, 0, 0)), (zz(2.235, 0), .021, .024, (1, 0, 0)), (zz(2.235, .10), .018, .020, (1, 0, 0)), (zz(2.265, .165), .016, .018, (1, 0, 0)), (zz(2.30, .175), 0, 0)], n=5, bone=L, paint='ferro_m', seed=5, front=(0, -1, 0)))
    for j, z in enumerate((.66, 1.28, 1.95)): P.append(loft(f'corda{j}', [(zz(z), .029, .029), (zz(z + .13), .029, .029)], n=6, bone=L, paint='cinta', col='#7a6844', lam=[i / 7 for i in range(8)]))
    P.append(plate('trapo', [(-.05, .0), (.05, .0), (.075, -.16), (.03, -.15), (.045, -.33), (-.01, -.22), (-.05, -.29), (-.065, -.12)], 0, at=zz(2.10, 0, -.03), bone='trapo', paint='cloth', col='#6a2018', col2='#240a0a', two=True, res=1.1))
    for p in acha(P, 'palp*'): p.ao = .5
    so, bg, ca = acha(P, 'sobr'), acha(P, 'bigodeR', 'bigodeL'), acha(P, 'cara')
    for s, k in (('.R', -1), ('.L', 1)):
        campo(so + ca, 'sob_d' + s, (k * .040, -.28, 1.908), (.038, .08, .05), (0, -.003, .026)); campo(so + ca, 'sob_f' + s, (k * .105, -.25, 1.910), (.042, .08, .05), (0, -.002, .026)); campo(so + ca, 'franze', (k * .035, -.28, 1.905), (.045, .08, .05), (-k * .010, -.008, -.018))
        campo(bg, 'sorri' + s, (k * .13, -.21, 1.62), (.05, .08, .075), (k * .030, -.020, .062)); campo(bg, 'nojo' + s, (k * .07, -.28, 1.77), (.06, .08, .06), (k * .004, -.010, .026)); campo(bg, 'triste' + s, (k * .13, -.21, 1.62), (.05, .08, .08), (-k * .020, -.004, -.03)); campo(bg, 'largo', (k * .13, -.21, 1.64), (.05, .08, .1), (k * .022, 0, .012))
    gira(so + bg + ca, np.eye(3) * ENC)
    for p in P:
        if set().union(*[set(b) for b in p.bones]) & CB and p.name not in ('gibao', 'manto'): p.v = np.array([enc(q) for q in p.v])
    return P

# ------------------------------------------------------------------ esqueleto
t3 = lambda p: tuple(float(x) for x in p)
bones = [('root', None, (0, 0, 0), (0, 0, .2)), ('hips', 'root', (0, .02, 1.0), (0, .02, 1.16)), ('chest', 'hips', (0, .04, 1.22), (0, .02, 1.60)), ('head', 'chest', (0, -.07, 1.68), (0, -.10, 1.98)), ('queixo', 'head', (0, -.05, 1.755), (0, -.24, 1.70)), ('barba', 'queixo', (0, -.225, 1.60), (0, -.27, 1.34)), *[o for s, k in (('.R', -1), ('.L', 1)) for o in ossos_olho(s, (k * .057, -.272, 1.870), (k * .18, -1, -.02))[:2]], ('orelha.R', 'head', (-.150, .01, 2.13), (-.24, .04, 2.30)), ('orelha.L', 'head', (.150, .01, 2.13), (.24, .04, 2.30)),
    ('arm.R', 'chest', SR, ER), ('fore.R', 'arm.R', ER, WR), ('hand.R', 'fore.R', WR, t3(GR)), ('lanca', 'hand.R', t3(GR), t3(GR + V(0, 0, .5))), ('trapo', 'lanca', t3(GR + V(0, -.03, 1.08)), t3(GR + V(0, -.03, .80))), ('arm.L', 'chest', SL, EL), ('fore.L', 'arm.L', EL, WL), ('hand.L', 'fore.L', WL, t3(GL)),
    ('capa1', 'chest', (0, .30, 1.44), (0, .38, 1.08)), ('capa2', 'capa1', (0, .38, 1.08), (0, .42, .66)), ('trapa1', 'hips', (.296, -.143, .98), (.33, -.16, .72)), ('trapa2', 'hips', (.319, .094, .98), (.35, .10, .74)), ('trapa3', 'hips', (-.332, .042, .98), (-.37, .05, .72))]
for s, k in (('.R', -1), ('.L', 1)): bones += [('thigh' + s, 'hips', (k * .155, .02, .96), (k * .185, -.02, .53)), ('shin' + s, 'thigh' + s, (k * .185, -.02, .53), (k * .19, .04, .11)), ('foot' + s, 'shin' + s, (k * .19, .04, .11), (k * .198, -.14, .02))]
bones = [(b, p, t3(enc(h)), t3(enc(t))) if b in CB else (b, p, h, t) for b, p, h, t in bones]; E = Esq(bones); PM = [('thigh.R', 'shin.R', 'foot.R', (-.198, -.21, 0), (0, -1, 0)), ('thigh.L', 'shin.L', 'foot.L', (.198, -.21, 0), (0, -1, 0))]; fr_, fl_ = 'foot.R', 'foot.L'

# ------------------------------------------------------------------ a lança manda, os braços obedecem
def _pole(S0, E0, W0): S0, E0, W0 = V(*S0), V(*E0), V(*W0); u = (W0 - S0) / np.linalg.norm(W0 - S0); return tuple((E0 - S0) - u * (E0 - S0).dot(u))
P0 = {'R': _pole(SR, ER, WR), 'L': _pole(SL, EL, WL)}; ALC = np.linalg.norm(V(*ER) - V(*SR)) + np.linalg.norm(V(*WR) - V(*ER))
def eixo(D): return eul(0, 0, D[0]) @ eul(90 - D[1], 0, 0) @ eul(0, 0, D[2])
def arma(f, peito=0., erro=None):
    """chaves extras na pose: P (x,y,z) da pegada direita, D (guinada, inclinação, giro) da lança, M (m,) distância da mão esquerda pelo cabo (negativa: atrás da direita), SL (0..1) solta a esquerda.
    peito=1: P e D acompanham o tronco (passadas, ócio)."""
    def h(t):
        pose, raiz = f(t); pose = dict(pose); p = V(*pose.pop('P')); D = pose.pop('D'); M = pose.pop('M', (.55, 0, 0))[0]; sl = min(1., max(0., pose.pop('SL', (0, 0, 0))[0])); solto = {b: rot3(pose.get(b, (0, 0, 0))) for b in ('arm.L', 'fore.L', 'hand.L')}
        for b in ('arm.R', 'fore.R', 'hand.R', 'arm.L', 'fore.L', 'hand.L'): pose.pop(b, None)
        H, Q = E.fk(pose, raiz); Qc = Q['chest']; QL = eixo(D)
        if peito: G = H['chest'] + Qc @ (p - E.b['chest'][1]); G = G * peito + (p + V(*raiz)) * (1 - peito); QL = meio(QL, Qc @ QL, peito)
        else: G = p + V(*raiz)
        a = QL @ V(0, 0, 1); fr = Qc @ V(0, -1, 0); Yc = eul(0, 0, math.degrees(math.atan2(fr[0], -fr[1])))
        def mao(lado, G):
            k = -1 if lado == 'R' else 1; S_ = H['arm.' + lado]; cot = S_ + Yc @ V(k * .16, .12, -.34); d = G - cot; d = d - a * d.dot(a); b = V(0, 0, -1.) + Yc @ V(0, -.35, 0); b = b - a * b.dot(a); d = d / (np.linalg.norm(d) + 1e-6) * min(1, np.linalg.norm(d) / .2) + b * .25; d /= np.linalg.norm(d) + 1e-9
            pm = np.cross(a, d) * (1 if lado == 'R' else -1); R = np.stack([pm, d, a], 1) @ np.stack([V(-k, 0, 0), V(0, -1, 0), V(0, 0, 1)], 1).T; g0, w0 = (GR, V(*WR)) if lado == 'R' else (GL, V(*WL)); return G + R @ (w0 - g0), R
        def braco(lado, W, R):
            k = -1 if lado == 'R' else 1; S_ = H['arm.' + lado]; al = min(1, max(0, (W[2] - S_[2] + .12) / .40)); pl = Yc @ (V(k * .55, .55, -.6) * (1 - al) + V(k * .95, -.35, -.25) * al); E.ik(pose, raiz, f'arm.{lado}', f'fore.{lado}', f'hand.{lado}', W, tuple(pl), R, polo0=P0[lado])
        W, R = mao('R', G); braco('R', W, R); H2, _ = E.fk(pose, raiz); dG = H2['hand.R'] - W; G = G + dG; pose['lanca'] = R.T @ QL
        if sl < .99:
            op = sorted([-.62 + .04 * i for i in range(47)], key=lambda m: abs(m - M)); op = [M] + [m for m in op if abs(m) > .13]; achou = None; melhor = (9, None)
            for m in op:
                WL_, RL = mao('L', G + a * m); dd = np.linalg.norm(WL_ - H['arm.L'])
                if dd <= ALC * .985: achou = (WL_, RL); break
                if dd < melhor[0]: melhor = (dd, (WL_, RL))
            braco('L', *(achou or melhor[1])); e2 = 0 if achou else melhor[0] - ALC
        else: e2 = 0
        if sl > .01:
            for b in solto: pose[b] = solto[b] if sl > .99 else meio(rot3(pose[b]), solto[b], sl)
        if erro is not None:
            for nome, v in (('dir', float(np.linalg.norm(dG))), ('esq', float(e2 * (1 - sl)))):
                q = erro.setdefault(nome, [0, 0]); q[:] = [round(v, 3), round(t, 2)] if v > q[0] else q
        return pose, raiz
    return h
def leva(f, peso, alvo, polo=(.7, .1, -.7)):
    """leva a mão esquerda até um ponto: alvo(t) = ('head' ou 'mundo', x, y, z); peso(t) 0..1. Vai por fora de fim()."""
    def h(t):
        pose, raiz = f(t); k = min(1., max(0., peso(t)))
        if k < .01: return pose, raiz
        H, Q = E.fk(pose, raiz); onde, *d = alvo(t); q = dict(pose); E.ik(q, raiz, 'arm.L', 'fore.L', 'hand.L', V(*d) if onde == 'mundo' else H['head'] + Q['head'] @ V(*d), tuple(Q['chest'] @ V(*polo)), polo0=P0['L']); q['hand.L'] = (0, 0, 0)
        for b in ('arm.L', 'fore.L', 'hand.L'): pose[b] = meio(rot3(pose[b]), rot3(q[b]), k)
        return pose, raiz
    return h
erros = {}
def fim(nome, f, pes=None, av=None, dur=None, atraso=.045, peito=0.): d = erros.setdefault(nome, {}); return pisa(E, arma(cabeca(E, f, atraso=atraso, dur=dur), peito, d), PM, pes or PES, av, erro=d)
def passo(nome, dur, vel, c, peito=1., **k): g = arma(cabeca(E, lambda u: c((u / dur) % 1), dur=dur, atraso=.05), peito, erros.setdefault(nome, {})); return anda(E, dur, vel, lambda f: g(f * dur), **k)
def ps(h=(0, 0, 0), c=(0, 0, 0), k=(0, 0, 0), q=0, P=None, D=None, M=None, **o):
    """h quadril, c peito, k cabeça (ângulo no mundo), q queixo"""
    d = {'hips': h, 'chest': c, 'head': k, 'queixo': (q, 0, 0), **o}
    if P is not None: d['P'] = P
    if D is not None: d['D'] = (*D, 0)[:3]
    if M is not None: d['M'] = (M, 0, 0)
    return d
resp = lambda T, k=1.: (lambda t: ({'hips': (-.6 * k * S(t / T), 0, 0), 'chest': (-2.0 * k * S(t / T), 0, 0), 'P': (0, 0, .010 * k * S(t / T, -.06))}, (0, 0, .007 * k * S(t / T))))
# pronto: de lado, joelhos dobrados, lança apontada
PR = ps((5, 0, -18), (9, 0, -14), (6, 0, -2), 4, (-.34, .06, 1.10), (9, 3), .60); RP = (0, .02, -.07); FL0, FR0 = (0, -.24, dict(giro=10)), (-.02, .20, dict(giro=-32)); PES = {fl_: [(0, *FL0)], fr_: [(0, *FR0)]}
def pe(*ks, av=0.):
    """começa e termina na base; av: quanto o corpo andou no fim"""
    return ks
def pes(L, R, av, dur): b = lambda q, t, a: (t, q[0], q[1] - a, q[2]); return {fl_: [b(FL0, 0, 0)] + L + [b(FL0, dur, av)], fr_: [b(FR0, 0, 0)] + R + [b(FR0, dur, av)]}
g_ = lambda t, x, y, giro=0, tip=0, **k: (t, x, y, dict(giro=giro, tip=tip, **k))

# ------------------------------------------------------------------ ócio: apoiado na lança fincada no chão
AP = dict(P=(-.50, -.34, 1.035), D=(4, 87)); BE = {'arm.L': (6, -10, 6), 'fore.L': (-52, 0, -58), 'hand.L': (0, 0, -20), 'SL': (1, 0, 0)}      # mão esquerda no cinto
O0 = ps((1, 4, 7), (5, -5, -5), (7, 0, 10), 2, **AP, **BE); O1 = ps((1, -4, -6), (6, 5, 3), (9, 2, -12), 3, **AP, **BE); OP = {fl_: [(0, .03, -.05, dict(giro=16))], fr_: [(0, -.03, .04, dict(giro=-18))]}
ocio = mais(chaves([(0, O0, (.035, 0, -.015)), (1.0, soma(O0, ps(k=(2, 0, 6))), (.04, .0, -.02)), (1.5, soma(O1, ps(k=(-6, 0, -16))), (-.02, 0, -.012)), (2.4, soma(O1, ps(k=(-3, 4, -24), c=(1, 0, -2))), (-.045, .01, -.025)), (3.0, soma(O1, ps((0, 0, 3), (-7, 0, 3), k=(-12, -6, 0), q=10)), (-.03, .01, -.005)), (3.5, soma(O0, ps(k=(4, 0, -6), q=2)), (.0, 0, -.02)), (4.2, O0, (.035, 0, -.015))], True), resp(2.1, 1.2))
# gesto 1: puxa o catarro, cospe de lado e limpa a barba no braçal
LIMPA = {'arm.L': (-82, 26, -30), 'fore.L': (-70, 0, -62), 'hand.L': (0, 0, 0), 'SL': (1, 0, 0)}
cospe = chaves([(0, O0, (.035, 0, -.015)), (.50, soma(O0, ps((0, 0, 3), (-14, 0, 8), (-22, 0, 14), 8)), (.03, .05, .0)), (.72, soma(O0, ps((0, 0, 4), (-17, 0, 10), (-28, 4, 18), 0)), (.03, .06, .0)), (.86, soma(O0, ps((2, 0, 6), (14, 0, 12), (12, 0, 36), 26)), (.05, -.05, -.03), 'acel'), (1.0, soma(O0, ps((2, 0, 6), (11, 0, 12), (14, 0, 34), 12)), (.05, -.04, -.03)), (1.35, soma(O0, ps((0, 0, 2), (6, 0, 2), (12, 0, -6), 2)), (.03, 0, -.02)), (1.55, soma(O0, ps((0, 0, 0), (6, 0, 0), (8, 0, -26), 6)), (.02, 0, -.02)), (1.78, soma(O0, ps((0, 0, 4), (5, 0, 2), (8, 0, 8), 0)), (.035, 0, -.02)), (2.15, soma(O0, ps((0, 0, 0), (2, 0, 0), (4, 0, 2), 4)), (.035, 0, -.02)), (2.6, O0, (.035, 0, -.015))])
c_p, c_x = curva([(0, 0), (.95, 0), (1.30, 1), (1.85, 1), (2.25, 0), (2.6, 0)]), curva([(0, -.16), (1.30, -.18), (1.78, .05), (2.6, .05)])
# gesto 2: agacha, toca o rastro no chão, cheira os dedos e olha para longe
TOCA = {'arm.L': (-28, 8, -8), 'fore.L': (-10, 0, -10), 'hand.L': (30, 0, 0), 'SL': (1, 0, 0)}; CHEIRA = {'arm.L': (-52, 0, -26), 'fore.L': (-104, 0, -34), 'hand.L': (-20, 0, 0), 'SL': (1, 0, 0)}
AG = dict(P=(-.46, -.46, 1.035 + .42), D=(4, 87))
rastro = chaves([(0, O0, (.035, 0, -.015)), (.30, soma(O0, ps((0, 0, 0), (8, 0, 4), (24, 0, 8), 2)), (.03, .02, -.04)), (.85, {**ps((22, 0, 10), (28, 0, 8), (44, 0, 14), 3, **AG), **TOCA}, (.02, .06, -.42)), (1.05, {**ps((23, 0, 12), (31, 0, 10), (46, 0, 16), 3, **AG), **TOCA, 'fore.L': (-16, 0, 14)}, (.02, .06, -.43)), (1.30, {**ps((22, 0, 9), (29, 0, 6), (45, 0, 10), 3, **AG), **TOCA, 'fore.L': (-8, 0, -16)}, (.02, .06, -.42)), (1.70, {**ps((14, 0, 6), (18, 0, 0), (16, 0, 2), 0, **AG), **CHEIRA}, (.02, .08, -.42)), (2.05, {**ps((13, 0, 6), (15, 0, 0), (12, 4, 4), 8, **AG), **CHEIRA}, (.02, .08, -.415)), (2.35, {**ps((12, 0, -2), (10, 0, -10), (-4, 0, -34), 0, **AG), **CHEIRA, 'arm.L': (-40, 0, -14)}, (.02, .08, -.41)), (2.75, {**ps((12, 0, -2), (10, 0, -12), (-5, 0, -40), 0, **AG), **BE}, (.02, .07, -.40)), (3.4, O0, (.035, 0, -.015))])
r_p, r_c, r_x = curva([(0, 0), (.45, 0), (.85, 1), (2.30, 1), (2.70, 0), (3.4, 0)]), curva([(0, 0), (1.32, 0), (1.72, 1), (3.4, 1)]), curva([(0, .20), (.85, .20), (1.02, .12), (1.18, .25), (1.32, .16), (3.4, .16)])
def r_a(t):
    """dedos no chão, depois no nariz"""
    k = r_c(t); pose, raiz = fim('rastro', rastro, RP_)(t); H, Q = E.fk(pose, raiz); n = H['head'] + Q['head'] @ V(.04, -.34, .02 + .015 * S(t * 2.5)); c = V(r_x(t), -.62, .20); m = c * (1 - k) + n * k + V(.06, -.10, 0) * math.sin(math.pi * k); return ('mundo', *m)
RP_ = {fl_: [(0, .03, -.05, dict(giro=16)), (.45, .03, -.05, dict(giro=16)), (.78, .05, -.26, dict(giro=14)), (2.9, .05, -.26, dict(giro=14)), (3.3, .03, -.05, dict(giro=16))], fr_: [(0, -.03, .04, dict(giro=-18)), (.55, -.03, .04, dict(giro=-18)), (.85, -.03, .10, dict(giro=-14, tip=44)), (2.8, -.03, .10, dict(giro=-14, tip=44)), (3.2, -.03, .04, dict(giro=-18))]}
# em luta, esperando: balança a lança, ponta que caça, peso num pé e no outro
tenso = mais(chaves([(0, soma(PR, ps((0, 2, 4), (0, -1, -2), D=(3, 2), P=(.02, .02, .02))), (.045, .0, -.08)), (.75, soma(PR, ps((1, 0, 0), (2, 0, 2), (2, 0, 0), 3, D=(-3, -4), P=(-.01, -.05, -.02))), (.0, -.02, -.12)), (1.35, soma(PR, ps((0, -2, -4), (0, 1, 3), D=(-6, 1), P=(-.02, .03, .01))), (-.045, .03, -.08)), (2.0, soma(PR, ps((1, 0, 0), (2, 0, 0), (2, 0, 2), 6, D=(2, 5), P=(0, .06, .04))), (.0, .03, -.11)), (2.6, soma(PR, ps((0, 2, 4), (0, -1, -2), D=(3, 2), P=(.02, .02, .02))), (.045, .0, -.08))], True), resp(1.3, .7))

# ------------------------------------------------------------------ passadas pesadas
def c_walk(f): y = S(f, .5); b = S(2 * f, .62); return ps((6 + 1.5 * b, 4.5 * S(f, .52), 8 * y), (7 - 1.5 * b, -4 * S(f, .52), -13 * y), (9 + 2 * b, 2 * S(f, .4), 2 * y), 4 + 2 * b, P=(-.35 + .02 * y, -.12 - .03 * y, 1.08 + .014 * S(2 * f, .5)), D=(26 + 3 * y, 27 + 3 * S(2 * f, .5)), M=.52), (.038 * S(f, .02), 0, -.035 + .026 * b)
def c_corre(f): y = S(f, .5); b = S(2 * f, .80); return ps((16 + 2 * b, 4 * S(f, .55), 11 * y), (13 - 2 * b, -3 * S(f, .55), -17 * y), (8 + 2 * b, 0, 2 * y), 12, P=(-.38 + .03 * y, -.02 - .07 * y, 1.02 + .02 * b), D=(14 + 4 * y, 10 + 5 * S(2 * f, .6)), M=.54), (.03 * S(f, .02), -.03, -.075 + .040 * b)
def c_lado(sg):
    def c(f): b = S(2 * f, .62); return soma(PR, ps((1 * b, sg * 2 * S(f, .1), 3 * S(f, .3)), (-1 * b, 0, -4 * S(f, .3)), (0, 0, 0), 2, D=(2 * S(f), 3 * S(2 * f, .5)), P=(0, .02 * S(f, .2), .012 * S(2 * f, .5)))), (.02 * S(f, .1) * sg, .02, -.075 + .022 * b)
    return c
def c_re(f): y = S(f, .5); b = S(2 * f, .62); return soma(PR, ps((2 + b, 2 * y, 5 * y), (3 - b, 0, -7 * y), (0, 0, 0), 2, D=(2 * y, 2 * b), P=(0, .03 * y, .01 * b))), (.02 * S(f), .02, -.08 + .02 * b)
GU = ps((8, 0, -8), (12, 0, -6), (12, 0, 0), 0, (-.40, -.34, 1.04), (86, 36), .84); RG = (0, .03, -.13)
def c_gua(f): y = S(f, .5); b = S(2 * f, .62); return soma(GU, ps((b, 2 * y, 4 * y), (-b, 0, -5 * y), (0, 0, 0), 0, D=(0, 2 * b), P=(0, 0, .012 * b))), (.022 * S(f), .03, -.13 + .016 * b)
PE_ = dict(pernas=(('thigh.R', 'shin.R', 'foot.R', 0.), ('thigh.L', 'shin.L', 'foot.L', .5)))
walk = passo('walk', 1.12, 1.25, c_walk, contato=.62, altura=.10, abre=.03, ponta=24); corre = passo('corre', .70, 3.5, c_corre, contato=.42, altura=.20, abre=.02, ponta=32); lado = passo('lado', .86, 1.05, c_lado(1), contato=.60, altura=.09, desvio=90, abre=.07, ponta=10); ladoE = passo('ladoE', .86, 1.05, c_lado(-1), contato=.60, altura=.09, desvio=-90, abre=.07, ponta=10)
re_ = passo('re', .95, 1.0, c_re, contato=.62, altura=.09, desvio=180, abre=.05, ponta=12); guarda_anda = passo('guarda_anda', .98, .95, c_gua, contato=.62, altura=.08, abre=.07, ponta=16)
guarda = fim('guarda', mais(chaves([(0, soma(GU, ps((0, 1.5, 2), k=(0, 0, 2))), (.025, .03, -.13)), (.9, soma(GU, ps((1, -1.5, -2), (1, 0, 0), k=(1, 0, -3), D=(-2, 2))), (-.025, .04, -.145)), (1.8, soma(GU, ps((0, 1.5, 2), k=(0, 0, 2))), (.025, .03, -.13))], True), resp(.9, .5)), dur=1.8)
# alerta: endireita, bate o conto da lança no chão duas vezes, urra e arma a guarda
ENT = lambda z: dict(P=(-.40, -.42, 1.035 + z), D=(6, 86), M=.36)
alerta = fim('alerta', chaves([(0, O0, (.035, 0, -.015)), (.16, soma(ps((-2, 0, 0), (-6, 0, 0), (-10, 0, 0), 0, **AP, **BE), {}), (0, .02, .0)), (.36, ps((-3, 0, -6), (-8, 0, -6), (-4, 0, 0), 4, **ENT(.26)), (0, .03, .01)), (.46, ps((6, 0, -2), (8, 0, -2), (4, 0, 0), 10, **ENT(-.005)), (0, 0, -.06), 'acel'), (.64, ps((-3, 0, -6), (-10, 0, -6), (-6, 0, 0), 4, **ENT(.30)), (0, .03, .01)), (.74, ps((8, 0, -2), (12, 0, -2), (4, 0, 0), 16, **ENT(-.005)), (0, -.01, -.08), 'acel'), (.92, ps((-2, 0, -6), (-20, 0, -8), (-34, 0, 0), 38, **ENT(.10)), (0, .07, -.02)), (1.06, ps((0, 0, -6), (-17, 0, -8), (-30, 9, 8), 42, **ENT(.09)), (0, .06, -.02)), (1.20, ps((2, 0, -8), (-10, 0, -8), (-22, -9, -8), 38, (-.40, -.30, 1.14), (10, 60), .45), (0, .02, -.04)), (1.55, PR, RP)]), {fl_: [(0, .03, -.05, dict(giro=16)), (1.0, .03, -.05, dict(giro=16)), (1.28, *FL0)], fr_: [(0, -.03, .04, dict(giro=-18)), (1.16, -.03, .04, dict(giro=-18)), (1.44, *FR0)]})

# ------------------------------------------------------------------ golpes
AV = {}
# estocada longa: recolhe a lança até a orelha do quadril, corpo torcido, e solta com o passo; a mão da frente deixa o cabo correr
AV['estocada'] = [[.58, .74, .80]]
estocada = fim('estocada', chaves([(0, PR, RP), (.26, ps((2, 0, -34), (3, 0, -30), (6, 0, 4), 6, (-.40, .22, 1.14), (12, 2), .80), (-.03, .11, -.09)), (.46, ps((1, 0, -40), (0, 0, -38), (8, 0, 4), 10, (-.43, .33, 1.18), (10, 0), .92), (-.05, .17, -.13)), (.58, ps((1, 0, -42), (-1, 0, -41), (8, 0, 3), 12, (-.43, .36, 1.19), (9, -1), .94), (-.05, .19, -.14)), (.73, ps((20, 0, 16), (16, 0, 24), (2, 0, -4), 26, (-.10, -.40, 1.36), (0, -2), .20), (.02, -.20, -.22), 'acel'), (.81, ps((22, 0, 20), (17, 0, 28), (4, 0, -5), 18, (-.08, -.46, 1.34), (-1, -3), .18), (.02, -.24, -.24), 'freia'), (1.00, ps((20, 0, 16), (18, 0, 22), (8, 0, -4), 8, (-.10, -.38, 1.26), (0, -7), .20), (.02, -.20, -.23)), (1.20, ps((10, 0, -4), (10, 0, 0), (8, 0, -2), 4, (-.26, -.08, 1.14), (6, 4), .42), (0, -.06, -.13)), (1.5, PR, RP)]),
    pes([g_(.56, 0, -.24, 10), g_(.74, .02, -1.34, 4), g_(1.12, .02, -1.34, 4), g_(1.36, 0, -1.04, 10)], [g_(.56, -.02, .20, -32), g_(.63, -.02, .20, -30, 38), g_(.76, -.02, -.22, -28, 44), g_(1.02, -.02, -.24, -28, 30), g_(1.24, -.02, -.60, -32)], .80, 1.5), AV['estocada'])
# segunda estocada: emenda curta, mais baixa, com pisão
AV['estocada2'] = [[.36, .48, .60]]
estocada2 = fim('estocada2', chaves([(0, ps((16, 0, 8), (14, 0, 14), (8, 0, -4), 8, (-.14, -.30, 1.24), (0, -5), .22), (.02, -.14, -.20)), (.20, ps((4, 0, -26), (2, 0, -20), (8, 0, 2), 14, (-.40, .18, 1.02), (8, 8), .70), (-.03, .10, -.16)), (.34, ps((4, 0, -30), (0, 0, -26), (8, 0, 2), 18, (-.41, .23, 1.00), (8, 10), .74), (-.03, .13, -.17)), (.47, ps((18, 0, 14), (12, 0, 20), (-2, 0, -4), 30, (-.10, -.44, 1.28), (0, 6), .20), (.02, -.20, -.24), 'acel'), (.55, ps((19, 0, 18), (13, 0, 24), (0, 0, -4), 20, (-.08, -.49, 1.28), (-1, 5), .18), (.02, -.23, -.25), 'freia'), (.78, ps((17, 0, 14), (15, 0, 18), (6, 0, -4), 8, (-.10, -.40, 1.18), (0, -4), .2), (.02, -.18, -.22)), (.98, ps((9, 0, -6), (10, 0, -2), (8, 0, -2), 4, (-.28, -.04, 1.12), (6, 4), .44), (0, -.04, -.13)), (1.3, PR, RP)]),
    {fl_: [g_(0, .02, -.48, 4), g_(.04, .02, -.48, 4), g_(.20, .02, -.28, 6), g_(.34, .02, -.28, 6, 10), g_(.46, .02, -1.12, 4, alto=.17), g_(.94, .02, -1.12, 4), g_(1.18, 0, -.84, 10)], fr_: [g_(0, -.02, .34, -28, 30), g_(.18, -.02, .12, -30), g_(.36, -.02, .12, -30, 20), g_(.54, -.02, -.10, -28, 38), g_(.80, -.02, -.10, -28, 28), g_(1.04, -.02, -.40, -32)]}, AV['estocada2'])
# varrida: enrola o corpo para trás, lança por cima do ombro, e ceifa da direita dele para a esquerda
AV['varrida'] = [[.62, .84, .45]]; FIMV = ps((10, 0, 32), (8, 6, 44), (8, 0, 14), 10, (.24, -.12, 1.18), (116, 6), -.34)
varrida = fim('varrida', chaves([(0, PR, RP), (.24, ps((4, 0, -34), (6, -4, -36), (8, 0, 2), 6, (-.44, .02, 1.20), (-60, 20), -.20), (-.06, .06, -.10)), (.46, ps((5, 0, -44), (4, -8, -52), (8, 0, 10), 10, (-.42, .24, 1.30), (-122, 18), -.34), (-.10, .10, -.15)), (.62, ps((5, 0, -46), (4, -9, -55), (9, 0, 9), 14, (-.41, .27, 1.31), (-130, 20), -.35), (-.11, .11, -.16)), (.74, ps((12, 0, -16), (12, 0, -14), (6, 0, 2), 26, (-.44, -.22, 1.08), (-58, 0), -.35), (-.02, .0, -.20), 'acel'), (.81, ps((14, 0, 8), (12, 4, 14), (6, 0, 0), 28, (-.12, -.46, 1.02), (14, -4), -.36), (.04, -.08, -.21), 'linear'), (.89, ps((12, 0, 28), (10, 6, 36), (6, 0, 4), 22, (.18, -.32, 1.06), (84, 0), -.35), (.08, -.10, -.19), 'linear'), (1.0, soma(FIMV, ps(D=(6, 2))), (.10, -.08, -.17), 'freia'), (1.16, FIMV, (.09, -.06, -.16)), (1.6, PR, RP)]),
    pes([g_(.58, 0, -.24, 10), g_(.78, .05, -.86, 24), g_(1.24, .05, -.86, 24), g_(1.50, 0, -.69, 10)], [g_(.22, -.04, .24, -46), g_(.70, -.04, .24, -46), g_(.84, -.04, .06, -10, 40), g_(1.12, -.04, .06, -10, 34), g_(1.38, -.02, -.25, -32)], .45, 1.6), AV['varrida'])
# volta da varrida: do lado esquerdo, de baixo para cima
AV['revez'] = [[.44, .62, .45]]
revez = fim('revez', chaves([(0, FIMV, (.09, -.06, -.16)), (.24, ps((9, 0, 38), (10, 8, 54), (8, 0, 4), 12, (.22, .02, 1.06), (134, -6), -.34), (.12, .02, -.20)), (.42, ps((9, 0, 40), (11, 9, 58), (8, 0, 2), 16, (.20, .06, 1.05), (140, -8), -.34), (.13, .03, -.21)), (.54, ps((8, 0, 14), (10, 2, 16), (4, 0, 0), 28, (.10, -.40, 1.04), (66, -2), -.34), (.04, -.06, -.17), 'acel'), (.61, ps((4, 0, -10), (4, -4, -14), (2, 0, 0), 28, (-.20, -.46, 1.18), (-8, 8), -.34), (-.03, -.08, -.12), 'linear'), (.69, ps((0, 0, -26), (-2, -7, -36), (2, 0, -2), 20, (-.44, -.18, 1.34), (-78, 20), -.33), (-.08, -.03, -.08), 'linear'), (.80, ps((0, 0, -32), (-4, -9, -46), (4, 0, 2), 10, (-.44, .06, 1.42), (-112, 30), -.32), (-.10, .02, -.07), 'freia'), (.98, ps((2, 0, -32), (0, -8, -42), (6, 0, 4), 6, (-.44, .06, 1.36), (-112, 28), -.32), (-.09, .02, -.09)), (1.4, PR, RP)]),
    {fl_: [g_(0, .05, -.41, 24), g_(.36, .05, -.41, 24), g_(.58, .0, -.70, 0), g_(1.06, .0, -.70, 0), g_(1.30, 0, -.69, 10)], fr_: [g_(0, -.04, .60, -10, 34), g_(.20, -.04, .22, -14, 10), g_(.44, -.04, .22, -14, 10), g_(.62, -.04, .04, -40), g_(.98, -.04, .04, -40), g_(1.24, -.02, -.25, -32)]}, AV['revez'])
# de cima: ergue a lança atrás da cabeça na ponta dos pés e racha o chão
AV['cima'] = [[.82, .97, .60]]
cima = fim('cima', chaves([(0, PR, RP), (.28, ps((4, 0, -12), (6, 0, -10), (4, 0, 0), 6, (-.34, -.14, 1.34), (4, 52), -.22), (0, .04, -.11)), (.58, ps((-8, 0, -6), (-17, 0, -6), (0, 0, 0), 16, (-.20, -.02, 1.96), (3, 112), -.34), (0, .09, .01)), (.82, ps((-10, 0, -6), (-21, 0, -7), (2, 0, 0), 24, (-.19, .03, 2.0), (3, 124), -.35), (0, .11, .015)), (.965, ps((26, 0, 6), (30, 0, 8), (14, 0, 0), 34, (-.12, -.44, 1.09), (0, -20), -.34), (0, -.16, -.27), 'acel'), (1.03, ps((25, 0, 6), (28, 0, 8), (10, 0, 0), 20, (-.12, -.43, 1.13), (0, -17), -.34), (0, -.16, -.25)), (1.10, ps((27, 0, 6), (32, 0, 8), (16, 0, 0), 12, (-.12, -.44, 1.09), (0, -20), -.34), (0, -.16, -.27)), (1.32, ps((26, 0, 4), (30, 0, 4), (12, 0, 0), 8, (-.12, -.42, 1.10), (0, -20), -.34), (0, -.14, -.26)), (1.46, ps((8, 0, -6), (6, 0, -8), (6, 0, 0), 14, (-.24, -.18, 1.22), (4, 10), -.10), (0, .03, -.14)), (1.85, PR, RP)]),
    pes([g_(.34, 0, -.24, 10), g_(.62, 0, -.24, 10, 14), g_(.82, 0, -.24, 10, 22), g_(.955, .05, -1.02, 8, alto=.16), g_(1.44, .05, -1.02, 8), g_(1.70, 0, -.84, 10)], [g_(.40, -.02, .20, -32), g_(.64, -.02, .20, -26, 24), g_(.84, -.02, .20, -24, 34), g_(1.0, -.02, .02, -24, 42), g_(1.36, -.02, .02, -24, 40), g_(1.60, -.02, -.40, -32)], .60, 1.85), AV['cima'], atraso=.02)
# investida: vira bicho. Abaixa a cabeça, raspa o chão duas vezes, bufa e corre de lança em riste; freia derrapando
AV['investida'] = [[.72, .82, .35], [.82, 1.50, 4.30], [1.50, 1.74, .55]]; AVT = 5.2; s_ = desl(AV['investida'])
def corrida():
    """pés da investida: passos de verdade no chão, no ritmo do avanço"""
    L, R = [b0(FL0), g_(.66, 0, -.24, 10), g_(.72, 0, -.24, 10, 40)], [b0(FR0), g_(.16, -.02, .20, -20), g_(.24, -.02, -.02, -10, z=.05), g_(.34, -.02, .34, -10, 26), g_(.42, -.02, -.02, -10, z=.05), g_(.54, -.02, .36, -10, 30), g_(.66, -.02, .22, -10, 30), g_(.74, -.02, .22, -10, 46)]; t = .84; i = 0; T = .165
    while t < 1.46: q = (R if i % 2 == 0 else L); x = -.04 if i % 2 == 0 else .04; y = -s_(t) - .40; q += [(t - .075, x, -.05, dict(m='l', z=.20, tip=50)), g_(t, x, y, 0, -8), g_(t + .07, x, y, 0, 6), g_(t + .115, x, y, 0, 42)]; t += T; i += 1
    q, p = (L, R) if i % 2 else (R, L); q += [g_(1.55, .06 if q is L else -.08, -5.06, 14 if q is L else -20, -14), g_(1.62, .06 if q is L else -.08, -5.28, 14 if q is L else -20, -4), g_(1.72, .06 if q is L else -.08, -5.42, 14 if q is L else -20), g_(1.98, .06 if q is L else -.08, -5.42, 14 if q is L else -20)]; p += [(1.44, 0, .22, dict(m='l', z=.10, tip=50)), (1.54, 0, -.05, dict(m='l', z=.18, tip=30)), g_(1.66, .06 if p is L else -.08, -4.86, 14 if p is L else -30, 20), g_(1.74, .06 if p is L else -.08, -4.86, 14 if p is L else -30), g_(1.96, *((0, -.24 - AVT, 10) if p is L else (-.02, .20 - AVT, -32)))]
    return {fl_: L + [g_(2.2, 0, -.24 - AVT, 10)], fr_: R + [g_(2.2, -.02, .20 - AVT, -32)]}
b0 = lambda q: (0, *q)
IV = ps((24, 0, -8), (24, 0, -8), (14, 0, 0), 16, (-.32, .06, 1.02), (5, -1), .56)
def galope(t):
    if not .74 < t < 1.50: return {}, (0, 0, 0)
    k = math.sin(math.pi * min(1, (t - .74) / .12) / 2) * min(1, (1.50 - t) / .08); f = (t - .84) / .33; return {'hips': (0, 4 * k * S(f), 10 * k * S(f)), 'chest': (0, -3 * k * S(f), -13 * k * S(f)), 'P': (0, .02 * k * S(f), .015 * k * S(2 * f)), 'D': (2 * k * S(f), 2 * k * S(2 * f, .3), 0)}, (.02 * k * S(f), 0, -.03 * k * S(2 * f, .5))
investida = fim('investida', mais(chaves([(0, PR, RP), (.20, ps((16, 0, -12), (16, 0, -10), (18, 0, 0), 4, (-.36, .16, 1.06), (8, 8), .60), (0, .07, -.14)), (.34, ps((22, 0, -16), (22, 0, -8), (24, 4, -4), 6, (-.35, .15, 1.02), (7, 4), .60), (.03, .11, -.19)), (.44, ps((20, 0, -10), (21, 0, -10), (18, -4, 4), 16, (-.35, .13, 1.03), (6, 2), .60), (.04, .08, -.17)), (.56, ps((25, 0, -16), (25, 0, -8), (26, 4, -4), 4, (-.35, .17, 1.01), (6, 1), .60), (.03, .13, -.22)), (.70, ps((26, 0, -14), (26, 0, -10), (22, 0, 0), 14, (-.35, .18, 1.00), (6, 0), .60), (.02, .14, -.23)), (.84, IV, (0, -.10, -.15), 'acel'), (1.40, soma(IV, ps(k=(0, 0, 0), q=14)), (0, -.12, -.15)), (1.54, ps((-8, 0, -10), (-4, 0, -6), (2, 0, 0), 22, (-.30, -.10, 1.10), (6, 6), .5), (0, .16, -.20)), (1.72, ps((14, 0, -6), (20, 0, 0), (14, 0, 6), 14, (-.28, -.12, 1.06), (6, -8), .44), (.03, -.04, -.20)), (1.92, ps((6, 0, -14), (8, 0, -12), (6, 0, 0), 12, (-.33, .02, 1.12), (8, 5), .56), (0, .02, -.10)), (2.2, PR, RP)]), galope), corrida(), AV['investida'])
# empurrão da guarda: recolhe a haste no peito e empurra com o peso todo
AV['empurrao'] = [[.38, .50, .50]]
empurrao = fim('empurrao', chaves([(0, GU, RG), (.20, ps((2, 0, -6), (-2, 0, -6), (4, 0, 0), 10, (-.41, -.14, 1.18), (87, 20), .82), (0, .12, -.15)), (.36, ps((0, 0, -6), (-6, 0, -6), (2, 0, 0), 16, (-.41, -.10, 1.22), (88, 12), .82), (0, .15, -.17)), (.49, ps((20, 0, 2), (18, 0, 0), (0, 0, 0), 32, (-.40, -.50, 1.36), (90, 6), .80), (0, -.22, -.19), 'acel'), (.57, ps((21, 0, 2), (18, 0, 0), (2, 0, 0), 24, (-.40, -.53, 1.36), (90, 6), .80), (0, -.25, -.20), 'freia'), (.78, ps((14, 0, -4), (14, 0, -4), (6, 0, 0), 8, (-.40, -.36, 1.20), (80, 16), .78), (0, -.10, -.16)), (1.15, PR, RP)]),
    pes([g_(.32, 0, -.24, 10), g_(.48, .03, -.96, 6, alto=.14), g_(.84, .03, -.96, 6), g_(1.06, 0, -.74, 10)], [g_(.36, -.02, .20, -32), g_(.46, -.02, .20, -30, 36), g_(.60, -.02, -.06, -28, 40), g_(.76, -.02, -.06, -28, 30), g_(.98, -.02, -.30, -32)], .50, 1.15), AV['empurrao'])

# ------------------------------------------------------------------ apanhar, abrir, morrer
dor = fim('dor', chaves([(0, PR, RP), (.08, ps((-8, -4, -4), (-16, -6, 6), (-20, -8, 14), 28, (-.36, .02, 1.16), (18, 14), .50), (.02, .10, -.06)), (.20, ps((2, -4, -6), (8, -6, 4), (18, -6, 10), 14, (-.36, .06, 1.08), (16, 8), .50), (.03, .15, -.13)), (.48, PR, RP)]), {fl_: [(0, *FL0), (.06, *FL0), (.20, .02, -.10, dict(giro=10)), (.30, .02, -.10, dict(giro=10)), (.48, *FL0)], fr_: [(0, *FR0), (.03, *FR0), (.15, -.02, .34, dict(giro=-34)), (.32, -.02, .34, dict(giro=-34)), (.48, *FR0)]}, atraso=0)
dor2 = fim('dor2', chaves([(0, PR, RP), (.08, ps((-6, 6, 4), (-10, 10, -22), (-14, 14, -26), 30, (-.36, .08, 1.14), (-6, 8), .50), (-.03, .08, -.07)), (.20, ps((4, 4, -4), (14, 6, -20), (20, 8, -18), 12, (-.36, .10, 1.06), (-2, -4), .50), (-.04, .13, -.14)), (.48, PR, RP)]), {fl_: [(0, *FL0), (.03, *FL0), (.16, -.02, -.08, dict(giro=4)), (.32, -.02, -.08, dict(giro=4)), (.48, *FL0)], fr_: [(0, *FR0), (.08, *FR0), (.22, -.06, .30, dict(giro=-40)), (.34, -.06, .30, dict(giro=-40)), (.48, *FR0)]}, atraso=0)
# joga uma armadilha do cinto, por baixo, com a mão esquerda
LA = dict(P=(-.40, -.10, 1.10), D=(-24, 40), M=.40); BL = lambda a, f=-16, z=0: {'arm.L': (a, 14, z), 'fore.L': (f, 0, -10), 'hand.L': (0, 0, 0), 'SL': (1, 0, 0)}
armadilha = fim('armadilha', chaves([(0, PR, RP), (.24, {**ps((4, 0, 6), (8, 6, 14), (18, 0, 8), 4, **LA), **BL(22, -30, 6)}, (.03, .03, -.10)), (.46, {**ps((6, 0, 14), (10, 8, 34), (10, 0, 2), 12, **LA), **BL(58, -14, 4)}, (.04, .09, -.16)), (.60, {**ps((12, 0, -8), (14, -4, -20), (0, 0, 0), 26, **LA), **BL(-52, -10, -8)}, (0, -.10, -.15), 'acel'), (.70, {**ps((9, 0, -14), (6, -6, -30), (-2, 0, 0), 20, **LA), **BL(-96, -22, -14)}, (0, -.12, -.12), 'freia'), (.92, {**ps((6, 0, -14), (8, -2, -22), (6, 0, 0), 6, **LA), **BL(-60, -34, -10), 'SL': (.6, 0, 0)}, (0, -.05, -.10)), (1.2, PR, RP)]), None)
MUL = lambda z, q=0: dict(P=(-.40, -.44, 1.035 + z), D=(4 + q, 84), M=.34)      # lança de muleta: o conto fica no chão enquanto o corpo desce
aberto = fim('aberto', chaves([(0, PR, RP), (.12, ps((-10, 6, 6), (-20, 6, 10), (-26, 10, 16), 34, (-.40, .0, 1.24), (24, 40), .44), (.05, .14, -.03)), (.34, ps((6, 4, 4), (10, 4, 6), (20, 8, 8), 20, **MUL(.16)), (.05, .10, -.16)), (.56, ps((20, 0, 6), (24, 0, 6), (40, 0, 4), 10, **MUL(.46)), (.03, .04, -.46), 'acel'), (.66, ps((16, 0, 6), (20, 0, 6), (30, 0, 4), 18, **MUL(.42)), (.03, .05, -.42)), (.95, ps((20, -2, 6), (27, -3, 4), (42, -6, -6), 22, **MUL(.455)), (.02, .05, -.455)), (1.25, ps((18, 2, 6), (23, 3, 4), (36, 6, 8), 14, **MUL(.44)), (.03, .05, -.44)), (1.48, ps((18, 0, 2), (14, 0, 0), (4, 0, 0), 26, **MUL(.40)), (.02, .02, -.40)), (1.70, ps((14, 0, -8), (12, 0, -8), (4, 0, 0), 12, (-.38, -.14, 1.16), (8, 36), .48), (0, .02, -.16)), (1.9, PR, RP)]),
    {fl_: [(0, *FL0), (.06, *FL0), (.22, .05, -.10, dict(giro=14)), (.32, .05, -.10, dict(giro=14)), (.50, .05, -.32, dict(giro=12)), (1.72, .05, -.32, dict(giro=12)), (1.88, *FL0)], fr_: [(0, *FR0), (.02, *FR0), (.18, -.03, .36, dict(giro=-20)), (.36, -.03, .36, dict(giro=-20)), (.54, -.03, .34, dict(giro=-10, tip=52)), (1.50, -.03, .34, dict(giro=-10, tip=52)), (1.70, *FR0)]}, atraso=.03)
JO = lambda y=0: dict(giro=0, tip=74)
morre = fim('morre', chaves([(0, PR, RP), (.12, ps((-10, 4, 4), (-22, 4, 8), (-30, 6, 14), 36, (-.40, -.02, 1.24), (20, 40), .44), (.02, .12, -.02)), (.42, ps((-2, 4, 2), (4, 4, 4), (8, 8, 10), 24, **MUL(.10)), (.03, .08, -.10)), (.72, ps((10, 0, 0), (18, 0, 0), (30, 6, 6), 16, **MUL(.40)), (.01, .02, -.40), 'acel'), (.80, ps((6, 0, 0), (12, 0, 0), (18, 2, 4), 22, **MUL(.47)), (.01, .03, -.475)), (1.12, ps((4, 2, 2), (0, 4, 4), (-14, 8, 8), 30, **MUL(.46)), (.02, .05, -.46)), (1.42, ps((8, 4, 2), (12, 6, 4), (26, 14, 6), 20, (-.42, -.44, 1.44), (0, 74), .34), (.02, .02, -.465)), (1.74, ps((52, 8, 4), (22, 4, 2), (10, 10, 34), 14, (-.46, -.62, .92), (-14, 20), .3, HL=(.6, 0, 0)), (.03, -.14, -.52), 'acel'), (1.92, ps((80, 4, 6), (6, 0, 2), (-34, 0, 62), 22, (-.52, -.92, .73), (-20, 1), .3, HL=(1, 0, 0)), (.04, -.30, -.675), 'acel'), (2.00, ps((76, 4, 6), (0, 0, 2), (-42, 0, 60), 28, (-.52, -.92, .75), (-20, 3), .3, HL=(1, 0, 0)), (.04, -.31, -.65)), (2.12, ps((81, 4, 6), (6, 0, 2), (-32, 0, 64), 18, (-.52, -.92, .74), (-20, 1), .3, HL=(1, 0, 0)), (.04, -.31, -.68)), (2.5, ps((82, 4, 6), (6, 0, 2), (-30, 0, 66), 10, (-.52, -.92, .74), (-20, 1), .3, HL=(1, 0, 0)), (.04, -.31, -.685))]),
    {fl_: [(0, *FL0), (.08, *FL0), (.26, .03, .0, dict(giro=8)), (.56, .03, .0, dict(giro=8, tip=20)), (.78, .04, .26, dict(giro=4, tip=78)), (1.60, .04, .26, dict(giro=4, tip=78)), (1.95, .06, .42, dict(giro=10, tip=92)), (2.5, .06, .42, dict(giro=10, tip=92))], fr_: [(0, *FR0), (.04, *FR0), (.22, -.03, .30, dict(giro=-14)), (.52, -.03, .30, dict(giro=-14, tip=30)), (.74, -.04, .30, dict(giro=-4, tip=78)), (1.60, -.04, .30, dict(giro=-4, tip=78)), (1.95, -.08, .44, dict(giro=-12, tip=92)), (2.5, -.08, .44, dict(giro=-12, tip=92))]}, atraso=.02)
anims = {'idle': (4.2, 1, fim('idle', ocio, OP, dur=4.2)), 'cospe': (2.6, 0, leva(fim('cospe', cospe, OP), c_p, lambda t: ('head', c_x(t), -.33, .10), (.9, -.2, -.35))), 'rastro': (3.4, 0, leva(fim('rastro', rastro, RP_), r_p, r_a)), 'tenso': (2.6, 1, fim('tenso', tenso, dur=2.6)), 'walk': walk, 'corre': corre, 'lado': lado, 'ladoE': ladoE, 're': re_, 'guarda': (1.8, 1, guarda), 'guarda_anda': guarda_anda, 'alerta': (1.55, 0, alerta), 'dor': (.48, 0, dor), 'dor2': (.48, 0, dor2), 'armadilha': (1.2, 0, armadilha), 'aberto': (1.9, 0, aberto), 'morre': (2.5, 0, morre),
    'estocada': (1.5, 0, estocada), 'estocada2': (1.3, 0, estocada2), 'varrida': (1.6, 0, varrida), 'revez': (1.4, 0, revez), 'cima': (1.85, 0, cima), 'investida': (2.2, 0, investida), 'empurrao': (1.15, 0, empurrao)}
if __name__ == '__main__':
    faz('monteiro', parts, bones, 512, anims, expo=.165); confere(E, parts, anims)
    for k, v in erros.items():
        r = {a: b for a, b in v.items() if b[0] > .03}
        if r: print('## não alcança em', k, r)
