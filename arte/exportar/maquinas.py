"""Pecas dos Marcos 2 a 4 (maquinas.glb e maquinas.json): maquinas, esteira, itens, defesa, marcas do ataque e decoracao.

Frente de tudo = -Y do Blender = +Z da Godot, virada para a camera. Origem no meio do quadrado (ou do bloco 2x2), no chao.
Uso: python maquinas.py [--saida PASTA] [Nome Nome*]      (com nomes, gera so essas pecas: use outra pasta)
"""
import json, os, sys
import numpy as np
from massa import *
import massa, glb
from fazenda import por_malha, soltar, almofada, rn3, G_, CORES as CORES_FAZENDA, AVISO
from inimigos import fraturar, pedrinha, mrot, mtr, mesc, em

CORES = dict(CORES_FAZENDA, azul_escuro='#356FA6', fuba='#F7C93B', fuba2='#FFDD6B', saco='#E3C08A', saco2='#B98B52', barro='#D08C5C', barro2='#B06E45', carvao='#2E1C1A', brasa='#FF8A2B', chama='#FFD36B',
             broa='#D8913A', broa2='#F6DFA6', doce='#F08A24', tampa='#4A8CC9', liquido='#58B368', liquido2='#EE7FA8', liquido3='#8E6BC4', liquido4='#49B9C9', borracha='#4B4753', risco_claro='#F6E3B4',
             rachadura='#41261F', miolo='#6B4136', pedra_ponta='#8E9AA6', pedra_ponta2='#B7C1CB', olha='#8C8B4C', olha2='#B99B54', fumaca='#CFC7BE', chapeu='#CF4A3D', barba='#F4F1EA', pele_anao='#EDB287',
             palha_clara='#F3DB93', juta='#E9C58F', remendo='#F3B93F', petala='#EE7FA8', vaso='#C97A4E', vaso2='#DA9068', marca='#FBF7EE')


def cor(n): return np.array(B.rgb(B.E.cores[n])[:3])
def polar(r, az, z=0.): return (r * math.cos(R(az)), r * math.sin(R(az)), z)      # az 270 = frente
def lista(ob): return REG[ob.name]


def secar(ob, k=.35, para='seca'):
    """Puxa a cor para a da massa seca: maquina rachada esta perdendo a agua."""
    for p in lista(ob): p.cor = p.cor * (1 - k) + cor(para) * k


def quebrar(ob, sementes, abre=.03, gira=2.5, fora=(), qual=0, miolo='miolo'):
    """Parte um pedaco em cacos e afasta um do outro: a fenda e de verdade. `fora` = {caco: matriz de onde ele caiu} (None some)."""
    ps = lista(ob); p = ps[qual]; meio = p.v.mean(0); g = random.Random(5); novos = []
    for c in fraturar(p, sementes, miolo, .012):
        m = c.v.mean(0); d = uni((m - meio) * (1, 1, .4)); M = mtr(*(d * abre)) @ em(m, mrot(*[g.uniform(-gira, gira) for _ in range(3)]))
        if c.i in fora:
            if fora[c.i] is None: continue
            M = fora[c.i] @ mtr(*-m)
        c = c.mover(M); novos.append(c)
    REG[ob.name] = ps[:qual] + novos + ps[qual + 1:]


def trinca(pontos, larg, cor_='rachadura', nome='trinca'):
    """Risco chato que afina nas pontas, por cima de uma superficie. pontos = [(ponto, normal)]."""
    ps = [V(p) for p, _ in pontos]; ns = [V(n).normalized() for _, n in pontos]; v, t = [], []; n = len(ps)
    for i, p in enumerate(ps):
        d = (ps[min(i + 1, n - 1)] - ps[max(i - 1, 0)]).normalized(); l = d.cross(ns[i]).normalized(); w = larg / 2 * (.12 if i in (0, n - 1) else 1 - .5 * abs(2 * i / (n - 1) - 1)); q = p + ns[i] * .006; v += [q + l * w, q - l * w]
    for i in range(n - 1): a = 2 * i; t += [(a, a + 1, a + 3), (a, a + 3, a + 2)]
    f = np.array(v[1]) - np.array(v[0]); s = np.cross(f, np.array(v[2]) - np.array(v[0])) @ np.array(ns[0])
    soltar([por_malha([tuple(x) for x in v], t if s > 0 else [x[::-1] for x in t], cor_, nome)], nome)


# ------------------------------------------------------------------ moinho
EIXO_MOINHO = (0, -.68, 1.50)


def moinho(rachado=False):
    """Moinho de vento gordinho: milho entra de um lado, fuba sai do outro."""
    seco = lambda ob, k=.30: secar(ob, k) if rachado else None
    b = G_('pedra', 'base'); b.torno([(0, 0), (.78, 0), (.78, .11), (.71, .20), (0, .20)], segs=14); seco(b.fim())
    c = G_('azul', 'corpo'); c.torno([(0, .16), (.64, .16), (.585, .55), (.50, 1.05), (.43, 1.52), (0, 1.52)], segs=14); ob = c.fim()
    if rachado:
        secar(ob, .22); S = [(.34, -.36, .52), (-.36, -.30, .42), (.05, -.40, 1.02), (.36, -.12, 1.28), (-.30, -.10, 1.24), (0, .40, .8)]
        quebrar(ob, S, .035, 2.0, {3: mtr(.66, -.52, .16) @ mrot(72, 24, 40) @ mesc(.55)}); oc = G_('carvao', 'oco'); oc.torno([(0, .2), (.50, .2), (.32, 1.50), (0, 1.5)], segs=8); oc.fim()
    m = G_('madeira', 'ripas')
    for a in (22, 158, 205, 335) if not rachado else (158, 205): m.membro(polar(.635, a, .18), polar(.445, a, 1.50), .042, .036, segs=5)
    m.torno([(.40, 1.40), (.49, 1.41), (.49, 1.50), (.40, 1.51)], segs=14); seco(m.fim())
    t = G_('madeira2', 'telhado'); M = Matrix.Translation((.05, -.02, -.02)) @ Matrix.Rotation(R(7), 4, 'Y') if rachado else Matrix()
    for r0, r1, z0, z1 in ((.60, .50, 1.47, 1.70), (.49, .34, 1.66, 1.89), (.335, .10, 1.85, 2.08)): t.torno([(0, z0), (r0, z0), (r1, z1), (0, z1)], segs=14, M=M)
    ob = t.fim(); seco(ob)
    if rachado:
        for q in (1, 0): Z = (1.58, 1.77)[q]; quebrar(ob, [(*polar((.42, .30)[q], a)[:2], Z) for a in (318, 30, 110, 190, 255)] + [(0, 0, Z)], .012, 2.5, {0: None}, q)
    p = G_('azul', 'pontinha'); p.bola(.085, (0, 0, 2.10), M=M, irr=0); p.fim()
    e = G_('madeira', 'eixo'); e.membro((0, -.30, 1.5), (0, -.62, 1.5), .085, .075, segs=8); e.fim()
    d = G_('madeira2', 'porta'); d.caixa((.32, .07, .46), (0, -.615, .42), (-7, 0, 0)); d.fim(); mc = G_('ouro', 'macaneta'); mc.bola(.032, (.09, -.665, .42), irr=0); mc.fim()
    a = Matrix.Rotation(R(48), 4, 'Z'); cx = G_('creme', 'caixilho'); cx.caixa((.25, .06, .29), (0, -.505, 1.02), (-9, 0, 0), M=a); cx.fim()
    j = G_('vidro' if not rachado else 'carvao', 'janela'); j.caixa((.16, .05, .20), (0, -.535, 1.02), (-9, 0, 0), M=a); j.fim(bevel=.01)
    # milho que entra
    k = G_('tabua', 'caixa_milho'); X = (-.56, -.63)
    for s in (-1, 1): k.caixa((.46, .05, .20), (X[0], X[1] + s * .155, .12)); k.caixa((.05, .30, .20), (X[0] + s * .205, X[1], .12))
    k.caixa((.40, .28, .04), (X[0], X[1], .10)); k.fim(bevel=.02)
    es, pa = G_('amarelo', 'espigas'), G_('folha_milho', 'palhas')
    for x, y, g, i in ((-.13, -.04, -20, -20), (.0, .05, 6, -34), (.13, -.03, 24, -16)):
        w = V((math.sin(R(g)), math.sin(R(i)), 1)).normalized(); o = V((X[0] + x, X[1] + y, .16)); es.membro(o, o + w * .19, .068, .040, segs=6); pa.membro(o - w * .02, o + w * .07, .080, .076, segs=6)
    es.fim(); pa.fim()
    # fuba que sai
    q = (.50, -.66); tn = G_('tabua2', 'tina'); tn.torno([(0, .0), (.19, .0), (.235, .20), (.185, .21), (.16, .12), (0, .12)], pos=(*q, 0), segs=10); tn.fim(bevel=.015)
    if not rachado:
        f = G_('fuba', 'fuba'); f.bola(.185, (*q, .20), (1, 1, .62), irr=.02); f.membro((.33, -.50, .50), (.46, -.62, .25), .045, .06, segs=6); f.fim()
    bi = G_('azul_escuro', 'bica'); bi.membro((.18, -.36, .66), (.36, -.53, .51), .085, .070, segs=8); bi.fim()
    if rachado:
        remendo((-.19, -.525, .80), 250, -20, .30); r = [uv(pedrinha(x, y, 'azul' if i % 2 else 'madeira2', i)) for i, (x, y) in enumerate(((.055, (.30, -.78, .03)), (.045, (.08, -.80, .025)), (.06, (.84, -.30, .04)), (.04, (.80, -.10, .03))))]; [setattr(z, 'cor', z.cor * .7 + cor('seca') * .3) for z in r]; soltar(r, 'cacos')


