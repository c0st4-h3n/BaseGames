extends Node
## Tira uma foto por pose do que o terreno faz: derrubar, quebrar, achatar, a obra dia a dia, o cata-vento. Precisa de tela (xvfb-run serve).
## Uso: godot --path jogo --fixed-fps 60 res://testes/foto_terreno.tscn -- saida=/tmp/pasta cena=arvore [estacao=2] [lado=0..3] [fotos=30] [largura=7]
##   cena=peca pecas=Arvore,Toco            as pecas lado a lado
##   cena=arvore | tronco | pedra | rochedo | moita | arbusto | seco | toco   derruba o mais perto do meio, de verdade, com o botao grande
##   cena=obra terra=sul dia=0..4           a mesma terra com o servico neste ponto (dia de 4)
##   cena=joao terra=sul pula=0             o Joao trabalhando de verdade: as fotos comecam no golpe numero `pula`
##   cena=vento quando=amanha|hoje lados=1,2
## `passos`: a hora do dia (500 = manha). `lado`: de que lado a pessoa bate (0 = da esquerda, 1 = da direita, 2 = de cima, 3 = de baixo). `so=5,9` so estas poses.

const Lugar := preload("res://testes/foto_lugar.gd")
const PECAS := {arvore = ["Arvore", "Ipe", "Mangueira"], ipe = ["Ipe"], mangueira = ["Mangueira"], tronco = ["Tronco_caido"], pedra = ["Pedra"], rochedo = ["Rochedo"], arbusto = ["Arbusto"], moita = ["Seco_moita"],
	seco = ["Seco_tronco_0", "Seco_tronco_1"], deitado = ["Seco_tronco_3"], toco = ["Seco_tronco_2"], pedra_seca = ["Seco_pedra_0", "Seco_pedra_1", "Seco_pedra_2"]}
const DE_ONDE: Array[Vector2] = [Vector2(-1, 0.15), Vector2(1, 0.15), Vector2(0.1, -1), Vector2(0.1, 1)]

var a := {}
var jogo: Node3D
var _aquecida := false


func _ready() -> void:
	Salvamento.pasta = "user://foto_terreno_%d/" % OS.get_process_id()
	DirAccess.make_dir_recursive_absolute(Salvamento.pasta)
	for x in OS.get_cmdline_user_args():
		a[x.get_slice("=", 0)] = x.get_slice("=", 1)
	DirAccess.make_dir_recursive_absolute(a.saida)
	RenderingServer.render_loop_enabled = false
	jogo = load("res://principal.tscn").instantiate()
	add_child(jogo)
	jogo.mundo.aparencia.feito = true
	jogo.mundo.com_ataques = false
	if a.has("chapeu"):
		jogo.mundo.aparencia.vestir(a.chapeu)
	for f: Array in Guia.PASSOS:
		jogo.guia.feitos[f[0]] = 9
	for f in ["moita", "arvore", "obra", "terra"]:
		jogo.guia.feitos[StringName("narrou_" + f)] = 1
	jogo.mundo.relogio.passos = int(a.get("passos", "500"))
	await _quadros(3)
	jogo.hud.visible = a.has("hud")
	if a.cena == "cacos":
		await _cacos()
		get_tree().quit()
		return
	Som.ligar(&"Efeitos", false)
	Som.ligar(&"Musica", false)
	if a.has("estacao"):
		jogo.mundo.relogio.dia = 1 + 14 * int(a.estacao)
		jogo.cenario.estacao(int(a.estacao))
		while not jogo.golpe._por_ler.is_empty():
			jogo.golpe._ler_uma()
	match a.cena:
		"peca": await _pecas()
		"obra": await _obra()
		"vento": await _vento()
		"joao": await _joao()
		_: await _golpes()
	get_tree().quit()


func _quadros(n: int) -> void:
	for i in n:
		await get_tree().process_frame


