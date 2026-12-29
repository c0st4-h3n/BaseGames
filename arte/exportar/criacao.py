"""Criacao (criacao.glb e criacao.json): cercados, bichos em troca de malha e as tres maquinas novas.

Frente de tudo = -Y do Blender = +Z da Godot. Origem no meio do lote, no chao. Bicho: origem embaixo do meio do corpo, olhando para a frente.
Uso: python criacao.py [--saida PASTA] [Nome Nome*]      (com nomes, gera so essas pecas: use outra pasta)
RASCUNHO=1 pula o corte do que nao se ve e quase toda a sombra dos cantos: serve para olhar pose, nunca para entregar.
"""
import json, os, sys, time
import numpy as np
from massa import *
import massa, glb
from fazenda import por_malha, soltar, G_
from maquinas import CORES as CORES_MAQUINAS, polar, lista, secar, quebrar, trinca, remendo, fosco, centrar
from inimigos import mrot, mtr, mesc, em, achatar, pedrinha
from vaca import manchar

CORES = dict(CORES_MAQUINAS, pena='#FFF7EA', pena2='#EFC98F', rabo_pena='#D98B45', crista='#E2463F', bico='#F2A32C', perna_ave='#E8912B',
             la='#FFF6E6', la2='#F0E0C6', cara='#A8745C', cara2='#7F5443', orelha_dentro='#F2A7A2', bochecha_bicho='#F08F86',
             palha_sol='#F1CF73', palha_som='#DDB252', piso='#E3BC8C', piso2='#D9AE79', ovo='#FFF1DC', cobre='#D0713F', cobre2='#A9532F', geleia='#CF2F52', geleia2='#EE6A83', tomate='#E8503A', folha_tomate='#4E9A45',
             queijo='#FFD25A', queijo2='#F4B93E', queijo_branco='#FFF8E6', soro='#F7EBAE', leite='#FFFDF6', fio='#FFF3DA', pano1='#4A8CC9', pano2='#FFD23F', pano3='#EE7FA8', pano4='#FFF4E2', lata='#C3D0DA', noz='#5E3B2B')
RASCUNHO = os.environ.get('RASCUNHO') == '1'
FELIZ, ACORDADO = 'riso', 'olhos'       # nome da peca do olho: uma some quando a outra aparece


# ------------------------------------------------------------------ ferramentas desta casa
def ripa(base, alto, larg, esp, giro=0, tomba=0, cor_='creme', nome='ripas', i=0):
    """Ripa em pe com a ponta redonda. `tomba` inclina para o lado; `giro` vira em volta do pe. A normal lisa faz a almofada."""
    w, e = larg / 2, esp / 2; c = [(-w, 0), (w, 0), (w * 1.08, alto - w * .85), (w * .48, alto), (-w * .48, alto), (-w * 1.08, alto - w * .85)]; n = len(c)
    M = Matrix.Translation(base) @ Matrix.Rotation(R(giro), 4, 'Z') @ Matrix.Rotation(R(tomba), 4, 'Y'); v = [tuple(M @ V((x, y, z))) for y in (-e, e) for x, z in c]
    t = [x for k in range(1, n - 1) for x in ((0, k, k + 1), (n, n + k + 1, n + k))] + [x for k in range(1, n) for j in [(k + 1) % n] for x in ((k, n + k, n + j), (k, n + j, j))]; return por_malha(v, t, cor_, nome, i, 100)


def _fio(pts, r, n, fecha=False):
    """Aneis de n lados em volta de uma linha. Devolve vertices, triangulos e quantos aneis."""
    P_ = [V(p) for p in pts]; k = len(P_); r = r if isinstance(r, (list, tuple)) else [r] * k; v = []; lado = None
    for q, p in enumerate(P_):
        a, b = P_[(q - 1) % k if fecha else max(0, q - 1)], P_[(q + 1) % k if fecha else min(k - 1, q + 1)]; d = (b - a).normalized(); lado = (V((0, 0, 1)) if abs(d.z) < .9 else V((0, -1, 0))) if lado is None else lado; lado = (lado - d * lado.dot(d)).normalized(); o = d.cross(lado); v += [tuple(p + (lado * math.cos(2 * math.pi * i / n) + o * math.sin(2 * math.pi * i / n)) * r[q]) for i in range(n)]
    return v, [x for q in range(k if fecha else k - 1) for i in range(n) for a, b, j in [(q * n, (q + 1) % k * n, (i + 1) % n)] for x in ((a + i, a + j, b + j), (a + i, b + j, b + i))], k


def corda(pts, r, cor_, nome, i=0, n=3, fecha=False):
    """Fio de poucos lados, aberto nas pontas: a normal lisa ja o faz redondo."""
    v, t, _ = _fio(pts, r, n, fecha); return por_malha(v, t, cor_, nome, i)


def pau(a, b, r, cor_, nome, i=0, n=6):
    """Estaca fincada no chao: sem tampa embaixo, cabeca redonda."""
    a, b = V(a), V(b); d = (b - a).normalized(); v, t, k = _fio([a, b - d * r * .55, b], [r, r * .97, r * .58], n); m = len(v); v.append(tuple(b + d * r * .16)); return por_malha(v, t + [(m - n + q, m - n + (q + 1) % n, m) for q in range(n)], cor_, nome, i, 80)


def pranchas(perfil, y0, y1, esp, cores, nome='pranchas', M=Matrix(), fora=(), tortas=.014):
    """Telhado de tabuas: `perfil` = pontos (x, z) da esquerda para a direita, uma tabua entre cada dois. Cada tabua e gorda no meio."""
    ps = []; c = V((np.mean([p[0] for p in perfil]), min(p[1] for p in perfil)))
    for i, (a, b) in enumerate(zip(perfil, perfil[1:])):
        if i in fora: continue
        a, b = V(a), V(b); d = (b - a).normalized(); n = V((-d.y, d.x)); n = n if n.dot((a + b) / 2 - c) > 0 else -n; g = tortas * (1 if i % 2 else -.6); a, b = a + d * .010, b - d * .010
        q = [a - n * esp, a + n * (g - .008), (a + b) / 2 + n * (g + .022), b + n * (g - .008), b - n * esp]; yy = (y0 - .02 * (i % 2), y1 + .015 * (i % 3)); v = [tuple(M @ V((p.x, y, p.y))) for y in yy for p in q]; m = len(q)
        t = [(0, k, k + 1) for k in range(1, m - 1)] + [(m, m + k + 1, m + k) for k in range(1, m - 1)] + [x for k in range(m) for j in [(k + 1) % m] for x in ((k, m + k, m + j), (k, m + j, j))]
        p = Prim(v, t, cores[i % len(cores)], nome, i, 62); ps.append(p)
    soltar(ps, nome)


def arco(cx, meia, z0, flecha, n, chato=1.): return [(cx - meia * math.copysign(abs(math.cos(math.pi * i / n)) ** chato, math.cos(math.pi * i / n)), z0 + flecha * math.sin(math.pi * i / n) ** chato) for i in range(n + 1)]


def tubos(g, pts, r, segs=5, r2=None):
    """Rolinho por varios pontos."""
    r2 = r if r2 is None else r2; k = len(pts) - 1
    if r2 == r:
        for a, b in zip(pts, pts[1:]): g.membro(a, b, r, segs=segs)
    else:
        for i, (a, b) in enumerate(zip(pts, pts[1:])): g.membro(a, b, r + (r2 - r) * i / k, r + (r2 - r) * (i + 1) / k, segs=segs)


def piso(h, cor_='piso', seme=1, n=24):
    """Chao batido do cercado: um bolachao de massa com a beirada torta."""
    v = []
    for f, z in ((1., -.004), (.965, .030)):
        for i in range(n):
            a = 2 * math.pi * i / n; c, s = math.cos(a), math.sin(a); k = 1 / (abs(c) ** 7 + abs(s) ** 7) ** (1 / 7) * h * f * (1 - .035 * (1 + noise.noise(V((c * 2 + seme, s * 2, 3)))))
            v.append((c * k, s * k, z))
    v.append((0, 0, .034)); t = [x for i in range(n) for j in [(i + 1) % n] for x in ((i, j, n + j), (i, n + j, n + i), (n + i, n + j, 2 * n))]; soltar([por_malha(v, t, cor_, 'piso')], 'piso')


def monte(pos, rx, ry, alto, cor_, nome, n=12, seme=0):
    """Monte baixo e fofo, de beirada torta: palha, racao."""
    g = random.Random(seme); an = [2 * math.pi * i / n for i in range(n)]; v = []
    for f, z in ((1, -.01), (.93, .42), (.55, .92)):
        for a in an: k = f * g.uniform(.93, 1.07); v.append((pos[0] + rx * k * math.cos(a), pos[1] + ry * k * math.sin(a), pos[2] + alto * z * g.uniform(.85, 1.1)))
    v.append((pos[0], pos[1], pos[2] + alto)); t = [x for q in range(2) for i in range(n) for j in [(i + 1) % n] for x in ((q * n + i, q * n + j, (q + 1) * n + j), (q * n + i, (q + 1) * n + j, (q + 1) * n + i))] + [(2 * n + i, 2 * n + (i + 1) % n, 3 * n) for i in range(n)]; soltar([por_malha(v, t, cor_, nome)], nome)


def cocho(pos, comp, larg, alto, giro=0, grao='fuba', mato='verde_claro'):
    """Tronco escavado com comida dentro, ao longo de Y."""
    M = Matrix.Translation(pos) @ Matrix.Rotation(R(giro), 4, 'Z'); w, c = larg / 2, comp / 2; fora = [(-w, alto), (-w * .98, alto * .5), (-w * .55, alto * .06), (w * .55, alto * .06), (w * .98, alto * .5), (w, alto)]; dentro = [(w * .74, alto * 1.0), (w * .58, alto * .56), (-w * .58, alto * .56), (-w * .74, alto * 1.0)]
    q = fora + dentro; m = len(q); ys = (-c, -c * .9, c * .9, c); e = (.93, 1, 1, .93); v = [tuple(M @ V((x * e[i], y, z if k < len(fora) else (z if 0 < i < 3 else alto * .98)))) for i, y in enumerate(ys) for k, (x, z) in enumerate(q)]; t = []
    for i in range(3):
        for k in range(m): j = (k + 1) % m; a, b = i * m, (i + 1) * m; t += [(a + k, a + j, b + j), (a + k, b + j, b + k)]
    for i, s in ((0, 1), (3, -1)): t += [tuple((i * m + x) for x in ((0, k + 1, k) if s < 0 else (0, k, k + 1))) for k in range(1, 5)]
    p = Prim(v, t, 'tabua2', 'cocho', 0, 50); soltar([p], 'cocho'); monte(M @ V((0, 0, alto * .60)), w * .76, c * .90, alto * .62, grao, 'racao', 10, 7)
    f = G_(mato, 'folhas_racao'); f.bola(w * .40, M @ V((w * .08, -c * .20, alto * 1.12)), (1.5, .8, .42), (0, 16, 30), irr=0); f.fim()