def uv(p): return p


def remendo(pos, az, tomba, t):
    """Placa de massa seca colada em X, com dois pregos: conserto de emergencia que nao segurou."""
    M = Matrix.Translation(pos) @ Matrix.Rotation(R(az - 270), 4, 'Z') @ Matrix.Rotation(R(-8), 4, 'X') @ Matrix.Rotation(R(tomba), 4, 'Y'); g = G_('seca', 'remendo')
    g.caixa((t * 1.25, .045, t * .38), (0, 0, 0), (0, 32, 0), M=M); g.caixa((t * 1.25, .05, t * .38), (0, -.012, 0), (0, -32, 0), M=M); g.fim(bevel=.02)
    n = G_('metal2', 'pregos')
    for x, z in ((-.42, .24), (.42, -.24), (.42, .24), (-.42, -.24)): n.bola(.022, (x * t, -.032, z * t), (1, .6, 1), M=M, irr=0)
    n.fim()


def moinho_pas():
    """Quatro pas de ripa e pano. Eixo na origem, giram no plano da tela (Z da Godot)."""
    m, p = G_('madeira', 'ripas'), G_('creme', 'pano')
    for k in range(4):
        M = Matrix.Rotation(R(90 * k + 20), 4, 'Y'); L = M @ Matrix.Rotation(R(-10), 4, 'Z')
        m.membro((0, 0, 0), (0, 0, .85), .040, .030, segs=5, M=M); p.caixa((.32, .036, .60), (.175, .006, .505), M=L)
        for z in (.30, .505, .71): m.membro((0, -.02, z), (.350, -.02, z), .019, segs=4, M=L)
    p.fim(bevel=.012); m.fim(); c = G_('azul', 'cubo'); c.cone(.125, .10, .10, (0, .03, 0), (90, 0, 0), segs=10); c.fim(bevel=.02); o = G_('ouro', 'pino'); o.bola(.062, (0, -.085, 0), (1, .8, 1), irr=0); o.fim()


# ------------------------------------------------------------------ forno
DOMO = dict(c=(0, .12, .46), r=(.72, .66, .70))      # meia bola de barro


def no_domo(x, z, fora=0.):
    """Ponto e normal da frente do domo na coluna x, altura z."""
    c, r = V(DOMO['c']), V(DOMO['r']); k = max(.02, 1 - ((x - c.x) / r.x) ** 2 - ((z - c.z) / r.z) ** 2); y = c.y - r.y * math.sqrt(k)
    n = V(((x - c.x) / r.x ** 2, (y - c.y) / r.y ** 2, (z - c.z) / r.z ** 2)).normalized(); return V((x, y, z)) + n * fora, n


def forno(rachado=False):
    """Forno de barro de quintal: domo, boca em arco com fogo, lenha embaixo e chamine."""
    b = G_('azul', 'base'); b.caixa((1.56, 1.46, .36), (0, .03, .18)); bo = b.fim(); l = G_('pedra', 'laje'); l.caixa((1.64, 1.54, .12), (0, .02, .41)); lo = l.fim()
    v, t, su = massa._bola(1, (0, 0, 0), denso=1); v = np.array(v); v[:, 2] = np.where(v[:, 2] < 0, v[:, 2] * .06, v[:, 2]); p = Prim(v * DOMO['r'] + DOMO['c'], t, 'barro', 'domo'); soltar([p], 'domo'); do = next(o for o in B.COL.objects if o.name.startswith('domo'))
    a = G_('barro2', 'faixa'); a.torno([(.66, .44), (.755, .45), (.745, .56), (.66, .57)], pos=(0, .12, 0), esc=(1, .925, 1), segs=16); ao = a.fim()
    ch = G_('barro2', 'chamine'); T_ = Matrix.Translation((.30, .42, .80)) @ (Matrix.Rotation(R(13), 4, 'Y') if rachado else Matrix()); ch.cone(.155, .125, .80, (0, 0, 0), segs=9, M=T_); co = ch.fim(); cz = G_('azul', 'gola'); cz.cone(.185, .185, .11, (0, 0, .74), segs=9, M=T_); zo = cz.fim(bevel=.03); fu = G_('carvao', 'furo'); fu.cone(.105, .10, .02, (0, 0, .845), segs=8, M=T_); fu.fim(bevel=0)
    # boca
    W, Z0, H_ = .335, .50, .40; arco = [no_domo(W * math.cos(R(x)), Z0 + H_ * math.sin(R(x)), .012)[0] for x in np.linspace(0, 180, 9)]
    tj = G_('tijolo', 'arco')
    for i, (x, y) in enumerate(zip(arco, arco[1:])): tj.membro(x, y, .078, .078, segs=6)
    to = tj.fim(); q = [no_domo(x, z, .015) for x, z in [(W * math.cos(R(x)), Z0 + H_ * math.sin(R(x))) for x in np.linspace(0, 180, 9)]]; meio = no_domo(0, Z0 + .16, .015)
    soltar([por_malha([tuple(x[0]) for x in q] + [tuple(meio[0])], [(i, i + 1, 9) for i in range(8)] + [(8, 0, 9)], 'carvao', 'boca')], 'boca')
    if not rachado:
        soltar([por_malha([tuple(no_domo(x, z, .03)[0]) for x, z in ((-.27, .50), (.27, .50), (.24, .60), (.08, .575), (-.10, .61), (-.24, .58))], [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 5)], 'brasa', 'leito')], 'leito')
        for x, w, h, c_, f in ((-.13, .075, .25, 'brasa', .040), (.14, .070, .21, 'brasa', .040), (.0, .105, .335, 'brasa', .045), (.005, .060, .19, 'chama', .062)):
            pts = [(-w, .0), (-w * .92, h * .34), (-w * .30, h * .62), (.0, h), (w * .42, h * .60), (w * .95, h * .30), (w, .0)]; soltar([por_malha([tuple(no_domo(x + a_, .52 + z, f)[0]) for a_, z in pts] + [tuple(no_domo(x, .52 + h * .3, f + .012)[0])], [((i + 1) % 7, i, 7) for i in range(7)], c_, 'chama')], 'chama')
    else: cz_ = G_('seca2', 'cinza'); cz_.bola(.13, no_domo(0, .53, 0)[0], (1.7, .6, .45), irr=.08); cz_.fim()
    # lenha no nicho de baixo
    ni = G_('carvao', 'nicho'); ni.caixa((.80, .06, .22), (0, -.655, .19)); ni.fim(bevel=.02); le, mi = G_('madeira', 'lenha'), G_('juta', 'corte')
    for x, z, r in ((-.27, .135, .068), (-.12, .13, .062), (.03, .135, .070), (.19, .13, .064), (.31, .13, .052), (-.19, .235, .056), (-.04, .245, .060), (.11, .238, .056)):
        le.membro((x, -.60, z), (x, -.735, z), r, segs=7); mi.cone(r * .72, r * .66, .02, (x, -.735 - r * .9, z), (90, 0, 0), segs=7)
    le.fim(); mi.fim(bevel=0)
    if not rachado:      # broa esfriando na laje
        g = G_('broa', 'broa'); g.bola(.125, (-.60, -.66, .50), (1.1, .95, .62), irr=.02); g.fim(); g = G_('broa2', 'corte_broa'); g.membro((-.67, -.685, .578), (-.53, -.665, .578), .018, segs=4); g.membro((-.62, -.73, .567), (-.585, -.60, .572), .018, segs=4); g.fim()
        return
    for o, k in ((bo, .25), (lo, .30), (do, .30), (ao, .30), (co, .30), (zo, .25), (to, .30)): secar(o, k)
    S = [(-.42, -.22, .92), (.02, -.34, .98), (.44, -.20, .82), (-.40, .30, .80), (.36, .34, .95), (-.02, .20, 1.14), (0, -.1, .55)]
    quebrar(do, S, .035, 2.2, {0: mtr(-.62, -.62, .53) @ mrot(-62, -10, 40) @ mesc(.72)}); oc = G_('carvao', 'oco'); oc.bola(.52, (0, .14, .52), (1.05, 1, .92), irr=0); oc.fim(); remendo(no_domo(.46, .88, .01)[0], 304, 10, .30)


# ------------------------------------------------------------------ laboratorio
def frasco(pos, r, cor_, tipo='bola', h=1.):
    """Vidro com liquido: uma peca so por cor, com gargalo claro e rolha."""
    x, y, z = pos; g = G_(cor_, 'liquido'); v = G_('vidro_claro', 'gargalo'); k = G_('saco2', 'rolha')
    if tipo == 'bola': g.bola(r, (x, y, z + r * .92), irr=0); v.torno([(0, r * 1.70), (r * .42, r * 1.70), (r * .34, r * 2.05), (r * .34, r * 2.45), (0, r * 2.45)], pos=pos, segs=8); a = r * 2.40
    elif tipo == 'cone': g.torno([(0, 0), (r, 0), (r * 1.02, r * .16), (r * .55, r * 1.15), (0, r * 1.15)], pos=pos, segs=10); v.torno([(0, r * 1.10), (r * .56, r * 1.10), (r * .34, r * 1.55), (r * .34, r * 2.05), (r * .42, r * 2.10), (0, r * 2.10)], pos=pos, segs=10); a = r * 2.0
    else: g.torno([(0, 0), (r, 0), (r, r * 1.7 * h), (0, r * 1.7 * h)], pos=pos, segs=8); k = G_('azul', 'tampa'); a = r * 1.62 * h; r = r * 2.6
    k.cone(r * .40, r * .36, r * .34, (x, y, z + a), segs=8)
    for o in (g, v, k): o.fim(bevel=.012)
    for o in B.COL.objects:
        if o.name.startswith(('liquido', 'gargalo')):
            for p in lista(o): p.alfa[:] = POLIDA


