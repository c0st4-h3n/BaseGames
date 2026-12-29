class_name CriarPalco
extends TextureRect
## A mesa de quem faz massinha: a roda que gira, o boneco em cima, a luz e a camera. E um mundo a parte, e so desenha
## quando troca de pose (12 vezes por segundo). O painel, por cima, continua liso.
##
## ligar(sim) · vestir(ficha) · reagir(parte) · focar(parte) · girar(pontos) · soltar() · de_frente() · comemorar()

const PASSO := deg_to_rad(7.5)                  ## a roda para em 48 lugares
const BASE := 2                                 ## de frente e um pouquinho para o lado do painel: a camera esta de la
const DEDO := TAU / 760.0                       ## uma volta a cada tantos pontos arrastados
const LONGE := 14.0
const RODA := 0.30                              ## altura de onde o boneco pisa
const INCL := deg_to_rad(11.0)
## parte -> [altura do meio da foto, metros de alto]
const FOTO := {"tudo": [1.29, 3.12], "rosto": [1.56, 1.78], "cabelo": [1.62, 2.2], "cabeca": [1.68, 2.3], "tronco": [1.16, 2.42], "pernas": [1.16, 2.42], "pes": [1.16, 2.42], "extra": [1.36, 1.95], "costas": [1.16, 2.42], "peito": [1.16, 2.42]}
## parte -> para onde a cabeca vira: radianos para o lado e para baixo
const OLHA := {"corpo": [Vector2(-0.45, 0.16), Vector2(0.45, 0.16)], "pele": [Vector2(-0.5, 0.3), Vector2(0.5, 0.3)], "cabeca": [Vector2(0.12, -0.28)], "cabelo": [Vector2(0.3, -0.16), Vector2(-0.3, -0.16)],
	"tronco": [Vector2(0.0, 0.34)], "pernas": [Vector2(0.18, 0.42)], "pes": [Vector2(-0.18, 0.46)], "extra": [Vector2(0.24, 0.1)], "rosto": [Vector2(0.0, -0.06)]}
const AMASSA: Array[Vector2] = [Vector2(1.10, 0.84), Vector2(1.04, 0.95), Vector2(0.93, 1.12), Vector2(1.03, 0.96), Vector2(1.0, 1.0)] ## largura, altura

var boneco := Boneco.new()
var sobra := 0.0                                ## pontos da tela cobertos na direita
var _vp := SubViewport.new()
var _camera := Camera3D.new()
var _prato := Node3D.new()                      ## gira a roda e o boneco juntos
var _quer := 0.0                                ## angulo que o dedo pediu
var _solto := 0.0                               ## quanto ainda gira sozinho a cada pose
var _de_frente := false
var _meta := 0.0                                ## para onde a roda volta sozinha: 0 e de frente
var _pego := false
var _amassa := 99
var _olha: Array = []
var _k := 0
var _sorri := 0
var _pisca := 30
var _alvo := Vector2(1.29, 3.12)
var _foto := Vector2(1.29, 3.12)


func montar() -> void:
	expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	stretch_mode = TextureRect.STRETCH_SCALE
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	VilaPecas.cheio(self)
	_vp.own_world_3d = true
	_vp.size = Vector2i(2, 2)
	_vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	_vp.positional_shadow_atlas_size = 0
	add_child(_vp)
	texture = _vp.get_texture()

	por_mesa(_vp, _prato, _camera)
	_prato.add_child(boneco)
	boneco.position.y = RODA
	boneco.montar()
	resized.connect(_medir)


