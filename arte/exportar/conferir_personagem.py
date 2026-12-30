"""Confere personagem.glb, roupas.glb e roupas.json: nomes, triangulos, amarracao, pele furando, buraco, pe no chao, contato e corpos.

Uso: python conferir_personagem.py [--rapido]      (le os .glb crus; precisa do Blender so pelos raios da mathutils)
"""
import itertools, json, os, struct, sys
import numpy as np
import bpy                       # traz a mathutils
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.normpath(os.path.join(AQUI, '..', '..', 'jogo')); ARTE = os.path.join(RAIZ, 'arte')
RAPIDO = '--rapido' in sys.argv; ERROS = []; LIMITE, POR_ROUPA = 5000, 900
T = json.load(open(os.path.join(RAIZ, 'dados', 'conteudo', 'roupas.json'))); J = json.load(open(os.path.join(ARTE, 'roupas.json'))); FICHA = J['roupas']; PARTE = {r['id']: r for r in T['roupas']}
CORPO = ['Corpo_cabeca', 'Corpo_maos', 'Corpo_bracos', 'Corpo_tronco', 'Corpo_quadril', 'Corpo_pernas', 'Corpo_pes']; FERRAMENTAS = ['Enxada', 'Regador', 'Saquinho', 'Lanterna', 'Martelo', 'Cesta', 'Machado', 'Picareta']
GESTOS = ['parado', 'andar', 'cavar', 'plantar', 'regar', 'colher', 'comemorar', 'acenar', 'conversar', 'presente', 'entregar', 'trabalhar', 'comer', 'dancar', 'sentar', 'assustar', 'carinho', 'consertar', 'lanterna', 'cortar']


def ruim(ok, *a): ok or ERROS.append(' '.join(map(str, a))); return ok


