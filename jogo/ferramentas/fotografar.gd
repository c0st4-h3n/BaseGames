extends Node
## Tira a foto de cada coisa do jogo para as telas: interface/fotos/<id>.png, com o material e a luz de verdade, fundo transparente.
## Uso (refaz tudo): xvfb-run -a godot --path jogo --rendering-method mobile res://ferramentas/fotografar.tscn
## So algumas: -- so=broa,moinho,casa_tatu     Depois: godot --headless --path jogo --import

const PASTA := "res://interface/fotos/"
const LADO := 192
const BUSTO := 256
const GRANDE := 4                               ## fotografa maior e reduz: sem serrilhado
## Como a foto entra no jogo: webp com perda (uns 15 KB) e com as copias menores, porque a mesma foto aparece com 140 e com 44 pontos.
const ENTRADA := """[remap]

importer="texture"
type="CompressedTexture2D"

[deps]

source_file="%s"

[params]

compress/mode=1
compress/lossy_quality=0.9
mipmaps/generate=true
process/fix_alpha_border=true
detect_3d/compress_to=0
"""
const FOLGA := 0.03                             ## borda vazia de cada lado
const CAMERA := deg_to_rad(30.0)
const VIRADO := -24.0                           ## graus: tres quartos, para dar volume
const DE_FRENTE := ["quadro_vaca", "quadro_fazenda", "relogio_cuco", "placa_madeira", "quadro_avisos", "banca", "bandeirinhas", "varal_luz", "cerca", "cerquinha_branca", "portao_flor", "arco_flor", "espantalho", "anao", "vaso_girassol"] ## chatos ou com cara: viram so um pouco
const GIRO := {"esteira": 40.0, "besta": -38.0, "esguicho": -40.0, "virote": 62.0, "farelo": -14.0, "torrao": -14.0, "casca": -14.0, "poeira": -14.0, "grandao": -10.0, "galinha": 34.0, "vaca": 38.0, "ovelha": 38.0,
	"curral": 14.0, "ovelheiro": 14.0, "enxada": 60.0, "regador": -62.0, "moeda": 0.0, "rede": -14.0, "caminho_pedra": 0.0, "caminho_terra": 0.0, "caminho_tijolo": 0.0, "caminho_madeira": 0.0, "caminho_flor": 0.0}
const DE_CIMA := {"caminho_pedra": 50.0, "caminho_terra": 50.0, "caminho_tijolo": 50.0, "caminho_madeira": 50.0, "caminho_flor": 50.0, "amarelinha": 52.0, "tapete_redondo": 45.0, "tapete_listrado": 45.0, "terra": 45.0, "pizza": 42.0, "mapinha": 55.0, "cupom": 40.0,
	"moeda": 10.0} ## os que sao baixos demais para 30 graus
const ROUPA := {"cabeca": 16.0, "tronco": 8.0, "pernas": 10.0, "pes": 24.0, "extra": 10.0} ## a roupa se ve quase de frente
const LASCA := {"camisa_xadrez": 14, "camiseta_listrada": 14} ## a gola delas so tem uns triangulos soltos, que a cabeca esconde: na foto vazia, pedaco ate este tamanho sai
const DE_LADO := {"moeda": -14.0, "enxada": 24.0}  ## tombado, para caber melhor no quadrado

const SEM_CURVA := ["caminho_terra", "caminho_pedra", "caminho_tijolo", "caminho_madeira", "caminho_flor", "amarelinha", "tapete_redondo", "tapete_listrado", "mapinha", "quadro_fazenda"] ## desenho fininho em cima de uma chapa: curvar engoliria o desenho
const BUSTOS := {"angola": [0.79, 0.41], "arara": [0.86, 0.44], "capivara": [0.84, 0.50], "jabuti": [0.68, 0.40], "lobo": [1.14, 0.53], "onca": [1.02, 0.50], "preguica": [0.76, 0.42],
	"quati": [0.79, 0.45], "sapo": [0.64, 0.45], "tamandua": [1.05, 0.50], "tatu": [0.74, 0.46], "tucano": [0.80, 0.43]} ## altura do meio e metade do lado, em metros

var _so: PackedStringArray = []
var _vp := SubViewport.new()
var _cam := Camera3D.new()
var _palco := Node3D.new()
var _ambiente := Ambiente.new()
var _feitas := 0
var _bytes := 0


