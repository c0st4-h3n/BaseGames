extends "res://testes/robo_dedo.gd"
## As jornadas compridas, uma parte por vez e em paralelo: rodar.tscn -- so=jornada_longa:cadeia

const E := preload("res://testes/vila_estados.gd")   ## so nos casos reduzidos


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


## Seguindo so as dicas, a terra seca tambem volta a viver: a dica diz onde, e o robo chega la por ela.
func teste_dica_ate_a_terra() -> void:
	await _comecar(77)
	_ouvir_marcos()
	await _viver_pela_dica(func() -> bool: return marcos.has("reviveu sul"), 30)
	_tabela(["construiu esteira", "entregou broa", "pesquisou irrigador", "chamou sul", "cortou", "reviveu sul"])
	_certo(marcos.has("chamou sul"), "a dica leva a chamar o João")
	_certo(marcos.has("reviveu sul"), "a dica leva até a primeira terra")
	await _conferir_guardado("depois da terra")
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


## Milho vira fuba, fuba vira broa, e a Filo chega e bota ovo na granja. Tudo vendido, e cada moeda conferida com o preco lido na tela.
func teste_cadeia() -> void:
	await _comecar(8)
	_ouvir_marcos()
	var m: Mundo = jogo.mundo
	var onde := {"moinho": Vector2i(20, 9), "forno": Vector2i(23, 9)}
	while _dia() < 14 and not (marcos.has("vendeu ovo") and marcos.has("vendeu broa")) and not desistiu:
		await _arrumar_a_vila()
		await _dia_de_fabrica("milho", ["forno", "esteira"], ["moinho", "forno"], onde)
		print("       dia %d: %d moedas, %s" % [_dia(), m.economia.moedas, m.economia.mochila.keys().filter(func(i: String) -> bool: return m.economia.total(i) > 0).map(func(i: String) -> String: return "%s %d" % [i, m.economia.total(i)])])
	_tabela(["construiu moinho", "pesquisou forno", "construiu forno", "vendeu broa", "pesquisou esteira", "construiu casa_galinha", "construiu granja", "pegou granja", "vendeu ovo"])
	_igual(m.economia.moedas, caderneta, "as moedas no fim são a conta feita com os preços da tela")
	_certo(marcos.has("vendeu broa"), "a broa (duas etapas) foi vendida")
	_certo(marcos.has("vendeu ovo"), "o ovo da granja foi vendido")
	await _conferir_guardado("com as máquinas rodando")
	await _terminar()


## O ano inteiro: a primavera monta as maquinas, o verao e o outono passam com uma visita por semana, e no inverno o trigo vira farinha.
func teste_ano_ate_o_trigo() -> void:
	await _comecar(8)
	_ouvir_marcos()
	var m: Mundo = jogo.mundo
	var onde := {"moinho": Vector2i(20, 9), "forno": Vector2i(23, 9)}
	while _dia() < 14 and m.obras.todas("granja").is_empty() and not desistiu:
		await _arrumar_a_vila()
		await _dia_de_fabrica("milho", ["forno", "esteira"], ["moinho", "forno"], onde)
	_certo(not m.obras.todas("granja").is_empty(), "a granja da Filó saiu ainda na primavera [dia %d]" % _dia())
	var visto := {}
	while _dia() < 43 and not desistiu:
		if _com_tela():
			await _fechar_tela()
		var estacao: String = m.da_estacao()[0].id
		if not visto.has(estacao) or _dia() % 7 == 0:
			visto[estacao] = _dia()
			for o in m.obras.feitas.values():
				if m.acao_na_obra(o) == &"consertar":
					await _consertar(o)
			await _rotina(estacao, false)
			await _conferir_guardado("no dia %d" % _dia())
		var hoje := _dia()
		if not await _dormir_na_cama() and jogo.assistir.aberto:
			await _ate(func() -> bool: return not jogo.assistir.aberto, 9000)
		if _dia() == hoje:
			break
	_igual(_dia(), 43, "chegou ao inverno")
	_igual(visto.keys(), ["repolho", "tomate", "girassol"], "uma planta de cada estação passou pela roça")
	if _com_tela():
		await _fechar_tela()
	await _foto("inverno")
	for nova: String in ["trigo", "cenoura", "morango"]:
		_certo(_na_barra(nova), "%s está na barra" % nova)
	while _dia() < 47 and not (marcos.has("vendeu farinha") and marcos.has("vendeu ovo")) and not desistiu:
		await _colher_tudo()
		await _girar_maquinas(3600)
		await _replantar("trigo")
		if not await _dormir_na_cama() and jogo.assistir.aberto:
			await _ate(func() -> bool: return not jogo.assistir.aberto, 9000)
	_tabela(["construiu granja", "plantou tomate", "plantou girassol", "plantou trigo", "colheu trigo", "vendeu farinha", "vendeu ovo"])
	_certo(marcos.has("vendeu farinha"), "o trigo virou farinha e foi vendido")
	_certo(marcos.has("vendeu ovo"), "e os ovos da granja também")
	_igual(m.economia.moedas, caderneta, "as moedas de um ano inteiro são a conta feita com os preços da tela")
	await _terminar()


# ------------------------------------------------------------------ a vila
## A Capivara chega, ganha casa, conversa, ganha presente, janta e deixa pao na banca. O Tatu vem depois, e a ferragem dele vira barril.
func teste_vila() -> void:
	await _comecar(11)
	_ouvir_marcos()
	var m: Mundo = jogo.mundo
	await _rotina("repolho")
	_igual(m.vila.esperando, "capivara", "no fim do dia 1 a Capivara já está na estrada")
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
	var pronto := func() -> bool: return m.economia.total("ferragem") >= 2 and (marcos.keys().any(func(k: String) -> bool: return k.begins_with("entregou pedido")))
	while not desistiu and _dia() < 18 and not pronto.call():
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
	_certo(m.economia.total("ferragem") >= 2, "o Tatu deixou duas ferragens até o dia 18 [dia %d, %s, amizade %s]" % [_dia(), m.vila.presentes(), m.vila.estado])
	if m.economia.total("ferragem") >= 2:
		var tinha := m.economia.total("ferragem")
		while m.economia.moedas < 170 and _dia() < 18 and not desistiu:
			await _rotina("repolho")
		if m.falta_para("carrinho_mao") == "":
			await _construir("carrinho_mao", _vaga("carrinho_mao", Vector2i(18, 17), 0))
			await _fechar_tela()
			_igual(m.economia.total("ferragem"), tinha - 2, "o carrinho de mão gastou as ferragens")
		else:
			_falhou("com ferragem e moedas o carrinho de mão não sai: %s" % m.falta_para("carrinho_mao"))
	# madeira se tira com o machado da barra, no arbusto do quintal
	var paus := m.economia.total("madeira")
	_certo(await _juntar("madeira", paus + 2), "o machado tira madeira dos arbustos: tinha %d, tem %d" % [paus, m.economia.total("madeira")])
	await _terminar()


