extends "res://testes/jogo_base.gd"
## As telas de construir, do laboratorio e da noite, com toques de verdade na posicao em que a pessoa tocaria.


## Encosta, arrasta e solta. Os pontos sao da tela de 1600 x 720.
func _dedo(pontos: Array, quadros := 6, dedo := 0) -> void:
	var escala := Vector2(DisplayServer.window_get_size()) / get_viewport().get_visible_rect().size
	_encostar(pontos[0] * escala, true, dedo)
	await _quadros(2)
	for i in range(1, pontos.size()):
		for k in quadros:
			var p: Vector2 = pontos[i - 1].lerp(pontos[i], (k + 1.0) / quadros)
			var e := InputEventScreenDrag.new()
			e.index = dedo
			e.position = p * escala
			e.relative = (pontos[i] - pontos[i - 1]) / quadros * escala
			Input.parse_input_event(e)
			await _quadros(1)
	_encostar(pontos[-1] * escala, false, dedo)
	await _quadros(3)


func _encostar(p: Vector2, desce: bool, dedo: int) -> void:
	var e := InputEventScreenTouch.new()
	e.index = dedo
	e.position = p
	e.pressed = desce
	Input.parse_input_event(e)


func _apertar(c: Control) -> void:
	_certo(c.is_visible_in_tree() and Rect2(Vector2.ZERO, Vector2(1600, 720)).encloses(c.get_global_rect()), "%s tem que estar inteiro na tela: %s" % [c.get("text"), c.get_global_rect()])
	_certo(not (c is Button and c.disabled), "%s tem que estar ligado" % c.get("text"))
	await _dedo([c.get_global_rect().get_center()])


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
	await _apertar(c.painel._casas["moinho"].botao)
	_igual(c.id, "moinho", "escolheu o moinho")
	_igual(m.impede("moinho", c._q), "", "a previa ja nasce num lugar que cabe: %s" % c._q)
	var de := c._q
	await _dedo([_na_tela(c._q), _na_tela(c._q + Vector2i(2, 1))])
	_igual(c._q, de + Vector2i(2, 1), "a previa foi junto com o dedo")
	await _dedo([_na_tela(Vector2i(17, 13))])
	_igual(c._q, Vector2i(17, 13), "um toque leva a previa")
	_certo(c.painel._botoes.confirmar.disabled, "em cima da roca nao deixa")
	await _dedo([_na_tela(Vector2i(16, 9))])
	await _apertar(c.painel._botoes.confirmar)
	_igual([m.obras.id_em(Vector2i(17, 10)), m.economia.moedas], ["moinho", 440], "construiu e pagou")
	# esteira: compra o lote e risca
	await _apertar(c.painel._casas["esteira"].botao)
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
	await _apertar(c.painel._casas["guardar"].botao)
	await _dedo([_na_tela(Vector2i(21, 9)), _na_tela(Vector2i(21, 11))], 4)
	_igual(m.economia.pecas.esteira, 5, "a borracha devolve as pecas")
	# tocar numa obra e mudar de lugar
	await _apertar(c.painel._botoes.cancelar)
	await _dedo([_na_tela(Vector2i(17, 10))])
	_igual(c._escolhida, Vector2i(16, 9), "tocou no moinho")
	await _apertar(c.painel._botoes.mover)
	await _dedo([_na_tela(Vector2i(12, 10))])
	await _apertar(c.painel._botoes.confirmar)
	_igual([m.obras.id_em(Vector2i(12, 10)), m.obras.id_em(Vector2i(16, 9)), m.economia.moedas], ["moinho", "", 410], "mudou de lugar, de graca")
	# arrastar no vazio leva a camera
	var antes: Vector2 = c._camera
	await _dedo([Vector2(1000, 330), Vector2(800, 330)])
	_certo(c._camera.x > antes.x + 0.8, "a camera andou: %s para %s" % [antes, c._camera])
	_igual(m.relogio.passos, passos, "o tempo parou enquanto construia")
	await _apertar(c.painel.get_child(1).get_child(0).get_child(0).get_child(0) as Button)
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
	await _apertar(jogo.laboratorio._cartoes["forno"].botao)
	_certo(m.economia.sabe.get("forno", false) and m.economia.total("fuba") == 0, "descobriu o forno")
	_certo(jogo.laboratorio._cartoes["esteira"].botao.disabled, "falta fuba para o proximo")
	jogo._fechar_paineis()
	_fechar()


