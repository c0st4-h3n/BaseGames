extends "res://testes/base.gd"
## A casa por dentro e o armario, so com as regras.

var ajustes: Ajustes = load("res://dados/ajustes.tres")


func _economia() -> Economia:
	var e := Economia.new(ajustes)
	e.moedas = 1000
	return e


func _casa(pecas: Dictionary) -> Array:
	var e := _economia()
	for id: String in pecas:
		e.pecas[id] = pecas[id]
	return [Casa.new(ajustes, e), e]


# ------------------------------------------------------------------ casa
func teste_por_e_tirar() -> void:
	var x := _casa({"cama": 1, "sofa": 1, "tapete_redondo": 2, "quadro_vaca": 1, "vaso": 1})
	var c: Casa = x[0]
	var e: Economia = x[1]
	var q := Vector2i(1, 0)
	_certo(c.por("cama", q, 5) and e.pecas.cama == 0 and c.moveis[q].giro == 1 and c.moveis[q].cor == -1 and c.moveis[q].lado == Vector2i.ONE, "por a cama")
	_certo(not c.por("cama", Vector2i(2, 2)), "so tinha uma")
	_igual(c.impede("sofa", q), "Aqui já tem um móvel.", "em cima de outro")
	_certo(c.por("tapete_redondo", q) and c.impede("tapete_redondo", q) == "Aqui já tem um tapete." and c.por("quadro_vaca", q), "tapete embaixo e quadro em cima")
	_igual(c.todos().map(func(m: Dictionary) -> String: return m.id), ["tapete_redondo", "cama", "quadro_vaca"], "do chao para a parede")
	_igual([c.em(q).id, c.pisa(q), c.pisa(Vector2i(2, 0)), c.pisa(Vector2i(8, 0))], ["cama", false, true, false], "o que se toca, e onde se anda")
	for ruim: Array in [["vaso", Vector2i(2, 2)], ["nada", Vector2i(2, 2)], ["sofa", Vector2i(8, 1)], ["sofa", Vector2i(-1, 0)], ["sofa", Vector2i(0, 6)], ["sofa", Casa.ENTRADA[0]], ["quadro_vaca", Vector2i(2, 1)]]:
		_certo(c.impede(ruim[0], ruim[1]) != "" and not c.por(ruim[0], ruim[1]), "passou: %s" % [ruim])
	_igual(c.impede("tapete_redondo", Casa.ENTRADA[0]), "", "tapete na entrada pode")
	_certo(c.tirar(q) and e.pecas.cama == 1 and c.em(q).id == "quadro_vaca", "tira primeiro o movel")
	_certo(c.tirar(q) and c.tirar(q) and not c.tirar(q) and e.pecas.quadro_vaca == 1 and e.pecas.tapete_redondo == 2 and c.todos().is_empty(), "e tudo volta para a mao")


func teste_mover_e_pintar() -> void:
	var x := _casa({"cama": 1, "sofa": 1, "quadro_vaca": 1, "fogao_lenha": 1})
	var c: Casa = x[0]
	var e: Economia = x[1]
	c.por("cama", Vector2i(0, 0), 1)
	c.por("sofa", Vector2i(3, 3))
	_certo(not c.mover(Vector2i(0, 0), Vector2i(3, 3)) and c.em(Vector2i(0, 0)).id == "cama", "nao cabe: fica onde estava")
	_certo(c.mover(Vector2i(0, 0), Vector2i(5, 2)) and c.moveis[Vector2i(5, 2)].giro == 1 and not c.moveis.has(Vector2i.ZERO), "mudou, no mesmo giro")
	_certo(c.mover(Vector2i(5, 2), Vector2i(5, 2), 3) and c.moveis[Vector2i(5, 2)].giro == 3, "so girar")
	_certo(not c.mover(Vector2i(7, 5), Vector2i(1, 1)), "nao tem nada ali")
	_certo(not c.pintar(Vector2i(5, 2), 2), "sem tinta")
	e.mochila.tinta = 2
	_certo(c.pintar(Vector2i(5, 2), 2) and e.mochila.tinta == 1 and c.moveis[Vector2i(5, 2)].cor == 2, "gastou uma")
	_certo(not c.pintar(Vector2i(5, 2), 2) and not c.pintar(Vector2i(5, 2), 10) and not c.pintar(Vector2i(5, 2), -2) and not c.pintar(Vector2i(1, 1), 1) and e.mochila.tinta == 1, "a mesma cor, cor que nao existe, lugar vazio")
	c.mover(Vector2i(5, 2), Vector2i(6, 2))
	_igual(c.moveis[Vector2i(6, 2)].cor, 2, "a cor vai junto")
	_certo(c.pintar(Vector2i(6, 2), -1) and e.mochila.tinta == 1, "voltar a cor de fabrica e de graca")
	c.por("fogao_lenha", Vector2i(1, 1))
	_certo(not c.pintar(Vector2i(1, 1), 1) and e.mochila.tinta == 1, "este nao se pinta")


