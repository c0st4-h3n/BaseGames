extends "res://testes/jogo_base.gd"
## Os vizinhos na tela: o corpo, os caminhos e quem esta onde.

const TODOS := ["capivara", "tatu", "angola", "tamandua", "quati", "arara", "tucano", "sapo", "preguica", "onca", "jabuti", "lobo"]


func _um(id: String) -> Vizinho:
	var v := Vizinho.new()
	add_child(v)
	v.montar(id)
	return v


## Os seis pedacos viram uma malha so, sem perder nada.
func teste_o_corpo_inteiro_e_uma_malha() -> void:
	for id: String in TODOS:
		var v := _um(id)
		_igual(v.find_children("*", "MeshInstance3D", true, false).size(), 1, "%s: malhas" % id)
		var m: ArrayMesh = v._corpo.mesh
		_igual(m.get_surface_count(), 1, "%s: superficies" % id)
		_certo(m.surface_get_array_index_len(0) / 3 > 2500, "%s: triangulos demais sumiram" % id)
		_certo(RenderingServer.mesh_get_surface(m.get_rid(), 0).get("lods", []).size() >= 2, "%s: sem niveis de detalhe" % id)
		v.free()


## Andando, virando e parando, um pe no chao fica onde esta: no maximo 2 cm por pose.
func teste_o_pe_nao_escorrega() -> void:
	for id: String in TODOS:
		var v := _um(id)
		v.levar(Vector2(1, 2), 0.4)
		v.mandar([{faz = &"ir", pontos = PackedVector2Array([Vector2(1, 5), Vector2(4, 6), Vector2(4.5, 3), Vector2(1, 2)])}, {faz = &"virar", giro = 0.0}, {faz = &"clipe", nome = &"acenar"}])
		var antes := []
		var pior := 0.0
		var onde := ""
		var andou := 0.0
		var poses := 0
		var lugar := v.lugar()
		while not v.livre() and poses < 900:
			v.passo()
			poses += 1
			andou += v.lugar().distance_to(lugar)
			lugar = v.lugar()
			var agora := [v.pe_no_mundo(0), v.pe_no_mundo(1)]
			if not antes.is_empty() and v.fazendo() != &"acenar":
				for pe in 2:
					if agora[pe].y < 0.022 and antes[pe].y < 0.022:
						var d := Vector2(agora[pe].x - antes[pe].x, agora[pe].z - antes[pe].z).length()
						if d > pior:
							pior = d
							onde = "%s pe %d pose %d k %d pe %d passagem %d fila %s de %s para %s" % [v.fazendo(), pe, poses, v._k, v._pe, v._passagem, v.fila[0].faz, antes[pe], agora[pe]]
			antes = agora
		_certo(v.livre(), "%s: nao chegou, parou em %s" % [id, v.lugar()])
		_certo(pior < 0.02, "%s: o pe escorregou %.1f cm em %s" % [id, pior * 100, onde])
		var passada := float(v.ficha.passada)
		print("     %-9s %4d poses, %.2f m, pior %.1f cm, volta %.3f de %.3f" % [id, poses, andou, pior * 100, Vizinho.clipe(v._molde, id, &"andar").volta, passada * Vizinho.clipe(v._molde, id, &"andar").n / 12.0])
		v.free()



# ------------------------------------------------------------------ na vila
var Fotos: GDScript = load("res://testes/foto_vizinhos.gd")


## Uma vila com esta gente, na hora pedida do dia (0 a 1; mais que 1 e noite).
func _vila(quem: Array, hora := 0.35, dia := 20) -> VilaViva:
	await _abrir()
	Fotos.povoar(jogo, quem, 2, dia)
	return _na_hora(hora)


func _na_hora(hora: float) -> VilaViva:
	var m: Mundo = jogo.mundo
	m.relogio.passos = int(hora * m.relogio.duracao_dia)
	jogo.vila_viva.refazer()
	return jogo.vila_viva


func _batidas(n: int) -> void:
	for i in n:
		Compasso.n += 1
		Compasso.bateu.emit(Compasso.n)


func teste_abre_com_todos() -> void:
	var vv := await _vila(TODOS)
	_igual(vv.gente.size(), 12, "quantos na tela")
	_batidas(400)
	for id in vv.gente:
		var o: Dictionary = jogo.mundo.vila.onde(id)
		print("     ", id, " ", o, " ", vv.gente[id].lugar(), " ", vv.gente[id].fazendo(), " ", vv.sei[id].fim)
	_fechar()


## Quanto custa: a batida com todos a vista, e com todos longe da camera.
func teste_peso() -> void:
	for h: float in [0.35, 0.6, 0.76, 0.84]:
		var vv := await _vila(TODOS, h, 22)
		_batidas(200)
		for longe in [false, true]:
			Fotos.camera(jogo, Vector2(0, 17) if not longe else Vector2(200, 200), 60.0)
			_batidas(4)
			var t := Time.get_ticks_usec()
			var pior := 0
			for i in 240:
				var a := Time.get_ticks_usec()
				_batidas(1)
				pior = maxi(pior, Time.get_ticks_usec() - a)
			var media := (Time.get_ticks_usec() - t) / 240.0
			print("     hora %.2f %s: %.2f ms por batida (pior %.1f), %.2f ms por quadro" % [h, "longe" if longe else "perto", media / 1000.0, pior / 1000.0, media / 5000.0])
		_fechar()
