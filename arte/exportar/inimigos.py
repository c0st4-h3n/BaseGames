"""Farelo e Torrao: poses prontas por troca de malha (farelo.glb e torrao.glb)."""
import os, sys
import numpy as np
from massa import *
import glb, massa


OLHA_CIMA = 9       # rosto levemente voltado para a camera, que olha de cima


def mrot(rx=0, ry=0, rz=0): return np.array(Euler((R(rx), R(ry), R(rz))).to_matrix().to_4x4())
def mtr(x=0, y=0, z=0): m = np.eye(4); m[:3, 3] = x, y, z; return m
def mesc(x, y=None, z=None): return np.diag([x, x if y is None else y, x if z is None else z, 1.])
def em(piv, *ms):
    m = np.eye(4)
    for k in ms: m = m @ k
    return mtr(*piv) @ m @ mtr(*[-a for a in piv])
def achatar(z, piv=(0, 0, 0)): k = 1 / math.sqrt(z); return em(piv, mesc(k, k, z))


def fraturar(p, sementes, miolo, bisel=.014):
    """Parte um pedaco fechado em cacos (Voronoi por planos), com miolo mais escuro e quina amassada."""
    cacos = []; S = [V(s) for s in sementes]
    for i, a in enumerate(S):
        bm = bmesh.new(); vs = [bm.verts.new(x) for x in p.v]
        for t in p.t: bm.faces.new([vs[k] for k in t])
        bm.normal_update(); lay = bm.faces.layers.int.new('miolo')
        for j, b in enumerate(S):
            if i == j or not bm.faces: continue
            n = (b - a).normalized()
            r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(a + b) / 2, plane_no=n, clear_outer=True, dist=1e-5)
            c = [e for e in r['geom_cut'] if isinstance(e, bmesh.types.BMEdge) and e.is_boundary]
            if not c: continue
            f = bmesh.ops.contextual_create(bm, geom=c)['faces'] if False else bmesh.ops.holes_fill(bm, edges=c, sides=0)['faces']
            for x in f: x[lay] = 1
        if len(bm.faces) < 4: bm.free(); continue
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bmesh.ops.dissolve_degenerate(bm, dist=.012, edges=bm.edges)
        bm.normal_update()
        q = [e for e in bm.edges if len(e.link_faces) == 2 and any(f[lay] for f in e.link_faces) and e.calc_face_angle(0) > R(35)]
        if bisel: bmesh.ops.bevel(bm, geom=q, offset=bisel, segments=1, profile=.5, affect='EDGES', clamp_overlap=True)
        bmesh.ops.triangulate(bm, faces=bm.faces); bm.verts.index_update()
        v = [x.co[:] for x in bm.verts]; t = [[x.index for x in f.verts] for f in bm.faces]; m = np.array([f[lay] for f in bm.faces]); bm.free()
        k = np.lexsort(np.sort(t, 1).T); t, m = np.array(t)[k], m[k]
        base = p.cor[0]; cor = np.where(m[:, None] > 0, np.array(B.rgb(B.E.cores[miolo])[:3]), base)
        c = Prim(v, t, cor, 'caco', i, 78, alfa=1.); c.centro = c.v.mean(0); cacos.append(c)
    return cacos


def pedrinha(r, pos, cor, seme, esc=(1, 1, .8), n=1):
    bm = bmesh.new(); vs = bmesh.ops.create_icosphere(bm, subdivisions=n, radius=1)['verts']
    for v in vs: v.co *= 1 + .34 * noise.noise(v.co * 1.3 + V((seme * 5.1, seme * 2.3, seme)))
    g = random.Random(seme); bmesh.ops.transform(bm, matrix=Matrix.LocRotScale(V(pos), Euler([g.uniform(0, 6) for _ in range(3)]), V((r, r, r))), verts=vs)
    v, t = _bm_(bm); v = np.array(v); v[:, 2] = pos[2] + (v[:, 2] - pos[2]) * esc[2]
    return Prim(v, t, cor, 'migalha', seme, 180)


def _bm_(bm): return massa._bm(bm)


