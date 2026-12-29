"""A forma dos 16 moradores, em massa. Metros; o bicho olha para -Y; cada parte no espaco do osso dela:
tronco: origem no quadril. cabeca: origem no pescoco. braco, antebraco e perna: ao longo de Z, do comeco ao fim do osso. pe: origem no chao.
mao_E: onde a mao segura (a ferramenta). bancada e obra: no chao, na frente do bicho; so aparecem em `trabalhar`.
"""
import math
import numpy as np
from mathutils import Matrix, Vector as V
from moradores import *
from moradores import R, Q

PRETO, BRANCO, BOCA, LINGUA = 'olho', 'branco', 'boca', '#E8857F'
CORPOS, BICHOS = {}, {}


def bicho(**k):
    def f(fn): b = Bicho(fn.__name__, **k); CORPOS[b.id] = fn; BICHOS[b.id] = b; return fn
    return f


# ------------------------------------------------------------------ partes de todos
def corpo(b, c, perfil, manchas=(), centro=0, **k):
    """Tronco: perfil = (raio, altura) em fracao de C e T, com a frente mais cheia embaixo."""
    q = np.array([(max(0., r * b.C), z * b.T) for r, z in liso(perfil, 4)]); d = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; n = max(8, round(Q.dens * .72)); x = np.linspace(0, d[-1], n); p = list(zip(np.interp(x, d, q[:, 0]), np.interp(x, d, q[:, 1]))); g = G(c); g.torno(p, esc=(1, b.fundo, 1)); return g.fim(manchas=manchas, bevel=.0)


def membros(b, pele_, r1=.075, r2=.066, mao=.082, manga=None, luva=None, perna=None, rp=.088, pe=None, pe_r=(.10, .15, .07), dedos=0, dedo_cor=None, dedo_pe=0, garra=1., casco=None):
    l1, l2 = b.braco; lp = b.canela()
    for s, l in ((1, 'E'), (-1, 'D')):
        with no('braco_' + l): g = G(manga or pele_); g.membro((0, 0, 0), (0, 0, l1), r1 * (1.1 if manga else 1), r1 * .96 * (1.08 if manga else 1)); g.fim()
        with no('antebraco_' + l):
            if casco: loft([(0, 0, 0), (0, 0, l2 * .60), (0, 0, l2 + mao * .30)], [r1 * .95, r2, mao], pele_, n=8, faixas=(casco, lambda u: u > .55))      # a cor muda num anel so, sem serrilhado
            else: g = G(pele_); g.membro((0, 0, 0), (0, 0, l2), r1 * (.82 if manga else .95), r2); g.fim(); g = G(luva or pele_); g.bola(mao, (0, 0, l2 + mao * .15), (1, 1, 1.05)); g.fim()
            if dedos:
                g = G(dedo_cor or luva or pele_)
                for i in range(dedos): a = R((i - (dedos - 1) / 2) * 52); g.membro((math.sin(a) * mao * .55, 0, l2 + mao * (.25 + .5 * math.cos(a))), (math.sin(a) * mao * 1.02, 0, l2 + mao * (.35 + .95 * math.cos(a) * garra)), mao * .27, mao * .17)
                g.fim()
        with no('perna_' + l): g = G(perna or pele_); g.membro((0, 0, 0), (0, 0, lp), rp, rp * .94); g.fim()
        with no('pe_' + l):
            g = G(pe or perna or pele_); x, y, z = pe_r; g.bola(1, (0, -y * .32, z * .96), pe_r, quad=.9); g.fim()
            if dedo_pe:
                g = G(dedo_cor or PRETO)
                for i in range(dedo_pe): k = i - (dedo_pe - 1) / 2; g.bola(x * .24, (k * x * .62, -y * (1.24 - .10 * abs(k)), z * .62), (1, 1.35, .8))
                g.fim()


def olhos(pele, x, z, r, esc=(.78, 1.2, .5), brilho=.36, palpebra=None, corte=.12, cai=0, aro=None, iris=None, fecha=1., grosso=.28, n=12, cor_fecha=PRETO, luz=.44):
    """Olhos preto-brilhantes com um brilho em cima; fechados, viram um arco. `palpebra` cobre a parte de cima (sono, serenidade); aro e iris = (cor, tamanho)."""
    with no('cabeca', 'Olhos_abertos'), redondo(n):
        for q, k, f in ((aro, 1, .15), (iris, 1.05, .20)):
            if q: w = G(q[0], POLIDA if q is iris else None); [grudar(w, r * q[1], pele.frente(s * x, z), (esc[0] * 1.1 * k, esc[1], f)) for s in (-1, 1)]; w.fim()
        o = G(PRETO); [grudar(o, r, pele.frente(s * x, z), esc, gira=s * cai) for s in (-1, 1)]; o.fim(); Q.minimo = 6; h = G(BRANCO)
        for s in (-1, 1):
            pm = pele.frente(s * x, z); M = base_em(*pm); h.bola(r * brilho, M @ V((-r * .26, r * (luz if not palpebra else min(luz, corte - .20)), r * esc[2] * .80)), irr=0)
            if palpebra: Q.minimo = n; tampa(r * 1.16, base_em(*pm, gira=s * cai), corte, palpebra, (esc[0] * 1.06, esc[1] * .98, esc[2] * 1.18)); Q.minimo = 6
        h.fim()
    with no('cabeca', 'Olhos_fechados'):
        o = G(cor_fecha)
        for s in (-1, 1): o.fio([pele.frente(s * x + dx * r, z - r * .15 * fecha - (1 - dx * dx) * r * .42 * fecha + r * .1)[0] for dx in (-1, -.4, .4, 1)], r * grosso)
        o.fim()


def traco(pele, pts, r, c=PRETO, malha_='Corpo', osso='cabeca'):
    with no(osso, malha_): g = G(c); g.fio([pele.frente(x, z)[0] for x, z in pts], r); g.fim()


def bocas(pele, z, larg, r=.011, sobe=.35, aberta=(1., .8), dente=False):
    """Boca desenhada no focinho: um sorriso e uma aberta, com lingua."""
    with no('cabeca', 'Boca_sorriso'):
        o = G(PRETO); o.fio([pele.frente(larg * a, z + larg * sobe * (a * a - .4))[0] for a in (-1, -.6, 0, .6, 1)], r); o.fim()
    if aberta:
      with no('cabeca', 'Boca_aberta'):
        o, l = G(BOCA), G(LINGUA); pm = pele.frente(0, z - larg * .1); grudar(o, larg * .8, pm, (aberta[0], aberta[1], .24)); M = base_em(*pm); l.bola(larg * .46, M @ V((0, -larg * .8 * aberta[1] * .42, larg * .07)), (1.1, .8, .5), M=None, irr=0); o.fim(); l.fim()
    if dente:
        for m in ('Boca_sorriso', 'Boca_aberta'):
            with no('cabeca', m): g = G('#FFF6E4'); M = base_em(*pele.frente(0, z - (larg * .25 if m == 'Boca_sorriso' else -larg * .28))); g.caixa((larg * .62, larg * .5, larg * .24), (0, 0, larg * .12), M=M); g.fim(bevel=.008)


def sorriso_lado(pele, pts, r=.011, c=PRETO):
    """Focinho comprido esconde a boca de quem olha de cima: o sorriso vai pelos lados e sobe na bochecha. pts = (frente, altura)."""
    with no('cabeca', 'Boca_sorriso'):
        g = G(c)
        for s in (-1, 1): g.fio([p - m * r * .2 for p, m in (pele.raio((0, -f, z), (s, 0, 0)) for f, z in pts)], r)
        g.fim()


def boca_lado(pele, pts, queixo, lingua, c, r=.022):
    """A aberta do focinho comprido: vermelho nos dois lados, queixo caido e a lingua saindo pelo canto, que e o que se ve de cima."""
    with no('cabeca', 'Boca_aberta'), redondo(7):
        g = G(BOCA)
        for s in (-1, 1): g.fio([p - m * r * .45 for p, m in (pele.raio((0, -f, z), (s, 0, 0)) for f, z in pts)], r)
        g.fim(); g = G(c); g.membro(*queixo); g.fim(); g = G(LINGUA); g.fio(lingua, .030, .024); g.fim()


def bochechas(pele, x, z, r, c='bochecha'):
    with no('cabeca'), redondo(8): g = G(c); [grudar(g, r, pele.frente(s * x, z), (1.15, .8, .28)) for s in (-1, 1)]; g.fim()


def orelhas(b, c, dentro, piv, forma):
    """Uma de cada lado, no osso proprio. forma(g, s) modela no espaco da cabeca; dentro = (cor, funcao)."""
    for s, l in ((1, 'E'), (-1, 'D')):
        with no('orelha_' + l, piv=(s * piv[0], piv[1], piv[2])):
            g = G(c); forma(g, s); g.fim()
            if dentro: g = G(dentro[0]); dentro[1](g, s); g.fim()


def pano(perfil, c, pos=(0, 0, 0), esc=(1, 1, 1), M=None, **k): g = G(c); g.torno(perfil, pos=pos, esc=esc, M=M); return g.fim(**k)


def placa(C, z0, z1, ang, topo=None, r=.05, meio=0, onda=0.):
    """Campo de mancha em volta do tronco: um retangulo de canto redondo, com meia largura `ang` graus embaixo e `topo` em cima, virado para `meio` (0 = frente)."""
    topo = ang if topo is None else topo; zc, hz = (z0 + z1) / 2, (z1 - z0) / 2
    def f(v):
        az = (np.degrees(np.arctan2(v[:, 0], -v[:, 1])) - meio + 180) % 360 - 180; k = np.clip((v[:, 2] - z0) / (z1 - z0), 0, 1); w = np.radians(ang + (topo - ang) * k * k * (3 - 2 * k)) * C; a = np.abs(np.radians(az)) * C - w + r; h = np.abs(v[:, 2] - zc) - hz + r
        d = r - np.hypot(np.maximum(a, 0), np.maximum(h, 0)) - np.minimum(np.maximum(a, h), 0); return d + (onda * np.array([noise.noise(V(p) * 6.) for p in v]) if onda else 0)
    return f


def avental(b, c, borda, z0=-.10, z1=.76, ang=64, topo=36):
    """Avental como mancha de massa: borda por baixo, pano por cima. Acompanha a barriga e nunca descola."""
    T, C = b.T, b.C; return [(placa(C, (z0 - .05) * T, (z1 + .05) * T, ang + 5, topo + 5, .07), borda, .010), (placa(C, z0 * T, z1 * T, ang, topo, .055), c, .010)]


def cinta(pele, pts, r, c, centro, n=3, osso='tronco', malha_='Corpo'):
    """Tira grudada na pele, passando por (az, el) vistos de `centro`."""
    q = []
    for x, y in zip(pts, pts[1:]): q += [(x[0] + (y[0] - x[0]) * i / n, x[1] + (y[1] - x[1]) * i / n) for i in range(n)]
    with no(osso, malha_): g = G(c); g.fio([p + m * r * .45 for p, m in (pele.polar(a, e, centro) for a, e in q + [pts[-1]])], r); g.fim()


def laco(b, pele, c, z, r=.045, ini=62):
    """No do avental nas costas, com a tira em volta."""
    cinta(pele, [(ini, 0), (180, 0), (360 - ini, 0)], .014, c, (0, 0, z * b.T), 4); p, m = pele.polar(180, 0, (0, 0, z * b.T))
    with no('tronco'):
        g = G(c); M = base_em(p, m); [g.bola(r, (s * r * 1.05, r * .15, r * .3), (1.15, .75, .45), (0, 0, s * 18), M=M, irr=0) for s in (-1, 1)]; g.bola(r * .45, (0, 0, r * .4), M=M, irr=0); g.fim()


# ------------------------------------------------------------------ os doze da 0.3
@bicho(altura=1.25, L=.13, T=.37, C=.275, fundo=.92, braco=(.155, .150), pe_x=.140, tornozelo=.075, jeito=dict(vivo=.75, peso=1.1, tempo=1.15, passo=.30, poses_passo=8, ginga=5., bracos=.34, peito=2., ar=1.2, danca='molinho', orelha_tique=((9, 0, 45), (17, 1, 40)), pisca_em=(4, 5, 14, 19, 20),
       olhada=[(0, 0, 0, 0), (4, 0, 1, 0), (7, 18, -3, 4), (13, 20, -2, 5), (16, 0, 3, 0), (19, -8, -3, -5), (22, -8, -3, -5), (24, 0, 0, 0)], solta=(.50, .26, -.78)))
def capivara(b):
    """Padeira. Blocada, serena, palpebra a meio pau; avental e chapeu de cozinheira."""
    pelo, escuro, claro = '#A9713F', '#6B4428', '#C48F5C'; b.boca = (0, -.44, .17); b.alto_mesa = .34
    with no('tronco'):
        ps = corpo(b, pelo, [(0, -.20), (.62, -.16), (.94, .02), (1.0, .28), (.94, .55), (.78, .80), (.52, 1.0), (0, 1.08)], manchas=avental(b, 'cal', 'azul')); p0 = Pele(ps); laco(b, p0, 'azul', .42); cinta(p0, [(38, 0), (70, 38), (120, 48), (180, 46), (240, 48), (290, 38), (322, 0)], .013, 'azul', (0, 0, b.T * .72), 2)
        g = G('azul'); g.caixa((.15, .070, .024), (0, 0, .010), M=base_em(*p0.polar(0, 0, (0, 0, b.T * .20)))); g.fim(bevel=.010)
    membros(b, pelo, .080, .070, .084, perna=pelo, rp=.092, pe=escuro, pe_r=(.095, .135, .060))
    with no('cabeca'):
        g = G(pelo); g.bola(.33, (0, .03, .285), (1.0, .90, .90), quad=.80); g.bola(.225, (0, -.245, .190), (1.04, .92, .84), (-14, 0, 0), quad=.74); cab = g.fim(alvo=700, voxel=.026)
        pele = Pele(cab, incl=24, centro=(0, 0, .28)); foc = Pele(cab, incl=5, centro=(0, 0, .28))
        n = G(escuro, .72); M = base_em(*Pele(cab, incl=28, centro=(0, -.24, .2)).frente(0, .085))
        with redondo(10): n.bola(.100, (0, 0, -.004), (1.15, .66, .34), M=M, quad=.85); n.fim()
        g = G(PRETO); [g.bola(.019, (s * .050, -.012, .032), (1, .8, .5), M=M, irr=0) for s in (-1, 1)]; g.fim()
    olhos(pele, .195, .085, .064, palpebra=pelo, corte=.50, cai=-17); bocas(foc, -.112, .105, .014, .42, (1., .85), dente=True); bochechas(foc, .185, -.045, .042, '#DB8660')
    orelhas(b, pelo, (escuro, lambda g, s: g.bola(.040, (s * .235, .048, .560), (.9, .5, 1), (12, s * 18, 0))), (.225, .08, .50), lambda g, s: g.bola(.068, (s * .235, .085, .555), (1, .6, 1.1), (0, s * 18, 0)))
    with no('chapeu', piv=(0, .10, .54)):
        M = Matrix.Translation((0, .11, .545)) @ Matrix.Rotation(R(-10), 4, 'X'); f = G('azul'); f.torno([(.138, -.04), (.152, -.03), (.150, .045), (.138, .05)], M=M); f.fim()
        c = G('cal'); c.bola(.145, (0, 0, .115), (1.10, 1.1, .72), M=M); [c.bola(.088, (.112 * math.sin(R(a)), .112 * math.cos(R(a)), .118), (1, 1, .85), M=M) for a in range(36, 360, 72)]; c.fim(alvo=230, voxel=.022)
    with no('mao_E', 'Oficio'):
        m, k = G('madeira2'), G('azul'); m.membro((-.30 + .055, 0, 0), (-.055, 0, 0), .050); k.membro((-.385, 0, 0), (.085, 0, 0), .022); m.fim(); k.fim()
    z = b.alto_mesa
    with no('bancada', 'Oficio', piv=(0, -.62, 0)):
        g = G('madeira2'); g.torno([(0, z - .055), (.27, z - .055), (.285, z - .03), (.27, z), (0, z)], pos=(0, -.62, 0), esc=(1.12, .86, 1), segs=14); g.fim(bevel=.014); g = G('madeira'); g.torno([(.13, -.01), (.115, .06), (.095, z - .05)], pos=(0, -.62, 0), segs=8); g.fim()
        f = G('#FFFBF0'); f.bola(.030, (.215, -.68, z), (1.3, 1, .5)); f.bola(.022, (-.20, -.51, z), (1.4, 1, .5)); f.fim()
    with no('obra', 'Oficio', piv=(0, -.62, z)): g = G('#F2D9A6'); g.bola(.100, (0, -.62, z + .045), (1.15, .95, .62)); g.fim()