## Um dia inteiro olhando a rua: quem mora aqui anda, nao entra em obra nem some, e atende quando se chega perto, a qualquer hora.
func teste_vizinhos_na_rua() -> void:
	await _comecar(11)
	var m: Mundo = jogo.mundo
	if not _tem_rua():
		print("       ninguém na rua nesta versão")
		await _terminar()
		return
	await _rotina("repolho")
	var chegou: Vector2 = jogo.vila_viva.onde(m.vila.esperando)
	await _ir_ate(chegou + Vector2(0, -2.5), 0.4, Callable(), 900)
	await _foto("no portao")
	var alto := _tela().size.y
	var pes: Vector2 = jogo.ambiente.camera.unproject_position(Vector3(chegou.x, 0.0, chegou.y))
	print("       quem chegou está em %s: os pés aparecem em %s, numa tela de %.0f de alto" % [chegou, pes.round(), alto])
	await _arrumar_a_vila()
	while _dia() < 5 and not desistiu:
		await _rotina("repolho")
		await _arrumar_a_vila()
	await _colher_tudo()
	var v: Node = jogo.vila_viva
	var quem: Array = m.vila.presentes()
	_certo(not quem.is_empty(), "alguém já mora aqui no dia 5")
	var andou := {}
	var antes := {}
	var parado := {}
	var dentro := {}
	var falou := 0
	var proxima := 0.0
	while m.relogio.parte() < 0.7 and not desistiu:
		await _quadros(6)
		for id: String in quem:
			if v.em_casa(id):
				antes.erase(id)
				continue
			var p: Vector2 = v.onde(id)
			if antes.has(id):
				var passo: float = p.distance_to(antes[id])
				andou[id] = andou.get(id, 0.0) + passo
				_certo_so_se(passo < 1.5, "%s pulou %.1f m de um lugar para outro" % [id, passo])
			antes[id] = p
			if jogo.cenario.dentro(p, -0.6):           # a frente da casa, em cima do piso dela, e lugar de ficar
				var onde := "%s em (%.1f, %.1f)%s" % [_obra_em(p), p.x, p.y, " " + v.sei[id].assento if v.sei[id].assento != "" else ""]
				dentro[id + ": " + onde] = dentro.get(id + ": " + onde, 0) + 1
				if dentro[id + ": " + onde] == 12:
					await _foto("dentro de obra " + id)
		if m.relogio.parte() >= proxima:
			proxima = m.relogio.parte() + 0.15
			for id: String in quem:
				if not v.em_casa(id):
					var de := _agora()
					if await _chamar(id):
						await _ouvir_falas()
						if _com_tela():
							await _fechar_tela()
						falou += 1
						parado[id] = maxf(parado.get(id, 0.0), _agora() - de)
					antes.clear()
	print("       andaram %s m; conversas %d; a mais demorada, com a caminhada, %s s; dentro de obra %s" % [andou, falou, parado, dentro])
	for id: String in quem:
		_certo(andou.get(id, 0.0) > 3.0, "%s andou pela fazenda: %.1f m" % [id, andou.get(id, 0.0)])
	_certo(dentro.is_empty(), "ninguém atravessou obra: %s" % [dentro])
	_certo(falou >= quem.size() * 2, "deu para conversar ao longo do dia: %d vezes" % falou)
	await _foto("na rua")
	await _terminar()


func _obra_em(p: Vector2) -> String:
	for o: Dictionary in jogo.mundo.obras.feitas.values():
		if Obras.distancia(o, p) < 0.3:
			return o.id
	return "coisa do cenário"


func _certo_so_se(vale: bool, aviso: String) -> void:
	if not vale:
		_certo(false, aviso)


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
				await _ver_peca(x.id)
				_certo(not jogo.construir.painel.loja.preso(jogo.ajustes.construcao(x.id)), "%s abriu no construir" % x.nome)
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
	for id: String in ["mesa", "banca", "granja", "leiteria", "fiacao"]:
		if m.obras.todas(id).is_empty() and m.economia.pecas.get(id, 0) > 0:
			await _construir(id, _vaga(id, Vector2i(12, 18) if id in ["mesa", "banca"] else Vector2i(24, 13)))
	await _fechar_tela()


# ------------------------------------------------------------------ o ataque
## Do primeiro dia ate a tarde do ataque: a tela avisa na vespera, avisa no dia, e a besta fica do lado de onde eles vem.
func _ate_a_tarde_do_ataque(bestas := 1) -> bool:
	var m: Mundo = jogo.mundo
	var avisou := false
	while _dia() < 7 and not desistiu:
		await _arrumar_a_vila()
		var s := m.sinal()
		if s.get("quando", "") == "hoje":
			break
		await _rotina("repolho", true, true)
		if m.sinal().get("quando", "") == "amanha":
			avisou = await _ate(func() -> bool: return _le("pegadas"), 600) # o recado da manha pode vir em duas folhas
			_certo(avisou, "na véspera a tela fala das pegadas: %s" % [_escrito()])
			await _foto("vespera")
	_certo(m.sinal().get("quando", "") == "hoje", "o primeiro ataque vem na primeira semana (dia %d)" % _dia())
	_certo(_le("Hoje à noite"), "no dia, o aviso fica na tela: %s" % [_escrito()])
	await _colher_tudo()
	await _replantar("repolho", true)
	var lado: int = m.sinal().lados[0]
	var perto := Vector2i(16, 13) + Vector2i((Mapa.RUMO[lado] * Vector2(8, 5)).round())
	for i in bestas:
		if m.economia.moedas >= 50:
			await _construir("besta", _vaga("besta", perto))
	if m.economia.moedas >= 15:
		var q := _vaga("cerca", perto + Vector2i(2, 0))
		await _riscar_no_chao("cerca", [q, q + Vector2i(1, 0), q + Vector2i(2, 0)] as Array[Vector2i])
	await _fechar_tela()
	_certo(not m.obras.todas("besta").is_empty(), "deu para construir ao menos uma besta antes da primeira noite")
	print("       defesa: %d bestas, %d cercas, %d plantas, %d moedas [dia %d, %.0f s, %d toques]" % [m.obras.todas("besta").size(), m.obras.todas("cerca").size(), m.cultivos.canteiros.size(), m.economia.moedas, _dia(), _agora(), toques])
	return not desistiu


## A noite na rua, a manha com os numeros, o replay igualzinho, o conserto.
func teste_ataque() -> void:
	await _comecar(11)
	var m: Mundo = jogo.mundo
	await _ate_a_tarde_do_ataque()
	await _ir_ate(Grade.centro(m.obras.todas("besta")[0].q) + Vector2(0, 1.4), 0.4)
	await _esperar_a_noite()
	_certo(jogo.assistir.na_rua, "quem está fora quando anoitece fica na rua, de lanterna")
	var noite := {}
	var comeco := relogio
	await _quadros(60)
	await _foto("rua")
	var fez := await _ajudar_na_rua(noite)
	var foi := m.estrago.duplicate() if m.ataque != null else {}
	print("       na rua: %s em %.0f s, caíram %s de %s, %s plantas" % [fez, (relogio - comeco) / 60.0, foi.get("cairam"), foi.get("vieram"), foi.get("plantas")])
	_certo(fez["Espantar"] > 0, "deu para espantar alguém com a lanterna")
	var hoje := _dia()
	await _ate(func() -> bool: return _dia() != hoje, 1200)
	await _ate(func() -> bool: return jogo.manha.visible, 400)
	await _quadros(60)
	_certo(jogo.manha.visible, "de manhã o resumo da noite aparece")
	await _foto("manha")
	_certo(_le("%d de %d" % [foi.get("cairam", -1), foi.get("vieram", -1)]), "o resumo conta %s de %s: %s" % [foi.get("cairam"), foi.get("vieram"), _escrito()])
	# o replay, em 4x, passo a passo igual ao que passou na tela
	var antes: Dictionary = JSON.parse_string(JSON.stringify(m.para_dados()))
	await _aperte("replay" if _tem_botao("Ver o replay") else "Rever a noite")
	await _ate(func() -> bool: return jogo.assistir.aberto and jogo.assistir.replay, 60)
	await _quadros(20)
	await _foto("replay")
	for i in 2:
		await _aperte_este(jogo.assistir.painel._velocidade[1])
	var visto := {}
	for i in 5400:
		if jogo.assistir.mundo == null or jogo.assistir.mundo.ataque == null or jogo.assistir.mundo.ataque.acabou:
			break
		_anotar_a_noite(visto)
		await _quadros(1)
	var iguais := 0
	var outro := -1
	for p: int in visto:
		if noite.has(p):
			iguais += 1
			if visto[p] != noite[p] and (outro < 0 or p < outro):
				outro = p
	_certo(iguais > 50, "o replay mostra os mesmos passos da noite (%d em comum)" % iguais)
	_igual(outro, -1, "e cada bicho está no mesmo lugar em cada um deles")
	_igual(jogo.assistir.mundo.estrago.cairam, foi.get("cairam"), "o replay acaba com o mesmo número de caídos")
	_igual(jogo.assistir.mundo.estrago.plantas, foi.get("plantas"), "e com as mesmas plantas perdidas")
	_igual(_diferenca(antes, JSON.parse_string(JSON.stringify(m.para_dados())), ""), "", "ver o replay não muda nada na fazenda")
	await _aperte("Fechar")
	await _quadros(30)
	if _com_tela():
		await _fechar_tela()
	await _consertar_tudo()
	await _conferir_guardado("depois do ataque")
	await _terminar()


