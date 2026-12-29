"""As casas do Mestre Joao e das tres familias que produzem, e os puxadinhos de barro que ele faz nelas (vao em casas.glb, gerado por casas.py).

`Casa_<id>_mais_1` a `_3` tem a mesma origem da casa e se somam por cima dela, nesta ordem: quartinho a direita, segundo andar atras, varanda e chamine
a esquerda. Por isso a casa deixa livres as duas faixas do lado (|x| > .9, atras da parede da frente) e o fundo do telhado.
Tudo que e do Joao e de barro com marca de dedo, para se ver o que cresceu; a barra de baixo toma a cor da casa.
"""
from casas import *
from casas import ponto, PONTOS
from fazenda import UMIDA
from vaca import campo, manchar

MAIS_CORES = dict(barro_joao='#C98256', puxado='#D0915F', puxado2='#B87849', puxado3='#E2AC7C', barro_fresco='#A9683F', crista='#E2463F', crista2='#F0695A', bico='#F5A92E', bico2='#E08A1C', pena1='#FFF1D8', pena2='#F3CB85', pena3='#E0A04B', pena4='#C37A32', ninho='#E9C15F', ninho2='#CF9B3C', ovo='#FFF1DC', ovo2='#F3C9A0',
                  couro='#FFF9EE', malha_vaca='#54403A', malha_vaca2='#6B544B', topete='#B87646', focinho='#F3A5A0', focinho2='#C9696B', chifre='#F2DDB2', chifre2='#A97F55', sino='#EDB62F', coleira='#C8405A', leite='#FFFDF6', lata='#C3D0DA', la='#FFF6E6', la2='#E3D2B4', cara_ovelha='#9A6B56', cara_ovelha2='#D79A92',
                  gorro='#7E62B8', gorro2='#F6E9D2', pompom='#F2BE3C', cachecol='#3FA796', cachecol2='#F6E9D2', lousa='#35564B', giz='#FFF6E6', cobertor='#E8628F')
CORES.update(MAIS_CORES)


# ------------------------------------------------------------------ jeitos de fazer
def escavar(ob, faz, cor_dentro=None, qual=0):
    """Fura uma peca de verdade: tira dela o volume que `faz(g)` desenha. A parede do furo fica com `cor_dentro`."""
    p = lista(ob)[qual]; g = G_('carvao', 'broca'); faz(g); b = g.fim(bevel=0); q = lista(b)[0] if len(lista(b)) == 1 else fundir_prims(lista(b), .03, 400, 'carvao', 'broca')
    def obj(p): me = bpy.data.meshes.new('t'); me.from_pydata([tuple(x) for x in p.v], [], [tuple(map(int, x)) for x in p.t]); o = bpy.data.objects.new('t', me); bpy.context.scene.collection.objects.link(o); return o
    broca = obj(q); v, t = massa._avaliar(p.v, p.t, ('BOOLEAN', dict(object=broca, operation='DIFFERENCE', solver='EXACT'))); me = broca.data; bpy.data.objects.remove(broca); bpy.data.meshes.remove(me); del REG[b.name]
    novo = Prim(v, t, p.cor[0], p.nome, p.i, p.suave, cn=normais(v, t, 40), alfa=p.alfa[0]); novo.nomecor, novo.tinge = p.nomecor, p.tinge
    if cor_dentro:
        fora = BVHTree.FromPolygons(p.v.tolist(), p.t.tolist()); m = v[t].mean(1); n = uni(np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]) + 1e-12)
        d = np.array([(lambda r: r[3] > .004 or abs(r[1].dot(V(k))) < .9)(fora.find_nearest(V(x))) for x, k in zip(m, n)]); a, c = novo.copia(~d), novo.copia(d); c.cor = np.broadcast_to(cor(cor_dentro), c.cor.shape).copy(); c.tinge = float(cor_dentro.startswith('tinge')); c.nome = 'furo'; REG[ob.name] = lista(ob)[:qual] + [a, c] + lista(ob)[qual + 1:]
    else: REG[ob.name] = lista(ob)[:qual] + [novo] + lista(ob)[qual + 1:]
    return ob


def dedadas(bv, itens, cor_, nome='dedada', n=8):
    """Marcas de dedo: gotinhas compridas e fundas, coladas na curva. itens = [(ponto de fora, direcao, meio comprimento, meia largura, giro)]."""
    ps = []
    for i, (o, d, a, b, g) in enumerate(itens):
        d = V(d).normalized(); c, m, _, _ = bv.ray_cast(V(o), d)
        if c is None: continue
        m = m if m.dot(d) < 0 else -m; u = V((0, 0, 1)).cross(m); u = u.normalized() if u.length > .1 else V((1, 0, 0)); w = m.cross(u); g = R(g); v = []
        for k in range(n): q = 2 * math.pi * k / n; x, y = a * math.cos(q), b * math.sin(q); p = c + u * (x * math.cos(g) - y * math.sin(g)) + w * (x * math.sin(g) + y * math.cos(g)); h, _, _, _ = bv.ray_cast(p + m * .3, -m); v.append((h or p) + m * .006)
        v.append(c + m * .010); ps.append(por_malha([tuple(x) for x in v], [(k, (k + 1) % n, n) for k in range(n)], cor_, nome, i, 180))
    soltar(ps, nome)


def em_volta(c, r, zs, azs, a=.10, b=.035, seme=0, giro=8):
    """Itens de `dedadas` em fiadas, desencontradas como tijolo, em volta de um eixo em pe."""
    rn = random.Random(seme); out = []
    for i, z in enumerate(zs):
        passo = azs[2]; az = azs[0] + (passo / 2 if i % 2 else 0)
        while az <= azs[1]: q = R(az + rn.uniform(-4, 4)); out.append((V((c[0] + r * math.cos(q), c[1] + r * math.sin(q), z + rn.uniform(-.02, .02))), (-math.cos(q), -math.sin(q), 0), a * rn.uniform(.8, 1.15), b, rn.uniform(-giro, giro))); az += passo
    return out


def roliço(perfil, cor_, pos=(0, 0, 0), esc=(1, 1), segs=18, nome='barro', torto=.02, suave=50, listras=None):
    """Torno de lados certos e contorno torto, como massa enrolada a mao: a base de toda parede redonda daqui."""
    ps = []; v, t, c = [], [], []; m = segs
    for r, z in perfil:
        if r < 1e-5: v += [(pos[0], pos[1], pos[2] + z)] * m; continue
        for j in range(m): a = 2 * math.pi * j / m; k = r * (1 + torto * 2 * rn3((math.cos(a) * 1.6, math.sin(a) * 1.6, z * 1.8), 1, 3)); v.append((pos[0] + k * math.cos(a) * esc[0], pos[1] + k * math.sin(a) * esc[1], pos[2] + z))
    for i, (a, b) in enumerate(zip(perfil, perfil[1:])):
        for j in range(m):
            p, q = i * m + j, i * m + (j + 1) % m; f = ([] if a[0] < 1e-5 else [(p, q, q + m if b[0] > 1e-5 else p + m)]) + ([] if b[0] < 1e-5 else [(p, q + m, p + m)]); t += f; c += [listras[i] if listras else cor_] * len(f)
    p = por_malha(v, t, cor_, nome, 0, suave)
    if listras: p.cor = np.array([cor(x) for x in c])
    ps.append(p); soltar(ps, nome); return [o for o in B.COL.objects if o.name.startswith(nome)][-1]


