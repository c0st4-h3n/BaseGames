class_name Aparencia
extends RefCounted
## O personagem da pessoa: corpo, rosto, cabelo, o que veste e o que tem no armario. Nada visual.
## BASE: so os ganchos. O contrato esta em docs/V1.md.

signal mudou

var _ajustes: Ajustes
var _economia: Economia


func _init(ajustes: Ajustes, economia: Economia) -> void:
	_ajustes = ajustes
	_economia = economia


func para_dados() -> Dictionary:
	return {}


func de_dados(_d: Variant) -> void:
	pass