## Nas primeiras telas a placa de video ainda prepara os desenhos, e o que e novo sai escuro: um grao de cada, antes de a cena comecar.
func _aquecer() -> void:
	_aquecida = true
	RenderingServer.render_loop_enabled = true
	jogo.efeitos.aquecer(4)
	for i in 14:
		OS.delay_msec(120)
		await RenderingServer.frame_post_draw
	RenderingServer.render_loop_enabled = false


func _foto(nome: String) -> void:
	if not _aquecida:
		await _aquecer()
	RenderingServer.render_loop_enabled = true
	await get_tree().process_frame
	await RenderingServer.frame_post_draw
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("%s/%s.png" % [a.saida, nome])
	RenderingServer.render_loop_enabled = false


## Espera a proxima batida do relogio, sem desenhar.
func _pose() -> void:
	var n := Compasso.n
	while Compasso.n == n:
		await get_tree().process_frame


func _camera(onde: Vector2, largura: float) -> void:
	jogo.ambiente.limite = Rect2(-60, -60, 120, 120)
	jogo.ambiente.visitar(onde, largura)
	for i in 30:
		jogo.ambiente.seguir(Vector3(onde.x, 0, onde.y), 0.3)


func _pecas() -> void:
	var lista: PackedStringArray = a.pecas.split(",")
	_camera(Vector2(0, 5.5), float(a.get("largura", "9")))
	for i in lista.size():
		var no := MeshInstance3D.new()
		no.mesh = Efeitos.com_pedacinhos(Acervo.malhas()).get(lista[i], TerrenoCacos.talho() if lista[i] == "Talho" else TerrenoCacos.racha())
		no.material_override = Materiais.seca() if lista[i].begins_with("Seco") else Materiais.fresca()
		no.position = Vector3((i - (lista.size() - 1) * 0.5) * float(a.get("vao", "2")), float(a.get("alto", "0")), 5.5)
		no.rotation_degrees.y = float(a.get("giro", "0"))
		add_child(no)
	jogo.heroi.levar(Vector2(-8, 3))
	jogo.set_process(false)
	await _pose()
	await _foto("pecas")


## Cada peca que se parte, aberta em cacos: cena=cacos pecas=Pedra,Rochedo abre=0.3 largura=8
func _cacos() -> void:
	jogo.heroi.levar(Vector2(-8, 3))
	jogo.set_process(false)
	_camera(Vector2(0, 5.0), float(a.get("largura", "9")))
	var lista: PackedStringArray = a.pecas.split(",")
	for i in lista.size():
		var malha: Mesh = jogo.cenario.malha_agora(lista[i])
		var em := Transform3D(Basis(Vector3.UP, deg_to_rad(float(a.get("giro", "0")))), Vector3((i - (lista.size() - 1) * 0.5) * float(a.get("vao", "2.4")), 0, 5.0))
		var t := Time.get_ticks_usec()
		TerrenoCacos._cacos.erase(malha)
		if a.has("vira"):                       # para escolher onde cortar
			TerrenoCacos.VIRADO[lista[i]] = float((a.vira as String).split(",")[i])
		var partes := TerrenoCacos.cacos(lista[i], malha)
		print("GPU ", lista[i], " ", partes.size(), " cacos em ", (Time.get_ticks_usec() - t) / 1000.0, " ms")
		for k: Dictionary in partes:
			var no := MultiMeshInstance3D.new()
			no.multimesh = MultiMesh.new()
			no.multimesh.transform_format = MultiMesh.TRANSFORM_3D
			no.multimesh.mesh = k.malha
			no.multimesh.instance_count = 1
			no.multimesh.set_instance_transform(0, Transform3D.IDENTITY)
			no.material_override = Materiais.seca() if lista[i].begins_with("Seco") else Materiais.fresca()
			var c: Vector3 = k.centro - malha.get_aabb().get_center()
			no.transform = em * Transform3D(Basis.IDENTITY, Vector3(c.x, 0, c.z).normalized() * float(a.get("abre", "0.3")))
			add_child(no)
	for i in 6:
		await _pose()
	await _foto("cacos")


