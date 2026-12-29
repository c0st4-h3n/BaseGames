extends "res://testes/jogo_base.gd"
## As telas de construir e do laboratorio, com toques de verdade na posicao em que a pessoa tocaria.


func _na_tela(q: Vector2i) -> Vector2:
	var c := Grade.centro(q)
	return jogo.ambiente.camera.unproject_position(Vector3(c.x, 0, c.y))


func teste_construir_com_o_dedo() -> void:
	await _abrir()
	var m: Mundo = jogo.mundo
	m.economia.moedas = 500
	for p in m.ajustes.pesquisas:
		m.economia.sabe[p.id] = true
	await _apertar(jogo.hud._construir)
	var c: Construir = jogo.construir
	_certo(c.aberto and c.painel.visible, "abriu a tela de construir")
	await _quadros(60)
	var passos := m.relogio.passos
	# moinho: escolhe, arrasta a previa e confirma
	await _apertar(c.painel.loja._casas["moinho"].botao)
	_igual([c.painel.loja.escolhida, c.id], ["moinho", ""], "tocar no cartao so mostra")
	await _apertar(c.painel.loja._botoes.levar)
	await _quadros(40)
	_igual(c.id, "moinho", "escolheu o moinho")
	_igual(m.impede("moinho", c._q), "", "a previa ja nasce num lugar que cabe: %s" % c._q)
	var de := c._q
	await _dedo([_na_tela(c._q), _na_tela(c._q + Vector2i(2, 1))])
	_igual(c._q, de + Vector2i(2, 1), "a previa foi junto com o dedo")
	await _dedo([_na_tela(Vector2i(17, 12))])
	_igual(c._q, Vector2i(17, 12), "um toque leva a previa")
	_certo(not c.painel._botoes.confirmar.get_meta(&"aceso"), "em cima da roca nao deixa")
	await _dedo([_na_tela(Vector2i(16, 9))])
	await _apertar(c.painel._botoes.confirmar)
	_igual([m.obras.id_em(Vector2i(17, 10)), m.economia.moedas], ["moinho", 440], "construiu e pagou")
	await _quadros(40)
	# esteira: compra o lote e risca
	await _apertar(c.painel._botoes.loja)
	await _quadros(20)
	c.painel.loja._rola.scroll_vertical = 9999
	await _quadros(2)
	await _apertar(c.painel.loja._casas["esteira"].botao)
	await _apertar(c.painel.loja._casas["esteira"].botao) # o segundo toque na mesma vale o botao grande
	await _quadros(40)
	await _apertar(c.painel._botoes.confirmar)
	_igual([m.economia.pecas.esteira, m.economia.moedas], [10, 410], "comprou um lote")
	await _dedo([_na_tela(Vector2i(15, 8)), _na_tela(Vector2i(15, 9)), _na_tela(Vector2i(16, 9))], 5)
	_igual([m.obras.em(Vector2i(15, 8)).get("giro"), m.obras.em(Vector2i(15, 9)).get("giro")], [1, 0], "a esteira segue o dedo e entra no moinho")
	_certo(m.producao.puxa_do_caixote("milho"), "ligou o caixote ao moinho")
	await _dedo([_na_tela(Vector2i(18, 9)), _na_tela(Vector2i(21, 9)), _na_tela(Vector2i(21, 11))], 3)
	_igual([18, 19, 20].map(func(x: int) -> int: return m.obras.em(Vector2i(x, 9)).get("giro", -1)), [0, 0, 0], "dedo rapido nao deixa buraco")
	_igual([m.obras.em(Vector2i(21, 9)).get("giro"), m.obras.em(Vector2i(21, 10)).get("giro")], [1, 1], "e faz a curva")
	_igual(m.economia.pecas.esteira, 2, "usou 8")
	# guardar com a borracha
	await _apertar(c.painel._botoes.cancelar)
	_certo(c.painel.loja.visible, "desistir de uma peca da loja volta para a loja")
	await _quadros(20)
	await _apertar(c.painel.loja._botoes.arrumar)
	_certo(not c.painel.loja.visible and c.aberto, "arrumar mostra o chao")
	await _quadros(20)
	await _apertar(c.painel._botoes.tirar)
	await _quadros(20)
	await _dedo([_na_tela(Vector2i(21, 9)), _na_tela(Vector2i(21, 11))], 4)
	_igual(m.economia.pecas.esteira, 5, "a borracha devolve as pecas")
	# tocar numa obra e mudar de lugar
	await _apertar(c.painel._botoes.cancelar)
	await _quadros(20)
	await _dedo([_na_tela(Vector2i(17, 10))])
	_igual(c._escolhida, Vector2i(16, 9), "tocou no moinho")
	await _quadros(20)
	await _apertar(c.painel._botoes.mover)
	await _quadros(40)
	await _dedo([_na_tela(Vector2i(12, 10))])
	await _apertar(c.painel._botoes.confirmar)
	_igual([m.obras.id_em(Vector2i(12, 10)), m.obras.id_em(Vector2i(16, 9)), m.economia.moedas], ["moinho", "", 410], "mudou de lugar, de graca")
	# arrastar no vazio leva a camera
	var antes: Vector2 = c._camera
	await _dedo([Vector2(1000, 330), Vector2(800, 330)])
	_certo(c._camera.x > antes.x + 0.8, "a camera andou: %s para %s" % [antes, c._camera])
	_igual(m.relogio.passos, passos, "o tempo parou enquanto construia")
	await _apertar(c.painel._botoes.pronto)
	_certo(not c.aberto and jogo.hud._area.visible, "Pronto volta para o jogo")
	_fechar()


