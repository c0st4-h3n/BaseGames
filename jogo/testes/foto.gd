extends Node
## Tira fotos da cena para conferencia. Precisa de tela (xvfb-run serve).
## Uso: godot --path jogo res://testes/foto.tscn -- saida=/tmp/a.png quadros=40 noite=1 andar=1,0 painel=1 aperto=12

func _ready() -> void:
	Salvamento.pasta = "user://foto_%d/" % OS.get_process_id()   # partida nova a cada foto
	DirAccess.make_dir_recursive_absolute(Salvamento.pasta)
	var a := {}
	for x in OS.get_cmdline_user_args():
		var kv := x.split("=")
		a[kv[0]] = kv[1]
	var jogo: Node3D = load("res://prova/cena.tscn" if a.has("prova") else "res://principal.tscn").instantiate()
	add_child(jogo)
	await get_tree().process_frame
	if a.has("noite"):
		jogo._relogio = 0.0
		jogo.aplicar(&"noite", true)
		jogo.aplicar(&"brilho", true)
	for o: Array in Tela.OPCOES:
		if o[0] != &"noite" and a.has(String(o[0])):
			jogo.aplicar(o[0], str_to_var(a[String(o[0])]))
	if a.has("painel"):
		(jogo.tela._abrir.get_child(1) as Button).pressed.emit()
	if a.has("resultado"):
		var p := Prova.new()
		for i in Prova.CASOS.size():
			p.resultados.append({fps = 58.2 - i * 3, lentos = 0.1 * i, pior = 31.0 + i, gpu = 9.4, quadros = 460, hz = 60})
		jogo.tela.mostrar_resultado(p.veredito(), p.tabela(), p.relatorio(Vector2i(2400, 1080)))
	if a.has("andar"):
		var d: PackedStringArray = a.andar.split(",")
		for par: Array in [["ui_right", float(d[0])], ["ui_left", -float(d[0])], ["ui_down", float(d[1])], ["ui_up", -float(d[1])]]:
			if par[1] > 0.0:
				Input.action_press(par[0], par[1])
	# no jogo: em=x,y poe o heroi ali; olha=x,y vira; mao=milho escolhe; age=1 aperta o botao; abre=caixote|pausa|pergunta; hora=0.8
	if a.has("dica"):
		# adianta a dica ate um passo: dica=abriu
		for f: Array in Guia.PASSOS:
			if f[0] == StringName(a.dica):
				break
			jogo.guia.feitos[f[0]] = 9
	if a.has("em"):
		jogo.heroi.levar(_par(a.em))
		jogo.ambiente.seguir(jogo.heroi.position, -1.0)
	if a.has("olha"):
		var o := _par(a.olha)
		jogo.heroi._giro = atan2(o.x, o.y)
	if a.has("mao"):
		jogo._escolher(a.mao)
	if a.has("roca"):
		# uma roca com tudo que existe, em todas as idades
		var m: Mundo = jogo.mundo
		m.economia.terra = 36
		m.economia.moedas = 146
		var k := 0
		for c in m.ajustes.cultivos:
			for idade in c.dias + 1:
				for vez in 2:
					var q := Vector2i(17 + k % 6, 12 + k / 6)
					k += 1
					m.abrir(q)
					m.cultivos.canteiros[q] = {cultivo = c.id, idade = idade, molhado = vez == 0}
			m.economia.sementes[c.id] = 7
			m.economia.mochila[c.id] = 3
		for x in 4:
			m.abrir(Vector2i(17 + x, 15))
		m.mudou_bolsa.emit()
		for f: Array in Guia.PASSOS:
			jogo.guia.feitos[f[0]] = 9
	if a.has("hora"):
		jogo.mundo.relogio.passos = int(float(a.hora) * 3000)
	if a.has("abre"):
		jogo.get(a.abre).callv("abrir", ["4 plantas estão com sede e não vão crescer.\nDormir assim mesmo?", "Vou regar", "Dormir"] if a.abre == "pergunta" else [])
		jogo._abriu_painel()
	if a.has("age"):
		await get_tree().process_frame
		await get_tree().process_frame
		jogo.hud.apertou.emit()
		if a.age == "1":
			jogo.hud.soltou.emit()
	var n := int(a.get("quadros", "20"))
	var fotos := int(a.get("fotos", "1"))
	if a.has("perto"):
		jogo.set_process(false)
		var c: Camera3D = jogo.ambiente.camera
		var q: PackedStringArray = a.perto.split(",")
		c.fov = float(q[2]); c.position += Vector3(float(q[0]), 0, float(q[1]))
	for k in fotos:
		for i in n:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var nome: String = a.saida if fotos == 1 else (a.saida as String).replace(".png", "_%02d.png" % k)
		get_viewport().get_texture().get_image().save_png(nome)
	print("GPU %s | %s | desenhos %d | triangulos %d" % [RenderingServer.get_video_adapter_name(), RenderingServer.get_current_rendering_method(),
		RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)])
	get_tree().quit()


func _par(t: String) -> Vector2:
	var p := t.split(",")
	return Vector2(float(p[0]), float(p[1]))
