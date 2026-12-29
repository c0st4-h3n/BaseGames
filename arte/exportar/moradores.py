"""Os 16 moradores de massinha: um .glb por bicho, todos no mesmo esqueleto (o do personagem, mais rabo, orelhas e a bancada do oficio).

Tres arquivos: este (nucleo: esqueleto, pose, ferramentas de modelar e exportar), moradores_corpos.py (a forma de cada um)
e moradores_gestos.py (as animacoes, compartilhadas e com o jeito de cada bicho).

Uso: python moradores.py [capivara tatu ...]        sem nada, gera os 16 e o moradores.json
"""
import contextlib, glob, json, os, re, sys
import numpy as np
from massa import *
import glb
from massa import _bola as _bola_
from inimigos import mrot, mtr, mesc, em

FPS, LIMITE = 12, 4000
PASTA = os.path.join(SAIDA, 'moradores')
# os 14 primeiros sao os do personagem, com o mesmo pai; o resto fica parado em quem nao usa
OSSOS = [('raiz', None), ('corpo', 'raiz'), ('tronco', 'corpo'), ('cabeca', 'tronco'), ('chapeu', 'cabeca')] + \
        [(n + '_' + s, 'corpo') for s in 'ED' for n in ('braco', 'antebraco', 'perna', 'pe')] + [('mao_E', 'corpo')] + \
        [('mao_D', 'corpo'), ('rabo', 'tronco'), ('rabo2', 'rabo'), ('orelha_E', 'cabeca'), ('orelha_D', 'cabeca'), ('bancada', 'raiz'), ('obra', 'bancada')]
IND = {n: i for i, (n, _) in enumerate(OSSOS)}
SOLTAS = ('Olhos_abertos', 'Olhos_fechados', 'Boca_sorriso', 'Boca_aberta', 'Oficio')


class Bicho:
    """Medidas do corpo em metros. L = altura do quadril; T = do quadril ao pescoco; C = meia largura do tronco."""
    def __init__(s, id, altura, L, T, C, **k):
        s.id, s.altura, s.L, s.T, s.C = id, altura, L, T, C
        s.fundo = .9                          # tronco: fundo / largura
        s.ombro = (C * .80, 0, T * .80)       # no espaco do tronco
        s.braco = (.17, .17)                  # braco e antebraco
        s.quadril_x, s.quadril_z, s.pe_x, s.abre = C * .50, .06, C * .55, 10
        s.tornozelo, s.pe_y = .09, (.12, .07)  # altura do tornozelo; da ponta do pe e do calcanhar ate o eixo
        s.boca = (0, -.3, .2)                 # no espaco da cabeca
        s.rp = .09                            # grossura da perna
        s.asa = False                         # braco chato: controla para onde a pena aponta
        s.nariz_alto = 8                      # quanto a cabeca ja olha para cima, para a camera do jogo ver o rosto
        s.ferr = (0, 0, 0)                    # como a ferramenta fica quando nao trabalha
        s.piv = {}; s.jeito = {}; s.dens = 20
        s.roupa = None                        # cor de fabrica da roupa que troca de cor (tudo que for modelado em 'tinge'): vai para a ficha, e o jogo poe no `tom`
        for a, x in k.items(): setattr(s, a, x)
        s.u, s.k = T / .45, 1.                # escala dos deslocamentos de pose; e da modelagem para a altura da tabela
        s.solto = dict(s.__dict__)            # medidas como foram escritas

    def j(s, nome, padrao): return s.jeito.get(nome, padrao)

    def canela(s): return max(.06 * s.k, s.L + s.quadril_z - s.tornozelo)

    def medir(s, pecas):
        """Escala tudo por igual para o topo (cabeca, orelha, chapeu; rabo nao conta) dar a altura da tabela."""
        for n in ('L', 'T', 'C', 'ombro', 'braco', 'quadril_x', 'quadril_z', 'pe_x', 'tornozelo', 'pe_y'): setattr(s, n, s.solto[n])
        s.k = 1.; s.u = s.T / .45; G0 = globais(pose(s)); topo = max(p.mover(G0[OSSOS[p.junta][0]]).v[:, 2].max() for p in pecas if p.malha == 'Corpo' and not OSSOS[p.junta][0].startswith('rabo')); k = s.k = s.altura / topo
        vezes = lambda x: tuple(vezes(a) for a in x) if isinstance(x, tuple) else x * k
        for n in ('L', 'T', 'C', 'ombro', 'braco', 'quadril_x', 'quadril_z', 'pe_x', 'tornozelo', 'pe_y'): setattr(s, n, vezes(s.solto[n]))
        s.boca = vezes(tuple(s.boca)); s.piv = {n: vezes(tuple(x)) for n, x in s.piv.items()}; s.u *= k
        for p in pecas: p.v = p.v * k


# ------------------------------------------------------------------ pose: parametros -> matriz de cada osso
SOLTA = (.40, .10, -.86)                      # mao caida ao lado do corpo
BASE = dict(palma=(0, 0), quadril=0., sx=0., vai=0., pulo=0., sz=1., incl=0., giro=0., tomba=0., cab=(0., 0., 0.), pesc=(0., 0.), csz=1., chapeu=0., mao_e=None, mao_d=None, pes=((0., 0., 0.), (0., 0., 0.)), lado_pe=0.,
            rabo=(0., 0., 0.), rabo2=(0., 0., 0.), orelha=((0., 0.), (0., 0.)), ferr=None, ferr_d=None, sz_ferr=1., banca=0., obra=(0., 0., 0., 1., 1., 1.), giro_pe=0., giro_obra=0., olho=0, boca=0)