func teste_nao_prende_o_heroi() -> void:
	await _abrir()
	var m: Mundo = jogo.mundo
	m.economia.pecas.vaso = 60
	m.economia.pecas.cerca = 60
	var q := Vector2i(23, 13)
	jogo.heroi.levar(Grade.centro(q))
	jogo._abrir_construir()
	for d: Vector2i in Campo.VIZINHOS:
		m.construir("cerca", q + d)
	m.construir("vaso", q)
	jogo._fechar_paineis()
	await _quadros(3)
	_certo(Grade.quadrado(jogo.heroi.lugar()) != q, "o vaso empurrou para o lado")
	_certo(await _ir(Grade.centro(q + Vector2i(4, 0))), "pula a cerca e sai")
	_fechar()


func teste_maquina_e_laboratorio() -> void:
	await _abrir()
	var m: Mundo = jogo.mundo
	m.economia.pecas.moinho = 1
	m.construir("moinho", Vector2i(22, 10))
	m.economia.mochila.milho = 2
	_certo(await _ir(Vector2(7.0, 0.5)), "chegou no moinho")
	_empurrar(Vector2.UP * 0.4)
	await _quadros(12)
	_empurrar(Vector2.ZERO)
	await _quadros(3)
	_igual(jogo._mira.acao, &"abastecer", "o botao vira Abastecer")
	await _tocar()
	_igual(m.economia.mochila.milho, 0, "o milho entrou")
	for i in 310:
		m.passo()
	await _quadros(3)
	_igual(jogo._mira.acao, &"pegar", "ficou pronto")
	await _tocar()
	_igual(m.economia.mochila.fuba, 2, "pegou o fuba")
	_certo(await _ir(Vector2(2.6, -3.5)), "chegou no laboratorio")
	_empurrar(Vector2.UP * 0.4)
	await _quadros(12)
	_empurrar(Vector2.ZERO)
	await _quadros(3)
	_igual(jogo._mira.acao, &"laboratorio", "o botao vira Pesquisar")
	await _tocar()
	_certo(jogo.laboratorio.visible, "abriu o laboratorio")
	await _quadros(2)
	await _quadros(20)
	await _apertar(jogo.laboratorio._nos["forno"].botao)
	await _apertar(jogo.laboratorio._pesquisar)
	_certo(m.economia.sabe.get("forno", false) and m.economia.total("fuba") == 0, "descobriu o forno")
	_certo(not m.pode_pesquisar("esteira"), "falta fuba para o proximo")
	jogo._fechar_paineis()
	_fechar()


## Os paineis cabem na tela mais larga e na mais estreita.
func teste_tudo_cabe() -> void:
	await _abrir()
	var m: Mundo = jogo.mundo
	m.economia.moedas = 999
	for nome: String in ["caixote", "laboratorio", "pausa"]:
		var p: Control = jogo.get(nome)
		p.callv("abrir", [true] if nome == "pausa" else [])
		await _quadros(20)
		var r: Rect2 = (p.folha if p is FazendaFolha else p).get_global_rect()
		_certo(Rect2(Vector2.ZERO, get_viewport().get_visible_rect().size).encloses(r), "%s sai da tela: %s" % [nome, r])
		p.hide()
	jogo.manha.abrir({dia = 9, lados = [0, 1], vieram = 18, cairam = 7, plantas = 12, maquinas = 2, itens = 5, cercas = 6, enfeites = 3}, m.ajustes, "Dia 10. 12 plantas cresceram, 12 no ponto de colher, 3 sem água não cresceram.\nApareceram pegadas secas na beirada esquerda da fazenda…")
	await _quadros(20)
	_certo(Rect2(Vector2.ZERO, get_viewport().get_visible_rect().size).encloses(jogo.manha.get_global_rect()), "manha sai da tela: %s" % jogo.manha.get_global_rect())
	jogo._fechar_paineis()
	jogo._abrir_construir()
	var loja: ConstruirLoja = jogo.construir.painel.loja
	await _quadros(3)
	for x: Array in ConstruirLoja.ABAS:
		loja._trocar_aba(x[0])
		loja.montar_tudo()
		await _quadros(2)
		_certo(loja._casas.size() > 0, "a aba %s tem pecas" % x[0])
		for id: String in loja._casas:
			var b: Button = loja._casas[id].botao
			_certo(b.size.x >= ConstruirLoja.LARGO and b.size.y >= ConstruirLoja.CARTAO, "%s com o tamanho certo: %s" % [id, b.size])
			for l: Label in b.find_children("*", "Label", true, false):
				if l.is_visible_in_tree():
					_certo(b.get_global_rect().grow(4.0).encloses(l.get_global_rect()), "%s nao cabe no cartao de %s" % [l.text, id])
	_fechar()
