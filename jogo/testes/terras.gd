extends "res://testes/base.gd"
## Reviver terra, mais canteiros, o que se pode construir e onde, cor, e a fazenda inteira indo e voltando do arquivo.

const DUBLE := preload("res://testes/duble_vila.gd")
var ajustes: Ajustes = load("res://dados/ajustes.tres")
var mapa := Mapa.new()


func _fazenda(moedas := 99999) -> Mundo:
	var m := mapa.mundo(ajustes)
	m.com_ataques = false
	m.economia.moedas = moedas
	return m


## O primeiro lugar em que esta peca cabe dentro desta area.
func _lugar(m: Mundo, id: String, area: Rect2i) -> Vector2i:
	for y in range(area.position.y, area.end.y):
		for x in range(area.position.x, area.end.x):
			if m.impede(id, Vector2i(x, y)) == "":
				return Vector2i(x, y)
	return Grade.NADA


func teste_reviver() -> void:
	var m := _fazenda(399)
	_igual(m.por_que_nao_reviver("sul"), "Falta 1 moeda.", "diz quanto falta")
	_certo(not m.reviver("sul") and m.economia.moedas == 399, "e nao cobra")
	_igual([m.por_que_nao_reviver("lua"), m.por_que_nao_reviver("fazenda")], ["Essa terra não existe.", "Essa terra não existe."], "nome inventado")
	m.economia.moedas = 99999
	_certo("Reviva antes: Terra de baixo e Beira do lago." == m.por_que_nao_reviver("sudeste"), "canto pede as duas vizinhas: %s" % m.por_que_nao_reviver("sudeste"))
	var fatos := []
	m.fato.connect(func(n: StringName, d: Dictionary) -> void: if n == &"reviveu": fatos.append(d.terra))
	var q := _lugar(m, "vaso", m.terras.area("sul"))
	_igual(q, Grade.NADA, "na terra seca nao cabe nada")
	_certo(m.reviver("sul") and m.reviver("leste"), "reviveu")
	_igual(m.economia.moedas, 99999 - 400 - 900, "pagou")
	_certo("já está viva" in m.por_que_nao_reviver("sul") and not m.reviver("sul"), "duas vezes nao")
	_igual(m.por_que_nao_reviver("sudeste"), "Faltam 4 ferragens.", "agora so falta o que o Tatu faz")
	m.economia.mochila.ferragem = 4
	_certo(m.reviver("sudeste") and m.economia.mochila.ferragem == 0, "canto")
	_igual(fatos, ["sul", "leste", "sudeste"], "avisou")
	_certo(_lugar(m, "vaso", m.terras.area("sul")) != Grade.NADA and _lugar(m, "vaso", m.terras.area("sudeste")) != Grade.NADA, "e agora cabe")


## 36 na fazenda do comeco, ate 96 com tudo vivo. O preco do lote sobe nas terras novas.
func teste_canteiros() -> void:
	var m := _fazenda()
	_igual([m.economia.terra, m.maximo(), m.preco_da_terra()], [12, 36, 20], "no comeco")
	var precos := []
	while m.pode_comprar_terra():
		precos.append(m.preco_da_terra())
		m.comprar_terra()
	_igual([m.economia.terra, precos, m.lote()], [36, [20, 20, 20, 20], 0], "a fazenda do comeco")
	_certo(not m.comprar_terra(), "acabou o lugar")
	m.economia.mochila.ferragem = 9; m.economia.mochila.muda = 9; m.economia.mochila.mapinha = 9
	for id in m.terras.todas():
		_igual(m.por_que_nao_reviver(id), "", "%s na ordem da tabela" % id)
		_certo(m.reviver(id), id)
	_igual(m.maximo(), 96, "tudo vivo")
	precos.clear()
	while m.pode_comprar_terra():
		precos.append(m.preco_da_terra())
		m.comprar_terra()
	_igual(m.economia.terra, 96, "noventa e seis")
	for i in range(1, precos.size()):
		_certo(precos[i] > precos[i - 1], "cada lote custa mais: %s" % [precos])
	var abriu := 0
	for t in m.terras.todas():
		var a := m.terras.area(t)
		for y in range(a.position.y, a.end.y):
			for x in range(a.position.x, a.end.x):
				if m.abrir(Vector2i(x, y)):
					abriu += 1
	_igual(abriu, 96, "e todos cabem fora da fazenda do comeco")
	_certo(not m.abrir(_lugar(m, "vaso", Rect2i(0, 0, 32, 24))), "nem um a mais")