func _consertar_tudo() -> void:
	var m: Mundo = jogo.mundo
	for q: Vector2i in m.obras.feitas.keys():
		if m.obras.feitas[q].rachada:
			await _consertar(m.obras.em(q))
			_marco("consertou %s" % m.obras.em(q).id)


## A mesma noite sem ajuda: uma pela janela, outra dormindo. As duas tem que acabar igual.
func teste_ataque_sem_ajuda() -> void:
	var fim: Array[Dictionary] = []
	for modo: String in ["janela", "dormindo"]:
		await _comecar(11)
		var m: Mundo = jogo.mundo
		await _ate_a_tarde_do_ataque()
		var hoje := _dia()
		if modo == "janela":
			await _esperar_a_noite()
			await _aperte("Ver da janela")
			await _quadros(30)
			await _foto("janela")
			_certo(not jogo.assistir.na_rua and _tem_botao("Sair e ajudar"), "da janela dá para voltar para a rua")
			await _aperte("1x")
			_certo(_tem_botao("2x"), "e para acelerar")
			await _ate(func() -> bool: return _dia() != hoje, 9000)
		else:
			await _dormir_na_cama()
		await _ate(func() -> bool: return jogo.manha.visible, 600)
		await _quadros(60)
		_certo(jogo.manha.visible, "%s: o resumo aparece de manhã" % modo)
		await _foto("manha %s" % modo)
		var e: Dictionary = m.foto.get("estrago", {}) if m.foto.has("estrago") else {}
		fim.append({texto = " / ".join(_escrito()), plantas = m.cultivos.canteiros.values().map(func(c: Dictionary) -> String: return c.cultivo), raspas = m.economia.total("raspa"), e = e})
		print("       %s: %s" % [modo, fim[-1].texto])
		if _com_tela():
			await _fechar_tela()
		await _conferir_guardado("depois da noite %s" % modo)
		await _terminar()
	_igual(fim[0].texto, fim[1].texto, "ver da janela e dormir dão a mesma noite")
	_igual(fim[0].plantas, fim[1].plantas, "com as mesmas plantas comidas")
	_igual(fim[0].raspas, fim[1].raspas, "e as mesmas raspas")


## A segunda semana traz o Grandao. No meio da noite o app fecha sem avisar: ao abrir, a mesma noite continua de onde estava.
func teste_ataque_do_grandao() -> void:
	await _comecar(11)
	var m: Mundo = jogo.mundo
	await _ate_a_tarde_do_ataque()
	await _dormir_na_cama()
	await _ate(func() -> bool: return jogo.manha.visible, 600)
	while _dia() < 14 and m.sinal().get("quando", "") != "hoje" and not desistiu:
		await _arrumar_a_vila()
		await _consertar_tudo()
		await _rotina("milho", true, true)
	_certo(m.sinal().get("quando", "") == "hoje", "o segundo ataque vem na segunda semana (dia %d)" % _dia())
	await _colher_tudo()
	await _replantar("milho", true)
	# cerca na frente de onde eles vem, e mais uma besta
	var lado: int = m.sinal().lados[0]
	var perto := Vector2i(16, 13) + Vector2i((Mapa.RUMO[lado] * Vector2(9, 6)).round())
	await _construir("besta", _vaga("besta", perto))
	var q := _vaga("cerca", perto + Vector2i(1, 1))
	await _riscar_no_chao("cerca", [q, q + Vector2i(1, 0), q + Vector2i(2, 0), q + Vector2i(3, 0)] as Array[Vector2i])
	await _fechar_tela()
	await _ir_ate(Grade.centro(m.obras.todas("besta")[0].q) + Vector2(0, 1.4), 0.4)
	await _esperar_a_noite()
	await _quadros(60)
	await _foto("grandao chegando")
	var noite := {}
	var fez := await _ajudar_na_rua(noite, 700)
	var e := m.estrago.duplicate()
	var passos: int = m.ataque.passos
	_certo(not m.ataque.acabou, "a noite do Grandão ainda está no meio depois de %d passos" % passos)
	_fechar_o_jogo(true)                        # saiu para atender: o sistema mata o app depois
	await _reabrir()
	m = jogo.mundo
	_certo(m.ataque != null and jogo.assistir.aberto, "reabrindo no meio do ataque, a noite continua")
	if m.ataque != null:
		_certo(absi(m.ataque.passos - passos) < 12, "no mesmo passo: era %d, voltou no %d" % [passos, m.ataque.passos])
		_igual(m.estrago.cairam, e.cairam, "com os mesmos caídos")
		_igual(m.ajudas.size(), int(e.ajudas), "e as mesmas ajudas")
	await _foto("noite reaberta")
	if jogo.assistir.aberto and not jogo.assistir.na_rua:
		await _aperte("Sair e ajudar")
	var mais := await _ajudar_na_rua(noite)
	for k: String in mais:
		fez[k] += mais[k]
	e = m.estrago.duplicate()
	print("       Grandão: %s, caíram %d de %d, %d plantas, %d cercas, %d itens" % [fez, e.cairam, e.vieram, e.plantas, e.cercas, e.itens])
	_certo(fez["Espantar"] > 0 and fez["Levantar"] > 0, "deu para espantar e para levantar cerca pelo botão: %s" % fez)
	var hoje := _dia()
	await _ate(func() -> bool: return _dia() != hoje, 1500)
	await _ate(func() -> bool: return jogo.manha.visible, 400)
	await _quadros(60)
	await _foto("manha do grandao")
	_certo(_le("%d de %d" % [e.cairam, e.vieram]), "o resumo conta %d de %d: %s" % [e.cairam, e.vieram, _escrito()])
	if e.venceu:
		_igual(m.economia.pecas.trofeu_grandao, 1, "venceu o Grandão: troféu guardado uma vez só")
	await _fechar_tela()
	await _consertar_tudo()
	await _rotina("milho")
	await _conferir_guardado("no dia seguinte ao Grandão")
	await _terminar()


