"""Confere plantas.glb e itens.glb contra cultivos.json e itens.json. Nao precisa do Blender e roda na hora.

Uso: python conferir_plantas.py [--arte PASTA]      (sai com erro se algo nao bate)
"""
import json, os, struct, sys
import numpy as np
DO_JOGO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'jogo', 'arte'))
ARTE = sys.argv[sys.argv.index('--arte') + 1] if '--arte' in sys.argv else DO_JOGO
DADOS = os.path.join(DO_JOGO, '..', 'dados', 'conteudo')
VELHAS = ('cenario', 'fazenda', 'maquinas')         # o que ja existia continua valendo de la
PRONTA, MENOR, COLHIDO, ITEM = 900, 500, 400, 400   # triangulos
RAIO = .52          # girada de qualquer jeito, a planta so encosta na vizinha (a abobora que ja existia tem 0,51)
DA_OBRA = {'Item_madeira', 'Item_pedra', 'Item_tijolo'}      # da 0.4: a malha veio antes da linha em itens.json
ERROS = []


def erro(*a): ERROS.append(' '.join(map(str, a)))


def ler(arq):          # igual a de conferir.py, que roda inteira so de importar
    b = open(arq, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; d = json.loads(b[20:20 + n]); bi = b[28 + n:]; T = {5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; K = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)
    def ac(i):
        a = d['accessors'][i]; v = d['bufferViews'][a['bufferView']]; x = np.frombuffer(bi, T[a['componentType']], a['count'] * K[a['type']], v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(a['count'], -1)
        return x / np.iinfo(x.dtype).max if a.get('normalized') else x
    return d, ac


def malhas(nome, pasta):
    """{peca: (cantos, cor, triangulos)}, acusando o que falta ou esta torto na malha."""
    arq = os.path.join(pasta, nome + '.glb'); r = {}
    if not os.path.exists(arq): erro('falta o arquivo', nome + '.glb'); return r
    d, ac = ler(arq)
    for no in d['nodes']:
        if 'mesh' not in no: continue
        n, pr = no['name'], d['meshes'][no['mesh']]['primitives']; at = pr[0]['attributes']; falta = {'POSITION', 'NORMAL', 'TANGENT', 'TEXCOORD_0', 'COLOR_0'} - set(at)
        if n in r: erro(n, 'aparece duas vezes em', nome)
        if len(pr) != 1: erro(n, 'com', len(pr), 'superficies')
        if any(no.get(k) not in (None, v) for k, v in (('translation', [0, 0, 0]), ('rotation', [0, 0, 0, 1]), ('scale', [1, 1, 1]))): erro(n, 'com o no fora da origem')
        if falta: erro(n, 'sem', sorted(falta)); continue
        p, nn, tg, uv, c = (ac(at[k]) for k in ('POSITION', 'NORMAL', 'TANGENT', 'TEXCOORD_0', 'COLOR_0')); i = ac(pr[0]['indices']).reshape(-1, 3); r[n] = p, c, len(i)
        if not all(np.isfinite(x).all() for x in (p, nn, tg, uv, c)): erro(n, 'com numero invalido')
        for q, x in (('normal', nn), ('tangente', tg[:, :3])):
            if abs(np.linalg.norm(x, axis=1) - 1).max() > .01: erro(n, q, 'nao unitaria')
        if abs((nn * tg[:, :3]).sum(1)).max() > .02: erro(n, 'tangente torta')
        if c[:, 3].min() < .45: erro(n, 'brilha no escuro (alfa', round(float(c[:, 3].min()), 2), ')')
        if np.ptp(c[:, :3], axis=0).max() < .05: erro(n, 'de uma cor so')
        a3 = np.linalg.norm(np.cross(p[i[:, 1]] - p[i[:, 0]], p[i[:, 2]] - p[i[:, 0]]), axis=1); q = uv[i]; e, f = q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]; a2 = abs(e[:, 0] * f[:, 1] - e[:, 1] * f[:, 0]).sum()
        if a3.min() < 1e-9: erro(n, int((a3 < 1e-9).sum()), 'triangulos sem area')
        if not .95 < a3.sum() / max(a2, 1e-9) < 1.8: erro(n, 'UV esticada', round(float(a3.sum() / max(a2, 1e-9)), 2))
    return r


def meio(n, p, maior, menor=.26):
    t = np.ptp(p, axis=0)
    if abs(p.min(0) + p.max(0)).max() > .02: erro(n, 'fora do centro', np.round((p.min(0) + p.max(0)) / 2, 3))
    if not menor <= t.max() <= maior: erro(n, 'tamanho', np.round(t, 2))


def principal():
    cultivos, itens = (json.load(open(os.path.join(DADOS, a + '.json'))) for a in ('cultivos', 'itens')); velhas = {n for a in VELHAS for d in [ler(os.path.join(DO_JOGO, a + '.glb'))[0]] for n in (x['name'] for x in d['nodes'])}
    P, I = malhas('plantas', ARTE), malhas('itens', ARTE); usadas = set()
    for c in cultivos:
        if len(c['pecas']) != len(c['escalas']): erro(c['id'], 'com', len(c['pecas']), 'pecas e', len(c['escalas']), 'escalas')
        alturas = []
        for k, (n, e) in enumerate(zip(c['pecas'], c['escalas'])):
            if n in velhas: continue
            if n not in P: erro(c['id'], 'sem a peca', n); continue
            p, _, t = P[n]; pronta = k == len(c['pecas']) - 1; lim = PRONTA if pronta else MENOR; raio = np.hypot(p[:, 0], p[:, 2]).max() * e; usadas.add(n); alturas.append(p[:, 1].max() * e)
            if t > lim: erro(n, t, 'triangulos, passa de', lim)
            if raio > RAIO: erro(n, 'nao cabe no quadrado: raio', round(float(raio), 2))
            if not -.10 <= p[:, 1].min() <= .02: erro(n, 'nao nasce no chao: base a', round(float(p[:, 1].min()), 3))
            if pronta and np.hypot(p[:, 0], p[:, 2]).max() * e < .28: erro(n, 'magra demais para a pronta')
            print(f'  {c["id"]:13s} {n:18s} {t:4d}/{lim} tri   raio {raio:.2f}   altura {p[:, 1].max() * e:.2f}   base {p[:, 1].min():+.3f}')
        if len(alturas) > 1 and alturas[-1] < alturas[0]: erro(c['id'], 'encolhe quando cresce', np.round(alturas, 2))
        n = c['colhido']
        if n in velhas: continue
        if n not in P: erro(c['id'], 'sem o colhido', n); continue
        p, _, t = P[n]; usadas.add(n); meio(n, p, .62)
        if t > COLHIDO: erro(n, t, 'triangulos, passa de', COLHIDO)
        print(f'  {c["id"]:13s} {n:20s} {t:4d}/{COLHIDO} tri   tamanho', *('%.2f' % x for x in np.ptp(p, axis=0)))
    sobra = set(P) - usadas - {'Seco_planta'}; sobra and erro('plantas.glb com peca que ninguem usa', sorted(sobra)); quer = {'Item_' + i['id'] for i in itens if 'peca' not in i} | DA_OBRA; print()
    for n in sorted(quer - set(I) - velhas): erro('sem o item', n)
    for n in sorted(set(I) - quer): erro('itens.glb com item que nao existe', n)
    for n, (p, _, t) in I.items():
        meio(n, p, .50); t > ITEM and erro(n, t, 'triangulos, passa de', ITEM); print(f'  {n:22s} {t:4d}/{ITEM} tri   tamanho', *('%.2f' % x for x in np.ptp(p, axis=0)))
    repetida = (set(P) | set(I)) & velhas; repetida and erro('peca com o nome de outra que ja existe', sorted(repetida)); K = lambda n: os.path.getsize(os.path.join(ARTE, n + '.glb')) // 1024 if os.path.exists(os.path.join(ARTE, n + '.glb')) else 0
    print(f'\nplantas: {len(P)} pecas, {sum(x[2] for x in P.values())} triangulos, {K("plantas")} KB\nitens: {len(I)} pecas, {sum(x[2] for x in I.values())} triangulos, {K("itens")} KB')
    print('\n'.join(['', f'{len(ERROS)} erros'] + ['  ' + e for e in ERROS])); sys.exit(bool(ERROS))


if __name__ == '__main__': principal()
