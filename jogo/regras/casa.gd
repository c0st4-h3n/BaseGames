class_name Casa
extends RefCounted
## A casa da pessoa por dentro: onde esta cada movel e a cor dele. Nada visual.
## BASE: so os ganchos. O contrato esta em docs/V1.md.

const TAMANHO := Vector2i(8, 6)

signal mudou

var moveis: Dictionary[Vector2i, Dictionary] = {} ## canto -> {id, q, giro, cor}
var _ajustes: Ajustes
var _economia: Economia


func _init(ajustes: Ajustes, economia: Economia) -> void:
	_ajustes = ajustes
	_economia = economia


func para_dados() -> Dictionary:
	return {}


func de_dados(_d: Variant) -> void:
	pass
