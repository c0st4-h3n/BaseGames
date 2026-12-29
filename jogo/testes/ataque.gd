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


func _soma(o: Dictionary) -> int:
	return o.farelos + o.torroes + o.cascas + o.poeiras + int(o.grandao != "")


## Um por semana, de quarta a sexta, nunca em festa nem dois seguidos, com o Grandao na segunda semana de cada estacao.
func teste_calendario() -> void:
	for s in 120:
		var ultimo := -9
		var por_semana := {}
		var lados := []
		for d in range(1, Calendario.ANO * 3 + 1):
			var o := Ataque.do_dia(s, d)
			if o.is_empty():
				continue
			var semana := (d - 1) / 7
			var segunda_semana := Calendario.dia_da_estacao(d) > 7
			lados.append(o.lados[0])
			var bem: bool = d - ultimo > 1 and not por_semana.has(semana) and Calendario.dia_da_semana(d) in [2, 3, 4] and Calendario.festa(d).is_empty() \
				and o.qual == semana + 1 and o.dia == d and Ataque.dia_do(s, o.qual) == d and _soma(o) <= 20 \
				and (o.grandao != "") == segunda_semana and (o.grandao == "" or o.grandao == Ajustes.calendario().estacoes[Calendario.estacao(d)].id) \
				and (o.vida_grandao > 0) == segunda_semana and o.lados.size() in [1, 2] and (o.lados.size() == 1 or o.lados[0] != o.lados[1])
			if not bem:
				_certo(false, "semente %d dia %d: %s" % [s, d, o])
			por_semana[semana] = o
			ultimo = d
		_igual(por_semana.size(), 24, "um em cada semana, por tres anos")
		_igual([_soma(por_semana[0]), por_semana[0].farelos], [4, 4], "a primeira ensina: quatro Farelos")
		for k in range(0, 24, 4):
			var quatro := lados.slice(k, k + 4)
			quatro.sort()
			_igual(quatro, [0, 1, 2, 3], "em cada quatro semanas, um por cada lado")
		for k in range(2, 24):                  # cresce, mas nunca passa do teto
			_certo(_soma(por_semana[k]) >= _soma(por_semana[k - 2]), "semana %d nao e mais leve que a de duas atras" % k)
	_igual([Ataque.do_dia(4, 0), Ataque.do_dia(4, -3), Ataque.do_dia(4, 7), Ataque.do_dia(4, 14)], [{}, {}, {}, {}], "fora da faixa")
	_certo(Ataque.do_dia(4, Ataque.dia_do(4, 60)).vida_grandao <= 76, "ate o Grandao tem teto")
	var dias := {}
	for s in 60:
		dias[Ataque.dia_do(s, 1)] = true
	_igual(dias.size(), 3, "o dia muda de partida para partida")


## A frente da fazenda tem o mesmo arquivo: aqui so o que o ataque usa.
func teste_calendario_do_ano() -> void:
	_igual([1, 7, 8, 14].map(Calendario.dia_da_semana), [0, 6, 0, 6], "o dia 1 e segunda")
	_igual([1, 14, 15, 56, 57].map(Calendario.estacao), [0, 0, 1, 3, 0], "estacoes de 14 dias")
	_igual([1, 14, 15, 57].map(Calendario.dia_da_estacao), [1, 14, 1, 1], "dia da estacao")
	_igual([1, 56, 57, 113].map(Calendario.ano), [1, 1, 2, 3], "ano de 56 dias")
	_igual([14, 28, 42, 56, 70, 13].map(func(d: int) -> String: return Calendario.festa(d).get("id", "")), ["flores", "luau", "colheita", "junina", "flores", ""], "festas")
	_igual([6, 13, 7].map(Calendario.feira), [true, true, false], "feira no sabado")


