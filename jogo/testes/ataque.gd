extends "res://testes/base.gd"
## A noite de ataque na fazenda de verdade: repete igual, respeita os limites e da para explicar.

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


func teste_calendario() -> void:
	for s in 300:
		var dias := []
		var lados := []
		for d in range(1, 11):
			var o := Ataque.do_dia(s, d)
			if not o.is_empty():
				dias.append(d)
				lados.append_array(o.lados)
		if dias.size() != 3 or dias[0] != 3 or dias[1] not in [5, 6] or dias[2] not in [8, 9] or lados.size() != 4:
			_certo(false, "calendario da semente %d: %s %s" % [s, dias, lados])
		lados.sort()
		if lados != [0, 1, 2, 3]:
			_certo(false, "lados repetidos na semente %d: %s" % [s, lados])
	var livre := range(11, 30).filter(func(d: int) -> bool: return not Ataque.do_dia(4, d).is_empty())
	_igual(livre, [13, 16, 19, 22, 25, 28], "depois do dia 10, um a cada tres noites")


func teste_aviso() -> void:
	var m := _fazenda()
	m.relogio.dia = 1
	_igual(m.sinal(), {}, "dia 1 tranquilo")
	m.relogio.dia = 2
	_igual(m.sinal().get("quando"), "amanha", "vespera")
	var lados: Array = m.sinal().lados
	m.relogio.dia = 3
	_igual([m.sinal().get("quando"), m.sinal().lados], ["hoje", lados], "no dia, o mesmo lado da vespera")


## O criterio do Marco 3: cem vezes igual, partindo da foto guardada como texto.
func teste_cem_vezes_igual() -> void:
	var m := _fazenda([Vector2i(23, 13)], [Vector2i(24, 12), Vector2i(24, 13), Vector2i(24, 14)])
	var dia := _dia_do(m.semente, 3)
	var original := PackedInt64Array()
	_noite(m, dia, func(x: Mundo) -> void: original.append(x.ataque.impressao()))
	var texto := JSON.stringify(m.foto)
	var fim := JSON.stringify(m.para_dados(false).canteiros)
	var ms := Time.get_ticks_msec()
	var iguais := 0
	for vez in 100:
		var r := mapa.mundo(ajustes)
		_certo(r.de_dados(JSON.parse_string(texto)), "a foto abre") if vez == 0 else r.de_dados(JSON.parse_string(texto))
		var copia := PackedInt64Array()
		r.relogio.passos = r.relogio.duracao_dia - 1
		r.passo()
		while r.em_ataque():
			r.passo()
			copia.append(r.ataque.impressao())
		if copia == original and JSON.stringify(r.para_dados(false).canteiros) == fim and r.estrago == m.estrago:
			iguais += 1
	_igual(iguais, 100, "replays iguais ao original")
	print("       %d passos, %d ms por replay" % [original.size(), (Time.get_ticks_msec() - ms) / 100])


func teste_dormir_da_no_mesmo() -> void:
	var a := _fazenda([Vector2i(23, 13)])
	var b := _fazenda([Vector2i(23, 13)])
	var dia := _dia_do(a.semente, 2)
	for m: Mundo in [a, b]:
		m.relogio.dia = dia
	while a.relogio.dia == dia:
		a.correr(0.5)
	b.dormir()
	_igual(a.estrago, b.estrago, "acordado ou dormindo")
	_igual(a.para_dados().canteiros, b.para_dados().canteiros, "a mesma roca de manha")
	_certo(a.estrago.vieram == 10 and a.ataque == null, "o ataque terminou")


func teste_fechar_no_meio() -> void:
	var a := _fazenda([Vector2i(23, 13)])
	a.relogio.dia = _dia_do(a.semente, 2)
	a.relogio.passos = a.relogio.duracao_dia - 1
	for i in 260:
		a.passo()
	_certo(a.em_ataque(), "no meio do ataque")
	var b := mapa.mundo(ajustes)
	_certo(b.de_dados(JSON.parse_string(JSON.stringify(a.para_dados()))), "abre no meio")
	_igual(b.ataque.impressao(), a.ataque.impressao(), "voltou no mesmo instante")
	_igual(JSON.stringify(b.para_dados()), JSON.stringify(a.para_dados()), "e guarda o mesmo")
	a.dormir()
	b.dormir()
	_igual(b.estrago, a.estrago, "e termina igual")
	var c := mapa.mundo(ajustes)
	c.de_dados(JSON.parse_string(JSON.stringify(a.para_dados())))
	_igual([c.estrago, c.foto.is_empty()], [a.estrago, false], "o replay continua guardado de manha")


