class_name Ataque
extends RefCounted
## Uma noite de ataque, do anoitecer ate o ultimo inimigo sair. Passos fixos de um decimo de segundo e sorteio proprio:
## a mesma fazenda com a mesma semente da sempre a mesma noite, e e isso que faz o replay ser verdade.
## Nao mexe no mundo: conta o que aconteceu em `fatos`, e quem aplica e o Mundo.

enum Tipo { FARELO, TORRAO }
enum Estado { ESPERANDO, ANDANDO, BATENDO, COMENDO, FUGINDO, CAINDO, FORA }

const PASSO := 0.1                              ## segundos por passo
const RAIO := [0.40, 0.75]                      ## quanto cada um empurra os vizinhos
const TEMPO_CAINDO := 1.6
const VOO := 13.0                               ## metros por segundo da flecha
const PESO_CERCA := [9, 6]                      ## quantos metros a mais cada tipo anda para nao bater numa cerca
const PESO_ENFEITE := [4, 3]                    ## o mesmo, para um vaso ou um banco no caminho
const SOBRA := 60                               ## passos antes de amanhecer em que todos ja vao embora

var ajustes: Ajustes
var onda: Dictionary                            ## {dia, farelos, torroes, lados}
var passos := 0
var acabou := false

# um lugar por inimigo
var tipo := PackedInt32Array()
var estado := PackedInt32Array()
var pos := PackedVector2Array()
var antes := PackedVector2Array()               ## posicao no passo anterior, para a tela suavizar
var giro := PackedFloat32Array()
var tempo := PackedFloat32Array()               ## ha quanto tempo esta no estado atual
var vida := PackedInt32Array()
var cheio := PackedByteArray()                  ## 1 = ja comeu, roubou ou rachou
var _nasce := PackedInt32Array()                ## em que passo aparece
var _saida: Array[Vector2i] = []                ## por onde entrou e por onde vai embora
var _alvo: Array[Vector2i] = []                 ## planta, maquina, cerca ou caixote que esta estragando
var _jurado := PackedInt32Array()               ## dano que ja esta a caminho nas flechas

var bestas: Array[Dictionary] = []              ## {q, p, espera}
var flechas: Array[Dictionary] = []             ## {de, em, quem, sai, chega}
var cercas: Dictionary[Vector2i, float] = {}    ## vida de cada cerca ou enfeite em pe: os dois barram, e os dois caem
var fatos: Array[Dictionary] = []               ## os deste passo: {nome, onde, ...}
var rastros: Array[Array] = []                  ## [onde, giro, tipo]: as pegadas que ficam, para explicar o caminho
var _pegada := PackedVector2Array()             ## onde cada um deixou a ultima

var _plantas: Dictionary[Vector2i, bool] = {}   ## as que ainda estao no chao
var _maquinas: Dictionary[Vector2i, Dictionary] = {}
var _tomados: Dictionary[Vector2i, int] = {}    ## alvo -> quem esta nele
var _pode_comer := 0                            ## quantas plantas ainda podem ser perdidas
var _pode_roubar := 0
var _rouba := false                             ## quase sem roca, o Farelo vai atras do caixote
var _enfeites: Dictionary[Vector2i, bool] = {}
var _caixote: Array[Vector2i] = []
var _peso: Array[PackedInt32Array] = [PackedInt32Array(), PackedInt32Array()]
var _campos: Dictionary = {}                    ## nome -> Campo; some quando algo muda
var _fim: int
var _dano := 1
var _sorte := RandomNumberGenerator.new()
var _terras: Terras