func teste_casa_guardada() -> void:
	var x := _casa({"cama": 1, "tapete_redondo": 1, "quadro_vaca": 1})
	var c: Casa = x[0]
	x[1].mochila.tinta = 1
	c.por("cama", Vector2i(1, 0), 2)
	c.pintar(Vector2i(1, 0), 4)
	c.por("quadro_vaca", Vector2i(1, 0))
	c.por("tapete_redondo", Vector2i(1, 0))
	var d := c.para_dados()
	var y := _casa({})
	y[0].de_dados(JSON.parse_string(JSON.stringify(d)))
	_igual(y[0].para_dados() == d, true, "guardar e voltar")
	for lixo: Variant in [null, 3, [], {moveis = 4}, {moveis = [1, null, {}, {id = "vaso", q = [1, 1]}, {id = "jaca", q = [1, 1]}]}]:
		y[0].de_dados(lixo)
		_certo(y[0].todos().is_empty(), "lixo: %s" % [lixo])
	_igual(y[1].pecas.vaso, 0, "vaso nao e daqui")
	y[0].de_dados({moveis = [{id = "cama", q = [1.0, 1.0], giro = 9.0, cor = 99.0}, {id = "sofa", q = [1, 1]}, {id = "sofa", q = "x"}, {id = "fogao_lenha", q = [2, 2], cor = 3}]})
	_certo(y[0].moveis[Vector2i(1, 1)].giro == 1 and y[0].moveis[Vector2i(1, 1)].cor == 9 and y[0].moveis[Vector2i(2, 2)].cor == -1, "conserta os numeros")
	_igual(y[1].pecas.sofa, 2, "o que nao cabe volta para a mao")


# ------------------------------------------------------------------ aparencia
func _pessoa() -> Aparencia:
	return Aparencia.new(ajustes, _economia())


func teste_rosto_e_nome() -> void:
	var a := _pessoa()
	for campo: String in Aparencia.CAMPOS:
		var n := Aparencia.opcoes(campo)
		_certo(n >= 4 and a.mudar(campo, n - 1) and a.get(campo) == n - 1, "%s vai ate %d" % [campo, n - 1])
		_certo(not a.mudar(campo, n) and not a.mudar(campo, -1) and not a.mudar(campo, "x") and not a.mudar(campo, null) and a.get(campo) == n - 1, "%s fora da lista" % campo)
	_certo(not a.mudar("moedas", 3) and not a.mudar("_economia", 1) and not a.mudar("armario", 0), "campo que nao e de mudar")
	_certo(a.mudar("nome", "  Ana\n{nome}  Bê ") and a.nome == "Ana nome Bê", "nome limpo: '%s'" % a.nome)
	_certo(a.mudar("nome", "Maximiliano da Silva") and a.nome == "Maximiliano", "cabe em %d letras: '%s'" % [Aparencia.LETRAS, a.nome])
	_certo(not a.mudar("nome", "   ") and not a.mudar("nome", "{}") and not a.mudar("nome", 4) and a.nome == "Maximiliano", "nome vazio")
	_certo(not a.feito and a.mudar("feito", true) and a.feito and not a.mudar("feito", 1), "criado")


func teste_vestir() -> void:
	var a := _pessoa()
	_igual(a.veste, {"cabeca": "", "tronco": "camiseta", "pernas": "jardineira", "pes": "botina", "extra": ""}, "ja nasce vestido")
	_certo(a.vestir("chapeu_palha") and a.cabelo_achatado() and not a.vestir("chapeu_palha") and not a.vestir("vestido") and not a.vestir("jaca"), "so do armario")
	_certo(a.vestir("bone") and a.veste.cabeca == "bone", "troca na mesma parte")
	_certo(a.tirar("cabeca") and not a.tirar("cabeca") and not a.cabelo_achatado() and a.tirar("pes"), "tirar")
	_certo(not a.tirar("tronco") and not a.tirar("pernas") and not a.tirar("asa"), "ninguem fica sem roupa")
	a.ganhar("vestido")
	a.vestir("vestido")
	_igual([a.a_mostra().pernas, a.veste.pernas], ["", "jardineira"], "o vestido esconde a jardineira")


