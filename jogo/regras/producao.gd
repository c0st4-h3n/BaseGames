class_name Producao
extends RefCounted
## Maquinas, lugares de trabalho das familias e esteiras, em passos fixos.
## Uma esteira empurra para o quadrado da frente. Se ela comeca encostada numa maquina ou no caixote, puxa dali.
## Maquina deixa passar direto o que nao usa: assim uma volta so (caixote, moinho, forno, caixote) serve para tudo e nunca entope.
## Lugar de trabalho (granja, leiteria, fiacao) nao come nada: a familia faz tantos por dia, um de cada vez, na parte clara.
## Nele, `hoje` e quanto a familia faz neste dia, `cota` o que ainda falta sair e `falta` os passos ate o proximo.

const CABEM := 2                                ## itens por quadrado de esteira
const POR_MAQUINA := 4                          ## de cada item, quanto a esteira deixa em cada maquina. Nunca menos que duas receitas
const FILA_SEGUNDOS := 600.0                    ## a mao, no maximo o servico de dois dias: sobra na mochila para o resto

signal entregou(id: String)                     ## chegou no caixote pela esteira
signal terminou(o: Dictionary, id: String, quantos: int)

var por_dia: Dictionary[String, int] = {}       ## especie -> quanto a familia faz hoje. Quem diz e a vila; depois de mudar, chamar repartir()
var relogio: Relogio                            ## para o que sai do lugar de trabalho caber na luz que resta
var _ajustes: Ajustes
var _obras: Obras
var _economia: Economia
var _fim := 10                                  ## passos para atravessar um quadrado
var _meia := 5
var _ordem: Array[Dictionary] = []              ## esteiras, da ponta para o comeco
var _frente: Dictionary[Vector2i, Dictionary] = {} ## esteira -> obra ou esteira que recebe
var _linhas: Dictionary[Vector2i, Array] = {}   ## obra -> as contas das linhas em que ela esta
var _conta: Dictionary[Vector2i, Dictionary] = {} ## esteira que sai do caixote -> {item: quantos ja estao na linha}
var _puxa: Dictionary[Vector2i, Array] = {}     ## maquina ou caixote -> esteiras que saem dela e chegam a algum lugar
var _solta: Dictionary[Vector2i, Vector2i] = {} ## esteira que sai de uma maquina e ainda nao chega a nada -> a maquina: so para o desenho
var _maquinas: Array[Dictionary] = []
var _pede: Dictionary[Vector2i, Dictionary] = {} ## esteira que sai do caixote -> {item: quantos cabem na linha}
var _fecha: Dictionary[Vector2i, Dictionary] = {} ## esteira que sai do caixote -> {item: [Receita que usam]}
var _cabe: Dictionary[Vector2i, Dictionary] = {} ## maquina -> {item: quantos a esteira deixa nela}
var _valem: Dictionary[Vector2i, PackedInt32Array] = {} ## maquina -> receitas que ela pode fazer agora
var _receitas: Dictionary[String, Array] = {}   ## maquina -> [Receita]
var _sabe: Dictionary[Receita, bool] = {}       ## as aprendidas
var _trabalho: Dictionary[String, String] = {}  ## lugar de trabalho -> galinha, vaca ou ovelha
var _foi := 0                                   ## passos ja andados neste correr(), que o relogio ainda nao contou
var _melhores: Dictionary[String, Array] = {}   ## maquina -> [Receita], da que mais rende por segundo para a que menos


func _init(ajustes: Ajustes, obras: Obras, economia: Economia) -> void:
	_ajustes = ajustes
	_obras = obras
	_economia = economia
	_fim = ajustes.esteira
	_meia = _fim / CABEM
	for r in ajustes.receitas:
		_receitas.get_or_add(r.maquina, []).append(r)
		if r.morador == "":
			_sabe[r] = true
	for m in _receitas:
		var lista: Array = _receitas[m].duplicate()
		lista.sort_custom(func(a: Receita, b: Receita) -> bool:
			var x := ganho(a) / a.segundos
			var y := ganho(b) / b.segundos
			return x > y if x != y else chave(a) < chave(b))
		_melhores[m] = lista
	for c in ajustes.construcoes:
		if c.trabalho != "":
			_trabalho[c.id] = c.trabalho


