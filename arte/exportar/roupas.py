"""As 20 roupas, amarradas no mesmo esqueleto do personagem: jogo/arte/roupas.glb e roupas.json.

Cada pedaco gruda num osso so, como massa em boneco: por isso a pele nunca atravessa. A barra da saia e do vestido gruda no `corpo` e a
cintura no `tronco`, entao o pano estica entre os dois. Parte principal na cor `tinge`; botao, fivela, fita, sola e forro tem cor propria.
Medidas em cabecas (H) nos chapeus e em raio do tronco (CC) no resto.
"""
import json
from cabelos import *

PROF = .82          # o tronco e mais raso que largo


# ------------------------------------------------------------------ pedacos
def lata(perfil, n, esc=(1, 1, 1), cor='tinge', M=None, gira=0., suave=62, onda=None, nome='lata'):
    """Volta de massa aberta nas pontas. perfil = [(raio, altura)]; cor = nome ou funcao(fileira, coluna); onda = funcao(fileira, coluna) -> fator do raio."""
    v, an, t, dono = [], [], [], []
    for i, (r, z) in enumerate(perfil):
        if r < 1e-6: an.append([len(v)] * n); v.append((0, 0, z)); continue
        an.append(list(range(len(v), len(v) + n)))
        for j in range(n): a = 2 * math.pi * j / n + R(gira); q = r * (onda(i, j) if onda else 1); v.append((q * math.cos(a) * esc[0], q * math.sin(a) * esc[1], z * esc[2]))
    for i, (a, b) in enumerate(zip(an, an[1:])):
        c = cor(i, 0) if callable(cor) else cor
        for j in range(n):
            k = (j + 1) % n; c = cor(i, j) if callable(cor) else cor
            for tri in ((a[j], a[k], b[k]), (a[j], b[k], b[j])):
                if len(set(tri)) == 3: t.append(tri); dono.append(c)
    v, t = np.array(v, float), np.array(t, int)
    if M is not None: M = np.asarray(M, float); v = v @ M[:3, :3].T + M[:3, 3]
    cn = normais(v, t, suave); out = []; dono = np.array(dono)
    for c in dict.fromkeys(dono.tolist()): q = Prim(v, t[dono == c], c, nome, 0, suave, cn=cn[dono == c]); out.append(q)
    return out


def placa(f, nu, nv, esp, cor='tinge', nome='placa', suave=70):
    """Chapa grossa de massa sobre uma superficie f(u, v) -> ponto, com u de -1 a 1 e v de 0 a 1. A espessura vai para o lado da normal."""
    P0 = np.array([[f(-1 + 2 * i / nu, j / nv) for j in range(nv + 1)] for i in range(nu + 1)], float); du, dv = np.gradient(P0, axis=0), np.gradient(P0, axis=1); nn = uni(np.cross(du, dv) + 1e-12); a, b = P0, P0 + nn * esp
    m = (nu + 1) * (nv + 1); v = np.concatenate([a.reshape(-1, 3), b.reshape(-1, 3)]); ix = lambda i, j, l: i * (nv + 1) + j + l * m; t = []
    for i in range(nu):
        for j in range(nv): p, q, r, s = ix(i, j, 0), ix(i + 1, j, 0), ix(i + 1, j + 1, 0), ix(i, j + 1, 0); t += [(p, r, q), (p, s, r), (p + m, q + m, r + m), (p + m, r + m, s + m)]
    borda = [(i, 0) for i in range(nu)] + [(nu, j) for j in range(nv)] + [(i, nv) for i in range(nu, 0, -1)] + [(0, j) for j in range(nv, 0, -1)]
    for x, y in zip(borda, borda[1:] + borda[:1]): p, q = ix(*x, 0), ix(*y, 0); t += [(p, q, q + m), (p, q + m, p + m)]
    if esp < 0: t = [x[::-1] for x in t]
    p = Prim(v, t, cor, nome, 0, suave, cn=np.zeros((len(t), 3, 3))); p.cn = normais(p.v, p.t, suave); return p


def botao(c, eixo, r, cor, alto=.45, n=7, pontas=None):
    """Bolinha achatada grudada: um leque com a borda. Com `pontas`, vira flor."""
    k = n if pontas is None else pontas * 2; e = V(eixo).normalized(); q = V((0, 0, 1)).rotation_difference(e); v = [(0, 0, r * alto)]
    for l, z in ((.86, r * alto * .55), (1, -r * .25)): v += [(r * l * (1 if pontas is None or i % 2 == 0 else .66) * math.cos(2 * math.pi * i / k), r * l * (1 if pontas is None or i % 2 == 0 else .66) * math.sin(2 * math.pi * i / k), z) for i in range(k)]
    t = [(0, 1 + i, 1 + (i + 1) % k) for i in range(k)] + [x for i in range(k) for x in ((1 + i, 1 + k + i, 1 + k + (i + 1) % k), (1 + i, 1 + k + (i + 1) % k, 1 + (i + 1) % k))]
    v = np.array([(V(c) + q @ V(x))[:] for x in v]); p = Prim(v, t, cor, 'botao', 0, 180, cn=np.zeros((len(t), 3, 3))); p.cn = normais(p.v, p.t, 75); return p


