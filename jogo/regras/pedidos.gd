class_name Pedidos
extends RefCounted
## Sorteia o pedido de um vizinho e a encomenda da cidade, sempre com coisa que da para arranjar a tempo:
## o que ja esta guardado, o que se planta nesta estacao, ou o que as maquinas desta fazenda fazem com receita ja aprendida.

const PAGA := 1.5                               ## vezes o preco de venda
const PAGA_CIDADE := 1.8
const NAO_DA := Vector3i(-1, 0, 0)
## Quem precisa do que o outro faz, para o proprio oficio. Todo produto tem alguem atras dele, e ninguem pede o que nao curte.
const PRECISA := {
	"capivara": ["linha", "palha", "cancao", "tijolo"], # avental, cesto de pao, sovar cantando, forno novo
	"tatu": ["palha", "tinta", "apito", "tijolo"], # o fogo da forja, a marca da peca, o fim do expediente, a boca da fornalha
	"joao": ["ferragem", "palha", "pao"],       # colher de pedreiro, liga do barro, a merenda da obra
	"galinha": ["palha", "cupom", "historia"],  # ninho, oferta de duzia, fazer dormir
	"angola": ["linha", "mapinha", "tinta"],    # amarrar pacote, achar endereco, carimbo
	"vaca": ["cancao", "selo", "muda"],         # tirar leite cantando, carta que ela demora a responder, sombra no patio
	"tamandua": ["ferragem", "historia", "palha"], # tesoura de poda, caso para contar as flores, cobrir o canteiro
	"quati": ["tinta", "apito", "selo"],        # placa, chamar freguesia, mandar panfleto
	"ovelha": ["linha", "tinta", "historia"],   # emendar o fio, tingir a la, companhia no frio
	"arara": ["palha", "tinta", "cupom"],       # chapeu, tingir, oferta de botao
	"tucano": ["linha", "muda", "historia"],    # esticar tela, flor para pintar, tema
	"sapo": ["ferragem", "linha", "historia"],  # corda da viola, estandarte, letra
	"preguica": ["linha", "cancao", "muda"],    # rede, cochilo, sombra
	"onca": ["ferragem", "mapinha", "selo"],    # lanterna, ronda, relatorio
	"jabuti": ["cancao", "selo", "muda", "tijolo"], # lembrar, carta para velho amigo, quintal, o muro dele
	"lobo": ["pao", "ferragem", "apito"],       # a estrada
}
const DO_OFICIO := 0.45                         ## das vezes, o pedido e o produto de outro vizinho
const MUITO := 10                               ## do que se tem mais que isto guardado, a cidade ouve falar
const PACOTE := 30                              ## a maior encomenda
const DA_VILA := 15                             ## e a maior do que os vizinhos fazem
const SOBRANDO := 0.3                           ## das vezes, no maximo, a cidade quer o que a vila tem sobrando. Mais que isto e a roca deixa de importar
const POR_SELO := 10                            ## itens que um selo leva
const PESO := {&"ama": 5.0, &"gosta": 3.0, &"normal": 1.0, &"nao_curte": 0.0}

var _ajustes: Ajustes
var _economia: Economia
var _obras: Obras
var familias := Callable()                      ## especie -> quanto faz por dia. Quem responde e a vila
var _fazem: Dictionary[String, Array] = {}      ## item -> receitas de que ele sai


func _init(ajustes: Ajustes, economia: Economia, obras: Obras) -> void:
	_ajustes = ajustes
	_economia = economia
	_obras = obras
	for r in ajustes.receitas:
		_fazem.get_or_add(r.sai, []).append(r)


## {de, item, n, ate, prazo, moedas, premio, texto}, ou vazio. niveis = quem mora aqui e com quanta amizade.
func de_vizinho(m: Morador, dia: int, niveis: Dictionary[String, int], recentes: Array, sorte: RandomNumberGenerator) -> Dictionary:
	var a := {}
	if sorte.randf() < DO_OFICIO:
		a = _do_oficio(m, dia, niveis, recentes, sorte)
	if a.is_empty():
		var verba := minf(24.0 + dia * 3.2, 260.0) * sorte.randf_range(0.7, 1.3)
		a = _sortear(m, dia, niveis, recentes, verba, 12, _economia.terra / 3, 2, 4, sorte)
	if a.is_empty():
		return {}
	a.de = m.id
	a.moedas = maxi(1, roundi(a.n * _ajustes.itens()[a.item].venda * PAGA * sorte.randf_range(0.95, 1.1)))
	a.ate = dia + a.prazo
	a.premio = {m.produz: 1} if sorte.randf() < 0.35 else {}
	return a


