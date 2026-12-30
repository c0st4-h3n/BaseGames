extends "res://testes/base.gd"
## O que sai do chao, a terra em obra e o servico do Joao-de-barro.

const AMIGOS := preload("res://testes/amigos.gd")
var ajustes: Ajustes = load("res://dados/ajustes.tres")
var mapa := Mapa.new()


func _fazenda(joao := 1, moedas := 99999) -> Mundo:
	var m := mapa.mundo(ajustes)
	m.com_ataques = false
	m.semente = 7
	m.economia.moedas = moedas
	m.relogio.dia = 3                           # longe de festa
	AMIGOS.sozinho(m)
	if joao > 0:
		AMIGOS.ensinar(m, "joao", joao)
	return m


func _copia(m: Mundo) -> Mundo:
	var n := mapa.mundo(ajustes)
	n.com_ataques = m.com_ataques
	_certo(n.de_dados(JSON.parse_string(_texto(m))), "abre")
	return n


func _texto(m: Mundo) -> String:
	return JSON.stringify(m.para_dados())


## Os quadrados livres de um terreno, para comparar dois.
func _livres(g: Grade) -> PackedByteArray:
	return g._fixo


func _um(m: Mundo, terra: String, grande: bool, seco := true) -> Vector2i:
	for k in m.objetos.em(terra):
		if m.objetos.lista[k].grande == grande and m.objetos.lista[k].seco == seco:
			return k
	return Grade.NADA


# ------------------------------------------------------------------ o terreno
func teste_duas_pecas_no_mesmo_quadrado() -> void:
	var g := Grade.new()
	var q := Vector2i(5, 5)
	g.fechar(q); g.fechar(q); g.abrir(q)
	_certo(not g.livre(q), "saiu uma, a outra ainda fecha")
	g.abrir(q)
	_certo(g.livre(q), "saiu a ultima")
	g.abrir(q)
	_certo(g.livre(q), "abrir o que ja esta aberto nao estraga a conta")
	g.reservar(q); g.fechar(q)
	_certo(not g.reservado(q) and not g.livre(q), "peca em cima do lugar de passar")
	g.abrir(q)
	_certo(g.reservado(q) and not g.livre(q), "e ele volta a ser de passar")
	var c := g.copia()
	c.fechar(Vector2i(6, 6))
	_certo(g.livre(Vector2i(6, 6)), "a copia nao mexe na de verdade")


func teste_a_tabela() -> void:
	var t := Ajustes.objetos()
	var pecas := Acervo.malhas()
	for p: String in t:
		_certo(pecas.has(p) or pecas.has(p + "_primavera"), "malha de " + p)
		_certo(t[p].golpes >= 1 and t[p].golpes <= 6 and not t[p].da.is_empty() and t[p].com in [&"machado", &"picareta"], "linha de %s" % p)
		for id: String in t[p].da:
			_certo(ajustes.itens()[id].grupo == "obra", "%s da %s" % [p, id])
		if p.begins_with("Seco_"):
			_certo(Mapa.BARRA_SECA.has(p), p + " barra na terra em obra")
	var m := _fazenda()
	for k in m.objetos.lista:
		var o := m.objetos.lista[k]
		_certo(o.seco == (k.y > 50000) and o.terra in m.terras.todas() + ["fazenda"] and (not o.seco or o.terra != "fazenda"), "chave de %s" % o)
	for i: Dictionary in mapa.dados.instancias:  # quem desenha acha o objeto pela instancia
		if t.has(i.peca) and (i.get("quando") == "seca" or Mapa.conta(i)):
			_certo(m.objetos.lista.has(Objetos.chave_de(i)), "sem objeto: %s" % i)
	_certo(m.objetos.lista.values().all(func(o: Dictionary) -> bool: return absf(o.onde.x) <= 32.0 and absf(o.onde.y) <= 24.0), "a moldura nao conta")