def assentar(ps, z=0.):
    """Encosta o conjunto no chao."""
    m = min(p.v[:, 2].min() for p in ps); return [p.mover(mtr(0, 0, z - m)) for p in ps]


def boca(r, z, prof, tipo, cor='olho'):
    if tipo == 'aberta':      # bocao com dois dentes de massa seca
        g = GLeve(cor, 'bocao'); g.bola(r * .34, (0, -r * prof * .93, z - r * .36), (1.12, .34, .86), irr=0); g.fim(bevel=0)
        d = GLeve('seca', 'dentes')
        for s in (-1, 1): d.bola(r * .085, (s * r * .14, -r * prof * 1.035, z - r * .155), (1, .6, .9), irr=0)
        d.fim(bevel=0)


def olho_apagado(r, z, prof):
    """Olho sem brilho, em risco: acabou a birra."""
    g = GLeve('olho', 'risco')
    for s in (-1, 1): g.membro((s * r * .2, -r * prof * 1.01, z + r * .1), (s * r * .52, -r * prof * .93, z + r * .02), r * .05)
    g.fim(bevel=0)


# ------------------------------------------------------------------ montagem dos pedacos com junta
def juntas(ps, corpo_nome):
    """Quem segue quem, pelo nome da peca, pela ordem da primitiva e pelo lado."""
    for p in ps:
        lado = 'E' if p.v[:, 0].mean() > 0 else 'D'
        if corpo_nome == 'farelo':
            p.junta = 'pe' + lado if p.nome == 'pes' else 'braco' + lado if p.nome == 'farelo' and p.i >= 3 else 'corpo'
        else:
            if p.nome == 'torrao' and p.i: p.junta = ('perna' if p.i % 2 else 'braco') + lado
            elif p.nome == 'placas' and p.i >= 3: p.junta = 'braco' + lado
            else: p.junta = 'corpo'
        if p.nome in ('orbita', 'olhos_acesos', 'boca_seca', 'bocao', 'dentes', 'risco'): p.junta = 'rosto'
    return ps


def montar(ps, J, sem=()):
    out = []
    for p in ps:
        if p.nome in sem: continue
        out.append(p.mover(J.get(p.junta, np.eye(4))))
    return out