func _init(mundo: Mundo, desta: Dictionary) -> void:
	ajustes = mundo.ajustes
	onda = desta
	_sorte.seed = onda.semente
	_terras = mundo.terras
	_fim = mundo.relogio.duracao_noite - SOBRA
	_dano = ajustes.dano_virote if mundo.economia.pecas.get("virote", 0) > 0 else 1
	for q in mundo.cultivos.canteiros:
		if mundo.cultivos.canteiros[q].cultivo != "":
			_plantas[q] = true
	_pode_comer = _plantas.size() / 2           # nunca mais que metade
	_rouba = _pode_comer == 0                   # uma planta sozinha nao serve de escudo para o caixote
	_pode_roubar = mini(ajustes.roubo, Economia.soma(mundo.economia.caixote))
	var livre := PackedInt32Array()
	livre.resize(Campo.L * Campo.A)
	for i in livre.size():
		livre[i] = 1 if mundo.pisa(Grade.do_indice(i)) else 0
	for q in mundo.obras.feitas:
		var o := mundo.obras.feitas[q]
		if enfeite(o.id):
			cercas[q] = ajustes.vida_enfeite
			_enfeites[q] = true
		match o.id:
			"cerca":
				cercas[q] = ajustes.vida_cerca
			"besta":
				bestas.append({q = q, p = Obras.meio(o), espera = 0})
			Obras.CAIXOTE:
				_caixote = _volta(o)
		if mundo.producao.e_maquina(o) and not o.rachada:
			_maquinas[q] = {p = Obras.meio(o), lado = o.lado, volta = _volta(o)}
		if o.id != "esteira" and not cercas.has(q):
			for s in Obras.quadrados(q, o.lado):
				livre[Grade.indice(s)] = 0
	for t in 2:
		_peso[t] = livre.duplicate()
		for q in cercas:
			_peso[t][Grade.indice(q)] = (PESO_ENFEITE if _enfeites.has(q) else PESO_CERCA)[t]
	_escalar()


## Vaso, banco, anao...: sem isso, um anel de vasos seria a melhor defesa do jogo.
func enfeite(id: String) -> bool:
	var c := ajustes.construcao(id)
	return c != null and c.tipo == "enfeite"


## Os quadrados em volta de uma obra.
static func _volta(o: Dictionary) -> Array[Vector2i]:
	var r: Array[Vector2i] = []
	for y in range(-1, o.lado.y + 1):
		for x in range(-1, o.lado.x + 1):
			if (x < 0 or x >= o.lado.x) != (y < 0 or y >= o.lado.y):
				r.append((o.q as Vector2i) + Vector2i(x, y))
	return r


## Quem vem, por onde e quando. Os Torroes saem na frente porque sao lentos; cada lado recebe sua parte.
func _escalar() -> void:
	var lados: Array = onda.lados
	for t in 2:
		var quantos: int = [onda.farelos, onda.torroes][t]
		for i in quantos:
			var vao := Mapa.vao(lados[i % lados.size()], _terras)
			var q := vao.position + Vector2i(_sorte.randi_range(0, vao.size.x - 1), _sorte.randi_range(0, vao.size.y - 1))
			var ordem := i / lados.size()
			tipo.append(t)
			estado.append(Estado.ESPERANDO)
			var p := Grade.centro(q) + Vector2(_sorte.randf_range(-0.3, 0.3), _sorte.randf_range(-0.3, 0.3)) + Mapa.RUMO[lados[i % lados.size()]] * 0.8
			pos.append(p)
			antes.append(p)
			giro.append(0.0)
			tempo.append(0.0)
			vida.append(ajustes.vida_farelo if t == Tipo.FARELO else ajustes.vida_torrao)
			cheio.append(0)
			_nasce.append(10 + ordem * ([9, 45][t] as int) + (0 if t == Tipo.TORRAO else 25) + _sorte.randi_range(0, 4))
			_saida.append(q)
			_alvo.append(Grade.NADA)
			_jurado.append(0)
			_pegada.append(p)


func passo() -> void:
	if acabou:
		return
	passos += 1
	fatos.clear()
	antes = pos.duplicate()
	_voar()
	_atirar()
	if passos >= _fim + SOBRA - 5:              # amanheceu: some quem ainda estiver no meio de qualquer coisa
		for i in pos.size():
			if estado[i] != Estado.FORA:
				_mudar(i, Estado.FORA)
	var vivos := 0
	for i in pos.size():
		tempo[i] += PASSO
		match estado[i]:
			Estado.ESPERANDO:
				if passos >= _nasce[i]:
					_mudar(i, Estado.ANDANDO)
					fatos.append({nome = &"entrou", onde = pos[i], quem = i, tipo = tipo[i]})
			Estado.ANDANDO:
				_andar(i)
			Estado.BATENDO:
				_bater(i)
			Estado.COMENDO:
				_comer(i)
			Estado.FUGINDO:
				_fugir(i)
			Estado.CAINDO:
				if tempo[i] >= TEMPO_CAINDO:
					_mudar(i, Estado.FORA)
		if estado[i] != Estado.FORA:
			vivos += 1
	if vivos == 0:
		acabou = true
		fatos.append({nome = &"acabou", onde = Vector2.ZERO})


