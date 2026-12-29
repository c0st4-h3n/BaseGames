"""Besteiro: caçador encapuzado como falcão de caça. Não enxerga: mira de ouvido, com o pescoço comprido e a orelha virada para a presa.
Besta de osso (fêmur e costelas) com corda de tripa; a corda, as vergas e o virote têm ossos próprios."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from batedor import *; from batedor import _quadro3; from caretas import *

# ------------------------------------------------------------------ pintura
@painter
def couro(c, col='#6e2018', seed=0, gasto=.6, folds=0): PAINT['leather'](c, col=col, seed=seed, folds=folds); c.over(np.minimum(1, rgb(col) * 1.9 + .06), sm(.56, .74, c.noise(15, 4, seed + 3)) * gasto * .75); c.dark(sm(.52, .72, c.noise(7, 4, seed + 11)), .6); c.dark(sm(.62, .78, c.streak(18, 1.6, 3, seed + 7)), .5)
@painter
def capuz(c):
    PAINT['couro'](c, col='#8a2016', seed=5); x, y, z = c.x, c.y, c.z; f = y < -.10
    l = np.abs(x) - .004; c.dark(sm(.010, 0, l) * (z > 1.84), .7); pt = (np.sin((z * 1.2 - y) * 230) > .2) * sm(.018, .012, np.abs(x)) * (z > 1.85); c.over(rgb('#e8d29a'), pt * .9)
    b = np.abs(c.v - .075); c.over(rgb('#c89a44'), sm(.050, .028, b) * .85); c.dark(sm(.02, 0, np.abs(c.v - .15)), .7)
    for k in (-1, 1): r = np.hypot((x - k * .072) * 1.0, z - 1.878); c.dark(sm(.074, .046, r) * f, .7)
    for k in (-1, 1): r = np.hypot(x * k - .072, z - 1.945); a = np.abs(r - .030); c.over(rgb('#e0b858'), sm(.007, .002, a) * (x * k < .072) * f * .9)
@painter
def calota(c): PAINT['couro'](c, col='#8a3a18', seed=9); r = c.v; c.dark(sm(.16, .0, r), .75); w = np.abs(((c.u * 9) % 1) - .5); c.over(rgb('#ecd9a4'), sm(.30, .14, w) * sm(.09, .05, np.abs(r - .30)) * .9); d = np.minimum(np.abs(((c.u * 2) % 1) - .5), 1); c.dark(sm(.05, .02, d) * (r > .35), .8)
@painter
def rosto(c):
    PAINT['skin'](c, col='#d8b494', col2='#5e3830', seed=3, wr=1.5); x, y, z = c.x, c.y, c.z; f = y < -.17
    c.over(rgb('#8a2a24'), sm(.55, .72, c.noise(16, 3, 21)) * .5); m = np.abs(z - 1.727 - .9 * x * x - .003 * np.sin(x * 210)); c.dark(sm(.022, 0, m) * (np.abs(x) < .062) * f, .55); c.over(V(.02, .006, .006), sm(.0055, .002, m) * (np.abs(x) < .056) * f)
    rach = sm(.0030, .0012, np.abs(((x * 85) % 1) - .5) / 85) * sm(.020, .010, m) * (np.abs(x) < .05) * f; c.dark(rach, .8)
    for k in (-1, 1): d = np.abs(x - k * .050 - .010 * np.sin(z * 55 + k)) - .007 * c.noise(26); c.over(rgb('#5a0e0c'), sm(.012, 0, d) * sm(1.70, 1.80, z) * f * .85)
    c.dark(sm(1.80, 1.835, z), .75); c.dark(sm(.07, .03, np.abs(np.abs(x) - .078)) * (z < 1.79) * (z > 1.71) * f, .35)
@painter
def goela(c): PAINT['skin'](c, col='#cda284', col2='#54302a', seed=13, wr=1.4); c.mul(.62 + .6 * sm(-.2, .8, np.cos(c.u * 2 * math.pi * 5))); c.dark(sm(1.66, 1.72, c.z), .55); c.dark(sm(1.53, 1.48, c.z), .6); c.over(rgb('#7a2420'), sm(.016, .008, np.abs(c.z - 1.545 - .01 * np.sin(c.x * 60))) * .5)
@painter
def pena(c, col='#e6d2a4', col2='#4a2c18', n=5., seed=0): e = np.abs(c.u - .5) * 2; k = np.sin((c.v * n + e * .55 + .3 * c.noise(9, 2, seed)) * 2 * math.pi); c.col(rgb(col2), rgb(col), sm(-.25, .25, k)); c.mul(.65 + .6 * c.streak(70, 6, 2, seed)); c.over(rgb('#f4e6c0'), sm(.10, .03, e) * .8); c.dark(sm(.78, 1., e), .6); c.dark(sm(.55, .75, c.noise(14, 3, seed)), .45)
@painter
def femur(c, col='#e2d3a8', seed=0): PAINT['bone'](c, col=col, seed=seed); c.over(rgb('#5a1a12'), sm(.60, .76, c.noise(10, 4, seed + 31)) * .8); t = np.abs(((c.v * 6 + .2 * c.noise(9)) % 1) - .5); c.dark(sm(.05, .015, t) * (c.noise(6, 2, 7) > .5), .55); c.C = c.C * 1.08
@painter
def tripa(c): c.col(rgb('#8a3a2a'), rgb('#e8b48a'), np.sin(c.s * 240 + c.t * 130) * .5 + .5); c.mul(.6 + .7 * c.noise(30))
@painter
def guizo(c): PAINT['metal'](c, tint='#d8a038', rust=.25, dents=.5); c.over(V(.02, .01, .01), sm(.05, .03, np.abs(c.v - .5)) * (np.abs(((c.u * 2) % 1) - .5) < .3))

# ------------------------------------------------------------------ medidas
SH = {s: V(k * .215, .012, 1.425) for s, k in (('R', -1), ('L', 1))}
gB = V(-.215, -.235, 1.115); aB = nrm((.30, -.952, -.02)); uB = nrm(V(0, 0, 1) - aB * aB[2]); lB = np.cross(aB, uB)      # besta em repouso: gatilho, direção do tiro, lado de cima, lado direito dele
b_ = lambda a, u=0., l=0.: gB + aB * a + uB * u + lB * l                          # ponto da besta: à frente, acima, de lado
ESC_M = 1.24
def pega(side, pole, d, pm): d = nrm(d); pm = V(*pm); pm = nrm(pm - d * pm.dot(d)); w = pole - d * .1 * ESC_M - pm * .043 * ESC_M; return d, pm, w
PEGA = {'R': pega('R', gB - uB * .008, (.80, .22, -.50), (.50, .10, .85)), 'L': pega('L', b_(.235, -.012), (-.84, -.26, -.44), (-.45, -.05, .88))}
WR2 = {s: PEGA[s][2] for s in 'RL'}
def cotovelo(s, l1=.315, l2=.365):
    k = -1 if s == 'R' else 1; a, w = SH[s], WR2[s]; u = w - a; D = np.linalg.norm(u); u = u / D; x = (l1 * l1 - l2 * l2 + D * D) / (2 * D); h = math.sqrt(max(1e-4, l1 * l1 - x * x)); p = V(k * .75, .45, -.7); p = nrm(p - u * p.dot(u)); return a + u * x + p * h
EL2 = {s: cotovelo(s) for s in 'RL'}
MEIO, ENG_, PIV = .205, .045, 1.8          # corda solta, corda engatada, distância do pivô
ANG = math.degrees((MEIO - ENG_) / PIV)    # giro do osso 'corda' que leva a corda até a noz
def parts():
    P = []; H = 'head'
    # ---- cabeça
    P.append(loft('rosto', adensa([((0, -.232, 1.652), 0, 0, (0, 0, 1)), ((0, -.222, 1.664), .026, .024, (0, 0, 1)), ((0, -.190, 1.700), .054, .062, (0, 0, 1)), ((0, -.172, 1.745), .070, .086, (0, 0, 1)), ((0, -.155, 1.800), .084, .106, (0, 0, 1)), ((0, -.150, 1.860), .092, .112, (0, 0, 1)), ((0, -.145, 1.90), .085, .10, (0, 0, 1))], 1, 5), n=16, bone=H, paint='rosto', res=1.7, angle=62))
    P.append(tubo('nariz', [((0, -.225, 1.880), .020, .016), ((0, -.268, 1.846), .021, .024), ((0, -.322, 1.808), .022, .026), ((0, -.352, 1.770), .017, .017), ((0, -.350, 1.742), 0, 0)], n=7, ini=(0, 0, 1), bone=H, paint='skin', col='#d8a084', col2='#7a3a30', seed=6, res=1.5))
    for k in (-1, 1): P.append(tubo(f'narina{k}', [((k * .010, -.300, 1.782), .010, .010), ((k * .024, -.306, 1.776), .013, .015), ((k * .030, -.300, 1.774), 0, 0)], n=5, bone=H, paint='skin', col='#c08a70', col2='#5a2a24'))
    ax = (0, .42, 1); P.append(loft('capuz', [((0, -.142, 1.780), .099, .128, ax), ((0, -.147, 1.796), .112, .142, ax), ((0, -.150, 1.840), .114, .141, (0, .3, 1)), ((0, -.150, 1.893), .112, .136, (0, .15, 1)), ((0, -.143, 1.950), .094, .112, (0, 0, 1)), ((0, -.132, 1.992), .060, .070, (0, 0, 1)), ((0, -.126, 2.010), .026, .030, (0, 0, 1))], n=12, bone=H, paint='capuz', res=1.7, angle=60))
    for k in (-1, 1): d = nrm((k * .72, -1, .12)); P.append(lathe(f'calota{k}', [(0, .046), (.030, .038), (.050, .014), (.056, -.022)], at=(k * .066, -.246, 1.878), R=zto(d), n=9, bone=H, paint='calota', res=1.4))
    P.append(lathe('no_c', [(0, .040), (.022, .034), (.030, .018), (.022, .002), (.030, -.012)], at=(0, -.126, 2.006), n=6, bone=H, paint='couro', col='#c08a34'))
    fp = lambda w, l: [(-w * .3, 0), (w * .3, 0), (w * .8, l * .25), (w, l * .6), (w * .5, l * .9), (0, l), (-w * .7, l * .85), (-w, l * .5), (-w * .7, l * .2)]
    for j, (x, a, l) in enumerate(((0, 40, .25), (-.012, 62, .20), (.014, 22, .19))): R_ = eul(-a, 0, (j - 1) * 20) @ np.stack([V(0, 1, 0), V(-1, 0, 0), V(0, 0, 1)], 1); P.append(plate(f'penacho{j}', fp(.034, l), 0, at=(x, -.126, 2.03), R=R_, bone='penacho', paint='pena', two=True, col='#f0dcae' if j else '#c8301c', n=3 + j, seed=j))
    for s, k in (('R', -1), ('L', 1)):                         # orelhas enormes saindo pelos rasgos do capuz
        fr = nrm((k * .45, -.85, 0)); sd = nrm((k * .90, .42, .0)); up = nrm((k * .10, .10, .98)); R_ = np.stack([sd, np.cross(up, sd), up], 1)
        P.append(plate('orelha.' + s, [(-.012, -.055), (.018, -.074), (.044, -.060), (.052, -.018), (.080, .022), (.092, .064), (.078, .098), (.044, .106), (.008, .082), (-.012, .034)], .013, at=(k * .098, -.128, 1.848), R=R_, bone='orelha.' + s, paint='skin', col='#dc9a80', col2='#7a2a24', seed=22, res=1.5)); P.append(plate('ouvido.' + s, [(.004, -.040), (.030, -.046), (.038, -.006), (.066, .034), (.070, .070), (.042, .086), (.014, .062), (.004, .016)], 0, at=tuple(V(k * .098, -.128, 1.848) + fr * .0085), R=R_, bone='orelha.' + s, paint='skin', col='#5a1a16', col2='#120404', two=True))
        P.append(grid('tira.' + s, [[(k * .045 - .013, -.012, 1.835), (k * .045 + .013, -.012, 1.835)], [(k * .055 - .013, .022, 1.73), (k * .055 + .013, .022, 1.73)], [(k * .065 - .012, .040, 1.61), (k * .065 + .012, .040, 1.61)], [(k * .070 - .004, .045, 1.50 - .03 * k), (k * .070 + .010, .045, 1.52 - .03 * k)]], bone='tira.' + s, paint='couro', col='#b8862e', two=True))
    # ---- pescoço comprido com goela saltada e argola de poleiro
    def pomo(p): p += V(0, -.018, 0) * math.exp(-((p[2] - 1.615) ** 2 / .0007 + p[0] ** 2 / .0006)) * (p[1] < -.05); return p
    P.append(tubo('pescoco', [((0, .005, 1.425), .070, .068), ((0, -.012, 1.495), .053, .054), ((0, -.034, 1.560), .046, .048), ((0, -.060, 1.625), .044, .047), ((0, -.092, 1.690), .046, .052), ((0, -.130, 1.760), .056, .062)], n=10, bone=['chest', {'chest': .55, 'pesc1': .45}, 'pesc1', {'pesc1': .4, 'pesc2': .6}, {'pesc2': .7, H: .3}, H], paint='goela', deform=pomo, res=1.5))
    P.append(tubo('argola', [((0, -.014, 1.500), .056, .057, (0, -.35, 1)), ((0, -.018, 1.510), .067, .068, (0, -.35, 1)), ((0, -.022, 1.526), .067, .068, (0, -.35, 1)), ((0, -.026, 1.536), .056, .057, (0, -.35, 1))], n=8, bone={'chest': .4, 'pesc1': .6}, paint='metal', tint='#8a7a60', rust=.6))
    # ---- tronco estreito, gola de penas
    P.append(loft('tronco', [((0, .012, .885), .152, .118), ((0, .008, .985), .138, .110), ((0, .006, 1.070), .122, .098), ((0, .012, 1.180), .150, .116), ((0, .024, 1.300), .190, .136), ((0, .020, 1.395), .190, .118), ((0, .006, 1.455), .110, .085), ((0, 0, 1.480), .06, .06)], n=10, bone=['hips', 'hips', {'hips': .5, 'chest': .5}, 'chest', 'chest', 'chest', 'chest', 'chest'], paint='couro', col='#22383c', seed=2, folds=3, res=1.2, lv=.85))
    for j in range(5): z = 1.10 + .060 * j; y = -.098 - .022 * min(1, max(0, (z - 1.07) / .2)) - .002; P.append(plate(f'cordao{j}', [(-.040, -.006), (.040, .012), (.040, .022), (-.040, .004)], .008, at=(0, y - .012 * (j > 1), z), bone='chest' if j else {'chest': .7, 'hips': .3}, paint='tripa'))
    for fila, (n, rx, ry, z, l, w, ab) in enumerate(((13, .205, .150, 1.432, .215, .052, .95), (10, .125, .105, 1.478, .150, .042, .75))):
        for j in range(n):
            t = 2 * math.pi * (j + .5 * fila) / n; o = V(math.sin(t), -math.cos(t), 0); sd = V(math.cos(t), math.sin(t), 0); L_ = l * (1 + .16 * math.sin(j * 2.7 + fila)); q = nrm(o * ab + V(0, 0, -1) * (1.0 - .35 * abs(o[0]))); up = -q; sd = nrm(sd + V(0, 0, .10 * math.sin(j * 1.9))); sd = nrm(sd - up * up.dot(sd)); lat = abs(o[0]); b = {'chest': 1.} if fila or lat < .55 else {'chest': .55, 'arm.' + ('L' if o[0] > 0 else 'R'): .45}
            P.append(plate(f'gola{fila}_{j}', [(-w * .5, 0), (w * .5, 0), (w, -L_ * .45), (w * .75, -L_ * .82), (0, -L_), (-w * .75, -L_ * .82), (-w, -L_ * .45)], 0, at=(o[0] * rx * .86, .012 + o[1] * ry * .86, z), R=np.stack([sd, np.cross(up, sd), up], 1), bone=b, paint='pena', two=True, seed=j + 9 * fila, n=2.6 if fila == 0 else 2., col='#e0c690' if (j + fila) % 3 else '#b98a4c', col2='#3a2014'))
    # ---- saia de couro rasgada, abas, cinto
    P.append(weigh(loft('saia', [((0, .012, .600), .215, .185), ((0, .012, .76), .188, .158), ((0, .012, .925), .155, .122)], n=13, paint='couro', col='#1e3234', seed=16, folds=4, two=True, lv=.8, deform=zigue(.60, .10, 5, 1.), res=1.05), skirt(.95, .35, .9)))
    for n, x, y, w, z1, sd, cor in (('abaF', .02, -.128, .070, .34, 3, '#8a2016'), ('abaT', -.02, .150, .095, .30, 4, '#6a1c14')): f = -1 if y < 0 else 1; P.append(grid(n, [[(x - w, y, .925), (x + w, y, .925)], [(x - w * 1.05, y + .035 * f, .74), (x + w * 1.05, y + .035 * f, .74)], [(x - w * .95, y + .055 * f, .54), (x + w * 1.1, y + .055 * f, .55)], [(x - w * .7, y + .06 * f, z1 + .07), (x + w * .3, y + .06 * f, z1)]], bone=n, paint='couro', col=cor, seed=sd, two=True, res=1.1))
    P.append(loft('cinto', [((0, .010, .905), .160, .126), ((0, .010, .920), .170, .136), ((0, .010, .958), .166, .132), ((0, .010, .970), .152, .118)], n=12, bone='hips', paint='couro', col='#c08a34', seed=31)); P.append(plate('fivela', [(-.03, -.035), (.03, -.035), (.036, 0), (.03, .035), (-.03, .035), (-.036, 0)], .014, at=(.03, -.132, .938), bone='hips', paint='metal', tint='#d2a040', rust=.3))
    # ---- aljava no quadril esquerdo, caça pendurada no direito
    qa = nrm((.10, -.42, .90)); qo = V(.205, .085, .80); P.append(loft('aljava', [(qo, 0, 0), (qo + qa * .01, .040, .034), (qo + qa * .17, .052, .044), (qo + qa * .29, .060, .050), (qo + qa * .30, .050, .040), (qo + qa * .25, .02, .02)], n=8, bone='aljava', paint='couro', col='#7a4a24', seed=41, res=1.1))
    for j, (x, y, l) in enumerate(((-.022, .0, .40), (.016, .018, .43), (.022, -.016, .385), (-.004, -.022, .42))):
        q = qo + V(x, y, 0); P.append(loft(f'seta{j}', [(q + qa * .24, .007, .007), (q + qa * l, .007, .007)], n=4, bone='aljava', paint='wood', col='#b08a50')); sd = nrm(np.cross(qa, V(math.cos(j * 1.3), math.sin(j * 1.3), 0)))
        P.append(plate(f'pluma{j}', [(-.022, -.075), (.022, -.075), (.024, -.01), (.0, .012), (-.024, -.01)], 0, at=tuple(q + qa * l), R=np.stack([sd, np.cross(qa, sd), qa], 1), bone='aljava', paint='pena', two=True, n=2, seed=j, col='#e8d8b0' if j % 2 else '#c8301c'))
    av = V(-.178, -.015, .70); P.append(loft('caca', [(av + V(0, 0, .20), .006, .006), (av + V(0, 0, .13), .010, .010), (av + V(0, 0, .10), .030, .028), (av + V(-.01, 0, .02), .044, .038), (av + V(-.008, 0, -.05), .026, .022), (av + V(-.004, -.01, -.085), .020, .022), (av + V(0, -.018, -.115), 0, 0)], n=5, bone='caca', paint='pena', seed=7, col='#8a6a48', col2='#2a1a12'))
    for k in (-1, 1): P.append(plate(f'asa{k}', [(-.012, .09), (.022, .08), (.040, 0), (.030, -.10), (.006, -.17), (-.012, -.09), (-.020, 0)], 0, at=tuple(av + V(-.02, k * .036, 0)), R=eul(0, -8, 90 + k * 25), bone='caca', paint='pena', two=True, seed=60 + k, col='#b89a6a', col2='#33200f'))
    # ---- braços: manga à direita, luva grossa de falcoeiro à esquerda
    for s, k in (('R', -1), ('L', 1)):
        d, pm, w = PEGA[s]; lv = s == 'L'; P += hand(s, w, d, pm, 'hand.' + s, 'couro' if lv else 'skin', ESC_M * (1.10 if lv else 1.), curl=(74, 92), long=1.22, **({'col': '#a86a2c'} if lv else {'col': '#d8a88a', 'col2': '#5a302a'}))
        a, e = SH[s], EL2[s]; P.append(loft('manga.' + s, [(a + V(-k * .05, 0, .015), .066, .072), (a * .8 + e * .2, .068, .072), (a * .4 + e * .6, .058, .062), (e, .054, .056), (e * .72 + w * .28, .056, .056)], n=8, bone=['arm.' + s, 'arm.' + s, 'arm.' + s, {'arm.' + s: .5, 'fore.' + s: .5}, 'fore.' + s], paint='trapo', col='#8a6a3a', col2='#241608', seed=30 + k, folds=5, lama=.35, two=not lv, res=1.05)); u = nrm(w - e)
        if lv: P.append(loft('luva', [(e + u * .015, .092, .088), (e + u * .05, .080, .078), (e + u * .16, .058, .056), (w - u * .04, .046, .046), (w + u * .012, .050, .048)], n=9, bone='fore.L', paint='couro', col='#a86a2c', seed=33, two=True, res=1.25)); P.append(loft('debrum', [(e + u * .006, .088, .084), (e + u * .010, .100, .096), (e + u * .030, .096, .092), (e + u * .036, .084, .080)], n=9, bone='fore.L', paint='couro', col='#8a2016', seed=34))
        else: P.append(loft('braco.R', [(e + u * .05, .040, .042), (e + u * .14, .044, .046), (w - u * .06, .031, .033), (w, .035, .035)], n=8, bone='fore.R', paint='skin', col='#d8a88a', col2='#5a302a', seed=5)); P.append(loft('bracal', [(w - u * .20, .049, .050), (w - u * .19, .056, .057), (w - u * .07, .046, .047), (w - u * .06, .038, .039)], n=8, bone='fore.R', paint='couro', col='#8a2016', seed=35))
    # ---- besta: fêmur, costelas, corda de tripa, crânio de corvo no lugar da mira
    B = 'hand.R'
    P.append(tubo('coronha', [(b_(-.345, -.030), 0, 0), (b_(-.335, -.028), .040, .034), (b_(-.295, -.022), .046, .038), (b_(-.245, -.014), .028, .026), (b_(-.10, -.004), .023, .024), (b_(.08), .023, .025), (b_(.22), .024, .026), (b_(.33, .002), .034, .030), (b_(.375, .002), .038, .032), (b_(.395, .002), 0, 0)], n=7, ini=tuple(uB), bone=B, paint='femur', res=1.35))
    P.append(tubo('condilo', [(b_(-.330, -.050, -.026), 0, 0), (b_(-.322, -.050, -.022), .026, .030), (b_(-.295, -.044, -.014), .026, .026), (b_(-.265, -.034, -.006), 0, 0)], n=7, ini=tuple(uB), bone=B, paint='femur', seed=3))
    P.append(plate('trilho', [(-.011, 0), (.011, 0), (.010, .30), (-.010, .30)], .014, at=tuple(b_(.045, .026)), R=np.stack([lB, -uB, aB], 1), bone=B, paint='couro', col='#3a1a10')); P.append(loft('noz', [(b_(.030, .030, -.016), .020, .020), (b_(.030, .030, .016), .020, .020)], n=7, bone=B, paint='femur', seed=5)); P.append(tubo('gatilho', [(b_(-.005, -.022), .007, .007), (b_(-.02, -.070), .007, .007), (b_(-.075, -.105), .006, .006), (b_(-.115, -.108), 0, 0)], n=5, bone=B, paint='metal', tint='#7a6a58'))
    for s, k in (('R', 1), ('L', -1)):                          # vergas: costelas curvas (lB aponta para a direita dele)
        v = 'verga.' + s; tp = [b_(.345, .006, k * .012), b_(.392, .012, k * .13), b_(.392, .022, k * .27), b_(.338, .032, k * .40), b_(.250, .038, k * .495), b_(.200, .046, k * .53)]; P.append(tubo(v, [(tp[0], .024, .032), (tp[1], .021, .031), (tp[2], .018, .028), (tp[3], .015, .023), (tp[4], .011, .015), (tp[5], 0, 0)], n=6, ini=tuple(uB), bone=v, paint='femur', seed=11 + k, res=1.3))
        P.append(tubo('amarra.' + s, [(tp[3] * .3 + tp[4] * .7, .010, .012), (tp[3] * .22 + tp[4] * .78, .017, .020), (tp[4] * .95 + tp[5] * .05, .015, .017), (tp[4] * .8 + tp[5] * .2, .007, .009)], n=5, ini=tuple(uB), bone=v, paint='tripa'))
        c0, c1 = tp[4], b_(MEIO, .036, k * .010); m = c0 * .5 + c1 * .5; P.append(tubo('fio.' + s, [(c0, .0055, .0055), (m, .0055, .0055), (c1, .0075, .0075)], n=4, ini=tuple(uB), bone=[v, {v: .5, 'corda': .5}, 'corda'], paint='tripa', res=1.3))
    for j, (z, w_) in enumerate(((.315, 1.), (.345, 1.12))): P.append(tubo(f'atado{j}', [(b_(z - .018, .004), .030 * w_, .030 * w_), (b_(z - .008, .004), .040 * w_, .038 * w_), (b_(z + .008, .004), .040 * w_, .038 * w_), (b_(z + .018, .004), .030 * w_, .030 * w_)], n=6, ini=tuple(uB), bone=B, paint='tripa'))
    P.append(tubo('cranio', [(b_(.352, .070), 0, 0), (b_(.357, .070), .028, .025), (b_(.390, .076), .041, .037), (b_(.426, .070), .034, .030), (b_(.452, .060), .017, .015), (b_(.505, .046), .010, .009), (b_(.560, .020), 0, 0)], n=8, ini=tuple(uB), bone=B, paint='femur', seed=15, res=1.4))
    for k in (-1, 1): P.append(plate(f'orbita{k}', [(math.cos(a) * .015, math.sin(a) * .014) for a in np.linspace(0, 2 * math.pi, 7)[:-1]], 0, at=tuple(b_(.414, .080, k * .0355)), R=np.stack([aB, -lB * k, uB], 1), bone=B, paint='black', two=True))
    P.append(tubo('estribo', [(b_(a, -.012, l), .0075, .0075) for a, l in [(.375, .032), (.425, .054), (.468, .046), (.484, 0), (.468, -.046), (.425, -.054), (.375, -.032)]], n=5, ini=tuple(uB), bone=B, paint='metal', tint='#8a7a68', rust=.7))
    for nome, osso, at, ax_, up in (('virote', 'virote', b_(.050, .044), aB, uB), ('virote2', 'virote2', *VIR2)):                # virote na besta e o que a mão tira da aljava
        q = lambda a, u=0., l=0.: at + ax_ * a + up * u + np.cross(ax_, up) * l; P.append(tubo(nome, [(q(0), .008, .008), (q(.36), .008, .008)], n=4, ini=tuple(up), bone=osso, paint='wood', col='#a07a44')); P.append(tubo(nome + '_p', [(q(.345), .008, .008), (q(.358), .021, .010), (q(.385), .017, .009), (q(.430), 0, 0)], n=4, ini=tuple(up), bone=osso, paint='brasa', glow=.8, res=1.4))
        for j, a in enumerate((90, 215)): e = up * math.sin(rad(a)) + np.cross(ax_, up) * math.cos(rad(a)); P.append(plate(f'{nome}_a{j}', [(0, .01), (.022, .0), (.024, .055), (0, .095)], 0, at=tuple(at), R=np.stack([e, np.cross(ax_, e), ax_], 1), bone=osso, paint='pena', two=True, n=2, col='#c8301c' if j == 0 else '#e8d8b0'))
    # ---- pernas de garça: calça justa, botas compridas e bicudas, guizos de falcão nos tornozelos
    for s, k in (('R', -1), ('L', 1)):
        x = k * .098; b, c, p_ = 'thigh.' + s, 'shin.' + s, 'foot.' + s
        P.append(loft('coxa.' + s, [((x * 1.03, -.022, .470), .050, .056), ((x * 1.02, -.016, .56), .056, .062), ((x, 0, .74), .068, .078), ((x * .96, .01, .90), .080, .092)], n=8, bone=[{b: .5, c: .5}, b, b, b], paint='trapo', col='#8a6a3a' if k < 0 else '#5a5640', col2='#1c1208', seed=50 + k, folds=3, lama=.4, rem=[(.45, .4, .08, .09, 9 * k, '#7a2a1c')]))
        P.append(loft('bota.' + s, [((x * 1.07, .020, .070), .042, .050), ((x * 1.07, .022, .17), .040, .046), ((x * 1.06, .030, .31), .053, .062), ((x * 1.05, .004, .43), .058, .064), ((x * 1.04, -.022, .515), .074, .076), ((x * 1.04, -.020, .500), .056, .060)], n=8, bone=[{p_: .5, c: .5}, c, c, {c: .9, b: .1}, {c: .8, b: .2}, {c: .8, b: .2}], paint='couro', col='#5a3018', seed=8 + k, folds=3, res=1.1))
        for j in range(1): z = .30; r = .062; P.append(loft(f'correia{j}.' + s, [((x * 1.065, .022 + .008 * j, z), r * .92, r * 1.02), ((x * 1.065, .022 + .008 * j, z + .010), r * 1.08, r * 1.2), ((x * 1.065, .022 + .008 * j, z + .024), r * .95, r * 1.05)], n=8, bone=c, paint='couro', col='#c08a34'))
        P.append(loft('pe.' + s, [((x * 1.07, .108, .044), 0, 0), ((x * 1.07, .094, .046), .036, .040, (0, 1, 0)), ((x * 1.07, .020, .056), .046, .055, (0, 1, 0)), ((x * 1.10, -.080, .044), .049, .042, (0, 1, 0)), ((x * 1.13, -.160, .030), .040, .028, (0, 1, 0)), ((x * 1.14, -.225, .034), .020, .017, (0, 1, 0)), ((x * 1.14, -.262, .058), 0, 0)], n=8, bone=p_, paint='couro', col='#4a2614', seed=70 + k, front=(0, 0, 1)))
        for j, a in enumerate((30, 200)): t = rad(a + 40 * k); g = V(x * 1.07 + .058 * math.sin(t), .022 - .062 * math.cos(t), .135); P.append(lathe(f'guizo{j}.' + s, [(0, .021), (.021, .004), (.018, -.010), (0, -.021)], at=tuple(g), n=6, bone=c, paint='guizo'))
    # caretas: a boca costurada suga e sopra; as calotas do falcoeiro fazem de sobrancelha
    ro = acha(P, 'rosto'); campo(ro, 'sopro', (0, -.27, 1.722), (.050, .07, .032), (0, -.030, 0)); campo(ro, 'lab_i', (0, -.255, 1.690), (.05, .06, .025), (0, -.004, -.012))
    for s, k in (('.R', -1), ('.L', 1)): campo(ro, 'sopro', (k * .058, -.205, 1.735), (.030, .06, .034), (k * .016, -.008, 0)); campo(ro, 'largo', (k * .045, -.24, 1.725), (.03, .06, .03), (k * .014, .006, .003)); campo(ro, 'sorri' + s, (k * .05, -.23, 1.735), (.03, .06, .03), (k * .006, -.004, .018)); c = acha(P, f'calota{k}'); campo(c, 'sob_f' + s, (0, 0, 1.878), 9, lambda v, k=k: (0, -.004, .016 + (v[0] * k - .066) * .25)); campo(c, 'franze', (0, 0, 1.878), 9, lambda v, k=k: (-k * .006, -.010, -.010 + (v[0] * k - .066) * .35))
    return P
VIR2 = (WR2['L'] + PEGA['L'][0] * .125 - aB * .06, nrm((-.10, -.25, .96)), nrm((0, 1, .26)))   # virote seguro pelos dedos da mão esquerda
def ossos():
    v = lambda a: tuple(float(x) for x in a)
    b = [('root', None, (0, 0, 0), (0, 0, .2)), ('hips', 'root', (0, .010, .940), (0, .010, 1.05)), ('chest', 'hips', (0, .010, 1.080), (0, .015, 1.30)), ('pesc1', 'chest', (0, -.010, 1.475), (0, -.045, 1.600)), ('pesc2', 'pesc1', (0, -.045, 1.600), (0, -.095, 1.735)), ('head', 'pesc2', (0, -.095, 1.735), (0, -.13, 1.98))]
    for s in 'RL': b += [('arm.' + s, 'chest', v(SH[s]), v(EL2[s])), ('fore.' + s, 'arm.' + s, v(EL2[s]), v(WR2[s])), ('hand.' + s, 'fore.' + s, v(WR2[s]), v(WR2[s] + PEGA[s][0] * .1))]
    for s, k in (('R', -1), ('L', 1)): x = k * .098; b += [('thigh.' + s, 'hips', (x, .008, .905), (x * 1.04, -.022, .495)), ('shin.' + s, 'thigh.' + s, (x * 1.04, -.022, .495), (x * 1.07, .020, .085)), ('foot.' + s, 'shin.' + s, (x * 1.07, .020, .085), (x * 1.12, -.215, .020))]
    b += [('penacho', 'head', (0, -.126, 2.02), (0, -.02, 2.16)), ('abaF', 'hips', (.02, -.128, .925), (.02, -.185, .45)), ('abaT', 'hips', (-.02, .150, .925), (-.02, .205, .45)), ('aljava', 'hips', (.19, .05, .93), (.19, .05, .75)), ('caca', 'hips', (-.178, -.015, .90), (-.178, -.015, .65))]
    for s, k in (('R', -1), ('L', 1)): b += [('orelha.' + s, 'head', (k * .098, -.128, 1.83), (k * .15, -.09, 1.96)), ('tira.' + s, 'head', (k * .045, -.012, 1.835), (k * .07, .045, 1.52)), ('verga.' + s, 'hand.R', v(b_(.350, .006, -k * .012)), v(b_(.33, .02, -k * .30)))]
    return b + [('corda', 'hand.R', v(b_(MEIO, .036 - PIV)), v(b_(MEIO, .036 - PIV + .2))), ('virote', 'hand.R', v(b_(.05, .044)), v(b_(.40, .044))), ('virote2', 'hand.L', v(VIR2[0]), v(VIR2[0] + VIR2[1] * .3))]
bones = ossos(); E = Esq(bones); EIXO, CIMA = {'R': aB, 'L': VIR2[1]}, {'R': uB, 'L': VIR2[2]}

# ------------------------------------------------------------------ ajudas de pose
F0 = _quadro3(aB, uB)
def besta(g, a, u=(0, 0, 1)):
    """põe a besta: g = onde fica o gatilho, a = direção do tiro, u = lado de cima"""
    F = _quadro3(a, u) @ F0.T; return dict(mR=tuple(V(*g) + F @ (WR2['R'] - gB)), dR=tuple(nrm(a)), uR=tuple(F @ uB))
def na_besta(g, a, u, x, cima=0., lado=0.):
    """alvo do pulso esquerdo para os dedos tocarem o ponto (x à frente do gatilho, cima, lado) da besta"""
    F = _quadro3(a, u) @ F0.T; return tuple(V(*g) + F @ (b_(x, cima, lado) - gB) + V(.04, .07, .06))
def tensa(k): return {'corda': tuple(lB * ANG * k), 'verga.R': tuple(-uB * 9 * k), 'verga.L': tuple(uB * 9 * k)}
C_ = lambda f, p=0.: S(f, .25 + p)
LIVRE = dict(mL=tuple(WR2['L']), dL=tuple(VIR2[1]), uL=tuple(VIR2[2]), cL=(.7, .35, -.6))
B = {'hips': (4, 0, -10), 'chest': (7, 0, -10), 'pesc1': (8, 0, 4), 'pesc2': (4, 0, 4), 'cab': (3, 0, 0), 'cR': (-.8, .4, -.4), 'esp': (0, 0, 0), **LIVRE, **besta((-.20, -.27, 1.17), (.10, -.99, .02))}; RB = (0, .02, -.055)
def K(base=B, /, **q): r = dict(base); r.update(q.pop('b', {})); r.update({k.replace('_', '.') if k.startswith(('thigh', 'shin', 'foot', 'orelha')) else k: v for k, v in q.items()}); return r
W = lambda base=B, /, **q: K(base, esp=(1, 1, 0), **q)
PB = {'R': (-.02, .15), 'L': (.02, -.13)}; GB = {'R': -30, 'L': 4}
def pes(R=(), L=()):
    def um(s, l): return [(0, PB[s], GB[s])] + [(k[0], (PB[s][0] + k[1][0], PB[s][1] + k[1][1]), GB[s] + (k[2] if len(k) > 2 else 0), *(k[3:5] if len(k) > 3 else ())) for k in l]
    return {'foot.R': um('R', R), 'foot.L': um('L', L)}
OFF = WR2['L'] - b_(.235, -.012); CABO = (tuple(b_(.10, -.012) + OFF), tuple(b_(.285, -.012) + OFF))
def monta(f, solta=None, corda=None):
    """braço direito por alvo, esquerda na besta (solta(t) = 1 larga), corda(t) = 1 armada"""
    g = segura(E, maos(E, f, EIXO, CIMA), 'hand.R', 'L', tuple(WR2['L']), (.75, .15, -.65), solta, CABO); c = corda or (lambda t: 1.)
    def h(t): p, r = g(t); return {**p, **tensa(c(t))}, r
    return h
def golpe(ks, R=(), L=(), av=(), atraso=None, polo=(0, -1, 0), solto=None, tremor=None, solta=None, corda=None, orelha=None):
    f = chaves(ks); f = arrasta(f, {'cab': .03, 'pesc1': .015, 'pesc2': .03, **(atraso or {})})
    if tremor: f = treme(f, *tremor)
    if orelha: f = mais(f, lambda t: (orelhas(orelha(t)), (0, 0, 0)))
    return monta(pisa(E, f, pes(R, L), av, polo=polo, solto=solto), solta, corda)
def orelhas(k): return {'orelha.R': (10 * k, -6 * k, 34 * k), 'orelha.L': (10 * k, 6 * k, -34 * k)}      # viradas para a frente (1) ou coladas para trás (-1)
def anda_(dur, vel, corpo, **kw): d, l, f, m = anda(E, dur, vel, corpo, **kw); return (d, 1, monta(f), m)
PENA_ = lambda k: {'penacho': (k, 0, 0)}

# ------------------------------------------------------------------ parado: garça que escuta. A cabeça muda de lugar num tranco e congela
BAIXA = K(hips=(1, 0, 6), chest=(4, 0, 4), pesc1=(9, 0, 0), pesc2=(8, 0, 0), cab=(6, 0, 0), b=besta((-.17, -.27, 1.08), (.52, -.62, -.58), (.25, -.45, .85)))
PI_ = {'foot.R': [(0, (-.01, .05), -20)], 'foot.L': [(0, (.01, -.03), 14)]}
def _idle():
    T = 4.; p = [(0, (6, 0, 0), 0), (.62, (6, 0, 0), 0), (.72, (4, 20, 26), .9), (1.45, (5, 21, 27), .9), (1.54, (2, -10, 44), .3), (2.10, (2, -11, 45), .4), (2.22, (8, -24, -34), 1.), (3.05, (8, -25, -35), 1.), (3.14, (12, 12, -10), .2), (3.5, (11, 11, -9), .2), (3.62, (6, 0, 0), 0), (4., (6, 0, 0), 0)]
    k = chaves([(t, K(BAIXA, cab=c, pesc1=(9 - c[0] * .4, c[1] * .25, c[2] * .12), pesc2=(8 + c[0] * .3, c[1] * .3, c[2] * .15), chest=(4, 0, 4 + c[2] * .07), b={**orelhas(o), 'penacho': (-8 * o, 0, 0)})) for t, c, o in p], True)
    def resp(t): b = S(t / 2.); return {'chest': (1.8 * b, 0, 0), 'mR': (0, 0, .008 * b), 'hips': (0, 1.2 * S(t / T), 0)}, (.014 * S(t / T, .1), 0, -.022 + .006 * b)
    return monta(pisa(E, mais(k, resp), PI_))
def _escuta():        # ergue um pé feito garça, estica o pescoço para o lado e fica pendurado no som
    a = K(BAIXA, chest=(2, -4, 10), hips=(0, -3, 6)); o = K(a, chest=(-3, 9, 16), hips=(-2, 5, 8), pesc1=(-4, 24, 6), pesc2=(-4, 26, 8), cab=(-6, 42, 34), b={**orelhas(1.1), 'penacho': (-20, 0, 0)})
    ks = [(0, BAIXA, (0, 0, -.022)), (.42, a, (.055, 0, -.035)), (.80, o, (.085, 0, .012)), (1.42, K(o, cab=(-7, 45, 36)), (.088, 0, .014)), (1.50, K(o, cab=(4, 30, -28), b={**orelhas(.2)}), (.086, 0, .010)), (1.95, K(o, cab=(5, 32, -30), pesc1=(0, 20, 0), pesc2=(0, 22, 0), b={**orelhas(1.)}), (.084, 0, .008)), (2.12, K(BAIXA, cab=(12, -8, 0), chest=(10, 0, 4), pesc1=(20, 0, 0), b={**orelhas(-.6), 'penacho': (22, 0, 0)}), (.03, 0, -.075), 'seco'), (2.35, K(BAIXA, cab=(3, 6, 0), pesc1=(4, 0, 0)), (.01, 0, -.030)), (2.8, BAIXA, (0, 0, -.022))]
    f = arrasta(chaves(ks), {'cab': .02}); return monta(pisa(E, f, {'foot.R': [(0, (-.01, .05), -20), (.40, (-.01, .05), -20), (.85, (.02, -.06), -6, .30, 34), (1.95, (.02, -.06), -6, .30, 30), (2.13, (-.01, .05), -20, 0, 0)], 'foot.L': [(0, (.01, -.03), 14)]}))
def _pronto():        # balança a cabeça de lado, como coruja medindo a distância
    T = 1.7
    def f(t):
        w = S(t / T); b = S(t / T * 2); q = math.tanh(2.6 * S(t / T, .06)); return K(hips=(4 + b, 0, -10 + 2 * w), chest=(7 + 1.6 * S(t / T * 2, .1), 2 * w, -10 - 3 * w), pesc1=(8, 9 * q, 4), pesc2=(4, 7 * q, 4), cab=(3 - 2 * S(t / T * 2, -.05), -7 * q, 5 * w), b={**besta((-.20 + .008 * w, -.27, 1.17 + .010 * S(t / T * 2, -.12)), (.10 + .05 * w, -.99, .02 + .03 * b)), **orelhas(.5 + .4 * S(t / T * 2, .2)), 'penacho': (4 * b, 0, 0)}), (.018 * w, .02, -.060 + .010 * b)
    return monta(pisa(E, f, pes()))

# ---- andar: passo alto de garça; a cabeça fica e depois é jogada à frente, como pombo
def pombo(f, k=1.): x = (2 * f + .10) % 1; y = x / .72 if x < .72 else 1 - sm(.72, 1., x); return k * (1 - 2 * y)     # 1 = cabeça à frente
def _walk(f): h = pombo(f); return K(hips=(5, 3 * S(f, .04), 8 * C_(f)), chest=(9 + 1.5 * C_(2 * f, -.1), -3 * S(f), -11 * C_(f, -.03) - 6), pesc1=(12 + 13 * h, 0, 0), pesc2=(6 - 3 * h, 0, 0), cab=(4, 4 * S(f, -.12), 0), b={**besta((-.20, -.27, 1.15 + .012 * C_(2 * f, -.2)), (.22, -.95, -.14)), **orelhas(.4), 'penacho': (-9 * h, 0, 0)}), (-.016 * S(f), 0, -.028 - .016 * C_(2 * f, -.06))
def _corre(f): h = pombo(f); return K(hips=(13, 4 * S(f), 12 * C_(f)), chest=(16 + 3 * C_(2 * f, -.1), -4 * S(f), -16 * C_(f, -.03)), pesc1=(16 + 9 * h, 0, 0), pesc2=(8, 0, 0), cab=(5 + 3 * C_(2 * f, -.2), 6 * S(f, -.12), 0), b={**besta((-.12 + .02 * C_(f), -.27, 1.20 + .03 * C_(2 * f, -.15)), (.72, -.55, .38), (-.2, .3, .9)), **orelhas(-.7), 'penacho': (16, 0, 0)}), (-.016 * S(f), -.02, -.045 - .034 * C_(2 * f, -.08))
def _lado(s):
    def c(f): return K(hips=(6, 3 * S(2 * f), -12 + 4 * C_(f)), chest=(8, 3 * S(2 * f, -.1), -12 - 4 * C_(f)), pesc1=(8, -7 * s, 0), pesc2=(4, -6 * s, 0), cab=(3, -8 * s + 3 * S(2 * f, -.2), 4 * s), b={**besta((-.19, -.29, 1.24 + .012 * C_(2 * f, -.2)), (.04, -.99, .02)), **orelhas(.8)}), (.014 * s * S(2 * f), .02, -.055 - .018 * C_(2 * f, -.05))
    return anda_(.64, 1.5, c, desvio=90 * s, abre=.06, altura=.10, ponta=14, contato=.60, centro={'foot.R': (0, .10), 'foot.L': (0, -.10)})
def _re(f): return K(hips=(2, 3 * S(f), 7 * C_(f) - 6), chest=(2 + 2 * C_(2 * f), 0, -8 * C_(f) - 10), pesc1=(2, 0, 0), pesc2=(0, 0, 0), cab=(4, 3 * S(f, -.1), 0), b={**besta((-.19, -.30, 1.25 + .014 * C_(2 * f, -.2)), (.04, -.99, .0)), **orelhas(-.3)}), (-.014 * S(f), .03, -.045 - .018 * C_(2 * f, -.06))

# ------------------------------------------------------------------ golpes
AV = {'rapido': [[.10, .84, 1.5, 90]], 'rapidoE': [[.10, .84, 1.5, -90]], 'coice': [[.40, .54, .34]]}            # iguais ao avanco em web/inimigos/besteiro.js
MG = (-.115, -.36, 1.455); MIRA = W(hips=(1, 0, -22), chest=(2, 0, -22), pesc1=(2, -4, 6), pesc2=(4, -8, 6), cab=(2, 6, -66), cR=(-.95, .2, .05), b={**besta(MG, (.02, -1, .0)), **orelhas(1.2), 'penacho': (-14, 0, 0)})
TRAVA = W(MIRA, chest=(5, 0, -24), pesc1=(16, -6, 4), pesc2=(14, -10, 4), cab=(10, -20, -8), b={**besta((-.115, -.375, 1.45), (.02, -1, .0)), **orelhas(.3), 'penacho': (10, 0, 0)})
SOLTOU = lambda t0: (lambda t: 1 - 1.25 * sm(t0 - .01, t0 + .035, t) + .25 * sm(t0 + .035, t0 + .10, t))
def _mirado():
    return golpe([(0, K(), RB), (.22, K(hips=(9, 0, 2), chest=(14, 0, 6), pesc1=(-4, 6, 0), pesc2=(-6, 8, 0), cab=(0, 18, 34), b={**besta((-.24, -.12, 1.10), (.16, -.93, .20)), **orelhas(.6)}), (0, .05, -.12)), (.50, MIRA, (0, .06, -.045), 'passa'), (.62, W(MIRA, cab=(3, 8, -64)), (0, .06, -.050)), (1.02, W(MIRA, pesc1=(0, -2, 8), pesc2=(0, -4, 8), cab=(0, 14, -74), chest=(0, 0, -25)), (0, .075, -.048)), (1.10, TRAVA, (0, .045, -.075), 'seco'), (1.28, W(TRAVA, pesc1=(17, -6, 4)), (0, .040, -.078)),
        (1.335, W(TRAVA, hips=(-4, 0, -26), chest=(-10, 0, -34), pesc1=(2, -4, 4), pesc2=(0, -6, 4), cab=(-16, -12, 0), b={**besta((-.13, -.27, 1.50), (.03, -.95, .31)), **orelhas(-1.2), 'penacho': (30, 0, 0)}), (0, .115, -.070), 'seco'), (1.46, W(TRAVA, hips=(2, 0, -20), chest=(0, 0, -26), pesc1=(12, 0, 0), pesc2=(8, 0, 0), cab=(6, 4, 6), b={**besta((-.13, -.33, 1.42), (.03, -.99, .06)), **orelhas(-.5)}), (0, .08, -.075)), (1.70, K(chest=(12, 0, -8), cab=(12, 10, 12), b=besta((-.18, -.28, 1.18), (.12, -.95, -.20))), (0, .03, -.085)), (2.0, K(), RB)],
        L=[(.24, (0, 0)), (.46, (.01, -.10)), (1.72, (.01, -.10)), (1.92, (0, 0))], tremor=({'cab': .7, 'dR': .006, 'chest': .4}, 1, 12, lambda t: sm(.55, 1.0, t) * sm(1.11, 1.09, t)), corda=SOLTOU(1.30), atraso={'mR': .0})
def _rapido(s):       # corre de lado e atira do quadril: corpo tomba para onde vai, pescoço puxa para o outro lado
    q = W(hips=(8, 9 * s, -12 + 8 * s), chest=(9, 6 * s, -14 + 4 * s), pesc1=(8, -14 * s, 0), pesc2=(6, -12 * s, 0), cab=(4, -10 * s, -6 * s), cR=(-.8, .5, -.2), b={**besta((-.23, -.26, 1.20), (.02, -1, .03)), **orelhas(.9)})
    return golpe([(0, K(), RB), (.20, W(q, chest=(14, 10 * s, -18), b=besta((-.27, -.10, 1.16), (.12, -.98, .10))), (-.03 * s, .02, -.12)), (.40, q, (.04 * s, .0, -.085)), (.53, W(q, cab=(8, -16 * s, -4 * s)), (.05 * s, -.02, -.09)), (.585, W(q, hips=(2, 8 * s, -18), chest=(-4, 4 * s, -26), cab=(-10, -6 * s, 0), pesc1=(0, -8 * s, 0), b={**besta((-.23, -.16, 1.24), (.04, -.94, .33)), **orelhas(-1.), 'penacho': (26, 0, 0)}), (.05 * s, .04, -.08), 'seco'), (.74, W(q, chest=(8, -2 * s, -16), b=besta((-.21, -.26, 1.18), (.08, -.98, -.06))), (.02 * s, .02, -.085)), (1.05, K(), RB)],
        **{('L' if s > 0 else 'R'): [(.08, (0, 0)), (.30, (.78 * s, 0)), (.50, (.78 * s, 0)), (.72, (1.62 * s, 0)), (.86, (1.62 * s, 0)), (1.0, (1.5 * s, 0))], ('R' if s > 0 else 'L'): [(.28, (0, 0)), (.50, (.72 * s, 0)), (.72, (.72 * s, 0)), (.94, (1.5 * s, 0))]}, av=AV['rapido' if s > 0 else 'rapidoE'], corda=SOLTOU(.55))
def _coice():         # encolhe, sobe o joelho e empurra com a sola
    alto = besta((.02, -.24, 1.36), (.38, -.30, .87), (-.2, .9, .4))
    return golpe([(0, K(), RB), (.20, K(hips=(10, 0, 4), chest=(18, 0, 8), pesc1=(16, 0, 0), cab=(6, 0, 4), b={**besta((-.12, -.24, 1.14), (.34, -.74, .48)), **orelhas(-.8)}), (.02, .03, -.145)), (.43, W(hips=(-14, 4, 10), chest=(-6, 6, -4), pesc1=(16, 4, 0), pesc2=(14, 0, 0), cab=(4, 10, 6), b={**alto, **orelhas(-1.)}), (.045, .05, -.050)), (.545, W(hips=(-34, 4, 24), chest=(-12, 4, 6), pesc1=(26, 0, 0), pesc2=(18, 0, 0), cab=(2, 4, 4), b={**alto, **orelhas(-1.2), 'penacho': (24, 0, 0)}), (.045, -.10, -.075), 'acel'), (.64, W(hips=(-32, 4, 24), chest=(-8, 4, 8), pesc1=(24, 0, 0), pesc2=(18, 0, 0), cab=(6, 4, 4), b=alto), (.045, -.09, -.075)), (.86, K(hips=(9, 0, 8), chest=(8, 0, 6), pesc1=(4, 0, 0), cab=(8, -8, 0), b=besta((-.18, -.30, 1.10), (.24, -.88, -.30))), (.0, .02, -.15), 'freia'), (1.3, K(), RB)],
        R=[(.18, (0, 0)), (.43, (.06, -.16), 24, .70, -24), (.55, (.05, -1.18), 16, 1.03, -98), (.65, (.05, -1.15), 16, 1.01, -94), (.86, (.02, -.66), 10, 0, 0), (1.0, (.02, -.66), 10, 0, 0), (1.22, (0, -.34), 0, 0, 0)], L=[(.96, (0, 0)), (1.16, (0, -.34))], av=AV['coice'], polo=(0, -1, .1))
def _recarrega():     # bico no chão, pé no estribo, puxa a tripa com o corpo todo; depois tira um virote da aljava e deita no trilho
    g0, a0, u0 = V(-.05, -.40, .665), nrm((.06, -.30, -.95)), (0, -.95, .30); g1, a1, u1 = V(-.17, -.29, 1.14), nrm((.16, -.96, .22)), (0, .2, .98); qv = (.31, .02, 1.15)
    pe_ = W(hips=(34, 0, 6), chest=(40, 0, 4), pesc1=(-12, 0, 0), pesc2=(-14, 0, 0), cab=(30, 12, 14), cR=(-.9, .3, .3), cL=(.8, .5, .3), b={**besta(g0, a0, u0), **orelhas(.2)}); H = lambda x: dict(mL=na_besta(g0, a0, u0, x, .05), dL=(-.6, -.4, .7), uL=(.3, -.8, .4))
    pega_ = W(hips=(5, 0, 8), chest=(8, -5, 14), pesc1=(6, 0, 0), pesc2=(4, 0, 0), cab=(12, -14, -22), cL=(.35, 1., -.35), b=besta(g1, a1, u1)); T_ = dict(dL=(-.15, -.35, .92), uL=(0, .9, .35))
    return golpe([(0, K(), RB), (.18, K(chest=(2, 0, -4), cab=(-4, 0, 0), b=besta((-.14, -.30, 1.30), (.10, -.88, .46))), (0, .03, -.03)), (.46, K(pe_, b=H(MEIO)), (0, .02, -.17), 'freia'), (.60, K(pe_, chest=(43, 0, 4), b=H(MEIO)), (0, .02, -.185)), (.80, K(pe_, chest=(36, 0, 2), cab=(18, -10, 6), b=H(.15)), (0, .03, -.155)), (.86, K(pe_, chest=(37, 0, 2), cab=(20, -10, 6), b=H(.16)), (0, .03, -.158)), (1.06, K(pe_, hips=(26, 0, 4), chest=(26, 0, -6), cab=(4, 8, -8), pesc1=(-4, 0, 0), b=H(ENG_)), (0, .06, -.12), 'freia'), (1.14, K(pe_, hips=(27, 0, 4), chest=(29, 0, -4), cab=(14, 6, -4), b=H(ENG_ + .01)), (0, .05, -.13)),
        (1.42, K(pega_, mL=qv, **T_), (0, .03, -.06)), (1.52, K(pega_, chest=(10, 0, 17), mL=tuple(V(*qv) + V(0, 0, -.05)), **T_), (0, .03, -.07)), (1.70, K(pega_, chest=(5, 0, 2), cab=(20, 0, 4), mL=(.24, -.30, 1.42), dL=(-.25, -.80, .50), uL=(0, .5, .85)), (0, .02, -.055)), (1.86, K(pega_, chest=(9, 0, -4), cab=(26, -6, -6), mL=na_besta(g1, a1, u1, .08, .055), dL=tuple(a1), uL=u1), (0, .02, -.065)), (1.95, K(pega_, chest=(9, 0, -6), cab=(10, 14, 8), mL=na_besta(g1, a1, u1, .14, .06), dL=tuple(a1), uL=u1), (0, .02, -.062)), (2.2, K(), RB)],
        L=[(.20, (0, 0)), (.44, (-.06, -.36), 0, .10, 6), (1.12, (-.06, -.36), 0, .10, 6), (1.34, (0, 0), 0, 0, 0)], solta=lambda t: sm(.22, .42, t) * sm(2.14, 1.96, t), corda=lambda t: float(np.interp(t, [.58, .80, .86, 1.06], [0, .55, .50, 1.])), tremor=({'chest': .8, 'cab': 1., 'mL': .005}, 1, 13, lambda t: sm(.60, .75, t) * sm(1.10, 1.0, t)))

# ------------------------------------------------------------------ reações e mortes
def _alerta():
    ol = K(hips=(0, 0, -6), chest=(0, 0, -8), pesc1=(-6, 0, 0), pesc2=(-6, 0, 0)); return golpe([(0, BAIXA, (0, 0, -.022)), (.07, K(ol, cab=(-8, 0, 78), pesc1=(-10, 0, 10), pesc2=(-10, 0, 14), b={**orelhas(1.2), **besta((-.17, -.27, 1.14), (.45, -.72, -.44)), 'penacho': (-26, 0, 0)}), (0, .03, .0), 'seco'), (.42, K(ol, cab=(-8, 4, 80), pesc1=(-10, 0, 10), pesc2=(-10, 0, 14), b={**orelhas(1.2), **besta((-.17, -.27, 1.14), (.45, -.72, -.44)), 'penacho': (-26, 0, 0)}), (0, .03, .0)), (.50, K(ol, cab=(4, 16, -30), pesc1=(20, 0, 0), pesc2=(12, 0, 0), chest=(12, 0, -14), b={**orelhas(.8), **besta((-.18, -.28, 1.20), (.10, -.97, .10))}), (0, -.02, -.085), 'seco'), (.80, K(cab=(4, -10, 8), pesc1=(22, 0, 0), chest=(12, 0, -14), b=orelhas(1.)), (0, -.02, -.080)), (1.15, K(), RB)])
def _dor(s): return golpe([(0, K(), RB), (.055, K(hips=(-7, 0, 8 * s), chest=(-20, 5 * s, 22 * s), pesc1=(-26, 0, 0), pesc2=(-28, 0, 0), cab=(-34, 16 * s, 24 * s), b={**besta((-.22, -.26, 1.26), (.36 * s, -.80, .48)), **orelhas(-1.3), 'penacho': (34, 0, 0)}), (.01 * s, .075, -.05)), (.17, K(hips=(4, 0, 4 * s), chest=(5, 3 * s, 10 * s), pesc1=(24, 0, 0), pesc2=(18, 0, 0), cab=(20, -10 * s, 6 * s), b={**besta((-.20, -.24, 1.12), (.20, -.94, -.26)), **orelhas(-.8)}), (.01 * s, .10, -.11)), (.42, K(), RB)], R=[(.02, (0, 0)), (.14, (0, .12)), (.26, (0, .12)), (.40, (0, 0))])
def _aberto():        # de joelho, besta de muleta, tapa o ouvido com a luva
    z = -.38; m = besta((-.20, -.42, .60), (-.05, -.35, -.93), (0, -.93, .35)); jo = W(hips=(10, 0, -4), chest=(20, 4, 2), pesc1=(16, 6, 0), pesc2=(14, 8, 0), cab=(28, 24, 12), cR=(-.9, .3, .2), mL=(.24, -.40, 1.42), dL=(-.5, -.2, .8), uL=(.2, .8, .5), cL=(.95, -.1, -.2), b={**m, **orelhas(-1.2)})
    return golpe([(0, K(), RB), (.07, K(hips=(-8, 0, 10), chest=(-24, 0, 18), pesc1=(-24, 0, 0), pesc2=(-24, 0, 0), cab=(-34, 10, 14), b={**besta((-.26, -.24, 1.30), (.2, -.70, .68)), **orelhas(-1.2)}), (0, .08, -.04)), (.32, K(hips=(4, 6, 4), chest=(4, 8, 2), pesc1=(10, 8, 0), cab=(10, 18, -10), b=besta((-.24, -.28, 1.05), (.1, -.86, -.50)), mL=(.36, -.20, 1.40)), (.02, .13, -.14)), (.56, jo, (0, .06, z), 'seco'), (.68, W(jo, chest=(26, 4, 3), cab=(38, 20, 6), pesc1=(22, 6, 0)), (0, .05, z - .012)), (.96, W(jo, chest=(16, 4, 2), cab=(18, -14, -16), pesc1=(8, -6, 0)), (0, .06, z + .012)), (1.20, W(jo, chest=(22, 2, 2), cab=(16, 10, 0)), (0, .05, z)), (1.42, K(hips=(12, 0, 0), chest=(18, 0, 0), cab=(6, 0, 0)), (0, .04, -.17)), (1.6, K(), RB)],
        R=[(.32, (0, 0)), (.55, (-.01, .34), 6, .165, 78), (1.24, (-.01, .34), 6, .165, 78), (1.46, (0, 0), 0, 0, 0)], L=[(.08, (0, 0)), (.24, (.03, .12)), (.40, (.03, .12)), (.54, (.02, -.12)), (1.42, (.02, -.12)), (1.58, (0, 0))], polo=(0, -1, -.35), solta=lambda t: sm(.20, .42, t) * sm(1.46, 1.26, t))
MOLE = dict(cR=(-.9, .2, .3), cL=(.9, .2, .3))
def _morre():         # joelhos, o pescoço comprido perde a força e despenca; o corpo vai atrás, de lado
    z = -.425; jo = W(hips=(2, 0, 0), chest=(6, 0, 4), pesc1=(-10, 0, 0), pesc2=(-14, 0, 0), cab=(-30, 0, 8), b={**besta((-.20, -.30, .52), (.30, -.93, -.18)), **orelhas(-.6), 'thigh.R': (-4, 0, 0), 'shin.R': (88, 0, 0), 'foot.R': (55, 0, 0), 'thigh.L': (-4, 0, 0), 'shin.L': (88, 0, 0), 'foot.L': (55, 0, 0)}, mL=(.36, -.02, .62), dL=(.2, -.7, -.6), uL=(0, .6, -.7)); ch = W(hips=(10, 78, -6), chest=(6, 8, -8), pesc1=(20, 16, 0), pesc2=(18, 12, 0), cab=(30, 96, -10), **{**MOLE, 'cL': (.1, .3, 1.)}, b={**besta((.28, -.66, .07), (-.16, -.98, .0), (-.12, .0, .99)), **orelhas(-1.), 'thigh.R': (-46, 0, -4), 'shin.R': (72, 0, 0), 'foot.R': (34, 0, 0), 'thigh.L': (-24, 0, 0), 'shin.L': (62, 0, 0), 'foot.L': (40, 0, 0)}, mL=(1.02, -.62, .08), dL=(.6, -.8, .0), uL=(0, 0, 1))
    J_ = lambda y: [(.28, (0, 0)), (.56, (0, y), 0, .165, 78), (1.20, (0, y), 0, .165, 78), (1.42, (0, y + .04), 0, .10, 100)]
    return golpe([(0, K(), RB), (.08, K(hips=(-8, 0, 10), chest=(-24, 0, 20), pesc1=(-28, 0, 0), pesc2=(-28, 0, 0), cab=(-44, 12, 14), b={**besta((-.24, -.26, 1.26), (.3, -.74, .6)), **orelhas(-1.2), 'penacho': (34, 0, 0)}), (0, .08, -.04)), (.32, K(hips=(4, 0, 4), chest=(6, 0, 8), pesc1=(4, 0, 0), cab=(2, -6, 4), b=besta((-.22, -.28, 1.05), (.2, -.92, -.30))), (0, .10, -.18)), (.56, jo, (0, .10, z), 'seco'), (.66, W(jo, chest=(14, 0, 4), pesc1=(6, 0, 0), cab=(-8, 0, 6)), (0, .09, z - .012)), (.92, W(jo, chest=(2, -4, 4), pesc1=(-14, -6, 0), pesc2=(-18, -8, 0), cab=(-46, -10, 4)), (0, .10, z + .012)), (1.02, W(jo, chest=(16, 2, 2), pesc1=(44, 6, 0), pesc2=(46, 6, 0), cab=(104, 6, 0)), (0, .08, z), 'acel'), (1.16, W(jo, hips=(4, 16, 0), chest=(20, 10, 0), pesc1=(40, 8, 0), pesc2=(40, 8, 0), cab=(98, 14, 0)), (.03, .06, z)),
        (1.42, ch, (.14, .04, -.785), 'acel'), (1.50, W(ch, hips=(10, 75, -6), cab=(26, 90, -10)), (.145, .04, -.772)), (1.60, ch, (.15, .04, -.787)), (1.9, ch, (.15, .04, -.787))], R=J_(.24), L=J_(.52), polo=(0, -1, -.45), solta=lambda t: sm(.10, .34, t), atraso={'cab': .02}, solto={'foot.R': lambda t: sm(1.12, 1.28, t), 'foot.L': lambda t: sm(1.12, 1.28, t)})
def _morre2():        # cai de costas, duro; a besta sobe e bate no peito, as pernas chutam uma vez
    p0 = {n + s: (0, 0, 0) for n in ('thigh', 'shin', 'foot') for s in ('.R', '.L')}; c1 = W(hips=(-80, 0, 6), chest=(-8, 0, 0), pesc1=(10, 0, 0), pesc2=(8, 0, 0), cab=(-60, 0, 0), **MOLE, b={**besta((-.30, .92, .62), (.2, -.50, .84), (0, .8, .5)), **orelhas(-1.), **{'thigh.R': (-44, 0, -6), 'shin.R': (30, 0, 0), 'thigh.L': (-60, 0, 8), 'shin.L': (22, 0, 0), 'foot.R': (20, 0, 0), 'foot.L': (24, 0, 0)}}, mL=(.52, 1.10, .60), dL=(.6, .3, .7), uL=(0, 1, 0))
    fim = W(c1, hips=(-88, 0, 10), chest=(-4, 4, 0), pesc1=(-10, 20, 0), pesc2=(-12, 24, 0), cab=(-92, 52, 0), b={**besta((-.30, 1.06, .13), (-.50, -.86, .05), (0, .1, 1)), **{'thigh.R': (-8, 0, -10), 'shin.R': (16, 0, 0), 'thigh.L': (-26, 0, 12), 'shin.L': (44, 0, 0), 'foot.R': (34, 0, -16), 'foot.L': (30, 0, 20)}}, mL=(.70, 1.40, .07), dL=(.85, .5, .02), uL=(0, 0, 1))
    return golpe([(0, K(**{k.replace('.', '_'): v for k, v in p0.items()}), RB), (.07, K(hips=(-12, 0, -8), chest=(-28, 0, -14), pesc1=(20, 0, 0), pesc2=(24, 0, 0), cab=(6, -8, -10), b={**besta((-.22, -.30, 1.34), (.2, -.80, .56)), **orelhas(-1.2), **p0}), (0, .10, -.04)), (.34, K(hips=(-10, 0, 6), chest=(-14, 0, 8), pesc1=(-20, 0, 0), pesc2=(-22, 0, 0), cab=(-40, 10, 8), b={**besta((-.26, -.20, 1.42), (.1, -.62, .78)), **p0}, mL=(.46, -.10, 1.50), dL=(.5, .1, .85)), (.02, .32, -.10)), (.56, W(hips=(-34, 0, 0), chest=(-16, 0, 0), pesc1=(14, 0, 0), pesc2=(14, 0, 0), cab=(-24, 0, 0), b={**besta((-.34, .30, 1.42), (.1, -.52, .85), (0, .8, .5)), **p0, 'thigh.R': (-40, 0, 0), 'shin.R': (60, 0, 0), 'thigh.L': (-48, 0, 0), 'shin.L': (56, 0, 0)}, mL=(.50, .50, 1.38), dL=(.5, .1, .85)), (0, .52, -.32)),
        (.82, c1, (0, .72, -.775), 'acel'), (.90, W(c1, hips=(-76, 0, 6), cab=(-40, 0, 0), b={**c1, 'pesc1': (24, 0, 0), 'pesc2': (22, 0, 0), 'thigh.R': (-60, 0, -6), 'thigh.L': (-74, 0, 8)}), (0, .72, -.755)), (1.06, fim, (0, .73, -.790), 'acel'), (1.16, W(fim, b={**fim, 'thigh.L': (-34, 0, 12), 'mL': (.70, 1.38, .11)}), (0, .73, -.782)), (1.30, fim, (0, .73, -.790)), (1.9, W(fim, cab=(-92, 58, 0)), (0, .73, -.790))],
        L=[(.08, (0, 0)), (.26, (0, .46)), (.50, (0, .46)), (.70, (0, .42))], R=[(.24, (0, 0)), (.46, (0, .52)), (.70, (0, .50))], solta=lambda t: sm(.12, .36, t), solto=lambda t: sm(.60, .72, t))
anims = {'idle': (4., 1, _idle()), 'escuta': (2.8, 0, _escuta()), 'pronto': (1.7, 1, _pronto()), 'walk': anda_(1.0, 1.35, _walk, contato=.58, abre=.0, altura=.17, ponta=30), 'corre': anda_(.54, 3.7, _corre, contato=.40, altura=.24, ponta=38), 'lado': _lado(1), 'ladoE': _lado(-1), 're': anda_(.74, 1.5, _re, desvio=180, abre=.02, altura=.11, ponta=16), 'alerta': (1.15, 0, _alerta()),
    'mirado': (2.0, 0, _mirado()), 'rapido': (1.05, 0, _rapido(1)), 'rapidoE': (1.05, 0, _rapido(-1)), 'coice': (1.3, 0, _coice()), 'recarrega': (2.2, 0, _recarrega()), 'dor': (.42, 0, _dor(1)), 'dorE': (.42, 0, _dor(-1)), 'aberto': (1.6, 0, _aberto()), 'morre': (1.9, 0, _morre()), 'morre2': (1.9, 0, _morre2())}
for n_, q_ in {'idle': 15, 'escuta': 16, 'pronto': 15, 'recarrega': 20, 'aberto': 18, 'morre': 20, 'morre2': 20, 'mirado': 24, 'alerta': 22, 'walk': 20, 'lado': 22, 'ladoE': 22, 're': 22}.items(): anims[n_] = (*anims[n_][:3], {'fps': q_})        # menos quadros onde o movimento é lento
if __name__ == '__main__':
    if os.environ.get('CONTA'): print('## ' + '  '.join(f'{p.name}:{sum(len(f) - 2 for f in p.f)}' for p in sorted(parts(), key=lambda p: -sum(len(f) - 2 for f in p.f))[:40]), flush=True)
    if os.environ.get('ANIMA'): so_anima('besteiro', bones, anims)
    else: build('besteiro', parts(), bones, 512, anims=anims, expo=.19); so_anima('besteiro', bones, anims)
    if os.environ.get('CONFERE'): confere(E, parts(), anims, AV)
