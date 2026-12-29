"""Peças comuns dos NPCs de gente: cabeça esculpida com boca que abre, pálpebras que piscam, cabelo, mãos por alvo (IK), voz.
Coordenadas do rosto em alturas de cabeça: queixo z=0, topo z=1, x para os lados, frente = -y."""
from kit import *; from mats import *; from anima import *

ANG = [-180, -140, -105, -75, -50, -32, -19, -8, 0, 8, 19, 32, 50, 75, 105, 140, 180]
#          z frente, z atrás, meia largura, frente, atrás, nariz, asa do nariz, órbita
LINHAS = dict(gola=(.10, .17, .20, .15, .24, 0, 0, 0), queixo0=(.0, .20, .25, .33, .28, 0, 0, 0), queixo=(.065, .24, .285, .405, .32, 0, 0, 0), sulco=(.145, .28, .315, .385, .35, 0, 0, 0), labio_i=(.182, .30, .325, .418, .365, 0, 0, 0),
    boca_i=(.208, .31, .33, .402, .37, 0, 0, 0), oco=(.210, .312, .33, .402, .37, 0, 0, 0), boca_s=(.212, .314, .33, .407, .37, 0, 0, 0), labio_s=(.242, .33, .335, .424, .38, 0, 0, 0), filtro=(.283, .36, .34, .405, .39, .012, .2, 0),
    narina=(.306, .38, .345, .405, .40, .075, .36, 0), ponta=(.345, .41, .35, .405, .41, .13, .26, 0), maca=(.42, .46, .362, .41, .42, .088, .10, .004), palp_i=(.472, .50, .362, .41, .425, .058, .06, .035), olho=(.515, .53, .355, .412, .43, .036, .05, .058),
    palp_s=(.556, .565, .35, .42, .43, .024, .05, .034), sobr=(.60, .60, .345, .438, .43, .012, .3, -.012), testa=(.72, .71, .338, .418, .42, 0, 0, 0), alto=(.86, .84, .275, .325, .35, 0, 0, 0), topo0=(.955, .945, .165, .19, .21, 0, 0, 0), topo=(1., 1., .0, .0, .0, 0, 0, 0))
def seg(X, Z, a, b):
    """distância a um segmento (pinta rugas e vincos)"""
    ex, ey = b[0] - a[0], b[1] - a[1]; wx, wy = X - a[0], Z - a[1]; t = np.clip((wx * ex + wy * ey) / (ex * ex + ey * ey), 0, 1); return np.hypot(wx - ex * t, wy - ey * t)

@painter
def rosto(c, o, h, vs, pele, pele2, labio='#6e3a34', cabelo='#4a4038', ex=.165, ez=.515, boca=.14, sobr=(.605, .022, .0, .0), barba=0., rugas=.4, olheira=.6, suave=.35, sorriso=0., extra=None, seed=0, naso=.6, narina=.9, vd=None):
    X = (c.x - o[0]) / h; Y = (c.y - o[1]) / h; Z = (c.z - o[2]) / h; A = np.abs(X); fr = sm(.02, -.12, Y); PAINT['skin'](c, col=pele, col2=pele2, seed=seed, wr=.6); c.C = c.C * (1 - suave) + suave * rgb(pele)
    zm = .21 + sorriso * np.clip(A / boca, 0, 1.3) ** 2
    c.over(rgb('#8a4a3c') * .8, (sm(.10, .0, np.hypot(A - .22, Z - .40)) * .28 + sm(.09, .0, np.hypot(X, Z - .33)) * .3) * fr); c.dark(sm(.13, .02, np.hypot((A - .27) * 1.2, (Z - .30) * .8)) * fr, .38)
    if barba: c.over(rgb(cabelo) * .7, sm(.40, .28, Z + A * -.25) * (1 - sm(.05, .0, np.abs(Z - .22)) * (A < boca)) * (.35 + .65 * c.noise(60, 2, 5)) * barba)
    c.dark(sm(.045, .0, np.abs(A - .07 - .05 * sm(.40, .33, Z))) * sm(.285, .33, Z) * sm(.60, .52, Z) * fr, .5); c.mul(1 + .3 * sm(.028, .0, A) * sm(.32, .36, Z) * sm(.62, .55, Z) * fr)
    e = np.hypot((A - ex) / 1.35, (Z - ez) / 1.); c.dark(sm(.135, .045, e) * fr, olheira); c.dark(sm(.012, .0, np.abs(np.hypot((A - ex) / 1.35, (Z - ez + .0)) - .105)) * (Z < ez) * fr, .45); c.over(rgb('#5a2430') * .8, sm(.09, .055, e) * fr * .5)
    zb = sobr[0] + sobr[2] * (A - ex) - 3.2 * (A - ex) ** 2 + sobr[3]; m = sm(sobr[1], sobr[1] * .35, np.abs(Z - zb) * (1 + 1.2 * sm(.2, .30, A))) * sm(.055, .075, A) * sm(.30, .255, A) * fr; c.over(rgb(cabelo) * (.45 + .9 * c.streak(46, 40, 2, 5)[:, None]), m * .95); c.H += .006 * m
    for a, b, k in (((.095, .335), (boca + .045, .235), naso), ((boca + .045, .235), (boca + .035, .15), naso * .6)): d = seg(A, Z, a, b); c.dark(sm(.022, .0, d) * fr, k); c.H -= .004 * sm(.02, 0, d) * fr; c.mul(1 + .35 * k * sm(.045, .025, d) * (d > .02) * (A > .1) * fr)
    d = seg(A, Z, (boca - .015, .212 + sorriso * .8), (boca + .03, .214 + sorriso * 1.5 + .012)); c.dark(sm(.014, .0, d) * fr, .9)
    if rugas:
        w = c.noise(10, 3, 9); c.dark(sm(.55, .95, np.sin((Z + .02 * w + .3 * (A - .1) ** 2) * 150)) * sm(.63, .66, Z) * sm(.83, .78, Z) * fr, rugas * .8); c.dark(sm(.5, .95, np.sin((Z - ez) * 150 / (1 + 0 * A) + 0)) * sm(.255, .28, A) * sm(.36, .33, A) * sm(.07, .05, np.abs(Z - ez)) * fr, rugas); c.dark(sm(.5, .9, np.sin(A * 260)) * sm(.08, .05, A) * sm(.05, .03, np.abs(Z - .60)) * fr * (A > .02), rugas * .8)
        c.dark(sm(.5, .95, np.sin(X * 210 + w * 3)) * sm(.04, .02, np.abs(Z - .262)) * (A < boca) * fr, max(0, rugas - .5) * 1.4)
    # lábios pela linha da malha: entre labio_i e boca_i, boca_s e labio_s
    v = c.v; lb = sm(vs[4] - .004, vs[4] + .003, v) * (v < vs[5]) + (v > vs[7]) * sm(vs[8] + .001, vs[8] - .006, v); c.over(rgb(labio) * (.6 + .8 * c.noise(40, 2, 8)[:, None]), lb * sm(boca + .02, boca - .01, A) * fr * .8)
    bo = (v > vs[5]) * (v < vs[7]) * sm(boca + .06, boca + .02, A); c.over(rgb('#1c0608'), bo * fr)
    if vd: c.over(rgb(labio) * .7, bo * fr * np.maximum(sm(vd[0], vs[5], v), sm(vd[1], vs[7], v)) * .8)
    c.dark(sm(.008, .0, np.minimum(np.abs(v - vs[5]), np.abs(v - vs[7]))) * sm(boca + .02, boca - .01, A) * fr, .85)
    c.dark(sm(.03, .0, np.hypot(A - .042, (Z - .312) * 1.6)) * (Y < -.40), narina)
    if extra: extra(c, X, Y, Z)
