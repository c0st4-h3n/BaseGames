extends "res://testes/robo_dedo.gd"
## As jornadas compridas, uma parte por vez e em paralelo: rodar.tscn -- so=jornada_longa:cadeia


## So as dicas, ate a fazenda trabalhar sozinha (a volta de esteiras fechada), com outra semente de fazenda.
func teste_dica_ate_a_esteira() -> void:
	for semente: int in [5, 77]:
		await _comecar(semente)
		_ouvir_marcos()
		await _viver_pela_dica(func() -> bool: return marcos.has("entregou"), 20)
		_tabela(["vendeu repolho", "construiu moinho", "abasteceu moinho", "pegou moinho", "pesquisou forno", "construiu forno", "pesquisou esteira", "construiu esteira", "entregou broa", "entregou fuba", "vendeu fuba", "vendeu broa"])
		_certo(marcos.keys().any(func(k: String) -> bool: return k.begins_with("entregou")), "seguindo as dicas a volta de esteiras fecha ate o dia 20")
		await _conferir_guardado("depois das esteiras")
		await _terminar()


## Um dia de quem quer ver a fazenda crescer: roca, maquinas, a pesquisa e a obra que derem, e cama.
func _dia_de_fabrica(planta: String, pesquisas: Array[String], obras: Array[String], onde: Dictionary) -> void:
	var m: Mundo = jogo.mundo
	if _com_tela():
		await _fechar_tela()
	var sem := Guia.com_semente(m, planta)
	if sem != "":
		await _escolher(sem)
	await _cuidar()
	var guarda := {}                            # o que a pesquisa pede nao pode virar comida de maquina antes
	for p in pesquisas:
		if not m.economia.sabe.get(p, false) and (m.ajustes.pesquisa(p).antes == "" or m.economia.sabe.get(m.ajustes.pesquisa(p).antes, false)):
			for item: String in m.custo(p):
				guarda[item] = maxi(guarda.get(item, 0), int(m.custo(p)[item]))
	await _girar_maquinas(1800, guarda)
	for p in pesquisas:
		if m.pode_pesquisar(p):
			await _pesquisar(p)
	await _girar_maquinas(3000, guarda)
	for o in obras:
		if m.obras.todas(o).is_empty() and m.falta_para(o) == "":
			await _construir(o, _vaga(o, onde[o]))
			await _fechar_tela()
			await _girar_maquinas()
	var falta: Array = obras.filter(func(o: String) -> bool: return m.obras.todas(o).is_empty())
	if m.economia.na_mochila() > 0:
		await _vender_sobra()
	if falta.is_empty() and m.economia.moedas > 60 and m.pode_comprar_terra():
		await _comprar_terra()
	if m.cultivos.canteiros.keys().any(m.cultivos.vazio):
		await _abrir_caixote()
		await _encher_de(planta)
	await _fechar_tela()
	while m.cultivos.canteiros.size() < m.economia.terra and _grama() != Grade.NADA and not desistiu:
		if await _cavar([_grama()]) == 0:
			break
	sem = Guia.com_semente(m, planta)
	if sem != "":
		await _escolher(sem)
	await _cuidar()
	if not await _dormir_na_cama() and jogo.assistir.aberto:
		await _ate(func() -> bool: return not jogo.assistir.aberto, 9000)


## Milho vira fuba, fuba vira broa, milho vira ovo. Tudo vendido, e cada moeda conferida com o preco lido na tela.
func teste_cadeia() -> void:
	await _comecar(8)
	_ouvir_marcos()
	var m: Mundo = jogo.mundo
	var onde := {"moinho": Vector2i(20, 9), "forno": Vector2i(23, 9), "galinheiro": Vector2i(24, 13)}
	while _dia() < 14 and not marcos.has("vendeu ovo") and not desistiu:
		await _dia_de_fabrica("milho", ["forno", "esteira", "criacao"], ["moinho", "forno", "galinheiro"], onde)
		print("       dia %d: %d moedas, %s" % [_dia(), m.economia.moedas, m.economia.mochila.keys().filter(func(i: String) -> bool: return m.economia.total(i) > 0).map(func(i: String) -> String: return "%s %d" % [i, m.economia.total(i)])])
	_tabela(["construiu moinho", "pesquisou forno", "construiu forno", "vendeu broa", "pesquisou esteira", "pesquisou criacao", "construiu galinheiro", "pegou galinheiro", "vendeu ovo"])
	_igual(m.economia.moedas, caderneta, "as moedas no fim são a conta feita com os preços da tela")
	_certo(marcos.has("vendeu broa"), "a broa (duas etapas) foi vendida")
	_certo(marcos.has("vendeu ovo"), "o ovo (criação alimentada) foi vendido")
	await _conferir_guardado("com as máquinas rodando")
	await _terminar()


