extends "res://testes/base.gd"
## A vila so com as regras: quem chega, a amizade, a mesa, a banca, os pedidos, a loja, as festas, e um ano inteiro de vizinhanca.

const TODOS := ["capivara", "tatu", "joao", "galinha", "angola", "vaca", "tamandua", "quati", "ovelha", "arara", "tucano", "sapo", "preguica", "onca", "jabuti", "lobo"]
const SEM_ROUPA := ["joao", "galinha", "vaca", "ovelha"] ## ainda nao ha roupa de nivel 5 deles: em cada nivel vem enfeite ou movel

var ajustes: Ajustes = load("res://dados/ajustes.tres")


func _mundo(semente := 7) -> Mundo:
	var m := Mundo.new(ajustes, Grade.new())
	m.com_ataques = false
	m.semente = semente
	m.vila.aparencia = m.aparencia
	if not m.fato.is_connected(m.vila.ouvir):
		m.fato.connect(m.vila.ouvir)
	return m


## Vila pronta, com estes vizinhos morando e com esta amizade. As casas vao uma ao lado da outra.
func _vila(quem: Array, nivel := 1, dia := 20, semente := 7) -> Mundo:
	var m := _mundo(semente)
	m.relogio.dia = dia
	m.obras.por("mesa", Vector2i(0, 20), Vector2i(2, 2))
	m.obras.por("banca", Vector2i(3, 20), Vector2i(2, 2))
	for i in quem.size():
		m.obras.por("casa_" + quem[i], Vector2i(i % 8 * 4, i / 8 * 4), Vector2i(3, 3))
		m.vila.estado[quem[i]] = Vila._novo(dia - 3)
		m.vila.estado[quem[i]].conheceu = true
		m.vila.estado[quem[i]].pontos = Vila.PONTOS[nivel]
		m.vila.estado[quem[i]].carta = nivel
		m.vila.niveis[quem[i]] = nivel
	m.vila._semente = semente
	return m


func _virar(m: Mundo) -> Dictionary:
	m.relogio.virar()
	return m.vila.virar(m.semente)


## Guarda, passa pelo JSON e volta noutro mundo.
func _copia(m: Mundo) -> Mundo:
	var o := _mundo(m.semente)
	o.de_dados(JSON.parse_string(JSON.stringify(m.para_dados())))
	return o


## Onde dois dicionarios guardados deixam de ser iguais, para o aviso do teste.
func _diferenca(a: Variant, b: Variant, onde := "") -> String:
	if a is Dictionary and b is Dictionary:
		for k: Variant in a:
			if not b.has(k):
				return "%s/%s sumiu" % [onde, k]
			if a[k] != b[k]:
				return _diferenca(a[k], b[k], "%s/%s" % [onde, k])
		return "%s: sobrou %s" % [onde, b.keys().filter(func(k: Variant) -> bool: return not a.has(k))]
	return "%s: %s virou %s" % [onde, a, b]


# ------------------------------------------------------------------ chegar
func teste_o_primeiro_vizinho() -> void:
	var m := _mundo()
	var v := m.vila
	_igual(v.presentes().size(), 0, "no primeiro dia nao mora ninguem")
	_igual(v.novidade_do_dia().get("tipo"), &"carta", "mas ja chegou uma carta")
	_certo(v.conversar("capivara").is_empty() and v.onde("capivara").is_empty() and v.nivel("capivara") == 0, "quem nao chegou nao responde")
	var visto := []
	m.virou_dia.connect(func(r: Dictionary) -> void: visto.append(r.vila))
	m.dormir()
	_igual(v.esperando, "capivara", "chegou no portao no dia 2")
	_igual(visto[0].chegou, "capivara", "e o resumo da manha conta")
	_certo(m.economia.pecas.casa_capivara == 1 and m.economia.pecas.mesa == 1 and m.economia.pecas.banca == 1, "de graca: a casa, a mesa e a banca")
	_igual(v.onde("capivara"), {lugar = &"portao", fazendo = &"esperar"}, "espera no portao")
	var fala := v.conversar("capivara")
	_certo(fala.evento == "chegou" and fala.pontos == 0 and not (fala.texto as Array).is_empty(), "no portao ela pede a casa: %s" % fala)
	_certo(not v.chegou("capivara") and v.presentear("capivara", "repolho").is_empty(), "ainda nao mora aqui")
	m.dormir()
	_igual(v.esperando, "capivara", "sem casa, continua esperando")
	_igual(m.economia.pecas.casa_capivara, 1, "e nao ganha outra casa")
	_certo(m.construir("casa_capivara", Vector2i(3, 3)), "por a casa")
	_certo(v.esperando == "" and v.chegou("capivara") and v.casa_de("capivara") == Vector2i(3, 3), "passou a morar")
	_igual(v.album.vizinhos, {"capivara": 3}, "entrou no album")
	_igual(v.conversar("capivara").evento, "primeira", "a primeira conversa e de apresentacao")
	m.mover(Vector2i(3, 3), Vector2i(10, 3))
	_igual(v.casa_de("capivara"), Vector2i(10, 3), "mudou a casa de lugar")


func teste_ordem_da_chegada() -> void:
	var m := _mundo()
	m.relogio.dia = 60                          # bem depois do dia de todos: quem segura e a amizade
	var v := m.vila
	var dias := []
	for i in 60:
		var r := _virar(m)
		if r.chegou != "":
			dias.append([r.chegou, m.relogio.dia, v.total()])
			m.obras.por("casa_" + r.chegou, Vector2i(dias.size() % 8 * 4, dias.size() / 8 * 4), Vector2i(3, 3))
			v.conferir()
			v._ganhar(r.chegou, Vila.PONTOS[3])
	_igual(dias.map(func(x: Array) -> String: return x[0]), TODOS, "todos, na ordem")
	for i in dias.size():
		_certo(dias[i][2] >= ajustes.morador(dias[i][0]).chega.get("amizade", 0), "%s veio antes da amizade" % dias[i][0])
		_certo(i == 0 or dias[i][1] - dias[i - 1][1] >= 2, "%s veio sem dois dias de intervalo" % dias[i][0])
	m = _vila(["capivara"], 0, 60)
	for i in 10:
		_virar(m)
	_igual(m.vila.esperando, "tatu", "o tatu so pede dia")
	m.obras.por("casa_tatu", Vector2i(20, 12), Vector2i(3, 3))
	for i in 10:
		_virar(m)
	for i in 2:                                 # o Joao e a Filo tambem so pedem dia
		var quem: String = ["joao", "galinha"][i]
		_igual(m.vila.esperando, quem, "%s so pede dia" % quem)
		m.obras.por("casa_" + quem, Vector2i(24 + i * 4, 12), Vector2i(3, 3))
		for vez in 10:
			_virar(m)
	_igual(m.vila.esperando, "", "sem amizade, a angola nao vem")


# ------------------------------------------------------------------ amizade
func teste_amizade() -> void:
	var m := _vila(["capivara", "tatu"], 0)
	var v := m.vila
	m.economia.mochila.merge({"queijo": 3, "raspa": 2, "leite": 1, "repolho": 1}, true)
	var f := v.conversar("capivara")
	_certo(f.pontos == 1 and v.conversar("capivara").pontos == 0, "conversa vale um por dia")
	var r := v.presentear("capivara", "queijo")
	_certo(r.reacao == &"ama" and r.pontos == 6 and m.economia.mochila.queijo == 2, "ama: %s" % r)
	_certo(v.sabe_o_gosto("capivara", "queijo") and not v.sabe_o_gosto("capivara", "milho"), "a tela ja sabe que ela ama")
	r = v.presentear("capivara", "queijo")
	_certo(r.reacao == &"" and r.pontos == 0 and r.evento == "presente_repetido" and m.economia.mochila.queijo == 2, "o segundo do dia ela nao pega")
	_igual(v.estado.capivara.pontos, 7, "pontos")
	_igual(v.para_subir("capivara"), {tenho = 7, falta = 1, de = 8}, "falta um")
	_igual([v.presentear("tatu", "raspa").reacao, v.gosto("tatu", "tecido"), v.gosto("capivara", "raspa"), v.gosto("tatu", "ovo")], [&"gosta", &"nao_curte", &"nao_curte", &"normal"], "gostos")
	_certo(v.presentear("tatu", "banana").is_empty() and v.presentear("onca", "queijo").is_empty() and v.presentear("tatu", "pizza").is_empty(), "sem o item, sem o vizinho")
	_virar(m)
	f = v.conversar("capivara")
	_certo(f.subiu == 1 and v.nivel("capivara") == 1 and f.depois.evento == "subiu", "subiu na conversa do dia seguinte: %s" % f)
	r = _virar(m)
	var cartas := v.cartas.filter(func(c: Dictionary) -> bool: return c.de == "capivara" and c.qual == "nivel_1")
	_igual(cartas.size(), 1, "a carta do nivel vem na manha seguinte")
	var i := v.cartas.find(cartas[0])
	var c := v.abrir_carta(i)
	_certo(c.brinde.get("pao", 0) >= 2 and m.economia.mochila.pao == c.brinde.pao, "com brinde")
	_certo(v.abrir_carta(i).brinde.is_empty() and m.economia.mochila.pao == c.brinde.pao, "que so vem uma vez")
	_certo(v.abrir_carta(-1).is_empty() and v.abrir_carta(99).is_empty(), "carta que nao existe")
	for n in Vila.PONTOS.size():
		_igual(Vila._nivel_de(Vila.PONTOS[n]), n, "nivel %d" % n)
		if n > 0:
			_igual(Vila._nivel_de(Vila.PONTOS[n] - 1), n - 1, "um ponto antes do nivel %d" % n)
	_certo(v.libera("capivara", 1).any(func(x: Dictionary) -> bool: return x.id == "bolo"), "o nivel 1 da capivara ensina o bolo")