@painter
def cabelo(c, col='#4a4038', col2=None, seed=0, fios=60, k=1.): a = rgb(col); b = rgb(col2) if col2 else a * .28; s = c.streak(fios, 3., 3, seed); c.col(b, a * 1.5, sm(.3, .68, s)); c.H += .016 * s; c.mul(.62 + .7 * c.streak(fios * .35, 1.4, 2, seed + 7)); blotch(c, 14, .5 * k, seed)
@painter
def pelo(c, col='#5a5552', seed=0): a = rgb(col); s = c.streak(70, 9, 3, seed); c.col(a * .22, a * 1.6, sm(.3, .7, s)); c.H += .02 * s; blotch(c, 16, .8, seed)
@painter
def olho_h(c, iris='#c8a040', fundo='#d8cdb4', ri=.52, rp=.22, veia=.4):
    d = 1 - c.v; a = 2 * math.pi * c.u; X, Y_ = d * np.sin(a), d * np.cos(a); n = fbm(np.stack([X * 6, Y_ * 6, d * 0], -1), 3); c.col(rgb(fundo) * .72, rgb(fundo), n); c.over(rgb('#8a2a24'), sm(.55, 1.0, d) * (.35 + .65 * n) * veia); i = rgb(iris); r = np.hypot(X, Y_)
    c.over(i * (.55 + .9 * fbm(np.stack([np.cos(a) * 4, np.sin(a) * 4, r * 2], -1), 2)[:, None]), sm(ri + .03, ri - .03, r)); c.dark(sm(.09, .02, np.abs(r - ri)), .75); c.dark(sm(rp + .03, rp - .03, r), .97); c.over(V(1, 1, 1), sm(.11, .05, np.hypot(X - .18, Y_ + .2)) * .9); c.dark(sm(.82, 1., d), .8)
@painter
def dentes(c, col='#c9b98a', n=9, baixo=False): c.col(rgb(col) * .7, rgb(col), c.noise(30)); f = np.abs((c.u * n) % 1 - .5); c.dark(sm(.26, .47, f), .95); c.mul(1.1 - .5 * f); c.dark(sm(.55, 0., c.v) if baixo else sm(.45, 1., c.v), .7)

