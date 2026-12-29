extends RefCounted
## As cenas da tela de criar o personagem, do guarda-roupa e da costura, para as fotos (`foto.gd criar=...`) e os testes.

## Seis pessoas bem diferentes. Todo cabelo e toda roupa em todo corpo
const GENTE: Array[Dictionary] = [
	{corpo = 0, pele = 6, olhos = 0, marca = 0, cabelo = 3, cor_cabelo = 0, cabeca = "coroa_flor", tronco = "vestido", pernas = "jardineira", pes = "galocha", extra = "", cores = {"vestido": 3, "galocha": 0}, nome = "Pipoca"},
	{corpo = 3, pele = 0, olhos = 1, marca = 1, cabelo = 6, cor_cabelo = 5, cabeca = "", tronco = "sueter", pernas = "saia", pes = "botina", extra = "oculos", cores = {"sueter": 9}, nome = "Cris"},
	{corpo = 1, pele = 4, olhos = 0, marca = 2, cabelo = 1, cor_cabelo = 0, cabeca = "chapeu_palha", tronco = "camiseta", pernas = "jardineira", pes = "botina", extra = "", cores = {}, nome = "Duda"},
	{corpo = 2, pele = 7, olhos = 2, marca = 3, cabelo = 4, cor_cabelo = 6, cabeca = "", tronco = "camisa_xadrez", pernas = "bermuda", pes = "botina", extra = "cachecol", cores = {"camisa_xadrez": 2}, nome = "Ariel"},
	{corpo = 0, pele = 2, olhos = 3, marca = 0, cabelo = 5, cor_cabelo = 7, cabeca = "tiara_onca", tronco = "camiseta_listrada", pernas = "bermuda", pes = "galocha", extra = "", cores = {"bermuda": 4}, nome = "Nico"},
	{corpo = 3, pele = 5, olhos = 0, marca = 3, cabelo = 0, cor_cabelo = 1, cabeca = "chapeu_cangaceiro", tronco = "capa_chuva", pernas = "bermuda", pes = "", extra = "oculos", cores = {}, nome = "Bê"}]


static func virar(a: Aparencia, quem: int) -> void:
	var g := GENTE[quem]
	for campo: String in Aparencia.CAMPOS:
		a.set(campo, g[campo])
	for p in Aparencia.PARTES:
		if g[p] != "":
			a.armario[g[p]] = true
		a.veste[p] = g[p]
	a.cores.clear()
	a.cores.assign(g.cores)
	a.nome = g.nome
	a.mudou.emit()


## Uma folha com cada pose de cada acao da fazenda, vista da camera do jogo, com a pessoa `quem`.
static func acoes(jogo: Node, quem: int) -> void:
	virar(jogo.mundo.aparencia, quem)
	var t := jogo.get_tree()
	var folha := Image.create_empty(12 * 133, 5 * 144, false, Image.FORMAT_RGB8)
	var h: Personagem = jogo.heroi
	var linha := 0
	jogo.hud._area.hide()
	for x: Array in [[&"cavar", "Enxada"], [&"plantar", "Saquinho"], [&"regar", "Regador"], [&"colher", ""], [&"consertar", "Martelo"]] if not jogo.get_meta(&"mais", false) else \
			[[&"comer", "Item_pao"], [&"entregar", "Item_queijo"], [&"carinho", ""], [&"lanterna", "Lanterna"], [&"comemorar", ""]]:
		h.levar(jogo._lugar_porta + Vector2(3.0, 2.6))
		await t.process_frame
		h.agir(x[0], h.lugar() + Vector2(0.35, 0.8), x[1], Callable())
		var coluna := 0
		while h.ocupado() and coluna < 12:
			RenderingServer.render_loop_enabled = true
			await RenderingServer.frame_post_draw
			await RenderingServer.frame_post_draw
			var foto := jogo.get_viewport().get_texture().get_image()
			RenderingServer.render_loop_enabled = false
			var c: Vector2 = jogo.ambiente.camera.unproject_position(h.position + Vector3(0, 0.75, 0))
			var r := foto.get_region(Rect2i(Vector2i(c) - Vector2i(120, 135), Vector2i(240, 260)))
			r.resize(133, 144, Image.INTERPOLATE_LANCZOS)
			r.convert(Image.FORMAT_RGB8)
			folha.blit_rect(r, Rect2i(0, 0, 133, 144), Vector2i(coluna * 133, linha * 144))
			coluna += 1
			var era := h._corpo.em_pose()
			while h.ocupado() and h._corpo.em_pose() == era:
				await t.process_frame
		linha += 1
	var f := TextureRect.new()
	f.texture = ImageTexture.create_from_image(folha)
	f.set_anchors_preset(Control.PRESET_FULL_RECT)
	jogo.hud.raiz.add_child(f)


