"""As animacoes dos moradores: 12 poses por segundo, uma chave por pose, sem nada no meio.

Cada gesto e uma lista de poses fortes, `chaves(b, quantas, (pose, {parametros}), ...)`: o que nao for dito continua como na anterior, e
entre duas o corpo acelera e freia. O mesmo gesto serve para os 16; o jeito de cada um vem de `b.jeito`:

  tempo   multiplica o numero de poses (preguica 2, angola 0.8)       vivo  tamanho dos pulos e dos bracos
  peso    quanto amassa ao pisar e cair                               solta onde a mao fica parada
  passo   metros por passada inteira de um pe; poses_passo, alto_pe, ginga, bracos, peito: ver andar()
  olhada  [(pose, vira, baixa, inclina)]: para onde olha parado       danca nome da danca; abana = quanto o rabo balanca

Parametros de pose: ver BASE e onde() em moradores.py. Angulo positivo: incl e cab[0] para a frente, giro e cab[2] para a esquerda dele.
"""
import math, random
from moradores import An, BASE, FPS, Mistura, SECOS, SOLTA, SOLTAS, globais, pose

LACOS = ('parado', 'andar', 'conversar', 'trabalhar', 'comer', 'dancar', 'sentar')
NOMES = ('parado', 'andar', 'acenar', 'conversar', 'presente', 'trabalhar', 'comer', 'dancar', 'sentar', 'assustar', 'comemorar')


# ------------------------------------------------------------------ de poses fortes para uma pose por quadro
def misturar(a, b, u):
    if u <= 0 or a == b: return a
    if u >= 1: return b
    if isinstance(a, (int, float)): return a + (b - a) * u
    if isinstance(a, Mistura) or isinstance(b, Mistura) or isinstance(a[0], str) or isinstance(b[0], str):
        if not isinstance(a, Mistura) and not isinstance(b, Mistura) and a[0] == b[0]: return (a[0],) + tuple(misturar(x, y, u) for x, y in zip(a[1:], b[1:]))
        return Mistura(a, b, u)
    return tuple(misturar(x, y, u) for x, y in zip(a, b))


def chaves(b, n, *ks, laco=False, tempo=None):
    tp = b.j('tempo', 1.) if tempo is None else tempo; n = max(4, round(n * tp)); solta = b.j('solta', SOLTA)
    atual = dict(BASE, mao_e=solta, mao_d=solta, ferr=b.ferr, ferr_d=b.j('ferr_d', (0, 0, 0))); K = []
    for t, p in ks:
        p = dict(p)
        for m in ('mao_e', 'mao_d'):
            if m in p and p[m] is None: p[m] = solta
        for m, x in (('ferr', b.ferr), ('ferr_d', b.j('ferr_d', (0, 0, 0)))):
            if m in p and p[m] is None: p[m] = x
        if 'maos' in p: x = p.pop('maos'); p['mao_e'] = p['mao_d'] = solta if x is None else x
        atual = dict(atual, **p); t = round(t * tp); K.append((max(t, K[-1][0] + 1) if K else t, atual))
    if laco: K.append((max(n, K[-1][0] + 1), K[0][1])); n = K[-1][0]
    out = []
    for f in range(n):
        i = max(k for k in range(len(K)) if K[k][0] <= f) if f >= K[0][0] else 0
        if i == len(K) - 1: out.append(dict(K[-1][1])); continue
        (t0, p0), (t1, p1) = K[i], K[i + 1]; u = (f - t0) / (t1 - t0); u = u * u * (3 - 2 * u); out.append({k: p0[k] if k in SECOS else misturar(p0[k], p1[k], u) for k in p0})
    return out


def soma(q, **k):
    """Soma um tanto ao que a pose ja tem."""
    for n, x in k.items(): q[n] = tuple(a + c for a, c in zip(q[n], x)) if isinstance(x, tuple) else q[n] + x
    return q


def sobras(b, qs, laco):
    """O que e mole chega atrasado: orelha e rabo respondem ao corpo da pose anterior. E o animador nunca acerta igual duas vezes."""
    n = len(qs); rn = random.Random(len(qs) * 31 + sum(map(ord, b.id))); vel = []
    for i in range(n):
        a, q = qs[i - 1] if i or laco else qs[0], qs[i]; vel.append((max(-.12, min(.12, (q['pulo'] - a['pulo']) + .6 * (q['quadril'] - a['quadril']))), max(-25, min(25, q['cab'][0] + q['incl'] - a['cab'][0] - a['incl'])), max(-40, min(40, q['giro'] - a['giro'] + .4 * (q['cab'][2] - a['cab'][2])))))
    mole, m2 = b.j('orelha_mole', 1.), b.j('rabo_mole', 1.)
    for i, q in enumerate(qs):
        (v, c, g), (v1, c1, g1) = vel[i], vel[i - 1] if i or laco else (0, 0, 0); o = q['orelha']; p = mole * (-210 * v - .5 * c); s = mole * (90 * abs(v) + 60 * max(0, -v1))
        q['orelha'] = tuple((x + max(-38, min(38, p)), y + s) for x, y in o); q['rabo'] = tuple(x + y for x, y in zip(q['rabo'], (m2 * -170 * v, 0, m2 * -.7 * g))); q['rabo2'] = tuple(x + y for x, y in zip(q['rabo2'], (m2 * -230 * v1, 0, m2 * -.9 * g1)))
        soma(q, incl=rn.uniform(-.5, .5), cab=(rn.uniform(-.6, .6), rn.uniform(-.6, .6), rn.uniform(-.5, .5)))
    return qs


# ------------------------------------------------------------------ gestos de todos
def parado(b):
    """2 s: enche o peito uma vez e olha em volta com pausas. A olhada e o jeito de cada um."""
    olha = b.j('olhada', [(0, 0, 0, 0), (3, 0, 0, 0), (6, 24, 0, 2), (11, 27, 1, 2), (13, 0, 7, 0), (15, -20, 0, -2), (21, -23, 1, -2), (24, 0, 0, 0)]); fim = olha[-1][0]
    qs = chaves(b, fim, *[(t, dict(cab=(x, i, v), giro=v * .16)) for t, v, x, i in olha[:-1]], laco=True); n = len(qs); ab = b.j('abana', 0); ar = b.j('ar', 1.); vezes = b.j('folegos', 1); tique = b.j('orelha_tique', ())
    for f, q in enumerate(qs):
        a = 2 * math.pi * f / n; r = .5 - .5 * math.cos(a * vezes); soma(q, quadril=-.010 + .012 * r, sx=.012 * math.sin(a), sz=(-.012 + .036 * r) * ar, incl=(1.5 - 3 * r) * ar, tomba=1.4 * math.sin(a), cab=(-2. * r, 0, 0))
        for m, s in (('mao_e', 1), ('mao_d', -1)):
            if not isinstance(q[m], Mistura) and not isinstance(q[m][0], str): q[m] = tuple(x + y for x, y in zip(q[m], (.05 * r, 0, .06 * r)))
        soma(q, rabo=(0, 0, ab * math.sin(a * b.j('abana_vezes', 2))), rabo2=(0, 0, ab * 1.3 * math.sin(a * b.j('abana_vezes', 2) - .8)))
        for t, qual, graus in tique:
            if f == round(t * b.j('tempo', 1.)): o = [list(x) for x in q['orelha']]; o[qual][0] += graus; q['orelha'] = tuple(map(tuple, o))
        q['olho'] = int(int(f * fim / n + 1e-6) in b.j('pisca_em', ()))
    return b.j('mania', lambda b, qs: qs)(b, qs)


