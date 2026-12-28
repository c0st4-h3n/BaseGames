extends "res://testes/jogo_base.gd"
## Calor e bateria: quando o jogo desenha menos, quando volta, e o que faz se o aparelho nao conta a temperatura.


## Faz o papel do PowerManager e do BatteryManager do Android.
class Aparelho extends RefCounted:
	var grau: Variant = 0
	var carga: Variant = 80
	var tomada := false
	var perguntas := 0
	var tem := true

	func has_java_method(_nome: StringName) -> bool:
		return tem

	func getCurrentThermalStatus() -> Variant:
		perguntas += 1
		return grau

	func getIntProperty(_qual: int) -> Variant:
		return carga

	func isCharging() -> bool:
		return tomada


func _segundos(f: Folego, s: float, mexendo := true) -> void:
	for i in roundi(s * 10.0):
		f.passar(0.1, mexendo)


func teste_parado_economiza() -> void:
	var f := Folego.new()
	f.passar(0.1, true)
	_igual(Engine.max_fps, 60, "mexendo")
	_segundos(f, 2.5, false)
	_igual(Engine.max_fps, 60, "uma paradinha nao muda nada")
	_segundos(f, 1.0, false)
	_igual(Engine.max_fps, 30, "parado")
	f.passar(0.1, true)
	_igual(Engine.max_fps, 60, "tocou, volta na hora")
	_certo("o aparelho não conta" in f.texto(), "sem Android: " + f.texto())


func teste_esquenta_e_esfria() -> void:
	var a := Aparelho.new()
	var f := Folego.new()
	var avisos := [0]
	f.mudou.connect(func() -> void: avisos[0] += 1)
	f.usar(a, a)
	_igual(avisos[0], 0, "abriu frio")
	var normal := f.escala(0, 1268.0)
	a.grau = 1
	_segundos(f, 10.5)
	_certo(f.escala(0, 1268.0) < normal, "morno: menos pontos")
	_igual(Engine.max_fps, 60, "morno ainda anda liso")
	a.grau = 3
	_segundos(f, 10.5)
	_igual(Engine.max_fps, 30, "quente: 30 mesmo mexendo")
	a.grau = 0
	_segundos(f, 45.0)
	_igual(Engine.max_fps, 30, "espera esfriar de verdade")
	_segundos(f, 30.0)
	_igual(Engine.max_fps, 60, "esfriou")
	_igual(f.escala(0, 1268.0), normal, "nitidez de volta")
	_igual(avisos[0], 3, "avisou so quando mudou")
	_certo(a.perguntas <= 11, "perguntou %d vezes em 96 s" % a.perguntas)
	a.carga = 74
	_segundos(f, 10.5)
	_certo("abriu em 0, chegou a 3" in f.texto() and "80% para 74%" in f.texto() and not "tomada" in f.texto(), f.texto())


## Vai e volta de temperatura nao pode ficar trocando a cara do jogo.
func teste_nao_fica_piscando() -> void:
	var a := Aparelho.new()
	var f := Folego.new()
	var avisos := [0]
	f.mudou.connect(func() -> void: avisos[0] += 1)
	f.usar(a, a)
	for i in 20:
		a.grau = 1 - i % 2
		_segundos(f, 10.1)
	_igual(avisos[0], 1, "mudou uma vez so")


func teste_aparelho_que_nao_ajuda() -> void:
	var f := Folego.new()
	f.usar(null, null)
	_segundos(f, 12.0)
	var velho := Aparelho.new()
	velho.tem = false
	f.usar(velho, velho)
	_segundos(f, 12.0)
	_igual(velho.perguntas, 0, "Android 9 nao tem a pergunta")
	var estranho := Aparelho.new()
	estranho.grau = null
	estranho.carga = -2147483648
	f.usar(estranho, estranho)
	_segundos(f, 12.0)
	_igual(f.calor, 0, "resposta vazia")
	_igual(f.bateria[0], -1, "carga que nao existe")
	_certo(not "bateria" in f.texto(), f.texto())