func teste_o_que_falta() -> void:
	var m := _fazenda(0)
	var vila := DUBLE.por(m)
	vila.set(&"produz", false)
	_igual(m.falta_para("moinho"), "Faltam 60 moedas.", "dinheiro")
	m.economia.moedas = 9999
	_igual(m.falta_para("moinho"), "", "da")
	_igual(m.falta_para("nada_disso"), "Isso não existe.", "nome inventado")
	_igual(m.falta_para("forno"), "Descubra no laboratório: forno.", "pesquisa")
	m.economia.sabe.curral = true
	_igual(m.falta_para("queijeira"), "Faltam 2 ferragens.", "material")
	_certo(not m.comprar_peca("queijeira") and m.economia.moedas == 9999, "sem material nao cobra")
	m.economia.mochila.ferragem = 1; m.economia.caixote.ferragem = 1
	_certo(m.comprar_peca("queijeira") and m.economia.total("ferragem") == 0, "paga com a mochila e o caixote")
	for c in ajustes.construcoes:               # cada tipo recusa pelo motivo certo
		if c.festa != "":
			_certo("festa" in m.falta_para(c.id) and not m.comprar_peca(c.id), "%s so em festa" % c.id)
		elif c.morador != "":
			vila.set(&"fixo", {} as Dictionary[String, int])
			_certo("amizade %d" % c.nivel in m.falta_para(c.id) and not m.comprar_peca(c.id), "%s pede amizade: %s" % [c.id, m.falta_para(c.id)])
			vila.call(&"ensinar", c.morador, c.nivel)
			m.economia.moedas = 9999
			for id: String in c.custa:
				m.economia.mochila[id] = int(c.custa[id])
			_igual(m.falta_para(c.id), "", "com amizade e material da: %s" % c.id)
			_certo(m.comprar_peca(c.id), "comprou %s" % c.id)
			if c.unica or c.lado == 0:
				_igual(m.falta_para(c.id), "Você já tem.", "%s e uma so" % c.id)


## Casa, mesa e banca: de graca, uma de cada, e nao se guardam com gente morando.
func teste_obras_da_vila() -> void:
	var m := _fazenda()
	var vila := DUBLE.por(m)
	vila.set(&"produz", false)
	var q := _lugar(m, "casa_capivara", Rect2i(0, 0, 32, 24))
	_certo(q != Grade.NADA, "cabe na fazenda")
	_igual([m.falta_para("mesa"), m.falta_para("casa_capivara")], ["Vem com o primeiro vizinho.", "Ninguém está esperando por esta casa."], "antes de chegar gente")
	_certo(not m.construir("mesa", q) and not m.construir("casa_capivara", q), "nao da")
	vila.set(&"esperando", "capivara")
	_igual([m.falta_para("mesa"), m.falta_para("casa_capivara"), m.falta_para("casa_tatu")], ["", "", "Ninguém está esperando por esta casa."], "a Capivara no portao")
	_certo(m.construir("casa_capivara", q) and m.economia.moedas == 99999, "de graca")
	_certo(not m.construir("casa_capivara", _lugar(m, "casa_capivara", Rect2i(0, 0, 32, 24))), "uma so")
	_certo(m.por_que_nao_retirar(q) == "" and m.retirar(q) and m.economia.pecas.casa_capivara == 1, "antes de morar ainda da para guardar")
	_certo(m.construir("casa_capivara", q) and m.economia.pecas.casa_capivara == 0, "e por de novo")
	vila.set(&"esperando", "")
	vila.get(&"estado")["capivara"] = 1
	_certo("Tem gente morando" in m.por_que_nao_retirar(q) and not m.retirar(q), "morando, nao se guarda")
	_certo(m.girar(q), "mas gira")
	var outro := _lugar(m, "casa_capivara", Rect2i(0, 14, 32, 10))
	_certo(m.mover(q, outro) and m.obras.em(outro).giro == 1, "e muda de lugar")
	var mesa := _lugar(m, "mesa", Rect2i(0, 0, 32, 24))
	_certo(m.construir("mesa", mesa) and not m.retirar(mesa) and m.mover(mesa, _lugar(m, "mesa", Rect2i(16, 14, 16, 10))), "a mesa tambem")