def rolos(raio, z0, z1, n, gordo=.042, fundo=.016, passos=1):
    """Perfil de parede feita de rolos de massa empilhados, todos da mesma grossura mesmo onde a cupula deita. Devolve (perfil, meio de cada rolo, topo)."""
    zs = np.linspace(z0, z1, 400); P = np.stack([np.array([raio(z) for z in zs]), zs], 1); P[-1, 0] = 0; c = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); em = lambda s: np.array([np.interp(s, c, P[:, 0]), np.interp(s, c, P[:, 1])])
    def fora(s, k): d = em(min(s + .02, c[-1])) - em(max(s - .02, 0)); d /= np.linalg.norm(d); p = em(s) + np.array([d[1], -d[0]]) * k; return (max(p[0], 0), p[1])
    L = c[-1] / n; per = [(0, z0), fora(0, -fundo)]
    for i in range(n): per += [fora((i + .5) * L, gordo)] + ([fora((i + 1) * L, -fundo)] if i < n - 1 else [])
    return per + [(0, z1 + gordo * .5)], [fora((i + .5) * L, 0) for i in range(n)], z1


def polegadas(c, meio, azs, passo, seme=0, a=.085, b=.034):
    """O dedo que puxa um rolo para cima do outro: riscos em pe, um pouco tortos, na emenda de cada fiada."""
    rn = random.Random(seme); out = []
    for i, ((r, z), (r2, z2)) in enumerate(zip(meio, meio[1:])):
        rm, zm = (r + r2) / 2, (z + z2) / 2; n = V((z2 - z, 0, r - r2)).normalized(); q = passo / rm; az = R(azs[0]) + (q / 2 if i % 2 else 0)
        while az <= R(azs[1]):
            k = az + rn.uniform(-.15, .15) * q; d = V((n.x * math.cos(k), n.x * math.sin(k), n.z)); p = V((c[0] + rm * math.cos(k), c[1] + rm * math.sin(k), zm)); out.append((p + d * .5, tuple(-d), a * rn.uniform(.8, 1.2), b, 90 + rn.uniform(-16, 16))); az += q
    return out


def soldar(ob):
    """Junta vertices no mesmo lugar: quem vai ser furado precisa ser um solido fechado."""
    p = lista(ob)[0]; _, um, inv = np.unique(np.round(p.v, 5), axis=0, return_index=True, return_inverse=True); p.v = p.v[um]; p.t = inv.reshape(-1)[p.t]; ok = (p.t[:, 0] != p.t[:, 1]) & (p.t[:, 1] != p.t[:, 2]) & (p.t[:, 0] != p.t[:, 2]); p.t, p.cor, p.alfa, p.cn = p.t[ok], p.cor[ok], p.alfa[ok], p.cn[ok]; return ob


def balde(x, y, r, dentro='barro_fresco', z=0, giro=0, cor_='metal', alca=True, segs=9):
    """Balde de obra com a massa passando da boca."""
    gira([(0, 0), (r * .80, 0), (r, r * 1.6), (r * .80, r * 1.62), (0, r * 1.45)], cor_, aqui(x, y, z, 0, 0, giro), segs, 'balde', 50); tipo([o for o in B.COL.objects if o.name.startswith('balde')][-1])
    g = G_(dentro, 'massa_balde'); g.bola(r * .80, (x, y, z + r * 1.55), (1, 1, .55), irr=.06); g.fim()
    if alca: M = aqui(x, y, z, 0, 0, giro); tubo([M @ V((r * .98 * math.cos(a), -r * .55 * math.sin(a), r * 1.6 + r * .75 * math.sin(a))) for a in np.linspace(0, math.pi, 6)], r * .09, 'madeira', 4, 'alca')


def tijolinhos(itens, cor_='tijolo', l=(.24, .13, .105)): g = G_(cor_, 'tijolos'); [g.caixa(l, (x, y, z + l[2] / 2), (0, 0, a)) for x, y, z, a in itens]; g.fim(bevel=.025)


