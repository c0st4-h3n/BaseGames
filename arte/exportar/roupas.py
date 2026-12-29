"""As 44 roupas, amarradas no mesmo esqueleto do personagem: jogo/arte/roupas.glb e roupas.json.

Cada pedaco gruda num osso so, como massa em boneco: por isso a pele nunca atravessa. A barra da saia e do vestido gruda no `corpo` e a
cintura no `tronco`, entao o pano estica entre os dois. Parte principal na cor `tinge`; botao, fivela, fita, sola e forro tem cor propria.
Medidas em cabecas (H) nos chapeus e em raio do tronco (CC) no resto.

O osso da perna e o do braco giram em volta de si mesmos de uma pose para outra: neles so vai o que e igual em toda a volta. Remendo, bolso e
flor vao no `tronco` ou no `pe`, que nao giram.
"""
import json
from cabelos import *

PROF = .82          # o tronco e mais raso que largo


# ------------------------------------------------------------------ pedacos
def lata(perfil, n, esc=(1, 1, 1), cor='tinge', M=None, gira=0., suave=62, onda=None, nome='lata', forma=None):
    """Volta de massa aberta nas pontas. perfil = [(raio, altura)]; cor = nome ou funcao(fileira, coluna); onda = funcao(fileira, coluna) -> fator do raio;
    forma = funcao(pontos) -> pontos, para entortar a volta antes de por no lugar."""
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
    if forma: v = forma(v)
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
    p = [(0, -r0 * .86), (r0 * .74, -r0 * .62), (r0, 0), (r1, z1)] + ([(r1 + barra, z1), (r1 + barra, z1 + .035), (min(r1 * .78, max(r1 * .69, .1035)), z1 + .034)] if barra else [(r1 * .72, z1 + r1 * .5)]); return lambda: lata(p, n, cor=lambda i, j: cor_barra if barra and i >= 4 else 'tinge', nome='perna')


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


# ------------------------------------------------------------------ as da vila: cada vizinho ensina a sua. Aqui a massa e contada, entao quase tudo e feito a mao
def solido(v, t, cor, nome='massa', suave=180):
    p = Prim([tuple(x) for x in v], t, cor, nome, 0, suave, cn=np.zeros((len(t), 3, 3))); p.cn = normais(p.v, p.t, suave); return p


def eixos(e, giro=0.):
    """Para o lado, para cima e para fora, em cima de uma superficie de normal `e`."""
    e = V(e).normalized(); u = (V((0, 0, 1)) if abs(e.z) < .95 else V((0, 1, 0))).cross(e).normalized(); w = e.cross(u); c, s = math.cos(R(giro)), math.sin(R(giro)); return u * c + w * s, w * c - u * s, e


def de_fora(a, sobe=0., prof=PROF): return V((math.sin(R(a)) * prof, -math.cos(R(a)), sobe)).normalized()
def em_volta(a, z, r, prof=PROF, sai=0.):
    """Ponto em volta do tronco: `a` em graus a partir da frente (+ para o lado E), raio em CC, `sai` em metros."""
    return V((math.sin(R(a)) * r * CC, -math.cos(R(a)) * r * CC * prof, z)) + de_fora(a, 0, prof) * sai


def leque(c, eixo, r, cor='tinge', n=6, alto=.30, fundo=.15, dentro=None, giro=0., esc=(1, 1), nome='leque'):
    """Bolinha apertada contra a roupa, so o lado de fora: n triangulos. Com `dentro` (raio do vale), vira flor de n petalas."""
    u, w, e = eixos(eixo, giro); k = n if dentro is None else 2 * n; c = V(c); v = [c + e * r * alto]
    for i in range(k): a = 2 * math.pi * i / k; q = r * (1 if dentro is None or i % 2 == 0 else dentro); v.append(c + u * (math.cos(a) * q * esc[0]) + w * (math.sin(a) * q * esc[1]) - e * r * fundo)
    return solido(v, [(0, 1 + i, 1 + (i + 1) % k) for i in range(k)], cor, nome)


def florzinha(c, e, r, cor, giro=0., n=5):
    """Flor de petala redonda: a ponta de cada petala tem dois cantos, senao parece estrela."""
    u, w, e = eixos(e, giro); c = V(c); v = [c + e * r * .20]
    for i in range(n):
        for g, k in ((-20, 1.), (20, 1.), (36, .60)): a = R(360 / n * i + g); v.append(c + (u * math.cos(a) + w * math.sin(a)) * r * k - e * r * .05)
    return [solido(v, [(0, 1 + i, 1 + (i + 1) % (3 * n)) for i in range(3 * n)], cor, 'flor'), leque(c + e * r * .15, e, r * .32, 'amarelo', 5, .5, nome='miolo')]


def cordel(pts, raios, cor, n=4, eixo=(0, 1, 0), achata=1., ponta=False, nome='cordel'):
    """Tira de massa com as pontas escondidas em outra peca: sem tampa. Com `ponta`, fecha as duas em bico curto."""
    pts = [V(p) for p in pts]; raios = raios if isinstance(raios, (list, tuple)) else [raios] * len(pts); d = [(b - a).normalized() for a, b in zip(pts, pts[1:])]; tg = [d[0]] + [(a + b).normalized() for a, b in zip(d, d[1:])] + [d[-1]]; v = []; m = len(pts); ei = V(eixo).normalized()
    for p, t, r in zip(pts, tg, raios):
        fora = (ei - t * ei.dot(t)).normalized(); lado = t.cross(fora)
        for i in range(n): a = 2 * math.pi * (i + .5) / n; v.append(p + lado * (math.cos(a) * r) + fora * (math.sin(a) * r * achata))
    f = [x for q in range(m - 1) for i in range(n) for x in ((q * n + i, q * n + (i + 1) % n, q * n + n + (i + 1) % n), (q * n + i, q * n + n + (i + 1) % n, q * n + n + i))]
    if ponta: v += [pts[0] - tg[0] * raios[0], pts[-1] + tg[-1] * raios[-1]]; f += [x for i in range(n) for x in ((m * n, (i + 1) % n, i), (m * n + 1, (m - 1) * n + i, (m - 1) * n + (i + 1) % n))]
    return solido(v, [x[::-1] for x in f], cor, nome)


def mancha(em, f, a, z, da, dz, cor, n=12, alto=.012, nome='mancha'):
    """Rodela de massa espalhada em volta do tronco, acompanhando a curva: barriga clara."""
    v = [em_volta(a, z, em(z), f, alto)]
    for q, h in ((.62, alto), (1., .003)): v += [em_volta(a + math.cos(2 * math.pi * i / n) * da * q, z + math.sin(2 * math.pi * i / n) * dz * q, em(z + math.sin(2 * math.pi * i / n) * dz * q), f, h) for i in range(n)]
    k = lambda i: (i + 1) % n; return solido(v, [(0, 1 + i, 1 + k(i)) for i in range(n)] + [x for i in range(n) for x in ((1 + i, 1 + n + i, 1 + n + k(i)), (1 + i, 1 + n + k(i), 1 + k(i)))], cor, nome)


def escama(c, eixo, r, alto, cor, topo, n=6, giro=0., dentro=.58, esc=(1, 1)):
    """Placa grossa de quina mole: a beira e o tampo, cada um na sua cor."""
    u, w, e = eixos(eixo, giro); c = V(c); an = lambda q, h: [c + u * (math.cos(2 * math.pi * i / n) * r * q * esc[0]) + w * (math.sin(2 * math.pi * i / n) * r * q * esc[1]) + e * h for i in range(n)]
    v = [c + e * alto * 1.12] + an(dentro, alto) + an(1, -alto * .5); k = lambda i: (i + 1) % n; b = [x for i in range(n) for x in ((1 + i, 1 + n + i, 1 + n + k(i)), (1 + i, 1 + n + k(i), 1 + k(i)))]; p = solido(v, [(0, 1 + i, 1 + k(i)) for i in range(n)] + b, cor, 'escama', 75)
    if topo == cor: return [p]
    t = solido(v, p.t[:n], topo, 'escama'); t.cn = p.cn[:n]; return [t, p.copia(np.arange(len(p.t)) >= n)]


def bolso(c, eixo, larg, alto, esp, cor='tinge', aba='tinge2', giro=0., topo=1.):
    """Bolso gordinho com a aba dobrada por cima. Sem `aba`, um remendo ou uma fivela."""
    u, w, e = eixos(eixo, giro); c = V(c); q = [(-.50, -.5), (-.38, 1.), (.20, 1.), (.20, 1.45), (.50, .3)] if aba else [(-.50, -.5), (-.36, 1.), (.36, 1.), (.50, -.5)]; n = len(q); v = []
    for i, (h, z) in enumerate(q): l = larg * .5 * (.88 if 0 < i < n - 2 else 1.06 if aba and i == n - 2 else 1) * (1 + (topo - 1) * (h + .5)); v += [c + w * alto * h + e * esp * z - u * l, c + w * alto * h + e * esp * z + u * l]
    t = [x for i in range(n - 1) for x in ((2 * i, 2 * i + 1, 2 * i + 3), (2 * i, 2 * i + 3, 2 * i + 2))]; k = len(t); t += [x for i in range(1, n - 1) for x in ((0, 2 * i + 2, 2 * i), (1, 2 * i + 1, 2 * i + 3))]
    dono = np.array([aba if aba and i >= 4 else cor for i in range(k)] + [aba if aba and i >= 3 else cor for i in range(1, n - 1) for _ in range(2)]); v = np.array([tuple(x) for x in v]); t = np.array(t); cn = normais(v, t, 70)
    return [Prim(v, t[dono == x], x, 'bolso', 0, 70, cn=cn[dono == x]) for x in dict.fromkeys(dono.tolist())]