def aro(c, u, w, r, g, cor='tinge', n=10, m=4):
    """Argola: circulo de raio r no plano (u, w), com grossura g."""
    c, u, w = V(c), V(u), V(w); e = u.cross(w); v = []; t = []
    for i in range(n):
        d = u * math.cos(2 * math.pi * i / n) + w * math.sin(2 * math.pi * i / n)
        for j in range(m): a = 2 * math.pi * (j + .5) / m; v.append((c + d * (r + g * math.cos(a)) + e * g * math.sin(a))[:])
    for i in range(n):
        for j in range(m): a, b, q, s = i * m + j, ((i + 1) % n) * m + j, ((i + 1) % n) * m + (j + 1) % m, i * m + (j + 1) % m; t += [(a, b, q), (a, q, s)]
    return Prim(v, t, cor, 'aro', 0, 180)


def H_(*p): return [(r * H, z * H) for r, z in p]
def C_(*p): return [(r * CC, z) for r, z in p]
def no_aro(x, y, z): return V((ARO @ np.array([x * H, y * H, z * H, 1]))[:3])
def dir_aro(x, y, z): return V(ARO[:3, :3] @ np.array([x, y, z], float))


# ------------------------------------------------------------------ cabeca (osso chapeu)
def chapeu_palha():
    out = lata(H_((.98, .0), (1.37, -.035), (1.555, .075), (1.535, .15), (1.35, .06), (1.0, .11)), 22, cor='palha', M=ARO, nome='aba')
    return out + lata(H_((1.0, .075), (1.08, .095), (1.058, .325), (.978, .345), (.965, .50), (.82, .735), (.42, .81), (0, .775)), 21, cor=lambda i, j: 'tinge' if i < 3 else 'palha', M=ARO, nome='copa')


def bone():
    out = lata(H_((1.0, -.05), (1.085, -.07), (1.10, .07), (1.055, .36), (.84, .67), (.45, .84), (0, .885)), 18, cor=lambda i, j: 'tinge2' if i < 2 else 'tinge', M=ARO, nome='copa')
    def pala(u, v):
        a = R(u * 60); d = .60 * math.cos(R(u * 84)) ** .75 * v; x, y = math.sin(a) * 1.04, -math.cos(a) * 1.04 - d; return no_aro(x * (1 + .10 * v), y, .035 - .16 * u * u - .10 * v * v)
    out.append(placa(pala, 8, 3, -.024, 'tinge2', 'pala')); out.append(botao(no_aro(0, 0, .86), dir_aro(0, 0, 1), H * .10, 'tinge2'))
    c = no_aro(0, -1.045, .40); e = dir_aro(0, -1, .22); out.append(botao(c, e, H * .24, 'branco_pano', .18, 9)); out.append(estrela(c + e.normalized() * H * .055, H * .15, H * .03, 'amarelo', eixo=e[:])); return out


def lenco():
    """Lenco de cabeca: faixa larga do alto ate a nuca, com o no de duas pontas em cima."""
    M = Matrix.Translation(P_(0, .13, .13)) @ Matrix.Rotation(R(-60), 4, 'X'); out = lata(H_((1.05, -.19), (1.135, -.17), (1.165, -.02), (1.145, .13), (1.05, .17)), 18, M=M, cor=lambda i, j: 'tinge2' if i in (0, 3) else 'tinge', nome='faixa')
    c = M @ V((.22 * H, -1.17 * H, 0)); e = (c - P_(0, .13, .13)).normalized(); l = V((1, 0, 0)); l = (l - e * l.dot(e)).normalized(); f = e.cross(l)
    for s in (-1, 1): out.append(fita([c, c + (l * s * .22 + e * .12 + f * .02) * H, c + (l * s * .44 + e * .20 - f * .10 * s) * H], [H * .07, H * .15, H * .10], achata=.55, eixo=f[:], nome='ponta', lado_n=6))
    g = G('tinge2', 'no'); g.bola(H * .13, c + e * H * .05, (1, 1, 1)); g.fim()
    for a in (-150, -118, -58, -30): p = M @ V((math.cos(R(a)) * 1.16 * H, math.sin(R(a)) * 1.16 * H, -.02 * H)); out.append(botao(p, p - P_(0, .13, .13), H * .065, 'branco_pano', .3, 6))
    return out


