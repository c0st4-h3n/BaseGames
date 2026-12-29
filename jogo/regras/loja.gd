class_name Loja
extends RefCounted
## A banca do Quati: o que tem hoje. Aqui cupom compra o que ainda falta de amizade ou de material: e a vantagem de comprar com ele.
## Muda todo dia; no sabado, feira, vem quase o dobro.

const SEMENTES := 4                             ## por pacote
const VALE := 15.0                              ## moedas que cada cupom tira do preco
const METADE := 0.5                             ## ate quanto do preco sai em cupom


## [{tipo: "construcao" | "roupa" | "semente", id, moedas, cupons, resta}]
static func sortear(ajustes: Ajustes, armario: Dictionary, com_roupa: bool, niveis: Dictionary[String, int], dia: int, sorte: RandomNumberGenerator) -> Array[Dictionary]:
	var feira := Calendario.feira(dia)
	var r: Array[Dictionary] = []
	var liberadas: Array[Construcao] = []
	var raras: Array[Construcao] = []
	for c in ajustes.construcoes:
		if c.tipo in ["enfeite", "chao", "movel"] and c.festa == "" and not c.unica and (c.estacao < 0 or c.estacao == Calendario.estacao(dia)):
			(raras if niveis.get(c.morador, 0) < c.nivel else liberadas).append(c)
	for c: Construcao in _tirar(liberadas, 3 if feira else 2, sorte):
		r.append({tipo = "construcao", id = c.id, moedas = maxi(5, roundi(c.preco * METADE)), cupons = ceili(c.preco * (0.8 - METADE) / VALE) + ceili(_soma(c.custa) / 2.0), resta = 2})
	for c: Construcao in _tirar(raras, 2 if feira else (1 if sorte.randf() < 0.5 else 0), sorte):
		r.append({tipo = "construcao", id = c.id, moedas = c.preco, cupons = 2 + 3 * (c.nivel - niveis.get(c.morador, 0)), resta = 1})
	if com_roupa:
		var roupas := ajustes.roupas.filter(func(x: Roupa) -> bool: return not armario.has(x.id))
		for x: Roupa in _tirar(roupas, 2 if feira else 1, sorte):
			r.append({tipo = "roupa", id = x.id, moedas = x.preco, cupons = maxi(1, _soma(x.custa)) + 3 * maxi(0, x.nivel - niveis.get(x.morador, 0)), resta = 1})
	# no fim da estacao ja vende a semente da proxima, para plantar no primeiro dia
	var estacao := Calendario.estacao(dia + (3 if sorte.randf() < 0.7 else 0))
	var plantas := ajustes.cultivos.filter(func(c: Cultivo) -> bool: return c.estacao == estacao)
	for c: Cultivo in _tirar(plantas, 2 if feira else 1, sorte):
		r.append({tipo = "semente", id = c.id, moedas = maxi(1, roundi(c.semente * SEMENTES * 0.7)), cupons = 0, resta = 3})
	return r


static func _soma(custa: Dictionary) -> int:
	var n := 0
	for id: Variant in custa:
		n += custa[id]
	return n


## Sorteia `n` diferentes.
static func _tirar(de: Array, n: int, sorte: RandomNumberGenerator) -> Array:
	var resta := de.duplicate()
	var r := []
	while r.size() < n and not resta.is_empty():
		r.append(resta.pop_at(sorte.randi() % resta.size()))
	return r