# ------------------------------------------------------------------ chamar
func teste_chamar() -> void:
	var m := _fazenda(0)
	_certo("ainda não chegou" in m.por_que_nao_chamar("sul") and not m.chamar("sul"), "sem o Joao: %s" % m.por_que_nao_chamar("sul"))
	m.vila.esperando = "joao"
	_certo("Ponha a casa" in m.por_que_nao_chamar("sul"), "ele esta no portao: %s" % m.por_que_nao_chamar("sul"))
	m.vila.esperando = ""
	var preco := int(m.terras.dados("sul").preco)
	m = _fazenda(1, preco - 1)
	_igual(m.por_que_nao_chamar("sul"), "Falta 1 moeda.", "diz quanto falta")
	_certo(not m.chamar("sul") and m.economia.moedas == preco - 1 and m.terras.em_obra.is_empty(), "e nao cobra")
	_igual([m.por_que_nao_chamar("lua"), m.por_que_nao_chamar("fazenda")], ["Essa terra não existe.", "Essa terra não existe."], "nome inventado")
	m.economia.moedas = 99999
	_certo("Abra antes: Terra de baixo e Beira do lago." == m.por_que_nao_chamar("sudeste"), "canto pede as duas vizinhas: %s" % m.por_que_nao_chamar("sudeste"))
	var fatos := []
	m.fato.connect(func(n: StringName, d: Dictionary) -> void: if n in [&"chamou", &"reviveu"]: fatos.append([n, d.terra]))
	_certo(m.chamar("sul") and m.economia.moedas == 99999 - preco, "pagou")
	_certo("já está em obra" in m.por_que_nao_chamar("sul") and not m.chamar("sul") and m.economia.moedas == 99999 - preco, "duas vezes nao")
	_certo(not m.terras.vivas.has("sul") and "Abra antes" in m.por_que_nao_chamar("sudeste"), "em obra ainda nao e viva")
	_igual(m.maximo(), 36, "nem traz canteiro")
	var q := Vector2i(16, 28)
	_certo(m.terras.na_obra(q) and not m.cabe(q) and "Mestre João" in m.impede("vaso", q), "nao se constroi: %s" % m.impede("vaso", q))
	var pisa := 0
	for x in range(0, 32):
		for y in range(24, 36):
			pisa += int(m.pisa(Vector2i(x, y)))
	_certo(pisa > 200, "mas se anda: %d" % pisa)
	var no_tronco := Grade.quadrado(m.objetos.lista[_um(m, "sul", true)].onde)
	_certo(not m.pisa(no_tronco), "menos em cima do tronco")
	_igual(m.empreitada.agora().tipo, &"terra", "o Joao ja tem servico")
	_certo(AMIGOS.limpar(m, "sul"), "limpou")
	_igual(fatos, [[&"chamou", "sul"], [&"reviveu", "sul"]], "avisou uma vez cada")
	_certo("já está viva" in m.por_que_nao_chamar("sul") and m.empreitada.fila.is_empty() and m.objetos.tirados.is_empty(), "fila limpa e nada seco para lembrar")
	_certo(m.cabe(Vector2i(16, 28)) or m.grade._fixo[Grade.indice(Vector2i(16, 28))] > 0, "e agora se constroi")
	_igual(m.maximo(), 48, "com mais canteiros")


## Chamar no meio do ataque nao; no resto da noite, sim.
func teste_no_ataque_nao() -> void:
	var m := _fazenda(2)
	m.chamar("sul")
	var k := _um(m, "sul", false)
	var viva := _um(m, "fazenda", true, false)
	m.relogio.passos = m.relogio.duracao_dia
	m._vir({dia = 3, semente = 5, qual = 1, lados = [2], farelos = 3, torroes = 0, cascas = 0, poeiras = 0, grandao = "", vida_grandao = 0})
	_certo(m.ataque != null, "comecou")
	_certo("Ressecado" in m.por_que_nao_chamar("leste") and not m.chamar("leste"), "chamar")
	_certo(m.golpear(k).is_empty() and not m.marcar(viva) and m.objetos.batidas.is_empty(), "golpear e marcar")
	_igual(Mira.acao_no_objeto(m, m.objetos.lista[k], "machado"), Mira.NADA, "e o botao nao oferece")


