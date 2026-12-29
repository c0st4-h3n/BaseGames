"""As nove plantas novas em todas as idades, a colheita de cada uma e a planta seca (plantas.glb).

Tudo nasce na altura de plantar (a base da planta e z = 0 e o jogo sobe 10 cm) e cabe em 1 m2 com qualquer giro,
porque a roca gira cada pe ate 75 graus. Por isso fruta, cacho e raiz aparecem em mais de um lado.
Uso: python plantas.py [--saida PASTA] [Nome Nome*]      (com nomes, gera so essas pecas: use outra pasta)
"""
import os, sys
import numpy as np
from massa import *
import massa, glb
from fazenda import soltar, CORES as CORES_FAZENDA

UMIDA = .70         # um fio de brilho: tomate, uva e morango parecem molhados
CORES = dict(CORES_FAZENDA, estaca='#C08A55', estaca2='#9A6A40', corda='#F3E3BE',
             tomate='#C4120F', tomate_luz='#EE3A20', tomate2='#F28A2E', tomate_verde='#A9C94A', tomate_folha='#4C9A3E', tomate_folha2='#62B04A', flor_amarela='#FFD23F',
             abx='#F6B02C', abx2='#D97F1C', abx_folha='#6FA98A', abx_folha2='#8BC09A', abx_coroa='#4FA35C', abx_rosa='#E8607A', abx_roxo='#8C5BB8',
             mel='#2C7A3F', mel2='#B5DB6C', mel_folha='#66AE5C', mel_folha2='#82C46E', polpa='#DE2A2E', casca='#EAF2C4', semente_preta='#3A2622',
             gir='#FFC219', gir2='#F59D16', gir_miolo='#7A4726', gir_miolo2='#4E2C1C', gir_folha='#5DA844', gir_folha2='#72BB50',
             bat='#A8396F', bat2='#7C2A58', bat_folha='#54A84E', bat_folha2='#6FBE5A', bat_nova='#9A5A8C', bat_rama='#8E4A72', bat_polpa='#F6D9A0', bat_flor='#D9A3E0', bat_flor2='#8E4FA8',
             uva='#5B2C9A', uva2='#7A45BC', uva_verde='#94BE3C', uva_folha='#6FB33C', uva_folha2='#8CC64C', tronco='#8A5A3C',
             trigo='#FBCB45', trigo2='#DE9A28', trigo_palha='#E6C065', trigo_folha='#A9BF4E',
             cen='#F6801E', cen2='#DB6413', cen_folha='#4FAE4C', cen_folha2='#6CC45A',
             mor='#BE0A26', mor_luz='#E8322E', mor2='#FFDD8E', mor_folha='#3E9650', mor_folha2='#55AC5E', mor_verde='#CFE08A', petala_branca='#FFFBF2',
             murcha='#A98F4E', murcha2='#8A6E40')


def cor(n): return np.array(B.rgb(B.E.cores[n])[:3])
def polar(r, az, z=0.): return V((r * math.cos(R(az)), r * math.sin(R(az)), z))      # az 270 = frente


def M_(pos, az=0, sobe=0, rola=0, k=1.):
    """Encaixe: o +X local aponta para `az` e levanta `sobe` graus; +Z local e a face de cima."""
    return Matrix.Translation(pos) @ Matrix.Rotation(R(az), 4, 'Z') @ Matrix.Rotation(R(-sobe), 4, 'Y') @ Matrix.Rotation(R(rola), 4, 'X') @ Matrix.Scale(k, 4)


def misto(a, b, k): return cor(a) * (1 - k) + cor(b) * k


def degrade(p, cores_):
    """Cor por vertice em vez de por triangulo: e o que deixa a fruta redonda com pouca malha. Entra no fim, em `pintar`."""
    p.vc = np.asarray(cores_, float); p.cor = np.ones_like(p.cor); return p


def pintar(m, ps):
    """Multiplica o degrade de cada pedaco na malha pronta, achando o vertice pela posicao e pelo UV."""
    chave = lambda a, u: [tuple(x) for x in np.round(np.concatenate([a, u], 1), 4)]; tab = {}
    for p in ps:
        if getattr(p, 'vc', None) is not None: tab.update(zip(chave(p.v[p.t].reshape(-1, 3), p.uv.reshape(-1, 2)), p.vc[p.t].reshape(-1, 3)))
    for k, x in enumerate(chave(m['pos'], m['uv'])):
        if x in tab: m['cor'][k, :3] = np.clip(m['cor'][k, :3] * tab[x], 0, 1)
    return m


def pedaco(v, t, c, nome='x', i=0, suave=180, alfa=None, cn=None, tons=None):
    """Malha feita a mao. `tons` = cor de cada triangulo (nomes)."""
    v, t = np.asarray([tuple(x) for x in v], float), np.asarray(t, int); p = Prim(v, t, c, nome, i, suave, cn=normais(v, t, suave) if cn is None else cn, alfa=alfa)
    if tons: tab = {n: cor(n) for n in set(tons)}; p.cor = np.array([tab[n] for n in tons])
    return p


# ------------------------------------------------------------------ pedacos de planta
# contorno de folha: (nervura, beirada, meia largura), de 0 a 1 ao longo do comprimento
CORACAO = [(0, -.03, .12), (.10, -.17, .56), (.28, .10, 1), (.55, .48, .78), (.80, .78, .34), (1, 1, 0)]
PARREIRA = [(0, -.02, .16), (.10, -.18, .70), (.26, .14, .74), (.44, .40, 1), (.62, .60, .62), (.80, .80, .40), (1, 1, 0)]
RECORTADA = [(0, 0, .14), (.18, .10, .88), (.31, .31, .30), (.50, .47, 1), (.64, .66, .30), (.82, .84, .44), (1, 1, 0)]
MELANCIA = [(0, 0, .22), (.16, .06, .84), (.30, .30, .42), (.46, .40, 1), (.60, .62, .42), (.80, .80, .60), (1, 1, 0)]
PENA = [(0, 0, .14), (.28, .28, .16), (.36, .48, 1), (.50, .50, .24), (.58, .72, .94), (.72, .72, .24), (.82, .94, .60), (1.08, 1.08, 0)]
LAMINA = [(0, 0, .74), (.34, .34, 1), (.70, .70, .66), (1, 1, 0)]
OVAL = [(0, 0, .22), (.24, .20, .86), (.56, .56, 1), (.84, .88, .58), (1, 1, 0)]
PETALA_CURTA = [(0, 0, .55), (.55, .55, 1), (1, 1, 0)]
PETALA = [(0, 0, .40), (.45, .45, 1), (.82, .84, .72), (1, 1, 0)]


def folha(forma, M, comp, larg, c, esp=.032, cai=.0, dobra=.0, nome='folha', i=0, gorda=False, veia=None, fundo=True):
    """Folha gordinha: beirada fina, almofada em cima, vinco no meio (`gorda` faz o vinco de dedo). larg = meia largura."""
    v, t, vc = [], [], []; an = []; ca, cv = cor(c), cor(veia or c); topo = max(x[2] for x in forma) * larg
    z = lambda u, w: -cai * u * u * comp + dobra * abs(w)
    def p(u, w, h):          # escura na base, clara na ponta e na beirada
        v.append(M @ V((u * comp, w, z(u, w) + h))); k = min(1, abs(w) / topo); vc.append((ca + (cv - ca) * .62 * (1 - k) ** 2 if veia else ca) * (.74 + .30 * max(0, u) + .10 * k)); return len(v) - 1
    for um, ub, w in forma:
        if w == 0: q = p(um, 0, 0); an.append((q, q, q, q, q, q)); continue
        w *= larg; a, b = p(ub, -w, 0), p(ub, w, 0)
        e, d = (p(um * .7 + ub * .3, -w * .56, esp), p(um * .7 + ub * .3, w * .56, esp)) if gorda else (a, b)
        an.append((a, e, p(um, 0, esp * (.45 if gorda else .9)), d, b, p(um, 0, -esp * .5)))
    def quad(a, b, c_, d):      # a, b na estacao de tras; c_, d na da frente
        for x in ((a, b, c_), (a, c_, d)):
            if len(set(x)) == 3: t.append(x)
    for A_, B_ in zip(an, an[1:]):
        for k in range(4):
            if A_[k] != A_[k + 1] or B_[k] != B_[k + 1]: quad(A_[k + 1], A_[k], B_[k], B_[k + 1])
        if fundo: quad(A_[0], A_[5], B_[5], B_[0]); quad(A_[5], A_[4], B_[4], B_[5])
    A_ = an[0]
    if not fundo: pass
    elif A_[0] != A_[1]: quad(A_[0], A_[1], A_[2], A_[5]); quad(A_[2], A_[3], A_[4], A_[5])
    else: t += [(A_[0], A_[2], A_[5]), (A_[2], A_[4], A_[5])]
    return degrade(pedaco(v, t, c, nome, i), vc)