def pano(f, nu, nv, esp, cor='tinge', verso=True, suave=80, nome='pano'):
    """Como `placa`, com uma cor por quadradinho (`cor(i, j)`, j = 0 embaixo). Sem `verso`, so a frente e a beira; com uma lista, so nessas colunas."""
    P0 = np.array([[tuple(f(-1 + 2 * i / nu, j / nv)) for j in range(nv + 1)] for i in range(nu + 1)], float); nn = uni(np.cross(np.gradient(P0, axis=0), np.gradient(P0, axis=1)) + 1e-12); m = (nu + 1) * (nv + 1); v = np.concatenate([P0.reshape(-1, 3), (P0 + nn * esp).reshape(-1, 3)])
    ix = lambda i, j, l=0: i * (nv + 1) + j + l * m; de = cor if callable(cor) else lambda i, j: cor; t, dono = [], []
    def quad(a, b, c, d, k): t.extend([(a, b, c), (a, c, d)]); dono.extend([k, k])
    for i in range(nu):
        for j in range(nv):
            p, q, r, s = (i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1); quad(ix(*p, 1), ix(*q, 1), ix(*r, 1), ix(*s, 1), de(i, j))
            if verso is True or verso and i in verso: quad(ix(*p), ix(*s), ix(*r), ix(*q), de(i, j))
    beira = [((i, 0), (i + 1, 0), (i, 0)) for i in range(nu)] + [((nu, j), (nu, j + 1), (nu - 1, j)) for j in range(nv)] + [((i, nv), (i - 1, nv), (i - 1, nv - 1)) for i in range(nu, 0, -1)] + [((0, j), (0, j - 1), (0, j - 1)) for j in range(nv, 0, -1)]
    for a, b, k in beira: quad(ix(*a), ix(*b), ix(*b, 1), ix(*a, 1), de(*k))
    t = np.array(t); dono = np.array(dono); cn = normais(v, t, suave); return [Prim(v, t[dono == x], x, nome, 0, suave, cn=cn[dono == x]) for x in dict.fromkeys(dono.tolist())]


def pena(a, b, larg, cor='tinge', eixo=(0, -1, 0), esp=.018, aneis=((.0, .55), (.45, 1.), (.82, .88), (1., .46)), bico=False, nome='pena'):
    """Rolinho amassado com o dedo, de ponta redonda: pena, laco, petala, folha ou orelha. O comeco fica aberto, dentro de outra peca. Com `bico`, folha pontuda."""
    a, b = V(a), V(b); d = b - a; e = V(eixo); e = (e - d * (e.dot(d) / d.length_squared)).normalized(); l = d.normalized().cross(e); v = []
    if bico: aneis = ((.0, .5), (.40, 1.), (.78, .62))
    n = len(aneis)
    for t, k in aneis: c = a + d * t; v += [c + l * larg * k * .5, c + e * esp * (.35 + .65 * k), c - l * larg * k * .5, c - e * esp * (.35 + .65 * k)]
    f = [x for q in range(n - 1) for j in range(4) for x in ((4 * q + j, 4 * q + 4 + (j + 1) % 4, 4 * q + (j + 1) % 4), (4 * q + j, 4 * q + 4 + j, 4 * q + 4 + (j + 1) % 4))]; m = 4 * (n - 1)
    if bico: v.append(b); f += [(m + (j + 1) % 4, m + j, len(v) - 1) for j in range(4)]
    else: f += [(m + 2, m + 1, m), (m + 3, m + 2, m)]
    w = np.array([tuple(x) for x in v]); p = w[f] - w.mean(0); return solido(v, [x[::-1] for x in f] if np.einsum('ij,ij->i', p[:, 0], np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])).sum() < 0 else f, cor, nome)


def espinho(a, b, r, cor, n=3):
    """Folha pontuda da coroa do abacaxi: so os lados."""
    a, b = V(a), V(b); u, w, e = eixos(b - a); return solido([b] + [a + u * (math.cos(2 * math.pi * i / n) * r) + w * (math.sin(2 * math.pi * i / n) * r) for i in range(n)], [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)], cor, 'espinho')


def dos_lados(osso, fn, *a): return [(osso + '_E', fn, 1, *a), (osso + '_D', fn, -1, *a)]


# cabeca
def boina():
    """Boina de pintor: um bolo de feltro que escorrega para um lado, com respingo de tinta e o pincel preso na faixa."""
    def cai(v): k = np.maximum(np.clip((v[:, 2] / H - .06) / .34, 0, 1), np.clip((np.hypot(v[:, 0], v[:, 1]) / H - 1.09) / .15, 0, 1)); return v + np.stack([k * H * .17, k * H * -.02, v[:, 0] * k * -.26], 1)
    pr = ((1.0, -.07), (1.08, -.08), (1.09, .05), (1.24, .10), (1.38, .20), (1.37, .38), (1.17, .54), (.72, .635), (0, .655)); t = lambda x, y, z: tuple(cai(np.array([[x * H, y * H, z * H]]))[0] / H)
    out = lata(H_(*pr), 17, M=ARO, cor=lambda i, j: 'tinge2' if i < 2 else 'tinge', forma=cai, nome='boina', suave=75); out.append(fita([no_aro(*t(.0, 0, .61)), no_aro(*t(.03, .0, .75)), no_aro(*t(.11, .0, .84))], [H * .085, H * .065, H * .07], nome='cabinho', cor='tinge2', lado_n=5))
    for az, z, r, c, g, e in ((-24, .33, .20, 'amarelo', 10, 1.15), (-9, .42, .09, 'amarelo', 0, 1), (18, .43, .17, 'laranja', 40, 1.2), (40, .28, .19, 'flor', 25, 1.1), (47, .39, .08, 'flor', 0, 1), (-62, .42, .17, 'agua', 0, 1.2), (-48, .33, .08, 'agua', 0, 1), (2, .60, .17, 'cal', 0, 1.2), (150, .42, .18, 'amarelo', 0, 1.1), (190, .36, .17, 'flor', 20, 1.2)):
        q = np.interp(z, [x[1] for x in pr[3:]], [x[0] for x in pr[3:]]); x, y = math.sin(R(az)) * q, -math.cos(R(az)) * q; out.append(leque(no_aro(*t(x, y, z)), dir_aro(x * 1.1, y * 1.1, .25 + (z > .40) * .55 + (z > .52) * 1.5), H * r, c, 8 if r > .1 else 5, .22, .02, None, g, (e, 1 / e), 'tinta'))
    a, b = no_aro(-1.12, -.44, -.14), no_aro(-1.26, .42, .62); e = (a - b).normalized(); return out + [cordel([a, b], [H * .070, H * .055], 'madeira2', 5, ponta=True, nome='cabo'), fita([a + e * H * .02, a + e * H * .20], [H * .095, H * .075], nome='cerda', cor='laranja', lado_n=5)]


def fruta(x, y, z, r, cor, n=8, abre=(42, 92), e=(0, 0, 1)): return calota(H * r, no_aro(x, y, z), eixo=dir_aro(*e), cor=cor, n=n, aneis=abre, nome=cor)


def chapeu_feira():
    """Rodilha de pano na cabeca e, em cima dela, o cesto da feira, com o abacaxi mandando em todos."""
    def torce(v): a = v[:, 2] / H * 2.2; return np.stack([v[:, 0] * np.cos(a) - v[:, 1] * np.sin(a), v[:, 0] * np.sin(a) + v[:, 1] * np.cos(a), v[:, 2]], 1)
    out = lata(H_((1.0, -.10), (1.12, -.08), (1.17, .10), (1.06, .30), (.70, .40)), 12, M=ARO, cor=lambda i, j: 'tinge3' if j % 2 else 'tinge', onda=lambda i, j: 1.035 if j % 2 else 1., forma=torce, nome='rodilha', suave=180)
    c = no_aro(-.46, -1.07, .10); e = dir_aro(-.44, -1, .1)
    for s in (-1, 1): out.append(pena(c, c + (V((s, s * -.42, 0)) + dir_aro(0, 0, .5)) * H * .40, H * .40, 'tinge', e, H * .12, nome='laco'))
    out.append(leque(c + e.normalized() * H * .08, e, H * .15, 'tinge2', 6, .7)); out += lata(H_((.66, .32), (1.02, .50), (1.22, .76), (1.10, .82), (0, .72)), 12, M=ARO, cor=lambda i, j: 'madeira2' if (i + j) % 2 and i < 2 else 'palha', nome='cesto')
    A = no_aro(.05, .22, 1.10); M = Matrix.Translation(A) @ Matrix.Rotation(R(-8), 4, 'Y'); out += lata(H_((.32, -.38), (.47, -.06), (.38, .30), (0, .44)), 8, M=M, cor=lambda i, j: 'laranja' if (i + j) % 2 else 'amarelo', nome='abacaxi', suave=180)
    for k in range(7): a = R(51 * k); b = .30 if k else 0; out.append(espinho(M @ V((math.cos(a) * b * .4 * H, math.sin(a) * b * .4 * H, .32 * H)), M @ V((math.cos(a) * b * 1.5 * H, math.sin(a) * b * 1.5 * H, (.84 if k else 1.04) * H)), H * .16, 'verde_folha'))
    for k in (0, 1): out.append(cordel([no_aro(-1.06, -.10 - .22 * k, .76 + .05 * k), no_aro(-.66, -.62 - .19 * k, 1.03 + .03 * k), no_aro(.04, -.82 - .16 * k, .84 + .04 * k)], [H * .10, H * .17, H * .09], 'amarelo', 5, (0, 0, 1), ponta=True, nome='banana'))
    out += [fruta(.62, -.50, .86, .30, 'laranja', 8, (36, 68, 102)), fruta(-.60, .58, .82, .28, 'vermelho')]; return out + [fruta(x, y, z, .19, 'uva', 6, (45, 95)) for x, y, z in ((.98, -.04, .86), (.76, .28, .92), (.98, .32, .84), (.66, .62, .86))]