## Ninguem fica triste: um mes sem falar, sem mesa e sem presente nao tira nada de ninguem.
func teste_afeto_nunca_desce() -> void:
	var m := _vila(TODOS, 2)
	var antes := {}
	for id: String in TODOS:
		antes[id] = m.vila.estado[id].pontos
	for i in 30:
		_virar(m)
	for id: String in TODOS:
		_certo(m.vila.estado[id].pontos >= antes[id] and m.vila.chegou(id), "%s perdeu amizade" % id)


# ------------------------------------------------------------------ mesa e banca
func teste_mesa() -> void:
	var m := _vila(["capivara", "tatu", "preguica"], 1)
	var v := m.vila
	m.economia.mochila.merge({"pizza": 1, "batata_doce": 1, "queijo": 2, "la": 3}, true)
	_certo(not v.por_na_mesa("la", 1) and not v.por_na_mesa("banana", 1) and not v.por_na_mesa("queijo", 0) and not v.por_na_mesa("queijo", -2) and not v.por_na_mesa("doce", 1), "o que nao vai na mesa")
	_certo(v.por_na_mesa("batata_doce", 9) and v.mesa == {"batata_doce": 1}, "poe so o que tem")
	v.por_na_mesa("queijo", 1)
	v.por_na_mesa("pizza", 1)
	_igual(v.porcoes_na_mesa(), 7, "porcoes")
	var r := _virar(m)
	var comeu := {}
	for x: Dictionary in r.comeram:
		comeu[x.de] = [x.item, x.amou]
	_igual(comeu, {"capivara": ["queijo", true], "tatu": ["batata_doce", true], "preguica": ["queijo", false]}, "cada um no que mais ama, e o resto no mais barato")
	_igual([v.mesa, v.abertas, v.porcoes_na_mesa()], [{"pizza": 1}, {}, 4], "o que sobrou ficou")
	_certo(v.tirar_da_mesa("pizza", 5) and m.economia.mochila.pizza == 1 and v.mesa.is_empty() and not v.tirar_da_mesa("pizza", 1), "desistiu e guardou de volta")
	v.por_na_mesa("pizza", 1)
	_igual(v.banca, {"pao": 2, "ferragem": 2, "palha": 1}, "quem comeu produziu, e quem amou fez mais um")
	var pegou := v.pegar_da_banca()
	_certo(pegou.pao == 2 and m.economia.mochila.ferragem == 2 and v.banca.is_empty() and v.pegar_da_banca().is_empty(), "pegar tudo")
	_virar(m)
	_certo(v.abertas == {"pizza": 3} and not v.tirar_da_mesa("pizza", 1), "prato comecado nao volta para a mochila")
	r = _virar(m)
	_certo(r.comeram.size() == 1 and v.porcoes_na_mesa() == 0, "a mesa acaba")
	_igual(_virar(m).comeram.size(), 0, "mesa vazia: ninguem come")
	_certo(v.estado.values().all(func(e: Dictionary) -> bool: return e.jejum >= 1 and not e.comeu), "e ninguem produz")
	m.obras.tirar(Vector2i(0, 20))
	_certo(not v.por_na_mesa("queijo", 1), "sem mesa construida")


## Comida que nao da para todos: hoje um, amanha o outro.
func teste_mesa_reveza() -> void:
	var m := _vila(["capivara", "tatu", "angola"], 1)
	var vezes := {"capivara": 0, "tatu": 0, "angola": 0}
	for i in 30:
		m.economia.mochila.repolho = 1
		m.vila.por_na_mesa("repolho", 1)
		for x: Dictionary in _virar(m).comeram:
			vezes[x.de] += 1
	_igual(vezes, {"capivara": 10, "tatu": 10, "angola": 10}, "reveza")


func teste_quanto_rende() -> void:
	_igual([0, 1, 2, 3, 4, 5].map(func(n: int) -> int: return Vila.rende(n, false)), [0, 1, 1, 2, 2, 3], "por nivel")
	_igual([0, 1, 5].map(func(n: int) -> int: return Vila.rende(n, true)), [0, 2, 4], "se amou")


# ------------------------------------------------------------------ pedidos
## Todo pedido, em todo ponto do jogo, tem que ser possivel: refaz a conta por fora.
func teste_pedidos_possiveis() -> void:
	var vistos := {}
	var pagos := []
	var quantos := 0
	for caso in 12:
		var m := _vila(TODOS.slice(0, 2 + caso), mini(caso / 2, 5), 1, caso)
		m.economia.terra = 12 + caso * 2
		var maquinas: Array = ["moinho", "forno", "tacho", "granja", "leiteria", "queijeira", "fiacao", "tear"].slice(0, caso * 3 / 4)
		for i in maquinas.size():
			m.obras.por(maquinas[i], Vector2i(i * 3, 16), Vector2i(2, 2))
		for i in 168:
			_virar(m)
			for p in m.vila.pedidos:
				if p.desde != m.relogio.dia:
					continue
				quantos += 1
				vistos[p.item] = vistos.get(p.item, 0) + 1
				var item := ajustes.itens()[p.item]
				pagos.append(float(p.moedas) / (p.n * item.venda))
				_certo(p.ate - p.desde >= 2 and p.ate - p.desde <= 4, "prazo de %d dias" % (p.ate - p.desde))
				_certo(p.n >= 1 and p.n <= 12 and m.vila.gosto(p.de, p.item) != &"nao_curte" and item.de != p.de, "pedido estranho: %s" % p)
				if not _possivel(m, p.item, maquinas, 0):
					_certo(false, "impossivel no dia %d com %s: %s" % [m.relogio.dia, maquinas, p])
					return
				if item.grupo == "roca":
					_certo(ajustes.cultivo(p.item).dias <= p.ate - p.desde and p.n <= m.economia.terra / 3, "nao da tempo: %s" % p)
			_certo(m.vila.pedidos.size() <= 3, "no maximo tres")
	pagos.sort()
	print("       %d pedidos, %d itens diferentes, pagam de %.2f a %.2f vezes a venda" % [quantos, vistos.size(), pagos[0], pagos[-1]])
	_certo(vistos.size() >= 30, "variedade: %s" % vistos)
	_certo(pagos[pagos.size() / 2] > 1.4 and pagos[pagos.size() / 2] < 1.65, "paga perto de uma vez e meia")


## Sem estoque nenhum: ou se planta agora, ou a maquina existe e a receita foi aprendida, ate a raiz.
func _possivel(m: Mundo, item: String, maquinas: Array, fundo: int) -> bool:
	var c := ajustes.cultivo(item)
	if c != null:
		return c.estacao == Calendario.estacao(m.relogio.dia)
	if ajustes.itens()[item].grupo == "vila":
		return m.vila.nivel(ajustes.itens()[item].de) >= 1
	for e: String in Ajustes.familias():
		if Ajustes.familias()[e].faz == item:
			return m.vila.por_dia(e) > 0 and maquinas.has(Ajustes.familias()[e].trabalho)
	return fundo < 7 and ajustes.receitas.any(func(r: Receita) -> bool:
		return r.sai == item and maquinas.has(r.maquina) and (r.morador == "" or m.vila.nivel(r.morador) >= r.nivel) \
			and r.entra.keys().all(func(x: String) -> bool: return _possivel(m, x, maquinas, fundo + 1)))


func teste_entregar() -> void:
	var m := _vila(["capivara", "tatu"], 1)
	var v := m.vila
	var i := -1
	for vez in 20:
		_virar(m)
		if not v.pedidos.is_empty():
			break
	var p: Dictionary = v.pedidos[0].duplicate()
	var fala := v.conversar(p.de)
	if fala.evento != "pede":
		fala = v.conversar(p.de)
	var dito := " ".join(fala.texto)
	_certo(fala.evento == "pede" and m.quantia(p.item, p.n) in dito and not "{" in dito, "conta o pedido na conversa: %s, %s" % [p, fala])
	_certo(not v.entregar(0) and not v.entregar(-1) and not v.entregar(9), "sem o item")
	m.economia.mochila[p.item] = p.n + 1
	var pontos: int = v.estado[p.de].pontos
	var moedas := m.economia.moedas
	_certo(v.entregar(0), "entregar")
	_certo(m.economia.mochila[p.item] == 1 + p.premio.get(p.item, 0) and m.economia.moedas == moedas + p.moedas and v.estado[p.de].pontos == pontos + 5 and v.ultima_fala.evento == "pedido_feito", "pagou e gostou")
	_certo(v._pedido_de(p.de).is_empty(), "o pedido sumiu")
	# pedido velho vai embora sem magoa
	m = _vila(["capivara"], 1)
	for vez in 20:
		_virar(m)
		for x in m.vila.pedidos:
			i = maxi(i, x.ate - m.relogio.dia)
			_certo(x.ate >= m.relogio.dia, "pedido vencido ficou na lista")
	_certo(i >= 1, "houve pedido")


