class_name VizinhoFamilia
extends RefCounted
## Os parentes na vila. Cada um e "vaca:0": a dona da casa e a ordem em que chegou. Aqui se decide o que ele faz olhando o que ela faz:
## trabalha no posto dele, vai atras dela no passeio, brinca na praca, janta na rodinha, corre para casa quando os secos vem.
## O corpo e o mesmo `Vizinho`, menor; os caminhos e os pedacos de fila sao do `VizinhoRoteiro`.

const CABECA := [[0.65, 1.25], [0.8, 1.1], [0.95, 1.0]] ## tamanho do corpo -> quanto a cabeca e maior que a conta
const TURNO := 420                              ## poses entre trabalhar e brincar
const FOLGA := [8, 4, 2]                        ## um turno em cada tantos e de brincar: o menor brinca metade do tempo
## Em volta da mesa dos grandes, onde da para ver: a rodinha dos pequenos. Os tres de uma familia comecam no mesmo canto.
const RODINHA: Array[Vector2] = [Vector2(-3.35, 1.10), Vector2(-3.05, 2.10), Vector2(-2.15, 2.65), Vector2(3.35, 1.10), Vector2(3.05, 2.10), Vector2(2.15, 2.65),
	Vector2(-1.25, 3.0), Vector2(-0.4, 3.2), Vector2(0.45, 3.2), Vector2(1.3, 3.0), Vector2(-3.95, 1.75), Vector2(3.95, 1.75), Vector2(-3.4, 3.05), Vector2(3.4, 3.05)]
const JOGOS: Array[StringName] = [&"corre", &"corre", &"pula", &"toco", &"amarelinha", &"amarelinha", &"flor", &"prosa"]
## A brincadeira de que cada um mais gosta, pelo que ele diz (dados/falas/parentes.json)
const MANIA := {"vaca:0": &"prosa", "vaca:1": &"corre", "vaca:2": &"flor", "galinha:0": &"toco", "galinha:1": &"pula", "galinha:2": &"corre", "ovelha:0": &"prosa"}

var rot: VizinhoRoteiro
var vv: VilaViva
var _pega: Dictionary[String, Array] = {}       ## dona -> [quem corre, os pontos, ate que batida]


func montar(roteiro: VizinhoRoteiro) -> void:
	rot = roteiro
	vv = roteiro.vv


static func e_parente(id: String) -> bool:
	return id.contains(":")


static func ordem(id: String) -> int:
	return int(id.get_slice(":", 1))


## O que o `Vizinho` precisa para montar este parente.
static func corpo_de(dona: String, p: Dictionary) -> Dictionary:
	var t: float = float(p.altura) / float(Vizinho.ficha_de(dona).altura)
	var c: float = CABECA[-1][1]
	for i in CABECA.size() - 1:
		if t < CABECA[i + 1][0]:
			c = lerpf(CABECA[i][1], CABECA[i + 1][1], clampf(inverse_lerp(CABECA[i][0], CABECA[i + 1][0], t), 0.0, 1.0))
			break
	return {tamanho = t, cabeca = c, cor = p.cor}


## Quanto a voz da familia sobe para este tamanho.
static func voz(tamanho: float) -> float:
	return lerpf(1.34, 1.08, clampf(inverse_lerp(0.62, 0.95, tamanho), 0.0, 1.0))


# ------------------------------------------------------------------ o que faz agora
func agora(id: String) -> Dictionary:
	var mae := VizinhoRoteiro.dona(id)
	var o := rot.agora(mae)
	var v := rot.mundo.vila
	if o.lugar == &"dentro" or o.fazendo in [&"janela", &"cafe"]:
		return {lugar = &"dentro", fazendo = &"dormir"}
	if v.ataque_em == 0 and o.fazendo in [&"guardar", &"reforcar"]:
		return {lugar = &"casa", fazendo = &"assustar"}
	if not v.festa.is_empty():
		return {lugar = &"praca", fazendo = &"dancar"}
	match o.lugar:
		&"trabalho":
			return {lugar = &"trabalho", fazendo = &"brincar" if _de_folga(id) else &"trabalhar", alvo = o.alvo}
		&"mesa":
			return {lugar = &"mesa", fazendo = &"jantar"}
		&"passeio":
			var ate: Vector2 = vv.sei[mae].fim if vv.sei.has(mae) and vv.sei[mae].fim != Vector2.INF else Vector2.ZERO
			return {lugar = &"passeio", fazendo = &"seguir", com = mae, alvo = Vector2i((ate * 1.5).round())}
		&"praca":
			return {lugar = &"praca", fazendo = &"brincar"}
	return {lugar = &"casa", fazendo = &"brincar"}