def laboratorio():
    """Barraca de feira que virou laboratorio: toldo listrado, bancada com potes, luneta apontada para o ceu."""
    c = G_('tabua2', 'estrado'); c.caixa((1.72, 1.66, .10), (0, .02, .05)); c.fim()
    a, t = G_('azul', 'bancada'), G_('tabua', 'tampo'); a.caixa((1.52, .52, .56), (0, -.38, .36)); t.caixa((1.68, .66, .09), (0, -.39, .68)); a.fim(); t.fim()
    # emblema: frasquinho creme na frente
    e = G_('creme', 'emblema'); M = Matrix.Translation((0, -.655, .22)); e.torno([(0, 0), (.13, 0), (.135, .03), (.05, .17), (.05, .27), (.075, .29), (0, .29)], esc=(1, .22, 1), segs=8, M=M); e.fim(bevel=.01); e = G_('liquido', 'emblema2'); e.torno([(0, 0), (.095, 0), (.055, .085), (0, .085)], esc=(1, .22, 1), pos=(0, -.03, .025), segs=8, M=M); e.fim(bevel=0)
    # fundo com prateleira
    f = G_('tabua', 'fundo'); [f.caixa((1.50, .07, .30), (0, .66, z)) for z in (.42, .75, 1.08, 1.41)]; f.caixa((1.44, .26, .06), (0, .52, .98)); f.fim()
    m = G_('madeira', 'postes'); [m.membro((s * .76, y, .05), (s * .76, y, z), .050, .045, segs=6) for s in (-1, 1) for y, z in ((.66, 1.90), (.16, 1.70))]; m.fim()
    # toldo: seis gomos, com a ponta arredondada
    for i in range(6):
        g = G_('azul' if i % 2 == 0 else 'creme', 'toldo'); x = -.70 + i * .28; g.caixa((.285, .74, .075), (x, .45, 1.87), (18, 0, 0)); g.bola(.142, (x, .105, 1.745), (1, .30, .80), irr=0); g.fim(bevel=.025)
    # potes da prateleira
    for x, cr, h in ((-.56, 'liquido2', 1.1), (-.31, 'fuba', .9), (-.06, 'liquido4', 1.25), (.21, 'doce', .95), (.47, 'liquido3', 1.15)): frasco((x, .47, 1.01), .092, cr, 'pote', h)
    # bancada: frasco grande borbulhando, balao rosa, tubos
    frasco((-.36, -.40, .725), .185, 'liquido', 'cone'); frasco((.02, -.36, .725), .115, 'liquido2', 'bola')
    b = G_('verde_claro', 'bolhas'); [b.bola(r, p, irr=0) for r, p in ((.040, (-.42, -.545, .83)), (.028, (-.33, -.56, .80)), (.032, (-.36, -.50, .90)))]; b.fim()
    k = G_('liquido4', 'cano'); k.membro((-.36, -.40, 1.11), (-.36, -.40, 1.22), .026, segs=6); k.membro((-.36, -.40, 1.22), (-.18, -.38, 1.28), .026, segs=6); k.membro((-.18, -.38, 1.28), (.02, -.36, 1.17), .026, segs=6); k.membro((.02, -.36, 1.17), (.02, -.36, 1.0), .026, segs=6); k.fim()
    # luneta no canto, olhando para o ceu
    P0, d = V((.55, -.36, 1.10)), V((.42, -.30, .80)).normalized(); l, o, z = G_('azul_escuro', 'luneta'), G_('ouro', 'aneis'), G_('madeira', 'tripe'); l.membro(P0 - d * .26, P0 + d * .06, .062, .066, segs=8); l.membro(P0 + d * .04, P0 + d * .32, .088, .096, segs=8)
    for s, r in ((-.26, .074), (.03, .100), (.31, .112)): q = P0 + d * s; o.membro(q - d * .02, q + d * .02, r, segs=8)
    for az in (30, 150, 270): z.membro(P0 - V((0, 0, .02)), P0 + V((*polar(.17, az)[:2], -.38)), .024, segs=4)
    l.fim(); o.fim(); z.fim()
    # caderno aberto
    n = G_('branco', 'folhas'); [n.caixa((.15, .20, .03), (.265 + s * .072, -.56, .742), (0, s * 7, 0)) for s in (-1, 1)]; n.fim(bevel=.01); n = G_('coral', 'fita'); n.caixa((.025, .21, .012), (.265, -.565, .765)); n.fim(bevel=0)
    for ob in B.COL.objects:
        if ob.name.startswith('folhas'): [p.alfa.__setitem__(slice(None), FOSCA) for p in lista(ob)]


# ------------------------------------------------------------------ esteira
TAMPO, PASSO_RISCO = .20, 1 / 3      # altura onde o item anda; distancia entre dois riscos


def caminho_da_esteira(tipo):
    """(comprimento, funcao (s, w) -> ponto): s anda da entrada ate a saida, w e positivo a esquerda de quem anda."""
    if tipo == 'reta': return 1., 3, lambda s, w: V((s - .5, w, 0))
    k = 1 if tipo == 'esq' else -1; L = math.pi / 4
    def f(s, w): a = s / L * math.pi / 2; r = .5 - k * w; return V((-.5 + r * math.sin(a), k * (.5 - r * math.cos(a)), 0))
    return L, 7, f


def cortar_faixa(pol, a, b):
    """Corta um poligono convexo [(s, w, z)] em a <= s <= b."""
    for lim, sinal in ((a, 1), (b, -1)):
        q = []
        for i, p in enumerate(pol):
            o = pol[i - 1]; dp, do = (p[0] - lim) * sinal, (o[0] - lim) * sinal
            if (dp >= 0) != (do >= 0): k = do / (do - dp); q.append(tuple(x + (y - x) * k for x, y in zip(o, p)))
            if dp >= 0: q.append(p)
        pol = q
        if len(pol) < 3: return []
    return pol


def esteira(tipo, fase):
    L, n, f = caminho_da_esteira(tipo); ps = []; LG = .30
    def faixa(nome, cor_, perfil, k, vira):      # perfil = [(w, z)] puxado ao longo do caminho
        v = [f(L * i / k, w) + V((0, 0, z)) for i in range(k + 1) for w, z in perfil]; m = len(perfil); t = []
        for i in range(k):
            for j in range(m - 1): a = i * m + j; t += [(a, a + 1, a + m + 1), (a, a + m + 1, a + m)]
        ps.append(por_malha([tuple(x) for x in v], [x[::-1] for x in t] if vira else t, cor_, nome, len(ps)))
    faixa('tapete', 'borracha', [(-LG, TAMPO), (-LG * .55, TAMPO), (LG * .55, TAMPO), (LG, TAMPO)], n, True)
    lat = [(.29, .185), (.30, .232), (.327, .262), (.390, .262), (.420, .232), (.420, .085), (.395, .055)]
    for s in (1, -1): faixa('lateral', 'azul', [(s * w, z) for w, z in lat], n if tipo == 'reta' or (s > 0) == (tipo == 'dir') else 4, s > 0)
    for ponta, s in ((0, -1), (L, 1)):      # tampas: so aparecem no comeco e no fim da linha
        for l in (1, -1): c = [f(ponta, l * w) + V((0, 0, z)) for w, z in lat + [(.29, .055)]]; ps.append(por_malha([tuple(x) for x in c], [((0, i, i + 1) if s * l < 0 else (0, i + 1, i)) for i in range(1, 7)], 'azul', 'tampa', len(ps), 20))
        c = [f(ponta, w) + V((0, 0, z)) for w, z in ((-.30, .06), (.30, .06), (.30, TAMPO), (-.30, TAMPO))]; ps.append(por_malha([tuple(x) for x in c], [(0, 1, 2), (0, 2, 3)] if s > 0 else [(0, 2, 1), (0, 3, 2)], 'borracha', 'tampa', len(ps), 20))
    # riscos em V, apontando para onde anda. O que passa da ponta continua na peca vizinha
    q = 3 if tipo == 'reta' else 2; h = lambda t: t * PASSO_RISCO if tipo == 'reta' else (lambda x: (x ** 3 - 2 * x * x + x + x ** 3 - x * x) * q * PASSO_RISCO + (3 * x * x - 2 * x ** 3) * L)(t / q) if 0 <= t <= q else t * PASSO_RISCO + (0 if t < 0 else L - q * PASSO_RISCO)
    dw = 1 if tipo == 'reta' else 2; ESP, BICO, W = .075, .135, .235; v, t = [], []
    for i in range(-1, q + 2):
        u0 = h(i + fase / 3 + .18)
        for lado in (1, -1):
            for j in range(dw):
                w0, w1 = W * j / dw, W * (j + 1) / dw
                for a, b, za, zb in ((0, .018, 0, .010), (.018, ESP - .018, .010, .010), (ESP - .018, ESP, .010, 0)):
                    pol = [(u0 + a - BICO * w / W, lado * w, z) for w, z in ((w0, za), (w1, za))] + [(u0 + b - BICO * w / W, lado * w, z) for w, z in ((w1, zb), (w0, zb))]; pol = cortar_faixa(pol, 0, L)
                    if len(pol) < 3: continue
                    c = [f(s, w) + V((0, 0, TAMPO + z + .001)) for s, w, z in pol]; k = len(v); v += [tuple(x) for x in c]; nz = (c[1] - c[0]).cross(c[2] - c[0]).z; t += [(k, k + x, k + x + 1) if nz > 0 else (k, k + x + 1, k + x) for x in range(1, len(c) - 1)]
    ps.append(por_malha(v, t, 'risco_claro', 'riscos', len(ps), 60)); soltar(ps, 'esteira')
    pe = G_('madeira', 'pes'); g = f(L / 2, .36), f(L / 2, -.36); a = 0 if tipo == 'reta' else 45
    for p in g: pe.caixa((.13, .11, .10), (p.x, p.y, .045), (0, 0, a if tipo != 'dir' else -a))
    pe.fim(bevel=.015)