# ------------------------------------------------------------------ o que cada um quer
## Os quadrados aonde este tipo quer chegar agora. Muda quando alguem pega um alvo, e por isso ninguem faz fila na mesma planta.
func _campo(t: int) -> Campo:
	if _campos.has(t):
		return _campos[t]
	var alvos: Array[Vector2i] = []
	if t == Tipo.FARELO:
		if _pode_comer > 0:
			for q in _plantas:
				if not _tomados.has(q):
					alvos.append(q)
		elif _pode_roubar > 0 and _rouba:
			alvos = _caixote.duplicate()
	else:
		for q in _maquinas:
			if not _tomados.has(q):
				alvos.append_array(_maquinas[q].volta)
		if _maquinas.is_empty():
			for q in cercas:
				if not _tomados.has(q) and not _enfeites.has(q):
					alvos.append(q)
	alvos = alvos.filter(func(q: Vector2i) -> bool: return Grade.dentro(q) and _peso[t][Grade.indice(q)] > 0)
	_campos[t] = Campo.new(_peso[t], alvos)
	return _campos[t]


func _campo_de_saida(i: int) -> Campo:
	var k := [tipo[i], _saida[i]]
	if not _campos.has(k):
		_campos[k] = Campo.new(_peso[tipo[i]], [_saida[i]] as Array[Vector2i])
	return _campos[k]


func _mudaram_alvos() -> void:
	_campos.erase(Tipo.FARELO)
	_campos.erase(Tipo.TORRAO)


func _andar(i: int) -> void:
	var t := tipo[i]
	if passos >= _fim:
		_desistir(i)
		return
	var campo := _campo(t)
	var q := _quadrado(i)
	if campo.em(q) >= Campo.LONGE:
		_desistir(i)
		return
	# chegou?
	var alvo := _alcanca(i, q)
	if alvo != Grade.NADA:
		_alvo[i] = alvo
		_tomados[alvo] = i
		if t == Tipo.FARELO:
			if _plantas.has(alvo):
				_pode_comer -= 1
			else:
				_pode_roubar -= 1
				_tomados.erase(alvo)            # no caixote cabe mais de um
		_mudaram_alvos()
		_mudar(i, Estado.COMENDO)
		return
	_seguir(i, q, campo)


## O alvo ao alcance da boca ou da mao, se houver um livre.
func _alcanca(i: int, q: Vector2i) -> Vector2i:
	if tipo[i] == Tipo.FARELO:
		if _pode_comer > 0:
			for p: Vector2i in [q] + Array(Campo.VIZINHOS.map(func(v: Vector2i) -> Vector2i: return q + v)):
				if _plantas.has(p) and not _tomados.has(p) and Grade.centro(p).distance_to(pos[i]) < 0.62:
					return p
		elif _pode_roubar > 0 and _rouba and q in _caixote:
			return q
		return Grade.NADA
	for m in _maquinas:
		if not _tomados.has(m):
			var d: Vector2 = (pos[i] - _maquinas[m].p).abs() - Vector2(_maquinas[m].lado) * 0.5
			if d.max(Vector2.ZERO).length() < 0.62:
				return m
	if _maquinas.is_empty() and cercas.has(q) and not _tomados.has(q) and not _enfeites.has(q):
		return q
	return Grade.NADA