def haste(pts, r1, r2=None, n=4, c='verde_folha', nome='haste', i=0, ponta=False):
    """Rolinho fino, sem tampa (as pontas ficam enterradas em outra peca); `ponta` fecha em bico."""
    P_ = [V(p) for p in pts]; r2 = r1 if r2 is None else r2; k = len(P_); v, t = [], []; lado = None
    for j, p in enumerate(P_):
        d = (P_[min(j + 1, k - 1)] - P_[max(j - 1, 0)]).normalized(); lado = lado or (V((1, 0, 0)) if abs(d.x) < .8 else V((0, 1, 0)))
        lado = (lado - d * lado.dot(d)).normalized(); o = d.cross(lado); r = r1 + (r2 - r1) * j / (k - 1); v += [p + (lado * math.cos(a) + o * math.sin(a)) * r for a in np.arange(n) * 2 * math.pi / n]
    for j in range(k - 1):
        for q in range(n): a, b = j * n + q, j * n + (q + 1) % n; t += [(a, b, b + n), (a, b + n, a + n)]
    if ponta: v.append(P_[-1] + (P_[-1] - P_[-2]).normalized() * r2 * 1.2); t += [((k - 1) * n + q, (k - 1) * n + (q + 1) % n, len(v) - 1) for q in range(n)]
    return pedaco(v, t, c, nome, i)


def conta(pos, r, c, n=6, aneis=2, ate=180, eixo=(0, 0, 1), esc=(1, 1, 1), alfa=None, nome='conta', i=0, giro=0., M=None, perfil=None, luz=None):
    """Bola lisa com pouca malha: a normal vem da conta certa, nao dos triangulos. `ate` < 180 abre embaixo (o resto esta escondido).
    `perfil(x)` engorda ou afina ao longo do eixo (x de 1 em cima a -1 embaixo)."""
    Q_ = V((0, 0, 1)).rotation_difference(V(eixo).normalized()).to_matrix(); E = Matrix.Diagonal(V(esc)); v, nn, t = [], [], []
    def por(f, a):
        d = V((math.sin(f) * math.cos(a), math.sin(f) * math.sin(a), math.cos(f))); k = perfil(d.z) if perfil else 1; g = V((d.x * k, d.y * k, d.z)); v.append(Q_ @ (E @ g) * r)
        nn.append((Q_ @ V((d.x / esc[0], d.y / esc[1], d.z / esc[2]))).normalized())
    fecha = ate >= 180; ts = [math.pi * j / (aneis + 1) for j in range(1, aneis + 1)] if fecha else [R(ate) * j / aneis for j in range(1, aneis + 1)]; por(0, 0)
    for j, f in enumerate(ts): [por(f, giro + 2 * math.pi * (q + .5 * (j % 2)) / n) for q in range(n)]
    for q in range(n): t.append((0, 1 + q, 1 + (q + 1) % n))
    for j in range(len(ts) - 1):
        a, b = 1 + j * n, 1 + (j + 1) * n
        for q in range(n):
            k = (q + 1) % n
            if j % 2 == 0: t += [(a + q, b + q, a + k), (a + k, b + q, b + k)]
            else: t += [(a + q, b + q, b + k), (a + q, b + k, a + k)]
    if fecha: por(math.pi, 0); a = 1 + (len(ts) - 1) * n; t += [(a + q, len(v) - 1, a + (q + 1) % n) for q in range(n)]
    v = [V(x) + V(pos) for x in v]; nn = np.array([tuple(x) for x in nn])
    if perfil: p = pedaco(v, t, c, nome, i, alfa=alfa)
    else: p = pedaco(v, t, c, nome, i, alfa=alfa, cn=nn[np.array(t)])
    if luz: degrade(p, [misto(c, luz, max(0, x[2]) ** 1.5) * (.80 + .20 * min(1, x[2] + 1)) for x in nn])
    return p.mover(M) if M else p


def estrela(M, r, c, n=5, alto=.02, cai=.35, dentro=.36, nome='calice', i=0):
    """Calice: estrela de pontas caidas, colada em cima da fruta."""
    v = [M @ V((0, 0, alto))]
    for k in range(2 * n): a = math.pi * k / n; q = r * (1 if k % 2 == 0 else dentro); v.append(M @ V((q * math.cos(a), q * math.sin(a), alto * .75 - cai * q * q / r)))
    return pedaco(v, [(0, 1 + k, 1 + (k + 1) % (2 * n)) for k in range(2 * n)], c, nome, i)


def florzinha(pos, r, c, miolo, M=None, n=5, sobe=20, i=0, alfa_miolo=None):
    """Flor aberta de petalas gordas."""
    M = (M or Matrix()) @ Matrix.Translation(pos); ps = []
    for k in range(n):
        a = 2 * math.pi * k / n; d, l = V((math.cos(a), math.sin(a), 0)), V((-math.sin(a), math.cos(a), 0)); m = d * r * .60; q = [m + (d * math.cos(b) * .50 + l * math.sin(b) * .46 * (5 / n) ** .6) * r for b in np.arange(6) * math.pi / 3]
        ps.append(pedaco([M @ (x + V((0, 0, (x.length / r) ** 2 * r * math.tan(R(sobe)) * .6))) for x in q] + [M @ (m + V((0, 0, r * .26)))], [(k_, (k_ + 1) % 6, 6) for k_ in range(6)], c, 'petala', i * 10 + k, alfa=FOSCA))
    ps.append(conta((0, 0, r * .10), r * .30, miolo, n=6, aneis=2, ate=95, M=M, nome='miolo_flor')); return ps


# ------------------------------------------------------------------ tomate
def tomate_(pos, r, c='tomate', giro=0., n=7, i=0, aneis=3, talo=True, inclina=(0, 0)):
    M = Matrix.Translation(pos) @ Matrix.Rotation(R(inclina[0]), 4, 'X') @ Matrix.Rotation(R(inclina[1]), 4, 'Y') @ Matrix.Rotation(R(giro), 4, 'Z')
    return [conta((0, 0, 0), r, c, n=n, aneis=aneis, esc=(1.04, 1.04, .88), alfa=UMIDA, nome='tomate', i=i, M=M, luz=c.replace('tomate2', 'gir').replace('tomate_verde', 'uva_verde') if c != 'tomate' else 'tomate_luz')] + ([estrela(M @ Matrix.Translation((0, 0, r * .82)), r * .80, 'tomate_folha', alto=r * .16, cai=.40, i=i)] if talo else [])


def tutor(h, x=0., y=.03, r=.034):
    """Estaca de madeira com a ponta arredondada."""
    return [haste([(x, y, -.02), (x + .012, y, h * .5), (x, y, h)], r, r * .92, n=5, c='estaca', nome='estaca', ponta=True)]


def laco(z, x=0., y=.0, r=.058):
    """Barbante que prende o pe na estaca."""
    return pedaco([(x + r * math.cos(a), y + r * math.sin(a), z + h) for h in (-.018, .018) for a in np.arange(6) * math.pi / 3], [q for k in range(6) for j in [(k + 1) % 6] for q in ((k, j, 6 + j), (k, 6 + j, 6 + k))], 'corda', 'laco')


def tomate_medio():
    ps = tutor(.78) + [haste([(.03, -.03, -.02), (-.02, -.03, .22), (.03, -.02, .45), (0, -.01, .62)], .030, .018, c='tomate_folha', nome='talo'), laco(.40, y=.01)]
    for k, z in enumerate((.10, .20, .31, .42, .52)): ps.append(folha(RECORTADA, M_((0, -.01, z), 200 + k * 137, 30 - k * 2), .34 - k * .028, .150 - k * .010, 'tomate_folha' if k % 2 else 'tomate_folha2', cai=.62, dobra=.18, i=k))
    ps.append(folha(RECORTADA, M_((0, -.01, .60), 285, 62), .18, .085, 'tomate_folha2', cai=.4, i=9))
    for k, (az, r, z) in enumerate(((250, .20, .40), (30, .18, .50))): ps += florzinha((0, 0, 0), .062, 'flor_amarela', 'gir2', M_(polar(r, az, z), az, 0) @ Matrix.Rotation(R(38), 4, 'Y'), i=k)
    ps += tomate_((-.10, -.20, .24), .066, 'tomate_verde', i=1, n=6) + tomate_((.21, .02, .29), .058, 'tomate_verde', i=2, n=6); soltar(ps, 'tomate')