def andar(b):
    """Dois passos. Enquanto apoiado, o pe anda para tras sempre o mesmo tanto por pose: na velocidade certa, ele nao escorrega."""
    if b.j('anda', '') == 'pulo': return andar_pulando(b)
    n, S = b.j('poses_passo', 8), b.j('passo', .26) * b.k; h = n // 2; vivo, peso = b.j('vivo', 1.), b.j('peso', 1.); b.anda = S / h * FPS; S = S / b.u; alto = b.j('alto_pe', .10); solta = b.j('solta', SOLTA)
    gin, br, peito = b.j('ginga', 3.), b.j('bracos', .42), b.j('peito', 5.); cat = b.j('cabeceio', 0.)
    sobe = An.canal((0, -.020), (.25, -.060), (.5, .0), (.75, .040), (1, -.020)); est = An.canal((0, 1.0), (.25, 1 - .055 * peso), (.5, 1.0), (.75, 1 + .035 * peso), (1, 1.0)); out = []
    def pe(i):
        i %= n
        if i <= h: return S / 2 - S * i / h, 0., -18. if i == 0 else 26. if i == h else 0.
        u = (i - h) / (n - h); return -S / 2 + S * (u * u * (3 - 2 * u)) * (1 + .12 * math.sin(math.pi * u)), alto * math.sin(math.pi * min(1, u * 1.1)) ** .8, 34 - 62 * u
    for i in range(n):
        k = (i % h) / h; s = 1 if i < h else -1; c = math.cos(2 * math.pi * i / n); c2 = math.cos(2 * math.pi * (i - .6) / n); lado = s * math.sin(math.pi * k)      # lado: em cima do pe que apoia
        mao = lambda c: (solta[0] + .06, solta[1] - br * c, solta[2] + .16 * abs(c) * br / .42)
        out.append(dict(BASE, quadril=sobe(k) * vivo, sx=lado * .030 * gin / 3, sz=est(k), incl=peito + 2.5 * math.sin(2 * math.pi * k), giro=8 * c * br / .42, tomba=lado * gin, cab=(-peito * .8 + 3 * math.sin(2 * math.pi * k + 1) + cat * math.cos(2 * math.pi * k), -lado * gin * .7, -7 * c * br / .42),
                        chapeu=max(0, .014 * math.sin(2 * math.pi * (k - .5))), mao_e=mao(c2), mao_d=mao(-c2), pes=(pe(i), pe(i + h)), ferr=b.ferr, ferr_d=b.j('ferr_d', (0, 0, 0))))
        soma(out[-1], rabo=(0, 0, -9 * c * b.j('rabo_mole', 1.)), rabo2=(0, 0, -14 * math.cos(2 * math.pi * (i - 1) / n) * b.j('rabo_mole', 1.)))
    return out


def andar_pulando(b):
    """Sapo: encolhe, empurra, voa de perna mole e amassa ao cair. No chao o pe anda para tras sempre o mesmo tanto por pose."""
    n = 8; S = b.j('passo', .62) * b.k; b.anda = S / n * FPS; S = S / b.u; e = S / n; v = b.j('vivo', 1.); atras, frente = (.62, -.30, -.50), (.70, .45, .05)
    ps = (dict(quadril=-.06, sz=.89, incl=9, cab=(-6, 0, 0), maos=atras, pes=((0, 0, 0),) * 2), dict(quadril=-.03, sz=.96, incl=12, cab=(-9, 0, 0), maos=(.60, -.34, -.40), pes=((-e, 0, 6),) * 2), dict(quadril=.05, sz=1.14, incl=13, cab=(-13, 0, 0), maos=(.55, .20, -.40), pes=((-2 * e, 0, 30),) * 2),
          dict(pulo=.12 * v, quadril=.04, sz=1.16, incl=9, cab=(-12, 0, 0), maos=(.62, .60, .20), pes=((-.20 * S, .0, 44),) * 2, chapeu=.01), dict(pulo=.18 * v, quadril=.0, sz=1.0, incl=0, cab=(-6, 0, 0), maos=(.90, .30, .35), pes=((.02 * S, .035, 12),) * 2, chapeu=.02), dict(pulo=.09 * v, quadril=.02, sz=1.05, incl=-6, cab=(2, 0, 0), maos=frente, pes=((.30 * S, .0, -18),) * 2, chapeu=.03),
          dict(pulo=0, chapeu=0, quadril=-.04, sz=.92, incl=-2, cab=(6, 0, 0), maos=(.72, .40, -.20), pes=((2 * e / 1.043, 0, 0),) * 2), dict(quadril=-.10, sz=.80, incl=5, cab=(4, 0, 0), maos=(.74, .10, -.52), pes=((e / 1.118, 0, 0),) * 2))      # amassado, o corpo inteiro alarga: o passo desconta
    return chaves(b, n, *enumerate(ps), laco=True, tempo=1.)


def acenar(b):
    """Se encolhe, joga o braco la em cima e balanca a mao tres vezes."""
    v = b.j('vivo', 1.); cima = lambda x, z=.92: (x + .32, .22, z + .10)
    return chaves(b, 15, (0, {}), (1, dict(quadril=-.05, sz=.92, incl=6, cab=(6, 0, 0), mao_d=(.35, .30, -.55))), (3, dict(quadril=.02, sz=1 + .07 * v, incl=-5, giro=-8, tomba=5, cab=(-7, 7, 4), mao_d=cima(.42), mao_e=(.55, -.05, -.72), boca=1)),
                  (4, dict(pulo=.05 * v, mao_d=cima(.86, .62), sz=1.03, cab=(-7, 9, 4))), (5, dict(pulo=0)), (6, dict(mao_d=cima(.22, 1.0), tomba=2, cab=(-7, 2, 4))), (8, dict(mao_d=cima(.90, .60), tomba=6, cab=(-7, 10, 4))), (10, dict(mao_d=cima(.24, 1.0), tomba=3, cab=(-6, 4, 2), olho=1)),
                  (11, dict(olho=0)), (12, dict(mao_d=(.62, .20, .10), sz=.97, incl=0, tomba=1, cab=(0, 2, 0), boca=0)), (14, dict(BASE, mao_e=None, mao_d=None, sz=1.01)))


def conversar(b):
    """Fala com as maos: abre, chega para a frente, aponta para um lado, concorda com a cabeca."""
    v = b.j('vivo', 1.)
    return chaves(b, 20, (0, dict(boca=1, maos=(.52, .45, -.30), cab=(-3, 0, 0))), (2, dict(quadril=-.03, sz=.965, incl=7 * v, cab=(3, 5, 6), mao_e=(.62, .62, -.02), boca=0)), (3, dict(boca=1)), (4, dict(quadril=.01, sz=1.03, incl=2, cab=(-6, 7, 8), mao_e=(.80, .50, .16 * v))), (5, dict(boca=0)), (6, dict(boca=1)),
                  (8, dict(quadril=-.02, sz=.98, incl=4, giro=-9 * v, cab=(2, -5, -8), mao_e=(.50, .40, -.40), mao_d=(.66, .66, .0), boca=0)), (9, dict(boca=1)), (10, dict(quadril=.01, sz=1.03, cab=(-5, -8, -10), mao_d=(.92, .40, .24 * v))), (11, dict(boca=0)), (12, dict(boca=1, giro=-3)),
                  (14, dict(quadril=-.03, sz=.96, incl=8 * v, giro=0, cab=(12, 0, 0), maos=('peito', .10, .05, .03), boca=0, olho=1)), (16, dict(quadril=0, sz=1.02, incl=1, cab=(-5, 0, 0), olho=0)), (17, dict(cab=(8, 0, 0))), (18, dict(cab=(-3, 0, 0), maos=(.45, .40, -.35))), laco=True)


def presente(b):
    """Leva um susto bom, estica os bracos, puxa para o peito e aperta balancando."""
    v = b.j('vivo', 1.); ap = ('peito', b.j('aperta', .055), .035, .02); b.abraca = round(9 * b.j('tempo', 1.))
    return chaves(b, 20, (0, {}), (1, dict(quadril=-.04, sz=.93, incl=3, cab=(4, 0, 0), maos=(.42, .20, -.60))), (2, dict(pulo=.08 * v, sz=1.08, incl=-6, cab=(-9, 0, 0), maos=(.80, .30, .22), boca=1)), (4, dict(pulo=0, quadril=-.03, sz=.95, incl=13, cab=(-6, 0, 0), maos=(.16, .98, -.02))), (6, dict(quadril=-.02, sz=.97, incl=11, cab=(4, 0, 0), maos=(.12, .95, -.08))),
                  (8, dict(quadril=-.05, sz=.92, incl=5, cab=(10, 8, 0), maos=ap, olho=1, boca=0)), (10, dict(quadril=0, sz=1.04, giro=14 * v, tomba=5, cab=(6, 10, 4))), (13, dict(quadril=-.03, sz=.95, giro=-14 * v, tomba=-5, cab=(6, -10, -4))), (16, dict(quadril=.0, sz=1.03, giro=0, tomba=0, incl=-3, cab=(-8, 0, 0), olho=0, boca=1)), (19, dict(BASE, maos=None)))