def vizinhas_da_esteira(tipo):
    """Pedacos so para a sombra dos cantos: sem eles a emenda ficaria mais clara que o meio."""
    esteira('reta', 0); r = [p for o in B.COL.objects for p in REG.get(o.name, ())]; sai = mtr(1, 0, 0) if tipo == 'reta' else mtr(0, 1, 0) @ mrot(0, 0, 90) if tipo == 'esq' else mtr(0, -1, 0) @ mrot(0, 0, -90)
    return [p.mover(mtr(-1, 0, 0)) for p in r if p.nome != 'tampa'] + [p.mover(sai) for p in r if p.nome != 'tampa']


TOM = {}


def igualar(m, tipo):
    """A sombra dos cantos so depende da largura e da altura, nunca do comprimento: assim a emenda nao aparece."""
    x, y, z = m['pos'].T; k = dict(esq=1, dir=-1).get(tipo); w = np.abs(y) if k is None else np.abs(np.hypot(x + .5, y - k * .5) - .5); ch = list(zip(np.round(w, 3), np.round(z, 3)))
    if not TOM: [TOM.setdefault(c, []).append(q) for c, q in zip(ch, m['cor'])]; [TOM.__setitem__(c, np.mean(q, 0)) for c, q in TOM.items()]
    for i, c in enumerate(ch):
        if c in TOM and (z[i] < TAMPO + 5e-4 or w[i] > .295) and np.abs(TOM[c][:3] - m['cor'][i, :3]).max() < .25: m['cor'][i] = TOM[c]


# ------------------------------------------------------------------ irrigador
CABECA_IRR = .80


def irrigador():
    """Barrilzinho de agua com um cano no meio."""
    b = G_('tabua', 'barril'); b.torno([(0, 0), (.27, 0), (.335, .16), (.34, .30), (.29, .47), (.235, .47), (.235, .40), (0, .40)], segs=12); b.fim(bevel=.012)
    r = G_('azul', 'aros')
    for z, x in ((.10, .325), (.36, .338)): r.torno([(x - .03, z - .035), (x + .020, z - .035), (x + .020, z + .035), (x - .03, z + .035)], segs=12)
    r.fim(bevel=.01); a = G_('agua', 'agua'); a.cone(.245, .245, .02, (0, 0, .405), segs=12); a.fim(bevel=0)
    c = G_('metal2', 'cano'); c.membro((0, 0, .38), (0, 0, CABECA_IRR - .03), .050, segs=8); c.fim(); t = G_('azul', 'torneira'); t.cone(.045, .045, .10, (0, -.30, .20), (90, 0, 0), segs=6); t.bola(.050, (0, -.42, .20), (1.3, .6, .6), irr=0); t.fim(bevel=.01)
    f = G_('verde_folha', 'mato'); [f.membro(polar(.36, a_, 0), polar(.43, a_, .13), .032, .014, segs=4) for a_ in (205, 218, 330)]; f.fim()


def irrigador_cabeca():
    """Tres bicos dobrados, como helice: girando, joga agua para todo lado."""
    a = G_('azul', 'cubo'); a.torno([(0, -.045), (.095, -.045), (.115, .02), (.07, .10), (0, .125)], segs=10); a.fim(bevel=.02); b, o = G_('azul', 'bracos'), G_('ouro', 'bicos')
    for k in range(3):
        M = Matrix.Rotation(R(120 * k + 30), 4, 'Z'); b.membro((.05, 0, .02), (.27, 0, .045), .048, .042, segs=6, M=M); b.membro((.27, 0, .045), (.335, .075, .105), .042, .040, segs=6, M=M); o.membro((.335, .075, .105), (.365, .125, .150), .050, .060, segs=6, M=M)
    b.fim(); o.fim()


# ------------------------------------------------------------------ itens
def item_fuba():
    """Saquinho aberto com o fuba transbordando."""
    s = G_('saco', 'saco'); s.torno([(0, 0), (.125, 0), (.165, .07), (.155, .155), (.115, .205), (0, .205)], esc=(1, .86, 1), segs=10); s.fim(bevel=.02); b = G_('saco2', 'boca'); b.torno([(.085, .180), (.135, .185), (.142, .225), (.095, .235)], esc=(1, .86, 1), segs=10); b.fim(bevel=.01)
    f = G_('fuba', 'fuba'); f.bola(.122, (0, 0, .225), (1, .86, .86), irr=.02); f.fim(); e = G_('fuba', 'espiga'); e.bola(.052, (0, -.128, .090), (.72, .45, 1.15), irr=0); e.fim(); g = G_('folha_milho', 'palha'); [g.bola(.045, (x * .037, -.130, .066), (.42, .42, 1.0), (0, x * 24, 0), irr=0) for x in (-1, 1)]; g.fim()


def item_broa():
    """Pao redondo com a casca aberta em estrela."""
    v, t, _ = massa._bola(.180, (0, 0, 0), (1, .96, .66), irr=.03, seme=3); v = np.array(v); v[:, 2] = np.maximum(v[:, 2], -.075); soltar([Prim(v, t, 'broa', 'broa')], 'broa'); top = lambda x, y: .66 * math.sqrt(max(0, .180 ** 2 - x * x - (y / .96) ** 2)); g = G_('broa2', 'cortes')
    for x0, y0, x1, y1 in ((-.115, -.06, -.02, -.015), (-.02, -.015, .03, .10), (-.02, -.015, .055, -.085), (.055, -.085, .125, -.045), (-.085, .055, -.02, -.015)):
        a, b = V((x0, y0, top(x0, y0))), V((x1, y1, top(x1, y1))); m = (a + b) / 2; m.z = top(m.x, m.y) + .004; g.membro(a, m, .017, segs=4); g.membro(m, b, .017, segs=4)
    g.fim()


def item_doce():
    """Vidro gordo de doce laranja com paninho azul amarrado."""
    v = G_('doce', 'vidro'); v.torno([(0, 0), (.130, 0), (.155, .04), (.155, .165), (.115, .215), (0, .215)], segs=12); v.fim(bevel=.02)
    r = G_('creme', 'rotulo'); r.caixa((.140, .03, .110), (0, -.146, .100)); r.fim(bevel=.012); r = G_('doce', 'aboborinha'); r.bola(.036, (0, -.164, .096), (1.15, .35, .9), irr=0); r.fim()
    n = 14; perf = [(0, .290), (.085, .282), (.112, .255), (.108, .222), (.150, .200)]; vs, t = [(0, 0, perf[0][1])], []
    for j, (r_, z) in enumerate(perf[1:]):
        for i in range(n): a = 2 * math.pi * i / n; k = (.06 if i % 2 else -.05) * (j == 3); vs.append((r_ * (1 + k) * math.cos(a), r_ * (1 + k) * math.sin(a), z + k * .15))
    for i in range(n):
        q = (i + 1) % n; t.append((0, 1 + i, 1 + q))
        for j in range(3): a, b = 1 + j * n, 1 + (j + 1) * n; t += [(a + i, b + i, b + q), (a + i, b + q, a + q)]
    soltar([por_malha(vs, t, 'tampa', 'pano')], 'pano'); f = G_('creme', 'fita'); f.torno([(.09, .216), (.126, .216), (.126, .244), (.09, .244)], segs=12); f.fim(bevel=0)
    for o in B.COL.objects:
        for p in REG.get(o.name, ()):
            if p.nome == 'vidro': p.alfa[:] = POLIDA


def caco_chato(contorno, esp, M, cor_, topo, i, miolo='seca2'):
    """Lasca: contorno torto com espessura, beirada escura e tampo claro."""
    n = len(contorno); v = [tuple(M @ V((x * (1.0 if z < 0 else .86), y * (1.0 if z < 0 else .86), z))) for z in (-esp / 2, esp / 2) for x, y in contorno] + [tuple(M @ V((0, 0, esp * .62)))]; fora = np.linalg.det(np.array(M)[:3, :3]) > 0
    t = [q for a in range(n) for b in [(a + 1) % n] for q in ((a, b, n + b), (a, n + b, n + a))]; f = [(n + a, n + (a + 1) % n, 2 * n) for a in range(n)] + [(0, a + 1, a) for a in range(1, n - 1)]; ps = [por_malha(v, t, cor_, 'lasca', i, 30), por_malha(v, f, topo, 'lasca', i + 1, 40)]
    return ps


def item_raspa():
    """Lascas de massa seca: a maior rachada, virada para a camera, e duas menores encostadas."""
    M = Matrix.Translation((-.02, .02, .0)) @ Matrix.Rotation(R(34), 4, 'X') @ Matrix.Rotation(R(-8), 4, 'Y'); c = [(-.12, -.115), (.035, -.15), (.145, -.06), (.125, .09), (.02, .175), (-.115, .125), (-.165, .0)]; ps = caco_chato(c, .13, M, 'seca2', 'seca', 0)
    ps += caco_chato([(-.06, -.055), (.05, -.065), (.08, .02), (.0, .08), (-.065, .035)], .08, Matrix.Translation((.150, -.115, -.075)) @ Matrix.Rotation(R(26), 4, 'X') @ Matrix.Rotation(R(22), 4, 'Y'), 'miolo_seco', 'seca2', 2)
    ps += caco_chato([(-.05, -.04), (.04, -.055), (.06, .03), (-.02, .06)], .07, Matrix.Translation((-.150, -.145, -.090)) @ Matrix.Rotation(R(24), 4, 'X') @ Matrix.Rotation(R(-18), 4, 'Y'), 'miolo_seco', 'seca2', 4); soltar(ps, 'raspa')
    n = M.to_3x3() @ V((0, 0, 1)); q = lambda x, y: (M @ V((x, y, .074)), n)
    trinca([q(-.110, .075), q(-.045, .045), q(.0, .0), q(-.005, -.06), q(.015, -.125)], .034); trinca([q(-.008, .0), q(.045, .025), q(.075, .055), q(.112, .06)], .030)


