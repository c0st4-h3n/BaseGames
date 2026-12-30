extends RefCounted
## Monta as cenas do lugar vivo para as fotos e para medir o peso. Quem chama e foto.gd, com as chaves lugar_*.
## lugar_vila=1        16 casas, mesa, banca e 200 obras nas 9 terras vivas
## lugar_vivas=sul,leste   estas terras ja vivas
## lugar_estacao=2     0 a 3
## lugar_noite=1       luz da noite
## lugar_em=x,y        a camera do jogo olhando para este ponto, em metros
## lugar_peso=1        conta desenhos e triangulos, e diz quem pesa
## lugar_tabela=1      conta em varios lugares, nas 4 estacoes e de noite, com os botoes na tela
## lugar_roca=96       tantos canteiros com planta pronta, todos juntos
## lugar_hora=0.5      parte do dia, 0 a 1
## lugar_cena=praca    praca, trabalho, espera, maquinas, enfeites, roca: um canto montado para olhar de perto, na terra do sul
## lugar_festa=flores  e dia desta festa
## lugar_obra=12       constroi agora isca, esguicho e casa, e para tantas poses depois (na cena vazia: lugar_cena=nada)
## lugar_colher=2      colhe o que esta em volta e para nesta pose, com confete (com lugar_cena=roca)
## lugar_reviver=leste lugar_pose=12    a terra revivendo, parada nesta pose
## lugar_virar=2 lugar_pose=5           a estacao virando para o outono
## lugar_hud=1         com os botoes na frente
## lugar_largura=25    quantos metros a camera abre
## lugar_poses=40      deixa passar estas poses antes da foto
## lugar_desfile=1     dez pessoas no meio da cena com as 20 roupas que os vizinhos ensinam por ultimo

## roupas, gesto, pose, giro, [corpo, pele, cabelo, cor do cabelo], onde
const DESFILE := [
	["boina colete_croche calca_sino botina", "acenar", 3, 14, [2, 1, 2, 2], Vector2(-4.4, -1.1)],
	["camiseta_listrada bermuda botina asas_arara", "parado", 6, 158, [0, 5, 6, 3], Vector2(-2.2, -1.3)],
	["capacete_tatu sueter calca_oficina bota_biqueira", "parado", 2, 6, [1, 4, 1, 0], Vector2(0, -1.4)],
	["camisa_xadrez bermuda botina capa_guara", "andar", 2, 128, [3, 7, 4, 0], Vector2(2.2, -1.3)],
	["chapeu_feira camisa_florida saia_petala chinelo", "comemorar", 3, -10, [0, 6, 3, 0], Vector2(4.4, -1.1)],
	["camiseta jardineira avental botina", "acenar", 2, 18, [1, 2, 5, 1], Vector2(-4.3, 1.3)],
	["tiara_onca fantasia_onca pantufa", "parado", 4, 10, [0, 7, 3, 0], Vector2(-2.1, 1.6)],
	["chapeu_palha casaco_bolsos bermuda tenis_asinha", "parado", 9, -6, [3, 3, 7, 2], Vector2(0, 1.8)],
	["camiseta calca_oficina botina casco_jabuti", "parado", 3, 150, [2, 8, 2, 0], Vector2(2.1, 1.6)],
	["camiseta_listrada calca_brejo botina colar_semente", "parado", 5, -14, [1, 0, 6, 4], Vector2(4.3, 1.3)]]


## Vila cheia: as casas em volta da praca, os lugares de trabalho, as maquinas e um pouco de cada enfeite.
static func vila(m: Mundo, quantas := 200) -> int:
	for id in Terras.new().todas():
		m.terras.vivas[id] = true
	for id in m.economia.pecas:
		m.economia.pecas[id] = 99
	for p in m.ajustes.pesquisas:
		m.economia.sabe[p.id] = true
	var fila: Array[String] = []
	for c in m.ajustes.construcoes:
		if c.tipo == "vila":
			fila.append(c.id)
	fila.append_array(["moinho", "forno", "tacho", "queijeira", "tear", "irrigador", "besta", "isca", "esguicho", "fonte", "laguinho"])
	var enfeites := m.ajustes.construcoes.filter(func(c: Construcao) -> bool: return c.tipo in ["enfeite", "chao"] and c.lado > 0)
	var k := 0
	while fila.size() < quantas + 14:
		var c: Construcao = enfeites[k % enfeites.size()]
		for vez in (4 if c.riscar or c.id.begins_with("cerca") or c.id.begins_with("cerquinha") else 1):
			fila.append(c.id)
		k += 1
	# do meio da fazenda para fora, em espiral de quadrados
	var lugares: Array[Vector2i] = []
	for y in range(Grade.ORIGEM.y, Grade.FIM.y):
		for x in range(Grade.ORIGEM.x, Grade.FIM.x):
			lugares.append(Vector2i(x, y))
	lugares.sort_custom(func(a: Vector2i, b: Vector2i) -> bool: return (a - Vector2i(14, 15)).length_squared() < (b - Vector2i(14, 15)).length_squared())
	var feitas := 0
	for id in fila:
		for q in lugares:
			if (q.x + q.y) % 3 == 0 and not id.begins_with("ca"):
				continue
			if m.impede(id, q) == "":
				m.construir(id, q, (q.x + q.y) % 4)
				feitas += 1
				break
	return feitas