func teste_encomendas() -> void:
	var m := _vila(["capivara", "tatu"], 1)
	for i in 20:
		_virar(m)
	_igual(m.vila.encomendas.size(), 0, "sem a carteira nao ha encomenda")
	m = _vila(["capivara", "angola"], 1)
	var v := m.vila
	while v.encomendas.is_empty():
		_virar(m)
	var e: Dictionary = v.encomendas[0].duplicate()
	m.economia.mochila.selo = 0
	_certo(not v.aceitar(0) and not v.entregar_encomenda(0), "sem selo")
	_igual(e.selos, ceili(e.n / 10.0), "um selo a cada dez itens")
	m.economia.mochila.merge({"selo": e.selos - 1, e.item: e.n}, true)
	_certo(not v.aceitar(0) and m.economia.mochila.selo == e.selos - 1, "com selo de menos nao vai, e nao gasta")
	m.economia.mochila.selo = e.selos + 1
	_certo(not v.entregar_encomenda(0) and v.aceitar(0) and not v.aceitar(0) and m.economia.mochila.selo == 1, "gasta so os dela")
	_igual(v.encomendas[0].ate, m.relogio.dia + e.prazo, "o prazo conta de quando aceitou")
	var moedas := m.economia.moedas
	_certo(v.entregar_encomenda(0) and m.economia.moedas == moedas + e.moedas and m.economia.mochila[e.item] == 0, "entregou")
	_certo(e.moedas >= roundi(e.n * ajustes.itens()[e.item].venda * 1.7), "a cidade paga bem")
	_certo(v.cartas.any(func(c: Dictionary) -> bool: return c.de == "cidade" and c.qual == "cidade_1" and not c.brinde.is_empty()), "e agradece a primeira por carta")
	var outra := _mundo()
	outra.vila.de_dados(JSON.parse_string(JSON.stringify(v.para_dados())))
	_certo(outra.vila.cartas.size() == v.cartas.size() and outra.vila._entregues == 1, "que continua la depois de voltar")
	# grande de verdade, sempre possivel, e as vezes do que a vila faz
	m = _vila(TODOS, 4)
	m.economia.terra = 36
	var da_vila := 0
	var vale := []
	for i in 168:
		_virar(m)
		for x in m.vila.encomendas:
			if x.ate != m.relogio.dia + 3:
				continue
			vale.append(x.n * ajustes.itens()[x.item].venda)
			_certo(x.prazo in range(5, 8) and x.n >= 1, "prazo: %s" % x)
			if not _possivel(m, x.item, [], 0):
				_certo(false, "encomenda impossivel: %s" % x)
				return
			if ajustes.itens()[x.item].grupo == "vila":
				da_vila += 1
				_certo(x.n <= m.economia.total(x.item) or x.n <= x.prazo * Vila.rende(4, false), "a vila nao faz tantos: %s" % x)
	vale.sort()
	print("       %d encomendas em tres anos, %d de coisa da vila, valendo de %d a %d" % [vale.size(), da_vila, vale[0], vale[-1]])
	_certo(vale.size() > 60 and da_vila > 10, "encomendas")
	# com a prateleira cheia de palha, a cidade ouve falar da palha. Mas a roca continua sendo quase tudo
	m = _vila(TODOS, 4)
	m.economia.terra = 36
	var quis := {}
	for i in 168:
		m.economia.mochila.merge({"palha": 90, "selo": 90, "cupom": 90}, true)
		m.vila.encomendas.clear()
		_virar(m)
		for x in m.vila.encomendas:
			quis[x.item] = quis.get(x.item, 0) + 1
			_certo(x.item != "palha" or x.n in range(5, 16), "leva demais: %s" % x)
	var tudo := 0
	for id: String in quis:
		tudo += quis[id]
	_certo(quis.get("palha", 0) >= tudo / 10 and quis.get("palha", 0) <= tudo / 2 and not quis.has("selo") and not quis.has("cupom"), "%d de palha em %d" % [quis.get("palha", 0), tudo])


## Um precisa do que o outro faz: a tabela fecha, e o pedido diz de quem e.
func teste_um_precisa_do_outro() -> void:
	var querem := {}
	for m in ajustes.moradores:
		_certo(Pedidos.PRECISA.has(m.id) and Pedidos.PRECISA[m.id].size() >= 3, "%s nao precisa de ninguem" % m.id)
		for id: String in Pedidos.PRECISA[m.id]:
			var i := ajustes.itens()[id]
			_certo(i.grupo == "vila" and i.de != m.id and not m.nao_curte.has(id), "%s nao pediria %s" % [m.id, id])
			querem[id] = true
	var fazem := ajustes.moradores.filter(func(m: Morador) -> bool: return m.especie == "") # ovo, leite e la, todo mundo pede como comida
	_igual(querem.size(), fazem.size(), "todo produto tem quem precise")
	var m := _vila(["arara", "preguica"], 2)
	m.economia.mochila.palha = 30
	var p := {}
	for i in 60:
		m.vila.pedidos.clear()
		_virar(m)
		for x in m.vila.pedidos:
			if x.de == "arara" and x.item == "palha":
				p = x.duplicate()
				break
		if not p.is_empty():
			break
	_certo(p.get("n", 0) in range(4, 7), "com 30 guardadas, a Aurora pede mais que uma: %s" % p)
	_certo("da Mel" in m.vila._trocas_do_pedido(p).item, "e diz de quem e: %s" % m.vila._trocas_do_pedido(p))
	_igual(m.vila._trocas_do_pedido({item = "pao", n = 2, moedas = 1}).item, "pães da Capivara", "este ja diz")
	_igual(m.vila._trocas_do_pedido({item = "milho", n = 2, moedas = 1}).item, "milhos", "da roca, sem dono")
	m = _vila(["arara"], 2)                     # sem a Mel na vila, ninguem fala em palha
	for i in 60:
		m.economia.mochila.palha = 30
		m.vila.pedidos.clear()
		_virar(m)
		_certo(m.vila.pedidos.all(func(x: Dictionary) -> bool: return ajustes.itens()[x.item].grupo != "vila"), "pediu de quem nao chegou")


## Quem ja encheu a prateleira ajuda quem esta em falta. Gastou, volta a fazer.
func teste_quem_tem_bastante_ajuda() -> void:
	var m := _vila(["arara", "preguica"], 5)    # linha e palha: um precisa do outro
	var v := m.vila
	var fez := func() -> Dictionary:
		v.banca.clear()
		m.economia.mochila.repolho = 9
		v.por_na_mesa("repolho", 9 - v.porcoes_na_mesa())
		var r := {}
		for x: Dictionary in _virar(m).fizeram:
			r[x.de] = [x.n, x.ajudou]
		return r
	v.estado.arara.jejum = 0
	var normal: Dictionary = fez.call()
	_igual([normal.arara, normal.preguica], [[3, ""], [4, ""]], "cada um no seu")
	m.economia.mochila.palha = Vila.BASTANTE
	_igual(fez.call(), {"arara": [4, ""], "preguica": [1, "arara"]}, "a Mel deixa uma e ajuda a Aurora")
	_igual(v.banca, {"linha": 4, "palha": 1}, "e a banca mostra")
	m.economia.mochila.palha = Vila.BASTANTE * 2
	_igual(fez.call(), {"arara": [4, ""], "preguica": [0, "arara"]}, "com o dobro, so ajuda")
	_igual(v.banca, {"linha": 4}, "sem item de zero na banca")
	m.economia.mochila.linha = Vila.BASTANTE
	_igual(fez.call(), {"arara": [1, ""], "preguica": [0, ""]}, "os dois cheios: ninguem para ajudar")
	m.economia.mochila.palha = 3
	_igual(fez.call().preguica, [5, ""], "gastou a palha, ela volta ao tear, e agora a Aurora e quem ajuda")
	m = _vila(["capivara", "angola"], 5)        # so a Capitu usa a linha; pao e selo nao se cruzam
	m.economia.mochila.merge({"pao": 60, "repolho": 9}, true)
	m.vila.por_na_mesa("repolho", 9)
	_certo(_virar(m).fizeram.all(func(x: Dictionary) -> bool: return x.ajudou == ""), "so ajuda quem tem o que fazer junto")
	_certo(not v.aceitar(7) and not v.entregar_encomenda(-1), "fora da lista")


# ------------------------------------------------------------------ loja, feira e festa
func teste_loja() -> void:
	var m := _vila(TODOS.slice(0, TODOS.find("quati")), 1)
	_virar(m)
	_igual(m.vila.loja.size(), 0, "sem o Quati nao tem loja")
	m = _vila(TODOS.slice(0, TODOS.find("quati") + 1), 1)
	var v := m.vila
	var ids := {}
	var feira := 0
	var comum := 0
	for i in 112:
		_virar(m)
		_certo(v.loja.size() >= 3, "loja quase vazia no dia %d" % m.relogio.dia)
		var hoje := {}
		for o in v.loja:
			_certo(not hoje.has(o.tipo + o.id) and o.moedas > 0 and o.cupons >= 0 and o.resta > 0, "oferta ruim: %s" % o)
			hoje[o.tipo + o.id] = true
			ids[o.tipo + o.id] = true
			if o.tipo == "roupa":
				_certo(not m.aparencia.tem(o.id), "vende roupa que a pessoa ja tem")
		if Calendario.feira(m.relogio.dia):
			feira = maxi(feira, v.loja.size())
		else:
			comum = maxi(comum, v.loja.size())
	_certo(feira > comum and ids.size() > 60, "a feira tem mais, e a loja varia: %d, %d, %d" % [feira, comum, ids.size()])
	# comprar de cada tipo
	var tipos := {}
	for i in 60:
		_virar(m)
		for k in v.loja.size():
			var o := v.loja[k]
			if tipos.has(o.tipo) or o.cupons == 0 and o.tipo != "semente":
				continue
			tipos[o.tipo] = true
			m.economia.moedas = o.moedas - 1
			m.economia.mochila.cupom = o.cupons
			_certo(not v.comprar(k), "sem moeda")
			m.economia.moedas = o.moedas
			if o.cupons > 0:
				m.economia.mochila.cupom = o.cupons - 1
				_certo(not v.comprar(k), "sem cupom")
				m.economia.mochila.cupom = o.cupons
			var antes: int = m.economia.pecas.get(o.id, 0) + m.economia.sementes.get(o.id, 0) + int(m.aparencia.tem(o.id))
			var resta: int = o.resta
			_certo(v.comprar(k) and m.economia.moedas == 0 and m.economia.mochila.cupom == 0 and v.loja[k].resta == resta - 1, "comprou %s" % o)
			_certo(m.economia.pecas.get(o.id, 0) + m.economia.sementes.get(o.id, 0) + int(m.aparencia.tem(o.id)) > antes, "e recebeu %s" % o)
	_igual(tipos.size(), 3, "os tres tipos")
	_certo(not v.comprar(-1) and not v.comprar(99), "fora da lista")