def ler(arq):
    b = open(arq, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; d = json.loads(b[20:20 + n]); bi = b[28 + n:]
    K = {5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; N = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)
    def ac(i):
        a = d['accessors'][i]; v = d['bufferViews'][a['bufferView']]; x = np.frombuffer(bi, K[a['componentType']], a['count'] * N[a['type']], v.get('byteOffset', 0)).reshape(a['count'], -1); return x / np.iinfo(x.dtype).max if a.get('normalized') else x
    return d, ac


D, AC = ler(os.path.join(ARTE, 'personagem.glb')); DR, ACR = ler(os.path.join(ARTE, 'roupas.glb')); PECA = {}
for d, ac in ((D, AC), (DR, ACR)):
    for m in d['meshes']:
        a = m['primitives'][0]['attributes']; PECA[m['name']] = dict(v=ac(a['POSITION']).astype(float), n=ac(a['NORMAL']), t=ac(m['primitives'][0]['indices']).reshape(-1, 3), j=ac(a['JOINTS_0'])[:, 0], cor=ac(a['COLOR_0']), tinge=ac(a['TEXCOORD_1'])[:, 0] if 'TEXCOORD_1' in a else np.zeros(len(ac(a['POSITION']))))
NOS = D['nodes']; PAI = {f: i for i, n in enumerate(NOS) for f in n.get('children', [])}; JUNTAS = D['skins'][0]['joints']; OSSO = {NOS[j]['name']: i for i, j in enumerate(JUNTAS)}
IBM = AC(D['skins'][0]['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1); ANIM = {a['name']: a for a in D['animations']}


def quantas(nome): return len(AC(ANIM[nome]['samplers'][0]['input'])) - 1
def tri(n): return len(PECA[n]['t'])


def ossos(nome, corpo='normal', chapeu=1.):
    """Matriz de cada osso em cada pose, com a escala do tipo de corpo posta por cima, como o Boneco faz."""
    an, esc, out = ANIM[nome], J['corpos'][corpo], []
    for k in range(quantas(nome)):
        X = {j: [np.array(NOS[j].get(c, p), float) for c, p in (('translation', [0, 0, 0]), ('rotation', [0, 0, 0, 1]), ('scale', [1, 1, 1]))] for j in JUNTAS}
        for c in an['channels']: X[c['target']['node']][('translation', 'rotation', 'scale').index(c['target']['path'])] = AC(an['samplers'][c['sampler']]['output'])[k].astype(float)
        def mundo(i):
            if i not in X: return np.eye(4)
            t, (x, y, z, w), e = X[i]; e = e * np.array(esc.get(NOS[i]['name'], (1, 1, 1))) * (chapeu if NOS[i]['name'] == 'chapeu' else 1); M = np.eye(4)
            M[:3, :3] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) * e; M[:3, 3] = t
            return mundo(PAI[i]) @ M if i in PAI else M
        out.append(np.stack([mundo(j) for j in JUNTAS]))
    return out


def vestir(nome, M): p = PECA[nome]; return np.einsum('nij,nj->ni', (M @ IBM)[p['j']], np.c_[p['v'], np.ones(len(p['v']))])[:, :3]


def folgada(nome, k):
    """O extra do tronco mais largo por cima do casaco, como o Boneco faz: cresce para os lados e para a frente no espaco do osso."""
    if k == 1: return nome
    novo = f'{nome}@{k}'
    if novo not in PECA:
        p = PECA[nome]; o = OSSO['tronco']; X = np.linalg.inv(IBM[o]) @ np.diag([k, 1, k, 1]) @ IBM[o]; v = p['v'].copy(); m = p['j'] == o; v[m] = (np.c_[v[m], np.ones(m.sum())] @ X.T)[:, :3]; PECA[novo] = dict(p, v=v)
    return novo


def visivel(veste, cabelo='curto', ferramenta=None, rosto=('Olhos_redondo', 'Boca_sorriso'), gesto='parado'):
    """Os nomes das malhas que o Boneco mostra."""
    veste = [i for i in veste if i]; esconde = {e for i in veste for e in FICHA[i]['esconde']}; cobre = any(PARTE[i].get('cobre_cabelo') for i in veste); sem = any(PARTE[i].get('sem_pernas') for i in veste); veste = [i for i in veste if not (sem and PARTE[i]['parte'] == 'pernas')]
    if sem: esconde = {e for i in veste for e in FICHA[i]['esconde']}
    cinto = any(FICHA[i].get('cintura') for i in veste); k = max([FICHA[i].get('folga', 1) for i in veste if cinto or PARTE[i]['parte'] == 'tronco'] or [1]); nome = lambda i: f'Roupa_{i}_sentada' if J['animacoes'][gesto]['sentada'] and f'Roupa_{i}_sentada' in PECA else 'Roupa_' + i
    larga = any(PARTE[i]['parte'] == 'tronco' and FICHA[i].get('folga', 1) > 1 for i in veste); quanto = lambda i: k if PARTE[i]['parte'] == 'extra' else FICHA[i].get('por_baixo', 1) if larga else 1
    return [c for c in CORPO if c not in esconde] + [folgada(nome(i), quanto(i)) for i in veste] + ['Cabelo_' + cabelo + ('_chapeu' if cobre else '')] + list(rosto) + ([ferramenta] if ferramenta else [])


# ------------------------------------------------------------------ nomes, contas e amarracao
def crus():
    print('== malhas'); quero = CORPO + FERRAMENTAS + ['Olhos_' + o for o in T['olhos']] + ['Olhos_fechados', 'Boca_sorriso', 'Boca_aberta'] + ['Marca_' + m for m in T['marca'] if m != 'nada'] + ['Cabelo_' + c + s for c in T['cabelo'] for s in ('', '_chapeu')] + ['Roupa_' + r for r in PARTE] + [f'Roupa_{i}_sentada' for i in ('saia', 'vestido', 'saia_petala', 'avental', 'vestido_leiteria')]
    ruim(set(quero) == {n for n in PECA if '@' not in n}, 'nomes: faltam', set(quero) - set(PECA), 'sobram', set(PECA) - set(quero)); ruim(set(FICHA) == set(PARTE) and all(FICHA[i]['parte'] == PARTE[i]['parte'] for i in FICHA), 'roupas.json nao bate com a tabela'); ruim(set(J['corpos']) == set(T['corpo']), 'corpos'); ruim(set(J['chapeu_no_cabelo']) == set(T['cabelo']), 'chapeu_no_cabelo')
    for n in quero:
        p = PECA[n]; t = tri(n); tg = sorted({round(float(x), 2) for x in p['tinge']}); print(f'  {n:26s} {t:5d} tri {len(p["v"]):5d} vert  cor trocavel {(p["tinge"] > .4).mean():4.0%}'); ruim(t <= (POR_ROUPA if n.startswith('Roupa_') else 1050), n, t, 'triangulos')
        ruim(abs(np.linalg.norm(p['n'], axis=1) - 1).max() < .01, n, 'normal torta')
        if n.startswith(('Roupa_', 'Cabelo_')) or n in ('Corpo_cabeca', 'Corpo_maos', 'Corpo_bracos', 'Corpo_pernas', 'Corpo_pes'): ruim(p['tinge'].max() == 1, n, 'sem cor trocavel')
    sk = DR['skins'][0]; ruim([DR['nodes'][j]['name'] for j in sk['joints']] == list(OSSO), 'ossos em ordem diferente nos dois arquivos'); ruim(abs(ACR(sk['inverseBindMatrices']) - AC(D['skins'][0]['inverseBindMatrices'])).max() < 1e-6, 'amarracao diferente nos dois arquivos')
    ruim(all(s['interpolation'] == 'STEP' for a in D['animations'] for s in a['samplers']), 'animacao sem degrau'); ruim(list(ANIM) == GESTOS, 'gestos', list(ANIM))
    por = {p: [i for i in PARTE if PARTE[i]['parte'] == p] for p in T['parte']}; pior = (0,)
    base = max(tri('Olhos_' + o) for o in T['olhos']) + max(tri(b) for b in ('Boca_sorriso', 'Boca_aberta')) + max(tri('Marca_' + m) for m in T['marca'] if m != 'nada') + max(map(tri, FERRAMENTAS)); extra = {g: max(por['extra'], key=lambda i: tri(visivel([i], gesto=g)[len(CORPO)])) for g in ('parado', 'sentar')}
    for ca, tr, pe, ps, cab in itertools.product(por['cabeca'] + [''], por['tronco'] + [''], por['pernas'] + [''], por['pes'] + [''], T['cabelo']):
        for g in ('parado', 'sentar'): n = sum(tri(x) for x in visivel([ca, tr, pe, ps, extra[g]], cab, rosto=(), gesto=g)) + base; pior = max(pior, (n, ca, tr, pe, ps, extra[g], cab, g))
    ini = sum(tri(x) for x in visivel(['chapeu_palha', 'camiseta', 'jardineira', 'botina'], 'curto', 'Enxada')) + tri('Marca_bochecha'); print(f'  vestido mais pesado de todos: {pior} de {LIMITE}; conjunto do comeco com a enxada: {ini}'); ruim(pior[0] <= LIMITE, 'vestido pesado', pior)


# ------------------------------------------------------------------ pele atravessando a roupa e buraco
def direcoes(n):
    i = np.arange(n) + .5; z = 1 - 2 * i / n * .55; a = np.pi * (1 + 5 ** .5) * i; r = np.sqrt(1 - z * z); return np.stack([r * np.cos(a), z, r * np.sin(a)], 1)      # de cima ate um tico abaixo da horizontal: camera nenhuma olha do chao para cima


def malha(nomes, M):
    v, t, n = [], [], 0
    for x in nomes: p = vestir(x, M); v.append(p); t.append(PECA[x]['t'] + n); n += len(p)
    return np.concatenate(v), np.concatenate(t)




LADOS = [('braco_E', 'antebraco_E'), ('braco_D', 'antebraco_D')]


def repartir(p, vezes=2):
    """A mesma peca com cada triangulo em quatro: a perna tem poucos e compridos, e a barra corta no meio deles."""
    v, j, t = p['v'], p['j'], p['t']
    for _ in range(vezes):
        m = [(v[t[:, a]] + v[t[:, b]]) / 2 for a, b in ((0, 1), (1, 2), (2, 0))]; n = len(t); k = len(v); i = np.arange(n); x, y, z = k + i, k + n + i, k + 2 * n + i
        v = np.concatenate([v] + m); j = np.concatenate([j] + [j[t[:, 0]]] * 3); t = np.concatenate([np.stack(q, 1) for q in ((t[:, 0], x, z), (x, t[:, 1], y), (z, y, t[:, 2]), (x, y, z))])
    return dict(p, v=v, j=j, t=t)


def furos(veste, cabelo='curto', corpo='normal', gestos=GESTOS):
    guarda = PECA['Corpo_pernas']; PECA['Corpo_pernas'] = repartir(guarda)
    try: return _furos(veste, cabelo, corpo, gestos)
    finally: PECA['Corpo_pernas'] = guarda


def _furos(veste, cabelo, corpo, gestos):
    """A pele que fica por baixo do pano (braco na manga, perna na saia ou na calca) e, em alguma pose, passa para o lado de fora dele:
    da para ver a face, o pano que a tapava nao esta mais por cima e aparece logo embaixo. Devolve {parte: (cm2, gesto, pose)} do pior caso.
    Braco encostado na barriga, queixo na gola e bota erguida encostando na calca ou na saia nao contam: e massa encostando em massa.
    Canela abaixo da barra tambem nao: por baixo da saia ou da bermuda ela aparece mesmo."""
    Dv = [V(d) for d in direcoes(40)]; pior = {}; nome_osso = [n for n, _ in sorted(OSSO.items(), key=lambda x: x[1])]; M0 = ossos('parado', corpo)[0]; prontos = {}
    def so(x, quero): return np.array([quero(nome_osso[j]) for j in PECA[x]['j'][PECA[x]['t'][:, 0]]])
    def da(x, *partes): i = x[6:].split('@')[0].replace('_sentada', ''); return x.startswith('Roupa_') and PARTE[i]['parte'] in partes
    def faces(x, m, M): a = vestir(x, M)[PECA[x]['t'][m]]; fn = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]); area = np.linalg.norm(fn, axis=1) / 2; return a.mean(1), fn / np.maximum(area * 2, 1e-9)[:, None], area
    def arvore(ns, M):
        v, t, n = [], [], 0
        for x, m in ns: p = vestir(x, M); v.append(p); t.append(PECA[x]['t'][m] + n); n += len(p)
        t = np.concatenate(t) if t else []; return BVHTree.FromPolygons(np.concatenate(v).tolist(), t.tolist()) if len(t) else None
    def preparar(nomes):
        grupos = []; roupa = [x for x in nomes if da(x, 'tronco', 'pernas')]; out = []
        for l in 'ED':
            grupos.append(([(x, so(x, lambda o: o[-2:] == '_' + l)) for x in nomes if x == 'Corpo_pernas'], [(x, so(x, lambda o: o in ('tronco', 'corpo', 'perna_' + l))) for x in roupa], .26))
            grupos.append(([(x, so(x, lambda o: o in ('braco_' + l, 'antebraco_' + l))) for x in nomes if x in ('Corpo_bracos', 'Corpo_maos')], [(x, so(x, lambda o: o in ('braco_' + l, 'antebraco_' + l))) for x in roupa], .12))
        for dentro, pano, longe in grupos:
            P = arvore(pano, M0)
            if P is None: continue
            barra = min([vestir(r, M0)[np.unique(PECA[r]['t'][m & so(r, lambda o: o.startswith('perna'))]), 1].min() for r, m in pano if (m & so(r, lambda o: o.startswith('perna'))).any()] or [0]) if dentro and dentro[0][0] == 'Corpo_pernas' else -9
            for x, m in dentro: c, fn, _ = faces(x, m, M0); out.append((x, m, [i for i in range(len(c)) if c[i][1] > barra + .015 and (lambda h: h[0] is not None and h[1].dot(V(fn[i])) > 0)(P.ray_cast(V(c[i] + fn[i] * 1e-3), V(fn[i]), longe))], pano, longe))
        return out
    for g in gestos:
        nomes = visivel(veste, cabelo, gesto=g); lista = prontos.setdefault(tuple(nomes), None) or preparar(nomes); prontos[tuple(nomes)] = lista
        for k, M in enumerate(ossos(g, corpo)):
            tudo = arvore([(x, so(x, lambda o: True)) for x in nomes], M); panos = {}; conta = {}
            for x, m, quais, pano, longe in lista:
                P = panos.get(id(pano)) or arvore(pano, M); panos[id(pano)] = P; c, fn, area = faces(x, m, M)
                for i in quais:
                    n = V(fn[i]); o = V(c[i]) + n * 1e-3
                    if P.ray_cast(o, n, longe)[0] is not None: continue
                    h = P.ray_cast(o, -n, longe)
                    if h[0] is None or h[1].dot(n) < .2: continue
                    if sum(d.dot(n) > .05 and tudo.ray_cast(o, d)[0] is None for d in Dv) >= 3: conta[x] = conta.get(x, 0) + float(area[i]) * 1e4
            for x, soma in conta.items():
                if soma > pior.get(x, (0,))[0]: pior[x] = (round(soma, 1), g, k)
    return pior


