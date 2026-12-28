class_name Ambiente
extends Node3D
## Luz do dia e da noite, camera de maquete e os efeitos que da para desligar.

const INCLINACAO := deg_to_rad(43.0)
const DISTANCIA := 30.0
const LUZES := 8                                ## o Mobile aceita ate 8 por malha, e o chao e as obras sao malhas grandes
const LARGURA := 15.8                           ## metros visiveis de um lado ao outro

var limite := Rect2(-3.2, -2.6, 6.4, 5.0)       ## ate onde o alvo da camera passeia
var adianto := Vector2(1.2, 0.2)                ## quanto o alvo fica para o lado do personagem
var camera := Camera3D.new()
var sol := DirectionalLight3D.new()
var lentes := CameraAttributesPractical.new()
var noite := 0.0: set = _por_noite
var luzes: Array[OmniLight3D] = []
var _da_obra: Array[OmniLight3D] = []            ## forno e lampiao que a pessoa construiu
var _mundo := Environment.new()
var _alvo := Vector2.ZERO
var _largura := LARGURA                         ## metros de um lado ao outro da tela agora
var _incl := INCLINACAO
var _perto := [Vector2.ZERO, 6.0]


func montar(lampioes: PackedVector3Array) -> void:
	_mundo.background_mode = Environment.BG_COLOR
	_mundo.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	_mundo.tonemap_mode = Environment.TONE_MAPPER_AGX
	_mundo.glow_blend_mode = Environment.GLOW_BLEND_MODE_SCREEN
	_mundo.glow_intensity = 0.7
	_mundo.glow_hdr_threshold = 1.1
	var we := WorldEnvironment.new()
	we.environment = _mundo
	add_child(we)

	sol.look_at_from_position(Vector3.ZERO, Vector3(0.37, -0.72, -0.60))
	sol.shadow_enabled = true
	sol.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	sol.directional_shadow_max_distance = 44.0
	sol.shadow_bias = 0.04
	sol.shadow_normal_bias = 1.4
	sol.shadow_blur = 1.6
	add_child(sol)

	for i in LUZES:
		var l := OmniLight3D.new()
		l.light_color = Color(1.0, 0.72, 0.38)
		l.omni_range = 5.5
		l.omni_attenuation = 1.3
		l.shadow_enabled = false
		l.visible = false
		add_child(l)
		if i < lampioes.size():
			l.position = lampioes[i] + Vector3(0, -0.1, 0.12)
			luzes.append(l)
		else:
			_da_obra.append(l)

	camera.keep_aspect = Camera3D.KEEP_WIDTH
	camera.fov = rad_to_deg(2.0 * atan(LARGURA / 2.0 / DISTANCIA))
	camera.near = 12.0
	camera.far = 70.0
	camera.attributes = lentes
	lentes.dof_blur_far_transition = 9.0
	lentes.dof_blur_near_transition = 7.0
	lentes.dof_blur_amount = 0.07
	add_child(camera)
	desfoque(true)
	noite = 0.0


## As luzes do que a pessoa construiu: [lugar, alcance]. Passou do limite, as ultimas ficam so com o brilho da peca.
func acender_obras(onde: Array) -> void:
	for i in _da_obra.size():
		var l := _da_obra[i]
		var usa := i < onde.size()
		if usa:
			l.position = onde[i][0]
			l.omni_range = onde[i][1]
			if l not in luzes:
				luzes.append(l)
		else:
			luzes.erase(l)
			l.visible = false
	noite = noite


func desfoque(ligado: bool) -> void:
	lentes.dof_blur_far_enabled = ligado
	lentes.dof_blur_near_enabled = ligado


func brilho(ligado: bool) -> void:
	_mundo.glow_enabled = ligado


## Jogando, a camera segue o personagem, lisa e sempre no mesmo angulo.
func seguir(quem: Vector3, delta: float) -> void:
	_levar((Vector2(quem.x, quem.z) + adianto).clamp(limite.position, limite.end), LARGURA, INCLINACAO, delta, 3.5)


## Construindo: mais perto, mais de cima, e a pessoa leva para onde quiser.
func olhar(onde: Vector2, delta: float) -> void:
	_levar(onde, 12.5, deg_to_rad(58.0), delta, 12.0)


## Assistindo ao ataque: abre o quanto precisar para caber todo mundo.
func assistir(onde: Vector2, largura: float, delta: float, pressa := 2.0) -> void:
	_levar(onde, largura, deg_to_rad(52.0), delta, pressa)


## Uma tela pediu para olhar de perto (conversa, personagem). Chega em um segundo e fica.
func chegar_perto(onde: Vector2, largura: float) -> void:
	_perto = [onde, largura]
	var t := create_tween()
	t.tween_method(func(_x: float) -> void: _levar(_perto[0], _perto[1], deg_to_rad(30.0), get_process_delta_time(), 7.0), 0.0, 1.0, 1.0)


func _levar(onde: Vector2, largura: float, incl: float, delta: float, pressa: float) -> void:
	var a := 1.0 if delta < 0.0 else 1.0 - exp(-pressa * delta)
	var b := 1.0 if delta < 0.0 else 1.0 - exp(-minf(pressa, 6.0) * delta)
	_alvo = _alvo.lerp(onde, a)
	_largura = lerpf(_largura, largura, b)
	_incl = lerpf(_incl, incl, b)
	_por_camera()


func alvo() -> Vector2:
	return _alvo


## O ponto do chao embaixo de um ponto da tela.
func no_chao(tela: Vector2) -> Vector2:
	var de := camera.project_ray_origin(tela)
	var d := camera.project_ray_normal(tela)
	var p := de + d * (-de.y / d.y)
	return Vector2(p.x, p.z)


func _por_camera() -> void:
	camera.fov = rad_to_deg(2.0 * atan(_largura / 2.0 / DISTANCIA))
	var alvo := Vector3(_alvo.x, 0.5, _alvo.y)
	camera.position = alvo + Vector3(0, sin(_incl), cos(_incl)) * DISTANCIA
	camera.rotation = Vector3(-_incl, 0, 0)
	var folga := _largura / LARGURA
	lentes.dof_blur_far_distance = DISTANCIA + 3.0 * folga
	lentes.dof_blur_near_distance = DISTANCIA - 3.5 * folga


func _por_noite(v: float) -> void:
	noite = v
	sol.light_color = Color(1.0, 0.94, 0.85).lerp(Color(0.62, 0.72, 1.0), v)
	sol.light_energy = lerpf(1.6, 0.85, v)
	_mundo.ambient_light_color = Color("fff1e0").lerp(Color("5a6fc4"), v)
	_mundo.ambient_light_energy = lerpf(0.48, 0.62, v)
	_mundo.tonemap_agx_contrast = lerpf(1.5, 1.3, v)
	_mundo.background_color = Cenario.GRAMA.lerp(Color("1c3350"), v)
	for l in luzes:
		l.light_energy = 3.2 * v
		l.visible = v > 0.02
	Materiais.acender(v)