func teste_feira() -> void:
	var m := _vila(["capivara", "quati"], 1, 19)     # vira para o dia 20, sabado
	var v := m.vila
	m.economia.mochila.broa = 30
	_certo(not v.vender_na_feira("broa", 1), "sexta nao tem feira")
	_virar(m)
	var moedas := m.economia.moedas
	_certo(v.vender_na_feira("broa", 4) and m.economia.moedas == moedas + 4 * 105, "metade a mais")
	_certo(v.vender_na_feira("broa", 99) and m.economia.mochila.broa == 20 and v.cabe_na_feira() == 0 and not v.vender_na_feira("broa", 1), "dez por feira")
	_certo(not v.vender_na_feira("raspa", 1) and not v.vender_na_feira("banana", 1), "o que ninguem compra")
	var o := _copia(m)
	_certo(o.vila.cabe_na_feira() == 0, "sair e voltar nao abre outra feira")
	_igual(m.contas.ganhou, 15 * 70, "entra na conta do que ganhou")


func teste_festas() -> void:
	for f: Dictionary in Ajustes.calendario().festas:
		var dia := int(f.estacao) * 14 + 14
		var m := _vila(TODOS.slice(0, 4), 2, dia - 3)
		var v := m.vila
		_igual(v.proxima_festa().id, f.id, "a proxima")
		_virar(m)
		_certo(v.cartas.any(func(c: Dictionary) -> bool: return c.qual == "festa_" + f.id), "convite dois dias antes")
		_virar(m)
		_certo(v.festa.is_empty() and v.serve_na_festa("milho") == 0 and not v.entregar_na_festa("milho", 1), "na vespera nao")
		v.estado.tatu.pontos = Vila.PONTOS[3]
		v.niveis.tatu = 3
		var r := _virar(m)
		_igual([r.festa, v.festa.porcoes, v.festa.meta], [f.id, 1, int(f.pede.porcoes)], "o amigo de nivel 3 trouxe um prato")
		_certo(r.pediram.is_empty(), "ninguem trabalha")
		for p: String in ["manha", "trabalho", "praca", "passeio", "casa"]:
			m.relogio.passos = int(m.relogio.duracao_dia * {"manha": 0.1, "trabalho": 0.3, "praca": 0.6, "passeio": 0.8, "casa": 0.95}[p])
			for id in v.presentes():
				_igual(v.onde(id).lugar, &"praca", "%s na festa, de %s" % [id, p])
		_igual(v.conversar("tatu").evento, "festa", "so se fala nisso")
		var itens: Array = f.pede.get("itens", []) if f.pede.has("itens") else ajustes.itens().keys().filter(func(x: String) -> bool: return ajustes.itens()[x].grupo == f.pede.grupo and (ajustes.itens()[x].porcoes > 0 or f.pede.grupo != "feito"))
		_certo(not v.entregar_na_festa("raspa", 1) and not v.entregar_na_festa("banana", 1), "nao serve")
		var pontos: int = v.estado.capivara.pontos
		var k := 0
		while not v.festa.venceu and k < 100:
			var x: String = itens[k % itens.size()]
			m.economia.mochila[x] = 3
			_certo(v.entregar_na_festa(x, 1), "levou %s" % x)
			k += 1
		_certo(v.festa.venceu and v.festa.porcoes < v.festa.meta + 4 and m.economia.pecas[f.premio.construcao] == 1 and v.album.festas == {f.id: 1}, "ganhou o premio de %s" % f.id)
		for x: String in f.premio.item:
			_certo(m.economia.mochila[x] >= int(f.premio.item[x]), "e o resto do premio")
		_igual(v.estado.capivara.pontos, pontos + 3, "todo mundo gostou")
		m.economia.mochila[itens[0]] = 5
		_certo(not v.entregar_na_festa(itens[0], 1), "festa cheia nao leva mais")
		v.mesa = {"repolho": 2}
		_virar(m)
		_certo(v.estado.values().all(func(e: Dictionary) -> bool: return e.comeu and e.amou) and v.mesa == {"repolho": 2}, "dormiram de barriga cheia, sem gastar a mesa")
		_certo(v.festa.is_empty(), "acabou")


func teste_a_mesa_da_festa_e_de_comer() -> void:
	var m := _mundo()
	_igual(["tecido", "oleo", "farinha", "fuba", "broa", "queijo", "chips"].map(func(x: String) -> bool: return m.vila.serve_na_festa(x, "colheita") > 0), [false, false, false, false, true, true, true], "na Festa da Colheita so entra prato")
	_certo(m.vila.serve_na_festa("fuba", "junina") > 0 and m.vila.serve_na_festa("tomate", "flores") > 0, "o que a festa pede pelo nome vale")


## A Onca ve a poeira dois dias antes e deixa cerca, uma vez por ataque. O Tamandua conta so o que regou.
func teste_a_vespera_da_onca() -> void:
	var m := _vila(["onca", "tamandua"], 3, 36)
	m.com_ataques = true
	m.cultivos.abrir(Vector2i(16, 12))
	m.cultivos.plantar(Vector2i(16, 12), "milho")
	m.cultivos.abrir(Vector2i(17, 12))
	m.cultivos.plantar(Vector2i(17, 12), "milho")
	var veio := []
	for i in 14:
		var antes: int = m.economia.pecas.cerca
		m.dormir()
		m.cultivos.canteiros.values().map(func(c: Variant) -> void: c.idade = 0)
		if m.economia.pecas.cerca != antes:
			_igual([m.sinal().quando, m.economia.pecas.cerca - antes], ["depois", 12], "no dia em que ela ve")
			veio.append(m.relogio.dia)
	_igual(veio, [1, 2].map(func(x: int) -> int: return Ataque.dia_do(m.semente, 5 + x) - 2).filter(func(d: int) -> bool: return d in range(37, 51)), "uma vez por ataque")
	_certo(veio.size() >= 1, "veio")


# ------------------------------------------------------------------ o que cada um faz
func teste_oficios() -> void:
	var m := _vila(TODOS, 1, 13)                # vira para o dia 14, domingo de festa
	var v := m.vila
	for i in 3:
		m.obras.por("moinho", Vector2i(i * 3, 16), Vector2i(2, 2)).rachada = true
	m.economia.mochila.repolho = 40
	v.por_na_mesa("repolho", 12)
	var ajuda := {}
	for a: Dictionary in _virar(m).ajudas:
		ajuda[a.de] = a
	_certo(ajuda.tatu.tipo == &"consertar" and ajuda.tatu.q == Vector2i(0, 16), "o Tatu escolhe uma: %s" % ajuda.tatu)
	_igual([ajuda.tamandua.n, ajuda.onca.dias, v.antecedencia()], [3, 2, 2], "regar tres, avisar dois dias antes")
	_igual([1, 2, 3, 4, 5].map(func(n: int) -> int: return _vila(["onca"], n).vila._oficios()[0].cercas), [6, 6, 12, 12, 18], "quanto mais amiga, mais cerca a Onca traz")
	_certo(ajuda.sapo.tipo == &"cancao" and v.dia_de_cancao(), "na festa o Sapo toca")
	_certo(ajuda.quati.item == "repolho" and ajuda.quati.n == 3 and ajuda.quati.moedas == 36 and m.economia.mochila.repolho == 25, "o Quati vende o que sobra: %s" % ajuda.quati)
	var terra := m.economia.terra
	ajuda.clear()
	v.quati_vende = false
	v.por_na_mesa("repolho", 12)
	m.economia.mochila.repolho = 40
	for a: Dictionary in _virar(m).ajudas:      # segunda
		ajuda[a.de] = a
	_certo(not ajuda.has("quati") and m.economia.mochila.repolho == 40, "a pessoa pediu para nao vender")
	_certo(m.economia.terra == terra + 1 and Economia.soma(m.economia.sementes) == 6 + 3, "o Lobo trouxe semente e terra: %s" % ajuda.lobo)
	_certo(not v.dia_de_cancao(), "a cancao e de um dia so")
	# sem ninguem, nada disso
	m = _vila(["capivara"], 5)
	_certo(_virar(m).ajudas.is_empty() and m.vila.antecedencia() == 1, "so quem mora aqui ajuda")


func teste_usar() -> void:
	var m := _vila(["capivara", "jabuti", "lobo"], 1)
	var v := m.vila
	m.economia.mochila.merge({"cancao": 3, "historia": 40, "mapinha": 3, "tinta": 1}, true)
	_certo(v.usar("cancao").has("cancao") and v.usar("cancao").is_empty() and m.economia.mochila.cancao == 2, "uma cancao por dia")
	_certo(v.usar("tinta").is_empty() and v.usar("banana").is_empty() and v.usar("selo").is_empty(), "o que nao se usa assim")
	var pontos: int = v.estado.capivara.pontos
	var segredos := []
	for i in 14:
		var r := v.usar("historia")
		_igual(r.get("historia"), i + 1, "historia")
		_certo(r.titulo != "" and not r.texto.is_empty(), "o caso contado")
		if r.segredo > 0:
			segredos.append([i + 1, r.segredo])
			_certo(r.segredo_titulo != "" and not r.segredo_texto.is_empty() and not r.premio.is_empty(), "o segredo e o premio")
		_certo(v.usar("historia").is_empty(), "uma roda por dia")
		_virar(m)
	_igual(segredos, [[3, 1], [6, 2], [9, 3], [12, 4]], "um segredo a cada tres")
	_igual([v.album.historias, v.progresso().historias, v.progresso().segredos], [14, [12, 12], [4, 4]], "o album enche, e a roda continua")
	_igual(["album_historias", "album_segredos"].map(func(q: String) -> int: return v.cartas.filter(func(c: Dictionary) -> bool: return c.qual == q).size()), [1, 1], "uma carta por pagina completa")
	_certo(v.estado.capivara.pontos == pontos + 14, "cada roda e um de amizade para todos")
	var achou := {}
	for i in 60:
		m.economia.mochila.mapinha = 1
		var r := v.usar("mapinha")
		_certo(r.moedas > 0 or not r.itens.is_empty() or not r.sementes.is_empty(), "sempre acha alguma coisa")
		achou[str(r.itens.keys() + r.sementes.keys())] = true
		_virar(m)
	_certo(achou.size() >= 5, "acha coisas diferentes: %s" % [achou.keys()])


