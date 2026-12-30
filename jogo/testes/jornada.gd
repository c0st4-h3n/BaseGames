extends "res://testes/robo_dedo.gd"
## A jornada curta, que roda junto com os outros testes: o jogo aberto pela primeira vez, so com o dedo e com as dicas da tela.
## E os defeitos que ela achou entre as partes, cada um no menor caso.

const E := preload("res://testes/vila_estados.gd")   ## poe a fazenda num ponto que jogando levaria semanas: so nos casos reduzidos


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


## Pos tudo que a vila deu e abriu o martelo de novo: a loja nao pode voltar numa aba em que nada da para pegar.
func teste_martelo_depois_da_vila() -> void:
	await _comecar(11)
	await _rotina("repolho")
	var perto := {"casa_capivara": Vector2i(12, 14), "mesa": Vector2i(12, 18), "banca": Vector2i(12, 18)}
	for id: String in perto:
		await _construir(id, _vaga(id, perto[id]))
	await _fechar_tela()
	await _aperte_este(jogo.hud._construir)
	await _quadros(30)
	var p: ConstruirLoja = jogo.construir.painel.loja
	_certo(p._casas.keys().any(func(id: String) -> bool: return not p.preso(jogo.ajustes.construcao(id))), "o martelo abre com alguma coisa que dá para pegar (aba %s)" % p.aba)
	var acesas := p._abas.keys().filter(func(k: String) -> bool: return (p._abas[k].get_theme_stylebox(&"normal") as StyleBoxFlat).bg_color.is_equal_approx(VilaPecas.MEL))
	_igual(acesas, [p.aba], "uma aba só acesa, a que está aberta")
	await _aperte_este(p._abas["vila"])
	await _quadros(20)
	for id: String in ["mesa", "banca"]:
		_certo("no lugar" in _textos_de(p._casas[id].botao), "%s já está na fazenda, e o cartão diz isso: %s" % [id, _textos_de(p._casas[id].botao)])
	await _fechar_tela()
	await _terminar()


## Rolar a lista de vender (ou a da feira) com o dedo em cima de um cartao nao vende nada, e depois disso segurar vende muitos.
func teste_rolar_nao_vende() -> void:
	await _comecar(11)
	var m: Mundo = jogo.mundo
	E.morar(m, ["quati"], 1, 27)                # sabado, com o Quati na vila
	var tem := {}
	for id in m.ajustes.itens():
		if m.ajustes.itens()[id].venda > 0:
			tem[id] = 30
	E.dar(m, tem)
	await _abrir_caixote("Vender")
	await _rolar_e_segurar(func(id: String) -> Button: return jogo.caixote._vender[id].botao, jogo.caixote._vender.keys(), "caixote")
	await _fechar_tela()
	jogo._abrir_tela(&"conversa", {id = "quati"})
	await _ouvir_falas()
	var c: PainelConversa = jogo.telas[&"conversa"]
	await _aperte_este(c.botoes[&"feira"])
	await _quadros(30)
	var f: VilaFeira = c.bandejas[&"feira"]
	await _rolar_e_segurar(func(id: String) -> Button: return f.casas[id].botao, f.casas.keys(), "feira")
	await _terminar()


func _rolar_e_segurar(botao: Callable, ids: Array, onde: String) -> void:
	var m: Mundo = jogo.mundo
	var id: String = ""
	for x: String in ids:                       # um cartao da linha de baixo, inteiro na tela
		if _visto(botao.call(x)).get_area() > botao.call(x).size.x * botao.call(x).size.y * 0.8:
			id = x
	var b: Button = botao.call(id)
	var lista := _lista_de(b)
	var antes := _soma()
	var p := _visto(b).get_center()
	var era := lista.scroll_vertical
	await _riscar([p, p + Vector2(0, -160), p + Vector2(0, -160)], 12)
	await _quadros(90)
	_certo(lista.scroll_vertical > era + 40, "%s: a lista rolou com o dedo em cima de %s (%d para %d)" % [onde, id, era, lista.scroll_vertical])
	_igual(_soma(), antes, "%s: rolar não vende nada" % onde)
	await _trazer(b)
	await _calma()
	antes = m.economia.total(id)
	await _toque(_ponto(b, b.get_global_rect()), 90)
	await _quadros(5)
	_certo(antes - m.economia.total(id) > 2, "%s: depois de rolar, segurar em %s vende vários (foram %d)" % [onde, id, antes - m.economia.total(id)])


