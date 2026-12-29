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
