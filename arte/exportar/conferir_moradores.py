"""Confere os moradores contra o contrato, direto do .glb: nomes, triangulos, osso, chave em degrau, sola no chao, pe que nao escorrega, junta que nao abre, roupa que troca de cor.

Uso: python conferir_moradores.py [ids] [--buracos GODOT]
     --buracos: abre a folha de poses com o avesso da massa em rosa (todas as animacoes, de frente e de costas, no tamanho do jogo) e procura mancha rosa. Precisa de tela (xvfb-run).
"""
import json, os, struct, subprocess, sys, tempfile
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); JOGO = os.path.normpath(os.path.join(AQUI, '..', '..', 'jogo')); ARTE = os.path.join(JOGO, 'arte'); PASTA = os.path.join(ARTE, 'moradores')
MALHAS = ['Corpo', 'Olhos_abertos', 'Olhos_fechados', 'Boca_sorriso', 'Boca_aberta', 'Oficio']
ANIMS = ['parado', 'andar', 'acenar', 'conversar', 'presente', 'trabalhar', 'comer', 'dancar', 'sentar', 'assustar', 'comemorar']; LACOS = {'parado', 'andar', 'conversar', 'trabalhar', 'comer', 'dancar', 'sentar'}
EXTRAS = {'mao_D', 'rabo', 'rabo2', 'orelha_E', 'orelha_D', 'bancada', 'obra'}
TRIANGULOS, KB, FPS = 4000, 800, 12
JUNTAS = [('antebraco_E', 'braco_E'), ('antebraco_D', 'braco_D'), ('braco_E', 'tronco'), ('braco_D', 'tronco'), ('perna_E', 'pe_E'), ('perna_D', 'pe_D'), ('perna_E', 'tronco'), ('perna_D', 'tronco'), ('cabeca', 'tronco'), ('rabo', 'tronco'), ('rabo2', 'rabo'), ('orelha_E', 'cabeca'), ('orelha_D', 'cabeca')]
ALTURAS = dict(joao=1.05, galinha=1.10, vaca=1.45, ovelha=1.20)       # do combinado, para quem a tabela do jogo ainda nao tem
FAMILIAS = ('galinha', 'vaca', 'ovelha')                                 # os parentes sao o mesmo modelo com outra cor de roupa
ERROS = []


def erro(*a): ERROS.append(' '.join(map(str, a))); print('   ERRO', *a)


