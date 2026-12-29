extends "res://testes/base.gd"
## Como a fala e escolhida: a mais especifica primeiro, sem repetir, e nunca muda. Usa arquivos de mentira; os de verdade se conferem em textos.gd.

const PASTA := "user://falas_teste/"
var ajustes: Ajustes = load("res://dados/ajustes.tres")


func _escrever(nome: String, texto: String) -> void:
	DirAccess.make_dir_recursive_absolute(PASTA)
	var f := FileAccess.open(PASTA + nome + ".json", FileAccess.WRITE)
	f.store_string(texto)
	f.close()
	Falas.esquecer()


func _sorte(n := 1) -> RandomNumberGenerator:
	var s := RandomNumberGenerator.new()
	s.seed = n
	return s


func _hora(muda := {}) -> Dictionary:
	var h := {evento = "", nivel = 2, estacao = 0, periodo = "manha", festa = "", terras = ["fazenda"], vizinhos = ["tatu"], nome = "Bia"}
	h.merge(muda, true)
	return h


func teste_a_mais_especifica() -> void:
	Falas.pasta = PASTA
	_escrever("tatu", JSON.stringify([
		{quando = {}, texto = ["qualquer hora"]},
		{quando = {periodo = "manha"}, texto = ["de manha"]},
		{quando = {estacao = "primavera"}, texto = ["primavera"]},
		{quando = {estacao = "primavera", periodo = "manha", nivel = [2, 2]}, texto = ["bem isto"], gesto = "sentar"},
		{quando = {nivel = [3, 5]}, texto = ["amigo"]},
		{quando = {evento = "feira"}, texto = ["feira"]},
		{quando = {terra = "sul"}, texto = ["terra"]},
		{quando = {sobre = "tatu"}, texto = ["fofoca"]},
		{quando = {festa = "luau"}, texto = ["luau"]},
		{quando = {lua = "cheia"}, texto = ["nao sei o que e isto"]},
	]))
	var visto := []
	var ordem := []
	for i in 5:
		var f := Falas.escolher("tatu", _hora(), visto, _sorte(i))
		visto.append(f.i)
		ordem.append(f.texto[0])
	_igual(ordem, ["bem isto", "fofoca", "primavera", "de manha", "qualquer hora"], "da mais especifica para a menos")
	_igual(Falas.escolher("tatu", _hora(), visto, _sorte()).texto[0], "bem isto", "ouviu todas: volta a que ouviu ha mais tempo")
	_igual(Falas.escolher("tatu", _hora({evento = "feira"}), [], _sorte()).texto[0], "feira", "evento so com evento")
	_igual(Falas.escolher("tatu", _hora({evento = "feira"}), [5], _sorte()).texto[0], "feira", "se so tem uma, repete")
	_igual(Falas.escolher("tatu", _hora({nivel = 4, estacao = 2, periodo = "praca", vizinhos = []}), [], _sorte()).texto[0], "amigo", "nivel")
	_igual(Falas.escolher("tatu", _hora({festa = "luau", terras = ["fazenda", "sul"]}), [3], _sorte()).texto[0], "luau", "festa pesa mais que terra")
	_igual(Falas.linha("tatu", 3).gesto, &"sentar", "gesto")
	Falas.pasta = "res://dados/falas/"
	Falas.esquecer()


## Condicao escrita de outro jeito tambem vale: numero, lista, um nivel so.
func teste_condicoes() -> void:
	for x: Array in [[{nivel = 2.0}, true], [{nivel = 3.0}, false], [{nivel = [0.0, 1.0]}, false], [{estacao = 0.0}, true], [{estacao = "verao"}, false],
			[{estacao = ["verao", "primavera"]}, true], [{periodo = ["praca", "manha"]}, true], [{sobre = "onca"}, false], [{terra = ["sul", "fazenda"]}, true], [{nivel = "x"}, false], [{evento = "pede"}, false]]:
		_igual(Falas.combina(x[0], _hora()) >= 0, x[1], "condicao %s" % x[0])


func teste_nunca_muda() -> void:
	Falas.pasta = PASTA
	Falas.esquecer()
	for id: String in ["ninguem", "../../segredo", ""]:
		for evento: String in Falas.RESERVA:
			var f := Falas.escolher(id, _hora({evento = evento}), [], _sorte())
			_certo(f.i == -1 and not (f.texto as Array).is_empty() and f.texto[0] != "", "mudo em %s" % evento)
	for torto: String in ["", "{", "[1, 2, {}]", "{\"a\": 1}", "[{\"texto\": []}, {\"texto\": [3]}, {\"quando\": 4, \"texto\": [\"x\"]}]"]:
		_escrever("sapo", torto)
		_igual(Falas.linhas("sapo").size(), 0, "arquivo torto: %s" % torto)
		_certo(Falas.escolher("sapo", _hora(), [1, 2, 3], _sorte()).texto.size() > 0, "e mesmo assim fala")
	_igual(Falas.linha("sapo", 99, "pede").texto, ["Preciso de {n} {item}. Pago {moedas} moedas."], "numero que nao existe mais")
	Falas.pasta = "res://dados/falas/"
	Falas.esquecer()


