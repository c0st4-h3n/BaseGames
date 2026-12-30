extends "res://testes/base.gd"
## Quem tem a 0.3.3 instala por cima. Estes arquivos sao de verdade: o jogo 0.3.3 gravou. Nada se perde, e as familias chegam antes da fila.
## dia20 e dia52: o jogador automatico; noite52: a mesma fazenda no meio de um ataque; vila40: a vila pronta do outono com cercados a mais.

const AMIGOS := preload("res://testes/amigos.gd")
const PASTA := "res://testes/partidas_033/"
const TODAS := ["dia20", "dia52", "vila40"]
const VIRA := {"galinheiro": "granja", "curral": "leiteria", "ovelheiro": "fiacao"}
const PRECO := {"galinheiro": [160, 0], "curral": [380, 1], "ovelheiro": [520, 2]}
## a tabela da 0.3.3: o que cada receita gastava, quando nao era 1
const COMIA := {"curral": {"repolho": 2}, "ovelheiro": {"repolho": 3, "trigo": 2}}
var ajustes: Ajustes = load("res://dados/ajustes.tres")
var mapa := Mapa.new()


func _velha(nome: String) -> Dictionary:
	return JSON.parse_string(FileAccess.get_file_as_string(PASTA + nome + ".save").split("\n", true, 1)[1]).dados.mundo


func _abre(d: Dictionary) -> Mundo:
	var m := mapa.mundo(ajustes)
	_certo(m.de_dados(d), "abre")
	return m


## Tudo que existe de cada item num arquivo: na mao, no caixote, dentro e em cima das obras, e na receita que estava no meio.
func _itens(d: Dictionary) -> Dictionary:
	var r := {}
	var soma := func(id: String, n: int) -> void:
		if n > 0:
			r[id] = r.get(id, 0) + n
	for lugar: String in ["mochila", "caixote"]:
		for id: String in d[lugar]:
			soma.call(id, int(d[lugar][id]))
	for o: Dictionary in d.obras:
		for lado: String in ["entrada", "saida"]:
			for id: String in o.get(lado, {}):
				soma.call(id, int(o[lado][id]))
		for x: Array in o.get("itens", []):
			soma.call(x[0], 1)
		if VIRA.has(o.id) and o.get("receita") is String:
			soma.call(o.receita, COMIA.get(o.id, {}).get(o.receita, 1))
	return r


## Quantas de cada peca, na mao ou no chao.
func _pecas(d: Dictionary) -> Dictionary:
	var r := {}
	for id: String in d.pecas:
		if int(d.pecas[id]) > 0:
			r[id] = int(d.pecas[id])
	for o: Dictionary in d.obras:
		r[o.id] = r.get(o.id, 0) + 1
	return r


func teste_nada_se_perde() -> void:
	for nome: String in TODAS + ["noite52"]:
		var velha := _velha(nome)
		velha.erase("ate")                      # a noite pela metade vem depois: aqui, a fazenda do anoitecer
		var m := _abre(velha)
		var nova: Dictionary = JSON.parse_string(JSON.stringify(m.para_dados()))
		_igual([int(nova.versao), m.relogio.dia, m.relogio.passos, m.economia.terra], [5, int(velha.dia), int(velha.passos), int(velha.terra)], "%s: o dia e a terra" % nome)
		var tem := _pecas(velha)
		var moedas := int(velha.moedas)
		var itens := _itens(velha)
		for id: String in VIRA:
			var n: int = tem.get(id, 0)
			tem.erase(id)
			if n > 0:
				tem[VIRA[id]] = 1
				moedas += (n - 1) * PRECO[id][0]
				if (n - 1) * PRECO[id][1] > 0:
					itens.ferragem = itens.get("ferragem", 0) + (n - 1) * PRECO[id][1]
		_igual(m.economia.moedas, moedas, "%s: as moedas, com o preco dos cercados a mais" % nome)
		var agora := _pecas(nova)
		for id: String in tem:
			_igual(agora.get(id, 0), tem[id], "%s: quantas pecas de %s" % [nome, id])
		_igual(agora.size(), tem.size(), "%s: e nenhuma de graca" % nome)
		var ha := _itens(nova)
		for id: String in itens:
			_igual(ha.get(id, 0), itens[id], "%s: quanto ha de %s" % [nome, id])
		_igual(ha.size(), itens.size(), "%s: e nenhum item novo" % nome)
		for id: String in velha.sementes:
			_igual(m.economia.sementes[id], int(velha.sementes[id]), "%s: sementes de %s" % [nome, id])
		_igual(JSON.stringify(nova.canteiros), JSON.stringify(velha.canteiros), "%s: a roca" % nome)
		_igual(nova.terras, velha.terras, "%s: as terras vivas" % nome)
		for id: String in velha.sabe:
			_certo(m.economia.sabe.has({"criacao": "queijeira", "curral": "queijeira"}.get(id, id)), "%s: ainda sabe %s" % [nome, id])
		# o mesmo lugar, com as mesmas esteiras em volta
		var ja := {}
		for o: Dictionary in velha.obras:
			var q := Vector2i(o.q[0], o.q[1])
			var id: String = VIRA.get(o.id, o.id)
			if VIRA.has(o.id) and ja.has(id):
				_certo(m.obras.em(q).is_empty(), "%s: o segundo %s saiu do chao" % [nome, o.id])
				continue
			ja[id] = true
			_igual([m.obras.em(q).get("id", ""), m.obras.em(q).get("giro", 0)], [id, int(o.get("giro", 0))], "%s: em %s" % [nome, q])
		# os amigos
		for id: String in velha.vila.estado:
			_igual([m.vila.estado[id].pontos, m.vila.estado[id].chegou], [int(velha.vila.estado[id].pontos), int(velha.vila.estado[id].chegou)], "%s: a amizade com %s" % [nome, id])
		_igual([m.vila.estado.size(), m.vila.esperando], [velha.vila.estado.size(), str(velha.vila.esperando)], "%s: ninguem foi embora nem furou a fila hoje" % nome)
		for pagina: String in ["plantas", "receitas", "roupas", "enfeites", "vizinhos", "festas"]:
			_certo(m.vila.album[pagina].has_all(velha.vila.album[pagina].keys()), "%s: o album, %s" % [nome, pagina])