## Quem esta na vista da camera, com quantos triangulos. Conta do jeito que o motor desenha: um lote aparece inteiro.
static func pesar(raiz: Node, camera: Camera3D, folga := 0.0) -> Array:
	var planos := camera.get_frustum()
	var lista := []
	for no: GeometryInstance3D in raiz.find_children("*", "GeometryInstance3D", true, false):
		if not no.is_visible_in_tree():
			continue
		var malha: Mesh = null
		var n := 1
		if no is MultiMeshInstance3D and no.multimesh:
			malha = no.multimesh.mesh
			n = no.multimesh.visible_instance_count if no.multimesh.visible_instance_count >= 0 else no.multimesh.instance_count
		elif no is MeshInstance3D:
			malha = no.mesh
		if malha == null or n == 0:
			continue
		var caixa := no.global_transform * no.get_aabb()
		if planos.any(func(p: Plane) -> bool: return p.distance_to(caixa.get_support(-p.normal)) > folga):
			continue
		var t := triangulos(malha, no, caixa, camera)
		lista.append([t * n, n, t, str(no.get_parent().name) + "/" + str(no.name), no.cast_shadow != GeometryInstance3D.SHADOW_CASTING_SETTING_OFF, no.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY])
	lista.sort_custom(func(a: Array, b: Array) -> bool: return a[0] > b[0])
	return lista


## Quantos triangulos a malha tem na versao que a Godot escolhe a esta distancia.
static func triangulos(malha: Mesh, no: GeometryInstance3D, caixa: AABB, camera: Camera3D) -> int:
	var t := 0
	for s in malha.get_surface_count():
		t += (malha.surface_get_array_index_len(s) if malha is ArrayMesh else malha.surface_get_arrays(s)[Mesh.ARRAY_INDEX].size()) / 3
	var chave := malha.get_rid()
	if not _versoes.has(chave):
		_versoes[chave] = Lotes.simples(malha) if malha is ArrayMesh and malha.get_surface_count() == 1 else {}
	var frente := -camera.global_basis.z
	var d := maxf(0.05, frente.dot(caixa.get_support(-frente) - camera.global_position))
	var vp := camera.get_viewport()
	var tela := vp.get_visible_rect().size
	var largo := 2.0 * tan(deg_to_rad(camera.fov) * 0.5) * (tela.x / tela.y if camera.keep_aspect == Camera3D.KEEP_HEIGHT else 1.0)
	var limite := vp.mesh_lod_threshold / camera.get_window().size.x
	for erro: float in _versoes[chave]:
		if erro * no.lod_bias / (d * largo) <= limite:
			t = _versoes[chave][erro].size() / 3
	return t


## O contador da Godot esquece de multiplicar pelas copias quando a malha tem versao simplificada: um lote de 30 arbustos conta como um.
## Aqui a conta e feita de novo. A da sombra e aproximada (as malhas ate 3 m fora da vista).
static func de_verdade(jogo: Node) -> int:
	var cam: Camera3D = jogo.ambiente.camera
	var soma := 0
	for x: Array in pesar(jogo, cam):
		soma += x[0] if not x[5] else 0
	for x: Array in pesar(jogo, cam, 1.0):
		soma += x[0] if x[4] else 0
	return soma


static var _versoes := {}