# ------------------------------------------------------------------ a vila
## A Capivara chega, ganha casa, conversa, ganha presente, janta e deixa pao na banca. O Tatu vem depois, e a ferragem dele vira barril.
func teste_vila() -> void:
	await _comecar(11)
	_ouvir_marcos()
	var m: Mundo = jogo.mundo
	await _rotina("repolho")
	_igual(m.vila.esperando, "capivara", "no dia 2 a Capivara está no portão")
	await _arrumar_a_vila()
	await _rotina("repolho")
	_certo(m.vila.chegou("capivara"), "no outro dia ela mora aqui")
	if not _tem_rua():
		print("       ninguém na rua nesta versão: conversa, presente e pedido esperam a frente dos vizinhos")
		await _colher_tudo()
		await _jantar()
		_certo(m.vila.porcoes_na_mesa() > 0, "a comida está na mesa")
		await _terminar()
		return
	await _morar("capivara")
	_certo(await _visitar("capivara"), "primeiro dia com a Capivara")
	# comida na mesa, e no outro dia o que ela fez esta na banca
	var pronto := func() -> bool: return m.economia.total("ferragem") > 0 and (marcos.keys().any(func(k: String) -> bool: return k.begins_with("entregou pedido")))
	while not desistiu and _dia() < 16 and not pronto.call():
		await _arrumar_a_vila()
		var planta := "repolho"
		for p in m.vila.pedidos:                # alguem pediu uma planta da estacao: e ela que vai para a roca
			if m.na_estacao(p.item):
				planta = p.item
		await _colher_tudo()                    # quem mora aqui primeiro: a sobra e que vai para o caixote
		await _girar_maquinas()
		for id in m.vila.presentes():
			await _visitar(id)
		await _jantar()
		await _replantar(planta, true)
		var jantam := m.vila.presentes().filter(func(id: String) -> bool: return m.vila.nivel(id) > 0)
		var cabe := m.vila.porcoes_na_mesa() >= m.vila.presentes().size()
		await _dormir_na_cama()
		await _conferir_guardado("na manhã do dia %d" % _dia())
		if cabe:
			for id: String in jantam:
				var faz: String = m.ajustes.morador(id).produz
				_certo(m.vila.banca.get(faz, 0) > 0, "%s jantou e deixou %s na banca [dia %d]" % [id, faz, _dia()])
		if not m.vila.banca.is_empty():
			var tinha := m.vila.banca.duplicate()
			var antes := m.economia.mochila.duplicate()
			await _pegar_da_banca()
			for i: String in tinha:
				_igual(m.economia.total(i), int(antes[i]) + int(tinha[i]), "o que estava na banca (%s) veio para a mochila" % i)
	_tabela(["no_portao", "conversou", "construiu casa_capivara", "construiu mesa", "construiu banca", "presenteou", "pos_na_mesa", "subiu", "construiu casa_tatu", "pegou_da_banca", "entregou pedido de capivara", "entregou pedido de tatu"])
	# o que o Tatu fez vira obra
	_certo(m.economia.total("ferragem") > 0, "o Tatu deixou ferragem até o dia 12 [dia %d, %s, amizade %s]" % [_dia(), m.vila.presentes(), m.vila.estado])
	if m.economia.total("ferragem") > 0:
		var tinha := m.economia.total("ferragem")
		if m.economia.moedas < 45:
			await _rotina("repolho", false)
		if m.economia.moedas >= 45:
			await _construir("barril", _vaga("barril", Vector2i(18, 17), 0))
			await _fechar_tela()
			_igual(m.economia.total("ferragem"), tinha - 1, "o barril gastou uma ferragem")
	await _terminar()


