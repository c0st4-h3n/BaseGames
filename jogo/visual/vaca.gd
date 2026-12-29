class_name Vaca
extends Node3D
## Troca de modelo, igual aos inimigos. No dia de um ataque fica inquieta, virada para o lado de onde eles vem.

const ALEGRIA := 30                             ## poses
const PULO: Array[float] = [0.0, 0.1, 0.16, 0.16, 0.1, 0.0]

var _malhas: Array[Mesh] = []
var _no := MeshInstance3D.new()
var _calma := 0.0                               ## para onde ela olha num dia normal
var _olha := Vector2.ZERO                       ## para onde olha com medo, ou zero
var _feliz := 0                                 ## poses que faltam da alegria do carinho
var _de_frente := 0.0                           ## para quem fez o carinho


func montar() -> void:
	var m := Materiais.malhas("res://arte/vaca.glb")
	for i in m.size():
		_malhas.append(m["parada_%d" % i])
	_no.material_override = Materiais.marcada()
	_no.set_instance_shader_parameter(&"vivo", 0.6)
	add_child(_no)
	_no.mesh = _malhas[0]
	Compasso.bateu.connect(_bateu)


func por(onde: Vector2, giro: float) -> void:
	position = Vector3(onde.x, 0, onde.y)
	rotation.y = giro
	_calma = giro


func inquieta(rumo: Vector2) -> void:
	_olha = rumo
	if rumo == Vector2.ZERO:
		rotation.y = _calma
		_no.position = Vector3.ZERO


func lugar() -> Vector2:
	return Vector2(position.x, position.z)


## Ganhou carinho: vira o rosto para a pessoa, da dois pulinhos e balanca de contente.
func alegrar(de: Vector2) -> void:
	_feliz = ALEGRIA
	_de_frente = _calma + clampf(angle_difference(_calma, atan2(de.x - position.x, de.y - position.z)), -0.5, 0.5)


func alegre() -> bool:
	return _feliz > 0


func _bateu(n: int) -> void:
	_no.mesh = _malhas[n / (1 if _olha != Vector2.ZERO or _feliz > 0 else 2) % _malhas.size()]
	if _feliz > 0:
		_feliz -= 1
		var k := ALEGRIA - _feliz - 1
		rotation.y = _de_frente if _feliz > 0 else _calma
		_no.position.y = PULO[k % PULO.size()] if k < PULO.size() * 2 else 0.0
		_no.rotation.z = (0.05 if k / 3 % 2 == 0 else -0.05) if k >= PULO.size() * 2 and _feliz > 0 else 0.0
		return
	if _olha == Vector2.ZERO:
		return
	# olha, bate o pe tres vezes, olha para a pessoa um instante e volta a olhar
	var fase := n % 48
	rotation.y = atan2(_olha.x, _olha.y) + (0.12 if fase < 18 and fase / 3 % 2 == 0 else 0.0) if fase < 38 else _calma
	_no.position.y = 0.06 if fase < 18 and fase % 6 < 2 else 0.0