def gorro():
    out = lata(H_((1.0, -.13), (1.12, -.12), (1.18, .01), (1.13, .15), (1.03, .17)), 20, M=ARO, cor=lambda i, j: 'tinge2' if j % 2 else 'tinge', nome='barra')
    out += lata(H_((1.06, .13), (1.05, .34), (.96, .52), (.72, .78), (.36, .95), (0, .99)), 16, M=ARO, cor=lambda i, j: 'branco_pano' if i == 1 else 'tinge', nome='copa')
    g = G('branco_pano', 'pompom'); g.bola(H * .24, no_aro(0, 0, 1.10), irr=.06); g.fim(); return out


def coroa_flor():
    out = [aro(no_aro(0, .04, .05), dir_aro(1, 0, 0), dir_aro(0, 1, 0), H * 1.03, H * .06, 'verde_folha', 12, 3)]
    for k, a in enumerate((-90, -132, -48, -176, -4, 90)):
        d = dir_aro(math.cos(R(a)), math.sin(R(a)), .55); c = no_aro(math.cos(R(a)) * 1.05, .04 + math.sin(R(a)) * 1.05, .09); r = H * (.29 if k == 0 else .25 if k < 3 else .22)
        out.append(botao(c, d, r, 'tinge' if k % 2 == 0 else 'branco_pano', .30, pontas=5)); out.append(botao(c + d.normalized() * r * .30, d, r * .36, 'amarelo', .7, 5))
    for a in (-109, -71): d = dir_aro(math.cos(R(a)), math.sin(R(a)), .1); out.append(estrela(no_aro(math.cos(R(a)) * 1.10, .04 + math.sin(R(a)) * 1.10, -.04), H * .16, H * .03, 'verde_claro', 20, 3, .4, d[:]))
    return out


def chapeu_cangaceiro():
    """Chapeu de couro com a aba da frente e a de tras viradas para cima em meia-lua, estrela e moedas."""
    out = lata(H_((1.0, -.04), (1.07, -.03), (1.06, .34), (.86, .56), (.40, .62), (0, .62)), 14, M=ARO, nome='copa')
    def ponto(u, v, tras, alto, larg): return no_aro(u * larg, tras * (1.10 - .42 * u * u + .10 * v), -.06 + (.10 + alto * math.sqrt(max(0, 1 - u * u))) * v)      # meia-lua quase plana, em pe
    out.append(placa(lambda u, v: ponto(u, v, -1, 1.02, 1.42), 12, 2, -.030, nome='aba')); out.append(placa(lambda u, v: ponto(-u, v, 1, .84, 1.30), 8, 2, -.030, 'tinge2', nome='aba'))
    def grudar(u, v): return ponto(u, v, -1, 1.02, 1.42) + dir_aro(-u * .35, -1, -.10).normalized() * .026, dir_aro(u * .55, -1, .10)
    c, e = grudar(0, .52); out.append(botao(c, e, H * .25, 'tinge3', .15, 10)); out.append(estrela(c + e.normalized() * H * .05, H * .21, H * .045, 'ouro', eixo=e[:]))
    for s in (-1, 1): c, e = grudar(s * .42, .46); out.append(botao(c, e, H * .115, 'ouro', .35, 7)); c, e = grudar(s * .72, .42); out.append(botao(c, e, H * .075, 'branco_pano', .35, 5))
    return out


def tiara_onca():
    out = [fita([P_(1.06 * math.sin(R(t)), .04 + .06 * math.cos(R(t)), .10 + 1.09 * math.cos(R(t))) for t in range(-98, 99, 28)], H * .080, nome='arco', cor='tinge2', lado_n=5)]; o, d = G('tinge', 'orelha'), G('cabelo', 'dentro')
    for s in (-1, 1):
        c = P_(s * .60, -.02, 1.16); g = (0, s * 32, s * -10); o.bola(H * .32, c, (1, .50, 1), g, irr=0); d.bola(H * .19, c + V((s * .01, -.13, -.02)) * H, (1, .35, 1), g, irr=0)
        for x, z in ((.16, .22), (-.20, .16), (.24, -.06)): p = c + V((s * x, -.12, z)) * H; out.append(botao(p, (s * x, -.8, z), H * .055, 'cabelo', .4, 5))
    o.fim(); d.fim(); return out