func teste_depois_do_ataque() -> void:
	var m := _vila(["capivara", "tatu", "angola", "tamandua", "quati", "arara", "tucano", "sapo"], 1)
	var v := m.vila
	for i in 5:
		m.obras.por("moinho", Vector2i(i * 3, 16), Vector2i(2, 2)).rachada = true
	var pontos: int = v.estado.arara.pontos
	var r := _virar(m)
	var a := v.depois_do_ataque({dia = 20, plantas = 5, maquinas = 5, cercas = 2, enfeites = 1})
	var onde := {}
	for x: Dictionary in r.ajudas + a.ajudas:
		if x.tipo == &"consertar":
			_certo(not onde.has(x.q) and m.obras.feitas[x.q].rachada, "dois na mesma maquina")
			onde[x.q] = x.de
	_igual(onde.size(), 5, "o Tatu pega uma, e mais uma para cada dois vizinhos")
	_igual(Economia.soma(m.economia.sementes), 6 + 5, "uma semente para cada planta comida")
	_certo(a.agradece != "" and v.visita.de == a.agradece and v.estado.arara.pontos == pontos + 1, "agradecem: %s" % a)
	_igual(v.onde(onde.values()[1]).get("alvo"), onde.keys()[1], "de manha esta la consertando")
	_igual(v.conversar("tatu").evento, "depois_do_ataque", "so se fala nisso")
	_certo(v.depois_do_ataque({plantas = 5}).ajudas.is_empty() and Economia.soma(m.economia.sementes) == 11, "uma vez por manha")
	_certo(_mundo().vila.depois_do_ataque({plantas = 3}).ajudas.is_empty() and _vila(["onca"]).vila.depois_do_ataque({}).agradece == "", "sem vizinho ou sem ataque")
	r = _vila(["onca", "tatu"]).vila.depois_do_ataque({plantas = 0, maquinas = 0})
	_certo(r.ajudas.is_empty() and r.agradece != "", "nada estragou: so agradecem")


# ------------------------------------------------------------------ rotina
func teste_rotina() -> void:
	var m := _vila(TODOS, 2, 7 * 8)
	var v := m.vila
	var jeitos := {}                            # id + hora -> o que ja fez
	var iguais := 0
	var ontem := ""
	var conversas := 0
	for i in 56:
		_virar(m)
		var hoje := ""
		for h in 5:
			m.relogio.passos = int(m.relogio.duracao_dia * [0.1, 0.3, 0.6, 0.8, 0.95][h])
			for id: String in TODOS:
				var o := v.onde(id)
				_certo(o.lugar in [&"casa", &"oficio", &"praca", &"passeio", &"dentro", &"portao"] and Rotina.GESTO.has(o.fazendo), "lugar ou gesto que a tela nao conhece: %s" % o)
				if o.has("com"):
					conversas += 1
					_certo(v.onde(o.com).get("com") == id and v.onde(o.com).lugar == o.lugar, "conversa de um so: %s" % o)
				jeitos.get_or_add(id + str(h), {})[str(o.lugar) + str(o.fazendo)] = true
				hoje += str(o)
			var guardado := v.onde("tatu")
			v._hora_da_rotina = []
			_igual(v.onde("tatu"), guardado, "a mesma hora da a mesma resposta")
		iguais += int(hoje == ontem)
		ontem = hoje
		m.relogio.passos = m.relogio.duracao_dia + m.relogio.duracao_noite - 5
		_certo(TODOS.all(func(id: String) -> bool: return v.onde(id).lugar == &"dentro"), "de madrugada todos dormem")
	_igual(iguais, 0, "nenhum dia igual ao anterior")
	_certo(conversas > 300, "os vizinhos conversam entre eles: %d" % conversas)
	for id: String in TODOS:
		_certo(jeitos[id + "0"].size() >= 5 and jeitos[id + "2"].size() >= 4 and jeitos[id + "3"].size() >= 4, "%s faz sempre a mesma coisa: %s" % [id, jeitos[id + "2"]])


func teste_rotina_do_ataque() -> void:
	var m := _vila(TODOS.slice(0, -1), 2, 23)
	var v := m.vila
	v.esperando = "lobo"
	v.saber_do_ataque({quando = "hoje"})
	_igual(v.ataque_em, 0, "hoje a noite")
	for passo: int in [int(m.relogio.duracao_dia * 0.9), m.relogio.duracao_dia, m.relogio.duracao_dia + m.relogio.duracao_noite - 1]:
		m.relogio.passos = passo
		for id: String in TODOS:
			_igual(v.onde(id), {lugar = &"dentro", fazendo = &"esconder"}, "%s ficou na rua no passo %d" % [id, passo])
	m.relogio.passos = int(m.relogio.duracao_dia * 0.8)
	_igual([v.onde("tatu").fazendo, v.onde("onca").fazendo], [&"guardar", &"vigiar"], "a tarde ja se preparam")
	v.saber_do_ataque({quando = "amanha"})
	_igual(v.ataque_em, 1, "amanha")
	v.saber_do_ataque({})
	_igual(v.ataque_em, -1, "noite tranquila")
	m.obras.tirar(v.casa_de("tatu"))
	_igual(v.onde("tatu").lugar, &"portao", "guardaram a casa dele: espera, sem ir embora")
	_virar(m)
	_igual(m.economia.pecas.casa_tatu, 1, "e a casa volta para a mao")


# ------------------------------------------------------------------ todo dia tem alguem
## Tres anos, com quem joga tudo, com quem so poe as casas, e com quem nao faz nada.
func teste_sempre_ha_novidade() -> void:
	for jeito in 3:
		var m := _mundo(100 + jeito)
		var viz := Vizinhanca.new(m)
		var tipos := {}
		var sem := 0
		var iguais := 0
		var ontem := &""
		for i in 168:
			var n := m.vila.novidade_do_dia()
			if n.is_empty():
				sem += 1
			else:
				tipos[n.tipo] = tipos.get(n.tipo, 0) + 1
				iguais = iguais + 1 if n.tipo == ontem else 0
				ontem = n.tipo
			if jeito == 0:
				_roca(m, viz)
				viz.dia()
			elif jeito == 1 and m.vila.esperando != "":
				viz._por("casa_" + m.vila.esperando)
			_virar(m)
		_igual(sem, 0, "jeito %d: dias sem nada de novo" % jeito)
		print("       jeito %d: %s, %d vizinhos" % [jeito, tipos, m.vila.estado.size()])


# ------------------------------------------------------------------ o que a amizade libera
## Cada um dos doze libera ao menos duas coisas ao longo dos niveis, e a sua roupa no nivel 5.
func teste_todo_vizinho_libera() -> void:
	var m := _mundo(1)
	var donos := {}
	for mo in ajustes.moradores:
		var tudo: Array = []
		for n in range(1, Vila.PONTOS.size()):
			_certo(mo.id not in SEM_ROUPA or not m.vila.libera(mo.id, n).is_empty(), "%s nivel %d nao libera nada" % [mo.id, n])
			for x: Dictionary in m.vila.libera(mo.id, n):
				_certo(x.nome != "" and x.id != "", "%s nivel %d: coisa sem nome" % [mo.id, n])
				tudo.append(x)
		_certo(tudo.size() >= 2, "%s libera so %d" % [mo.id, tudo.size()])
		if mo.id in SEM_ROUPA:
			continue
		var no_5 := m.vila.libera(mo.id, 5).filter(func(x: Dictionary) -> bool: return x.tipo == "roupa")
		_igual(no_5.size(), 1, "%s: roupa do nivel 5" % mo.id)
		if not no_5.is_empty():
			donos[no_5[0].id] = mo.id
	_igual(donos.size(), 12, "uma roupa diferente para cada um")


## Nenhuma roupa pede coisa que nao existe, nem o que so um vizinho que ainda nem chegou sabe fazer.
func teste_roupa_possivel() -> void:
	var chega := {}
	var faz := {}
	for mo in ajustes.moradores:
		chega[mo.id] = ajustes.moradores.find(mo)
		faz[mo.produz] = mo.id
	for r in ajustes.roupas:
		if r.comeca:
			continue
		_certo(r.preco > 0 and not r.custa.is_empty(), "%s de graca" % r.id)
		# quem costura e a Aurora: ate la, e ate o dono da roupa chegar, quem mais ja mora aqui
		var ate: int = maxi(chega.arara, chega.get(r.morador, 0))
		for i: String in r.custa:
			_certo(ajustes.itens().has(i), "%s pede %s, que nao existe" % [r.id, i])
			_certo(int(r.custa[i]) > 0 and int(r.custa[i]) <= 12, "%s pede %d de %s" % [r.id, r.custa[i], i])
			if faz.has(i):
				_certo(chega[faz[i]] <= ate, "%s pede %s antes de %s chegar" % [r.id, i, faz[i]])
			else:
				_certo(ajustes.cultivo(i) != null or ajustes.receitas.any(func(x: Receita) -> bool: return x.sai == i), "%s pede %s, que ninguem faz" % [r.id, i])


