class_name Producao
extends RefCounted
## Maquinas e esteiras, em passos fixos.
## Uma esteira empurra para o quadrado da frente. Se ela comeca encostada numa maquina ou no caixote, puxa dali.
## Maquina deixa passar direto o que nao usa: assim uma volta so (caixote, moinho, forno, caixote) serve para tudo e nunca entope.

const CABEM := 2                                ## itens por quadrado de esteira
const POR_MAQUINA := 4                          ## quanto o caixote manda na frente, contando o que ja esta na esteira

signal entregou(id: String)                     ## chegou no caixote pela esteira
signal terminou(o: Dictionary, id: String)

var _ajustes: Ajustes
var _obras: Obras
var _economia: Economia
var _ordem: Array[Dictionary] = []              ## esteiras, da ponta para o comeco
var _frente: Dictionary[Vector2i, Dictionary] = {} ## esteira -> obra ou esteira que recebe
var _linha: Dictionary[Vector2i, Dictionary] = {} ## esteira que sai do caixote -> tudo que ela alcanca
var _puxa: Dictionary[Vector2i, Array] = {}     ## maquina ou caixote -> esteiras que saem dela
var _vez: Dictionary[Vector2i, int] = {}
var _maquinas: Array[Dictionary] = []
var _pede: Dictionary[Vector2i, Dictionary] = {} ## esteira que sai do caixote -> {item: maquinas que usam}
var _receitas: Dictionary[String, Array] = {}   ## maquina -> [Receita]


func _init(ajustes: Ajustes, obras: Obras, economia: Economia) -> void:
	_ajustes = ajustes
	_obras = obras
	_economia = economia
	for r in ajustes.receitas:
		_receitas.get_or_add(r.maquina, []).append(r)


func usa(maquina: String, item: String) -> bool:
	return _receitas.get(maquina, []).any(func(r: Receita) -> bool: return r.entra.has(item))


func e_maquina(o: Dictionary) -> bool:
	return not o.is_empty() and _receitas.has(o.id)


## A esteira do caixote leva este item para alguma maquina?
func puxa_do_caixote(item: String) -> bool:
	for q in _pede:
		if _pede[q].has(item):
			return true
	return false


## Refaz quem empurra para quem. Chamar sempre que uma obra muda.
func ligar() -> void:
	_ordem.clear(); _frente.clear(); _puxa.clear(); _pede.clear(); _linha.clear(); _maquinas.clear()
	var alimentadas := {}
	var esteiras: Array[Dictionary] = []
	for q in _obras.feitas:
		var o := _obras.feitas[q]
		if o.id == "esteira":
			esteiras.append(o)
			var f := _obras.em(q + Obras.DIRECOES[o.giro])
			if f.is_empty():
				continue
			if f.id == "esteira":
				if (f.giro + 2) % 4 == o.giro:
					continue                    # de cara uma para a outra: nao passa
				alimentadas[f.q] = true
			elif not (e_maquina(f) or f.id == Obras.CAIXOTE):
				continue
			_frente[q] = f
		elif _receitas.has(o.id):
			_maquinas.append(o)
	for o in esteiras:
		for v: int in [2, 1, 3]:                # de tras, e so depois dos lados
			var d := (int(o.giro) + v) % 4
			var de := _obras.em((o.q as Vector2i) + Obras.DIRECOES[d])
			if de.is_empty() or not (e_maquina(de) or de.id == Obras.CAIXOTE) or (_frente.has(o.q) and _frente[o.q].q == de.q):
				continue
			if v == 2 or not alimentadas.has(o.q):
				_puxa.get_or_add(de.q, []).append(o)
				break
	_ordenar(esteiras)
	for cx in _obras.todas(Obras.CAIXOTE):
		for e: Dictionary in _puxa.get(cx.q, []):
			_pede[e.q] = _que_usam(e)


## Da ponta para o comeco, para uma fila inteira andar no mesmo passo.
func _ordenar(esteiras: Array[Dictionary]) -> void:
	var visto := {}
	for o in esteiras:
		var pilha: Array[Dictionary] = []
		var x := o
		while not x.is_empty() and x.id == "esteira" and not visto.has(x.q):
			visto[x.q] = true
			pilha.append(x)
			x = _frente.get(x.q, {})
		# quem esta na frente do ultimo ja entrou antes, ou e o fim da linha
		pilha.reverse()
		_ordem.append_array(pilha)