def comer(b):
    """Segura com as duas maos, morde e mastiga de olho fechado."""
    na_boca, no_peito = ('boca', .06, .05, -.045), ('peito', .06, .06, .06)
    return chaves(b, 16, (0, dict(maos=no_peito, cab=(8, 0, 0))), (1, dict(boca=1, quadril=.01, sz=1.03, cab=(-4, 0, 0), maos=('boca', .06, .12, -.06))), (2, dict(quadril=-.02, sz=.95, incl=6, cab=(10, 0, 0), csz=.94, maos=na_boca, olho=1)), (3, dict(boca=0, csz=1.04, cab=(2, 0, 0))), (5, dict(sz=1.01, incl=0, quadril=0, cab=(-3, 6, 0), csz=.93, maos=no_peito, olho=0)), (6, dict(csz=1.03)), (7, dict(csz=.93, cab=(-3, 7, 0))), (8, dict(csz=1.03, cab=(-2, -5, 0), olho=1)),
                  (9, dict(csz=.93)), (10, dict(csz=1.03, cab=(-3, -7, 0))), (11, dict(csz=.94)), (12, dict(csz=1.05, sz=1.05, incl=-4, cab=(-12, 0, 0), maos=(.62, .40, -.12))), (14, dict(csz=1., sz=.98, incl=1, cab=(4, 0, 0), maos=no_peito, olho=0)), laco=True)


def dancar(b): return DANCAS[b.j('danca', 'forro')](b)


def forro(b):
    """Dois para la, dois para ca, uma mao na barriga e a outra em cima."""
    v = b.j('vivo', 1.); bar, alto = ('peito', .05, .03, -.06), (.62, .30, .70); a = lambda s, x: dict(sx=.05 * s * v, tomba=-6 * s, giro=16 * s, cab=(-5, 8 * s, -10 * s), quadril=x, sz=1 + x)
    pa = lambda e, d: ((0, .07 if e else 0, 12 if e else 0), (0, .07 if d else 0, 12 if d else 0))
    return chaves(b, 16, (0, dict(a(1, -.05), mao_e=bar, mao_d=alto, pes=pa(0, 0), boca=1)), (2, dict(a(1, .04), pes=pa(0, 1))), (4, dict(a(1, -.05), pes=pa(0, 0))), (6, dict(a(1, .04), pes=pa(0, 1), mao_d=(.75, .3, .55), olho=1)), (8, dict(a(-1, -.05), mao_e=alto, mao_d=bar, pes=pa(0, 0), olho=0)), (10, dict(a(-1, .04), pes=pa(1, 0))), (12, dict(a(-1, -.05), pes=pa(0, 0))), (14, dict(a(-1, .04), pes=pa(1, 0), mao_e=(.75, .3, .55), olho=1)), laco=True)


def roda(b):
    """Abre os bracos e da a volta inteira na ponta do pe."""
    v = b.j('vivo', 1.); q = lambda g, x, **k: dict(giro=g, quadril=x, sz=1 + 1.1 * x, **k); ab = (.98, .10, .12)
    qs = chaves(b, 18, (0, q(0, -.06, maos=('peito', .06, .05, .0), cab=(8, 0, 0), olho=1)), (2, q(-24, -.04, mao_e=(.7, .4, -.1), mao_d=ab, cab=(0, 0, 14), olho=0, boca=1)), (4, q(60, .05, maos=ab, cab=(-6, 6, 12))), (6, q(170, .06, maos=(.98, .0, .35))), (8, q(285, .05, maos=ab)), (10, q(360, -.05, maos=(.8, .4, -.2), cab=(4, 0, 0))), (12, q(372, .03, mao_e=(.5, .2, .9), mao_d=(.6, .1, -.6), tomba=-6, cab=(-8, -8, 0), olho=1)), (14, q(352, -.03, tomba=0, cab=(4, 0, 0), olho=0)), (16, q(348, .03, mao_d=(.5, .2, .9), mao_e=(.6, .1, -.6), tomba=6, cab=(-8, 8, 0))), laco=False)
    for f, x in enumerate(qs):
        g = x['giro_pe'] = x['giro']; x['pes'] = tuple(((.07 * math.cos(math.radians(g) * 2 + s) * v * (4 <= f / b.j('tempo', 1.) < 11), .05 * v * max(0, math.sin(math.radians(g) * 2 + s)) * (4 <= f / b.j('tempo', 1.) < 11), 18 if x['quadril'] > .03 else 0)) for s in (0, math.pi))
    return qs


def bate_pe(b):
    """Catira: bate um pe, bate o outro e bate palma."""
    v = b.j('vivo', 1.); cint = (.36, .10, -.52); up = lambda e, d: ((.05 * e, .13 * e, -10 * e), (.05 * d, .13 * d, -10 * d))
    return chaves(b, 16, (0, dict(quadril=-.03, sz=.97, maos=cint, incl=3)), (1, dict(quadril=.01, sz=1.03, tomba=-7, sx=-.04, pes=up(1, 0), cab=(-4, 6, 8))), (2, dict(quadril=-.06, sz=.91, tomba=2, sx=0, pes=up(0, 0), cab=(8, 0, 6))), (4, dict(quadril=.01, sz=1.03, tomba=7, sx=.04, pes=up(0, 1), cab=(-4, -6, -8))), (5, dict(quadril=-.06, sz=.91, tomba=-2, sx=0, pes=up(0, 0), cab=(8, 0, -6))),
                  (7, dict(quadril=.02, sz=1.05, tomba=0, maos=(.95, .35, .15), cab=(-8, 0, 0), boca=1)), (8, dict(quadril=-.03, sz=.95, maos=('peito', .015, .20, .06), cab=(6, 0, 0), olho=1)), (9, dict(quadril=.02, sz=1.04, maos=(.85, .45, .15), cab=(-6, 0, 0))), (10, dict(quadril=-.03, sz=.95, maos=('peito', .015, .20, .06), cab=(6, 0, 0))), (12, dict(quadril=.03, pulo=.09 * v, sz=1.08, giro=20, maos=(.80, .20, .60), cab=(-10, 0, 0), olho=0)), (13, dict(quadril=-.08, pulo=0, sz=.88, giro=0, maos=(.7, .3, -.3), cab=(8, 0, 0))), (15, dict(quadril=-.02, sz=1., maos=cint, cab=(0, 0, 0), boca=0)), laco=True)


def molinho(b):
    """Balanca de olho fechado, como quem ouve a musica de longe."""
    v = b.j('vivo', 1.); a = lambda s, x: dict(sx=.055 * s, tomba=-8 * s, giro=8 * s, cab=(4, 12 * s, -4 * s), quadril=x, sz=1 + x, mao_e=(.62, .30, .25 * s - .10), mao_d=(.62, .30, -.25 * s - .10))
    return chaves(b, 16, (0, dict(a(1, -.03), olho=1)), (2, a(.6, .02)), (4, a(1.1, -.03)), (8, a(-1, -.03)), (10, a(-.6, .02)), (12, a(-1.1, -.03)), laco=True)


def pulinho(b):
    """Pula de um lado para o outro, bracos para cima no alto."""
    v = b.j('vivo', 1.); ch = lambda s: dict(sx=.06 * s, pulo=0, quadril=-.08, sz=.86, tomba=4 * s, cab=(8, 0, 0), maos=(.7, .3, -.35), pes=((0, 0, 0),) * 2, olho=0); al = lambda s: dict(sx=0, pulo=.17 * v, quadril=.03, sz=1.1, tomba=-5 * s, cab=(-10, 8 * s, 0), maos=(.62, .15, .80), pes=((0, 0, 24),) * 2, boca=1, olho=1)
    return chaves(b, 16, (0, ch(1)), (2, al(1)), (4, ch(-1)), (5, dict(quadril=-.03, sz=1.)), (6, dict(giro=-14, mao_e=(.5, .2, .8), tomba=-6)), (8, ch(-1)), (10, al(-1)), (12, ch(1)), (13, dict(quadril=-.03, sz=1.)), (14, dict(giro=14, mao_d=(.5, .2, .8), mao_e=(.7, .3, -.35), tomba=6)), laco=True)


DANCAS = dict(forro=forro, roda=roda, bate=bate_pe, molinho=molinho, pulinho=pulinho)


def sentar(b):
    """Sentado no chao, pernas para a frente, balancando os pes. Laco: o jogo entra direto nele."""
    q0 = -(b.L - b.j('assento', .10)) / b.u; f = (b.C * b.fundo + b.j('perna_sentado', .07)) / b.u; pe = lambda a, c: ((f, .02, -62 + a), (f, .02, -62 + c)); mao = b.j('mao_sentado', (.42, .36, -.78))
    qs = chaves(b, 24, (0, dict(quadril=q0, sz=.98, incl=-5, maos=mao, pes=pe(0, 0), lado_pe=.02, cab=(2, 0, 0))), (4, dict(sz=1.01, cab=(-6, 4, 14), pes=pe(14, -8))), (8, dict(sz=.98, cab=(-5, 5, 16), pes=pe(-6, 12))), (12, dict(sz=1.01, cab=(2, 0, 0), pes=pe(10, -8), olho=1)), (13, dict(olho=0)), (16, dict(sz=.98, cab=(-6, -4, -14), pes=pe(-6, 12))), (20, dict(sz=1.01, pes=pe(8, -6))), laco=True)
    for f, q in enumerate(qs): soma(q, rabo=b.j('rabo_sentado', (0, 0, 0)))
    return qs