def novelo(r, pos, cor_='la', cor2='la2', voltas=3, agulhas=False, giro=0):
    """Bola de fio: a bola e as voltas de rolinho por cima, em tres sentidos."""
    b = G_(cor_, 'novelo'); b.bola(r, pos, irr=.01); liso(b, 11 if r > .2 else 0); ps = []; p = V(pos); q = 12 if r > .2 else 9; w = .085 if r > .2 else .13
    for k in range(voltas):
        M = Matrix.Rotation(R(giro + 65 * k), 4, 'Z') @ Matrix.Rotation(R((22, 78, 48)[k % 3]), 4, 'X')
        for d in ((-.30, .30) if r > .2 and k < 1 else (0,)):      # cada volta e uma lombada: as duas beiradas entram na bola
            v = [tuple(p + M @ (V((c * math.cos(a), c * math.sin(a), h)) * r * f)) for a in np.arange(q) * 2 * math.pi / q for u, f in ((-w, .985), (0, 1.075), (w, .985)) for h in [d + u] for c in [math.sqrt(1 - h * h)]]
            ps.append(por_malha(v, [x for i in range(q) for a, b_ in [(i * 3, (i + 1) % q * 3)] for m in (0, 1) for x in ((a + m, b_ + m, b_ + m + 1), (a + m, b_ + m + 1, a + m + 1))], cor2, 'fio', len(ps)))
    soltar(ps, 'fio')
    if agulhas:
        a = G_('madeira', 'agulhas'); h = G_('pano2', 'cabecas')
        for s in (-1, 1): d = V((s * .62, -.25, .78)).normalized(); a.membro(p - d * r * .2, p + d * r * 1.75, r * .085, segs=5); h.bola(r * .17, p + d * r * 1.8, irr=0)
        a.fim(); h.fim()


def olhinhos(pos, r, esc=(.7, .7, 1.2), arco_=None, brilho=True, M=Matrix()):
    """Olho aberto (com a luzinha) e olho rindo, um de cada lado. `pos` = o do lado +X."""
    x, y, z = pos; o = G_('olho', ACORDADO); [o.bola(r, (s * x, y, z), esc, M=M, irr=0) for s in (-1, 1)]; o.fim(bevel=0)
    if brilho: soltar([botao((s * x + r * .16 + s * r * .16, y - r * .72, z + r * .46), (s * .12, -1, .30), r * .36, r * .36, r * .30, 'branco', 'brilho', s, 6, M, 1.) for s in (-1, 1)], 'brilho')
    f = G_('olho', FELIZ); a = arco_ or r * 1.25
    for s in (-1, 1): tubos(f, [M @ V((s * x + a * u, y - r * .35 + abs(u) * r * .35, z + a * w)) for u, w in ((-1, -.35), (-.5, .35), (.5, .35), (1, -.35))], r * .33, 4)
    f.fim(bevel=0)


def botao(pos, normal, rx, ry, alto, cor_, nome, i=0, n=7, M=Matrix(), funda=.3):
    """Gominho colado numa superficie: so a frente existe. `funda` e quanto da altura entra na pele, para nao abrir fresta."""
    T_ = M @ Matrix.Translation(pos) @ V(normal).normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4(); an = [2 * math.pi * (k + .5) / n for k in range(n)]
    return por_malha([tuple(T_ @ V((rx * math.cos(a), ry * math.sin(a), -alto * funda))) for a in an] + [tuple(T_ @ V((0, 0, alto)))], [(k, (k + 1) % n, n) for k in range(n)], cor_, nome, i)


# ------------------------------------------------------------------ cercados
def abrigo_ponto(c, x, y, z): return V((c[0] + x, c[1] + y, z))


def galinheiro(rachado=False):
    """Casinha azul em cima de pes, rampa, ninho e um ovo gigante no telhado: de longe ja se sabe o que sai dali."""
    piso(.955, seme=1); C0 = (-.36, .44); L, F = .39, .30      # meia largura e meia profundidade da casinha
    p = G_('madeira', 'pes_casa'); [p.membro((C0[0] + x * L * .82, C0[1] + y * F * .8, .0), (C0[0] + x * L * .82, C0[1] + y * F * .8, .34), .055, segs=6) for x in (-1, 1) for y in (-1, 1)]; p.fim()
    # corpo em arco: o mesmo perfil do telhado, por isso encaixa
    q = [(C0[0] - L, .30)] + arco(C0[0], L, .74, .26, 6) + [(C0[0] + L, .30)]; v = [(x, y, z) for y in (C0[1] - F, C0[1] + F) for x, z in q]; m = len(q); t = [(0, k, k + 1) for k in range(1, m - 1)] + [(m, m + k + 1, m + k) for k in range(1, m - 1)] + [x for k in range(m) for j in [(k + 1) % m] for x in ((k, m + k, m + j), (k, m + j, j))]; soltar([Prim(v, t, 'azul', 'casinha', 0, 50)], 'casinha')
    fr = C0[1] - F - .012; n = 7; ab = [(C0[0] + .17 * math.cos(math.pi * i / n), .50 + .20 * math.sin(math.pi * i / n)) for i in range(n + 1)] + [(C0[0] - .17, .335), (C0[0] + .17, .335)]; soltar([por_malha([(x, fr, z) for x, z in ab] + [(C0[0], fr, .5)], [(i, (i + 1) % len(ab), len(ab)) for i in range(len(ab))], 'carvao', 'porta')], 'porta')
    b = G_('creme', 'batente'); tubos(b, [(ab[-1][0] + .005, fr, .33)] + [(C0[0] + .185 * math.cos(math.pi * i / 5), fr, .50 + .21 * math.sin(math.pi * i / 5)) for i in range(6)] + [(ab[-2][0] - .005, fr, .33)], .034, 5); b.fim()
    M = Matrix() if not rachado else Matrix.Translation((.05, -.02, -.055)) @ Matrix.Rotation(R(7), 4, 'Y')
    pranchas(arco(C0[0], L + .10, .70, .385, 7), C0[1] - F - .10, C0[1] + F + .06, .05, ('tabua', 'madeira2'), M=M, fora=(4, 5) if rachado else ())
    # rampa com travessas
    a, z = V((C0[0], fr + .03, .335)), V((C0[0], fr - .43, .035)); d = (z - a); r = G_('tabua2', 'rampa'); r.caixa((.24, d.length, .045), (a + z) / 2, (math.degrees(math.atan2(-d.z, -d.y)), 0, 0)); r.fim(bevel=.012); tr = G_('madeira', 'travessas'); [tr.membro(a + d * k + V((-.11, 0, .035)), a + d * k + V((.11, 0, .035)), .017, segs=4) for k in (.22, .47, .72)]; tr.fim()
    # ovo no ninho, no alto
    if not rachado: O = (C0[0], C0[1] - .06, 1.13); nx = 0
    else: O = (.10, -.47, .10); nx = 34      # rolou para o quintal, inteiro
    g = G_('palha_sol', 'ninho'); g.bola(.235, (O[0], O[1], O[2] + .01), (1, .95, .42), irr=.10); g.fim(); e = G_('ovo', 'ovo'); e.bola(.180, (O[0], O[1], O[2] + .20), (.88, .88, 1.14), (0, nx, 0), irr=0); liso(e)
    # caixa de ninho com dois ovos
    N = (.42, .60); k = G_('tabua2', 'caixinha'); k.torno([(0, .02), (.20, .02), (.245, .22), (.20, .225), (.17, .13), (0, .13)], pos=(*N, 0), segs=9); k.fim(bevel=.012); s = G_('palha_sol', 'palha'); s.bola(.19, (*N, .20), (1, 1, .42), irr=.12); s.fim()
    o = G_('ovo', 'ovos'); [o.bola(.066, (N[0] + x, N[1] + y, .285), (1.1, .9, .9), (0, 0, g_), irr=0) for x, y, g_ in ((-.055, -.03, 20), (.065, .015, -40))]; o.fim()
    cocho((.70, -.26, .03), .60, .25, .17, 0, 'fuba')
    # cerquinha: ripas claras de alturas diferentes e uma travessa
    ps = []; rn = random.Random(4)
    def fila(a, b, n, alto, giro):
        for i in range(n):
            u = i / (n - 1); x, y = a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u; cai = rachado and rn.random() < .30
            ps.append(ripa((x, y, -.01), alto * rn.uniform(.93, 1.08) * (.62 if cai else 1), .125, .055, giro + rn.uniform(-3, 3), rn.uniform(-3, 3) + (16 if cai else 0), 'creme' if (i + len(ps)) % 3 else 'pano4', 'ripas', len(ps)))
    fila((-.87, -.895), (.87, -.895), 7, .30, 0); fila((-.895, -.60), (-.895, .80), 5, .36, 90); fila((.895, -.60), (.895, .80), 5, .36, 90); fila((.10, .895), (.80, .895), 3, .40, 0); soltar(ps, 'ripas')
    w = G_('madeira2', 'travessa'); w.membro((-.90, -.862, .165), (.90, -.862, .155 if not rachado else .06), .026, segs=4)
    for s_ in (-1, 1): w.membro((s_ * .862, -.88, .20), (s_ * .862, .88, .20), .026, segs=4)
    w.fim(bevel=0)
    if rachado: secar_cercado()


def secar_cercado(k=.34):
    """Cercado que levou pancada: perde a cor, menos o bicho, o ovo e a comida."""
    for ob in B.COL.objects:
        if ob.name.split('.')[0] in ('casinha', 'pranchas', 'ripas', 'travessa', 'batente', 'rampa', 'pes_casa', 'postes', 'toras', 'parede', 'cupula', 'caixinha'): secar(ob, k)


def poste(ps, x, y, alto, r=.075, cor_='madeira2'): ps.append(pau((x, y, -.01), (x + .006, y - .004, alto + r * .6), r, cor_, 'postes', len(ps), 5))


def liso(g, minimo=15, **k):
    """`fim` de quem faz a silhueta: nunca fica com poucos lados, mesmo quando o resto da peca emagrece."""
    d = Q.dens; Q.dens = max(d, minimo); ob = g.fim(**k); Q.dens = d; return ob


