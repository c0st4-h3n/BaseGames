class_name Casa
extends RefCounted
## A casa da pessoa por dentro: onde esta cada movel e a cor dele. Nada visual.
## Tres camadas, para um quadro caber na parede em cima do sofa, e o sofa em cima do tapete.
## A fileira 0 e a da parede do fundo. As pecas vem de `economia.pecas`, como as de fora.

const TAMANHO := Vector2i(8, 6)
const ENTRADA: Array[Vector2i] = [Vector2i(6, 0)] ## embaixo da porta, que fica na parede do fundo: so tapete
const PAPEIS := 6                               ## desenhos de papel de parede
const PISOS := 6
const NADA := Vector2i(-1, -1)

signal mudou

## canto -> {id, q, lado: Vector2i, giro: 0 a 3, cor: indice ou -1}
var moveis: Dictionary[Vector2i, Dictionary] = {}
var tapetes: Dictionary[Vector2i, Dictionary] = {} ## embaixo de tudo
var paredes: Dictionary[Vector2i, Dictionary] = {} ## na parede do fundo
var papel := 0: set = _por_papel                ## desenho da parede, de 0 a PAPEIS - 1. Trocar e de graca
var cor := -1: set = _por_cor                   ## da parede: indice em `cores`, ou -1 = a de fabrica
var piso := 0: set = _por_piso
var _ajustes: Ajustes
var _economia: Economia


func _init(ajustes: Ajustes, economia: Economia) -> void:
	_ajustes = ajustes
	_economia = economia


func _por_papel(v: int) -> void:
	papel = clampi(v, 0, PAPEIS - 1)


func _por_cor(v: int) -> void:
	cor = clampi(v, -1, Ajustes.aparencias().cores.size() - 1)


func _por_piso(v: int) -> void:
	piso = clampi(v, 0, PISOS - 1)


## Todas as pecas, do chao para a parede: e a ordem de desenhar.
func todos() -> Array[Dictionary]:
	var r: Array[Dictionary] = []
	for c: Dictionary in [tapetes, moveis, paredes]:
		r.append_array(c.values())
	return r


func _camada(c: Construcao) -> Dictionary[Vector2i, Dictionary]:
	return tapetes if c.plano else (paredes if c.parede else moveis)


## A peca que ocupa este quadrado nesta camada, ou vazio.
static func _em(camada: Dictionary[Vector2i, Dictionary], q: Vector2i) -> Dictionary:
	for canto in camada:
		if Rect2i(canto, camada[canto].lado).has_point(q):
			return camada[canto]
	return {}


## O que se pega tocando neste quadrado: o movel, senao o quadro da parede, senao o tapete.
func em(q: Vector2i) -> Dictionary:
	for c: Dictionary[Vector2i, Dictionary] in [moveis, paredes, tapetes]:
		var m := _em(c, q)
		if not m.is_empty():
			return m
	return {}


## Da para andar aqui dentro.
func pisa(q: Vector2i) -> bool:
	return Rect2i(Vector2i.ZERO, TAMANHO).has_point(q) and _em(moveis, q).is_empty()


## Por que nao da para por aqui. Vazio quando da.
func impede(id: String, q: Vector2i) -> String:
	var c := _ajustes.construcao(id)
	if c == null or c.tipo != "movel" or c.lado < 1:
		return "Isso não é de dentro de casa."
	if c.parede and q.y != 0:
		return "Este vai na parede do fundo."
	var camada := _camada(c)
	for s in Obras.quadrados(q, Vector2i.ONE * c.lado):
		if not Rect2i(Vector2i.ZERO, TAMANHO).has_point(s):
			return "Aqui não cabe."
		if ENTRADA.has(s) and not c.plano:
			return "Precisa ficar livre para entrar."
		if not _em(camada, s).is_empty():
			return "Aqui já tem um tapete." if c.plano else "Aqui já tem um móvel."
	return ""


func por(id: String, q: Vector2i, giro := 0) -> bool:
	if _economia.pecas.get(id, 0) <= 0 or impede(id, q) != "":
		return false
	_economia.pecas[id] -= 1
	_por(id, q, giro, -1)
	mudou.emit()
	return true


func _por(id: String, q: Vector2i, giro: int, cor: int) -> void:
	var c := _ajustes.construcao(id)
	_camada(c)[q] = {id = id, q = q, lado = Vector2i.ONE * c.lado, giro = posmod(giro, 4), cor = cor}


## Guarda a peca de volta. A cor se perde, como na tinta de verdade.
func tirar(q: Vector2i) -> bool:
	var m := em(q)
	if m.is_empty():
		return false
	_camada(_ajustes.construcao(m.id)).erase(m.q)
	_economia.pecas[m.id] += 1
	mudou.emit()
	return true


## De graca, com a cor. giro -1 = o de antes. Tambem serve para so girar.
func mover(de: Vector2i, para: Vector2i, giro := -1) -> bool:
	var m := em(de)
	if m.is_empty():
		return false
	var camada := _camada(_ajustes.construcao(m.id))
	camada.erase(m.q)
	if impede(m.id, para) != "":
		camada[m.q] = m
		return false
	_por(m.id, para, m.giro if giro < 0 else giro, m.cor)
	mudou.emit()
	return true


func pode_pintar(q: Vector2i, cor: int) -> bool:
	var m := em(q)
	return not m.is_empty() and _ajustes.construcao(m.id).cores and cor >= -1 and cor < Ajustes.aparencias().cores.size() and cor != m.cor \
		and (cor == -1 or _economia.total("tinta") > 0)


## Gasta uma tinta. Voltar para a cor de fabrica (-1) e de graca.
func pintar(q: Vector2i, cor: int) -> bool:
	if not pode_pintar(q, cor):
		return false
	if cor >= 0:
		_economia.gastar("tinta", 1)
	em(q).cor = cor
	mudou.emit()
	return true


func para_dados() -> Dictionary:
	return {papel = papel, cor = cor, piso = piso, moveis = todos().map(func(m: Dictionary) -> Dictionary: return {id = m.id, q = [m.q.x, m.q.y], giro = m.giro, cor = m.cor})}


## O que nao couber mais volta para a mao, e nao some.
func de_dados(d: Variant) -> void:
	moveis.clear()
	tapetes.clear()
	paredes.clear()
	papel = Mundo.numero(d.get("papel")) if d is Dictionary else 0
	cor = Mundo.numero(d.get("cor"), -1) if d is Dictionary else -1
	piso = Mundo.numero(d.get("piso")) if d is Dictionary else 0
	if not d is Dictionary or not d.get("moveis") is Array:
		return
	for x: Variant in d.moveis:
		if not x is Dictionary:
			continue
		var c := _ajustes.construcao(str(x.get("id")))
		if c == null or c.tipo != "movel":
			continue
		var l: Variant = x.get("q")
		var q := Vector2i(Mundo.numero(l[0], -1), Mundo.numero(l[1], -1)) if l is Array and l.size() == 2 else NADA
		if impede(c.id, q) != "":
			_economia.pecas[c.id] += 1
			continue
		_por(c.id, q, Mundo.numero(x.get("giro")), clampi(Mundo.numero(x.get("cor"), -1), -1, Ajustes.aparencias().cores.size() - 1) if c.cores else -1)