def assustar(b):
    """Congela, pula de braco aberto, treme e solta o ar."""
    v = b.j('vivo', 1.)
    qs = chaves(b, 15, (0, dict(boca=1)), (1, dict(quadril=-.08, sz=.84, incl=8, cab=(12, 0, 0), maos=(.3, .3, -.5), olho=1)), (2, dict(quadril=.03, pulo=.20 * v, sz=1.20, csz=1.08, incl=-12, cab=(-12, 0, 0), chapeu=.05, maos=(1.05, .15, .55), pes=((.06, 0, 26), (-.04, 0, 30)), olho=0)), (3, dict(pulo=.24 * v, sz=1.12, chapeu=.09)), (5, dict(quadril=-.07, pulo=0, sz=.88, csz=1., incl=-9, cab=(-3, 0, 0), chapeu=0, maos=('boca', .13, -.04, -.06), pes=((0, 0, 0), (0, 0, 0)))),
                  (10, dict(quadril=-.05, sz=.92, incl=-6)), (12, dict(quadril=.0, sz=1.05, incl=2, cab=(6, 0, 0), maos=('peito', .07, .04, .05), olho=1, boca=0)), (14, dict(BASE, maos=None, sz=.99)))
    for f, q in enumerate(qs):
        if 5 <= f / b.j('tempo', 1.) < 11: soma(q, sx=.014 * (-1) ** f, cab=(0, 3 * (-1) ** f, 0))
    return qs


def comemorar(b):
    """Dois pulos com os bracos para cima: agacha, estica, cai amassando."""
    v, w = b.j('vivo', 1.), b.j('peso', 1.); al = lambda z: (.86, .12, z); pe = lambda a: ((0, 0, a), (0, 0, a))
    return chaves(b, 14, (0, dict(quadril=-.09, sz=1 - .13 * w, incl=8, cab=(8, 0, 0), maos=(.62, .20, -.45), boca=1)), (1, dict(quadril=.02, pulo=.10 * v, sz=1.13, incl=-4, cab=(-8, 5, 4), maos=al(.85), pes=pe(28))), (2, dict(pulo=.24 * v, sz=1.06, cab=(-11, 9, 10), maos=al(1.0), chapeu=.03, olho=1)), (3, dict(pulo=.16 * v, sz=1.0, pes=pe(12))), (4, dict(quadril=-.09, pulo=0, sz=1 - .15 * w, cab=(5, 0, 12), maos=(.80, .1, .55), chapeu=0, pes=pe(0), olho=0)),
                  (6, dict(quadril=.02, pulo=.10 * v, sz=1.11, giro=-10, cab=(-8, -5, 0), maos=al(.85), pes=pe(28))), (7, dict(pulo=.19 * v, sz=1.05, cab=(-11, -9, -8), maos=al(1.0), chapeu=.03, olho=1)), (9, dict(quadril=-.08, pulo=0, sz=1 - .13 * w, giro=0, cab=(5, 0, 0), maos=(.85, .1, .40), chapeu=0, pes=pe(0), olho=0)), (11, dict(quadril=.01, sz=1.04, cab=(-5, 0, 0), maos=(.60, .15, -.40))), (13, dict(BASE, maos=None, boca=0)))


# ------------------------------------------------------------------ o oficio de cada um (tudo laco; a bancada so existe aqui)
def t_capivara(b):
    """Abre a massa: empurra, puxa, empurra, bate com o rolo e recomeca com outra bolinha."""
    m = lambda f, z=.0: ('chao', .15, f, b.alto_mesa + .075 + z); r = lambda f, a, x, y, z, **k: dict(maos=m(f), ferr=(a, 0, 0), obra=(0, 0, 0, x, y, z), **k); vai = dict(quadril=-.03, vai=.05, sz=.94, incl=15, cab=(-2, 0, 0)); volta = dict(quadril=.01, vai=-.02, sz=1.05, incl=0, cab=(8, 4, 0))
    return chaves(b, 20, (0, dict(r(.46, 0, 1, 1, 1, quadril=-.01, incl=5, cab=(8, 0, 0)), banca=1.)), (2, r(.66, 150, 1.12, 1.25, .72, **vai)), (3, r(.68, 170, 1.15, 1.34, .62)), (5, r(.44, -30, 1.25, 1.36, .56, **volta)), (7, r(.66, 150, 1.3, 1.55, .48, **vai)), (8, r(.68, 170, 1.34, 1.6, .44)), (10, r(.45, -20, 1.4, 1.6, .42, **volta)),
                  (12, dict(maos=m(.44, .28), quadril=.02, vai=0, sz=1.10, incl=-7, cab=(4, 0, 0), olho=0)), (13, dict(maos=m(.56, .0), quadril=-.05, sz=.88, incl=11, cab=(0, 0, 0), obra=(0, 0, 0, 1.6, 1.7, .30), olho=1)), (14, dict(maos=m(.56, .06), quadril=-.03, sz=.97, obra=(0, 0, .015, 1.55, 1.65, .36))), (16, dict(maos=m(.44, .04), quadril=0, sz=1.03, incl=-2, cab=(-8, 9, 10), boca=1, obra=(0, 0, 0, 1.55, 1.65, .34))), (18, dict(olho=0, cab=(-6, 9, 10))), (19, dict(boca=0, incl=4, cab=(6, 2, 2), obra=(0, 0, .05, .7, .7, 1.3))), laco=True)


def t_tatu(b):
    """Martela o ferro quente: arma la atras, BATE, dois repiques e outra."""
    z = b.alto_mesa; tenaz = ('chao', .15, .48, z + .06); bt = lambda d, a: dict(mao_e=('chao', .08, .37, z + .10 + d), ferr=(98 - a, 0, 14)); bate = dict(bt(0, 0), vai=.07, quadril=-.06, sz=.88, incl=13, giro=-14, cab=(-4, 0, 12)); cai = lambda k: (0, 0, 0, 1 + .25 * k, 1 + .15 * k, 1 - .4 * k)
    arma = dict(mao_e=(.62, -.05, .80), ferr=(-35, 0, 0), vai=-.03, quadril=.03, sz=1.09, incl=-10, giro=20, tomba=-2, cab=(8, 0, -16)); arma2 = dict(arma, mao_e=(.62, -.12, .90), ferr=(-50, 0, 0), sz=1.12)
    return chaves(b, 18, (0, dict(mao_e=(.50, .55, .10), ferr=(20, 0, 0), mao_d=tenaz, banca=1., incl=4, cab=(6, 0, 0))), (2, dict(arma, obra=(0, 0, 0, 1, 1, 1))), (3, arma2), (4, dict(bate, obra=cai(1), olho=1)), (5, dict(bate, **bt(.11, 22), olho=0, obra=(0, 0, .03, 1.1, 1.1, .9)) | dict(sz=.95, quadril=-.04)), (6, dict(bate, obra=cai(.7))), (7, dict(bate, **bt(.08, 16), obra=(0, 0, .015, 1.15, 1.1, .85)) | dict(sz=.95)), (8, dict(bate, obra=cai(.8))),
                  (10, dict(arma, obra=(0, 0, 0, 1.2, 1.1, .7))), (11, arma2), (12, dict(bate, obra=cai(1.3), olho=1)), (13, dict(bate, **bt(.09, 18), olho=0, obra=(0, 0, .02, 1.3, 1.2, .5)) | dict(sz=.95)), (15, dict(mao_e=(.60, .35, -.10), ferr=(10, 0, 0), vai=0, quadril=.0, sz=1.03, incl=8, giro=0, cab=(12, 8, 0), obra=(0, 0, 0, 1.3, 1.2, .5))), (17, dict(cab=(4, 0, 0), obra=(0, 0, .02, 1.05, 1.05, .9))), laco=True)