def capacete_tatu():
    """Capacete de cintas dobradas umas sobre as outras, como as costas do Tatu, com orelha e parafuso."""
    n, k = 9, 5; v, t, dono = [], [], []
    def p(th, ps, r): return no_aro(math.sin(R(ps)) * min(r, 1.13), -math.cos(R(ps)) * math.cos(R(th)) * r, .02 + math.cos(R(ps)) * math.sin(R(th)) * r * .90)
    for q in range(k):
        a, b = -4 + q * 188 / k, -4 + (q + 1) * 188 / k
        for th, r in ((a, 1.25), ((a * .4 + b * .6), 1.20), (b, 1.09)): v += [p(th, -80 + 160 * i / n, r)[:] for i in range(n + 1)]
    for q in range(3 * k - 1):
        for i in range(n): a, b = q * (n + 1) + i, (q + 1) * (n + 1) + i; t += [(a, a + 1, b + 1), (a, b + 1, b)]; dono += ['tinge4' if q % 3 == 2 else 'tinge2' if q % 3 == 1 else 'tinge'] * 2
    v, t, dono = np.array(v), virar(v, t, np.array(no_aro(0, 0, 0))), np.array(dono); cn = normais(v, t, 50); out = [Prim(v, t[dono == c], c, 'cinta', 0, 50, cn=cn[dono == c]) for c in ('tinge', 'tinge2', 'tinge4')]
    out += lata(H_((.93, -.10), (1.22, -.15), (1.33, -.09), (1.29, .02), (1.10, .06)), 13, M=ARO, cor='tinge3', nome='beira', suave=90)
    for s in (-1, 1): out += escama(no_aro(s * 1.17, .02, .20), dir_aro(s, 0, .12), H * .25, H * .08, 'metal', 'metal', 8, dentro=.62)
    for s in (-1, 1): a = no_aro(s * .54, -.02, .80); b = no_aro(s * .84, .04, 1.46); f = dir_aro(s * .25, -1, .1); out.append(pena(a, b, H * .56, 'tinge', f, H * .13, ((.0, .75), (.45, 1.), (.80, .84), (1., .40)), nome='orelha')); out.append(leque(a + (b - a) * .56 + f * H * .115, f, H * .17, 'rosa', 7, .15, .05, giro=90 - s * 24, esc=(1.45, .85)))
    return out + escama(no_aro(0, -1.225, .32), dir_aro(0, -1, .35), H * .22, H * .07, 'ouro', 'ouro', 8)


def capacete_forno():
    """O capacete do Mestre Joao e o proprio ninho: barro posto as bolotas, a porta em arco na testa e alguem espiando de dentro."""
    pr = ((1.0, -.02), (1.13, -.02), (1.18, .20), (1.13, .44), (.95, .68), (.62, .87), (0, .97)); out = lata(H_(*pr), 15, M=ARO, onda=lambda i, j: 1 + .035 * math.sin(j * 2.4 + i * 1.9) if 1 < i < 6 else 1, nome='forno', suave=180)
    def pala(v): fr = np.clip(-v[:, 1] / (np.hypot(v[:, 0], v[:, 1]) + 1e-9), 0, 1) ** 2; r = np.hypot(v[:, 0], v[:, 1]) / H; return v + np.stack([0 * r, -fr * np.clip(r - 1.12, 0, 1) * H * .75, -fr * np.clip(r - 1.12, 0, 1) * H * .28], 1)
    out += lata(H_((1.02, -.10), (1.34, -.11), (1.40, -.04), (1.30, .035), (1.10, .05)), 15, M=ARO, cor='tinge3', forma=pala, nome='aba', suave=80)
    e = dir_aro(0, -1, .46).normalized(); u, w, _ = eixos(e); c = no_aro(0, -1.07, .37); r = H * .37; arco = lambda k, q, h: c + u * (math.cos(R(k)) * r * q) + w * (math.sin(R(k)) * r * q * 1.12) + e * h
    beira = [(-30, 1), (0, 1), (32, 1), (62, 1), (90, 1), (118, 1), (148, 1), (180, 1), (210, 1)]; out.append(solido([c + e * H * .085] + [arco(k, .96, H * .055) for k, _ in beira], [(0, 1 + i, 2 + i) for i in range(len(beira) - 1)] + [(0, len(beira), 1)], 'cabelo', 'porta'))
    out.append(cordel([arco(k, 1.06, H * .06) for k, _ in beira], H * .105, 'tinge2', 4, tuple(e), nome='labio'))
    b = c + e * H * .03 - w * H * .12; out.append(calota(H * .27, b, (1, .8, 1), eixo=tuple(e + w * .25), cor='joao', n=8, aneis=(50, 95), nome='dono')); out.append(solido([b + e * H * .46 - w * H * .02] + [b + e * H * .20 + u * (math.cos(R(a)) * H * .100) + w * (math.sin(R(a)) * H * .060 - H * .03) for a in (90, 210, 330)], [(0, 1, 2), (0, 2, 3), (0, 3, 1)], 'madeira2', 'bico'))
    for q in (-1, 1): p = b + e * H * .205 + u * (q * H * .125) + w * H * .085; out.append(leque(p, e + u * q * .4 + w * .3, H * .070, 'olho', 5, .5, .3, nome='olho')); out.append(cordel([p + u * (-q * H * .06) + w * H * .080 + e * H * .02, p + u * (q * H * .08) + w * H * .088 - e * H * .02], H * .028, 'cal', 3, tuple(e), nome='sobrancelha'))
    for az, z, g in ((44, .40, 20), (92, .28, -15), (110, .62, 60), (150, .40, 10), (-172, .66, 80), (-140, .26, -30), (-96, .52, 35), (-52, .30, -10), (-48, .74, 70), (40, .80, 120)): x, y, q = math.sin(R(az)), -math.cos(R(az)), np.interp(z, [x[1] for x in pr], [x[0] for x in pr]); out.append(leque(no_aro(x * q * 1.01, y * q * 1.01, z), dir_aro(x, y, .1 + max(0, z - .3) * 1.8), H * .15, 'palha', 4, .22, .10, giro=g, esc=(1.1, .30), nome='palhinha'))
    for az, z, l, g in ((62, .52, .36, 40), (74, .34, .30, -10), (-150, .50, .34, 30)): x, y = math.sin(R(az)), -math.cos(R(az)); a = no_aro(x * 1.05, y * 1.05, z); d = dir_aro(x, y, math.sin(R(g))); out.append(cordel([a, a + d * H * l], [H * .05, H * .028], 'amarelo', 3, ponta=True, nome='palha'))
    return out


def gorro_novelo():
    """Um novelo inteiro na cabeca, com as duas agulhas espetadas e o fio que escapou."""
    out = lata(H_((1.0, -.13), (1.13, -.12), (1.18, .02), (1.02, .12)), 14, M=ARO, cor=lambda i, j: 'tinge3' if j % 2 else 'tinge2', nome='barra'); c = no_aro(0, .02, .40); r = H * 1.16; m = 9
    q = Matrix.Translation(c) @ Matrix.Rotation(R(-38), 4, 'Y') @ Matrix.Rotation(R(-20), 4, 'X'); bola = lata([(math.sin(math.pi * i / m) * r * (1.03 if i % 2 else .975), -math.cos(math.pi * i / m) * r * .99) for i in range(m + 1)], 13, M=q, cor=lambda i, j: 'tinge2' if i % 2 else 'tinge', nome='novelo', suave=180)
    x = V(dir_aro(.80, -.42, .42)).normalized(); faixa = lata([(math.cos(R(a)) * r * k, math.sin(R(a)) * r * k) for a, k in ((-25, .94), (-17, 1.07), (-8.5, 1.02), (0, 1.08), (8.5, 1.02), (17, 1.07), (25, .94))], 14, M=Matrix.Translation(c) @ V((0, 0, 1)).rotation_difference(x).to_matrix().to_4x4(), cor=lambda i, j: 'tinge3' if i in (1, 3, 5) else 'tinge', nome='volta', suave=180)
    for p in bola + faixa:      # o fundo do novelo para na barra, sem ponta caindo na testa
        w = np.c_[p.v, np.ones(len(p.v))] @ DO_ARO.T; p = p.copia((w[p.t][:, :, 2] > H * .06).any(1)); w = np.c_[p.v, np.ones(len(p.v))] @ DO_ARO.T; b = w[:, 2] < H * .06; w[b, 2] = H * .06; w[b, :2] *= np.minimum(1, H * 1.05 / np.hypot(w[b, 0], w[b, 1]))[:, None]
        p.v = (w @ ARO.T)[:, :3]; p.cn = normais(p.v, p.t, 180); out.append(p)
    for a, b, k in (((-1.22, -1.02, .30), (.92, .10, 1.92), 'vermelho'), ((1.26, -.98, .36), (-.96, .16, 1.84), 'agua')): a, b = no_aro(*a), no_aro(*b); out.append(cordel([a, b], [H * .050, H * .062], 'palha', 4, ponta=True, nome='agulha')); out.append(calota(H * .15, b, eixo=tuple(b - a), cor=k, n=7, aneis=(55, 115), nome='cabeca'))
    out.append(cordel([no_aro(1.10, .10, .22), no_aro(1.24, .06, -.10), no_aro(1.12, -.02, -.38), no_aro(1.26, -.06, -.62)], H * .055, 'tinge', 3, ponta=True, nome='fio')); return out