SECOS = ('olho', 'boca')                      # nao interpolam: o rosto troca de peca


class Mistura:
    """Mao no meio do caminho entre dois pontos descritos de jeitos diferentes."""
    def __init__(s, a, b, u): s.a, s.b, s.u = a, b, u


def entre(p, q, comp, pena=None):
    d = q - p; e = max(d.length, 1e-4) / comp; w = 1 / math.sqrt(max(.55, min(e, 1.8)))
    if pena is None: rot = V((0, 0, 1)).rotation_difference(d)
    else:
        z = d.normalized(); y = pena - z * pena.dot(z); y = y.normalized() if y.length > 1e-3 else V((0, 1, 0)); x = y.cross(z); rot = Matrix((x, y, z)).transposed().to_quaternion()
    return np.array(Matrix.LocRotScale(p, rot, V((w, w, e))))


def onde(b, m, s, Mt, Mc, Mi):
    """Descricao da mao -> ponto no espaco do corpo. `s` = 1 na esquerda, -1 na direita; o lado e sempre para fora.
    (lado, frente, altura): a partir do ombro, em bracos esticados. ('boca'|'peito'|'chao'|'cabeca', lado, frente, altura): em metros."""
    if isinstance(m, Mistura): return onde(b, m.a, s, Mt, Mc, Mi).lerp(onde(b, m.b, s, Mt, Mc, Mi), m.u)
    if isinstance(m[0], str):
        t = m[0]; x, f, z = (a * b.k for a in m[1:])
        if t == 'boca': return Mc @ (V(b.boca) + V((s * x, -f, z)))
        if t == 'cabeca': return Mc @ V((s * x, -f, z))
        if t == 'peito': return Mt @ V((s * x, -(b.C * b.fundo + f), b.T * .55 + z))
        if t == 'chao': return Mi @ V((s * x, -f, z))
        raise SystemExit('mao em lugar que nao existe: ' + t)
    r = sum(b.braco); o = V(b.ombro); return Mt @ (V((o.x * s, o.y, o.z)) + V((s * m[0], -m[1], m[2])) * r)


def fora_da_barriga(b, p, folga):
    """Empurra um ponto (no espaco do tronco) para fora do corpo gordinho."""
    h = p.z / b.T; r = b.C * (1. if h < .5 else max(.55, 1 - (h - .5) * .75)) + folga; d = math.hypot(p.x, p.y / b.fundo)
    if h < -.35 or h > 1.05 or d >= r or d < 1e-4: return p
    return V((p.x * r / d, p.y * r / d, p.z))


def pose(b, **p):
    """Um conjunto de parametros vira a matriz local de cada osso."""
    p = dict(BASE, **p); u = b.u; sz = p['sz']; k = 1 / math.sqrt(sz); M = {'raiz': np.eye(4), 'corpo': mtr(0, -p['vai'] * u, p['pulo'] * u) @ np.diag([k, k, sz, 1])}
    Mi = Matrix(np.linalg.inv(M['corpo']).tolist()); M['tronco'] = mtr(p['sx'] * u, 0, b.L + p['quadril'] * u) @ mrot(0, 0, p['giro']) @ mrot(p['incl'], p['tomba']); Mt = Matrix(M['tronco'].tolist())
    c = p['csz']; q = 1 / math.sqrt(c); M['cabeca'] = mtr(0, -p['pesc'][0] * u, b.T + p['pesc'][1] * u) @ mrot(*p['cab']) @ mrot(-b.nariz_alto) @ np.diag([q, q, c, 1]); Mc = Mt @ Matrix(M['cabeca'].tolist())
    pv = lambda n: b.piv.get(n, (0, 0, 0)); M['chapeu'] = mtr(*pv('chapeu')) @ mtr(0, 0, p['chapeu'] * u) @ mrot(-p['chapeu'] * 120)
    livre = np.diag([1 / k, 1 / k, 1 / sz, 1]); solta = b.j('solta', SOLTA)
    for s, l, mao, pe, ferr in ((1, 'E', p['mao_e'], p['pes'][0], p['ferr'] or b.ferr), (-1, 'D', p['mao_d'], p['pes'][1], p['ferr_d'] or b.j('ferr_d', (0, 0, 0)))):
        l1, l2 = b.braco; o = V(b.ombro); o = Mt @ V((o.x * s, o.y, o.z)); m = onde(b, mao or solta, s, Mt, Mc, Mi); r = l1 + l2
        esticada = (m - o).length / r
        if esticada > 1.45: m = o + (m - o) * (1.45 / esticada)                   # massa estica ate um ponto
        Ti = Mt.inverted(); m = Mt @ fora_da_barriga(b, Ti @ m, .040 * b.k); m.z = max(m.z, (b.j('palma', .085) * b.k + p['palma'][s < 0] - p['pulo'] * u) / sz); c = An.braco(o, m, l1, l2, V((s * .75, .45, -.6))); c = Mt @ fora_da_barriga(b, Ti @ c, .055 * b.k)      # nem a mao nem o cotovelo entram na barriga
        pena = Mt.to_3x3() @ V((0, .75, -.66)) if b.asa else None
        M['braco_' + l], M['antebraco_' + l] = entre(o, c, l1, pena), entre(c, m, l2, pena)
        M['mao_' + l] = mtr(*m) @ livre @ mrot(0, 0, ferr[2] + p['giro']) @ mrot(ferr[0], ferr[1]) @ mesc(max(.001, p['sz_ferr'] if s > 0 else 1))
        F = mrot(0, 0, p['giro_pe']) @ mtr(s * (b.pe_x + p['lado_pe'] * u), -pe[0] * u, pe[1] * u) @ mrot(0, 0, s * b.abre) @ em((0, -b.pe_y[0] if pe[2] > 0 else b.pe_y[1], 0), mrot(pe[2])); M['pe_' + l] = F
        t = V((F @ np.array([0, 0, b.tornozelo, 1]))[:3]); h = Mt @ V((s * b.quadril_x, 0, b.quadril_z)); d = h - t
        t += d.normalized() * b.rp * b.k * d.length / b.canela() * .62 * max(0, -math.sin(R(pe[2])))       # sentado, com a sola para a frente, a ponta redonda da perna furaria a sola
        M['perna_' + l] = entre(h, t, b.canela())
    r1, r2 = p['rabo'], p['rabo2']; M['rabo'] = mtr(*pv('rabo')) @ mrot(*r1); M['rabo2'] = mtr(*(np.array(pv('rabo2')) - pv('rabo'))) @ mrot(*r2)
    for s, l, o in ((1, 'E', p['orelha'][0]), (-1, 'D', p['orelha'][1])): M['orelha_' + l] = mtr(*pv('orelha_' + l)) @ mrot(o[0], s * o[1], 0)
    e = max(p['banca'], .001); M['bancada'] = mtr(*pv('bancada')) @ mesc(e); x, f, z, a, c, d = p['obra']
    M['obra'] = mtr(*(np.array(pv('obra')) - pv('bancada'))) @ mtr(x, -f, z) @ mrot(0, 0, p['giro_obra']) @ mesc(max(a, .001), max(c, .001), max(d, .001)); return M


