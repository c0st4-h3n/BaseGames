class_name Empreitada
extends RefCounted
## O servico do Joao-de-barro: limpar a terra que a pessoa mandou abrir, aumentar a casa de uma familia e derrubar as arvores com fita.
## Uma obra por vez, em fila; as fitas vao junto, sem atrasar a obra. Trabalha enquanto ha luz, e nao trabalha em dia de festa.
## Tudo em numero inteiro: passo a passo ou aos saltos, cada arvore cai no mesmo instante. Quem tira a coisa do mapa e o Mundo.

signal derrubou(chave: Vector2i)
signal aumentou(morador: String)

const QUEM := "joao"                             ## tambem o `quem` do que ele derruba
const LUZ := 0.88                               ## do dia. Depois disso a vila ja voltou para casa (Vila.PERIODOS)
const RENDE := 2                                ## por passo
const RENDE_JANTADO := 3
const ESTREIA := 2                               ## dias da primeira terra da fazenda, com qualquer amizade: a pessoa ve logo o que ele faz
const MAIS_GOLPES := 6                          ## da coisa mais dura que ha para tirar
const FITAS := 3                                ## arvores com fita, no maximo, por dia
const FITA := 240                               ## passos em cada uma

var fila: Array[Dictionary] = []                ## {tipo: &"terra", id, estreia: true so na primeira} ou {tipo: &"casa", id: morador, falta: passos, em dobro}
var feito := 0                                  ## trabalho ja juntado no objeto da vez
var fita := 0                                   ## e na fita da vez
var fitas := 0                                  ## derrubadas hoje
var objetos: Objetos
var _vila: Vila
var _relogio: Relogio
var _obras: Obras
var _fim := 0                                   ## passos de luz num dia


func _init(relogio: Relogio, vila: Vila, obras: Obras, coisas: Objetos) -> void:
	_relogio = relogio
	_vila = vila
	_obras = obras
	objetos = coisas
	_fim = roundi(relogio.duracao_dia * LUZ)


# ------------------------------------------------------------------ perguntas
## Ele mora aqui e hoje e dia de servico?
func trabalha() -> bool:
	return _vila.estado.has(QUEM) and _vila.festa.is_empty()


## Quantos dias uma terra inteira leva com ele sozinho.
func dias_de_terra() -> int:
	var n := _vila.nivel(QUEM)
	return 4 if n < 2 else (3 if n < 4 else 2)


func _dias(s: Dictionary) -> int:
	return ESTREIA if s.get("estreia", false) else dias_de_terra()


## [de pe, total] do que ha para tirar nesta terra.
func faltam(terra: String) -> Array[int]:
	return objetos.contagem(terra)


func tem(tipo: StringName, id: String) -> bool:
	return fila.any(func(s: Dictionary) -> bool: return s.tipo == tipo and s.id == id)


## Onde ele esta batendo: {tipo: &"terra" | &"casa" | &"fita", id, alvo: metros, chave, feito: 0 a 1, dias: quantos faltam, 0 = acaba hoje}. Vazio se nao ha servico.
func agora() -> Dictionary:
	if _na_fita():
		var o := objetos.lista[objetos.marcados[0]]
		return {tipo = &"fita", id = o.terra, alvo = o.onde, chave = o.chave, feito = float(fita) / (FITA * RENDE), dias = 0}
	return servico(0)


## O mesmo para uma obra da fila, mesmo que ele esteja numa fita: 0 e a da vez. `dias` conta a espera pelas de antes.
func servico(i: int) -> Dictionary:
	if i < 0 or i >= fila.size():
		return {}
	var s := fila[i]
	var passos := 0
	for k in i + 1:
		passos += _passos_para(fila[k], feito if k == 0 else 0)
	passos -= luz() if trabalha() else 0
	var dias := 0
	while passos > 0:
		dias += 1
		if Calendario.festa(_relogio.dia + dias).is_empty(): # em dia de festa ele nao trabalha
			passos -= _fim
	var r := {tipo = s.tipo, id = s.id, alvo = _lugar(s), chave = Grade.NADA, feito = 0.0, dias = dias}
	if s.tipo == &"casa":
		r.feito = 1.0 - float(s.falta) / um_dia()
	else:
		r.chave = objetos.proximo(s.id)
		var total := objetos.peso(s.id)
		r.feito = 1.0 - float(objetos.falta_bater(s.id)) / total if total > 0 else 1.0
	return r


## O quadrado em que ele trabalha agora, ou Grade.NADA. A rotina pergunta.
func alvo() -> Vector2i:
	if luz() <= 0 or not trabalha():
		return Grade.NADA
	var p := Vector2.INF
	if _na_fita():                              # direto, sem as contas de agora(): a tela pergunta de todo mundo, toda batida
		p = objetos.lista[objetos.marcados[0]].onde
	elif not fila.is_empty():
		p = _lugar(fila[0])
	return Grade.quadrado(p) if p != Vector2.INF else Grade.NADA


## O meio da casa, ou o que cai primeiro na terra. `Vector2.INF` se nao ha onde bater.
func _lugar(s: Dictionary) -> Vector2:
	if s.tipo == &"casa":
		var q := _vila.casa_de(s.id)
		return Obras.meio(_obras.feitas[q]) if q != Grade.NADA else Vector2.INF
	var k := objetos.proximo(s.id)
	return objetos.lista[k].onde if k != Grade.NADA else Vector2.INF