# tronco
def camisa_florida():
    """Camisao solto de feira: reto embaixo, gola aberta e flor grauda grudada por todo lado."""
    f = .92; em = lambda z: np.interp(z, (-.015, .28, .41), (1.20, 1.14, 1.02)); out = lata(C_((1.10, -.035), (1.20, -.015), (1.14, .28), (1.02, .41), (.60, .50)), 14, (1, f, 1), nome='camisao')
    for a, z, r, c, g in ((-34, .100, .096, 'flor', 0), (33, .225, .090, 'cal', 20), (72, .050, .076, 'flor', 10), (-88, .215, .088, 'cal', 5), (150, .125, .094, 'cal', 0), (-148, .250, .090, 'flor', 25), (96, .265, .072, 'cal', 40), (-116, .055, .072, 'flor', 15)): out += florzinha(em_volta(a, z, em(z), f, .003), de_fora(a, .12, f), r, c, g)
    for a, z, g in ((-52, .270, 60), (28, .060, 120), (116, .150, 100), (-172, .090, 40), (176, .300, 130)): out.append(leque(em_volta(a, z, em(z), f, .001), de_fora(a, .1, f), .056, 'verde_folha', 4, .18, .05, giro=g, esc=(1.35, .72)))
    for s in (-1, 1): out += pano(lambda u, v, s=s: V((s * (.070 + .060 * u * s + .075 * v), -.268 + .115 * v + .02 * abs(u), .372 + .115 * v)), 1, 1, .022, 'tinge2', verso=False, nome='gola')
    return out + [leque(em_volta(0, z, em(z), f, .002), (0, -1, .1), .023, 'madeira', 5, .6) for z in (.04, .17, .30)]


def manga_larga(): return lata([(a_ * .95, -a_ * .84), (a_ * 1.26, 0), (a_ * 1.47, .120), (a_ * 1.47, .172), (a_ * 1.12, .180)], 8, cor=lambda i, j: 'tinge2' if i > 1 else 'tinge', nome='manga')


def colete_croche():
    """Colete do avo: quadradinhos de croche, camisa branca por baixo e gravata-borboleta."""
    cores = ('vermelho', 'amarelo', 'azul2', 'verde_claro'); f = PROF; cel = lambda i, j: cores[(j + (i > 2) * 2) % 4]
    out = lata(C_((0, .015), (.97, .020), (1.0, .150), (1.0, .240), (1.0, .258), (.965, .348), (.86, .43), (.46, .505)), 16, (1, f, 1), lambda i, j: cel(i, j) if i in (2, 4) else 'tinge3' if i == 3 else 'tinge', nome='colete', suave=80)
    for i, z, r in ((2, .195, 1.0), (4, .303, .984)):
        for j in range(16):
            if j in (11, 12) or (i + j) % 2: continue
            a = 360 / 16 * (j + .5) + 90; out.append(leque(em_volta(a, z, r * .985, f, .002), de_fora(a, 0, f), .048, 'cal', 4, .25, .02, giro=45, nome='ponto'))
    out += pano(lambda u, v: em_volta(u * (3 + 17 * v), .285 + .19 * v, np.interp(v, (0, .5, 1), (1.01, .92, .62)), f, -.002), 2, 2, .012, 'branco_pano', verso=False, nome='peitilho')
    for s in (-1, 1): out.append(cordel([em_volta(s * (2 + 20 * v), .265 + .21 * v, np.interp(v, (0, .5, 1), (1.02, .93, .66)), f, .004) for v in (0, .5, 1)], .026, 'tinge3', 4, (0, -1, 0), nome='decote'))
    c = em_volta(0, .440, .92)
    for s in (-1, 1): out.append(pena(c, c + V((s * .095, -.004, .004)), .095, 'vermelho', (0, -1, .3), .030, ((.0, .35), (.55, .9), (1., .95)), nome='gravata'))
    out.append(leque(c + V((0, -.020, .004)), (0, -1, .3), .022, 'vermelho', 5, .6)); return out + [leque(em_volta(0, z, 1.0, f, .003), (0, -1, 0), .021, 'madeira', 5, .6) for z in (.175, .235)]


NOVE = ((-32, .035, 'amarelo'), (32, .035, 'azul2'), (-31, .180, 'vermelho'), (31, .180, 'papel'), (-28, .312, 'papel'), (-92, .055, 'azul2'), (92, .055, 'vermelho'), (152, .10, 'amarelo'), (-152, .10, 'vermelho'))      # os nove bolsos do casaco do Lobo, cada um de um pano


def casaco_bolsos():
    """O casaco de estrada do Lobo, de gola felpuda e com nove bolsos contados. De um sai um broto, de outro sai o mapa."""
    f = .93; pr = ((1.30, -.06), (1.34, -.045), (1.24, .12), (1.19, .29), (1.09, .41), (.70, .51)); em = lambda z: np.interp(z, [q[1] for q in pr], [q[0] for q in pr])
    out = lata(C_((0, .02), *pr), 14, (1, f, 1), lambda i, j: 'tinge3' if i < 2 else 'tinge', nome='casaco')
    out += pano(lambda u, v: em_volta(3 + u * 5, -.050 + .43 * v, em(-.050 + .43 * v), f, .002), 1, 2, .014, 'tinge3', verso=False, nome='abertura')
    for a, z, c in NOVE: g = z < .3; out += bolso(em_volta(a, z, em(z), f, .002), de_fora(a, .06 if g else .25, f), .140 if g else .110, .124 if g else .092, .026, c, 'madeira')
    for z in (.06, .26): out.append(leque(em_volta(3, z, em(z), f, .018), (0, -1, .1), .027, 'ouro', 5, .6))
    out += lata(C_((.80, .425), (1.04, .425), (1.13, .490), (.76, .565)), 10, (1, .94, 1), 'cal', onda=lambda i, j: (1.03 if (i + j) % 2 else .97) if 0 < i < 4 else 1, nome='gola', suave=180)
    p = em_volta(-31, .240, em(.24), f, .012)
    for s in (-1, 1): out.append(leque(p + V((s * .036, 0, .036)), (s * .3, -1, .5), .046, 'verde_claro', 4, .25, .05, giro=90 - s * 40, esc=(1.35, .75)))
    return out + [leque(em_volta(31, .250, em(.25), f, .010), (.2, -1, .2), .062, 'cal', 4, .10, .10, giro=38, esc=(1, .8))]


def fantasia_onca():
    """Macacao de onca, com barriga clara, pinta e rabo."""
    f = .90; pr = ((.80, -.062), (1.10, -.02), (1.17, .10), (1.12, .26), (.98, .41), (.46, .505)); em = lambda z: np.interp(z, [q[1] for q in pr], [q[0] for q in pr])
    out = lata(C_((0, -.07), *pr), 14, (1, f, 1), nome='macacao'); out.append(mancha(em, f, 0, .175, 38, .165, 'cal', 12, .016, 'barriga'))
    for a, z, r, g in ((-58, .325, .062, 20), (57, .300, .064, 160), (-68, .150, .068, 250), (64, .085, .064, 100), (-102, .24, .062, 80), (104, .19, .066, 30), (140, .32, .068, 200), (-142, .33, .064, 15), (146, .10, .066, 140), (-146, .13, .068, 300)):
        c, e = em_volta(a, z, em(z), f, .002), de_fora(a, .1 if z < .35 else .5, f); u, w, _ = eixos(e, g); out.append(leque(c, e, r, 'cabelo', 7, .14, .04, giro=g, esc=(1.10, .88), nome='pinta')); out.append(leque(c + e * .007 + u * r * .42, e, r * .58, 'tinge3', 5, .10, .03, giro=g, esc=(1.1, .82), nome='pinta'))
    for a, z, r in ((-50, .415, .034), (44, .415, .036), (-104, .06, .036), (180, .27, .046), (112, .36, .032), (178, .40, .034)): out.append(leque(em_volta(a, z, em(z), f, .002), de_fora(a, .1 if z < .35 else .7, f), r, 'cabelo', 5, .22, .06, giro=a, esc=(1.15, .85), nome='pinta'))
    r = [V((0, CC * .86, .03)), V((.02, CC * 1.50, .015)), V((.17, CC * 1.95, .10)), V((.33, CC * 1.75, .30))]; out.append(cordel(r, [.062, .058, .056, .054], 'tinge', 5, (0, 0, 1), nome='rabo')); out.append(cordel([r[-1], r[-1] + V((.055, -.05, .085))], [.068, .060], 'cabelo', 5, (0, 0, 1), ponta=True, nome='ponta'))
    return out + lata(C_((.44, .49), (.66, .55), (.90, .49), (.80, .455)), 10, (1, .9, 1), 'cal', nome='gola', suave=180)


