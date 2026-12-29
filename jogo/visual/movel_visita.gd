class_name MovelVisita
extends Node3D
## Um vizinho de visita dentro da casa: sentado, ou em pe perto da mesa. Troca de pose com o `Compasso`.

var id := ""
var sentado_em := Casa.NADA
var _player: AnimationPlayer
var _nome := &""
var _k := 0


## Falso quando o vizinho ainda nao tem corpo.
func montar(quem: String) -> bool:
	id = quem
	var c := "res://arte/moradores/%s.glb" % quem
	if not ResourceLoader.exists(c):
		return false
	var cena: Node3D = (load(c) as PackedScene).instantiate()
	add_child(cena)
	var roupa := Color(Vizinho.ficha_de(quem).get("roupa", "#ffffff") as String)
	for m: MeshInstance3D in cena.find_children("*", "MeshInstance3D", true, false):
		m.material_override = Materiais.fresca()
		m.set_instance_shader_parameter(&"vivo", 1.0)
		m.set_instance_shader_parameter(&"tom", roupa)
		if String(m.name) in ["Olhos_fechados", "Boca_aberta"]:
			m.hide()
	_player = cena.find_children("*", "AnimationPlayer", true, false)[0]
	_player.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	return true


func sentar(onde: Vector2, giro: float, alto: float, q: Vector2i) -> void:
	sentado_em = q
	position = Vector3(onde.x, alto, onde.y)
	rotation.y = giro
	_tocar(&"sentar")


func ficar(onde: Vector2) -> void:
	position = Vector3(onde.x, 0.018, onde.y)
	_tocar(&"parado")


func _tocar(nome: StringName) -> void:
	_nome = nome if _player.has_animation(nome) else StringName(_player.get_animation_list()[0])
	_k = 0
	_player.play(_nome)
	mexer(0)


func mexer(n: int) -> void:
	_k += 1
	# de vez em quando conversa um pouco, e volta
	if sentado_em == Casa.NADA and _k % 96 == 60 and _player.has_animation(&"conversar"):
		_player.play(&"conversar")
	elif sentado_em == Casa.NADA and _k % 96 == 0:
		_player.play(_nome)
	var longa := _player.get_animation(_player.current_animation if _player.current_animation != "" else String(_nome)).length
	_player.seek(fposmod((_k + 0.5) / Boneco.POSES_POR_SEGUNDO, longa), true)
	for m in find_children("Olhos_*", "MeshInstance3D", true, false):
		m.visible = (m.name == "Olhos_fechados") == ((n + hash(id)) % 43 < 2)
