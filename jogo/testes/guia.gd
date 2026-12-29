extends "res://testes/base.gd"
## A dica depois do comeco: vizinhos, processar, familias e terra. Curta, na hora certa, e nunca manda fazer o que nao da.

const AMIGOS := preload("res://testes/amigos.gd")
var ajustes: Ajustes = load("res://dados/ajustes.tres")
var mapa := Mapa.new()


func _mundo() -> Mundo:
	var m := mapa.mundo(ajustes)
	m.com_ataques = false
	AMIGOS.sozinho(m)
	return m


func _sabido(m: Mundo, ate := Guia.BASICO) -> Guia:
	var g := Guia.new()
	for p: Array in Guia.PASSOS.slice(0, ate):
		g.feitos[p[0]] = p[1]
	m.fato.connect(g.ouvir)
	return g


func _lugar(m: Mundo, id: String) -> Vector2i:
	for y in range(8, 24):
		for x in 32:
			if m.impede(id, Vector2i(x, y)) == "":
				return Vector2i(x, y)
	return Grade.NADA


func teste_vizinhos() -> void:
	var m := _mundo()
	var g := _sabido(m)
	_certo("moinho" in g.dizer(m, "repolho").frase, "sem vizinho, o moinho")
	m.vila.esperando = "capivara"
	m.economia.pecas.casa_capivara = 1; m.economia.pecas.mesa = 1; m.economia.pecas.banca = 1
	var d := g.dizer(m, "repolho")
	_certo("converse" in d.frase and d.alvo == &"visita", "chegou alguem: vai la conversar (%s)" % d)
	for i in 5:
		m.dormir()
	_igual(g.dizer(m, "repolho").alvo, &"visita", "essa nao cansa: tem gente esperando")
	m.relogio.passos = m.relogio.duracao_dia + 50
	d = g.dizer(m, "repolho")
	_certo("casa da Capivara" in d.frase and d.barra == "construir", "de noite ela dorme fora: a casa sai pelo martelo (%s)" % d)
	m.relogio.passos = 10
	m.construir("casa_capivara", _lugar(m, "casa_capivara"))
	_certo("mesa" in g.dizer(m, "repolho").frase, "depois a mesa")
	m.construir("mesa", _lugar(m, "mesa"))
	_certo("moinho" in g.dizer(m, "repolho").frase, "sem comida na mao, nao manda servir")
	m.economia.mochila.milho = 3
	d = g.dizer(m, "repolho")
	_certo("comida na mesa" in d.frase and d.alvo == &"mesa", "a comida: %s" % d)
	m.fato.emit(&"pos_na_mesa", {item = "milho", n = 1})
	_certo("banca" not in g.dizer(m, "repolho").frase, "sem coracao ela nao deixa nada: a banca espera")
	m.vila._ganhar("capivara", Vila.PONTOS[1], {})
	_certo("Ponha a banca" in g.dizer(m, "repolho").frase, "com o primeiro coracao, a banca")
	m.construir("banca", _lugar(m, "banca"))
	m.vila.pedidos.append({de = "capivara", item = "milho", n = 3, ate = 99, prazo = 9, moedas = 30, premio = {}, texto = 0, desde = 1, dito = true})
	d = g.dizer(m, "repolho")
	_certo("Dona Capitu" in d.frase and "3 milhos" in d.frase and d.alvo == &"casa_capivara", "o pedido que ja da para entregar: %s" % d)
	m.economia.mochila.milho = 2
	_certo("Capitu" not in g.dizer(m, "repolho").frase, "o que nao da ele nao cobra")
	m.economia.mochila.milho = 3
	for i in Guia.LER:
		g.dizer(m, "repolho")
		m.dormir()
	_certo("Capitu" not in g.dizer(m, "repolho").frase, "tres dias dizendo a mesma coisa: ja leu")