func teste_chao_e_movel() -> void:
	var m := _fazenda()
	for id: String in ["caminho_terra", "cama", "vaso", "moinho"]:
		m.economia.pecas[id] = 9
	_igual(m.impede("cama", Vector2i(18, 13)), "Isso é para dentro de casa.", "movel")
	_certo(not m.construir("cama", Vector2i(18, 13)), "nao se poe na roca")
	var q := Vector2i(18, 13)
	_certo(m.construir("caminho_terra", q), "caminho")
	_certo(m.pisavel(m.obras.em(q)) and m.pisa(q), "da para pisar")
	_certo(not m.construir("vaso", q) and not m.construir("caminho_terra", q) and not m.abrir(q), "mas nada em cima")
	_certo(m.construir("vaso", q + Vector2i.RIGHT), "vaso ao lado: %s" % m.impede("vaso", q + Vector2i.RIGHT))
	_certo(not m.pisavel(m.obras.em(q + Vector2i.RIGHT)), "vaso barra")
	var beira := Grade.NADA                     # perto da terra seca so caminho
	for x in range(6, 26):
		if m.terras.beirada(Vector2i(x, 23)) and m.grade.livre(Vector2i(x, 23)) and not m.grade.reservado(Vector2i(x, 23)):
			beira = Vector2i(x, 23)
	if beira != Grade.NADA:
		_certo("terra seca" in m.impede("vaso", beira) and m.impede("caminho_terra", beira) == "", "beirada: %s" % m.impede("vaso", beira))
		m.reviver("sul")
		_igual(m.impede("vaso", beira), "", "reviveu, liberou")
	else:
		_certo(false, "sem beirada para conferir")


func teste_pintar() -> void:
	var m := _fazenda()
	m.economia.pecas.vaso = 2; m.economia.pecas.moinho = 1
	var pinta := ajustes.construcoes.filter(func(c: Construcao) -> bool: return c.cores and c.lado == 1 and c.tipo == "enfeite")[0] as Construcao
	m.economia.pecas[pinta.id] = 1
	var q := _lugar(m, pinta.id, Rect2i(16, 12, 16, 10))
	m.construir(pinta.id, q)
	_certo(m.pode_pintar(q) and not m.pintar(q, 2), "sem tinta nao")
	m.economia.mochila.tinta = 2
	_certo(m.pintar(q, 2) and m.economia.mochila.tinta == 1 and m.obras.em(q).cor == 2, "gastou um pote")
	_certo(not m.pintar(q, 2) and not m.pintar(q, 999) and not m.pintar(q, -2) and m.economia.mochila.tinta == 1, "cor repetida ou inventada nao gasta")
	_certo(m.mover(q, _lugar(m, pinta.id, Rect2i(20, 14, 10, 8))), "mudou de lugar")
	q = m.obras.todas(pinta.id)[0].q
	_igual(m.obras.em(q).cor, 2, "com a cor")
	_certo(m.pintar(q, -1) and m.economia.mochila.tinta == 1, "a cor de fabrica e de graca")
	_certo(m.pintar(q, 3) and m.retirar(q) and m.economia.mochila.tinta == 1, "guardou, a tinta volta")
	var moinho := _lugar(m, "moinho", Rect2i(16, 12, 16, 10))
	m.construir("moinho", moinho)
	_certo(not m.pode_pintar(moinho) and not m.pintar(moinho, 1), "moinho nao tem cor")


## Guardar, voltar e guardar de novo da o mesmo arquivo, e a fazenda que voltou continua igual a que ficou.
func teste_ida_e_volta() -> void:
	var m := _fazenda()
	DUBLE.por(m).call(&"ensinar", "capivara", 5)
	m.economia.mochila.ferragem = 9; m.economia.mochila.tinta = 3
	for id: String in ["sul", "leste", "sudeste"]:
		m.reviver(id)
	while m.pode_comprar_terra():
		m.comprar_terra()
	for id: String in ["galinheiro", "forno", "caminho_terra", "esteira"]:
		m.economia.pecas[id] = 9
	var g := _lugar(m, "galinheiro", m.terras.area("sul"))
	m.construir("galinheiro", g, 1)
	var f := _lugar(m, "forno", m.terras.area("sudeste"))
	m.construir("forno", f)
	m.escolher(f, "farinha+leite+ovo")
	m.economia.mochila.milho = 9; m.economia.mochila.farinha = 3; m.economia.mochila.ovo = 3; m.economia.mochila.leite = 3
	m.abastecer(g); m.abastecer(f); m.carinho(g)
	m.producao.correr(77)
	var c := _lugar(m, "caminho_terra", m.terras.area("leste"))
	m.construir("caminho_terra", c)
	var texto := JSON.stringify(m.para_dados())
	var n := mapa.mundo(ajustes)
	DUBLE.por(n)
	n.com_ataques = false
	_certo(n.de_dados(JSON.parse_string(texto)), "abre")
	_igual(JSON.stringify(n.para_dados()), texto, "igual byte a byte")
	_igual([n.terras.vivas.size(), n.maximo(), n.obras.em(f).so, n.pode_carinho(g), n.obras.em(g).dobro], [4, m.maximo(), "farinha+leite+ovo", false, true], "terras, escolha e carinho")
	for i in 3:
		m.dormir(); n.dormir()
	_igual(JSON.stringify(n.para_dados()), JSON.stringify(m.para_dados()), "e tres dias depois continuam iguais")


