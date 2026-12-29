extends Node3D
## Poe pecas soltas lado a lado, no material do jogo, para olhar de perto. So para conferencia.
## godot --path jogo res://testes/foto_pecas.tscn -- saida=/tmp/a.png pecas=Galinha_0,Galinha_1 passo=1.2 colunas=8


func _ready() -> void:
	var a := {}
	for x in OS.get_cmdline_user_args():
		a[x.get_slice("=", 0)] = x.get_slice("=", 1)
	var amb := Ambiente.new()
	add_child(amb)
	amb.montar(PackedVector3Array())
	amb.noite = float(a.get("noite", 0))
	var passo := float(a.get("passo", 1.5))
	var colunas := int(a.get("colunas", 8))
	var k := 0
	for p: String in a.pecas.split(","):
		var no := MeshInstance3D.new()
		no.mesh = Acervo.malha(p)
		no.material_override = Materiais.fresca()
		no.position = Vector3(k % colunas * passo, 0, k / colunas * passo * 1.3)
		add_child(no)
		k += 1
	var c := Vector2((mini(k, colunas) - 1) * passo * 0.5, (k - 1) / colunas * passo * 0.65)
	amb._levar(c, colunas * passo * 1.05, deg_to_rad(float(a.get("incl", 43))), -1.0, 1.0)
	for i in 12:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(a.saida)
	get_tree().quit()
