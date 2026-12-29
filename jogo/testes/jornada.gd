extends "res://testes/robo_dedo.gd"
## A jornada curta, que roda junto com os outros testes: o jogo aberto pela primeira vez, so com o dedo e com as dicas da tela.
## E os defeitos que ela achou entre as partes, cada um no menor caso.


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
