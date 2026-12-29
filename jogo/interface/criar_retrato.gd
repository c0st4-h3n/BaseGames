class_name CriarRetrato
extends TextureRect
## O rosto da pessoa, do jeito que ela esta agora, para o caderno e para onde mais ela aparecer. Fotografa so quando a cara muda.
## Uso: var r := CriarRetrato.new(); r.montar(mundo, 120.0); onde.add_child(r)

var _vitrine := CriarVitrine.new()
var _mundo: Mundo
var _velho := true


func montar(de: Mundo, lado: float) -> void:
	_mundo = de
	custom_minimum_size = Vector2(lado, lado)
	expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_vitrine)
	_vitrine.montar(1)
	de.aparencia.mudou.connect(func() -> void:
		_velho = true
		_tirar())
	visibility_changed.connect(_tirar)
	tree_entered.connect(_tirar)


func _tirar() -> void:
	if _velho and is_visible_in_tree():
		_velho = false
		texture = _vitrine.tirar([Boneco.de(_mundo.aparencia)], "rosto")[0]