## Uma carta do Joao, uma vez so, mesmo sem ele morar aqui.
func teste_a_carta() -> void:
	for nome: String in TODAS:
		var m := _abre(_velha(nome))
		var conta := func(x: Mundo) -> int: return x.vila.cartas.filter(func(c: Dictionary) -> bool: return c.qual == "mudou_040").size()
		_igual(conta.call(m), 1, "%s: a carta" % nome)
		var n := _abre(JSON.parse_string(JSON.stringify(m.para_dados())))
		_igual(conta.call(n), 1, "%s: guardada e aberta de novo, ainda uma" % nome)
		_igual(JSON.stringify(n.para_dados()), JSON.stringify(m.para_dados()), "%s: e o mesmo arquivo" % nome)
		var tijolo := m.economia.total("tijolo")
		for i in m.vila.cartas.size():
			if m.vila.cartas[i].qual == "mudou_040":
				_certo(not m.vila.abrir_carta(i).is_empty(), "abre a carta sem o Joao")
		_igual(m.economia.total("tijolo"), tijolo + 3, "%s: com tres tijolos" % nome)


## Um por manha: o Joao e depois a familia de cada cercado que havia, sem pedir dia nem amizade.
func teste_quem_vem_primeiro() -> void:
	var quer := {"dia20": ["arara", "joao", "galinha"], "dia52": ["joao", "galinha", "vaca", "ovelha"], "vila40": ["joao", "galinha", "vaca", "ovelha"]}
	for nome: String in quer:
		var m := _abre(_velha(nome))
		m.com_ataques = false
		var viz := Vizinhanca.new(m)
		var hoje := m.relogio.dia
		var vieram := {}
		m.fato.connect(func(n: StringName, d: Dictionary) -> void: if n == &"no_portao": vieram[d.morador] = m.relogio.dia)
		if m.vila.esperando != "":
			vieram[m.vila.esperando] = hoje
		for i in 5:
			m.dormir()
			if m.vila.esperando != "":
				viz._por("casa_" + m.vila.esperando)
		_igual(vieram.keys().slice(0, quer[nome].size()), quer[nome], "%s: na ordem" % nome)
		if nome != "dia20":
			_igual(vieram.values().slice(0, 4), [hoje + 1, hoje + 2, hoje + 3, hoje + 4], "%s: um por manha" % nome)
		_certo(m.vila.primeiro.is_empty(), "%s: e a fila da frente acabou" % nome)


## Ate a vizinha chegar o lugar espera; quando ela chega, trabalha, e a esteira que havia leva o que sai.
func teste_o_lugar_espera() -> void:
	var m := _abre(_velha("dia52"))
	m.com_ataques = false
	var o := m.obras.todas("granja")[0]
	_igual([m.producao.trabalho(o), o.saida, o.cota, m.producao.rende(o), m.quem(m.vila.da_especie("galinha"))], ["galinha", {}, 0, false, "a Filó"], "esperando a Filo")
	m.dormir()
	_certo(o.saida.is_empty(), "sem ela nao sai ovo")
	for id: String in ["joao", "galinha", "vaca", "ovelha"]:
		AMIGOS.ensinar(m, id, 1)
	m.vila.esperando = ""
	m.dormir(); m.dormir()
	for lugar: String in VIRA.values():
		_certo(Economia.soma(m.obras.todas(lugar)[0].saida) > 0 or m.producao.tem_saida(m.obras.todas(lugar)[0].q), "%s trabalha" % lugar)


