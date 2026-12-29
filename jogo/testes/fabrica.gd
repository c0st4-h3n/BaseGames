extends "res://testes/base.gd"
## Construir, maquinas, esteira, irrigador, laboratorio e partida guardada com tudo dentro.

const CX := Vector2i(13, 8)
var m: Mundo


func _novo() -> Mundo:
	m = Mundo.new(load("res://dados/ajustes.tres"), Grade.new())
	m.por_fixa(Obras.CAIXOTE, CX, Vector2i(2, 1))
	m.economia.moedas = 9999
	for id in m.economia.pecas:
		m.economia.pecas[id] = 40
	return m


## Risca uma esteira por uma lista de quadrados vizinhos.
func _linha(quadrados: Array[Vector2i], ultimo := -1) -> void:
	for i in quadrados.size():
		var g := Obras.DIRECOES.find(quadrados[i + 1] - quadrados[i]) if i + 1 < quadrados.size() else ultimo
		_certo(m.construir("esteira", quadrados[i], g), "esteira em %s: %s" % [quadrados[i], m.impede("esteira", quadrados[i])])


func _passos(n: int) -> void:
	for i in n:
		m.producao.passo()


## caixote -> moinho -> forno -> caixote, numa volta so
func _volta() -> void:
	_certo(m.construir("moinho", Vector2i(17, 7)) and m.construir("forno", Vector2i(21, 7)), "maquinas")
	_linha([Vector2i(15, 8), Vector2i(16, 8)], 0)
	_linha([Vector2i(19, 8), Vector2i(20, 8)], 0)
	_linha([Vector2i(22, 6), Vector2i(22, 5), Vector2i(21, 5), Vector2i(20, 5), Vector2i(19, 5), Vector2i(18, 5), Vector2i(17, 5), Vector2i(16, 5), Vector2i(15, 5), Vector2i(14, 5), Vector2i(14, 6), Vector2i(14, 7)], 1)


## O criterio do marco: uma abobora sai do caixote e volta como doce sem ninguem carregar.
func teste_abobora_vira_doce_sozinha() -> void:
	_novo()
	_volta()
	m.economia.mochila.abobora = 1
	_igual(m.para_guardar(), 1, "a esteira quer a abobora")
	m.arrumar()
	_igual(m.economia.mochila.abobora, 0, "foi para o caixote")
	var n := 0
	while m.economia.caixote.doce == 0 and n < 2000:
		m.producao.passo()
		n += 1
	_igual(m.economia.caixote.doce, 1, "voltou como doce")
	print("       abobora virou doce em %.0f s" % (n / 10.0))
	_igual(m.economia.caixote.abobora, 0, "e a abobora sumiu")


func teste_volta_nunca_entope() -> void:
	_novo()
	_volta()
	m.economia.caixote.milho = 40
	m.economia.caixote.abobora = 30
	m.economia.caixote.repolho = 5
	_passos(14000)
	var e := m.economia
	_igual([e.caixote.milho, e.caixote.abobora, e.caixote.fuba], [0, 0, 0], "tudo foi usado")
	_igual([e.caixote.broa, e.caixote.doce, e.caixote.repolho], [20, 30, 5], "tudo voltou pronto, e o repolho nem saiu")
	_certo(m.producao.parada(), "e a fabrica parou")


## Nada aparece nem some, em qualquer desenho de esteira, com gente mexendo no meio.
func teste_nada_some_na_bagunca() -> void:
	var sorte := RandomNumberGenerator.new()
	var piores := 0
	for vez in 60:
		sorte.seed = vez
		_novo()
		m.economia.caixote.milho = 30
		m.economia.caixote.abobora = 20
		for i in 160:
			var q := Vector2i(sorte.randi_range(10, 20), sorte.randi_range(5, 12))
			match sorte.randi() % 9:
				0, 1, 2, 3: m.construir("esteira", q, sorte.randi() % 4)
				4: m.construir(["moinho", "forno"][sorte.randi() % 2], q)
				5: m.retirar(q)
				6: m.mover(q, Vector2i(sorte.randi_range(10, 20), sorte.randi_range(5, 12)))
				7: m.pegar(q); m.abastecer(q)
				8: m.girar(q)
			_passos(sorte.randi_range(1, 60))
		# em abobora: 1 milho = 1 fuba, meia broa = 1 milho
		var milhos := 0
		var aboboras := 0
		var contas: Array = [m.economia.mochila, m.economia.caixote]
		for o: Dictionary in m.obras.feitas.values():
			contas.append(o.entrada)
			contas.append(o.saida)
			for x: Array in o.itens:
				contas.append({x[0]: 1})
			if o.receita >= 0:
				var r := m.producao.receita(o)
				contas.append(r.entra)
			if o.itens.size() > Producao.CABEM:
				piores += 1
		for c: Dictionary in contas:
			milhos += c.get("milho", 0) + c.get("fuba", 0) + 2 * c.get("broa", 0)
			aboboras += c.get("abobora", 0) + c.get("doce", 0)
		if milhos != 30 or aboboras != 20 or piores > 0:
			_certo(false, "partida %d: milho %d, abobora %d, esteiras cheias demais %d" % [vez, milhos, aboboras, piores])
			return
	_certo(true, "")


