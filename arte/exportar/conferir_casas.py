"""Confere casas, praca, interior, estacoes, terra seca e o mapa. Nao desenha nada: le os arquivos prontos e faz contas.

Uso: python conferir_casas.py [--ver]        (--ver imprime o mapa: . livre, # nao se constroi, x nao se pisa)
"""
import hashlib, json, math, os, struct, sys
import numpy as np
import mapa

ERROS, N = [], [0]
AQUI = os.path.dirname(os.path.abspath(__file__)); ARTE = os.path.normpath(os.path.join(AQUI, '..', '..', 'jogo', 'arte'))
IDS = 'capivara tatu angola tamandua quati arara tucano sapo preguica onca jabuti lobo joao galinha vaca ovelha'.split()
FAMILIAS = 'galinha vaca ovelha'.split()        # as casas que crescem: Casa_<id>_mais_1, _2 e _3 se somam em cima da casa
E4 = ('primavera', 'verao', 'outono', 'inverno')
VAOS, LONGE = [(18, 0, 3, 1), (31, 9, 1, 5), (18, 23, 4, 1), (0, 8, 1, 4)], [(18, -12, 3, 1), (47, 9, 1, 5), (18, 35, 4, 1), (-16, 8, 1, 4)]
CORREDOR = [(18, -12, 3, 13), (31, 9, 17, 5), (18, 23, 4, 13), (-16, 8, 17, 4)]
# quadrados fechados na fazenda do comeco antes do mapa grande: impressao digital da grade e do chao
# TODAS: posicao, giro, tamanho e terra de cada instancia do mapa inteiro na 0.3; fazenda guardada depende delas
TODAS = 'cff626d64b93'
FAZENDA_OBRA, FAZENDA_CHAO, FAZENDA_PECAS = '8122a082c6aa', '853db8ad4458', '487517f2b503'


def certo(ok, txt):
    N[0] += 1
    if not ok: ERROS.append(txt); print('  FALHOU:', txt)