# ------------------------------------------------------------------ a casa do Mestre Joao
def casa_joao():
    """O ninho: forno redondo de barro enrolado, boca em meia-lua com a parede de dentro, andaime, roldana e baldes. Ele nunca termina: o ultimo rolo ainda esta fresco."""
    yc, R0 = .24, 1.06; g = G_('pedra', 'base'); g.torno([(0, 0), (1.16, 0), (1.15, .10), (1.08, .15), (0, .15)], pos=(0, yc, 0), segs=20); g.fim(bevel=0)
    per, meio, topo = rolos(lambda z: R0 * math.sqrt(max(0, 1 - (max(0, z - .72) / 1.55) ** 2.3)) * (1 - .10 * max(0, .5 - z) / .5), .12, 2.262, 9)
    d = soldar(roliço(per, 'tinge', (0, yc, 0), (1, .98), 20, 'ninho', .014, 75))
    # a boca: porta alta de lado; por dentro, a parede que faz a curva e, atras dela, a luz da casa
    X = .30; escavar(d, lambda g: (g.caixa((.80, .80, .92), (X, -.70, .56)), g.cone(.40, .40, .80, (X, -.30, .98), (90, 0, 0), segs=18)), 'tinge4')
    b_ = arvore_bvh([d]); fr = lambda x, z: bate(b_, (x, 0, z), (0, 1, 0))[0].y; q = [(X + .44 * math.cos(a) * s, 1.0 + .44 * math.sin(a)) for a in np.linspace(0, math.pi, 9) for s in (1,)]; q = [(X + .44, .16), (X + .44, .58)] + q + [(X - .44, .58), (X - .44, .16)]
    tubo([(x, fr(min(max(x * 1.0, X - .50), X + .50), min(z, 1.45)) - .01, z) for x, z in q], .085, 'tinge2', 7, 'labio', True)
    placa('luz_quente', arco(.70, 1.18, 5), aqui(X, -.34, .16), .02, .03, .02, nome='dentro'); mole('parede_dentro', 'tinge2', lambda g: (g.caixa((.46, .16, .74), (X - .20, -.52, .50)), g.cone(.23, .23, .16, (X - .20, -.44, .86), (90, 0, 0), segs=12)), 60, .045)
    degrau(X, -1.02, .84, .34, .11)
    # janelinha redonda e as marcas de dedo, em fiadas
    c, m = bate(b_, (-.52, 0, 1.22), (0, 1, 0)); M = Matrix.Translation(c + m * .02) @ V((0, -1, 0)).rotation_difference(m).to_matrix().to_4x4(); placa('tinge2', roda(.23, 12), M, .04, .06, .04, nome='caixilho'); placa('vidro', roda(.15, 9), M @ aqui(0, -.05, 0), .015, .03, .02, nome='vidro')
    livre = lambda p: not (X - .60 < p.x < X + .60 and p.z < 1.62 and p.y < yc) and not ((p.x + .52) ** 2 + (p.z - 1.22) ** 2 < .13 and p.y < yc)
    dedadas(b_, [x for x in polegadas((0, yc), meio[:-2], (180, 364), .34, 3) if livre(x[0] + V(x[1]) * .5)], 'tinge2')
    # o rolo que ele esta pondo agora, ainda molhado, com a palha que segura o barro
    ob = []
    for a in range(-160, 131, 29): h, m = bate(b_, (.40 * math.cos(R(a)), yc + .40 * math.sin(R(a)), 5), (0, 0, -1)); ob.append(h + V((0, 0, .055)))
    tubo(ob, [.05] + [.10] * (len(ob) - 2) + [.055], 'barro_fresco', 7, 'rolo', True, alfa=UMIDA); g = G_('palha_teto', 'palhinha'); [g.membro(ob[-1], ob[-1] + V(p), .018, .008, segs=4) for p in ((-.12, .07, .16), (-.21, -.02, .08), (-.15, -.08, .18))]; g.fim()
    # andaime: dois cavaletes, tabuas, balde em cima
    m = G_('madeira', 'andaime'); H = 1.0
    for x in (-1.36, -.74): [m.membro((x, y, 0), (x * .985, y, H + (.0 if y < -.7 else .46)), .042, segs=6) for y in (-1.10, -.60)]; m.membro((x, -1.16, H - .07), (x, -.52, H - .07), .036, segs=5)
    m.membro((-1.36, -1.10, .12), (-.74, -1.10, H - .12), .030, segs=5); m.fim(); t = G_('tabua', 'tabuas'); [t.caixa((.84, .17, .06), (-1.04, -1.05 + i * .185, H), (0, 0, (-1.5, 1, -.5)[i])) for i in range(3)]; t.fim(bevel=.02); balde(-.86, -.78, .115, z=H + .03, giro=30)
    e = G_('metal', 'colher_obra'); e.caixa((.15, .10, .018), (-1.16, -.92, H + .045), (0, 0, 28), topo=(.6, 1)); tipo(e.fim(bevel=.004)); e = G_('madeira2', 'cabo'); e.membro((-1.24, -.97, H + .07), (-1.34, -1.03, H + .08), .024, segs=5); e.fim()
    # roldana: mastro atras, braco para a frente, corda e balde subindo
    P0, P1 = V((-.98, .66, 0)), V((-1.0, .62, 2.62)); p = G_('madeira2', 'mastro'); p.membro(P0, P1, .062, .052, segs=7); a_, b2 = V((-1.0, .92, 2.44)), V((-1.06, -.72, 2.62)); p.membro(a_, b2, .050, segs=6); p.membro((-1.0, .62, 1.95), (-1.03, .06, 2.50), .036, segs=5); p.fim()
    r = G_('ouro', 'roldana'); r.cone(.10, .10, .07, b2 + V((-.035, .02, -.06)), (0, 90, 0), segs=9); r.fim(bevel=.015); tubo([b2 + V((0, -.08, -.05)), b2 + V((0, -.09, -.40)), b2 + V((0, -.09, -.78))], .018, 'juta', 4, 'corda'); balde(b2.x, b2.y - .09, .125, z=b2.z - 1.12, giro=-20)
    # no chao: tijolos, barro com a pa e mais um balde
    tijolinhos(((.98, -1.12, 0, 4), (1.24, -1.08, 0, -3), (1.10, -1.10, .105, 6), (1.08, -1.09, .21, 24)), 'puxado')
    balde(-.42, -1.18, .13, giro=60, alca=False); g = G_('barro_fresco', 'monte'); g.bola(.20, (1.16, -.66, .02), (1.1, .9, .62), irr=.08); ob = g.fim(); [x.alfa.__setitem__(slice(None), UMIDA) for x in lista(ob)]
    ponto('joao', porta=(X, -1.24), luz=[(X, -.95, .60), (-.52, -1.05, 1.22)], oficio=(.72, -1.34))


# ------------------------------------------------------------------ pedacos das casas de familia
def corpo(rx, ry, yc, h, z0=.12, alvo=250, barriga=.05, cor_='tinge'):
    """Parede redonda e barrigudinha."""
    return mole('paredes', cor_, lambda g: g.torno([(0, z0), (.97, z0), (1 + barriga, z0 + h * .40), (.98, z0 + h), (0, z0 + h)], pos=(0, yc, 0), esc=(rx, ry, 1), segs=30), alvo, .06)