func teste_comprar() -> void:
	var a := _pessoa()
	var e: Economia = a._economia
	var preco := ajustes.roupa("lenco").preco
	_igual([a.falta_para("camiseta"), a.falta_para("jaca")], ["Já está no armário.", "Essa roupa não existe."], "nem sempre se compra")
	_igual(a.falta_para("lenco"), "Falta 1 rolo de tecido.".replace("rolo de ", "") , "falta um")
	_certo(not a.comprar("lenco") and e.moedas == 1000, "sem o pano")
	e.mochila.tecido = 1
	e.moedas = preco - 1
	_igual(a.falta_para("lenco"), "Falta 1 moeda.", "falta a moeda")
	e.moedas = preco - 5
	_igual(a.falta_para("lenco"), "Faltam 5 moedas.", "faltam moedas")
	e.moedas = preco
	_certo(a.falta_para("lenco") == "" and a.comprar("lenco") and e.moedas == 0 and e.mochila.tecido == 0 and a.tem("lenco") and not a.comprar("lenco"), "comprou uma vez")
	e.moedas = 1000
	_igual(a.falta_para("vestido"), "Precisa de amizade 2 com a Arara.", "amizade")
	a.niveis["arara"] = 2
	var custa := ajustes.roupa("vestido").custa
	_certo("Faltam %d rolos de tecido e %d carretéis de linha" % [custa.tecido, custa.linha] in a.falta_para("vestido"), "material: %s" % a.falta_para("vestido"))
	e.mochila.tecido = custa.tecido - 1         # vale o que esta no caixote tambem
	e.caixote.tecido = 1
	e.mochila.linha = custa.linha
	_certo(a.comprar("vestido") and e.caixote.tecido == 0, "vestido")


func teste_tingir() -> void:
	var a := _pessoa()
	var e: Economia = a._economia
	var era := a.cor_de("camiseta")
	_certo(a.tingir("camiseta", (era + 1) % 10) and e.mochila.tinta == 0, "de graca na criacao")
	a.mudar("feito", true)
	_certo(not a.tingir("camiseta", era), "depois, sem tinta nao da")
	e.mochila.tinta = 1
	_certo(not a.tingir("camiseta", (era + 1) % 10) and not a.tingir("camiseta", 10) and not a.tingir("camiseta", -1) and not a.tingir("vestido", 2) and e.mochila.tinta == 1, "a mesma cor, cor que nao ha, roupa que nao tem")
	_certo(a.tingir("camiseta", era) and e.mochila.tinta == 0 and a.cor_de("camiseta") == era, "gastou")
	for r in ajustes.roupas:
		_certo(a.cor_de(r.id) in range(10), "%s sem cor" % r.id)


func teste_aparencia_guardada() -> void:
	var a := _pessoa()
	for i in 20:
		a.sortear(i)
		_certo(a.veste.tronco != "" and a.veste.pernas != "", "o dado deixou sem roupa")
	a.mudar("nome", "Zé")
	a.mudar("feito", true)
	a.ganhar("vestido")
	a.vestir("vestido")
	a._economia.mochila.tinta = 1
	a.tingir("vestido", 7 if a.cor_de("vestido") != 7 else 6)
	var d := a.para_dados()
	var b := _pessoa()
	b.de_dados(JSON.parse_string(JSON.stringify(d)))
	_igual(b.para_dados() == d, true, "guardar e voltar")
	b.de_dados(null)
	_igual(b.para_dados() == _pessoa().para_dados(), true, "partida antiga: a pessoa de sempre")
	_certo(not b.feito, "e passa pela tela de criar")
	b.de_dados({corpo = 99, pele = -4, olhos = "x", nome = 5, feito = 1, armario = ["jaca", 3, "saia"], veste = {tronco = "", pernas = "saia", cabeca = "botina", pes = "galocha", extra = null}, cores = {"saia": 99, "jaca": 1, "bone": "x"}})
	_certo(b.corpo == 0 and b.pele == 3 and b.nome == "" and not b.feito and b.tem("saia") and not b.tem("jaca"), "numeros tortos")
	_igual(b.veste, {"cabeca": "", "tronco": "camiseta", "pernas": "saia", "pes": "botina", "extra": ""}, "so veste o que tem, e no lugar certo")
	_igual(b.cores, {"saia": 9, "bone": 0}, "cores")


