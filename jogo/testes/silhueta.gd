extends "res://testes/jogo_base.gd"
## A pessoa atras de uma casa: quando o recorte claro aparece, onde e quando nao pode aparecer.


func _bater(n: int) -> void:
	for i in n:
		jogo.heroi._bateu(0)


func _por(onde: Vector2) -> float:
	jogo.heroi.levar(onde)
	jogo.ambiente.limite = Rect2(-40, -40, 80, 80)
	jogo.ambiente.seguir(jogo.heroi.position, -1.0)
	return jogo.heroi.escondido()


func _coberto(parte: String) -> bool:
	return jogo.heroi._corpo._vagas[parte].material_overlay != null


func _construir(id: String, perto: Vector2) -> Dictionary:
	var m: Mundo = jogo.mundo
	for p in m.ajustes.pesquisas:
		m.economia.sabe[p.id] = true
	m.economia.pecas[id] = 5
	for raio in 6:
		for y in range(-raio, raio + 1):
			for x in range(-raio, raio + 1):
				var q := Grade.quadrado(perto) + Vector2i(x, y)
				if m.impede(id, q) == "":
					m.construir(id, q, 0)
					return m.obras.em(q)
	return {}


func teste_atras_da_casa() -> void:
	await _abrir()
	var heroi: Personagem = jogo.heroi
	_bater(Silhueta.ESQUENTA)
	_certo(not heroi._silhueta.acesa() and not _coberto("Corpo_cabeca"), "ao ar livre, depois de esquentar, nada a mais e desenhado")
	var casa: Vector2 = jogo.cenario.lugar("Casa")
	_certo(_por(casa + Vector2(0, -2.0)) >= 0.8, "atras da casa quase nada do corpo aparece: %.2f" % heroi.escondido())
	_bater(1)
	_certo(heroi._silhueta.acesa() and _coberto("Corpo_cabeca") and _coberto("Cabelo") and _coberto("tronco"), "o recorte acende no corpo, no cabelo e na roupa")
	_certo(not _coberto("Olhos") and not _coberto("Boca"), "olho e boca ficam dentro da cabeca: nao gastam desenho")
	_bater(3)
	var cor: Color = heroi._silhueta._recheio.get_shader_parameter(&"cor")
	_certo(is_equal_approx(cor.a, Silhueta.DIA[0].a), "em quatro poses ja esta inteiro: %.2f" % cor.a)
	# trocar de roupa e pegar uma coisa na mao com ele aceso
	jogo.mundo.aparencia.veste.cabeca = "gorro"
	jogo.mundo.aparencia.mudou.emit()
	heroi._corpo.na_mao(jogo.mundo.ajustes.itens()["broa"].peca)
	_certo(_coberto("cabeca") and heroi._corpo._solta.material_overlay != null, "roupa nova e o que vai na mao tambem ganham o recorte")
	_certo(_por(casa + Vector2(0, 3.2)) == 0.0, "na frente da casa nada tampa")
	_bater(4)
	_certo(not heroi._silhueta.acesa() and not _coberto("Corpo_cabeca") and heroi._corpo._solta.material_overlay == null, "saiu de tras: some de uma vez e nao gasta mais nada")
	_fechar()