def globais(M):
    out = {}
    for n, pai in OSSOS: out[n] = (out[pai] if pai else np.eye(4)) @ M[n]
    return out


# ------------------------------------------------------------------ modelar: cada pedaco sabe em que osso e em que malha entra
FINURA = dict(cabeca=1.35, orelha=1.25, chapeu=1.2, braco=.95, antebraco=1., perna=.7, pe=.75, Oficio=.85)      # a conversa mostra o rosto de perto: o triangulo vai para a cabeca
PECAS, CTX = [], dict(junta='tronco', malha='Corpo', piv=(0, 0, 0), b=None)


@contextlib.contextmanager
def no(junta, malha='Corpo', piv=None):
    """Tudo que for modelado aqui dentro fica preso no osso. Com `piv`, modela no espaco do pai e gira em volta dele."""
    velho, dens = dict(CTX), Q.dens; CTX.update(junta=junta, malha=malha, piv=piv or CTX['b'].piv.get(junta, (0, 0, 0)))
    if piv: CTX['b'].piv[junta] = tuple(piv)
    Q.dens = Q.base * (FINURA['Oficio'] if malha == 'Oficio' else FINURA.get(junta.split('_')[0], 1.))
    yield
    Q.dens = dens; CTX.clear(); CTX.update(velho)


def cor(c):
    """'#RRGGBB' vira um nome na paleta; nome da paleta passa direto."""
    if c.startswith('#'): B.E.cores[c] = c
    return c


def guardar(p, alfa=None):
    if alfa is not None: p.alfa[:] = alfa
    q = p.mover(mtr(*[-x for x in CTX['piv']])); q.junta, q.malha = IND[CTX['junta']], CTX['malha']; q.solto = p; PECAS.append(q); return p


class G(GLeve):
    """O acumulador de massa, com cor em hexadecimal e superficie a escolher. fim() devolve os pedacos, para grudar coisa em cima."""
    def __init__(s, c, alfa=None): super().__init__(cor(c)); s.alfa = alfa
    def fim(s, alvo=0, voxel=.020, manchas=(), **k):
        if alvo: Q.fundido = max(60, int(alvo * (Q.dens / 18) ** 1.5)); k['fundir'] = voxel
        ps = REG.pop(super().fim(**k).name)
        for f, c, alto in manchas: ps = [manchar(p, f, c, alto) for p in ps]
        return [guardar(p, s.alfa) for p in ps]
    def fio(s, pts, r, r2=None):
        n = len(pts) - 1; rs = [r + ((r if r2 is None else r2) - r) * i / n for i in range(n + 1)]
        for i in range(n): s.membro(pts[i], pts[i + 1], rs[i], rs[i + 1])
        return s


def malha(v, t, c, alfa=None, suave=180, nome=''):
    p = Prim(v, t, cor(c), nome or c, 0, suave)
    if Q.torto: p = p.deformar(entortar)
    return guardar(p, alfa)