# malha fina do rosto: as facetas são as das LINHAS acima (só divididas), com canto de boca de verdade, lábio com volume, boca oca e sobrancelha solta para as caretas
COL = [0, 4, 8, 13, 19, 25, 32, 40, 50, 62, 75, 105, 140, 180]; FINO = [-c for c in COL[:0:-1]] + COL; CANTO = 25
FILAS = ['gola', 'queixo0', 'queixo', 'sulco', 'labio_i', 'labio_ic', 'boca_i', 'dent_i', 'oco', 'dent_s', 'boca_s', 'labio_sc', 'labio_s', 'filtro', 'narina', 'ponta', 'maca0', 'maca', 'palp_i', 'olho', 'palp_s', 'sobr', 'sobr1', 'testa', 'alto', 'topo0', 'topo']
PUXA = dict(queixo=.2, sulco=.6, labio_i=1, labio_ic=1, boca_i=1, dent_i=1, oco=1, dent_s=1, boca_s=1, labio_sc=1, labio_s=1, filtro=.55, narina=.1)              # quanto cada fila acompanha o canto da boca
#  peso da mandíbula por ângulo: 0, 13, 19, canto, 32, 50, 75, 105
MAND = dict(gola=(.5, .48, .45, .42, .4, .2, 0, 0), queixo0=(1, 1, 1, 1, 1, .8, .3, 0), queixo=(1, 1, 1, 1, 1, .75, .3, 0), sulco=(1, 1, .98, .93, .84, .5, .16, 0), labio_i=(1, 1, .93, .74, .55, .28, .07, 0), labio_ic=(1, .98, .86, .56, .42, .2, .05, 0), boca_i=(1, .96, .8, .42, .32, .15, .03, 0),
    dent_i=(1, .96, .8, .42, .32, .15, .03, 0), oco=(.5, .5, .46, .42, .32, .15, .03, 0), dent_s=(0, .04, .14, .42, .32, .15, .03, 0), boca_s=(0, .04, .14, .42, .32, .15, .03, 0), labio_sc=(0, .02, .09, .28, .24, .11, .02, 0), labio_s=(0, 0, .04, .16, .17, .08, .01, 0), filtro=(0, 0, 0, .06, .09, .05, 0, 0))
