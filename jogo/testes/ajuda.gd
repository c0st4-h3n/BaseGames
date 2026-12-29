extends "res://testes/base.gd"
## Ajudar sem lutar: cada ajuda no numero certo, o que nao pode, e o replay e o arquivo contando exatamente a mesma noite.

var ajustes: Ajustes = load("res://dados/ajustes.tres")
var mapa := Mapa.new()

const LUZ := &"lanterna"
const CARGA := &"recarregar"
const LEVANTA := &"levantar"
const APITO := &"apito"


## A mesma fazenda dos testes de combate: 24 plantas, moinho e forno.
func _fazenda(bestas: Array = [], semente := 7) -> Mundo:
	var m := mapa.mundo(ajustes)
	m.semente = semente
	m.economia.terra = 36
	for y in 4:
		for x in 6:
			m.abrir(Vector2i(16 + x, 12 + y))
			m.cultivos.plantar(Vector2i(16 + x, 12 + y), "milho")
	for p in m.economia.pecas:
		m.economia.pecas[p] = 200
	m.construir("moinho", Vector2i(16, 9))
	m.construir("forno", Vector2i(20, 9))
	for b: Vector2i in bestas:
		_certo(m.construir("besta", b), "besta em %s" % b)
	return m


## A defesa que uma pessoa cuidadosa tem na semana deste ataque, virada para o lado certo. `forca` 0 = nada, 1 = uma besta so.
func _defender(m: Mundo, qual: int, forca: int) -> void:
	var lados: Array = Ataque.do_dia(m.semente, Ataque.dia_do(m.semente, qual)).lados
	m.economia.caixote.milho = 6
	m.economia.caixote.broa = 6
	m.economia.pecas.virote = int(forca == 2 and qual >= 4)
	if forca == 0:
		return
	var meio := Vector2(18.5, 13.5)
	for k in (1 if forca == 1 else mini(1 + qual / 2, 5)):
		var rumo: Vector2 = Mapa.RUMO[lados[k % lados.size()]]
		_por_perto(m, "besta", meio + rumo * 4.5 + Vector2(-rumo.y, rumo.x) * [0.0, 2.5, -2.5, 4.0, -4.0][k / lados.size()])
	if forca == 1:
		return
	var rumo: Vector2 = Mapa.RUMO[lados[0]]
	if qual >= 2:
		for i in 6:
			_por_perto(m, "cerca", meio + rumo * 6.5 + Vector2(-rumo.y, rumo.x) * (i - 2.5))
	if qual >= 6:
		_por_perto(m, "isca", meio + rumo * 6.0)
	if qual >= 8:
		_por_perto(m, "esguicho", meio + rumo * 5.0 + Vector2(-rumo.y, rumo.x) * 1.2)


func _por_perto(m: Mundo, id: String, p: Vector2) -> void:
	var melhor := Grade.NADA
	for y in range(-3, 4):
		for x in range(-3, 4):
			var q := Vector2i(p.round()) + Vector2i(x, y)
			if m.impede(id, q) == "" and (melhor == Grade.NADA or Vector2(q).distance_to(p) < Vector2(melhor).distance_to(p)):
				melhor = q
	m.construir(id, melhor)


func _anoitecer(m: Mundo, qual: int) -> void:
	m.relogio.dia = Ataque.dia_do(m.semente, qual)
	m.relogio.passos = m.relogio.duracao_dia - 1
	m.passo()
	_certo(m.ataque != null, "era para ter ataque")


## Uma noite escolhida, ja comecada.
func _com(m: Mundo, quem: Dictionary) -> void:
	var onda := {dia = m.relogio.dia, semente = 11, qual = 1, lados = [1], farelos = 0, torroes = 0, cascas = 0, poeiras = 0, grandao = "", vida_grandao = 0}
	onda.merge(quem, true)
	m.relogio.passos = m.relogio.duracao_dia
	m._vir(onda)


## Anda ate acontecer. Se a noite acabar antes, falha em vez de rodar para sempre.
func _ate(m: Mundo, aconteceu: Callable, oque: String) -> void:
	while m.em_ataque() and not aconteceu.call():
		m.passo()
	_certo(m.em_ataque(), "a noite acabou antes de: %s" % oque)