## O que ele precisa e outro vizinho faz: poucos se a pessoa quase nao tem, mais se esta sobrando.
func _do_oficio(m: Morador, dia: int, niveis: Dictionary[String, int], recentes: Array, sorte: RandomNumberGenerator) -> Dictionary:
	var ids: Array[String] = []
	var pesos := PackedFloat32Array()
	for id: String in PRECISA.get(m.id, []):
		if niveis.get(_ajustes.itens()[id].de, 0) >= 1:
			ids.append(id)
			pesos.append((1.0 + _economia.total(id) / 20.0) * (0.15 if recentes.has(id) else 1.0))
	if ids.is_empty():
		return {}
	var id := ids[sorte.rand_weighted(pesos)]
	var n := sorte.randi_range(1, 3) + mini(_economia.total(id) / 8, 7)
	while n > 0:
		var e := esforco(id, n, Calendario.estacao(dia), niveis)
		if e != NAO_DA and e.y <= 4:
			return {item = id, n = n, prazo = maxi(sorte.randi_range(2, 4), e.y)}
		n -= 1
	return {}


## Encomenda grande: {item, n, moedas, selos, ate, prazo, aceita}. `ate` e ate quando ela espera os selos; aceita, vira o dia da entrega.
func da_cidade(dia: int, niveis: Dictionary[String, int], recentes: Array, sorte: RandomNumberGenerator) -> Dictionary:
	var a := _do_que_sobra(recentes, sorte)
	if a.is_empty():
		var verba := minf(60.0 + dia * 6.0, 500.0) * sorte.randf_range(0.8, 1.2)
		a = _sortear(null, dia, niveis, recentes, verba, PACOTE, _economia.terra * 4 / 5, 5, 7, sorte)
	if a.is_empty():
		return {}
	a.selos = ceili(float(a.n) / POR_SELO)
	a.moedas = roundi(a.n * _ajustes.itens()[a.item].venda * PAGA_CIDADE)
	a.ate = dia + 3
	a.aceita = false
	return a


## A cidade ouve falar do que a vila faz de bom: quanto mais tem guardado, mais ela pede daquilo. Nunca mais que dois tercos.
func _do_que_sobra(recentes: Array, sorte: RandomNumberGenerator) -> Dictionary:
	var ids: Array[String] = []
	var pesos := PackedFloat32Array()
	var monte := 0
	for id in _ajustes.itens():
		var n := _economia.total(id) - MUITO
		if _ajustes.itens()[id].grupo == "vila" and n > 0 and not id in ["selo", "cupom"]:
			ids.append(id)
			pesos.append(n * n * (0.15 if recentes.has(id) else 1.0))
			monte += n
	if ids.is_empty() or sorte.randf() > minf(monte / 200.0, SOBRANDO):
		return {}
	var id := ids[sorte.rand_weighted(pesos)]
	return {item = id, n = mini(maxi(5, _economia.total(id) * 2 / 3 / 5 * 5), DA_VILA), prazo = sorte.randi_range(5, 7)}


func _sortear(m: Morador, dia: int, niveis: Dictionary[String, int], recentes: Array, verba: float, maximo: int, roca: int, de: int, ate: int, sorte: RandomNumberGenerator) -> Dictionary:
	var estacao := Calendario.estacao(dia)
	var ids: Array[String] = []
	var pesos := PackedFloat32Array()
	for id in _ajustes.itens():
		var i := _ajustes.itens()[id]
		if i.venda <= 0 or (m != null and (i.grupo == "vila" or i.de == m.id)): # produto de vizinho, so o que o oficio dele precisa
			continue
		var p: float = PESO[gosto(m, id)] if m != null else (2.0 if i.grupo == "feito" else 1.0)
		if i.grupo == "vila":
			if niveis.get(i.de, 0) < 1 or id in ["selo", "cupom"]:
				continue                        # so do que ja tem vizinho que faz. A cidade nao quer selo nem cupom daqui
			p = 0.3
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
			n = mini(n, 5 * Vila.rende(niveis[i.de], false))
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
	for e: String in Ajustes.familias():        # ovo, leite e la: a familia faz todo dia, jantando ou nao
		if Ajustes.familias()[e].faz == item:
			var faz: int = familias.call(e) if familias.is_valid() and maquinas.has(Ajustes.familias()[e].trabalho) else 0
			return Vector3i(0, ceili(float(n) / faz) + 1, 0) if faz > 0 else NAO_DA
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
