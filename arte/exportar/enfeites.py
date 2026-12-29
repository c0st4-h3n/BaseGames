"""Enfeites da fazenda e da vila (enfeites.glb e enfeites.json): plantas, caminhos, sentar, luz, agua, bichos, brincar, placas e festa.

Frente de tudo = -Y do Blender = +Z da Godot, virada para a camera. Origem no meio do quadrado (ou do 2 x 2), no chao.
Cada peca e uma funcao que recebe a `Mao`; o que se mexe sai em malha separada, com a origem no eixo (tabela MEXE).
Uso: python enfeites.py [--saida PASTA] [Nome Nome*]      (com nomes, gera so essas pecas: use outra pasta)
"""
import json, os, sys, time
import numpy as np
from massa import *
import massa, glb
from fazenda import por_malha, soltar, almofada, rn3, G_
from maquinas import CORES as CORES_MAQ, polar, lista, rosto, rolo, cor

CORES = dict(CORES_MAQ, tinge2='#C9C9C9', tinge3='#9C9C9C', tinge_luz='#FFFFFF', leite='#FFFBF2', lume='#FFE08A', caule='#6FAE45', chao='#CFA074', chao2='#D4A87C', chao3='#B5845A', musgo='#7FA650', pedra2='#8B8E94', pedra3='#BCBDBC', mata='#4FA35C', mata2='#6DBB58', cacto='#4E9E6A', cacto2='#6BB77E',
             lilas='#A98AE0', roxo='#6B4A9C', uva='#5B3A86', uva2='#7A55A8', jabuticaba='#33203F', ceu='#9AD4EC', corda='#E8D3A4', rubro='#C9403C', grao='#F1C9A0', noite='#3E4A5C', azeitona='#8FA24A', casca='#8A5B3C', casca2='#6E4730', couro='#B77B4B',
             coco='#6B4630', coco2='#F7EFE0', banana='#FFD84A', cinza='#6F6A6B', gato='#6B6F7B', capivara='#A9744A', capivara2='#7E5334', melancia='#EE6A74', casca_mel='#3F9A55', casca_mel2='#BFE39A', tomate='#D9573F', turquesa='#2FA5A0')
massa.SUPERFICIE.update(tinge_luz=BRILHA, lume=BRILHA, jabuticaba=POLIDA)


class Mao:
    """Junta os pedacos por cor: `m('azul').bola(...).caixa(...)`. No `fim()` vira massa e marca o que troca de cor."""
    def __init__(s): s.g = {}

    def __call__(s, cor_, bevel=.015, nome=None, fundir=0):
        k = (nome or cor_, cor_, bevel, fundir)
        if k not in s.g: s.g[k] = G_(cor_, nome or cor_)
        return s.g[k]

    def fim(s):
        for (_, c, bv, fu), g in s.g.items():
            ob = g.fim(bevel=bv * 1.45, fundir=fu)      # massa nao tem quina viva
            if c.startswith('tinge'):
                for p in lista(ob): p.tinge = 1.
        s.g = {}


# ------------------------------------------------------------------ pedacos baratos
def onde(p, rx=0, ry=0, rz=0, e=1.): return Matrix.Translation(p) @ Matrix.Rotation(R(rz), 4, 'Z') @ Matrix.Rotation(R(ry), 4, 'Y') @ Matrix.Rotation(R(rx), 4, 'X') @ Matrix.Scale(e, 4)


def malha(v, t, cor_, nome='', M=None, suave=180, tons=None, dupla=False):
    """Malha feita a mao, com a cor trocavel marcada. `tons` = um fator por triangulo; `dupla` = tem as duas faces."""
    v = [tuple(M @ V(x)) for x in v] if M else [tuple(x) for x in v]; t = list(t)
    p = por_malha(v, t, cor_, nome or cor_, 0, suave)
    if cor_.startswith('tinge'): p.tinge = 1.
    if tons is not None: p.cor = p.cor * np.asarray(tons)[:, None]
    ps = [p]
    if dupla: q = p.copia(); q.t = p.t[:, ::-1]; q.cn = -p.cn[:, ::-1]; ps.append(q)
    soltar(ps, nome or cor_); return ps


def leque(borda, meio, cor_, nome='', M=None, **k):
    """Almofadinha de um lado so: contorno (contra o relogio, visto de cima) e o meio estufado."""
    n = len(borda); return malha(list(borda) + [meio], [(i, (i + 1) % n, n) for i in range(n)], cor_, nome, M, **k)


def grao(p, r, cor_, e=(1, 1, 1), M=None, nome='grao'):
    """Bolinha de 20 triangulos."""
    f = (1 + 5 ** .5) / 2; v = [V(x).normalized() for x in ((-1, f, 0), (1, f, 0), (-1, -f, 0), (1, -f, 0), (0, -1, f), (0, 1, f), (0, -1, -f), (0, 1, -f), (f, 0, -1), (f, 0, 1), (-f, 0, -1), (-f, 0, 1))]
    t = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    return malha([V(p) + V((x.x * r * e[0], x.y * r * e[1], x.z * r * e[2])) for x in v], t, cor_, nome, M)


def bolota(p, r, cor_, e=(1, 1, 1), M=None, n=10, k=6, nome='bolota'):
    """Bola lisa, para o que tem cara: `n` lados e `k` aneis."""
    q = [(math.sin(math.pi * i / k), -math.cos(math.pi * i / k)) for i in range(1, k)]; v = [(p[0] + r * e[0] * a * math.cos(w), p[1] + r * e[1] * a * math.sin(w), p[2] + r * e[2] * z) for a, z in q for w in (np.arange(n) + .5) * 2 * math.pi / n] + [(p[0], p[1], p[2] - r * e[2]), (p[0], p[1], p[2] + r * e[2])]; u = (k - 2) * n; o = len(v)
    return malha(v, [t for j in range(k - 2) for i in range(n) for l in [(i + 1) % n] for t in ((j * n + i, j * n + l, j * n + n + l), (j * n + i, j * n + n + l, j * n + n + i))] + [t for i in range(n) for l in [(i + 1) % n] for t in ((o - 2, l, i), (u + i, u + l, o - 1))], cor_, nome, M)


def palito(pts, r1, r2=None, cor_='madeira', n=4, M=None, ponta=True):
    """Rolinho fininho e barato: sem tampa embaixo, com biquinho na ponta."""
    P_ = [V(p) for p in pts]; k = len(P_); r2 = r1 if r2 is None else r2; v, t = [], []
    for i, p in enumerate(P_):
        d = (P_[min(i + 1, k - 1)] - P_[max(i - 1, 0)]).normalized(); a = d.cross(V((0, 0, 1)) if abs(d.z) < .9 else V((0, 1, 0))).normalized(); b = a.cross(d); r = r1 + (r2 - r1) * i / (k - 1)
        v += [p + (a * math.cos(w) + b * math.sin(w)) * r for w in np.arange(n) * 2 * math.pi / n + .4]
    for q in range(k - 1):
        for i in range(n): j = (i + 1) % n; a, b = q * n, (q + 1) * n; t += [(a + i, b + j, a + j), (a + i, b + i, b + j)]
    if ponta: v.append(P_[-1] + (P_[-1] - P_[-2]).normalized() * r2 * .7); t += [((k - 1) * n + i, len(v) - 1, (k - 1) * n + (i + 1) % n) for i in range(n)]
    return malha(v, t, cor_, 'palito', M)


def placa(dim, cor_, M, fofo=.25, nome='placa', suave=60):
    """Tabuinha: topo com a beirada chanfrada, sem fundo. Z local = para fora. Grossa e fofa: canto redondo tambem."""
    x, y, z = dim[0] / 2, dim[1] / 2, dim[2]; c = min(x, y, z * 1.4) * fofo * 2
    if fofo >= .3 and z >= .03 and min(x, y) > .06:
        b = [(-x + c, -y), (x - c, -y), (x, -y + c), (x, y - c), (x - c, y), (-x + c, y), (-x, y - c), (-x, -y + c)]; e = c * .8; f = [(p * (1 - e / x), q * (1 - e / y)) for p, q in b]
        return malha([(*p, 0) for p in b] + [(*p, z * .62) for p in b] + [(*p, z) for p in f], [t for k in (0, 8) for i in range(8) for j in [(i + 1) % 8] for t in ((k + i, k + j, k + 8 + j), (k + i, k + 8 + j, k + 8 + i))] + [(16, 16 + i, 17 + i) for i in range(1, 7)], cor_, nome, M, 75)
    v = [(-x, -y, 0), (x, -y, 0), (x, y, 0), (-x, y, 0), (-x, -y, z * .6), (x, -y, z * .6), (x, y, z * .6), (-x, y, z * .6), (-x + c, -y + c, z), (x - c, -y + c, z), (x - c, y - c, z), (-x + c, y - c, z)]
    t = []
    for a in (0, 4):
        for i in range(4): j = (i + 1) % 4; t += [(a + i, a + j, a + 4 + j), (a + i, a + 4 + j, a + 4 + i)]
    return malha(v, t + [(8, 9, 10), (8, 10, 11)], cor_, nome, M, suave)


def curva(pts, k=2):
    """Passa uma curva macia pelos pontos (Catmull-Rom), `k` trechos entre dois pontos."""
    P_ = [V(p) for p in pts]; Q_ = [P_[0] * 2 - P_[1]] + P_ + [P_[-1] * 2 - P_[-2]]; r = []
    for i in range(len(P_) - 1):
        a, b, c, d = Q_[i:i + 4]
        for j in range(k): t = j / k; r.append((b * 2 + (c - a) * t + (a * 2 - b * 5 + c * 4 - d) * t * t + (b * 3 - a - c * 3 + d) * t ** 3) / 2)
    return r + [P_[-1]]


# ------------------------------------------------------------------ plantas em pedacos
def flor(p, cor_, r, tomba=25, az=0, n=5, miolo='ipe', larga=1., M=None):
    """Flor aberta: petala estufada com a beirada propria, miolo de bolinha. Olha para cima e para a frente."""
    M = (M or Matrix()) @ onde(p, tomba, 0, az); ps, h = [], math.pi / n
    for i in range(n):
        a = 2 * h * i + math.pi / 2; q = lambda d, f, z: (f * r * math.cos(a + d * h * larga), f * r * math.sin(a + d * h * larga), z * r); g = 1 + .10 * math.sin(i * 2.4 + az)
        b = [q(-.95, .30, 0), q(-.80, .74 * g, -.05), q(-.30, g, -.08), q(.30, g, -.08), q(.80, .74 * g, -.05), q(.95, .30, 0)] if n < 7 else [q(-.92, .28, 0), q(-.86, .84 * g, -.05), q(-.35, g, -.08), q(.35, g, -.08), q(.86, .84 * g, -.05), q(.92, .28, 0)]
        ps += leque(b, q(0, .64, .15), cor_, 'petala', M)
    c = [(.30 * r * math.cos(w), .30 * r * math.sin(w), .05 * r) for w in np.arange(6) * math.pi / 3]; leque(c, (0, 0, .27 * r), miolo, 'miolo', M)


def rosa(p, cor_, r, tomba=25, az=0, M=None):
    """Rosa enroladinha: aneis de petala girados, cada vez mais fechados."""
    M = (M or Matrix()) @ onde(p, tomba, 0, az); v, t, tom = [], [], []; n = 5
    for k, (f, z, g) in enumerate(((.55, -.20, 0), (1.0, .18, 0), (.70, .44, .5), (.62, .30, .5), (.36, .52, 0))):
        v += [(r * f * (1 + .07 * math.sin(i * 2.1 + k)) * math.cos(2 * math.pi * (i + g) / n), r * f * math.sin(2 * math.pi * (i + g) / n), r * z) for i in range(n)]
    for k in range(4):
        for i in range(n): j = (i + 1) % n; a, b = k * n, (k + 1) * n; t += [(a + i, a + j, b + j), (a + i, b + j, b + i)]; tom += [(.86, 1., .70, .95)[k]] * 2
    v.append((0, 0, r * .36)); t += [(4 * n + i, 4 * n + (i + 1) % n, len(v) - 1) for i in range(n)]; tom += [.66] * n; malha(v, t, cor_, 'rosa', M, 70, tom)


def na_bola(c, r, az, el):
    """Ponto na casca de uma bola e o jeito de virar uma flor para fora dali."""
    d = V((math.cos(R(el)) * math.cos(R(az)), math.cos(R(el)) * math.sin(R(az)), math.sin(R(el)))); e = V(r if hasattr(r, '__len__') else (r,) * 3); return V(c) + V((d.x * e.x, d.y * e.y, d.z * e.z)), dict(tomba=90 - el, az=az + 90)


def fronde(p0, az, comp, larg, sobe, cai, cor_, n=5, serra=.45, telhado=.25, tons=(1, .86), M=None, dupla=True):
    """Folha comprida que arqueia: serrada (samambaia, coqueiro) ou larga (bananeira). Vale dos dois lados."""
    p0, a = V(p0), R(az); d, l = V((math.cos(a), math.sin(a), 0)), V((-math.sin(a), math.cos(a), 0)); v, t, tom = [], [], []; m = 2 * n
    for i in range(m + 1):
        k = i / m; w = larg * math.sin(math.pi * min(1, .16 + .84 * k)) ** .7 * (1 if i % 2 else serra) if i < m else 0; c = p0 + d * comp * (k - .12 * k * k) + V((0, 0, sobe * k - cai * k * k)); q = V((0, 0, -w * telhado)); atras = d * -.35 * w * (0 if i % 2 else 1)
        v += [c - l * w + q + atras, c, c + l * w + q + atras]
    for i in range(m):
        q = 3 * i; b = q + 3; t += [(q, b + 1, q + 1), (q, b, b + 1), (q + 1, b + 2, q + 2), (q + 1, b + 1, b + 2)]; tom += [tons[0]] * 2 + [tons[1]] * 2
    malha(v, t, cor_, 'fronde', M, 180, tom, dupla)


def pote(m, c1, c2, r, h, p=(0, 0, 0), segs=12, terra='terra_media'):
    """Vaso bojudo com borda e terra."""
    m(c1, .02).torno([(0, 0), (.70 * r, 0), (.98 * r, .40 * h), (.92 * r, .80 * h), (0, .80 * h)], pos=p, segs=segs); m(c2).torno([(.80 * r, .76 * h), (1.05 * r, .78 * h), (1.08 * r, .98 * h), (.86 * r, h), (.80 * r, .86 * h)], pos=p, segs=segs)
    m(terra, 0).cone(.87 * r, .84 * r, .03, (p[0], p[1], p[2] + .84 * h), segs=segs - 2)


def aro(p, r0, r1, h, cor_, n=12, bojo=.012, M=None, giro=0.):
    """Fita em volta de um vaso, barril ou poste: so a face de fora."""
    v = [(p[0] + r * math.cos(w), p[1] + r * math.sin(w), p[2] + z) for r, z in ((r0 - .004, -.004), (r0 + bojo, .15 * h), (r1 + bojo, .85 * h), (r1 - .004, h + .004)) for w in np.arange(n) * 2 * math.pi / n + giro]
    malha(v, [t for q in range(3) for i in range(n) for j in [(i + 1) % n] for t in ((q * n + i, q * n + j, q * n + n + j), (q * n + i, q * n + n + j, q * n + n + i))], cor_, 'aro', M, 60)


def monte(p, rx, ry, h, cor_, n=12, seme=0):
    """Montinho baixo de terra, areia ou musgo, de beirada torta."""
    v = [(p[0] + rx * f * (1 + .10 * rn3((3 * math.cos(w), 3 * math.sin(w), seme), .7)) * math.cos(w), p[1] + ry * f * (1 + .10 * rn3((3 * math.cos(w), 3 * math.sin(w), seme), .7)) * math.sin(w), p[2] + z) for f, z in ((1, -.012), (.80, h * .72)) for w in np.arange(n) * 2 * math.pi / n] + [(p[0], p[1], p[2] + h)]
    malha(v, [t for i in range(n) for j in [(i + 1) % n] for t in ((i, j, n + j), (i, n + j, n + i), (n + i, n + j, 2 * n))], cor_, 'monte')


def capim(p, cor_='verde_folha', n=4, r=.05, alt=.14, giro=0):
    """Tufinho: laminas gordas abertas em leque."""
    for i in range(n): a = giro + 360 * i / n; b = polar(r * .5, a); f = polar(r * 1.9, a); palito([(p[0] + b[0], p[1] + b[1], p[2] - .01), (p[0] + f[0], p[1] + f[1], p[2] + alt * (.8 + .3 * (i % 2)))], .024, .008, cor_, 3)


def joaninha(M):
    grao((0, 0, .022), .042, 'rubro', (1, 1.15, .75), M); grao((0, -.045, .018), .022, 'olho', (1.1, .8, .9), M)
    for x, y in ((-.020, .005), (.020, .015)): grao((x, y, .050), .010, 'olho', (1, 1, .5), M)


def abelha(M):
    """Gordinha, listrada, com asa de papel."""
    grao((0, .02, 0), .052, 'amarelo', (1, 1.25, 1), M); grao((0, -.048, .008), .036, 'olho', (1, .9, 1), M); grao((0, .040, .002), .0535, 'casca2', (1, .32, 1), M)
    for s in (-1, 1): leque([(s * .010, -.01, .045), *[(s * (.03 + x), y, .085 + z) for x, y, z in (((.0, -.035, .0), (.055, -.03, .03), (.075, .01, .04), (.035, .035, .02)) if s > 0 else ((.035, .035, .02), (.075, .01, .04), (.055, -.03, .03), (.0, -.035, .0)))]], (s * .055, .0, .115), 'leite', 'asa', M, dupla=True)


# ------------------------------------------------------------------ plantas
def vaso_girassol(m):
    pote(m, 'azul', 'azul2', .25, .36); m('caule', .0, 'talo').membro((0, 0, .28), (.035, .03, .60), .036, segs=6).membro((.035, .03, .60), (0, 0, .88), .036, segs=6); f = m('verde_folha', 0)
    f.folha((.03, .02, .46), 338, .34, .115, .16, .16, n=3, dobra=.35).folha((.03, .02, .55), 205, .33, .115, .17, .15, n=3, dobra=.35).folha((0, 0, .32), 100, .22, .09, .12, .14, n=3, dobra=.35)
    flor((.215, -.12, .47), 'amarelo', .115, 40, 18, 8, 'madeira'); palito([(.06, -.02, .30), (.17, -.07, .37), (.215, -.10, .46)], .020, .018, 'caule')
    for a in (238, 270, 302): p = polar(.250, a, .165); grao(p, .030, 'amarelo', (1, .5, 1), None)


def vaso_girassol_flor(m):
    """A cabeca do girassol, sorrindo. Origem no pescoco: vira para o sol."""
    M = onde((0, -.055, .085), -36); F = M @ Matrix.Rotation(R(90), 4, 'X'); n = 13
    for i in range(n):
        a = 2 * math.pi * i / n; L = F @ Matrix.Rotation(a, 4, 'Z'); g = 1 + .07 * math.sin(i * 2.6); b = [(-.028, .115, 0), (.028, .115, 0), (.062, .215, -.004), (.0, .335 * g, -.022), (-.062, .215, -.004)]
        leque(b, (0, .22, .036), 'amarelo' if i % 2 else 'ipe', 'petala', L); leque([(x, y, z) for x, y, z in b[::-1]], (0, .21, -.03), 'ipe', 'petala2', L)
    m('casca', 0).bola(.168, (0, .01, 0), (1, .42, 1), M=M, irr=0); m('verde_folha', 0).cone(.15, .05, .06, (0, .035, 0), (-90, 0, 0), segs=8, M=M); palito([(0, 0, -.03), (0, .01, .07)], .034, .034, 'caule', 5); m.fim(); rosto(M @ Matrix.Translation((0, .012, .01)), .160, .46, .17)
    for s in (-1, 1): grao((s * .100, -.052, -.022), .026, 'bochecha', (1.1, .5, .9), M)


def canteiro_margarida(m):
    t = m('madeira2', .02); t.caixa((.93, .075, .20), (0, -.325, .10), (0, 0, 0)).caixa((.93, .075, .19), (0, .30, .095)).caixa((.07, .60, .18), (-.43, -.01, .09)).caixa((.07, .60, .18), (.43, -.01, .09)); m('terra_media', 0).caixa((.84, .60, .06), (0, 0, .13))
    for x, y in ((-.44, -.33), (.44, -.33), (-.44, .30), (.44, .30)): m('madeira', .012).caixa((.075, .085, .25), (x, y, .125))
    for i, (x, y, z, r, tb, az) in enumerate(((-.29, -.17, .40, .150, 42, -14), (.02, -.20, .36, .135, 46, 4), (.30, -.16, .42, .145, 40, 14), (-.16, .06, .60, .150, 34, -8), (.16, .05, .64, .160, 32, 8), (-.36, .18, .52, .120, 28, -20), (.37, .17, .56, .125, 28, 20))):
        flor((x, y, z), 'tinge', r, tb, az, 8); palito([(x * .85, y + .09, .14), (x, y + .045, z - .02)], .018, .016, 'caule', 3)
    f = m('mata2', 0)
    for x, y, a in ((-.30, -.08, 230), (-.02, -.06, 300), (.26, -.05, 250), (.10, .16, 30), (-.18, .18, 150)): f.folha((x, y, .15), a, .20, .075, .15, .13, n=3, dobra=.3)
    for x, y, a in ((-.22, -.425, 30), (-.10, -.44, 100), (.21, -.43, 160)): leque([(-.02, -.035, 0), (.02, -.035, 0), (.028, .02, .004), (0, .045, .004), (-.028, .02, .004)], (0, 0, .016), 'tinge', 'caida', onde((x, y, .004), 0, 0, a))      # bem-me-quer
    joaninha(onde((.24, -.33, .200), 0, 0, 60))


def canteiro_rosa(m):
    for i in range(10): a = 36 * i + 8; r = .40 + .015 * math.sin(i * 3); m(('pedra', 'pedra3', 'pedra2')[i % 3], 0).bola(.105, polar(r - .02, a, .045), (1.15, .85, .80), (0, 0, a + 90), irr=.05)
    m('terra_media', 0).cone(.37, .33, .09, (0, 0, .0), segs=10); c, r = (0, .02, .20), (.335, .32, .30); m('mata', 0).bola(.32, c, (1.02, .98, .94), irr=.05); m.fim()
    for i, (a, e) in enumerate(((270, 30), (225, 42), (315, 40), (190, 22), (350, 24), (275, 72), (160, 50), (20, 52), (90, 45))): p, k = na_bola(c, r, a, e); rosa(p, 'tinge', .112 if i % 2 else .100, **k)
    for a, e in ((248, 14), (293, 12), (205, 60), (330, 62), (250, 56), (295, 54)): p, k = na_bola(c, (.32, .31, .29), a, e); M = onde(p, k['tomba'] - 20, 0, k['az']); leque([(-.035, -.05, 0), (.035, -.05, 0), (.045, .02, 0), (0, .085, .0), (-.045, .02, 0)], (0, 0, .03), 'mata2', 'folhinha', M)