# ------------------------------------------------------------------ besta
EIXO_BESTA = .56


def flecha(M, pedra=False, comp=.50):
    """Virote ao longo de -Y (a frente), meio na origem: haste grossa clara, penas azuis e ponta."""
    h = comp / 2; c = G_('juta' if not pedra else 'madeira2', 'haste'); c.membro((0, h - .01, 0), (0, -h + .10, 0), .027, segs=5, M=M); c.fim(); f = G_('azul', 'penas')
    for k in range(3): f.caixa((.018, .15, .085), (0, h - .075, .055), (0, 0, 0), (1, .62), M=M @ Matrix.Rotation(R(120 * k), 4, 'Y'))
    f.fim(bevel=0); p = G_('pedra_ponta' if pedra else 'madeira', 'ponta'); a, l = (.088, .20) if pedra else (.046, .13)
    p.cone(a, .004, l, (0, -h + l, 0), (90, 0, 0), segs=4 if pedra else 5, M=M)
    if pedra: p.cone(.05, a, .05, (0, -h + l + .049, 0), (90, 0, 0), segs=4, M=M)
    p.fim(bevel=0)
    if pedra: o = G_('ouro', 'amarra'); o.membro((0, -h + l + .045, 0), (0, -h + l + .075, 0), .040, segs=6, M=M); o.fim()


def virote(pedra=False): flecha(Matrix(), pedra)


def besta_base():
    """Cavalete de tres pernas gordas com o giro azul em cima."""
    m = G_('madeira2', 'pernas')
    for a in (90, 210, 330): m.membro(polar(.37, a, .03), polar(.07, a, EIXO_BESTA - .10), .060, .050, segs=6)
    m.fim(); p = G_('madeira', 'poste'); p.membro((0, 0, .16), (0, 0, EIXO_BESTA - .08), .085, .085, segs=8); p.torno([(0, .15), (.19, .15), (.19, .20), (0, .20)], segs=9); p.fim(bevel=.015); g = G_('azul', 'giro'); g.cone(.155, .135, .085, (0, 0, EIXO_BESTA - .095), segs=10); g.fim(bevel=.02)


def besta_topo(armada=True, pedra=False):
    """Arco azul bem aberto sobre um cabo de madeira. Armada: corda puxada e virote no lugar. Disparada: arco solto, corda frouxa."""
    Z = .155; m = G_('madeira', 'cabo'); m.caixa((.16, .76, .13), (0, .07, .075), (0, 0, 0), (.86, 1)); m.fim(bevel=.03); t = G_('madeira2', 'trilho'); t.caixa((.085, .60, .035), (0, -.02, .150)); t.fim(bevel=.01)
    larg, frente = (.47, -.27) if not pedra else (.50, -.27); tras = .30 if armada else .10; arco = lambda x: V((x, frente + tras * abs(x / larg) ** 1.7, Z + .01)); xs = (-larg, -larg * .55, 0, larg * .55, larg)
    a = G_('azul', 'arco'); q = [arco(x) for x in xs]
    for u, v in zip(q, q[1:]): a.membro(u, v, .050 if not pedra else .056, segs=6)
    a.fim(); c = G_('creme', 'corda'); n = V((0, .20, Z + .035))
    if armada: c.membro(q[0], n, .017, segs=4); c.membro(q[-1], n, .017, segs=4)
    else:       # frouxa: cai em barriga por cima do cabo
        b = [q[0], V((-.27, -.06, Z - .03)), V((-.10, .08, Z + .035)), V((.10, .11, Z + .035)), V((.28, -.03, Z - .04)), q[-1]]
        for u, v in zip(b, b[1:]): c.membro(u, v, .017, segs=4)
    c.fim(); o = G_('ouro', 'alavanca'); o.membro((0, .26 if armada else .33, .12), (0, .34 if armada else .47, .27 if armada else .20), .026, segs=5); o.bola(.042, (0, .345 if armada else .48, .285 if armada else .21), irr=0); o.fim()
    if pedra:
        s = G_('pedra_ponta2', 'reforco'); s.caixa((.27, .17, .16), (0, frente - .005, .115)); s.caixa((.22, .13, .18), (0, .40, .085))
        for x in (-1, 1): s.bola(.082, arco(x * larg * .93), (.95, .95, .85), quad=.75, irr=0); s.caixa((.10, .135, .125), arco(x * larg * .50), (0, 0, x * 24))
        s.fim(bevel=.025)
    else: s = G_('ouro', 'cinta'); s.caixa((.175, .075, .155), (0, frente + .01, .082)); s.fim(bevel=.012)
    if armada: flecha(Matrix.Translation((0, -.115, Z + .045 + (.02 if pedra else 0))), pedra, .60)


# ------------------------------------------------------------------ cerca (mesma cara da Cerca do cenario)
def cerca_poste(): g = G_('madeira2', 'poste'); g.caixa((.14, .14, .85), (0, 0, .42), (0, 0, 0), (.82, .82)); g.fim()


def cerca_braco():
    """Duas travessas do meio do poste ate a beirada. As pontas sao iguais em toda peca: por isso ligam em L, T e cruz."""
    ps = []
    for k, z0 in enumerate((.35, .64)):
        corte = [(-.020, -.060), (.020, -.060), (.031, -.045), (.031, .045), (.020, .060), (-.020, .060), (-.031, .045), (-.031, -.045)]; v, t = [], []; n = len(corte)
        for x, dy, dz in ((0, 0, 0), (.17, .006, .010 - .018 * k), (.34, -.005, -.008 + .014 * k), (.5, 0, 0)): v += [(x, y + dy, z0 + z + dz) for y, z in corte]
        for i in range(3):
            for j in range(n): a, b = i * n + j, i * n + (j + 1) % n; t += [(a, b, b + n), (a, b + n, a + n)]
        ps.append(por_malha(v, t, 'madeira2', 'travessa', k, 60)); ps.append(por_malha(v[-n:], [(0, i, i + 1) for i in range(1, n - 1)], 'madeira2', 'ponta', k + 2, 20))
    soltar(ps, 'travessas')


def cerca_quebrada():
    """Toco inclinado, travessas partidas no chao e lascas claras."""
    g = G_('madeira2', 'toco'); g.caixa((.14, .14, .40), (-.06, .06, .17), (8, -13, 10)); g.caixa((.62, .065, .12), (.07, -.24, .045), (74, 3, 14)); g.caixa((.40, .065, .12), (-.24, -.12, .05), (68, -4, -38)); g.caixa((.34, .065, .12), (.27, .20, .075), (20, 16, -24)); g.fim()
    p = G_('juta', 'quebrado'); fp = []
    for (x, y, z), az, em_pe in (((-.105, .075, .345), 0, True), ((.36, -.170, .045), 14, False), ((-.375, -.015, .05), 142, False)):      # farpas: tres pontas de tamanho diferente
        d = V((0, 0, 1)) if em_pe else V((math.cos(R(az)), math.sin(R(az)), 0)); l = V((1, .2, 0)) if em_pe else V((-d.y, d.x, 0))
        for k, c in ((-.036, .11), (.004, .065), (.038, .095)): o = V((x, y, z)) + l * k - d * .02; u = d.cross(l); q = [o + a * .026 + b * .036 for a, b in ((l, u), (-l, u), (-l, -u), (l, -u))]; fp.append(por_malha([tuple(w) for w in q] + [tuple(o + d * (c + .02))], [(i, (i + 1) % 4, 4) for i in range(4)], 'juta', 'farpa', len(fp), 30))
    soltar(fp, 'farpas')
    for x, y, r in ((.10, .0, 30), (-.36, .22, 80), (.36, -.36, 140), (.0, -.40, 200)): p.caixa((.13, .035, .025), (x, y, .015), (0, 0, r), (.6, .5))
    p.fim(bevel=0)


# ------------------------------------------------------------------ marcas do ataque
def pegada():
    """Pe de tres dedos carimbado no chao: massa seca, rachada, com a beirada escura."""
    def disco(cx, cy, rx, ry, n, i, z=.024):
        q = np.arange(n) * 2 * math.pi / n; w = lambda f, h: [(cx + rx * f * math.cos(a), cy + ry * f * math.sin(a), h) for a in q]
        return [por_malha(w(1.10, 0) + w(.93, z), [x for k in range(n) for j in [(k + 1) % n] for x in ((k, j, n + j), (k, n + j, n + k))], 'miolo_seco', 'beira', i), por_malha(w(.93, z) + [(cx, cy, z * .55)], [(k, (k + 1) % n, n) for k in range(n)], 'seca', 'sola', i + 1)]
    ps = disco(0, .045, .118, .125, 12, 0)
    for i, (x, y, r) in enumerate(((-.100, -.110, .046), (0, -.142, .052), (.100, -.110, .046))): ps += disco(x, y, r, r * 1.05, 8, 2 + 2 * i)
    soltar(ps, 'pegada'); q = lambda x, y: ((x, y, .022), (0, 0, 1)); trinca([q(-.105, .075), q(-.045, .045), q(-.01, .065), q(.045, .02), q(.105, .03)], .030); trinca([q(-.01, .06), q(.012, .11), q(.0, .16)], .026); trinca([q(-.04, .045), q(-.028, -.01), q(-.045, -.06)], .024)