# ------------------------------------------------------------------ tronco
def manga(r0, r1, z1, n=8, cor='tinge', punho=None, cor_punho='tinge2'):
    """Manga no osso do braco: ombro redondo, tubo e, se quiser, a barra."""
    p = [(0, -r0 * .95), (r0 * .72, -r0 * .68), (r0, 0), (r0 * .5 + r1 * .5, z1 * .5), (r1, z1)]
    if punho: p += [(r1 + punho, z1 + .012), (r1 + punho, z1 + .045), (r1 * .80, z1 + .055)]; k = len(p) - 4
    else: p += [(r1 * .72, z1 + r1 * .68), (0, z1 + r1 * .95)]; k = 99
    return lambda: lata(p, n, cor=(lambda i, j: cor(i, j) if callable(cor) and i < k else cor_punho if i >= k else cor), nome='manga')


def punho(r, z0, z1, n=8, cor='tinge', gordo=.0): return lambda: lata([(0, -r * .95), (r * .72, -r * .68), (r, z0), (r + gordo, z0 + .02), (r + gordo, z1 - .01), (r * .75, z1 + .02), (0, z1 + .02)], n, cor=(lambda i, j: cor(i, j)) if callable(cor) else cor, nome='punho')


CAMISA = ((0, .015), (.96, .015), (.995, .15), (.995, .30), (.88, .43), (.46, .505), (0, .505))


def lencinho():
    g = G('vermelho', 'lencinho'); pz = T_; g.cone(CC * .3, .01, CC * .55, (0, -CC * .56, pz * .99), (165, 0, 0), segs=8); g.fim()
    return lata(C_((.44, pz * .93), (.66, pz * .96), (.60, pz * 1.05), (.42, pz * 1.08)), 14, (1, PROF, 1), 'vermelho', nome='lencinho')


def camiseta(): return lata(C_(*CAMISA), 18, (1, PROF, 1), nome='camisa') + lencinho()


def gola(cor='tinge2'): return lata(C_((.44, .485), (.52, .54), (.74, .493), (.70, .452)), 12, (1, PROF, 1), cor, nome='gola')


def camisa_xadrez():
    faixa = lambda cols, fil: lambda i, j: ('tinge', 'tinge3', 'tinge4')[(j % 4 == 1 if cols else False) + (i in fil)]
    out = lata(C_((0, .015), (.965, .015), (.98, .075), (1.0, .135), (1.0, .235), (.985, .30), (.90, .405), (.46, .505)), 16, (1, PROF, 1), faixa(True, (2, 4)), nome='xadrez') + gola()
    out.append(placa(lambda u, v: (u * .021, -CC * PROF * np.interp(v, (0, .3, .6, 1), (.965, .985, 1.005, .785)) , .02 + .42 * v), 1, 4, -.010, 'tinge2', 'carcela'))
    return out + [botao((0, -CC * PROF * k - .012, z), (0, -1, q), .017, 'branco_pano', .5, 6) for z, k, q in ((.13, .945, 0), (.25, 1.005, 0), (.355, .93, .4))]


def camiseta_listrada():
    alt = (.015, .015, .085, .155, .225, .295, .365, .435, .505); r = (0, .965, .985, 1.0, 1.0, .995, .945, .84, .46)
    return lata(C_(*zip(r, alt)), 16, (1, PROF, 1), lambda i, j: 'branco_pano' if i % 2 == 0 else 'tinge', nome='listras') + lata(C_((.43, .49), (.52, .525), (.55, .49)), 12, (1, PROF, 1), 'tinge2', nome='gola')


def sueter():
    out = lata(C_((0, .02), (.93, .02), (.97, .06), (1.0, .10), (1.0, .235), (1.005, .315), (.90, .425), (.46, .505)), 16, (1, PROF, 1), lambda i, j: ('tinge2' if j % 2 else 'tinge') if i in (1, 2) else ('branco_pano' if j % 2 else 'tinge2') if i == 4 else 'tinge', nome='trico')
    return out + lata(C_((.42, .47), (.70, .475), (.76, .52), (.66, .565), (.44, .56)), 14, (1, PROF, 1), lambda i, j: 'tinge2' if j % 2 else 'tinge', nome='gola')


def calcola(cor, barra, n=8):
    p = [(0, -.110), (a_ * 1.0, -.085), (a_ * 1.42, -.055), (.185, .140), (.174, .174), (a_ * .9, .130)]; return lambda: lata(p, n, (1, .98, 1), lambda i, j: barra if i == 3 else cor, nome='calcola', suave=75)


# Saia de verdade nao da para prender em osso: de pe ela e uma roda presa na cintura, com calcola por baixo; sentado ou agachado, o jogo troca pela
# versao `_sentada`, em que cada metade vai deitada em cima da sua perna. Trocar a peca de massa entre uma pose e outra e truque antigo de stop motion.
AGACHADOS = ('plantar', 'colher', 'sentar', 'carinho')


