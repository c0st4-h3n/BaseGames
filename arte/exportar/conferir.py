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
              vaca={f'parada_{i}': 5000 for i in range(8)}, cenario=CEN, personagem={n: 9000 for n in ('Corpo', 'Olhos_abertos', 'Olhos_fechados', 'Boca_sorriso', 'Boca_aberta', 'Enxada')})
ERROS = []


def erro(*a): ERROS.append(' '.join(map(str, a))); return 'ERRO'


def ler(arq):
    b = open(arq, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; d = json.loads(b[20:20 + n]); bi = b[28 + n:]
    T = {5120: 'i1', 5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; K = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)
    def ac(i):
        a = d['accessors'][i]; v = d['bufferViews'][a['bufferView']]; x = np.frombuffer(bi, T[a['componentType']], a['count'] * K[a['type']], v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(a['count'], -1)
        return x / np.iinfo(x.dtype).max if a.get('normalized') else x
    return d, ac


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
            if not set(al) <= {0., .5, 1.}: erro(nome, n, 'alfa', al)
            for r, x in (('normal', nn), ('tangente', tg[:, :3])):
                if abs(np.linalg.norm(x, axis=1) - 1).max() > .01: erro(nome, n, r, 'nao unitaria')
            if abs((nn * tg[:, :3]).sum(1)).max() > .02: erro(nome, n, 'tangente torta')
            # escala da UV: area no espaco / area na textura (cubo: entre 1 e 1.75 onde a pose nao esticou)
            a3 = np.linalg.norm(np.cross(p[i[:, 1]] - p[i[:, 0]], p[i[:, 2]] - p[i[:, 0]]), axis=1).sum(); q = uv[i]; e, f = q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]; a2 = abs(e[:, 0] * f[:, 1] - e[:, 1] * f[:, 0]).sum()
            print(f'  {n:17s} {t:5d}/{lim:<5d} tri {len(p):5d} vert  sup 1  alfa {al}  y {p[:, 1].min():+.3f}..{p[:, 1].max():.2f}  area/uv {a3 / a2:.2f}  cor {c[:, :3].min():.3f}..{c[:, :3].max():.2f}')
            if p[:, 1].min() < -.06 : erro(nome, n, 'abaixo do chao', p[:, 1].min())
        if set(esp) - set(tem): erro(nome, 'faltam nos', set(esp) - set(tem))
        if nome == 'personagem':
            tot = sum(len(ac(m['primitives'][0]['indices'])) // 3 for m in d['meshes']); print('  total', tot, '/ 9000'); tot <= 9000 or erro('personagem', tot)
    j = json.load(open(os.path.join(ARTE, 'cenario.json'))); q = {}
    for i in j['instancias']: q[i['peca']] = q.get(i['peca'], 0) + 1
    ruim = set(q) - set(CEN); ruim and erro('json', ruim); print('\n== cenario.json', len(j['instancias']), q, 'personagem', j['personagem'], 'vaca', j['vaca'])


GD = '''extends SceneTree
func _init():
	for nome in ["farelo", "torrao", "vaca", "cenario", "personagem"]:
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


crus(); godot(); print('\nRESULTADO:', 'tudo certo' if not ERROS else '%d problema(s)' % len(ERROS)); [print('  -', e) for e in ERROS]; sys.exit(bool(ERROS))
