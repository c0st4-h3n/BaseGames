extends Node3D
## Poe pecas soltas lado a lado, no material do jogo, para olhar de perto. So para conferencia.
## godot --path jogo res://testes/foto_pecas.tscn -- saida=/tmp/a.png pecas=Moinho,Forno passo=1.2 colunas=8
## Somadas no mesmo lugar: pecas=Casa_vaca+Casa_vaca_mais_1,Leiteria+Leiteria_batedeira@0.7;0.6;0.2      (@ = onde encaixa)
## glb=/tmp/casas.glb,/tmp/trabalho.glb    olha arquivo recem gerado, sem importar        cor=1    parede na cor de fabrica (ou cor=#e8a0a0)
## gente=angola,tatu                       vizinhos nos lugares de trabalhar de trabalho.json (lugares=/tmp/trabalho.json); com | troca de vizinho a cada peca
## moradores=/tmp/moradores                de que pasta vem os vizinhos, sem importar        roupa=#3f9a8a|#6d84c9    a cor da roupa deles
## noite=1  incl=43  giro=30  alto=0.5     alto = altura para onde a camera olha

var _novas := {}


func _ready() -> void:
	var a := {}
	for x in OS.get_cmdline_user_args():
		a[x.get_slice("=", 0)] = x.get_slice("=", 1)
	for c: String in (a.get("glb", "") as String).split(",", false):
		_abrir(c)
	var amb := Ambiente.new()
	add_child(amb)
	amb.montar(PackedVector3Array())
	amb.noite = float(a.get("noite", 0))
	Materiais.acender(amb.noite)
	var passo := float(a.get("passo", 1.5))
	var fundo := float(a.get("fundo", passo * 1.3))
	var colunas := int(a.get("colunas", 8))
	var casas: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(a.get("casas", "res://arte/casas.json"))).casas
	var trabalho: Variant = JSON.parse_string(FileAccess.get_file_as_string(a.lugares)) if a.has("lugares") else null
	var gira := Basis(Vector3.UP, deg_to_rad(float(a.get("giro", 0))))
	var k := 0
	for soma: String in a.pecas.split(","):
		var canto := Vector3(k % colunas * passo, 0, k / colunas * fundo)
		for x: String in soma.split("+"):
			var p := x.get_slice("@", 0)
			var no := MeshInstance3D.new()
			no.mesh = _novas[p] if _novas.has(p) else Acervo.malha(p)
			no.material_override = Materiais.fresca()
			var onde := Vector3.ZERO
			if "@" in x:
				var n := x.get_slice("@", 1).split_floats(";")
				onde = Vector3(n[0], n[1], n[2])
			no.transform = Transform3D(gira, canto + gira * onde)
			if a.has("cor"):
				var id := p.trim_prefix("Casa_").get_slice("_mais", 0)
				no.set_instance_shader_parameter(&"tom", Color(a.cor) if a.cor.begins_with("#") else Color(casas.get(id, {}).get("parede", "#ffffff")))
			add_child(no)
		if trabalho is Dictionary and a.has("gente"):
			var por_peca: PackedStringArray = a.gente.split("|")
			var quem: PackedStringArray = por_peca[k % por_peca.size()].split(",")
			var lugares: Array = trabalho.get(soma.get_slice("+", 0), {}).get("lugares", [])
			for i in lugares.size():
				_gente(a.get("moradores", "") as String, quem[i % quem.size()], canto + _v(lugares[i].onde), lugares[i].giro, 0.86 if i > 0 else 1.0, Color((a.get("roupa", "#ffffff") as String).split("|")[k % (a.get("roupa", "#ffffff") as String).split("|").size()]))
		k += 1
	var c := Vector2((mini(k, colunas) - 1) * passo * 0.5, (k - 1) / colunas * fundo * 0.5 + float(a.get("desce", 0)))
	amb._levar(c, colunas * passo * float(a.get("folga", 1.05)), deg_to_rad(float(a.get("incl", 43))), -1.0, 1.0)
	for i in 12:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(a.saida)
	get_tree().quit()


func _v(l: Array) -> Vector3:
	return Vector3(l[0], l[1], l[2])


func _abrir(caminho: String) -> void:
	var estado := GLTFState.new()
	var doc := GLTFDocument.new()
	if doc.append_from_file(caminho, estado) != OK:
		push_error("nao abriu " + caminho)
		return
	var cena := doc.generate_scene(estado)
	for n: MeshInstance3D in cena.find_children("*", "MeshInstance3D", true, false):
		_novas[String(n.name)] = n.mesh
	cena.free()


func _gente(pasta: String, id: String, onde: Vector3, giro: float, escala: float, roupa: Color) -> void:
	var corpo: Node3D
	if pasta == "":
		corpo = (load("res://arte/moradores/%s.glb" % id) as PackedScene).instantiate()
	else:
		var estado := GLTFState.new()
		var doc := GLTFDocument.new()
		doc.append_from_file("%s/%s.glb" % [pasta, id], estado)
		corpo = doc.generate_scene(estado) as Node3D
	corpo.transform = Transform3D(Basis(Vector3.UP, giro).scaled(Vector3.ONE * escala), onde)
	add_child(corpo)
	var toca: AnimationPlayer = corpo.find_children("*", "AnimationPlayer", true, false)[0]
	toca.play(&"trabalhar")
	toca.seek(0.5, true)
	toca.pause()
	for m: MeshInstance3D in corpo.find_children("*", "MeshInstance3D", true, false):
		m.material_override = Materiais.marcada()
		m.set_instance_shader_parameter(&"tom", roupa)
		m.visible = not (String(m.name).begins_with("Olhos") or String(m.name).begins_with("Boca")) or String(m.name) in ["Olhos_abertos", "Boca_sorriso"]
