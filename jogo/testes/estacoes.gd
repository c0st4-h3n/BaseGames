extends "res://testes/base.gd"
## O ano inteiro: que dia e hoje, o que se planta em cada estacao e o que acontece na troca.

var ajustes: Ajustes = load("res://dados/ajustes.tres")


func teste_calendario() -> void:
	_igual([Calendario.dia_da_semana(1), Calendario.estacao(1), Calendario.dia_da_estacao(1), Calendario.ano(1)], [0, 0, 1, 1], "dia 1 e segunda de primavera")
	_igual([Calendario.nome_do_dia(6), Calendario.feira(6), Calendario.feira(7), Calendario.feira(13)], ["sábado", true, false, true], "feira todo sabado")
	_igual([Calendario.estacao(14), Calendario.estacao(15), Calendario.estacao(28), Calendario.estacao(29), Calendario.estacao(56), Calendario.estacao(57)], [0, 1, 1, 2, 3, 0], "troca de estacao")
	_igual([Calendario.ano(56), Calendario.ano(57), Calendario.dia_da_estacao(57), Calendario.dia_da_semana(57)], [1, 2, 1, 0], "o ano novo comeca numa segunda")
	_igual([Calendario.restam(1), Calendario.restam(14), Calendario.restam(15)], [14, 1, 14], "quanto falta para a estacao acabar")
	_igual(Calendario.da_estacao(30).id, "outono", "a cara da estacao")
	var festas := []
	for dia in range(1, 113):
		var f := Calendario.festa(dia)
		if not f.is_empty():
			festas.append(f.id)
			_igual([Calendario.dia_da_estacao(dia), Calendario.dia_da_semana(dia)], [14, 6], "festa e no domingo do dia 14")
	_igual(festas, ["flores", "luau", "colheita", "junina", "flores", "luau", "colheita", "junina"], "quatro festas por ano, em ordem")
	# a tabela e as contas falam a mesma lingua
	var t := Ajustes.calendario()
	_igual([int(t.dias_por_estacao), t.estacoes.size(), t.dias_da_semana.size()], [Calendario.ESTACAO, Calendario.ANO / Calendario.ESTACAO, Calendario.SEMANA], "calendario.json")
	# dia torto nao derruba
	_igual([Calendario.estacao(0), Calendario.dia_da_estacao(-13), Calendario.ano(-5)], [3, 1, 1], "dia zero ou negativo")