def farelo_poses():
    def peca(): T.farelo(); boca(.3, .43, .92, 'aberta'); olho_apagado(.3, .43, .92)
    ps = juntas(modelar(peca)[0], 'farelo'); rn = random.Random(3)
    for p in ps: uv_cubo(p, rn, 1.35)
    normal_, comendo, apagado = ('bocao', 'dentes', 'risco'), ('boca_seca', 'risco'), ('olhos_acesos', 'bocao', 'dentes', 'orbita', 'boca_seca')
    def pose(z, est, rx, ry, be, bd, pe, pd, rosto=0, sem=normal_, y=0):
        """z sobe, est estica, rx cabeceia (+ = para a frente), braco = (abre, balanca), pe = (y, z, giro)."""
        C_ = mtr(0, y, z) @ achatar(est) @ em((0, 0, .1), mrot(rx - OLHA_CIMA, ry, 0)); J = dict(corpo=C_, rosto=C_ @ mtr(0, 0, rosto))
        J['bracoE'] = C_ @ em((.24, -.04, .43), mrot(be[1], -be[0], 0)); J['bracoD'] = C_ @ em((-.24, -.04, .43), mrot(bd[1], bd[0], 0))
        for n, k, x in (('peE', pe, .14), ('peD', pd, -.14)): J[n] = mtr(0, k[0], k[1]) @ em((x, 0, .06), mrot(k[2]))
        return montar(ps, J, sem)
    q = {
        'andar_0': pose(.012, .84, 2, 0, (-4, -28), (-4, -28), (-.03, 0, 0), (-.03, 0, 0)),
        'andar_1': pose(.07, 1.17, 9, 3, (8, 18), (8, 18), (.05, .015, 24), (.03, .03, 20)),
        'andar_2': pose(.25, 1.05, 2, 5, (52, 10), (58, 10), (.02, .20, 14), (-.02, .23, 8)),
        'andar_3': pose(.20, 1.08, -8, 4, (66, -6), (60, -6), (-.06, .15, -20), (-.08, .18, -24)),
        'andar_4': pose(.012, .79, -5, -3, (30, -10), (26, -10), (-.05, 0, 0), (-.05, 0, 0)),
        'andar_5': pose(0, .98, 0, -5, (2, -8), (4, -8), (0, 0, 0), (0, 0, 0)),
        'comer_0': pose(0, 1.12, -16, 0, (58, -50), (58, -50), (0, 0, 0), (0, 0, 0), sem=comendo),
        'comer_1': pose(.01, .88, 13, 0, (-4, -66), (-4, -66), (.02, 0, 0), (.02, 0, 0), y=-.06),
    }
    # cair: bambeia, racha, desmonta, vira montinho
    q['cair_0'] = pose(0, .88, -15, 9, (70, -30), (40, -30), (0, 0, 0), (-.03, .04, 25), sem=('bocao', 'dentes', 'olhos_acesos', 'boca_seca'))
    corpo = next(p for p in ps if p.nome == 'farelo' and p.i == 0); inteiro = corpo.v.mean(0)
    sem_ = [(0, -.17, .50), (.16, -.12, .36), (-.16, -.12, .36), (.15, .08, .52), (-.14, .08, .53), (0, .16, .36), (.02, -.05, .22)]
    cacos = fraturar(corpo, sem_, 'miolo_seco', .012)
    for c in cacos: uv_cubo(c, random.Random(5), 1.35)
    resto = [p for p in ps if p.nome in ('farelo', 'pes') and p is not corpo]; risco = [p for p in ps if p.nome == 'risco']
    def soltar(abre, cai, gira, chao, extra=(), esc=1.):
        out = []; g = random.Random(9)
        for c in cacos + resto:
            m = c.v.mean(0); d = m - inteiro; h = np.array([d[0], d[1], 0]) * abre * (1.15 if c in resto else 1); a = [g.uniform(-gira, gira) for _ in range(3)]
            e = c.mover(em(m, mrot(*a), mesc(esc))); z = e.v[:, 2].min()
            alvo = chao(m) if chao else z - (m[2] - .1) * cai
            out.append(e.mover(mtr(h[0], h[1], max(0, alvo) - z)))
        return out + list(extra)
    mig = lambda n, raio, r0, r1, z, s0: [uv_cubo(pedrinha(g_.uniform(r0, r1), (raio * math.sqrt((i + .5) / n) * math.cos(i * 2.4), .85 * raio * math.sqrt((i + .5) / n) * math.sin(i * 2.4), z(i / n)), 'seca' if i % 3 else 'seca2', s0 + i), random.Random(i)) for g_ in (random.Random(s0),) for i in range(n)]
    q['cair_1'] = soltar(.28, .12, 11, None, [p.mover(mtr(0, -.055, -.035) @ em((0, -.28, .45), mrot(8, 7, 0))) for p in risco] + mig(4, .42, .022, .035, lambda k: .03, 40))
    q['cair_2'] = soltar(.75, .84, 46, None, mig(6, .52, .03, .05, lambda k: .035, 60), .86)
    # montinho: um bolo baixo de farinha de massa com as migalhas por cima e em volta
    v, t, _ = massa._bola(.30, (0, 0, .015), (1.06, .92, .50), irr=.13, seme=3, denso=1); v = np.array(v); v[:, 2] = np.maximum(v[:, 2], -.01)
    bolo = uv_cubo(Prim(v, t, 'seca', 'bolo'), random.Random(2), 1.2)
    alto = lambda x, y: .13 * max(0, 1 - (x / .31) ** 2 - (y / .27) ** 2) ** .5; g = random.Random(80); q['cair_3'] = [bolo]
    for i in range(15):
        d = .40 * math.sqrt((i + .4) / 15); x, y = d * math.cos(i * 2.4), .88 * d * math.sin(i * 2.4); r = g.uniform(.045, .085)
        q['cair_3'].append(uv_cubo(pedrinha(r, (x, y, alto(x, y) + r * .25), 'seca2' if i % 3 == 0 else 'seca', 80 + i), random.Random(i)))
    return q


