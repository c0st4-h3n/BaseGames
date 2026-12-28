extends "res://testes/base.gd"
## Muitas noites de ataque com defesas diferentes: limites do estrago e quanto cada defesa ajuda.

var ajustes: Ajustes = load("res://dados/ajustes.tres")
var mapa := Mapa.new()


## Uma fazenda de meio de partida: 24 plantas, moinho, forno e, se pedir, defesa.
func _fazenda(bestas: Array = [], cercas: Array = [], semente := 7) -> Mundo:
	var m := mapa.mundo(ajustes)
	m.semente = semente
	m.economia.terra = 36
	for y in 4:
		for x in 6:
			var q := Vector2i(16 + x, 12 + y)
			m.abrir(q)
			m.cultivos.plantar(q, "milho")
	for p in m.economia.pecas:
		m.economia.pecas[p] = 200
	_certo(m.construir("moinho", Vector2i(16, 9)) and m.construir("forno", Vector2i(20, 9)), "maquinas no lugar")
	for b: Vector2i in bestas:
		_certo(m.construir("besta", b), "besta em %s: %s" % [b, m.impede("besta", b)])
	for c: Vector2i in cercas:
		_certo(m.construir("cerca", c), "cerca em %s: %s" % [c, m.impede("cerca", c)])
	return m


## Leva ate o anoitecer do dia pedido e roda o ataque inteiro. Devolve o estrago.
func _noite(m: Mundo, dia: int, cada := Callable()) -> Dictionary:
	m.relogio.dia = dia
	m.relogio.passos = m.relogio.duracao_dia - 1
	m.passo()
	_certo(m.ataque != null, "era para ter ataque no dia %d" % dia)
	while m.em_ataque():
		m.passo()
		if cada.is_valid():
			cada.call(m)
	return m.estrago


func _dia_do(semente: int, qual: int) -> int:
	for d in range(1, 11):
		if Ataque.do_dia(semente, d).get("qual", 0) == qual:
			return d
	return -1


func teste_limites() -> void:
	var pior := 0
	var piores_maquinas := 0
	var longo := 0
	for s in 40:
		for qual: int in [1, 2, 3]:
			var m := _fazenda([], [], s)
			var moedas := m.economia.moedas
			var e := _noite(m, _dia_do(s, qual))
			pior = maxi(pior, e.plantas)
			piores_maquinas = maxi(piores_maquinas, e.maquinas)
			longo = maxi(longo, m.ataque.passos)
			if m.economia.moedas != moedas or m.obras.todas("moinho").size() != 1:
				_certo(false, "mexeu no que nao podia")
			for i in m.ataque.pos.size():
				if m.ataque.estado[i] != Ataque.Estado.FORA:
					_certo(false, "semente %d: %d ainda na fazenda" % [s, i])
	_certo(pior <= 12, "no maximo metade das 24 plantas, foram %d" % pior)
	_certo(pior >= 8, "sem defesa, o ataque doi: %d" % pior)
	_igual(piores_maquinas, 2, "as duas maquinas racham sem defesa")
	_certo(longo <= 600, "cabe na noite: %d" % longo)
	print("       sem defesa: ate %d plantas e %d maquinas, ate %d passos" % [pior, piores_maquinas, longo])


func teste_ninguem_atravessa() -> void:
	var ruim := []
	for s in 25:
		var cercas := []
		for x in range(14, 25):
			for y: int in [11, 17]:
				if s % 2 == 0:
					cercas.append(Vector2i(x, y))
		var m := _fazenda([], cercas, s)
		_noite(m, _dia_do(s, 3), func(w: Mundo) -> void:
			for i in w.ataque.pos.size():
				if w.ataque.estado[i] in [Ataque.Estado.ESPERANDO, Ataque.Estado.FORA]:
					continue
				var q := Grade.quadrado(w.ataque.pos[i])
				if not w.terras.viva(q):         # ainda vindo de fora
					continue
				var id := w.obras.id_em(q)
				if not w.chao.livre(q) or (id != "" and id != "cerca" and id != "esteira") or (id == "cerca" and not w.obras.em(q).get("caida", false)):
					ruim.append([s, i, q, id]))
	_igual(ruim.slice(0, 5), [], "%d passos dentro de alguma coisa" % ruim.size())


func teste_defesa_ajuda() -> void:
	var soma := {}
	var bestas := {nenhuma = [], uma = [Vector2i(22, 11)], duas = [Vector2i(22, 11), Vector2i(15, 11)], quatro = [Vector2i(22, 11), Vector2i(15, 11), Vector2i(23, 16), Vector2i(14, 16)]}
	for nome: String in bestas:
		for virote: int in [0, 1]:
			var linha := []
			for qual: int in [1, 2, 3]:
				var t := [0.0, 0.0, 0.0]
				for s in 12:
					var m := _fazenda(bestas[nome], [], s)
					m.economia.pecas.virote = virote
					var e := _noite(m, _dia_do(s, qual))
					t = [t[0] + e.cairam / 12.0, t[1] + e.plantas / 12.0, t[2] + e.maquinas / 12.0]
				linha.append("%.1f cairam, %.1f plantas, %.1f maq" % t)
				soma["%s%d%d" % [nome, virote, qual]] = t
			print("       %-8s virote %d | %s" % [nome, virote, " | ".join(linha)])
	for qual: int in [1, 2, 3]:
		_certo(soma["nenhuma0%d" % qual][1] > soma["duas0%d" % qual][1], "duas bestas salvam plantas no ataque %d" % qual)
	_certo(soma.quatro13[0] >= 12.0, "defesa boa segura o terceiro ataque")


