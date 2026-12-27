"""Personagem, vaca, plantas e cenario usados em 4 dos 5 estilos (o voxel tem os seus)."""
import math
from mathutils import Matrix, Vector as V
import base as B
from base import G, R


def personagem():
    p = B.E.corpo
    L, T, C, H, a = p['perna'], p['tronco'], p['raio'], p['cabeca'], p['membro']
    pz = L + T
    prof = (1, .82, 1)
    bota, jeans, camisa, pele = G('bota'), G('jeans'), G('camisa'), G('pele')
    for s in (-1, 1):
        x = s * C * .52
        bota.bola(a * 1.35, (x, -a * .55, a * 1.0), (1, 1.5, .85))
        bota.membro((x, 0, a), (x, 0, a * 2.4), a * 1.12, a * 1.2)
        jeans.membro((x, 0, a * 2.4), (x * .95, 0, L + .04), a * 1.08, a * 1.25)
    jeans.torno([(0, L - .05), (C * .86, L - .04), (C * 1.07, L + T * .2), (C * 1.05, L + T * .46), (0, L + T * .47)], esc=prof)
    jeans.caixa((C * 1.15, C * .16, T * .46), (0, -C * .82, L + T * .6), (-6, 0, 0), (.86, 1))
    for s in (-1, 1):
        jeans.membro((s * C * .48, -C * .8, L + T * .8), (s * C * .55, -C * .1, pz * 1.01), a * .28)
        jeans.membro((s * C * .55, -C * .1, pz * 1.01), (s * C * .4, C * .84, L + T * .45), a * .28)
    jeans.fim()
    bota.fim()
    camisa.torno([(0, L + T * .3), (C * 1.0, L + T * .3), (C * 1.0, L + T * .6), (C * .88, L + T * .86), (C * .42, pz), (0, pz * 1.005)], esc=prof)
    # braco direito segura a enxada; o esquerdo acena
    od, cd, md = V((-C * .85, 0, L + T * .84)), V((-C * 1.55, -.03, L + T * .5)), V((-C * 1.75, -C * 1.1, L + T * .58))
    oe, ce, me = V((C * .85, 0, L + T * .84)), V((C * 1.75, -.03, L + T * .72)), V((C * 2.15, -C * .5, L + T * 1.28))
    for o, c, m in ((od, cd, md), (oe, ce, me)):
        camisa.membro(o, c, a * 1.02, a * .95)
        camisa.membro(c, c.lerp(m, .32), a * .98, a * .98)
        pele.membro(c.lerp(m, .3), m, a * .74, a * .68)
        pele.bola(a * 1.08, m)
    camisa.fim()
    hz = pz + H * .86
    pele.membro((0, 0, pz * .97), (0, 0, hz), a * .9)
    pele.bola(H, (0, 0, hz), (1, .95, .98), irr=0)
    for s in (-1, 1): pele.bola(H * .2, (s * H * .97, -.01, hz - H * .05), (.6, .9, 1.1))
    pele.bola(H * .13, (0, -H * .97, hz - H * .14))
    pele.fim(fundir=0)
    lenco = G('vermelho', 'lenco')
    lenco.torno([(C * .46, pz * .965), (C * .66, pz * .985), (C * .58, pz * 1.03), (C * .4, pz * 1.045)], esc=prof)
    lenco.cone(C * .3, .01, C * .55, (0, -C * .56, pz * .99), (165, 0, 0), segs=4 if not B.E.liso else None)
    lenco.fim()
    cab = G('cabelo')
    cab.bola(H * 1.07, (0, H * .17, hz + H * .1), (1, .95, 1), irr=0)
    for x, z, r in ((-.62, .47, .33), (-.2, .56, .36), (.27, .55, .36), (.66, .44, .32)):
        cab.bola(H * r, (H * x, -H * (.78 - abs(x) * .42), hz + H * z), (1, .7, .85))
    for s in (-1, 1): cab.bola(H * .24, (s * H * .9, -H * .16, hz + H * .16), (.6, .9, 1.5))
    cab.fim()
    olho, br = G('olho'), G('branco', 'brilho')
    for s in (-1, 1):
        olho.bola(H * p['olho'], (s * H * .36, -H * .885, hz + H * .02), (.72, .35, 1.25), irr=0)
        if B.E.liso: br.bola(H * p['olho'] * .34, (s * H * .36 - H * .04, -H * .925, hz + H * .02 + H * p['olho'] * .5), irr=0)
    for s in (-1, 1):
        olho.membro((s * H * .24, -H * .92, hz + H * .3), (s * H * .5, -H * .84, hz + H * .27), H * .035)
    pts = [V((H * x, -H * .95 * math.sqrt(1 - x * x - z * z) - H * .015, hz - H * z)) for x, z in ((-.24, .32), (-.13, .4), (0, .43), (.13, .4), (.24, .32))]
    for u, v in zip(pts, pts[1:]): olho.membro(u, v, H * .028)
    olho.fim(contorno=False)
    br.fim(contorno=False)
    bl = G('bochecha')
    for s in (-1, 1): bl.bola(H * .13, (s * H * .6, -H * .74, hz - H * .2), (1, .4, .7), (0, 0, s * 35), irr=0)
    bl.fim(contorno=False)
    # chapeu inclinado para tras, para o rosto aparecer na camera de cima
    M = Matrix.Translation((0, H * .16, hz + H * .52)) @ Matrix.Rotation(R(-20), 4, 'X')
    pal = G('palha')
    pal.torno([(0, 0), (H * 1.0, 0), (H * 1.6, -H * .03), (H * 1.82, H * .1), (H * 1.8, H * .17), (H * 1.55, H * .06), (H * 1.0, H * .12), (0, H * .12)], M=M)
    pal.torno([(H * 1.02, H * .05), (H * .97, H * .52), (H * .8, H * .74), (H * .4, H * .8), (0, H * .76)], M=M)
    pal.fim()
    fx = G('vermelho', 'fita')
    fx.torno([(H * 1.0, H * .08), (H * 1.075, H * .1), (H * 1.05, H * .33), (H * .97, H * .34)], M=M)
    fx.fim()
    cabo, fer = G('madeira', 'cabo'), G('metal')
    q = md + V((0, 0, 0))
    topo = V((q.x - .03, q.y - .02, pz + H * 1.25))
    cabo.membro((q.x + .02, q.y, .03), topo, a * .36)
    fer.caixa((a * 1.1, a * 1.0, a * .95), topo - V((0, 0, a * .35)))
    fer.caixa((a * 3.2, a * .42, a * 3.0), topo + V((0, -a * 1.3, -a * 1.25)), (-22, 0, 0), (.72, 1))
    cabo.fim(); fer.fim()