# ------------------------------------------------------------------ receitas
## O nome de uma receita dentro da maquina: o que entra, em ordem. Ex.: "farinha+leite+ovo".
static func chave(r: Receita) -> String:
	var ids := r.entra.keys()
	ids.sort()
	return "+".join(ids)


func receitas_de(maquina: String) -> Array:
	return _receitas.get(maquina, [])


func achar(maquina: String, qual: String) -> int:
	var lista := receitas_de(maquina)
	for i in lista.size():
		if chave(lista[i]) == qual:
			return i
	return -1


func sabe(r: Receita) -> bool:
	return _sabe.has(r)


## Um vizinho ensinou. Verdadeiro se era novidade; quem chama religa depois.
func aprender(r: Receita, ja := true) -> bool:
	if _sabe.has(r) == ja:
		return false
	if ja:
		_sabe[r] = true
	else:
		_sabe.erase(r)
	return true


## Alguma receita aprendida desta maquina leva este item?
func usa(maquina: String, item: String) -> bool:
	return _receitas.get(maquina, []).any(func(r: Receita) -> bool: return _sabe.has(r) and r.entra.has(item))


func e_maquina(o: Dictionary) -> bool:
	return not o.is_empty() and (_receitas.has(o.id) or _trabalho.has(o.id))


## Todas as maquinas e lugares de trabalho postos, na ordem em que andam.
func maquinas() -> Array[Dictionary]:
	return _maquinas


## A especie que trabalha nesta obra, ou vazio.
func trabalho(o: Dictionary) -> String:
	return _trabalho.get(o.id, "") if not o.is_empty() else ""


## O que sai deste lugar de trabalho.
func faz(o: Dictionary) -> String:
	return Ajustes.familias()[trabalho(o)].faz if trabalho(o) != "" else ""


## A esteira do caixote leva este item para alguma maquina?
func puxa_do_caixote(item: String) -> bool:
	for q in _pede:
		if _pede[q].has(item):
			return true
	return false


# ------------------------------------------------------------------ quem empurra para quem
## Refaz tudo. Chamar sempre que uma obra ou uma receita muda.
func ligar() -> void:
	_ordem.clear(); _frente.clear(); _puxa.clear(); _solta.clear(); _pede.clear(); _fecha.clear(); _maquinas.clear(); _cabe.clear(); _valem.clear()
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
		elif e_maquina(o):
			_maquinas.append(o)
			_ver_receitas(o)
			_repartir(o)
	for o in esteiras:
		for v: int in [2, 1, 3]:                # de tras, e so depois dos lados
			var d := (int(o.giro) + v) % 4
			var de := _obras.em((o.q as Vector2i) + Obras.DIRECOES[d])
			if de.is_empty() or not (e_maquina(de) or de.id == Obras.CAIXOTE) or (_frente.has(o.q) and _frente[o.q].q == de.q):
				continue
			if v == 2 or not alimentadas.has(o.q):
				if _leva(o):
					_puxa.get_or_add(de.q, []).append(o)
				else:
					_solta[o.q] = de.q
				break
	_ordenar(esteiras)
	_linhas.clear(); _conta.clear()
	for cx in _obras.todas(Obras.CAIXOTE):
		for e: Dictionary in _puxa.get(cx.q, []):
			_seguir(e)
	acordar()


## A fila que comeca aqui chega a uma maquina ou ao caixote? Esteira pela metade nao puxa nada: o produto espera na maquina,
## onde da para pegar, em vez de parar no meio do pasto e levar a colheita junto.
func _leva(e: Dictionary) -> bool:
	var visto := {}
	var x := e
	while not x.is_empty() and x.id == "esteira" and not visto.has(x.q):
		visto[x.q] = true
		x = _frente.get(x.q, {})
	return not x.is_empty() and x.id != "esteira"


## O que esta maquina pode fazer agora, e quanto de cada item a esteira deixa nela.
func _ver_receitas(o: Dictionary) -> void:
	var valem := PackedInt32Array()
	var cabe := {}
	var lista: Array = _receitas.get(o.id, [])
	var so: String = o.get("so", "")
	for i in lista.size():
		var r: Receita = lista[i]
		if _sabe.has(r) and (so == "" or chave(r) == so):
			valem.append(i)
			for id in r.entra:
				cabe[id] = maxi(cabe.get(id, POR_MAQUINA), 2 * r.entra[id])
	_valem[o.q] = valem
	_cabe[o.q] = cabe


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


