"""Os tres Ressecados da V1, em poses prontas por troca de malha: casca.glb, poeira.glb e grandao.glb (com grandao.json e poeira.json).

Frente = -Y do Blender = +Z da Godot, origem no chao embaixo do meio do bicho (o Poeira ja vem voando: a altura esta na malha).
Uso: python ressecados.py [--saida PASTA] [casca] [poeira] [grandao] [pose pose*]
"""
import os, sys
import numpy as np
from massa import *
import massa, glb
from criacao import CORES as CORES_CRIACAO, RASCUNHO, SAIDA, aparar_chao, bate, botao, contar, corda, cortar, escrever_json, fechar_, gd, monte, tubos
from fazenda import por_malha, soltar, G_
from maquinas import cor, lista, polar
from inimigos import mrot, mtr, mesc, em, achatar, assentar, casar_fendas, encostar, fraturar, pedrinha

CORES = dict(CORES_CRIACAO, brasa='#FFB347', pelado='#E6C3A4', pelado2='#D3A685', cueca='#FFF4E2', bolinha='#4A8CC9', po='#E4D6BE', po2='#CDB99C', asa='#D9C6AC', asa_olho='#8E7763', trouxa='#7FB2DD', trouxa2='#FFF4E2', no='#4A8CC9', pedrao='#A0846A', pedrao_cara='#B99C80', pedrao2='#CDB89B',
             flor_seca='#D98CA0', flor_seca2='#E9C46A', flor_seca3='#B79AC8', ramo='#8E9A5B', palha_chapeu='#E6C77E', palha_chapeu2='#CFA95A', fita='#4A8CC9', vime='#B9824C', vime2='#95622F', folha_o1='#E08A34', folha_o2='#C9572F', folha_o3='#E9BE4A', la_gorro='#3E8E86', la_gorro2='#F3E3C4', la_gorro3='#D8A03A')
OLHA_CIMA = 9


def uv_seca(p, rn, escala=1., frente=1.35, casa=False):
    """UV em cubo com a rachadura maior ou menor. `casa` acerta a emenda dos lados do cubo (mais lento, para corpo grande)."""
    q = p.copia(); q.v = p.v * escala; casar_fendas(q, rn, frente) if casa else uv_cubo(q, rn, frente); p.uv, p.tg = q.uv, q.tg; return p


def limpo(*nomes, a=.62):
    """Pano e folha nao racham: a superficie fica entre fosca e polida."""
    for o in B.COL.objects:
        for p in REG.get(o.name, ()):
            if p.nome in nomes: p.alfa[:] = a


def olhos_acesos(pts, r, brasa=.55, funda=.45, n=9):
    """Olho de Ressecado: cova escura e brasa dentro. pts = [(centro, normal)] dos dois lados."""
    soltar([botao(c, d, r, r * 1.05, r * funda, 'olho', 'orbita', i, n, funda=.9) for i, (c, d) in enumerate(pts)], 'orbita'); soltar([botao(V(c) + V(d).normalized() * r * .10, d, r * brasa, r * brasa, r * (funda + .06), 'brasa', 'olhos_acesos', i, n, funda=.12) for i, (c, d) in enumerate(pts)], 'olhos_acesos')


def risquinho(pts, r, nome='risco'):
    """Olho apagado, em X."""
    ps = []
    for c, d in pts:
        M = Matrix.Translation(V(c) + V(d).normalized() * r * .22) @ V(d).normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4(); ps += [corda([M @ V((-r * .8, -s * r * .8, 0)), M @ V((0, 0, .1 * r)), M @ V((r * .8, s * r * .8, 0))], [r * .12, r * .24, r * .12], 'olho', nome, len(ps), 4) for s in (-1, 1)]
    soltar(ps, nome)


def migalhas(n, raio, r0, r1, semente, z=0., cores=('seca', 'seca2'), miolo=0.):
    g = random.Random(semente); out = []
    for i in range(n):
        d = raio * math.sqrt((i + .5) / n) if not miolo else raio * g.uniform(miolo, 1); r = g.uniform(r0, r1); a = i * 2.4 + semente; out.append(uv_cubo(pedrinha(r, (d * math.cos(a), .88 * d * math.sin(a), z + r * .4), cores[i % len(cores)], semente + i, n=0 if r < .035 else 1), random.Random(i)))
    return out


# ================================================================== CASCA
RC, NG = .345, 8       # raio da bola e quantas placas


def ponto_casca(lat, az, r=RC):
    """lat = de um polo (-90) ao outro (+90) no eixo X; az = volta em torno do X, 0 na frente e crescendo para cima."""
    return V((r * math.sin(lat), -r * math.cos(lat) * math.cos(az), r * math.cos(lat) * math.sin(az)))


def placa(k, nl=6, na=2, grossa=0., cor_='seca', i=0):
    """Uma placa da casca: gomo que comeca alto e termina baixo, por cima da vizinha. `grossa` fecha por dentro (caco solto)."""
    a0, a1 = 2 * math.pi * k / NG, 2 * math.pi * (k + 1) / NG; lats = [math.radians(-86 + 172 * j / nl) for j in range(nl + 1)]; v = []
    for q in range(na + 1):
        u = q / na; e = 1.075 - .085 * u
        for l in lats: v.append(ponto_casca(l, a0 + (a1 - a0) * u, RC * (1 + (e - 1) * min(1, math.cos(l) * 2.2))))
    m = nl + 1; t = [x for q in range(na) for j in range(nl) for a, b in [(q * m + j, (q + 1) * m + j)] for x in ((a, a + 1, b + 1), (a, b + 1, b))]
    if not grossa:      # so a beirada levantada, que faz o dente
        b0 = len(v); v += [ponto_casca(l, a0, RC * .94) for l in lats]; t += [x for j in range(nl) for x in ((b0 + j, b0 + j + 1, j + 1), (b0 + j, j + 1, j))]; p = por_malha([tuple(x) for x in v], t, cor_, 'casca', i, 48)
        c = np.array([ponto_casca(0, (a0 + a1) / 2)]); f = p.v[p.t]; fn = np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0])
        if (np.einsum('ij,ij->i', fn, f.mean(1)) < 0).sum() > len(t) / 2: p = por_malha([tuple(x) for x in v], [x[::-1] for x in t], cor_, 'casca', i, 48)
        return p
    n0 = len(v); v += [x * (1 - grossa) for x in v]; t += [(a + n0, c + n0, b + n0) for a, b, c in t]; borda = [j for j in range(nl)] + [q * m + nl for q in range(na)] + [na * m + j for j in range(nl, 0, -1)] + [q * m for q in range(na, 0, -1)]
    for x, y in zip(borda, borda[1:] + borda[:1]): t += [(x, y, y + n0), (x, y + n0, x + n0)]
    p = Prim([tuple(x) for x in v], t, cor_, 'placa', i, 48); w = np.array([all(x >= n0 for x in f) for f in p.t]); p.cor[w] = cor('miolo_seco'); return p


ROSTO_AZ = R(20)        # a cara da bola olha um pouco para cima


def pecas_casca():
    """A bola fechada: oito placas, a testa e o rabo encaixados na abertura, e os olhos espiando pela fresta."""
    soltar([placa(k, 9, 3, 0, 'seca' if k % 2 else 'seca2', k) for k in range(NG)], 'casca'); M = Matrix.Rotation(-ROSTO_AZ, 4, 'X')
    t = G_('seca', 'testa'); t.bola(.180, (0, -.262, .055), (1.12, .62, .78), M=M, irr=.03); t.fim(bevel=0); f = G_('pelado2', 'focinho'); f.bola(.082, (0, -.350, -.075), (1.05, 1.0, .80), M=M, irr=0); f.fim(bevel=0); n = G_('olho', 'nariz'); n.bola(.032, (0, -.430, -.062), (1.25, .7, .85), M=M, irr=0); n.fim(bevel=0)
    o = G_('seca2', 'orelhas'); [o.bola(.082, (s * .150, -.215, .205), (.62, .42, 1.15), (0, s * 24, 0), M=M, irr=0) for s in (-1, 1)]; o.fim(bevel=0)
    P_ = [(M @ V((s * .098, -.366, .022)), M.to_3x3() @ V((s * .28, -1, .10))) for s in (-1, 1)]; olhos_acesos(P_, .068, .56); risquinho([(c + V(n_).normalized() * .02, n_) for c, n_ in P_], .070)
    s_ = G_('olho', 'sobrancelha'); [s_.membro(M @ V((s * .028, -.390, .062)), M @ V((s * .168, -.318, .124)), .022, segs=5) for s in (-1, 1)]; s_.fim(bevel=0); r = G_('seca2', 'rabo'); r.membro(M @ V((.10, -.330, -.150)), M @ V((-.12, -.345, -.140)), .046, .026, segs=6); r.fim(bevel=0)
    pt = G_('pelado2', 'patas'); [pt.bola(.062, (s * .262, -.215, -.100), (.8, 1, .8), M=M, irr=0) for s in (-1, 1)]; pt.fim(bevel=0)