def t_angola(b):
    """Le a carta dos outros, toma um susto, olha se ninguem viu e poe na caixa como se nada fosse."""
    le = dict(mao_e=('boca', .02, .13, -.12), mao_d=('boca', .06, .10, -.12), ferr=(-28, 0, 0), incl=2); esconde = dict(mao_e=('peito', .02, .02, .04), mao_d=('peito', .02, .05, .02), ferr=(-10, 0, 0), quadril=-.05, sz=.92, boca=0)
    return chaves(b, 28, (0, dict(le, banca=1., cab=(8, 0, -12), obra=(0, 0, -.12, .01, .01, .01))), (3, dict(cab=(8, 0, 12))), (4, dict(cab=(10, 0, -12))), (7, dict(cab=(10, 0, 12))), (8, dict(pulo=.07, quadril=.02, sz=1.12, incl=-7, cab=(-10, 0, 0), boca=1)), (9, dict(pulo=0, quadril=-.03, sz=.96)), (11, dict(esconde, giro=-14, cab=(0, -6, -34), incl=5)), (13, dict(giro=-14, cab=(0, -6, -36))), (14, dict(esconde, giro=14, cab=(0, 6, 34))), (16, dict(cab=(0, 6, 36))),
                  (18, dict(giro=0, quadril=.02, sz=1.06, incl=6, cab=(4, 0, 0), mao_e=('chao', .02, .50, .66), mao_d=None, ferr=(0, 0, 0))), (19, dict(quadril=-.03, sz=.95, mao_e=('chao', .02, .52, .52))), (20, dict(sz_ferr=.01, obra=(0, 0, .02, 1, 1, 1), mao_e=('chao', .02, .46, .60))), (21, dict(obra=(0, 0, -.13, 1, 1, 1))), (22, dict(maos=('chao', .10, .50, .46), sz=.90, quadril=-.05, olho=1, obra=(0, 0, -.13, .01, .01, .01))), (24, dict(maos=(.6, .3, -.2), mao_d=(.75, .45, .62), sz=1.05, quadril=.01, incl=-4, cab=(-8, 8, 0), boca=1)), (26, dict(olho=0, boca=0)), (27, dict(le, sz=1., sz_ferr=1.)), laco=True)


def t_tamandua(b):
    """Rega devagar, a flor cresce, e ele chega o focinho para cheirar."""
    z = b.alto_mesa; pe = dict(mao_e=('chao', .14, .47, .66), mao_d=(.45, .30, -.60)); fl = lambda k: (0, 0, 0, .75 + .3 * k, .75 + .3 * k, .55 + .55 * k)
    return chaves(b, 24, (0, dict(pe, banca=1., ferr=(0, 0, 10), cab=(6, 0, 0), obra=fl(.1))), (2, dict(mao_e=('chao', .16, .44, .76), ferr=(-8, 0, 10), sz=1.04, incl=-3)), (4, dict(mao_e=('chao', .10, .54, .74), ferr=(38, 0, 14), vai=.05, quadril=-.03, sz=.97, incl=7, cab=(4, 6, 8))), (6, dict(ferr=(46, 0, 14), obra=fl(.45), cab=(4, -5, 4))), (8, dict(ferr=(40, 0, 12), obra=fl(.7), cab=(4, 6, 8))), (10, dict(ferr=(46, 0, 14), obra=fl(1.15), cab=(2, -5, 4))),
                  (12, dict(mao_e=(.55, .30, -.55), ferr=(0, 0, 0), vai=0, sz=1.05, quadril=.01, incl=-5, cab=(-10, 0, 0), boca=1, obra=fl(1))), (14, dict(quadril=-.04, sz=.96, incl=14, vai=-.02, cab=(6, 0, 0), pesc=(.05, 0), mao_d=(.3, .5, -.45), boca=0, olho=1, obra=fl(.95))), (17, dict(cab=(2, 0, 0), sz=1.02)), (19, dict(vai=0, pesc=(0, 0), incl=-4, quadril=0, sz=1.04, cab=(-10, 10, 0), mao_d=('boca', .10, -.42, -.02), obra=fl(.7))), (22, dict(pe, olho=0, incl=0, sz=1., cab=(4, 0, 0), obra=fl(.3))), laco=True)


def t_quati(b):
    """Anuncia: placa la em cima, mao na boca, joga a laranja para o alto e pega sem olhar."""
    z = b.alto_mesa; la = lambda x, zz, a: dict(mao_e=(x, .10, zz), ferr=(0, a, 0)); grita = ('boca', .115, -.03, -.03)
    return chaves(b, 20, (0, dict(la(.75, .55, 0), banca=1., mao_d=(.45, .40, -.45), quadril=-.04, sz=.94, cab=(4, 0, 0))), (1, dict(la(.85, 1.0, 16), pulo=.08, quadril=.02, sz=1.10, tomba=-4, mao_d=grita, cab=(-10, -6, 0), boca=1)), (3, dict(la(.95, .85, 26), pulo=0, quadril=-.03, sz=.95)), (5, dict(la(.45, 1.08, -14), tomba=4, sz=1.04, cab=(-10, 8, 8))), (7, dict(la(.95, .85, 26), tomba=-4, sz=.97, cab=(-10, -8, -8))), (8, dict(la(.45, 1.08, -14), tomba=4, sz=1.04, boca=0)),
                  (10, dict(la(.70, .50, 10), tomba=0, quadril=-.05, sz=.92, incl=12, cab=(8, 0, -6), mao_d=('chao', .02, .52, z + .13), obra=(0, 0, 0, 1, 1, 1))), (11, dict(incl=-3, quadril=.02, sz=1.09, cab=(-12, 0, -6), mao_d=('chao', .16, .50, z + .52), obra=(-.12, 0, .42, 1, 1, 1))), (12, dict(obra=(-.14, -.03, .66, .92, .92, 1.15))), (13, dict(obra=(-.14, -.05, .74, 1, 1, 1), cab=(-16, 0, -6), boca=1)), (14, dict(obra=(-.14, -.04, .62, 1, 1, 1))), (15, dict(quadril=-.04, sz=.93, mao_d=('chao', .16, .52, z + .22), obra=(-.13, -.03, .16, 1.1, 1.1, .85), olho=1, cab=(-4, 8, 10))),
                  (17, dict(quadril=0, sz=1.03, mao_d=('chao', .04, .52, z + .13), obra=(0, 0, .02, 1, 1, 1), incl=5)), (19, dict(olho=0, boca=0, mao_d=(.45, .40, -.45), incl=0, cab=(0, 0, 0), obra=(0, 0, 0, 1, 1, 1))), laco=True)


def t_arara(b):
    """Espeta a agulha e puxa a linha la no alto, com drama; depois se afasta e avalia."""
    fura = lambda x, h: dict(mao_e=('chao', x, .36, h), ferr=(0, 0, 0), incl=10, quadril=-.03, sz=.95, giro=-6, tomba=0, cab=(8, 0, -4), obra=(0, .015, 0, 1.04, .94, 1), boca=0); puxa = lambda k: dict(mao_e=(1.05, .15, .72 + k), ferr=(60, 30, 0), incl=-9, quadril=.03, sz=1.10, giro=16, tomba=7, cab=(-14, 8, 12), obra=(.008, -.01, .01, .97, 1.05, 1.03)); seg = dict(mao_d=('chao', .14, .50, .40))
    return chaves(b, 24, (0, dict(fura(.06, .44), **seg, banca=1.)), (1, dict(mao_e=('chao', .06, .41, .43))), (3, puxa(0)), (4, puxa(.12)), (6, fura(.10, .38)), (7, dict(mao_e=('chao', .10, .41, .37))), (9, puxa(.05)), (10, puxa(.18)), (12, dict(fura(.04, .48))), (13, dict(mao_e=('chao', .04, .41, .47), olho=1)), (14, dict(puxa(.15), olho=0)),
                  (16, dict(vai=-.06, incl=-10, quadril=0, sz=1.02, giro=0, tomba=-5, cab=(-4, -16, 0), mao_e=(.50, .20, -.70), ferr=(30, 0, 0), mao_d=('boca', .02, -.02, -.10), obra=(0, 0, 0, 1, 1, 1))), (18, dict(tomba=5, cab=(-4, 16, 0))), (20, dict(vai=0, quadril=.02, sz=1.08, pulo=.04, tomba=0, incl=-6, cab=(-12, 0, 0), maos=(1.0, .10, .45), boca=1, olho=1)), (22, dict(pulo=0, sz=.96, quadril=-.03, incl=4, cab=(4, 0, 0), maos=(.6, .4, -.2), olho=0, boca=0)), laco=True)


