class_name Cultivos
extends RefCounted
## Os canteiros e o que cresce neles. Planta sem agua nao cresce naquele dia, mas nao morre.

## quadrado -> {cultivo: String ("" = vazio), idade: int (dias regados), molhado: bool}
var canteiros: Dictionary[Vector2i, Dictionary] = {}
var _ajustes: Ajustes


func _init(ajustes: Ajustes) -> void:
	_ajustes = ajustes


func abrir(q: Vector2i) -> void:
	canteiros[q] = {cultivo = "", idade = 0, molhado = false}


func tem(q: Vector2i) -> bool:
	return canteiros.has(q)


func vazio(q: Vector2i) -> bool:
	return tem(q) and canteiros[q].cultivo == ""


func pronto(q: Vector2i) -> bool:
	return tem(q) and not vazio(q) and canteiros[q].idade >= _ajustes.cultivo(canteiros[q].cultivo).dias


func com_sede(q: Vector2i) -> bool:
	return tem(q) and not vazio(q) and not pronto(q) and not canteiros[q].molhado


func plantar(q: Vector2i, id: String) -> void:
	canteiros[q].cultivo = id
	canteiros[q].idade = 0


func regar(q: Vector2i) -> void:
	canteiros[q].molhado = true


## Tira a planta e diz qual era.
func colher(q: Vector2i) -> String:
	var id: String = canteiros[q].cultivo
	canteiros[q].cultivo = ""
	canteiros[q].idade = 0
	return id


## A virada do dia. Devolve {cresceram, prontos, com_sede}.
func virar() -> Dictionary:
	var r := {cresceram = 0, prontos = 0, com_sede = 0}
	for q in canteiros:
		var c := canteiros[q]
		if com_sede(q):
			r.com_sede += 1
		elif c.cultivo != "" and not pronto(q):
			c.idade += 1
			r.cresceram += 1
		c.molhado = false
		if pronto(q):
			r.prontos += 1
	return r