class Cabeca:
    """Cabeca(o, h, linhas={nome: {campo: valor}}, larg, ...): o = ponto do queixo no eixo da cabeça; h = altura.
    .pecas, .ossos (queixo, palp com palp.R/.L e palpi.R/.L embaixo, olho.R/.L) e .sup(ang, z, fora) = ponto na superfície, para encostar cabelo, chapéu, tapa-olho.
    As caretas (web/rosto.js) saem em Part.m: bico largo fecha lab_s lab_i fv sorri triste nojo sob_d sob_f franze bochecha queixinho lingua."""
    def __init__(s, o, h, linhas=None, larg=1., fundo=1., boca=.15, sorriso=0., olho=dict(r=.066, ex=.165, sai=.40, dentro=0.), palp=dict(tilt=0., cut=.35), osso='head', res=1.5, tinta=None, dente=dict(), quadrado=.88, ang=52, cor_olho=dict(), brilho=.45, so_olho=None, tufo=None, labio=1., lingua='#8e4c46', palpi=dict()):
        s.o, s.h, s.osso, s.boca, s.sorriso = V(*o), h, osso, boca, sorriso; cp = ('zf', 'zb', 'w', 'f', 'b', 'nariz', 'asa', 'orb'); L = []
        for n, v in LINHAS.items(): d = dict(zip(cp, v)); d.update((linhas or {}).get(n, {})); d['n'] = n; L.append(d)
        s.L = L; an = np.radians(ANG); G_ = np.zeros((len(L), len(an), 3)); li = {l['n']: i for i, l in enumerate(L)}; s.li = li
        for i, l in enumerate(L):
            for j, a in enumerate(an):
                sa, ca, g = math.sin(a), math.cos(a), abs(ANG[j]); q = lambda x: math.copysign(abs(x) ** quadrado, x); x = l['w'] * larg * q(sa); f = l['f']
                y = -(f if ca > 0 else l['b'] * fundo) * q(ca); y -= l['nariz'] * float(np.interp(g, [0, 8, 19, 32], [1, .62, l['asa'], 0])); y += l['orb'] * float(np.interp(g, [8, 19, 32, 50, 75], [0, .55, 1, .6, 0]))
                k = float(sm(35., 125., g)); z = l['zf'] + (l['zb'] - l['zf']) * k
                if 4 <= i <= 8: z += sorriso * min(1.2, abs(x) / boca) ** 2 * float(np.interp(g, [0, 32, 60, 80], [1, 1, .5, 0]))
                G_[i, j] = (x, y, z)
        s.G = G_; F_ = s.fina(labio); s.F = F_; fi = {n: i for i, n in enumerate(FILAS)}; frente = slice(FINO.index(-50), FINO.index(50) + 1); d = np.linalg.norm(np.diff(F_[:, frente], axis=0), axis=2).mean(1) + 1e-4
        d[fi['boca_i']:fi['boca_s']] *= .4; vs = np.concatenate([[0], np.cumsum(d)]); alt = vs[-1] * h; vs = vs / vs[-1]; du = np.linalg.norm(np.diff(F_[fi['maca']], axis=0), axis=1); us = np.concatenate([[0], np.cumsum(du)]); per = us[-1] * h; us = us / us[-1]; s.vs = [float(vs[fi[n]]) for n in LINHAS]
        m, n = F_.shape[:2]; F, U_ = [], []; dentro = lambda i, j: FILAS[i] in ('dent_i', 'oco', 'dent_s', 'boca_s') and abs(FINO[j]) >= CANTO; id_ = lambda i, j: (fi['boca_i'] if dentro(i, j) else i) * n + j        # do canto da boca para fora os lábios são uma pele só
        for i in range(m - 1):
            for j in range(n - 1):
                q = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)][:3 if i == m - 2 else 4]; f, uv = [], []
                for a, b in q:
                    k = id_(a, b)
                    if k not in f: f.append(k); uv.append((us[b], vs[a]))
                if len(f) > 2: F.append(f); U_.append(uv)
        s.peso = np.array([[float(np.interp(abs(g), [0, 13, 19, CANTO, 32, 50, 75, 105], MAND[r])) if r in MAND else 0. for g in FINO] for r in FILAS]); B = [{osso: 1 - w, 'queixo': w} if w > 0 else {osso: 1.} for w in s.peso.ravel()]
        t = dict(pele='#b09078', pele2='#5a3a30'); t.update(tinta or {}); tw = lambda p: s.o + V(*p) * h; s.tw = tw
        R_ = Part('rosto', [tw(p) for p in F_.reshape(-1, 3)], F, U_, (per, alt), B, 'rosto', res=res, angle=ang, o=tuple(s.o), h=h, vs=s.vs, vd=(float(vs[fi['dent_i']]), float(vs[fi['dent_s']])), ex=olho.get('ex', .165), ez=L[li['olho']]['zf'], boca=boca, sorriso=sorriso, **t); s.pecas = [R_]; ez = L[li['olho']]['zf']; s.ez = ez; R_.m = {k: d.reshape(-1, 3) * h for k, d in s.caretas().items()}
        r = olho['r']; ex = olho.get('ex', .165); s.olhos = []; oss = []
        for k, lado in ((-1, '.R'), (1, '.L')):
            if so_olho and lado != so_olho: continue
            sf = s.sup(k * 32, ez, 0, unid=True); c0 = V(k * ex, sf[1] + r * (1 - olho.get('sai', .4)) - .0, ez); dr = V(k * olho.get('fora', .10), -1, olho.get('cima', 0.)); co = dict(cor_olho); s.olhos.append(tw(c0)); at = tuple(tw(c0)); fr_ = tuple(tw(c0 + V(0, -.2, 0)))
            e = eye('olho' + lado, at, tuple(dr), r * h, 'olho' + lado, ('#fff', '#000'), n=10, glow=brilho); e.paint = 'olho_h'; e.kw = co; s.pecas.append(e); s.pecas.append(lid('palp' + lado, at, tuple(dr), r * h, 'palp' + lado, 'pele', tilt=k * palp.get('tilt', 0.), cut=palp.get('cut', .35), n=6, col=t['pele'], col2=t['pele2'], lv=palp.get('lv', .8))); s.pecas[-1].ao = .50     # guardada sob a sobrancelha a pálpebra sairia preta; fechada ela pega luz
            if palpi is not None: q = lid('palpi' + lado, at, tuple(dr), r * h * palpi.get('r', 1.), 'palpi' + lado, 'pele', tilt=180 - k * palpi.get('tilt', 0.), cut=palpi.get('cut', .58), n=6, col=t['pele'], col2=t['pele2'], lv=palpi.get('lv', .62)); q.two = False; q.ao = .46; s.pecas.append(q)
            oss += [('olho' + lado, osso, at, fr_), ('palp' + lado, 'palp', at, fr_), ('palpi' + lado, osso, at, fr_)]
        dn = dict(z0=.244, z1=.194, can=0., col='#c9b98a', n=9, dentro=.030); dn.update(dente or {}); c = slice(FINO.index(0), FINO.index(62) + 1); fl = F_[fi['boca_s'], c]; zb = lambda x: float(np.interp(abs(x), fl[:, 0], fl[:, 2])) - .2105; yb = lambda x: float(np.interp(abs(x), fl[:, 0], fl[:, 1]))      # os dentes acompanham a curva do lábio, por dentro
        if dente is not None:
            xx = np.linspace(-1, 1, 13) * boca * .86; lin = lambda z, q, pt: [tw((x, yb(x) + q, z + .6 * zb(x) - (dn['can'] if pt and i in (3, 9) else 0) - (dn['can'] * .25 if pt and i in (2, 4, 8, 10) else 0))) for i, x in enumerate(xx)]
            s.pecas.append(grid('dentes', [lin(dn['z1'], dn['dentro'] + .006, True), lin(dn['z0'], dn['dentro'], False)], bone=osso, paint='dentes', col=dn['col'], n=dn['n'], res=2.4, lv=dn.get('lv', 1.1))); s.pecas[-1].ao = .55; bi = np.linspace(-1, 1, 9) * boca * .74
            s.pecas.append(grid('dentes_i', [[tw((x, yb(x) + dn['dentro'] + q, z + .6 * zb(x))) for x in bi] for z, q in ((.176, .010), (dn.get('zi', .209), .014))], bone='queixo', paint='dentes', col=dn['col'], n=max(3, dn['n'] - 2), baixo=True, res=2., lv=dn.get('lv', 1.1) * .8)); s.pecas[-1].ao = .5
        lg = boca * .62; f0 = L[li['boca_s']]['f']; T_ = [[(lg * x * w_, -(f0 - r_), z - .010 * abs(x) ** 2) for x in (-1, -.55, 0, .55, 1)] for r_, w_, z in ((.24, 1., .186), (.15, 1., .200), (.085, .86, .204), (.050, .6, .200), (.044, .5, .184))]
        g = grid('lingua', [[tw(p) for p in l] for l in T_[::-1]], bone='queixo', paint='pele', col=lingua, col2='#3a1416', lv=.75, res=1.); g.m = {'lingua': np.array([[(0, -.018 * k, .040 * k)] * 5 for k in (1., 1.05, .7, .2, 0)]).reshape(-1, 3) * h}; g.ao = .5; s.pecas.append(g)
        s.ossos = [('queixo', osso, tuple(tw((0, .10, .34))), tuple(tw((0, -.35, .05)))), ('palp', osso, tuple(tw((0, s.sup(32, ez, 0, unid=True)[1] + r * (1 - olho.get('sai', .4)), ez))), tuple(tw((0, -.5, ez))))] + oss
    def fina(s, labio):
        """grade fina [FILAS][FINO] em alturas de cabeça"""
        li, G_ = s.li, s.G; gg = np.linspace(0, 75, 301); H = {}
        def lin(n, g): return V(*[np.interp(g, ANG, G_[li[n]][:, q]) for q in range(3)])
        for n in li: xs = np.array([lin(n, a)[0] for a in gg]); H[n] = float(gg[min(300, int(np.searchsorted(xs, s.boca)))])
        base = dict(labio_ic=('labio_i', 'boca_i', .5), dent_i=('boca_i', 'boca_i', 0), oco=('boca_i', 'boca_s', .5), dent_s=('boca_s', 'boca_s', 0), labio_sc=('boca_s', 'labio_s', .45), maca0=('ponta', 'maca', .5), sobr1=('sobr', 'testa', .42)); R_ = np.zeros((len(FILAS), len(FINO), 3))
        for i, n in enumerate(FILAS):
            a, b, t = base.get(n, (n, n, 0)); th = H[a] * (1 - t) + H[b] * t; k = PUXA.get(n, 0)
            for j, g in enumerate(FINO): u = abs(g); q = math.copysign(float(np.interp(u, [0, CANTO, 75, 180], [0, CANTO + (th - CANTO) * k, 75, 180])), g); R_[i, j] = lin(a, q) * (1 - t) + lin(b, q) * t
        f = {n: i for i, n in enumerate(FILAS)}; bi, bs = R_[f['boca_i']].copy(), R_[f['boca_s']].copy()
        for j, g in enumerate(FINO):
            u = abs(g); t = max(0., 1 - (u / CANTO) ** 2.4); c = (bi[j] + bs[j]) / 2; vol = labio * t ** .6
            for n, dy, dz in (('boca_i', 0, -.0016), ('dent_i', .040, -.011), ('oco', .19, .002), ('dent_s', .040, .011), ('boca_s', 0, .0016)): R_[f[n], j] = c + V(0, dy * t, dz * t)
            R_[f['labio_ic'], j] += V(0, -.013 * vol, 0); R_[f['labio_sc'], j] += V(0, -.010 * vol, 0); R_[f['labio_i'], j] += V(0, .004 * vol, 0)
        return R_
    def caretas(s):
        """deslocamentos de cada careta na grade fina, em alturas de cabeça. Frente é -y; .R é x negativo."""
        G_ = s.F; X, Z = G_[..., 0], G_[..., 2]; A = np.abs(X); sg = np.sign(X); f = {n: i for i, n in enumerate(FILAS)}; bo = s.boca; fre = np.array([1. if abs(g) <= 75 else 0. for g in FINO])[None]; zc = .21 + s.sorriso; zs = s.L[s.li['sobr']]['zf']; ez = s.ez
        fila = lambda **k: np.array([k.get(n, 0.) for n in FILAS])[:, None] * fre; TODA = fila(queixo=.12, sulco=.45, labio_i=1, labio_ic=1, boca_i=1, dent_i=1, oco=1, dent_s=1, boca_s=1, labio_sc=1, labio_s=1, filtro=.5, narina=.1)
        SUP = fila(boca_s=1, dent_s=1, labio_sc=.95, labio_s=.72, filtro=.25, oco=.3); INF = fila(boca_i=1, dent_i=1, labio_ic=.95, labio_i=.68, sulco=.2, oco=.3); tc = np.cos(np.pi / 2 * np.clip(A / bo, 0, 1)); o = np.zeros_like(X); g = lambda cx, cz, rx, rz: np.exp(-(((A - cx) / rx) ** 2 + ((Z - cz) / rz) ** 2)) * fre
        def corre(dx):
            """anda dx para fora ao longo da própria fila: o y acompanha a curva do rosto"""
            dy = np.zeros_like(X)
            for i in range(len(FILAS)): r = f['boca_s'] if FILAS[i] in ('dent_i', 'oco', 'dent_s') else i; c = slice(FINO.index(0), FINO.index(75) + 1); xs, ys = G_[r, c, 0], G_[r, c, 1]; dy[i] = np.interp(A[i] + dx[i], xs, ys) - np.interp(A[i], xs, ys)
            return dy
        def D(dx=o, dy=o, dz=o): return np.stack([sg * dx, corre(dx) + dy, dz], -1)
        fx = np.where(A <= bo, A / bo, np.array(sm(bo * 2.1, bo, A)) * np.array([float(sm(56, 27, abs(g))) for g in FINO])[None]); M = {}
        M['bico'] = D(-.50 * bo * fx * TODA, -.050 * TODA * np.exp(-(A / (1.1 * bo)) ** 2), .020 * tc * fila(boca_s=1, dent_s=1, labio_sc=.8, labio_s=.25) - .018 * tc * fila(boca_i=1, dent_i=1, labio_ic=.8, labio_i=.2))
        M['largo'] = D(.034 * fx ** 1.2 * TODA, .004 * TODA * tc, -.004 * tc * fila(labio_s=1, labio_sc=.6) + .004 * tc * fila(labio_i=1, labio_ic=.6))
        M['fecha'] = D(o, tc ** .5 * fila(boca_s=.012, labio_sc=.016, labio_s=.004, boca_i=.012, labio_ic=.017, labio_i=.004), tc ** .5 * fila(labio_s=-.008, labio_sc=-.008, labio_i=.007, labio_ic=.006, boca_i=.001, boca_s=.001))
        t7 = tc ** .7; M['lab_s'] = D(o, .008 * t7 * SUP, .036 * t7 * SUP); M['lab_i'] = D(o, -.006 * t7 * INF, -.036 * t7 * INF)
        M['fv'] = D(o, tc ** .5 * fila(boca_i=.034, dent_i=.034, labio_ic=.026, labio_i=.008), tc ** .5 * fila(boca_i=.016, dent_i=.016, labio_ic=.020, labio_i=.012, sulco=.004))
        for lado, k in (('.R', -1), ('.L', 1)):
            h = np.array(sm(-.035, .05, X * k)); gc = g(bo, zc, .080, .070) * h * np.maximum(TODA, .35 * fila(maca0=1, ponta=1, narina=1)); ch = g(.215, .385, .090, .060) * h
            M['sorri' + lado] = D(.026 * gc + .010 * ch, .004 * gc - .016 * ch, .040 * gc + .016 * ch); M['triste' + lado] = D(-.006 * gc, o, -.036 * gc - .004 * ch)
            n = g(.075, .325, .045, .045) * h; u = np.exp(-((A - .55 * bo) / (.42 * bo)) ** 2) * h * fila(boca_s=1, dent_s=1, labio_sc=1, labio_s=.8, filtro=.4, oco=.3); p = g(.055, .45, .05, .055) * h
            M['nojo' + lado] = D(.006 * n, -.006 * p, .022 * n + .034 * u + .008 * ch + .006 * p); baixo = np.array(sm(ez - .02, zs - .01, Z))
            M['sob_d' + lado] = D(o, -.004 * g(.085, zs, .07, .05) * h, .042 * g(.080, zs + .01, .075, .065) * h * baixo); M['sob_f' + lado] = D(o, o, .038 * g(.235, zs + .01, .085, .065) * h * baixo)
        b = g(.085, zs, .055, .05); M['franze'] = D(-.020 * b, -.014 * b, -.012 * b); b = g(.235, .27, .10, .085); M['bochecha'] = np.stack([sg * .030 * b, -.018 * b, o], -1); b = g(0, .09, .12, .055); M['queixinho'] = D(o, -.010 * b - .014 * tc * INF, .020 * b + .015 * tc * INF)
        # do canto para fora, os vértices repetidos não existem na malha: zera para não pesar no arquivo
        fora = np.array([[n in ('dent_i', 'oco', 'dent_s', 'boca_s') and abs(c) >= CANTO for c in FINO] for n in FILAS]); return {k: np.where(fora[..., None], 0, d) for k, d in M.items()}
    def sup(s, ang, z, fora=0., unid=False):
        """ponto da superfície no ângulo (graus, 0 = frente, + = esquerda dele) e altura z (0..1), afastado `fora` (em alturas de cabeça)"""
        ang = (ang + 180) % 360 - 180; j = max(0, min(len(ANG) - 2, int(np.searchsorted(ANG, ang, 'right')) - 1)); k = (ang - ANG[j]) / (ANG[j + 1] - ANG[j]); col = s.G[:, j] * (1 - k) + s.G[:, j + 1] * k; ii = [i for i in range(9, len(s.L))]; zz = [col[i][2] for i in ii]; p = V(*[np.interp(z, zz, [col[i][q] for i in ii]) for q in range(3)]); p[2] = min(z, 1.) if z >= zz[0] else z
        n = V(p[0], p[1] * .9, max(0, z - .55) * 1.1); n /= np.linalg.norm(n) + 1e-9; p = p + n * fora; return p if unid else s.o + p * s.h
    def casca(s, nome, linha, topo=1., fora=.03, borda=.012, n=14, m=5, paint='cabelo', osso=None, de=-180, ate=180, onda=0., **kw):
        """casca por cima do crânio, da linha (função ang -> z) até o topo: cabelo, lenço, capuz"""
        A_ = np.linspace(de, ate, n + 1); rows = []
        for i in range(m + 1): t = i / m; e = borda + (fora - borda) * min(1, t * 3); rows.append([s.sup(a, linha(a) + (topo - linha(a)) * t ** .8, e + onda * math.sin(a * .11 + i)) for a in A_])
        if topo >= 1: rows[-1] = [s.o + V(0, .01, 1 + fora) * s.h] * (n + 1)
        p = grid(nome, rows, bone=osso or s.osso, paint=paint, **kw)
        if topo >= 1:
            for q in range(n): f = (m - 1) * n + q; p.f[f] = p.f[f][:3]; p.uv[f] = p.uv[f][:3]
        return p
