class_name Personagem
extends Node3D
## Anda liso pelo mapa, mas o corpo troca de pose a 12 por segundo.

const VELOCIDADE := 3.0
const POSES_POR_SEGUNDO := 12.0                 ## como a animacao foi feita no Blender
const PASSADA := 1.65                           ## metros por segundo em que o pe nao escorrega, uma pose por batida

var cenario: Cenario
var em_passos := false
var direcao := Vector2.ZERO                     ## vem do direcional
var _lugar := Vector2.ZERO
var _giro := 0.0
var _pose := 0.0
var _anda := false
var _forca := 0.0
var _piscar := 30
var _player: AnimationPlayer
var _corpo: Node3D
var _partes: Dictionary[String, MeshInstance3D] = {}


func montar(onde: Vector2) -> void:
	_lugar = onde
	_corpo = (load("res://arte/personagem.glb") as PackedScene).instantiate()
	add_child(_corpo)
	for m: MeshInstance3D in _corpo.find_children("*", "MeshInstance3D", true, false):
		m.material_override = Materiais.fresca()
		m.set_instance_shader_parameter(&"vivo", 1.0)
		_partes[String(m.name)] = m
	_player = _corpo.find_children("*", "AnimationPlayer", true, false)[0]
	_player.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	_player.play(&"parado")
	_trocar_rosto(false)
	Compasso.bateu.connect(_bateu)
	position = Vector3(onde.x, 0, onde.y)


## Poe em outro lugar, olhando para a frente.
func levar(onde: Vector2) -> void:
	_lugar = cenario.livre(onde)
	_giro = 0.0
	position = Vector3(_lugar.x, 0, _lugar.y)


func _process(delta: float) -> void:
	var forca := direcao.limit_length(1.0)
	_forca = forca.length()
	_anda = _forca > 0.12
	if _anda:
		_lugar = cenario.andar(_lugar, _lugar + forca * VELOCIDADE * delta)
	if not em_passos:
		position = Vector3(_lugar.x, 0, _lugar.y)


func _bateu(_n: int) -> void:
	var nome := &"andar" if _anda else &"parado"
	if _player.current_animation != nome:
		_player.play(nome)
		_pose = 0.0
	else:
		# mais rapido, pula poses em vez de bater mais vezes: o ritmo do stop motion nao muda
		var ritmo := maxf(0.6, _forca * VELOCIDADE / PASSADA) if _anda else 1.0
		_pose += ritmo * POSES_POR_SEGUNDO / Compasso.por_segundo
	# cai sempre no meio da pose, longe da emenda entre duas chaves
	_player.seek(fmod((floorf(_pose) + 0.5) / POSES_POR_SEGUNDO, _player.current_animation_length), true)
	if _anda:
		_giro = lerp_angle(_giro, atan2(direcao.x, direcao.y), 0.55)
	_corpo.rotation.y = _giro
	if em_passos:
		position = Vector3(_lugar.x, 0, _lugar.y)
	_piscar -= 1
	if _piscar == 1:
		_trocar_rosto(true)
	elif _piscar < 0:
		_trocar_rosto(false)
		_piscar = randi_range(20, 50)


func _trocar_rosto(fechado: bool) -> void:
	for par: Array in [["Olhos_abertos", not fechado], ["Olhos_fechados", fechado], ["Boca_sorriso", true], ["Boca_aberta", false]]:
		if _partes.has(par[0]):
			_partes[par[0]].visible = par[1]