## O dia 1 nao acaba na primeira venda: ela traz a Capivara, a dica manda conversar, e antes de dormir ha a mesa para por.
func teste_a_primeira_venda_traz_gente() -> void:
	var m := _mundo()
	var g := Guia.new()
	m.fato.connect(g.ouvir)
	m.comecar([Vector2i(17, 12), Vector2i(18, 12)], "repolho")
	var veio := []
	m.fato.connect(func(nome: StringName, d: Dictionary) -> void:
		if nome == &"no_portao": veio.append(d.morador))
	m.economia.mochila.repolho = 4
	_igual(m.vila.esperando, "", "antes de vender, ninguem")
	m.vender("repolho", 2)
	_igual(m.vila.esperando, "capivara", "vendeu: ela aparece na estrada")
	_igual([m.economia.pecas.casa_capivara, m.economia.pecas.mesa, m.economia.pecas.banca], [1, 1, 1], "com a casa, a mesa e a banca")
	m.vender("repolho", 1)
	_igual(veio, ["capivara"], "uma vez so")
	_igual(g.dizer(m, "repolho").alvo, &"visita", "e a dica manda ir falar com ela")
	m.construir("casa_capivara", _lugar(m, "casa_capivara"))
	_certo(g.dizer(m, "repolho").alvo != &"visita", "ja mora aqui: a dica volta para a roca")
	for f: StringName in [&"colheu", &"colheu", &"plantou", &"regou", &"comprou", &"abriu", &"plantou"]:
		g.ouvir(f)
	_certo("mesa" in g.dizer(m, "repolho").frase, "antes de dormir, a mesa da vila: %s" % g.dizer(m, "repolho"))
	m.dormir()
	m.dormir()
	_igual(m.vila.esperando, "", "o segundo vizinho continua vindo no dia 4")
	m.dormir()
	_igual(m.vila.esperando, "tatu", "e vem")
	# quem so vende no fim do dia recebe a visita de manha, como antes
	m = mapa.mundo(ajustes)
	m.com_ataques = false
	m.economia.mochila.repolho = 4
	m.relogio.passos = m.relogio.duracao_dia + 50
	m.vender("repolho", 1)
	_igual(m.vila.esperando, "", "de noite ninguem chega")
	m.dormir()
	_igual(m.vila.esperando, "capivara", "vem de manha")
	m.vila.esperando = ""
	m.vender("repolho", 1)
	_igual(m.vila.esperando, "", "e so no primeiro dia")


## Ficou sem moeda com canteiro vazio: a dica diz de onde tirar, em vez de mandar juntar coisa para pesquisa.
func teste_sem_moeda() -> void:
	var m := _mundo()
	var g := _sabido(m)
	m.comecar([Vector2i(17, 12), Vector2i(18, 12)], "repolho")
	for q: Vector2i in m.cultivos.canteiros:
		m.colher(q)
	m.economia.mochila.clear()
	for id in m.economia.sementes:
		m.economia.sementes[id] = 0
	m.economia.moedas = 3
	m.economia.mochila.milho = 4
	var d := g.dizer(m, "repolho")
	_certo("Venda um pouco" in d.frase and d.alvo == &"caixote", "guardou milho: que venda (%s)" % d)
	m.economia.pecas.moinho = 1
	_certo(m.construir("moinho", _lugar(m, "moinho")), "moinho")
	m.obras.todas("moinho")[0].saida.fuba = 2
	d = g.dizer(m, "repolho")
	_certo("moinho" in d.frase and d.alvo == &"moinho", "tem fuba pronto: que pegue (%s)" % d)
	m.economia.moedas = 60
	_certo("Sem moeda" not in g.dizer(m, "repolho").frase, "com moeda, a dica segue a vida")