def pecas_nua():
    """Sem a casca: magrelo, cor de miolo, de cueca de bolinha. Frente para -Y, em pe, 66 cm."""
    c = G_('pelado', 'corpo'); c.bola(.135, (0, .01, .265), (1.02, .92, 1.02), irr=0); c.bola(.108, (0, .0, .365), (1, .9, .95), irr=0); c.fim(fundir=.022)
    h = G_('pelado', 'cabeca'); h.bola(.142, (0, -.03, .500), (1.04, .96, .94), irr=0); h.membro((0, -.09, .480), (0, -.215, .452), .088, .060); h.fim(fundir=.022); n = G_('olho', 'nariz'); n.bola(.032, (0, -.278, .458), (1.2, .75, .9), irr=0); n.fim(bevel=0)
    o = G_('pelado2', 'orelhas'); [o.bola(.092, (s * .118, .02, .655), (.58, .34, 1.15), (0, s * 20, 0), irr=0) for s in (-1, 1)]; o.fim(bevel=0)
    P_ = [(V((s * .072, -.140, .545)), V((s * .30, -1, .22))) for s in (-1, 1)]; olhos_acesos(P_, .060, .54); risquinho([(c_ + V(n_).normalized() * .008, n_) for c_, n_ in P_], .056)
    soltar([botao((s * .112, -.122, .478), (s * .75, -1, 0), .032, .024, .014, 'orelha_dentro', 'bochechas', s, 7, funda=1.2) for s in (-1, 1)], 'bochechas'); soltar([corda([(s * .016, -.142, .688), (s * .072, -.150, .662), (s * .134, -.118, .596)], [.011, .017, .010], 'olho', 'aflito', s, 4) for s in (-1, 1)], 'aflito')
    soltar([corda([(s * .016, -.172, .585), (s * .070, -.156, .612), (s * .130, -.118, .632)], [.012, .019, .011], 'olho', 'bravo', s, 4) for s in (-1, 1)], 'bravo'); a = G_('olho', 'boca_o'); a.bola(.030, (0, -.205, .398), (.95, .6, 1.2), (24, 0, 0), irr=0); a.fim(bevel=0)
    q = G_('cueca', 'cueca'); q.torno([(.0, .150), (.128, .160), (.156, .200), (.150, .268), (.137, .275), (0, .275)], esc=(1.02, .95, 1), pos=(0, .01, 0), segs=12); q.fim(bevel=0); w = []
    for i, (az, z) in enumerate(((270, .222), (318, .205), (222, .205), (5, .230), (175, .230), (90, .215), (48, .20), (132, .20))): d = polar(1, az); w.append(botao((d[0] * .152, .01 + d[1] * .143, z), (d[0], d[1], .1), .034, .034, .020, 'bolinha', 'bolinhas', i, 8, funda=.8))
    soltar(w, 'bolinhas'); limpo('cueca', 'bolinhas')
    p, m = G_('pelado', 'pernas'), G_('cueca', 'perneira')
    for s in (-1, 1): p.membro((s * .068, .01, .170), (s * .072, .0, .045), .034, .030, segs=5); p.bola(.050, (s * .074, -.028, .026), (.85, 1.4, .56), irr=0); m.cone(.062, .060, .062, (s * .070, .01, .128), segs=8)
    p.fim(bevel=0); m.fim(bevel=0); limpo('perneira'); r = G_('pelado', 'bracos')
    for s in (-1, 1): r.membro((s * .100, -.005, .370), (s * .200, -.02, .275), .030, .030, segs=5); r.bola(.042, (s * .212, -.026, .262), irr=0)
    r.fim(bevel=0); t = G_('pelado2', 'rabo'); tubos(t, [(0, .115, .215), (0, .195, .165), (0, .250, .185)], .030, 5, .012); t.fim(bevel=0); limpo('corpo', 'cabeca', 'orelhas', 'pernas', 'bracos', 'rabo', a=.68)


def junta_nua(p):
    l = 'E' if p.v[:, 0].mean() > 0 else 'D'
    return {'pernas': 'perna' + l, 'perneira': 'perna' + l, 'bracos': 'braco' + l, 'rabo': 'rabo'}.get(p.nome, 'cabeca' if p.v[:, 2].mean() > .43 or p.nome in ('boca_o', 'nariz', 'cabeca') else 'corpo')