# ------------------------------------------------------------------ equilibrio
## Quanto cada vizinho devolve por porcao, e se ha uso para o que ele faz.
func teste_equilibrio() -> void:
	var procura := {}
	for lista: Array in [ajustes.construcoes.map(func(c: Construcao) -> Dictionary: return c.custa), ajustes.roupas.map(func(r: Roupa) -> Dictionary: return r.custa),
			ajustes.pesquisas.map(func(p: Pesquisa) -> Dictionary: return p.custo), Ajustes.terras().map(func(t: Dictionary) -> Dictionary: return t.get("custa", {}))]:
		for custa: Dictionary in lista:
			for id: String in custa:
				procura[id] = procura.get(id, 0) + int(custa[id])
	# o que se gasta sempre, e nao so uma vez: por estacao, jogando normal
	var sempre := {"pao": "mesa (2 porcoes cada)", "selo": "encomendas", "cupom": "loja", "tinta": "pintar", "cancao": "um dia das familias em dobro", "apito": "ataques",
		"historia": "roda de historia, 1 por dia", "mapinha": "busca, 1 por dia"}
	var barato := INF
	for id in ajustes.itens():
		var i := ajustes.itens()[id]
		if i.porcoes > 0 and i.grupo != "vila":
			barato = minf(barato, float(i.venda) / i.porcoes)
	print("       porcao mais barata: %.0f moedas" % barato)
	for mo in ajustes.moradores:
		var x := ajustes.itens()[mo.produz]
		var ama := INF                          # a porcao mais barata do que ele ama
		for id: String in mo.ama:
			var i := ajustes.itens()[id]
			if i.porcoes > 0:
				ama = minf(ama, float(i.venda) / i.porcoes)
		var volta := range(1, 6).map(func(n: int) -> String: return "%.1f/%.1f" % [Vila.rende(n, false) * x.venda / barato, Vila.rende(n, true) * x.venda / ama])
		print("       %-9s %-9s vale %2d, amada custa %2.0f; devolve por nivel (barata/amada) %s; tabelas pedem %2d; sempre: %s" % [mo.id, x.id, x.venda, ama, volta, procura.get(x.id, 0), sempre.get(x.id, "-")])
		_certo(x.venda >= barato, "%s come mais do que produz ja no nivel 1" % mo.id)
		_certo(Vila.rende(5, true) * x.venda >= ama, "%s nunca paga a comida que ama" % mo.id)
		var receitas := ajustes.receitas.any(func(r: Receita) -> bool: return r.entra.has(x.id))
		_certo(procura.get(x.id, 0) >= 12 or sempre.has(x.id) or receitas, "%s quase nao serve para nada: %d" % [x.id, procura.get(x.id, 0)])


## A Festa Junina so com o que se planta no inverno e o que se cria: bolsa vazia no primeiro dia, uma fazenda media, a Capitu, a Filo e a Mimosa, nivel 2.
func teste_junina_so_no_inverno() -> void:
	for ano in [1, 2, 5]:
		var m := _vila(["capivara", "galinha", "vaca"], 2, (ano - 1) * Calendario.ANO + Calendario.ESTACAO * 3)
		m.economia.terra = 24
		var maquinas := ["moinho", "forno", "granja", "leiteria", "queijeira"]
		for i in maquinas.size():
			m.obras.por(maquinas[i], Vector2i(i * 3, 16), Vector2i(2, 2))
		_igual(Calendario.dia_da_estacao(m.relogio.dia + 1), 1, "vespera do inverno")
		while m.vila.festa.is_empty():
			_virar(m)
		var falta: int = m.vila.festa.meta - m.vila.festa.porcoes
		var jeitos := {}
		for id: String in ["milho", "fuba", "broa", "doce_batata", "bolo", "bolo_cenoura", "pao_de_queijo"]:
			_certo(m.vila.serve_na_festa(id, "junina") > 0, "%s nao serve" % id)
			var e: Vector3i = m.vila._pedidos.esforco(id, ceili(float(falta) / m.vila.serve_na_festa(id, "junina")), Calendario.INVERNO, m.vila.niveis) # x canteiros, y dias, z segundos
			if e != Pedidos.NAO_DA:
				jeitos[id] = e
		_igual(jeitos.keys(), ["bolo", "bolo_cenoura", "pao_de_queijo"], "o que o inverno da")
		var b: Vector3i = jeitos.bolo_cenoura
		print("       junina do ano %d, %d porcoes: %s" % [ano, falta, jeitos])
		_certo(b.x <= 24 * 3 and b.z <= 10 * ajustes.dia, "so de bolo de cenoura cabe em 24 canteiros e dez dias: %s" % b)


# ------------------------------------------------------------------ um ano, tres anos
## Uma fazenda de mentira, que cresce no ritmo de uma pessoa: colhe o da estacao, faz o que as maquinas e as receitas permitem, vende o excesso.
func _roca(m: Mundo, viz: Vizinhanca) -> void:
	var dia := m.relogio.dia
	m.economia.terra = maxi(m.economia.terra, mini(36, 12 + dia / 7 * 6))
	if dia >= 12 and not m.terras.vivas.has("sul"): # dezesseis casas nao cabem na terra de nascenca
		m.terras.vivas["sul"] = true
		viz.centro = Vector2i(10, 26)
	var maquinas := {"moinho": 3, "forno": 5, "tacho": 12, "queijeira": 26, "tear": 36}
	var i := 0
	for id: String in maquinas:
		if dia >= maquinas[id] and m.obras.todas(id).is_empty():
			m.obras.por(id, Vector2i(11 + i % 4 * 4, 8 + i / 4 * 5), Vector2i.ONE * ajustes.construcao(id).lado)
		i += 1
	for e: String in Ajustes.familias():        # aqui o relogio nao anda: o que a familia fez no dia entra de uma vez
		if not m.obras.todas(Ajustes.familias()[e].trabalho).is_empty():
			m.economia.mochila[Ajustes.familias()[e].faz] += m.vila.por_dia(e)
	var f := m.vila.proxima_festa()
	var receitas := ajustes.receitas.duplicate()
	var quer := {}
	viz.guardar.clear()
	if f.faltam < 6:                            # nos dias antes da festa, a pessoa planta e faz so o que ela pede
		for vez in 5:
			for r: Receita in receitas:
				if m.vila.serve_na_festa(r.sai, f.id) > 0 or quer.has(r.sai):
					quer[r.sai] = true
					quer.merge(r.entra)
		receitas = receitas.filter(func(r: Receita) -> bool: return quer.has(r.sai))
		for id: String in quer:                 # e nao da de presente
			viz.guardar[id] = 99
	for c in ajustes.cultivos:
		if c.estacao == Calendario.estacao(dia):
			m.economia.mochila[c.id] += maxi(1, m.economia.terra * (12 if quer.has(c.id) else 6) / 10 / 3 / c.dias)
			m.fato.emit(&"colheu", {cultivo = c.id})
	for r: Receita in receitas:
		if m.obras.todas(r.maquina).is_empty() or not Pedidos.sabe(r, m.vila.niveis):
			continue
		for vez in 2:
			if r.entra.keys().all(func(x: String) -> bool: return m.economia.total(x) >= r.entra[x]) and m.economia.total(r.sai) < 10:
				for x in r.entra:
					m.economia.gastar(x, r.entra[x])
				m.economia.mochila[r.sai] += r.quantos_sai
				m.fato.emit(&"produziu", {item = r.sai})
	for id in m.economia.mochila:
		if ajustes.itens()[id].grupo != "vila":
			m.vender(id, m.economia.total(id) - 14)


func teste_um_ano() -> void:
	for semente in 4:
		var m := _mundo(semente)
		var viz := Vizinhanca.new(m)
		var chegou := []
		var avisou := {}
		m.vila.fato.connect(func(n: StringName, d: Dictionary) -> void:
			if n == &"chegou": chegou.append(d.morador + " " + str(m.relogio.dia)))
		var tempo := 0.0
		for i in 56:
			_roca(m, viz)
			viz.dia()
			tempo = maxf(tempo, viz.segundos)
			_virar(m)
			for c in m.vila.cartas:
				if c.qual == "chegando":
					avisou[c.de] = c.dia
			if m.vila.esperando != "" and avisou.has(m.vila.esperando):
				_certo(avisou[m.vila.esperando] < m.relogio.dia, "avisou depois de chegar")
		var niveis := m.vila.niveis.values()
		if semente == 0:
			print("       chegaram: %s" % ", ".join(chegou))
		print("       ano 1, semente %d: niveis %s, %s, %d moedas, o dia social mais longo levou %d s" % [semente, niveis, viz.conta, m.economia.moedas, tempo])
		_igual(m.vila.estado.size(), TODOS.size(), "os dezesseis chegaram")
		_certo(avisou.size() >= 9, "quase todos escrevem na vespera: %s" % [avisou])
		_certo(niveis.filter(func(n: int) -> bool: return n > 3).size() >= 6, "metade passou do nivel 3: %s" % [niveis])
		var antigos := m.vila.estado.keys().filter(func(id: String) -> bool: return m.vila.estado[id].chegou <= 42) # o Ruda chega na ultima semana
		_certo(antigos.all(func(id: String) -> bool: return m.vila.nivel(id) >= 3) and niveis.count(5) in range(1, 5), "todos entre 3 e 5, e no maximo quatro no 5: %s" % [niveis])
		_certo(m.vila.album.festas.size() >= 3, "festas: %s" % m.vila.album.festas)
	# quem da atencao so a um terco dos vizinhos por dia
	for semente in [9, 2, 4]:
		var o := _mundo(semente)
		var viz := Vizinhanca.new(o)
		viz.atencao = 0.33
		for ano in (3 if semente == 9 else 1):
			for i in 56:
				_roca(o, viz)
				viz.dia()
				_virar(o)
			if ano == 0:
				_certo(o.vila.estado.has("lobo") and o.vila.estado.lobo.chegou <= 56, "o Ruda chega no primeiro ano: %s" % [o.vila.estado.keys()])
			print("       com um terco da atencao, semente %d, fim do ano %d: niveis %s, %s" % [semente, ano + 1, o.vila.niveis.values(), viz.conta])


