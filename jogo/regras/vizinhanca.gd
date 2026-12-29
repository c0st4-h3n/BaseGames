class_name Vizinhanca
extends RefCounted
## O dia social de um jogador automatico: poe casa, conversa, presenteia, enche a mesa, pega a banca, entrega pedido, gasta na loja.
## So usa os comandos do jogo. Chamar `dia()` uma vez por dia, depois de colher e antes de vender. Nao entra na partida de ninguem.

const CONVERSA := 6.0                           ## segundos que uma pessoa gastaria em cada coisa
const OBRA := 12.0

var m: Mundo
var gasta := true                               ## compra na loja, roupa e movel com o que sobra
var atencao := 1.0                              ## com que parte dos vizinhos fala e presenteia por dia, em rodizio
var limite := INF                               ## segundos: dai em diante nao puxa mais conversa hoje
var cofre := 250                                ## moedas em que nao encosta
var guardar: Dictionary[String, int] = {}       ## o que a fazenda ainda vai usar: ferragem de maquina, item de pesquisa...
var centro := Vector2i(6, 18)                   ## perto de onde poe as casas
var roca := Rect2i(10, 7, 17, 13)               ## onde nao poe casa: canteiros e maquinas
var segundos := 0.0                             ## quanto tempo o dia social levou
var conta := {conversas = 0, presentes = 0, pedidos = 0, encomendas = 0, jantares = 0, festas = 0, compras = 0, moedas = 0, sem_lugar = 0}


func _init(mundo: Mundo) -> void:
	m = mundo
	if m.vila.aparencia == null:                # quem liga e o Mundo; aqui e so garantia
		m.vila.aparencia = m.aparencia


func dia() -> void:
	segundos = 0.0
	var v := m.vila
	v.saber_do_ataque(m.sinal())
	_por("mesa")
	_por("banca")
	if v.esperando != "":
		_por("casa_" + v.esperando)
	for e: String in Ajustes.familias():
		_por(Ajustes.familias()[e].trabalho)
	for i in v.cartas.size():
		if not v.cartas[i].lida:
			v.abrir_carta(i)
			segundos += CONVERSA
	if not v.pegar_da_banca().is_empty():
		segundos += CONVERSA
	_levar_na_festa()
	_entregar()
	for id in _de_hoje():
		if segundos >= limite:
			break
		if v.conversar(id).pontos > 0:
			conta.conversas += 1
			segundos += CONVERSA
		_presentear(id)
	_encher_a_mesa()
	for item: String in ["historia", "cancao", "mapinha"]:
		if _sobra(item) > (8 if item == "mapinha" else 0):
			v.usar(item)
	if gasta:
		_gastar()


func _de_hoje() -> Array[String]:
	var todos := m.vila.presentes()
	var r: Array[String] = []
	for i in ceili(todos.size() * atencao):
		r.append(todos[(m.vila.dia() * ceili(todos.size() * atencao) + i) % todos.size()])
	return r


## Quanto disto da para dar sem faltar para um pedido, uma encomenda, a festa que vem ou a fazenda.
func _sobra(item: String) -> int:
	var n: int = m.economia.total(item) - guardar.get(item, 0)
	var f := m.vila.proxima_festa()
	if f.faltam in range(1, 5) and m.vila.serve_na_festa(item, f.id) > 0:
		n -= 10
	for p in m.vila.pedidos:
		if p.item == item:
			n -= p.n
	for e in m.vila.encomendas:
		if e.aceita and e.item == item:
			n -= e.n
	return n


# ------------------------------------------------------------------ por no lugar
func _por(id: String) -> void:
	if m.economia.pecas.get(id, 0) <= 0 or not m.obras.todas(id).is_empty():
		return
	var q := lote(m.ajustes.construcao(id).lado)
	if q == Grade.NADA or not m.construir(id, q):
		conta.sem_lugar += 1
		return
	segundos += OBRA
	m.vila.conferir()


## O lote livre mais perto do centro da vila, com um quadrado de rua em volta.
func lote(lado: int) -> Vector2i:
	var melhor := Grade.NADA
	var menor := INF
	for y in range(Grade.ORIGEM.y, Grade.FIM.y):
		for x in range(Grade.ORIGEM.x, Grade.FIM.x):
			var q := Vector2i(x, y)
			var d := Vector2(q - centro).length()
			if d >= menor or not m.terras.viva(q) or roca.intersects(Rect2i(q, Vector2i.ONE * lado)):
				continue
			var folga := Obras.quadrados(q - Vector2i.ONE, Vector2i.ONE * (lado + 2)).any(func(s: Vector2i) -> bool: return m.obras.tem(s) or m.cultivos.tem(s))
			if not folga and Obras.quadrados(q, Vector2i.ONE * lado).all(func(s: Vector2i) -> bool: return m.cabe(s)):
				menor = d
				melhor = q
	return melhor