def torrao_poses():
    def peca(): T.torrao(); olho_apagado(.62, .92, .87)
    ps = juntas(modelar(peca)[0], 'torrao'); rn = random.Random(8)
    for p in ps: uv_cubo(p, rn, 1.35)
    def pose(x, z, est, rx, ry, rz, be, bd, pe, pd, sem=('risco',), y=0):
        """ry = balanco para o lado; braco = (abre, frente, dobra); perna = (y, z, giro)."""
        C_ = mtr(x, y, z) @ achatar(est) @ em((0, 0, .3), mrot(rx - OLHA_CIMA, ry, rz)); J = dict(corpo=C_, rosto=C_)
        J['bracoE'] = C_ @ em((.56, -.02, .98), mrot(be[1], -be[0], 0)); J['bracoD'] = C_ @ em((-.56, -.02, .98), mrot(bd[1], bd[0], 0))
        for n, k, a in (('pernaE', pe, .31), ('pernaD', pd, -.31)): J[n] = mtr(x * .3, k[0], k[1]) @ em((a, 0, .3), mrot(k[2]))
        return montar(ps, J, sem)
    q = {   # E = lado +X. Peso passa de uma perna para a outra; o corpo cai sobre a perna de apoio.
        'andar_0': pose(.03, .0, .95, 3, 5, -8, (6, 24), (6, -30), (-.22, 0, -10), (.17, .02, 16)),
        'andar_1': pose(.09, .04, .985, 1, 10, -3, (10, 8), (14, -10), (-.05, 0, 0), (.06, .19, 24)),
        'andar_2': pose(.05, .075, 1.03, 0, 6, 4, (6, -12), (12, 14), (.09, 0, 8), (-.14, .20, -10)),
        'andar_3': pose(-.03, .0, .95, 3, -5, 8, (6, -30), (6, 24), (.17, .02, 16), (-.22, 0, -10)),
        'andar_4': pose(-.09, .04, .985, 1, -10, 3, (14, -10), (10, 8), (.06, .19, 24), (-.05, 0, 0)),
        'andar_5': pose(-.05, .075, 1.03, 0, -6, -4, (12, 14), (6, -12), (-.14, .20, -10), (.09, 0, 8)),
        'bater_0': pose(0, .03, 1.08, -14, 0, 0, (14, -168), (14, -168), (.03, 0, 0), (.03, 0, 0), y=.05),
        'bater_1': pose(0, .02, .86, 13, 0, 0, (-12, -46), (-12, -46), (.05, 0, 0), (.05, 0, 0), y=-.12),
        'bater_2': pose(0, .02, .97, 6, 0, 0, (4, -34), (4, -34), (.02, 0, 0), (.02, 0, 0), y=-.03),
        'cair_0': pose(.03, -.01, .95, -9, 8, 5, (42, -20), (22, -46), (0, 0, 0), (.04, .05, 16), sem=('olhos_acesos', 'boca_seca')),
    }
    corpo = next(p for p in ps if p.nome == 'torrao' and p.i == 0); inteiro = corpo.v.mean(0)
    sem_ = [(-.02, -.34, 1.02), (.36, -.22, .72), (-.36, -.22, .70), (.32, .12, 1.12), (-.30, .10, 1.14), (.26, .30, .62), (-.26, .30, .64), (.02, -.12, .44)]
    cacos = fraturar(corpo, sem_, 'miolo_seco', .026)
    for c in cacos: uv_cubo(c, random.Random(6), 1.35)
    resto = [p for p in ps if p.nome in ('torrao', 'placas') and p is not corpo]; risco = [p for p in ps if p.nome == 'risco']
    def soltar(abre, cai, gira, lista, esc=1.):
        out = []; g = random.Random(4)
        for c in lista:
            m = c.v.mean(0); d = m - inteiro; h = np.array([d[0], d[1], 0]) * abre; a = [g.uniform(-gira, gira) for _ in range(3)]
            e = c.mover(em(m, mrot(*a), mesc(esc))); z = e.v[:, 2].min(); out.append(e.mover(mtr(h[0], h[1], max(0, z - (m[2] - .15) * cai) - z)))
        return out
    mig = lambda n, raio, r0, r1, s0: [uv_cubo(pedrinha(g_.uniform(r0, r1), (raio * math.cos(i * 2.4 + s0), .8 * raio * math.sin(i * 2.4 + s0), .04), 'seca' if i % 2 else 'seca2', s0 + i), random.Random(i)) for g_ in (random.Random(s0),) for i in range(n)]
    q['cair_1'] = soltar(.20, .10, 7, cacos + resto) + [p.mover(mtr(0, -.10, -.03) @ em((0, -.5, .95), mrot(5, 6, 0))) for p in risco] + mig(3, .75, .04, .06, 3)
    q['cair_2'] = soltar(.48, .74, 34, cacos + resto, .94) + mig(5, .95, .045, .075, 11)
    # monte final: cacos maiores embaixo, placas claras por cima
    g = random.Random(2); monte = []
    lista = sorted(cacos, key=lambda c: -np.ptp(c.v, 0).prod())
    lugar = [(.34, -.12, 0), (-.36, -.10, 0), (0, .30, 0), (.02, -.36, 0), (.40, .26, 0), (-.40, .28, 0), (.0, .0, .20), (.16, .05, .24)]
    for c, l in zip(lista, lugar):
        m = c.v.mean(0); e = c.mover(mtr(*(np.array(l) - m)) @ em(m, mrot(g.uniform(-70, 70), g.uniform(-60, 60), g.uniform(0, 360)), mesc(.80, .80, .66))); monte.append(e.mover(mtr(0, 0, l[2] - e.v[:, 2].min() - .03)))
    topo = [(.12, -.10, .36), (-.18, .04, .33), (.02, .20, .34), (.62, -.20, .0), (-.64, -.16, .0)]
    for c, l in zip([p for p in resto if p.nome == 'placas'], topo):
        m = c.v.mean(0); e = c.mover(mtr(*(np.array(l) - m)) @ em(m, mrot(g.uniform(0, 90), 0, g.uniform(0, 360)), mesc(.95))); monte.append(e.mover(mtr(0, 0, l[2] - e.v[:, 2].min() - .02)))
    q['cair_3'] = monte + mig(7, .82, .05, .09, 21)
    return q