def saiote(c, z, rx, ry, h, n, cor_, nome='saiote', f=0., lobo=.09, sobe=.0, dentro=.62, m=3, cores=None):
    """Volta de pena, la ou palha: cone aberto com a beirada em lobos gordos."""
    v, t, cs = [], [], []; q = n * m
    for k in range(q):
        a = 2 * math.pi * (k / q) + f; u = (k % m) / m; s = math.sqrt(max(0, 4 * u * (1 - u))); w = math.sin(k * 2.3 + n) * .015
        for r, dz in ((dentro, h), (.90 + .03 * s, h * .46 + .02 * s), (1 - lobo * .4 + lobo * s + w, sobe - lobo * .9 * s)): v.append((c[0] + rx * r * math.cos(a), c[1] + ry * r * math.sin(a), z + dz))
    for k in range(q):
        a, b = k * 3, (k + 1) % q * 3
        for j in range(2): t += [(a + j, a + j + 1, b + j + 1), (a + j, b + j + 1, b + j)]; cs += [cores[(k // m) % len(cores)] if cores else cor_] * 2
    p = por_malha(v, t, cor_, nome, 0, 70); p.cor = np.array([cor(x) for x in cs]); soltar([p], nome)


def anel(c, rx, ry, r, cor_, az0, az1, n=14, segs=6, nome='anel', torto=.03):
    """Cordao gordo em volta da casa, aberto na frente quando az0..az1 nao fecha a volta."""
    pts = [V((c[0] + rx * math.cos(R(a)), c[1] + ry * math.sin(R(a)), c[2] + torto * math.sin(i * 2.1))) for i, a in enumerate(np.linspace(az0, az1, n))]; tubo(pts, [r * .8] + [r * (1 + .10 * math.sin(i * 1.7)) for i in range(n - 2)] + [r * .8], cor_, segs, nome, True); return pts


def caracol(bv, o, d, r, cor_, g=0, mao=1, n=8, grosso=.026):
    """Um cacho de la: espiral deitada na superficie onde o raio (o, d) encosta."""
    c, m, _, _ = bv.ray_cast(V(o), V(d)); m = m if m.dot(V(d)) < 0 else -m; u = m.orthogonal().normalized(); w = m.cross(u); pts = []
    for i in range(n): a = R(g) + mao * i / (n - 1) * R(430); q = r * (1 - .80 * i / (n - 1)); p = c + (u * math.cos(a) + w * math.sin(a)) * q; h, _, _, _ = bv.ray_cast(p + m * .4, -m); pts.append((h or p) + m * .010)
    tubo(pts, [grosso * .5] + [grosso] * (n - 2) + [grosso * .7], cor_, 4, 'cacho_la', True)


def curva(P, n):
    """n pontos numa curva macia (Catmull-Rom) por dentro de P."""
    P = [V(p) for p in P]; out = []
    for i in range(n): f = i / (n - 1) * (len(P) - 1); k = min(int(f), len(P) - 2); t = f - k; a, b, c, d = P[max(k - 1, 0)], P[k], P[k + 1], P[min(k + 2, len(P) - 1)]; out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out


def olhos(b_, x, z, r, moldura, gira_=0, brilho=True):
    """Duas janelas redondas que, de longe, sao os olhos da dona."""
    for s in (-1, 1):
        c, m = bate(b_, (s * x, 0, z), (0, 1, 0)); M = Matrix.Translation(c + m * .01) @ V((0, -1, 0)).rotation_difference(V((m.x, m.y, m.z * .3)).normalized()).to_matrix().to_4x4()
        placa(moldura, roda(r + .085, 12), M, .04, .07, .045, nome='caixilho'); placa('vidro', roda(r, 10), M @ aqui(0, -.05, 0), .02, .035, .02, nome='vidro'); g = G_(moldura, 'travessa'); g.membro((0, -.085, -r * .9), (0, -.085, r * .9), .020, segs=4, M=M); g.membro((-r * .9, -.088, 0), (r * .9, -.088, 0), .020, segs=4, M=M); g.fim()


def riscos(M, tracos, larg, cor_, y=-.072, nome='risquinhos'):
    """Riscos de giz: tiras chatas de (x, z) a (x, z), viradas para a frente de M."""
    v, t = [], []
    for (a, b, c, d) in tracos: e = V((-(d - b), 0, c - a)).normalized() * larg / 2; i = len(v); v += [tuple(M @ (V((x, y, z)) + e * k)) for x, z, k in ((a, b, -1), (c, d, -1), (c, d, 1), (a, b, 1))]; t += [(i, i + 1, i + 2), (i, i + 2, i + 3)]
    f = V(np.cross(np.subtract(v[1], v[0]), np.subtract(v[2], v[0]))).dot(M.to_3x3() @ V((0, -1, 0))); soltar([por_malha(v, t if f > 0 else [x[::-1] for x in t], cor_, nome, 0, 180)], nome)


def cesto_(x, y, r, cor_='ninho2', z=0): gira([(0, 0), (r * .78, 0), (r, r * .95), (r * 1.10, r * 1.0), (r * .94, r * 1.08), (0, r * .80)], cor_, aqui(x, y, z), 10, 'cesto', 50)


# ------------------------------------------------------------------ a galinha
def casa_galinha():
    """Dona Filo chocando: telhado de pena, crista na cumeeira, bico por cima da porta, e a casa inteira sentada no ninho."""
    yc = .14; b = corpo(.90, .76, yc, 1.22); b_ = arvore_bvh([b]); g = G_('pedra', 'base'); g.torno([(0, 0), (.98, 0), (.96, .13), (0, .13)], pos=(0, yc, 0), esc=(1, .86, 1), segs=18); g.fim(bevel=0)
    # ninho, com a palha saindo
    for z, r, k, g_, az0, az1, n in ((.10, 1.05, 'ninho2', .115, -50, 230, 16), (.25, 1.07, 'ninho', .105, -56, 224, 15), (.38, .99, 'ninho2', .085, -43, 236, 14)): anel((0, yc, z), r, r * .90, g_, k, az0, az1, n, 5, torto=.022)
    rn = random.Random(5); pal = {'palha_teto': [], 'ninho': [], 'ninho2': []}
    for i in range(39):
        a = R(-54 + 288 * (i + .5) / 39 + rn.uniform(-4, 4)); r = rn.uniform(1.08, 1.15); p = V((r * math.cos(a), yc + r * .90 * math.sin(a), .10 + .13 * (i % 3) + rn.uniform(-.03, .03))); k = a + rn.choice((-1, 1)) * rn.uniform(.95, 1.5); d = V((math.cos(k), math.sin(k), rn.uniform(-.12, .34))) * rn.uniform(.15, .24); pal[('palha_teto', 'ninho', 'palha_teto', 'ninho2')[i % 4]].append((p - d * .7, p + d))
    for k, x in pal.items(): espigas(k, x, .024, 'palha', 4)
    # telhado de pena em quatro voltas
    c = (0, yc + .02); mole('miolo_teto', 'pena3', lambda g: g.bola(1, (*c, 1.42), (.98, .84, .98), irr=0), 110, .08, 1.36)
    for z, rx, ry, h, n, k, f in ((1.44, 1.10, .96, .36, 15, 'pena4', .0), (1.69, 1.05, .91, .42, 13, 'pena3', .2), (1.98, .90, .78, .40, 11, 'pena2', .1), (2.24, .66, .57, .30, 9, 'pena1', .35)): saiote(c, z, rx, ry, h, n, k, 'pena', f, .11)
    g = G_('pena1', 'cocuruto'); g.bola(.46, (*c, 2.42), (1.12, .95, .50), irr=0); g.fim()
    mole('crista', 'crista', lambda g: [g.bola(r, (x, -.02, z), (.92, .62, 1.15), irr=0) for x, z, r in ((-.27, 2.72, .17), (0, 2.84, .22), (.27, 2.70, .16), (0, 2.62, .20))], 150, .045)
    # rabo em leque
    for i, (a, l) in enumerate(((-58, .74), (-28, .96), (2, 1.04), (30, .90))):
        M = Matrix.Translation((-.22, yc + .74, 1.52)) @ Matrix.Rotation(R(a), 4, 'Y') @ Matrix.Rotation(R(-24), 4, 'X'); placa(('pena4', 'pena3', 'pena2', 'pena3')[i], [(.05, 0), (.17, l * .45), (.18, l * .78), (.10, l * .97), (-.10, l * .97), (-.18, l * .78), (-.17, l * .45), (-.05, 0)], M, .04, .07, .05, nome='rabo')
    # a cara: olhos, porta e o bico de toldo, com as barbelas
    olhos(b_, .53, .90, .165, 'pena1'); y0 = bate(b_, (0, 0, .5), (0, 1, 0))[0].y; porta(aqui(0, y0 + .02, .13), .56, .82, 'bico2', 'madeira')
    mole('bico', 'bico', lambda g: (g.cone(.33, .05, .46, (0, y0 + .04, 1.16), (90, 0, 0), segs=16), g.bola(.24, (0, y0 - .02, 1.20), (1.35, .8, .62), irr=0)), 96, .045); mole('barbela', 'crista', lambda g: [g.bola(.095, (s * .27, y0 - .13, .98), (.80, .62, 1.35), irr=0) for s in (-1, 1)], 70, .035)
    # asas nas paredes de lado
    for s in (-1, 1):
        for i, (z, l, k) in enumerate(((.62, .52, 'pena3'), (.80, .46, 'pena2'), (.98, .36, 'pena1'))): p, m = bate(b_, (0, yc - .10, z), (-s, 0, 0)); g = G_(k, 'asa'); g.bola(1, p + m * (.02 + i * .012), (.075, l * .62, .15), (-14, 0, 0), irr=0); g.fim()
    degrau(0, -.92, .74, .40, .11)
    # o cesto de ovos e a lousa em que ela conta todo mundo
    cesto_(-.72, -1.06, .24); bolinhas('ovo', [((-.72 + x, -1.06 + y, z), .088, (.86, .86, 1.12), 0) for x, y, z in ((-.10, -.06, .26), (.09, -.09, .26), (.0, .09, .27), (.0, -.01, .35))], 'ovos')
    M = aqui(.74, -1.00, .0, -14, 0, -8); placa('madeira', quadro(.50, .52, .05), M @ aqui(0, 0, .31), .03, .05, .025, nome='lousa'); placa('lousa', quadro(.38, .40, .04), M @ aqui(0, -.035, .31), .02, .03, .012, nome='quadro'); riscos(M @ aqui(0, 0, .31), [(x, .02, x + .012, .14) for x in (-.14, -.09, -.04, .01)] + [(-.165, .05, .04, .115)] + [(x, -.15, x + .012, -.03) for x in (-.14, -.09, -.04)], .020, 'giz')
    ponto('galinha', porta=(0, -1.12), luz=[(-.53, -.80, .9), (.53, -.80, .9)], oficio=(.40, -1.34))


# ------------------------------------------------------------------ a vaca
MANCHAS_TETO = [((-.62, -.62, 1.86), .50), ((.42, -.30, 2.26), .40), ((.98, .30, 1.60), .44), ((-.30, .62, 2.16), .46), ((-1.02, .42, 1.52), .32), ((.62, -.96, 1.46), .27)]


def casa_vaca():
    """Dona Mimosa, mansa e firme: telhado de couro malhado com chifre e orelha, focinho por cima da porta e a palpebra das janelas a meio."""
    y0, W, D = -.62, 1.84, 1.46; yc = y0 + D / 2; base(W, D, y0); b_ = arvore_bvh([paredes(W, D, 1.30, y0, alvo=170)])
    te = mole('couro', 'couro', lambda g: (g.bola(1, (0, yc, 1.44), (1.11, .97, .86), quad=.80, irr=0), g.bola(1, (0, yc, 1.50), (1.17, 1.03, .15), quad=.78, irr=0)), 400, .055, 1.38); REG[te.name][0] = manchar(lista(te)[0], campo(MANCHAS_TETO), 'malha_vaca', .030, .016); bv = arvore_bvh([te])
    for s in (-1, 1):
        tubo(curva([(s * .50, -.26, 2.10), (s * .76, -.30, 2.24), (s * .96, -.34, 2.42), (s * .98, -.36, 2.64), (s * .86, -.36, 2.80)], 7), [.138, .130, .118, .102, .084, .060, .032], 'chifre', 9, 'chifre', True); g = G_('malha_vaca', 'pe_chifre'); g.bola(.17, (s * .52, -.26, 2.13), (1, 1, .60), (0, s * 40, 0), irr=.05); g.fim()
        M = Matrix.Translation((s * 1.18, -.20, 1.78)) @ Matrix.Rotation(R(s * 26), 4, 'Y') @ Matrix.Rotation(R(-14), 4, 'X'); o = G_('couro' if s < 0 else 'malha_vaca', 'orelha'); o.bola(1, (0, 0, 0), (.27, .10, .17), M=M, irr=0); o.fim(); o = G_('focinho', 'dentro_orelha'); o.bola(1, (s * .02, -.065, -.01), (.18, .055, .10), M=M, irr=0); o.fim()
    # topete e rabo
    c, m = bate(bv, (0, -.36)); mole('topete', 'topete', lambda g: (g.bola(.20, c + V((0, .10, .04)), (1.25, .9, .62), irr=0), [g.bola(.125, c + V((x, -.10 - .05 * (x == .02), -.02 - abs(x) * .16)), (.78, 1.45, .62), (30, 0, x * 110), irr=0) for x in (-.17, .02, .18)]), 110, .04)
    pts = curva([(-.36, .72, 1.70), (-.46, 1.00, 1.92), (-.38, 1.05, 2.28), (-.50, 1.00, 2.56), (-.70, .94, 2.52), (-.77, .92, 2.42)], 10); tubo(pts, [.066 - .003 * i for i in range(10)], 'couro', 6, 'rabo'); g = G_('malha_vaca', 'vassourinha'); g.bola(.125, (-.80, .91, 2.30), (.80, .80, 1.45), (0, 14, 0), irr=.05); g.fim()
    # a cara
    for s in (-1, 1):
        M = aqui(s * .63, y0, .90); k = 'malha_vaca' if s < 0 else 'creme'; placa(k, roda(.265, 12), M, .04, .07, .045, nome='caixilho'); placa('vidro', roda(.185, 12), M @ aqui(0, -.05, 0), .02, .035, .02, nome='vidro'); g = G_(k, 'travessa'); g.membro((0, -.085, -.17), (0, -.085, .10), .020, segs=4, M=M); g.fim()
        placa('couro' if s > 0 else 'malha_vaca2', [(.215 * math.cos(q), .215 * math.sin(q)) for q in np.linspace(R(24), R(156), 8)], M @ aqui(0, -.062, -.005), .03, .055, .03, nome='palpebra')
    porta(aqui(0, y0, .16), .60, .84, 'madeira2', 'malha_vaca'); mole('focinho', 'focinho', lambda g: (g.bola(.39, (0, y0 - .10, 1.15), (1.0, .82, .52), quad=.86, irr=0), g.bola(.28, (0, y0 - .04, 1.25), (1.0, .8, .6), irr=0)), 150, .045); tipo(e_ob('focinho')); g = G_('focinho2', 'narina'); [g.bola(.070, (s * .16, y0 - .39, 1.18), (.86, .50, .76), (0, s * 24, 0), irr=0) for s in (-1, 1)]; g.fim(); degrau(0, -.98, .84, .42, .13)
    # sino da porta, pendurado na coleira
    g = G_('coleira', 'coleira'); g.caixa((W + .03, D + .03, .13), (0, yc, .34)); g.fim(bevel=.045); g = G_('sino', 'sino'); g.torno([(0, 0), (.150, 0), (.125, .06), (.10, .18), (.05, .23), (0, .23)], segs=10, pos=(-.63, y0 - .14, .16)); g.bola(.045, (-.63, y0 - .14, .155), irr=0); tipo(g.fim(bevel=.012))
    # latao de leite com a concha e o vaso de trevo
    X = aqui(.80, -1.04, 0); gira([(0, 0), (.19, 0), (.20, .30), (.12, .40), (.12, .46), (.155, .50), (.155, .53), (0, .56)], 'lata', X, 11, 'latao', 40); tipo(e_ob('latao')); g = G_('azul', 'faixa_latao'); g.cone(.206, .206, .06, (.80, -1.04, .13), segs=11); g.fim(bevel=0); tubo([(.80 + .17 * math.cos(a), -1.04 - .02, .40 + .15 * math.sin(a)) for a in np.linspace(-.3, math.pi + .3, 7)], .017, 'metal', 4, 'alca')
    vaso(-1.02, -1.10, .15, 'azul', [(-.4, 0, .05, 'branco'), (.45, -.2, .02, 'flor'), (.05, .4, .10, 'branco')])
    ponto('vaca', porta=(0, -1.18), luz=[(-.63, -.80, .9), (.63, -.80, .9)], oficio=(.44, -1.34))


# ------------------------------------------------------------------ a ovelha
def casa_ovelha():
    """Dona Dalva, friorenta: telhado de la fofa, gorro com pompom, e o cachecol dando a volta na parede. A cara escura e o vao da porta."""
    yc = .12; b = corpo(.92, .78, yc, 1.30, barriga=.03); g = G_('pedra', 'base'); g.torno([(0, 0), (1.04, 0), (1.02, .14), (0, .14)], pos=(0, yc, 0), esc=(1, .87, 1), segs=18); g.fim(bevel=0)
    rn = random.Random(12); la = []
    for z, r, n, k, f in ((1.52, .96, 10, .33, .16), (1.86, .76, 8, .36, .5), (2.14, .42, 5, .36, .2)): la += [((r * math.cos(2 * math.pi * i / n + f), yc + .02 + r * .84 * math.sin(2 * math.pi * i / n + f), z + rn.uniform(-.03, .03)), k * rn.uniform(.94, 1.06)) for i in range(n)]
    te = mole('la', 'la', lambda g: ([g.bola(r, p, (1, 1, .92), irr=0) for p, r in la], g.bola(1, (0, yc, 1.62), (.92, .78, .70), irr=0)), 580, .06, 1.24); bv = arvore_bvh([te])
    [caracol(bv, o, d, r, 'la2', g_, h) for o, d, r, g_, h in (((-.70, -3, 1.62), (0, 1, 0), .15, 200, 1), ((.10, -3, 1.72), (0, 1, 0), .17, 40, -1), ((.80, -3, 1.70), (0, 1, 0), .15, 120, 1), ((.52, -.16, 4), (0, 0, -1), .16, 300, 1), ((.86, .36, 4), (0, 0, -1), .14, 90, -1), ((-.86, .16, 4), (0, 0, -1), .14, 170, -1))]
    # cara: chapa escura com os dois olhos em cima e a porta embaixo
    y0 = yc - .78; F = aqui(0, y0 + .02, .13); placa('cara_ovelha', [(.50, 0), (.54, .36), (.55, .80), (.47, 1.12), (.26, 1.30), (0, 1.35), (-.26, 1.30), (-.47, 1.12), (-.55, .80), (-.54, .36), (-.50, 0)], F, .10, .16, .10, nome='cara')
    for s in (-1, 1): M = F @ aqui(s * .27, -.13, .93); placa('la', roda(.185, 11), M, .03, .05, .03, nome='caixilho'); placa('vidro', roda(.125, 10), M @ aqui(0, -.04, 0), .02, .032, .02, nome='vidro'); g = G_('la', 'travessa'); g.membro((0, -.072, -.11), (0, -.072, .11), .016, segs=4, M=M); g.membro((-.11, -.074, 0), (.11, -.074, 0), .016, segs=4, M=M); g.fim()
    porta(F @ aqui(0, -.11, .02), .50, .61, 'gorro', 'cara_ovelha2'); g = G_('cara_ovelha2', 'nariz'); g.bola(.085, (0, -.19, .76), (1.25, .55, .72), M=F, irr=0); g.fim(); degrau(0, -1.00, .78, .40, .11)
    for s in (-1, 1): M = Matrix.Translation((s * 1.17, -.42, 1.42)) @ Matrix.Rotation(R(s * 30), 4, 'Y') @ Matrix.Rotation(R(-10), 4, 'X'); o = G_('cara_ovelha', 'orelha'); o.bola(1, (0, 0, 0), (.25, .10, .125), M=M, irr=0); o.fim(); o = G_('cara_ovelha2', 'dentro_orelha'); o.bola(1, (s * .02, -.060, -.01), (.17, .055, .07), M=M, irr=0); o.fim()
    # gorro de trico, tombado
    c, _ = bate(bv, (-.30, -.14)); M = Matrix.Translation(c + V((-.02, -.02, -.12))) @ Matrix.Rotation(R(-20), 4, 'Y') @ Matrix.Rotation(R(12), 4, 'X'); per = [(.47, .02), (.47, .15), (.455, .19), (.425, .31), (.34, .43), (.22, .53), (.0, .59)]
    ob = roliço(per, 'gorro', (0, 0, 0), (1, .96), 16, 'gorro', 0., 50, ('gorro', 'gorro', 'gorro2', 'gorro', 'gorro2', 'gorro')); p = lista(ob)[0]; Rm = np.array(M.to_3x3()); p.v = p.v @ Rm.T + np.array(M.translation); p.cn = p.cn @ Rm.T
    pt = [M @ V((.49 * math.cos(a), .475 * math.sin(a), .07)) for a in np.linspace(0, 2 * math.pi, 15)]; tubo(pt, .078, 'gorro2', 6, 'barra_gorro'); mole('pompom', 'pompom', lambda g: [g.bola(.13, M @ V((x, y, .70 + z)), irr=0) for x, y, z in ((.09, 0, 0), (-.08, .06, .0), (-.04, -.09, .0), (.0, .0, .10))], 90, .045)
    # cachecol: a volta e a ponta caindo do lado da porta
    pts = [V((.985 * math.cos(R(a)), yc + .855 * math.sin(R(a)), 1.02 + .03 * math.sin(i * 1.3))) for i, a in enumerate(np.linspace(-58, 238, 17))]
    for q in (0, 1): [tubo([pts[i], pts[i + 1]], .125, ('cachecol', 'cachecol2')[q], 7, 'cachecol', i in (0, 15)) for i in range(q, 16, 2)]
    X = aqui(-.70, y0 + .02, .36, -4, 0, -20); placa('cachecol', quadro(.30, .20, .04), X @ aqui(0, -.06, .60), .04, .06, .03, nome='ponta'); placa('cachecol2', quadro(.30, .14, .03), X @ aqui(0, -.065, .44), .035, .055, .025, nome='ponta'); placa('cachecol', quadro(.31, .20, .04), X @ aqui(0, -.07, .28), .04, .06, .03, nome='ponta'); placa('cachecol2', quadro(.31, .14, .03), X @ aqui(0, -.075, .12), .035, .055, .025, nome='ponta')
    g = G_('cachecol', 'franja'); [g.membro((x, -.08, .06), (x * 1.08, -.09, -.08), .026, .020, segs=4, M=X) for x in (-.11, -.037, .037, .11)]; g.fim()
    # novelos na soleira
    for i, (x, y, r, k) in enumerate(((.74, -1.02, .19, 'cobertor'), (1.06, -1.12, .145, 'pompom'))): g = G_(k, 'novelo'); g.bola(r, (x, y, r * .95), irr=0); g.fim(); [tubo([V((x, y, r * .95)) + Euler((R(t0), R(35 * j), R(40 * i))).to_matrix() @ V((r * 1.03 * math.cos(a), r * 1.03 * math.sin(a), 0)) for a in np.linspace(0, 2 * math.pi, 9)], .016, 'creme', 3, 'fio') for j, t0 in enumerate((20, 75)[:2 - i])]
    tubo([(.60, -1.14, .03), (.44, -1.30, .025), (.18, -1.24, .025), (.02, -1.33, .025)], .018, 'cobertor', 4, 'ponta_fio', True)
    ponto('ovelha', porta=(0, -1.18), luz=[(-.27, -.92, 1.10), (.27, -.92, 1.10)], oficio=(.44, -1.34))


# ------------------------------------------------------------------ puxadinhos: barro do Mestre Joao, gosto da familia
# yc = meio da casa; beira = altura do beiral, que o puxadinho nao pode passar por baixo; torre = (x, y) onde o segundo andar sai do telhado
FAMILIA = dict(galinha=dict(yc=.16, beira=1.30, torre=(.52, .58), teto=2.96), vaca=dict(yc=.14, beira=1.34, torre=(.46, .56), teto=2.80), ovelha=dict(yc=.16, beira=1.24, torre=(.50, .60), teto=2.90))


def barro(nome, faz, alvo, cor_='puxado', voxel=.05): return mole(nome, cor_, faz, alvo, voxel)


def janelinha(M, r=.15, cor_='tinge'):
    """Janela redonda de barro, com a beira na cor da casa e uma travessa so."""
    placa(cor_, roda(r + .07, 10), M, .04, .06, .04, nome='caixilho'); placa('vidro', roda(r, 9), M @ aqui(0, -.05, 0), .015, .03, .018, nome='vidro'); riscos(M, [(0, -r, 0, r), (-r, 0, r, 0)], .035, cor_, -.085, 'travessa')


def quartinho(id):
    """_mais_1, a direita: o quarto dos pequenos, com a cara da dona em ponto menor."""
    F = FAMILIA[id]; x, y, h = 1.05, F['yc'] + .10, F['beira'] - .20; fr = y - .56
    q = barro('quarto', lambda g: g.bola(1, (x, y, h / 2 - .02), (.375, .565, h / 2 + .06), quad=.62, irr=.012), 130); b_ = arvore_bvh([q]); barro('teto_quarto', lambda g: g.bola(1, (x, y, h), (.415, .62, .20), quad=.80, irr=.01), 96, 'puxado2'); bt = arvore_bvh([e_ob('teto_quarto')])
    g = G_('tinge', 'barra'); g.bola(1, (x, y, .06), (.40, .59, .11), quad=.60, irr=0); g.fim(); c = bate(b_, (x, 0, .56), (0, 1, 0))[0]; M = Matrix.Translation(c + V((0, .01, 0))) @ aqui(0, 0, 0, -3); janelinha(M, .155)
    dedadas(b_, [(V((x + dx, -3, z)), (0, 1, 0), .075, .030, 90 + g_) for dx, z, g_ in ((-.24, .30, 8), (-.08, .24, -10), (.12, .27, 6), (.25, .40, -12), (.27, .78, 10))] + [(V((3, y + dy, z)), (-1, 0, 0), .080, .032, 90 + g_) for dy, z, g_ in ((-.34, .36, 8), (-.10, .66, -9), (.16, .34, 12), (.36, .70, -6))], 'puxado3')
    t, m = bate(bt, (x, y - .10)); 
    if id == 'galinha':
        mole('cristinha', 'crista', lambda g: [g.bola(r, t + V((dx, 0, dz)), (.92, .60, 1.1), irr=0) for dx, dz, r in ((-.13, .05, .09), (0, .10, .115), (.13, .04, .085))], 70, .035); g = G_('bico', 'biquinho'); g.cone(.085, .02, .15, c + V((0, -.04, -.27)), (90, 0, 0), segs=7); g.fim(bevel=.01)
        espigas('palha_teto', [((x + a, fr + .02, .04), (x + a + b, fr - .14, .10 + d)) for a, b, d in ((-.30, -.10, .06), (-.18, .06, .0), (.02, -.05, .05), (.18, .08, .0), (.30, .06, .07))], .026, 'palha', 4)
    elif id == 'vaca':
        for s in (-1, 1): tubo(curva([t + V((s * .10, 0, -.02)), t + V((s * .22, -.01, .05)), t + V((s * .24, -.02, .19))], 4), [.060, .052, .036, .014], 'chifre', 6, 'chifrinho', True); o = G_('couro' if s > 0 else 'malha_vaca', 'orelhinha'); o.bola(1, (x + s * .30, y - .44, h + .06), (.105, .045, .07), (0, s * 28, 0), irr=0); o.fim()
        g = G_('focinho', 'focinhinho'); g.bola(1, c + V((0, -.05, -.27)), (.15, .08, .085), irr=0); g.fim(); g = G_('malha_vaca', 'mancha'); g.bola(1, t + V((-.12, -.22, -.055)), (.15, .16, .055), irr=.12); g.fim()
    else:
        mole('lazinha', 'la', lambda g: [g.bola(r, (x + dx, y + dy, h + dz), (1, 1, .82), irr=0) for dx, dy, dz, r in ((-.20, -.30, .13, .20), (.16, -.34, .11, .19), (.0, -.10, .20, .22), (-.18, .16, .13, .20), (.18, .20, .13, .20))], 170, .05); g = G_('cachecol', 'pompom'); g.bola(.085, (x, y - .12, h + .45), irr=.05); g.fim(); g = G_('cara_ovelha2', 'narizinho'); g.bola(.05, c + V((0, -.055, -.27)), (1.3, .6, .75), irr=0); g.fim()


def torrinha(id):
    """_mais_2: o segundo andar, uma torre redonda que nasce do fundo do telhado."""
    F = FAMILIA[id]; x, y = F['torre']; z1 = F['teto']; z0 = z1 - 1.30; r = .40; g_ = roliço([(r * 1.10, z0), (r * 1.13, z0 + .40), (r * 1.05, z0 + .46), (r * 1.08, z0 + .84), (r * 1.0, z0 + .90), (r * .97, z1)], 'puxado', (x, y, 0), (1, 1), 14, 'torre', .02, 60); b_ = arvore_bvh([g_])
    zj = z1 - .36; c, m = bate(b_, (x, 0, zj), (0, 1, 0)); janelinha(Matrix.Translation(c + V((0, .0, 0))), .165); g = G_('tinge', 'floreira'); g.caixa((.42, .13, .10), (x, c.y - .07, zj - .27)); g.fim(bevel=.025); [florzinha((x + dx, c.y - .09 - abs(dx) * .1, zj - .19), .075, k, Euler((R(38), 0, 0)).to_matrix().to_4x4()) for dx, k in ((-.13, 'branco'), (0, 'flor'), (.13, 'amarelo'))]
    dedadas(b_, em_volta((x, y), 2, [z1 - .13, z1 - .62], (182, 372, 38), .075, .030, 2, 6), 'puxado3'); tz = z1 - .02
    if id == 'galinha': saiote((x, y), tz - .02, .56, .56, .30, 8, 'pena3', 'peninha', .2); saiote((x, y), tz + .20, .42, .42, .22, 6, 'pena1', 'peninha', .0); g = G_('pena1', 'cocuruto'); g.bola(.27, (x, y, tz + .36), (1, 1, .55), irr=0); g.fim(); mole('cristinha', 'crista', lambda g: [g.bola(q, (x + dx, y, tz + dz), (.92, .60, 1.1), irr=0) for dx, dz, q in ((-.13, .55, .10), (0, .62, .125), (.13, .54, .09))], 70, .035)
    elif id == 'vaca':
        te = mole('coberta', 'couro', lambda g: g.bola(1, (x, y, tz), (.53, .53, .46), quad=.88, irr=0), 100, .045, tz - .03); REG[te.name][0] = manchar(lista(te)[0], campo([((x - .30, y - .34, tz + .22), .26), ((x + .34, y + .05, tz + .32), .24), ((x - .10, y + .3, tz + .4), .2)]), 'malha_vaca', .020, .012); tp = arvore_bvh([te])
        for s in (-1, 1): p, _ = bate(tp, (x + s * .20, y - .08)); tubo(curva([p + V((-s * .04, 0, -.04)), p + V((s * .13, -.01, .06)), p + V((s * .16, -.02, .23))], 4), [.075, .066, .045, .016], 'chifre', 6, 'chifrinho', True)
    else:
        mole('lazinha', 'la', lambda g: [g.bola(q, (x + dx, y + dy, tz + dz), (1, 1, .85), irr=0) for dx, dy, dz, q in ((-.27, -.22, .09, .25), (.24, -.25, .08, .24), (.0, .28, .10, .27), (.32, .12, .09, .23), (-.33, .12, .09, .23), (0, 0, .27, .30))], 230, .055); g = G_('gorro', 'pompom'); g.bola(.12, (x, y, tz + .60), irr=.05); g.fim()


def varanda(id):
    """_mais_3, a esquerda: fogao de barro aceso, com a chamine, e o banco debaixo do toldo."""
    F = FAMILIA[id]; yc = F['yc']; X = -1.15; t_ = barro('banco', lambda g: g.bola(1, (X, yc - .22, .20), (.31, .72, .31), quad=.42, irr=.01), 80); g = G_('tinge', 'barra'); g.bola(1, (X, yc - .22, .055), (.325, .735, .10), quad=.42, irr=0); g.fim()
    # fogao na ponta da frente, para a boca acesa aparecer
    fy = yc - .62; f_ = barro('fogao', lambda g: g.bola(1, (X, fy, .42), (.30, .33, .40), quad=.45, irr=.01), 90, 'puxado2'); b_ = arvore_bvh([f_, t_]); c = bate(b_, (X, 0, .42), (0, 1, 0))[0]; placa('carvao', arco(.30, .30, 4), aqui(X, c.y + .005, .30), .02, .03, .02, nome='boca'); placa('luz_quente', arco(.20, .20, 3), aqui(X, c.y - .022, .31), .01, .02, .01, nome='brasa')
    tz = bate(b_, (X, fy))[0].z; gira([(0, -.02), (.125, -.02), (.145, .11), (.115, .115), (0, .09)], ('azul', 'azul', 'coleira')[('galinha', 'vaca', 'ovelha').index(id)], aqui(X - .02, fy + .02, tz), 9, 'panela', 50); bolinhas({'galinha': 'ovo2', 'vaca': 'leite', 'ovelha': 'pompom'}[id], [((X - .02 + a, fy + .02 + b, tz + .10), .055, (1, 1, .7), 0) for a, b in ((-.04, .03), (.04, .0), (-.01, -.05))], 'sopa')
    # chamine
    cy = yc + .62; k = roliço([(.20, 0), (.21, .42), (.165, .60), (.175, 1.16), (.140, 1.24), (.140, 2.30), (.19, 2.38), (.19, 2.50), (.10, 2.51)], 'puxado', (X - .06, cy, 0), (1, 1), 9, 'chamine', .02, 60); g = G_('carvao', 'furo'); g.cone(.115, .115, .02, (X - .06, cy, 2.505), segs=9); g.fim(bevel=0); bc = arvore_bvh([k]); dedadas(bc, [(V((X - .06 + dx, -3, z)), (0, 1, 0), .075, .030, 90) for dx, z in ((-.05, 1.42), (.05, 1.62), (-.03, 1.94), (.06, 2.10))] + [(V((-3, fy + dy, z)), (1, 0, 0), .075, .030, 90) for dy, z in ((-.14, .55), (.10, .48), (.34, .30), (.60, .34))], 'puxado3')
    # toldo e almofada
    z = F['beira'] - .10; m = G_('madeira', 'estacas'); [m.membro((-1.40, yc + d, .10), (-1.41, yc + d, z - .20), .036, segs=5) for d in (-.86, .34)]; m.fim(); pr = [(0, z + .02), (-.24, z + .0), (-.46, z - .10), (-.50, z - .20)]
    listrado('toldo', {'galinha': ['bico', 'pena1'], 'vaca': ['azul', 'couro'], 'ovelha': ['cachecol', 'cachecol2']}[id], -.62, .66, pr, 6, 2, .05, M=aqui(-.96, yc - .26, 0, 0, 0, -90)); g = G_({'galinha': 'crista2', 'vaca': 'coleira', 'ovelha': 'cobertor'}[id], 'almofada'); g.bola(1, (X, yc + .18, .53), (.21, .24, .075), quad=.7, irr=.03); g.fim()


# o que tem de continuar inteiro a vista quando a casa cresce, e o que cresce por perto
ENFEITES = 'crista bico barbela cocuruto rabo chifre pe_chifre orelha dentro_orelha topete vassourinha focinho gorro barra_gorro pompom ponta franja nariz porta ovos cesto lousa latao vaso sino novelo degrau'.split()
MACICOS = 'quarto teto_quarto torre banco fogao chamine panela toldo floreira coberta lazinha'.split()


def furos(id):
    """Quanto cada enfeite da casa entra no barro dos puxadinhos: {(enfeite, puxadinho): (metros, de quantos vertices)}. Vazio = ninguem atravessa ninguem."""
    def pecas(faz): limpar(); return modelar(faz)[0]
    comecar(); B.E.cores.update(CORES); Q.dens, Q.minimo, Q.aresta = 9, 5, 1.2; casa = [p for p in pecas(globals()['casa_' + id]) if p.nome in ENFEITES]; out = {}
    for i, f in enumerate((quartinho, torrinha, varanda)):
        for m in pecas(lambda: f(id)):
            if m.nome not in MACICOS or m.nome == 'toldo': continue
            bv = BVHTree.FromPolygons(m.v.tolist(), m.t.tolist()); a, b = m.v.min(0), m.v.max(0)
            for p in casa:
                d = [q for q in map(V, p.v[((p.v > a) & (p.v < b)).all(1)]) for c, n, _, e in [bv.find_nearest(q)] if (q - c).dot(n) < 0 and e > .02 and bv.ray_cast(q, V((.013, .007, 1)))[0]]
                if d: out[p.nome, f'mais_{i + 1}:{m.nome}'] = (round(max(bv.find_nearest(q)[3] for q in d), 3), len(d))
    return out


LIMITE_MAIS = 700
AJUSTE = dict(minimo=5, aresta=1.2, torto=.012, variar=.04); MIUDO = dict(minimo=4, aresta=1.6, torto=.010, variar=.03)
CASAS = {'Casa_' + n: (globals()['casa_' + n], LIMITE_CASA, AJUSTE, .8) for n in ('joao', 'galinha', 'vaca', 'ovelha')}
CASAS.update({f'Casa_{n}_mais_{i + 1}': ((lambda f=f, n=n: f(n)), LIMITE_MAIS, MIUDO, .5) for n in FAMILIA for i, f in enumerate((quartinho, torrinha, varanda))})
PAREDE = dict(joao='#CF8E62', galinha='#FBEBD0', vaca='#9FD0E6', ovelha='#C3B2E2')
