class_name TerrenoObra
extends Node3D
## Uma terra em obra, para se ver mudar de um dia para o outro: a placa na entrada, as pilhas do que ja saiu crescendo num canto,
## e os primeiros brotos verdes quando falta pouco. Tudo sai de `mundo.objetos.tirados`: nada daqui e guardado.
## A terra continua seca ate reviver. Na festa, a grama passa por cima de tudo isto (Cenario.no_da_obra).
##
## abrir(id)      o Joao comecou, ou a partida salva abriu com a obra no meio
## mudou(id)      caiu mais uma coisa la
## pilha(id)      onde fica a pilha de madeira: e para la que voam os pedacos do que o Joao tira
## quanto(id)     0 a 1: quanto da terra ja esta limpa

const PULO: Array[float] = [0.45, 1.3, 0.86, 1.07, 1.0]
const BROTA := 0.45                             ## a partir de quanto limpo aparece verde
const BROTOS := 90
const VICO := 1.5                               ## o broto e maior que o capim da fazenda: na terra clara ele precisa aparecer de longe
const VAO := 1.02                               ## metros entre uma pilha e outra
const MADEIRA := ["Seco_tronco_0", "Seco_tronco_1", "Seco_tronco_3"] ## so o que e grande: o pequeno quem leva e a pessoa

var _mundo: Mundo
var _cenario: Cenario
var _obras: Dictionary[String, Dictionary] = {}


func montar(mundo: Mundo, cenario: Cenario) -> void:
	_mundo = mundo
	_cenario = cenario
	Compasso.bateu.connect(_bateu)
	cenario.mudou_estacao.connect(func(_qual: int, _aos_poucos: bool) -> void:
		for id in _obras:
			(_obras[id].brotos as Lotes).malhas["Tufo"] = cenario.malha_agora("Tufo")
			_obras[id].brotos.trocar("Tufo", "Tufo")
			_obras[id].verde = -1
			_por(id))
	cenario.acabou_obra.connect(func(id: String, _area: Rect2) -> void: _fechar(id))
	for id in mundo.terras.em_obra:
		abrir(id)


func abrir(id: String) -> void:
	_cenario.abrir_obra(id)
	if _obras.has(id) or not _cenario.em_obra.has(id):
		return
	var o := {coisas = Lotes.new(), brotos = Lotes.new(), pilhas = [], placa = Vector2.ZERO, pulos = {}, tufos = [], verde = -1, antes = {}, velha = false,
		madeiras = [], pedras = [], secos_em = PackedVector2Array()}
	for k in _mundo.objetos.lista:
		var x := _mundo.objetos.lista[k]
		if x.seco and x.terra == id:
			o.secos_em.append(x.onde)
			if x.peca in MADEIRA:
				o.madeiras.append(k)
			elif x.com == &"picareta":
				o.pedras.append(k)
	var no := _cenario.no_da_obra(id)
	(o.coisas as Lotes).malhas = {"Pilha_madeira": Acervo.malha("Pilha_madeira"), "Pilha_pedra": Acervo.malha("Pilha_pedra"), "Placa_madeira": Acervo.malha("Placa_madeira")}
	(o.brotos as Lotes).malhas = {"Tufo": _cenario.malha_agora("Tufo")}
	(o.brotos as Lotes).sombra = false
	no.add_child(o.coisas)
	no.add_child(o.brotos)
	_obras[id] = o
	_escolher_lugares(id)
	var porta := _mundo.terras.entrada(id)
	o.tufos = _cenario.tufos_de(id).filter(func(b: Transform3D) -> bool: return Vector2(b.origin.x, b.origin.z).distance_to(porta) > 3.6)
	_barrar(id)
	_por(id)


## A terra reviveu: o que era dela vai embora com o no.
func _fechar(id: String) -> void:
	if _obras.erase(id):
		_cenario.por_sombra("obra:" + id, [])


func quanto(id: String) -> float:
	var total := _mundo.objetos.peso(id)
	return 1.0 - float(_mundo.objetos.falta_bater(id)) / total if total > 0 else 1.0


func pilha(id: String) -> Vector3:
	if not _obras.has(id):
		return Vector3.INF
	var p: Vector2 = _obras[id].pilhas[0]
	return Vector3(p.x, 0.5, p.y)


func mudou(id: String) -> void:
	if _obras.has(id):
		_obras[id].velha = true                 # dormindo caem dezenas de uma vez: a conta e uma so, na pose seguinte


# ---------------------------------------------------------------- onde fica cada coisa