def digital(x): return hashlib.sha1(json.dumps(x, sort_keys=True).encode()).hexdigest()[:12]
def ler(arq):
    b = open(arq, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; d = json.loads(b[20:20 + n]); bi = b[28 + n:]; T = {5120: 'i1', 5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; K = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)
    def ac(i): a = d['accessors'][i]; v = d['bufferViews'][a['bufferView']]; x = np.frombuffer(bi, T[a['componentType']], a['count'] * K[a['type']], v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(a['count'], -1); return x / np.iinfo(x.dtype).max if a.get('normalized') else x
    return d, ac


def ler_glb(arq):
    """nome -> triangulos, cantos (x, altura, z), quanto da peca troca de cor (`tinge`), quantos vertices acendem e a que distancia do centro fica o ponto mais perto (altura abaixo de 1,5 m)."""
    d, ac = ler(arq); out = {}
    for no in d['nodes']:
        if 'mesh' not in no: continue
        tri, P, U, C, ok = 0, [], [], [], True; t = np.array(no.get('translation', (0, 0, 0)))
        for p in d['meshes'][no['mesh']]['primitives']:
            a = p['attributes']; v = np.asarray(ac(a['POSITION']), float) + t; tri += (d['accessors'][p['indices']]['count'] if 'indices' in p else len(v)) // 3; P.append(v); ok &= bool(np.isfinite(v).all() and np.isfinite(ac(a['NORMAL'])).all())
            U.append(np.asarray(ac(a['TEXCOORD_1']))[:, 0] if 'TEXCOORD_1' in a else np.zeros(len(v))); C.append(np.asarray(ac(a['COLOR_0']))[:, 3] if 'COLOR_0' in a else np.ones(len(v)))
        P, U, C = np.concatenate(P), np.concatenate(U), np.concatenate(C); b = P[P[:, 1] < 1.5]; b = b if len(b) else P; out[no['name']] = dict(tri=tri, min=P.min(0), max=P.max(0), ok=ok, tinge=float((U > .5).mean()), acende=int((C < .1).sum()), meio=float(np.hypot(b[:, 0], b[:, 2]).min()))
    return out


def quadros(r): return [(x, y) for y in range(r[1], r[1] + r[3]) for x in range(r[0], r[0] + r[2])]
def na_fazenda(i): return abs(i['x']) <= 16 and abs(i['z']) <= 12 and 'terra' not in i


# ------------------------------------------------------------------ mapa
def do_mapa(ver):
    d = json.load(open(os.path.join(ARTE, 'fazenda.json'))); L = d['instancias']; F = mapa.fechados(L, vaca=d['vaca']); P = mapa.fechados(L, True, d['vaca']); dentro = set(quadros((0, 0, 32, 24)))
    if ver:
        for y in range(-12, 36): print(''.join('x' if (x, y) in P else '#' if (x, y) in F else '.' for x in range(-16, 48)))
    dig = (digital(sorted(F & dentro)), digital(sorted(P & dentro)), digital([{k: i[k] for k in ('peca', 'x', 'y', 'z', 'giro', 'escala')} for i in L if na_fazenda(i)])); certo(dig == (FAZENDA_OBRA, FAZENDA_CHAO, FAZENDA_PECAS), 'a fazenda do comeco mudou: %s' % (dig,))
    dig = digital([[round(float(i[k]), 4) for k in ('x', 'y', 'z', 'giro', 'escala')] + [i.get('terra'), i.get('quando')] for i in L]); certo(dig == TODAS, 'alguma coisa do mapa saiu do lugar: ' + dig); certo(d['catavento'][:2] == d['vaca'][:2], 'o cata-vento saiu do lugar da vaca')
    for i in L: certo(('terra' in i) == ('quando' in i) and i.get('quando') in (None, 'viva', 'seca'), 'instancia sem quando: %s' % i)
    glb = {}
    for a in ('cenario', 'fazenda', 'maquinas', 'casas', 'praca', 'estacoes', 'terra_seca'): glb |= ler_glb(os.path.join(ARTE, a + '.glb'))
    for p in {i['peca'] for i in L}: certo(p in glb or p + '_primavera' in glb, 'peca sem malha: ' + p)
    for i in L:
        if 'terra' in i: x0, z0, l, a = mapa.AREAS[i['terra']]; certo(x0 <= i['x'] <= x0 + l and z0 <= i['z'] <= z0 + a, 'fora da sua terra: %s' % i)
        elif not na_fazenda(i): certo(abs(i['x']) > 32.5 or abs(i['z']) > 24.5, 'moldura dentro do mapa: %s' % i)
    for nome, r in zip(('norte', 'leste', 'sul', 'oeste'), CORREDOR): ruim = (P | (F - dentro)) & set(quadros(r)); certo(not ruim, 'corredor %s com coisa no meio: %s' % (nome, sorted(ruim)[:5]))
    um, _ = mapa.barras()
    for nome, (x0, z0, l, a) in mapa.AREAS.items():
        q = quadros((x0 + 16, z0 + 12, l, a)); livre = 1 - sum(x in F for x in q) / len(q); vivas = [i for i in L if i.get('terra') == nome and i['quando'] == 'viva']; secas = [i for i in L if i.get('terra') == nome and i['quando'] == 'seca']
        # quantas casas de 3 x 3 cabem ao mesmo tempo, longe da borda do mundo e fora do corredor
        usado = set(F); casas = 0; corr = {c for r in CORREDOR for c in quadros(r)}; borda = lambda x, y: not (-14 <= x < 46 and -10 <= y < 34)
        for x, y in sorted(q, key=lambda c: (c[1], c[0])):
            b = [(x + i, y + j) for i in range(3) for j in range(3)]
            if all(c in q and c not in usado and c not in corr and not borda(*c) for c in b): casas += 1; usado |= set(b)
        print(f'  {nome}: {livre:.0%} livre, {casas} casas de 3 x 3, {len(vivas)} vivas, {len(secas)} secas'); certo(livre >= .6, nome + ' com menos de 60% livre'); certo(casas >= l * a // 48, nome + ' com pouco lugar de casa: %d' % casas); certo(len(secas) > 12, nome + ' seca vazia')
        certo(sum(i['peca'].startswith('Seco_tronco') for i in secas) >= 5, nome + ': falta tronco seco')
    print('  instancias:', len(L), '| pecas diferentes:', len({i['peca'] for i in L}), '|', round(os.path.getsize(os.path.join(ARTE, 'fazenda.json')) / 1024), 'KB')


# ------------------------------------------------------------------ pecas
def das_pecas():
    alvo = {'casas': ([f'Casa_{n}' for n in IDS + ['andaime']] + [f'Casa_{n}_mais_{k}' for n in FAMILIAS for k in (1, 2, 3)], 2800), 'praca': (['Mesa_vila', 'Banca_vila', 'Portao', 'Festa_flores', 'Festa_luau', 'Festa_colheita', 'Festa_junina'], 2000), 'interior': (['Quarto'], 2500),
            'terra_seca': (['Seco_chao', 'Seco_moita', 'Seco_rachado'] + [f'Seco_tronco_{k}' for k in range(4)] + [f'Seco_pedra_{k}' for k in range(3)], 700), 'estacoes': ([f'{p}_{e}' for p in ('Arvore', 'Mangueira', 'Ipe', 'Arbusto', 'Tufo') for e in E4] + ['Petala', 'Folha_cai'], 2100)}
    medidas = {}
    for arq, (nomes, lim) in alvo.items():
        g = ler_glb(os.path.join(ARTE, arq + '.glb')); medidas |= g; print(f'  {arq}.glb: {len(g)} pecas, {sum(m["tri"] for m in g.values())} triangulos, {os.path.getsize(os.path.join(ARTE, arq + ".glb")) // 1024} KB')
        for n in nomes: certo(n in g, f'falta {n} em {arq}.glb')
        for n, m in g.items(): mx = 700 if '_mais_' in n else lim; certo(0 < m['tri'] <= mx, f'{n}: {m["tri"]} triangulos, limite {mx}'); certo(m['ok'], f'{n}: numero ruim na malha')
    lado = lambda n: max(abs(v) for v in (*medidas[n]['min'][::2], *medidas[n]['max'][::2]))
    for n in IDS + ['andaime']:
        m = medidas['Casa_' + n]; certo(lado('Casa_' + n) <= 1.5, f'Casa_{n} passa do lote: {lado("Casa_" + n):.2f}'); certo(-.06 < m['min'][1] < .03, f'Casa_{n} fora do chao: {m["min"][1]:.3f}'); certo(1.8 < m['max'][1] < 4.1, f'Casa_{n} com altura {m["max"][1]:.2f}'); certo(m['tinge'] > .02, f'Casa_{n} sem parede que muda de cor')
        if n != 'andaime': certo(m['acende'] > 0, f'Casa_{n} sem janela que acende')
    dos_puxadinhos(medidas)
    for n in ('Mesa_vila', 'Banca_vila'): certo(lado(n) <= 1.02, n + ' passa de 2 x 2: %.2f' % lado(n))
    for n in ('Festa_flores', 'Festa_luau', 'Festa_colheita', 'Festa_junina'): certo(lado(n) <= 3.25, n + ' passa do anel de 6 x 6: %.2f' % lado(n)); certo(medidas[n]['meio'] > 1.25, n + ' invade o meio da praca: %.2f' % medidas[n]['meio'])
    m = medidas['Quarto']; certo(m['min'][0] > -4.4 and m['max'][0] < 4.4 and m['max'][1] < 2.4, 'Quarto fora da medida'); certo(m['tinge'] > .05, 'Quarto sem parede que muda de cor')
    cen = ler_glb(os.path.join(ARTE, 'cenario.glb'))
    for p in ('Arvore', 'Mangueira', 'Ipe', 'Arbusto', 'Tufo'):
        for e in E4: a, b = cen[p], medidas[f'{p}_{e}']; certo(abs(a['max'][1] - b['max'][1]) < (.12 if p in ('Tufo', 'Arbusto') else .3) and b['tri'] <= a['tri'], f'{p}_{e} de outro tamanho ou mais pesada que a de hoje: {b["max"][1]:.2f} x {a["max"][1]:.2f}, {b["tri"]} x {a["tri"]}')
    m = medidas['Seco_chao']; certo(all(abs(abs(v) - .5) < .001 for v in (m['min'][0], m['max'][0], m['min'][2], m['max'][2])), 'Seco_chao nao fecha 1 m')
    pt = json.load(open(os.path.join(ARTE, 'casas.json')))
    for n in IDS: certo(n in pt['casas'] and all(k in pt['casas'][n] for k in ('porta', 'parede', 'luz', 'oficio')) and all(abs(v) <= 1.5 for k in ('porta', 'oficio') for v in pt['casas'][n][k][::2]), f'pontos da casa {n}')


def dos_puxadinhos(medidas):
    """Cada um cabe no lote, encosta na casa, nao tapa a porta e muda a silhueta: com 0, 1, 2 e 3 a casa tem de parecer maior."""
    d, ac = ler(os.path.join(ARTE, 'casas.glb')); P = {n['name']: np.asarray(ac(d['meshes'][n['mesh']]['primitives'][0]['attributes']['POSITION']), float) for n in d['nodes'] if 'mesh' in n}; pt = json.load(open(os.path.join(ARTE, 'casas.json')))['casas']
    def sombra(p, eixo): return {(int(a // .1), int(b // .1)) for a, b in zip(p[:, eixo], p[:, 1])}
    for n in FAMILIAS:
        casa = P[f'Casa_{n}']; soma = casa; porta = np.array(pt[n]['porta'], float); antes = len(sombra(casa, 0) | {(9999, *c) for c in sombra(casa, 2)})
        for k in (1, 2, 3):
            nome = f'Casa_{n}_mais_{k}'; p = P[nome]; m = medidas[nome]; certo(max(abs(m['min'][0]), abs(m['min'][2]), m['max'][0], m['max'][2]) <= 1.5, nome + ' sai do lote'); certo(m['min'][1] > -.06 and m['max'][1] < 4.6, nome + ' fora da altura: %.2f..%.2f' % (m['min'][1], m['max'][1]))
            perto = min(float(np.linalg.norm(casa - q, axis=1).min()) for q in p[::3]); certo(perto < .15, nome + ' solto no ar: %.2f' % perto)
            q = p[p[:, 1] < 1.]; frente = (abs(q[:, 0] - porta[0]) < .22) & (q[:, 2] > porta[2] - .25); certo(not frente.any(), nome + ' na frente da porta')
            soma = np.concatenate([soma, p]); agora = len(sombra(soma, 0) | {(9999, *c) for c in sombra(soma, 2)}); certo(agora >= antes + 8, nome + ' nao muda a silhueta: %d quadradinhos' % (agora - antes)); antes = agora


if __name__ == '__main__':
    print('pecas'); das_pecas(); print('mapa'); do_mapa('--ver' in sys.argv); print(f'{N[0]} conferencias, {len(ERROS)} falhas'); sys.exit(bool(ERROS))
