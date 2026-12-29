extends SceneTree
## Folha de poses dos moradores na Godot, com a luz, a massa e a camera do jogo.
## Uso: godot --path jogo --rendering-method mobile --resolution 1800x900 -s <este arquivo> -- saida=/tmp/a.png bicho=tatu anim=andar
##   bicho=a,b                           varios bichos, uma linha para cada
##   anim=a,b,c (uma linha por animacao)  poses=0,3,6  passo=2 (de quantas em quantas)  quantas=7 (espalhadas)  colunas=8  giro=-25  incl=43  largura=12  celula=1.5  oficio=1  noite=1
##   avesso=1                            buraco na malha aparece em rosa
##   grupo=1 [so=capivara,tatu]           todos lado a lado, com o personagem no fim

const GRAMA := Color("8cc465")
var a := {}
var ambiente: Ambiente
var fichas := {}


func _initialize() -> void:
	for x in OS.get_cmdline_user_args():
		var kv := x.split("=")
		a[kv[0]] = kv[1] if kv.size() > 1 else "1"
	_montar.call_deferred()


func _montar() -> void:
	fichas = JSON.parse_string(FileAccess.get_file_as_string("res://arte/moradores/moradores.json"))
	ambiente = Ambiente.new()
	root.add_child(ambiente)
	ambiente.montar(PackedVector3Array())
	ambiente.desfoque(false)
	ambiente.noite = float(a.get("noite", "0"))
	var chao := MeshInstance3D.new()
	var plano := PlaneMesh.new()
	plano.size = Vector2(120, 120)
	chao.mesh = plano
	var m := StandardMaterial3D.new()
	m.albedo_color = GRAMA
	m.roughness = 0.9
	chao.material_override = m
	root.add_child(chao)
	var incl := deg_to_rad(float(a.get("incl", "43")))
	var cel := float(a.get("celula", "1.55"))
	var meio := Vector2.ZERO
	if a.has("vistas"):
		meio = _vistas(cel, incl)
	elif a.has("grupo"):
		meio = _grupo(cel)
	else:
		meio = _poses(cel, incl)
	ambiente._levar(meio, float(a.get("largura", "12")), incl, -1.0, 1.0)
	if not a.has("grupo") or a.has("orto"):      # folha de estudo: sem perspectiva, todos do mesmo tamanho
		ambiente.camera.projection = Camera3D.PROJECTION_ORTHOGONAL
		ambiente.camera.size = float(a.get("largura", "12"))
	ambiente.camera.near = 1.0
	ambiente.camera.far = 90.0
	ambiente.camera.make_current()
	for i in 4:
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(a.saida)
	print("folha ", a.saida)
	quit()


func _abrir(caminho: String) -> Node3D:
	var doc := GLTFDocument.new()
	var est := GLTFState.new()
	doc.append_from_file(ProjectSettings.globalize_path(caminho), est)
	var n: Node3D = doc.generate_scene(est, 12.0, false, false)
	root.add_child(n)
	for x: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
		x.material_override = _avesso() if a.has("avesso") else Materiais.fresca()
	return n


## avesso=1: pinta de rosa o lado de dentro da massa. Rosa a vista e buraco (conferir_moradores.py conta os pontos).
func _avesso() -> ShaderMaterial:
	var s := Shader.new()
	s.code = "shader_type spatial; render_mode cull_disabled, unshaded; void fragment() { ALBEDO = FRONT_FACING ? vec3(0.2) : vec3(1.0, 0.0, 1.0); }"
	var m := ShaderMaterial.new()
	m.shader = s
	return m