def fio_no_chapeu():
    """Cabelo `_chapeu` nunca passa da copa: nenhum canto dele, dentro do chapeu, fica do lado de fora."""
    M = ossos('parado')[0]; H = M[OSSO['chapeu']]; inv = np.linalg.inv(H); out = {}
    for ch in [i for i in PARTE if PARTE[i].get('cobre_cabelo')]:
        v = (np.c_[vestir('Roupa_' + ch, M), np.ones(len(PECA['Roupa_' + ch]['v']))] @ inv.T)[:, :3]; bvh = BVHTree.FromPolygons(v.tolist(), PECA['Roupa_' + ch]['t'].tolist()); c, s = np.cos(np.radians(20)), np.sin(np.radians(20))
        for cab in T['cabelo']:
            p = (np.c_[vestir(f'Cabelo_{cab}_chapeu', M), np.ones(len(PECA[f'Cabelo_{cab}_chapeu']['v']))] @ inv.T)[:, :3]; q = p - [0, .42 * .86 + .42 * .52, -.42 * .16]; alt = q[:, 1] * c + q[:, 2] * -s * -1 * 0 + q[:, 2] * -s; eixo = V((0, c, -s)); n = 0      # eixo da copa no espaco da Godot (y para cima, z para a frente)
            alt = q @ np.array([0, c, -s]); fora = 0
            for x, h in zip(q, alt):
                if h < .05: continue
                r = V(x - h * np.array([0, c, -s])); fora += r.length > 1e-3 and bvh.ray_cast(V(x + [0, .42 * .86 + .42 * .52, -.42 * .16]), r.normalized(), 1.)[0] is None
            if fora: out[ch, cab] = int(fora)
    return out


