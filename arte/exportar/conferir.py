"""Confere a entrega contra o contrato. 1) le os .glb crus; 2) abre tudo na Godot sem tela.

Uso: python conferir.py [--godot CAMINHO] [--pasta PASTA_DO_PROJETO_DE_TESTE]
"""
import json, os, re, shutil, struct, subprocess, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); ARTE = os.path.normpath(os.path.join(AQUI, '..', '..', 'jogo', 'arte'))
op = lambda n, d: sys.argv[sys.argv.index(n) + 1] if n in sys.argv else d
CEN = dict(Casa=9000, Torre=6000, Moinho=4500, Esteira=6000, Canteiro=1500, Ipe=2500, Mangueira=2500, Arvore=2500, Arbusto=600, Pedra=400, Cerca=500, Poste=200, Tufo=120, Flor_branca=250, Flor_rosa=250, Flor_amarela=250,
           Lampiao=700, Lago=1200, Caminho=600, Pedras_caminho=600, Broto=150, Milho_medio=900, Milho=900, Repolho_medio=800, Repolho=800, Abobora_media=800, Abobora=800, Abobora_amassada=500)
ESPERA = dict(farelo={**{f'andar_{i}': 1500 for i in range(6)}, **{f'comer_{i}': 1500 for i in range(2)}, **{f'cair_{i}': 1500 for i in range(4)}},
              torrao={**{f'andar_{i}': 2500 for i in range(6)}, **{f'bater_{i}': 2500 for i in range(3)}, **{f'cair_{i}': 2500 for i in range(4)}},
              vaca={f'parada_{i}': 5000 for i in range(8)}, cenario=CEN, personagem={**{n: 9000 for n in ('Corpo', 'Olhos_abertos', 'Olhos_fechados', 'Boca_sorriso', 'Boca_aberta', 'Enxada')}, 'Regador': 400, 'Saquinho': 200})
FAZ = dict(Terra=220, Terra_molhada=220, Semente=90, Broto_repolho=180, Broto_milho=180, Broto_abobora=180, Colhido_repolho=350, Colhido_milho=350, Colhido_abobora=350, Caixote=1800, Mira=160, Seta=120, Moeda=120, Gota=40, Bolinha=40,
           Coracao=120, Caminho_fazenda=1500, Flor_leve_branca=90, Flor_leve_rosa=90, Flor_leve_amarela=90)
ESPERA['fazenda'] = FAZ
SOLTAS = {'Colhido_repolho', 'Colhido_milho', 'Colhido_abobora', 'Moeda', 'Gota', 'Bolinha', 'Coracao'}      # origem no meio, nao no chao
ALFA = dict(Terra_molhada={.69}, Mira={.22}, Seta={.22})      # umida entre fosca e polida; mira e seta com um fio de luz propria
BARRA = dict(Casa=(2.15, 1.6), Caixote=(1.05, .6), Ipe=(.3, .3), Mangueira=(.3, .3), Arvore=(.3, .3), Arbusto=(.45, .45), Pedra=(.3, .3), Cerca=(.65, .12), Poste=(.1, .1), Lampiao=(.12, .12), Lago=(1.9, 1.05))      # meia largura e profundidade, como no jogo
MALHAS = {}         # nome -> (triangulos, menor e maior canto)
ERROS = []


def erro(*a): ERROS.append(' '.join(map(str, a))); return 'ERRO'