func teste_nome_e_trocas() -> void:
	Falas.pasta = PASTA
	_escrever("tatu", JSON.stringify([{quando = {nivel = [2, 2]}, texto = ["Oi, {nome}."]}, {quando = {}, texto = ["Oi."]}]))
	_igual(Falas.escolher("tatu", _hora(), [], _sorte()).texto[0], "Oi, {nome}.", "com nome")
	_igual(Falas.escolher("tatu", _hora({nome = ""}), [], _sorte()).texto[0], "Oi.", "sem nome, nao chama ninguem de vazio")
	_igual(Falas.trocar(["{n} {item}, {nome}!", "{moedas}"], {n = 2, item = "broas", nome = "Bia", moedas = 30}), ["2 broas, Bia!", "30"], "trocas")
	var i := ajustes.itens()
	_igual([Falas.do_item(i.pao), Falas.do_item(i.pao, 3), Falas.do_item(i.oleo), Falas.do_item(null)], ["pão da Capivara", "pães da Capivara", "óleo de girassol", ""], "nome no meio da frase")
	_igual(Falas.lista(ajustes, {"ferragem": 2, "selo": 1, "la": 3}), "2 ferragens, 1 selo e 3 novelos de lã", "lista")
	Falas.pasta = "res://dados/falas/"
	Falas.esquecer()


func teste_cartas_e_casos() -> void:
	Falas.pasta = PASTA
	_escrever("cartas", JSON.stringify([3, {de = "tatu"}, {de = "tatu", qual = "nivel_1", texto = []}, {de = "tatu", qual = "nivel_1", texto = ["{nome}, chegou."], brinde = {"selo": 2, "jaca": 4}}]))
	_escrever("historias", JSON.stringify({historias = [{titulo = "Um", texto = ["a"]}, {titulo = "Dois", texto = "b"}], segredos = 4}))
	_igual(Falas.carta("tatu", "nivel_1").texto, ["{nome}, chegou."], "a carta deste momento")
	_igual(Falas.carta("tatu", "nivel_2"), {texto = Falas.CARTA_RESERVA.nivel, brinde = {}}, "a que ninguem escreveu")
	_igual([Falas.caso("historias", 0).titulo, Falas.caso("historias", 2).titulo], ["Um", "Um"], "acabou, recomeca")
	for x: Dictionary in [Falas.caso("historias", 1), Falas.caso("segredos", 0), Falas.caso("nada", 0)]:
		_certo(x.titulo != "" and x.texto.size() > 0 and x.premio == {}, "caso torto")
	var m := Mundo.new(ajustes, Grade.new())
	m.vila._escrever("tatu", "nivel_1", {"ferragem": 1})
	m.vila._escrever("tatu", "nivel_2", {"ferragem": 1})
	_igual([m.vila.cartas[-2].brinde, m.vila.cartas[-1].brinde], [{"selo": 2}, {"ferragem": 1}], "o brinde e o que a carta diz")
	_igual(m.vila.abrir_carta(m.vila.cartas.size() - 2).texto, ["Oi, chegou."], "sem nome")
	Falas.pasta = "res://dados/falas/"
	Falas.esquecer()


func teste_narrador() -> void:
	Falas.pasta = PASTA
	_escrever("narrador", JSON.stringify({manha = ["a", "b", "c", "d", "e"], feira = ["f", "g", "h"], festa = {luau = ["i", "j"]}, portao = {tatu = "k"}, vespera = [], terra = {sul = [3]}, grandao = 4}))
	for semente in 40:
		var antes := ""
		var volta := {}
		for d in range(1, 101):
			var f := Falas.narrar("manha", "", semente, d)
			_certo(f != "" and f == Falas.narrar("manha", "", semente, d) and f != antes, "semente %d, dia %d: '%s' depois de '%s'" % [semente, d, f, antes])
			antes = f
			if d % 5 == 0:
				volta.clear()
			volta[f] = true
			_certo(d % 5 != 4 or d < 5 or volta.size() == 5, "a lista inteira passa antes de voltar")
	_igual([7, 14, 21].map(func(d: int) -> bool: return Falas.narrar("feira", "", 1, d) == Falas.narrar("feira", "", 1, d + 7)), [false, false, false], "uma feira nunca igual a outra seguida")
	_certo(Falas.narrar("festa", "luau", 3, 28) != Falas.narrar("festa", "luau", 3, 84), "nem uma festa com a do ano passado")
	_igual(Falas.narrar("portao", "tatu"), "k", "frase sozinha")
	for x: Array in [["portao", "onca"], ["portao", ""], ["vespera", ""], ["terra", "sul"], ["grandao", ""], ["nada", ""], ["manha", "tatu"]]:
		_certo(Falas.narrar(x[0], x[1]) == "" or x[0] == "manha", "sem frase, nada na tela: %s" % [x])
	var m := Mundo.new(ajustes, Grade.new())
	m.vila.virar(9)
	_igual(m.vila.narrar("manha"), Falas.narrar("manha", "", 9, m.relogio.dia), "a vila sabe a semente e o dia")
	Falas.pasta = PASTA + "vazia/"
	_igual(Falas.narrar("manha"), "", "sem arquivo")
	Falas.pasta = "res://dados/falas/"
	Falas.esquecer()


