extends "res://testes/base.gd"
## Milhares de comandos ao acaso, sempre os mesmos. Cada comando so pode mexer no que diz que mexe: a conta de moedas, itens,
## sementes e pecas fecha depois de cada um. De tempos em tempos a fazenda vai para o arquivo e e a que voltou que continua.

const AMIGOS := preload("res://testes/amigos.gd")
const TERRENO := Rect2i(9, 5, 14, 10)           ## apertado de proposito: tudo encosta em tudo
const DE_PE := [["Arvore", 9, 13], ["Pedra", 11, 13], ["Arbusto", 13, 13], ["Pinheiro", 15, 14], ["Tronco_caido", 22, 13], ["Toco", 20, 14], ["Pedra", 22, 8]]
var ajustes: Ajustes = load("res://dados/ajustes.tres")
var sorte := RandomNumberGenerator.new()
var m: Mundo
var livro := {}                                 ## o que era para ter: {moedas, itens, sementes, pecas}
var fez := {}                                   ## quantas vezes cada comando deu certo
var coisas: Array = []                          ## as pecas que da para derrubar: umas no meio de tudo, e o que e seco nas terras de verdade


func _fazer() -> Mundo:
	var n := Mundo.new(ajustes, Grade.new())
	n.por_fixa(Obras.CAIXOTE, Vector2i(13, 8), Vector2i(2, 1))
	if coisas.is_empty():
		for x: Array in DE_PE:
			var c := Grade.centro(Vector2i(x[1], x[2]))
			coisas.append({peca = x[0], x = c.x, z = c.y, giro = 0.0, escala = 1.0})
		coisas.append_array(Mapa.new().dados.instancias.filter(func(i: Dictionary) -> bool: return i.get("quando") == "seca" and Ajustes.objetos().has(i.peca)))
	n.objetos.montar(coisas)
	for k in n.objetos.lista:
		n._abrir_o_chao(n.objetos.lista[k], false)
	AMIGOS.sozinho(n)
	return n


func _assumir(n: Mundo) -> void:
	m = n
	m.producao.terminou.connect(_terminou)
	m.fato.connect(_fato)
	m.virou_dia.connect(_noite)


func _terminou(o: Dictionary, id: String, quantos: int) -> void:
	if m.producao.trabalho(o) == "":            # o que as familias fazem nao gasta nada
		var r: Receita = m.producao.receitas_de(o.id)[o.ultima]
		for x in r.entra:
			livro.itens[x] -= r.entra[x]
	livro.itens[id] += quantos


func _fato(nome: StringName, d: Dictionary) -> void:
	match nome:
		&"colheu": livro.itens[d.cultivo] += 1
		&"plantou": livro.sementes[d.cultivo] -= 1
		&"vendeu":
			livro.itens[d.cultivo] -= d.quantos
			livro.moedas += d.ganho
		&"comprou":
			livro.sementes[d.semente] += d.quantos
			livro.moedas -= d.quantos * ajustes.cultivo(d.semente).semente
		&"comprou_peca":
			var c := ajustes.construcao(d.peca)
			livro.pecas[d.peca] += c.lote
			livro.moedas -= c.preco
			for x: String in c.custa:
				livro.itens[x] -= int(c.custa[x])
		&"construiu":
			if ajustes.construcao(d.peca).tipo != "vila" or livro.pecas[d.peca] > 0: # as da vila sao de graca, com ou sem a peca na mao
				livro.pecas[d.peca] -= 1
		&"retirou": livro.pecas[d.peca] += 1
		&"pintou": livro.itens.tinta -= int(d.cor >= 0)
		&"consertou":
			if d.com == "raspas":
				livro.itens.raspa -= ajustes.conserto.raspa
			else:
				livro.moedas -= ajustes.conserto.moedas
		&"cortou":                              # o que o Joao tira vai para a banca, que nao entra nesta conta
			if d.quem == &"pessoa":
				for x: String in Ajustes.objetos()[d.peca].da:
					livro.itens[x] += int(Ajustes.objetos()[d.peca].da[x])
		&"chamou":
			livro.moedas -= int(m.terras.dados(d.terra).preco)
			for x: String in m.terras.dados(d.terra).get("custa", {}):
				livro.itens[x] -= int(m.terras.dados(d.terra).custa[x])
		&"aumentou":
			var obra := m.vila.proxima_obra(d.morador)
			livro.moedas -= int(obra.moedas)
			for x: String in obra.custa:
				livro.itens[x] -= int(obra.custa[x])