def liso(pts, k=2):
    """Catmull-Rom aberta: poucos pontos viram curva macia."""
    P_ = [np.asarray(p, float) for p in pts]; P_ = [2 * P_[0] - P_[1]] + P_ + [2 * P_[-1] - P_[-2]]; out = []
    for i in range(1, len(P_) - 2):
        a, b, c, d = P_[i - 1:i + 3]
        for j in range(k): t = j / k; out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out + [P_[-2]]


def loft(pts, raios, c, n=None, cima=(0, 0, 1), ponta=(1., 1.), alfa=None, k=1, manchas=(), M=None, faixas=None):
    """Rolinho com secao oval que muda ao longo do caminho: focinho, rabo, bico, asa. raios = (de lado, na altura) por ponto.
    faixas = (outra cor, funcao(quanto do caminho, 0 a 1) -> usa a outra?): aneis sem gastar triangulo."""
    ra = [(r, r) if np.isscalar(r) else r for r in raios]
    if k > 1: q = liso([(*p, *r) for p, r in zip(pts, ra)], k); pts, ra = [x[:3] for x in q], [np.maximum(x[3:], .002) for x in q]
    P_ = [np.array(p, float) for p in pts]; n = n or lados(max(max(r) for r in ra)); tg = [uni(P_[min(i + 1, len(P_) - 1)] - P_[max(i - 1, 0)]) for i in range(len(P_))]; an = []
    xs = np.cross(tg[0], cima); lado0 = [uni(xs if np.linalg.norm(xs) > .3 else np.cross(tg[0], (0, 1, 0) if abs(tg[0][1]) < .8 else (1, 0, 0)))]      # o lado acompanha a curva: sem torcer quando ela fica em pe
    for d in tg[1:]: lado0.append(uni(lado0[-1] - d * np.dot(lado0[-1], d)))
    def anel(p, d, r): x = lado0[min(range(len(tg)), key=lambda i: np.abs(tg[i] - d).sum())]; y = np.cross(x, d); return [p + x * math.cos(a) * r[0] + y * math.sin(a) * r[1] for a in np.arange(n) * 2 * math.pi / n]
    for lado, i in ((-1, 0), (1, -1)):
        r = min(ra[i]) * ponta[i]; tampas = [(P_[i] + tg[i] * lado * r * math.sin(R(a)), tg[i], np.array(ra[i]) * math.cos(R(a))) for a in ((48,) if max(ra[i]) < .05 else (32, 62))]
        if i == 0: an = [anel(*x) for x in reversed(tampas)]; polo0 = P_[0] - tg[0] * r
        else: fimt, polo1 = [anel(*x) for x in tampas], P_[-1] + tg[-1] * r
    an += [anel(p, d, r) for p, d, r in zip(P_, tg, ra)] + fimt; v = [polo0] + [x for a in an for x in a] + [polo1]; t = []; q = len(an)
    for i in range(n):
        j = (i + 1) % n; t += [(0, 1 + j, 1 + i), (len(v) - 1, 1 + (q - 1) * n + i, 1 + (q - 1) * n + j)]
        for h in range(q - 1): a, b = 1 + h * n, 1 + (h + 1) * n; t += [(a + i, a + j, b + j), (a + i, b + j, b + i)]
    v = np.array(v)
    if M is not None: v = v @ np.asarray(M)[:3, :3].T + np.asarray(M)[:3, 3]
    p = Prim(v, t, cor(c), c, 0, 180)
    if faixas:
        ini = len(an) - len(P_) - len(fimt); c2 = np.array(B.rgb(B.E.cores[cor(faixas[0])])[:3]); t0 = np.array(t); gomo = (np.where(t0 == len(v) - 1, 0, (t0 - 1) // n)).max(1)
        for i, h in enumerate(gomo):
            if faixas[1](min(1, max(0, (h - ini - .5) / max(1, len(P_) - 1))) if t[i][0] != len(v) - 1 else 1.): p.cor[i] = c2
    if Q.torto: p = p.deformar(entortar)
    for f, c2, alto in manchas: p = manchar(p, f, c2, alto)
    return guardar(p, alfa)


def concha(perfil, c, a0=0, a1=360, esc=(1, 1), n=None, pos=(0, 0, 0), alfa=None, esp=.02, manchas=(), M=None):
    """Casca aberta: gira o perfil (raio, altura) so entre dois angulos (0 = costas, positivo para a esquerda) e fecha a borda com espessura."""
    P_ = [np.array(x, float) for x in perfil]; n = n or max(6, round(lados(max(p[0] for p in P_)) * (a1 - a0) / 360)); v, t = [], []; k = len(P_)
    for i in range(n + 1):
        a = R(a0 + (a1 - a0) * i / n); d = np.array([math.sin(a) * esc[0], math.cos(a) * esc[1], 0])
        for r, z in P_: v.append(np.array(pos) + d * r + [0, 0, z])
    for i in range(n):
        for h in range(k - 1): a, b = i * (k) + h, (i + 1) * k + h; t += [(a, a + 1, b + 1), (a, b + 1, b)]
    if a1 - a0 < 359:      # beirada: o perfil entra um pouco
        for i, s in ((0, 1), (n, -1)):
            m = len(v)
            for h in range(k): q = v[i * k + h]; c0 = np.array(pos) + [0, 0, P_[h][1]]; v.append(q + uni(c0 - q + 1e-9) * esp * 2.2 + np.array([math.cos(R(a0 if i == 0 else a1)) * esc[0], -math.sin(R(a0 if i == 0 else a1)) * esc[1], 0]) * -s * esp * .5)
            for h in range(k - 1): a, b = i * k + h, m + h; f = [(a, b + 1, a + 1), (a, b, b + 1)]; t += f if s > 0 else [x[::-1] for x in f]
    v = np.array(v)
    if M is not None: v = v @ np.asarray(M)[:3, :3].T + np.asarray(M)[:3, 3]
    t = np.array(t); a = v[t]; fn = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]); fora = np.einsum('ij,ij->', fn, a.mean(1) - (np.asarray(M)[:3, 3] if M is not None else np.array(pos) + [0, 0, np.mean([p[1] for p in P_])]))
    if fora < 0: t = t[:, ::-1]
    p = Prim(v, t, cor(c), c, 0, 180, cn=normais(v, t, 180))
    if Q.torto: p = p.deformar(entortar)
    for f, c2, alto in manchas: p = manchar(p, f, c2, alto)
    return guardar(p, alfa)