def folha_roida(M, i, c):
    """Folha com tres mordidas redondas na beirada."""
    b = [(0, 0), (.06, -.075), (.13, -.115), (.160, -.060), (.205, -.055), (.235, -.100), (.33, -.03), (.285, .005), (.32, .055), (.24, .110), (.205, .060), (.160, .065), (.14, .115), (.06, .080)]; n = len(b); z = lambda x, y: -.35 * x * x + .25 * abs(y)
    v = [tuple(M @ V((x, y, z(x, y)))) for x, y in b] + [tuple(M @ V((.15, 0, .02)))] + [tuple(M @ V((x, y, z(x, y) - .018))) for x, y in b]
    soltar([por_malha(v, [(k, (k + 1) % n, n) for k in range(n)] + [q for k in range(n) for j in [(k + 1) % n] for q in ((n + 1 + k, n + 1 + j, j), (n + 1 + k, j, k))], c, 'folha', i, 50)], 'folha')


def planta_comida():
    """O que o Farelo deixou: talo murcho dobrado, tocos mordidos, folhas roidas e farelo em volta. Nasce na altura de plantar."""
    t = G_('olha', 'talo'); pts = [(-.02, .04, -.02), (-.03, .03, .24), (.02, .0, .37), (.12, -.05, .39), (.19, -.09, .29)]
    for a, b in zip(pts, pts[1:]): t.membro(a, b, .040, segs=6)
    t.membro((.12, .12, -.02), (.14, .13, .12), .046, .050, segs=6); t.membro((-.17, -.06, -.02), (-.19, -.07, .09), .042, .046, segs=6); t.fim()
    m = G_('verde_claro', 'mordida'); m.cone(.040, .026, .020, (.143, .131, .155), (-14, 6, 0), segs=6); m.cone(.036, .024, .020, (-.193, -.072, .125), (10, -14, 0), segs=6); m.fim(bevel=0)
    for i, (p, gz, gy, c) in enumerate((((.17, -.08, .30), -35, 48, 'olha2'), ((-.05, -.05, .06), 218, -4, 'olha2'), ((.02, .05, .16), 120, 20, 'olha'))): folha_roida(Matrix.Translation(p) @ Matrix.Rotation(R(gz), 4, 'Z') @ Matrix.Rotation(R(gy), 4, 'Y'), i, c)
    soltar([pedrinha(r, (x, y, r * .5), c, i, n=1) for i, (x, y, r, c) in enumerate(((.06, -.23, .034, 'seca'), (.25, .05, .028, 'seca2'), (-.10, .20, .030, 'olha2'), (-.27, .10, .026, 'seca')))], 'farelos')


def fumaca():
    """Bolinhas amassadas numa so."""
    ps = []
    for x, y, z, r in ((0, 0, 0, .082), (.055, -.018, .026, .050), (-.040, -.010, .050, .054), (-.052, -.015, -.026, .044), (.020, -.045, -.034, .046), (.010, .045, .012, .050)): v, t, _ = massa._bola(r, (x, y, z)); ps.append(Prim(v, t, 'fumaca', 'x'))
    soltar([fundir_prims(ps, .012, 118, 'fumaca', 'fumaca', alisar=5)], 'fumaca')


def lasca(): soltar(caco_chato([(-.045, -.026), (.010, -.040), (.052, -.006), (.018, .036), (-.034, .026)], .030, Matrix.Rotation(R(12), 4, 'Y'), 'seca2', 'seca', 0), 'lasca')


def alcance():
    """Anel de raio 1. A largura ja conta que o jogo aumenta umas cinco vezes."""
    n = 72; v, t = [], []
    for r, z in ((.984, .001), (.988, .008), (.996, .008), (1.0, .001)): v += [(r * math.cos(a), r * math.sin(a), z) for a in np.arange(n) * 2 * math.pi / n]
    for k in range(3):
        for i in range(n): j = (i + 1) % n; t += [(k * n + i, (k + 1) * n + j, k * n + j), (k * n + i, (k + 1) * n + i, (k + 1) * n + j)]
    soltar([por_malha(v, t, 'marca', 'alcance', 0, 60, alfa=AVISO)], 'alcance')


# ------------------------------------------------------------------ decoracao
def fosco(*nomes):
    """Branco e amarelo de petala ou pano nao brilham como olho."""
    for o in B.COL.objects:
        for p in REG.get(o.name, ()):
            if p.nome in nomes: p.alfa[:] = FOSCA


def rolo(pts, raios, cor_, nome, n, M=Matrix()):
    """Rolo de massa com uma grossura em cada ponto: gorro mole, sem emenda."""
    v, t = [], []; k = len(pts)
    for i, (p, r) in enumerate(zip(pts, raios)):
        d = (pts[min(i + 1, k - 1)] - pts[max(i - 1, 0)]).normalized(); a = V((1, 0, 0)); a = (a - d * a.dot(d)).normalized(); b = d.cross(a); v += [tuple(M @ (p + (a * math.cos(w) + b * math.sin(w)) * r)) for w in np.arange(n) * 2 * math.pi / n]
    v += [tuple(M @ pts[0]), tuple(M @ (pts[-1] + (pts[-1] - pts[-2]).normalized() * raios[-1]))]
    for i in range(n):
        j = (i + 1) % n; t += [(k * n, j, i), (k * n + 1, (k - 1) * n + i, (k - 1) * n + j)]
        for q in range(k - 1): a, b = q * n, (q + 1) * n; t += [(a + i, a + j, b + j), (a + i, b + j, b + i)]
    soltar([por_malha(v, t, cor_, nome)], nome)


def rosto(M, r, prof=.95, olho=.15):
    """Olhinhos e sorriso de rolinho na frente de uma bola de raio r, com o centro em M."""
    o = G_('olho', 'olhos'); [o.bola(r * olho, (s * r * .36, -r * prof * .93, r * .06), (.8, .5, 1.25), M=M, irr=0) for s in (-1, 1)]; q = [V((r * x, -r * prof * math.sqrt(1 - x * x - z * z) - .004, -r * z)) for x, z in ((-.34, .26), (-.17, .40), (.0, .45), (.17, .40), (.34, .26))]
    for a, b in zip(q, q[1:]): o.membro(a, b, r * .050, segs=4, M=M)
    o.fim(bevel=0)


def flor_gorda(pos, cor_, r, tomba, az):
    """Cinco petalas e miolo de bolinha, virada para cima e para a frente."""
    M = Matrix.Translation(pos) @ Matrix.Rotation(R(az), 4, 'Z') @ Matrix.Rotation(R(tomba), 4, 'X'); ps = []
    for i in range(5):
        a = R(72 * i + 90); d, l = V((math.cos(a), math.sin(a), 0)), V((-math.sin(a), math.cos(a), 0)); c = d * r * .62; q = [c + (d * math.cos(b) * .52 + l * math.sin(b) * .47) * r + V((0, 0, -.10 * r)) for b in np.arange(7) * 2 * math.pi / 7] + [c + V((0, 0, .22 * r))]
        ps.append(por_malha([tuple(M @ x) for x in q], [(k, (k + 1) % 7, 7) for k in range(7)], cor_, 'petala', i, alfa=1.))
    soltar(ps, 'petalas'); m = G_('ipe' if cor_ != 'amarelo' else 'madeira', 'miolo'); m.bola(r * .32, (0, 0, .12 * r), (1, 1, .7), M=M, irr=0); m.fim()


def espantalho():
    """Camisa azul remendada, bracos abertos e um passarinho que nao tem medo nenhum."""
    p = G_('madeira', 'pau'); p.membro((0, .02, -.02), (0, .02, .62), .046, segs=6); p.membro((-.44, .03, .90), (.44, .03, .93), .032, segs=5); p.fim()
    c = G_('azul', 'camisa'); c.torno([(0, .46), (.215, .46), (.20, .70), (.165, .93), (.07, 1.01), (0, 1.01)], esc=(1, .78, 1), segs=9)
    for s in (-1, 1): c.membro((s * .10, .01, .915), (s * .31, .0, .895 + .02 * s), .088, .094, segs=6)
    c.fim(); l = G_('palha_clara', 'palha')
    for s in (-1, 1): [l.membro((s * .33, .0, .90), (s * .455, -.02 + dy, .90 + dz), .036, .016, segs=4) for dy, dz in ((-.05, -.05), (.0, .035), (.05, -.04))]
    for a in range(0, 360, 60): l.membro(polar(.13, a, .50), polar(.20, a + 12, .355), .045, .020, segs=4)
    l.fim(); r = G_('remendo', 'remendo'); r.caixa((.11, .03, .11), (.075, -.158, .62), (-6, 0, 14)); r.fim(bevel=.012); z = G_('remendo', 'lenco'); z.torno([(.08, .985), (.15, .995), (.135, 1.045), (.08, 1.05)], esc=(1, .85, 1), segs=8); z.fim(bevel=0)
    M = Matrix.Translation((0, -.02, 1.17)) @ Matrix.Rotation(R(-16), 4, 'X') @ Matrix.Rotation(R(-6), 4, 'Y'); h = G_('juta', 'cabeca'); h.bola(.185, (0, 0, 0), (1, .95, .98), M=M, irr=0); h.fim(); rosto(M, .185); n = G_('laranja', 'nariz'); n.cone(.036, .008, .10, (0, -.168, -.02), (92, 0, 0), segs=5, M=M); n.fim(bevel=0)
    H = M @ Matrix.Translation((0, .03, .09)) @ Matrix.Rotation(R(-10), 4, 'X'); k = G_('palha', 'chapeu'); k.torno([(0, 0), (.30, -.015), (.345, .012), (.30, .040), (.16, .045), (.145, .165), (.07, .215), (0, .215)], M=H, segs=11); k.fim(bevel=.015); f = G_('madeira', 'fita'); f.torno([(.12, .035), (.182, .038), (.176, .092), (.12, .095)], M=H, segs=11); f.fim(bevel=0)
    b = G_('azul_escuro', 'passarinho'); b.bola(.058, (.335, .02, 1.025), (1.15, .95, 1), irr=0); b.bola(.040, (.30, -.01, 1.090), irr=0); b.membro((.375, .03, 1.03), (.445, .05, 1.06), .022, .014, segs=4); b.fim(); b = G_('ouro', 'bico'); b.cone(.016, .003, .040, (.275, -.035, 1.09), (90, 0, -40), segs=4); b.fim(bevel=0)