def poses_casca():
    rn = random.Random(3); bola = [uv_seca(p, rn, .95) for p in modelar(pecas_casca)[0]]; nu = modelar(pecas_nua)[0]
    for p in nu: p.junta = junta_nua(p); uv_seca(p, rn, 1.3)
    vivo_b, morto_b = [p for p in bola if p.nome != 'risco'], [p for p in bola if p.nome not in ('olhos_acesos', 'orbita', 'sobrancelha')]
    def rolando(giro, z, est, y=0, tomba=0, quem=None, frente=1.):
        """giro = quanto ja rolou para a frente; o amassado e no chao, nao na bola."""
        M = mtr(0, y, RC * est + z) @ mrot(0, tomba, 0) @ mesc(1 / math.sqrt(est * frente), frente, est) @ mrot(giro); return [p.mover(M) for p in (quem or vivo_b)]
    q = {f'andar_{i}': rolando(45 * i + 8, *((.0, .86), (.035, 1.05), (.075, 1.03), (.035, 1.0))[i % 4], tomba=(4, 2, -2, -4, -4, -2, 2, 4)[i]) for i in range(8)}
    # bater: recua rolando para tras, da a cabecada, volta tonto
    q['bater_0'] = rolando(-46, .0, .90, .13, -5); q['bater_1'] = rolando(26, .055, 1.10, -.20, 0, None, .74); q['bater_2'] = rolando(-8, .02, .95, -.02, 7)
    def nua(z=0, est=1, rx=0, ry=0, rz=0, cab=(0, 0, 0), be=(0, 0), bd=(0, 0), pe=(0, 0, 0), pd=(0, 0, 0), x=0, y=0, sem=('risco', 'bravo'), rab=0, M=None):
        """be/bd = (frente, abre), 0 = braco caido meio aberto; pe/pd = (y, z, giro)."""
        C_ = (np.eye(4) if M is None else M) @ mtr(x, y, z) @ achatar(est) @ em((0, 0, .17), mrot(rx, ry, rz)); J = dict(corpo=C_, cabeca=C_ @ em((0, 0, .42), mrot(cab[0] - 8, cab[2], cab[1])), rabo=C_ @ em((0, .11, .21), mrot(rab)))
        for s, l, a in ((1, 'E', be), (-1, 'D', bd)): J['braco' + l] = C_ @ em((s * .095, 0, .372), mrot(-a[0], 0, 0) @ mrot(0, -s * a[1], 0))
        for l, k, sx in (('E', pe, .07), ('D', pd, -.07)): J['perna' + l] = (np.eye(4) if M is None else M) @ mtr(x * .4, y * .5 + k[0], k[1]) @ em((sx, .01, .165), mrot(k[2]))
        return [p.mover(J[p.junta]) for p in nu if p.nome not in sem]
    # corridinha na ponta do pe, mao na frente e mao atras, olhando para os lados de vergonha
    ta, tb = (62, -46), (-48, -20); c = [(.0, .93, 8, 4, (-.075, 0, -26), (.085, .01, 28), 14), (.035, 1.03, 5, 1, (-.03, .055, -30), (.03, .0, 6), 22), (.065, 1.05, 3, -3, (.04, .085, 12), (-.03, .045, -16), 16)]
    for i, (z, est, rx, ry, a, b, v) in enumerate(c): q[f'nua_{i}'] = nua(z, est, rx, ry, 5, (4, v, 0), ta, tb, a, b, rab=10 * (-1) ** i); q[f'nua_{i + 3}'] = nua(z, est, rx, -ry, -5, (4, -v, 0), ta, tb, b, a, rab=-10 * (-1) ** i)
    # pelado tambem briga: tapinha de braco esticado e cabeca virada para nao ver
    br = ('risco', 'aflito', 'boca_o'); q['bater_nua_0'] = nua(-.01, .90, -12, -5, -12, (-6, 10, 0), (-40, 24), (110, 30), y=.05, sem=br, pe=(.03, 0, 0), pd=(-.03, 0, 0)); q['bater_nua_1'] = nua(.02, 1.07, 18, 6, 22, (10, -26, 0), (-30, 40), (84, -30), y=-.08, sem=br, pe=(.05, .01, 20), pd=(-.06, 0, -8)); q['bater_nua_2'] = nua(0, .97, 6, 2, 8, (2, -10, 0), (-10, 20), (50, 0), y=-.03, sem=br)
    # quebra: racha, estoura, o pelado aparece no ar, cai de pernas juntas e se cobre
    casca = [placa(k, 5, 2, .16, 'seca' if k % 2 else 'seca2', k) for k in range(NG)]; [uv_seca(p, rn, .95) for p in casca]; G0 = mrot(20)
    def estouro(abre, sobe, gira, chao, esc=1., cai=False, deita=False):
        g = random.Random(12); out = []
        for p in casca:
            p = p.mover(mtr(0, 0, RC) @ G0); m = p.v.mean(0); d = uni(m - np.array([0, 0, RC])); lado = (p.i * 137.5 + 40) % 360; e = np.array(polar(1, lado)) * np.array([1, .85, 1]); e = d if not cai else e
            vira = np.array(V(d).rotation_difference(V((0, 0, 1 if p.i % 3 else -1))).to_matrix().to_4x4()) if deita else np.eye(4)
            k = p.mover(em(m, mrot(0, 0, lado) if deita else np.eye(4), mrot(*[g.uniform(-gira, gira) for _ in range(3)]), vira, mesc(esc))); w = k.mover(mtr(*(-m + np.array([0, 0, RC]) + (d if not cai else e) * abre + np.array([0, 0, sobe])))); z = w.v[:, 2].min()
            out.append(w.mover(mtr(0, 0, -z)) if chao else w.mover(mtr(0, 0, max(0, -z))))
        return out
    susto = [p for p in bola if p.nome in ('testa', 'focinho', 'nariz', 'orelhas', 'orbita', 'olhos_acesos')]
    q['quebra_0'] = [p.mover(mtr(0, 0, -.03) @ achatar(.82)) for p in estouro(RC * .84, 0, 5, False, .97)] + [p.mover(mtr(0, -.03, RC * .80) @ achatar(.84)) for p in susto] + migalhas(4, .55, .02, .035, 5, .02, miolo=.8)
    q['quebra_1'] = estouro(.50, .10, 34, False, .92) + nua(.14, 1.16, -8, 0, 0, (-14, 0, 0), (150, 34), (150, 34), (.02, .15, 20), (-.02, .16, -14), sem=('risco', 'bravo')) + migalhas(5, .62, .02, .04, 8, .25, miolo=.7)
    q['quebra_2'] = [p for p in estouro(.60, -.12, 48, False, .80, True, True)] + nua(.10, 1.04, 4, 5, 0, (8, 0, 8), (60, 40), (40, 50), (.0, .11, -14), (.0, .10, 16), sem=('risco', 'bravo')) + migalhas(5, .66, .02, .04, 9, .06, miolo=.7)
    q['quebra_3'] = [p for p in estouro(.58, 0, 9, True, .74, True, True)] + nua(-.015, .84, 10, 0, 0, (26, 0, 0), ta, (62, -46), (.0, 0, 0), (.0, 0, 0), sem=('risco', 'bravo'))
    # cair: levou, rodopia, senta de costas com as pernas para cima, esfarela, e a cueca fica de bandeira
    q['cair_0'] = nua(.03, 1.06, -20, 10, 0, (-16, 0, 10), (120, 50), (70, 60), (.03, 0, 0), (-.02, .05, 26), sem=('bravo', 'aflito', 'orbita', 'olhos_acesos'))
    D_ = ('bravo', 'aflito', 'orbita', 'olhos_acesos'); q['cair_1'] = assentar(nua(.0, .98, -48, -14, 24, (-10, 0, -14), (150, 60), (120, 60), (-.10, .10, -40), (-.12, .04, -52), sem=D_, y=.06)); q['cair_2'] = assentar(nua(0, .86, 0, 0, 0, (10, 0, 6), (30, 84), (20, 88), (0, 0, 14), (0, 0, -10), sem=D_, M=mtr(0, .10, .14) @ mrot(-86, 0, 14) @ mtr(0, 0, -.17))) + migalhas(5, .50, .02, .035, 21, .01, miolo=.7)
    v, t, _ = massa._bola(.24, (0, 0, .01), (1.10, .95, .52), irr=.12, seme=4); v = np.array(v); v[:, 2] = np.maximum(v[:, 2], -.01); bolo = uv_seca(Prim(v, t, 'pelado', 'bolo'), random.Random(2), 1.3); cabe = [p for p in nu if p.nome in ('cabeca', 'orelhas', 'nariz', 'risco')]; cue = [p for p in nu if p.nome in ('cueca', 'bolinhas', 'perneira')]
    q['cair_3'] = [bolo.mover(mesc(.92, .92, 1.25))] + [p.mover(mtr(-.02, -.12, -.33) @ em((0, 0, .5), mrot(6, 14, 12), mesc(1.04, 1.04, .82))) for p in cabe] + [p.mover(mtr(.12, .08, .06) @ em((0, 0, .2), mrot(-20, 24, 10))) for p in cue] + migalhas(8, .44, .03, .06, 31, .0, ('pelado', 'pelado2', 'seca'), .5)
    ps = G_; q['cair_4'] = [bolo] + [p.mover(mtr(.02, .02, .06) @ em((0, 0, .2), mrot(-14, 16, 12), mesc(1.0, 1.0, .86))) for p in cue] + [p.mover(mtr(.30, -.20, -.61) @ em((.118, .02, .655), mrot(80, 0, 30))) for p in nu if p.nome == 'orelhas' and p.v[:, 0].mean() > 0] + migalhas(11, .42, .035, .070, 41, .0, ('pelado', 'pelado2', 'seca'), .45)
    return q


# ================================================================== POEIRA
AP = 1.12        # altura do meio do corpo


def asa(s, cima=True):
    """Asa de mariposa: chapa gorda com beirada recortada, um olho desenhado e uma listra. Deitada, aberta para o lado."""
    c = [(.05, -.12), (.20, -.25), (.42, -.31), (.585, -.22), (.60, -.07), (.50, .04), (.33, .08), (.12, .07)] if cima else [(.04, .02), (.22, .03), (.37, .10), (.42, .21), (.33, .30), (.20, .29), (.08, .17)]
    n = len(c); m = V((np.mean([x for x, _ in c]), np.mean([y for _, y in c]))); q = []
    for f, z in ((.90, -.020), (1.0, 0), (.90, .024)): q += [(m.x + (x - m.x) * f, m.y + (y - m.y) * f, z + .05 * (x / .6) ** 2) for x, y in c]
    q += [(m.x, m.y, .040), (m.x, m.y, -.030)]; t = [x for a in (0, 1) for i in range(n) for j in [(i + 1) % n] for x in ((a * n + i, a * n + j, (a + 1) * n + j), (a * n + i, (a + 1) * n + j, (a + 1) * n + i))] + [(2 * n + i, 2 * n + (i + 1) % n, 3 * n) for i in range(n)] + [((i + 1) % n, i, 3 * n + 1) for i in range(n)]
    if s < 0: q = [(-x, y, z) for x, y, z in q]
    p = Prim(q, t, 'asa' if cima else 'po2', 'asa', 0 if cima else 1, 180); k = V((s * (.415 if cima else .275), -.130 if cima else .175)); r = .085 if cima else .058; zz = lambda x: .05 * (abs(x) / .6) ** 2; o = []
    for w, (cr, e) in enumerate((('asa_olho', 1.), ('po', .56))):
        an = [2 * math.pi * i / 8 for i in range(8)]; h = .040 + .010 * w; v = [(k.x + r * e * 1.1 * math.cos(a), k.y + r * e * math.sin(a), h - .012 + zz(k.x)) for a in an] + [(k.x, k.y, h + .006 + zz(k.x))]; o.append(por_malha(v, [(i, (i + 1) % 8, 8) for i in range(8)], cr, 'olho_asa', w))
    return [p] + o