@bicho(altura=1.10, L=.12, T=.35, C=.27, fundo=.92, braco=(.150, .145), pe_x=.14, abre=16, tornozelo=.075, jeito=dict(vivo=.85, peso=1.7, tempo=1., passo=.30, poses_passo=8, alto_pe=.13, ginga=7., bracos=.42, peito=7., danca='bate', orelha_tique=((6, 1, -35), (18, 0, 40)), pisca_em=(9, 15),
       olhada=[(0, 0, 4, 0), (2, 0, 6, 0), (4, 22, 4, 3), (11, 24, 6, 3), (12, -20, 8, -3), (18, -22, 5, -3), (20, 0, 12, 0), (22, 0, 2, 0), (24, 0, 4, 0)], solta=(.52, .20, -.74)))
def tatu(b):
    """Ferreiro ranzinza: casca em faixas nas costas, bigodao, avental de couro."""
    pele_, casca, casca2, claro = '#D3BAA0', '#8E8074', '#6F6259', '#A79786'; b.boca = (0, -.42, .13); b.alto_mesa = .32
    with no('tronco'):
        ps = corpo(b, pele_, [(0, -.20), (.60, -.16), (.90, .02), (.95, .26), (.90, .52), (.76, .80), (.50, 1.0), (0, 1.07)], manchas=avental(b, '#8A5A3A', '#5E3B26', ang=60, topo=34)); T, C = b.T, b.C
        # costas: escudo de cima, faixas que se cobrem, escudo de baixo
        r = lambda z: C * 1.22 * math.sqrt(max(.02, 1 - ((z / T - .40) / .82) ** 2)); f = [(-.30, .02)] + [(.02 + .125 * i, .02 + .125 * (i + 1)) for i in range(4)] + [(.52, 1.14)]
        for i, (a, z) in enumerate(f):
            a, z = a * T, z * T; k = 3 if i in (0, len(f) - 1) else 1; e = .018 if 0 < i < len(f) - 1 else .012
            pf = [(r(a) + e * .3, a - .012), (r(a) + e + .010, a + .004)] + [(r(a + (z - a) * j / k) + e * (1 - j / k), a + (z - a) * j / k) for j in range(1, k + 1)]; concha(pf, casca if i % 2 == 0 else claro, -92, 92, (1, .96), esp=.045, n=max(8, lados(C)))
        b.ombro = (C * .84, -.075, T * .80)
    membros(b, pele_, .074, .068, .084, perna=pele_, rp=.086, pe=casca, pe_r=(.092, .125, .060), dedo_cor='#F0E6D2', dedo_pe=3)
    with no('rabo', piv=(0, .24, -.02)): loft([(0, .19, -.0), (0, .33, -.045), (0, .45, -.04)], [.085, .066, .050], casca, manchas=[(lambda v: .022 - np.abs(((v[:, 1] - .2) % .09) - .045), claro, 0)], k=2, ponta=(.2, 1))
    with no('rabo2', piv=(0, .44, -.042)): loft([(0, .43, -.042), (0, .53, -.01), (0, .60, .05)], [.050, .036, .022], casca2, k=1)
    # casquete: cobre a nuca e desce em bico na testa
    casquete = lambda v: (v[:, 2] - .30) * .9 + (v[:, 1] + .02) * .85 + .06 * np.exp(-(v[:, 0] / .07) ** 2) - .02 * np.cos(v[:, 0] * 22)
    with no('cabeca'):
        g = G(pele_); g.bola(.285, (0, .02, .255), (1.06, .95, .92)); g.bola(.175, (0, -.215, .170), (1.08, 1.05, .84)); g.bola(.095, (0, -.355, .135), (1.15, .9, .9)); cab = g.fim(alvo=620, voxel=.025, manchas=[(casquete, casca, .014)]); foc = Pele(cab, 0, (0, 0, .25)); pele = Pele(cab, 20, (0, 0, .25))
        n = G('#8C5E55', POLIDA)
        with redondo(9): grudar(n, .056, Pele(cab, 35, (0, -.25, .15)).frente(0, .045), (1.2, .85, .8)); n.fim()
        g = G(claro); cp = Pele(cab, 0, (0, .02, .25)); grudar(g, .100, cp.polar(0, 56, (0, .02, .25)), (1.35, .95, .30)); [grudar(g, .072, cp.polar(s * 60, 48, (0, .02, .25)), (1.0, 1.05, .30)) for s in (-1, 1)]; g.fim()
        g = G('#F7EFE0')       # sobrancelha; o bigode vai com a boca e pula quando ele fala
        for s in (-1, 1): g.fio([p + m * .016 for p, m in (pele.frente(s * x, z) for x, z in ((.058, .130), (.122, .134), (.185, .096)))], .027, .017)
        g.fim()
    olhos(pele, .122, .030, .056, esc=(.86, 1.12, .5)); bochechas(pele, .165, -.055, .034, '#E0A48C'); bocas(foc, -.142, .062, .012, .2, (1.15, .95))
    for m, sobe in (('Boca_sorriso', 0), ('Boca_aberta', .030)):
        with no('cabeca', m):
            g = G('#F7EFE0')
            for s in (-1, 1): p = foc.frente(s * .040, -.085 + sobe)[0]; g.fio([p + V((0, -.006, 0)), p + V((s * .080, .0, -.010 + sobe * .5)), p + V((s * .150, .045, .035 + sobe))], .042, .016)
            g.fim()
    ov = lambda k: lambda g, s: g.bola(.125, (s * .165, .050 - (1 - k) * .070, .600), (.56 * k, .26 * k, 1.02 * k), (8, s * 16, s * 14))
    orelhas(b, '#B79A86', ('#E8B8A6', ov(.72)), (.140, .06, .49), ov(1))
    with no('mao_E', 'Oficio'):
        m, k = G('madeira'), G('metal2'); m.membro((0, 0, -.045), (0, 0, .235), .023); m.fim(); k.caixa((.100, .190, .105), (0, -.012, .255), topo=(.92, .96)); k.fim(bevel=.018)
    z = b.alto_mesa
    with no('bancada', 'Oficio', piv=(0, -.60, 0)):
        g = G('madeira'); g.torno([(0, -.01), (.165, -.01), (.150, .04), (.142, .130), (0, .135)], pos=(0, -.60, 0), segs=10); g.fim(bevel=.012)
        a = G('metal2'); a.caixa((.17, .13, .05), (0, -.60, .152)); a.caixa((.095, .085, .07), (0, -.60, .205)); a.caixa((.24, .135, .085), (0, -.60, z - .042)); a.cone(.050, .008, .13, (-.115, -.60, z - .042), (0, -90, 0), segs=8); a.fim(bevel=.014)
    with no('obra', 'Oficio', piv=(0, -.60, z)): g = G('brasa'); g.caixa((.13, .055, .040), (.0, -.60, z + .020)); g.fim(bevel=.012)


# ------------------------------------------------------------------ aves e outras partes repetidas
def asas(b, c, ponta, larg=.085, manga=None):
    """Braco chato de ave: duas pas e tres penas na ponta. No osso, Z vai ao longo e Y aponta para tras."""
    l1, l2 = b.braco
    for l in 'ED':
        with no('braco_' + l):
            if manga: loft([(0, 0, -.01), (0, .008, l1 * .45), (0, .014, l1 * .92)], [(.066, larg * .82), (.080, larg * 1.16), (.072, larg * 1.22)], manga, cima=(0, 1, 0))
            else: loft([(0, 0, -.01), (0, .008, l1 * .5), (0, .012, l1)], [(.052, larg * .72), (.050, larg * .92), (.046, larg)], c, cima=(0, 1, 0))
        with no('antebraco_' + l):
            loft([(0, .012, 0), (0, .012, l2 * .45), (0, 0, l2 * .95)], [(.046, larg), (.042, larg * .98), (.034, larg * .62)], c, cima=(0, 1, 0)); g = G(ponta)
            for y, z, a, r in ((.075, l2 * .62, 52, .9), (.040, l2 * .92, 26, 1.), (-.006, l2 * 1.05, 0, 1.05)): g.bola(.062 * r, (0, y, z + .01), (.46, .52, 1.12), (-a, 0, 0), irr=0)
            g.fim()


def pes_ave(b, c, r=.032, dedo=.095, coxa=None):
    """Canela fina e tres dedos."""
    b.rp = r
    lp = b.canela()
    for l in 'ED':
        with no('perna_' + l):
            g = G(c); g.membro((0, 0, 0), (0, 0, lp), r); g.fim()
            if coxa: g = G(coxa[0]); g.bola(coxa[1], (0, 0, .012), (1, 1, .85), irr=0); g.fim()      # tapa o vao entre a canela e a barriga
        with no('pe_' + l):
            g = G(c); g.membro((0, 0, b.tornozelo), (0, 0, .034), r)
            for a in (-34, 0, 34): g.membro((0, .012, .030), (math.sin(R(a)) * dedo, -math.cos(R(a)) * dedo, .026), r * .95, r * .80)
            g.fim()


def bico_baixo(b, pts, raios, c, abre, piv, lingua=None):
    """Parte de baixo do bico nas duas bocas: fechada, e aberta girando em volta de `piv`."""
    for m, a in (('Boca_sorriso', 0), ('Boca_aberta', abre)):
        M = np.array(Matrix.Translation(piv) @ Matrix.Rotation(R(a), 4, 'X') @ Matrix.Translation([-x for x in piv]))
        with no('cabeca', m):
            loft(pts, raios, c, k=2, M=M, alfa=.7)
            if a and lingua: loft([np.array(p) + [0, 0, r[1] * .75] for p, r in zip(pts, raios)][:-1] + [(pts[-1][0], pts[-1][1] * .97, pts[-1][2] + .02)], [(r[0] * .6, r[1] * .5) for r in raios], lingua, M=M)


# ------------------------------------------------------------------ angola, tamandua, quati, arara, tucano
@bicho(altura=1.15, L=.19, T=.40, C=.315, fundo=1.04, braco=(.125, .125), pe_x=.115, quadril_x=.115, abre=8, tornozelo=.07, pe_y=(.09, .05), asa=True, quadril_z=.11, ombro=(.265, -.02, .285), nariz_alto=6,
       jeito=dict(vivo=1.15, peso=.8, tempo=.8, passo=.20, poses_passo=6, alto_pe=.09, ginga=6., bracos=.22, peito=4., cabeceio=7., danca='roda', abana=5, rabo_mole=1.2, folegos=2, pisca_em=(8, 16), solta=(.30, -.06, -.80), solta_ferr=0,
       olhada=[(0, 0, 0, 0), (2, 26, -4, 10), (6, 28, -4, 10), (7, -24, 4, -10), (10, -26, 4, -12), (11, 0, 30, 0), (12, 0, -6, 0), (13, 0, 28, 0), (14, 4, -6, 0), (18, 34, 0, 14), (21, 30, 0, 14), (24, 0, 0, 0)]))
def angola(b):
    """Carteira apressada: uma bola pintadinha, crista de chifre, barbela vermelha e a bolsa de cartas atravessada."""
    pena, escuro, face, pinta_c = '#4B5570', '#39415A', '#DDE9EE', '#F2F5F2'; b.boca = (0, -.335, .165)
    with no('tronco'):
        g = G(pena); g.bola(.315, (0, .01, .16), (1, 1.04, .90)); g.bola(.20, (0, .20, .24), (.95, 1., .8)); g.bola(.175, (0, -.055, .36), (1, 1, .95)); ps = g.fim(alvo=560, voxel=.028); p = Pele(ps, 0, (0, 0, .17))
        lug = [p.polar(az + (15 if k % 2 else 0), el) for k, el in enumerate((-32, -8, 16, 40)) for az in range(0, 360, 30 if el < 30 else 40)]; pinta(lug, .024, pinta_c)
        g = G(face); g.torno([(.165, .345), (.188, .365), (.178, .395), (.150, .41)], pos=(0, -.055, 0)); g.fim(bevel=0)
    with no('rabo', piv=(0, .30, .26)):
        for x, a in ((-.07, -22), (.07, 22), (0, 0)): loft([(x * .5, .29, .25), (x, .39, .315), (x * 1.5, .47, .36)], [(.050, .030), (.052, .024), (.034, .018)], escuro if x else pena)
    asas(b, pena, escuro, .095); pes_ave(b, '#E0913C')
    with no('cabeca'):
        g = G(face); g.bola(.205, (0, -.045, .175), (1.0, 1.02, 1.0)); g.membro((0, -.03, -.05), (0, -.04, .10), .135, .15); cab = g.fim(alvo=420, voxel=.024, manchas=[(lambda v: v[:, 1] * 1.0 + (v[:, 2] - .20) * .55 + .012, pena, .008)]); pele = Pele(cab, 16, (0, 0, .18))
        loft([(0, -.21, .180), (0, -.29, .172), (0, -.352, .140)], [(.062, .046), (.044, .036), (.016, .014)], '#EFA23E', k=2, alfa=.75)
        g = G('#D2452F')
        for s in (-1, 1): g.bola(.052, (s * .095, -.205, .062), (.55, .75, 1.25), (0, s * -10, 0), irr=0)
        g.fim()
        loft([(0, -.075, .34), (0, -.045, .43), (0, .025, .485)], [(.052, .066), (.040, .050), (.018, .022)], '#C98142', k=2)
    olhos(pele, .118, .045, .047, esc=(.85, 1.15, .5)); bochechas(pele, .150, -.052, .030, '#EFA79A')
    bico_baixo(b, [(0, -.20, .143), (0, -.27, .132), (0, -.315, .122)], [(.046, .022), (.034, .018), (.014, .010)], '#D9822B', 26, (0, -.17, .14), LINGUA)
    # bolsa de carta
    cinta(p, [(-38, 62), (-10, 30), (30, 2), (54, -14)], .017, '#8A5A3A', (0, 0, .17), 3); cinta(p, [(-38, 62), (-90, 58), (-150, 40), (160, 10), (110, -8), (80, -12)], .017, '#8A5A3A', (0, 0, .17), 2)
    with no('tronco'):
        q, m = p.polar(62, -14); M = base_em(q, m); g = G('#F2B233'); g.caixa((.215, .165, .090), (0, -.01, .038), M=M); g.caixa((.225, .085, .022), (0, .040, .088), M=M); g.fim(bevel=.018)
        g = G('cal'); g.caixa((.120, .085, .014), (.018, .100, .030), (0, 0, -9), M=M); g.caixa((.110, .080, .014), (-.030, .092, .052), (0, 0, 8), M=M); g.fim(bevel=.004); g = G('#D2452F'); g.bola(.020, (0, .012, .100), (1, 1, .5), M=M, irr=0); g.fim()
    with no('mao_E', 'Oficio'):
        g = G('cal'); g.caixa((.170, .016, .120), (0, -.015, .060)); g.fim(bevel=.006); g = G('#E3D3B4'); g.fio([(-.080, -.026, .115), (0, -.026, .052), (.080, -.026, .115)], .006); g.fim(); g = G('#D2452F'); g.bola(.020, (0, -.028, .055), (1, .5, 1), irr=0); g.fim()
    with no('bancada', 'Oficio', piv=(0, -.60, 0)):
        g = G('madeira2'); g.membro((0, -.60, -.02), (0, -.60, .20), .034); g.fim()
        g = G('azul'); g.caixa((.25, .19, .17), (0, -.60, .275)); g.cone(.128, .128, .19, (0, -.505, .355), (90, 0, 0), segs=12); g.fim(bevel=.018)
        g = G('#23405F'); g.caixa((.150, .022, .024), (0, -.700, .330)); g.caixa((.150, .024, .022), (0, -.510, .425)); g.fim(bevel=.004); g = G('#F2B233'); g.membro((.150, -.56, .30), (.150, -.56, .43), .012); g.caixa((.016, .080, .050), (.150, -.585, .425)); g.fim(bevel=.006)
    with no('obra', 'Oficio', piv=(0, -.60, .44)): g = G('cal'); g.caixa((.130, .014, .090), (0, -.60, .47), (-14, 0, 6)); g.fim(bevel=.005)