# ------------------------------------------------------------------ golpear
func teste_golpear() -> void:
	var m := _fazenda(1)
	var caiu := []
	m.objeto_caiu.connect(func(c: Vector2i, quem: StringName) -> void: caiu.append([c, quem]))
	var moita := Grade.NADA
	for k in m.objetos.lista:
		if m.objetos.lista[k].peca == "Seco_moita" and m.objetos.lista[k].terra == "sul":
			moita = k
			break
	_certo(m.golpear(moita).is_empty(), "na terra seca nao")
	m.chamar("sul")
	_igual(m.golpear(moita), {caiu = true, deu = {"madeira": 1}, faltam = 0}, "moita seca cai com um")
	_igual([m.economia.mochila.madeira, caiu], [1, [[moita, &"pessoa"]]], "madeira na mochila, e avisou")
	_certo(m.golpear(moita).is_empty() and m.economia.mochila.madeira == 1, "golpear o que ja caiu nao da nada")
	_certo(m.golpear(Vector2i(1, 1)).is_empty() and m.golpear(Grade.NADA).is_empty(), "chave inventada")
	var grande := _um(m, "sul", true)
	_certo(m.golpear(grande).is_empty() and not m.tem_machado_de_ferro(), "grande, sem o machado de ferro, nao")
	AMIGOS.ensinar(m, "joao", 2)
	_certo(m.tem_machado_de_ferro(), "com amizade 2, sim")
	var golpes: int = m.objetos.lista[grande].golpes
	for i in golpes - 1:
		_igual(m.golpear(grande), {caiu = false, deu = {}, faltam = golpes - 1 - i}, "golpe %d" % i)
	_igual(m.golpear(grande).deu, {"madeira": 3}, "caiu")
	var pedra := Grade.NADA
	for k in m.objetos.em("fazenda"):
		if m.objetos.lista[k].peca == "Pedra":
			pedra = k
	var q := Grade.quadrado(m.objetos.lista[pedra].onde)
	_certo(not m.pisa(q) or not m.grade.livre(q), "a pedra fecha")
	m.golpear(pedra)
	_igual([m.golpear(pedra).deu, m.economia.mochila.pedra], [{"pedra": 2}, 2], "pedra em terra viva")
	_igual(m.reserva("madeira"), m.economia.total("madeira"), "vender tudo nao leva o que saiu do chao")
	_certo(m.vender("madeira", 1), "mas se vende por querer")


## Cada peca que sai abre so o que mais ninguem fecha: derrubar tudo, em qualquer ordem, da o mapa de quem nunca teve arvore.
func teste_o_chao_abre() -> void:
	var so_o_resto: Array = mapa.dados.instancias.filter(func(i: Dictionary) -> bool: return not Ajustes.objetos().has(i.peca))
	for vez in 2:
		var m := _fazenda(5)
		for id in m.terras.todas():
			m.terras.vivas[id] = true
		var todos := m.objetos.lista.keys().filter(m.objetos.de_pe)
		if vez == 1:
			todos.reverse()
		var abriu := 0
		for k: Vector2i in todos:
			var antes := _livres(m.grade).count(0)
			m._derrubar(k, &"pessoa")
			abriu += _livres(m.grade).count(0) - antes
			_certo(_livres(m.grade).count(0) >= antes, "derrubar nunca fecha")
		_certo(abriu > 400, "abriu %d quadrados" % abriu)
		var g := Grade.new()
		var c := Grade.new()
		for i: Dictionary in so_o_resto:
			if Mapa.conta(i):
				for b in Mapa.barras_de(i):
					g.fechar_area(b.centro, b.meia, b.giro)
					c.fechar_area(b.centro, b.meia * Mapa.PISO, b.giro, Mapa.FOLGA)
		var erros := 0
		for y in range(Grade.ORIGEM.y, Grade.FIM.y):
			for x in range(Grade.ORIGEM.x, Grade.FIM.x):
				var q := Vector2i(x, y)
				if absf(Grade.centro(q).x + 10.0) < 2.5 and absf(Grade.centro(q).y - 2.0) < 2.5:
					continue                    # o que avisa do ataque nao e uma instancia
				erros += int(c.livre(q) != m.chao.livre(q))
		_igual(erros, 0, "ordem %d: so o que nao se derruba continua fechado" % vez)
	_certo(mapa.grade._fixo == Mapa.new().grade._fixo, "e o mapa de todos os mundos continua inteiro")


