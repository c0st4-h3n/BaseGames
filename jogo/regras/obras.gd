class_name Obras
extends RefCounted
## O que esta construido em cada quadrado. Cada obra e guardada pelo canto de cima, na esquerda.

const DIRECOES: Array[Vector2i] = [Vector2i.RIGHT, Vector2i.DOWN, Vector2i.LEFT, Vector2i.UP] ## giro 0 a 3
const CAIXOTE := "caixote"
const LABORATORIO := "laboratorio"

## canto -> {id, q, lado: Vector2i, giro, cor (indice em roupas.json: cores, ou -1), rachada, entrada, saida, receita, falta, itens}
## So quando existe: `so` (a unica receita que a maquina faz), `hoje` e `cota` (lugar de trabalho: quanto a familia faz no dia e quanto ainda sai),
## `ultima` (receita que terminou por ultimo), `vez` (de qual saida e a vez) e `caida` (cerca ou enfeite, durante a noite).
var feitas: Dictionary[Vector2i, Dictionary] = {}
var _onde: Dictionary[Vector2i, Vector2i] = {}  ## quadrado -> canto


static func nova(id: String, q: Vector2i, lado: Vector2i, giro := 0) -> Dictionary:
	return {id = id, q = q, lado = lado, giro = giro, cor = -1, rachada = false, entrada = {}, saida = {}, receita = -1, falta = 0, itens = []}


func por(id: String, q: Vector2i, lado: Vector2i, giro := 0) -> Dictionary:
	var o := nova(id, q, lado, giro)
	feitas[q] = o
	for s in quadrados(q, lado):
		_onde[s] = q
	return o


## Tira do mapa e devolve como estava.
func tirar(q: Vector2i) -> Dictionary:
	var o := em(q)
	if o.is_empty():
		return o
	feitas.erase(o.q)
	for s in quadrados(o.q, o.lado):
		_onde.erase(s)
	return o


## Poe de volta, em outro lugar, uma obra que foi tirada.
func devolver(o: Dictionary, q: Vector2i) -> void:
	o.q = q
	feitas[q] = o
	for s in quadrados(q, o.lado):
		_onde[s] = q


func tem(q: Vector2i) -> bool:
	return _onde.has(q)


## A obra que ocupa este quadrado, ou vazio.
func em(q: Vector2i) -> Dictionary:
	return feitas[_onde[q]] if _onde.has(q) else {}


func id_em(q: Vector2i) -> String:
	return feitas[_onde[q]].id if _onde.has(q) else ""


func todas(id: String) -> Array[Dictionary]:
	var r: Array[Dictionary] = []
	for q in feitas:
		if feitas[q].id == id:
			r.append(feitas[q])
	return r


static func fixa(o: Dictionary) -> bool:
	return o.id in [CAIXOTE, LABORATORIO]


static func quadrados(q: Vector2i, lado: Vector2i) -> Array[Vector2i]:
	var r: Array[Vector2i] = []
	for y in lado.y:
		for x in lado.x:
			r.append(q + Vector2i(x, y))
	return r


## O meio da obra, em metros.
static func meio(o: Dictionary) -> Vector2:
	return meio_de(o.q, o.lado)


static func meio_de(q: Vector2i, lado: Vector2i) -> Vector2:
	return Grade.centro(q) + Vector2(lado - Vector2i.ONE) * 0.5


## Distancia de um ponto ate a beirada da obra, em metros.
static func distancia(o: Dictionary, p: Vector2) -> float:
	var d := (p - meio(o)).abs() - Vector2(o.lado) * 0.5
	return d.max(Vector2.ZERO).length()
