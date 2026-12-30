class_name Objetos
extends RefCounted
## O que da para tirar do chao: moita, tronco, pedra e arvore. Diz o que ha, o que ja caiu e o que tem fita do Joao.
## O que e seco so existe na terra em obra; o que e vivo, na terra viva. As duas coisas podem ficar no mesmo lugar, e por isso tem chaves separadas.
## Nao sabe quem pode bater: isso e com o Mundo.

const SECO := Vector2i(0, 100000)               ## somado na chave do que e seco

var lista: Dictionary[Vector2i, Dictionary] = {} ## chave -> {chave, peca, nome, terra, seco, onde: Vector2, grande, golpes, da, com, barras}. Nao mudar o que esta dentro
var tirados: Dictionary[Vector2i, bool] = {}    ## o que ja caiu
var batidas: Dictionary[Vector2i, int] = {}     ## golpes que a pessoa ja deu no que ainda esta de pe
var marcados: Array[Vector2i] = []              ## com fita, na ordem em que a pessoa pediu
var _terras: Terras
var _da_terra: Dictionary[String, Array] = {}   ## terra -> chaves do que e seco nela, na ordem em que o Joao derruba
var _pesos: Dictionary[String, int] = {}        ## terra -> soma dos golpes do que e seco
var _vez: Dictionary[String, int] = {}          ## terra -> ate onde da lista tudo ja caiu
var _pedacos: Dictionary[Vector2i, Array] = {}  ## quadrado de 2 m -> chaves
static var _prontos: Dictionary[int, Array] = {} ## o mapa e grande e nao muda: monta uma vez so para todos os mundos


func _init(terras: Terras) -> void:
	_terras = terras


## O lugar em decimetros. Duas pecas no mesmo decimetro sao um objeto so: vale a maior, e caem juntas.
static func chave_de(i: Dictionary) -> Vector2i:
	return Vector2i(roundi(float(i.x) * 10.0), roundi(float(i.z) * 10.0)) + (SECO if i.get("quando") == "seca" else Vector2i.ZERO)


func montar(instancias: Array) -> void:
	var qual := instancias.size()
	if not _prontos.has(qual) or not is_same(_prontos[qual][0], instancias):
		_ler(instancias)
		_prontos[qual] = [instancias, lista, _da_terra, _pesos, _pedacos]
	lista = _prontos[qual][1]
	_da_terra = _prontos[qual][2]
	_pesos = _prontos[qual][3]
	_pedacos = _prontos[qual][4]


func _ler(instancias: Array) -> void:
	var tabela := Ajustes.objetos()
	lista = {}; _da_terra = {}; _pesos = {}; _pedacos = {}
	for i: Dictionary in instancias:
		if not tabela.has(i.peca):
			continue
		var seco: bool = i.get("quando") == "seca"
		if not seco and not Mapa.conta(i):
			continue
		var t: Dictionary = tabela[i.peca]
		var barras := Mapa.barras_secas(i) if seco else Mapa.barras_de(i)
		var k := chave_de(i)
		if lista.has(k):
			barras.append_array(lista[k].barras)
			if lista[k].golpes >= t.golpes:
				lista[k].barras = barras
				continue
		var onde := Vector2(i.x, i.z)
		lista[k] = {chave = k, peca = i.peca, nome = t.nome, terra = i.get("terra", Terras.FAZENDA), seco = seco, onde = onde, grande = t.grande,
			golpes = t.golpes, da = t.da, com = t.com, barras = barras}
	for k in lista:
		_pedacos.get_or_add(Vector2i((lista[k].onde / 2.0).floor()), []).append(k)
		if lista[k].seco:
			_da_terra.get_or_add(lista[k].terra, []).append(k)
			_pesos[lista[k].terra] = _pesos.get(lista[k].terra, 0) + int(lista[k].golpes)
	for id in _da_terra:
		var porta := _terras.entrada(id)
		_da_terra[id].sort_custom(func(a: Vector2i, b: Vector2i) -> bool:
			if lista[a].grande != lista[b].grande:
				return lista[a].grande
			var da := porta.distance_squared_to(lista[a].onde)
			var db := porta.distance_squared_to(lista[b].onde)
			return da < db if da != db else a < b)
		# entre os iguais, o seguinte e o mais perto do que acabou de cair: ele vai a pe, sem atravessar a terra a cada um
		var falta: Array = _da_terra[id].duplicate()
		var em := porta
		for i in falta.size():
			var qual := 0
			for j in range(1, falta.size()):
				if lista[falta[j]].grande != lista[falta[0]].grande:
					break
				if em.distance_squared_to(lista[falta[j]].onde) < em.distance_squared_to(lista[falta[qual]].onde):
					qual = j
			_da_terra[id][i] = falta.pop_at(qual)
			em = lista[_da_terra[id][i]].onde