## Uma fazenda nova a partir do que se guardou, passando pelo texto do arquivo.
func _voltar(dados: Dictionary) -> Mundo:
	var r := mapa.mundo(ajustes)
	_certo(r.de_dados(JSON.parse_string(JSON.stringify(dados))), "abre")
	return r


## O replay como a tela faz: a foto, desde o anoitecer.
func _replay(m: Mundo) -> Mundo:
	var f := m.foto.duplicate(true)
	f.ate = m.relogio.duracao_dia
	return _voltar(f)


func _tudo(m: Mundo) -> String:
	return JSON.stringify([m.estrago, m.economia.caixote, m.economia.mochila, m._obras_para_dados(), m.ajudas,
		m.obras.feitas.keys().filter(func(q: Vector2i) -> bool: return m.obras.feitas[q].get("caida", false)).size()])


# ------------------------------------------------------------------ o replay continua sendo a verdade
func teste_replay_com_ajudas() -> void:
	var diferentes := 0
	var ajudas := 0
	for s in 6:
		for qual: int in [1, 2, 4, 5, 6, 8]:
			var m := _fazenda([], s)
			_defender(m, qual, s % 3)
			m.economia.mochila.apito = 1
			_anoitecer(m, qual)
			var j := Ajudante.new(m, Vector2.ZERO, "bem" if s % 2 else "devagar")
			var original := PackedInt64Array()
			while m.em_ataque():
				m.passo()
				original.append(m.ataque.impressao())
				j.passo()
			ajudas += m.ajudas.size()
			var r := _replay(m)
			var copia := PackedInt64Array()
			while r.em_ataque():
				r.passo()
				copia.append(r.ataque.impressao())
			diferentes += int(copia != original or _tudo(r) != _tudo(m))
	_igual(diferentes, 0, "noites que o replay conta diferente")
	_certo(ajudas > 150, "com ajuda de verdade: %d" % ajudas)


## A prova de que a comparacao enxerga: sem a lista, ou com uma ajuda um passo depois, a noite e outra.
func teste_replay_sem_ajudas_e_outro() -> void:
	var m := _fazenda()
	_defender(m, 5, 1)
	_anoitecer(m, 5)
	var j := Ajudante.new(m)
	while m.em_ataque():
		m.passo()
		j.passo()
	var fim := m.ataque.impressao()
	var igual := _replay(m)
	var guardadas := m.foto.ajudas as Array
	m.foto.ajudas = []
	var sem := _replay(m)
	m.foto.ajudas = guardadas.duplicate(true)
	m.foto.ajudas[0][0] += 1
	var tarde := _replay(m)
	var separou := [false, false]
	while igual.em_ataque():
		igual.passo()
		for x: Array in [[0, sem], [1, tarde]]:
			x[1].passo()
			separou[x[0]] = separou[x[0]] or x[1].ataque.impressao() != igual.ataque.impressao()
	_igual([igual.ataque.impressao() == fim, separou], [true, [true, true]], "so a lista certa conta a mesma noite")


## Fecha o jogo em varios instantes, inclusive logo depois de ajudar, abre, e segue ajudando igual.
func teste_fechar_no_meio_das_ajudas() -> void:
	var m := _fazenda()
	_defender(m, 6, 1)
	m.economia.mochila.apito = 2
	_anoitecer(m, 6)
	var j := Ajudante.new(m)
	var abertos: Array[Mundo] = []
	var fecha_em := [0, 1, 90, 200, 333]
	while m.em_ataque():
		var antes := m.ajudas.size()
		if m.ataque.passos in fecha_em:         # antes de ajudar
			abertos.append(_voltar(m.para_dados()))
			_igual(abertos[-1].ataque.impressao(), m.ataque.impressao(), "volta no mesmo instante, passo %d" % m.ataque.passos)
			_igual(JSON.stringify(abertos[-1].para_dados()), JSON.stringify(m.para_dados()), "e guarda o mesmo")
		j.passo()
		if m.ajudas.size() > antes:
			var x: Array = m.ajudas[-1]
			for r in abertos:                   # as outras partidas repetem a ajuda da pessoa
				if r.ataque.passos == m.ataque.passos and r.ajudas.size() < m.ajudas.size():
					_certo(r.ajudar(StringName(x[1]), Vector2(x[2], x[3]) / 1000.0), "a mesma ajuda vale na que voltou")
			if m.ajudas.size() in [1, 4, 8]:    # e fecha logo depois de ajudar, antes do passo seguinte
				var r := _voltar(m.para_dados())
				_igual(r.ataque.impressao(), m.ataque.impressao(), "a ajuda numero %d foi junto" % m.ajudas.size())
				_igual(r.ajudas, m.ajudas, "com a lista igual")
				abertos.append(r)
		m.passo()
		var iguais := true
		for r in abertos:
			r.passo()
			iguais = iguais and r.ataque.impressao() == m.ataque.impressao()
		if not iguais:
			_certo(false, "passo %d: separaram" % m.ataque.passos)
			break
	_certo(abertos.size() >= 6, "fechou %d vezes" % abertos.size())
	for r in abertos:
		_igual(_tudo(r), _tudo(m), "termina igual")
		r.dormir()
	m.dormir()
	for r in abertos:
		_igual(JSON.stringify(r.para_dados()), JSON.stringify(m.para_dados()), "e a manha tambem")
	# de manha o replay continua guardado, com as ajudas
	var manha := _voltar(m.para_dados())
	_igual([manha.foto.ajudas, manha.estrago], [m.ajudas, m.estrago], "o replay da manha tem as ajudas")
	var de_novo := _replay(manha)
	while de_novo.em_ataque():
		de_novo.passo()
	_igual(de_novo.estrago, m.estrago, "e conta a mesma noite")