# ------------------------------------------------------------------ o Joao
## Sozinho leva 4 dias, 3 com amizade 2, 2 com amizade 4; jantando, uma vez e meia mais rapido.
func teste_quantos_dias() -> void:
	for x: Array in [[1, false, 4], [2, false, 3], [4, false, 2], [1, true, 3], [2, true, 2], [4, true, 2]]:
		for terra: String in ["sul", "norte"]:
			var m := _fazenda(x[0])
			m.terras.vivas["oeste"] = true      # a primeira e a estreia, que e outra conta
			for id: String in m.terras.dados(terra).get("custa", {}):
				m.economia.mochila[id] = 99
			_certo(m.chamar(terra), "chamou %s" % m.por_que_nao_chamar(terra))
			m.vila.estado.joao.comeu = x[1]
			_igual(m.empreitada.agora().dias, x[2] - 1, "%s: diz quantos dias faltam" % terra)
			var dias := 0
			while not m.terras.vivas.has(terra) and dias < 9:
				m.vila.estado.joao.comeu = x[1]
				m.relogio.passos = 0
				m.adiantar(m.relogio.duracao_dia)
				m.empreitada.amanhecer()
				dias += 1
			_igual(dias, x[2], "%s com amizade %d%s" % [terra, x[0], " e jantar" if x[1] else ""])
			_certo(m.vila.banca.get("madeira", 0) > 30, "o que ele tira vai para a banca: %s" % m.vila.banca)


## A primeira terra da fazenda e a estreia: dois dias, com qualquer amizade. A segunda ja leva os dias de sempre, mesmo chamada junto.
func teste_a_estreia() -> void:
	for nivel in [1, 2, 4]:
		for jantou: bool in [false, true]:
			for vez: Array in [["sul", "leste"], ["leste", "sul"]]:
				var m := _fazenda(nivel)
				m.economia.mochila.merge({madeira = 99, pedra = 99}, true)
				_certo(m.chamar(vez[0]) and m.chamar(vez[1]), "chamou as duas")
				var sempre := m.empreitada.dias_de_terra()
				m.vila.estado.joao.comeu = false
				_igual([m.empreitada.servico(0).dias, m.empreitada.servico(1).dias], [1, 1 + sempre], "diz os dias de cada uma")
				var quando := {}
				for dia in range(1, 9):
					m.vila.estado.joao.comeu = jantou
					m.relogio.passos = 0
					if dia == 2:                # abre o arquivo no meio da obra, e a estreia continua
						var n := _fazenda(nivel)
						_certo(n.de_dados(JSON.parse_string(JSON.stringify(m.para_dados()))), "abre")
						_igual(JSON.stringify(n.para_dados()), JSON.stringify(m.para_dados()), "o mesmo arquivo")
						m = n
						m.vila.estado.joao.comeu = jantou
					m.adiantar(m.relogio.duracao_dia)
					m.empreitada.amanhecer()
					for terra: String in vez:
						if m.terras.vivas.has(terra) and not quando.has(terra):
							quando[terra] = dia
				_igual(quando.get(vez[0]), 2, "%s, a primeira, com amizade %d" % [vez[0], nivel])
				_certo(jantou or quando.get(vez[1]) == 2 + sempre, "%s, a segunda, com amizade %d: %s" % [vez[1], nivel, quando])
	var velha := _fazenda(1)                    # quem ja tem terra viva nao tem estreia
	velha.terras.vivas["leste"] = true
	_certo(velha.chamar("sul") and not velha.empreitada.fila[0].has("estreia"), "fazenda com terra viva")
	var ruim := _fazenda(1)                     # arquivo mexido: uma estreia so, e so se for verdadeiro ou falso
	ruim.economia.mochila.merge({madeira = 99, pedra = 99}, true)
	_certo(ruim.chamar("sul") and ruim.chamar("leste"), "duas na fila")
	var d: Dictionary = JSON.parse_string(JSON.stringify(ruim.para_dados()))
	for f: Array in [[true, true, 1], ["sim", 1, 0], [[], {}, 0]]:
		d.empreitada.fila[0].estreia = f[0]
		d.empreitada.fila[1].estreia = f[1]
		var n := _fazenda(1)
		_certo(n.de_dados(d.duplicate(true)), "abre mesmo assim")
		_igual(n.empreitada.fila.filter(func(s: Dictionary) -> bool: return s.has("estreia")).size(), f[2], "estreia escrita como %s" % [f])