def tomate():
    ps = tutor(1.06) + [haste([(.03, -.03, -.02), (-.03, -.03, .26), (.03, -.02, .54), (-.01, -.01, .86)], .034, .020, c='tomate_folha', nome='talo'), laco(.42, y=.01), laco(.78, y=.01)]
    for k, (z, az) in enumerate(((.10, 330), (.16, 200), (.34, 65), (.42, 175), (.55, 320), (.66, 100), (.74, 215), (.84, 345))): ps.append(folha(RECORTADA, M_((0, 0, z), az, 32 - k), .40 - k * .022, .165 - k * .008, 'tomate_folha' if k % 2 else 'tomate_folha2', cai=.60, dobra=.18, i=k))
    ps.append(folha(RECORTADA, M_((0, 0, .85), 268, 64), .20, .090, 'tomate_folha2', cai=.4, i=9))
    for k, (az, r, z, t, c) in enumerate(((262, .235, .235, .105, 'tomate'), (300, .235, .375, .098, 'tomate'), (232, .215, .50, .092, 'tomate'), (283, .175, .635, .080, 'tomate2'), (20, .225, .285, .098, 'tomate'), (150, .225, .315, .100, 'tomate'), (88, .190, .56, .092, 'tomate'))):
        ps += tomate_(polar(r, az, z), t, c, giro=k * 40, i=k, inclina=(12 * math.sin(R(-az)), 12 * math.cos(R(az))))
    soltar(ps, 'tomate')


def colhido_tomate():
    """Um tomatao com gomos leves e o calice aberto."""
    n = 15; v = [(0, 0, .108)]; aneis = [(.070, .132), (.140, .108), (.186, .030), (.180, -.050), (.118, -.118)]; t = []
    for r, z in aneis: v += [(r * (1 + .050 * math.cos(3 * a * 5 / 3)) * math.cos(a), r * (1 + .050 * math.cos(5 * a)) * math.sin(a), z) for a in np.arange(n) * 2 * math.pi / n]
    v.append((0, 0, -.132)); u = len(v) - 1; k = len(aneis)
    for i in range(n):
        j = (i + 1) % n; t += [(0, 1 + i, 1 + j), (u, 1 + (k - 1) * n + j, 1 + (k - 1) * n + i)]
        for q in range(k - 1): a, b = 1 + q * n, 1 + (q + 1) * n; t += [(a + i, b + i, b + j), (a + i, b + j, a + j)]
    ps = [degrade(pedaco(v, t, 'tomate', 'tomate', alfa=UMIDA), [misto('tomate', 'tomate_luz', max(0, x[2] / .13) ** 1.5) * (.82 + .18 * min(1, (x[2] + .13) / .13)) for x in v]), estrela(Matrix.Translation((0, 0, .116)) @ Matrix.Rotation(.3, 4, 'Z'), .165, 'tomate_folha2', n=6, alto=.034, cai=.06, dentro=.36), haste([(0, 0, .12), (.012, -.008, .175), (.045, -.02, .205)], .021, .024, n=5, c='tomate_folha', ponta=True)]
    soltar(ps, 'tomate')


# ------------------------------------------------------------------ abacaxi
def fruto_abacaxi(M, r, h, n=8, linhas=5, c1='abx', c2='abx2', i=0):
    """Barril de losangos estufados: cada olho e um botao de massa, claro no meio e queimado na beirada."""
    J = linhas; perf = lambda u: r * (.70 + .30 * math.sin(math.pi * (.16 + .74 * u))) * (1 if u < .98 else .80); v, t = [], []; at = lambda j, q, k=1.: M @ V((perf(j / J) * k * math.cos(q), perf(j / J) * k * math.sin(q), h * j / J)); passo = 2 * math.pi / n
    for j in range(J + 1): v += [at(j, (q + .5 * (j % 2)) * passo) for q in range(n)]
    vc = [cor(c2) * (.72 + .30 * j / J) for j in range(J + 1) for _ in range(n)]; e = lambda j, q: j * n + q % n
    for j in range(J + 1):
        for q in range(n):
            a, b = e(j, q), e(j, q + 1); d = q + (j % 2)      # coluna do vertice de cima e de baixo
            if 0 < j < J:
                v.append(at(j, (q + .5 + .5 * (j % 2)) * passo, 1.19)); vc.append(cor(c1) * (.92 + .16 * j / J)); m = len(v) - 1; cima, baixo = e(j + 1, d), e(j - 1, d); t += [(a, m, cima), (m, b, cima), (a, baixo, m), (baixo, b, m)]
            elif j == 0: t.append((a, b, e(1, d)))
            else: t.append((b, a, e(J - 1, d)))
    v += [M @ V((0, 0, h * 1.03)), M @ V((0, 0, -h * .03))]; vc += [cor(c1), cor(c2) * .7]; u = len(v) - 2; t += [(e(J, q), e(J, q + 1), u) for q in range(n)] + [(e(0, q + 1), e(0, q), u + 1) for q in range(n)]
    return degrade(pedaco(v, t, c1, 'abacaxi', i), vc)


def coroa(M, r, comp, n=8, i=0, c='abx_coroa', c2='abx_folha2'):
    """Tufo de folhas pontudas: roda de fora aberta, roda de dentro em pe."""
    ps = [folha(LAMINA, M @ M_(polar(r * .55, k * 360 / n, 0), k * 360 / n, 48), comp * .86, .050 * comp / .26, c, esp=.026, cai=.55, dobra=.35, nome='coroa', i=k) for k in range(n)]
    return ps + [folha(LAMINA, M @ M_(polar(r * .2, k * 120 + 25, .02), k * 120 + 25, 74), comp, .052 * comp / .26, c2, esp=.026, cai=.18, dobra=.35, nome='coroa', i=20 + k) for k in range(3)]


def roseta(rodas, esp=.034):
    """Folhas de espada em roda. rodas = [(quantas, comeco, sobe, comprimento, meia largura, cai, cor)]."""
    ps = []
    for w, (n, az0, sobe, comp, larg, cai, c) in enumerate(rodas):
        for k in range(n): az = az0 + k * 360 / n; ps.append(folha(LAMINA, M_(polar(.045, az, .01 + .03 * w), az, sobe + 5 * math.sin(k * 2.4 + w)), comp * (1 + .06 * math.cos(k * 3.1 + w)), larg, c, esp=esp, cai=cai, dobra=.42, i=w * 20 + k))
    return ps


def broto_abacaxi():
    soltar(roseta([(6, 10, 38, .30, .048, .55, 'abx_folha'), (3, 40, 68, .30, .046, .20, 'abx_folha2')]), 'abacaxi')


def abacaxi_medio():
    """A roseta cheia, com a flor vermelha nascendo no meio."""
    ps = roseta([(7, 15, 32, .45, .056, .60, 'abx_folha'), (6, 40, 54, .44, .054, .42, 'abx_folha2')]); M = Matrix.Translation((0, 0, .14)); ps.append(fruto_abacaxi(M, .078, .20, n=6, linhas=3, c1='abx_rosa', c2='abx_roxo'))
    ps += [folha(LAMINA, M @ M_(polar(.02, k * 90 + 20, .19), k * 90 + 20, 62), .13, .034, 'abx_rosa', esp=.024, cai=.2, dobra=.3, nome='coroa', i=k) for k in range(4)]; soltar(ps, 'abacaxi')


def abacaxi():
    ps = roseta([(8, 0, 26, .47, .058, .52, 'abx_folha'), (6, 26, 44, .44, .056, .46, 'abx_folha2')]); ps.append(haste([(0, 0, 0), (0, 0, .24)], .050, .055, n=5, c='abx_folha'))
    M = Matrix.Translation((0, 0, .20)) @ Matrix.Rotation(R(4), 4, 'X'); ps.append(fruto_abacaxi(M, .170, .36, n=8, linhas=5)); ps += coroa(M @ Matrix.Translation((0, 0, .345)), .080, .27, n=7); soltar(ps, 'abacaxi')


def colhido_abacaxi():
    M = Matrix.Rotation(R(-14), 4, 'Y') @ Matrix.Rotation(R(-22), 4, 'X'); soltar([fruto_abacaxi(M @ Matrix.Translation((0, 0, -.2)), .145, .29, n=8, linhas=4)] + coroa(M @ Matrix.Translation((0, 0, .08)), .070, .20, n=6), 'abacaxi')


# ------------------------------------------------------------------ melancia
def fruta_melancia(M, r, meio, n=16, m=7, i=0, listra=.40):
    """Melancia deitada em X, com listra clara em ziguezague de ponta a ponta."""
    v, t, tons = [M @ V((meio, 0, 0))], [], []; q2 = n // 2; angs = [2 * math.pi * (k // 2 + (1 - listra if k % 2 else 0)) / q2 for k in range(n)]
    for j in range(1, m):
        f = math.pi * j / m; zz = (.16 if j % 2 else -.16) * 2 * math.pi / n
        for k, a in enumerate(angs): a += zz * (1 if k % 2 else .6); v.append(M @ V((meio * math.cos(f), r * math.sin(f) ** .82 * math.cos(a), r * math.sin(f) ** .82 * math.sin(a))))
    v.append(M @ V((-meio, 0, 0))); u = len(v) - 1
    for k in range(n):
        j = (k + 1) % n; c = 'mel2' if k % 2 else 'mel'; t += [(0, 1 + k, 1 + j), (u, 1 + (m - 2) * n + j, 1 + (m - 2) * n + k)]; tons += [c, c]
        for q in range(m - 2): a, b = 1 + q * n, 1 + (q + 1) * n; t += [(a + k, b + k, b + j), (a + k, b + j, a + j)]; tons += [c, c]
    return pedaco(v, t, 'mel', 'melancia', i, tons=tons, alfa=.8)


