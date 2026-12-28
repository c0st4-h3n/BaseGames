class_name Vaca
extends Node3D
## Troca de modelo, igual aos inimigos.

var _malhas: Array[Mesh] = []
var _no := MeshInstance3D.new()


func montar() -> void:
	var m := Materiais.malhas("res://arte/vaca.glb")
	for i in m.size():
		_malhas.append(m["parada_%d" % i])
	_no.material_override = Materiais.fresca()
	_no.set_instance_shader_parameter(&"vivo", 0.6)
	add_child(_no)
	_no.mesh = _malhas[0]
	Compasso.bateu.connect(func(n: int) -> void: _no.mesh = _malhas[n / 2 % _malhas.size()])