## Dormir depois de ajudar um pouco: o resto da noite passa sozinho, e o replay sabe das que houve.
func teste_ajudar_e_dormir() -> void:
	var m := _fazenda([Vector2i(23, 13)])
	_com(m, {farelos = 6})
	_igual(m.ajudas, [], "comeca sem nenhuma")
	for i in 120:
		m.passo()
		m.ajudar(LUZ, m.ataque.pos[0])
	var n := m.ajudas.size()
	_certo(n >= 1, "ajudou")
	m.dormir()
	_igual([m.estrago.ajudas, m.foto.ajudas.size()], [n, n], "ficaram guardadas")
	_certo(not m.ajudar(LUZ, Vector2.ZERO), "de dia nao ha o que ajudar")


# ------------------------------------------------------------------ cada ajuda
func teste_lanterna() -> void:
	var m := _fazenda()
	_com(m, {farelos = 1})
	_ate(m, func() -> bool: return m.ataque.estado[0] == Ataque.Estado.COMENDO, "comer")
	var p := m.ataque.pos[0]
	_certo(not m.ajudar(LUZ, p + Vector2(Ataque.LUZ + 0.1, 0)), "de longe nao pega")
	_igual(m.ajuda_possivel(p + Vector2(2.0, 0)).get("tipo"), LUZ, "o botao oferece a lanterna")
	_certo(m.ajudar(LUZ, p + Vector2(2.0, 0)), "a dois metros, sim")
	_igual([m.ataque.estado[0], m.estrago.espantou, m.estrago.ajudas], [Ataque.Estado.FUGINDO, 1, 1], "fugiu, e a planta ficou")
	_certo(not m.ajudar(LUZ, m.ataque.pos[0]), "ainda acendendo")
	_igual(m.ajuda_possivel(p), {}, "e o botao sabe")
	_igual(m.ataque.espera(LUZ), 1.0, "acabou de usar")
	for i in 38:
		m.passo()
		_certo(m.ataque.estado[0] == Ataque.Estado.FUGINDO, "foge por quatro segundos")
	_certo(m.ataque.pos[0].distance_to(p) > 4.0, "foi longe")
	for i in 4:
		m.passo()
	_igual([m.ataque.estado[0], m.ataque.espera(LUZ) < 0.2], [Ataque.Estado.ANDANDO, true], "e volta")
	for vez in 2:
		_ate(m, func() -> bool: return m.ataque.estado[0] == Ataque.Estado.COMENDO and m.ataque.espera(LUZ) == 0.0, "voltar a comer")
		_certo(m.ajudar(LUZ, m.ataque.pos[0]), "susto %d" % (vez + 2))
	_ate(m, func() -> bool: return m.ataque.estado[0] == Ataque.Estado.COMENDO and m.ataque.espera(LUZ) == 0.0, "voltar pela terceira vez")
	_certo(not m.ajudar(LUZ, m.ataque.pos[0]), "depois de tres sustos, nao cai mais nessa")