## A pessoa que limpa os pequenos encurta a obra. E sozinha, com o machado de ferro, ela termina.
func teste_a_pessoa_ajuda() -> void:
	var m := _fazenda(1)
	m.terras.vivas["oeste"] = true              # na estreia a obra ja e curta
	m.chamar("sul")
	var antes: float = m.empreitada.agora().feito
	for k in m.objetos.em("sul"):
		while m.pode_golpear(k):
			m.golpear(k)
	_certo(m.objetos.em("sul").all(func(k: Vector2i) -> bool: return m.objetos.lista[k].grande), "tirou tudo que e pequeno")
	_certo(m.empreitada.agora().feito > antes + 0.1, "e a obra andou")
	var dias := 0
	while not m.terras.vivas.has("sul"):
		m.dormir()
		dias += 1
	_igual(dias, 3, "um dia a menos")
	m = _fazenda(2)
	m.chamar("sul")
	for k in m.objetos.em("sul"):
		while m.pode_golpear(k):
			m.golpear(k)
	_certo(m.terras.vivas.has("sul") and m.empreitada.fila.is_empty(), "o ultimo golpe da pessoa tambem faz a terra reviver")


## Grandes primeiro, e entre os iguais o mais perto do que acabou de cair, a partir da entrada.
func teste_a_ordem() -> void:
	var m := _fazenda(1)
	m.economia.mochila.madeira = 99; m.economia.mochila.pedra = 99
	m.chamar("leste")
	var ordem := m.objetos.em("leste")
	var porta := m.terras.entrada("leste")
	_igual(porta, Vector2(16, 0), "por onde se entra")
	for i in ordem.size():
		var de: Vector2 = porta if i == 0 else m.objetos.lista[ordem[i - 1]].onde
		var este := m.objetos.lista[ordem[i]]
		_certo(ordem.slice(i + 1).all(func(k: Vector2i) -> bool:
			var o := m.objetos.lista[k]
			return int(este.grande) >= int(o.grande) and (este.grande != o.grande or de.distance_to(este.onde) <= de.distance_to(o.onde) + 0.001)), "ordem em %d" % i)
	var caiu := []
	m.objeto_caiu.connect(func(c: Vector2i, _q: StringName) -> void: caiu.append(c))
	while m.terras.em_obra.has("leste"):
		m.dormir()
	_igual(caiu, ordem.map(func(k: Vector2i) -> Vector2i: return k), "e nela que ele derruba")


## Uma obra por vez; duas terras na fila; em dia de festa ele descansa.
func teste_fila() -> void:
	var m := _fazenda(4)
	m.economia.mochila.madeira = 99; m.economia.mochila.pedra = 99
	m.chamar("sul"); m.chamar("leste")
	_igual([m.empreitada.fila.size(), m.empreitada.agora().id, m.empreitada.servico(1).id], [2, "sul", "leste"], "a primeira que pediu vem primeiro")
	_certo(m.empreitada.servico(1).dias > m.empreitada.servico(0).dias, "a segunda espera")
	m.dormir()
	_certo(m.empreitada.faltam("sul")[0] < m.empreitada.faltam("sul")[1] and m.empreitada.faltam("leste")[0] == m.empreitada.faltam("leste")[1], "so mexe em uma")
	for i in 3:
		m.dormir()
	_igual(m.terras.vivas.size(), 3, "quatro dias, duas terras")
	m = _fazenda(1)
	m.chamar("sul")
	m.vila.festa = {id = "flores", porcoes = 0, meta = 9, venceu = false}
	_certo(not m.empreitada.trabalha() and m.empreitada.alvo() == Grade.NADA, "em festa nao trabalha")
	m.adiantar(1000)
	_igual(m.empreitada.feito, 0, "e nada anda")
	m.vila.festa = {}
	m.adiantar(10)
	_certo(m.empreitada.feito > 0, "no dia seguinte volta")