## Anda pela esteira que sai do caixote, passando por dentro das maquinas: o que se usa no caminho, quanto cabe e em que receitas.
func _seguir(comeco: Dictionary) -> void:
	var pede := {}
	var fecha := {}
	var conta := {}
	var visto := {}
	var fila: Array[Dictionary] = [comeco]
	while not fila.is_empty():
		var o: Dictionary = fila.pop_back()
		if o.is_empty() or visto.has(o.q) or o.id == Obras.CAIXOTE:
			continue
		visto[o.q] = true
		_linhas.get_or_add(o.q, []).append(conta)
		if o.id == "esteira":
			fila.append(_frente.get(o.q, {}))
			continue
		for id: String in _cabe[o.q]:
			pede[id] = pede.get(id, 0) + _cabe[o.q][id]
		for i in _valem[o.q]:
			var r: Receita = _receitas[o.id][i]
			for id in r.entra:
				var usam: Array = fecha.get_or_add(id, [])
				if not usam.has(r):
					usam.append(r)
		fila.append_array(_puxa.get(o.q, []))
	_pede[comeco.q] = pede
	_fecha[comeco.q] = fecha
	_conta[comeco.q] = conta


## Reconta o que esta em cada linha. Chamar quando alguem de fora mexe no que esta dentro das maquinas.
func acordar() -> void:
	for q in _conta:
		_conta[q].clear()
	for o in _ordem:
		for x: Array in o.itens:
			_contar(o.q, x[0], 1)
	for o in _maquinas:
		for id: String in o.entrada:
			_contar(o.q, id, o.entrada[id])


func _contar(q: Vector2i, id: String, n: int) -> void:
	for c: Dictionary in _linhas.get(q, []):
		c[id] = c.get(id, 0) + n


# ------------------------------------------------------------------ andar
## Desta maquina ainda sai alguma coisa sem ninguem mexer nela?
func rende(o: Dictionary) -> bool:
	return e_maquina(o) and not o.rachada and (o.receita >= 0 or not o.saida.is_empty() or _escolher(o) >= 0 or por_dia.get(trabalho(o), 0) > 0)


## Sem ninguem mexer, nada mais vai mudar.
func parada() -> bool:
	for o in _maquinas:
		if not o.rachada and (o.receita >= 0 or _escolher(o) >= 0 or (o.get("cota", 0) > 0 and _luz() > 0)):
			return false
		if not o.saida.is_empty() and tem_saida(o.q):
			return false
	for o in _ordem:
		if not o.itens.is_empty():
			return false
	for q in _pede:
		if _proximo(q) >= 0:
			return false
	return true


## Um decimo de segundo. Falso quando, fora os relogios das maquinas, nada saiu do lugar.
func passo() -> bool:
	var mexeu := false
	for o in _maquinas:
		if o.rachada:
			continue
		if o.receita >= 0:
			o.falta -= 1
			if o.falta <= 0:
				_acabar(o)
				mexeu = true
		elif o.get("cota", 0) > 0:
			if _luz() > 0:
				o.falta -= 1
				if o.falta <= 0:
					_sair(o)
					mexeu = true
		elif not o.entrada.is_empty() and _comecar(o):
			mexeu = true
	for o in _ordem:
		if not o.itens.is_empty() and _empurrar(o):
			mexeu = true
	for o in _maquinas:
		if not o.saida.is_empty() and _soltar(o):
			mexeu = true
	for q in _pede:
		if _mandar(q):
			mexeu = true
	return mexeu


## Muitos passos de uma vez, com o mesmo resultado de um por um: quando so os relogios andam, pula ate a proxima maquina terminar.
func correr(passos: int) -> void:
	_foi = 0
	while passos > 0:
		passos -= 1
		var mexeu := passo()
		_foi += 1
		if mexeu or passos == 0:
			continue
		var pula := passos
		var clara := _luz() > 0                 # o proximo sempre cabe na luz que resta: o pulo nunca passa do anoitecer
		for o in _maquinas:
			if not o.rachada and (o.receita >= 0 or (clara and o.get("cota", 0) > 0)):
				pula = mini(pula, o.falta - 1)
		if pula <= 0:
			continue
		for o in _maquinas:
			if not o.rachada and (o.receita >= 0 or (clara and o.get("cota", 0) > 0)):
				o.falta -= pula
		passos -= pula
		_foi += pula
	_foi = 0