## Faltou moeda no meio da obra: a linha pela metade nao pode levar a colheita embora. O produto espera na maquina, e anda quando a linha chega.
func teste_esteira_pela_metade_nao_puxa() -> void:
	_novo()
	_certo(m.construir("moinho", Vector2i(17, 7)) and m.construir("forno", Vector2i(23, 7)), "maquinas")
	_linha([Vector2i(15, 8), Vector2i(16, 8)], 0)
	_linha([Vector2i(19, 8), Vector2i(20, 8)], 0)
	m.economia.caixote.milho = 6
	_passos(3000)
	var moinho := m.obras.em(Vector2i(17, 7))
	_certo(m.obras.todas("esteira").all(func(o: Dictionary) -> bool: return o.itens.is_empty()), "nada ficou parado na esteira")
	_igual(m.acao_na_obra(moinho), &"pegar", "o fuba esta no moinho, para pegar")
	var fez: int = moinho.saida.fuba
	_certo(fez > 0 and m.pegar(moinho.q) == fez and m.economia.mochila.fuba == fez, "e a pessoa pega")
	m.economia.caixote.milho = 6
	_linha([Vector2i(21, 8), Vector2i(22, 8)], 0)
	_passos(3000)
	_certo(m.obras.em(Vector2i(23, 7)).saida.get("broa", 0) > 0, "completou a linha: o fuba anda e vira broa")
	# em roda, sem chegar a nada, tambem nao puxa
	_novo()
	m.construir("moinho", Vector2i(17, 7))
	_linha([Vector2i(19, 8), Vector2i(20, 8), Vector2i(20, 9), Vector2i(19, 9)], 3)
	_certo(not m.producao.tem_saida(Vector2i(17, 7)), "esteira em roda nao leva a lugar nenhum")


func teste_curvas_e_lados() -> void:
	_novo()
	_linha([Vector2i(5, 5), Vector2i(6, 5), Vector2i(6, 6), Vector2i(6, 7)], 1)
	_igual(m.producao.vem_de(m.obras.em(Vector2i(6, 5))), 0, "curva: vem da esquerda e desce")
	_igual(m.producao.vem_de(m.obras.em(Vector2i(6, 6))), 1, "reta")
	m.construir("esteira", Vector2i(5, 6), 0)
	_igual(m.producao.vem_de(m.obras.em(Vector2i(6, 6))), 1, "com um de tras e um do lado, continua reta")
	m.construir("moinho", Vector2i(8, 8))
	_linha([Vector2i(10, 8), Vector2i(11, 8)], 0)
	m.construir("esteira", Vector2i(8, 10), 0)
	_igual(m.producao.vem_de(m.obras.em(Vector2i(8, 10))), 1, "comeca do lado da maquina: curva que sai dela")


func teste_na_mao() -> void:
	_novo()
	m.construir("moinho", Vector2i(5, 5))
	var o := m.obras.em(Vector2i(6, 6))
	_igual(m.acao_na_obra(o), &"", "sem nada para fazer")
	m.economia.mochila.milho = 25
	_igual(m.acao_na_obra(o), &"abastecer", "tem milho")
	_igual(m.abastecer(o.q), 20, "cabem 20")
	_igual(m.economia.mochila.milho, 5, "sobraram 5")
	_passos(151)
	_igual(m.acao_na_obra(o), &"pegar", "ficou pronto")
	_igual(m.pegar(o.q), 1, "pegou")
	_igual(m.economia.mochila.fuba, 1, "fuba na mochila")
	var antes := m.economia.mochila.milho
	m.retirar(o.q)
	_igual(m.economia.mochila.milho, antes + 19, "guardar a maquina devolve tudo que tinha dentro")
	m.economia.caixote.broa = 2
	m.arrumar()
	_igual(m.economia.mochila.broa, 2, "sem esteira, o que estava no caixote volta para a mao")


func teste_irrigador() -> void:
	_novo()
	m.economia.terra = 36
	for y in 6:
		for x in 6:
			m.abrir(Vector2i(4 + x, 12 + y))
	m.economia.sementes.milho = 36
	m.construir("irrigador", Vector2i(10, 14))
	_igual(m.cobertos.size(), 24, "24 canteiros")
	var sede := 0
	for q in m.cultivos.canteiros:
		m.plantar(q, "milho")
		sede += 1 if m.cultivos.com_sede(q) else 0
	_igual(sede, 12, "plantou no alcance, ja sai regado")
	m.dormir()
	sede = 0
	var cresceu := 0
	for q in m.cultivos.canteiros:
		sede += 1 if m.cultivos.com_sede(q) else 0
		cresceu += m.cultivos.canteiros[q].idade
	_igual([sede, cresceu], [12, 24], "cresceram os 24, e de manha ja estao regados")
	m.retirar(Vector2i(10, 14))
	_igual(m.cobertos.size(), 0, "tirou, acabou")