## O andar visto de tras, pose por pose, com roupa comprida e galocha: a barra nao pode deixar a bota furar.
static func barra(jogo: Node) -> void:
	var vp := SubViewport.new()
	vp.size = Vector2i(1600, 720)
	vp.own_world_3d = true
	vp.msaa_3d = Viewport.MSAA_4X
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	jogo.add_child(vp)
	var sol := DirectionalLight3D.new()
	sol.rotation_degrees = Vector3(-50, 30, 0)
	vp.add_child(sol)
	var c := Camera3D.new()
	c.projection = Camera3D.PROJECTION_ORTHOGONAL
	c.size = 3.4
	c.position = Vector3(3.6, 3.0, 10.0)
	c.rotation_degrees = Vector3(-10, 0, 0)
	c.environment = Environment.new()
	c.environment.background_mode = Environment.BG_COLOR
	c.environment.background_color = Color("cfe3b4")
	c.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	c.environment.ambient_light_color = Color.WHITE
	c.environment.ambient_light_energy = 0.6
	vp.add_child(c)
	for l in 2:
		for i in 8:
			var b := Boneco.new()
			b.position = Vector3(i * 1.03, 1.7 - 1.6 * l, 0)
			b.rotation.y = PI + 0.5
			b.scale = Vector3.ONE * 0.95
			vp.add_child(b)
			b.montar()
			b.vestir({corpo = 0 if i < 8 else 1, cabelo = 0, veste = {cabeca = "", tronco = "camiseta" if l == 0 else "vestido", pernas = "saia" if l == 0 else "", pes = "galocha", extra = ""}})
			b.tocar(&"andar")
			b.pose(i)
	var f := TextureRect.new()
	f.texture = vp.get_texture()
	f.set_anchors_preset(Control.PRESET_FULL_RECT)
	jogo.hud.raiz.add_child(f)


## criar=<cena>: barra · roca-<0..5> · sorteio · acoes-<0..5>: folha das acoes · corpo, rosto, cabelo, roupa-<vaga>, nome, nome-teclado · gente-<0..5> · guarda-<vaga>, guarda-prova, guarda-pinta, guarda-pobre · loja-<vaga>, loja-prova, loja-tranca, loja-pobre · prova-<roupa> (guarda-roupa), costura-<roupa> (loja) · fim
static func cena(jogo: Node, nome: String) -> void:
	var m: Mundo = jogo.mundo
	var a := m.aparencia
	var p := nome.split("-")
	var q := p[1] if p.size() > 1 else ""
	var t := jogo.get_tree()
	if p[0] == "roca":                          # a pessoa trabalhando, na camera do jogo
		virar(a, int(q))
		jogo.heroi.levar(Grade.centro(jogo.mundo.cultivos.canteiros.keys()[4]) + Vector2(0, 0.9))
		jogo.ambiente.seguir(jogo.heroi.position, -1.0)
		var g: Array = [[&"cavar", "Enxada"], [&"regar", "Regador"], [&"plantar", "Saquinho"], [&"consertar", "Martelo"], [&"colher", ""], [&"regar", "Regador"]][int(q)]
		jogo.heroi.agir(g[0], jogo.heroi.lugar() + Vector2(0.3, -0.2 if int(q) == 4 else 0.7), g[1], Callable())
		return
	if p[0] == "noite":                         # a mesma pessoa na rua, com a lanterna, num ataque
		virar(a, int(q))
		var mundo: Mundo = jogo.mundo
		mundo.relogio.dia = 12
		mundo.relogio.passos = mundo.relogio.duracao_dia
		mundo._vir({dia = 12, semente = 11, qual = 3, lados = [1], farelos = 6, torroes = 2, cascas = 1, poeiras = 0, grandao = "", vida_grandao = 0})
		jogo.ambiente.noite = 1.0
		for i in 150:
			mundo.passo()
		return
	if p[0] == "barra":
		barra(jogo)
		return
	if p[0] in ["acoes", "gestos"]:
		jogo.set_meta(&"mais", p[0] == "gestos")
		await acoes(jogo, int(q))
		return
	var tela: PainelCriar = jogo.telas[&"criar"]
	var primeira := p[0] in ["corpo", "rosto", "cabelo", "roupa", "nome", "fim", "sorteio"]
	if not primeira:
		(load("res://testes/vila_estados.gd") as GDScript).cheia(m, 1 if q == "tranca" else 3)
		m.economia.moedas = 40 if q == "pobre" else 1240
		m.economia.mochila["tinta"] = 0 if q == "pobre" else 7
		virar(a, int(q) if p[0] == "gente" else 2)
		a.ganhar("gorro")
		a.ganhar("camiseta_listrada")
	a.feito = not primeira
	if p[0] in ["loja", "costura"]:
		jogo._pediu(&"tela", {qual = &"criar", primeira = false})
	else:
		jogo._abrir_tela(&"criar", {primeira = primeira})
	for i in 50:
		await t.process_frame
	match p[0]:
		"corpo", "rosto", "cabelo", "nome":
			tela.ver(StringName(p[0]))
			if q == "teclado":
				a.mudar("nome", "Pipoca")
				tela.teclado = func() -> int: return 400
				(tela._campos.nome as LineEdit).grab_focus()
		"gente":
			tela.ver([&"corpo", &"cabelo", &"nome", &"rosto", &"roupa", &"corpo"][int(q)])
		"fim":
			tela.ver(&"nome")
			tela._pronto.pressed.emit()
		"prova", "costura":
			tela.vaga = m.ajustes.roupa(q).parte
			tela.ver(&"roupa")
			tela._tocar_roupa(q)
		"sorteio":
			tela.ver(&"corpo")
			tela.sortear()
	if q in ["cabeca", "tronco", "pernas", "pes", "extra"]:
		tela.vaga = q
		tela.ver(&"roupa")
	match q:
		"prova":
			tela.vaga = "tronco"
			tela.ver(&"roupa")
			tela._provar({roupa = "capa_chuva"})
		"tranca":
			tela.vaga = "cabeca"
			tela.ver(&"roupa")
			tela._provar({roupa = "chapeu_cangaceiro"})
		"pobre":
			tela.vaga = "tronco"
			tela.ver(&"roupa")
			tela._provar({roupa = "vestido"})
		"pinta":
			tela.vaga = "tronco"
			tela.ver(&"roupa")
			tela._pintar(4)


static func recorte(jogo: Node, lado: int) -> void:
	(load("res://testes/vila_estados.gd") as GDScript).recorte(jogo, lado)
