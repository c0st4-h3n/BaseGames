class_name Opcoes
extends RefCounted
## O que a pessoa escolheu nos ajustes. Fica fora da partida: recomecar a fazenda nao apaga.

const CAMINHO := "user://opcoes.cfg"

## chave, nome, rotulos, valores, qual vale no comeco
const LISTA := [
	[&"passos", "Andar", ["Liso", "Em passos"], [false, true], 0],
	[&"poses", "Poses por segundo", ["8", "12", "15"], [8.0, 12.0, 15.0], 1],
	[&"desfoque", "Desfoque de maquete", ["Ligado", "Desligado"], [true, false], 0],
]

var valores: Dictionary[StringName, Variant] = {}


func _init() -> void:
	var c := ConfigFile.new()
	c.load(CAMINHO)
	for o: Array in LISTA:
		var v: Variant = c.get_value("ajustes", String(o[0]), o[3][o[4]])
		valores[o[0]] = v if v in o[3] else o[3][o[4]]


func mudar(chave: StringName, valor: Variant) -> void:
	valores[chave] = valor
	var c := ConfigFile.new()
	for k in valores:
		c.set_value("ajustes", String(k), valores[k])
	c.save(CAMINHO)
