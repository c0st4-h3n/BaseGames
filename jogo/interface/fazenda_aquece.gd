class_name FazendaAquece
extends Node
## Le as fotos de fundo, uma de cada vez, depois que o jogo ja abriu: quando a pessoa abre o caixote ou o construir,
## elas ja estao na memoria e a tela aparece sem engasgo. Quem abrir antes disso so espera pela que falta.

const ESPERA := 5.0                             ## segundos depois de abrir o jogo

var _ids: Array[String] = []
var _lendo := ""


func _init(ids: Array[String]) -> void:
	_ids = ids


func _ready() -> void:
	set_process(false)
	await get_tree().create_timer(ESPERA).timeout
	set_process(true)


func faltam() -> int:
	return _ids.size() + int(_lendo != "")


func _process(_delta: float) -> void:
	if _lendo != "":
		if ResourceLoader.load_threaded_get_status(_lendo) == ResourceLoader.THREAD_LOAD_IN_PROGRESS:
			return
		var foto := ResourceLoader.load_threaded_get(_lendo)
		if foto != null:
			Acervo.figura(_lendo.get_file().get_basename())     # agora ja esta lida: so guarda
		_lendo = ""
	if _ids.is_empty():
		queue_free()
		return
	var c := "res://interface/fotos/%s.png" % _ids.pop_front()
	if ResourceLoader.exists(c) and ResourceLoader.load_threaded_request(c) == OK:
		_lendo = c