func _seguir(i: int, q: Vector2i, campo: Campo) -> void:
	var t := tipo[i]
	var prox := campo.proximo(q)
	if cercas.has(prox) and not (cercas.has(q) and prox == q):
		var falta := Grade.centro(prox).distance_to(pos[i])
		if falta < [0.75, 1.0][t]:
			_alvo[i] = prox
			_mudar(i, Estado.BATENDO)
			return
	var para := Grade.centro(prox) - pos[i]
	if para.length() < 0.05:
		return
	var reto := para.normalized()
	var rumo := (reto + _afastar(i) * 0.7).limit_length(1.0)
	var v: float = [ajustes.passo_farelo, ajustes.passo_torrao][t] * PASSO
	var novo := pos[i] + rumo * v
	var nq := Grade.quadrado(novo)
	if nq != q and Grade.dentro(nq) and _peso[t][Grade.indice(nq)] != 1:
		rumo = reto                             # o empurrao ia jogar contra a parede: segue reto
		novo = pos[i] + reto * v
	pos[i] = novo
	giro[i] = rotate_toward(giro[i], atan2(rumo.x, rumo.y), 5.0 * PASSO)
	if estado[i] == Estado.ANDANDO and _pegada[i].distance_to(novo) > [0.8, 1.0][t]:
		_pegada[i] = novo
		rastros.append([novo, giro[i], t])


func _bater(i: int) -> void:
	var c := _alvo[i]
	if not cercas.has(c):                       # caiu: segue caminho
		_mudar(i, Estado.FUGINDO if cheio[i] or passos >= _fim else Estado.ANDANDO)
		return
	_olhar(i, Grade.centro(c))
	cercas[c] -= [ajustes.bate_farelo, ajustes.bate_torrao][tipo[i]] * PASSO
	if roundi(tempo[i] * 10.0) % 10 == 3:
		fatos.append({nome = &"bateu", onde = Grade.centro(c), quem = i, tipo = tipo[i]})
	if cercas[c] <= 0.0:
		_derrubar(c)


func _derrubar(c: Vector2i) -> void:
	cercas.erase(c)
	for t in 2:
		_peso[t][Grade.indice(c)] = 1
	_campos.clear()
	fatos.append({nome = &"quebrou", onde = Grade.centro(c), q = c})


func _comer(i: int) -> void:
	var a := _alvo[i]
	var t := tipo[i]
	_olhar(i, _maquinas[a].p if _maquinas.has(a) else Grade.centro(a))
	if t == Tipo.TORRAO and roundi(tempo[i] * 10.0) % 10 == 5:
		fatos.append({nome = &"bateu", onde = Grade.centro(a), quem = i, tipo = t})
	if tempo[i] < [ajustes.tempo_farelo, ajustes.tempo_torrao][t]:
		return
	cheio[i] = 1
	_tomados.erase(a)
	if t == Tipo.FARELO:
		if _plantas.has(a):
			_plantas.erase(a)
			fatos.append({nome = &"comeu", onde = Grade.centro(a), q = a, quem = i})
		else:
			fatos.append({nome = &"roubou", onde = Grade.centro(a), quem = i})
	elif _maquinas.has(a):
		_maquinas.erase(a)
		fatos.append({nome = &"rachou", onde = Grade.centro(a), q = a, quem = i})
	elif cercas.has(a):
		_derrubar(a)
	_mudaram_alvos()
	_mudar(i, Estado.FUGINDO)


## Nao sobrou nada para ele, ou esta amanhecendo.
func _desistir(i: int) -> void:
	fatos.append({nome = &"desistiu", onde = pos[i], quem = i})
	_mudar(i, Estado.FUGINDO)


func _fugir(i: int) -> void:
	var q := _quadrado(i)
	if q == _saida[i] or passos >= _fim + SOBRA - 5:
		_mudar(i, Estado.FORA)
		fatos.append({nome = &"saiu", onde = pos[i], quem = i})
		return
	var campo := _campo_de_saida(i)
	if campo.em(q) >= Campo.LONGE:
		_mudar(i, Estado.FORA)
		return
	_seguir(i, q, campo)


# ------------------------------------------------------------------ bestas
func _atirar() -> void:
	for b in bestas:
		b.espera -= 1
		if b.espera > 0:
			continue
		var quem := -1
		var perto := ajustes.alcance_besta
		for i in pos.size():
			if estado[i] in [Estado.ESPERANDO, Estado.CAINDO, Estado.FORA] or _jurado[i] >= vida[i]:
				continue
			var d := pos[i].distance_to(b.p)
			if d <= perto:
				perto = d
				quem = i
		if quem < 0:
			b.espera = 0
			continue
		b.espera = roundi(ajustes.espera_besta / PASSO)
		_jurado[quem] += _dano
		flechas.append({de = b.p, q = b.q, quem = quem, sai = passos, chega = passos + maxi(1, roundi(perto / VOO / PASSO))})
		fatos.append({nome = &"atirou", onde = b.p, q = b.q, quem = quem})