## O que a noite traz so pode ser o que o resumo da manha conta.
func _noite(r: Dictionary) -> void:
	for a: Dictionary in r.vila.ajudas:
		if a.tipo == &"trouxe":
			for id: String in a.sementes:
				livro.sementes[id] += a.sementes[id]
		elif a.tipo == &"vendeu":
			livro.itens[a.item] -= a.n
			livro.moedas += a.moedas
	if r.presente > 0:
		var barata := m.da_estacao()[0]
		for c in m.da_estacao():
			barata = c if c.semente < barata.semente else barata
		livro.sementes[barata.id] += r.presente
	for c in ajustes.construcoes:               # casa, mesa, banca e lugar de trabalho de quem mora aqui e perdeu o seu
		if c.tipo == "vila" and livro.pecas[c.id] == 0 and m.obras.todas(c.id).is_empty() and (c.mora == "" or m.vila.estado.has(c.mora)) and (c.trabalho == "" or m.vila.tem_da_especie(c.trabalho)):
			livro.pecas[c.id] = m.economia.pecas[c.id]


## Tudo que existe de cada item, esteja onde estiver.
func _itens() -> Dictionary:
	var r := {}
	for id in m.economia.mochila:
		r[id] = m.economia.mochila[id] + m.economia.caixote[id]
	for o in m.obras.feitas.values():
		for lista: Dictionary in [o.entrada, o.saida]:
			for id: String in lista:
				r[id] += lista[id]
		if o.receita >= 0:
			var x := m.producao.receita(o)
			for id in x.entra:
				r[id] += x.entra[id]
		for x: Array in o.itens:
			r[x[0]] += 1
	return r


func _abrir_livro() -> void:
	livro = {moedas = m.economia.moedas, itens = _itens(), sementes = m.economia.sementes.duplicate(), pecas = m.economia.pecas.duplicate()}


func _fecha() -> String:
	if m.economia.moedas != livro.moedas:
		return "moedas: era para ter %d, tem %d" % [livro.moedas, m.economia.moedas]
	var tem := {itens = _itens(), sementes = m.economia.sementes, pecas = m.economia.pecas}
	for k: String in tem:
		for id: String in tem[k]:
			if tem[k][id] != livro[k][id] or tem[k][id] < 0:
				return "%s de %s: era para ter %d, tem %d" % [k, id, livro[k][id], tem[k][id]]
	if m.cultivos.canteiros.size() > m.economia.terra or m.economia.terra > m.maximo():
		return "canteiros demais"
	for c in ajustes.construcoes:               # tudo que a pessoa tem, venha de onde vier, esta no album
		if c.tipo == "enfeite" and (m.economia.pecas[c.id] > 0 or not m.obras.todas(c.id).is_empty()) and not m.vila.album.enfeites.has(c.id):
			return "%s fora do album" % c.id
	return ""


func _um(lista: Array) -> Variant:
	return lista[sorte.randi() % lista.size()]


func _onde() -> Vector2i:
	if sorte.randf() < 0.5 and not m.obras.feitas.is_empty():
		return _um(m.obras.feitas.keys())
	return Vector2i(sorte.randi_range(TERRENO.position.x, TERRENO.end.x), sorte.randi_range(TERRENO.position.y, TERRENO.end.y))


## Quase sempre uma obra em que a pergunta faz sentido; as vezes, qualquer lugar.
func _obra(serve: Callable) -> Vector2i:
	var lista := m.obras.feitas.values().filter(serve)
	return _um(lista).q if not lista.is_empty() and sorte.randf() < 0.9 else _onde()