def vestido_leiteria(sentada=False):
    """Vestido da Mimosa: avental com a garrafa no bolso, sino no pescoco e a barra malhada como a dona."""
    cs, zs = (1.54, 1.50, 1.34, 1.0), (-.062, .012, .082, .135); em = lambda z: float(np.interp(z, zs, cs)); fu = lambda z: float(np.interp(z, (.05, .15), (.94, PROF)))
    out = lata(C_((.985, .13), (1.0, .28), (.89, .42), (.46, .505)), 13, (1, PROF, 1), nome='corpete')
    if sentada: out += lata(C_((0, -.06), (.80, -.056), (1.07, .03), (1.03, .12)), 14, (1, PROF, 1), nome='quadril')
    else:
        out += lata([(0, -.02), (CC * 1.44, -.052)] + [(CC * r, z) for r, z in zip(cs, zs)][:-1] + [(CC * .94, .138)], 18, (1, .94, 1), lambda i, j: 'cal' if i in (1, 2) else 'tinge', onda=lambda i, j: (1.015 if j % 2 else .985) if 0 < i < 4 else 1, nome='saia', suave=80)
        for a, z, r, g, l in ((-14, -.028, .034, 10, 1.4), (24, -.022, .036, 165, 1.4), (62, -.028, .036, 20, 1.5), (106, -.020, .034, 150, 1.4), (146, -.028, .036, 30, 1.4), (-168, -.022, .036, 10, 1.4), (-120, -.028, .036, 160, 1.5), (-62, -.022, .036, 25, 1.4)): out.append(leque(em_volta(a, z, em(z), .94, .006), de_fora(a, .08, .94), r, 'malhada', 6, .14, .06, giro=g, esc=(l, .85), nome='malha'))
    out += lata(C_((1.0, .108), (1.10, .132), (1.0, .166)), 12, (1, PROF, 1), 'cal', nome='cinto')
    out += pano(lambda u, v: em_volta(u * (34 - 8 * v), .150 + .245 * v, 1.035 - .075 * v * v, PROF), 2, 2, .016, 'cal', verso=False, nome='peito')
    if sentada: out += pano(lambda u, v: em_volta(u * (42 - 8 * v), .004 + .140 * v, float(np.interp(v, (0, .5, 1), (1.13, 1.14, 1.09))), PROF), 4, 2, .016, 'cal', nome='saiote', verso=False)
    else: out += pano(lambda u, v: em_volta(u * (44 - 10 * v), .034 + .110 * v, em(.034 + .110 * v) * 1.03 + .02, fu(.034 + .110 * v)), 4, 2, .016, 'cal', verso=False, nome='saiote')
    p, e = (em_volta(17, .080, 1.14, PROF, .018), de_fora(17)) if sentada else (em_volta(17, .105, 1.24, .92, .026), de_fora(17, .35)); out += bolso(p, e, .130, .100, .038, 'tinge2', None)
    if not sentada: out += lata([(.040, -.03), (.040, .062), (.020, .098), (.027, .124), (0, .128)], 6, M=Matrix.Translation(p + V((0, .004, .010))) @ Matrix.Rotation(R(10), 4, 'Y'), cor=lambda i, j: 'azul2' if i > 1 else 'papel', nome='garrafa')
    c = V((0, CC * PROF * 1.05, .140))
    for s in (-1, 1): out.append(pena(c, c + V((s * .150, .035, .050)), .115, 'cal', (0, 1, 0), .034, ((.0, .5), (.6, 1.), (1., .7)), nome='laco')); out.append(cordel([em_volta(s * 22, .385, .97, PROF), V((s * CC * .50, -CC * .08, .518)), V((s * CC * .42, CC * .78, .360)), V((s * CC * .26, CC * .90, .160))], .024, 'cal', 3, (0, 0, 1), .8, nome='alca'))
    g = V((0, -CC * .90, .375)); out += lata(C_((.50, .488), (.66, .505), (.56, .535)), 9, (1, .92, 1), 'vermelho', nome='fita'); out.append(leque(g + V((0, -.010, -.034)), (0, -.5, -1), .020, 'cabelo', 4, 1.1, nome='badalo'))
    out += lata([(.030, -.030), (.056, -.028), (.038, .010), (.030, .040), (0, .050)], 6, (1, .8, 1), M=Matrix.Translation(g) @ Matrix.Rotation(R(-14), 4, 'X'), cor='ouro', nome='sino'); return out


# pernas
def calca_oficina():
    """Calca de oficina, com cinto de couro, martelo de um lado e chave de boca do outro."""
    out = lata(C_((0, -.06), (.84, -.056), (1.075, .05), (1.05, .10)), 14, (1, PROF, 1), nome='quadril') + lata(C_((1.02, .080), (1.15, .092), (1.15, .155), (.98, .165)), 14, (1, PROF, 1), 'madeira', nome='cinto')
    out += bolso(em_volta(0, .122, 1.15, PROF, .004), (0, -1, 0), .092, .092, .018, 'ouro', None)
    for s in (-1, 1): out += bolso(em_volta(s * 86, .058, 1.06, PROF, .0), de_fora(s * 86, -.12), .150, .122, .060, 'madeira2', 'madeira')
    p = em_volta(-46, .055, 1.17, PROF, .024); out.append(fita([p + V((-.004, 0, .050)), p + V((.010, 0, -.140))], [.026, .030], nome='cabo', cor='palha', lado_n=4)); out += bolso(p + V((-.004, -.004, .062)), (-.55, -.8, 0), .165, .085, .040, 'metal', None)
    q = em_volta(46, .035, 1.17, PROF, .020); out.append(fita([q + V((0, 0, .050)), q + V((-.006, 0, -.115))], [.028, .026], nome='chave', cor='metal', lado_n=4)); out.append(aro(q + V((0, 0, .082)), (1, .5, 0), (0, 0, 1), .042, .023, 'metal', 6, 3))
    return out


def calca_sino(): return lata(C_((0, -.06), (.84, -.056), (1.075, .05), (1.055, .085), (1.13, .120), (.97, .162)), 14, (1, PROF, 1), lambda i, j: 'madeira2' if i > 2 else 'tinge', nome='quadril') + [leque(em_volta(0, .122, 1.115, PROF, .006), (0, -1, 0), .056, 'ouro', 8, .28, .1), leque(em_volta(0, .122, 1.115, PROF, .018), (0, -1, 0), .024, 'madeira', 5, .5, .1)]


def boca_sino(s):
    """A boca da calca fica no osso do pe: abre em arco na frente, para o bico do sapato, e arrasta atras."""
    def abre(v):
        x = v.copy(); k = np.clip((a_ * 2.45 - v[:, 2]) / (a_ * 1.6), 0, 1); d = v[:, 0] * s; r = np.hypot(v[:, 0], v[:, 1]) + 1e-9; fr = np.clip(-v[:, 1] / r, 0, 1) ** 2
        x[:, 0] = s * np.where(d > 0, d * (1 + .10 * k), d * (1 - .40 * k)); x[:, 1] = v[:, 1] * (1 + .06 * k) - a_ * .42 * k; x[:, 2] += fr * k * a_ * .72; return x
    c = lambda i, j: 'amarelo' if (j if s > 0 else 5 - j) % 11 in (0, 10) and i > 1 else 'tinge2' if i < 2 else 'tinge'
    out = lata([(a_ * 1.9, a_ * .66), (a_ * 2.25, a_ * .52), (a_ * 2.25, a_ * .74), (a_ * 2.02, a_ * 1.32), (a_ * 1.72, a_ * 1.95), (a_ * 1.34, a_ * 2.42), (a_ * 1.05, a_ * 2.62)], 11, cor=c, gira=0 if s > 0 else 180 - 5 * 360 / 11, forma=abre, nome='sino', suave=80)
    p = abre(np.array([[s * math.cos(R(24)) * a_ * 1.99, -math.sin(R(24)) * a_ * 1.99, a_ * 1.34]]))[0]; return out + florzinha(p, (s * .88, -.38, .42), a_ * .72, 'cal', 10)


def calca_brejo():
    """Calca de Sao Joao: xadrez, curta demais, amarrada com corda e com remendo de toda cor."""
    x = lambda i, j: ('madeira2' if j % 2 else 'palha') if i > 3 else ('tinge', 'tinge3', 'tinge4')[(j % 3 == 1) + (i == 2)]
    out = lata(C_((0, -.06), (.84, -.056), (1.08, .02), (1.09, .060), (1.06, .095), (1.15, .125), (.97, .160)), 15, (1, PROF, 1), x, nome='quadril')
    for a, z, c, g, l in ((-42, .035, 'vermelho', 8, .100), (140, .035, 'amarelo', -10, .110), (56, .045, 'azul2', 14, .086)): out += bolso(em_volta(a, z, 1.075, PROF, .002), de_fora(a, -.2), l, l * .9, .014, c, None, g)
    p = em_volta(14, .122, 1.13, PROF, .012)
    for d in ((-.032, -.012, -.105), (.038, -.012, -.085)): out.append(fita([p, p + V(d)], [.016, .020], nome='corda', cor='palha', lado_n=3))
    out.append(leque(p, (.2, -1, 0), .036, 'palha', 5, .8)); return out