def t_tucano(b):
    """Pinga a tinta, risca, se afasta de cabeca torta, e no meio esquece o que estava fazendo."""
    pinga = lambda x, f, h: dict(mao_e=('chao', x, f, .50 + h), ferr=(168, 0, 0), incl=7, quadril=-.02, sz=.96, cab=(4, 0, 4)); q = lambda k: (0, 0, 0, k, k, 1.); pal = dict(mao_d=(.55, .62, -.25), ferr_d=(0, 0, 0))
    return chaves(b, 28, (0, dict(pinga(.10, .52, .16), **pal, banca=1., obra=q(.01), sz=1.03)), (2, dict(pinga(.10, .54, .0), obra=q(.01))), (3, dict(pinga(.06, .54, .12), obra=q(.45), sz=1.03)), (5, dict(pinga(-.06, .54, .0), obra=q(.45))), (6, dict(pinga(-.02, .52, .12), obra=q(.7), sz=1.03)), (8, dict(pinga(.12, .60, .0), obra=q(.7), tomba=4)), (10, dict(pinga(-.08, .56, .0), obra=q(.9), tomba=-4, giro=-12)), (12, dict(vai=-.07, tomba=0, giro=0, incl=-10, quadril=.01, sz=1.06, cab=(-4, 18, 6), mao_e=(.55, .75, .25), ferr=(-10, 0, 0), obra=q(1.))), (14, dict(cab=(-4, -18, -6), olho=1)),
                  (16, dict(vai=0, incl=-3, cab=(-14, 14, 26), giro=10, mao_e=(.50, .30, -.40), ferr=(20, 20, 0), olho=0, sz=1.)), (20, dict(cab=(-16, 16, 30), sz=1.03)), (22, dict(cab=(0, 0, 0), giro=0, pulo=.05, sz=1.10, quadril=.02, mao_e=(.80, .20, .70), ferr=(-20, 10, 0), boca=1)), (23, dict(pulo=0, sz=.95, quadril=-.03)), (25, dict(boca=0, sz=1., quadril=0, obra=q(1.))), (27, dict(pinga(.10, .52, .16), obra=q(.01))), laco=True)


def t_sapo(b):
    """Toca viola: batida para baixo e para cima, pe marcando, e um verso de peito cheio no fim."""
    T, C = b.T, b.C; rasga = lambda h: ('peito', .060 / 1, .075, h); br = ('peito', .235, .02, .115); base_ = dict(mao_e=br, banca=1.); nota = lambda u: (.24 + .06 * math.sin(u * 5), 0, .34 * u, .6 + .7 * u, .6 + .7 * u, .6 + .7 * u) if u >= 0 else (0, 0, 0, .01, .01, .01); pe = lambda a: ((0, 0, 0), (0, 0, -a))
    return chaves(b, 24, (0, dict(base_, mao_d=rasga(-.02), quadril=-.03, sz=.95, tomba=-5, cab=(6, -6, 0), pes=pe(0), obra=nota(-1))), (1, dict(mao_d=rasga(-.10), pes=pe(24), sz=1.03, quadril=.01)), (3, dict(mao_d=rasga(.02), pes=pe(0), sz=.95, quadril=-.03, tomba=5, cab=(6, 6, 0), obra=nota(0))), (4, dict(mao_d=rasga(-.10), pes=pe(24), sz=1.03, quadril=.01, obra=nota(.3))), (6, dict(mao_d=rasga(.02), pes=pe(0), sz=.95, quadril=-.03, tomba=-5, cab=(6, -6, 0), obra=nota(.8))), (7, dict(mao_d=rasga(-.10), pes=pe(24), sz=1.03, quadril=.01, obra=nota(1.))), (8, dict(obra=nota(-1))),
                  (9, dict(mao_d=rasga(.02), pes=pe(0), sz=.95, quadril=-.03, tomba=5, cab=(6, 6, 0))), (11, dict(mao_d=(.80, .40, .10), sz=1.16, quadril=.03, tomba=0, incl=-12, cab=(-18, 0, 0), csz=1.06, boca=1, olho=1, obra=nota(0))), (13, dict(mao_d=(.95, .30, .35), cab=(-18, 8, 0), obra=nota(.35))), (15, dict(cab=(-18, -8, 0), sz=1.12, obra=nota(.7))), (17, dict(cab=(-16, 6, 0), obra=nota(1.))), (18, dict(obra=nota(-1))), (19, dict(mao_d=rasga(-.10), sz=.90, quadril=-.05, incl=4, cab=(8, 0, 0), csz=1., boca=0, olho=0)), (21, dict(sz=1.02, quadril=0, mao_d=rasga(.02), pes=pe(24), incl=0)), (23, dict(mao_d=rasga(-.06), pes=pe(0), sz=.98)), laco=True)


def t_preguica(b):
    """Tece bem devagar: passa a lancadeira, empurra a palha, cochila em cima do pano, acorda e continua."""
    passa = lambda x, **k: dict(mao_e=('chao', x, .54, .52), mao_d=('chao', .20 + min(0, x) * .3, .52, .46), ferr=(0, 0, 0), incl=4, **k); q = lambda k: (0, 0, 0, 1, 1, k)
    return chaves(b, 22, (0, dict(passa(.22), banca=1., obra=q(.25), cab=(6, 0, 8), olho=0)), (4, dict(passa(-.10), giro=-12, sz=.98, cab=(6, 4, -8), obra=q(.25))), (5, dict(obra=q(.45))), (6, dict(passa(-.10), quadril=-.03, sz=.95, cab=(8, 4, -8))), (10, dict(passa(.22), giro=8, quadril=0, sz=1.02, cab=(6, -4, 10), obra=q(.45))), (11, dict(obra=q(.7))),
                  (13, dict(sz=.97, quadril=-.02, incl=8, cab=(20, 10, 0), olho=1)), (15, dict(sz=1.01, cab=(27, 12, 0))), (17, dict(sz=.97, cab=(24, 12, 0))), (18, dict(sz=1.05, quadril=.01, incl=-2, cab=(-8, 0, 0), olho=0, boca=1)), (20, dict(boca=0, sz=1., incl=3, cab=(4, 0, 6), giro=0)), laco=True)


def t_onca(b):
    """Pe na pedra, luneta no olho, varre o horizonte; acha alguma coisa, espreme o olho e apita."""
    pe = ((.17, .13, 0), (-.04, 0, 0)); olha = dict(mao_e=('boca', .128, .125, .135), ferr=(-2, 0, 0), mao_d=(.42, -.05, -.40), pes=pe, incl=3, quadril=.0)
    return chaves(b, 26, (0, dict(olha, banca=1., giro=26, cab=(-2, 0, 6), obra=(0, 0, 0, 1, 1, 1))), (4, dict(giro=26, sz=1.02, cab=(-2, 3, 8))), (7, dict(giro=-4, cab=(-2, 0, 0), sz=.98)), (10, dict(giro=-28, cab=(-2, -3, -8), sz=1.02)), (12, dict(giro=-28, vai=.05, incl=9, sz=.96, cab=(-6, 0, -8))), (13, dict(cab=(-6, 0, -9))), (14, dict(mao_e=(.62, .45, -.20), ferr=(-20, 10, 0), vai=0, sz=1.10, pulo=.03, incl=-7, cab=(-6, 0, -8))), (15, dict(pulo=0, sz=.96)),
                  (17, dict(mao_d=('boca', .01, .035, -.03), sz=1.06, incl=-9, cab=(-8, 0, -8), olho=1)), (18, dict(sz=.92, incl=6, cab=(4, 0, -8), quadril=-.02)), (20, dict(sz=.95, cab=(3, 0, -7))), (22, dict(olho=0, sz=1.03, quadril=0, incl=0, giro=-10, cab=(-4, 0, 0), mao_d=(.42, -.05, -.40))), laco=True)


def t_jabuti(b):
    """Conta caso: le um pedaco, ergue o dedo, abre o braco no exagero, perde a linha e procura a pagina."""
    livro = dict(mao_e=('peito', .035, .175, .035), ferr=(-34, 0, 0)); 
    return chaves(b, 24, (0, dict(livro, banca=1., mao_d=('peito', .07, .12, .0), cab=(14, 0, 6), obra=(0, 0, 0, 1, 1, 1))), (3, dict(cab=(14, 0, -6))), (5, dict(cab=(-4, 0, 0), pesc=(.02, .05), mao_d=(.72, .40, .55), sz=1.05, boca=1)), (7, dict(mao_d=(.78, .45, .72), cab=(-6, 6, -6), boca=0)), (8, dict(boca=1)), (10, dict(mao_d=(1.12, .10, .35), pesc=(.03, .08), incl=-8, sz=1.07, cab=(-12, 10, -10), giro=-12, boca=1)), (12, dict(mao_d=(1.10, .30, -.05), cab=(-8, -8, -12), boca=0)),
                  (14, dict(mao_d=('boca', .03, .02, -.14), pesc=(0, 0), giro=0, incl=0, sz=.98, cab=(-10, 14, 18), olho=0)), (17, dict(cab=(-12, 14, 20), olho=1)), (18, dict(olho=0, cab=(12, 0, 0), mao_d=('peito', .03, .19, .06), pesc=(.05, -.02), incl=7)), (19, dict(mao_d=('peito', -.06, .20, .07))), (20, dict(mao_d=('peito', .05, .20, .06))), (21, dict(mao_d=('peito', -.06, .20, .07), cab=(14, 0, 4))), (23, dict(mao_d=('peito', .07, .12, .0), pesc=(0, 0), incl=1)), laco=True)