## Os dois primeiros dias: acordou, colhe antes de qualquer recado; e quando so resta esperar, a tela diz que pode dormir.
func teste_o_dia_tem_fim() -> void:
	var m := _mundo()
	var g := _sabido(m)
	m.comecar([Vector2i(17, 12), Vector2i(18, 12)], "repolho")
	m.vila.esperando = "capivara"
	m.economia.pecas.casa_capivara = 1
	var d := g.dizer(m, "repolho")
	_certo("no ponto" in d.frase and d.alvo == &"pronto", "de manha, o que cresceu vem antes de quem chegou: %s" % d)
	for q: Vector2i in m.cultivos.canteiros:
		m.colher(q)
	_certo("converse" in g.dizer(m, "repolho").frase, "colheu: agora sim o recado (%s)" % g.dizer(m, "repolho").frase)
	m.construir("casa_capivara", _lugar(m, "casa_capivara"))
	m.economia.pecas.moinho = 1
	m.construir("moinho", _lugar(m, "moinho"))
	m.economia.sementes.milho = 1; m.economia.sementes.repolho = 1
	m.economia.mochila.clear()
	m.plantar(Vector2i(17, 12), "milho")
	d = g.dizer(m, "milho")
	_certo("semente de repolho" in d.frase and d.barra == "repolho", "o milho cresce, e ainda ha semente e lugar: %s" % d)
	m.plantar(Vector2i(18, 12), "repolho")
	d = g.dizer(m, "repolho")
	_igual(d.alvo, &"sede", "depois, a agua: %s" % d.frase)
	for q: Vector2i in m.cultivos.canteiros:
		m.regar(q)
	m.economia.mochila.repolho = 5
	d = g.dizer(m, "repolho")
	_certo("Venda" in d.frase and d.alvo == &"caixote", "nao se dorme com a colheita na mochila: %s" % d)
	m.vender("repolho", 5)
	m.cultivos.abrir(Vector2i(19, 12))
	d = g.dizer(m, "repolho")
	_certo("canteiro vazio" in d.frase and d.alvo == &"caixote", "nem com canteiro vazio e moeda na mao: %s" % d)
	m.economia.moedas = 0
	d = g.dizer(m, "repolho")
	_certo("pode dormir" in d.frase and d.alvo == &"porta", "nada mais a fazer hoje: %s" % d)


func teste_processar_e_criar() -> void:
	var m := _mundo()
	var g := _sabido(m, Guia.PASSOS.size())
	_certo(g.acabou(), "sabe o comeco todo")
	_certo("1 doce de abóbora" in g.dizer(m, "").frase and "irrigador" in g.dizer(m, "").frase, "o irrigador: %s" % g.dizer(m, "").frase)
	m.economia.sabe.forno = true
	m.economia.moedas = 300
	m.comprar_peca("forno"); m.construir("forno", _lugar(m, "forno"))
	_certo("Compre semente de abóbora" in g.dizer(m, "").frase, "e com o forno de pe, como se faz: %s" % g.dizer(m, "").frase)
	for i in Guia.LER:                          # tres dias lendo "compre semente": cansou
		g.dizer(m, "")
		m.dormir()
	_certo("irrigador" not in g.dizer(m, "").frase, "quem nao liga para a dica fica em paz: %s" % g.dizer(m, "").frase)
	m.abrir(Vector2i(18, 12))
	m.economia.sementes.abobora = 1
	m.plantar(Vector2i(18, 12), "abobora")
	_certo("irrigador" in g.dizer(m, "").frase, "mas quem deu o passo ouve o seguinte: %s" % g.dizer(m, "").frase)
	m.economia.mochila.doce = 1
	_igual(g.dizer(m, "").alvo, &"laboratorio", "ja da: aponta o laboratorio")
	m.pesquisar("irrigador")
	m.economia.moedas = 500
	_certo("Terras" not in g.dizer(m, "").frase, "sem o Joao ninguem abre terra: %s" % g.dizer(m, "").frase)
	AMIGOS.ensinar(m, "joao", 1)
	m.economia.pecas.casa_joao = 1
	m.vila.estado.joao.conheceu = true
	m.obras.por("casa_joao", Vector2i(24, 4), Vector2i(3, 3)) # longe da roca
	_certo("Terras" in g.dizer(m, "").frase, "com moeda para a terra, ela vem antes dos outros desejos: %s" % g.dizer(m, "").frase)
	g.feitos[&"dica_terra_ja"] = Guia.LER       # tres dias depois, os desejos de sempre
	m.economia.moedas = 10
	_certo("Faltam 50 moedas" in g.dizer(m, "").frase, "diz quanto falta: %s" % g.dizer(m, "").frase)
	m.economia.moedas = 9999
	_igual(g.dizer(m, "").barra, "construir", "e manda construir")
	m.comprar_peca("irrigador"); m.construir("irrigador", _lugar(m, "irrigador"))
	for id: String in ["forno", "esteira"]:
		m.economia.sabe[id] = true
	_certo("Tacho" in g.dizer(m, "").frase or "tacho" in g.dizer(m, "").frase, "depois o tacho: %s" % g.dizer(m, "").frase)
	for p in ajustes.pesquisas:
		m.economia.sabe[p.id] = true
	m.economia.mochila.ferragem = 20
	for id: String in ["tacho", "queijeira", "tear"]:
		m.economia.moedas = 9999
		m.comprar_peca(id); m.construir(id, _lugar(m, id))
	for id: String in ajustes.itens():          # com tudo de pe, explicar qualquer item acaba (nenhuma receita da volta)
		_certo(Guia._como(m, id).frase.length() < 60, "como arranjar %s: %s" % [id, Guia._como(m, id).frase])
	m.economia.moedas = 100
	for i in 20:
		m.dormir()
		g.dizer(m, "")
	g.feitos.erase(&"dica_terra")
	m.economia.moedas = 100
	_certo("Terra de baixo: faltam %d moedas." % (int(m.terras.dados("sul").preco) - 100) in g.dizer(m, "").frase, "por fim a terra: %s" % g.dizer(m, "").frase)
	m.economia.moedas = 9999
	_certo("no caderno, em Terras." in g.dizer(m, "").frase and g.dizer(m, "").barra == "caderno", "e onde se revive: %s" % g.dizer(m, ""))
	AMIGOS.abrir_terra(m, "sul")
	_igual(g.dizer(m, "").frase, "", "e depois se cala")