@bicho(altura=1.45, L=.17, T=.46, C=.245, fundo=.92, braco=(.175, .165), pe_x=.125, tornozelo=.075, nariz_alto=16, jeito=dict(vivo=.7, peso=1., tempo=1.35, passo=.36, poses_passo=10, alto_pe=.08, ginga=4., bracos=.36, peito=8., danca='molinho', abana=6, abana_vezes=1, rabo_mole=.6, pisca_em=(3, 4, 13, 14, 15), solta=(.42, .16, -.84),
       olhada=[(0, 0, 0, 0), (4, 0, 8, 0), (8, 18, 12, 6), (13, 20, 10, 8), (17, -6, -10, 0), (21, -10, -12, -3), (24, 0, 0, 0)]))
def tamandua(b):
    """Jardineiro sonhador: focinho sem fim, colete preto de borda branca e um rabo que e quase um arbusto."""
    pelo, preto, claro, cara = '#6B5850', '#2E2624', '#EADFCB', '#8D7A70'; b.boca = (0, -.60, .075); C, T = b.C, b.T; b.alto_mesa = .16
    colete = lambda k: lambda v: .30 * (v[:, 2] / T - .34) - np.abs(v[:, 0]) * .42 * (1 + 0) + k - np.maximum(0, v[:, 1]) * 1.6 + .10 * np.maximum(0, v[:, 2] / T - .6)
    with no('tronco'): ps = corpo(b, pelo, [(0, -.17), (.62, -.13), (.95, .02), (1.0, .26), (.93, .52), (.80, .78), (.56, 1.0), (0, 1.08)], manchas=[(colete(.045), claro, .009), (colete(.012), preto, .009)])
    membros(b, claro, .074, .070, .078, perna=preto, rp=.090, pe=preto, pe_r=(.088, .125, .058), luva=preto)
    with no('rabo', piv=(0, .16, .02)): loft([(0, .12, .02), (0, .30, .03), (0, .42, .14)], [(.095, .085), (.130, .105), (.160, .108)], pelo, k=2, ponta=(.3, 1))
    with no('rabo2', piv=(0, .42, .14)):      # penacho: miolo escuro e uma tira clara de cada lado
        cam = [(0, .42, .14), (0, .50, .32), (0, .53, .62), (0, .43, .90), (0, .25, 1.04)]; loft(cam, [(.162, .108), (.235, .125), (.250, .125), (.180, .105), (.050, .045)], preto, k=2, n=12)
        for s in (-1, 1): loft([(s * x, y, z) for x, (_, y, z) in zip((.055, .105, .115, .080, .02), cam)], [(.030, .105), (.042, .128), (.040, .130), (.034, .108), (.018, .050)], '#8A7466', k=2, n=6)
    with no('cabeca'):
        g = G(cara); g.bola(.205, (0, .02, .215), (1.04, 1.02, .98))
        for a, c_, r1, r2 in (((0, -.08, .195), (0, -.26, .160), .150, .108), ((0, -.26, .160), (0, -.44, .105), .108, .076), ((0, -.44, .105), (0, -.58, .060), .076, .056)): g.membro(a, c_, r1, r2)
        cab = g.fim(alvo=620, voxel=.021, manchas=[(lambda v: v[:, 1] * 1.0 + (v[:, 2] - .20) * .5 - .015, pelo, .008)]); pele = Pele(cab, 24, (0, 0, .2))
        with redondo(8): g = G(PRETO); g.bola(.050, (0, -.612, .066), (1.05, .72, .85)); g.fim()
    olhos(pele, .118, .058, .044, esc=(.90, 1.15, .5), palpebra=cara, corte=.66, cai=-14); bochechas(pele, .128, -.030, .032, '#D9937C'); sorriso_lado(pele, ((.53, .062), (.42, .092), (.31, .118), (.235, .165)))
    orelhas(b, pelo, ('#C39C8C', lambda g, s: g.bola(.040, (s * .185, .000, .345), (.8, .45, 1), (8, s * 34, 0))), (.155, .04, .30), lambda g, s: g.bola(.064, (s * .185, .030, .345), (.95, .5, 1.05), (0, s * 34, 0)))
    with no('cabeca', 'Boca_sorriso'): g = G(PRETO); q = Pele(cab, -30, (0, -.4, .08)); g.fio([q.raio((x * .3, -.50, .08), (x, -.55, -.55 + abs(x) * .5))[0] for x in (-.9, -.5, 0, .5, .9)], .010); g.fim()
    with no('cabeca', 'Boca_aberta'):
        loft([(0, -.56, .035), (0, -.66, .005), (0, -.74, .015), (0, -.785, .065)], [(.020, .012), (.018, .011), (.018, .011), (.012, .009)], LINGUA, k=2); g = G(BOCA); g.bola(.034, (0, -.575, .030), (1, 1, .7), irr=0); g.fim()
    chapeu_palha(b, (0, .06, .385), .165, 'azul2', flor='#F27FA5')
    lenco(b, ps, '#6DBB4A', .94, .030)
    with no('mao_E', 'Oficio'): regador_verde()
    z = b.alto_mesa
    with no('bancada', 'Oficio', piv=(0, -.64, 0)):
        g = G('telha'); g.torno([(0, 0), (.105, 0), (.140, z - .03), (.162, z - .03), (.162, z + .015), (.130, z + .015), (.125, z - .01), (0, z - .01)], pos=(0, -.64, 0), segs=12); g.fim(bevel=.008); g = G('terra'); g.bola(.125, (0, -.64, z - .015), (1, 1, .28)); g.fim()
    with no('obra', 'Oficio', piv=(0, -.64, z)):
        g = G('verde_folha'); g.membro((0, -.64, z - .02), (.01, -.64, z + .20), .017); [g.bola(.052, (s * .062, -.645, z + .075 + .03 * s), (1.2, .6, .30), (0, s * -28, 0), irr=0) for s in (-1, 1)]; g.fim()
        g = G('#F27FA5'); [g.bola(.044, (.01 + .062 * math.cos(R(a)), -.67, z + .235 + .062 * math.sin(R(a))), (1, .5, 1), irr=0) for a in range(18, 378, 72)]; g.fim(); g = G('amarelo'); g.bola(.036, (.01, -.695, z + .235), (1, .6, 1), irr=0); g.fim()


def chapeu_palha(b, piv, r, fita, flor=None, incl=-12, aba=1.62):
    with no('chapeu', piv=piv), redondo(12):
        M = Matrix.Translation(piv) @ Matrix.Rotation(R(incl), 4, 'X'); p = G('palha'); p.torno([(0, -.012), (r * aba * .97, -.004), (r * aba, .016), (r * 1.02, .024), (r * .96, r * .52), (r * .68, r * .78), (0, r * .84)], M=M, segs=14); p.fim(bevel=.010)
        f = G(fita); f.torno([(r * .98, .020), (r * 1.09, .026), (r * 1.06, r * .32), (r * .94, r * .33)], M=M, segs=14); f.fim(bevel=0)
        if flor:
            Q.minimo = 5; g = G(flor); c = V((r * .62, -r * .80, r * .22)); [g.bola(.034, c + V((.040 * math.cos(R(a)), -.004, .040 * math.sin(R(a)))), (1, .5, 1), M=M, irr=0) for a in range(0, 360, 72)]; g.fim(); g = G('amarelo'); g.bola(.026, c + V((0, -.014, 0)), M=M, irr=0); g.fim()


def lenco(b, ps, c, z, r, listra=None):
    """Lenco no pescoco, colado na pele, com o no e duas pontas na frente."""
    q = Pele(ps); cen = (0, 0, z * b.T); cinta(q, [(180, 0), (0, 0), (-180, 0)], r, c, cen, 5); p, m = q.polar(0, 0, cen)
    with no('tronco'):
        g = G(c); M = base_em(p + m * r * .9, m); g.bola(r * 1.05, (0, 0, 0), (1, .9, .8), M=M, irr=0); g.fim(); g = G(listra or c); [g.bola(r * 1.75, (s * r * .95, -r * 1.9, -r * .1), (.55, 1.05, .32), (0, 0, s * 24), M=M, irr=0) for s in (-1, 1)]; g.fim()


def regador_verde():
    """Pendurado na mao: alca em cima, bico para a frente."""
    a, c = G('#4FA35C'), G('metal2'); a.torno([(0, -.275), (.105, -.275), (.112, -.24), (.096, -.115), (0, -.105)], segs=10, pos=(0, .02, 0)); a.membro((0, -.06, -.235), (0, -.25, -.085), .032, .024); a.fim(bevel=.010)
    c.fio([(0, -.055, -.115), (0, -.045, -.015), (0, .03, .012), (0, .115, -.05), (0, .115, -.16)], .017); d = V((0, -.24, .19)).normalized(); c.cone(.026, .056, .040, (0, 0, 0), segs=9, M=Matrix.Translation((0, -.25, -.085)) @ V((0, 0, 1)).rotation_difference(d).to_matrix().to_4x4()); c.fim(bevel=.006)


@bicho(altura=1.15, L=.14, T=.35, C=.235, fundo=.92, braco=(.150, .145), pe_x=.12, tornozelo=.075, nariz_alto=2, jeito=dict(vivo=1.15, peso=.9, tempo=.9, rabo_sentado=(-26, 0, 0), passo=.32, poses_passo=8, alto_pe=.12, ginga=5., bracos=.55, peito=6., danca='roda', abana=12, abana_vezes=2, rabo_mole=.8, orelha_tique=((2, 0, 30), (14, 1, 30)), pisca_em=(6, 17), solta=(.50, .30, -.62),
       olhada=[(0, 0, 0, 0), (1, 0, 0, 0), (3, 30, -4, 6), (7, 32, -4, 6), (8, -28, 2, -6), (11, -30, 0, -6), (13, 0, -8, 0), (18, 10, -6, 12), (21, 8, -6, 12), (24, 0, 0, 0)]))
def quati(b):
    """Vendedor de feira: focinho empinado, mascara e o rabo de aneis em pe que nem bandeira."""
    pelo, escuro, creme, barriga = '#A9632F', '#4A2F22', '#F3E2C4', '#E8BE8A'; b.boca = (0, -.36, .115); C, T = b.C, b.T; b.alto_mesa = .20
    with no('tronco'): ps = corpo(b, pelo, [(0, -.18), (.62, -.14), (.95, .02), (1.0, .27), (.94, .54), (.80, .80), (.54, 1.0), (0, 1.08)], manchas=avental(b, '#3F9A58', '#F7EFDD', ang=58, topo=33, z1=.74)); p0 = Pele(ps); laco(b, p0, '#3F9A58', .42, .040)
    membros(b, pelo, .070, .062, .074, perna=pelo, rp=.080, luva=escuro, pe=escuro, pe_r=(.080, .120, .055))
    with no('rabo', piv=(0, .19, .02)): loft([(0, .16, .0), (0, .31, .0), (0, .42, .13), (0, .45, .28)], [.062, .076, .084, .086], pelo, k=3, n=8, ponta=(.3, 1), faixas=(escuro, lambda u: u * 3.0 % 1 > .60))
    with no('rabo2', piv=(0, .45, .28)): loft([(0, .45, .28), (0, .47, .50), (0, .47, .72), (0, .42, .92), (0, .31, 1.02)], [.086, .087, .078, .062, .036], pelo, k=2, n=8, faixas=(escuro, lambda u: (u * 4 + .1) % 1 > .5 or u > .95))
    with no('cabeca'):
        g = G(pelo); g.bola(.255, (0, .02, .225), (1.06, .96, .94)); g.membro((0, -.13, .165), (0, -.30, .175), .135, .085); g.membro((0, -.30, .175), (0, -.42, .225), .085, .054)
        masc = lambda v: np.maximum(.108 - np.hypot((np.abs(v[:, 0]) - .118) * .95, (v[:, 2] - .238 + (np.abs(v[:, 0]) - .118) * .55) * 1.12), .085 - np.hypot(v[:, 0] * .95, np.maximum(0, np.abs(v[:, 2] - .205) - .035))) - np.maximum(0, v[:, 1] + .10) * 2.0
        clara = lambda v: .128 - np.hypot(v[:, 0] * .74, (v[:, 2] - .105) * 1.1) - np.maximum(0, v[:, 1] + .16) * 1.5
        cab = g.fim(alvo=640, voxel=.022, manchas=[(masc, escuro, .007), (clara, creme, .007)]); pele = Pele(cab, 16, (0, 0, .22)); foc = Pele(cab, 0, (0, 0, .22))
        with redondo(9): n = G(PRETO); n.bola(.052, (0, -.445, .245), (1.05, .85, .82)); n.fim()
        g = G(creme); [grudar(g, .036, pele.frente(s * .108, .132), (1.25, .62, .35), gira=s * -22) for s in (-1, 1)]; g.fim()
    bochechas(pele, .172, -.040, .030, '#E59A6E'); sorriso_lado(foc, ((.38, .196), (.31, .172), (.24, .150), (.185, .172))); olhos(pele, .118, .038, .054, esc=(.82, 1.15, .55), cor_fecha=creme, fecha=-1); bocas(foc, -.130, .060, .012, .35, None)
    boca_lado(foc, ((.37, .180), (.31, .158), (.24, .138), (.20, .146)), ((0, -.22, .080), (0, -.365, .098), .056, .036), ((.030, -.33, .135), (.090, -.365, .135), (.112, -.372, .085)), creme)
    orelhas(b, pelo, (creme, lambda g, s: g.bola(.046, (s * .205, .020, .430), (.9, .5, 1), (8, s * 26, 0))), (.180, .06, .385), lambda g, s: g.bola(.074, (s * .205, .055, .425), (.95, .5, 1.05), (0, s * 26, 0)))
    with no('chapeu', piv=(0, .07, .40)), redondo(10):
        M = Matrix.Translation((0, .065, .375)) @ Matrix.Rotation(R(10), 4, 'X'); g = G('#F2B233'); g.torno([(.172, -.02), (.176, .02), (.150, .085), (.090, .125), (0, .138)], M=M, segs=14); g.fim(); g = G('#D98E1F'); g.bola(.110, (0, .165, .000), (1.15, 1.0, .16), (-14, 0, 0), M=M, irr=0); g.bola(.022, (0, 0, .140), M=M, irr=0); g.fim()
    with no('mao_E', 'Oficio'), redondo(6):
        g = G('madeira2'); g.membro((0, 0, -.05), (0, 0, .30), .018); g.fim()
        estrela('#FFD23F', (0, -.004, .42), .178, .130, 9, .030); g = G('#D2452F'); g.membro((-.052, -.040, .358), (.052, -.040, .482), .014); [g.bola(.030, (s * .054, -.040, .42 - s * .036), (1, .5, 1), irr=0) for s in (-1, 1)]; g.fim()
    z = b.alto_mesa
    with no('bancada', 'Oficio', piv=(0, -.62, 0)):
        g = G('madeira2'); g.caixa((.42, .27, z - .02), (0, -.62, z / 2 - .01), topo=(1.06, 1.06)); g.fim(bevel=.014); g = G('madeira'); [g.caixa((.46, .022, .034), (0, -.767, h)) for h in (z * .32, z * .80)]; g.fim(bevel=0)
        for c_, pts in (('laranja', ((-.13, -.68), (0, -.69), (-.07, -.56))), ('verde_claro', ((.13, -.67), (.07, -.57))), ('#D2452F', ((.15, -.55), (-.16, -.54)))): g = G(c_); [g.bola(.066, (x, y, z + .018), irr=0) for x, y in pts]; g.fim()
    with no('obra', 'Oficio', piv=(0, -.62, z + .05)): g = G('laranja'); g.bola(.062, (0, -.62, z + .095), irr=0); g.fim(); g = G('verde_folha'); g.bola(.028, (.016, -.62, z + .160), (1.3, .7, .4), (0, -20, 0), irr=0); g.fim()


def estrela(c, pos, r1, r2, n, esp, alfa=None):
    """Etiqueta de oferta: estrela gordinha de frente para -Y."""
    v, t = [], []
    for y, k in ((0, 1), (-esp * .7, 1.0), (-esp, .90)):
        for i in range(2 * n): a = math.pi * i / n; r = (r1 if i % 2 == 0 else r2) * k; v.append((pos[0] + r * math.sin(a), pos[1] + y, pos[2] + r * math.cos(a)))
    m = 2 * n; v += [(pos[0], pos[1], pos[2]), (pos[0], pos[1] - esp, pos[2])]
    for i in range(m):
        j = (i + 1) % m; t += [(3 * m, i, j), (3 * m + 1, 2 * m + j, 2 * m + i)]
        for h in (0, 1): a, d = h * m, (h + 1) * m; t += [(a + i, d + i, d + j), (a + i, d + j, a + j)]
    v = np.array(v); t = np.array(t); a = v[t]; fn = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0])
    if np.einsum('ij,ij->', fn, a.mean(1) - v.mean(0)) < 0: t = t[:, ::-1]
    return guardar(Prim(v, t, cor(c), c, 0, 50, cn=normais(v, t, 50)), alfa)


