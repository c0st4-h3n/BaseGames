class_name Vaca
extends Node3D
## Troca de modelo, igual aos inimigos. No dia de um ataque fica inquieta, virada para o lado de onde eles vem.

var _malhas: Array[Mesh] = []
var _no := MeshInstance3D.new()
var _calma := 0.0                               ## para onde ela olha num dia normal
var _olha := Vector2.ZERO                       ## para onde olha com medo, ou zero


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


func _bateu(n: int) -> void:
	_no.mesh = _malhas[n / (1 if _olha != Vector2.ZERO else 2) % _malhas.size()]
	if _olha == Vector2.ZERO:
		return
	# olha, bate o pe tres vezes, olha para a pessoa um instante e volta a olhar
	var fase := n % 48
	rotation.y = atan2(_olha.x, _olha.y) + (0.12 if fase < 18 and fase / 3 % 2 == 0 else 0.0) if fase < 38 else _calma
	_no.position.y = 0.06 if fase < 18 and fase % 6 < 2 else 0.0
