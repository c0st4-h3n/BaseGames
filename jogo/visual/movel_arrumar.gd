class_name MovelArrumar
extends RefCounted
## Mexer nos moveis e poder voltar atras. Quem decide se cabe e a `Casa`; aqui so entram a porta e a janela, que ela nao conhece.
## Voltar nunca perde nem inventa peca nem tinta: o que se comprou no meio continua da pessoa.

const VOLTAS := 40
const CAMPOS: Array[StringName] = [&"papel", &"piso", &"cor"]

var mundo: Mundo
var casa: Casa
var _antes: Array[Dictionary] = []              ## {casa, tintas, campos}
var _tintas := 0                                ## quantas foram gastas desde que abriu


func _init(de: Mundo) -> void:
	mundo = de
	casa = de.casa


## Por que nao cabe aqui. `menos` = a peca que esta mudando de lugar, que nao atrapalha a si mesma.
func impede(id: String, q: Vector2i, menos := {}) -> String:
	var c := mundo.ajustes.construcao(id)
	if c == null:
		return "Isso não existe."
	var quarto: Dictionary = _pontos()
	if c.parede and q.y == 0:
		if q.x in quarto.coluna_porta:
			return "Aí é a porta."
		if q.x in quarto.colunas_janela:
			return "Aí é a janela."
	if not c.parede and not c.plano and q.y == 0 and q.x in quarto.coluna_porta:
		return "Deixe a porta livre."
	if menos.is_empty():
		return casa.impede(id, q)
	var camada := casa._camada(c)
	camada.erase(menos.q)
	var r := casa.impede(id, q)
	camada[menos.q] = menos
	return r


static var _quarto := {}
static func _pontos() -> Dictionary:
	if _quarto.is_empty():
		_quarto = JSON.parse_string(FileAccess.get_file_as_string("res://arte/casas.json")).quarto
		for k: String in ["coluna_porta", "colunas_janela"]:
			_quarto[k] = (_quarto[k] as Array).map(func(v: float) -> int: return int(v))
	return _quarto


## O quadrado livre mais perto deste. `Casa.NADA` quando nao cabe em lugar nenhum.
func perto(id: String, q: Vector2i) -> Vector2i:
	var melhor := Casa.NADA
	var menor := INF
	for y in Casa.TAMANHO.y:
		for x in Casa.TAMANHO.x:
			var s := Vector2i(x, y)
			var d := Vector2(s - q).length()
			if d < menor and impede(id, s) == "":
				menor = d
				melhor = s
	return melhor


func _lembrar() -> void:
	var campos := {}
	for c in CAMPOS:
		if c in casa:
			campos[c] = casa.get(c)
	_antes.append({casa = casa.para_dados(), tintas = _tintas, campos = campos})
	if _antes.size() > VOLTAS:
		_antes.pop_front()


## Faz `o_que` guardando como estava. Se nao deu, nao guarda nada.
func _fazer(o_que: Callable) -> bool:
	_lembrar()
	if o_que.call():
		return true
	_antes.pop_back()
	return false


func por(id: String, q: Vector2i, giro: int) -> bool:
	return impede(id, q) == "" and _fazer(casa.por.bind(id, q, giro))


func mover(de: Dictionary, para: Vector2i, giro := -1) -> bool:
	if de.is_empty() or (para == de.q and giro in [-1, de.giro]) or impede(de.id, para, de) != "":
		return false
	return _fazer(casa.mover.bind(de.q, para, giro))


func guardar(q: Vector2i) -> bool:
	return _fazer(casa.tirar.bind(q))


func pintar(q: Vector2i, cor: int) -> bool:
	if not _fazer(casa.pintar.bind(q, cor)):
		return false
	if cor >= 0:
		_tintas += 1
		mundo.mudou_bolsa.emit()
	return true


## Papel, piso ou cor da parede: de graca. Falso enquanto a regra nao tiver o campo.
func escolher(campo: StringName, valor: int) -> bool:
	if not campo in casa or casa.get(campo) == valor:
		return false
	return _fazer(func() -> bool:
		casa.set(campo, valor)
		casa.mudou.emit()
		return true)


func pode_voltar() -> bool:
	return not _antes.is_empty()


func voltar() -> bool:
	if _antes.is_empty():
		return false
	var a: Dictionary = _antes.pop_back()
	var pecas := mundo.economia.pecas
	# o total de cada movel, na mao e no quarto, nao muda por voltar
	var total := {}
	for m in casa.todos():
		total[m.id] = total.get(m.id, 0) + 1
	for id: String in total:
		total[id] += pecas.get(id, 0)
	for m: Dictionary in a.casa.moveis:
		if not total.has(m.id):
			total[m.id] = pecas.get(m.id, 0)
	casa.de_dados(a.casa)
	for id: String in total:
		pecas[id] = total[id]
	for m in casa.todos():
		pecas[m.id] -= 1
	mundo.economia.mochila["tinta"] = mundo.economia.mochila.get("tinta", 0) + _tintas - int(a.tintas)
	_tintas = a.tintas
	for c: StringName in a.campos:
		casa.set(c, a.campos[c])
	casa.mudou.emit()
	mundo.mudou_bolsa.emit()
	return true


func esquecer() -> void:
	_antes.clear()
	_tintas = 0
