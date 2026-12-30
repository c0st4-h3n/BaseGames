class_name Personagem
extends Node3D
## Anda liso pelo mapa, mas o corpo troca de pose a 12 por segundo.

const VELOCIDADE := 3.0
const DEITADO := 0.95                           ## quanto o corpo se recosta na cama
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
var _corpo := Boneco.new()                      ## o corpo, a roupa e os gestos
var _acao := &""                                ## o que esta fazendo: cavar, plantar, regar, colher ou comemorar
var _ao_bater := Callable()
var _crava := 0                                 ## poses que a ferramenta ainda fica presa no alvo
var _ajeita := Vector2.ZERO                     ## onde ele quer estar quando a ferramenta encostar
var _segurando := ""                            ## malha na mao
var _conversando := false
var altura := Callable()                        ## altura do chao em cada ponto: esteira e cerca passam por baixo do pe
var _rumo := Vector2.INF                        ## andando sozinho ate aqui: a porta, a cama
var _chegou := Callable()
var _pousado := false                           ## sentado ou parado num gesto, ate alguem empurrar o direcional
var _volta := Vector2.ZERO                      ## onde estava em pe antes de sentar
var _silhueta: Silhueta                         ## a parte dele que uma casa tampa


func montar(onde: Vector2) -> void:
	_lugar = onde
	add_child(_corpo)
	_corpo.massa = Materiais.marcada()
	_corpo.montar()
	_silhueta = Silhueta.new(_corpo.cobrir)
	_mostrar_na_mao("Enxada")
	_trocar_rosto(false)
	Compasso.bateu.connect(_bateu)
	position = Vector3(onde.x, 0, onde.y)


## Veste a aparencia escolhida (os campos de `Aparencia`).
func vestir(aparencia: Dictionary) -> void:
	_corpo.vestir(aparencia)


## Veste a aparencia da pessoa agora e toda vez que ela mudar.
func usar(a: Aparencia) -> void:
	var trocar := func() -> void: vestir(Boneco.de(a))
	a.mudou.connect(trocar)
	trocar.call()


## O boneco sabe fazer este gesto?
func tem(gesto: StringName) -> bool:
	return _corpo.tem(gesto)


## Dentro de casa ele fica do tamanho dos moveis.
func encolher(quanto: float) -> void:
	_corpo.scale = Vector3.ONE * quanto


## Anda sozinho, em linha reta e sem esbarrar, ate `para`. Quem esta passeando esta ocupado.
func passear(para: Vector2, chegou := Callable()) -> void:
	_acao = &""
	_ao_bater = Callable()
	_pousado = false
	_rumo = para
	_chegou = chegou
	_mostrar_na_mao("")


## Fica num gesto (sentar, comer, dancar) neste lugar, virado para `giro`. Empurrar o direcional levanta.
func pousar(gesto: StringName, onde: Vector2, giro: float, alto := 0.0) -> void:
	_rumo = Vector2.INF
	_acao = &""
	if not _pousado:
		_volta = _lugar
	_pousado = true
	_lugar = onde
	_giro = giro
	_corpo.rotation.y = giro
	_corpo.position.y = alto
	position = Vector3(onde.x, 0, onde.y)
	_mostrar_na_mao("")
	_pose = 0.0
	_corpo.tocar(gesto)


## Recostado no travesseiro, com os pes em `pes`, virados para `giro`, e o olho fechado. `alto` = altura do colchao.
## Esticado, a cabeca entraria na parede: a cama tem um metro.
func deitar(pes: Vector2, alto: float, giro := 0.0) -> void:
	pousar(&"parado", pes, giro, alto)
	_corpo.rotation.x = -DEITADO
	_trocar_rosto(true)
	_piscar = 9999


func pousado() -> bool:
	return _pousado


## Sai de onde estava sentado e volta para o chao de antes.
func levantar() -> void:
	if not _pousado:
		return
	_pousado = false
	_de_pe()
	_lugar = cenario.livre(_volta)
	position = Vector3(_lugar.x, 0, _lugar.y)
	_corpo.position.y = altura.call(_lugar) if altura.is_valid() else 0.0
	_pose = 0.0
	_mostrar_na_mao(_segurando)
	_corpo.tocar(&"parado")


func _de_pe() -> void:
	_corpo.rotation.x = 0.0
	_corpo.position.y = 0.0
	_piscar = mini(_piscar, 30)
	_trocar_rosto(false)


## Poe em outro lugar, olhando para a frente.
func levar(onde: Vector2) -> void:
	_rumo = Vector2.INF
	if _pousado:
		_pousado = false
		_de_pe()
	_lugar = cenario.livre(onde)
	if cenario.dentro(_lugar):
		_lugar = cenario.vaga(onde)
	_giro = 0.0
	_corpo.rotation.y = 0.0
	position = Vector3(_lugar.x, 0, _lugar.y)