def espiga_flor(p, alto, r, cor_, tb, az):
    """Espiga de lavanda: carocinhos empilhados."""
    n = 4; M = onde(p, tb, 0, az); v, t, tom = [(0, 0, -.01)], [], []; an = ((.95, .10), (.55, .26), (1.0, .40), (.55, .56), (.82, .68), (.42, .82))
    for k, (f, z) in enumerate(an): v += [(r * f * math.cos(2 * math.pi * (i + .5 * (k // 2)) / n), r * f * math.sin(2 * math.pi * (i + .5 * (k // 2)) / n), alto * z) for i in range(n)]
    v.append((0, 0, alto)); u = len(v) - 1
    for i in range(n):
        j = (i + 1) % n; t += [(0, 1 + j, 1 + i), (u, 1 + 5 * n + i, 1 + 5 * n + j)]; tom += [.8, 1]
        for q in range(5): a, b = 1 + q * n, 1 + (q + 1) * n; t += [(a + i, a + j, b + j), (a + i, b + j, b + i)]; tom += [.78 if q % 2 else 1.] * 2
    malha(v, t, cor_, 'lavanda', M, 180, tom)


def canteiro_lavanda(m):
    m('madeira2', .02).torno([(0, 0), (.34, 0), (.41, .24), (.36, .25), (.34, .18), (0, .18)], segs=10); aro((0, 0, .035), .350, .362, .05, 'metal2', 10); aro((0, 0, .150), .384, .398, .05, 'metal2', 10); m('musgo', 0).bola(.33, (0, 0, .19), (1, 1, .42), irr=.06)
    for i, (r, a, h, e) in enumerate(((.02, 90, .46, 1.1), (.15, 262, .38, 1.05), (.17, 325, .40, 1), (.17, 205, .41, 1.05), (.17, 60, .46, 1), (.18, 130, .47, 1.05), (.29, 236, .26, .95), (.28, 283, .24, 1), (.30, 325, .27, .9), (.31, 190, .30, .95), (.32, 5, .31, .95))[:10]):
        tb = 4 + r * 80; x, y, _ = polar(r, a); q = polar(r + (h - .2) * math.tan(R(tb)), a); palito([(x, y, .20), (q[0], q[1], h + .03)], .018, .016, 'caule', 3, ponta=False); espiga_flor((q[0], q[1], h), .29 * e, .072 * e, 'tinge', tb, a + 90)
    abelha(onde((.13, -.31, .66), 12, 0, 40, 1.25))


def roseira(m):
    m('casca', 0).membro((0, 0, -.02), (.03, .01, .32), .055, segs=6).membro((.03, .01, .32), (-.01, 0, .62), .055, segs=6); m('casca', 0, 'galho').membro((0, 0, .5), (-.17, -.02, .74), .034, .026, segs=5); c, r = (0, .02, .96), (.40, .38, .37)
    m('mata', 0).bola(.37, c, (1.03, .97, .95), irr=.045); m('mata', 0).bola(.20, (-.24, -.06, .76), irr=.03).bola(.19, (.25, -.03, .78), irr=.03); monte((0, 0, 0), .29, .26, .07, 'terra_media'); m.fim()
    for i, (a, e) in enumerate(((270, 18), (232, 30), (308, 30), (196, 12), (344, 12), (268, 56), (215, 66), (325, 66), (150, 36), (30, 36), (90, 55), (90, 12))): p, k = na_bola(c, r, a, e); rosa(p, 'tinge', (.118, .098, .108)[i % 3], **k)
    rosa((-.33, -.20, .74), 'tinge', .085, 60, -50); rosa((.35, -.16, .76), 'tinge', .085, 60, 60); capim((.17, -.13, .02), 'mata2', 4, .04, .12); capim((-.17, -.10, .02), 'mata2', 4, .04, .10, 40)
    for x, y, a in ((-.05, -.29, 20), (.29, -.27, 130)): leque([(-.03, -.03, 0), (.03, -.03, 0), (.035, .025, 0), (0, .04, 0), (-.035, .025, 0)], (0, 0, .018), 'tinge', 'caida', onde((x, y, .004), 0, 0, a))


def caracol(M):
    grao((0, 0, .055), .060, 'barro', (1, .62, 1), M); grao((.004, -.030, .058), .030, 'saco', (1, .5, 1), M); palito([(.085, 0, .012), (-.03, 0, .014), (-.095, 0, .035)], .022, .020, 'grao', 4, M)
    for y in (-.012, .012): palito([(-.095, y * .5, .04), (-.115, y * 1.6, .085)], .006, .008, 'grao', 3, M)


def arco_flor(m):
    q = [(-.40, 0, -.02), (-.41, 0, .45), (-.40, 0, .92)] + [(-.40 * math.cos(R(a)), 0, .92 + .43 * math.sin(R(a))) for a in (30, 60, 90, 120, 150)] + [(.40, 0, .92), (.41, 0, .45), (.40, 0, -.02)]; g = m('leite', 0)
    for a, b in zip(q, q[1:]): g.membro(a, b, .036, segs=5)
    for z in (.28, .58):
        for s in (-1, 1): palito([(s * .47, -.03, z), (s * .345, -.035, z + .04)], .020, .020, 'leite')
    f = m('mata', 0)
    for i, (x, y, z, r) in enumerate(((-.39, -.01, .62, .095), (-.40, .01, .90, .115), (-.33, 0, 1.13, .12), (-.17, .01, 1.29, .115), (.02, 0, 1.36, .125), (.20, .01, 1.28, .115), (.34, 0, 1.10, .12), (.39, -.01, .84, .105))): f.bola(r, (x, y, z), (1, .9, .95), irr=.03)
    m.fim()
    for i, (x, y, z, r, tb, az) in enumerate(((-.37, -.09, .72, .085, 66, -10), (-.42, -.07, 1.00, .10, 60, -28), (-.26, -.10, 1.23, .105, 50, -14), (-.05, -.10, 1.38, .115, 44, -4), (.15, -.10, 1.35, .10, 46, 8), (.33, -.09, 1.19, .11, 54, 22), (.42, -.08, .95, .095, 60, 20), (.36, -.09, .74, .075, 66, 8), (.05, .10, 1.42, .095, -36, 0), (-.25, .10, 1.24, .09, -48, 10), (.32, .10, 1.14, .09, -52, -12))): flor((x, y, z), 'tinge' if i % 3 else 'leite', r, tb, az, 5)
    capim((-.37, -.10, 0), 'mata2', 4, .05, .15); capim((.38, -.09, 0), 'mata2', 4, .05, .13, 30); caracol(onde((.06, -.05, 0), 0, 0, 14, 1.25))


def cacto(m):
    pote(m, 'vaso', 'vaso2', .27, .32); aro((0, 0, .115), .268, .272, .05, 'leite', 12); g = m('cacto', 0)
    g.torno([(0, .26), (.13, .27), (.185, .42), (.195, .66), (.175, .86), (.105, .98), (0, 1.02)], gomos=8, amp=.16)
    for s, z, h, r in ((-1, .56, .28, .082), (1, .68, .22, .074)): g.membro((s * .14, 0, z), (s * .31, -.01, z + .02), r, segs=7).membro((s * .31, -.01, z + .02), (s * .345, -.01, z + h), r, segs=7)
    m.fim(); flor((.02, -.05, 1.03), 'petala', .125, 26, 10, 6); flor((-.35, -.04, .92), 'petala', .070, 30, -20, 5); rosto(onde((0, .0, .68), -6), .190, .97, .125)
    for s in (-1, 1): grao((s * .118, -.145, .640), .026, 'bochecha', (1.1, .5, .8))
    for x, z in ((-.09, .86), (.075, .90), (-.13, .50), (.12, .47), (0, .52), (.145, .77), (-.15, .75)):
        y = -math.sqrt(max(0, .196 ** 2 - x * x)) * (1 if z < .8 else .85) + .004; palito([(x, y + .01, z), (x * 1.1, y - .035, z + .012)], .010, .003, 'semente', 3)
    grao((.27, -.30, .035), .06, 'pedra', (1.2, .9, .7)); grao((.37, -.22, .025), .04, 'pedra3', (1, .9, .8))


def bromelia(m):
    """Num toco da mata, com uma perereca de tocaia."""
    m('casca', .02).torno([(0, 0), (.29, 0), (.245, .09), (.235, .28), (0, .28)], segs=9); m('saco', 0).cone(.205, .200, .015, (0, 0, .275), segs=9)
    for a in (208, 322): palito([polar(.20, a, .10), polar(.32, a, .02), polar(.42, a + 6, -.01)], .060, .030, 'casca', 4)
    m('musgo', 0).bola(.10, (-.19, -.12, .26), (1.3, 1, .45), irr=.03)
    for n, c, w, s, cai, z, cor_, t0 in ((8, .40, .095, .30, .40, .28, 'mata', 4), (6, .32, .090, .38, .26, .30, 'mata2', 26), (5, .21, .080, .36, .12, .32, 'petala', 18)):
        for i in range(n): a = 360 * i / n + t0; fronde(polar(.03, a, z), a, c, w, s, cai, cor_, 2, .92, -.35, (1, .88), dupla=n != 5)
    grao((0, 0, .54), .070, 'rubro', (1, 1, 1.9)); [grao(polar(.055, a, .59 + .05 * (a % 2)), .034, 'amarelo', (1, 1, 1.4)) for a in (15, 135, 255)]
    M = onde((.245, -.285, .015), 0, 0, 24, 1.35)
    bolota((0, -.005, .055), .070, 'turquesa', (1.15, 1.10, .86), M, 8, 4); [(grao((s * .038, -.050, .118), .026, 'amarelo', (1, 1, 1), M), grao((s * .042, -.074, .121), .012, 'olho', (1, .6, 1.2), M), grao((s * .070, -.035, .014), .026, 'laranja', (1, 1.4, .6), M)) for s in (-1, 1)]


def samambaia(m):
    """Cabeleira que transborda do vaso."""
    m('leite', .02, 'inteiro_vaso').torno([(0, 0), (.13, 0), (.20, .17), (.225, .40), (.19, .41), (0, .38)], segs=11); aro((0, 0, .13), .188, .206, .10, 'azul', 11, .010); monte((0, 0, .39), .20, .20, .12, 'mata', 8)
    for k, (n, c, w, s_, cai, z, co, d) in enumerate(((10, .46, .090, .58, .86, .39, 'mata', 5), (8, .38, .088, .66, .70, .42, 'mata2', 5), (5, .22, .080, .56, .30, .44, 'copa_luz', 3))):
        for i in range(n): a = 360 * (i + .5 * k) / n + 6 * math.sin(i * 3 + k) + 90; fronde(polar(.05, a, z), a, c * (1 + .05 * math.sin(i * 5)), w, s_, cai * (1 + .10 * math.sin(i * 2.7 + k)), co, d, .42, .25, dupla=False)


def muda_ipe(m):
    monte((0, 0, 0), .31, .30, .06, 'terra_media', 10)
    for i in range(11): a = 360 / 11 * i + 5; grao(polar(.31, a, .035), .085 + .012 * math.sin(i * 2), ('pedra', 'pedra3', 'pedra2')[i % 3], (1, 1, .78))
    m('casca', 0).membro((0, 0, 0), (.02, 0, .34), .046, segs=6).membro((.02, 0, .34), (-.01, .0, .70), .046, segs=6); palito([(-.115, .0, -.02), (-.10, .0, .62)], .026, .024, 'madeira2', 5); palito([(-.125, -.035, .47), (.035, -.055, .50)], .020, .020, 'rubro'); palito([(.01, 0, .62), (.17, -.02, .84)], .028, .020, 'casca'); palito([(0, 0, .60), (-.16, .02, .80)], .026, .018, 'casca')
    c = m('tinge', 0); b = ((0, .02, 1.02, .255), (-.235, -.03, .87, .165), (.235, -.05, .90, .175), (.05, -.14, .84, .145)); [c.bola(r, (x, y, z), (1, .95, .86), irr=.055) for x, y, z, r in b]; m.fim()
    for i, (q, a, e, r) in enumerate(((0, 262, 38, .090), (0, 215, 50, .080), (0, 318, 46, .085), (1, 250, 30, .080), (2, 290, 32, .085), (3, 265, 28, .075), (0, 60, 40, .085), (0, 130, 45, .08), (2, 350, 20, .07), (1, 180, 25, .07))): x, y, z, s = b[q]; p, k = na_bola((x, y, z), (s, s * .95, s * .86), a, e); flor(p, 'tinge', r, k['tomba'], k['az'], 5, 'laranja')
    for x, y, r in ((-.16, -.40, .055), (.14, -.41, .060), (.38, -.24, .050)): flor((x, y, .014), 'tinge', r, 8, x * 200, 5, 'laranja')


def jabuticabeira(m):
    g = m('grao', 0); m('grao', 0, 'tronco').membro((0, 0, -.02), (.0, .0, .26), .118, .092, segs=9); g.membro((-.02, 0, .22), (-.19, -.01, .74), .076, .056, segs=8).membro((.02, 0, .20), (.18, -.02, .72), .078, .056, segs=8); m('grao', 0, 'meio').membro((0, .03, .24), (.0, .05, .74), .062, .05, segs=7)
    for x, y, z, r in ((.045, -.092, .12, .034), (-.15, -.058, .52, .030), (.105, -.075, .40, .028)): leque([(x + r * math.cos(w), y - .010, z + 1.4 * r * math.sin(w)) for w in np.arange(6) * math.pi / 3], (x, y - .018, z), 'barro', 'casca_solta')
    b = ((0, .06, 1.10, .30), (-.24, -.01, .95, .20), (.24, -.02, .97, .21)); c = m('mata', 0); [c.bola(r, (x, y, z), (1.05, .98, .78), irr=.05) for x, y, z, r in b]; m('mata2', 0).bola(.20, (-.05, -.02, 1.27), (1.25, 1.1, .5), irr=.04); m.fim()
    P0 = lambda s, k: V((s * (.02 + .165 * k), -.01, .21 + .52 * k)); rn = random.Random(4)
    for s, k, d in ((-1, .10, -.6), (-1, .28, .5), (-1, .34, -.7), (-1, .52, .1), (-1, .62, -.9), (-1, .76, .6), (-1, .86, -.3), (1, .08, .7), (1, .22, -.5), (1, .40, .6), (1, .50, -.4), (1, .64, .3), (1, .74, -.8), (1, .88, .1)): r = .080 - .018 * k; p = P0(s, k); grao(p + V((r * d, -r * math.sqrt(1 - d * d), 0)), .044 + .006 * rn.random(), 'jabuticaba')
    for x, y, z in ((-.06, -.105, .07), (.02, -.118, .20), (-.055, -.09, .27), (.075, -.10, .05), (-.02, -.02, .62)): grao((x, y, z), .046, 'jabuticaba')
    for x, y in ((-.27, -.20), (-.19, -.29), (.26, -.24)): grao((x, y, .035), .042, 'jabuticaba')
    M = onde((.30, -.10, 0)); m('palha', .01).torno([(0, 0), (.095, 0), (.125, .10), (.10, .105), (.09, .06), (0, .06)], M=M, segs=9); m.fim(); [grao((x, y, .10), .046, 'jabuticaba', M=M) for x, y in ((-.045, -.03), (.045, -.02), (0, .045))]


def coqueiro(m):
    monte((0, .01, 0), .45, .42, .07, 'areia', 14); q = [(-.10, .04, -.02), (-.13, .04, .32), (-.10, .04, .66), (-.03, .04, 1.00), (.06, .04, 1.32)]
    for i, (a, b) in enumerate(zip(q, q[1:])):
        A, D = V(a), V(b)
        for k in range(2): p, w = A.lerp(D, k / 2), A.lerp(D, (k + 1) / 2); r = .100 - .0050 * (2 * i + k); m('casca' if (2 * i + k) % 2 else 'couro', .012, f'tronco{(2 * i + k) % 2}').cone(r * .90, r * 1.06, (w - p).length + .012, (0, 0, 0), segs=7, M=Matrix.Translation(p) @ (w - p).to_track_quat('Z', 'Y').to_matrix().to_4x4())
    t = V(q[-1])
    for i, (a, c, s, cai) in enumerate(((222, .54, .32, .66), (312, .50, .32, .66), (348, .42, .34, .60), (28, .42, .40, .52), (72, .46, .44, .48), (116, .48, .42, .50), (154, .52, .36, .56), (190, .54, .32, .60))): fronde(t + V((0, 0, .02)), a, c, .100, s, cai, 'mata' if i % 2 else 'mata2', 4, .62, .55)
    m('coco', 0).bola(.085, t + V((-.115, -.09, -.10)), irr=0).bola(.085, t + V((.055, -.135, -.10)), irr=0).bola(.080, t + V((-.045, -.150, -.20)), irr=0); m.fim()
    M = onde((.20, -.27, .055), -14, 0, 20); v = [((.095 if i % 2 == 0 else .040) * math.sin(math.pi * i / 5), (.095 if i % 2 == 0 else .040) * math.cos(math.pi * i / 5), 0) for i in range(10)][::-1]; leque(v, (0, 0, .036), 'laranja', 'estrela', M)      # estrela-do-mar
    grao((-.28, -.22, .045), .050, 'leite', (1.2, .9, .7)); capim((.12, .16, .06), 'mata2', 4, .04, .14)


def bananeira(m):
    """Mae e filha, uma cochichando com a outra."""
    m('mata2', 0).membro((-.05, .10, -.02), (-.06, .09, .42), .092, .078, segs=7).membro((-.06, .09, .42), (-.09, .08, .82), .078, .046, segs=7).membro((.31, .0, -.02), (.25, .0, .42), .056, .036, segs=6); aro((-.055, .10, .15), .086, .084, .08, 'banana', 7, .010); monte((.03, .02, 0), .43, .34, .06, 'terra_media', 12)
    for i, (a, c, s, cai, w) in enumerate(((236, .46, .40, .78, .105), (330, .52, .44, .80, .105), (190, .40, .52, .74, .105), (20, .50, .54, .74, .105), (72, .38, .62, .62, .10), (128, .40, .60, .66, .10), (282, .34, .62, .40, .09))): fronde((-.09, .07, .76), a, c, w, s, cai, 'mata' if i % 2 else 'copa_luz', 4, .80, .45, (1, .80), dupla=i != 6)
    for i, (a, c, s, cai) in enumerate(((205, .24, .40, .42), (300, .24, .36, .44), (35, .22, .46, .36), (120, .22, .46, .30))): fronde((.25, .0, .37), a, c, .070, s, cai, 'copa_luz' if i % 2 else 'mata2', 2, .80, .45, (1, .80))
    palito([(-.05, .0, .78), (.03, -.17, .78), (.05, -.22, .60)], .028, .022, 'caule', 4)      # cacho com o coracao roxo
    for k, (z, n, r) in enumerate(((.66, 5, .080), (.55, 5, .074))):
        for i in range(n): a = 360 * i / n + 36 * k + 200; c = V((.05, -.22, z)); palito([c + V(polar(r * .4, a, -.03)), c + V(polar(r * 1.35, a, .0)), c + V(polar(r * 1.40, a, .07))], .036, .018, 'banana', 4)
    grao((.05, -.225, .43), .055, 'uva2', (.9, .9, 1.45))


# ------------------------------------------------------------------ capivara (serve de arbusto e de estatua)
def capivara(g, M, sentada=False):
    """Corpo de barril, focinho quadrado, orelha pequena. Frente = -Y."""
    if sentada: g.bola(.235, (0, .10, .25), (1.0, 1.0, 1.02), M=M, irr=0).bola(.190, (0, .0, .44), (.92, .90, 1.05), M=M, irr=0); [g.membro((s * .105, -.13, .02), (s * .10, -.10, .36), .058, .066, segs=7, M=M).bola(.105, (s * .175, .02, .11), (.75, 1.25, .95), M=M, irr=0).bola(.055, (s * .165, -.12, .035), (1, 1.4, .7), M=M, irr=0) for s in (-1, 1)]; H = M @ onde((0, -.05, .69), e=1.16)
    else: g.bola(.250, (0, .14, .385), (.90, 1.30, .90), quad=.88, M=M, irr=0); [g.membro((x, y, -.01), (x, y, .24), .062, .076, segs=6, M=M) for x in (-.125, .125) for y in (-.08, .33)]; H = M @ onde((0, -.215, .625)); g.membro((0, .0, .46), (0, -.10, .60), .160, .120, segs=8, M=M)
    g.caixa((.235, .400, .245), (0, -.095, .010), (-5, 0, 0), (.80, .94), M=H); return H


def cara_de_capivara(H, pelo, seria=False):
    """Orelhinha, narina e olho de quem nunca teve pressa."""
    for s in (-1, 1):
        grao((s * .080, .055, .128), .046, pelo, (.95, .60, 1.10), H); grao((s * .042, -.300, .062), .020, 'olho', (1, .6, .8), H); grao((s * .104, -.050, .062), .026, 'olho', (.7, .95, .6 if seria else 1.1), H)
        if seria: palito([(s * .110, -.012, .082), (s * .108, -.092, .080)], .014, .014, pelo, 4, H)


def topiaria(m):
    M = onde((.02, .05, 0), 0, 0, -58); H = capivara(m('mata', .070, 'arbusto'), M); m.fim(); ob = next(o for o in B.COL.objects if o.name.startswith('arbusto')); inteiro = lista(ob); p = Prim(*juntar(inteiro), 'mata', 'x', 0, cn=1); rn = random.Random(5); a = p.v[p.t]; fn = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]); ar = np.linalg.norm(fn, axis=1); fn = uni(fn)
    bvh = BVHTree.FromPolygons(p.v.tolist(), p.t.tolist()); ok = [i for i in range(len(p.t)) if a[i][:, 2].min() > .04 and fn[i][2] > -.5 and bvh.ray_cast(V(a[i].mean(0)) + V(fn[i]) * .004, V(fn[i]))[0] is None]; livre_ = [H @ V((s * .104, -.05, .062)) for s in (-1, 1)] + [H @ V((0, -.295, .03))]; feitas = []
    for i in rn.choices(ok, [ar[i] for i in ok], k=2500):      # folhinhas para fora, como arbusto recem-podado
        w = sorted((rn.random(), rn.random())); c = V(a[i][0] * w[0] + a[i][1] * (w[1] - w[0]) + a[i][2] * (1 - w[1])); n = V(fn[i])
        if len(feitas) >= 120: break
        if any((c - q).length < .062 for q in livre_) or any((c - q).length < .062 for q in feitas): continue
        feitas.append(c); d = n.cross(V((rn.uniform(-1, 1), rn.uniform(-1, 1), rn.uniform(-.6, .2)))).normalized(); l = n.cross(d); g = rn.uniform(.85, 1.2)
        malha([c - n * .004 - l * .034 * g - d * .03, c - n * .004 + l * .034 * g - d * .03, c + n * .036 + d * .070 * g, c + n * .036 - d * .008], [(1, 0, 3), (2, 1, 3), (0, 2, 3)], ('mata2', 'mata2', 'copa_luz')[len(feitas) % 3], 'folhinha')
    cara_de_capivara(H, 'mata2'); grao((0, -.03, .185), .058, 'laranja', M=H); grao((.012, -.034, .242), .022, 'verde_folha', (1.6, .8, .5), H)
    T_ = onde((.29, -.38, .015), 0, 0, 12)      # tesoura de poda e as sobras
    for s in (-1, 1): palito([(s * .045, -.045, .02), (0, .06, .025), (-s * .05, .20, .02)], .020, .014, 'metal', 4, T_); palito([(s * .045, -.045, .02), (s * .070, -.12, .02)], .026, .026, 'rubro', 4, T_)
    for x, y, a in ((-.05, -.42, 10), (-.24, -.40, 70), (.10, -.37, 200)): leque([(-.024, -.035, 0), (.024, -.035, 0), (.030, .02, 0), (0, .055, 0), (-.030, .02, 0)], (0, 0, .018), 'mata2', 'sobra', onde((x, y, .004), 0, 0, a))


# ------------------------------------------------------------------ caminhos: o topo encosta reto no vizinho e a barra torta some embaixo dele
ALTO = .024


def beirada(cor_, z=ALTO, n=4, sobra=.070, seme=3):
    """Barra irregular em volta do quadrado, sempre mais baixa que o topo: no encontro de dois quadrados ninguem ve."""
    c = [(-.5 + i / n, -.5) for i in range(n)] + [(.5, -.5 + i / n) for i in range(n)] + [(.5 - i / n, .5) for i in range(n)] + [(-.5, .5 - i / n) for i in range(n)]; k = len(c); v = [(x, y, z - .001) for x, y in c]
    for i, (x, y) in enumerate(c): f = min(.046, sobra * (.35 + 1.5 * abs(rn3((x * 3.7, y * 3.7, seme), 1)))); dx, dy = (math.copysign(1, x) * (abs(x) > .49), math.copysign(1, y) * (abs(y) > .49)); e = .72 if dx and dy else 1; v.append((x + dx * f * e, y + dy * f * e, -.014))
    malha(v, [q for i in range(k) for j in [(i + 1) % k] for q in ((i, k + i, k + j), (i, k + j, j))], cor_, 'barra')


def topo(cor_, z=ALTO, n=4, onda=.010, seme=1):
    """Tampo do caminho: bate reto na borda e e torto no meio."""
    v = []
    for j in range(n + 1):
        for i in range(n + 1): x, y = -.5 + i / n, -.5 + j / n; b = i in (0, n) or j in (0, n); v.append((x + (0 if b else .05 * rn3((i, j, seme), 1.3)), y + (0 if b else .05 * rn3((i, j, seme), 1.3, 2)), z + (0 if b else onda * rn3((i, j, seme), 1.7, 4))))
    malha(v, [q for j in range(n) for i in range(n) for a in [j * (n + 1) + i] for q in (((a, a + 1, a + n + 2), (a, a + n + 2, a + n + 1)) if (i + j) % 2 else ((a, a + 1, a + n + 1), (a + 1, a + n + 2, a + n + 1)))], cor_, 'topo')


def marca_chata(x, y, rx, ry, giro, cor_, n=7, z=ALTO + .006, seme=0):
    g = R(giro); b = [(rx * (1 + .28 * rn3((i, seme, 2), 1.1)) * math.cos(2 * math.pi * i / n), ry * (1 + .28 * rn3((i, seme, 5), 1.1)) * math.sin(2 * math.pi * i / n)) for i in range(n)]
    leque([(x + a * math.cos(g) - c * math.sin(g), y + a * math.sin(g) + c * math.cos(g), z - .004) for a, c in b], (x, y, z + .003), cor_, 'marca')


def caminho_terra(m):
    """Chao batido: placas pisadas mais claras, pedrinhas e o rastro de um passarinho."""
    topo('chao', onda=.016); beirada('chao3'); marca_chata(-.17, .17, .27, .17, 25, 'chao2', 9, ALTO + .012, 1); marca_chata(.21, -.17, .22, .15, -20, 'chao2', 8, ALTO + .012, 4)
    for x, y, r, c in ((-.33, -.25, .034, 'chao3'), (.07, .33, .028, 'pedra3'), (.40, .06, .026, 'chao3')): leque([(x + r * 1.2 * math.cos(w), y + r * math.sin(w), ALTO - .004) for w in np.arange(5) * 2 * math.pi / 5], (x, y, ALTO + r * .95), c, 'pedrinha')
    for x, y in ((-.24, -.12), (-.13, -.22), (-.05, -.09)):
        for a in (-38, 0, 38): d = V((math.sin(R(a + 52)), math.cos(R(a + 52)), 0)); l = V((d.y, -d.x, 0)); p = V((x, y, ALTO + .011)); malha([p - l * .006, p + l * .006, p + d * .055], [(0, 1, 2)], 'casca', 'rastro')


def pedra_chata(b, alto, cor_, tom=1.):
    """Laje de pisar: contorno em baixo, topo um pouco menor e estufado."""
    n = len(b); c = sum((V((*p, 0)) for p in b), V()) / n; v = [(x, y, -.01) for x, y in b] + [(c.x + (x - c.x) * .88, c.y + (y - c.y) * .88, alto) for x, y in b] + [(c.x, c.y, alto + .010)]
    malha(v, [q for i in range(n) for j in [(i + 1) % n] for q in ((i, j, n + j), (i, n + j, n + i), (n + i, n + j, 2 * n))], cor_, 'laje_de_pisar', tons=[tom] * 3 * n)


def celula(c, outros, folga, meio=.485):
    """Distancia do centro ate a divisa com as pedras vizinhas (ou ate a borda), em cada direcao."""
    def r(a):
        d = V((math.cos(a), math.sin(a))); k = min((meio - c[i] * s) / max(1e-6, d[i] * s) if d[i] * s > 1e-6 else 9 for i in (0, 1) for s in (-1, 1))
        for o in outros:
            w = V(o) - V(c); q = d.dot(w)
            if q > 1e-6: k = min(k, w.length_squared / 2 / q)
        return k - folga
    return r


def caminho_pedra(m):
    S = [(-.27, .28), (.18, .30), (.02, -.02), (.34, -.07), (-.32, -.17), (.10, -.35)]
    for i, c in enumerate(S): f = celula(c, S[:i] + S[i + 1:], .026); n = 7 if i != 2 else 6; b = [(c[0] + f(a) * .985 * math.cos(a), c[1] + f(a) * .985 * math.sin(a)) for a in np.arange(n) * 2 * math.pi / n + i * .7]; pedra_chata(b, .040 + .006 * (i % 3), ('pedra3', 'pedra', 'pedra3', 'pedra2', 'pedra', 'pedra3')[i], 1 - .03 * (i % 2))
    for x, y, a in ((-.13, -.40, 0), (.42, .13, 40)): palito([(x, y, -.01), (x + .03, y - .01, .085)], .020, .008, 'mata', 3); palito([(x, y, -.01), (x - .035, y - .005, .07)], .020, .008, 'mata2', 3)


def tijolinho(x, y, dx, dy, z, cor_, tom, giro=0, baixo=.012):
    """Uma peca do piso: topo com chanfro ate a massa, 10 triangulos."""
    c = .020; q = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; M = onde((x, y, 0), 0, 0, giro); v = [(a * dx / 2, b * dy / 2, baixo) for a, b in q] + [(a * (dx / 2 - c), b * (dy / 2 - c), z) for a, b in q]
    malha(v, [t for i in range(4) for j in [(i + 1) % 4] for t in ((i, j, 4 + j), (i, 4 + j, 4 + i))] + [(4, 5, 6), (4, 6, 7)], cor_, 'tijolinho', M, 50, [tom] * 10)


def base_reta(cor_, z=.014, r=.499):
    v = [(-r, -r, -.012), (r, -r, -.012), (r, r, -.012), (-r, r, -.012), (-r, -r, z), (r, -r, z), (r, r, z), (-r, r, z)]; malha(v, [t for i in range(4) for j in [(i + 1) % 4] for t in ((i, j, 4 + j), (i, 4 + j, 4 + i))] + [(4, 5, 6), (4, 6, 7)], cor_, 'massa', suave=40)


def caminho_tijolo(m):
    """Trancado de dois em dois. Bem certinho, tirando um que assentou torto e outro que o gato pisou."""
    base_reta('chao2'); k = 0
    for i in (-1, 1):
        for j in (-1, 1):
            for s in (-1, 1): x, y = i * .25, j * .25; de_pe = i * j > 0; tijolinho(x + s * .125 * de_pe, y + s * .125 * (not de_pe), .232 if de_pe else .476, .476 if de_pe else .232, .040 + .004 * (k % 3), 'tinge', (1, .88, .95, .82, .97, .90, .84, 1)[k], 5 if k == 5 else (.8, -.8)[k % 2]); k += 1
    x, y, z = -.25, -.125, .050; leque([(x + .040 * math.cos(w), y - .022 + .030 * math.sin(w), z) for w in np.arange(5) * 2 * math.pi / 5 + .3], (x, y - .022, z + .002), 'tinge3', 'patinha')
    for d in (-.048, -.017, .017, .048): leque([(x + d - .013, y + .030 - abs(d) * .35, z), (x + d, y + .012 - abs(d) * .35, z), (x + d + .013, y + .030 - abs(d) * .35, z)], (x + d, y + .052 - abs(d) * .35, z + .001), 'tinge3', 'dedinho')


def caminho_madeira(m):
    """Cinco tabuas com prego, uma delas remendada."""
    base_reta('casca2', .010); y = -.5
    for i, (w, c, t, g) in enumerate(((.205, 'madeira2', 1, .5), (.185, 'tabua', .96, -.6), (.215, 'madeira2', .90, .4), (.190, 'tabua', 1.02, -1.0), (.205, 'madeira2', .97, .6))):
        l = .978 - .018 * (i % 2); tijolinho(.004 * (-1) ** i, y + w / 2, l, w - .014, .048 + .005 * (i % 3), c, t, g)
        for s in (-1, 1): X, Y = s * (.415 - .02 * (i % 2)), y + w / 2 + .02 * (-1) ** i; leque([(X - .017, Y, .049 + .005 * (i % 3)), (X, Y - .017, .049 + .005 * (i % 3)), (X + .017, Y, .049 + .005 * (i % 3)), (X, Y + .017, .049 + .005 * (i % 3))], (X, Y, .066 + .005 * (i % 3)), 'metal2', 'prego')
        y += w
    marca_chata(-.13, -.205, .055, .028, 8, 'couro', 7, .058); marca_chata(.20, .20, .045, .024, -10, 'couro', 6, .058, 3)


def caminho_flor(m):
    """Tres pedras de pisar que ninguem usa: o resto e flor."""
    leque([(.50 * (1 + .10 * rn3((k * 1.7, 3, 1), 1)) * max(-1, min(1, 1.5 * math.cos(2 * math.pi * k / 12))), .50 * (1 + .10 * rn3((k * 1.7, 8, 1), 1)) * max(-1, min(1, 1.5 * math.sin(2 * math.pi * k / 12))), .004) for k in range(12)], (0, 0, .014), 'mata2', 'relva')
    for i, (x, y, r) in enumerate(((-.22, -.20, .150), (.13, .06, .160), (-.17, .32, .125))): n = 6; pedra_chata([(x + r * (1 + .12 * math.sin(k * 2.3 + i)) * math.cos(2 * math.pi * k / n), y + r * .92 * math.sin(2 * math.pi * k / n + .2 * i)) for k in range(n)], .034, 'pedra3' if i != 1 else 'pedra')
    for i, (x, y, r) in enumerate(((.24, -.29, .118), (.40, -.08, .090), (.35, .28, .118), (.09, .37, .092), (-.37, .10, .112), (.02, -.39, .088), (-.40, -.38, .086), (-.40, .40, .080))):
        z = .055 + .03 * (i % 3) / 2; n = 5; a0 = i * .9; v = []
        for k in range(n):
            a = a0 + 2 * math.pi * k / n; v += [(x + r * math.cos(a - .57), y + r * math.sin(a - .57), z), (x + r * math.cos(a + .57), y + r * math.sin(a + .57), z)]
        c = 'tinge' if i % 3 != 2 else 'leite'; malha(v + [(x, y, z + .004)], [t for k in range(n) for t in ((2 * k, 2 * k + 1, 2 * n),)], c, 'florzinha', suave=30); leque([(x + r * .30 * math.cos(w), y + r * .30 * math.sin(w), z + .004) for w in np.arange(4) * math.pi / 2 + i], (x, y, z + .028), 'ipe', 'miolinho')
    for x, y, a in ((.30, -.02, 20), (-.05, -.28, 200), (-.30, .20, 120), (.24, .40, 60), (.45, -.38, 300)): d = V((math.cos(R(a)), math.sin(R(a)), 0)); l = V((-d.y, d.x, 0)); p = V((x, y, .012)); malha([p, p + d * .06 - l * .035 + V((0, 0, .02)), p + d * .13, p + d * .06 + l * .035 + V((0, 0, .02))], [(0, 1, 2), (0, 2, 3)], 'mata', 'folha_chao')


# ------------------------------------------------------------------ sentar
def toco(p, r, h, casca_='casca', topo_='saco', n=9, M=None):
    """Tora em pe: casca torta, topo claro com um anel."""
    x, y, z = p; v, t = [], []
    for f, q in ((1.08, 0), (.96, .5 * h), (1.0, h * .94), (.90, h)): v += [(x + r * f * (1 + .07 * math.sin(3 * w + q)) * math.cos(w), y + r * f * (1 + .07 * math.sin(3 * w + q)) * math.sin(w), z + q) for w in np.arange(n) * 2 * math.pi / n]
    malha(v, [k for q in range(3) for i in range(n) for j in [(i + 1) % n] for k in ((q * n + i, q * n + j, q * n + n + j), (q * n + i, q * n + n + j, q * n + n + i))], casca_, 'toco', M); d = v[3 * n:]
    leque([(a, b, c + .001) for a, b, c in d], (x, y, z + h + .004), topo_, 'corte', M); leque([(x + r * .50 * math.cos(w), y + r * .50 * math.sin(w), z + h + .006) for w in np.arange(7) * 2 * math.pi / 7], (x, y, z + h + .009), 'casca' if casca_ != 'casca' else 'couro', 'anel', M)
    leque([(x + r * .34 * math.cos(w), y + r * .34 * math.sin(w), z + h + .010) for w in np.arange(6) * math.pi / 3], (x, y, z + h + .013), topo_, 'anel', M)


def tora(a, b, r, casca_='casca', topo_='saco', n=9):
    """Tora deitada, com as duas pontas cortadas."""
    A, B_ = V(a), V(b); d = (B_ - A); toco((0, 0, 0), r, d.length, casca_, topo_, n, Matrix.Translation(A) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4())
    leque([tuple(A + d.to_track_quat('Z', 'Y') @ V((r * math.cos(-w), r * math.sin(-w), .004))) for w in np.arange(n) * 2 * math.pi / n], A - d.normalized() * .008, topo_, 'corte'); leque([tuple(A + d.to_track_quat('Z', 'Y') @ V((r * .5 * math.cos(-w), r * .5 * math.sin(-w), -.007))) for w in np.arange(6) * math.pi / 3], A - d.normalized() * .014, 'couro', 'anel')


def gato(M, pelo, pelo2):
    """Gato sentado, de olho em quem chega."""
    malha([(r * math.cos(w) * 1.0, y + r * math.sin(w) * 1.15, z) for r, y, z in ((.092, .012, 0), (.112, .014, .045), (.104, .008, .095), (.078, -.002, .150), (.060, -.014, .20)) for w in np.arange(11) * 2 * math.pi / 11], [k for q in range(4) for i in range(11) for j in [(i + 1) % 11] for k in ((q * 11 + i, q * 11 + j, q * 11 + 11 + j), (q * 11 + i, q * 11 + 11 + j, q * 11 + 11 + i))], pelo, 'gato', M)
    bolota((0, -.030, .235), .088, pelo, (1.10, .94, .92), M, 13, 8); [bolota((s * .020, -.104, .212), .027, pelo2, (1.05, .8, .85), M, 7, 4) for s in (-1, 1)]; grao((0, -.124, .226), .010, 'petala', (1.3, .7, .9), M); grao((0, -.066, .105), .055, pelo2, (.85, .55, 1.15), M)
    for s in (-1, 1): leque([(s * .050 - .036, -.062, .262), (s * .050 + .036, -.062, .262), (s * .050 + .026, .015, .262), (s * .050 - .026, .015, .262)], (s * .066, -.024, .352), pelo, 'orelha', M); grao((s * .036, -.098, .250), .013, 'olho', (.9, .6, 1.3), M); grao((s * .040, -.090, .015), .032, pelo2, (.9, 1.35, .7), M)
    palito([(.06, .07, .03), (.15, .05, .03), (.175, -.05, .04), (.13, -.10, .05)], .028, .022, pelo, 4, M)


def banco_tronco(m):
    """Meia tora deitada em dois tocos. O gato chegou antes."""
    for x in (-.29, .29): toco((x, .03, -.01), .115, .20, 'casca2', 'couro', 7)
    n = 9; r = .20; v = []; A = [180 + 180 * i / (n - 1) for i in range(n)]
    for x, f in ((-.465, .90), (-.44, 1), (0, 1.05), (.44, 1), (.465, .90)): v += [(x, .03 + r * 1.10 * f * math.cos(R(a)), .385 + r * f * math.sin(R(a)) * (1 + .06 * math.sin(a * .1 + x * 5))) for a in A]
    malha(v, [k for q in range(4) for i in range(n - 1) for k in ((q * n + i, (q + 1) * n + i + 1, q * n + i + 1), (q * n + i, (q + 1) * n + i, (q + 1) * n + i + 1))], 'casca', 'meia_tora')
    for s in (-1, 1): leque([(s * .467, .03 + r * 1.0 * math.cos(R(a)), .384 + r * .90 * math.sin(R(a))) for a in (A if s < 0 else A[::-1])][::-1], (s * .470, .03, .31), 'saco', 'ponta'); leque([(s * .472, .03 + r * .55 * math.cos(R(a)), .378 + r * .50 * math.sin(R(a))) for a in (A[::2] if s < 0 else A[::-2])][::-1], (s * .476, .03, .335), 'couro', 'anel')
    m('saco', .022).caixa((.935, .43, .045), (0, .03, .388), (0, 0, .8), (.985, .95)); m.fim()
    for y, x0, x1 in ((-.06, -.40, .05), (.08, -.10, .30), (.12, -.42, -.22)): malha([(x0, y - .008, .4115), (x1, y - .008, .4115), (x1 + .02, y, .4125), (x1, y + .008, .4115), (x0, y + .008, .4115), (x0 - .02, y, .4125)], [(0, 1, 2), (0, 2, 5), (5, 2, 3), (5, 3, 4)], 'couro', 'veio')
    monte((-.30, -.165, .32), .13, .065, .075, 'musgo', 8); monte((.05, -.19, .29), .09, .05, .07, 'musgo', 6, 3); gato(onde((.27, .04, .405), 0, 0, -14, 1.12), 'gato', 'leite'); capim((-.40, -.17, 0), 'mata2', 3, .05, .13)
    palito([(-.13, -.27, 0), (-.13, -.27, .07)], .024, .022, 'leite', 5); grao((-.13, -.27, .085), .058, 'rubro', (1, 1, .7)); [grao((-.13 + x, -.27 + y, .118), .011, 'leite', (1, 1, .5)) for x, y in ((-.02, -.025), (.022, -.005))]


def broa(p, r, M=None):
    M = (M or Matrix()) @ onde(p); malha([(r * f * math.cos(w), r * f * math.sin(w), z * r) for f, z in ((.9, 0), (1.0, .28), (.72, .66)) for w in np.arange(8) * math.pi / 4] + [(0, 0, .78 * r)], [k for q in range(2) for i in range(8) for j in [(i + 1) % 8] for k in ((q * 8 + i, q * 8 + j, q * 8 + 8 + j), (q * 8 + i, q * 8 + 8 + j, q * 8 + 8 + i))] + [(16 + i, 16 + (i + 1) % 8, 24) for i in range(8)], 'broa', 'broa', M)
    for x in (-.32, .02, .36): palito([(x * r - .05 * r, -.55 * r, .62 * r), (x * r, 0, .80 * r), (x * r + .05 * r, .5 * r, .66 * r)], .013 * r / .10, .013 * r / .10, 'broa2', 3, M)


def mesa_piquenique(m):
    """Toalha xadrez, broa no prato e uma formiga fazendo o mesmo plano."""
    t = m('madeira2', .02); t.caixa((.93, .40, .055), (0, .02, .46)); t.caixa((.90, .125, .045), (0, -.375, .265)).caixa((.90, .125, .045), (0, .395, .265)); p = m('madeira', 0)
    for x in (-.33, .33): p.membro((x, -.33, -.01), (x, .0, .44), .036, segs=5).membro((x, .36, -.01), (x, .05, .44), .036, segs=5); p.membro((x, -.40, .235), (x, .42, .235), .028, segs=4)
    m.fim(); nx, ny = 6, 4; w, d = .62, .50; v = []      # toalha: cai na frente e atras
    for j in range(ny + 3):
        y = [-.205 - .012, -.205, -.0975, .01, .1175, .225, .237][j]; z = [.355, .492, .494, .496, .494, .492, .37][j]
        for i in range(nx + 1): x = -w / 2 + w * i / nx; v.append((x * (1.04 if j in (0, ny + 2) else 1) - .02, y - (.012 * math.sin(i * 2.4) if j == 0 else 0), z + (.018 * math.sin(i * 3.1 + 1) if j in (0, ny + 2) else 0)))
    q = [(j * (nx + 1) + i, i, j) for j in range(ny + 2) for i in range(nx)]
    for c, k in (('tinge', 0), ('leite', 1)): malha(v, [t for a, i, j in q if (i + j) % 2 == k for t in ((a, a + 1, a + nx + 2), (a, a + nx + 2, a + nx + 1))], c, 'toalha', suave=40)
    m('leite', 0).cone(.085, .125, .025, (-.13, -.005, .497), segs=10); m.fim(); broa((-.13, -.005, .518), .098); aro((.13, .06, .497), .042, .048, .10, 'amarelo', 7, .004); leque([(.13 + .047 * math.cos(w), .06 + .047 * math.sin(w), .588) for w in np.arange(7) * 2 * math.pi / 7], (.13, .06, .590), 'laranja', 'suco'); palito([(.13, .06, .56), (.155, .055, .68)], .010, .010, 'rubro', 3)
    leque([(.155 + .07 * math.cos(w), -.11 + .055 * math.sin(w), .500) for w in (0, .8, 1.6, 2.4, math.pi)][::1], (.155, -.095, .53), 'melancia', 'fatia'); leque([(.225, -.112, .499), (.085, -.112, .499), (.090, -.128, .499), (.155, -.135, .499), (.220, -.128, .499)], (.155, -.12, .52), 'casca_mel', 'casca')
    M = onde((.24, -.385, .292), 0, 0, 65, 1.5); grao((0, .024, .016), .017, 'olho', M=M); grao((0, 0, .014), .012, 'olho', M=M); grao((0, -.020, .018), .014, 'olho', M=M); grao((0, -.030, .045), .020, 'broa', M=M)


HASTE_REDE = .42


def rede(m):
    """So os mouroes, um coco e a sombra que falta: o pano se mexe sozinho."""
    for s in (-1, 1):
        m('casca', 0).membro((s * .435, .02, -.02), (s * .415, .02, .92), .048, .040, segs=7); aro((s * .420, .02, .74), .046, .046, .07, 'corda', 6, .008); monte((s * .40, .02, 0), .10, .12, .05, 'terra_media', 8, s); capim((s * .37, -.09, .01), 'mata2', 4, .045, .13, 30 * s)
    m.fim(); M = onde((.02, -.34, 0)); m('casca_mel', 0).bola(.088, (0, 0, .075), (1, 1, .95), M=M, irr=0); leque([(.050 * math.cos(w), .050 * math.sin(w), .148) for w in np.arange(6) * math.pi / 3], (0, 0, .150), 'coco2', 'agua_de_coco', M); palito([(.0, .0, .14), (.045, -.01, .25), (.085, -.02, .265)], .010, .010, 'rubro', 3, M)
    f = onde((-.18, -.36, .02), 0, 0, 30); [placa((.055, .115, .022), 'amarelo', f @ onde((s * .040, .02 * s, 0), 0, 0, -8 * s), .3) for s in (-1, 1)]; [palito([(s * .040 - .022, .02 * s - .01, .022), (s * .040, .02 * s + .028, .036), (s * .040 + .022, .02 * s - .01, .022)], .007, .007, 'casca_mel', 3, f) for s in (-1, 1)]


def rede_pano(m):
    """Rede listrada com varanda de croche. Origem na linha dos punhos: balanca em X."""
    nx, ny = 10, 6; L = .335; v, xs = [], []
    for i in range(nx + 1):
        u = -1 + 2 * i / nx; f = .16 + .84 * max(0, 1 - u * u) ** .75; z0 = -.40 + .30 * abs(u) ** 2.4
        for j in range(ny + 1): b = -1 + 2 * j / ny; v.append((u * L, b * .30 * f + .02 * f, z0 + (.20 if b > 0 else .10) * abs(b) ** 1.9 * f))
    for i in range(nx): malha(v, [t for j in range(ny) for q in [i * (ny + 1) + j] for t in ((q, q + ny + 1, q + ny + 2), (q, q + ny + 2, q + 1))], ('tinge', 'leite', 'tinge', 'leite', 'tinge')[min(i, nx - 1 - i) % 5], 'pano', None, 180, [k for k in (1, .72, .62, .66, .80, .95) for _ in (0, 1)], True)      # o fundo do pano fica na sombra
    for s in (-1, 1):
        for b in (0, 3, 6): palito([v[(0 if s < 0 else nx) * (ny + 1) + b], (s * .415, 0, .0)], .010, .012, 'corda', 3)
        for i in range(nx):      # varanda: bicos na beirada
            a, b = V(v[i * (ny + 1) + (0 if s < 0 else ny)]), V(v[(i + 1) * (ny + 1) + (0 if s < 0 else ny)]); w = (a + b) / 2 + V((0, s * .030, -.075)); malha([a, b, w], [(0, 1, 2)] if s < 0 else [(1, 0, 2)], 'leite', 'varanda', dupla=True)
    m('amarelo', .035).caixa((.15, .23, .075), (-.180, .01, -.265), (0, 38, 4))


def cadeira_balanco(m):
    """De vo: ripa, almofada e o novelo com o croche comecado."""
    g = m('madeira', 0)
    for s in (-1, 1):
        q = [(s * .27, -.44 + .11 * i, .012 + .105 * (abs(-.44 + .11 * i) / .44) ** 2) for i in range(9)]
        for a, b in zip(q, q[1:]): g.membro(a, b, .026, segs=5)
        g.membro((s * .265, -.24, .05), (s * .25, -.235, .55), .028, segs=5).membro((s * .265, .22, .05), (s * .245, .33, .98), .030, segs=5); m('madeira2', .015).caixa((.075, .50, .045), (s * .265, -.015, .565), (-4, 0, 0)); g.bola(.042, (s * .244, .335, 1.0), irr=0)
    t = m('madeira2', .02); t.caixa((.52, .50, .05), (0, -.01, .335), (4, 0, 0)).caixa((.48, .05, .13), (0, .315, .90), (-7, 0, 0))
    for x in (-.15, -.05, .05, .15): t.caixa((.058, .035, .50), (x, .262, .60), (-7, 0, 0))
    m('tinge', .035).caixa((.45, .42, .085), (0, -.03, .395), (4, 0, 0)).caixa((.36, .085, .30), (.0, .195, .60), (-9, 0, 6)); m.fim(); M = onde((0, -.243, .398), 4)
    for x in (-.14, 0, .14): leque([(x - .032, -.004, 0), (x, -.004, -.032), (x + .032, -.004, 0), (x, -.004, .032)], (x, -.012, 0), 'leite', 'flor_croche', M)
    grao((.10, -.10, .49), .070, 'petala'); [palito([(.10 + .066 * math.cos(a), -.10 + .066 * math.sin(a) * c, .49 - .02 + s_ * .05), (.10 + .02 * c, -.165, .50), (.10 - .06 * math.cos(a), -.12, .53)], .008, .008, 'flor', 3) for a, c, s_ in ((.3, 1, 0), (1.2, -1, .4))]; palito([(.06, -.09, .52), (.20, -.16, .60)], .008, .006, 'ouro', 3)
    malha([(-.17, -.17, .452), (.0, -.20, .452), (.02, -.05, .455), (-.15, -.03, .455), (-.085, -.11, .470)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], 'petala', 'croche')


def guarda_sol(m):
    """Gomos gordos, bem inclinado para quem chega ver a sombra, canga e chinelo."""
    monte((0, -.13, 0), .16, .15, .07, 'areia', 9); T_ = onde((0, -.13, .02), -7); palito([(0, 0, 0), (0, 0, 1.36)], .026, .026, 'leite', 6, T_); C = T_ @ onde((0, 0, 1.30), 0, 0, 11.25); n = 8; an = ((.0, .06), (.20, .015), (.38, -.085), (.475, -.225)); a0 = 2 * math.pi / n
    for i in range(n):
        v = [(0, 0, .062)]
        for r, z in an[1:]: v += [(r * math.cos(i * a0), r * math.sin(i * a0), z - .012), (r * 1.0 * math.cos((i + .5) * a0), r * 1.0 * math.sin((i + .5) * a0), z + .022), (r * math.cos((i + 1) * a0), r * math.sin((i + 1) * a0), z - .012)]
        t = [(0, 1, 2), (0, 2, 3)] + [k for q in (1, 4) for j in (0, 1) for k in ((q + j, q + 3 + j, q + 4 + j), (q + j, q + 4 + j, q + 1 + j))]; v += [(V(v[7]) + V((0, 0, -.055)))[:], (V(v[8]) + V((0, 0, -.075)))[:], (V(v[9]) + V((0, 0, -.055)))[:]]; t += [(7, 10, 11), (7, 11, 8), (8, 11, 12), (8, 12, 9)]
        malha(v, t, 'tinge' if i % 2 else 'leite', 'gomo', C, 60, None, True)
    grao((0, 0, .085), .036, 'tinge', M=C)
    M = onde((-.265, -.265, 0), 0, 0, 7); nl = 5      # canga
    for i in range(nl): y0, y1 = -.17 + .34 * i / nl, -.17 + .34 * (i + 1) / nl; malha([(-.17, y0, .008), (.0, y0, .020), (.17, y0, .008), (.17, y1, .008), (.0, y1, .020), (-.17, y1, .008)], [(0, 1, 4), (0, 4, 5), (1, 2, 3), (1, 3, 4)], 'azul2' if i % 2 else 'amarelo', 'canga', M)
    f = onde((.27, -.33, .0), 0, 0, -24); [placa((.070, .150, .026), 'casca_mel', f @ onde((s * .050, .02 * s, 0), 0, 0, -8 * s), .3) for s in (-1, 1)]; [palito([(s * .050 - .028, .02 * s - .015, .026), (s * .050, .02 * s + .038, .044), (s * .050 + .028, .02 * s - .015, .026)], .009, .009, 'amarelo', 3, f) for s in (-1, 1)]


# ------------------------------------------------------------------ luz
def poste_luz(m):
    """Lanterna de rua com um cestinho de flor de um lado e a mariposa de sempre do outro."""
    m('pedra', .02).torno([(0, 0), (.19, 0), (.17, .08), (.11, .12), (0, .12)], segs=9); t = m('tinge', .012); t.torno([(0, .10), (.085, .11), (.095, .20), (.060, .25), (0, .25)], segs=9); t.membro((0, 0, .22), (0, 0, 1.42), .042, .034, segs=7); aro((0, 0, .62), .040, .040, .05, 'tinge', 7, .018); t.torno([(0, 1.40), (.075, 1.42), (.105, 1.47), (0, 1.47)], segs=6)
    m('tinge', .02, 'chapeu').torno([(0, 1.79), (.200, 1.785), (.185, 1.835), (.085, 1.92), (0, 1.94)], segs=6); grao((0, 0, 1.965), .036, 'tinge')
    for a in range(0, 360, 60): palito([polar(.098, a, 1.47), polar(.150, a, 1.80)], .013, .013, 'tinge', 3, ponta=False)
    v = [(r * math.cos(i * math.pi / 3), r * math.sin(i * math.pi / 3), z) for r, z in ((.085, 1.472), (.135, 1.79)) for i in range(6)]; malha(v, [k for i in range(6) for j in [(i + 1) % 6] for k in ((i, j, 6 + j), (i, 6 + j, 6 + i))], 'luz_quente', 'vidro_aceso')
    q = [(0, 0, 1.24), (-.13, 0, 1.31), (-.25, 0, 1.27)]; palito(q, .022, .020, 'tinge', 4); palito([(-.25, 0, 1.27), (-.25, 0, 1.12)], .008, .008, 'corda', 3); m.fim()
    M = onde((-.25, 0, .98)); malha([(r * math.cos(w), r * math.sin(w), z) for r, z in ((.05, -.02), (.12, .05), (.13, .12)) for w in np.arange(7) * 2 * math.pi / 7], [k for q in range(2) for i in range(7) for j in [(i + 1) % 7] for k in ((q * 7 + i, q * 7 + j, q * 7 + 7 + j), (q * 7 + i, q * 7 + 7 + j, q * 7 + 7 + i))], 'casca', 'cesto', M); monte((-.25, 0, 1.09), .125, .125, .06, 'mata', 7)
    for x, y, z, c, r, tb, az in ((-.27, -.10, 1.15, 'petala', .080, 45, -5), (-.16, -.05, 1.16, 'amarelo', .070, 40, 50), (-.35, -.03, 1.14, 'leite', .070, 40, -50)): flor((x, y, z), c, r, tb, az, 5, 'laranja' if c == 'amarelo' else 'ipe')
    b = onde((.215, -.14, 1.66), -20, 0, 25, 1.3); palito([(0, .02, 0), (0, -.03, 0)], .010, .008, 'casca', 3, b)
    for s in (-1, 1): malha([(0, -.02, .006), (s * .06, -.045, .03), (s * .065, .015, .035), (s * .03, .045, .02), (0, .02, .006)], [(0, 1, 2), (0, 2, 3), (0, 3, 4)], 'semente', 'asa', b, dupla=True)


def bulbo(p, r, cor_, soquete='verde_folha'):
    """Lampadinha gorda de festa, virada para baixo."""
    x, y, z = p; n = 6; v = [(x + r * f * math.cos(w), y + r * f * math.sin(w), z + r * h) for f, h in ((.42, -.25), (.98, -.95), (.78, -1.65)) for w in np.arange(n) * 2 * math.pi / n] + [(x, y, z - r * 2.05)]
    malha(v, [k for q in range(2) for i in range(n) for j in [(i + 1) % n] for k in ((q * n + i, q * n + n + j, q * n + j), (q * n + i, q * n + n + i, q * n + n + j))] + [(2 * n + i, 3 * n, 2 * n + (i + 1) % n) for i in range(n)], cor_, 'bulbo'); palito([(x, y, z - r * .5), (x, y, z + r * .25)], r * .52, r * .44, soquete, 4)


def corda_caida(a, b, cai, n): return [V(a).lerp(V(b), i / n) + V((0, 0, -cai * 4 * (i / n) * (1 - i / n))) for i in range(n + 1)]


def varal_luz(m):
    """Dois mouroes de bambu, dois fios e lampada de toda cor."""
    for s in (-1, 1):
        for k in range(4): palito([(s * .43, .02, -.01 + .36 * k), (s * (.43 - .003 * k), .02, .345 + .36 * k)], .038 - .002 * k, .044 - .002 * k, 'azeitona' if k % 2 else 'musgo', 6, ponta=False)
        monte((s * .40, .02, 0), .09, .10, .05, 'terra_media', 8, s); leque([(s * .43 + .035 * math.cos(w), .02 + .035 * math.sin(w), 1.42) for w in np.arange(6) * math.pi / 3], (s * .43, .02, 1.425), 'saco', 'corte')
    f1 = corda_caida((-.42, -.02, 1.36), (.42, -.02, 1.36), .22, 8); f2 = corda_caida((-.42, .04, 1.02), (.42, .04, 1.10), .15, 8); palito(f1, .010, .010, 'noite', 3); palito(f2, .010, .010, 'noite', 3)
    for i, k in enumerate((1, 2.5, 4, 5.5, 7)): p = f1[int(k)].lerp(f1[min(8, int(k) + 1)], k % 1); bulbo(p, .062, 'tinge_luz' if i % 2 == 0 else 'luz_quente')
    for i, k in enumerate((1.6, 3.2, 4.8, 6.4)): p = f2[int(k)].lerp(f2[min(8, int(k) + 1)], k % 1); bulbo(p, .058, 'tinge_luz' if i % 2 else 'luz_quente')
    for s, c in ((-1, 'petala'), (1, 'amarelo')): flor((s * .425, -.045, 1.30), c, .085, 70, 0, 5)


PENDURA = (.10, -.04, 1.30)


def lanterna_papel(m):
    """Vara de bambu curvada, com um laco e capim no pe. A lanterna balanca a parte."""
    q = [(-.27, .06, -.01), (-.29, .06, .45), (-.26, .05, .88), (-.16, .02, 1.22), (-.01, -.02, 1.36), (.10, -.04, 1.34)]
    for i, (a, b) in enumerate(zip(q, q[1:])): palito([a, b], .038 - .004 * i, .036 - .004 * i, 'musgo' if i % 2 else 'azeitona', 6, ponta=i == 4)
    for i in (1, 2, 3): p = q[i]; aro((p[0], p[1], p[2] - .015), .036 - .004 * i, .036 - .004 * i, .03, 'caule', 6, .010)
    m('pedra', .02).cone(.17, .13, .09, (-.27, .06, 0), segs=9); m.fim()
    for a, c in ((20, 'mata'), (110, 'mata2'), (330, 'mata2')): fronde((-.265, .05, .92 if a != 110 else .70), a, .20, .035, .10, .14, c, 2, .9, .2, dupla=True)
    capim((-.10, -.02, 0), 'mata2', 4, .05, .13); capim((-.36, -.10, 0), 'mata', 4, .05, .15, 20)
    for x, y, r in ((.15, -.18, .05), (.28, -.08, .036)): grao((x, y, r * .5), r, 'pedra3', (1.2, 1, .7))


def lanterna_papel_balao(m):
    """Balao de gomos, quase redondo. Origem no gancho: balanca."""
    n = 10; z0 = -.12; an, tom = [], []
    for r, z in ((.10, 0), (.185, -.035), (.255, -.11), (.285, -.21), (.255, -.31), (.185, -.385), (.10, -.42)): an += [(r + .006, z + .006), (r + .006, z - .006)]; tom += [.55, 1]
    v = [(r * math.cos(w), r * math.sin(w), z0 + z) for r, z in an for w in np.arange(n) * 2 * math.pi / n]; malha(v, [t for q in range(len(an) - 1) for i in range(n) for j in [(i + 1) % n] for t in ((q * n + i, (q + 1) * n + j, q * n + j), (q * n + i, (q + 1) * n + i, (q + 1) * n + j))], 'tinge_luz', 'papel', None, 180, [k for k in tom[:-1] for _ in range(2 * n)])
    m('noite', .012).cone(.125, .100, .05, (0, 0, z0 - .008), segs=10).cone(.095, .120, .045, (0, 0, z0 - .455), segs=10); palito([(0, 0, z0 + .03), (0, 0, .0)], .012, .012, 'corda', 3); grao((0, 0, .0), .020, 'corda'); grao((0, 0, z0 - .485), .026, 'ouro'); palito([(0, 0, z0 - .495), (0, 0, z0 - .63)], .022, .038, 'rubro', 5)


def fogueira(m):
    """Roda de pedra, lenha em pe e milho no espeto. O fogo vem em tres poses."""
    for i in range(9): a = 40 * i + 12; grao(polar(.385, a, .045), .098 + .012 * math.sin(i * 2.2), ('pedra', 'pedra2', 'pedra3')[i % 3], (1, 1, .82))
    monte((0, 0, 0), .33, .33, .035, 'carvao', 10); leque([(.20 * (1 + .2 * math.sin(3 * w)) * math.cos(w), .20 * (1 + .2 * math.sin(3 * w)) * math.sin(w), .050) for w in np.arange(9) * 2 * math.pi / 9], (0, 0, .075), 'brasa', 'leito')
    for i in range(5): a = 72 * i + 54; p, q = V(polar(.285, a, .02)), V(polar(.045, a + 180, .36)); palito([p, q], .052, .044, 'casca' if i % 2 else 'casca2', 6, ponta=False); d = (q - p).normalized(); u = d.to_track_quat('Z', 'Y'); leque([tuple(q + u @ V((.044 * math.cos(w), .044 * math.sin(w), 0))) for w in np.arange(6) * math.pi / 3], q + d * .006, 'saco', 'corte')
    palito([(.44, -.13, -.01), (.22, -.17, .33), (.10, -.18, .45)], .014, .012, 'madeira2', 4); M = Matrix.Translation((.13, -.18, .425)) @ V((-.12, -.01, .12)).to_track_quat('Z', 'Y').to_matrix().to_4x4()      # espiga assando
    malha([(r * math.cos(w), r * math.sin(w), z) for r, z in ((.035, -.09), (.050, -.03), (.046, .05), (.022, .11)) for w in np.arange(7) * 2 * math.pi / 7] + [(0, 0, .125)], [k for q in range(3) for i in range(7) for j in [(i + 1) % 7] for k in ((q * 7 + i, q * 7 + j, q * 7 + 7 + j), (q * 7 + i, q * 7 + 7 + j, q * 7 + 7 + i))] + [(21 + i, 21 + (i + 1) % 7, 28) for i in range(7)], 'amarelo', 'espiga', M, tons=[(.80, 1)[(i // 2) % 2] for i in range(49)])


def lingua(M, r, h, cor_, torce, n=7):
    """Lingua de fogo: gota que entorta para um lado."""
    an = ((.55, 0), (1, .16), (.86, .40), (.48, .66), (.20, .86)); v = [(r * f * math.cos(w) + torce * z * z, r * f * math.sin(w), h * z) for f, z in an for w in np.arange(n) * 2 * math.pi / n] + [(torce * 1.25, 0, h)]
    malha(v, [k for q in range(4) for i in range(n) for j in [(i + 1) % n] for k in ((q * n + i, q * n + j, q * n + n + j), (q * n + i, q * n + n + j, q * n + n + i))] + [(4 * n + i, 4 * n + (i + 1) % n, 5 * n) for i in range(n)], cor_, 'lingua', M)


def fogueira_fogo(pose):
    def fn(m):
        T_ = ((.05, .60, .50, .40, .06), (-.05, .52, .40, .52, -.06), (.02, .66, .46, .36, .03))[pose]
        lingua(onde((0, .02, .04)), .155, T_[1], 'brasa', T_[0]); lingua(onde((-.115, -.02, .04), 0, -13, 0), .085, T_[2] * .82, 'brasa', -T_[4]); lingua(onde((.120, .0, .04), 0, 13, 0), .085, T_[3] * .82, 'brasa', T_[4])
        lingua(onde((.0, -.105, .05), 10), .095, T_[1] * .62, 'lume', -T_[0] * .8); lingua(onde((-.085, -.09, .05), 8, -10), .050, T_[3] * .50, 'lume', T_[4] * .5); lingua(onde((.095, -.085, .05), 8, 10), .050, T_[2] * .46, 'lume', T_[4] * .5)
        for x, y, z, r in (((.16, -.02, .55, .020), (-.10, .02, .66, .016)), ((-.17, 0, .50, .020), (.09, 0, .68, .017)), ((.12, .0, .72, .018), (-.15, -.02, .60, .018)))[pose]: grao((x, y, z), r, 'brasa')
    return fn


def vela_abobora(m):
    """Sorri de noite: tampa torta, vela dentro e uma aboborinha de companhia."""
    P2 = ((0, .02), (.22, .0), (.335, .085), (.383, .22), (.365, .35), (.300, .455), (.215, .512), (.185, .502)); g = 9; n = g * 4; C = (-.05, .03, 0); v = [(C[0], C[1], .0)]; t = []
    raio = lambda r, i: r * (.90 + .13 * abs(math.sin(math.pi * (i + .5) / 4 + math.pi / 4)) ** .7)
    for r, z in P2[1:]: v += [(C[0] + raio(r, i) * math.cos(2 * math.pi * (i + .5) / n - math.pi / 2), C[1] + raio(r, i) * math.sin(2 * math.pi * (i + .5) / n - math.pi / 2), z) for i in range(n)]
    for q in range(len(P2) - 2): a, b = 1 + q * n, 1 + (q + 1) * n; t += [k for i in range(n) for j in [(i + 1) % n] for k in ((a + i, a + j, b + j), (a + i, b + j, b + i))]
    malha(v, t, 'laranja', 'abobora'); leque([(C[0] + .205 * math.cos(w), C[1] + .205 * math.sin(w), .497) for w in np.arange(9) * 2 * math.pi / 9], (C[0], C[1], .490), 'lume', 'dentro'); T_ = onde((C[0] + .030, C[1] + .055, .545), -12, 9, 20)
    malha([(r * (.92 if i % 2 else 1.04) * math.cos(2 * math.pi * i / 12), r * (.92 if i % 2 else 1.04) * math.sin(2 * math.pi * i / 12), z) for r, z in ((.18, -.012), (.205, .018), (.12, .062)) for i in range(12)] + [(0, 0, .065)], [k for q in range(2) for i in range(12) for j in [(i + 1) % 12] for k in ((q * 12 + i, q * 12 + j, q * 12 + 12 + j), (q * 12 + i, q * 12 + 12 + j, q * 12 + 12 + i))] + [(24 + i, 24 + (i + 1) % 12, 36) for i in range(12)], 'laranja', 'tampa', T_); palito([(0, 0, .05), (.01, 0, .13), (.055, .0, .18)], .040, .030, 'caule', 5, T_)
    def na_casca(x, z, fora):      # frente da abobora na coluna x, altura z
        k = min(range(1, len(P2) - 1), key=lambda i: 0 if P2[i][1] <= z <= P2[i + 1][1] else 9); r = P2[k][0] + (P2[k + 1][0] - P2[k][0]) * (z - P2[k][1]) / (P2[k + 1][1] - P2[k][1]); return (C[0] + x, C[1] - math.sqrt(max(.001, r * r - x * x)) * 1.03 - fora, z)
    for f, c, e in ((.004, 'carvao', 1.0), (.012, 'lume', .74)):
        for s in (-1, 1): X, Z = s * .125, .400; b = [(X + dx * e, Z + dz * e) for dx, dz in ((-.062, -.050), (.0, -.060), (.062, -.050), (.045, .025), (.0, .050), (-.045, .025))]; leque([na_casca(x, z, f) for x, z in b], na_casca(X, Z, f + .004), c, 'olho_aceso')
        sup = [(-.215, .300), (-.11, .245), (-.045, .235), (-.040, .272), (.040, .272), (.045, .235), (.11, .245), (.215, .300)]; inf = [(.15, .175), (.05, .130), (-.05, .130), (-.15, .175)]; b = sup[::-1] + inf[::-1]; cx, cz = 0, .205; b = [(cx + (x - cx) * (1 if e == 1 else .88), cz + (z - cz) * (1 if e == 1 else .62)) for x, z in b]
        malha([na_casca(x, z, f) for x, z in b], [(0, 1, 11), (1, 10, 11), (1, 2, 10), (2, 3, 10), (3, 9, 10), (3, 4, 9), (4, 5, 9), (5, 6, 9), (6, 8, 9), (6, 7, 8)], c, 'sorriso')
    M = onde((.33, -.27, 0)); u = 12; v = [(0, 0, 0)] + [(r * (.88 if i % 2 else 1.04) * math.cos(2 * math.pi * i / u), r * (.88 if i % 2 else 1.04) * math.sin(2 * math.pi * i / u), z) for r, z in ((.09, .01), (.125, .07), (.085, .13)) for i in range(u)] + [(0, 0, .12)]
    malha(v, [k for q in range(2) for i in range(u) for j in [(i + 1) % u] for k in ((1 + q * u + i, 1 + q * u + j, 1 + q * u + u + j), (1 + q * u + i, 1 + q * u + u + j, 1 + q * u + u + i))] + [(1 + 2 * u + i, 1 + 2 * u + (i + 1) % u, len(v) - 1) for i in range(u)], 'laranja2', 'aboborinha', M); palito([(0, 0, .11), (.02, 0, .18)], .022, .016, 'caule', 4, M)


# ------------------------------------------------------------------ agua
def anel(perfil, cor_, n=16, M=None, suave=62, tons=None, nome='anel'):
    """Torno barato: so as faces do perfil, de baixo para cima por fora e de volta por dentro."""
    v = [(r * math.cos(w), r * math.sin(w), z) for r, z in perfil for w in np.arange(n) * 2 * math.pi / n]
    malha(v, [t for q in range(len(perfil) - 1) for i in range(n) for j in [(i + 1) % n] for t in ((q * n + i, q * n + j, q * n + n + j), (q * n + i, q * n + n + j, q * n + n + i))], cor_, nome, M, suave, None if tons is None else [tons[i % len(tons)] for q in range(len(perfil) - 1) for i in range(n) for _ in (0, 1)])


def disco(r, z, cor_, n=16, M=None, onda=0., nome='disco'):
    """Tampa chata com um anel no meio, para a agua ter onde brilhar."""
    v = [(r * f * math.cos(w), r * f * math.sin(w), z + onda * math.sin(3 * w + 9 * f)) for f in (1, .5) for w in np.arange(n) * 2 * math.pi / n] + [(0, 0, z)]; malha(v, [t for i in range(n) for j in [(i + 1) % n] for t in ((i, j, n + j), (i, n + j, n + i), (n + i, n + j, 2 * n))], cor_, nome, M)


def fonte(m):
    """Tanque, taca e um peixe gordo cuspindo para cima. Tem moeda no fundo e passarinho na borda."""
    n = 16; anel(((.92, -.01), (.94, .06), (.84, .10)), 'pedra', n); anel(((.80, .08), (.80, .26)), 'tinge', n, tons=(1, .84)); anel(((.80, .25), (.87, .27), (.87, .345), (.70, .345), (.69, .22)), 'pedra3', n); disco(.70, .255, 'agua', n, onda=.006)
    m('pedra3', .02).torno([(0, .20), (.20, .20), (.12, .30), (.095, .52), (.15, .60), (0, .60)], segs=9); anel(((.12, .575), (.32, .63), (.43, .72)), 'tinge', 12, tons=(1, .88)); anel(((.42, .715), (.455, .73), (.45, .775), (.375, .77), (.36, .70)), 'pedra3', 12); disco(.37, .735, 'agua', 12, onda=.004)
    m('pedra', .015).torno([(0, .70), (.11, .70), (.085, .84), (0, .85)], segs=8); P2 = onde((0, .02, .95), -52, 0, 0); m('ouro', 0).bola(.150, (0, .02, 0), (.92, 1.25, 1.0), M=P2, irr=0); m.fim()
    for a in (0, 1, 2, 3, 4, 5): palito([(.055 * math.cos(a * 1.05), -.155, .055 * math.sin(a * 1.05)), (.055 * math.cos(a * 1.05 + 1.05), -.155, .055 * math.sin(a * 1.05 + 1.05))], .022, .022, 'moeda_luz', 4, P2, ponta=False)
    for s in (-1, 1): grao((s * .100, -.070, .085), .034, 'branco', M=P2); grao((s * .110, -.088, .100), .018, 'olho', M=P2); leque([(s * .11, .0, -.03), (s * .25, .06, .0), (s * .26, .13, -.01), (s * .12, .09, -.03)][::s], (s * .19, .07, .02), 'laranja', 'nadadeira', P2, dupla=True)
    leque([(0, .16, -.05), (.10, .30, -.06), (.03, .27, 0), (.09, .33, .10), (0, .20, .05), (-.09, .33, .10), (-.03, .27, 0), (-.10, .30, -.06)], (0, .24, .0), 'laranja', 'rabo', P2, dupla=True)
    for x, y, a in ((.25, -.42, 0), (-.30, -.38, 40), (-.02, -.52, 10), (.45, -.25, 70)): leque([(x + .042 * math.cos(w), y + .042 * math.sin(w), .264) for w in np.arange(6) * math.pi / 3], (x, y, .272), 'moeda_luz', 'moeda')
    for x, y, r, a in ((.42, .22, .10, 30), (-.45, .16, .12, 200), (-.52, -.12, .08, 120)): leque([(x + r * math.cos(R(a) + w), y + r * math.sin(R(a) + w), .270) for w in np.linspace(.35, 2 * math.pi - .35, 8)] + [(x, y, .270)], (x - r * .3 * math.cos(R(a)), y - r * .3 * math.sin(R(a)), .276), 'mata2', 'vitoria')
    flor((-.45, .16, .295), 'petala', .085, 15, 0, 7); passarinho(onde((.56, -.56, .345), 0, 0, 30, 1.5), 'azul', 'leite'); capim((-.86, -.28, 0), 'mata', 4, .05, .14); capim((.88, -.22, 0), 'mata2', 4, .05, .12, 30); monte((-.60, -.60, .06), .13, .10, .06, 'musgo', 7)


def passarinho(M, c1, c2):
    bolota((0, .01, .055), .055, c1, (.95, 1.2, .95), M, 9, 5); bolota((0, -.030, .115), .041, c1, M=M); grao((0, -.030, .045), .044, c2, (.85, .75, .95), M); palito([(0, .05, .06), (0, .135, .085)], .026, .014, c1, 4, M); palito([(0, -.062, .112), (0, -.100, .108)], .015, .003, 'laranja', 3, M)
    for s in (-1, 1): grao((s * .026, -.056, .126), .009, 'olho', M=M)


def fonte_agua(pose):
    """Esguicho e a queda da taca, em duas poses. Origem na boca do peixe."""
    def fn(m):
        k = pose; h = (.40, .34)[k]; palito([(0, 0, -.02), (0, -.01, h * .6), (0, -.02, h)], .030, .040, 'agua_luz', 5); n = 6
        for i in range(n): a = 60 * i + 30 * k; q = [V(polar(.02, a, h - .02)), V(polar(.13, a, h + .05 - .02 * k)), V(polar(.23, a, h - .10)), V(polar(.27, a, -.20))]; palito(curva(q), .032, .020, 'agua_luz' if i % 2 else 'agua', 4)
        for i in range(7): a = 360 / 7 * i + 26 * k + 12; q = [V(polar(.415, a, -.255)), V(polar(.50, a, -.33)), V(polar(.545, a, -.56)), V(polar(.55, a, -.77))]; palito(curva(q), .038, .032, 'agua' if i % 2 else 'agua_luz', 3)
        for i in range(4): grao(polar(.17 + .06 * (i % 2), 90 * i + 36 * k, h + .10 - .07 * (i % 3)), .022, 'agua_luz')
    return fn


def poco(m):
    """Poco de pedra com telhadinho, balde e moeda de quem ja fez pedido."""
    n = 8
    for k, (z, r) in enumerate(((.06, .385), (.185, .370), (.30, .360))):
        for i in range(n): a = 360 * (i + .5 * (k % 2)) / n; tijolinho_curvo(r, a, 360 / n, z, .118, ('pedra', 'pedra3', 'pedra2', 'pedra3')[(i * 3 + k) % 4])
    anel(((.375, .345), (.405, .36), (.40, .40), (.27, .40), (.265, .30)), 'pedra3', 11); disco(.27, .325, 'agua', 11)
    for s in (-1, 1): m('madeira', .012).caixa((.075, .075, .72), (s * .335, .04, .72))
    palito([(-.40, .04, .86), (.44, .04, .86)], .032, .032, 'madeira', 5); palito([(-.09, .04, .86), (.10, .04, .86)], .055, .055, 'corda', 6); palito([(.44, .04, .86), (.46, -.02, .78), (.47, -.09, .78)], .022, .022, 'metal2', 4)
    for s in (-1, 1):      # telhado de tabuinha
        for k in range(3 if s < 0 else 0): placa((.94 - .02 * (k % 2), .165, .050), 'tinge' if k % 2 == 0 else 'tinge2', onde((.010 * (-1) ** k, .04 + s * (.070 + .118 * k), 1.205 - .078 * k), -s * 34, 0, 1.4 * (-1) ** k), .32)
    placa((.93, .40, .050), 'tinge2', onde((0, .04 + .188, 1.127), -34, 0, 0), .32)      # atras, uma tabua so
    m('madeira2', .015).caixa((.95, .065, .055), (0, .04, 1.265)); palito([(0, .0, .84), (.02, -.08, .52)], .010, .010, 'corda', 3); m.fim()
    M = onde((.03, -.17, .40), 0, 0, 0); anel(((.060, .0), (.088, .15), (.072, .15), (.060, .06)), 'madeira2', 8, M); aro((0, 0, .03), .067, .073, .025, 'metal2', 8, .003, M); disco(.072, .115, 'agua_luz', 8, M); palito([(-.08, 0, .14), (-.05, 0, .235), (.05, 0, .235), (.08, 0, .14)], .009, .009, 'metal2', 3, M, False)
    leque([(-.23 + .038 * math.cos(w), -.215 + .038 * math.sin(w), .405) for w in np.arange(6) * math.pi / 3], (-.23, -.215, .418), 'moeda_luz', 'moeda'); leque([(.32 + .040 * math.cos(w), -.42 + .040 * math.sin(w), .010) for w in np.arange(6) * math.pi / 3], (.32, -.42, .024), 'moeda_luz', 'moeda')
    capim((-.36, -.24, 0), 'mata2', 3, .05, .15); monte((.28, -.27, .10), .09, .06, .07, 'musgo', 6)


def tijolinho_curvo(r, a, passo, z, h, cor_):
    """Pedra de parede redonda: almofada virada para fora."""
    M = onde(polar(r, a, z), 90, 0, a + 90); w = r * R(passo) * .96; c = .018; x, y = w / 2, h / 2; v = [(-x, -y, -.02), (x, -y, -.02), (x, y, -.02), (-x, y, -.02), (-x + c, -y + c, .030), (x - c, -y + c, .030), (x - c, y - c, .030), (-x + c, y - c, .030)]
    malha(v, [t for i in range(4) for j in [(i + 1) % 4] for t in ((i, j, 4 + j), (i, 4 + j, 4 + i))] + [(4, 5, 6), (4, 6, 7)], cor_, 'pedra_curva', M, 50)


def laguinho(m):
    """Lago torto com vitoria-regia, taboa, dois peixes e o lugar do Sapo marcado com toalha."""
    n = 20; F = lambda w: (.70 * (1 + .10 * math.sin(2 * w + .6) + .07 * math.sin(3 * w + 1.2)), .60 * (1 + .09 * math.cos(2 * w) + .06 * math.sin(3 * w)))
    P2 = lambda f, z: [(F(w)[0] * f * math.cos(w), F(w)[1] * f * math.sin(w) + .02, z) for w in np.arange(n) * 2 * math.pi / n]
    v = P2(1.22, -.012) + P2(1.12, .055) + P2(.98, .055) + P2(.93, .012); malha(v, [t for q in range(3) for i in range(n) for j in [(i + 1) % n] for t in ((q * n + i, q * n + j, q * n + n + j), (q * n + i, q * n + n + j, q * n + n + i))], 'chao3', 'margem')
    v = P2(.96, .026) + P2(.62, .030) + P2(.30, .034) + [(0, .02, .034)]; malha(v, [t for q in range(2) for i in range(n) for j in [(i + 1) % n] for t in ((q * n + i, q * n + j, q * n + n + j), (q * n + i, q * n + n + j, q * n + n + i))] + [(2 * n + i, 2 * n + (i + 1) % n, 3 * n) for i in range(n)], 'agua', 'agua', tons=[.80] * 2 * n + [.92] * 2 * n + [1.] * n)
    for i in range(15):
        if i in (3, 11): continue
        w = 2 * math.pi * (i + .3 * math.sin(i * 2)) / 15; a, b = F(w); grao((a * 1.07 * math.cos(w), b * 1.07 * math.sin(w) + .02, .05), .115 + .025 * math.sin(i * 2.6), ('pedra', 'pedra3', 'pedra2', 'pedra3')[i % 4], (1.05, .95, .70))
    for x, y, r, a in ((-.33, .14, .175, 300), (-.08, .30, .12, 200), (-.42, -.18, .115, 30), (.10, .06, .10, 120)):
        b = [(x + r * math.cos(R(a) + w), y + r * math.sin(R(a) + w), .050) for w in np.linspace(.28, 2 * math.pi - .28, 10)]; leque(b + [(x, y, .048)], (x - r * .2 * math.cos(R(a)), y - r * .2 * math.sin(R(a)), .046), 'mata2', 'vitoria')
        if r > .11: v = b + [(p[0] + (p[0] - x) * .10, p[1] + (p[1] - y) * .10, .082) for p in b]; k = len(b); malha(v, [t for i in range(k - 1) for t in ((i, i + 1, k + i + 1), (i, k + i + 1, k + i))], 'caule', 'aba', None, 180, None, True)
    flor((-.37, .17, .075), 'petala', .125, 18, -10, 7); flor((-.36, .165, .098), 'leite', .070, 14, 10, 5); flor((-.08, .32, .066), 'leite', .075, 20, 0, 6)
    for x, y, g, c in ((.16, -.24, 25, 'laranja'), (-.12, -.16, 160, 'leite')):      # peixes na flor da agua
        M = onde((x, y, .022), 0, 0, g); leque([(.125 * math.cos(w), .052 * math.sin(w), .008) for w in np.arange(8) * math.pi / 4], (.015, 0, .040), c, 'peixe', M); leque([(-.10, -.012, .010), (-.10, .012, .010), (-.185, .055, .012), (-.165, 0, .012), (-.185, -.055, .012)][::-1], (-.14, 0, .026), 'laranja', 'rabo', M); grao((.045, .0, .034), .028, 'rubro' if c == 'leite' else 'leite', (1.2, .9, .5), M)
    for i, (x, y, h) in enumerate(((.42, .47, .62), (.52, .40, .50), (.33, .53, .48), (.60, .47, .40))): palito([(x, y, .0), (x + .02 * (-1) ** i, y, h)], .015, .012, 'caule', 3); palito([(x + .02 * (-1) ** i, y, h - .04), (x + .022 * (-1) ** i, y, h + .11)], .038, .034, 'casca', 6); fronde((x, y, .02), 70 * i + 200, .16, .035, h * 1.1, h * .5, 'mata', 2, .9, .2)
    M = onde((.52, -.30, .0), 0, 0, -20); m('pedra3', .035).caixa((.52, .36, .13), (0, 0, .055), (0, 0, 4), M=M)      # pedra chata do Sapo
    for i in range(5): y0 = -.17 + .068 * i; malha([(-.09, y0, .126), (.09, y0, .126), (.09, y0 + .068, .126), (-.09, y0 + .068, .126)] if 0 < i < 4 else [(-.09, y0, .126 if i else .09), (.09, y0, .126 if i else .09), (.09, y0 + .068, .126 if i < 4 else .09), (-.09, y0 + .068, .126 if i < 4 else .09)], [(0, 1, 2), (0, 2, 3)], 'casca_mel' if i % 2 else 'leite', 'toalha', M @ onde((.05, 0, .003)))
    S = M @ onde((-.16, .07, .12), -8, 6, 0); palito([(0, 0, 0), (0, 0, .34)], .012, .012, 'leite', 4, S)
    for i in range(6): a, b = i * math.pi / 3, (i + 1) * math.pi / 3; malha([(0, 0, .40), (.175 * math.cos(a), .175 * math.sin(a), .30), (.175 * math.cos(b), .175 * math.sin(b), .30)], [(0, 1, 2)], 'amarelo' if i % 2 else 'casca_mel', 'sombrinha', S, 40, None, True)
    grao((.17, -.10, .150), .032, 'casca_mel', (1, 1, .9), M); capim((-.72, -.30, .02), 'mata', 4, .06, .18); capim((-.60, .50, .02), 'mata2', 4, .06, .18, 30)


# ------------------------------------------------------------------ bichos
def galo_vento(m):
    """Mastro com os quatro lados do mundo; a frente (sul) vem marcada com uma bolinha dourada."""
    m('pedra', .02).torno([(0, 0), (.20, 0), (.17, .09), (.10, .13), (0, .13)], segs=9); m('madeira', 0).membro((0, 0, .08), (0, 0, .95), .050, .040, segs=7); m('noite', 0).membro((0, 0, .95), (0, 0, 1.28), .020, segs=5); m('noite', .010).cone(.055, .040, .05, (0, 0, .93), segs=8)
    for a, c in ((270, 'moeda_luz'), (0, 'noite'), (90, 'noite'), (180, 'noite')): palito([(0, 0, 1.06), polar(.25, a, 1.06)], .016, .016, 'noite', 4, ponta=False); grao(polar(.27, a, 1.06), .036, c)
    grao((0, 0, 1.17), .042, 'moeda_luz'); capim((.15, -.13, .01), 'mata2', 4, .045, .14); capim((-.17, -.10, .01), 'mata', 4, .045, .12, 30); flor((-.10, -.19, .09), 'amarelo', .065, 35, -10); flor((.03, -.20, .07), 'leite', .055, 35, 10)


def galo_de_frente(m):
    """Galo gordo em cima da flecha, olhando para -Y."""
    palito([(0, .36, .05), (0, -.32, .05)], .016, .016, 'noite', 4); leque([(-.07, -.30, .05), (0, -.46, .05), (.07, -.30, .05)][::-1], (0, -.36, .082), 'moeda_luz', 'ponta'); leque([(-.07, -.30, .05), (0, -.46, .05), (.07, -.30, .05)], (0, -.36, .018), 'moeda_luz', 'ponta'); leque([(-.05, .27, .05), (.05, .27, .05), (.07, .40, .05), (0, .36, .05), (-.07, .40, .05)], (0, .33, .075), 'moeda_luz', 'pena', dupla=True)
    b = m('tinge', 0); b.bola(.150, (0, .02, .245), (.80, 1.20, 1.0), irr=0).membro((0, -.09, .30), (0, -.155, .47), .098, .070, segs=8); m.fim()
    grao((0, .150, .265), .075, 'tinge', (.9, 1, 1.15))
    for i, (y, z, h) in enumerate(((.13, .28, .30), (.155, .25, .23), (.165, .21, .15))): fronde((0, y, z), (90, 66, 114)[i], .17 + .01 * i, .055, h * 1.9, h * 1.15, ('tinge2', 'tinge', 'tinge2')[i], 2, .95, .5)
    for y, z, r in ((-.125, .555, .034), (-.165, .565, .040), (-.205, .545, .032)): grao((0, y, z), r, 'rubro', (.7, 1, 1.15))
    grao((0, -.225, .425), .026, 'rubro', (.8, .9, 1.4)); palito([(0, -.215, .470), (0, -.290, .455)], .028, .005, 'ouro', 4)
    for s in (-1, 1): grao((s * .058, -.180, .490), .016, 'olho'); leque([(s * .115, -.06, .27), (s * .118, .06, .31), (s * .095, .17, .27), (s * .112, .06, .185)][::-s], (s * .142, .05, .255), 'tinge2', 'asa'); palito([(s * .045, .02, .12), (s * .040, .02, .05)], .014, .014, 'ouro', 3, ponta=False)


def galo_vento_topo(m):
    """De perfil: com giro zero a flecha aponta para +X. Gira em Y."""
    galo_de_frente(m); m.fim(); G = Matrix.Rotation(R(90), 4, 'Z')
    for o in B.COL.objects: REG[o.name] = [p.mover(G) for p in lista(o)]


def casinha_passaro(m):
    """Aluga-se: placa com a chave pendurada, e o inquilino que nao saiu."""
    m('madeira', 0).membro((.02, .04, -.02), (0, .04, .78), .046, .040, segs=6); monte((.02, .04, 0), .16, .14, .05, 'terra_media', 8); c = .235      # casinha pentagonal
    f = [(-.19, .78), (.19, .78), (.20, 1.04), (0, 1.22), (-.20, 1.04)]; v = [(x, y, z) for y in (-.15, .19) for x, z in f]; malha(v, [(0, 1, 2), (0, 2, 4), (2, 3, 4), (5, 7, 6), (5, 9, 7), (7, 9, 8), (1, 6, 7), (1, 7, 2), (0, 4, 9), (0, 9, 5), (0, 5, 6), (0, 6, 1)], 'tinge', 'casinha', suave=30)
    t = m('madeira2', .018); [t.caixa((.335, .47, .045), (s * .125, .015, 1.155), (0, s * 42, 0)) for s in (-1, 1)]; t.caixa((.46, .40, .04), (0, .0, .775))
    leque([(.088 * math.cos(w), -.156, .955 + .088 * math.sin(w)) for w in np.arange(10) * math.pi / 5], (0, -.157, .955), 'carvao', 'furo'); anel(((.088, .0), (.112, .0), (.112, .022), (.086, .022)), 'leite', 10, onde((0, -.152, .955), 90)); m('madeira', 0).membro((0, -.14, .822), (0, -.235, .822), .020, segs=5); m.fim()
    bolota((0, -.175, .945), .066, 'amarelo', (1, .8, 1)); palito([(0, -.225, .950), (0, -.262, .946)], .022, .004, 'laranja', 4); [grao((s * .028, -.222, .965), .012, 'olho') for s in (-1, 1)]; [palito([(x, -.17, 1.005), (x * 2.2, -.17, 1.045)], .010, .004, 'amarelo', 3) for x in (-.010, .012)]
    M = onde((.0, -.215, .60), -10, 0, 0); [palito([(s * .10, 0, .06), (s * .13, .04, .19)], .007, .007, 'corda', 3, M, False) for s in (-1, 1)]; m('leite', .015).caixa((.32, .03, .15), (0, 0, 0), M=M)      # placa
    for x, z, l in ((-.045, .035, .16), (-.045, -.005, .16), (-.065, -.042, .12)): placa((l, .018, .006), 'rubro' if z > .03 else 'noite', M @ onde((x, -.016, z), 90), .1)
    anel(((.016, 0), (.030, 0), (.030, .012), (.016, .012)), 'ouro', 6, M @ onde((.10, -.016, .022), 90)); palito([(.10, -.022, -.002), (.10, -.022, -.052)], .008, .008, 'ouro', 3, M); palito([(.10, -.022, -.042), (.122, -.022, -.042)], .008, .008, 'ouro', 3, M)
    capim((.15, -.10, .01), 'mata2', 4, .045, .13); flor((-.12, -.12, .08), 'petala', .065, 35, -15)


def pedestal(m, w, h, y=0., meio=True):
    g = m('pedra3', .025); g.caixa((w, w * .92, .10), (0, y, .05)).caixa((w * .95, w * .87, .07 if meio else h - .05), (0, y, h if meio else (h + .10) / 2)); meio and g.caixa((w * .84, w * .77, h - .10), (0, y, .05 + h / 2))


def estatua_capivara(m):
    """De pedra, sentada, com musgo e uma laranja de verdade na cabeca."""
    pedestal(m, .80, .25); M = onde((.03, .05, .27), 0, 0, 50, 1.12); H = capivara(m('pedra', .070), M, True); m.fim(); cara_de_capivara(H, 'pedra', True); grao((0, -.03, .195), .064, 'laranja', M=H); fronde((.0, -.03, .245), 30, .10, .035, .05, .05, 'verde_folha', 2, .9, .2, M=H)
    monte((.22, .16, .285), .12, .11, .045, 'musgo', 7); monte((-.30, -.20, .275), .10, .08, .035, 'musgo', 6, 2); placa((.34, .11, .018), 'ouro', onde((0, -.312, .150), 90), .3); [placa((l, .016, .006), 'casca2', onde((0, -.330, .150 + z), 90), .1) for z, l in ((.018, .24), (-.016, .16))]
    capim((.38, -.36, 0), 'mata2', 4, .045, .14); capim((-.40, -.34, 0), 'mata', 4, .045, .13, 30)


def ressecado(m, M, c1, c2, risco, bracos, pernas):
    """Boneco dos Ressecados em outra massa (pedra, ouro). `bracos` e `pernas` = onde cada mao e cada pe esta."""
    g, d = m(c1, 0), m(c2, 0); g.bola(.200, (0, 0, 0), (1.06, .94, 1.0), M=M, irr=.045); d.bola(.082, (.115, .035, .165), M=M, irr=.10).bola(.066, (-.090, .015, .185), M=M, irr=.10)
    for s, q, f in zip((-1, 1), bracos, pernas): g.membro((s * .15, -.02, .03), q, .040, .046, segs=6, M=M).membro((s * .08, .0, -.13), f, .055, .050, segs=6, M=M); d.bola(.064, q, M=M, irr=.06).bola(.066, f, (1, 1.2, .85), M=M, irr=.05)
    for s in (-1, 1): grao((s * .074, -.176, .022), .040, risco, (1, .5, 1.05), M); palito([(s * .025, -.186, .062), (s * .122, -.146, .098)], .013, .013, risco, 4, M)
    q = [(x, -.183 + abs(x) * .20, -.068 - (.016 if i % 2 else 0)) for i, x in enumerate((-.062, -.031, 0, .031, .062))]; palito(q, .010, .010, risco, 3, M)


def estatua_farelo(m):
    """Farelo de pedra, de maos para o alto, com um ninho na cabeca. Ele odeia o ninho."""
    pedestal(m, .74, .22, meio=False); M = onde((0, .02, .53), -10, 0, 0, 1.18); ressecado(m, M, 'pedra', 'pedra3', 'noite', ((-.265, -.05, .165), (.265, -.05, .165)), ((-.085, -.03, -.200), (.085, -.03, -.200))); m.fim(); N = onde((.0, .02, .765), -6, 0, 10)
    anel(((.075, -.03), (.135, .02), (.125, .065), (.075, .035)), 'palha', 9, N, tons=(1, .84)); disco(.090, .030, 'couro', 9, N); passarinho(N @ onde((-.02, .0, .02), 0, 0, 18, 1.25), 'petala', 'leite'); [grao((x, y, .055), .030, 'leite', (.85, .85, 1.1), N) for x, y in ((.070, -.045), (.078, .025))]
    placa((.30, .10, .018), 'ouro', onde((0, -.288, .125), 90), .3); [placa((l, .015, .006), 'casca2', onde((0, -.306, .125 + z), 90), .1) for z, l in ((.017, .20), (-.015, .14))]; monte((-.27, -.20, .24), .09, .08, .035, 'musgo', 6); capim((.36, -.34, 0), 'mata2', 3, .045, .14); capim((-.38, -.30, 0), 'mata', 3, .045, .13, 30)


def sapo_pedra(m):
    """Nao coaxa. A borboleta sabe."""
    g = m('pedra', 0); g.bola(.33, (0, .08, .24), (1.10, 1.08, .74), irr=0).bola(.255, (0, -.10, .43), (1.22, .92, .74), irr=0); [g.bola(.150, (s * .285, .10, .13), (.80, 1.35, .90), irr=0).bola(.085, (s * .150, -.075, .600), irr=0).bola(.075, (s * .165, -.30, .055), (1.25, 1.5, .70), irr=0).membro((s * .20, -.18, .28), (s * .175, -.28, .06), .070, .058, segs=6) for s in (-1, 1)]; m.fim()
    for s in (-1, 1): grao((s * .160, -.130, .615), .060, 'pedra3', (1, .8, 1)); grao((s * .165, -.172, .622), .030, 'olho', (1.3, .6, .75)); [grao((s * (.165 + d), -.40, .038), .032, 'pedra3', (1, 1.1, .8)) for d in (-.07, 0, .07)]
    q = [(x, -.10 - .245 * math.sqrt(max(0, 1 - (x / .325) ** 2)) - .004, .375 + .10 * (x / .28) ** 2) for x in np.linspace(-.26, .26, 9)]; palito(q, .013, .013, 'casca2', 3)
    monte((.20, .28, .33), .15, .13, .06, 'musgo', 8); monte((-.24, .04, .43), .10, .09, .045, 'musgo', 7, 2)
    b = onde((.0, -.30, .565), 14, 0, -24, 1.7); grao((0, 0, .014), .014, 'casca2', (.8, 2.4, .9), b)      # borboleta no nariz
    for s in (-1, 1): malha([(0, -.03, .014), (s * .06, -.075, .055), (s * .085, -.03, .065), (s * .055, .005, .045), (s * .070, .045, .055), (s * .03, .055, .035), (0, .02, .014)], [(0, 1, 2), (0, 2, 3), (0, 3, 6), (3, 4, 5), (3, 5, 6)], 'turquesa', 'asa', b, 60, (1, 1, 1, .8, .8), True); palito([(0, -.03, .02), (s * .02, -.065, .045)], .004, .003, 'casca2', 3, b)
    capim((.40, -.28, 0), 'mata2', 4, .045, .15); capim((-.42, -.20, 0), 'mata', 4, .045, .13, 30)


def caixa_correio(m):
    """Barriguda, com a bandeirinha em pe, cartas demais e um caracol entregador."""
    m('madeira', .015).caixa((.10, .10, .66), (0, .05, .33)).caixa((.09, .34, .08), (0, .02, .62)); monte((0, .05, 0), .17, .15, .05, 'terra_media', 9); W, H_, L = .19, .20, .255; n = 9; pf = [(-W, 0), (W, 0)] + [(W * math.cos(R(a)), H_ * .62 + W * 1.0 * math.sin(R(a))) for a in np.linspace(0, 180, n - 2)]; k = len(pf); z0 = .66
    v = [(x, y, z0 + z) for y in (-L, .29) for x, z in pf]; malha(v, [t for i in range(k) for j in [(i + 1) % k] for t in ((i, k + j, j), (i, k + i, k + j))], 'tinge', 'caixa', suave=50); malha([(x, .29, z0 + z) for x, z in pf] + [(0, .305, z0 + .16)], [((i + 1) % k, i, k) for i in range(k)], 'tinge2', 'fundo')
    malha([(x * .90, -L + .05, z0 + .012 + z * .92) for x, z in pf] + [(0, -L + .05, z0 + .14)], [(i, (i + 1) % k, k) for i in range(k)], 'carvao', 'dentro'); v = [(x * f, -L + dy, z0 + z * f + (1 - f) * .14) for f, dy in ((1.05, .03), (1.07, -.018), (.90, -.012), (.88, .05)) for x, z in pf]; malha(v, [t for q in range(3) for i in range(k) for j in [(i + 1) % k] for t in ((q * k + i, q * k + j, q * k + k + j), (q * k + i, q * k + k + j, q * k + k + i))][::1], 'tinge2', 'boca', suave=50)
    T_ = Matrix(((-1, 0, 0, 0), (0, -.92, -.38, -L - .02), (0, -.38, .92, z0 - .005), (0, 0, 0, 1))); malha([(x * 1.02, z * 1.02, 0) for x, z in pf] + [(x * .92, z * .92 + .010, .028) for x, z in pf] + [(0, .15, .032)], [t for i in range(k) for j in [(i + 1) % k] for t in ((i, j, k + j), (i, k + j, k + i), (k + i, k + j, 2 * k))], 'tinge', 'tampa', T_, 50)
    for i, (x, z, g, c) in enumerate(((-.045, .055, -9, 'leite'), (.050, .095, 11, 'semente'), (-.01, .150, -3, 'leite'))): E_ = onde((x, -L - .035 - .02 * (2 - i), z0 + z), 70, 0, 0) @ Matrix.Rotation(R(g), 4, 'Z'); placa((.21, .135, .014), c, E_, .15); grao((0, .0, .016), .020, 'rubro', (1, 1, .5), E_)
    m('ouro', .008).caixa((.022, .030, .20), (.205, -.02, .92)); m.fim(); [placa((.150, .100, .020), 'rubro', onde((.275, -.02, .985), g), .3) for g in (90, -90)]; caracol(onde((-.01, .10, .968), 0, 0, 60, 1.2)); capim((-.14, -.08, .01), 'mata2', 4, .045, .14); flor((.14, -.10, .08), 'amarelo', .07, 35, 15); flor((.05, -.15, .06), 'leite', .055, 35, 0)


# ------------------------------------------------------------------ brincar
def balanco(m):
    """So a armacao, com um laco na trave. A cadeirinha e a corda balancam a parte."""
    g = m('madeira2', 0)
    for s in (-1, 1):
        for y in (-.36, .36): g.membro((s * .435, y, -.01), (s * .395, 0, 1.20), .038, .034, segs=6)
        g.membro((s * .425, -.215, .47), (s * .425, .215, .47), .024, segs=5)
    m('tinge', 0).membro((-.45, 0, 1.225), (.45, 0, 1.225), .048, segs=8); m.fim()
    for s in (-1, 1): leque([(s * .455, .040 * math.cos(w) * -s, 1.225 + .040 * math.sin(w)) for w in np.arange(6) * math.pi / 3][::-1], (s * .478, 0, 1.225), 'tinge2', 'ponta', dupla=True); aro((s * .17, 0, 0), .052, .052, .045, 'corda', 7, .006, onde((s * .17 - .022, 0, 1.225), 0, 90, 0) @ Matrix.Translation((-s * .17, 0, 0)))
    leque([(.20 * (1 + .2 * math.sin(3 * w)) * math.cos(w), .15 * math.sin(w), .006) for w in np.arange(9) * 2 * math.pi / 9], (0, 0, .010), 'chao2', 'gasto'); capim((-.30, .10, 0), 'mata2', 4, .045, .13); capim((.33, -.18, 0), 'mata', 4, .045, .12, 20); flor((-.36, -.20, .08), 'amarelo', .06, 30, -10)


def balanco_assento(m):
    """Tabua, corda e florzinha enrolada. Origem na trave: balanca em X."""
    for s in (-1, 1): palito([(s * .17, 0, .02), (s * .172, .004, -.40), (s * .17, 0, -.80)], .015, .015, 'corda', 5); grao((s * .17, 0, -.875), .032, 'corda'); [leque([(s * .17 + .036 * math.cos(w + a), -.018, z + .036 * math.sin(w + a)) for w in np.arange(5) * 2 * math.pi / 5], (s * .17, -.034, z), c, 'florzinha') for z, c, a in ((-.28, 'petala', 0), (-.44, 'leite', .5), (-.60, 'amarelo', .2))]; palito([(s * .17, -.012, -.33), (s * .20, -.03, -.36)], .014, .004, 'mata', 3)
    m('tinge', .022).caixa((.47, .21, .055), (0, 0, -.835))


def gangorra(m):
    """Cavalete de tora e terra gasta nas duas pontas."""
    g = m('madeira', 0)
    for y in (-.115, .115): g.membro((-.17, y * 1.25, -.01), (.0, y, .335), .036, segs=6).membro((.17, y * 1.25, -.01), (.0, y, .335), .036, segs=6)
    m('metal2', 0).membro((0, -.17, .335), (0, .17, .335), .026, segs=6); m.fim(); [grao((0, s * .185, .335), .036, 'moeda_luz', (1, .6, 1)) for s in (-1, 1)]
    for s in (-1, 1): leque([(s * .37 + .10 * math.cos(w), .09 * math.sin(w), .006) for w in np.arange(8) * math.pi / 4], (s * .37, 0, .010), 'chao2', 'gasto')
    capim((.05, -.22, 0), 'mata2', 4, .045, .12); capim((-.22, .16, 0), 'mata', 4, .045, .13, 30)


def galinha(M, c='leite'):
    bolota((0, .02, .085), .090, c, (.92, 1.18, .92), M, 9, 5); bolota((0, -.070, .175), .056, c, (1, 1, 1.05), M); palito([(0, .09, .10), (0, .17, .20)], .052, .022, c, 5, M); palito([(0, -.115, .172), (0, -.165, .160)], .020, .003, 'laranja', 4, M); grao((0, -.115, .138), .016, 'rubro', (.8, .8, 1.2), M)
    for y, z, r in ((-.095, .238, .020), (-.065, .248, .024), (-.035, .236, .019)): grao((0, y, z), r, 'rubro', (.7, 1, 1.1), M)
    for s in (-1, 1): grao((s * .038, -.108, .190), .011, 'olho', M=M); leque([(s * .080, -.03, .10), (s * .082, .06, .125), (s * .070, .12, .10), (s * .080, .05, .045)][::-s], (s * .102, .04, .085), 'semente', 'asa', M)


def gangorra_tabua(m):
    """Tabua com alca e uma galinha esperando o outro. Origem no eixo: balanca em Z."""
    G_ = onde((0, 0, .045), 0, -9); m('tinge', .020).caixa((.95, .185, .050), (0, 0, 0), M=G_); c = m('leite', .02)
    for s in (-1, 1): c.caixa((.17, .205, .035), (s * .375, 0, .035), M=G_)
    m.fim()
    for s in (-1, 1): palito([(s * .255, -.07, .01), (s * .250, -.07, .15), (s * .250, .07, .15), (s * .255, .07, .01)], .017, .017, 'moeda_luz', 4, G_, False)
    galinha(G_ @ onde((-.385, .0, .048), 0, 9, 28, 1.05))


def escorregador(m):
    """Escada, tabuleiro e uma calha de massinha que faz onda no fim. Caixa de areia com baldinho."""
    monte((.36, -.02, 0), .125, .27, .035, 'areia', 9); g = m('madeira2', 0)
    for s in (-1, 1): g.membro((-.455, s * .155, -.01), (-.305, s * .155, .80), .028, segs=5); palito([(-.305, s * .155, .78), (-.30, s * .155, 1.05), (-.22, s * .155, 1.10), (-.12, s * .160, .92)], .022, .022, 'moeda_luz', 5); palito([(-.13, s * .150, -.01), (-.13, s * .150, .76)], .028, .028, 'madeira2', 5)
    for k in range(4): z = .15 + .17 * k; palito([(-.455 + .185 * z, -.165, z), (-.455 + .185 * z, .165, z)], .024, .024, 'madeira', 5, ponta=False)
    m('madeira', .015).caixa((.225, .34, .045), (-.215, 0, .795)); w = .170; q = [(-.135, .845), (-.06, .815), (.03, .69), (.12, .52), (.20, .34), (.285, .185), (.37, .110), (.465, .105)]; v = []
    for i, (x, z) in enumerate(q):
        a, b = q[max(0, i - 1)], q[min(len(q) - 1, i + 1)]; d = V((b[0] - a[0], 0, b[1] - a[1])).normalized(); u = V((-d.z, 0, d.x)); p = V((x, 0, z)); v += [p + V((0, y, 0)) + u * h for y, h in ((-w, -.035), (-w, .075), (-w + .038, .082), (-w + .055, .0), (w - .055, .0), (w - .038, .082), (w, .075), (w, -.035))]
    n = 8; t = [k for i in range(len(q) - 1) for j in range(n) for l in [(j + 1) % n] for k in ((i * n + j, (i + 1) * n + j, (i + 1) * n + l), (i * n + j, (i + 1) * n + l, i * n + l))]; tom = [(.84 if j == 0 or j == 6 else .90 if j == 3 else 1) for i in range(len(q) - 1) for j in range(n) for _ in (0, 1)]; f = 7 * n; malha(v, t + [x[::-1] for x in [(f, f + 1, f + 2), (f, f + 2, f + 3), (f, f + 3, f + 4), (f, f + 4, f + 7), (f + 4, f + 5, f + 6), (f + 4, f + 6, f + 7)]], 'tinge', 'calha', None, 40, tom + [.84] * 6)
    palito([(.27, -.10, .0), (.27, -.10, .16)], .024, .024, 'madeira2', 5); palito([(.27, .10, .0), (.27, .10, .16)], .024, .024, 'madeira2', 5); m.fim()
    B_ = onde((.12, -.33, 0), 0, 0, 20); anel(((.045, 0), (.066, .10), (.054, .10), (.045, .06)), 'azul', 8, B_); disco(.055, .078, 'areia', 8, B_); palito([(-.062, 0, .095), (-.04, 0, .155), (.04, 0, .155), (.062, 0, .095)], .008, .008, 'leite', 3, B_, False); palito([(.02, .01, .08), (.05, .03, .19)], .012, .014, 'rubro', 4, B_); capim((-.38, -.28, 0), 'mata2', 4, .045, .13)


def risco(pts, larg, cor_, M, dobra=0):
    """Traco de giz grosso, deitado no plano local."""
    P_ = [V((*p, 0)) for p in pts]; v = []
    for i, p in enumerate(P_): d = (P_[min(i + 1, len(P_) - 1)] - P_[max(i - 1, 0)]).normalized(); l = V((-d.y, d.x, 0)) * larg / 2; v += [p + l, p - l]
    malha(v, [k for i in range(len(P_) - 1) for a in [2 * i] for k in ((a, a + 1, a + 3), (a, a + 3, a + 2))], cor_, 'risco', M)


ALGARISMOS = {'1': [[(-.025, .035), (.008, .060), (.008, -.060)]], '2': [[(-.035, .030), (-.012, .058), (.025, .052), (.034, .022), (-.035, -.055), (.040, -.055)]], '3': [[(-.032, .055), (.032, .055), (.0, .012), (.034, -.018), (.018, -.055), (-.034, -.046)]], '4': [[(.018, .060), (-.038, -.018), (.042, -.018)], [(.020, .020), (.020, -.062)]]}


def amarelinha(m):
    """Casas de massa com numero, ceu com nuvem e a pedrinha ja jogada."""
    def casa(x, y, w, h, c, giro, num=None):
        M = onde((x, y, -.002), 0, 0, giro); placa((w, h, .036), c, M, .34)
        for q in ALGARISMOS.get(num, ()): risco(q, .022, 'noite' if c == 'leite' else 'leite', M @ onde((0, 0, .0365)))
    casa(0, -.365, .235, .215, 'tinge', 2, '1'); casa(-.122, -.132, .225, .215, 'leite', -2, '2'); casa(.122, -.128, .225, .215, 'tinge', 1.5, '3'); casa(0, .102, .235, .215, 'leite', -1.5, '4')
    b = [(.30, .235), (.315, .30)] + [(.30 * math.cos(R(a)), .30 + .165 * math.sin(R(a))) for a in (30, 60, 90, 120, 150)] + [(-.315, .30), (-.30, .235)]; k = len(b); v = [(x, y, -.01) for x, y in b] + [(x * .94, .33 + (y - .33) * .90, .036) for x, y in b] + [(0, .33, .040)]; malha(v, [t for i in range(k) for j in [(i + 1) % k] for t in ((i, j, k + j), (i, k + j, k + i), (k + i, k + j, 2 * k))], 'ceu', 'ceu', suave=50)
    for x, y, r in ((-.095, .315, .055), (-.02, .335, .072), (.070, .315, .058)): leque([(x + r * math.cos(w), y + r * .80 * math.sin(w), .038) for w in np.arange(8) * math.pi / 4], (x, y, .062), 'leite', 'nuvem')
    leque([(.185 + .042 * math.cos(w), .385 + .038 * math.sin(w), .036) for w in np.arange(7) * 2 * math.pi / 7], (.185, .385, .058), 'moeda_luz', 'sol'); grao((.045, -.055, .055), .032, 'pedra2', (1.2, 1, .75))
    for x, y, a, c in ((-.30, -.36, 30, 'petala'), (-.23, -.41, -25, 'amarelo')): M = onde((x, y, .018), 0, 0, a); palito([(-.05, 0, 0), (.05, 0, 0)], .018, .015, c, 5, M)
    for x, y in ((.33, -.36), (.28, -.30), (.36, .02)): marca_chata(x, y, .035, .022, 40, 'chao2', 6, .012, int(x * 50))


def pipa(m):
    """Mourao com a lata de linha. A pipa voa a parte, presa na ponta."""
    m('casca', 0).membro((-.24, .05, -.02), (-.25, .05, .72), .070, .058, segs=8); leque([(-.25 + .052 * math.cos(w), .05 + .052 * math.sin(w), .752) for w in np.arange(8) * math.pi / 4], (-.25, .05, .765), 'saco', 'corte'); monte((-.24, .05, 0), .15, .14, .05, 'terra_media', 8); aro((-.248, .05, .60), .061, .060, .055, 'corda', 8, .010)
    C = onde((.10, -.24, 0), 0, 0, 25); anel(((.080, 0), (.080, .022), (.052, .035), (.056, .115), (.082, .125), (.082, .150), (.0, .152)), 'corda', 9, C); anel(((.082, -.002), (.086, .012), (.082, .026)), 'azul', 9, C); anel(((.083, .124), (.087, .138), (.083, .152), (.03, .155)), 'azul', 9, C); palito([(.05, 0, .07), (-.10, .03, .015), (-.22, .10, .01)], .008, .008, 'leite', 3, C); capim((-.37, -.05, 0), 'mata2', 4, .045, .14); capim((.24, .12, 0), 'mata', 4, .045, .13, 30)


def pipa_voa(m):
    """Pipa de seda com rabiola. Origem na ponta do mourao: balanca em Z."""
    K = onde((.335, -.06, .74), 34, 14, -8); w, a, b = .225, .235, .30; Q4 = [((0, 0), (w, .02), (0, a), 'tinge'), ((0, 0), (0, a), (-w, .02), 'leite'), ((0, 0), (-w, .02), (0, -b), 'tinge'), ((0, 0), (0, -b), (w, .02), 'moeda_luz')]
    K = onde((.335, -.06, .74), 52, 0, 0) @ Matrix.Rotation(R(14), 4, 'Z')
    for p, q, r, c in Q4: v = [(*p, .030), (*q, 0), (*r, 0)]; malha(v, [(0, 1, 2)], c, 'seda', K, dupla=True)
    palito([(-w * 1.03, .02, .008), (0, .0, .038), (w * 1.03, .02, .008)], .010, .010, 'madeira', 3, K); palito([(0, a * 1.04, .008), (0, 0, .040), (0, -b * 1.03, .008)], .010, .010, 'madeira', 3, K); t = K @ V((0, -b, 0)); palito([(0, 0, .0), (.10, -.03, .33), (K @ V((0, 0, .02)))], .006, .006, 'leite', 3)
    q = [t, t + V((.05, -.01, -.13)), t + V((-.01, -.02, -.25)), t + V((-.09, -.01, -.35)), t + V((-.06, .0, -.47))]; palito(q, .007, .007, 'leite', 3)
    for i in range(8): u = i / 7 * 3.7 + .2; k = min(3, int(u)); p = q[k].lerp(q[k + 1], u - k); g = .062 - .003 * i; malha([p, p + V((-g, -.02, -.012)), p + V((-g * .8, .0, -.052)), p + V((g, -.02, .010)), p + V((g * .8, .0, -.035))], [(0, 1, 2), (0, 4, 3)], ('tinge', 'moeda_luz', 'leite')[i % 3], 'rabiola', dupla=True)
    grao((0, 0, 0), .018, 'corda')


def carrinho_mao(m):
    """Aposentado do servico pesado: agora carrega flor."""
    M = onde((0, 0, 0), 0, 0, 12); m('tinge', .035).caixa((.46, .36, .22), (-.02, 0, .33), (0, 4, 0), (1.32, 1.24), M=M); m('terra_media', 0).caixa((.54, .39, .03), (-.02, 0, .432), (0, 4, 0), M=M); r = m('borracha', .025); r.cone(.135, .135, .075, (-.345, .0375, .135), (90, 0, 0), segs=12, M=M); m('moeda_luz', .010).cone(.062, .062, .095, (-.345, .0475, .135), (90, 0, 0), segs=8, M=M); g = m('madeira2', 0)
    for s in (-1, 1): g.membro((-.345, s * .075, .135), (-.05, s * .155, .225), .024, segs=5, M=M).membro((-.05, s * .155, .225), (.455, s * .185, .335), .024, segs=5, M=M); palito([(.375, s * .180, .318), (.47, s * .186, .338)], .034, .032, 'noite', 5, M); palito([(.12, s * .150, .25), (.17, s * .165, -.01)], .026, .024, 'metal2', 4, M)
    m.fim()
    for i, (x, y, z, c, r, tb, az) in enumerate(((-.21, -.12, .58, 'petala', .115, 42, -12), (.02, -.15, .56, 'amarelo', .125, 46, 0), (.20, -.10, .60, 'leite', .110, 40, 16), (-.12, .06, .70, 'lilas', .110, 30, -8), (.11, .07, .72, 'petala', .115, 28, 8), (-.27, .06, .60, 'leite', .090, 26, -30), (.26, .10, .60, 'azul2', .095, 28, 28))): q = M @ V((x, y, z)); p = M @ V((x * .8, y * .6 + .02, .44)); palito([p, q + V((0, .03, -.02))], .016, .014, 'caule', 3); flor(q, c, r, tb, az + 12, 5 if i % 2 else 7, 'laranja' if c == 'amarelo' else 'ipe')
    for a, x, y in ((200, -.20, -.08), (265, .0, -.12), (330, .19, -.08), (60, .15, .12), (140, -.18, .12)): q = M @ V((x, y, .43)); fronde(q, a, .19, .055, .14, .18, 'mata2' if a % 2 else 'mata', 2, .92, .2)


def barril(m):
    """Ninguem lembra o que tem dentro. O que tem dentro lembra."""
    n = 14; anel(((.27, -.01), (.325, .16), (.345, .32), (.325, .48), (.285, .60), (.235, .60), (.225, .50)), 'tinge', n, suave=50, tons=(1, .84, .94, .78, 1, .88, .96)); disco(.24, .525, 'carvao', 10)
    for z, a, b in ((.075, .300, .318), (.455, .338, .325)): aro((0, 0, z), a + .004, b + .004, .055, 'metal2', n, .010)
    for a in (262, 276): grao(polar(.330, a, .48), .014, 'metal')
    T_ = onde((0, .045, .672), -17, 5, 8); m('madeira2', .015).cone(.285, .285, .045, (0, 0, 0), segs=n, M=T_).caixa((.40, .075, .035), (0, 0, .055), M=T_); m.fim()
    for s in (-1, 1): bolota((s * .072 - .01, -.165, .600), .054, 'branco', (1, .8, 1), None, 8, 5); grao((s * .066 - .01, -.207, .602), .026, 'olho', (1, .6, 1.2))
    for s in (-1, 1): [grao((s * .165 + d, -.268 + abs(s * .165 + d) * .22, .606), .030, 'cacto2', (.8, 1.2, .8)) for d in (-.045, 0, .045)]      # dedinhos na borda
    capim((.33, -.17, 0), 'mata2', 4, .045, .14); capim((-.30, -.24, 0), 'mata', 4, .045, .13, 30); monte((-.17, -.30, 0), .09, .05, .06, 'musgo', 6)


def pilha_lenha(m):
    """Para o forno e para o frio: por isso o cachecol."""
    n = 7; k = 0; rn = random.Random(8)
    for l, (z, xs, r) in enumerate(((.095, (-.30, -.10, .10, .30), .100), (.265, (-.20, .0, .20), .100), (.430, (-.10, .10), .098), (.585, (0,), .092))):
        for x in xs:
            f = r * rn.uniform(.92, 1.03); y0, y1 = -.31 - rn.uniform(0, .05), .27 + rn.uniform(0, .05); a0 = rn.random(); q = [(x + f * (1 + .06 * math.sin(3 * w + k)) * math.cos(w), z + f * (1 + .06 * math.sin(3 * w + k)) * math.sin(w)) for w in np.arange(n) * 2 * math.pi / n + a0]
            malha([(a, y, b) for y in (y0, y1) for a, b in q], [t for i in range(n) for j in [(i + 1) % n] for t in ((i, n + j, j), (i, n + i, n + j))], ('casca', 'casca2', 'couro')[k % 3], 'tora'); leque([(a, y0 - .001, b) for a, b in q], (x, y0 - .010, z), 'saco' if k % 2 else 'grao', 'corte'); leque([(x + (a - x) * .5, y0 - .010, z + (b - z) * .5) for a, b in q], (x, y0 - .014, z), 'couro', 'anel'); leque([(a, y1, b) for a, b in q][::-1], (x, y1 + .012, z), 'grao', 'corte'); k += 1
    for s in (-1, 1): palito([(s * .43, -.17, -.01), (s * .425, -.17, .50)], .034, .032, 'madeira2', 5); palito([(s * .43, .17, -.01), (s * .425, .17, .50)], .034, .032, 'madeira2', 5)
    pts = [(-.375, .245), (-.300, .335), (-.200, .490), (-.103, .645), (0, .700), (.103, .645), (.200, .490), (.300, .335), (.375, .245)]      # cachecol listrado por cima da pilha
    for i, (a, b) in enumerate(zip(pts, pts[1:])): malha([(a[0], -.20, a[1] + .012), (b[0], -.20, b[1] + .012), (b[0], -.03, b[1] + .012), (a[0], -.03, a[1] + .012)], [(0, 1, 2), (0, 2, 3)], 'azul' if i % 2 else 'amarelo', 'cachecol')
    M = onde((.30, -.335, .36), 0, -12, -10); palito([(0, 0, .0), (.02, 0, .13), (.03, 0, .27)], .020, .018, 'madeira2', 5, M); malha([(-.10, -.012, .035), (-.10, .012, .035), (-.10, .012, -.055), (-.10, -.012, -.055), (.035, -.028, .030), (.035, .028, .030), (.035, .028, -.030), (.035, -.028, -.030)], [(0, 4, 5), (0, 5, 1), (4, 7, 6), (4, 6, 5), (3, 2, 6), (3, 6, 7), (0, 3, 7), (0, 7, 4), (1, 5, 6), (1, 6, 2), (0, 1, 2), (0, 2, 3)], 'metal', 'machado', M @ onde((0, 0, .27)), 30)
    palito([(-.36, -.38, 0), (-.36, -.38, .06)], .022, .020, 'leite', 5); grao((-.36, -.38, .075), .055, 'laranja', (1, 1, .7))


# ------------------------------------------------------------------ placas
def coracao_chato(M, r, cor_, esp=.02):
    b = [(0, -.95), (.55, -.35), (.92, .15), (.80, .62), (.40, .75), (.0, .42), (-.40, .75), (-.80, .62), (-.92, .15), (-.55, -.35)]; leque([(x * r, y * r, 0) for x, y in b], (0, .05 * r, esp), cor_, 'coracao', M)


def placa_madeira(m):
    """Bem-vindo a fazenda, com broto, coracao e um passarinho recepcionista."""
    for s in (-1, 1): m('madeira', 0).membro((s * .27, .06, -.02), (s * .265, .06, .98), .046, .040, segs=6)
    B_ = onde((0, -.005, .66), 90 - 16, 0, 0); m('tinge', .035).caixa((.92, .50, .070), (0, 0, 0), (0, 0, 1.5), M=B_); t = m('madeira2', .015); t.caixa((.96, .055, .10), (0, .255, .0), (0, 0, 1.5), M=B_).caixa((.96, .055, .10), (0, -.255, .0), (0, 0, 1.5), M=B_); m.fim(); F = B_ @ onde((0, 0, .037), 0, 0, 1.5)
    for x, y, l in ((-.10, .115, .46), (-.13, .030, .40)): risco([(x - l / 2, y), (x - l / 4, y + .012), (x, y - .004), (x + l / 4, y + .010), (x + l / 2, y)], .040, 'leite', F)
    risco([(-.30, -.095), (-.18, -.080), (-.06, -.095)], .030, 'leite', F); coracao_chato(F @ onde((.055, -.10, 0)), .058, 'petala')
    palito([(.285, -.14, .004), (.285, .02, .010)], .018, .014, 'verde_claro', 4, F); [leque([(.285, .0, .006), (.285 + s * .075, -.005, .006), (.285 + s * .125, .075, .006), (.285 + s * .045, .095, .006)][::s], (.285 + s * .065, .045, .030), 'verde_claro', 'broto', F) for s in (-1, 1)]
    for x in (-.41, .41): grao((x, .185, .0), .020, 'metal2', (1, 1, .6), F)
    passarinho(onde((-.27, .05, .955), 0, 0, 22, 1.25), 'amarelo', 'leite'); capim((.27, -.06, 0), 'mata2', 4, .05, .15); capim((-.30, -.04, 0), 'mata', 4, .05, .14, 30); flor((.36, -.13, .10), 'petala', .075, 35, 12); flor((-.20, -.14, .09), 'leite', .065, 35, -8); flor((.17, -.16, .07), 'amarelo', .055, 35, 5)


def bandeirinhas(m):
    """Dois mouroes e a corda presa. Os panos vem em duas poses."""
    for s, h in ((-1, 1.36), (1, 1.42)): m('madeira2', 0).membro((s * .43, .02, -.02), (s * .425, .02, h), .044, .038, segs=6); grao((s * .425, .02, h + .03), .052, 'tinge'); monte((s * .40, .02, 0), .09, .11, .05, 'terra_media', 8, s); [aro((s * .427, .02, z), .043, .043, .05, 'corda', 6, .006) for z in (h - .17, h - .50)]; capim((s * .36, -.08, 0), 'mata2', 4, .045, .12, 30 * s)
    m.fim()
    for i in range(5):      # fita enrolada nos dois paus
        for s in (-1, 1): z = .14 + .17 * i; palito([(s * .428 - .046, -.02, z), (s * .428, -.030, z + .035), (s * .428 + .046, -.018, z + .070)], .014, .014, 'tinge' if i % 2 else 'leite', 3)


def bandeirinhas_pano(pose):
    def fn(m):
        k = 0
        for a, b, cai, n in (((-.41, 0, .0), (.41, 0, .06), .13, 5), ((-.41, .02, -.33), (.41, .02, -.27), .12, 5)):
            f = corda_caida(a, b, cai, 10); palito(f, .009, .009, 'corda', 3)
            for i in range(n):
                u = .9 + i * 8.2 / (n - 1); p, q = f[int(u)].lerp(f[int(u) + 1], u % 1), f[min(10, int(u + .1) + 1)]; d = (f[min(10, int(u) + 1)] - f[int(u)]).normalized(); w = .064; s = math.sin(i * 1.9 + pose * 2.4 + k); h = V((.018 * s, -.055 * s - .01, -.215)); M_ = p + h * .5 + V((0, -.030 * s, 0)); c = ('tinge', 'moeda_luz', 'leite', 'tinge', 'turquesa', 'tinge', 'leite', 'petala', 'tinge', 'moeda_luz')[k]; k += 1
                v = [p - d * w, p + d * w, M_ + d * w, M_ - d * w, p + h + d * w * 1.02, p + h * .72, p + h - d * w * 1.02]; malha(v, [(1, 0, 3), (1, 3, 2), (2, 3, 5), (2, 5, 4), (3, 6, 5)], c, 'bandeira', None, 180, None, True)
    return fn


def quadro_avisos(m):
    """Procura-se: colher de pau. Tem outras noticias, menos urgentes."""
    for s in (-1, 1): m('madeira', .012).caixa((.075, .075, 1.12), (s * .40, .06, .55))
    B_ = onde((0, .01, .70), 90 - 12); m('couro', .012).caixa((.76, .60, .05), (0, 0, 0), M=B_); t = m('madeira2', .015); t.caixa((.86, .06, .085), (0, .315, .005), M=B_).caixa((.86, .06, .085), (0, -.315, .005), M=B_); [t.caixa((.06, .62, .085), (s * .40, 0, .005), M=B_) for s in (-1, 1)]
    for s in (-1, 1): m('tinge' if s < 0 else 'tinge2', .022, f'telha{s}').caixa((.95, .25, .055), (0, .06 + s * .105, 1.145), (-s * 32, 0, 0))
    m('madeira', .012).caixa((.96, .05, .045), (0, .06, 1.215)); m.fim(); F = B_ @ onde((0, 0, .026))
    for x, y, w, h, g, c, p in ((-.135, .03, .30, .42, 3, 'leite', 'rubro'), (.165, .13, .21, .21, -7, 'moeda_luz', 'azul'), (.205, -.13, .22, .19, 6, 'ceu', 'rubro'), (.02, -.225, .13, .09, -12, 'petala', 'moeda_luz')):
        P2 = F @ onde((x, y, .002), 0, 0, g); malha([(-w / 2, -h / 2, .020), (0, -h / 2, .006), (w / 2, -h / 2, .024), (w / 2, h / 2, .004), (0, h / 2, .002), (-w / 2, h / 2, .004)], [(0, 1, 4), (0, 4, 5), (1, 2, 3), (1, 3, 4)], c, 'papel', P2); grao((0, h / 2 - .025, .022), .022, p, M=P2)
        if w == .30: C = P2 @ onde((.0, -.045, .024), 0, 0, -28); risco([(0, -.13), (0, .04)], .030, 'casca', C); leque([(.046 * math.cos(a), .085 + .062 * math.sin(a), .0) for a in np.arange(8) * math.pi / 4], (0, .085, .014), 'casca', 'colher', C); risco([(-.09, .135), (.03, .140), (.10, .132)], .022, 'noite', P2 @ onde((0, 0, .012)))
        elif c == 'moeda_luz': [risco([(-.07, yy), (.0, yy + .004), (.07 - .03 * (yy < 0), yy)], .016, 'noite', P2 @ onde((0, 0, .018))) for yy in (.035, .0, -.035)]
        elif c == 'ceu': leque([(-.05 + .030 * math.cos(a), .02 + .030 * math.sin(a), .016) for a in np.arange(7) * 2 * math.pi / 7], (-.05, .02, .022), 'moeda_luz', 'sol', P2); leque([(-.09, -.07, .024), (.09, -.07, .024), (.07, -.02, .018), (0, -.005, .018), (-.07, -.03, .018)], (0, -.05, .026), 'mata2', 'morro', P2)
    capim((.36, -.06, 0), 'mata2', 4, .05, .15); capim((-.38, -.04, 0), 'mata', 4, .05, .14, 30); toco((.16, -.24, 0), .10, .13, 'casca', 'saco', 7)


def ripa(x, y, h, w=.085, e=.045, cor_='tinge', M=None, tom=1., torta=0.):
    """Ripa de massa: ponta de dedo, canto liso, um tiquinho torta."""
    a, b = w / 2, e / 2; P_ = [(-a, -.01), (a, -.01), (a * 1.04, h - w * .48), (a * .55, h - w * .05), (-a * .55, h), (-a * .98, h - w * .44)]; k = len(P_); v = [(x + px + pz * torta, y + d, pz) for d in (-b, b) for px, pz in P_]
    malha(v, [t for i in range(1, k - 1) for t in ((0, i, i + 1), (k, k + i + 1, k + i))] + [t for i in range(1, k) for j in [(i + 1) % k] for t in ((i, k + i, k + j), (i, k + j, j))], cor_, 'ripa', M, 110, [tom] * (2 * (k - 2) + 2 * (k - 1)))


def viga(x0, x1, y, z, h, e, cor_='tinge', tom=1.):
    """Travessa sem tampa: a ponta some no vizinho."""
    a, b = h / 2, e / 2; v = [(x, y + dy, z + dz) for x in (x0, x1) for dy, dz in ((-b, -a), (-b, a), (b, a), (b, -a))]; malha(v, [t for i in range(4) for j in [(i + 1) % 4] for t in ((i, 4 + i, 4 + j), (i, 4 + j, j))], cor_, 'viga', suave=30, tons=[tom] * 8)


def cerquinha_poste(m): ripa(0, 0, .585, .120, .105); bolota((0, 0, .610), .058, 'tinge', (1, 1, .95), None, 6, 4)


def cerquinha_braco(m, s=1):
    """Tudo no meio do quadrado, para o braco girado do vizinho emendar."""
    a, b = (0, .5) if s > 0 else (-.5, 0); viga(a, b, 0, .165, .062, .036, tom=.90); viga(a, b, 0, .375, .062, .036, tom=.90); ripa(s * .205, 0, .485, .108, .070, tom=.97, torta=.03 * s); ripa(s * .395, 0, .520, .108, .070, torta=-.035 * s)


def cerquinha_inteira(m): cerquinha_poste(m); cerquinha_braco(m, 1); cerquinha_braco(m, -1)


def sebe(xs, w, h, seme, fecha=False):
    """Rolo de massa apertado com a mao. `xs` = (x, gordura): cada aperto vira um calombo; a gordura 1 da divisa emenda no vizinho."""
    k = 8; v = []; A = [math.pi * i / (k - 1) for i in range(k)]
    for i, (x, g) in enumerate(xs):
        f = 0 if g == 1 else 1
        for a in A: c, s_ = math.cos(a), math.sin(a); d = f * rn3((x * 9, c * 3, s_ * 3), 1, seme + 7); v.append((x + .018 * d, -w * g * math.copysign(abs(c) ** .80, c) * (.90 if s_ < .1 else 1 + .10 * d), h * g ** 1.3 * s_ ** .85 * (1 + .07 * d) if s_ > 1e-6 else -.01))
    n = len(xs) - 1; rn = random.Random(seme); t = [q for i in range(n) for j in range(k - 1) for q in ((i * k + j, (i + 1) * k + j, (i + 1) * k + j + 1), (i * k + j, (i + 1) * k + j + 1, i * k + j + 1))]
    if fecha: b = n * k; m_ = len(v); v.append((xs[-1][0] + .02, 0, h * xs[-1][1] * .45)); t += [(b + j, m_, b + j + 1) for j in range(k - 1)]
    if xs[-1][0] < xs[0][0]: t = [x[::-1] for x in t]
    malha(v, t, 'mata', 'sebe', None, 180, [rn.uniform(.90, 1.06) for _ in t])


def folha_gorda(M, g, cor_, abre=1.):
    """Folhinha em relevo: quatro triangulos, nervura alta e ponta solta."""
    malha([(0, -g, -.004), (g * .62 * abre, g * .05, .004), (0, g * 1.25, .022), (-g * .62 * abre, g * .05, .004), (0, .0, .026)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], cor_, 'folhinha', M, 40)


def folhas_na_sebe(n, x0, x1, w, h, seme):
    rn = random.Random(seme)
    for i in range(n):
        x = x0 + (x1 - x0) * (i + rn.uniform(.2, .8)) / n; a = R((30, 72, 104, 50, 140, 88, 16)[i % 7] + rn.uniform(-6, 6)); c, s_ = math.cos(a), math.sin(a); g = 1 - .13 * math.sin(math.pi * min(1, abs(abs(x) - .5) / .30))
        folha_gorda(onde((x, -w * g * math.copysign(abs(c) ** .80, c), h * g ** 1.3 * s_ ** .85), 90 - math.degrees(math.atan2(s_ * w, c * h * .8)), 0, 0) @ Matrix.Rotation(rn.uniform(0, 6.28), 4, 'Z') @ onde((0, 0, -.006), 14), rn.uniform(.048, .062), ('mata2', 'copa_luz', 'mata2')[i % 3])


def cerca_viva_poste(m):
    """Moita mais alta, redonda, por cima da emenda dos bracos."""
    n = 10; pf = ((.86, -.01), (1.04, .17), (1.0, .36), (.72, .50), (.34, .565)); v = [(.205 * r * (1 + .07 * rn3((math.cos(w) * 2, math.sin(w) * 2, z * 6), 1, 5)) * math.cos(w), .205 * r * (1 + .07 * rn3((math.cos(w) * 2, math.sin(w) * 2, z * 6), 1, 6)) * math.sin(w), z * (1 + .05 * rn3((math.cos(w) * 1.5, math.sin(w) * 1.5, z), 1, 8))) for r, z in pf for w in np.arange(n) * 2 * math.pi / n] + [(0, 0, .585)]
    rn = random.Random(4); malha(v, [t for q in range(4) for i in range(n) for j in [(i + 1) % n] for t in ((q * n + i, q * n + j, q * n + n + j), (q * n + i, q * n + n + j, q * n + n + i))] + [(4 * n + i, 4 * n + (i + 1) % n, 5 * n) for i in range(n)], 'mata', 'moita', None, 180, [t for _ in range(4 * n) for t in (rn.uniform(.93, 1.05),) * 2] + [1.03] * n)
    for i in range(10): a = 137.5 * i + 200; e = (18, 50, 5, 72, 34)[i % 5]; p = polar(.205 * (1.10 if e < 10 else 1.09 if e < 30 else .95 if e < 45 else .72 if e < 60 else .40), a, .17 + .41 * math.sin(R(e))); folha_gorda(onde(p, 0, 0, a + 90) @ onde((0, 0, 0), 90 - e) @ Matrix.Rotation(i * 1.9, 4, 'Z') @ onde((0, 0, -.002)), .050, ('mata2', 'copa_luz')[i % 2])


def por_lado(s, ponta=False):
    q = [(.10, .94), (.21, .90), (.31, .87), (.41, .96), (.5, 1)] if not ponta else [(.10, .94), (.21, .90), (.30, .88), (.40, .92), (.465, .62)]; sebe([(s * x, g) for x, g in q], .180, .445, 6 + s, ponta); folhas_na_sebe(9, *sorted((s * .22, s * .45)), .180, .445, 8 + s)
    flor((s * .345, -.142, .245), 'leite' if s > 0 else 'petala', .074, 50, 0, 5)


def cerca_viva_braco(m): por_lado(1)
def cerca_viva_inteira(m): cerca_viva_poste(m); por_lado(1, True); por_lado(-1, True)


def portao_flor(m):
    """Portaozinho entreaberto, sino para quem insiste em bater e vaso em cima dos pilares."""
    for s in (-1, 1):
        for k in range(3): m('pedra3' if (k + (s > 0)) % 2 else 'pedra', .035).caixa((.21 - .016 * (k % 2), .21 - .016 * (k % 2), .255), (s * (.375 + .006 * (-1) ** k), .02, .115 + .240 * k), (0, 0, 3 * (-1) ** k))
        placa((.235, .24, .060), 'pedra3', onde((s * .375, .02, .730)), .45); m.fim(); P2 = (s * .375, .02, .785); anel(((.075, 0), (.108, .095), (.108, .125), (.085, .115)), 'vaso', 8, onde(P2)); monte((P2[0], P2[1], P2[2] + .10), .095, .095, .075, 'mata', 6)
        for x, y, z, c, r, tb, az in ((-.045, -.075, .20, 'petala', .078, 46, -14), (.060, -.055, .22, 'moeda_luz' if s > 0 else 'leite', .072, 40, 24), (.0, .045, .25, 'lilas', .070, 16, 0))[:2 if s > 0 else 3]: flor((P2[0] + x, P2[1] + y, P2[2] + z), c, r, tb, az, 5, 'laranja' if c == 'moeda_luz' else 'ipe')
    for s, g in ((-1, 0), (1, 34)):      # folhas do portao: a direita esta encostada
        D = onde((s * .272, .0, 0), 0, 0, g); n = 3
        for i in range(n): u = (i + .5) / n; h = .40 + .17 * u ** 1.4; ripa(-s * .262 * u, 0, h, .076, .044, 'tinge', D, 1, .03 * (-1) ** i)
        for z in (.13, .32): v0 = D @ V((0, .022, z)); v1 = D @ V((-s * .262, .022, z)); palito([v0, v1], .022, .022, 'tinge2', 4, ponta=False)
    grao((-.045, -.035, .335), .024, 'moeda_luz'); palito([(-.275, -.09, .60), (-.275, -.155, .60)], .012, .012, 'metal2', 3); anel(((.040, -.075), (.030, -.030), (.012, .0)), 'moeda_luz', 7, onde((-.275, -.150, .595))); capim((.30, -.14, 0), 'mata2', 3, .045, .13); capim((-.44, -.13, 0), 'mata', 3, .045, .12, 30)
    f = onde((.02, -.27, 0)); placa((.30, .15, .024), 'saco2', f, .2); risco([(-.09, .0), (-.03, .012), (.03, -.004), (.09, .006)], .030, 'leite', f @ onde((0, 0, .026)))


# ------------------------------------------------------------------ festa
def coroa_festa(m):
    """Guirlanda no cavalete, com laco comprido."""
    for a, b in (((-.31, -.20, -.01), (-.05, .06, .98)), ((.31, -.20, -.01), (.05, .06, .98)), ((0, .42, -.01), (0, .08, .94))): palito([a, b], .034, .028, 'madeira2', 6)
    palito([(-.27, -.13, .22), (.27, -.13, .22)], .030, .030, 'madeira', 5, ponta=False); C = onde((0, -.10, .575), 90 - 20); RR, r, n, k = .275, .080, 14, 6; v = [((RR + r * (1 + .12 * math.sin(5 * a)) * math.cos(b)) * math.cos(a), (RR + r * (1 + .12 * math.sin(5 * a)) * math.cos(b)) * math.sin(a), r * math.sin(b)) for a in np.arange(n) * 2 * math.pi / n for b in np.arange(k) * 2 * math.pi / k]
    malha(v, [t for i in range(n) for j in range(k) for p, q in [((i + 1) % n, (j + 1) % k)] for t in ((i * k + j, p * k + j, p * k + q), (i * k + j, p * k + q, i * k + q))], 'mata', 'guirlanda', C)
    for i in range(11):
        a = 360 / 11 * i + 270 + 16; c = ('petala', 'moeda_luz', 'leite', 'lilas', 'petala', 'azul2', 'leite', 'moeda_luz', 'petala', 'lilas', 'azul2')[i]; F = C @ onde(polar(RR + .012 * (-1) ** i, a, .062)); g = .115 if i % 2 == 0 else .095
        if i in (2, 6): rosa((0, 0, .03), 'rubro', .085, 0, i * 40, F)
        else: flor((0, 0, .012), c, g, 0, i * 25, 5, 'laranja' if c == 'moeda_luz' else 'ipe', 1, F)
    for a in (20, 75, 128, 195, 240, 318): leque([(-.035, -.03, 0), (.035, -.03, 0), (.04, .04, 0), (0, .11, 0), (-.04, .04, 0)], (0, .02, .02), 'mata2', 'folha', C @ onde(polar(RR + .06, a, .03), -20, 0, a - 90))
    L = C @ onde((0, -RR - .015, .085))
    for s in (-1, 1): leque([(s * .010, -.025, 0), (s * .10, -.062, 0), (s * .125, .0, 0), (s * .10, .062, 0), (s * .010, .025, 0)][::s], (s * .075, 0, .045), 'rubro', 'laco', L); malha([(s * .0, -.01, .012), (s * .05, -.02, .012), (s * .115, -.20, .03), (s * .075, -.185, .036), (s * .045, -.225, .03)], [(0, 1, 3), (0, 3, 4), (1, 2, 3)] if s < 0 else [(1, 0, 3), (3, 0, 4), (2, 1, 3)], 'rubro', 'fita', L, 180, None, True)
    grao((0, 0, .025), .034, 'rubro', M=L); [leque([(-.02, -.03, 0), (.02, -.03, 0), (.028, .02, 0), (0, .04, 0), (-.028, .02, 0)], (0, 0, .016), c, 'petala', onde((x, y, .004), 0, 0, x * 300)) for x, y, c in ((-.10, -.36, 'petala'), (.12, -.40, 'moeda_luz'), (.24, -.33, 'leite'))]


def fatia_melancia(M, r):
    b = [(r * math.cos(R(a)), r * math.sin(R(a))) for a in np.linspace(180, 360, 7)]; e = .022
    for s in (-1, 1): malha([(0, s * e, 0)] + [(x * .86, s * e, z * .86) for x, z in b], [((0, i, i + 1) if s < 0 else (0, i + 1, i)) for i in range(1, 7)], 'melancia', 'fatia', M)
    malha([(x * f, y, z * f) for f, y in ((.86, -e), (1, -e * .8), (1, e * .8), (.86, e)) for x, z in b], [t for q in range(3) for i in range(6) for t in ((q * 7 + i, q * 7 + 7 + i, q * 7 + 8 + i), (q * 7 + i, q * 7 + 8 + i, q * 7 + i + 1))], 'casca_mel', 'casca', M, 40); malha([(-r * .86, -e, 0), (r * .86, -e, 0), (r * .86, e, 0), (-r * .86, e, 0)], [(0, 1, 2), (0, 2, 3)], 'melancia', 'corte', M)
    for x, z in ((-.40, -.25), (.0, -.45), (.38, -.28)): grao((x * r, -e, z * r), .014, 'olho', (.8, .5, 1.3), M)


def barraca_praia(m):
    """O teto e uma rodela de melancia. No balcao, mais melancia."""
    for x, y, h in ((-.38, -.24, .98), (.38, -.24, .98), (-.36, .30, 1.30), (.36, .30, 1.30)): palito([(x, y, -.01), (x * .97, y, h * .5), (x * .95, y, h)], .034, .030, 'azeitona', 6)
    T_ = onde((0, .02, 1.17), 27); n = 16; q = ((0, .075), (.24, .062), (.385, .030), (.425, .018), (.480, -.005), (.465, -.055))
    for a, b, c in ((0, 2, 'melancia'), (2, 3, 'casca_mel2'), (3, 5, 'casca_mel')):
        v, t = [], []
        for k in range(a, b + 1): v += [(q[k][0] * math.cos(w), q[k][0] * math.sin(w), q[k][1]) for w in np.arange(n) * 2 * math.pi / n]
        for k in range(b - a): t += [x for i in range(n) for j in [(i + 1) % n] for x in ((k * n + i, k * n + n + i, k * n + n + j), (k * n + i, k * n + n + j, k * n + j))]
        malha(v, t if a else [x for i, x in enumerate(t) if i >= 2 * n or i % 2 == 0], c, 'teto', T_, 60)
    disco(.465, -.050, 'casca_mel2', n, T_ @ Matrix.Rotation(math.pi, 4, 'X') @ Matrix.Translation((0, 0, .10)))
    for r, k, a0 in ((.13, 3, 20), (.28, 7, 0)): [grao(tuple(polar(r, a0 + 360 / k * i, .070 if r < .2 else .055)), .030, 'olho', (.62, 1, .5), T_ @ Matrix.Rotation(0, 4, 'Z')) for i in range(k)]
    m('saco', .02).caixa((.80, .20, .40), (0, -.25, .20)); m('madeira2', .02).caixa((.90, .30, .05), (0, -.26, .425)); m.fim()
    for x in (-.30, -.15, 0, .15, .30): palito([(x, -.355, .02), (x, -.358, .385)], .020, .020, 'palha', 4)
    fatia_melancia(onde((-.22, -.27, .585), -14, 0, 12), .135); fatia_melancia(onde((-.03, -.21, .575), -14, 0, -10), .125); C = onde((.24, -.27, .452)); m('casca_mel', 0).bola(.088, (0, 0, .072), (1, 1, .92), M=C, irr=0); leque([(.050 * math.cos(w), .050 * math.sin(w), .144) for w in np.arange(6) * math.pi / 3], (0, 0, .147), 'coco2', 'agua_de_coco', C); palito([(.0, .0, .14), (.03, -.01, .23), (.075, -.02, .245)], .010, .010, 'rubro', 3, C); flor((-.045, -.045, .150), 'petala', .050, 30, 0, 5, M=C)


def tonel_uva(m):
    """Tina de pisar uva. Alguem saiu correndo e esqueceu as botas."""
    n = 18; anel(((.74, -.01), (.80, .28), (.86, .56), (.79, .57), (.75, .42)), 'madeira2', n, suave=50, tons=(1, .84, .94, .80, 1, .90)); [aro((0, 0, z), a, b, .065, 'metal2', n, .012) for z, a, b in ((.09, .762, .776), (.40, .828, .842))]; disco(.765, .435, 'uva', n, onda=.012)
    rn = random.Random(3); k = 0
    for i in range(42):      # uva por cima, com um buraco de pe no meio
        r = .72 * math.sqrt((i + .5) / 42); a = i * 137.5; x, y, _ = polar(r, a)
        if any((x - px) ** 2 / .016 + (y - py) ** 2 / .042 < 1 for px, py in ((-.14, -.10), (.14, .10))): continue
        grao((x, y, .455 + .02 * rn.random()), .085 + .014 * rn.random(), ('uva2', 'uva', 'uva2', 'roxo')[k % 4], (1, 1, .8)); k += 1
    for px, py in ((-.14, -.10), (.14, .10)): leque([(px + .075 * math.cos(w), py + .135 * math.sin(w), .452) for w in np.arange(8) * math.pi / 4], (px, py, .440), 'jabuticaba', 'pegada')
    for s in (-1, 1): palito([(-.36 + s * .12, -.90, -.01), (-.36 + s * .10, -.755, .66)], .030, .028, 'madeira', 5)
    for z in (.16, .33, .50): palito([(-.485, -.905 + z * .22, z), (-.235, -.905 + z * .22, z)], .026, .026, 'madeira', 5, ponta=False)
    B_ = onde((.50, -.76, 0), 0, 0, 14)      # botas
    for s, g, tb in ((-1, 6, 0), (1, -16, 0)): M = B_ @ onde((s * .085, 0, 0), 0, 0, g); m('bota', 0).membro((0, .03, .05), (0, .035, .20), .058, .066, segs=7, M=M).bola(.066, (0, -.040, .050), (.95, 1.45, .78), M=M, irr=0); anel(((.074, .20), (.078, .235), (.050, .235), (.045, .20)), 'moeda_luz', 7, M @ onde((0, .035, 0)))
    m.fim(); 
    for x, y, z in ((.0, .0, .10), (-.06, -.01, .10), (.06, .0, .10), (-.03, -.045, .085), (.035, -.045, .085), (.0, -.03, .045), (-.02, .01, .16), (.03, .02, .155)): grao((.13 + x, -.86 + y, z), .042, 'uva2' if x < .02 else 'uva')
    palito([(.13, -.84, .17), (.15, -.83, .24)], .014, .012, 'casca', 3); leque([(.16, -.84, .20), (.24, -.90, .19), (.30, -.84, .20), (.25, -.77, .21), (.18, -.78, .21)], (.225, -.84, .235), 'mata2', 'parra')
    q = [(-.82, .14, .50), (-.84, .02, .62), (-.70, -.20, .635), (-.56, -.42, .60)]; palito(q, .018, .012, 'casca', 4); [leque([(x + g * .1 * math.cos(w), y + g * .1 * math.sin(w), z) for w in np.arange(5) * 2 * math.pi / 5 + x * 9], (x, y, z + .035), 'mata' if i % 2 else 'mata2', 'parra') for i, (x, y, z, g) in enumerate(((-.83, .10, .60, 1), (-.77, -.10, .665, 1.1), (-.63, -.32, .65, 1), (-.55, -.45, .62, .8)))]


def mastro_sao_joao(m):
    """Pau de fita com estandarte de estrela, milho e o chapeu de quem subiu."""
    n, k = 6, 13; r = lambda z: .052 - .008 * z / 1.8; v = [(r(1.80 * j / k) * math.cos(w), r(1.80 * j / k) * math.sin(w) + .05, 1.80 * j / k - .01) for j in range(k + 1) for w in np.arange(n) * math.pi / 3 + j * .35]
    for c, f in (('azul', 0), ('leite', 1), ('moeda_luz', 2)): malha(v, [t for j in range(k) for i in range(n) if (i // 2) % 3 == f for q in [(i + 1) % n] for t in ((j * n + i, j * n + q, j * n + n + q), (j * n + i, j * n + n + q, j * n + n + i))], c, 'fita', suave=80)
    grao((0, .05, 1.85), .068, 'moeda_luz'); E_ = onde((0, -.02, 1.50), 90 - 10); palito([(-.25, 0, 1.755), (.25, 0, 1.755)], .020, .020, 'madeira', 4, ponta=False); [grao((s * .255, 0, 1.755), .032, 'rubro') for s in (-1, 1)]
    malha([(-.205, .24, 0), (0, .24, .022), (.205, .24, 0), (.205, -.12, 0), (.0, -.10, .026), (-.205, -.12, 0), (.105, -.235, .012), (-.105, -.235, .012), (0, -.15, .02)], [(0, 5, 4), (0, 4, 1), (1, 4, 3), (1, 3, 2), (5, 7, 8), (5, 8, 4), (4, 8, 6), (4, 6, 3)], 'azul', 'estandarte', E_, 180, None, True); b = [((.125 if i % 2 == 0 else .056) * math.sin(math.pi * i / 5), .06 + (.125 if i % 2 == 0 else .056) * math.cos(math.pi * i / 5), .028) for i in range(10)][::-1]; leque(b, (0, .06, .055), 'moeda_luz', 'estrela', E_)
    for x in (-.155, -.105, -.055): palito([(x, -.20 - (x + .20) * .4, .010), (x, -.27 - (x + .20) * .4, .012)], .016, .020, 'leite', 3, E_)
    for x in (.155, .105, .055): palito([(x, -.20 - (.20 - x) * .4, .010), (x, -.27 - (.20 - x) * .4, .012)], .016, .020, 'leite', 3, E_)
    for i, (a, c) in enumerate(((205, 'rubro'), (250, 'moeda_luz'), (290, 'petala'), (335, 'turquesa'), (60, 'rubro'), (120, 'moeda_luz'))):      # fitas soltas da ponta ao chao
        p = [V((0, .05, 1.78)), V(polar(.17, a, 1.20)) + V((0, .05, 0)), V(polar(.33, a + 8, .60)) + V((0, .04, 0)), V(polar(.42, a + 4, .10))]; l = V((-math.sin(R(a)), math.cos(R(a)), 0)) * .020; malha([x + l * s for x in p for s in (-1, 1)], [t for q in range(3) for t in ((2 * q, 2 * q + 2, 2 * q + 3), (2 * q, 2 * q + 3, 2 * q + 1))], c, 'fita_solta', None, 180, None, True); grao(p[-1], .030, 'pedra3')
    monte((0, .05, 0), .17, .16, .07, 'terra_media', 8)
    for x, y, g, t in ((.19, -.15, 16, -20), (.27, -.10, 30, -24)): M = onde((x, y, .0), t, g, 0); malha([(q * math.cos(w), q * math.sin(w), z) for q, z in ((.042, .06), (.052, .13), (.044, .22), (.018, .28)) for w in np.arange(6) * math.pi / 3] + [(0, 0, .295)], [k_ for q in range(3) for i in range(6) for j in [(i + 1) % 6] for k_ in ((q * 6 + i, q * 6 + j, q * 6 + 6 + j), (q * 6 + i, q * 6 + 6 + j, q * 6 + 6 + i))] + [(18 + i, 18 + (i + 1) % 6, 24) for i in range(6)], 'amarelo', 'espiga', M); [fronde((0, 0, .02), a, .10, .040, .24, .10, 'verde_claro', 2, .95, -.3, M=M) for a in (180, 300, 60)]
    H = onde((-.20, -.19, .03), 10, -6, 0); m('palha', .012).torno([(0, 0), (.155, -.005), (.165, .015), (.09, .035), (.080, .115), (0, .125)], segs=9, M=H); aro((0, 0, .035), .088, .086, .035, 'rubro', 9, .004, H)


def trofeu_grandao(m):
    """O Grandao de ouro no instante em que pisa na casca de banana."""
    m('madeira', .03).caixa((.80, .74, .13), (0, .02, .065)).caixa((.66, .60, .12), (0, .02, .185)); placa((.40, .085, .016), 'ouro', onde((0, -.282, .185), 90), .3); m.fim(); [placa((l, .014, .006), 'casca', onde((0, -.298, .185 + z), 90), .1) for z, l in ((.014, .30), (-.014, .20))]
    M = onde((.045, .06, .665), -38, 24, 0, 1.30); ressecado(m, M, 'ouro', 'moeda_luz', 'casca2', ((-.275, -.05, .150), (.255, -.12, .165)), ((-.110, -.185, -.225), (.050, -.015, -.255))); m.fim()
    for a, c in ((20, .24), (100, .20), (178, .25), (228, .20), (318, .20)):      # casca de banana, com a ponta escura
        p, q = V((-.02, -.10, .262)), V(polar(c, a)); l = V((-q.y, q.x, 0)).normalized() * .046; malha([p + l * .45 + V((0, 0, .055)), p - l * .45 + V((0, 0, .055)), p + q * .55 + l + V((0, 0, .030)), p + q * .55 - l + V((0, 0, .030)), p + q * .55 + V((0, 0, .058)), p + V((0, 0, .075)), p + q + V((0, 0, -.004)), p + q * .55 + l * 1.05 + V((0, 0, -.014)), p + q * .55 - l * 1.05 + V((0, 0, -.014))], [(1, 3, 4), (1, 4, 5), (5, 4, 2), (5, 2, 0), (3, 6, 4), (4, 6, 2), (3, 8, 6), (2, 6, 7), (1, 8, 3), (0, 2, 7)], 'banana', 'casca_de_banana', None, 60); grao(p + q * .97 + V((0, 0, .006)), .020, 'casca', (1, 1, .7))
    for x, y, z, r in ((-.36, -.08, .78, .05), (.40, -.10, .98, .042), (-.30, .0, 1.05, .038)):      # estrelinhas do tombo
        leque([((r if i % 2 == 0 else r * .45) * math.sin(math.pi * i / 5) * 1.3, (r if i % 2 == 0 else r * .45) * math.cos(math.pi * i / 5) * 1.3, 0) for i in range(10)][::-1], (0, 0, .02), 'moeda_luz', 'estrelinha', onde((x, y, z), 48, 0, 20 * x)); palito([(x * .75, y + .02, z - .14), (x * .97, y, z - .03)], .006, .006, 'ouro', 3)


# ------------------------------------------------------------------ gerar
MAO = dict(minimo=4, torto=.015, variar=.035); RETO = dict(minimo=4)
def P_(fn, limite=900, alcance=.22, modo='chao', **aj): return fn, limite, dict(MAO, **aj) if modo != 'caminho' else dict(RETO, **aj), alcance, modo


PECAS = {
    'Vaso_girassol': P_(vaso_girassol), 'Vaso_girassol_flor': P_(vaso_girassol_flor, 600, modo='eixo'), 'Canteiro_margarida': P_(canteiro_margarida), 'Canteiro_rosa': P_(canteiro_rosa), 'Canteiro_lavanda': P_(canteiro_lavanda), 'Roseira': P_(roseira), 'Arco_flor': P_(arco_flor),
    'Cacto': P_(cacto), 'Bromelia': P_(bromelia), 'Samambaia': P_(samambaia), 'Muda_ipe': P_(muda_ipe), 'Jabuticabeira': P_(jabuticabeira), 'Coqueiro': P_(coqueiro), 'Bananeira': P_(bananeira), 'Topiaria': P_(topiaria),
    'Caminho_terra': P_(caminho_terra, 160, .08, 'caminho'), 'Caminho_pedra': P_(caminho_pedra, 160, .08, 'caminho'), 'Caminho_tijolo': P_(caminho_tijolo, 160, .06, 'caminho'), 'Caminho_madeira': P_(caminho_madeira, 160, .06, 'caminho'), 'Caminho_flor': P_(caminho_flor, 160, .08, 'caminho'),
    'Banco_tronco': P_(banco_tronco), 'Mesa_piquenique': P_(mesa_piquenique), 'Rede': P_(rede, 600), 'Rede_pano': P_(rede_pano, 500, modo='eixo'), 'Cadeira_balanco': P_(cadeira_balanco), 'Guarda_sol': P_(guarda_sol),
    'Poste_luz': P_(poste_luz), 'Varal_luz': P_(varal_luz), 'Lanterna_papel': P_(lanterna_papel, 500), 'Lanterna_papel_balao': P_(lanterna_papel_balao, 500, modo='eixo'), 'Fogueira': P_(fogueira), **{f'Fogueira_fogo_{i}': P_(fogueira_fogo(i), 420, modo='eixo') for i in range(3)}, 'Vela_abobora': P_(vela_abobora),
    'Fonte': P_(fonte, 1600), **{f'Fonte_agua_{i}': P_(fonte_agua(i), 700, modo='eixo') for i in range(2)}, 'Poco': P_(poco), 'Laguinho': P_(laguinho, 1600),
    'Galo_vento': P_(galo_vento, 600), 'Galo_vento_topo': P_(galo_vento_topo, 600, modo='eixo'), 'Casinha_passaro': P_(casinha_passaro), 'Estatua_capivara': P_(estatua_capivara), 'Estatua_farelo': P_(estatua_farelo), 'Sapo_pedra': P_(sapo_pedra), 'Caixa_correio': P_(caixa_correio),
    'Balanco': P_(balanco, 600), 'Balanco_assento': P_(balanco_assento, 400, modo='eixo'), 'Gangorra': P_(gangorra, 500), 'Gangorra_tabua': P_(gangorra_tabua, 600, modo='eixo'), 'Escorregador': P_(escorregador), 'Amarelinha': P_(amarelinha, 700, .1, torto=0.), 'Pipa': P_(pipa, 500), 'Pipa_voa': P_(pipa_voa, 400, modo='eixo'),
    'Carrinho_mao': P_(carrinho_mao), 'Barril': P_(barril), 'Pilha_lenha': P_(pilha_lenha),
    'Placa_madeira': P_(placa_madeira), 'Bandeirinhas': P_(bandeirinhas, 700), **{f'Bandeirinhas_pano_{i}': P_(bandeirinhas_pano(i), 300, modo='eixo') for i in range(2)}, 'Quadro_avisos': P_(quadro_avisos), 'Portao_flor': P_(portao_flor),
    'Cerquinha_branca': P_(cerquinha_inteira, 160, .2, 'caminho'), 'Cerquinha_branca_poste': P_(cerquinha_poste, 60, .2, 'caminho'), 'Cerquinha_branca_braco': P_(cerquinha_braco, 80, .2, 'caminho'),
    'Cerca_viva': P_(cerca_viva_inteira, 400, .2, 'caminho'), 'Cerca_viva_poste': P_(cerca_viva_poste, 135, .2, 'caminho'), 'Cerca_viva_braco': P_(cerca_viva_braco, 130, .2, 'caminho'),
    'Coroa_festa': P_(coroa_festa), 'Barraca_praia': P_(barraca_praia), 'Tonel_uva': P_(tonel_uva, 1600), 'Mastro_sao_joao': P_(mastro_sao_joao), 'Trofeu_grandao': P_(trofeu_grandao),
}


# ------------------------------------------------------------------ pontos para o jogo (enfeites.json), dos enfeites e dos moveis
# cor = a de fabrica de quem troca de cor. luz = onde por a lampada. mexe = a malha que se move, com a origem em `ponto` (espaco da Godot, na peca sem giro):
# balanca = vai e volta entre `graus`; gira = roda sem parar no eixo; treme = da um pulinho por pose (com `poses`, troca de malha). Tudo por pose, no compasso do jogo.
PONTOS = {
    'Vaso_girassol': dict(mexe={'peca': 'Vaso_girassol_flor', 'ponto': [0, 0.88, 0], 'eixo': 'z', 'jeito': 'balanca', 'graus': [-5, 5]}),
    'Canteiro_margarida': dict(cor='#FFFFFF'),
    'Canteiro_rosa': dict(cor='#D9466F'),
    'Canteiro_lavanda': dict(cor='#A98AE0'),
    'Roseira': dict(cor='#F08FB0'),
    'Muda_ipe': dict(cor='#FFCB45'),
    'Arco_flor': dict(cor='#F08FB0'),
    'Caminho_tijolo': dict(cor='#C96A4C'),
    'Caminho_flor': dict(cor='#F08FB0'),
    'Rede': dict(cor='#4A8CC9', mexe={'peca': 'Rede_pano', 'ponto': [0, 0.8, -0.02], 'eixo': 'x', 'jeito': 'balanca', 'graus': [-10, 10]}),
    'Mesa_piquenique': dict(cor='#C9403C'),
    'Cadeira_balanco': dict(cor='#2FA5A0', mexe={'peca': 'Cadeira_balanco', 'ponto': [0, 0, 0], 'eixo': 'x', 'jeito': 'balanca', 'graus': [-6, 6]}),
    'Guarda_sol': dict(cor='#4A8CC9'),
    'Poste_luz': dict(cor='#3E4A5C', luz=[0, 1.64, 0]),
    'Varal_luz': dict(cor='#F08FB0', luz=[0, 1.03, 0.05]),
    'Lanterna_papel': dict(cor='#C9403C', luz=[0.1, 0.97, 0.04], mexe={'peca': 'Lanterna_papel_balao', 'ponto': [0.1, 1.3, 0.04], 'eixo': 'z', 'jeito': 'balanca', 'graus': [-6, 6]}),
    'Fogueira': dict(luz=[0, 0.35, 0.03], mexe={'peca': 'Fogueira_fogo_0', 'ponto': [0, 0.04, 0], 'eixo': 'y', 'jeito': 'treme', 'poses': ['Fogueira_fogo_0', 'Fogueira_fogo_1', 'Fogueira_fogo_2']}),
    'Fonte': dict(cor='#4A8CC9', mexe={'peca': 'Fonte_agua_0', 'ponto': [0, 1.06, 0.1], 'eixo': 'y', 'jeito': 'treme', 'poses': ['Fonte_agua_0', 'Fonte_agua_1']}),
    'Poco': dict(cor='#C9403C'),
    'Galo_vento': dict(cor='#F4EBDD', mexe={'peca': 'Galo_vento_topo', 'ponto': [0, 1.19, 0], 'eixo': 'y', 'jeito': 'gira'}),
    'Casinha_passaro': dict(cor='#4A8CC9'),
    'Caixa_correio': dict(cor='#4A8CC9'),
    'Balanco': dict(cor='#9B6BC2', mexe={'peca': 'Balanco_assento', 'ponto': [0, 1.225, 0], 'eixo': 'x', 'jeito': 'balanca', 'graus': [-14, 14]}),
    'Gangorra': dict(cor='#5BAA62', mexe={'peca': 'Gangorra_tabua', 'ponto': [0, 0.335, 0], 'eixo': 'z', 'jeito': 'balanca', 'graus': [-18, 0]}),
    'Escorregador': dict(cor='#4A8CC9'),
    'Amarelinha': dict(cor='#2FA5A0'),
    'Pipa': dict(cor='#9B6BC2', mexe={'peca': 'Pipa_voa', 'ponto': [-0.25, 0.75, -0.05], 'eixo': 'z', 'jeito': 'balanca', 'graus': [-7, 7]}),
    'Carrinho_mao': dict(cor='#2FA5A0'),
    'Barril': dict(cor='#C08552'),
    'Placa_madeira': dict(cor='#4A8CC9'),
    'Bandeirinhas': dict(cor='#4A8CC9', mexe={'peca': 'Bandeirinhas_pano_0', 'ponto': [0, 1.22, -0.01], 'eixo': 'x', 'jeito': 'treme', 'poses': ['Bandeirinhas_pano_0', 'Bandeirinhas_pano_1']}),
    'Quadro_avisos': dict(cor='#2FA5A0'),
    'Portao_flor': dict(cor='#F4EBDD'),
    'Cerquinha_branca': dict(cor='#FFFFFF'),
    'Cama': dict(cor='#4A8CC9'),
    'Guarda_roupa': dict(cor='#2FA5A0'),
    'Mesa_jantar': dict(cor='#C9403C'),
    'Cadeira': dict(cor='#F2B632'),
    'Sofa': dict(cor='#5BAA62'),
    'Tapete_redondo': dict(cor='#F08FB0'),
    'Tapete_listrado': dict(cor='#4A8CC9'),
    'Estante': dict(cor='#2FA5A0'),
    'Radio': dict(cor='#C9403C', mexe={'peca': 'Radio_nota', 'ponto': [0.1, 0.8, -0.05], 'eixo': 'z', 'jeito': 'treme'}),
    'Quadro_vaca': dict(cor='#F2B632'),
    'Quadro_fazenda': dict(cor='#8F5E42'),
    'Relogio_cuco': dict(cor='#8F5E42', mexe={'peca': 'Relogio_cuco_pendulo', 'ponto': [0, 0.95, -0.3], 'eixo': 'z', 'jeito': 'balanca', 'graus': [-12, 12]}),
    'Geladeira': dict(cor='#7CC4C0'),
    'Aquario': dict(cor='#3E4A5C', mexe={'peca': 'Aquario_peixe', 'ponto': [-0.06, 0.66, -0.02], 'eixo': 'y', 'jeito': 'balanca', 'graus': [-28, 28]}),
    'Bau': dict(cor='#8F5E42'),
    'Luminaria': dict(cor='#F2B632', luz=[0.03, 0.83, -0.05]),
    'Planta_sala': dict(cor='#4A8CC9'),
    'Vela_abobora': dict(luz=[-0.05, 0.4, 0.2]),
    'Fogao_lenha': dict(luz=[-0.02, 0.28, 0.3]),
}


def assar(fn, semente_, modo, so_modelo=False):
    limpar(); rn = random.Random(semente_)
    def faz(): m = Mao(); fn(m); m.fim()
    ps = [uv_cubo(p, rn) for p in modelar(faz)[0]]; ps = cortar_escondidos(ps, [p for p in ps if not p.nome.startswith('inteiro')], n=110, ceu=modo != 'eixo'); return aparar_chao(ps) if modo != 'eixo' else ps


def encaixar(ps, meia, parado):
    """Cabe no quadrado: primeiro empurra para o meio (so quem nao tem ponto marcado), depois aperta o que sobrar, ate 8%."""
    v = np.concatenate([p.v for p in ps]); a, b = v.min(0)[:2], v.max(0)[:2]; d = np.where((b > meia) | (a < -meia), np.clip(-(a + b) / 2, np.minimum(0, meia - b), np.maximum(0, -meia - a)), 0) if parado else np.zeros(2); e = np.minimum(1, meia / np.maximum(np.abs(a + d), np.abs(b + d)))
    if e.min() < .92: raise SystemExit(f'nao cabe no quadrado: aperto de {e.min():.3f}')
    for p in ps: p.v = (p.v + [*d, 0]) * [*e, 1]
    return ps


def pecas(tabela, arquivo, quais=None, saida=SAIDA):
    """Uma malha por linha da tabela, com a maior densidade que cabe no limite."""
    comecar(); B.E.cores.update(CORES, vidro_claro='#CDEBF2'); g = glb.Glb(); tab, ruins = {}, []; t0 = time.time(); bate = lambda n: not quais or any(n == q or (q.endswith('*') and n.startswith(q[:-1])) for q in quais)
    for n, (fn, lim, aj, alc, modo) in tabela.items():
        if not bate(n): continue
        try: ps, d = caber(lambda: assar(fn, sum(map(ord, n)), modo), lim, **aj)
        except SystemExit as e: ruins.append(f'{n}: {e}'); print(ruins[-1], flush=True); ps, d = caber(lambda: assar(fn, sum(map(ord, n)), modo), 10 ** 9, (6,), **aj)
        if modo == 'chao': ps = encaixar(ps, .945 if lim >= 1600 else .476, not set(PONTOS.get(n, {})) & {'mexe', 'luz'})
        m = fechar(ps, alc, chao=modo != 'eixo'); g.no(n, mesh=g.malha(n, m)); tab[n] = contar(ps); print(f'{n}: {tab[n]}/{lim} (densidade {d}, {time.time() - t0:.0f}s)', flush=True)
    if ruins and os.path.abspath(saida) == SAIDA: sys.exit('nada foi gravado: ' + '; '.join(ruins))
    os.makedirs(saida, exist_ok=True); arq = os.path.join(saida, arquivo + '.glb'); g.salvar(arq + '.tmp'); os.replace(arq + '.tmp', arq); return tab


def principal(tabela, arquivo):
    a = sys.argv[1:]; saida = SAIDA
    if '--saida' in a: i = a.index('--saida'); saida = a[i + 1]; del a[i:i + 2]
    if a and os.path.abspath(saida) == SAIDA: sys.exit('com nomes, diga outra --saida: o arquivo do jogo tem que ter todas as pecas')
    return pecas(tabela, arquivo, a or None, saida), saida


def salvar_pontos(saida):
    """Uma linha por peca, para o git mostrar o que mudou."""
    with open(os.path.join(saida, 'enfeites.json'), 'w') as f: f.write('{\n' + ',\n'.join(f'{json.dumps(k)}:{json.dumps(v, separators=(",", ":"))}' for k, v in PONTOS.items()) + '\n}\n')


if __name__ == '__main__': salvar_pontos(principal(PECAS, 'enfeites')[1])
