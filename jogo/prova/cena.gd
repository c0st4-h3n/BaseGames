extends Node3D
## O teste de velocidade (nasceu no Marco 0): uma fazenda, um personagem, os Ressecados e um medidor.

const SEMENTE := 2027
const PARTIDA := Vector2(-1.2, 1.4)              ## onde a prova sempre comeca
const TORROES_EM := 0.22                        ## parte do enxame que e Torrao (4 de 18)

var cenario := Cenario.new()
var ambiente := Ambiente.new()
var heroi := Personagem.new()
var _vaca := MeshInstance3D.new()              ## a do Marco 0. Na fazenda o lugar dela e do cata-vento
var ressecados := Ressecados.new()
var enxame: Enxame
var tela := Tela.new()
var valores := {}
var _virar: Tween
var _medidor := Medidor.new()
var _prova: Prova
var _caso := 0
var _relogio := 0.0
var _aviso := 0.0
var _antes := Time.get_ticks_usec()
var _guardado := {}
var _lugar_antes := Vector2.ZERO
var _medindo := false


func _ready() -> void:
	Engine.max_fps = Folego.CHEIO               # igual ao jogo: sem limite o teste so servia para esquentar o celular
	add_child(cenario)
	cenario.montar()
	add_child(ambiente)
	ambiente.montar(cenario.lampioes)
	heroi.cenario = cenario
	add_child(heroi)
	var p: Array = cenario.dados.personagem
	heroi.montar(cenario.livre(Vector2(p[0], p[1])))
	var v: Array = cenario.dados.vaca
	var poses := Materiais.malhas("res://arte/vaca.glb")
	_vaca.material_override = Materiais.marcada()
	_vaca.set_instance_shader_parameter(&"vivo", 0.6)
	_vaca.position = Vector3(v[0], 0, v[1])
	_vaca.rotation.y = v[2]
	add_child(_vaca)
	Compasso.bateu.connect(func(n: int) -> void: _vaca.mesh = poses["parada_%d" % (n / 2 % poses.size())])
	cenario.barrar("Vaca", Vector2(v[0], v[1]), Vector2(0.5, 0.95), float(v[2]))
	add_child(ressecados)
	ressecados.montar(80)
	add_child(tela)
	tela.mudou.connect(aplicar)
	tela.pediu_medicao.connect(_comecar_prova)
	tela.cancelou.connect(_parar_prova)
	tela.pediu_volta.connect(_voltar)
	for o: Array in Tela.OPCOES:
		aplicar(o[0], o[3][o[4]])
	ambiente.seguir(heroi.position, -1.0)
	RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), true)


func _process(delta: float) -> void:
	# relogio de verdade: o delta da Godot e suavizado e esconderia os engasgos
	var agora := Time.get_ticks_usec()
	var ms := (agora - _antes) / 1000.0
	_antes = agora
	_relogio += delta
	if _prova != null:
		# na prova ele anda sozinho em circulo, sempre igual
		heroi.direcao = Vector2.from_angle(_relogio * 0.9) * 0.7
	else:
		# zona morta 0 aqui: o direcional ja tem a dele
		heroi.direcao = Input.get_vector(&"ui_left", &"ui_right", &"ui_up", &"ui_down", 0.0)
	ambiente.seguir(heroi.position, delta)
	ressecados.desenhar(enxame, enxame.correr(delta))
	_medidor.anotar(ms, RenderingServer.viewport_get_measured_render_time_gpu(get_viewport().get_viewport_rid()))
	if _prova != null:
		_medir()
		return
	_aviso += delta
	if _aviso >= 0.5:
		_mostrar(_medidor.resumo())
		_medidor = Medidor.new()
		_aviso = 0.0


func _mostrar(r: Dictionary) -> void:
	tela.mostrar_quadros(r.fps, r.gpu)