func _de_folga(id: String) -> bool:
	var i := ordem(id)
	return absi(hash([id, vv.batidas() / TURNO])) % int(FOLGA[mini(i, FOLGA.size() - 1)]) == 0


func comecar(id: String, o: Dictionary, sorte: RandomNumberGenerator) -> Array[Dictionary]:
	match o.fazendo:
		&"trabalhar":
			var t := rot.trabalho_de(id)
			if not t.is_empty():
				return rot.trabalhar_la(id, t, ordem(id) + 1, sorte)
		&"jantar": return _jantar(id, sorte)
		&"dancar": return _dancar(id, sorte)
		&"seguir": return _seguir(id, o.com, sorte)
		&"assustar": return _assustar(id)
	var centro := rot.praca()
	match o.lugar:
		&"casa": centro = rot._calcada(id, 0.0, 2.9)
		&"trabalho": centro = Obras.meio(rot.mundo.obras.em(o.alvo)) + Vector2(0, 2.4)
	return _brincar(id, centro, 2.0 if o.lugar == &"praca" else 0.3, sorte)


# ------------------------------------------------------------------ brincadeiras
func _brincar(id: String, centro: Vector2, de: float, sorte: RandomNumberGenerator) -> Array[Dictionary]:
	var jogo: StringName = MANIA[id] if MANIA.has(id) and sorte.randf() < 0.4 else JOGOS[sorte.randi() % JOGOS.size()]
	var mae := VizinhoRoteiro.dona(id)
	if _pega.has(mae) and _pega[mae][0] != id and vv.batidas() < _pega[mae][2] and sorte.randf() < 0.75:
		jogo = &"corre"                         # tem irmao correndo: vai atras
	var r: Array[Dictionary] = []
	match jogo:
		&"corre": r = _correr(id, mae, centro, de, sorte)
		&"amarelinha": r = _amarelinha(id, centro)
		&"toco": r = _no_toco(id, centro, de, sorte)
		&"flor": r = _na_flor(id, centro, sorte)
		&"prosa": r = _de_prosa(id, mae, centro, de, sorte)
	return r if not r.is_empty() else _pular(id, centro, de, sorte)


## Pega-pega: um corre em volta, e o irmao que comecar depois passa pelos mesmos pontos.
func _correr(id: String, mae: String, centro: Vector2, de: float, sorte: RandomNumberGenerator) -> Array[Dictionary]:
	var r: Array[Dictionary] = []
	var pontos: Array[Vector2] = []
	var atras: bool = _pega.has(mae) and _pega[mae][0] != id and vv.batidas() < _pega[mae][2]
	if atras:
		pontos.assign(_pega[mae][1])
	else:
		var a := sorte.randf() * TAU
		var sentido := 1.0 if sorte.randf() < 0.5 else -1.0
		for i in 5:
			var p := vv.caminhos.perto_de(centro + Vector2.from_angle(a + sentido * i * 1.3) * (de + 1.5 + 0.5 * (i % 2)), 0.24, 2)
			if p != Vector2.INF and vv.vista.a_vista(p):
				pontos.append(p)
		if pontos.size() < 3:
			return r
		_pega[mae] = [id, pontos, vv.batidas() + 90]
		rot._reserva[id] = pontos[-1]
	r.append({faz = &"chamar", f = func() -> void: vv.corpo(id).pressa = true})
	r.append(rot._balao(id, &"exclama" if atras else &"brilho", 24))
	r.append_array(rot._ir(id, pontos[0]))
	var onde := pontos[0]
	for p in pontos.slice(1):
		var trecho := vv.caminhos.rota(onde, p)
		if not trecho.is_empty():               # sem caminho ate la: pula este ponto
			r.append_array(trecho)
			onde = p
	if atras:                                   # nao para em cima do irmao
		var fim := rot._ao_lado(onde, 0.75)
		if fim != Vector2.INF:
			r.append_array(vv.caminhos.rota(onde, fim))
	r = VizinhoRoteiro._emendar(r)
	r.append({faz = &"chamar", f = func() -> void: vv.corpo(id).pressa = false})
	r.append({faz = &"virar", giro = sorte.randf_range(-0.5, 0.5)})
	r.append({faz = &"clipe", nome = &"comemorar", vezes = 1 + sorte.randi() % 2})
	r.append({faz = &"ficar", nome = &"parado", poses = 20 + sorte.randi() % 30})
	return r


