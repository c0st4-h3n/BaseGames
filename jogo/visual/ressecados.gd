class_name Ressecados
extends Node3D
## Os Ressecados em lotes: cada pose e um modelo pronto, como no stop motion de verdade, nada de esqueleto. Um lote por pose,
## entao 18 ou 60 deles custam quase as mesmas chamadas de desenho. `mostrar` e a noite de ataque; `desenhar`, o teste de velocidade.

signal pisou(onde: Vector2)                     ## o Grandao pos o pe no chao

const NOMES := ["farelo", "torrao", "casca", "poeira", "grandao"] ## por Ataque.Tipo
const DUBLE: Array[int] = [0, 1, 0, 0, 1]       ## quem faz o papel se a arte do bicho nao estiver no jogo
const TAMANHO: Array[float] = [1.0, 1.0, 1.2, 0.75, 1.9] ## do duble
const PASSADA: Array[float] = [0.092, 0.092, 0.275, 1.0, 0.1375] ## metros em cada pose: assim o pe nao escorrega, na agua ou correndo
const ANDAR := 6                                ## poses do Farelo e do Torrao, os dois do teste de velocidade
const CAIR := 4
const QUEDA: Array[int] = [CAIR, CAIR, 5, 5, 8] ## poses caindo
const FOLGA: Array[float] = [0.85, 1.15, 0.85, 0.8, 1.9] ## metros que cada um passa longe da pessoa
const DESVIA := 4.5                             ## metros por segundo saindo da frente dela
const VOA := 1.1                                ## altura do duble da Poeira. A de verdade ja vem voando

## Pose de cada doze avos de segundo do golpe. A primeira e a da pancada, no instante em que a regra bate.
const GOLPE := {1: [1, 1, 1, 2, 2, 2, 2, 0, 0, 0, 0, 0], 2: [1, 1, 1, 2, 2, 2, 2, 0, 0, 0, 0, 0], 4: [3, 3, 4, 4, 5, 5, 0, 0, 1, 1, 2, 2]}
const PULO := [0.0, 0.17, 0.31, 0.34, 0.22, 0.05] ## fugindo da lanterna, em metros
const SUSTO := 4                                ## poses do pulo no lugar, antes de correr
const ABRE := 8                                 ## poses da casca abrindo
const RI := 12


## O que a tela lembra de cada um entre uma pose e outra.
class Vivo:
	var pose := ""
	var onde := Vector2.INF                     ## onde estava na ultima pose
	var fase := 0.0                             ## poses ja andadas
	var alto := 0.0
	var tomba := 0.0
	var estica := Vector3.ONE
	var desvio := Vector2.ZERO
	var lado := 0.0                             ## por que lado passa da pessoa
	var truque := &""                           ## susto, abre, riu ou nasce
	var desde := 0
	var preso := Vector2.INF                    ## fica aqui enquanto o truque dura
	var lugar := Transform3D.IDENTITY           ## como foi desenhado por ultimo


var em_passos := false                          ## no teste de velocidade: a posicao tambem anda em 12 por segundo
var vivos: Array[Vivo] = []
var _lotes: Dictionary[int, Lotes] = {}         ## qual arte -> os lotes dela
var _chapeus: Lotes
var _cabeca := {}                               ## arte/grandao.json: pose -> onde o chapeu encaixa
var _carga := {}                                ## arte/poeira.json: pose -> onde vai o que ela leva
var _n := 0
var _bateu := true


## `quais`: os tipos que esta cena usa. Tudo carrega aqui, nada no meio do jogo. O teste de velocidade so diz quantos, e usa os dois primeiros.
func montar(_quantos := 0, quais: Array = [0, 1]) -> void:
	for t: int in quais:
		var a := _arte(t)
		if _lotes.has(a):
			continue
		var l := Lotes.new()
		l.malhas = Materiais.malhas("res://arte/%s.glb" % NOMES[a])
		l.material = Materiais.seca_marcada()
		l.vivo = 1.0
		add_child(l)
		_lotes[a] = l
	if _lotes.has(Ataque.Tipo.GRANDAO):
		_chapeus = Lotes.new()                  # pano e palha: a massa seca racharia
		_chapeus.malhas = _lotes[Ataque.Tipo.GRANDAO].malhas
		_chapeus.material = Materiais.marcada()
		add_child(_chapeus)
		_cabeca = _ler("grandao")
	if _lotes.has(Ataque.Tipo.POEIRA):
		_carga = _ler("poeira")
	Compasso.bateu.connect(func(n: int) -> void: _n = n; _bateu = true)


