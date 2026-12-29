class_name Ambiente
extends Node3D
## Luz do dia, da noite e da estacao, camera de maquete e os efeitos que da para desligar.
##
## ligar(cenario, mundo)     acompanha a estacao (luz e o que cai do ceu) e leva a camera ate a terra que esta revivendo
## estacao(qual, aos_poucos) 0 a 3: a cor do sol vem de `luz` em calendario.json
## visitar(onde, largura)    enquanto durar, `seguir` olha para la em vez de para a pessoa. `voltar()` acaba
## acender_obras(onde)       [lugar, alcance] de tudo que ilumina. So as 8 mais perto do que a camera olha viram luz de verdade;
##                           o resto fica com o brilho da peca. Trocar de lugar apaga e acende em um instante, sem pulo

const INCLINACAO := deg_to_rad(43.0)
const DISTANCIA := 30.0
const LUZES := 8                                ## o Mobile aceita ate 8 por malha, e o chao e as obras sao malhas grandes
const LARGURA := 15.8                           ## metros visiveis de um lado ao outro
const SOL: Array[float] = [1.6, 1.72, 1.55, 1.38] ## forca do sol em cada estacao
const CEU: Array[float] = [0.48, 0.46, 0.49, 0.60] ## e da luz que vem de todo lado
const VIRADA := 10                              ## poses para a luz mudar de estacao

var limite := Rect2(-3.2, -2.6, 6.4, 5.0)       ## ate onde o alvo da camera passeia
var adianto := Vector2(1.2, 0.2)                ## quanto o alvo fica para o lado do personagem
var camera := Camera3D.new()
var sol := DirectionalLight3D.new()
var lentes := CameraAttributesPractical.new()
var noite := 0.0: set = _por_noite
var luzes: Array[OmniLight3D] = []              ## sempre LUZES
var ceu := Ceu.new()
var _fontes: Array = []                         ## [lugar, alcance] dos lampioes do mapa
var _das_obras: Array = []
var _postas: Array[Dictionary] = []             ## o que cada luz ilumina: {lugar, alcance, vai: [lugar, alcance] ou [], forca}
var _escolhi_em := Vector2.INF                  ## onde a camera olhava quando escolheu as 8
var _trocando := false
var _dia := Color(1.0, 0.94, 0.85)
var _grama := Cenario.GRAMA
var _forca_sol := SOL[0]
var _forca_ceu := CEU[0]
var _virada := {}
var _visita := {}
var _mundo := Environment.new()
var _alvo := Vector2.ZERO
var _largura := LARGURA                         ## metros de um lado ao outro da tela agora
var _incl := INCLINACAO
var _perto := [Vector2.ZERO, 6.0]


func montar(lampioes: PackedVector3Array) -> void:
	get_viewport().size_changed.connect(_medir_tela)
	_medir_tela()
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
		luzes.append(l)
		_postas.append({lugar = Vector3.INF, alcance = 0.0, vai = [], forca = 0.0})
	for p in lampioes:
		_fontes.append([p + Vector3(0, -0.1, 0.12), 5.5])
	add_child(ceu)
	Compasso.bateu.connect(_bateu)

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


## A malha mais simples entra pelo tamanho da peca na tela, e nao pelo numero de pontos dela: o celular de 2400 pontos desenha as mesmas malhas que o de 1600.
func _medir_tela() -> void:
	if is_inside_tree():
		get_viewport().mesh_lod_threshold = get_window().size.x / 1600.0


func ligar(cenario: Cenario, mundo: Mundo) -> void:
	ceu.ligar(mundo)
	cenario.mudou_estacao.connect(estacao)
	cenario.comecou_festa.connect(func(_id: String, area: Rect2) -> void:
		visitar(area.get_center(), clampf(maxf(area.size.x, area.size.y * 1.5) * 0.8, 18.0, 25.0)))
	cenario.festejou.connect(func(_id: String) -> void: voltar())
	estacao(cenario.qual_estacao(), false)


# ---------------------------------------------------------------- estacao

func estacao(qual: int, aos_poucos := false) -> void:
	var luz := Color.WHITE
	for e: Dictionary in Ajustes.calendario().get("estacoes", []):
		if e.id == Cenario.ESTACOES[qual]:
			luz = Color(e.luz)
	_virada = {de = [_dia, _grama, _forca_sol, _forca_ceu], para = [luz, Cenario.grama_de(qual), SOL[qual], CEU[qual]], pose = 0}
	ceu.virar(qual, aos_poucos)
	if not aos_poucos:
		_virada.pose = VIRADA - 1
		_virar()


func _virar() -> void:
	_virada.pose += 1
	var k := float(_virada.pose) / VIRADA
	_dia = (_virada.de[0] as Color).lerp(_virada.para[0], k)
	_grama = (_virada.de[1] as Color).lerp(_virada.para[1], k)
	_forca_sol = lerpf(_virada.de[2], _virada.para[2], k)
	_forca_ceu = lerpf(_virada.de[3], _virada.para[3], k)
	if _virada.pose >= VIRADA:
		_virada = {}
	noite = noite