## A mesa de quem faz massinha dentro de um mundo a parte: o tampo, as ferramentas, a roda no `prato`, a luz e a lente.
## Serve para o boneco e para as pecas da loja (PecaPalco).
static func por_mesa(vp: SubViewport, prato: Node3D, camera: Camera3D) -> void:
	var massas := Materiais.malhas("res://arte/criar_palco.glb")
	for nome: String in massas:
		var m := MeshInstance3D.new()
		m.name = nome
		m.mesh = massas[nome]
		m.material_override = Materiais.fresca()
		if nome == "Criar_roda":
			prato.add_child(m)
			m.set_instance_shader_parameter(&"vivo", 0.6)
		else:
			vp.add_child(m)
			if nome == "Criar_tampo":
				m.position.y = -0.16            # a peca vem com o topo nessa altura
	vp.add_child(prato)
	# a mesma luz do jogo: sol da esquerda, sombra na massa, e um rebatido quente do outro lado
	var sol := DirectionalLight3D.new()
	sol.look_at_from_position(Vector3.ZERO, Vector3(0.50, -0.74, -0.62))
	sol.light_color = Color("fff1dc")
	sol.light_energy = 1.55
	sol.shadow_enabled = true
	sol.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	sol.directional_shadow_max_distance = LONGE + 6.0
	sol.shadow_bias = 0.03
	sol.shadow_normal_bias = 1.0
	sol.shadow_blur = 1.6
	vp.add_child(sol)
	var rebate := DirectionalLight3D.new()
	rebate.look_at_from_position(Vector3.ZERO, Vector3(-0.86, -0.1, -0.35))
	rebate.light_color = Color("ffc48c")
	rebate.light_energy = 0.42
	vp.add_child(rebate)
	var e := Environment.new()
	e.background_mode = Environment.BG_COLOR
	e.background_color = Color("f3c98f")
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color("ffeedb")
	e.ambient_light_energy = 0.55
	e.tonemap_mode = Environment.TONE_MAPPER_AGX
	e.tonemap_agx_contrast = 1.45
	camera.environment = e
	camera.keep_aspect = Camera3D.KEEP_HEIGHT
	camera.near = 4.0
	camera.far = 40.0
	var lentes := CameraAttributesPractical.new()
	lentes.dof_blur_far_enabled = true
	lentes.dof_blur_far_distance = LONGE + 0.9
	lentes.dof_blur_far_transition = 2.5
	lentes.dof_blur_amount = 0.06
	camera.attributes = lentes
	vp.add_child(camera)


## Liga ao abrir a tela e apaga ao fechar: apagado nao desenha, nao anima e nao segura a memoria da foto.
func ligar(sim: bool) -> void:
	if sim == Compasso.bateu.is_connected(_bateu):
		return
	if sim:
		Compasso.bateu.connect(_bateu)
		_quer = 0.0
		_solto = 0.0
		_foto = Vector2(FOTO.tudo[0], FOTO.tudo[1])
		_alvo = _foto
		_prato.rotation.y = BASE * PASSO
		boneco.rosto()
		boneco.tocar(&"parado")
	else:
		Compasso.bateu.disconnect(_bateu)
		boneco.olhar(Vector2.ZERO)
	_medir()


func ligado() -> bool:
	return Compasso.bateu.is_connected(_bateu)


func _medir() -> void:
	if not ligado() or not is_inside_tree():
		_vp.size = Vector2i(2, 2)
		_vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
		return
	var raiz := get_tree().root
	_vp.size = Vector2i((size * raiz.get_stretch_transform().get_scale()).round()).max(Vector2i(2, 2))
	_vp.msaa_3d = raiz.msaa_3d
	_vp.scaling_3d_mode = raiz.scaling_3d_mode
	_vp.scaling_3d_scale = raiz.scaling_3d_scale
	_por_camera()


func vestir(ficha: Dictionary) -> void:
	boneco.vestir(ficha)


# ------------------------------------------------------------------ a roda
func girar(pontos: float) -> void:
	_pego = true
	_de_frente = false
	_quer += pontos * DEDO
	_solto = lerpf(_solto, pontos * DEDO * 3.0, 0.4)


func soltar() -> void:
	_pego = false