func teste_tres_anos() -> void:
	var m := _mundo(3)
	var viz := Vizinhanca.new(m)
	viz.cofre = 60
	var repetidas := 0
	var festas := []
	for i in 168:
		_roca(m, viz)
		viz.dia()
		if not m.vila.festa.is_empty():
			festas.append("%s %d/%d" % [m.vila.festa.id, m.vila.festa.porcoes, m.vila.festa.meta])
		_virar(m)
		if i % 21 == 0 and _copia(m).para_dados() != m.para_dados():
			_certo(false, "guardar e voltar mudou a vila no dia %d: %s" % [m.relogio.dia, _diferenca(m.para_dados(), _copia(m).para_dados())])
			return
		repetidas += int(m.vila.cartas.size() > Vila.CARTAS or m.vila.loja.size() > Vila.LOJA or m.vila._recentes.size() > Vila.RECENTES \
			or m.vila.estado.values().any(func(e: Dictionary) -> bool: return e.visto.size() > Falas.MEMORIA))
	print("       ano 3: %s, album %s, festas %s" % [viz.conta, m.vila.progresso(), festas])
	print("       sobrou na mochila: %s" % ", ".join(m.economia.mochila.keys().filter(func(x: String) -> bool: return ajustes.itens()[x].grupo == "vila").map(func(x: String) -> String: return "%s %d" % [x, m.economia.total(x)])))
	for mo in ajustes.moradores:
		_certo(m.economia.total(mo.produz) + m.vila.banca.get(mo.produz, 0) <= 120, "%d de %s parados" % [m.economia.total(mo.produz), mo.produz])
	print("       a vila ocupa %d bytes guardada" % JSON.stringify(m.vila.para_dados()).length())
	_igual(repetidas, 0, "lista maior andando do que guardada")
	_certo(m.vila.niveis.values().all(func(n: int) -> bool: return n == 5), "depois de tres anos, todo mundo e amigo: %s" % [m.vila.niveis])
	var p := m.vila.progresso()
	_certo(p.plantas[0] == 12 and p.vizinhos[0] == TODOS.size() and p.festas[0] == 4 and p.segredos[0] == 4, "o album quase cheio: %s" % p)


## Quem so da comida e guarda tudo, sem usar nada, tambem nao fica soterrado.
func teste_quem_nao_usa_nada() -> void:
	var m := _vila(TODOS, 5, 60)
	for i in 168:
		m.economia.mochila.queijo = 12
		m.vila.por_na_mesa("queijo", 12)
		_virar(m)
		m.vila.pegar_da_banca()
	var tem := {}
	for mo in ajustes.moradores:
		if mo.especie == "":                    # o que as familias fazem espera no lugar de trabalho
			tem[mo.produz] = m.economia.total(mo.produz)
	print("       tres anos sem usar nada: ", tem)
	_certo(tem.values().all(func(n: int) -> bool: return n >= 40 and n <= 120), "parado demais: %s" % tem)


## As dezesseis casas, os lugares de trabalho, a mesa e a banca cabem na fazenda de verdade, sem mexer na roca.
func teste_cabe_no_mapa() -> void:
	var m := Mapa.new().mundo(ajustes)
	m.com_ataques = false
	var viz := Vizinhanca.new(m)
	var tudo: Array[String] = ["mesa", "banca"]
	for x: String in TODOS:
		tudo.append("casa_" + x)
		if ajustes.morador(x).especie != "":
			tudo.append(Ajustes.familias()[ajustes.morador(x).especie].trabalho)
	for id in tudo:
		if id == "casa_vaca":                   # ate a Mimosa, dia 12, o Joao ja abriu a terra de baixo
			m.terras.vivas["sul"] = true
			viz.centro = Vector2i(10, 26)
		m.economia.pecas[id] = 1
		viz._por(id)
		_certo(not m.obras.todas(id).is_empty(), "sem lugar para %s" % id)


# ------------------------------------------------------------------ guardar, e tudo que da errado
func teste_mesma_partida_mesma_vila() -> void:
	var a := _mundo(5)
	var b := _mundo(5)
	var c := _mundo(6)
	var va := Vizinhanca.new(a)
	var vb := Vizinhanca.new(b)
	var vc := Vizinhanca.new(c)
	for i in 40:
		for x: Array in [[a, va], [b, vb], [c, vc]]:
			_roca(x[0], x[1])
			x[1].dia()
			_virar(x[0])
	_igual(a.para_dados() == b.para_dados(), true, "duas partidas iguais")
	_certo(JSON.stringify(a.vila.para_dados()) != JSON.stringify(c.vila.para_dados()), "outra semente, outra vila")
	# sair no meio do dia: a proxima fala, a loja e o proximo sorteio sao os mesmos
	b = _copia(a)
	for id: String in a.vila.presentes():
		for vez in 5:
			_igual(b.vila.conversar(id), a.vila.conversar(id), "a mesma conversa")
	for i in 5:
		_igual(str(_virar(b)), str(_virar(a)), "o mesmo dia seguinte")


## Tudo ao acaso, inclusive o que nao faz sentido. De vez em quando guarda, volta, compara, e segue na copia.
func teste_bagunca() -> void:
	var feitos := 0
	for vez in 2:
		var sorte := RandomNumberGenerator.new()
		sorte.seed = 40 + vez
		var m := _mundo(vez)
		var viz := Vizinhanca.new(m)
		var itens := ajustes.itens().keys() + ["banana", ""]
		var quem := TODOS + ["", "jaca"]
		for i in 5000:
			var v := m.vila
			var id: String = quem[sorte.randi() % quem.size()]
			var item: String = itens[sorte.randi() % itens.size()]
			var n := sorte.randi_range(-1, 5)
			var antes := {}
			for x in v.estado:
				antes[x] = v.estado[x].pontos
			match sorte.randi() % 22:
				0: v.conversar(id)
				1: v.presentear(id, item)
				2: v.entregar(n)
				3, 4: v.por_na_mesa(item, n)
				5: v.tirar_da_mesa(item, n)
				6: v.pegar_da_banca()
				7: v.aceitar(n)
				8: v.entregar_encomenda(n)
				9: v.comprar(n)
				10: v.vender_na_feira(item, n)
				11: v.abrir_carta(n)
				12: v.usar(["historia", "cancao", "mapinha", item][sorte.randi() % 4])
				13: v.entregar_na_festa(item, n)
				14: v.onde(item)
				15: v.onde(id)
				16: m.relogio.passos = sorte.randi_range(0, m.relogio.duracao_dia + m.relogio.duracao_noite - 1)
				17:
					if v.esperando != "" and sorte.randf() < 0.3: viz._por("casa_" + v.esperando)
					elif sorte.randf() < 0.05 and not m.obras.feitas.is_empty(): m.retirar(m.obras.feitas.keys()[sorte.randi() % m.obras.feitas.size()])
				18: viz._por(["mesa", "banca"][sorte.randi() % 2])
				19:
					if m.economia.mochila.has(item): m.economia.mochila[item] += 2
				20: v.depois_do_ataque({plantas = n, maquinas = n, cercas = n})
				21: _virar(m)
			feitos += 1
			var ruim := ""
			for x in antes:
				if not v.estado.has(x) or v.estado[x].pontos < antes[x]: ruim = "perdeu amizade"
				elif v.niveis[x] != Vila._nivel_de(v.estado[x].pontos): ruim = "nivel errado"
			for lista: Dictionary in [m.economia.mochila, m.economia.pecas, m.economia.sementes]:
				for x: String in lista:
					if lista[x] < 0: ruim = "%s negativo" % x
			for lista: Dictionary in [v.mesa, v.banca, v.abertas]:
				for x: String in lista:
					if lista[x] <= 0: ruim = "%s vazio na lista" % x
			for x in v.abertas:
				if v.abertas[x] >= ajustes.itens()[x].porcoes or not v.mesa.has(x): ruim = "prato aberto errado"
			if m.economia.moedas < 0 or v.pedidos.size() > 3 or v.encomendas.size() > 3 or v.cartas.size() > Vila.CARTAS: ruim = "lista ou conta impossivel"
			if ruim != "":
				_certo(false, "%s no comando %d" % [ruim, i])
				return
			if i % 200 == 0:
				var o := _copia(m)
				if o.para_dados() != m.para_dados():
					_certo(false, "guardar e voltar mudou no comando %d: %s" % [i, _diferenca(m.para_dados(), o.para_dados())])
					return
				if i % 1000 == 0:               # e a partida continua na copia
					m = o
					viz = Vizinhanca.new(m)
		_certo(m.vila.estado.size() > 5, "a vila cresceu mesmo na bagunca: %d" % m.vila.estado.size())
	_certo(feitos == 10000, "comandos")


