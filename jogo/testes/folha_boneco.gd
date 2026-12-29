extends Node3D
## Folha de bonecos lado a lado, com a luz do jogo, para conferir de olho. Precisa de tela (xvfb-run serve).
## Uso: godot --path jogo res://testes/folha_boneco.tscn -- saida=/tmp/a.png que=variados|roupas|cabelos|chapeus|rostos|corpos|pele|gesto
##      que=conjuntos conjuntos=avental+capa_chuva+bermuda,capa_guara+sueter gestos=parado:0:28,sentar:0:200 (gesto:pose:giro)
##      gesto=cavar (com que=gesto)  giro=-28  incl=32  colunas=6  lado=260  veste=id,id  cabelo=2 ...  so=id,id  cores=id:3,id:0

var a := {}
var lista: Array[Array] = []                    ## [nome, aparencia, gesto, pose]


func _ready() -> void:
	for x in OS.get_cmdline_user_args():
		var kv := x.split("=", true, 1)
		a[kv[0]] = kv[1] if kv.size() > 1 else "1"
	var t := Ajustes.aparencias()
	var base := {}
	for campo: String in ["corpo", "pele", "olhos", "marca", "cabelo", "cor_cabelo"]:
		if a.has(campo):
			base[campo] = int(a[campo])
	if a.has("veste"):
		base.veste = _veste((a.veste as String).split(","))
	for x: String in (a.get("cores", "") as String).split(",", false): # cores=gorro_novelo:3,boina:0
		base.get_or_add("cores", {})[x.get_slice(":", 0)] = int(x.get_slice(":", 1))
	match a.get("que", "variados"):
		"variados":
			_variados()
		"roupas":
			for r: Dictionary in t.roupas:
				if a.has("so") and not r.id in (a.so as String).split(","):
					continue
				var b := base.duplicate(true)
				if r.parte == "extra":
					b.veste = _veste([r.id, "camiseta", "bermuda", "botina"])
				elif not b.has("veste"):
					b.veste = {}
				b.veste[r.parte] = r.id
				if r.parte == "tronco" and r.id != "camiseta" and not a.has("veste"):
					b.veste.pernas = "bermuda"
					b.veste.cabeca = ""
				if r.parte in ["pernas", "pes"] and not a.has("veste"):
					b.veste.cabeca = ""
				lista.append([r.id, b, a.get("gesto", "parado"), float(a.get("pose", "0"))])
		"cabelos", "chapeus":
			for i in t.cabelo.size():
				var b := base.duplicate(true)
				b.cabelo = i
				if a.que == "cabelos":
					b.merge({veste = {cabeca = a.get("cabeca", "")}}, true)
				else:
					b.merge({veste = {cabeca = a.get("cabeca", "chapeu_palha")}}, true)
				lista.append([t.cabelo[i], b, "parado", 0.0])
		"rostos":
			for i in t.olhos.size():
				for j in t.marca.size():
					lista.append(["%s %s" % [t.olhos[i], t.marca[j]], base.merged({olhos = i, marca = j, pele = (i * 4 + j) % 8, veste = {cabeca = ""}}, true), "parado", 0.0])
		"pele":
			for i in t.pele.size():
				lista.append([str(i), base.merged({pele = i, cor_cabelo = i}, true), "parado", 0.0])
		"corpos":
			for i in t.corpo.size():
				for g: Array in [["parado", 0.0], ["cavar", 2.0], ["regar", 3.0], ["sentar", 0.0]]:
					lista.append(["%s %s" % [t.corpo[i], g[0]], base.merged({corpo = i}, true), g[0], g[1]])
		"igual":
			for i in 2:
				lista.append([["antes", "agora"][i], base, a.get("gesto", "parado"), float(a.get("pose", "0"))])
		"conjuntos":
			var i := 0
			for c: String in (a.conjuntos as String).split(","):
				for g: String in (a.get("gestos", "parado:0:28") as String).split(","):
					var p := g.split(":")
					var b := base.duplicate(true)
					b.veste = _veste(c.split("+"))
					if a.has("mistura"):                    # cada conjunto numa pele, num corpo e num cabelo
						b.merge({corpo = i % 4, pele = (i * 3 + 1) % 8, cabelo = i % 8, cor_cabelo = (i * 3) % 6}, true)
					lista.append([c.split("+")[0] if not a.has("limpo") else "", b, p[0], float(p[1]), float(p[2])])
				i += 1
		"gesto":
			var n: int = Boneco.dados().animacoes[a.gesto].poses
			for i in n:
				lista.append(["%s %d" % [a.gesto, i], base, a.gesto, float(i)])
	await _fotografar()


func _veste(ids: Array) -> Dictionary:
	var v := {cabeca = "", tronco = "", pernas = "", pes = "", extra = ""}
	for r: Dictionary in Ajustes.aparencias().roupas:
		if r.id in ids:
			v[r.parte] = r.id
	return v