# ------------------------------------------------------------------ o que as familias fazem
## Passos de parte clara que ainda ha hoje.
func _luz() -> int:
	return maxi(0, relogio.duracao_dia - relogio.passos - _foi) if relogio != null else roundi(_ajustes.dia * Relogio.PASSOS_POR_SEGUNDO)


## Mudou `por_dia`: cada lugar de trabalho refaz a conta do que falta sair hoje.
func repartir() -> void:
	for o in _maquinas:
		_repartir(o)


## O que falta sai igual na luz que resta. Quem cresce, canta ou e consertado no meio do dia aperta o passo; ninguem perde o que ja esperava.
func _repartir(o: Dictionary) -> void:
	var especie := trabalho(o)
	if especie == "":
		return
	var n: int = por_dia.get(especie, 0)
	var era: int = o.get("hoje", 0)
	var cota: int = o.get("cota", 0)
	if n != era:
		if cota == era:                         # ainda nao saiu nada: a conta comeca do zero
			o.falta = 0
		cota = maxi(0, cota + n - era)
	o.hoje = n
	o.cota = cota
	if cota == 0:
		o.falta = 0
	elif not o.rachada:
		var ate := maxi(1, _luz() / cota)
		o.falta = ate if o.falta <= 0 else mini(o.falta, ate)


## Ficou pronto mais um.
func _sair(o: Dictionary, n := 1) -> void:
	o.cota -= n
	o.falta = maxi(1, (_luz() - 1) / o.cota) if o.cota > 0 else 0 # este passo ja foi
	_somar(o.saida, faz(o), n)
	terminou.emit(o, faz(o), n)


## O dia virou: o que ainda nao saiu sai agora, menos do lugar rachado. Chamar antes de a vila decidir quem jantou.
func virar() -> void:
	for o in _maquinas:
		if trabalho(o) != "":
			if o.cota > 0 and not o.rachada:
				_sair(o, o.cota)
			o.hoje = 0; o.cota = 0; o.falta = 0
	por_dia.clear()


func _comecar(o: Dictionary) -> bool:
	var i := _escolher(o)
	if i < 0:
		return false
	var r: Receita = _receitas[o.id][i]
	o.receita = i
	o.falta = roundi(r.segundos * Relogio.PASSOS_POR_SEGUNDO)
	for id in r.entra:
		_somar(o.entrada, id, -r.entra[id])
		_contar(o.q, id, -r.entra[id])
	return true


func _acabar(o: Dictionary) -> void:
	var r: Receita = _receitas[o.id][o.receita]
	_somar(o.saida, r.sai, r.quantos_sai)
	o.ultima = o.receita
	o.receita = -1
	terminou.emit(o, r.sai, r.quantos_sai)


## Qual receita da para fazer agora. Reveza, para uma nao deixar a outra esperando.
func _escolher(o: Dictionary) -> int:
	var valem: PackedInt32Array = _valem.get(o.q, PackedInt32Array())
	if valem.is_empty() or o.entrada.is_empty():
		return -1
	var lista: Array = _receitas[o.id]
	var ultima: int = o.get("ultima", -1)
	var primeira := -1
	for i in valem:
		if (i > ultima or primeira < 0) and _tem_tudo(o.entrada, lista[i]):
			if i > ultima:
				return i
			primeira = i
	return primeira


static func _tem_tudo(entrada: Dictionary, r: Receita) -> bool:
	for id in r.entra:
		if entrada.get(id, 0) < r.entra[id]:
			return false
	return true


## Item na esteira: [id, posicao de 0 a 2x o meio, direcao de onde veio].
func _empurrar(o: Dictionary) -> bool:
	var mexeu := false
	var teto := _fim
	var itens: Array = o.itens
	for i in itens.size():
		var x: Array = itens[i]
		var p := mini(x[1] + 1, teto)
		if p != x[1]:
			x[1] = p
			mexeu = true
		if i == 0 and p >= _fim and _entregar(o, x[0]):
			x[1] = -1
			mexeu = true
			continue
		teto = p - _meia
	if not itens.is_empty() and itens[0][1] < 0:
		itens.pop_front()
	return mexeu