def curral(rachado=False):
    """Cocheira de telhado azul, cerca de tora e uma garrafa de leite malhada no telhado."""
    piso(1.44, seme=5); X, Y = -.38, .84; ps = []; [poste(ps, X + s * .86, y, 1.02, .078, 'madeira') for s in (-1, 1) for y in (.44, 1.27)]
    # fundo de tabuas e cama de palha
    pranchas([(0, z) for z in (.05, .33, .61, .89, 1.17)], -.85, .85, .035, ('tabua2', 'tabua'), 'parede', Matrix.Translation((X, 1.29, 0)) @ Matrix.Rotation(R(90), 4, 'Z'))
    monte((X, .90, .02), .72, .36, .15, 'palha_sol', 'cama', 14, 3)
    M = Matrix() if not rachado else Matrix.Translation((.02, -.03, -.10)) @ Matrix.Rotation(R(-5), 4, 'Y')
    pranchas(arco(X, 1.02, 1.0, .46, 8, .9), .28, 1.40, .07, ('azul', 'azul2'), M=M, fora=(5, 6) if rachado else ())
    # garrafa de leite com mancha de vaca
    G0 = V((X - .02, .80, 1.47)) if not rachado else V((.35, -.86, .03)); T_ = Matrix.Translation(G0) @ Matrix.Rotation(R(-7 if not rachado else 9), 4, 'Y'); g = G_('leite', 'garrafa'); g.torno([(0, -.02), (.175, -.02), (.205, .05), (.205, .29), (.105, .43), (.095, .50), (0, .50)], segs=11, M=T_); liso(g, bevel=.02); k = G_('azul', 'tampa'); k.cone(.128, .118, .085, (0, 0, .49), segs=9, M=T_); k.fim(bevel=.02)
    for ob in list(B.COL.objects):
        if ob.name.startswith('garrafa'): lista(ob)[0].alfa[:] = POLIDA
    m = G_('vaca2', 'malhas'); [m.bola(r, T_ @ V((.196 * math.sin(R(a)), -.196 * math.cos(R(a)), z)), (1, .30, e), (0, 0, a), irr=.0) for a, z, r, e in ((-22, .22, .092, 1.05), (34, .11, .066, .9), (48, .27, .050, 1.1), (-62, .08, .055, 1))]; m.fim(bevel=0)
    # rolo de feno
    h = G_('palha_som', 'feno'); h.torno([(0, -.24), (.23, -.24), (.27, -.18), (.27, .18), (.23, .24), (0, .24)], segs=12, M=Matrix.Translation((.98, 1.02, .27)) @ Matrix.Rotation(R(90), 4, 'X') @ Matrix.Rotation(R(12), 4, 'Y')); h.fim(bevel=.03); e_ = [V((.98 + r * math.cos(a), .765, .27 + r * math.sin(a))) for r, a in ((.03 + .19 * i / 11, i * 1.05) for i in range(12))]; soltar([corda(e_, .024, 'palha_sol', 'espiral', 0, 3)], 'espiral')
    cocho((1.10, .02, .03), .98, .36, .28, 0, 'fuba2', 'verde_claro')
    # balde e banquinho de tirar leite, no canto da frente
    if not rachado:
        b = G_('lata', 'balde'); b.torno([(0, .02), (.115, .02), (.150, .24), (.125, .245), (.115, .19), (0, .19)], pos=(-1.10, .02, .02), segs=9); b.fim(bevel=.01); l = G_('leite', 'leite_balde'); l.cone(.118, .118, .012, (-1.10, .02, .205), segs=8); l.fim(bevel=0); soltar([corda([V((-1.10 + .142 * math.cos(t_), .02 - .05 * math.sin(t_), .26 + .15 * math.sin(t_))) for t_ in np.linspace(0, math.pi, 6)], .017, 'madeira', 'alca')], 'alca')
    # cerca de tora
    to = []; H = 1.36; pts = [(-H, -H), (0, -H), (H, -H), (H, -.45), (H, .50), (H, H), (-H, H), (-H, .42), (-H, -.46)]
    for x, y in pts: poste(ps, x, y, .50 if y < -1 else .64, .082)
    soltar(ps, 'postes')
    for a, b in ((0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (7, 8), (8, 0), (6, 7)):
        (x0, y0), (x1, y1) = pts[a], pts[b]; h0, h1 = .50 if y0 < -1 else .64, .50 if y1 < -1 else .64; caiu = rachado and a in (1, 8)
        for f in (.42, .80): to.append(corda([(x0, y0, h0 * f), (x1, y1, h1 * f if not caiu else .06)], [.048, .052], 'madeira', 'toras', len(to), 4))
    soltar(to, 'toras')
    if rachado: secar_cercado()


def pompom(g, x, y, z, r=.088): g.bola(r, (x, y, z), irr=.04)


def ovelheiro(rachado=False):
    """Toca redonda de palha com um novelo gigante em cima; a cerca e de fio de la, com pompons."""
    piso(1.44, 'piso2', seme=9); X, Y = -.50, .62; T_ = Matrix.Translation((X, Y, 0)); c = G_('palha_sol', 'cupula')
    k = (lambda q: q) if not rachado else (lambda q: q)
    c.torno([(0, 0), (.80, 0), (.83, .30), (.80, .42), (0, .42)], segs=14, M=T_); c.torno([(0, .36), (.86, .36), (.74, .66), (.66, .74), (0, .74)], segs=14, M=T_); ob = c.fim(bevel=.04)
    d = G_('palha_som', 'cupula'); d.torno([(0, .68), (.72, .68), (.52, .92), (.34, 1.02), (0, 1.02)], segs=14 if not rachado else 8, M=T_); od = d.fim(bevel=.04 if not rachado else 0)
    if rachado: quebrar(od, [(X + .36 * math.cos(R(a)), Y + .36 * math.sin(R(a)), .85) for a in (300, 60, 180)], .02, 4, {0: mtr(.30, -.62, .14) @ mrot(58, 10, 30) @ mesc(.8)})
    fr = Y - .845; n = 8; ab = [(X + .30 * math.cos(math.pi * i / n), .36 + .30 * math.sin(math.pi * i / n)) for i in range(n + 1)] + [(X - .30, .02), (X + .30, .02)]; yy = lambda x, z: Y - math.sqrt(max(.01, (.875 - .12 * max(0, z - .36) / .3) ** 2 - (x - X) ** 2)) - .012
    soltar([por_malha([(x, yy(x, z), z) for x, z in ab] + [(X, yy(X, .36), .36)], [(i, (i + 1) % len(ab), len(ab)) for i in range(len(ab))], 'carvao', 'porta')], 'porta')
    soltar([corda([(X + .32, yy(X + .32, .02), .02)] + [(X + .325 * math.cos(math.pi * i / 6), yy(X + .325 * math.cos(math.pi * i / 6), .36 + .325 * math.sin(math.pi * i / 6)) - .01, .36 + .325 * math.sin(math.pi * i / 6)) for i in range(7)] + [(X - .32, yy(X - .32, .02), .02)], .056, 'azul', 'batente', 0, 5)], 'batente')
    novelo(.275, (X, Y - .02, 1.20) if not rachado else (.42, -.70, .27), 'la', 'la2', 3, True, 20)
    # tufo de la tosquiada, esquecido no canto
    if not rachado: w = G_('la', 'la_solta'); [w.bola(r, (.52 + x, 1.02 + y, z), (1, 1, .86), irr=.06) for x, y, z, r in ((0, 0, .15, .19), (.17, -.12, .09, .12))]; w.fim()
    cocho((1.10, .02, .03), .86, .34, .24, 0, 'palha_sol', 'folha_milho')
    po = []; H = 1.36; pts = [(-H, -H), (-.46, -H), (.46, -H), (H, -H), (H, -.45), (H, .50), (H, H), (.45, H), (-H, H), (-H, .42), (-H, -.46)]; alt = lambda y: .48 if y < -1 else .62
    for x, y in pts: poste(po, x, y, alt(y), .078)
    soltar(po, 'postes'); f = []; cs = ('pano3', 'pano2', 'azul2'); pom = [G_(x, 'pompom') for x in cs]
    for i in range(len(pts)):
        (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % len(pts)]; h0, h1 = alt(y0) * .86, alt(y1) * .86; solto = rachado and i in (1, 9)
        if i in (7,): continue
        q = [V((x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, h0 + (h1 - h0) * u - (.30 if solto else .15) * 4 * u * (1 - u))) for u in (0, .28, .72, 1)]; f.append(corda(q, .040, 'la', 'fios', i))
        if y0 < -1 and y1 < -1 or i == 4: pompom(pom[i % 3], *(q[1] + q[2]) / 2 - V((0, .0, .055)))
    soltar(f, 'fios'); [x.fim(bevel=0) for x in pom]
    if rachado: secar_cercado()


# ------------------------------------------------------------------ tacho
BORDA_TACHO, CALDA = 1.00, .885


def tacho(rachado=False):
    """Fogareiro azul com um tacho de cobre maior que ele, cheio de geleia ate a boca."""
    b = G_('pedra', 'base'); b.torno([(0, 0), (.74, 0), (.76, .10), (.70, .15), (0, .15)], segs=14); ob = b.fim(); f = G_('azul', 'fogareiro'); f.torno([(0, .10), (.60, .10), (.64, .22), (.56, .56), (0, .56)], segs=14); of = f.fim()
    # boca do fogo
    n = 7; yy = lambda x, z: -math.sqrt((.655 - .24 * max(0, z - .22) / 1.) ** 2 - x * x) - .012; ab = [(.25 * math.cos(math.pi * i / n), .27 + .17 * math.sin(math.pi * i / n)) for i in range(n + 1)] + [(-.25, .16), (.25, .16)]
    soltar([por_malha([(x, yy(x, z), z) for x, z in ab] + [(0, yy(0, .27), .27)], [(i, (i + 1) % len(ab), len(ab)) for i in range(len(ab))], 'carvao', 'boca')], 'boca')
    ar = G_('creme', 'arco'); tubos(ar, [(.27, yy(.27, .16), .16)] + [(.275 * math.cos(math.pi * i / 6), yy(.275 * math.cos(math.pi * i / 6), .27), .27 + .19 * math.sin(math.pi * i / 6)) for i in range(7)] + [(-.27, yy(-.27, .16), .16)], .042, 6); oa = ar.fim()
    if not rachado:
        for x, w, h, c_, k in ((-.12, .07, .17, 'brasa', .02), (.12, .065, .15, 'brasa', .02), (0, .10, .235, 'brasa', .028), (0, .055, .13, 'chama', .044)):
            pts = [(-w, 0), (-w * .92, h * .34), (-w * .3, h * .62), (0, h), (w * .42, h * .6), (w * .95, h * .3), (w, 0)]; soltar([por_malha([(x + u, yy(x + u, .17 + z) - k, .17 + z) for u, z in pts] + [(x, yy(x, .2) - k - .012, .17 + h * .3)], [((i + 1) % 7, i, 7) for i in range(7)], c_, 'chama')], 'chama')
    le, mi = G_('madeira', 'lenha'), G_('juta', 'corte')
    for x, y, g, r in ((-.16, -.78, 78, .055), (.12, -.80, 101, .060), (.0, -.82, 86, .050)): d = V((math.cos(R(g)), math.sin(R(g)), 0)); c = V((x, y, .05 if r != .050 else .135)); le.membro(c + d * .18, c - d * .10, r, segs=6); mi.cone(r * .74, r * .7, .014, c - d * (.10 + r * .93), (90, 0, g - 90), segs=6)
    le.fim(); mi.fim(bevel=0)
    # tacho de cobre
    T_ = Matrix() if not rachado else Matrix.Translation((-.09, -.02, -.04)) @ Matrix.Rotation(R(8), 4, 'Y'); t = G_('cobre', 'tacho'); t.torno([(0, .50), (.36, .52), (.62, .66), (.755, .86), (.80, .955), (.865, .965), (.865, 1.015), (.79, 1.025), (.745, .95), (.70, .84), (0, .80)], segs=18, M=T_); ot = t.fim(bevel=.012)
    al = G_('cobre2', 'alcas')
    for s in (-1, 1): tubos(al, [T_ @ V((s * (.80 + .115 * math.sin(a)), .17 * math.cos(a), .93 + .10 * math.sin(a))) for a in np.linspace(0, math.pi, 6)], .034, 5)
    oal = al.fim(); no = 18
    if not rachado:
        v = [(.735 * math.cos(2 * math.pi * i / no), .735 * math.sin(2 * math.pi * i / no), CALDA - .02) for i in range(no)] + [(.42 * math.cos(2 * math.pi * (i + .5) / 9), .42 * math.sin(2 * math.pi * (i + .5) / 9), CALDA + .022 * math.sin(i * 2.1)) for i in range(9)] + [(0, 0, CALDA - .03)]
        tr = [q for i in range(9) for a, b_, c, d, e in [(2 * i, 2 * i + 1, (2 * i + 2) % 18, 18 + i, 18 + (i + 1) % 9)] for q in ((a, b_, d), (b_, c, d), (c, e, d), (d, e, 27))]; soltar([por_malha(v, tr, 'geleia', 'calda', 0, 180, alfa=POLIDA)], 'calda')
        g = G_('geleia2', 'bolhas'); [g.bola(r, (x, y, CALDA + .008), (1, 1, .72), irr=0) for x, y, r in ((-.38, -.30, .085), (.30, -.42, .066), (.46, .10, .078), (-.12, .40, .070), (-.52, .12, .050), (.06, -.55, .046))]; liso(g, 18, bevel=0); [p.alfa.__setitem__(slice(None), POLIDA) for ob_ in B.COL.objects if ob_.name.startswith('bolhas') for p in lista(ob_)]
        e = G_('geleia', 'escorrido'); [(e.membro((x * .845, y * .845, 1.012), (x * .885, y * .885, .95 - k), .036, .052, segs=6)) for a, k in ((292, .10), (246, .05)) for x, y in [polar(1, a)[:2]]]; e.fim(bevel=0); [p.alfa.__setitem__(slice(None), POLIDA) for ob_ in B.COL.objects if ob_.name.startswith('escorrido') for p in lista(ob_)]
    else:
        d = G_('seca2', 'crosta'); d.torno([(0, .84), (.60, .84), (.735, .885), (0, .87)], segs=14, M=T_); od = d.fim(bevel=.01)
    # caixote de tomate e potes prontos
    K = (-.66, -.70); k = G_('tabua', 'caixa'); [k.caixa((.40, .045, .19), (K[0], K[1] + s * .135, .115)) for s in (-1, 1)]; [k.caixa((.045, .27, .19), (K[0] + s * .180, K[1], .115)) for s in (-1, 1)]; ok = k.fim(bevel=.015)
    m = G_('tomate', 'tomates'); q = [(-.10, -.055), (.01, -.06), (.11, -.045), (-.055, .055), (.06, .06)] if not rachado else [(-.09, .02), (.08, -.03)]; [m.bola(.078, (K[0] + x, K[1] + y, .205), (1, 1, .86), irr=0) for x, y in q]; m.fim(); c = G_('folha_tomate', 'cabinhos'); [c.cone(.034, .012, .030, (K[0] + x, K[1] + y, .262), segs=4) for x, y in q]; c.fim(bevel=0)
    for i, (x, y, r, c_) in enumerate(((.60, -.74, .105, 'geleia'), (.80, -.58, .092, 'doce')) if not rachado else ((.62, -.74, .105, 'geleia'),)):
        g = G_(c_, 'pote'); g.torno([(0, 0), (r * .86, 0), (r, r * .25), (r, r * 1.35), (r * .72, r * 1.75), (0, r * 1.75)], pos=(x, y, 0), segs=9); g.fim(bevel=.012); lista(next(o for o in reversed(list(B.COL.objects)) if o.name.startswith('pote')))[0].alfa[:] = POLIDA; z = G_('tampa' if i == 0 else 'creme', 'paninho'); z.cone(r * 1.10, r * .72, r * .52, (x, y, r * 1.62), segs=9); z.fim(bevel=.012)
    if rachado:
        for o, q_ in ((ob, .30), (of, .34), (oa, .3), (ot, .42), (oal, .42), (ok, .3)): secar(o, q_)
        quebrar(of, [polar(.45, a, z) for a, z in ((250, .2), (296, .42), (340, .22), (30, .4), (120, .3), (200, .4))], .022, 2.5, {1: mtr(.42, -.80, .07) @ mrot(70, 0, 25) @ mesc(.5)}); oc = G_('carvao', 'oco'); oc.torno([(0, .12), (.52, .12), (.48, .55), (0, .55)], segs=9); oc.fim(bevel=0)
        no_fundo = lambda x, y: (tuple(T_ @ V((x, y, .874 + .020 * math.hypot(x, y)))), (.12, 0, 1))      # a calda secou: barro rachado
        for l, q_ in ((.066, ((-.52, .22), (-.30, .10), (-.20, -.12), (.06, -.18), (.14, -.42), (.06, -.60))), (.052, ((.06, -.18), (.26, -.04), (.30, .20), (.50, .30))), (.046, ((-.30, .10), (-.18, .34), (.02, .42))), (.044, ((-.20, -.12), (-.40, -.28), (-.42, -.46)))): trinca([no_fundo(*k_) for k_ in q_], l)
        remendo(T_ @ V((-.40, -.62, .83)), 238, 12, .24)


def tacho_colher():
    """Colher de pau enorme. Origem no meio do tacho, na altura da calda: girar em Y mexe a geleia."""
    c = G_('madeira2', 'cabo'); c.membro((.36, 0, .02), (-.20, 0, 1.12), .046, .040, segs=7); c.fim(); b = G_('madeira', 'ponta'); b.bola(.075, (-.215, 0, 1.15), irr=0); b.fim(); p = G_('madeira2', 'pa'); p.bola(.17, (.40, 0, -.045), (.42, 1.0, .85), (0, -24, 0), irr=0); p.fim()
    g = G_('geleia', 'melada'); g.torno([(0, -.02), (.13, -.02), (.12, .015), (.06, .035), (0, .035)], pos=(.36, 0, 0), segs=8); g.fim(bevel=0); [q.alfa.__setitem__(slice(None), POLIDA) for q in lista(next(o for o in B.COL.objects if o.name.startswith('melada')))]


# ------------------------------------------------------------------ queijeira
MESA_Q, PRENSA_ALTA, PRENSA_CURSO = .60, 1.16, .13


def queijo_inteiro(x, y, z, r, h, corte=None, cor_='queijo'):
    """Roda de queijo; `corte` = angulo da fatia que falta."""
    n = 12; a0 = 0 if corte is None else R(corte + 30); fim_ = 2 * math.pi if corte is None else R(corte + 330); an = np.linspace(a0, fim_, n + 1) if corte is not None else np.arange(n) * 2 * math.pi / n
    if corte is None: g = G_(cor_, 'queijo'); g.torno([(0, 0), (r * .94, 0), (r, h * .3), (r, h * .7), (r * .92, h), (0, h)], pos=(x, y, z), segs=n); return g.fim(bevel=.015)
    v = []; q = [(.0, 0), (r * .95, 0), (r, h * .5), (r * .93, h), (0, h)]
    for a in an: v += [(x + k * math.cos(a), y + k * math.sin(a), z + w) for k, w in q]
    m = len(q); t = [s for i in range(n) for k in range(m - 1) for s in ((i * m + k, (i + 1) * m + k, (i + 1) * m + k + 1), (i * m + k, (i + 1) * m + k + 1, i * m + k + 1))]; soltar([por_malha(v, t, cor_, 'queijo', 0, 50)], 'queijo')
    faces = [por_malha(v[:m], [(0, k + 1, k)[::-1] for k in range(1, m - 1)], 'queijo2', 'miolo', 1, 20), por_malha(v[-m:], [(0, k + 1, k) for k in range(1, m - 1)], 'queijo2', 'miolo', 2, 20)]; soltar(faces, 'miolo')


def queijeira(rachado=False):
    """Prensa de queijo: portico alto com parafuso, forma embaixo, soro pingando no balde e uma fatia furada de placa."""
    pe = G_('azul', 'bancada'); pe.caixa((1.44, .86, .50), (0, .16, .27)); op = pe.fim(); t = G_('tabua', 'tampo'); t.caixa((1.64, 1.04, .10), (0, .14, MESA_Q - .05)); ot = t.fim(); r_ = G_('tabua2', 'rodape'); r_.caixa((1.56, .96, .09), (0, .16, .045)); r_.fim()
    pt = G_('creme', 'paineis'); [pt.caixa((.44, .03, .28), (x, -.275, .29)) for x in (-.40, .40)]; pt.fim(bevel=.02)
    # portico
    Mx = Matrix() if not rachado else Matrix.Translation((0, .3, MESA_Q)) @ Matrix.Rotation(R(7), 4, 'Y') @ Matrix.Translation((0, -.3, -MESA_Q)); p = G_('madeira2', 'portico')
    p.caixa((.15, .17, 1.18), (-.42, .26, MESA_Q + .56), M=Mx)
    if not rachado: p.caixa((.15, .17, 1.18), (.42, .26, MESA_Q + .56))
    else: p.caixa((.15, .17, .42), (.42, .26, MESA_Q + .18), (0, 4, 0)); p.caixa((.15, .17, .66), (.60, .22, MESA_Q + .82), (0, -13, 0))
    p.caixa((1.14, .22, .19), (0, .26, 1.74), M=Mx); oq = p.fim(); an = G_('metal2', 'porca'); an.cone(.135, .125, .23, (0, .26, 1.625), segs=9, M=Mx); an.fim(bevel=.02)
    # placa: fatia de queijo furada, de frente
    S = Mx @ Matrix.Translation((0, .20, 1.83)) @ Matrix.Rotation(R(-8), 4, 'X'); q = [(-.34, 0), (.34, 0), (.34, .16), (-.34, .36)]; bz = [(-.31, .0), (.31, .0), (.35, .04), (.345, .14), (.31, .175), (-.29, .37), (-.335, .345), (-.35, .04)]; n = len(bz)
    v = [tuple(S @ V((x * f, y, .02 + z * f))) for y, f in ((-.10, .94), (-.075, 1), (.075, 1), (.10, .94)) for x, z in bz]; tr = [(0, k, k + 1) for k in range(1, n - 1)] + [(3 * n, 3 * n + k + 1, 3 * n + k) for k in range(1, n - 1)] + [x for a in range(3) for k in range(n) for j in [(k + 1) % n] for x in ((a * n + k, (a + 1) * n + k, (a + 1) * n + j), (a * n + k, (a + 1) * n + j, a * n + j))]; soltar([Prim(v, tr, 'queijo', 'fatia', 0, 60)], 'fatia'); of = next(o for o in B.COL.objects if o.name.startswith('fatia'))
    fu = G_('queijo2', 'furos'); [fu.cone(r, r * .9, .012, S @ V((x, -.098, z + .02)), (90 - 8, 0, 0), segs=8) for x, z, r in ((-.21, .20, .058), (-.06, .11, .040), (.08, .14, .050), (.23, .08, .036), (-.24, .07, .034))]; fu.fim(bevel=0)
    # forma com o queijo e a bica do soro
    Q0 = (0, .18); f = G_('madeira', 'forma'); f.torno([(0, 0), (.33, 0), (.33, .24), (.285, .245), (.27, .20), (0, .20)], pos=(*Q0, MESA_Q), segs=14); f.fim(bevel=.012); a = G_('ouro', 'aros'); [a.torno([(.31, z - .022), (.345, z - .022), (.345, z + .022), (.31, z + .022)], pos=(*Q0, MESA_Q), segs=14) for z in (.06, .18)]; a.fim(bevel=0)
    qb = G_('queijo_branco', 'massa_queijo'); qb.torno([(0, .19), (.27, .19), (.262, .285), (0, .30)], pos=(*Q0, MESA_Q), segs=12); qb.fim(bevel=.02)
    bi = G_('metal2', 'bica'); bi.membro((0, -.13, MESA_Q + .055), (0, -.41, MESA_Q + .022), .034, .030, segs=6); bi.fim()
    BX = (0, -.60); bl = G_('lata', 'balde'); bl.torno([(0, 0), (.145, 0), (.19, .26), (.158, .265), (.145, .20), (0, .20)], pos=(*BX, 0), segs=10); bl.fim(bevel=.012); so = G_('soro', 'soro'); so.cone(.150, .150, .012, (*BX, .213), segs=9)
    if not rachado: so.membro((0, -.44, MESA_Q + .01), (0, -.545, MESA_Q - .10), .020, segs=5); so.membro((0, -.545, MESA_Q - .10), (0, -.56, .22), .020, .028, segs=5)
    so.fim(bevel=0); [x.alfa.__setitem__(slice(None), POLIDA) for x in lista(next(o for o in B.COL.objects if o.name.startswith('balde')))]
    # queijos prontos e latao de leite
    o1 = queijo_inteiro(-.60, .02, MESA_Q, .185, .125); queijo_inteiro(-.605, .03, MESA_Q + .13, .165, .115, 285); queijo_inteiro(.62, -.02, MESA_Q, .15, .11, None, 'queijo2')
    LX = (.62, -.58); l = G_('lata', 'latao'); l.torno([(0, 0), (.17, 0), (.185, .05), (.185, .30), (.105, .42), (.105, .48), (0, .48)], pos=(*LX, 0), segs=11); l.cone(.135, .125, .055, (*LX, .485), segs=9); l.bola(.036, (*LX, .555), irr=0); l.membro((LX[0] - .17, LX[1], .33), (LX[0] - .19, LX[1], .24), .020, segs=4); l.membro((LX[0] + .17, LX[1], .33), (LX[0] + .19, LX[1], .24), .020, segs=4); l.fim(bevel=.015); [x.alfa.__setitem__(slice(None), POLIDA) for x in lista(next(o for o in B.COL.objects if o.name.startswith('latao')))]
    g = G_('azul', 'gota_placa'); g.bola(.062, (LX[0], LX[1] - .180, .165), (1, .28, 1.15), irr=0); g.fim(bevel=0)
    if rachado:
        for o, k in ((op, .34), (ot, .3), (oq, .32), (of, .34)): secar(o, k)
        quebrar(op, [(-.5, -.1, .4), (-.15, -.15, .2), (.25, -.15, .42), (.6, -.1, .2), (0, .4, .3)], .020, 1.5, {2: None}); oc = G_('carvao', 'oco'); oc.caixa((1.34, .76, .46), (0, .16, .27)); oc.fim(bevel=0)
        c = lambda x, y: ((x, y, MESA_Q + .004), (0, 0, 1)); trinca([c(.18, -.37), c(.27, -.24), c(.38, -.18), c(.46, .0), c(.58, .12), c(.62, .30)], .055); trinca([c(.38, -.18), c(.52, -.26), c(.66, -.24)], .040); remendo((-.24, -.315, .32), 270, 8, .26)
        s = G_('soro', 'poca'); s.bola(.20, (.10, -.78, .0), (1.5, .6, .10), irr=.10); s.fim(bevel=0); [x.alfa.__setitem__(slice(None), POLIDA) for x in lista(next(o for o in B.COL.objects if o.name.startswith('poca')))]


def queijeira_prensa():
    """Parafuso com cabo atravessado (abaixo da travessa, para nao furar a placa) e o prato que aperta. Origem no meio da face de baixo do prato: desce em Y e pode girar."""
    p = G_('madeira', 'prato'); p.cone(.262, .245, .085, (0, 0, 0), segs=14); p.fim(bevel=.02); e = G_('ouro', 'cubo'); e.cone(.10, .075, .07, (0, 0, .085), segs=8); e.fim(bevel=.012)
    s = G_('metal2', 'rosca'); z0, z1 = .13, .66; n = 6
    s.torno([(0, z0)] + [(r, z0 + (z1 - z0) * (i + .5 * k) / n) for i in range(n) for k, r in ((0, .062), (1, .044))] + [(.05, z1), (0, z1)], segs=7); s.fim(bevel=0); c = G_('madeira2', 'cabo'); c.membro((-.25, 0, .26), (.25, 0, .26), .040, segs=6); c.fim(); b = G_('azul', 'bolas'); [b.bola(.062, (x * .255, 0, .26), irr=0) for x in (-1, 1)]; b.fim()


# ------------------------------------------------------------------ tear
TOMBO_TEAR = 24        # o quadro deita para tras: de cima se ve o pano inteiro
PE_TEAR = (0, -.16, .30)


def no_tear(x, h, fora=0.):
    """Ponto do quadro do tear: x para o lado, h ao longo dele, `fora` para a frente."""
    a = R(TOMBO_TEAR); return V((PE_TEAR[0] + x, PE_TEAR[1] + h * math.sin(a) - fora * math.cos(a), PE_TEAR[2] + h * math.cos(a) + fora * math.sin(a)))


def tear(rachado=False):
    """Tear de pe, inclinado: fio esticado em cima, pano colorido saindo embaixo, cesto de novelos do lado."""
    L, H = .70, 1.52; b = G_('azul', 'pes')
    for s in (-1, 1): b.caixa((.17, 1.40, .15), (s * (L + .02), .16, .075)); b.membro(no_tear(s * (L + .02), .86), (s * (L + .02), .78, .10), .062, segs=6)
    ob = b.fim(); m = G_('madeira2', 'quadro')
    if not rachado: m.membro(no_tear(-L, -.22), no_tear(-L, H), .080, segs=7); m.membro(no_tear(L, -.22), no_tear(L, H), .080, segs=7); m.membro(no_tear(-L - .12, H - .10), no_tear(L + .12, H - .10), .076, segs=7)
    else: m.membro(no_tear(-L, -.22), no_tear(-L, H), .080, segs=7); m.membro(no_tear(L, -.22), no_tear(L, .66), .080, segs=7); m.membro(no_tear(L - .04, .70, .07), no_tear(L + .10, H - .24, .20), .078, segs=7); m.membro(no_tear(-L - .12, H - .06), no_tear(L + .10, H - .46, .06), .076, segs=7)
    om = m.fim(); f = G_('ouro', 'pontas'); [f.bola(.098, no_tear(s * L, H + .03) if not (rachado and s > 0) else no_tear(L + .11, H - .18, .22), irr=0) for s in (-1, 1)]; f.fim()
    # rolo do pano pronto
    ro = G_('pano1', 'rolo'); ro.membro(no_tear(-L + .09, .02), no_tear(L - .09, .02), .125, segs=10); ro.fim(); li = G_('pano2', 'listra_rolo'); [li.torno([(.10, -.035), (.147, -.035), (.147, .035), (.10, .035)], M=Matrix.Translation(no_tear(x, .02)) @ Matrix.Rotation(R(90), 4, 'Y'), segs=10) for x in (-.36, 0, .36)]; li.fim(bevel=0)
    # pano: grade com desenho em zigue-zague
    nx, ny, W, H0, H1 = 12, 7, .585, .06, .74; sup = lambda i: H1 + .018 * math.sin(i * 1.9) - (.20 * (i > nx * .62) * (i - nx * .62) / (nx * .38) if rachado else 0); v = [tuple(no_tear(-W + 2 * W * i / nx, H0 + (sup(i) - H0) * j / ny, .030 + .012 * math.sin(i * 1.3 + j))) for j in range(ny + 1) for i in range(nx + 1)]; t, cs = [], []
    cor_ = lambda i, j: 'pano1' if j in (0, ny - 1) else ('pano3', 'pano4', 'pano2', 'pano4')[int(j + abs(i % 6 - 2.5) + .5) % 4]
    for j in range(ny):
        for i in range(nx): a = j * (nx + 1) + i; c = cor_(i, j); t += [(a, a + 1, a + nx + 2), (a, a + nx + 2, a + nx + 1)]; cs += [c, c]
    p = por_malha(v, t, 'pano4', 'pano'); p.cor = np.array([B.rgb(B.E.cores[c])[:3] for c in cs]); soltar([p], 'pano')
    # fio esticado
    ps = []; n = 13; topo = lambda x: H - .12 if not rachado else H - .10 - .22 * max(0, x + L) / (2 * L)
    for i in range(n):
        x = -W + .03 + (2 * W - .06) * i / (n - 1)
        if rachado and i in (5, 8, 9, 11): q = [no_tear(x, topo(x), .02), no_tear(x + .02, topo(x) - .16, .10), no_tear(x + .06, topo(x) - .30 - .03 * (i % 3), .07)]
        else: q = [no_tear(x, .72, .025), no_tear(x, topo(x), .02)]
        l = .017; v = [tuple(c + V((s * l, 0, 0)) + (V((0, -.012, .006)) if s == 0 else V())) for c in q for s in (-1, 0, 1)]; ps.append(por_malha(v, [y for k in range(len(q) - 1) for a in (0, 1) for y in ((k * 3 + a, k * 3 + a + 1, k * 3 + a + 4), (k * 3 + a, k * 3 + a + 4, k * 3 + a + 3))], 'fio', 'fios', i)); 
        if rachado and i in (5, 8, 9, 11): ps[-1].t = ps[-1].t[:, ::-1]; ps[-1].cn = -ps[-1].cn[:, ::-1] if False else normais(ps[-1].v, ps[-1].t, 180)
    soltar(ps, 'fios')
    # cesto de novelos e um rolo de tecido pronto
    N = (.56, -.64); q = G_('tabua2', 'cesto'); q.torno([(0, 0), (.20, 0), (.27, .20), (.225, .205), (.20, .12), (0, .12)], pos=(*N, 0), segs=11); oq = q.fim(bevel=.012)
    novelo(.140, (N[0] - .11, N[1] - .05, .24), 'pano3', 'geleia', 2, giro=20); novelo(.130, (N[0] + .12, N[1] - .02, .235), 'pano2', 'doce', 2, giro=70); novelo(.145, (N[0] + .01, N[1] + .09, .30), 'la', 'pena2', 2, giro=120)
    tc = G_('pano1', 'tecido'); tc.membro((-.78, -.70, .12), (-.30, -.80, .12), .115, segs=10); tc.fim(); d = V((-.48, .10, 0)).normalized(); li = G_('pano4', 'listra_tecido'); [li.torno([(.09, -.035), (.126, -.035), (.126, .035), (.09, .035)], M=Matrix.Translation(V((-.54, -.75, .12)) + d * k) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4(), segs=10) for k in (-.13, .13)]; li.fim(bevel=0)
    if rachado:
        for o, k in ((ob, .34), (om, .34), (oq, .3)): secar(o, k)
        for o in B.COL.objects:
            if o.name.startswith(('pano', 'rolo')): secar(o, .22)
        l = G_('juta', 'farpas'); c = no_tear(L, .70); [l.cone(.034, .002, .12, c + V((x, y, -.02)), (g, h, 0), segs=4) for x, y, g, h in ((-.03, -.02, 20, -8), (.035, .0, 10, 14), (0, .03, -6, 0))]; l.fim(bevel=0); a = lambda x, h: (tuple(no_tear(x, h, .083)), (0, -1, .4)); trinca([a(-L - .02, .50), a(-L + .02, .62), a(-L - .02, .74), a(-L + .015, .86)], .040); remendo(no_tear(-L, .30, .09), 270, 0, .20)


def tear_pente():
    """Pente que bate o fio. Origem no meio da barra; ja vem inclinado como o quadro, e so subir e descer entre `pente` e `pente_ate`."""
    a = Matrix.Rotation(R(-TOMBO_TEAR), 4, 'X'); b = G_('madeira', 'barra'); b.membro((-.74, 0, .02), (.74, 0, .02), .056, segs=7, M=a); b.fim(); k = G_('azul', 'punhos'); [k.bola(.080, (s * .76, 0, .02), M=a, irr=0) for s in (-1, 1)]; k.fim(); ps = []
    for i in range(12): x = -.555 + 1.11 * i / 11; p = ripa((x, 0, 0), .135, .042, .030, 0, 0, 'tabua', 'dentes', i); ps.append(p.mover(np.array(a) @ mrot(180, 0, 0)))
    soltar(ps, 'dentes')


# ------------------------------------------------------------------ galinha
def pecas_galinha():
    c = G_('pena', 'corpo'); c.bola(.205, (0, .02, .285), (.98, 1.12, .96), irr=0); c.bola(.150, (0, -.115, .300), (1, .9, 1), irr=0); c.bola(.105, (0, .215, .385), (.80, 1, 1.0), irr=0); c.membro((0, .20, .36), (0, .285, .455), .075, .045); c.fim(fundir=.026)
    r = G_('rabo_pena', 'rabo'); [r.bola(.092, (x * .062, .300 - abs(x) * .02, .490 - abs(x) * .035), (.42, .55, 1.25), (-24, x * 26, 0), irr=0) for x in (-1, 0, 1)]; r.fim()
    h = G_('pena', 'cabeca'); h.membro((0, -.115, .33), (0, -.165, .52), .118, .098); h.bola(.122, (0, -.178, .560), (1, .98, .98), irr=0); h.fim(fundir=.024)
    k = G_('crista', 'crista'); [k.bola(q, (0, y, z), (.62, 1, 1.12), irr=0) for y, z, q in ((-.232, .672, .040), (-.172, .700, .050), (-.106, .676, .042))]; k.bola(.034, (0, -.290, .488), (.80, .7, 1.35), irr=0); k.fim()
    b = G_('bico', 'bico'); b.cone(.050, .006, .115, (0, -.262, .553), (98, 0, 0), segs=6); b.fim(bevel=0); olhinhos((.078, -.258, .600), .025, (.75, .7, 1.2), .030, brilho=False)
    w = G_('pena2', 'asas'); [w.bola(.135, (s * .196, .035, .310), (.34, 1.08, .78), (-14, 0, s * -4), irr=0) for s in (-1, 1)]; w.fim()
    p = G_('perna_ave', 'pes')
    for s in (-1, 1): p.membro((s * .080, .02, .17), (s * .085, .0, .035), .023, segs=4); p.bola(.066, (s * .088, -.030, .018), (.85, 1.25, .34), irr=0)
    p.fim(bevel=0)


def juntas_galinha(p):
    l = 'E' if p.v[:, 0].mean() > 0 else 'D'
    return {'corpo': 'corpo', 'rabo': 'corpo', 'asas': 'asa' + l, 'pes': 'pe' + l}.get(p.nome, 'cabeca')


def poses_galinha(ps):
    def pose(z=0, est=1, rx=0, ry=0, cab=(0, 0, 0), estica=0, asa=(0, 0), pe=(0, 0, 0), pd=(0, 0, 0), x=0, y=0, rz=0, feliz=False):
        """rx + abaixa o peito; cab = (abaixa, vira, tomba); asa = quanto cada uma abre; pe = (y, z, giro)."""
        C_ = mtr(x, y, z) @ achatar(est, (0, 0, .15)) @ em((0, .03, .20), mrot(rx, ry, rz)); J = dict(corpo=C_, cabeca=C_ @ em((0, -.10, .36), mrot(cab[0] - 9, cab[2], cab[1]), mesc(1, 1, 1 + estica)))
        for s, l, a in ((1, 'E', asa[0]), (-1, 'D', asa[1])): J['asa' + l] = C_ @ em((s * .165, .02, .41), mrot(0, -s * a, 0))
        for l, k, sx in (('E', pe, .08), ('D', pd, -.08)): J['pe' + l] = mtr(x * .3, k[0], k[1]) @ em((sx, .02, .17), mrot(k[2]))
        return [p.mover(J[p.junta]) for p in ps if p.nome not in ((ACORDADO, 'brilho') if feliz else (FELIZ,))]
    q = [   # olha, cisca com um pe e com o outro, da um passo atras, mira e bica duas vezes
        pose(0, 1.03, -5, 0, (-6, -30, 0), .05),
        pose(-.008, .97, 6, 5, (4, -10, 0), 0, (6, 0), pd=(-.085, .055, -34)),
        pose(.006, 1.02, 9, 7, (10, -6, 0), 0, (16, 4), pd=(.105, .045, 46)),
        pose(-.008, .97, 6, -5, (6, 12, 0), 0, (0, 6), pe=(-.085, .055, -34)),
        pose(.006, 1.02, 9, -7, (10, 6, 0), 0, (4, 16), pe=(.105, .045, 46)),
        pose(.0, 1.05, -14, 0, (-14, 16, 10), .10, (4, 4), y=.03),
        pose(-.012, .90, 44, 0, (46, 0, 0), .10, (16, 16), y=-.01),
        pose(-.004, .96, 30, 0, (26, 6, 0), .02, (8, 8)),
    ]
    out = {f'Galinha_{i}': x for i, x in enumerate(q)}
    f = [pose(-.030, .80, 8, 0, (2, 0, 0), 0, (30, 30), feliz=True), pose(.115, 1.16, -10, 6, (-12, 0, 0), .10, (112, 112), (.02, .115, 24), (-.02, .125, 24), feliz=True),
         pose(.165, 1.04, -4, -5, (-8, 0, -8), .05, (62, 62), (-.02, .175, -16), (.02, .165, -10), feliz=True), pose(-.034, .78, 10, -3, (6, 0, 6), 0, (84, 84), feliz=True)]
    out.update({f'Galinha_feliz_{i}': x for i, x in enumerate(f)})
    a = [pose(.0, .97, 3, 6, (16, 0, 0), 0, pe=(-.075, 0, -16), pd=(.075, .012, 24)), pose(.014, 1.03, -2, 2, (-12, 0, 0), .05, pe=(-.005, 0, 0), pd=(-.02, .055, -8)), pose(.0, .97, 3, -6, (16, 0, 0), 0, pe=(.075, .012, 24), pd=(-.075, 0, -16)), pose(.014, 1.03, -2, -2, (-12, 0, 0), .05, pe=(-.02, .055, -8), pd=(-.005, 0, 0))]
    out.update({f'Galinha_anda_{i}': x for i, x in enumerate(a)}); return out


# ------------------------------------------------------------------ ovelha
def tufo_la(centro, normal, r, alto, cor_, i, n=7, seme=0):
    """Bolota de la com a marca do dedao no meio."""
    d = V(normal).normalized(); M = Matrix.Translation(centro) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4(); g = random.Random(i * 7 + seme); g0 = g.uniform(0, 6); an = [g0 + 2 * math.pi * k / n for k in range(n)]; f = [g.uniform(.92, 1.08) for _ in an]; dx, dy = g.uniform(-.12, .12), g.uniform(-.12, .12)
    v = [tuple(M @ V(((k * math.cos(a) * w + dx * b) * r, (k * math.sin(a) * w + dy * b) * r, h * alto))) for k, h, b in ((1.0, -.25, 0), (.93, .42, 0), (.52, .98, .7)) for a, w in zip(an, f)] + [tuple(M @ V((dx * r, dy * r, alto * .60)))]
    t = [x for j in range(2) for k in range(n) for q in [(k + 1) % n] for x in ((j * n + k, j * n + q, (j + 1) * n + q), (j * n + k, (j + 1) * n + q, (j + 1) * n + k))] + [(2 * n + k, 2 * n + (k + 1) % n, 3 * n) for k in range(n)]
    p = por_malha(v, t, cor_, 'la', i); p.tom = np.array([.70] * n + [1.] * n + [1.03] * n + [.80]); return p


CORPO_O = dict(c=(0, .06, .50), r=(.285, .385, .270))


def pecas_ovelha():
    c, r = V(CORPO_O['c']), V(CORPO_O['r']); b = G_('la2', 'miolo_la'); b.bola(1, c, r, irr=0); b.fim(); ps = []; n = 19
    for i in range(n):      # espalhados por igual, de cima para baixo
        z = 1 - 1.50 * (i + .5) / n; a = i * 2.39996 + .5; k = math.sqrt(max(0, 1 - z * z)); d = V((k * math.cos(a), k * math.sin(a), z)); p = c + V((d.x * r.x, d.y * r.y, d.z * r.z)) * .84; m = V((d.x / r.x, d.y / r.y, d.z / r.z)); ps.append(tufo_la(p, m, .136 + .013 * (i % 3), .150, 'la' if i % 4 else 'la2', i))
    soltar(ps, 'la'); t = G_('cara', 'cabeca'); t.bola(.158, (0, -.405, .640), (.92, 1.02, 1.06), irr=0); t.bola(.118, (0, -.492, .580), (.98, .92, .80), irr=0); t.fim(fundir=.030); f = G_('orelha_dentro', 'focinho'); f.bola(.034, (0, -.592, .612), (1.25, .55, .72), irr=0); f.fim(bevel=0)
    olhinhos((.088, -.520, .690), .033, (.72, .62, 1.2), .036); e = G_('cara', 'orelhas'); [e.bola(.098, (s * .205, -.355, .665), (1.10, .52, .46), (0, s * 24, s * 10), irr=0) for s in (-1, 1)]; e.fim()
    soltar([botao((s * .112, -.526, .612), (s * .62, -1, .05), .031, .024, .014, 'bochecha_bicho', 'bochechas', s, 8, funda=1.) for s in (-1, 1)], 'bochechas')
    soltar([tufo_la((x, y, z), m, k, .105, 'la', 40 + i, 7) for i, (x, y, z, m, k) in enumerate(((0, -.415, .775, (0, -.35, 1), .112), (.092, -.345, .745, (.7, -.05, .8), .090), (-.092, -.345, .745, (-.7, -.05, .8), .090)))], 'topete')
    soltar([pau((sx * .150, y, .36), (sx * .158, y, .008), .060, 'cara2', 'pernas', k, 7) for k, (sx, y) in enumerate((sx, y) for sx in (-1, 1) for y in (-.155, .270))], 'pernas')
    l = G_('la', 'rabo'); tubos(l, [(0, .415, .60), (.02, .505, .575), (-.015, .555, .50), (.035, .60, .44)], .046, 5); l.fim(bevel=0)


def juntas_ovelha(p):
    l = 'E' if p.v[:, 0].mean() > 0 else 'D'
    if p.nome == 'pernas': return ('f' if p.v[:, 1].mean() < 0 else 't') + l
    if p.nome == 'orelhas': return 'orelha' + l
    return 'rabo' if p.nome == 'rabo' else 'corpo' if p.nome == 'miolo_la' or (p.nome == 'la' and p.i < 40) else 'cabeca'


def poses_ovelha(ps, nome='Ovelha', quadril=.36, frente=-.155, tras=.270, larg=.152, pescoco=(0, -.27, .60), orelha=(.125, -.36, .70), rabo=(0, .42, .60), tab=None, focinho=None, olha=10):
    def pose(z=0, est=1, rx=0, ry=0, cab=(0, 0, 0), rab=0, ore=(0, 0), pes=((0, 0, 0),) * 4, x=0, y=0, rz=0, feliz=False, masca=0, dy=0, dz=0):
        """rx + abaixa a frente; cab = (abaixa, vira, tomba); pes = (y, z, giro) de fE, fD, tE, tD; masca mexe o queixo."""
        C_ = mtr(x, y, z) @ achatar(est, (0, 0, .1)) @ em((0, .06, quadril), mrot(rx, ry, rz)); H_ = C_ @ mtr(0, dy, dz) @ em(pescoco, mrot(cab[0] - olha, cab[2], cab[1])); J = dict(corpo=C_, cabeca=H_, rabo=C_ @ em(rabo, mrot(0, rab, rab * .6)))
        J['queixo'] = H_ @ em(focinho, mtr(masca * .016, 0, -abs(masca) * .006), mesc(1, 1, 1 - .06 * abs(masca))) if focinho else H_
        for s, l, a in ((1, 'E', ore[0]), (-1, 'D', ore[1])): J['orelha' + l] = H_ @ em((s * orelha[0], orelha[1], orelha[2]), mrot(0, -s * a, 0))
        for k, (n, sx, py) in enumerate((('fE', 1, frente), ('fD', -1, frente), ('tE', 1, tras), ('tD', -1, tras))): a = pes[k]; J[n] = mtr(x * .35, a[0] + y * .4, a[1]) @ em((sx * larg, py, quadril), mrot(a[2]))
        return [p.mover(J[p.junta]) for p in ps if p.nome not in ((ACORDADO, 'brilho') if feliz else (FELIZ,))]
    a, f, c = tab(pose); out = {f'{nome}_{i}': x for i, x in enumerate(a)}; out.update({f'{nome}_feliz_{i}': x for i, x in enumerate(f)}); out.update({f'{nome}_anda_{i}': x for i, x in enumerate(c)}); return out


def ovelha_tab(pose):
    P0 = (0, 0, 0)
    a = [   # olha, rumina, sacode a la, abaixa para comer, puxa o capim
        pose(0, 1.02, 0, 0, (0, 18, 0), 0, (0, 0)), pose(-.006, .97, 0, 0, (6, 14, 5), 14, (-8, 6)),
        pose(.0, 1.0, -3, 10, (-4, -6, -14), -26, (34, 30), x=.012), pose(.0, 1.0, -3, -10, (-4, 6, 14), 26, (30, 34), x=-.012), pose(-.012, .93, 2, 0, (4, 0, 0), 0, (-12, -12)),
        pose(-.006, .98, 9, 0, (40, -6, 0), 8, (-14, -14), dy=-.03, dz=-.10), pose(-.010, .97, 11, 0, (52, 4, 0), -8, (-20, -20), dy=-.03, dz=-.13), pose(.0, 1.01, 3, 0, (18, 10, 6), 6, (6, -6), dz=-.03)]
    f = [pose(-.045, .78, 0, 0, (10, 0, 0), 0, (-16, -16), feliz=True), pose(.20, 1.16, -14, 0, (-14, 0, 0), 24, (56, 56), ((-.05, .335, -30), (-.05, .335, -30), (.05, .165, 28), (.05, .165, 28)), feliz=True),
         pose(.27, 1.04, 6, 7, (4, 0, 10), -24, (70, 70), ((-.05, .30, -18), (-.05, .30, -18), (.10, .30, 40), (.10, .30, 40)), feliz=True), pose(-.05, .76, 6, 0, (14, 0, -6), 10, (24, 24), feliz=True)]
    c = [pose(0, .97, 2, 5, (6, 0, 0), 10, (0, 0), ((-.09, 0, -20), (.08, .015, 24), (.08, .015, 24), (-.09, 0, -20))), pose(.018, 1.03, -1, 0, (-3, 0, 0), 0, (8, 8), (P0, (-.02, .06, -8), (-.02, .06, -8), P0)),
         pose(0, .97, 2, -5, (6, 0, 0), -10, (0, 0), ((.08, .015, 24), (-.09, 0, -20), (-.09, 0, -20), (.08, .015, 24))), pose(.018, 1.03, -1, 0, (-3, 0, 0), 0, (8, 8), ((-.02, .06, -8), P0, P0, (-.02, .06, -8)))]
    return a, f, c


# ------------------------------------------------------------------ vaquinha
MALHAS_CORPO = [((.18, -.02, .84), .30), ((-.24, .34, .66), .25), ((.20, .52, .58), .19), ((-.20, -.26, .52), .16)]
MALHAS_CABECA = [((.17, -.60, 1.02), .17)]


def campo(manchas, seme=1):
    c = np.array([m[0] for m in manchas]); r = np.array([m[1] for m in manchas])
    def f(v): d = 1 - np.linalg.norm(v[:, None] - c, axis=2) / r; s = np.log(np.exp(d * 9).sum(1)) / 9; return s + .10 * np.array([noise.noise(V(p) * 3.2 + V((3, 8, seme))) for p in v])
    return f


def pecas_vaquinha():
    c = G_('vaca', 'vaca'); c.bola(1, (0, .11, .600), (.300, .500, .285), quad=.88, irr=0); c.bola(.205, (0, -.34, .700), irr=0); [c.bola(.125, (sx * .160, y, .455), (1, 1.05, 1), irr=0) for sx in (-1, 1) for y in (-.215, .400)]; c.fim(fundir=.036)
    soltar([corda([(sx * .165, y, .46), (sx * .168, y, .27), (sx * .170, y, .09)], [.100, .092, .072], 'vaca', 'pernas', k, 8) for k, (sx, y) in enumerate((sx, y) for sx in (-1, 1) for y in (-.205, .400))], 'pernas')
    e = G_('olho', 'cascos'); [e.cone(.096, .086, .115, (sx * .170, y, 0), segs=7) for sx in (-1, 1) for y in (-.205, .400)]; e.fim(bevel=.02); u = G_('rosa', 'ubere'); u.bola(.12, (0, .30, .345), (1, 1.05, .72), irr=0); u.fim()
    h = G_('vaca', 'cabeca'); h.membro((0, -.36, .74), (0, -.52, .86), .175, .160); h.bola(.245, (0, -.585, .895), (.96, .95, .94), quad=.90, irr=0); h.fim(fundir=.036)
    r = G_('rosa', 'focinho'); r.bola(.170, (0, -.780, .815), (1.12, .74, .78), quad=.9, irr=0); r.fim(); soltar([botao((s * .072, -.898, .852), (s * .2, -1, .30), .021, .026, .016, 'olho', 'narinas', s, 7, funda=1.) for s in (-1, 1)], 'narinas')
    o = G_('vaca2', 'orelhas'); [o.bola(.105, (s * .300, -.530, .985), (1.15, .50, .52), (0, s * 14, s * 8), irr=0) for s in (-1, 1)]; o.fim(); x = G_('chifre', 'chifres'); [x.membro((s * .115, -.545, 1.085), (s * .150, -.560, 1.195), .044, .020, segs=5) for s in (-1, 1)]; x.fim()
    olhinhos((.150, -.770, .985), .046, (.72, .62, 1.22), .050)
    M = Matrix.Translation((0, -.425, .785)) @ Matrix.Rotation(R(48), 4, 'X'); k = G_('vermelho', 'coleira'); k.torno([(.185, -.032), (.228, -.030), (.228, .030), (.185, .032)], segs=12, M=M); k.fim(bevel=0); s = G_('ouro', 'sino'); s.torno([(0, 0), (.066, 0), (.052, .075), (0, .10)], pos=(0, -.560, .530), segs=7); s.fim(bevel=.01)
    b = G_('vaca', 'rabo'); b.membro((0, .575, .76), (0, .665, .46), .030, segs=5); b.fim(bevel=0); t = G_('vaca2', 'tufo_rabo'); t.bola(.058, (0, .672, .42), (1, 1, 1.45), irr=0); t.fim()
    for ob in list(B.COL.objects):
        for i, p in enumerate(REG.get(ob.name, ())):
            if p.nome == 'vaca': REG[ob.name][i] = manchar(p, campo(MALHAS_CORPO), 'vaca2', .009, .008)
            elif p.nome == 'cabeca': REG[ob.name][i] = manchar(p, campo(MALHAS_CABECA, 2), 'vaca2', .009, .008)
            elif p.nome == 'focinho': p.alfa[:] = POLIDA


def juntas_vaquinha(p):
    l = 'E' if p.v[:, 0].mean() > 0 else 'D'
    if p.nome == 'orelhas': return 'orelha' + l
    if p.nome in ('cascos', 'pernas'): return ('f' if p.v[:, 1].mean() < 0 else 't') + l
    return {'vaca': 'corpo', 'ubere': 'corpo', 'rabo': 'rabo', 'tufo_rabo': 'rabo', 'focinho': 'queixo', 'narinas': 'queixo'}.get(p.nome, 'cabeca')


def vaquinha_tab(pose):
    P0 = (0, 0, 0)
    a = [   # rumina de verdade: a boca vai para um lado e para o outro; no meio, uma rabada na mosca e a orelha que espanta
        pose(0, 1.0, 0, 0, (0, 14, 0), 0, (0, 0), masca=1), pose(-.004, .985, 0, 0, (4, 14, 2), 22, (0, 0), masca=0), pose(0, 1.0, 0, 0, (0, 13, 0), 44, (0, -20), masca=-1), pose(.004, 1.015, 0, 1.5, (-2, 8, -3), 20, (28, 0), masca=0),
        pose(.004, 1.015, 0, 1.5, (-4, -4, -4), -20, (-18, 0), masca=1), pose(0, 1.0, 0, 0, (0, -8, 0), -44, (22, 6), masca=0), pose(-.004, .985, 0, -1.5, (5, -6, 3), -20, (0, 24), masca=-1), pose(0, .99, 0, 0, (4, 6, 2), 0, (0, -10), masca=0)]
    f = [pose(-.028, .86, 2, 0, (12, 0, 0), 0, (-18, -18), feliz=True), pose(.11, 1.10, -9, 4, (-16, 0, 8), 50, (40, 40), ((-.05, .12, -22), (-.05, .12, -22), (.02, .06, 10), (.02, .06, 10)), feliz=True),
         pose(.12, 1.03, 5, -4, (-6, 0, -10), -50, (52, 52), ((-.02, .13, -8), (-.02, .13, -8), (.06, .16, 24), (.06, .16, 24)), feliz=True), pose(-.032, .84, 4, 0, (14, 0, 5), 20, (14, 14), feliz=True)]
    c = [pose(0, .985, 1, 3, (7, 0, 0), 14, (0, 0), ((-.09, 0, -14), (.09, .014, 18), (.09, .014, 18), (-.09, 0, -14))), pose(.014, 1.015, 0, 0, (-3, 0, 0), 0, (10, 10), (P0, (-.02, .05, -6), (-.02, .05, -6), P0)),
         pose(0, .985, 1, -3, (7, 0, 0), -14, (0, 0), ((.09, .014, 18), (-.09, 0, -14), (-.09, 0, -14), (.09, .014, 18))), pose(.014, 1.015, 0, 0, (-3, 0, 0), 0, (10, 10), ((-.02, .05, -6), P0, P0, (-.02, .05, -6)))]
    return a, f, c


# ------------------------------------------------------------------ escrever
GRANDE = dict(minimo=5, aresta=1.2, torto=.010, variar=.035); LEVE = dict(minimo=5, variar=.03)
# nome: (funcao, limite, ajustes, alcance da sombra dos cantos, 'chao' ou 'eixo')
PECAS = {
    'Galinheiro': (galinheiro, 1500, GRANDE, .40, 'chao'), 'Galinheiro_rachado': (lambda: galinheiro(True), 1500, GRANDE, .40, 'chao'),
    'Curral': (curral, 1500, GRANDE, .45, 'chao'), 'Curral_rachado': (lambda: curral(True), 1500, GRANDE, .45, 'chao'),
    'Ovelheiro': (ovelheiro, 1500, GRANDE, .45, 'chao'), 'Ovelheiro_rachado': (lambda: ovelheiro(True), 1500, GRANDE, .45, 'chao'),
    'Tacho': (tacho, 2000, GRANDE, .40, 'chao'), 'Tacho_colher': (tacho_colher, 260, LEVE, .2, 'eixo'), 'Tacho_rachado': (lambda: tacho(True), 2000, GRANDE, .40, 'chao'),
    'Queijeira': (queijeira, 2000, GRANDE, .40, 'chao'), 'Queijeira_prensa': (queijeira_prensa, 500, LEVE, .2, 'eixo'), 'Queijeira_rachada': (lambda: queijeira(True), 2000, GRANDE, .40, 'chao'),
    'Tear': (tear, 2000, GRANDE, .40, 'chao'), 'Tear_pente': (tear_pente, 420, LEVE, .2, 'eixo'), 'Tear_rachado': (lambda: tear(True), 2000, GRANDE, .40, 'chao'),
}
OV = dict(quadril=.36); VA = dict(nome='Vaquinha', quadril=.44, frente=-.205, tras=.400, larg=.170, pescoco=(0, -.36, .74), orelha=(.215, -.53, .985), rabo=(0, .56, .76), tab=vaquinha_tab, focinho=(0, -.70, .815))
# nome: (pedacos, junta de cada um, poses, limite, fundidos por densidade, alcance)
BICHOS = {
    'Galinha': (pecas_galinha, juntas_galinha, poses_galinha, 800, dict(corpo=250, cabeca=170), .25),
    'Ovelha': (pecas_ovelha, juntas_ovelha, lambda ps: poses_ovelha(ps, tab=ovelha_tab, **OV), 1200, dict(cabeca=150), .32),
    'Vaquinha': (pecas_vaquinha, juntas_vaquinha, lambda ps: poses_ovelha(ps, **VA), 1500, dict(vaca=330, cabeca=230), .40),
}


def bate(n, quais): return not quais or any(n == q or (q.endswith('*') and n.startswith(q[:-1])) for q in quais)


def cortar(ps, **k): return ps if RASCUNHO else cortar_escondidos(ps, **k)


def fechar_(ps, alc, chao=True):
    """Como `fechar`, e ainda escurece os vales de quem trouxe `tom` (um numero por vertice): a la precisa disso para nao virar bola lisa."""
    m = _fechar(ps, alc, chao); k = np.concatenate([np.stack([p.tom[p.t]] * 1).reshape(-1) if hasattr(p, 'tom') else np.ones(p.t.size) for p in ps])
    if (k == 1).all(): return m
    pos = np.concatenate([p.v[p.t].reshape(-1, 3) for p in ps]); de = {}
    for x, q in zip(map(tuple, np.round(pos, 5)), k): de[x] = min(q, de.get(x, 9)) if q < 1 else max(q, de.get(x, 1)) if x not in de or de[x] >= 1 else de[x]
    m['cor'][:, :3] = np.clip(m['cor'][:, :3] * np.array([de.get(x, 1) for x in map(tuple, np.round(m['pos'], 5))])[:, None], 0, 1); return m


def _fechar(ps, alc, chao=True):
    if not RASCUNHO: return fechar(ps, alc, chao=chao)
    velho = massa.oclusao; massa.oclusao = lambda p, n, b, a, c=True, n_=10: velho(p, n, b, a, c, 10)
    try: return fechar(ps, alc, chao=chao)
    finally: massa.oclusao = velho


def escrever_pecas(g, tabela, quais=None):
    """Pecas soltas: a maior densidade que cabe no limite. Devolve {nome: triangulos}."""
    tab = {}; t0 = time.time()
    for n, (fn, lim, aj, alc, modo) in tabela.items():
        if not bate(n, quais): continue
        def faz():
            limpar(); rn = random.Random(sum(map(ord, n))); ps = [uv_cubo(p, rn) for p in modelar(fn)[0]]
            ps = cortar(centrar(ps) if modo == 'solta' else ps, ceu=modo == 'chao'); return aparar_chao(ps) if modo == 'chao' else ps
        ps, d = caber(faz, lim if not RASCUNHO else lim * 2, **aj); g.no(n, mesh=g.malha(n, fechar_(ps, alc, modo == 'chao'))); tab[n] = contar(ps); print(f'{n}: {tab[n]}/{lim} (densidade {d}, {time.time() - t0:.0f}s)', flush=True)
    return tab


def escrever_poses(g, nome, pecas_, junta, poses, lim, fundidos, alc, quais=None, uv=uv_cubo, chao=-.004):
    """Todas as poses de um bicho na mesma densidade: a malha nao pode mudar de cara de uma pose para outra."""
    t0 = time.time()
    if quais and not any(q.split('_')[0].rstrip('*') == nome for q in quais): return {}
    for d in (20, 18, 16, 15, 14, 13, 12, 11, 10, 9, 8, 7, 6):
        limpar(); Q.dens = d; Q.minimo = 5; Q.fundido = {k: round(v * min(1, .55 + d / 36)) for k, v in fundidos.items()}; rn = random.Random(sum(map(ord, nome))); ps = [uv(p, rn) for p in modelar(pecas_)[0]]
        for p in ps: p.junta = junta(p)
        todas = poses(ps); alvo = {k: x for k, x in todas.items() if bate(k, quais)}
        if not RASCUNHO and contar(next(iter(todas.values()))) > lim * 1.7: continue        # longe demais: nem corta
        q = {k: aparar_chao(cortar(x), chao) for k, x in alvo.items()}; mx = max(map(contar, q.values()))
        if mx <= lim or (RASCUNHO and mx <= lim * 1.6): break
    else: raise SystemExit(f'{nome} nao coube: {mx} > {lim}')
    for k, x in q.items(): g.no(k, mesh=g.malha(k, fechar_(x, alc)))
    print(f'{nome}: {len(q)} poses, ate {mx}/{lim} (densidade {d}, {time.time() - t0:.0f}s)', flush=True); return {k: contar(x) for k, x in q.items()}


def gd(p): return [round(float(p[0]), 3), round(float(p[2]), 3), round(float(-p[1]), 3)]


def escrever_json(arq, d):
    with open(arq + '.tmp', 'w') as f: json.dump(d, f, indent=1); f.write('\n')
    os.replace(arq + '.tmp', arq)


def pontos(saida=SAIDA):
    """Onde encaixar, em metros da Godot, a partir da origem do lote. `anda` e o meio e `anda_meia` a meia medida do retangulo onde cabe o MEIO do bicho, virado para qualquer lado; `come` e onde ele para, olhando para `cocho`."""
    d = {'Galinheiro': dict(anda=gd((-.13, -.48, .03)), anda_meia=[.29, 0, .06], come=gd((.34, -.26, .03)), cocho=gd((.70, -.26, .17)), dorme=gd((-.36, .20, .34)), pronto=gd((-.36, .38, 1.85)), fumaca=gd((-.2, .4, 1.0)), rampa=gd((-.36, -.30, .04))),
         'Curral': dict(anda=gd((-.13, -.30, .03)), anda_meia=[.33, 0, .20], come=gd((.12, .02, .03)), cocho=gd((1.10, .02, .28)), dorme=gd((-.40, .66, .05)), pronto=gd((-.40, .74, 2.35)), fumaca=gd((0, .8, 1.4))),
         'Ovelheiro': dict(anda=gd((-.25, -.70, .03)), anda_meia=[.45, 0, .08], come=gd((.36, .02, .03)), cocho=gd((1.10, .02, .24)), dorme=gd((-.50, -.28, .03)), pronto=gd((-.50, .52, 1.95)), fumaca=gd((-.3, .6, 1.05))),
         'Tacho': dict(colher=gd((0, 0, CALDA)), fumaca=gd((0, .05, 1.15)), fogo=gd((0, -.72, .30)), pronto=gd((0, -.1, 1.75))),
         'Queijeira': dict(prensa=gd((0, .18, PRENSA_ALTA)), prensa_ate=gd((0, .18, PRENSA_ALTA - PRENSA_CURSO)), fumaca=gd((.1, .2, 1.55)), pronto=gd((0, 0, 2.55)), pingo=gd((0, -.545, .24))),
         'Tear': dict(pente=gd(no_tear(0, 1.12, .085)), pente_ate=gd(no_tear(0, .90, .085)), fumaca=gd(no_tear(0, 1.3)), pronto=gd((0, .3, 2.15)))}
    escrever_json(os.path.join(saida, 'criacao.json'), d); return d


def argumentos():
    a = sys.argv[1:]; saida = SAIDA
    if '--saida' in a: i = a.index('--saida'); saida = a[i + 1]; del a[i:i + 2]
    if (a or RASCUNHO) and saida == SAIDA: sys.exit('com nomes ou em rascunho, diga outra --saida: o arquivo do jogo tem que ter todas as pecas')
    os.makedirs(saida, exist_ok=True); return a or None, saida


def principal():
    quais, saida = argumentos(); comecar(); B.E.cores.update(CORES, vidro_claro='#CDEBF2'); g = glb.Glb(); escrever_pecas(g, PECAS, quais)
    for n, x in BICHOS.items(): escrever_poses(g, n, *x, quais=quais)
    g.salvar(os.path.join(saida, 'criacao.glb.tmp')); os.replace(os.path.join(saida, 'criacao.glb.tmp'), os.path.join(saida, 'criacao.glb')); pontos(saida)


if __name__ == '__main__': principal()