static func contar(vp: Viewport) -> String:
	var r := []
	for t: int in [RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE, RenderingServer.VIEWPORT_RENDER_INFO_TYPE_SHADOW, RenderingServer.VIEWPORT_RENDER_INFO_TYPE_CANVAS]:
		r.append("%d/%d" % [RenderingServer.viewport_get_render_info(vp.get_viewport_rid(), t, RenderingServer.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME),
			RenderingServer.viewport_get_render_info(vp.get_viewport_rid(), t, RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME)])
	return "vista %s | sombra %s | tela %s" % r


## Constroi no quadrado livre mais perto deste ponto, em metros.
static func _por(m: Mundo, id: String, onde: Vector2, cor := -1, giro := 0) -> Dictionary:
	var c := m.ajustes.construcao(id)
	var q := Grade.quadrado(onde - Vector2.ONE * (c.lado - 1) * 0.5)
	for raio in 6:
		for y in range(-raio, raio + 1):
			for x in range(-raio, raio + 1):
				var aqui := q + Vector2i(x, y)
				if maxi(absi(x), absi(y)) == raio and m.impede(id, aqui) == "":
					m.construir(id, aqui, giro)
					var o := m.obras.em(aqui)
					if cor >= 0 and not o.is_empty():
						o.cor = cor
						m.mudou_obra.emit(aqui)
					return o
	print("GPU nao coube ", id)
	return {}


static func _rico(m: Mundo) -> void:
	for id in m.economia.pecas:
		m.economia.pecas[id] = 99
	for p in m.ajustes.pesquisas:
		m.economia.sabe[p.id] = true


static func desfile(jogo: Node, meio: Vector2) -> void:
	jogo.heroi.hide()
	var t := Ajustes.aparencias()
	for x: Array in DESFILE:
		var veste := {cabeca = "", extra = ""}
		for id: String in (x[0] as String).split(" "):
			veste[Boneco.dados().roupas[id].parte] = id
		var b := Boneco.new()
		jogo.add_child(b)
		b.montar()
		b.position = Vector3(meio.x + x[5].x, 0, meio.y + x[5].y)
		b.rotation_degrees.y = x[3]
		b.vestir({corpo = x[4][0], pele = x[4][1] % (t.pele as Array).size(), cabelo = x[4][2], cor_cabelo = x[4][3] % (t.cor_cabelo as Array).size(), veste = veste})
		b.tocar(StringName(x[1]))
		b.pose(x[2])