def pecas_poeira():
    c = G_('po', 'corpo'); z = AP
    for r, x, y, h in ((.200, 0, 0, 0), (.135, .165, .03, -.03), (.130, -.170, .02, .0), (.140, .055, .06, .150), (.120, -.080, .02, .165), (.130, .02, .13, -.07), (.120, -.03, -.03, -.135)): c.bola(r, (x, y, z + h), irr=0)
    c.fim(fundir=.030); P_ = [(V((s * .078, -.196, z + .045)), V((s * .25, -1, .22))) for s in (-1, 1)]; olhos_acesos(P_, .060, .56); risquinho(P_, .060)
    soltar([corda([(s * .012, -.232, z + .090), (s * .080, -.226, z + .118), (s * .158, -.178, z + .142)], [.013, .024, .012], 'olho', 'sobrancelha', s, 4) for s in (-1, 1)], 'sobrancelha'); soltar([corda([(-.055, -.196, z - .070), (-.02, -.208, z - .050), (.02, -.208, z - .050), (.055, -.196, z - .070)], [.008, .014, .014, .008], 'olho', 'boca', 0, 4)], 'boca')
    f = G_('olho', 'bocao'); f.bola(.050, (0, -.180, z - .068), (1.3, .5, .72), irr=0); f.fim(bevel=0); d = G_('po', 'dentes'); d.membro((-.044, -.212, z - .056), (.044, -.212, z - .056), .016, segs=4); d.fim(bevel=0)
    soltar([corda([(s * .050, -.02, z + .215), (s * .100, -.03, z + .350), (s * .185, -.05, z + .440), (s * .275, -.06, z + .440), (s * .320, -.06, z + .385)], [.016, .018, .026, .034, .012], 'asa_olho', 'antenas', s, 5) for s in (-1, 1)], 'antenas'); p = G_('asa_olho', 'patinhas'); [p.membro((s * .075, -.03, z - .20), (s * .085, -.045, z - .290), .024, .030, segs=5) for s in (-1, 1)]; p.fim(bevel=0)
    for s in (-1, 1): soltar(asa(s) + asa(s, False), 'asas')
    t = G_('trouxa', 'trouxa'); t.bola(.185, (0, 0, -.235), (1.06, 1.0, .90), irr=.02); t.membro((0, 0, -.10), (0, 0, -.035), .085, .045, segs=7); t.fim(bevel=0); soltar([botao((.186 * math.cos(R(a)) * math.cos(R(e)) * 1.04, .186 * math.sin(R(a)) * math.cos(R(e)), -.235 + .170 * math.sin(R(e))), (math.cos(R(a)) * math.cos(R(e)), math.sin(R(a)) * math.cos(R(e)), math.sin(R(e))), .042, .042, .016, 'trouxa2', 'bolinhas', i, 8, funda=1.) for i, (a, e) in enumerate(((255, 8), (310, 24), (205, 26), (285, -26), (0, 5), (180, 0), (60, 20), (120, 20)))], 'bolinhas')
    k = G_('no', 'no'); k.bola(.046, (0, 0, -.025), irr=0); [k.bola(.080, (s * .085, 0, .012), (1.15, .42, .60), (0, s * -28, 0), irr=0) for s in (-1, 1)]; k.fim(bevel=0); limpo('trouxa', 'bolinhas', 'no', a=.55); limpo('asa', 'olho_asa', 'antenas', a=.66); limpo('corpo', a=.72)


def junta_poeira(p):
    if p.nome in ('asa', 'olho_asa'): return 'asa' + ('E' if p.v[:, 0].mean() > 0 else 'D')
    return 'trouxa' if p.nome in ('trouxa', 'bolinhas', 'no') else 'patas' if p.nome == 'patinhas' else 'antenas' if p.nome == 'antenas' else 'corpo'


CARGA = {}


def poses_poeira():
    ps = modelar(pecas_poeira)[0]; rn = random.Random(5)
    for p in ps: p.junta = junta_poeira(p); uv_seca(p, rn, .85, casa=p.nome == 'corpo')
    voo, leva, tonto = ('risco', 'trouxa', 'bolinhas', 'no', 'bocao', 'dentes'), ('risco', 'boca'), ('olhos_acesos', 'orbita', 'sobrancelha', 'trouxa', 'bolinhas', 'no', 'boca', 'dentes')
    def pose(z, est, asa_, rx=0, ry=0, rz=0, sem=voo, dobra=0, saco=(0, 0), ant=0, x=0, y=0, pata=0, po=0, nome=None, asa_d=None):
        """asa_ = angulo (+ para cima); saco = (balanca de lado, para tras)."""
        C_ = mtr(x, y, z) @ em((0, 0, AP), achatar(est), mrot(rx - OLHA_CIMA, ry, rz)); J = dict(corpo=C_, antenas=C_ @ em((0, -.05, AP + .23), mrot(ant)), patas=C_ @ em((0, 0, AP - .2), mrot(pata)))
        for s, l, a in ((1, 'E', asa_), (-1, 'D', asa_ if asa_d is None else asa_d)): J['asa' + l] = C_ @ mtr(s * .10, .10, AP + .055) @ mrot(14 + dobra, 0, 0) @ mrot(0, -s * a, 0)
        J['trouxa'] = C_ @ mtr(0, -.045, AP - .300) @ mrot(9 + saco[1], saco[0], 0)
        if nome: CARGA[nome] = (J['trouxa'] @ np.array([0, 0, -.12, 1]))[:3]
        out = [p.mover(J[p.junta]) for p in ps if p.nome not in sem]
        if po: g = random.Random(po); out += [uv_cubo(pedrinha(g.uniform(.022, .038), (g.uniform(-.16, .16) + x, .10 + g.uniform(-.05, .10), AP + z - .30 - .20 * k - .05 * (po % 3)), 'po' if k % 2 else 'po2', po + k, n=0), random.Random(k)) for k in range(3)]
        return out
    ciclo = ((-.015, .94, 58, 0, -6), (.0, .99, 24, 6, 0), (.055, 1.06, -32, 14, 8), (.080, 1.04, -44, 4, 10), (.055, 1.0, -8, -10, 0), (.015, .96, 40, -12, -8)); q = {}
    for i, (z, est, a, dob, ant) in enumerate(ciclo):
        q[f'voar_{i}'] = pose(z, est, a, 3, (3, 2, 0, -3, -2, 0)[i], 0, voo, dob, ant=ant, pata=(14, 6, -8, -14, -4, 8)[i], po=11 + i)
        q[f'levar_{i}'] = pose(z * 1.5 - .02, est * (.985 if i in (0, 5) else 1.0), a * 1.12, 12, (4, 2, 0, -4, -2, 0)[i], 0, leva, dob, ((10, 5, -4, -11, -6, 4)[i], (-6, 0, 6, 8, 2, -4)[i]), ant - 6, pata=0, po=21 + i, nome=f'levar_{i}')
    q['cair_0'] = pose(.07, 1.12, 74, -26, 10, 0, tonto, -20, ant=-30, pata=24, asa_d=50); q['cair_1'] = pose(-.42, .96, 66, 18, 46, 20, tonto, 10, ant=20, pata=-30, asa_d=88, po=41); q['cair_2'] = pose(-.80, .84, 82, 34, -24, -30, tonto, 0, ant=30, pata=-40, asa_d=70)
    # o tapa no chao: um anel de po em volta, as asas ainda descendo
    baixo = lambda e, dz, a, b, rx: [p.mover(mtr(0, 0, dz) @ em((0, 0, AP), achatar(e), mrot(rx, 6, 10))) if p.junta != 'asaE' and p.junta != 'asaD' else p.mover(mtr((.10 if p.junta == 'asaE' else -.10), .06, .10) @ mrot(10, 0, 14) @ mrot(0, -a if p.junta == 'asaE' else b, 0)) for p in ps if p.nome not in tonto + ('patinhas', 'bocao', 'risco')]
    anel = lambda n, r, t0, t1, s0, h: [uv_seca(Prim(*massa._bola(g_.uniform(t0, t1), (r * math.cos(2 * math.pi * (i + .3 * g_.random()) / n), .85 * r * math.sin(2 * math.pi * i / n), h), (1.2, 1.1, .72), irr=.08, seme=s0 + i)[:2], 'po' if i % 2 else 'po2', 'nuvem', i), random.Random(i), 1.2) for g_ in (random.Random(s0),) for i in range(n)]
    q['cair_3'] = aparar_chao(baixo(.52, -AP + .12, 34, 40, 20), -.004) + aparar_chao(anel(8, .40, .070, .105, 51, .05), -.004); v, t, _ = massa._bola(.235, (0, 0, .01), (1.1, .95, .50), irr=.14, seme=6); v = np.array(v); v[:, 2] = np.maximum(v[:, 2], -.01); bolo = uv_seca(Prim(v, t, 'po', 'bolo'), random.Random(2), 1.2)
    fim_ = [p.mover(mtr((.06 if p.junta == 'asaE' else -.08), .02, .05) @ mrot(8, 0, 10) @ mrot(0, -16 if p.junta == 'asaE' else 26, 0) @ mesc(.92)) for p in ps if p.junta in ('asaE', 'asaD')] + [p.mover(mtr(.02, -.02, -AP - .12) @ em((0, 0, AP + .23), mrot(-14, 16, 0))) for p in ps if p.junta == 'antenas']
    q['cair_4'] = [bolo] + fim_ + migalhas(10, .46, .030, .060, 61, .0, ('po', 'po2'), .5); return q