## Perto da entrada, do lado que tiver mais lugar: a placa na beirada e as tres pilhas em fila, fora do caminho e longe do que ainda esta de pe.
func _escolher_lugares(id: String) -> void:
	var porta := _mundo.terras.entrada(id)
	var r := _mundo.terras.area(id)
	var meio := Vector2(r.position) + Vector2(r.size) * 0.5 - Vector2(Grade.FAZENDA) * 0.5
	var para := (meio - porta)
	para = Vector2(0, signf(para.y)) if absf(para.y) > absf(para.x) or absf(para.x) < 0.5 else Vector2(signf(para.x), 0)
	var lado := Vector2(absf(para.y), absf(para.x))
	if not Rect2(Vector2(r.position) - Vector2(Grade.FAZENDA) * 0.5, r.size).grow(-0.5).has_point(porta + para * 1.5 + lado * 1.5): # terra de canto
		lado = -lado
	var secos: PackedVector2Array = _obras[id].secos_em
	var folga := func(p: Vector2) -> float:
		var d := 9.0
		for s in secos:
			d = minf(d, s.distance_to(p))
		return -1.0 if not Rect2(Vector2(r.position) - Vector2(Grade.FAZENDA) * 0.5, r.size).grow(-1.2).has_point(p) or _cenario.dentro(p, 0.6) else minf(d, 1.5)
	var melhor := [porta + para * 2.4 + lado * 3.4, -99.0]
	for s: float in [1.0, -1.0]:
		for a in 16:
			for f in 8:
				var p: Vector2 = porta + para * (1.9 + f * 0.45) + lado * s * (2.2 + a * 0.45)
				var nota := INF
				for k in 3:
					nota = minf(nota, folga.call(p + Vector2(k * VAO * s, 0) if lado.x != 0.0 else p + Vector2(k * VAO, 0)))
				nota -= a * 0.05 + f * 0.07
				if nota > melhor[1]:
					melhor = [p, nota, s]
	var passo := Vector2(VAO * (float(melhor[2]) if melhor.size() > 2 and lado.x != 0.0 else 1.0), 0.0)
	_obras[id].pilhas = [melhor[0], melhor[0] + passo, melhor[0] + passo * 2.0]
	var placa := [porta + para * 1.1 + lado * 1.9, -99.0]
	for s: float in [1.0, -1.0]:
		for a in 5:
			for f in 3:
				var p: Vector2 = porta + para * (1.0 + f * 0.35) + lado * s * (1.7 + a * 0.35)
				var nota: float = minf(folga.call(p + para), 1.1) - a * 0.08 - f * 0.05 - (0.4 if p.distance_to(melhor[0]) < 1.4 else 0.0)
				if nota > placa[1]:
					placa = [p, nota]
	_obras[id].placa = placa[0]


func _barrar(id: String) -> void:
	var o := _obras[id]
	_cenario.barrar("Placa_madeira", o.placa, Vector2(0.36, 0.1), 0.0, Grade.NADA, id)
	_sombrear(id)


func _sombrear(id: String) -> void:
	var o := _obras[id]
	var m := [{centro = o.placa, meia = Vector2(0.3, 0.05), giro = 0.0, forca = 0.4}]
	for x: Array in _pilhas(id):
		m.append({centro = x[1], meia = Vector2(0.34, 0.26) * float(x[2]), giro = 0.0, forca = 0.45})
	_cenario.por_sombra("obra:" + id, m)


## [peca, onde, tamanho] de cada pilha agora. Crescem em degraus, um para cada coisa que sai.
func _pilhas(id: String) -> Array:
	var saiu := func(chaves: Array) -> float:
		return float(chaves.filter(func(k: Vector2i) -> bool: return _mundo.objetos.tirados.has(k)).size()) / maxf(1.0, chaves.size())
	var saida := []
	var m: float = saiu.call(_obras[id].madeiras)
	var p: float = saiu.call(_obras[id].pedras)
	if m > 0.0:
		saida.append(["Pilha_madeira", _obras[id].pilhas[0], lerpf(0.5, 1.15, minf(1.0, m * 2.0))])
	if m > 0.5:
		saida.append(["Pilha_madeira", _obras[id].pilhas[1], lerpf(0.5, 1.15, m * 2.0 - 1.0)])
	if p > 0.0:
		saida.append(["Pilha_pedra", _obras[id].pilhas[2], lerpf(0.5, 1.1, p)])
	return saida


# ---------------------------------------------------------------- por em cena

func _por(id: String) -> void:
	var o := _obras[id]
	var coisas: Lotes = o.coisas
	coisas.comecar()
	var placa: Vector2 = o.placa
	coisas.por("Placa_madeira", Transform3D(Basis(Vector3.UP, 0.12), Vector3(placa.x, Cenario.FUNDO_SECO, placa.y)))
	var mudaram := false
	for x: Array in _pilhas(id):
		var chave := str(x[1])
		if o.antes.get(chave, 0.0) != x[2]:
			if not o.antes.is_empty() or o.verde >= 0:
				o.pulos[chave] = 0
			o.antes[chave] = x[2]
			mudaram = true
		var e: float = x[2]
		var alto: float = PULO[o.pulos[chave]] if o.pulos.has(chave) else 1.0
		coisas.por(x[0], Transform3D(Basis(Vector3.UP, 0.3 if x[1] == o.pilhas[0] else -0.2) * Basis.from_scale(Vector3(e / sqrt(alto), e * alto, e / sqrt(alto))), Vector3(x[1].x, Cenario.FUNDO_SECO, x[1].y)))
	coisas.terminar()
	if mudaram:
		_sombrear(id)
	var verde := roundi(clampf((quanto(id) - BROTA) / (1.0 - BROTA), 0.0, 1.0) * mini(BROTOS, o.tufos.size()))
	if verde != o.verde:
		var brotos: Lotes = o.brotos
		brotos.comecar()
		for k in verde:
			brotos.por("Tufo", (o.tufos[k] as Transform3D).scaled_local(Vector3.ONE * VICO))
		brotos.terminar()
		o.verde = verde


func _bateu(_n: int) -> void:
	for id in _obras:
		var o := _obras[id]
		if o.pulos.is_empty() and not o.velha:
			continue
		o.velha = false
		for c: String in o.pulos.keys():
			o.pulos[c] += 1
			if o.pulos[c] >= PULO.size():
				o.pulos.erase(c)
		_por(id)