## Quanto pede uma casa: um dia dele sem jantar.
func um_dia() -> int:
	return _fim * RENDE


## Passos de luz que ainda ha hoje.
func luz() -> int:
	return maxi(0, _fim - _relogio.passos)


func _ganho() -> int:
	return RENDE_JANTADO if _vila.estado.has(QUEM) and _vila.estado[QUEM].comeu else RENDE


func _na_fita() -> bool:
	return fitas < FITAS and not objetos.marcados.is_empty()


## O trabalho que este objeto ainda pede. Quem bateu antes poupou o Joao.
func _pede(chave: Vector2i) -> int:
	return objetos.golpes(chave) * _dias(fila[0]) * um_dia()


func _passos_para(s: Dictionary, ja: int) -> int:
	if s.tipo == &"casa":
		return ceili(float(s.falta) / _ganho())
	var total := objetos.peso(s.id)
	return 0 if total == 0 else ceili(float(objetos.falta_bater(s.id) * _dias(s) * um_dia() - ja) / (total * _ganho()))


# ------------------------------------------------------------------ andar
func passo() -> void:
	if _relogio.passos < _fim:
		_andar(1)


## Passos ate a proxima coisa acontecer, pelo menos 1. Sem servico, ou ja sem luz: um numero que nunca chega.
func espera() -> int:
	var r := 1 << 30
	if luz() <= 0 or not trabalha():
		return r
	if _na_fita():
		r = ceili(float(FITA * RENDE - fita) / _ganho())
	if not fila.is_empty():
		var s := fila[0]
		if s.tipo == &"casa":
			r = mini(r, ceili(float(s.falta) / _ganho()))
		else:
			var k := objetos.proximo(s.id)
			if k != Grade.NADA:
				r = mini(r, ceili(float(_pede(k) - feito) / (objetos.peso(s.id) * _ganho())))
	return maxi(1, r)


## Muitos passos, com o mesmo resultado de um por um. Quem chama nunca passa de `espera()`: so o ultimo passo pode mudar alguma coisa.
func correr(passos: int) -> void:
	passos = mini(passos, luz())
	if passos > 0:
		_andar(passos)


func _andar(passos: int) -> void:
	if not trabalha():
		return
	var n := _ganho() * passos
	if _na_fita():
		fita += n
		if fita >= FITA * RENDE:
			fita = 0
			fitas += 1
			derrubou.emit(objetos.marcados[0])
	if fila.is_empty():
		return
	var s := fila[0]
	if s.tipo == &"casa":
		s.falta -= n
		if s.falta <= 0:
			fila.pop_front()
			aumentou.emit(s.id)
		return
	var k := objetos.proximo(s.id)
	if k == Grade.NADA:
		return
	feito += objetos.peso(s.id) * n
	if feito >= _pede(k):
		feito -= _pede(k)
		derrubou.emit(k)


func amanhecer() -> void:
	fitas = 0


# ------------------------------------------------------------------ a fila
func por(tipo: StringName, id: String, estreia := false) -> void:
	fila.append({tipo = tipo, id = id} if tipo == &"terra" else {tipo = tipo, id = id, falta = um_dia()})
	if estreia:
		fila.back().estreia = true


## A terra ficou limpa: sai da fila, e o que sobrou de trabalho nao passa para a proxima.
func acabou(terra: String) -> void:
	if not fila.is_empty() and fila[0].id == terra:
		feito = 0
	fila = fila.filter(func(s: Dictionary) -> bool: return s.tipo != &"terra" or s.id != terra)


# ------------------------------------------------------------------ guardar e voltar
func para_dados() -> Dictionary:
	return {fila = fila.map(func(s: Dictionary) -> Dictionary:
		var x := s.duplicate()
		x.tipo = String(s.tipo)
		return x), feito = feito, fita = fita, fitas = fitas}


## Chamar com terras, objetos e vila ja lidos. Terra em obra que ficou fora da fila entra no fim dela: ninguem fica com a terra pela metade.
func de_dados(d: Variant, terras: Terras) -> void:
	fila.clear()
	feito = 0; fita = 0; fitas = 0
	if d is Dictionary:
		if d.get("fila") is Array:
			for x: Variant in d.fila:
				if not x is Dictionary or tem(StringName(str(x.get("tipo"))), str(x.get("id"))):
					continue
				var id := str(x.get("id"))
				if str(x.get("tipo")) == "terra" and terras.em_obra.has(id):
					por(&"terra", id, x.get("estreia") is bool and x.estreia and not fila.any(func(s: Dictionary) -> bool: return s.has("estreia")))
				elif str(x.get("tipo")) == "casa" and _vila.pode_crescer(id):
					por(&"casa", id)
					fila.back().falta = clampi(Mundo.numero(x.get("falta"), um_dia()), 1, um_dia())
		fita = clampi(Mundo.numero(d.get("fita")), 0, FITA * RENDE - 1)
		fitas = clampi(Mundo.numero(d.get("fitas")), 0, FITAS)
		if not fila.is_empty() and fila[0].tipo == &"terra" and objetos.proximo(fila[0].id) != Grade.NADA:
			feito = clampi(Mundo.numero(d.get("feito")), 0, MAIS_GOLPES * 4 * um_dia()) # pode ser mais do que a da vez pede: a pessoa tirou a de antes
	for id in terras.em_obra:
		if not tem(&"terra", id):
			por(&"terra", id)
