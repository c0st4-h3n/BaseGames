class_name Economia
extends RefCounted
## Dinheiro, mochila e sementes.

var moedas := 0
var mochila: Dictionary[String, int] = {}       ## o que foi colhido
var sementes: Dictionary[String, int] = {}
var terra := 0                                  ## quantos canteiros da para ter
var _ajustes: Ajustes


func _init(ajustes: Ajustes) -> void:
	_ajustes = ajustes
	moedas = ajustes.moedas
	terra = ajustes.canteiros
	for c in ajustes.cultivos:
		mochila[c.id] = 0
		sementes[c.id] = int(ajustes.sementes.get(c.id, 0))


func pagar(preco: int) -> bool:
	if preco > moedas:
		return false
	moedas -= preco
	return true


func na_mochila() -> int:
	return soma(mochila)


## Quanto vale tudo que esta na mochila.
func valor() -> int:
	var v := 0
	for id in mochila:
		v += mochila[id] * _ajustes.cultivo(id).venda
	return v


static func soma(lista: Dictionary[String, int]) -> int:
	var n := 0
	for id in lista:
		n += lista[id]
	return n