## Torrao, Grandao e Casca fechada nem ligam. A Poeira larga o que leva.
func teste_lanterna_com_os_outros() -> void:
	var m := _fazenda()
	_com(m, {torroes = 1, cascas = 1, grandao = "verao", vida_grandao = 30})
	for i in 150:
		m.passo()
		for k in 3:
			if m.ataque.na_fazenda(k) and m.ajudar(LUZ, m.ataque.pos[k]):
				_certo(false, "assustou o tipo %d" % m.ataque.tipo[k])
	m = _fazenda()
	m.economia.caixote.milho = 2
	_com(m, {poeiras = 1})
	_ate(m, func() -> bool: return m.ataque.carga[0] != 0, "pegar o milho")
	_igual(m.economia.caixote.milho, 1, "pegou um milho")
	_certo(m.ajudar(LUZ, m.ataque.pos[0]), "assusta a que ja vai embora com ele")
	while m.em_ataque():
		m.passo()
	_igual([m.estrago.itens, m.estrago.devolveu], [0, 1], "largou")
	m.dormir()
	_igual(m.economia.caixote.milho, 2, "e de manha ele esta no caixote")


func teste_recarregar() -> void:
	var tiros := []
	for com in 2:
		var m := _fazenda([Vector2i(23, 13)])
		_com(m, {grandao = "verao", vida_grandao = 999, farelos = 4})
		var b := m.ataque.bestas[0]
		var g := m.ataque.tipo.find(Ataque.Tipo.GRANDAO)
		_ate(m, func() -> bool: return m.ataque.pos[g].distance_to(b.p) <= ajustes.alcance_besta - 0.5, "o Grandao chegar perto")
		if com:
			_certo(not m.ajudar(CARGA, b.p + Vector2(Ataque.MAO + 0.1, 0)), "longe da besta nao vale")
			_igual(m.ajuda_possivel(b.p), {tipo = CARGA, q = Vector2i(23, 13)}, "o botao diz qual")
			_certo(m.ajudar(CARGA, b.p + Vector2(1.5, 0)), "perto, vale")
			_certo(not m.ajudar(CARGA, b.p), "a mesma, so daqui a vinte segundos")
		var n := 0
		for i in 80:
			m.passo()
			n += m.ataque.fatos.filter(func(f: Dictionary) -> bool: return f.nome == &"atirou").size()
		tiros.append(n)
		if com:
			for i in 119:
				m.passo()
			_certo(not m.ajudar(CARGA, b.p), "19,9 segundos ainda nao")
			m.passo()
			_certo(m.em_ataque(), "ainda de noite")
			_certo(m.ajudar(CARGA, b.p), "vinte, sim")
	_certo(tiros[1] >= tiros[0] * 2 - 1 and tiros[0] >= 3, "atira dobrado por oito segundos: %s" % [tiros])


## Duas bestas juntas: recarrega uma, e o botao ja oferece a outra. E quebra o gelo.
func teste_recarregar_a_do_lado() -> void:
	var m := _fazenda([Vector2i(23, 13), Vector2i(23, 14)])
	_com(m, {grandao = "inverno", vida_grandao = 999})
	var p := Grade.centro(Vector2i(23, 13)) + Vector2(0.9, 0.3)
	_igual(m.ajuda_possivel(p).q, Vector2i(23, 13), "a mais perto")
	m.ajudar(CARGA, p)
	_igual(m.ajuda_possivel(p).q, Vector2i(23, 14), "depois a outra")
	var ouviu := 0
	while m.em_ataque() and ouviu == 0:
		m.passo()
		for f in m.ataque.fatos:
			if f.nome == &"congelou":
				ouviu += 1
				for b in m.ataque.bestas:
					if b.q == f.q:
						_certo(b.gelo > m.ataque.passos, "presa no gelo")
						b.pode = 0
						_certo(m.ajudar(CARGA, b.p), "recarrega")
						_igual(b.gelo, 0, "e o gelo quebra")
	_igual(ouviu, 1, "congelou")