def sino(r=.262, z1=.125, barra='tinge2', cor='tinge', n=10, onda=.045):
    """Pano redondo em volta de uma perna: a calcola, ou metade da saia sentada."""
    p = [(0, -.110), (a_ * 1.0, -.085), (a_ * 1.42, -.055), (r * .82, .02), (r, z1 - .02), (r * 1.005, z1 + .008), (r * .90, z1 + .012), (a_ * .9, z1 - .03)]
    return lambda: lata(p, n, (1, .98, 1), lambda i, j: barra if i in (4, 5) else cor, onda=lambda i, j: 1 if i < 3 or i > 6 else 1 + (onda if j % 2 else -onda) * min(1, (i - 1) / 3), nome='sino', suave=75)


def roda(barra='tinge2', topo=.105, n=20): return lata([(0, -.02), (CC * 1.44, -.052), (CC * 1.54, -.062), (CC * 1.52, -.028), (CC * 1.44, .045), (CC * .94, topo + .010)], n, (1, .94, 1), lambda i, j: barra if i in (1, 2) else 'tinge', onda=lambda i, j: (1.04 if j % 2 else .95) if 0 < i < 4 else 1, nome='roda', suave=80)


def vestido(sentada=False):
    out = lata(C_((0, .12), (.98, .13), (1.0, .28), (.89, .42), (.46, .505)), 18, (1, PROF, 1), nome='corpete')
    out += (lata(C_((0, -.06), (.80, -.056), (1.07, .03), (1.03, .12)), 16, (1, PROF, 1), nome='quadril') if sentada else roda('branco_pano', .125)) + lata(C_((1.0, .10), (1.085, .112), (1.085, .150), (1.0, .165)), 16, (1, PROF, 1), 'branco_pano', nome='cinto')
    out += lata(C_((.44, .49), (.52, .53), (.80, .462), (.74, .44)), 14, (1, PROF, 1), 'branco_pano', nome='gola')
    return out + [botao((0, -CC * PROF * 1.0, z), (0, -1, 0), .016, 'amarelo', .6, 6) for z in (.24, .33)]


def capa_chuva():
    out = lata([(0, .02), (CC * 1.28, -.05), (CC * 1.34, -.05), (CC * 1.25, .13), (CC * 1.215, .30), (CC * 1.13, .42), (CC * .72, .525), (CC * .48, .53)], 14, (1, .93, 1), lambda i, j: 'tinge2' if i < 2 else 'tinge', nome='capa')
    f = lambda v: np.interp(v, (0, .43, .78, 1), (1.325, 1.24, 1.185, 1.10)) * CC * .93
    out.append(placa(lambda u, v: (.022 + u * .030, -f(v) + .003, -.045 + .465 * v), 1, 3, -.014, 'tinge2', 'carcela'))
    for v in (.22, .50, .78): out.append(botao((.022, -f(v) - .016, -.045 + .465 * v), (0, -1, .1), .021, 'madeira', .7, 5))
    g = G('tinge2', 'capuz'); g.bola(CC * .72, (0, CC * .80, .475), (1.12, .62, .52), (18, 0, 0), irr=0); g.fim(); h = G('tinge', 'aba_capuz'); h.membro((-CC * .62, CC * .36, .53), (0, CC * .66, .575), .042); h.membro((0, CC * .66, .575), (CC * .62, CC * .36, .53), .042); h.fim(); return out


# ------------------------------------------------------------------ pernas (tronco + pernas)
def jardineira():
    out = lata(C_((0, -.06), (.72, -.058), (.90, -.045), (1.075, .10), (1.055, .225), (.97, .232)), 18, (1, PROF, 1), nome='quadril'); b = G('tinge', 'peito'); b.caixa((CC * 1.15, CC * .16, T_ * .46), (0, -CC * .82, T_ * .6), (-6, 0, 0), (.86, 1)); b.fim(bevel=.018)
    k = G('tinge2', 'bolso'); k.caixa((CC * .52, .016, T_ * .19), (0, -CC * .925, T_ * .62), (-6, 0, 0), (1.05, 1)); k.fim(bevel=.006)
    for s in (-1, 1):
        out.append(fita([(s * CC * .46, -CC * .83, T_ * .78), (s * CC * .55, -CC * .10, T_ * 1.022), (s * CC * .52, CC * .38, T_ * .955), (s * CC * .46, CC * .75, T_ * .68), (s * CC * .41, CC * .82, T_ * .42)], a_ * .29, nome='alca', lado_n=5)); out.append(botao((s * CC * .45, -CC * .915, T_ * .755), (0, -1, .15), .024, 'ouro', .5, 7))
    return out


def perna_calca(r0, r1, z1, n=10, barra=0., cor_barra='tinge2'):
    p = [(0, -r0 * .86), (r0 * .74, -r0 * .62), (r0, 0), (r1, z1)] + ([(r1 + barra, z1), (r1 + barra, z1 + .035), (r1 * .78, z1 + .040)] if barra else [(r1 * .72, z1 + r1 * .5)]); return lambda: lata(p, n, cor=lambda i, j: cor_barra if barra and i >= 4 else 'tinge', nome='perna')