# ------------------------------------------------------------------ a terra
## Junta o dinheiro, recebe o Mestre Joao, chama ele para a Terra de baixo, limpa junto, fecha o jogo no meio da obra,
## ve a terra reviver, constroi nela, abre canteiro, planta e colhe.
func teste_terra() -> void:
	await _comecar(31)
	_ouvir_marcos()
	var m: Mundo = jogo.mundo
	var preco: int = int(m.terras.dados("sul").preco)
	while (m.economia.moedas < preco + 160 or not m.vila.chegou("joao")) and _dia() < 16 and not desistiu:
		await _arrumar_a_vila()
		await _rotina("repolho", true, true)
	await _arrumar_a_vila()
	_certo(m.vila.chegou("joao"), "o Mestre João já mora aqui [dia %d]" % _dia())
	await _rotina("repolho", false)
	_marco("juntou para a terra")
	_certo(await _chamar_para("sul"), "o João vai para a Terra de baixo")
	_marco("chamou o João")
	await _quadros(30)
	await _foto("terra em obra")
	var hoje := _dia()
	var tinha := m.objetos.em("sul").size()
	var paus := m.economia.total("madeira")
	var fez := await _limpar("sul", 6)
	_igual(fez, 6, "seis moitas e pedras saem no dedo")
	_certo(m.objetos.em("sul").size() <= tinha - 6 and m.economia.total("madeira") > paus, "e viram madeira na mochila")
	await _foto("limpando")
	await _conferir_guardado("no meio da obra")
	_fechar_o_jogo(true)
	await _reabrir()
	m = jogo.mundo
	_ouvir_marcos()
	_certo(m.terras.em_obra.has("sul") and m.objetos.em("sul").size() <= tinha - 6, "fechou e abriu: a obra segue de onde estava")
	while not m.terras.vivas.has("sul") and _dia() < hoje + 7 and not desistiu:
		if _com_tela():
			await _fechar_tela()
		await _limpar("sul", 12)
		if m.terras.vivas.has("sul"):
			break
		await _rotina("repolho")
	_certo(m.terras.vivas.has("sul"), "a terra reviveu [%d dias de obra, faltavam %d]" % [_dia() - hoje, m.objetos.em("sul").size()])
	_marco("reviveu")
	if jogo.cenario.festejando() or not jogo._por_festejar.is_empty():
		_certo(await _ver_a_festa(), "a festa da terra começa e acaba")
	await _foto("reviveu")
	await _quadros(40)
	_certo(_direcional() != null and jogo.hud._construir.is_visible_in_tree(), "e os controles voltam")
	var pag: VilaPagTerras
	# construir la
	pag = await _abrir_terras()
	await _aperte_este(pag.pedacos["sul"])
	await _quadros(10)
	await _aperte("Construir aqui")
	await _quadros(40)
	_certo(jogo.construir.aberto, "o botão do caderno leva direto para construir")
	await _foto("construir na terra nova")
	var q := _vaga("cerca", Vector2i(17, 28))
	_certo(m.terras.area("sul").has_point(q), "há lugar na terra nova: %s" % q)
	await _riscar_no_chao("cerca", [q, q + Vector2i(1, 0), q + Vector2i(2, 0)] as Array[Vector2i])
	_certo(m.obras.id_em(q) == "cerca", "a cerca ficou na terra nova")
	await _fechar_tela()
	# plantar la
	if m.economia.terra <= m.cultivos.canteiros.size():
		await _comprar_terra()
		await _fechar_tela()
	_certo(m.economia.terra > m.cultivos.canteiros.size(), "a terra nova deixa abrir mais canteiros (%d de %d)" % [m.cultivos.canteiros.size(), m.economia.terra])
	var onde := Grade.NADA
	for y in range(27, 33):
		for x in range(8, 24):
			if onde == Grade.NADA and m.cabe(Vector2i(x, y)) and not m.obras.tem(Vector2i(x, y)) and _pisa(Grade.centro(Vector2i(x, y))) and _reto(Grade.centro(Vector2i(x, y)), Grade.centro(Vector2i(x, y)) + Vector2(0, 1)):
				onde = Vector2i(x, y)
	_certo(await _cavar([onde]) == 1, "abre canteiro na terra nova, em %s" % onde)
	await _foto("na terra nova")
	await _cuidar()                             # o que esta no ponto sai primeiro, e abre lugar tambem
	await _comprar_semente("repolho", m.cultivos.canteiros.keys().filter(m.cultivos.vazio).size() + 1)
	await _fechar_tela()
	await _escolher("repolho")
	await _cuidar()
	var la := m.cultivos.canteiros.keys().filter(func(x: Vector2i) -> bool: return m.terras.area("sul").has_point(x))
	_igual(la.size(), 1, "um canteiro na terra nova")
	_igual(m.cultivos.canteiros[la[0]].cultivo if not la.is_empty() else "", "repolho", "e com repolho plantado")
	_marco("plantou na terra nova")
	await _dormir_na_cama()
	await _conferir_guardado("com a terra nova viva")
	_fechar_o_jogo(true)
	await _reabrir()
	m = jogo.mundo
	_certo(m.terras.vivas.has("sul"), "fechou e abriu: a terra segue viva")
	if _com_tela():
		await _fechar_tela()
	await _colher_tudo()
	_certo(m.cultivos.vazio(la[0]), "e o repolho de lá foi colhido")
	await _terminar()


# ------------------------------------------------------------------ o personagem e a casa por dentro
## Primeira vez: cria a pessoa so com o dedo, com ligacao e com o app morto no meio, e sai jogando com ela.
func teste_criar() -> void:
	await _abrir_pela_primeira_vez(11)
	var t: Painel = jogo.telas[&"criar"]
	if not _tem_criar():
		print("       a tela de criar ainda não chegou nesta versão")
		await _terminar()
		return
	_certo(t.visible, "o jogo novo abre criando a pessoa")
	await _voltar_do_celular()
	_certo(t.visible, "voltar não pula a primeira vez")
	await _foto("1 corpo")
	var de := relogio
	await _criar_ate("rosto", t)
	await _ligacao()
	_certo(t.visible and t.aba == &"rosto", "a ligação no meio não perde o lugar")
	await _fechar_o_jogo()
	await _reabrir_sem_ninguem()
	t = jogo.telas[&"criar"]
	_certo(t.visible, "app morto no meio da criação: abre criando de novo")
	for aba: String in ["rosto", "cabelo", "roupa", "nome"]:
		await _criar_ate(aba, t)
		await _foto("2 " + aba)
	var a: Aparencia = jogo.mundo.aparencia
	await _aperte("Começar!")
	_certo(await _ate(func() -> bool: return not _com_tela(), 400), "começou")
	_certo(a.feito and a.nome != "", "a pessoa está pronta, e se chama %s" % a.nome)
	var cara := JSON.stringify(a.para_dados())
	print("       criar a pessoa: %.0f s, %d toques" % [(relogio - de) / 60.0, toques])
	await _quadros(30)
	await _foto("3 na fazenda")
	_certo(_direcional() != null and _dica() != "", "e a primeira dica está na tela: %s" % _dica())
	await _colher_tudo()
	_certo(jogo.mundo.economia.total("repolho") > 0, "e ela colhe")
	await _fechar_o_jogo()
	await _reabrir_sem_ninguem()
	_certo(not jogo.telas[&"criar"].visible, "não pergunta de novo")
	_igual(JSON.stringify(jogo.mundo.aparencia.para_dados()), cara, "e é a mesma pessoa")
	await _terminar()


