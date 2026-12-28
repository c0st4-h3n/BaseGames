class_name Personagem
extends Node3D
## Anda liso pelo mapa, mas o corpo troca de pose a 12 por segundo.

const VELOCIDADE := 3.0
const POSES_POR_SEGUNDO := 12.0                 ## como a animacao foi feita no Blender
const CONTATO := 2.0                            ## em toda acao, a pose em que encosta no alvo
const BOM_DE_AGIR := Vector2(0.66, 0.84)        ## metros ate o alvo em que o gesto alcanca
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
var _acao := &""                                ## o que esta fazendo: cavar, plantar, regar, colher ou comemorar
var _ao_bater := Callable()
var _ajeita := Vector2.ZERO                     ## onde ele quer estar quando a ferramenta encostar
var _segurando := ""                            ## malha na mao
var _partes: Dictionary[String, MeshInstance3D] = {}
var altura := Callable()                        ## altura do chao em cada ponto: esteira e cerca passam por baixo do pe


func montar(onde: Vector2) -> void:
	_lugar = onde
	_corpo = (load("res://arte/personagem.glb") as PackedScene).instantiate()
	add_child(_corpo)
	for m: MeshInstance3D in _corpo.find_children("*", "MeshInstance3D", true, false):
		m.material_override = Materiais.fresca()
		m.set_instance_shader_parameter(&"vivo", 1.0)
		_partes[String(m.name)] = m
	_mostrar_na_mao("Enxada")
	_player = _corpo.find_children("*", "AnimationPlayer", true, false)[0]
	_player.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	_player.play(&"parado")
	_trocar_rosto(false)
	Compasso.bateu.connect(_bateu)
	position = Vector3(onde.x, 0, onde.y)


## Poe em outro lugar, olhando para a frente.
func levar(onde: Vector2) -> void:
	_lugar = cenario.livre(onde)
	if cenario.dentro(_lugar):
		_lugar = cenario.vaga(onde)
	_giro = 0.0
	_corpo.rotation.y = 0.0
	position = Vector3(_lugar.x, 0, _lugar.y)


## Faz uma acao virado para `alvo`. `ao_bater` roda na pose em que a enxada (ou a mao, ou a agua) encosta.
func agir(acao: StringName, alvo: Vector2, na_mao: String, ao_bater: Callable) -> void:
	_acao = acao if _player.has_animation(acao) else &"parado"
	_ao_bater = ao_bater
	_pose = 0.0
	_anda = false
	var d := alvo - _lugar
	_ajeita = _lugar
	if acao != &"comemorar":
		var rumo := d.normalized() if d.length() > 0.2 else frente()
		_giro = atan2(rumo.x, rumo.y)
		# meio passo para a frente ou para tras, para a mao cair no lugar certo e o corpo nao tapar o canteiro
		_ajeita = cenario.livre(alvo - rumo * clampf(d.length() if d.length() > 0.2 else 0.0, BOM_DE_AGIR.x, BOM_DE_AGIR.y))
	else:
		_giro = 0.0
	_corpo.rotation.y = _giro
	_mostrar_na_mao(na_mao)
	_trocar_rosto(false, _acao == &"comemorar")
	# a primeira pose entra ja, sem esperar a proxima batida: o toque tem que responder na hora
	_player.play(_acao)
	_player.seek(0.5 / POSES_POR_SEGUNDO, true)


func ocupado() -> bool:
	return _acao != &""


func acao() -> StringName:
	return _acao


func lugar() -> Vector2:
	return _lugar


func frente() -> Vector2:
	return Vector2(sin(_giro), cos(_giro))


## O que ele carrega quando nao esta agindo: Enxada, Regador, Saquinho ou nada.
func segurar(malha: String) -> void:
	_segurando = malha
	if not ocupado():
		_mostrar_na_mao(malha)


func _mostrar_na_mao(malha: String) -> void:
	for n: String in ["Enxada", "Regador", "Saquinho"]:
		if _partes.has(n):
			_partes[n].visible = n == malha


func _process(delta: float) -> void:
	if altura.is_valid():
		_corpo.position.y = move_toward(_corpo.position.y, altura.call(_lugar), 4.5 * delta)
	_forca = direcao.limit_length(1.0).length()
	if ocupado():
		# depois que bateu, empurrar o direcional corta o resto da pose: ninguem espera a animacao acabar
		if _forca > 0.12 and _pose >= CONTATO + 2.0:
			_largar()
		else:
			if _pose < CONTATO and _lugar != _ajeita:
				_lugar = cenario.andar(_lugar, _lugar.move_toward(_ajeita, 4.2 * delta))
				if not em_passos:
					position = Vector3(_lugar.x, 0, _lugar.y)
			return
	_anda = _forca > 0.12
	if _anda:
		_lugar = cenario.andar(_lugar, _lugar + direcao.limit_length(1.0) * VELOCIDADE * delta)
	if not em_passos:
		position = Vector3(_lugar.x, 0, _lugar.y)


func _bateu(_n: int) -> void:
	var passo := POSES_POR_SEGUNDO / Compasso.por_segundo
	if ocupado():
		_pose += passo
		if _pose >= CONTATO and _ao_bater.is_valid():
			var bate := _ao_bater
			_ao_bater = Callable()
			bate.call()
		if _pose >= roundf(_player.current_animation_length * POSES_POR_SEGUNDO):
			_largar()
		else:
			_player.seek((floorf(_pose) + 0.5) / POSES_POR_SEGUNDO, true)
			if em_passos:
				position = Vector3(_lugar.x, 0, _lugar.y)
			return
	var nome := &"andar" if _anda else &"parado"
	if _player.current_animation != nome:
		_player.play(nome)
		_pose = 0.0
	else:
		# mais rapido, pula poses em vez de bater mais vezes: o ritmo do stop motion nao muda
		var antes := _pose
		_pose += passo * (maxf(0.6, _forca * VELOCIDADE / PASSADA) if _anda else 1.0)
		if _anda and floori(_pose / 6.0) != floori(antes / 6.0):   # dois pes por volta de 12 poses
			Som.tocar("passo", -7.0, 0.12)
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


func _largar() -> void:
	# se cortou antes de bater, a acao vale do mesmo jeito
	if _ao_bater.is_valid():
		var bate := _ao_bater
		_ao_bater = Callable()
		bate.call()
	_acao = &""
	_pose = 0.0
	_trocar_rosto(false)
	_mostrar_na_mao(_segurando)


func _trocar_rosto(fechado: bool, rindo := false) -> void:
	for par: Array in [["Olhos_abertos", not fechado], ["Olhos_fechados", fechado], ["Boca_sorriso", not rindo], ["Boca_aberta", rindo]]:
		if _partes.has(par[0]):
			_partes[par[0]].visible = par[1]