static func _arte(t: int) -> int:
	return t if ResourceLoader.exists("res://arte/%s.glb" % NOMES[t]) else DUBLE[t]


static func _ler(nome: String) -> Dictionary:
	var c := "res://arte/%s.json" % nome
	var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(c)) if FileAccess.file_exists(c) else null
	return d if d is Dictionary else {}


# ------------------------------------------------------------------ a noite
## Outra noite, ou outro instante dela: esquece as poses.
func esquecer() -> void:
	vivos.clear()
	_bateu = true
	for a in _lotes:
		_lotes[a].comecar()
		_lotes[a].terminar()
	if _chapeus != null:
		_chapeus.comecar()
		_chapeus.terminar()


## So le o ataque. `f` diz quanto do passo de regra ja passou, para o movimento sair liso. `gente` e onde a pessoa esta: eles passam em volta.
func mostrar(a: Ataque, f: float, delta: float, gente := Vector2.INF) -> void:
	while vivos.size() < a.pos.size():
		vivos.append(Vivo.new())
	for l in _lotes:
		_lotes[l].comecar()
	if _chapeus != null:
		_chapeus.comecar()
	for i in a.pos.size():
		var e := a.estado[i]
		var t := a.tipo[i]
		var monte := t == Ataque.Tipo.GRANDAO and a.vida[i] <= 0 # o Grandao caido fica ali ate de manha
		if e == Ataque.Estado.ESPERANDO or (e == Ataque.Estado.FORA and not monte):
			continue
		var v := vivos[i]
		var p := a.antes[i].lerp(a.pos[i], f)
		if _bateu or v.pose == "":
			_posar(a, i, v, p)
		if v.preso != Vector2.INF:
			v.desvio = v.preso - p
		else:
			v.desvio = v.desvio.move_toward(_em_volta(a, i, v, p, gente), DESVIA * delta)
		p += v.desvio
		var arte := _arte_de(t)
		# tamanho um pouquinho diferente, para nao parecer copia
		var s := (0.93 + 0.14 * fposmod(i * 0.618, 1.0) if t != Ataque.Tipo.GRANDAO else 1.0) * (1.0 if arte == t else TAMANHO[t])
		var alto := v.alto + (VOA if t == Ataque.Tipo.POEIRA and arte != t and e < Ataque.Estado.CAINDO else 0.0)
		v.lugar = Transform3D(Basis(Vector3.UP, a.giro[i]) * Basis(Vector3.BACK, v.tomba) * Basis.from_scale(v.estica * s), Vector3(p.x, alto, p.y))
		_lotes[arte].por(v.pose, v.lugar)
		if t == Ataque.Tipo.GRANDAO and _chapeus != null:
			_chapeus.por("Grandao_chapeu_" + str(a.onda.grandao), v.lugar * _encaixe(v.pose))
	_bateu = false
	for l in _lotes:
		_lotes[l].terminar()
	if _chapeus != null:
		_chapeus.terminar()


## Uma coisa rapida por cima do que ele esta fazendo: &"susto", &"abre" (a casca), &"riu", &"nasce".
func fazer(i: int, truque: StringName) -> void:
	while vivos.size() <= i:
		vivos.append(Vivo.new())
	var v := vivos[i]
	v.truque = truque
	v.desde = _n
	v.preso = v.onde + v.desvio if truque in [&"susto", &"abre"] and v.onde != Vector2.INF else Vector2.INF
	_bateu = true


## Onde vai o que a Poeira carrega, ja no mundo.
func carga_em(i: int) -> Vector3:
	var c: Variant = (_carga.get(vivos[i].pose, {}) as Dictionary).get("carga") if i < vivos.size() else null
	return vivos[i].lugar * (Vector3(c[0], c[1], c[2]) if c is Array else Vector3(0, -0.15, 0.1))


func _arte_de(t: int) -> int:
	return t if _lotes.has(t) else DUBLE[t]