func _por(id: String, anim: String, pose: int, onde: Vector3, giro: float) -> Node3D:
	var n := _abrir("res://arte/personagem.glb" if id == "personagem" else "res://arte/moradores/%s.glb" % id)
	n.position = onde
	n.rotation.y = deg_to_rad(giro)
	var p: AnimationPlayer = n.find_children("*", "AnimationPlayer", true, false)[0]
	p.play(anim)
	p.seek((pose + 0.5) / 12.0, true)
	p.pause()
	var olho := false
	var boca := false
	if fichas.has(id) and (fichas[id].rosto as Dictionary).has(anim):
		olho = fichas[id].rosto[anim].olhos[pose] == "1"
		boca = fichas[id].rosto[anim].boca[pose] == "1"
	if a.has("boca"): boca = a.boca == "1"
	if a.has("olho"): olho = a.olho == "1"
	var ve := {Olhos_abertos = not olho, Olhos_fechados = olho, Boca_sorriso = not boca, Boca_aberta = boca, Oficio = anim == "trabalhar" or a.has("oficio"), Enxada = false, Regador = false, Saquinho = false}
	for x: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
		if ve.has(String(x.name)):
			x.visible = ve[String(x.name)]
	return n


func _letra(t: String, onde: Vector3) -> void:
	var l := Label3D.new()
	l.text = t
	l.font_size = 40
	l.pixel_size = 0.0032
	l.modulate = Color(0.1, 0.1, 0.1)
	l.outline_size = 0
	l.no_depth_test = true
	l.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	l.position = onde
	root.add_child(l)


func _poses(cel: float, incl: float) -> Vector2:
	var x := 0
	var z := 0
	var col := int(a.get("colunas", "8"))
	var alto := cel * 1.05 / sin(incl) if incl > 0.6 else cel * 1.9
	var lin := 0
	var primeira := true
	var linhas: Array[PackedStringArray] = []       # bicho=a,b anim=x,y: uma linha para cada par
	for id in String(a.bicho).split(","):
		for anim in String(a.get("anim", "parado")).split(","):
			linhas.append(PackedStringArray([id, anim]))
	for linha in linhas:
		var id := linha[0]
		var anim := linha[1]
		if not primeira and x > 0:
			x = 0
			z += 1
		primeira = false
		var quais: Array[int] = []
		if a.has("poses"):
			for k in String(a.poses).split(","):
				quais.append(int(k))
		else:
			var n := int(fichas[id].poses[anim]) if fichas.has(id) else int(a.get("n", "8"))
			if a.has("quantas"):
				for k in int(a.quantas):
					quais.append(k * n / int(a.quantas))
			else:
				for k in range(0, n, int(a.get("passo", "1"))):
					quais.append(k)
		for k in quais:
			var onde := Vector3(x * cel, 0, z * alto)
			_por(id, anim, k, onde, float(a.get("giro", "-25")))
			_letra("%s %d" % [anim, k] if id == String(a.bicho) else "%s %s %d" % [id, anim, k], onde + Vector3(0, 0.02, cel * 0.36))
			lin = maxi(lin, z)
			x += 1
			if x >= col:
				x = 0
				z += 1
	return Vector2((col - 1) * cel / 2.0, lin * alto / 2.0 - 0.1)


## Cada bicho visto de varios lados: vistas=0,45,90,180 so=capivara,tatu
func _vistas(cel: float, incl: float) -> Vector2:
	var quem := String(a.so).split(",")
	var g := String(a.vistas).split(",")
	var alto := cel * 1.05 / sin(incl) if incl > 0.6 else cel * 1.9
	for i in quem.size():
		for j in g.size():
			_por(quem[i], a.get("anim", "parado"), int(a.get("pose", "0")), Vector3(j * cel, 0, i * alto), float(g[j]))
	return Vector2((g.size() - 1) * cel / 2.0, (quem.size() - 1) * alto / 2.0 - 0.1)


func _grupo(cel: float) -> Vector2:
	var quem := String(a.get("so", ",".join(fichas.keys()) + ",personagem")).split(",")
	var col := int(a.get("colunas", "13"))
	for i in quem.size():
		var onde := Vector3((i % col) * cel, 0, floorf(i / float(col)) * cel * 1.5)
		_por(quem[i], a.get("anim", "parado"), int(a.get("pose", "0")), onde, float(a.get("giro", "0")))
	return Vector2((mini(col, quem.size()) - 1) * cel / 2.0, ceilf(quem.size() / float(col) - 1.0) * cel * 0.75 - 0.2)