func aplicar(opcao: StringName, valor: Variant) -> void:
	valores[opcao] = valor
	tela.marcar(opcao, valor)
	var vp := get_viewport()
	match opcao:
		&"noite":
			if _virar:
				_virar.kill()
			if _prova != null or _relogio == 0.0:
				ambiente.noite = float(valor)
			else:
				_virar = create_tween()
				_virar.tween_property(ambiente, "noite", float(valor), 1.6).set_trans(Tween.TRANS_SINE)
		&"inimigos":
			_chamar(valor)
		&"desfoque":
			ambiente.desfoque(valor)
		&"sombra":
			ambiente.sol.shadow_enabled = valor
		&"brilho":
			ambiente.brilho(valor)
		&"suavizar":
			vp.msaa_3d = valor as Viewport.MSAA
		&"nitidez":
			vp.scaling_3d_scale = valor * Folego.nitidez(0, get_window().size.y)      # 100% e o normal do jogo
		&"mato":
			for g in cenario.rasteiro:
				g.visible = valor
		&"mexida":
			RenderingServer.global_shader_parameter_set(&"massa_mexida", valor)
		&"poses":
			Compasso.por_segundo = valor
		&"passos":
			heroi.em_passos = valor
			ressecados.em_passos = valor


func _chamar(quantos: int) -> void:
	var torroes := roundi(quantos * TORROES_EM)
	enxame = Enxame.new(quantos - torroes, torroes, SEMENTE, cenario.plantas, cenario.maquinas, Rect2(-7.0, -4.0, 16.0, 10.5))


# ------------------------------------------------------------------ medicao automatica
func _comecar_prova() -> void:
	if _prova != null:
		return
	_guardado = valores.duplicate()
	_lugar_antes = Vector2(heroi.position.x, heroi.position.z)
	_prova = Prova.new()
	_situar(0)


func _situar(i: int) -> void:
	_caso = i
	var s := Prova.situacao(i)
	for o: StringName in s:
		aplicar(o, s[o])
	heroi.levar(PARTIDA)
	ambiente.seguir(heroi.position, -1.0)
	_relogio = 0.0
	_medindo = false
	tela.medindo("Medindo %d de %d: %s" % [i + 1, Prova.CASOS.size(), Prova.CASOS[i][0]])


func _medir() -> void:
	if not _medindo:
		if _relogio >= Prova.AQUECER * Prova.pressa:
			_medindo = true
			_medidor = Medidor.new()
		return
	if _relogio < (Prova.AQUECER + Prova.CASOS[_caso][2]) * Prova.pressa:
		return
	var r := _medidor.resumo()
	r.hz = roundi(DisplayServer.screen_get_refresh_rate())
	_prova.resultados.append(r)
	_mostrar(r)
	if _caso + 1 < Prova.CASOS.size():
		_situar(_caso + 1)
		return
	var feita := _prova
	_parar_prova()
	var texto := feita.relatorio(DisplayServer.window_get_size())
	var arquivo := FileAccess.open(Prova.GUARDADO, FileAccess.WRITE)
	if arquivo:
		arquivo.store_string(texto)
	tela.mostrar_resultado(feita.veredito(), feita.tabela(), texto)


func _parar_prova() -> void:
	if _prova == null:
		return
	_prova = null
	tela.medindo("")
	for o: StringName in _guardado:
		aplicar(o, _guardado[o])
	heroi.levar(_lugar_antes)
	ambiente.seguir(heroi.position, -1.0)


func _notification(o_que: int) -> void:
	match o_que:
		NOTIFICATION_APPLICATION_PAUSED, NOTIFICATION_APPLICATION_FOCUS_OUT:
			# sair do jogo ou puxar as notificacoes no meio estragaria a conta
			if _prova != null and OS.has_feature("mobile"):
				_interromper()
		NOTIFICATION_WM_GO_BACK_REQUEST:
			if _prova != null:
				_parar_prova()
			elif not tela.voltar():
				_voltar()


func _voltar() -> void:
	# desfaz o que o teste mexeu e que vale para o jogo inteiro
	get_viewport().msaa_3d = Viewport.MSAA_2X
	get_viewport().scaling_3d_scale = 1.0
	RenderingServer.global_shader_parameter_set(&"massa_mexida", 1.0)
	Compasso.trocar_cena("res://principal.tscn")


func _interromper() -> void:
	_parar_prova()
	tela.mostrar_resultado("Teste interrompido", [], "")