func _ate_anoitecer(qual: int) -> void:
	var m: Mundo = jogo.mundo
	m.semente = 7
	for d in range(1, 11):
		if Ataque.do_dia(7, d).get("qual", 0) == qual:
			m.relogio.dia = d
	m.relogio.passos = m.relogio.duracao_dia - 3


func teste_noite_de_ataque() -> void:
	await _abrir()
	var m: Mundo = jogo.mundo
	m.economia.pecas.moinho = 1
	m.construir("moinho", Vector2i(16, 9))
	m.construir("besta", Vector2i(21, 12))
	_ate_anoitecer(2)
	for i in 60:
		await _quadros(1)
		if jogo.assistir.aberto:
			break
	var a: Assistir = jogo.assistir
	_certo(a.aberto and not a.replay and not jogo.heroi.visible, "comecou a noite")
	_certo(not jogo.hud._area.visible, "os controles somem")
	await _apertar(a.painel._velocidade[0])
	await _apertar(a.painel._velocidade[0])
	_igual(a._velocidade, 4, "4x")
	await _dedo([Vector2(800, 400), Vector2(600, 400)])
	_certo(a.painel._seguir.visible, "arrastou, a camera e da pessoa")
	await _apertar(a.painel._seguir)
	_certo(a._segue, "e volta a seguir")
	var quadros := 0
	while not jogo.manha.visible and quadros < 3000:
		quadros += 1
		await _quadros(1)
	_certo(jogo.manha.visible, "de manha, o resumo")
	var e := m.estrago.duplicate()
	_igual(e.vieram, 10, "vieram 10")
	_igual([m.relogio.dia > e.dia, jogo.heroi.visible, m.ataque == null], [true, true, true], "o dia virou")
	var roca := JSON.stringify(m.para_dados())
	# replay
	await _quadros(3)
	await _apertar(jogo.manha._ver)
	_certo(a.aberto and a.replay and a.mundo != m, "abriu o replay")
	_certo(a.painel.linha.marcas.size() == e.plantas + e.maquinas + e.cercas, "um sinal por estrago")
	_igual(jogo.roca.mundo, a.mundo, "a roca mostrada e a daquela noite")
	await _quadros(60)
	var r := a.painel.linha.get_global_rect()
	await _dedo([Vector2(r.end.x - 60, r.get_center().y)])
	_certo(a.mundo.ataque.passos > a._total * 0.85, "pulou para o fim: %d de %d" % [a.mundo.ataque.passos, a._total])
	await _dedo([Vector2(r.position.x + r.size.x * 0.4, r.get_center().y)])
	_certo(absf(a.mundo.ataque.passos - a._total * 0.4) < a._total * 0.08, "e voltou para o meio: %d de %d" % [a.mundo.ataque.passos, a._total])
	await _dedo([Vector2(r.end.x - 14, r.get_center().y)])
	await _quadros(10)
	_igual([a.mundo.estrago.plantas, a.mundo.estrago.maquinas, a.mundo.estrago.cairam], [e.plantas, e.maquinas, e.cairam], "o replay termina igual")
	var fim := Impressao(a.mundo)
	await _apertar(a.painel._replay.get_child(0))
	_certo(jogo.construir.aberto and jogo.construir.painel.aba == "defesa", "Reforcar aqui abre a defesa")
	_igual(jogo.roca.mundo, m, "e a fazenda de verdade voltou")
	jogo._fechar_paineis()
	_igual(JSON.stringify(m.para_dados()), roca, "ver o replay nao muda a partida")
	_certo(fim != "", "")
	_fechar()


func Impressao(m: Mundo) -> String:
	return str(m.ataque.impressao())