func _encaixe(pose: String) -> Transform3D:
	var d: Dictionary = _cabeca.get(pose, {})
	if d.is_empty():
		return Transform3D(Basis(), Vector3(0, 2.5, 0))
	var g: Array = d.giro
	var c: Array = d.cabeca
	return Transform3D(Basis(Quaternion(g[0], g[1], g[2], g[3]).normalized()), Vector3(c[0], c[1], c[2]))


## Escolhe a pose. So quando o compasso bate.
func _posar(a: Ataque, i: int, v: Vivo, p: Vector2) -> void:
	var t := a.tipo[i]
	var arte := _arte_de(t)
	var e := a.estado[i]
	var n := _n + i * 5                         # cada um comeca num momento
	var andou := minf(v.onde.distance_to(p), 0.6) if v.onde != Vector2.INF else 0.0
	v.onde = p
	v.alto = 0.0
	v.tomba = 0.0
	v.estica = Vector3(1.07, 0.88, 1.07) if a.molhado[i] and n / 3 % 2 == 0 else Vector3.ONE # molhada, a massa seca amolece
	var tonto := t == Ataque.Tipo.GRANDAO and a.susto[i] > a.passos
	match e:
		Ataque.Estado.CAINDO, Ataque.Estado.FORA:
			v.pose = "cair_%d" % (mini(int(a.tempo[i] * 6.0), QUEDA[arte] - 1) if e == Ataque.Estado.CAINDO else QUEDA[arte] - 1)
			v.truque = &""
			v.preso = Vector2.INF
			return
		Ataque.Estado.COMENDO, Ataque.Estado.BATENDO:
			v.pose = _golpe(a, i, arte, n)
			if arte == Ataque.Tipo.POEIRA:
				v.alto = -0.3 - 0.06 * (n / 2 % 2) # desceu para pegar
		_:
			var foge := e == Ataque.Estado.FUGINDO and a.susto[i] > a.passos
			v.pose = _passo(a, i, arte, v, andou, n)
			if foge and arte in [Ataque.Tipo.FARELO, Ataque.Tipo.CASCA] and a.casca[i] == 0:
				v.alto = PULO[n % 6]
				v.estica = Vector3(1.1, 0.8, 1.1) if n % 6 == 0 else Vector3(0.94, 1.1, 0.94)
	if tonto and arte == Ataque.Tipo.GRANDAO:
		v.pose = "cair_%d" % (1 + n / 5 % 2)    # balanca para um lado e para o outro, de olho em X
	elif tonto:
		v.tomba = 0.22 if n / 5 % 2 == 0 else -0.22
	if v.truque != &"":
		_fazer(a, i, v, arte)


func _passo(a: Ataque, i: int, arte: int, v: Vivo, andou: float, n: int) -> String:
	match arte:
		Ataque.Tipo.POEIRA:
			return ("levar_%d" if a.carga[i] else "voar_%d") % (n % 6)
		Ataque.Tipo.GRANDAO:
			var antes := int(v.fase)
			v.fase += andou / PASSADA[4]
			if int(v.fase) / 4 != antes / 4:
				pisou.emit(v.onde)
			return "andar_%d" % (int(v.fase) % 8)
		Ataque.Tipo.CASCA when a.casca[i] == 1:
			v.fase += andou / PASSADA[2]        # rola exatamente o que andou
			return "andar_%d" % (int(v.fase) % 8)
	v.fase += maxf(andou / PASSADA[0], 0.3)
	if arte == Ataque.Tipo.CASCA:
		return "nua_%d" % (int(v.fase) % 6)
	if arte == Ataque.Tipo.FARELO and a.cheio[i] and _lotes[0].malhas.has("cheio_0"):
		return "cheio_%d" % (int(v.fase) % 6)
	return "andar_%d" % (int(v.fase + i * 5) % 6)


func _golpe(a: Ataque, i: int, arte: int, n: int) -> String:
	match arte:
		Ataque.Tipo.FARELO:
			return "comer_%d" % (n / 3 % 2)
		Ataque.Tipo.POEIRA:
			return "voar_%d" % (n % 6)
		Ataque.Tipo.CASCA when a.casca[i] == 0:
			return "bater_nua_%d" % (n / 2 % 3)
	# a regra bate uma vez por segundo, aos 0,3 na cerca e aos 0,5 na maquina: a pose da pancada cai junto
	var s := fposmod(a.tempo[i] - (0.3 if a.estado[i] == Ataque.Estado.BATENDO else 0.5) + 0.02, 1.0)
	return "bater_%d" % GOLPE[arte][int(s * 12.0) % 12]