def t_lobo(b):
    """Le o mapa, levanta o focinho para o vento, aponta o cajado para longe e finca no chao."""
    mapa = dict(mao_d=('peito', .02, .155, .10), ferr_d=(-30, 0, 0)); finca = dict(mao_e=(.62, .40, -.38), ferr=(0, 0, 0))
    return chaves(b, 24, (0, dict(mapa, **finca, banca=1., cab=(16, 0, -8), obra=(0, 0, 0, 1, 1, 1))), (4, dict(cab=(16, 4, 4))), (6, dict(sz=1.04, quadril=.01, cab=(-14, 0, 14), incl=-4, orelha=((-8, 0), (-8, 0)))), (8, dict(cab=(-18, 0, 18), orelha=((10, 6), (10, 6)), olho=1)), (10, dict(cab=(-18, 0, 10), orelha=((0, 0), (0, 0)), olho=0)), (12, dict(quadril=-.05, sz=.93, incl=4, cab=(0, 0, 20), mao_e=(.45, .10, -.25), ferr=(8, 0, 0), mao_d=(.40, .55, -.45))), (13, dict(quadril=.02, sz=1.08, incl=-4, giro=24, tomba=3, cab=(-8, 0, 14), mao_e=(.80, .80, .22), ferr=(-78, 0, -8), boca=1)), (17, dict(sz=1.06, mao_e=(.80, .80, .26))),
                  (19, dict(giro=0, tomba=0, sz=1.05, quadril=.02, mao_e=(.62, .42, -.08), ferr=(0, 0, 0), incl=0, cab=(0, 0, 0), boca=0)), (20, dict(finca, sz=.91, quadril=-.05, cab=(6, 0, 0), olho=1, obra=(0, 0, .02, 1.15, 1.15, .8))), (21, dict(sz=.97, quadril=-.02, obra=(0, 0, 0, 1, 1, 1))), (22, dict(mapa, olho=0, sz=1., quadril=0, cab=(10, 0, -4))), laco=True)


def t_joao(b):
    """Passa o barro, poe o tijolo, tres batidinhas, e recua para conferir o prumo com um olho so."""
    z = b.alto_mesa; pa = lambda x, h=.0, a=0: dict(mao_d=('chao', x, .45, z - .045 + h), ferr_d=(a, 0, 0)); some = (0, 0, .10, .01, .01, .01); alto_ = dict(mao_e=(.62, .10, .72), ferr=(-25, 0, 0), sz=1.06, quadril=.01, incl=-2, olho=0); bate = dict(mao_e=('chao', .04, .38, z + .055), ferr=(88, 0, 8), sz=.92, quadril=-.05, incl=12, cab=(2, 0, -4))
    return chaves(b, 26, (0, dict(mao_d=('chao', .27, .30, .11), ferr_d=(14, 0, 0), mao_e=(.55, .30, -.30), ferr=(30, 0, 0), banca=1., obra=some, incl=14, quadril=-.05, sz=.95, giro=-8, cab=(6, 0, -14))), (2, dict(pa(.16, .16, -16), incl=2, quadril=0, sz=1.04, giro=0, cab=(4, 0, -4))), (4, dict(pa(.16, 0, 8), incl=11, sz=.96, quadril=-.03, cab=(4, 0, -8))), (6, dict(pa(-.14, 0, 8), giro=10, cab=(4, 0, 10))), (8, dict(pa(.12, 0, 8), giro=-4, cab=(4, 0, -8))),
                  (9, dict(obra=(.01, 0, .16, 1, 1, 1), giro_obra=16, mao_d=(.60, .40, -.05), ferr_d=(0, 0, 0), sz=1.06, incl=-2, giro=0, cab=(-2, 0, 0))), (10, dict(obra=(.01, 0, .02, 1.05, 1.05, .9), sz=.95, incl=8, cab=(6, 0, 0))), (11, dict(alto_, obra=(.01, 0, .025, 1, 1, 1))), (12, dict(bate, obra=(.006, 0, .012, 1.04, 1.04, .9), giro_obra=8, olho=1)), (13, dict(alto_, mao_e=(.60, .30, .35), ferr=(20, 0, 0))), (14, dict(bate, obra=(.002, 0, .006, 1.04, 1.04, .92), giro_obra=3, olho=1)), (15, dict(alto_, mao_e=(.60, .30, .35), ferr=(20, 0, 0))), (16, dict(bate, obra=(0, 0, 0, 1.03, 1.03, .95), giro_obra=0, olho=1)),
                  (18, dict(vai=-.08, incl=-8, quadril=0, sz=1.04, olho=0, obra=(0, 0, 0, 1, 1, 1), mao_e=(.55, .20, -.62), ferr=(35, 0, 0), mao_d=('boca', .02, .24, .06), ferr_d=(-90, 0, 0), cab=(-2, 14, 8))), (20, dict(cab=(-2, 18, 10), sz=1.02))) + chaves(b, 6, (0, dict(vai=-.08, incl=-8, sz=1.02, banca=1., obra=(0, 0, 0, 1, 1, 1), mao_e=(.55, .20, -.62), ferr=(35, 0, 0), mao_d=('boca', .02, .24, .06), ferr_d=(-90, 0, 0), cab=(-2, -16, -8))), (2, dict(cab=(-10, 0, 0), vai=-.02, incl=-4, sz=1.08, pulo=.03, boca=1, mao_d=(.75, .45, .30), ferr_d=(-20, 0, 0))), (3, dict(pulo=0, sz=.95)), (5, dict(boca=0, sz=1., incl=8, mao_d=('chao', .24, .34, .20), ferr_d=(0, 0, 0), obra=(0, 0, 0, 1, 1, 1), cab=(4, 0, -8))))


def t_galinha(b):
    """Tira o ovo do ninho, olha de um lado, olha do outro, guarda na cesta e conta todos de novo."""
    z = b.alto_mesa; cesta = dict(mao_e=('chao', .33, .34, .47), ferr=(0, 0, 0)); ovo = lambda x, f, h, k=1.: (x, f, h, k, k, k)
    return chaves(b, 26, (0, dict(cesta, banca=1., obra=ovo(0, 0, 0), mao_d=('chao', .20, .42, z + .20), incl=8, quadril=-.02, cab=(12, 0, 0))), (2, dict(mao_d=('chao', .0, .47, z + .0), incl=16, quadril=-.05, sz=.95, cab=(8, 0, 4))), (3, dict(sz=.93)), (5, dict(mao_d=('chao', .02, .40, .58), obra=ovo(-.105, -.19, .48), incl=-3, quadril=.01, sz=1.05, cab=(-2, 0, 0))), (7, dict(cab=(0, 14, 26), sz=1.)), (9, dict(cab=(0, 14, 28))), (10, dict(cab=(0, -14, -26), olho=1)), (11, dict(olho=0)), (13, dict(cab=(0, -14, -28))), (14, dict(cab=(-8, 0, 0), boca=1, sz=1.07, incl=-6)),
                  (16, dict(mao_d=('chao', -.24, .36, .52), obra=ovo(.09, -.23, .40), giro=14, incl=6, boca=0, sz=.98, cab=(10, 0, 14))), (17, dict(obra=ovo(.29, -.24, .22))), (18, dict(obra=ovo(.29, -.24, .16, .01), mao_d=None, giro=8, cab=(-2, 0, 24))), (19, dict(cab=(16, 0, 24))), (20, dict(cab=(-2, 0, 18))), (21, dict(cab=(16, 0, 18), obra=ovo(0, 0, -.05, .01))), (22, dict(cab=(-2, 0, 12))), (23, dict(cab=(14, 0, 12), obra=ovo(0, 0, .02, 1.1))), (24, dict(giro=0, cab=(-6, 0, 0), sz=1.08, incl=-5, olho=1, obra=ovo(0, 0, 0))), (25, dict(olho=0, sz=1., incl=2)), laco=True)


