extends "res://testes/base.gd"
## Enfeites, caminhos e moveis: toda peca da tabela existe, a cor trocavel chega como UV2 e os pontos do json servem.

const PONTOS := "res://arte/enfeites.json"


func _tabela() -> Array:
	return Ajustes.tabela("construcoes").filter(func(c: Dictionary) -> bool: return c.tipo in ["enfeite", "chao", "movel"])


func _pontos() -> Dictionary:
	return JSON.parse_string(FileAccess.get_file_as_string(PONTOS))


## A peca e as partes que se mexem com ela.
func _malhas_de(peca: String, pontos: Dictionary) -> Array[Mesh]:
	var nomes: Array = [peca]
	var mexe: Dictionary = pontos.get(peca, {}).get("mexe", {})
	if not mexe.is_empty():
		nomes.append(mexe.peca)
		nomes.append_array(mexe.get("poses", []))
	var saida: Array[Mesh] = []
	for n: String in nomes:
		if Acervo.tem(n) and Acervo.malha(n) not in saida:
			saida.append(Acervo.malha(n))
	return saida


func teste_toda_peca_existe() -> void:
	var lista := _tabela()
	_certo(lista.size() >= 75, "a tabela tem os enfeites e os moveis")
	for c: Dictionary in lista:
		_certo(Acervo.tem(c.peca), "falta a peca %s (%s)" % [c.peca, c.nome])
	for n: String in ["Cerquinha_branca_poste", "Cerquinha_branca_braco", "Cerca_viva_poste", "Cerca_viva_braco"]:
		_certo(Acervo.tem(n), "falta a peca de emenda " + n)


func teste_um_material_e_cabe_no_quadrado() -> void:
	for c: Dictionary in _tabela():
		if not Acervo.tem(c.peca):
			continue
		var m := Acervo.malha(c.peca)
		_igual(m.get_surface_count(), 1, "%s usa um material so" % c.peca)
		var b := m.get_aabb()
		var meia: float = maxf(maxf(-b.position.x, b.end.x), maxf(-b.position.z, b.end.z))
		_certo(meia <= (0.97 if int(c.get("lado", 1)) == 2 else 0.56), "%s cabe no quadrado (%.2f)" % [c.peca, meia])
		if c.get("parede", false):
			_certo(b.position.y > 0.4 and b.position.z < -0.45, "%s encosta na parede de tras" % c.peca)
		else:
			_certo(absf(b.position.y) < 0.07, "%s toca o chao (%.2f)" % [c.peca, b.position.y])


func teste_cor_trocavel_chega_como_uv2() -> void:
	var pontos := _pontos()
	for c: Dictionary in _tabela():
		if not c.get("cores", false):
			continue
		var troca := 0
		var fica := 0
		for m in _malhas_de(c.peca, pontos):
			var a := m.surface_get_arrays(0)
			var vertices: int = (a[Mesh.ARRAY_VERTEX] as PackedVector3Array).size()
			if a[Mesh.ARRAY_TEX_UV2] == null:
				fica += vertices
				continue
			for uv: Vector2 in a[Mesh.ARRAY_TEX_UV2]:
				if uv.x > 0.95:
					troca += 1
				elif uv.x < 0.05:
					fica += 1
		_certo(troca > 0, "%s marca a parte que troca de cor" % c.peca)
		_certo(fica > 0 or c.peca == "Cerquinha_branca", "%s tem detalhe com cor propria" % c.peca)
		_certo(Color.html_is_valid(pontos.get(c.peca, {}).get("cor", "")), "%s tem cor de fabrica" % c.peca)


func teste_luz_e_partes_que_mexem() -> void:
	var pontos := _pontos()
	for c: Dictionary in _tabela():
		if c.get("luz", false) and c.peca != "Lampiao_novo":
			_igual((pontos.get(c.peca, {}).get("luz", []) as Array).size(), 3, "%s diz onde fica a luz" % c.peca)
			var acesos := 0
			for m in _malhas_de(c.peca, pontos):
				for cor: Color in m.surface_get_arrays(0)[Mesh.ARRAY_COLOR]:
					acesos += int(cor.a < 0.02)
			_certo(acesos > 0, "%s tem parte acesa" % c.peca)
	var mexem := 0
	for peca: String in pontos:
		var x: Dictionary = pontos[peca].get("mexe", {})
		if x.is_empty():
			continue
		mexem += 1
		_certo(x.jeito in ["balanca", "gira", "treme"] and x.eixo in ["x", "y", "z"] and (x.ponto as Array).size() == 3, "%s diz como se mexe" % peca)
		for n: String in [x.peca] + (x.get("poses", []) as Array):
			_certo(Acervo.tem(n), "%s mexe %s, que existe" % [peca, n])
	_certo(mexem >= 12, "pelo menos doze pecas tem vida (%d)" % mexem)