def perna_brejo(): r = a_ * 1.31; return lata([(0, -a_ * 1.08), (a_ * .94, -a_ * .78), (a_ * 1.27, 0), (r, .100), (r + .012, .100), (r + .012, .135), (r * .715, .137)], 9, cor=lambda i, j: 'tinge2' if i > 3 else ('tinge', 'tinge3')[j % 3 == 1], nome='perna')


def petala(n=7, k=3, r=1.0, corte=.055):
    """Barra de flor: cada petala desce no meio e recolhe na emenda. Devolve (onda, forma) para uma volta de n x k colunas."""
    m = lambda a: np.abs(np.cos(a * n / 2)); return lambda v: v + np.stack([0 * v[:, 0], 0 * v[:, 0], -corte * m(np.arctan2(v[:, 1], v[:, 0])) * np.clip((np.hypot(v[:, 0], v[:, 1]) / CC - 1.0) / .5, 0, 1) * r], 1)


def saia_petala(sentada=False):
    """Uma flor de cabeca para baixo: sepala verde na cintura e oito petalas grossas, uma por cima da outra."""
    out = lata(C_((1.02, .085), (1.13, .115), (.97, .158)), 14, (1, PROF, 1), 'verde_folha', nome='cos')
    if sentada: return out + lata(C_((0, -.06), (.84, -.056), (1.085, .055), (1.06, .10)), 14, (1, PROF, 1), nome='quadril')
    out += lata([(0, -.02), (CC * 1.40, -.040), (CC * .98, .100)], 10, (1, .94, 1), 'tinge3', nome='forro', suave=80)
    for q in range(8): a = R(45 * q + 22.5); d = V((math.cos(a), math.sin(a) * .93, 0)); n = V((math.cos(a) * .55, math.sin(a) * .55, .85)); out.append(pena(d * CC * .98 + V((0, 0, .105)), d * CC * 1.66 + V((0, 0, -.070 - .008 * (q % 2))), .290, 'tinge' if q % 2 else 'tinge2', n, .030 + .014 * (q % 2), ((.0, .60), (.55, 1.), (.86, .86), (1., .50)), nome='petala'))
    for q in range(7): a = R(360 / 7 * (q + .5)); d = V((math.cos(a), math.sin(a) * .9, 0)); out.append(leque(d * CC * 1.20 + V((0, 0, .098)), d + V((0, 0, .9)), .070, 'verde_folha', 4, .22, .10, giro=90, esc=(1.25, .62), nome='sepala'))
    return out


def perna_petala(): return lata([(0, -.110), (a_ * 1.0, -.085), (a_ * 1.42, -.055), (.215, .02), (.262, .085), (.264, .138), (.21, .118), (a_ * .9, .100)], 12, (1, .98, 1), lambda i, j: 'tinge2' if i > 4 else 'tinge', onda=lambda i, j: 1 if i < 3 or i > 5 else 1.06 if j % 3 == 0 else .95, nome='petala', suave=80)


# pes
def no_peito(az, el, k=1.):
    """Ponto e normal em cima do cabedal: az a partir do bico, el para cima, em graus."""
    d = V((math.sin(R(az)) * math.cos(R(el)), -math.cos(R(az)) * math.cos(R(el)), math.sin(R(el)))); e = V((1, 1.5, .85)); return V((0, -a_ * .55, a_ * 1.02)) + V([d[i] * e[i] * a_ * 1.35 * k for i in range(3)]), V([d[i] / e[i] for i in range(3)]).normalized()


def biqueira(cor, abre=36, k=1.07, n=10): return calota(a_ * 1.35 * k, (0, -a_ * .55, a_ * 1.02), (1, 1.5, .85), eixo=(0, -1, -.05), cor=cor, n=n, aneis=(abre,), nome='biqueira')


def bota_biqueira(s):
    """Bota do ferreiro: bico de ferro e cano virado, com cinta e fivela."""
    out = [sola(1.04, .046, n=10), peito(), biqueira('metal')] + lata([(a_ * 1.20, a_ * 1.2), (a_ * 1.50, a_ * 1.58), (a_ * 1.55, a_ * 2.27), (a_ * 1.20, a_ * 2.35)], 9, (.97, 1.03, 1), 'tinge2', nome='cano')
    out += lata([(a_ * 1.40, a_ * 1.68), (a_ * 1.65, a_ * 1.87), (a_ * 1.40, a_ * 2.06)], 9, (.97, 1.03, 1), 'madeira2', nome='cinta'); return out + bolso((s * a_ * .92, -a_ * 1.30, a_ * 1.87), (s * .58, -.82, .05), a_ * .72, a_ * .62, .020, 'ouro', None)


def peito(n=9, aneis=6): return bola_lisa(a_ * 1.35, (0, -a_ * .55, a_ * 1.02), (1, 1.5, .85), nome='cabedal', n=n, aneis=aneis, eixo=1)


def chinelo():
    """O pe fica a mostra em cima da sola grossa, com a tira em V."""
    so = sola(1.10, .044, 'tinge', 11); v = so.v.copy(); v[:, 2] += np.clip((v[:, 1] / a_ - .5) / .8, 0, 1) * .019; so.v = v; so.cn = normais(so.v, so.t, 62); out = [so]      # o calcanhar sobe um tico, para nao enterrar quando senta
    for s in (-1, 1): out.append(cordel([V((0, -a_ * 1.74, a_ * 1.00)), V((s * a_ * .46, -a_ * 1.30, a_ * 1.36)), V((s * a_ * .92, -a_ * .74, a_ * 1.18)), V((s * a_ * 1.26, -a_ * .18, a_ * .30))], [a_ * .20, a_ * .26, a_ * .26, a_ * .22], 'verde_folha', 3, (s * .5, -.3, 1), .8, nome='tira'))
    return out + florzinha(V((0, -a_ * 1.70, a_ * 1.13)), (0, -.70, .70), a_ * .54, 'flor')


def tenis_asinha(s):
    """Tenis de quem entrega carta correndo: sola alta, bico de borracha, pinta de galinha-d'angola e asa no tornozelo."""
    out = [sola(1.05, .066, 'cal', 9), peito(), biqueira('cal', 34, 1.065, 9)] + lata([(a_ * .98, a_ * 1.52), (a_ * 1.18, a_ * 1.72), (a_ * .96, a_ * 2.0)], 8, cor='tinge2', nome='cano')
    out += bolso((0, -a_ * 1.28, a_ * 2.10), (0, -.32, 1), a_ * .95, a_ * .42, .016, 'cal', None)
    for az, el in ((s * 58, 34), (s * 92, 36), (s * 74, 8)): p, e = no_peito(az, el); out.append(leque(p, e, a_ * .26, 'cal', 4, .15, .05))
    c = V((s * a_ * 1.0, a_ * .0, a_ * 1.45))
    for dx, dy, dz, l in ((1.35, .30, 1.45, .84), (1.65, .62, .70, .78), (1.35, .85, .0, .66)): out.append(pena(c, c + V((s * dx, dy, dz)) * a_, a_ * l, 'cal', (s * .3, -1, .2), a_ * .18, ((.0, .6), (.60, 1.), (1., .52)), nome='asa'))
    return out


def pantufa():
    """Pantufa gorda com a cara da Preguica no bico."""
    c, e = (0, -a_ * .62, a_ * 1.02), (1.13, 1.58, .95); q = a_ * 1.35; cara = lambda x, z, abre, cor, k, n=6: calota(q * k, c, e, eixo=(x, -1, z), cor=cor, n=n, aneis=abre, nome='cara')
    out = [sola(1.06, .034, 'papel2', 10), bola_lisa(q, c, e, nome='cabedal', n=10, aneis=6, eixo=1)] + lata([(a_ * 1.2, a_ * 1.42), (a_ * 1.56, a_ * 1.62), (a_ * 1.62, a_ * 1.98), (a_ * 1.2, a_ * 2.22)], 10, (.97, 1.02, 1), 'cal', onda=lambda i, j: (1.04 if (i + j) % 2 else .97) if i in (1, 2) else 1, nome='pelo', suave=180)
    out.append(cara(0, .60, (32,), 'cal', 1.06, 10))
    for s in (-1, 1): out.append(cara(s * .32, .62, (12,), 'madeira', 1.085)); out.append(cara(s * .28, .64, (6,), 'olho', 1.105, 5))
    return out + [cara(0, .34, (8,), 'cabelo', 1.105, 5)]


