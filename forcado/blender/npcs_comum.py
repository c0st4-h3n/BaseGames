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
def rosto(c, o, h, vs, pele, pele2, labio='#6e3a34', cabelo='#4a4038', ex=.165, ez=.515, boca=.14, sobr=(.605, .022, .0, .0), barba=0., rugas=.4, olheira=.6, suave=.35, sorriso=0., extra=None, seed=0, naso=.6, narina=.9):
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
    bo = (v > vs[5]) * (v < vs[7]) * sm(boca + .06, boca + .02, A); c.over(rgb('#1c0608'), bo * fr); c.dark(sm(.008, .0, np.minimum(np.abs(v - vs[5]), np.abs(v - vs[7]))) * sm(boca + .02, boca - .01, A) * fr, .85)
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
def dentes(c, col='#c9b98a', n=9): c.col(rgb(col) * .8, rgb(col), c.noise(30)); c.dark(sm(.32, .48, np.abs((c.u * n) % 1 - .5)), .85); c.dark(sm(.55, 1., c.v), .6)

class Cabeca:
    """Cabeca(o, h, linhas={nome: {campo: valor}}, larg, ...): o = ponto do queixo no eixo da cabeça; h = altura.
    .pecas, .ossos (palp, queixo) e .sup(ang, z, fora) = ponto na superfície, para encostar cabelo, chapéu, tapa-olho."""
    def __init__(s, o, h, linhas=None, larg=1., fundo=1., boca=.15, sorriso=0., olho=dict(r=.066, ex=.165, sai=.40, dentro=0.), palp=dict(tilt=0., cut=.35), osso='head', res=1.5, tinta=None, dente=dict(), quadrado=.88, ang=52, cor_olho=dict(), brilho=.45, so_olho=None, tufo=None):
        s.o, s.h, s.osso = V(*o), h, osso; cp = ('zf', 'zb', 'w', 'f', 'b', 'nariz', 'asa', 'orb'); L = []
        for n, v in LINHAS.items(): d = dict(zip(cp, v)); d.update((linhas or {}).get(n, {})); d['n'] = n; L.append(d)
        s.L = L; an = np.radians(ANG); G_ = np.zeros((len(L), len(an), 3)); ig = [l['n'] for l in L]
        for i, l in enumerate(L):
            for j, a in enumerate(an):
                sa, ca, g = math.sin(a), math.cos(a), abs(ANG[j]); q = lambda x: math.copysign(abs(x) ** quadrado, x); x = l['w'] * larg * q(sa); f = l['f']
                if l['n'] == 'oco': f -= .10 * float(np.interp(g, [0, 19, 32], [1, .95, 0]))
                y = -(f if ca > 0 else l['b'] * fundo) * q(ca); y -= l['nariz'] * float(np.interp(g, [0, 8, 19, 32], [1, .62, l['asa'], 0])); y += l['orb'] * float(np.interp(g, [8, 19, 32, 50, 75], [0, .55, 1, .6, 0]))
                k = float(sm(35., 125., g)); z = l['zf'] + (l['zb'] - l['zf']) * k
                if 4 <= i <= 8: z += sorriso * min(1.2, abs(x) / boca) ** 2 * float(np.interp(g, [0, 32, 60, 80], [1, 1, .5, 0]))
                G_[i, j] = (x, y, z)
        s.G = G_; frente = slice(4, 13); d = np.linalg.norm(np.diff(G_[:, frente], axis=0), axis=2).mean(1) + 1e-4; vs = np.concatenate([[0], np.cumsum(d)]); alt = vs[-1] * h; vs = vs / vs[-1]; du = np.linalg.norm(np.diff(G_[12], axis=0), axis=1); us = np.concatenate([[0], np.cumsum(du)]); per = us[-1] * h; us = us / us[-1]; s.vs = vs
        m, n = G_.shape[:2]; F, U_ = [], []
        for i in range(m - 1):
            for j in range(n - 1):
                f = [i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j]; uv = [(us[j], vs[i]), (us[j + 1], vs[i]), (us[j + 1], vs[i + 1]), (us[j], vs[i + 1])]
                if i == m - 2: f = f[:3]; uv = uv[:3]
                F.append(f); U_.append(uv)
        B = []; wj = {0: ([0, 32, 50, 75], [.5, .4, .2, 0]), 1: ([0, 32, 50, 75, 105], [1, 1, .8, .3, 0]), 2: ([0, 32, 50, 75, 105], [1, 1, .75, .3, 0]), 3: ([0, 32, 50, 75, 105], [1, .9, .6, .2, 0]), 4: ([0, 19, 32, 50, 75], [1, 1, .6, .3, 0]), 5: ([0, 8, 19, 32, 50, 75], [1, 1, .85, .35, .12, 0]), 6: ([0, 8, 19, 32, 50, 75], [.5, .5, .42, .2, .06, 0])}
        for i in range(m):
            for j in range(n): w = float(np.interp(abs(ANG[j]), *wj[i])) if i in wj else 0.; B.append({osso: 1 - w, 'queixo': w} if w > 0 else {osso: 1.})
        t = dict(pele='#b09078', pele2='#5a3a30'); t.update(tinta or {}); tw = lambda p: s.o + V(*p) * h
        R_ = Part('rosto', [tw(p) for p in G_.reshape(-1, 3)], F, U_, (per, alt), B, 'rosto', res=res, angle=ang, o=tuple(s.o), h=h, vs=[float(x) for x in vs], ex=olho.get('ex', .165), ez=L[14]['zf'], boca=boca, sorriso=sorriso, **t); s.pecas = [R_]
        r = olho['r']; ez = L[14]['zf']; ex = olho.get('ex', .165); s.olhos = []
        for k, lado in ((-1, '.R'), (1, '.L')):
            if so_olho and lado != so_olho: continue
            sf = s.sup(k * 32, ez, 0, unid=True); c0 = V(k * ex, sf[1] + r * (1 - olho.get('sai', .4)) - .0, ez); dr = V(k * olho.get('fora', .10), -1, olho.get('cima', 0.)); co = dict(cor_olho); s.olhos.append(tw(c0)); at = tuple(tw(c0))
            e = eye('olho' + lado, at, tuple(dr), r * h, osso, ('#fff', '#000'), n=10, glow=brilho); e.paint = 'olho_h'; e.kw = co; s.pecas.append(e); s.pecas.append(lid('palp' + lado, at, tuple(dr), r * h, 'palp', 'pele', tilt=k * palp.get('tilt', 0.), cut=palp.get('cut', .35), n=6, col=t['pele'], col2=t['pele2'], lv=palp.get('lv', .8)))
        dn = dict(z0=.236, z1=.196, f=.392, can=0., col='#c9b98a', n=9); dn.update(dente)
        if dente is not None:
            aa = np.radians(np.linspace(-26, 26, 13)); W = L[7]['w'] * larg; lin = lambda z, f, pt: [tw((W * math.sin(a), -f * math.cos(a), z - (dn['can'] if pt and i in (3, 9) else 0) - (dn['can'] * .25 if pt and i in (2, 4, 8, 10) else 0))) for i, a in enumerate(aa)]
            s.pecas.append(grid('dentes', [lin(dn['z1'], dn['f'] - .008, True), lin(dn['z0'], dn['f'], False)], bone=osso, paint='dentes', col=dn['col'], n=dn['n'], res=1.4, lv=1.2))
        s.ossos = [('queixo', osso, tuple(tw((0, .10, .34))), tuple(tw((0, -.35, .05)))), ('palp', osso, tuple(tw((0, s.sup(32, ez, 0, unid=True)[1] + r * (1 - olho.get('sai', .4)), ez))), tuple(tw((0, -.5, ez))))]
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
            if fala: p['queixo'] = (boca(t, dur, fala, seed), 0, 0)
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