func _ready() -> void:
	for x in OS.get_cmdline_user_args():
		if x.begins_with("so="):
			_so = x.trim_prefix("so=").split(",")
	get_viewport().disable_3d = true
	_vp.size = Vector2i.ONE * LADO * GRANDE
	_vp.own_world_3d = true
	_vp.transparent_bg = true
	_vp.msaa_3d = Viewport.MSAA_DISABLED          # quem alisa e a reducao: com MSAA a borda pega a cor do fundo e vira um halo
	_vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(_vp)
	_vp.add_child(_ambiente)
	_ambiente.montar(PackedVector3Array())
	_ambiente.brilho(false)
	_ambiente.desfoque(false)
	_ambiente.sol.directional_shadow_max_distance = 60.0
	_ambiente.sol.shadow_blur = 1.0
	_ambiente._mundo.background_mode = Environment.BG_CLEAR_COLOR
	_ambiente._mundo.tonemap_exposure = 1.12     # no papel creme, a mesma massa parece mais escura do que na grama
	Materiais.acender(0.5)                      # janela e lampiao com um pouco de luz, mesmo de dia
	_ambiente.ceu.hide()                        # petala nenhuma na foto
	_vp.add_child(_cam)
	_vp.add_child(_palco)
	_cam.near = 0.5
	_cam.far = 200.0
	_cam.current = true
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(PASTA))
	await _tudo()
	print("%d fotos, %d KB" % [_feitas, _bytes / 1024])
	get_tree().quit()


func _tudo() -> void:
	var a: Ajustes = load("res://dados/ajustes.tres")
	for id in a.itens():
		await _foto(id, [[a.itens()[id].peca, Transform3D.IDENTITY]])
	for c in a.cultivos:
		await _foto("semente_" + c.id, _saquinho(c))
	for c in a.construcoes:
		var cor := PecaInteira.cor(c.id)
		if c.id == "virote":
			await _foto(c.id, [["Virote_pedra", Transform3D.IDENTITY]])
			continue
		if c.id == "cerca":                     # uma so parece um poste: duas ja sao uma cerca
			var duas := []
			for x: float in [-0.5, 0.5]:
				for p: Array in PecaInteira.partes("cerca"):
					duas.append([p[0], (p[1] as Transform3D).translated(Vector3(x, 0, 0))])
			await _foto(c.id, duas)
			continue
		await _foto(c.id, PecaInteira.partes(c.id, 0, c.lado) + _dentro(c), cor)
	for x: Array in [["caixote", "Caixote"], ["laboratorio", "Laboratorio"],
			["galinha", "Galinha_0"], ["vaca", "Vaquinha_0"], ["ovelha", "Ovelha_0"]]:
		await _foto(x[0], [[x[1], Transform3D.IDENTITY]])
	# a moeda de perto pede um desenho no meio: um brotinho, como a do caixote
	var broto := _bolota(Color("b5720f").srgb_to_linear())
	await _foto("moeda", [["Moeda", Transform3D.IDENTITY], [broto, _folha(-0.05, 0.028, 0.95)], [broto, _folha(0.05, 0.028, -0.95)], [broto, _folha(0.0, -0.05, 0.0, Vector3(0.024, 0.09, 0.03))]])
	await _foto("terra", [["Terra", Transform3D.IDENTITY], ["Semente", Transform3D(Basis.IDENTITY, Vector3(0, 0.1, 0))]])
	await _foto("enxada", [["personagem:Enxada", Transform3D.IDENTITY]])
	await _foto("regador", [["personagem:Regador", Transform3D.IDENTITY]])
	for x: Array in [["farelo", "andar_0"], ["torrao", "andar_0"], ["casca", "andar_0"], ["poeira", "voar_0"], ["grandao", "andar_0"]]:
		await _foto(x[0], [["%s:%s" % x, Transform3D.IDENTITY]], Color.WHITE, Materiais.seca())
	var avesso := Materiais.fresca().duplicate() as ShaderMaterial # sem ninguem dentro se ve o avesso, que no jogo nao se desenha
	avesso.shader = Shader.new()
	avesso.shader.code = Materiais.fresca().shader.code.replace("cull_back", "cull_disabled")
	for r in a.roupas:                          # na cor de fabrica, sem ninguem dentro
		await _foto(r.id, [["roupas:Roupa_" + r.id, Transform3D.IDENTITY]], Color(Boneco.dados().roupas[r.id].natural), avesso, ROUPA[r.parte])
	for m in a.moradores:
		if ResourceLoader.exists("res://arte/moradores/%s.glb" % m.id):
			await _retrato(m.id)


