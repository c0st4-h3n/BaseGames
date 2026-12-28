extends "res://testes/base.gd"
## O dia na fazenda, so com as regras.

const A := Vector2i(17, 12)
const B := Vector2i(18, 12)

var ajustes: Ajustes = load("res://dados/ajustes.tres")


func _mundo() -> Mundo:
	return Mundo.new(ajustes, Grade.new())


func teste_dados() -> void:
	_igual(ajustes.cultivos.size(), 3, "cultivos")
	for c in ajustes.cultivos:
		_igual(c.pecas.size(), c.dias + 1, "%s: uma peca por idade" % c.id)
		_igual(c.escalas.size(), c.pecas.size(), "%s: uma escala por peca" % c.id)
		_certo(c.venda > c.semente, "%s da prejuizo" % c.id)
	# esperar mais tem que render mais por planta, e menos por dia nao pode ser demais
	_certo(ajustes.cultivo("abobora").venda > ajustes.cultivo("milho").venda and ajustes.cultivo("milho").venda > ajustes.cultivo("repolho").venda, "ordem dos precos")


func teste_ciclo() -> void:
	var m := _mundo()
	m.comecar([A], "repolho")
	_certo(m.colher(A), "a planta do comeco esta no ponto")
	_igual(m.economia.mochila.repolho, 1, "mochila")
	_certo(not m.colher(A), "nao da para colher duas vezes")
	_certo(not m.regar(A), "canteiro vazio nao se rega")
	_certo(m.plantar(A, "repolho"), "plantar")
	_igual(m.economia.sementes.repolho, 5, "gastou uma semente")
	_certo(not m.plantar(A, "repolho"), "canteiro ocupado")
	_certo(not m.plantar(B, "repolho"), "sem canteiro")
	_certo(m.regar(A) and not m.regar(A), "rega uma vez por dia")
	_igual(m.economia.sementes.repolho, 5, "tentativa que nao vale nao gasta")
	m.dormir()
	_igual(m.relogio.dia, 2, "dia")
	_certo(m.cultivos.pronto(A), "repolho regado fica pronto no dia seguinte")
	_certo(not m.cultivos.canteiros[A].molhado, "a terra seca de noite")
	_certo(m.vender("repolho", 5) and m.economia.moedas == ajustes.moedas + 8, "vende so o que tem")
	_certo(not m.vender("repolho", 1) and not m.vender("banana", 1) and not m.vender("repolho", -3), "venda sem ter")


func teste_sede() -> void:
	var m := _mundo()
	m.abrir(A)
	m.economia.sementes.abobora = 1
	m.plantar(A, "abobora")
	for dia in 4:
		m.dormir()
	_igual(m.cultivos.canteiros[A].idade, 0, "sem agua nao cresce, mas tambem nao morre")
	for dia in 3:
		_certo(not m.cultivos.pronto(A), "abobora pronta cedo demais")
		m.regar(A)
		m.dormir()
	_certo(m.cultivos.pronto(A), "abobora leva 3 dias regados")
	m.dormir()
	m.dormir()
	_certo(m.cultivos.pronto(A), "planta pronta espera a pessoa")


func teste_terra() -> void:
	var m := _mundo()
	var abertos := 0
	for x in 20:
		if m.abrir(Vector2i(x, 5)):
			abertos += 1
	_igual(abertos, 12, "limite do comeco")
	_certo(m.comprar_terra() and m.economia.terra == 18 and m.economia.moedas == 70, "comprar terra")
	_certo(m.abrir(Vector2i(13, 5)), "a terra comprada vale na hora")
	_certo(m.fechar(Vector2i(13, 5)) and not m.fechar(Vector2i(13, 5)), "tapar um canteiro vazio")
	m.plantar(Vector2i(0, 5), "repolho")
	_certo(not m.fechar(Vector2i(0, 5)), "nao tapa com planta em cima")
	m.economia.moedas = 1000
	while m.comprar_terra():
		pass
	_igual(m.economia.terra, 36, "maximo")
	_igual(m.economia.moedas, 940, "nao cobra depois do maximo")
	m.grade.fechar(Vector2i(3, 9))
	_certo(not m.abrir(Vector2i(3, 9)) and not m.abrir(Vector2i(-1, 0)) and not m.abrir(Vector2i(32, 0)), "abriu em cima de coisa ou fora do mapa")


