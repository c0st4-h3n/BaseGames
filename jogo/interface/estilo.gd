class_name Estilo
extends RefCounted
## Painel de massinha: creme, redondo e com a borda grossa embaixo. Regras em docs/GUIA_VISUAL.md.

const CREME := Color("fff4e2")
const BORDA := Color("e9d3af")
const TINTA := Color("4a3327")
const CLARO := Color("7a5a45")
const VERDE := Color("5baa62")
const AZUL := Color("4a8cc9")
const CORAL := Color("e8604a")
const TOQUE := 96                               ## menor botao, em pontos da tela de 1600 (cerca de 9 mm)


static func caixa(cor: Color, raio := 26, fundo := 6, margem := 18) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = cor
	s.set_corner_radius_all(raio)
	s.corner_detail = 10
	s.border_width_bottom = fundo
	s.border_color = cor.darkened(0.2) if cor != CREME else BORDA
	s.content_margin_left = margem
	s.content_margin_right = margem
	s.content_margin_top = 8
	s.content_margin_bottom = 8 + fundo
	s.shadow_color = Color(0, 0, 0, 0.18)
	s.shadow_size = 7
	s.shadow_offset = Vector2(0, 4)
	return s


static func tema() -> Theme:
	var letra := FontVariation.new()
	letra.base_font = load("res://interface/fonte/baloo2.woff2")
	letra.variation_opentype = {TextServerManager.get_primary_interface().name_to_tag("wght"): 650}
	var t := Theme.new()
	t.default_font = letra
	t.default_font_size = 28
	t.set_color(&"font_color", &"Label", TINTA)
	return t


static func botao(texto: String, cor := CREME, largura := 0) -> Button:
	var b := Button.new()
	b.text = texto
	b.focus_mode = Control.FOCUS_NONE
	b.custom_minimum_size = Vector2(maxi(largura, TOQUE), TOQUE)
	pintar(b, cor)
	return com_som(b)


static func com_som(b: Button, nome := "toque") -> Button:
	b.button_down.connect(func() -> void: Som.tocar(nome, -4.0))
	return b


static func pintar(b: Button, cor: Color) -> void:
	var tinta := TINTA if cor == CREME else Color.WHITE
	var solto := caixa(cor)
	var fundo := caixa(cor.darkened(0.06), 26, 2)
	fundo.content_margin_top = 12
	for e: StringName in [&"normal", &"hover"]:
		b.add_theme_stylebox_override(e, solto)
	b.add_theme_stylebox_override(&"pressed", fundo)
	var apagado := caixa(cor.lerp(CREME, 0.6))
	b.add_theme_stylebox_override(&"disabled", apagado)
	for e: StringName in [&"font_color", &"font_hover_color", &"font_pressed_color", &"font_focus_color"]:
		b.add_theme_color_override(e, tinta)
	b.add_theme_color_override(&"font_disabled_color", tinta.lerp(CREME, 0.4))


static func painel(margem := 24) -> PanelContainer:
	var p := PanelContainer.new()
	p.add_theme_stylebox_override(&"panel", caixa(CREME, 30, 7, margem))
	return p


static func rotulo(texto: String, tamanho := 28, cor := TINTA) -> Label:
	var l := Label.new()
	l.text = texto
	l.add_theme_font_size_override(&"font_size", tamanho)
	l.add_theme_color_override(&"font_color", cor)
	return l


static func bola(cor: Color, borda := 0) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = cor
	s.set_corner_radius_all(400)
	s.corner_detail = 24
	s.set_border_width_all(borda)
	s.border_color = Color(CREME, 0.85)
	return s


static func icone(nome: String, lado: float) -> TextureRect:
	var t := TextureRect.new()
	t.texture = Acervo.figura(nome)
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	t.custom_minimum_size = Vector2(lado, lado)
	t.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS     # a mesma foto aparece grande e pequena
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return t


## Botao redondo com icone e nome embaixo, como o de acao.
static func redondo(cor: Color, lado: float) -> Button:
	var b := Button.new()
	b.focus_mode = Control.FOCUS_NONE
	b.custom_minimum_size = Vector2(lado, lado)
	pintar_redondo(b, cor, lado)
	return b


static func pintar_redondo(b: Button, cor: Color, lado: float) -> void:
	for e: StringName in [&"normal", &"hover", &"pressed", &"disabled"]:
		var fundo := 4 if e == &"pressed" else 11
		var s := caixa(cor.darkened(0.06) if e == &"pressed" else cor, int(lado / 2), fundo, 8)
		s.corner_detail = 24
		s.anti_aliasing_size = 1.5
		b.add_theme_stylebox_override(e, s)


## Botao que avisa quando o dedo encosta e some na mesma hora (a tela abriu por cima): a Godot fica achando que ele continua
## apertado e engole o `button_down` do toque seguinte. Isto solta o botao quando ele some.
static func soltar_ao_sumir(b: BaseButton) -> void:
	b.visibility_changed.connect(func() -> void:
		if not b.is_visible_in_tree():
			b.notification(Control.NOTIFICATION_FOCUS_EXIT))


## A zona de toque e o canto de baixo, na esquerda: o direcional nasce onde o polegar encostar e fica la ate soltar.
static func direcional() -> VirtualJoystick:
	var d := VirtualJoystick.new()
	d.anchor_top = 0.35
	d.anchor_right = 0.42
	d.anchor_bottom = 1.0
	d.joystick_mode = VirtualJoystick.JOYSTICK_DYNAMIC     # fica onde nasceu; o FOLLOWING ia atras do dedo
	d.joystick_size = 210.0
	d.tip_size = 98.0
	d.initial_offset_ratio = Vector2(0.2, 0.68)
	d.deadzone_ratio = 0.12
	d.add_theme_stylebox_override(&"normal_joystick", bola(Color(CREME, 0.35), 7))
	d.add_theme_stylebox_override(&"pressed_joystick", bola(Color(CREME, 0.45), 7))
	d.add_theme_stylebox_override(&"normal_tip", bola(CREME))
	d.add_theme_stylebox_override(&"pressed_tip", bola(Color("ffe2ae")))
	return d