def vaca():
    g = 1.18 if B.E.tipo == 'massinha' else 1.0
    lp = not B.E.liso
    q = .86
    c = G('vaca')
    c.bola(1, (0, 0, .86), (.82, .46, .46), quad=q)
    for x in (-.5, .48):
        for y in (-.24, .24): c.membro((x, y, .62), (x, y, .16), .135, .1)
    cz = 1.2
    c.membro((.6, 0, 1.0), (.88, 0, cz), .27 * g, .22 * g)
    c.bola(.3 * g, (.98, 0, cz), (1.0, .88, .95), quad=q)
    c.membro((-.78, 0, 1.08), (-.92, .02, .62), .04)
    c.fim(fundir=.045)
    esc = G('olho', 'cascos')
    for x in (-.5, .48):
        for y in (-.24, .24): esc.cone(.12, .105, .15, (x, y, 0))
    esc.bola(.085, (-.93, .02, .56), (1, 1, 1.5))
    esc.fim()
    ro = G('rosa')
    ro.bola(.215 * g, (.98 + .23 * g, 0, cz - .1 * g), (.72, 1.12, .78), quad=q)
    ro.bola(.2, (-.28, 0, .5), (1.1, .9, .7))
    ro.fim()
    ol, br = G('olho'), G('branco', 'brilho')
    for s in (-1, 1):
        ol.bola(.055 * g, (.98 + .17 * g, s * .2 * g, cz + .08 * g), (.8, .7, 1.25), irr=0)
        ol.bola(.028 * g, (.98 + .38 * g, s * .09 * g, cz - .05 * g), irr=0)
        if B.E.liso: br.bola(.02 * g, (.98 + .2 * g, s * .225 * g, cz + .12 * g), irr=0)
    ol.fim(contorno=False); br.fim(contorno=False)
    or_, ch = G('vaca2', 'orelhas'), G('chifre')
    for s in (-1, 1):
        or_.bola(.15 * g, (.9, s * .36 * g, cz + .1 * g), (.5, 1.1, .5), (s * -18, 0, 0))
        ch.membro((.93, s * .15 * g, cz + .22 * g), (.95, s * .24 * g, cz + .42 * g), .055 * g, .02)
    or_.fim(); ch.fim()
    co = G('vermelho', 'coleira')
    M = Matrix.Translation((.73, 0, 1.08)) @ Matrix.Rotation(R(52), 4, 'Y')
    co.torno([(.25 * g, -.05), (.3 * g, -.03), (.3 * g, .04), (.25 * g, .05)], M=M); co.fim()
    s = G('ouro', 'sino')
    s.torno([(0, 0), (.1, 0), (.075, .11), (.03, .15), (0, .15)], pos=(.93, 0, .7)); s.fim()