## Ninguem anda por dentro de casa, arvore ou maquina, e ninguem atravessa cerca em pe.
func teste_fechado_por_cercas() -> void:
	# roca toda cercada: so entra quebrando
	var cercas := []
	for x in range(15, 23):
		cercas.append_array([Vector2i(x, 11), Vector2i(x, 16)])
	for y in range(12, 16):
		cercas.append_array([Vector2i(15, y), Vector2i(22, y)])
	var m := _fazenda([], cercas)
	var e := _noite(m, _dia_do(m.semente, 3))
	_certo(e.cercas > 0 and e.plantas > 0, "quebraram %d cercas e comeram %d" % [e.cercas, e.plantas])
	var caidas := m.obras.todas("cerca").filter(func(o: Dictionary) -> bool: return o.get("caida", false)).size()
	_igual(caidas, e.cercas, "as quebradas ficam caidas de noite")
	m.dormir()
	_igual(m.obras.todas("cerca").filter(func(o: Dictionary) -> bool: return o.get("caida", false)).size(), 0, "e voltam de manha")


func teste_cerca_desvia() -> void:
	# uma linha curta: vale mais dar a volta do que quebrar
	var m := _fazenda([], [Vector2i(24, 12), Vector2i(24, 13), Vector2i(24, 14)])
	var e := _noite(m, _dia_do(m.semente, 1))
	_igual(e.cercas, 0, "deram a volta")


func teste_sem_planta_e_sem_maquina() -> void:
	var m := mapa.mundo(ajustes)
	m.semente = 3
	var e := _noite(m, _dia_do(3, 3))
	_igual([e.plantas, e.maquinas, e.itens, e.cercas], [0, 0, 0, 0], "fazenda vazia: nada a perder")
	m = mapa.mundo(ajustes)
	m.semente = 3
	m.economia.caixote.milho = 9
	m.economia.mochila.milho = 9
	m.economia.pecas.cerca = 3
	for i in 3:
		m.construir("cerca", Vector2i(20 + i, 14))
	e = _noite(m, _dia_do(3, 3))
	_igual([e.itens, m.economia.caixote.milho, m.economia.mochila.milho], [5, 4, 9], "roubam 5 do caixote, e nada da mochila")
	_certo(e.cercas >= 1, "sem maquina, o Torrao derruba cerca")


func teste_raspas() -> void:
	var m := _fazenda([Vector2i(22, 11), Vector2i(15, 11)])
	m.economia.pecas.virote = 1
	m.relogio.dia = _dia_do(m.semente, 2)
	m.dormir()
	_certo(m.estrago.cairam > 0, "caiu alguem")
	_igual(m.economia.mochila.raspa, m.estrago.cairam, "uma raspa por inimigo")


func teste_fazenda_antiga() -> void:
	var m := mapa.mundo(ajustes)
	m.semente = 5
	_certo(m.de_dados({versao = 1, dia = 14, passos = 900, moedas = 77, terra = 18, canteiros = [[20, 13, "milho", 1, true]]}), "abre")
	_igual([m.relogio.dia, m.relogio.passos, m.economia.moedas, m.cultivos.canteiros.size(), m.semente], [1, 0, 77, 1, 5], "fica a fazenda, recomecam os dias")


## Cada replay cria uma fazenda inteira: ao fechar, ela tem que sumir da memoria.
func teste_replay_nao_vaza() -> void:
	var m := mapa.mundo(ajustes)
	var w: WeakRef = weakref(m)
	m.semente = 7
	m.relogio.dia = 3
	m.relogio.passos = m.relogio.duracao_dia - 1
	m.passo()
	m = null
	_certo(w.get_ref() == null, "a fazenda do replay ficou presa na memoria")