@contextlib.contextmanager
def redondo(n):
    """O que se olha de perto (olho, nariz) nao pode virar hexagono."""
    v = Q.minimo; Q.minimo = n; yield; Q.minimo = v


def tampa(r, M, corte, c, esc=(1, 1, 1), alfa=None):
    """Meia bola achatada embaixo: palpebra."""
    v, t, _ = globals()['_bola_'](r, (0, 0, 0), esc); v = np.array(v); v[:, 1] = np.maximum(v[:, 1], corte * r); M = np.array(M); v = v @ M[:3, :3].T + M[:3, 3]
    return guardar(Prim(v, t, cor(c), c, 0, 50), alfa)


class Pele:
    """A superficie pronta de um ou mais pedacos: acha onde grudar olho, mancha, botao."""
    def __init__(s, ps, incl=0, centro=(0, 0, 0)):
        v, t = juntar([getattr(p, 'solto', p) for p in ps]); s.bvh = BVHTree.FromPolygons(v.tolist(), t.tolist()); s.c = V(centro); a = R(incl); s.d = V((0, math.cos(a), -math.sin(a))); s.cima = V((0, math.sin(a), math.cos(a)))
    def frente(s, x, z):
        """Ponto e normal onde (x, z) cai na pele, olhando de frente (e um pouco de cima, se `incl`)."""
        return s.raio(s.c + V((x, 0, 0)) + s.cima * z, -s.d)
    def raio(s, o, d):
        d = V(d).normalized(); p, m, _, _ = s.bvh.ray_cast(V(o) + d * 4, -d)
        if p is None: p, m, _, _ = s.bvh.find_nearest(V(o) + d * .3)
        return p, m
    def polar(s, az, el, centro=None):
        """az 0 = frente, 90 = esquerda do bicho, 180 = costas; el = altura em graus."""
        return s.raio(s.c if centro is None else V(centro), (math.sin(R(az)) * math.cos(R(el)), -math.cos(R(az)) * math.cos(R(el)), math.sin(R(el))))


def base_em(p, m, cima=(0, 0, 1), gira=0, dentro=0):
    """Matriz com Z saindo da pele e Y para cima: serve para grudar o que for."""
    z = V(m).normalized(); y = V(cima) - z * V(cima).dot(z); y = y.normalized() if y.length > 1e-3 else V((0, 1, 0)); x = y.cross(z)
    return Matrix.Translation(V(p) - z * dentro) @ Matrix((x, y, z)).transposed().to_4x4() @ Matrix.Rotation(R(gira), 4, 'Z')


def grudar(g, r, pm, esc=(1, 1, .4), gira=0, dentro=0, **k): return g.bola(r, (0, 0, 0), esc, M=base_em(*pm, gira=gira, dentro=dentro), irr=0, **k)


def pinta(lugares, r, c, lados_=6, alto=.4, alfa=None):
    """Muitas bolinhas achatadas numa malha so: pinta da angola, da onca, semente. 6 triangulos cada."""
    v, t = [], []
    for i, x in enumerate(lugares):
        p, m = x[:2]; rr = r * (x[2] if len(x) > 2 else 1); M = np.array(base_em(p, m, gira=i * 47)); b = len(v); v.append(M[:3, 3] + M[:3, 2] * rr * alto)
        for q in range(lados_): a = 2 * math.pi * q / lados_; v.append(M[:3, 3] + (M[:3, 0] * math.cos(a) + M[:3, 1] * math.sin(a)) * rr - M[:3, 2] * rr * .12)
        t += [(b, b + 1 + q, b + 1 + (q + 1) % lados_) for q in range(lados_)]
    if v: malha(v, t, c, alfa)


def bolha(*cs, suave=9, onda=.10, freq=5.):
    """Campo de manchas: positivo dentro de qualquer uma das bolas (centro, raio), com a borda meio torta."""
    c = np.array([m[0] for m in cs], float); r = np.array([m[1] for m in cs], float)
    def f(v):
        d = 1 - np.linalg.norm(v[:, None] - c, axis=2) / r; s = np.log(np.exp(d * suave).sum(1)) / suave
        return s + onda * np.array([noise.noise(V(p) * freq + V((3, 8, 1))) for p in v])
    return f


TINGIDA = 2.                                  # soma no alfa do triangulo que troca de cor, ate `separar`: a mesma peca pode ter roupa e pele