def milho():
    t = G('milho_folha', 'talo'); t.membro((0, 0, 0), (0, 0, 1.25), .05, .035); t.fim()
    f = G('milho_folha')
    for i in range(7):
        f.folha((0, 0, .14 + i * .155), i * 137, .62 - i * .03, .085 if B.E.tipo != 'massinha' else .11, .52, .72)
    f.fim()
    e, h = G('amarelo', 'espiga'), G('verde_claro', 'palha_espiga')
    for az, z in ((-75, .62), (110, .78)):
        d = V((math.cos(R(az)), math.sin(R(az)), 0))
        a = V((0, 0, z)) + d * .06; b = a + d * .13 + V((0, 0, .3))
        e.membro(a, b, .078, .05); h.membro(a - V((0, 0, .02)), a.lerp(b, .45), .09, .092)
    e.fim(); h.fim()
    p = G('palha', 'pendao')
    for az in (0, 120, 240): p.membro((0, 0, 1.22), (.12 * math.cos(R(az)), .12 * math.sin(R(az)), 1.46), .022, .012)
    p.fim()


def abobora():
    a = G('laranja', 'abobora')
    n = [(0, .05), (.2, .015), (.33, .1), (.37, .22), (.32, .34), (.18, .42), (0, .39)]
    a.torno(n, segs=10 if not B.E.liso else 48, gomos=5 if not B.E.liso else 8, amp=.13); a.fim(bevel=0)
    t = G('madeira', 'cabinho'); t.membro((0, 0, .37), (.05, -.02, .53), .045, .035); t.fim()
    f = G('verde_folha')
    for az, c in ((200, .5), (325, .46), (80, .5), (20, .42)):
        f.folha((.1 * math.cos(R(az)), .1 * math.sin(R(az)), .06), az, c, .16, .3, .3, n=4, dobra=.35)
    f.fim()


def repolho():
    m = G('verde_claro', 'miolo'); m.bola(.2, (0, 0, .2), (1, 1, .9)); m.fim()
    f = G('repolho')
    for k, (n, c, l, s, z) in enumerate(((6, .42, .19, .16, .05), (5, .33, .17, .34, .06))):
        for i in range(n): f.folha((0, 0, z), i * 360 / n + k * 31, c, l, s, .08, n=4, dobra=.45)
    f.fim()