func _entregar(o: Dictionary, id: String) -> bool:
	var f: Dictionary = _frente.get(o.q, {})
	if f.is_empty():
		return false
	if f.id == "esteira":
		if not _receber(f, id, o.giro):
			return false
	elif f.id == Obras.CAIXOTE:
		_economia.caixote[id] += 1
		entregou.emit(id)
	elif f.rachada:
		return false
	else:
		var cabe: Dictionary = _cabe[f.q]
		if cabe.has(id) and f.entrada.get(id, 0) < cabe[id]:
			_somar(f.entrada, id, 1)
			_contar(f.q, id, 1)
		elif cabe.has(id) and not tem_saida(f.q) and (f.receita >= 0 or _escolher(f) >= 0):
			return false                        # cheia, mas trabalhando: ja vai abrir lugar. Espera na esteira
		else:
			# nao usa, ou ja tem bastante: passa adiante, para a proxima maquina da linha. Sem esteira para sair, separa para a pessoa
			# pegar: se ficasse na esteira, fecharia o caminho justo do ingrediente que falta
			_somar(f.saida, id, 1)
	_contar(o.q, id, -1)
	return true


func _receber(e: Dictionary, id: String, de: int) -> bool:
	var itens: Array = e.itens
	if itens.size() >= CABEM or (not itens.is_empty() and itens.back()[1] < _meia):
		return false
	itens.append([id, 0, de])
	_contar(e.q, id, 1)
	return true


func tem_saida(q: Vector2i) -> bool:
	return _puxa.has(q)


## Tem esteira trazendo coisa para esta maquina?
func tem_entrada(q: Vector2i) -> bool:
	for e in _frente:
		if _frente[e].q == q:
			return true
	return false


## A maquina poe o que terminou na esteira que sai dela. Sem esteira, fica ali esperando a pessoa pegar.
func _soltar(o: Dictionary) -> bool:
	if not _puxa.has(o.q):
		return false
	var saidas: Array = _puxa[o.q]
	var id := ""                                # o que mais tem. No empate, o nome: o arquivo nao guarda em que ordem ficaram prontos
	for x: String in o.saida:
		if id == "" or o.saida[x] > o.saida[id] or (o.saida[x] == o.saida[id] and x < id):
			id = x
	var vez: int = o.get("vez", 0)
	for k in saidas.size():
		var i: int = (vez + k) % saidas.size()
		if _receber(saidas[i], id, _vindo_de(o, saidas[i])):
			o.vez = (i + 1) % saidas.size()
			_somar(o.saida, id, -1)
			return true
	return false


## O caixote manda so o que alguem no caminho usa, nunca mais do que cabe, e so se der para fechar a receita:
## a esteira nao entope e ninguem fica segurando farinha a espera de um ovo que nao existe.
func _mandar(q: Vector2i) -> bool:
	var e := _obras.feitas[q]
	var itens: Array = e.itens
	if itens.size() >= CABEM or (not itens.is_empty() and itens.back()[1] < _meia):
		return false
	var i := _proximo(q)
	if i < 0:
		return false
	var id: String = _pede[q].keys()[i]
	_receber(e, id, _vindo_de(_obras.todas(Obras.CAIXOTE)[0], e))
	_economia.caixote[id] -= 1
	e.vez = (i + 1) % _pede[q].size()
	return true


## Qual dos itens desta linha e a vez de sair do caixote. -1 quando nenhum.
func _proximo(q: Vector2i) -> int:
	var pede := _pede[q]
	var conta := _conta[q]
	var ids := pede.keys()
	var vez: int = _obras.feitas[q].get("vez", 0)
	for k in ids.size():
		var i: int = (vez + k) % ids.size()
		var id: String = ids[i]
		if _economia.caixote[id] > 0 and conta.get(id, 0) < pede[id] and _da_para_fechar(q, id):
			return i
	return -1


func _da_para_fechar(q: Vector2i, id: String) -> bool:
	var conta := _conta[q]
	for r: Receita in _fecha[q][id]:
		var da := true
		for x in r.entra:
			if _economia.caixote[x] + conta.get(x, 0) < r.entra[x]:
				da = false
				break
		if da:
			return true
	return false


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
		var liga: bool = (x.id == "esteira" and x.giro == (d + 2) % 4) or _solta.get(o.q, Grade.NADA) == x.q or _puxa.get(x.q, []).any(func(e: Dictionary) -> bool: return e.q == o.q)
		if liga and v == 2:
			return o.giro
		if liga:
			lados.append((d + 2) % 4)
	return lados[0] if lados.size() == 1 else int(o.giro)