@bicho(altura=1.30, L=.15, T=.41, C=.25, fundo=.95, braco=(.160, .155), pe_x=.105, quadril_x=.10, abre=12, tornozelo=.07, pe_y=(.09, .05), asa=True, quadril_z=.11, ombro=(.225, -.01, .325), nariz_alto=6,
       jeito=dict(vivo=1.05, peso=.8, tempo=1.05, passo=.26, poses_passo=8, alto_pe=.08, ginga=8., bracos=.26, peito=-6., cabeceio=2., danca='roda', abana=4, rabo_mole=.7, ar=1.3, pisca_em=(5, 15, 16), solta=(.40, .02, -.80),
       olhada=[(0, 0, -6, 0), (3, 0, -10, 0), (6, 28, -14, 8), (12, 30, -16, 10), (14, 10, 4, -6), (17, -26, -10, -10), (21, -28, -12, -12), (24, 0, -6, 0)]))
def arara(b):
    """Costureira: azul de peito amarelo, bico de gancho, rabo de cauda de vestido e a fita metrica no pescoco."""
    azul_, amarelo_, verde, branca = '#2F7FD0', '#FFC83A', '#4FA35C', '#FBF6EC'; b.boca = (0, -.37, .14); C, T = b.C, b.T; b.alto_mesa = .0
    with no('tronco'): ps = corpo(b, azul_, [(0, -.17), (.60, -.13), (.92, .02), (1.0, .28), (.97, .54), (.84, .80), (.60, 1.0), (0, 1.08)], manchas=[(placa(C, -.12 * T, 1.12 * T, 60, 62, .09), amarelo_, .008)]); p0 = Pele(ps)
    with no('rabo', piv=(0, .20, .04)):
        for x, c_, y in ((-.050, '#2768B4', .56), (.050, '#2768B4', .56), (0, azul_, .66)): loft([(x * .6, .16, .06), (x, .36, .05), (x * 1.5, y, .075), (x * 1.7, y + .16, .14)], [(.060, .034), (.062, .028), (.054, .022), (.026, .014)], c_, k=1)
    with no('rabo2', piv=(0, .5, .05)): pass
    asas(b, azul_, '#2456A0', .088); pes_ave(b, '#4A4650', .034)
    with no('cabeca'):
        g = G(azul_); g.bola(.262, (0, .01, .215), (1.02, .98, .98)); g.membro((0, 0, -.06), (0, 0, .1), .165, .19)
        face = lambda v: .176 - np.hypot(np.maximum(0, np.abs(v[:, 0]) - .125) * .95, (v[:, 2] - .215) * 1.0) - np.maximum(0, v[:, 1] + .06) * 1.8; testa = lambda v: .100 - np.hypot(v[:, 0] * .62, (v[:, 2] - .502)) - np.maximum(0, v[:, 1] - .04) * .8
        cab = g.fim(alvo=560, voxel=.025, manchas=[(face, branca, .007), (testa, verde, .007)]); pele = Pele(cab, 14, (0, 0, .21))
        loft([(0, -.19, .235), (0, -.29, .255), (0, -.385, .215), (0, -.425, .120)], [(.084, .078), (.076, .070), (.056, .052), (.018, .018)], '#2B2A33', k=2, n=10, alfa=.72)
        g = G('#D9CDBF')
        for s in (-1, 1): [g.fio([pele.frente(s * x, z)[0] for x, z in q], .0055) for q in (((.135, -.055), (.175, -.075), (.205, -.070)), ((.140, -.090), (.175, -.108), (.200, -.104)))]
        g.fim()
        g = G(azul_); [g.bola(.050, (x, .055, .485 - abs(x) * .5), (.62, .5, 1.5), (-30, x * 260, 0), irr=0) for x in (-.050, 0, .050)]; g.fim()
    olhos(pele, .140, .045, .057, esc=(.88, 1.14, .5), brilho=.40, luz=.50); bochechas(pele, .185, -.045, .032, '#F3B7A0'); bico_baixo(b, [(0, -.20, .135), (0, -.28, .122), (0, -.325, .125)], [(.056, .036), (.046, .032), (.022, .016)], '#2B2A33', 30, (0, -.16, .14), LINGUA)
    # fita metrica: volta no pescoco e duas pontas soltas
    with no('tronco'):
        fita, risco = '#FFF4E2', '#4A4650'; g = G(fita); g.torno([(.150, .955 * T), (.180, .945 * T), (.178, 1.03 * T), (.145, 1.045 * T)], esc=(1, .95, 1)); g.fim(bevel=0)
        for s, h in ((1, .22), (-1, .40)):
            pts = [p0.polar(s * (24 + 8 * i / 3), 0, (0, 0, (.96 - (.96 - h) * i / 3) * T)) for i in range(4)]; loft([q + m * .012 for q, m in pts], [(.036, .010)] * 4, fita, n=6, cima=(0, 1, 0)); g = G(risco)
            for i in range(1, 4): q, m = pts[i]; M = base_em(q + m * .022, m); g.caixa((.034, .009, .010), (-.014, .018, 0), M=M); g.caixa((.022, .009, .010), (-.019, -.020, 0), M=M)
            g.fim(bevel=0)
    with no('antebraco_D'): g = G('#D2452F'); g.bola(.046, (.040, 0, .105), (.75, 1, 1), irr=0); g.fim(); g = G('metal'); [g.membro((.060, y, .105 + z), (.105, y * 1.5, .105 + z * 1.6), .006) for y, z in ((.012, .012), (-.014, .004), (.002, -.016))]; g.fim()
    with no('mao_E', 'Oficio'):
        g = G('metal'); g.membro((0, .05, -.02), (0, -.27, .03), .021, .007); g.fim(); g = G('#E8568A'); g.fio([(0, .05, -.02), (.02, .13, .03), (.05, .20, -.05), (.03, .25, -.17), (.06, .29, -.26)], .013); g.fim()
    with no('bancada', 'Oficio', piv=(0, -.62, 0)):
        g = G('madeira'); g.membro((0, -.62, 0), (0, -.62, .20), .022); [g.membro((0, -.62, .06), (.12 * math.cos(R(a)), -.62 + .12 * math.sin(R(a)), .012), .018) for a in (90, 210, 330)]; g.bola(.030, (0, -.62, .565), irr=0); g.fim()
        g = G('#EADFCB'); g.torno([(0, .165), (.100, .17), (.112, .23), (.078, .33), (.115, .43), (.105, .49), (.045, .53), (0, .55)], pos=(0, -.62, 0), esc=(1, .8, 1), segs=10); g.fim(bevel=0)
    with no('obra', 'Oficio', piv=(0, -.62, .33)): g = G('#8E4FA8'); g.torno([(.070, .345), (.090, .335), (.150, .235), (.195, .135), (.180, .125), (.10, .20)], pos=(0, -.62, 0), segs=12, gomos=0); g.fim(bevel=0); g = G('#FFD23F'); [g.bola(.030, (.168 * math.sin(R(a)), -.62 - .168 * math.cos(R(a)), .165), (1, 1, .8), irr=0) for a in (-70, -35, 0, 35, 70)]; g.fim()


@bicho(altura=1.20, L=.14, T=.38, C=.25, fundo=.95, braco=(.145, .140), pe_x=.105, quadril_x=.10, abre=12, tornozelo=.07, pe_y=(.09, .05), asa=True, quadril_z=.11, ombro=(.222, -.01, .300), nariz_alto=8,
       jeito=dict(vivo=.95, peso=.9, tempo=1.1, passo=.24, poses_passo=8, alto_pe=.09, ginga=7., bracos=.26, peito=4., cabeceio=5., danca='pulinho', abana=4, pisca_em=(4, 13, 14), solta=(.40, .04, -.80),
       olhada=[(0, 0, 0, 0), (3, 0, -4, 0), (6, 22, -8, 16), (12, 24, -8, 18), (15, 24, -4, 18), (17, -14, 2, -12), (22, -16, 0, -14), (24, 0, 0, 0)]))
def tucano(b):
    """Pintor distraido: bico do tamanho do corpo, papo branco, boina caida e tinta no peito."""
    preto, papo, azul_ = '#2B2A36', '#FFF6E2', '#3FA2E0'; b.boca = (0, -.50, .10); C, T = b.C, b.T; b.alto_mesa = .0
    with no('tronco'):
        ps = corpo(b, preto, [(0, -.17), (.62, -.13), (.95, .02), (1.0, .28), (.96, .54), (.82, .80), (.58, 1.0), (0, 1.08)], manchas=[(placa(C, .28 * T, 1.15 * T, 54, 66, .08), '#F2B233', .007), (placa(C, .36 * T, 1.15 * T, 46, 60, .07), papo, .007)]); p0 = Pele(ps)
        for (az, z, r), c_ in zip(((-26, .52, .030), (18, .44, .024), (30, .62, .020)), (azul_, '#E8568A', '#5BAA62')): pinta([p0.polar(az, 0, (0, 0, z * T))], r, c_, 8, .3)
    with no('rabo', piv=(0, .20, .04)):
        g = G('#D2452F'); g.bola(.075, (0, .225, .000), (1.1, .9, .7), irr=0); g.fim(); [loft([(x * .5, .18, .05), (x, .32, .055), (x * 1.6, .47, .09)], [(.060, .032), (.064, .028), (.040, .018)], c_) for x, c_ in ((-.05, '#201F29'), (.05, '#201F29'), (0, preto))]
    asas(b, preto, '#201F29', .085); pes_ave(b, '#6FA8C8', .032)
    with no('cabeca'):
        g = G(preto); g.bola(.250, (0, .02, .205), (1.02, .98, .98)); g.membro((0, 0, -.06), (0, 0, .1), .16, .19)
        face = lambda v: .148 - np.hypot(v[:, 0] * .72, (v[:, 2] - .115) * .95) - np.maximum(0, v[:, 1] + .08) * 1.4; cab = g.fim(alvo=480, voxel=.025, manchas=[(face, papo, .007)]); pele = Pele(cab, 16, (0, 0, .21))
        loft([(0, -.17, .200), (0, -.30, .232), (0, -.45, .222), (0, -.57, .165), (0, -.620, .090)], [(.100, .098), (.094, .096), (.080, .084), (.056, .056), (.022, .022)], '#F58A1F', k=2, n=12, alfa=.70, manchas=[(lambda v: -.012 + np.abs(v[:, 1] + .02) - .505 + (.17 - v[:, 2]) * .25, '#26252F', .004), (lambda v: .030 - np.abs(v[:, 0]) + (v[:, 2] - .27) * .5 - .004 * 0, '#FFC83A', .004)])
    olhos(pele, .128, .062, .049, esc=(.88, 1.1, .5), aro=(azul_, 1.42), cor_fecha=azul_)
    bico_baixo(b, [(0, -.18, .108), (0, -.32, .118), (0, -.44, .112), (0, -.53, .088)], [(.074, .036), (.066, .034), (.050, .028), (.024, .016)], '#E06A12', 22, (0, -.16, .11), LINGUA)
    with no('chapeu', piv=(0, .05, .40)), redondo(12):
        M = Matrix.Translation((.030, .055, .405)) @ Matrix.Rotation(R(-6), 4, 'X') @ Matrix.Rotation(R(14), 4, 'Y'); g = G('#A24FB0'); g.torno([(.120, -.020), (.150, .000), (.215, .030), (.200, .070), (.110, .098), (0, .104)], M=M, segs=14); g.membro((0, 0, .095), (.010, 0, .140), .014); g.fim(bevel=0); g = G('#7F3A8C'); g.torno([(.118, -.045), (.140, -.035), (.140, .004), (.118, .010)], M=M, segs=14); g.fim(bevel=0)
    with no('mao_E', 'Oficio'):
        g = G('madeira2'); g.membro((0, .0, -.11), (0, 0, .13), .013, .018); g.fim(); g = G('metal'); g.membro((0, 0, .125), (0, 0, .160), .024); g.fim(); g = G(azul_); g.bola(.034, (0, 0, .200), (.85, .85, 1.35), irr=0); g.fim()
    with no('mao_D', 'Oficio'):
        g = G('madeira2'); g.bola(.130, (0, -.03, .02), (1.15, .85, .16), irr=0); g.fim(); [pinta([(V((x, y, .038)), V((0, 0, 1)))], .030, c_, 7, .5) for x, y, c_ in ((-.09, -.02, azul_), (-.045, -.085, '#FFD23F'), (.030, -.095, '#E8568A'), (.090, -.045, '#5BAA62'))]
    with no('bancada', 'Oficio', piv=(0, -.64, 0)):       # o quadro fica deitado num cavalete baixo: da para ver a pintura de cima
        g = G('madeira'); [g.membro((s * .15, -.64 + y, -.01), (s * .13, -.64 + y * .3, .27), .018) for s in (-1, 1) for y in (-.09, .09)]; g.fim(); g = G('madeira2'); g.caixa((.44, .34, .030), (0, -.64, .285), (6, 0, 0)); g.fim(bevel=.010); g = G('#FFFBF0'); g.caixa((.38, .28, .020), (0, -.64, .302), (6, 0, 0)); g.fim(bevel=.006)
    with no('obra', 'Oficio', piv=(0, -.64, .312)):
        M = Matrix.Translation((0, -.64, .312)) @ Matrix.Rotation(R(6), 4, 'X'); g = G('#5BAA62'); g.bola(.075, (-.035, -.080, 0), (1.6, .55, .18), M=M, irr=0); g.fim(); g = G('#F58A1F'); g.bola(.050, (.085, .055, 0), (1, 1, .28), M=M, irr=0); g.fim(); g = G(azul_); g.bola(.045, (-.080, .060, 0), (1.5, .7, .24), M=M, irr=0); g.fim()


# ------------------------------------------------------------------ sapo, preguica, onca, jabuti, lobo
@bicho(altura=1.00, L=.10, T=.27, C=.290, fundo=.92, braco=(.145, .145), pe_x=.185, quadril_x=.17, abre=30, tornozelo=.06, pe_y=(.14, .06), nariz_alto=15, ombro=(.225, -.03, .20),
       jeito=dict(vivo=1.3, peso=1.5, tempo=1., passo=.62, anda='pulo', danca='pulinho', ar=2.0, folegos=3, pisca_em=(7, 15, 16), solta=(.50, .26, -.60), assento=.07,
       olhada=[(0, 0, 0, 0), (3, 0, -6, 0), (5, 22, -6, 8), (9, 24, -4, 8), (12, 0, 4, 0), (15, -22, -6, -8), (20, -24, -4, -8), (24, 0, 0, 0)]))