@painter
def pele(c, **k): PAINT['skin'](c, **k)
def orelha(cb, lado, s=1., ang=98, z=.44, osso=None, **kw):
    k = 1 if lado == '.L' else -1; b = cb.sup(k * ang, z, -.01); h = cb.h * s; o = V(k * .5, .85, .1); o /= np.linalg.norm(o); up = V(0, .15, 1.)
    return loft('orelha' + lado, [(b - up * .09 * h, .018 * h, .015 * h), (b - up * .05 * h + o * .02 * h, .035 * h, .03 * h), (b + up * .03 * h + o * .05 * h, .03 * h, .062 * h), (b + up * .11 * h + o * .055 * h, .022 * h, .06 * h), (b + up * .15 * h + o * .03 * h, 0, 0)], n=6, bone=osso or cb.osso, paint='pele', front=(k * .3, 1, 0), **kw)

# ------------------------------------------------------------------ mãos por alvo
def quadro2(d, n): d = V(*d) / np.linalg.norm(d); n = V(*n); n = n - d * n.dot(d); n /= np.linalg.norm(n) + 1e-9; return np.stack([d, n, np.cross(d, n)], 1)
def giro(eixo, g): u = V(*eixo) / np.linalg.norm(eixo); return np.array(Matrix.Rotation(rad(g), 3, Vector(u)))
class Maos:
    """mãos guiadas por alvo. Maos(E, R=(pulso, d, palma), L=(...)): d = direção dos dedos e palma no repouso.
    m(f, R=[(t, dict(p=(x,y,z), d=, n=, c=cotovelo, f=(dedos, pontas, polegar)), ease)], L=função(t)->dict, em='chest', laco=False).
    p é o pulso na posição de repouso do osso `em` (acompanha o tronco) ou no mundo com em='mundo'. O que faltar vem do repouso."""
    def __init__(s, E, **lados): s.E = E; s.l = {k: dict(p=V(*w), d=V(*d), n=V(*n)) for k, (w, d, n) in lados.items()}
    def base(s, k): o = s.l[k]; sg = -1 if k == 'R' else 1; return dict(p=tuple(o['p']), d=tuple(o['d'] / np.linalg.norm(o['d'])), n=tuple(o['n']), c=(sg * .55, .75, -.55), f=(0, 0, 0))
    def __call__(s, f, em='chest', laco=False, atraso=0., **lados):
        E = s.E; fs = {}
        for k, ks in lados.items():
            if callable(ks): fs[k] = lambda t, ks=ks, k=k: {**s.base(k), **ks(t)}
            else: cur = chaves([(q[0], {**s.base(k), **q[1]}, None, *(q[2:3])) for q in ks], laco); fs[k] = lambda t, cur=cur: cur(t)[0]
        ems = em if isinstance(em, dict) else {k: em for k in lados}; off = {k: {'chest': 0.}.get(k, 0.) for k in lados}
        def h(t):
            pose, raiz = f(t); pose = dict(pose)
            for k, g in fs.items():
                q = g(t); o = s.l[k]; e = ems.get(k, 'chest'); P, Q = E.fk(pose, raiz); alvo = V(*q['p']); ori = quadro2(q['d'], q['n']) @ quadro2(o['d'], o['n']).T; cot = V(*q['c'])
                if e != 'mundo': alvo = P[e] + Q[e] @ (alvo - E.b[e][1]); ori = Q[e] @ ori; cot = Q[e] @ cot
                a, b, c = f'arm.{k}', f'fore.{k}', f'hand.{k}'; h0, k0, f0 = E.b[a][1], E.b[b][1], E.b[c][1]; u = (f0 - h0) / np.linalg.norm(f0 - h0); p0 = (k0 - h0) - u * (k0 - h0).dot(u); E.ik(pose, raiz, a, b, c, alvo, cot, ori, polo0=tuple(p0))
                if f'dedos.{k}' in E.b:
                    sd = np.cross(o['d'] / np.linalg.norm(o['d']), o['n']); fd, fp, fo = q['f']; pose[f'dedos.{k}'] = giro(sd, fd); pose[f'pontas.{k}'] = giro(sd, fp)
                    if abs(fo) > .01: pose[f'polegar.{k}'] = giro(o['d'] / np.linalg.norm(o['d']), fo * (1 if k == 'R' else -1))
            return pose, raiz
        return h
