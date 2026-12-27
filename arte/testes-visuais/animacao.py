"""Teste de animacao em massinha com cara de stop motion.

- 12 poses por segundo, chaves CONSTANTES (nada e suavizado entre as poses)
- a superficie de quem se mexe muda um pouco a cada pose, como massa remodelada
- marcas de dedo, troca de pecas do rosto, tremida leve e luz que oscila

Uso: python animacao.py [--rapido] [--poses 0,12,14] [--camera perto|jogo] [--saida PASTA] [--so-blend]
"""
import math, os, random, subprocess, sys, time
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import bpy
from mathutils import Euler, Matrix, Vector as V
import base as B, cena as C, pecas as P, gerar
from base import G, R

FPS, N = 12, 78
HEROI, GIRO = V((-1.2, -1.55, 0)), -40
FRENTE = V((math.sin(R(GIRO)), -math.cos(R(GIRO)), 0))
MONTE = HEROI + FRENTE * 1.02
VACA, GIRO_VACA = V((-3.75, -1.35, 0)), -22
RN = random.Random(5)


# ------------------------------------------------------------------ material vivo
def digitais(m, vivo):
    """Marcas de dedo em aneis; se 'vivo', a massa muda a cada pose."""
    nt = m.node_tree
    bp = next((n for n in nt.nodes if n.type == 'BUMP'), None)
    if not bp: return m
    nz = next(n for n in nt.nodes if n.type == 'TEX_NOISE' and abs(n.inputs['Scale'].default_value - 7) < .01)
    no, li = nt.nodes.new, nt.links.new
    tc = next(n for n in nt.nodes if n.type == 'TEX_COORD')
    vo = next((n for n in nt.nodes if n.type == 'TEX_VORONOI'), None)
    ja_tem = vo is not None               # copia de um material que ja recebeu as dedadas
    if not ja_tem: vo = no('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 3.1
    if vivo:
        for n in (nz, vo):
            dim = 'noise_dimensions' if n is nz else 'voronoi_dimensions'
            setattr(n, dim, '4D')
        d = nz.inputs['W'].driver_add('default_value').driver
        d.type = 'SCRIPTED'; d.expression = 'frame*0.09'          # massa mexida de leve
        d = vo.inputs['W'].driver_add('default_value').driver
        d.type = 'SCRIPTED'; d.expression = 'floor(frame/5)*0.35'  # dedadas novas a cada 5 poses
    if ja_tem: return m
    li(tc.outputs['Object'], vo.inputs['Vector'])
    def mt(op, a, b=None, c=None):
        n = no('ShaderNodeMath'); n.operation = op
        for i, v in enumerate((a, b, c)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: li(v, n.inputs[i])
        return n.outputs[0]
    dist = vo.outputs['Distance']
    anel = mt('SINE', mt('MULTIPLY', dist, 105))
    masc = mt('SMOOTH_MIN', mt('MAXIMUM', mt('MULTIPLY', mt('SUBTRACT', .3, dist), 6), 0), 1, .1)
    dedo = mt('MULTIPLY', mt('SUBTRACT', mt('MULTIPLY', anel, .11), .3), masc)
    soma = mt('ADD', nz.outputs[0], dedo)
    li(soma, bp.inputs['Height'])
    bp.inputs['Strength'].default_value = .42
    return m


_mat = B.mat
_vivos = {}


def mat_vivo(nome):
    if nome not in _vivos:
        m = _mat(nome).copy(); m.name = nome + '_vivo'
        _vivos[nome] = digitais(m, True)
    return _vivos[nome]


# ------------------------------------------------------------------ boneco articulado
def vazio(nome, pai=None, pos=(0, 0, 0)):
    o = bpy.data.objects.new(nome, None); o.empty_display_size = .12
    o.rotation_mode = 'XYZ'; o.location = pos; o.parent = pai
    B.COL.objects.link(o)
    return o


class Peca:
    """Tudo que for modelado dentro do 'with' fica preso na junta."""
    def __init__(s, junta, pivo=(0, 0, 0)): s.j, s.p = junta, V(pivo)
    def __enter__(s): s.antes = set(B.COL.objects); return s
    def __exit__(s, *a):
        s.objs = [o for o in B.COL.objects if o not in s.antes and o.type == 'MESH']
        for o in s.objs:
            o.parent = s.j; o.matrix_parent_inverse = Matrix.Translation(-s.p)


def tremer(objs, boil, forca=.016):
    tx = bpy.data.textures.get('massa') or bpy.data.textures.new('massa', 'CLOUDS')
    tx.noise_scale = .22
    for o in objs:
        md = o.modifiers.new('massa mexida', 'DISPLACE')
        md.texture = tx; md.texture_coords = 'OBJECT'; md.texture_coords_object = boil
        md.strength = forca; md.mid_level = .5


D = dict(L=.36, T=.5, C=.29, H=.42, a=.115)


def rosto_olhos(j, pz):
    """Pecas de troca: olho aberto, piscando e feliz; boca sorriso, aberta e 'o'."""
    H = D['H']; hz = pz + H * .86
    sup = lambda x, z, e=.01: V((H * x, -H * .95 * math.sqrt(max(0, 1 - x * x - z * z)) - e, hz + H * z * .98))
    pecas = {}
    def grupo(nome):
        e = vazio(nome, j); pecas[nome] = e; return e
    with Peca(grupo('olho_aberto'), (0, 0, 0)):
        o, b = G('olho'), G('branco', 'brilho')
        for s in (-1, 1):
            p = sup(s * .36, .02); o.bola(H * .135, p, (.74, .35, 1.25), irr=0)
            b.bola(H * .046, p + V((-H * .04, -H * .045, H * .07)), irr=0)
        o.fim(); b.fim()
    for nome, sinal in (('olho_pisca', -1), ('olho_feliz', 1)):
        with Peca(grupo(nome)):
            o = G('olho')
            for s in (-1, 1):
                pts = [sup(s * .36 + dx, .02 + sinal * (.075 - (dx / .15) ** 2 * .1)) for dx in (-.15, -.08, 0, .08, .15)]
                for u, v in zip(pts, pts[1:]): o.membro(u, v, H * .036)
            o.fim()
    with Peca(grupo('boca_sorriso')):
        o = G('olho', 'sorriso'); pts = [sup(x, z) for x, z in ((-.2, -.33), (-.11, -.395), (0, -.42), (.11, -.395), (.2, -.33))]
        for u, v in zip(pts, pts[1:]): o.membro(u, v, H * .024)
        o.fim()
    with Peca(grupo('boca_aberta')):
        o, l = G('boca', 'boca'), G('rosa', 'lingua')
        o.bola(H * .2, sup(0, -.42, -.012), (1.15, .3, .8), irr=0); l.bola(H * .12, sup(0, -.5, .012), (1, .3, .55), irr=0)
        o.fim(); l.fim()
    with Peca(grupo('boca_o')):
        o = G('boca', 'boca_o'); o.bola(H * .1, sup(0, -.4, -.005), (.9, .35, 1.15), irr=0); o.fim()
    return pecas


def heroi():
    L, T, C_, H, a = D['L'], D['T'], D['C'], D['H'], D['a']
    pz, hz = L + T, L + T + D['H'] * .86
    prof = (1, .82, 1)
    J = {'pos': vazio('HEROI', None, HEROI)}
    J['pos'].rotation_euler.z = R(GIRO)
    J['raiz'] = vazio('raiz', J['pos'])
    J['tronco'] = vazio('tronco', J['raiz'], (0, 0, L))
    J['cabeca'] = vazio('cabeca', J['tronco'], (0, 0, T))
    J['chapeu'] = vazio('chapeu', J['cabeca'], (0, 0, 0))
    objs = []
    with Peca(J['tronco'], (0, 0, L)) as p:
        jeans, camisa = G('jeans'), G('camisa')
        jeans.torno([(0, L - .06), (C_ * .86, L - .05), (C_ * 1.07, L + T * .2), (C_ * 1.05, L + T * .46), (0, L + T * .47)], esc=prof)
        jeans.caixa((C_ * 1.15, C_ * .16, T * .46), (0, -C_ * .82, L + T * .6), (-6, 0, 0), (.86, 1))
        for s in (-1, 1):
            jeans.membro((s * C_ * .48, -C_ * .8, L + T * .8), (s * C_ * .55, -C_ * .1, pz * 1.01), a * .28)
            jeans.membro((s * C_ * .55, -C_ * .1, pz * 1.01), (s * C_ * .4, C_ * .84, L + T * .45), a * .28)
        camisa.torno([(0, L + T * .3), (C_, L + T * .3), (C_, L + T * .6), (C_ * .88, L + T * .86), (C_ * .42, pz), (0, pz * 1.005)], esc=prof)
        jeans.fim(); camisa.fim()
        lenco = G('vermelho', 'lenco')
        lenco.torno([(C_ * .46, pz * .965), (C_ * .66, pz * .985), (C_ * .58, pz * 1.03), (C_ * .4, pz * 1.045)], esc=prof)
        lenco.cone(C_ * .3, .01, C_ * .55, (0, -C_ * .56, pz * .99), (165, 0, 0)); lenco.fim()
    objs += p.objs
    with Peca(J['cabeca'], (0, 0, pz)) as p:
        pele, cab = G('pele'), G('cabelo')
        pele.membro((0, 0, pz * .96), (0, 0, hz), a * .9); pele.bola(H, (0, 0, hz), (1, .95, .98), irr=0)
        for s in (-1, 1): pele.bola(H * .2, (s * H * .97, -.01, hz - H * .05), (.6, .9, 1.1))
        pele.bola(H * .13, (0, -H * .97, hz - H * .14)); pele.fim()
        cab.bola(H * 1.07, (0, H * .17, hz + H * .1), (1, .95, 1), irr=0)
        for x, z, r in ((-.62, .47, .33), (-.2, .56, .36), (.27, .55, .36), (.66, .44, .32)):
            cab.bola(H * r, (H * x, -H * (.78 - abs(x) * .42), hz + H * z), (1, .7, .85))
        for s in (-1, 1): cab.bola(H * .24, (s * H * .9, -H * .16, hz + H * .16), (.6, .9, 1.5))
        cab.fim()
        bl = G('bochecha')
        for s in (-1, 1): bl.bola(H * .13, (s * H * .6, -H * .74, hz - H * .2), (1, .4, .7), (0, 0, s * 35), irr=0)
        bl.fim()
    objs += p.objs
    J['sobr'] = vazio('sobrancelha', J['cabeca'])
    with Peca(J['sobr'], (0, 0, pz)):
        s_ = G('cabelo', 'sobrancelhas')
        for s in (-1, 1): s_.membro((s * H * .24, -H * .92, hz + H * .31), (s * H * .48, -H * .85, hz + H * .27), H * .034)
        s_.fim()
    rosto = vazio('rosto', J['cabeca'], (0, 0, -pz))
    J['rosto'] = rosto_olhos(rosto, pz)
    with Peca(J['chapeu'], (0, 0, pz)) as p:      # aba menor, para a enxada passar
        M = Matrix.Translation((0, H * .16, hz + H * .52)) @ Matrix.Rotation(R(-20), 4, 'X')
        pal, fx = G('palha'), G('vermelho', 'fita')
        pal.torno([(0, 0), (H, 0), (H * 1.38, -H * .03), (H * 1.55, H * .08), (H * 1.53, H * .15), (H * 1.35, H * .06), (H, H * .12), (0, H * .12)], M=M)
        pal.torno([(H * 1.02, H * .05), (H * .97, H * .52), (H * .8, H * .74), (H * .4, H * .8), (0, H * .76)], M=M); pal.fim()
        fx.torno([(H, H * .08), (H * 1.075, H * .1), (H * 1.05, H * .33), (H * .97, H * .34)], M=M); fx.fim()
    objs += p.objs
    # membros: cada peca vai de um ponto a outro e pode esticar, como massa
    def seg(nome, cor, l, r1, r2, extra=None):
        e = vazio(nome, J['raiz']); e.rotation_mode = 'QUATERNION'
        with Peca(e) as p:
            g = G(cor, nome); g.membro((0, 0, 0), (0, 0, l), r1, r2)
            if extra: extra(g, l)
            g.fim()
        objs.extend(p.objs); J[nome] = e; e['comp'] = l
    for s in 'ED':
        seg('braco' + s, 'camisa', .26, a * 1.02, a * .97)
        seg('ante' + s, 'pele', .27, a * .8, a * .72, lambda g, l: g.bola(a * 1.12, (0, 0, l)))
        seg('manga' + s, 'camisa', .09, a * .99, a * 1.0)
        seg('perna' + s, 'jeans', .24, a * 1.22, a * 1.1)
        e = vazio('pe' + s, J['raiz'])
        with Peca(e) as p:
            g = G('bota', 'bota' + s); g.bola(a * 1.35, (0, -a * .55, a), (1, 1.5, .85)); g.membro((0, 0, a), (0, 0, a * 2.0), a * 1.12, a * 1.18); g.fim()
        objs += p.objs; J['pe' + s] = e
    J['enxada'] = e = vazio('enxada', J['raiz']); e.rotation_mode = 'QUATERNION'
    with Peca(e) as p:
        c, f = G('madeira', 'cabo'), G('metal', 'lamina')
        c.membro((0, 0, -.27), (0, 0, .66), a * .36); f.caixa((a * 1.1, a * 1.0, a * .95), (0, 0, .6))
        f.caixa((a * 2.9, a * 2.6, a * .42), (0, -a * 1.5, .62), (-14, 0, 0)); c.fim(); f.fim()
    objs += p.objs
    return J, objs


def vaca():
    g, q = 1.18, .86
    cz, piv = 1.2, V((.62, 0, 1.0))
    J = {'pos': vazio('VACA', None, VACA)}; J['pos'].rotation_euler.z = R(GIRO_VACA)
    J['raiz'] = vazio('vaca_raiz', J['pos'])
    J['cabeca'] = vazio('vaca_cabeca', J['raiz'], piv); J['rabo'] = vazio('vaca_rabo', J['raiz'], (-.78, 0, 1.08))
    J['focinho'] = vazio('vaca_focinho', J['cabeca'], V((1.1, 0, cz - .1)) - piv)
    objs = []
    with Peca(J['raiz']) as p:
        c, e, u = G('vaca'), G('olho', 'cascos'), G('rosa', 'ubere')
        c.bola(1, (0, 0, .86), (.82, .46, .46), quad=q)
        for x in (-.5, .48):
            for y in (-.24, .24): c.membro((x, y, .62), (x, y, .16), .135, .1); e.cone(.12, .105, .15, (x, y, 0))
        c.bola(.29 * g, (.62, 0, 1.0)); c.fim(fundir=.045); e.fim(); u.bola(.2, (-.28, 0, .5), (1.1, .9, .7)); u.fim()
    objs += p.objs
    with Peca(J['cabeca'], piv) as p:
        c = G('vaca', 'cabeca'); c.membro((.64, 0, 1.02), (.88, 0, cz), .26 * g, .22 * g); c.bola(.3 * g, (.98, 0, cz), (1, .88, .95), quad=q); c.fim(fundir=.045)
        o, h = G('vaca2', 'orelhas'), G('chifre')
        for s in (-1, 1):
            o.bola(.15 * g, (.9, s * .36 * g, cz + .1 * g), (.5, 1.1, .5), (s * -18, 0, 0))
            h.membro((.93, s * .15 * g, cz + .22 * g), (.95, s * .24 * g, cz + .42 * g), .055 * g, .02)
        o.fim(); h.fim()
        M = Matrix.Translation((.73, 0, 1.08)) @ Matrix.Rotation(R(52), 4, 'Y')
        co, si = G('vermelho', 'coleira'), G('ouro', 'sino')
        co.torno([(.25 * g, -.05), (.3 * g, -.03), (.3 * g, .04), (.25 * g, .05)], M=M); co.fim()
        si.torno([(0, 0), (.1, 0), (.075, .11), (.03, .15), (0, .15)], pos=(.93, 0, .7)); si.fim()
    objs += p.objs
    with Peca(J['focinho'], (1.1, 0, cz - .1)) as p:
        r, n = G('rosa', 'focinho'), G('olho', 'narinas')
        r.bola(.215 * g, (.98 + .23 * g, 0, cz - .1 * g), (.72, 1.12, .78), quad=q); r.fim()
        for s in (-1, 1): n.bola(.028 * g, (.98 + .38 * g, s * .09 * g, cz - .05 * g), irr=0)
        n.fim()
    objs += p.objs
    with Peca(J['rabo'], (-.78, 0, 1.08)) as p:
        c, o = G('vaca', 'rabo'), G('olho', 'tufo_rabo')
        c.membro((-.74, 0, 1.08), (-.9, 0, .64), .042); o.bola(.085, (-.91, 0, .57), (1, 1, 1.5)); c.fim(); o.fim()
    objs += p.objs
    J['olhos'] = {}
    for nome in ('aberto', 'pisca'):
        J['olhos'][nome] = e = vazio('vaca_olho_' + nome, J['cabeca'], -piv)
        with Peca(e):
            o, b = G('olho'), G('branco', 'brilho')
            for s in (-1, 1):
                p0 = V((.98 + .17 * g, s * .2 * g, cz + .08 * g))
                if nome == 'aberto':
                    o.bola(.06 * g, p0, (.8, .7, 1.25), irr=0); b.bola(.021 * g, p0 + V((.03, s * .028, .04)) * g, irr=0)
                else: o.membro(p0 + V((-.055, s * .016, .0)), p0 + V((.05, s * -.012, -.01)), .022)
            o.fim()
            if nome == 'aberto': b.fim()
            else: b.bm.free()
    return J, objs


def monte():
    """Terra, broto, abobora e torroes."""
    J = {'pos': vazio('MONTE', None, MONTE)}
    objs = []
    J['terra'] = vazio('terra', J['pos'])
    with Peca(J['terra']) as p:
        t = G('terra', 'monte'); t.bola(1, (0, 0, 0), (.56, .47, .13), irr=.0)
        for i in range(9): t.bola(B.RNG.uniform(.06, .1), (.44 * math.cos(i * .7), .36 * math.sin(i * .7), .05))
        t.fim(fundir=.03)
        s = G('terra2', 'graos')
        for i in range(9): s.bola(.035, (B.RNG.uniform(-.35, .35), B.RNG.uniform(-.3, .3), .12), (1.2, 1, .7))
        s.fim()
    objs += p.objs
    J['broto'] = vazio('broto', J['pos'], (0, 0, .09))
    with Peca(J['broto']) as p:
        c = G('verde_claro', 'broto'); c.membro((0, 0, -.05), (.01, 0, .16), .032, .026)
        for s in (-1, 1): c.bola(.095, (s * .085, 0, .2), (1.15, .75, .38), (0, s * -28, 0))
        c.fim()
    objs += p.objs
    J['abobora'] = vazio('abobora', J['pos'], (0, 0, .07))
    with Peca(J['abobora']) as p: P.abobora()
    objs += p.objs
    J['torroes'] = []
    for i in range(9):
        e = vazio(f'torrao{i}', J['pos']); r = B.RNG.uniform(.035, .065)
        with Peca(e): b = G('terra2' if i % 3 else 'terra', f'torrao{i}'); b.bola(r, (0, 0, 0), (1, .8, .9), irr=.12); b.fim()
        J['torroes'].append(e)
    return J, objs


# ------------------------------------------------------------------ atuacao
def canal(*ch):
    """(pose, valor) -> funcao; entre chaves a massa acelera e freia. Um 3o item 'seco' pula direto."""
    ch = [(c[0], V(c[1]) if isinstance(c[1], tuple) else c[1], len(c) > 2) for c in ch]
    def f(t):
        if t <= ch[0][0]: return ch[0][1]
        for (t0, a, _), (t1, b, seco) in zip(ch, ch[1:]):
            if t < t1:
                if seco: return a
                u = (t - t0) / (t1 - t0); u = u * u * (3 - 2 * u)
                return a + (b - a) * u
        return ch[-1][1]
    return f


# maos em coordenadas do heroi: (lado, frente, altura)
IDLE_E, IDLE_D = (.6, .12, .5), (-.47, .1, .44)
ALTO, BATE = (.62, -.08, 1.0), (.29, .49, .47)
FESTA_E, FESTA_D = (.66, .06, 1.12), (-.62, .08, 1.14)
A = dict(
    mao_e=canal((0, IDLE_E), (8, IDLE_E), (13, ALTO), (14, ALTO), (15, (.46, .45, .85)), (16, BATE), (18, BATE), (22, ALTO), (24, (.6, -.12, 1.03)), (25, (.46, .45, .85)), (26, BATE), (28, BATE), (32, IDLE_E), (47, IDLE_E), (49, FESTA_E), (60, FESTA_E), (65, IDLE_E)),
    mao_d=canal((0, IDLE_D), (8, IDLE_D), (13, (-.42, .38, .74)), (15, (-.5, .1, .62)), (16, (-.52, -.26, .62)), (18, (-.5, -.2, .56)), (22, (-.42, .38, .76)), (24, (-.42, .4, .78)), (26, (-.52, -.28, .64)), (28, (-.5, -.2, .56)), (32, (-.34, .3, .52)), (38, (-.32, .32, .6)), (47, (-.3, .34, .66)), (49, FESTA_D), (60, FESTA_D), (65, IDLE_D)),
    alfa=canal((0, 102.), (8, 102.), (13, 122.), (14, 126.), (15, 45.), (16, -38.), (18, -34.), (22, 122.), (24, 130.), (25, 45.), (26, -40.), (28, -36.), (32, 102.), (47, 102.), (49, 96.), (60, 92.), (65, 102.)),
    guin=canal((0, 62.), (8, 62.), (13, 12.), (14, 0.), (16, -29.), (18, -29.), (22, 0.), (24, 0.), (26, -29.), (28, -29.), (32, 62.), (47, 62.), (49, 40.), (60, 40.), (65, 62.)),
    incl=canal((0, 0.), (8, 0.), (13, -9.), (14, -11.), (15, 10.), (16, 23.), (18, 19.), (22, -9.), (24, -12.), (26, 25.), (28, 20.), (32, 5.), (38, 10.), (45, 12.), (47, -5.), (60, -3.), (65, 0.)),
    quadril=canal((0, 0.), (8, 0.), (12, -.035), (14, .02), (16, -.07), (18, -.055), (22, .0), (24, .02), (26, -.08), (28, -.06), (32, 0.), (45, -.01), (47, -.06), (48, -.09), (49, .02), (53, -.09), (54, .02), (59, -.08), (61, -.02), (63, 0.)),
    pulo=canal((0, 0.), (48, 0.), (49, .14), (50, .25), (51, .24), (52, .1), (53, 0.), (54, .11), (55, .2), (56, .2), (57, .1), (58, 0.)),
    achata=canal((0, 1.), (12, .97), (14, 1.05), (16, .92), (18, .98), (20, 1.), (24, 1.05), (26, .91), (28, .98), (30, 1.), (46, 1.), (48, .86), (49, 1.1), (51, 1.02), (53, .87), (54, 1.09), (56, 1.02), (58, .88), (60, 1.03), (62, 1.)),
    cab_x=canal((0, 0.), (8, 3.), (13, -6.), (16, 12.), (18, 9.), (22, -5.), (26, 13.), (28, 10.), (32, 13.), (38, 15.), (44, 9.), (47, -7.), (60, -9.), (65, 0.)),
    cab_z=canal((0, 14.), (4, 14.), (8, 0.), (47, 0.), (50, 10.), (56, 22.), (62, 22.), (68, 14.)),
    cab_y=canal((0, 0.), (32, 0.), (36, 8.), (42, -7.), (47, 0.), (50, 9.), (54, -9.), (58, 7.), (62, 0.)),
    chapeu=canal((0, 0.), (15, 0.), (16, -.01), (17, .05), (18, 0.), (26, 0.), (27, .055), (28, 0.), (48, -.01), (50, .06), (52, .15), (53, .1), (54, 0.), (56, .06), (57, .12), (58, .07), (59, 0.)),
    sobr=canal((0, 0.), (12, -.015), (28, -.015), (33, .045), (46, .05), (60, .035), (65, 0.)),
    broto=canal((0, 0.), (33, 0.), (34, .45), (35, 1.2), (36, .9), (37, 1.), (39, 1.05), (40, 0., 1)),
    abob=canal((0, 0.), (40, 0.), (41, .4), (42, .56), (43, .5), (44, .74), (45, .95), (46, 1.3), (47, 1.62), (48, 1.4), (49, 1.5), (68, 1.5), (72, .4), (73, 0.)),
    abob_z=canal((0, 0.), (62, 0.), (64, 0.), (67, .75), (69, 1.0), (72, 1.42), (73, 1.5)),
    abob_a=canal((0, 1.), (41, .8), (42, 1.2), (43, .9), (44, 1.15), (45, .92), (46, 1.22), (47, .8), (48, 1.12), (49, .96), (50, 1.), (52, 1.), (53, .9), (55, 1.), (58, .92), (60, 1.), (63, .72), (64, .7), (65, 1.25), (68, 1.05), (72, 1.)),
    abob_g=canal((0, 0.), (64, 0.), (73, 420.)),
    terra=canal((0, .7), (15, .7), (16, .5), (17, 1.), (25, .95), (26, .7), (27, 1.25), (33, 1.2), (34, 1.4), (36, 1.25), (46, 1.3), (47, 1.1), (64, 1.1), (65, 1.3), (68, 1.), (76, .7)),
    v_cab=canal((0, 12.), (6, 16.), (14, 12.), (16, -4.), (20, 6.), (26, -6.), (30, 8.), (35, 12.), (40, 14.), (46, 6.), (47, -12.), (52, -8.), (58, 4.), (64, 4.), (69, -20.), (73, -18.), (77, 12.)),
    v_vira=canal((0, 10.), (14, 10.), (17, 2.), (30, 0.), (60, 0.), (77, 10.)),
    v_achata=canal((0, 1.), (15, 1.), (16, 1.03), (18, 1.), (26, 1.04), (28, 1.), (46, 1.), (47, .94), (48, 1.07), (50, 1.), (53, .97), (54, 1.03), (56, 1.)),
    v_pulo=canal((0, 0.), (47, 0.), (48, .07), (49, .1), (50, .04), (51, 0.)),
)
PISCA, V_PISCA = {5, 6, 34, 71, 72}, {3, 16, 17, 26, 27, 41, 60, 61}


def olhos_boca(f):
    olho = 'olho_feliz' if 49 <= f <= 62 else 'olho_pisca' if f in PISCA or f in (16, 26) else 'olho_aberto'
    boca = 'boca_o' if f in (13, 14, 23, 24) or 35 <= f <= 46 else 'boca_aberta' if 47 <= f <= 63 else 'boca_sorriso'
    return olho, boca


def braco(o, m, l1, l2, polo):
    """IK de dois segmentos; se faltar comprimento, a massa estica."""
    d = m - o; dist = max(d.length, 1e-4)
    k = max(1, dist / ((l1 + l2) * .985)); l1, l2 = l1 * k, l2 * k
    x = (dist * dist + l1 * l1 - l2 * l2) / (2 * dist)
    h = math.sqrt(max(0, l1 * l1 - x * x)); u = d / dist
    p = polo - u * polo.dot(u)
    return o + u * x + p.normalized() * h


def animar(H, Vc, M, boil, sol):
    L, T, C_, a = D['L'], D['T'], D['C'], D['a']
    def ch(o, f, loc=None, rot=None, esc=None):
        if loc is not None: o.location = loc; o.keyframe_insert('location', frame=f)
        if rot is not None:
            if o.rotation_mode == 'QUATERNION': o.rotation_quaternion = rot; o.keyframe_insert('rotation_quaternion', frame=f)
            else: o.rotation_euler = rot; o.keyframe_insert('rotation_euler', frame=f)
        if esc is not None: o.scale = (esc,) * 3 if isinstance(esc, (int, float)) else esc; o.keyframe_insert('scale', frame=f)
    def entre(o, f, p, q):
        d = q - p; e = d.length / o['comp']; w = 1 / math.sqrt(max(.5, e))
        ch(o, f, p, V((0, 0, 1)).rotation_difference(d), (w, w, e))
    def liga(o, f, sim): ch(o, f, esc=1. if sim else .0001)
    tr = lambda k: V([RN.uniform(-k, k) for _ in range(3)])     # imprecisao da mao do animador
    energia = sol.data.energy
    torr = [(RN.uniform(0, 6.28), RN.uniform(.045, .085), RN.uniform(.15, .25)) for _ in M['torroes']]
    for f in range(N):
        v = {k: c(f) for k, c in A.items()}
        resp = .012 * math.sin(f / 78 * 2 * math.pi * 5)
        sz = v['achata'] + resp; sx = 1 / math.sqrt(sz)
        ch(H['raiz'], f, V((0, 0, v['pulo'])) + tr(.0025), None, (sx, sx, sz))
        hip = V((0, 0, L + v['quadril']))
        rt = Euler((R(v['incl'] + RN.uniform(-.7, .7)), R(RN.uniform(-.6, .6)), R(min(0, v['guin']) * .35)))
        ch(H['tronco'], f, hip, rt)
        ch(H['cabeca'], f, V((0, 0, T)), Euler((R(v['cab_x'] - v['incl'] * .45), R(v['cab_y'] + RN.uniform(-.8, .8)), R(v['cab_z'] + RN.uniform(-.8, .8)))))
        ch(H['chapeu'], f, V((0, 0, v['chapeu'])), Euler((R(-v['chapeu'] * 50), R(RN.uniform(-1, 1)), 0)))
        ch(H['sobr'], f, V((0, 0, v['sobr'])))
        ol, bo = olhos_boca(f)
        for n, o in H['rosto'].items(): liga(o, f, n in (ol, bo))
        Mt = Matrix.Translation(hip) @ rt.to_matrix().to_4x4()
        for s, lado, mao in ((1, 'E', v['mao_e']), (-1, 'D', v['mao_d'])):
            o = Mt @ V((s * C_ * .84, 0, T * .84)); m = V((mao[0], -mao[1], mao[2])) + tr(.004)
            c = braco(o, m, .26, .27, V((s * .7, .45, -.6)))
            entre(H['braco' + lado], f, o, c); entre(H['ante' + lado], f, c, m); entre(H['manga' + lado], f, c, c.lerp(m, .3))
            if s > 0:
                q = Euler((0, 0, R(v['guin']))).to_quaternion() @ Euler((R(90 - v['alfa']), 0, 0)).to_quaternion()
                ch(H['enxada'], f, m, q)
            ar = v['pulo'] > .05
            pe = V((s * .16, .03 if ar else 0, 0)); entre(H['perna' + lado], f, Mt @ V((s * .14, 0, .02)), pe + V((0, 0, a * 1.7)))
            ch(H['pe' + lado], f, pe, Euler((R(-16 if ar else 0), 0, R(s * 10))))
        # vaca
        e = v['v_achata'] - resp * .7
        ch(Vc['raiz'], f, V((0, 0, v['v_pulo'])) + tr(.002), None, (1 / math.sqrt(e), 1 / math.sqrt(e), e))
        ch(Vc['cabeca'], f, None, Euler((R(RN.uniform(-1, 1)), R(v['v_cab'] + RN.uniform(-.7, .7)), R(v['v_vira']))))
        ch(Vc['rabo'], f, None, Euler((R(26 * math.sin(f / 78 * 2 * math.pi * 6)), 0, 0)))
        mast = f < 14 or 28 < f < 45 or f > 60
        k = (f // 2) % 4
        ch(Vc['focinho'], f, V((1.1 - .62, (.028, 0, -.028, 0)[k] if mast else 0, .1)), None, (1, 1, (1, 1.07, 1, .93)[k] if mast else 1))
        for n, o in Vc['olhos'].items(): liga(o, f, (n == 'pisca') == (f in V_PISCA))
        # terra, broto, abobora
        ch(M['terra'], f, None, None, (1 + (v['terra'] - 1) * -.12, 1, v['terra']))
        ch(M['broto'], f, None, Euler((0, R(8 * math.sin(f * 1.9)), 0)), max(v['broto'], .0001))
        s, aa = max(v['abob'], .0001), v['abob_a']
        ch(M['abobora'], f, V((0, 0, .07 + v['abob_z'])), Euler((0, 0, R(v['abob_g'] + 20))), (s / math.sqrt(aa), s / math.sqrt(aa), s * aa))
        for i, (o, (ang, vh, vz)) in enumerate(zip(M['torroes'], torr)):
            ini = next((k for k in (47, 26, 16) if 0 <= f - k <= 7), None)
            if ini is None: ch(o, f, V((0, 0, -.2)), None, .0001); continue
            t = f - ini; z = .12 + vz * t - .036 * t * t
            ch(o, f, V((math.cos(ang) * vh * (t + 1), math.sin(ang) * vh * (t + 1), max(.03, z))), Euler((t * 1.1, t * .7, 0)), 1. if t < 6 else .7)
        ch(boil, f, V((f * .37 % 3, f * .53 % 3, f * .71 % 3)))
        sol.data.energy = energia * RN.uniform(.975, 1.025); sol.data.keyframe_insert('energy', frame=f)
    # mato perto da acao: de vez em quando o animador esbarra
    for o in bpy.context.scene.collection.objects:
        if o.instance_type == 'COLLECTION' and o.name.split('.')[0] in ('Tufo', 'Flor branco', 'Flor flor', 'Flor amarelo') and (o.location - HEROI).length < 3.2:
            z = o.rotation_euler.z
            for f in range(0, N, RN.choice((3, 4, 5, 7))):
                o.rotation_euler = (R(RN.uniform(-5, 5)), R(RN.uniform(-5, 5)), z + R(RN.uniform(-5, 5))); o.keyframe_insert('rotation_euler', frame=f)
    for ac in bpy.data.actions:
        for camada in ac.layers:
            for faixa in camada.strips:
                for cb in faixa.channelbags:
                    for fc in cb.fcurves:
                        for k in fc.keyframe_points: k.interpolation = 'CONSTANT'


# ------------------------------------------------------------------ montagem
def montar():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    e = gerar.ESTILOS['4_massinha']; e.mats = {}
    B.usar(e)
    P.personagem = P.vaca = lambda: None
    C.HEROI, C.VACA = HEROI[:2], VACA[:2]
    C.CERCA = [c for c in C.CERCA if c[1] > 0]; C.POSTES = C.POSTES[1:]
    velho = C.livre
    C.livre = lambda x, y, m=.25: velho(x, y, m) and math.hypot(x - MONTE.x, y - MONTE.y) > .75 and math.hypot(x - HEROI.x, y - HEROI.y) > .6
    C.montar()
    for m in list(e.mats.values()): digitais(m, False)
    s, c, vt, look = gerar.LUZ['massinha']
    C.sol(3.0, s[1], 9, alt=42); C.ceu(*c)
    sc = bpy.context.scene
    B.mat = mat_vivo
    B.COL = bpy.data.collections.new('ANIMADOS'); sc.collection.children.link(B.COL)
    boil = vazio('massa mexida')
    H, o1 = heroi(); Vc, o2 = vaca(); M, o3 = monte()
    tremer(o1 + o2 + o3, boil)
    animar(H, Vc, M, boil, bpy.data.objects['Sol'])
    bpy.context.view_layer.layer_collection.children['ASSETS'].exclude = True
    perto = C.camera('Camera de perto', (-2.2, -1.7, .98), 19, 11, 5.15, giro=2)
    jogo = C.camera('Camera do jogo', (-1.6, -.9, .4), 43, 30, 8.6)
    for cam, f in ((jogo, .16), (perto, .85)):
        eixo = cam.rotation_euler.to_matrix() @ V((0, 0, -1))
        cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = f
        cam.data.dof.focus_distance = (HEROI + FRENTE * .45 + V((0, 0, .8)) - cam.location).dot(eixo)
    sc.frame_start, sc.frame_end, sc.render.fps = 0, N - 1, FPS
    sc.render.engine = 'CYCLES'
    cy = sc.cycles; cy.device = 'CPU'; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .1
    cy.use_denoising = True; cy.max_bounces = 3; cy.diffuse_bounces = 1; cy.glossy_bounces = 2; cy.transmission_bounces = 0
    cy.use_fast_gi = True
    for m in bpy.data.materials:           # sem luz por dentro da massa: textura mais visivel e metade do tempo
        for n in (m.node_tree.nodes if m.node_tree else ()):
            if n.type == 'BSDF_PRINCIPLED': n.inputs['Subsurface Weight'].default_value = 0
    cy.caustics_reflective = cy.caustics_refractive = False
    sc.render.use_persistent_data = True
    sc.view_settings.view_transform = vt
    try: sc.view_settings.look = look
    except TypeError: pass
    sc.render.resolution_x, sc.render.resolution_y = 1280, 720
    return {'perto': perto, 'jogo': jogo}


def main():
    a = sys.argv[1:]
    op = lambda n, d: a[a.index(n) + 1] if n in a else d
    saida = op('--saida', os.path.join(AQUI, 'quadros')); os.makedirs(saida, exist_ok=True)
    cams = montar(); sc = bpy.context.scene
    sc.camera = cams[op('--camera', 'perto')]
    sc.cycles.samples = int(op('--amostras', 5 if '--rapido' in a else 16))
    if '--rapido' in a: sc.render.resolution_percentage = 35
    if '--blend' in a or '--so-blend' in a:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(AQUI, 'blend', 'animacao_massinha.blend'), compress=True)
    if '--so-blend' in a: return
    poses = op('--poses', None)
    if poses and ':' in poses: x = [int(p) if p else None for p in poses.split(':')]; poses = range(N)[slice(*x)]
    else: poses = [int(p) for p in poses.split(',')] if poses else range(N)
    for f in poses:
        t = time.time(); sc.frame_set(f)
        sc.render.filepath = os.path.join(saida, f'{op("--camera", "perto")}_{f:03d}.png')
        bpy.ops.render.render(write_still=True)
        print(f'== pose {f}: {time.time() - t:.1f}s', flush=True)


if __name__ == '__main__': main()