func teste_o_que_tampa_e_o_que_nao() -> void:
	await _abrir()
	var m: Mundo = jogo.mundo
	m.terras.vivas["sul"] = true
	jogo.cenario.viver(m.terras.vivas.keys())
	var longe := Vector2(0, 17)
	_igual(_por(longe), 0.0, "no gramado")
	for id: String in ["moinho", "queijeira", "casa_capivara", "casa_tatu", "banca"]:
		var o := _construir(id, longe)
		_certo(not o.is_empty(), "%s coube" % id)
		var atras := Obras.meio(o) - Vector2(0, o.lado.y * 0.5 + 0.35)
		_certo(_por(atras) >= Silhueta.ACENDE, "atras de %s a pessoa some: %.2f" % [id, jogo.heroi.escondido()])
		_igual(_por(Obras.meio(o) + Vector2(0, o.lado.y * 0.5 + 0.35)), 0.0, "na frente de %s" % id)
		m.retirar(o.q)
		_igual(_por(atras), 0.0, "tiraram %s: nada mais tampa" % id)
	# a cabeca aparece inteira: o recorte nao entra
	for id: String in ["mesa", "forno", "banco", "vaso", "fogueira", "canteiro_rosa", "cerca", "cerca_viva", "caminho_pedra", "esteira"]:
		var o := _construir(id, longe)
		_certo(not o.is_empty(), "%s coube" % id)
		_certo(_por(Obras.meio(o) - Vector2(0, o.lado.y * 0.5 + 0.35)) < Silhueta.APAGA, "atras de %s a pessoa continua aparecendo: %.2f" % [id, jogo.heroi.escondido()])
		m.retirar(o.q)
	# milho alto em volta
	for y in 3:
		for x in 5:
			var q := Grade.quadrado(longe) + Vector2i(x - 2, y)
			m.cultivos.abrir(q)
			m.cultivos.plantar(q, "milho")
			m.cultivos.canteiros[q].idade = 99
			m.mudou_canteiro.emit(q)
	_igual(_por(longe), 0.0, "no meio do milharal")
	for i: Dictionary in jogo.cenario.dados.instancias:
		if i.peca in Cenario.ALTAS and Mapa._na_fazenda(i) and absf(i.x) < 11.0 and absf(i.z) < 8.0 and Vector2(i.x, i.z).distance_to(jogo.cenario.lugar("Casa")) > 6.0:
			_certo(_por(Vector2(i.x, i.z - 0.9)) < Silhueta.APAGA, "arvore se abaixa, nao acende: %.2f" % jogo.heroi.escondido())
	_fechar()


func teste_nao_pisca() -> void:
	var usado := [null]
	var s := Silhueta.new(func(m: Material) -> void: usado[0] = m)
	for i in Silhueta.ESQUENTA:
		_certo(usado[0] != null, "esquentando: desenhada, mas sem cor")
		_igual((usado[0] as ShaderMaterial).get_shader_parameter(&"cor").a, 0.0, "sem cor")
		s.bateu(0.0)
	_igual(usado[0], null, "esquentou")
	s.bateu(0.4)
	_certo(not s.acesa(), "menos da metade escondida: nao acende")
	s.bateu(0.6)
	_certo(s.acesa(), "mais da metade: acende")
	for i in 5:
		s.bateu(0.4)
	_certo(s.acesa(), "no meio do caminho continua como estava")
	for i in 4:
		s.bateu(0.1)
	_certo(not s.acesa() and usado[0] == null, "e apaga quando quase tudo voltou")


## O desenho em si so se ve em foto. Aqui, o que faria a silhueta pintar o proprio corpo, o balao ou a seta.
func teste_marca_na_tela() -> void:
	await _abrir()
	for v: String in jogo.heroi._corpo._vagas:
		_igual(jogo.heroi._corpo._vagas[v].material_override, Materiais.marcada(), "%s marca onde aparece" % v)
	_igual(jogo.oficina._itens.material, Materiais.marcada(), "os baloes")
	_igual(jogo.efeitos._seta.material_override, Materiais.marcada(), "a seta")
	_igual(jogo.vaca._no.material_override, Materiais.marcada(), "e os bichos")
	_certo("stencil_mode write, compare_always, 1" in Materiais.marcada().shader.code, "a massa marcada escreve 1")
	var codigo: String = jogo.heroi._silhueta._recheio.shader.code
	_certo("compare_not_equal, 1" in codigo and "depth_test_inverted" in codigo, "a silhueta so pinta sem a marca e atras de alguma coisa")
	_certo(jogo.heroi._silhueta._recheio.render_priority < jogo.heroi._silhueta._beirada.render_priority, "o recheio inteiro vem antes da beirada")
	var dia: Color = Silhueta.DIA[0]
	Materiais.acender(1.0)
	jogo.heroi._silhueta._pintar(1.0)
	_certo((jogo.heroi._silhueta._recheio.get_shader_parameter(&"cor") as Color).get_luminance() < dia.get_luminance() * 0.8, "de noite ela escurece junto")
	Materiais.acender(0.0)
	_fechar()


