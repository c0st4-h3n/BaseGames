class_name VizinhoServico
extends RefCounted
## O Mestre Joao trabalhando: vai a pe ate a arvore, a pedra ou a casa da vez, para a um golpe de distancia e bate.
## Quem diz onde e `mundo.empreitada`; aqui so se ve. A `VilaViva` e o `VizinhoRoteiro` chamam.
##
## comecar(sorte)   a fila de poses de uma rodada: ir, bater umas vezes, descansar um pouco
## bateu()          a cada pose dele: a ferramenta encostou agora? som e `vv.joao_golpe`
## batendo()        onde ele bate agora, em metros. `Vector2.INF` se nao esta batendo

const QUEM := Empreitada.QUEM
const OUVE := 17.0                              ## metros em que o martelo dele ainda se escuta
const BANCADA := 0.5                            ## dele ate o tijolo que esta assentando
const DA_CASA: Array[Vector2] = [Vector2(1.05, 2.2), Vector2(1.9, 1.5), Vector2(0.1, 2.75), Vector2(-1.7, 2.7)] ## de lado e a frente do meio dela, na ordem em que fica melhor

var rot: VizinhoRoteiro
var vv: VilaViva
var _alvo := Vector2.INF
var _lugar := Vector2.INF                       ## onde ele fica para bater
var _grande := false                            ## o da vez e arvore ou pedra grande: vale comemorar
var _com := &""                                 ## machado, picareta ou, na casa, martelo


func montar(roteiro: VizinhoRoteiro) -> void:
	rot = roteiro
	vv = roteiro.vv


func parar() -> void:
	_alvo = Vector2.INF
	_lugar = Vector2.INF
	_com = &""


func batendo() -> Vector2:
	if _com == &"" or not vv.tem(QUEM) or vv.sei[QUEM].dentro:
		return Vector2.INF
	var v := vv.corpo(QUEM)
	if _com == &"martelo":
		return v.lugar() + v.frente() * BANCADA if v.fazendo() == &"trabalhar" else Vector2.INF
	return _alvo if v.fazendo() in Vizinho.GOLPES else Vector2.INF


func bateu() -> void:
	var v := vv.corpo(QUEM)
	if not v.bateu():
		return
	var onde := batendo()
	if onde != Vector2.INF:
		vv.joao_golpe.emit(onde)
	var d := v.lugar().distance_to(vv.heroi) if vv.heroi != Vector2.INF else INF
	if d < OUVE:                                # em casa, assentando os tijolos dele, bate mais de leve
		Som.tocar("martelo_joao" if _com in [&"", &"martelo"] else String(_com), (-3.0 if onde != Vector2.INF else -9.0) - d * 1.1)


## A arvore caiu, ou foi ele ou foi a pessoa: solta a ferramenta no ombro, comemora e depois procura outra.
func caiu(onde: Vector2) -> void:
	if _alvo != onde or _alvo == Vector2.INF or not vv.tem(QUEM) or vv.sei[QUEM].dentro or vv.sei[QUEM].conversa:
		return
	var s := vv.sei[QUEM]
	s.chave = ""
	s.parte_em = vv.batidas()
	if not _grande or vv.corpo(QUEM).lugar().distance_to(onde) > 2.2:
		vv.corpo(QUEM).mandar([{faz = &"ficar", nome = &"parado", poses = 4}] as Array[Dictionary])
		return                                  # nem tinha chegado, ou era so uma moita: segue para a proxima
	vv.corpo(QUEM).mandar([{faz = &"ficar", nome = &"parado", poses = 7}, {faz = &"clipe", nome = &"comemorar"}, {faz = &"ficar", nome = &"parado", poses = 14}] as Array[Dictionary])
	vv.balao(QUEM, &"brilho", 26)
	s.parte_em = vv.batidas() + 34


## A pessoa chegou perto: vira para ela, acena e volta ao que fazia.
func cumprimentar(g: float) -> void:
	var v := vv.corpo(QUEM)
	var volta := v.giro
	if not v.fila.is_empty() and v.fila[0].faz == &"ficar":
		v.fila[0].t = -1
	var oi: Array[Dictionary] = [{faz = &"virar", giro = g}, {faz = &"clipe", nome = &"acenar"}, {faz = &"ficar", nome = &"parado", poses = 10}, {faz = &"virar", giro = volta}]
	for i in oi.size():
		v.fila.insert(i, oi[i])


# ------------------------------------------------------------------ a rodada
func comecar(sorte: RandomNumberGenerator) -> Array[Dictionary]:
	var a := rot.mundo.empreitada.agora()
	if a.is_empty() or a.alvo == Vector2.INF:
		parar()
		return rot._trabalhar(QUEM, sorte)
	if a.tipo == &"casa":
		return _na_casa(a.id, a.alvo, sorte)
	return _no_que_cai(rot.mundo.objetos.lista[a.chave], sorte)