def arvore(copa='copa', fruta=None, ipe=False):
    t = G('tronco')
    t.membro((0, 0, -.05), (.04, 0, .8), .23, .15); t.membro((.04, 0, .75), (-.05, 0, 1.6), .16, .11)
    t.membro((.02, 0, .95), (.5, -.1, 1.6), .1, .06); t.membro((0, 0, .9), (-.5, .1, 1.55), .1, .06)
    t.fim()
    c = G(copa)
    bolas = [((0, 0, 2.05), .82), ((.62, -.12, 1.75), .56), ((-.62, .05, 1.7), .58), ((.15, -.55, 1.62), .52), ((-.1, .5, 1.75), .55), ((.1, .05, 2.55), .52)]
    if ipe: bolas = [((.05, 0, 2.15), .66), ((.7, -.2, 1.85), .5), ((-.68, .1, 1.85), .5), ((-.2, -.5, 1.75), .42), ((.2, .5, 2.0), .46), ((-.1, 0, 2.7), .42)]
    for p, r in bolas: c.bola(r, p, (1, 1, .86))
    c.fim(fundir=.09)
    if B.E.tipo in ('toon', 'pixel'):       # tufos de folha para quebrar o liso
        h = G(copa + '_luz')
        for (x, y, z), r in bolas:
            for i in range(9):
                az, el = B.RNG.uniform(-150, -10), B.RNG.uniform(15, 70)
                d = V((math.cos(R(az)) * math.cos(R(el)), math.sin(R(az)) * math.cos(R(el)), math.sin(R(el)) * .86))
                h.bola(r * B.RNG.uniform(.13, .22), V((x, y, z)) + d * r * .94, (1.25, 1, .55))
        h.fim(contorno=False)
    if fruta:
        f = G(fruta, 'frutas')
        for x, y, z in ((.5, -.62, 1.75), (-.45, -.5, 1.95), (.1, -.98, 1.7), (.82, -.5, 2.0), (-.85, -.4, 1.65), (.15, -.72, 2.3)):
            f.bola(.11, (x, y, z), (1, 1, 1.15))
        f.fim()


def arbusto():
    c = G('copa')
    for p, r in (((0, 0, .3), .42), ((.36, -.05, .22), .3), ((-.35, .03, .24), .32)): c.bola(r, p, (1, 1, .85))
    c.fim(fundir=.05)