## Alguem no portao: com a rua viva, vai la conversar e escolhe o lugar pela conversa. Sem ela, pelo martelo, como a dica manda.
func _receber(id: String, perto: Vector2i) -> void:
	var c: PainelConversa = jogo.telas[&"conversa"]
	var casa := "casa_" + id
	var q := _vaga(casa, perto)
	if _tem_rua() and await _chamar(id):
		_certo(not (await _ouvir_falas()).is_empty(), "%s se apresenta no portão" % id)
		_certo(c.botoes.has(&"lugar"), "a conversa no portão oferece escolher o lugar")
		if not c.botoes.has(&"lugar"):
			return
		await _aperte_este(c.botoes[&"lugar"])
		await _quadros(30)
		_certo(jogo.construir.aberto and jogo.construir.id == casa, "o botão abre o chão já com a casa na mão")
	await _construir(casa, q)
	await _fechar_tela()


## De manha cedo quem mora aqui esta perto da casa dele.
func _morar(id: String) -> void:
	if _tem_rua():
		var v: VilaViva = jogo.vila_viva
		var casa: Dictionary = jogo.mundo.obras.em(jogo.mundo.vila.casa_de(id))
		var d := v.onde(id).distance_to(Obras.meio(casa))
		_certo(d < 14.0, "%s está pela fazenda, a %.1f m da casa" % [id, d])


## Conversa, presente e pedido. Verdade se deu tudo.
func _visitar(id: String) -> bool:
	if not _tem_rua() or desistiu:
		return true
	var m: Mundo = jogo.mundo
	var c: PainelConversa = jogo.telas[&"conversa"]
	if not await _chamar(id):
		return false
	var pontos: int = m.vila.estado[id].pontos
	var nivel := m.vila.nivel(id)
	var falas := await _ouvir_falas()
	_certo(not falas.is_empty(), "%s tem o que dizer" % id)
	var item := ""
	for i: String in m.economia.mochila:
		if m.economia.total(i) > 0 and m.vila.gosto(id, i) != &"nao_curte" and (item == "" or m.vila.gosto(id, i) == &"ama"):
			item = i
	if item != "" and not m.vila.estado[id].deu and c.botoes.has(&"presentear"):
		var qual := await _dar(item)
		_certo(qual != "", "%s reage ao presente na tela" % id)
		_certo(m.vila.estado[id].pontos > pontos, "e a amizade sobe")
		falas.append_array(await _ouvir_falas())
	if c.visible and c.botoes.has(&"entregar"):
		for i in m.vila.pedidos.size():
			if m.vila.pedidos[i].de == id and m.vila.pode_entregar(i):
				var p: Dictionary = m.vila.pedidos[i]
				var antes := m.economia.moedas
				var tinha := m.economia.total(p.item)
				await _aperte_este(c.botoes[&"entregar"])
				_marco("entregou pedido de %s" % id)
				_igual(m.economia.moedas, antes + int(p.moedas), "o pedido paga o que o bilhete diz")
				_igual(m.economia.total(p.item), tinha - int(p.n), "e leva o que o bilhete pede")
				caderneta += int(p.moedas)
				falas.append_array(await _ouvir_falas())
				break
	if c.visible and c.botoes.has(&"tchau"):
		await _aperte_este(c.botoes[&"tchau"])
	if m.vila.nivel(id) > nivel:                # a festa conta o que abriu, e abriu mesmo
		_marco("%s nível %d" % [id, m.vila.nivel(id)])
		await _ate(func() -> bool: return not _com_tela(), 90)
		for x in m.vila.libera(id, m.vila.nivel(id)).slice(0, VilaMomento.CABEM):
			_certo(falas.any(func(f: String) -> bool: return x.nome in f), "a festa mostra que abriu %s: %s" % [x.nome, falas])
			if x.tipo == "construcao":
				await _pegar_peca(x.id)
				_certo(jogo.construir.id == x.id, "%s abriu no construir" % x.nome)
				await _fechar_tela()
	return await _ate(func() -> bool: return not _com_tela(), 90) or _falhou("dei tchau para %s e a conversa não fechou" % id)


## Poe na mesa o que da para uma porcao por boca. Se a mochila esta vazia, colhe amanha.
func _jantar() -> void:
	var m: Mundo = jogo.mundo
	var falta := m.vila.presentes().size() - m.vila.porcoes_na_mesa()
	if falta > 0 and not m.obras.todas("mesa").is_empty():
		await _por_na_mesa(falta)