def buracos(veste, cabelo, gestos, corpo='normal'):
    """De fora, olhando de cima e de lado: raio que entra pelas costas de um triangulo (que o jogo nao desenha) e so acha outra coisa bem atras."""
    nomes = visivel(veste, cabelo); pior = (0., '', 0)
    dirs = [(np.sin(np.radians(a)) * np.cos(np.radians(e)), np.sin(np.radians(e)), np.cos(np.radians(a)) * np.cos(np.radians(e))) for a, e in ((0, 12), (60, 30), (120, 43), (180, 20), (240, 43), (300, 12), (20, 60), (200, 60))]
    for g in gestos:
        for k, M in enumerate(ossos(g, corpo)):
            v, t = malha(nomes, M); bvh = BVHTree.FromPolygons(v.tolist(), t.tolist()); mau = tot = 0; lo, hi = v.min(0), v.max(0); c0 = (lo + hi) / 2; raio = np.linalg.norm(hi - lo) / 2
            for d in dirs[k % 2::2]:
                d = np.array(d); x = np.cross([0, 1, 0], d); x /= np.linalg.norm(x); y = np.cross(d, x)
                for a in np.arange(-raio, raio, .035):
                    for b in np.arange(-raio, raio, .035):
                        o = V(c0 + x * a + y * b + d * 4); D_ = V(-d); h = bvh.ray_cast(o, D_)
                        if h[0] is None: continue
                        tot += 1; p0 = h[0]
                        if h[1].dot(D_) < 0: continue
                        for _ in range(12):
                            h = bvh.ray_cast(h[0] + D_ * 1e-4, D_)
                            if h[0] is None or h[1].dot(D_) < 0: break
                        if p0.y > .02 and (h[0] is None or (h[0] - p0).length > .09): mau += 1
            if tot and mau / tot > pior[0]: pior = (round(mau / tot, 4), g, k)
    return pior