def casa():
    W, D, A = 3.5, 2.5, 1.95
    p = G('pedra', 'base'); p.caixa((W + .24, D + .24, .3), (0, 0, .12)); p.fim()
    w = G('cal', 'paredes'); w.caixa((W, D, A), (0, 0, .2 + A / 2))
    zt, alt = .2 + A, 1.35
    bm = w.bm
    vs = [bm.verts.new(c) for c in ((-W / 2, -D / 2, zt), (-W / 2, D / 2, zt), (-W / 2, 0, zt + alt), (W / 2, -D / 2, zt), (W / 2, D / 2, zt), (W / 2, 0, zt + alt))]
    for f in ((0, 1, 2), (3, 5, 4), (0, 2, 5, 3), (1, 4, 5, 2), (0, 3, 4, 1)): bm.faces.new([vs[i] for i in f])
    w.fim()
    # telhado colonial: fileiras de telhas
    ang = math.degrees(math.atan2(alt, D / 2))
    comp = math.hypot(alt, D / 2) + .42
    n, m = (9, 3) if B.E.tipo in ('lowpoly', 'massinha') else (14, 5)
    tl = G('telha'); lg = (W + .7) / n
    for lado in (-1, 1):
        for i in range(n):
            x = -(W + .7) / 2 + lg * (i + .5)
            for j in range(m):
                t0 = comp * (j + 1) / m
                y = lado * t0 * math.cos(R(ang)); z = zt + alt + .1 - t0 * math.sin(R(ang)) + .05 * j / m
                h = comp / m * 1.12
                M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(R(-lado * -(90 - ang)), 4, 'X')
                if B.E.tipo == 'lowpoly': tl.caixa((lg * .95, .13, h), (0, 0, h / 2), (lado * 4, 0, 0), M=M)
                else: tl.cone(lg * .56, lg * .47, h, (0, 0, 0), (lado * 4, 0, 0), segs=12, M=M)
    if B.E.tipo == 'pixel':       # sombra entre as fileiras, para ler em baixa resolucao
        s = G('telha2', 'fileiras')
        for j in range(m):
            t0 = comp * (j + 1) / m - .03
            for i in range(n):
                x = -(W + .7) / 2 + lg * (i + .5)
                s.caixa((lg * .8, .075, .06), (x, -t0 * math.cos(R(ang)), zt + alt + .1 - t0 * math.sin(R(ang)) + lg * .62), (ang, 0, 0))
        s.fim()
    tl.fim(bevel=.03 if B.E.tipo == 'massinha' else 0, contorno=.7)
    cu = G('telha2', 'cumeeira'); cu.membro((-(W + .75) / 2, 0, zt + alt + .16), ((W + .75) / 2, 0, zt + alt + .16), .14, segs=8 if not B.E.liso else None); cu.fim()
    az = G('azul', 'esquadrias'); y = -D / 2
    az.caixa((.82, .12, 1.42), (-.1, y - .02, .92))
    vd = G('vidro'); br = G('cal', 'caixilho')
    for x in (-1.2, 1.1):
        az.caixa((.6, .1, .7), (x, y - .01, 1.12))
        for s in (-1, 1): az.caixa((.2, .06, .68), (x + s * .4, y - .05, 1.12), (0, 0, s * -14))
        vd.caixa((.45, .06, .54), (x, y - .05, 1.12))
        br.caixa((.05, .05, .54), (x, y - .09, 1.12)); br.caixa((.45, .05, .05), (x, y - .095, 1.12))
    az.fim(); vd.fim(contorno=False); br.fim(contorno=False)
    po = G('azul2', 'porta'); po.caixa((.6, .06, 1.24), (-.1, y - .08, .86)); po.fim(contorno=False)
    ma = G('ouro', 'macaneta'); ma.bola(.05, (.1, y - .13, .86)); ma.fim(contorno=False)
    st = G('pedra', 'degrau'); st.caixa((1.1, .5, .16), (-.1, y - .3, .08)); st.fim()
    ch = G('tijolo', 'chamine'); ch.caixa((.46, .46, 1.3), (1.05, .45, zt + 1.15)); ch.caixa((.58, .58, .16), (1.05, .45, zt + 1.8)); ch.fim()