def vaso():
    """Vaso de barro bojudo com tres flores gordas olhando para quem passa."""
    v = G_('vaso', 'vaso'); v.torno([(0, 0), (.19, 0), (.275, .12), (.27, .25), (.22, .33), (0, .33)], segs=12); v.fim(bevel=.02); b = G_('vaso2', 'borda'); b.torno([(.17, .30), (.29, .305), (.30, .375), (.235, .385), (.22, .34)], segs=12); b.fim(bevel=.012); t = G_('terra', 'terra'); t.cone(.24, .24, .02, (0, 0, .335), segs=10); t.fim(bevel=0)
    f = G_('verde_folha', 'folhas'); c = G_('folha_milho', 'cabos')
    for a in (15, 75, 150, 205, 260, 330): f.folha((*polar(.05, a)[:2], .34), a, .30, .10, .16, .20, n=3, dobra=.4)
    for x, y, z, k, r, tb, az in ((0, -.02, .72, 'petala', .165, 34, 0), (-.20, -.05, .56, 'amarelo', .125, 38, -14), (.21, -.04, .58, 'branco', .13, 36, 12)): c.membro((x * .3, 0, .33), (x, y + .02, z - .02), .024, segs=4); flor_gorda((x, y, z), k, r, tb, az)
    f.fim(); c.fim()


def banco():
    """Banco de tabua, com um gato que ja escolheu o lugar."""
    p, t = G_('madeira', 'pes'), G_('madeira2', 'tabuas')
    for s in (-1, 1): p.caixa((.085, .10, .34), (s * .36, -.17, .17)); p.membro((s * .36, .17, .0), (s * .36, .255, .74), .050, segs=5)
    for y in (-.155, .015): t.caixa((.93, .155, .065), (0, y, .365), (0, 0, 0))
    for y, z in ((.185, .525), (.215, .69)): t.caixa((.91, .055, .125), (0, y, z), (-9, 0, 0))
    p.fim(bevel=.015); t.fim(bevel=.02); a = G_('azul', 'almofada'); a.caixa((.34, .28, .075), (.24, -.07, .425), (0, 0, 6)); a.fim(bevel=.035)
    g = G_('laranja2', 'gato'); X, Y, Z = -.19, -.07, .40; g.bola(.150, (X, Y, Z + .055), (1.15, .88, .66), irr=0); g.bola(.088, (X - .125, Y - .055, Z + .075), (1, .95, .88), irr=0); q = [(X + .15, Y + .02, Z + .03), (X + .12, Y - .11, Z + .03), (X + .0, Y - .145, Z + .03), (X - .07, Y - .125, Z + .03)]
    for s in (-1, 1): g.cone(.034, .006, .055, (X - .125 + s * .048, Y - .045, Z + .135), (0, s * 14, 0), segs=4)
    for u, v in zip(q, q[1:]): g.membro(u, v, .030, segs=5)
    g.fim(bevel=0); w = G_('creme', 'focinho'); w.bola(.034, (X - .135, Y - .132, Z + .058), (1.2, .6, .8), irr=0); w.fim(bevel=0); o = G_('olho', 'olhos'); [o.membro((X - .135 + s * .022, Y - .137, Z + .092), (X - .135 + s * .055, Y - .122, Z + .090), .007, segs=4) for s in (-1, 1)]; o.fim(bevel=0)


EIXO_CATA = (0, -.11, 1.06)


def catavento_base():
    """Mastro com laco e um montinho florido no pe."""
    p = G_('madeira', 'mastro'); p.membro((0, 0, -.02), (0, 0, 1.12), .046, .036, segs=6); p.membro((0, .02, 1.06), (0, -.075, 1.06), .028, segs=5); p.fim(); t = G_('ouro', 'pontinha'); t.bola(.055, (0, 0, 1.16), irr=0); t.fim()
    l = G_('petala', 'laco'); [l.bola(.060, (s * .062, -.045, .60), (1.15, .5, .78), (0, s * 22, 0), irr=0) for s in (-1, 1)]; l.bola(.030, (0, -.062, .60), irr=0); [l.membro((s * .012, -.05, .59), (s * .055, -.06, .47), .020, .026, segs=4) for s in (-1, 1)]; l.fim(bevel=0)
    m = G_('terra_media', 'monte'); m.bola(.19, (0, 0, .0), (1.1, 1, .42), irr=.05); m.fim(); f = G_('verde_folha', 'mato'); [f.membro(polar(.12, a, .03), polar(.21, a, .17), .032, .014, segs=4) for a in (200, 250, 300, 345)]; f.fim()
    flor_gorda((-.17, -.13, .15), 'branco', .072, 26, -10); flor_gorda((.18, -.10, .13), 'amarelo', .066, 26, 14)


def catavento_pas():
    """Cata-vento de papel gordinho, azul e amarelo. Gira no plano da tela."""
    for k in range(4):
        M = Matrix.Rotation(R(90 * k + 10), 4, 'Y') @ Matrix.Rotation(R(16), 4, 'Z'); v, t = almofada([(.0, .015), (.235, .105), (.275, .20), (.235, .32), (.13, .405), (.055, .415), (.012, .37)], .014, .034, .040)
        soltar([por_malha([tuple(M @ V(x)) for x in v], t, 'azul' if k % 2 == 0 else 'amarelo', 'papel', k, 50)], 'papel')
    c = G_('madeira2', 'pino'); c.bola(.060, (0, -.035, 0), (1, .75, 1), irr=0); c.fim()


LUZ_LAMP = (0, 0, 1.25)


def lampiao_novo():
    """Irmao do Lampiao da casa, com a luz bem em cima do poste."""
    p = G_('pedra', 'pe'); p.torno([(0, 0), (.20, 0), (.19, .07), (.11, .12), (0, .12)], segs=10); p.fim(bevel=.015); m = G_('madeira', 'poste'); m.membro((0, 0, .06), (.012, 0, .60), .064, .058, segs=8); m.membro((.012, 0, .60), (0, 0, 1.09), .058, .052, segs=8); m.torno([(0, 1.08), (.105, 1.08), (.125, 1.12), (0, 1.12)], segs=9)
    m.cone(.200, .035, .140, (0, 0, 1.375), segs=11); m.bola(.036, (0, 0, 1.525), irr=0); [m.membro(polar(.125, a, 1.11), polar(.145, a, 1.39), .014, segs=4) for a in (40, 140, 270 + 180)]; m.fim(bevel=.015)
    l = G_('luz_quente', 'vidro_aceso'); l.bola(.145, LUZ_LAMP, irr=0); l.fim(bevel=0); f = G_('verde_folha', 'hera'); q = [polar(.070, 250 + 75 * i, .12 + .105 * i) for i in range(6)]
    for i, (a, b) in enumerate(zip(q, q[1:])): f.membro(a, b, .016, segs=4); f.bola(.045, b, (1, 1, .55), (0, 40, 325 + 75 * i), irr=0)
    f.fim(bevel=0)


def anao():
    """Anao de jardim: gorro mole, barba enorme e um cogumelo de companhia."""
    b = G_('bota', 'botas'); [b.bola(.092, (s * .095, -.045, .060), (.95, 1.35, .72), irr=0) for s in (-1, 1)]; b.fim(); c = G_('azul', 'roupa'); c.torno([(0, .09), (.175, .09), (.215, .20), (.185, .36), (.11, .47), (0, .47)], segs=10)
    for s, m in ((-1, (-.235, -.105, .245)), (1, (.245, -.095, .33))): c.membro((s * .15, -.0, .385), m, .068, .064, segs=6)
    c.fim(); k = G_('bota', 'cinto'); k.torno([(.16, .195), (.222, .20), (.220, .250), (.16, .255)], segs=10); k.fim(bevel=0); o = G_('ouro', 'fivela'); o.caixa((.075, .03, .065), (0, -.215, .225)); o.fim(bevel=.01)
    M = Matrix.Translation((0, -.02, .53)) @ Matrix.Rotation(R(-14), 4, 'X'); h = G_('pele_anao', 'cabeca'); h.bola(.150, (0, 0, 0), (1, .95, .95), M=M, irr=0); h.bola(.052, (0, -.165, -.005), (1.1, 1, .95), M=M, irr=0); h.bola(.058, (-.245, -.130, .235), irr=0); h.bola(.058, (.255, -.120, .335), irr=0); h.fim()
    a = G_('barba', 'barba'); a.bola(.135, (0, -.085, -.115), (1.12, .62, 1.05), M=M, irr=.03); a.bola(.075, (0, -.115, -.225), (1, .65, 1.15), M=M, irr=0); [a.bola(.050, (s * .052, -.150, -.055), (1.35, .7, .72), (0, s * 20, 0), M=M, irr=0) for s in (-1, 1)]; a.fim(); e = G_('olho', 'olhos'); [e.bola(.021, (s * .060, -.142, .040), (.85, .6, 1.2), M=M, irr=0) for s in (-1, 1)]; e.fim(bevel=0)
    q = [V(x) for x in ((0, .02, .030), (0, .022, .075), (0, .035, .17), (.012, .052, .265), (.055, .066, .345), (.110, .062, .385), (.150, .050, .385))]; rolo(q, (.150, .178, .142, .098, .060, .038, .024), 'chapeu', 'gorro', 11, M)
    w = G_('amarelo', 'pompom'); w.bola(.040, q[-1] + V((.02, 0, .0)), M=M, irr=0); w.fim(); z = G_('creme', 'cogumelo'); z.membro((.30, -.18, .0), (.30, -.18, .11), .040, .034, segs=6); z.fim(); z = G_('petala', 'chapeu_cogumelo'); z.bola(.088, (.30, -.18, .115), (1, 1, .68), irr=0); z.fim(); z = G_('branco', 'pintas'); [z.bola(.019, (.30 + x, -.18 + y, .115 + d), irr=0) for x, y, d in ((.0, -.055, .046), (.052, -.01, .042), (-.045, .005, .046))]; z.fim(bevel=0); fosco('pintas')