## As vinte primeiras, na ordem em que ja estavam. A cor de fabrica da pessoa sai do lugar na lista: roupa nova so entra no fim.
const DE_ANTES := ["chapeu_palha", "bone", "lenco", "gorro", "coroa_flor", "chapeu_cangaceiro", "tiara_onca", "camiseta", "camisa_xadrez", "camiseta_listrada", "sueter", "vestido", "capa_chuva",
	"jardineira", "bermuda", "saia", "botina", "galocha", "oculos", "cachecol"]


func teste_armario_antigo() -> void:
	var ids := ajustes.roupas.map(func(r: Roupa) -> String: return r.id)
	_igual(ids.size(), 44, "quantas roupas")
	_igual(ids.slice(0, 20), DE_ANTES, "as de antes, no mesmo lugar")
	for r in ajustes.roupas.slice(20):
		_certo(not r.comeca and r.preco > 0 and r.morador != "", "%s: roupa nova nao aparece sozinha no armario" % r.id)
	var a := _pessoa()
	a.mudar("feito", true)
	for id: String in ["vestido", "gorro", "sueter"]:
		a.ganhar(id)
	a.vestir("vestido")
	var d: Dictionary = JSON.parse_string(JSON.stringify(a.para_dados()))
	var b := _pessoa()
	b.de_dados(d)
	_igual([b.armario.size(), b.veste, b.cores], [a.armario.size(), a.veste, a.cores], "o armario de quem ja jogava abre igual")
	for id: String in ids.slice(20):
		_certo(not b.tem(id), "%s veio de graca" % id)


## Nada disso custa moeda negativa nem perde peca, apertando tudo ao acaso.
func teste_bagunca() -> void:
	var sorte := RandomNumberGenerator.new()
	sorte.seed = 5
	var e := _economia()
	e.moedas = 3000
	var c := Casa.new(ajustes, e)
	var a := Aparencia.new(ajustes, e)
	a.feito = true
	var moveis := ajustes.construcoes.filter(func(x: Construcao) -> bool: return x.tipo == "movel").map(func(x: Construcao) -> String: return x.id)
	for id: String in moveis:
		e.pecas[id] = 2
	for id: String in ["tecido", "linha", "la", "muda", "tinta", "oleo"]:
		e.mochila[id] = 30
	for i in 5000:
		var q := Vector2i(sorte.randi_range(-1, 8), sorte.randi_range(-1, 6))
		var p := Vector2i(sorte.randi_range(-1, 8), sorte.randi_range(-1, 6))
		var id: String = moveis[sorte.randi() % moveis.size()]
		var r := ajustes.roupas[sorte.randi() % ajustes.roupas.size()].id
		match sorte.randi() % 10:
			0, 1: c.por(id, q, sorte.randi_range(-3, 6))
			2: c.tirar(q)
			3: c.mover(q, p, sorte.randi_range(-1, 3))
			4: c.pintar(q, sorte.randi_range(-2, 11))
			5: a.comprar(r)
			6: a.vestir(r)
			7: a.tirar(Aparencia.PARTES[sorte.randi() % 5])
			8: a.tingir(r, sorte.randi_range(-1, 10))
			9: a.niveis["arara"] = sorte.randi_range(0, 5)
		var soma := c.todos().size()
		for x: String in moveis:
			soma += e.pecas[x]
		if soma != moveis.size() * 2 or e.moedas < 0 or e.mochila.values().any(func(n: int) -> bool: return n < 0) or a.veste.tronco == "" or a.veste.values().any(func(v: String) -> bool: return v != "" and not a.tem(v)):
			_certo(false, "conta impossivel no comando %d: %d pecas" % [i, soma])
			return
	var d := c.para_dados()
	var o := Casa.new(ajustes, _economia())
	o.de_dados(JSON.parse_string(JSON.stringify(d)))
	_igual(o.para_dados() == d, true, "a casa cheia volta igual")
	print("       %d moveis postos, %d roupas no armario, %d moedas" % [c.todos().size(), a.armario.size(), e.moedas])