## Bate de verdade, com o botao apertado, ate cair, e fotografa cada pose.
func _golpes() -> void:
	var m: Mundo = jogo.mundo
	var seca: bool = a.cena in ["moita", "seco", "deitado", "toco", "pedra_seca"]
	m.vila.estado["joao"] = Vila._novo(1)
	m.vila.niveis["joao"] = 5
	if seca:
		m.terras.em_obra["sul"] = true
		jogo.obra.abrir("sul")
		jogo._por_lugar(false)
	elif a.has("terra"):                        # tronco caido e rochedo so existem em terra que ja reviveu
		m.terras.vivas[a.terra] = true
		jogo.cenario.viver(m.terras.vivas.keys())
		jogo._por_lugar(false)
	jogo._escolher(Mira.MACHADO) if jogo.hud._casas.has(Mira.MACHADO) else jogo.set("na_mao", Mira.MACHADO)
	jogo.heroi.segurar("Machado")
	var de: Vector2 = DE_ONDE[int(a.get("lado", "0"))].normalized()
	var melhor := Grade.NADA
	var menor := INF
	var meio := Vector2(0, 17) if seca else (Vector2(m.terras.area(a.terra).get_center() - Grade.FAZENDA / 2) if a.has("terra") else Vector2(0, 0))
	for k in m.objetos.lista:
		var o := m.objetos.lista[k]
		if o.peca not in PECAS[a.cena] or (a.has("terra") and o.terra != a.terra) or not m.objetos.de_pe(k) or m.objetos.perto(o.onde, 2.2).size() > int(a.get("vizinhos", "1")):
			continue
		var p: Vector2 = o.onde + de * float(a.get("longe", "1.15"))
		if jogo.cenario.livre(p).distance_to(p) < 0.05 and o.onde.distance_to(meio) < menor:
			menor = o.onde.distance_to(meio)
			melhor = k
	if a.has("qual"):
		melhor = Vector2i(int(a.qual.get_slice(",", 0)), int(a.qual.get_slice(",", 1)))
	print("GPU objeto ", melhor, m.objetos.lista[melhor].peca, " golpes ", m.objetos.golpes(melhor))
	var onde: Vector2 = m.objetos.lista[melhor].onde
	jogo.heroi.levar(onde + de * float(a.get("longe", "1.15")))
	jogo.heroi._giro = atan2(-de.x, -de.y)
	jogo.heroi._corpo.rotation.y = jogo.heroi._giro
	jogo._camera_da_tela = true
	_camera(onde + Vector2(float(a.get("dx", "0")), -0.9), float(a.get("largura", "7")))
	await _quadros(3)
	print("GPU mira ", jogo._mira, " pessoa ", jogo.heroi.lugar(), " frente ", jogo.heroi.frente(), " coisa ", onde, " ate ", Mira._ate(m.objetos.lista[melhor], jogo.heroi.lugar()))
	if a.has("golpes"):                          # comeca com tantos golpes ja dados
		for i in int(a.golpes):
			jogo._golpear(melhor)
			for k in 6:
				await _pose()
	var fotos := int(a.get("fotos", "30"))
	var so: PackedStringArray = a.get("so", "").split(",", false)
	await _aquecer()
	jogo.hud.apertou.emit()
	var solta := false
	for i in fotos:
		await _pose()
		if m.objetos.tirados.has(melhor) and not solta and a.get("solta", "1") == "1":
			solta = true
			jogo.hud.soltou.emit()
		if a.has("fala"):
			print("GPU ", i, " soltos ", jogo.efeitos._soltos.map(func(x: Dictionary) -> Array: return [x.peca, x.p]), " presas ", jogo.golpe._marcas)
		if so.is_empty() or str(i) in so:
			await _foto("%s_%02d" % [a.cena, i])
	jogo.hud.soltou.emit()