def sapo(b):
    """Musico de festa: mais largo que alto, olho em cima da cabeca, boca de orelha a orelha, gravata e viola."""
    verde, escuro, barriga = '#6BAF45', '#4C8A35', '#F0E6A8'; b.boca = (0, -.30, .10); C, T = b.C, b.T
    with no('tronco'):
        ps = corpo(b, verde, [(0, -.24), (.66, -.20), (.98, .02), (1.0, .30), (.92, .62), (.76, .92), (.50, 1.1), (0, 1.16)], manchas=[(placa(C, -.14 * T, 1.2 * T, 58, 60, .08), barriga, .007)]); p0 = Pele(ps)
        pinta([p0.polar(az, el, (0, 0, .5 * T)) + (k,) for az, el, k in ((110, 8, 1.), (150, 24, 1.3), (188, 2, 1.1), (222, 28, .9), (250, 6, 1.2), (170, -20, .8))], .036, escuro, 7, .3)
    membros(b, verde, .066, .060, .064, perna=verde, rp=.100, pe=verde, pe_r=(.090, .150, .042), dedos=3, dedo_cor=verde, dedo_pe=3)
    with no('cabeca'):
        g = G(verde); g.bola(.335, (0, -.01, .165), (1.10, .92, .66)); g.bola(.22, (0, -.14, .115), (1.35, 1., .62))
        for s in (-1, 1): g.bola(.118, (s * .185, -.085, .375), (1, 1, 1.02))
        papo = lambda v: (.078 - v[:, 2]) - np.maximum(0, v[:, 1] + .04) * 1.2; cab = g.fim(alvo=760, voxel=.025, manchas=[(papo, barriga, .005)]); pele = Pele(cab, 12, (0, 0, .2)); pinta([pele.polar(az, el, (0, 0, .2)) + (k,) for az, el, k in ((180, 40, 1.2), (140, 20, 1.), (215, 14, .9), (0, 62, .8))], .036, escuro, 7, .3)
        g = G(PRETO); [grudar(g, .011, pele.frente(s * .036, .035), (.7, 1.1, .5)) for s in (-1, 1)]; g.fim()
    olho = Pele(cab, 22, (0, 0, .375)); olhos(olho, .190, .0, .066, esc=(1.0, 1.06, .42), aro=None, iris=('#FFF4DC', 1.32), fecha=.8); bochechas(pele, .262, -.075, .040, '#E8A05C')
    q = Pele(cab, 0, (0, 0, .15))
    with no('cabeca', 'Boca_sorriso'): g = G('#2E5A22'); g.fio([p_ + m_ * .006 for p_, m_ in (q.frente(x, z) for x, z in ((-.290, .030), (-.225, -.008), (-.12, -.034), (0, -.042), (.12, -.034), (.225, -.008), (.290, .030)))], .014); g.fim()
    with no('cabeca', 'Boca_aberta'):
        pm = q.frente(0, -.032); g = G(BOCA); grudar(g, .150, pm, (1.35, .46, .30)); g.fim(); g = G(LINGUA); M = base_em(*pm); g.bola(.085, M @ V((0, -.030, .024)), (1.25, .50, .5), irr=0); g.fim()
    with no('tronco'):       # gravata
        p, m = p0.polar(0, 0, (0, 0, .80 * T)); M = base_em(p + m * .012, m); g = G('#D2452F'); [g.bola(.075, (s * .072, 0, .0), (1., .72, .40), (0, 0, s * 10), M=M, irr=0) for s in (-1, 1)]; g.fim(); g = G('#F2B233'); g.bola(.032, (0, 0, .018), M=M, irr=0); g.fim()
    # viola atravessada na barriga: presa no tronco, para as duas maos sempre acharem o braco e as cordas
    with no('tronco', 'Oficio'):
        M = Matrix.Translation((-.035, -C * .92 - .075, .30 * T)) @ Matrix.Rotation(R(-24), 4, 'Y'); g = G('#D9853B'); g.bola(.115, (-.075, 0, 0), (1.05, .42, 1.12), M=M, quad=.92, irr=0); g.bola(.090, (.060, 0, 0), (1.05, .46, 1.05), M=M, quad=.92, irr=0); g.fim()
        g = G('#6B3F26'); g.membro((.12, -.030, 0), (.36, -.030, 0), .022, M=M); g.caixa((.085, .030, .062), (.395, -.026, 0), M=M); g.bola(.036, (0, -.045, 0), (1, .25, 1), M=M, irr=0); g.caixa((.020, .020, .080), (-.115, -.050, 0), M=M); g.fim(bevel=.006); g = G('#FFF4E2'); [g.membro((-.115, -.062, h), (.37, -.052, h * .6), .0045, M=M) for h in (-.016, .016)]; g.fim()
    with no('bancada', 'Oficio', piv=(0, -.60, 0)):      # chapeu no chao, para quem quiser deixar uma moeda
        g = G('palha'); g.torno([(0, .012), (.105, .012), (.125, .085), (.200, .105), (.205, .090), (.140, .070), (.118, -.005), (0, -.01)], pos=(0, -.60, 0), segs=12); g.fim(bevel=0); g = G('ouro'); [g.cone(.034, .034, .014, (x, -.60 + y, .030 + z), (a, 12, 0), segs=8) for x, y, z, a in ((-.03, .02, .0, 6), (.035, -.02, .012, -10))]; g.fim(bevel=.004)
    with no('obra', 'Oficio', piv=(.30, -.30, .85)): g = G('#4A8CC9'); g.bola(.036, (.28, -.30, .82), (1.2, .7, .9), irr=0); g.membro((.312, -.30, .83), (.312, -.30, .97), .010); g.membro((.312, -.30, .97), (.360, -.30, .935), .013); g.fim()


@bicho(altura=1.20, L=.13, T=.39, C=.265, fundo=.92, braco=(.225, .215), pe_x=.14, abre=18, tornozelo=.075, nariz_alto=6, jeito=dict(vivo=.45, peso=.9, tempo=2., passo=.30, poses_passo=16, alto_pe=.07, ginga=7., bracos=.26, peito=7., ar=1.5, danca='molinho', tempo_susto=1.5, pisca_em=(3, 4, 5, 6, 12, 13, 14, 15, 16), solta=(.34, .20, -.86),
       olhada=[(0, 0, 4, 0), (4, 6, 10, 6), (9, 16, 14, 14), (12, 18, 16, 16), (13, 8, -2, 4), (18, -10, 6, -10), (24, 0, 4, 0)]))
def preguica(b):
    """Dona da rede: braco que quase chega no chao, cara de lua com lagrima escura, sorriso de quem acabou de acordar."""
    pelo, escuro, cara, claro = '#A58E6C', '#5E4632', '#F0DFBF', '#C2AC86'; b.boca = (0, -.30, .12); C, T = b.C, b.T; b.alto_mesa = .0
    with no('tronco'): ps = corpo(b, pelo, [(0, -.18), (.64, -.14), (.96, .02), (1.0, .27), (.95, .52), (.83, .78), (.58, 1.0), (0, 1.08)], manchas=[(placa(C, -.08 * T, .72 * T, 46, 40, .09), claro, .008)])
    membros(b, pelo, .078, .072, .074, perna=pelo, rp=.092, pe=pelo, pe_r=(.090, .120, .058), dedos=3, dedo_cor='#F3E8D2', dedo_pe=3, garra=1.7)
    with no('cabeca'):
        g = G(pelo); g.bola(.300, (0, .02, .235), (1.08, .95, .94)); g.bola(.15, (0, -.17, .165), (1.1, .9, .8)); rosto_ = lambda v: .222 - np.hypot(v[:, 0] * .86, (v[:, 2] - .210) * 1.05) - np.maximum(0, v[:, 1] + .10) * 1.2 + .018 * np.cos(np.arctan2(v[:, 2] - .21, v[:, 0]) * 9)
        gota = lambda v: .070 - np.hypot((np.abs(v[:, 0]) - .135 - (.235 - v[:, 2]) * .42) * 1.25, (v[:, 2] - .215) * .74) - np.maximum(0, v[:, 1] + .06) * 1.2
        cab = g.fim(alvo=620, voxel=.025, manchas=[(rosto_, cara, .010), (gota, escuro, .006)]); pele = Pele(cab, 14, (0, 0, .23)); foc = Pele(cab, 4, (0, 0, .23))
        with redondo(9): n = G(PRETO); grudar(n, .046, pele.frente(0, -.022), (1.25, .85, .6)); n.fim()
        g = G(pelo); [g.bola(.075, (x, -.175 - z * .1, .490 - abs(x) * .5), (.55, .75, 1.15), (38, x * 260, 0), irr=0) for x, z in ((-.075, 0), (0, .2), (.075, 0))]; g.fim()
        flor(pele, .175, .205, .036, '#F27FA5')
    olhos(pele, .122, .030, .051, esc=(.95, 1.04, .5), palpebra=escuro, corte=.36, cai=-22); bocas(foc, -.104, .100, .013, .50, (1.0, .8)); bochechas(pele, .205, -.060, .030, '#E0A585')
    lenco(b, ps, '#E8568A', .95, .034, '#F2B233')
    with no('mao_E', 'Oficio'):      # lancadeira com o fio de palha
        g = G('madeira2'); g.bola(.115, (0, -.03, .03), (1.15, .30, .34), irr=0); g.fim(); g = G('#E8C766'); g.bola(.060, (0, -.045, .04), (1.0, .50, .42), irr=0); g.fim()
    with no('bancada', 'Oficio', piv=(0, -.62, 0)):
        g = G('madeira'); [g.membro((s * .235, -.62, -.01), (s * .235, -.62, .60), .024) for s in (-1, 1)]; [g.membro((-.27, -.62, z), (.27, -.62, z), .020) for z in (.10, .56)]; [g.membro((s * .235, -.52, .012), (s * .235, -.72, .012), .022) for s in (-1, 1)]; g.fim()
        g = G('#FFF4E2'); [g.membro((x, -.62, .10), (x, -.62, .56), .0055) for x in np.linspace(-.17, .17, 7)]; g.fim()
    with no('obra', 'Oficio', piv=(0, -.62, .115)):
        for i, c_ in enumerate(('#E8C766', '#E8568A', '#E8C766', '#4FA3C9', '#E8C766')): g = G(c_); g.caixa((.40, .034, .066), (0, -.62, .150 + i * .066)); g.fim(bevel=.012)


def flor(pele, x, z, r, c, osso='cabeca'):
    p, m = pele.frente(x, z); M = base_em(p + m * r * .3, m)
    with no(osso): g = G(c); [g.bola(r, (r * 1.15 * math.cos(R(a)), r * 1.15 * math.sin(R(a)), 0), (1, 1, .45), M=M, irr=0) for a in range(18, 378, 72)]; g.fim(); g = G('amarelo'); g.bola(r * .72, (0, 0, r * .3), (1, 1, .7), M=M, irr=0); g.fim()


@bicho(altura=1.40, L=.16, T=.39, C=.255, fundo=.92, braco=(.160, .155), pe_x=.13, tornozelo=.075, nariz_alto=13, jeito=dict(vivo=1.15, peso=.9, tempo=1., passo=.40, poses_passo=8, alto_pe=.10, ginga=5., bracos=.5, peito=3., danca='bate', abana=16, abana_vezes=1, rabo_mole=.9, orelha_tique=((4, 0, 26), (15, 1, 26)), pisca_em=(11, 23), solta=(.50, .10, -.76),
       olhada=[(0, 0, 0, 0), (2, 30, -2, 0), (9, 32, -2, 0), (10, 32, 2, 0), (12, -30, -2, 0), (20, -32, -2, 0), (22, 0, -4, 0), (24, 0, 0, 0)]))
def onca(b):
    """Vigia: peito para a frente, orelha redonda, pintas, apito no pescoco e a luneta que nao larga."""
    pelo, preto, creme = '#E5A53C', '#4A2F20', '#FFF1D6'; b.boca = (0, -.335, .12); C, T = b.C, b.T; b.alto_mesa = .16
    with no('tronco'):
        ps = corpo(b, pelo, [(0, -.17), (.60, -.13), (.92, .02), (.97, .26), (.96, .54), (.90, .80), (.60, 1.0), (0, 1.08)], manchas=[(placa(C, -.10 * T, 1.1 * T, 40, 46, .09), creme, .007)]); p0 = Pele(ps); lug = []
        for h, azs in ((.18, (70, 108, 146, 184, 222, 260, 296)), (.46, (62, 98, 130, 164, 200, 236, 268, 304)), (.72, (74, 112, 150, 190, 228, 262, 296))): lug += [p0.polar(a, 0, (0, 0, h * T)) + (1. if i % 2 else 1.25,) for i, a in enumerate(azs)]
        pinta(lug, .029, preto, 6, .28)
    membros(b, pelo, .074, .068, .080, perna=pelo, rp=.086, pe_r=(.090, .130, .058), luva=pelo, dedo_cor=creme, dedo_pe=3)
    with no('rabo', piv=(0, .20, .03)): loft([(0, .17, .02), (0, .33, .00), (0, .47, .09), (0, .53, .24)], [.044, .046, .046, .046], pelo, k=2, n=7, ponta=(.3, 1), faixas=(preto, lambda u: .45 < u < .6))
    with no('rabo2', piv=(0, .53, .24)): loft([(0, .53, .24), (0, .53, .40), (0, .47, .55), (0, .50, .68)], [.046, .047, .050, .046], pelo, k=2, n=7, faixas=(preto, lambda u: .18 < u < .34 or .5 < u < .67 or u > .8))
    with no('cabeca'):
        g = G(pelo); g.bola(.290, (0, .01, .235), (1.10, .94, .92)); g.bola(.110, (.062, -.225, .150), (1.05, .95, .85)); g.bola(.110, (-.062, -.225, .150), (1.05, .95, .85)); g.bola(.10, (0, -.19, .215), (.9, 1.1, .9)); foc_ = lambda v: .152 - np.hypot(v[:, 0] * .82, (v[:, 2] - .115) * 1.15) - np.maximum(0, v[:, 1] + .14) * 1.4
        cab = g.fim(alvo=620, voxel=.024, manchas=[(foc_, creme, .007)]); pele = Pele(cab, 14, (0, 0, .23)); foc = Pele(cab, 0, (0, 0, .23)); cen = (0, 0, .23)
        with redondo(9): n = G('#C9705F', POLIDA); grudar(n, .046, pele.frente(0, .010), (1.25, .80, .65)); n.fim()
        g = G(creme); [grudar(g, .036, pele.frente(s * .112, .142), (1.2, .66, .35), gira=s * -20) for s in (-1, 1)]; g.fim()
        pinta([pele.polar(a, e, cen) + (k,) for a, e, k in ((0, 56, 1.1), (-34, 52, .9), (34, 52, .9), (-12, 72, 1.), (14, 84, 1.), (72, 4, 1.), (-72, 4, 1.), (84, 24, 1.1), (-84, 24, 1.1), (110, 0, 1.2), (-110, 0, 1.2), (140, 22, 1.2), (-140, 22, 1.2), (180, 8, 1.3), (165, 44, 1.2), (-150, 50, 1.2), (150, -10, 1.), (-150, -10, 1.))], .029, preto, 6, .28)
    olhos(pele, .128, .058, .054, esc=(.90, 1.1, .5), iris=('#F6E27A', 1.20)); bocas(foc, -.112, .092, .013, .52, (1., .85)); bochechas(pele, .190, -.045, .034, '#EE9A5E')
    orelhas(b, preto, (creme, lambda g, s: g.bola(.058, (s * .205, .012, .465), (.95, .5, 1), (10, s * 26, 0))), (.180, .05, .41), lambda g, s: g.bola(.090, (s * .205, .055, .460), (1, .5, 1.02), (0, s * 26, 0)))
    lenco(b, ps, 'azul', .94, .032)
    with no('tronco'):
        p, m = p0.polar(0, 0, (0, 0, .50 * T)); M = base_em(p + m * .022, m); g = G('#D2452F'); [g.fio([V(q_) + V(m_) * .013 for q_, m_ in (p0.polar(s * 24, 0, (0, 0, .90 * T)), p0.polar(s * 13, 0, (0, 0, .70 * T)), (p, m))], .010) for s in (-1, 1)]; g.fim(); g = G('ouro'); g.bola(.034, (-.008, 0, 0), (1, 1, .8), M=M, irr=0); g.caixa((.060, .030, .030), (.036, .016, 0), M=M); g.fim(bevel=.006)
    with no('mao_E', 'Oficio'):      # luneta: Y para a frente, o olho atras
        z = .100; g = G('#2F6F9A'); g.cone(.046, .050, .20, (0, .10, z), (90, 0, 0), segs=9); g.cone(.056, .062, .17, (0, -.10, z), (90, 0, 0), segs=9); g.fim(bevel=0)
        g = G('ouro'); g.cone(.056, .056, .040, (0, .125, z), (90, 0, 0), segs=9); g.cone(.068, .068, .036, (0, -.080, z), (90, 0, 0), segs=9); g.cone(.078, .078, .050, (0, -.262, z), (90, 0, 0), segs=9); g.fim(bevel=.006); g = G('#A9D8EE', POLIDA); g.bola(.062, (0, -.306, z), (1, .34, 1), irr=0); g.fim()
    z = b.alto_mesa
    with no('bancada', 'Oficio', piv=(.0, -.46, 0)):
        with redondo(8): g = G('pedra'); g.bola(.165, (.15, -.37, .045), (1.15, .92, .72), (0, 0, 20), quad=.85, irr=.05); g.bola(.075, (-.05, -.43, .02), (1.1, .9, .7), irr=.05); g.fim(); g = G('copa'); [g.membro((x, -.36, 0), (x + d, -.40, .12), .014, .006) for x, d in ((-.08, -.03), (-.055, .02), (.34, .03), (.31, -.01))]; g.fim()
    with no('obra', 'Oficio', piv=(0, -.4, .3)): g = G('pedra'); g.bola(.03, (.15, -.44, .02), irr=0); g.fim()