## Esta de pe agora? O seco so conta enquanto a terra dele esta em obra; o vivo, depois que ela reviveu.
func de_pe(chave: Vector2i) -> bool:
	if not lista.has(chave) or tirados.has(chave):
		return false
	var o := lista[chave]
	return _terras.em_obra.has(o.terra) if o.seco else _terras.vivas.has(o.terra)


## O que falta tirar nesta terra: na ordem do Joao se esta em obra, ou o que e vivo se ela ja reviveu.
func em(terra: String) -> Array[Vector2i]:
	var r: Array[Vector2i] = []
	for k: Vector2i in (_da_terra.get(terra, []) if _terras.em_obra.has(terra) else lista.keys()):
		if lista[k].terra == terra and de_pe(k):
			r.append(k)
	return r


## O proximo que o Joao derruba nesta terra, ou Grade.NADA.
func proximo(terra: String) -> Vector2i:
	var todos: Array = _da_terra.get(terra, [])
	var i: int = _vez.get(terra, 0)             # o que caiu nao volta: nao precisa olhar de novo
	while i < todos.size() and tirados.has(todos[i]):
		i += 1
	_vez[terra] = i
	return todos[i] if i < todos.size() else Grade.NADA


## Soma dos golpes que ainda faltam nesta terra.
func falta_bater(terra: String) -> int:
	var n := 0
	for k: Vector2i in _da_terra.get(terra, []):
		if not tirados.has(k):
			n += golpes(k)
	return n


## [de pe, total] do que e seco. Em terra viva nao falta nada.
func contagem(terra: String) -> Array[int]:
	var todos: Array = _da_terra.get(terra, [])
	if _terras.vivas.has(terra):
		return [0, todos.size()]
	return [todos.filter(func(k: Vector2i) -> bool: return not tirados.has(k)).size(), todos.size()]


## Quantos golpes tem a terra inteira, contando o que ja caiu.
func peso(terra: String) -> int:
	return _pesos.get(terra, 0)


## Quantos golpes ainda faltam neste.
func golpes(chave: Vector2i) -> int:
	return int(lista[chave].golpes) - batidas.get(chave, 0)


## O que esta de pe ate esta distancia, do mais perto para o mais longe.
func perto(onde: Vector2, raio: float) -> Array[Vector2i]:
	var r: Array[Vector2i] = []
	var de := Vector2i(((onde - Vector2.ONE * raio) / 2.0).floor())
	var ate := Vector2i(((onde + Vector2.ONE * raio) / 2.0).floor())
	for y in range(de.y, ate.y + 1):
		for x in range(de.x, ate.x + 1):
			for k: Vector2i in _pedacos.get(Vector2i(x, y), []):
				if lista[k].onde.distance_to(onde) <= raio and de_pe(k):
					r.append(k)
	r.sort_custom(func(a: Vector2i, b: Vector2i) -> bool:
		var da: float = onde.distance_squared_to(lista[a].onde)
		var db: float = onde.distance_squared_to(lista[b].onde)
		return da < db if da != db else a < b)
	return r


func tirar(chave: Vector2i) -> void:
	tirados[chave] = true
	batidas.erase(chave)
	marcados.erase(chave)


## A terra reviveu: do seco dela nao ha mais o que lembrar.
func esquecer(terra: String) -> void:
	for k: Vector2i in _da_terra.get(terra, []):
		tirados.erase(k)
		batidas.erase(k)
	_vez.erase(terra)


# ------------------------------------------------------------------ guardar e voltar
func para_dados() -> Dictionary:
	var r := {tirados = tirados.keys().map(_par)}
	if not batidas.is_empty():
		r.batidas = batidas.keys().map(func(k: Vector2i) -> Array: return [k.x, k.y, batidas[k]])
	if not marcados.is_empty():
		r.marcados = marcados.map(_par)
	return r


static func _par(k: Vector2i) -> Array:
	return [k.x, k.y]


## Chamar com as terras ja lidas. O que o mapa de hoje nao tem some; seco de terra que nao esta em obra tambem.
func de_dados(d: Variant) -> void:
	tirados.clear(); batidas.clear(); marcados.clear(); _vez.clear()
	if not d is Dictionary:
		return
	for k in _chaves(d.get("tirados")):
		if de_pe(k):
			tirados[k] = true
	if d.get("batidas") is Array:
		for x: Variant in d.batidas:
			for k in _chaves([x]):
				if de_pe(k) and x.size() > 2:
					var n := clampi(Mundo.numero(x[2]), 0, int(lista[k].golpes) - 1)
					if n > 0:
						batidas[k] = n
	for k in _chaves(d.get("marcados")):
		if de_pe(k) and lista[k].grande and not lista[k].seco and not marcados.has(k):
			marcados.append(k)


func _chaves(v: Variant) -> Array[Vector2i]:
	var r: Array[Vector2i] = []
	if v is Array:
		for x: Variant in v:
			if x is Array and x.size() >= 2:
				var k := Vector2i(Mundo.numero(x[0]), Mundo.numero(x[1]))
				if lista.has(k):
					r.append(k)
	return r