# ================================================================== GRANDAO
OMBRO, COTOVELO, PESCOCO, TOPO = V((.92, -.02, 1.86)), V((1.24, -.12, 1.22)), (0, -.34, 1.98), V((0, -.58, 2.68))
CABECA = {}
TAM = 1.11       # modelado em 2,6 m; sai com o dobro da altura do Torrao


def pecas_grandao():
    c = G_('pedrao', 'corpo'); c.bola(1.0, (0, .10, 1.28), (1.10, .92, .98), irr=.02); c.bola(.80, (0, .20, 1.92), (1.26, .90, .72), irr=.02); c.bola(.86, (0, -.10, 1.02), (1.10, .98, .84), irr=0); c.fim(fundir=.085)
    h = G_('pedrao_cara', 'cabeca'); h.bola(.60, (0, -.58, 2.13), (1.16, .92, .94), irr=.02); h.bola(.44, (0, -.80, 1.84), (1.24, .80, .72), irr=0); h.fim(fundir=.060)
    b, f = G_('pedrao', 'braco'), G_('pedrao', 'antebraco'); u = G_('pedrao2', 'punho')
    for s in (-1, 1):
        x = V((s, 1, 1)); b.membro(V(OMBRO) * x, V(COTOVELO) * x, .33, .27, segs=10); f.membro(V(COTOVELO) * x, (s * 1.26, -.34, .74), .27, .34, segs=10)
        u.bola(.405, (s * 1.27, -.40, .50), (1.02, 1.02, .98), quad=.9, irr=.05); u.bola(.17, (s * 1.02, -.66, .58), (1, 1.1, .9), irr=0)
    b.fim(bevel=0); f.fim(bevel=0); u.fim(bevel=0); p, d = G_('pedrao', 'pernas'), G_('pedrao2', 'dedos')
    for s in (-1, 1):
        p.membro((s * .47, .06, .66), (s * .50, .0, .26), .35, .37, segs=10); p.bola(.38, (s * .51, -.08, .17), (1.02, 1.18, .56), irr=0)
        for k in (-1, 0, 1): d.bola(.120, (s * .51 + k * .21, -.47 + abs(k) * .06, .105), (.95, 1, .85), irr=0)
    p.fim(bevel=0); d.fim(bevel=0)
    # pedras claras nas costas, como as do Torrao; matinho seco nascendo no ombro
    q = G_('pedrao2', 'placas'); [q.bola(r, (x, y, z), e, irr=.10) for x, y, z, r, e in ((.66, .16, 2.36, .30, (1.15, .95, .72)), (-.70, .20, 2.32, .27, (1.1, 1, .75)), (.02, .56, 2.44, .34, (1.2, .9, .70)), (-.36, .84, 1.86, .25, (1, .7, 1)), (.52, .82, 1.66, .23, (1, .7, 1)))]; q.fim(bevel=0)
    m = G_('ramo', 'matinho'); [m.membro((-.62 + x * .2, .16, 2.48), (-.62 + x, .14 + y, 2.48 + z), .032, .010, segs=4) for x, y, z in ((-.10, 0, .20), (.02, .02, .27), (.12, -.02, .17))]; m.fim(bevel=0); limpo('matinho')
    # cara de vovo rabugento: olho pequeno, sobrancelha de taturana, narigao e bigode
    P_ = [(V((s * .235, -1.110, 2.135)), V((s * .28, -1, .16))) for s in (-1, 1)]; olhos_acesos(P_, .155, .54, n=11); risquinho([(c_ + V(n).normalized() * .035, n) for c_, n in P_], .135)
    e = G_('seca', 'sobrancelhas')
    for s in (-1, 1): e.membro((s * .075, -1.190, 2.292), (s * .270, -1.135, 2.390), .078, .098, segs=7); e.membro((s * .270, -1.135, 2.390), (s * .490, -.965, 2.440), .098, .052, segs=7)
    e.fim(bevel=0); n = G_('pedrao2', 'nariz'); n.bola(.158, (0, -1.225, 2.005), (1.12, .95, .92), irr=0); n.fim(bevel=0); g = G_('seca', 'bigode')
    for s in (-1, 1): tubos(g, [(s * .03, -1.255, 1.880), (s * .235, -1.225, 1.830), (s * .420, -1.090, 1.760), (s * .520, -1.000, 1.800)], .135, 8, .050)
    g.fim(bevel=0); k = G_('olho', 'bocao'); k.bola(.20, (0, -1.150, 1.690), (1.30, .55, .80), irr=0); k.fim(bevel=0); t = G_('seca', 'dentes'); [t.caixa((.110, .08, .125), (s * .085, -1.245, 1.610), (6, s * -4, 0)) for s in (-1, 1)]; t.fim(bevel=.02); limpo('sobrancelhas', 'bigode', 'dentes', a=.72)


def junta_grandao(p):
    l = 'E' if p.v[:, 0].mean() > 0 else 'D'
    return {'braco': 'braco' + l, 'antebraco': 'mao' + l, 'punho': 'mao' + l, 'pernas': 'perna' + l, 'dedos': 'perna' + l, 'corpo': 'corpo', 'placas': 'corpo', 'matinho': 'corpo'}.get(p.nome, 'cabeca')