func _no_que_cai(o: Dictionary, sorte: RandomNumberGenerator) -> Array[Dictionary]:
	var v := vv.corpo(QUEM)
	var r: Array[Dictionary] = []
	_com = StringName(str(o.com))
	_grande = o.grande
	v.segurar(vv.malha(String(_com).capitalize()), _com)
	if _alvo != o.onde or _lugar == Vector2.INF or v.lugar().distance_to(_lugar) > 0.25:
		_alvo = o.onde
		_lugar = onde_bater(o)
		if _lugar == Vector2.INF:               # todo cercado: olha de onde der, e assobia
			var p := vv.caminhos.perto_de(o.onde, 0.26, 7)
			r = rot._ir(QUEM, p)
			r.append({faz = &"virar", giro = _rumo(v.lugar() if p == Vector2.INF else p)})
			r.append_array(_assobio())
			r.append({faz = &"ficar", nome = &"parado", poses = 80})
			return r
		rot._reserva[QUEM] = _lugar
		r = rot._ir(QUEM, _lugar)
	r.append({faz = &"virar", giro = _rumo(_lugar)})
	r.append({faz = &"ficar", nome = _com, poses = 9 * (4 + sorte.randi() % 4)})
	match vv.sei[QUEM].vez % 4:
		1: r.append_array(_assobio())
		2:                                      # passa a mao na testa
			r.append(rot._balao(QUEM, &"gota", 20))
			r.append({faz = &"ficar", nome = &"parado", poses = 22})
		3: r.append({faz = &"ficar", nome = &"parado", poses = 16})
	return r


func _na_casa(id: String, meio: Vector2, sorte: RandomNumberGenerator) -> Array[Dictionary]:
	var v := vv.corpo(QUEM)
	var r: Array[Dictionary] = []
	v.segurar(null)
	_com = &"martelo"
	if _alvo != meio or _lugar == Vector2.INF or v.lugar().distance_to(_lugar) > 0.25:
		_alvo = meio
		_lugar = Vector2.INF
		var nota := INF
		for x in DA_CASA:
			var p := rot._calcada(id, x.x, x.y)
			var n := _escondido(p) + (0.0 if vv.caminhos.livre(p, 0.2) else 5.0) + (0.0 if x == DA_CASA[0] else 0.5)
			if n < nota:
				nota = n
				_lugar = p
		rot._reserva[QUEM] = _lugar
		r = rot._ir(QUEM, _lugar)
	r.append({faz = &"virar", giro = wrapf(rot.frente_da_casa(id) - 0.35, -PI, PI)})
	r.append({faz = &"ficar", nome = &"trabalhar", poses = 130 + sorte.randi() % 60})
	if vv.sei[QUEM].vez % 2 == 1:
		r.append_array(_assobio())
	else:                                       # vira e confere se esta reto
		r.append({faz = &"virar", giro = _rumo(_lugar)})
		r.append({faz = &"ficar", nome = &"parado", poses = 24})
	return r


func _assobio() -> Array[Dictionary]:
	return [{faz = &"chamar", f = func() -> void:
		vv.balao(QUEM, &"nota", 40)
		var d := vv.corpo(QUEM).lugar().distance_to(vv.heroi) if vv.heroi != Vector2.INF else INF
		if d < OUVE:
			Som.tocar("assobio_joao", -6.0 - d)}, {faz = &"ficar", nome = &"parado", poses = 40}] as Array[Dictionary]


func _rumo(de: Vector2) -> float:
	return atan2(_alvo.x - de.x, _alvo.y - de.y)


# ------------------------------------------------------------------ de onde ele bate
## O ponto em volta da coisa em que o fio chega nela, ele aparece de lado para a camera e da para ir a pe. `Vector2.INF` se nenhum serve.
func onde_bater(o: Dictionary) -> Vector2:
	var de := vv.corpo(QUEM).lugar()
	var pontos: Array[Vector3] = []             # x, y e a nota
	for folga: float in [0.24, 0.12]:
		for k in 20:
			var d := Vector2.from_angle(k * TAU / 20.0)
			var p: Vector2 = o.onde + d * (_casca(o, d) + VizinhoGolpe.alcance(_com) - 0.05)
			if not vv.caminhos.livre(p, folga):
				continue
			pontos.append(Vector3(p.x, p.y, absf(d.y - 0.15) * 2.2 + de.distance_to(p) * 0.03 + _escondido(p)))
		if not pontos.is_empty():
			break
	pontos.sort_custom(func(a: Vector3, b: Vector3) -> bool: return a.z < b.z)
	for x in pontos.slice(0, 8):
		if not vv.caminhos.rota(de, Vector2(x.x, x.y)).is_empty():
			return Vector2(x.x, x.y)
	return Vector2(pontos[0].x, pontos[0].y) if not pontos.is_empty() else Vector2.INF


## Quanto a camera deixa de ver de quem para aqui: casa ou copa na frente.
func _escondido(p: Vector2) -> float:
	return vv.vista.copas(p) + (1.6 if vv.vista.atras(p) else 0.0)


## Do meio da coisa ate a casca dela, para este lado.
static func _casca(o: Dictionary, d: Vector2) -> float:
	var r := 0.16
	for b: Dictionary in o.barras:
		var c: Vector2 = b.centro - o.onde
		if c.length() > 0.6:
			continue
		var l := d.rotated(b.giro)
		var ate := minf(b.meia.x / maxf(absf(l.x), 0.001), b.meia.y / maxf(absf(l.y), 0.001))
		r = maxf(r, ate + c.dot(d))
	return r