func _voar() -> void:
	for f in flechas:
		if passos < f.chega:
			continue
		var i: int = f.quem
		_jurado[i] -= _dano
		if estado[i] == Estado.CAINDO or estado[i] == Estado.FORA:
			continue
		vida[i] -= _dano
		fatos.append({nome = &"acertou", onde = pos[i], quem = i, tipo = tipo[i]})
		if vida[i] <= 0:
			_cair(i)
	flechas = flechas.filter(func(f: Dictionary) -> bool: return passos < f.chega)


func _cair(i: int) -> void:
	if estado[i] == Estado.COMENDO and not cheio[i]:
		var a := _alvo[i]                       # largou o que estava estragando: outro pode vir
		_tomados.erase(a)
		if tipo[i] == Tipo.FARELO:
			if _plantas.has(a):
				_pode_comer += 1
			else:
				_pode_roubar += 1
		_mudaram_alvos()
	_mudar(i, Estado.CAINDO)
	fatos.append({nome = &"caiu", onde = pos[i], quem = i, tipo = tipo[i]})


# ------------------------------------------------------------------ miudezas
## Onde este esta. Quem ainda vem de fora, na terra seca, conta como na entrada.
func _quadrado(i: int) -> Vector2i:
	var q := Grade.quadrado(pos[i])
	return q if Grade.dentro(q) and _terras.viva(q) else _saida[i]


func _mudar(i: int, novo: Estado) -> void:
	estado[i] = novo
	tempo[i] = 0.0


func _olhar(i: int, onde: Vector2) -> void:
	var d := onde - pos[i]
	giro[i] = rotate_toward(giro[i], atan2(d.x, d.y), 6.0 * PASSO)


func _afastar(i: int) -> Vector2:
	var soma := Vector2.ZERO
	for j in pos.size():
		if j == i or estado[j] == Estado.ESPERANDO or estado[j] >= Estado.CAINDO:
			continue
		var d := pos[i] - pos[j]
		var perto: float = RAIO[tipo[i]] + RAIO[tipo[j]]
		var dist := d.length()
		if dist < perto and dist > 0.001:
			soma += d / dist * (1.0 - dist / perto) * 1.6
	return soma


## Numero que resume a situacao inteira. Duas noites iguais dao o mesmo numero.
func impressao() -> int:
	return hash([passos, estado, pos, giro, tempo, vida, cheio, flechas, cercas])


func vivos() -> int:
	var n := 0
	for e in estado:
		if e != Estado.FORA and e != Estado.CAINDO:
			n += 1
	return n


# ------------------------------------------------------------------ o calendario
## O ataque da noite deste dia, ou vazio. Sai todo da semente da partida, entao o aviso da vespera nunca mente.
static func do_dia(semente: int, dia: int) -> Dictionary:
	var s := RandomNumberGenerator.new()
	s.seed = semente
	var segundo := s.randi_range(5, 6)
	var terceiro := s.randi_range(8, 9)
	var lados := [0, 1, 2, 3]
	for i in range(3, 0, -1):
		var j := s.randi_range(0, i)
		var x: int = lados[i]
		lados[i] = lados[j]
		lados[j] = x
	var r := {dia = dia, semente = hash([semente, dia]), farelos = 0, torroes = 0, lados = [], qual = 0}
	if dia == 3:
		r.merge({farelos = 4, lados = [lados[0]], qual = 1}, true)
	elif dia == segundo:
		r.merge({farelos = 8, torroes = 2, lados = [lados[1]], qual = 2}, true)
	elif dia == terceiro:
		r.merge({farelos = 14, torroes = 4, lados = [lados[2], lados[3]], qual = 3}, true)
	elif dia > 10 and dia % 3 == 1:             # depois dos dez dias, um a cada tres noites
		s.seed = r.semente
		var a := s.randi_range(0, 3)
		r.merge({farelos = 14, torroes = 4, lados = [a, (a + s.randi_range(1, 3)) % 4], qual = 4}, true)
	else:
		return {}
	return r