## O bicho mora na foto da casa dele: e o que diferencia o curral do cercado da ovelha de longe.
func _dentro(c: Construcao) -> Array:
	var bicho: String = {"galinha": "Galinha_0", "vaca": "Vaquinha_0", "ovelha": "Ovelha_0"}.get(c.criacao, "")
	if bicho == "":
		return []
	var onde := PecaInteira._v((PecaInteira.pontos().get(c.peca, {}) as Dictionary).get("anda"))
	return [[bicho, Transform3D(Basis(Vector3.UP, 0.5), onde)]]


## O saquinho que a pessoa leva na mao, com a planta colhida saindo da boca.
func _saquinho(c: Cultivo) -> Array:
	var saco := _malha("personagem:Saquinho").get_aabb()
	var planta := _malha(c.colhido).get_aabb()
	var k := 0.62 / saco.size.y
	var g := 0.40 / maxf(planta.size.x, planta.size.y)
	return [["personagem:Saquinho", Transform3D(Basis.from_scale(Vector3.ONE * k), Vector3(saco.get_center().x, saco.position.y, saco.get_center().z) * -k)],
		[c.colhido, Transform3D(Basis(Vector3.UP, 0.3).scaled(Vector3.ONE * g), Vector3(0.13 - planta.get_center().x * g, -planta.position.y * g, 0.30 - planta.get_center().z * g))]]


## Uma bolinha de massa de uma cor so.
static func _bolota(cor: Color) -> Mesh:
	var a := SphereMesh.new().get_mesh_arrays()
	var n: int = (a[Mesh.ARRAY_VERTEX] as PackedVector3Array).size()
	var cores := PackedColorArray()
	cores.resize(n)
	cores.fill(cor)
	a[Mesh.ARRAY_COLOR] = cores
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	return m


func _folha(x: float, y: float, tomba: float, tamanho := Vector3(0.062, 0.11, 0.035)) -> Transform3D:
	var meio := Acervo.malha("Moeda").get_aabb()
	return Transform3D(Basis(Vector3.BACK, tomba).scaled_local(tamanho), Vector3(meio.get_center().x + x, meio.get_center().y + y, meio.end.z - 0.012))


func _quero(id: String) -> bool:
	return _so.is_empty() or id in _so


func _malha(nome: Variant) -> Mesh:
	if nome is Mesh:
		return nome
	if nome.contains(":"):
		var x: PackedStringArray = nome.split(":")
		return Materiais.malhas("res://arte/%s.glb" % x[0]).get(x[1])
	return Acervo.malha(nome) if Acervo.tem(nome) else null


