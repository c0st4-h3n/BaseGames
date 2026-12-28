class_name Lotes
extends Node3D
## Um lote (MultiMesh) por peca, refeito inteiro quando algo muda. Cresce sozinho quando falta lugar.

var malhas: Dictionary[String, Mesh] = {}
var sombra := true
var material: Material = Materiais.fresca()
var vivo := 0.0                                 ## quanto a massa se mexe de uma pose para outra
var _lotes: Dictionary[String, MultiMesh] = {}
var _listas: Dictionary[String, Array] = {}


func comecar() -> void:
	for n in _listas:
		_listas[n].clear()


func por(peca: String, t: Transform3D) -> void:
	if not _listas.has(peca):
		_listas[peca] = []
	_listas[peca].append(t)


func terminar() -> void:
	for n in _listas:
		var lista := _listas[n]
		if not _lotes.has(n):
			if lista.is_empty() or not malhas.has(n):
				continue
			_fazer(n)
		var mm := _lotes[n]
		if lista.size() > mm.instance_count:
			mm.instance_count = maxi(lista.size(), mm.instance_count * 2)
		for i in lista.size():
			mm.set_instance_transform(i, lista[i])
		mm.visible_instance_count = lista.size()


## A mesma lista de lugares com outra malha: e assim que a esteira anda, em poses.
func trocar(peca: String, malha: String) -> void:
	if _lotes.has(peca) and malhas.has(malha):
		_lotes[peca].mesh = malhas[malha]


func _fazer(n: String) -> void:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = malhas[n]
	mm.instance_count = 16
	mm.visible_instance_count = 0
	mm.custom_aabb = AABB(Vector3(-33, -0.5, -25), Vector3(66, 5, 50))
	var no := MultiMeshInstance3D.new()
	no.name = n
	no.multimesh = mm
	no.material_override = material
	if vivo > 0.0:
		no.set_instance_shader_parameter(&"vivo", vivo)
	if not sombra:
		no.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(no)
	_lotes[n] = mm