def mao(lado, pulso, d, palma, paint='pele', s=1., curl=(20, 24), **kw):
    """mão viva já com o osso hand.X: devolve (peças, ossos extras dedos/pontas/polegar)"""
    P, B = mao_viva(lado, pulso, d, palma, paint, s, curl, pref='hand', **kw); return P, [b for b in B if not b[0].startswith('hand')]
def boca(t, dur, amp=13, seed=0, pausas=.35):
    """abertura da mandíbula em graus: sílabas irregulares que fecham em laço"""
    x = t / dur; r = np.random.default_rng(seed + 3); n = int(round(dur * 4.6)); k = sum(math.sin(2 * math.pi * (x * (n + d) + p)) * a for d, p, a in zip((0, -2, 3, -5), r.random(4), (.5, .35, .3, .25))); e = .5 + .5 * math.sin(2 * math.pi * (x * max(1, round(dur / 1.7)) + r.random())); return amp * max(0., k + .28) * min(1., max(0., (e - pausas * .45) * 2.4))
def troca(E, bones, extras, tira=()): return [b for b in bones if b[0] not in tira] + list(extras)
def exporta(nome, *a, **k): build(nome, *a, **k)

# ------------------------------------------------------------------ clipes
import kit as _kit
_assa0 = _kit.bake_anims
def _assa(arm, bones, anims, sc, fps=16):
    """gestos lentos a 16 quadros/s (o jogo interpola); meta fps=24 nos rápidos. Economiza um terço do arquivo."""
    r = {}
    for n, a in anims.items(): m = dict(a[3]) if len(a) > 3 else {}; q = m.pop('fps', fps); r.update(_assa0(arm, bones, {n: (*a[:3], m)}, sc, q))
    return r
