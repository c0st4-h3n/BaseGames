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