def bermuda():
    out = lata(C_((0, -.06), (.84, -.056), (1.075, .055), (1.06, .095), (1.095, .10), (1.095, .146), (.98, .152)), 14, (1, PROF, 1), lambda i, j: 'tinge2' if i > 2 else 'tinge', nome='quadril')
    for s in (-1, 1): out.append(fita([(s * .012, -CC * PROF * 1.10, .125), (s * .035, -CC * PROF * 1.13, .085), (s * .040, -CC * PROF * 1.12, .045)], .013, nome='cordao', cor='branco_pano', lado_n=3)); out.append(placa(lambda u, v, s=s: (CC * 1.085 * math.sin(R(s * 52 + u * 15)), -CC * 1.085 * PROF * math.cos(R(s * 52 + u * 15)), .03 + .042 * v), 2, 1, -.010, 'tinge2', 'bolso'))
    return out


def saia(sentada=False):
    out = (lata(C_((0, -.06), (.84, -.056), (1.085, .055), (1.06, .10)), 14, (1, PROF, 1), nome='quadril') if sentada else roda()) + lata(C_((1.0, .095), (1.10, .10), (1.095, .148), (.97, .152)), 16, (1, PROF, 1), 'tinge2', nome='cos')
    return out + [botao((CC * .55, -CC * PROF * .95, .124), (.5, -1, 0), .022, 'branco_pano', .5, 7)]


# ------------------------------------------------------------------ pes
def sola(k=1.0, alto=.036, cor='borracha', n=12):
    """A pegada comum, chata no chao."""
    p = lambda r, z: [(r * a_ * 1.17 * math.cos(2 * math.pi * i / n) * (1.0 - .08 * math.sin(2 * math.pi * i / n)), -a_ * .55 + r * a_ * 1.72 * math.sin(2 * math.pi * i / n), z) for i in range(n)]
    v = [(0, -a_ * .55, 0)] + p(.95 * k, 0) + p(1.0 * k, alto * .8) + p(.88 * k, alto * 1.3); t = [(0, 1 + (i + 1) % n, 1 + i) for i in range(n)]
    for q in range(2):
        for i in range(n): a, b = 1 + q * n + i, 1 + q * n + (i + 1) % n; t += [(a, b, b + n), (a, b + n, a + n)]
    s = Prim(v, t, cor, 'sola', 0, 62, cn=np.zeros((len(t), 3, 3))); s.cn = normais(s.v, s.t, 62); return s


def assentar(ps, z=.030):
    """O cabedal para em cima da sola, com a massa apertada contra ela."""
    out = []
    for p in ps:
        if p.nome == 'cabedal': p = p.copia((p.v[p.t][:, :, 2] > z).any(1)); w = p.v.copy(); w[:, 2] = np.maximum(w[:, 2], z); p.v = w; p.cn = normais(p.v, p.t)
        out.append(p)
    return out


def cabedal(): return bola_lisa(a_ * 1.35, (0, -a_ * .55, a_ * 1.02), (1, 1.5, .85), nome='cabedal', n=11, aneis=7, eixo=1)


def botina():
    out = [sola(), cabedal()] + lata([(a_ * 1.0, a_ * 1.50), (a_ * 1.11, a_ * 1.60), (a_ * 1.11, a_ * 1.86), (a_ * .95, a_ * 1.92)], 8, cor='tinge2', nome='cano')
    for k in range(2): y, z = -a_ * (1.02 + k * .46), a_ * (2.17 - k * .10); out.append(placa(lambda u, v, y=y, z=z: (u * a_ * .42, y - (v - .5) * .017, z - (v - .5) * .005 - .010 * u * u), 1, 1, -.016, 'branco_pano', 'cadarco'))
    return out


def galocha():
    return [sola(1.03, .042, 'branco_pano'), cabedal()] + lata([(a_ * 1.16, a_ * 1.2), (a_ * 1.34, a_ * 1.68), (a_ * 1.37, a_ * 1.97), (a_ * 1.08, a_ * 2.0)], 10, cor=lambda i, j: 'tinge2' if i > 0 else 'tinge', nome='cano')


def lustrar(ps):
    for p in ps:
        if p.tinge: p.alfa[:] = POLIDA + .13         # borracha: um pouco de brilho, sem virar vidro
    return ps


