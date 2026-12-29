extends "res://testes/base.gd"
## O ano inteiro: que dia e hoje, o que se planta em cada estacao e o que acontece na troca.

var ajustes: Ajustes = load("res://dados/ajustes.tres")


func teste_calendario() -> void:
	_igual([Calendario.dia_da_semana(1), Calendario.estacao(1), Calendario.dia_da_estacao(1), Calendario.ano(1)], [0, 0, 1, 1], "dia 1 e segunda de primavera")
	_igual([Calendario.nome_do_dia(6), Calendario.feira(6), Calendario.feira(7), Calendario.feira(13)], ["sábado", true, false, true], "feira todo sabado")
	_igual([Calendario.estacao(14), Calendario.estacao(15), Calendario.estacao(28), Calendario.estacao(29), Calendario.estacao(56), Calendario.estacao(57)], [0, 1, 1, 2, 3, 0], "troca de estacao")
	_igual([Calendario.ano(56), Calendario.ano(57), Calendario.dia_da_estacao(57), Calendario.dia_da_semana(57)], [1, 2, 1, 0], "o ano novo comeca numa segunda")
	_igual([Calendario.restam(1), Calendario.restam(14), Calendario.restam(15)], [14, 1, 14], "quanto falta para a estacao acabar")
	_igual(Calendario.da_estacao(30).id, "outono", "a cara da estacao")
	var festas := []
	for dia in range(1, 113):
		var f := Calendario.festa(dia)
		if not f.is_empty():
			festas.append(f.id)
			_igual([Calendario.dia_da_estacao(dia), Calendario.dia_da_semana(dia)], [14, 6], "festa e no domingo do dia 14")
	_igual(festas, ["flores", "luau", "colheita", "junina", "flores", "luau", "colheita", "junina"], "quatro festas por ano, em ordem")
	# a tabela e as contas falam a mesma lingua
	var t := Ajustes.calendario()
	_igual([int(t.dias_por_estacao), t.estacoes.size(), t.dias_da_semana.size()], [Calendario.ESTACAO, Calendario.ANO / Calendario.ESTACAO, Calendario.SEMANA], "calendario.json")
	# dia torto nao derruba
	_igual([Calendario.estacao(0), Calendario.dia_da_estacao(-13), Calendario.ano(-5)], [3, 1, 1], "dia zero ou negativo")


func _mundo(dia := 1) -> Mundo:
	var m := Mundo.new(ajustes, Grade.new())
	m.por_fixa(Obras.CAIXOTE, Vector2i(5, 5), Vector2i(2, 1))
	m.com_ataques = false
	m.relogio.dia = dia
	return m


func teste_cada_estacao_tem_o_que_plantar() -> void:
	for e in 4:
		var m := _mundo(1 + e * Calendario.ESTACAO)
		var nomes := m.da_estacao().map(func(c: Cultivo) -> String: return c.id)
		_igual(nomes.size(), 3, "tres plantas na estacao %d" % e)
		_certo(m.da_estacao().any(func(c: Cultivo) -> bool: return c.semente <= 5), "uma delas e barata: %s" % [nomes])
		for casa: String in ["galinheiro", "curral", "ovelheiro"]:
			_certo(nomes.any(func(id: String) -> bool: return m.producao.usa(casa, id)), "%s tem o que comer na estacao %d" % [casa, e])
		for c in ajustes.cultivos:
			_igual(m.na_estacao(c.id), c.id in nomes, "%s na estacao %d" % [c.id, e])