## Doze vizinhos inventados, cada um com um jeito.
func _variados() -> void:
	var g := [
		["corpo", "pele", "olhos", "marca", "cabelo", "cor_cabelo", "veste", "cores"],
		[0, 4, 0, 2, 1, 0, ["chapeu_palha", "camiseta", "jardineira", "botina"], {}, "acenar", 2],
		[1, 6, 0, 0, 3, 0, ["coroa_flor", "vestido", "botina"], {vestido = 3}, "dancar", 2],
		[2, 0, 1, 1, 6, 5, ["camiseta_listrada", "saia", "galocha", "oculos"], {}, "parado", 6],
		[3, 2, 2, 3, 1, 1, ["bone", "camisa_xadrez", "bermuda", "botina"], {}, "conversar", 3],
		[0, 7, 3, 0, 4, 0, ["sueter", "jardineira", "galocha"], {sueter = 3, galocha = 0}, "comemorar", 2],
		[1, 1, 0, 1, 2, 4, ["capa_chuva", "jardineira", "galocha"], {galocha = 3}, "lanterna", 3],
		[3, 5, 1, 2, 5, 0, ["lenco", "camiseta", "saia", "botina"], {camiseta = 9, saia = 3, lenco = 0}, "carinho", 2],
		[2, 3, 2, 3, 0, 1, ["chapeu_cangaceiro", "camisa_xadrez", "jardineira", "botina"], {camisa_xadrez = 9}, "trabalhar", 1],
		[0, 1, 1, 2, 7, 3, ["tiara_onca", "vestido", "galocha"], {vestido = 9}, "acenar", 3],
		[1, 4, 3, 1, 2, 7, ["gorro", "sueter", "bermuda", "botina", "cachecol"], {gorro = 9}, "presente", 4],
		[3, 6, 0, 3, 3, 6, ["camiseta_listrada", "jardineira", "botina", "oculos"], {camiseta_listrada = 0}, "regar", 3],
		[2, 2, 0, 0, 5, 7, ["bermuda", "camiseta", "galocha", "cachecol"], {camiseta = 4}, "sentar", 4],
	]
	for i in range(1, g.size()):
		var b := {}
		for k in 6:
			b[g[0][k]] = g[i][k]
		b.veste = _veste(g[i][6])
		b.cores = g[i][7]
		lista.append([str(i), b, g[i][8], float(g[i][9])])


func _fotografar() -> void:
	var colunas := int(a.get("colunas", "6"))
	var lado := int(a.get("lado", "260"))
	var incl := deg_to_rad(float(a.get("incl", "30")))
	var linhas := ceili(lista.size() / float(colunas))
	var larg := float(a.get("larg", "1.9"))
	var alt := float(a.get("alt", "2.3"))
	get_window().size = Vector2i(colunas * lado, int(linhas * lado * alt / larg))
	var ar := Ambiente.new()
	add_child(ar)
	ar.montar(PackedVector3Array())
	ar.desfoque(false)
	ar.brilho(false)
	ar.sol.directional_shadow_max_distance = 60.0
	var chao := MeshInstance3D.new()
	chao.mesh = PlaneMesh.new()
	(chao.mesh as PlaneMesh).size = Vector2(200, 200)
	var verde := StandardMaterial3D.new()
	verde.albedo_color = Color("#8CC465")
	chao.material_override = verde
	add_child(chao)
	var passo_z := alt / sin(incl)
	for i in lista.size():
		var b := Boneco.new()
		add_child(b)
		b.montar()
		b.vestir(lista[i][1])
		b.tocar(lista[i][2])
		b.pose(lista[i][3])
		var ficha: Dictionary = Boneco.dados().animacoes[lista[i][2]]
		b.rosto(a.has("fechado"), ficha.boca_aberta)
		b.na_mao("" if a.has("maos") else a.get("mao", ficha.na_mao))
		b.position = Vector3((i % colunas - (colunas - 1) / 2.0) * larg, 0, (i / colunas - (linhas - 1) / 2.0) * passo_z)
		b.rotation.y = deg_to_rad(lista[i][4] if lista[i].size() > 4 else float(a.get("giro", "28")))
		if not a.has("limpo"):
			var l := Label3D.new()
			l.text = lista[i][0]
			l.font_size = 40
			l.pixel_size = 0.0045
			l.no_depth_test = true
			l.billboard = BaseMaterial3D.BILLBOARD_ENABLED
			l.position = b.position + Vector3(0, 0, 0.62)
			add_child(l)
	if a.has("antes"):                          # antes=/caminho/velho.glb: o personagem de um .glb antigo no lugar do primeiro
		_antigo(a.antes, get_child(2) as Boneco)
	var c := ar.camera
	c.projection = Camera3D.PROJECTION_ORTHOGONAL
	c.keep_aspect = Camera3D.KEEP_WIDTH
	c.size = colunas * larg
	c.near = 1.0
	c.far = 90.0
	c.position = Vector3(0, 0.80 + 30.0 * sin(incl), 30.0 * cos(incl))
	c.rotation = Vector3(-incl, 0, 0)
	c.make_current()
	Compasso.set_process(false)
	for i in 4:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(a.get("saida", "user://folha.png"))
	print("folha ", a.get("saida", "?"), " desenhos ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME))
	get_tree().quit()


func _antigo(caminho: String, novo: Boneco) -> void:
	var doc := GLTFDocument.new()
	var est := GLTFState.new()
	doc.append_from_file(caminho, est)
	var cena: Node3D = doc.generate_scene(est)
	add_child(cena)
	cena.transform = novo.transform
	novo.visible = false
	for m: Node in cena.find_children("*", "MeshInstance3D", true, false):
		(m as MeshInstance3D).material_override = Materiais.fresca()
		m.visible = m.name in ["Corpo", "Olhos_abertos", "Boca_sorriso", "Enxada"]
	var pl: AnimationPlayer = cena.find_children("*", "AnimationPlayer", true, false)[0]
	pl.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	pl.play(lista[0][2])
	pl.seek((float(lista[0][3]) + 0.5) / 12.0, true)