func teste_levantar() -> void:
	var m := mapa.mundo(ajustes)
	m.economia.pecas.cerca = 9
	m.economia.pecas.fonte = 1
	for x in 5:
		m.construir("cerca", Vector2i(18 + x, 14))
	m.construir("fonte", Vector2i(18, 16))
	_com(m, {torroes = 1})
	_ate(m, func() -> bool: return not m.ataque.caidas.is_empty(), "cair a cerca")
	var q: Vector2i = m.ataque.caidas.keys()[0]
	var p := Grade.centro(q)
	_igual([m.obras.em(q).get("caida"), m.estrago.cercas], [true, 1], "caiu")
	_certo(not m.ajudar(LEVANTA, p + Vector2(Ataque.MAO + 0.1, 0)), "de longe nao")
	if m.ataque.pos[0].distance_to(p) < 0.7:
		_certo(not m.ajudar(LEVANTA, p), "com alguem em cima, tambem nao")
	_ate(m, func() -> bool: return m.por_que_nao_ajudar(LEVANTA, p) == "", "ele sair de cima")
	_igual(m.ajuda_possivel(p), {tipo = LEVANTA, q = q}, "o botao oferece")
	var antes: int = m.estrago.cercas
	_certo(m.ajudar(LEVANTA, p), "agora sim")
	_igual([m.obras.em(q).has("caida"), m.estrago.cercas, m.estrago.levantou, m.ataque.cercas[q]], [false, antes - 1, 1, ajustes.vida_cerca * Ataque.DE_PE], "de pe, com metade da vida")
	_certo(not m.ajudar(LEVANTA, p), "ja esta de pe")
	while m.em_ataque():
		m.passo()
	_igual(m.obras.todas("cerca").filter(func(o: Dictionary) -> bool: return o.get("caida", false)).size(), m.estrago.cercas, "a conta e a do que ficou no chao")
	# de dois quadrados
	m = mapa.mundo(ajustes)
	m.economia.pecas.fonte = 1
	_certo(m.construir("fonte", Vector2i(18, 14)), "fonte no lugar")
	_com(m, {grandao = "verao", vida_grandao = 99})
	_ate(m, func() -> bool: return not m.ataque.caidas.is_empty(), "cair a fonte")
	_ate(m, func() -> bool: return m.ajudar(LEVANTA, Obras.meio(m.obras.em(Vector2i(18, 14)))), "levantar a fonte")
	_igual([m.estrago.enfeites, m.estrago.levantou], [0, 1], "a fonte inteira volta")
	_igual(Obras.quadrados(Vector2i(18, 14), Vector2i(2, 2)).map(func(s: Vector2i) -> int: return m.ataque._peso[Ataque.Jeito.LEVE][Campo.lugar(s)]), [4, 4, 4, 4], "e barra nos quatro quadrados")


func teste_apito() -> void:
	var m := _fazenda()
	_com(m, {farelos = 6, torroes = 2, lados = [1, 3], grandao = "verao", vida_grandao = 60})
	for i in 130:
		m.passo()
	var d := Vector2(9, 0)
	_igual(m.por_que_nao_ajudar(APITO, d), "Você não tem apito.", "sem apito")
	_certo(not m.ajudar(APITO, d), "nao apita")
	m = _fazenda()
	m.economia.mochila.apito = 1
	m.economia.caixote.apito = 1
	_com(m, {farelos = 6, torroes = 2, lados = [1, 3], grandao = "verao", vida_grandao = 60})
	_certo(not m.ajudar(APITO, d), "sem ninguem na fazenda, nao gasta")
	for i in 130:
		m.passo()
	_certo(m.ajudar(APITO, d), "apitou")
	_igual([m.economia.total("apito"), m.economia.mochila.apito], [1, 0], "gastou um")
	var foi := true
	var fica := true
	for i in m.ataque.pos.size():
		if m.ataque.na_fazenda(i):
			if m.ataque.lado[i] == 1 and m.ataque.tipo[i] != Ataque.Tipo.GRANDAO:
				foi = foi and m.ataque.estado[i] == Ataque.Estado.FUGINDO
			elif m.ataque.lado[i] == 3:
				fica = fica and m.ataque.estado[i] != Ataque.Estado.FUGINDO
	_certo(foi and fica, "um lado inteiro foge, o outro nem ouviu")
	_certo(not m.ajudar(APITO, d), "tem que tomar folego")
	var g := m.ataque.tipo.find(Ataque.Tipo.GRANDAO)
	var p := m.ataque.pos[g]
	for i in Ataque.TONTO - 1:
		m.passo()
	_igual(m.ataque.pos[g], p, "o Grandao fica tonto no lugar")
	for i in 30:
		m.passo()
	_certo(m.ataque.pos[g] != p, "e depois segue")
	while m.em_ataque():
		m.passo()
	_certo(m.estrago.plantas == 3, "so os do outro lado comeram: %d" % m.estrago.plantas)