def poses_grandao():
    ps = modelar(pecas_grandao)[0]; rn = random.Random(8); cabeca = next(p for p in ps if p.nome == 'cabeca')
    for p in ps: p.junta = junta_grandao(p); uv_seca(p, rn, .50, casa=p.nome in ('corpo', 'cabeca'))
    calmo, berra, tonto = ('risco', 'bocao', 'dentes'), ('risco',), ('olhos_acesos', 'orbita', 'bocao', 'dentes')
    def pose(nome, x=0, z=0, est=1, rx=0, ry=0, rz=0, cab=(0, 0, 0), be=(0, 0, 0), bd=(0, 0, 0), pe=(0, 0, 0), pd=(0, 0, 0), sem=calmo, y=0, M=None):
        """ry + tomba para +X; cab = (abaixa, vira, tomba); braco = (frente, abre, dobra); perna = (y, z, giro)."""
        W = np.eye(4) if M is None else M; C_ = W @ mtr(x, y, z) @ achatar(est) @ em((0, 0, .55), mrot(rx, ry, rz)); H_ = C_ @ em(PESCOCO, mrot(cab[0] - 15, cab[2], cab[1])); J = dict(corpo=C_, cabeca=H_); CABECA[nome] = H_
        for s, l, a in ((1, 'E', be), (-1, 'D', bd)): f = np.array([s, 1, 1]); J['braco' + l] = C_ @ em(np.array(OMBRO) * f, mrot(-a[0], 0, 0) @ mrot(0, -s * a[1], 0)); J['mao' + l] = J['braco' + l] @ em(np.array(COTOVELO) * f, mrot(-a[2], 0, 0))
        for l, k, sx in (('E', pe, .48), ('D', pd, -.48)): J['perna' + l] = W @ mtr(x * .25, k[0], k[1]) @ em((sx, .04, .55), mrot(k[2]))
        return [p.mover(J[p.junta]) for p in ps if p.nome not in sem]
    q = {}; passo = [   # pisa e afunda, passa o peso, levanta o outro pe, avanca; o braco e a cabeca chegam atrasados
        (.06, -.02, .955, 4, 4, -7, (6, 5, -4), (-22, 6, 6), (26, 4, 14), (.24, .02, 14), (-.26, 0, -10)), (.13, -.05, .925, 5, 8, -5, (9, 3, -7), (-14, 8, 10), (18, 6, 18), (.12, 0, 0), (-.20, .04, -18)),
        (.15, .02, .99, 1, 8, 0, (0, 0, -5), (2, 6, 6), (-2, 10, 10), (.0, 0, 0), (.02, .20, 14)), (.09, .05, 1.03, -2, 3, 5, (-5, -4, 0), (18, 4, 10), (-18, 8, 4), (-.10, 0, 4), (.22, .19, 22))]
    for i, (x, z, est, rx, ry, rz, cab, be, bd, pe, pd) in enumerate(passo):
        # E = +X apoia primeiro; a segunda metade e o espelho
        q[f'andar_{i}'] = pose(f'andar_{i}', x, z, est, rx, ry, rz, cab, be, bd, (-pe[0], pe[1], pe[2]), (-pd[0], pd[1], pd[2])); q[f'andar_{i + 4}'] = pose(f'andar_{i + 4}', -x, z, est, rx, -ry, -rz, (cab[0], -cab[1], -cab[2]), bd, be, (-pd[0], pd[1], pd[2]), (-pe[0], pe[1], pe[2]))
    q['bater_0'] = pose('bater_0', 0, -.05, .92, 9, 0, 0, (12, 0, 0), (-34, 14, 20), (-34, 14, 20), (.02, 0, 0), (.02, 0, 0), y=.06); q['bater_1'] = pose('bater_1', 0, .02, 1.05, -8, 0, 0, (-10, 0, 0), (104, 6, 34), (104, 6, 34), (.02, 0, 0), (.02, 0, 0), berra, .08); q['bater_2'] = pose('bater_2', 0, .06, 1.11, -15, 0, 0, (-16, 0, 0), (168, 2, 22), (168, 2, 22), (.05, .02, 8), (.05, .02, 8), berra, .10)
    q['bater_3'] = pose('bater_3', 0, -.05, .82, 23, 0, 0, (2, 0, 0), (52, -10, 4), (52, -10, 4), (.07, 0, 0), (.07, 0, 0), berra, -.14); q['bater_4'] = pose('bater_4', 0, -.02, .93, 17, 0, 0, (8, 0, 0), (50, 2, 14), (50, 2, 14), (.05, 0, 0), (.05, 0, 0), calmo, -.08); q['bater_5'] = pose('bater_5', 0, 0, 1.01, 5, 0, 0, (4, 0, 0), (16, 6, 8), (16, 6, 8), (.02, 0, 0), (.02, 0, 0), calmo, -.02)
    q['cair_0'] = pose('cair_0', .05, .0, .96, -13, 8, 6, (-14, 0, 10), (70, 40, 20), (40, 60, 30), (0, 0, 0), (.05, .07, 14), tonto + ('risco',) if False else tonto, .10); q['cair_1'] = pose('cair_1', .16, .02, 1.04, 12, 15, -6, (12, 0, 14), (30, 84, 10), (60, 74, 20), (-.02, 0, 0), (-.05, .34, 26), tonto, -.06); q['cair_2'] = pose('cair_2', -.16, .03, 1.06, -8, -15, 8, (-10, 0, -16), (110, 70, 10), (20, 90, 16), (-.02, .36, -18), (.0, 0, 0), tonto, .06)
    # racha, desaba, vira monte: a cabeca fica inteira em cima, de olho em X
    corpo = next(p for p in ps if p.nome == 'corpo'); S = [(0, -.50, 1.05), (.58, -.30, 1.25), (-.58, -.26, 1.20), (.50, .10, 2.05), (-.52, .10, 2.02), (.0, .50, 1.75), (.44, .56, 1.05), (-.46, .56, 1.05), (0, -.30, 1.80)]; meio = corpo.v.mean(0); cacos = fraturar(corpo, S, 'miolo_seco', .045)
    for c in cacos: uv_seca(c, random.Random(6), .50); c.junta = 'corpo'
    resto = [p for p in ps if p.nome in ('braco', 'antebraco', 'punho', 'pernas', 'dedos', 'placas')]; cab = [p for p in ps if p.junta == 'cabeca' and p.nome not in tonto]
    grupos = {}
    for p in resto: l = 'E' if p.v[:, 0].mean() > 0 else 'D'; grupos.setdefault({'braco': 'b' + l, 'antebraco': 'm' + l, 'punho': 'm' + l, 'pernas': 'p' + l, 'dedos': 'p' + l}.get(p.nome, f'x{p.i}'), []).append(p)
    lotes = [[c] for c in cacos] + list(grupos.values())
    def soltar_(abre, cai, gira, esc=1., piso_=0.):
        out = []; g = random.Random(4)
        for l in lotes:
            v = np.concatenate([p.v for p in l]); m = v.mean(0); d = m - meio; h = np.array([d[0], d[1], 0]) * abre; M = em(m, mrot(*[g.uniform(-gira, gira) for _ in range(3)]), mesc(esc)); z = min(p.mover(M).v[:, 2].min() for p in l); alvo = max(piso_, z - (m[2] - .30) * cai); out += [p.mover(mtr(h[0], h[1], alvo - z) @ M) for p in l]
        return out
    def topo(nome, dx, dy, z, rx, ry, rz, est=1.):      # z = altura do queixo
        M = em((0, -.6, 2.0), mrot(rx, ry, rz)) @ achatar(est, (0, -.6, 1.55)); b = min(p.mover(M).v[:, 2].min() for p in cab if p.nome == 'cabeca'); H_ = mtr(dx, dy, z - b) @ M; CABECA[nome] = H_; return [p.mover(H_) for p in cab]
    q['cair_3'] = soltar_(.07, .02, 3) + topo('cair_3', 0, 0, 1.52, -6, -5, 0) + migalhas(5, 1.25, .05, .08, 3, miolo=.8); q['cair_4'] = soltar_(.22, .42, 16) + topo('cair_4', .02, .02, 1.10, 8, 9, 4) + migalhas(6, 1.35, .05, .09, 5, miolo=.75)
    q['cair_5'] = soltar_(.36, .86, 42, .94) + topo('cair_5', 0, .16, .74, -10, -8, -6, .92) + migalhas(8, 1.55, .06, .10, 7, miolo=.7)
    # monte: os maiores embaixo, em roda; punhos na frente, como quem deitou
    def monte_(sobe, esc):
        g = random.Random(2); out = []; lugar = [(.52, .10, 0), (-.54, .12, 0), (0, .62, 0), (.02, -.10, .02), (.66, .66, 0), (-.68, .62, 0), (.30, .34, .34), (-.30, .36, .34), (0, .30, .55)]
        for c, l in zip(sorted(cacos, key=lambda c: -np.ptp(c.v, 0).prod()), lugar): m = c.v.mean(0); e = c.mover(mtr(*(np.array(l) - m)) @ em(m, mrot(g.uniform(-70, 70), g.uniform(-60, 60), g.uniform(0, 360)), mesc(esc, esc, esc * .82))); out.append(e.mover(mtr(0, 0, l[2] + sobe * l[2] - e.v[:, 2].min() - .04)))
        for k, (dx, dy, rz) in dict(mE=(1.02, -.58, -40), mD=(-1.02, -.60, 34), bE=(1.24, .36, 60), bD=(-1.26, .30, -50), pE=(.86, .98, 150), pD=(-.90, .96, 200)).items():
            l = grupos[k]; v = np.concatenate([p.v for p in l]); m = v.mean(0); M = em(m, mrot(62 if k[0] != 'p' else -80, 0, rz), mesc(.86)); z = min(p.mover(M).v[:, 2].min() for p in l); out += [p.mover(mtr(dx - m[0], dy - m[1], -z - .03) @ M) for p in l]
        for i, (x, y, z) in enumerate(((.40, .60, .62), (-.44, .56, .58), (.0, .92, .40), (-1.30, -.10, 0), (1.34, -.06, 0))):
            c = grupos[f'x{i}'][0]; m = c.v.mean(0); e = c.mover(mtr(x - m[0], y - m[1], 0) @ em(m, mrot(g.uniform(-30, 30), 0, g.uniform(0, 360)), mesc(.9))); out.append(e.mover(mtr(0, 0, z - e.v[:, 2].min() - .02)))
        return out
    q['cair_6'] = monte_(.12, .84) + topo('cair_6', .0, .34, .52, 2, 8, 6, 1.0) + migalhas(9, 1.55, .06, .11, 9, miolo=.75); q['cair_7'] = monte_(0, .82) + topo('cair_7', .0, .30, .26, 4, 12, 8, .86) + migalhas(12, 1.60, .06, .12, 11, miolo=.75)
    for k in list(CABECA): CABECA[k] = mesc(TAM) @ CABECA[k]
    return {k: [p.mover(mesc(TAM)) for p in x] for k, x in q.items()}