@bicho(altura=1.05, L=.11, T=.33, C=.235, fundo=.88, braco=(.130, .125), pe_x=.15, quadril_x=.13, abre=16, tornozelo=.07, nariz_alto=9, ombro=(.200, -.07, .235), jeito=dict(vivo=.5, peso=1.1, tempo=1.5, passo=.22, poses_passo=12, alto_pe=.06, ginga=8., bracos=.26, peito=3., cabeceio=6., ar=.8, danca='molinho', pisca_em=(4, 5, 13, 14, 15), solta=(.52, .30, -.66),
       olhada=[(0, 0, 2, 0), (4, 8, 8, 4), (9, 14, 10, 8), (12, 0, -6, 0), (16, -14, -4, -6), (21, -14, 4, -6), (24, 0, 2, 0)]))
def jabuti(b):
    """Contador de casos: casco de almofadinhas maior que ele, oculos na ponta do nariz, barbicha e livro."""
    pele_, casco, placa_, creme, coral = '#8E8250', '#5A452C', '#D9A441', '#EBD79A', '#DB6A3A'; b.boca = (0, -.245, .235); C, T = b.C, b.T; b.alto_mesa = .0
    with no('tronco'):
        ps = corpo(b, creme, [(0, -.20), (.64, -.16), (.94, .02), (1.0, .28), (.96, .56), (.82, .84), (.52, 1.04), (0, 1.1)]); p0 = Pele(ps)
        g = G('#CBB06A'); [g.fio([p0.polar(a, 0, (0, 0, h * T))[0] for a in (-52, -26, 0, 26, 52)], .009) for h in (.26, .54, .80)]; g.fim()
        cc = (0, .10, .46 * T); g = G(casco); g.bola(.365, cc, (1.02, .74, .98), quad=.95); cas = g.fim(); d = Pele(cas, 0, cc)
        with redondo(10): g = G(creme); g.fio([V(cc) + V((math.sin(R(a)) * .375, -.055, math.cos(R(a)) * .360)) for a in range(0, 361, 30)], .034); g.fim()
        with redondo(6): g = G(placa_); [grudar(g, r, d.raio(cc, (math.sin(R(az)) * math.cos(R(el)), math.cos(R(az)) * math.cos(R(el)), math.sin(R(el)))), (1, 1, .32), gira=30) for az, el, r in ((0, 2, .105), (0, 44, .092), (0, -38, .085), (52, 24, .092), (-52, 24, .092), (50, -20, .085), (-50, -20, .085), (40, 62, .070), (-40, 62, .070))]; g.fim()
    for p in PECAS: p.v[:, 2] = np.maximum(p.v[:, 2], .035 - b.L)      # casco de fundo chato: nao entra no chao quando ele abaixa
    membros(b, pele_, .070, .066, .072, perna=pele_, rp=.090, pe=pele_, pe_r=(.092, .112, .062), dedo_cor=creme, dedo_pe=3)
    for l in 'ED':
        with no('antebraco_' + l): pinta([(V((.064 * math.cos(R(a)), .064 * math.sin(R(a)), z)), V((math.cos(R(a)), math.sin(R(a)), 0))) for a, z in ((-90, .06), (0, .09), (180, .09))], .024, coral, 6, .4)
    with no('rabo', piv=(0, .28, -.04)): loft([(0, .24, -.02), (0, .38, -.05)], [.040, .014], pele_, n=6)
    with no('cabeca'):
        g = G(pele_); g.membro((0, .02, -.10), (0, -.02, .16), .118, .125); g.bola(.215, (0, -.045, .300), (1.04, 1.06, .92)); g.bola(.12, (0, -.18, .245), (1.15, .85, .75)); cab = g.fim(alvo=560, voxel=.022, manchas=[(lambda v: .150 - np.hypot(v[:, 0] * .75, (v[:, 2] - .165) * 1.0) - np.maximum(0, v[:, 1] + .12) * 1.4, creme, .005)]); pele = Pele(cab, 16, (0, 0, .30)); foc = Pele(cab, 0, (0, 0, .30)); cen = (0, -.04, .30)
        pinta([pele.polar(a, e, cen) + (k,) for a, e, k in ((0, 48, 1.4), (-34, 44, 1.), (34, 44, 1.), (0, 76, 1.1), (78, 12, 1.1), (-78, 12, 1.1), (90, -14, .9), (-90, -14, .9))], .034, coral, 6, .3)
        g = G('#FFFBF0')       # sobrancelha e barbicha
        for s in (-1, 1): g.fio([p + m * .014 for p, m in (pele.frente(s * x, z) for x, z in ((.044, .138), (.100, .130), (.156, .080)))], .025, .014)
        p, m = foc.frente(0, -.135); [g.bola(.040, p + V((x, .012, -.045 - z)), (.75, .7, 1.35), (18, x * 260, 0), irr=0) for x, z in ((-.036, 0), (.036, 0), (0, .016))]; g.fim()
        nz = G('#6B6238', .72); [grudar(nz, .011, foc.frente(s * .028, -.028), (1, .9, .5)) for s in (-1, 1)]; nz.fim()
        # oculos
        g = G('ouro')
        for s in (-1, 1): p, m = pele.frente(s * .092, .018); M = base_em(p + m * .040, m); g.fio([M @ V((.062 * math.cos(R(a)), .062 * math.sin(R(a)), 0)) for a in range(0, 361, 45)], .0085)
        a, c_ = (pele.frente(s * .030, .014) for s in (-1, 1)); g.membro(a[0] + a[1] * .030, c_[0] + c_[1] * .030, .008); g.fim()
    olhos(pele, .092, .018, .043, esc=(.85, 1.1, .5)); bocas(foc, -.078, .078, .012, .45, (1.05, .8)); bochechas(pele, .135, -.050, .028, '#D99A6A')
    with no('mao_E', 'Oficio'):      # livro aberto: a lombada na mao, as paginas para ele
        for s in (-1, 1): g = G('#A6402F'); g.caixa((.150, .020, .200), (s * .076, -.014, .085), (0, 0, s * -16)); g.fim(bevel=.006); g = G('#FFFBF0'); g.caixa((.132, .030, .178), (s * .074, .010, .085), (0, 0, s * -16)); g.fim(bevel=.010)
        g = G('#F2B233'); g.bola(.034, (-.076, -.026, .10), (1, .25, 1), irr=0); g.fim()
    with no('bancada', 'Oficio', piv=(0, -.52, 0)):
        for i, (c_, a, x) in enumerate((('#4A8CC9', 8, 0), ('#5BAA62', -10, .012), ('#8E4FA8', 16, -.008))): g = G(c_); g.caixa((.230 - i * .014, .170, .052), (.27 + x, -.46, .026 + i * .053), (0, 0, a)); g.fim(bevel=.008); g = G('#FFFBF0'); g.caixa((.215 - i * .014, .176, .032), (.275 + x, -.462, .026 + i * .053), (0, 0, a)); g.fim(bevel=0)
    with no('obra', 'Oficio', piv=(.27, -.46, .18)): g = G('#FFF4E2'); g.torno([(.030, .16), (.045, .165), (.050, .235), (.040, .23), (0, .20)], pos=(.27, -.46, 0), segs=9); g.membro((.315, -.46, .185), (.335, -.46, .205), .009); g.fim(bevel=0)


@bicho(altura=1.55, L=.33, T=.37, C=.215, fundo=.92, braco=(.180, .175), pe_x=.100, quadril_x=.095, quadril_z=.03, tornozelo=.08, nariz_alto=4, jeito=dict(vivo=.95, peso=.7, tempo=1.2, passo=.62, poses_passo=10, alto_pe=.16, ginga=2.5, bracos=.42, peito=4., danca='forro', abana=6, abana_vezes=1, orelha_tique=((5, 0, 24), (13, 1, 26), (14, 1, 10)), pisca_em=(4, 17), solta=(.38, .10, -.86), assento=.11, perna_sentado=.12, orelha_mole=1.3,
       olhada=[(0, 0, 0, 0), (4, 0, -10, 0), (8, 26, -14, 0), (15, 30, -14, 0), (18, 0, 4, 0), (24, 0, 0, 0)]))
def lobo(b):
    """Andarilho: pernas compridas de meia preta, orelhao, crina escura e a trouxa nas costas."""
    pelo, preto, creme = '#D0692E', '#33262A', '#FFF1DC'; b.boca = (0, -.40, .10); C, T = b.C, b.T; b.alto_mesa = .0
    crina = lambda v: -.030 + (v[:, 1] - .02) * 1.0 - np.abs(v[:, 0]) * .95 - np.maximum(0, .45 * T - v[:, 2]) * .9
    with no('tronco'): ps = corpo(b, pelo, [(0, -.16), (.58, -.12), (.90, .03), (.96, .28), (.95, .54), (.88, .80), (.60, 1.0), (0, 1.08)], manchas=[(placa(C, .30 * T, 1.12 * T, 34, 56, .07), creme, .008)]); p0 = Pele(ps)
    membros(b, preto, .064, .058, .068, manga=pelo, perna=preto, rp=.070, pe=preto, pe_r=(.074, .120, .055))
    for l in 'ED':
        with no('perna_' + l): g = G(pelo); g.membro((0, 0, -.01), (0, 0, .055), .090, .078); g.fim()
    with no('rabo', piv=(0, .16, .05)): loft([(0, .13, .05), (0, .26, .02), (0, .36, -.03)], [.055, .075, .088], pelo, k=2, n=8, ponta=(.3, 1))
    with no('rabo2', piv=(0, .36, -.03)): loft([(0, .36, -.03), (0, .46, -.08), (0, .56, -.09), (0, .66, -.04)], [.088, .098, .080, .034], pelo, k=2, n=8, faixas=(creme, lambda u: u > .48))
    with no('cabeca'):
        g = G(pelo); g.bola(.225, (0, .02, .215), (1.06, .98, .96)); g.membro((0, -.12, .165), (0, -.30, .125), .125, .078); g.membro((0, -.30, .125), (0, -.385, .115), .078, .060)
        nuca = lambda v: (v[:, 1] - .075) * 1.0 - np.abs(v[:, 0]) * .75 + (v[:, 2] - .25) * .15; quei = lambda v: (.135 - v[:, 2]) * .9 - np.maximum(0, v[:, 1] + .04) * 1.2 + .035 * np.maximum(0, np.abs(v[:, 0]) - .05) * 8; pto = lambda v: -v[:, 1] - .300 - np.maximum(0, .10 - v[:, 2]) * 1.5
        cab = g.fim(alvo=560, voxel=.021, manchas=[(quei, creme, .006), (nuca, preto, .010), (pto, '#5A3426', .005)]); pele = Pele(cab, 18, (0, 0, .21)); foc = Pele(cab, 0, (0, 0, .21))
        with redondo(9): n = G(PRETO); n.bola(.044, (0, -.445, .140), (1.1, .85, .85)); n.fim()
    olhos(pele, .108, .038, .051, esc=(.88, 1.12, .5), iris=('#F2C14E', 1.17)); bochechas(pele, .150, -.045, .034, '#F0A06C'); sorriso_lado(foc, ((.35, .118), (.28, .118), (.21, .118), (.155, .152))); bocas(Pele(cab, -18, (0, -.1, .2)), -.115, .050, .011, .35, None)
    boca_lado(foc, ((.34, .102), (.28, .100), (.21, .098), (.17, .112)), ((0, -.20, .045), (0, -.340, .040), .056, .036), ((-.030, -.31, .085), (-.090, -.345, .085), (-.112, -.352, .035)), creme)
    orelhas(b, pelo, (creme, lambda g, s: g.bola(.130, (s * .170, -.005, .470), (.48, .20, .98), (4, s * 20, s * 10))), (.125, .03, .33), lambda g, s: g.bola(.165, (s * .170, .035, .470), (.60, .30, 1.06), (4, s * 20, s * 10)))
    lenco(b, ps, '#3F9AA8', .94, .032)
    with no('tronco'):       # trouxa enrolada nas costas, com a alca atravessada
        g = G('#E3C48F'); g.bola(.155, (0, C * .92 + .055, .52 * T), (1.02, .72, .92), irr=0); g.fim(); g = G('#3F6FA8'); g.membro((-.185, C * .92 + .035, .98 * T), (.185, C * .92 + .035, .98 * T), .062); g.fim(); g = G('#8A5A3A'); [g.torno([(.058, -.012), (.070, -.012), (.070, .012), (.058, .012)], M=Matrix.Translation((s * .11, C * .92 + .035, .98 * T)) @ Matrix.Rotation(R(90), 4, 'Y')) for s in (-1, 1)]; g.fim(bevel=0)
    for s in (-1, 1): cinta(p0, [(s * 150, 40), (s * 80, 58), (s * 46, 20), (s * 70, -30), (s * 130, -34)], .016, '#8A5A3A', (0, 0, .60 * T), 2)
    with no('mao_E', 'Oficio'):      # cajado torto com uma fita
        g = G('madeira2'); g.fio([(0, 0, -.52), (.008, 0, -.20), (-.006, 0, .16), (.012, 0, .42), (.055, 0, .52), (.100, 0, .50), (.105, 0, .44)], .023); g.fim(); g = G('#D2452F'); g.bola(.036, (0, 0, .30), (1, 1, .7), irr=0); g.bola(.044, (.045, -.012, .235), (.45, .30, 1.3), (0, -18, 0), irr=0); g.fim()
    with no('mao_D', 'Oficio'):      # mapa aberto
        g = G('#EBD3A0'); g.caixa((.250, .016, .190), (0, -.025, .055)); [g.membro((-.120, -.025, h), (.120, -.025, h), .021) for h in (-.045, .155)]; g.fim(bevel=.005); g = G('#5BAA62'); g.bola(.038, (-.055, -.036, .085), (1.2, .22, .8), irr=0); g.fim(); g = G('#D2452F'); g.bola(.016, (.070, -.036, .040), (1, .4, 1), irr=0); g.fio([(-.03, -.036, .055), (.015, -.036, .020), (.055, -.036, .035)], .006); g.fim()
    with no('bancada', 'Oficio', piv=(0, -.50, 0)):      # pedrinhas marcando o caminho
        g = G('pedra'); [g.bola(r, (x, y, r * .5), (1.15, 1, .75), irr=.05) for x, y, r in ((-.24, -.46, .095), (.04, -.60, .062))]; g.bola(.066, (-.24, -.46, .108), (1.1, 1, .75), irr=.05); g.bola(.044, (-.232, -.46, .176), (1.1, 1, .75), irr=.05); g.fim()
    with no('obra', 'Oficio', piv=(0, -.50, 0)): g = G('verde_folha'); g.membro((.05, -.66, 0), (.055, -.66, .07), .010); g.bola(.034, (.082, -.66, .080), (1.1, .6, .35), (0, -24, 0), irr=0); g.fim()


# ------------------------------------------------------------------ 0.4: joao, galinha, vaca, ovelha
# A roupa das tres familias e modelada em 'tinge': sai branca e o jogo multiplica pela cor de cada parente (UV2.x = 1).
def anel(M, linhas, c, n=12, onda=0., gomos=1, raio_y=1., fecha=True):
    """Argola de secao qualquer, com o numero de lados na mao. linhas = (raio, z) da secao; `onda` franze os pontos de fora para dentro da lista."""
    M = np.array(M); q = len(linhas); v = []
    for i in range(n):
        a = i * 2 * math.pi / n
        for k, (r, z) in enumerate(linhas): rr = r + onda * math.sin(gomos * a) * (k in (1, 2)); v.append((math.sin(a) * rr, -math.cos(a) * rr * raio_y, z))
    t_ = [x for i in range(n) for k in range(q if fecha else q - 1) for x in ((i * q + k, (i + 1) % n * q + k, (i + 1) % n * q + (k + 1) % q), (i * q + k, (i + 1) % n * q + (k + 1) % q, i * q + (k + 1) % q))]
    return malha(np.array(v) @ M[:3, :3].T + M[:3, 3], t_, c)


def babado(b, z, r, c, gomos=8, cai=.030, larg=.055):
    """Barra franzida em volta da saia."""
    with no('tronco'): anel(np.eye(4), [(r * .95, z + cai), (r + larg * .55, z), (r + larg, z - cai), (r * .92, z - cai * .5)], c, gomos * 3, larg * .22, gomos, b.fundo)


@contextlib.contextmanager
def denso(k):
    """Mais triangulos so aqui: a borda do avental segue os lados do tronco."""
    v = Q.dens; Q.dens = v * k; yield; Q.dens = v


def saia(b, perfil, manchas):
    with denso(1.45): return corpo(b, 'tinge', perfil, manchas=manchas)


