class_name Economia
extends RefCounted
## Dinheiro, mochila, caixote, sementes, pecas de construir e o que ja se sabe fazer.

var moedas := 0
var mochila: Dictionary[String, int] = {}       ## o que a pessoa carrega
var caixote: Dictionary[String, int] = {}       ## o que a esteira leva e traz
var sementes: Dictionary[String, int] = {}
var pecas: Dictionary[String, int] = {}         ## compradas e ainda nao postas na grade
var sabe: Dictionary[String, bool] = {}         ## pesquisas feitas
var terra := 0                                  ## quantos canteiros da para ter
var _ajustes: Ajustes


func _init(ajustes: Ajustes) -> void:
	_ajustes = ajustes
	moedas = ajustes.moedas
	terra = ajustes.canteiros
	for id in ajustes.itens():
		mochila[id] = 0
		caixote[id] = 0
	for c in ajustes.cultivos:
		sementes[c.id] = int(ajustes.sementes.get(c.id, 0))
	for c in ajustes.construcoes:
		pecas[c.id] = int(ajustes.pecas.get(c.id, 0))


func pagar(preco: int) -> bool:
	if preco > moedas:
		return false
	moedas -= preco
	return true


func na_mochila() -> int:
	return soma(mochila)


## Quanto a pessoa tem de um item, na mochila e no caixote.
func total(id: String) -> int:
	return mochila.get(id, 0) + caixote.get(id, 0)


## Tira primeiro da mochila.
func gastar(id: String, n: int) -> bool:
	if n <= 0 or total(id) < n:
		return false
	var da_mochila := mini(n, mochila[id])
	mochila[id] -= da_mochila
	caixote[id] -= n - da_mochila
	return true


## Tem tudo desta lista? {item: quantos}
func tem_itens(lista: Dictionary) -> bool:
	for id: String in lista:
		if total(id) < int(lista[id]):
			return false
	return true


## Tira tudo desta lista, ou nada.
func gastar_itens(lista: Dictionary) -> bool:
	if not tem_itens(lista):
		return false
	for id: String in lista:
		gastar(id, int(lista[id]))
	return true


## Quanto vale tudo que da para vender agora.
func valor() -> int:
	var v := 0
	for id in mochila:
		v += total(id) * _ajustes.itens()[id].venda
	return v


## O que falta saber para usar uma construcao. Vazio quando ja pode.
func falta_saber(c: Construcao) -> String:
	return c.pesquisa if c.pesquisa != "" and not sabe.get(c.pesquisa, false) else ""


static func soma(lista: Dictionary) -> int:
	var n := 0
	for id in lista:
		n += lista[id]
	return n


## 7650 -> "7.650"
static func milhar(n: int) -> String:
	var t := str(absi(n))
	for i in range(t.length() - 3, 0, -3):
		t = t.insert(i, ".")
	return ("-" if n < 0 else "") + t