## O caminho inteiro, com um Android de mentira.
class Android extends Object:
	var aparelho := Aparelho.new()
	var pedidos: Array[String] = []

	func getApplicationContext() -> Variant:
		return self

	func getSystemService(nome: String) -> Variant:
		pedidos.append(nome)
		return aparelho


func teste_liga_no_android() -> void:
	DirAccess.remove_absolute(Folego.MARCA)
	var android := Android.new()
	android.aparelho.grau = 1
	Engine.register_singleton("AndroidRuntime", android)
	var f := Folego.new()
	f.ligar()
	_igual(android.pedidos, ["power", "batterymanager"] as Array[String], "pediu os dois servicos")
	_igual([f.primeiro, f.calor, f.bateria[0]], [1, 1, 80], "leu na hora")
	_certo(not FileAccess.file_exists(Folego.MARCA), "deu certo, tira a marca")
	# da outra vez o app caiu no meio da pergunta
	FileAccess.open(Folego.MARCA, FileAccess.WRITE).close()
	android.pedidos.clear()
	f = Folego.new()
	f.ligar()
	_certo(android.pedidos.is_empty() and f.primeiro == -1, "nao tenta de novo num aparelho em que caiu")
	DirAccess.remove_absolute(Folego.MARCA)
	Engine.unregister_singleton("AndroidRuntime")
	android.free()


func teste_nitidez_por_tela() -> void:
	_certo(absf(Folego.nitidez(0, 1268.0) - 0.75) < 0.005, "tela grande")
	_igual(Folego.nitidez(0, 720.0), 1.0, "tela pequena continua inteira")
	for h: float in [720.0, 1080.0, 1268.0, 1440.0]:
		_certo(Folego.nitidez(0, h) > Folego.nitidez(1, h) and Folego.nitidez(1, h) > Folego.nitidez(2, h), "cada nivel pesa menos em %d" % h)
		_certo(Folego.nitidez(2, h) * h >= 440.0, "nem o mais leve vira borrao em %d" % h)


func teste_no_jogo() -> void:
	await _abrir()
	var a := Aparelho.new()
	jogo.folego.usar(a, a)
	await _quadros(230)
	_igual(Engine.max_fps, 30, "ninguem mexeu")
	var ritmo: Array = jogo._ritmo.duplicate()
	await _quadros(30)
	_igual(jogo._ritmo, ritmo, "30 de proposito nao conta como celular fraco")
	var e := InputEventScreenTouch.new()
	e.pressed = true
	e.position = Vector2(800, 300)
	Input.parse_input_event(e)
	await _quadros(3)
	_igual(Engine.max_fps, 60, "tocou")
	e = e.duplicate()
	e.pressed = false
	Input.parse_input_event(e)
	_empurrar(Vector2.RIGHT)
	await _quadros(230)
	_igual(Engine.max_fps, 60, "andando com o dedo parado no direcional")
	_empurrar(Vector2.ZERO)
	var antes: float = get_viewport().scaling_3d_scale
	a.grau = 1
	await _quadros(620)
	_certo(get_viewport().scaling_3d_scale < antes, "morno baixou a nitidez")
	_certo(jogo.ambiente.lentes.dof_blur_far_enabled and jogo.ambiente.sol.shadow_enabled, "mas a cara de miniatura fica")
	_igual(jogo.opcoes.valores.grafico, 0, "e a escolha da pessoa tambem")
	_certo("Calor: abriu em 0, chegou a 1" in jogo.relatorio.texto(jogo.mundo), jogo.relatorio.texto(jogo.mundo))
	jogo._aplicar(&"grafico", 0)
	_fechar()
	Engine.max_fps = 0


func teste_ataque_segue_liso() -> void:
	await _abrir()
	for d in range(1, 11):
		if Ataque.do_dia(jogo.mundo.semente, d).get("qual", 0) == 1:
			jogo.mundo.relogio.dia = d
	jogo.mundo.relogio.passos = jogo.mundo.relogio.duracao_dia - 5
	await _quadros(420)
	_certo(jogo.assistir.aberto, "o ataque comecou")
	_igual(Engine.max_fps, 60, "assistindo sem tocar")
	_fechar()
	Engine.max_fps = 0