_kit.bake_anims = _assa
K = lambda p=None, d=None, n=None, f=None, c=None: {a: b for a, b in dict(p=p, d=d, n=n, f=f, c=c).items() if b is not None}
def espelha_mao(m): return {k: (v if k == 'f' else (-v[0], v[1], v[2])) for k, v in m.items()}
class Ator:
    """monta clipes: corpo por chaves + respiração + mandíbula + cabeça atrasada, pés plantados, mãos por alvo.
    pes: pés de repouso (todos os clipes partem deles); em: a que osso cada mão obedece; repouso: mão parada."""
    def __init__(s, E, M, pes, repouso, em=None, resp=1., ritmo=3.4, atrasos=None): s.E, s.M, s.pes, s.rep, s.em, s.resp, s.ritmo, s.atr = E, M, pes, repouso, em or {'R': 'chest', 'L': 'chest'}, resp, ritmo, {'head': .09, **(atrasos or {})}
    def corpo(s, dur, ks, fala=0, seed=0, resp=None, laco=True, extra=None):
        f = chaves(ks, laco) if isinstance(ks, list) else ks; r = s.resp if resp is None else resp; n = max(1, round(dur / s.ritmo)); w = lambda t: 1. if laco else min(1, t / .4, (dur - t) / .4)
        def g(t):
            b = S(t * n / dur) * r * w(t); p = {'chest': (1.2 * b, 0, .5 * S(t * n / dur, .3) * w(t)), 'hips': (0, .5 * S(t / dur, .1) * w(t), 0), 'head': (-.7 * b + (1.6 * S(t * 3 / dur, .2) if fala else 0), 0, 0)}
            q = extra(t) if extra else ({}, (0, 0, 0)); return soma(p, q[0]), tuple(V(.004 * S(t / dur, .1) * w(t), 0, .003 * b) + V(*q[1]))
        return arrasta(mais(f, g), s.atr, dur if laco else None)
    def clipe(s, dur, ks, R=None, L=None, laco=1, fala=0, seed=0, resp=None, em=None, pes=None, extra=None, **meta):
        f = planta(s.E, s.corpo(dur, ks, fala, seed, resp, bool(laco), extra), {**s.pes, **(pes or {})}); return (dur, laco, s.maos(f, R, L, laco, em), meta)
    def maos(s, f, R=None, L=None, laco=1, em=None): return s.M(f, em={**s.em, **(em or {})}, laco=bool(laco), R=R if R is not None else (lambda t: s.rep['R']), L=L if L is not None else (lambda t: s.rep['L']))
def cabo(lado, p, h, d, f=None, c=None):
    """mão fechada num cabo que aponta para h (saindo do lado do polegar); d = para onde vão os nós dos dedos (aproximado)"""
    h = V(*h) / np.linalg.norm(h); d = V(*d); d = d - h * d.dot(h); d /= np.linalg.norm(d); sd = h if lado == 'R' else -h; return K(tuple(p), tuple(d), tuple(np.cross(sd, d)), f, c)
def caixa(nome, c, t, R=None, **kw):
    """bloco facetado de centro c e tamanho t"""
    x, y, z = V(*t) / 2; p = loft(nome, [((0, 0, -z), 0, 0), ((0, 0, -z * .999), x * 1.414, y * 1.414, (0, 0, 1)), ((0, 0, z * .999), x * 1.414, y * 1.414, (0, 0, 1)), ((0, 0, z), 0, 0)], n=4, phase=.5, angle=30, **kw); p.v = (p.v @ (np.eye(3) if R is None else np.array(R)).T) + V(*c); return p
def muda_ossos(bones, **novos): return [(n, p, *novos[n.replace('.', '_')]) if n.replace('.', '_') in novos else (n, p, h, t) for n, p, h, t in bones]