## De 2 a 3 enfeites so vendem numa estacao. Fora dela nao se compra, e quem ja tem usa o ano todo.
func teste_enfeite_de_cada_estacao() -> void:
	var todos: Array[Construcao] = ajustes.construcoes.filter(func(c: Construcao) -> bool: return c.estacao >= 0)
	_certo(todos.size() in range(8, 13), "de 8 a 12: %d" % todos.size())
	for c in todos:
		_certo(c.tipo == "enfeite" and c.festa == "" and c.morador == "" and c.pesquisa == "" and not c.unica and not ajustes.pecas.has(c.id), "%s ja depende de outra coisa" % c.id)
	for e in 4:
		var m := _mundo(3 + e * Calendario.ESTACAO)
		_certo(m.enfeites_da_estacao(e).size() in [2, 3], "%d enfeites na estacao %d" % [m.enfeites_da_estacao(e).size(), e])
		m.economia.moedas = 99999
		for id in ajustes.itens():
			m.economia.mochila[id] = 99
		for c in todos:
			var antes := [m.economia.moedas, m.economia.mochila.duplicate()]
			if c.estacao == e:
				_certo(m.falta_para(c.id) == "" and m.comprar_peca(c.id) and m.economia.moedas == antes[0] - c.preco, "%s vende na estacao %d: %s" % [c.id, e, m.falta_para(c.id)])
				continue
			_igual(m.falta_para(c.id), "Volta " + ["na primavera.", "no verão.", "no outono.", "no inverno."][c.estacao], c.id)
			_certo(not m.comprar_peca(c.id) and [m.economia.moedas, m.economia.mochila] == antes and m.economia.pecas[c.id] == 0, "%s fora da estacao nao vende nem cobra" % c.id)
			m.economia.pecas[c.id] = 1
			var q := Vector2i(12, 12)
			_certo(m.construir(c.id, q) and m.mover(q, Vector2i(16, 12)) and m.retirar(Vector2i(16, 12)) and m.economia.pecas[c.id] == 1, "%s que ja e da pessoa se usa o ano todo" % c.id)


## Na banca do Quati tambem.
func teste_loja_na_estacao() -> void:
	var veio := {}
	for dia in range(1, 4 * Calendario.ANO):
		for s in 4:
			var sorte := RandomNumberGenerator.new()
			sorte.seed = hash([dia, s])
			for o in Loja.sortear(ajustes, {}, true, {}, dia, sorte):
				var c := ajustes.construcao(o.id) if o.tipo == "construcao" else null
				if c != null and c.estacao >= 0:
					veio[c.id] = true
					if c.estacao != Calendario.estacao(dia):
						_certo(false, "%s na banca no dia %d" % [c.id, dia])
	_igual(veio.size(), ajustes.construcoes.filter(func(c: Construcao) -> bool: return c.estacao >= 0).size(), "todos passam pela banca na epoca deles")


## Semente so se compra e so se planta na estacao. O que ja esta na terra termina, e a semente que sobrou espera o ano que vem.
func teste_troca_de_estacao() -> void:
	var m := _mundo(Calendario.ESTACAO - 1)
	var viradas := []
	m.virou_dia.connect(func(r: Dictionary) -> void: viradas.append(r.nova_estacao))
	_certo(not m.comprar_sementes("tomate", 1) and not m.plantar(Vector2i(9, 9), "tomate"), "tomate na primavera, nao")
	m.abrir(Vector2i(9, 9)); m.abrir(Vector2i(10, 9))
	_certo(m.comprar_sementes("abobora", 2) and m.plantar(Vector2i(9, 9), "abobora"), "abobora no fim da primavera")
	for i in 3:
		m.regar(Vector2i(9, 9))
		m.dormir()
	_igual(viradas, [false, true, false], "avisa a estacao nova na manha certa")
	_igual(m.relogio.dia, 16, "ja e verao")
	_certo(m.cultivos.pronto(Vector2i(9, 9)) and m.colher(Vector2i(9, 9)), "a abobora terminou no verao")
	_igual(m.economia.mochila.abobora, 1, "e foi colhida")
	_igual(m.economia.sementes.abobora, 1, "a semente que sobrou continua")
	_certo(not m.pode_plantar(Vector2i(10, 9), "abobora") and not m.plantar(Vector2i(10, 9), "abobora"), "mas no verao ela espera")
	_certo(not m.comprar_sementes("abobora", 1), "nem se vende")
	_certo(m.comprar_sementes("tomate", 1) and m.plantar(Vector2i(10, 9), "tomate"), "agora tomate")
	m.relogio.dia = Calendario.ANO + 1
	_certo(m.pode_plantar(Vector2i(9, 9), "abobora"), "no ano seguinte ela volta")