# ------------------------------------------------------------------ extra
def oculos():
    out = []
    for s in (-1, 1): out.append(aro(P_(s * .375, -.985, .02), (1, s * .42, 0), (0, 0, 1), H * .230, H * .042, n=12)); out.append(fita([P_(s * .59, -.88, .06), P_(s * 1.0, -.44, .07), P_(s * 1.05, -.04, .04)], H * .036, nome='haste', lado_n=3))
    return out + [fita([P_(-.155, -1.06, .06), P_(0, -1.10, .10), P_(.155, -1.06, .06)], H * .038, nome='ponte', lado_n=4)]


def cachecol():
    out = lata(C_((.62, .415), (1.04, .430), (1.18, .495), (1.04, .565), (.70, .58)), 16, (1, .88, 1), lambda i, j: 'tinge2' if j % 4 == 0 else 'tinge', nome='volta')
    pts = [(CC * .42, -CC * .86, .49), (CC * .50, -CC * 1.02, .40), (CC * .52, -CC * 1.04, .29), (CC * .55, -CC * 1.04, .20)]; out.append(fita(pts, [.050, .062, .064, .066], nome='ponta', achata=.42, lado_n=6))
    for x in (-.036, 0, .036): out.append(fita([(CC * .55 + x, -CC * 1.04, .165), (CC * .56 + x * 1.15, -CC * 1.05, .115)], .016, nome='franja', cor='branco_pano', lado_n=3))
    g = G('tinge2', 'no'); g.bola(.056, (CC * .42, -CC * .90, .50), (1, .8, 1.05)); g.fim(); return out


# ------------------------------------------------------------------ a tabela
TOD = 'Corpo_tronco'; QUA = 'Corpo_quadril'; BRA = 'Corpo_bracos'; PER = 'Corpo_pernas'; PES = 'Corpo_pes'
CHAP, TRO, PE = lambda f: [('chapeu', f)], lambda f: ('tronco', f), lambda f: nos_dois('pe', f)
RX = a_ * 1.04; manga_x = lambda i, j: ('tinge', 'tinge3', 'tinge4')[(i == 2) + (j % 4 == 0)]
ROUPAS = {      # id: (parte, osso principal, o que esconde do corpo, cor de fabrica, pedacos, limite, ajuste)
    'chapeu_palha': ('cabeca', 'chapeu', [], '#D63B34', CHAP(chapeu_palha), 510, None),
    'bone': ('cabeca', 'chapeu', [], '#4A8CC9', CHAP(bone), 400, None),
    'lenco': ('cabeca', 'chapeu', [], '#D9483B', CHAP(lenco), 370, None),
    'gorro': ('cabeca', 'chapeu', [], '#F2B632', CHAP(gorro), 440, None),
    'coroa_flor': ('cabeca', 'chapeu', [], '#F08FB0', CHAP(coroa_flor), 390, None),
    'chapeu_cangaceiro': ('cabeca', 'chapeu', [], '#A5683C', CHAP(chapeu_cangaceiro), 550, None),
    'tiara_onca': ('cabeca', 'chapeu', [], '#E9A23B', CHAP(tiara_onca), 360, None),
    'camiseta': ('tronco', 'tronco', [TOD, BRA], '#F0694F', [TRO(camiseta)] + nos_dois('braco', manga(RX, a_ * .99, .26)) + nos_dois('antebraco', punho(a_ * 1.06, 0, .165)), 640, None),
    'camisa_xadrez': ('tronco', 'tronco', [TOD, BRA], '#D9483B', [TRO(camisa_xadrez)] + nos_dois('braco', manga(RX, a_ * .99, .26, cor=manga_x)) + nos_dois('antebraco', punho(a_ * 1.06, 0, .150, cor='tinge2', gordo=.014)), 640, None),
    'camiseta_listrada': ('tronco', 'tronco', [TOD], '#2FA5A0', [TRO(camiseta_listrada)] + nos_dois('braco', manga(RX, a_ * 1.12, .135, cor=lambda i, j: 'branco_pano' if i == 2 else 'tinge', punho=.004)), 560, None),
    'sueter': ('tronco', 'tronco', [TOD, BRA], '#5BAA62', [TRO(sueter)] + nos_dois('braco', manga(a_ * 1.10, a_ * 1.06, .26)) + nos_dois('antebraco', punho(a_ * 1.12, .02, .155, cor=lambda i, j: 'tinge2' if i == 3 and j % 2 else 'tinge', gordo=.010)), 650, None),
    'vestido': ('tronco', 'tronco', [TOD, QUA], '#F08FB0', [TRO(vestido)] + nos_dois('braco', manga(a_ * 1.22, a_ * 1.24, .09, punho=-.006, cor_punho='branco_pano')) + nos_dois('perna', calcola('branco_pano', 'branco_pano')), 860, None),
    'capa_chuva': ('tronco', 'tronco', [TOD, BRA], '#F2B632', [TRO(capa_chuva)] + nos_dois('braco', manga(a_ * 1.18, a_ * 1.18, .26)) + nos_dois('antebraco', punho(a_ * 1.22, .0, .130, cor=lambda i, j: 'tinge2' if i > 2 else 'tinge', gordo=.012)), 655, lustrar),
    'jardineira': ('pernas', 'tronco', [QUA, PER], '#4F80C4', [TRO(jardineira)] + nos_dois('perna', perna_calca(a_ * 1.23, a_ * 1.19, .24)), 600, None),
    'bermuda': ('pernas', 'tronco', [QUA], '#A08A55', [TRO(bermuda)] + nos_dois('perna', perna_calca(a_ * 1.26, a_ * 1.30, .10, barra=.010, n=9)), 460, None),
    'saia': ('pernas', 'tronco', [QUA], '#9B6BC2', [TRO(saia)] + nos_dois('perna', calcola('tinge2', 'tinge3')), 560, None),
    'botina': ('pes', 'pe_E', [PES], '#5C3A27', PE(botina), 485, assentar),
    'galocha': ('pes', 'pe_E', [PES], '#3E8E5A', PE(galocha), 470, lambda ps: lustrar(assentar(ps))),
    'oculos': ('extra', 'cabeca', [], '#3E4A5C', [('cabeca', oculos)], 330, None),
    'cachecol': ('extra', 'tronco', [], '#C8472F', [('tronco', cachecol)], 300, None),
}
SENTADA = {      # id: pedacos da versao para quem senta ou agacha (mesmo limite e ajuste)
    'saia': [('tronco', saia, True)] + nos_dois('perna', sino()),
    'vestido': [('tronco', vestido, True)] + nos_dois('braco', manga(a_ * 1.22, a_ * 1.24, .09, punho=-.006, cor_punho='branco_pano')) + nos_dois('perna', sino(barra='branco_pano')),
}
# escala por osso, no eixo da Godot (y = ao longo do osso). O `corpo` leva tudo junto: bracos, pernas, roupa e ferramenta; a cabeca desfaz a parte dela.
CORPOS = dict(
    normal={},
    baixinho=dict(corpo=(.90, .84, .90), cabeca=(1.10, 1.18, 1.10)),
    comprido=dict(corpo=(.97, 1.14, .97), tronco=(.94, 1, .94), cabeca=(1.10, .878, 1.10), braco_E=(.94, 1, .94), braco_D=(.94, 1, .94), perna_E=(.94, 1, .94), perna_D=(.94, 1, .94)),
    fofo=dict(corpo=(1.08, .97, 1.08), tronco=(1.14, 1, 1.20), cabeca=(.86, 1.05, .82), braco_E=(1.12, 1, 1.12), braco_D=(1.12, 1, 1.12), perna_E=(1.10, 1, 1.10), perna_D=(1.10, 1, 1.10)))
