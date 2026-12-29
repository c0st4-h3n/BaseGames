extends "res://testes/base.gd"
## Toda planta em toda idade, toda colheita e todo item tem a sua malha: nada de cubo cor-de-rosa na roca nem na esteira.

const PRONTA := 900
const MENOR := 500
const SOLTA := 400
const ANTIGAS := {"Abobora_media": 800}         ## ja estava no jogo com este limite, o de arte/exportar/conferir.py

var ajustes: Ajustes = load("res://dados/ajustes.tres")


func _triangulos(m: Mesh) -> int:
	var t := 0
	for s in m.get_surface_count():
		t += (m.surface_get_arrays(s)[Mesh.ARRAY_INDEX] as PackedInt32Array).size() / 3
	return t


## Existe, tem uma superficie so, cabe no limite e traz cor, UV e tangente: sem isso a massinha sai lisa ou preta.
func _boa(peca: String, limite: int) -> bool:
	_certo(Acervo.tem(peca), "falta a malha %s" % peca)
	if not Acervo.tem(peca):
		return false
	var m := Acervo.malha(peca)
	var tem := (m as ArrayMesh).surface_get_format(0) if m is ArrayMesh else 0
	_certo(m.get_surface_count() == 1, "%s com %d superficies" % [peca, m.get_surface_count()])
	_certo(tem & Mesh.ARRAY_FORMAT_COLOR and tem & Mesh.ARRAY_FORMAT_TEX_UV and tem & Mesh.ARRAY_FORMAT_TANGENT, "%s sem cor, UV ou tangente" % peca)
	_certo(_triangulos(m) <= limite, "%s com %d triangulos, passa de %d" % [peca, _triangulos(m), limite])
	return true


func teste_toda_idade_e_colheita_tem_malha() -> void:
	_certo(ajustes.cultivos.size() == 12, "sao 12 plantas, vieram %d" % ajustes.cultivos.size())
	var de_quem := {}
	for c in ajustes.cultivos:
		_igual(c.pecas.size(), c.dias + 1, "%s: uma peca por idade" % c.id)
		_igual(c.escalas.size(), c.pecas.size(), "%s: uma escala por peca" % c.id)
		for i in c.pecas.size():
			var p := c.pecas[i]
			if not _boa(p, PRONTA if i == c.pecas.size() - 1 else ANTIGAS.get(p, MENOR)):
				continue
			_certo(c.pecas.count(p) == 1, "%s: %s repetida, a idade nao muda a cara" % [c.id, p])
			_certo(p == "Semente" or de_quem.get(p, c.id) == c.id, "%s e de %s e de %s" % [p, c.id, de_quem.get(p)])
			de_quem[p] = c.id
			# de pe no meio do quadrado, sem invadir o vizinho
			var a := Acervo.malha(p).get_aabb()
			_certo(maxf(maxf(-a.position.x, a.end.x), maxf(-a.position.z, a.end.z)) * c.escalas[i] <= 0.52, "%s passa do quadrado: %s" % [p, a])
			_certo(a.position.y > -0.1 and a.position.y < 0.03, "%s nasce fora do chao: %.2f" % [p, a.position.y])
		if _boa(c.colhido, SOLTA):
			_no_meio(c.colhido, 0.62)


func teste_todo_item_tem_malha() -> void:
	_certo(ajustes.derivados.size() >= 35, "itens a menos: %d" % ajustes.derivados.size())
	for i in ajustes.derivados:
		if _boa(i.peca, SOLTA):
			_no_meio(i.peca, 0.5)
	for id in ajustes.itens():
		_certo(Acervo.tem(ajustes.itens()[id].peca), "%s sem malha na mao" % id)


## O item gira na esteira e na mao: a origem tem que estar no meio.
func _no_meio(peca: String, maior: float) -> void:
	var a := Acervo.malha(peca).get_aabb()
	_certo(a.get_center().length() < 0.03, "%s fora do centro: %s" % [peca, a.get_center()])
	_certo(a.get_longest_axis_size() >= 0.24 and a.get_longest_axis_size() <= maior, "%s com %.2f m" % [peca, a.get_longest_axis_size()])


## Planta as 12, rega e vira o dia ate colher, com a roca de verdade desenhando cada idade.
func teste_as_doze_crescem_na_roca() -> void:
	var m := Mundo.new(ajustes, Grade.new())
	var no := Cenario.new()
	var roca := Roca.new()
	add_child(no)
	add_child(roca)
	Acervo.faltaram.clear()
	roca.montar(m, no)
	_certo(Acervo.faltaram.is_empty(), "a roca pediu e nao achou: %s" % [Acervo.faltaram.keys()])
	m.economia.terra = ajustes.maximo
	var onde: Dictionary[String, Vector2i] = {}
	for k in ajustes.cultivos.size():
		var c := ajustes.cultivos[k]
		onde[c.id] = Vector2i(17 + k % 6, 12 + k / 6)
		m.economia.sementes[c.id] = 1
		m.relogio.dia = 1 + c.estacao * Calendario.ESTACAO # semente so na estacao dela; quem ja esta na terra continua
		_certo(m.abrir(onde[c.id]) and m.plantar(onde[c.id], c.id), "nao plantou %s" % c.id)
	for dia in 6:
		roca._desenhar()
		var quero := {}
		for c in ajustes.cultivos:
			var p := c.pecas[mini(dia, c.dias)]
			quero[p] = quero.get(p, 0) + 1
		for p: String in quero:
			_igual(roca._lotes[p].visible_instance_count, quero[p], "dia %d, %s na roca" % [dia, p])
			_certo(roca._lotes[p].mesh is ArrayMesh, "dia %d, %s e um cubo" % [dia, p])
		for c in ajustes.cultivos:
			m.regar(onde[c.id])
		m.cultivos.virar()
	for c in ajustes.cultivos:
		_certo(m.colher(onde[c.id]) and m.economia.mochila[c.id] == 1, "nao colheu %s" % c.id)
	roca._desenhar()
	for c in ajustes.cultivos:
		_igual(roca._lotes[c.pecas[-1]].visible_instance_count, 0, "%s colhida continua na roca" % c.id)
	roca.free()
	no.free()


## Se um nome for trocado, isto aqui tem que acusar em vez de passar calado.
func teste_nome_errado_acusa() -> void:
	_certo(not Acervo.tem("Item_que_nao_existe"), "achou o que nao existe")
	_certo(Acervo.malha("Item_que_nao_existe") is BoxMesh and Acervo.faltaram.has("Item_que_nao_existe"), "o cubo de quem falta nao foi anotado")
	Acervo.faltaram.erase("Item_que_nao_existe")
	Acervo._malhas.erase("Item_que_nao_existe")