## O Joao chegou, a terra, a moita e a casa maior: cada dica na hora dela, e cada uma se cala quando a pessoa faz.
func teste_o_joao_e_as_familias() -> void:
	var m := _mundo()
	var g := _sabido(m, Guia.PASSOS.size())
	for id: String in ["pos_na_mesa", "pegou_da_banca", "pedido_feito", "colheu_de_novo"]:
		g.feitos[StringName(id)] = 1
	m.economia.moedas = 10
	_certo("João" not in g.dizer(m, "").frase, "sem ele, nada: %s" % g.dizer(m, "").frase)
	AMIGOS.ensinar(m, "joao", 1)
	m.obras.por("casa_joao", Vector2i(24, 4), Vector2i(3, 3))
	var f := g.dizer(m, "")
	_certo("Converse com ele" in f.frase and f.alvo == &"casa_joao", "ele chegou: %s" % f)
	m.vila.conversar("joao")
	m.economia.moedas = 9999
	f = g.dizer(m, "")
	_certo("Chame o Mestre João para a terra de baixo" in f.frase and f.barra == "caderno", "a terra: %s" % f)
	_certo(m.chamar("sul"), "chama")
	f = g.dizer(m, "")
	_certo("moitas" in f.frase and f.alvo == &"moita", "bata na moita: %s" % f)
	var onde := Guia.mais_perto(m, &"moita", Vector2.ZERO)
	var k: Vector2i = m.objetos.em("sul").filter(func(x: Vector2i) -> bool: return m.objetos.lista[x].onde == onde.onde)[0]
	_certo(not m.objetos.lista[k].grande, "aponta uma pequena")
	AMIGOS.limpar(m, "sul")
	_certo(not g.feitos.has(&"cortou"), "o que o Joao derruba nao ensina a pessoa")
	g.feitos.erase(&"reviveu")
	AMIGOS.ensinar(m, "galinha", 1)
	m.obras.por("casa_galinha", Vector2i(24, 9), Vector2i(3, 3))
	m.obras.por("granja", Vector2i(28, 9), Vector2i(2, 2))
	_certo("Filó" not in g.dizer(m, "").frase, "sem madeira nao manda aumentar: %s" % g.dizer(m, "").frase)
	m.economia.mochila.madeira = 99; m.economia.mochila.pedra = 99
	f = g.dizer(m, "")
	_certo("casa da Filó pode crescer" in f.frase and "ovo" in f.frase, "a casa: %s" % f)
	_certo(m.aumentar("galinha"), "aumenta")
	_certo("pode crescer" not in g.dizer(m, "").frase, "e nao repete")
	m.economia.pecas.granja = 1
	m.obras.tirar(Vector2i(28, 9))
	f = g.dizer(m, "")
	_certo("granja da Filó" in f.frase and f.barra == "construir", "o lugar de trabalho na mao: %s" % f)


