class_name Oficina
extends Node3D
## Desenha tudo que foi construido e o que anda na esteira. Le o mundo; nao muda nada.

const PULO := [0.35, 0.8, 1.15, 0.94, 1.04, 1.0]
const GIRO_PAS := 0.34                          ## quanto as pas do moinho andam em cada pose

signal mudaram_luzes(onde: Array)               ## [lugar, alcance] de cada forno e lampiao

var mundo: Mundo
var pontos: Dictionary                          ## arte/maquinas.json: onde encaixam pas, topo e fumaca
var _cenario: Cenario
var _efeitos: Efeitos
var _paradas := Lotes.new()                     ## so refaz quando alguem constroi
var _vivas := Lotes.new()                       ## o que se mexe: pas, topo da besta, itens
var _itens := Lotes.new()
var _pulando: Dictionary[Vector2i, int] = {}
var _mira: Dictionary[Vector2i, float] = {}     ## para onde cada besta olha
var _disparo: Dictionary[Vector2i, int] = {}    ## poses que faltam com a corda frouxa
var _sujo := true
var _n := 0


func montar(de: Mundo, cenario: Cenario, efeitos: Efeitos) -> void:
	mundo = de
	_cenario = cenario
	_efeitos = efeitos
	pontos = JSON.parse_string(FileAccess.get_file_as_string("res://arte/maquinas.json"))
	var m := Materiais.malhas("res://arte/maquinas.glb")
	m.merge(Materiais.malhas("res://arte/fazenda.glb"))
	for l: Lotes in [_paradas, _vivas, _itens]:
		l.malhas = m
		add_child(l)
	_itens.sombra = false
	Compasso.bateu.connect(_bateu)
	ligar(mundo)


## Passa a mostrar esta fazenda: a de verdade ou a do replay.
func ligar(de: Mundo) -> void:
	if mundo.mudou_obra.is_connected(_mudou):
		mundo.mudou_obra.disconnect(_mudou)
	mundo = de
	mundo.mudou_obra.connect(_mudou)
	_mira.clear()
	_disparo.clear()
	refazer()


func refazer() -> void:
	_pulando.clear()
	_barrar_tudo()
	_desenhar_paradas()


func ponto(peca: String, qual: String) -> Vector3:
	var l: Variant = (pontos.get(peca, {}) as Dictionary).get(qual)
	return Vector3(l[0], l[1], l[2]) if l is Array else Vector3.ZERO


func mirar(q: Vector2i, para: Vector2) -> void:
	var d := para - Obras.meio(mundo.obras.em(q))
	_mira[q] = atan2(d.x, d.y)


func disparar(q: Vector2i) -> void:
	_disparo[q] = 4


func _mudou(q: Vector2i) -> void:
	_sujo = true
	if mundo.obras.feitas.has(q):
		_pulando[q] = 0
		for s in Obras.quadrados(q, mundo.obras.feitas[q].lado):
			_cenario.limpar_mato(s)
	_barrar_tudo()


## Maquina e enfeite barram o caminho. Esteira e cerca nao: passa por cima, para ninguem se prender.
func _barrar_tudo() -> void:
	_cenario.desbarrar_obras()
	for q in mundo.obras.feitas:
		var o := mundo.obras.feitas[q]
		if o.id in ["esteira", "cerca"] or Obras.fixa(o):
			continue
		_cenario.barrar("obra", Obras.meio(o), Vector2(o.lado) * 0.5 - Vector2(0.14, 0.14), 0.0, q)


## Quanto o chao sobe num ponto: anda por cima da esteira e pula a cerca.
func altura_em(p: Vector2) -> float:
	var o := mundo.obras.em(Grade.quadrado(p))
	if o.is_empty():
		return 0.0
	if o.id == "esteira":
		return (pontos.get("esteira", {}) as Dictionary).get("altura", 0.2)
	if o.id == "cerca" and not o.get("caida", false):
		var d := (p - Obras.meio(o)).abs()
		var deitada := mundo.obras.id_em(o.q + Vector2i.LEFT) == "cerca" or mundo.obras.id_em(o.q + Vector2i.RIGHT) == "cerca"
		var em_pe := mundo.obras.id_em(o.q + Vector2i.UP) == "cerca" or mundo.obras.id_em(o.q + Vector2i.DOWN) == "cerca"
		var ate := d.x if em_pe and not deitada else (minf(d.x, d.y) if em_pe else d.y)
		return 0.75 * (1.0 - smoothstep(0.1, 0.5, ate))
	return 0.0