## Tres pulinhos para la, meia volta, tres para ca.
func _amarelinha(id: String, centro: Vector2) -> Array[Dictionary]:
	var r: Array[Dictionary] = []
	for o in rot.mundo.obras.todas("amarelinha"):
		var c := Obras.meio(o)
		var nome := "amarelinha %s" % o.q
		if c.distance_to(centro) > 9.0 or rot._ocupa.get(nome, id) != id:
			continue
		var f := Vector2(0, 1).rotated(int(o.giro) * PI / 2)
		var espera := c + f * 0.85
		if not vv.caminhos.livre(espera, 0.2):
			f = -f
			espera = c + f * 0.85
			if not vv.caminhos.livre(espera, 0.2):
				continue
		rot._ocupa[nome] = id
		r = rot._ir(id, espera)
		var g := atan2(-f.x, -f.y)
		r.append({faz = &"virar", giro = g})
		for volta in 2:
			for k: float in [0.36, 0.02, -0.34, -0.80]:
				r.append({faz = &"pular", p = c + f * (k if volta == 0 else -k - 0.08), giro = g if volta == 0 else wrapf(g + PI, -PI, PI), alto = 0.0, ar = 2, por_cima = 0.05})
			r.append({faz = &"virar", giro = wrapf(g + PI * (1 - volta), -PI, PI)})
		r.append(rot._balao(id, &"brilho", 24))
		r.append({faz = &"clipe", nome = &"comemorar"})
		r.append({faz = &"chamar", f = func() -> void: rot._ocupa.erase(nome)})
		r.append({faz = &"ficar", nome = &"parado", poses = 24})
		return r
	return r


func _toco(id: String, p: Vector2, giro: float) -> Dictionary:
	return {nome = "toco " + id, p = p, alto = 0.25 * vv.corpo(id).tamanho, giro = giro, tipo = "toco", toco = true}


## Senta num tronco de verdade, se ha um; senao no toquinho que trouxe.
func _no_toco(id: String, centro: Vector2, de: float, sorte: RandomNumberGenerator) -> Array[Dictionary]:
	var v := vv.corpo(id)
	var a := rot._assento(id, centro, 5.0, ["banco_tronco", "banco", "balanco"])
	if a.is_empty():
		var p := _onde_brincar(id, centro, de, de + 2.4, sorte)
		if not vv.caminhos.livre(p, 0.3):
			return []
		a = _toco(id, p, sorte.randf_range(-0.7, 0.7))
	rot._ocupa[a.nome] = id
	var r := rot._ate_assento(id, a)
	r.append(rot._balao(id, [&"nota", &"brilho", &"coracao"][sorte.randi() % 3], 30))
	r.append({faz = &"ficar", nome = &"sentar", poses = 60 + sorte.randi() % 50})
	r.append({faz = &"ficar", nome = &"sentar", cima = &"palma" if sorte.randf() < 0.5 else &"rir", poses = 36})
	r.append({faz = &"ficar", nome = &"sentar", poses = 50 + sorte.randi() % 50})
	r.append({faz = &"chamar", f = func() -> void:
		if not v.livre():
			rot._ocupa.erase(a.nome)})
	return r


func _na_flor(id: String, centro: Vector2, sorte: RandomNumberGenerator) -> Array[Dictionary]:
	var f := rot._flor(id, centro, 6.0, sorte)
	if f.is_empty():
		return []
	rot._reserva[id] = f[0]
	var r := rot._ir(id, f[0])
	var d: Vector2 = f[1] - f[0]
	r.append({faz = &"virar", giro = atan2(d.x, d.y)})
	r.append({faz = &"chamar", f = vv.corpo(id).olhar.bind(f[1], 0.1)})
	r.append({faz = &"ficar", nome = &"parado", poses = 24})
	r.append(rot._balao(id, &"coracao", 26))
	r.append({faz = &"clipe", nome = &"comemorar"})
	r.append({faz = &"ficar", nome = &"parado", poses = 20 + sorte.randi() % 30})
	return r


