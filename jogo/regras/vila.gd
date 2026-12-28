class_name Vila
extends RefCounted
## Os vizinhos: quem ja chegou, a amizade, o que fazem pela vila, pedidos, loja e festas. Nada visual.
## BASE: so os ganchos. O corpo e da frente "regras da vila"; o contrato esta em docs/V1.md.

signal mudou                                    ## bolsa, banca, mesa, amizade ou pedidos
signal fato(nome: StringName, dados: Dictionary)

var _ajustes: Ajustes
var _economia: Economia
var _relogio: Relogio
var _obras: Obras
var _terras: Terras


func _init(ajustes: Ajustes, economia: Economia, relogio: Relogio, obras: Obras, terras: Terras) -> void:
	_ajustes = ajustes
	_economia = economia
	_relogio = relogio
	_obras = obras
	_terras = terras


## Quanta amizade com este vizinho, de 0 a 5. Quem ainda nao chegou: 0.
func nivel(_morador: String) -> int:
	return 0


## A virada do dia. O que aconteceu, para o resumo da manha.
func virar(_semente: int) -> Dictionary:
	return {}


func para_dados() -> Dictionary:
	return {}


func de_dados(_d: Variant) -> void:
	pass
