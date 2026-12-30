class_name Catavento
extends Node3D
## O galo de vento do quintal, no lugar em que ficava a vaca. Sem perigo ele anda a toa com a brisa. Na vespera do ataque balanca e range,
## sem vento nenhum. No dia gira depressa e trava apontando para o lado de onde eles vem. Tudo em poses.
##
## por(onde)                 onde fica o poste
## avisar(quando, lados)     "" | "amanha" | "hoje", e os lados (Mapa.Lado) de onde eles vem
## cutucar()                 a pessoa encostou nele: da uma volta e para no mesmo lugar
## ouvir(onde)               onde esta a camera: longe dali o rangido nao toca
##
## Quando vem de mais de um lado, ele nao escolhe: aponta para um, espera, vira de estalo para o outro. Todos tem o mesmo tempo, porque
## nas regras nenhum lado e o principal, e quem olha so uma vez ainda tem o aviso escrito com os dois.

const GALO := Vector3(0, 2.12, 0)               ## onde ele encaixa no poste (arte/obras.json)
const BRISA := 16.0                             ## graus que ele vai e vem num dia calmo
const AFLITO: Array[float] = [0, 22, 38, 44, 40, 20, -8, -30, -42, -45, -36, -16] ## graus, na vespera: uma volta por segundo
const VOLTA: Array[float] = [0.0, 0.05, 0.16, 0.30, 0.45, 0.58, 0.69, 0.78, 0.86, 0.92, 0.97, 1.03, 0.985, 1.01, 1.0] ## o giro que freia, passa um pouco e assenta
const VIRADA: Array[float] = [-0.08, -0.12, 0.35, 0.85, 1.10, 0.94, 1.03, 1.0] ## de um lado para o outro, de estalo
const FICA := 40                                ## poses apontando para cada lado
const PERTO := 9.0                              ## metros em que se ouve o rangido

var _galo := MeshInstance3D.new()
var _poste := MeshInstance3D.new()
var _quando := ""
var _lados: Array = []
var _aponta := 0                                ## qual dos lados
var _giro := 0.4                                ## para onde ele esta virado, em radianos
var _de := 0.0
var _anda := 0.0                                ## quanto falta girar, a partir de `_de`
var _curva: Array[float] = []
var _pose := 0
var _treme := 0                                 ## poses que o poste ainda balanca
var _ouvido := Vector2.INF


func montar() -> void:
	for x: Array in [[_poste, "Catavento_poste"], [_galo, "Catavento_galo"]]:
		x[0].mesh = Acervo.malha(x[1])
		x[0].material_override = Materiais.fresca()
		add_child(x[0])
	_galo.material_override = Materiais.marcada()
	_galo.position = GALO
	Compasso.bateu.connect(_bateu)


func por(onde: Vector2) -> void:
	position = Vector3(onde.x, 0, onde.y)
	_por_giro()


func lugar() -> Vector2:
	return Vector2(position.x, position.z)


func avisar(quando: String, lados: Array) -> void:
	if quando == _quando and lados == _lados:
		return
	_quando = quando if quando in ["amanha", "hoje"] else ""
	_lados = lados.duplicate()
	_aponta = 0
	_pose = 0
	_curva = []
	if _quando == "hoje":
		_girar_ate(_rumo(0), 3)


func cutucar() -> void:
	_treme = 8
	_girar_ate(_rumo(_aponta) if _quando == "hoje" else _giro, 2)


func ouvir(onde: Vector2) -> void:
	_ouvido = onde


## Para onde ele aponta agora, em graus a partir de +Z, e se ja travou.
func aponta() -> float:
	return wrapf(rad_to_deg(_giro), -180.0, 180.0)


func travado() -> bool:
	return _quando == "hoje" and _curva.is_empty()


func _rumo(i: int) -> float:
	var d: Vector2 = Mapa.RUMO[int(_lados[i % _lados.size()])]
	return atan2(d.x, d.y)


func _girar_ate(para: float, voltas: int) -> void:
	_de = _giro
	_anda = fposmod(para - _giro, TAU) + TAU * voltas
	_curva = VOLTA
	_pose = 0


func _bateu(n: int) -> void:
	if not _curva.is_empty():
		_giro = _de + _anda * _curva[_pose]
		_pose += 1
		if _pose == _curva.size():
			_curva = []
			_pose = 0
			_treme = 5
			_ranger(-6.0)
	elif _quando == "hoje":
		_pose += 1
		_giro = _rumo(_aponta) + (0.035 if _pose % 7 == 0 else 0.0)       # travado, tremendo de leve
		if _lados.size() > 1 and _pose >= FICA:
			_aponta = (_aponta + 1) % _lados.size()
			_de = _giro
			_anda = wrapf(_rumo(_aponta) - _giro, -PI, PI)
			_curva = VIRADA
			_pose = 0
			_ranger(-9.0)
	elif _quando == "amanha":
		_giro = _calmo() + deg_to_rad(AFLITO[n % AFLITO.size()])
		if n % (AFLITO.size() * 2) == 3:
			_ranger(-10.0)
	elif n % 3 == 0:                            # a brisa: anda pouco e devagar
		_giro = _calmo() + deg_to_rad(BRISA * sin(n * 0.045) + 6.0 * sin(n * 0.13 + 1.0))
	if _treme > 0:
		_treme -= 1
	_por_giro()


func _calmo() -> float:
	return 0.55


func _por_giro() -> void:
	_galo.rotation.y = _giro
	var a := (0.045 if _treme % 2 == 0 else -0.045) * mini(_treme, 4) / 4.0
	_poste.rotation.z = a
	_galo.position = Basis(Vector3.BACK, a) * GALO
	_galo.rotation.z = a


func _ranger(volume: float) -> void:
	if is_visible_in_tree() and _ouvido.distance_to(lugar()) < PERTO:
		Som.tocar("catavento", volume - _ouvido.distance_to(lugar()) * 0.8)