func de_frente(costas := false) -> void:
	_de_frente = true
	_meta = 2.6 if costas else 0.0              # mochila, asa e capa se veem por tras
	_solto = 0.0
	_quer = _meta + wrapf(_quer - _meta, -PI, PI)


func de_costas() -> bool:
	return _de_frente and _meta != 0.0


## Uma volta inteira, para o sorteio.
func dar_volta() -> void:
	_de_frente = true
	_meta = 0.0
	_quer = wrapf(_quer, -PI, PI) - TAU


func angulo() -> float:
	return _prato.rotation.y


# ------------------------------------------------------------------ o boneco
## Trocou alguma coisa: estica, amassa, olha o que mudou e sorri.
func reagir(parte: String) -> void:
	_amassa = 0
	_olha = OLHA.get(parte, OLHA.rosto)
	_k = 0
	_sorri = 10
	if not boneco.em_laco():
		boneco.tocar(&"parado")


func comemorar(gesto := &"comemorar") -> void:
	_olha = []
	_sorri = 14
	boneco.olhar(Vector2.ZERO)
	boneco.tocar(gesto)


## Chega perto do que se esta escolhendo. `sobe`: tem um cartao embaixo, e o boneco vai para cima dele.
func focar(parte: String, sobe := false) -> void:
	var f: Array = FOTO.get(parte, FOTO.tudo)
	_alvo = Vector2(f[0] - 0.13 * f[1], f[1] * 1.12) if sobe else Vector2(f[0], f[1])


func _bateu(n: int) -> void:
	if not is_visible_in_tree():
		return
	if not _pego:
		_quer += _solto
		_solto = 0.0 if absf(_solto) < PASSO * 0.5 else _solto * 0.82
	if _de_frente:
		_quer = move_toward(_quer, _meta, maxf(absf(_quer - _meta) * 0.22, PASSO))
	_prato.rotation.y = snappedf(_quer, PASSO) + BASE * PASSO
	if not boneco.avancar():
		boneco.tocar(&"parado")
	_amassa += 1
	var a: Vector2 = AMASSA[_amassa - 1] if _amassa <= AMASSA.size() else Vector2.ONE
	boneco.scale = Vector3(a.x, a.y, a.x)
	# olha uma coisa por vez, seis poses cada, e volta
	if not _olha.is_empty():
		var qual := _k / 6
		_k += 1
		if qual < _olha.size():
			boneco.olhar(_olha[qual] * (0.5 if _k % 6 == 1 else 1.0))
		else:
			_olha = []
			boneco.olhar(Vector2.ZERO)
	_sorri = maxi(_sorri - 1, 0)
	_pisca -= 1
	if _pisca < 0:
		_pisca = 26 + (n * 7) % 30
	boneco.rosto(_pisca < 2 or _sorri in [8, 9, 10], _sorri > 0)
	_vp.render_target_update_mode = SubViewport.UPDATE_ONCE


func _process(delta: float) -> void:
	if not ligado() or _foto.is_equal_approx(_alvo):
		return
	_foto = _foto.lerp(_alvo, 1.0 - exp(-7.0 * delta))
	if _foto.distance_to(_alvo) < 0.004:
		_foto = _alvo
	_por_camera()
	_vp.render_target_update_mode = SubViewport.UPDATE_ONCE


## Mudou a sobra.
func olhar() -> void:
	_por_camera()
	if ligado():
		_vp.render_target_update_mode = SubViewport.UPDATE_ONCE


func _por_camera() -> void:
	if size.y <= 0.0:
		return
	_camera.fov = rad_to_deg(2.0 * atan(_foto.y * 0.5 / LONGE))
	var lado := sobra * 0.5 / size.y * _foto.y  # o boneco fica no meio do que o painel deixa livre
	_camera.position = Vector3(lado, _foto.x, 0) + Vector3(0, sin(INCL), cos(INCL)) * LONGE
	_camera.rotation = Vector3(-INCL, 0, 0)