func _coisa() -> Vector2i:
	var terra: String = _um(m.terras.em_obra.keys() + ["fazenda", "fazenda"])
	var todas := m.objetos.em(terra)
	return _um(todas) if not todas.is_empty() and sorte.randf() < 0.95 else _onde()


func _maquina() -> Vector2i:
	return _obra(func(o: Dictionary) -> bool: return m.producao.e_maquina(o))


## Um comeco com alguma coisa andando: caixote, forno, moinho e de volta, e as tres familias, com as casas longe da confusao.
func _comeco(com_familias := true) -> void:
	for x: Array in [["forno", 16, 7], ["moinho", 19, 7], ["granja", 9, 5], ["leiteria", 9, 10], ["fiacao", 18, 12], ["tacho", 11, 5], ["queijeira", 21, 5], ["tear", 21, 10],
			["esteira", 15, 8, 0], ["esteira", 18, 8, 0], ["esteira", 20, 9, 1], ["esteira", 20, 10, 2]] + range(14, 20).map(func(i: int) -> Array: return ["esteira", i, 10, 2]) + [["esteira", 13, 10, 3], ["esteira", 13, 9, 3]]:
		m.economia.pecas[x[0]] += 1
		_certo(m.construir(x[0], Vector2i(x[1], x[2]), x[3] if x.size() > 3 else 0), "comeco: %s" % [x])
	for i in (3 if com_familias else 0):
		AMIGOS.ensinar(m, ["galinha", "vaca", "ovelha"][i], 1)
		m.obras.por("casa_" + ["galinha", "vaca", "ovelha"][i], Vector2i(9 + i * 4, 18), Vector2i(3, 3))


## Um comando qualquer. Devolve o nome e se deu certo.
func _comando() -> Array:
	var q := _onde()
	var pecas := m.economia.pecas.keys().filter(func(id: String) -> bool: return m.economia.pecas[id] > 0)
	match sorte.randi() % 33:
		0, 1: return ["abrir", m.abrir(q)]
		2: return ["fechar", sorte.randi() % 4 == 0 and m.fechar(_um(m.cultivos.canteiros.keys() + [q]))]
		3, 4: return ["plantar", m.plantar(_um(m.cultivos.canteiros.keys() + [q]), _um(ajustes.cultivos if sorte.randf() < 0.2 else m.da_estacao()).id)]
		5: return ["regar", m.regar(_um(m.cultivos.canteiros.keys() + [q]))]
		6, 7: return ["colher", m.colher(_um(m.cultivos.canteiros.keys() + [q]))]
		8: return ["vender", m.vender(_um(m.economia.mochila.keys()), sorte.randi_range(-2, 5))]
		9: return ["vender_tudo", sorte.randi() % 4 == 0 and m.vender_tudo() > 0]
		10: return ["sementes", m.comprar_sementes(_um(ajustes.cultivos if sorte.randf() < 0.2 else m.da_estacao()).id, sorte.randi_range(-1, 6))]
		11:
			var preco := m.preco_da_terra()
			var deu := m.comprar_terra()
			livro.moedas -= preco if deu else 0
			return ["terra", deu]
		12: return ["chamar", m.chamar(_um(m.terras.todas()))]
		13, 14: return ["peca", m.comprar_peca(_um(ajustes.construcoes).id)]
		15: return ["construir", not pecas.is_empty() and m.construir(_um(pecas), q, sorte.randi_range(-3, 7))]
		16, 17, 18: return ["esteira", m.construir("esteira", q, sorte.randi() % 4)]
		19:
			var o := m.obras.em(q)
			var tinta: bool = not o.is_empty() and o.cor >= 0
			var deu := sorte.randi() % 3 == 0 and m.retirar(q)
			if deu and tinta:                   # a tinta volta para a mao
				livro.itens.tinta += 1
			return ["retirar", deu]
		20: return ["mover", m.mover(q, _onde(), sorte.randi_range(-1, 5))]
		21: return ["girar", m.girar(q, sorte.randi_range(-1, 5))]
		22: return ["pintar", m.pintar(_obra(func(o: Dictionary) -> bool: return m.pode_pintar(o.q)), sorte.randi_range(-3, 30))]
		23: return ["pegar", m.pegar(_maquina()) > 0]
		24: return ["abastecer", m.abastecer(_maquina()) > 0]
		25: return ["escolher", m.escolher(_maquina(), "" if sorte.randi() % 2 == 0 else Producao.chave(_um(ajustes.receitas)))]
		26:
			var quem: String = _um(["galinha", "vaca", "ovelha", "tatu"])
			for id: String in ["madeira", "pedra", "tijolo"]: # a obra pede muito de tres coisas: ao acaso, nunca daria
				if sorte.randi() % 2 == 0:
					m.economia.mochila[id] += 30
					livro.itens[id] += 30
			return ["aumentar", m.aumentar(quem)]
		27:
			var p: Pesquisa = _um(ajustes.pesquisas)
			var custo := m.custo(p.id)
			var deu := m.pesquisar(p.id)
			if deu:
				for id: String in custo:
					livro.itens[id] -= int(custo[id])
			return ["pesquisar", deu]
		28: return ["arrumar", m.arrumar() > 0]
		29, 30: return ["golpear", not m.golpear(_coisa()).is_empty()]
		31: return ["marcar", m.marcar(_coisa())]
	return ["consertar", m.consertar(_obra(func(o: Dictionary) -> bool: return o.rachada))]