## No meio da noite: a mesma noite segue de onde parou, e a manha chega.
func teste_no_meio_do_ataque() -> void:
	var velha := _velha("noite52")
	var m := _abre(velha)
	_certo(m.ataque != null and m.relogio.passos == int(velha.ate), "segue no passo %d" % m.relogio.passos)
	var n := _abre(JSON.parse_string(JSON.stringify(m.para_dados())))
	m.dormir(); n.dormir()
	_igual([m.relogio.dia, m.ataque], [53, null], "e amanhece")
	_igual(JSON.stringify(n.para_dados()), JSON.stringify(m.para_dados()), "guardada de novo na versao nova, a mesma manha")
	_igual(m.vila.cartas.filter(func(c: Dictionary) -> bool: return c.qual == "mudou_040").size(), 1, "com a carta")


## E a fazenda segue viva: dez dias do jogador automatico, com tudo que ele faz.
func teste_e_continua() -> void:
	for nome: String in TODAS:
		var m := _abre(_velha(nome))
		var j := Jogador.new(m, 0.6)
		j.viz = Vizinhanca.new(m)
		for i in 10:
			j.viver_o_dia()
			m.dormir()
		_certo(m.vila.estado.has("joao") and m.vila.estado.has("galinha"), "%s: vieram %s" % [nome, m.vila.estado.keys()])
		var ovo: int = m.economia.total("ovo") + int(j.dias.has("fez_ovo"))
		_certo(ovo > 0 and m.economia.moedas >= 0, "%s: ovo %d, moedas %d" % [nome, ovo, m.economia.moedas])


## Quem fura a fila nao muda a sorte de ninguem: fechar e abrir o jogo a noite da a mesma manha que deixar aberto.
func teste_fechar_e_abrir_nao_muda_nada() -> void:
	for nome: String in TODAS:
		var m := _abre(_velha(nome))
		m.com_ataques = false
		var j := Jogador.new(m, 0.6)
		j.viz = Vizinhanca.new(m)
		for i in 8:
			j.viver_o_dia()
			var tabela := ajustes.moradores.map(func(x: Morador) -> String: return x.id).filter(func(id: String) -> bool: return m.vila.estado.has(id))
			_igual(m.vila.estado.keys(), tabela, "%s, dia %d: a vila na ordem da tabela" % [nome, m.relogio.dia])
			var n := _abre(JSON.parse_string(JSON.stringify(m.para_dados())))
			n.com_ataques = false
			m.dormir(); n.dormir()
			_igual(JSON.stringify(n.para_dados()), JSON.stringify(m.para_dados()), "%s, dia %d: a mesma manha" % [nome, m.relogio.dia])


## So na mao, sem vila, com lixo no lugar dos cercados: abre do mesmo jeito.
func teste_estragada() -> void:
	var base := {versao = 4, dia = 5, moedas = 10, canteiros = [], mochila = {milho = 2}, pecas = {curral = 3, galinheiro = 0}, sabe = ["criacao"], obras = []}
	var m := _abre(base.duplicate(true))
	_igual([m.economia.moedas, m.economia.mochila.ferragem, m.economia.pecas.leiteria, m.economia.pecas.granja, m.vila.primeiro], [10 + 2 * 380, 2, 1, 0, ["joao", "vaca"]], "tres currais na mao")
	_certo(m.economia.sabe.has("queijeira") and not m.economia.sabe.has("criacao"), "o que sabia")
	_igual(m.economia.mochila.milho, 2, "a mochila")
	for lixo: Variant in [null, 3, "x", [], {}, [null], [3, "a"], [{id = "curral"}], [{id = "curral", q = "a"}], [{id = "curral", q = [NAN, 1e300], entrada = 4, receita = {}}],
			[{id = "galinheiro", q = [18, 13], entrada = {milho = -4, nada = 9, trigo = 1e300}, saida = [], receita = 7}, {id = "galinheiro", q = [18, 13]}]]:
		for campo: String in ["obras", "pecas", "sabe", "mochila", "vila", "moedas"]:
			var d := base.duplicate(true)
			d[campo] = lixo
			var x := _abre(d)
			_certo(x.economia.moedas >= 0 and x.economia.mochila.values().all(func(n: int) -> bool: return n >= 0) and x.obras.todas("galinheiro").is_empty(), "%s = %s" % [campo, lixo])
			x.dormir()
	var velho: Dictionary = base.duplicate(true)
	FazendaAntiga.traduzir(velho)
	_igual(velho, base, "traduzir nao mexe no arquivo que recebeu")
