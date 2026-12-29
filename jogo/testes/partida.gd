extends "res://testes/base.gd"
## A partida inteira, jogada por um jogador automatico, contra as metas do docs/PLANO_V0.md.

const META := {moinho = 2, forno = 5, esteira = 7, irrigador = 8}
var ajustes: Ajustes = load("res://dados/ajustes.tres")
var mapa := Mapa.new()


func _fazenda(semente := -1) -> Mundo:
	var m := mapa.mundo(ajustes)
	m.com_ataques = semente >= 0
	m.semente = maxi(0, semente)
	m.comecar([Vector2i(17, 12), Vector2i(18, 12), Vector2i(19, 12), Vector2i(17, 13), Vector2i(18, 13), Vector2i(19, 13)], "repolho")
	return m


func _viver(foco: float, semente := -1, conta := true) -> Jogador:
	var j := Jogador.new(_fazenda(semente), foco)
	var linha := []
	for dia in 10:
		j.viver_o_dia()
		linha.append(j.m.economia.moedas)
		j.m.dormir()
	if conta:
		print("       foco %.2f  moedas %s  %s  livre %s" % [foco, linha, j.dias, j.livre.map(func(x: float) -> int: return roundi(x))])
	return j


func teste_metas_sem_ataque() -> void:
	_viver(0.65)
	var j := _viver(0.45)
	for id: String in META:
		_certo(j.dias.get(id, 99) <= META[id], "%s so no dia %s, a meta e %d" % [id, j.dias.get(id, "nunca"), META[id]])
	_certo(j.m.economia.total("broa") + j.m.economia.total("doce") > 0 or j.m.economia.moedas > 300, "a fabrica rende")
	_viver(0.32)


## O criterio do Marco 3: com ataque, as mesmas metas, e sempre da para reagir na manha seguinte.
func teste_metas_com_ataque() -> void:
	var soma := {}
	var reagiu := 0
	var atacado := 0
	var fim := 0
	const N := 16
	for s in N:
		var j := _viver(0.45, s, s < 2)
		for id: String in META:
			soma[id] = soma.get(id, []) + [j.dias.get(id, 99)]
		soma.virote = soma.get("virote", []) + [j.dias.get("sabe_virote", 99)]
		reagiu += j.reforcou.size()
		atacado += j.noites.filter(func(e: Dictionary) -> bool: return e.dia < 10).size() # a manha depois da ultima noite ninguem viveu
		fim += j.m.economia.moedas
		for i in j.noites.size():
			var k := "noite_%d" % (i + 1)
			var e := j.noites[i]
			soma[k] = soma.get(k, []) + [[e.cairam, e.plantas, e.maquinas]]
	for k: String in soma:
		print("       %-10s %s" % [k, soma[k]])
	print("       reforcou em %d de %d manhas, terminou com %d moedas em media" % [reagiu, atacado, fim / N])
	for id: String in META:
		var na_meta: int = (soma[id] as Array).filter(func(d: int) -> bool: return d <= META[id]).size()
		_certo(na_meta >= N * 0.9, "%s na meta em %d de %d partidas" % [id, na_meta, N])
	_certo((soma.virote as Array).filter(func(d: int) -> bool: return d <= 8).size() >= N * 0.8, "virote antes do segundo ataque")
	_certo(reagiu >= atacado * 0.9, "deu para reforcar na manha seguinte")