## A malha do jogo tem poucos triangulos: na foto, grande, o contorno aparece quebrado. Aqui cada triangulo vira 16, curvados
## pelas normais (PN triangles), e a broa volta a ser redonda. So na foto: nao pesa nada no celular.
static func _arredondar(m: Mesh) -> Mesh:
	const N := 4
	var saida := ArrayMesh.new()
	for s in m.get_surface_count():
		var a := m.surface_get_arrays(s)
		var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
		var n: PackedVector3Array = a[Mesh.ARRAY_NORMAL]
		var cor: Variant = a[Mesh.ARRAY_COLOR]
		var uv: Variant = a[Mesh.ARRAY_TEX_UV]
		var uv2: Variant = a[Mesh.ARRAY_TEX_UV2]
		var tri: PackedInt32Array = a[Mesh.ARRAY_INDEX]
		# quina dividida: a posicao usa a media das normais, para nao abrir fresta; a luz usa a normal de cada lado
		var junta := {}
		for i in v.size():
			var k := v[i].snappedf(0.0005)
			junta[k] = (junta.get(k, Vector3.ZERO) as Vector3) + n[i]
		var liso := PackedVector3Array()
		for i in v.size():
			var j := (junta[v[i].snappedf(0.0005)] as Vector3).normalized()
			liso.append(j if j.dot(n[i]) > 0.35 else n[i])
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for t in range(0, tri.size(), 3):
			var i := [tri[t], tri[t + 1], tri[t + 2]]
			var p := [v[i[0]], v[i[1]], v[i[2]]]
			var q := [liso[i[0]], liso[i[1]], liso[i[2]]]
			var b := func(x: int, y: int) -> Vector3: # o ponto a um terco da aresta, no plano da normal de x
				return (2.0 * p[x] + p[y] - (p[y] - p[x]).dot(q[x]) * q[x]) / 3.0
			var e := [b.call(0, 1), b.call(1, 0), b.call(1, 2), b.call(2, 1), b.call(2, 0), b.call(0, 2)]
			var centro: Vector3 = (e[0] + e[1] + e[2] + e[3] + e[4] + e[5]) / 6.0
			centro += (centro - (p[0] + p[1] + p[2]) / 3.0) * 0.5
			var ponto := func(x: int, y: int) -> void:
				var w := Vector3(N - x - y, x, y) / N
				var pos: Vector3 = p[0] * w.x ** 3 + p[1] * w.y ** 3 + p[2] * w.z ** 3 + 3.0 * (e[0] * w.x * w.x * w.y + e[1] * w.x * w.y * w.y
					+ e[2] * w.y * w.y * w.z + e[3] * w.y * w.z * w.z + e[4] * w.z * w.z * w.x + e[5] * w.z * w.x * w.x) + 6.0 * centro * w.x * w.y * w.z
				if cor != null:
					st.set_color(cor[i[0]] * w.x + cor[i[1]] * w.y + cor[i[2]] * w.z)
				if uv != null:
					st.set_uv(uv[i[0]] * w.x + uv[i[1]] * w.y + uv[i[2]] * w.z)
				if uv2 != null and not (uv2 as PackedVector2Array).is_empty():
					st.set_uv2(uv2[i[0]] * w.x + uv2[i[1]] * w.y + uv2[i[2]] * w.z)
				st.set_normal((n[i[0]] * w.x + n[i[1]] * w.y + n[i[2]] * w.z).normalized())
				st.add_vertex(pos)
			for y in N:
				for x in N - y:
					ponto.call(x, y); ponto.call(x + 1, y); ponto.call(x, y + 1)
					if x + y < N - 1:
						ponto.call(x + 1, y); ponto.call(x + 1, y + 1); ponto.call(x, y + 1)
		if uv != null:
			st.generate_tangents()
		saida = st.commit(saida)
	return saida


## Tira os pedacos soltos de ate `maximo` triangulos.
static func _sem_lasca(m: Mesh, maximo: int) -> Mesh:
	var a := m.surface_get_arrays(0)
	var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
	var tri: PackedInt32Array = a[Mesh.ARRAY_INDEX]
	var de := {}                                # ponto -> pedaco
	var pedacos := {}                           # pedaco -> triangulos
	for t in range(0, tri.size(), 3):
		var meus := [t]
		var pontos := [v[tri[t]].snappedf(0.001), v[tri[t + 1]].snappedf(0.001), v[tri[t + 2]].snappedf(0.001)]
		for p: Vector3 in pontos:
			if de.has(p) and pedacos.has(de[p]):
				meus += pedacos[de[p]]
				pedacos.erase(de[p])
		pedacos[t] = meus
		for u: int in meus:
			for k in 3:
				de[v[tri[u + k]].snappedf(0.001)] = t
	var fica := PackedInt32Array()
	for p: Array in pedacos.values():
		if p.size() > maximo:
			for t: int in p:
				fica.append_array(tri.slice(t, t + 3))
	a[Mesh.ARRAY_INDEX] = fica
	var r := ArrayMesh.new()
	r.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	return r