## Vai puxar conversa com quem estiver mais perto: um irmao, a dona da casa ou um vizinho.
func _de_prosa(id: String, mae: String, centro: Vector2, de: float, sorte: RandomNumberGenerator) -> Array[Dictionary]:
	var com := ""
	var perto := 5.0
	for x in vv.todos():
		var s := vv.sei[x]
		if x == id or s.dentro or s.janela or s.conversa or vv.corpo(x).andando() or rot.no_oficio(x):
			continue
		var d := vv.corpo(x).lugar().distance_to(centro) - (1.5 if x == mae else 0.0)
		if d < perto:
			perto = d
			com = x
	if com == "":
		return []
	var c := vv.corpo(com)
	var p := rot._ao_lado(c.lugar(), c.raio() + vv.corpo(id).raio() + 0.4)
	if p == Vector2.INF or p.distance_to(c.lugar()) > 1.6:
		return []
	rot._reserva[id] = p
	var r := rot._ir(id, p)
	var d := c.lugar() - p
	r.append({faz = &"virar", giro = atan2(d.x, d.y + 0.35)})
	r.append({faz = &"chamar", f = vv.corpo(id).olhar.bind(c.lugar(), c.altura() * 0.75)})
	r.append(rot._balao(id, &"fala", 30))
	r.append({faz = &"ficar", nome = &"conversar", poses = 46})
	r.append({faz = &"chamar", f = func() -> void:
		if vv.tem(com):
			c.responder(&"sim" if sorte.randf() < 0.8 else &"nao")})
	r.append({faz = &"ficar", nome = &"parado", poses = 26 + sorte.randi() % 30})
	return r


## Uma vaga em que da para ver o pequeno. Se tudo em volta esconde, qualquer uma.
func _onde_brincar(id: String, centro: Vector2, de: float, ate: float, sorte: RandomNumberGenerator) -> Vector2:
	var p := Vector2.INF
	for i in 6:
		p = rot._vaga(id, centro, de, ate + i * 0.25, sorte)
		if vv.vista.a_vista(p):
			return p
	return p


func _pular(id: String, centro: Vector2, de: float, sorte: RandomNumberGenerator) -> Array[Dictionary]:
	var p := _onde_brincar(id, centro, de, de + 2.2, sorte)
	rot._reserva[id] = p
	var r := rot._ir(id, p)
	for i in 2 + sorte.randi() % 3:
		r.append({faz = &"pular", p = p, giro = sorte.randf_range(-0.6, 0.6), alto = 0.0, volta = TAU if i == 1 and sorte.randf() < 0.5 else 0.0, ar = 4 if i == 1 else 3})
	r.append({faz = &"clipe", nome = &"dancar" if sorte.randf() < 0.4 else &"comemorar"})
	r.append({faz = &"ficar", nome = &"parado", poses = 26 + sorte.randi() % 40})
	return r


# ------------------------------------------------------------------ junto da mae
## Um lugar livre em volta de quem esta no `centro` em que ele, que e pequeno, nao encosta em ninguem nem fica escondido.
## Lugar apertado (ponte, beirada): vai um pouco mais longe.
func _perto(id: String, centro: Vector2, de: float, comeca: float, com := "") -> Vector2:
	var melhor := Vector2.INF
	var nota := INF
	var meu := vv.corpo(id).raio()
	for anel in 5:
		var longe := de + anel * 0.45
		for k in 14:
			var p := centro + Vector2.from_angle(comeca + k * TAU / 14.0) * longe
			if not vv.caminhos.livre(p, 0.22):
				continue
			var n := anel * 0.5 + k * 0.05 + vv.corpo(id).lugar().distance_to(p) * 0.1 + (0.0 if vv.vista.a_vista(p) else 3.0)
			if com != "" and _cobre(p - centro):
				n += 2.5
			for outro in rot._reserva:
				if outro == id or outro == com:
					continue
				var d := rot._reserva[outro] - p
				if d.length() < meu + vv.corpo(outro).raio() + 0.12:
					n += 9.0
				elif _cobre(d):
					n += 2.0
			if n < nota:
				nota = n
				melhor = p
		if nota < 2.0:
			break
	return melhor if melhor != Vector2.INF else vv.caminhos.perto_de(centro)


## Um bem na frente do outro, para a camera?
static func _cobre(d: Vector2) -> bool:
	return absf(d.x) < 0.55 and absf(d.y) < 1.3


