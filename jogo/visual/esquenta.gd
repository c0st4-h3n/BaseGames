class_name Esquenta
extends Node3D
## Logo ao abrir o jogo, desenha um grao de cada feitio de malha na frente da camera, e some.
##
## A Godot 4.8 (Mobile) compila um programa de video para cada par de feitio de malha e quantidade de luzes em volta (nenhuma, uma, varias),
## e so quando a peca e desenhada. Ate ficar pronto ela sai escura, sem o sol: era assim que nascia o primeiro balao de maquina.
## Fontes e medida em docs/pesquisa/acabamento.md.

const QUADROS := 60                             ## desenhados: enquanto a tela de criar a pessoa apaga o mundo, a conta espera
const LONGE := 16.0                             ## metros na frente da camera: ela so ve a partir de 12, e a pessoa esta a 30

var graos: Array[MultiMeshInstance3D] = []
var _resta := QUADROS


func _init(malhas: Dictionary[String, Mesh], material: Material) -> void:
	var feitios := {}
	for peca in malhas:
		feitios.get_or_add((malhas[peca] as ArrayMesh).surface_get_format(0), malhas[peca])
	for luzes in 3:
		for k in luzes:
			var l := OmniLight3D.new()
			l.omni_range = 0.4
			l.light_energy = 0.001
			l.position.x = luzes
			add_child(l)
		for malha: Mesh in feitios.values():
			var no := MultiMeshInstance3D.new()
			no.multimesh = MultiMesh.new()
			no.multimesh.transform_format = MultiMesh.TRANSFORM_3D
			no.multimesh.use_custom_data = true     # como os Lotes
			no.multimesh.mesh = malha
			no.multimesh.instance_count = 1
			no.multimesh.set_instance_transform(0, Transform3D(Basis.from_scale(Vector3.ONE * 0.0001), Vector3.ZERO))
			no.material_override = material
			no.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			no.position.x = luzes
			add_child(no)
			graos.append(no)


func _process(_delta: float) -> void:
	var camera := get_viewport().get_camera_3d()
	if camera == null or get_viewport().disable_3d:
		return
	global_transform = camera.global_transform * Transform3D(Basis.IDENTITY, Vector3(-1, 0, -LONGE))
	_resta -= 1
	if _resta < 0:
		queue_free()