## Uma partida de cada versao antiga abre com tudo que tinha.
func teste_partidas_antigas() -> void:
	var v0 := {versao = 3, semente = 5, dia = 8, passos = 700, moedas = 321, terra = 24, contas = {colheu = 40, ganhou = 900, fez = 12, cairam = 3, perdeu = 1},
		mochila = {abobora = 2, milho = 3, broa = 1, raspa = 7}, sementes = {repolho = 4, milho = 1}, caixote = {fuba = 3}, pecas = {besta = 1, esteira = 6, vaso = 2},
		sabe = ["forno", "esteira", "irrigador"], canteiros = [[17, 12, "abobora", 1, true], [18, 12, "", 0, false], [19, 12, "milho", 2, false]],
		obras = [{id = "moinho", q = [16, 9], giro = 0, rachada = true, entrada = {milho = 2}, saida = {fuba = 1}, receita = -1, falta = 0, itens = []},
			{id = "forno", q = [20, 9], giro = 0, rachada = false, entrada = {}, saida = {}, receita = 1, falta = 120, itens = []},
			{id = "besta", q = [22, 13], giro = 0, rachada = false, entrada = {}, saida = {}, receita = -1, falta = 0, itens = []},
			{id = "esteira", q = [18, 9], giro = 0, rachada = false, entrada = {}, saida = {}, receita = -1, falta = 0, itens = [["milho", 4, 0]]}],
		restos = [[18, 12]]}
	for versao: int in [3, 2]:
		var d := v0.duplicate(true)
		d.versao = versao
		if versao == 2:
			d.erase("restos")
		var m := mapa.mundo(ajustes)
		_certo(m.de_dados(JSON.parse_string(JSON.stringify(d))), "abre a versao %d" % versao)
		_igual([m.relogio.dia, m.economia.moedas, m.economia.terra, m.economia.mochila.abobora, m.economia.caixote.fuba, m.economia.sementes.repolho, m.economia.pecas.vaso], [8, 321, 24, 2, 3, 4, 2], "versao %d: os numeros" % versao)
		_igual([m.cultivos.canteiros.size(), m.cultivos.pronto(Vector2i(19, 12))], [3, true], "versao %d: a roca" % versao)
		var onde := func(id: String) -> Dictionary: return m.obras.todas(id)[0] if not m.obras.todas(id).is_empty() else {}
		for id: String in ["moinho", "forno", "besta", "esteira"]: # se o mapa mudou ali, a peca esta na mao
			_certo(not m.obras.todas(id).is_empty() or m.economia.pecas[id] > 0, "versao %d: %s" % [versao, id])
		if not m.obras.todas("forno").is_empty():
			_igual([m.producao.fazendo(onde.call("forno")), onde.call("forno").falta], ["broa", 120], "versao %d: a broa continua no forno" % versao)
		if not m.obras.todas("moinho").is_empty():
			_igual([onde.call("moinho").rachada, onde.call("moinho").entrada, onde.call("moinho").saida], [true, {"milho": 2}, {"fuba": 1}], "versao %d: o moinho" % versao)
		_igual([onde.call("besta").cor, m.terras.vivas.size(), m.maximo()], [-1, 1, 36], "versao %d: o que nao havia" % versao)
		_certo(m.economia.sabe.has("irrigador") and not m.economia.sabe.has("tacho"), "versao %d: o que sabia" % versao)
		m.dormir()
		_igual(m.relogio.dia, 9, "versao %d: e a vida continua" % versao)
		_certo(Mapa.new().mundo(ajustes).de_dados(JSON.parse_string(JSON.stringify(m.para_dados()))), "e ja guarda na versao nova")
	var antiga := mapa.mundo(ajustes)
	_certo(antiga.de_dados({versao = 1, dia = 14, moedas = 50, canteiros = [[17, 12, "repolho", 1, false]], mochila = {repolho = 9}}), "abre a versao 1")
	_igual([antiga.relogio.dia, antiga.economia.mochila.repolho, antiga.economia.pecas.besta], [1, 9, 1], "versao 1 recomeca os dias e ganha as pecas do comeco")
	_certo(not antiga.de_dados({versao = 5, canteiros = []}) and not antiga.de_dados({versao = 0, canteiros = []}) and not antiga.de_dados({}), "versao mais nova ou sem versao: nao")