func teste_construir_e_pesquisar() -> void:
	_novo()
	for id in m.economia.pecas:
		m.economia.pecas[id] = 0
	m.economia.moedas = 100
	_certo(not m.comprar_peca("forno"), "forno precisa de pesquisa")
	_certo(not m.pode_pesquisar("forno"), "sem fuba")
	m.economia.mochila.fuba = 1
	m.economia.caixote.fuba = 3
	_certo(not m.pesquisar("esteira"), "esteira vem depois do forno")
	_certo(m.pesquisar("forno") and m.pesquisar("esteira"), "usa mochila e caixote")
	_igual(m.economia.total("fuba"), 0, "gastou")
	_certo(m.comprar_peca("esteira"), "comprou")
	_igual([m.economia.pecas.esteira, m.economia.moedas], [10, 70], "lote de 10")
	_certo(m.impede("esteira", CX) != "" and m.impede("moinho", Vector2i(12, 7)) != "", "nao passa por cima")
	m.abrir(Vector2i(5, 5))
	_certo(not m.construir("esteira", Vector2i(5, 5)), "nem do canteiro")
	_certo(m.construir("esteira", Vector2i(6, 5)) and not m.abrir(Vector2i(6, 5)), "nem o canteiro da obra")
	_certo(m.mover(Vector2i(6, 5), Vector2i(7, 5)) and not m.obras.tem(Vector2i(6, 5)), "mudou")
	_certo(not m.mover(Vector2i(7, 5), Vector2i(5, 5)) and m.obras.tem(Vector2i(7, 5)), "nao deu e ficou onde estava")
	_certo(not m.retirar(CX), "o caixote nao sai")
	m.economia.sabe["virote"] = true
	_certo(m.comprar_peca("virote") and not m.comprar_peca("virote"), "o virote se compra uma vez so")
	_certo(not m.construir("virote", Vector2i(9, 9)), "e nao vai no chao")


func teste_rachada() -> void:
	_novo()
	m.construir("moinho", Vector2i(5, 5))
	var o := m.obras.em(Vector2i(5, 5))
	m.economia.mochila.milho = 3
	m.abastecer(o.q)
	o.rachada = true
	_passos(400)
	_igual(o.saida, {}, "rachada nao trabalha")
	_igual(m.acao_na_obra(o), &"consertar", "pede conserto")
	m.economia.moedas = 20
	_certo(m.consertar(o.q) and m.economia.moedas == 5, "com moedas")
	o.rachada = true
	_certo(not m.consertar(o.q), "sem nada nao da")
	m.economia.mochila.raspa = 2
	_certo(m.consertar(o.q) and m.economia.moedas == 5, "com raspas")


func teste_ida_e_volta() -> void:
	_novo()
	_volta()
	m.economia.caixote.milho = 9
	m.economia.caixote.abobora = 9
	m.economia.sabe["forno"] = true
	_passos(333)
	var texto := JSON.stringify(m.para_dados())
	var a := m
	_novo()
	_certo(m.de_dados(JSON.parse_string(texto)), "abriu")
	_igual(JSON.stringify(m.para_dados()), texto, "voltou igual")
	for x: Mundo in [a, m]:
		for i in 6000:
			x.producao.passo()
	_igual(m.economia.caixote, a.economia.caixote, "e continua igual depois")
	# uma partida do Marco 1 abre, com as pecas do comeco
	_novo()
	_certo(m.de_dados({versao = 1, dia = 3, moedas = 50, canteiros = [[20, 20, "milho", 1, true]]}), "partida antiga")
	_igual([m.relogio.dia, m.cultivos.canteiros.size()], [1, 1], "com o que tinha, do dia 1")
	# e uma torta nao derruba
	for torto: Variant in [[null], [{}], [{id = "moinho"}], [{id = "moinho", q = ["x", 1]}], [{id = "forno", q = [5, 5], receita = 99, falta = -1, entrada = [], itens = 3}],
			[{id = "esteira", q = [5, 5], giro = "a", itens = [[1], ["milho", 99, 99], ["uva", 1, 1]]}], [{id = "moinho", q = [31, 23]}], [{id = "moinho", q = [13, 8]}]]:
		_novo()
		_certo(m.de_dados({versao = 2, canteiros = [], obras = torto}), "torta %s" % [torto])
		_passos(50)


## A noite inteira de uma vez, com a fabrica cheia: tem que caber embaixo da cortina.
func teste_noite_de_uma_vez() -> void:
	_novo()
	_volta()
	m.economia.caixote.milho = 90
	m.economia.caixote.abobora = 90
	var hora := Time.get_ticks_usec()
	m.dormir()
	print("       5 minutos de fabrica em %.0f ms" % ((Time.get_ticks_usec() - hora) / 1000.0))
	_certo(m.economia.caixote.broa + m.economia.caixote.doce >= 9, "trabalhou enquanto dormia")
