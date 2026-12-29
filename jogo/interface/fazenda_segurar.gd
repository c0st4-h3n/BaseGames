class_name FazendaSegurar
extends Node
## Um toque faz uma vez. Dedo parado repete, cada vez mais depressa, com o som subindo. Arrastar rola a lista e nao conta.

const ESPERA := 0.4                             ## segundos ate comecar a repetir
const PRIMEIRO := 0.17
const MENOR := 0.05
const CRESCE := 9                               ## a cada tantas voltas, uma unidade a mais por vez
const ESCALA := [0, 2, 4, 7, 9, 12, 14, 16, 19, 21, 24] ## semitons
const ESQUECE := 900                            ## milissegundos parado ate o som voltar para o comeco

var _botao: Button
var _faz := Callable()                          ## (quantos) -> bool; falso para de repetir
var _espera := 0.0
var _vezes := 0
var _repetiu := false
var _degrau := 0
var _tocou := 0
var _voz := AudioStreamPlayer.new()
var _nome := ""


func _init(som := "moeda") -> void:
	_nome = som


func _ready() -> void:
	_voz.bus = &"Efeitos"
	_voz.max_polyphony = 4
	_voz.volume_db = -3.0
	var c := "res://som/%s.wav" % _nome
	if ResourceLoader.exists(c):
		_voz.stream = load(c)
	add_child(_voz)
	set_process(false)


func ligar(b: Button, faz: Callable) -> void:
	b.button_down.connect(func() -> void:
		_botao = b
		_faz = faz
		_espera = ESPERA
		_vezes = 0
		_repetiu = false
		set_process(true))
	b.pressed.connect(func() -> void:
		if not _repetiu:
			faz.call(1))


## Uma nota acima da ultima, se foi agora ha pouco.
func nota() -> void:
	var agora := Time.get_ticks_msec()
	_degrau = mini(_degrau + 1, ESCALA.size() - 1) if agora - _tocou < ESQUECE else 0
	_tocou = agora
	Som.tocar(_nome, -80.0)                     # a principal toca este mesmo som sem subir: ocupa a vez dela
	_voz.pitch_scale = pow(2.0, ESCALA[_degrau] / 12.0)
	if _voz.stream != null:
		_voz.play()


func parar() -> void:
	_botao = null
	set_process(false)


func segurando() -> bool:
	return _botao != null and _repetiu


func _process(delta: float) -> void:
	# a lista que comeca a rolar solta o botao sem avisar: por isso olha todo quadro
	if not is_instance_valid(_botao) or not _botao.is_pressed() or not _botao.is_visible_in_tree():
		if is_instance_valid(_botao):           # sem isto ele engole o proximo `button_down`, e segurar de novo venderia um so
			_botao.notification(Control.NOTIFICATION_FOCUS_EXIT)
		parar()
		return
	_espera -= delta
	if _espera > 0.0:
		return
	_repetiu = true
	_vezes += 1
	_espera = maxf(PRIMEIRO * pow(0.92, _vezes), MENOR)
	if not _faz.call(1 + _vezes / CRESCE):
		parar()