## Quem vendeu a madeira e a pedra toda, com o mapa pelado, ainda tem de onde tirar: o Joao cata um pouco quando nao ha obra.
func teste_ninguem_fica_sem_material() -> void:
	var m := _fazenda(1)
	for k in m.objetos.lista:
		m.objetos.tirados[k] = true
	m.obras.por("mesa", Vector2i(16, 13), Vector2i(2, 2))
	m.obras.por("banca", Vector2i(19, 13), Vector2i(2, 2))
	var pede := {}                              # a terra que mais pede de cada um
	for t in m.terras.todas():
		for id: String in ["madeira", "pedra"]:
			pede[id] = maxi(pede.get(id, 0), int(m.terras.dados(t).get("custa", {}).get(id, 0)))
	var dias := 0
	while m._falta_pagar(0, pede) != "" and dias < 60:
		m.economia.mochila.repolho = 9
		m.vila.por_na_mesa("repolho", 4)
		m.dormir()
		dias += 1
		m.vila.pegar_da_banca()
	_certo(dias < 60, "nunca junta: %s" % [m.economia.mochila])


# ------------------------------------------------------------------ fitas
func teste_fitas() -> void:
	var m := _fazenda(1)
	var arvores: Array = m.objetos.em("fazenda").filter(func(k: Vector2i) -> bool: return m.objetos.lista[k].grande)
	var pequeno := _um(m, "fazenda", false, false)
	_certo(not m.marcar(pequeno), "pequeno nao se marca: a pessoa tira")
	_certo(not m.marcar(Grade.NADA), "chave inventada")
	m.chamar("sul")
	_certo(not m.marcar(_um(m, "sul", true)), "na terra em obra tudo ja e do Joao")
	for k: Vector2i in arvores.slice(0, 5):
		_certo(m.marcar(k), "fita")
	_certo(m.marcar(arvores[1]) and not m.objetos.marcados.has(arvores[1]), "e tira a fita")
	_igual(m.empreitada.agora().tipo, &"fita", "comeca pelas fitas")
	_igual(m.empreitada.agora().chave, arvores[0], "na ordem do pedido")
	m.dormir()
	_igual([m.objetos.marcados.size(), m.objetos.de_pe(arvores[0]), m.objetos.de_pe(arvores[1]), m.objetos.de_pe(arvores[4])], [1, false, true, true], "tres por dia")
	_certo(m.empreitada.faltam("sul")[0] < m.empreitada.faltam("sul")[1], "e a obra andou do mesmo jeito")
	m.dormir()
	_certo(m.objetos.marcados.is_empty() and not m.objetos.de_pe(arvores[4]), "a que sobrou, no outro dia")
	var sem := _fazenda(0)
	_certo(not sem.marcar(arvores[0]), "sem o Joao nao ha quem peca")
	AMIGOS.ensinar(m, "joao", 2)                # quem tem o machado de ferro pode passar na frente dele
	m.marcar(arvores[1])
	while m.objetos.de_pe(arvores[1]):
		m.golpear(arvores[1])
	_certo(m.objetos.marcados.is_empty(), "caiu, a fita some")


# ------------------------------------------------------------------ o botao
func teste_mira() -> void:
	var m := _fazenda(1)
	var arvore: Dictionary = {}
	for k in m.objetos.em("fazenda"):
		if m.objetos.lista[k].peca == "Arvore" and m.objetos.perto(m.objetos.lista[k].onde, 2.0).size() == 1:
			arvore = m.objetos.lista[k]
	var olha := func(o: Dictionary, mao: String) -> Dictionary:
		return Mira.procurar(m, o.onde + Vector2(0, 0.9), Vector2.UP, mao)
	_certo(not olha.call(arvore, "enxada").has("chave"), "sem o machado na mao, arvore viva nem aparece")
	_igual([olha.call(arvore, "machado").acao, olha.call(arvore, "machado").chave], [Mira.MARCAR, arvore.chave], "com ele, pede ao Joao")
	AMIGOS.ensinar(m, "joao", 2)
	_igual(olha.call(arvore, "machado").acao, Mira.CORTAR, "com o machado de ferro, corta")
	_certo(Mira.fazer(m, Mira.CORTAR, Grade.NADA, "machado", arvore.chave) and m.objetos.batidas[arvore.chave] == 1, "e o botao bate")
	AMIGOS.ensinar(m, "joao", 0)
	_certo(not olha.call(arvore, "machado").has("chave"), "sem Joao e sem ferro, nada")
	AMIGOS.ensinar(m, "joao", 1)
	m.chamar("sul")
	var pedra: Dictionary = {}
	var tronco: Dictionary = {}
	for k in m.objetos.em("sul"):
		var o := m.objetos.lista[k]
		if m.objetos.perto(o.onde, 2.4).size() == 1:
			if o.com == &"picareta":
				pedra = o
			elif o.grande:
				tronco = o
	if not pedra.is_empty():
		_igual(olha.call(pedra, "repolho").acao, Mira.QUEBRAR, "na terra em obra o botao vira picareta sozinho")
	if not tronco.is_empty():
		_certo(not olha.call(tronco, "machado").has("chave"), "tronco grande fica com o Joao")