def exportar(nome, poses, limite, alcance, ordem=None):
    def tentar(d):
        Q.dens = d; out = {}
        for k, ps in poses().items():
            out[k] = aparar_chao(cortar_escondidos(ps), -.004)
        return out
    # vivo usa uma densidade so (nao pode mudar de malha entre poses); cada pose da queda usa a maior que couber
    grupo = lambda k: k if k.startswith('cair_') and k != 'cair_0' else 'vivo'; q, falta, dens = {}, None, {}
    for d in (24, 22, 20, 18, 17, 16, 15, 14, 13, 12, 11, 10, 9, 8, 7, 6):
        r = tentar(d); falta = list(dict.fromkeys(map(grupo, r))) if falta is None else falta
        for x in list(falta):
            ks = [k for k in r if grupo(k) == x]
            if max(contar(r[k]) for k in ks) <= limite: q.update({k: r[k] for k in ks}); falta.remove(x); dens[x] = d
        if not falta: q = {k: q[k] for k in r}; break
    else: raise SystemExit('nao coube: %s' % falta)
    print(nome, 'densidade', dens, flush=True)
    g = glb.Glb()
    for k, ps in q.items(): g.no(k, mesh=g.malha(k, fechar(ps, alcance)))
    g.salvar(os.path.join(SAIDA, nome + '.glb')); return {k: contar(p) for k, p in q.items()}


def principal(quais=('farelo', 'torrao')):
    comecar(); Q.minimo = 6
    if 'farelo' in quais: print(exportar('farelo', farelo_poses, 1500, .35))
    if 'torrao' in quais: print(exportar('torrao', torrao_poses, 2500, .7))


if __name__ == '__main__': principal(sys.argv[1:] or ('farelo', 'torrao'))