def separar(ps):
    """O que troca de cor vira pedaco a parte, porque a marca da massa (`tinge`) vale para o pedaco inteiro."""
    out = []
    for p in ps:
        m = p.alfa > TINGIDA - .5
        if not m.any(): out.append(p); continue
        q = p.copia(m); q.alfa, q.tinge = q.alfa - TINGIDA, 1.; out.append(q)
        if not m.all(): out.append(p.copia(~m))
    return out


def manchar(p, f, c, alto=.010, dentro=.008):
    """Mancha como pedaco de massa grudado: corta a malha na borda, levanta e fecha com beira redonda. Com alto = 0, so troca a cor.
    Igual a da vaca, mas guarda as cores que o pedaco ja tinha: da para por uma mancha em cima da outra."""
    if p.tinge: p = p.copia(); p.alfa, p.tinge = p.alfa + TINGIDA, 0.
    w = f(p.v); w[np.abs(w) < 1e-3] = 1e-3; vn = np.zeros_like(p.v); vn[p.t] = p.cn; v, n = [list(x) for x in p.v], [list(x) for x in vn]; topo, corte, tri, cores, alfas = {}, {}, [], [], []
    c2, a2 = np.array(B.rgb(B.E.cores[cor(c)])[:3]), SUPERFICIE.get(c, FOSCA) + TINGIDA * c.startswith('tinge')
    def novo(x, m): v.append(list(x)); n.append(list(uni(np.array(m)))); return len(v) - 1
    def pos(*fs, i, nova):
        for q in fs: tri.append(q); cores.append(c2 if nova else p.cor[i]); alfas.append(a2 if nova else p.alfa[i])
    def cima(i):
        if alto <= 0: return i
        if i not in topo: topo[i] = novo(p.v[i] + vn[i] * alto, vn[i])
        return topo[i]
    def cruza(a, b):
        k = (min(a, b), max(a, b))
        if k not in corte:
            a, b = k; t = w[a] / (w[a] - w[b]); x = p.v[a] + (p.v[b] - p.v[a]) * t; m = uni(vn[a] + (vn[b] - vn[a]) * t)
            if alto <= 0: i = novo(x, m); corte[k] = i, i, i
            else:
                fora = p.v[b] - p.v[a] if w[a] > 0 else p.v[a] - p.v[b]; fora = uni(fora - m * (fora @ m)); corte[k] = novo(x, m), novo(x - m * .002, uni(fora + m * .15)), novo(x - fora * dentro + m * alto * .92, uni(m + fora * .55))
        return corte[k]
    for i, t in enumerate(p.t):
        s = w[t] > 0
        if s.all(): pos([cima(x) for x in t], i=i, nova=True); continue
        if not s.any(): pos(list(t), i=i, nova=False); continue
        k = next(q for q in range(3) if s[q] != s[(q + 1) % 3] and s[q] != s[(q + 2) % 3]); a, b, d = t[k], t[(k + 1) % 3], t[(k + 2) % 3]; x, y = cruza(a, b), cruza(a, d)
        if s[k]: pos([cima(a), x[2], y[2]], i=i, nova=True); pos([x[0], b, d], [x[0], d, y[0]], i=i, nova=False)
        else: pos([a, x[0], y[0]], i=i, nova=False); pos([x[2], cima(b), cima(d)], [x[2], cima(d), y[2]], i=i, nova=True)
        if alto > 0: pos(*([[x[2], x[1], y[1]], [x[2], y[1], y[2]]] if s[k] else [[y[2], y[1], x[1]], [y[2], x[1], x[2]]]), i=i, nova=True)
    v, n, tri = np.array(v), np.array(n), np.array(tri); q = Prim(v, tri, np.array(cores), p.nome, p.i, 180, cn=n[tri], alfa=np.array(alfas)); q.nomecor = p.nomecor; q.tinge = p.tinge; return q


# ------------------------------------------------------------------ exportar
def modelar_bicho(b, corpos):
    limpar(); PECAS.clear(); CTX.update(b=b, junta='tronco', malha='Corpo', piv=(0, 0, 0)); b.piv = {}; modelar(corpos[b.id], b)
    b.medir(PECAS)
    rn = random.Random(sum(map(ord, b.id))); ps = [uv_cubo(p, rn) for p in PECAS]; out = []
    for j in dict.fromkeys(p.junta for p in ps):       # so corta o que fica escondido dentro do proprio osso: nenhuma pose abre buraco
        g = [p for p in ps if p.junta == j]; fixas = [p for p in g if p.malha == 'Corpo']
        for m in dict.fromkeys(p.malha for p in g):
            q = [p for p in g if p.malha == m]; r = cortar_escondidos(q, oclusores=q + (fixas if m not in ('Corpo', 'Oficio') else []), n=40, ceu=False)
            for x in r: x.malha = m; x.junta = j
            out += r
    return separar(out)