## Alguem deixou coisa boa no caminho: sem isto, ao acaso, a fazenda so empobrece.
func _presente() -> void:
	var e := m.economia
	for vez in 3:
		var id: String = _um(e.mochila.keys())
		var n := sorte.randi_range(1, 12)
		(e.mochila if sorte.randi() % 2 else e.caixote)[id] += n
		livro.itens[id] += n
	var p: Construcao = _um(ajustes.construcoes)
	if p.tipo != "vila" and not (p.unica and m.tem_peca(p.id)): # casa, mesa e banca so vem com quem chega
		e.pecas[p.id] += 1
		livro.pecas[p.id] += 1
		m.mudou_bolsa.emit()                    # como faz toda regra que da alguma coisa
	var ganhou := sorte.randi_range(0, 900)
	e.moedas += ganhou
	livro.moedas += ganhou
	var rachar := m.obras.feitas.values().filter(func(o: Dictionary) -> bool: return m.producao.e_maquina(o))
	if not rachar.is_empty() and sorte.randi() % 3 == 0:
		_um(rachar).rachada = true
	if m.vila._ultima_chegada > 9999 and sorte.randi() % 4 == 0: # a amizade sobe. Quando podem vir pelo portao, ela sobe sozinha
		AMIGOS.ensinar(m, _um(ajustes.moradores).id, sorte.randi_range(1, 5))


func teste_cinco_mil_comandos() -> void:
	fez.clear()
	for semente in 5:
		sorte.seed = 100 + semente
		_assumir(_fazer())
		m.com_ataques = false
		m.relogio.dia = 1 + 14 * (semente % 4)
		_abrir_livro()
		_comeco()
		_abrir_livro()
		for i in 1000:
			var c := _comando()
			fez[c[0]] = fez.get(c[0], 0) + int(c[1])
			var ruim := _fecha()
			if ruim != "":
				_certo(false, "semente %d, comando %d (%s): %s" % [semente, i, c[0], ruim])
				return
			if i % 4 == 0:
				_presente()
			if i % 3 == 0:
				m.adiantar(mini(sorte.randi_range(1, 400), m.relogio.duracao_dia - 1 - m.relogio.passos))
				ruim = _fecha()
			if i % 25 == 24:
				m.dormir()
				ruim = _fecha()
			if ruim == "" and i % 40 == 39:
				ruim = _ida_e_volta()
			if ruim != "":
				_certo(false, "semente %d, depois do comando %d (%s): %s" % [semente, i, c[0], ruim])
				return
		_certo(true, "")
	print("       ", fez)
	for nome: String in fez:
		_certo(fez[nome] >= 5, "%s quase nunca deu certo: %d" % [nome, fez[nome]])