## Um canto montado, com o meio em (0, 17). Devolve para onde a camera olha.
static func cena(m: Mundo, qual: String, festa := "") -> Vector2:
	m.terras.vivas["sul"] = true
	_rico(m)
	m.economia.moedas = 2450
	match qual:
		"nada":
			return Vector2(0, 17.5)
		"praca":
			var gente := ["capivara", "tatu", "arara", "lobo", "onca"]
			var onde := [Vector2(-6, 14.5), Vector2(6, 14.5), Vector2(-7, 19), Vector2(7, 19), Vector2(2, 21)]
			for i in gente.size():
				m.vila.estado[gente[i]] = Vila._novo(m.relogio.dia)
				_por(m, "casa_" + gente[i], onde[i], [-1, 1, -1, 5, -1][i])
			_por(m, "mesa", Vector2(-1, 17.5))
			_por(m, "banca", Vector2(2.5, 16))
			for x: Array in [["poste_luz", -3, 16], ["poste_luz", 4.5, 18], ["banco", -4, 20], ["vaso_girassol", 4, 14]]:
				_por(m, x[0], Vector2(x[1], x[2]))
			m.vila.mesa.assign({broa = 2, queijo = 1, geleia = 1, bolo = 2})
			m.vila.banca.assign({pao_de_queijo = 2, fuba = 2, ovo = 1, la = 2})
			if festa != "":
				m.vila.festa = {id = festa, porcoes = 4, meta = 12, venceu = false}
			return Vector2(0, 17)
		"trabalho", "espera":                   # com as familias em casa, ou ainda esperando por elas
			for x: Array in [["granja", -5, 16], ["leiteria", -1, 16], ["fiacao", 4, 16]]:
				_por(m, x[0], Vector2(x[1], x[2]))
			if qual == "espera":
				return Vector2(0, 16.5)
			for x: Array in [["galinha", -6, 20], ["vaca", -1.5, 20.5], ["ovelha", 4, 20.5]]:
				m.vila.estado[x[0]] = Vila._novo(m.relogio.dia - 9)
				m.vila.estado[x[0]].familia = 4
				_por(m, "casa_" + x[0], Vector2(x[1], x[2]))
			m.obras.todas("granja")[0].saida = {"ovo": 2}
			return Vector2(0, 16.5)
		"maquinas":
			for x: Array in [["tacho", -5, 15.5], ["queijeira", -1.5, 15.5], ["tear", 2, 15.5], ["forno", 5.5, 15.5], ["moinho", -4, 19], ["tacho", 0, 19], ["forno", 4, 19]]:
				var o := _por(m, x[0], Vector2(x[1], x[2]))
				if x[2] < 17:
					o.receita = 0
					o.falta = 999999
				elif x[0] == "forno":
					o.saida = {"broa": 3}
				elif x[0] == "tacho":
					o.entrada = {"tomate": 1}
			var q := Grade.quadrado(Vector2(-6, 21.4))
			for i in 12:
				m.construir("esteira", q + Vector2i(i, 0), 0)
				if m.obras.id_em(q + Vector2i(i, 0)) == "esteira":
					m.obras.em(q + Vector2i(i, 0)).itens = [[["milho", "ovo", "leite", "farinha", "queijo", "la", "abobora", "tomate", "broa", "geleia", "molho", "trigo"][i], 5, 0]]
			return Vector2(0, 18)
		"enfeites":
			var k := 0
			for id: String in ["balanco", "fonte", "catavento", "galo_vento", "rede", "fogueira", "bandeirinhas", "pipa", "gangorra", "cadeira_balanco", "vaso_girassol", "lanterna_papel", "varal_luz", "roseira", "caixa_correio", "poco", "barril", "canteiro_rosa"]:
				_por(m, id, Vector2(-6.5 + k % 7 * 2.1, 14.2 + k / 7 * 2.3), k % 9)
				k += 1
			for i in 12:
				_por(m, ["caminho_terra", "caminho_pedra", "caminho_tijolo", "caminho_madeira", "caminho_flor"][i / 3], Vector2(-6 + i, 21), 2)
			for i in 5:
				_por(m, "cerquinha_branca", Vector2(-6 + i, 22.4), 5)
				_por(m, "cerca_viva", Vector2(1 + i, 22.4))
			return Vector2(0, 18)
		"roca":
			for y in 4:
				for x in 9:
					var q := Grade.quadrado(Vector2(-4.5 + x, 15.5 + y))
					m.cultivos.abrir(q)
					var c: Cultivo = m.ajustes.cultivos[(x / 3 + y / 2 * 3) % m.ajustes.cultivos.size()]
					m.cultivos.plantar(q, c.id)
					m.cultivos.canteiros[q].idade = 99
					m.mudou_canteiro.emit(q)
			return Vector2(0, 17)
	return Vector2.ZERO


## Uma batida do Compasso sem esperar o relogio: nas fotos cada quadro custa caro.
static func bater() -> void:
	Compasso.n += 1
	RenderingServer.global_shader_parameter_set(&"pose", float(Compasso.n % 1024))
	Compasso.bateu.emit(Compasso.n)


static func roca(m: Mundo, quantos: int) -> void:
	for k in quantos:
		var q := Grade.quadrado(Vector2(-6.5 + k % 13, -3.5 + k / 13))
		m.cultivos.abrir(q)
		m.cultivos.plantar(q, m.ajustes.cultivos[k / 13 % m.ajustes.cultivos.size()].id)
		m.cultivos.canteiros[q].idade = 99
		m.mudou_canteiro.emit(q)


static func tabela(jogo: Node, onde: Array) -> void:
	for x: Array in [["primavera", 0, 0.0], ["verao", 1, 0.0], ["outono", 2, 0.0], ["inverno", 3, 0.0], ["noite", 0, 1.0]]:
		jogo.cenario.estacao(x[1])
		jogo.mundo.relogio.passos = jogo.mundo.relogio.duracao_dia + 10 if x[2] > 0.0 else 400
		jogo.ambiente.noite = x[2]
		for p: Vector2 in onde:
			jogo.ambiente.seguir(Vector3(p.x, 0, p.y), -1.0)
			bater()
			bater()
			for i in 2:
				await jogo.get_tree().process_frame
			await RenderingServer.frame_post_draw
			print("GPU %-9s %-10s desenhos %3d  de verdade %6d  triangulos %6d | %s" % [x[0], p, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), de_verdade(jogo),
				RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME), contar(jogo.get_viewport())])