func teste_relogio() -> void:
	var certo := ajustes.dia + ajustes.noite
	for quadro: float in [1.0 / 60.0, 1.0 / 30.0, 0.037]:
		var m := _mundo()
		var viradas := [0]
		m.virou_dia.connect(func(r: Dictionary) -> void: viradas[0] += 1; _certo(not r.na_cama, "virou sozinho"))
		var s := 0.0
		while viradas[0] == 0 and s < 400.0:
			m.correr(quadro)
			s += quadro
		_certo(absf(s - certo) < 0.3, "o dia durou %.2f s com quadro de %.3f" % [s, quadro])
	var r := Relogio.new(ajustes)
	_certo(r.escuro() == 0.0 and not r.e_noite(), "o dia comeca claro")
	r.passos = r.duracao_dia + r.duracao_noite - 1
	_certo(r.escuro() == 1.0 and r.e_noite() and r.falta() <= 0.11, "a noite termina escura")
	_igual(r.medir(60.0), 5, "engasgo de um minuto nao engole o dia")


func teste_ninguem_fica_preso() -> void:
	var m := _mundo()
	m.economia.moedas = 1
	m.economia.sementes.repolho = 0
	m.dormir()
	_igual(m.economia.sementes.repolho, 6, "socorro")
	m.dormir()
	_igual(m.economia.sementes.repolho, 6, "socorro so quando precisa")


## Aperta tudo ao acaso, milhares de vezes, e confere que nada sai do lugar. De vez em quando guarda, volta e compara.
func teste_bagunca() -> void:
	var sorte := RandomNumberGenerator.new()
	sorte.seed = 11
	var ids := ["repolho", "milho", "abobora", "banana"]
	for vez in 12:
		var m := _mundo()
		m.comecar([A, B], "repolho")
		for i in 2500:
			var q := Vector2i(sorte.randi_range(14, 21), sorte.randi_range(9, 14))
			var id: String = ids[sorte.randi() % 4]
			var antes := _riqueza(m)
			match sorte.randi() % 10:
				0: m.abrir(q)
				1: m.fechar(q)
				2, 3: m.plantar(q, id)
				4, 5: m.regar(q)
				6: m.colher(q)
				7: m.vender(id, sorte.randi_range(-1, 3))
				8: m.comprar_sementes(id, sorte.randi_range(-1, 5))
				9:
					if sorte.randf() < 0.3: m.dormir()
					elif sorte.randf() < 0.1: m.comprar_terra()
			var e := m.economia
			var ruim := e.moedas < 0 or e.terra > 36 or m.cultivos.canteiros.size() > e.terra or _riqueza(m) > antes + 200
			for k in e.mochila:
				ruim = ruim or e.mochila[k] < 0 or e.sementes[k] < 0
			if ruim:
				_certo(false, "conta impossivel no passo %d: %s" % [i, m.para_dados()])
				return
			if i % 250 == 0:
				var dados := m.para_dados()
				var outro := _mundo()
				var voltou := outro.de_dados(JSON.parse_string(JSON.stringify(dados)))
				if not voltou or outro.para_dados() != dados:
					_certo(false, "guardar e voltar mudou a partida")
					return
	_certo(true, "")


func _riqueza(m: Mundo) -> int:
	return m.economia.moedas + m.economia.valor()


## Um jogador aplicado: planta tudo, rega tudo, vende tudo. A conta tem que crescer, mas sem disparar.
func teste_dez_dias() -> void:
	var m := _mundo()
	var roca: Array[Vector2i] = []
	for y in 6:
		for x in 6:
			roca.append(Vector2i(17 + x, 12 + y))
	m.comecar(roca.slice(0, 6), "repolho")
	var linha := []
	for dia in 10:
		for q in roca:
			m.colher(q)
		m.vender_tudo()
		if m.economia.moedas > 80:
			m.comprar_terra()
		for q in roca:
			m.abrir(q)
			var id := "abobora" if dia < 6 and m.economia.moedas > 60 else "repolho"
			if m.cultivos.vazio(q) and (m.economia.sementes[id] > 0 or m.comprar_sementes(id, 1)):
				m.plantar(q, id)
			m.regar(q)
		m.dormir()
		linha.append(m.economia.moedas)
	print("       moedas por dia: ", linha)
	_certo(linha[-1] > 300 and linha[-1] < 4000, "economia fora do esperado: %s" % [linha])