## O primeiro lugar em que dois dados guardados deixam de ser iguais.
static func _diferenca(a: Variant, b: Variant, onde := "") -> String:
	if JSON.stringify(a) == JSON.stringify(b):
		return ""
	if a is Dictionary and b is Dictionary and a.keys() == b.keys():
		for k: Variant in a:
			if JSON.stringify(a[k]) != JSON.stringify(b[k]):
				return _diferenca(a[k], b[k], "%s/%s" % [onde, k])
	if a is Array and b is Array and a.size() == b.size():
		for i in a.size():
			if JSON.stringify(a[i]) != JSON.stringify(b[i]):
				return _diferenca(a[i], b[i], "%s/%d" % [onde, i])
	return "%s: %s e %s" % [onde, a, b]


## Guarda, abre, guarda de novo: o mesmo arquivo. E a copia, andando passo a passo, chega aonde a original chega de um pulo.
func _ida_e_volta() -> String:
	var texto := JSON.stringify(m.para_dados())
	var n := _fazer()
	n.com_ataques = m.com_ataques
	if not n.de_dados(JSON.parse_string(texto)):
		return "nao abriu"
	if JSON.stringify(n.para_dados()) != texto:
		return "voltou diferente: " + _diferenca(n.para_dados(), m.para_dados())
	var passos := sorte.randi_range(50, 700)
	passos = mini(passos, m.relogio.duracao_dia - 1 - m.relogio.passos)
	m.adiantar(passos)
	for i in passos:
		n.passo()
	if JSON.stringify(n.para_dados()) != JSON.stringify(m.para_dados()):
		return "%d passos de uma vez deram outra coisa: %s" % [passos, _diferenca(n.para_dados(), m.para_dados())]
	m.fato.disconnect(_fato)
	m.producao.terminou.disconnect(_terminou)
	m.virou_dia.disconnect(_noite)
	_assumir(n)                                 # quem continua e a que voltou do arquivo
	return _fecha()


## A fazenda ao acaso e a vila de verdade vivendo nela: ninguem deixa numero negativo, e guardar no meio da baderna devolve a mesma partida.
func teste_caos_com_vizinhos() -> void:
	for semente in 3:
		sorte.seed = 500 + semente
		m = _fazer()
		m.vila._ultima_chegada = -99            # aqui podem vir
		m.com_ataques = false
		m.semente = semente
		livro = {moedas = 0, itens = _itens(), sementes = {}, pecas = m.economia.pecas.duplicate()}
		_comeco(false)
		var viz := Vizinhanca.new(m)
		viz.cofre = 100
		viz.centro = Vector2i(6, 20)
		viz.roca = TERRENO
		for dia in 60:
			for i in 12:
				_comando()
			_presente()
			viz.dia()
			for onde: Dictionary in [m.economia.mochila, m.economia.caixote, m.economia.sementes, m.economia.pecas, m.vila.mesa, m.vila.banca, {moedas = m.economia.moedas}]:
				for id: String in onde:
					if onde[id] < 0:
						_certo(false, "semente %d, dia %d: %s negativo" % [semente, dia, id])
						return
			var texto := JSON.stringify(m.para_dados())
			var n := _fazer()
			n.com_ataques = false
			_certo(n.de_dados(JSON.parse_string(texto)), "abre")
			m.dormir()
			n.dormir()
			var ruim := _diferenca(n.para_dados(), m.para_dados())
			if ruim != "":
				_certo(false, "semente %d, dia %d: a copia acordou diferente em %s" % [semente, dia, ruim])
				return
		_certo(m.vila.estado.size() >= 5, "vieram: %s" % [m.vila.niveis])
		print("       semente %d: %s %s" % [semente, m.vila.niveis, viz.conta])