# ------------------------------------------------------------------ o que da errado
func teste_nao_vale() -> void:
	var m := _fazenda([Vector2i(23, 13)])
	m.economia.mochila.apito = 5
	for t in Ataque.AJUDAS:
		_certo(not m.ajudar(t, Vector2.ZERO), "de dia, %s nao vale" % t)
	_igual([m.ajuda_possivel(Vector2.ZERO), m.por_que_nao_ajudar(LUZ, Vector2.ZERO)], [{}, "Agora não precisa."], "nem se oferece")
	_com(m, {farelos = 4})
	for x: Array in [[&"", Vector2.ZERO], [&"bater", Vector2.ZERO], [LUZ, Vector2(NAN, 0)], [CARGA, Vector2(INF, INF)], [LUZ, Vector2(900, 900)], [CARGA, Vector2(-1e30, 0)], [LEVANTA, Vector2.ZERO]]:
		_certo(not m.ajudar(x[0], x[1]), "%s nao vale" % [x])
	_igual([m.ajudas, m.estrago.ajudas], [[], 0], "e nada disso fica na lista")
	while m.em_ataque():
		m.passo()
	for t in Ataque.AJUDAS:
		_certo(not m.ajudar(t, Grade.centro(Vector2i(23, 13))), "depois que acabou, %s nao vale" % t)
	_igual([m.ajudas, m.economia.mochila.apito], [[], 5], "e nao gasta")
	# no replay quem ajuda e o roteiro
	m = _fazenda([Vector2i(23, 13)])
	_com(m, {farelos = 4})
	m.ataque.roteiro = [[300, "recarregar", 0, 0]]
	_certo(not m.ajudar(CARGA, m.ataque.bestas[0].p), "no replay a pessoa so assiste")


## Arquivo mexido: a ajuda sem sentido some, o resto vale, e a noite continua.
func teste_dado_estragado() -> void:
	var m := _fazenda([Vector2i(23, 13)])
	_anoitecer(m, 3)
	for i in 100:
		m.passo()
		m.ajudar(CARGA, m.ataque.bestas[0].p)
	var bom := m.para_dados()
	_igual(bom.ajudas.size(), 1, "uma ajuda guardada")
	for lixo: Variant in [null, 7, "oi", {}, [], [null], [[]], [[1, "lanterna"]], [[1, "lanterna", 0, 0, 0]], [["a", "lanterna", 0, 0]], [[-5, "lanterna", 0, 0]], [[9e18, "lanterna", 0, 0]],
			[[3, "bater", 0, 0]], [[3, null, 0, 0]], [[3, "recarregar", "x", {}]], [[50, "lanterna", 1e30, -1e30]], [[50, "recarregar", 7500, 1500], [20, "recarregar", 7500, 1500]], range(3000), "x".repeat(9)]:
		var d := bom.duplicate(true)
		d.ajudas = lixo
		var r := _voltar(d)
		_certo(r.ataque != null and r.ataque.passos == m.ataque.passos, "volta no mesmo passo com %s" % str(lixo).left(40))
		while r.em_ataque():
			r.passo()
		_certo(r.ataque.acabou, "e a noite termina")
	var sem := bom.duplicate(true)
	sem.erase("ajudas")
	_igual(_voltar(sem).ajudas, [], "partida de antes das ajudas")
	# muitas repetidas: vale uma so de cada, e a lista tem fim
	var d := bom.duplicate(true)
	d.ajudas = []
	for i in 5000:
		d.ajudas.append([10, "recarregar", 7500, 1500])
	var r := _voltar(d)
	_certo(r.ajudas.size() <= r.relogio.duracao_noite, "a lista nao cresce sem fim")
	# o mesmo na foto guardada de manha
	m.dormir()
	d = m.para_dados()
	d.foto = m.foto.duplicate(true)
	d.foto.ajudas = "nada"
	_igual(_voltar(d).foto.ajudas, [], "foto com lixo no lugar das ajudas")


