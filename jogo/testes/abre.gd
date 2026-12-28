extends SceneTree
## Roda em cima do que esta DENTRO do APK: abre como o celular abre e confere que caiu na fazenda, nao no teste de velocidade.
## Ja aconteceu: tudo certo no projeto, e o APK abrindo a cena errada.

func _initialize() -> void:
	_ver.call_deferred()


func _ver() -> void:
	change_scene_to_file(ProjectSettings.get_setting("application/run/main_scene"))
	for i in 30:
		await process_frame
	var s: Script = current_scene.get_script()
	var certo: bool = s.resource_path == "res://principal.gd" and current_scene.get("mundo") is Mundo and current_scene.hud.visible
	print("ABRIU %s em %s, versao %s" % ["CERTO" if certo else "ERRADO", s.resource_path, ProjectSettings.get_setting("application/config/version")])
	quit()