def t_vaca(b):
    """Bate manteiga: sobe e desce o pau sem pressa, com o corpo junto; para, cheira a tampa e se da por satisfeita."""
    pau = lambda h, **k: dict(mao_d=('chao', .062, .46, .53 + h), obra=(0, 0, h * b.u, 1, 1, 1), **k); sobe = lambda v: pau(.16, sz=1.05, quadril=.01, incl=0, cab=(4, v, 0), tomba=-2); desce = lambda v: pau(0, sz=.95, quadril=-.035, incl=9, cab=(2, v, 0), tomba=1)
    return chaves(b, 24, (0, dict(sobe(0), banca=1., mao_e=(.55, .34, -.50), ferr=(0, 0, 0))), (2, desce(3)), (3, desce(4)), (5, sobe(2)), (7, desce(-2)), (8, desce(-3)), (10, sobe(-2)), (12, desce(3)), (13, desce(4)), (15, dict(pau(.02), sz=1.03, incl=0, quadril=0, tomba=0, cab=(4, 0, 0))),
                  (17, dict(pau(.02), incl=15, quadril=-.03, sz=.96, vai=.02, pesc=(.05, 0), cab=(4, 0, 6), olho=1)), (19, dict(sz=1., cab=(1, 0, 6))), (21, dict(vai=0, pesc=(0, 0), incl=-5, quadril=.01, sz=1.06, cab=(-8, -8, -4), boca=1)), (22, dict(cab=(-8, 8, 4))), (23, dict(olho=0, boca=0, sz=1.02, incl=-1, cab=(0, 0, 0)) | pau(.10)), laco=True)


def t_ovelha(b):
    """Roda a dobadoura e enrola o novelo; a linha engancha, ela se assusta e ri escondida atras da la."""
    enrola = lambda f: dict(mao_d=('peito', .05, .16, .04), ferr_d=(0, 0, 0), mao_e=('chao', .12 + .07 * math.cos(f), .36 + .05 * math.sin(f), .60 + .07 * math.sin(f)), ferr=(70, 0, 20)); ks = [(t, dict(enrola(t * math.pi / 2.), giro_obra=t * 24., tomba=2.5 * (1 if t % 4 < 2 else -1), sz=1.02 if t % 2 else .98, cab=(12, 0, 6 if t % 4 < 2 else -2))) for t in range(1, 13)]
    ri = dict(mao_d=('boca', -.05, .07, -.01), mao_e=('peito', .05, .06, .0), ferr=(20, 0, 0), incl=4, quadril=-.03, giro=8, tomba=0)
    return chaves(b, 24, (0, dict(enrola(0), banca=1., incl=5, obra=(0, 0, 0, 1, 1, 1), cab=(12, 0, 4))), *ks, (13, dict(enrola(0), giro_obra=300., mao_e=('chao', .30, .30, .78), sz=1.08, incl=-7, tomba=0, cab=(-4, 0, 0), boca=1)), (14, dict(giro_obra=292., sz=.95)), (16, dict(ri, boca=0, olho=1, sz=.94, cab=(12, 8, 10), giro_obra=300.)), (17, dict(sz=.99)), (18, dict(sz=.94)), (19, dict(sz=.99)), (20, dict(olho=0, sz=.97, cab=(4, 12, 14))), (22, dict(sz=1., cab=(4, 10, 10), giro_obra=316.)), (23, dict(enrola(0), giro=0, incl=5, quadril=0, cab=(12, 0, 4), giro_obra=342.)), laco=True)


TRABALHOS = dict(joao=t_joao, galinha=t_galinha, vaca=t_vaca, ovelha=t_ovelha, sapo=t_sapo, preguica=t_preguica, onca=t_onca, jabuti=t_jabuti, lobo=t_lobo, capivara=t_capivara, tatu=t_tatu, angola=t_angola, tamandua=t_tamandua, quati=t_quati, arara=t_arara, tucano=t_tucano)


# ------------------------------------------------------------------ o que so um deles faz
def susto_tatu(b):
    """Tatu assustado vira bola: encolhe tudo atras da casca, balanca e espia."""
    bola_ = dict(quadril=-(b.L - .16) / b.u, sz=.90, incl=52, cab=(50, 0, 0), pesc=(-.17, -.27), csz=.88, rabo=(75, 0, 0), rabo2=(55, 0, 0), maos=('peito', .10, -.06, .02), pes=((.02, .0, 0), (.02, .0, 0)), orelha=((-100, 0), (-100, 0)), olho=1, boca=0)
    return chaves(b, 18, (0, dict(boca=1)), (1, dict(quadril=-.05, sz=.92, cab=(4, 0, 0))), (2, dict(pulo=.14, quadril=.02, sz=1.14, incl=-10, cab=(-12, 0, 0), maos=(1., .2, .5), pes=((0, 0, 20), (0, 0, 20)))), (4, dict(bola_, pulo=.06)), (5, dict(pulo=0, sz=.84)), (6, dict(sz=.94, tomba=7)), (8, dict(tomba=-6)), (10, dict(tomba=3)), (11, dict(tomba=0)), (13, dict(incl=26, cab=(-4, 0, 18), pesc=(0, -.10), orelha=((-20, 0), (-20, 0)), rabo=(0, 0, 0), rabo2=(0, 0, 0), olho=0)), (14, dict(cab=(-4, 0, -18))), (16, dict(quadril=-.03, sz=1.05, incl=4, cab=(4, 0, 0), pesc=(0, 0), maos=(.45, .2, -.6), orelha=((0, 0), (0, 0)), pes=((0, 0, 0), (0, 0, 0)))), (17, dict(BASE, maos=None)))


def susto_jabuti(b):
    """Recolhe o pescoco para dentro do casco, espera, e sobe o olho devagar para ver se ja passou."""
    dentro = dict(pesc=(-.03, -.20), csz=.92, quadril=-.08, sz=.90, incl=6, cab=(4, 0, 0), maos=('peito', .10, .0, .06), pes=((0, 0, 0), (0, 0, 0)))
    return chaves(b, 16, (0, dict(boca=1)), (1, dict(quadril=.02, pulo=.10, sz=1.12, incl=-8, cab=(-10, 0, 0), pesc=(.02, .10), maos=(1., .2, .5), pes=((0, 0, 22), (0, 0, 22)))), (3, dict(dentro, pulo=0, boca=0, olho=1)), (4, dict(sz=.95)), (5, dict(sz=.90)), (8, dict(olho=0, pesc=(-.02, -.12), cab=(-4, 0, 22))), (10, dict(cab=(-4, 0, -22))), (12, dict(pesc=(.02, .05), sz=1.05, quadril=0, incl=-3, cab=(-8, 0, 0), maos=(.6, .3, -.3))), (13, dict(olho=1)), (14, dict(olho=0)), (15, dict(BASE, maos=None)))


def mania_tatu(b, qs):
    """La pelo meio cruza os bracos e bate o pe; depois disfarca e solta."""
    n = len(qs); a, z = round(n * .42), round(n * .86); x = (('peito', -.05, .055, .015), ('peito', -.04, .035, -.035))
    for f, q in enumerate(qs):
        u = min(1., max(0., min(f - a, z - f) / 2))
        q['mao_e'], q['mao_d'] = misturar(q['mao_e'], x[0], u), misturar(q['mao_d'], x[1], u)
        if a + 3 <= f < z - 2 and (f - a) % 3 == 0: q['pes'] = (q['pes'][0], (0., 0., -20.))
    return qs


def mania_maos(ini, fim, e, d):
    """No meio da olhada as maos vao para um lugar conhecido e voltam."""
    def f(b, qs):
        n = len(qs); a, z = round(n * ini), round(n * fim)
        for k, q in enumerate(qs):
            u = min(1., max(0., min(k - a, z - k) / 2)); q['mao_e'], q['mao_d'] = misturar(q['mao_e'], e, u), misturar(q['mao_d'], d, u)
        return qs
    return f


MANIAS = dict(tatu=mania_tatu, joao=mania_maos(.30, .95, ('peito', .175, -.05, -.16), ('peito', .175, -.05, -.16)), galinha=mania_maos(.55, .98, ('peito', .06, .05, -.06), ('peito', .06, .05, -.06)), ovelha=mania_maos(.36, .92, ('peito', .02, .05, .0), ('peito', .0, .035, -.045)))
PROPRIOS = dict(tatu=dict(assustar=susto_tatu), jabuti=dict(assustar=susto_jabuti))


def do_bicho(b):
    if b.id in MANIAS: b.jeito['mania'] = MANIAS[b.id]
    out = {}
    for n in NOMES:
        f = PROPRIOS.get(b.id, {}).get(n) or (TRABALHOS[b.id] if n == 'trabalhar' else globals()[n]); out[n] = sobras(b, f(b), n in LACOS)
    return out