## Guardar no meio nunca muda o que ja foi ouvido, mesmo com a memoria cheia e pedidos novos chegando.
func teste_memoria_cheia() -> void:
	Falas.pasta = PASTA
	var linhas := []
	for n in 120:
		linhas.append({quando = {evento = "pede"} if n % 2 == 0 else {}, texto = ["fala %d" % n]})
	for id: String in ["capivara", "tatu", "angola"]:
		_escrever(id, JSON.stringify(linhas))
	var m := Mundo.new(ajustes, Grade.new())
	m.com_ataques = false
	for id: String in ["capivara", "tatu", "angola"]:
		m.vila.estado[id] = Vila._novo(1)
		m.vila.estado[id].visto = range(Falas.MEMORIA)
		m.vila.niveis[id] = 0
	var pediram := 0
	for i in 60:
		m.relogio.virar()
		pediram += m.vila.virar(5).pediram.size()
		for id: String in m.vila.estado:
			_certo(m.vila.estado[id].visto.size() <= Falas.MEMORIA, "lembra de %d falas" % m.vila.estado[id].visto.size())
		var d := m.vila.para_dados()
		var o := Mundo.new(ajustes, Grade.new())
		o.relogio.dia = m.relogio.dia
		o.vila.de_dados(JSON.parse_string(JSON.stringify(d)))
		_certo(JSON.stringify(o.vila.para_dados()) == JSON.stringify(d), "guardar e voltar mudou a vila no dia %d" % m.relogio.dia)
	_certo(pediram > 10, "so %d pedidos" % pediram)
	Falas.pasta = "res://dados/falas/"
	Falas.esquecer()


## Com um arquivo do tamanho do de verdade, um mes de conversa: nunca uma das ultimas cinco, e pouca coisa volta.
func teste_nao_repete() -> void:
	Falas.pasta = PASTA
	var linhas := []
	for n in 40:
		linhas.append({quando = [{}, {nivel = [n % 6, 5]}, {estacao = ["primavera", "verao", "outono", "inverno"][n % 4]}, {periodo = ["manha", "trabalho", "praca", "passeio"][n % 4]}][n / 10], texto = ["fala %d" % n]})
	_escrever("tatu", JSON.stringify(linhas))
	var visto := []
	var ouviu := {}
	for d in 30:
		var f := Falas.escolher("tatu", _hora({nivel = mini(d / 5, 5), estacao = d / 14, periodo = ["manha", "praca"][d % 2]}), visto, _sorte(d))
		_certo(not visto.slice(-Falas.LEMBRA).has(f.i), "repetiu a fala %d no dia %d" % [f.i, d])
		visto.append(f.i)
		ouviu[f.i] = true
	_certo(ouviu.size() >= 28, "em 30 dias, %d falas diferentes" % ouviu.size())
	Falas.pasta = "res://dados/falas/"
	Falas.esquecer()


## Com as falas que estiverem no jogo: um ano falando todo dia com todos, e nenhum marcador sobra na tela.
func teste_um_ano_de_conversa() -> void:
	var m := Mundo.new(ajustes, Grade.new())
	m.com_ataques = false
	m.vila.aparencia = m.aparencia
	m.aparencia.mudar("nome", "Bia")
	var viz := Vizinhanca.new(m)
	viz.gasta = false
	var ditas := 0
	var reserva := 0
	var perto := 0
	var ultimas := {}
	var eventos := {}
	for i in 56:
		for id in ["repolho", "milho", "tomate", "queijo", "broa"]:
			m.economia.mochila[id] = 30
		viz._por("mesa")
		viz._por("banca")
		if m.vila.esperando != "":
			viz._por("casa_" + m.vila.esperando)
		viz._encher_a_mesa()
		for id in m.vila.presentes():
			m.relogio.passos = int(m.relogio.duracao_dia * [0.1, 0.3, 0.6][i % 3])
			for f: Dictionary in [m.vila.conversar(id), m.vila.presentear(id, ["repolho", "milho", "queijo"][i % 3]), m.vila.conversar(id)]:
				if f.is_empty():
					continue
				ditas += 1
				reserva += int(f.i < 0)
				eventos[f.evento] = eventos.get(f.evento, 0) + 1
				_certo(not "{" in " ".join(f.texto) and f.texto.size() in range(1, 4), "fala torta: %s" % f)
				if f.evento == "" and f.i >= 0:
					var u: Array = ultimas.get_or_add(id, [])
					perto += int(u.slice(-5).has(f.i))
					u.append(f.i)
		m.relogio.virar()
		m.vila.virar(3)
	print("       %d falas, %d da reserva, %d repetidas perto, eventos %s" % [ditas, reserva, perto, eventos])
	_igual(perto, 0, "conversa solta que voltou cedo demais")
	for e: String in ["primeira", "pede", "feira", "festa", "comeu", "subiu"]:
		_certo(e == "subiu" or eventos.get(e, 0) > 0, "nunca falou de %s" % e)
