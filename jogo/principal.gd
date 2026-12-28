extends Node3D
## A prova do Marco 0: uma fazenda, um personagem, os Ressecados e um medidor.

const SEMENTE := 2027
const TORROES_EM := 0.22                        ## parte do enxame que e Torrao (4 de 18)

var cenario := Cenario.new()
var ambiente := Ambiente.new()
var heroi := Personagem.new()
var vaca := Vaca.new()
var ressecados := Ressecados.new()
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


func _ready() -> void:
	add_child(cenario)
	cenario.montar()
	add_child(ambiente)
	ambiente.montar(cenario.lampioes)
	heroi.cenario = cenario
	add_child(heroi)
	var p: Array = cenario.dados.personagem
	heroi.montar(cenario.livre(Vector2(p[0], p[1])))
	add_child(vaca)
	vaca.montar()
	var v: Array = cenario.dados.vaca
	vaca.position = Vector3(v[0], 0, v[1])
	vaca.rotation.y = v[2]
	cenario.barreiras.append({centro = Vector2(v[0], v[1]), meia = Vector2(0.5, 0.95), giro = float(v[2])})
	add_child(ressecados)
	ressecados.montar(80)
	add_child(tela)
	tela.mudou.connect(aplicar)
	tela.pediu_medicao.connect(_comecar_prova)
	tela.cancelou.connect(_parar_prova)
	for o: Array in Tela.OPCOES:
		aplicar(o[0], o[3][o[4]])
	ambiente.seguir(heroi.position, -1.0)
	RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), true)


func _process(delta: float) -> void:
	heroi.direcao = Input.get_vector(&"ui_left", &"ui_right", &"ui_up", &"ui_down")
	ambiente.seguir(heroi.position, delta)
	# relogio de verdade: o delta da Godot e suavizado e esconderia os engasgos
	var agora := Time.get_ticks_usec()
	var ms := (agora - _antes) / 1000.0
	_antes = agora
	_medidor.anotar(ms, RenderingServer.viewport_get_measured_render_time_gpu(get_viewport().get_viewport_rid()))
	_relogio += delta
	if _prova != null:
		_medir()
		return
	_aviso += delta
	if _aviso >= 0.5:
		var r := _medidor.resumo()
		tela.mostrar_quadros(r.fps, 1000.0 / maxf(r.fps, 0.001))
		_medidor = Medidor.new()
		_aviso = 0.0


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
			vp.scaling_3d_scale = valor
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
	ressecados.enxame = Enxame.new(quantos - torroes, torroes, SEMENTE, cenario.plantas, cenario.maquinas, Rect2(-7.0, -4.0, 16.0, 10.5))


# ------------------------------------------------------------------ medicao automatica
func _comecar_prova() -> void:
	_guardado = valores.duplicate()
	_prova = Prova.new()
	_situar(0)




func _situar(i: int) -> void:
	_caso = i
	var s := Prova.situacao(i)
	for o: StringName in s:
		aplicar(o, s[o])
	_relogio = 0.0
	_medidor = Medidor.new()
	tela.medindo("Medindo %d de %d: %s" % [i + 1, Prova.CASOS.size(), (Prova.CASOS[i][0] as String).strip_edges()])


func _medir() -> void:
	if _relogio < Prova.AQUECER:
		_medidor = Medidor.new()
		return
	if _relogio < Prova.AQUECER + Prova.MEDIR:
		return
	var r := _medidor.resumo()
	_prova.resultados.append(r)
	tela.mostrar_quadros(r.fps, 1000.0 / maxf(r.fps, 0.001))
	if _caso + 1 < Prova.CASOS.size():
		_situar(_caso + 1)
		return
	var feita := _prova
	_parar_prova()
	tela.mostrar_resultado(feita.veredito(), feita.tabela(), feita.relatorio(DisplayServer.window_get_size(), DisplayServer.screen_get_refresh_rate()))


func _parar_prova() -> void:
	if _prova == null:
		return
	_prova = null
	tela.medindo("")
	for o: StringName in _guardado:
		aplicar(o, _guardado[o])


func _notification(o_que: int) -> void:
	# sair do app no meio estragaria a conta
	if o_que == NOTIFICATION_APPLICATION_PAUSED:
		_parar_prova()