## Do icone ao fim do segundo dia, sem pular nada: cria a pessoa, segue so o que a tela diz, entra em casa e dorme la dentro.
## Cada frase nova vira uma linha com segundos e toques, e uma foto. E o ensaio de quem nunca viu o jogo.
func teste_primeira_vez() -> void:
	await _abrir_pela_primeira_vez(11)
	_ouvir_marcos()
	var m: Mundo = jogo.mundo
	var t: Painel = jogo.telas[&"criar"]
	await _passo("abriu o jogo")
	if _tem_criar():
		for aba: String in ["rosto", "cabelo", "roupa", "nome"]:
			await _ler(" ".join(_escrito()).left(60))
			await _criar_ate(aba, t)
			await _passo("criar, pagina " + aba)
		await _ler("E o nome, qual é? Alex Duda Ariel")
		await _aperte_este(t._campos.nome.get_parent().find_child("Ideias", true, false).get_child(0))
		await _quadros(20)
		_certo(m.aparencia.nome != "", "tocar numa ideia dá o nome: %s" % m.aparencia.nome)
		await _passo("escolheu o nome")
		await _aperte("Começar!")
		_certo(await _ate(func() -> bool: return not _com_tela(), 400), "a roda sai e o jogo começa")
	await _passo("na fazenda, pode andar")
	await _dia_de_quem_chegou(1)
	# a noite: a porta tem dois botoes, e a pessoa curiosa entra
	if _tem_quarto() and _dia() == 1 and await _entrar_em_casa():
		await _passo("entrou em casa")
		if await _achar_dentro("Dormir"):
			await _passo("achou onde dormir")
			await _aperte("Dormir")
			await _quadros(10)
			if jogo.pergunta.visible:
				await _ler(jogo.pergunta._texto.text)
				await _passo("a pergunta de dormir")
				await _calma()
				await _aperte("Dormir", jogo.pergunta)
			await _acordar(1)
			await _passo("acordou")
			if await _achar_dentro("Sair"):
				await _aperte("Sair")
				await _ate(func() -> bool: return not jogo.por_dentro.aberto and not jogo.por_dentro.passando(), 400)
			await _passo("saiu de casa")
	_igual(_dia(), 2, "a primeira noite passou")
	await _dia_de_quem_chegou(2)
	await _dormir_na_cama()
	_igual(_dia(), 3, "a segunda noite passou")
	await _passo("terceiro dia")
	print("       a dica não disse o que fazer %d vezes" % sem_ordem)
	await _conferir_guardado("na manhã do dia 3")
	_certo(sem_ordem == 0, "nos dois primeiros dias a tela sempre disse o que fazer")
	await _terminar()


## Faz o que a frase da tela manda ate ela mandar dormir, ou ate nao haver mais ordem que se consiga cumprir.
func _dia_de_quem_chegou(dia: int) -> void:
	var ultima := ""
	var teima := 0
	while _dia() == dia and not desistiu and jogo.mundo.relogio.parte() < 0.9:
		if _com_tela():
			await _ler(" ".join(_escrito()).left(120))
			await _passo("uma tela por cima")
			await _fechar_tela()
		await _quadros(20)
		var d := _dica()
		if _ordem(d) == &"dormir":
			await _passo("dica: " + d)
			await _ler(d)
			return
		if d != ultima:
			ultima = d
			teima = 0
			await _passo("dica: " + d if d != "" else "sem dica nenhuma")
			await _ler(d)
		teima += 1
		if teima > 3:
			await _passo("fiz e a frase não mudou: " + d)
			sem_ordem += 1
			return
		if not await _obedecer(d):
			await _passo("não consegui: " + d if d != "" else "fiquei sem saber")
			sem_ordem += 1
			await _colher_tudo()
			if teima > 1:
				return


var _passo_antes := [0.0, 0]


func _passo(nome: String) -> void:
	print("       %5.0f s (+%3.0f)  %3d toques (+%2d)  dia %d %2.0f%%  %3d moedas   %s" % [_agora(), _agora() - _passo_antes[0], toques, toques - _passo_antes[1], _dia(), jogo.mundo.relogio.parte() * 100.0, jogo.mundo.economia.moedas, nome])
	_passo_antes = [_agora(), toques]
	await _foto(nome.left(48))


## Toque nervoso no botao verde nao pula o rosto, o cabelo e a roupa.
func teste_criar_com_pressa() -> void:
	await _abrir_pela_primeira_vez(11)
	if _tem_criar():
		var t: Painel = jogo.telas[&"criar"]
		await _martelar(_visto(_achar("Próximo").c).get_center(), 3)
		await _quadros(30)
		_igual(t.aba, &"rosto", "três toques rápidos em Próximo passam uma página só")
	await _terminar()


## Escolhe uma opcao e uma cor nesta pagina e vai para a seguinte.
func _criar_ate(aba: String, t: Painel) -> void:
	if t._celas.size() > 2:
		await _aperte_este(t._celas[2])
		await _quadros(20)
	if t._bolotas.size() > 2 and t._bolotas[2].is_visible_in_tree():
		await _aperte_este(t._bolotas[2])
		await _quadros(20)
	await _aperte("Próximo")
	await _quadros(30)
	_igual(String(t.aba), aba, "o botão verde leva para %s" % aba)


func _reabrir_sem_ninguem() -> void:
	(load("res://principal.gd") as GDScript).set("_ja_abriu", false)
	_malha_de = 0
	jogo = load("res://principal.tscn").instantiate()
	add_child(jogo)
	await _quadros(40)


## A casa por dentro, num dia de verdade: entra, compra e poe a cama, troca de roupa, dorme la, sai, e tudo segue no lugar.
func teste_casa_por_dentro() -> void:
	await _uma_fazenda_andando(330)
	var m: Mundo = jogo.mundo
	if not _tem_quarto():
		print("       o quarto ainda não chegou nesta versão")
		await _terminar()
		return
	if not await _entrar_em_casa():
		await _terminar()
		return
	await _foto("1 entrou")
	var passo: int = m.relogio.passos
	await _quadros(60)
	_certo(m.relogio.passos > passo, "o dia continua andando lá dentro")
	await _ligacao()
	_certo(jogo.por_dentro.aberto, "a ligação não tira a pessoa de casa")
	# arrumar: compra a cama, conferindo o preco escrito
	await _achar_dentro("Arrumar")
	await _aperte("Arrumar")
	await _quadros(50)
	var p: Painel = jogo.por_dentro.painel
	_certo(p.visible, "a tela de arrumar abriu")
	await _foto("2 arrumar")
	var cartao: Button = p._cartoes["cama"]
	await _trazer(cartao)                       # com as abas de parede e piso a lista fica mais curta, e ele nasce fora da vista
	var preco := _ultimo_numero(" ".join(_textos_de(cartao)))
	var antes := m.economia.moedas
	await _aperte_este(cartao)
	await _quadros(20)
	await _martelar(_visto(p._acoes[&"por"]).get_center(), 4)
	await _quadros(30)
	await _foto("3 quatro toques em por")
	_pagou(antes, -preco, "comprar a cama")
	_igual(m.casa.todos().filter(func(x: Dictionary) -> bool: return x.id == "cama").size(), 1, "quatro toques em Pôr põem uma cama só")
	await _foto("3 com cama")
	for t: Vector2i in [Vector2i(1920, 1080), Vector2i(1600, 720)]:
		await _girar(t)
		_certo(p.visible, "arrumar segue aberto em %s" % t)
	for i in 4:
		if _com_tela():
			await _voltar_do_celular()
	await _quadros(30)
	_certo(jogo.por_dentro.aberto and _direcional() != null, "o voltar fecha o arrumar e a pessoa segue em casa")
	# a roupa
	if await _achar_dentro("Vestir"):
		await _aperte("Vestir")
		await _quadros(40)
		_certo(jogo.telas[&"criar"].visible, "o guarda-roupa abriu")
		await _foto("4 vestir")
		for i in 4:
			if _com_tela():
				await _voltar_do_celular()
	# o app morre la dentro
	var era := _estado()
	await _fechar_o_jogo()
	await _reabrir()
	m = jogo.mundo
	_igual(_diferenca(era, _estado(), ""), "", "fechou dentro de casa: a fazenda volta igual")
	if not jogo.por_dentro.aberto:
		await _entrar_em_casa()
	# dormir na cama comprada
	var hoje := _dia()
	if await _achar_dentro("Dormir"):
		await _aperte("Dormir")
		await _quadros(10)
		if jogo.pergunta.visible:
			await _calma()
			await _aperte("Dormir", jogo.pergunta)
		await _acordar(hoje)
		_igual(_dia(), hoje + 1, "dormiu na cama, e é outro dia")
		await _foto("5 acordou")
	await _conferir_guardado("depois de dormir lá dentro")
	if jogo.por_dentro.aberto and await _achar_dentro("Sair"):
		await _aperte("Sair")
	_certo(await _ate(func() -> bool: return not jogo.por_dentro.aberto and not jogo.por_dentro.passando(), 400), "saiu de casa")
	await _quadros(40)
	_certo(jogo.ambiente.camera.current, "a câmera de fora voltou")
	await _colher_tudo()
	await _terminar()