func _fazer(a: Ataque, i: int, v: Vivo, arte: int) -> void:
	var k := _n - v.desde
	match v.truque:
		&"susto" when k < SUSTO:
			v.alto = [0.12, 0.4, 0.34, 0.0][k]
			v.estica = [Vector3(0.86, 1.25, 0.86), Vector3(0.9, 1.18, 0.9), Vector3.ONE, Vector3(1.18, 0.74, 1.18)][k]
			return
		&"abre" when k < ABRE:
			if arte == Ataque.Tipo.CASCA:
				v.pose = "quebra_%d" % (k / 2)
			return
		&"riu" when k < RI:
			v.alto = 0.1 if k / 2 % 2 == 0 else 0.0
			v.tomba = 0.17 if k / 2 % 2 == 0 else -0.17
			if arte == Ataque.Tipo.FARELO:
				v.pose = "comer_%d" % (k % 2)
			return
		&"nasce" when k < 5:
			v.estica = Vector3.ONE * [0.35, 0.8, 1.25, 0.92, 1.05][k]
			v.alto = [0.5, 0.7, 0.4, 0.1, 0.0][k]
			return
	v.truque = &""
	v.preso = Vector2.INF


## Quanto sair do caminho para nao esbarrar na pessoa: contorna pelo lado em que ja estava. So na tela, a regra nem sabe dela.
func _em_volta(a: Ataque, i: int, v: Vivo, p: Vector2, gente: Vector2) -> Vector2:
	var e := a.estado[i]
	var d := p - gente
	var raio := FOLGA[a.tipo[i]]
	if gente == Vector2.INF or e >= Ataque.Estado.CAINDO or d.length_squared() >= raio * raio:
		v.lado = 0.0
		return Vector2.ZERO
	var reto := Vector2(sin(a.giro[i]), cos(a.giro[i]))
	var de_lado := Vector2(reto.y, -reto.x)
	if e in [Ataque.Estado.COMENDO, Ataque.Estado.BATENDO]: # parado: so chega um pouco para la
		return (d.normalized() if d.length() > 0.05 else de_lado) * (raio - d.length()) * 0.5
	var ao_lado := d.dot(de_lado)
	if v.lado == 0.0:
		v.lado = 1.0 if ao_lado >= 0.0 else -1.0
	var frente := d.dot(reto)
	return de_lado * (v.lado * sqrt(maxf(raio * raio - frente * frente, 0.0)) - ao_lado)


# ------------------------------------------------------------------ o teste de velocidade
## So le o enxame.
func desenhar(enxame: Enxame, f: float) -> void:
	for t: int in [0, 1]:
		_lotes[t].comecar()
	for i in enxame.pos.size():
		if enxame.estado[i] == Enxame.Estado.FORA:
			continue
		var p := enxame.antes[i].lerp(enxame.pos[i], f)
		if em_passos:
			p = enxame.pos[i].snapped(Vector2(0.09, 0.09))
		var s := 0.93 + 0.14 * fposmod(i * 0.618, 1.0)
		_lotes[enxame.tipo[i]].por(_pose_no_enxame(enxame, i), Transform3D(Basis(Vector3.UP, enxame.giro[i]).scaled(Vector3(s, s, s)), Vector3(p.x, 0, p.y)))
	for t: int in [0, 1]:
		_lotes[t].terminar()


func _pose_no_enxame(enxame: Enxame, i: int) -> String:
	var t := enxame.tipo[i]
	var n := _n + i * 5
	match enxame.estado[i]:
		Enxame.Estado.COMENDO:
			return "comer_%d" % (n / 3 % 2) if t == 0 else "bater_%d" % (n / 3 % 3)
		Enxame.Estado.CAINDO:
			return "cair_%d" % mini(int(enxame.tempo[i] * 6.0), CAIR - 1)
	return "andar_%d" % (n / (1 if t == 0 else 2) % ANDAR)