# ---------------------------------------------------------------- luzes

func acender_obras(onde: Array) -> void:
	_das_obras = onde
	_escolher()


## As 8 mais perto do que a camera olha. Quem ja estava aceso continua na mesma luz.
func _escolher() -> void:
	_escolhi_em = _alvo
	var todas := _fontes + _das_obras
	var longe := func(x: Array) -> float: return Vector2(x[0].x - _alvo.x, x[0].z - _alvo.y).length_squared()
	todas.sort_custom(func(a: Array, b: Array) -> bool: return longe.call(a) < longe.call(b))
	todas.resize(mini(todas.size(), LUZES))
	var livres: Array[int] = []
	for i in LUZES:
		var x := _postas[i]
		var fica := -1
		for k in todas.size():
			if (todas[k][0] as Vector3).is_equal_approx(x.lugar):
				fica = k
		x.vai = []
		if fica >= 0:
			x.alcance = todas[fica][1]
			todas.remove_at(fica)
		else:
			livres.append(i)
	for i in livres:
		_postas[i].vai = todas.pop_front() if not todas.is_empty() else [Vector3.INF, 0.0]
	_trocando = true
	if noite < 0.05 or not is_inside_tree():
		_trocar_luzes(9.0)


## Apaga quem vai mudar de lugar, muda, e acende la.
func _trocar_luzes(quanto: float) -> void:
	_trocando = false
	for i in LUZES:
		var x := _postas[i]
		if not (x.vai as Array).is_empty():
			x.forca = maxf(0.0, x.forca - quanto) if x.lugar != Vector3.INF else 0.0
			if x.forca <= 0.0:
				x.lugar = x.vai[0]
				x.alcance = x.vai[1]
				x.vai = []
				x.forca = 1.0 if quanto > 1.0 else 0.0
			else:
				_trocando = true
		elif x.lugar != Vector3.INF and x.forca < 1.0:
			x.forca = minf(1.0, x.forca + quanto)
		if x.forca < 1.0 and x.lugar != Vector3.INF:
			_trocando = true
	_por_luzes()


func _por_luzes() -> void:
	for i in _postas.size():
		var x := _postas[i]
		var l := luzes[i]
		l.visible = noite > 0.02 and x.forca > 0.0 and x.lugar != Vector3.INF
		if l.visible:
			l.position = x.lugar
			l.omni_range = x.alcance
			# a chama treme um pouco a cada pose, cada uma do seu jeito
			l.light_energy = 3.2 * noite * x.forca * (1.0 + 0.05 * sin(Compasso.n * 1.7 + i * 2.1))


## Quantas estao acesas de verdade.
func acesas() -> int:
	return luzes.filter(func(l: OmniLight3D) -> bool: return l.visible).size()


func _bateu(_n: int) -> void:
	if not _virada.is_empty():
		_virar()
	if noite > 0.02:
		_por_luzes()


func _process(delta: float) -> void:
	if _trocando:
		_trocar_luzes(delta * 5.0)


func desfoque(ligado: bool) -> void:
	lentes.dof_blur_far_enabled = ligado
	lentes.dof_blur_near_enabled = ligado


func brilho(ligado: bool) -> void:
	_mundo.glow_enabled = ligado


## Leva a camera ate um lugar e a deixa la ate `voltar()`. So manda em `seguir`: painel, obra e replay continuam mandando na camera.
func visitar(onde: Vector2, largura: float) -> void:
	_visita = {onde = onde, largura = largura}


func voltar() -> void:
	_visita = {}


## Jogando, a camera segue o personagem, lisa e sempre no mesmo angulo.
func seguir(quem: Vector3, delta: float) -> void:
	if not _visita.is_empty() and delta >= 0.0:
		_levar(_visita.onde, _visita.largura, INCLINACAO, delta, 2.4)
		return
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
	ceu.centro = _alvo
	if _alvo.distance_squared_to(_escolhi_em) > 1.0:
		_escolher()


func _por_noite(v: float) -> void:
	noite = v
	sol.light_color = _dia.lerp(Color(0.62, 0.72, 1.0), v)
	sol.light_energy = lerpf(_forca_sol, 0.85, v)
	_mundo.ambient_light_color = Color("fff1e0").lerp(_dia, 0.6).lerp(Color("5a6fc4"), v)
	_mundo.ambient_light_energy = lerpf(_forca_ceu, 0.62, v)
	_mundo.tonemap_agx_contrast = lerpf(1.5, 1.3, v)
	_mundo.background_color = _grama.lerp(Color("1c3350"), v)
	_por_luzes()
	Materiais.acender(v)