# ------------------------------------------------------------------ a vida de um celular
## O que da para abrir hoje, e como se abre com o dedo. Cada um deixa a tela aberta.
func _telas_de_hoje() -> Dictionary[String, Callable]:
	var m: Mundo = jogo.mundo
	var caderno: PainelCaderno = jogo.telas[&"caderno"]
	var r: Dictionary[String, Callable] = {}
	for aba: String in ["Vender", "Sementes", "Terra"]:
		r["caixote " + aba] = _abrir_caixote.bind(aba)
	r["laboratorio"] = func() -> void:
		await _na_obra(m.obras.todas(Obras.LABORATORIO)[0], "Pesquisar")
		await _quadros(30)
	r["construir"] = func() -> void:
		await _aperte_este(jogo.hud._construir)
		await _quadros(30)
	r["peca na mao"] = func() -> void:
		m.economia.pecas.besta = maxi(m.economia.pecas.besta, 1) # sem moeda a loja nao deixa levar
		await _pegar_peca("besta")
	for x: Array in [["mesa", "Mesa"], ["banca", "Banca"]]:
		r[x[0]] = func() -> void:
			await _na_obra(m.obras.todas(x[0])[0], x[1])
			await _quadros(30)
	for aba: String in ["Hoje", "Vizinhos", "Cartas", "Terras", "Ano", "Álbum"]:
		r["caderno " + aba] = func() -> void:
			await _aperte_este(jogo.hud._caderno)
			await _ate(func() -> bool: return caderno.visible, 60)
			await _quadros(20)
			await _aperte(aba, caderno)
			await _quadros(20)
	r["pausa"] = func() -> void:
		await _aperte("figura pausa")
		await _quadros(30)
	r["receitas"] = func() -> void:
		await _na_obra(m.obras.todas("moinho")[0], "Receitas|Pegar|Abastecer", false)
		await _aperte("Receitas")
		await _quadros(30)
	r["pergunta"] = func() -> void:
		await _usar(jogo._lugar_porta, "Dormir")
		await _quadros(10)
	if _tem_rua():
		r["conversa"] = func() -> void:
			await _chamar("capivara")
			await _ouvir_falas()
	return r


## Ate o dia 6 jogando, com moinho, mesa, banca e besta no chao.
func _uma_fazenda_andando(junta := 0) -> void:
	await _comecar(11)
	while (_dia() < 6 or (jogo.mundo.economia.moedas < junta and _dia() < 12)) and not desistiu:
		await _arrumar_a_vila()
		await _rotina("milho" if _dia() > 2 else "repolho", false, true)
		for id: String in ["moinho", "besta"]:
			if jogo.mundo.obras.todas(id).is_empty() and jogo.mundo.falta_para(id) == "":
				await _construir(id, _vaga(id, {"moinho": Vector2i(20, 9), "besta": Vector2i(20, 17)}[id]))
				await _fechar_tela()
		if not await _dormir_na_cama() and jogo.assistir.aberto:
			await _ate(func() -> bool: return not jogo.assistir.aberto, 9000)
	if _com_tela():
		await _fechar_tela()


func _estado() -> Dictionary:
	return JSON.parse_string(JSON.stringify(jogo.mundo.para_dados()))


## Em cada tela aberta: toca o telefone, a janela muda de tamanho, e o voltar do Android fecha. Nada muda na fazenda.
func teste_celular_nas_obras() -> void:
	await _uma_fazenda_andando()
	var todas := _telas_de_hoje()
	await _celular_em(todas.keys().filter(func(n: String) -> bool: return not n.begins_with("caderno") and n not in ["pausa", "pergunta"]))
	await _terminar()


func teste_celular_no_caderno() -> void:
	await _uma_fazenda_andando()
	var todas := _telas_de_hoje()
	await _celular_em(todas.keys().filter(func(n: String) -> bool: return n.begins_with("caderno") or n in ["pausa", "pergunta"]))
	await _voltar_do_celular()
	_certo(jogo.pausa.visible, "sem tela nenhuma, o voltar abre a pausa em vez de sair do jogo")
	await _voltar_do_celular()
	_certo(not jogo.pausa.visible, "e outro voltar fecha a pausa")
	await _terminar()


func _celular_em(nomes: Array) -> void:
	var telas := _telas_de_hoje()
	var janela := get_window().size
	for nome: String in nomes:
		if desistiu:
			break
		await telas[nome].call()
		if not _com_tela():
			_falhou("a tela \"%s\" não abriu" % nome)
			continue
		await _foto(nome)
		var era := _estado()
		var escrito := _escrito()
		await _ligacao()
		_certo(_com_tela(), "%s: segue aberta depois da ligação" % nome)
		_igual(_escrito().size(), escrito.size(), "%s: e com as mesmas coisas escritas" % nome)
		for t: Vector2i in [Vector2i(2400, 1080), Vector2i(1920, 1080), Vector2i(2340, 1080), Vector2i(1600, 720), janela]:
			await _girar(t)
			_certo(_com_tela(), "%s: segue aberta em %s" % [nome, t])
			if t == Vector2i(1920, 1080):
				await _foto(nome + " 1920x1080")
		_igual(_diferenca(era, _estado(), ""), "", "%s: ligação e tamanho novo não mudam nada na fazenda" % nome)
		var vezes := 0
		while _com_tela() and vezes < 4:
			await _voltar_do_celular()
			await _quadros(15)
			vezes += 1
		_certo(not _com_tela(), "%s: o voltar do celular fecha em até 3 toques (foram %d)" % [nome, vezes])
		_certo(vezes < 4 and _direcional() != null, "%s: e o jogo volta a andar" % nome)


## Mata o app com cada tela aberta e abre de novo: a fazenda volta do disco igual, sem tela nenhuma presa, e segue andando.
func teste_celular_fechar_no_meio() -> void:
	await _uma_fazenda_andando()
	for nome: String in _telas_de_hoje().keys().filter(func(n: String) -> bool: return not n.begins_with("caderno") or n == "caderno Hoje"):
		if desistiu:
			break
		await _telas_de_hoje()[nome].call()
		if not _com_tela():
			_falhou("a tela \"%s\" não abriu" % nome)
			continue
		var era := _estado()
		await _fechar_o_jogo()
		await _reabrir()
		_igual(_diferenca(era, _estado(), ""), "", "%s: fechado e reaberto, a fazenda volta igual" % nome)
		_certo(not _com_tela(), "%s: e o jogo reabre na fazenda, sem tela" % nome)
		var onde: Vector2 = jogo.heroi.lugar()
		var foi := 0.0
		for lado: Vector2 in [Vector2(1, 0), Vector2(0, 1), Vector2(-1, 0)]:      # de um lado pode ter obra
			_andar(lado)
			await _quadros(20)
			foi = maxf(foi, jogo.heroi.lugar().distance_to(onde))
		_andar(Vector2.ZERO)
		await _quadros(5)
		_certo(foi > 0.3, "%s: e o direcional anda" % nome)
	await _terminar()


