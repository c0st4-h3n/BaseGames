class_name Praca
extends Node3D
## A praca da vila: a comida de verdade em cima da mesa, o que os vizinhos deixaram na banca, o enfeite da festa em volta da mesa
## e o portao na estrada. A mesa e a banca sao obras comuns, da Oficina; aqui vai o que muda em cima delas.
##
## montar(mundo, cenario), ligar(mundo), refazer()
## luzes()       [lugar, alcance] do portao e da festa, para a Oficina juntar com as dela
## pratos(vila)  o item de cada um dos seis pratos: divide os lugares entre as comidas, ate acabar o que tem

const PRATO := 0.34                             ## metros da comida em cima do prato
const PRODUTO := 0.42

var mundo: Mundo
var _lotes := Lotes.new()
var _antes := []
var _portao := Vector2.ZERO


func montar(de: Mundo, cenario: Cenario) -> void:
	mundo = de
	_lotes.malhas = Acervo.malhas()
	add_child(_lotes)
	var l: Dictionary = cenario.dados.get("lugares", {})
	if l.has("portao"):
		_portao = Vector2(l.portao[0], l.portao[1])
		for b in Mapa.barras_de({peca = "Portao", x = _portao.x, y = 0.0, z = _portao.y, giro = 0.0, escala = 1.0}):
			cenario.barrar("Portao", b.centro, b.meia, b.giro)
		cenario.escondido.por("Portao", _lotes.malhas["Portao"], Transform3D(Basis.IDENTITY, Vector3(_portao.x, 0, _portao.y)), true)


func ligar(de: Mundo) -> void:
	if mundo.mudou_bolsa.is_connected(_conferir):
		mundo.mudou_bolsa.disconnect(_conferir)
		mundo.virou_dia.disconnect(_virou)
	mundo = de
	mundo.mudou_bolsa.connect(_conferir)
	mundo.virou_dia.connect(_virou)


func _virou(_r: Dictionary) -> void:
	refazer()


## So mexe se a mesa, a banca ou a festa mudaram: a bolsa avisa a cada moeda.
func _conferir() -> void:
	if _retrato() != _antes:
		refazer()


func _retrato() -> Array:
	var v := mundo.vila
	return [v.mesa.duplicate(), v.banca.duplicate(), v.festa.get("id", "")]


func refazer() -> void:
	_antes = _retrato()
	_lotes.comecar()
	if _portao != Vector2.ZERO:
		_lotes.por("Portao", Transform3D(Basis.IDENTITY, Vector3(_portao.x, 0, _portao.y)))
	var casas := Oficina.tabela("casas")
	for o in mundo.obras.todas("mesa"):
		var c := Obras.meio(o)
		var festa: String = "Festa_" + str(mundo.vila.festa.get("id", ""))
		if Acervo.tem(festa):
			_lotes.por(festa, Transform3D(Basis.IDENTITY, Vector3(c.x, 0, c.y)))
		_servir(pratos(mundo.vila), casas.mesa.pratos, c, PRATO)
	for o in mundo.obras.todas("banca"):
		_servir(_repartir(mundo.vila.banca, casas.banca.lugares.size()), casas.banca.lugares, Obras.meio(o), PRODUTO)
	_lotes.terminar()


func _servir(quais: Array[String], lugares: Array, c: Vector2, tamanho: float) -> void:
	var itens := mundo.ajustes.itens()
	for k in quais.size():
		var peca := itens[quais[k]].peca
		var p := Oficina.vetor(lugares[k])
		var e := Acervo.caber(peca, tamanho)
		_lotes.por(peca, Transform3D(Basis(Vector3.UP, (k * 7 % 5 - 2) * 0.22).scaled(Vector3.ONE * e), Vector3(c.x + p.x, p.y - Acervo.caixa(peca).position.y * e, c.y + p.z)))


static func pratos(vila: Vila) -> Array[String]:
	return _repartir(vila.mesa, 6)


## Um de cada, depois mais um de cada, ate encher os lugares ou acabar.
static func _repartir(tem: Dictionary, lugares: int) -> Array[String]:
	var r: Array[String] = []
	var vez := 0
	while r.size() < lugares:
		var pos := r.size()
		for id: String in tem:
			if int(tem[id]) > vez and r.size() < lugares:
				r.append(id)
		if r.size() == pos:
			break
		vez += 1
	return r


func luzes() -> Array:
	var r := []
	if _portao != Vector2.ZERO:
		for p: Array in Oficina.tabela("casas").portao.luz:
			r.append([Vector3(_portao.x, 0, _portao.y) + Oficina.vetor(p), 3.0])
	if not mundo.vila.festa.is_empty():
		for o in mundo.obras.todas("mesa"):
			var c := Obras.meio(o)
			r.append([Vector3(c.x, 2.0, c.y + 0.4), 5.0])
	return r