## Seguindo a esteira, passando por dentro das maquinas: quais itens sao usados no caminho, e por quantas maquinas.
func _que_usam(comeco: Dictionary) -> Dictionary:
	var r := {}
	var visto := {}
	var fila: Array[Dictionary] = [comeco]
	while not fila.is_empty():
		var o: Dictionary = fila.pop_back()
		if o.is_empty() or visto.has(o.q) or o.id == Obras.CAIXOTE:
			continue
		visto[o.q] = true
		if o.id == "esteira":
			fila.append(_frente.get(o.q, {}))
			continue
		var usados := {}
		for x: Receita in _receitas[o.id]:
			usados.merge(x.entra)
		for id: String in usados:
			r[id] = r.get(id, 0) + 1
		fila.append_array(_puxa.get(o.q, []))
	_linha[comeco.q] = visto
	return r


# ------------------------------------------------------------------ andar
## Desta maquina ainda sai alguma coisa sem ninguem mexer nela?
func rende(o: Dictionary) -> bool:
	return e_maquina(o) and not o.rachada and (o.receita >= 0 or not o.saida.is_empty() or _escolher(o) >= 0)


func parada() -> bool:
	for o in _maquinas:
		if rende(o):
			return false
	for o in _ordem:
		if not o.itens.is_empty():
			return false
	for q in _pede:
		for id: String in _pede[q]:
			if _economia.caixote[id] > 0:
				return false
	return true


func passo() -> void:
	for o in _maquinas:
		_trabalhar(o)
	for o in _ordem:
		_empurrar(o)
	for o in _maquinas:
		if not o.saida.is_empty():
			_soltar(o)
	for q in _pede:
		_mandar(q)


func _trabalhar(o: Dictionary) -> void:
	if o.rachada:
		return
	if o.receita < 0:
		var r := _escolher(o)
		if r < 0:
			return
		var x: Receita = _receitas[o.id][r]
		o.receita = r
		o.falta = roundi(x.segundos * Relogio.PASSOS_POR_SEGUNDO)
		for id in x.entra:
			_somar(o.entrada, id, -x.entra[id])
		return
	o.falta -= 1
	if o.falta <= 0:
		var feito: String = _receitas[o.id][o.receita].sai
		_somar(o.saida, feito, _receitas[o.id][o.receita].quantos_sai)
		o.ultima = o.receita
		o.receita = -1
		terminou.emit(o, feito)


## Qual receita da para fazer agora. Reveza, para uma nao deixar a outra esperando.
func _escolher(o: Dictionary) -> int:
	var lista: Array = _receitas[o.id]
	var ultima: int = o.get("ultima", -1)
	for k in lista.size():
		var i := (ultima + 1 + k) % lista.size()
		var r: Receita = lista[i]
		if _tem_tudo(o.entrada, r):
			return i
	return -1


static func _tem_tudo(entrada: Dictionary, r: Receita) -> bool:
	for id in r.entra:
		if entrada.get(id, 0) < r.entra[id]:
			return false
	return true


## Item na esteira: [id, posicao de 0 a 2x o meio, direcao de onde veio].
func _empurrar(o: Dictionary) -> void:
	var fim := _ajustes.esteira
	var teto := fim
	var itens: Array = o.itens
	for i in itens.size():
		var x: Array = itens[i]
		x[1] = mini(x[1] + 1, teto)
		if i == 0 and x[1] >= fim and _entregar(o, x[0]):
			x[1] = -1
			continue
		teto = maxi(x[1], 0) - fim / CABEM if x[1] >= 0 else fim
	if not itens.is_empty() and itens[0][1] < 0:
		itens.pop_front()


func _entregar(o: Dictionary, id: String) -> bool:
	var f: Dictionary = _frente.get(o.q, {})
	if f.is_empty():
		return false
	if f.id == "esteira":
		return _receber(f, id, o.giro)
	if f.id == Obras.CAIXOTE:
		_economia.caixote[id] += 1
		entregou.emit(id)
		return true
	if f.rachada:
		return false
	# ja tem bastante: passa adiante, para a proxima maquina da linha. Se nao tem para onde, espera na esteira
	var cheia: bool = usa(f.id, id) and f.entrada.get(id, 0) >= POR_MAQUINA
	if cheia and not tem_saida(f.q):
		return false
	_somar(f.entrada if usa(f.id, id) and not cheia else f.saida, id, 1)
	return true