# extra. O que vai no tronco cresce com a `folga` da roupa de baixo (casaco e capa de chuva sao largos)
def avental(sentada=False):
    """Avental de padaria, com babado e laco nas costas. Sentado, o pano deita no colo."""
    f = .92; out = pano(lambda u, v: em_volta(u * (31 - 6 * v), .165 + .255 * v, 1.09 - .06 * v, f), 2, 2, .018, verso=False, nome='peito') + lata(C_((1.15, .140), (1.24, .166), (1.05, .200)), 10, (1, f, 1), 'vermelho', nome='faixa')
    if sentada: out += pano(lambda u, v: V((u * CC * (1.12 - .06 * v), np.interp(v, (0, .5, 1), (-.385, -.368, -.28)), np.interp(v, (0, .5, 1), (.100, .172, .182)) - .03 * u * u)), 4, 2, .016, lambda i, j: 'vermelho' if j == 0 else 'tinge', nome='colo')
    else: out += pano(lambda u, v: em_volta(u * 88, np.interp(v, (0, .34, .67, 1), (-.058, -.020, .050, .152)), np.interp(v, (0, .34, .67, 1), (1.68, 1.64, 1.52, 1.12)) * (1 + .025 * math.cos(u * 3.5 * math.pi) * (1 - v)), f), 7, 3, .016, lambda i, j: 'vermelho' if j == 0 else 'tinge', verso=(0, 6), nome='saiote')
    c = V((0, CC * 1.12, .165))
    for s in (-1, 1): out.append(pena(c, c + V((s * .175, .03, .065)), .135, 'vermelho', (0, 1, 0), .040, nome='laco')); out.append(pena(c, c + V((s * .080, .045, -.185)), .072, 'vermelho', (0, 1, 0), .014, ((.0, .5), (1., 1.)), nome='ponta')); out.append(cordel([em_volta(s * 23, .405, 1.05, f), V((s * CC * .50, -CC * .05, .528)), V((s * CC * .40, CC * .90, .340)), V((s * CC * .30, CC * 1.02, .185))], .028, 'vermelho', 3, (0, 0, 1), .8, nome='alca'))
    out.append(leque(c + V((0, .04, .004)), (0, 1, 0), .040, 'vermelho', 5, .7)); p = em_volta(0, .300, 1.05, f, .020); out.append(leque(p, (0, -1, .1), .066, 'madeira2', 6, .30, .05, esc=(1.35, .80), nome='pao'))
    return out + [leque(p + V((x, -.018, .004)), (0, -1, .1), .034, 'papel', 3, .12, .05, giro=62, esc=(1, .30)) for x in (-.038, .008)]


def casco_jabuti():
    """Mochila de casco: placas altas com o miolo amarelo, como as costas do Vo Tome."""
    c, e = V((0, CC * .62, .205)), V((.335, .225, .315)); q = lambda az, el, k=1.: c + V((math.sin(R(el)) * math.cos(R(az)) * e.x * k, math.cos(R(el)) * e.y * k, math.sin(R(el)) * math.sin(R(az)) * e.z * k)); nn = lambda az, el: V((math.sin(R(el)) * math.cos(R(az)) / e.x, math.cos(R(el)) / e.y, math.sin(R(el)) * math.sin(R(az)) / e.z)).normalized()
    out = [calota(1, c, e, eixo=(0, 1, 0), cor='tinge3', n=12, aneis=(42, 82), nome='casco')]; M = Matrix.Translation(c) @ Matrix.Rotation(R(-90), 4, 'X') @ Matrix.Diagonal(V((e.x, e.z, 1, 1)))
    out += lata([(.90, -.030), (1.13, .000), (1.11, .055), (.92, .085)], 12, cor=lambda i, j: 'tinge2' if j % 2 else 'tinge', M=M, nome='beira'); out += escama(q(0, 0), (0, 1, 0), .128, .030, 'tinge', 'ouro', 6, 0, .42)
    for k in range(6): az = 60 * k + 30; out += escama(q(az, 50, .995), nn(az, 50), .108, .026, 'tinge', 'ouro', 5, az, .42)
    for s in (-1, 1): out.append(cordel([V((s * CC * .50, CC * .62, .46)), V((s * CC * .56, -CC * .12, .515)), V((s * CC * .62, -CC * .86, .33)), V((s * CC * .84, -CC * .70, .17)), V((s * CC * 1.0, -CC * .05, .10))], .044, 'madeira', 4, (0, -1, .4), .55, nome='alca'))
    return out


def cesta_ovos():
    """Mochila de balaio com os ovos do dia, forrada de pano, e um pintinho que nasceu no caminho."""
    M = Matrix.Translation((0, CC * 1.24, .075)) @ Matrix.Rotation(R(-7), 4, 'X') @ Matrix.Diagonal(V((1.14, .84, 1, 1)))
    out = lata([(0, .0), (.150, .0), (.200, .085), (.215, .165), (.210, .225)], 10, M=M, cor=lambda i, j: 'madeira2' if i == 0 or (i + j) % 2 else 'palha', nome='balaio')
    out += lata([(.244, .165), (.240, .262), (.165, .236), (0, .225)], 10, M=M, cor=lambda i, j: 'palha' if i == 2 else 'tinge', forma=lambda v: v - np.stack([0 * v[:, 0], 0 * v[:, 0], np.where((v[:, 2] < .18) & (np.arange(len(v)) % 2 == 0), .045, 0)], 1), nome='pano')
    for x, y, z, r, k in ((-.115, .045, .270, .068, 'papel'), (.120, .050, .268, .070, 'cal'), (.085, -.080, .275, .064, 'papel2'), (-.075, -.080, .272, .064, 'cal')): out.append(calota(r, M @ V((x, y, z)), (1, 1, 1.28), eixo=(x * 2, y * 2 + .1, 1), cor=k, n=6, aneis=(45, 100), nome='ovo'))
    p = M @ V((.004, .075, .300)); out.append(calota(.070, p, eixo=(0, .5, 1), cor='amarelo', n=6, aneis=(50, 105), nome='pinto')); out.append(solido([p + V(x) for x in ((0, .108, .012), (-.022, .062, .012), (.022, .062, .012), (0, .060, .038))], [(0, 1, 3), (0, 3, 2), (0, 2, 1)], 'laranja', 'bico'))
    for s in (-1, 1):
        out.append(leque(p + V((s * .034, .056, .034)), (s * .5, 1, .5), .014, 'olho', 4, .5, nome='olho'))
        out.append(cordel([V((s * CC * .50, CC * .90, .300)), V((s * CC * .52, CC * .40, .490)), V((s * CC * .56, -CC * .12, .515)), V((s * CC * .62, -CC * .86, .33)), V((s * CC * .84, -CC * .70, .17)), V((s * CC * 1.0, -CC * .05, .10))], .044, 'tinge2', 3, (0, -1, .4), .55, nome='alca'))
    return out


def colar_semente():
    """Semente grauda que o Lobo achou no caminho, uma de cada, e uma folha no meio."""
    cor = ('tinge', 'cal', 'cabelo', 'tinge', 'amarelo', 'tinge', 'cabelo', 'cal', 'tinge'); out = []
    for k, c in enumerate(cor): t = -1 + 2 * k / 8; q = t * t; out.append(calota(.050 if k % 2 else .060, V((t * CC * .90, -CC * (1.03 - .56 * q), .275 + .195 * q)), (1, 1, 1), eixo=de_fora(t * 60, .15), cor=c, n=8, aneis=(48, 100), nome='semente'))
    p = V((0, -CC * 1.09, .190)); return out + [pena(p + V((0, 0, .035)), p + V((0, -.004, -.120)), .110, 'verde_folha', (0, -1, 0), .026, bico=True, nome='folha')]


def capa_guara():
    """Capa curta com as cores do Lobo-guara: laranja, juba escura e barra preta."""
    v, r, h = (0, .16, .58, 1), (1.72, 1.62, 1.22, .74), (-.068, .012, .290, .490); f = lambda u, k: em_volta(180 + u * 106, np.interp(k, v, h), np.interp(k, v, r) * (1 + .045 * math.cos(u * 4 * math.pi) * (1 - k)), .94)
    out = pano(lambda u, k: f(u, v[round(k * 3)]), 8, 3, .034, lambda i, j: 'cabelo' if j == 0 else 'tinge', nome='capa')
    out += lata(C_((.70, .44), (1.02, .43), (1.14, .485), (1.02, .55), (.70, .56)), 14, (1, .93, 1), 'cabelo', onda=lambda i, j: (1.04 if (i + j) % 2 else .96) if 0 < i < 4 else 1, nome='juba', suave=180)
    p = V((0, -CC * 1.08, .47)); return out + [leque(p, (0, -1, .1), .052, 'ouro', 5, .30, .1, .55, 90, nome='broche')]


