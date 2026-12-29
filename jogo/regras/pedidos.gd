class_name Pedidos
extends RefCounted
## Sorteia o pedido de um vizinho e a encomenda da cidade, sempre com coisa que da para arranjar a tempo:
## o que ja esta guardado, o que se planta nesta estacao, ou o que as maquinas desta fazenda fazem com receita ja aprendida.

const PAGA := 1.5                               ## vezes o preco de venda
const PAGA_CIDADE := 1.8
const NAO_DA := Vector3i(-1, 0, 0)
const PESO := {&"ama": 5.0, &"gosta": 3.0, &"normal": 1.0, &"nao_curte": 0.0}

var _ajustes: Ajustes
var _economia: Economia
var _obras: Obras
var _fazem: Dictionary[String, Array] = {}      ## item -> receitas de que ele sai


func _init(ajustes: Ajustes, economia: Economia, obras: Obras) -> void:
	_ajustes = ajustes
	_economia = economia
	_obras = obras
	for r in ajustes.receitas:
		_fazem.get_or_add(r.sai, []).append(r)


## {de, item, n, ate, prazo, moedas, premio, texto}, ou vazio. niveis = quem mora aqui e com quanta amizade.
func de_vizinho(m: Morador, dia: int, niveis: Dictionary[String, int], recentes: Array, sorte: RandomNumberGenerator) -> Dictionary:
	var verba := minf(24.0 + dia * 3.2, 260.0) * sorte.randf_range(0.7, 1.3)
	var a := _sortear(m, dia, niveis, recentes, verba, 12, _economia.terra / 3, 2, 4, sorte)
	if a.is_empty():
		return {}
	a.de = m.id
	a.moedas = maxi(1, roundi(a.n * _ajustes.itens()[a.item].venda * PAGA * sorte.randf_range(0.95, 1.1)))
	a.ate = dia + a.prazo
	a.premio = {m.produz: 1} if sorte.randf() < 0.35 else {}
	return a


## Encomenda grande: {item, n, moedas, ate, prazo, aceita}. `ate` e ate quando ela espera um selo; aceita, vira o dia da entrega.
func da_cidade(dia: int, niveis: Dictionary[String, int], recentes: Array, sorte: RandomNumberGenerator) -> Dictionary:
	var verba := minf(60.0 + dia * 6.0, 500.0) * sorte.randf_range(0.8, 1.2)
	var a := _sortear(null, dia, niveis, recentes, verba, 30, _economia.terra * 4 / 5, 5, 7, sorte)
	if a.is_empty():
		return {}
	a.moedas = roundi(a.n * _ajustes.itens()[a.item].venda * PAGA_CIDADE)
	a.ate = dia + 3
	a.aceita = false
	return a


func _sortear(m: Morador, dia: int, niveis: Dictionary[String, int], recentes: Array, verba: float, maximo: int, roca: int, de: int, ate: int, sorte: RandomNumberGenerator) -> Dictionary:
	var estacao := Calendario.estacao(dia)
	var ids: Array[String] = []
	var pesos := PackedFloat32Array()
	for id in _ajustes.itens():
		var i := _ajustes.itens()[id]
		if i.venda <= 0 or (m != null and (id == m.produz)):
			continue
		var p: float = PESO[gosto(m, id)] if m != null else (2.0 if i.grupo == "feito" else 1.0)
		if i.grupo == "vila":
			if niveis.get(i.de, 0) < 1 or (m == null and id in ["selo", "cupom"]):
				continue                        # so pedem do que ja tem vizinho que faz. A cidade nao quer selo nem cupom daqui
			p = minf(p, 1.0) * (0.8 if m != null else 0.3)
		if recentes.has(id):
			p *= 0.15
		if p > 0.0:
			ids.append(id)
			pesos.append(p)
	while not ids.is_empty():
		var k := sorte.rand_weighted(pesos)
		var id := ids[k]
		var i := _ajustes.itens()[id]
		var n := clampi(roundi(verba / i.venda), 1, maximo)
		if i.grupo == "vila":
			n = mini(n, 2 if m != null else 5 * Vila.rende(niveis[i.de], false))
		while n > 0:
			var e := esforco(id, n, estacao, niveis)
			if e != NAO_DA and e.x <= roca:
				var prazo := maxi(sorte.randi_range(de, ate), e.y)
				if e.z <= (prazo - 1) * _ajustes.dia and prazo <= ate:
					return {item = id, n = n, prazo = prazo}
			n = n / 2 if n > 3 else n - 1       # grande demais para esta fazenda: tenta menos
		ids.remove_at(k)
		pesos.remove_at(k)
	return {}


## O que custa arranjar n deste item com o que a fazenda tem hoje: (canteiros para plantar, dias de espera, segundos de maquina).
## NAO_DA quando nao ha como.
func esforco(item: String, n: int, estacao: int, niveis: Dictionary[String, int]) -> Vector3i:
	var tem := {}
	for id in _economia.mochila:
		tem[id] = _economia.total(id)
	var maquinas := {}
	for q in _obras.feitas:
		maquinas[_obras.feitas[q].id] = true
	return _custo(item, n, estacao, niveis, tem, maquinas, 0)


## `tem` e gasto no caminho, para o mesmo milho nao servir duas vezes.
func _custo(item: String, n: int, estacao: int, niveis: Dictionary[String, int], tem: Dictionary, maquinas: Dictionary, fundo: int) -> Vector3i:
	var usa := mini(tem.get(item, 0), n)
	tem[item] = tem.get(item, 0) - usa
	n -= usa
	if n == 0:
		return Vector3i.ZERO
	var c := _ajustes.cultivo(item)
	if c != null:
		return Vector3i(n, c.dias, 0) if c.estacao == estacao else NAO_DA
	var i := _ajustes.itens()[item]
	if i.grupo == "vila":                       # o vizinho faz todo dia, se jantar
		var por_dia := Vila.rende(niveis.get(i.de, 0), false)
		return Vector3i(0, ceili(float(n) / por_dia) + 1, 0) if por_dia > 0 else NAO_DA
	if fundo > 6:
		return NAO_DA
	var melhor := NAO_DA
	var fica := {}
	for r: Receita in _fazem.get(item, []):
		if not maquinas.has(r.maquina) or not sabe(r, niveis):
			continue
		var resta := tem.duplicate()
		var vezes := ceili(float(n) / r.quantos_sai)
		var soma := Vector3i(0, 0, ceili(vezes * r.segundos))
		for x in r.entra:
			var e := _custo(x, r.entra[x] * vezes, estacao, niveis, resta, maquinas, fundo + 1)
			if e == NAO_DA:
				soma = NAO_DA
				break
			soma = Vector3i(soma.x + e.x, maxi(soma.y, e.y), soma.z + e.z)
		if soma != NAO_DA and (melhor == NAO_DA or soma.x < melhor.x):
			melhor = soma
			fica = resta
	if melhor != NAO_DA:
		tem.merge(fica, true)
	return melhor


static func sabe(r: Receita, niveis: Dictionary[String, int]) -> bool:
	return r.morador == "" or niveis.get(r.morador, 0) >= r.nivel


static func gosto(m: Morador, item: String) -> StringName:
	if m.ama.has(item):
		return &"ama"
	if m.gosta.has(item):
		return &"gosta"
	return &"nao_curte" if m.nao_curte.has(item) else &"normal"