## Perto demais, ou um bem na frente do outro para a camera?
static func _tampa(d: Vector2) -> bool:
	return d.length() < 0.78 or _cobre(d)


func _seguir(id: String, mae: String, sorte: RandomNumberGenerator) -> Array[Dictionary]:
	var i := ordem(id)
	var v := vv.corpo(id)
	var ela := vv.corpo(mae)
	var ate: Vector2 = vv.sei[mae].fim if vv.sei[mae].fim != Vector2.INF else ela.lugar()
	var r: Array[Dictionary] = []
	if vv.sei[id].vez == 0 or v.lugar().distance_to(ate) > 2.6:
		var p := _perto(id, ate, ela.raio() + v.raio() + 0.25, [0.35, 2.8, 0.9][i % 3], mae)
		rot._reserva[id] = p
		r = rot._ir(id, p)
		v.pressa = v.lugar().distance_to(p) > 2.0      # perna curta: para acompanhar, corre
		r.append({faz = &"chamar", f = func() -> void: v.pressa = false})
		var d := ate - p
		r.append({faz = &"virar", giro = clampf(atan2(d.x, d.y + 0.6), -1.3, 1.3)})
	if ela.sentado or ela.fazendo() == &"sentar":
		r.append({faz = &"ficar", nome = &"sentar", poses = 70 + sorte.randi() % 60})
	elif sorte.randf() < 0.35:
		r.append({faz = &"clipe", nome = &"comemorar"})
	r.append({faz = &"ficar", nome = &"parado", poses = 24 + sorte.randi() % 40})
	return r


## A rodinha dos pequenos: cada um no seu toquinho, do lado da mesa. Nao coube, fica por perto, comendo em pe.
func _jantar(id: String, sorte: RandomNumberGenerator) -> Array[Dictionary]:
	var v := vv.corpo(id)
	var r: Array[Dictionary] = []
	if vv.sei[id].vez == 0 or not v.sentado:
		var c := rot.praca()
		var comeca := {"galinha": 3, "vaca": 0, "ovelha": 6}.get(VizinhoRoteiro.dona(id), 0) as int + ordem(id)
		for k in RODINHA.size():
			var p: Vector2 = c + RODINHA[(comeca + k) % RODINHA.size()]
			if vv.caminhos.livre(p, 0.2) and not rot._reserva.keys().any(func(x: String) -> bool: return x != id and _tampa(rot._reserva[x] - p)):
				var a := _toco(id, p, clampf(atan2(c.x - p.x, c.y + 0.6 - p.y), -1.5, 1.5) if p.y < c.y + 2.4 else clampf((c.x - p.x) * 0.35 + 0.1, -0.7, 0.7))
				rot._reserva[id] = p
				rot._ocupa[a.nome] = id
				r = rot._ate_assento(id, a)
				break
		if r.is_empty() and not v.sentado:
			var p := _perto(id, c, 2.6, 0.6)
			rot._reserva[id] = p
			r = rot._ir(id, p)
			r.append({faz = &"ficar", nome = &"comer", poses = 80 + sorte.randi() % 40})
			return r
	match (vv.sei[id].vez + ordem(id)) % 3:
		0: r.append({faz = &"ficar", nome = &"sentar", cima = &"comer", poses = 60 + sorte.randi() % 40})
		1:
			r.append(rot._balao(id, [&"coracao", &"nota", &"brilho"][sorte.randi() % 3], 26))
			r.append({faz = &"ficar", nome = &"sentar", cima = &"rir", poses = 34})
		2: r.append({faz = &"ficar", nome = &"sentar", cima = &"conversar", poses = 40})
	return r