## Um dedo maluco: ajudas ao acaso, em qualquer lugar, varias por passo. Nada passa do limite, e o replay e igual.
func teste_caos() -> void:
	var s := RandomNumberGenerator.new()
	var diferentes := 0
	var valeram := 0
	var ruins := []
	for semente in 14:
		s.seed = semente
		var qual := 1 + semente % 10
		var m := _fazenda([], semente)
		_defender(m, qual, semente % 3)
		for x in 6:
			_por_perto(m, ["vaso", "fonte", "cerca"][x % 3], Vector2(s.randi_range(8, 26), s.randi_range(8, 19)))
		m.economia.mochila.apito = 3
		_anoitecer(m, qual)
		var original := PackedInt64Array()
		while m.em_ataque():
			m.passo()
			original.append(m.ataque.impressao())
			for vez in 3:
				var onde := Vector2(s.randf_range(-16, 16), s.randf_range(-12, 12))
				if vez == 0:                    # metade das vezes, em cima de alguma coisa
					var i := s.randi_range(0, m.ataque.pos.size() - 1)
					onde = m.ataque.pos[i]
				elif vez == 1 and not m.ataque.caidas.is_empty():
					onde = Grade.centro(m.ataque.caidas.keys()[0])
				valeram += int(m.ajudar(Ataque.AJUDAS[s.randi_range(0, 3)], onde))
			for i in m.ataque.pos.size():       # ninguem fica dentro de cerca de pe
				var o := m.obras.em(Grade.quadrado(m.ataque.pos[i]))
				if m.ataque.na_fazenda(i) and m.ataque.tipo[i] != Ataque.Tipo.POEIRA and not o.is_empty() and not o.get("caida", false):
					ruins.append([semente, m.ataque.passos, i, o.id])
		var e := m.estrago
		_certo(e.plantas <= 12 and e.itens <= 5 and e.maquinas <= 2 and e.cercas >= 0 and e.enfeites >= 0 and e.cairam <= e.vieram, "semente %d: %s" % [semente, e])
		_certo(m.economia.mochila.apito >= 0 and m.ataque.passos <= 600, "semente %d: acaba" % semente)
		var r := _replay(m)
		var copia := PackedInt64Array()
		while r.em_ataque():
			r.passo()
			copia.append(r.ataque.impressao())
		diferentes += int(copia != original or _tudo(r) != _tudo(m))
	_igual(diferentes, 0, "replays diferentes")
	_igual(ruins.slice(0, 4), [], "%d passos dentro de alguma coisa" % ruins.size())
	_certo(valeram > 100, "%d ajudas valeram" % valeram)
	print("       caos: %d ajudas valeram em 14 noites" % valeram)


# ------------------------------------------------------------------ quanto vale ajudar
## Estrago na mesma conta: planta 1, item 1, maquina 2 (o conserto e a noite parada).
func _estrago_medio(forca: int, ajuda: bool, sementes := 5) -> Array:
	var soma := 0.0
	var venceu := 0.0
	var n := 0
	for s in sementes:
		for qual in range(1, 11):
			var m := _fazenda([], s)
			_defender(m, qual, forca)
			_anoitecer(m, qual)
			var j := Ajudante.new(m)
			while m.em_ataque():
				m.passo()
				if ajuda:
					j.passo()
			soma += m.estrago.plantas + m.estrago.itens + 2.0 * m.estrago.maquinas
			venceu += float(m.estrago.venceu)
			n += 1
	return [soma / n, venceu / (n / 2.0)]


func teste_equilibrio() -> void:
	var t := {}
	for forca in 3:
		for ajuda: bool in [false, true]:
			t[[forca, ajuda]] = _estrago_medio(forca, ajuda)
		print("       %-12s | dormindo %.1f de estrago, vence o Grandao %d%% | ajudando %.1f, %d%%" % [["sem defesa", "uma besta", "cuidadosa"][forca],
			t[[forca, false]][0], t[[forca, false]][1] * 100, t[[forca, true]][0], t[[forca, true]][1] * 100])
	_certo(t[[0, false]][0] > 11.0, "sem defesa, doi")
	_certo(t[[2, false]][0] < t[[0, false]][0] * 0.35, "com defesa, perde pouco")
	_certo(t[[2, true]][0] < t[[2, false]][0] * 0.55, "ajudar bem corta o estrago pela metade")
	_certo(t[[1, true]][0] < t[[1, false]][0] * 0.75, "ajuda tambem quem tem uma besta so")
	_certo(t[[0, true]][0] > t[[0, false]][0] * 0.75, "so ajudar, sem defesa, nao basta")
	_certo(t[[2, true]][1] > t[[2, false]][1] + 0.1, "e o Grandao cai mais com ajuda")