## Falta item para a pesquisa: a dica diz o que fazer agora para arranjar, e so o que da para fazer.
func teste_como_arranjar() -> void:
	var m := _mundo()
	var g := _sabido(m, Guia.PASSOS.map(func(p: Array) -> StringName: return p[0]).find(&"pesquisou_forno"))
	for id: String in ["moinho"]:
		m.economia.moedas = 999
		m.comprar_peca(id); m.construir(id, _lugar(m, id))
	m.economia.mochila.clear()
	m.economia.sementes.milho = 0
	var d := g.dizer(m, "")
	_certo("Junte 2 sacos de fubá" in d.frase and "Compre semente de milho no caixote." in d.frase and d.alvo == &"caixote", "sem nada: a semente (%s)" % d)
	m.economia.sementes.milho = 3
	_certo("Plante milho e leve ao moinho." in g.dizer(m, "").frase, "com semente: plantar (%s)" % g.dizer(m, "").frase)
	m.abrir(Vector2i(18, 12))
	m.plantar(Vector2i(18, 12), "milho")
	_certo("Quando der para colher milho, leve ao moinho." in g.dizer(m, "").frase, "plantado: esperar (%s)" % g.dizer(m, "").frase)
	m.economia.mochila.milho = 5
	d = g.dizer(m, "")
	_certo("Leve milho ao moinho." in d.frase and d.alvo == &"moinho", "colhido: levar (%s)" % d)
	m.abastecer(m.obras.todas("moinho")[0].q)
	for i in 400:
		m.passo()
	d = g.dizer(m, "")
	_certo("Tem fubá para pegar no moinho." in d.frase and d.alvo == &"moinho", "feito: pegar (%s)" % d)


## Um ano ao lado do jogador automatico: toda dica cabe em duas linhas, aponta para o que existe e nao se repete por semanas.
func teste_um_ano_de_dicas() -> void:
	var m := mapa.mundo(ajustes)
	m.com_ataques = false
	var g := Guia.new()
	m.fato.connect(g.ouvir)
	m.comecar([Vector2i(17, 12), Vector2i(18, 12), Vector2i(19, 12)], "repolho")
	var j := Jogador.new(m, 0.6)
	var viz := Vizinhanca.new(m)
	var vezes := {}
	for dia in Calendario.ANO:
		viz.dia()
		j.viver_o_dia()
		for mao: String in ["repolho", Mira.ENXADA, m.da_estacao()[0].id]:
			var d := g.dizer(m, mao)
			var ruim := ""
			if d.frase.length() > 125:
				ruim = "comprida"
			elif d.alvo in [&"vazio", &"sede", &"pronto"] and Guia.mais_perto(m, d.alvo, Vector2.ZERO).is_empty() and not "Colha alguma" in d.frase:
				ruim = "aponta planta que nao existe"
			elif not d.alvo in [&"", &"visita", &"porta", &"vazio", &"sede", &"pronto"] and m.obras.todas(d.alvo).is_empty():
				ruim = "aponta obra que nao existe"
			elif d.barra == "construir" and not "Toque no martelo" in d.frase and not "martelo" in d.frase and m.economia.pecas.values().max() == 0:
				ruim = "manda construir sem peca"
			if ruim != "":
				_certo(false, "dia %d, %s: %s" % [m.relogio.dia, ruim, d])
				return
		var frase: String = g.dizer(m, "repolho").frase
		if frase != "":
			vezes[frase] = vezes.get(frase, 0) + 1
		m.dormir()
	_certo(vezes.is_empty() or vezes.values().max() <= 8, "a mais repetida: %s" % vezes.find_key(vezes.values().max()))
	for f: String in vezes:
		print("       %d x  %s" % [vezes[f], f])