## Do lado de fora da roda, no mesmo compasso, com um pulo no meio.
func _dancar(id: String, sorte: RandomNumberGenerator) -> Array[Dictionary]:
	var mae := VizinhoRoteiro.dona(id)
	var r: Array[Dictionary] = []
	if vv.sei[id].vez == 0 or not rot._reserva.has(id):
		var c := rot.praca()
		var dela: Vector2 = rot._reserva.get(mae, c + Vector2(0, 2.6))
		var p := _perto(id, dela + (dela - c).normalized() * 0.4, 0.9, 0.3 + ordem(id) * 2.1)
		rot._reserva[id] = p
		r = rot._ir(id, p)
		vv.corpo(id).pressa = true
		r.append({faz = &"chamar", f = func() -> void: vv.corpo(id).pressa = false})
	r.append({faz = &"virar", giro = sorte.randf_range(-0.6, 0.6)})
	if sorte.randf() < 0.3:
		r.append(rot._balao(id, &"nota", 36))
	r.append({faz = &"ficar", nome = &"dancar", fase = rot._fase.bind(0.25 + 0.25 * ordem(id)), poses = 60 + sorte.randi() % 40})
	r.append({faz = &"pular", p = rot._reserva[id], giro = 0.0, alto = 0.0, ar = 4, volta = TAU if sorte.randf() < 0.5 else 0.0})
	return r


## Eles vem hoje: encolhe do lado da porta, olha para os lados e treme. A noite, corre para dentro.
func _assustar(id: String) -> Array[Dictionary]:
	var i := ordem(id)
	var r: Array[Dictionary] = []
	if vv.sei[id].vez == 0:
		var p := rot._calcada(id, [-0.75, -1.35, 1.35][i % 3], 1.95)
		rot._reserva[id] = p
		vv.corpo(id).pressa = true
		r = rot._ir(id, p)
		r.append({faz = &"chamar", f = func() -> void: vv.corpo(id).pressa = false})
		r.append({faz = &"virar", giro = 0.0})
	r.append(rot._balao(id, &"gota" if (vv.sei[id].vez + i) % 2 == 0 else &"exclama", 24))
	r.append({faz = &"clipe", nome = &"assustar"})
	r.append({faz = &"ficar", nome = &"parado", poses = 16 + 7 * i})
	r.append({faz = &"virar", giro = 0.7 if vv.sei[id].vez % 2 == 0 else -0.7})
	r.append({faz = &"ficar", nome = &"parado", poses = 22})
	return r


# ------------------------------------------------------------------ chegou mais um
## A obra acabou: o novo da familia sai pela porta, desce a calcada, acena para a rua e pula. Quem esta por perto comemora.
func chegar(id: String) -> void:
	var v := vv.corpo(id)
	var s := vv.sei[id]
	rot._sair(id)
	var x: float = rot._da_ficha(id, "porta").x
	var r: Array[Dictionary] = [{faz = &"ficar", nome = &"parado", poses = 6}]
	r.append_array(rot._ir(id, rot._calcada(id, x, 2.05)))
	r.append({faz = &"virar", giro = 0.0})
	r.append({faz = &"clipe", nome = &"acenar"})
	r.append({faz = &"chamar", f = func() -> void:
		vv.balao(id, &"coracao", 50)
		vv.soltar("Coracao", id, 6)})
	r.append({faz = &"pular", p = rot._calcada(id, x, 2.05), giro = 0.0, alto = 0.0, ar = 4, volta = TAU})
	r.append({faz = &"clipe", nome = &"acenar", vezes = 2})
	r.append({faz = &"ficar", nome = &"parado", poses = 30})
	s.chave = "chegou"
	s.parte_em = vv.batidas() + 170
	s.acenou = true
	s.fim = VizinhoRoteiro._onde_acaba(r, v.lugar())
	v.mandar(r)
	for outro in vv.todos():
		if outro != id and not vv.sei[outro].dentro and not vv.sei[outro].conversa and vv.corpo(outro).lugar().distance_to(s.fim) < 8.0:
			rot.festejar(outro, s.fim)


## Responde a quem tocou nele: em pe, para e vira; sentado ou no posto, so a cabeca e as maos.
func falar(id: String, para: Vector2, poses: int) -> void:
	var v := vv.corpo(id)
	var d := para - v.lugar()
	v.olhar(para, 1.1)
	v.pressa = false
	if v.sentado or v.no_lugar or v.chao > 0.1:
		v.gesto(&"conversar", maxi(1, poses / 12))
		return
	var i := 1 if not v.fila.is_empty() and v.fila[0].faz == &"pular" else 0
	if v.fila.size() > i and v.fila[i].faz == &"ficar":
		v.fila[i].t = -1
	var oi: Array[Dictionary] = [{faz = &"virar", giro = atan2(d.x, d.y + 0.4)}, {faz = &"ficar", nome = &"conversar", poses = poses}, {faz = &"ficar", nome = &"parado", poses = 16}]
	for x in oi:
		v.fila.insert(i, x)
		i += 1