# ------------------------------------------------------------------ a estacao
## Quatorze dias, a festa do dia 14, e a virada: semente nova na barra e no caixote, planta velha terminando de crescer.
func teste_estacao() -> void:
	await _comecar(31)
	_ouvir_marcos()
	var m: Mundo = jogo.mundo
	var soltos := 0
	while _dia() < 14 and not desistiu:
		await _arrumar_a_vila()
		if m.vila.cartas.any(func(c: Dictionary) -> bool: return not c.lida):
			await _ler_cartas()
		await _rotina("repolho", true, true)
		await _conferir_guardado("na manhã do dia %d" % _dia())
		var agora: int = _contar_nos().soltos
		if _dia() == 6:
			soltos = agora
		elif _dia() > 6:
			_certo(agora <= soltos + 4, "nenhum nó solto a mais: eram %d no dia 6, são %d no dia %d" % [soltos, agora, _dia()])
	_igual(_dia(), 14, "chegou ao dia da festa")
	# a festa
	await _colher_tudo()
	var tinha := m.economia.total("muda")
	_certo(await _encher_a_festa(), "com %d colheitas na mochila a festa enche" % m.economia.na_mochila())
	_igual(m.economia.pecas.get("coroa_festa", 0), 1, "o prêmio da festa fica no construir")
	_igual(m.economia.total("muda"), tinha + 4, "e as mudas vêm para a mochila")
	await _construir("coroa_festa", _vaga("coroa_festa", Vector2i(18, 17), 0))
	await _fechar_tela()
	# na vespera da virada: duas plantas que passam da estacao, e semente que sobra na mao
	await _vender_sobra()
	await _comprar_semente("abobora", 2)
	await _fechar_tela()
	await _escolher("abobora")
	await _cuidar()
	await _replantar("repolho")
	await _comprar_semente("milho", 2)
	await _fechar_tela()
	var velhas := {}
	for q in m.cultivos.canteiros:
		velhas[q] = m.cultivos.canteiros[q].cultivo
	_certo(velhas.values().has("abobora") and velhas.values().has("repolho"), "as duas estão na terra na véspera da virada")
	await _dormir_na_cama()
	_igual(_dia(), 15, "virou o verão")
	await _quadros(60)
	await _foto("virou a estacao")
	_certo(_le("Verão"), "a tela diz que é verão: %s" % [_escrito()])
	if _com_tela():
		await _fechar_tela()
	for nova: String in ["tomate", "abacaxi", "melancia"]:
		_certo(_na_barra(nova), "%s está na barra" % nova)
	for velha: String in ["repolho", "milho", "abobora"]:
		_certo(not _na_barra(velha), "%s saiu da barra" % velha)
	for q: Vector2i in velhas:
		_igual(m.cultivos.canteiros[q].cultivo, velhas[q], "a planta velha segue na terra em %s" % q)
	await _abrir_caixote("Sementes")
	_certo(_le("Tomate") and not _le("Repolho"), "o caixote vende as sementes do verão")
	await _foto("sementes do verao")
	await _fechar_tela()
	await _rotina("tomate")
	_certo(marcos.has("plantou tomate"), "o tomate vai para a terra")
	for dia in 3:
		await _rotina("tomate")
	_certo(m.cultivos.canteiros.values().all(func(c: Dictionary) -> bool: return c.cultivo != "abobora"), "a abóbora da primavera cresceu e foi colhida no verão")
	_tabela(["construiu mesa", "festa_ganha", "construiu coroa_festa", "plantou tomate", "colheu abobora", "colheu tomate"])
	await _terminar()


## Casa de quem esta no portao, mesa e banca: o que a vila ganha de graca vai para o chao.
func _arrumar_a_vila() -> void:
	var m: Mundo = jogo.mundo
	if _com_tela():
		await _fechar_tela()
	if m.vila.esperando != "":
		await _receber(m.vila.esperando, Vector2i(12, 14))
	for id: String in ["mesa", "banca"]:
		if m.obras.todas(id).is_empty() and m.economia.pecas.get(id, 0) > 0:
			await _construir(id, _vaga(id, Vector2i(12, 18)))
	await _fechar_tela()