def torre():
    """Torre de vigia com besta: a parte tower defense."""
    m, e = G('madeira'), G('madeira2', 'tabuas')
    A = 2.15
    for x in (-1, 1):
        for y in (-1, 1): m.membro((x * .72, y * .72, 0), (x * .52, y * .52, A), .085, .075, segs=8 if B.E.liso else 5)
    for z0, z1 in ((.35, 1.05), (1.15, 1.85)):
        for s in (-1, 1):
            k0, k1 = .72 - .2 * z0 / A, .72 - .2 * z1 / A
            m.membro((-s * k0, -k0, z0), (s * k1, -k1, z1), .04, segs=6)
            m.membro((-k0, s * k0, z0), (-k1, -s * k1, z1), .04, segs=6)
    for i in range(6): e.caixa((.235, 1.5, .1), (-.625 + i * .25, 0, A + .05))
    for x in (-1, 1):
        for y in (-1, 1): m.caixa((.1, .1, .5), (x * .68, y * .68, A + .32))
    for s in (-1, 1):
        e.caixa((1.46, .06, .1), (0, s * .68, A + .5)); e.caixa((.06, 1.46, .1), (s * .68, 0, A + .5))
    b, f = G('madeira2', 'besta'), G('metal', 'arco')
    b.cone(.17, .12, .5, (0, .05, A + .1)); b.caixa((.17, 1.25, .15), (0, -.08, A + .68), (8, 0, 0))
    arco = [V((x, -.5 + .5 * abs(x) ** 1.5, A + .76)) for x in (-.72, -.4, 0, .4, .72)]
    for u, v in zip(arco, arco[1:]): f.membro(u, v, .055, segs=8 if B.E.liso else 5)
    f.cone(.075, .005, .25, (0, -.72, A + .78), (90, 0, 0))
    c = G('branco', 'corda')
    for s in (0, 4): c.membro(arco[s], (0, .3, A + .76), .016, segs=5)
    fl = G('branco', 'flecha'); fl.membro((0, .3, A + .78), (0, -.72, A + .78), .025, segs=6)
    m.fim(); e.fim(); b.fim(); f.fim(); c.fim(contorno=False); fl.fim(contorno=False)
    h = G('madeira', 'mastro'); h.membro((.68, .68, A + .5), (.68, .68, A + 1.7), .035, segs=6); h.fim()
    w = G('vermelho', 'bandeira'); w.caixa((.72, .05, .42), (.68 + .38, .68, A + 1.45), (0, 6, 0)); w.fim()


def esteira(n=4):
    """Esteira levando a colheita para a maquina: a parte automacao."""
    L = n * .95
    a, b = G('metal2', 'estrutura'), G('borracha')
    for s in (-1, 1):
        a.caixa((L, .08, .17), (L / 2, s * .34, .46))
        for i in range(n + 1): a.caixa((.08, .08, .42), (max(.08, min(L - .08, i * .95)), s * .34, .21))
    b.caixa((L, .58, .07), (L / 2, 0, .47)); b.fim(contorno=False); a.fim()
    r = G('metal', 'roletes')
    for i in range(int(L / .3)): r.membro((.15 + i * .3, -.27, .5), (.15 + i * .3, .27, .5), .022, segs=6)
    r.fim(contorno=False)
    cx = G('madeira2', 'caixotes')
    for x in (.55, 1.75, 2.95):
        cx.caixa((.54, .48, .08), (x, 0, .56))
        for s in (-1, 1): cx.caixa((.56, .05, .26), (x, s * .23, .65)); cx.caixa((.05, .48, .26), (x + s * .26, 0, .65))
    cx.fim()
    for cor, x in (('laranja', .55), ('amarelo', 1.75), ('laranja', 2.95)):
        g = G(cor, 'carga')
        for dx, dy, r in ((-.11, -.08, .13), (.12, .07, .13), (.1, -.11, .11), (-.1, .1, .12)): g.bola(r, (x + dx, dy, .75))
        g.fim(contorno=.7)


def maquina():
    m, e, v = G('azul', 'maquina'), G('metal2'), G('ouro', 'detalhes')
    m.caixa((1.25, 1.15, 1.15), (0, 0, .68)); e.caixa((1.4, 1.3, .16), (0, 0, .08)); e.caixa((1.38, 1.28, .12), (0, 0, 1.29))
    e.torno([(.16, 0), (.18, .1), (.46, .5), (.5, .56), (.42, .56), (.12, .15)], pos=(-.22, .1, 1.33))
    e.cone(.1, .1, .85, (.45, .3, 1.3)); e.cone(.15, .15, .1, (.45, .3, 2.1))
    M = Matrix.Translation((-.22, -.6, .72)) @ Matrix.Rotation(R(90), 4, 'X')
    v.cone(.24, .24, .09, (0, 0, 0), M=M)
    for i in range(8): v.caixa((.11, .11, .085), (.27 * math.cos(R(i * 45)), .27 * math.sin(R(i * 45)), .045), (0, 0, i * 45), M=M)
    e.cone(.08, .08, .12, (0, 0, 0), M=M)
    v.bola(.075, (.36, -.6, .98)); m.fim(); e.fim(); v.fim()
    g = G('vermelho', 'botao'); g.bola(.075, (.36, -.6, .74)); g.fim()