def cilios(pele, x, z, dx, hs, r=.0100, c=PRETO):
    """Dois tracinhos no canto de fora de cada olho aberto."""
    with no('cabeca', 'Olhos_abertos'): [loft([p + m * .010 for p, m in (pele.frente(s * (x + dx), z + h), pele.frente(s * (x + dx + .034), z + h * 1.2 + .004))], [r, r * .55], c, n=4) for s in (-1, 1) for h in hs]


@bicho(altura=1.05, L=.17, T=.36, C=.235, fundo=.98, braco=(.140, .135), pe_x=.100, quadril_x=.095, abre=12, tornozelo=.07, pe_y=(.09, .05), asa=True, quadril_z=.11, ombro=(.215, -.02, .285), nariz_alto=8, ferr=(20, 0, 0),
       jeito=dict(vivo=1.1, peso=.9, tempo=.9, passo=.24, poses_passo=6, alto_pe=.10, ginga=5., bracos=.34, peito=-5., cabeceio=5., danca='bate', abana=7, abana_vezes=3, rabo_mole=1.1, ar=1.25, pisca_em=(7, 17), solta=(.44, .06, -.76),
       olhada=[(0, 0, -4, 0), (2, 0, -8, 0), (4, 26, -8, 12), (9, 28, -8, 14), (10, 24, -2, -8), (13, 24, -2, -10), (15, -22, -10, -10), (19, -24, -10, -12), (21, 0, 10, 0), (22, 0, -6, 0), (24, 0, -4, 0)]))
def joao(b):
    """Construtor: passarinho ruivo de peito estufado, jardineira azul e o capacete que e um forno de barro, com a porta de lado."""
    ruivo, asa_, creme, bico_, azul_ = '#B25A2B', '#8C4120', '#FBE9CC', '#574239', '#4A8CC9'; b.boca = (0, -.36, .150); C, T = b.C, b.T; b.alto_mesa = .24
    with no('tronco'):
        cos = lambda z1, k=0.: lambda v: (z1 * T - v[:, 2]) + .13 * T * np.exp(-((np.degrees(np.arctan2(v[:, 0], -v[:, 1])) / 60) ** 4)) * 1.6 + k
        ps = corpo(b, ruivo, [(0, -.18), (.62, -.14), (.96, .02), (1.04, .28), (1.02, .54), (.90, .80), (.64, 1.0), (0, 1.08)], manchas=[(placa(C, .1 * T, 1.15 * T, 62, 70, .08), creme, .006), (cos(.42), azul_, .009)]); p0 = Pele(ps)
        for s in (-1, 1): cinta(p0, [(s * 34, 6), (s * 38, 38), (s * 80, 62), (s * 150, 40), (s * 160, 6)], .017, azul_, (0, 0, .50 * T), 2)
        g = G('ouro'); [grudar(g, .020, p0.polar(s * 34, 0, (0, 0, .56 * T)), (1, 1, .5)) for s in (-1, 1)]; g.fim()
        g = G('#2F6596'); g.caixa((.150, .100, .024), (0, 0, .010), M=base_em(*p0.polar(0, 0, (0, 0, .36 * T)))); g.fim(bevel=.012)
        M = base_em(*p0.polar(-6, 0, (0, 0, .50 * T))); g = G('#F2C14B'); [g.caixa((.026, .120, .016), (x, .010, .020), (0, 0, a), M=M) for x, a in ((-.030, 8), (.004, -10))]; g.fim(bevel=.004)      # o metro dobravel no bolso
    with no('rabo', piv=(0, .19, .08)):
        for x, y, c_ in ((-.045, .40, asa_), (.045, .40, asa_), (0, .45, '#C4642F')): loft([(x * .5, .16, .09), (x, .30, .125), (x * 1.5, y, .20)], [(.056, .032), (.056, .026), (.034, .016)], c_)
    asas(b, ruivo, asa_, .084); pes_ave(b, '#C98F6E', .029, .090, (azul_, .080))
    with no('cabeca'):
        g = G(ruivo); g.bola(.232, (0, -.005, .200), (1.03, 1.0, .96)); g.membro((0, 0, -.06), (0, 0, .1), .150, .175)
        rosto_ = lambda v: .150 - np.hypot(v[:, 0] * .82, (v[:, 2] - .085) * 1.0) - np.maximum(0, v[:, 1] + .07) * 1.5
        cab = g.fim(alvo=400, voxel=.025, manchas=[(rosto_, creme, .006)]); pele = Pele(cab, 16, (0, 0, .20)); cen = (0, 0, .20)
        loft([(0, -.19, .190), (0, -.285, .190), (0, -.362, .168), (0, -.392, .146)], [(.050, .036), (.036, .027), (.019, .016), (.009, .008)], bico_, n=8, alfa=.72)
        for s in (-1, 1): loft([p + m * .006 for p, m in (pele.frente(s * x, z) for x, z in ((.050, .096), (.108, .122), (.165, .096), (.205, .040)))], [.015, .023, .021, .010], creme, n=6)      # a sobrancelha clara de todo joao-de-barro
    olhos(pele, .112, .030, .047, esc=(.88, 1.14, .5)); bochechas(pele, .152, -.052, .030, '#EE9A72')
    bico_baixo(b, [(0, -.19, .150), (0, -.27, .142), (0, -.335, .126)], [(.034, .018), (.026, .014), (.010, .008)], '#8A6A58', 28, (0, -.16, .15), LINGUA)
    with no('chapeu', piv=(0, .02, .375)):
        M = Matrix.Translation((0, .040, .372)) @ Matrix.Rotation(R(-15), 4, 'X'); Mi = np.linalg.inv(np.array(M)); barro, barro2 = '#E0A25E', '#C98744'
        with redondo(14):
            g = G(barro); g.torno([(.205, -.030), (.226, -.004), (.220, .060), (.182, .130), (.110, .178), (0, .194)], M=M); ps = g.fim(bevel=0)
            g = G(barro2); g.torno([(.200, -.036), (.258, -.032), (.258, -.010), (.214, .010)], M=M, esc=(1, 1.04, 1)); g.fim(bevel=0)
        # a boca do forno, em arco e um pouco de lado, com o labio de barro
        P_ = base_em(*Pele(ps, 0, M @ V((0, 0, .02))).polar(16, 19)); arco = [(-.056, -.050), (-.060, -.004), (-.036, .040), (.004, .054), (.042, .036), (.060, -.008), (.052, -.050)]
        with redondo(10): g = G('#5E3319'); g.bola(.056, (0, -.004, -.004), (1., 1., .30), M=P_, irr=0); g.fim()
        loft([P_ @ V((x, y, .004 - 1.6 * y * y)) for x, y in arco], [.018] * 7, barro2, n=6)
        cp = np.array(M); no_ = lambda az, h, r: (cp @ np.array([math.sin(R(az)) * r, -math.cos(R(az)) * r, h, 1]))[:3]
        loft([no_(66, .012, .250), no_(112, .056, .246)], [.016, .016], '#F2C14B', n=6); loft([no_(112, .056, .246), no_(120, .064, .246)], [.017, .016], '#E8857F', n=6)      # lapis na orelha
    with no('mao_E', 'Oficio'):      # martelo de madeira: bate o tijolo no lugar (e a arvore seca)
        loft([(0, 0, -.06), (0, 0, .20)], [.019, .019], 'madeira', n=6); g = G('madeira2'); g.cone(.054, .054, .13, (0, .066, .215), (90, 0, 0), segs=9); g.fim(bevel=0); g = G('metal2'); [g.cone(.062, .062, .036, (0, y, .215), (90, 0, 0), segs=9) for y in (-.062, .098)]; g.fim(bevel=.006)
    with no('mao_D', 'Oficio'):      # colher de pedreiro com um punhado de barro
        g = G('madeira2'); g.membro((0, .055, .0), (0, -.035, .0), .021); g.fim(); g = G('metal2'); g.membro((0, -.035, 0), (0, -.075, .028), .009); g.caixa((.110, .150, .014), (0, -.150, .024), topo=(1, 1)); g.fim(bevel=.006); g = G('#B9763C'); g.bola(.050, (0, -.150, .040), (1., 1.25, .6), irr=.04); g.fim()
    z = b.alto_mesa
    with no('bancada', 'Oficio', piv=(0, -.58, 0)):      # o murinho que ele nunca termina
        tj, tj2, ba = G('#D9824A'), G('#C56D38'), G('#E6C39A')
        for i, x in enumerate((-.16, 0, .16)): (tj if i % 2 else tj2).caixa((.146, .115, .070), (x, -.58, .037))
        for i, x in enumerate((-.08, .08)): (tj2 if i % 2 else tj).caixa((.146, .115, .070), (x, -.58, .117))
        ba.caixa((.46, .095, .150), (0, -.58, .078)); tj.fim(bevel=.012); tj2.fim(bevel=.012); ba.fim(bevel=.006); g = G('#B9763C'); g.bola(.085, (-.27, -.42, .015), (1.2, 1., .62), irr=.05); g.fim()
    with no('obra', 'Oficio', piv=(0, -.58, .153)): g = G('#E08D52'); g.caixa((.146, .115, .070), (0, -.58, .190)); g.fim(bevel=.012)


@bicho(altura=1.10, L=.17, T=.38, C=.265, fundo=1.0, braco=(.130, .125), pe_x=.115, quadril_x=.110, abre=12, tornozelo=.07, pe_y=(.09, .05), asa=True, quadril_z=.11, ombro=(.232, -.02, .285), nariz_alto=6, roupa='#2E9E94',
       jeito=dict(perna_sentado=.14, vivo=1.1, peso=1.2, tempo=.95, passo=.22, poses_passo=6, alto_pe=.08, ginga=9., bracos=.24, peito=2., cabeceio=8., danca='roda', abana=7, rabo_mole=1.1, folegos=2, pisca_em=(3, 12, 20), solta=(.42, .04, -.78),
       olhada=[(0, 0, 0, 0), (2, 24, 2, 4), (3, 24, 10, 4), (4, 24, 0, 4), (6, 8, 2, 0), (7, 8, 10, 0), (8, 8, 0, 0), (10, -10, 2, -3), (11, -10, 10, -3), (12, -10, 0, -3), (14, -26, 2, -5), (15, -26, 10, -5), (16, -26, 0, -5), (19, 0, -10, 0), (22, 0, -6, 8), (24, 0, 0, 0)]))
def galinha(b):
    """Granjeira maezona: branca, crista vermelha alta, rabo de leque e um vestido rodado com avental. Nada da Pintadinha: nem bola, nem pinta, nem bolsa."""
    pena, ponta, crista, bico_ = '#FFF3DD', '#F1CF94', '#D9372C', '#F2A33A'; b.boca = (0, -.335, .165); C, T = b.C, b.T; b.alto_mesa = .20
    with no('tronco'):
        ps = saia(b, [(0, -.22), (.90, -.20), (1.20, -.13), (1.14, .02), (1.0, .24), (.88, .48), (.77, .74), (.60, .98), (0, 1.08)], [(placa(C, -.02 * T, .72 * T, 54, 32, .07), 'cal', .012), (lambda v: v[:, 2] - .86 * T + .03 * np.cos(np.arctan2(v[:, 0], -v[:, 1]) * 9), pena, .014)]); p0 = Pele(ps); laco(b, p0, 'cal', .46, .052, 36)
        g = G('tinge2'); g.caixa((.170, .090, .022), (0, 0, .010), M=base_em(*p0.polar(0, 0, (0, 0, .26 * T)))); g.fim(bevel=.012)
        M = base_em(*p0.polar(0, 0, (0, 0, .26 * T))); g = G('#F6D9B4'); g.bola(.040, (-.030, .050, .016), (.86, 1.1, .7), M=M, irr=0); g.fim(); g = G('#FFFBF0'); g.bola(.038, (.035, .046, .016), (.86, 1.1, .7), M=M, irr=0); g.fim()
    babado(b, -.13 * T, C * 1.16, 'cal', 8, .024, .032)
    with no('rabo', piv=(0, .20, .15)):
        for x, y, z, c_ in ((-.165, .345, .35, ponta), (.165, .345, .35, ponta), (-.088, .40, .46, pena), (.088, .40, .46, pena), (0, .42, .52, ponta)): loft([(x * .35, .20, .14), (x * .8, .33, (z + .14) * .5 + .01), (x, y, z)], [(.062, .046), (.082, .040), (.058, .030)], c_, n=7)
    asas(b, pena, ponta, .092, manga='tinge')
    pes_ave(b, '#EDA13B', .031, .094, ('cal', .100))
    with no('cabeca'):
        g = G(pena); g.bola(.208, (0, -.020, .185), (1.0, 1.0, .98)); g.membro((0, -.01, -.06), (0, -.02, .10), .150, .158); cab = g.fim(alvo=300, voxel=.026); pele = Pele(cab, 16, (0, 0, .19))
        loft([(0, -.19, .190), (0, -.275, .184), (0, -.340, .150)], [(.060, .044), (.043, .034), (.014, .012)], bico_, k=2, alfa=.75)
        g = G(crista)      # serra de cinco pontas, do bico ate a nuca
        g.membro((0, -.115, .345), (0, .115, .345), .040); [g.bola(.058 * k, (0, y, z), (.60, .82, 1.35), (a, 0, 0), irr=0) for y, z, k, a in ((-.135, .375, .80, 24), (-.065, .420, 1.05, 12), (.015, .435, 1.15, 0), (.090, .410, 1.0, -16), (.150, .350, .75, -38))]
        for s in (-1, 1): g.bola(.046, (s * .040, -.218, .070), (.72, .62, 1.35), (0, s * -8, 0), irr=0)
        g.fim()
    olhos(pele, .112, .040, .050, esc=(.88, 1.14, .5)); bochechas(pele, .148, -.050, .034, '#F3A08C')
    cilios(pele, .112, .040, .034, (-.006, .022))
    bico_baixo(b, [(0, -.19, .152), (0, -.26, .142), (0, -.305, .134)], [(.044, .022), (.032, .017), (.012, .010)], '#DB8428', 30, (0, -.16, .15), LINGUA)
    with no('mao_E', 'Oficio'):      # cesta de ovos
        g = G('palha'); g.torno([(0, -.270), (.095, -.270), (.142, -.195), (.150, -.155), (0, -.155)], segs=10, esc=(1.1, .9, 1)); g.fim(bevel=0); g = G('madeira2'); g.torno([(.128, -.172), (.162, -.172), (.162, -.142), (.128, -.142)], segs=10, esc=(1.1, .9, 1)); g.fim(bevel=0); loft([(math.cos(R(a)) * .155, 0, -.155 + math.sin(R(a)) * .155) for a in range(0, 181, 36)], [.014] * 6, 'madeira2', n=5, cima=(0, 1, 0))
        for c_, q in (('#FFFBF0', ((-.055, -.030, .0), (.055, .025, .0))), ('#F0C79A', ((.040, -.045, .004), (-.040, .042, .004), (0, 0, .030)))): g = G(c_); [g.bola(.046, (x, y, -.140 + h), (.86, .86, 1.12), irr=0) for x, y, h in q]; g.fim()
    z = b.alto_mesa
    with no('bancada', 'Oficio', piv=(0, -.60, 0)):      # caixote de ninho
        g = G('madeira2'); g.caixa((.42, .30, .055), (0, -.60, .030)); g.caixa((.42, .30, .030), (0, -.60, .105)); [g.caixa((.035, .035, .150), (x, -.60 + y, .078)) for x in (-.195, .195) for y in (-.135, .135)]; g.fim(bevel=.0)
        g = G('palha'); g.torno([(.06, .10), (.150, .125), (.185, .165), (.150, .180), (.085, .140), (0, .128)], pos=(0, -.60, 0), esc=(1.05, .76, 1), segs=10); g.fim(bevel=0); g = G('#FFFBF0'); g.bola(.050, (-.058, -.585, .165), (.86, .86, 1.0), irr=0); g.fim(); g = G('#F0C79A'); g.bola(.050, (.012, -.640, .165), (.86, .86, 1.0), irr=0); g.fim()
    with no('obra', 'Oficio', piv=(.045, -.575, .165)): g = G('#FFFBF0'); g.bola(.052, (.045, -.575, .170), (.86, .86, 1.15), irr=0); g.fim()


@bicho(altura=1.45, L=.18, T=.45, C=.265, fundo=.92, braco=(.170, .165), pe_x=.125, tornozelo=.080, nariz_alto=11, roupa='#6C7FD8',
       jeito=dict(perna_sentado=.19, vivo=.7, peso=1.2, tempo=1.25, passo=.34, poses_passo=8, alto_pe=.08, ginga=7., bracos=.30, peito=2., danca='forro', abana=16, abana_vezes=1, rabo_mole=1.2, orelha_mole=1.3, orelha_tique=((7, 0, 42), (18, 1, 42)), pisca_em=(4, 5, 13, 14), solta=(.50, .22, -.78), ar=1.1,
       olhada=[(0, 0, 2, 0), (5, 0, 5, 0), (9, 16, 2, 5), (14, 18, 3, 6), (18, -14, 0, -4), (22, -14, 2, -4), (24, 0, 2, 0)]))