# ------------------------------------------------------------------ marcas de construcao
def quadrado():
    """Plaquinha chata com moldura: o jogo pinta de verde ou vermelho por cima."""
    aneis = [(.480, .004), (.470, .040), (.400, .046), (.385, .026)]; n = 4; v, t = [], []; m = 4 * (n + 1)
    for h, z in aneis:
        r = .13 * h / .48
        for q in range(4):
            cx, cy = [(1, 1), (-1, 1), (-1, -1), (1, -1)][q]
            for i in range(n + 1): a = R(90 * q + 90 * i / n); v.append((cx * (h - r) + r * math.cos(a), cy * (h - r) + r * math.sin(a), z))
    for k in range(len(aneis) - 1):
        for i in range(m): j = (i + 1) % m; a, b = k * m, (k + 1) * m; t += [(a + i, a + j, b + j), (a + i, b + j, b + i)]
    k = (len(aneis) - 1) * m; v.append((0, 0, .026)); t += [(k + i, k + (i + 1) % m, len(v) - 1) for i in range(m)]; soltar([por_malha(v, t, 'marca', 'quadrado', 0, 60, alfa=AVISO)], 'quadrado')


# ------------------------------------------------------------------ lista
GRANDE = dict(minimo=5, aresta=.9, torto=.012, variar=.04); PEQ = dict(minimo=5)
# nome: (funcao, limite, ajustes de densidade, alcance da oclusao, 'chao', 'solta' ou 'eixo')
PECAS = {
    'Moinho': (moinho, 3000, GRANDE, .45, 'chao'), 'Moinho_pas': (moinho_pas, 900, dict(minimo=4), .25, 'eixo'), 'Moinho_rachado': (lambda: moinho(True), 3300, GRANDE, .45, 'chao'),
    'Forno': (forno, 3000, GRANDE, .45, 'chao'), 'Forno_rachado': (lambda: forno(True), 3300, GRANDE, .45, 'chao'), 'Laboratorio': (laboratorio, 3200, dict(GRANDE, minimo=4, aresta=9.), .40, 'chao'),
    **{f'Esteira_{t}_{i}': (lambda t=t, i=i: esteira(t, i), 350, PEQ, .22, 'esteira') for t in ('reta', 'esq', 'dir') for i in range(3)},
    'Irrigador': (irrigador, 700, PEQ, .25, 'chao'), 'Irrigador_cabeca': (irrigador_cabeca, 400, PEQ, .2, 'eixo'),
    'Item_fuba': (item_fuba, 260, PEQ, .14, 'solta'), 'Item_broa': (item_broa, 260, PEQ, .14, 'solta'), 'Item_doce': (item_doce, 280, PEQ, .14, 'solta'), 'Item_raspa': (item_raspa, 200, PEQ, .14, 'solta'),
    'Quadrado': (quadrado, 180, {}, .05, 'chao'), 'Alcance': (alcance, 440, {}, .02, 'chao'),
    'Besta_base': (besta_base, 330, PEQ, .25, 'chao'), 'Besta_topo_0': (lambda: besta_topo(True), 560, PEQ, .2, 'eixo'), 'Besta_topo_1': (lambda: besta_topo(False), 560, PEQ, .2, 'eixo'),
    'Besta_topo_pedra_0': (lambda: besta_topo(True, True), 760, PEQ, .2, 'eixo'), 'Besta_topo_pedra_1': (lambda: besta_topo(False, True), 760, PEQ, .2, 'eixo'),
    'Virote': (virote, 120, PEQ, .1, 'solta'), 'Virote_pedra': (lambda: virote(True), 150, PEQ, .1, 'solta'),
    'Cerca_poste': (cerca_poste, 120, dict(aresta=.45), .4, 'chao'), 'Cerca_braco': (cerca_braco, 140, {}, .4, 'chao'), 'Cerca_quebrada': (cerca_quebrada, 420, dict(minimo=4, aresta=.45), .25, 'chao'),
    'Pegada': (pegada, 220, {}, .08, 'chao'), 'Planta_comida': (planta_comida, 420, PEQ, .2, 'chao'), 'Fumaca': (fumaca, 130, {}, .1, 'solta'), 'Lasca': (lasca, 40, {}, .05, 'solta'),
    'Espantalho': (espantalho, 1000, dict(minimo=4), .25, 'chao'), 'Vaso': (vaso, 800, dict(minimo=5), .2, 'chao'), 'Banco': (banco, 850, dict(minimo=5), .2, 'chao'),
    'Catavento_base': (catavento_base, 620, dict(minimo=4), .2, 'chao'), 'Catavento_pas': (catavento_pas, 260, PEQ, .2, 'eixo'), 'Lampiao_novo': (lampiao_novo, 700, dict(minimo=4), .25, 'chao'), 'Anao': (anao, 950, dict(minimo=4), .2, 'chao'),
}


def centrar(ps):
    v = np.concatenate([p.v[np.unique(p.t)] for p in ps]); m = (v.min(0) + v.max(0)) / 2
    for p in ps: p.v = p.v - m
    return ps


def pecas(quais=None, saida=SAIDA):
    comecar(); B.E.cores.update(CORES, vidro_claro='#CDEBF2'); g = glb.Glb(); tab = {}; t0 = __import__('time').time()
    bate = lambda n: not quais or any(n == q or (q.endswith('*') and n.startswith(q[:-1])) for q in quais)
    for n, (fn, lim, aj, alc, modo) in PECAS.items():
        if not bate(n): continue
        base = '_'.join(n.split('_')[:2]) if n.startswith('Esteira') else n; semente_ = sum(map(ord, 'Esteira' if modo == 'esteira' else base)); viz = None      # esteira: a marca de dedo nao pula entre as tres
        if modo == 'esteira': limpar(); viz = modelar(lambda: vizinhas_da_esteira(n.split('_')[1]))[2]
        def faz():
            limpar(); rn = random.Random(semente_); ps = modelar(fn)[0]; ps = [uv_cubo(p, rn) for p in (centrar(ps) if modo == 'solta' else ps)]
            ps = cortar_escondidos(ps, [p for p in ps if p.nome != 'laje'], ceu=modo not in ('solta', 'eixo')); return aparar_chao(ps) if modo not in ('solta', 'eixo') else ps
        ps, d = caber(faz, lim, **aj); m = fechar(ps, alc, chao=modo not in ('solta', 'eixo'), oclusores=ps + viz if viz else None)
        if modo == 'esteira': igualar(m, n.split('_')[1])
        g.no(n, mesh=g.malha(n, m)); tab[n] = contar(ps); print(f'{n}: {tab[n]}/{lim} (densidade {d}, {__import__("time").time() - t0:.0f}s)', flush=True)
    os.makedirs(saida, exist_ok=True); arq = os.path.join(saida, 'maquinas.glb'); g.salvar(arq + '.tmp'); os.replace(arq + '.tmp', arq); return tab


def pontos(saida=SAIDA):
    """Pontos de encaixe, ja no eixo da Godot."""
    gd = lambda p: [round(p[0], 3), round(p[2], 3), round(-p[1], 3)]
    d = {'Moinho': {'pas': gd(EIXO_MOINHO), 'fumaca': gd((.05, 0, 2.15))}, 'Forno': {'fumaca': gd((.30, .42, 1.70)), 'fogo': gd((0, -.80, .75))}, 'Irrigador': {'cabeca': [0., CABECA_IRR, 0.]}, 'Besta': {'topo': [0., EIXO_BESTA, 0.]}, 'Catavento': {'pas': gd(EIXO_CATA)}, 'Lampiao_novo': {'luz': gd(LUZ_LAMP)}, 'esteira': {'altura': TAMPO}}
    arq = os.path.join(saida, 'maquinas.json')
    with open(arq + '.tmp', 'w') as f: json.dump(d, f, indent=1); f.write('\n')
    os.replace(arq + '.tmp', arq); return d


def principal():
    a = sys.argv[1:]; saida = SAIDA
    if '--saida' in a: i = a.index('--saida'); saida = a[i + 1]; del a[i:i + 2]
    if a and saida == SAIDA: sys.exit('com nomes, diga outra --saida: o arquivo do jogo tem que ter todas as pecas')
    pecas(a or None, saida); print(pontos(saida))


if __name__ == '__main__': principal()