func _receber(e: Dictionary, id: String, de: int) -> bool:
	var itens: Array = e.itens
	if itens.size() >= CABEM or (not itens.is_empty() and itens.back()[1] < _ajustes.esteira / CABEM):
		return false
	itens.append([id, 0, de])
	return true


func tem_saida(q: Vector2i) -> bool:
	return not (_puxa.get(q, []) as Array).is_empty()


## A maquina poe o que terminou na esteira que sai dela. Sem esteira, fica ali esperando a pessoa pegar.
func _soltar(o: Dictionary) -> void:
	var saidas: Array = _puxa.get(o.q, [])
	if saidas.is_empty():
		return
	var id: String = o.saida.keys()[0]
	for k in saidas.size():
		var i: int = (_vez.get(o.q, 0) + k) % saidas.size()
		if _receber(saidas[i], id, _vindo_de(o, saidas[i])):
			_vez[o.q] = i + 1
			_somar(o.saida, id, -1)
			return


## O caixote manda so o que alguem no caminho usa, e nunca mais do que cabe: a esteira nao entope.
func _mandar(q: Vector2i) -> void:
	var pede := _pede[q]
	if pede.is_empty() or _economia.caixote.is_empty():
		return
	var ids := pede.keys()
	for k in ids.size():
		var i: int = (_vez.get(q, 0) + k) % ids.size()
		var id: String = ids[i]
		if _economia.caixote[id] <= 0 or _a_caminho(id, _linha[q]) >= POR_MAQUINA * int(pede[id]):
			continue
		var e := _obras.feitas[q]
		if _receber(e, id, _vindo_de(_obras.todas(Obras.CAIXOTE)[0], e)):
			_economia.caixote[id] -= 1
			_vez[q] = i + 1
		return


## Quanto deste item ja esta nesta linha. As outras linhas da fazenda nao contam.
func _a_caminho(id: String, linha: Dictionary) -> int:
	var n := 0
	for o in _ordem:
		if not linha.has(o.q):
			continue
		for x: Array in o.itens:
			if x[0] == id:
				n += 1
	for o in _maquinas:
		if linha.has(o.q):
			n += o.entrada.get(id, 0)
	return n


## Para que lado o item anda ao entrar na esteira `e`, saindo da obra `o`.
func _vindo_de(o: Dictionary, e: Dictionary) -> int:
	for d in 4:
		if _obras.tem(e.q - Obras.DIRECOES[d]) and _obras.em(e.q - Obras.DIRECOES[d]).q == o.q and (int(e.giro) + 2) % 4 != d:
			return d
	return e.giro


## Quem alimenta esta esteira, para desenhar reta ou curva: a direcao de quem vem de tras, ou de um lado so.
func vem_de(o: Dictionary) -> int:
	var lados: Array[int] = []
	for v: int in [2, 1, 3]:
		var d := (int(o.giro) + v) % 4
		var x := _obras.em((o.q as Vector2i) + Obras.DIRECOES[d])
		if x.is_empty():
			continue
		var liga: bool = (x.id == "esteira" and x.giro == (d + 2) % 4) or _puxa.get(x.q, []).any(func(e: Dictionary) -> bool: return e.q == o.q)
		if liga and v == 2:
			return o.giro
		if liga:
			lados.append((d + 2) % 4)
	return lados[0] if lados.size() == 1 else int(o.giro)


## Quanto do trabalho atual ja foi, de 0 a 1.
func andamento(o: Dictionary) -> float:
	if o.receita < 0:
		return 0.0
	return 1.0 - float(o.falta) / (_receitas[o.id][o.receita].segundos * Relogio.PASSOS_POR_SEGUNDO)


func receita(o: Dictionary) -> Receita:
	return _receitas[o.id][o.receita] if o.receita >= 0 else null


## Volta de um arquivo no meio do trabalho.
func retomar(o: Dictionary, qual: int, falta: int) -> void:
	if not e_maquina(o) or qual < 0 or qual >= _receitas[o.id].size():
		return
	o.receita = qual
	o.falta = clampi(falta, 1, roundi(_receitas[o.id][qual].segundos * Relogio.PASSOS_POR_SEGUNDO))


func fazendo(o: Dictionary) -> String:
	return _receitas[o.id][o.receita].sai if o.receita >= 0 else ""


static func _somar(lista: Dictionary, id: String, n: int) -> void:
	lista[id] = lista.get(id, 0) + n
	if lista[id] <= 0:
		lista.erase(id)