def poste(m=None):
    g = m or G('madeira2', 'poste')
    g.caixa((.13, .13, .85), (0, 0, .42), topo=(.8, .8))
    if not m: g.fim()


def cerca():
    m = G('madeira2', 'cerca')
    poste(m)
    for z in (.35, .64): m.caixa((1.2, .06, .12), (.6, -.05, z), (0, B.RNG.uniform(-2, 2), 0))
    m.fim()


def pedra():
    p = G('pedra'); p.bola(.26, (0, 0, .1), (1.2, .95, .7), irr=.06); p.bola(.15, (.3, -.1, .06), (1, 1, .75), irr=.06); p.fim()


def tufo():
    f = G('grama_luz', 'tufo')
    if B.E.tipo == 'massinha':
        for i, (x, y) in enumerate(((0, 0), (.09, .03), (-.08, .04))): f.membro((x, y, 0), (x * 1.8, y * 1.6, .2 - i * .03), .045, .022)
        f.fim()
    else:
        for i in range(5): f.folha((0, 0, 0), i * 72 + 20, .13, .028, .26, .04, n=2, dobra=0)
        f.fim(contorno=False)


def flor(cor):
    f = G('verde_folha', 'cabo'); f.membro((0, 0, 0), (0, 0, .2), .015, segs=5); f.fim(contorno=False)
    p = G(cor, 'petalas')
    for i in range(5): p.bola(.05, (.062 * math.cos(R(i * 72)), .062 * math.sin(R(i * 72)), .22), (1, 1, .5), irr=0, sub=1)
    p.fim(contorno=False)
    c = G('amarelo', 'miolo'); c.bola(.035, (0, 0, .245), irr=0, sub=1); c.fim(contorno=False)


def canteiro(n=5, passo=.95):
    t = G('terra'); L = n * passo
    t.caixa((L, .74, .16), (0, 0, .06), topo=(.97, .7)); t.fim(contorno=.8)
    s = G('terra2', 'sulcos')
    for i in range(n * 2): s.bola(.05, (-L / 2 + .25 + i * passo / 2, B.RNG.uniform(-.3, .3), .13), (1.4, 1, .6))
    s.fim(contorno=False)


def lago():
    b = [(-1.6, -.2), (-1.0, .75), (.1, .95), (1.2, .7), (1.7, -.1), (1.0, -.85), (-.2, -.95), (-1.2, -.85)]
    m = G('areia', 'margem'); m.mancha([(x * 1.17, y * 1.22) for x, y in b], 0, .035); m.fim(bevel=.02 if B.E.bevel else 0, contorno=False)
    a = G('agua'); a.mancha(b, .01, .04); a.fim(bevel=0, contorno=False)
    if B.E.tipo in ('toon', 'pixel'):
        l = G('agua_luz')
        for x, y, w in ((-.6, .35, .5), (.35, .1, .7), (-.2, -.45, .45), (.8, -.35, .3)): l.caixa((w, .05, .012), (x, y, .055))
        l.fim(contorno=False)
    v = G('verde_folha', 'vitoria_regia')
    for x, y, r in ((.75, .35, .25), (1.1, .02, .18), (-.95, -.25, .23)): v.cone(r, r * 1.05, .035, (x, y, .05))
    v.fim(contorno=.6)
    f = G('rosa', 'flor_agua'); f.bola(.09, (.75, .35, .13), (1, 1, .8)); f.fim(contorno=.6)
