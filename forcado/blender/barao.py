"""Barão Teobaldo Varrasco: nobre caçador que está virando o javali do próprio escudo.
Fase 1: casaca bordada, colete estourando, peruca murcha, lança de javali. Fase 2: a roupa rasga e sobra o bicho.
O que some e aparece na troca de fase está preso a ossos próprios, que o jogo encolhe ou cresce:
  x.*  roupa que rasga (casaca, mangas, colete, dragonas), peruca, lanca (metade de baixo), lanca_p (metade com a lâmina)
  y.*  trapos que sobram, crina e crina_h (cerdas), presas (crescem), trompa (na cintura) e trompa_m (na mão)
Animação: a arma guia as mãos. Nas poses há chaves que não são ossos, em metros no espaço do personagem (ver `resolve`):
  mR, aR  ponto e direção da lança na mão direita (ou só o punho);  sL  onde a esquerda pega, em m pelo cabo;  wL  1 = no cabo, 0 = livre em mL
  hW  rotação da cabeça no mundo (o olhar não se perde quando o tronco dobra);  gR, gL  0 punho fechado, 1 mão aberta"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *; from mats import *; from anima import *; from caretas import *

# ================================================================== pintura
OURO = '#b8913a'
def semAO(c): c.mul(1 / np.clip(c.ao, .05, 1) ** 1.2)      # camadas de baixo: a roupa por cima não pode escurecer o que ela esconde
def cerdas(c, k=1., seed=0): n = c.streak(46, 7, 3, seed); c.H += .012 * k * n; c.mul(np.clip(1 + (n - .5) * 2.4 * k, .25, 2.1))

@painter
def pele(c):
    """rosto: couro rosado e manchado, olheiras fundas, rugas de focinho, barba de cerdas"""
    c.col(rgb('#3a211c'), rgb('#b87f68'), sm(.26, .62, c.noise(9, 4, 3))); c.H += .008 * c.streak(15, 24, 3, 2); c.mul(.7 + .6 * c.streak(38, 9, 3, 1)); blotch(c, 20, .6, 2)
    x, z = np.abs(c.x), c.z; fr = c.y < -.22
    d = np.hypot((x - .092) / 1.25, z - 2.232); c.dark(sm(.085, .025, d) * fr, .8)
    for k in range(4): r = np.abs(np.hypot((x - .092) * .9, (z - 2.255) * 1.2) - .062 - k * .017); c.H -= .007 * sm(.006, 0, r) * fr * (z < 2.225); c.dark(sm(.006, 0, r) * fr * (z < 2.225), .45)
    for k in range(3): r = np.abs(z - 2.315 - k * .026 - .05 * np.abs(x - .05)); c.dark(sm(.006, .001, r) * fr * (x < .15), .55)
    c.over(rgb('#7a1f1a') * .9, sm(.10, .03, np.hypot(x - .165, z - 2.12)) * fr * .4 * (.4 + c.noise(30)))
    f = np.clip(sm(-.30, -.12, c.y) + sm(2.33, 2.40, z), 0, 1); n = c.streak(50, 6, 3, 8); c.over(rgb('#2c1c14') * (.45 + 1.5 * n)[:, None], f * .92)
    c.C = mix(c.C, c.C / np.clip(c.ao, .05, 1)[:, None] ** 1.2, sm(2.27, 2.34, z))
@painter
def focinho(c):
    c.col(rgb('#40241f'), rgb('#c08a74'), sm(.25, .6, c.noise(11, 4, 5))); blotch(c, 24, .55, 4); w = np.sin(c.t * 6.28 * 21 + 3 * np.abs(c.x) * 9) * .5 + .5; m = sm(-.60, -.55, c.y); c.H -= .009 * w * m; c.dark(w ** 3 * m, .5)
    disco = sm(-.612, -.622, c.y); c.over(rgb('#8d4a44') * (.7 + .7 * c.noise(26))[:, None], disco * .8)
    d = np.hypot((np.abs(c.x) - .044) / .8, (c.z - 2.137) / 1.25); fr = c.y < -.60; c.dark(sm(.034, .018, d) * fr, .95); c.mul(1 + .7 * sm(.008, .002, np.abs(d - .036)) * fr); c.dark(sm(.004, .001, np.abs(c.x)) * fr * (c.z < 2.12), .7)
@painter
def disco(c):
    x, z = np.abs(c.x), c.z - 2.139; c.col(rgb('#6a2f2c'), rgb('#d08a80'), sm(.25, .65, c.noise(26, 4, 5))); d = np.hypot((x - .043) / .80, (z - .002) / 1.3); c.mul(1 + .8 * sm(.012, .002, np.abs(d - .036))); c.dark(sm(.034, .022, d), .97)
    c.dark(sm(.005, .001, x) * (z < -.01), .7); c.dark(sm(.080, .100, np.hypot(x, z * 1.15)), .55); c.over(rgb('#e8c8b8'), sm(.62, .74, c.noise(60, 2, 9)) * sm(.05, .09, z + .05) * .35)
@painter
def queixo(c): PAINT['skin'](c, col='#a8705c', col2='#3a201a', seed=8); n = c.streak(50, 6, 3, 8); c.over(rgb('#2a1a14') * (.5 + n)[:, None], sm(.5, .75, c.noise(8, 3, 12)) * .7); c.dark(sm(2.045, 2.085, c.z) * (c.y < -.36), .55)
@painter
def goela(c): c.col(rgb('#1c0505'), rgb('#5c1616'), c.noise(12))
@painter
def dentes(c, n=7): f = (c.u * n) % 1; c.col(rgb('#5a4420'), rgb('#d8c590'), sm(.0, .6, c.v) * (.6 + .6 * c.noise(30))); c.dark(sm(.16, .05, np.minimum(f, 1 - f)), .9)
@painter
def presa(c):
    PAINT['bone'](c, col='#cdbb8c', seed=4); b = .30 + .10 * np.sin(c.u * 25) + .10 * c.noise(20); m = sm(b - .02, b + .02, c.v); g = rgb(OURO) * (.45 + 1.3 * c.noise((16, 16, 30), 4, 6))[:, None]
    c.over(g, m); c.H += .008 * m; c.dark(sm(.05, 0, np.abs(c.v - b)), .7); c.dark(sm(.62, .75, c.noise(24, 3, 9)) * m, .7)
@painter
def ouro(c, seed=0, riv=None, k=1.): PAINT['metal'](c, tint=OURO, rust=.34, seed=seed, rusttint='#4a3520', polish=.4, dents=1.5, riv=riv); c.mul(k)
@painter
def pelo(c, seed=0, sem=True):
    c.col(rgb('#1d130e'), rgb('#6b4a34'), sm(.28, .68, c.noise(7, 4, seed))); cerdas(c, .9, seed); m = sm(.60, .72, c.noise(9, 4, seed + 6)); c.over(rgb('#a06a55') * (.6 + .7 * c.noise(28))[:, None], m * .55); blotch(c, 16, .6, seed)
    if sem: semAO(c)
@painter
def ventre(c):
    """barriga de bicho: couro claro na frente, cerdas dos lados e nas costas, talhos costurados"""
    f = sm(.05, -.28, c.y + .22 * np.abs(c.x)) * sm(1.90, 1.62, c.z); n = c.noise(8, 4, 2); c.col(rgb('#1f1510'), rgb('#6a4832'), sm(.3, .68, n)); cerdas(c, .9, 3)
    p = mix(np.tile(rgb('#4a2a22'), (len(c.u), 1)), np.tile(rgb('#b98468'), (len(c.u), 1)), sm(.28, .62, c.noise(7, 4, 5))) * (.75 + .5 * c.streak(40, 9, 3, 4))[:, None]; c.over(p, f * .92); blotch(c, 17, .55, 6)
    fr = c.y < -.2
    for x0, z0, a, l in ((-.16, 1.42, 25, .34), (.20, 1.22, -55, .30), (.05, 1.62, 8, .26)):
        X = (c.x - x0) * math.cos(rad(a)) + (c.z - z0) * math.sin(rad(a)); Y = -(c.x - x0) * math.sin(rad(a)) + (c.z - z0) * math.cos(rad(a)); d = np.hypot(np.maximum(np.abs(X) - l / 2, 0), Y); c.over(rgb('#6a1f1c'), sm(.022, .008, d) * fr * .85); c.dark(sm(.007, .002, d) * fr, .8)
        s = np.abs((X / .045) % 1 - .5) * .045; c.dark(sm(.007, .003, s) * (np.abs(Y) < .034) * (np.abs(X) < l / 2) * fr, .8)
    d = np.hypot(c.x, (c.z - 1.17) * 1.3); c.dark(sm(.05, .012, d) * fr, .9); semAO(c)
def bordado(c, d, m0, w=.045, amp=.028, f=3.6, seed=0):
    """galão dourado na beirada (distância d) com ramagem ao lado; m0 limita a área"""
    t = c.t * f; cx = w * 1.9 + amp * np.sin(t * 6.28); g = sm(w, w * .82, d) * (.55 + .45 * (np.abs(((d / w) * 2.5 + c.t * 40) % 1 - .5) > .18)); g = np.maximum(g, sm(.012, .005, np.abs(d - cx)))
    k = (t * 2) % 1 - .5; s = np.sign(np.sin(t * 6.28 + .8)); g = np.maximum(g, sm(.026, .014, np.hypot((d - cx - s * .034), k / (f * 2)))); g = g * m0 * sm(.24, .38, c.noise(16, 3, seed + 5)); c.over(rgb(OURO) * (.42 + 1.25 * c.noise((30, 30, 30), 3, seed))[:, None], g); c.H += .009 * g; c.dark(sm(.10, .35, g) * sm(.7, .4, g), .5)
@painter
def casaca(c, seed=0, beira=True, barra=False, folds=8, amp=.02, w=.045, rasgo=False):
    PAINT['cloth'](c, col='#8e1f2c', col2='#3d0d16', folds=folds, amp=amp, seed=seed, fray=rasgo, k=.5)
    if beira: bordado(c, np.minimum(c.u, 1 - c.u) * c.w, 1., w, seed=seed)
    if barra: bordado(c, c.v * c.h, 1., w, seed=seed + 2)
    c.dark(sm(.60, .74, c.noise(6, 4, seed + 11)), .45)          # gordura e lama
    if c.part.name in ('trapo', 'gola2'): semAO(c)
@painter
def punho_(c): PAINT['casaca'](c, seed=9, beira=False, barra=True, folds=0, w=.05); d = (1 - c.v) * c.h; c.over(rgb(OURO) * (.5 + c.noise(30))[:, None], sm(.03, .022, d))
@painter
def renda_(c): PAINT['cloth'](c, col='#d8cfb4', col2='#8a7c62', folds=9, amp=.05, fray=False, k=.3); semAO(c); c.dark(sm(.62, .80, np.sin(c.u * 6.28 * 18) * .5 + .5) * sm(.5, .9, c.v), .5)
@painter
def colete_(c):
    PAINT['cloth'](c, col='#c49a3e', col2='#7a5520', folds=0, amp=.01, seed=21, fray=False, k=.35); x, z = c.x, c.z
    q = np.sin(x * 58 + z * 30) * np.sin(z * 58 - x * 30); c.over(rgb('#5e3a14'), sm(.30, .5, q) * .75); c.over(rgb('#e8cf88'), sm(.92, .98, q))
    # pano esticado: pregas que saem dos botões, e a fresta por onde a barriga escapa
    for i in range(6):
        z0 = 1.08 + i * .125; ab = .010 + .036 * math.exp(-((z0 - 1.27) / .16) ** 2); d = np.hypot(x, z - z0); pr = np.sin(np.arctan2(z - z0, np.abs(x) + 1e-3) * 9) * .5 + .5; c.dark(pr * sm(.30, .03, d) * (d > .02), .45)
        fr = np.hypot(np.abs(x) / ab, (z - z0 - .0625) / .056); c.over(rgb('#a56d58') * (.8 + .4 * c.noise(20))[:, None], sm(1.05, .85, fr)); c.dark(sm(.25, 0, np.abs(fr - 1.05)), .7)
        c.over(rgb('#e6c05a') * 1.4, sm(.032, .026, d)); c.dark(sm(.012, 0, np.abs(d - .036)), .75)
    m = sm(.60, .70, c.noise(5, 4, 31)) * sm(1.7, 1.45, z); c.over(rgb('#451410'), m * .75)          # molho e sangue velho
@painter
def pano(c, col='#cfc3a0', seed=0): PAINT['cloth'](c, col=col, col2='#7d6c50', folds=5, amp=.03, seed=seed, fray=False, k=.35); c.dark(sm(.80, .55, c.v) * c.noise(10, 3, 4), .5)
@painter
def bota(c, seed=0, dobra=False): PAINT['leather'](c, col='#2e1a12' if not dobra else '#8a5a30', seed=seed, folds=0 if dobra else 4); c.dark(sm(.28, .05, c.z), .5); c.over(rgb('#54432e') * (.6 + .6 * c.noise(18))[:, None], sm(.26, .10, c.z + .1 * c.noise(9)) * .7)
@painter
def peruca_(c, cachos=0):
    w = np.sin(c.t * 6.28 * 9 + c.streak(8, 3) * 7) * .5 + .5 if not cachos else np.sin(c.t * 6.28 * cachos + c.u * 6.28) * .5 + .5
    c.col(rgb('#4a4438'), rgb('#cfc4a6'), sm(.2, .8, w * .6 + .4 * c.noise(18))); c.H += .02 * w; c.mul(.6 + .8 * c.streak(44, 8, 3, 3)); c.dark(sm(.56, .72, c.noise(9, 4, 5)), .6); blotch(c, 18, .5, 7)
@painter
def pena(c): b = np.abs(c.u - .5) * 2; r = np.sin((c.t * 60 + b * 14)) * .5 + .5; c.col(rgb('#12201f'), rgb('#5f8276'), sm(.2, .9, r * .5 + .5 * c.noise(20))); c.dark(sm(.62, .75, c.noise(15, 3, 2)), .7); c.over(rgb('#c0ad84'), sm(.09, .04, b)); c.over(rgb('#7a4a22'), sm(.6, 1, c.v) * .5)
@painter
def haste(c): PAINT['wood'](c, col='#5a3a22', seed=3); d = np.abs((c.t * 7 + c.u) % 1 - .5); m = (np.abs(c.z - 1.1) < .22); c.over(rgb('#2a1a12') * (.7 + d)[:, None], m * .9); c.H += .006 * m * d
@painter
def lamina(c): PAINT['metal'](c, tint='#7d8480', rust=.42, seed=12, dents=1.2); e = np.abs(c.u * 4 % 1 - .5) * 2; c.mul(1 + .8 * sm(.75, 1., e)); c.over(rgb('#3a0c0c'), sm(.55, .7, c.noise(12, 4, 3)) * .7)
@painter
def farpa(c): c.col(rgb('#a07a4c'), rgb('#e0c08c'), c.noise(40))
@painter
def crina_(c): c.col(rgb('#0e0907'), rgb('#5a3f2c'), sm(.2, .9, c.v) * .6 + .4 * c.streak(60, 6)); c.mul(.5 + c.streak(70, 5, 3, 2)); c.over(rgb('#a88a5c'), sm(.75, 1, c.v) * .6); semAO(c)
@painter
def chifre(c): c.col(rgb('#2a1a10'), rgb('#a88a5a'), sm(.1, .9, c.v * .7 + .3 * c.noise(14))); c.mul(.7 + .6 * c.streak(30, 4)); c.over(rgb(OURO) * (.5 + c.noise(30))[:, None], np.maximum(sm(.86, .88, c.v), np.maximum(sm(.07, .05, c.v), sm(.03, .02, np.abs(c.v - .5)))))
@painter
def pata(c):
    PAINT['skin'](c, col='#9a6552', col2='#2e1a14', seed=6); n = c.streak(50, 8, 3, 8); c.over(rgb('#241610') * (.5 + n)[:, None], sm(.50, .66, c.noise(9, 3, 12)) * .75)
    if c.part.name.startswith('dedo'):       # unha escura na ponta
        a, b = c.part.v[0], c.part.v[-1]; q = c.p - b; c.over(rgb('#17100c') * (.8 + .6 * c.noise(30))[:, None], sm(.045, .030, np.linalg.norm(q, axis=1)) * .9)

# ================================================================== esqueleto
SH, EL, WR = V(.46, .02, 1.84), V(.70, .06, 1.40), V(.66, -.30, 1.10); SM = 1.75; PEGA = V(.66 - .043 * SM, -.30 - .1 * SM, 1.10)     # PEGA: centro do punho em repouso, eixo do cabo = z
lad = lambda s, p: tuple(V(-p[0], p[1], p[2])) if s == 'R' else tuple(p)
CORTE = 1.45                                                       # z de repouso em que a lança parte
bones = [('root', None, (0, 0, 0), (0, 0, .2)), ('hips', 'root', (0, .02, 1.05), (0, .02, 1.2)), ('chest', 'hips', (0, .04, 1.46), (0, .02, 1.9)), ('head', 'chest', (0, -.10, 2.02), (0, -.10, 2.4)),
         ('barriga', 'hips', (0, -.02, 1.30), (0, -.5, 1.22)), ('mandibula', 'head', (0, -.16, 2.10), (0, -.5, 2.05)), *[o for s, k in (('.R', -1), ('.L', 1)) for o in ossos_olho(s, (k * .094, -.392, 2.232), (k * .22, -1, 0))], ('papada', 'head', (0, -.26, 2.04), (0, -.33, 1.80)), ('presas', 'mandibula', (0, -.43, 2.05), (0, -.5, 2.25)),
         ('orelha.R', 'head', (-.20, -.12, 2.36), (-.36, -.08, 2.48)), ('orelha.L', 'head', (.20, -.12, 2.36), (.36, -.08, 2.48)), ('peruca', 'head', (0, -.14, 2.32), (0, -.14, 2.6)), ('pluma', 'peruca', (.17, -.06, 2.56), (.24, .16, 2.85)), ('rabicho', 'peruca', (0, .06, 2.30), (0, .14, 1.95)),
         ('crina', 'chest', (0, .22, 1.62), (0, .5, 1.8)), ('crina_h', 'head', (0, -.02, 2.32), (0, .1, 2.6)),
         ('x.hips', 'hips', (0, .03, 1.42), (0, .03, 1.5)), ('x.chest', 'chest', (0, .03, 1.42), (0, .03, 1.5)), ('x.barriga', 'barriga', (0, .03, 1.42), (0, .03, 1.5)), ('y.chest', 'chest', (0, .03, 1.60), (0, .03, 1.7)), ('trompa', 'hips', (.50, -.18, 1.12), (.55, -.2, .85))]
for s in 'RL':
    b = lambda n: n + '.' + s
    bones += [(b('arm'), 'chest', lad(s, SH), lad(s, EL)), (b('fore'), b('arm'), lad(s, EL), lad(s, WR)), (b('hand'), b('fore'), lad(s, WR), lad(s, PEGA)), (b('dedos'), b('hand'), lad(s, WR + V(0, -.09 * SM, 0)), lad(s, WR + V(-.09, -.09 * SM, 0))), (b('pontas'), b('dedos'), lad(s, WR + V(-.09, -.1 * SM, 0)), lad(s, WR + V(-.12, -.05 * SM, 0))),
              (b('x.arm'), b('arm'), lad(s, SH), lad(s, EL)), (b('x.fore'), b('fore'), lad(s, EL), lad(s, WR))]
    k = -1 if s == 'R' else 1; bones += [(b('thigh'), 'hips', (k * .24, .02, 1.01), (k * .25, -.01, .58)), (b('shin'), b('thigh'), (k * .25, -.01, .58), (k * .25, .02, .12)), (b('foot'), b('shin'), (k * .25, .02, .12), (k * .27, -.2, .03))]
    bones += [(b('aba_f'), 'hips', (k * .47, -.16, 1.02), (k * .5, -.25, .6)), (b('aba_t'), 'hips', (k * .24, .36, 1.02), (k * .26, .5, .4))]
bones += [('y.arm.L', 'arm.L', tuple(SH), tuple(EL)), ('lanca', 'hand.R', lad('R', PEGA), lad('R', PEGA + V(0, 0, .3))), ('lanca_p', 'hand.R', lad('R', V(PEGA[0], PEGA[1], CORTE)), lad('R', V(PEGA[0], PEGA[1], 2.8))), ('fita', 'lanca_p', lad('R', V(PEGA[0], PEGA[1], 2.20)), lad('R', V(PEGA[0], PEGA[1] + .05, 1.9))), ('trompa_m', 'hand.L', tuple(PEGA), tuple(PEGA + V(0, 0, .2)))]
E = Esq(bones)

# ================================================================== modelo
ZP = np.array([.92, 1.02, 1.12, 1.25, 1.40, 1.56, 1.72, 1.86, 1.96, 2.04]); RX = np.array([.36, .44, .515, .565, .555, .52, .495, .42, .29, .20]); RY = np.array([.30, .38, .475, .545, .515, .43, .365, .30, .235, .19]); CY = np.array([.02, -.03, -.10, -.165, -.14, -.065, .0, .02, -.02, -.06])
perf = lambda z, o=0.: (np.interp(z, ZP, RX) + o, np.interp(z, ZP, RY) + o, np.interp(z, ZP, CY))
def pesoT(pre=''):
    def f(v):
        z = v[2]; t = float(sm(1.26, 1.60, z)); b = float(np.clip((-v[1] - .10) / .42, 0, 1) * sm(.96, 1.16, z) * sm(1.70, 1.42, z)) * .9; q = 'hips' if t < .5 else 'chest'
        if b > .08: return {pre + 'barriga': b, pre + q: 1 - b}
        return {pre + 'hips': 1 - t, pre + 'chest': t} if 0 < t < 1 else {pre + q: 1.}
    return f
def parts():
    P = []; H = 'head'; add = P.append
    # ---------------- tronco nu e camadas
    add(weigh(loft('tronco', [((0, perf(z)[2], z), perf(z)[0], perf(z)[1], (0, 0, 1)) for z in ZP], n=14, paint='ventre', res=.62, lv=1.1), pesoT()))
    add(loft('fundilho', [((0, .04, .77), 0, 0), ((0, .04, .84), .23, .23, (0, 0, 1)), ((0, .01, .985), .425, .375, (0, 0, 1))], n=10, bone='hips', paint='pano', seed=12, res=.6))
    add(weigh(loft('colete', [((0, perf(z)[2], z), *perf(z, .018)[:2], (0, 0, 1)) for z in (1.0, 1.10, 1.22, 1.36, 1.52, 1.68, 1.82, 1.93)], n=10, arc=(.24, .76), paint='colete_', res=1.25, lv=1.25), pesoT('x.')))
    def lapela(p):
        if p[1] < -.05: k = min(1, (-p[1] - .05) / .3) * float(sm(1.45, 1.75, p[2])); p[0] *= 1 + .05 * k; p[1] -= .03 * k
        return p
    add(weigh(loft('casaca', [((0, perf(z)[2] + .01, z), *perf(z, .042)[:2], (0, 0, 1)) for z in (1.00, 1.14, 1.32, 1.52, 1.72, 1.87, 1.95)], n=12, arc=(-.375, .375), paint='casaca', two=True, deform=lapela, res=.85, seed=2, w=.06), pesoT('x.')))
    add(loft('gola', [((0, -.02, 1.90), .33, .27, (0, -.1, 1)), ((0, .0, 2.0), .285, .255, (0, -.1, 1)), ((0, .04, 2.12), .33, .30, (0, -.1, 1))], n=10, arc=(-.32, .32), bone='x.chest', paint='casaca', two=True, seed=4, barra=False, folds=0, res=1.0))
    add(loft('lenco', [((0, -.22, 1.74), .05, .05), ((0, -.34, 1.80), .13, .06), ((0, -.33, 1.90), .15, .08), ((0, -.27, 1.98), .19, .14)], n=8, bone='x.chest', paint='cloth', col='#c8bd9c', folds=7, amp=.05, res=1.0))
    # o que sobra na fase 2: gola arrancada e trapo da manga esquerda
    add(loft('gola2', [((0, .0, 1.88), .40, .30, (0, 0, 1)), ((0, .0, 1.99), .31, .26, (0, 0, 1)), ((0, .03, 2.07), .32, .28, (0, 0, 1))], n=9, arc=(-.40, .22), bone='y.chest', paint='casaca', two=True, seed=6, folds=0, rasgo=True, res=.8, deform=lambda p: p + V(0, 0, -.05 * math.sin(math.atan2(p[0], p[1]) * 5) * (p[2] < 1.93))))
    add(loft('trapo', [(SH + V(.13, .02, -.36), .19, .19), (SH + V(.10, .02, -.16), .20, .20), (SH + V(-.02, .01, .06), .17, .19)], n=9, bone='y.arm.L', paint='casaca', beira=False, two=True, rasgo=True, seed=7, res=.7, deform=lambda p: p + V(0, 0, .07 * math.sin(math.atan2(p[0] - .5, p[1]) * 4) * (p[2] < 1.55))))
    # cinto e fivela de javali
    add(loft('cinto', [((0, perf(z)[2], z), *perf(z, .055)[:2], (0, 0, 1)) for z in (.985, 1.075)], n=16, bone='hips', paint='leather', lv=.6, col='#2e1c14', riv=([i / 18 for i in range(18)], [.5], .013), res=.9))
    add(lathe('fivela', [(.105, 0), (.10, .025), (.06, .042), (0, .046)], at=(0, -.462, 1.03), R=eul(83, 0, 0), n=9, bone='hips', paint='ouro', seed=3, res=1.3))
    for k in (-1, 1): add(loft('fiv' + 'RL'[k > 0], [((k * .03, -.50, .99), .016, .016), ((k * .075, -.52, 1.01), .014, .014), ((k * .085, -.525, 1.07), 0, 0)], n=4, bone='hips', paint='bone', res=1.2))
    # abas da casaca, com mola
    def aba(n, a0, a1, z0, z1, fl, bone, seed, nc=4, nr=4, pont=0.):
        rows = []
        for i in range(nr + 1):
            t = i / nr; z = z0 + (z1 - z0) * t; row = []; rx, ry, cy = perf(1.04, .06)
            for j in range(nc + 1): q = j / nc; a = rad(a0 + (a1 - a0) * q); f = 1 + fl * (1 - t) ** 1.3 + .05 * math.sin(q * 9 + seed) * (1 - t); zz = z + (1 - t) ** 3 * (.05 * math.sin(j * 2.6 + seed) - pont * (1 - abs(q - .5) * 2)); row.append((math.sin(a) * rx * f, cy - math.cos(a) * ry * f, zz))
            rows.append(row)
        g = grid(n, rows, paint='casaca', two=True, seed=seed, barra=True, folds=2, rasgo=True, res=.85, w=.04); g.bones = [({'hips': 1.} if i == nr else {'hips': .45, bone: .55} if i == nr - 1 else {bone: 1.}) for i in range(nr + 1) for j in range(nc + 1)]; return g
    for s, k in (('.R', -1), ('.L', 1)): add(aba('aba_f' + s, k * 52, k * 104, .60, 1.05, .20, 'aba_f' + s, 3 + k, pont=.10)); add(aba('aba_t' + s, k * 100, k * 177, .34, 1.05, .30, 'aba_t' + s, 8 + k, pont=.16))
    # ---------------- cabeça
    def cara(p):
        x = abs(p[0]); f = max(0, -p[1] - .24) / .2; g = lambda x0, z0, r: math.exp(-(((x - x0) / r) ** 2 + ((p[2] - z0) / (r * .8)) ** 2)); p[1] += f * (.050 * g(.095, 2.232, .055) - .045 * g(.075, 2.30, .06) - .02 * g(.15, 2.13, .07)); p[0] *= 1 + .06 * g(.24, 2.12, .09); return p
    add(loft('cranio', adensa([((0, -.15, 1.97), .17, .15, (0, 0, 1)), ((0, -.185, 2.05), .235, .20, (0, 0, 1)), ((0, -.205, 2.13), .26, .228, (0, 0, 1)), ((0, -.21, 2.20), .25, .23, (0, 0, 1)), ((0, -.21, 2.255), .24, .228, (0, 0, 1)), ((0, -.205, 2.31), .228, .222, (0, 0, 1)), ((0, -.18, 2.385), .19, .19, (0, 0, 1)), ((0, -.15, 2.445), .11, .12, (0, 0, 1)), ((0, -.14, 2.465), 0, 0)], 1, 6), n=22, bone=H, paint='pele', deform=cara, res=2.0, angle=65, lv=1.15))
    add(loft('focinho', adensa([((0, -.33, 2.175), .150, .135, (0, -1, -.12)), ((0, -.43, 2.165), .122, .112, (0, -1, -.12)), ((0, -.53, 2.148), .100, .094, (0, -1, -.1)), ((0, -.592, 2.138), .098, .088, (0, -1, 0)), ((0, -.622, 2.137), .114, .100, (0, -1, .08)), ((0, -.642, 2.139), .102, .088, (0, -1, .1))], 0, 3), n=12, bone=H, paint='focinho', front=(0, 0, 1), res=2.3, angle=50))
    add(plate('disco', [(.103 * math.sin(rad(i * 30 + 15)), .089 * math.cos(rad(i * 30 + 15))) for i in range(12)], 0, at=(0, -.6425, 2.139), R=eul(-6, 0, 0), bone=H, paint='disco', res=2.6))
    add(loft('queixo', [((0, -.14, 2.03), .20, .10, (0, -1, 0)), ((0, -.28, 2.015), .195, .098, (0, -1, 0)), ((0, -.40, 2.02), .155, .078, (0, -1, .1)), ((0, -.50, 2.035), .105, .052, (0, -1, .15)), ((0, -.55, 2.045), .06, .03, (0, -1, .2)), ((0, -.565, 2.05), 0, 0)], n=10, bone=[{H: .6, 'mandibula': .4}] + ['mandibula'] * 5, paint='queixo', front=(0, 0, 1), res=1.6))
    add(loft('boca', [((0, -.20, 2.09), .13, .05, (0, -1, 0)), ((0, -.42, 2.082), .105, .035, (0, -1, 0)), ((0, -.55, 2.075), .07, .02, (0, -1, 0)), ((0, -.56, 2.075), 0, 0)], n=8, bone=H, paint='goela', front=(0, 0, 1), res=.9))
    add(loft('lingua', [((0, -.24, 2.085), .06, .02, (0, -1, 0)), ((0, -.42, 2.095), .055, .018, (0, -1, 0)), ((0, -.51, 2.092), 0, 0)], n=6, bone='mandibula', paint='skin', col='#8a3a3a', front=(0, 0, 1), res=.9))
    def arcada(nome, bone, y0, z0, h, w, m): a = np.linspace(-80, 80, 9); return grid(nome, [[(math.sin(rad(q)) * w, y0 - math.cos(rad(q)) * .10, z0 + h * t) for q in a] for t in (0, 1)], bone=bone, paint='dentes', two=True, res=1.6, n=m)
    add(arcada('dentes_b', 'mandibula', -.425, 2.062, .042, .105, 9)); add(arcada('dentes_c', H, -.435, 2.09, -.04, .098, 8))
    for s, k in (('.R', -1), ('.L', 1)):
        j = 1. if k > 0 else 1.12
        add(loft('presa' + s, [((k * .100, -.405, 2.035), .036, .036), ((k * .150, -.475, 2.065), .039, .039), ((k * .190, -.52, 2.135), .035, .035), ((k * .198 * j, -.535, 2.215), .027, .027), ((k * .180, -.53, 2.285 * j ** .25), .016, .016), ((k * .150, -.515, 2.335 * j ** .25), 0, 0)], n=7, bone='presas', paint='presa', res=1.8, front=(0, -1, 0)))
        add(loft('presinha' + s, [((k * .085, -.50, 2.10), .02, .02), ((k * .118, -.555, 2.10), .018, .018), ((k * .132, -.575, 2.155), 0, 0)], n=5, bone=H, paint='presa', res=1.6, front=(0, -1, 0)))
        o = [(0, -.055), (.07, -.06), (.16, -.02), (.245, .085), (.15, .085), (.06, .068), (0, .045)]; o = o if k > 0 else [(0, -.055), (.07, -.06), (.12, -.045), (.13, .0), (.17, .005), (.225, .075), (.15, .08), (.06, .068), (0, .045)]
        add(plate('orelha' + s, [(k * a, b) for a, b in o], .016, at=(k * .19, -.12, 2.35), R=eul(-12, 0, k * 14) @ eul(0, -k * 26, 0), bone='orelha' + s, paint='pelo', seed=5, sem=False, res=1.5, bend=lambda p: V(p[0], p[1] - .05 * math.sin(abs(p[0]) * 9), p[2])))
        # olho direito ainda de gente, pequeno e pálido; o esquerdo já é do bicho
        r = .031 if k < 0 else .039; at = (k * .094, -.392, 2.232); d = (k * .22, -1, .0)
        add(eye('olho' + s, at, d, r, 'olho' + s, ['#c9d6b8', '#46584a'] if k < 0 else ['#ffb52e', '#a82c06'], slit=0. if k < 0 else .7, n=9)); add(lid('palp' + s, at, d, r * 1.05, 'palp' + s, 'pele', tilt=k * 20, cut=.30, n=6)); add(lid('olheira' + s, at, (d[0], d[1], -.1), r * 1.04, 'palpi' + s, 'pele', tilt=180 + k * -6, cut=.52, n=6))
        for i, (a, z, l) in enumerate(((66, 2.17, .15), (74, 2.09, .17), (88, 2.02, .15), (60, 2.03, .11))):       # suíças de cerda
            c = V(k * math.sin(rad(a)) * .245, -.20 - math.cos(rad(a)) * .21, z); add(plate(f'suica{i}{s}', [(-.045, .045), (.045, .05), (.055, -.02), (.03, -l * .7), (.012, -l * .45), (-.01, -l), (-.028, -l * .5), (-.05, -.03)], 0, at=tuple(c), R=eul(0, 0, k * a) @ eul(-20, k * 14, 0), bone=H, paint='crina_', two=True, res=1.0))
    add(loft('papada', [((0, -.31, 1.79), 0, 0), ((0, -.335, 1.815), .10, .085, (0, 0, 1)), ((0, -.355, 1.875), .178, .145, (0, 0, 1)), ((0, -.335, 1.95), .205, .165, (0, 0, 1)), ((0, -.29, 2.03), .195, .15, (0, 0, 1))], n=12, bone=['papada', 'papada', {'papada': .8, 'mandibula': .2}, {'papada': .45, 'mandibula': .55}, 'mandibula'], paint='queixo', res=1.4))
    # peruca, chapéu de caça e pluma murcha
    add(loft('peruca', [((0, -.13, 2.20), .262, .20, (0, .35, 1)), ((0, -.14, 2.32), .262, .225, (0, .2, 1)), ((0, -.14, 2.43), .235, .225, (0, 0, 1)), ((0, -.13, 2.52), .15, .16, (0, 0, 1)), ((0, -.12, 2.55), 0, 0)], n=12, bone='peruca', paint='peruca_', res=1.0, lv=1.4, deform=lambda p: p + V(0, .11 * float(sm(2.36, 2.24, p[2])) * (p[1] < -.15), 0)))
    for k in (-1, 1):
        for i, (z, y, r) in enumerate(((2.265, -.17, .056), (2.155, -.13, .050))): add(loft(f'cacho{k}{i}', [((k * .275, y - .11, z), 0, 0), ((k * .278, y - .10, z), r * .8, r * .8), ((k * .285, y, z), r, r), ((k * .278, y + .10, z), r * .8, r * .8), ((k * .275, y + .11, z), 0, 0)], n=7, bone='peruca', paint='peruca_', cachos=7, front=(0, 0, 1), res=1.1, lv=1.4))
    add(loft('rabicho', [((0, .20, 1.80), 0, 0), ((0, .195, 1.88), .04, .035), ((0, .17, 2.05), .058, .05), ((0, .115, 2.20), .045, .04), ((0, .05, 2.29), .06, .05)], n=6, bone='rabicho', paint='peruca_', res=.9)); add(plate('laco_p', [(-.10, .05), (-.02, .012), (.02, .012), (.10, .05), (.10, -.05), (.02, -.012), (-.02, -.012), (-.10, -.05)], .012, at=(0, .15, 2.22), R=eul(0, 0, 180), bone='rabicho', paint='cloth', col='#22181c'))
    def aba3(p): a = math.atan2(p[0], -p[1] - .14); r = math.hypot(p[0], p[1] + .14); t = max(0, r - .17) / .15; p[2] += t * (.065 + .075 * math.cos(3 * a)); k = 1 - .16 * t * max(0, math.cos(3 * a)); p[0] *= k; p[1] = -.14 + (p[1] + .14) * k; return p
    hat = lathe('chapeu', [(.33, .012), (.25, .0), (.178, .005), (.172, .07), (.145, .125), (.07, .15), (0, .152)], n=12, bone='peruca', paint='casaca', two=True, beira=False, barra=True, folds=0, seed=14, res=.95, w=.035); hat.v = np.array([aba3(V(p[0], p[1] - .14, p[2])) for p in hat.v]); M = eul(-7, 9, 0); hat.v = (hat.v - V(0, -.14, 0)) @ M.T + V(.015, -.13, 2.455); add(hat)
    pl = [(0, 0, 0), (.02, .06, .11), (.05, .15, .19), (.09, .27, .20), (.12, .38, .13), (.13, .45, .01), (.13, .47, -.10)]; ws = (.02, .07, .10, .11, .10, .07, .015)
    add(grid('pluma', [[(.17 + p[0] + w * q * .8, -.08 + p[1] + .03 * abs(q), 2.55 + p[2] + w * q * .55 - .02 * abs(q)) for q in (-1, 0, 1)] for p, w in zip(pl, ws)], bone='pluma', paint='pena', two=True, res=1.1))
    # ---------------- cerdas (aparecem na fase 2)
    def tufo(n, at, R, h, w, bone, k=5):
        o = [(-w, 0)]
        for i in range(k): x = -w + 2 * w * (i + .5) / k; o += [(x + .012, h * (.72 + .28 * math.sin(i * 2.4 + h * 9))), (x + w / k, h * .34)]
        o[-1] = (w, 0); return plate(n, o, 0, at=at, R=R, bone=bone, paint='crina_', two=True, res=.8)
    for i, (y, z, h, t) in enumerate(((.10, 2.02, .24, 40), (.20, 1.93, .28, 52), (.28, 1.82, .30, 62), (.33, 1.70, .28, 72), (.345, 1.57, .24, 80), (.34, 1.44, .20, 88))): add(tufo(f'crina{i}', (0, y, z), eul(-t, 0, 0) @ eul(0, 0, 90), h, .11, 'crina')); add(tufo(f'crinb{i}', (0, y - .01, z), eul(-t, 0, 0), h * .8, .13, 'crina', 6))
    for i, (y, z, h, t) in enumerate(((-.30, 2.40, .13, -12), (-.20, 2.45, .19, 4), (-.08, 2.44, .23, 22), (.02, 2.36, .24, 42), (.06, 2.24, .22, 62))): add(tufo(f'crih{i}', (0, y, z - .02), eul(-t, 0, 0) @ eul(0, 0, 90), h, .085, 'crina_h', 4)); add(tufo(f'crig{i}', (0, y, z - .02), eul(-t, 0, 0), h * .75, .08, 'crina_h', 4))
    # ---------------- braços, mangas, mãos
    for s, k in (('.R', -1), ('.L', 1)):
        q = lambda x, y, z: V(k * x, y, z); A, F, XA, XF = 'arm' + s, 'fore' + s, 'x.arm' + s, 'x.fore' + s
        add(loft('braco' + s, [(q(.26, .03, 1.80), .12, .13), (q(.42, .03, 1.86), .175, .18), (q(.55, .04, 1.74), .172, .178), (q(.64, .05, 1.56), .138, .145), (q(.70, .06, 1.40), .118, .122), (q(.695, -.06, 1.30), .138, .135), (q(.678, -.215, 1.165), .122, .118), (q(.660, -.345, 1.085), .078, .070)], n=9, bone=[{'chest': .7, A: .3}, {A: .8, 'chest': .2}, A, A, {A: .5, F: .5}, F, F, 'hand' + s], paint='pelo', seed=3 + k, res=.62, lv=.8))
        add(loft('manga' + s, [(q(.30, .03, 1.86), .15, .16), (q(.44, .03, 1.90), .215, .22), (q(.575, .04, 1.75), .212, .215), (q(.665, .05, 1.56), .172, .178), (q(.72, .06, 1.40), .152, .155), (q(.71, -.05, 1.295), .165, .162), (q(.70, -.13, 1.235), .162, .158)], n=9, bone=[{'x.chest': .6, XA: .4}, {XA: .8, 'x.chest': .2}, XA, XA, {XA: .5, XF: .5}, XF, XF], paint='casaca', beira=False, folds=3, seed=20 + k, res=.72))
        add(loft('punhoc' + s, [(q(.698, -.10, 1.258), .175, .170), (q(.69, -.155, 1.215), .212, .205), (q(.675, -.245, 1.14), .200, .192), (q(.68, -.20, 1.175), .15, .145)], n=10, bone=XF, paint='punho_', res=.85))
        add(loft('renda' + s, [(q(.668, -.262, 1.128), .10, .095), (q(.655, -.315, 1.085), .182, .175)], n=9, bone=XF, paint='renda_', two=True, res=.9, lv=1.6))
        add(loft('dragona' + s, [(q(.60, .03, 1.80), .20, .21, (k * .55, 0, 1)), (q(.565, .03, 1.875), .215, .225, (k * .55, 0, 1)), (q(.515, .03, 1.945), .16, .17, (k * .55, 0, 1)), (q(.49, .03, 1.975), 0, 0)], n=10, bone={XA: .6, 'x.chest': .4}, paint='ouro', seed=30, res=.9)); add(loft('franja' + s, [(q(.655, .035, 1.70), .235, .245, (k * .55, 0, 1)), (q(.60, .03, 1.80), .205, .215, (k * .55, 0, 1))], n=12, bone={XA: .75, 'x.chest': .25}, paint='cloth', col='#a8842f', col2='#2a1c08', folds=22, amp=.05, two=True, res=.8))
        S_n = s[1]; ps, _ = mao_viva(S_n, tuple(q(*WR)), (0, -1, 0), (-k, 0, 0), 'pata', SM, (82, 98), 'hand')
        for p in ps:
            if p.name.startswith('polegar'): p.bones = [{'hand.' + S_n: 1.} for _ in p.v]
            P.append(p)
        # ---------------- pernas e botas
        T, C, B = 'thigh' + s, 'shin' + s, 'foot' + s
        add(loft('calcao' + s, [(q(.25, -.01, .56), .145, .155), (q(.255, -.01, .70), .185, .195), (q(.245, .0, .86), .215, .225), (q(.205, .02, 1.02), .215, .235)], n=9, bone=[{T: .5, C: .5}, T, T, {T: .5, 'hips': .5}], paint='pano', seed=4 + k, res=.8, lv=1.15))
        add(loft('cano' + s, [(q(.25, .025, .10), .108, .118), (q(.25, .025, .24), .112, .122), (q(.25, .015, .42), .148, .155), (q(.25, -.005, .565), .158, .165)], n=8, bone=C, paint='bota', seed=5, res=.8, lv=.5)); add(loft('dobra' + s, [(q(.25, .0, .47), .195, .20), (q(.25, -.005, .56), .185, .19), (q(.25, -.01, .61), .172, .18), (q(.25, -.01, .59), .14, .15)], n=9, bone={C: .8, T: .2}, paint='bota', dobra=True, seed=8, res=.75, lv=.95))
        add(loft('pe' + s, [(q(.29, -.36, .055), 0, 0), (q(.288, -.34, .065), .075, .05, (0, 1, 0)), (q(.275, -.23, .085), .125, .078, (0, 1, 0)), (q(.262, -.08, .115), .118, .105, (0, 1, 0)), (q(.25, .06, .095), .105, .090, (0, 1, 0)), (q(.25, .13, .08), 0, 0)], n=9, bone=B, paint='bota', seed=6, front=(0, 0, 1), res=.95, lv=.55))
        add(plate('espora' + s, [(-.02, -.012), (.02, -.012), (.02, .03), (.0, .075), (-.02, .03)], .02, at=tuple(q(.25, .15, .12)), R=eul(75, 0, 0), bone=B, paint='ouro', res=.9))
    # ---------------- lança de javali, em duas metades
    gx, gy = -PEGA[0], PEGA[1]; g = lambda z, dx=0., dy=0.: (gx + dx, gy + dy, z)
    add(loft('haste_b', [(g(.13), 0, 0), (g(.15), .034, .034), (g(.24), .032, .032), (g(.8), .028, .028), (g(CORTE - .02), .029, .029), (g(CORTE + .03), .02, .02)], n=6, bone='lanca', paint='haste', res=.9, lv=.75))
    add(loft('haste_c', [(g(CORTE - .03), .02, .02), (g(CORTE + .02), .029, .029), (g(1.9), .028, .028), (g(2.18), .029, .029)], n=6, bone='lanca_p', paint='haste', res=.9, lv=.75))
    for i in range(4): a = i * 1.7 + .4; dx, dy = .012 * math.cos(a), .012 * math.sin(a); add(loft(f'farpa_b{i}', [(g(CORTE - .02, dx, dy), .013, .013), (g(CORTE + .10 + .05 * (i % 2), dx * 1.2, dy * 1.2), 0, 0)], n=3, bone='lanca', paint='farpa', res=.9)); add(loft(f'farpa_c{i}', [(g(CORTE + .02, dx, dy), .013, .013), (g(CORTE - .09 - .05 * (i % 2), dx * 1.2, dy * 1.2), 0, 0)], n=3, bone='lanca_p', paint='farpa', res=.9))
    add(loft('alvado', [(g(2.12), .036, .036), (g(2.24), .046, .046), (g(2.34), .040, .032)], n=6, bone='lanca_p', paint='ouro', seed=8, res=1.1))
    for k in (-1, 1): add(loft('cruz' + 'RL'[k > 0], [(g(2.24), .022, .022, (k, 0, .1)), (g(2.235, k * .12), .020, .020, (k, 0, .2)), (g(2.27, k * .19), .017, .017, (k * .5, 0, 1)), (g(2.34, k * .20), 0, 0)], n=5, bone='lanca_p', paint='ouro', seed=9, res=1.1, front=(0, -1, 0)))
    add(loft('folha', [(g(2.30), .035, .026), (g(2.40), .092, .024), (g(2.52), .098, .022), (g(2.72), .058, .016), (g(2.90), 0, 0)], n=4, bone='lanca_p', paint='lamina', angle=20, res=1.4))
    add(grid('fita', [[g(z, w * .9, .04 + .02 * math.sin(z * 9)) for w in (-.05, .05)] for z in (1.82, 1.94, 2.06, 2.18)], bone='fita', paint='cloth', col='#7a2026', folds=2, two=True, res=.8)); P[-1].bones = [{'fita': 1.} if i < 6 else {'lanca_p': 1.} for i in range(8)]
    # ---------------- trompa: na cintura e na mão
    def trompa(n, o, M, bone): c = lambda a: V(*o) + M @ V(.24 - .24 * math.cos(rad(a)), 0, .24 * math.sin(rad(a))); add(loft(n, [(c(a), r, r) for a, r in ((-72, .017), (-60, .015), (-30, .026), (5, .037), (35, .050), (58, .066), (66, .078))] + [(c(64), .055, .055), (c(40), 0, 0)], n=7, bone=bone, paint='chifre', res=1.1, front=(0, -1, 0)))
    trompa('trompa', (.60, -.24, .93), eul(18, 0, -30) @ eul(0, 160, 0), 'trompa'); trompa('trompa_m', tuple(PEGA), eul(0, 0, 90), 'trompa_m')
    add(loft('cordao', [((.52, -.20, 1.10), .012, .012), ((.58, -.235, 1.0), .012, .012)], n=4, bone='trompa', paint='leather', col='#5a2a1c'))
    # ---------------- caretas
    for p in acha(P, 'palp*', 'olheira*'): p.ao = .55
    cr, qx = acha(P, 'cranio'), acha(P, 'queixo'); fo = acha(P, 'focinho', 'disco', 'presinha*'); rec = lambda y: float(sm(-.33, -.60, y))
    for s, k in (('.R', -1), ('.L', 1)):
        campo(cr, 'sob_d' + s, (k * .055, -.41, 2.298), (.048, .12, .040), (0, -.006, .034)); campo(cr, 'sob_f' + s, (k * .140, -.38, 2.292), (.050, .12, .042), (0, -.004, .032)); campo(cr, 'franze', (k * .052, -.42, 2.292), (.048, .12, .038), (-k * .016, -.026, -.019))
        campo(cr, 'sorri' + s, (k * .19, -.34, 2.13), (.075, .13, .065), (k * .012, -.026, .034)); campo(cr, 'bochecha', (k * .21, -.31, 2.09), (.09, .15, .08), (k * .040, -.026, 0))
        campo(fo, 'nojo' + s, (k * .06, -.56, 2.14), (.12, .22, .3), lambda v: (0, .012 * rec(v[1]), .040 * rec(v[1])))
    campo(fo, 'ruga', (0, -.5, 2.14), (9, 9, 9), lambda v: (v[0] * .10 * rec(v[1]), .060 * rec(v[1]), (.016 * math.sin((v[1] + .33) * 74) if v[2] > 2.15 and v[1] > -.59 else 0) + .014 * rec(v[1]))); campo(fo, 'narina', (0, -.62, 2.139), (.3, .035, .3), lambda v: (v[0] * .20, 0, (v[2] - 2.139) * .24))
    campo(qx, 'largo', (0, -.44, 2.04), (.3, .14, .2), lambda v: (v[0] * .24, .012, 0)); campo(qx, 'bico', (0, -.50, 2.04), (.3, .13, .2), lambda v: (-v[0] * .28, -.034, .006)); 
    for s, k in (('.R', -1), ('.L', 1)): campo(qx, 'sorri' + s, (k * .165, -.36, 2.07), (.075, .13, .07), (k * .022, .004, .046)); campo(qx, 'triste' + s, (k * .165, -.36, 2.07), (.075, .13, .07), (-k * .008, -.010, -.040))
    campo(qx, 'lab_i', (0, -.53, 2.05), (.12, .08, .1), (0, -.014, -.022))
    return P

# ================================================================== animação: solucionador
def _p0(a, b, c): h, k, f = E.b[a][1], E.b[b][1], E.b[c][1]; u = (f - h) / np.linalg.norm(f - h); p = (k - h) - u * ((k - h) @ u); return tuple(p / np.linalg.norm(p))
BR = {s: ('arm.' + s, 'fore.' + s, 'hand.' + s) for s in 'RL'}; POL0 = {s: _p0(*BR[s]) for s in 'RL'}; G0 = {s: V(*lad(s, PEGA)) - V(*lad(s, WR)) for s in 'RL'}; ALC = np.linalg.norm(EL - SH) + np.linalg.norm(WR - EL)
gira = lambda a, b: np.array(Vector(a).rotation_difference(Vector(b)).to_matrix()); uni = lambda v: v / (np.linalg.norm(v) + 1e-9); Z = V(0, 0, 1)
def mistura(A, B, w): return np.array(Matrix(A.tolist()).to_quaternion().slerp(Matrix(B.tolist()).to_quaternion(), float(w)).to_matrix())
G1 = dict(hips=(3, 0, -6), chest=(5, 0, -18), hW=(5, 0, 0), mR=(-.50, -.36, 1.22), aR=(.46, -.84, -.17), sL=(.58, 0, 0), wL=(1, 0, 0), mL=(.55, -.60, 1.25), aL=(0, 0, 0), gR=(0, 0, 0), gL=(0, 0, 0), rR=(0, 0, 0), rL=(0, 0, 0), pR=(-.8, .6, -.4), pL=(.8, .3, -.7), cR=(0, 0, 0), mandibula=(3, 0, 0))
G2 = dict(hips=(40, 0, 0), chest=(26, 0, 0), hW=(4, 0, 0), mR=(-.62, -.74, .21), aR=(0, 0, 0), sL=(0, 0, 0), wL=(0, 0, 0), mL=(.62, -.74, .21), aL=(0, 0, 0), gR=(.12, 0, 0), gL=(.12, 0, 0), rR=(0, 0, 0), rL=(0, 0, 0), pR=(-1, .5, .1), pL=(1, .5, .1), cR=(0, 0, 0), mandibula=(8, 0, 0))
R1, R2 = (0, .04, -.07), (0, .34, -.37); P1 = {'foot.R': ((-.08, .17), -28), 'foot.L': ((.05, -.17), 14)}; P2 = {'foot.R': ((-.14, .30), -30), 'foot.L': ((.14, .22), 30)}; KN = {'R': (-.42, -1, 0), 'L': (.42, -1, 0)}
REF = {1: E.fk({k: v for k, v in G1.items() if k in E.b}, R1), 2: E.fk({k: v for k, v in G2.items() if k in E.b}, R2)}; RZ = {1: V(*R1), 2: V(*R2)}
BC, BE, L1, L2 = V(0, -.15, 1.30), V(.56, .54, .44), np.linalg.norm(EL - SH), np.linalg.norm(WR - EL)
def pancada_(P, Q, X, folga):
    """quanto cada ponto entra no elipsoide da barriga (0 = fora)"""
    M = Q['barriga']; return np.maximum(0, 1 - np.linalg.norm((X - P['barriga'] - M @ (BC - E.b['barriga'][1])) @ M / (BE + folga), axis=-1))
def afasta(P, Q, X, folga):
    """empurra a mão para fora da barriga"""
    M = Q['barriga']; c = P['barriga'] + M @ (BC - E.b['barriga'][1]); q = (X - c) @ M / (BE + folga); d = np.linalg.norm(q); return X if d >= 1 else c + M @ (q / (d + 1e-9) * (BE + folga))
def cotovelo(P, Q, S0, W, pol):
    """gira o cotovelo em volta da linha ombro-mão até o braço contornar a barriga (média suave: não pula entre quadros)"""
    D = W - S0; d = np.linalg.norm(D) + 1e-9; u = D / d; d = min(max(d, abs(L1 - L2) + .004), (L1 + L2) * .998); pl = uni(pol - u * (pol @ u)); n = np.cross(u, pl)
    co = min(1, max(-1, (L1 * L1 + d * d - L2 * L2) / (2 * L1 * d))); si = math.sqrt(1 - co * co); th = np.linspace(-1.9, 1.9, 39)[:, None]; di = pl * np.cos(th) + n * np.sin(th)
    K = S0 + u * L1 * co + di * L1 * si; F = S0 + u * d; c = .05 * th[:, 0] ** 2
    for X, k in ((S0 + (K - S0) * .65, .8), (K, 1.), (K + (F - K) * .35, 1.), (K + (F - K) * .7, 1.)): c = c + 30 * k * pancada_(P, Q, X, .09) ** 2
    w = np.exp(-(c - c.min()) / .02); a = float((w * th[:, 0]).sum() / w.sum()); return pl * math.cos(a) + n * math.sin(a)
def resolve(p, r, fase=1):
    p = dict(p); r = V(*r); G = G1 if fase == 1 else G2; q = {k: V(*p.pop(k, G[k])) for k in G if k not in E.b}; P, Q = E.fk(p, r); p['head'] = Q['chest'].T @ rot3(tuple(q['hW']))
    P0, Q0 = REF[fase][0]['chest'], REF[fase][1]['chest']; w = q['cR'][0]; dr = r - RZ[fase]
    no = lambda m: (m + dr) * (1 - w) + (P['chest'] + Q['chest'] @ Q0.T @ (m - P0)) * w; di = lambda a: uni(a * (1 - w) + Q['chest'] @ Q0.T @ a * w)
    def braco(s, alvo, eixo, rl, pol, eixo2=None, w2=0.):
        a, b, c = BR[s]; ori = np.eye(3); p[c] = np.eye(3); PP, QQ = E.fk(p, r); fora = afasta(PP, QQ, alvo, .07); alvo = fora * (1 - w2) + alvo * w2
        for _ in range(4):
            W = alvo - ori @ G0[s]; E.ik(p, r, a, b, c, W, tuple(cotovelo(PP, QQ, PP[a], W, V(*pol))), polo0=POL0[s]); F = E.fk(p, r)[1][b]; ori = gira(F @ Z, uni(eixo)) @ F if np.linalg.norm(eixo) > .05 else F @ rot3(tuple(rl))
            if w2 > 0: e = eixo2 if (F @ Z) @ eixo2 >= 0 else -eixo2; ori = mistura(ori, gira(F @ Z, e) @ F, w2)
        p[c] = F.T @ ori
    braco('R', no(q['mR']), di(q['aR']) if np.linalg.norm(q['aR']) > .05 else q['aR'], q['rR'], q['pR'])
    P, Q = E.fk(p, r); u = Q['hand.R'] @ Z; pega = P['hand.R'] + Q['hand.R'] @ G0['R']; wl = min(1, max(0, q['wL'][0])); livre = no(q['mL']); omb = P['arm.L']; s = q['sL'][0]
    if wl > 0:
        for k in np.linspace(0, .8, 21):         # escorrega pelo cabo se a pegada ficar longe demais
            c = [x for x in (s - k, s + k) if np.linalg.norm(pega + u * x - omb) < ALC * 1.10]
            if c: s = c[0]; break
    braco('L', livre * (1 - wl) + (pega + u * s) * wl, q['aL'], q['rL'], q['pL'], u, wl)
    g, h = q['gR'][0], q['gL'][0]; p['dedos.R'], p['pontas.R'], p['dedos.L'], p['pontas.L'] = (0, 0, -64 * g), (0, 0, -74 * g), (0, 0, 64 * h), (0, 0, 74 * h); return p, tuple(r)
def pernas(f, pes, base):
    """pes = {pé: [(t, (dx, dy), giro, levanta, inclina)] ou função(t) -> ((dx, dy), giro, levanta, inclina)}; entre chaves diferentes o pé dá um passo em arco"""
    def onde(c, t):
        ks = pes.get(c)
        if ks is None: return V(*base[c][0]), base[c][1], 0., 0.
        if callable(ks): d, g, z, i = ks(t); return V(*d), g, z, i
        ks = [(*k, 0, 0)[:5] for k in ks]; i = max(0, sum(1 for k in ks if k[0] <= t) - 1); a, b = ks[i], ks[min(i + 1, len(ks) - 1)]; w = 0 if a is b else min(1, max(0, (t - a[0]) / max(1e-6, b[0] - a[0]))); e = w * w * (3 - 2 * w); mov = np.linalg.norm(V(*b[1]) - V(*a[1])); ar = math.sin(math.pi * w)
        return V(*a[1]) * (1 - e) + V(*b[1]) * e, a[2] * (1 - e) + b[2] * e, a[3] * (1 - e) + b[3] * e + min(.13, mov * .5) * ar, a[4] * (1 - e) + b[4] * e + 20 * ar * (mov > .05)
    def h(t):
        p, r = f(t); p = dict(p)
        for s in 'RL': c = 'foot.' + s; d, g, z, i = onde(c, t); E.ik(p, r, 'thigh.' + s, 'shin.' + s, c, E.b[c][1] + V(d[0], d[1], z), KN[s], eul(0, 0, g) @ eul(i, 0, 0))
        return p, r
    return h
def seq(ks, fase):
    """chaves cumulativas: o que falta numa chave continua como na anterior; 'G' volta à guarda"""
    ant, ra, out = dict(G1 if fase == 1 else G2), R1 if fase == 1 else R2, []
    for k in ks:
        t, p = k[0], k[1]; r = k[2] if len(k) > 2 else None; e = k[3] if len(k) > 3 else None
        if p == 'G': p = G1 if fase == 1 else G2; r = r or (R1 if fase == 1 else R2)
        ant = {**ant, **p}; ra = r if r is not None else ra; out.append((t, dict(ant), ra, e))
    return out
def golpe(dur, ks, pes=None, fase=1, lag=None, camada=None, base=None, laco=0):
    f = chaves(seq(ks, fase)); f = arrasta(f, lag if lag is not None else {'hW': .045, 'chest': .025}); f = mais(f, camada) if camada else f; return (dur, laco, pernas(lambda t: resolve(*f(t), fase), pes or {}, base or (P1 if fase == 1 else P2)))
bump = lambda t, t0, w: math.exp(-((t - t0) / w) ** 2); NADA = ({}, (0, 0, 0))
def treme(t0, t1, k=1., hz=11): return lambda t: ({'chest': (.9 * k * S(t * hz), 0, .7 * k * S(t * hz * .83)), 'hW': (1.4 * k * S(t * hz * 1.1), 0, 0), 'mR': (0, .006 * k * S(t * hz), .007 * k * S(t * hz * .9, .3)), 'mL': (0, .006 * k * S(t * hz, .4), .007 * k * S(t * hz * .9, .1))}, (0, 0, 0)) if t0 < t < t1 else NADA
def passada(dur, vel, fase, corpo, **kw):
    G, R0 = (G1, R1) if fase == 1 else (G2, R2)
    def c(f): p, r = corpo(f); return soma(G, p), tuple(V(*R0) + V(*r))
    pp = (('thigh.R', 'shin.R', 'foot.R', kw.pop('fR', 0.), KN['R']), ('thigh.L', 'shin.L', 'foot.L', kw.pop('fL', .5), KN['L'])); d, l, f, m = anda(E, dur, vel, c, pernas=pp, **kw); return (d, l, lambda t: resolve(*f(t), fase), m)

# ================================================================== clipes da fase 1: o caçador
anims = {}; A = anims
APO = dict(mR=(-.84, -.30, 1.0), aR=(.02, -.03, 1), wL=(0, 0, 0), mL=(.24, -.78, 1.36), gL=(.55, 0, 0), hips=(-3, 4, -4), chest=(-5, -3, -4), hW=(-3, 0, 4), pL=(1, .2, -.4))       # apoiado na lança, mão na pança
def idle(t):
    D = 4.6; b = S(t * 2 / D); m = S(t / D); far = sum(bump(t, 2.75 + .17 * i, .06) for i in range(4)); up = bump(t, 3.0, .42); tapa = bump(t, .75, .07) + bump(t, 1.10, .07); vai = bump(t, .92, .40)
    return soma({**G1, **APO}, {'hips': (.6 * b, 3.2 * m, 1.5 * m), 'chest': (2.2 * b - 4 * up, -4 * m, 2.5 * S(t / D, .1)), 'hW': (-1.5 * b - 15 * up + 3.5 * far + 7 * vai, 6 * S(t / D, .2), 11 * S(t / D, .65) * (1 - up)), 'mL': (0, .02 * b - .13 * vai + .15 * tapa, .015 * b), 'mR': (0, 0, .012 * b), 'gL': (.35 * vai, 0, 0), 'mandibula': (2 + 2 * b + 7 * far + 5 * tapa, 0, 0), 'barriga': (3.5 * b + 9 * tapa, 0, 0), 'papada': (3 * b + 6 * far, 0, 0)}), (.045 * m, .03, -.045 + .012 * b)
A['idle'] = (4.6, 1, pernas(lambda t: resolve(*idle(t)), {}, {'foot.R': ((-.10, .06), -30), 'foot.L': ((.08, -.04), 24)}))
def c_walk(f): return {'hips': (0, 6 * S(f, .25), 9 * S(f)), 'chest': (1 * S(2 * f), -5 * S(f, .22), -12 * S(f, -.04)), 'hW': (2 * S(2 * f, .1), 4 * S(f, .3), 4 * S(f)), 'cR': (.75, 0, 0), 'mandibula': (2 + 2 * S(2 * f), 0, 0), 'barriga': (5 * S(2 * f, .3), 0, 0)}, (.055 * S(f, .25), 0, .035 * abs(S(f, .30)) - .02)
A['walk'] = passada(1.12, 1.45, 1, c_walk, altura=.13, contato=.60, abre=.03)
A['re'] = passada(1.05, 1.15, 1, lambda f: ({'hips': (-4, 4 * S(f, .25), 6 * S(f)), 'chest': (-4, -4 * S(f, .22), -7 * S(f)), 'cR': (.7, 0, 0), 'hW': (3, 0, 0)}, (.04 * S(f, .25), .04, .03 * abs(S(f, .3)) - .03)), altura=.10, desvio=180, contato=.60)
for n, d in (('lado', 1), ('ladoE', -1)): A[n] = passada(.98, 1.25, 1, lambda f, d=d: ({'hips': (2, -3 * d + 5 * S(f, .25), 5 * S(f)), 'chest': (2, 4 * S(f, .1), -6 * S(f)), 'cR': (.7, 0, 0), 'mR': (0, 0, .03 * S(2 * f)), 'hW': (0, 4 * S(f, .2), 0)}, (.03 * d + .03 * S(f, .25), 0, .045 * abs(S(f, .28)) - .05)), altura=.12, desvio=90 * d, abre=.10, contato=.58, fL=.55)
A['corre'] = passada(.74, 3.3, 1, lambda f: ({'hips': (13, 7 * S(f, .25), 12 * S(f)), 'chest': (10, -6 * S(f, .2), -16 * S(f, -.04)), 'hW': (2, 5 * S(f, .3), 0), 'mR': (-.10, .22 + .05 * S(f), -.05), 'aR': (-.24, -.05, -.10), 'cR': (.6, 0, 0), 'mandibula': (7, 0, 0), 'barriga': (8 * S(2 * f, .3), 0, 0)}, (.06 * S(f, .25), .02, .08 * abs(S(f, .32)) - .06)), altura=.20, contato=.42, ponta=34)
A['alerta'] = golpe(3.4, [(0, APO, (0, .03, -.045)), (.40, dict(mL=(.10, -.80, 1.98), aL=(.9, -.2, .3), gL=(0, 0, 0), hW=(8, 0, 10), chest=(2, 0, 6))), (.62, dict(mL=(-.16, -.74, 2.04), hW=(4, 8, -12))), (.95, dict(mL=(.40, -.62, 1.70), hW=(-10, 0, 4), chest=(-6, 0, -4), mandibula=(8, 0, 0))),
    (1.22, dict(mL=(.55, -.35, 1.10), aL=(0, 0, 0), mR=(-.80, -.42, 1.42), aR=(.05, -.06, 1), hW=(-14, 0, 0), chest=(-10, 0, -10)), (0, .06, -.03)), (1.40, dict(mR=(-.80, -.42, 1.0), aR=(.02, -.04, 1), hW=(6, 0, 0), chest=(6, 0, -4), hips=(3, 0, -4)), (0, .02, -.09), 'acel'), (1.62, dict(mR=(-.80, -.42, 1.03)), (0, .02, -.075), 'freia'),
    (2.05, dict(mR=(-.62, -.10, 1.36), aR=(.1, -.6, .7), chest=(-4, 0, -34), hW=(-4, 0, 6), mL=(.2, -.75, 1.5)), (0, .10, -.08)), (2.35, dict(mR=(-.34, -.86, 1.50), aR=(.05, -1, .0), chest=(8, 0, 14), hW=(4, 0, 0), wL=(0, 0, 0), mL=(.62, -.45, 1.15), mandibula=(16, 0, 0)), (0, -.08, -.10), 'freia'), (2.80, dict(mR=(-.35, -.83, 1.49), mandibula=(4, 0, 0))), (3.18, dict(wL=(1, 0, 0), chest=(4, 0, -12))), (3.4, 'G')],
    {'foot.R': [(0, (-.10, .06), -30), (1.9, (-.10, .06), -30), (2.15, (-.08, .17), -28)], 'foot.L': [(0, (.08, -.04), 24), (2.15, (.08, -.04), 24), (2.35, (.05, -.32), 14), (2.95, (.05, -.32), 14), (3.3, (.05, -.17), 14)]})
A['dor'] = golpe(.42, [(0, 'G'), (.09, dict(chest=(-12, 0, -30), hW=(-14, 8, -14), mR=(-.55, -.24, 1.32), mandibula=(20, 0, 0)), (0, .12, -.05), 'freia'), (.42, 'G')])

# estocada com passo: recolhe a lança ao quadril, ponta mirando, desce o corpo; o passo entra junto com os braços
A['estocada'] = golpe(1.80, [(0, 'G'), (.30, dict(hips=(3, 0, -24), chest=(7, 4, -40), hW=(4, 0, 2), mR=(-.62, .04, 1.24), aR=(.20, -1, .05), sL=(.72, 0, 0)), (-.03, .16, -.10)), (.62, dict(hips=(5, 0, -34), chest=(11, 6, -50), hW=(8, 4, 4), mR=(-.62, .24, 1.22), aR=(.17, -1, .04), sL=(.86, 0, 0)), (-.05, .25, -.19)), (.86, dict(mR=(-.62, .30, 1.22), hips=(6, 0, -36), mandibula=(0, 0, 0)), (-.05, .28, -.22)),
    (.98, dict(hips=(13, 0, 16), chest=(20, -4, 30), hW=(2, -4, 0), mR=(-.22, -.98, 1.38), aR=(.05, -1, -.04), wL=(0, 0, 0), mL=(.92, .20, 1.62), gL=(.8, 0, 0), mandibula=(18, 0, 0)), (.0, -.36, -.22), 'acel'), (1.08, dict(mR=(-.20, -1.03, 1.37), mL=(.86, .42, 1.70), chest=(21, -5, 34)), (.0, -.41, -.24), 'freia'), (1.28, dict(mR=(-.23, -.94, 1.34), mL=(.90, .30, 1.55), chest=(16, -3, 24), mandibula=(8, 0, 0)), (0, -.36, -.22)), (1.52, dict(mR=(-.42, -.55, 1.26), mL=(.62, -.60, 1.38), gL=(0, 0, 0), chest=(8, 0, -4), hips=(4, 0, 0), sL=(.5, 0, 0)), (0, -.10, -.12)), (1.68, dict(wL=(1, 0, 0))), (1.80, 'G')],
    {'foot.R': [(0, (-.08, .17), -28), (.10, (-.08, .17), -28), (.32, (-.12, .36), -40), (1.30, (-.12, .36), -40), (1.55, (-.08, .17), -28)], 'foot.L': [(0, (.05, -.17), 14), (.84, (.05, -.17), 14), (.97, (.02, -.62), 6), (1.42, (.02, -.62), 6), (1.72, (.05, -.17), 14)]}, camada=treme(.55, .86, .8))
# varrida: a lança some atrás do corpo, na horizontal, e volta de lado a lado
A['varrida'] = golpe(2.0, [(0, 'G'), (.14, dict(wL=(0, 0, 0), mL=(.36, -.86, 1.40))), (.34, dict(hips=(0, 0, -20), chest=(-2, 0, -36), hW=(2, 0, 4), mR=(-.80, -.24, 1.46), aR=(-.86, -.30, .30), mL=(.34, -1.08, 1.56), gL=(.8, 0, 0)), (-.05, .08, -.08)), (.78, dict(hips=(5, 3, -34), chest=(4, -6, -56), hW=(6, 0, 12), mR=(-.86, .02, 1.44), aR=(-.62, .80, .20), mL=(.26, -1.26, 1.62)), (-.12, .12, -.17)), (.95, dict(mR=(-.84, .08, 1.44), aR=(-.56, .85, .18), chest=(4, -7, -60), mL=(.28, -1.28, 1.60)), (-.13, .13, -.19)),
    (1.05, dict(hips=(8, 0, 0), chest=(12, 0, -6), mR=(-.52, -.88, 1.24), aR=(-.86, -.55, -.02), hW=(4, 0, 4), mL=(.88, -.50, 1.50), mandibula=(20, 0, 0)), (-.02, -.10, -.20), 'acel'), (1.12, dict(hips=(8, 0, 14), chest=(12, 3, 24), mR=(-.06, -1.06, 1.20), aR=(.06, -1, -.05), mL=(1.0, .10, 1.44)), (.03, -.16, -.20), 'linear'), (1.19, dict(hips=(6, 0, 24), chest=(9, 5, 46), mR=(.34, -1.0, 1.22), aR=(.86, -.55, 0), mL=(.82, .55, 1.42)), (.07, -.12, -.19), 'linear'), (1.36, dict(hips=(3, 0, 30), chest=(5, 5, 58), mR=(.44, -.98, 1.34), aR=(.98, .22, .14), mL=(.50, .86, 1.40), hW=(4, 0, -6)), (.09, -.04, -.14), 'freia'),
    (1.52, dict(mandibula=(5, 0, 0), mL=(.66, .62, 1.30), gL=(.2, 0, 0))), (1.72, dict(hips=(3, 0, 6), chest=(4, 0, 8), mR=(-.24, -.74, 1.30), aR=(.62, -.75, .22), sL=(.55, 0, 0), mL=(.56, -.78, 1.35), gL=(0, 0, 0)), (.02, .0, -.09)), (1.86, dict(wL=(1, 0, 0))), (2.0, 'G')],
    {'foot.R': [(0, (-.08, .17), -28), (.18, (-.08, .17), -28), (.42, (-.20, .24), -52), (1.0, (-.20, .24), -52), (1.22, (-.14, .02), -14), (1.62, (-.14, .02), -14), (1.9, (-.08, .17), -28)], 'foot.L': [(0, (.05, -.17), 14), (1.02, (.05, -.17), 14), (1.20, (.12, -.22), 44), (1.60, (.12, -.22), 44), (1.86, (.05, -.17), 14)]}, camada=treme(.72, .95, .7))
# sequência de três: talho de cima, revés, e o último que muda
F1 = dict(hips=(5, 0, 22), chest=(10, 4, 36), hW=(4, 0, -4), mR=(.24, -.98, 1.16), aR=(.90, -.38, -.18), wL=(0, 0, 0), mL=(.70, .46, 1.34), gL=(.5, 0, 0)); F2 = dict(hips=(0, 0, -16), chest=(-3, -5, -34), hW=(2, 0, 4), mR=(-.66, -.46, 1.52), aR=(-.72, .10, .66), wL=(0, 0, 0), sL=(-.38, 0, 0), mL=(.34, -1.04, 1.50), gL=(.5, 0, 0))
A['seq1'] = golpe(.98, [(0, 'G'), (.10, dict(wL=(0, 0, 0), mL=(.36, -.90, 1.46))), (.26, dict(hips=(-2, 0, -14), chest=(-6, -4, -30), hW=(0, 0, 4), mR=(-.62, -.20, 1.78), aR=(-.30, .20, .92), mL=(.36, -1.02, 1.50), gL=(.7, 0, 0)), (-.03, .12, -.03)), (.50, dict(hips=(-3, 0, -18), chest=(-12, -6, -38), mR=(-.58, .02, 1.98), aR=(-.30, .62, .72), mL=(.34, -1.08, 1.60), mandibula=(12, 0, 0)), (-.05, .17, -.02)),
    (.61, dict(hips=(9, 0, 6), chest=(20, 4, 12), mR=(-.20, -.96, 1.46), aR=(.18, -.97, .0), hW=(6, 0, 0), mL=(.92, -.30, 1.40)), (0, -.18, -.14), 'acel'), (.70, dict(hips=(10, 0, 18), chest=(20, 6, 32), mR=(.12, -.98, 1.08), aR=(.66, -.68, -.32), mL=(.90, .24, 1.40)), (.03, -.24, -.18), 'linear'), (.98, F1, (.05, -.14, -.13), 'freia')],
    {'foot.L': [(0, (.05, -.17), 14), (.50, (.05, -.17), 14), (.62, (.04, -.46), 14)], 'foot.R': [(0, (-.08, .17), -28), (.70, (-.08, .17), -28), (.92, (-.10, .02), -24)]})
A['seq2'] = golpe(.70, [(0, F1, (.05, -.14, -.13)), (.22, dict(hips=(4, 0, 30), chest=(6, 5, 50), hW=(5, 0, -8), mR=(.34, -.94, 1.18), aR=(.96, .24, -.12), mL=(.46, .80, 1.42)), (.08, -.06, -.15)), (.37, dict(hips=(6, 0, 4), chest=(8, -3, 2), mR=(-.04, -1.04, 1.30), aR=(.24, -.97, .06), mL=(.96, .0, 1.42), mandibula=(16, 0, 0)), (.02, -.22, -.15), 'acel'), (.45, dict(hips=(3, 0, -10), chest=(2, -6, -26), mR=(-.52, -.80, 1.48), aR=(-.80, -.52, .28), mL=(.74, -.72, 1.46)), (-.03, -.18, -.11), 'linear'), (.70, F2, (-.05, -.06, -.07), 'freia')],
    {'foot.L': [(0, (.04, -.46), 14)], 'foot.R': [(0, (-.10, .02), -24), (.18, (-.10, .02), -24), (.40, (-.16, -.16), -40)]})
PS2 = {'foot.L': [(0, (.04, -.46), 14), (.9, (.04, -.46), 14), (1.2, (.05, -.17), 14)], 'foot.R': [(0, (-.16, -.16), -40), (.62, (-.16, -.16), -40), (.95, (-.08, .17), -28)]}
CIMA = dict(wL=(1, 0, 0), gL=(0, 0, 0), hips=(-4, 0, -2), chest=(-15, 0, -6), hW=(-4, 0, 0), mR=(-.26, .02, 2.28), aR=(.06, .78, .62), sL=(-.40, 0, 0)); BAIXO = dict(hips=(14, 0, 2), chest=(30, 0, 4), hW=(12, 0, 0), mR=(-.10, -.98, 1.18), aR=(.02, -.90, -.44), mandibula=(20, 0, 0))
A['seq3'] = golpe(1.25, [(0, F2, (-.05, -.06, -.07)), (.27, CIMA, (0, .04, .02)), (.43, BAIXO, (0, -.34, -.24), 'acel'), (.52, dict(mR=(-.10, -.96, 1.05), aR=(.02, -.84, -.54)), (0, -.36, -.27), 'freia'), (.80, dict(mR=(-.12, -.90, 1.08), mandibula=(6, 0, 0)), (0, -.32, -.24)), (1.02, dict(wL=(0, 0, 0), mL=(.40, -.70, 1.2), mR=(-.36, -.60, 1.20), aR=(.30, -.90, .0), hips=(6, 0, 0), chest=(12, 0, -8), sL=(.4, 0, 0)), (0, -.08, -.13)), (1.14, dict(wL=(1, 0, 0), sL=(.58, 0, 0))), (1.25, 'G')], PS2)
# último toque atrasado: ergue a lança, fica no alto rindo, e só então desce
A['seq3t'] = golpe(1.98, [(0, F2, (-.05, -.06, -.07)), (.34, {**CIMA, 'hW': (-12, 0, 8), 'mandibula': (16, 0, 0)}, (0, .08, .03)), (.62, {**CIMA, 'chest': (-21, 0, -10), 'hW': (-18, 0, -6), 'mR': (-.24, .08, 2.34), 'aR': (.10, .90, .42), 'mandibula': (26, 0, 0)}, (0, .14, .02)), (.98, {**CIMA, 'chest': (-23, 0, -4), 'hW': (-6, 0, 0), 'mR': (-.24, .12, 2.34), 'aR': (.05, .95, .30), 'mandibula': (10, 0, 0)}, (0, .17, .0)),
    (1.12, BAIXO, (0, -.38, -.28), 'acel'), (1.22, dict(mR=(-.10, -.96, 1.02), aR=(.02, -.82, -.57)), (0, -.40, -.31), 'freia'), (1.52, dict(mR=(-.12, -.90, 1.06), mandibula=(8, 0, 0)), (0, -.34, -.26)), (1.74, dict(wL=(0, 0, 0), mL=(.40, -.70, 1.2), mR=(-.36, -.60, 1.20), aR=(.30, -.90, .0), hips=(6, 0, 0), chest=(12, 0, -8), sL=(.4, 0, 0)), (0, -.08, -.13)), (1.87, dict(wL=(1, 0, 0), sL=(.58, 0, 0))), (1.98, 'G')],
    {'foot.L': [(0, (.04, -.46), 14), (.20, (.04, -.46), 14), (.62, (.06, -.34), 18, .20), (.98, (.06, -.30), 18, .24), (1.12, (.04, -.62), 10), (1.6, (.04, -.62), 10), (1.9, (.05, -.17), 14)], 'foot.R': [(0, (-.16, -.16), -40), (.10, (-.16, -.16), -40), (.34, (-.10, .10), -30), (1.62, (-.10, .10), -30), (1.85, (-.08, .17), -28)]},
    camada=lambda t: ({'hW': (4 * S(t * 5.5), 0, 0), 'chest': (1.6 * S(t * 5.5, .2), 0, 0), 'barriga': (7 * S(t * 5.5, .4), 0, 0), 'mandibula': (5 * S(t * 5.5), 0, 0)}, (0, 0, .008 * S(t * 5.5))) if .40 < t < .92 else NADA)
# laço: crava a lança ao lado e roda a corda por cima da cabeça com a esquerda
CRAVA = dict(mR=(-.86, -.28, 1.0), aR=(0, -.02, 1), wL=(0, 0, 0))
def roda(t):
    if not .30 < t < 1.02: return NADA
    k = min(1, (t - .30) / .12, (1.02 - t) / .06); a = t * 2.7; return {'mL': (.17 * k * S(a, .25), .17 * k * S(a), .03 * k * S(a)), 'chest': (0, 3 * k * S(a, .1), 5 * k * S(a)), 'hips': (0, 0, 3 * k * S(a, .1)), 'hW': (0, 3 * k * S(a, .3), 0)}, (.02 * k * S(a, .25), 0, 0)
A['laco'] = golpe(2.3, [(0, 'G'), (.22, {**CRAVA, 'mL': (.60, -.50, 1.70), 'chest': (0, 0, -8), 'hips': (0, 0, -4)}), (.42, dict(mL=(.60, -.04, 2.66), chest=(-5, 0, 10), hW=(-2, 0, 0), mandibula=(8, 0, 0)), (.03, .06, -.05)), (.92, dict(mL=(.58, .04, 2.68), chest=(-9, 0, 16)), (.04, .10, -.06)), (1.02, dict(mL=(.66, .36, 2.44), chest=(-12, 0, 30), hips=(-2, 0, 8)), (.05, .15, -.07)),
    (1.14, dict(mL=(.14, -1.02, 1.82), gL=(1, 0, 0), chest=(15, 0, -30), hips=(6, 0, -14), hW=(6, 0, 0), mandibula=(18, 0, 0)), (0, -.26, -.14), 'acel'), (1.26, dict(mL=(.10, -1.04, 1.66)), (0, -.30, -.16), 'freia'), (1.62, dict(mL=(.26, -.96, 1.30), gL=(.3, 0, 0), chest=(8, 0, -18), mandibula=(4, 0, 0)), (0, -.16, -.12)), (1.95, dict(mL=(.52, -.60, 1.30), gL=(0, 0, 0), chest=(4, 0, -14), hips=(3, 0, -6), mR=(-.70, -.32, 1.14), aR=(.16, -.44, .85), sL=(.58, 0, 0)), (0, 0, -.08)), (2.14, dict(wL=(1, 0, 0))), (2.3, 'G')],
    {'foot.L': [(0, (.05, -.17), 14), (1.0, (.05, -.17), 14), (1.14, (.03, -.44), 8), (1.65, (.03, -.44), 8), (1.95, (.05, -.17), 14)]}, camada=roda)
A['puxao'] = golpe(1.62, [(0, {**CRAVA, 'mL': (.12, -1.04, 1.62), 'hips': (6, 0, -12), 'chest': (12, 0, -26), 'hW': (4, 0, 0)}, (0, -.28, -.15)), (.13, dict(mL=(.14, -1.0, 1.60))), (.40, dict(mL=(.72, .12, 1.36), hips=(-6, 0, 14), chest=(-14, 0, 36), hW=(-2, 0, 0), mandibula=(14, 0, 0)), (.04, .24, -.12)), (.58, dict(mL=(.74, .0, 1.30), hips=(-7, 0, 4), chest=(-18, 0, 8), hW=(-22, 0, 0)), (0, .26, -.10)), (.84, dict(mL=(.78, .06, 1.34), hips=(-8, 0, 0), chest=(-22, 0, 0), hW=(-30, 0, 0), mandibula=(4, 0, 0)), (0, .30, -.10)),
    (.95, dict(mL=(.70, .20, 1.10), hips=(16, 0, 0), chest=(38, 0, 0), hW=(34, 0, 0)), (0, -.40, -.20), 'acel'), (1.04, dict(hW=(40, 0, 0), hips=(17, 0, 0)), (0, -.44, -.22), 'freia'), (1.24, dict(hW=(18, 0, 0), chest=(26, 0, 0), mL=(.62, -.30, 1.05)), (0, -.32, -.18)), (1.44, dict(hips=(5, 0, -4), chest=(8, 0, -12), hW=(5, 0, 0), mR=(-.70, -.32, 1.14), aR=(.16, -.44, .85), mL=(.40, -.70, 1.3), sL=(.58, 0, 0)), (0, -.06, -.10)), (1.54, dict(wL=(1, 0, 0))), (1.62, 'G')],
    {'foot.L': [(0, (.03, -.44), 8), (.14, (.03, -.44), 8), (.36, (.06, -.05), 22), (.86, (.06, -.05), 22), (.97, (.03, -.52), 8), (1.25, (.03, -.52), 8), (1.5, (.05, -.17), 14)], 'foot.R': [(0, (-.08, .17), -28), (.2, (-.08, .17), -28), (.42, (-.10, .34), -34), (1.1, (-.10, .34), -34), (1.4, (-.08, .17), -28)]})
# trompa: mão esquerda à cintura, trompa à boca, barriga enche e esvazia
A['trompa'] = golpe(2.8, [(0, 'G'), (.24, {**CRAVA, 'mL': (.66, -.36, 1.06), 'chest': (6, 0, 6), 'hW': (12, 0, 14), 'hips': (2, 0, 2)}), (.42, dict(mL=(.68, -.34, .98))), (.78, dict(mL=(.13, -.88, 2.02), aL=(.05, -1, .32), chest=(-8, 0, -4), hW=(-8, 0, 0), mandibula=(4, 0, 0)), (0, .08, -.05)), (1.02, dict(mL=(.13, -.92, 2.16), aL=(.05, -.92, .50), chest=(-18, 0, 0), hips=(-5, 0, 0), hW=(-24, 0, 0), barriga=(-9, 0, 0)), (0, .13, -.02), 'freia'), (1.30, dict(chest=(-15, 0, 4), barriga=(5, 0, 0)), (0, .12, -.04)), (1.85, dict(chest=(-13, 0, -5), mL=(.13, -.91, 2.12), barriga=(10, 0, 0)), (0, .10, -.06)), (2.12, dict(mL=(.40, -.80, 1.70), aL=(0, -.8, .8), chest=(4, 0, 0), hips=(3, 0, 0), hW=(4, 0, 0), barriga=(0, 0, 0)), (0, .03, -.08)), (2.42, dict(mL=(.66, -.36, 1.06), aL=(0, -.1, 1), chest=(6, 0, 4), mR=(-.70, -.32, 1.14), aR=(.16, -.44, .85))), (2.62, dict(mL=(.40, -.70, 1.35), aL=(0, 0, 0), sL=(.58, 0, 0))), (2.72, dict(wL=(1, 0, 0))), (2.8, 'G')],
    camada=lambda t: ({'mandibula': (2 * S(t * 7), 0, 0), 'papada': (6 * S(t * 7, .3), 0, 0), 'chest': (.8 * S(t * 7), 0, 0)}, (0, 0, 0)) if 1.02 < t < 1.9 else NADA)
# barrigada: encolhe, abre os braços e arremessa a pança
A['barrigada'] = golpe(1.42, [(0, 'G'), (.22, dict(hips=(14, 0, 0), chest=(12, 0, 0), hW=(0, 0, 0), wL=(0, 0, 0), mL=(.92, -.20, 1.45), mR=(-.92, -.20, 1.45), aR=(-.55, -.30, .78), gL=(.6, 0, 0)), (0, .16, -.12)), (.54, dict(hips=(24, 0, 0), chest=(16, 0, 0), hW=(-6, 0, 0), mL=(1.02, .22, 1.60), mR=(-1.02, .22, 1.60), aR=(-.70, .10, .70), barriga=(-10, 0, 0), mandibula=(3, 0, 0)), (0, .32, -.20)),
    (.68, dict(hips=(-24, 0, 0), chest=(-10, 0, 0), hW=(-8, 0, 0), mL=(1.0, .34, 1.30), mR=(-1.0, .34, 1.30), barriga=(12, 0, 0), mandibula=(20, 0, 0)), (0, -.34, -.10), 'acel'), (.78, dict(hips=(-26, 0, 0), barriga=(-4, 0, 0)), (0, -.38, -.09), 'freia'), (.98, dict(hips=(-8, 0, 0), chest=(2, 0, 0), barriga=(3, 0, 0), mL=(.80, -.20, 1.20), mR=(-.80, -.20, 1.25), aR=(-.86, -.30, .10), mandibula=(6, 0, 0)), (0, -.14, -.10)), (1.22, dict(gL=(0, 0, 0), mL=(.30, -.70, 1.36), mR=(-.55, -.34, 1.24), aR=(.06, -.82, -.40), hips=(3, 0, -4), chest=(5, 0, -12), barriga=(0, 0, 0), hW=(4, 0, 0)), (0, 0, -.08)), (1.32, dict(wL=(1, 0, 0))), (1.42, 'G')],
    {'foot.R': [(0, (-.08, .17), -28), (.10, (-.08, .17), -28), (.34, (-.14, .30), -34), (.92, (-.14, .30), -34), (1.25, (-.08, .17), -28)], 'foot.L': [(0, (.05, -.17), 14), (.54, (.05, -.17), 14), (.68, (.10, -.46), 20), (.95, (.10, -.46), 20), (1.2, (.05, -.17), 14)]})
A['aberto'] = golpe(2.8, [(0, 'G'), (.18, dict(chest=(-16, 6, -8), hW=(-22, 8, 12), mR=(-.62, -.40, 1.50), aR=(.20, -.30, .92), wL=(0, 0, 0), mL=(.85, -.35, 1.75), gL=(.8, 0, 0), mandibula=(26, 0, 0)), (0, .20, -.06), 'freia'), (.44, dict(hips=(6, 6, 0), chest=(4, 8, -6), hW=(8, 14, -10), mL=(.70, -.50, 1.30)), (-.06, .26, -.18)), (.70, dict(hips=(20, 0, -8), chest=(28, 0, -4), hW=(38, 0, -6), mR=(-.46, -.66, 1.10), aR=(.10, .05, 1), sL=(.30, 0, 0), mL=(-.10, -.75, 1.35), gL=(0, 0, 0), barriga=(8, 0, 0)), (0, .16, -.50), 'acel'), (.82, dict(wL=(1, 0, 0), barriga=(-3, 0, 0)), (0, .16, -.47), 'freia'), (1.3, dict(chest=(33, 0, 0), hW=(44, 0, 8), barriga=(0, 0, 0)), (0, .15, -.49)), (2.05, dict(chest=(30, 0, -6), hW=(40, 0, -4)), (0, .15, -.48)), (2.32, dict(chest=(22, 0, -10), hW=(8, 0, 0), mandibula=(8, 0, 0)), (0, .12, -.42)), (2.62, dict(hips=(8, 0, -6), chest=(10, 0, -16), mR=(-.48, -.44, 1.22), aR=(.34, -.60, .70), hW=(4, 0, 0)), (0, .06, -.14)), (2.8, 'G')],
    {'foot.R': [(0, (-.08, .17), -28), (.08, (-.08, .17), -28), (.30, (-.12, .42), -34), (.46, (-.12, .42), -34), (.68, (-.06, .66), -12, .05, 48), (2.30, (-.06, .66), -12, .05, 48), (2.62, (-.08, .17), -28)], 'foot.L': [(0, (.05, -.17), 14), (.30, (.05, -.17), 14), (.52, (.08, .0), 24), (2.4, (.08, .0), 24), (2.7, (.05, -.17), 14)]}, camada=lambda t: ({'chest': (2.6 * S(t * 1.7), 0, 0), 'hW': (3 * S(t * 1.7, .2), 0, 0), 'mandibula': (6 * S(t * 1.7, .1), 0, 0)}, (0, 0, .012 * S(t * 1.7))) if .85 < t < 2.3 else NADA)

# ================================================================== transição: quebra a lança no joelho e rasga a casaca
QB = dict(aR=(1, -.03, .02), sL=(1.05, 0, 0))
A['quebra'] = golpe(4.4, [(0, 'G'), (.20, dict(chest=(-14, 0, -14), hW=(-18, 0, 8), mandibula=(22, 0, 0), mR=(-.56, -.28, 1.34)), (0, .20, -.07), 'freia'), (.55, dict(hips=(6, 0, 0), chest=(14, 0, 0), hW=(20, 0, 0), mandibula=(6, 0, 0), mR=(-.52, -.60, 1.12), aR=(.80, -.55, .05), sL=(.95, 0, 0)), (0, .10, -.12)), (.80, dict(hW=(26, 0, 0)), (0, .10, -.13)), (1.12, {**QB, 'mR': (-.52, -.42, 2.16), 'hips': (-4, 0, 0), 'chest': (-14, 0, 0), 'hW': (-14, 0, 0)}, (.10, .06, -.02)),
    (1.28, dict(mR=(-.52, -.76, 1.20), hips=(12, 0, 0), chest=(20, 0, 0), hW=(24, 0, 0), mandibula=(18, 0, 0)), (.10, .02, -.08), 'acel'), (1.34, dict(mR=(-.56, -.72, 1.02), aR=(.78, -.12, -.52), wL=(0, 0, 0), mL=(.56, -.72, 1.02), aL=(-.78, -.12, -.52)), (.10, .02, -.11), 'linear'), (1.46, dict(mR=(-.62, -.66, 1.12), aR=(.62, -.5, .30), mL=(.62, -.66, 1.12), aL=(-.62, -.5, .30), hW=(10, 0, 0), chest=(8, 0, 0)), (.03, .04, -.08), 'freia'), (1.86, dict(mR=(-.62, -.62, 1.30), aR=(.55, -.6, .55), mL=(.62, -.62, 1.26), aL=(-.55, -.6, .5), hW=(12, 0, -24), chest=(4, 0, -6)), (0, .04, -.07)), (2.06, dict(hW=(12, 0, 20), chest=(4, 0, 8), mR=(-.40, -.62, 1.30), mL=(.40, -.62, 1.30))),
    (2.24, dict(mR=(-1.02, .10, 1.30), mL=(1.02, .10, 1.30), aR=(-.4, -.3, .85), aL=(.4, -.3, .85), gR=(.9, 0, 0), gL=(.9, 0, 0), chest=(-6, 0, 0), hW=(-6, 0, 0)), (0, .06, -.06), 'acel'), (2.52, dict(mR=(-.24, -.56, 1.66), mL=(.24, -.56, 1.66), aR=(0, 0, 0), aL=(0, 0, 0), gR=(0, 0, 0), gL=(0, 0, 0), chest=(20, 0, 0), hips=(12, 0, 0), hW=(30, 0, 0), mandibula=(4, 0, 0)), (0, .10, -.20)), (2.80, dict(mR=(-.20, -.52, 1.64), mL=(.20, -.52, 1.64), chest=(26, 0, 0), hW=(36, 0, 0)), (0, .12, -.24)),
    (2.94, dict(mR=(-1.08, -.18, 1.78), mL=(1.08, -.18, 1.78), gR=(.8, 0, 0), gL=(.8, 0, 0), hips=(-6, 0, 0), chest=(-20, 0, 0), hW=(-34, 0, 0), mandibula=(36, 0, 0), barriga=(10, 0, 0)), (0, .04, .0), 'acel'), (3.12, dict(mR=(-1.05, .0, 1.62), mL=(1.05, .0, 1.62), barriga=(0, 0, 0)), (0, .06, .02), 'freia'), (3.70, dict(hW=(-30, 0, 0), chest=(-17, 0, 0), mR=(-1.02, -.05, 1.66), mL=(1.02, -.05, 1.66)), (0, .08, .0)), (3.92, {**G2, 'mR': (-.60, -.74, .22), 'mL': (.60, -.74, .22), 'mandibula': (20, 0, 0)}, (0, .30, -.42), 'acel'), (4.08, G2, (0, .34, -.36), 'freia'), (4.4, G2, R2)],
    {'foot.R': [(0, (-.08, .17), -28), (.92, (-.08, .17), -28), (1.18, (-.02, -.30), -8, .42, 10), (1.34, (-.02, -.30), -8, .42, 10), (1.60, (-.10, .08), -26), (3.62, (-.10, .08), -26), (3.86, (-.14, .30), -30)], 'foot.L': [(0, (.05, -.17), 14), (.6, (.05, -.17), 14), (.88, (.10, .10), 24), (3.70, (.10, .10), 24), (3.92, (.14, .22), 30)]},
    camada=lambda t: ({'chest': (1.6 * S(t * 9), 1.2 * S(t * 7), 1.2 * S(t * 8)), 'hW': (2.5 * S(t * 10), 3 * S(t * 3.1), 4 * S(t * 2.3)), 'mandibula': (5 * S(t * 9), 0, 0)}, (0, 0, .006 * S(t * 9))) if 2.98 < t < 3.68 else treme(2.55, 2.80, 1.6)(t))

# ================================================================== clipes da fase 2: a caça
def idle2(t):
    D = 2.8; r = S(t * 4 / D); m = S(t / D); ras = bump(t, 1.62, .13); vai = bump(t, 1.36, .16); fun = bump(t, 2.3, .10)
    return soma(G2, {'hips': (1.5 * r, 2.5 * m, 0), 'chest': (3.6 * r, -3 * m, 5 * m), 'hW': (4 - 3 * r + 9 * vai - 9 * fun, 9 * S(t / D, .15), 17 * S(t / D, .05)), 'mR': (0, .26 * ras - .06 * vai, .10 * vai), 'mandibula': (5 + 5 * S(t * 4 / D, .12) + 8 * fun, 0, 0), 'barriga': (7 * S(t * 4 / D, .2), 0, 0), 'papada': (6 * S(t * 4 / D, .3), 0, 0)}), tuple(V(*R2) + V(.05 * m, .01 * r, .018 * r))
A['idle2'] = (2.8, 1, pernas(lambda t: resolve(*idle2(t), 2), {}, P2))
def patada(f, fa, P_, cont, alt):
    """mão que anda no chão: (dy, dz)"""
    g = (f + fa) % 1
    if g < cont: return (g / cont - .5) * P_, 0.
    x = (g - cont) / (1 - cont); return (.5 - x * x * (3 - 2 * x)) * P_, alt * math.sin(math.pi * x)
def quatro(dur, vel, cont, alt, fR, fL, mR, mL, corpo, dev=0, ampl=1., centro=.10):
    ca, sa = math.cos(rad(dev)), math.sin(rad(dev))
    def c(f):
        p, r = corpo(f); q = {}
        for n, fa in (('mR', mR), ('mL', mL)): d, z = patada(f, fa, vel * dur * cont * ampl, cont, alt); q[n] = (-sa * d, ca * d + centro, z)
        return soma(p, q), r
    return passada(dur, vel, 2, c, fR=fR, fL=fL, contato=cont, altura=alt, desvio=dev, abre=.12, centro={'foot.R': (0, .24), 'foot.L': (0, .24)})
A['walk2'] = quatro(.78, 1.7, .56, .13, 0., .5, .56, .06, lambda f: ({'hips': (2 * S(2 * f), 6 * S(f, .25), 7 * S(f)), 'chest': (3 * S(2 * f, .3), -5 * S(f, .2), -11 * S(f)), 'hW': (3 * S(2 * f), 5 * S(f, .2), 6 * S(f, .5)), 'mandibula': (4 * S(2 * f), 0, 0)}, (.05 * S(f, .25), 0, .03 * S(2 * f, .1))))
A['corre2'] = quatro(.52, 4.6, .34, .20, .0, .10, .46, .58, lambda f: ({'hips': (-4 + 15 * S(f, .05), 0, 4 * S(f)), 'chest': (2 + 13 * S(f, .55), 0, -4 * S(f)), 'hW': (8 + 6 * S(f, .3), 0, 0), 'mandibula': (8 + 6 * S(f), 0, 0)}, (0, .05 * S(f), .11 * S(f, .15) + .02)), ampl=.85)
for n, d in (('lado2', 1), ('ladoE2', -1)): A[n] = quatro(.74, 1.35, .56, .12, 0., .5, .5, .0, lambda f, d=d: ({'hips': (0, -3 * d + 4 * S(f), 5 * S(f)), 'chest': (2 * S(2 * f), 3 * S(f), -8 * S(f)), 'hW': (4, -4 * d, 5 * S(f, .4)), 'mandibula': (4 * S(2 * f), 0, 0)}, (.03 * S(f, .25), 0, .025 * S(2 * f, .1))), dev=90 * d, centro=0.)
A['re2'] = quatro(.80, 1.3, .56, .12, 0., .5, .56, .06, lambda f: ({'hips': (-4, 5 * S(f, .25), 6 * S(f)), 'chest': (-2, 0, -8 * S(f)), 'hW': (8, 0, 0)}, (.04 * S(f, .25), .06, .025 * S(2 * f))), dev=180)
A['dor2'] = golpe(.42, [(0, 'G'), (.09, dict(chest=(8, 0, 16), hW=(-18, 10, 20), mandibula=(24, 0, 0), mR=(-.70, -.60, .5)), (0, .46, -.32), 'freia'), (.42, 'G')], fase=2)
CHAO = dict(mR=(-.60, -.80, .19), mL=(.60, -.80, .19))
# investida: raspa a bota duas vezes, cabeça baixa; galopa; no fim levanta as presas
def pernas_chave(ks, t):
    i = max(0, sum(1 for k in ks if k[0] <= t) - 1); a, b = ks[i], ks[min(i + 1, len(ks) - 1)]; w = 0 if a is b else (t - a[0]) / (b[0] - a[0]); e = w * w * (3 - 2 * w); return tuple(V(*a[1]) * (1 - e) + V(*b[1]) * e), a[2] + (b[2] - a[2]) * e, a[3] + (b[3] - a[3]) * e, a[4] + (b[4] - a[4]) * e
def gal(t0, t1, per):
    def on(t): return max(0, min(1, (t - t0) / .07, (t1 - t) / .07))
    def pe(c, fa):
        b = P2[c]; raspa = [(0, b[0], b[1], 0, 0)] + ([(.22, b[0], b[1], 0, 0), (.38, (-.14, -.06), -16, .10, 0), (.56, (-.14, .52), -24, 0, 22), (.72, (-.14, -.08), -16, .12, 0), (.92, (-.14, .56), -24, 0, 24)] if c == 'foot.R' else [])
        def g(t):
            k = on(t); r = pernas_chave(raspa, t) if t < t1 else (b[0], b[1], 0, 0); d, z = patada((t - t0) / per, fa, 1.05, .40, .26); g_ = ((t - t0) / per + fa) % 1; return ((r[0][0] * (1 - k) + b[0][0] * k, r[0][1] * (1 - k) + (d + .26) * k), r[1], r[2] * (1 - k) + z * k, r[3] * (1 - k) + (40 * (g_ > .40) * (1 - (g_ - .4) / .6)) * k)
        return g
    def cam(t):
        k = on(t); f = (t - t0) / per; d1, z1 = patada(f, .48, .85, .38, .24); d2, z2 = patada(f, .60, .85, .38, .24); return {'mR': (0, (d1 + .02) * k, z1 * k), 'mL': (0, (d2 + .02) * k, z2 * k), 'hips': (13 * k * S(f, .05), 0, 0), 'chest': (13 * k * S(f, .55), 0, 0), 'hW': (5 * k * S(f, .3), 0, 0)}, (0, .04 * k * S(f), .10 * k * S(f, .15))
    return {'foot.R': pe('foot.R', 0.), 'foot.L': pe('foot.L', .12)}, cam
pG, cG = gal(1.12, 2.16, .46)
A['investida'] = golpe(2.85, [(0, 'G'), (.30, dict(hips=(46, 0, 0), chest=(30, 0, 0), hW=(26, 0, 0), **CHAO), (0, .52, -.40)), (.56, dict(hW=(32, 0, -10), chest=(33, 0, -5)), (0, .56, -.42)), (.92, dict(hW=(34, 0, 8), chest=(34, 0, 4), mandibula=(3, 0, 0)), (0, .62, -.44)), (1.10, dict(hW=(30, 0, 0), chest=(34, 0, 0), hips=(48, 0, 0)), (0, .66, -.46)),
    (1.24, dict(hips=(38, 0, 0), chest=(15, 0, 0), hW=(6, 0, 0), mandibula=(18, 0, 0)), (0, .16, -.36), 'acel'), (2.04, dict(hW=(10, 0, 0)), (0, .16, -.36)), (2.16, dict(hips=(20, 0, 0), chest=(-4, 0, 0), hW=(-46, 0, 0), mandibula=(24, 0, 0), mR=(-.72, -.62, .60), mL=(.72, -.62, .60)), (0, -.06, -.16), 'acel'), (2.28, dict(hW=(-52, 0, 0)), (0, -.04, -.14), 'freia'), (2.52, dict(hips=(38, 0, 0), chest=(24, 0, 0), hW=(10, 0, 0), **CHAO), (0, .40, -.42)), (2.85, 'G')], pG, 2, camada=cG)
# punhos: direita, esquerda, e os dois juntos (com atraso, às vezes). Quem bate é o punho, não a testa: ele cruza a altura dos olhos do
# jogador (1,52 m, uns 80 cm à frente dele) durante a janela de acerto e só depois vai ao chão. O tronco dobra pouco e o focinho encara
def soco(r, R=None, L=None, **k):
    """chave com os punhos em coordenadas do mundo (o corpo pode andar sem levar o punho)"""
    for c, m in (('mR', R), ('mL', L)):
        if m: k[c] = tuple(V(*m) - V(*r) + V(*R2))
    return k, r
A['punho1'] = golpe(.96, [(0, 'G'), (.22, dict(hips=(22, 0, -4), chest=(8, 4, -20), hW=(4, 0, 4), mR=(-.86, -.20, 1.50), mL=(.58, -.66, .60)), (0, .32, -.20)), (.44, dict(hips=(10, 0, -10), chest=(-6, -8, -32), hW=(2, 0, 8), mR=(-.62, .16, 2.26), gR=(0, 0, 0), mandibula=(14, 0, 0)), (.04, .36, -.08)),
    (.545, *soco((0, .10, -.12), R=(-.34, -1.04, 1.80), L=(.78, -.30, 1.05), hips=(16, 0, 0), chest=(8, -4, 0), hW=(2, 0, 4), mandibula=(24, 0, 0)), 'acel'), (.59, *soco((0, .04, -.16), R=(.0, -1.30, 1.50), L=(.84, -.12, 1.05), hips=(18, 0, 8), chest=(12, 0, 16)), 'linear'), (.655, *soco((0, .04, -.22), R=(.34, -1.12, 1.12), L=(.86, .06, 1.10), hips=(22, 0, 12), chest=(16, 4, 26), hW=(4, 0, 0)), 'linear'),
    (.725, *soco((0, .10, -.30), R=(.12, -.98, .17), L=(.86, .10, 1.20), hips=(34, 0, 12), chest=(24, 4, 26), hW=(0, 0, 0)), 'freia'), (.96, dict(hips=(28, 0, 10), chest=(12, 4, 26), hW=(4, 0, -4), mR=(-.42, -.90, .42), mL=(.86, -.10, 1.60)), (0, .16, -.22))], {'foot.R': [(0, *P2['foot.R']), (.44, *P2['foot.R']), (.57, (-.16, -.02), -26)], 'foot.L': [(0, *P2['foot.L'])]}, 2)
PF2 = {'foot.R': [(0, (-.16, -.02), -26)], 'foot.L': [(0, *P2['foot.L']), (.22, *P2['foot.L']), (.36, (.16, -.06), 26)]}
A['punho2'] = golpe(.72, [(0, dict(hips=(28, 0, 10), chest=(12, 4, 26), hW=(4, 0, -4), mR=(-.42, -.90, .42), mL=(.86, -.10, 1.60), gL=(0, 0, 0), gR=(0, 0, 0)), (0, .16, -.22)), (.21, dict(hips=(12, 0, 10), chest=(-4, 8, 32), mL=(.80, .10, 1.95), mR=(-.58, -.72, .55)), (-.04, .26, -.10)),
    (.335, *soco((0, .06, -.14), L=(.42, -1.04, 1.66), R=(-.80, -.30, 1.0), hips=(16, 0, 2), chest=(8, 4, 2), hW=(2, 0, -4), mandibula=(24, 0, 0)), 'acel'), (.38, *soco((0, .02, -.18), L=(.0, -1.30, 1.46), R=(-.84, -.10, 1.05), hips=(18, 0, -8), chest=(12, 0, -16)), 'linear'), (.445, *soco((0, .02, -.22), L=(-.40, -1.10, 1.20), R=(-.86, .06, 1.05), hips=(22, 0, -12), chest=(16, -4, -26), hW=(4, 0, 0)), 'linear'),
    (.52, *soco((0, .10, -.28), L=(-.14, -.98, .20), R=(-.80, -.10, .95), hips=(34, 0, -10), chest=(22, -4, -20), hW=(0, 0, 0)), 'freia'), (.72, dict(hips=(24, 0, 0), chest=(8, 0, 0), hW=(2, 0, 0), mL=(.62, -.62, .95), mR=(-.62, -.62, .95)), (0, .10, -.20))], PF2, 2)
PF3 = {'foot.R': [(0, (-.16, -.02), -26), (.9, (-.16, -.02), -26), (1.4, *P2['foot.R'])], 'foot.L': [(0, (.16, -.06), 26), (1.1, (.16, -.06), 26), (1.6, *P2['foot.L'])]}
SOBE = dict(hips=(24, 0, 0), chest=(8, 0, 0), hW=(2, 0, 0), mL=(.62, -.62, .95), mR=(-.62, -.62, .95), gR=(0, 0, 0), gL=(0, 0, 0)); TOPO = dict(hips=(-4, 0, 0), chest=(-18, 0, 0), hW=(-14, 0, 0), mR=(-.30, .06, 2.52), mL=(.30, .06, 2.52), mandibula=(26, 0, 0))
def pf3(d): return {k: [(t + (d if t > 0 else 0), *r) for t, *r in v] for k, v in PF3.items()}
def marreta(t, y=0.):
    """os dois punhos juntos descem pelo meio da tela; t = começo da janela. Depois ficam no chão, com a cara erguida para o jogador"""
    m = lambda x, a, z: dict(R=(-x, a + y, z), L=(x, a + y, z))
    return [(t - .035, *soco((0, .14, -.06), **m(.13, -.98, 1.96), hips=(6, 0, 0), chest=(0, 0, 0), hW=(-2, 0, 0), mandibula=(30, 0, 0)), 'acel'), (t + .005, *soco((0, .08, -.14), **m(.12, -1.27, 1.54), hips=(14, 0, 0), chest=(12, 0, 0), hW=(2, 0, 0)), 'linear'), (t + .05, *soco((0, .06, -.22), **m(.12, -1.20, 1.10), hips=(24, 0, 0), chest=(18, 0, 0)), 'linear'),
        (t + .09, *soco((0, .12, -.34), **m(.24, -1.0, .16), hips=(38, 0, 0), chest=(26, 0, 0), hW=(0, 0, 0), barriga=(8, 0, 0)), 'linear'), (t + .15, *soco((0, .14, -.38), **m(.24, -1.0, .15), hips=(40, 0, 0), chest=(27, 0, 0), hW=(6, 0, 0), barriga=(-4, 0, 0)), 'freia'), (t + .33, dict(barriga=(0, 0, 0), hW=(2, 0, 0)), (0, .16, -.36))]
ofega = lambda t: ({'chest': (2.4 * S(t * 2.2), 0, 0), 'mandibula': (5 * S(t * 2.2), 0, 0)}, (0, 0, 0))
A['punho3'] = golpe(1.85, [(0, SOBE, (0, .10, -.20)), (.42, TOPO, (0, .22, .02)), *marreta(.60), (1.32, dict(chest=(28, 0, 0), hW=(8, 0, 0), mandibula=(14, 0, 0)), (0, .20, -.37)), (1.85, 'G')], PF3, 2, camada=lambda t: ofega(t) if .8 < t < 1.6 else NADA)
A['punho3t'] = golpe(2.4, [(0, SOBE, (0, .10, -.20)), (.40, {**TOPO, 'mR': (-.62, .0, 2.30), 'mL': (.62, .0, 2.30)}, (0, .22, .02)), (.62, {**TOPO, 'chest': (-24, 0, 0), 'hW': (-30, 0, 0), 'mandibula': (34, 0, 0), 'mR': (-.60, .10, 2.34), 'mL': (.60, .10, 2.34)}, (0, .28, .02)), (.98, {**TOPO, 'chest': (-24, 0, 0), 'hW': (-14, 0, 0), 'mR': (-.26, .14, 2.50), 'mL': (.26, .14, 2.50)}, (0, .30, .03)), *marreta(1.14), (1.86, dict(chest=(28, 0, 0), hW=(8, 0, 0), mandibula=(14, 0, 0)), (0, .20, -.37)), (2.4, 'G')], pf3(.54), 2, camada=lambda t: treme(.45, .96, 2.2, 9)(t) if t < 1 else ofega(t) if 1.35 < t < 2.1 else NADA)
# presada: a cabeça some para o lado, baixa, e sobe de gancho
A['presada'] = golpe(1.32, [(0, 'G'), (.22, dict(hips=(48, 4, -10), chest=(30, 8, -18), hW=(24, -16, -18), **CHAO), (-.08, .34, -.42)), (.43, dict(hips=(52, 6, -16), chest=(34, 12, -26), hW=(34, -26, -30), mandibula=(2, 0, 0)), (-.12, .36, -.50)), (.53, dict(hips=(34, 2, -6), chest=(16, 2, -8), hW=(2, -12, -10), mR=(-.70, -.52, .40), mL=(.66, -.62, .36), mandibula=(14, 0, 0)), (-.04, .18, -.35), 'acel'), (.60, dict(hips=(28, 0, 6), chest=(12, -6, 12), hW=(-14, 8, 8), mR=(-.70, -.52, .52), mL=(.66, -.62, .42), mandibula=(24, 0, 0)), (.01, .06, -.31), 'linear'), (.69, dict(hips=(24, 0, 10), chest=(8, -8, 18), hW=(-25, 14, 14)), (.03, .06, -.28), 'linear'), (.84, dict(hW=(-32, 18, 18), hips=(22, 0, 12), chest=(4, -10, 22)), (.05, .10, -.23), 'freia'), (1.08, dict(hips=(36, 0, 4), chest=(20, 0, 6), hW=(0, 6, 6), **CHAO), (.02, .26, -.36)), (1.32, 'G')], {'foot.L': [(0, *P2['foot.L']), (.46, *P2['foot.L']), (.60, (.16, -.10), 24), (.95, (.16, -.10), 24), (1.2, *P2['foot.L'])]}, 2)
# safanão: olha por cima do ombro e varre as costas com o braço esquerdo
A['safanao'] = golpe(1.45, [(0, 'G'), (.24, dict(hips=(30, 0, -8), chest=(18, 0, -26), hW=(4, 0, 34), mL=(-.10, -1.0, .85), mR=(-.62, -.62, .24)), (-.04, .30, -.34)), (.40, dict(hips=(26, 0, -12), chest=(14, 4, -36), hW=(2, 0, 58), mL=(-.40, -.92, 1.05), gL=(0, 0, 0), mandibula=(4, 0, 0)), (-.06, .28, -.32)), (.505, dict(hips=(18, 0, 24), chest=(4, 0, 20), hW=(0, 0, 84), mL=(.92, -.62, 1.10), mR=(-.70, -.30, .60), mandibula=(22, 0, 0)), (.02, .22, -.22), 'acel'), (.55, dict(hips=(14, 0, 46), chest=(0, 0, 48), hW=(0, 0, 108), mL=(1.02, .62, 1.40)), (.05, .22, -.20), 'linear'), (.60, dict(hips=(12, 0, 60), chest=(0, 0, 62), hW=(4, 0, 124), mL=(.42, 1.12, 1.42)), (.06, .24, -.20), 'linear'), (.68, dict(hips=(12, 0, 66), chest=(2, 0, 72), hW=(4, 0, 132), mL=(-.16, 1.16, 1.28)), (.06, .24, -.20), 'linear'), (.84, dict(chest=(4, 0, 74), mL=(-.40, 1.08, 1.10)), (.06, .22, -.22), 'freia'), (1.12, dict(hips=(28, 0, 24), chest=(16, 0, 26), hW=(4, 0, 50), mL=(.90, -.10, .60), mR=(-.62, -.66, .30)), (.02, .28, -.32)), (1.45, 'G')], {'foot.L': [(0, *P2['foot.L']), (.36, *P2['foot.L']), (.56, (.22, .42), 74), (1.0, (.22, .42), 74), (1.3, *P2['foot.L'])], 'foot.R': [(0, *P2['foot.R']), (.42, *P2['foot.R']), (.60, (-.10, .10), 20), (1.05, (-.10, .10), 20), (1.35, *P2['foot.R'])]}, 2)
# agarrão: fica de pé, braços escancarados, urra; e fecha
ABRE = dict(hips=(-6, 0, 0), chest=(-16, 0, 0), hW=(-8, 0, 0), mR=(-1.12, -.24, 1.96), mL=(1.12, -.24, 1.96), gR=(1, 0, 0), gL=(1, 0, 0), rR=(0, 0, -40), rL=(0, 0, 40), mandibula=(34, 0, 0), pR=(-.4, .5, -1), pL=(.4, .5, -1))
A['agarra'] = golpe(2.75, [(0, 'G'), (.26, dict(hips=(46, 0, 0), chest=(26, 0, 0), hW=(14, 0, 0), mR=(-.70, -.50, .40), mL=(.70, -.50, .40)), (0, .36, -.44)), (.64, ABRE, (0, .24, .0)), (.86, dict(chest=(-22, 0, 0), hW=(-22, 0, 0), mR=(-1.14, -.06, 2.06), mL=(1.14, -.06, 2.06)), (0, .28, .02)), (1.14, dict(chest=(-20, 0, 0), hW=(-2, 0, 0), mR=(-1.16, .02, 1.96), mL=(1.16, .02, 1.96), mandibula=(20, 0, 0)), (0, .34, -.05)),
    (1.28, dict(hips=(24, 0, 0), chest=(20, 0, 0), hW=(4, 0, 0), mR=(-.70, -1.0, 1.36), mL=(.70, -1.0, 1.36)), (0, -.30, -.22), 'acel'), (1.36, dict(mR=(-.16, -1.10, 1.30), mL=(.16, -1.06, 1.42), gR=(.2, 0, 0), gL=(.2, 0, 0), hips=(26, 0, 0), mandibula=(10, 0, 0)), (0, -.36, -.25), 'linear'), (1.52, dict(mR=(.10, -.86, 1.20), mL=(-.10, -.90, 1.34), gR=(0, 0, 0), gL=(0, 0, 0), hW=(18, 0, 0), chest=(28, 0, 0)), (0, -.40, -.30), 'freia'), (1.80, dict(hips=(34, 6, 0), chest=(30, 6, 6), hW=(24, 6, 10), mR=(-.10, -.95, .95), mL=(.20, -.90, 1.0), rR=(0, 0, 0), rL=(0, 0, 0)), (.03, -.34, -.36)), (2.10, dict(hips=(40, -4, 0), chest=(28, -4, -6), hW=(14, -4, -12), mR=(-.55, -.80, .30), mL=(.55, -.80, .35), mandibula=(18, 0, 0)), (-.03, -.05, -.38)), (2.75, 'G')],
    {'foot.R': [(0, *P2['foot.R']), (.36, *P2['foot.R']), (.60, (-.12, .20), -30), (1.55, (-.12, .20), -30), (1.78, (-.14, -.16), -24), (2.1, (-.14, -.16), -24), (2.45, *P2['foot.R'])], 'foot.L': [(0, *P2['foot.L']), (.40, *P2['foot.L']), (.64, (.14, .06), 26), (1.12, (.14, .06), 26), (1.28, (.10, -.56), 14), (1.95, (.10, -.56), 14), (2.3, *P2['foot.L'])]}, 2, camada=treme(.70, 1.12, 2., 9))
PEGO = dict(hips=(0, 0, 0), chest=(-4, 0, 0), hW=(4, 0, 0), mR=(-.27, -1.0, 1.74), mL=(.27, -1.0, 1.74), gR=(.45, 0, 0), gL=(.45, 0, 0), rR=(0, 0, 0), rL=(0, 0, 0), pR=(-1, .4, -.6), pL=(1, .4, -.6), mandibula=(8, 0, 0))
A['segurando'] = golpe(2.9, [(0, dict(hips=(26, 0, 0), chest=(20, 0, 0), hW=(6, 0, 0), mR=(-.24, -1.06, 1.26), mL=(.24, -1.06, 1.30), gR=(.4, 0, 0), gL=(.4, 0, 0), pR=(-1, .4, -.6), pL=(1, .4, -.6)), (0, -.32, -.24)), (.34, PEGO, (0, .0, -.05), 'passa'), (.60, dict(hW=(10, 8, -8)), (0, -.02, -.05)), (.95, dict(hW=(-2, -8, 9), mandibula=(3, 0, 0)), (0, .02, -.05)), (1.25, dict(hW=(-26, 0, 0), chest=(-14, 0, 0), mandibula=(34, 0, 0)), (0, .10, -.03)), (1.46, dict(hW=(-30, 0, 0), chest=(-17, 0, 0)), (0, .12, -.03)), (1.58, dict(hW=(30, 0, 0), chest=(16, 0, 0), hips=(6, 0, 0), mandibula=(4, 0, 0)), (0, -.08, -.08), 'acel'), (1.74, dict(hW=(10, 0, 0), chest=(4, 0, 0), hips=(0, 0, 0)), (0, .0, -.06), 'freia'),
    (2.06, dict(hips=(-2, 0, -16), chest=(-10, 0, -40), hW=(0, 0, -14), mR=(-.80, -.42, 1.98), mL=(-.24, -.70, 1.98), mandibula=(14, 0, 0)), (-.05, .14, -.10)), (2.18, dict(hips=(12, 0, 14), chest=(18, 0, 30), hW=(6, 0, 0), mR=(-.16, -1.14, 1.60), mL=(.42, -1.08, 1.60), gR=(1, 0, 0), gL=(1, 0, 0), mandibula=(24, 0, 0)), (.02, -.26, -.16), 'acel'), (2.32, dict(mR=(.0, -1.10, 1.25), mL=(.60, -.96, 1.25)), (.03, -.30, -.20), 'freia'), (2.9, 'G')], {'foot.R': [(0, (-.12, .20), -30), (2.35, (-.12, .20), -30), (2.7, *P2['foot.R'])], 'foot.L': [(0, (.10, -.56), 14), (.10, (.10, -.56), 14), (.34, (.12, -.14), 20), (2.05, (.12, -.14), 20), (2.18, (.10, -.46), 14), (2.5, (.10, -.46), 14), (2.8, *P2['foot.L'])]}, 2)
# salto: afunda, some para cima, cai de punhos
A['salto'] = golpe(2.35, [(0, 'G'), (.34, dict(hips=(56, 0, 0), chest=(26, 0, 0), hW=(-10, 0, 0), mR=(-.62, -.66, .18), mL=(.62, -.66, .18), mandibula=(2, 0, 0)), (0, .36, -.60)), (.56, dict(hips=(58, 0, 0), hW=(-16, 0, 0)), (0, .36, -.64)), (.68, dict(hips=(4, 0, 0), chest=(-8, 0, 0), hW=(-24, 0, 0), mR=(-.88, .10, .95), mL=(.88, .10, .95), mandibula=(26, 0, 0)), (0, .06, .02), 'acel'), (.94, dict(hips=(2, 0, 0), chest=(-14, 0, 0), hW=(6, 0, 0), mR=(-.56, -.10, 2.36), mL=(.56, -.10, 2.36)), (0, .08, .0)), (1.18, dict(hips=(14, 0, 0), chest=(-8, 0, 0), hW=(24, 0, 0), mR=(-.32, -.10, 2.46), mL=(.32, -.10, 2.46)), (0, .12, .0)), *marreta(1.31, .06), (1.90, dict(barriga=(0, 0, 0), chest=(28, 0, 0), hW=(8, 0, 0)), (0, .20, -.42)), (2.35, 'G')],
    {'foot.R': [(0, *P2['foot.R'], 0, 0), (.62, *P2['foot.R'], 0, 0), (.78, (-.12, .34), -30, .10, 50), (1.0, (-.18, .10), -30, .34, 30), (1.22, (-.18, .16), -34, .20, 10), (1.31, (-.22, .24), -40, 0, 0), (1.8, (-.22, .24), -40, 0, 0), (2.1, *P2['foot.R'], 0, 0)], 'foot.L': [(0, *P2['foot.L'], 0, 0), (.62, *P2['foot.L'], 0, 0), (.78, (.12, .30), 30, .10, 50), (1.0, (.18, -.06), 30, .42, 20), (1.22, (.18, .10), 34, .20, 10), (1.31, (.22, .18), 40, 0, 0), (1.9, (.22, .18), 40, 0, 0), (2.2, *P2['foot.L'], 0, 0)]}, 2)
A['aberto2'] = golpe(2.8, [(0, 'G'), (.14, dict(hips=(20, 0, 0), chest=(-6, 0, 10), hW=(-34, 10, 16), mR=(-.80, -.50, 1.0), mL=(.85, -.55, 1.10), gR=(.7, 0, 0), gL=(.7, 0, 0), mandibula=(32, 0, 0)), (0, .56, -.22), 'freia'), (.40, dict(hips=(34, 6, 0), chest=(10, 6, -8), hW=(0, 16, -14), mR=(-.76, -.62, .60), mL=(.76, -.66, .70)), (.05, .50, -.32)), (.64, dict(hips=(60, 0, 0), chest=(20, 0, 0), hW=(30, 0, 10), mR=(-.74, -.84, .16), mL=(.74, -.88, .16), gR=(1, 0, 0), gL=(1, 0, 0), barriga=(8, 0, 0)), (0, .40, -.62), 'acel'), (.78, dict(barriga=(-3, 0, 0)), (0, .40, -.58), 'freia'), (1.3, dict(hW=(36, 0, -8), barriga=(0, 0, 0), mandibula=(26, 0, 0)), (0, .40, -.61)), (1.95, dict(hW=(32, 0, 10)), (0, .40, -.60)), (2.16, dict(hW=(10, 14, -22), chest=(18, 0, -6))), (2.30, dict(hW=(8, -14, 24), chest=(18, 0, 6))), (2.46, dict(hW=(4, 8, -12), chest=(20, 0, 0), hips=(50, 0, 0)), (0, .38, -.50)), (2.8, 'G')], fase=2, camada=lambda t: ({'chest': (3.4 * S(t * 1.8), 0, 0), 'mandibula': (6 * S(t * 1.8, .1), 0, 0), 'hW': (3 * S(t * 1.8, .2), 0, 0)}, (0, 0, .014 * S(t * 1.8))) if .85 < t < 2.1 else NADA)
# morte: ergue-se, dá um passo, segura a barriga, cai de joelhos e fica ali, respirando mal
JOE = {'foot.R': [(0, *P2['foot.R'], 0, 0), (.34, *P2['foot.R'], 0, 0), (.62, (-.12, -.08), -24, 0, 0), (1.12, (-.12, -.08), -24, 0, 0), (1.34, (-.10, .52), -10, .04, 62)], 'foot.L': [(0, *P2['foot.L'], 0, 0), (.62, *P2['foot.L'], 0, 0), (.86, (.12, .30), 26, 0, 0), (1.14, (.12, .30), 26, 0, 0), (1.36, (.10, .56), 10, .04, 62)]}
SENTA = dict(hips=(8, 0, 0), chest=(20, 0, 0), hW=(16, 0, 0), mR=(-.24, -.60, 1.26), mL=(.50, -.52, .62), mandibula=(12, 0, 0))
A['morre'] = golpe(3.2, [(0, 'G'), (.20, dict(hips=(0, 0, 6), chest=(-18, 0, 14), hW=(-30, 6, 14), mR=(-.95, -.10, 1.55), mL=(.92, -.24, 1.72), gR=(1, 0, 0), gL=(1, 0, 0), mandibula=(34, 0, 0)), (0, .30, -.10), 'freia'), (.50, dict(hips=(6, 4, -4), chest=(-2, 4, -8), hW=(-8, 8, -8), mR=(-.50, -.60, 1.45), mL=(.55, -.62, 1.35)), (-.04, .18, -.12)), (.78, dict(hips=(14, -4, 0), chest=(16, -4, 4), hW=(14, -6, 6), mR=(-.20, -.80, 1.30), mL=(.22, -.80, 1.20), gR=(.4, 0, 0), gL=(.4, 0, 0), mandibula=(14, 0, 0)), (.03, .08, -.12)), (1.12, dict(hips=(6, 0, 0), chest=(4, 0, 0), hW=(-14, 0, 0), mandibula=(22, 0, 0)), (0, .06, -.14)), (1.36, dict(hips=(4, 0, 0), chest=(24, 0, 0), hW=(26, 0, 0), mR=(-.24, -.66, 1.28), mL=(.26, -.68, 1.16), barriga=(12, 0, 0)), (0, .04, -.52), 'acel'), (1.52, dict(barriga=(-4, 0, 0), chest=(14, 0, 0), hW=(8, 0, 0)), (0, .04, -.48), 'freia'), (1.85, dict(hips=(2, 0, 0), chest=(6, 0, -4), hW=(-6, 0, -6), barriga=(0, 0, 0)), (0, .06, -.50)), (2.35, SENTA, (0, .08, -.53)), (3.2, dict(hW=(12, 0, 4), chest=(18, 0, 2)), (0, .08, -.53))], JOE, 2, camada=lambda t: ({'chest': (2.4 * S(t * .8), 0, 0), 'hW': (2 * S(t * .8, .2), 0, 0)}, (0, 0, 0)) if t > 1.6 else NADA)
FIMJ = {k: [(0, *v[-1][1:])] for k, v in JOE.items()}; FALA = {**SENTA, 'gR': (.4, 0, 0), 'gL': (.4, 0, 0)}
def fala(t):
    D = 3.6; b = S(t * 2 / D); return soma({**G2, **FALA, 'hips': (8, 0, 0), 'hW': (4, 0, 2), 'chest': (17, 0, 2)}, {'chest': (3.4 * b, 0, 1.5 * S(t / D)), 'hW': (-2 * b - 4 * bump(t, 1.6, .5), 5 * S(t / D, .2), 4 * S(t / D)), 'mandibula': (7 * abs(S(t * 5 / D)) * (.5 + .5 * S(t * 3 / D)), 0, 0), 'barriga': (6 * S(t * 2 / D, .2), 0, 0), 'papada': (5 * b, 0, 0)}), (0, .08, -.53 + .012 * b)
A['fala'] = (3.6, 1, pernas(lambda t: resolve(*fala(t), 2), FIMJ, P2))
A['tomba'] = golpe(2.3, [(0, {**FALA, 'chest': (17, 0, 2), 'hW': (4, 0, 2)}, (0, .08, -.53)), (.45, dict(hips=(0, 4, 0), chest=(2, 6, -4), hW=(-22, 8, -6), mR=(-.40, -.50, 1.10), mL=(.55, -.45, .80), mandibula=(20, 0, 0)), (.02, .14, -.51)), (.80, dict(hips=(10, 6, 0), chest=(12, 6, -4), hW=(10, 14, -10)), (.0, .06, -.53)), (1.14, dict(hips=(74, 8, 4), chest=(10, 6, 6), hW=(74, 22, 30), mR=(-.62, -1.15, .16), mL=(.80, -.62, .14), gR=(.9, 0, 0), gL=(.7, 0, 0), barriga=(12, 0, 0), mandibula=(16, 0, 0)), (.0, -.10, -.60), 'acel'), (1.26, dict(barriga=(-6, 0, 0), hips=(70, 6, 4)), (0, -.10, -.55), 'freia'), (1.42, dict(barriga=(3, 0, 0), hips=(75, 8, 4)), (0, -.10, -.60), 'suave'), (1.7, dict(barriga=(0, 0, 0), mandibula=(20, 0, 0))), (2.3, dict(hips=(76, 8, 4), hW=(76, 26, 34), chest=(12, 7, 7)), (0, -.10, -.61))], {k: [(0, *v[-1][1:]), (.82, *v[-1][1:]), (1.14, (v[-1][1][0], .74), v[-1][2], .02, 74)] for k, v in JOE.items()}, 2)

# ================================================================== exportação
def enxuga(nome):
    """arredonda o JSON: milímetro e milésimo bastam"""
    f = os.path.join(OUT, nome + '.json'); d = json.load(open(f)); d['p'] = [round(x, 3) for x in d['p']]; d['n'] = [round(x, 2) for x in d['n']]; d['g'] = [int(x) if x in (0, 1) else x for x in d['g']]; d['w'] = [round(x, 2) for x in d['w']]
    for a in d['anims'].values(): a['q'] = {k: [round(x / 2) for x in q] for k, q in a['q'].items()}
    json.dump(d, open(f, 'w'), separators=(',', ':')); print(f'## {nome}.json {os.path.getsize(f) // 1024} KB, {len(d["anims"])} clipes, {d["tris"]} tris')
if __name__ == '__main__':
    so = os.environ.get('SO', '')
    if so:       # SO=clipe,clipe ou SO=tudo: refaz só a animação, sem repintar (rascunho rápido)
        sc = reset(); ad = bpy.data.armatures.new('barao_rig'); arm = bpy.data.objects.new('barao_rig', ad); sc.collection.objects.link(arm); bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT')
        for b, par, h, t in bones:
            e = ad.edit_bones.new(b); e.head, e.tail = h, t
            if par: e.parent = ad.edit_bones[par]
        bpy.ops.object.mode_set(mode='OBJECT'); f = os.path.join(OUT, 'barao.json'); d = json.load(open(f)); q = anims if so == 'tudo' else {k: anims[k] for k in so.split(',')}; r = bake_anims(arm, bones, q, sc)
        for a in r.values(): a['q'] = {k: [round(x / 2) for x in v] for k, v in a['q'].items()}
        d['anims'].update(r); d['anims'] = {k: d['anims'][k] for k in anims if k in d['anims']}; json.dump(d, open(f, 'w'), separators=(',', ':')); print(f'## animação refeita: {len(q)} clipes, {os.path.getsize(f) // 1024} KB')
    else: build('barao', parts(), bones, 768, anims=anims, expo=.20); enxuga('barao')
