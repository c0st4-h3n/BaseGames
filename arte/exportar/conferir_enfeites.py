"""Confere enfeites.glb, moveis.glb e enfeites.json contra a tabela do jogo (construcoes.json).

Uso: python conferir_enfeites.py [--arte PASTA]      (sem --arte, confere jogo/arte)
"""
import glob, json, os, struct, sys
import numpy as np
ARTE = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'jogo', 'arte')); JOGO = os.path.dirname(ARTE); PASTA = sys.argv[sys.argv.index('--arte') + 1] if '--arte' in sys.argv else ARTE
CERCA = {'Cerquinha_branca': 160, 'Cerquinha_branca_poste': 60, 'Cerquinha_branca_braco': 80, 'Cerca_viva': 400, 'Cerca_viva_poste': 135, 'Cerca_viva_braco': 130}
ERROS = []


def erro(*a): ERROS.append(' '.join(map(str, a)))


def ler(arq):
    """O mesmo leitor de conferir.py (que nao da para importar: ele roda inteiro e sai)."""
    b = open(arq, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; d = json.loads(b[20:20 + n]); bi = b[28 + n:]; T = {5120: 'i1', 5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; K = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)
    def ac(i): a = d['accessors'][i]; v = d['bufferViews'][a['bufferView']]; x = np.frombuffer(bi, T[a['componentType']], a['count'] * K[a['type']], v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(a['count'], -1); return x / np.iinfo(x.dtype).max if a.get('normalized') else x
    return d, ac


def malhas(arq):
    """nome -> posicao, uv2 (ou None), alfa, triangulos e normal"""
    d, ac = ler(arq); r = {}
    for m in d['meshes']: p = m['primitives'][0]; a = p['attributes']; r[m['name']] = dict(v=ac(a['POSITION']), uv2=ac(a['TEXCOORD_1']) if 'TEXCOORD_1' in a else None, alfa=ac(a['COLOR_0'])[:, 3], t=ac(p['indices']).reshape(-1, 3), n=ac(a['NORMAL']), partes=len(m['primitives']))
    return r


def tabela():
    t = json.load(open(os.path.join(JOGO, 'dados', 'conteudo', 'construcoes.json'))); t = t if isinstance(t, list) else next(v for v in t.values() if isinstance(v, list)) if not all(isinstance(v, dict) for v in t.values()) else list(t.values())
    return [x for x in t if x.get('tipo') in ('enfeite', 'chao', 'movel')]


def main():
    M = {**malhas(os.path.join(PASTA, 'enfeites.glb')), **malhas(os.path.join(PASTA, 'moveis.glb'))}; J = json.load(open(os.path.join(PASTA, 'enfeites.json'))); fora = set()
    for a in glob.glob(os.path.join(ARTE, '*.glb')):
        if os.path.basename(a) not in ('enfeites.glb', 'moveis.glb'): fora |= {m['name'] for m in ler(a)[0]['meshes']}
    T = tabela(); minhas = [x for x in T if x['peca'] not in fora]; quais = {x['peca'] for x in minhas}; partes = {}
    for k in M:
        if k in fora: erro(k, 'ja existe em outro .glb')
    for k, x in J.items():
        if k not in quais: erro('enfeites.json tem', k, 'que nao e peca nova da tabela')
        q = x.get('mexe')
        if not q: continue
        if set(q) - {'peca', 'ponto', 'eixo', 'jeito', 'graus', 'poses'} or q['jeito'] not in ('balanca', 'gira', 'treme') or q['eixo'] not in ('x', 'y', 'z') or len(q['ponto']) != 3: erro(k, 'mexe fora do formato', q)
        if q['jeito'] == 'balanca' and len(q.get('graus', [])) != 2: erro(k, 'balanca sem graus')
        for p in [q['peca']] + q.get('poses', []):
            if p not in M: erro(k, 'mexe a peca que nao existe', p)
            elif p != k: partes[p] = (k, np.array(q['ponto']))
    for k in ('Cerquinha_branca', 'Cerca_viva'):
        for s in ('_poste', '_braco'):
            if k + s not in M: erro('falta', k + s)
    sobra = set(M) - quais - set(partes) - set(CERCA)
    if sobra: erro('malhas que ninguem usa:', *sorted(sobra))
    for x in minhas:
        k = x['peca']
        if k not in M: erro('falta', k); continue
        m = M[k]; v = m['v']; n = len(m['t']); lado = x.get('lado', 1); lim = CERCA.get(k, 160 if x['tipo'] == 'chao' else 1600 if lado == 2 else 900); meia = .95 if lado == 2 else .5 if k in CERCA else .55 if x['tipo'] == 'chao' else .48
        if n > lim: erro(k, n, 'triangulos >', lim)
        if m['partes'] != 1: erro(k, 'tem mais de um material')
        tudo = [v] + [M[p]['v'] + o for p, (d, o) in partes.items() if d == k]; larg = max(abs(q[:, [0, 2]]).max() for q in tudo[:1])
        if larg > meia + .012: erro(k, f'passa do quadrado: {larg:.3f} > {meia}')
        solto = max((abs(q[:, [0, 2]]).max() for q in tudo[1:]), default=0)
        if solto > meia + .06: erro(k, f'a parte que mexe passa do quadrado: {solto:.3f}')
        y0 = v[:, 1].min()
        if x.get('parede'):
            if not (-.505 <= v[:, 2].min() <= -.455): erro(k, f'costas em z = {v[:, 2].min():.3f}, era -0,48')
            if not (.45 <= y0 and v[:, 1].max() <= 1.75): erro(k, f'altura de parede {y0:.2f} a {v[:, 1].max():.2f}')
        elif not -.06 <= y0 <= .02: erro(k, f'nao toca o chao: y = {y0:.3f}')
        if x.get('plano') and v[:, 1].max() > .16: erro(k, f'plano com {v[:, 1].max():.2f} m de altura')
        uv = [M[p]['uv2'] for p in [k] + [p for p, (d, _) in partes.items() if d == k]]; tem = any(u is not None and u[:, 0].max() > .9 for u in uv)
        if bool(x.get('cores')) != tem: erro(k, 'cores =', x.get('cores', False), 'mas a malha', 'marca' if tem else 'nao marca', 'cor trocavel')
        if bool(x.get('cores')) != ('cor' in J.get(k, {})): erro(k, 'cor de fabrica no json nao bate com a tabela')
        nomes = [k] + [p for p, (d, _) in partes.items() if d == k]; brilha = [(M[p]['v'] + (partes[p][1] if p in partes else 0))[M[p]['alfa'] < .02] for p in nomes]; brilha = np.concatenate(brilha)
        if x.get('luz'):
            if 'luz' not in J.get(k, {}): erro(k, 'sem ponto de luz')
            elif not len(brilha): erro(k, 'sem parte acesa')
            elif np.linalg.norm(brilha - J[k]['luz'], axis=1).min() > .45: erro(k, 'ponto de luz longe da parte acesa')
        elif 'luz' in J.get(k, {}): erro(k, 'tem luz no json e nao na tabela')
    for k, m in M.items():
        if not np.isfinite(m['v']).all() or abs(np.linalg.norm(m['n'], axis=1) - 1).max() > .05: erro(k, 'vertice ou normal ruim')
        if k in partes and len(m['t']) > 700: erro(k, 'parte que mexe com', len(m['t']))
    kb = {a: os.path.getsize(os.path.join(PASTA, a)) / 1024 for a in ('enfeites.glb', 'moveis.glb')}; tri = {k: len(m['t']) for k, m in M.items()}
    print(f'{len(minhas)} pecas da tabela, {len(M)} malhas, {sum(tri.values())} triangulos ({min(tri[k] for k in quais & set(tri))} a {max(tri.values())}), ' + ', '.join(f'{a} {b:.0f} KB' for a, b in kb.items()))
    for e in ERROS: print('ERRO', e)
    print('tudo certo' if not ERROS else f'{len(ERROS)} erros'); sys.exit(bool(ERROS))


if __name__ == '__main__': main()