func teste_fechar_o_jogo_no_meio_da_noite() -> void:
	await _abrir()
	_ate_anoitecer(1)
	while not jogo.assistir.aberto:
		await _quadros(1)
	await _quadros(200)
	jogo.gravar()
	var antes: int = jogo.mundo.ataque.impressao()
	_fechar()
	await _abrir(false)
	_certo(jogo.assistir.aberto and not jogo.assistir.replay, "volta no meio da noite")
	_certo(absi(jogo.mundo.ataque.passos - 33) < 6, "no mesmo instante: %d" % jogo.mundo.ataque.passos)
	_certo(antes != 0, "")
	await _apertar(jogo.assistir.painel._sair)
	for i in 400:
		await _quadros(1)
		if jogo.manha.visible:
			break
	_certo(jogo.manha.visible, "Dormir pula para o resumo")
	_igual(jogo.mundo.relogio.dia, 4, "dia 4")
	_fechar()


## Os paineis cabem na tela mais larga e na mais estreita.
func teste_tudo_cabe() -> void:
	await _abrir()
	var m: Mundo = jogo.mundo
	m.economia.moedas = 999
	for nome: String in ["caixote", "laboratorio", "pausa"]:
		var p: Control = jogo.get(nome)
		p.callv("abrir", [true] if nome == "pausa" else [])
		await _quadros(3)
		var r := p.get_global_rect()
		_certo(Rect2(Vector2.ZERO, get_viewport().get_visible_rect().size).encloses(r), "%s sai da tela: %s" % [nome, r])
		p.hide()
	jogo.manha.abrir({dia = 9, lados = [0, 1], vieram = 18, cairam = 7, plantas = 12, maquinas = 2, itens = 5, cercas = 6, enfeites = 3}, m.ajustes, "Dia 10. 12 plantas cresceram, 12 no ponto de colher, 3 sem água não cresceram.\nApareceram pegadas secas na beirada esquerda da fazenda…")
	await _quadros(3)
	_certo(Rect2(Vector2.ZERO, get_viewport().get_visible_rect().size).encloses(jogo.manha.get_global_rect()), "manha sai da tela: %s" % jogo.manha.get_global_rect())
	jogo._fechar_paineis()
	jogo._abrir_construir()
	jogo.construir.painel._trocar_aba("enfeite")
	await _quadros(3)
	for id: String in jogo.construir.painel._casas:
		var r: Rect2 = jogo.construir.painel._casas[id].botao.get_global_rect()
		_certo(r.end.x < 1230.0, "%s entra embaixo dos botoes da direita num celular com recorte: %s" % [id, r])
		for l: Label in jogo.construir.painel._casas[id].botao.find_children("*", "Label", true, false):
			_certo(l.get_minimum_size().x <= r.size.x, "%s nao cabe no cartao" % l.text)
	_fechar()


func teste_fim_dos_dez_dias() -> void:
	await _abrir()
	var m: Mundo = jogo.mundo
	m.com_ataques = false
	m.relogio.dia = 10
	m.contas.colheu = 88
	m.economia.pecas.moinho = 1
	m.construir("moinho", Vector2i(16, 9))
	var moedas := m.economia.moedas
	jogo._dormir(true)
	for i in 200:
		await _quadros(1)
		if jogo.fim.visible:
			break
	_certo(jogo.fim.visible and jogo._filme != null, "depois do dia 10 vem o fim")
	await _quadros(120)
	_certo(m.economia.moedas == moedas and m.relogio.passos == 0, "o filme nao mexe na partida")
	await _apertar(jogo.fim._pergunta.get_child(1).get_child(0))
	_igual(jogo.relatorio.resposta, "Agora mesmo", "guardou a resposta")
	_certo("Agora mesmo" in jogo.relatorio.texto(m), "e ela vai no relatorio")
	await _apertar(jogo.fim._obrigado.get_child(1).get_child(1))
	_certo(not jogo.fim.visible and jogo.roca.mundo == m and jogo.hud._area.visible and jogo.heroi.visible, "e a fazenda continua")
	await _quadros(5)
	jogo._dormir(true)
	await _quadros(150)
	_certo(not jogo.fim.visible, "o fim aparece uma vez so")
	_fechar()
