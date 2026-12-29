"""Confere criacao.glb, trabalho.glb, defesas.glb e os tres Ressecados novos: nomes, triangulos, tamanho, chao, superficie, encaixes e KB.

Le os .glb crus, sem Blender e sem Godot. Uso: python conferir_criacao.py [--pasta PASTA_DOS_GLB]      (sai com erro se algo falhar)
"""
import json, os, struct, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); ARTE = sys.argv[sys.argv.index('--pasta') + 1] if '--pasta' in sys.argv else os.path.normpath(os.path.join(AQUI, '..', '..', 'jogo', 'arte'))
ciclo = lambda n, k, lim: {f'{n}_{i}': lim for i in range(k)}
CHAPEUS = {f'Grandao_chapeu_{e}': l for e, l in dict(primavera=650, verao=650, outono=900, inverno=900).items()}
ESPERA = dict(
    criacao={**{n: 2000 for n in ('Tacho', 'Tacho_rachado', 'Queijeira', 'Queijeira_rachada', 'Tear', 'Tear_rachado')}, 'Tacho_colher': 260, 'Queijeira_prensa': 500, 'Tear_pente': 420},
    trabalho=dict(Granja=2000, Granja_rachada=2000, Granja_prato=300, Leiteria=2800, Leiteria_rachada=2800, Leiteria_batedeira=420, Fiacao=2800, Fiacao_rachada=2800, Fiacao_roda=520),
    defesas=dict(Isca=1200, Isca_comida=1300, Esguicho_base=550, Esguicho_topo=900, Esguicho=1400, Jato=60),
    casca={**ciclo('andar', 8, 1500), **ciclo('quebra', 4, 1500), **ciclo('nua', 6, 1500), **ciclo('bater', 3, 1500), **ciclo('bater_nua', 3, 1500), **ciclo('cair', 5, 1500)},
    poeira={**ciclo('voar', 6, 1500), **ciclo('levar', 6, 1500), **ciclo('cair', 5, 1500)},
    grandao={**ciclo('andar', 8, 4000), **ciclo('bater', 6, 4000), **ciclo('cair', 8, 4000), **CHAPEUS})
KB = dict(criacao=1000, trabalho=1400, defesas=400, casca=2900, poeira=2000, grandao=6000)      # teto do arquivo
# meia largura do lote, com uma folga para nao encostar no vizinho
CABE = {**{n: 1. for n in ('Granja', 'Granja_rachada', 'Tacho', 'Tacho_rachado', 'Queijeira', 'Queijeira_rachada', 'Tear', 'Tear_rachado')}, **{n: 1.5 for n in ('Leiteria', 'Leiteria_rachada', 'Fiacao', 'Fiacao_rachada')}, **{n: .5 for n in ('Isca', 'Isca_comida', 'Esguicho_base')}, 'Esguicho_topo': .72, 'Esguicho': .72}
NO_EIXO = {'Tacho_colher', 'Queijeira_prensa', 'Tear_pente', 'Granja_prato', 'Leiteria_batedeira', 'Fiacao_roda', 'Esguicho_topo', 'Jato', *CHAPEUS}      # origem no eixo, nao no chao
NO_AR = ('voar', 'levar', 'andar_', 'nua_', 'quebra_', 'bater_', 'cair_0', 'cair_1', 'cair_2')       # pose que pode tirar o pe do chao
ERROS, MALHAS = [], {}


def ruim(ok, *a):
    if not ok: ERROS.append(' '.join(map(str, a)))