## Lixo em cada campo: ou abre com o que faz sentido, ou recusa. Nunca trava, nunca deixa numero negativo.
func teste_desconfia_de_tudo() -> void:
	var lixo: Array = [null, true, -5, 1e300, NAN, INF, "x", "", [], [1], [[1, 2]], {}, {milho = -4, x = 9}, {milho = "a"}, [null, {id = "forno"}, {id = "forno", q = "a"}, {id = "forno", q = [1e300, NAN]}, {id = "nada", q = [1, 1]}, {id = "cama", q = [18, 13]}]]
	var m := _fazenda()
	DUBLE.por(m)
	m.economia.pecas.forno = 1; m.economia.pecas.galinheiro = 1; m.economia.pecas.esteira = 9
	m.construir("forno", Vector2i(17, 13)); m.construir("galinheiro", Vector2i(20, 13)); m.construir("esteira", Vector2i(19, 13))
	m.economia.mochila.milho = 5
	m.abastecer(Vector2i(20, 13)); m.abrir(Vector2i(17, 16)); m.carinho(Vector2i(20, 13))
	m.producao.correr(50)
	var bom: Dictionary = JSON.parse_string(JSON.stringify(m.para_dados()))
	var campos := []
	for k: String in bom:
		campos.append([k])
	for i in bom.obras.size():
		for k: String in ["id", "q", "giro", "cor", "rachada", "entrada", "saida", "itens", "receita", "falta", "ultima", "so", "carinho", "dobro", "vez"]:
			campos.append(["obras", i, k])
	for i in 5:
		campos.append(["canteiros", 0, i])
	for c: Array in campos:
		for x: Variant in lixo:
			var d: Dictionary = bom.duplicate(true)
			var onde: Variant = d
			for i in c.size() - 1:
				onde = onde[c[i]]
			onde[c[-1]] = x
			var n := mapa.mundo(ajustes)
			n.com_ataques = false
			if not n.de_dados(d):
				_certo(c == ["versao"] or c == ["canteiros"], "recusou por causa de %s = %s" % [c, x])
				continue
			var ruim := _absurdo(n)
			_certo(ruim == "", "%s = %s: %s" % [c, x, ruim])
			n.producao.correr(50)
	# terra que nao existe, canto sem as vizinhas, em ordem trocada
	var d2: Dictionary = bom.duplicate(true)
	d2.terras = ["sudeste", "leste", "sul", "lua", 4, null, "noroeste"]
	var n2 := mapa.mundo(ajustes)
	n2.de_dados(d2)
	var vivas := n2.terras.vivas.keys()
	vivas.sort()
	_igual(vivas, ["fazenda", "leste", "sudeste", "sul"], "so as que da para ter")
	d2.terra = 9999
	n2 = mapa.mundo(ajustes)
	n2.de_dados(d2)
	_igual(n2.economia.terra, 60, "canteiros ate o que as terras deixam")


static func _absurdo(m: Mundo) -> String:
	var e := m.economia
	if e.moedas < 0 or e.terra < 12 or e.terra > m.maximo() or m.relogio.dia < 1:
		return "bolsa"
	for lista: Dictionary in [e.mochila, e.caixote, e.sementes, e.pecas]:
		for id in lista:
			if lista[id] < 0:
				return "%s negativo" % id
	if m.cultivos.canteiros.size() > e.terra:
		return "canteiros demais"
	for o in m.obras.feitas.values():
		if o.falta < 0 or o.cor < -1 or o.giro < 0 or o.giro > 3 or o.itens.size() > Producao.CABEM:
			return "obra torta: %s" % o
	return ""
