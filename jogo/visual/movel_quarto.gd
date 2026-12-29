class_name MovelQuarto
extends Node3D
## O quarto vazio: parede, piso, janela, luz e a camera dele. Os moveis sao de `MovelPecas`.
##
## vestir(casa)              papel de parede, cor e piso escolhidos
## hora(parte, noite, dia)   a janela, o sol no chao e as lampadas acompanham o relogio e a estacao
## seguir(quem, delta)       a camera de brincar; `olhar` e a de arrumar

const TAMANHO := Vector2(8, 6)
const PORTA := Vector2(2.5, -2.4)               ## no quarto, em metros
const JANELA := Vector3(-2.0, 1.22, -2.9)
const LAMPADAS := 6                             ## quantos moveis acendem de verdade; o resto fica com o brilho da peca
const DISTANCIA := 30.0
const LARGURA := 11.8                           ## metros de um lado ao outro da tela
const PAREDE_DE_FABRICA := Color("ffe7b8")
const PAPEIS: Array[String] = ["Lisa", "Listrada", "De bolinha", "De flor", "Xadrez", "De coração"]
const PISOS: Array[String] = ["Tábua", "Tábua clara", "Ladrilho", "Vermelhão", "Taco", "Pedra"]

var camera := Camera3D.new()
var lentes := CameraAttributesPractical.new()
var sol := DirectionalLight3D.new()
var lampadas: Array[OmniLight3D] = []
var _massa := ShaderMaterial.new()
var _malha := MeshInstance3D.new()
var _mancha := MeshInstance3D.new()             ## a luz da janela no chao
var _cor_da_mancha := ShaderMaterial.new()
var _mundo := Environment.new()
var _alvo := Vector2.ZERO
var _largura := LARGURA
var _incl := deg_to_rad(37.0)
var _noite := -1.0


func montar() -> void:
	_massa.shader = load("res://visual/movel_quarto.gdshader")
	_massa.set_shader_parameter(&"relevo", load("res://arte/massa_normal.png"))
	_malha.mesh = Acervo.malha("Quarto")
	# desenhado antes de tudo: vindo depois de certas pecas, a Godot 4.8 (Mobile) perde o sol desta malha e o quarto fica sem luz nem sombra
	_massa.render_priority = -1
	_malha.material_override = _massa
	_malha.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF      # senao a parede apaga o quarto
	add_child(_malha)

	_cor_da_mancha.shader = load("res://visual/movel_luz.gdshader")
	var chao := PlaneMesh.new()
	chao.size = Vector2(1.9, 1.7)
	_mancha.mesh = chao
	_mancha.material_override = _cor_da_mancha
	_mancha.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_mancha.position = Vector3(JANELA.x, 0.032, -1.75)
	add_child(_mancha)

	# a luz vem da frente e da esquerda, por cima da parede que nao existe
	sol.look_at_from_position(Vector3.ZERO, Vector3(0.36, -0.68, -0.64))
	sol.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	sol.directional_shadow_max_distance = 44.0
	sol.shadow_bias = 0.04
	sol.shadow_normal_bias = 1.2
	sol.shadow_blur = 1.8
	add_child(sol)
	for i in LAMPADAS + 1:                      # a ultima e a do teto
		var l := OmniLight3D.new()
		l.light_color = Color(1.0, 0.74, 0.42)
		l.omni_attenuation = 1.2
		l.omni_range = 3.4
		l.visible = false
		add_child(l)
		lampadas.append(l)
	var teto := lampadas[LAMPADAS]
	teto.position = Vector3(0.4, 2.7, 0.6)
	teto.omni_range = 7.5
	teto.omni_attenuation = 0.8

	_mundo.background_mode = Environment.BG_COLOR
	_mundo.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	_mundo.tonemap_mode = Environment.TONE_MAPPER_AGX
	camera.environment = _mundo
	camera.attributes = lentes
	camera.keep_aspect = Camera3D.KEEP_WIDTH
	camera.near = 12.0
	camera.far = 60.0
	lentes.dof_blur_far_transition = 8.0
	lentes.dof_blur_near_transition = 6.0
	lentes.dof_blur_amount = 0.05
	add_child(camera)
	_por_camera()


## A cor da parede como ela aparece: a da paleta, puxada para o creme, para o movel ganhar da parede.
static func cor_da_parede(i: int) -> Color:
	return PAREDE_DE_FABRICA if i < 0 else Color(Ajustes.aparencias().cores[i]).lerp(Color("fff4dc"), 0.5)


static func cor_do_desenho(i: int) -> Color:
	var c := cor_da_parede(i)
	return c.darkened(0.13) if i < 0 else c.lerp(Color(Ajustes.aparencias().cores[i]), 0.55)


func vestir(papel: int, cor: int, piso: int) -> void:
	_massa.set_shader_parameter(&"papel", papel)
	_massa.set_shader_parameter(&"piso", piso)
	_massa.set_shader_parameter(&"parede", cor_da_parede(cor))
	_massa.set_shader_parameter(&"desenho", cor_do_desenho(cor))