def montar(b, quadros, senta=False):
    """Parametros -> matrizes. A sola, a barriga e o rabo nunca passam do chao; sentado, a barriga encosta nele."""
    out = []; baixo = lambda M, ossos: min([(globais(M)[o] @ b.malha_do[o].T)[2].min() for o in ossos if o in b.malha_do] or [9.])
    for p in quadros:
        p = {k: x for k, x in p.items() if k not in SECOS}; M = pose(b, **p)
        for _ in range(4):
            z = baixo(M, ('tronco', 'cabeca'))
            if z > -.002 and not (senta and z > .004): break
            p['quadril'] += -z / b.u / p['sz']; M = pose(b, **p)
        for _ in range(8):                            # rabo que encosta no chao vira para cima, enquanto isso ajudar; o que faltar, sobe a raiz
            z = baixo(M, ('rabo', 'rabo2'))
            if z > -.004: break
            antes = p['rabo']; p['rabo'] = (antes[0] + 6,) + tuple(antes[1:]); N = pose(b, **p)
            if baixo(N, ('rabo', 'rabo2')) < z + .003: p['rabo'] = antes; break
            M = N
        sobe = max(0, -baixo(M, ('rabo', 'rabo2')) - .004)
        for _ in range(6):
            z = [baixo(M, ('antebraco_' + l,)) for l in 'ED']
            if min(z) > -.004: break
            p['palma'] = tuple(a + max(0, -x) * 1.1 for a, x in zip(p.get('palma', (0, 0)), z)); M = pose(b, **p)
        if sobe: M['rabo'] = mtr(0, 0, sobe * 1.05 / p['sz']) @ M['rabo']
        for l in 'ED':
            z = baixo(M, ('pe_' + l,))
            if z < 0: M['pe_' + l] = mtr(0, 0, -z) @ M['pe_' + l]
            for _ in range(20):                       # perna amassada engorda: afina ate caber entre o corpo e o chao
                if baixo(M, ('perna_' + l,)) > -.008: break
                M['perna_' + l] = M['perna_' + l] @ mesc(.86, .86, .97)
        out.append(M)
    return out


class GlbLeve(glb.Glb):
    """Faixa de animacao repetida (osso parado) usa o mesmo pedaco do arquivo."""
    def __init__(s): super().__init__(); s.ja = {}
    def faixa(s, a, tipo, **k):
        ch = tipo, a.tobytes()
        if ch not in s.ja: s.ja[ch] = s.dado(a, tipo, 5126, **k)
        return s.ja[ch]


def exportar(b, corpos, gestos, salvar=True):
    comecar(); Q.minimo, Q.bisel, Q.torto, Q.aresta = 5, 1, .010, 9.
    d = b.dens
    while d > 8:
        Q.dens = Q.base = d; ps = modelar_bicho(b, corpos); n = contar(ps)
        if n <= LIMITE: break
        print('  ', b.id, 'densidade', d, '->', n, flush=True); d = min(d - .25, round(d * (LIMITE / n) ** .7 * 4) / 4)      # chega perto num pulo so
    if os.environ.get('ONDE'):       # onde foram parar os triangulos
        q = {}
        for p in ps: k = (OSSOS[p.junta][0].replace('_D', '_E'), p.malha[:9], p.nomecor); q[k] = q.get(k, 0) + len(p.t)
        print('\n'.join('   %5d %s' % (x, ' '.join(k)) for k, x in sorted(q.items(), key=lambda x: -x[1])[:28]))
    b.malha_do = {OSSOS[j][0]: np.concatenate([np.c_[p.v, np.ones(len(p.v))] for p in ps if p.junta == j and p.malha == 'Corpo']) for j in {p.junta for p in ps if p.malha == 'Corpo'}}
    quadros = gestos.do_bicho(b); M_ = {k: montar(b, x, k == 'sentar') for k, x in quadros.items()}
    rep = {}
    for n_, M in M_['parado'][0].items(): t, _, _ = glb.decompor(M); r = M[:3, :3] / np.linalg.norm(M[:3, :3], axis=0); m = np.eye(4); m[:3, :3] = r; m[:3, 3] = t; rep[n_] = m
    G0 = globais(rep); no_lugar = lambda qs: [p.mover(G0[OSSOS[p.junta][0]]) for p in qs]; g = GlbLeve(); osso = {}; raiz = g.no(b.id.capitalize(), raiz=True)
    for n_, pai in OSSOS:
        t, q, _ = glb.decompor(glb.matriz(rep[n_])); osso[n_] = g.no(n_, raiz=False, translation=t.round(6).tolist(), rotation=q.round(7).tolist(), scale=[1, 1, 1])
        if pai: g.d['nodes'][osso[pai]].setdefault('children', []).append(osso[n_])
    ibm = np.stack([np.linalg.inv(glb.matriz(G0[n_])).T for n_, _ in OSSOS]).astype('<f4').reshape(-1, 16)
    g.d['skins'] = [dict(name='esqueleto', skeleton=osso['raiz'], joints=[osso[n_] for n_, _ in OSSOS], inverseBindMatrices=g.dado(ibm, 'MAT4', 5126))]
    corpo = no_lugar([p for p in ps if p.malha == 'Corpo']); filhos = [osso['raiz']]; tab = {}
    for nome in ('Corpo',) + SOLTAS:
        q = no_lugar([p for p in ps if p.malha == nome])
        if not q: raise SystemExit(f'{b.id}: falta {nome}')
        fora = [p for p in q if p.junta in (IND['bancada'], IND['obra'])]; m = fechar(q, .32, oclusores=corpo if nome == 'Corpo' else q if nome == 'Oficio' else corpo + q, chao=nome == 'Corpo' or bool(fora))
        tab[nome] = len(m['idx']) // 3; filhos.append(g.no(nome, raiz=False, mesh=g.malha(nome, m, pele=True), skin=0))
    g.d['nodes'][raiz]['children'] = filhos; g.d['animations'] = []
    for nome, Ms in M_.items():
        k = len(Ms); tempo = g.faixa((np.arange(k + 1) / FPS).astype('<f4').reshape(-1, 1), 'SCALAR', limites=True); an = dict(name=nome, samplers=[], channels=[]); laco = nome in gestos.LACOS
        for n_, _ in OSSOS[1:]:
            trs = [glb.decompor(glb.matriz(M[n_])) for M in Ms]; trs.append(trs[0] if laco else trs[-1])
            for c, i, tipo in (('translation', 0, 'VEC3'), ('rotation', 1, 'VEC4'), ('scale', 2, 'VEC3')):
                a = np.array([x[i] for x in trs]).round(5).astype('<f4'); an['samplers'].append(dict(input=tempo, output=g.faixa(a, tipo), interpolation='STEP')); an['channels'].append(dict(sampler=len(an['samplers']) - 1, target=dict(node=osso[n_], path=c)))
        g.d['animations'].append(an)
    if salvar: os.makedirs(PASTA, exist_ok=True); arq = os.path.join(PASTA, b.id + '.glb'); g.salvar(arq + '.tmp'); os.replace(arq + '.tmp', arq); kb = os.path.getsize(arq) / 1024
    total = sum(tab.values()); fi = medidas(b, corpo, M_, quadros); print(b.id, 'densidade', d, tab, 'total', total, '%.0f KB' % kb, 'altura %.2f' % fi['altura'], 'passada', fi['passada'], flush=True); return fi