## Toque duplo no botao grande: a tela abre embaixo do dedo, e o segundo toque nao pode comprar, gastar nem escolher nada nela.
func teste_celular_toque_duplo() -> void:
	await _uma_fazenda_andando()
	var m: Mundo = jogo.mundo
	var grande := func() -> Vector2: return _visto(jogo.hud._acao).get_center()
	var de := {
		"caixote": func() -> bool: return await _usar(jogo._lugar_caixote, "Caixote", false),
		"laboratorio": func() -> bool: return await _na_obra(m.obras.todas(Obras.LABORATORIO)[0], "Pesquisar", false),
		"mesa": func() -> bool: return await _na_obra(m.obras.todas("mesa")[0], "Mesa", false),
		"banca": func() -> bool: return await _na_obra(m.obras.todas("banca")[0], "Banca", false),
		"porta": func() -> bool: return await _usar(jogo._lugar_porta, "Dormir", false),
	}
	for nome: String in de:
		if desistiu or not await de[nome].call():
			continue
		await _quadros(10)
		var era := _bens()
		await _martelar(grande.call(), 4)
		await _quadros(30)
		_igual(_diferenca(era, _bens(), ""), "", "%s: tocar 4 vezes no botão grande só abre a tela" % nome)
		await _foto("depois de " + nome)
		for i in 4:
			if _com_tela():
				await _voltar_do_celular()
	for b: Array in [["pausa", _achar("figura pausa").c], ["caderno", jogo.hud._caderno], ["construir", jogo.hud._construir]]:
		var p := _visto(b[1]).get_center()
		var era := _bens()
		await _martelar(p, 6)
		await _quadros(30)
		_igual(_diferenca(era, _bens(), ""), "", "%s: tocar 6 vezes só abre a tela" % b[0])
		for i in 4:
			if _com_tela():
				await _voltar_do_celular()
	await _terminar()


## Dedo nervoso em cima de tudo que compra, vende, poe e tira: a conta fecha, e nada dobra.
func teste_celular_dedo_nervoso() -> void:
	await _uma_fazenda_andando(300)
	var m: Mundo = jogo.mundo
	var itens := m.ajustes.itens()
	# vender, um cartao
	await _abrir_caixote("Vender")
	for id: String in jogo.caixote._vender.keys():
		if itens[id].venda <= 0 or m.economia.total(id) < 3:
			continue
		var tinha := m.economia.total(id)
		var moedas := m.economia.moedas
		await _martelar(_visto(jogo.caixote._vender[id].botao).get_center(), 6)
		await _quadros(20)
		var foi := tinha - m.economia.total(id)
		_igual(m.economia.moedas - moedas, foi * itens[id].venda, "vendi %d %s tocando 6 vezes: cada um pelo preço dele" % [foi, id])
		_certo(foi >= mini(tinha, 5) and foi <= 6, "seis toques vendem até seis (%d de %d)" % [foi, tinha])
		break
	# semente, uma a uma e a roca toda
	await _aperte("Sementes", jogo.caixote)
	await _quadros(20)
	for nome: String in ["botao", "encher"]:
		var tinha: int = m.economia.sementes.repolho
		var moedas := m.economia.moedas
		await _martelar(_visto(jogo.caixote._comprar["repolho"][nome]).get_center(), 6)
		await _quadros(20)
		var foi: int = m.economia.sementes.repolho - tinha
		_igual(moedas - m.economia.moedas, foi * m.ajustes.cultivo("repolho").semente, "semente de repolho (%s): vieram %d, e paguei por %d" % [nome, foi, foi])
	await _fechar_tela()
	# a mesa: tudo, tirar, tudo
	await _por_na_mesa(1)
	await _na_obra(m.obras.todas("mesa")[0], "Mesa")
	await _quadros(30)
	var t: PainelMesa = jogo.telas[&"mesa"]
	for qual: StringName in [&"um", &"cinco", &"tudo", &"tirar", &"tudo", &"tirar"]:
		if not t.prateleira.botoes.has(qual) or t.prateleira.botoes[qual].disabled:
			continue
		var antes := _quanto_tem()
		await _martelar(_visto(t.prateleira.botoes[qual]).get_center(), 6)
		await _quadros(20)
		_igual(_quanto_tem(), antes, "mesa, 6 toques em \"%s\": o que saiu da mochila está na mesa" % qual)
	await _fechar_tela()
	# a maquina
	var moinho: Dictionary = m.obras.todas("moinho")[0]
	await _na_obra(moinho, "Receitas|Pegar|Abastecer", false)
	await _aperte("Receitas")
	await _quadros(30)
	var maq: PainelMaquina = jogo.telas[&"maquina"]
	for b: Button in [maq._pegar, maq._por, maq._por]:
		var antes := _quanto_tem()
		await _martelar(_visto(b).get_center(), 6)
		await _quadros(20)
		_igual(_quanto_tem(), antes, "moinho, 6 toques em \"%s\": nada some nem dobra" % _nome_de(b))
	await _fechar_tela()
	# construir
	await _pegar_peca("besta")
	var onde := _vaga("besta", Vector2i(14, 9))
	await _trazer_chao(onde)
	await _toque(_na_tela(onde))
	await _quadros(20)
	var obras := m.obras.feitas.size()
	var moedas := m.economia.moedas
	var custa: int = m.ajustes.construcao("besta").preco
	_certo(custa * 2 <= moedas, "tem moeda para duas bestas (%d)" % moedas)
	await _martelar(_visto(jogo.construir.painel._botoes.confirmar).get_center(), 4)
	await _quadros(40)
	await _foto("depois de construir")
	var novas := m.obras.feitas.size() - obras
	_igual(novas, 1, "quatro toques em Construir levantam uma besta só (na mão: \"%s\")" % jogo.construir.id)
	if novas > 0:
		_igual(moedas - m.economia.moedas, novas * custa, "e cobram uma")
	await _fechar_tela()
	# fazenda nova: seis toques nao apagam a fazenda
	var semente := m.semente
	await _aperte("figura pausa")
	await _quadros(30)
	await _martelar(_visto(_achar("Fazenda nova").c).get_center(), 6)
	await _quadros(30)
	_certo(jogo.mundo == m and jogo.mundo.semente == semente, "seis toques em Fazenda nova só perguntam")
	await _voltar_do_celular()
	await _voltar_do_celular()
	await _fechar_tela()
	# dormir: um dia por vez
	var hoje := _dia()
	await _usar(jogo._lugar_porta, "Dormir")
	await _quadros(30)
	var p := _visto(_achar("Dormir", jogo.pergunta).c).get_center() if jogo.pergunta.visible else _visto(jogo.hud._acao).get_center()
	await _calma()
	await _martelar(p, 6)
	await _ate(func() -> bool: return _dia() > hoje, 1200)
	await _martelar(p, 6)
	await _quadros(60)
	_igual(_dia(), hoje + 1, "doze toques em Dormir dormem uma noite só")
	await _acordar(hoje)
	await _terminar()