# ------------------------------------------------------------------ dar
func _entregar() -> void:
	var v := m.vila
	for i in range(v.pedidos.size() - 1, -1, -1):
		var ganha: int = v.pedidos[i].moedas
		if m.economia.total(v.pedidos[i].item) - guardar.get(v.pedidos[i].item, 0) >= v.pedidos[i].n and v.entregar(i):
			conta.pedidos += 1
			conta.moedas += ganha
			segundos += CONVERSA
	for i in range(v.encomendas.size() - 1, -1, -1):
		var e := v.encomendas[i]
		var falta: int = e.n - _sobra(e.item)
		var planta := m.ajustes.cultivo(e.item)
		if not e.aceita and (falta <= 0 or (planta != null and planta.estacao == Calendario.estacao(v.dia()) and falta < m.economia.terra / 2)):
			v.aceitar(i)
		if e.aceita and m.economia.total(e.item) >= e.n and v.entregar_encomenda(i):
			conta.encomendas += 1
			conta.moedas += e.moedas
			segundos += CONVERSA


## O mais barato do que ele mais gosta. Coisa cara so para quem ama.
func _presentear(id: String) -> void:
	var v := m.vila
	if v.estado[id].deu or v.nivel(id) >= 5:
		return
	var melhor := ""
	var nota := 0.0
	for item in m.economia.mochila:
		if _sobra(item) <= 0:
			continue
		var i := m.ajustes.itens()[item]
		if i.grupo == "obra":                   # pedra e madeira ficam para o Joao
			continue
		var pontos: int = Vila.PRESENTE[v.gosto(id, item)]
		if i.venda > pontos * 12:
			continue
		var x := pontos * 100.0 - i.venda
		if x > nota:
			nota = x
			melhor = item
	if melhor != "" and not v.presentear(id, melhor).is_empty():
		conta.presentes += 1
		segundos += CONVERSA


func _encher_a_mesa() -> void:
	var v := m.vila
	if not v.tem_mesa():
		return
	for id in v.presentes():
		if v.porcoes_na_mesa() >= v.estado.size():
			break
		var melhor := ""
		var nota := -INF
		for item in m.economia.mochila:
			var i := m.ajustes.itens()[item]
			if i.porcoes <= 0 or _sobra(item) <= 0:
				continue
			var x: float = {&"ama": 40.0, &"gosta": 10.0, &"normal": 0.0, &"nao_curte": -10.0}[v.gosto(id, item)] - float(i.venda) / i.porcoes
			if x > nota:
				nota = x
				melhor = item
		if melhor != "" and v.por_na_mesa(melhor, 1):
			conta.jantares += 1
	segundos += CONVERSA


func _levar_na_festa() -> void:
	var v := m.vila
	if v.festa.is_empty():
		return
	for item in m.economia.mochila:
		if v.serve_na_festa(item) > 0 and v.entregar_na_festa(item, m.economia.total(item)) and v.festa.venceu:
			conta.festas += 1


# ------------------------------------------------------------------ gastar com o que da vontade
func _gastar() -> void:
	var v := m.vila
	var a := m.aparencia
	if v.cabe_na_feira() > 0:
		for item in m.economia.mochila:
			if m.ajustes.itens()[item].venda >= 30 and _sobra(item) > 0:
				v.vender_na_feira(item, _sobra(item))
	if m.economia.moedas < cofre:
		return
	for i in v.loja.size():
		if m.economia.moedas - v.loja[i].moedas >= cofre and v.comprar(i):
			conta.compras += 1
			break
	for r in m.ajustes.roupas:
		if m.economia.moedas - r.preco >= cofre and a.comprar(r.id):
			a.vestir(r.id)
			conta.compras += 1
			break
	for c in m.ajustes.construcoes:             # enfeita a casa por dentro com o que ja tem
		if c.tipo == "movel" and m.economia.pecas[c.id] > 0:
			for q in Obras.quadrados(Vector2i.ZERO, Casa.TAMANHO):
				if m.casa.por(c.id, q):
					break
