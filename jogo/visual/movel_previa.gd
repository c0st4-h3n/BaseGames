class_name MovelPrevia
extends Node3D
## O que aparece no quarto enquanto se arruma: os quadrados do chao, a peca que esta na mao e a marca do que foi escolhido.

var _chao := MeshInstance3D.new()
var _ocupado := Image.create_empty(Casa.TAMANHO.x, Casa.TAMANHO.y, false, Image.FORMAT_L8)
var _textura := ImageTexture.create_from_image(_ocupado)
var _tinta := ShaderMaterial.new()
var _marca := MeshInstance3D.new()
var _mao: Node3D
var _qual := ""


func montar() -> void:
	var plano := PlaneMesh.new()
	plano.size = MovelQuarto.TAMANHO
	_chao.mesh = plano
	_chao.position.y = 0.034
	_chao.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var m := ShaderMaterial.new()
	m.shader = load("res://visual/quadricula.gdshader")
	m.set_shader_parameter(&"tamanho", MovelQuarto.TAMANHO)
	m.set_shader_parameter(&"ocupado", _textura)
	m.set_shader_parameter(&"cheio", Color(0.29, 0.2, 0.15, 0.0))
	_chao.material_override = m
	add_child(_chao)
	_tinta.shader = load("res://visual/fantasma.gdshader")
	_marca.mesh = Acervo.malha("Mira")
	_marca.material_override = Materiais.fresca()
	_marca.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_marca)
	hide()


## Mostra a peca `id` em `q`, verde se cabe. `id` vazio tira.
func por(id: String, q: Vector2i, giro: int, cabe: bool) -> void:
	if id != _qual:
		if _mao != null:
			_mao.free()
			_mao = null
		_qual = id
		if id != "":
			_mao = MovelPecas.fazer(id, -1, _tinta)
			add_child(_mao)
	if _mao == null:
		return
	var c := MovelPecas.meio(q)
	_mao.position = Vector3(c.x, 0.06 if cabe else 0.5, c.y) # onde nao cabe, ela fica no ar, por cima do que esta la
	_mao.rotation.y = MovelPecas.girado(giro)
	_tinta.set_shader_parameter(&"tinta", Color(Estilo.VERDE, 0.78) if cabe else Color(Estilo.CORAL, 0.78))


func marcar(m: Dictionary, na_parede := false) -> void:
	_marca.visible = not m.is_empty()
	if m.is_empty():
		return
	var c := MovelPecas.meio(m.q)
	_marca.position = Vector3(c.x, 1.28, -2.9) if na_parede else Vector3(c.x, 0.05, c.y)
	_marca.rotation.x = PI / 2 if na_parede else 0.0