# ------------------------------------------------------------------ chao, contato e corpos
def chao():
    print('== pe no chao'); 
    for n in ['Corpo_pes'] + ['Roupa_' + i for i in PARTE if PARTE[i]['parte'] == 'pes']:
        baixo, alto = (9, ''), (-9, '')
        for g in GESTOS:
            for k, M in enumerate(ossos(g)):
                z = vestir(n, M)[:, 1].min(); baixo = min(baixo, (round(float(z), 3), f'{g} {k}'))
                if M[OSSO['corpo']][1, 3] < .005: alto = max(alto, (round(float(z), 3), f'{g} {k}'))
        print(f'  {n:20s} mais fundo {baixo}, pe mais longe do chao fora de pulo {alto}'); ruim(baixo[0] > -.012, n, 'enterrado', baixo); ruim(alto[0] < .03, n, 'flutua', alto)


def contato():
    print('== contato, na pose 2'); f = lambda p: '(lado %+.2f, frente %.2f, altura %.2f)' % (p[0], p[2], p[1]); mao = lambda M, l: (M[OSSO['antebraco_' + l]] @ [0, .27, 0, 1])[:3]
    def ponta(nome, M, corpo='normal'):
        v = vestir(nome, M); return v[v[:, 1] < v[:, 1].min() + .05].mean(0)
    for c in T['corpo']:
        O = {g: ossos(g, c) for g in ('cavar', 'plantar', 'regar', 'colher', 'trabalhar', 'consertar', 'carinho', 'entregar', 'comer', 'lanterna', 'acenar', 'cortar')}; k = J['corpos'][c].get('corpo', (1, 1, 1))[2]
        b = ponta('Enxada', O['cavar'][2]); ruim(abs(b[2] - .7 * k) < .1 and abs(b[0]) < .1 and -.08 < b[1] < .06, c, 'cavar: a enxada nao bate no alvo', f(b)); alt = [float(vestir('Enxada', M)[:, 1].min()) for M in O['cavar']]; ruim(min(a for i, a in enumerate(alt) if i not in (2, 3)) > .1, c, 'cavar: enxada encosta fora da hora', alt)
        p = O['plantar'][2]; v = PECA['Corpo_maos']; w = vestir('Corpo_maos', p)[v['j'] == OSSO['antebraco_D']]; m = w[w[:, 1] < w[:, 1].min() + .04].mean(0); ruim(abs(m[2] - .7 * k) < .12 and abs(m[0]) < .12 and -.05 < m[1] < .12, c, 'plantar: a mao nao chega no chao', f(m))
        crivo = PECA['Regador']['cor'][:, 3] < .75; r = [vestir('Regador', M)[crivo].mean(0) for M in O['regar']]; ruim(all(abs(x[2] - .55) < .17 and .72 < x[1] < 1.16 and abs(x[0]) < .22 for x in r[2:5]), c, 'regar: bico fora do lugar', *map(f, r[2:5]))
        h = [min(mao(M, 'E')[1], mao(M, 'D')[1]) for M in O['colher']]; ruim(h[2] > h[1] + .25 and min(h[4:]) > 1.25, c, 'colher', h)
        t = [ponta('Martelo', M) for M in O['trabalhar']]; ruim(t[2][1] < t[1][1] - .45 and t[6][1] < t[5][1] - .35, c, 'trabalhar: martelo nao bate', *map(f, t)); s = [ponta('Martelo', M) for M in O['consertar']]; ruim(s[2][1] < s[1][1] - .45 and s[5][1] < s[4][1] - .25, c, 'consertar: martelo nao bate', *map(f, s))
        a = mao(O['carinho'][2], 'D'); ruim(.5 < a[2] < .8 and abs(a[0]) < .15 and .35 < a[1] < .6, c, 'carinho: mao longe do bicho', f(a)); e = vestir('Cesta', O['entregar'][2]).mean(0); ruim(e[2] > .55, c, 'entregar: nao estica', f(e))
        q = O['comer'][2]; boca = (q[OSSO['cabeca']] @ [0, .42 * .86 - .42 * .4, .42 * .88, 1])[:3]; dist = np.linalg.norm(mao(q, 'E') - boca); ruim(dist < .21, c, 'comer: a mao nao chega na boca', round(float(dist), 2)); l = O['lanterna'][2]; ruim(l[OSSO['mao_E']][1, 3] > 1.15, c, 'lanterna baixa')
        # cortar: para armado la em cima (0 e 1), bate na 2, a lamina fica presa na 3 e na 4, e a mao D esta no cabo
        for nome in ('Machado', 'Picareta'):
            x = [ponta(nome, M) for M in O['cortar']]; z = x[2]; ruim(abs(z[2] - .7 * k) < .1 and abs(z[0]) < .12 and .24 < z[1] < .48, c, 'cortar: a lamina do', nome, 'nao bate no alvo', f(z)); ruim(max(np.linalg.norm(x[i] - z) for i in (3, 4)) < .06, c, 'cortar: a lamina do', nome, 'nao fica presa', *map(f, x[2:5]))
            topo = [float(vestir(nome, M)[:, 1].max()) for M in O['cortar']]; ruim(min(topo[:2]) > 1.35 * k and topo[1] > topo[0] and topo[1] - topo[0] < .25, c, 'cortar:', nome, 'nao para no alto', topo)
        longe = lambda M: (lambda d: float(np.linalg.norm(d[[0, 2]])))(np.linalg.inv(M[OSSO['mao_E']] ) @ np.r_[mao(M, 'D'), 1]); g2 = max(longe(M) for M in O['cortar'][2:5]); ruim(g2 < .10, c, 'cortar: a outra mao solta do cabo', g2)
        solta = max(float(np.linalg.norm(M[OSSO['mao_E']][:3, 3] - mao(M, 'E'))) for g in GESTOS for M in ossos(g, c)); ruim(solta < .03, c, 'ferramenta sai da mao', solta)
        alt = max(float(vestir('Corpo_cabeca', ossos('parado', c)[0])[:, 1].max()), 0); print(f'  {c:9s} altura da cabeca {alt:.2f} m | enxada {f(b)} | mao que planta {f(m)} | bico {f(r[2])} | martelo {f(t[2])} | lamina {f(z)}, mao no cabo {g2:.2f} | carinho {f(a)} | cesta {f(e)} | mao ate a boca {dist:.2f} | ferramenta ate a mao {solta:.3f} m')


