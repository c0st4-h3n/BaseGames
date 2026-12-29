extends "res://testes/robo_dedo.gd"
## A jornada curta, que roda junto com os outros testes: o jogo aberto pela primeira vez, so com o dedo e com as dicas da tela.
## E os defeitos que ela achou entre as partes, cada um no menor caso.


## Quem nunca jogou, lendo cada frase e fazendo so o que ela pede, chega a vender o que a maquina fez.
func teste_seguindo_a_dica() -> void:
	await _comecar(11)
	_ouvir_marcos()
	var vendeu := func() -> bool: return ["fuba", "broa", "doce"].any(func(i: String) -> bool: return marcos.has("vendeu " + i))
	await _viver_pela_dica(vendeu, 14, false)
	_tabela(["colheu repolho", "plantou repolho", "regou", "vendeu repolho", "comprou repolho", "abriu", "dormiu", "construiu casa_capivara", "construiu mesa",
		"construiu banca", "construiu besta", "construiu moinho", "plantou milho", "pos_na_mesa capivara", "abasteceu moinho", "pegou moinho", "pesquisou forno", "vendeu fuba", "vendeu broa"])
	_certo(vendeu.call(), "seguindo as dicas a pessoa vende um produto de maquina ate o dia 14 (dia %d)" % _dia())
	_certo(marcos.get("vendeu repolho", [999])[0] < 60.0, "a primeira venda sai no primeiro minuto: %s" % [marcos.get("vendeu repolho")])
	_certo(marcos.has("construiu moinho") and marcos["construiu moinho"][1] <= 6, "o moinho ate o dia 6: %s" % [marcos.get("construiu moinho")])
	await _conferir_guardado("depois da primeira semana")
	await _terminar()


## A tela que abre com o dedo ainda no botao grande nao pode engolir o toque seguinte.
func teste_toque_depois_da_tela() -> void:
	await _comecar(11)
	for fecha: String in ["voltar", "xis"]:
		await _usar(jogo._lugar_caixote, "Caixote")
		await _ate(func() -> bool: return jogo.caixote.visible, 60)
		_certo(jogo.caixote.visible, "o caixote abre com um toque (%s)" % fecha)
		await _quadros(20)
		if fecha == "voltar":
			jogo.notification(NOTIFICATION_WM_GO_BACK_REQUEST)
		else:
			await _aperte_este(jogo.caixote.fecha)
		await _quadros(20)
		_certo(not jogo.caixote.visible, "o caixote fecha (%s)" % fecha)
		await _toque(jogo.hud._acao.get_global_rect().get_center())
		await _quadros(10)
		_certo(jogo.caixote.visible, "o primeiro toque depois de fechar com %s abre de novo" % fecha)
		jogo.notification(NOTIFICATION_WM_GO_BACK_REQUEST)
		await _quadros(20)
	await _terminar()


## O botao de encher a roca diz o que faz, e cobra o que diz: com um canteiro vazio so, com nenhum, e com semente sobrando.
func teste_encher_a_roca_diz_o_que_cobra() -> void:
	await _comecar(11)
	await _escolher("repolho")
	await _cuidar()                             # colhe os seis e replanta com as seis sementes do comeco
	await _abrir_caixote("Sementes")
	_certo("Nenhum canteiro vazio" in _escrito(), "roça toda plantada: não há o que encher")
	await _encher_de("milho")
	await _fechar_tela()
	await _cavar([_grama()])
	_igual(await _encher_de("milho"), 1, "com um canteiro vazio, vem uma semente")
	_certo("Já tem para a roça toda" in _escrito(), "e aí já tem para a roça toda")
	await _encher_de("abobora")
	await _fechar_tela()
	await _terminar()


## Descobriu o forno e foi construir na mesma hora: o "Descoberto" nao fica por baixo da frase do forno. O conferidor olha.
func teste_da_pesquisa_para_a_obra() -> void:
	await _comecar(11)
	jogo.mundo.economia.mochila.fuba = 2        # encurta o caminho: chegar aqui jogando leva cinco dias (jornada_longa)
	jogo.mundo.economia.moedas = 200
	caderneta = 200
	await _pesquisar("forno")
	await _construir("forno", _vaga("forno", Vector2i(21, 9)))
	await _quadros(40)
	_igual(jogo.mundo.economia.moedas, caderneta, "o forno custou o que o cartão dizia")
	await _fechar_tela()
	await _terminar()


## Pos tudo que a vila deu e abriu o martelo de novo: a faixa nao pode voltar numa aba em que nada da para pegar.
func teste_martelo_depois_da_vila() -> void:
	await _comecar(11)
	await _rotina("repolho")
	var perto := {"casa_capivara": Vector2i(12, 14), "mesa": Vector2i(12, 18), "banca": Vector2i(12, 18)}
	for id: String in perto:
		await _construir(id, _vaga(id, perto[id]))
	await _fechar_tela()
	await _aperte_este(jogo.hud._construir)
	await _quadros(30)
	var p: PainelConstruir = jogo.construir.painel
	_certo(p._casas.keys().any(func(id: String) -> bool: return not p.preso(jogo.ajustes.construcao(id))), "o martelo abre com alguma coisa que dá para pegar (aba %s)" % p.aba)
	await _aperte_este(p._abas["vila"])
	await _quadros(20)
	for id: String in ["mesa", "banca"]:
		_certo("no lugar" in _textos_de(p._casas[id].botao), "%s já está na fazenda, e o cartão diz isso: %s" % [id, _textos_de(p._casas[id].botao)])
	await _fechar_tela()
	await _terminar()
