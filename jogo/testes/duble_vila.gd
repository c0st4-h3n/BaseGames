extends Vila
## Faz o papel da vila nos testes da fazenda, so pelo contrato de docs/V1.md: chegada, amizade, banca e cancao. Sem conversa nem presente.
## Quem chega come uma porcao por noite, do que ha de mais barato, e no dia seguinte deixa o que sabe fazer direto na mochila.

const SOBE := [0, 2, 6, 13, 22, 34]             ## quantos dias depois de chegar a amizade passa para cada nivel

var estado := {}                                ## morador -> dia em que chegou
var esperando := ""
var pedidos: Array[Dictionary] = []
var fixo: Dictionary[String, int] = {}          ## amizade na marra, para os testes de receita
var cancao := false
var produz := true
var fez := 0
var _prato := 0                                 ## porcoes que sobraram do que ja esta aberto


func nivel(id: String) -> int:
	if fixo.has(id):
		return fixo[id]
	if not estado.has(id):
		return 0
	var n := 0
	for i in SOBE.size():
		if _relogio.dia - int(estado[id]) >= SOBE[i]:
			n = i
	return n


func chegou(id: String) -> bool:
	return estado.has(id)


func presentes() -> Array:
	return estado.keys()


func dia_de_cancao() -> bool:
	return cancao


func ensinar(id: String, n: int) -> void:
	fixo[id] = n
	mudou.emit()


func virar(_semente: int) -> Dictionary:
	cancao = false
	if not produz:
		return {}
	_prato = 0
	for m in _ajustes.moradores:
		if chegou(m.id) and nivel(m.id) >= 1 and _comer():
			var n := (nivel(m.id) + 1) / 2
			_economia.mochila[m.produz] += n
			fez += n
	for m in _ajustes.moradores:                # um por dia
		if not chegou(m.id) and _relogio.dia >= int(m.chega.get("dia", 0)) and _amizade() >= int(m.chega.get("amizade", 0)):
			estado[m.id] = _relogio.dia
			break
	return {}


func _amizade() -> int:
	var n := 0
	for id: String in estado:
		n += nivel(id)
	return n


func _comer() -> bool:
	if _prato > 0:
		_prato -= 1
		return true
	var melhor := ""
	var menor := INF
	for id in _ajustes.itens():
		var i := _ajustes.itens()[id]
		if i.porcoes > 0 and _economia.total(id) > 0 and float(i.venda) / i.porcoes < menor:
			menor = float(i.venda) / i.porcoes
			melhor = id
	if melhor == "" or not _economia.gastar(melhor, 1):
		return false
	_prato = _ajustes.itens()[melhor].porcoes - 1
	return true


func para_dados() -> Dictionary:
	return {estado = estado.duplicate(), fixo = fixo.duplicate(), cancao = cancao}


func de_dados(d: Variant) -> void:
	if d is Dictionary:
		for id: String in d.get("estado", {}):
			estado[id] = int(d.estado[id])
		for id: String in d.get("fixo", {}):
			fixo[id] = int(d.fixo[id])
		cancao = d.get("cancao", false)


## Um mundo com esta vila no lugar da de verdade.
static func por(m: Mundo) -> Vila:
	var v: Vila = load("res://testes/duble_vila.gd").new(m.ajustes, m.economia, m.relogio, m.obras, m.terras)
	m.trocar_vila(v)
	return v