func teste_dentro_de_casa() -> void:
	await _abrir()
	_por(jogo.cenario.lugar("Casa") + Vector2(0, -2.0))
	_bater(Silhueta.ESQUENTA + 4)
	_certo(jogo.heroi._silhueta.acesa(), "acesa la fora")
	jogo.por_dentro.entrar(jogo.heroi)
	for i in 200:
		if jogo.por_dentro.aberto:
			break
		await get_tree().process_frame
	_certo(jogo.por_dentro.aberto, "entrou")
	_igual(jogo.heroi.escondido(), 0.0, "dentro do quarto a casa nao tampa ninguem")
	_bater(4)
	_certo(not jogo.heroi._silhueta.acesa(), "e o recorte apaga")
	_fechar()


func teste_quanto_custa() -> void:
	await _abrir()
	var m: Mundo = jogo.mundo
	(load("res://testes/foto_lugar.gd") as GDScript).vila(m)
	jogo.cenario.viver(m.terras.vivas.keys())
	jogo.oficina.refazer()
	_por(jogo.cenario.lugar("Casa") + Vector2(0, -2.0))
	var t := Time.get_ticks_usec()
	for i in 200:
		jogo.heroi.escondido()
	var cada := (Time.get_ticks_usec() - t) / 200.0
	print("   com %d obras, %d pecas grandes: %.0f us por pose" % [m.obras.feitas.size(), jogo.cenario.escondido._pecas.size(), cada])
	var mais := 0
	jogo.heroi._corpo.cobrir(Materiais.fresca())
	for v: MeshInstance3D in jogo.heroi._corpo._vagas.values():
		mais += 2 if v.visible and v.material_overlay != null else 0       # recheio e beirada
	print("   a silhueta acesa desenha mais %d vezes" % mais)
	_certo(mais <= 24, "e so enquanto esta escondida")
	_certo(cada < 2000.0, "a conta cabe na pose: %.0f us" % cada)
	_fechar()


## Ao abrir, um grao de cada feitio de malha, com nenhuma, uma e varias luzes, na frente da camera: assim o primeiro balao ja nasce claro.
func teste_esquenta_ao_abrir() -> void:
	await _abrir()
	var e: Esquenta = jogo.efeitos.find_children("*", "Esquenta", false, false)[0] if not jogo.efeitos.find_children("*", "Esquenta", false, false).is_empty() else null
	_certo(e != null, "esta la quando o jogo abre")
	if e == null:
		_fechar()
		return
	e._process(0.0)
	var camera := get_viewport().get_camera_3d()
	var luzes := e.find_children("*", "OmniLight3D", false, false)
	var tem := {}
	for no in e.graos:
		_certo(camera.is_position_in_frustum(no.global_position), "a camera ve, senao nada e compilado: %s, de %s a %s" % [camera.to_local(no.global_position), camera.near, camera.far])
		_certo(no.material_override == Materiais.marcada(), "com o material dos baloes")
		var perto := luzes.filter(func(l: OmniLight3D) -> bool: return l.global_position.distance_to(no.global_position) < l.omni_range).size()
		tem["%d %d" % [(no.multimesh.mesh as ArrayMesh).surface_get_format(0), perto]] = true
	for peca in jogo.efeitos._malhas:
		for n in 3:
			_certo(tem.has("%d %d" % [(jogo.efeitos._malhas[peca] as ArrayMesh).surface_get_format(0), n]), "%s com %d luzes" % [peca, n])
	get_viewport().disable_3d = true
	await _quadros(Esquenta.QUADROS + 5)
	_certo(is_instance_valid(e), "com o mundo apagado nada e desenhado: espera")
	get_viewport().disable_3d = false
	await _quadros(Esquenta.QUADROS + 5)
	_certo(not is_instance_valid(e), "e some sozinho")
	_fechar()