func teste_dados_estragados() -> void:
	var m := _mundo()
	_certo(not m.de_dados({}) and not m.de_dados({versao = 99, canteiros = []}) and not m.de_dados({versao = 1, canteiros = "oi"}), "aceitou dado que nao e partida")
	_certo(m.de_dados({versao = 1, dia = -4, passos = 999999, moedas = -50, terra = 900, mochila = {"repolho": -2, "uva": 9}, sementes = null,
		canteiros = [[17, 12, "uva", 1, false], [17, 13, "milho", 99, true], [99, 99, "", 0, false], "lixo", [1]]}), "partida torta")
	_certo(m.relogio.dia == 1 and m.economia.moedas == 0 and m.economia.terra == 36 and m.economia.mochila.repolho == 0, "consertou os numeros")
	_igual(m.cultivos.canteiros.size(), 2, "ficou so com canteiro de verdade")
	_certo(m.cultivos.vazio(A) and m.cultivos.pronto(Vector2i(17, 13)), "cultivo que nao existe some, idade volta ao limite")


func teste_mira() -> void:
	var m := _mundo()
	m.comecar([A, B], "repolho")
	var aqui := Grade.centro(A) + Vector2(0, 1.0)
	var r := Mira.procurar(m, aqui, Vector2.UP, "repolho")
	_certo(r.acao == Mira.COLHER and r.q == A, "colher o que esta na frente: %s" % r)
	m.colher(A)
	r = Mira.procurar(m, aqui, Vector2.UP, "repolho")
	_certo(r.acao == Mira.PLANTAR and r.q == A, "plantar no vazio da frente antes de colher o do lado: %s" % r)
	_certo(Mira.procurar(m, aqui, Vector2.UP, "milho").acao == Mira.COLHER, "sem semente de milho, sobra colher")
	m.plantar(A, "repolho")
	r = Mira.procurar(m, aqui, Vector2.UP, Mira.ENXADA)
	_certo(r.acao == Mira.REGAR and r.q == A, "regar vale com qualquer coisa na mao: %s" % r)
	r = Mira.procurar(m, Vector2(-8, 3), Vector2.RIGHT, Mira.ENXADA)
	_certo(r.acao == Mira.ABRIR and Grade.centro(r.q).x > -8.0, "abre na frente, nao no pe: %s" % r)
	_igual(Mira.procurar(m, Vector2(-8, 3), Vector2.RIGHT, "repolho").acao, Mira.NADA, "longe de tudo")
	# nunca mira no que esta longe
	for i in 400:
		var p := Vector2(randf_range(-3, 6), randf_range(-3, 4))
		var x := Mira.procurar(m, p, Vector2.from_angle(randf() * TAU), Mira.ENXADA)
		if x.acao != Mira.NADA and Grade.centro(x.q).distance_to(p) > Mira.ALCANCE:
			_certo(false, "mirou longe demais")
			return
	_certo(true, "")


func teste_grade() -> void:
	for y in Grade.TAMANHO.y:
		for x in Grade.TAMANHO.x:
			if Grade.quadrado(Grade.centro(Vector2i(x, y))) != Vector2i(x, y):
				_certo(false, "conversao errada em %d,%d" % [x, y])
				return
	var g := Grade.new()
	g.fechar_area(Vector2(0.5, 0.5), Vector2(0.95, 0.42), 0.0)
	_certo(not g.livre(Vector2i(16, 12)) and not g.livre(Vector2i(15, 12)) and not g.livre(Vector2i(17, 12)), "o caixote ocupa os lados")
	_certo(g.livre(Vector2i(16, 14)) and g.livre(Vector2i(16, 10)), "e nao ocupa longe")


func teste_guia() -> void:
	var g := Guia.new()
	var m := _mundo()
	m.fato.connect(g.ouvir)
	m.comecar([A, B], "repolho")
	_certo("repolhos" in g.frase(), "comeca pela colheita")
	_igual(g.alvo(m, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO).get("onde"), Grade.centro(A), "a seta aponta a planta mais perto")
	m.dormir()                                 # fora de ordem tambem vale
	m.colher(A); m.colher(B)
	_certo("plante" in g.frase(), "depois plantar")
	m.plantar(A, "repolho"); m.regar(A); m.vender_tudo(); m.comprar_sementes("milho", 1); m.abrir(Vector2i(19, 12))
	_certo(g.acabou() and g.frase() == "" and g.alvo(m, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO).is_empty(), "terminou a dica")