func _process(_delta: float) -> void:
	if _sujo:
		_desenhar_paradas()


func _bateu(n: int) -> void:
	_n = n
	for t: String in ["reta", "esq", "dir"]:
		_paradas.trocar("Esteira_%s_0" % t, "Esteira_%s_%d" % [t, n / 2 % 3])
	for q: Vector2i in _pulando.keys():
		_pulando[q] += 1
		if _pulando[q] >= PULO.size():
			_pulando.erase(q)
		_sujo = true
	for q: Vector2i in _disparo.keys():
		_disparo[q] -= 1
		if _disparo[q] <= 0:
			_disparo.erase(q)
	_desenhar_vivas()
	if n % 7 == 0:
		_fumaca()


func _desenhar_paradas() -> void:
	_sujo = false
	var luz := []
	_paradas.comecar()
	for q in mundo.obras.feitas:
		var o := mundo.obras.feitas[q]
		if Obras.fixa(o):
			continue
		var pulo: float = PULO[_pulando[q]] if _pulando.has(q) else 1.0
		for x: Array in partes(o, mundo):
			_paradas.por(x[0], _por(o, x[1], pulo))
		if o.id == "forno" and not o.get("rachada", false):
			luz.append([_por(o, Transform3D.IDENTITY) * ponto("Forno", "fogo"), 3.2])
		elif o.id == "lampiao" and not o.get("caida", false):
			luz.append([_por(o, Transform3D.IDENTITY) * ponto("Lampiao_novo", "luz"), 5.0])
	_paradas.terminar()
	mudaram_luzes.emit(luz)


func _por(o: Dictionary, t: Transform3D, pulo := 1.0) -> Transform3D:
	var c := Obras.meio(o)
	if o.get("caida", false) and o.id != "cerca": # enfeite tombado de lado; a cerca tem a peca quebrada
		t = Transform3D(Basis(Vector3(0.4, 0, 1).normalized(), 1.4), Vector3(0.3, 0.16, 0)) * t
	return Transform3D(Basis.from_scale(Vector3(1.0, pulo, 1.0)), Vector3(c.x, 0, c.y)) * t


## As pecas paradas de uma obra: [malha, lugar]. Serve tambem para a previa ao construir.
static func partes(o: Dictionary, no_mundo: Mundo = null) -> Array:
	var rachada: bool = o.get("rachada", false)
	var giro := Transform3D(Basis(Vector3.UP, -int(o.giro) * PI / 2), Vector3.ZERO)
	match o.id:
		"moinho": return [["Moinho_rachado" if rachada else "Moinho", Transform3D.IDENTITY]]
		"forno": return [["Forno_rachado" if rachada else "Forno", Transform3D.IDENTITY]]
		"irrigador": return [["Irrigador", Transform3D.IDENTITY]]
		"besta": return [["Besta_base", Transform3D.IDENTITY]]
		"esteira":
			var de: int = no_mundo.producao.vem_de(o) if no_mundo else int(o.giro)
			if de == o.giro:
				return [["Esteira_reta_0", giro]]
			var entra := Transform3D(Basis(Vector3.UP, -de * PI / 2), Vector3.ZERO)
			return [["Esteira_dir_0" if (de + 1) % 4 == int(o.giro) else "Esteira_esq_0", entra]]
		"cerca": return _cerca(o, no_mundo)
		"catavento": return [["Catavento_base", giro]]
		"lampiao": return [["Lampiao_novo", giro]]
	return [[(o.id as String).capitalize(), giro]]