func _soma() -> int:
	var n := 0
	for id in jogo.mundo.economia.mochila:
		n += jogo.mundo.economia.total(id)
	return n


## O dedo escorrega em cima da semente (a barra "rola" sem ter para onde): o toque seguinte nela ainda vale.
func teste_escorregar_na_semente() -> void:
	await _comecar(11)
	await _escolher("enxada")
	var b: Button = jogo.hud._casas["repolho"]
	var p := _visto(b).get_center()
	await _riscar([p, p + Vector2(60, 0)], 8)
	await _quadros(20)
	await _toque(_visto(jogo.hud._casas["enxada"]).get_center())
	_igual(jogo.na_mao, "enxada", "a enxada volta para a mão")
	await _quadros(10)
	await _toque(p)
	_igual(jogo.na_mao, "repolho", "e o primeiro toque no repolho, depois de escorregar nele, escolhe o repolho")
	await _terminar()


## Toque duplo no botao grande da bancada: a tela abre com o "Pesquisar" embaixo do dedo, e o segundo toque nao gasta nada. E o
## toque duplo no "Pesquisar" descobre uma coisa so, sem pular a festa dela nem pagar a que vem depois.
func teste_toque_duplo_no_laboratorio() -> void:
	await _comecar(11)
	var m: Mundo = jogo.mundo
	var tem := {}
	for id: String in ["virote", "irrigador", "forno"]:
		var custo := m.custo(id)
		for x: String in custo:
			tem[x] = tem.get(x, 0) + custo[x]
	E.dar(m, tem)
	await _na_obra(m.obras.todas(Obras.LABORATORIO)[0], "Pesquisar", false)
	var era := _bens()
	await _martelar(_visto(jogo.hud._acao).get_center(), 4)
	await _quadros(40)
	_certo(jogo.laboratorio.visible, "o laboratório abriu")
	_igual(_diferenca(era, _bens(), ""), "", "o toque a mais no botão grande não pesquisa nada")
	var p := _visto(jogo.laboratorio._pesquisar).get_center()
	await _martelar(p, 4)
	await _quadros(30)
	_igual(_sabidas(), 1, "quatro toques no Pesquisar descobrem uma coisa só")
	_certo(jogo.laboratorio.visible, "e a tela fica para mostrar o que foi")
	# a pessoa vai tocar em "Construir" bem na hora em que o papel troca para a proxima
	await _ate(func() -> bool: return _tem_botao("Pesquisar", jogo.laboratorio), 240)
	await _quadros(4)
	await _toque(p)
	await _quadros(10)
	_igual(_sabidas(), 1, "e o papel que troca sozinho debaixo do dedo não cobra a próxima")
	await _quadros(40)
	await _toque(p)
	await _quadros(10)
	_igual(_sabidas(), 2, "mas o toque seguinte vale")
	await _fechar_tela()
	await _terminar()


func _sabidas() -> int:
	return jogo.mundo.economia.sabe.values().count(true)


## Toque duplo em "Construir" com uma besta na mao: levanta uma e cobra uma. A proxima, que aparece do lado, espera um toque de verdade.
func teste_toque_duplo_em_construir() -> void:
	await _comecar(11)
	var m: Mundo = jogo.mundo
	m.economia.pecas.besta = 0
	E.dar(m, {}, 400)
	await _pegar_peca("besta")
	var onde := _vaga("besta", Vector2i(14, 9))
	await _trazer_chao(onde)
	await _toque(_na_tela(onde))
	await _quadros(20)
	var p := _visto(jogo.construir.painel._botoes.confirmar).get_center()
	await _martelar(p, 3)
	await _quadros(40)
	_igual(m.obras.todas("besta").size(), 1, "três toques rápidos levantam uma besta só")
	_igual(m.economia.moedas, 400 - m.ajustes.construcao("besta").preco, "e cobram uma")
	await _toque(p)
	await _quadros(20)
	_igual(m.obras.todas("besta").size(), 2, "o toque seguinte põe a do lado")
	await _fechar_tela()
	await _terminar()