def principal():
    crus(); chao(); contato(); fora = fio_no_chapeu(); print('== cabelo por fora da copa (cantos)', fora or 'nenhum'); ruim(not fora, 'cabelo fura o chapeu', fora)
    tr = [i for i in PARTE if PARTE[i]['parte'] == 'tronco']; pe = [i for i in PARTE if PARTE[i]['parte'] == 'pernas']; g = GESTOS if not RAPIDO else ['parado', 'andar', 'cavar', 'sentar']
    print('== pele que atravessa o pano, pior pose (cm2)')
    for v in [('', t, 'jardineira', 'botina', '') for t in tr] + [('', 'camiseta', p, 'botina', '') for p in pe] + [('', '', p, 'galocha', '') for p in pe] + [('', '', 'bermuda', p, '') for p in ('bota_biqueira', 'chinelo', 'tenis_asinha', 'pantufa')]:
        for c in (['normal'] if RAPIDO else T['corpo']): f = furos(v, corpo=c, gestos=g); print(f'  {c:9s} {" + ".join(x for x in v if x):40s} {f or 'nada'}'); [ruim(q[0] <= 8, 'fura o pano', c, v, x, q) for x, q in f.items()]
    print('== buraco: parte da silhueta que deixa ver atraves, pior pose')
    for v, cab in ((('chapeu_palha', 'camiseta', 'jardineira', 'botina', ''), 'curto'), (('bone', 'capa_chuva', 'bermuda', 'galocha', 'cachecol'), 'raspado'), (('chapeu_cangaceiro', 'camisa_xadrez', 'saia', 'botina', ''), 'trancas'), (('gorro', 'sueter', 'jardineira', 'galocha', ''), 'comprido'), (('', 'vestido', '', 'botina', ''), 'cacheado'), (('', 'camiseta_listrada', 'saia', 'botina', 'oculos'), 'black'), (('', '', '', '', ''), 'coque'), (('', 'camiseta', 'bermuda', '', ''), 'rabo'),
                   (('chapeu_feira', 'camisa_florida', 'saia_petala', 'chinelo', 'colar_semente'), 'curto'), (('capacete_tatu', 'colete_croche', 'calca_oficina', 'bota_biqueira', 'casco_jabuti'), 'trancas'), (('boina', 'casaco_bolsos', 'calca_sino', 'botina', 'capa_guara'), 'comprido'), (('', 'fantasia_onca', '', 'pantufa', 'avental'), 'black'), (('', 'sueter', 'calca_brejo', 'tenis_asinha', 'asas_arara'), 'cacheado'), (('bone', 'capa_chuva', 'saia_petala', 'galocha', 'avental'), 'coque'),
                   (('capacete_forno', 'vestido_leiteria', '', 'botina', 'cesta_ovos'), 'cacheado'), (('gorro_novelo', 'camiseta', 'jardineira', 'botina', 'cesta_ovos'), 'rabo'), (('gorro_novelo', 'vestido_leiteria', '', 'galocha', ''), 'raspado')):
        b = buracos(v, cab, ['parado', 'andar', 'cavar', 'comemorar', 'sentar'] if not RAPIDO else ['parado']); print(f'  {" + ".join(x for x in v if x) or "nada":52s} {cab:9s} {b}'); ruim(b[0] <= .006, 'buraco', v, cab, b)
    print('\nRESULTADO:', 'tudo certo' if not ERROS else f'{len(ERROS)} problema(s)'); [print('  -', e) for e in ERROS]; return len(ERROS)


if __name__ == '__main__': sys.exit(bool(principal()))
