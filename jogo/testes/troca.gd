extends Node
## Roda DENTRO do APK, no motor final: vai e volta das quatro vilas prontas, do teste de velocidade e de "Comecar de novo", como a pessoa faz.
## Antes, passeia pela loja do martelo inteira.
## Entra como autoload (exportar.sh). O compasso bate em todo quadro, para a batida cair sempre no pior instante da troca.

var _n := 0


func _ready() -> void:
	process_mode = PROCESS_MODE_ALWAYS
	await _quadros(30)
	var j := _jogo()
	j.mundo.aparencia.feito = true
	j._fechar_paineis()
	j.mundo.economia.moedas = 77
	await _quadros(250)                         # passa dos 4 s, quando o jogo pergunta o calor
	await _loja()
	for estacao in 4:
		_jogo()._abrir_pausa()
		await _quadros(5)
		_jogo().pausa.amostra.pressed.emit()
		await _quadros(5)
		await _troca(func() -> void: _jogo().telas[&"amostra"].folhas[estacao].pressed.emit())
		var moram: int = _jogo().mundo.vila.estado.size()
		var na_estacao := Calendario.estacao(_jogo().mundo.relogio.dia)
		_certo(moram == _jogo().ajustes.moradores.size() and na_estacao == estacao, "chegou na vila %d: moram %d, estacao %d" % [estacao, moram, na_estacao])
		_jogo()._abrir_pausa()
		await _quadros(5)
		await _troca(func() -> void: _jogo().pausa.amostra.pressed.emit())
		_certo(_jogo().mundo.vila.estado.is_empty() and _jogo().mundo.economia.moedas == 77, "voltou da vila %d para a fazenda" % estacao)
	await _troca(func() -> void: _jogo()._ir_para_teste())
	_certo(_jogo().scene_file_path == "res://prova/cena.tscn", "foi para o teste de velocidade")
	await _troca(func() -> void: _jogo()._voltar())
	_certo(_jogo().scene_file_path == "res://principal.tscn" and _jogo().mundo.economia.moedas == 77, "e voltou")
	await _troca(func() -> void: _jogo()._recomecar())
	_certo(_jogo().mundo.economia.moedas != 77, "comecou de novo")
	print("TROCOU %s" % ("CERTO" if _n == 12 else "ERRADO, %d de 12" % _n))
	get_tree().quit()


## A loja do martelo, com cada peca na roda, e uma delas na mao.
func _loja() -> void:
	var c: Construir = _jogo().construir
	var loja: ConstruirLoja = c.painel.loja
	_jogo()._abrir_construir()
	await _quadros(10)
	var vistas := 0
	for x: Array in ConstruirLoja.ABAS:
		loja._trocar_aba(x[0])
		loja.montar_tudo()
		for id: String in loja._casas.keys():
			loja.escolher(id)
			vistas += 1
			await _quadros(2)
	loja._trocar_aba("producao", "moinho")
	await _quadros(5)
	loja._botoes.levar.pressed.emit()
	await _quadros(10)
	var na_mao := c.id
	_jogo()._fechar_paineis()
	await _quadros(5)
	_certo(vistas == _jogo().ajustes.construcoes.size() and na_mao == "moinho" and not c.aberto and not get_viewport().disable_3d, "a loja mostrou %d pecas, pos o moinho na mao e fechou" % vistas)


func _jogo() -> Node:
	return get_tree().current_scene


func _troca(como: Callable) -> void:
	Compasso.por_segundo = 100000.0
	como.call()
	await get_tree().scene_changed
	await _quadros(40)
	if _jogo().get("mundo") != null:
		_jogo().mundo.aparencia.feito = true
		_jogo()._fechar_paineis()


func _quadros(n: int) -> void:
	for i in n:
		await get_tree().process_frame


func _certo(v: bool, o_que: String) -> void:
	_n += int(v)
	print("%s  %s" % ["ok   " if v else "FALHA", o_que])