# quanto o osso do chapeu cresce para lenco, coroa e tiara assentarem em cada cabelo inteiro (os que cobrem usam o cabelo amassado)
CHAPEU_NO_CABELO = dict(raspado=.96, curto=1.0, cacheado=1.10, black=1.22, trancas=1.0, coque=1.0, comprido=1.0, rabo=1.0)


def modelo_roupa(i, sentada=False): return peca(SENTADA[i] if sentada else ROUPAS[i][4], ROUPAS[i][5], corte=ROUPAS[i][6], minimo=5)


def principal():
    comecar(); cores_novas(); Q.minimo = 6; Q.bisel = 1; anim = todas_as_poses(); arq = Arquivo('Roupas', repouso(anim[0][1][0])); so = os.environ.get('SO', '').split(',') if os.environ.get('SO') else None
    corpo = [q for ps in corpo_modelado().values() for q in arq.no_lugar(ps)]
    for i in ROUPAS: arq.malha('Roupa_' + i, modelo_roupa(i), corpo)
    for i in SENTADA: arq.malha(f'Roupa_{i}_sentada', modelo_roupa(i, True), corpo)
    arq.salvar('roupas.glb')
    j = dict(roupas={i: dict(parte=p, osso=o, esconde=e, natural=c) for i, (p, o, e, c, *_) in ROUPAS.items()}, corpos=CORPOS, chapeu_no_cabelo=CHAPEU_NO_CABELO,
             animacoes={f.__name__: dict(poses=len(ps), laco=f.__name__ in LACOS, na_mao=NA_MAO.get(f.__name__, ''), boca_aberta=f.__name__ in BOCA_ABERTA, sentada=f.__name__ in AGACHADOS) for f, (_, ps) in zip(GESTOS, anim)})
    with open(os.path.join(SAIDA, 'roupas.json'), 'w') as f: json.dump(j, f, indent=1, ensure_ascii=False); f.write('\n')
    return arq.tab


if __name__ == '__main__': principal()