static func _cerca(o: Dictionary, no_mundo: Mundo) -> Array:
	if o.get("caida", false):
		return [["Cerca_quebrada", Transform3D.IDENTITY]]
	var r := [["Cerca_poste", Transform3D.IDENTITY]]
	var liga := 0
	for d in 4:
		if no_mundo and no_mundo.obras.id_em((o.q as Vector2i) + Obras.DIRECOES[d]) == "cerca":
			r.append(["Cerca_braco", Transform3D(Basis(Vector3.UP, -d * PI / 2), Vector3.ZERO)])
			liga += 1
	if liga == 0:                               # sozinha: dois bracos, para parecer cerca
		for d: int in [0, 2]:
			r.append(["Cerca_braco", Transform3D(Basis(Vector3.UP, -d * PI / 2), Vector3.ZERO)])
	return r


func _desenhar_vivas() -> void:
	_vivas.comecar()
	_itens.comecar()
	var alto: float = (pontos.get("esteira", {}) as Dictionary).get("altura", 0.2)
	var itens := mundo.ajustes.itens()
	var forte: bool = mundo.economia.pecas.get("virote", 0) > 0
	for q in mundo.obras.feitas:
		var o := mundo.obras.feitas[q]
		match o.id:
			"moinho":
				var anda: bool = o.receita >= 0 and not o.rachada
				o.pas = float(o.get("pas", 0.4)) + (GIRO_PAS if anda else 0.0)
				_vivas.por("Moinho_pas", _por(o, Transform3D(Basis(Vector3.BACK, o.pas), ponto("Moinho", "pas"))))
			"irrigador":
				_vivas.por("Irrigador_cabeca", _por(o, Transform3D(Basis(Vector3.UP, _n * 0.3), ponto("Irrigador", "cabeca"))))
			"catavento":
				var vento: float = 0.0 if o.get("caida", false) else _n * 0.22
				_vivas.por("Catavento_pas", _por(o, Transform3D(Basis(Vector3.UP, -int(o.giro) * PI / 2), Vector3.ZERO) * Transform3D(Basis(Vector3.BACK, vento), ponto("Catavento", "pas"))))
			"besta":
				var nome := "Besta_topo_%s%d" % ["pedra_" if forte else "", 1 if _disparo.has(q) else 0]
				_vivas.por(nome, _por(o, Transform3D(Basis(Vector3.UP, _mira.get(q, 0.0)), ponto("Besta", "topo"))))
			"esteira":
				for x: Array in o.itens:
					var p := lugar_na_esteira(o, x, mundo.ajustes.esteira)
					_itens.por(itens[x[0]].peca, Transform3D(Basis(Vector3.UP, 0.35), Vector3(p.x, alto + 0.16, p.y)))
		if o.id in ["moinho", "forno"] and not o.saida.is_empty() and not o.rachada:
			# pronto para pegar: o que terminou fica pulando em cima da maquina
			var c := Obras.meio(o)
			var id: String = o.saida.keys()[0]
			var sobe := 0.12 if _n / 4 % 2 == 0 else 0.0
			_itens.por(itens[id].peca, Transform3D(Basis(Vector3.UP, _n * 0.12).scaled(Vector3.ONE * 1.5), Vector3(c.x, 2.35 + sobe, c.y + 0.5)))
	_vivas.terminar()
	_itens.terminar()


## Entra pela beirada de onde veio, passa pelo meio e sai pela frente.
static func lugar_na_esteira(o: Dictionary, x: Array, inteiro: int) -> Vector2:
	var t := float(x[1]) / inteiro
	var c := Grade.centro(o.q)
	var de := Vector2(Obras.DIRECOES[x[2]])
	var para := Vector2(Obras.DIRECOES[o.giro])
	if x[2] == o.giro:
		return c + para * (t - 0.5)
	# curva: um quarto de volta em vez de uma quina
	var a := c - de * 0.5
	var b := c + para * 0.5
	return a.lerp(c, t).lerp(c.lerp(b, t), t)


func _fumaca() -> void:
	for q in mundo.obras.feitas:
		var o := mundo.obras.feitas[q]
		if not mundo.producao.e_maquina(o) or (o.receita < 0 and not o.rachada):
			continue
		var c := Obras.meio(o)
		var p := ponto((o.id as String).capitalize(), "fumaca")
		_efeitos.fumegar(Vector3(c.x, 0, c.y) + p)