def vaca(b):
    """Leiteira mansa: lenco na cabeca com o chifre e o topete de fora, vestido de manga bufante e avental. A cara e de vaca; o resto e de gente."""
    pelo, choc, rosa, casco = '#FFF4E4', '#6E4735', '#F4B3A6', '#5A4138'; b.boca = (0, -.42, .13); C, T = b.C, b.T; b.alto_mesa = .24
    with no('tronco'):
        ps = saia(b, [(0, -.24), (.92, -.22), (1.22, -.16), (1.18, -.04), (1.04, .18), (.92, .42), (.82, .70), (.64, .96), (0, 1.07)], [(placa(C, -.06 * T, .74 * T, 52, 34, .08), 'cal', .012)]); p0 = Pele(ps); laco(b, p0, 'cal', .44, .058, 38); [cinta(p0, [(s * 30, 0), (s * 34, 26)], .016, 'cal', (0, 0, T * .70), 1) for s in (-1, 1)]
        g = G('tinge2'); g.caixa((.170, .085, .022), (0, 0, .010), M=base_em(*p0.polar(0, 0, (0, 0, .20 * T)))); g.fim(bevel=.012)
    babado(b, -.17 * T, C * 1.18, 'tinge2', 7, .026, .034)
    membros(b, pelo, .078, .068, .080, perna=pelo, rp=.088, casco=casco, pe=casco, pe_r=(.090, .130, .066))
    for s, l in ((1, 'E'), (-1, 'D')):
        with no('braco_' + l): g = G('tinge'); g.bola(.118, (0, 0, .055), (1, 1, .95), irr=0); g.fim(); g = G('tinge2'); g.torno([(.080, .122), (.106, .128), (.102, .162), (.078, .165)], segs=9); g.fim(bevel=0)
    with no('antebraco_E'): pinta([(V((.066, .0, .055)), V((1, 0, 0))), (V((.02, -.068, .095)), V((.2, -1, 0)))], .040, choc, 7, .3)
    with no('rabo', piv=(0, .24, .04)): loft([(0, .20, .05), (0, .34, .065), (0, .41, .02), (0, .44, -.03)], [.030, .026, .025, .024], pelo, n=6)
    with no('rabo2', piv=(0, .44, -.03)): loft([(0, .44, -.03), (0, .47, -.08)], [.024, .023], pelo, n=6); loft([(0, .47, -.07), (0, .485, -.13), (0, .47, -.20)], [.034, .056, .020], choc, k=2, n=7)
    with no('cabeca'):
        g = G(pelo); g.bola(.262, (0, .02, .250), (1.02, .94, .98)); g.bola(.200, (0, -.205, .150), (1.16, .92, .80), quad=.90)
        foc_ = lambda v: .205 - np.hypot(v[:, 0] * .80, (v[:, 2] - .130) * 1.18) - np.maximum(0, v[:, 1] + .20) * 2.2; olho_ = bolha(((.165, -.17, .325), .135), ((.225, -.03, .36), .11))
        lenco_ = lambda v: (v[:, 2] - .372) * .9 + (v[:, 1] - .005) * .92
        cab = g.fim(alvo=400, voxel=.026, manchas=[(olho_, choc, .006), (foc_, rosa, .008), (lenco_, 'tinge', .012)]); pele = Pele(cab, 20, (0, 0, .25)); foc = Pele(cab, 6, (0, 0, .16)); cen = (0, .0, .25)
        g = G('#C9756B'); [grudar(g, .026, foc.frente(s * .078, .070), (1.15, .80, .4), gira=s * 24) for s in (-1, 1)]; g.fim()
        g = G(choc); [g.bola(.058 * k, (x, y, z), (.72, .85, 1.1), (34, x * 330, 0), irr=0) for x, y, z, k in ((-.060, -.185, .455, .9), (.060, -.185, .455, .9), (0, -.205, .470, 1.05))]; g.fim()      # topete
        for s in (-1, 1): loft([(s * .145, .010, .440), (s * .192, .004, .500), (s * .212, -.004, .555), (s * .206, -.015, .610)], [.044, .037, .028, .014], '#EBCF9C', n=7, faixas=('#B98A5E', lambda u: u > .7))
        q, m = pele.polar(180, -6, cen); M = base_em(q, m); g = G('tinge2'); g.bola(.044, (0, 0, .020), M=M, irr=0); [g.bola(.070, (s * .052, -.075, .018), (.52, 1.15, .32), (0, 0, s * 24), M=M, irr=0) for s in (-1, 1)]; g.fim()      # no do lenco na nuca
    olhos(pele, .128, .055, .058, esc=(.84, 1.14, .5), palpebra='#D99A8E', corte=.60, cai=-20, n=10); bocas(foc, -.072, .092, .013, .42, (1., .8)); bochechas(pele, .205, -.050, .036, '#F08F86')
    cilios(pele, .128, .055, .044, (-.004, .026))
    orelhas(b, choc, (rosa, lambda g, s: g.bola(.070, (s * .335, -.024, .305), (1.10, .34, .50), (0, s * 22, 0), irr=0)), (.225, .02, .335), lambda g, s: g.bola(.100, (s * .325, .010, .310), (1.20, .42, .64), (0, s * 22, 0), irr=0))
    with no('mao_E', 'Oficio'):      # latao de leite, pendurado pela alca
        a = G('metal2'); a.torno([(0, -.370), (.100, -.370), (.106, -.215), (.062, -.150), (.062, -.115), (0, -.110)], segs=10); a.fim(bevel=0); a = G('metal'); a.torno([(0, -.128), (.082, -.125), (.078, -.098), (0, -.078)], segs=10); a.torno([(.098, -.302), (.114, -.300), (.114, -.274), (.098, -.272)], segs=10); a.fim(bevel=0); loft([(math.cos(R(q)) * .085, 0, -.120 + math.sin(R(q)) * .125) for q in range(0, 181, 36)], [.013] * 6, 'metal', n=5, cima=(0, 1, 0))
    with no('bancada', 'Oficio', piv=(-.07, -.53, 0)):      # batedeira de manteiga
        P_ = (-.07, -.53, 0); g = G('madeira2'); g.torno([(0, 0), (.128, 0), (.106, .310), (.122, .325), (.112, .350), (.030, .362), (0, .362)], pos=P_, segs=11); g.fim(bevel=0); anel(Matrix.Translation(P_), [(.113, .150), (.127, .154), (.124, .184), (.110, .188)], 'metal', 11, fecha=False)
        g = G('#FFFDF6'); g.bola(.034, (-.015, -.480, .358), (1, 1, .55), irr=0); g.fim()      # respingo de leite na tampa
    with no('obra', 'Oficio', piv=(-.07, -.53, .36)): loft([(-.07, -.53, .24), (-.07, -.53, .66)], [.019, .019], 'madeira', n=6); g = G('madeira2'); g.bola(.040, (-.07, -.53, .675), (1, 1, .8), irr=0); g.fim()


@bicho(altura=1.20, L=.15, T=.38, C=.255, fundo=.95, braco=(.145, .140), pe_x=.120, tornozelo=.070, nariz_alto=9, roupa='#B8537F',
       jeito=dict(perna_sentado=.13, vivo=.7, peso=.9, tempo=1.1, passo=.24, poses_passo=8, alto_pe=.07, ginga=5., bracos=.18, peito=5., danca='molinho', orelha_mole=1.5, orelha_tique=((8, 0, -26), (19, 1, -26)), pisca_em=(5, 12, 13), solta=(.34, .34, -.60), ar=.8,
       olhada=[(0, 0, 6, 0), (4, 0, 10, 0), (7, 16, 2, 6), (10, 18, 0, 6), (11, 4, 12, 0), (15, 0, 12, 0), (18, -14, 0, -6), (20, -16, 0, -6), (21, 0, 10, 0), (24, 0, 6, 0)]))
def ovelha(b):
    """Fiandeira friorenta: nuvem de la na cabeca com duas agulhas espetadas, sueter comprido de punho largo e um cachecol que da volta e meia."""
    la, la2, cara, mel = '#FBF3E4', '#EFE2CC', '#6B5560', '#F0B440'; b.boca = (0, -.345, .12); C, T = b.C, b.T; b.alto_mesa = .10
    faixa = lambda z0, z1: lambda v: (z1 - z0) / 2 * T - np.abs(v[:, 2] - (z0 + z1) / 2 * T)
    with no('tronco'):
        ps = corpo(b, 'tinge', [(0, -.16), (.78, -.14), (1.04, -.04), (1.08, .12), (1.03, .36), (.94, .60), (.78, .84), (.54, 1.02), (0, 1.09)], manchas=[(faixa(-.08, .06), 'tinge2', .012), (faixa(.30, .37), 'cal', .008), (faixa(.44, .51), 'cal', .008)]); p0 = Pele(ps)
        g = G(la2); [g.bola(.090, (math.sin(R(a)) * C * .80, -math.cos(R(a)) * C * .76, -.13 * T), (1, 1, .72), irr=0) for a in range(0, 360, 40)]; g.fim()      # a la dela escapa por baixo do sueter
    membros(b, cara, .074, .066, .064, manga='tinge', perna=cara, rp=.074, pe='#4E3E48', pe_r=(.078, .112, .056))
    for l in 'ED':
        with no('antebraco_' + l): g = G('tinge'); g.membro((0, 0, 0), (0, 0, .085), .078, .080); g.fim(); g = G('tinge2'); g.torno([(.060, .070), (.094, .074), (.096, .125), (.062, .130)], segs=10); g.fim(bevel=.006)
    with no('rabo', piv=(0, .24, .02)): g = G(la); g.bola(.075, (0, .285, .03), (1, .9, 1)); g.fim()
    with no('cabeca'):
        g = G(cara); g.bola(.215, (0, .0, .205), (1.0, .96, 1.0)); g.bola(.130, (0, -.170, .140), (1.02, 1.0, .84)); cab = g.fim(alvo=430, voxel=.023); pele = Pele(cab, 16, (0, 0, .21)); foc = Pele(cab, 0, (0, 0, .19)); cen = (0, 0, .21)
        g = G(la)
        for a, h, r in [(x, .195, .108) for x in (105, 150, 210, 255)]: g.bola(r, (math.sin(R(a)) * .165, -math.cos(R(a)) * .150 + .03, h))
        g.bola(.205, (0, .045, .315), (1.05, 1, .85)); g.fim(alvo=330, voxel=.026)
        with redondo(8):      # cachos soltos: e o vao entre eles que diz que e la
            for a, h, r in ((-74, .300, .078), (-38, .345, .086), (0, .365, .090), (38, .345, .086), (74, .300, .078)): g = G(la); g.bola(r, (math.sin(R(a)) * .185, -math.cos(R(a)) * .165 + .03, h), irr=0); g.fim()
            for x, y, z, r in ((0, .075, .480, .118), (.085, .020, .505, .066), (-.080, .110, .520, .068), (-.055, -.010, .470, .070)): g = G(la if r > .1 else la2); g.bola(r, (x, y, z), irr=0); g.fim()
        n = G('#3E2F38', POLIDA); grudar(n, .030, foc.frente(0, .012), (1.3, .75, .5)); n.fim()
    olhos(pele, .102, .010, .050, esc=(.90, 1.10, .5), iris=('#FFF4DC', 1.30), cai=-8, cor_fecha='#F5E3D0'); bochechas(pele, .140, -.066, .034, '#D97F86')
    with no('cabeca', 'Boca_sorriso'): g = G('#F5E3D0'); g.fio([foc.frente(.052 * a, -.066 + .022 * (a * a - .4))[0] for a in (-1, -.5, 0, .5, 1)], .0095); g.fim()
    with no('cabeca', 'Boca_aberta'): g = G('#3A1F26'); pm = foc.frente(0, -.066); grudar(g, .040, pm, (1., .8, .3)); g.fim(); g = G(LINGUA); M = base_em(*pm); g.bola(.024, M @ V((0, -.012, .008)), (1.1, .7, .5), irr=0); g.fim()
    orelhas(b, cara, ('#E3A2A0', lambda g, s: g.bola(.056, (s * .285, -.034, .190), (1.15, .36, .52), (0, s * 40, 0), irr=0)), (.185, .0, .250), lambda g, s: g.bola(.080, (s * .278, -.005, .196), (1.25, .44, .66), (0, s * 40, 0), irr=0))
    with no('chapeu', piv=(0, .085, .40)):      # as agulhas moram no coque
        for s, c_ in ((1, '#4FA3C9'), (-1, '#E8564A')): g = G('madeira2'); g.membro((s * -.135, .070, .395), (s * .165, .100, .585), .0105); g.fim(); g = G(c_); g.bola(.027, (s * .172, .101, .590), irr=0); g.fim()
    cachecol(b, p0, mel, '#FFF6E6')
    with no('mao_E', 'Oficio'):      # fuso com a linha enrolada
        g = G('madeira2'); g.membro((0, 0, -.150), (0, 0, .150), .012, .008); g.cone(.052, .052, .020, (0, 0, -.115), segs=10); g.fim(bevel=.004); g = G('tinge'); g.bola(.046, (0, 0, -.035), (1, 1, 1.45), irr=0); g.fim()
    with no('mao_D', 'Oficio'): novelo('tinge', 'tinge2', (0, -.045, .015), .088)
    with no('bancada', 'Oficio', piv=(0, -.60, 0)):      # pe da dobadoura
        g = G('madeira'); [g.membro((math.cos(R(a)) * .17, -.60 + math.sin(R(a)) * .17, .0), (0, -.60, .070), .021) for a in (30, 150, 270)]; g.membro((0, -.60, .06), (0, -.60, .22), .024); g.fim(); g = G('#E8564A'); g.bola(.034, (0, -.60, .350), irr=0); g.fim()
    with no('obra', 'Oficio', piv=(0, -.60, .23)):      # a meada gira em cima dele
        g = G('madeira2'); [g.cone(.015, .015, .42, (math.cos(R(a)) * -.21, -.60 + math.sin(R(a)) * -.21, .235), (0, 90, a), segs=5) for a in (0, 90)]; [g.cone(.016, .013, .115, (math.cos(R(a)) * .200, -.60 + math.sin(R(a)) * .200, .222), segs=5) for a in (0, 90, 180, 270)]; g.cone(.020, .016, .110, (0, -.60, .230), segs=6); g.fim(bevel=0)
        anel(Matrix.Translation((0, -.60, .275)), [(.176, .022), (.205, .034), (.232, .014), (.226, -.018), (.180, -.020)], 'tinge', 16)


def novelo(c, c2, pos, r):
    """Bola de linha: tres voltas de fio por cima, cada uma para um lado."""
    with redondo(10): g = G(c); g.bola(r, pos, irr=0); g.fim()
    for rx, ry in ((20, 30), (-50, 10), (80, 40)): anel(Matrix.Translation(pos) @ Matrix.Rotation(R(rx), 4, 'X') @ Matrix.Rotation(R(ry), 4, 'Y'), [(r * .97, -.012), (r * 1.09, 0), (r * .97, .012)], c2, 11, fecha=False)


def cachecol(b, ps, c, c2):
    """Volta e meia no pescoco, com a ponta caida na frente e franja."""
    T = b.T; cen = (0, 0, .93 * T); cinta(ps, [(180, 0), (0, 0), (-180, 0)], .050, c, cen, 5); p, m = ps.polar(20, 0, (0, 0, .82 * T)); M = base_em(p + m * .040, m)
    with no('tronco'):
        g = G(c); g.bola(.056, (0, .030, .004), (1, .9, .7), M=M, irr=0); g.fim(); q = [ps.polar(a, 0, (0, 0, h * T)) for a, h in ((22, .80), (24, .56), (25, .30))]; loft([p_ + m_ * .022 for p_, m_ in q], [(.050, .022), (.052, .020), (.054, .020)], c, n=7, cima=(0, 1, 0), faixas=(c2, lambda u: .52 < u < .86))
        p, m = ps.polar(25, 0, (0, 0, .235 * T)); M = base_em(p + m * .022, m); g = G(c2); [g.membro((x, .012, 0), (x * 1.25, -.040, 0), .011, .008, M=M) for x in (-.032, 0, .032)]; g.fim()