## Chamar o Joao pelo mapa, com o dedo nervoso: paga uma vez, o pedaco vira obra, e reviver com o caderno aberto espera ele fechar.
func teste_chamar_o_joao_pelo_mapa() -> void:
	await _comecar(31)
	var m: Mundo = jogo.mundo
	E.morar(m, ["joao"], 1, 1)
	E.dar(m, {}, 1000)
	var pag: VilaPagTerras = await _abrir_terras()
	await _aperte_este(pag.pedacos["sul"])
	await _quadros(10)
	var b := pag.reviver.get_global_rect().get_center()
	await _toque(b)
	await _toque(b)
	await _quadros(20)
	await _foto("chamou o joao")
	_igual(m.economia.moedas, 1000 - int(m.terras.dados("sul").preco), "a terra custa uma vez")
	_certo(m.terras.em_obra.has("sul") and _le("em obra"), "e a página conta que ela está em obra: %s" % [_escrito()])
	for k in m.objetos.em("sul"):
		m._derrubar(k, &"joao")
	await _quadros(60)
	_certo(m.terras.vivas.has("sul") and not jogo.cenario.festejando(), "revive com o caderno aberto, e a festa espera")
	_certo(await _ver_a_festa(), "fechou o caderno, a festa vem")
	await _terminar()


## A seta que aponta um botao de cima (martelo e caderno) fica embaixo dele, inteira na tela; a que aponta a barra fica por cima dela.
func teste_seta_da_dica() -> void:
	await _comecar(11)
	var h: Hud = jogo.hud
	for id: String in ["construir", "caderno", "enxada", "repolho"]:
		h.apontar_barra(id)
		var c := h._casas[id].get_global_rect()
		var p := h._rumo_barra.global_position
		_certo(_tela().grow(-30).has_point(p) and not c.has_point(p), "a seta de %s aparece na tela, fora do botão: %s" % [id, p])
		_igual(p.y > c.get_center().y, id in ["construir", "caderno"], "e do lado de dentro da tela (%s)" % id)
	await _terminar()


## Mover o mapa com dois dedos, com a esteira na mao: o primeiro dedo caiu numa esteira pronta, e ela nao pode girar por isso.
func teste_mapa_com_esteira_na_mao() -> void:
	await _comecar(11)
	var m: Mundo = jogo.mundo
	m.economia.sabe.esteira = true
	m.economia.pecas.esteira = 8
	await _pegar_peca("esteira")
	var linha: Array[Vector2i] = [Vector2i(20, 16), Vector2i(21, 16), Vector2i(22, 16), Vector2i(23, 16)]
	await _riscar_no_chao("esteira", linha)
	var giros := func() -> Array: return linha.map(func(q: Vector2i) -> int: return m.obras.em(q).get("giro", -1))
	_igual(giros.call(), [0, 0, 0, 0], "a linha anda para a direita")
	var camera: Vector2 = jogo.construir._camera
	await _com_dois_dedos(_na_tela(linha[1]), Vector2(-120, 0))
	await _quadros(20)
	_certo(jogo.construir._camera != camera, "os dois dedos levaram o mapa")
	_igual(giros.call(), [0, 0, 0, 0], "e a esteira embaixo do dedo segue como estava")
	await _toque(_na_tela(linha[1]))
	await _quadros(10)
	_igual(giros.call(), [0, 1, 0, 0], "um toque só, de propósito, continua girando")
	await _fechar_tela()
	await _terminar()