## `parte` vai de 0 (amanheceu) a 1 (noite fechada).
func hora(parte: float, noite: float, dia: int) -> void:
	if absf(noite - _noite) < 0.004 and absf(parte - float(_massa.get_shader_parameter(&"sol") if _massa.get_shader_parameter(&"sol") != null else -9.0)) < 0.01:
		return
	_noite = noite
	var e := Calendario.da_estacao(dia)
	var luz := Color(e.luz)
	var tarde := smoothstep(0.55, 0.85, parte) * (1.0 - noite)
	var dentro := func(claro: Color, entardecer: Color, escuro: Color) -> Color: return claro.lerp(entardecer, tarde).lerp(escuro, noite)
	_massa.set_shader_parameter(&"noite", noite)
	_massa.set_shader_parameter(&"sol", parte)
	_massa.set_shader_parameter(&"ceu_alto", dentro.call(Color("6db8e6"), Color("e7956a"), Color("141d45")))
	_massa.set_shader_parameter(&"ceu_baixo", dentro.call(Color("d8effa"), Color("ffd9a0"), Color("2f3f74")))
	_massa.set_shader_parameter(&"morro", Color(e.grama).lerp(Color("1a2c44"), noite * 0.82))
	_massa.set_shader_parameter(&"copa", Color(e.copa).lerp(Color("16283c"), noite * 0.82))
	_massa.set_shader_parameter(&"cai", {"petala": 1, "folha": 2, "garoa": 3}.get(e.cai, 0))
	sol.light_color = Color("fff3e0").lerp(luz, 0.5).lerp(Color("ffb877"), tarde * 0.6).lerp(Color("8fa4e8"), noite)
	sol.light_energy = lerpf(1.5, 0.38, noite) * lerpf(1.0, 0.9, tarde)
	_mundo.ambient_light_color = Color("ffeedb").lerp(Color("ffdcb0"), tarde).lerp(Color("e0a873"), noite)
	_mundo.ambient_light_energy = lerpf(0.52, 0.34, noite)
	_mundo.tonemap_agx_contrast = lerpf(1.45, 1.3, noite)
	_mundo.background_color = Color("e2b98a").lerp(Color("d99a68"), tarde).lerp(Color("2c1f2e"), noite)
	# o sol anda, a luz no chao anda junto. De noite fica so um luar
	_cor_da_mancha.set_shader_parameter(&"cor", Color(luz.lerp(Color("ffa04a"), tarde), 0.34 * (1.0 - 0.35 * tarde)).lerp(Color(0.45, 0.58, 1.0, 0.13), noite))
	_cor_da_mancha.set_shader_parameter(&"torto", lerpf(0.55, -0.55, clampf(parte, 0.0, 1.0)) * (1.0 - noite))
	acender()


## Onde esta cada lampada acesa: [lugar, alcance]. Os moveis chamam ao mudar.
func iluminar(onde: Array) -> void:
	for i in LAMPADAS:
		var l := lampadas[i]
		l.set_meta(&"usa", i < onde.size())
		if i < onde.size():
			l.position = onde[i][0]
			l.omni_range = onde[i][1]
	acender()


func acender() -> void:
	var v := maxf(_noite, 0.0)
	for i in LAMPADAS:
		lampadas[i].visible = lampadas[i].get_meta(&"usa", false)
		lampadas[i].light_energy = lerpf(0.5, 2.6, v)
	lampadas[LAMPADAS].visible = v > 0.05
	lampadas[LAMPADAS].light_energy = 1.7 * v


# ------------------------------------------------------------------ camera
## Brincando: o quarto quase inteiro cabe, e a camera so acompanha de leve. `quem` no espaco do quarto.
func seguir(quem: Vector2, delta: float) -> void:
	_levar(Vector2(clampf(quem.x * 0.3, -0.7, 0.7), remap(clampf(quem.y, -2.4, 2.6), -2.4, 2.6, -1.85, 0.2)), LARGURA, deg_to_rad(37.0), delta, 3.0)


## Arrumando: mais de cima, com o quarto inteiro ao lado do painel. `sobra` = pontos da tela cobertos na direita; `furo` = os que o recorte da camera come na esquerda.
func olhar(sobra: float, delta: float, furo := 0.0) -> void:
	var tela := get_viewport().get_visible_rect().size
	var incl := deg_to_rad(56.0)
	# o que precisa caber: a largura das paredes, e do chao da frente ao alto da parede do fundo
	var alto := TAMANHO.y * sin(incl) + 2.2 * cos(incl) + 0.35
	var largura := maxf(8.9 * tela.x / (tela.x - sobra - furo), alto * tela.x / tela.y)
	_levar(Vector2((sobra - furo) * 0.5 * largura / tela.x, -0.36), largura, incl, delta, 6.0)


func _levar(onde: Vector2, largura: float, incl: float, delta: float, pressa: float) -> void:
	var a := 1.0 if delta < 0.0 else 1.0 - exp(-pressa * delta)
	_alvo = _alvo.lerp(onde, a)
	_largura = lerpf(_largura, largura, a)
	_incl = lerpf(_incl, incl, a)
	_por_camera()


func _por_camera() -> void:
	camera.fov = rad_to_deg(2.0 * atan(_largura / 2.0 / DISTANCIA))
	camera.position = Vector3(_alvo.x, 0.5, _alvo.y) + Vector3(0, sin(_incl), cos(_incl)) * DISTANCIA
	camera.rotation = Vector3(-_incl, 0, 0)
	lentes.dof_blur_far_distance = DISTANCIA + 3.6
	lentes.dof_blur_near_distance = DISTANCIA - 3.4


## O ponto do chao do quarto embaixo de um ponto da tela, ou da parede do fundo quando `na_parede`.
func no_chao(tela: Vector2, na_parede := false) -> Vector2:
	var de := camera.project_ray_origin(tela) - global_position
	var d := camera.project_ray_normal(tela)
	if na_parede:
		var w := de + d * ((-2.98 - de.z) / d.z)
		return Vector2(w.x, w.y)
	var p := de + d * (-de.y / d.y)
	return Vector2(p.x, p.z)


func na_tela(p: Vector3) -> Vector2:
	return camera.unproject_position(global_position + p)