## Dois dedos, e o dedo que fica na tela quando o telefone toca: ninguem segue andando nem trabalhando sozinho, e as contas fecham.
func teste_celular_dois_dedos() -> void:
	await _uma_fazenda_andando()
	var m: Mundo = jogo.mundo
	# andando com o polegar esquerdo, o direito abre cada tela
	for b: Array in [["caderno", jogo.hud._caderno], ["construir", jogo.hud._construir], ["pausa", _achar("figura pausa").c]]:
		await _ir_ate(Vector2(1.5, 1.0), 0.8)
		_andar(Vector2(1, 0))
		await _quadros(20)
		await _toque(_visto(b[1]).get_center())          # o dedo do direcional continua na tela
		await _quadros(30)
		_certo(_com_tela(), "%s abre com o outro dedo no direcional" % b[0])
		var onde: Vector2 = jogo.heroi.lugar()
		await _quadros(40)
		_certo(jogo.heroi.lugar().distance_to(onde) < 0.02, "%s: a pessoa para de andar com a tela aberta" % b[0])
		_andar(Vector2.ZERO)
		await _quadros(5)
		for i in 4:
			if _com_tela():
				await _voltar_do_celular()
		await _quadros(20)
		onde = jogo.heroi.lugar()
		await _quadros(60)
		_certo(jogo.heroi.lugar().distance_to(onde) < 0.02, "%s: e não sai andando sozinha depois de fechar" % b[0])
		_andar(Vector2(-1, 0))
		await _quadros(25)
		_andar(Vector2.ZERO)
		_certo(jogo.heroi.lugar().distance_to(onde) > 0.3, "%s: e o direcional volta a mandar" % b[0])
	# o telefone toca com os dois dedos na tela: o sistema nunca conta que eles sairam
	await _ir_ate(Vector2(1.5, 1.0), 0.8)
	await _escolher("enxada")
	_andar(Vector2(1, 0))
	_segurar_botao()
	await _quadros(20)
	await _ligacao(60)
	var abertos: int = m.cultivos.canteiros.size()
	var onde: Vector2 = jogo.heroi.lugar()
	await _quadros(90)
	_certo(jogo.heroi.lugar().distance_to(onde) < 0.02, "a ligação com o dedo no direcional não deixa a pessoa andando sozinha (andou %.2f)" % jogo.heroi.lugar().distance_to(onde))
	_igual(m.cultivos.canteiros.size(), abertos, "nem trabalhando sozinha")
	_largar_botao()
	_andar(Vector2.ZERO)
	await _quadros(20)
	_andar(Vector2(-1, 0))
	await _quadros(25)
	_andar(Vector2.ZERO)
	_certo(jogo.heroi.lugar().distance_to(onde) > 0.3, "e depois dela o direcional manda")
	# segurando para vender quando o telefone toca
	await _rotina("repolho", false)
	await _abrir_caixote("Vender")
	var qual := ""
	for id: String in jogo.caixote._vender.keys():
		if m.ajustes.itens()[id].venda > 0 and m.economia.total(id) > (m.economia.total(qual) if qual != "" else 3):
			qual = id
	if qual != "":
		var p := _visto(jogo.caixote._vender[qual].botao).get_center()
		_desce(p)
		await _quadros(6)
		await _ligacao(30)
		var ficou := m.economia.total(qual)
		await _quadros(90)
		_igual(m.economia.total(qual), ficou, "a ligação no meio de segurar para vender para a venda de %s" % qual)
		_sobe(p)
		await _quadros(10)
		# dois dedos ao mesmo tempo: um vende, o outro fecha
		var moedas := m.economia.moedas
		var tinha := m.economia.total(qual)
		_desce(p, 1)
		_desce(_visto(jogo.caixote.find_child("Voltar", true, false)).get_center() if jogo.caixote.find_child("Voltar", true, false) != null else _visto(_achar("figura fechar").c).get_center(), 2)
		await _quadros(4)
		_sobe(p, 1)
		_sobe(Vector2(1332, 108), 2)
		await _quadros(60)
		_igual(m.economia.moedas - moedas, (tinha - m.economia.total(qual)) * m.ajustes.itens()[qual].venda, "um dedo vende e o outro fecha: a conta fecha")
	await _fechar_tela()
	await _terminar()


## No meio da festa da terra: o voltar do Android, a ligacao e o app morto. O dinheiro sai uma vez, a camera volta para a pessoa.
func teste_celular_na_festa_da_terra() -> void:
	for o_que: String in ["voltar", "ligação", "app morto", "toques em tudo"]:
		if desistiu:
			break
		await _comecar(31)
		var m: Mundo = jogo.mundo               # caso reduzido: a obra inteira esta na jornada da terra
		E.morar(m, ["joao"], 1, 1)
		m.economia.moedas = 1000
		m.mudou_bolsa.emit()
		await _chamar_para("sul")
		var sobra := m.objetos.em("sul").filter(m.pode_golpear)
		jogo.heroi.levar(m.objetos.lista[sobra[0]].onde + Vector2(0, -1.4)) # ja la: se demora, o Joao tira a ultima
		for k in m.objetos.em("sul"):
			if k != sobra[0]:
				m._derrubar(k, &"joao")
		await _quadros(40)
		_certo(m.terras.em_obra.has("sul"), "%s: com uma moita de pé a terra ainda está em obra" % o_que)
		await _derrubar(sobra[0])
		_certo(await _ate(func() -> bool: return jogo.cenario.festejando(), 300), "%s: a última moita cai e a festa começa" % o_que)
		await _quadros(50)
		match o_que:
			"voltar":
				await _voltar_do_celular()
			"ligação":
				await _ligacao()
			"app morto":
				await _fechar_o_jogo()
				await _reabrir()
			"toques em tudo":
				for p: Vector2 in [Vector2(1522, 72), Vector2(1410, 72), Vector2(1298, 72), Vector2(1456, 586), Vector2(908, 638), Vector2(800, 300)]:
					await _toque(p)
		await _foto("festa " + o_que)
		await _ate(func() -> bool: return not jogo.cenario.festejando(), 600)
		await _quadros(60)
		for i in 4:
			if _com_tela():
				await _voltar_do_celular()
		await _quadros(90)
		_igual(jogo.mundo.economia.moedas, 1000 - int(jogo.mundo.terras.dados("sul").preco), "%s no meio da festa: a terra custou uma vez" % o_que)
		_certo(jogo.mundo.terras.vivas.has("sul"), "%s: e segue viva" % o_que)
		_certo(_direcional() != null and jogo.hud._caderno.is_visible_in_tree(), "%s: os controles voltaram" % o_que)
		_certo(jogo.ambiente.camera.is_position_in_frustum(jogo.heroi.position), "%s: e a câmera voltou para a pessoa" % o_que)
		var onde: Vector2 = jogo.heroi.lugar()
		_andar(Vector2(1, 0))
		await _quadros(30)
		_andar(Vector2.ZERO)
		_certo(jogo.heroi.lugar().distance_to(onde) > 0.3, "%s: que anda" % o_que)
		await _terminar()


## Tudo que e de comer e de usar, esteja onde estiver: na mochila, no caixote, na mesa, na banca ou dentro das maquinas.
func _quanto_tem() -> Dictionary:
	var m: Mundo = jogo.mundo
	var r := {}
	var conta := func(d: Dictionary) -> void:
		for id: String in d:
			if d[id]:
				r[id] = r.get(id, 0) + d[id]
	for d: Dictionary in [m.economia.mochila, m.economia.caixote, m.vila.mesa, m.vila.banca]:
		conta.call(d)
	for q in m.obras.feitas:
		conta.call(m.obras.feitas[q].get("entrada", {}))
		conta.call(m.obras.feitas[q].get("saida", {}))
	return r
