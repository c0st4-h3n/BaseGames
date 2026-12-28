class_name Ambiente
extends Node3D
## Luz do dia e da noite, camera de maquete e os efeitos que da para desligar.

const INCLINACAO := deg_to_rad(43.0)
const DISTANCIA := 30.0
const LARGURA := 15.8                           ## metros visiveis de um lado ao outro

var limite := Rect2(-3.2, -2.6, 6.4, 5.0)       ## ate onde o alvo da camera passeia
var adianto := Vector2(1.2, 0.2)                ## quanto o alvo fica para o lado do personagem
var camera := Camera3D.new()
var sol := DirectionalLight3D.new()
var lentes := CameraAttributesPractical.new()
var noite := 0.0: set = _por_noite
var luzes: Array[OmniLight3D] = []
var _mundo := Environment.new()
var _alvo := Vector2.ZERO
var _perto := 0.0                               ## 0 = jogando, 1 = construindo: mais perto e mais de cima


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

	for p in lampioes:
		var l := OmniLight3D.new()
		l.position = p + Vector3(0, -0.1, 0.12)
		l.light_color = Color(1.0, 0.72, 0.38)
		l.omni_range = 5.5
		l.omni_attenuation = 1.3
		l.shadow_enabled = false
		add_child(l)
		luzes.append(l)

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


func desfoque(ligado: bool) -> void:
	lentes.dof_blur_far_enabled = ligado
	lentes.dof_blur_near_enabled = ligado


func brilho(ligado: bool) -> void:
	_mundo.glow_enabled = ligado


## A camera e lisa, sempre no mesmo angulo.
func seguir(quem: Vector3, delta: float) -> void:
	var quero := (Vector2(quem.x, quem.z) + adianto).clamp(limite.position, limite.end)
	_alvo = quero if delta < 0.0 else _alvo.lerp(quero, 1.0 - exp(-3.5 * delta))
	_por_camera(0.0 if delta < 0.0 else move_toward(_perto, 0.0, delta * 3.5))


## Construindo: a pessoa leva a camera para onde quiser.
func olhar(onde: Vector2, delta: float) -> void:
	_alvo = _alvo.lerp(onde, 1.0 - exp(-12.0 * delta))
	_por_camera(move_toward(_perto, 1.0, delta * 3.5))


func alvo() -> Vector2:
	return _alvo


## O ponto do chao embaixo de um ponto da tela.
func no_chao(tela: Vector2) -> Vector2:
	var de := camera.project_ray_origin(tela)
	var d := camera.project_ray_normal(tela)
	var p := de + d * (-de.y / d.y)
	return Vector2(p.x, p.z)


func _por_camera(perto: float) -> void:
	_perto = perto
	var s := smoothstep(0.0, 1.0, perto)
	var incl := lerpf(INCLINACAO, deg_to_rad(58.0), s)
	camera.fov = rad_to_deg(2.0 * atan(lerpf(LARGURA, 12.5, s) / 2.0 / DISTANCIA))
	var alvo := Vector3(_alvo.x, 0.5, _alvo.y)
	camera.position = alvo + Vector3(0, sin(incl), cos(incl)) * DISTANCIA
	camera.rotation = Vector3(-incl, 0, 0)
	lentes.dof_blur_far_distance = DISTANCIA + 3.0
	lentes.dof_blur_near_distance = DISTANCIA - 3.5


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
