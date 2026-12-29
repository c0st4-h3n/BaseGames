class_name VizinhoSombra
extends MeshInstance3D
## A sombra de todos os vizinhos num desenho so. Cada bicho empresta uma silhueta de poucos pontos, presa osso por osso
## (`Vizinho.silhueta`), e a cada pose os pontos vao para o lugar: doze sombras que se mexem, em vez de doze malhas inteiras de novo.

const AFASTA := 0.035                           ## metros para longe do sol: a silhueta e grossa, e nao pode sujar o proprio bicho

var _malha := ArrayMesh.new()
var _quem: Array[Vizinho] = []
var _sol: Node3D


func montar(sol: Node3D) -> void:
	_sol = sol
	mesh = _malha
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	material_override = StandardMaterial3D.new()
	hide()


## Uma vez por pose, com quem esta a vista.
func fazer(quem: Array[Vizinho]) -> void:
	visible = not quem.is_empty()
	if quem.is_empty():
		return
	var pontos := PackedVector3Array()
	var caixa := AABB(quem[0].position, Vector3.ZERO)
	for v in quem:
		pontos.append_array(v.silhueta())
		caixa = caixa.expand(v.position)
	custom_aabb = AABB(caixa.position - Vector3(1.2, 0.5, 1.2), caixa.size + Vector3(2.4, 3.0, 2.4))
	if _sol != null:
		position = -_sol.global_basis.z * AFASTA
	if quem == _quem and _malha.get_surface_count() == 1:
		_malha.surface_update_vertex_region(0, 0, pontos.to_byte_array())
		return
	_quem = quem                                # entrou ou saiu alguem: a ordem dos triangulos muda
	var ordem := PackedInt32Array()
	var base := 0
	for v in quem:
		var o := v.ordem_da_silhueta()
		for i in o:
			ordem.append(base + i)
		base += v.pontos_da_silhueta()
	var partes := []
	partes.resize(Mesh.ARRAY_MAX)
	partes[Mesh.ARRAY_VERTEX] = pontos
	partes[Mesh.ARRAY_INDEX] = ordem
	_malha.clear_surfaces()
	_malha.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, partes, [], {}, Mesh.ARRAY_FLAG_USE_DYNAMIC_UPDATE)