## Faz uma acao virado para `alvo`. `ao_bater` roda na pose em que a enxada (ou a mao, ou a agua) encosta.
## `longe` = [menor, maior] distancia ate o alvo; cada ferramenta tem a dela. `pesa` = poses a mais com ela cravada, para o golpe ter peso.
func agir(acao: StringName, alvo: Vector2, na_mao: String, ao_bater: Callable, longe := BOM_DE_AGIR, pesa := 0) -> void:
	levantar()
	_acao = acao if _corpo.tem(acao) else &"parado"
	_ao_bater = ao_bater
	_crava = pesa
	_pose = 0.0
	_anda = false
	var d := alvo - _lugar
	_ajeita = _lugar
	if acao != &"comemorar":
		var rumo := d.normalized() if d.length() > 0.2 else frente()
		_giro = atan2(rumo.x, rumo.y)
		# meio passo para a frente ou para tras, para a mao cair no lugar certo e o corpo nao tapar o canteiro
		_ajeita = cenario.livre(alvo - rumo * clampf(d.length() if d.length() > 0.2 else 0.0, longe.x, longe.y))
	else:
		_giro = 0.0
	_corpo.rotation.y = _giro
	_mostrar_na_mao(na_mao)
	_trocar_rosto(false, _acao == &"comemorar")
	# a primeira pose entra ja, sem esperar a proxima batida: o toque tem que responder na hora
	_corpo.tocar(_acao)


func ocupado() -> bool:
	return _acao != &"" or _rumo != Vector2.INF


func acao() -> StringName:
	return _acao


func lugar() -> Vector2:
	return _lugar


func frente() -> Vector2:
	return Vector2(sin(_giro), cos(_giro))


## O que ele carrega quando nao esta agindo: Enxada, Regador, Saquinho ou nada.
func segurar(malha: String) -> void:
	_segurando = malha
	if not ocupado() and not _pousado:
		_mostrar_na_mao(malha)


func _mostrar_na_mao(malha: String) -> void:
	_corpo.na_mao("" if _conversando and _acao == &"" else malha)


## Conversa olhando para o vizinho, meio de lado para a camera, e com a enxada guardada. `Vector2.INF` = acabou a conversa.
func conversar(com: Vector2) -> void:
	_conversando = com != Vector2.INF
	if _conversando:
		_giro = clampf(atan2(com.x - _lugar.x, com.y - _lugar.y) * 0.75, -1.4, 1.4) # nunca de costas para quem joga
	if not ocupado() and not _pousado:
		_mostrar_na_mao(_segurando)


func _process(delta: float) -> void:
	if _rumo != Vector2.INF:
		_passear(delta)
		return
	if _pousado:
		if direcao.length() > 0.12:
			levantar()
		return
	if altura.is_valid():
		_corpo.position.y = move_toward(_corpo.position.y, altura.call(_lugar), 4.5 * delta)
	_forca = direcao.limit_length(1.0).length()
	if _acao != &"":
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


func _passear(delta: float) -> void:
	var d := _rumo - _lugar
	_forca = 0.72
	_anda = d.length() > 0.04
	if _anda:
		direcao = d.normalized() * _forca
		_lugar = _lugar.move_toward(_rumo, VELOCIDADE * _forca * delta)
		if not em_passos:
			position = Vector3(_lugar.x, 0, _lugar.y)
		return
	_rumo = Vector2.INF
	direcao = Vector2.ZERO
	_mostrar_na_mao(_segurando)
	var pronto := _chegou
	_chegou = Callable()
	if pronto.is_valid():
		pronto.call()


## Quanto do corpo uma casa, uma maquina ou o que for grande esconde da camera, de 0 a 1.
func escondido() -> float:
	var olho := get_viewport().get_camera_3d() if is_inside_tree() and is_visible_in_tree() else null
	if olho == null or cenario == null or not cenario.is_visible_in_tree():
		return 0.0
	return cenario.escondido.quanto(_corpo.global_position, olho.global_position, _corpo.scale.y)


func _bateu(_n: int) -> void:
	_silhueta.bateu(escondido())
	var passo := POSES_POR_SEGUNDO / Compasso.por_segundo
	if _pousado:
		_pose += passo
		_corpo.pose(_pose)
		_piscando()
		return
	if _acao != &"" and _crava > 0 and _pose >= CONTATO:
		_crava -= 1
		return
	if _acao != &"":
		_pose += passo
		if _pose >= CONTATO and _ao_bater.is_valid():
			var bate := _ao_bater
			_ao_bater = Callable()
			bate.call()
		if _pose >= _corpo.poses():
			_largar()
		else:
			_corpo.pose(_pose)
			if em_passos:
				position = Vector3(_lugar.x, 0, _lugar.y)
			return
	var nome := &"andar" if _anda else &"parado"
	if _corpo.tocando() != nome:
		_corpo.tocar(nome)
		_pose = 0.0
	else:
		# mais rapido, pula poses em vez de bater mais vezes: o ritmo do stop motion nao muda
		var antes := _pose
		_pose += passo * (maxf(0.6, _forca * VELOCIDADE / PASSADA) if _anda else 1.0)
		if _anda and floori(_pose / 6.0) != floori(antes / 6.0):   # dois pes por volta de 12 poses
			Som.tocar("passo", -7.0, 0.12)
	_corpo.pose(_pose)
	if _anda:
		_giro = lerp_angle(_giro, atan2(direcao.x, direcao.y), 0.55)
	_corpo.rotation.y = _giro
	if em_passos:
		position = Vector3(_lugar.x, 0, _lugar.y)
	_piscando()


func _piscando() -> void:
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
	_corpo.rosto(fechado, rindo)