# ------------------------------------------------------------------ a mao
## Quanto de cada item vale por nesta maquina, do que a pessoa carrega: so o que fecha receita, a que mais rende primeiro.
func para_por(o: Dictionary, mochila: Dictionary) -> Dictionary[String, int]:
	var r: Dictionary[String, int] = {}
	if not e_maquina(o) or o.rachada or not _valem.has(o.q):
		return r
	var tem := {}                               # o que ja esta nela e o que a pessoa traz
	var traz := false
	for id: String in _cabe[o.q]:
		var n: int = mochila.get(id, 0)
		traz = traz or n > 0
		tem[id] = mini(o.entrada.get(id, 0) + n, maxi(_ajustes.fila, o.entrada.get(id, 0)))
	if not traz:
		return r
	var tempo := FILA_SEGUNDOS
	var vai := {}
	var so: String = o.get("so", "")
	for x: Receita in _melhores[o.id]:
		if not _sabe.has(x) or (so != "" and chave(x) != so):
			continue
		var vezes := int(tempo / x.segundos)
		for id in x.entra:
			vezes = mini(vezes, tem[id] / x.entra[id])
		if vezes <= 0:
			continue
		tempo -= vezes * x.segundos
		for id in x.entra:
			tem[id] -= vezes * x.entra[id]
			vai[id] = vai.get(id, 0) + vezes * x.entra[id]
	for id: String in vai:
		var n: int = mini(vai[id] - o.entrada.get(id, 0), mochila.get(id, 0))
		if n > 0:
			r[id] = n
	return r


## Quanto deste item a maquina gastaria nestes segundos, se so fizesse a receita que mais usa.
## Receita de varios ingredientes so conta ate onde os outros chegam: ninguem guarda geleia para uma torta sem farinha.
func gasta(o: Dictionary, id: String, segundos: float) -> int:
	var n := 0
	if e_maquina(o):
		for i in _valem.get(o.q, PackedInt32Array()):
			var r: Receita = _receitas[o.id][i]
			if r.entra.has(id):
				var vezes := ceili(segundos / r.segundos)
				for x in r.entra:
					if x != id:
						vezes = mini(vezes, (_economia.total(x) + o.entrada.get(x, 0)) / r.entra[x])
				n = maxi(n, vezes * r.entra[id])
	return n


## Quanto a receita aumenta o valor do que entra, em moedas.
func ganho(r: Receita) -> float:
	var v := float(_ajustes.itens()[r.sai].venda * r.quantos_sai)
	for id in r.entra:
		v -= _ajustes.itens()[id].venda * r.entra[id]
	return v


## Ingrediente que ficou sozinho numa maquina parada e que nenhuma esteira vai completar.
func esquecido(o: Dictionary) -> bool:
	return e_maquina(o) and not o.rachada and o.receita < 0 and not o.entrada.is_empty() and _escolher(o) < 0 and not tem_entrada(o.q)


# ------------------------------------------------------------------ para a tela e para guardar
## Quanto do trabalho atual ja foi, de 0 a 1.
func andamento(o: Dictionary) -> float:
	if o.get("cota", 0) > 0:
		return clampf(1.0 - float(o.falta) * o.hoje / (_ajustes.dia * Relogio.PASSOS_POR_SEGUNDO), 0.0, 1.0)
	if o.receita < 0:
		return 0.0
	return 1.0 - float(o.falta) / (_receitas[o.id][o.receita].segundos * Relogio.PASSOS_POR_SEGUNDO)


func receita(o: Dictionary) -> Receita:
	return _receitas[o.id][o.receita] if o.receita >= 0 else null


## Volta de um arquivo no meio do trabalho.
func retomar(o: Dictionary, qual: int, falta: int) -> void:
	if qual < 0 or qual >= receitas_de(o.id).size():
		return
	o.receita = qual
	o.falta = clampi(falta, 1, roundi(_receitas[o.id][qual].segundos * Relogio.PASSOS_POR_SEGUNDO))


func fazendo(o: Dictionary) -> String:
	if o.get("cota", 0) > 0:
		return faz(o)
	return _receitas[o.id][o.receita].sai if o.receita >= 0 else ""


static func _somar(lista: Dictionary, id: String, n: int) -> void:
	lista[id] = lista.get(id, 0) + n
	if lista[id] <= 0:
		lista.erase(id)