# ------------------------------------------------------------------ igual de qualquer jeito
## Passo a passo, aos saltos, dormindo cedo ou guardando no meio: o mesmo mundo.
func teste_saltos() -> void:
	for jantou: bool in [false, true]:
		var ms: Array[Mundo] = []
		for i in 4:
			var m := _fazenda(2)
			m.vila.estado.joao.comeu = jantou
			m.chamar("sul")
			for k in m.objetos.em("fazenda").filter(func(x: Vector2i) -> bool: return m.objetos.lista[x].grande).slice(0, 2):
				m.marcar(k)
			for vez in 5:
				m.golpear(_um(m, "sul", false))
			m.golpear(m.objetos.proximo("sul"))
			ms.append(m)
		for i in 2100:                          # quase o dia inteiro, um por um
			ms[0].passo()
		ms[1].adiantar(2100)
		var sorte := RandomNumberGenerator.new()
		sorte.seed = 3
		var falta := 2100
		while falta > 0:
			var n := mini(falta, sorte.randi_range(1, 90))
			ms[2].adiantar(n)
			falta -= n
			if falta % 3 == 0:
				ms[2] = _copia(ms[2])
		_igual(_texto(ms[1]), _texto(ms[0]), "aos saltos")
		_igual(_texto(ms[2]), _texto(ms[0]), "guardando no meio")
		for m in ms:
			m.dormir()
		_igual(_texto(ms[3]), _texto(ms[0]), "quem dormiu cedo nao perdeu nada")
		_igual(_texto(ms[1]), _texto(ms[0]), "e o dia seguinte e o mesmo")


## O ataque sai da foto do anoitecer: guardar no meio da noite e abrir da o mesmo fim, com arvore caida e terra em obra.
func teste_o_ataque_com_obra() -> void:
	var vezes := 0
	for semente in 12:
		var m := _fazenda(2)
		m.com_ataques = true
		m.semente = semente
		m.relogio.dia = Ataque.dia_do(semente, 2)
		for x in range(14, 20):
			m.abrir(Vector2i(x, 13))
			m.economia.sementes.repolho = 99
			m.plantar(Vector2i(x, 13), "repolho")
		m.economia.mochila.madeira = 99; m.economia.mochila.pedra = 99
		m.chamar("leste")
		for k in m.objetos.em("fazenda").slice(0, 9):
			while m.pode_golpear(k):
				m.golpear(k)
		m.adiantar(m.relogio.duracao_dia - 1)
		m.passo()
		if m.ataque == null:
			continue
		vezes += 1
		for i in 150:
			m.passo()
		var n := _copia(m)
		_igual([n.ataque != null, n.objetos.tirados.size(), n.terras.em_obra], [m.ataque != null, m.objetos.tirados.size(), m.terras.em_obra], "voltou no meio da noite")
		m.dormir(); n.dormir()
		_igual(_texto(n), _texto(m), "semente %d: a mesma manha" % semente)
		_certo(m.terras.em_obra.has("leste") and m.terras.contorno() == Rect2i(0, 0, 32, 24), "e ninguem entra pela terra em obra")
	_certo(vezes >= 3, "houve ataque para conferir: %d" % vezes)