def ler(arq):
    b = open(arq, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; d = json.loads(b[20:20 + n]); bi = b[28 + n:]
    T = {5120: 'i1', 5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; K = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)
    def ac(i):
        a = d['accessors'][i]; v = d['bufferViews'][a['bufferView']]; x = np.frombuffer(bi, T[a['componentType']], a['count'] * K[a['type']], v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(a['count'], -1)
        return x / np.iinfo(x.dtype).max if a.get('normalized') else x
    return d, ac


# ------------------------------------------------------------------ poses do personagem, direto do .glb
def poses(nome):
    """Por pose da animacao: {malha: vertices no espaco da Godot}. So conta o osso de peso 1 de cada vertice."""
    d, ac = ler(os.path.join(ARTE, 'personagem.glb')); an = next(a for a in d['animations'] if a['name'] == nome); nos = d['nodes']; pai = {f: i for i, n in enumerate(nos) for f in n.get('children', [])}; sk = d['skins'][0]; ibm = ac(sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1); out = []
    n = ac(an['samplers'][0]['input']).size - 1
    for k in range(n):
        T = {i: [np.array(x.get(c, p), float) for c, p in (('translation', [0, 0, 0]), ('rotation', [0, 0, 0, 1]), ('scale', [1, 1, 1]))] for i, x in enumerate(nos)}
        for c in an['channels']: T[c['target']['node']][('translation', 'rotation', 'scale').index(c['target']['path'])] = ac(an['samplers'][c['sampler']]['output'])[k].astype(float)
        def mundo(i):
            t, (x, y, z, w), e = T[i]; M = np.eye(4); M[:3, :3] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) * e; M[:3, 3] = t
            return mundo(pai[i]) @ M if i in pai else M
        J = np.stack([mundo(j) for j in sk['joints']]) @ ibm; q = {}
        for x in nos:
            if 'mesh' in x: at = d['meshes'][x['mesh']]['primitives'][0]['attributes']; v = np.c_[ac(at['POSITION']), np.ones(ac(at['POSITION']).shape[0])]; ju = ac(at['JOINTS_0'])[:, 0]; q[x['name']] = np.einsum('nij,nj->ni', J[ju], v)[:, :3]; q[x['name'] + ':osso'] = ju
        q['ossos'] = {nos[j]['name']: i for i, j in enumerate(sk['joints'])}; out.append(q)
    return out


def gestos():
    d, ac = ler(os.path.join(ARTE, 'personagem.glb')); dur = {a['name']: len(ac(a['samplers'][0]['input'])) - 1 for a in d['animations']}; print('\n== personagem, acoes', dur)
    for n, k in dict(parado=24, andar=8, cavar=6, plantar=5, regar=6, colher=6, comemorar=10).items():
        if dur.get(n) != k: erro('animacao', n, dur.get(n), 'poses, esperava', k)
    if any(s['interpolation'] != 'STEP' for a in d['animations'] for s in a['samplers']): erro('animacao sem degrau')
    f = lambda p: '(lado %+.2f, frente %.2f, altura %.2f)' % (p[0], p[2], p[1]); ruim = lambda ok, *a: ok or erro(*a)
    p = poses('cavar'); v = [q['Enxada'] for q in p]; b = v[2][v[2][:, 1] < v[2][:, 1].min() + .05].mean(0); print('  cavar, pose 2: lamina', f(b), '| alturas mais baixas', [round(float(x[:, 1].min()), 2) for x in v])
    ruim(abs(b[2] - .7) < .1 and abs(b[0]) < .1 and -.08 < b[1] < .06, 'cavar: a enxada nao bate no alvo', f(b)); ruim(min(x[:, 1].min() for i, x in enumerate(v) if i not in (2, 3)) > .1, 'cavar: enxada encosta fora da hora')
    mao = lambda q, l: q['Corpo'][(q['Corpo:osso'] == q['ossos']['antebraco_' + l])]
    p = poses('plantar'); a = [mao(q, 'D') for q in p]; b = a[2][a[2][:, 1] < a[2][:, 1].min() + .04].mean(0); print('  plantar, pose 2: mao', f(b)); ruim(abs(b[2] - .7) < .12 and abs(b[0]) < .12 and -.05 < b[1] < .12, 'plantar: a mao nao chega no chao', f(b))
    p = poses('regar'); no = next(x for x in d['nodes'] if x['name'] == 'Regador'); crivo = ac(d['meshes'][no['mesh']]['primitives'][0]['attributes']['COLOR_0'])[:, 3] < .75; b = [q['Regador'][crivo].mean(0) for q in p]; print('  regar, bico:', *(f'{i} {f(x)}' for i, x in enumerate(b))); ruim(all(abs(x[2] - .55) < .15 and abs(x[1] - .95) < .12 and abs(x[0]) < .2 for x in b[2:5]), 'regar: bico fora do lugar')
    p = poses('colher'); m = [(mao(q, 'E')[:, 1].max(), mao(q, 'D')[:, 1].max(), q['Corpo'][:, 1].max()) for q in p]; print('  colher, altura das maos e do chapeu:', *('%.2f/%.2f' % (min(x[:2]), x[2]) for x in m)); ruim(m[2][0] > m[1][0] + .3, 'colher: nao puxa na pose 2'); ruim(min(m[4][:2]) > 1.5 and min(m[5][:2]) > 1.5, 'colher: maos baixas no fim')
    for n in ('cavar', 'plantar', 'regar', 'colher', 'comemorar'):
        for i, q in enumerate(poses(n)):
            z = q['Corpo'][:, 1].min()
            if z < -.03: erro(n, 'pose', i, 'enterrado', round(float(z), 3))


def crus():
    for nome, esp in ESPERA.items():
        d, ac = ler(os.path.join(ARTE, nome + '.glb')); tem = {}; print(f'\n== {nome}.glb  {os.path.getsize(os.path.join(ARTE, nome + ".glb")) / 1024:.0f} KB, imagens embutidas: {len(d.get("images", []))}')
        for no in d['nodes']:
            if 'mesh' not in no: continue
            pr = d['meshes'][no['mesh']]['primitives']; n = no['name']; tem[n] = 1
            if len(pr) != 1: erro(nome, n, 'superficies', len(pr))
            at = pr[0]['attributes']; falta = {'POSITION', 'NORMAL', 'TANGENT', 'TEXCOORD_0', 'COLOR_0'} - set(at)
            if falta: erro(nome, n, 'sem', falta); continue
            p, nn, tg, uv, c = (ac(at[k]) for k in ('POSITION', 'NORMAL', 'TANGENT', 'TEXCOORD_0', 'COLOR_0')); i = ac(pr[0]['indices']).reshape(-1, 3)
            t = len(i); al = sorted({round(float(x), 2) for x in c[:, 3]}); lim = esp.get(n)
            if lim is None: erro(nome, 'no inesperado', n); continue
            if t > lim: erro(nome, n, t, '>', lim)
            if not set(al) <= ALFA.get(n, {0., .5, 1.}): erro(nome, n, 'alfa', al)
            for r, x in (('normal', nn), ('tangente', tg[:, :3])):
                if abs(np.linalg.norm(x, axis=1) - 1).max() > .01: erro(nome, n, r, 'nao unitaria')
            if abs((nn * tg[:, :3]).sum(1)).max() > .02: erro(nome, n, 'tangente torta')
            # escala da UV: area no espaco / area na textura (cubo: entre 1 e 1.75 onde a pose nao esticou)
            a3 = np.linalg.norm(np.cross(p[i[:, 1]] - p[i[:, 0]], p[i[:, 2]] - p[i[:, 0]]), axis=1).sum(); q = uv[i]; e, f = q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]; a2 = abs(e[:, 0] * f[:, 1] - e[:, 1] * f[:, 0]).sum()
            print(f'  {n:17s} {t:5d}/{lim:<5d} tri {len(p):5d} vert  sup 1  alfa {al}  y {p[:, 1].min():+.3f}..{p[:, 1].max():.2f}  area/uv {a3 / a2:.2f}  cor {c[:, :3].min():.3f}..{c[:, :3].max():.2f}')
            MALHAS[n] = t, p.min(0), p.max(0)
            if p[:, 1].min() < -.06 and n not in SOLTAS: erro(nome, n, 'abaixo do chao', p[:, 1].min())
        if set(esp) - set(tem): erro(nome, 'faltam nos', set(esp) - set(tem))
        if nome == 'fazenda':       # semente, broto e planta sao postos a 0,10 m: o meio da terra tem que estar ali
            for n in ('Terra', 'Terra_molhada'):
                p = ac(next(m for m in d['meshes'] if m['name'] == n)['primitives'][0]['attributes']['POSITION']); h = p[(abs(p[:, 0]) < .3) & (abs(p[:, 2]) < .06), 1]; print(f'  {n}: meio a {h.mean():.3f} m'); abs(h.mean() - .1) < .012 or erro(n, 'meio fora de altura', h)
            for n in ('Colhido_repolho', 'Colhido_milho', 'Colhido_abobora'): abs(MALHAS[n][1] + MALHAS[n][2]).max() < .02 or erro(n, 'fora do centro')
        if nome == 'personagem':
            tot = sum(len(ac(m['primitives'][0]['indices'])) // 3 for m in d['meshes']); print('  total', tot, '/ 9000'); tot <= 9000 or erro('personagem', tot)
    j = json.load(open(os.path.join(ARTE, 'cenario.json'))); q = {}
    for i in j['instancias']: q[i['peca']] = q.get(i['peca'], 0) + 1
    ruim = set(q) - set(CEN); ruim and erro('json', ruim); print('\n== cenario.json', len(j['instancias']), q, 'personagem', j['personagem'], 'vaca', j['vaca'])


# ------------------------------------------------------------------ mapa jogavel
def mapa():
    j = json.load(open(os.path.join(ARTE, 'fazenda.json'))); I = j['instancias']; q = {}; ruim = lambda ok, *a: ok or erro('mapa:', *a)
    for i in I: q[i['peca']] = q.get(i['peca'], 0) + 1
    print('\n== fazenda.json', len(I), q, 'personagem', j['personagem'], 'vaca', j['vaca']); falta = set(q) - set(CEN) - set(FAZ); ruim(not falta, 'peca que nao existe', falta)
    if falta: return
    um = lambda n: next(((i['x'], i['z']) for i in I if i['peca'] == n), (99, 99)); perto = lambda a, b, d: np.hypot(a[0] - b[0], a[1] - b[1]) <= d
    ruim(um('Casa') == (-6, -5.5), 'Casa fora do lugar'); ruim(um('Caixote') == (-2, -3.5), 'Caixote fora do lugar'); ruim(perto(um('Lago'), (11, 8), 1), 'Lago longe'); ruim(perto(j['vaca'], (-10, 2), 1), 'Vaca longe'); ruim(j['personagem'] == [-1, -1], 'personagem')
    la = [(i['x'], i['z']) for i in I if i['peca'] == 'Lampiao']; ruim(len(la) == 3, len(la), 'lampioes'); [ruim(any(perto(x, p, 2) for x in la), 'sem lampiao perto de', p) for p in ((-6, -3.9), (-2, -3.5), (9, 0))]
    ruim(not any(i['peca'] in ('Flor_branca', 'Flor_rosa', 'Flor_amarela') for i in I), 'flor pesada')
    B = []
    for i in I:
        if i['peca'] not in BARRA: continue
        c, s = np.cos(i['giro']), np.sin(i['giro']); mx, mz = np.array(BARRA[i['peca']]) * i['escala']; d = .6 * i['escala'] if i['peca'] == 'Cerca' else 0       # a origem da cerca e na ponta
        B.append((i['peca'], i['x'] + d * c, i['z'] - d * s, abs(c) * mx + abs(s) * mz, abs(s) * mx + abs(c) * mz, c, s, mx, mz))
    for nome, (x0, x1, z0, z1), livre in (('roca', (0, 9, -2, 5), None), ('maquinas', (1, 11, -8, -3), None), ('entrada leste', (11, 21, -2, 3), {'Lampiao'}), ('entrada sul', (-3, 3, 5, 16), {'Lampiao'})):
        d = [b[0] for b in B if x0 < b[1] + b[3] and b[1] - b[3] < x1 and z0 < b[2] + b[4] and b[2] - b[4] < z1 and b[0] not in (livre or ())]; print(f'  {nome}: {"livre" if not d else d}'); ruim(not d, nome, 'com', d)
    # nada alto na frente da roca: uma copa de altura h tapa h/tan(43) para tras
    alto = [(i['peca'], i['x'], i['z']) for i in I if i['peca'] in BARRA and i['peca'] != 'Lampiao' for h in [MALHAS[i['peca']][2][1] * i['escala']] if h > .9 and -1.5 < i['x'] < 10.5 and 5 < i['z'] < 5 + h * 1.07 + .5]; ruim(not alto, 'tapa a roca', alto)
    # da para andar: enche o mapa a partir do personagem, com 30 cm de folga
    P = .1; X, Z = np.meshgrid(np.arange(-16, 16, P) + P / 2, np.arange(-12, 12, P) + P / 2); cheio = np.zeros(X.shape, bool)
    for _, x, z, _, _, c, s, mx, mz in B: dx, dz = X - x, Z - z; cheio |= (abs(dx * c - dz * s) < mx + .3) & (abs(dx * s + dz * c) < mz + .3)
    pos = lambda x, z: (min(239, int((z + 12) / P)), min(319, int((x + 16) / P))); vai = np.zeros_like(cheio); vai[pos(*j['personagem'])] = True
    while True:
        n = vai.copy(); n[1:] |= vai[:-1]; n[:-1] |= vai[1:]; n[:, 1:] |= vai[:, :-1]; n[:, :-1] |= vai[:, 1:]; n &= ~cheio
        if (n == vai).all(): break
        vai = n
    for nome, p in dict(porta=(-6.1, -3.5), caixote=(-2, -2.5), vaca=(j['vaca'][0] + 1.4, j['vaca'][1]), lago=(9, 6.2), leste=(15.8, .5), sul=(0, 11.8), maquinas=(6, -6)).items(): ruim(vai[pos(*p)], 'nao da para chegar em', nome)
    print(f'  da para andar em {vai.sum() / (~cheio).sum():.0%} do que e livre')
    # peso do que a camera ve, alvo por alvo (sem gente, bicho e chao)
    t = np.array([MALHAS[i['peca']][0] for i in I]); c = np.array([[i['x'], (MALHAS[i['peca']][1][1] + MALHAS[i['peca']][2][1]) / 2 * i['escala'], i['z']] for i in I]); r = np.array([np.linalg.norm(np.array(MALHAS[i['peca']][2]) - MALHAS[i['peca']][1]) / 2 * i['escala'] for i in I]); a = np.radians(43); pior = (0, 0, 0)
    k = [n for n, i in enumerate(I) if i['peca'] == 'Caminho_fazenda']; c[k] = [-1, 0, 4]
    fr, ci, la_ = np.array([0, -np.sin(a), -np.cos(a)]), np.array([0, np.cos(a), -np.sin(a)]), np.array([1, 0, 0]); th, tv = 7.9 / 30, 7.9 / 30 / (16 / 9)      # 16:9 e o pior caso: ve mais para cima e para baixo
    for z in np.arange(-13, 11.1, 1):
        for x in np.arange(-13, 13.1, 1):
            d = c - (np.array([x, .5, z]) - fr * 30); f = d @ fr; v = (abs(d @ la_) < f * th + r * 1.04) & (abs(d @ ci) < f * tv + r * 1.04); n = int(t[v].sum()); pior = max(pior, (n, float(x), float(z)))
    print(f'  janela mais pesada: {pior[0]} triangulos com a camera em x={pior[1]:.0f} z={pior[2]:.0f}'); ruim(pior[0] <= 140000, 'janela pesada', pior)


GD = '''extends SceneTree
func _init():
	for nome in ["farelo", "torrao", "vaca", "cenario", "personagem", "fazenda"]:
		var c = load("res://%s.glb" % nome)
		if c == null: print("ERRO nao abriu ", nome); continue
		var r = c.instantiate(); root.add_child(r); print("## ", nome); olhar(r, r)
	quit()
func olhar(n, r):
	if n is MeshInstance3D:
		var a = n.mesh.surface_get_arrays(0); var al = {}
		for k in a[Mesh.ARRAY_COLOR]: al[snappedf(k.a, 0.01)] = 1
		var ks = al.keys(); ks.sort()
		print("malha ", r.get_path_to(n), " sup=", n.mesh.get_surface_count(), " tri=", a[Mesh.ARRAY_INDEX].size() / 3, " alfa=", ks, " uv=", a[Mesh.ARRAY_TEX_UV] != null, " tan=", a[Mesh.ARRAY_TANGENT] != null, " mat=", n.mesh.surface_get_material(0).resource_name, " pele=", n.skin != null, " aabb=", n.get_aabb())
	if n is Skeleton3D:
		var b = []
		for i in n.get_bone_count(): b.append(n.get_bone_name(i))
		print("esqueleto ", r.get_path_to(n), " ossos=", b)
	if n is AnimationPlayer:
		for x in n.get_animation_list():
			var an = n.get_animation(x); var modo = {}; var ch = {}
			for i in an.get_track_count():
				modo[an.track_get_interpolation_type(i)] = modo.get(an.track_get_interpolation_type(i), 0) + 1
				ch[an.track_get_key_count(i)] = ch.get(an.track_get_key_count(i), 0) + 1
			print("animacao ", x, " dur=", an.length, " trilhas=", an.get_track_count(), " interpolacao{0=degrau,1=linear}=", modo, " chaves{qtd:trilhas}=", ch, " laco=", an.loop_mode, " no=", r.get_path_to(n))
	for f in n.get_children(): olhar(f, r)
'''


def godot():
    exe, pasta = op('--godot', shutil.which('godot') or ''), op('--pasta', '')
    if not exe or not pasta: print('\n(sem --godot/--pasta: pulei a conferencia na Godot)'); return
    os.makedirs(pasta, exist_ok=True); open(os.path.join(pasta, 'project.godot'), 'w').write('config_version=5\n[application]\nconfig/name="arte_teste"\n[rendering]\nrenderer/rendering_method="mobile"\n'); open(os.path.join(pasta, 'olhar.gd'), 'w').write(GD)
    for f in os.listdir(ARTE):
        if f.endswith(('.glb', '.png', '.json')): shutil.copy(os.path.join(ARTE, f), pasta)
    env = dict(os.environ, **{k: os.path.join(pasta, '.' + k.lower()) for k in ('XDG_DATA_HOME', 'XDG_CONFIG_HOME', 'XDG_CACHE_HOME')})
    r = subprocess.run([exe, '--headless', '--path', pasta, '--import'], env=env, capture_output=True, text=True, timeout=300); ruins = [l for l in (r.stdout + r.stderr).splitlines() if re.search('ERROR|WARNING', l)]; print('\n== importacao na Godot, avisos:', ruins or 'nenhum')
    r = subprocess.run([exe, '--headless', '--path', pasta, '--script', 'res://olhar.gd'], env=env, capture_output=True, text=True, timeout=120); s = r.stdout + r.stderr; print(s)
    for l in s.splitlines():
        if 'ERR' in l: erro('godot', l)
        if l.startswith('malha') and not ('sup=1 ' in l and 'uv=true' in l and 'tan=true' in l): erro('godot', l)
        if l.startswith('animacao') and 'interpolacao{0=degrau,1=linear}={ 0:' not in l: erro('godot', l)


crus(); mapa(); gestos(); godot(); print('\nRESULTADO:', 'tudo certo' if not ERROS else '%d problema(s)' % len(ERROS)); [print('  -', e) for e in ERROS]; sys.exit(bool(ERROS))