def medidas(b, corpo, M_, quadros):
    """O que o jogo precisa saber sem abrir a malha. Metros, no eixo da Godot (x, y para cima, z para a frente)."""
    v = np.concatenate([p.v for p in corpo if not OSSOS[p.junta][0].startswith('rabo')]); f3 = lambda p: [round(float(x), 3) for x in (p[0], p[2], -p[1])]; G0 = globais(M_['parado'][0]); pe = b.anda; Gp = globais(M_['presente'][b.abraca]); braco = lambda G_, l: G_['antebraco_' + l] @ [0, 0, b.braco[1], 1]
    tr = np.concatenate([p.v for p in corpo if OSSOS[p.junta][0] in ('tronco', 'cabeca')])
    return dict(altura=round(float(v[:, 2].max()), 3), passada=round(pe, 3), **(dict(roupa=b.roupa) if b.roupa else {}), raio=round(float(np.percentile(np.abs(tr[:, 0]), 98)), 3), cabeca=f3((G0['cabeca'] @ [0, b.boca[1], b.boca[2] + .12, 1])[:3]), mao=f3(braco(G0, 'E')), abraco=f3((braco(Gp, 'E') + braco(Gp, 'D')) / 2), bancada=f3(b.piv.get('bancada', (0, 0, 0))),
                rosto={k: dict(olhos=''.join(str(int(q.get('olho', 0))) for q in x), boca=''.join(str(int(q.get('boca', 0))) for q in x)) for k, x in quadros.items() if any(q.get('olho') or q.get('boca') for q in x)}, poses={k: len(x) for k, x in quadros.items()})


IMPORTAR = {'animation/fps': '12', 'animation/remove_immutable_tracks': 'false',      # sem a segunda, osso parado perde a faixa e fica com a pose da animacao anterior
            'import_script/path': '"res://arte/moradores/laco.gd"'}


def acertar_import():
    """Acerta os .glb.import que a Godot ja criou: 12 poses por segundo, nenhuma faixa jogada fora e laco onde e laco. Depois, `godot --import` de novo."""
    for a in sorted(glob.glob(os.path.join(PASTA, '*.glb.import'))):
        velho = open(a).read(); novo = re.sub(r'(?ms)^_subresources=\{.*?(?=^gltf/)', '_subresources={}\n', velho)
        for k, v in IMPORTAR.items(): novo = re.sub(r'(?m)^' + re.escape(k) + '=.*$', lambda m: f'{k}={v}', novo)
        if novo != velho: open(a, 'w').write(novo); print('import acertado:', os.path.basename(a))


def principal(ids=()):
    import moradores_corpos as C_, moradores_gestos as Ge
    arq = os.path.join(PASTA, 'moradores.json'); fichas = json.load(open(arq)) if os.path.exists(arq) else {}; tabela = {m['id']: m for m in json.load(open(os.path.join(SAIDA, '..', 'dados', 'conteudo', 'moradores.json')))}
    ordem = list(tabela) + [i for i in C_.BICHOS if i not in tabela]
    for i in ids or ordem:
        if i not in C_.BICHOS: print(i, 'ainda nao existe'); continue
        fichas[i] = exportar(C_.BICHOS[i], C_.CORPOS, Ge)
    fichas = {i: fichas[i] for i in ordem if i in fichas}; os.makedirs(PASTA, exist_ok=True); open(arq, 'w').write('{\n' + ',\n'.join(f'"{i}": {json.dumps(x, separators=(",", ":"))}' for i, x in fichas.items()) + '\n}\n'); acertar_import()


if __name__ == '__main__':
    sys.modules['moradores'] = sys.modules['__main__']; principal(sys.argv[1:])