## O que se diz na vespera e no dia e o que vem mesmo: mesmo lado, mesma gente.
func teste_aviso_nunca_mente() -> void:
	for s in 12:
		var m := _fazenda([], [], s)
		for qual in range(1, 9):
			var dia := Ataque.dia_do(s, qual)
			m.relogio.passos = 0
			m.relogio.dia = dia - 2
			_igual(m.sinal(), {}, "dois dias antes, tranquilo")
			m.relogio.dia = dia - 1
			var vespera := m.sinal().duplicate()
			_igual(vespera.get("quando"), "amanha", "vespera")
			m.relogio.dia = dia
			var hoje := m.sinal().duplicate()
			_igual(hoje.get("quando"), "hoje", "no dia")
			vespera.quando = "hoje"
			_igual(hoje, vespera, "o mesmo aviso")
			m.relogio.passos = m.relogio.duracao_dia - 1
			m.passo()
			_igual([m.ataque.pos.size(), m.estrago.vieram], [_soma(hoje), _soma(hoje)], "vieram os do aviso")
			for i in m.ataque.pos.size():
				if not m.ataque.lado[i] in hoje.lados:
					_certo(false, "semente %d: veio por um lado sem aviso" % s)
			m.ataque = null


## O criterio do Marco 3: cem vezes igual, partindo da foto guardada como texto.
func teste_cem_vezes_igual() -> void:
	var m := _fazenda([Vector2i(23, 13)], [Vector2i(24, 12), Vector2i(24, 13), Vector2i(24, 14)])
	var dia := Ataque.dia_do(m.semente, 3)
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
	var dia := Ataque.dia_do(a.semente, 3)
	for m: Mundo in [a, b]:
		m.relogio.dia = dia
	while a.relogio.dia == dia:
		a.correr(0.5)
	b.dormir()
	_igual(a.estrago, b.estrago, "acordado ou dormindo")
	_igual(a.para_dados().canteiros, b.para_dados().canteiros, "a mesma roca de manha")
	_certo(a.estrago.vieram == 11 and a.ataque == null, "o ataque terminou")


func teste_fechar_no_meio() -> void:
	var a := _fazenda([Vector2i(23, 13)])
	a.relogio.dia = Ataque.dia_do(a.semente, 2)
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
	var e := _noite(m, Ataque.dia_do(m.semente, 3))
	_certo(e.cercas > 0 and e.plantas > 0, "quebraram %d cercas e comeram %d" % [e.cercas, e.plantas])
	var caidas := m.obras.todas("cerca").filter(func(o: Dictionary) -> bool: return o.get("caida", false)).size()
	_igual(caidas, e.cercas, "as quebradas ficam caidas de noite")
	m.dormir()
	_igual(m.obras.todas("cerca").filter(func(o: Dictionary) -> bool: return o.get("caida", false)).size(), 0, "e voltam de manha")


func teste_cerca_desvia() -> void:
	# uma linha curta: vale mais dar a volta do que quebrar
	var m := _fazenda([], [Vector2i(24, 12), Vector2i(24, 13), Vector2i(24, 14)])
	var e := _noite(m, Ataque.dia_do(m.semente, 1))
	_igual(e.cercas, 0, "deram a volta")


func teste_sem_planta_e_sem_maquina() -> void:
	var m := mapa.mundo(ajustes)
	m.semente = 3
	var e := _noite(m, Ataque.dia_do(3, 3))
	_igual([e.plantas, e.maquinas, e.itens, e.cercas], [0, 0, 0, 0], "fazenda vazia: nada a perder")
	m = mapa.mundo(ajustes)
	m.semente = 3
	m.economia.caixote.milho = 9
	m.economia.mochila.milho = 9
	m.economia.pecas.cerca = 3
	for i in 3:
		m.construir("cerca", Vector2i(20 + i, 14))
	e = _noite(m, Ataque.dia_do(3, 3))
	_igual([e.itens, m.economia.caixote.milho, m.economia.mochila.milho], [5, 4, 9], "roubam 5 do caixote, e nada da mochila")
	_certo(e.cercas >= 1, "sem maquina, o Torrao derruba cerca")


func teste_raspas() -> void:
	var m := _fazenda([Vector2i(22, 11), Vector2i(15, 11)])
	m.economia.pecas.virote = 1
	m.relogio.dia = Ataque.dia_do(m.semente, 3)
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
	m.relogio.dia = Ataque.dia_do(7, 1)
	m.relogio.passos = m.relogio.duracao_dia - 1
	m.passo()
	m = null
	_certo(w.get_ref() == null, "a fazenda do replay ficou presa na memoria")