# ------------------------------------------------------------------ chapeus: origem no alto da cabeca; vao com Materiais.fresca(), senao o pano racha
def flor_seca(p, n, r, cor_, i):
    M = Matrix.Translation(p) @ V(n).normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Rotation(i * 1.3, 4, 'Z'); k = 10; v = [tuple(M @ V((r * (1 if a % 2 == 0 else .52) * math.cos(2 * math.pi * a / k), r * (1 if a % 2 == 0 else .52) * math.sin(2 * math.pi * a / k), r * (.18 if a % 2 == 0 else .02)))) for a in range(k)] + [tuple(M @ V((0, 0, r * .05))), tuple(M @ V((0, 0, -r * .25)))]
    m = [tuple(M @ V((r * .30 * math.cos(2 * math.pi * a / 6), r * .30 * math.sin(2 * math.pi * a / 6), r * .06))) for a in range(6)] + [tuple(M @ V((0, 0, r * .30)))]
    return [por_malha(v, [(a, (a + 1) % k, 10) for a in range(k)] + [((a + 1) % k, a, 11) for a in range(k)], cor_, 'petalas', i, 60), por_malha(m, [(a, (a + 1) % 6, 6) for a in range(6)], 'vime2', 'miolinho', i)]


def chapeu_primavera():
    """Coroa de flor seca: ramo trancado e dez flores de tamanhos diferentes."""
    g = G_('ramo', 'ramo'); n = 12; anel = lambda i, k=0: V((.50 * math.cos(2 * math.pi * i / n), .44 * math.sin(2 * math.pi * i / n), -.13 + .035 * math.sin(i * 2.3 + k))); tubos(g, [anel(i) for i in range(n + 1)], .060, 5); g.fim(bevel=0); ps = []
    for i in range(10): a = 2 * math.pi * (i + .25) / 10; p = V((.53 * math.cos(a), .47 * math.sin(a), -.085 + .03 * (i % 2))); ps += flor_seca(p + V((0, 0, .02)), (math.cos(a) * .9, math.sin(a) * .9 - .15, .85), (.185, .145, .165)[i % 3], ('flor_seca', 'flor_seca2', 'flor_seca3')[i % 3], i)
    soltar(ps, 'flores'); f = G_('ramo', 'folhinhas'); [f.bola(.10, (.55 * math.cos(a), .49 * math.sin(a), -.18), (1.3, .6, .28), (0, 30, math.degrees(a)), irr=0) for a in (.3, 1.55, 2.8, 4.1, 5.3)]; f.fim(bevel=0)


def chapeu_verao():
    """Chapeu de palha de praia, de aba enorme e mole, com oculos escuros em cima."""
    n = 18; v = []; perf = [(.30, .02, 0), (.62, -.10, .02), (.98, -.17, .075), (1.0, -.205, .075), (.60, -.165, .02), (.40, -.10, 0)]; T_ = Matrix.Translation((0, .04, -.03)) @ Matrix.Rotation(R(-7), 4, 'X')
    for r, z, w in perf: v += [tuple(T_ @ V((r * math.cos(2 * math.pi * i / n), r * .94 * math.sin(2 * math.pi * i / n), z + w * math.sin(2 * math.pi * i / n * 3 + .7)))) for i in range(n)]
    t = [x for k in range(len(perf) - 1) for i in range(n) for j in [(i + 1) % n] for x in ((k * n + i, (k + 1) * n + i, (k + 1) * n + j), (k * n + i, (k + 1) * n + j, k * n + j))]; soltar([por_malha(v, t, 'palha_chapeu', 'aba', 0, 70)], 'aba')
    c = G_('palha_chapeu', 'copa'); c.torno([(0, -.14), (.50, -.14), (.52, .02), (.47, .26), (.30, .38), (0, .40)], segs=14, M=T_, esc=(1, .94, 1)); c.fim(bevel=0); f = G_('fita', 'fita'); f.torno([(.44, .0), (.542, .005), (.528, .125), (.44, .13)], segs=14, M=T_, esc=(1, .94, 1)); f.fim(bevel=0)
    for z, r in ((.20, .492), (.31, .405)): k = G_('palha_chapeu2', 'trama'); k.torno([(r - .05, z - .018), (r + .015, z - .018), (r + .010, z + .018), (r - .05, z + .018)], segs=14, M=T_, esc=(1, .94, 1)); k.fim(bevel=0)
    o = G_('olho', 'oculos'); [o.bola(.150, T_ @ V((s * .185, -.475, .165)), (1.05, .42, .80), (-16, 0, s * 18), irr=0) for s in (-1, 1)]; o.membro(T_ @ V((-.06, -.525, .195)), T_ @ V((.06, -.525, .195)), .028, segs=4); o.fim(bevel=0)


def chapeu_outono():
    """Cesto de vime cheio de folha de outono, com a alca em pe."""
    c = G_('vime', 'cesto'); c.torno([(0, -.16), (.40, -.16), (.50, .05), (.555, .22), (.50, .225), (.44, .10), (0, .10)], segs=14); c.fim(bevel=0); t = G_('vime2', 'trama')
    for z, r in ((-.06, .452), (.07, .512), (.205, .552)): t.torno([(r - .06, z - .032), (r + .020, z - .032), (r + .024, z + .030), (r - .06, z + .032)], segs=14)
    t.fim(bevel=0); a = G_('vime2', 'alca'); tubos(a, [(.52 * math.cos(x), 0, .20 + .50 * math.sin(x)) for x in np.linspace(0, math.pi, 8)], .040, 5); a.fim(bevel=0); monte((0, 0, .12), .49, .47, .24, 'folha_o2', 'folhas_fundo', 11, 4); ps = []; g = random.Random(7)
    for i in range(20):       # folha: losango gordo de cinco pontas, assentado em qualquer jeito
        r = .47 * math.sqrt((i + .5) / 20) * (1.12 if i > 16 else 1); w = i * 2.4; p = V((r * math.cos(w), r * math.sin(w), .37 - .55 * r * r + g.uniform(-.01, .05) - (.10 if i > 16 else 0))); M = Matrix.Translation(p) @ Euler((g.uniform(-.6, .6), g.uniform(-.6, .6) + (.7 if i > 16 else 0) * math.cos(w), g.uniform(0, 6))).to_matrix().to_4x4(); k = g.uniform(.125, .175)
        c_ = [(0, -1.1), (.55, -.45), (.80, .10), (.32, .35), (0, 1.05), (-.32, .35), (-.80, .10), (-.55, -.45)]; q = [tuple(M @ V((x * k, y * k, 0))) for x, y in c_] + [tuple(M @ V((0, -.05 * k, .035))), tuple(M @ V((0, -.05 * k, -.02)))]; ps.append(por_malha(q, [(j, (j + 1) % 8, 8) for j in range(8)] + [((j + 1) % 8, j, 9) for j in range(8)], ('folha_o1', 'folha_o3', 'folha_o2')[i % 3], 'folhas', i))
    soltar(ps, 'folhas')