def gavinha(pos, az, r=.055, voltas=1.6, c='mel_folha2', n=9):
    """Molinha que a rama usa para se agarrar."""
    M = M_(pos, az); return haste([M @ V((r * 2.0 * k / n + r * .85 * math.sin(voltas * 2 * math.pi * k / n), r * .85 * (1 - math.cos(voltas * 2 * math.pi * k / n)), .03 + .09 * k / n)) for k in range(n + 1)], .013, .009, n=3, c=c, nome='gavinha', ponta=True)


def ramas(caminhos, folhas, c='mel_folha', c2='mel_folha2', forma=MELANCIA, crama=None, larg=.52, esp=.032, dobra=.10, veia=None):
    """Ramas no chao e folhas ao longo delas. folhas = [(x, y, z, az, sobe, comprimento)]."""
    ps = [haste(p, .024, .015, n=4, c=crama or c, nome='rama', i=k) for k, p in enumerate(caminhos)]
    return ps + [folha(forma, M_((x, y, z), az, s), k, k * larg, c if i % 2 else c2, cai=.35, dobra=dobra, i=i, esp=esp, veia=veia) for i, (x, y, z, az, s, k) in enumerate(folhas)]


def broto_melancia():
    """Duas folhinhas gordas e a primeira folha recortada em pe."""
    ps = [haste([(0, 0, -.02), (0, 0, .11)], .026, .022, n=5, c='mel_folha2')]
    for k, (az, s) in enumerate(((198, 20), (-14, 16))): ps.append(folha(OVAL, M_((0, 0, .10), az, s), .25, .105, 'mel_folha2', esp=.05, cai=.3, i=k, gorda=True, veia='mel2'))
    ps += [folha(RECORTADA, M_((0, .01, .11), 92, 58), .25, .125, 'mel_folha', cai=.3, dobra=.2, i=3), folha(RECORTADA, M_((0, -.01, .11), 262, 34), .17, .080, 'mel_folha', cai=.4, dobra=.2, i=4)]; soltar(ps, 'melancia')


CAMINHOS = [[(0, 0, .02), (-.14, -.05, .05), (-.28, -.16, .03), (-.38, -.28, .02)], [(0, 0, .02), (.15, .04, .05), (.28, .16, .03), (.40, .24, .02)], [(0, 0, .02), (.08, -.14, .05), (.20, -.26, .03), (.33, -.32, .02)], [(0, 0, .02), (-.07, .13, .05), (-.20, .24, .03), (-.31, .33, .02)]]


def melancia_media():
    ps = ramas(CAMINHOS, [(0, 0, .06, 250, 52, .22), (-.02, .02, .07, 75, 55, .24), (-.20, -.10, .05, 170, 26, .25), (-.35, -.26, .03, 250, 22, .20), (.20, .09, .05, 20, 28, .24), (.12, -.18, .05, 300, 26, .25), (.28, .18, .04, 80, 26, .24), (-.13, .18, .05, 125, 28, .27)]); ps.append(gavinha((.32, -.32, .02), -30)); soltar(ps, 'melancia')


def melancia_flor():
    """As ramas fecharam o canteiro: tres flores amarelas e uma melancinha do tamanho de um ovo."""
    ps = ramas(CAMINHOS, [(-.02, .03, .07, 80, 50, .24), (-.20, -.08, .05, 165, 26, .28), (-.33, -.25, .03, 235, 20, .21), (.19, -.24, .05, 325, 24, .26), (.27, .18, .04, 60, 26, .27), (-.13, .17, .05, 130, 28, .28)])
    for k, (x, y, z, az) in enumerate(((-.12, -.24, .19, 250), (.32, .02, .20, 340))): ps.append(haste([(x * .7, y * .7, .04), (x, y, z)], .014, n=3, c='mel_folha2')); ps += florzinha((0, 0, 0), .092, 'flor_amarela', 'gir2', M_((x, y, z), az) @ Matrix.Rotation(R(30), 4, 'Y'), i=k)
    ps.append(fruta_melancia(M_((.09, -.10, .085), 25), .082, .110, n=12, m=4)); soltar(ps, 'melancia')


def melancia():
    ps = [fruta_melancia(M_((.02, -.03, .205), 14, 3), .225, .315, n=18, m=8), haste([(-.28, -.08, .24), (-.36, -.03, .27), (-.38, .08, .16), (-.28, .20, .04)], .024, .018, n=5, c='mel_folha2', nome='cabinho')]
    ps += ramas([[(-.28, .20, .04), (-.05, .30, .05), (.20, .31, .04), (.38, .22, .02)], [(-.28, .20, .03), (-.39, .02, .04), (-.40, -.18, .03), (-.28, -.34, .02)]], [(.18, .27, .06, 65, 40, .25), (-.12, .27, .06, 110, 42, .27), (-.33, .18, .06, 150, 34, .22), (.33, .20, .05, 5, 26, .23), (-.36, -.12, .05, 205, 24, .23), (-.24, -.31, .03, 262, 14, .22), (.22, -.30, .03, 300, 18, .24)])
    ps.append(haste([(-.28, -.34, .02), (0, -.33, .03), (.24, -.30, .03)], .016, n=3, c='mel_folha')); ps.append(gavinha((.33, -.17, .02), -12)); ps += florzinha((0, 0, 0), .075, 'flor_amarela', 'gir2', M_((.41, .03, .14), 330) @ Matrix.Rotation(R(24), 4, 'Y')); soltar(ps, 'melancia')