## Quem gastou tudo recebe seis sementes da estacao em que esta, mesmo com o bolso cheio de semente que nao serve agora.
func teste_socorro_em_toda_estacao() -> void:
	for dia in [1, 14, 15, 28, 29, 42, 43, 56, 57, 200]:
		var m := _mundo(dia)
		m.economia.moedas = 1
		for c in ajustes.cultivos:
			m.economia.sementes[c.id] = 0 if c.estacao == Calendario.estacao(dia + 1) else 4 # as que nao servem amanha
		m.dormir()
		var hoje := m.da_estacao()
		var veio := hoje.filter(func(c: Cultivo) -> bool: return m.economia.sementes[c.id] >= 6)
		_certo(veio.size() >= 1, "dia %d: veio semente da estacao" % dia)
		if veio.is_empty():
			continue
		m.abrir(Vector2i(9, 9))
		_certo(m.plantar(Vector2i(9, 9), veio[0].id), "dia %d: e da para plantar" % dia)
		var antes: int = m.economia.sementes[veio[0].id]
		m.dormir()
		_igual(m.economia.sementes[veio[0].id], antes, "dia %d: uma vez so" % dia)
	# e com seis da mais barata, sempre da para comprar mais
	for e in 4:
		var c: Cultivo = _mundo(1 + e * Calendario.ESTACAO).da_estacao().reduce(func(a: Cultivo, b: Cultivo) -> Cultivo: return a if a.semente <= b.semente else b)
		_certo(c.venda >= c.semente * 2, "%s paga duas sementes" % c.id)


## Quem chega numa estacao sem saber nada descobre tudo dentro dela, so com o que da para plantar e fazer ali.
func teste_pesquisa_em_toda_estacao() -> void:
	for e in 4:
		var sabe := {"": true}
		var tem := {raspa = true, ferragem = true}
		for c in _mundo(1 + e * Calendario.ESTACAO).da_estacao():
			tem[c.id] = true
		for vez in 20:
			for r in ajustes.receitas:
				if r.morador == "" and sabe.has(ajustes.construcao(r.maquina).pesquisa) and tem.has_all(r.entra.keys()):
					tem[r.sai] = true
			for p in ajustes.pesquisas:
				if sabe.has(p.antes) and (tem.has_all(p.custo.keys()) or (p.outras.size() == 4 and not p.outras[e].is_empty() and tem.has_all(p.outras[e].keys()))):
					sabe[p.id] = true
		for p in ajustes.pesquisas:
			_certo(sabe.has(p.id), "%s na estacao %d" % [p.id, e])
	var m := _mundo(20)
	m.economia.mochila.fuba = 2
	_igual(m.custo("forno"), {"fuba": 2}, "quem guardou o fuba pode usar fora da primavera")
	_certo(m.pesquisar("forno") and m.economia.mochila.fuba == 0, "e gasta ele")
	m = _mundo(20)
	_igual(m.custo("forno"), {"tomate": 4}, "quem nao tem usa o que da no verao")


func teste_guia_pela_estacao() -> void:
	var m := _mundo(16)
	m.economia.sementes.repolho = 3
	_igual(Guia.com_semente(m, "repolho"), "", "repolho no verao nao serve")
	m.economia.sementes.tomate = 1
	_igual(Guia.com_semente(m, "repolho"), "tomate", "manda trocar para a que serve")
	var g := Guia.new()                         # quem so constroi o moinho no outono
	for p: Array in Guia.PASSOS.slice(0, 9):
		g.feitos[p[0]] = p[1]
	m.economia.pecas.moinho = 1
	m.construir("moinho", Vector2i(9, 9))
	_certo("moinho" not in g.dizer(m, "tomate").frase, "no verao nada vai ao moinho: %s" % g.dizer(m, "tomate").frase)
	m.relogio.dia = 30
	_certo("girassol" in g.dizer(m, "tomate").frase, "no outono e girassol: %s" % g.dizer(m, "tomate").frase)