def chapeu_inverno():
    """Gorro de la com pompom caido e cachecol dando a volta no pescoco."""
    T_ = Matrix.Translation((0, .03, -.02)) @ Matrix.Rotation(R(-6), 4, 'X'); g = G_('la_gorro', 'gorro'); g.torno([(0, -.10), (.55, -.10), (.545, .06), (.46, .27), (.27, .42), (0, .47)], segs=14, M=T_, esc=(1, .94, 1)); g.fim(bevel=0); f = G_('la_gorro3', 'listra'); f.torno([(.44, .10), (.545, .08), (.505, .19), (.42, .20)], segs=14, M=T_, esc=(1, .94, 1)); f.fim(bevel=0)
    m = 26; v = [tuple(T_ @ V(((r + (o if i % 2 else 0)) * math.cos(2 * math.pi * i / m), .94 * (r + (o if i % 2 else 0)) * math.sin(2 * math.pi * i / m), z))) for r, z, o in ((.50, -.15, 0), (.575, -.19, .055), (.615, -.08, .065), (.575, .035, .055), (.50, .03, 0)) for i in range(m)]
    soltar([por_malha(v, [x for k in range(4) for i in range(m) for j in [(i + 1) % m] for x in ((k * m + i, k * m + j, (k + 1) * m + j), (k * m + i, (k + 1) * m + j, (k + 1) * m + i))], 'la_gorro2', 'barra', 0, 90)], 'barra'); p = G_('la_gorro2', 'pompom'); p.bola(.170, T_ @ V((.02, -.02, .56)), irr=.10); p.fim(bevel=0)
    c = G_('la_gorro3', 'cachecol'); n = 14; q = [V((.72 * math.cos(2 * math.pi * i / n), .10 + .66 * math.sin(2 * math.pi * i / n), -.98 + .05 * math.sin(i * 1.7) + .10 * math.sin(2 * math.pi * i / n))) for i in range(n + 1)]; tubos(c, q, .150, 7); c.membro((.44, -.50, -1.02), (.56, -.66, -1.42), .125, .135, segs=7); c.membro((.56, -.66, -1.42), (.60, -.70, -1.72), .135, .125, segs=7); c.fim(bevel=0)
    l = G_('la_gorro', 'listras_cachecol'); [l.torno([(.10, -.045), (.160, -.045), (.160, .045), (.10, .045)], segs=8, M=Matrix.Translation(o) @ V(d).to_track_quat('Z', 'Y').to_matrix().to_4x4()) for o, d in ((V((.575, -.675, -1.52)), (.04, -.04, -.30)), (V((.50, -.58, -1.22)), (.12, -.16, -.40)))]; l.fim(bevel=0); r = G_('la_gorro2', 'franja'); [r.membro((.60 + x, -.70, -1.80), (.61 + x * 1.3, -.71, -1.95), .034, segs=4) for x in (-.08, 0, .08)]; r.fim(bevel=0)


CHAPEUS = {'Grandao_chapeu_primavera': (chapeu_primavera, 650), 'Grandao_chapeu_verao': (chapeu_verao, 650), 'Grandao_chapeu_outono': (chapeu_outono, 900), 'Grandao_chapeu_inverno': (chapeu_inverno, 900)}


# ------------------------------------------------------------------ escrever
def escrever(nome, poses, lim, fundidos, alc, saida, quais=None, chapeus=None):
    """Vivo usa uma densidade so, para a malha nao piscar entre as poses. Cada pose de queda ou de quebra usa a maior que couber."""
    grupo = lambda k: k if k.startswith(('cair_', 'quebra_')) and k != 'cair_0' else 'nua' if 'nua' in k else k.split('_')[0] if nome == 'casca' or k.startswith('levar') else 'vivo'; q, dens = {}, {}; falta = None
    for d in (22, 20, 18, 16, 15, 14, 13, 12, 11, 10, 9, 8, 7, 6, 5):
        limpar(); Q.dens = d; Q.minimo = 5; Q.fundido = {k: round(v * min(1, .50 + d / 32)) for k, v in fundidos.items()}; r = {k: x for k, x in poses().items() if bate(k, quais)}
        if falta is None: ordem = list(r); falta = list(dict.fromkeys(map(grupo, r)))
        for x in list(falta):
            ks = [k for k in r if grupo(k) == x]
            if not RASCUNHO and max(contar(r[k]) for k in ks) > lim * 1.9: continue
            c = {k: aparar_chao(cortar(r[k]), -.004) for k in ks}
            if max(map(contar, c.values())) <= lim * (1.35 if RASCUNHO else 1): q.update(c); falta.remove(x); dens[x] = d
        if not falta: break
    else: raise SystemExit(f'{nome} nao coube: {falta}')
    print(nome, 'densidade', dens, 'max', {x: max(contar(q[k]) for k in q if grupo(k) == x) for x in dens}, flush=True); g = glb.Glb()
    for k in ordem: g.no(k, mesh=g.malha(k, fechar_(q[k], alc)))
    for n, (fn, l) in (chapeus or {}).items():
        if not bate(n, quais): continue
        def faz(): limpar(); rn = random.Random(3); ps = [uv_seca(p, rn, .8).mover(mesc(TAM)) for p in modelar(fn)[0]]; return cortar(ps, ceu=False)
        ps, d = caber(faz, l * (2 if RASCUNHO else 1), minimo=5); g.no(n, mesh=g.malha(n, fechar_(ps, .35, False))); print(n, contar(ps), '/', l, 'densidade', d, flush=True)
    a = os.path.join(saida, nome + '.glb'); g.salvar(a + '.tmp'); os.replace(a + '.tmp', a)


def encaixe(M, p):
    """Lugar e giro (quaternio xyzw) de uma matriz do Blender, no eixo da Godot."""
    c = (M @ np.array([*p, 1.]))[:3]; _, r, _ = glb.decompor(glb.matriz(M)); return [round(float(x), 3) for x in glb.girar(c[None])[0]], [round(float(x), 4) for x in r]


def principal():
    a = sys.argv[1:]; saida = SAIDA
    if '--saida' in a: i = a.index('--saida'); saida = a[i + 1]; del a[i:i + 2]
    todos = ('casca', 'poeira', 'grandao'); quem = [x for x in a if x in todos] or todos; quais = [x for x in a if x not in todos] or None
    if (quais or RASCUNHO) and saida == SAIDA: sys.exit('com nomes de pose ou em rascunho, diga outra --saida')
    os.makedirs(saida, exist_ok=True); comecar(); B.E.cores.update(CORES)
    if 'casca' in quem: escrever('casca', poses_casca, 1500, dict(corpo=170, cabeca=260), .30, saida, quais)
    if 'poeira' in quem: escrever('poeira', poses_poeira, 1500, dict(corpo=520), .30, saida, quais); escrever_json(os.path.join(saida, 'poeira.json'), {k: dict(carga=gd(v)) for k, v in CARGA.items()})
    if 'grandao' in quem:
        escrever('grandao', poses_grandao, 4000, dict(corpo=900, cabeca=620), .80, saida, quais, CHAPEUS); escrever_json(os.path.join(saida, 'grandao.json'), {k: dict(zip(('cabeca', 'giro'), encaixe(M, TOPO))) for k, M in CABECA.items()})


if __name__ == '__main__': principal()
