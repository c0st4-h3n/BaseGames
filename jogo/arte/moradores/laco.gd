@tool
extends EditorScenePostImport
## Roda na importacao de cada morador: diz quais animacoes voltam ao comeco. Pelo .import, a Godot escreveria 14 mil linhas por bicho.

const LACOS := ["parado", "andar", "conversar", "trabalhar", "comer", "dancar", "sentar"]


func _post_import(cena: Node) -> Object:
	for ap: AnimationPlayer in cena.find_children("*", "AnimationPlayer", true, false):
		for nome in ap.get_animation_list():
			ap.get_animation(nome).loop_mode = Animation.LOOP_LINEAR if nome in LACOS else Animation.LOOP_NONE
	return cena
