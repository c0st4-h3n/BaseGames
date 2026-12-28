extends "res://testes/jogo_base.gd"
## O criterio do Marco 4: a partida de dez dias, do comeco ao fim, no jogo de verdade, com as telas, as noites e o final.


## Espera ate `pronto` dar verdadeiro. Falso se passar do limite: o jogo travou.
func _ate(pronto: Callable, limite := 4000) -> bool:
	for i in limite:
		if pronto.call():
			return true
		await get_tree().process_frame
	return false


func _livre() -> bool:
	return not jogo._dormindo and jogo.hud._area.visible and not jogo._com_painel() and jogo.mundo.ataque == null


func teste_dez_dias() -> void:
	await _abrir()
	var m: Mundo = jogo.mundo
	m.semente = 11
	var j := Jogador.new(m, 0.45)
	var pior := 0
	var ataques := 0
	var nos := []
	for dia in range(1, 11):
		_igual(m.relogio.dia, dia, "comecou o dia")
		j.viver_o_dia()
		_certo(await _ir(jogo._lugar_porta + Vector2(0.0, 1.2), 0.5), "dia %d: o heroi chega na porta com tudo construido" % dia)
		var vem: bool = m.sinal().get("quando", "") == "hoje"
		ataques += int(vem)
		if vem and ataques % 2 == 1:                # um acordado, o outro dormindo
			m.relogio.passos = m.relogio.duracao_dia - 2
			_certo(await _ate(func() -> bool: return jogo.assistir.aberto), "dia %d: a noite comecou" % dia)
			jogo.assistir._velocidade = 4
		else:
			jogo._dormir(true)
		_certo(await _ate(func() -> bool: return m.relogio.dia == dia + 1 and (_livre() or jogo.manha.visible or jogo.fim.visible)), "dia %d: amanheceu" % dia)
		_igual(jogo.manha.visible, vem, "dia %d: resumo so quando teve ataque" % dia)
		if jogo.manha.visible:
			jogo.manha._ver.pressed.emit()
			await _quadros(40)
			_certo(jogo.assistir.replay, "dia %d: abriu o replay" % dia)
			jogo.notification(NOTIFICATION_WM_GO_BACK_REQUEST)
			await _quadros(2)
			if jogo.manha.visible:
				jogo.notification(NOTIFICATION_WM_GO_BACK_REQUEST)
			_certo(await _ate(func() -> bool: return _livre() or jogo.fim.visible), "dia %d: voltou para a fazenda" % dia)
		var hora := Time.get_ticks_usec()
		jogo.gravar()
		pior = maxi(pior, Time.get_ticks_usec() - hora)
		nos.append(get_tree().get_node_count())
	_igual(ataques, 3, "tres ataques")
	_certo(await _ate(func() -> bool: return jogo.fim.visible, 300), "e no fim, a tela do fim")
	jogo.fim._pergunta.get_child(1).get_child(0).pressed.emit()
	jogo.fim.fechou.emit()
	_certo(await _ate(_livre), "e a fazenda continua")
	# cresce enquanto aparecem pecas novas (um lote por tipo) e depois para. O ultimo dia tem a tela do fim aberta
	_certo(nos[-2] < nos[-4] + 20, "nao junta sujeira na cena: %s" % [nos])
	print("       %s" % jogo.relatorio.texto(m).replace("\n", "\n       "))
	print("       pecas na cena por dia %s, pior gravacao %.1f ms" % [nos, pior / 1000.0])
	_fechar()
	await _abrir(false)
	_igual(jogo.mundo.relogio.dia, 11, "fechou e abriu no dia 11")
	_certo(not jogo.fim.visible, "sem repetir o fim")
	_fechar()