func _obra() -> void:
	var m: Mundo = jogo.mundo
	var id: String = a.get("terra", "sul")
	m.terras.em_obra[id] = true
	m.empreitada.por(&"terra", id)
	jogo.obra.abrir(id)
	jogo._por_lugar(false)
	var dias: int = m.empreitada.dias_de_terra()
	var quanto := float(a.get("dia", "0")) / dias
	var total := m.objetos.peso(id)
	while m.objetos.falta_bater(id) > total * (1.0 - quanto) and m.objetos.proximo(id) != Grade.NADA and m.objetos.contagem(id)[0] > 1:
		var k := m.objetos.proximo(id)
		m.objetos.tirar(k)
		jogo.golpe.sumir(k)
		jogo.obra.mudou(id)
	var olha := m.terras.entrada(id) + Vector2(float(a.get("dx", "0")), float(a.get("dz", "4")))
	jogo.heroi.levar(m.terras.entrada(id) + Vector2(0, 1.5))
	jogo._camera_da_tela = true
	_camera(olha, float(a.get("largura", "18")))
	for i in 8:
		await _pose()
	print("GPU obra dia %s: %s de pe, %d tufos" % [a.get("dia", "0"), m.objetos.contagem(id), jogo.obra._obras[id].verde])
	await _foto("obra_%s_%s" % [id, a.get("dia", "0")])


func _vento() -> void:
	var lados := Array((a.get("lados", "1") as String).split(",")).map(func(x: String) -> int: return int(x))
	jogo.sinais.mostrar({quando = a.get("quando", "hoje"), lados = lados}, jogo.mundo.terras)
	jogo.heroi.levar(jogo.catavento.lugar() + Vector2(1.2, 0.6))
	jogo._camera_da_tela = true
	_camera(jogo.catavento.lugar() + Vector2(0, -1.2), float(a.get("largura", "7")))
	for i in int(a.get("fotos", "24")):
		await _pose()
		await _foto("vento_%02d" % i)


func _joao() -> void:
	var m: Mundo = jogo.mundo
	const E := preload("res://testes/vila_estados.gd")
	E.morar(m, ["joao"], int(a.get("nivel", "0")))
	E.dar(m, {"madeira": 200, "pedra": 200, "tijolo": 50}, 90000)
	jogo.vila_viva.refazer()
	print("GPU chamou ", m.chamar(a.get("terra", "sul")), " ", m.por_que_nao_chamar(a.get("terra", "sul")))
	m.relogio.passos = 60
	var porta := m.terras.entrada(a.get("terra", "sul"))
	jogo.heroi.levar(porta + Vector2(0, 2.0))
	var bateu := [0, Vector2.INF]
	jogo.vila_viva.connect(&"joao_golpe", func(onde: Vector2) -> void: bateu[0] += 1; bateu[1] = onde)
	var caiu := [Grade.NADA]
	m.objeto_caiu.connect(func(k: Vector2i, _quem: StringName) -> void: caiu[0] = k)
	for i in 60 * int(a.get("segundos", "90")):
		if i % 600 == 0:
			print("GPU joao em ", jogo.vila_viva.onde("joao"), " agora ", m.empreitada.agora().get("alvo"), " batendo ", jogo.vila_viva.joao_batendo, " passos ", m.relogio.passos, " solto ", not jogo._com_painel(), jogo.vila_viva.sei.get("joao", {}).get("dentro"))
		await get_tree().process_frame
		if i % 240 == 0:                        # ele so trabalha perto da camera
			jogo.heroi.levar(jogo.cenario.vaga(m.empreitada.agora().get("alvo", porta) + Vector2(1.6, 2.2)))
		if (bateu[0] > int(a.get("pula", "0")) if a.get("espera", "golpe") == "golpe" else caiu[0] != Grade.NADA):
			break
	jogo._camera_da_tela = true
	print("GPU golpes ", bateu, " agora ", m.empreitada.agora(), " caiu ", caiu)
	_camera(m.empreitada.agora().alvo if a.get("espera", "golpe") == "golpe" else m.objetos.lista[caiu[0]].onde, float(a.get("largura", "7")))
	for i in int(a.get("fotos", "18")):
		await _foto("joao_%02d" % i)
		await _pose()
