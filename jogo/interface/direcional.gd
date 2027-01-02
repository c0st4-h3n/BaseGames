class_name Direcional
extends Control
## O joystick da tela. Aperta as acoes `ui_left`, `ui_right`, `ui_up` e `ui_down`, como um controle de verdade.
##
## parado     o circulo fica sempre no mesmo canto. E o de fabrica
## onde tocar o circulo nasce onde o dedo encostou, inteiro dentro da zona, e so sai dali quando o dedo levanta
## Nos dois, passar da borda nao muda nada de lugar: a bolinha para dentro do circulo e a pessoa anda com tudo.
## O pronto da Godot (VirtualJoystick) deixava a bolinha sair do circulo atras do dedo, e perto da beirada nascia sem espaco para puxar.

const RAIO := 130.0                             ## do circulo: uns 12 mm num celular comum
const BOLA := 52.0
const PUXA := 0.72                              ## a parte do raio que o dedo anda ate a velocidade toda
const FOLGA := 0.12                             ## no meio, o dedo treme sem a pessoa andar
const PEGA := 1.75                              ## parado, aceita o toque ate este tanto de raios do meio
const LONGE := Vector2(50, 40)                  ## do canto da zona ate o circulo
const ACOES: Array[StringName] = [&"ui_left", &"ui_right", &"ui_up", &"ui_down"]

static var parado := true
static var tamanho := 1.0
static var diario := {toques = 0, passou = 0, longe = 0.0, voltou = 0, beirada = 0} ## vai no relatorio: so o celular de verdade conta

var rumo := Vector2.ZERO                        ## de 0 a 1, ja sem a folga
var _dedo := -1
var _era := -1                                  ## o dedo que estava aqui quando a tela sumiu: se ainda mexer, continua
var _meio := Vector2.ZERO                       ## do circulo, enquanto ha dedo
var _foi := 0.0                                 ## o mais longe que este toque chegou, em raios
var _ultimo := [-10000, Vector2.ZERO]           ## quando e onde o dedo saiu
var _circulo := [Estilo.bola(Color(Estilo.CREME, 0.35), 7), Estilo.bola(Color(Estilo.CREME, 0.45), 7)]
var _bola := [Estilo.bola(Estilo.CREME), Estilo.bola(Color("ffe2ae"))]


func _init() -> void:
	anchor_top = 0.35
	anchor_right = 0.42
	anchor_bottom = 1.0
	add_to_group(&"direcional")
	for s: StyleBoxFlat in _bola:
		s.shadow_color = Color(0.25, 0.16, 0.1, 0.28)
		s.shadow_size = 5
		s.shadow_offset = Vector2(0, 5)


func raio() -> float:
	return RAIO * tamanho


## Onde o circulo esta agora, na zona.
func meio() -> Vector2:
	if _dedo >= 0 and not parado:
		return _meio
	return Vector2(LONGE.x, size.y - LONGE.y) + Vector2(raio(), -raio())


## Onde encostar para nao andar, e quanto puxar para andar com tudo. Na tela inteira.
func meio_na_tela() -> Vector2:
	return get_global_transform() * meio()


func puxada() -> float:
	return raio() * PUXA


## Mudaram os ajustes.
func ajustar() -> void:
	soltar()
	queue_redraw()


func soltar() -> void:
	_dedo = -1
	_mandar(Vector2.ZERO)


func _has_point(p: Vector2) -> bool:
	return Rect2(Vector2.ZERO, size).has_point(p) and (not parado or p.distance_to(meio()) < raio() * PEGA)


func _gui_input(e: InputEvent) -> void:
	if e is InputEventScreenTouch:
		if e.pressed and _dedo < 0:
			_encostou(e.index, e.position)
		elif not e.pressed:
			if e.index == _era:
				_era = -1
			if e.index == _dedo:
				_levantou(e.position, e.canceled)
	elif e is InputEventScreenDrag:
		if _dedo < 0 and e.index == _era and is_visible_in_tree():
			_dedo = _era
		if e.index == _dedo:
			_puxar(e.position)


func _encostou(qual: int, p: Vector2) -> void:
	_dedo = qual
	_era = -1
	var r := Vector2.ONE * (raio() + 4.0)
	_meio = p.clamp(r, (size - r).max(r))
	_foi = 0.0
	diario.toques += 1
	if Time.get_ticks_msec() - int(_ultimo[0]) < 450 and p.distance_to(_ultimo[1]) < raio() * 2.0:
		diario.voltou += 1                      # o dedo escapou e voltou: o celular perdeu o toque, ou acabou o vidro
	_puxar(p)


func _levantou(p: Vector2, sumiu: bool) -> void:
	_ultimo = [Time.get_ticks_msec(), p]
	diario.passou += int(_foi > 1.0)
	diario.longe = maxf(diario.longe, _foi)
	var tela := get_viewport_rect().size
	var q := get_global_transform() * p
	diario.beirada += int(sumiu or minf(minf(q.x, q.y), minf(tela.x - q.x, tela.y - q.y)) < 24.0)
	soltar()


func _puxar(p: Vector2) -> void:
	var v := p - meio()
	_foi = maxf(_foi, v.length() / raio())
	var forca := clampf(v.length() / puxada(), 0.0, 1.0)
	_mandar(v.normalized() * inverse_lerp(FOLGA, 1.0, forca) if forca > FOLGA else Vector2.ZERO)


func _mandar(v: Vector2) -> void:
	queue_redraw()
	if v == rumo:
		return
	rumo = v
	var quanto: Array[float] = [-v.x, v.x, -v.y, v.y]
	for i in 4:
		if quanto[i] > 0.0:
			Input.action_press(ACOES[i], quanto[i])
		elif Input.is_action_pressed(ACOES[i]):
			Input.action_release(ACOES[i])


func _draw() -> void:
	var qual := int(_dedo >= 0)
	var m := meio()
	var r := raio()
	var b := BOLA * tamanho
	draw_style_box(_circulo[qual], Rect2(m - Vector2.ONE * r, Vector2.ONE * r * 2.0))
	var p := m + rumo * (r - b - 9.0)           # nunca encosta na borda
	draw_style_box(_bola[qual], Rect2(p - Vector2.ONE * b, Vector2.ONE * b * 2.0))


func _notification(o_que: int) -> void:
	match o_que:
		NOTIFICATION_VISIBILITY_CHANGED:
			if _dedo >= 0 and not is_visible_in_tree():
				_era = _dedo
				soltar()
		NOTIFICATION_EXIT_TREE:
			soltar()
		NOTIFICATION_RESIZED:
			queue_redraw()


## Uma linha do relatorio.
static func contar() -> String:
	return "Joystick: %s, tamanho %.2f | %d toques, %d passaram da borda, o mais longe %.1f raios | o dedo escapou e voltou %d vezes, e saiu pela beirada %d" % [
		"parado" if parado else "onde tocar", tamanho, diario.toques, diario.passou, diario.longe, diario.voltou, diario.beirada]