# ------------------------------------------------------------------ ninguem fica preso
## Quando a terra revive, arvore, agua e pedra aparecem onde antes se andava. De todo quadrado em que a pessoa podia estar
## ha um lugar livre perto, e dele se volta para casa.
func teste_ninguem_fica_preso() -> void:
	for id in Terras.new().todas():
		var m := _fazenda(1)
		for x in m.economia.mochila:
			m.economia.mochila[x] = 999
		for x: String in m.terras.dados(id).get("antes", []):
			AMIGOS.abrir_terra(m, x)
		_certo(m.chamar(id), "%s: %s" % [id, m.por_que_nao_chamar(id)])
		var r := m.terras.area(id)
		var estava: Array[Vector2i] = []
		var de_obra := _alcance(m, Vector2i(18, 13))
		for y in range(r.position.y, r.end.y):
			for x in range(r.position.x, r.end.x):
				if de_obra.has(Vector2i(x, y)):
					estava.append(Vector2i(x, y))
		_certo(estava.size() > r.get_area() / 2, "%s: em obra se anda em %d de %d" % [id, estava.size(), r.get_area()])
		AMIGOS.limpar(m, id)
		var chega := _alcance(m, Vector2i(18, 13))
		var longe := 0.0
		for q in estava:
			var s := m.saida(q)
			_certo(chega.has(s), "%s: de %s so se sai para %s, que e fechado" % [id, q, s])
			longe = maxf(longe, Vector2(s - q).length())
		_certo(longe <= 4.5, "%s: o lugar livre mais perto fica a %.1f m" % [id, longe])


func _alcance(m: Mundo, de: Vector2i) -> Dictionary[Vector2i, bool]:
	var visto: Dictionary[Vector2i, bool] = {de: true}
	var vez: Array[Vector2i] = [de]
	while not vez.is_empty():
		var q: Vector2i = vez.pop_back()
		for d in Obras.DIRECOES:
			if not visto.has(q + d) and m.pisa(q + d):
				visto[q + d] = true
				vez.append(q + d)
	return visto


# ------------------------------------------------------------------ guardar
func teste_arquivo() -> void:
	var m := _fazenda(2)
	for id in m.economia.mochila:
		m.economia.mochila[id] = 99
	_certo(m.chamar("oeste") and m.chamar("leste"), "duas em obra")
	for k in m.objetos.em("fazenda").slice(0, 12):
		m.golpear(k)
		m.golpear(k)
	m.marcar(_um(m, "fazenda", true, false))
	m.adiantar(777)
	var n := _copia(m)
	_igual(_texto(n), _texto(m), "igual byte a byte")
	_certo(n.grade._fixo == m.grade._fixo and n.chao._fixo == m.chao._fixo and n.seco._fixo == m.seco._fixo, "e o mesmo terreno")
	n.de_dados(JSON.parse_string(_texto(m)))    # ler por cima de um mundo ja jogado
	_certo(n.grade._fixo == m.grade._fixo and n.seco._fixo == m.seco._fixo, "ler duas vezes nao abre duas vezes")
	# estragado: nada disto derruba nem deixa a terra pela metade para sempre
	var bom: Dictionary = JSON.parse_string(_texto(m))
	var lixo: Array = [null, true, -5, 1e300, NAN, "x", [], [1], [[1, 2]], [[NAN, "a"]], {}, {fila = 3}, {fila = [null, {}, {tipo = "terra", id = "lua"}, {tipo = "casa", id = "tatu", falta = -4}, {tipo = "x"}]},
		{tirados = [[null, 3], 4, "a"], batidas = [[1, 2, 3], [1]], marcados = [[0, 0], 7]}, {feito = -99, fita = 1e200, fitas = NAN}]
	for campo: String in ["em_obra", "objetos", "empreitada", "terras"]:
		for x: Variant in lixo:
			var d := bom.duplicate(true)
			d[campo] = x
			var e := mapa.mundo(ajustes)
			e.com_ataques = false
			_certo(e.de_dados(d), "%s = %s abre" % [campo, x])
			_certo(e.empreitada.feito >= 0 and e.empreitada.fita >= 0 and e.empreitada.fila.size() == e.terras.em_obra.size(), "%s = %s: fila %s" % [campo, x, e.empreitada.fila])
			for i in 9:
				e.dormir()
			_certo(e.terras.em_obra.is_empty(), "%s = %s: a obra acaba" % [campo, x])
	var tudo := bom.duplicate(true)             # em obra e ja sem nada: revive ao abrir
	tudo.objetos.tirados = m.objetos.lista.keys().map(func(k: Vector2i) -> Array: return [k.x, k.y])
	var f := mapa.mundo(ajustes)
	f.de_dados(tudo)
	_certo(f.terras.em_obra.is_empty() and f.terras.vivas.size() == 1 + (bom.em_obra as Array).size(), "limpa no arquivo, viva ao abrir")