def asas_arara():
    """Asa de teatro, em penas de massa: azul por fora, amarelo por cima, vermelho no ombro."""
    out = []
    for s in (-1, 1):
        o = V((s * CC * .30, CC * .92, .330)); n = V((s * -.30, 1, .10)); d = lambda g: V((s * math.cos(R(g)), .28 * math.cos(R(g)), math.sin(R(g))))
        for g, l, w in ((46, .60, .200), (15, .62, .205), (-18, .50, .185)): out.append(pena(o + d(g) * .10, o + d(g) * l, w, 'tinge', n, .026))
        for g, l, w in ((30, .36, .175), (-5, .35, .170)): out.append(pena(o + d(g) * .02, o + d(g) * l, w, 'amarelo', n, .052))
        out.append(leque(o + V((s * .03, .045, 0)), n, .085, 'vermelho', 8, .45, .2, nome='ombro'))
    return out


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
    # as que os vizinhos ensinam. A ordem aqui e a da tabela: a cor de fabrica de quem ja jogava nao muda
    'calca_oficina': ('pernas', 'tronco', [QUA, PER], '#5E7D96', [TRO(calca_oficina)] + nos_dois('perna', perna_calca(a_ * 1.24, a_ * 1.21, .21, barra=.012, n=9)), 575, None),
    'bota_biqueira': ('pes', 'pe_E', [PES], '#A2452F', dos_lados('pe', bota_biqueira), 474, assentar),
    'capacete_tatu': ('cabeca', 'chapeu', [], '#C98650', CHAP(capacete_tatu), 494, None),
    'chinelo': ('pes', 'pe_E', [], '#F7C331', PE(chinelo), 232, None),
    'camisa_florida': ('tronco', 'tronco', [TOD], '#F08B3C', [TRO(camisa_florida)] + nos_dois('braco', manga_larga), 455, None),
    'chapeu_feira': ('cabeca', 'chapeu', [], '#D9417E', CHAP(chapeu_feira), 494, None),
    'colete_croche': ('tronco', 'tronco', [TOD, BRA], '#B9763A', [TRO(colete_croche)] + nos_dois('braco', manga(RX, a_ * .99, .26, 7, cor='branco_pano')) + nos_dois('antebraco', punho(a_ * 1.06, 0, .160, 7, cor='branco_pano', gordo=.012)), 654, None),
    'calca_sino': ('pernas', 'tronco', [QUA, PER], '#2C8C86', [TRO(calca_sino)] + nos_dois('perna', perna_calca(a_ * 1.23, a_ * 1.08, .20, n=8)) + dos_lados('pe', boca_sino), 575, None),
    'casco_jabuti': ('extra', 'tronco', [], '#A8702F', [('tronco', casco_jabuti)], 284, None),
    'colar_semente': ('extra', 'tronco', [], '#C8472F', [('tronco', colar_semente)], 284, None),
    'casaco_bolsos': ('tronco', 'tronco', [TOD, BRA], '#7F9150', [TRO(casaco_bolsos)] + nos_dois('braco', manga(a_ * 1.16, a_ * 1.14, .26, 7)) + nos_dois('antebraco', punho(a_ * 1.18, .0, .130, 7, cor=lambda i, j: 'tinge3' if i > 2 else 'tinge', gordo=.016)), 654, None),
    'capa_guara': ('extra', 'tronco', [], '#DB6A2C', [('tronco', capa_guara)], 284, None),
    'avental': ('extra', 'tronco', [], '#FBF0DC', [('tronco', avental)], 284, None),
    'tenis_asinha': ('pes', 'pe_E', [PES], '#4663A8', dos_lados('pe', tenis_asinha), 474, assentar),
    'saia_petala': ('pernas', 'tronco', [QUA], '#EC5F92', [TRO(saia_petala)] + nos_dois('perna', calcola('tinge2', 'tinge3', 7)), 452, None),
    'asas_arara': ('extra', 'tronco', [], '#2F7FD0', [('tronco', asas_arara)], 284, None),
    'boina': ('cabeca', 'chapeu', [], '#5B62C4', CHAP(boina), 494, None),
    'calca_brejo': ('pernas', 'tronco', [QUA], '#6DAA3F', [TRO(calca_brejo)] + nos_dois('perna', lambda: perna_brejo()), 452, None),
    'pantufa': ('pes', 'pe_E', [PES], '#B98F62', PE(pantufa), 474, assentar),
    'fantasia_onca': ('tronco', 'tronco', [TOD, BRA, QUA, PER], '#EBA23A', [TRO(fantasia_onca)] + nos_dois('braco', manga(a_ * 1.14, a_ * 1.12, .26, 7)) + nos_dois('antebraco', punho(a_ * 1.16, .0, .150, 7, gordo=.010)) + nos_dois('perna', perna_calca(a_ * 1.30, a_ * 1.27, .20, barra=.012, n=8)), 900, None),
    # as dos quatro que chegaram depois
    'capacete_forno': ('cabeca', 'chapeu', [], '#D9964F', CHAP(capacete_forno), 494, None),
    'cesta_ovos': ('extra', 'tronco', [], '#2FA5A0', [('tronco', cesta_ovos)], 284, None),
    'vestido_leiteria': ('tronco', 'tronco', [TOD, QUA], '#6C7FD8', [TRO(vestido_leiteria)] + nos_dois('braco', manga(a_ * 1.26, a_ * 1.24, .09, 7, punho=-.006, cor_punho='cal')) + nos_dois('perna', calcola('cal', 'cal', 7)), 900, None),
    'gorro_novelo': ('cabeca', 'chapeu', [], '#B8537F', CHAP(gorro_novelo), 494, None),
}
SENTADA = {      # id: pedacos da versao para quem senta ou agacha (mesmo limite e ajuste)
    'saia': [('tronco', saia, True)] + nos_dois('perna', sino()),
    'vestido': [('tronco', vestido, True)] + nos_dois('braco', manga(a_ * 1.22, a_ * 1.24, .09, punho=-.006, cor_punho='branco_pano')) + nos_dois('perna', sino(barra='branco_pano')),
    'saia_petala': [('tronco', saia_petala, True)] + nos_dois('perna', perna_petala),
    'avental': [('tronco', avental, True)],
    'vestido_leiteria': [('tronco', vestido_leiteria, True)] + nos_dois('braco', manga(a_ * 1.26, a_ * 1.24, .09, 7, punho=-.006, cor_punho='cal')) + nos_dois('perna', sino(barra='cal')),
}
# escala por osso, no eixo da Godot (y = ao longo do osso). O `corpo` leva tudo junto: bracos, pernas, roupa e ferramenta; a cabeca desfaz a parte dela.
CORPOS = dict(
    normal={},
    baixinho=dict(corpo=(.90, .84, .90), cabeca=(1.10, 1.18, 1.10)),
    comprido=dict(corpo=(.97, 1.14, .97), tronco=(.94, 1, .94), cabeca=(1.10, .878, 1.10), braco_E=(.94, 1, .94), braco_D=(.94, 1, .94), perna_E=(.94, 1, .94), perna_D=(.94, 1, .94)),
    fofo=dict(corpo=(1.08, .97, 1.08), tronco=(1.14, 1, 1.20), cabeca=(.86, 1.05, .82), braco_E=(1.12, 1, 1.12), braco_D=(1.12, 1, 1.12), perna_E=(1.10, 1, 1.10), perna_D=(1.10, 1, 1.10)))
# quanto o osso do chapeu cresce para lenco, coroa e tiara assentarem em cada cabelo inteiro (os que cobrem usam o cabelo amassado)
CHAPEU_NO_CABELO = dict(raspado=.96, curto=1.0, cacheado=1.10, black=1.22, trancas=1.0, coque=1.0, comprido=1.0, rabo=1.0)


# o que uma roupa conta para a outra: quanto o extra das costas e do peito cresce por cima de casaco largo, quem tem cano alto e quem tem barra rodada
FOLGA = {'capa_chuva': 1.24, 'camisa_florida': 1.15, 'casaco_bolsos': 1.22, 'fantasia_onca': 1.13, 'calca_oficina': 1.15}
FOTO = {'casco_jabuti': 'costas', 'asas_arara': 'costas', 'capa_guara': 'costas', 'avental': 'peito', 'colar_semente': 'peito', 'cesta_ovos': 'costas'}      # de onde a tela de roupa olha, quando nao e do jeito da vaga
POR_BAIXO = {'calca_oficina': .84, 'jardineira': .84}; CINTURA = ('avental',); CANO = ('galocha', 'bota_biqueira'); RODADA = ('saia', 'vestido', 'saia_petala', 'vestido_leiteria')


def ficha(i):
    f = dict(parte=ROUPAS[i][0], osso=ROUPAS[i][1], esconde=ROUPAS[i][2], natural=ROUPAS[i][3])
    if i in FOLGA: f['folga'] = FOLGA[i]
    if i in FOTO: f['foto'] = FOTO[i]
    if i in POR_BAIXO: f['por_baixo'] = POR_BAIXO[i]
    if i in CINTURA: f['cintura'] = True
    if i in CANO: f['cano'] = True
    if i in RODADA: f['rodada'] = True
    return f


def modelo_roupa(i, sentada=False): return peca(SENTADA[i] if sentada else ROUPAS[i][4], ROUPAS[i][5], corte=ROUPAS[i][6], minimo=5)


def principal():
    comecar(); cores_novas(); B.E.cores.update(uva='#7A4B9E', joao='#8E4A2B', malhada='#6B3E27'); Q.minimo = 6; Q.bisel = 1; anim = todas_as_poses(); arq = Arquivo('Roupas', repouso(anim[0][1][0])); so = os.environ.get('SO', '').split(',') if os.environ.get('SO') else None
    corpo = [q for ps in corpo_modelado().values() for q in arq.no_lugar(ps)]
    for i in ROUPAS: arq.malha('Roupa_' + i, modelo_roupa(i), corpo)
    for i in SENTADA: arq.malha(f'Roupa_{i}_sentada', modelo_roupa(i, True), corpo)
    arq.salvar('roupas.glb')
    j = dict(roupas={i: ficha(i) for i in ROUPAS}, corpos=CORPOS, chapeu_no_cabelo=CHAPEU_NO_CABELO,
             animacoes={f.__name__: dict(poses=len(ps), laco=f.__name__ in LACOS, na_mao=NA_MAO.get(f.__name__, ''), boca_aberta=f.__name__ in BOCA_ABERTA, sentada=f.__name__ in AGACHADOS) for f, (_, ps) in zip(GESTOS, anim)})
    with open(os.path.join(SAIDA, 'roupas.json'), 'w') as f: json.dump(j, f, indent=1, ensure_ascii=False); f.write('\n')
    return arq.tab


if __name__ == '__main__': principal()