func teste_dados_estragados() -> void:
	var m := _mundo()
	m.relogio.dia = 40
	var v := m.vila
	for d: Variant in [null, 3, "oi", [], {}, {estado = 4}, {estado = {"capivara": 1, "jaca": {}}}, {pedidos = "x", cartas = {}, loja = [1, "a", {}], festa = [], album = 3, visita = {de = "tatu"}, tarefas = [2]}]:
		v.de_dados(d)
		_certo(v.estado.is_empty() and v.pedidos.is_empty() and v.loja.is_empty() and v.festa.is_empty(), "sobrou lixo de %s" % [d])
		_igual(v.album.keys().map(func(k: Variant) -> String: return str(k)), Vila.CAMPOS + ["historias", "segredos"], "album inteiro")
	v.de_dados({semente = 1.0, estado = {"tatu": {pontos = -30, chegou = 9000, visto = [1, "a", null, 3.0], provou = {"jaca": true, "milho": true}, carta = 99}, "onca": {pontos = 1e12}}, esperando = "tatu",
		mesa = {"queijo": -3, "pizza": 2, "la": 5}, abertas = {"pizza": 99}, banca = {"pao": 2, "jaca": 4}, album = {plantas = {"milho": 3, "jaca": 1}, historias = 7, segredos = 99},
		pedidos = [{de = "tatu", item = "milho", n = 2, ate = 41, moedas = -5}, {de = "tatu", item = "milho", n = 2, ate = 41}, {de = "lobo", item = "milho", n = 2, ate = 41}, {de = "onca", item = "jaca", n = 1, ate = 41}, {de = "onca", item = "ovo", n = 0, ate = 41}],
		loja = [{tipo = "roupa", id = "jaca"}, {tipo = "semente", id = "milho", moedas = 0, resta = 99}], festa = {id = "carnaval"}, visita = {de = "tatu", item = "jaca"}, tarefas = {"tatu": "x", "jaca": [1, 2]}, ataque_em = 50, cancao = 9999})
	_certo(v.estado.keys() == ["tatu", "onca"] and v.esperando == "" and v.nivel("tatu") == 0 and v.nivel("onca") == 5, "so vizinho de verdade")
	_igual([v.estado.tatu.chegou, v.estado.tatu.visto, v.estado.tatu.provou, v.estado.tatu.carta], [40, [1, 3], {"milho": true}, 0], "o Tatu consertado")
	_igual([v.mesa, v.abertas, v.banca], [{"pizza": 2}, {"pizza": 3}, {"pao": 2}], "mesa e banca")
	_certo(v.pedidos.size() == 1 and v.pedidos[0].moedas == 0 and v.loja.size() == 1 and v.loja[0].resta == 9 and v.festa.is_empty() and v.visita.is_empty() and v.tarefas.is_empty(), "listas")
	_certo(v.album.plantas == {"milho": 3} and v.album.segredos == 2 and v.ataque_em == 2 and v._cancao == 40, "album e o resto")
	_igual(m.aparencia.niveis == v.niveis, true, "a Aparencia continua vendo a amizade")
	v.niveis["tatu"] = 4
	_igual(m.aparencia.niveis.tatu, 4, "e e o mesmo dicionario")


## Partida de antes da vila (V0): abre, e o primeiro vizinho chega na manha seguinte.
func teste_partida_antiga() -> void:
	var m := _mundo()
	_certo(m.de_dados({versao = 3, dia = 9, moedas = 300, canteiros = [[17, 12, "milho", 1, true]], pecas = {"besta": 1}}), "abre")
	_certo(m.vila.estado.is_empty() and m.vila.novidade_do_dia().tipo == &"carta", "vila do zero")
	m.dormir()
	_igual(m.vila.esperando, "capivara", "e ela vem")
	_certo(m.economia.pecas.casa_capivara == 1 and m.economia.pecas.mesa == 1, "com a casa")


## Roupa e enfeite entram no album na hora em que a pessoa ganha, de qualquer jeito, e nunca mais saem.
func teste_album_de_roupa_e_enfeite() -> void:
	var m := _mundo()
	var v := m.vila
	var comeca := ajustes.roupas.filter(func(r: Roupa) -> bool: return r.comeca).map(func(r: Roupa) -> String: return r.id)
	_igual([v.album.roupas.keys(), v.album.enfeites], [comeca, {}], "comeca com a roupa do corpo")
	var enfeites := ajustes.construcoes.filter(func(c: Construcao) -> bool: return c.tipo == "enfeite")
	_igual([v.progresso().roupas, v.progresso().enfeites], [[comeca.size(), ajustes.roupas.size()], [0, enfeites.size()]], "quantas faltam")
	m.economia.moedas = 500
	_certo(m.comprar_peca("vaso") and v.album.enfeites == {"vaso": 1}, "comprou: ja esta colado")
	_certo(m.construir("vaso", Vector2i(4, 4)) and v.album.enfeites == {"vaso": 1}, "posto no chao continua")
	m.comprar_peca("caminho_pedra")
	_igual(v.album.enfeites.size(), 1, "caminho e movel nao sao figurinha")
	m.relogio.dia = 5
	m.comprar_peca("vaso")
	_igual(v.album.enfeites.vaso, 1, "vale o primeiro dia")
	m.aparencia.ganhar("gorro")
	_igual(v.album.roupas.get("gorro"), 5, "roupa ganha")
	v.loja.assign([{tipo = "construcao", id = "anao", moedas = 5, cupons = 0, resta = 1}, {tipo = "roupa", id = "saia", moedas = 5, cupons = 0, resta = 1}])
	_certo(v.comprar(0) and v.comprar(1) and v.album.enfeites.has("anao") and v.album.roupas.has("saia"), "na banca do Quati")
	m.obras.feitas.clear()
	m.economia.pecas.vaso = 0
	m.mudou_bolsa.emit()
	_certo(v.album.enfeites.has("vaso"), "nao tem mais nenhum: a figurinha fica")
	_igual(_copia(m).vila.album, v.album, "guarda e volta")
	# a pagina cheia manda uma carta, uma vez so
	var cartas := func(de: Mundo, qual: String) -> Array: return de.vila.cartas.filter(func(c: Dictionary) -> bool: return c.qual == qual)
	for c: Construcao in enfeites:
		m.economia.pecas[c.id] = 1
	for r in ajustes.roupas:
		m.aparencia.ganhar(r.id)
	for i in 5:
		m.mudou_bolsa.emit()
	for qual: String in ["album_enfeites", "album_roupas"]:
		_igual(cartas.call(m, qual).map(func(c: Dictionary) -> Dictionary: return c.brinde), [{"cupom": 5}], qual)
		_igual(cartas.call(_copia(_copia(m)), qual).size(), 1, "%s de novo ao abrir" % qual)
	# arquivo estragado
	v.de_dados({album = {roupas = {"jaca": 1, "gorro": -3}, enfeites = [1, "vaso"]}})
	_igual([v.album.roupas, v.album.enfeites], [{"gorro": 1}, {}], "so o que existe")
	v.de_dados({album = {enfeites = {"vaso": 3, "cama": 1, "moinho": 1}}})
	_igual(v.album.enfeites, {"vaso": 3}, "so enfeite")


## Partida de antes dessas paginas: abre contando o armario, a mao e o chao, e so manda a carta uma vez.
func teste_album_de_partida_antiga() -> void:
	var m := _mundo()
	m.relogio.dia = 9
	m.economia.moedas = 500
	m.comprar_peca("vaso")
	m.construir("vaso", Vector2i(4, 4))
	m.economia.pecas.anao = 2
	m.aparencia.ganhar("saia")
	var d: Dictionary = JSON.parse_string(JSON.stringify(m.para_dados()))
	for k: String in ["roupas", "enfeites"]:
		d.vila.album.erase(k)
	d.dia = 30
	var o := _mundo()
	_certo(o.de_dados(d), "abre")
	_igual(o.vila.album.enfeites, {"vaso": 30, "anao": 30}, "o do chao e o da mao")
	_certo(o.vila.album.roupas.has("saia") and o.vila.album.roupas.has("camiseta"), "o armario")
	_certo(not o.vila.cartas.any(func(c: Dictionary) -> bool: return str(c.qual).begins_with("album_")), "pagina pela metade nao manda carta")
	d.aparencia.armario = ajustes.roupas.map(func(r: Roupa) -> String: return r.id)
	o = _mundo()
	o.de_dados(d)
	o = _copia(_copia(o))
	_igual(o.vila.cartas.filter(func(c: Dictionary) -> bool: return c.qual == "album_roupas").size(), 1, "ja tinha tudo: a carta chega uma vez")
	d.erase("vila")
	o = _mundo()
	_certo(o.de_dados(d) and o.vila.album.enfeites.size() == 2, "e a de antes da vila tambem")


## O Mundo inteiro some da memoria quando ninguem mais usa: a vila nao pode segurar ele.
func teste_sem_vazar() -> void:
	var fracos: Array[WeakRef] = []
	for i in 3:
		var m := _mundo(i)
		Vizinhanca.new(m).dia()
		m.dormir()
		fracos.append_array([weakref(m), weakref(m.vila), weakref(m.aparencia), weakref(m.casa)])
	_certo(fracos.all(func(w: WeakRef) -> bool: return w.get_ref() == null), "ficou alguem na memoria")


func teste_rapido() -> void:
	var m := _vila(TODOS, 4)
	m.economia.mochila.repolho = 99
	var t := Time.get_ticks_usec()
	for i in 50:
		m.vila.por_na_mesa("repolho", 1)
		_virar(m)
	var virada := (Time.get_ticks_usec() - t) / 50000.0
	t = Time.get_ticks_usec()
	for i in 200:
		for id: String in TODOS:
			m.vila.onde(id)
	var quadro := (Time.get_ticks_usec() - t) / 200000.0
	print("       virar a vila: %.2f ms; perguntar onde estao os doze: %.3f ms por quadro" % [virada, quadro])
	_certo(virada < 60.0 and quadro < 1.0, "lento")