def ler(arq):
    b = open(arq, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; d = json.loads(b[20:20 + n]); bi = b[28 + n:]; T = {5120: 'i1', 5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; K = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)
    def ac(i):
        a = d['accessors'][i]; v = d['bufferViews'][a['bufferView']]; x = np.frombuffer(bi, T[a['componentType']], a['count'] * K[a['type']], v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(a['count'], -1); return x / np.iinfo(x.dtype).max if a.get('normalized') else x
    return d, ac


def crus(nome, esp):
    arq = os.path.join(ARTE, nome + '.glb')
    if not os.path.exists(arq): ruim(False, nome, 'nao existe'); return
    kb = os.path.getsize(arq) / 1024; d, ac = ler(arq); nomes = [n['name'] for n in d['nodes'] if 'mesh' in n]; print(f'\n== {nome}.glb  {kb:.0f} KB (teto {KB[nome]}), {len(nomes)} malhas'); ruim(kb <= KB[nome], nome, round(kb), 'KB, teto', KB[nome]); ruim(not d.get('images'), nome, 'tem imagem embutida')
    ruim(len(set(nomes)) == len(nomes), nome, 'nome repetido'); ruim(not set(esp) - set(nomes), nome, 'faltam', sorted(set(esp) - set(nomes))); ruim(not set(nomes) - set(esp), nome, 'sobram', sorted(set(nomes) - set(esp))); grupo = {}
    for no in d['nodes']:
        if 'mesh' not in no or no['name'] not in esp: continue
        n = no['name']; pr = d['meshes'][no['mesh']]['primitives']; ruim(len(pr) == 1, nome, n, 'superficies', len(pr)); at = pr[0]['attributes']; falta = {'POSITION', 'NORMAL', 'TANGENT', 'TEXCOORD_0', 'COLOR_0'} - set(at)
        if falta: ruim(False, nome, n, 'sem', falta); continue
        p, nn, tg, uv, c = (ac(at[k]) for k in ('POSITION', 'NORMAL', 'TANGENT', 'TEXCOORD_0', 'COLOR_0')); i = ac(pr[0]['indices']).reshape(-1, 3); t = len(i); MALHAS[nome, n] = t, p.min(0), p.max(0), p
        ruim(0 < t <= esp[n], nome, n, t, 'triangulos, limite', esp[n]); ruim(all(np.isfinite(x).all() for x in (p, nn, tg, uv, c)), nome, n, 'numero quebrado')
        for r, x in (('normal', nn), ('tangente', tg[:, :3])): ruim(abs(np.linalg.norm(x, axis=1) - 1).max() < .01, nome, n, r, 'nao unitaria')
        ruim(abs((nn * tg[:, :3]).sum(1)).max() < .02, nome, n, 'tangente torta'); ruim(uv.std(0).min() > 1e-3, nome, n, 'UV parada'); ruim(c[:, :3].std() > .005 or n == 'Jato', nome, n, 'cor chapada'); ruim(c[:, :3].max() > .1, nome, n, 'preta'); ruim(((c[:, 3] < .02) | (c[:, 3] > .48)).all(), nome, n, 'alfa estranho', sorted({round(float(x), 2) for x in c[:, 3]}))
        baixo = p[:, 1].min(); ar = any(k in n for k in NO_AR)
        if n not in NO_EIXO: ruim(baixo > -.03, nome, n, 'enterrado', round(float(baixo), 3)); ruim(baixo < (.95 if n.startswith(('voar', 'levar')) or (nome == 'poeira' and n.startswith('cair')) else .45 if ar else .03), nome, n, 'voando', round(float(baixo), 3))
        grupo.setdefault(n.rstrip('0123456789').rstrip('_'), []).append((n, t, p.min(0), p.max(0)))
    for g, x in grupo.items():
        a, b = np.min([q[2] for q in x], 0), np.max([q[3] for q in x], 0); print(f'  {g:26s} {len(x)} x  ate {max(q[1] for q in x):4d}/{esp[x[0][0]]} tri   {b[0] - a[0]:.2f} x {b[2] - a[2]:.2f} m, altura {a[1]:+.2f}..{b[1]:.2f}')


def tamanhos():
    for (a, n), (t, lo, hi, p) in MALHAS.items():
        if n in CABE: ruim(max(-lo[0], -lo[2], hi[0], hi[2]) <= CABE[n] + .002, n, 'passa do lote', lo.round(2), hi.round(2))
    M = lambda a, n: MALHAS.get((a, n)); alt = lambda a, n: M(a, n)[2][1]
    if M('grandao', 'andar_0') and os.path.exists(os.path.join(ARTE, 'torrao.glb')):
        d, ac = ler(os.path.join(ARTE, 'torrao.glb')); q = {x['name']: ac(d['meshes'][x['mesh']]['primitives'][0]['attributes']['POSITION']) for x in d['nodes'] if 'mesh' in x}; r = alt('grandao', 'andar_0') / q['andar_0'][:, 1].max(); print(f'\n  Grandao / Torrao em altura: {r:.2f}'); ruim(1.7 <= r <= 2.3, 'Grandao nao tem o dobro do Torrao', r)
    # peso no impacto: a pose do tapa e bem mais baixa que a do bracao no alto
    if M('grandao', 'bater_2'): ruim(alt('grandao', 'bater_3') < .7 * alt('grandao', 'bater_2'), 'Grandao: sem amassado no impacto')
    for a, k, f in (('grandao', 7, .5), ('casca', 4, .8), ('poeira', 4, .5)):
        if M(a, f'cair_{k}'): ruim(alt(a, f'cair_{k}') < f * alt(a, 'andar_0' if a != 'poeira' else 'voar_0'), a, 'nao desmonta')


def poses_mudam():
    """Troca de malha so vale se a malha troca: duas poses seguidas iguais seriam uma pose perdida."""
    for (a, n), (t, lo, hi, p) in MALHAS.items():
        b, _, k = n.rpartition('_')
        if not k.isdigit() or (a, f'{b}_{int(k) + 1}') not in MALHAS: continue
        q = MALHAS[a, f'{b}_{int(k) + 1}'][3]; d = max(abs(p.min(0) - q.min(0)).max(), abs(p.max(0) - q.max(0)).max(), abs(p.mean(0) - q.mean(0)).max()); ruim(d > .004, a, n, 'igual a seguinte', d)


def encaixes():
    def j(n):
        arq = os.path.join(ARTE, n + '.json')
        if not os.path.exists(arq): ruim(False, n + '.json nao existe'); return {}
        return json.load(open(arq))
    c, d, g, o = j('criacao'), j('defesas'), j('grandao'), j('poeira'); tri = lambda x: isinstance(x, list) and len(x) == 3 and all(isinstance(k, (int, float)) and abs(k) < 5 for k in x)
    PEDE = dict(Tacho=('colher', 'fumaca', 'pronto'), Queijeira=('prensa', 'prensa_ate', 'fumaca', 'pronto'), Tear=('pente', 'pente_ate', 'fumaca', 'pronto'))
    for n, ks in PEDE.items():
        for k in ks: ruim(tri(c.get(n, {}).get(k)), 'criacao.json', n, k, c.get(n, {}).get(k))
    ruim(set(c) == set(PEDE), 'criacao.json com ponto de quem nao existe', sorted(set(c) ^ set(PEDE)))
    trabalho(j('trabalho'), tri)
    ruim(tri(d.get('Esguicho', {}).get('topo')) and tri(d.get('Esguicho_topo', {}).get('bico')), 'defesas.json incompleto')
    # chapeu: todas as poses, giro unitario, e o ponto encosta no alto da cabeca
    for n in ESPERA['grandao']:
        if n.startswith('Grandao_'): continue
        x = g.get(n); ok = x and tri(x.get('cabeca')) and len(x.get('giro', ())) == 4 and abs(np.linalg.norm(x['giro']) - 1) < .01; ruim(ok, 'grandao.json', n, x)
        if ok and ('grandao', n) in MALHAS: p = MALHAS['grandao', n][3]; q = np.linalg.norm(p - x['cabeca'], axis=1).min(); ruim(q < .22, 'grandao.json', n, 'chapeu solto da cabeca', round(float(q), 2))
    for i in range(6): ruim(tri(o.get(f'levar_{i}', {}).get('carga')), 'poeira.json', f'levar_{i}')


def trabalho(w, tri):
    """Quem trabalha cabe no lote, nao pisa no outro nem em cima da mesa, e a parte que mexe fica dentro do lote em toda volta."""
    for n, (parte, eixo) in dict(Granja=('prato', 'y'), Leiteria=('batedeira', 'x'), Fiacao=('roda', 'z')).items():
        x = w.get(n, {}); L = x.get('lugares', []); meia = CABE[n]; ruim(all(tri(x.get(k)) for k in (parte, 'pronto', 'fumaca')) and x.get('gira') == eixo and all(tri(q) for q in x.get('luz', [])), 'trabalho.json', n, 'incompleto'); ruim(len(L) == 4 and all(tri(q.get('onde')) and abs(q.get('giro', 99)) <= 6.3 for q in L), 'trabalho.json', n, 'sem os quatro lugares')
        if len(L) != 4 or ('trabalho', n) not in MALHAS or not tri(x.get(parte)): continue
        for a in range(4):
            q = L[a]['onde']; ruim(max(abs(q[0]), abs(q[2])) <= meia - .18, n, 'lugar', a, 'na beirada do lote', q)
            for b in range(a): ruim(np.hypot(q[0] - L[b]['onde'][0], q[2] - L[b]['onde'][2]) > (.5 if meia < 1.2 else .8), n, 'lugares', b, a, 'um em cima do outro')
            p = MALHAS['trabalho', n][3]; pe = (np.hypot(p[:, 0] - q[0], p[:, 2] - q[2]) < .14) & (p[:, 1] > .12) & (p[:, 1] < 1.); ruim(not pe.any(), n, 'lugar', a, 'com coisa em cima do pe')
        p = MALHAS['trabalho', f'{n}_{parte}'][3]; e = 'xyz'.index(eixo); o = [k for k in range(3) if k != e]; raio = np.hypot(p[:, o[0]], p[:, o[1]]).max(); c = np.array(x[parte]); alc = np.array([raio] * 3); alc[e] = abs(p[:, e]).max(); ruim((abs(c[[0, 2]]) + alc[[0, 2]] <= meia + .002).all(), n, parte, 'sai do lote quando gira', (abs(c) + alc).round(2)); ruim(c[1] - alc[1] > 0, n, parte, 'bate no chao quando gira', round(float(c[1] - alc[1]), 2))


for nome, esp in ESPERA.items(): crus(nome, esp)
tamanhos(); poses_mudam(); print(); encaixes(); print('\nRESULTADO:', 'tudo certo' if not ERROS else f'{len(ERROS)} problema(s)'); [print('  -', e) for e in ERROS]; sys.exit(bool(ERROS))
