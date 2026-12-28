extends Node
## Toca os sons pelo nome do arquivo em res://som. Se faltar um, o jogo segue sem ele.

const VOZES := 12                               ## quantos sons ao mesmo tempo
const VARIOS := {passo = 3, cavar = 2, colher = 3} ## nomes com mais de uma gravacao: passo_1, passo_2...

var _vozes: Array[AudioStreamPlayer] = []
var _musica: Array[AudioStreamPlayer] = []      ## duas, para uma entrar enquanto a outra sai
var _ambiente: Array[AudioStreamPlayer] = []
var _lacos: Dictionary[String, AudioStreamPlayer] = {}
var _guardados: Dictionary[String, AudioStream] = {}
var _ultimo: Dictionary[String, int] = {}       ## quando cada som tocou, para nao empilhar vinte iguais
var _qual := {musica = "", ambiente = ""}


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	for nome: String in ["Efeitos", "Musica"]:
		AudioServer.add_bus()
		AudioServer.set_bus_name(AudioServer.bus_count - 1, nome)
	for i in VOZES:
		_vozes.append(_tocador(&"Efeitos"))
	for i in 2:
		_musica.append(_tocador(&"Musica"))
		_ambiente.append(_tocador(&"Efeitos"))


func _tocador(canal: StringName) -> AudioStreamPlayer:
	var t := AudioStreamPlayer.new()
	t.bus = canal
	add_child(t)
	return t


func ligar(canal: StringName, sim: bool) -> void:
	AudioServer.set_bus_mute(AudioServer.get_bus_index(canal), not sim)


## `volume` em decibeis. `varia` muda um pouco o tom a cada vez, para nao cansar.
func tocar(nome: String, volume := 0.0, varia := 0.06) -> void:
	var agora := Time.get_ticks_msec()
	if agora - _ultimo.get(nome, -1000) < 45:
		return
	_ultimo[nome] = agora
	var som := _pegar("%s_%d" % [nome, randi_range(1, VARIOS[nome])] if VARIOS.has(nome) else nome)
	if som == null:
		return
	var voz := _vozes[0]
	for v in _vozes:
		if not v.playing:
			voz = v
			break
		if v.get_playback_position() > voz.get_playback_position():
			voz = v
	voz.stream = som
	voz.volume_db = volume
	voz.pitch_scale = randf_range(1.0 - varia, 1.0 + varia)
	voz.play()


## Troca a musica com calma. Vazio para.
func musica(nome: String, segundos := 1.6) -> void:
	_trocar("musica", _musica, "musica_" + nome if nome != "" else "", segundos)


func ambiente(nome: String, segundos := 2.5) -> void:
	_trocar("ambiente", _ambiente, "ambiente_" + nome if nome != "" else "", segundos)


## Barulho que fica enquanto dura: moinho girando, forno aceso.
func laco(nome: String, ligado: bool, volume := -8.0) -> void:
	if not _lacos.has(nome):
		if not ligado:
			return
		var t := _tocador(&"Efeitos")
		t.stream = _pegar(nome)
		_lacos[nome] = t
	var t := _lacos[nome]
	t.volume_db = volume
	if ligado and not t.playing and t.stream != null:
		t.play()
	elif not ligado and t.playing:
		t.stop()


func _trocar(tipo: String, par: Array[AudioStreamPlayer], nome: String, segundos: float) -> void:
	if _qual[tipo] == nome:
		return
	_qual[tipo] = nome
	par.reverse()
	var entra := par[0]
	var sai := par[1]
	if sai.playing:
		var t := create_tween()
		t.tween_property(sai, "volume_db", -50.0, segundos)
		t.tween_callback(sai.stop)
	entra.stream = _pegar(nome) if nome != "" else null
	if entra.stream != null:
		entra.volume_db = -30.0
		entra.play()
		create_tween().tween_property(entra, "volume_db", 0.0, segundos)


func _exit_tree() -> void:
	for t in get_children():
		(t as AudioStreamPlayer).stop()


func _pegar(nome: String) -> AudioStream:
	if not _guardados.has(nome):
		_guardados[nome] = null
		for fim: String in ["wav", "ogg"]:
			var c := "res://som/%s.%s" % [nome, fim]
			if ResourceLoader.exists(c):
				_guardados[nome] = load(c)
	return _guardados[nome]