## Agora com os Ressecados: so somem as coisas que o relatorio diz, e a partida guardada no meio da noite acorda igual.
func teste_caos_com_ataque() -> void:
	for semente in 2:
		sorte.seed = 900 + semente
		m = _fazer()
		m.semente = semente
		_abrir_livro()
		_comeco()
		var fim := []
		m.virou_dia.connect(func(r: Dictionary) -> void: fim.append(r.ataque))
		for dia in 15:
			for i in 12:
				_abrir_livro()
				_comando()
				if i % 3 == 0:
					_presente()
			var antes := 0
			for id: String in _itens():
				antes += _itens()[id]
			var produziu := [0]
			var conta := func(o: Dictionary, _id: String, quantos: int) -> void:
				produziu[0] += quantos
				if m.producao.trabalho(o) == "":
					var r: Receita = m.producao.receitas_de(o.id)[o.ultima]
					for x in r.entra:
						produziu[0] -= r.entra[x]
			m.producao.terminou.connect(conta)
			m.adiantar(m.relogio.duracao_dia - 1 - m.relogio.passos)
			while m.relogio.passos < m.relogio.duracao_dia + 100: # ate dez segundos dentro da noite
				m.passo()
			_certo(not m.em_ataque() or not (m.abrir(Vector2i(20, 12)) or m.vender_tudo() > 0 or m.comprar_peca("vaso")), "no ataque ninguem compra nem planta")
			var n := _fazer()
			var texto := JSON.stringify(m.para_dados())
			_certo(n.de_dados(JSON.parse_string(texto)), "abre no meio da noite")
			m.dormir()
			n.dormir()
			if JSON.stringify(m.para_dados()) != JSON.stringify(n.para_dados()):
				_certo(false, "semente %d, dia %d: a noite guardada acordou diferente: %s" % [semente, dia, _diferenca(n.para_dados(), m.para_dados())])
				return
			m.producao.terminou.disconnect(conta)
			var depois := 0
			for id: String in _itens():
				depois += _itens()[id]
			var r: Dictionary = fim[-1]
			var era: int = antes + produziu[0] - int(r.get("itens", 0)) + int(r.get("raspas", r.get("cairam", 0)))
			_certo(depois == era, "semente %d, dia %d: era para ter %d coisas, tem %d. %s" % [semente, dia, era, depois, r])


## Nome que nao existe, lugar fora do mapa, quantidade negativa: recusa quieto e nao muda nada.
func teste_comandos_tortos() -> void:
	_assumir(_fazer())
	_abrir_livro()
	_comeco()
	var foto := func() -> Dictionary:
		var d := m.para_dados().duplicate(true)
		d.obras.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return str(a) < str(b)) # mudar de lugar troca a ordem na lista, e so
		return d
	var antes: Dictionary = foto.call()
	var deu := []
	for q: Vector2i in [Vector2i(-99, 4), Vector2i(500, 500), Grade.NADA, Vector2i(13, 8)]:
		deu += [not m.golpear(q).is_empty(), m.marcar(q), m.abrir(q), m.fechar(q), m.plantar(q, "repolho"), m.regar(q), m.colher(q), m.construir("vaso", q), m.retirar(q), m.mover(q, Vector2i(14, 13)), m.girar(q),
			m.pintar(q, 1), m.pegar(q) > 0, m.abastecer(q) > 0, m.escolher(q, "milho"), m.consertar(q)]
	for id: String in ["", "nada", "Milho"]:
		deu += [m.vender(id, 1), m.comprar_sementes(id, 1), m.comprar_peca(id), m.construir(id, Vector2i(14, 13)), m.plantar(Vector2i(14, 13), id), m.chamar(id), m.pesquisar(id), m.aumentar(id), m.falta_para(id) == "",
			m.escolher(Vector2i(16, 7), id if id != "" else "nada")]
	deu += [m.vender("milho", -3), m.vender("milho", 0), m.comprar_sementes("milho", 0), m.comprar_sementes("milho", -9), m.mover(Vector2i(16, 7), Vector2i(-50, 0)), m.vender("raspa", 1)]
	_igual(deu.filter(func(x: bool) -> bool: return x), [], "tudo recusado")
	_igual(_diferenca(foto.call(), antes), "", "e nada mudou")
