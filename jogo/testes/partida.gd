extends "res://testes/base.gd"
## A partida inteira, jogada por um jogador automatico, contra as metas do docs/PLANO_V0.md.

const META := {moinho = 2, forno = 5, esteira = 7, irrigador = 8}
var ajustes: Ajustes = load("res://dados/ajustes.tres")


func _fazenda() -> Mundo:
	var m := Mundo.new(ajustes, Grade.new())
	m.por_fixa(Obras.CAIXOTE, Vector2i(13, 8), Vector2i(2, 1))
	m.por_fixa(Obras.LABORATORIO, Vector2i(18, 3), Vector2i(2, 2))
	m.comecar([Vector2i(17, 12), Vector2i(18, 12), Vector2i(19, 12), Vector2i(17, 13), Vector2i(18, 13), Vector2i(19, 13)], "repolho")
	return m


func _viver(foco: float) -> Jogador:
	var j := Jogador.new(_fazenda(), foco)
	var linha := []
	for dia in 10:
		j.viver_o_dia()
		linha.append(j.m.economia.moedas)
		j.m.dormir()
	print("       foco %.2f  moedas %s  %s  livre %s" % [foco, linha, j.dias, j.livre.map(func(x: float) -> int: return roundi(x))])
	return j


func teste_metas_sem_ataque() -> void:
	_viver(0.65)
	var j := _viver(0.45)
	for id: String in META:
		_certo(j.dias.get(id, 99) <= META[id], "%s so no dia %s, a meta e %d" % [id, j.dias.get(id, "nunca"), META[id]])
	_certo(j.m.economia.total("broa") + j.m.economia.total("doce") > 0 or j.m.economia.moedas > 300, "a fabrica rende")
	_viver(0.32)