def colhido_melancia():
    """Meia melancia com a polpa vermelha virada para cima e para a frente: e o que da agua na boca."""
    M = Matrix.Rotation(R(50), 4, 'X'); r, n, m = .200, 18, 4; v, t, tons = [], [], []; ang = [2 * math.pi * (k // 2 + (.60 if k % 2 else 0)) / (n // 2) for k in range(n)]      # local: corte em z = 0, casca para -z
    v.append(V((0, 0, -r * .94)))
    for j in range(1, m + 1): f = math.pi / 2 * j / m; v += [V((r * math.sin(f) * math.cos(a + (.05 if j % 2 else -.05)), r * math.sin(f) * math.sin(a + (.05 if j % 2 else -.05)), -r * .94 * math.cos(f))) for a in ang]
    for k in range(n):
        q = (k + 1) % n; c = 'mel2' if k % 2 else 'mel'; t.append((0, 1 + q, 1 + k)); tons.append(c)
        for j in range(m - 1): a, b = 1 + j * n, 1 + (j + 1) * n; t += [(a + k, a + q, b + q), (a + k, b + q, b + k)]; tons += [c, c]
    casca = pedaco(v, t, 'mel', 'casca', tons=tons, alfa=.8).mover(np.array(M)); n = 18; an = lambda ra, z: [V((ra * math.cos(a), ra * math.sin(a), z)) for a in np.arange(n) * 2 * math.pi / n]; v = an(r, 0) + an(r * .955, .012) + an(r * .84, .010) + [V((0, 0, .022))]; t, tons = [], []
    for k in range(n):
        q = (k + 1) % n; t += [(k, q, n + q), (k, n + q, n + k), (n + k, n + q, 2 * n + q), (n + k, 2 * n + q, 2 * n + k), (2 * n + k, 2 * n + q, 3 * n)]; tons += ['mel', 'mel', 'casca', 'casca', 'polpa']
    corte = pedaco(v, t, 'polpa', 'corte', tons=tons, suave=60, alfa=UMIDA); polpa = [x for k, x in enumerate(t) if tons[k] == 'polpa']
    ps = [casca, corte.copia(np.array([x != 'polpa' for x in tons])).mover(np.array(M)), degrade(pedaco(v, polpa, 'polpa', 'polpa', suave=60, alfa=UMIDA), [cor('polpa') * (.86 if k == 3 * n else 1) + (0 if k == 3 * n else .025) for k in range(len(v))]).mover(np.array(M))]
    for k in range(7):
        a, d = R(k * 360 / 7 + 12), .098 + .010 * (k % 2); c = V((d * math.cos(a), d * math.sin(a), .014)); u, w = V((math.cos(a), math.sin(a), 0)), V((-math.sin(a), math.cos(a), 0)); ps.append(pedaco([M @ (c + x) for x in (u * .024, w * .012, u * -.018, w * -.012)] + [M @ (c + V((0, 0, .012)))], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], 'semente_preta', 'semente', k, alfa=.5))
    soltar(ps, 'melancia')


# ------------------------------------------------------------------ girassol
def cara_de_girassol(M, r, n=13, atras=True, i=0, forma=PETALA):
    """Duas rodas de petalas gordas em volta do miolo estufado. +Z local = para onde a flor olha."""
    ps = [folha(forma, M @ M_(polar(r * .46, k * 360 / n, 0), k * 360 / n, 4 + 5 * (k % 2)), r * .62, r * .175, 'gir', esp=r * .11, cai=.22, nome='petala', i=k) for k in range(n)]
    ps += [folha(PETALA_CURTA, M @ M_(polar(r * .40, (k + .5) * 360 / n, r * .055), (k + .5) * 360 / n, 24), r * .42, r * .14, 'gir2', esp=r * .09, cai=.2, nome='petala', i=20 + k, fundo=False) for k in range(n)]
    v = [M @ V((0, 0, r * .13))]; t, tons = [], []; an = [(.20, .150), (.37, .175), (.50, .10), (.52, -.04)]; q = 12      # rosquinha escura com o miolo mais claro
    for a, z in an: v += [M @ V((r * a * math.cos(b), r * a * math.sin(b), r * z)) for b in np.arange(q) * 2 * math.pi / q]
    for k in range(q):
        j = (k + 1) % q; t.append((0, 1 + k, 1 + j)); tons.append('gir_miolo')
        for w in range(len(an) - 1): a, b = 1 + w * q, 1 + (w + 1) * q; t += [(a + k, b + k, b + j), (a + k, b + j, a + j)]; tons += ['gir_miolo' if w == 0 else 'gir_miolo2'] * 2
    ps.append(pedaco(v, t, 'gir_miolo', 'miolo', tons=tons))
    if atras: ps.append(conta((0, 0, -r * .02), r * .44, 'gir_folha', n=7, aneis=2, ate=92, eixo=(0, 0, -1), esc=(1, 1, .5), M=M, nome='costas'))
    return ps


def girassol():
    """A cara olha para cima e para a frente: de qualquer giro da roca a camera ve a flor inteira."""
    ps = [haste([(0, .03, -.02), (.02, .05, .32), (0, .05, .56), (0, -.02, .76)], .042, .032, n=5, c='gir_folha', nome='caule')]
    for k, (z, az, s, c) in enumerate(((.12, 205, 24, .34), (.17, 335, 26, .34), (.32, 92, 30, .33), (.42, 190, 30, .29), (.48, 350, 30, .28))): ps.append(folha(CORACAO, M_(V((0, .04, z)) + polar(.09, az), az, s), c, c * .46, 'gir_folha' if k % 2 else 'gir_folha2', cai=.55, dobra=.10, i=k, gorda=True)); ps.append(haste([V((0, .04, z - .02)), V((0, .04, z)) + polar(.11, az, .01)], .017, n=3, c='gir_folha'))
    ps += cara_de_girassol(Matrix.Translation((0, -.06, .80)) @ Matrix.Rotation(R(36), 4, 'X'), .305); soltar(ps, 'girassol')


def colhido_girassol():
    M = Matrix.Rotation(R(40), 4, 'X'); ps = cara_de_girassol(M, .225, n=11, forma=PETALA_CURTA); ps.append(haste([M @ V((0, 0, -.05)), M @ V((0, -.03, -.13)), M @ V((.02, -.10, -.21))], .026, .024, n=5, c='gir_folha', ponta=True)); ps.append(folha(CORACAO, M_(M @ V((.0, -.02, -.12)), 160, 10), .18, .08, 'gir_folha2', cai=.4, i=3)); soltar(ps, 'girassol')


# ------------------------------------------------------------------ batata-doce
def raiz(M, r, comp, n=8, i=0):
    """Fuso gordo e torto deitado em X, com o rabinho fino e escuro na ponta."""
    perf = [(-.50, .30, .74), (-.36, .80, .96), (-.10, 1.0, 1.08), (.16, .86, 1.0), (.36, .46, .84)]; v, t, vc = [M @ V((-.56 * comp, 0, 0))], [], [cor('bat2')]; torto = lambda u: V((0, .20 * r * math.sin(u * 5), .25 * r * math.sin(u * 3 + 1)))
    for j, (u, k, luz) in enumerate(perf): v += [M @ (V((u * comp, r * k * math.cos(a), r * k * math.sin(a) * .92)) + torto(u)) for a in (np.arange(n) + .5 * (j % 2)) * 2 * math.pi / n]; vc += [cor('bat') * luz] * n
    v.append(M @ (V((.60 * comp, 0, 0)) + torto(.6))); vc.append(cor('bat2')); u = len(v) - 1; k = len(perf)
    for q in range(n):
        j = (q + 1) % n; t += [(0, 1 + j, 1 + q), (u, 1 + (k - 1) * n + q, 1 + (k - 1) * n + j)]
        for w in range(k - 1): a, b = 1 + w * n, 1 + (w + 1) * n; t += [(a + q, a + j, b + q), (a + j, b + j, b + q)] if w % 2 == 0 else [(a + q, a + j, b + j), (a + q, b + j, b + q)]
    return degrade(pedaco(v, t, 'bat', 'raiz', i), vc)


def batata_doce_media():
    """Rama rasteira de folha em coracao, com a florzinha lilas."""
    cam = [[(0, 0, .02), (-.16, -.06, .06), (-.36, -.18, .02)], [(0, 0, .02), (.18, -.10, .06), (.36, -.20, .02)], [(0, 0, .02), (.05, .17, .06), (.18, .36, .02)], [(0, 0, .02), (-.10, .14, .05), (-.30, .28, .02)]]
    ps = ramas(cam, [(0, -.02, .10, 262, 48, .22), (.02, .02, .10, 40, 50, .22), (-.03, .01, .10, 155, 50, .22), (-.19, -.09, .07, 235, 26, .21), (-.34, -.16, .05, 180, 20, .17), (.19, -.12, .07, 300, 26, .21), (.35, -.18, .05, 10, 20, .16), (.08, .22, .07, 65, 28, .21), (-.20, .22, .06, 130, 26, .21)], 'bat_folha', 'bat_folha2', CORACAO, 'bat_rama', .60, .034, .04)
    for k, (x, y, z, az) in enumerate(((.06, -.20, .20, 275), (-.12, .08, .27, 120))): ps.append(haste([(x * .5, y * .5, .05), (x, y, z)], .013, n=3, c='bat_rama')); ps += florzinha((0, 0, 0), .070, 'bat_flor', 'bat_flor2', M_((x, y, z), az) @ Matrix.Rotation(R(30), 4, 'Y'), i=k, sobe=34)
    soltar(ps, 'batata')


def batata_doce():
    """Tres batatas roxas furando a terra em volta do pe."""
    ps = [raiz(M_(polar(.255, az, z), az + g, s), r, k, i=i) for i, (az, z, g, s, r, k) in enumerate(((258, .055, 8, 12, .118, .40), (18, .050, -8, 10, .108, .38), (140, .050, 6, 12, .108, .38)))]
    cam = [[(0, 0, .02), (-.18, -.08, .08), (-.38, -.20, .03)], [(0, 0, .02), (.18, -.12, .08), (.36, -.28, .03)], [(0, 0, .02), (.04, .18, .08), (.14, .38, .03)]]
    ps += ramas(cam, [(0, -.03, .12, 286, 58, .21), (.02, .02, .13, 50, 52, .23), (-.03, .0, .13, 178, 52, .23), (.0, .02, .16, 110, 68, .25), (-.20, -.10, .08, 205, 28, .23), (-.33, -.18, .06, 262, 22, .17), (.20, -.15, .08, 318, 28, .23), (.09, .26, .07, 75, 28, .23), (-.10, .24, .05, 95, 20, .20)], 'bat_folha', 'bat_folha2', CORACAO, 'bat_rama', .60, .034, .04)
    for k, (az, d, r) in enumerate(((238, .22, .050), (283, .30, .042), (40, .24, .045), (0, .33, .038), (120, .26, .045), (165, .30, .040))): ps.append(conta(polar(d, az, .012), r, 'terra_media', n=5, aneis=2, ate=92, esc=(1.2, 1, .75), nome='torrao', i=k))      # terra que a batata empurrou
    soltar(ps, 'batata')


def colhido_batata_doce():
    """Duas batatas, a da frente cortada na ponta: roxa por fora, creme por dentro."""
    M = M_((0, -.02, 0), 32, -16); ps = [raiz(M, .118, .40, n=9, i=0), raiz(M_((.03, .14, .02), -20, 6), .085, .34, n=8, i=1)]
    p = ps[0]; corte = -.155; loc = np.array([tuple(M.inverted() @ V(x)) for x in p.v]); loc[:, 0] = np.maximum(loc[:, 0], corte); p.v = np.array([tuple(M @ V(x)) for x in loc]); p.cn = normais(p.v, p.t, 60)
    m = loc[:, 0] <= corte + 1e-6; r = np.linalg.norm(loc[m][:, 1:], axis=1).max() if m.any() else .09
    c = [M @ V((corte - .004, r * .90 * math.cos(a), r * .90 * math.sin(a))) for a in np.arange(10) * 2 * math.pi / 10] + [M @ V((corte - .016, 0, .0))]; ps.append(pedaco(c, [((k + 1) % 10, k, 10) for k in range(10)], 'bat_polpa', 'polpa', suave=60)); soltar(ps, 'batata')


# ------------------------------------------------------------------ uva
def cacho(M, r, n_linhas=((4, .105, 0.), (4, .100, -.085), (3, .070, -.165), (1, 0, -.235)), c='uva', c2='uva2', i=0, seg=6):
    """Cacho de bagas grandes. Cada baga so tem a metade de fora; o miolo escuro tapa o vao."""
    ps = [conta((0, 0, -.085), .096, 'uva' if c == 'uva' else c, n=6, aneis=3, esc=(1, 1, 1.75), M=M @ Matrix.Scale(r / .062, 4), nome='bagaco', i=90 + i)]; e = r / .062
    for j, (n, d, z) in enumerate(n_linhas):
        for k in range(n):
            a = 2 * math.pi * (k + .5 * (j % 2)) / n + .4; p = V((d * math.cos(a), d * math.sin(a), z)) * e; ps.append(conta(p, r * (1.04 if j < 2 else .96), c if (k + j) % 3 else c2, n=seg, aneis=2, ate=104, eixo=(p.x, p.y, .055 if j == 0 else (-.02 if d else -.1)), alfa=UMIDA, M=M, nome='baga', i=i * 20 + j * 5 + k, giro=k, luz='uva2' if c == 'uva' else 'mel2'))
    return ps


def parreira(h, braco):
    """Tronco torto e uma cruz de ripas onde a parreira deita."""
    ps = [haste([(.02, .0, -.02), (-.03, .02, h * .33), (.03, -.01, h * .66), (0, 0, h)], .050, .034, n=5, c='tronco', nome='tronco')]
    for k, az in enumerate((20, 110)): ps.append(haste([polar(-braco, az, h + .012 * k), polar(braco, az, h + .012 * k)], .024, n=4, c='estaca', nome='ripa', i=k, ponta=False))
    return ps


def broto_uva():
    ps = [haste([(.055, .03, -.02), (.055, .03, .50)], .020, n=4, c='estaca', nome='estaca', ponta=True), haste([(0, 0, -.02), (-.02, 0, .14), (.03, .01, .28), (.02, 0, .40)], .030, .018, n=5, c='tronco'), laco(.25, .04, .015, .045)]
    for k, (z, az, s, c) in enumerate(((.16, 215, 22, .24), (.24, 330, 24, .25), (.32, 90, 28, .23), (.40, 250, 48, .19))): ps.append(folha(PARREIRA, M_(V((.02, 0, z)) + polar(.05, az), az, s), c, c * .60, 'uva_folha' if k % 2 else 'uva_folha2', cai=.5, dobra=.12, i=k, gorda=True))
    soltar(ps, 'uva')


def copa_de_uva(h, n, comp, extra=2):
    ps = [folha(PARREIRA, M_(polar(.10, 30 + k * 360 / n, h + .05), 30 + k * 360 / n, 6 - 10 * (k % 2)), comp * (1 if k % 2 else .92), comp * .60, 'uva_folha' if k % 2 else 'uva_folha2', cai=.42, dobra=.14, i=k) for k in range(n)]
    return ps + [folha(PARREIRA, M_(polar(.03, 60 + 180 * k, h + .10), 60 + 180 * k, 24), comp * .80, comp * .48, 'uva_folha2', cai=.4, dobra=.14, i=30 + k) for k in range(extra)]


def uva_media():
    ps = parreira(.60, .30) + copa_de_uva(.60, 4, .30, 1)
    for k, az in enumerate((228, 330)): ps += cacho(M_(polar(.33, az, .52), az + 40), .040, ((3, .085, 0.), (3, .062, -.090), (1, 0, -.165)), 'uva_verde', 'uva_verde', i=k, seg=5); ps.append(haste([polar(.24, az, .63), polar(.33, az, .54)], .012, n=3, c='uva_folha'))
    soltar(ps, 'uva')


def uva():
    ps = parreira(.70, .36) + copa_de_uva(.70, 5, .32)
    for k, (az, r, z, t) in enumerate(((256, .335, .665, .066), (12, .33, .65, .060), (134, .32, .65, .060))): ps += cacho(M_(polar(r, az, z), az + 30), t, i=k, seg=5); ps.append(haste([polar(r * .8, az, .73), polar(r, az, z + .02)], .014, n=3, c='uva_folha'))
    soltar(ps, 'uva')


def colhido_uva():
    T = Matrix.Rotation(R(-28), 4, 'X'); ps = cacho(T @ Matrix.Translation((0, 0, .06)), .070, ((5, .118, 0.), (5, .108, -.085), (3, .072, -.165), (1, 0, -.235)), seg=6); ps.append(haste([T @ V((0, 0, .09)), T @ V((.005, 0, .17)), T @ V((.05, 0, .215))], .020, .022, n=5, c='tronco', ponta=True))
    ps += [folha(PARREIRA, T @ M_((.01, -.01, .135), 225, 18), .19, .11, 'uva_folha', cai=.5, dobra=.14), folha(PARREIRA, T @ M_((.01, .0, .135), 20, 22), .16, .092, 'uva_folha2', cai=.5, dobra=.14, i=1)]; soltar(ps, 'uva')


# ------------------------------------------------------------------ trigo
def espiga(M, r, comp, n=5, i=0, aneis=6):
    """Espiga em X: gomos de grao que sobem e descem, clara na crista e queimada no vinco, com a barba na ponta."""
    perf = [.52, 1.0, .76, 1.0, .68, .74, .46][:aneis]; v, t, vc = [M @ V((0, 0, 0))], [], [cor('trigo2')]
    for j, k in enumerate(perf): v += [M @ V((comp * (.05 + .74 * j / (aneis - 1)), r * k * math.cos(a), r * k * math.sin(a))) for a in (np.arange(n) + .5 * (j % 2)) * 2 * math.pi / n]; vc += [cor('trigo') * 1.05 if j % 2 else cor('trigo2') * .80] * n
    v.append(M @ V((comp * 1.12, 0, 0))); vc.append(cor('trigo')); u = len(v) - 1; k = len(perf)
    for q in range(n):
        j = (q + 1) % n; t += [(0, 1 + j, 1 + q), (u, 1 + (k - 1) * n + q, 1 + (k - 1) * n + j)]
        for w in range(k - 1): a, b = 1 + w * n, 1 + (w + 1) * n; t += [(a + q, a + j, b + q), (a + j, b + j, b + q)] if w % 2 == 0 else [(a + q, a + j, b + j), (a + q, b + j, b + q)]
    return degrade(pedaco(v, t, 'trigo', 'espiga', i), vc)


def trigo():
    """Touceira dourada e cheia. As espigas ficam quase em pe: assim nenhuma aponta para a camera, em giro nenhum."""
    ps = []
    for k, (az, d, h, s) in enumerate(((255, .22, .40, 84), (300, .24, .46, 80), (345, .24, .50, 74), (30, .23, .54, 70), (75, .22, .58, 68), (120, .22, .57, 68), (165, .24, .52, 72), (210, .24, .45, 78), (0, 0, .62, 88))):
        a, b = polar(d * .30, az, -.02), polar(d * .72, az, h * .62); c = polar(d, az, h); ps.append(haste([a, b, c], .020, .017, n=3, c='trigo_palha', nome='palha', i=k)); ps.append(espiga(M_(c - V((0, 0, .015)), az, s), .070, .31, i=k))
    for k, (az, s, c) in enumerate(((232, 48, .36), (318, 46, .36), (45, 50, .36), (140, 50, .36))): ps.append(folha(LAMINA, M_(polar(.05, az, -.01), az, s), c, .040, 'trigo_folha', esp=.024, cai=.75, dobra=.3, i=k))
    soltar(ps, 'trigo')


def colhido_trigo():
    """Feixe amarrado com fita, tombado para tras: a camera ve as espigas de lado."""
    ps = []; T = Matrix.Rotation(R(-34), 4, 'X')
    for k, (az, d) in enumerate(((270, .09), (342, .10), (54, .10), (126, .10), (198, .10), (0, 0))): a, m, b = polar(-d * .75, az, -.24), polar(d * .25, az, -.05), polar(d * .95, az, .04 + (.05 if d == 0 else 0)); ps.append(haste([T @ a, T @ m, T @ b], .026, .018, n=3, c='trigo_palha', nome='palha', i=k)); ps.append(espiga(T @ M_(b, az, 90 if d == 0 else 72), .054, .25, n=5 if d == 0 else 4, i=k, aneis=5))
    ps.append(conta((0, 0, -.055), .066, 'coral', n=6, aneis=2, esc=(1, 1, .42), nome='fita', M=T)); ps += [conta((x, -.072, -.05), .034, 'coral', n=5, aneis=2, esc=(1.2, .7, .8), nome='laco', i=k, M=T) for k, x in enumerate((-.036, .036))]; soltar(ps, 'trigo')


# ------------------------------------------------------------------ cenoura
def ombro(pos, r, h, n=9, i=0):
    """O topo da cenoura para fora da terra, queimado embaixo e no encaixe das folhas."""
    an = [(.92, -.03, .74), (1.0, h * .30, 1.0), (.98, h * .60, 1.08), (.78, h * .88, 1.0), (.34, h * 1.0, .78)]; v, t, vc = [], [], []
    for j, (k, z, luz) in enumerate(an): v += [V(pos) + V((r * k * math.cos(a), r * k * math.sin(a), z)) for a in (np.arange(n) + .5 * (j % 2)) * 2 * math.pi / n]; vc += [cor('cen') * luz] * n
    v.append(V(pos) + V((0, 0, h * .92))); vc.append(cor('cen2') * .8); u = len(v) - 1
    for w in range(len(an) - 1):
        a, b = w * n, (w + 1) * n
        for q in range(n): j = (q + 1) % n; t += [(a + q, a + j, b + q), (a + j, b + j, b + q)] if w % 2 == 0 else [(a + q, a + j, b + j), (a + q, b + j, b + q)]
    t += [((len(an) - 1) * n + q, (len(an) - 1) * n + (q + 1) % n, u) for q in range(n)]; return degrade(pedaco(v, t, 'cen', 'cenoura', i), vc)


def rama_de_cenoura(pos, n, comp, larg, sobe=58, az0=0, i=0, cai=.45, talo=True):
    ps = []
    for k in range(n): az = az0 + k * 360 / n; ps.append(folha(PENA, M_(V(pos), az, sobe + 9 * math.sin(k * 2.1 + i)), comp * (1 + .10 * math.cos(k * 1.7 + i)), larg, 'cen_folha' if k % 2 else 'cen_folha2', esp=.030, cai=cai, dobra=.25, i=i * 10 + k))
    return ps


def cenoura_media():
    ps = rama_de_cenoura((0, 0, .02), 6, .41, .092, 50, 20) + rama_de_cenoura((0, 0, .03), 3, .40, .088, 76, 50, 1, .15) + [ombro((0, -.01, -.03), .075, .09, n=5)]; soltar(ps, 'cenoura')


def cenoura():
    ps = [ombro((.0, -.13, 0), .135, .20, 9, 0), ombro((.225, .13, 0), .102, .155, 7, 1), ombro((-.21, .15, 0), .108, .165, 7, 2)]
    ps += rama_de_cenoura((0, -.12, .18), 5, .33, .082, 62, 54, 0) + rama_de_cenoura((.22, .13, .14), 3, .28, .074, 62, 30, 1) + rama_de_cenoura((-.21, .15, .15), 4, .29, .076, 60, 90, 2)
    ps += [conta(V(p) + V((0, 0, .006)), r, 'terra_media', n=5, aneis=2, ate=92, esc=(1.25, 1, .7), nome='torrao', i=k) for k, (p, r) in enumerate((((-.16, -.17, 0), .05), ((.15, -.20, 0), .045), ((.02, -.29, 0), .04)))]; soltar(ps, 'cenoura')


def colhido_cenoura():
    M = Matrix.Rotation(R(-32), 4, 'Y') @ Matrix.Rotation(R(-16), 4, 'X'); n = 10; an = [(.024, -.20, .80), (.056, -.13, 1.04), (.082, -.045, .92), (.100, .035, 1.08), (.098, .10, 1.0), (.050, .138, .80)]; v, t, vc = [M @ V((0, 0, -.25))], [], [cor('cen2') * .8]
    for j, (r, z, luz) in enumerate(an): v += [M @ V((r * math.cos(a), r * math.sin(a), z)) for a in (np.arange(n) + .5 * (j % 2)) * 2 * math.pi / n]; vc += [cor('cen') * luz] * n
    v.append(M @ V((0, 0, .135))); vc.append(cor('cen2') * .7); u = len(v) - 1; k = len(an)
    for q in range(n):
        j = (q + 1) % n; t += [(0, 1 + j, 1 + q), (u, 1 + (k - 1) * n + q, 1 + (k - 1) * n + j)]
        for w in range(k - 1): a, b = 1 + w * n, 1 + (w + 1) * n; t += [(a + q, a + j, b + q), (a + j, b + j, b + q)] if w % 2 == 0 else [(a + q, a + j, b + j), (a + q, b + j, b + q)]
    ps = [degrade(pedaco(v, t, 'cen', 'cenoura'), vc)]
    for k, (az, s) in enumerate(((0, 60), (75, 62), (150, 58), (215, 62), (290, 58))): ps.append(folha(PENA, M @ M_((0, 0, .125), az, s), .21, .058, 'cen_folha' if k % 2 else 'cen_folha2', esp=.026, cai=.45, dobra=.2, i=k))
    soltar(ps, 'cenoura')


# ------------------------------------------------------------------ morango
def fruta_morango(M, r, h, n=7, i=0, sementes=6, c='mor', aneis=3, calice=True):
    """Coracao gordo de ponta para baixo (-Z local), com sementinha creme e calice."""
    p = conta((0, 0, -h * .46), 1, c, n=n, aneis=aneis, esc=(r, r, h * .54), alfa=UMIDA, nome='morango', i=i, perfil=lambda z: 1 + .42 * z - .08 * z * z, luz='mor_luz' if c == 'mor' else None); ps = [p.mover(M)]
    for k in range(sementes):
        a, u = 2 * math.pi * (k * .382) * 1.0, .16 + .56 * (k + .5) / sementes; z = 1 - 2 * u; rr = r * math.sqrt(max(0, 1 - z * z)) * (1 + .42 * z - .08 * z * z) * .98; q = V((rr * math.cos(a), rr * math.sin(a), -h * .46 + h * .54 * z)); nn = V((math.cos(a), math.sin(a), z * .5)).normalized(); l = V((-math.sin(a), math.cos(a), 0)); b = nn.cross(l); e = r * .13
        ps.append(pedaco([M @ (q + nn * e * .55 + x) for x in (b * e * 1.5, l * -e * .8, b * -e * 1.5, l * e * .8)], [(0, 1, 2), (0, 2, 3)], 'mor2', 'semente', i * 20 + k))
    if calice: ps.append(estrela(M @ Matrix.Translation((0, 0, h * .03)), r * 1.12, 'mor_folha2', alto=r * .22, cai=.42, i=i))
    return ps


def trevo(pos, az, sobe, talo, comp, c, i=0, k=1.):
    """Folha de morango: cabinho e tres foliolos redondos."""
    a = V(pos); b = a + polar(talo * math.cos(R(sobe)), az, talo * math.sin(R(sobe))); ps = [haste([a, b], .015, .012, n=3, c='mor_folha2')]
    for j, (g, e) in enumerate(((0, 1), (105, .88), (-105, .88))): ps.append(folha(OVAL, M_(b, az + g, 16 if j == 0 else 12), comp * e, comp * .46, c, esp=.034, cai=.45, dobra=.16, i=i * 5 + j))
    return ps


def broto_morango():
    ps = []
    for k, (az, s) in enumerate(((255, 48), (20, 50), (135, 52))): ps += trevo((0, 0, .0), az, s, .15, .15, 'mor_folha' if k % 2 else 'mor_folha2', k)
    ps.append(conta((0, 0, .01), .045, 'mor_folha2', n=5, aneis=2, ate=92)); soltar(ps, 'morango')


def morango_medio():
    ps = []
    for k, (az, s, t) in enumerate(((245, 40, .21), (318, 42, .21), (30, 42, .22), (100, 44, .22), (172, 42, .21))): ps += trevo((0, 0, .0), az, s, t, .185, 'mor_folha' if k % 2 else 'mor_folha2', k)
    for k, (x, y, z, az) in enumerate(((-.03, -.21, .24, 262), (.17, .06, .28, 20))): ps.append(haste([(0, 0, .02), (x, y, z)], .012, n=3, c='mor_folha2')); ps += florzinha((0, 0, 0), .080, 'petala_branca', 'flor_amarela', M_((x, y, z), az) @ Matrix.Rotation(R(28), 4, 'Y'), i=k)
    ps += fruta_morango(M_((.10, -.24, .16), 300), .050, .10, n=6, i=7, sementes=0, c='mor_verde', aneis=2); soltar(ps, 'morango')


def morango():
    """Moita baixa de folha escura e os morangos pendurados para fora, em volta toda."""
    ps = []
    for k, (az, s, t) in enumerate(((290, 62, .22), (10, 54, .22), (82, 54, .23), (154, 54, .22), (226, 56, .22))): ps += trevo((0, 0, .02), az, s, t, .185, 'mor_folha' if k % 2 else 'mor_folha2', k)
    for k, (az, d, z, r) in enumerate(((262, .34, .23, .086), (312, .35, .22, .080), (216, .34, .22, .078), (40, .35, .22, .078), (118, .34, .22, .078), (165, .30, .24, .066))):
        a = polar(d, az, z); ps.append(haste([(0, 0, .06), polar(d * .55, az, .25), polar(d * .92, az, z + .045), a], .012, n=3, c='mor_folha2', i=k)); ps += fruta_morango(Matrix.Translation(a) @ Matrix.Rotation(R(44), 4, polar(1, az - 90)), r, r * 2.15, n=6, i=k, sementes=4)
    soltar(ps, 'morango')


def colhido_morango():
    M = Matrix.Rotation(R(-14), 4, 'Y') @ Matrix.Rotation(R(-36), 4, 'X'); ps = fruta_morango(M @ Matrix.Translation((0, 0, .15)), .165, .33, n=10, aneis=5, sementes=22, calice=False); ps.append(estrela(M @ Matrix.Translation((0, 0, .160)), .190, 'mor_folha2', n=6, alto=.036, cai=.16, dentro=.40)); ps.append(haste([M @ V((0, 0, .15)), M @ V((.01, 0, .215)), M @ V((.05, 0, .245))], .018, .020, n=5, c='mor_folha', ponta=True)); soltar(ps, 'morango')


# ------------------------------------------------------------------ planta com muita sede
def seco_planta():
    """Pe murcho, para qualquer cultivo: caule dobrado e folhas moles encostando na terra."""
    ps = [haste([(0, .02, -.02), (-.02, .02, .16), (.02, 0, .29), (.11, -.04, .33), (.20, -.08, .25)], .034, .018, n=5, c='murcha2', nome='talo')]
    for k, (p, az, s, c) in enumerate((((-.01, .02, .13), 215, 18, .27), ((0, .01, .18), 335, 16, .26), ((0, .01, .24), 100, 20, .25), ((.10, -.03, .32), 250, 0, .22), ((.20, -.08, .25), 330, -40, .20))): ps.append(folha(OVAL, M_(p, az, s), c, c * .30, 'murcha' if k % 2 else 'murcha2', cai=1.15, dobra=-.35, i=k))
    ps += [folha(OVAL, M_((x, y, .012), az, 0), .13, .042, 'murcha', cai=-.15, dobra=.3, i=9 + k) for k, (x, y, az) in enumerate(((-.27, -.16, 40), (.18, .25, 200)))]; soltar(ps, 'seca')


# ------------------------------------------------------------------ lista
# nome: (funcao, limite de triangulos, alcance da oclusao, 'chao' ou 'solta')
PECAS = {
    'Tomate_medio': (tomate_medio, 500, .22, 'chao'), 'Tomate': (tomate, 900, .25, 'chao'), 'Colhido_tomate': (colhido_tomate, 400, .14, 'solta'),
    'Broto_abacaxi': (broto_abacaxi, 300, .20, 'chao'), 'Abacaxi_medio': (abacaxi_medio, 500, .22, 'chao'), 'Abacaxi': (abacaxi, 900, .25, 'chao'), 'Colhido_abacaxi': (colhido_abacaxi, 400, .14, 'solta'),
    'Broto_melancia': (broto_melancia, 300, .18, 'chao'), 'Melancia_media': (melancia_media, 500, .20, 'chao'), 'Melancia_flor': (melancia_flor, 500, .20, 'chao'), 'Melancia': (melancia, 900, .25, 'chao'), 'Colhido_melancia': (colhido_melancia, 400, .12, 'solta'),
    'Girassol': (girassol, 900, .22, 'chao'), 'Colhido_girassol': (colhido_girassol, 400, .12, 'solta'),
    'Batata_doce_media': (batata_doce_media, 500, .20, 'chao'), 'Batata_doce': (batata_doce, 900, .22, 'chao'), 'Colhido_batata_doce': (colhido_batata_doce, 400, .14, 'solta'),
    'Broto_uva': (broto_uva, 300, .20, 'chao'), 'Uva_media': (uva_media, 500, .22, 'chao'), 'Uva': (uva, 900, .22, 'chao'), 'Colhido_uva': (colhido_uva, 400, .12, 'solta'),
    'Trigo': (trigo, 900, .22, 'chao'), 'Colhido_trigo': (colhido_trigo, 400, .14, 'solta'),
    'Cenoura_media': (cenoura_media, 500, .20, 'chao'), 'Cenoura': (cenoura, 900, .20, 'chao'), 'Colhido_cenoura': (colhido_cenoura, 400, .12, 'solta'),
    'Broto_morango': (broto_morango, 300, .18, 'chao'), 'Morango_medio': (morango_medio, 500, .20, 'chao'), 'Morango': (morango, 900, .20, 'chao'), 'Colhido_morango': (colhido_morango, 400, .12, 'solta'),
    'Seco_planta': (seco_planta, 300, .20, 'chao'),
}


def centrar(ps):
    v = np.concatenate([p.v[np.unique(p.t)] for p in ps]); m = (v.min(0) + v.max(0)) / 2
    for p in ps: p.v = p.v - m
    return ps


def caber(ps, livre=.36, limite=.515):
    """Puxa para dentro a ponta de folha que passaria do quadrado de 1 m, com qualquer giro. O miolo (ate `livre`) nao muda."""
    if max(np.hypot(p.v[p.t.ravel(), 0], p.v[p.t.ravel(), 1]).max() for p in ps) <= limite: return ps
    for p in ps:
        r = np.maximum(np.hypot(p.v[:, 0], p.v[:, 1]), 1e-9); k = np.where(r > livre, (livre + (limite - livre) * np.tanh((r - livre) / (limite - livre))) / r, 1); p.v = p.v * np.c_[k, k, np.ones(len(k))]
    return ps


DIRECOES = massa._direcoes


def so_do_alto(minimo):
    """So interessa o que se ve de cima: a camera do jogo nunca desce de 43 graus, e o sol fica a 46."""
    massa._direcoes = lambda n, cima: (lambda D: D[D[:, 2] > minimo])(DIRECOES(round(n * 1.4), cima))


def gerar_pecas(tabela, cores, arq, quais=None, dens=16):
    """Modela, corta o que ninguem ve, pinta a sombra dos cantos e grava. Serve a plantas.py e a itens.py."""
    comecar(); B.E.cores.update(cores); g = glb.Glb(); tab = {}; t0 = __import__('time').time(); Q.dens, Q.minimo = dens, 5; ruim = []
    for n, (fn, lim, alc, modo) in tabela.items():
        if quais and not any(n == q or (q.endswith('*') and n.startswith(q[:-1])) for q in quais): continue
        limpar(); rn = random.Random(sum(map(ord, n))); solta = modo == 'solta'; ps = modelar(fn)[0]
        ps = centrar(ps) if solta else caber(ps)
        so_do_alto(.15 if solta else .28); ps = cortar_escondidos([uv_cubo(p, rn) for p in ps], ceu=not solta); ps = ps if solta else aparar_chao(ps); tab[n] = contar(ps)
        if tab[n] > lim: ruim.append(f'{n}: {tab[n]} > {lim}')
        g.no(n, mesh=g.malha(n, pintar(fechar(ps, alc, chao=not solta), ps))); print(f'{n}: {tab[n]}/{lim} ({__import__("time").time() - t0:.0f}s)', flush=True)
    if ruim: print('PASSOU DO LIMITE:', *ruim, sep='\n  ')
    if ruim and not quais: sys.exit(1)
    os.makedirs(os.path.dirname(arq), exist_ok=True); g.salvar(arq + '.tmp'); os.replace(arq + '.tmp', arq); return tab


def principal(tabela, cores, nome):
    a = sys.argv[1:]; saida = SAIDA
    if '--saida' in a: i = a.index('--saida'); saida = a[i + 1]; del a[i:i + 2]
    if a and saida == SAIDA: sys.exit('com nomes, diga outra --saida: o arquivo do jogo tem que ter todas as pecas')
    t = gerar_pecas(tabela, cores, os.path.join(saida, nome + '.glb'), a or None); print(len(t), 'pecas,', sum(t.values()), 'triangulos')


if __name__ == '__main__': principal(PECAS, CORES, 'plantas')