func _foto(id: String, partes: Array, cor := Color.WHITE, material: Material = Materiais.fresca(), de_cima := rad_to_deg(CAMERA)) -> void:
	if not _quero(id):
		return
	for f in _palco.get_children():
		f.free()
	var caixa := AABB()
	for x: Array in partes:
		var m := _malha(x[0])
		if m == null:
			print("falta a malha %s (%s)" % [x[0], id])
			return
		if LASCA.has(id):
			m = _sem_lasca(m, LASCA[id])
		var no := MeshInstance3D.new()
		no.mesh = m if str(x[0]).begins_with("Casa_") or id in SEM_CURVA else _arredondar(m)
		no.transform = x[1]
		no.material_override = material
		no.set_instance_shader_parameter(&"tom", cor)
		_palco.add_child(no)
		var c := no.transform * m.get_aabb()
		caixa = c if caixa.size == Vector3.ZERO else caixa.merge(c)
	var giro: float = GIRO.get(id, -9.0 if id in DE_FRENTE else VIRADO)
	if (Boneco.dados().roupas.get(id, {}) as Dictionary).get("foto", "") == "costas": # mochila, capa e asa
		giro += 180.0
	_palco.transform = Transform3D(Basis(Vector3.BACK, deg_to_rad(DE_LADO.get(id, 0.0))) * Basis(Vector3.UP, deg_to_rad(giro)), Vector3.ZERO)
	await _clicar(id, _palco.transform * caixa.get_center(), caixa.size.length() * 0.5, deg_to_rad(DE_CIMA.get(id, de_cima)), LADO)


## Busto do vizinho: a cabeca e os ombros, sorrindo, um pouco de lado.
func _retrato(id: String) -> void:
	if not _quero(id):
		return
	for f in _palco.get_children():
		f.free()
	var corpo: Node3D = (load("res://arte/moradores/%s.glb" % id) as PackedScene).instantiate()
	_palco.transform = Transform3D(Basis(Vector3.UP, deg_to_rad(16.0)), Vector3.ZERO)
	_palco.add_child(corpo)
	var toca: AnimationPlayer = corpo.find_children("*", "AnimationPlayer", true, false)[0]
	toca.play(&"parado")
	toca.seek(0.0, true)
	await get_tree().process_frame
	for m: MeshInstance3D in corpo.find_children("*", "MeshInstance3D", true, false):
		if String(m.name) in ["Corpo", "Olhos_abertos", "Boca_sorriso"]:
			var no := MeshInstance3D.new()      # a pose vira malha parada, para poder arredondar
			no.mesh = _arredondar(m.bake_mesh_from_current_skeleton_pose())
			no.material_override = Materiais.fresca()
			_palco.add_child(no)
			no.global_transform = m.global_transform
	corpo.hide()
	var q: Array = BUSTOS.get(id, [0.8, 0.46])
	await _clicar(id, Vector3(0, q[0], 0), q[1], deg_to_rad(8.0), BUSTO, true)


## Enquadra, espera o quadro sair e grava. `corta` mantem o enquadramento (retrato); sem ele, recorta no que aparece.
func _clicar(id: String, meio: Vector3, raio: float, incl: float, lado: int, corta := false) -> void:
	var longe := maxf(raio * 9.0, 2.0)
	_cam.position = meio + Vector3(0, sin(incl), cos(incl)) * longe
	_cam.rotation = Vector3(-incl, 0, 0)
	_cam.fov = rad_to_deg(2.0 * atan(raio * 1.06 / longe))
	_vp.size = Vector2i.ONE * lado * GRANDE
	for i in 2:
		await RenderingServer.frame_post_draw
	var img := _vp.get_texture().get_image()
	img.convert(Image.FORMAT_RGBA8)
	if not corta:
		var r := img.get_used_rect()
		var maior := maxi(r.size.x, r.size.y)
		var quadro := ceili(maior / (1.0 - 2.0 * FOLGA))
		var folha := Image.create_empty(quadro, quadro, false, Image.FORMAT_RGBA8)
		folha.blit_rect(img, r, (Vector2i.ONE * quadro - r.size) / 2)
		img = folha
	img.premultiply_alpha()                     # reduz sem trazer a cor do fundo para a borda
	img.resize(lado, lado, Image.INTERPOLATE_LANCZOS)
	_despremultiplicar(img)
	var caminho := PASTA + id + ".png"
	img.save_png(caminho)
	if not FileAccess.file_exists(caminho + ".import"):
		FileAccess.open(caminho + ".import", FileAccess.WRITE).store_string(ENTRADA % caminho)
	_feitas += 1
	_bytes += FileAccess.get_file_as_bytes(caminho).size()


static func _despremultiplicar(img: Image) -> void:
	var d := img.get_data()
	for i in range(0, d.size(), 4):
		var a := d[i + 3]
		if a == 0 or a == 255:
			continue
		for k in 3:
			d[i + k] = mini(255, d[i + k] * 255 / a)
	img.set_data(img.get_width(), img.get_height(), false, Image.FORMAT_RGBA8, d)