def ler(arq):
    b = open(arq, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; d = json.loads(b[20:20 + n]); bi = b[28 + n:]
    T = {5120: 'i1', 5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; K = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)
    def ac(i):
        a = d['accessors'][i]; v = d['bufferViews'][a['bufferView']]; x = np.frombuffer(bi, T[a['componentType']], a['count'] * K[a['type']], v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(a['count'], -1)
        return x / np.iinfo(x.dtype).max if a.get('normalized') else x
    return d, ac


def esqueleto(d, ac, an):
    """[poses][ossos] matrizes prontas (mundo x inversa do repouso)."""
    nos = d['nodes']; pai = {f: i for i, n in enumerate(nos) for f in n.get('children', [])}; sk = d['skins'][0]; ibm = ac(sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)
    faixa = [(c['target']['node'], ('translation', 'rotation', 'scale').index(c['target']['path']), ac(an['samplers'][c['sampler']]['output'])) for c in an['channels']]; n = max(len(f[2]) for f in faixa); out = []
    for k in range(n):
        T = {i: [np.array(x.get(c, p), float) for c, p in (('translation', [0, 0, 0]), ('rotation', [0, 0, 0, 1]), ('scale', [1, 1, 1]))] for i, x in enumerate(nos)}; W = {}
        for no, q, x in faixa: T[no][q] = x[min(k, len(x) - 1)].astype(float)
        def mundo(i):
            if i in W: return W[i]
            t, (x, y, z, w), e = T[i]; M = np.eye(4); M[:3, :3] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) * e; M[:3, 3] = t
            W[i] = mundo(pai[i]) @ M if i in pai else M; return W[i]
        out.append(np.stack([mundo(j) for j in sk['joints']]) @ ibm)
    return out


def longe(v, f, g):
    """Vao entre dois pedacos da mesma malha: zero se a pele de um cruza a do outro. Pela arvore de busca do Blender."""
    import bpy                                     # sem ele o mathutils nao abre
    from mathutils.bvhtree import BVHTree
    a, b = (BVHTree.FromPolygons(v.tolist(), x.tolist()) for x in (f, g)); return 0. if a.overlap(b) else min(b.find_nearest(x)[3] for x in v[np.unique(f)].tolist())


def conferir_roupa(i, ficha, uv2, cor, osso, area):
    """So a roupa das tres familias tem UV2.x = 1: rosto, mao e pe nunca mudam de cor. uv2, cor e osso por vertice do Corpo; area por vertice."""
    import re
    if i not in FAMILIAS:
        if uv2 is not None and uv2.any(): erro(i, 'troca de cor sem ser de familia')
        if 'roupa' in ficha: erro(i, 'cor de roupa na ficha sem ser de familia')
        return
    if not re.fullmatch('#[0-9A-Fa-f]{6}', ficha.get('roupa', '')): erro(i, 'falta a cor de fabrica da roupa na ficha')
    if uv2 is None: return erro(i, 'a roupa nao troca de cor')
    if not np.isin(uv2, (0, 1)).all(): erro(i, 'marca de troca pela metade')
    m = uv2 > .5; parte = area[m].sum() / area.sum(); tronco = osso == 'tronco'; no_tronco = area[m & tronco].sum() / area[tronco].sum()
    if not .15 < parte < .60: erro(i, 'a roupa e %.0f%% do corpo' % (parte * 100))
    if no_tronco < .45: erro(i, 'so %.0f%% do tronco troca de cor' % (no_tronco * 100))
    if (m & np.isin(osso, ('mao_E', 'mao_D', 'pe_E', 'pe_D', 'perna_E', 'perna_D', 'orelha_E', 'orelha_D', 'rabo', 'rabo2', 'chapeu'))).any(): erro(i, 'pele trocando de cor')
    x = cor[m, :3]
    if len(x) and ((x.max(1) - x.min(1)).max() > .10 or np.percentile(x.max(1), 90) < .55): erro(i, 'a roupa tem que sair clara e sem cor: o jogo multiplica')      # senao a cor escolhida sai suja
    print('%-10s roupa: %.0f%% do corpo, %.0f%% do tronco, de fabrica %s' % (i, parte * 100, no_tronco * 100, ficha.get('roupa', 'nenhuma')))


def conferir(i, ficha, tabela, ossos_do_personagem):
    arq = os.path.join(PASTA, i + '.glb'); kb = os.path.getsize(arq) / 1024; d, ac = ler(arq); nos = d['nodes']; malha = {x['name']: d['meshes'][x['mesh']]['primitives'] for x in nos if 'mesh' in x}
    if sorted(malha) != sorted(MALHAS): erro(i, 'malhas', sorted(malha))
    tri = {n: sum(d['accessors'][p['indices']]['count'] // 3 for p in q) for n, q in malha.items()}; total = sum(tri.values())
    if total > TRIANGULOS: erro(i, total, 'triangulos')
    if kb > KB: erro(i, round(kb), 'KB')
    ossos = [nos[j]['name'] for j in d['skins'][0]['joints']]; falta = set(ossos_do_personagem) - set(ossos); sobra = set(ossos) - set(ossos_do_personagem) - EXTRAS
    if falta or sobra: erro(i, 'ossos: falta', falta, 'sobra', sobra)
    V, J, F = {}, {}, {}
    for n, (p, *resto) in malha.items():
        a = p['attributes']; quer = {'POSITION', 'NORMAL', 'TANGENT', 'TEXCOORD_0', 'COLOR_0', 'JOINTS_0', 'WEIGHTS_0'}
        if resto or quer - set(a): erro(i, n, 'superficies demais ou falta', quer - set(a)); continue
        V[n], F[n] = ac(a['POSITION']).astype(float), ac(p['indices']).reshape(-1, 3).astype(int); w, j = ac(a['WEIGHTS_0']), ac(a['JOINTS_0']); J[n] = j[np.arange(len(j)), w.argmax(1)].astype(int)
        if not np.allclose(np.sort(w, 1), [0, 0, 0, 1], atol=1e-3): erro(i, n, 'vertice preso em mais de um osso')
        if np.abs(np.linalg.norm(ac(a['NORMAL']).astype(float), axis=1) - 1).max() > .03: erro(i, n, 'normal torta')
        c = ac(a['COLOR_0'])
        if not (0 <= c.min() and c.max() <= 1.001 and (n != 'Corpo' or (c.max(0) - c.min(0)).max() > .02)): erro(i, n, 'cor')
        if n == 'Corpo':
            f_ = F[n]; ar = np.linalg.norm(np.cross(V[n][f_[:, 1]] - V[n][f_[:, 0]], V[n][f_[:, 2]] - V[n][f_[:, 0]]), axis=1) / 6; area = np.bincount(f_.ravel(), np.repeat(ar, 3), len(V[n]))
            conferir_roupa(i, ficha, ac(a['TEXCOORD_1'])[:, 0] if 'TEXCOORD_1' in a else None, c, np.array(ossos)[J[n]], area)
    nomes = [a['name'] for a in d['animations']]
    if sorted(nomes) != sorted(ANIMS): erro(i, 'animacoes', nomes)
    solta = lambda n: V[n]; onde = ''; pior_sola, pior_junta, desliza = 0., (0., ''), []; por_osso = {o: np.flatnonzero(J['Corpo'] == k) for k, o in enumerate(ossos)}; tri_osso = {o: F['Corpo'][J['Corpo'][F['Corpo'][:, 0]] == k] for k, o in enumerate(ossos)}; H = np.c_[V['Corpo'], np.ones(len(V['Corpo']))]; alto = 0.
    for an in d['animations']:
        n = an['name']
        for s in an['samplers']:
            t = ac(s['input']).ravel()
            if s.get('interpolation') != 'STEP': erro(i, n, 'chave que nao e degrau')
            if np.abs(t * FPS - np.arange(len(t))).max() > .02: erro(i, n, 'chave fora do compasso de 12')
        M = esqueleto(d, ac, an); q = len(M) - 1; P = [np.einsum('nij,nj->ni', m[J['Corpo']], H)[:, :3] for m in M]
        if q != ficha['poses'][n]: erro(i, n, q, 'poses no arquivo e', ficha['poses'][n], 'na ficha')
        for x in ficha['rosto'].get(n, {}).values():
            if len(x) != q: erro(i, n, 'rosto com', len(x), 'poses')
        if len({np.round(p, 4).tobytes() for p in P[:q]}) < (q * .6 if n != 'parado' else 4): erro(i, n, 'quase nao muda de pose')
        if n in LACOS and np.abs(P[0] - P[-1]).max() > 1e-3: erro(i, n, 'laco nao fecha')
        chao = min((min((p[v, 1].min(), o) for o, v in por_osso.items() if len(v))) for p in P); pior_sola, onde = min((pior_sola, onde), (chao[0], f'{chao[1]} em {n}'))
        if n == 'parado': alto = max(P[0][np.concatenate([por_osso[o] for o in ossos if not o.startswith('rabo')])][:, 1])
        if n == 'andar':
            v = ficha['passada'] / FPS
            for pe in ('pe_E', 'pe_D'):
                for a, b in zip(P, P[1:]):
                    a, b = a[por_osso[pe]], b[por_osso[pe]]; pisa = (a[:, 1] < .012) & (b[:, 1] < .012)
                    if pisa.any(): desliza.append(abs((b - a)[pisa][:, 2].mean() + v))
        for a, b in JUNTAS:
            if not len(por_osso.get(a, ())) or not len(tri_osso.get(b, ())): continue
            for p in P[:q:4]:
                perto = longe(p, tri_osso[a], tri_osso[b])      # a pele de um tem que cruzar a do outro
                if perto > pior_junta[0]: pior_junta = (perto, f'{a}/{b} em {n}')
    if pior_sola < -.012: erro(i, 'corpo %.3f m abaixo do chao' % pior_sola, onde)
    if pior_junta[0] > .04:      # canela fina entra por baixo da barriga, onde o fundo escondido foi cortado: ate 4 cm nao se ve nem de camera rente ao chao
        erro(i, 'junta aberta: %.3f m' % pior_junta[0], pior_junta[1])
    if not desliza or max(desliza) > .008: erro(i, 'pe escorrega', desliza and max(desliza))
    if abs(alto - tabela['altura']) > .08 * tabela['altura']: erro(i, 'altura', alto, 'e a tabela pede', tabela['altura'])
    print('%-10s %4d triangulos  %3d KB  altura %.2f  anda a %.2f m/s (escorrega %.1f mm)  chao %+.1f mm  junta %.1f mm (%s)' % (i, total, kb, alto, ficha['passada'], max(desliza, default=0) * 1000, pior_sola * 1000, pior_junta[0] * 1000, pior_junta[1])); return total, kb


def manchas(arq):
    """(pontos rosa, miolos): miolo e ponto com os oito vizinhos rosa tambem. Ponto solto na emenda de duas pecas nao e buraco."""
    from PIL import Image
    x = np.asarray(Image.open(arq).convert('RGB')).astype(int); r = (x[..., 0] - x[..., 1] > 40) & (x[..., 2] - x[..., 1] > 40); m = r[1:-1, 1:-1].copy()
    for a in (0, 1, 2):
        for b in (0, 1, 2): m &= r[a:r.shape[0] - 2 + a, b:r.shape[1] - 2 + b]
    return r.sum(), m.sum()


def buracos(ids, godot):
    for i in ids:
        soma, miolo = 0, 0
        for giro in (-35, 150):
            for anims in (ANIMS[:4], ANIMS[4:8], ANIMS[8:]):
                f = tempfile.mktemp('.png'); subprocess.run(['xvfb-run', '-a', '-s', '-screen 0 1600x1600x24', godot, '--path', JOGO, '--rendering-method', 'mobile', '--resolution', '1400x1400', '--audio-driver', 'Dummy', '-s', os.path.join(AQUI, 'folha_moradores.gd'), '--', 'saida=' + f, 'bicho=' + i, 'anim=' + ','.join(anims), 'quantas=6', 'colunas=6', 'celula=1.75', 'largura=10.8', f'giro={giro}', 'avesso=1'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=200)
                a, m = manchas(f); soma += a; miolo += m
                if m: os.replace(f, os.path.join(tempfile.gettempdir(), f'buraco_{i}_{giro}_{anims[0]}.png'))
                else: os.remove(f)
        print('%-10s %5d pontos soltos, %4d em mancha' % (i, soma, miolo))
        if miolo: erro(i, 'buraco a vista: folha guardada em', tempfile.gettempdir())


if __name__ == '__main__':
    ar = sys.argv[1:]; godot = ar[ar.index('--buracos') + 1] if '--buracos' in ar else None; fichas = json.load(open(os.path.join(PASTA, 'moradores.json'))); tabela = {m['id']: m for m in json.load(open(os.path.join(JOGO, 'dados', 'conteudo', 'moradores.json')))}
    for i, a in ALTURAS.items(): tabela.setdefault(i, dict(id=i, altura=a))
    ids = [a for a in ar if a in tabela] or list(tabela); d, _ = ler(os.path.join(ARTE, 'personagem.glb')); base = [d['nodes'][j]['name'] for j in d['skins'][0]['joints']]
    for i in tabela:
        if i not in fichas or not os.path.exists(os.path.join(PASTA, i + '.glb')): erro(i, 'nao existe')
    if godot: buracos(ids, godot)
    else:
        q = [conferir(i, fichas[i], tabela[i], base) for i in ids if i in fichas]; print('%d moradores, %d triangulos no maximo, %.1f MB no total' % (len(q), max(x[0] for x in q), sum(x[1] for x in q) / 1024))
    print('erros:', len(ERROS)); sys.exit(bool(ERROS))
